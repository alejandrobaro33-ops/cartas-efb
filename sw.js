const SHELL=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','precache.json','salt.json','db.bin','aip/data.json'];
const BASE=new URL('./',self.registration.scope).pathname;const rel=u=>new URL(u).pathname.slice(BASE.length);
self.addEventListener('install',e=>{self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(self.clients.claim())});
async function sync(){const r=await fetch('precache.json',{cache:'no-store'});const pc=await r.clone().json();
 const c=await caches.open('efb');const have=new Set((await c.keys()).map(q=>rel(q.url)));
 for(const s of SHELL){const x=await fetch(s,{cache:'no-store'});if(x.ok)await c.put(s,x)}
 let i=0;for(const f of pc.files){if(!have.has(f)){const x=await fetch(f);if(x.ok)await c.put(f,x)}i++;if(i%25==0)post({t:'p',i,n:pc.files.length})}
 const keep=new Set(pc.files);for(const q of await c.keys()){const k=rel(q.url);if((k.startsWith('b/')||(k.startsWith('aip/')&&k.endsWith('.jpg')))&&!keep.has(k))await c.delete(q)}
 await c.put('precache.json',r);post({t:'done',v:pc.v})}
async function post(m){for(const cl of await self.clients.matchAll())cl.postMessage(m)}
self.addEventListener('message',e=>{if(e.data==='sync')e.waitUntil(sync().catch(err=>post({t:'err',e:String(err)})))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(u.origin!==location.origin)return;
 e.respondWith(caches.open('efb').then(async c=>{const k=u.pathname.endsWith('/')?'./':u.pathname.split('/').slice(-2).join('/').replace(/^[^/]*\/(?!.*\/)/,m=>m.startsWith('b/')?m:'');const hit=await c.match(e.request,{ignoreSearch:true});
  if(e.request.mode==='navigate'){try{const r=await fetch(e.request);if(r.ok){c.put('./',r.clone());return r}}catch(_){} return hit||c.match('./')||c.match('index.html')}
  if(hit)return hit;try{const r=await fetch(e.request);if(r.ok&&(u.pathname.includes('/b/')||u.pathname.includes('/aip/')))c.put(e.request,r.clone());return r}catch(_){return new Response('',{status:504})}}))});
