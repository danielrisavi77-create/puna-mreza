-- Sezonska serija koju sudi baza i tjedna ljestvica navijača: zbroj najboljih jedanaest serija po klubu.
-- Poziv ide kroz postojeće funkcije (run_lov s kodom 900, run_guess, run_get, utrka), pa API ostaje isti.
create table public.sez_igraci (id text primary key, name text not null, klubovi int[] not null, ozn int[] not null, nes int[] not null default '{}');  -- puni je seed.sql iz alati/sezona.json
create table public.sez_par (r int, c int, kind text not null, n int not null, primary key (r, c));
create table public.sez_runs (id bigint generated always as identity primary key, user_id uuid not null references auth.users on delete cascade, r int[] not null, c int[] not null,
  f text[] not null default array_fill(null::text, array[9]), used text[] not null default '{}', hits int not null default 0, lvl int not null default 1, zivoti int not null default 3, t real not null default 0,
  why text, at timestamptz not null default clock_timestamp(), until timestamptz not null, created_at timestamptz not null default now());
create index sez_runs_user on public.sez_runs (user_id, created_at);
create table public.sez_naj (user_id uuid not null references auth.users on delete cascade, tj date not null, best int not null, at timestamptz not null default now(), sumnja text, primary key (user_id, tj));
create index sez_naj_tj on public.sez_naj (tj);
do $$ declare t text; begin foreach t in array array['sez_igraci', 'sez_par', 'sez_runs', 'sez_naj'] loop
  execute format('alter table public.%I enable row level security', t); execute format('revoke all on public.%I from public, anon, authenticated', t); end loop; end $$;

create function public.sez_grid(l int, out r int[], out c int[]) language plpgsql set search_path = public, pg_temp as $$
declare e int;
begin
  for t in 0..400 loop
    e := greatest(2, (array[5, 4, 3, 2])[least(l, 4)] - t / 80);
    r := array(select x from (select distinct p.r x from public.sez_par p) q order by random() limit 3);
    c := array(select z.c from (select q.c, row_number() over (partition by q.kind order by random()) m, q.kind from (select p.c, p.kind from public.sez_par p
        where p.r = any (sez_grid.r) and p.n >= e and p.c - 240 <> all (sez_grid.r) and (l > 1 or p.kind <> 'b') group by p.c, p.kind having count(*) = 3) q) z
      where z.m <= case z.kind when 'p' then case when l < 3 then 2 else 1 end when 'b' then case when l < 3 then 1 else 2 end else 1 end order by random() limit 3);
    if cardinality(c) = 3 then return; end if;
  end loop;
  raise exception 'greska';
end $$;
create function public.sez_view(x public.sez_runs) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('r', x.r, 'c', x.c, 'f', x.f, 'lvl', x.lvl, 'used', x.used, 'hits', x.hits, 'why', x.why, 'zivoti', x.zivoti, 'van', false, 'lov', 900,
    'left', greatest(0, extract(epoch from x.until - clock_timestamp()))) $$;
create function public.sez_start(u uuid) returns jsonb language plpgsql set search_path = public, pg_temp as $$
declare g record; x public.sez_runs;
begin
  perform pg_advisory_xact_lock(hashtext('sez' || u));
  if (select count(*) from public.sez_runs where user_id = u and created_at > now() - interval '1 day') >= 300 then raise exception 'previse_serija'; end if;
  update public.runs set why = 'prekid' where user_id = u and why is null; update public.sez_runs set why = 'prekid' where user_id = u and why is null;
  delete from public.sez_runs where user_id = u and created_at < now() - interval '30 days';
  select * into g from public.sez_grid(1);
  insert into public.sez_runs (user_id, r, c, until) values (u, g.r, g.c, clock_timestamp() + interval '30 seconds') returning * into x;
  return public.sez_view(x);
end $$;
-- otvorena serija; svaki istek vremena (uz dvije sekunde za sporu mrežu) uzima jedan život
create function public.sez_active(u uuid) returns public.sez_runs language plpgsql set search_path = public, pg_temp as $$
declare x public.sez_runs;
begin
  select * into x from public.sez_runs where user_id = u and why is null for update;
  if x.id is null then return null; end if;
  while x.why is null and clock_timestamp() > x.until + interval '2 seconds' loop
    x.zivoti := x.zivoti - 1; if x.zivoti < 1 then x.why := 'vrijeme'; else x.at := x.until; x.until := x.until + interval '25 seconds'; end if;
    if x.why is null and clock_timestamp() <= x.until + interval '2 seconds' then x.at := clock_timestamp(); x.until := x.at + interval '25 seconds'; exit; end if;
  end loop;
  update public.sez_runs set zivoti = x.zivoti, why = x.why, at = x.at, until = x.until where id = x.id;
  return x;
