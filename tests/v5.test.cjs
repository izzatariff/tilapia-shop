// Run with tests/run.sh. Uses its own throwaway database, never the live one.
const fs = require('fs'), path = require('path'), assert = require('assert');
const { chromium, devices } = require('playwright');
const { pool, as, start, USERS, PASSWORD } = require('./fake-supabase.cjs');
const sql = (f) => fs.readFileSync(path.join(__dirname, f), 'utf8');
let n = 0;
const ok = (label, v) => { assert(v, label); console.log('ok', ++n, label); };
const fails = async (p, re) => { try { await p; return false; } catch (e) { if (!re.test(e.message)) console.log('   got:', e.message); return re.test(e.message); } };
const one = async (q, a) => Object.values((await pool.query(q, a)).rows[0])[0];

const FRESH = '00000000-0000-0000-0000-000000000001', LIVE = '00000000-0000-0000-0000-000000000002', DUP = '00000000-0000-0000-0000-000000000003';
const ZONE = '00000000-0000-0000-0000-0000000000a1';
const ADMIN = USERS['admin@test.my'], OTHER = USERS['lain@test.my'];
const cust = (o) => ({ name: 'Ali Ujian', phone: '0123456789', address: '', notes: '', delivery: 'pickup', zoneId: null, pdpa: true, ...o });
const call = (uid, fn, ...a) => as(uid, c => c.query(`select public.${fn}(${a.map((_, i) => `$${i + 1}`)}) v`, a.map(x => (x && typeof x === 'object' ? JSON.stringify(x) : x)))).then(r => r.rows[0].v);
const place = (items, total, c = {}) => call(null, 'place_order', cust(c), items, total);

