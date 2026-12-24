import subprocess,json,re,urllib.request,urllib.parse,bz2,concurrent.futures as cf,time,html
E=json.load(open('en.json'));want={urllib.parse.unquote(k).replace('_',' ') for k in E}
p=subprocess.Popen('bzip2 -dc en_idx.bz2',shell=True,stdout=subprocess.PIPE,text=True,encoding='utf8')
off=[];H=[];last=None
for l in p.stdout:
    a,b,t=l.rstrip('\n').split(':',2);a=int(a)
    if a!=last: off.append(a);last=a
    if html.unescape(t) in want: H.append((len(off)-1,html.unescape(t)))
S=json.load(open('sez.json'))
job={}
for i,t in H: job.setdefault((off[i],off[i+1]),set()).add(t)
for a,b,_,t in S: job.setdefault((a,b),set()).add(html.unescape(t))
print('clanaka igraca',len(H),'od',len(want),'dijelova',len(job),round(sum(b-a for a,b in job)/1e6),'MB',flush=True)
U='https://dumps.wikimedia.org/enwiki/latest/enwiki-latest-pages-articles-multistream.xml.bz2'
def get(j):
    (a,b),ts=j
    for k in range(5):
        try:
            r=urllib.request.urlopen(urllib.request.Request(U,headers={'Range':f'bytes={a}-{b-1}','User-Agent':'puna-mreza/0.1 (github.com/danielrisavi77-create/puna-mreza)'}),timeout=60)
            assert r.status==206;x=bz2.decompress(r.read()).decode('utf8');break
        except Exception as e: err=e;time.sleep(3*(k+1))
    else: return {'!':str(err)}
    o={}
    for pg in x.split('<page>')[1:]:
        t=html.unescape(re.search('<title>(.*?)</title>',pg)[1])
        if t in ts: m=re.search('<text[^>]*>(.*?)</text>',pg,re.S);o[t]=html.unescape(m[1]) if m else ''
    return o
A={};bad=0
with cf.ThreadPoolExecutor(2) as ex:
    for i,o in enumerate(ex.map(get,sorted(job.items(),key=lambda z:z[0]))):
        if '!' in o: bad+=1;print(o,flush=True)
        else: A.update(o)
        if i%300==0: json.dump(A,open('en_txt.json','w'),ensure_ascii=False);print(i,len(A),flush=True)
json.dump(A,open('en_txt.json','w'),ensure_ascii=False);print('gotovo',len(A),'neuspjelo',bad)
