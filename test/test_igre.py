# Igra bez servera: današnja mreža, album, dvoboj na jednom mobitelu i protiv računala
from playwright.sync_api import sync_playwright
import json,datetime,pathlib,sys
K=pathlib.Path(__file__).resolve().parent.parent;SL=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None
PL=json.load(open(K/'alati/players.json'));GR=json.load(open(K/'alati/grids.json'))
jed=lambda p:sum(q[0]==p[0] for q in PL)==1
T=lambda p:1 if p[3]>=12 else 2 if p[3]>=4 else 3
def nadi(g,i,u,t=None):
    a,b=g[0][i//3],g[1][i%3];p=next(p for p in PL if p[4]>>a&1 and p[4]>>b&1 and p[0] not in u and (not t or T(p)==t) and jed(p));u.add(p[0]);return p[0]
with sync_playwright() as p:
    b=p.chromium.launch();er=[]
    def nova(**k):
        c=b.new_context(viewport={'width':375,'height':780},**k);g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));return g
    def slika(g,n):
        if SL: g.wait_for_timeout(450);g.screenshot(path=str(SL/f'{n}.png'))
    U=(K/'index.html').as_uri();pg=nova(timezone_id='America/New_York');M=lambda g=None:(g or pg).inner_text('#msg')
    def upisi(g,i,n): g.click(f'button.cell[data-i="{i}"]');g.fill('#q',n);g.locator('#hits button:not([disabled])').filter(has=g.locator(f'span:text-is({json.dumps(n,ensure_ascii=False)})')).first.click()
    pg.clock.install(time=datetime.datetime(2026,12,24,20,0,tzinfo=datetime.timezone.utc));pg.goto(U,wait_until='domcontentloaded')
    pg.evaluate("""localStorage.setItem('mreza-1',JSON.stringify({m:0,g:[{f:['Marko Livaja|1993',...Array(8).fill(null)],n:1,quit:false}]}));localStorage.removeItem('mreza-2')""")
    pg.reload();assert 'prvu sličicu' in pg.inner_text('#h-txt'),pg.inner_text('#h-txt')   # stari napredak odmah u albumu
    pg.click('nav [data-m="d"]');pg.click('#mod');assert 'Livaja' in pg.inner_text('.cell.ok');pg.click('#mod')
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
    # dvoboj na jednom mobitelu
    d=nova();d.goto(U,wait_until='domcontentloaded');d.wait_for_timeout(500);d.evaluate('Math.random=()=>0');g=GR['p'][0];u=set();d.click('nav [data-m="x"]');slika(d,'postavke');d.fill('#ime','Mate');d.click('#d-duo')
    c0=next(i for i in range(9) if len({T(q) for q in PL if q[4]>>g[0][i//3]&1 and q[4]>>g[1][i%3]&1 and jed(q)})==3)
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
    print(r.inner_text('#end h2'),'|',M(r));assert r.is_visible('#end') and r.locator('.o2').count()>=2
    for w in (320,375,768):
        for g in (pg,d,r):
            g.set_viewport_size({'width':w,'height':780})
            for m in 'hxda':
                g.click(f'nav [data-m="{m}"]');s=g.evaluate('document.documentElement.scrollWidth');assert s<=w,(w,m,s)
    assert not er,er;print('SVE U REDU')
