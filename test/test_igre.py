# Igra bez servera: današnja mreža, album, dvoboj na jednom mobitelu i protiv računala
from playwright.sync_api import sync_playwright
import json,datetime,pathlib,sys
K=pathlib.Path(__file__).resolve().parent.parent;SL=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None
PL=json.load(open(K/'alati/players.json'))
import os,sys;os.chdir(K/'alati');sys.path.insert(0,str(K/'alati'));from parovi import ima,sifre,dohvatljivi;GR=json.load(open(K/'alati/grids.json'))
jed=lambda p:sum(q[0]==p[0] for q in PL)==1
T=lambda p:1 if p[3]>=12 else 2 if p[3]>=4 else 3
def nadi(g,i,u,t=None):
    a,b=g[0][i//3],g[1][i%3];p=next(p for p in PL if ima(p,a) and ima(p,b) and p[0] not in u and (not t or T(p)==t) and jed(p));u.add(p[0]);return p[0]
import threading,functools,http.server as H
class Tiho(H.SimpleHTTPRequestHandler):
    log_message=lambda *a:None
SRV=H.ThreadingHTTPServer(('localhost',0),functools.partial(Tiho,directory=str(K)));PORT=SRV.server_port;threading.Thread(target=SRV.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();er=[]
    def nova(**k):
        c=b.new_context(viewport={'width':375,'height':780},**k);g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));return g
    def slika(g,n):
        if SL: g.wait_for_timeout(450);g.screenshot(path=str(SL/f'{n}.png'))
    U=f'http://localhost:{PORT}/index.html';pg=nova(timezone_id='America/New_York');M=lambda g=None:(g or pg).inner_text('#msg')
    def upisi(g,i,n): g.click(f'button.cell[data-i="{i}"]');g.fill('#q',n);g.locator('#hits button:not([disabled])').filter(has=g.locator(f'span:text-is({json.dumps(n,ensure_ascii=False)})')).first.click()
    pg.clock.install(time=datetime.datetime(2026,12,24,20,0,tzinfo=datetime.timezone.utc));pg.goto(U,wait_until='domcontentloaded')
    pg.evaluate("""localStorage.setItem('mreza-1',JSON.stringify({m:0,g:[{f:['Marko Livaja|1993',...Array(8).fill(null)],n:1,quit:false}]}));localStorage.removeItem('mreza-2')""")
    pg.reload();assert 'Prva sličica' in pg.inner_text('#h-txt'),pg.inner_text('#h-txt')   # stari napredak odmah u albumu
    pg.click('#h-dan')
    def play(g,miss=False):
        u=set()
        if miss: upisi(pg,0,next(p[0] for p in PL if 'Miura' in p[0]));assert 'promašaj' in M() and 'prijavu' in pg.inner_text('#rep')
        for i in range(9): upisi(pg,i,nadi(g,i,u));assert 'ličica' in M() or 'Duplić' in M(),M()
    play(GR['d'][0],True);assert 'Puna mreža!' in pg.inner_text('#end') and '10 pokušaja' in pg.inner_text('#end');assert 'Niz punih mreža: 1' in pg.inner_text('#sub')
    pg.click('#podijeli');pg.wait_for_selector('#dij[open]');assert pg.evaluate("document.querySelector('#slika').naturalWidth")==1080
    if SL:
        import base64;(SL/'dijeli.jpg').write_bytes(base64.b64decode(pg.get_attribute('#slika','src').split(',')[1]))
    pg.click('#dij-x');pg.clock.fast_forward(3*3600*1000+30000);assert 'Mreža #2' in pg.inner_text('#g-n') and pg.locator('.cell.ok').count()==0   # ponoć u Zagrebu
    play(GR['d'][1]);assert 'mreža: 2' in pg.inner_text('#sub');pg.clock.fast_forward(48*3600*1000);assert 'mreža:' not in pg.inner_text('#sub')
    pg.click('nav [data-m="a"]');print(pg.inner_text('#a-t'),'|',pg.inner_text('#a-r'));slika(pg,'album')
    # serija: rješava iz baze, pa namjerno griješi; pa istek vremena
    from sys import path;path.insert(0,str(K/'alati'));import os;os.chdir(K/'alati');from parovi import ima
    e=nova();e.clock.install();e.goto(U,wait_until='domcontentloaded');e.click('nav [data-m="s"]');slika2=lambda n:SL and (e.clock.run_for(400),e.screenshot(path=str(SL/f'{n}.png')));slika2('serija0');e.click('#s-go')
    import subprocess
    IME=json.loads(subprocess.check_output(['node','-e',"const s=require('fs').readFileSync('src.html','utf8'),a=s.indexOf('const KRED='),b=s.indexOf('for(const p of PL){');const KD=JSON.parse(require('fs').readFileSync('klubovi.json')),KL=Object.keys(KD).map(Number);console.log(JSON.stringify(eval('(()=>{'+s.slice(a,b)+';return F})()').map(f=>f?.n)))"]))
    # svako ime u bazi mora se moći naći kad se upiše cijelo
    e.click('button.cell >> nth=0');nema=e.evaluate("n=>{const q=document.querySelector('#q'),o=[];for(const x of n){q.value=x;q.dispatchEvent(new Event('input'));if(![...document.querySelectorAll('#hits button span')].some(s=>s.textContent===x))o.push(x)}q.value='';q.dispatchEvent(new Event('input'));return o}",[q[0] for q in PL]);assert not nema,(len(nema),nema[:20]);e.click('#shut')
    us=set()
    def uvjeti(): h=[IME.index(x.strip()) for x in e.locator('.hd span').all_inner_texts()];return h[:3],h[3:]
    for k in range(20):
        c,rr=uvjeti();i=k%9;n=next(q[0] for q in PL if ima(q,rr[i//3]) and ima(q,c[i%3]) and q[0] not in us and jed(q));us.add(n);upisi(e,i,n)
        if k==13: e.click('button.cell >> nth=0');e.fill('#q','per');assert 'cijelo prezime' in e.inner_text('#hits');e.fill('#q','peric');assert e.locator('#hits button').count()>5;slika2('unos');e.click('#shut');slika2('serija')
    assert 'Pogođeno: 20' in e.inner_text('#g-n') and '3. mreža' in e.inner_text('#left'),e.inner_text('#dan')
    ziv=lambda:e.get_attribute('.ziv','aria-label')
    for z in (3,2,1):
      assert ziv()==f'Životi: {z} od 3',ziv();c,rr=uvjeti();n=next(q[0] for q in PL if not ima(q,rr[0]) and sifre(q) and not q[4]>>11&1 and q[0] not in us and jed(q));upisi(e,0,n) if e.locator('button.cell[data-i="0"]').count() else upisi(e,8,next(q[0] for q in PL if not ima(q,rr[2]) and sifre(q) and not q[4]>>11&1 and q[0] not in us and jed(q)))
    assert 'promašaj' in M(e) and '20' in e.inner_text('.broj') and 'Moglo je' in e.inner_text('#end');slika2('kraj');e.click('#end button:has-text("Podijeli")');e.wait_for_selector('#dij[open]')
    if SL: import base64;(SL/'dijeliS.jpg').write_bytes(base64.b64decode(e.get_attribute('#slika','src').split(',')[1]))
    e.click('#dij-x');e.click('#opet');assert 'Pogođeno: 0' in e.inner_text('#g-n');e.click('button.cell >> nth=0');e.clock.run_for(31000);assert 'Isteklo' in M(e) and '2 života' in M(e) and not e.is_visible('#dlg') and '2 od 3' in ziv();e.clock.run_for(52000);assert e.is_visible('.broj')
    e.click('nav [data-m="a"]');assert e.inner_text('#a-t').startswith(f'20 od {len(dohvatljivi())}'),e.inner_text('#a-t');slika2('album2')
    e.click('nav [data-m="h"]');e.click('button[data-m="t"]');z=e.inner_text('.cet').split();assert '20' in z and '20' == z[z.index('serije')+1],z;assert '5 promašaja' in e.inner_text('.cet') or '6 promašaja' in e.inner_text('.cet'),z;assert e.locator('.pan svg').count()>=5;slika2('statistika')
    # nagrade i lov
    BA="Object.keys(JSON.parse(localStorage['mreza-2']).al).length"
    e.click('nav [data-m="h"]');assert 'čeka' in e.inner_text('#h-nag'),e.inner_text('#h-nag');e.click('[data-m="n"]');n0=e.evaluate(BA);slika2('nagrade');e.click('.sp >> nth=0',force=True);slika2('paketic');e.click('#pak-v',force=True);e.clock.run_for(4000);assert e.locator('#pak-s .sl').count()==3 and e.locator('#pak-s .t3').count()>=1;slika2('otvoren');e.click('#pak-x');assert e.evaluate(BA)==n0+3
    e.click('nav [data-m="a"]');e.click('#a-k [data-k="86"]');slika2('album3');e.click('#lov');assert 'HAŠK' in e.inner_text('.hd >> nth=3') and 'HAŠK' in e.inner_text('#left');slika2('lov');e.click('#quit');e.click('#opet');assert 'HAŠK' in e.inner_text('.hd >> nth=3')
    # dvoboj na jednom mobitelu
    d=nova();d.goto(U,wait_until='domcontentloaded');d.wait_for_timeout(500);d.evaluate('Math.random=()=>0');g=GR['p'][0];u=set();d.click('nav [data-m="x"]');slika(d,'postavke');d.fill('#ime','Mate');d.click('#d-duo')
    c0=next(i for i in range(9) if len({T(q) for q in PL if ima(q,g[0][i//3]) and ima(q,g[1][i%3]) and jed(q)})==3)
    upisi(d,c0,nadi(g,c0,u,1));assert d.locator('.o1').count()==1
    d.click(f'button.cell[data-i="{c0}"]');d.fill('#q',nadi(g,c0,u,1));d.click('#hits button:not([disabled]) >> nth=0');assert 'rjeđa' in d.inner_text('#cilj');d.click('#shut')
    upisi(d,c0,nadi(g,c0,u,3));assert 'prelijepi' in M(d) and d.locator('.o2').count()==1 and d.locator(f'button.cell[data-i="{c0}"]').count()==0;slika(d,'dvoboj')
    red=[i for i in range(9) if i//3!=c0//3][:3]
    for k,i in enumerate(red):
        upisi(d,i,nadi(g,i,u,3))
        if k<2: d.click('#quit')
    assert 'Mate pobjeđuje!' in d.inner_text('#end') and 'Tri sličice' in d.inner_text('#end');d.wait_for_timeout(1700);slika(d,'pobjeda');d.click('#revans');assert 'Crveni počinje' in M(d);d.click('#mod')
    # računalo: odigra potez; tri isteka zaredom su poraz
    r=nova();r.clock.install();r.goto(U,wait_until='domcontentloaded');r.click('nav [data-m="x"]');r.click('[data-l="2"]');r.click('#d-bot')
    for _ in range(8):
        if r.is_visible('#end'): break
        r.clock.run_for(50000)
    print(r.inner_text('#end h2'),'|',M(r));assert r.is_visible('#end') and r.locator('.o2').count()>=1
    for w in (320,375,768):
        for g in (pg,d,r,e):
            g.set_viewport_size({'width':w,'height':780})
            for m in 'sxah':
                g.click(f'nav [data-m="{m}"]');s=g.evaluate('document.documentElement.scrollWidth');assert s<=w,(w,m,s)
    assert not er,er;print('SVE U REDU')
