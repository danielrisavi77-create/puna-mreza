"""Čita popise momčadi jugoslavenskih liga (historical-lineups.com) i uzima samo činjenice:
tko je nastupio za koji klub, u kojoj sezoni, koliko puta i kad je rođen."""
import re,glob,os,json,collections,sys
D='/home/claude/hl/pdf/'
U='A-ZČĆŠĐŽÐÉÖÜÁŐ';W=r"[A-ZČĆŠĐŽÐÉÖÜÁŐ][A-Za-zČĆŠĐŽÐčćšđžðéöüáőëçí'’`-]*\.?"
MJ=dict(jan=1,feb=2,mar=3,apr=4,maj=5,jun=6,jul=7,avg=8,sep=9,okt=10,oct=10,nov=11,dec=12)
DAT=r"(?:(?P<d1>\d{1,2})[-./ ]+(?P<m1>\d{1,2}|jan|feb|mar|apr|maj|jun|jul|avg|sep|okt|oct|nov|dec|[IVX]{1,4})[-./ ]+(?P<g1>(?:19)?\d\d)(?!\d)|(?P<g2>19[0-7]\d)(?!\d))"
NAS=r"(?P<n>\d{1,2})(?:/\d{1,2})?(?:/?-\d{1,3})?(?: ?\(-?\d{1,3}\))?"
MJESOVITO=re.compile(rf"(?<![A-Za-zčćšđž.])(?P<ime>{W}(?: {W}){{1,3}}) {{1,40}}{NAS}(?=[\s,.–-]|$)[,.]?[ ]*[–-]?[ ]*(?:(?:[A-Z]{{1,2}}|[a-z][a-z./, ]{{2,24}}?),?[ ]+)?(?:{DAT}|(?P<nn>\?))?")
DATV=r'(?:(?P<d1>\d{2})\.(?P<m1>\d{2})\. ?(?P<g1>19\d\d)|(?<![\d.])(?P<g2>19[0-7]\d)(?!\d))'
VELIKO=re.compile(rf"^\s*(?P<p>[{U}'’-]{{2,}}(?:[ -][{U}'’-]{{2,}})*) (?P<i>{W}(?: {W}){{0,2}})(?P<ost>.*)$")
LOSE=re.compile(r'(?i)stadion|telefon|telex|teleks|plasman|adresa|kapacitet|osnov|klub|prvenstv|pobed|kup\b|trener|predsed|sekret|lekar|boja|sezon|igra[cč]i|gledal|direktor|u[čc]esnik|najve|ulica|korzo|adress|zona\b|liga|goals|mesto|šef|kvalif|polufin|finalist')
def god(m):
    g=m.group('g1') or m.group('g2')
    if not g: return 0
    g=int(g);g=g if g>99 else 1900+g
    return g if 1895<=g<=1976 else 0
KL=[('x',r'PANČEVO|ZRENJANIN|\(ZR|KULA|BEOGRAD|SARAJEVO|SKOPLJE|SUBOTICA|NOVI SAD|TUZLA|MOSTAR|MARIBOR|LJUBLJANA'),('cibalia',r'VINKOVCI|DINAMO \(?V'),('hajduk','HAJDUK'),('zagreb',r'^\W*(?:\d+\W+)?(?:NK |NOGOMETNI KLUB )?\W*ZAGREB'),('dinamo','DINAMO'),
 ('lokomotiva','LOKOMOTIVA.*ZAGREB'),('orijent','ORIJENT'),('uljanik','ULJANIK'),('rijeka','RIJEKA|KVARNER'),('osijek','OSIJEK|SLAVONIJA|UDARNIK'),('sibenik','ŠIBENIK'),('varazdin','VARTEKS|VARAŽDIN'),('zadar','ZADAR'),
 ('split',r'^\W*(?:\d+\W+)?(?:R?NK |RADNIČKI NOGOMETNI KLUB |RSD |RFD )?\W*SPLIT'),('istra','ISTRA'),('segesta','SEGESTA'),('karlovac','KARLOVAC'),('borovo','BOROVO'),('tresnjevka','TREŠNJEVKA'),('belisce','BELIŠĆE'),('metalac','METALAC.*ZAGREB'),('gosk','GOŠK|DUBROVNIK'),('junak','JUNAK'),('solin','SOLIN'),('bspk','SLAVONSKI BROD'),('sesvete','SESVETE'),('medimurje','ČAKOVEC')]
