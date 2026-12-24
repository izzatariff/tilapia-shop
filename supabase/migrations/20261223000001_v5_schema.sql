-- ============================================================
-- Tilapia Shop v5 (1/2): relational schema, admin allowlist, RPCs
--
-- Security model
--   * anon has NO table access. Buyers use three functions only:
--     get_storefront(), place_order(), track_order().
--   * Being logged in is not enough to be admin: the user id must be
--     in public.admins, which nobody can write through the API.
--
-- Safe to run while v4 is live: v4 only uses tilapia_kv, which this
-- file reads but does not change.
-- ============================================================

begin;

-- ---------- Admin allowlist ----------
create table if not exists public.admins (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);
alter table public.admins enable row level security;  -- no policies: API sees nothing
revoke all on public.admins from anon, authenticated;

create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = ''
as $$ select exists (select 1 from public.admins where user_id = (select auth.uid())) $$;

-- ---------- Columns the app needs ----------
-- Fish is sold by half kilos, so quantities cannot be integers.
alter table public.products
  alter column stock type numeric(12,2),
  add column if not exists description text not null default '',
  add column if not exists emoji       text not null default '🐟';
alter table public.products alter column category set default 'segar';
update public.products set category = 'segar' where category = 'ikan';
alter table public.products add constraint products_nonneg check (stock >= 0 and price >= 0 and cost >= 0);

alter table public.order_items
  alter column quantity type numeric(12,2),
  add column if not exists unit text not null default 'kg';

alter table public.stock_ledger
  alter column quantity type numeric(12,2),
  add column if not exists product_name text not null default '';

alter table public.orders
  add column if not exists delivery_method   text not null default 'pickup',
  add column if not exists address           text not null default '',
  add column if not exists auto_cancelled_at timestamptz;
alter table public.orders alter column status set default 'new';
alter table public.orders alter column status set not null;
alter table public.orders alter column tracking_token set default replace(gen_random_uuid()::text, '-', '');
alter table public.orders alter column tracking_token set not null;
alter table public.orders
  add constraint orders_status_valid   check (status in ('new','processing','done','cancelled')),
  add constraint orders_delivery_valid check (delivery_method in ('pickup','delivery'));

-- Deleting a product or order must not fail, and must not erase history.
alter table public.order_items  drop constraint order_items_product_id_fkey,
  add constraint order_items_product_id_fkey foreign key (product_id) references public.products(id) on delete set null;
alter table public.stock_ledger drop constraint stock_ledger_product_id_fkey,
  add constraint stock_ledger_product_id_fkey foreign key (product_id) references public.products(id) on delete set null;
alter table public.stock_ledger drop constraint stock_ledger_order_id_fkey,
  add constraint stock_ledger_order_id_fkey foreign key (order_id) references public.orders(id) on delete set null;

create index if not exists order_items_order_id_idx   on public.order_items (order_id);
create index if not exists order_items_product_id_idx on public.order_items (product_id);
create index if not exists stock_ledger_product_idx   on public.stock_ledger (product_id);
create index if not exists stock_ledger_order_idx     on public.stock_ledger (order_id);
create index if not exists orders_updated_at_idx      on public.orders (updated_at desc);

create table if not exists public.audit_log (
  id     uuid primary key default gen_random_uuid(),
  at     timestamptz not null default now(),
  action text not null,
  detail text not null default ''
);
alter table public.audit_log enable row level security;

insert into public.order_sequence (id, last_number) values (1, 0) on conflict (id) do nothing;

-- ---------- Data ----------
-- The seed was run twice in April: hide (not delete) the second copy.
update public.products p set active = false
 where exists (select 1 from public.products q
                where q.name = p.name and q.unit = p.unit and q.price = p.price
                  and (q.created_at, q.id) < (p.created_at, p.id));
update public.delivery_zones z set active = false
 where exists (select 1 from public.delivery_zones y
                where y.name = z.name and y.fee = z.fee
                  and (y.created_at, y.id) < (z.created_at, z.id));

