-- Osvoji Hrvatsku: navijači znanjem osvajaju 21 županiju. Poziv ide kroz postojeće funkcije (run_lov s kodom 950 i 10000+, run_guess s poljem -1, utrka), pa API ostaje isti.
create table public.karta (zup int not null check (zup between 1 and 21), klub int not null, b int not null check (b >= 0), primary key (zup, klub));  -- klub -1 je slobodna županija
create table public.karta_zup (zup int primary key check (zup between 1 and 21), drzi int not null default -1, od timestamptz not null default now());
create table public.karta_dan (jedan boolean primary key default true check (jedan), dan date not null);
create table public.karta_navijaci (user_id uuid primary key references auth.users on delete cascade, klub int not null, od date not null);
create table public.karta_napadi (id bigint generated always as identity primary key, user_id uuid not null references auth.users on delete cascade, zup int not null, klub int not null, dan date not null, bitka boolean not null,
  tocno boolean[] not null, at timestamptz not null default clock_timestamp(), kraj timestamptz, bod int, uk int, pog int);
create index karta_napadi_user on public.karta_napadi (user_id, dan); create index karta_napadi_kraj on public.karta_napadi (kraj desc) where bod > 0;
create table public.karta_povijest (id bigint generated always as identity primary key, zup int not null, klub int not null, prije int not null, at timestamptz not null default now());
insert into public.karta_zup (zup) select generate_series(1, 21); insert into public.karta select generate_series(1, 21), -1, 10;
do $$ declare t text; begin foreach t in array array['karta', 'karta_zup', 'karta_dan', 'karta_navijaci', 'karta_napadi', 'karta_povijest'] loop
  execute format('alter table public.%I enable row level security', t); execute format('revoke all on public.%I from public, anon, authenticated', t); end loop; end $$;

create function public.karta_klubovi() returns int[] language sql immutable as $$ select array[0, 1, 2, 3, 16, 17, 18, 23, 28, 64] $$;
-- večernja bitka: svaki dan druga županija, od 21:00 do 21:05 po Zagrebu
create function public.karta_bitka() returns jsonb language sql stable set search_path = public, pg_temp as $$
  with s as (select clock_timestamp() at time zone 'Europe/Zagreb' t), d as (select t, case when t::time >= '21:05' then t::date + 1 else t::date end d from s)
  select jsonb_build_object('zup', 1 + ((d - date '2027-01-01') * 8) % 21, 'za', greatest(0, extract(epoch from d + time '21:00' - t))::int, 'do', case when t::time >= '21:00' and t::time < '21:05' then extract(epoch from d + time '21:05' - t)::int else 0 end) from d $$;
create function public.karta_stanje(u uuid) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object(
    'zup', (select jsonb_agg(jsonb_build_object('z', z.zup, 'd', z.drzi, 'b', (select jsonb_object_agg(k.klub, k.b) from public.karta k where k.zup = z.zup and (k.b > 0 or k.klub = z.drzi))) order by z.zup) from public.karta_zup z),
    'zadnji', coalesce((select jsonb_agg(to_jsonb(q) order by q.id desc) from (select n.id, n.zup z, n.klub k, n.bod b, case when coalesce(r.hidden, false) then null else p.nick end n from public.karta_napadi n
        left join public.profiles p on p.id = n.user_id left join public.race r on r.user_id = n.user_id where n.bod > 0 and n.kraj > now() - interval '2 days' order by n.kraj desc limit 12) q), '[]'),
    'povijest', coalesce((select jsonb_agg(jsonb_build_array(zup, klub, prije, (at at time zone 'Europe/Zagreb')::date) order by id) from public.karta_povijest where at > now() - interval '14 days'), '[]'),
    'bitka', public.karta_bitka(),
    'ja', (select jsonb_build_object('klub', klub, 'mijenja', od + 7) from public.karta_navijaci where user_id = u),
    'ostalo', greatest(0, 5 - (select count(*) from public.karta_napadi where user_id = u and dan = public.zg_today() and not bitka))) $$;

