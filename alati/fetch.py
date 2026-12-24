import urllib.request,urllib.parse,json,time
UA={'User-Agent':'mreza-prototip/0.1 (prototype game)','Accept':'application/sparql-results+json'}
def q(s):
    for t in range(4):
        try:
            r=urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':s}).encode(),headers=UA)
            return [{k:v['value'].split('/entity/')[-1] for k,v in b.items()} for b in json.load(urllib.request.urlopen(r,timeout=90))['results']['bindings']]
        except Exception as e: print('retry',e); time.sleep(8)
    raise SystemExit('fail')
# klubovi u Hrvatskoj po broju igraca
r=q('''SELECT ?c ?l (COUNT(DISTINCT ?p) AS ?n) WHERE {?c wdt:P31/wdt:P279* wd:Q476028; wdt:P17 wd:Q224. ?p wdt:P54 ?c. ?c rdfs:label ?l FILTER(lang(?l)="en")} GROUP BY ?c ?l ORDER BY DESC(?n) LIMIT 25''')
for x in r: print(x)
r=q('''SELECT ?c ?l (COUNT(DISTINCT ?p) AS ?n) WHERE {?c wdt:P17 wd:Q224; wdt:P31/wdt:P279* wd:Q6979593. ?p wdt:P54 ?c. ?c rdfs:label ?l FILTER(lang(?l)="en")} GROUP BY ?c ?l ORDER BY DESC(?n) LIMIT 10''')
for x in r: print(x)
