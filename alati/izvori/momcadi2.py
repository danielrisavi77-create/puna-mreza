"""Popisi momčadi ugrađeni u datoteke druge lige. Provjera: zbroj nastupa / 11 = broj utakmica."""
import re,glob,os,json,collections
import importlib.util,io,contextlib
src=open('momcadi.py').read().split("for f in sorted(glob.glob(D+")[0];G={};exec(src,G);klub=G['klub']
W=r"[A-ZČĆŠĐŽÐ][a-zčćžšđðéöüáőëçí'’]+(?:-[A-ZČĆŠĐŽ][a-zčćžšđ]+)?";NB=re.compile(rf"(?<![\w.])({W}(?: (?:[“\"„][^”\"“]+[”\"“] )?{W}){{1,2}}) *(?:GK )?(?:\((?:C|c|rezervni C)\) *)?(\d{{1,2}})(?:/\d+)?(?: ?\(\d+\))?(?: ?\((?:C|c)\))?(?=[\s,;–—-]|$)")
R=[];V=collections.defaultdict(list)
for f in sorted(glob.glob('/home/claude/hl/pdf/second-division*.txt')+glob.glob('/home/claude/hl/pdf/season-1956-57__kv*.txt')):
    b=os.path.basename(f)[:-4]
    if re.search(r'(?i)qualif|kv-',b): continue
    sez=re.search(r'(19\d\d)[-_]?(\d\d)?',b);sez=sez[1]+('/'+sez[2] if sez[2] and sez[1][2:]!=sez[2] else '')
    L=[l.replace('Ð','Đ').replace('ð','đ') for l in open(f,encoding='utf8').read().replace('\f','\n').split('\n')]
    NN=[l for l in L if l.strip()];i=0
    while i<len(NN):
        if len(NB.findall(re.sub(' +',' ',NN[i])))>=3 and ':' not in NN[i][:25]:
            j=i;blk=[]
            while j<len(NN) and (len(NB.findall(re.sub(' +',' ',NN[j])))>=1 or (j+1<len(NN) and len(NB.findall(re.sub(' +',' ',NN[j+1])))>=3 and ',' in NN[j] and len(NN[j].split())>5)):
                # novi naslov usred bloka
                if blk and len(NN[j].strip())<40 and NN[j].strip().split()[0].isupper() and not NB.search(re.sub(' +',' ',NN[j])): break
                blk.append(NN[j]);j+=1
            k='x';nas=''
            for q in range(i-1,max(-1,i-12),-1):
                s=re.sub(' +',' ',NN[q].strip())
                if len(NB.findall(s))>=1: break
                if len(s)>75 or re.match(r'(?i)(trener|boja|stadion|predsed|adresa|tehn|osnov|from|coach|klub osnov|sekret|dosad|teren)',s): continue
                m=re.match(r'(?:\d+\. ?)?(?:NK |FK |RNK |SD |SK )?[„“"]?([A-ZČĆŠĐŽa-zčćžšđ.() “”"-]+)',s)
                if m and klub(m[1])!='x' and len(m[1])<45: k=klub(m[1]);nas=s;break
                if m and m[1].split() and m[1].split()[0].isupper() and len(m[1].split()[0])>3: nas=s;break
            t=re.sub(r'\s+',' ',' '.join(blk));t=re.split(r'(?i)\b(?:trener|predsednik|coach)\b',t)[0] if re.search(r'(?i)\btrener\b',t) and len(NB.findall(re.split(r'(?i)\btrener\b',t)[0]))>8 else t
            v=[(a.strip(),int(x)) for a,x in NB.findall(t)]
            if k!='x' and len(v)>=10: V[sez,k].append((b,nas,v,sum(x for _,x in v)))
            i=max(j,i+1)
        else: i+=1
# Kvarner 1947/48: naslov je u slici, popis prepoznat po trenerima i igračima
for f in glob.glob('/home/claude/hl/pdf/second-division_1947*.txt'):
    t=open(f,encoding='utf8').read();i=t.index('Mario Raunich GK');t=re.sub(r'\s+',' ',t[i:t.index('Rodolfo Volk 1',i)+15]);v=[(a,int(x)) for a,x in NB.findall(t)];V['1947/48','rijeka'].append(('second-division_1947-48','KVARNER',v,sum(x for _,x in v)))
for (sez,k),z in sorted(V.items()):
    b,nas,v,s=max(z,key=lambda x:x[3])
    for im,x in v: R.append(dict(ime=re.sub(r' [“"„].*?[”"“]','',im),g=0,klub=k,sez=sez,f=b,rod=''))
    if k in('rijeka','osijek','hajduk','dinamo'): print(f'{sez:8}{k:8}{len(v):3} igrača, zbroj {s:4} = {s/11:.1f} utakmica | {nas[:40]}')
