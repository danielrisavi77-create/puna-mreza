-- Puna mreža: zajednička baza. Obrazac preuzet iz igre „Baba, nije bilo tako!”:
-- anonimna prijava, RLS bez izravnog pisanja, sva pravila u SECURITY DEFINER funkcijama.

create table public.players (
  id   text primary key,               -- "ime|godina", isto kao u igri
  name text not null,
  mask int  not null                   -- oznake klubova i uvjeta, vidi alati/data.py
);
create table public.grids (no int primary key check (no >= 0), r int[] not null, c int[] not null);

create table public.profiles (
  id         uuid primary key references auth.users(id) on delete cascade,
  nick       text not null check (length(nick) between 2 and 18 and nick !~ '[<>"''[:cntrl:]]' and nick = btrim(nick)),
  klub       text not null check (klub in ('hajduk','dinamo','rijeka','osijek','ostali')),
  created_at timestamptz not null default now()
);
create unique index profiles_nick_lower on public.profiles (lower(nick));

create table public.games (
  user_id uuid not null references auth.users(id) on delete cascade,
  day     date not null,
  f       text[] not null default array_fill(null::text, array[9]),
  n       int  not null default 0 check (n between 0 and 12),
  quit    boolean not null default false,
  fields  int  not null default 0,
  done    boolean not null default false,
  score   int  not null default 0,
  primary key (user_id, day)
);
create index games_day on public.games (day);

create table public.picks (             -- točni odgovori, za „koliko se ljudi sjetilo istog”
  day date not null, cell int not null check (cell between 0 and 8),
  user_id uuid not null references auth.users(id) on delete cascade,
  player text not null references public.players(id),
  primary key (day, cell, user_id)
);
create index picks_user on public.picks (user_id);
create index picks_player on public.picks (player);

