# Državljanstvo s popisa momčadi na engleskoj Wikipediji; ispis onoga što treba provjeriti rukom
import json,os,re,html,subprocess,time,unicodedata
D=os.path.dirname(os.path.abspath(__file__));P=json.load(open(D+'/../sezona_sirovo.json'));C='/tmp/sez'
W={1:'GNK_Dinamo_Zagreb',0:'HNK_Hajduk_Split',2:'HNK_Rijeka',3:'NK_Osijek',16:'NK_Lokomotiva_Zagreb',17:'NK_Slaven_Belupo',18:'NK_Istra_1961',23:'NK_Varaždin_(2012)',28:'HNK_Gorica',64:'NK_Rudeš'}
pl=lambda s:re.sub(r'[^a-z ]','',unicodedata.normalize('NFD',s.lower().replace('đ','d').replace('ø','o').replace('ı','i')).encode('ascii','ignore').decode()).strip()
L={}
for k,w in W.items():
    f=f'{C}/w_{k}.html'
    for _ in range(4):
        if os.path.exists(f) and os.path.getsize(f)>20000: break
        subprocess.run(['curl','-sL','-m','30','-A','PunaMreza/1.0 (github.com/danielrisavi77-create/puna-mreza)','-o',f,'https://en.wikipedia.org/wiki/'+w]);time.sleep(4)
    t=open(f).read();L[k]=[]
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S):
        c=re.findall(r'<td[^>]*>(.*?)</td>',r,re.S);n=re.search(r'class="fn"[^>]*>(.*?)</span>',r,re.S)
        g=re.search(r'>([A-Z]{3})</a>',r)
        if n and g and len(c)>=4: L[k].append((html.unescape(re.sub('<[^>]+>','',n[1])).strip(),html.unescape(g[1]),re.sub('<[^>]+>','',c[0]).strip()))
    print(k,w,len(L[k]),L[k][:2])
ne={}
for r in P:
    a=set(pl(r['ime']).split());b=[x for x in L[r['klub']] if len(a&set(pl(x[0]).split()))>=(2 if len(a)>1 and len(pl(x[0]).split())>1 else 1)] or [x for x in L[r['klub']] if pl(x[0]).split()[-1:]==pl(r['ime']).split()[-1:]]
    r['drz']=b[0][1] if len(b)==1 else ''
    if not(r['drz'] and r['god']): ne.setdefault(r['klub'],[]).append(r)
json.dump(P,open(D+'/../sezona_sirovo.json','w'),ensure_ascii=False,indent=0)
print('bez državljanstva',sum(not r['drz'] for r in P),'treba provjeru',{k:len(v) for k,v in ne.items()})
json.dump({k:[dict(id=r['id'],ime=r['ime'],pozicija=['vratar','branič','vezni','napadač'][r['poz']],broj=r['broj'],nastupi=r['nast'],god=r['god'],drzavljanstvo=r['drz']) for r in v] for k,v in ne.items()},open('/tmp/sez/provjera.json','w'),ensure_ascii=False,indent=0)
