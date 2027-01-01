# sezona_sirovo.json + sezona_dopuna.json (ručno provjereno) -> sezona.json za stranicu
import json,os,re
D=os.path.dirname(os.path.abspath(__file__))+'/..';P=json.load(open(D+'/sezona_sirovo.json'));f=D+'/sezona_dopuna.json';N={str(x['id']):x for x in json.load(open(f))} if os.path.exists(f) else {}
K={'Dinamo':1,'Hajduk':0,'Rijeka':2,'Osijek':3,'Lokomotiva':16,'Slaven Belupo':17,'Istra 1961':18,'Varaždin':23,'Gorica':28,'Rudeš':64};O=[]
Z={}
for r in sorted(P,key=lambda r:-r['nast']): Z.setdefault(r['id'],[]).append(r)
for r,*jos in Z.values():   # prijelaz unutar lige: jedna sličica, u klubu s više nastupa, a vrijedi za oba kluba
    for q in jos:
        for k in('nast','gol','as_','min','crveni'): r[k]+=q[k]
    n=N.get(str(r['id']),{});g=r['god'] or n.get('god') or 0;d=r['drz'] or n.get('drz') or '';t=12 if r['nast']>=15 else 4 if r['nast']>=6 else 0
    O.append([re.sub(r'\s+',' ',r['ime']),g,t,r['klub'],r['poz'],r['broj'],r['nast'],r['gol'],r['as_'],r['min'],r['crveni'],-1 if not d else 0 if d=='CRO' else 1,sorted({K[k] for k in r['kar'] if k in K}-{r['klub']}),[q['klub'] for q in jos]])
O.sort(key=lambda x:(x[3],x[4],x[0]));assert len({(x[0],x[1]) for x in O})==len(O)
json.dump(dict(ime='2026/27',stanje='20. prosinca 2026.',igraci=O),open(D+'/sezona.json','w'),ensure_ascii=False,separators=(',',':'));print(len(O),'bez godine',sum(not x[1] for x in O),'bez državljanstva',sum(x[11]<0 for x in O))
