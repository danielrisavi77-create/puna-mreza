# Je ili nije: isti kod daje iste igrače, točan odgovor boduje, izazov i stol rade
from playwright.sync_api import sync_playwright
import threading,functools,pathlib,http.server as H
class T(H.SimpleHTTPRequestHandler): log_message=lambda *a:None
K=pathlib.Path(__file__).resolve().parent.parent;s=H.ThreadingHTTPServer(('localhost',0),functools.partial(T,directory=str(K)));threading.Thread(target=s.serve_forever,daemon=True).start();U=f'http://localhost:{s.server_port}/'
with sync_playwright() as p:
    b=p.chromium.launch();er=[];g=b.new_page(viewport={'width':390,'height':844});g.on('pageerror',lambda e:er.append(str(e)));g.clock.install();g.goto(U+'index.html?je=abc123.12.Marko',wait_until='domcontentloaded')
    assert 'Marko je pogodio 12' in g.inner_text('#j-b')
    def igra(prijedi):
        r=[]
        for i in range(12):
            r.append((g.inner_text('.jk .ime'),g.inner_text('#j-p')));n=int(g.inner_text('#j-n'));g.click('.jda' if prijedi else '.jne');g.clock.run_for(60);m=int(g.inner_text('#j-n'));assert m in(n,n+1);t.append(m-n);g.clock.run_for(1300)
        g.clock.run_for(70000);return r
    t=[];g.click('#j-go');A=igra(True);da=t[:];assert 'Marko je bolji' in g.inner_text('#j-b') or 'Pobijedio' in g.inner_text('#j-b')
    g.click('text=Daj mobitel sljedećem');g.fill('#j-ime','Ana');g.click('button:text-is("Dalje")');t.clear();B=igra(False)
    assert A==B,'isti redoslijed';assert all(x+y==1 for x,y in zip(da,t)),'JE i NIJE su suprotni';assert 'Ana' in g.inner_text('#j-b') and 'Ti' in g.inner_text('#j-b')
    g.goto(U+'docs/index.html',wait_until='domcontentloaded');assert not g.is_visible('#h-je')   # na javnoj stranici još nije
    assert not er,er;print('SVE U REDU')