(async () => {
  await pool.query(sql('v4-database.sql'));
  await pool.query(sql('../supabase/migrations/20261223000001_v5_schema.sql'));

  // ---------- migration ----------
  ok('v4 site still works after step 1', (await as(null, c => c.query("update tilapia_kv set updated_at = now()"))).rowCount === 1);
  ok('duplicate products and zones hidden, not deleted', await one('select count(*)::int from products') === 3 && await one('select count(*)::int from products where active') === 2 && await one('select count(*)::int from delivery_zones where active') === 1);
  await pool.query(sql('../supabase/migrations/20261223000002_lock_v4_storage.sql'));
  await pool.query('insert into admins (user_id) values ($1)', [ADMIN]);

  // ---------- access ----------
  const tables = ['products', 'delivery_zones', 'settings', 'orders', 'order_items', 'stock_ledger', 'audit_log', 'order_sequence', 'admins', 'tilapia_kv'];
  const denied = await Promise.all(tables.flatMap(t => [`select * from ${t}`, `delete from ${t}`, `insert into ${t} default values`]).map(q => fails(as(null, c => c.query(q)), /permission denied/)));
  ok('visitor can read, delete or add nothing in any table', denied.every(Boolean));
  const seen = await Promise.all(tables.slice(0, 8).map(t => as(OTHER, c => c.query(`select * from ${t}`)).then(r => r.rowCount)));
  ok('signed-in stranger sees 0 rows everywhere', seen.every(x => x === 0));
  ok('stranger cannot make self admin', await fails(as(OTHER, c => c.query('insert into admins values (auth.uid())')), /permission denied/));
  const adminCalls = [['admin_expire_orders'], ['admin_set_order_status', 'x', 'done'], ['admin_change_stock', FRESH, 'adjust', 999, ''], ['admin_create_order', {}, [], 0], ['admin_update_order_items', 'x', []]];
  for (const [uid, who] of [[null, 'visitor'], [OTHER, 'stranger']]) ok(`${who} refused by every admin function`, (await Promise.all(adminCalls.map(a => fails(call(uid, ...a), /permission denied|admin sahaja/)))).every(Boolean));
  const internals = await Promise.all(['_shop()', '_order_ttl()', "_order_json('ORD-0001')", `_reserved_qty('${FRESH}')`, 'get_next_order_number()', '_require_admin()'].map(f => fails(as(null, c => c.query(`select public.${f}`)), /permission denied/)));
  ok('visitor cannot call internal functions', internals.every(Boolean));
  const front = JSON.stringify(await call(null, 'get_storefront'));
  ok('storefront hides cost, PIN and hidden products', !/cost|1234"|pin/.test(front) && !front.includes(DUP) && front.includes('Kedai Ujian'));

  // ---------- ordering ----------
  const o1 = await place([{ id: FRESH, qty: 1.5, price: 0.01 }], 22.5);
  ok('half kilos work, browser price ignored, cost not returned', o1.id === 'ORD-0001' && o1.total === 22.5 && !JSON.stringify(o1).includes('cost_price'));
  for (const [label, items, total, c, re] of [
    ['wrong total', [{ id: FRESH, qty: 1 }], 1, {}, /Harga telah berubah/],
    ['negative quantity', [{ id: FRESH, qty: -1 }], -15, {}, /Kuantiti/],
    ['more than free stock', [{ id: FRESH, qty: 4 }], 60, {}, /Stok/],
    ['same item split to dodge stock', [{ id: FRESH, qty: 2 }, { id: FRESH, qty: 2 }], 60, {}, /Stok/],
    ['hidden product', [{ id: DUP, qty: 1 }], 15, {}, /tidak lagi dijual/],
    ['no consent', [{ id: FRESH, qty: 1 }], 15, { pdpa: false }, /PDPA/],
    ['bad phone', [{ id: FRESH, qty: 1 }], 15, { phone: 'abc' }, /telefon/],
    ['fake zone', [{ id: FRESH, qty: 1 }], 15, { delivery: 'delivery', address: 'x', zoneId: LIVE }, /Zon/],
    ['below minimum', [{ id: FRESH, qty: 0.5 }], 7.5, {}, /minimum/],
    ['empty cart', [], 0, {}, /Troli/],
  ]) ok('refused: ' + label, await fails(place(items, total, c), re));
  ok('refused orders leave nothing behind', await one('select count(*)::int from orders') === 1);
  const o2 = await place([{ id: LIVE, qty: 1 }], 23, { delivery: 'delivery', address: 'Jalan 1', zoneId: ZONE });
  ok('zone fee added by the database', o2.id === 'ORD-0002' && o2.delivery_fee === 5 && o2.delivery_zone === 'Pasir Gudang');
  const rush = await Promise.allSettled(Array.from({ length: 12 }, (_, i) => place([{ id: FRESH, qty: 1 }], 15, { phone: '01' + (20000000 + i) })));
  ok('12 buyers at once, 3.5 kg left: exactly 3 succeed', rush.filter(r => r.status === 'fulfilled').length === 3);
  await place([{ id: LIVE, qty: 1 }], 18);
  ok('4th unconfirmed order from one number refused', await fails(place([{ id: LIVE, qty: 1 }], 18), /3 order/));
  const tr = (t) => call(null, 'track_order', t);
  ok('tracking needs the token and shows no phone or address', !(await tr('ORD-0002')) && !(await tr('')) && (await tr(o2.tracking_token)).id === 'ORD-0002' && !/0123456789|Jalan 1|cost/.test(JSON.stringify(await tr(o2.tracking_token))));

  // ---------- admin stock ----------
  const stock = (id) => one('select stock from products where id = $1', [id]);
  const status = (id, s) => call(ADMIN, 'admin_set_order_status', id, s);
  await status('ORD-0001', 'processing'); await status('ORD-0001', 'done');
  ok('done takes stock', await stock(FRESH) === 3.5);
  await status('ORD-0001', 'processing');
  ok('reopening gives it back', await stock(FRESH) === 5);
  await status('ORD-0001', 'done'); await status('ORD-0001', 'done');
  ok('finishing again takes it once', await stock(FRESH) === 3.5);
  await pool.query("update orders set expires_at = now() - interval '1 hour' where id = 'ORD-0002'");
  ok('old unconfirmed order expires', await call(ADMIN, 'admin_expire_orders') === 1 && await one("select status from orders where id = 'ORD-0002'") === 'cancelled');
  await status('ORD-0002', 'new');
  ok('a reactivated order gets a new deadline', await call(ADMIN, 'admin_expire_orders') === 0);
  ok('ledger adds up to stock', await one('select 5 + sum(quantity) from stock_ledger where product_id = $1', [FRESH]) === 3.5);

  // ---------- browser ----------
  const server = await start(54399), browser = await chromium.launch(), U = 'http://localhost:54399/';
  const open = async () => {
    const ctx = await browser.newContext({ ...devices['Pixel 7'] });
    await ctx.route('https://cdn.tailwindcss.com/**', r => (process.env.TAILWIND ? r.fulfill({ path: process.env.TAILWIND }) : r.fulfill({ body: '', contentType: 'text/javascript' })));
    const p = await ctx.newPage();
    p.setDefaultTimeout(8000); p.errs = []; p.bodies = '';
    p.on('pageerror', e => p.errs.push(String(e)));
    p.on('response', async r => { if (/rest\/v1/.test(r.url())) p.bodies += await r.text().catch(() => ''); });
    return p;
  };
  const shot = (p, name) => process.env.SHOTS && p.screenshot({ path: path.join(process.env.SHOTS, name + '.png') });

  const buyer = await open();
  await buyer.goto(U);
  const card = buyer.locator('div.rounded-xl', { hasText: 'Tilapia Hidup' }).last();
  await card.getByRole('button', { name: 'Tambah' }).click();
  await card.getByRole('button', { name: 'Tambah 0.5' }).click();
  await shot(buyer, 'shop');
  const second = await open(); await second.goto(U); await second.getByText('Tilapia Hidup').waitFor();
  ok('cart is private to each device', await second.getByText('Lihat Cart').count() === 0);
  await buyer.getByText('Lihat Cart').click();
  await buyer.getByPlaceholder('Cth: Ahmad bin Ali').fill('Siti Pelayar');
  await buyer.getByPlaceholder('01X-XXXXXXX').fill('013-9876543');
  await buyer.getByRole('button', { name: '🛵 Delivery' }).click();
  await buyer.getByPlaceholder(/Alamat penuh/).fill('Lorong Rahsia 9');
  await buyer.getByLabel('Persetujuan PDPA').check();
  await buyer.getByRole('button', { name: /Hantar Order — RM 32.00/ }).click();
  await buyer.getByText('Order Berjaya!').waitFor();
  const id = await one("select id from orders where buyer_name = 'Siti Pelayar'"), tok = await one('select tracking_token from orders where id = $1', [id]);
  ok('buyer orders 1.5 kg with delivery in the browser', await one('select total from orders where id = $1', [id]) === 32);
  ok('buyer never receives other customers', !/Ali Ujian/.test(buyer.bodies));
  await buyer.goto(U + '?track=' + tok); await buyer.getByText('Siti Pelayar').waitFor(); await shot(buyer, 'track');
  ok('tracking link works', true);
  await buyer.goto(U + '?track=' + id); await buyer.getByText('Order Tidak Dijumpai').waitFor();
  ok('guessing the order number shows nothing', true);

  const ad = await open();
  const login = async (e, p) => { await ad.getByLabel('Email admin').fill(e); await ad.getByLabel('Kata laluan').fill(p); await ad.getByRole('button', { name: 'Masuk' }).click(); };
  const close = () => ad.getByRole('dialog').getByRole('button', { name: 'OK' }).click();
  await ad.goto(U); await ad.getByRole('button', { name: 'Admin login' }).click(); await shot(ad, 'login');
  await login('admin@test.my', '1234'); await ad.getByText('Email atau kata laluan salah').waitFor(); await close();
  ok('wrong password refused', true);
  await login('lain@test.my', PASSWORD); await ad.getByText('bukan admin kedai').waitFor(); await close();
  ok('real account that is not admin refused', true);
  await login('admin@test.my', PASSWORD); await ad.getByText('● LIVE').waitFor(); await ad.waitForTimeout(500); await shot(ad, 'dashboard');
  const tab = (t) => ad.getByRole('button', { name: t }).first().click();
  await tab(/^Orders/);
  await ad.getByText('Siti Pelayar').waitFor(); await shot(ad, 'orders');
  ok('admin sees the order', true);
  await place([{ id: LIVE, qty: 1 }], 18, { name: 'Order Langsung', phone: '0177777777' });
  await ad.getByText('Order Langsung').waitFor({ timeout: 9000 });
  ok('new order appears without refreshing', true);
  const oc = ad.locator('div.rounded-xl.border', { hasText: 'Siti Pelayar' }).last();
  await oc.getByRole('button', { name: 'Edit Berat' }).click();
  await ad.locator('input[step="0.1"]').fill('1.35'); await ad.getByRole('button', { name: 'Simpan' }).click();
  await oc.getByText('RM 29.30').first().waitFor();
  ok('admin corrects the weight: 1.35 kg = RM 24.30 + 5', await one('select total from orders where id = $1', [id]) === 29.3);
  await oc.getByLabel('Edit info pelanggan').click(); await ad.locator('input[type=tel]').fill('0139999999'); await ad.getByRole('button', { name: 'Simpan' }).click();
  await ad.getByText('0139999999').first().waitFor();
  ok('admin edits customer details', await one('select buyer_phone from orders where id = $1', [id]) === '0139999999');
  await oc.getByRole('button', { name: '⚙️ Proses' }).click(); await oc.getByRole('button', { name: /Tandakan Siap/ }).click();
  await oc.getByText('✅ SIAP').waitFor();
  ok('process then done takes 1.35 kg', await stock(LIVE) === 18.65);

  await ad.getByRole('button', { name: /Order Manual/ }).click(); await ad.getByRole('button', { name: '+½' }).nth(1).click(); await ad.getByRole('button', { name: 'Cipta Order' }).click();
  await ad.getByText('Walk-in Customer').first().waitFor();
  ok('walk-in order', await one("select count(*)::int from orders where is_walkin") === 1);

  await tab('Produk');
  await ad.getByRole('button', { name: 'Tambah Produk Baru' }).click(); await ad.getByPlaceholder('Nama produk').fill('Tilapia Salai'); await ad.locator('input[step="0.01"]').first().fill('35'); await ad.locator('input[step="0.1"]').fill('7.5'); await ad.getByRole('button', { name: 'Simpan' }).click();
  await ad.getByText('Tilapia Salai').waitFor(); await shot(ad, 'products');
  ok('new product with opening stock in ledger', await one("select stock from products where name = 'Tilapia Salai'") === 7.5 && await one("select quantity from stock_ledger where type = 'initial'") === 7.5);
  await ad.getByTitle('Restock').first().click(); await ad.getByRole('button', { name: 'Restock', exact: true }).last().click(); await ad.getByText(/direstock/).waitFor();
  ok('restock', await stock(FRESH) === 13.5);
  await ad.getByRole('button', { name: 'Padam produk' }).nth(1).click(); await ad.getByText('Ya, Teruskan').click(); await ad.getByText('Produk dipadam').waitFor();
  ok('deleting a sold product keeps its order lines and ledger', await one("select count(*)::int from order_items where product_name = 'Tilapia Hidup (kg)'") >= 4 && await one("select count(*)::int from stock_ledger where product_name = 'Tilapia Hidup (kg)'") > 0);
  for (const t of ['Stats', 'Pelanggan', 'Ledger', 'Log']) { await tab(new RegExp('^' + t + '$')); await ad.waitForTimeout(150); }
  ok('all other tabs open', ad.errs.length === 0);

  await tab('Set'); await ad.waitForTimeout(200);
  await ad.getByRole('button', { name: 'Tambah Zon' }).click(); await ad.getByLabel('Nama zon').last().fill('Johor'); await ad.getByRole('button', { name: 'Simpan Zon' }).click(); await ad.getByText('Zon disimpan').waitFor();
  ok('add a zone', await one("select fee from delivery_zones where name = 'Johor'") === 5);
  await ad.locator('input[maxlength="80"]').first().fill('Kedai Baharu'); await ad.getByRole('button', { name: 'Simpan Tetapan' }).click(); await ad.getByText('Tetapan disimpan').waitFor();
  ok('shop settings saved', (await one("select value->>'name' from settings where key = 'shop'")) === 'Kedai Baharu');
  const [dl] = await Promise.all([ad.waitForEvent('download'), ad.getByRole('button', { name: 'Export Backup JSON' }).click()]);
  const file = await dl.path(), before = await one('select count(*)::int from order_items');
  await pool.query('delete from stock_ledger; delete from orders; update order_sequence set last_number = 0');
  await ad.locator('input[type=file]').setInputFiles({ name: 'b.json', mimeType: 'application/json', buffer: fs.readFileSync(file) });
  await ad.getByText('Ya, Teruskan').click(); await ad.getByText(/Restore berjaya/).waitFor({ timeout: 15000 });
  const max = await one("select max(substr(id, 5)::int) from orders");
  ok('backup restores everything and numbering continues', await one('select count(*)::int from order_items') === before && await one('select last_number from order_sequence') === max);
  await ad.waitForTimeout(1500); await ad.getByText('● LIVE').waitFor();
  ok('admin stays signed in after reload', true);
  await second.reload(); await second.getByText('Kedai Baharu').first().waitFor();
  ok('other visitors are not admin while admin is signed in', await second.getByText('● LIVE').count() === 0);
  await ad.getByRole('button', { name: 'Logout' }).click(); await ad.getByText('Selamat Datang').waitFor();
  ok('logout clears customer data', !/Siti/.test(await ad.content()));
  await second.route('**/rpc/get_storefront', r => r.abort()); await second.reload(); await second.getByText('Kedai tidak dapat dimuatkan').waitFor();
  ok('outage shows an error, not made-up products', true);
  ok('no page errors', [buyer, second, ad].every(p => p.errs.length === 0));

  console.log(`ALL ${n} PASSED`);
  await browser.close(); server.close(); await pool.end();
})().catch(e => { console.error('FAIL', e.message.slice(0, 900)); process.exit(1); });
