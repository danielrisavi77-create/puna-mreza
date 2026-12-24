import json,re
from an import P,A,NAT,d
E=json.load(open('extra.json'));HR='Q134479'
nat={x['p'] for x in E['nat']};sport=set(E['sport'])
# nastupi za Hrvatsku koji nedostaju u Wikidati, potvrđeni drugim izvorima
add={'Marko Livaja','Mislav Oršić','Josip Juranović','Borna Barišić','Nikola Moro','Domagoj Bradarić','Toma Bašić','Karlo Bartolec','Josip Mišić','Antonio Milić','Mirko Marić','Mile Škorić','Fran Tudor','Branko Strupar','Ivo Grbić','Antonio Mirko Čolak','Franjo Ivanović'}
for x in E['nat']:
    if x['p'] not in P and (x.get('hr') or x.get('en')):
        P[x['p']]={'n':x.get('hr') or x['en'],'e':x.get('en'),'s':int(x['s']),'y':x.get('b','')[:4],'c':{HR},'cn':set(),'b':set()}
CT=['Q38','Q183','Q29','Q142','Q43'];out=[];hit=set()
for k,x in P.items():
    if not x['n']: continue
    m=0
    for i,q in enumerate(A.values()): m|=(q in x['c'])<<i
    cap=HR in x['c'] or k in nat
    if x['n'] in add and int(x['y'] or 0)>1968: cap=True;hit.add(x['n'])
    if cap: m|=16
    for i,q in enumerate(CT): m|=(q in x['cn'])<<(5+i)
    if x['cn']&{'Q16957','Q43287'}: m|=64
    if 'Q180305' in x['c']: m|=256   # AS Monaco igra francusku ligu
    if 'Zagreb' in x['b']: m|=1<<10
    if k in sport and not cap: m|=1<<11   # moguća reprezentacija, nepotvrđeno
    m|=('Split' in x['b'])<<12
    for i,q in enumerate(['Q31','Q40','Q225']): m|=(q in x['cn'])<<(13+i)
    for i,qs in enumerate([['Q959086'],['Q368909'],['Q725916','Q1807380'],['Q833050'],['Q462411'],['Q723644']]): m|=bool(x['c']&set(qs))<<(16+i)
    y=x['y'] if re.fullmatch('1[89]\\d\\d|20\\d\\d',x['y'] or '') else ''
    out.append([x['n'],x['e'] if x['e'] and x['e']!=x['n'] else 0,int(y or 0),x['s'],m])
print('nenadjeni',add-hit,'monaco',d['lab'].get('Q180305'))
out.sort(key=lambda x:-x[3]);json.dump(out,open('players.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out))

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
