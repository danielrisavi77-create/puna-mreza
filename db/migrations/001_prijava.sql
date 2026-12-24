-- Prijava bez Supabasea: anonimni korisnici i uloga s kojom server zove funkcije igre.
-- Radi na svakom Postgresu (Neon, Supabase bi imao svoje).
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
end $$;
do $$ begin execute format('grant authenticated to %I', current_user); end $$;
create schema auth;
create table auth.users (id uuid primary key default gen_random_uuid(), created_at timestamptz not null default now(), ip_hash text);
create index users_ip on auth.users (ip_hash, created_at);
create function auth.uid() returns uuid language sql stable set search_path = '' as
$$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
grant usage on schema auth, public to authenticated;
grant execute on function auth.uid() to authenticated;
