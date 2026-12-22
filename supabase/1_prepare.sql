-- STEP 1 — safe to run while the current site is live. Only adds things; removes nothing.
-- Supabase dashboard > SQL Editor > paste > Run. Can be run again safely.

create table if not exists public.shop_admins (user_id uuid primary key references auth.users(id) on delete cascade);
alter table public.shop_admins enable row level security;
revoke all on public.shop_admins from anon, authenticated;

create or replace function public.is_shop_admin() returns boolean
language sql stable security definer set search_path = '' as
$$ select exists (select 1 from public.shop_admins where user_id = auth.uid()) $$;

grant select, insert, update, delete on public.tilapia_kv to authenticated;
drop policy if exists shop_admin_all on public.tilapia_kv;
create policy shop_admin_all on public.tilapia_kv for all to authenticated
  using ((select public.is_shop_admin())) with check ((select public.is_shop_admin()));

create or replace function public.kv_get(k text, fallback jsonb) returns jsonb
language sql stable security definer set search_path = '' as
$$ select coalesce((select value::jsonb from public.tilapia_kv where key = k), fallback) $$;
revoke all on function public.kv_get(text, jsonb) from public, anon, authenticated;

-- Quantity held by open orders, per product.
create or replace function public.reserved_stock() returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_object_agg(pid, q), '{}'::jsonb) from (
    select i->>'id' as pid, sum((i->>'qty')::numeric) as q
    from jsonb_array_elements(public.kv_get('tilapia:v3:orders', '[]')) o, jsonb_array_elements(o->'items') i
    where o->>'status' in ('new', 'processing') group by 1) s $$;
revoke all on function public.reserved_stock() from public, anon, authenticated;

-- Everything a buyer may see: no orders, no customers, no cost price.
create or replace function public.shop_public() returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'products', (select jsonb_agg(p - 'cost') from jsonb_array_elements(public.kv_get('tilapia:v3:products', '[]')) p
                 where (p->>'active')::boolean is true),
    'shop',  public.kv_get('tilapia:v3:shop', null),
    'zones', public.kv_get('tilapia:v4:zones', null),
    'reserved', public.reserved_stock()) $$;

