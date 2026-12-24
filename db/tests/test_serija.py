# Serija, album, utrka i zaštite: db/tests/postavi.sh pa python3 db/tests/test_serija.py
import psycopg2,json,pathlib,sys,os
K=pathlib.Path(__file__).resolve().parents[2];os.chdir(K/'alati');sys.path.insert(0,'.')
from parovi import PL,ima,parovi,dohvatljivi
from collections import Counter
C=Counter(f'{p[0]}|{p[2]}' for p in PL);PL=[p for p in PL if C[f'{p[0]}|{p[2]}']==1];ID=lambda p:f'{p[0]}|{p[2]}'
DSN='host=/tmp/pg port=5433 user=postgres dbname=mreza';A=psycopg2.connect(DSN);A.autocommit=True;A=A.cursor();bad=[]
def ok(x,t):
    print('OK  ' if x else 'LOŠE',t)
    if not x: bad.append(t)
def user():
    A.execute('insert into auth.users default values returning id');u=A.fetchone()[0];c=psycopg2.connect(DSN);c.autocommit=True;c=c.cursor();c.execute("select set_config('request.jwt.claim.sub',%s,false)",(u,));c.execute('set role authenticated');return c,u
def rpc(c,f,*a): c.execute(f"select public.{f}({','.join(['%s']*len(a))})",a);return c.fetchone()[0]
def parovi_klubova():
    from parovi import KLUBOVI,sifre
    return {k:next(ID(p) for p in PL if sifre(p)==[k]) for k in KLUBOVI}
def sifre_(p):
    from parovi import sifre;return sifre(p)
def err(c,f,*a):
    try: rpc(c,f,*a);return None
    except psycopg2.Error as e: return e.diag.message_primary