end $$;
create function public.sez_guess(u uuid, p_cell int, p_player text) returns jsonb language plpgsql set search_path = public, pg_temp as $$
declare x public.sez_runs; z int; pl public.sez_igraci; a int; b int; s real; g record; res text := 'gol';
begin
  perform pg_advisory_xact_lock(hashtext('sez' || u));
  select zivoti into z from public.sez_runs where user_id = u and why is null;
  x := public.sez_active(u);
  if x.id is null then raise exception 'nema_serije'; end if;
  if x.why is not null or x.zivoti < z then return public.sez_view(x) || '{"result":"vrijeme"}'; end if;
  if p_player is null then update public.sez_runs set why = 'kraj' where id = x.id returning * into x; return public.sez_view(x) || '{"result":"kraj"}'; end if;
  if p_cell is null or p_cell not between 0 and 8 then raise exception 'krivo_polje'; end if;
  if x.f[p_cell + 1] is not null then raise exception 'polje_puno'; end if;
  s := extract(epoch from clock_timestamp() - x.at); if s < 1 then raise exception 'prebrzo'; end if;
  select * into pl from public.sez_igraci where id = p_player; if not found then raise exception 'nepoznat_igrac'; end if;
  if p_player = any (array_remove(x.f, null)) then raise exception 'vec_u_seriji'; end if;
  a := x.r[p_cell / 3 + 1]; b := x.c[p_cell % 3 + 1];
  if not (a = any (pl.klubovi) and b = any (pl.ozn)) then
    if a = any (pl.klubovi) and b = any (pl.nes) then raise exception 'nesigurno'; end if;
    x.zivoti := x.zivoti - 1; if x.zivoti < 1 then x.why := 'promasaj'; end if; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
    update public.sez_runs set zivoti = x.zivoti, why = x.why, at = x.at, until = x.until where id = x.id;
    return public.sez_view(x) || jsonb_build_object('result', 'promasaj', 'cell', p_cell, 'lack', to_jsonb(array_remove(array[case when a <> all (pl.klubovi) then a end, case when b <> all (pl.ozn) then b end], null)),
      'sol', case when x.why is not null then (select jsonb_build_object('n', count(*), 'names', coalesce((array_agg(name order by random()))[1:3], '{}')) from public.sez_igraci i where a = any (i.klubovi) and b = any (i.ozn)) end);
  end if;
  x.f[p_cell + 1] := p_player; x.used := x.used || p_player; x.t := x.t + s; x.hits := x.hits + 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
  if array_position(x.f, null) is null then
    x.lvl := x.lvl + 1; select * into g from public.sez_grid(x.lvl); x.r := g.r; x.c := g.c; x.f := array_fill(null::text, array[9]); x.until := x.at + interval '30 seconds'; x.zivoti := least(3, x.zivoti + 1); res := 'puna';
  end if;
  update public.sez_runs set r = x.r, c = x.c, f = x.f, used = x.used, t = x.t, hits = x.hits, lvl = x.lvl, at = x.at, until = x.until, zivoti = x.zivoti where id = x.id;
  insert into public.sez_naj as n (user_id, tj, best) values (u, public.week_start(public.zg_today()), x.hits)
    on conflict (user_id, tj) do update set at = case when excluded.best > n.best then now() else n.at end, best = greatest(n.best, excluded.best);
  -- odgovori sezone javni su na stranici, pa prebrze i predugačke serije čekaju ručnu provjeru
  if (x.hits >= 30 and x.t / x.hits < 3) or x.hits >= 200 then update public.sez_naj set sumnja = coalesce(sumnja, case when x.hits >= 200 then 'preduga serija' else 'prebrzi odgovori' end) where user_id = u and tj = public.week_start(public.zg_today()); end if;
  return public.sez_view(x) || jsonb_build_object('result', res);
end $$;

