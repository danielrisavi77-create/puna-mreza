-- Nagrade s paketićima, lov na sličice jednog kluba i isti igrač ponovno u novoj mreži.
alter table public.players add column alb boolean not null default true;                             -- može li se sličica uopće pogoditi; puni seed.sql
create table public.lov (r int not null, c int not null, kind text not null, n int not null, primary key (r, c));  -- puni seed.sql
alter table public.runs add column lov int;
create table public.nagrada (kod text primary key, vrsta text not null, cilj int not null, paket int not null);
create table public.nagrade_igraca (user_id uuid not null references auth.users(id) on delete cascade, kod text not null references public.nagrada(kod), paket text[] not null, at timestamptz not null default now(), primary key (user_id, kod));
insert into public.nagrada values
  ('a10','album',10,3),('a50','album',50,5),('a100','album',100,5),('a200','album',200,5),('a500','album',500,8),('a1000','album',1000,8),('a2000','album',2000,10),('a3000','album',3000,10),('a4000','album',4000,10),
  ('s10','serija',10,3),('s25','serija',25,5),('s50','serija',50,8),('s100','serija',100,10),
  ('n3','niz',3,3),('n7','niz',7,5),('n30','niz',30,10),('n100','niz',100,10),
  ('m1','mreza',1,3),('m10','mreza',10,5),('m50','mreza',50,8),
  ('d1','dvoboj',1,3),('d10','dvoboj',10,5),('d50','dvoboj',50,8),
  ('z10','zlato',10,5),('z100','zlato',100,8),('z500','zlato',500,10),
  ('k10','klubovi',10,3),('k25','klubovi',25,5),('k41','klubovi',41,10),('c1','cijeli',1,10);
alter table public.lov enable row level security; alter table public.nagrada enable row level security; alter table public.nagrade_igraca enable row level security;
revoke all on public.lov, public.nagrada, public.nagrade_igraca from public, anon, authenticated;

create or replace function public.stick(u uuid, p text, s text) returns void language plpgsql set search_path = public, pg_temp as $$
begin
  if (select cardinality(public.clubs(mask)) from public.players where id = p) = 0 then return; end if;
  if s in ('plus', 'paket') then insert into public.album (user_id, player, src) values (u, p, s) on conflict do nothing; return; end if;
  insert into public.album as a (user_id, player, src) values (u, p, s) on conflict (user_id, player) do update set src = excluded.src where a.src in ('plus', 'paket');  -- sličica izvan utrke uđe kad je pogodiš u utrci
  if found then update public.race set stickers = stickers + 1, last_at = now(),
    done_at = case when stickers + 1 >= (select total from public.album_info) then coalesce(done_at, now()) end where user_id = u; end if;
end $$;
-- rješenje uči: najpoznatiji igrač i dvojica koji ti fale u albumu
create function public.sol_za(u uuid, p_r int, p_c int) returns jsonb language sql volatile set search_path = public, pg_temp as $$
  with o as materialized (select id, name, fame, not exists (select 1 from public.album a where a.user_id = u and a.player = p.id) fali from public.players p where public.meets(mask, born, p_r) and public.meets(mask, born, p_c)),
    v as (select id, name from o order by fame desc, id limit 1), d as (select name from o where id <> (select id from v) order by fali desc, random() limit 2)
  select jsonb_build_object('n', (select count(*) from o), 'names', (select jsonb_agg(name) from (select name from v union all select name from d) x)) $$;
-- mreža za lov: prvi redak je odabrani klub, a bar jedan stupac traži sličicu koja igraču fali
create function public.lov_grid(u uuid, k int, out r int[], out c int[]) language plpgsql set search_path = public, pg_temp as $$
declare nf int[]; o int[];
begin
  nf := array(select l.c from public.lov l where l.r = k and exists (select 1 from public.players p where p.alb and public.meets(p.mask, p.born, k) and public.meets(p.mask, p.born, l.c)
    and not exists (select 1 from public.album a where a.user_id = u and a.player = p.id)));
  for t in 1..250 loop
    c := array(select q.c from (select l.c, row_number() over (partition by l.kind order by l.c = any (nf) and random() < .7 desc, random()) z from public.lov l where l.r = k) q
      where q.z <= 2 order by q.c = any (nf) and random() < .7 desc, random() limit 3);
    continue when cardinality(c) < 3 or (cardinality(nf) > 0 and not c && nf);
    o := array(select l.r from public.lov l where l.r <> k and l.r <> all (lov_grid.c) and l.c = any (lov_grid.c) and l.n >= case when t <= 150 then 3 else 1 end group by l.r having count(*) = 3 order by random() limit 2);
    if cardinality(o) = 2 then r := k || o; return; end if;
  end loop;
  select g.r, g.c into r, c from public.run_grid(1) g;
