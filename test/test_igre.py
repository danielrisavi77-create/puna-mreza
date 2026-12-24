from playwright.sync_api import sync_playwright
import json,datetime,re,pathlib
K=pathlib.Path(__file__).resolve().parent.parent
PL=json.load(open(K/'alati/players.json'));GR=json.load(open(K/'alati/grids.json'))
def answers(g):
    u=set();o=[]
    for a in g[0]:
        for b in g[1]:
            p=next(p for p in PL if p[4]>>a&1 and p[4]>>b&1 and p[0] not in u and sum(q[0]==p[0] for q in PL)==1);u.add(p[0]);o.append(p[0])
    return o
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':375,'height':780},timezone_id='America/New_York');pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026,12,24,20,0,tzinfo=datetime.timezone.utc))
    U=(K/'index.html').as_uri()
    pg.goto(U,wait_until='domcontentloaded')
    # stari spremljeni napredak iz prve verzije
    pg.evaluate("""localStorage.setItem('mreza-1',JSON.stringify({m:0,g:[{f:['Marko Livaja|1993',null,null,null,null,null,null,null,null],n:1,quit:false},{f:Array(9).fill(null),n:0,quit:false},{f:Array(9).fill(null),n:0,quit:false}]}));localStorage.removeItem('mreza-2')""")
    pg.reload();pg.click('[data-m="p"]');print('staro spremljeno:',pg.locator('.cell.ok').all_inner_texts());pg.click('[data-m="d"]')
    pg.wait_for_timeout(700)
    def play(g,miss=False):
        if miss:
            pg.click('.cell[data-i="0"]');pg.fill('#q','miura');pg.click('#hits button');print(pg.inner_text('#msg'),'|',pg.inner_text('#rep'))
        for i,n in enumerate(answers(g)):
            pg.click(f'.cell[data-i="{i}"]');pg.fill('#q',n);pg.click('#hits button:not([disabled]) >> nth=0')
            assert 'gol' in pg.inner_text('#msg') or 'puna' in pg.inner_text('#msg'),(n,pg.inner_text('#msg'))
    print(pg.inner_text('#sub'));play(GR['d'][0],True);print(pg.inner_text('#sub'),'|',pg.locator('#end p').first.inner_text())
    # ponoć u Zagrebu dok je stranica otvorena: 23:00 UTC
    pg.clock.fast_forward(3*3600*1000+30000);print('nakon ponoci:',pg.inner_text('#sub'));play(GR['d'][1]);print(pg.inner_text('#sub'))
    pg.clock.fast_forward(48*3600*1000);print('preskocen dan:',pg.inner_text('#sub'))
    pg.click('[data-m="p"]');pg.click('#reset');print(pg.inner_text('#sub'),pg.is_visible('#reset'));play(GR['p'][1]);pg.click('#reset');print(pg.inner_text('#sub'))
    seen=set()
    for k in range(3,30): pg.click('#reset')
    print('sirina',pg.evaluate('document.documentElement.scrollWidth'),er)
