-- Raskid ugovora u prvih 14 dana (Zakon o zaštiti potrošača, čl. 81.a). Izjava ostaje zapisana i nakon brisanja albuma, jer je dokaz o povratu novca.
create table public.pretplate (pretplata text primary key, od timestamptz not null);
create table public.raskidi (pretplata text primary key, user_id uuid references auth.users(id) on delete set null, kupac text, ime text not null, kupnja text not null, email text not null,
  at timestamptz not null default now(), otkazano boolean not null default false, poslano boolean not null default false, vraceno timestamptz);
alter table public.pretplate enable row level security; alter table public.raskidi enable row level security;
revoke all on public.pretplate, public.raskidi from public, anon, authenticated;

create function public.plus_od(p_pretplata text, p_od timestamptz) returns text language sql security definer set search_path = public, pg_temp as
$$ insert into public.pretplate values (p_pretplata, p_od) on conflict do nothing; select 'ok'::text $$;
-- 14 dana bez dana kupnje, uz tri dana rezerve jer se rok koji istječe na neradni dan produljuje
create function public.raskid_rok(od timestamptz) returns boolean language sql stable set search_path = public, pg_temp as
$$ select now() < (((od at time zone 'Europe/Zagreb')::date + 18)::timestamp at time zone 'Europe/Zagreb') $$;
create or replace function public.plus_stanje() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  select jsonb_build_object('on', p.plus, 'besplatno', p.besplatno, 'danas', case when auth.uid() is null then 0 else public.danas_serija(auth.uid()) end,
    'ima', x.vrijedi is not null and x.vrijedi > now(), 'do', x.vrijedi, 'otkazan', coalesce(x.otkazan, false),
    'raskid', coalesce(public.raskid_rok(t.od), false) and r.pretplata is null, 'raskinut', r.at)
  from public.postavke p left join public.plus x on x.user_id = auth.uid() left join public.pretplate t on t.pretplata = x.pretplata left join public.raskidi r on r.pretplata = x.pretplata $$;
-- ponovljena izjava vraća prvu, pa se vrijeme raskida ne mijenja
create function public.raskid_upisi(p_uid uuid, p_ime text, p_kupnja text, p_email text) returns text language plpgsql security definer set search_path = public, pg_temp as $$
declare x public.plus; r public.raskidi;
begin
  select * into x from public.plus where user_id = p_uid;
  if x.pretplata is null then raise exception 'nema_pretplate'; end if;
  if not exists (select 1 from public.raskidi where pretplata = x.pretplata) and not coalesce((select public.raskid_rok(od) from public.pretplate where pretplata = x.pretplata), false) then raise exception 'rok_raskida'; end if;
  insert into public.raskidi (pretplata, user_id, kupac, ime, kupnja, email) values (x.pretplata, p_uid, x.kupac, p_ime, p_kupnja, p_email) on conflict do nothing;
  select * into r from public.raskidi where pretplata = x.pretplata;
  return jsonb_build_object('pretplata', r.pretplata, 'kupac', r.kupac, 'ime', r.ime, 'kupnja', r.kupnja, 'email', r.email, 'otkazano', r.otkazano, 'poslano', r.poslano,
    'at', to_char(r.at at time zone 'Europe/Zagreb', 'DD.MM.YYYY. "u" HH24:MI:SS'))::text;
end $$;
create function public.raskid_stanje(p_pretplata text, p_otkazano boolean, p_poslano boolean) returns text language plpgsql security definer set search_path = public, pg_temp as $$
begin
  update public.raskidi set otkazano = otkazano or p_otkazano, poslano = poslano or p_poslano where pretplata = p_pretplata;
  if p_otkazano then update public.plus set vrijedi = least(vrijedi, now()), otkazan = true where pretplata = p_pretplata; end if;
  return 'ok';
end $$;
-- za vlasnika: kome još treba vratiti novac
create function public.raskidi_popis() returns text language sql stable security definer set search_path = public, pg_temp as $$
  select coalesce(jsonb_agg(jsonb_build_array(ime, email, pretplata, to_char(at at time zone 'Europe/Zagreb', 'DD.MM.YYYY.'), to_char((at at time zone 'Europe/Zagreb')::date + 14, 'DD.MM.YYYY.'), otkazano, poslano) order by at), '[]')::text from public.raskidi where vraceno is null $$;

revoke execute on all functions in schema public from public, anon;
revoke execute on function public.plus_od(text, timestamptz), public.raskid_rok(timestamptz), public.raskid_upisi(uuid, text, text, text), public.raskid_stanje(text, boolean, boolean), public.raskidi_popis() from authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'neondb_owner') then
    grant execute on function public.plus_od(text, timestamptz), public.raskid_upisi(uuid, text, text, text), public.raskid_stanje(text, boolean, boolean), public.raskidi_popis() to neondb_owner;
  end if;
end $$;
