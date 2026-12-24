-- Serija (igraš dok ne pogriješiš, 25 sekundi po sličici), album na serveru i utrka tko će prvi skupiti sve.
-- Sat, mreže i provjeru vodi samo server; stranica ne zna koji je odgovor točan.
alter table public.players add column born int not null generated always as (coalesce(nullif(split_part(id, '|', 2), ''), '0')::int) stored;
create function public.decade(y int) returns int language sql immutable as
$$ select case when y <= 0 then 0 when y < 1930 then 32 when y < 1950 then 33 when y < 2000 then 34 + (y - 1950) / 10 else 39 end $$;
create function public.meets(m int, y int, c int) returns boolean language sql immutable as
$$ select case when c < 32 then (m >> c) & 1 = 1 else public.decade(y) = c end $$;
create function public.lack(m int, y int, r int, c int) returns int[] language sql immutable as
$$ select array(select x from unnest(array[r, c]) x where not public.meets(m, y, x)) $$;
create function public.unsure(m int, y int, r int, c int) returns boolean language sql immutable as $$
  select ((m & 2048) <> 0 and public.meets(m | 16, y, r) and public.meets(m | 16, y, c))
    or ((m & 4194304) <> 0 and public.meets(m, y, r)) or (y = 0 and c >= 32 and public.meets(m, y, r)) $$;

create table public.pairs (r int not null, c int not null, kind text not null, n int not null, easy int not null, primary key (r, c));  -- puni je seed.sql
create table public.album_info (one boolean primary key default true check (one), total int not null);
create table public.album (
  user_id uuid not null references auth.users(id) on delete cascade, player text not null references public.players(id) on delete cascade,
  at timestamptz not null default clock_timestamp(), src text not null, primary key (user_id, player));
create table public.race (
  user_id uuid primary key references auth.users(id) on delete cascade,
  stickers int not null default 0, tries int not null default 0, best int not null default 0, last_at timestamptz, done_at timestamptz,
  t_sum real not null default 0, t_n int not null default 0,        -- vrijeme odgovora u seriji
  sumnja text, hidden boolean not null default false);              -- sumnja: čeka ručnu provjeru; hidden: ručno maknut
create index race_top on public.race (stickers desc, tries, last_at);
create table public.runs (
  id bigint generated always as identity primary key, user_id uuid not null references auth.users(id) on delete cascade,
  r int[] not null, c int[] not null, f text[] not null default array_fill(null::text, array[9]),
  lvl int not null default 1, hits int not null default 0, used text[] not null default '{}', t real[] not null default '{}',
  at timestamptz not null default clock_timestamp(), until timestamptz not null, why text, created_at timestamptz not null default now());
create index runs_user on public.runs (user_id, created_at); create index runs_created on public.runs (created_at);
create unique index runs_one on public.runs (user_id) where why is null;
alter table public.pairs enable row level security; alter table public.album_info enable row level security;
alter table public.album enable row level security; alter table public.race enable row level security; alter table public.runs enable row level security;
revoke all on public.pairs, public.album_info, public.album, public.race, public.runs from public, anon, authenticated;

create function public.info(ids text[]) returns jsonb language sql stable set search_path = public, pg_temp as
$$ select coalesce(jsonb_object_agg(id, jsonb_build_array(mask & 15, public.tier(fame))), '{}') from public.players where id = any (ids) $$;
create function public.sol(p_r int, p_c int) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('n', count(*), 'names', (array_agg(name order by fame desc))[1:3]) from public.players where public.meets(mask, born, p_r) and public.meets(mask, born, p_c) $$;
create function public.stick(u uuid, p text, s text) returns void language plpgsql set search_path = public, pg_temp as $$
begin
  if (select mask & 15 from public.players where id = p) = 0 then return; end if;
  insert into public.album (user_id, player, src) values (u, p, s) on conflict do nothing;
  if found then update public.race set stickers = stickers + 1, last_at = now(),
    done_at = case when stickers + 1 >= (select total from public.album_info) then coalesce(done_at, now()) end where user_id = u; end if;
