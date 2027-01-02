# Cijeli tok kroz pravi server i bazu: db/tests/postavi.sh pa python3 test/test_lige.py
from playwright.sync_api import sync_playwright
import json,os,sys,pathlib,subprocess,time,urllib.request,urllib.error,datetime
K=pathlib.Path(__file__).resolve().parent.parent;U='http://localhost:8788'
sv=subprocess.Popen(['node',str(K/'server/lokalno.mjs')],env={**os.environ,'DATABASE_URL':'postgresql://postgres@localhost/mreza?host=/tmp/pg&port=5433','SESSION_SECRET':'x'*40});time.sleep(1.5)
PL=json.load(open(K/'alati/players.json'))
import os,sys;os.chdir(K/'alati');sys.path.insert(0,str(K/'alati'));from parovi import ima,sifre,dohvatljivi;GR=json.load(open(K/'alati/grids.json'))
from zoneinfo import ZoneInfo
day=(datetime.datetime.now(ZoneInfo('Europe/Zagreb')).date()-datetime.date(2026,12,24)).days;g=GR['d'][day%120]
def post(fn,b='{}',h={}):
    try: r=urllib.request.urlopen(urllib.request.Request(U+'/api/'+fn,b.encode(),{'content-type':'application/json',**h}));return r.status,json.load(r),r.headers.get('set-cookie')
    except urllib.error.HTTPError as e: return e.code,json.load(e),None
