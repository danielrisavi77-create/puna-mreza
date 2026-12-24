"""Igrači svih hrvatskih klubova: engleska Wikipedija (DBpedia), hrvatska Wikipedija, Wikidata, godišnjaci -> ../dopuna4.json"""
import json,re,os,subprocess,time,collections,unicodedata,difflib
S='/home/claude/svi/';n=lambda t:' '.join(sorted(re.sub(r'[^a-z ]',' ',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d').replace('ð','d').replace('ø','o').replace('ł','l')) if not unicodedata.combining(c))).replace('dj','d').split()))
STRANI=r'Zrinjski|Široki|Čelik|Maribor|Ljubljana|Celje|Posušje|Aluminij|Domžale|Zavrč|Wien|Rudar_Velenje|Jugoslavija|Gabela|Krka|Krško|Graz|Radomlje|Bugojno|Bihać|Vitez|Mura|Travnik|Gradačac|Brotnjo|Primorje$|Sežana|Nafta|Slavia|Triglav|Bravo|Livno|Beograd|Brežice|Čapljina|Korotan|Orašje|Ptuj|Slovan|Dynamo|Visoko|Železničar|Vorwärts|Klagenfurt|Bela_Kr|Žepče|SAŠK|Bratstvo|Metalleghe|Ankaran|Vevče|Ivančna|Beltinci|Fužinar|Rogaška|Brda|Zagorje|Ljubuški|Šmartno|Bischof|Artis|Tešanj|Senec|Dravograd|Sigma|Zarica|Šenčur|Jesenice|_Dob$|Brinje|Futura|Schwadorf|Kočevje|Kladno|Austria|Kolín|_II$'
OZN=[('Hajduk_Split',0),('GNK_Dinamo_Zagreb',1),('HNK_Rijeka',2),('NK_Osijek',3),('NK_Lokomotiva_Zagreb',16),('Slaven_Belupo',17),('NK_Istra',18),('Šibenik',19),('NK_Zagreb',20),('Inter_Zaprešić',21),('NK_Varaždin',23),('Varteks',23),('Cibalia',24),('NK_Zadar',25),('RNK_Split',26),('Hrvatski_Dragovoljac',27),('HNK_Gorica',28),('Građanski_Zagreb',29)]
def oz(k):
    for a,b in OZN:
        if a in k: return b
    return 30
K=[x['k']['value'] for x in json.load(open(S+'kat3.json'))['results']['bindings']];K=[k for k in K if not re.search(STRANI,k.split('Category:')[1][:-8])]
if not os.path.exists(S+'dbp.json'):
    D=[]
    for i in range(0,len(K),6):
        v=','.join(f'<{k}>' for k in K[i:i+6])
        q=f"SELECT ?k ?p ?n ?b WHERE {{ ?p dct:subject ?k . FILTER(?k IN ({v})) OPTIONAL {{ ?p rdfs:label ?n FILTER(LANG(?n)='en') }} OPTIONAL {{ ?p dbo:birthDate ?b }} }}"
        r=subprocess.run(['curl','-s','-m','90','-G','https://dbpedia.org/sparql','-A','puna-mreza/0.1','--data-urlencode','query='+q,'--data-urlencode','format=application/sparql-results+json'],capture_output=True,text=True).stdout
        D+=json.loads(r)['results']['bindings'];time.sleep(1)
    json.dump(D,open(S+'dbp.json','w'))
D=json.load(open(S+'dbp.json'));O=[]   # ime, godina, {klub: oznaka}, izvor, slava
E=collections.defaultdict(lambda:[None,0,{}])
for r in D:
    e=E[r['p']['value']];e[0]=re.sub(r' \(.*\)','',r['n']['value']) if 'n' in r else re.sub(r'_|\(.*','' ' ',r['p']['value'].split('/')[-1]).strip();e[1]=e[1] or (int(r['b']['value'][:4]) if 'b' in r and r['b']['value'][:4].isdigit() else 0)
    k=r['k']['value'].split('Category:')[1][:-8];e[2][k.replace('_',' ')]=oz(k)
O+=[(e[0],e[1],e[2],'en',1) for e in E.values() if e[0]]
WD={'Q181216':0,'Q172803':1,'Q318969':2,'Q738876':3,'Q959086':16,'Q368909':17,'Q725916':18,'Q1807380':18,'Q833050':19,'Q462411':20,'Q723644':21,'Q130673':23,'Q16958147':23,'Q726271':24,'Q738427':25,'Q1255000':26,'Q1258871':27,'Q918425':28,'Q1255013':29}
KN={x['c']['value'][31:]:x.get('hr',x.get('en',{'value':x['c']['value']}))['value'] for x in json.load(open(S+'klubovi.json'))['results']['bindings']}
E=collections.defaultdict(lambda:[None,0,{},0])
for r in json.load(open(S+'igraci.json'))['results']['bindings']:
    c=r['c']['value'][31:]
    if r.get('g',{}).get('value','').endswith('Q6581072') or re.search(r'(?i)reprezent|national| II$|U-?\d\d|žen|women|futsal|akadem',KN.get(c,'')) or c=='Q5635305': continue
    if c in('Q134479',): continue
    e=E[r['p']['value']];nm=r.get('hr') or r.get('en') or r.get('mul')
    if nm: e[0]=nm['value']
    b=r.get('b',{}).get('value','');e[1]=int(b[:4]) if b[:4].isdigit() else 0;e[2][KN.get(c,c)]=WD.get(c,30);e[3]=int(r['s']['value'])
O+=[(re.sub(r' \(.*\)','',e[0]),e[1],e[2],'wd',e[3]) for e in E.values() if e[0]]
HR=[('Hajduka$',0),('Dinama$',1),('HNK Rijeke',2),('NK Osijeka',3),('NK Lokomotive',16),('Slaven',17),('NK Istr',18),('Šibenika',19),('NK Zagreba',20),('Inter Zap|Intera Zap',21),('Varteks|NK Varažd',23),('Cibalij',24),('NK Zadra',25),('RNK Splita',26),('Hrvatskog drag',27),('HNK Gorice',28),('Građanskog$',29),('HAŠK|Concordij|Segest|Pomorc|Međimurj|Solina|Karlovca|Rudeša|Orijent|Mosora|Marsonij|Imotsk|Dugopolj|Kamen|Sesvet|Lučk|Junaka|Belišć',30)]
for x in json.load(open('/home/claude/izvori/hr_raw.json')).values():
    ks={}
    for k in re.findall(r'\[\[\s*Kategorija\s*:\s*(Nogometaši[^\]|]+)',x['x']):
        k=k.strip('\u200e ')
        for r,b in HR:
            if re.search(r,k): ks[k.replace('Nogometaši ','')]=b;break
    if ks:
        g=re.search(r'\b(1[89]\d\d|20[01]\d)\b',(re.search(r'(?i)(?:rođen|datum)[^\n]*',x['x']) or [''])[0] or '');O.append((re.sub(r' \(.*\)','',x['t']),int(g[1]) if g else 0,ks,'hr',1))
Kg={'split':26,'sibenik':19,'varazdin':23,'cibalia':24,'zadar':25,'istra':18,'zagreb':20,'lokomotiva':16,'hajduk':0,'dinamo':1,'rijeka':2,'osijek':3}
for r in json.load(open('/home/claude/hl/izlaz/momcadi.json'))+json.load(open('/home/claude/hl/izlaz/momcadi2.json')):
    if r['klub'].isalpha() and r['klub']!='bspk': O.append((r['ime'].replace('Ð','Đ'),r['g'],{'god:'+r['klub']+'@'+r['sez'][:4]:Kg.get(r['klub'],30)},'god',0))
for r in json.load(open('/home/claude/hl/izlaz/sez2.json')):
    if r['b']>3: O.append((r['ime'],r['g'],{r['k']:r['b']},'sez',0))
# spajanje s bazom i međusobno
P=json.load(open('../players_prije4.json'));ix=collections.defaultdict(list);py=collections.defaultdict(list)
def dod(o):
    for a in {n(x) for x in [o['ime']]+o['al']}: ix[a].append(o)
    py[o['g']].append(o)
B=[]
for p in P:
    o=dict(ime=p[0],g=p[2],al=p[1].split(' / ') if p[1] else [],b={i for i in range(31) if p[4]>>i&1},s=p[3],st=f'{p[0]}|{p[2]}',k=set(),iz=set());B.append(o);dod(o)
pz=lambda t:n(t.split()[-1])
for ime,g,ks,iz,s in O:
    a=n(ime)
    if len(a)<3: continue
    bb=set(ks.values());c=[o for o in ix.get(a,[]) if (g and o['g'] and abs(g-o['g'])<=1) or (not(g and o['g']) and (bb&o['b'] or iz!='god')) or (iz=='god' and g and o['g'] and abs(g-o['g'])<=22 and bb&o['b']-{30})]
    if not c and iz=='god' and not g:   # isto ime, dob odgovara sezoni i nema drugog kandidata
        y=int(next(iter(ks)).split('@')[1]);z=[o for o in ix.get(a,[]) if o['g'] and 16<=y-o['g']<=37]
        if len(z)==1: c=z
    if not c and g: c=[o for o in py[g] if (difflib.SequenceMatcher(None,pz(ime),pz(o['ime'])).ratio()>.84 and difflib.SequenceMatcher(None,a,n(o['ime'])).ratio()>.8)]
    if c: o=max(c,key=lambda o:len(o['b']&bb))
    else: o=dict(ime=ime,g=g,al=[],b=set(),s=0,st=None,k=set(),iz=set());B.append(o)
    novo=not c or n(o['ime'])!=a
    if c and n(o['ime'])!=a and a not in {n(x) for x in o['al']}: o['al'].append(ime)
    if o['st']: bb={b for b in bb if b>3}   # četiri glavna kluba već su ručno provjerena
    o['b']|=bb;o['k']|={x.split('@')[0] for x in ks};o['iz'].add(iz);o['s']=max(o['s'],s if iz=='wd' else 0)
    if iz=='wd' and not c and s: o['ime']=ime
    if novo: dod(o)
B=[o for o in B if o['st'] or not o['b']&{0,1,2,3}]  # preostali su duplikati ili drugi Dinamo (Moskva)
json.dump([dict(ime=o['ime'],g=o['g'],al=o['al'],b=sorted(o['b']),s=o['s'],st=o['st'],k=sorted(o['k']),iz=sorted(o['iz'])) for o in B if o['k']],open('../dopuna4.json','w'),ensure_ascii=False,separators=(',',':'))
nov=[o for o in B if not o['st']];print('klubova en',len(K),'zapisa',len(O),'baza',len(P),'ukupno',len(B),'novih',len(nov),collections.Counter('+'.join(sorted(o['iz'])) for o in nov))
c4=[(o['ime'],o['g'],sorted(o['b']&{0,1,2,3}),sorted(o['iz'])) for o in nov if o['b']&{0,1,2,3}];print('novi u velika četiri',len(c4),c4[:60])
old={f'{p[0]}|{p[2]}':p[4] for p in P};z=[(o['st'],sorted(b for b in o['b'] if b<4 and not old[o['st']]>>b&1),sorted(o['iz'])) for o in B if o['st'] and any(b<4 and not old[o['st']]>>b&1 for b in o['b'])];print('postojećima dodan veliki klub',len(z),z[:60])
print(collections.Counter(b for o in B for b in o['b'] if b>15))