end $$;
create function public.tried(u uuid, k int) returns void language sql set search_path = public, pg_temp as
$$ insert into public.race (user_id, tries) values (u, k) on conflict (user_id) do update set tries = public.race.tries + k $$;

-- današnja mreža puni isti album
create function public.games_album() returns trigger language plpgsql set search_path = public, pg_temp as $$
begin
  if new.n > old.n then perform public.tried(new.user_id, new.n - old.n); end if;
  for i in 1..9 loop if new.f[i] is not null and old.f[i] is null then perform public.stick(new.user_id, new.f[i], 'dan'); end if; end loop;
  return null;
end $$;
create trigger games_album after update on public.games for each row execute function public.games_album();

-- mreža za seriju: svaka sljedeća traži manje poznate igrače, kasnije i desetljeće rođenja
create function public.run_grid(l int, out r int[], out c int[]) language plpgsql set search_path = public, pg_temp as $$
begin
  r := array(select x from (select x from generate_series(0, 3) x order by random() limit 3) q order by x);
  for k in l..l + 4 loop
    c := array(select q.c from (
      select p.c, p.kind, row_number() over (partition by p.kind order by random()) z from public.pairs p
      where p.r = any (run_grid.r) and p.c <> all (run_grid.r) and p.n >= 10 and p.easy >= case k when 1 then 15 when 2 then 8 when 3 then 4 else 0 end
      group by p.c, p.kind having count(*) = 3) q
      where q.z <= case q.kind when 'd' then case when k = 1 then 0 when k < 4 then 1 else 2 end when 'v' then 2 else 1 end order by random() limit 3);
    exit when cardinality(c) = 3;
  end loop;
end $$;
create function public.run_view(x public.runs) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('r', x.r, 'c', x.c, 'f', x.f, 'lvl', x.lvl, 'used', x.used, 'hits', x.hits, 'why', x.why, 'info', public.info(x.used),
    'best', (select best from public.race where user_id = x.user_id), 'left', greatest(0, extract(epoch from x.until - clock_timestamp()))) $$;
create function public.run_over(x public.runs, w text) returns public.runs language plpgsql set search_path = public, pg_temp as $$
begin x.why := w; update public.runs set why = w where id = x.id; return x; end $$;
create function public.run_active(u uuid) returns public.runs language plpgsql set search_path = public, pg_temp as $$
declare x public.runs;
begin
  select * into x from public.runs where user_id = u and why is null for update;
  if found and clock_timestamp() > x.until + interval '2 seconds' then x := public.run_over(x, 'vrijeme'); end if;
  return x;
end $$;
create function public.run_start() returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); x public.runs; g record;
begin
  perform public.tried(u, 0); perform 1 from public.race where user_id = u for update;
  if (select count(*) from public.runs where user_id = u and created_at > now() - interval '1 day') >= 300 then raise exception 'previse_serija'; end if;
  update public.runs set why = 'prekid' where user_id = u and why is null;
  delete from public.runs where user_id = u and created_at < now() - interval '30 days';
  g := public.run_grid(1);
  insert into public.runs (user_id, r, c, until) values (u, g.r, g.c, clock_timestamp() + interval '30 seconds') returning * into x;
  return public.run_view(x);
end $$;
create function public.run_get() returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); x public.runs;
begin
  x := public.run_active(u); if x.id is null then return null; end if; return public.run_view(x);