def klub(l):
    t=l.upper().replace('Ð','Đ')
    for k,r in KL:
        if re.search(r,t): return k
    return 'x'
IMENA=r'VARAŽDIN|VINKOVCI|ULJANIK|ĐAKOVO|DUBROVNIK|PARTIZAN|ZVEZDA|SARAJEVO|ŽELJEZNIČAR|VOJVODINA|RADNIČKI|VARDAR|VELEŽ|SPLIT|LOKOMOTIVA|METALAC|SPARTAK|NAŠA KRILA|BUDUĆNOST|PONZIANA|POBEDA|14\. OKTOBAR|BSK|OFK|BEOGRAD|MAČVA|NAPREDAK|ZAGREB|BORAC|RABOTNIČKI|SLOBODA|NOVI SAD|TREŠNJEVKA|SUTJESKA|OLIMPIJA|MARIBOR|PROLETER|BOR\b|ČELIK|CRVENKA|SLOVEN|TRNJE|PRIŠTINA|GALENIKA|ZEMUN|RAD\b|HAJDUK|DINAMO|RIJEKA|KVARNER|OSIJEK|SLAVONIJA|BOROVO|LEOTAR|FAMOS|BANIJA|SEGESTA|VARTEKS|ISTRA|ŠIBENIK|KARLOVAC|ORIJENT|BELIŠĆE|TEKSTILAC|ODRED|LJUBLJANA|ALUMINIJ|RUDAR|JEDINSTVO|IGMAN|BRATSTVO|SEVER|JUG|ISTOK|ZAPAD|KOZARA|TROGLAV|JUNAK|GOŠK|SOLIN|UČKA|MLADOST|METALAC|BAČKA|KIKINDA|SLOGA|RUDEŠ|ŽIVINICE|MOSTAR|SLAVEN|LIBERTAS|ZADAR|SUBOTICA'
def zaglavlje(l):
    s=re.sub(r'\bF K\b','FK',l.strip())
    if not s or len(s)>75: return False
    if re.match(r'(?i)stadion|trener|predsed|sekretar|bivši|osnovan|najve|adresa|boja|korzo|sportska|telefon|prva|druga|kup',s): return False
    if re.search(r'br\.|^[A-ZČĆŠĐŽ ]+, ?[A-Z][a-z]|bb',s) and not re.match(r'(NK|FK|OFK|RFK|NOGOM|FUDB)',s): return False
    pre=re.match(r'(?:\(?\d{1,2}[.\)]? +)?(?:[A-Za-z/. ]{0,16} )?(NK|FK|RFK|FD|FDK|SD|SDK|OFK|OFD|CDJA|JRV|JSD|GFK|NOGOMETNI KLUB|FUDBALSKI KLUB|SPORTSKI KLUB|FSD|GSD|RSD|FSK|Nogometni Klub|Fudbalski Klub)\s+[„“"”]?[A-ZČĆŠĐŽ]{3}',s)
    v=re.split(r'[(–]| - |:|trener',re.sub(r'^\(?\d{1,2}[.\)]? +','',s))[0]
    if not pre and not (re.match(r'[„“"”]?[A-ZČĆŠĐŽÐ]{3,}',v) and re.search(IMENA,v+' ') and not re.search(r'[a-zčćšđž]{2,}\s+\d',v)): return False
    if not pre and len(v.split())>3: return False
    if re.search(r'\d\d[.]\d\d[.]\d{4}|\d{1,2}-\d{1,2}-\d\d',s): return False
    return True
