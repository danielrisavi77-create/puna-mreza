# Osvoji Hrvatsku kroz pravi server: sh db/tests/postavi.sh && node karta/slozi.mjs && python3 test/test_karta.py [mapa za slike]
from playwright.sync_api import sync_playwright
import os,sys,pathlib,subprocess,time,psycopg2
K=pathlib.Path(__file__).resolve().parent.parent;U='http://localhost:8788';SL=sys.argv[1] if len(sys.argv)>1 else None
sv=subprocess.Popen(['node',str(K/'server/lokalno.mjs')],env={**os.environ,'DATABASE_URL':'postgresql://postgres@localhost/mreza?host=/tmp/pg&port=5433','SESSION_SECRET':'x'*40});time.sleep(1.5)
A=psycopg2.connect('host=/tmp/pg port=5433 user=postgres dbname=mreza');A.autocommit=True;A=A.cursor();n=0
def sl(p):
    global n;n+=1
    if SL: p.screenshot(path=f'{SL}/ka{n}.png',timeout=90000)
def napad(p,ime,koliko):
    p.evaluate("i=>PROBA.zup(PROBA.Z.find(z=>z.ime==i))",ime);p.wait_for_timeout(2500);sl(p);p.evaluate("A=>document.getElementById('napad').click()",0);p.wait_for_function('PROBA.I',timeout=20000)
    for i in range(koliko): p.wait_for_timeout(900);p.evaluate("PROBA.odg(PROBA.I.q.je)")
    p.wait_for_timeout(2500);sl(p);p.evaluate("PROBA.zavrsi()");p.wait_for_selector('#kraj:not([hidden])',timeout=20000);p.wait_for_timeout(5000);sl(p)
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);er=[]
        def nova(put):
            p=b.new_context(viewport={'width':390,'height':800}).new_page();p.on('pageerror',lambda e:er.append(str(e)));p.goto(U+put,wait_until='domcontentloaded');return p
        p=nova('/');p.wait_for_selector('#h-ka:visible');assert 'karta.html' in p.get_attribute('#h-ka','href');p.locator('#h-ka').scroll_into_view_if_needed();sl(p)
        p.click('#h-ka');p.wait_for_selector('#odabir:not([hidden])',timeout=60000);p.wait_for_timeout(2500);sl(p);assert 'izmišljen' not in p.inner_text('body');p.click('[data-k="0"]');p.wait_for_timeout(3000);sl(p);assert 'još nema gazdu' in p.inner_text('#d-n')
        A.execute('select count(*) from auth.users');assert A.fetchone()[0]==0,'samo gledanje ne otvara igrača'
        napad(p,'Zadar',9);t=p.inner_text('#kraj');print(t.replace('\n',' | '));assert 'Hajduk drži Zadar' in t and '9 od 9' in t
        A.execute('select klub,b from karta where zup=13');assert A.fetchall()==[(0,15)];A.execute('select drzi from karta_zup where zup=13');assert A.fetchone()[0]==0
        p.click('#k-k');p.wait_for_timeout(1500);p.reload(wait_until='domcontentloaded');p.wait_for_selector('#dom:not([hidden])',timeout=60000);assert 'Hajduk drži 1 županiju' in p.inner_text('#pod');assert p.locator('#mijenjaj').is_hidden() and p.locator('#film').is_visible();p.click('#film');p.wait_for_selector('#dom:not([hidden])',timeout=40000)
        q=nova('/karta?klub=1&z=13');q.wait_for_selector('#zup:not([hidden])',timeout=60000);q.wait_for_timeout(1500);assert 'Drži Hajduk. Za Dinamo fali 16' in q.inner_text('#z-t');napad(q,'Zadar',11);assert 'Dinamo drži Zadar' in q.inner_text('#kraj');q.click('#k-z');q.wait_for_selector('#dij[open]');q.wait_for_timeout(800);print(q.inner_text('#tekst'));sl(q)
        p.wait_for_function("document.getElementById('pod').textContent.includes('još nema')",timeout=60000);print(p.inner_text('#javi'))
        A.execute("update karta_napadi set at=at-interval '9 second';insert into karta_napadi(user_id,zup,klub,dan,bitka,tocno,kraj) select user_id,1,0,zg_today(),false,'{}',now()-interval '1 hour' from karta_navijaci,generate_series(1,5) where klub=0");p.reload(wait_until='domcontentloaded');p.wait_for_selector('#dom:not([hidden])',timeout=60000);p.evaluate("PROBA.zup(PROBA.Z[3])");assert p.locator('#napad').is_disabled() and 'nemaš više' in p.inner_text('#napad')
        sv.terminate();sv.wait();q.evaluate("document.getElementById('dij').close();document.getElementById('k-j').click()");q.wait_for_timeout(1500);assert 'Nema veze' in q.inner_text('#javi')
        assert not er,er;print('SVE U REDU')
finally: sv.kill()