-- Bring the shop profile over from v4.
insert into public.settings (key, value)
select 'shop', coalesce(
  (select value from public.tilapia_kv where key = 'tilapia:v3:shop'),
  '{"name":"Tilapia Shop","minOrder":10,"autoCancelHours":24}'::jsonb)
on conflict (key) do nothing;

-- ---------- Row level security ----------
do $$
declare r record;
begin
  for r in select tablename, policyname from pg_policies
            where schemaname = 'public'
              and tablename in ('products','delivery_zones','settings','order_sequence',
                                'orders','order_items','stock_ledger','audit_log')
  loop execute format('drop policy %I on public.%I', r.policyname, r.tablename); end loop;

  for r in select unnest(array['products','delivery_zones','settings','order_sequence',
                               'orders','order_items','stock_ledger','audit_log']) as t
  loop
    execute format('alter table public.%I enable row level security', r.t);
    execute format('revoke all on public.%I from anon', r.t);
    execute format('grant select, insert, update, delete on public.%I to authenticated', r.t);
    execute format('create policy admin_all on public.%I for all to authenticated
                    using ((select public.is_admin())) with check ((select public.is_admin()))', r.t);
  end loop;
end $$;

-- ---------- Internal helpers (not callable through the API) ----------
create or replace function public._reserved_qty(p_product uuid)
returns numeric language sql stable security definer set search_path = ''
as $$
  select coalesce(sum(i.quantity), 0)
    from public.order_items i join public.orders o on o.id = i.order_id
   where i.product_id = p_product
     and (o.status = 'processing' or (o.status = 'new' and o.expires_at > now()))
$$;

create or replace function public._shop()
returns jsonb language sql stable security definer set search_path = ''
as $$ select coalesce((select value from public.settings where key = 'shop'), '{}'::jsonb) $$;

create or replace function public._order_ttl()
returns interval language sql stable security definer set search_path = ''
as $$ select make_interval(hours => greatest(1, coalesce((public._shop()->>'autoCancelHours')::numeric, 24))::int) $$;

create or replace function public._order_json(p_id text)
returns jsonb language sql stable security definer set search_path = ''
as $$
  select to_jsonb(o) || jsonb_build_object('order_items',
           coalesce((select jsonb_agg(to_jsonb(i) order by i.created_at, i.id)
                       from public.order_items i where i.order_id = o.id), '[]'::jsonb))
    from public.orders o where o.id = p_id
$$;

create or replace function public._require_admin()
returns void language plpgsql stable security definer set search_path = ''
as $$ begin
  if not public.is_admin() then raise exception 'Akses admin sahaja' using errcode = '42501'; end if;
end $$;

-- ---------- Buyer functions ----------
create or replace function public.get_storefront()
returns jsonb language sql stable security definer set search_path = ''
as $$
  select jsonb_build_object(
    'shop', public._shop(),
    'zones', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'name', name, 'fee', fee) order by fee, name)
                         from public.delivery_zones where active), '[]'::jsonb),
    -- cost is deliberately left out: it is the shop's margin
    'products', coalesce((select jsonb_agg(jsonb_build_object(
                    'id', id, 'name', name, 'description', description, 'emoji', emoji,
                    'price', price, 'unit', unit, 'category', category, 'image_url', image_url,
                    'active', active, 'available', greatest(0, stock - public._reserved_qty(id)))
                    order by created_at, id)
                  from public.products where active), '[]'::jsonb))
$$;

-- Prices, fees and stock always come from the database, never the browser.
create or replace function public.place_order(p_customer jsonb, p_items jsonb, p_expected_total numeric)
returns jsonb language plpgsql security definer set search_path = ''
as $$
declare
  v_name     text := left(btrim(coalesce(p_customer->>'name', '')), 100);
  v_phone    text := coalesce(p_customer->>'phone', '');
  v_address  text := left(btrim(coalesce(p_customer->>'address', '')), 300);
  v_notes    text := left(btrim(coalesce(p_customer->>'notes', '')), 300);
  v_delivery text := coalesce(p_customer->>'delivery', '');
  v_zone     text := null;
  v_fee      numeric := 0;
  v_subtotal numeric := 0;
  v_min      numeric := coalesce((public._shop()->>'minOrder')::numeric, 0);
  v_id       text;
  v_line     record;
  v_wanted   int;
  v_found    int := 0;
  v_free     numeric;
