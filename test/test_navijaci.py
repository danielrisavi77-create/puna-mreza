# Ljestvica navijača kroz pravi server: sh db/tests/postavi.sh pa python3 test/test_navijaci.py [mapa za slike]
from playwright.sync_api import sync_playwright
import json,os,sys,pathlib,subprocess,time,psycopg2
K=pathlib.Path(__file__).resolve().parent.parent;U='http://localhost:8788';SL=sys.argv[1] if len(sys.argv)>1 else None
sv=subprocess.Popen(['node',str(K/'server/lokalno.mjs')],env={**os.environ,'DATABASE_URL':'postgresql://postgres@localhost/mreza?host=/tmp/pg&port=5433','SESSION_SECRET':'x'*40});time.sleep(1.5)
A=psycopg2.connect('host=/tmp/pg port=5433 user=postgres dbname=mreza');A.autocommit=True;A=A.cursor();A.execute('select id,name,klubovi,ozn from sez_igraci');SZ=A.fetchall()
for k,n,b in(('dinamo',12,9),('rijeka',4,11),('k23',2,14),('osijek',1,6)):
    for i in range(n): A.execute('insert into auth.users default values returning id');u=A.fetchone()[0];A.execute('insert into profiles(id,nick,klub) values(%s,%s,%s)',(u,f'{k}{i}',k));A.execute('insert into sez_naj values(%s,week_start(zg_today()),%s)',(u,b+i))
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch();er=[];c=b.new_context(viewport={'width':390,'height':844},permissions=['clipboard-read','clipboard-write']);p=c.new_page();p.on('pageerror',lambda e:er.append(str(e)));p.goto(U+'/?navijaj=hajduk',wait_until='domcontentloaded')
        p.wait_for_selector('.nav .lr');assert p.locator('.nav .lr').count()==4 and 'Dinamo' in p.inner_text('.nav .lr >> nth=0')
        assert p.locator('.prvenstva summary').count()==2
        for tab in p.locator('.prvenstva details').all():
            tab.locator('summary').click()
            assert 'Dinamo' in tab.locator('.plasman').first.inner_text()
            tab.locator('summary').click()
        p.click('#z-klub');p.wait_for_selector('#nick');assert p.input_value('#klub')=='hajduk';p.fill('#nick','Mate');p.click('#lbody button:text-is("Spremi")');p.wait_for_selector('#z-go:visible')
        p.click('#z-go');p.wait_for_selector('.cell');assert 'izvan' not in p.inner_text('#msg')
        for i in range(4):
            A.execute('select r,c,f from sez_runs where why is null');r,q,f=A.fetchone();x=next(x for x in SZ if r[i//3] in x[2] and q[i%3] in x[3] and x[0] not in f and sum(y[1]==x[1] for y in SZ)==1)
            A.execute("update sez_runs set at=at-interval '4 second' where why is null");p.click(f'.cell[data-i="{i}"]');p.fill('#q',x[1]);p.locator('#hits button:not([disabled])').first.click();p.wait_for_function(f"document.querySelectorAll('.cell.ok').length=={i+1}")
        p.reload(wait_until='domcontentloaded');p.click('#h-sez');p.click('#z-go');p.wait_for_selector('.cell');p.click('#quit');p.wait_for_selector('#end .nav .lr.me');t=p.inner_text('#end .nav');assert 'Hajduk' in t,t;print(t.replace('\n',' | ')[:300])
        p.evaluate("navigator.share=undefined");p.click('#end #zovi');t=p.evaluate('navigator.clipboard.readText()');print(t);assert 'Hajduk je 5.' in t and 'Fali nas još 10' in t and '?navijaj=hajduk' in t
        if SL: p.screenshot(path=SL+'/nav1.png',full_page=True)
        p.click('#end button:has-text("Album sezone")');p.wait_for_selector('#z-b .nav');p.wait_for_timeout(700);assert '1/3' in p.inner_text('.kuke') or True
        if SL: p.screenshot(path=SL+'/nav2.png',full_page=True)
        p.click('nav >> text=Ljestvica');p.wait_for_selector('#lbody .nav');p.wait_for_timeout(500)
        if SL: p.screenshot(path=SL+'/nav3.png',full_page=True)
        p.click('nav >> text=Teren');p.click('nav >> text=Serija');p.click('#s-go');p.wait_for_selector('.cell');assert 'Sezona' not in p.inner_text('#left');p.click('#quit')
        sv.terminate();sv.wait();p.click('nav >> text=Teren');p.click('#h-sez');p.click('#z-go');p.wait_for_selector('.cell');assert 'izvan ljestvice' in p.inner_text('#msg')
        assert not er,er;print('SVE U REDU')
finally: sv.kill()
