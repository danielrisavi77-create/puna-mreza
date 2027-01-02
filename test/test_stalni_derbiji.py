"""Lokalni test sučelja s kontroliranim odgovorima API-ja nakon alati/build.py."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'docs/index.html').read_text(encoding='utf-8')
SEZ = dict(klubovi=[dict(klub=k, z=z, n=n, m=i+1) for i,(k,z,n) in
                    enumerate([('dinamo',60,16),('rijeka',60,8),('hajduk',40,4)])],
           naslovi={}, do=2)
calls = []
gost = False
def respond(route):
    req = route.request
    if req.resource_type == 'document':
        return route.fulfill(content_type='text/html', body=HTML)
    if '/api/' not in req.url:
        return route.abort()
    fn = req.url.rsplit('/',1)[1]
    calls.append((fn,req.post_data_json))
    if fn == 'run_lov':
        return route.fulfill(status=503,json={'error':'mreza'})
    profile = None if gost else {'klub':'dinamo','nick':'Ivan'}
    data = dict(my_album=[], utrka=dict(sez=SEZ),my_state=dict(
        profile=profile,streak=0,game=dict(day=1,f=[None]*9,quit=False,n=0)))
    route.fulfill(json={'data':data.get(fn)})

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page = browser.new_page(permissions=['clipboard-read','clipboard-write'])
    page.set_default_timeout(5000)
    page.route('**/*',respond)
    page.add_init_script('navigator.share=undefined')
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    root='https://igra.test/'
    panel=page.locator('#z-b .derbi')
    for width in (320,768,1280):
        page.set_viewport_size(dict(width=width,height=844))
        page.goto(root+'?navijaj=dinamo&protiv=hajduk')
        panel.wait_for()
        assert panel.locator('.par b').all_text_contents()==['60','40']
        assert panel.locator('.stalni-par b').all_text_contents()==['60 : 40','60 : 0']
        assert 'Rijeka vodi za 60 bodova' in panel.locator('.stalni-par').nth(1).inner_text()

        assert 'Dinamo vodi za 20 bodova' in panel.inner_text()
        assert panel.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
        menu=panel.locator('select')
        assert not menu.locator('option[value="dinamo"],option[value="ostali"]').count()
        menu.select_option('rijeka')
        assert 'Izjednačeno' in panel.inner_text()
        page.click('#z-b #zovi')
        page.wait_for_selector('#z-b #zovi:text("Kopirano")')
        text=page.evaluate('navigator.clipboard.readText()')
        assert 'Dinamo 60 : 60 Rijeka' in text and '?navijaj=dinamo&protiv=rijeka' in text
        menu.select_option('osijek')
        assert '100 %' in panel.inner_text()
    panel.locator('button').click()
    page.wait_for_selector('.cell')
    assert ('run_lov',{'p_kod':900}) in calls
    assert 'izvan ljestvice' in page.inner_text('#msg')
    SEZ['klubovi']=[]
    gost = True
    page.goto(root+'?navijaj=rijeka&protiv=__proto__&gost=1')
    panel.wait_for()
    assert 'Tko će osvojiti prvi bod?' in panel.inner_text()
    assert panel.locator('.stalni-par b').all_text_contents()==['0 : 0','0 : 0']
    assert panel.locator('.stalni-par small').all_text_contents()==['Tko će osvojiti prvi bod?']*2

    assert panel.locator('select').input_value()=='osijek'
    assert page.locator('#z-klub').is_visible() and panel.locator('button').count()==0
    assert not errors,errors
    browser.close()
    print('Derbi: prikaz, bodovi, dijeljenje, gost i početak igre u redu.')
