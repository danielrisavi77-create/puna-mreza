-- Prijava Googleom (čuva se samo Googleova oznaka računa, ne ime ni e-mail) i brojanje posjeta bez kolačića.
create table public.prijave (sub text primary key, user_id uuid not null unique references auth.users(id) on delete cascade, at timestamptz not null default now());
create table public.posjeti (day date not null, trag text not null, izvor text not null default '', igrac boolean not null default false, at timestamptz not null default now(), primary key (day, trag));
alter table public.prijave enable row level security; alter table public.posjeti enable row level security;
revoke all on public.prijave, public.posjeti from public, anon, authenticated;

-- sve s jednog uređaja prelazi na račun; ista sličica broji se jednom
create function public.spoji_igrace(iz uuid, u uuid) returns void language plpgsql set search_path = public, pg_temp as $$
begin
  perform 1 from auth.users where id in (iz, u) order by id for update;
  insert into public.album as a (user_id, player, at, src) select u, player, at, src from public.album where user_id = iz
    on conflict (user_id, player) do update set src = excluded.src where a.src in ('plus', 'paket') and excluded.src not in ('plus', 'paket');
  insert into public.dnevno as d (user_id, day, ok, ne, ist, serije, novih, sek, sn, brzi) select u, day, ok, ne, ist, serije, 0, sek, sn, brzi from public.dnevno where user_id = iz
    on conflict (user_id, day) do update set ok = d.ok + excluded.ok, ne = d.ne + excluded.ne, ist = d.ist + excluded.ist, serije = d.serije + excluded.serije, sek = d.sek + excluded.sek, sn = d.sn + excluded.sn, brzi = least(d.brzi, excluded.brzi);
  insert into public.znanje as z (user_id, kod, ok, ne) select u, kod, ok, ne from public.znanje where user_id = iz on conflict (user_id, kod) do update set ok = z.ok + excluded.ok, ne = z.ne + excluded.ne;
  insert into public.dvoboji as x (user_id, w, d, l) select u, w, d, l from public.dvoboji where user_id = iz on conflict (user_id) do update set w = x.w + excluded.w, d = x.d + excluded.d, l = x.l + excluded.l;
  insert into public.nagrade_igraca select u, kod, paket, at from public.nagrade_igraca where user_id = iz on conflict do nothing;
  update public.picks p set user_id = u where user_id = iz and not exists (select 1 from public.games g where g.user_id = u and g.day = p.day);
  update public.games g set user_id = u where user_id = iz and not exists (select 1 from public.games h where h.user_id = u and h.day = g.day);
  update public.arhiva g set user_id = u where user_id = iz and not exists (select 1 from public.arhiva h where h.user_id = u and h.day = g.day);
  update public.runs set why = 'prekid' where user_id = iz and why is null; update public.runs set user_id = u where user_id = iz;
  update public.duels set a = u where a = iz and b is distinct from u; update public.duels set b = u where b = iz and a is distinct from u;
  update public.league_members m set user_id = u where user_id = iz and not exists (select 1 from public.league_members n where n.user_id = u and n.league_id = m.league_id);
  if not exists (select 1 from public.profiles where id = u) then update public.profiles set id = u where id = iz; end if;
  insert into public.plus as p select u, vrijedi, otkazan, kupac, pretplata from public.plus where user_id = iz
    on conflict (user_id) do update set vrijedi = excluded.vrijedi, otkazan = excluded.otkazan, kupac = excluded.kupac, pretplata = excluded.pretplata where excluded.vrijedi > p.vrijedi;
  insert into public.race as r (user_id, tries, best, t_sum, t_n, sumnja, hidden, last_at) select u, tries, best, t_sum, t_n, sumnja, hidden, last_at from public.race where user_id = iz
    on conflict (user_id) do update set tries = r.tries + excluded.tries, best = greatest(r.best, excluded.best), t_sum = r.t_sum + excluded.t_sum, t_n = r.t_n + excluded.t_n, sumnja = coalesce(r.sumnja, excluded.sumnja), hidden = r.hidden or excluded.hidden, last_at = greatest(r.last_at, excluded.last_at);
  update public.race set stickers = (select count(*) from public.album where user_id = u and src not in ('plus', 'paket')) where user_id = u;
  update public.race set done_at = coalesce(done_at, now()) where user_id = u and stickers >= (select total from public.album_info);
  delete from auth.users where id = iz;
