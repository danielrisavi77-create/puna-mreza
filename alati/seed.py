# Iz players.json i grids.json radi ../db/seed.sql. Smije se pokretati više puta.
import json
from parovi import parovi,vrsta,dohvatljivi
q=lambda s:"'"+s.replace("'","''")+"'"
P={}
for n,_,y,s,m in json.load(open('players.json')): z=P.get(f'{n}|{y}',(n,0,0));P[f'{n}|{y}']=(n,z[1]|m,max(z[2],s))
G=json.load(open('grids.json'))['d']
o=['-- Generirano: alati/seed.py','insert into public.players (id, name, mask, fame) values',',\n'.join(f'({q(k)},{q(n)},{m},{s})' for k,(n,m,s) in P.items()),
 'on conflict (id) do update set name = excluded.name, mask = excluded.mask, fame = excluded.fame;',
 
 # tko je ispao iz baze, a nitko ga nije upisao ni prijavio, briše se
 'delete from public.players p where id <> all (array['+','.join(q(k) for k in P)+']) and not exists (select 1 from public.picks where player = p.id) and not exists (select 1 from public.reports where player = p.id);',
 'insert into public.grids (no, r, c) values',
 ',\n'.join(f"({i},'{{{','.join(map(str,r))}}}','{{{','.join(map(str,c))}}}')" for i,(r,c) in enumerate(G)),
 'on conflict (no) do update set r = excluded.r, c = excluded.c;']
o+=['truncate public.pairs, public.album_info;',
 'insert into public.pairs (r, c, kind, n, easy) values',
 ',\n'.join(f"({r},{c},'{vrsta(c)}',{n},{e})" for (r,c),(n,e) in parovi().items())+';',
 f'insert into public.album_info (total) values ({len(dohvatljivi())});']
open('../db/seed.sql','w').write('\n'.join(o)+'\n');print(len(P),'igrača',len(G),'mreža')
