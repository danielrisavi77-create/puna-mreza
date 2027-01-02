# Granice županija (Natural Earth, javno dobro) i igrači sezone -> karta/podaci.json. python3 karta/podaci.py /putanja/ne_10m_admin_1_states_provinces.geojson
import json,sys,math,os
D=os.path.dirname(os.path.abspath(__file__));H=[f for f in json.load(open(sys.argv[1]))['features'] if f['properties']['adm0_a3']=='HRV']
# ime, akuzativ, lokativ, tko drži u probi, izazivač
I={'20':('Međimurje','Međimurje','Međimurju',23,1),'10':('Virovitica','Viroviticu','Virovitici',3,17),'06':('Podravina','Podravinu','Podravini',17,1),'14':('Osijek','Osijek','Osijeku',3,0),'18':('Istra','Istru','Istri',18,2),'19':('Dubrovnik','Dubrovnik','Dubrovniku',0,1),'03':('Sisak','Sisak','Sisku',1,28),'04':('Karlovac','Karlovac','Karlovcu',28,1),'13':('Zadar','Zadar','Zadru',1,0),'16':('Vukovar','Vukovar','Vukovaru',3,1),'17':('Split','Split','Splitu',0,1),'05':('Varaždin','Varaždin','Varaždinu',23,1),'02':('Zagorje','Zagorje','Zagorju',1,23),'01':('Zagrebački kraj','Zagrebački kraj','Zagrebačkom kraju',28,1),'08':('Primorje','Primorje','Primorju',2,18),'15':('Šibenik','Šibenik','Šibeniku',0,1),'09':('Lika','Liku','Lici',2,0),'07':('Bjelovar','Bjelovar','Bjelovaru',1,17),'21':('Zagreb','Zagreb','Zagrebu',1,64),'12':('Brod','Brod','Brodu',3,0),'11':('Požega','Požegu','Požegi',3,1)}
k=math.cos(math.radians(44.6));S=2.42;pr=lambda p:[round((p[0]-16.47)*k*S,3),round(-(p[1]-44.48)*S,3)];O=[]
def pov(r): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1]))/2
def sred(r):
    A=pov(r);f=[(a[0]*b[1]-b[0]*a[1]) for a,b in zip(r,r[1:]+r[:1])];return [sum((a[i]+b[i])*q for a,b,q in zip(r,r[1:]+r[:1],f))/(6*A) for i in(0,1)]
for f in H:
    g=f['geometry'];P=[p[0] for p in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']])];c=f['properties']['iso_3166_2'][3:]
    R=sorted(([pr(p) for p in r[:-1]] for r in P),key=lambda r:-abs(pov(r)))
    if 'Požega' in(f['properties'].get('name_en') or ''): c='11'   # u izvoru i Požeško-slavonska nosi oznaku HR-12
    n,a,l,d,z=I[c];m=sred(R[0]);O.append(dict(id=c,ime=n,aku=a,lok=l,drzi=d,zeli=z,sred=[round(x,3) for x in m],p=[r for r in R if abs(pov(r))>.004]))
assert len({o['id'] for o in O})==21
# pojednostavi: zajednička granica dijeli se na lukove između čvorišta, pa susjedi ostaju priljubljeni
def dp(a,e):
    if len(a)<3: return a
    (x,y),(u,v)=a[0],a[-1];L=math.hypot(u-x,v-y) or 1e-9;d=[abs((u-x)*(y-q)-(x-p)*(v-y))/L if L>1e-6 else math.hypot(p-x,q-y) for p,q in a[1:-1]];m=max(d);i=d.index(m)+1
    return [a[0],a[-1]] if m<e else dp(a[:i+1],e)[:-1]+dp(a[i:],e)
N={}
for o in O:
    for r in o['p']:
        for a,b in zip(r,r[1:]+r[:1]): N.setdefault(tuple(a),set()).add(tuple(b));N.setdefault(tuple(b),set()).add(tuple(a))
for o in O:
    P=[]
    for r in o['p']:
        r=[tuple(x) for x in r];c=[i for i,x in enumerate(r) if len(N[x])>2]
        if len(c)<2: j=min(range(len(r)),key=lambda i:r[i]);r=r[j:]+r[:j];c=[0,max(range(len(r)),key=lambda i:math.dist(r[0],r[i]))]
        q=[]
        for i,j in zip(c,c[1:]+[c[0]+len(r)]):
            a=[r[t%len(r)] for t in range(i,j+1)];z=a[0]>a[-1];a=dp(a[::-1] if z else a,.011);q+=(a[::-1] if z else a)[:-1]
        if len(q)>3: P.append(q)
    o['p']=P
KL=json.load(open(D+'/../alati/klubovi.json'));red=list(KL)
K={k:[KL[k][0],red.index(k)] for k in('0','1','2','3','16','17','18','23','28','64')}
Q=[[x[0],x[3],x[9],x[4],x[2]] for x in json.load(open(D+'/../alati/sezona.json'))['igraci'] if x[2]>=4]   # ime, klub, bivši, pozicija, poznatost
json.dump(dict(klubovi=K,zupanije=O,igraci=Q),open(D+'/podaci.json','w'),ensure_ascii=False,separators=(',',':'));print(len(O),len(Q),K)
