import json,os,pravno
from parovi import PL,parovi,dohvatljivi,KLUBOVI,ima,sifre,des
D=dohvatljivi().values();s=open('src.html').read().replace('__SLOVA__',pravno.SLOVA).replace('__PRAVNO__',str(pravno.GOTOVO).lower());J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def r(t,a,b): assert t.count(a)==1,a;return t.replace(a,b)
s=r(s,'/*GODINE*/{}',J(json.load(open('godine2026.json'))))
T=lambda p:1 if p[3]>=12 else 2 if p[3]>=4 else 3
PRIMJER=['Dejan Lovren|1989','Bledi Shkëmbi|1979','Branko Kraljević|1949']  # sličice u uputama
I={f'{p[0]}|{p[2]}':[sifre(p),T(p)] for p in D if sifre(p)};PRIMJER=[k if k in I and I[k][1]==t else next(q for q in I if I[q][1]==t) for t,k in enumerate(PRIMJER,1)]
s=r(s,'/*TOT*/[0,{},{},{}]',J([len(D),{k:sum(bool(ima(p,k)) for p in D) for k in KLUBOVI},{k:sum(des(p[2])==k for p in D) for k in range(32,40)},{t:sum(T(p)==t for p in D) for t in(1,2,3)}]));s=r(s,'/*INFO0*/{}',J({k:I[k] for k in PRIMJER}))
s=r(s,'/*KLUBOVI*/{}',J({k:v[:6] for k,v in KLUBOVI.items()}))
s=r(s,"/*SEZONA*/{ime:'',stanje:'',igraci:[]}",J(json.load(open('sezona.json'))))
G=json.load(open('grids.json'));P={};A="const LINK='',ONLINE=false,API='',GID='';"
for (a,b),v in parovi().items(): P.setdefault(a,{})[b]=v
# prototip bez servera zna sve odgovore; javna stranica dobiva samo imena i godine
o=r(r(r(s,'/*PLAYERS*/[]',J([[*p[:4],p[4]&0x7fffffff,p[4]>>32] for p in PL])),'/*GRIDS*/{d:[],p:[]}',J(G)),'/*PAR*/{}',J(P))
open('../index.html','w').write(r(o.replace('__M__','docs/m/').replace('__SVIJET__','docs/svijet.html'),A,"const LINK='https://claude.ai/artifact/82Vyb6ysx5tdC1NxpgmW4p',ONLINE=false,API='',GID='';"))
API=open('api.txt').read().strip() if os.path.exists('api.txt') else '';GID=open('google.txt').read().strip() if os.path.exists('google.txt') else ''
o=r(r(r(s,'/*PLAYERS*/[]',J([[p[0],p[1],p[2]] for p in PL])),'/*GRIDS*/{d:[],p:[]}',J({'d':G['d'],'p':[]})),'/*PAR*/{}','{}')
os.makedirs('../docs',exist_ok=True)
open('../docs/index.html','w').write(r(o.replace('__M__','m/').replace('__SVIJET__','svijet.html'),A,f"const LINK=location.origin+location.pathname.replace(/\\/$/,''),ONLINE=true,API=location.hostname==='localhost'?'':'{API}',GID='{GID}';"))
open('../docs/pregled.html','w').write(open('pregled.html').read().replace('__SLOVA__',pravno.SLOVA).replace('__M__','m/').replace('__API__',API))

pravno.stranice('../docs')
