-- Podaci se čuvaju onoliko koliko piše na stranici Privatnost: posjeti 90 dana, sažetak IP adrese i tijek serije 30 dana.
create or replace function public.posjet_upisi(p_trag text, p_izvor text, p_igrac boolean) returns text language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if random() < .02 then
    delete from public.posjeti where day < public.zg_today() - 90;
    update auth.users set ip_hash = null where ip_hash is not null and created_at < now() - interval '30 days';
    delete from public.runs where created_at < now() - interval '30 days';
    delete from public.duels where created_at < now() - interval '3 days';
  end if;
  if (select count(*) from public.posjeti where day = public.zg_today()) > 200000 then return 'puno'; end if;
  insert into public.posjeti as p (day, trag, izvor, igrac) values (public.zg_today(), p_trag, left(p_izvor, 60), p_igrac) on conflict (day, trag) do update set igrac = p.igrac or excluded.igrac;
  return 'ok';
end $$;
revoke execute on function public.posjet_upisi(text, text, boolean) from public, anon, authenticated;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'neondb_owner') then grant execute on function public.posjet_upisi(text, text, boolean) to neondb_owner; end if;
end $$;
