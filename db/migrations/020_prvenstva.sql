-- Tjedan pripada mjesecu i sezoni u kojoj je njegov ponedjeljak.
-- CREATE OR REPLACE zadržava postojeće ovlasti funkcije.
create or replace function public.sez_ploca() returns jsonb language sql stable set search_path = public, pg_temp as $$
  with w as (
    select public.week_start(public.zg_today()) d,
      date_trunc('month', public.week_start(public.zg_today()))::date mj,
      make_date(extract(year from public.week_start(public.zg_today()))::int -
        case when extract(month from public.week_start(public.zg_today())) < 7 then 1 else 0 end, 7, 1) sez
  ), tab as materialized (select * from public.sez_tablica(null)),
  t as (select x.* from tab x, w where x.tj = w.d),
  s as (select x.* from tab x, w where x.tj < w.d and x.m = 1),
  periods as (
    select 'mjesecno'::text tip, 'trenutno'::text stanje, mj od, (mj + interval '1 month')::date do_d from w
    union all select 'mjesecno', 'proslo', (mj - interval '1 month')::date, mj from w
    union all select 'sezonsko', 'trenutno', sez, (sez + interval '1 year')::date from w
    union all select 'sezonsko', 'proslo', (sez - interval '1 year')::date, sez from w
  ), totals as (
    select p.tip, p.stanje, x.klub, sum(x.zbroj) z, count(*) tjedana
    from periods p join tab x on x.tj >= p.od and x.tj < p.do_d
    group by p.tip, p.stanje, x.klub
  ), ranked as (
    select *, rank() over (partition by tip, stanje order by z desc) m from totals
  ), boards as (
    select p.tip, p.stanje, jsonb_build_object('od', p.od, 'do', p.do_d,
      'klubovi', coalesce((select jsonb_agg(jsonb_build_object('m',r.m,'klub',r.klub,'z',r.z,'tjedana',r.tjedana) order by r.m,r.klub)
        from ranked r where r.tip=p.tip and r.stanje=p.stanje), '[]'::jsonb),
      'pobjednici', coalesce((select jsonb_agg(r.klub order by r.klub) from ranked r
        where r.tip=p.tip and r.stanje=p.stanje and r.m=1), '[]'::jsonb)) board
    from periods p
  )
  select jsonb_build_object('do', (select 7 - (public.zg_today() - d) from w),
    'klubovi', coalesce((select jsonb_agg(jsonb_build_object('m', m, 'klub', klub, 'z', zbroj, 'n', n, 'prvi', prvi, 'b', prvi_b) order by m, klub) from t), '[]'),
    'naslovi', coalesce((select jsonb_object_agg(klub, n) from (select klub, count(*) n from s group by klub) q), '{}'),
    'prosli', (select jsonb_build_object('klub', klub, 'z', zbroj) from s, w where s.tj = w.d - 7 order by klub limit 1),
    'ja', (select jsonb_build_object('best', n.best, 'provjera', n.sumnja is not null) from public.sez_naj n, w where n.user_id = auth.uid() and n.tj = w.d),
    'mjesecno', (select jsonb_object_agg(stanje, board) from boards where tip='mjesecno'),
    'sezonsko', (select jsonb_object_agg(stanje, board) from boards where tip='sezonsko')) $$;
