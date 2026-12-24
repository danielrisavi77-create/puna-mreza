import json,os
from parovi import PL,parovi,dohvatljivi
D=dohvatljivi().values();s=open('src.html').read();J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def r(t,a,b): assert t.count(a)==1,a;return t.replace(a,b)
T=lambda p:1 if p[3]>=12 else 2 if p[3]>=4 else 3
PRIMJER=['Dejan Lovren|1989','Bledi Shkëmbi|1979','Branko Kraljević|1949']  # sličice u uputama
I={f'{p[0]}|{p[2]}':[p[4]&15,T(p)] for p in D if p[4]&15};PRIMJER=[k if k in I and I[k][1]==t else next(q for q in I if I[q][1]==t) for t,k in enumerate(PRIMJER,1)]
s=r(s,'/*TOT*/[0,[0,0,0,0]]',J([len(D),[sum(p[4]>>k&1 for p in D) for k in range(4)]]));s=r(s,'/*INFO0*/{}',J({k:I[k] for k in PRIMJER}))
G=json.load(open('grids.json'));P={};A="const LINK='',ONLINE=false,API='';"
for (a,b),v in parovi().items(): P.setdefault(a,{})[b]=v
# prototip bez servera zna sve odgovore; javna stranica dobiva samo imena i godine
o=r(r(r(s,'/*PLAYERS*/[]',J(PL)),'/*GRIDS*/{d:[],p:[]}',J(G)),'/*PAR*/{}',J(P))
open('../index.html','w').write(r(o,A,"const LINK='https://claude.ai/artifact/82Vyb6ysx5tdC1NxpgmW4p',ONLINE=false,API='';"))
API=open('api.txt').read().strip() if os.path.exists('api.txt') else ''
o=r(r(r(s,'/*PLAYERS*/[]',J([[p[0],p[1],p[2]] for p in PL])),'/*GRIDS*/{d:[],p:[]}',J({'d':G['d'],'p':[]})),'/*PAR*/{}','{}')
os.makedirs('../docs',exist_ok=True)
open('../docs/index.html','w').write(r(o,A,f"const LINK=location.origin+location.pathname.replace(/\\/$/,''),ONLINE=true,API=location.hostname==='localhost'?'':'{API}';"))