end $$;
create or replace function public.run_view(x public.runs) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('r', x.r, 'c', x.c, 'f', x.f, 'lvl', x.lvl, 'used', x.used, 'hits', x.hits, 'why', x.why, 'zivoti', x.zivoti, 'van', x.van, 'lov', x.lov, 'info', public.info(x.used),
    'best', (select best from public.race where user_id = x.user_id), 'left', greatest(0, extract(epoch from x.until - clock_timestamp()))) $$;
create or replace function public.run_novi(u uuid, p_lov int) returns jsonb language plpgsql set search_path = public, pg_temp as $$
declare x public.runs; g record; p public.postavke; v boolean := false;
begin
  perform public.tried(u, 0); perform 1 from public.race where user_id = u for update;
  if (select count(*) from public.runs where user_id = u and created_at > now() - interval '1 day') >= 300 then raise exception 'previse_serija'; end if;
  select * into p from public.postavke;
  if p.plus and public.danas_serija(u) >= p.besplatno then
    if not public.ima_plus(u) then raise exception 'treba_plus'; end if;
    v := true;                                                         -- iznad besplatnog broja serija ne ulazi u utrku
  end if;
  update public.runs set why = 'prekid' where user_id = u and why is null;
  delete from public.runs where user_id = u and created_at < now() - interval '30 days';
  if p_lov is null then select * into g from public.run_grid(1); else select * into g from public.lov_grid(u, p_lov); end if;
  insert into public.runs (user_id, r, c, until, van, lov) values (u, g.r, g.c, clock_timestamp() + interval '30 seconds', v, p_lov) returning * into x;
  return public.run_view(x);
end $$;
create or replace function public.run_start() returns jsonb language sql security definer set search_path = public, pg_temp as $$ select public.run_novi(public.uid(), null) $$;
create function public.run_lov(p_kod int) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if not exists (select 1 from public.klubovi where c = p_kod) then raise exception 'los_zahtjev'; end if;
  return public.run_novi(public.uid(), p_kod);
end $$;
create or replace function public.run_guess(p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); x public.runs; pl public.players; a int; b int; s real; g record; res text := 'gol'; z int;
begin
  perform 1 from public.race where user_id = u for update;
  select zivoti into z from public.runs where user_id = u and why is null;
  x := public.run_active(u);
  if x.id is null then raise exception 'nema_serije'; end if;
  if x.why is not null or x.zivoti < z then return public.run_view(x) || '{"result":"vrijeme"}'; end if;
  if p_player is null then return public.run_view(public.run_over(x, 'kraj')) || '{"result":"kraj"}'; end if;
  if p_cell is null or p_cell not between 0 and 8 then raise exception 'krivo_polje'; end if;
  if x.f[p_cell + 1] is not null then raise exception 'polje_puno'; end if;
  s := extract(epoch from clock_timestamp() - x.at);
  if s < 1 then raise exception 'prebrzo'; end if;                    -- nijedan čovjek ne stigne otvoriti polje i upisati ime
  select * into pl from public.players where id = p_player; if not found then raise exception 'nepoznat_igrac'; end if;
  if p_player = any (array_remove(x.f, null)) then raise exception 'vec_u_seriji'; end if;
  a := x.r[p_cell / 3 + 1]; b := x.c[p_cell % 3 + 1];
  if not (public.meets(pl.mask, pl.born, a) and public.meets(pl.mask, pl.born, b)) then
    if public.unsure(pl.mask, pl.born, a, b) then raise exception 'nesigurno'; end if;
    if not x.van then perform public.tried(u, 1); end if; perform public.zabiljezi(u, 0, 1, 0, 0); perform public.znam(u, a, b, false); x.zivoti := x.zivoti - 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
    update public.runs set zivoti = x.zivoti, at = x.at, until = x.until where id = x.id;
    if x.zivoti < 1 then x := public.run_over(x, 'promasaj'); end if;
    -- rješenje polja tek na kraju, jer polje do tada ostaje otvoreno
    return public.run_view(x) || jsonb_build_object('result', 'promasaj', 'lack', public.lack(pl.mask, pl.born, a, b), 'cell', p_cell, 'sol', case when x.why is not null then public.sol_za(u, a, b) end);
  end if;
  perform public.zabiljezi(u, 1, 0, 0, s); perform public.znam(u, a, b, true);
  if not x.van then perform public.tried(u, 1); end if;
  perform public.stick(u, p_player, case when x.van then 'plus' else 'serija' end);
  x.f[p_cell + 1] := p_player; x.used := x.used || p_player; x.t := x.t || s; x.hits := x.hits + 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
  if array_position(x.f, null) is null then
    x.lvl := x.lvl + 1; if x.lov is null then select * into g from public.run_grid(x.lvl); else select * into g from public.lov_grid(u, x.lov); end if; x.r := g.r; x.c := g.c; x.f := array_fill(null::text, array[9]); x.until := x.at + interval '30 seconds'; res := 'puna';
    x.zivoti := least(3, x.zivoti + 1);
  end if;
  update public.runs set r = x.r, c = x.c, f = x.f, used = x.used, t = x.t, hits = x.hits, lvl = x.lvl, at = x.at, until = x.until, zivoti = x.zivoti where id = x.id;
  update public.race set best = greatest(best, x.hits), t_sum = t_sum + s, t_n = t_n + 1,
    sumnja = coalesce(sumnja, case when t_n >= 60 and (t_sum + s) / (t_n + 1) < 3 then 'prebrzi odgovori' when x.hits >= 300 then 'preduga serija' end) where user_id = u;
  return public.run_view(x) || jsonb_build_object('result', res);
