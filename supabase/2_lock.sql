-- STEP 3 — run ONLY after the new site is live and your new admin login works.
-- From here visitors can no longer read or change the shop table directly.
do $$
declare r record;
begin
  if not exists (select 1 from public.shop_admins) then
    raise exception 'Belum ada admin. Siapkan langkah 2 dahulu supaya anda tidak terkunci di luar.';
  end if;
  for r in select policyname from pg_policies where schemaname = 'public' and tablename = 'tilapia_kv' and policyname <> 'shop_admin_all' loop
    execute format('drop policy %I on public.tilapia_kv', r.policyname);
  end loop;
end $$;
alter table public.tilapia_kv enable row level security;
revoke all on public.tilapia_kv from anon;
grant select on public.tilapia_kv to anon;  -- rows stay hidden by RLS; keeps the keep-alive ping working