create table public.leagues (
  id uuid primary key default gen_random_uuid(),
  code text not null unique check (code ~ '^[A-Z0-9]{6}$'),
  name text not null check (length(name) between 2 and 40 and name !~ '[<>[:cntrl:]]'),
  created_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now()
);
create index leagues_created_by on public.leagues (created_by);
create table public.league_members (
  league_id uuid not null references public.leagues(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  joined_at timestamptz not null default now(),
  primary key (league_id, user_id)
);
create index league_members_user on public.league_members (user_id);

create table public.reports (           -- prijave „mislim da je točno”
  user_id uuid not null references auth.users(id) on delete cascade,
  player text not null references public.players(id),
  day date not null, cell int not null check (cell between 0 and 8),
  created_at timestamptz not null default now(),
  primary key (user_id, player, day, cell)
);
create index reports_player on public.reports (player);

alter table public.players enable row level security;
alter table public.grids enable row level security;
alter table public.profiles enable row level security;
alter table public.games enable row level security;
alter table public.picks enable row level security;
alter table public.leagues enable row level security;
alter table public.league_members enable row level security;
alter table public.reports enable row level security;
-- Namjerno bez politika: igrač do tablica dolazi samo kroz funkcije ispod.
revoke all on all tables in schema public from anon, authenticated;

create function public.zg_today() returns date language sql stable set search_path = public, pg_temp as
$$ select (now() at time zone 'Europe/Zagreb')::date $$;
create function public.week_start(d date) returns date language sql immutable set search_path = public, pg_temp as
$$ select d - (extract(isodow from d)::int - 1) $$;
create function public.uid() returns uuid language plpgsql stable set search_path = public, pg_temp as
$$ begin if auth.uid() is null then raise exception 'nisi_prijavljen'; end if; return auth.uid(); end $$;
create function public.grid_for(d date) returns public.grids language sql stable set search_path = public, pg_temp as
$$ select g from public.grids g where g.no = (d - date '2026-12-24') % (select count(*)::int from public.grids) $$;

-- postotak igrača koji su u to polje danas upisali isto ime
create function public.shares(p_user uuid, d date) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select coalesce(jsonb_object_agg(m.cell::text, jsonb_build_object('pct', round(100.0 * s.same / s.total), 'n', s.total)), '{}')
  from public.picks m cross join lateral (
    select count(*) total, count(*) filter (where o.player = m.player) same from public.picks o where o.day = d and o.cell = m.cell) s
  where m.day = d and m.user_id = p_user $$;

create function public.game_json(p_user uuid, d date) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('day', d - date '2026-12-24', 'f', to_jsonb(coalesce(g.f, array_fill(null::text, array[9]))),
    'n', coalesce(g.n, 0), 'quit', coalesce(g.quit, false), 'done', coalesce(g.done, false), 'score', coalesce(g.score, 0),
    'shares', public.shares(p_user, d))
  from (select 1) x left join public.games g on g.user_id = p_user and g.day = d $$;

create function public.streak(p_user uuid) returns int language sql stable set search_path = public, pg_temp as $$
  with t as (select day, day + (row_number() over (order by day desc))::int k from public.games where user_id = p_user and fields = 9 and day <= public.zg_today())
  select count(*)::int from t where k = (select k from t order by day desc limit 1)
    and (select max(day) from t) >= public.zg_today() - 1 $$;

create function public.my_state() returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid();
begin
  return jsonb_build_object('game', public.game_json(u, public.zg_today()), 'streak', public.streak(u),
    'profile', (select jsonb_build_object('nick', nick, 'klub', klub) from public.profiles where id = u));
end $$;

-- bodovi: 10 po polju, a puna mreža nosi i 5 po preostalom pokušaju
create function public.guess(p_day int, p_cell int, p_player text) returns jsonb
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
  elsif (pl.mask & 2048) <> 0 and ((pl.mask | 16) & need) = need then v := 'nesigurno';
  else g.n := g.n + 1; v := 'promasaj'; end if;
  g.done := g.fields = 9 or g.n >= 12;
  g.score := g.fields * 10 + case when g.fields = 9 then (12 - g.n) * 5 else 0 end;
  update public.games set f = g.f, n = g.n, fields = g.fields, done = g.done, score = g.score where user_id = u and day = d;
  return public.game_json(u, d) || jsonb_build_object('result', v, 'streak', public.streak(u));
end $$;

create function public.give_up(p_day int) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := public.zg_today();
begin
  if p_day is distinct from d - date '2026-12-24' then raise exception 'novi_dan'; end if;
  insert into public.games (user_id, day, quit, done) values (u, d, true, true)
    on conflict (user_id, day) do update set quit = true, done = true where not public.games.done;
  return public.game_json(u, d) || jsonb_build_object('streak', public.streak(u));
end $$;

create function public.save_profile(p_nick text, p_klub text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid();
begin
  insert into public.profiles (id, nick, klub) values (u, btrim(p_nick), p_klub)
    on conflict (id) do update set nick = excluded.nick, klub = excluded.klub;
  return jsonb_build_object('nick', btrim(p_nick), 'klub', p_klub);
exception when unique_violation then raise exception 'nadimak_zauzet'; when check_violation or not_null_violation then raise exception 'los_nadimak';
end $$;

create function public.create_league(p_name text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); v text; l uuid; a text := 'ABCDEFGHJKLMNPRSTUVZ23456789';
begin
  perform 1 from public.profiles where id = u for update;
  if not found then raise exception 'treba_profil'; end if;
  if (select count(*) from public.league_members where user_id = u) >= 10 then raise exception 'previse_liga'; end if;
  loop
    v := ''; for i in 1..6 loop v := v || substr(a, 1 + floor(random() * length(a))::int, 1); end loop;
    exit when not exists (select 1 from public.leagues where code = v);
  end loop;
  insert into public.leagues (code, name, created_by) values (v, btrim(p_name), u) returning id into l;
  insert into public.league_members (league_id, user_id) values (l, u);
  return jsonb_build_object('code', v);
exception when check_violation or not_null_violation then raise exception 'los_naziv';
end $$;

create function public.join_league(p_code text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); l uuid;
begin
  perform 1 from public.profiles where id = u for update;
  if not found then raise exception 'treba_profil'; end if;
  select id into l from public.leagues where code = upper(btrim(p_code)) for update;
  if l is null then raise exception 'nema_lige'; end if;
  if exists (select 1 from public.league_members where league_id = l and user_id = u) then return jsonb_build_object('ok', true); end if;
  if (select count(*) from public.league_members where user_id = u) >= 10 then raise exception 'previse_liga'; end if;
  if (select count(*) from public.league_members where league_id = l) >= 50 then raise exception 'liga_puna'; end if;
  insert into public.league_members (league_id, user_id) values (l, u);
  return jsonb_build_object('ok', true);
end $$;

create function public.leave_league(p_code text) returns void language plpgsql security definer set search_path = public, pg_temp as $$
begin
  delete from public.league_members m using public.leagues l where l.id = m.league_id and l.code = p_code and m.user_id = public.uid();
  delete from public.leagues l where l.code = p_code and not exists (select 1 from public.league_members m where m.league_id = l.id);
end $$;

create function public.my_leagues() returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := public.zg_today(); ws date := public.week_start(d);
begin
  return coalesce((select jsonb_agg(jsonb_build_object('code', l.code, 'name', l.name, 'rows', (
      select jsonb_agg(x order by (x->>'week')::int desc, x->>'nick') from (
        select jsonb_build_object('nick', p.nick, 'klub', p.klub, 'me', p.id = u,
          'week', coalesce((select sum(score) from public.games g where g.user_id = p.id and g.done and g.day between ws and d), 0),
          'today', (select g.fields from public.games g where g.user_id = p.id and g.done and g.day = d)) x
        from public.league_members m join public.profiles p on p.id = m.user_id where m.league_id = l.id) q)) order by l.name)
    from public.leagues l join public.league_members me on me.league_id = l.id and me.user_id = u), '[]');
end $$;

-- navijačka ljestvica: prosjek bodova po odigranoj mreži ovaj tjedan, od pet igrača nadalje
create function public.club_board() returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare d date := public.zg_today(); ws date := public.week_start(d);
begin
  perform public.uid();
  return jsonb_build_object('players_today', (select count(*) from public.games where day = d and done),
    'clubs', coalesce((select jsonb_agg(x order by (x->>'avg')::numeric desc) from (
      select jsonb_build_object('klub', p.klub, 'avg', round(avg(g.score), 1), 'players', count(distinct p.id)) x
      from public.games g join public.profiles p on p.id = g.user_id where g.done and g.day between ws and d
      group by p.klub having count(distinct p.id) >= 5) q), '[]'));
end $$;

create function public.report(p_day int, p_cell int, p_player text) returns void language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid();
begin
  if p_day is null or p_day < 0 or p_day > public.zg_today() - date '2026-12-24' then raise exception 'krivi_dan'; end if;
  if (select count(*) from public.reports where user_id = u and created_at > now() - interval '1 day') >= 20 then raise exception 'previse_prijava'; end if;
  insert into public.reports (user_id, player, day, cell) values (u, p_player, date '2026-12-24' + p_day, p_cell) on conflict do nothing;
end $$;

create function public.delete_me() returns void language sql security definer set search_path = public, pg_temp as
$$ delete from auth.users where id = auth.uid() $$;

revoke execute on all functions in schema public from public, anon, authenticated;
grant execute on function public.my_state(), public.guess(int, int, text), public.give_up(int), public.save_profile(text, text),
  public.create_league(text), public.join_league(text), public.leave_league(text), public.my_leagues(), public.club_board(),
  public.report(int, int, text), public.delete_me() to authenticated;