try:
    assert post('shares')[0]==404;assert post('constructor')[0]==404;assert post('my_state')[1]=={'data':None};assert post('guess',h={'origin':'https://zlo.example'})[0]==403;assert post('my_state',h={'origin':'https://puna-mreza.vercel.app'})[0]==200;assert post('utrka')[1]['data']['top']==[]
    assert post('guess','{"p_day":"x"}')[0]==400;assert post('my_state',h={'x-pm':'00000000-0000-0000-0000-000000000000.'+'a'*43})[1]=={'data':None}
    u=set();A=[]
    for a in g[0]:
        for b in g[1]:
            p=next(p for p in PL if ima(p,a) and ima(p,b) and p[0] not in u and sum(q[0]==p[0] for q in PL)==1);u.add(p[0]);A.append(p[0])
    with sync_playwright() as pw:
        b=pw.chromium.launch();er=[]
        def igrac(url=U):
            c=b.new_context(viewport={'width':375,'height':780},permissions=['clipboard-read','clipboard-write']);p=c.new_page();p.on('pageerror',lambda e:er.append(str(e)));p.goto(url,wait_until='domcontentloaded');p.wait_for_timeout(500);'?' in url or p.click('#h-dan');return p
        def upisi(p,i,n):
            p.click(f'.cell[data-i="{i}"]');p.fill('#q',n);p.click('#hits button:not([disabled]) >> nth=0');p.wait_for_function("!document.querySelector('#msg').textContent.includes('VAR')")
        p=igrac();miss=next(q[0] for q in PL if not ima(q,g[0][0]) and not q[4]&2048 and sum(z[0]==q[0] for z in PL)==1)
        p.click('.cell[data-i="0"]');p.fill('#q','Izmišljeni Igračić');p.click('#fali');p.wait_for_function("document.querySelector('#fali').textContent.includes('Hvala')");p.screenshot(path=str(K/'a0.png'));p.click('#shut')
        upisi(p,0,miss);print(p.inner_text('#msg'));p.click('#rep');p.wait_for_timeout(200);print(p.inner_text('#rep'))
        for i,n in enumerate(A): upisi(p,i,n)
        print(p.inner_text('#msg'),p.inner_text('#sub'),p.inner_text('#end p'));assert ' bodova' in p.inner_text('#end p') and 'Puna mreža!' in p.inner_text('#end')
        p.screenshot(path=str(K/'a1.png'));p.reload();p.wait_for_timeout(500);p.click('#h-dan');assert p.locator('.cell.ok').count()==9
        p.click('nav [data-m="l"]');p.wait_for_selector('#nick');p.fill('#nick','Mate');p.select_option('#klub','hajduk');p.click('#lbody .go >> nth=0');p.wait_for_selector('#lname')
        p.fill('#lname','Kvartovska liga');p.click('text=Napravi ligu');p.wait_for_selector('text=Kopiraj pozivnicu');p.click('text=Kopiraj pozivnicu');inv=p.evaluate('navigator.clipboard.readText()');print(inv)
        q=igrac(inv.split(': ')[1]);q.wait_for_selector('#nick');q.fill('#nick','mate');q.click('#lbody .go >> nth=0');q.wait_for_function("document.querySelector('#lmsg').textContent");print(q.inner_text('#lmsg'))
        q.fill('#nick','Ana');q.select_option('#klub','dinamo');q.click('#lbody .go >> nth=0');B_=q.locator('.box',has_text='Kvartovska liga').locator('.lr');q.wait_for_selector('text=Kvartovska liga');print(B_.all_inner_texts());assert B_.count()==2
        q.screenshot(path=str(K/'a2.png'),full_page=True)
        (q.click('nav [data-m="h"]'),q.click('#h-dan'));upisi(q,0,A[0]);assert q.locator('.cell.ok').count()==1 and not q.locator('.cell.ok').get_attribute('title') and '%' not in q.locator('.cell.ok').inner_text();q.screenshot(path=str(K/'a3.png'))
        # rješenja i maske nisu u javnoj stranici
        h=urllib.request.urlopen(U).read().decode();assert '["Luka Modrić",0,1985]' in h and '2130098' not in h
        # serija na serveru
        import psycopg2;A_=psycopg2.connect('host=/tmp/pg port=5433 user=postgres dbname=mreza');A_.autocommit=True;A_=A_.cursor();sys.path.insert(0,str(K/'alati'));os.chdir(K/'alati');from parovi import ima
        q.click('nav [data-m="s"]');q.click('#s-go');q.wait_for_selector('button.cell');us=set()
        for k in range(11):
            A_.execute('select r,c from runs where why is null');rr,cc=A_.fetchone();z=k%9;n=next(x[0] for x in PL if ima(x,rr[z//3]) and ima(x,cc[z%3]) and x[0] not in us and sum(y[0]==x[0] for y in PL)==1);us.add(n);q.wait_for_timeout(1100)
            q.click(f'button.cell[data-i="{z}"]');q.fill('#q',n);q.click('#hits button:not([disabled]) >> nth=0');q.wait_for_function(f"document.querySelector('#g-n').textContent=='Pogođeno: {k+1}'")
        q.screenshot(path=str(K/'a5.png'));q.wait_for_timeout(1100);A_.execute('select r from runs where why is null');rr=A_.fetchone()[0]
        krivi=[x[0] for x in PL if not ima(x,rr[2]) and x[0] not in us and sifre(x) and not x[4]>>11&1 and sum(y[0]==x[0] for y in PL)==1][:3]
        for z,n in enumerate(krivi):
            q.wait_for_timeout(1100);q.click('button.cell[data-i="8"]');q.fill('#q',n);q.click('#hits button:not([disabled]) >> nth=0');q.wait_for_selector('.broj' if z==2 else f'.ziv[aria-label="Životi: {2-z} od 3"]')
        print(q.inner_text('#msg'),'|',q.inner_text('#end p >> nth=1'))
        q.click('nav [data-m="l"]');q.wait_for_selector('text=Utrka za puni album');q.wait_for_selector('text=Najduža serija');print(q.inner_text('.box >> nth=0').replace('\n',' '));q.screenshot(path=str(K/'a6.png'))
        # album na drugi mobitel
        q.click('nav [data-m="a"]');sl=q.inner_text('#a-t');q.click('#a-p');q.wait_for_timeout(100);L_=q.evaluate('navigator.clipboard.readText()');w=b.new_context().new_page();w.on('dialog',lambda x:x.accept());w.goto(L_);w.wait_for_timeout(600);w.click('nav [data-m="a"]');assert w.inner_text('#a-t')==sl and 'prijenos' not in w.url;print('prijenos:',sl)
        # računalo i isti mobitel idu preko servera
        q.click('nav [data-m="x"]');q.click('#d-bot');q.wait_for_selector('button.cell');q.click('#quit');q.wait_for_function("document.querySelector('#msg').textContent.startsWith('Računalo')",timeout=9000);q.click('#mod');q.click('#d-duo');q.wait_for_selector('button.cell');q.click('#quit');q.wait_for_function("document.querySelector('.igr.b2').classList.contains('red1')");q.click('#mod');print('računalo i isti mobitel: OK')
        # dvoboj preko linka, dva mobitela
        p.click('nav [data-m="x"]');p.fill('#ime','Mate');p.click('#d-link');p.wait_for_selector('text=Čekamo protivnika');p.click('text=Kopiraj link');link=p.evaluate('navigator.clipboard.readText()');print(link)
        z=igrac(link);z.wait_for_selector('text=Mate te izaziva!');z.screenshot(path=str(K/'a4.png'));z.fill('#ime2','Ana');z.click('text=Prihvati izazov');z.wait_for_selector('.igr.red1');p.wait_for_selector('.igr.red1',timeout=5000)
        pr,dr=(p,z) if 'Ti počinješ' in p.inner_text('#msg') else (z,p);assert dr.locator('button.cell').count()==0
        IM=json.loads(subprocess.check_output(['node','-e',"const s=require('fs').readFileSync(process.argv[1],'utf8'),a=s.indexOf('const KRED='),b=s.indexOf('for(const p of PL){');const KD=JSON.parse(require('fs').readFileSync('klubovi.json')),KL=Object.keys(KD).map(Number);console.log(JSON.stringify(eval('(()=>{'+s.slice(a,b)+';return F})()').map(f=>f?.n)))",str(K/'alati/src.html')]));N={n:i for i,n in enumerate(IM) if n}
        h=[N[t.strip()] for t in p.locator('.hd span').all_inner_texts()];C=h[:3];R=h[3:];us=set()
        for k in range(3):
            n=next(x[0] for x in PL if ima(x,R[1]) and ima(x,C[k]) and x[0] not in us and sum(y[0]==x[0] for y in PL)==1);us.add(n)
            pr.wait_for_selector(f'button.cell[data-i="{3+k}"]',timeout=6000);pr.click(f'.cell[data-i="{3+k}"]');pr.fill('#q',n);pr.click('#hits button:not([disabled]) >> nth=0');pr.wait_for_function(f"document.querySelectorAll('.cell.ok').length=={k+1}")
            if k<2: dr.wait_for_selector('#quit:visible',timeout=6000);dr.click('#quit')
        pr.wait_for_selector('text=Pobjeda!');dr.wait_for_selector('text=Poraz',timeout=6000);pr.click('#revans');dr.wait_for_function("document.querySelector('#msg').textContent.includes('Revanš')",timeout=9000);pr.wait_for_selector('.igr.red1');print('dvoboj preko linka: OK')
        q.click('nav [data-m="l"]');q.wait_for_selector('text=Obriši moje podatke');q.click('text=Obriši moje podatke');q.click('text=Briše se zauvijek');q.wait_for_selector('h2:has-text("Tko si?")');(q.click('nav [data-m="h"]'),q.click('#h-dan'));assert q.locator('.cell.ok').count()==0
        assert p.evaluate('document.documentElement.scrollWidth')==375 and not er,er
        sv.terminate();sv.wait();q.click('.cell[data-i="1"]');q.fill('#q',A[1]);q.click('#hits button');q.wait_for_function("document.querySelector('#msg').textContent.includes('Nema veze')");print('server ugašen:',q.inner_text('#msg'))
    print('SVE U REDU')
finally: sv.kill()
