-- Copy of the live schema before v5 (23 Dec 2026), with sample data and Supabase's roles and default grants.
create role anon; create role authenticated;
create schema auth; create extension "uuid-ossp";
create table auth.users (id uuid primary key, email text);
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.uid', true), '')::uuid $$;
grant usage on schema auth, public to anon, authenticated;
alter default privileges in schema public grant all on tables to anon, authenticated;
alter default privileges in schema public grant all on functions to anon, authenticated;

create table products (id uuid primary key default uuid_generate_v4(), name text not null, price numeric not null default 0, cost numeric not null default 0, stock integer not null default 0, category text default 'ikan', unit text default 'kg', active boolean default true, image_url text, created_at timestamptz default now(), updated_at timestamptz default now());
create table delivery_zones (id uuid primary key default uuid_generate_v4(), name text not null, fee numeric default 0, areas text[], active boolean default true, created_at timestamptz default now());
create table orders (id text primary key, buyer_name text not null, buyer_phone text, delivery_zone text, delivery_fee numeric default 0, subtotal numeric default 0, total numeric default 0, status text default 'pending', payment_method text default 'cod', notes text, pdpa_consent boolean default false, is_walkin boolean default false, tracking_token text unique, expires_at timestamptz, created_at timestamptz default now(), updated_at timestamptz default now());
create table order_items (id uuid primary key default uuid_generate_v4(), order_id text references orders(id) on delete cascade, product_id uuid references products(id), product_name text not null, quantity integer not null, unit_price numeric not null, cost_price numeric default 0, subtotal numeric not null, created_at timestamptz default now());
create table stock_ledger (id uuid primary key default uuid_generate_v4(), product_id uuid references products(id) on delete cascade, type text not null, quantity integer not null, note text, order_id text references orders(id), created_at timestamptz default now());
create table settings (key text primary key, value jsonb, updated_at timestamptz default now());
create table order_sequence (id integer primary key default 1, last_number integer default 0);
create table tilapia_kv (key text primary key, value jsonb not null default 'null', updated_at timestamptz not null default now());

create function update_updated_at() returns trigger language plpgsql set search_path = public, pg_catalog as $$ begin new.updated_at = now(); return new; end $$;
create trigger products_updated_at before update on products for each row execute function update_updated_at();
create trigger orders_updated_at before update on orders for each row execute function update_updated_at();
create function get_next_order_number() returns text language plpgsql set search_path = public, pg_catalog as $$
declare next_num integer; begin update order_sequence set last_number = last_number + 1 where id = 1 returning last_number into next_num; return 'ORD-' || lpad(next_num::text, 4, '0'); end $$;

do $$ declare t text; begin
  foreach t in array array['products','delivery_zones','orders','order_items','stock_ledger','settings','order_sequence','tilapia_kv'] loop
    execute format('alter table %I enable row level security', t);
    execute format('create policy authenticated_all on %I for all to authenticated using (true) with check (true)', t);
  end loop; end $$;
create policy anon_all on tilapia_kv for all to anon using (true) with check (true);
create policy anon_select_orders_by_token on orders for select to anon using (true);
create policy anon_select_settings on settings for select to anon using (true);

insert into products (id, name, price, cost, stock, unit, created_at) values
  ('00000000-0000-0000-0000-000000000001', 'Tilapia Segar (kg)', 15, 9, 5, 'kg', '2026-04-24 02:08'),
  ('00000000-0000-0000-0000-000000000002', 'Tilapia Hidup (kg)', 18, 11, 20, 'kg', '2026-04-24 02:08'),
  ('00000000-0000-0000-0000-000000000003', 'Tilapia Segar (kg)', 15, 9, 5, 'kg', '2026-04-24 02:10');
insert into delivery_zones (id, name, fee, created_at) values
  ('00000000-0000-0000-0000-0000000000a1', 'Pasir Gudang', 5, '2026-04-24 02:08'),
  ('00000000-0000-0000-0000-0000000000a2', 'Pasir Gudang', 5, '2026-04-24 02:10');
insert into settings values ('pin', '"1234"');
insert into order_sequence values (1, 0);
insert into tilapia_kv values ('tilapia:v3:shop', '{"name":"Kedai Ujian","phone":"0111234567","location":"Terengganu","minOrder":10,"autoCancelHours":24,"lowStockThreshold":10}');
insert into auth.users values ('11111111-1111-1111-1111-111111111111', 'admin@test.my'), ('22222222-2222-2222-2222-222222222222', 'lain@test.my');