begin
  if v_name = '' then raise exception 'Sila isi nama penuh'; end if;
  if v_phone !~ '^0[0-9]{9,10}$' then raise exception 'No. telefon tidak sah'; end if;
  if v_delivery not in ('pickup','delivery') then raise exception 'Kaedah pengambilan tidak sah'; end if;
  if coalesce(p_customer->>'pdpa', '') <> 'true' then raise exception 'Sila setuju dengan notis PDPA'; end if;
  if jsonb_typeof(p_items) is distinct from 'array' or jsonb_array_length(p_items) not between 1 and 30 then
    raise exception 'Troli kosong atau terlalu banyak item';
  end if;
  if exists (select 1 from jsonb_array_elements(p_items) e
              where coalesce((e->>'qty')::numeric, 0) not between 0.01 and 1000) then
    raise exception 'Kuantiti tidak sah';
  end if;

  -- One number cannot tie up all the stock with unconfirmed orders.
  perform pg_advisory_xact_lock(hashtextextended('order:' || v_phone, 0));
  if (select count(*) from public.orders
       where buyer_phone = v_phone and status = 'new' and expires_at > now()) >= 3 then
    raise exception 'Anda ada 3 order yang belum disahkan. Sila hubungi kedai dahulu.';
  end if;

  if v_delivery = 'delivery' then
    if v_address = '' then raise exception 'Sila isi alamat untuk delivery'; end if;
    select name, fee into v_zone, v_fee from public.delivery_zones
     where id = (p_customer->>'zoneId')::uuid and active;
    if v_zone is null then raise exception 'Zon penghantaran tidak sah'; end if;
  end if;

  select count(distinct (e->>'id')::uuid) into v_wanted from jsonb_array_elements(p_items) e;

  v_id := public.get_next_order_number();
  insert into public.orders (id, buyer_name, buyer_phone, address, notes, delivery_method, delivery_zone,
                             delivery_fee, status, pdpa_consent, is_walkin, expires_at)
  values (v_id, v_name, v_phone, case when v_delivery = 'delivery' then v_address else '' end, v_notes,
          v_delivery, v_zone, v_fee, 'new', true, false, now() + public._order_ttl());

  -- Lock products in a fixed order so two buyers cannot take the same last fish.
  perform 1 from public.products
    where id in (select (e->>'id')::uuid from jsonb_array_elements(p_items) e) order by id for update;

  for v_line in
    select p.*, w.qty from public.products p
      join (select (e->>'id')::uuid as pid, round(sum((e->>'qty')::numeric), 2) as qty
              from jsonb_array_elements(p_items) e group by 1) w on w.pid = p.id
     where p.active order by p.id
  loop
    v_found := v_found + 1;
    v_free := greatest(0, v_line.stock - public._reserved_qty(v_line.id));
    if v_line.qty > v_free then
      raise exception 'Stok % tidak cukup. Baki: % %', v_line.name, trim_scale(v_free), v_line.unit;
    end if;
    insert into public.order_items (order_id, product_id, product_name, quantity, unit, unit_price, cost_price, subtotal)
    values (v_id, v_line.id, v_line.name, v_line.qty, v_line.unit, v_line.price, v_line.cost, round(v_line.price * v_line.qty, 2));
    v_subtotal := v_subtotal + round(v_line.price * v_line.qty, 2);
  end loop;

  if v_found <> v_wanted then raise exception 'Ada produk yang tidak lagi dijual. Sila semak troli.'; end if;
  if v_subtotal + v_fee < v_min then raise exception 'Jumlah minimum order: RM %', v_min; end if;
  if abs(v_subtotal + v_fee - coalesce(p_expected_total, -1)) > 0.05 then
    raise exception 'Harga telah berubah. Sila semak troli dan cuba lagi.';
  end if;

  update public.orders set subtotal = v_subtotal, total = v_subtotal + v_fee where id = v_id;

  -- never send cost_price to the buyer
  return public._order_json(v_id) || jsonb_build_object('order_items',
    (select jsonb_agg(to_jsonb(i) - 'cost_price') from public.order_items i where i.order_id = v_id));
