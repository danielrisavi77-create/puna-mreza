import json,re,os
from an import P,A,NAT,d
E=json.load(open('extra.json'));HR='Q134479'
nat={x['p'] for x in E['nat']};sport=set(E['sport'])
# nastupi za Hrvatsku koji nedostaju u Wikidati, potvrđeni drugim izvorima
add={'Marko Livaja','Mislav Oršić','Josip Juranović','Borna Barišić','Nikola Moro','Domagoj Bradarić','Toma Bašić','Karlo Bartolec','Josip Mišić','Antonio Milić','Mirko Marić','Mile Škorić','Fran Tudor','Branko Strupar','Ivo Grbić','Antonio Mirko Čolak','Franjo Ivanović'}
for x in E['nat']:
    if x['p'] not in P and (x.get('hr') or x.get('en')):
        P[x['p']]={'n':x.get('hr') or x['en'],'e':x.get('en'),'s':int(x['s']),'y':x.get('b','')[:4],'c':{HR},'cn':set(),'b':set()}
# --- dopuna: engleska (DBpedia) i hrvatska Wikipedija, uz karijere novih igrača s Wikidate
D=json.load(open('dopuna.json'));LAB={**d['lab'],**D['lab']};PL2=d['pl']
import unicodedata
pl=lambda t:''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d').replace('dj','d')) if not unicodedata.combining(c))
for r in D['rows']:
    if r.get('g')=='Q6581072' or r['p'] in P and P[r['p']]['cn']: continue
    x=P.setdefault(r['p'],{'n':None,'e':None,'s':0,'y':'','c':set(),'cn':set(),'b':set()})
    x['n']=D['hr'].get(r['p'],[None])[0] or r.get('hr') or r.get('en') or r.get('mul') or D['en'].get(r['p'],[None])[0]
    x['e']=r.get('en') or r.get('mul');x['s']=int(r['s']);x['y']=r.get('b','')[:4]
for r in D['clubs']:
    if r['p'] in P:
        P[r['p']]['c'].add(r['c'])
        if not NAT(LAB.get(r['c'],'')): P[r['p']]['cn']|=set({**d['cn'],**D['cn']}.get(r['c'],[]))
for r in D['born']:
    if r['p'] in P: P[r['p']]['b']|={{'Q1435':'Zagreb','Q1663':'Split'}.get(r['pl'])}-{None}
name={}
for k,x in P.items():
    if x['n']: name.setdefault(pl(x['n']),[]).append(k)
src={}   # (igrač, oznaka) -> izvori
for lang in ('en','hr'):
    for k,v in D[lang].items():
        n,f=v[0],v[1];y=(v[2] or '')[:4] if len(v)>2 else ''
        if k not in P:
            m=[z for z in name.get(pl(n),[]) if not y or not P[z]['y'] or P[z]['y']==y]
            if len(m)==1: k=m[0]
            else: P[k]={'n':n,'e':None,'s':1,'y':y,'c':set(),'cn':set(),'b':set()};name.setdefault(pl(n),[]).append(k)
        for b in f: src.setdefault((k,b),set()).add(lang)
