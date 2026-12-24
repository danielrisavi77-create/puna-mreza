"""Spaja popise momčadi (momcadi.py) i provjerene nalaze pretrage u ../dopuna3.json."""
import json,re,collections,difflib,unicodedata,glob
n=lambda t:' '.join(sorted(re.sub(r'[^a-z ]',' ',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d').replace('ð','d')) if not unicodedata.combining(c))).replace('dj','d').split()))
pr=lambda t:n(t.split()[-1]) or n(t);sl=lambda a,b:difflib.SequenceMatcher(None,a,b).ratio()
B=dict(hajduk=0,dinamo=1,rijeka=2,osijek=3,zagreb=20,lokomotiva=16)
P=json.load(open('../players_prije3.json'));R=[r for r in json.load(open('/home/claude/hl/izlaz/momcadi.json'))+json.load(open('/home/claude/hl/izlaz/momcadi2.json')) if r['klub'] in B]
NISU={('Vjekoslav Vranković',1937),('Stjepan Bošnjak',1955),('Dražen Živković',1970),('Željko Brkić',1969)}
ISTI={'Mato Kasač':'Matej Kasač','Krešo Gucmirtl':'Krešimir Gucmirtl','Milenko Miličević':'Miljenko Milićević','Milenko Milićević':'Miljenko Milićević','Alojz Lukić':'Alojzije Lukić','Franjo Lfl':'Franjo Wölfl','Anton Balent':'Antun Balent','Jure Raspar':'Jure Raspor'}
O=[]   # osobe iz popisa: ime, godine, klubovi
for r in sorted(R,key=lambda r:(not r['g'],r['ime'])):
    r['ime']=ISTI.get(r['ime'],r['ime']).replace('Ð','Đ').replace('ð','đ');a=n(r['ime']);c=None
    for o in O:
        zaj=r['klub'] in o['k'];d=abs(r['g']-o['g']) if r['g'] and o['g'] else 0
        if d>(22 if zaj else 1): continue
        if a in o['n'] or (r['g'] and r['g']==o['g'] and set(r['klub'].split())&set(o['k']) and sl(pr(r['ime']),pr(o['ime']))>.8 and sl(a,n(o['ime']))>.8): c=o;break
    if not c: c=dict(ime=r['ime'],im=collections.Counter(),n=set(),g=r['g'],gg=collections.Counter(),k=collections.defaultdict(set),rod=set());O.append(c)
    c['im'][r['ime']]+=1;c['n'].add(a);c['gg'][r['g']]+=bool(r['g']);c['g']=c['gg'].most_common(1)[0][0];c['k'][r['klub']].add(r['sez']);c['rod']|={r['rod']}-{''}
ix=collections.defaultdict(list);py=collections.defaultdict(list)
for p in P:
    py[p[2]].append(p)
    for x in [p[0]]+(p[1].split(' / ') if p[1] else []): ix[n(x)].append(p)
novi=[];dodaj=[];godina=[];pregled=[]
for o in O:
    ime=o['im'].most_common(1)[0][0];cl=sorted(B[k] for k in o['k']);izv='godišnjaci: '+', '.join(sorted({s for v in o['k'].values() for s in v})[:4])
    y0=min(int(s[:4]) for v in o['k'].values() for s in v)
    c=[p for a in o['n'] for p in ix.get(a,[]) if (not o['g'] and (any(p[4]>>b&1 for b in cl) or (p[2] and 15<=y0-p[2]<=36))) or o['g'] and not p[2] or abs(p[2]-o['g'])<=(22 if any(p[4]>>b&1 for b in cl) else 2)]
    if not c and o['g'] and (ime,o['g']) not in NISU:
        c=[p for p in py[o['g']] if sl(pr(ime),pr(p[0]))>.84 and (sl(n(ime),n(p[0]))>.72 or n(ime).split()[0][:2]==n(p[0]).split()[0][:2])and any(p[4]>>b&1 for b in cl)]
    if c:
        c.sort(key=lambda p:-sum(p[4]>>b&1 for b in cl));p=c[0];i=f'{p[0]}|{p[2]}'
        f=[b for b in cl if not p[4]>>b&1]
        if f: dodaj.append([i,f,izv])
        if not p[2] and o['g']: godina.append([i,o['g']])
        continue
    if not set(cl)&{0,1,2,3}: continue
    d=[p for a in o['n'] for p in ix.get(a,[]) if any(p[4]>>b&1 for b in cl if b<4)]
    if d: pregled.append((ime,o['g'],cl,d[0][0],d[0][2]))
    rb=[{'Zagreb':10,'Split':12}[x] for x in o['rod']] if len(o['rod'])==1 else []
    novi.append([ime,o['g'],cl+rb,izv,[x for x in o['im'] if n(x)!=n(ime)]])
S=collections.defaultdict(set)
for r in R: S[r['klub']].add(r['sez'])
Z=('fbref','sportnet','calcio','worldfootball','transfermarkt','statscrew','footballdatabase');ag=[];odb=[]
imaju=collections.defaultdict(list)
for p in P:
    for b in range(4):
        if p[4]>>b&1:
            for x in [p[0]]+(p[1].split(' / ') if p[1] else []): imaju[b].append(x)
for x in novi:
    for b in x[2]: imaju[b]+= [x[0]]+x[4]
for f in sorted(glob.glob('/home/claude/provjera/n50/*.json')):
    for r in json.load(open(f)):
        if not r.get('sigurno') or any(z in r['izvor'] for z in Z) or ' ' not in r['ime']: continue
        b=B[r['klub']];a=n(r['ime'])
        if any(n(x)==a or (pr(x)==pr(r['ime']) and n(x)[:0]=='' and (x.split()[0][:3].lower()==r['ime'].split()[0][:3].lower())) or sl(n(x),a)>.88 for x in imaju[b]): continue
        z=re.findall(r'19\d\d/\d\d|19\d\d',r.get('sezone') or '')
        (odb if z and any(q in S[r['klub']] for q in z) else ag).append([r['ime'],r.get('godina') or 0,[b],r['izvor'],[],r.get('sezone')])
        imaju[b].append(r['ime'])
ag.append(['Zdenko Iskra',1953,[0],'godišnjak 1983/84 (Z. Iskra) i sl.wikipedia',[],None])
ag.append(['Ivica Beljan',0,[3],'https://nk-osijek.hr/klub/povijest/bijelo-plavi-kroz-povijest/',[],None])
print('novi',len(novi),collections.Counter(b for x in novi for b in x[2]));print('dodaj',len(dodaj),dodaj);print('godina',len(godina))
print('ISTO IME DRUGA GODINA',pregled);print('agenti',len(ag),[(x[0],x[1],x[2][0],x[5]) for x in ag]);print('odbijeno (nema ga u popisu te sezone)',[(x[0],x[2][0],x[5]) for x in odb])
z=[f"{x[0]} {x[1]} {x[2]} {x[4] or ''}" for x in novi];print(z)
json.dump(dict(novi=novi+[x[:5] for x in ag],dodaj=dodaj,godina=godina),open('../dopuna3.json','w'),ensure_ascii=False,indent=0)
