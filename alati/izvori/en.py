import json,re,time
exec(open('dbp.py').read().split("for c in")[0])
CL={0:'HNK_Hajduk_Split',1:'GNK_Dinamo_Zagreb',2:'HNK_Rijeka',3:'NK_Osijek'}
SUB={};
def cat(c):
    o=[];k=0
    while 1:
        r=q('SELECT DISTINCT ?p WHERE {?p dct:subject <http://dbpedia.org/resource/Category:%s>} ORDER BY ?p LIMIT 5000 OFFSET %d'%(c,k));o+=[x['p'].split('/resource/')[1] for x in r]
        if len(r)<5000: return set(o)
        k+=5000
ids=set()
for i,c in CL.items(): ids|=cat(c+'_players')
nat=cat("Croatia_men's_international_footballers");ids|=nat;ids=sorted(ids);print(len(ids))
P={i:{'cat':[],'wd':None,'n':None,'b':None,'team':[]} for i in ids}
for i in range(0,len(ids),60):
    v='VALUES ?p {'+' '.join('<http://dbpedia.org/resource/%s>'%x for x in ids[i:i+60])+'}'
    for x in q('SELECT ?p ?c WHERE {'+v+' ?p dct:subject ?c}'): P[x['p'].split('/resource/')[1]]['cat'].append(x['c'].split('Category:')[1])
    for x in q('SELECT ?p ?w WHERE {'+v+' ?p owl:sameAs ?w FILTER(strstarts(str(?w),"http://www.wikidata.org/entity/"))}'): P[x['p'].split('/resource/')[1]]['wd']=x['w'].split('/')[-1]
    for x in q('SELECT ?p ?l WHERE {'+v+' ?p rdfs:label ?l FILTER(lang(?l)="en")}'): P[x['p'].split('/resource/')[1]]['n']=x['l']
    for x in q('SELECT ?p (MIN(?d) AS ?b) WHERE {'+v+' ?p dbo:birthDate ?d} GROUP BY ?p'): P[x['p'].split('/resource/')[1]]['b']=x.get('b')
    time.sleep(.3)
json.dump(P,open('en.json','w'),ensure_ascii=False)
import collections
c=collections.Counter(k for x in P.values() for k in x['cat']);print(sum(x['wd'] is None for x in P.values()),'bez wd')
for w in ('Serie','Bundesliga','La_Liga','Segunda','Ligue','Süper','xpatriate_men','Footballers_from','Belgian_Pro','Bosnia','Austria'): print(w,[(k,n) for k,n in c.most_common() if w in k][:14])
