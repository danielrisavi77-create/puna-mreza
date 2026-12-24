-- Svi hrvatski klubovi u redovima i u albumu. Šifre od 64 naviše su manji klubovi i u masci stoje na bitu (šifra - 32).
alter table public.players alter column mask type bigint;
create table public.klubovi (c int primary key, name text not null, razina int not null);  -- puni je seed.sql iz alati/klubovi.json
alter table public.klubovi enable row level security; revoke all on public.klubovi from public, anon, authenticated;
drop function public.meets(int, int, int); drop function public.lack(int, int, int, int); drop function public.unsure(int, int, int, int);
create function public.meets(m bigint, y int, c int) returns boolean language sql immutable as
$$ select case when c < 32 then (m >> c) & 1 = 1 when c >= 64 then (m >> (c - 32)) & 1 = 1 else public.decade(y) = c end $$;
create function public.lack(m bigint, y int, r int, c int) returns int[] language sql immutable as
$$ select array(select x from unnest(array[r, c]) x where not public.meets(m, y, x)) $$;
create function public.unsure(m bigint, y int, r int, c int) returns boolean language sql immutable as $$
  select ((m & 2048) <> 0 and public.meets(m | 16, y, r) and public.meets(m | 16, y, c))
    or ((m & 4194304) <> 0 and public.meets(m, y, r)) or (y = 0 and c between 32 and 39 and public.meets(m, y, r)) $$;
create function public.clubs(m bigint) returns int[] language sql stable set search_path = public, pg_temp as
$$ select coalesce(array_agg(k.c order by k.c), '{}') from public.klubovi k where public.meets(m, 0, k.c) $$;
create or replace function public.info(ids text[]) returns jsonb language sql stable set search_path = public, pg_temp as
$$ select coalesce(jsonb_object_agg(id, jsonb_build_array(public.clubs(mask), public.tier(fame))), '{}') from public.players where id = any (ids) $$;
create or replace function public.my_album() returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  select coalesce(jsonb_agg(jsonb_build_array(a.player, public.clubs(p.mask), public.tier(p.fame)) order by a.at), '[]')
  from public.album a join public.players p on p.id = a.player where a.user_id = public.uid() $$;
create or replace function public.stick(u uuid, p text, s text) returns void language plpgsql set search_path = public, pg_temp as $$
begin
  if (select cardinality(public.clubs(mask)) from public.players where id = p) = 0 then return; end if;
  insert into public.album (user_id, player, src) values (u, p, s) on conflict do nothing;
  if found then update public.race set stickers = stickers + 1, last_at = now(),
    done_at = case when stickers + 1 >= (select total from public.album_info) then coalesce(done_at, now()) end where user_id = u; end if;
end $$;

-- redovi: na početku više velikih klubova, kasnije više manjih; mrežu tražimo dok svih devet polja nema dovoljno odgovora
create or replace function public.run_grid(l int, out r int[], out c int[]) language plpgsql set search_path = public, pg_temp as $$
declare k int; big int := case when l = 1 then 2 else 1 end; mid int := case when l = 2 then 2 else 1 end;
begin
  for t in 1..240 loop
    k := least(4, l + t / 60);
    r := array(select x from (
      (select kl.c x, 1 o from public.klubovi kl where razina = 1 order by random() limit big) union all
      (select kl.c, 2 from public.klubovi kl where razina = 2 order by random() limit mid) union all
      (select kl.c, 3 from public.klubovi kl where razina > 1 order by random() limit 3 - big - mid)) q group by x order by min(o), x);
    continue when cardinality(r) < 3;
    c := array(select q.c from (
      select p.c, p.kind, row_number() over (partition by p.kind order by random()) z from public.pairs p
      where p.r = any (run_grid.r) and p.c <> all (run_grid.r) and p.easy >= case k when 1 then 8 when 2 then 4 when 3 then 1 else 0 end
        and (p.kind <> 'v' or p.c in (select kl.c from public.klubovi kl where razina <= case when k < 4 then 2 else 3 end))
      group by p.c, p.kind having count(*) = 3) q
      where q.z <= case q.kind when 'd' then case when k < 3 then 1 else 2 end when 'h' then 1 when 'r' then 1 else 2 end order by random() limit 3);
    exit when cardinality(c) = 3;
  end loop;
  if cardinality(c) < 3 then r := '{0,1,2}'; c := '{4,5,6}'; end if;
