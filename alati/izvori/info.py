import json,re,collections
A=json.load(open('en_txt.json'))
def box(t):
    m=re.search(r'\{\{\s*Infobox (?:football|soccer) (?:biography|player)',t,re.I)
    if not m: return {}
    i=m.start();d=0;j=i;out=[];b='';l=0
    while j<len(t):
        w=t[j:j+2]
        if w=='{{': d+=1;b+=w;j+=2;continue
        if w=='}}':
            d-=1;j+=2
            if d==0: break
            b+=w;continue
        if w=='[[': l+=1;b+=w;j+=2;continue
        if w==']]': l-=1;b+=w;j+=2;continue
        if t[j]=='|' and d==1 and l<=0: out.append(b);b='';j+=1;continue
        b+=t[j];j+=1
    out.append(b);o={}
    for x in out[1:]:
        if '=' in x: k,v=x.split('=',1);o[k.strip().lower()]=re.sub(r'<!--.*?-->|<ref[^>]*/>|<ref.*?</ref>','',v,flags=re.S).strip()
    return o
C=[(0,r'Hajduk Split'),(1,r'(?:GNK|NK) Dinamo Zagreb|\[\[(?:GNK |NK )?Dinamo Zagreb|Croatia Zagreb'),(2,r'(?:HNK|NK) Rijeka|\|\s*Rijeka\s*\]\]'),(3,r'NK Osijek|\|\s*Osijek\s*\]\]')]
BAD=re.compile(r'\bII\b|\bB\b|U-?\d\d|academy|youth|Reserves|women|futsal',re.I)
R={};noinfo=0
for t,x in A.items():
    if t.endswith('season') or t.startswith(('List of','Category','Prva HNL')): continue
    b=box(x)
    if not b: noinfo+=1;continue
    r={}
    for k,v in b.items():
        m=re.match(r'^(youth|college)?clubs(\d+)$',k)
        if not m or not v or BAD.search(v): continue
        cap=b.get('caps'+m[2],'') if not m[1] else ''
        c=re.search(r'\d+',cap);c=int(c[0]) if c else None
        for i,p in C:
            if re.search(p,v):
                s='mladi' if m[1] else 'senior'
                if s=='senior': r.setdefault(i,[]).append(c)
                else: r.setdefault('m%d'%i,1)
    nt=[(v,re.search(r'\d+',b.get('nationalcaps'+k[12:],'') or '')) for k,v in b.items() if re.match(r'^nationalteam\d+$',k)]
    for v,c in nt:
        if re.search(r'Croatia',v) and not re.search(r'U-?\d\d|under|Olympic|\bB\b|youth|futsal',v,re.I): r.setdefault(4,[]).append(int(c[0]) if c else None)
    R[t]=r
print(len(R),'bez kutije',noinfo)
json.dump(R,open('info.json','w'),ensure_ascii=False)
E_=json.load(open('en.json'));import urllib.parse
t2w={urllib.parse.unquote(k).replace('_',' '):v['wd'] or 'en:'+k for k,v in E_.items()}
J=json.load(open('/home/claude/puna-mreza/alati/jedan_izvor.json'));w2t={v:k for k,v in t2w.items()}
c=collections.Counter()
ex=collections.defaultdict(list)
for k,n,y,b,s,f in J:
    t=w2t.get(k);r=R.get(t)
    if r is None: v='nema članka'
    elif b in r: v='senior, nastupi>0' if any(q for q in r[b]) else ('senior, 0' if all(q==0 for q in r[b]) else 'senior, nepoznato')
    elif 'm%d'%b in r: v='samo juniori'
    else: v='nije u kutiji'
    c[(s,v)]+=1;ex[(s,v)].append((n,b))
for k,v in sorted(c.items()): print(k,v,ex[k][:7])
# sezone: kako izgledaju
S=sorted(t for t in A if t.endswith('season'));print(len(S))
for t in ('1972–73 NK Hajduk Split season','1996–97 HNK Rijeka season','2004–05 NK Dinamo Zagreb season','2015–16 NK Osijek season'):
    x=A.get(t,'');print('=====',t,len(x),re.findall(r'^=+.*?=+\s*$',x,re.M)[:40]);
x=A['1996–97 HNK Rijeka season'];i=x.find('quad');print(x[i-50:i+1500])
