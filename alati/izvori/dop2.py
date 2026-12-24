import json,re,difflib,collections,glob
src=open('sezone.py').read().split("print(ok)")[0];exec(src)
JUNK=re.compile(r'goal|cup|league|hnl|most |midfield|defend|forward|osijek$|rijeka|hajduk|dinamo|season|total|list|player|premiership|championship',re.I)
cand={}   # (klub, ključ) -> [ime, godina, izvor]
for (b,k),v in F.items():
    n=collections.Counter(x[0] for x in v).most_common(1)[0][0]
    if not JUNK.search(n): cand[(b,k)]=[n,0,'en.wikipedia: '+v[0][1]]
# popisi igrača u engleskoj Wikipediji
for t,b in (('List of HNK Hajduk Split players',0),('List of HNK Rijeka players',2)):
    x=re.sub(r'<!--.*?-->|<ref[^>]*/>|<ref.*?</ref>','',A[t],flags=re.S);c=0
    for r in re.split(r'(?m)^\s*\|-.*$',x):
        n=next((n for l in r.split('\n') if l.lstrip().startswith(('|','!')) for q in re.split(r'\|\||!!',l) if (n:=name(q))),None)
        if n and len(norm(n))>1 and not JUNK.search(n) and re.search(r'(?m)^\s*\|.*\d',r): cand.setdefault((b,key(n)),[n,0,'en.wikipedia: '+t]);c+=1
    print(t,c)
KB=dict(hajduk=0,dinamo=1,rijeka=2,osijek=3)
for f in glob.glob('/home/claude/provjera/nalazi/*.json'):
    if 'sumnjivi' in f: continue
    for x in json.load(open(f)):
        if x.get('sigurno') is True:
            y=x.get('godina');y=int(y) if str(y or '').isdigit() else 0
            q=cand.setdefault((KB[x['klub']],key(x['ime'])),[x['ime'],y,x['izvor']]);q[1]=q[1] or y
new={};ali={};pot=[]
for (b,k),(n,y,s) in cand.items():
    if k in IX[b]: continue
    st=set(k.split());m=[p for q,p in IX[b].items() if len(st&set(q.split()))>=2 and (st<=set(q.split()) or set(q.split())<=st)]
    if not m:
        RAZL={'Zoran Mršić','Dragan Stanić','Petar Bonačić'}  # druga osoba, provjereno
        c=[] if n in RAZL else [q for q in difflib.get_close_matches(k,IX[b],3,.87)]
        m=[IX[b][q] for q in c]
        if m: pot.append((n,m[0][0],b))
    if m: ali.setdefault(f'{m[0][0]}|{m[0][2]}',set()).add(n);continue
    # isti čovjek već u bazi, ali bez ovog kluba: samo ako je ime jedinstveno
    z=ALL.get(k,[]);z=[p for p in z if not y or not p[2] or p[2]==y]
    if len({(p[0],p[2]) for p in z})==1: new.setdefault(f'{z[0][0]}|{z[0][2]}',[z[0][0],z[0][2],set(),s,1])[2].add(b)
    else: new.setdefault(k,[n,y,set(),s,0])[2].add(b)
print('slicna imena spojena',len(pot),pot)
I=json.load(open('info.json'));E_=json.load(open('en.json'));import urllib.parse
w2t={v['wd']:urllib.parse.unquote(k).replace('_',' ') for k,v in E_.items() if v['wd']}
AG={};
for f in glob.glob('/home/claude/provjera/nalazi/sumnjivi_*.json'):
    for x in json.load(open(f)): AG[(x['id'],x['klub'])]=x
N=['Hajduk','Dinamo Zagreb','Rijeka','Osijek','reprezentacija Hrvatske'];rem=[]
for k,n,y,b,s,f in json.load(open('/home/claude/puna-mreza/alati/jedan_izvor.json')):
    a=AG.get((k,N[b]));r=I.get(w2t.get(k,''))
    if s=='wd' and (a and a['ocjena']=='pogresno' or r is not None and str(b) not in r and b not in r and not(a and a['ocjena']=='potvrdeno')): rem.append([k,b,n,(a or {}).get('dokaz') or 'životopis u engleskoj Wikipediji nema seniorski nastup'])
json.dump(dict(novi=sorted([[n,y,sorted(b),s,z] for n,y,b,s,z in new.values()]),alias={k:sorted(v) for k,v in ali.items()},makni=rem),open('/home/claude/puna-mreza/alati/dopuna2.json','w'),ensure_ascii=False,indent=0)
print('novi',len(new),collections.Counter(b for x in new.values() for b in x[2]),'alias',len(ali),'makni',len(rem),[(r[2],r[1]) for r in rem])
print('postojeci bez kluba',[(v[0],v[2]) for v in new.values() if v[4]][:40])
