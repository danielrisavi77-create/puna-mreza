import json
src=open('fetch.py').read().split('# klubovi')[0]; exec(src)
ids=set()
for c in ['Q181216','Q172803','Q318969','Q738876']:
    ids|={x['p'] for x in q('SELECT DISTINCT ?p WHERE {?p p:P54/ps:P54 wd:%s; wdt:P31 wd:Q5}'%c)}
ids=sorted(ids);print(len(ids))
rows=[];clubs=[];born=[]
for i in range(0,len(ids),200):
    v='VALUES ?p {'+' '.join('wd:'+x for x in ids[i:i+200])+'} '
    rows+=q('SELECT ?p ?hr ?en ?mul ?b ?s ?g WHERE {'+v+'?p wikibase:sitelinks ?s. OPTIONAL{?p rdfs:label ?hr FILTER(lang(?hr)="hr")} OPTIONAL{?p rdfs:label ?en FILTER(lang(?en)="en")} OPTIONAL{?p rdfs:label ?mul FILTER(lang(?mul)="mul")} OPTIONAL{?p wdt:P569 ?b} OPTIONAL{?p wdt:P21 ?g}}')
    clubs+=q('SELECT DISTINCT ?p ?c WHERE {'+v+'?p p:P54/ps:P54 ?c}')
    born+=q('SELECT DISTINCT ?p ?pl WHERE {'+v+'?p wdt:P19 ?pl}')
    time.sleep(1)
cl=sorted({x['c'] for x in clubs if x['c'].startswith('Q')});lab={};cn={};print(len(clubs),len(cl))
for i in range(0,len(cl),250):
    v='VALUES ?c {'+' '.join('wd:'+c for c in cl[i:i+250])+'} '
    for x in q('SELECT ?c ?l WHERE {'+v+'?c rdfs:label ?l FILTER(lang(?l)="en")}'): lab[x['c']]=x['l']
    for x in q('SELECT ?c ?n WHERE {'+v+'?c wdt:P17 ?n}'): cn.setdefault(x['c'],[]).append(x['n'])
pl=q('SELECT ?pl ?l WHERE {VALUES ?pl {'+' '.join('wd:'+c for c in sorted({b['pl'] for b in born if b['pl'].startswith('Q')}))+'} ?pl rdfs:label ?l FILTER(lang(?l)="en")}')
json.dump(dict(rows=rows,clubs=clubs,lab=lab,cn=cn,born=born,pl={x['pl']:x['l'] for x in pl}),open('raw.json','w'))
