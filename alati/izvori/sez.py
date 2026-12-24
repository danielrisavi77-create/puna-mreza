import subprocess,re,json
rx=re.compile(r'^(?:\d{4}(?:[–-]\d{2,4})? .*(?:Hajduk Split|Dinamo Zagreb|Croatia Zagreb|Rijeka|NK Osijek|Lokomotiva|Slaven Belupo|Istra 1961|Šibenik|NK Zagreb|Inter Zaprešić) season|List of .*(?:Hajduk Split|Dinamo Zagreb|Rijeka|Osijek|Croatia) (?:players|international footballers.*|foreign players)|List of foreign .*(?:HNL|Croatian Football League).*|.*(?:Prva HNL|Croatian Football League) players)$')
p=subprocess.Popen('bzip2 -dc en_idx.bz2',shell=True,stdout=subprocess.PIPE,text=True,encoding='utf8')
off=[];H=[];last=None
for l in p.stdout:
    a,b,t=l.rstrip('\n').split(':',2);a=int(a)
    if a!=last: off.append(a);last=a
    if rx.match(t): H.append((len(off)-1,b,t))
out=[(off[i],off[i+1] if i+1<len(off) else None,b,t) for i,b,t in H]
json.dump(out,open('sez.json','w'),ensure_ascii=False)
import collections
print(len(out),len({x[0] for x in out}));print(collections.Counter(re.sub(r'^\d{4}\S* ','',x[3]) for x in out).most_common(40));print(sum((b-a) for a,b in {(x[0],x[1]) for x in out})/1e6,'MB')