end $$;
create function public.run_guess(p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); x public.runs; pl public.players; a int; b int; s real; g record; res text := 'gol';
begin
  perform 1 from public.race where user_id = u for update;
  x := public.run_active(u);
  if x.id is null then raise exception 'nema_serije'; end if;
  if x.why is not null then return public.run_view(x) || '{"result":"vrijeme"}'; end if;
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
    perform public.tried(u, 1); x := public.run_over(x, 'promasaj');
    return public.run_view(x) || jsonb_build_object('result', 'promasaj', 'lack', public.lack(pl.mask, pl.born, a, b), 'cell', p_cell, 'sol', public.sol(a, b));
  end if;
  perform public.tried(u, 1); perform public.stick(u, p_player, 'serija');
  x.f[p_cell + 1] := p_player; x.used := x.used || p_player; x.t := x.t || s; x.hits := x.hits + 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
  if array_position(x.f, null) is null then
    x.lvl := x.lvl + 1; g := public.run_grid(x.lvl); x.r := g.r; x.c := g.c; x.f := array_fill(null::text, array[9]); x.until := x.at + interval '30 seconds'; res := 'puna';
  end if;
  update public.runs set r = x.r, c = x.c, f = x.f, used = x.used, t = x.t, hits = x.hits, lvl = x.lvl, at = x.at, until = x.until where id = x.id;
  update public.race set best = greatest(best, x.hits), t_sum = t_sum + s, t_n = t_n + 1,
    sumnja = coalesce(sumnja, case when t_n >= 60 and (t_sum + s) / (t_n + 1) < 3 then 'prebrzi odgovori' when x.hits >= 300 then 'preduga serija' end) where user_id = u;
  return public.run_view(x) || jsonb_build_object('result', res);
end $$;

create function public.my_album() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  select coalesce(jsonb_agg(jsonb_build_array(a.player, p.mask & 15, public.tier(p.fame)) order by a.at), '[]')
  from public.album a join public.players p on p.id = a.player where a.user_id = public.uid() $$;
-- utrka: više sličica, pa manje pokušaja, pa tko je prije. Sumnjivi čekaju provjeru i ne vide se drugima.
create function public.utrka() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  with t as (select r.*, p.nick, p.klub, rank() over (order by r.done_at nulls last, r.stickers desc, r.tries, r.last_at) m
      from public.race r join public.profiles p on p.id = r.user_id where not r.hidden and r.sumnja is null and r.stickers > 0),
    w as (select p.nick, p.klub, max(x.hits) best, p.id from public.runs x join public.profiles p on p.id = x.user_id join public.race r on r.user_id = p.id
      where x.created_at >= (public.week_start(public.zg_today())::timestamp at time zone 'Europe/Zagreb') and x.hits > 0 and not r.hidden and r.sumnja is null group by p.id)
  select jsonb_build_object('total', (select total from public.album_info), 'players', (select count(*) from t),
    'top', coalesce((select jsonb_agg(jsonb_build_object('m', m, 'nick', nick, 'klub', klub, 's', stickers, 't', tries, 'done', done_at is not null, 'me', user_id is not distinct from auth.uid()) order by m, nick) from (select * from t order by m limit 20) q), '[]'),
    'week', coalesce((select jsonb_agg(jsonb_build_object('nick', nick, 'klub', klub, 'best', best, 'me', id is not distinct from auth.uid()) order by best desc, nick) from (select * from w order by best desc, nick limit 10) q), '[]'),
    'me', (select jsonb_build_object('s', r.stickers, 't', r.tries, 'best', r.best, 'm', (select m from t where t.user_id = r.user_id), 'provjera', r.sumnja is not null or r.hidden) from public.race r where r.user_id = auth.uid())) $$;
create function public.solutions(p_day int) returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := date '2026-12-24' + p_day; g public.grids;
begin
  if not exists (select 1 from public.games where user_id = u and day = d and done) then raise exception 'igra_traje'; end if;
  g := public.grid_for(d);
  return (select jsonb_agg(public.sol(g.r[i / 3 + 1], g.c[i % 3 + 1]) order by i) from generate_series(0, 8) i);
