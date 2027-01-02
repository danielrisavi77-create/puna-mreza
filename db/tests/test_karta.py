# Osvoji Hrvatsku u bazi: sh db/tests/postavi.sh pa python3 db/tests/test_karta.py
import psycopg2
DSN='host=/tmp/pg port=5433 user=postgres dbname=mreza';A=psycopg2.connect(DSN);A.autocommit=True;A=A.cursor();bad=[]
def ok(x,t):
    print('OK  ' if x else 'LOŠE',t)
    if not x: bad.append(t)
def user():
    A.execute("insert into auth.users(ip_hash) values('x') returning id");u=A.fetchone()[0];c=psycopg2.connect(DSN);c.autocommit=True;c=c.cursor();c.execute("select set_config('request.jwt.claim.sub',%s,false)",(u,));c.execute('set role authenticated');return c,u
def rpc(c,f,*a): c.execute(f"select public.{f}({','.join(['%s']*len(a))})",a);return c.fetchone()[0]
def err(c,f,*a):
    try: rpc(c,f,*a)
    except psycopg2.Error as e: return e.diag.message_primary
star=lambda u,s=40:A.execute("update karta_napadi set at=at-%s*interval '1 second' where user_id=%s and kraj is null",(s,u))
def napad(c,u,k,z,n,krivo=0):
    R=rpc(c,'run_lov',10000+k*100+z);star(u);return rpc(c,'run_guess',-1,f"{R['id']}:"+''.join(str(q[2] if i>=krivo else 1-q[2]) for i,q in enumerate(R['pit'][:n])))
zu=lambda S,z:S['zup'][z-1]
A.execute("select karta_bitka()->>'zup', (karta_bitka()->>'do')::int");bz,tr=A.fetchone();assert tr==0,'pokreni izvan 21:00-21:05'
x,u=user();S=rpc(x,'run_lov',950);ok(len(S['zup'])==21 and all(z['d']==-1 and z['b']=={'-1':10} for z in S['zup']) and S['ostalo']==5 and S['ja'] is None,'sve slobodno na početku')
R=rpc(x,'run_lov',10013);P=R['pit'];ok(len(P)==60 and len({p[0] for p in P})>55 and 15<sum(p[2] for p in P)<45 and all(p[1] in(0,1,2,3,16,17,18,23,28,64) for p in P),'šezdeset pitanja')
A.execute('select name,klubovi from sez_igraci');K={}
for n,k in A.fetchall(): K.setdefault(n,set()).update(k)
ok(all((p[1] in K[p[0]])==bool(p[2]) for p in P),'odgovori su točni');t=''.join(str(p[2]) for p in P)
ok(err(x,'run_guess',-1,f"{R['id']}:{t[:20]}")=='prebrzo','prebrzi odgovori ne prolaze');ok(err(x,'run_lov',10013)=='prebrzo','ne može dva napada odjednom');star(u)
ok(err(x,'run_guess',-1,f"{R['id']}:abc")=='los_zahtjev' and err(x,'run_guess',-1,'1') =='los_zahtjev','loš oblik')
y,v=user();ok(err(y,'run_guess',-1,f"{R['id']}:{t[:5]}")=='los_zahtjev','tuđi napad')
S=rpc(x,'run_guess',-1,f"{R['id']}:{t[:10]}");ok(S['bod']==17 and S['uzeto'] and zu(S,13)=={'z':13,'d':0,'b':{'0':17}},'deset točnih = 17 i Zadar je Hajdukov');ok(rpc(x,'run_guess',-1,f"{R['id']}:{t[:10]}")['zup']==S['zup'],'isti napad ne broji se dvaput')
ok(S['povijest'][0][:3]==[13,0,-1] and S['zadnji'][0]['b']==17 and S['zadnji'][0]['n'] is None and S['ostalo']==4 and S['ja']['klub']==0,'povijest i zadnji napad')
S=napad(y,v,1,13,10);ok(S['bod']==17 and not S['uzeto'] and zu(S,13)['d']==0,'izjednačenje ne uzima županiju');S=napad(y,v,1,13,2,1) if False else None
A.execute("update karta_napadi set at=at-interval '10 second'");S=napad(y,v,1,13,3,1);ok(S['bod']==2 and S['uzeto'] and zu(S,13)['d']==1,'prestizanje uzima, promašaj ne ide ispod nule')
ok(err(y,'run_lov',10013)=='vjeran_klubu','klub se ne mijenja tjedan dana')
for i in range(3): A.execute("update karta_napadi set at=at-interval '10 second'");napad(y,v,1,5,1)
A.execute("update karta_napadi set at=at-interval '10 second'");ok(err(y,'run_lov',10105)=='dosta_danas','pet napada na dan')
q,w=user();R=rpc(q,'run_lov',10214);star(w,80);ok(rpc(q,'run_guess',-1,f"{R['id']}:"+''.join(str(p[2]) for p in R['pit'][:9]))['bod']==0,'prekasno ne vrijedi')
A.execute("update karta_dan set dan=dan-1;update karta_napadi set at=at-interval '10 second'");S=napad(q,w,2,14,0);ok(zu(S,13)['b']=={'0':15,'1':17} and zu(S,14)['b']=={'-1':10},'preko noći bodovi blijede')
g=psycopg2.connect(DSN).cursor();g.execute('set role authenticated');ok(len(rpc(g,'utrka')['karta']['zup'])==21,'karta se vidi bez igranja');ok(err(x,'karta_stanje',u) is not None,'unutarnje funkcije zatvorene');ok(rpc(x,'run_lov',900)['lov']==900 and rpc(x,'run_lov',1)['lov']==1,'sezona i lov i dalje rade')
A.execute("select count(distinct 1+((d::date-date '2027-01-01')*8)%21) from generate_series(date '2027-01-02',date '2027-01-22',interval '1 day') d");ok(A.fetchone()[0]==21,'bitka obiđe svih 21 županija')
assert not bad,bad
print('SVE U REDU')