-- Buyer order. Prices, delivery fee, stock and order number come from the database, never the browser.
create or replace function public.place_order(p_items jsonb, p_customer jsonb, p_zone_id text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  products jsonb; shop jsonb; orders jsonb; reserved jsonb; it jsonb; p jsonb; lines jsonb := '[]'; zone jsonb;
  q numeric; sub numeric := 0; fee numeric := 0; n int; ord jsonb; delivery text := p_customer->>'delivery';
  nm text := btrim(regexp_replace(coalesce(p_customer->>'name', ''), '[<>]', '', 'g'));
  ph text := btrim(coalesce(p_customer->>'phone', ''));
  addr text := btrim(regexp_replace(coalesce(p_customer->>'address', ''), '[<>]', '', 'g'));
  note text := btrim(regexp_replace(coalesce(p_customer->>'notes', ''), '[<>]', '', 'g'));
begin
  if length(nm) not between 1 and 100 or length(addr) > 300 or length(note) > 300 then raise exception 'Maklumat pelanggan tidak sah'; end if;
  if ph !~ '^\+?[0-9][0-9 -]{7,18}$' then raise exception 'No. telefon tidak sah'; end if;
  if (p_customer->>'pdpa') is distinct from 'true' then raise exception 'Persetujuan PDPA diperlukan'; end if;
  if delivery is null or delivery not in ('pickup', 'delivery') then raise exception 'Kaedah penghantaran tidak sah'; end if;
  if jsonb_typeof(p_items) is distinct from 'array' or jsonb_array_length(p_items) not between 1 and 50 then raise exception 'Troli kosong atau tidak sah'; end if;
  if (select count(distinct x->>'id') <> count(*) from jsonb_array_elements(p_items) x) then raise exception 'Item berulang'; end if;

  perform pg_advisory_xact_lock(hashtext('tilapia:orders'));  -- one order at a time: no overselling
  insert into public.tilapia_kv (key, value) values ('tilapia:v3:orders', '[]'), ('tilapia:v4:seq', '{"counter":0}') on conflict (key) do nothing;
  select value::jsonb into orders from public.tilapia_kv where key = 'tilapia:v3:orders' for update;
  products := public.kv_get('tilapia:v3:products', '[]');
  shop := public.kv_get('tilapia:v3:shop', '{}');
  reserved := public.reserved_stock();

  if (select count(*) from jsonb_array_elements(orders) o where (o->>'createdAt')::timestamptz > now() - interval '10 minutes') >= 60
     or (select count(*) from jsonb_array_elements(orders) o where o->>'status' = 'new' and o->'customer'->>'phone' = ph) >= 5
  then raise exception 'Terlalu banyak pesanan. Sila hubungi kedai.'; end if;

  for it in select * from jsonb_array_elements(p_items) loop
    select x into p from jsonb_array_elements(products) x where x->>'id' = it->>'id' and (x->>'active')::boolean;
    if p is null then raise exception 'Produk tidak lagi dijual'; end if;
    if coalesce(it->>'qty', '') !~ '^[0-9]{1,5}(\.[0-9]{1,6})?$' then raise exception 'Kuantiti tidak sah'; end if;
    q := round((it->>'qty')::numeric, 2);
    if q <= 0 or q > (p->>'stock')::numeric - coalesce((reserved->>(p->>'id'))::numeric, 0) then
      raise exception 'Stok % tidak mencukupi', p->>'name'; end if;
    lines := lines || jsonb_build_object('id', p->>'id', 'name', p->>'name', 'price', (p->>'price')::numeric, 'qty', q,
      'unit', p->>'unit', 'subtotal', round((p->>'price')::numeric * q, 2));
    sub := sub + round((p->>'price')::numeric * q, 2);
  end loop;

  if delivery = 'delivery' then
    if addr = '' then raise exception 'Alamat diperlukan'; end if;
    select z into zone from jsonb_array_elements(public.kv_get('tilapia:v4:zones', '[]')) z where z->>'id' = p_zone_id;
    if zone is null then raise exception 'Zon penghantaran tidak sah'; end if;
    fee := (zone->>'fee')::numeric;
  end if;
  if sub + fee < coalesce((shop->>'minOrder')::numeric, 0) then raise exception 'Jumlah minimum order: RM%', shop->>'minOrder'; end if;

  update public.tilapia_kv set value = jsonb_build_object('counter', coalesce((value::jsonb->>'counter')::int, 0) + 1), updated_at = now()
    where key = 'tilapia:v4:seq' returning (value::jsonb->>'counter')::int into n;
  ord := jsonb_build_object('id', 'ORD-' || lpad(n::text, greatest(4, length(n::text)), '0'),
    'track', replace(gen_random_uuid()::text, '-', ''),
    'createdAt', to_char(now() at time zone 'utc', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'),
    'items', lines, 'subtotal', sub, 'deliveryFee', fee, 'total', sub + fee, 'status', 'new',
    'customer', jsonb_build_object('name', nm, 'phone', ph, 'address', addr, 'notes', note, 'delivery', delivery,
      'zone', coalesce(zone->>'name', ''), 'pdpa', true));
  update public.tilapia_kv set value = jsonb_build_array(ord) || orders, updated_at = now() where key = 'tilapia:v3:orders';
  return ord;
end $$;

-- Buyer tracking. New orders need their secret link. Older orders (no secret) show status only, never a name.
create or replace function public.track_order(p_id text, p_token text) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', o->'id', 'createdAt', o->'createdAt', 'status', o->'status', 'items', o->'items',
    'subtotal', o->'subtotal', 'deliveryFee', o->'deliveryFee', 'total', o->'total',
    'customer', jsonb_build_object('delivery', o->'customer'->'delivery',
      'name', case when o ? 'track' then o->'customer'->>'name' else '' end))
  from jsonb_array_elements(public.kv_get('tilapia:v3:orders', '[]')) o
  where o->>'id' = p_id and (not (o ? 'track') or o->>'track' = p_token) limit 1 $$;

revoke all on function public.is_shop_admin(), public.shop_public(), public.place_order(jsonb, jsonb, text), public.track_order(text, text) from public;
grant execute on function public.is_shop_admin(), public.shop_public(), public.place_order(jsonb, jsonb, text), public.track_order(text, text) to anon, authenticated;
