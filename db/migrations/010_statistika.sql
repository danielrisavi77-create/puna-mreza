-- Statistika: zbrojevi po danu i po uvjetu ostaju zauvijek (serije se brišu nakon 30 dana, dvoboji nakon 3).
create table public.dnevno (user_id uuid not null references auth.users(id) on delete cascade, day date not null,
  ok int not null default 0, ne int not null default 0, ist int not null default 0,          -- pogodci, promašaji, isteklo vrijeme
  serije int not null default 0, novih int not null default 0, sek real not null default 0, sn int not null default 0, brzi real, primary key (user_id, day));
create table public.znanje (user_id uuid not null references auth.users(id) on delete cascade, kod int not null,
  ok int not null default 0, ne int not null default 0, primary key (user_id, kod));
create table public.dvoboji (user_id uuid primary key references auth.users(id) on delete cascade, w int not null default 0, d int not null default 0, l int not null default 0);
alter table public.dnevno enable row level security; alter table public.znanje enable row level security; alter table public.dvoboji enable row level security;
revoke all on public.dnevno, public.znanje, public.dvoboji from public, anon, authenticated;

create function public.zabiljezi(u uuid, p_ok int, p_ne int, p_ist int, p_s real) returns void language sql set search_path = public, pg_temp as $$
  insert into public.dnevno as t (user_id, day, ok, ne, ist, sek, sn, brzi) values (u, public.zg_today(), p_ok, p_ne, p_ist, p_s, (p_s > 0)::int, nullif(p_s, 0))
  on conflict (user_id, day) do update set ok = t.ok + p_ok, ne = t.ne + p_ne, ist = t.ist + p_ist, sek = t.sek + p_s, sn = t.sn + (p_s > 0)::int, brzi = least(t.brzi, nullif(p_s, 0)) $$;
create function public.znam(u uuid, a int, b int, hit boolean) returns void language sql set search_path = public, pg_temp as $$
  insert into public.znanje as t (user_id, kod, ok, ne) select u, k, hit::int, (not hit)::int from unnest(array[a, b]) k
  on conflict (user_id, kod) do update set ok = t.ok + excluded.ok, ne = t.ne + excluded.ne $$;
create function public.stat_novo() returns trigger language plpgsql set search_path = public, pg_temp as $$
begin
  if tg_table_name = 'runs' then insert into public.dnevno as t (user_id, day, serije) values (new.user_id, public.zg_today(), 1) on conflict (user_id, day) do update set serije = t.serije + 1;
  else insert into public.dnevno as t (user_id, day, novih) values (new.user_id, public.zg_today(), 1) on conflict (user_id, day) do update set novih = t.novih + 1; end if;
  return null;
end $$;
create trigger stat_novo after insert on public.runs for each row execute function public.stat_novo();
create trigger stat_novo after insert on public.album for each row execute function public.stat_novo();
create function public.stat_dan() returns trigger language plpgsql set search_path = public, pg_temp as $$
begin
  if new.n > old.n then perform public.zabiljezi(new.user_id, new.fields - old.fields, new.n - old.n - (new.fields - old.fields), 0, 0); end if;
  return null;
end $$;
create trigger stat_dan after update on public.games for each row execute function public.stat_dan();
create function public.stat_dvoboj() returns trigger language plpgsql set search_path = public, pg_temp as $$
begin
  if new.state = 'gotovo' and old.state <> 'gotovo' and new.kind <> 'duo' then
    insert into public.dvoboji as t (user_id, w, d, l) select x.id, (new.win = x.k)::int, (new.win = 0)::int, (new.win = 3 - x.k)::int from (values (new.a, 1), (new.b, 2)) x(id, k) where x.id is not null
    on conflict (user_id) do update set w = t.w + excluded.w, d = t.d + excluded.d, l = t.l + excluded.l;
  end if;
  return null;
