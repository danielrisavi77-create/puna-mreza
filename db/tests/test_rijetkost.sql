-- Na testnoj bazi s migracijama i seed.sql: psql -v ON_ERROR_STOP=1 -f db/tests/test_rijetkost.sql
begin;
do $$
declare
  d date := date '2099-12-24';
  dan int := d-date '2026-12-24';
  ja uuid := gen_random_uuid(); drugi uuid; zadnji uuid;
  a text; b text; c text; izlaz jsonb; udjeli jsonb;
begin
  if has_function_privilege('authenticated','public.rijetkost_dana(uuid,date)','execute')
    or has_function_privilege('authenticated','public.shares(uuid,date)','execute')
    or has_function_privilege('anon','public.dan_stat(int)','execute') then
    raise exception 'Pogrešne ovlasti';
  end if;
  select id into a from public.players order by id limit 1;
  select id into b from public.players order by id offset 1 limit 1;
  select id into c from public.players order by id offset 2 limit 1;
  insert into auth.users(id) values(ja);
  insert into public.games(user_id,day,fields,n) values(ja,d,2,2);
  insert into public.picks(day,cell,user_id,player) values(d,0,ja,a),(d,1,ja,b);
  perform set_config('request.jwt.claim.sub', ja::text, true);
  begin
    perform public.dan_stat(dan);
    raise exception 'Nedovršena partija dobila je rezultat';
  exception when raise_exception then
    if sqlerrm<>'igra_traje' then raise; end if;
  end;
  -- 19 tuđih završenih točnih odgovora i dva nezavršena.
  for i in 1..21 loop
    drugi := gen_random_uuid();
    if i=20 then zadnji := drugi; end if;
    insert into auth.users(id) values(drugi);
    insert into public.games(user_id,day,fields,n,done) values(drugi,d,2,2,i<=19);
    insert into public.picks(day,cell,user_id,player) values
      (d,0,drugi,case when i<=3 or i=21 then a else b end),(d,1,drugi,c);
  end loop;
  insert into public.games(user_id,day,fields,n,done) values(drugi,d-1,1,1,true);
  insert into public.picks(day,cell,user_id,player) values(d-1,0,drugi,a);
  update public.games set done=true where day=d and user_id=ja;
  izlaz := public.dan_stat(dan);
  if izlaz#>'{rijetkost,0}' is distinct from '{"n":19,"isti":null,"postotak":null}'::jsonb
    or izlaz#>'{polja,0,top}' is distinct from '[]'::jsonb
    or public.shares(ja,d) is distinct from '{}'::jsonb then raise exception 'Mali uzorak %',izlaz; end if;
  update public.games set done=true where day=d and user_id=zadnji;
  if public.shares(drugi,d) is distinct from '{}'::jsonb then raise exception 'Rano otkrivanje'; end if;
  izlaz := public.poziv('dan_stat',jsonb_build_object('p_day',dan),ja,null,false,false)->'data';
  if izlaz#>'{rijetkost,0}' is distinct from '{"n":20,"isti":3,"postotak":15}'::jsonb
    or izlaz#>'{rijetkost,1}' is distinct from '{"n":20,"isti":0,"postotak":0}'::jsonb
    or izlaz#>'{rijetkost,2}' is distinct from 'null'::jsonb
    or izlaz#>'{polja,0,top,0}' is distinct from jsonb_build_array(b,17)
    or izlaz#>>'{hist,2}' is distinct from '20'
    or izlaz->>'n' is distinct from '20' or izlaz->>'prag' is distinct from '20'
    or jsonb_array_length(izlaz->'rijetkost')<>9 then raise exception 'Prag ili skup %',izlaz; end if;
  udjeli := public.game_json(ja,d)->'shares';
  if udjeli is distinct from '{"0":{"n":20,"pct":15},"1":{"n":20,"pct":0}}'::jsonb then
    raise exception 'Stari klijent %',udjeli;
  end if;
  update public.games set done=true where day=d and user_id=drugi;
  if public.dan_stat(dan)#>'{rijetkost,0}' is distinct from '{"n":21,"isti":4,"postotak":19.05}'::jsonb
    then raise exception 'Ponovni izračun i zaokruživanje'; end if;
end $$;
rollback;
