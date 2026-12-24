# Puni testnu bazu izmišljenim igračima i snima statistiku: db/tests/postavi.sh pa python3 test/slike_statistike.py <mapa za slike>
from playwright.sync_api import sync_playwright
import psycopg2,json,os,sys,pathlib,subprocess,time,random
K=pathlib.Path(__file__).resolve().parent.parent;SL=pathlib.Path(sys.argv[1]).resolve();SL.mkdir(exist_ok=True);R=random.Random(4);os.chdir(K/'alati');sys.path.insert(0,'.');from parovi import PL,ima
A=psycopg2.connect('host=/tmp/pg port=5433 user=postgres dbname=mreza');A.autocommit=True;A=A.cursor();q=lambda s,*a:(A.execute(s,a),A.fetchone() if A.description else None)[1]
d=q("select zg_today(),zg_today()-date '2026-12-24'");g=json.load(open('grids.json'))['d'][d[1]%120];ID=lambda p:f'{p[0]}|{p[2]}';P=[[ID(p) for p in PL if ima(p,g[0][i//3]) and ima(p,g[1][i%3])] for i in range(9)]
def mreza(u,kol):
    f=[None]*9
    for i in R.sample(range(9),kol):
        c=[x for x in P[i][:40] if x not in f];f[i]=c[min(len(c)-1,int(R.expovariate(.35)))]
    q("insert into games(user_id,day) values(%s,%s)",u,d[0]);q("update games set f=%s,fields=%s,n=%s,done=true,score=%s where user_id=%s",f,kol,12 if kol<9 else R.randint(9,12),kol*10,u)
    for i,x in enumerate(f):
        if x: q("insert into picks(day,cell,user_id,player) values(%s,%s,%s,%s)",d[0],i,u,x)
def serija(u,h,dana=0): q("insert into runs(user_id,r,c,until,why,hits,t,used,created_at) values(%s,'{0,1,2}','{4,5,6}',now(),'promasaj',%s,%s,%s,now()-%s*interval '1 day')",u,h,[max(2,min(24,R.gauss(9,4))) for _ in range(h)],[ID(p) for p in PL[:h]],dana)
for _ in range(60):
    u=q('insert into auth.users default values returning id')[0];mreza(u,min(9,max(0,round(R.gauss(5.5,2.2)))))
    for _ in range(R.randint(1,4)): serija(u,int(R.expovariate(.16)),R.randint(0,20))
sv=subprocess.Popen(['node',str(K/'server/lokalno.mjs')],env={**os.environ,'DATABASE_URL':'postgresql://postgres@localhost/mreza?host=/tmp/pg&port=5433','SESSION_SECRET':'x'*40});time.sleep(1.5)
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch();c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);p=c.new_page();er=[];p.on('pageerror',lambda e:er.append(str(e)));p.goto('http://localhost:8788',wait_until='domcontentloaded');p.wait_for_timeout(900)
        p.click('nav [data-m="s"]');p.click('#s-go');p.wait_for_selector('button.cell');u=q("select user_id from runs where why is null")[0]
        for k in range(1,75):
            if R.random()<.62: n=max(1,int(R.gauss(22,14)));q("insert into dnevno(user_id,day,ok,ne,ist,serije,novih,sek,sn,brzi) values(%s,%s-%s,%s,%s,%s,%s,%s,%s,%s,%s) on conflict do nothing",u,d[0],k,n,R.randint(1,7),R.randint(0,3),R.randint(1,5),n//2,n*9.4,n,2.8)
        for k in range(18): serija(u,max(0,int(R.gauss(9,5))),19-k)
        for x in PL[:260]+PL[1500:1640]+PL[4000:4060]: q("insert into album(user_id,player,src) values(%s,%s,'x') on conflict do nothing",u,ID(x))
        for k,ok,ne in ((0,61,6),(1,48,9),(2,33,8),(3,22,9),(20,9,5),(16,7,1),(24,3,4),(66,1,5),(17,8,3),(70,2,3)): q("insert into znanje values(%s,%s,%s,%s) on conflict(user_id,kod) do update set ok=excluded.ok,ne=excluded.ne",u,k,ok,ne)
        q("insert into dvoboji values(%s,14,3,9)",u);q("update race set best=31 where user_id=%s",u)
        q("update runs set why='prekid' where user_id=%s and why is null",u);p.click('#quit');p.wait_for_selector('#opet');p.click('#opet');p.wait_for_selector('button.cell')
        q("update runs set hits=13,used=%s,t=%s,lvl=2,zivoti=1,at=at-interval '5 seconds' where user_id=%s and why is null",[ID(x) for x in PL[:9]+[x for x in PL if x[3]<12][:3]+[x for x in PL if x[3]<4][:1]],[7.2,4.1,9.8,12.5,6.0,18.3,5.2,8.8,22.1,10.4,14.9,6.6,11.7],u)
        rr=q("select r,c,used from runs where why is null");used=rr[2];n=next(x for x in PL if not ima(x,rr[0][0]) and x[3]>9 and not x[4]>>11&1 and not x[4]>>22&1 and sum(y[0]==x[0] for y in PL)==1 and ID(x) not in used)
        p.click('button.cell[data-i="0"]');p.fill('#q',n[0]);p.click('#hits button:not([disabled]) >> nth=0');p.wait_for_selector('.pos');p.wait_for_timeout(500);p.locator('#end').screenshot(path=str(SL/'serija.png'))
        mreza(u,7)
        p.click('nav [data-m="h"]');p.click('[data-m="t"]');p.wait_for_selector('.cet');p.wait_for_timeout(600);p.screenshot(path=str(SL/'stat.png'),full_page=True)
        p.reload();p.wait_for_timeout(900);p.click('#h-dan');p.wait_for_selector('.pol');p.click('.gn summary');p.locator('#end').screenshot(path=str(SL/'dan.png'))
        print('GREŠKE:',er)
finally: sv.kill()
