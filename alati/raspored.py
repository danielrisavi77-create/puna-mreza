# Novi raspored dnevnih mreža od zadanog dana: python3 raspored.py <prvi dan koji se smije mijenjati>
import json,random,sys
from parovi import parovi,vrsta,KLUBOVI
OD=int(sys.argv[1]);P=parovi();G=json.load(open('grids.json'));R=random.Random(20261225);RZ={k:v[1] for k,v in KLUBOVI.items()}
def mreza(n,lako):
    for _ in range(100000):
        r=R.sample([k for k in RZ if RZ[k]==1],2)+R.sample([k for k in RZ if RZ[k]==2],1);R.shuffle(r)
        c=[c for c in {c for a,c in P} if c not in r and all((a,c) in P and P[a,c][1]>=lako for a in r) and (vrsta(c)!='v' or RZ[c]<3)];R.shuffle(c);o=[]
        for x in c:
            v=[vrsta(y) for y in o]
            if len(o)<3 and v.count(vrsta(x))<{'v':2,'z':2}.get(vrsta(x),1): o.append(x)
        if len(o)==3 and all(len(set(o)&set(q[1]))<2 and set(r)!=set(q[0]) for q in n[-6:]): return [r,o]
    raise SystemExit('nema mreže')
for i in range(OD,len(G['d'])): G['d'][i]=mreza(G['d'][:i],6)
for i in range(3,len(G['p'])): G['p'][i]=mreza(G['p'][:i],6)
json.dump(G,open('grids.json','w'),separators=(',',':'))
from collections import Counter
print(Counter(KLUBOVI[r][0] for g in G['d'] for r in g[0]).most_common());print(G['d'][:4])
