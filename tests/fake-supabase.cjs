// Minimal stand-in for Supabase (auth + REST) on top of a REAL Postgres, so the SQL rules themselves are tested.
const http=require('http'),fs=require('fs'),path=require('path'),{Pool}=require('pg');
const pool=new Pool({host:'localhost',port:54398,user:'postgres',database:'shop',max:20});
const users={'admin@x.my':{id:'11111111-1111-1111-1111-111111111111',pw:'kata-laluan-kuat'},'lain@x.my':{id:'22222222-2222-2222-2222-222222222222',pw:'kata-laluan-kuat'}};
async function as(auth,fn){const m=/fake\.(.*)\.x$/.exec(auth||'');const c=await pool.connect();try{await c.query('begin');await c.query(`set local role ${m?'authenticated':'anon'}`);await c.query("select set_config('request.uid',$1,true)",[m?users[Buffer.from(m[1],'base64url').toString().split('|')[0]].id:'']);const r=await fn(c);await c.query('commit');return r}catch(e){await c.query('rollback');throw e}finally{c.release()}}
const b64=o=>Buffer.from(JSON.stringify(o)).toString('base64url');
exports.pool=pool;exports.as=as;exports.bearer=e=>'Bearer fake.'+Buffer.from(e+'|').toString('base64url')+'.x';
exports.start=()=>new Promise(r=>http.createServer(async(q,s)=>{let b='';for await(const x of q)b+=x;const u=new URL(q.url,'http://x');const H={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*','content-type':'application/json'};const out=(c,o)=>{s.writeHead(c,H);s.end(o===undefined?'':JSON.stringify(o))};
if(q.method==='OPTIONS')return out(200,{});
try{if(u.pathname==='/auth/v1/token'){const j=JSON.parse(b),k=users[j.email];if(!k||k.pw!==j.password)return out(400,{code:'invalid_credentials',msg:'Invalid login credentials'});const tok='fake.'+Buffer.from(j.email+'|').toString('base64url')+'.x';return out(200,{access_token:tok,token_type:'bearer',expires_in:3600,expires_at:Math.floor(Date.now()/1000)+3600,refresh_token:'r',user:{id:k.id,email:j.email,aud:'authenticated'}})}
if(u.pathname==='/auth/v1/logout')return out(204);
if(u.pathname==='/auth/v1/user')return out(200,{id:users['admin@x.my'].id,email:'admin@x.my',aud:'authenticated'});
const a=q.headers.authorization;let m;
if(m=/^\/rest\/v1\/rpc\/(\w+)$/.exec(u.pathname)){const p=b?JSON.parse(b):{};const ks=Object.keys(p);const r=await as(a,c=>c.query(`select public.${m[1]}(${ks.map((k,i)=>`${k} => $${i+1}`)}) v`,ks.map(k=>p[k]&&typeof p[k]==='object'?JSON.stringify(p[k]):p[k])));return out(200,r.rows[0].v)}
if(u.pathname==='/rest/v1/tilapia_kv'){if(q.method==='GET'){const r=await as(a,c=>c.query('select value from tilapia_kv where key=$1',[u.searchParams.get('key').slice(3)]));return out(200,r.rows)}
const j=JSON.parse(b);await as(a,c=>c.query('insert into tilapia_kv(key,value,updated_at) values($1,$2,$3) on conflict(key) do update set value=excluded.value,updated_at=excluded.updated_at',[j.key,JSON.stringify(j.value),j.updated_at]));return out(201)}
let f=path.join(__dirname,'dist',u.pathname==='/'?'index.html':u.pathname);s.writeHead(200,{'content-type':f.endsWith('js')?'text/javascript':'text/html'});s.end(fs.readFileSync(f))}catch(e){out(e.code==='42501'?401:400,{code:e.code||'x',message:e.message,details:null,hint:null})}}).listen(54399,r));
