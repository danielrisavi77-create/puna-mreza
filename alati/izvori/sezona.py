# Igrači ove sezone po klubu, sa Sportnetove statistike (samo činjenice: broj, pozicija, nastupi, golovi, asistencije, kartoni, minute).
# python3 alati/izvori/sezona.py [mapa_predmemorije]  ->  alati/sezona_sirovo.json   (sezona 2026/27 = sID 37)
import re,html,json,os,sys,time,subprocess
SID=37;K={'dinamo':1,'hajduk':0,'rijeka':2,'osijek':3,'lokomotiva':16,'slavenbelupo':17,'istra1961':18,'varazdin':23,'gorica':28,'rudes':64}
C=sys.argv[1] if len(sys.argv)>1 else '/tmp/sez';os.makedirs(C,exist_ok=True)
def daj(u,f):
    f=f'{C}/{f}'
    if not os.path.exists(f) or os.path.getsize(f)<500: subprocess.run(['curl','-s','-m','30','-o',f,'https://sportnet.hr'+u],check=True);time.sleep(.7)
    return open(f,encoding='utf-8').read()
cist=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip();R=[]
for k,s in K.items():
    t=daj(f'/nogomet/klubovi/{k}/?p=igraci&sID={SID}',f'ig_{k}.html')
    for i,n in enumerate(('Vratari','Braniči','Vezni igrači','Napadači')):
        m=re.search(rf'<h2>{n}</h2>(.*?)</table>',t,re.S)
        for r in re.findall(r'<tr class="tablicaVelika">(.*?)</tr>',m[1] if m else '',re.S):
            c=[cist(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)];z,cr=map(int,re.search(r'(\d+)\s*/\s*(\d+)',c[6]).groups())
            R.append(dict(id=int(re.search(r'igracID=(\d+)',r)[1]),ime=c[2],klub=s,poz=i,broj=int(c[0] or 0),nast=int(c[3]),gol=int(c[4]),as_=int(c[5]),zuti=z,crveni=cr,min=int(c[7])))
json.dump(R,open(os.path.dirname(os.path.abspath(__file__))+'/../sezona_sirovo.json','w'),ensure_ascii=False,indent=0)
if __name__=='__main__':
    from collections import Counter
    print(len(R),'igrača, s nastupom',sum(r['nast']>0 for r in R),Counter(r['klub'] for r in R if r['nast']));print('više klubova',[r['ime'] for r in R if sum(q['id']==r['id'] and q['nast']>0 for q in R)>1])
