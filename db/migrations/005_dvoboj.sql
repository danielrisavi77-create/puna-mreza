-- Dvoboj preko linka: tri sličice u nizu. Rjeđom sličicom prelijepiš protivnikovu.
alter table public.players add column fame int not null default 0;   -- poznatost, vidi alati/seed.py
create function public.tier(f int) returns int language sql immutable as $$ select case when f >= 12 then 1 when f >= 4 then 2 else 3 end $$;

create table public.duels (
  id uuid primary key default gen_random_uuid(),
  code text not null unique check (code ~ '^[A-Z0-9]{6}$'),
  r int[] not null, c int[] not null,
  a uuid not null references auth.users(id) on delete cascade, b uuid references auth.users(id) on delete cascade,
  an text not null, bn text,
  turn int not null default 1 check (turn in (1, 2)), n int not null default 0,
  f text[] not null default array_fill(null::text, array[9]), o int[] not null default array_fill(0, array[9]),
  sa int not null default 0, sb int not null default 0,           -- uzastopno preskočeni potezi
  state text not null default 'ceka' check (state in ('ceka', 'igra', 'gotovo')), win int,
  last jsonb, until timestamptz, next_code text, created_at timestamptz not null default now()
);
create index duels_a on public.duels (a); create index duels_b on public.duels (b); create index duels_created on public.duels (created_at);
alter table public.duels enable row level security;
revoke all on public.duels from public, anon, authenticated;

create function public.duel_view(d public.duels, u uuid) returns jsonb language sql stable set search_path = public, pg_temp as $$
  select jsonb_build_object('code', d.code, 'r', d.r, 'c', d.c, 'names', jsonb_build_array(d.an, d.bn), 'me', case u when d.a then 1 when d.b then 2 else 0 end,
    'turn', d.turn, 'f', d.f, 'o', d.o, 'n', d.n, 'state', d.state, 'win', d.win, 'last', d.last, 'next', d.next_code,
    'left', greatest(0, ceil(extract(epoch from d.until - now())))::int) $$;
create function public.duel_line(o int[], w int) returns boolean language sql immutable as $$
  select exists (select 1 from (values (1,2,3),(4,5,6),(7,8,9),(1,4,7),(2,5,8),(3,6,9),(1,5,9),(3,5,7)) l(x, y, z) where o[x] = w and o[y] = w and o[z] = w) $$;
create function public.duel_name(p text) returns text language plpgsql immutable as $$
declare n text := btrim(regexp_replace(coalesce(p, ''), '\s+', ' ', 'g'));
begin if length(n) not between 2 and 18 or n ~ '[<>"''[:cntrl:]]' then raise exception 'los_nadimak'; end if; return n; end $$;
create function public.duel_code() returns text language sql volatile as $$
  select string_agg(substr('ABCDEFGHJKLMNPQRSTUVWXYZ23456789', 1 + (get_byte(b, i) % 32), 1), '') from (select uuid_send(gen_random_uuid()) b) x, unnest(array[0,1,2,3,4,5]) i $$;

-- kraj poteza: pobjeda, brojanje polja ili sljedeći igrač
create function public.duel_end(d public.duels) returns public.duels language plpgsql set search_path = public, pg_temp as $$
declare x int := (select count(*) from unnest(d.o) v where v = 1); y int := (select count(*) from unnest(d.o) v where v = 2);
begin
  d.n := d.n + 1; d.until := now() + interval '45 seconds';
  if public.duel_line(d.o, d.turn) then d.state := 'gotovo'; d.win := d.turn;
  elsif d.sa >= 3 or d.sb >= 3 then d.state := 'gotovo'; d.win := case when d.sa >= 3 then 2 else 1 end;
  elsif d.n >= 30 or (d.sa > 0 and d.sb > 0 and x + y = 9) then d.state := 'gotovo'; d.win := case when x > y then 1 when y > x then 2 else 0 end;
  else d.turn := 3 - d.turn; end if;
  update public.duels set n = d.n, until = d.until, state = d.state, win = d.win, turn = d.turn, f = d.f, o = d.o, sa = d.sa, sb = d.sb, last = d.last where id = d.id;
  return d;
