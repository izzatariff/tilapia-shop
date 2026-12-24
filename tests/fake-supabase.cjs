// Stands in for Supabase's login and REST API, in front of a REAL Postgres, so the
// database rules themselves are tested. Covers only the requests App.jsx makes.
const http = require('http'), fs = require('fs'), path = require('path'), { Pool, types } = require('pg');
types.setTypeParser(1700, Number);
const pool = new Pool({ connectionString: process.env.TEST_DB, max: 20 });
const PASSWORD = 'kata-laluan-kuat';
const USERS = { 'admin@test.my': '11111111-1111-1111-1111-111111111111', 'lain@test.my': '22222222-2222-2222-2222-222222222222' };
const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
const token = (email) => `${b64({ alg: 'none' })}.${b64({ sub: USERS[email], exp: 4e9 })}.x`;

// Run fn as a visitor (uid null) or as a signed-in user
async function as(uid, fn) {
  const c = await pool.connect();
  try {
    await c.query('begin');
    await c.query(`set local role ${uid ? 'authenticated' : 'anon'}`);
    await c.query("select set_config('request.uid', $1, true)", [uid || '']);
    const r = await fn(c);
    await c.query('commit');
    return r;
  } catch (e) { await c.query('rollback'); throw e; } finally { c.release(); }
}

const json = (v) => (v !== null && typeof v === 'object' ? JSON.stringify(v) : v);
const OPS = { eq: '=', lt: '<' };

async function rest(uid, method, table, q, body, headers) {
  const args = [], cond = [];
  for (const [k, v] of q) {
    if (['select', 'order', 'limit', 'offset', 'columns', 'on_conflict'].includes(k)) continue;
    const [, op, val] = /^(\w+)\.(.*)$/s.exec(v);
    if (op === 'in') { args.push(val.slice(1, -1).split(',').map(x => x.replace(/"/g, ''))); cond.push(`t."${k}"::text = any($${args.length})`); }
    else { args.push(val); cond.push(`t."${k}" ${OPS[op]} $${args.length}`); }
  }
  const where = cond.length ? ` where ${cond.join(' and ')}` : '';
  return as(uid, async (c) => {
    if (method === 'GET') {
      const items = /order_items\(/.test(q.get('select'))
        ? `, (select coalesce(json_agg(i), '[]') from order_items i where i.order_id = t.id) as order_items` : '';
      const [col, dir] = (q.get('order') || '').split('.');
      const rows = (await c.query(`select t.*${items} from "${table}" t${where}${col ? ` order by "${col}" ${dir === 'desc' ? 'desc' : 'asc'}` : ''} limit ${+q.get('limit') || 1000} offset ${+q.get('offset') || 0}`, args)).rows;
      const n = (await c.query(`select count(*)::int n from "${table}" t${where}`, args)).rows[0].n;
      return { rows, n };
    }
    if (method === 'DELETE') return { rows: (await c.query(`delete from "${table}" t${where} returning *`, args)).rows };
    if (method === 'PATCH') {
      const set = Object.entries(body).map(([k, v]) => { args.push(json(v)); return `"${k}" = $${args.length}`; });
      return { rows: (await c.query(`update "${table}" t set ${set}${where} returning *`, args)).rows };
    }
    const upsert = /merge-duplicates/.test(headers.prefer || ''), rows = [];
    for (const row of [].concat(body)) {
      const ks = Object.keys(row), pk = table === 'settings' ? 'key' : 'id';
      const vals = ks.map(k => (Array.isArray(row[k]) ? row[k] : k === 'value' ? JSON.stringify(row[k]) : json(row[k])));
      rows.push(...(await c.query(`insert into "${table}" (${ks.map(k => `"${k}"`)}) values (${ks.map((_, i) => `$${i + 1}`)})${upsert ? ` on conflict (${pk}) do update set ${ks.map(k => `"${k}" = excluded."${k}"`)}` : ''} returning *`, vals)).rows);
    }
    return { rows };
  });
}

const start = (port) => new Promise((ready) => {
  const server = http.createServer(async (req, res) => {
    let raw = ''; for await (const x of req) raw += x;
    const u = new URL(req.url, 'http://x');
    const send = (code, body, extra = {}) => {
      res.writeHead(code, { 'content-type': 'application/json', ...extra });
      res.end(body === undefined ? '' : JSON.stringify(body));
    };
    try {
      const jwt = (req.headers.authorization || '').split('.')[1];
      const uid = jwt ? JSON.parse(Buffer.from(jwt, 'base64url')).sub : null;
      const user = (id) => ({ id, aud: 'authenticated', email: Object.keys(USERS).find(e => USERS[e] === id) });
      let m;
      if (u.pathname === '/auth/v1/token') {
        const { email, password } = JSON.parse(raw);
        if (!USERS[email] || password !== PASSWORD) return send(400, { code: 'invalid_credentials', msg: 'Invalid login credentials' }, { 'x-supabase-api-version': '2024-01-01' });
        return send(200, { access_token: token(email), token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(Date.now() / 1000) + 3600, refresh_token: 'r', user: user(USERS[email]) });
      }
      if (u.pathname === '/auth/v1/logout') return send(204);
      if (u.pathname === '/auth/v1/user') return send(200, user(uid));
      if ((m = /^\/rest\/v1\/rpc\/(\w+)$/.exec(u.pathname))) {
        const p = raw ? JSON.parse(raw) : {}, ks = Object.keys(p);
        const r = await as(uid, c => c.query(`select public.${m[1]}(${ks.map((k, i) => `${k} => $${i + 1}`)}) v`, ks.map(k => json(p[k]))));
        return send(200, r.rows[0].v === '' ? null : r.rows[0].v);
      }
      if ((m = /^\/rest\/v1\/(\w+)$/.exec(u.pathname))) {
        const { rows, n } = await rest(uid, req.method, m[1], u.searchParams, raw && JSON.parse(raw), req.headers);
        const single = /vnd.pgrst.object/.test(req.headers.accept || '');
        return send(200, single ? rows[0] : rows, { 'content-range': `0-${rows.length}/${n ?? '*'}` });
      }
      const f = path.join(__dirname, '../dist', u.pathname === '/' ? 'index.html' : path.normalize(u.pathname));
      res.writeHead(200, { 'content-type': f.endsWith('js') ? 'text/javascript' : 'text/html' });
      res.end(fs.readFileSync(f));
    } catch (e) {
      if (process.env.DBG) console.log('  !', req.method, req.url.slice(0, 90), e.message);
      send(e.code === '42501' ? 403 : 400, { code: e.code || 'x', message: e.message });
    }
  }).listen(port, () => ready(server));
});
module.exports = { pool, as, start, USERS, PASSWORD };
