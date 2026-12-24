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
open('../db/seed.sql','w').write('\n'.join(o)+'\n');print(len(P),'igrača',len(G),'mreža')
