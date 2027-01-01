# Godine rođenja koje fale: stranica igrača na Wikipediji povezana s popisa momčadi -> sezona_dopuna.json; zatim nalazi iz provjere (o*.json)
import json,os,re,html,subprocess,time,glob
from sezona3 import P,pl,C
D=os.path.dirname(os.path.abspath(__file__))+'/..';f=D+'/sezona_dopuna.json';N={x['id']:x for x in json.load(open(f))} if os.path.exists(f) else {}
for r in P:
    if r['god'] or N.get(r['id'],{}).get('god'): continue
    t=open(f"{C}/w_{r['klub']}.html").read();a=set(pl(r['ime']).split());L=[(h,html.unescape(n)) for h,n in re.findall(r'class="fn"[^>]*>\s*<a[^>]*href="(https://en\.wikipedia\.org/wiki/[^"#?]+)"[^>]*>([^<]+)<',t) if len(a&set(pl(n).split()))>=min(2,len(a))]
    if len({h for h,_ in L})!=1: continue
    g=f"{C}/b_{r['id']}.html"
    if not os.path.exists(g): subprocess.run(['curl','-sL','-m','25','-A','PunaMreza/1.0 (github.com/danielrisavi77-create/puna-mreza)','-o',g,L[0][0]]);time.sleep(1.5)
    b=re.search(r'class="bday">(\d{4})',open(g).read()) if os.path.exists(g) else None
    if b: N[r['id']]=dict(id=r['id'],god=int(b[1]),drz=r['drz'],izvor=L[0][0])
n0=len(N);I={r['id']:r for r in P}
for o in sorted(glob.glob(C+'/o?.json')):
    for x in json.load(open(o)):
        r=I.get(x['id'])
        if not r: continue
        y=N.setdefault(r['id'],dict(id=r['id'],god=0,drz='',izvor=''));g=int(x.get('god') or 0);d=x.get('drz') or ''
        if r['god'] and g and g!=r['god']: print('razlika u godini',r['ime'],r['god'],g)
        if not r['god'] and not y['god'] and 1985<g<2011: y.update(god=g,izvor=x.get('izvor',''))
        if not r['drz'] and not y['drz'] and re.fullmatch('[A-Z]{3}',d): y.update(drz=d,izvor=y['izvor'] or x.get('izvor',''))
N={k:v for k,v in N.items() if v['god'] or v['drz']};json.dump(sorted(N.values(),key=lambda x:x['id']),open(f,'w'),ensure_ascii=False,indent=0);print('s Wikipedije',n0,'ukupno dopuna',len(N))
