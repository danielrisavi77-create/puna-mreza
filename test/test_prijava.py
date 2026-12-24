# Prijava Googleom s vlastitim ključem umjesto Googleovog, posjeti i pregled: db/tests/postavi.sh pa python3 test/test_prijava.py [mapa za slike]
from playwright.sync_api import sync_playwright
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes
import psycopg2,json,os,sys,pathlib,subprocess,time,base64,hashlib,threading,http.server as H,urllib.request,urllib.error,random
K=pathlib.Path(__file__).resolve().parent.parent;SL=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
A=psycopg2.connect('host=/tmp/pg port=5433 user=postgres dbname=mreza');A.autocommit=True;A=A.cursor()
def q(s,*a): A.execute(s,a);return A.fetchone() if A.description else None
b6=lambda b:base64.urlsafe_b64encode(b).rstrip(b'=').decode();ks=rsa.generate_private_key(65537,2048);ks2=rsa.generate_private_key(65537,2048);n=ks.public_key().public_numbers();I=lambda x:b6(x.to_bytes((x.bit_length()+7)//8,'big'))
def token(sub='1000001',aud='moj-id',exp=3600,k=ks,iss='https://accounts.google.com',alg='RS256'):
    t=int(time.time());d=b6(json.dumps({'alg':alg,'kid':'k1'}).encode())+'.'+b6(json.dumps({'sub':sub,'aud':aud,'iss':iss,'iat':t,'exp':t+exp}).encode());return d+'.'+b6(k.sign(d.encode(),padding.PKCS1v15(),hashes.SHA256()))
class C(H.BaseHTTPRequestHandler):
    log_message=lambda *a:None
    def do_GET(s): s.send_response(200);s.end_headers();s.wfile.write(json.dumps({'keys':[{'kty':'RSA','kid':'k1','alg':'RS256','n':I(n.n),'e':I(n.e)}]}).encode())
ce=H.ThreadingHTTPServer(('localhost',0),C);threading.Thread(target=ce.serve_forever,daemon=True).start();U='http://localhost:8788';KLJUC='probni-kljuc-za-pregled-1234'
sv=subprocess.Popen(['node',str(K/'server/lokalno.mjs')],env={**os.environ,'DATABASE_URL':'postgresql://postgres@localhost/mreza?host=/tmp/pg&port=5433','SESSION_SECRET':'x'*40,'GOOGLE_ID':'moj-id','GOOGLE_CERTS':f'http://localhost:{ce.server_port}','PREGLED':hashlib.sha256(KLJUC.encode()).hexdigest(),'POSJET_TEST':'1'});time.sleep(1.5)
def api(f,b={},pm=None,ua='Mozilla/5.0 Test'):
    try: r=urllib.request.urlopen(urllib.request.Request(U+'/api/'+f,json.dumps(b).encode(),{'content-type':'application/json','user-agent':ua,**({'x-pm':pm} if pm else {})}));return json.load(r)
    except urllib.error.HTTPError as e: return json.load(e)
try:
    for n_,t in (('krivi potpis',token(k=ks2)),('tuđa aplikacija',token(aud='drugi')),('isteklo',token(exp=-600)),('drugi izdavač',token(iss='https://zlo.example')),('bez algoritma',token(alg='none')),('smeće','a.b.c'),('prazno',None)): assert api('google',{'token':t})=={'error':'losa_prijava'},n_
    assert q('select count(*) from prijave')[0]==0;print('krivotvorene prijave odbijene')
    a=api('run_start')['pm'];ua=a.split('.')[0];c=api('run_start')['pm'];uc=c.split('.')[0];pl=[r for r in (q("select array_agg(id) from (select id from players where alb and mask&15<>0 order by fame desc limit 30) x")[0])]
    for x in pl[:20]: q("select stick(%s,%s,'serija')",ua,x)
    for x in pl[10:30]: q("select stick(%s,%s,'serija')",uc,x)
    q("select stick(%s,(select id from players where alb and tier(fame)=3 limit 1),'paket')",uc);q("select zabiljezi(%s,5,1,0,9)",ua);q("select zabiljezi(%s,7,2,0,8)",uc);q("select tried(%s,30)",ua);q("select tried(%s,25)",uc);q("update race set best=12 where user_id=%s",uc)
    q("insert into profiles(id,nick,klub) values(%s,'Mate','hajduk')",uc);q("insert into games(user_id,day,fields,done) values(%s,zg_today(),9,true)",uc)
    r=api('google',{'token':token()},a);assert r['pm'].split('.')[0]==ua and api('prijavljen',{},r['pm'])['data'] is True
    r=api('google',{'token':token()},c);assert r['pm'].split('.')[0]==ua,'drugi mobitel dobiva isti račun'
    assert q('select stickers,tries,best from race where user_id=%s',ua)==(30,55,12) and q('select count(*) from album where user_id=%s',ua)[0]==31 and q('select ok,ne from dnevno where user_id=%s',ua)==(12,3) and q('select nick from profiles where id=%s',ua)==('Mate',) and q('select fields from games where user_id=%s',ua)==(9,) and q('select count(*) from auth.users where id=%s',uc)[0]==0;print('dva mobitela spojena bez gubitka')
    assert api('my_album',{},c)['data'] in ([],None);r=api('google',{'token':token()});assert r['pm'].split('.')[0]==ua
    r=api('google',{'token':token(sub='2000002')},r['pm']);assert r['pm'].split('.')[0]!=ua and q('select stickers from race where user_id=%s',ua)[0]==30;print('drugi račun ne dira prvi')
    for i in range(3): api('posjet',{'izvor':'Instagram.com'},ua='Mozilla A')
    api('posjet',{'izvor':'<script>x'},ua='Mozilla B');assert q('select count(*) from posjeti')[0]==2 and q("select count(*) from posjeti where izvor ~ '[<>]'")[0]==0
    assert api('pregled',{'kljuc':'x'})=={'error':'krivi_kljuc'} and api('pregled')=={'error':'krivi_kljuc'};R=random.Random(3)
    for k in range(60):
        u=q("insert into auth.users(created_at) values(now()-%s*interval '1 day') returning id",R.randint(0,28))[0];p0=R.randint(0,28)
        for d in range(p0+1):
            if d==0 or R.random()<.28: q("insert into dnevno(user_id,day,ok,ne,serije) values(%s,zg_today()-%s,%s,3,%s) on conflict (user_id,day) do update set ok=excluded.ok",u,p0-d,R.randint(1,30),R.randint(1,5));q("insert into runs(user_id,r,c,until,why,hits,lvl,created_at) values(%s,'{0,1,2}','{4,5,6}',now(),%s,%s,%s,now()-%s*interval '1 day')",u,R.choice(['promasaj','promasaj','vrijeme','kraj']),h:=int(R.expovariate(.18)),1+h//9,p0-d)
    for d in range(30):
        for v in range(R.randint(8,14)+(30-d)): q("insert into posjeti(day,trag,izvor) values(zg_today()-%s,%s,%s) on conflict do nothing",d,f'{d}-{v}',R.choice(['','','instagram.com','whatsapp','index.hr','izazov']))
    with sync_playwright() as pw:
        b=pw.chromium.launch();er=[];x=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2);p=x.new_page();p.on('pageerror',lambda e:er.append(str(e)))
        html=(K/'docs/index.html').read_text();import re;html=re.sub(r"GID='[^']*'","GID='moj-id'",html);p.route(U+'/',lambda r:r.fulfill(body=html,content_type='text/html'));p.route('https://accounts.google.com/gsi/client',lambda r:r.fulfill(body="window.google={accounts:{id:{initialize(o){this.o=o},renderButton(e){const b=document.createElement('button');b.textContent='Prijava putem Googlea';b.id='gg';b.style.cssText='background:#fff;color:#1f1f1f;min-height:40px;padding:0 16px;border-radius:4px';b.onclick=()=>this.o.callback({credential:window.TOK});e.append(b)}}}}",content_type='text/javascript'))
        p.goto(U,wait_until='domcontentloaded');p.wait_for_timeout(600);p.click('nav [data-m="a"]');p.wait_for_selector('#gg');SL and p.screenshot(path=str(SL/'prijava.png'))
        p.evaluate('t=>{window.TOK=t}',token());p.click('#gg');p.wait_for_selector('text=Album je na sigurnom');assert '31 od' in p.inner_text('#a-t'),p.inner_text('#a-t');print('prijava na novom mobitelu vraća album')
        g=b.new_context(viewport={'width':1200,'height':900}).new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto(U+'/pregled.html#k=krivi-kljuc-koji-ne-radi-123');g.wait_for_selector('#f:visible');g.fill('#k',KLJUC);g.click('#f button');g.wait_for_selector('.b b');assert 'k=' not in g.url;SL and g.screenshot(path=str(SL/'pregled.png'),full_page=True);assert not er,er
    print('SVE U REDU')
finally: sv.kill()
