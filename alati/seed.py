# Iz players.json i grids.json radi ../db/seed.sql. Smije se pokretati više puta.
import json
q=lambda s:"'"+s.replace("'","''")+"'"
P={}
for n,_,y,_,m in json.load(open('players.json')): P[f'{n}|{y}']=(n,P.get(f'{n}|{y}',(n,0))[1]|m)
G=json.load(open('grids.json'))['d']
o=['-- Generirano: alati/seed.py','insert into public.players (id, name, mask) values',',\n'.join(f'({q(k)},{q(n)},{m})' for k,(n,m) in P.items()),
 'on conflict (id) do update set name = excluded.name, mask = excluded.mask;',
 'insert into public.grids (no, r, c) values',
 ',\n'.join(f"({i},'{{{','.join(map(str,r))}}}','{{{','.join(map(str,c))}}}')" for i,(r,c) in enumerate(G)),
 'on conflict (no) do update set r = excluded.r, c = excluded.c;']
open('../db/seed.sql','w').write('\n'.join(o)+'\n');print(len(P),'igrača',len(G),'mreža')
