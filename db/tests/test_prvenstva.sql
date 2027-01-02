-- Pokreni na testnoj bazi nakon migracija, kao vlasnik baze.
begin;
do $$
declare
  a uuid := gen_random_uuid(); b uuid := gen_random_uuid();
  today date := public.week_start(public.zg_today());
  mj date := date_trunc('month', today)::date;
  pm date := (mj - interval '1 month')::date;
  pon date;
  sez date := make_date(extract(year from today)::int - case when extract(month from today)<7 then 1 else 0 end,7,1);
  ps date;
  x jsonb;
begin
  if has_function_privilege('authenticated','public.sez_ploca()','execute')
    or has_function_privilege('anon','public.sez_ploca()','execute') then
    raise exception 'Promijenjene ovlasti';
  end if;
  -- Izoliran test ljestvice, sve se vraća na kraju transakcije.
  delete from public.sez_naj;
  insert into auth.users(id) values(a),(b);
  insert into public.profiles(id,nick,klub) values
    (a,'Test'||substr(a::text,1,8),'dinamo'),(b,'Test'||substr(b::text,1,8),'hajduk');
  pon := public.week_start(pm + 6);
  ps := public.week_start((sez - interval '1 year')::date + 6);
  insert into public.sez_naj(user_id,tj,best) values
    (a,pon,10),(b,pon,10);
  if public.week_start(today) >= mj then
    insert into public.sez_naj(user_id,tj,best) values
      (a,public.week_start(today),5),(b,public.week_start(today),3);
  end if;
  insert into public.sez_naj(user_id,tj,best) values (a,ps,4),(b,ps,4)
    on conflict (user_id,tj) do nothing;
  x := public.sez_ploca();
  if x#>'{mjesecno,proslo,pobjednici}' is distinct from '["dinamo","hajduk"]'::jsonb
    or x#>>'{mjesecno,proslo,klubovi,0,m}' is distinct from '1'
    or x#>>'{mjesecno,proslo,klubovi,1,m}' is distinct from '1'
    or x#>>'{mjesecno,proslo,klubovi,0,z}' is distinct from '10' then
    raise exception 'Mjesečno izjednačenje %',x;
  end if;
  if x#>>'{sezonsko,trenutno,od}' is distinct from sez::text
    or x#>>'{sezonsko,proslo,od}' is distinct from (sez - interval '1 year')::date::text
    or x#>>'{mjesecno,trenutno,od}' is distinct from mj::text
    or x#>'{klubovi}' is null or x->'naslovi' is null then
    raise exception 'Granice ili stari API %',x;
  end if;
  if x#>'{sezonsko,proslo,pobjednici}' is distinct from '["dinamo","hajduk"]'::jsonb then
    raise exception 'Sezonsko izjednačenje %',x;
  end if;
  -- Tjedan koji prelazi granicu ulazi u razdoblje datuma ponedjeljka.
  if pon < pm or pon >= mj or ps < (sez - interval '1 year')::date or ps >= sez then
    raise exception 'Neispravne granice testnih tjedana';
  end if;
end $$;
rollback;