end $$;
create trigger stat_dvoboj after update on public.duels for each row execute function public.stat_dvoboj();
-- što se već odigralo
insert into public.dnevno (user_id, day, ok, serije, sek, sn, brzi)
  select user_id, (created_at at time zone 'Europe/Zagreb')::date, sum(hits), count(*), coalesce(sum((select sum(x) from unnest(t) x)), 0), sum(cardinality(t)), min((select min(x) from unnest(t) x)) from public.runs group by 1, 2;
insert into public.dnevno as t (user_id, day, novih) select user_id, (at at time zone 'Europe/Zagreb')::date, count(*) from public.album group by 1, 2
  on conflict (user_id, day) do update set novih = excluded.novih;

create or replace function public.run_active(u uuid) returns public.runs language plpgsql set search_path = public, pg_temp as $$
declare x public.runs; k real; z int;
begin
  select * into x from public.runs where user_id = u and why is null for update;
  k := extract(epoch from clock_timestamp() - x.until) - 2;               -- dvije sekunde za sporu mrežu
  if found and k > 0 then                                                 -- svakih idućih 25 sekundi bez odgovora je još jedan život
    z := x.zivoti; x.zivoti := greatest(0, x.zivoti - 1 - floor(least(k, 1000) / 25)::int); x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
    update public.runs set zivoti = x.zivoti, at = x.at, until = x.until where id = x.id;
    perform public.zabiljezi(u, 0, 0, z - x.zivoti, 0);
    if x.zivoti < 1 then x := public.run_over(x, 'vrijeme'); end if;
  end if;
  return x;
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
  if p_player = any (x.used) then raise exception 'vec_u_seriji'; end if;
  a := x.r[p_cell / 3 + 1]; b := x.c[p_cell % 3 + 1];
  if not (public.meets(pl.mask, pl.born, a) and public.meets(pl.mask, pl.born, b)) then
    if public.unsure(pl.mask, pl.born, a, b) then raise exception 'nesigurno'; end if;
    perform public.tried(u, 1); perform public.zabiljezi(u, 0, 1, 0, 0); perform public.znam(u, a, b, false); x.zivoti := x.zivoti - 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
    update public.runs set zivoti = x.zivoti, at = x.at, until = x.until where id = x.id;
    if x.zivoti < 1 then x := public.run_over(x, 'promasaj'); end if;
    -- rješenje polja tek na kraju, jer polje do tada ostaje otvoreno
    return public.run_view(x) || jsonb_build_object('result', 'promasaj', 'lack', public.lack(pl.mask, pl.born, a, b), 'cell', p_cell, 'sol', case when x.why is not null then public.sol(a, b) end);
  end if;
  perform public.zabiljezi(u, 1, 0, 0, s); perform public.znam(u, a, b, true);
  perform public.tried(u, 1); perform public.stick(u, p_player, 'serija');
  x.f[p_cell + 1] := p_player; x.used := x.used || p_player; x.t := x.t || s; x.hits := x.hits + 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
  if array_position(x.f, null) is null then
    x.lvl := x.lvl + 1; g := public.run_grid(x.lvl); x.r := g.r; x.c := g.c; x.f := array_fill(null::text, array[9]); x.until := x.at + interval '30 seconds'; res := 'puna';
    x.zivoti := least(3, x.zivoti + 1);
  end if;
  update public.runs set r = x.r, c = x.c, f = x.f, used = x.used, t = x.t, hits = x.hits, lvl = x.lvl, at = x.at, until = x.until, zivoti = x.zivoti where id = x.id;
  update public.race set best = greatest(best, x.hits), t_sum = t_sum + s, t_n = t_n + 1,
    sumnja = coalesce(sumnja, case when t_n >= 60 and (t_sum + s) / (t_n + 1) < 3 then 'prebrzi odgovori' when x.hits >= 300 then 'preduga serija' end) where user_id = u;
  return public.run_view(x) || jsonb_build_object('result', res);
end $$;