def nadi(R,i,no,da=True): return next(ID(p) for p in PL if ima(p,R['r'][i//3]) and bool(ima(p,R['c'][i%3]))==da and ID(p) not in no and (da or not(p[4]>>22&1 or p[4]>>11&1 or not p[2])))
stari=lambda u,s=4:A.execute("update runs set at=at-%s*interval '1 second' where user_id=%s and why is null",(s,u))
x,u=user();ok(rpc(x,'run_get') is None,'nema serije');ok(err(x,'run_guess',0,'Luka Modrić|1985')=='nema_serije','pogađanje bez serije')
R=rpc(x,'run_start');ok(25<R['left']<=30,'sat kreće');P=nadi(R,0,[]);ok(err(x,'run_guess',0,P)=='prebrzo','prebrz odgovor (skripta)')
used=[]
for k in range(30):
    i=k%9;p=nadi(R,i,used);stari(u);R=rpc(x,'run_guess',i,p);used.append(p);assert R['result']==('puna' if i==8 else 'gol'),R
ok(R['hits']==30 and R['lvl']==4 and 20<R['left']<=25,'30 pogodaka kroz četiri mreže');stari(u);ok(err(x,'run_guess',5,used[-1])=='vec_u_seriji','isti igrač dvaput u istoj mreži');ok(err(x,'run_guess',0,nadi(R,0,used))=='polje_puno','puno polje')
for z in (2,1): R=rpc(x,'run_guess',5,nadi(R,5,used,False));ok(R['result']=='promasaj' and R['why'] is None and R['zivoti']==z and R['sol'] is None and 20<R['left']<=25,f'promašaj, ostaje {z}, bez rješenja');ok(err(x,'run_guess',5,used[0])=='prebrzo','odmah nakon promašaja je prebrzo');stari(u)
m=nadi(R,5,used,False);R=rpc(x,'run_guess',5,m);ok(R['result']=='promasaj' and R['why']=='promasaj' and R['lack'] and len(R['sol']['names'])==3,'treći promašaj završava seriju');ok(err(x,'run_guess',5,used[0])=='nema_serije','poslije kraja nema dalje')
al=rpc(x,'my_album');ok([a[0] for a in al]==used,'album je na serveru');U=rpc(x,'utrka');ok(U['me']['s']==30 and U['me']['t']==33 and U['me']['best']==30 and U['top']==[],'bez nadimka nema na ljestvici')
rpc(x,'save_profile','Mate','hajduk');U=rpc(x,'utrka');ok(U['top'][0]['nick']=='Mate' and U['week'][0]['best']==30 and U['total']==len(dohvatljivi()),'utrka i serija tjedna')
R=rpc(x,'run_start');istek=lambda s:(A.execute("update runs set until=clock_timestamp()-%s*interval '1 second' where user_id=%s and why is null",(s,u)),stari(u));istek(3);R=rpc(x,'run_guess',0,nadi(R,0,[]));ok(R['result']=='vrijeme' and R['why'] is None and R['zivoti']==2 and R['f'][0] is None,'istek uzima jedan život');istek(3);R=rpc(x,'run_get');ok(R['zivoti']==1,'istek bez odgovora')
used2=[]
for i in range(9): p=nadi(R,i,used2);stari(u);R=rpc(x,'run_guess',i,p);used2.append(p)
ok(R['result']=='puna' and R['zivoti']==2,'puna mreža vraća život');istek(3);R=rpc(x,'run_guess',0,nadi(R,0,used2));istek(3);R=rpc(x,'run_guess',0,nadi(R,0,used2));ok(R['result']=='vrijeme' and R['why']=='vrijeme','zadnji istek završava seriju');R=rpc(x,'run_start');istek(3600);R=rpc(x,'run_get');ok(R['why']=='vrijeme','napuštena serija je gotova')
a=rpc(x,'run_start');rpc(x,'run_start');A.execute('select count(*) from runs where user_id=%s and why is null',(u,));ok(A.fetchone()[0]==1,'samo jedna serija odjednom')
# manje pokušaja pobjeđuje kod istog broja sličica
y,v=user();rpc(y,'save_profile','Ana','dinamo');A.execute("insert into race(user_id,stickers,tries,last_at) select %s,stickers,tries-1,now() from race where user_id=%s on conflict(user_id) do update set stickers=excluded.stickers,tries=excluded.tries,last_at=now()",(v,u));ok([t['nick'] for t in rpc(x,'utrka')['top']]==['Ana','Mate'],'isto sličica, manje pokušaja je bolje')
A.execute("update race set t_n=60,t_sum=66 where user_id=%s",(v,));R=rpc(y,'run_start');stari(v,1.1);rpc(y,'run_guess',0,nadi(R,0,[]));U=rpc(x,'utrka');ok([t['nick'] for t in U['top']]==['Mate'] and rpc(y,'utrka')['me']['provjera'],'prebrzi igrač ide na provjeru')
for n in ['Kurv4','UstasA88','4dmin']: ok(err(y,'save_profile',n,'rijeka')=='los_nadimak','nadimak '+n)
# mreže na svim težinama
for l in range(1,9):
    A.execute('select (g).r,(g).c from (select run_grid(%s) g from generate_series(1,150)) q',(l,));Q=A.fetchall();pr=parovi();z=[(r,c) for r,c in Q if not c or len(set(c))!=3 or len(r)!=3 or any((a,b) not in pr for a in r for b in c)]
    ok(not z,f'150 mreža, težina {l}, s desetljećem {sum(any(b>=32 for b in c) for r,c in Q)}')
# današnja mreža puni album
d=user();day=rpc(d[0],'my_state')['game']['day'];g=json.load(open('grids.json'))['d'][day%120];G=dict(r=g[0],c=g[1]);p=nadi(G,0,[]);r=rpc(d[0],'guess',day,0,p);ok(rpc(d[0],'my_album')[0][0]==p and p in r['info'],'današnja mreža daje sličicu')
ok(rpc(d[0],'guess',day,1,nadi(G,1,[p],False))['lack']==[G['c'][1]],'što fali');ok(err(d[0],'solutions',day)=='igra_traje','rješenja tek na kraju');rpc(d[0],'give_up',day);ok(len(rpc(d[0],'solutions',day))==9,'rješenja')
# statistika: zbrojevi, usporedba i tko je što upisao
T=rpc(x,'statistika');A.execute('select ok,ne,ist,serije,novih from dnevno where user_id=%s',(u,));B=A.fetchone();ok(B[:3]==(39,3,B[2]) and B[2]>=5 and T['uk']['ok']==39 and T['uk']['ne']==3 and T['best']==30 and T['niz']==1 and T['dani'][0][:2]==[0,39],'zbrojevi po danu');ok(sum(z[1] for z in T['znanje'])==78 and sum(z[2] for z in T['znanje'])==6,'znanje po uvjetu');ok(T['serije'][0]==30,'zadnje serije')
Z=rpc(x,'serija_stat');ok(Z['n']==0 and len(Z['hist'])==7,'usporedba bez drugih');w1=user();R1=rpc(w1[0],'run_start');rpc(w1[0],'run_guess',None,None);Z=rpc(w1[0],'serija_stat');ok(Z['n']>=1 and Z['moj']==0 and sum(Z['hist'])==Z['n'],'usporedba sa svima')
Q=rpc(d[0],'dan_stat',day);ok(Q['n']==0 and Q['moj']==1 and Q['polja'][0]['top']==[[p,1]] and Q['polja'][1]['n']==0,'dnevna raspodjela i najčešći odgovori');ok(err(y,'dan_stat',day)=='igra_traje','raspodjela tek na kraju')
# sličica se sprema za svaki klub, ne samo za velika četiri
e4=user();rpc(e4[0],'run_start')
for kod,z in parovi_klubova().items(): A.execute("select stick(%s,%s,'serija')",(e4[1],z))
A.execute('select stickers from race where user_id=%s',(e4[1],));ok(A.fetchone()[0]==len(parovi_klubova()) and len(rpc(e4[0],'my_album'))==len(parovi_klubova()),'sličica za svaki od svih klubova')
# isti igrač opet vrijedi u sljedećoj mreži iste serije
g1=user();R=rpc(g1[0],'run_start');us=[]
for i in range(9): p=nadi(R,i,us);stari(g1[1]);R=rpc(g1[0],'run_guess',i,p);us.append(p)
BI={ID(z):z for z in PL}
for _ in range(400):
    pon=[(i,q) for i in range(9) for q in us if ima(BI[q],R['r'][i//3]) and ima(BI[q],R['c'][i%3])]
    if pon: break
    A.execute("update runs set r=g.r,c=g.c from (select (z).r,(z).c from (select run_grid(1) z) y) g where user_id=%s and why is null",(g1[1],));R=rpc(g1[0],'run_get')
i,q=pon[0];stari(g1[1]);R=rpc(g1[0],'run_guess',i,q);A.execute('select stickers,tries from race where user_id=%s',(g1[1],));ok(R['result']=='gol' and A.fetchone()==(9,10),'ponovljeni igrač vrijedi, ali nije nova sličica')
# lov: klub je u svakoj mreži, a stupci traže ono što fali
rpc(g1[0],'run_guess',None,None);R=rpc(g1[0],'run_lov',86);ok(R['r'][0]==86 and R['lov']==86 and err(g1[0],'run_lov',5)=='los_zahtjev','lov na HAŠK')
A.execute("insert into album(user_id,player,src) select %s,id,'plus' from players where alb and meets(mask,born,86) and id<>'Ivan Hitrec|1911' on conflict do nothing",(g1[1],));A.execute('select (g).r,(g).c from (select lov_grid(%s,86) g from generate_series(1,40)) q',(g1[1],));ok(all(any(ima(BI['Ivan Hitrec|1911'],z) for z in c) for r,c in A.fetchall()),'zadnja sličica kluba uvijek ima polje')
# nagrade
n1=user();rpc(n1[0],'run_start');N={n[0]:n for n in rpc(n1[0],'nagrade')};ok(len(N)==30 and not any(n[5] for n in N.values()) and err(n1[0],'nagrada_uzmi','a10')=='nije_osvojeno','nagrade su zaključane')
for p in [q for q in PL if q[3]>40 and sifre_(q)][:10]: A.execute("select stick(%s,%s,'serija')",(n1[1],ID(p)))
K_=rpc(n1[0],'nagrada_uzmi','a10');A.execute("select count(*),count(*) filter (where tier(fame)=3) from album a join players p on p.id=a.player where user_id=%s and src='paket' and alb",(n1[1],));c_=A.fetchone();A.execute('select stickers from race where user_id=%s',(n1[1],));ok(len(K_['paket'])==3 and c_[0]==3 and c_[1]>=1 and A.fetchone()[0]==10,'paketić: tri nove, jedna zlatna, utrka ista');ok(err(n1[0],'nagrada_uzmi','a10')=='vec_uzeto','isti paketić samo jednom')
N={n[0]:n for n in rpc(n1[0],'nagrade')};ok(N['a50'][4]==10 and N['a10'][5],'paketić ne otključava iduću nagradu');A.execute("select stick(%s,%s,'serija')",(n1[1],K_['paket'][0]));A.execute('select stickers from race where user_id=%s',(n1[1],));ok(A.fetchone()[0]==11,'pogodak sličice iz paketića ulazi u utrku')
# računalo i isti mobitel
for kind in ('bot1','bot2','bot3'):
    W=Counter()
    for _ in range(12):
        D=rpc(x,'duel_new','Mate',kind);k=D['code'];n=0
        while D['state']=='igra':
            n+=1
            if D['turn']==1: D=rpc(x,'duel_move',k,None,None)
            else: A.execute("update duels set until=now()+interval '20 seconds' where code=%s",(k,));D=rpc(x,'duel_get',k)
        W[D['win']]+=1
    ok(W[2]==12,f'{kind} pobjeđuje onoga tko samo preskače')
D=rpc(x,'duel_new','Mate','duo');n0=len(rpc(x,'my_album'));ok(D['me']==1 and D['names'][1]=='Crveni','isti mobitel');D=rpc(x,'duel_move',D['code'],0,nadi(D,0,[]));ok(D['me']==2 and D['turn']==2 and len(rpc(x,'my_album'))==n0,'potez prelazi, bez sličica');ok(err(y,'duel_join',D['code'],'Ana')=='dvoboj_pun','nitko se ne može uvaliti')
for t in ('race','runs','album','pairs'):
    try: x.execute(f'select * from {t}');ok(False,t+' zatvorena')
    except psycopg2.Error: ok(True,t+' zatvorena')
D=rpc(x,'duel_new','Mate','bot1')
T2=rpc(x,'statistika')['dv'];ok(T2[2]==36 and T2[0]==0,'dvoboji se zbrajaju')
for f in ('stick','tried','run_over','run_novi','lov_grid'): ok(err(x,f,u,'x','y') is not None,f+' nedostupna')
rpc(x,'delete_me');A.execute('select count(*) from album where user_id=%s',(u,));ok(A.fetchone()[0]==0,'brisanje podataka');print('GREŠKE:',bad)
