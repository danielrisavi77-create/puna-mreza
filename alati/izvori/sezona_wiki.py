# Igrači ove sezone s engleske Wikipedije (CC BY-SA 4.0): momčadi klubova i infookviri igrača. python3 alati/izvori/sezona_wiki.py [mapa_predmemorije]
# Za osvježavanje obriši predmemoriju. Ništa se ne uzima sa Sportneta, SofaScorea, Transfermarkta ni FBrefa (uvjeti brane prikupljanje).
import json,os,re,html,subprocess,sys,time,unicodedata,urllib.parse
from collections import Counter
D=os.path.dirname(os.path.abspath(__file__))+'/..';C=sys.argv[1] if len(sys.argv)>1 else '/tmp/wiki';os.makedirs(C,exist_ok=True)
W={1:'GNK_Dinamo_Zagreb',0:'HNK_Hajduk_Split',2:'HNK_Rijeka',3:'NK_Osijek',16:'NK_Lokomotiva_Zagreb',17:'NK_Slaven_Belupo',18:'NK_Istra_1961',23:'NK_Varaždin_(2012)',28:'HNK_Gorica',64:'NK_Rudeš'}
KL={1:r'^(GNK )?Dinamo Zagreb|^Croatia Zagreb',0:r'^(HNK )?Hajduk Split',2:r'^(HNK )?Rijeka',3:r'^(NK )?Osijek',16:r'^(NK )?Lokomotiva( Zagreb)?$',17:r'^(NK )?Slaven( Belupo)?$',18:r'^(NK )?Istra( 1961)?$',23:r'^(NK )?Varaždin$',28:r'^(HNK )?Gorica$',64:r'^(NK )?Rudeš$'}
# prijelazi unutar lige ove sezone, potvrđeni objavama klubova i novina: glasistre.hr 3. 9. 2026. (Taraba), hajduk.hr/vijest/18417 (Skoko)
UZ={('Filip Taraba',64):[18],('Noa Skoko',64):[0]}
ci=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<(style|sup|script).*?</\1>','',x,flags=re.S)))).strip()
pl=lambda s:re.sub(r'[^a-z ]','',unicodedata.normalize('NFD',s.lower().replace('đ','d').replace('ø','o').replace('ı','i').replace('ł','l')).encode('ascii','ignore').decode()).strip()
def daj(u,f):
    f=f'{C}/{f}'
    for p in range(5):
        if os.path.exists(f) and os.path.getsize(f)>9000: break
        subprocess.run(['curl','-sL','-m','30','-A','PunaMreza/1.0 (https://github.com/danielrisavi77-create/puna-mreza)','-o',f,u]);time.sleep(1.2+p*4)
    return open(f,encoding='utf-8',errors='ignore').read()
