"""Strijelci iz RSSSF-ovih sezona hrvatskih liga (slobodno uz navođenje autora: B. Matasović, I. Kramaršić, B. Purić, M. Miladinovich)."""
import re,json,collections,html,unicodedata
ST='http'
def txt(y):
    b=open(f'/home/claude/rs/k{y}.html','rb').read();return html.unescape(re.sub(r'<[^>]*>','',b.decode('cp1250',errors='replace'))).replace('\r','')
M=re.compile(r'^\s*([A-ZŠĐČĆŽ][\w.\'’ ()-]*?[\w)\'’.])\s+(\d{1,2})\s*[-:]\s*(\d{1,2})(?:\s*(?:aet|pen|\(.*?\)|asd))?\s+([A-ZŠĐČĆŽ][\w.\'’ ()-]*?)\s*(?:\([^)]*\)|\[[A-Z][a-z]{2} \d+\]|aet|awd|;.*)?\s*$')
R=[];C=collections.Counter();per=collections.Counter();krat=collections.Counter()
GOL=re.compile(r"(\d{1,2})[:-](\d{1,2})\s+((?:[A-ZŠĐČĆŽÁÉ][\w.’'-]*\s?){1,4}?)\s*(?=\(|\d|,|;|$)")
for y in ['96','97','98','99','00','01','02','03','04','05','06','07','08','09','2011','2012','2013','2014','2015','2016']:
    L=txt(y).split('\n');sez=(int(y) if len(y)==4 else (1900 if int(y)>50 else 2000)+int(y))-1;i=0
    while i<len(L):
        m=M.match(L[i]);i+=1
        if not m: continue
        g=' '.join(x.strip() for x in L[i:i+9])[:900];uk=int(m[2])+int(m[3])
        if uk and re.match(r"\W*(?:Scorers:|Goal ?scorers:)?\W*(?:1[:-]0|0[:-]1)\s+[A-ZŠĐČĆŽ]",g):
            p=(0,0);nn=0
            for z in GOL.finditer(g):
                q=(int(z[1]),int(z[2]))
                if sum(q)!=sum(p)+1: break
                kl=m[1] if q[0]>p[0] else m[4];p=q;nn+=1;n=z[3].strip(' .,');ost=g[z.end():z.end()+40]
                C[kl.strip()]+=1
                if not re.search(r'(?i)own|autog|\bog\b',ost.split(';')[0].split(':')[0]):
                    if ' ' in n and not re.match(r'^[A-ZŠĐČĆŽ][a-z]?\.',n): R.append((n,kl.strip(),sez));per[sez]+=1
                    elif len(n)>2: krat[sez,kl.strip(),n]+=1
                if nn==uk: break
            if nn: continue
        j=i;buf=''
        while j<len(L) and j<i+7:
            s=L[j].strip()
            if not buf and not re.match(r'[\[(]\s*[A-ZŠĐČĆŽ]',s) or re.match(r'\[[A-Z][a-z]{2} \d+\]$',s): break
            buf+=' '+s;j+=1
            if s.endswith((']',')')) and buf.count('[')<=buf.count(']') and buf.count('(')<=buf.count(')'): break
        if not buf: continue
        i=j;b=buf.strip()[1:].rstrip(' ])');h,a=int(m[2]),int(m[3])
        if re.match(r'[A-Z][a-z]{2} \d+$',b): continue
        d=re.split(r';| / |\s-\s',b)
        if len(d)==1: d=[b,''] if a==0 else ['',b] if h==0 else None
        if not d or len(d)!=2: continue
        for kl,s in((m[1],d[0]),(m[4],d[1])):
            C[kl.strip()]+=1
            for x in re.split(r',(?!\s*\d)',s):
                if re.search(r'(?i)\bog\b|o\.g|own',x): continue
                n=re.sub(r'\s+',' ',re.sub(r'[\d+]+\'?(?:\s*(?:pen|p|\(p\)))?|\bpen\b|,|\(|\)|\'','',x)).strip(' .-:')
                if not n or len(n)<3: continue
                if ' ' in n and not re.match(r'^[A-Z][a-z]?\. ',n) and re.fullmatch(r"[A-ZŠĐČĆŽÁÉÖ][\w’'-]+(?: [\w’'.-]+){1,3}",n): R.append((n,kl.strip(),sez));per[sez]+=1
                else: krat[sez,kl.strip(),n]+=1
print('puna imena po sezonama',sorted(per.items()));print(C.most_common(140));print(len(R),len({(a,b) for a,b,_ in R}));print(list({a for a,_,_ in R})[:60]);print(sum(krat.values()),list(krat)[:10])
json.dump(dict(r=R,k=[[*k,v] for k,v in krat.items()]),open('/home/claude/hl/izlaz/rsssf.json','w'),ensure_ascii=False)
