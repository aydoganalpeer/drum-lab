// Davul Pratik offline cache: the app's own files are fetched fresh when online
// (so updates show at once) and served from the cache when offline.
// The page and the data are always revalidated with the server (cache: no-cache): GitHub Pages lets
// browsers keep files 10 minutes, and a just-published fix must not wait for that.
const C='davul-pratik-v1';
const CORE=['./','exercises.json','theory.json','manifest.webmanifest','icons/icon-192.png','sounds/crash.mp3','sounds/crash2.mp3','sounds/hh-acc.mp3','sounds/hh-closed.mp3','sounds/hh-closed2.mp3','sounds/hh-open.mp3','sounds/hh-pedal.mp3','sounds/hh-soft.mp3','sounds/kick.mp3','sounds/ride-2.mp3','sounds/ride-acc.mp3','sounds/ride.mp3','sounds/snare-2.mp3','sounds/snare-acc.mp3','sounds/snare-acc2.mp3','sounds/snare-ghost.mp3','sounds/snare-tap.mp3','sounds/snare-tap2.mp3','sounds/snare.mp3','sounds/tom-floor.mp3','sounds/tom-hi.mp3','sounds/tom-mid.mp3'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>Promise.all(CORE.map(u=>c.add(u).catch(()=>{})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  const own=u.origin===location.origin,lib=/^(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)$/.test(u.host);
  if(!own&&!lib)return; // YouTube and everything else goes straight to the network
  if(own&&/\.(mp4|webm|m4a)$/.test(u.pathname))return; // videos: straight to the network (Safari asks for byte ranges)
  const put=res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res};
  if(own){
    const fresh=r.mode==='navigate'||u.pathname.endsWith('/')||/\.(html|json|js|txt|webmanifest)$/.test(u.pathname);
    e.respondWith(fetch(fresh?new Request(u.href,{cache:'no-cache',credentials:'same-origin'}):r).then(put).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||(r.mode==='navigate'?caches.match('./'):null)).then(m=>m||Response.error())));
  }else{
    e.respondWith(caches.match(r).then(m=>{const net=fetch(r).then(put).catch(()=>m||Response.error());return m||net}));
  }
});
