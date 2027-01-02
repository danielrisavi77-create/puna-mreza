-- Jedinica usporedbe je drugo završeno dnevno polje s točnim odgovorom.
-- Ključ picks(day, cell, user_id) sprječava višestruko brojanje jedne osobe.
-- Rezultat se osvježava čitanjem, bez novih osobnih podataka i bez utjecaja na bodove.
create function public.rijetkost_dana(p_user uuid, d date)
returns jsonb language plpgsql stable set search_path = public, pg_temp as $$
declare prag constant int := 20; rezultat jsonb;
begin
  if not exists (select from public.games where day=d and user_id=p_user and done) then
    return null;
  end if;
  with odgovori as (
    select p.cell, p.player, count(*) as broj, bool_or(p.user_id=p_user) as moj
    from public.picks p join public.games g using (day,user_id)
    where p.day=d and g.done
    group by p.cell,p.player
  ), poredak as (
    select *, row_number() over (partition by cell order by broj desc, player) as red
    from odgovori
  ), polja as (
    select i, coalesce(sum(broj),0)::int as svi,
      max(broj) filter (where moj) as mojih,
      jsonb_agg(jsonb_build_array(player,broj) order by red) filter (where red<=3) as vrh
    from generate_series(0,8) i left join poredak on cell=i group by i
  ), uzorak as (
    select *, svi - (mojih is not null)::int as n, mojih - 1 as isti from polja
  )
  select jsonb_build_object(
    'prag', prag,
    'rijetkost', jsonb_agg(case when mojih is not null then jsonb_build_object(
      'n', n, 'isti', case when n>=prag then isti end,
      'postotak', case when n>=prag then round(100.0*isti/n,2) end) end order by i),
    -- Sačuvaj postojeću statistiku i ne otkrivaj tuđe odgovore iz malih skupina.
    'polja', jsonb_agg(jsonb_build_object('n', svi, 'top',
      case when n>=prag or (n=0 and mojih is not null) then vrh else '[]'::jsonb end) order by i)
  ) into rezultat from uzorak;
  return rezultat;
end $$;
revoke execute on function public.rijetkost_dana(uuid,date) from public, anon, authenticated;

-- Stari klijenti čitaju shares iz game_json(). Prije završetka ne šalji udjele ni njima.
create or replace function public.shares(p_user uuid, d date)
returns jsonb language sql stable set search_path = public, pg_temp as $$
  select coalesce(jsonb_object_agg((i-1)::text,
    jsonb_build_object('n', x->'n', 'pct', x->'postotak')), '{}'::jsonb)
  from jsonb_array_elements(public.rijetkost_dana(p_user,d)->'rijetkost') with ordinality as a(x,i)
  where x->>'postotak' is not null
$$;
revoke execute on function public.shares(uuid,date) from public, anon, authenticated;

create or replace function public.dan_stat(p_day int)
returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := date '2026-12-24' + p_day; me public.games; podaci jsonb;
begin
  select * into me from public.games where user_id=u and day=d and done;
  if not found then raise exception 'igra_traje'; end if;
  select jsonb_build_object(
    'n', count(*) filter (where user_id<>u), 'moj', me.fields, 'prosjek', round(avg(fields),1),
    'pune', count(*) filter (where fields=9),
    'manje', count(*) filter (where user_id<>u and score<me.score),
    'isto', count(*) filter (where user_id<>u and score=me.score),
    'hist', (select jsonb_agg(coalesce(h.c,0) order by k) from generate_series(0,9) k
      left join (select fields, count(*) as c from public.games
        where day=d and done and user_id<>u group by fields) h on h.fields=k)
  ) into podaci from public.games where day=d and done;
  return podaci || public.rijetkost_dana(u,d);
end $$;
revoke execute on function public.dan_stat(int) from public, anon;
grant execute on function public.dan_stat(int) to authenticated;
