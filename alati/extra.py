import json
src=open('fetch.py').read().split('# klubovi')[0]; exec(src)
a=q('SELECT DISTINCT ?p ?s ?hr ?en ?b WHERE {?p p:P54/ps:P54 wd:Q134479; wdt:P31 wd:Q5; wikibase:sitelinks ?s. OPTIONAL{?p rdfs:label ?hr FILTER(lang(?hr)="hr")} OPTIONAL{?p rdfs:label ?en FILTER(lang(?en)="en")} OPTIONAL{?p wdt:P569 ?b}}')
s=[x['p'] for x in q('SELECT DISTINCT ?p WHERE {?p wdt:P1532 wd:Q224; wdt:P106 wd:Q937857}')]
t=q('SELECT DISTINCT ?p ?l WHERE {?p wdt:P1344 ?t; wdt:P106 wd:Q937857; wdt:P27 wd:Q224. ?t rdfs:label ?l FILTER(lang(?l)="en")}')
json.dump(dict(nat=a,sport=s,ev=t),open('extra.json','w'))
from an import P,HR,A
ev={}
for x in t: ev.setdefault(x['p'],[]).append(x['l'])
m=[(x['s'],x['n'],x['y'],len(ev.get(p,[])),[e for e in ev.get(p,[]) if 'World Cup' in e or 'Euro' in e][:2]) for p,x in P.items() if HR not in x['c'] and (p in s or p in ev)]
m.sort(reverse=True);print(len(a),len(s),len(m));[print(x) for x in m[:110]]