PL=json.load(open(D+'/players.json'));M={}
for p in PL: M.setdefault(pl(p[0]),[]).append(p)
DOP=[x for x in json.load(open(D+'/sezona_dopuna.json')) if x.get('ime') and x.get('god')] if os.path.exists(D+'/sezona_dopuna.json') else []
def okvir(u,f):
    t=daj(u,f);i=t.find('class="infobox');
    if i<0: return None
    b=t[i:t.find('</table>',i)];b=b if 'career' in b else t[i:i+60000];r=dict(god=0,mj='',ml=[],kl=[],rep=0);m=re.search(r'class="bday">(\d{4})',b);r['god']=int(m[1]) if m else 0;m=re.search(r'class="birthplace"[^>]*>(.*?)</(?:div|td)>',b,re.S);r['mj']=ci(m[1]) if m else ''
    d=''
    for z in re.findall(r'<tr[^>]*>(.*?)</tr>',b,re.S):
        x=ci(z)
        if re.search(r'Youth career|College career',x): d='ml'
        elif 'Senior career' in x: d='kl'
        elif 'International career' in x: d='in'
        elif re.search(r'Managerial|Medal|appearances and goals|caps and goals',x): d=''
        else:
            q=[ci(y) for y in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',z,re.S)]
            if len(q)<2: continue
            n=re.sub(r'^→ ?|\(loan\)','',q[1]).strip()
            if d in('ml','kl'): r[d].append(n)
            if d=='in' and not re.search(r'U-?\d\d|Olympic| B$|youth',n) and not re.search(r'U\d\d',q[1]): r['rep']=1
    return r
R=[];vid=set()
for k,w in W.items():
    t=daj('https://en.wikipedia.org/wiki/'+urllib.parse.quote(w),f'k_{k}.html');d='';n0=len(R)
    for m in re.finditer(r'<h[2-4][^>]*>(.*?)</h[2-4]>|<tr[^>]*>(.*?)</tr>|<p><b>(.*?)</b>',t,re.S):
        if m[1] or m[3]: d=ci(m[1] or m[3]).lower();continue
        r=m[2]
        if 'class="fn"' not in r: continue
        g=re.search(r'>([A-Z]{3})</a>',r);z=[ci(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)];o=next((x for x in z if x in('GK','DF','MF','FW')),None)
        if not(g and o) or re.search('loan|academy|reserve|former|notable|youth|retired|women|second team| ii| b$',d): continue
        n=re.search(r'class="fn"[^>]*>(.*?)</span>',r,re.S)[1];ime=re.sub(r' \(footballer.*','',ci(n));l=re.search(r'href="(https?:[^"]+|/wiki/[^"]+)"',n);u=l[1] if l and 'redlink' not in l[1] else ''
        if (pl(ime)) in vid: print('dvaput',ime,k);continue
        vid.add(pl(ime));R.append(dict(ime=ime,klub=k,poz=['GK','DF','MF','FW'].index(o),broj=int(z[0]) if z and z[0].isdigit() else 0,drz=g[1],url=urllib.parse.urljoin('https://en.wikipedia.org',html.unescape(u)) if u else ''))
    print(k,w,len(R)-n0,flush=True)
O=[];bez=0
for r in R:
    q=okvir(r['url'],'i_'+re.sub(r'\W','_',pl(r['ime']))+'.html') if r['url'] else None
    c=[p for p in M.get(pl(r['ime']),[]) if q and q['god'] and p[2]==q['god'] or not(q and q['god']) and p[2]>1984];p=c[0] if len(c)==1 else None
    g=q and q['god'] or p and p[2] or next((x['god'] for x in DOP if pl(x['ime'])==pl(r['ime'])),0) or 0
    bio=set();dij=-1;rep=-1
    if q:
        bio={k for k,x in KL.items() for n in q['kl'] if re.search(x,n)};dij=int(any(re.search(KL[r['klub']],n) for n in q['ml']));rep=q['rep']
    if p: a4,a5=(p+[0]*6)[4:6];bio|={k for k in KL if (a4>>k&1 if k<32 else a5>>k-64&1)}
    uz=UZ.get((r['ime'],r['klub']),[]);t=12 if q and (rep or len(set(q['kl']))>=4) else 4 if q or 0<g<2006 else 0
    O.append([r['ime'],g,t,r['klub'],r['poz'],r['broj'],rep,dij,0 if r['drz']=='CRO' else 1,sorted(bio-{r['klub']}),uz]);bez+=not g
O.sort(key=lambda x:(x[3],x[4],x[0]));assert len({(x[0],x[1]) for x in O})==len(O);assert len({x[3] for x in O})==10 and min(Counter(x[3] for x in O).values())>=18,'premalo igrača u nekom klubu'
json.dump(dict(ime='2026/27',stanje=time.strftime('%-d. %-m. %Y.'),igraci=O),open(D+'/sezona.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(O),'bez godine',bez,'bez stranice',sum(x[6]<0 for x in O),'reprezentativci',sum(x[6]==1 for x in O),'djeca kluba',sum(x[7]==1 for x in O),'razredi',Counter(x[2] for x in O))