end $$;

-- Lookup needs the random token, not the guessable ORD-0001. No phone or address returned.
create or replace function public.track_order(p_token text)
returns jsonb language sql stable security definer set search_path = ''
as $$
  select jsonb_build_object('id', o.id, 'tracking_token', o.tracking_token, 'status', o.status,
           'created_at', o.created_at, 'buyer_name', o.buyer_name, 'delivery_method', o.delivery_method,
           'subtotal', o.subtotal, 'delivery_fee', o.delivery_fee, 'total', o.total,
           'order_items', (select jsonb_agg(jsonb_build_object('product_name', i.product_name,
                 'quantity', i.quantity, 'unit', i.unit, 'unit_price', i.unit_price, 'subtotal', i.subtotal))
               from public.order_items i where i.order_id = o.id))
    from public.orders o where o.tracking_token = p_token and length(p_token) >= 32
$$;

-- ---------- Admin functions ----------
create or replace function public.admin_create_order(p_customer jsonb, p_items jsonb, p_delivery_fee numeric)
returns jsonb language plpgsql security definer set search_path = ''
as $$
declare v_id text; v_sub numeric; v_fee numeric := greatest(0, coalesce(p_delivery_fee, 0));
begin
  perform public._require_admin();
  v_id := public.get_next_order_number();
  insert into public.orders (id, buyer_name, buyer_phone, address, notes, delivery_method,
                             delivery_fee, status, pdpa_consent, is_walkin, expires_at)
  values (v_id, coalesce(nullif(p_customer->>'name', ''), 'Walk-in Customer'), p_customer->>'phone',
          coalesce(p_customer->>'address', ''), coalesce(p_customer->>'notes', ''),
          coalesce(p_customer->>'delivery', 'pickup'), v_fee, 'new', true, true, now() + public._order_ttl());
  insert into public.order_items (order_id, product_id, product_name, quantity, unit, unit_price, cost_price, subtotal)
  select v_id, p.id, p.name, w.qty, p.unit, p.price, p.cost, round(p.price * w.qty, 2)
    from (select (e->>'id')::uuid as pid, round(sum((e->>'qty')::numeric), 2) as qty
            from jsonb_array_elements(p_items) e group by 1) w
    join public.products p on p.id = w.pid where w.qty > 0;
  select sum(subtotal) into v_sub from public.order_items where order_id = v_id;
  if v_sub is null then raise exception 'Order tiada item'; end if;
  update public.orders set subtotal = v_sub, total = v_sub + v_fee where id = v_id;
  return public._order_json(v_id);
end $$;

-- Status and stock move together or not at all.
create or replace function public.admin_set_order_status(p_id text, p_status text)
returns void language plpgsql security definer set search_path = ''
as $$
declare v_old text; v_item record; v_stock numeric;
begin
  perform public._require_admin();
  select status into v_old from public.orders where id = p_id for update;
  if v_old is null then raise exception 'Order tidak dijumpai'; end if;
  if v_old = p_status then return; end if;

  for v_item in select * from public.order_items
                 where order_id = p_id and product_id is not null order by product_id
  loop
    if p_status = 'done' then
      select stock into v_stock from public.products where id = v_item.product_id for update;
      if v_stock < v_item.quantity then
        raise exception 'Stok % tidak cukup (ada %, perlu %). Betulkan stok dahulu.',
          v_item.product_name, trim_scale(v_stock), trim_scale(v_item.quantity);
      end if;
      update public.products set stock = stock - v_item.quantity where id = v_item.product_id;
      insert into public.stock_ledger (product_id, product_name, type, quantity, note, order_id)
      values (v_item.product_id, v_item.product_name, 'sale', -v_item.quantity, 'Order ' || p_id, p_id);
    elsif v_old = 'done' then
      update public.products set stock = stock + v_item.quantity where id = v_item.product_id;
      insert into public.stock_ledger (product_id, product_name, type, quantity, note, order_id)
      values (v_item.product_id, v_item.product_name, 'adjust', v_item.quantity, 'Buka semula ' || p_id, p_id);
    end if;
  end loop;

  update public.orders
     set status = p_status,
         auto_cancelled_at = null,
         expires_at = case when p_status = 'new' then now() + public._order_ttl() else expires_at end
   where id = p_id;
