# Cijeli tok kroz pravi server i bazu: db/tests/postavi.sh pa python3 test/test_lige.py
from playwright.sync_api import sync_playwright
import json,os,pathlib,subprocess,time,urllib.request,urllib.error,datetime
K=pathlib.Path(__file__).resolve().parent.parent;U='http://localhost:8788'
sv=subprocess.Popen(['node',str(K/'api/lokalno.mjs')],env={**os.environ,'DATABASE_URL':'postgresql://postgres@localhost/mreza?host=/tmp/pg&port=5433','SESSION_SECRET':'x'*40});time.sleep(1.5)
PL=json.load(open(K/'alati/players.json'));GR=json.load(open(K/'alati/grids.json'))
from zoneinfo import ZoneInfo
day=(datetime.datetime.now(ZoneInfo('Europe/Zagreb')).date()-datetime.date(2026,12,24)).days;g=GR['d'][day%120]
def post(fn,b='{}',h={}):
    try: r=urllib.request.urlopen(urllib.request.Request(U+'/api/'+fn,b.encode(),{'content-type':'application/json',**h}));return r.status,json.load(r),r.headers.get('set-cookie')
    except urllib.error.HTTPError as e: return e.code,json.load(e),None
try:
    assert post('shares')[0]==404;assert post('constructor')[0]==404;assert post('my_state')[1]=={'data':None};assert post('guess',h={'sec-fetch-site':'cross-site'})[0]==403
    assert post('guess','{"p_day":"x"}')[0]==400;assert post('my_state',h={'cookie':'pm=00000000-0000-0000-0000-000000000000.'+'a'*43})[1]=={'data':None}
    u=set();A=[]
    for a in g[0]:
        for b in g[1]:
            p=next(p for p in PL if p[4]>>a&1 and p[4]>>b&1 and p[0] not in u and sum(q[0]==p[0] for q in PL)==1);u.add(p[0]);A.append(p[0])
    with sync_playwright() as pw:
        b=pw.chromium.launch();er=[]
        def igrac(url=U):
            c=b.new_context(viewport={'width':375,'height':780},permissions=['clipboard-read','clipboard-write']);p=c.new_page();p.on('pageerror',lambda e:er.append(str(e)));p.goto(url,wait_until='domcontentloaded');p.wait_for_timeout(500);return p
        def upisi(p,i,n):
            p.click(f'.cell[data-i="{i}"]');p.fill('#q',n);p.click('#hits button:not([disabled]) >> nth=0');p.wait_for_function("!document.querySelector('#msg').textContent.includes('VAR')")
        p=igrac();miss=next(q[0] for q in PL if not q[4]&(1<<g[0][0]) and not q[4]&2048 and sum(z[0]==q[0] for z in PL)==1)
        p.click('.cell[data-i="0"]');p.fill('#q','Izmišljeni Igračić');p.click('#fali');p.wait_for_function("document.querySelector('#fali').textContent.includes('Hvala')");p.screenshot(path=str(K/'a0.png'));p.click('#shut')
        upisi(p,0,miss);print(p.inner_text('#msg'));p.click('#rep');p.wait_for_timeout(200);print(p.inner_text('#rep'))
        for i,n in enumerate(A): upisi(p,i,n)
        print(p.inner_text('#msg'),p.inner_text('#sub'),p.inner_text('.big').replace('\n',' '));assert '100' in p.inner_text('.big')
        p.screenshot(path=str(K/'a1.png'));p.reload();p.wait_for_timeout(500);assert p.locator('.cell.ok').count()==9
        p.click('[data-m="l"]');p.wait_for_selector('#nick');p.fill('#nick','Mate');p.select_option('#klub','hajduk');p.click('#lbody .go >> nth=0');p.wait_for_selector('#lname')
        p.fill('#lname','Kvartovska liga');p.click('text=Napravi ligu');p.wait_for_selector('text=Kopiraj pozivnicu');p.click('text=Kopiraj pozivnicu');inv=p.evaluate('navigator.clipboard.readText()');print(inv)
        q=igrac(inv.split(': ')[1]);q.wait_for_selector('#nick');q.fill('#nick','mate');q.click('#lbody .go >> nth=0');q.wait_for_function("document.querySelector('#lmsg').textContent");print(q.inner_text('#lmsg'))
        q.fill('#nick','Ana');q.select_option('#klub','dinamo');q.click('#lbody .go >> nth=0');q.wait_for_selector('.lr');print(q.locator('.lr').all_inner_texts());assert q.locator('.lr').count()==2
        q.screenshot(path=str(K/'a2.png'),full_page=True)
        q.click('[data-m="d"]');upisi(q,0,A[0]);print(q.locator('.cell.ok').all_inner_texts());assert '100 %' in q.locator('.cell.ok').inner_text();q.screenshot(path=str(K/'a3.png'))
        q.click('[data-m="p"]');q.click('.cell[data-i="0"]');q.fill('#q','modric');q.click('#hits button');print('vjezba:',q.inner_text('#msg'))
        q.click('[data-m="l"]');q.wait_for_selector('text=Obriši moje podatke');q.click('text=Obriši moje podatke');q.click('text=Briše se zauvijek');q.wait_for_selector('h2:has-text("Tko si?")');q.click('[data-m="d"]');assert q.locator('.cell.ok').count()==0
        assert p.evaluate('document.documentElement.scrollWidth')==375 and not er,er
        sv.terminate();sv.wait();q.click('.cell[data-i="1"]');q.fill('#q',A[1]);q.click('#hits button');q.wait_for_function("document.querySelector('#msg').textContent.includes('Nema veze')");print('server ugašen:',q.inner_text('#msg'))
    print('SVE U REDU')
finally: sv.kill()
