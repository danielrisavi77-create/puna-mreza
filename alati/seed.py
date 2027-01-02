# Iz players.json i grids.json radi ../db/seed.sql. Smije se pokretati više puta.
import json
from parovi import parovi,vrsta,dohvatljivi,KLUBOVI,UVJETI,PL,ima
q=lambda s:"'"+s.replace("'","''")+"'"
P={}
for n,_,y,s,m in json.load(open('players.json')): z=P.get(f'{n}|{y}',(n,0,0));P[f'{n}|{y}']=(n,z[1]|m,max(z[2],s))
G=json.load(open('grids.json'))['d']
D6=json.load(open('dopuna6.json'))
SELI=[(f'{n}|0',f'{n}|{g}') for n,g in D6['godine'].items()]+[(f'{n}|0',f"{m}|{g or D6['godine'].get(m,0)}") for n,(m,g) in D6['spoji'].items()]
dohvatljivi_=set(dohvatljivi())
SELI=[x for x in SELI if x[0] not in P and x[1] in P]
o=['-- Generirano: alati/seed.py','insert into public.players (id, name, mask, fame) values',',\n'.join(f'({q(k)},{q(n)},{m},{s})' for k,(n,m,s) in P.items()),
 'on conflict (id) do update set name = excluded.name, mask = excluded.mask, fame = excluded.fame;',
 
 # igrač je dobio godinu ili je spojen s drugim zapisom: osvojene sličice prelaze na novi zapis
 'insert into public.album (user_id, player, at, src) select a.user_id, m.novi, a.at, a.src from public.album a join (values\n'+',\n'.join(f'({q(a)},{q(b)})' for a,b in SELI)+') m(stari, novi) on m.stari = a.player join public.players p on p.id = m.novi on conflict do nothing;',
 # tko je ispao iz baze, a nitko ga nije upisao ni prijavio, briše se
 'delete from public.players p where id <> all (array['+','.join(q(k) for k in P)+']) and not exists (select 1 from public.picks where player = p.id) and not exists (select 1 from public.reports where player = p.id);',
 'insert into public.grids (no, r, c) values',
 ',\n'.join(f"({i},'{{{','.join(map(str,r))}}}','{{{','.join(map(str,c))}}}')" for i,(r,c) in enumerate(G)),
 'on conflict (no) do update set r = excluded.r, c = excluded.c;']
o+=["update public.race r set stickers = x.n from (select user_id, count(*) n from public.album where src not in ('plus', 'paket') group by user_id) x where x.user_id = r.user_id and x.n <> r.stickers;",
 'truncate public.pairs, public.album_info, public.klubovi, public.lov;',
 'insert into public.klubovi (c, name, razina) values '+', '.join(f'({k},{q(v[0])},{v[1]})' for k,v in KLUBOVI.items())+';',
 'insert into public.pairs (r, c, kind, n, easy) values',
 ',\n'.join(f"({r},{c},'{vrsta(c)}',{n},{e})" for (r,c),(n,e) in parovi().items())+';',
 f'insert into public.album_info (total) values ({len(dohvatljivi())});',
 'insert into public.lov (r, c, kind, n) values',',\n'.join(f"({r},{c},'{vrsta(c)}',{n})" for r in KLUBOVI for a in [[p for p in PL if ima(p,r)]] for c in UVJETI if c!=r for n in [sum(1 for p in a if ima(p,c))] if n)+';',
 'update public.players set alb = id <> all (array['+','.join(q(k) for k in P if k not in dohvatljivi_)+']);']
# ova sezona: uvjeti 200+ moraju biti isti kao popis SU u src.html (provjerava db/tests/test_navijaci.py)
SU=[lambda x:x[4]==0,lambda x:x[4]==1,lambda x:x[4]==2,lambda x:x[4]==3,lambda x:0<x[5]<12,lambda x:x[5]>30,lambda x:x[6]==1,lambda x:x[8]==1,lambda x:x[8]==0,lambda x:x[1]>2004,lambda x:0<x[1]<1997,lambda x:x[7]==1]
SZ=[(f'{x[0]}|{x[1]}|{x[3]}',x[0],[x[3],*x[10]],[200+i for i,g in enumerate(SU) if g(x)]+[240+k for k in x[9]],([204,205] if not x[5] else [])+([206] if x[6]<0 else [])+([211] if x[7]<0 else [])+([209,210] if not x[1] else [])) for x in json.load(open('sezona.json'))['igraci']]
a_=lambda l:"'{"+','.join(map(str,l))+"}'"
kind=lambda c:'b' if c>239 else 'p' if c<204 else 'g' if c<207 else 's' if c<209 else 'd' if c<211 else 'm'
SK=sorted({k for x in SZ for k in x[2]})
o+=['truncate public.sez_igraci, public.sez_par;','insert into public.sez_igraci (id, name, klubovi, ozn, nes) values',',\n'.join(f'({q(i)},{q(n)},{a_(k)},{a_(z)},{a_(w)})' for i,n,k,z,w in SZ)+';',
 'insert into public.sez_par (r, c, kind, n) values '+', '.join(f"({r},{c},'{kind(c)}',{n})" for r in SK for c in [*range(200,212),*(240+k for k in SK if k!=r)] for n in [sum(r in x[2] and c in x[3] for x in SZ)] if n)+';']
# Dopune velikog albuma. Izvršiti nakon upisa novih igrača i prije brisanja starih.
# Sačuvaj raniji datum i izvor koji ulazi u utrku ako postoje obje sličice.
M=json.load(open('godine2026.json'))
assert all(a not in P and b in P for a,b in M.items())
v=','.join(f'({q(a)},{q(b)})' for a,b in M.items())
o[5]=o[5][:-1]+' and id not in ('+','.join(q(a) for a in M)+');'
o[4:4]=[
 "insert into public.album as a (user_id, player, at, src) select s.user_id, m.novi, s.at, s.src from public.album s join (values "+v+") m(stari,novi) on s.player=m.stari join public.players p on p.id=m.novi on conflict (user_id,player) do update set at=least(a.at,excluded.at), src=case when a.src in ('plus','paket') and excluded.src not in ('plus','paket') then excluded.src else a.src end;",
 "delete from public.album a using (values "+v+") m(stari,novi) where a.player=m.stari and exists (select 1 from public.players p where p.id=m.novi);",
 "update public.players p set alb=false where p.id in (select stari from (values "+v+") m(stari,novi));"
]
# Ponovni izračun uključuje i korisnike kojima je nakon spajanja ostalo nula sličica.
o += ["update public.players set alb=false where id in ("+','.join(q(a) for a in M)+");",
      "update public.race r set stickers=0 where stickers<>0 and not exists(select 1 from public.album a where a.user_id=r.user_id and a.src not in ('plus','paket'));"]
open('../db/seed.sql','w').write('\n'.join(o)+'\n');print(len(P),'igrača',len(G),'mreža')
