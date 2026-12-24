-- Plus: neograničene serije i stare dnevne mreže. Isključeno dok se ne upali: update public.postavke set plus = true;
-- Bez prednosti u utrci: svima se broji samo prvih `besplatno` serija u danu, ostale pune album izvan utrke.
create table public.postavke (one boolean primary key default true check (one), plus boolean not null default false, besplatno int not null default 5 check (besplatno > 0));
insert into public.postavke default values;
create table public.plus (user_id uuid primary key references auth.users(id) on delete cascade, vrijedi timestamptz not null, otkazan boolean not null default false, kupac text, pretplata text);
create table public.arhiva (user_id uuid not null references auth.users(id) on delete cascade, day date not null, f text[] not null default array_fill(null::text, array[9]),
  n int not null default 0 check (n between 0 and 12), done boolean not null default false, primary key (user_id, day));
alter table public.postavke enable row level security; alter table public.plus enable row level security; alter table public.arhiva enable row level security;
revoke all on public.postavke, public.plus, public.arhiva from public, anon, authenticated;
alter table public.runs add column van boolean not null default false;

create function public.ima_plus(u uuid) returns boolean language sql stable security definer set search_path = public, pg_temp as $$ select exists (select 1 from public.plus where user_id = u and vrijedi > now()) $$;
create function public.danas_serija(u uuid) returns int language sql stable set search_path = public, pg_temp as
$$ select count(*)::int from public.runs where user_id = u and (created_at at time zone 'Europe/Zagreb')::date = public.zg_today() $$;
create function public.plus_stanje() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  select jsonb_build_object('on', p.plus, 'besplatno', p.besplatno, 'danas', case when auth.uid() is null then 0 else public.danas_serija(auth.uid()) end,
    'ima', x.vrijedi is not null and x.vrijedi > now(), 'do', x.vrijedi, 'otkazan', coalesce(x.otkazan, false)) from public.postavke p left join public.plus x on x.user_id = auth.uid() $$;
-- zove samo API nakon provjerene poruke od Stripea
create function public.plus_upisi(p_uid uuid, p_vrijedi timestamptz, p_otkazan boolean, p_kupac text, p_pretplata text) returns text language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if not exists (select 1 from auth.users where id = p_uid) then return 'nema'; end if;
  insert into public.plus values (p_uid, p_vrijedi, p_otkazan, p_kupac, p_pretplata) on conflict (user_id) do update set vrijedi = excluded.vrijedi, otkazan = excluded.otkazan, kupac = excluded.kupac, pretplata = excluded.pretplata
    where public.plus.pretplata = excluded.pretplata or excluded.vrijedi > public.plus.vrijedi;                                       -- stara pretplata ne gasi novu
  return 'ok';
end $$;
create function public.plus_kupac(p_uid uuid) returns text language sql stable security definer set search_path = public, pg_temp as $$ select kupac from public.plus where user_id = p_uid $$;

create or replace function public.stick(u uuid, p text, s text) returns void language plpgsql set search_path = public, pg_temp as $$
begin
  if (select mask & 15 from public.players where id = p) = 0 then return; end if;
  if s = 'plus' then insert into public.album (user_id, player, src) values (u, p, s) on conflict do nothing; return; end if;
  insert into public.album as a (user_id, player, src) values (u, p, s) on conflict (user_id, player) do update set src = excluded.src where a.src = 'plus';  -- sličica izvan utrke uđe kad je pogodiš u utrci
  if found then update public.race set stickers = stickers + 1, last_at = now(),
    done_at = case when stickers + 1 >= (select total from public.album_info) then coalesce(done_at, now()) end where user_id = u; end if;
end $$;
create or replace function public.run_view(x public.runs) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('r', x.r, 'c', x.c, 'f', x.f, 'lvl', x.lvl, 'used', x.used, 'hits', x.hits, 'why', x.why, 'zivoti', x.zivoti, 'van', x.van, 'info', public.info(x.used),
    'best', (select best from public.race where user_id = x.user_id), 'left', greatest(0, extract(epoch from x.until - clock_timestamp()))) $$;
