-- ============================================================
-- Tilapia Shop v5 (2/2): close the v4 storage table
--
-- Run ONLY when v5 is live: v4 stops working after this.
-- Rows are kept; only access is removed.
-- ============================================================

begin;

do $$
declare r record;
begin
  for r in select policyname from pg_policies where schemaname = 'public' and tablename = 'tilapia_kv'
  loop execute format('drop policy %I on public.tilapia_kv', r.policyname); end loop;
end $$;

alter table public.tilapia_kv enable row level security;
revoke all on public.tilapia_kv from anon, authenticated;
comment on table public.tilapia_kv is 'Retired v4 storage. No API access. Safe to drop once v5 is proven.';

commit;
