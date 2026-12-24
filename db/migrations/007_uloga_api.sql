-- API na Neonu spaja se ulogom neondb_owner i smije zvati samo poziv().
alter function public.poziv(text, jsonb, uuid, text, boolean, boolean) security definer;
do $$ begin
  if exists (select 1 from pg_roles where rolname = 'neondb_owner') then
    revoke all on all tables in schema public from neondb_owner;
    alter default privileges in schema public revoke select on tables from neondb_owner;
    grant usage on schema public to neondb_owner;
    grant execute on function public.poziv(text, jsonb, uuid, text, boolean, boolean) to neondb_owner;
  end if;
end $$;