create or replace function public.run_start() returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); x public.runs; g record; p public.postavke; v boolean := false;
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
  g := public.run_grid(1);
  insert into public.runs (user_id, r, c, until, van) values (u, g.r, g.c, clock_timestamp() + interval '30 seconds', v) returning * into x;
  return public.run_view(x);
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
    if not x.van then perform public.tried(u, 1); end if; perform public.zabiljezi(u, 0, 1, 0, 0); perform public.znam(u, a, b, false); x.zivoti := x.zivoti - 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
    update public.runs set zivoti = x.zivoti, at = x.at, until = x.until where id = x.id;
    if x.zivoti < 1 then x := public.run_over(x, 'promasaj'); end if;
    -- rješenje polja tek na kraju, jer polje do tada ostaje otvoreno
    return public.run_view(x) || jsonb_build_object('result', 'promasaj', 'lack', public.lack(pl.mask, pl.born, a, b), 'cell', p_cell, 'sol', case when x.why is not null then public.sol(a, b) end);
  end if;
  perform public.zabiljezi(u, 1, 0, 0, s); perform public.znam(u, a, b, true);
  if not x.van then perform public.tried(u, 1); end if;
  perform public.stick(u, p_player, case when x.van then 'plus' else 'serija' end);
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
create or replace function public.utrka() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  with t as (select r.*, p.nick, p.klub, rank() over (order by r.done_at nulls last, r.stickers desc, r.tries, r.last_at) m
      from public.race r join public.profiles p on p.id = r.user_id where not r.hidden and r.sumnja is null and r.stickers > 0),
    w as (select p.nick, p.klub, max(x.hits) best, p.id from public.runs x join public.profiles p on p.id = x.user_id join public.race r on r.user_id = p.id
      where x.created_at >= (public.week_start(public.zg_today())::timestamp at time zone 'Europe/Zagreb') and x.hits > 0 and not x.van and not r.hidden and r.sumnja is null group by p.id)
  select jsonb_build_object('total', (select total from public.album_info), 'players', (select count(*) from t),
    'top', coalesce((select jsonb_agg(jsonb_build_object('m', m, 'nick', nick, 'klub', klub, 's', stickers, 't', tries, 'done', done_at is not null, 'me', user_id is not distinct from auth.uid()) order by m, nick) from (select * from t order by m limit 20) q), '[]'),
    'week', coalesce((select jsonb_agg(jsonb_build_object('nick', nick, 'klub', klub, 'best', best, 'me', id is not distinct from auth.uid()) order by best desc, nick) from (select * from w order by best desc, nick limit 10) q), '[]'),
    'me', (select jsonb_build_object('s', r.stickers, 't', r.tries, 'best', r.best, 'm', (select m from t where t.user_id = r.user_id), 'provjera', r.sumnja is not null or r.hidden) from public.race r where r.user_id = auth.uid())) $$;
create or replace function public.delete_me() returns void language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if exists (select 1 from public.plus where user_id = auth.uid() and vrijedi > now() and not otkazan) then raise exception 'prvo_otkazi'; end if;
  delete from auth.users where id = auth.uid();
end $$;

-- stara dnevna mreža: bez polja samo stanje, bez igrača predaja
create function public.arhiva(p_day int, p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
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
    'sol', case when g.done then (select jsonb_agg(public.sol(gr.r[i / 3 + 1], gr.c[i % 3 + 1]) order by i) from generate_series(0, 8) i) end);
end $$;
create function public.arhiva_popis() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  select coalesce(jsonb_object_agg(day - date '2026-12-24', jsonb_build_array(k, done)), '{}') from (
    select day, fields k, true done from public.games where user_id = public.uid() and done
    union all select day, 9 - (select count(*) from unnest(a.f) x where x is null), done from public.arhiva a where user_id = public.uid() and n > 0
      and not exists (select 1 from public.games g where g.user_id = a.user_id and g.day = a.day and g.done)) q $$;

revoke execute on all functions in schema public from public, anon;
revoke execute on function public.ima_plus(uuid), public.danas_serija(uuid), public.plus_upisi(uuid, timestamptz, boolean, text, text), public.plus_kupac(uuid) from authenticated;
grant execute on function public.plus_stanje(), public.arhiva(int, int, text), public.arhiva_popis() to authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'neondb_owner') then
    grant execute on function public.plus_upisi(uuid, timestamptz, boolean, text, text), public.plus_kupac(uuid), public.ima_plus(uuid) to neondb_owner;
  end if;
end $$;