create function public.statistika() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  with d as (select * from public.dnevno where user_id = public.uid()),
    s as (select id, hits from public.runs where user_id = public.uid() and why is not null and why <> 'prekid' order by id desc limit 20),
    a as (select day, day - (row_number() over (order by day))::int g from d where ok + ne + ist > 0)
  select jsonb_build_object(
    'uk', (select jsonb_build_object('ok', coalesce(sum(ok), 0), 'ne', coalesce(sum(ne), 0), 'ist', coalesce(sum(ist), 0), 'serije', coalesce(sum(serije), 0),
      'sek', round((sum(sek) / nullif(sum(sn), 0))::numeric, 1), 'brzi', round(min(brzi)::numeric, 1), 'dana', count(*) filter (where ok + ne + ist > 0)) from d),
    'best', coalesce((select best from public.race where user_id = public.uid()), 0),
    'niz', coalesce((select count(*) from a where g = (select g from a where day >= public.zg_today() - 1 order by day desc limit 1)), 0),
    'dani', coalesce((select jsonb_agg(jsonb_build_array(public.zg_today() - day, ok, ne + ist, novih) order by day) from d where day > public.zg_today() - 84), '[]'),
    'serije', coalesce((select jsonb_agg(hits order by id) from s), '[]'),
    'svi', (select round(avg(hits), 1) from public.runs where why is not null and why <> 'prekid' and user_id <> public.uid()),
    'mreze', (select jsonb_agg((select count(*) from public.games where user_id = public.uid() and done and fields = k) order by k) from generate_series(0, 9) k),
    'dv', coalesce((select jsonb_build_array(w, x.d, l) from public.dvoboji x where user_id = public.uid()), '[0,0,0]'),
    'znanje', coalesce((select jsonb_agg(jsonb_build_array(kod, ok, ne)) from public.znanje where user_id = public.uid()), '[]')) $$;

-- usporedba zadnje završene serije sa serijama svih drugih u 30 dana
create function public.serija_stat() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  with m as (select * from public.runs where user_id = public.uid() and why is not null and why <> 'prekid' order by id desc limit 1),
    o as (select x.hits from public.runs x join m on x.user_id <> m.user_id where x.why is not null and x.why <> 'prekid')
  select jsonb_build_object('hits', m.hits, 't', m.t, 'n', (select count(*) from o), 'manje', (select count(*) from o where o.hits < m.hits), 'isto', (select count(*) from o where o.hits = m.hits),
    'hist', (select jsonb_agg((select count(*) from o where width_bucket(o.hits, array[1, 3, 6, 10, 15, 25]) = k) order by k) from generate_series(0, 6) k),
    'moj', width_bucket(m.hits, array[1, 3, 6, 10, 15, 25])) from m $$;

-- današnja mreža nakon kraja: gdje si među svima, što su drugi upisali
create function public.dan_stat(p_day int) returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := date '2026-12-24' + p_day; me public.games; n int;
begin
  select * into me from public.games where user_id = u and day = d and done; if not found then raise exception 'igra_traje'; end if;
  select count(*) into n from public.games where day = d and done and user_id <> u;
  return jsonb_build_object('n', n, 'moj', me.fields, 'prosjek', (select round(avg(fields), 1) from public.games where day = d and done), 'pune', (select count(*) from public.games where day = d and fields = 9),
    'manje', (select count(*) from public.games where day = d and done and user_id <> u and score < me.score),
    'isto', (select count(*) from public.games where day = d and done and user_id <> u and score = me.score),
    'hist', (select jsonb_agg((select count(*) from public.games where day = d and done and user_id <> u and fields = k) order by k) from generate_series(0, 9) k),
    'polja', (select jsonb_agg((select jsonb_build_object('n', count(*), 'top', coalesce((select jsonb_agg(jsonb_build_array(player, c) order by c desc, player) from
          (select player, count(*) c from public.picks where day = d and cell = i group by player order by c desc, player limit 3) q), '[]')) from public.picks where day = d and cell = i) order by i) from generate_series(0, 8) i));
end $$;
revoke execute on all functions in schema public from public, anon;
revoke execute on function public.zabiljezi(uuid, int, int, int, real), public.znam(uuid, int, int, boolean), public.stat_novo(), public.stat_dan(), public.stat_dvoboj() from authenticated;
grant execute on function public.statistika(), public.serija_stat(), public.dan_stat(int) to authenticated;
