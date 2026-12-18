// SkyAngel Service Worker: App und Karten offline verfügbar, Winddaten frisch wenn online
const V='skyangel-75d3f4ff8b';
const CORE=['./','index.html','basemap.json','nature.json','airspace.json','wind.json','manifest.webmanifest','icons/icon-180.png','icons/icon-192.png','icons/icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
 const p=u.pathname.split('/').pop();
 if(p==='wind.json'||p===''||p==='index.html'){ // erst Netz, sonst Cache
  e.respondWith(fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open(V).then(ca=>ca.put(p==='wind.json'?'wind.json':'index.html',c))}return r}).catch(()=>caches.match(p==='wind.json'?'wind.json':'index.html')));return}
 e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
