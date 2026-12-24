import urllib.request,urllib.parse,json
def q(s):
    r=urllib.request.Request('https://dbpedia.org/sparql?'+urllib.parse.urlencode({'query':s,'format':'application/sparql-results+json','timeout':60000}),headers={'User-Agent':'puna-mreza/0.1'})
    return [{k:v['value'] for k,v in b.items()} for b in json.load(urllib.request.urlopen(r,timeout=80))['results']['bindings']]
for c in ['HNK_Hajduk_Split_players','GNK_Dinamo_Zagreb_players','HNK_Rijeka_players','NK_Osijek_players',"Croatia_men's_international_footballers",'Croatia_international_footballers']:
    print(c,q('SELECT (COUNT(DISTINCT ?p) AS ?n) WHERE {?p dct:subject <http://dbpedia.org/resource/Category:%s>}'%c))
print(q('SELECT ?p ?o WHERE {<http://dbpedia.org/resource/Marko_Livaja> ?p ?o FILTER(regex(str(?p),"team|subject"))} LIMIT 60'))
