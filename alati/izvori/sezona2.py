# Dopuna: datum i mjesto rođenja te svi HNL klubovi svakog igrača s nastupom. python3 alati/izvori/sezona2.py
import json,os,re,html,sys
from concurrent.futures import ThreadPoolExecutor as X
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
from sezona import R,K,daj,cist,SID
I={v:k for k,v in K.items()};P=[r for r in R if r['nast']]
def f(r):
    t=daj(f"/nogomet/klubovi/{I[r['klub']]}/?igracID={r['id']}&sID={SID}",f"p_{r['id']}.html");p=cist(re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S))
    m=re.search(r'rođen (\d\d)\.(\d\d)\.(\d{4})\.(?: u (.{2,60}?))?(?= Igračka karijera| Dnevnik| Klub i sezona)',p);r['god']=int(m[3]) if m else 0;r['dan']=f'{m[3]}-{m[2]}-{m[1]}' if m else '';r['mj']=(m[4] or '').strip() if m else ''
    q=re.search(r'Igračka karijera(.*?)(Dnevnik utakmica|$)',p);r['kar']=sorted({a.strip() for a in re.findall(r'([A-ZČĆŽŠĐ][^,/]*?), \d{4}/\d\d',q[1] if q else '')}-{'Nastupi Golovi Asistencije Kartoni Minutaža'});r['kar']=[re.sub(r'^.*(Minutaža|\d) ','',k) for k in r['kar']]
with X(3) as x: list(x.map(f,P))
json.dump(P,open(D+'/../sezona_sirovo.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print(len(P),'bez godine',[r['ime'] for r in P if not r['god']],'bez mjesta',sum(not r['mj'] for r in P));print(Counter(re.search(r'\((.*?)\)',r['mj'])[1] if '(' in r['mj'] else 'HR?' for r in P).most_common(60));print(Counter(k for r in P for k in r['kar']));print(P[30])