end $$;
create or replace function public.guess(p_day int, p_cell int, p_player text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d date := public.zg_today(); g public.games; gr public.grids; pl public.players; ra int; cb int; v text; hit boolean;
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
  ra := gr.r[p_cell / 3 + 1]; cb := gr.c[p_cell % 3 + 1];
  hit := public.meets(pl.mask, pl.born, ra) and public.meets(pl.mask, pl.born, cb);
  if hit then
    g.f[p_cell + 1] := p_player; g.fields := g.fields + 1; g.n := g.n + 1; v := 'gol';
    insert into public.picks (day, cell, user_id, player) values (d, p_cell, u, p_player);
  elsif public.unsure(pl.mask, pl.born, ra, cb) then v := 'nesigurno';
  else g.n := g.n + 1; v := 'promasaj'; end if;
  g.done := g.fields = 9 or g.n >= 12;
  g.score := g.fields * 10 + case when g.fields = 9 then (12 - g.n) * 5 else 0 end;
  update public.games set f = g.f, n = g.n, fields = g.fields, done = g.done, score = g.score where user_id = u and day = d;
  return public.game_json(u, d) || jsonb_build_object('result', v, 'streak', public.streak(u), 'lack', case when v = 'promasaj' then public.lack(pl.mask, pl.born, gr.r[p_cell / 3 + 1], gr.c[p_cell % 3 + 1]) end);
end $$;
create or replace function public.duel_move(p_code text, p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; me int; pl public.players; old int; ra int; cb int; res text := 'promasaj';
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found then raise exception 'nema_dvoboja'; end if;
  me := case when u = d.a and d.kind = 'duo' then d.turn when u = d.a then 1 when u = d.b then 2 end;
  if me is null then raise exception 'dvoboj_pun'; end if;
  if d.state <> 'igra' then raise exception 'igra_gotova'; end if;
  if d.turn <> me or now() > d.until + interval '2 seconds' then raise exception 'nisi_na_redu'; end if;
  if p_player is null then d := public.duel_skip(d, 'preskok'); return public.duel_view(d, u); end if;
  if p_cell is null or p_cell not between 0 and 8 then raise exception 'krivo_polje'; end if;
  select * into pl from public.players where id = p_player; if not found then raise exception 'nepoznat_igrac'; end if;
  if p_player = any (array_remove(d.f, null)) then raise exception 'vec_u_mrezi'; end if;
  if d.o[p_cell + 1] = me then raise exception 'polje_puno'; end if;
  if d.o[p_cell + 1] <> 0 then
    select public.tier(fame) into old from public.players where id = d.f[p_cell + 1];
    if old >= 3 then raise exception 'zlatna'; end if;
    if public.tier(pl.fame) <= old then raise exception 'nije_rjeda'; end if;
  end if;
  ra := d.r[p_cell / 3 + 1]; cb := d.c[p_cell % 3 + 1];
  if public.meets(pl.mask, pl.born, ra) and public.meets(pl.mask, pl.born, cb) then d.f[p_cell + 1] := p_player; d.o[p_cell + 1] := me; res := 'gol';
  elsif public.unsure(pl.mask, pl.born, ra, cb) then raise exception 'nesigurno'; end if;
  if d.kind <> 'duo' then perform public.tried(u, 1); if res = 'gol' then perform public.stick(u, p_player, 'dvoboj'); end if; end if;
  if me = 1 then d.sa := 0; else d.sb := 0; end if;
  d.last := jsonb_build_object('who', me, 'res', res, 'cell', p_cell, 'player', p_player);
  d := public.duel_end(d); return public.duel_view(d, u);
end $$;

revoke execute on function public.meets(bigint, int, int), public.lack(bigint, int, int, int), public.unsure(bigint, int, int, int), public.clubs(bigint) from public, anon, authenticated;

-- navijati se može za svaki klub: stara četiri imena, 'ostali' ili 'k' i šifra kluba
alter table public.profiles drop constraint profiles_klub_check, add constraint profiles_klub_check check (klub in ('hajduk','dinamo','rijeka','osijek','ostali') or klub ~ '^k[0-9]{2}$');
