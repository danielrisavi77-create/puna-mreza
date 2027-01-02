from pathlib import Path
import functools, threading, http.server as http, json, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'docs'
class Handler(http.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
players=json.loads((root/'svijet.json').read_text())
clubs={n:set(ids) for i,n,ids in json.loads((root/'klubovi-svijet.json').read_text())}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None)
    for width in [360,768,1366]:
        page=browser.new_page(viewport={'width':width,'height':844})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:%s/svijet.html'%server.server_port)
        page.wait_for_selector('#grid button')
        for mode in ['years','clubs']:
            page.click('#'+mode)
            if mode=='clubs':
                page.select_option('#choose','419')
                assert 'Dinamo Zagreb' in page.inner_text('#grid')
            assert page.locator('#grid button').count()==9
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            used=set()
            for b in page.locator('#grid button').all():
                pos,label=b.get_attribute('aria-label').split(' · ')
                idx=['Vratar','Obrana','Vezni red','Napad'].index(pos)
                def match(q,y):
                    if mode=='clubs':return q in clubs[label]
                    if label.startswith('Do'):return y<=1979
                    lo,hi=map(int,label.split('–'))
                    return lo<=y<=hi
                q,n,y,p,t=next(a for a in players if a[3]==idx and a[0] not in used and match(a[0],a[2]))
                b.click()
                page.fill('#query',n)
                btn=page.locator('#list button').first
                if btn.inner_text()!=n:btn=page.locator('#list button').filter(has_text='Q'+str(q)).first
                btn.click(timeout=3000)
                assert 'hit' in b.get_attribute('class'),(label,n)
                used.add(q)
            assert page.inner_text('#score')=='9 / 9'
            assert page.locator('#answers a').count()==9
        page.click('#next')
        page.click('#give')
        assert page.locator('#answers a').count()==9 and not errors
        page.click('#hnl')
        assert page.locator('#choose option').count()==11
        page.select_option('#choose','11083')
        assert page.locator('#grid button').count()==9
        page.click('#daily')
        assert '?dan=' in page.url
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        labels=page.locator('#grid button').evaluate_all(
            '(buttons) => buttons.map(b => b.getAttribute("aria-label"))')
        assert len(labels)==9
        wrong=next(b for b in page.locator('#grid button').all()
                   if not b.get_attribute('aria-label').startswith('Vezni red ·'))
        wrong.click()
        page.fill('#query','Q483837')
        page.locator('#list button').first.click()
        assert 'miss' in wrong.get_attribute('class')
        page.locator('#review button').filter(has_text='Ospori odluku').click()
        page.wait_for_selector('#review a')
        assert 'Q483837' in page.inner_text('#review')
        assert page.locator('#review a').count()>0
        page.click('#give')
        page.locator('#answers button').first.click()
        page.wait_for_selector('#answers > p:first-child a')
        page.wait_for_function("/nastupa|min ·/.test(document.querySelector('#answers').innerText)")
        from urllib.parse import unquote
        wa=unquote(page.locator('#wa').get_attribute('href'))
        assert 'whatsapp' in wa.lower() and 'Q483837' not in wa
        assert 'Luka Modrić' not in wa
        page.reload()
        page.wait_for_selector('#grid button')
        assert page.locator('#grid button').evaluate_all(
            '(buttons) => buttons.map(b => b.getAttribute("aria-label"))')==labels
        assert not errors
        print(width,'oba načina 9/9, predaja OK')
        page.close()
    browser.close()
server.shutdown()
