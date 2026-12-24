-- Serija ima tri života: promašaj ili istek vremena uzima jedan, puna mreža vraća jedan (najviše tri).
alter table public.runs add column zivoti int not null default 3 check (zivoti between 0 and 3);
create or replace function public.run_view(x public.runs) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('r', x.r, 'c', x.c, 'f', x.f, 'lvl', x.lvl, 'used', x.used, 'hits', x.hits, 'why', x.why, 'zivoti', x.zivoti, 'info', public.info(x.used),
    'best', (select best from public.race where user_id = x.user_id), 'left', greatest(0, extract(epoch from x.until - clock_timestamp()))) $$;
create or replace function public.run_active(u uuid) returns public.runs language plpgsql set search_path = public, pg_temp as $$
declare x public.runs; k real;
begin
  select * into x from public.runs where user_id = u and why is null for update;
  k := extract(epoch from clock_timestamp() - x.until) - 2;               -- dvije sekunde za sporu mrežu
  if found and k > 0 then                                                 -- svakih idućih 25 sekundi bez odgovora je još jedan život
    x.zivoti := greatest(0, x.zivoti - 1 - floor(least(k, 1000) / 25)::int); x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
    update public.runs set zivoti = x.zivoti, at = x.at, until = x.until where id = x.id;
    if x.zivoti < 1 then x := public.run_over(x, 'vrijeme'); end if;
  end if;
  return x;
end $$;
create or replace function public.run_guess(p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); x public.runs; pl public.players; a int; b int; s real; g record; res text := 'gol'; z int;
begin
  perform 1 from public.race where user_id = u for update;
  select zivoti into z from public.runs where user_id = u and why is null;
  x := public.run_active(u);
  if x.id is null then raise exception 'nema_serije'; end if;
  if x.why is not null or x.zivoti < z then return public.run_view(x) || '{"result":"vrijeme"}'; end if;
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
    perform public.tried(u, 1); x.zivoti := x.zivoti - 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
    update public.runs set zivoti = x.zivoti, at = x.at, until = x.until where id = x.id;
    if x.zivoti < 1 then x := public.run_over(x, 'promasaj'); end if;
    -- rješenje polja tek na kraju, jer polje do tada ostaje otvoreno
    return public.run_view(x) || jsonb_build_object('result', 'promasaj', 'lack', public.lack(pl.mask, pl.born, a, b), 'cell', p_cell, 'sol', case when x.why is not null then public.sol(a, b) end);
  end if;
  perform public.tried(u, 1); perform public.stick(u, p_player, 'serija');
  x.f[p_cell + 1] := p_player; x.used := x.used || p_player; x.t := x.t || s; x.hits := x.hits + 1; x.at := clock_timestamp(); x.until := x.at + interval '25 seconds';
  if array_position(x.f, null) is null then
    x.lvl := x.lvl + 1; g := public.run_grid(x.lvl); x.r := g.r; x.c := g.c; x.f := array_fill(null::text, array[9]); x.until := x.at + interval '30 seconds'; res := 'puna';
    x.zivoti := least(3, x.zivoti + 1);
  end if;
  update public.runs set r = x.r, c = x.c, f = x.f, used = x.used, t = x.t, hits = x.hits, lvl = x.lvl, at = x.at, until = x.until, zivoti = x.zivoti where id = x.id;
  update public.race set best = greatest(best, x.hits), t_sum = t_sum + s, t_n = t_n + 1,
    sumnja = coalesce(sumnja, case when t_n >= 60 and (t_sum + s) / (t_n + 1) < 3 then 'prebrzi odgovori' when x.hits >= 300 then 'preduga serija' end) where user_id = u;
  return public.run_view(x) || jsonb_build_object('result', res);
end $$;