D2=json.load(open('dopuna2.json'));MAKNI={(k,b) for k,b,_,_ in D2['makni']}
CT=['Q38','Q183','Q29','Q142','Q43'];out=[];hit=set();JEDAN=[]
for k,x in P.items():
    if not x['n']: continue
    w=set()
    for i,q in enumerate(A.values()):
        if q in x['c']: w.add(i)
    if HR in x['c'] or k in nat: w.add(4)
    for i,q in enumerate(CT):
        if q in x['cn']: w.add(5+i)
    if x['cn']&{'Q16957','Q43287'}: w.add(6)
    if 'Q180305' in x['c']: w.add(8)   # AS Monaco igra francusku ligu
    if 'Zagreb' in x['b']: w.add(10)
    if 'Split' in x['b']: w.add(12)
    for i,q in enumerate(['Q31','Q40','Q225']):
        if q in x['cn']: w.add(13+i)
    for i,qs in enumerate([['Q959086'],['Q368909'],['Q725916','Q1807380'],['Q833050'],['Q462411'],['Q723644']]):
        if x['c']&set(qs): w.add(16+i)
    for b in w: src.setdefault((k,b),set()).add('wd')
    if x['n'] in add and int(x['y'] or 0)>1968: src.setdefault((k,4),set()).add('rucno');hit.add(x['n'])
    bits={b for b in range(22) if (k,b) in src and (k,b) not in MAKNI}
    m=sum(1<<b for b in bits)
    if k in sport and 4 not in bits: m|=1<<11   # moguća reprezentacija, nepotvrđeno
    y=x['y'] if re.fullmatch('1[89]\\d\\d|20\\d\\d',x['y'] or '') else ''
    x['n']=re.sub(r' \(.*','',x['n'])
    out.append([x['n'],x['e'] if x['e'] and x['e']!=x['n'] else 0,int(y or 0),x['s'],m])
    for b in range(5):
        if len(src.get((k,b),()))==1: JEDAN.append([k,x['n'],int(y or 0),b,next(iter(src[(k,b)])),x['s']])
json.dump(sorted(JEDAN,key=lambda z:-z[5]),open('jedan_izvor.json','w'),ensure_ascii=False)
print('nenadjeni',add-hit)
# --- dopuna 2: nastupi po sezonama iz članaka o klubovima; bez potpune karijere (oznaka 22), pa takav promašaj ne troši pokušaj
T={f'{p[0]}|{p[2]}':p for p in out}
for n,y,b,_,ima in D2['novi']:
    m=sum(1<<i for i in b);i=f'{n}|{y}'
    if i in T: T[i][4]|=m
    else: T[i]=[n,0,y,0,m|1<<22];out.append(T[i])
for i,v in D2['alias'].items():
    if i in T: T[i][1]=' / '.join(dict.fromkeys(([T[i][1]] if T[i][1] else [])+v))
# --- dopuna 3: popisi momčadi iz jugoslavenskih godišnjaka i provjereni nalazi pretrage (alati/izvori/spoji3.py)
if os.path.exists('dopuna3.json'):
    D3=json.load(open('dopuna3.json'))
    for i,b,_ in D3['dodaj']:
        if i in T:
            for x in b: T[i][4]|=1<<x
    for i,g in D3['godina']:
        if i in T: T[i][2]=g
    for n,y,b,_,al in D3['novi']:
        q=[n,' / '.join(al) or 0,y,0,sum(1<<x for x in b)|1<<22];out.append(q)
# --- dopuna 4: igrači svih ostalih hrvatskih klubova (alati/izvori/svi_klubovi.py)
if os.path.exists('dopuna4.json') and not os.environ.get('BEZ4'):
    T={f'{p[0]}|{p[2]}':p for p in out}
    import re
    MANJI=[(int(c)-32,re.compile(v[6])) for c,v in json.load(open('klubovi.json')).items() if len(v)>6]  # šifra 64 i više: bit c-32
    for r in json.load(open('dopuna4.json')):
        m=sum(1<<x for x in r['b'])|sum(1<<b for b,z in MANJI if any(z.search(k) and not re.search('HAŠK 1903|NK HAŠK|Radnik Kri',k) for k in r['k']));p=T.get(r['st'])
        if p: p[4]|=m&~0b1111 if set(r['iz'])<={'wd'} else m;p[1]=' / '.join(dict.fromkeys((p[1].split(' / ') if p[1] else [])+r['al'])) or 0
        elif not r['st']: out.append([r['ime'],' / '.join(r['al']) or 0,r['g'],r['s'],m|(0 if {'en','wd'}&set(r['iz']) else 1<<22)])
# --- dopuna 5: RSSSF (alati/izvori/rsssf3.py)
if os.path.exists('dopuna5.json'):
    D5=json.load(open('dopuna5.json'));IM={}
    for p in out: IM.setdefault(p[0],[]).append(p)
    for n,b in D5['dodaj'].items():
        if len(IM.get(n,[]))==1:
            for x in b: IM[n][0][4]|=1<<x
        else: print('dopuna5: nejasno',n,[(p[2],p[4]) for p in IM.get(n,[])])
    for n,y,b,_ in D5['novi']:
        if n in IM: print('dopuna5: već postoji',n,[(p[2],bin(p[4])) for p in IM[n]])
        out.append([n,0,y,0,sum(1<<x for x in b)|1<<22])
