// Davul çalışma: offline cache. Page and code fresh when online, kit sounds and libraries from the cache.
const C='davul-calisma-v1';
const CORE=['./','manifest.webmanifest','icons/icon-192.png','icons/apple-touch-icon.png','kit/crash_crash_vl2_rr1.mp3','kit/crash_crash_vl3_rr1.mp3','kit/hh_closed_vl1_rr1.mp3','kit/hh_closed_vl2_rr1.mp3','kit/hh_closed_vl2_rr2.mp3','kit/hh_closed_vl3_rr1.mp3','kit/hh_open_vl2_rr1.mp3','kit/hh_open_vl3_rr1.mp3','kit/hh_pedal_vl2_rr1.mp3','kit/hh_pedal_vl2_rr2.mp3','kit/hh_pedal_vl3_rr1.mp3','kit/hh_splash_rr1.mp3','kit/htom_center_vl14.mp3','kit/htom_center_vl4.mp3','kit/htom_center_vl9.mp3','kit/kick_snon_vl1_rr1.mp3','kit/kick_snon_vl2_rr1.mp3','kit/kick_snon_vl3_rr1.mp3','kit/kick_snon_vl4_rr1.mp3','kit/ltom_center_vl14.mp3','kit/ltom_center_vl4.mp3','kit/ltom_center_vl9.mp3','kit/ltom_crossstick_vl6.mp3','kit/ride_bell_vl2_rr1.mp3','kit/ride_ride_vl1_rr1.mp3','kit/ride_ride_vl1_rr2.mp3','kit/ride_ride_vl2_rr1.mp3','kit/ride_ride_vl2_rr2.mp3','kit/ride_ride_vl3_rr1.mp3','kit/snare_buzz_vl4.mp3','kit/snare_buzz_vl9.mp3','kit/snare_center_vl13.mp3','kit/snare_center_vl22.mp3','kit/snare_center_vl23.mp3','kit/snare_center_vl31.mp3','kit/snare_center_vl5.mp3','kit/snare_crossstick_vl13.mp3','kit/snare_crossstick_vl6.mp3','kit/snare_rimshot_vl11.mp3','kit/snare_rimshot_vl5.mp3'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>Promise.all(CORE.map(u=>c.add(u).catch(()=>{})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('davul-calisma-')&&k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  const scope=new URL(self.registration.scope);
  const own=u.origin===location.origin&&u.pathname.startsWith(scope.pathname),lib=/^(cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)$/.test(u.host);
  if(!own&&!lib)return;
  const put=res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res};
  if(own&&!/\.mp3$/.test(u.pathname)){
    e.respondWith(fetch(new Request(u.href,{cache:'no-cache',credentials:'same-origin'})).then(put).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||(r.mode==='navigate'?caches.match('./'):null)).then(m=>m||Response.error())));
  }else{
    e.respondWith(caches.match(r).then(m=>m||fetch(r).then(put)).catch(()=>Response.error()));
  }
});
