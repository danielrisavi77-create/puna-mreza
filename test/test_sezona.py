# Ova sezona: mreže su rješive, pogodak puni album sezone, a veliki album, rekord i statistika ostaju netaknuti; radi i na javnoj stranici bez servera
from playwright.sync_api import sync_playwright
import threading,functools,json,pathlib,sys,http.server as H
class T(H.SimpleHTTPRequestHandler): log_message=lambda *a:None
K=pathlib.Path(__file__).resolve().parent.parent;s=H.ThreadingHTTPServer(('localhost',0),functools.partial(T,directory=str(K)));threading.Thread(target=s.serve_forever,daemon=True).start()
I=json.load(open(K/'alati/sezona.json'))['igraci'];N={int(k):v[0] for k,v in json.load(open(K/'alati/klubovi.json')).items()};SL=sys.argv[1] if len(sys.argv)>1 else None
U={'vratar':lambda x:x[4]==0,'branič':lambda x:x[4]==1,'vezni':lambda x:x[4]==2,'napadač':lambda x:x[4]==3,'nosi broj od 1 do 11':lambda x:0<x[5]<12,'nosi broj veći od 30':lambda x:x[5]>30,'igrao za A reprezentaciju':lambda x:x[6]==1,'stranac':lambda x:x[8]==1,'hrvatski igrač':lambda x:x[8]==0,'rođen 2005. ili kasnije':lambda x:x[1]>2004,'rođen 1996. ili ranije':lambda x:0<x[1]<1997,'prošao mlade momčadi kluba':lambda x:x[7]==1}
def moze(l):
    k,u=l.split(' + ');f=U.get(u) or (lambda x:u[len('prije je bio u klubu '):] in [N[q] for q in x[9]]);return [x for x in I if k in [N[q] for q in(x[3],*x[10])] and f(x)]
with sync_playwright() as p:
    b=p.chromium.launch()
    for st in('index.html','docs/index.html'):
        er=[];g=b.new_page(viewport={'width':390,'height':844});g.on('pageerror',lambda e:er.append(str(e)));g.goto(f'http://localhost:{s.server_port}/{st}');g.click('#h-sez');g.click('#z-go');svi=set();g.evaluate("window.__d=Date.now;let t=Date.now();Date.now=()=>t")
        for m in range(5):
            us=set();L=[g.locator('.cell').nth(i).get_attribute('aria-label') for i in range(9)];C=[moze(l) for l in L];red=sorted(range(9),key=lambda i:len(C[i]));assert all(len(c)>1 for c in C),(m,L)
            par={}
            def nadi(i,v):
                for x in C[i]:
                    n=(x[0],x[3])
                    if n in v: continue
                    v.add(n)
                    if n not in par or nadi(par[n],v): par[n]=i;return True
            assert all(nadi(i,set()) for i in red),'nema rješenja';ko={i:n for n,i in par.items()}
            for i in range(9):
                n=ko[i][0];g.click(f'button.cell[data-i="{i}"]');g.fill('#q',n.replace('"',''));g.locator('#hits button:not([disabled])',has_text=n).first.click();t=g.inner_text('#msg');assert 'promašaj' not in t,(L[i],n,t);svi.add(ko[i])
                if SL and m==0 and i==5: g.screenshot(path=SL+'/sez-mreza.png')
        assert g.inner_text('#l-pl').replace('\n','')=='45';z=g.evaluate("JSON.parse(localStorage.getItem('mreza-2'))");assert len(z['sz'])==len(svi) and z['al']=={} and z['best']==0 and not (z.get('st') or {}).get('serije'),z.get('st')
        g.click('#quit');assert 'Album sezone' in g.inner_text('#end') and 'utrku' not in g.inner_text('#end');g.click('text=Album sezone');g.wait_for_timeout(500)
        if SL: g.screenshot(path=SL+'/sez-album.png',full_page=True)
        g.evaluate("Date.now=window.__d");g.click('#z-je');g.click('#j-go');assert g.inner_text('#j-p').startswith('Igra li za ');o=0
        for i in range(6):
            n=g.inner_text('.jk .ime').replace('\n',' ');k=g.inner_text('#j-p')[11:-1];x=next(x for x in I if x[0].split()==n.split());da=N[x[3]][:3]==k[:3];g.click('.jda' if da else '.jne');o+=1;assert int(g.inner_text('#j-n'))==o,(n,k);g.wait_for_timeout(420)
        if SL: g.screenshot(path=SL+'/sez-je.png')
        assert not er,er;print(st,'u redu,',len(svi),'sličica')
print('SVE U REDU')
