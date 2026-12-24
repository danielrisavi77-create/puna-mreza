"""Druge Wikipedije: igrač se priznaje samo ako je u kategoriji igrača kluba."""
import re,json,html,os,collections,unicodedata,difflib
from wikije_lat import lat
KAT=r'\[\[ ?(?:Kategorija|Kategorie|Categoria|Kategória|Kategorija|Kategoria|Категорија|Category) ?: ?([^\]|]+)'
IG=r'(?i)фудбалер|играч|nogometaš|fudbaler|ogometaš|piłkarz|labdarúg|calciator|fußballspieler'
K=dict(hajduk=r'Hajduk',dinamo=r'Dinam|Croati[ae]',rijeka=r'Rijek|Rieka|Fiume',osijek=r'Osijek')
LOS=r'(?i)kula|veljko|beograd|vršac|vinkovc|bukur|bucur|moskv|kijev|kiew|kyjev|tbilis|minsk|tiran|dresd|berlin|pančev|samarkand|brno|orijent|trener|edző|allenat|allenator|train'
o=[]
for w in ('bswiki','shwiki','srwiki','slwiki','mkwiki','huwiki','plwiki','itwiki','dewiki'):
    f=f'/home/claude/wiki/{w}.xml'
    if not os.path.exists(f) or os.path.getsize(f)<1000: continue
    kk=collections.Counter();z=0;b=''
    def strane():
        buf=[]
        for l in open(f,encoding='utf8',errors='replace'):
            buf.append(l)
            if '</page>' in l: yield ''.join(buf);buf=[]
    for pg in strane():
        t=re.search('<title>(.*?)</title>',pg)
        if not t: continue
        x=html.unescape(html.unescape(pg));F=set()
        for c in re.findall(KAT,x):
            c=lat(c)
            if not re.search(IG,c) or re.search(LOS,c): continue
            for k,r in K.items():
                if re.search(r,c) and not(k=='dinamo' and not re.search('Zagr|Zágr|Dinama$|Croati[ae] Z',c)): F.add(k);kk[c]+=1
        if not F: continue
        x=lat(x)
        g=re.search(r'(?i)(?:rođen|rođ|birth|rojen|szül|urodz|geb|nasc|roden|rodjen|AnnoNascita|GEBURTSDATUM|rogjen)[^\n]{0,90}?\b(1[89]\d\d|20[01]\d)\b',x) or re.search(r"'''[^\n]{0,120}?\b(1[89]\d\d|20[01]\d)\b",x)
        o.append(dict(ime=re.sub(r' \(.*\)','',lat(html.unescape(t[1]))),g=int(g[1]) if g else 0,k=sorted(F),w=w[:2]));z+=1
    print(w,z,kk.most_common(8))
json.dump(o,open('/home/claude/hl/izlaz/wikije2.json','w'),ensure_ascii=False,indent=0)
n=lambda t:' '.join(sorted(re.sub(r'[^a-z ]',' ',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d').replace('ł','l').replace('ø','o')) if not unicodedata.combining(c))).replace('dj','d').split()))
P=json.load(open('/home/claude/puna-mreza/alati/players.json'));B=dict(hajduk=0,dinamo=1,rijeka=2,osijek=3)
ix=collections.defaultdict(list);py=collections.defaultdict(list)
for p in P:
    py[p[2]].append(p)
    for a in p[:2]:
        if a: ix[n(a)].append(p)
E=collections.defaultdict(set)
for r in o:
    a=n(r['ime']);c=[p for p in ix.get(a,[]) if not r['g'] or not p[2] or abs(p[2]-r['g'])<=1]
    if not c and r['g']: c=[p for p in py[r['g']] if difflib.SequenceMatcher(None,a,n(p[0])).ratio()>.72]
    for k in r['k']:
        if c and any(p[4]>>B[k]&1 for p in c): continue
        E[(c[0][0]+'|'+str(c[0][2]),k,'bez kluba') if c else (r['ime']+'|'+str(r['g']),k,'novo')].add(r['w'])
json.dump([[*k,sorted(v)] for k,v in E.items()],open('/home/claude/hl/izlaz/wikije2_novo.json','w'),ensure_ascii=False)
for t in('novo','bez kluba'):
    z=[f"{k[0]} {k[1][0]} {''.join(sorted(v))}" for k,v in E.items() if k[2]==t];print(t,len(z),z)