end $$;

create or replace function public.admin_expire_orders()
returns int language plpgsql security definer set search_path = ''
as $$
declare v_n int;
begin
  perform public._require_admin();
  update public.orders set status = 'cancelled', auto_cancelled_at = now()
   where status = 'new' and expires_at <= now();
  get diagnostics v_n = row_count;
  return v_n;
end $$;

-- p_items: [{"rowId": order_items.id, "qty": 1.35}] after weighing
create or replace function public.admin_update_order_items(p_id text, p_items jsonb)
returns void language plpgsql security definer set search_path = ''
as $$
declare v_status text; v_sub numeric;
begin
  perform public._require_admin();
  select status into v_status from public.orders where id = p_id for update;
  if v_status is null or v_status not in ('new','processing') then
    raise exception 'Order ini tidak boleh diubah';
  end if;
  update public.order_items i
     set quantity = round(w.qty, 2), subtotal = round(i.unit_price * round(w.qty, 2), 2)
    from (select (e->>'rowId')::uuid as rid, greatest(0, (e->>'qty')::numeric) as qty
            from jsonb_array_elements(p_items) e) w
   where i.id = w.rid and i.order_id = p_id;
  select coalesce(sum(subtotal), 0) into v_sub from public.order_items where order_id = p_id;
  update public.orders set subtotal = v_sub, total = v_sub + delivery_fee where id = p_id;
end $$;

-- restock/initial add p_qty; adjust sets stock to p_qty
create or replace function public.admin_change_stock(p_product uuid, p_type text, p_qty numeric, p_note text)
returns void language plpgsql security definer set search_path = ''
as $$
declare v_name text; v_old numeric; v_new numeric;
begin
  perform public._require_admin();
  if p_type not in ('restock','initial','adjust') or p_qty is null or p_qty < 0 then
    raise exception 'Kuantiti stok tidak sah';
  end if;
  select name, stock into v_name, v_old from public.products where id = p_product for update;
  if v_name is null then raise exception 'Produk tidak dijumpai'; end if;
  v_new := case when p_type = 'adjust' then p_qty else v_old + p_qty end;
  update public.products set stock = v_new where id = p_product;
  insert into public.stock_ledger (product_id, product_name, type, quantity, note)
  values (p_product, v_name, p_type, round(v_new, 2) - v_old, coalesce(p_note, ''));
end $$;

-- ---------- Who may call what ----------
revoke execute on function
  public.is_admin(), public._reserved_qty(uuid), public._shop(), public._order_ttl(),
  public._order_json(text), public._require_admin(), public.get_next_order_number(),
  public.get_storefront(), public.place_order(jsonb, jsonb, numeric), public.track_order(text),
  public.admin_create_order(jsonb, jsonb, numeric), public.admin_set_order_status(text, text),
  public.admin_expire_orders(), public.admin_update_order_items(text, jsonb),
  public.admin_change_stock(uuid, text, numeric, text)
from public, anon, authenticated;

grant execute on function
  public.get_storefront(), public.place_order(jsonb, jsonb, numeric), public.track_order(text)
to anon, authenticated;

grant execute on function
  public.is_admin(),
  public.admin_create_order(jsonb, jsonb, numeric), public.admin_set_order_status(text, text),
  public.admin_expire_orders(), public.admin_update_order_items(text, jsonb),
  public.admin_change_stock(uuid, text, numeric, text)
to authenticated;

commit;
