import subprocess,re,json,collections,html
p=subprocess.Popen('bzip2 -dc hr.xml.bz2',shell=True,stdout=subprocess.PIPE,text=True,encoding='utf8',bufsize=1<<20)
o={};buf=[];on=False
for l in p.stdout:
    if '<page>' in l: buf=[];on=True
    if on: buf.append(l)
    if '</page>' in l:
        t=''.join(buf);on=False
        if '<ns>0</ns>' not in t: continue
        if re.search(r'\[\[\s*Kategorija\s*:[^\]]*nogometaš',t,re.I) and '<redirect' not in t:
            n=html.unescape(re.search('<title>(.*?)</title>',t)[1]);o[re.search('<id>(\d+)</id>',t)[1]]={'t':n,'x':html.unescape(re.search('<text[^>]*>(.*?)</text>',t,re.S)[1])}
json.dump(o,open('hr_raw.json','w'),ensure_ascii=False)
c=collections.Counter(k.strip() for x in o.values() for k in re.findall(r'\[\[\s*Kategorija\s*:\s*([^\]|]+)',x['x']))
print(len(o));print([k for k in c.most_common(70)]);print([(k,n) for k,n in c.items() if re.search('Hajduk|Dinam|Rijek|Osijek|Životopisi, (Split|Zagreb)',k)])
i=next(x for x in o.values() if x['t'].startswith('Marko Livaja'));print(i['x'][:2600])
