import json,collections
d=json.load(open('raw.json'));P={}
for r in d['rows']:
    x=P.setdefault(r['p'],{'n':r.get('hr') or r.get('en') or r.get('mul'),'e':r.get('en') or r.get('mul'),'s':int(r['s']),'y':r.get('b','')[:4],'g':r.get('g'),'c':set(),'cn':set(),'b':set()})
NAT=lambda l:any(w in l.lower() for w in('national','olympic'))
for r in d['clubs']:
    if r['p'] not in P: continue
    x=P[r['p']];x['c'].add(r['c'])
    if not NAT(d['lab'].get(r['c'],'')): x['cn']|=set(d['cn'].get(r['c'],[]))
for r in d['born']:
    if r['p'] in P: P[r['p']]['b'].add(d['pl'].get(r['pl']))
HR='Q134479';A={'Hajduk':'Q181216','Dinamo':'Q172803','Rijeka':'Q318969','Osijek':'Q738876'}
CO=dict(ITA='Q38',GER='Q183',ESP='Q29',TUR='Q43',FRA='Q142',BEL='Q31',AUT='Q40',BIH='Q225')
C={'HRV':lambda x:HR in x['c'],'ENG':lambda x:bool(x['cn']&{'Q145','Q21'}),'Split':lambda x:'Split' in x['b'],'Zagreb':lambda x:'Zagreb' in x['b']}
for k,q in CO.items(): C[k]=lambda x,q=q:q in x['cn']
for k,q in A.items(): C[k]=lambda x,q=q:q in x['c']
if __name__=='__main__':
    for a,q in A.items():
        for c,f in C.items():
            if a==c: continue
            m=sorted([x for x in P.values() if q in x['c'] and f(x)],key=lambda x:-x['s'])
            print(a,c,len(m),[x['n'] for x in m[:6]])
    print(collections.Counter(x['g'] for x in P.values()),sum(x['n'] is None for x in P.values()),len(P))
    for n in ['Marko Livaja','Luka Modrić','Mario Mandžukić','Nikola Kalinić','Ivan Perišić','Ivan Rakitić','Darijo Srna','Robert Prosinečki','Niko Kranjčar']:
        print(n,[(x['y'],sorted(d['lab'].get(c,c) for c in x['c'])) for x in P.values() if x['n']==n])
