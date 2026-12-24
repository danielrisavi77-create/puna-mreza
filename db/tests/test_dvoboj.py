# Pravila dvoboja: db/tests/postavi.sh pa python3 db/tests/test_dvoboj.py
import psycopg2,json,pathlib
K=pathlib.Path(__file__).resolve().parents[2];DSN='host=/tmp/pg port=5433 user=postgres dbname=mreza'
PL=json.load(open(K/'alati/players.json'))
import os,sys;os.chdir(K/'alati');sys.path.insert(0,str(K/'alati'));from parovi import ima,sifre,dohvatljivi;ID=lambda p:f'{p[0]}|{p[2]}';T=lambda p:1 if p[3]>=12 else 2 if p[3]>=4 else 3
A=psycopg2.connect(DSN);A.autocommit=True;A=A.cursor();bad=[]
def ok(x,t):
    print('OK  ' if x else 'LOŠE',t)
    if not x: bad.append(t)
def user():
    A.execute('insert into auth.users default values returning id');u=A.fetchone()[0];c=psycopg2.connect(DSN);c.autocommit=True;c=c.cursor();c.execute("select set_config('request.jwt.claim.sub',%s,false)",(u,));c.execute('set role authenticated');return c
def rpc(c,f,*a): c.execute(f"select public.{f}({','.join(['%s']*len(a))})",a);return c.fetchone()[0]
def err(c,f,*a):
    try: rpc(c,f,*a);return None
    except psycopg2.Error as e: return e.diag.message_primary
x,y,z=user(),user(),user()
ok(err(x,'duel_new','<b>','link')=='los_nadimak','HTML u imenu');D=rpc(x,'duel_new','Mate','link');k=D['code'];ok(D['state']=='ceka' and D['me']==1,'čeka protivnika')
ok(err(x,'duel_move',k,0,'Luka Modrić|1985')=='igra_gotova','nema poteza prije početka');ok(err(y,'duel_join','XXXXXX','Ana')=='nema_dvoboja','krivi kod')
D=rpc(y,'duel_join',k.lower(),'Ana');ok(D['state']=='igra' and D['me']==2 and D['names']==['Mate','Ana'],'drugi igrač ušao');ok(err(z,'duel_join',k,'Uljez')=='dvoboj_pun','treći ne može')
C={1:x,2:y}
def nadi(i,t=None,no=()):
    return next((ID(p) for p in PL if ima(p,D['r'][i//3]) and ima(p,D['c'][i%3]) and (t is None or T(p)==t) and ID(p) not in no and sum(ID(q)==ID(p) for q in PL)==1),None)
t=D['turn'];ok(err(C[3-t],'duel_move',k,0,nadi(0))=='nisi_na_redu','protivnik ne igra izvan reda')
c0=next(i for i in range(9) if all(nadi(i,q) for q in(1,2,3)));a1=nadi(c0,1);D=rpc(C[t],'duel_move',k,c0,a1);ok(D['o'][c0]==t and D['turn']==3-t,'sličica zalijepljena')
ok(err(C[3-t],'duel_move',k,c0,a1)=='vec_u_mrezi','isti igrač dvaput');b1=nadi(c0,1,(a1,));ok(b1 is None or err(C[3-t],'duel_move',k,c0,b1)=='nije_rjeda','obična ne prelijepi običnu')
D=rpc(C[3-t],'duel_move',k,c0,nadi(c0,3));ok(D['o'][c0]==3-t,'zlatna prelijepi običnu');ok(err(C[t],'duel_move',k,c0,nadi(c0,2))=='zlatna','zlatna je zaštićena')
free=[i for i in range(9) if i!=c0];m=next(ID(p) for p in PL if not ima(p,D['r'][free[0]//3]) and not p[4]&2048);D=rpc(C[t],'duel_move',k,free[0],m);ok(D['last']['res']=='promasaj' and D['turn']==3-t,'promašaj predaje potez')
D=rpc(C[3-t],'duel_move',k,None,None);ok(D['last']['res']=='preskok' and D['turn']==t,'preskok')
A.execute("update duels set until=now()-interval '9 seconds' where code=%s",(k,));ok(err(C[t],'duel_move',k,free[0],nadi(free[0]))=='nisi_na_redu','prekasno');D=rpc(C[3-t],'duel_get',k);ok(D['last']['res']=='vrijeme' and D['turn']==3-t,'istek vremena')
s=rpc(z,'duel_get',k);ok(s['me']==0,'gledatelj samo gleda')
w=D['turn']
A.execute("update duels set f=array_fill(null::text,array[9]),o=array_fill(0,array[9]),sa=0,sb=0 where code=%s",(k,))
u=[]
for i in(0,1,2):
    p=nadi(i,None,u);u.append(p);D=rpc(C[w],'duel_move',k,i,p)
    if i<2: D=rpc(C[3-w],'duel_move',k,None,None)
ok(D['state']=='gotovo' and D['win']==w,'tri u nizu pobjeđuju');ok(err(C[w],'duel_move',k,5,'Luka Modrić|1985')=='igra_gotova','poslije kraja nema poteza')
ok(err(z,'duel_rematch',k)=='nema_dvoboja','stranac ne traži revanš');E=rpc(x,'duel_rematch',k);F=rpc(y,'duel_rematch',k);ok(E['code']==F['code'] and E['turn']==3-w and E['state']=='igra','revanš je isti dvoboj, počinje poraženi')
k2=E['code']
for _ in range(9):
    A.execute("update duels set until=now()-interval '9 seconds' where code=%s",(k2,));D=rpc(x,'duel_get',k2)
    if D['state']=='gotovo': break
ok(D['state']=='gotovo' and D['win'] in(1,2),'tri isteka zaredom gube')
try: x.execute('select * from duels');ok(False,'tablica zatvorena')
except psycopg2.Error: ok(True,'tablica zatvorena')
ok(err(x,'duel_end') is not None,'pomoćne funkcije zatvorene');print('GREŠKE:',bad)
