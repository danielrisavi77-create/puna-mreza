"""Provjera potpunosti: prezimena iz sastava svih utakmica prema bazi. Ispisuje tko fali, po klubu."""
import re,glob,json,collections,unicodedata,difflib,os
n=lambda t:re.sub(r'[^a-z]','',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d').replace('ð','d').replace('dj','d')) if not unicodedata.combining(c)))
P=json.load(open('/home/claude/puna-mreza/alati/players.json'))
KL={'hajduk':(0,r'(?:NK |FD )?Hajduk|HA|HAJ|HS'),'dinamo':(1,r'(?:NK |FD )?Dinamo(?: ?\(?Z\w*\)?)?|DI|DIN|DZ'),'rijeka':(2,r'(?:NK |FK )?(?:Rijeka|Kvarner|Quarnero)|RI'),'osijek':(3,r'(?:NK |FK )?(?:Osijek|Slavonija(?: O\w*)?|Proleter(?: ?\(?O\w*\)?)?|Udarnik)|OS')}
S=collections.defaultdict(lambda:[collections.Counter(),set(),collections.Counter()])
for f in sorted(glob.glob('/home/claude/hl/pdf/*.txt')):
    b=os.path.basename(f)
    if re.search(r'(?i)team|roster|timovi',b): continue
    g=int(re.search(r'19\d\d',b)[0]);sez=re.search(r'19\d\d([-_]\d\d)?',b)[0]
    L=open(f,encoding='utf8').read().split('\n')
    for k,(bit,r) in KL.items():
        rr=re.compile(rf'^\s*[„“"\'”]?({r})[“"”\']?\s*(?:\([^)]*\))?\s*[:–-]\s*(.*)$',re.I)
        for i,l in enumerate(L):
            m=rr.match(l)
            if not m or re.search(r'\d:\d|\d-\d|\d{2,}',l): continue
            if len(m[1])<=3 and not m[1].isupper(): continue
            if k in('hajduk','dinamo') and 'second' in b: continue
            if re.match('(?i)proleter',m[1]) and not(re.search(r'(?i)O',m[1][8:]) or (1956<g<1962 and re.search('(?i)zapad|west|rosters',b)) or b.startswith('season-1953') or b.startswith('season-1954') or b.startswith('season-1955')): continue
            if re.match('(?i)slavonija',m[1]) and not 1961<=g<=1967: continue
            t=m[2]
            for j in range(1,3):
                if i+j<len(L) and L[i+j].strip() and not re.search(r'\d|[:]',L[i+j]) and not re.match(r'\s*[A-ZŠĐČĆŽ]{2} *[-–]',L[i+j]) and (t.rstrip()[-1:] in ',-–—~' or t.count('(')>t.count(')') or not t.rstrip().endswith('.')): t+=' '+L[i+j].strip()
                else: break
            v=[x.strip(' .') for x in re.split(r'[,()–—~;]| - | i ',t)]
            v=[x for x in v if re.fullmatch(r"(?:[A-ZŠĐČĆŽ][a-zčćžšđ]{0,2}\. ?){0,2}[A-ZŠĐČĆŽÐ][a-zčćžšđðé'’]{2,}(?:[ -][A-ZŠĐČĆŽ][a-zčćžšđ]+)?(?: I{1,3})?",x)]
            if not 9<=len(v)<=18: continue
            for x in v:
                pz=re.sub(r'^(?:[A-ZŠĐČĆŽ][a-zčćžšđ]{0,2}\. ?)+| I{1,3}$','',x);q=S[k,n(pz)];q[0][pz]+=1;q[1].add(sez);
                if '.' in x: q[2][x]+=1
for k,(bit,_) in KL.items():
    im=[(n(p[0].split()[-1]),p) for p in P if p[4]>>bit&1]+[(n(a.split()[-1]),p) for p in P if p[4]>>bit&1 and p[1] for a in p[1].split(' / ')]+[(n(''.join(p[0].split()[1:])),p) for p in P if p[4]>>bit&1]
    keys={a for a,_ in im};fali=[];ima=0
    for (kk,a),(c,s,ini) in S.items():
        if kk!=k: continue
        if a in keys or any(difflib.SequenceMatcher(None,a,z).ratio()>(.86 if len(a)>6 else .83) for z in keys if z[:1]==a[:1] or z[-3:]==a[-3:]): ima+=1;continue
        y=min(int(z[:4]) for z in s);kan=[f'{p[0]} {p[2]}' for p in P if n(p[0].split()[-1])==a and (not p[2] or 15<=y-p[2]<=38)]
        fali.append((sum(c.values()),c.most_common(1)[0][0],sorted(s),[z for z in ini][:2],kan[:4]))
    fali.sort(reverse=True);print(f'\n### {k}: prezimena u sastavima {ima+len(fali)}, imamo {ima}, fali {len(fali)}')
    z=collections.Counter(q for x in fali if x[0]>1 for q in x[2]);print('po sezonama',sorted(z.items()))
    for x in fali: print(f'{x[0]}x {x[1]} {x[2][0]}'+(f'..{x[2][-1]}' if len(x[2])>1 else '')+(f' {x[3]}' if x[3] else '')+(f' KAND {x[4]}' if x[4] else ''),end=' | ')
json.dump({f'{k[0]}|{k[1]}':[dict(v[0]),sorted(v[1]),dict(v[2])] for k,v in S.items()},open('/home/claude/hl/izlaz/sastavi.json','w'),ensure_ascii=False)
