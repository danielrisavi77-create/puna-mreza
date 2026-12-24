-- Prijava igrača kojeg nema na popisu. Zbraja se koliko je različitih ljudi prijavilo isto ime.
create table public.missing_players (
  user_id uuid not null references auth.users(id) on delete cascade,
  key text not null,                      -- ime malim slovima, za zbrajanje
  name text not null check (char_length(name) between 5 and 50),
  day date not null, cell int not null check (cell between 0 and 8),
  created_at timestamptz not null default now(),
  primary key (user_id, key)
);
create index missing_players_key on public.missing_players (key);
alter table public.missing_players enable row level security;
revoke all on public.missing_players from public, anon, authenticated;

create function public.report_missing(p_day int, p_cell int, p_name text) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare u uuid := public.uid(); n text := btrim(regexp_replace(coalesce(p_name, ''), '\s+', ' ', 'g'));
begin
  if p_day is null or p_day < 0 or p_day > public.zg_today() - date '2026-12-24' then raise exception 'krivi_dan'; end if;
  if p_cell is null or p_cell not between 0 and 8 then raise exception 'krivo_polje'; end if;
  -- samo ime i prezime: slova, razmak, crtica, apostrof i točka
  if n !~ '^[[:alpha:]][[:alpha:].''’-]* [[:alpha:].''’ -]*[[:alpha:].]$' or char_length(n) not between 5 and 50 then raise exception 'krivo_ime'; end if;
  if (select count(*) from public.missing_players where user_id = u and created_at > now() - interval '1 day') >= 10 then raise exception 'previse_prijava'; end if;
  insert into public.missing_players (user_id, key, name, day, cell) values (u, lower(n), n, date '2026-12-24' + p_day, p_cell) on conflict do nothing;
end $$;
revoke execute on function public.report_missing(int, int, text) from public, anon, authenticated;
grant execute on function public.report_missing(int, int, text) to authenticated;