create function public.karta_napad(u uuid, p_klub int, p_zup int) returns jsonb language plpgsql set search_path = public, pg_temp as $$
declare d date := public.zg_today(); z date; nv public.karta_navijaci; bi jsonb := public.karta_bitka(); uboj boolean; h text; pit jsonb; x bigint;
begin
  if p_klub <> all (public.karta_klubovi()) or p_zup not between 1 and 21 then raise exception 'los_zahtjev'; end if;
  perform pg_advisory_xact_lock(hashtext('karta' || u));
  -- preko noći svi bodovi izblijede za desetinu, da stara osvajanja ne stoje zauvijek
  perform pg_advisory_xact_lock(hashtext('karta_dan')); select dan into z from public.karta_dan;
  if z is null then insert into public.karta_dan (dan) values (d); elsif z < d then
    update public.karta set b = floor(b * power(0.9, least(d - z, 60))) where klub >= 0; update public.karta_dan set dan = d; delete from public.karta_napadi where at < now() - interval '30 days'; end if;
  select * into nv from public.karta_navijaci where user_id = u;
  if nv.user_id is null then insert into public.karta_navijaci values (u, p_klub, d);
  elsif nv.klub <> p_klub then if nv.od + 7 > d then raise exception 'vjeran_klubu'; end if; update public.karta_navijaci set klub = p_klub, od = d where user_id = u; end if;
  uboj := (bi ->> 'do')::int > 0 and (bi ->> 'zup')::int = p_zup;
  if not uboj and (select count(*) from public.karta_napadi where user_id = u and dan = d and not bitka) >= 5 then raise exception 'dosta_danas'; end if;
  if exists (select 1 from public.karta_napadi where user_id = u and at > clock_timestamp() - interval '5 seconds') then raise exception 'prebrzo'; end if;
  select ip_hash into h from auth.users where id = u;
  if h is not null and (select count(*) from public.karta_napadi n join auth.users a on a.id = n.user_id where a.ip_hash = h and n.dan = d) >= 200 then raise exception 'previse_zahtjeva'; end if;
  with g as (select i.name, i.klubovi, random() * case when p.fame >= 12 then 2 else 1 end w from public.sez_igraci i join public.players p on p.id = regexp_replace(i.id, '[|][0-9]+$', '') where p.fame >= 4 and i.klubovi && public.karta_klubovi() order by w desc limit 60),
    q as (select g.name, case when random() < .5 then (select k from unnest(g.klubovi) k where k = any (public.karta_klubovi()) limit 1)
      else (select k from unnest(public.karta_klubovi()) k where k <> all (g.klubovi) order by random() * case when k < 4 then 2 else 1 end desc, g.name limit 1) end k, g.klubovi from g)
    select jsonb_agg(jsonb_build_array(name, k, (k = any (klubovi))::int, (select c from unnest(klubovi) c where c = any (public.karta_klubovi()) limit 1))) into pit from q;
  insert into public.karta_napadi (user_id, zup, klub, dan, bitka, tocno) values (u, p_zup, p_klub, d, uboj, array(select (e ->> 2) = '1' from jsonb_array_elements(pit) with ordinality t(e, o) order by o)) returning id into x;
  return jsonb_build_object('id', x, 'pit', pit, 'bitka', uboj, 't', 45);
end $$;

-- odgovori stižu odjednom na kraju ("id:1011…"); baza sama broji bodove i pazi da ih nema više nego što je u tom vremenu moguće
create function public.karta_kraj(u uuid, p_odg text) returns jsonb language plpgsql set search_path = public, pg_temp as $$
declare x public.karta_napadi; o text; n int; niz int := 0; nb int := 0; np int := 0; s real; h int; uzeto boolean := false;
begin
  if p_odg !~ '^[0-9]{1,15}:[01]{0,60}$' then raise exception 'los_zahtjev'; end if;
  select * into x from public.karta_napadi where id = split_part(p_odg, ':', 1)::bigint and user_id = u for update;
  if x.id is null then raise exception 'los_zahtjev'; end if;
  if x.kraj is not null then return public.karta_stanje(u) || jsonb_build_object('bod', x.bod, 'uzeto', false); end if;
  o := split_part(p_odg, ':', 2); n := length(o); s := extract(epoch from clock_timestamp() - x.at);
  if s > 75 or n > cardinality(x.tocno) then o := ''; n := 0; end if;
  if n > least(s, 47) / 0.7 + 1 then raise exception 'prebrzo'; end if;
  for i in 1..n loop
    if (substr(o, i, 1) = '1') = x.tocno[i] then niz := niz + 1; np := np + 1; nb := nb + case when niz >= 4 then 2 else 1 end; else niz := 0; nb := greatest(0, nb - 1); end if;
  end loop;
  if x.bitka then nb := nb * 2; end if;
  update public.karta_napadi k set kraj = clock_timestamp(), bod = nb, uk = n, pog = np where id = x.id;
  if nb > 0 then
    perform pg_advisory_xact_lock(hashtext('karta_z' || x.zup));
    insert into public.karta as k values (x.zup, x.klub, nb) on conflict (zup, klub) do update set b = k.b + excluded.b;
    select drzi into h from public.karta_zup where zup = x.zup;
    if h <> x.klub and (select b from public.karta where zup = x.zup and klub = x.klub) > coalesce((select b from public.karta where zup = x.zup and klub = h), 0) then
      update public.karta_zup set drzi = x.klub, od = now() where zup = x.zup; insert into public.karta_povijest (zup, klub, prije) values (x.zup, x.klub, h); uzeto := true;
      delete from public.karta where zup = x.zup and klub = -1;
    end if;
  end if;
  return public.karta_stanje(u) || jsonb_build_object('bod', nb, 'uzeto', uzeto);
end $$;

alter function public.run_lov(int) rename to run_lov_serija;
create function public.run_lov(p_kod int) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if p_kod = 950 then return public.karta_stanje(public.uid()); end if;
  if p_kod between 10000 and 19999 then return public.karta_napad(public.uid(), (p_kod - 10000) / 100, p_kod % 100); end if;
  return public.run_lov_serija(p_kod);
end $$;
alter function public.run_guess(int, text) rename to run_guess_serija;
create function public.run_guess(p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
begin if p_cell = -1 then return public.karta_kraj(public.uid(), p_player); end if; return public.run_guess_serija(p_cell, p_player); end $$;
alter function public.utrka() rename to utrka_sezona;
create function public.utrka() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$ select public.utrka_sezona() || jsonb_build_object('karta', public.karta_stanje(auth.uid())) $$;
revoke execute on all functions in schema public from public, anon;
revoke execute on function public.karta_klubovi(), public.karta_bitka(), public.karta_stanje(uuid), public.karta_napad(uuid, int, int), public.karta_kraj(uuid, text), public.run_lov_serija(int), public.run_guess_serija(int, text), public.utrka_sezona() from authenticated;
grant execute on function public.run_lov(int), public.run_guess(int, text), public.utrka() to authenticated;
