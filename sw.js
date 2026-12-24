// 화면과 문제를 폰에 저장해 인터넷 없이도 열리게 한다.
// 화면(index.html)은 새것을 먼저 받고, 1.5초 안에 안 오면 저장본을 쓴다. ?v= 번호가 이 번호와 같은 파일은 바뀔 일이 없으니 저장본을 바로 쓴다.
// 고칠 때마다 이 번호와 index.html의 ?v= 번호를 함께 올린다.
// 캐시는 앱별이 아니라 주소(origin) 단위라서, 지울 때 내 접두어(tesuji-)만 지운다.
const NO='6',V='tesuji-v'+NO;
const SHELL=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png','./lessons.js','./data.js','./data2.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL.map(u=>new Request(u,{cache:'reload'})))));self.skipWaiting()});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('tesuji-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
// 저장본은 설치할 때 한 벌로만 받는다. 도중에 받은 파일을 끼워 넣지 않아야 새 화면과 옛 문제가 섞이지 않는다.
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
 const saved=()=>caches.open(V).then(c=>c.match(e.request,{ignoreSearch:true})),net=()=>fetch(e.request,{cache:'no-cache'});
 if(u.searchParams.get('v')===NO)return e.respondWith(saved().then(r=>r||net()));
 const late=new Promise(ok=>setTimeout(async()=>{const r=await saved();if(r)ok(r)},1500));
 e.respondWith(Promise.race([net(),late]).catch(async()=>(await saved())||Response.error()));
});