print(len(V),'momčadi',len(R),len({(r['ime'],r['klub']) for r in R}),collections.Counter(k for _,k in V))
json.dump(R,open('/home/claude/hl/izlaz/momcadi2.json','w'),ensure_ascii=False)
# --- 1983./84. i 1984./85.: skenirani godišnjak, pročitano sa slika (inicijal i prezime)
SKEN={'1983/84':{'rijeka':'N. Žaveli,N. Marjanović,N. Milenković,V. Kotur,Z. Radin,D. Lukić,N. Gračan,D. Matrljan,M. Krstičević,D. Desnica,D. Radmanović,R. Rubčić,M. Hrstić,D. Stevanović,Z. Škerjanc,B. Tičić,M. Ružić,N. Malbaša,M. Ravnić,A. Fegic,E. Tomić,R. Ljepojević',
'hajduk':'Z. Simović,N. Cukrov,B. Miljuš,D. Čelić,J. Čop,V. Rožić,Z. Vujović,M. Bursać,N. Šalov,Z. Adamović,G. Šušnjara,M. Bogdanović,B. Slišković,Z. Vulić,Z. Iskra,D. Pešić,D. Dražić,I. Jerolimov,I. Gudelj,D. Prekazi,D. Čop,I. Pudar,J. Janković,J. Španjić,S. Andrijašević',
'dinamo':'Z. Marić,B. Bošnjak,Z. Cvetković,I. Hadžić,V. Zajec,S. Bogdan,S. Deverić,B. Cvetković,Z. Kranjčar,M. Mlinarić,V. Ringov,D. Bošnjak,M. Bračun,M. Vlak,E. Krnčević,S. Cerin,A. Rumora,D. Maričić,M. Munjaković,P. Jurić,E. Dragičević,D. Vabec,S. Janjuš,M. Arslanović,I. Cvitkušić,Ž. Cupan,S. Ištvanić',
'osijek':'B. Davidović,J. Džeko,S. Baketa,I. Šmudla,B. Žeravica,I. Kalinić,B. Karačić,N. Lulić,D. Lepinjica,A. Rakela,L. Dilber,J. Iličić,M. Meter,D. Todorović,M. Maričić,D. Kukurić,V. Kasalo,Č. Maras,D. Čalić,J. Piršl,I. Šormaz,T. Rudež,I. Redžepagić,D. Špoljarić,D. Lekšan,G. Popović,A. Lukić',
'cibalia':'I. Budinčević,M. Vitković,S. Mršić,B. Tonković,M. Novoselac,V. Macan,Z. Vujčić,A. Šećer,I. Tunjić,I. Duspara,S. Halilović,M. Rajović,M. Ručević,N. Lušić,S. Lušić,G. Gotal,B. Mlinar,S. Bogdan,Z. Leskovar,K. Piperković,I. Radić,B. Škaro,D. Kesić,D. Alempić,A. Rumora,N. Salopek,A. Blaževac,Z. Lučan,T. Radić'},
'1984/85':{'hajduk':'I. Pudar,B. Miljuš,Z. Vulić,I. Gudelj,M. Bakrač,D. Čelić,Z. Vujović,B. Slišković,S. Andrijašević,A. Asanović,G. Šušnjara,D. Prekazi,J. Španjić,M. Bogdanović,V. Macan,N. Šalov,D. Dražić,S. Deverić,N. Cukrov,M. Petrović,J. Tipurić,Z. Varvodić,Z. Adamović,I. Jerolimov',
'dinamo':'R. Stojić,J. Džeko,Z. Cvetković,M. Munjaković,M. Lulić,S. Bogdan,M. Arslanović,M. Petrović,I. Cvjetković,A. Rumora,B. Cvetković,P. Jurić,M. Spajić,D. Biškup,S. Ištvanić,Ž. Cupan,D. Bošnjak,S. Cerin,Z. Arnautović,M. Mlinarić,D. Braun,N. Jurčević,N. Krišto,M. Bračun',
'rijeka':'M. Ravnić,N. Milenković,M. Hrstić,B. Sredojević,Z. Radin,S. Juričić,M. Kahrović,N. Gračan,A. Fegic,D. Radmanović,D. Desnica,N. Malbaša,D. Matrljan,M. Mladenović,D. Peranić,B. Tičić,D. Stevanović,Z. Šestan,P. Zrilić,R. Ljepojević,J. Savić,V. Kotur,Z. Škerjanc,R. Paliska,P. Valenčić',
'osijek':'B. Davidović,A. Lukić,M. Maričić,V. Kasalo,B. Žeravica,I. Kalinić,J. Piršl,G. Popović,G. Alar,A. Rakela,D. Kukurić,I. Redžepagić,Z. Čakalić,L. Kostić,Z. Manojlović,S. Mičić,D. Lepinjica,I. Šmudla,M. Meter,B. Karačić,D. Šuker,Z. Jurasović,T. Štajnbrikner,D. Špoljarić,S. Marović,M. Penava,D. Božić,D. Pejić,B. Martinčević',
'cibalia':'I. Budinčević,S. Bogdan,N. Zahirović,I. Cvitkušić,I. Radić,B. Mlinar,A. Laketić,D. Mladina,Z. Vujčić,M. Rajović,I. Duspara,N. Salopek,T. Radić,M. Ručević,M. Urošević,A. Grabo,S. Mršić,D. Čop,M. Vitković,N. Lušić,I. Tunjić,M. Tanjga,S. Mašić,Z. Borovnica,M. Bogdanović,D. Bošnjak,S. Lušić,A. Šećer,B. Škaro,Z. Tasevski'}}
json.dump(SKEN,open('/home/claude/hl/izlaz/sken.json','w'),ensure_ascii=False)
