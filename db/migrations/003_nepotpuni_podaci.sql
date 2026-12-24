-- Igrač s nepotpunom karijerom (oznaka 22): ako odgovara klub iz retka, promašaj ne troši pokušaj.
create or replace function public.guess(p_day int, p_cell int, p_player text) returns jsonb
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
  elsif ((pl.mask & 2048) <> 0 and ((pl.mask | 16) & need) = need)
     or ((pl.mask & 4194304) <> 0 and (pl.mask & (1 << gr.r[p_cell / 3 + 1])) <> 0) then v := 'nesigurno';
  else g.n := g.n + 1; v := 'promasaj'; end if;
  g.done := g.fields = 9 or g.n >= 12;
  g.score := g.fields * 10 + case when g.fields = 9 then (12 - g.n) * 5 else 0 end;
  update public.games set f = g.f, n = g.n, fields = g.fields, done = g.done, score = g.score where user_id = u and day = d;
  return public.game_json(u, d) || jsonb_build_object('result', v, 'streak', public.streak(u));
end $$;
