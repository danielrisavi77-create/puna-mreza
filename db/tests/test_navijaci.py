# Sezonska serija u bazi i ljestvica navijača: sh db/tests/postavi.sh pa python3 db/tests/test_navijaci.py
import psycopg2,json,pathlib
K=pathlib.Path(__file__).resolve().parents[2];DSN='host=/tmp/pg port=5433 user=postgres dbname=mreza';A=psycopg2.connect(DSN);A.autocommit=True;A=A.cursor();bad=[]
A.execute('select id,klubovi,ozn,nes from sez_igraci');SZ=A.fetchall()
def ok(x,t):
    print('OK  ' if x else 'LOŠE',t)
    if not x: bad.append(t)
def user(n=None,k=None):
    A.execute('insert into auth.users default values returning id');u=A.fetchone()[0];c=psycopg2.connect(DSN);c.autocommit=True;c=c.cursor();c.execute("select set_config('request.jwt.claim.sub',%s,false)",(u,));c.execute('set role authenticated')
    if n: rpc(c,'save_profile',n,k)
    return c,u
def rpc(c,f,*a): c.execute(f"select public.{f}({','.join(['%s']*len(a))})",a);return c.fetchone()[0]
def err(c,f,*a):
    try: rpc(c,f,*a);return None
    except psycopg2.Error as e: return e.diag.message_primary
def nadi(R,i,no,da=True):
    a,b=R['r'][i//3],R['c'][i%3];return next(x[0] for x in SZ if x[0] not in no and a in x[1] and (b in x[2])==da and (da or b not in x[3]))
stari=lambda u,s=4:A.execute("update sez_runs set at=at-%s*interval '1 second' where user_id=%s and why is null",(s,u))
def serija(c,u,n,s=4):
    R=rpc(c,'run_lov',900);us=[];j=0
    while R['hits']<n:
        # redoslijed po oskudici da mreža uvijek ostane rješiva
        sl=[i for i in range(9) if R['f'][i] is None];i=min(sl,key=lambda i:sum(R['r'][i//3] in x[1] and R['c'][i%3] in x[2] and x[0] not in (R['f'] or []) for x in SZ));p=nadi(R,i,[y for y in R['f'] if y]);stari(u,s);R=rpc(c,'run_guess',i,p);assert R['result'] in('gol','puna'),R
    return R
x,u=user('Mate','hajduk');R=rpc(x,'run_lov',900);ok(R['lov']==900 and 25<R['left']<=30 and len(set(R['r']))==3 and len(set(R['c']))==3,'serija kreće');P=nadi(R,0,[])
ok(err(x,'run_guess',0,P)=='prebrzo','prebrz odgovor');stari(u);ok(err(x,'run_guess',0,'Luka Modrić|1985')=='nepoznat_igrac','igrač izvan sezone');ok(rpc(x,'run_get')['r']==R['r'],'run_get vraća istu seriju')
Q=rpc(x,'run_guess',0,P);ok(Q['result']=='gol' and Q['hits']==1,'pogodak');stari(u);ok(err(x,'run_guess',0,P)=='polje_puno' and err(x,'run_guess',1,P)=='vec_u_seriji','isto polje i isti igrač')
for z in(2,1,0):
    stari(u);R=rpc(x,'run_guess',8,nadi(Q,8,[P],False));assert R['result']=='promasaj' and R['zivoti']==z and R['lack'],R
ok(R['why']=='promasaj' and len(R['sol']['names'])>1,'treći promašaj završava seriju i pokaže rješenje');ok(err(x,'run_guess',1,P)=='nema_serije','nema serije poslije kraja')
R=serija(x,u,20);ok(R['hits']==20 and R['lvl']==3,'dvadeset pogodaka kroz tri mreže');A.execute("update sez_runs set until=now()-interval '3 second' where user_id=%s and why is null",(u,));R=rpc(x,'run_get');ok(R['zivoti']==2 and R['left']>20,'istek uzima jedan život')
A.execute("update sez_runs set until=now()-interval '200 second' where user_id=%s and why is null",(u,));ok(rpc(x,'run_get')['why']=='vrijeme','napuštena serija se zatvori')
A.execute('select count(*) from album where user_id=%s',(u,));ok(A.fetchone()[0]==0 and rpc(x,'utrka')['me'] is None,'utrka i veliki album netaknuti')
rpc(x,'run_lov',900);N=rpc(x,'run_start');ok(rpc(x,'run_get')['lov'] is None,'obična serija prekida sezonsku');rpc(x,'run_lov',900);ok(rpc(x,'run_get')['lov']==900,'i obrnuto');ok(rpc(x,'run_lov',1)['lov']==1,'lov na klub i dalje radi')
# 12 Dinamovih po 5: broji se najboljih 11 = 55 > Hajduk 20
for i in range(12): c,v=user(f'Plavi{i}','dinamo');A.execute("insert into sez_naj values(%s,week_start(zg_today()),5)",(v,))
T=rpc(x,'utrka')['sez'];ok([(k['klub'],k['z'],k['n'],k['m']) for k in T['klubovi']]==[('dinamo',55,12,1),('hajduk',20,1,2)] and T['ja']['best']==20,'zbroj najboljih jedanaest')
c,v=user('Bot','rijeka');serija(c,v,31,1.2);T=rpc(c,'utrka')['sez'];ok('rijeka' not in [k['klub'] for k in T['klubovi']] and T['ja']['provjera'],'prebrzi odgovori čekaju provjeru')
c,v=user('Drugi','ostali');serija(c,v,2);c2,v2=user();serija(c2,v2,2);ok(len(rpc(x,'utrka')['sez']['klubovi'])==2,'bez kluba i bez nadimka nema na ljestvici')
A.execute("insert into sez_naj select user_id,week_start(zg_today())-7,best from sez_naj where user_id=%s",(u,));T=rpc(x,'utrka')['sez'];ok(T['prosli']=={'klub':'hajduk','z':20} and T['naslovi']=={'hajduk':1},'prošli tjedan i naslovi')
for f,a in(('sez_start',(u,)),('sez_guess',(u,0,P)),('run_guess_album',(0,P)),('sez_ploca',()),('sez_prekid',(u,))): ok('permission denied' in(err(x,f,*a) or ''),f'{f} je zatvoren')
try: x.execute('select * from sez_igraci');ok(False,'tablica zatvorena')
except psycopg2.Error: ok(True,'tablica zatvorena')
rpc(x,'delete_me');A.execute('select count(*) from sez_naj where user_id=%s',(u,));ok(A.fetchone()[0]==0,'brisanje podataka briše i rezultat')
for l in range(1,5):
    for _ in range(60): A.execute('select * from sez_grid(%s)',(l,));r,c=A.fetchone();assert len(set(r))==3==len(set(c)) and all(sum(a in x[1] and b in x[2] for x in SZ)>1 for a in r for b in c),(l,r,c)
ok(True,'240 mreža je rješivo');print('GREŠKE:',bad);assert not bad
