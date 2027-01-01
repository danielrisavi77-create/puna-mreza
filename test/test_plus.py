# Plus od kraja do kraja s lažnim Stripeom: db/tests/postavi.sh pa python3 test/test_plus.py [mapa za slike]
from playwright.sync_api import sync_playwright
import psycopg2,json,os,sys,pathlib,subprocess,time,hmac,hashlib,threading,http.server as H,urllib.request,urllib.error,urllib.parse
K=pathlib.Path(__file__).resolve().parent.parent;SL=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None;os.chdir(K/'alati');sys.path.insert(0,'.');from parovi import PL,ima
A=psycopg2.connect('host=/tmp/pg port=5433 user=postgres dbname=mreza');A.autocommit=True;A=A.cursor()
def q(s,*a): A.execute(s,a);return A.fetchone() if A.description else None
q("create or replace function public.zg_today() returns date language sql stable as $$ select (now() at time zone 'Europe/Zagreb')::date + 3 $$")
q("alter table runs alter created_at set default now()+interval '3 days'")
SUB={'object':'subscription','id':'sub_1','customer':'cus_1','status':'active','start_date':int(time.time())-86400,'cancel_at_period_end':False,'metadata':{},'items':{'data':[{'current_period_end':int(time.time())+30*86400}]}};TR=[]
class St(H.BaseHTTPRequestHandler):
    log_message=lambda *a:None
    def odg(s,o): b=json.dumps(o).encode();s.send_response(200);s.end_headers();s.wfile.write(b)
    def do_GET(s): TR.append((s.path,None));s.odg(SUB)
    def do_DELETE(s): TR.append((s.path,'DELETE'));SUB.update(status='canceled',ended_at=int(time.time())-5);s.odg(SUB)
    def do_POST(s):
        if s.path=='/emails': MAIL.append(json.loads(s.rfile.read(int(s.headers['content-length']))));s.send_response(500 if PADA else 200);s.end_headers();s.wfile.write(b'{}');return
        t=dict(urllib.parse.parse_qsl(s.rfile.read(int(s.headers['content-length'])).decode()));TR.append((s.path,t,s.headers['authorization']));s.odg({'url':U+('/?plus=hvala' if 'checkout' in s.path else '/?plus=1')})
