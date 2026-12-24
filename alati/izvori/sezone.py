import json,re,collections,unicodedata,sys
A=json.load(open('en_txt.json'));P=json.load(open('/home/claude/puna-mreza/alati/players.json'))
norm=lambda t:re.sub(r'[^a-z ]',' ',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d').replace('ı','i').replace('ø','o').replace('ł','l')) if not unicodedata.combining(c))).replace('dj','d').split()
key=lambda t:' '.join(sorted(norm(t)))
K=[('Hajduk Split',0),('Dinamo Zagreb',1),('Croatia Zagreb',1),('Rijeka',2),('Osijek',3)]
IX={b:{} for b in range(4)};ALL={}
for p in P:
    for n in (p[0],p[1]):
        if n:
            ALL.setdefault(key(n),[]).append(p)
            for b in range(4):
                if p[4]>>b&1: IX[b][key(n)]=p
def name(c):
    m=re.search(r'\{\{\s*sort ?name\s*\|([^|}]*)\|([^|}]*)((?:\|[^}]*)?)\}\}',c,re.I)
    if m: return f'{m[1].strip()} {m[2].strip()}'
    c=re.sub(r'\{\{.*?\}\}','',c)
    m=re.search(r'\[\[(?!File|Image)([^|\]]+)(?:\|([^\]]+))?\]\]',c)
    if m: return re.sub(r' \(.*','',m[2] if m[2] and ' ' in m[2] else m[1]).strip()
    c=re.sub(r"'''?|<[^>]*>|^\s*\|+|align=\S+|style=\"[^\"]*\"|scope=\S+",'',c).split('|')[-1].strip()
    return c if re.fullmatch(r"[^\W\d_][\w.'’-]*(?: [\w.'’-]+){1,3}",c) else None
F=collections.defaultdict(list);ok=collections.Counter()
SEC=re.compile(r'statistic|appearance|scorer|record|player',re.I)
for t,x in A.items():
    if not t.endswith('season'): continue
    b=next((b for w,b in K if w in t),None)
    if b is None: continue
    x=re.sub(r'<!--.*?-->|<ref[^>]*/>|<ref.*?</ref>','',x,flags=re.S)
    cur=[];got=set()
    for s in re.split(r'(?m)^(?==+[^=\n]+=+\s*$)',x):
        h=re.match(r'=+\s*([^=\n]+)',s);h=h[1] if h else ''
        if not SEC.search(h) or re.search('transfer|loan|manager|award|international',h,re.I): continue
        for r in re.split(r'(?m)^\s*\|-.*$',s):
            cs=[c for l in r.split('\n') if l.lstrip().startswith(('|','!')) for c in re.split(r'\|\||!!',l)]
            n=None;num=[]
            for c in cs:
                if n is None:
                    n=name(c)
                    if n: continue
                else:
                    z=re.sub(r'\{\{.*?\}\}|<[^>]*>|\'\'+','',c).split('|')[-1].strip();m=re.match(r'(\d+)(?:\+(\d+))?',z)
                    if m: num.append(int(m[1])+int(m[2] or 0))
            if n and len(norm(n))>1 and any(num): got.add(n)
    ok[(b,bool(got))]+=1
    for n in got: F[(b,key(n))].append((n,t[:7]))
print(ok)
miss=collections.defaultdict(list)
for (b,k),v in F.items():
    if k in IX[b]: continue
    # skraćena ili duža varijanta istog imena u istom klubu
    s=set(k.split());sl=[p for q,p in IX[b].items() if len(s&set(q.split()))>=2 and (s<=set(q.split()) or set(q.split())<=s)]
    if sl: continue
    miss[b].append((v[0][0],sorted({y for _,y in v}),[(p[0],p[2]) for p in ALL.get(k,[])]))
for b in range(4): print(b,'imena u sezonama',sum(1 for q in F if q[0]==b),'nedostaje',len(miss[b]));print('   ',[(n,y[0],a) for n,y,a in sorted(miss[b],key=lambda z:z[1])][:70])
json.dump({b:miss[b] for b in miss},open('fale.json','w'),ensure_ascii=False)
