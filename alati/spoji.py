import json,re,gzip,sys,time,collections
sys.path.insert(0,'/home/claude/puna-mreza/alati');import os;os.chdir('/home/claude/puna-mreza/alati')
from an import P as W0,A,NAT,d
src=open('fetch.py').read().split('# klubovi')[0];exec(src);wq=q
os.chdir('/home/claude/izvori')
exec(open('dbp.py').read().split('for c in')[0]);dq=q
E=json.load(open('en.json'));H=json.load(open('hr_raw.json'))
pp=gzip.open('hr_props.sql.gz','rt',encoding='utf8',errors='replace').read()
wd=dict(re.findall(r"\((\d+),'wikibase_item','(Q\d+)'",pp))
clean=lambda s:re.sub(r'[\u200e\u200f]','',s).strip()
kat=lambda t:{clean(k).lower() for k in re.findall(r'\[\[\s*Kategorija\s*:\s*([^\]|]+)',t)}
HK={0:'nogometaši hajduka',1:'nogometaši dinama',2:'nogometaši hnk rijeke',3:'nogometaši nk osijeka',4:'hrvatski nogometni reprezentativci',16:'nogometaši nk lokomotive',17:'nogometaši nk slaven belupa',18:'nogometaši nk istra 1961',19:'nogometaši hnk šibenika',20:'nogometaši nk zagreba',21:'nogometaši nk inter zaprešić'}
HR={}
for i,x in H.items():
    c=kat(x['x']);f={b for b,k in HK.items() if k in c}
    if 'vratari hajduka' in c: f.add(0)
    if f: HR[wd.get(i) or 'hr:'+x['t']]=(re.sub(r' \(.*\)','',x['t']),f,x['x'])
EK={0:'HNK_Hajduk_Split_players',1:'GNK_Dinamo_Zagreb_players',2:'HNK_Rijeka_players',3:'NK_Osijek_players',4:"Croatia_men's_international_footballers",16:'NK_Lokomotiva_Zagreb_players',17:'NK_Slaven_Belupo_players',18:'NK_Istra_1961_players',19:'HNK_Šibenik_players',20:'NK_Zagreb_players',21:'NK_Inter_Zaprešić_players'}
CO={5:('Italy',['Serie_A','Serie_B','Serie_C','Serie_D','Serie_C1','Serie_C2']),6:('Germany',['Bundesliga','2._Bundesliga','3._Liga','Regionalliga','Oberliga_(football)']),7:('Spain',['La_Liga','Segunda_División','Segunda_División_B','Primera_Federación','Segunda_Federación','Tercera_División']),8:('France',['Ligue_1','Ligue_2','Championnat_National']),9:('Turkey',['Süper_Lig','TFF_First_League','TFF_Second_League']),13:('Belgium',['Belgian_Pro_League','Challenger_Pro_League','Belgian_Second_Division']),14:('Austria',['Austrian_Football_Bundesliga','2._Liga_(Austria)','Austrian_Regionalliga','Austrian_Landesliga','Austrian_2._Landesliga']),15:('Bosnia_and_Herzegovina',['Premier_League_of_Bosnia_and_Herzegovina','First_League_of_the_Federation_of_Bosnia_and_Herzegovina','First_League_of_the_Republika_Srpska'])}
en=lambda s:s.replace('%27',"'")
EN={}
for i,x in E.items():
    c={en(k) for k in x['cat']};f={b for b,k in EK.items() if k in c}
    for b,(z,l) in CO.items():
        if f"Expatriate_men's_footballers_in_{z}" in c or any(k+'_players' in c for k in l): f.add(b)
    if c&{"Expatriate_men's_footballers_in_West_Germany","Expatriate_men's_footballers_in_East_Germany"}: f.add(6)
    EN[x['wd'] or 'en:'+i]=(re.sub(r' \(.*\)','',x['n'] or i.replace('_',' ')),f,x['b'])
ids=sorted({k for k in [*HR,*EN] if k[0]=='Q'}-set(W0));print('novih id',len(ids),'bez id',sum(k[0]!='Q' for k in [*HR,*EN]))
# karijere novih igrača s Wikidate
rows=[];clubs=[];born=[]
for i in range(0,len(ids),200):
    v='VALUES ?p {'+' '.join('wd:'+x for x in ids[i:i+200])+'} '
    rows+=wq('SELECT ?p ?hr ?en ?mul ?b ?s ?g WHERE {'+v+'?p wikibase:sitelinks ?s; wdt:P31 wd:Q5. OPTIONAL{?p rdfs:label ?hr FILTER(lang(?hr)="hr")} OPTIONAL{?p rdfs:label ?en FILTER(lang(?en)="en")} OPTIONAL{?p rdfs:label ?mul FILTER(lang(?mul)="mul")} OPTIONAL{?p wdt:P569 ?b} OPTIONAL{?p wdt:P21 ?g}}')
    clubs+=wq('SELECT DISTINCT ?p ?c WHERE {'+v+'?p p:P54/ps:P54 ?c}');born+=wq('SELECT DISTINCT ?p ?pl WHERE {'+v+'?p wdt:P19 ?pl}');time.sleep(1)
cl=sorted({x['c'] for x in clubs if x['c'][0]=='Q'}-set(d['lab']));lab={};cn={}
for i in range(0,len(cl),250):
    v='VALUES ?c {'+' '.join('wd:'+c for c in cl[i:i+250])+'} '
    for x in wq('SELECT ?c ?l WHERE {'+v+'?c rdfs:label ?l FILTER(lang(?l)="en")}'): lab[x['c']]=x['l']
    for x in wq('SELECT ?c ?n WHERE {'+v+'?c wdt:P17 ?n}'): cn.setdefault(x['c'],[]).append(x['n'])
bp={}
for z,b in (('Zagreb',10),('Split,_Croatia',12)):
    for x in dq('SELECT DISTINCT ?p WHERE {?p dbo:birthPlace <http://dbpedia.org/resource/%s>; dct:subject ?c. FILTER(regex(str(?c),"footballers|_players"))}'%z): bp.setdefault(x['p'].split('/resource/')[1],set()).add(b)
json.dump(dict(rows=rows,clubs=clubs,born=born,lab=lab,cn=cn,en={k:[n,sorted(f|bp.get(next((i for i,x in E.items() if (x['wd'] or 'en:'+i)==k),''),set())),b] for k,(n,f,b) in EN.items()},hr={k:[n,sorted(f)] for k,(n,f,_) in HR.items()}),open('/home/claude/puna-mreza/alati/dopuna.json','w'),ensure_ascii=False)
print(len(HR),len(EN),len(rows),len(cl))