end $$;
-- zove samo API, nakon što provjeri Googleov potpis
create function public.google_prijava(p_sub text, p_uid uuid) returns text language plpgsql security definer set search_path = public, pg_temp as $$
declare t uuid; d uuid;
begin
  perform pg_advisory_xact_lock(hashtext(p_sub));
  select user_id into t from public.prijave where sub = p_sub;
  select id into d from auth.users where id = p_uid;
  if d is not null and d is distinct from t and exists (select 1 from public.prijave where user_id = d) then d := null; end if;  -- uređaj pripada drugom računu, ne diramo ga
  if t is null then
    t := d; if t is null then insert into auth.users default values returning id into t; end if;
    insert into public.prijave (sub, user_id) values (p_sub, t);
  elsif d is not null and d <> t then perform public.spoji_igrace(d, t); end if;
  return t::text;
end $$;
create function public.prijavljen() returns boolean language sql stable security definer set search_path = public, pg_temp as $$ select exists (select 1 from public.prijave where user_id = auth.uid()) $$;

create function public.posjet_upisi(p_trag text, p_izvor text, p_igrac boolean) returns text language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if (select count(*) from public.posjeti where day = public.zg_today()) > 200000 then return 'puno'; end if;
  insert into public.posjeti as p (day, trag, izvor, igrac) values (public.zg_today(), p_trag, left(p_izvor, 60), p_igrac) on conflict (day, trag) do update set igrac = p.igrac or excluded.igrac;
  return 'ok';
end $$;
create function public.pregled() returns text language sql stable security definer set search_path = public, pg_temp as $$
  with t as (select public.zg_today() d), ak as materialized (select user_id, day from public.dnevno where ok + ne + ist > 0),
    prvi as materialized (select user_id, min(day) p from ak group by 1),
    dani as (select g::date d from t, generate_series(t.d - 29, t.d, interval '1 day') g),
    r30 as materialized (select * from public.runs where why is not null and why <> 'prekid' and created_at > now() - interval '30 days')
  select jsonb_build_object(
    'dani', (select jsonb_agg(jsonb_build_array(to_char(d, 'FMDD. FMMM.'), (select count(*) from public.posjeti where day = d), (select count(*) from ak where day = d), (select count(*) from prvi where p = d),
      (select coalesce(sum(serije), 0) from public.dnevno where day = d)) order by d) from dani),
    'ukupno', (select jsonb_build_object('igraci', (select count(*) from prvi), 'nadimci', (select count(*) from public.profiles), 'prijave', (select count(*) from public.prijave), 'plus', (select count(*) from public.plus where vrijedi > now()), 'slicice', (select count(*) from public.album), 'lige', (select count(*) from public.leagues))),
    'povratak', (select jsonb_agg(jsonb_build_array(n, (select count(*) from prvi, t where p <= t.d - n), (select count(*) from prvi x, t where p <= t.d - n and exists (select 1 from ak a where a.user_id = x.user_id and a.day = x.p + n))) order by n) from unnest(array[1, 3, 7, 14, 30]) n),
    'lijevak', (select jsonb_build_array((select count(*) from public.posjeti where day > t.d - 30), (select count(distinct user_id) from ak where day > t.d - 30), (select count(distinct user_id) from r30 where hits >= 3), (select count(distinct user_id) from r30 where lvl > 1),
      (select count(*) from (select user_id from ak where day > t.d - 30 group by 1 having count(*) > 1) q)) from t),
    'izvori', (select coalesce(jsonb_agg(jsonb_build_array(i, n) order by n desc), '[]') from (select coalesce(nullif(izvor, ''), 'izravno') i, count(*) n from public.posjeti, t where day > t.d - 30 group by 1 order by 2 desc limit 8) q),
    'modovi', (select jsonb_build_array((select count(*) from r30 where lov is null), (select count(*) from r30 where lov is not null), (select count(*) from public.games g, t where g.day > t.d - 30 and n > 0), (select count(*) from public.duels where state = 'gotovo'))),
    'serija', (select jsonb_build_object('n', count(*), 'prosjek', round(avg(hits), 1), 'nula', count(*) filter (where hits = 0), 'vrijeme', count(*) filter (where why = 'vrijeme'), 'promasaj', count(*) filter (where why = 'promasaj'), 'odustao', count(*) filter (where why = 'kraj')) from r30),
    'fali', (select coalesce(jsonb_agg(jsonb_build_array(name, n) order by n desc), '[]') from (select min(name) name, count(distinct user_id) n from public.missing_players group by key order by 2 desc limit 10) q))::text $$;

revoke execute on all functions in schema public from public, anon;
revoke execute on function public.spoji_igrace(uuid, uuid), public.google_prijava(text, uuid), public.posjet_upisi(text, text, boolean), public.pregled() from authenticated;
grant execute on function public.prijavljen() to authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'neondb_owner') then
    grant execute on function public.google_prijava(text, uuid), public.posjet_upisi(text, text, boolean), public.pregled() to neondb_owner;
  end if;
end $$;