end $$;
create or replace function public.solutions(p_day int) returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := date '2026-12-24' + p_day; g public.grids;
begin
  if not exists (select 1 from public.games where user_id = u and day = d and done) then raise exception 'igra_traje'; end if;
  g := public.grid_for(d);
  return (select jsonb_agg(public.sol_za(u, g.r[i / 3 + 1], g.c[i % 3 + 1]) order by i) from generate_series(0, 8) i);
end $$;
create or replace function public.arhiva(p_day int, p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := date '2026-12-24' + p_day; g public.arhiva; gr public.grids; pl public.players; a int; b int; v text;
begin
  if not (select plus from public.postavke) or not public.ima_plus(u) then raise exception 'treba_plus'; end if;
  if p_day is null or p_day < 0 or d >= public.zg_today() then raise exception 'los_zahtjev'; end if;
  gr := public.grid_for(d);
  insert into public.arhiva (user_id, day) values (u, d) on conflict do nothing; select * into g from public.arhiva where user_id = u and day = d for update;
  if p_cell is not null then
    if g.done then raise exception 'igra_gotova'; end if;
    if p_player is null then g.done := true;
    else
      if p_cell not between 0 and 8 then raise exception 'krivo_polje'; end if;
      if g.f[p_cell + 1] is not null then raise exception 'polje_puno'; end if;
      select * into pl from public.players where id = p_player; if not found then raise exception 'nepoznat_igrac'; end if;
      if p_player = any (array_remove(g.f, null)) then raise exception 'vec_u_mrezi'; end if;
      a := gr.r[p_cell / 3 + 1]; b := gr.c[p_cell % 3 + 1];
      if public.meets(pl.mask, pl.born, a) and public.meets(pl.mask, pl.born, b) then g.f[p_cell + 1] := p_player; g.n := g.n + 1; v := 'gol'; perform public.stick(u, p_player, 'plus'); perform public.zabiljezi(u, 1, 0, 0, 0);
      elsif public.unsure(pl.mask, pl.born, a, b) then v := 'nesigurno';
      else g.n := g.n + 1; v := 'promasaj'; perform public.zabiljezi(u, 0, 1, 0, 0); end if;
      g.done := array_position(g.f, null) is null or g.n >= 12;
    end if;
    update public.arhiva set f = g.f, n = g.n, done = g.done where user_id = u and day = d;
  end if;
  return jsonb_build_object('day', p_day, 'f', to_jsonb(g.f), 'n', g.n, 'done', g.done, 'info', public.info(g.f), 'result', v, 'lack', case when v = 'promasaj' then public.lack(pl.mask, pl.born, a, b) end,
    'sol', case when g.done then (select jsonb_agg(public.sol_za(u, gr.r[i / 3 + 1], gr.c[i % 3 + 1]) order by i) from generate_series(0, 8) i) end);
end $$;
create function public.niz_dana(u uuid) returns int language sql stable set search_path = public, pg_temp as $$
  with a as (select day, day - (row_number() over (order by day))::int g from public.dnevno where user_id = u and ok + ne + ist > 0)
  select count(*)::int from a where g = (select g from a where day >= public.zg_today() - 1 order by day desc limit 1) $$;
create or replace function public.statistika() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  with d as (select * from public.dnevno where user_id = public.uid()),
    s as (select id, hits from public.runs where user_id = public.uid() and why is not null and why <> 'prekid' order by id desc limit 20)
  select jsonb_build_object(
    'uk', (select jsonb_build_object('ok', coalesce(sum(ok), 0), 'ne', coalesce(sum(ne), 0), 'ist', coalesce(sum(ist), 0), 'serije', coalesce(sum(serije), 0),
      'sek', round((sum(sek) / nullif(sum(sn), 0))::numeric, 1), 'brzi', round(min(brzi)::numeric, 1), 'dana', count(*) filter (where ok + ne + ist > 0)) from d),
    'best', coalesce((select best from public.race where user_id = public.uid()), 0),
    'niz', public.niz_dana(public.uid()),
    'dani', coalesce((select jsonb_agg(jsonb_build_array(public.zg_today() - day, ok, ne + ist, novih) order by day) from d where day > public.zg_today() - 84), '[]'),
    'serije', coalesce((select jsonb_agg(hits order by id) from s), '[]'),
    'svi', (select round(avg(hits), 1) from public.runs where why is not null and why <> 'prekid' and user_id <> public.uid()),
    'mreze', (select jsonb_agg((select count(*) from public.games where user_id = public.uid() and done and fields = k) order by k) from generate_series(0, 9) k),
    'dv', coalesce((select jsonb_build_array(w, x.d, l) from public.dvoboji x where user_id = public.uid()), '[0,0,0]'),
    'znanje', coalesce((select jsonb_agg(jsonb_build_array(kod, ok, ne)) from public.znanje where user_id = public.uid()), '[]')) $$;
-- paketići se ne broje kao pogođene sličice, pa jedna nagrada ne otključava drugu
create function public.nagrade_stanje(u uuid) returns table (vrsta text, v int) language sql stable set search_path = public, pg_temp as $$
  with a as materialized (select p.fame, p.mask, x.src from public.album x join public.players p on p.id = x.player where x.user_id = u)
  select 'album', (select count(*)::int from a where src <> 'paket')
  union all select 'serija', coalesce((select best from public.race where user_id = u), 0)
  union all select 'niz', public.niz_dana(u)
  union all select 'mreza', (select count(*)::int from public.games where user_id = u and fields = 9)
  union all select 'dvoboj', coalesce((select w from public.dvoboji where user_id = u), 0)
  union all select 'zlato', (select count(*)::int from a where src <> 'paket' and public.tier(fame) = 3)
  union all select 'klubovi', (select count(*)::int from public.klubovi k where exists (select 1 from a where a.src <> 'paket' and public.meets(a.mask, 0, k.c)))
  union all select 'cijeli', (select count(*)::int from public.klubovi k where not exists (select 1 from public.players p where p.alb and public.meets(p.mask, 0, k.c)
    and not exists (select 1 from public.album x where x.user_id = u and x.player = p.id))) $$;
create function public.nagrade() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  select jsonb_agg(jsonb_build_array(n.kod, n.vrsta, n.cilj, n.paket, least(s.v, n.cilj), i.kod is not null) order by n.vrsta, n.cilj)
  from public.nagrada n join public.nagrade_stanje(public.uid()) s using (vrsta) left join public.nagrade_igraca i on i.user_id = public.uid() and i.kod = n.kod $$;
create function public.nagrada_uzmi(p_kod text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); n public.nagrada; p text[]; i text;
begin
  perform 1 from auth.users where id = u for update;
  select * into n from public.nagrada where kod = p_kod; if not found then raise exception 'los_zahtjev'; end if;
  select paket into p from public.nagrade_igraca where user_id = u and kod = p_kod; if found then raise exception 'vec_uzeto'; end if;
  if (select v from public.nagrade_stanje(u) where vrsta = n.vrsta) < n.cilj then raise exception 'nije_osvojeno'; end if;
  -- prva je zlatna, ostale nasumce od onih koje fale
  p := array(select id from public.players q where alb and public.tier(fame) = 3 and not exists (select 1 from public.album a where a.user_id = u and a.player = q.id) order by random() limit 1);
  p := array(select id from public.players q where alb and id <> all (p) and not exists (select 1 from public.album a where a.user_id = u and a.player = q.id) order by random() limit n.paket - cardinality(p)) || p;
  foreach i in array p loop perform public.stick(u, i, 'paket'); end loop;
  insert into public.nagrade_igraca (user_id, kod, paket) values (u, p_kod, p);
  return jsonb_build_object('paket', to_jsonb(p), 'info', public.info(p));
end $$;
revoke execute on all functions in schema public from public, anon;
revoke execute on function public.sol_za(uuid, int, int), public.lov_grid(uuid, int), public.run_novi(uuid, int), public.niz_dana(uuid), public.nagrade_stanje(uuid) from authenticated;
grant execute on function public.run_lov(int), public.nagrade(), public.nagrada_uzmi(text) to authenticated;
