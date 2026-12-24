import psycopg2,uuid,json,pathlib
K=pathlib.Path(__file__).resolve().parents[2];DSN='host=/tmp/pg port=5433 user=postgres dbname=mreza'
a=psycopg2.connect(DSN);a.autocommit=True;A=a.cursor();bad=[]
def ok(c,m):
    print('OK  ' if c else 'FAIL',m)
    if not c: bad.append(m)
def user():
    u=str(uuid.uuid4());A.execute('insert into auth.users values(%s)',(u,));c=psycopg2.connect(DSN);c.autocommit=True;c=c.cursor()
    c.execute("set role authenticated;select set_config('request.jwt.claim.sub',%s,false)",(u,));return u,c
def rpc(c,f,*x): c.execute(f"select public.{f}({','.join(['%s']*len(x))})",x);return c.fetchone()[0]
def err(c,f,*x):
    try: rpc(c,f,*x);return None
    except psycopg2.Error as e: return e.diag.message_primary
A.execute("select public.zg_today()-date '2026-12-24', (public.grid_for(public.zg_today())).r, (public.grid_for(public.zg_today())).c");day,R,C=A.fetchone()
PL=json.load(open(K/'alati/players.json'))
import os,sys;os.chdir(K/'alati');sys.path.insert(0,str(K/'alati'));from parovi import ima,sifre,dohvatljivi;ID=lambda p:f'{p[0]}|{p[2]}'
def sol(used=()):
    u=set(used);o=[]
    for r in R:
        for c in C:
            p=next(p for p in PL if ima(p,r) and ima(p,c) and ID(p) not in u);u.add(ID(p));o.append(ID(p))
    return o
u1,c1=user();u2,c2=user()
for t in('players','grids','profiles','games','picks','leagues','league_members','reports','missing_players'):
    try: c1.execute(f'select 1 from public.{t}');x=False
    except psycopg2.Error: x=True
    ok(x,f'tablica {t} nije izravno dostupna')
ok(err(c1,'shares',u1,'2026-12-24') is not None,'pomoćne funkcije nisu dostupne')
n=psycopg2.connect(DSN).cursor();n.execute('set role anon');ok(err(n,'my_state') is not None,'bez prijave ništa')
S=sol();ok(err(c1,'guess',day+1,0,S[0])=='novi_dan','krivi dan odbijen');ok(err(c1,'guess',day,9,S[0])=='krivo_polje','krivo polje odbijeno');ok(err(c1,'guess',day,0,'X|1')=='nepoznat_igrac','nepoznat igrač')
miss=next(ID(p) for p in PL if not ima(p,R[0]) and not p[4]&2048)
g=rpc(c1,'guess',day,0,miss);ok(g['result']=='promasaj' and g['n']==1,'promašaj troši pokušaj')
unsure=next((ID(p) for p in PL if p[4]>>11&1 and ima(p,R[0])),None)
if 4 in C and unsure:
    g=rpc(c1,'guess',day,C.index(4),unsure);ok(g['result']=='nesigurno' and g['n']==1,'nesigurna reprezentacija ne troši pokušaj')