end $$;
create function public.duel_skip(d public.duels, why text) returns public.duels language plpgsql set search_path = public, pg_temp as $$
begin
  if d.turn = 1 then d.sa := d.sa + 1; else d.sb := d.sb + 1; end if;
  d.last := jsonb_build_object('who', d.turn, 'res', why); return public.duel_end(d);
end $$;

create function public.duel_new(p_name text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; nm text := public.duel_name(p_name);
begin
  delete from public.duels where created_at < now() - interval '3 days';
  if (select count(*) from public.duels where a = u and created_at > now() - interval '1 day') >= 60 then raise exception 'previse_dvoboja'; end if;
  insert into public.duels (code, r, c, a, an) select public.duel_code(), g.r, g.c, u, nm from public.grids g order by random() limit 1 returning * into d;
  return public.duel_view(d, u);
end $$;
create function public.duel_join(p_code text, p_name text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; nm text := public.duel_name(p_name);
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found then raise exception 'nema_dvoboja'; end if;
  if u in (d.a, d.b) then return public.duel_view(d, u); end if;
  if d.b is not null then raise exception 'dvoboj_pun'; end if;
  update public.duels set b = u, bn = nm, state = 'igra', turn = case when random() < .5 then 1 else 2 end, until = now() + interval '50 seconds' where id = d.id returning * into d;
  return public.duel_view(d, u);
end $$;
create function public.duel_get(p_code text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels;
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found then raise exception 'nema_dvoboja'; end if;
  if d.state = 'igra' and u in (d.a, d.b) and now() > d.until + interval '2 seconds' then d := public.duel_skip(d, 'vrijeme'); end if;
  return public.duel_view(d, u);
end $$;
create function public.duel_move(p_code text, p_cell int, p_player text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; me int; pl public.players; old int; need int; row_bit int; res text := 'promasaj';
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found then raise exception 'nema_dvoboja'; end if;
  me := case u when d.a then 1 when d.b then 2 end;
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
  row_bit := 1 << d.r[p_cell / 3 + 1]; need := row_bit | (1 << d.c[p_cell % 3 + 1]);
  if (pl.mask & need) = need then d.f[p_cell + 1] := p_player; d.o[p_cell + 1] := me; res := 'gol';
  elsif ((pl.mask & 2048) <> 0 and ((pl.mask | 16) & need) = need) or ((pl.mask & (1 << 22)) <> 0 and (pl.mask & row_bit) <> 0) then raise exception 'nesigurno'; end if;
  if me = 1 then d.sa := 0; else d.sb := 0; end if;
  d.last := jsonb_build_object('who', me, 'res', res, 'cell', p_cell, 'player', p_player);
  d := public.duel_end(d); return public.duel_view(d, u);
end $$;
create function public.duel_rematch(p_code text) returns jsonb language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); d public.duels; e public.duels;
begin
  select * into d from public.duels where code = upper(p_code) for update;
  if not found or u not in (d.a, d.b) or d.b is null then raise exception 'nema_dvoboja'; end if;
  if d.state <> 'gotovo' then raise exception 'nisi_na_redu'; end if;
  if d.next_code is null then
    insert into public.duels (code, r, c, a, an, b, bn, state, turn, until) select public.duel_code(), g.r, g.c, d.a, d.an, d.b, d.bn, 'igra', case d.win when 1 then 2 when 2 then 1 else 3 - d.turn end, now() + interval '55 seconds'
      from public.grids g where g.r <> d.r or g.c <> d.c order by random() limit 1 returning * into e;
    update public.duels set next_code = e.code where id = d.id;
  else select * into e from public.duels where code = d.next_code; end if;
  return public.duel_view(e, u);
end $$;

revoke execute on function public.tier(int), public.duel_view(public.duels, uuid), public.duel_line(int[], int), public.duel_name(text), public.duel_code(), public.duel_end(public.duels), public.duel_skip(public.duels, text),
  public.duel_new(text), public.duel_join(text, text), public.duel_get(text), public.duel_move(text, int, text), public.duel_rematch(text) from public, anon, authenticated;
grant execute on function public.duel_new(text), public.duel_join(text, text), public.duel_get(text), public.duel_move(text, int, text), public.duel_rematch(text) to authenticated;