MJ1=re.compile(r'^[\s.,]*(?:(?:GK|D|F|MF|HB|FB|O|N|ST|G)\b[\s,]*|[\d/()-]+[\s,]+){0,4}(Zagreb|Split)\b(?!,)')
MJE={}
R=[]
def citaj(f):
    b=os.path.basename(f)[:-4];sez=re.search(r'(19\d\d)[-_]?(\d\d)?',b);sez=sez[1]+('/'+sez[2] if sez[2] else '')
    drugi='second' in b
    L=open(f,encoding='utf8').read().replace('\f','\n').split('\n');k='x';S=collections.defaultdict(list)
    for l in L:
        if zaglavlje(l): k=klub(l);S[k].append('');continue
        if l.strip(): S[k].append(l)
    for k in [z for z in S if z!='x']:
        vid={};star=any('PREZIME' in x for x in S[k]);stop=False
        for l in S[k]:
            if l=='': stop=False
            if star and re.match(r'\s*TRENER',l): stop=True
            if stop: continue
            if LOSE.search(l): continue
            m=VELIKO.match(l)
            if m and re.search(r'[a-zčćšđž]',m['i']) and (re.search(DATV,m['ost']) or re.search(r'\s\d{1,2}',m['ost'])):
                d=re.search(DATV,m['ost']);ost=re.sub(DATV,' ',m['ost'])
                q=MJ1.match(m['ost'][d.end():]) if d else None
                p=m['p'].title().replace('’','');i=re.sub(r'\s+(GK|D|F|MF)$','',m['i']);vid[(i+' '+p)]=god(d) if d else 0
                if q: MJE[re.sub(r'\s+',' ',i+' '+p).strip()]=q[1]
                continue
            if drugi: continue
            for m in MJESOVITO.finditer(l):
                im=re.sub(r'^(?:GK|D|F|MF|HB|FB|C) ','',m['ime'])
                if ' ' in im and not re.search(r'\b[A-ZČĆŠĐŽ]{3,}\b',im):
                    vid[im]=god(m) or vid.get(im,0);q=MJ1.match(l[m.end():])
                    if god(m) and q: MJE[im]=q[1]
        if drugi or not vid:
            t='\n'.join(x for x in S[k] if not LOSE.search(x))
            t=re.sub(r'\s*\n\s*',' \n ',t) if any(re.search(r'\d{1,2}(?:/\d+)?, +[A-ZČĆŠĐŽ]',x) for x in S[k]) and not re.search(r'(?m)^\s*\S+ \S+ \d+[^\n]* 19\d\d ',t) else t
            if ' \n ' in t: t=re.sub(r'\s+',' ',t).replace(' - ',' ; ').replace(' – ',' ; ')
            for l in t.split('\n'):
                for m in MJESOVITO.finditer(l):
                    im=re.sub(r'^(?:GK|D|F|MF) ','',m['ime'])
                    if ' ' in im: vid[im]=god(m) or vid.get(im,0)
        if len(vid)>34: print('PRESKAČEM',sez,k,len(vid));continue
        for im,g in vid.items():
            if g and not 15<=int(sez[:4])-g<=40: continue
            im=re.sub(r' (Gk|GK)$','',re.sub(r'\s+',' ',im).strip());w=im.split()
            if w[0].isupper() and len(w[0])>2 and not w[-1].isupper(): im=' '.join(w[1:]+[w[0].title()])
            R.append(dict(ime=im,g=g,klub=k,sez=sez,f=b,rod=MJE.get(im,'')))
        print(f'{sez:8} {"II" if drugi else "I ":2} {k:7} {len(vid):3} bez god. {sum(1 for x in vid.values() if not x)}')
for f in sorted(glob.glob(D+'*.txt'),key=lambda x:re.search(r'19\d\d',x)[0]+x):
    if re.search(r'(?i)team|roster',f): citaj(f)
json.dump(R,open('/home/claude/hl/izlaz/momcadi.json','w'),ensure_ascii=False,indent=0)
print(len(R),len({(r['ime'],r['g'],r['klub']) for r in R}))
