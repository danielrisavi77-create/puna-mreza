"""Usporedba RSSSF podataka (strijelci i sastavi prvaka) s bazom."""
import json,re,html,unicodedata,difflib,collections
n=lambda t:re.sub(r'[^a-z ]',' ',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d').replace('ð','d')) if not unicodedata.combining(c))).replace('dj','d').split()
P=json.load(open('/home/claude/puna-mreza/alati/players.json'));sl=lambda a,b:difflib.SequenceMatcher(None,a,b).ratio()
KL=[('hajduk|hadjuk',0),(r'dinamo|^croatia( zagreb)?$|hask',1),('rijeka',2),('osijek',3),('varteks|varazdin',23),('slaven',17),('cibalia',24),('zadar',25),('sibenik',19),('inter|inker',21),('dragovolj',27),('pula|istra',18),('^(nk )?zagreb',20),('split',26),('lokomotiva',16),('gorica',28),('.',30)]
def bit(k):
    k=' '.join(n(k))
    if re.search('vodovod|metalac|olimpija',k): return 30
    if 'orijent' in k: return 30
    for r,b in KL:
        if re.search(r,k): return b
D=json.load(open('/home/claude/hl/izlaz/rsssf.json'));Z=[(a,bit(b),c,'RSSSF strijelci') for a,b,c in D['r']]
t=html.unescape(re.sub(r'<[^>]*>','',open('/home/claude/rs/x_kroa-champ-teams.html','rb').read().decode('cp1250','replace'))).replace('\r','')
S=[]
for m in re.finditer(r'(?m)^(19\d\d|20\d\d)(?:/\d+)?: ([^\n]+)\n(.*?)\n\s+Coach',t,re.S):
    v=[x.strip() for x in re.split(r',',m[3].replace('\n',' ')) if x.strip()];b=bit(m[2]) if not re.search('Gradj|Concordia|HASK',m[2]) else 30;S.append((m[1],m[2],len(v)))
    Z+=[(x,b,int(m[1]),'RSSSF prvaci') for x in v if ' ' in x]
print('prvaci',S)
ix=collections.defaultdict(list)
for p in P:
    for a in [p[0]]+(p[1].split(' / ') if p[1] else []): ix[' '.join(sorted(n(a)))].append(p)
E={}
for ime,b,s,iz in Z:
    ime=re.sub(r'\s+(og|OG)$','',ime);a=' '.join(sorted(n(ime)));w=n(ime)
    ok=lambda p:not p[2] or 14<=s-p[2]<=44
    c=[p for p in ix.get(a,[]) if ok(p)]
    if any(p[4]>>b&1 for p in c): continue
    u=[p for p in P if p[4]>>b&1 and ok(p) and any((sl(n(x)[-1],w[-1])>.8 or w[-1] in n(x)) and (sl(n(x)[0],w[0])>.55 or n(x)[0][:3]==w[0][:3] or w[0] in n(x)) for x in [p[0]]+(p[1].split(' / ') if p[1] else []) if n(x))]
    if u: continue
    if c: E.setdefault((ime,b),['IMA BEZ KLUBA',c[0][0]+' '+str(c[0][2]),set(),iz])[2].add(s);continue
    c=[p for p in P if ok(p) and sl(' '.join(n(p[0])),' '.join(w))>.88]
    E.setdefault((ime,b),['SLIČNO' if c else 'NEMA',c[0][0]+' '+str(c[0][2])+' '+str([q for q in range(31) if c[0][4]>>q&1]) if c else '',set(),iz])[2].add(s)
for k,v in sorted(E.items(),key=lambda x:(x[1][0],x[0][1])): print(v[0],k[0],k[1],sorted(v[2])[:3],v[1],v[3][6:])
print(len(Z),len({(a,b) for a,b,*_ in Z}),len(E))