MAIL=[];PADA=[];U='http://localhost:8788';st=H.ThreadingHTTPServer(('localhost',0),St);threading.Thread(target=st.serve_forever,daemon=True).start()
sv=subprocess.Popen(['node',str(K/'server/lokalno.mjs')],env={**os.environ,'DATABASE_URL':'postgresql://postgres@localhost/mreza?host=/tmp/pg&port=5433','SESSION_SECRET':'x'*40,'STRIPE_API':f'http://localhost:{st.server_port}','STRIPE_KEY':'sk_test_x','RESEND_API':f'http://localhost:{st.server_port}','RESEND_KEY':'re_x','POSTA_OD':'igra@primjer.hr','STRIPE_CIJENA':'price_x','STRIPE_WEBHOOK':'whsec_x','STRANICE':U});time.sleep(1.5)
def kuka(tip,obj,tajna='whsec_x',t=None):
    b=json.dumps({'type':tip,'data':{'object':obj}});t=t or int(time.time());v=hmac.new(tajna.encode(),f'{t}.{b}'.encode(),hashlib.sha256).hexdigest()
    try: return urllib.request.urlopen(urllib.request.Request(U+'/api/stripe',b.encode(),{'content-type':'application/json','stripe-signature':f't={t},v1={v}'})).status
    except urllib.error.HTTPError as e: return e.code
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch();er=[];p=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2).new_page();p.on('pageerror',lambda e:er.append(str(e)));slika=lambda n:SL and (p.wait_for_timeout(400),p.screenshot(path=str(SL/f'{n}.png'),full_page=True))
        p.clock.install(time=time.time()+3*86400)
        def otvori(): p.goto(U,wait_until='domcontentloaded');p.wait_for_timeout(700)
        otvori();assert not p.is_visible('#h-plus');print('ugašen Plus se ne vidi')
        serija=lambda:(p.click('nav [data-m="s"]'),p.click('#s-go'),p.wait_for_selector('button.cell'),p.click('#quit'),p.wait_for_selector('#opet'))
        for _ in range(6): serija()
        q("update postavke set plus=true");q("delete from runs where id>(select min(id) from runs)");otvori();assert p.is_visible('#h-plus')
        for i in range(4): serija()
        u=q('select user_id from runs limit 1')[0];p.click('nav [data-m="s"]');assert 'Potrošio' in p.inner_text('#s-r'),(p.inner_text('#s-r'),q('select count(*),min(id),max(id) from runs'),q('select plus_stanje()'));p.click('#s-go');p.wait_for_selector('.uspo');assert 'svih 5' in p.inner_text('#p-b');slika('plus');print('šesta serija traži Plus')
        p.click('#p-b .b.z');p.wait_for_timeout(1500);assert TR[-1][0]=='/v1/checkout/sessions' and TR[-1][1]['subscription_data[metadata][uid]']==u and TR[-1][1]['managed_payments[enabled]']=='true' and TR[-1][2]=='Bearer sk_test_x'
        SUB['metadata']={'uid':u};S={'object':'checkout.session','subscription':'sub_1'}
        assert kuka('checkout.session.completed',S,'krivo')==400 and kuka('checkout.session.completed',S,t=int(time.time())-900)==400 and q('select count(*) from plus')[0]==0;print('lažne i stare poruke odbijene')
        assert kuka('checkout.session.completed',S)==200;p.wait_for_selector('text=Plus je uključen',timeout=15000);print('kupnja se sama prikaže');p.wait_for_function("document.querySelectorAll('.stare button').length>=3");slika('stare')
        p.click('.stare button >> nth=-2');p.wait_for_selector('button.cell');assert '2. kolo' in p.inner_text('#left') and 'Stara mreža' in p.inner_text('#sub')
        g=json.load(open('grids.json'))['d'][1];us=set()
        for i in range(9):
            n=next(x[0] for x in PL if ima(x,g[0][i//3]) and ima(x,g[1][i%3]) and x[0] not in us and sum(y[0]==x[0] for y in PL)==1);us.add(n);p.click(f'button.cell[data-i="{i}"]');p.fill('#q',n);p.click('#hits button:not([disabled]) >> nth=0');p.wait_for_function(f"document.querySelectorAll('.cell.ok').length=={i+1}")
        assert 'Puna mreža!' in p.inner_text('#end');p.wait_for_selector('.sol');s,t=q('select stickers,tries from race where user_id=%s',u);al=q('select count(*) from album where user_id=%s',u)[0];assert al>=8 and s==0 and t==0,(al,s,t);print('stara mreža puni album, ne utrku')
        p.click('nav [data-m="s"]');assert 'zatvorena' in p.inner_text('#s-r');p.click('#s-go');p.wait_for_selector('button.cell');assert 'izvan utrke' in p.inner_text('#left')
        rr,cc=q('select r,c from runs where why is null');n=next(x[0] for x in PL if ima(x,rr[0]) and ima(x,cc[0]) and sum(y[0]==x[0] for y in PL)==1);p.wait_for_timeout(1100);p.click('button.cell[data-i="0"]');p.fill('#q',n);p.click('#hits button:not([disabled]) >> nth=0');p.wait_for_selector('.cell.ok');assert q('select stickers,tries from race where user_id=%s',u)==(0,0);p.click('#quit');p.wait_for_selector('#opet');print('šesta serija igra se izvan utrke')
        q("select set_config('request.jwt.claim.sub',%s,false)",u)
        try: q('select delete_me()');assert 0
        except psycopg2.Error as e: assert 'prvo_otkazi' in str(e)
        q("select stick(%s,(select player from album where user_id=%s limit 1),'serija')",u,u);assert q('select stickers from race where user_id=%s',u)[0]==1
        SUB['cancel_at_period_end']=True;assert kuka('customer.subscription.updated',SUB)==200 and q('select otkazan from plus')[0]
        SUB['status']='canceled';SUB['ended_at']=int(time.time())-5;assert kuka('customer.subscription.deleted',SUB)==200;otvori();p.click('#h-plus');p.wait_for_selector('.uspo');print('nakon isteka opet besplatno')
        # raskid: nova pretplata, dva koraka, potvrda, pa ponovljena izjava i istekli rok
        SUB.update(id='sub_2',status='active',cancel_at_period_end=False,ended_at=None);S['subscription']='sub_2';assert kuka('checkout.session.completed',S)==200
        otvori();p.click('#h-plus');p.wait_for_selector('#raskid');assert 'Raskid ugovora' in p.inner_text('#raskid');slika('raskid1');p.click('#raskid');p.fill('#ras [name=ime]','Ana Anić');p.fill('#ras [name=email]','krivo');p.click('#ras button');p.wait_for_function("document.querySelector('#ras [role=status]').textContent.includes('ispravan')");assert not MAIL and q('select count(*) from raskidi')[0]==0
        slika('raskid2');assert 'Potvrditi raskid ugovora' in p.inner_text('#ras button');PADA.append(1);p.fill('#ras [name=email]','ana@primjer.hr');p.click('#ras button');p.wait_for_selector('#ras-ok');assert 'nije otišao' in p.inner_text('#ras-ok') and q('select otkazano,poslano from raskidi')==(True,False);PADA.clear()
        assert ('/v1/subscriptions/sub_2','DELETE') in TR and not q('select vrijedi>now() from plus where user_id=%s',u)[0]
        pm=p.evaluate("localStorage.getItem('mreza-pm')")
        def ras(d):
            try: return 200,json.load(urllib.request.urlopen(urllib.request.Request(U+'/api/plus_raskid',json.dumps(d).encode(),{'content-type':'application/json','x-pm':pm})))
            except urllib.error.HTTPError as e: return e.code,json.load(e)
        at=q('select at from raskidi');k,o=ras({'ime':'Ana Anić','kupnja':'Plus','email':'druga@primjer.hr'});assert k==200 and o['data']['poslano'] and MAIL[-1]['to']==['ana@primjer.hr'] and 'Izjava primljena' in MAIL[-1]['text'] and q('select at from raskidi')==at and sum(x[1]=='DELETE' for x in TR)==1
        assert json.loads(q('select raskidi_popis()')[0])[0][0]=='Ana Anić';slika('raskid3');print('raskid: izjava, otkaz, potvrda, ponavljanje')
        SUB.update(id='sub_3',status='active',ended_at=None,start_date=int(time.time())-20*86400);S['subscription']='sub_3';assert kuka('checkout.session.completed',S)==200;otvori();p.click('#h-plus');p.wait_for_selector('text=Plus je uključen');assert not p.query_selector('#raskid');assert ras({'ime':'Ana Anić','kupnja':'Plus','email':'a@b.hr'})==(400,{'error':'rok_raskida'});print('nakon roka nema raskida')
        for f in ('raskid_upisi','raskid_stanje','raskidi_popis','plus_od','plus_upisi','plus_kupac','ima_plus'):
            r=urllib.request.Request(U+'/api/'+f,b'{}',{'content-type':'application/json'})
            try: urllib.request.urlopen(r);assert 0,f
            except urllib.error.HTTPError as e: assert e.code==404
        assert not er,er;print('SVE U REDU')
finally: sv.kill()