-- zbroj najboljih jedanaest po klubu i tjednu; kod istog zbroja vodi tko ga je prije skupio
create function public.sez_tablica(p_tj date) returns table (tj date, klub text, zbroj int, n int, m int, prvi text, prvi_b int) language sql stable set search_path = public, pg_temp as $$
  with a as (select s.tj, p.klub, p.nick, s.best, s.at, row_number() over (partition by s.tj, p.klub order by s.best desc, s.at, s.user_id) k from public.sez_naj s join public.profiles p on p.id = s.user_id left join public.race r on r.user_id = s.user_id
      where (p_tj is null or s.tj = p_tj) and s.sumnja is null and p.klub <> 'ostali' and not coalesce(r.hidden, false) and r.sumnja is null),
    b as (select a.tj, a.klub, sum(best) filter (where k <= 11)::int zbroj, count(*)::int n, max(nick) filter (where k = 1) prvi, max(best) prvi_b, max(a.at) filter (where k <= 11) at from a group by a.tj, a.klub)
  select b.tj, b.klub, b.zbroj, b.n, (rank() over (partition by b.tj order by b.zbroj desc, b.at))::int, b.prvi, b.prvi_b from b $$;
create function public.sez_ploca() returns jsonb language sql stable set search_path = public, pg_temp as $$
  with w as (select public.week_start(public.zg_today()) d), t as materialized (select x.* from w, public.sez_tablica(w.d) x), s as materialized (select x.* from w, public.sez_tablica(null) x where x.tj < w.d and x.m = 1)
  select jsonb_build_object('do', (select 7 - (public.zg_today() - d) from w),
    'klubovi', coalesce((select jsonb_agg(jsonb_build_object('m', m, 'klub', klub, 'z', zbroj, 'n', n, 'prvi', prvi, 'b', prvi_b) order by m, klub) from t), '[]'),
    'naslovi', coalesce((select jsonb_object_agg(klub, n) from (select klub, count(*) n from s group by klub) q), '{}'),
    'prosli', (select jsonb_build_object('klub', klub, 'z', zbroj) from s, w where s.tj = w.d - 7 limit 1),
    'ja', (select jsonb_build_object('best', n.best, 'provjera', n.sumnja is not null) from public.sez_naj n, w where n.user_id = auth.uid() and n.tj = w.d)) $$;

-- postojeći pozivi prvo pitaju je li otvorena sezonska serija
alter function public.run_guess(int, text) rename to run_guess_album;
create function public.run_guess(p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if exists (select 1 from public.sez_runs where user_id = public.uid() and why is null) then return public.sez_guess(public.uid(), p_cell, p_player); end if;
  return public.run_guess_album(p_cell, p_player);
end $$;
alter function public.run_get() rename to run_get_album;
create function public.run_get() returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare x public.sez_runs;
begin
  if exists (select 1 from public.sez_runs where user_id = auth.uid() and why is null) then
    perform pg_advisory_xact_lock(hashtext('sez' || auth.uid())); x := public.sez_active(auth.uid()); return case when x.id is not null then public.sez_view(x) end; end if;
  return public.run_get_album();
end $$;
alter function public.utrka() rename to utrka_album;
create function public.utrka() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$ select public.utrka_album() || jsonb_build_object('sez', public.sez_ploca()) $$;
create function public.sez_prekid(u uuid) returns void language sql set search_path = public, pg_temp as $$ update public.sez_runs set why = 'prekid' where user_id = u and why is null $$;
create or replace function public.run_start() returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$ begin perform public.sez_prekid(public.uid()); return public.run_novi(public.uid(), null); end $$;
create or replace function public.run_lov(p_kod int) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if p_kod = 900 then return public.sez_start(public.uid()); end if;
  if not exists (select 1 from public.klubovi where c = p_kod) then raise exception 'los_zahtjev'; end if;
  perform public.sez_prekid(public.uid()); return public.run_novi(public.uid(), p_kod);
end $$;
revoke execute on all functions in schema public from public, anon;
revoke execute on function public.sez_grid(int), public.sez_view(public.sez_runs), public.sez_start(uuid), public.sez_active(uuid), public.sez_guess(uuid, int, text), public.sez_tablica(date), public.sez_ploca(), public.sez_prekid(uuid),
  public.run_guess_album(int, text), public.run_get_album(), public.utrka_album() from authenticated;
grant execute on function public.run_guess(int, text), public.run_get(), public.utrka(), public.run_start(), public.run_lov(int) to authenticated;
