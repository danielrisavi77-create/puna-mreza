-- 011 je vratio staru provjeru, pa se sličice igrača izvan Hajduka, Dinama, Rijeke i Osijeka nisu spremale u album.
create or replace function public.stick(u uuid, p text, s text) returns void language plpgsql set search_path = public, pg_temp as $$
begin
  if (select cardinality(public.clubs(mask)) from public.players where id = p) = 0 then return; end if;
  if s = 'plus' then insert into public.album (user_id, player, src) values (u, p, s) on conflict do nothing; return; end if;
  insert into public.album as a (user_id, player, src) values (u, p, s) on conflict (user_id, player) do update set src = excluded.src where a.src = 'plus';  -- sličica izvan utrke uđe kad je pogodiš u utrci
  if found then update public.race set stickers = stickers + 1, last_at = now(),
    done_at = case when stickers + 1 >= (select total from public.album_info) then coalesce(done_at, now()) end where user_id = u; end if;
end $$;
