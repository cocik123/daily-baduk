// 화면과 문제를 폰에 저장해 인터넷 없이도 열리게 한다.
// 연결되면 새 파일을 먼저 받고, 4초 안에 안 오면 저장본을 쓴다. 고칠 때마다 이 번호와 ?v= 번호를 함께 올린다.
// 캐시는 앱별이 아니라 주소(origin) 단위라서, 지울 때 내 접두어(tesuji-)만 지운다.
const V='tesuji-v4';
const SHELL=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png','./lessons.js','./data.js','./data2.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:'reload'})))));self.skipWaiting()});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('tesuji-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
 if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
 const saved=()=>caches.open(V).then(c=>c.match(e.request,{ignoreSearch:true}));
 const net=fetch(e.request,{cache:'no-cache'}).then(async r=>{if(r.ok)(await caches.open(V)).put(e.request,r.clone());return r});
 e.waitUntil(net.catch(()=>{}));
 const late=new Promise(ok=>setTimeout(async()=>{const r=await saved();if(r)ok(r)},4000));
 e.respondWith(Promise.race([net,late]).catch(async()=>(await saved())||Response.error()));
});