half=next(ID(p) for p in PL if p[4]>>22&1 and ima(p,R[0]) and not ima(p,C[0]))
g=rpc(c1,'guess',day,0,half);ok(g['result']=='nesigurno' and g['n']==1,'nepotpuna karijera ne troši pokušaj')
for i,p in enumerate(S): g=rpc(c1,'guess',day,i,p)
ok(g['done'] and g['score']==100 and g['streak']==1,f"puna mreža u 10 pokušaja = 100 bodova ({g['score']})");ok(err(c1,'guess',day,0,S[0])=='igra_gotova','nakon kraja nema pogađanja')
rpc(c2,'guess',day,0,S[0]);ok(err(c2,'guess',day,1,S[0])=='vec_u_mrezi','isti igrač samo jednom');ok(err(c2,'guess',day,0,S[1])=='polje_puno','puno polje')
u3,c3=user();alt=next(ID(p) for p in PL if ima(p,R[0]) and ima(p,C[0]) and ID(p)!=S[0]);g=rpc(c3,'guess',day,0,alt);ok(g['shares']['0']=={'pct':33,'n':3},'postotak: 1 od 3')
g=rpc(c3,'give_up',day);ok(g['done'] and g['quit'],'predaja');s=rpc(c1,'give_up',day);ok(not s['quit'],'predaja ne mijenja gotovu igru')
u4,c4=user()
for i in range(12): g=rpc(c4,'guess',day,0,miss)
ok(g['done'] and g['n']==12 and g['score']==0,'12 promašaja završava igru')
ok(err(c1,'create_league','Ekipa')=='treba_profil','liga traži profil');rpc(c1,'save_profile','Željko 1','hajduk')
ok(err(c2,'save_profile','ŽELJKO 1','dinamo')=='nadimak_zauzet','zauzet nadimak');ok(err(c2,'save_profile','<b>x','dinamo')=='los_nadimak','HTML u nadimku');ok(err(c2,'save_profile','Ana','x')=='los_nadimak','nepoznat klub');rpc(c2,'save_profile','Ana','dinamo')
code=rpc(c1,'create_league','Ekipa')['code'];ok(err(c2,'join_league','XXXXXX')=='nema_lige','krivi kod');rpc(c2,'join_league',code.lower());rpc(c2,'join_league',code)
L=rpc(c2,'my_leagues');ok(len(L)==1 and [r['nick'] for r in L[0]['rows']]==['Željko 1','Ana'] and L[0]['rows'][0]['week']==100 and L[0]['rows'][0]['today']==9 and L[0]['rows'][1]['today'] is None,'poredak lige; nedovršena igra se ne vidi')
ok(rpc(c3,'my_leagues')==[],'tuđe lige se ne vide');ok(rpc(c1,'club_board')['clubs']==[],'klub s manje od pet igrača se ne prikazuje')
for i in range(5):
    u,c=user();rpc(c,'save_profile',f'R{i}x','rijeka');rpc(c,'guess',day,0,S[0]);rpc(c,'give_up',day)
b=rpc(c1,'club_board');ok([(x['klub'],float(x['avg']),x['players']) for x in b['clubs']]==[('rijeka',10.0,5)],'navijačka ljestvica')
for z in('Pero  Novi','pero novi'): rpc(c1,'report_missing',day,0,z)
ok(err(c1,'report_missing',day,0,'<b>x y')=='krivo_ime','HTML u prijavi odbijen')
A.execute('select count(*),min(name) from missing_players');ok(A.fetchone()==(1,'Pero Novi'),'prijava igrača koji fali bilježi se jednom')
rpc(c1,'report',day,0,miss);rpc(c1,'report',day,0,miss);A.execute('select count(*) from reports');ok(A.fetchone()[0]==1,'prijava se bilježi jednom')
A.execute("insert into games(user_id,day,fields,done) select %s,public.zg_today()-k,9,true from generate_series(1,3) k",(u1,));ok(rpc(c1,'my_state')['streak']==4,'niz 4 dana');A.execute('delete from games where user_id=%s and day=public.zg_today()-2',(u1,));ok(rpc(c1,'my_state')['streak']==2,'rupa prekida niz')
rpc(c2,'leave_league',code);rpc(c1,'leave_league',code);A.execute('select count(*) from leagues');ok(A.fetchone()[0]==0,'prazna liga se briše')
rpc(c1,'delete_me');A.execute('select (select count(*) from games where user_id=%s)+(select count(*) from picks where user_id=%s)+(select count(*) from profiles where id=%s)',(u1,)*3);ok(A.fetchone()[0]==0,'brisanje računa briše sve')
print('GREŠKE:',bad);raise SystemExit(bool(bad))