end $$;
create or replace function public.game_json(p_user uuid, d date) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('day', d - date '2026-12-24', 'f', to_jsonb(coalesce(g.f, array_fill(null::text, array[9]))),
    'n', coalesce(g.n, 0), 'quit', coalesce(g.quit, false), 'done', coalesce(g.done, false), 'score', coalesce(g.score, 0),
    'shares', public.shares(p_user, d), 'info', public.info(g.f))
  from (select 1) x left join public.games g on g.user_id = p_user and g.day = d $$;
create or replace function public.guess(p_day int, p_cell int, p_player text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := public.zg_today(); g public.games; gr public.grids; pl public.players; need int; v text; hit boolean;
begin
  if p_day is distinct from d - date '2026-12-24' then raise exception 'novi_dan'; end if;
  if p_cell is null or p_cell not between 0 and 8 then raise exception 'krivo_polje'; end if;
  insert into public.games (user_id, day) values (u, d) on conflict do nothing;
  select * into g from public.games where user_id = u and day = d for update;
  if g.done then raise exception 'igra_gotova'; end if;
  if g.f[p_cell + 1] is not null then raise exception 'polje_puno'; end if;
  select * into pl from public.players where id = p_player;
  if not found then raise exception 'nepoznat_igrac'; end if;
  if p_player = any (array_remove(g.f, null)) then raise exception 'vec_u_mrezi'; end if;
  gr := public.grid_for(d);
  need := (1 << gr.r[p_cell / 3 + 1]) | (1 << gr.c[p_cell % 3 + 1]);
  hit := (pl.mask & need) = need;
  if hit then
    g.f[p_cell + 1] := p_player; g.fields := g.fields + 1; g.n := g.n + 1; v := 'gol';
    insert into public.picks (day, cell, user_id, player) values (d, p_cell, u, p_player);
  elsif ((pl.mask & 2048) <> 0 and ((pl.mask | 16) & need) = need)
     or ((pl.mask & 4194304) <> 0 and (pl.mask & (1 << gr.r[p_cell / 3 + 1])) <> 0) then v := 'nesigurno';
  else g.n := g.n + 1; v := 'promasaj'; end if;
  g.done := g.fields = 9 or g.n >= 12;
  g.score := g.fields * 10 + case when g.fields = 9 then (12 - g.n) * 5 else 0 end;
  update public.games set f = g.f, n = g.n, fields = g.fields, done = g.done, score = g.score where user_id = u and day = d;
  return public.game_json(u, d) || jsonb_build_object('result', v, 'streak', public.streak(u), 'lack', case when v = 'promasaj' then public.lack(pl.mask, pl.born, gr.r[p_cell / 3 + 1], gr.c[p_cell % 3 + 1]) end);
end $$;

-- nadimci su sad javni
create function public.nick_ok() returns trigger language plpgsql as $$
begin
  if translate(lower(new.nick), '013457čćšžđ _.-', 'oieastccszd') ~ '(jeb|kurv|kurac|kurc|picka|picko|peder|cigan|cetni|ustas|hitler|nazi|sieg|nigg|siptar|balij|admin|punamreza)' then raise exception 'los_nadimak'; end if;
  return new;
end $$;
create trigger nick_ok before insert or update of nick on public.profiles for each row execute function public.nick_ok();

-- dvoboj: protivnik može biti i računalo ili prijatelj na istom mobitelu; 30 sekundi po potezu
alter table public.duels add column kind text not null default 'link' check (kind in ('link', 'duo', 'bot1', 'bot2', 'bot3'));
create or replace function public.duel_view(d public.duels, u uuid) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('code', d.code, 'kind', d.kind, 'r', d.r, 'c', d.c, 'names', jsonb_build_array(d.an, d.bn),
    'me', case when d.kind = 'duo' and u = d.a then d.turn when u = d.a then 1 when u = d.b then 2 else 0 end,
    'turn', d.turn, 'f', d.f, 'o', d.o, 'n', d.n, 'state', d.state, 'win', d.win, 'last', d.last, 'next', d.next_code, 'info', public.info(d.f || (d.last->>'player')),
    'left', greatest(0, extract(epoch from d.until - now()))) $$;
create function public.duel_bot(d public.duels) returns public.duels language plpgsql set search_path = public, pg_temp as $$
declare lv int := right(d.kind, 1)::int; m record; x record; q int[]; line boolean;
begin
  if random() > (case lv when 1 then .5 when 2 then .72 else .9 end) then     -- promašaj: poznat igrač kluba iz retka koji ne odgovara stupcu
    select i, p.id, p.name into x from generate_series(1, 9) i join public.players p on public.meets(p.mask, p.born, d.r[(i - 1) / 3 + 1]) and not public.meets(p.mask, p.born, d.c[(i - 1) % 3 + 1])
      where d.o[i] = 0 and p.fame > 14 and (p.mask & 4196352) = 0 and p.id <> all (array_remove(d.f, null)) order by random() limit 1;
    if x.id is not null then d.sb := 0; d.last := jsonb_build_object('who', 2, 'res', 'promasaj', 'cell', x.i - 1, 'player', x.id); return public.duel_end(d); end if;
  end if;
  for m in select i from generate_series(1, 9) i where d.o[i] <> 2 order by
      (case when public.duel_line(d.o[:i - 1] || 2 || d.o[i + 1:], 2) then case lv when 1 then 6 else 20 end else 0 end)
      + (case when public.duel_line(d.o[:i - 1] || 1 || d.o[i + 1:], 1) then case lv when 1 then 2 else 10 end else 0 end)
      + (case when i = 5 then 2 when i % 2 = 1 then 1 else 0 end) + random() * case lv when 1 then 6 else 1.5 end desc loop
    if d.o[m.i] = 1 and random() > (case lv when 1 then .15 when 2 then .4 else .75 end) then continue; end if;
    select p.id into x from public.players p where public.meets(p.mask, p.born, d.r[(m.i - 1) / 3 + 1]) and public.meets(p.mask, p.born, d.c[(m.i - 1) % 3 + 1])
      and public.tier(p.fame) <= lv and public.tier(p.fame) > case when d.o[m.i] = 0 then 0 else (select public.tier(fame) from public.players where id = d.f[m.i]) end
      and p.id <> all (array_remove(d.f, null)) order by random() limit 1;
    if x.id is not null then d.f[m.i] := x.id; d.o[m.i] := 2; d.sb := 0; d.last := jsonb_build_object('who', 2, 'res', 'gol', 'cell', m.i - 1, 'player', x.id); return public.duel_end(d); end if;
  end loop;
  return public.duel_skip(d, 'preskok');
end $$;
drop function public.duel_new(text);
create or replace function public.duel_end(d public.duels) returns public.duels language plpgsql set search_path = public, pg_temp as $$
declare x int := (select count(*) from unnest(d.o) v where v = 1); y int := (select count(*) from unnest(d.o) v where v = 2);
begin
  d.n := d.n + 1; d.until := now() + interval '30 seconds';
  if public.duel_line(d.o, d.turn) then d.state := 'gotovo'; d.win := d.turn;
  elsif d.sa >= 3 or d.sb >= 3 then d.state := 'gotovo'; d.win := case when d.sa >= 3 then 2 else 1 end;
  elsif d.n >= 30 or (d.sa > 0 and d.sb > 0 and x + y = 9) then d.state := 'gotovo'; d.win := case when x > y then 1 when y > x then 2 else 0 end;
  else d.turn := 3 - d.turn; end if;
  update public.duels set n = d.n, until = d.until, state = d.state, win = d.win, turn = d.turn, f = d.f, o = d.o, sa = d.sa, sb = d.sb, last = d.last where id = d.id;
  return d;
end $$;
create function public.duel_new(p_name text, p_kind text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; nm text := public.duel_name(p_name);
begin
  if p_kind is null or p_kind not in ('link', 'duo', 'bot1', 'bot2', 'bot3') then raise exception 'los_zahtjev'; end if;
  delete from public.duels where created_at < now() - interval '3 days';
  if (select count(*) from public.duels where a = u and created_at > now() - interval '1 day') >= 150 then raise exception 'previse_dvoboja'; end if;
  insert into public.duels (code, r, c, a, an, kind, bn, state, until, turn) select public.duel_code(), g.r, g.c, u, nm, p_kind,
      case when p_kind = 'duo' then 'Crveni' when p_kind <> 'link' then 'Računalo' end, case when p_kind = 'link' then 'ceka' else 'igra' end, now() + interval '35 seconds', 1 from public.grids g order by random() limit 1 returning * into d;
  return public.duel_view(d, u);
end $$;
create or replace function public.duel_join(p_code text, p_name text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; nm text := public.duel_name(p_name);
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found then raise exception 'nema_dvoboja'; end if;
  if u in (d.a, d.b) then return public.duel_view(d, u); end if;
  if d.b is not null or d.kind <> 'link' then raise exception 'dvoboj_pun'; end if;
  update public.duels set b = u, bn = nm, state = 'igra', turn = case when random() < .5 then 1 else 2 end, until = now() + interval '35 seconds' where id = d.id returning * into d;
  return public.duel_view(d, u);
end $$;
create or replace function public.duel_get(p_code text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels;
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found then raise exception 'nema_dvoboja'; end if;
  if d.state = 'igra' and u in (d.a, d.b) and now() > d.until + interval '2 seconds' then d := public.duel_skip(d, 'vrijeme'); end if;
  if d.state = 'igra' and u = d.a and d.turn = 2 and d.kind like 'bot%' and now() > d.until - interval '28 seconds' then d := public.duel_bot(d); end if;
  return public.duel_view(d, u);
end $$;
create or replace function public.duel_move(p_code text, p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; me int; pl public.players; old int; need int; row_bit int; res text := 'promasaj';
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found then raise exception 'nema_dvoboja'; end if;
  me := case when u = d.a and d.kind = 'duo' then d.turn when u = d.a then 1 when u = d.b then 2 end;
  if me is null then raise exception 'dvoboj_pun'; end if;
  if d.state <> 'igra' then raise exception 'igra_gotova'; end if;
  if d.turn <> me or now() > d.until + interval '2 seconds' then raise exception 'nisi_na_redu'; end if;
  if p_player is null then d := public.duel_skip(d, 'preskok'); return public.duel_view(d, u); end if;
  if p_cell is null or p_cell not between 0 and 8 then raise exception 'krivo_polje'; end if;
  select * into pl from public.players where id = p_player; if not found then raise exception 'nepoznat_igrac'; end if;
  if p_player = any (array_remove(d.f, null)) then raise exception 'vec_u_mrezi'; end if;
  if d.o[p_cell + 1] = me then raise exception 'polje_puno'; end if;
  if d.o[p_cell + 1] <> 0 then
    select public.tier(fame) into old from public.players where id = d.f[p_cell + 1];
    if old >= 3 then raise exception 'zlatna'; end if;
    if public.tier(pl.fame) <= old then raise exception 'nije_rjeda'; end if;
  end if;
  row_bit := 1 << d.r[p_cell / 3 + 1]; need := row_bit | (1 << d.c[p_cell % 3 + 1]);
  if (pl.mask & need) = need then d.f[p_cell + 1] := p_player; d.o[p_cell + 1] := me; res := 'gol';
  elsif ((pl.mask & 2048) <> 0 and ((pl.mask | 16) & need) = need) or ((pl.mask & (1 << 22)) <> 0 and (pl.mask & row_bit) <> 0) then raise exception 'nesigurno'; end if;
  if d.kind <> 'duo' then perform public.tried(u, 1); if res = 'gol' then perform public.stick(u, p_player, 'dvoboj'); end if; end if;
  if me = 1 then d.sa := 0; else d.sb := 0; end if;
  d.last := jsonb_build_object('who', me, 'res', res, 'cell', p_cell, 'player', p_player);
  d := public.duel_end(d); return public.duel_view(d, u);
end $$;
create or replace function public.duel_rematch(p_code text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; e public.duels;
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found or (u = d.a or u = d.b) is not true or d.state = 'ceka' then raise exception 'nema_dvoboja'; end if;
  if d.state <> 'gotovo' then raise exception 'nisi_na_redu'; end if;
  if d.next_code is null then
    insert into public.duels (code, r, c, a, an, b, bn, kind, state, turn, until) select public.duel_code(), g.r, g.c, d.a, d.an, d.b, d.bn, d.kind, 'igra', case d.win when 1 then 2 when 2 then 1 else 3 - d.turn end, now() + interval '35 seconds'
      from public.grids g where g.r <> d.r or g.c <> d.c order by random() limit 1 returning * into e;
    update public.duels set next_code = e.code where id = d.id;
  else select * into e from public.duels where code = d.next_code; end if;
  return public.duel_view(e, u);
end $$;

revoke execute on all functions in schema public from public, anon, authenticated;
grant execute on function public.my_state(), public.guess(int, int, text), public.give_up(int), public.save_profile(text, text),
  public.create_league(text), public.join_league(text), public.leave_league(text), public.my_leagues(), public.club_board(),
  public.report(int, int, text), public.report_missing(int, int, text), public.delete_me(),
  public.duel_new(text, text), public.duel_join(text, text), public.duel_get(text), public.duel_move(text, int, text), public.duel_rematch(text),
  public.run_start(), public.run_get(), public.run_guess(int, text), public.my_album(), public.utrka(), public.solutions(int) to authenticated;

-- Jedini ulaz za API: jedan upit po pozivu. Zove samo funkcije koje smije uloga authenticated.
create function public.poziv(p_fn text, p_args jsonb, p_uid uuid, p_ip text, p_novi boolean, p_svi boolean) returns jsonb language plpgsql set search_path = public, pg_temp as $$
declare u uuid; novi boolean := false; f record; a text; r jsonb;
begin
  select p.oid, p.prorettype = 'void'::regtype v, p.proargnames n, p.proargtypes::oid[] t into f from pg_proc p
    where p.pronamespace = 'public'::regnamespace and p.proname = p_fn and has_function_privilege('authenticated', p.oid, 'execute');
  if f.oid is null then raise exception 'nepoznato'; end if;
  select id into u from auth.users where id = p_uid;
  if u is null and not p_svi then
    if not p_novi then return '{"prazno": true}'; end if;
    if (select count(*) from auth.users where ip_hash = p_ip and created_at > now() - interval '1 hour') >= 300 then raise exception 'previse_zahtjeva'; end if;  -- mobilne mreže dijele adresu
    insert into auth.users (ip_hash) values (p_ip) returning id into u; novi := true;
  end if;
  perform set_config('request.jwt.claim.sub', coalesce(u::text, ''), true);
  select string_agg(format('%I => ($1->>%L)::%s', n, n, format_type(t, null)), ', ') into a from unnest(f.n, (f.t)[0:]) x(n, t) where n is not null;
  if f.v then execute format('select public.%I(%s)', p_fn, coalesce(a, '')) using p_args;
  else execute format('select to_jsonb(public.%I(%s))', p_fn, coalesce(a, '')) into r using p_args; end if;
  return jsonb_build_object('data', r) || case when novi then jsonb_build_object('novi', u) else '{}' end;
end $$;
revoke execute on function public.poziv(text, jsonb, uuid, text, boolean, boolean) from public, anon, authenticated;
