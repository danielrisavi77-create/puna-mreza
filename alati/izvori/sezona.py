# Igrači ove sezone po klubu, sa Sportnetove statistike (samo činjenice: broj, pozicija, nastupi, golovi, asistencije, kartoni, minute).
# python3 alati/izvori/sezona.py [mapa_predmemorije]  ->  alati/sezona_sirovo.json   (sezona 2026/27 = sID 37)
import json,os,sys,time,subprocess
SID=37;K={'dinamo':1,'hajduk':0,'rijeka':2,'osijek':3,'lokomotiva':16,'slavenbelupo':17,'istra1961':18,'varazdin':23,'gorica':28,'rudes':64}
C=sys.argv[1] if len(sys.argv)>1 else '/tmp/sez';os.makedirs(C,exist_ok=True)
def daj(u,f):
    f=f'{C}/{f}'
    if not os.path.exists(f) or os.path.getsize(f)<500: subprocess.run(['curl','-s','-m','30','-o',f,'https://sportnet.hr'+u],check=True);time.sleep(.7)
    return open(f,encoding='utf-8').read()
from sezona_popis import cist, popis

R=[]
for k,s in K.items():
    t=daj(f'/nogomet/klubovi/{k}/?p=igraci&sID={SID}',f'ig_{k}.html')
    R.extend(popis(t, s))

if __name__=='__main__':
    with open(os.path.dirname(os.path.abspath(__file__))+'/../sezona_sirovo.json','w',encoding='utf-8') as f:
        json.dump(R,f,ensure_ascii=False,indent=0)
    from collections import Counter
    print(len(R),'igrača, s nastupom',sum(r['nast']>0 for r in R),Counter(r['klub'] for r in R if r['nast']));print('više klubova',[r['ime'] for r in R if sum(q['id']==r['id'] and q['nast']>0 for q in R)>1])

