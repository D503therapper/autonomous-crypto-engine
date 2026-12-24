// Keeps 20 Trucking opening with no signal. Newest copy first, saved copy when offline.
const C='twenty-trucking-4';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','index.html','manifest.json','icon-192.png','icon-180.png'].map(u=>new Request(u,{cache:'reload'})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('twenty-trucking-')&&n!==C).map(n=>caches.delete(n)))).then(()=>clients.claim())));
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET'||q.url.includes('.workers.dev'))return;
 const saved=()=>caches.match(q,{ignoreSearch:true}),net=fetch(q.url.startsWith(self.location.origin)?new Request(q.url,{cache:'no-cache'}):q).then(r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open(C).then(c=>c.put(q,k)))}return r});
 e.waitUntil(net.catch(()=>{}));
 // weak signal: after 3 seconds use the saved copy, and pick up the new one next time
 e.respondWith(Promise.race([net,new Promise(r=>setTimeout(r,3000)).then(saved)]).then(r=>r||net).catch(()=>saved().then(r=>r||Response.error())))});