SVI=0b11111|sum(1<<b for b in [*range(16,22),*range(23,31),*range(32,56)])
out=[p for p in out if p[4]&SVI]  # svatko mora imati barem jedan od četiri kluba ili reprezentaciju
Z={}
for p in out:
    q=Z.setdefault(f'{p[0]}|{p[2]}',p)
    if q is not p: q[4]|=p[4]
out=list(Z.values())
for dup,pravi in {'Josip Španjić|1966':'Josip "Joško" Španjić|1966'}.items():  # ista osoba upisana dvaput
    if dup in Z and pravi in Z: Z[pravi][4]|=Z[dup][4];out.remove(Z[dup])
if os.path.exists('dopuna6.json'):
    D6=json.load(open('dopuna6.json'));out=[p for p in out if p[0] not in D6['izbaci']]
    for n,(m,g) in D6['spoji'].items():
        x,y=Z.get(f'{n}|0'),Z.get(f'{m}|{g}')
        if x and y:
            y[4]|=x[4];out.remove(x)
            if n!=m and n not in str(y[1]): y[1]=f'{y[1]}|{n}' if y[1] else n
        else: print('dopuna6: nema para',n)
    for p in out:
        if not p[2] and p[0] in D6['godine']: p[2]=D6['godine'][p[0]]
# --- dopuna 7: provjera prema karijerama na Wikipediji
if os.path.exists('dopuna7.json'):
    T={f'{p[0]}|{p[2]}':p for p in out}
    for k,b in json.load(open('dopuna7.json'))['dodaj'].items():
        if k in T:
            for x in b: T[k][4]|=1<<x
        else: print('dopuna7: nema',k)
out.sort(key=lambda x:-x[3]);json.dump(out,open('players.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out))

if os.path.exists('grids.json'): raise SystemExit('raspored postoji i ne mijenja se')
import random
rng=random.Random(2026);POOL=[0,1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19,20,21]
ans=lambda a,b:[p for p in out if p[4]>>a&1 and p[4]>>b&1]
def fine(a,b):
    z=ans(a,b);return a!=b and len(z)>=10 and z[2][3]>=12
OK={(a,b) for a in range(4) for b in POOL if fine(a,b)}
print('dopusteni parovi',len(OK))
kind=lambda c:'v' if c<4 else 'h' if c==4 else 'm' if c in(16,17,18,19,20,21) else 'r' if c in(10,12) else 'd'
def grid(recent):
    for _ in range(20000):
        r=rng.sample(range(4),3);c=rng.sample([x for x in POOL if x not in r],3);k=[kind(x) for x in c]
        if k.count('m')>1 or k.count('r')>1 or k.count('d')>2 or k.count('v')>1: continue
        if any((a,b) not in OK for a in r for b in c): continue
        if any(len(set(c)&set(q[1]))>(1 if i<3 else 2) for i,q in enumerate(recent[-10:][::-1])): continue
        return [sorted(r),c]
    raise SystemExit('nema mreze')
days=[]
for _ in range(120): days.append(grid(days))
i0=next(i for i,(r,c) in enumerate(days) if i>10 and 4 in c and {0,1}<=set(r) and not set(c)&{16,17,18,19,20,21})
days[0],days[i0]=days[i0],days[0]  # lakša mreža za prvi dan
prac=[[[0,1,2],[4,5,6]],[[0,1,3],[2,10,7]],[[0,1,2],[3,8,9]]]
for _ in range(27): prac.append(grid(prac))
json.dump(dict(d=days,p=prac),open('grids.json','w'),separators=(',',':'))
import collections
print(collections.Counter(x for g in days for x in g[1]),collections.Counter(x for g in days for x in g[0]));print(days[:5])
print('najmanje rjesenja',min(len(ans(a,b)) for r,c in days+prac for a in r for b in c))
