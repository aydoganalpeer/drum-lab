/* Müzik defteri: internetsiz açılma (yalnız GitHub sürümünde kaydolur; Claude'daki sürümde servis çalışanı yoktur).
   Sayfa ve kod internet varken hep ağdan gelir (yeni sürüm hemen görünsün); ağ 4 saniyede cevap vermezse ya da yoksa önbellekten.
   Enstrüman sesleri önbellekten. Yalnız kendi önbelleğine dokunur: aynı adresteki öteki uygulamaların (Drum Lab) önbelleği ona ait.
   CORE listesini elle yazma: node dev/sw-list.js üretir, node dev/run-checks.js dosyalarla aynı olduğunu denetler. */
const C='muzik-defteri-v1';
const CORE=["./","manifest.webmanifest","app.js","checks.js","hum.js","lame.min.js","leadsheet.js","sound.js","tap.js","theory.js","dev/last-run.json","icons/apple-touch-icon.png","icons/icon-192.png","icons/icon-512.png","icons/icon-maskable-512.png","s/b_A1.mp3","s/b_As0.mp3","s/b_B2.mp3","s/b_C1.mp3","s/b_Cs2.mp3","s/b_E0.mp3","s/b_E1.mp3","s/b_E2.mp3","s/b_Fs1.mp3","s/b_G0.mp3","s/b_Gs2.mp3","s/crash_1_1.mp3","s/crash_3_1.mp3","s/e_As2.mp3","s/e_As3.mp3","s/e_As4.mp3","s/e_As5.mp3","s/e_Cs3.mp3","s/e_Cs4.mp3","s/e_Cs5.mp3","s/e_Cs6.mp3","s/e_E2.mp3","s/e_E3.mp3","s/e_E4.mp3","s/e_E5.mp3","s/e_G2.mp3","s/e_G3.mp3","s/e_G4.mp3","s/e_G5.mp3","s/fc_1.mp3","s/fd_1_1.mp3","s/fd_1_2.mp3","s/fd_2_1.mp3","s/fd_2_2.mp3","s/fe_1.mp3","s/fe_2.mp3","s/fh_1.mp3","s/fh_2.mp3","s/fl_1.mp3","s/fl_2.mp3","s/fp_1.mp3","s/fr_1_1.mp3","s/fr_1_2.mp3","s/fr_2_1.mp3","s/fr_2_2.mp3","s/fs_1_1.mp3","s/fs_1_2.mp3","s/fs_2_1.mp3","s/fs_2_2.mp3","s/fs_3_1.mp3","s/fs_3_2.mp3","s/g_As2.mp3","s/g_As3.mp3","s/g_As4.mp3","s/g_Cs3.mp3","s/g_Cs4.mp3","s/g_Cs5.mp3","s/g_E3.mp3","s/g_E4.mp3","s/g_E5.mp3","s/g_G2.mp3","s/g_G3.mp3","s/g_G4.mp3","s/hh_1_1.mp3","s/hh_2_1.mp3","s/hh_2_2.mp3","s/hh_3_1.mp3","s/hh_3_2.mp3","s/hh_4_1.mp3","s/ht_14.mp3","s/ht_4.mp3","s/ht_9.mp3","s/k_A1.mp3","s/k_A2.mp3","s/k_A3.mp3","s/k_C2.mp3","s/k_C3.mp3","s/k_C4.mp3","s/k_Ds1.mp3","s/k_Ds2.mp3","s/k_Ds3.mp3","s/k_Ds4.mp3","s/k_Fs1.mp3","s/k_Fs2.mp3","s/k_Fs3.mp3","s/kick_1.mp3","s/kick_2.mp3","s/kick_3.mp3","s/kick_4.mp3","s/lt_14.mp3","s/lt_4.mp3","s/lt_9.mp3","s/p_C1.mp3","s/p_C2.mp3","s/p_C3.mp3","s/p_C4.mp3","s/p_C5.mp3","s/p_C6.mp3","s/p_E1.mp3","s/p_E2.mp3","s/p_E3.mp3","s/p_E4.mp3","s/p_E5.mp3","s/p_E6.mp3","s/p_Gs1.mp3","s/p_Gs2.mp3","s/p_Gs3.mp3","s/p_Gs4.mp3","s/p_Gs5.mp3","s/p_Gs6.mp3","s/ped_1_1.mp3","s/ped_2_1.mp3","s/ride_1_1.mp3","s/ride_1_2.mp3","s/ride_2_1.mp3","s/ride_2_2.mp3","s/ride_3_1.mp3","s/ride_3_2.mp3","s/rim_13.mp3","s/rim_8.mp3","s/sn_16.mp3","s/sn_24.mp3","s/sn_32.mp3","s/sn_4.mp3","s/sn_9.mp3","s/t_As2.mp3","s/t_As3.mp3","s/t_As4.mp3","s/t_C3.mp3","s/t_C4.mp3","s/t_C5.mp3","s/t_D3.mp3","s/t_D4.mp3","s/t_D5.mp3","s/t_E3.mp3","s/t_E4.mp3","s/t_E5.mp3","s/t_Fs3.mp3","s/t_Fs4.mp3","s/t_Fs5.mp3","s/t_Gs2.mp3","s/t_Gs3.mp3","s/t_Gs4.mp3","s/t_Gs5.mp3","s/v_A2.mp3","s/v_A4.mp3","s/v_B3.mp3","s/v_C3.mp3","s/v_C5.mp3","s/v_D4.mp3","s/v_E3.mp3","s/v_E5.mp3","s/v_F2.mp3","s/v_F4.mp3","s/v_G3.mp3"];
const box=()=>caches.open(C);
const get=u=>fetch(new Request(u,{cache:'no-cache'}));
/* eksik dosyaları indirir; önbellek silinmişse (başka bir uygulamanın güncellemesi silebilir) kendini onarır */
async function warm(){const c=await box();let have=0;await Promise.all(CORE.map(async u=>{if(await c.match(u)){have++;return}try{const r=await get(u);if(r.ok){await c.put(u,r);have++}}catch(e){}}));return{need:CORE.length,have}}
async function status(){const c=await box();let have=0;for(const u of CORE)if(await c.match(u))have++;return{need:CORE.length,have}}
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(warm())});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('muzik-defteri-')&&k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('message',e=>{const t=e.data&&e.data.t;if(t!=='warm'&&t!=='status')return;e.waitUntil((t==='warm'?warm():status()).then(x=>{e.ports&&e.ports[0]&&e.ports[0].postMessage(x)}))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url),sc=new URL(self.registration.scope);
  const own=u.origin===location.origin&&u.pathname.startsWith(sc.pathname),font=/^fonts\.(googleapis|gstatic)\.com$/.test(u.host);
  if(!own&&!font)return;
  const put=res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();e.waitUntil(box().then(c=>c.put(r,cp)).catch(()=>{}))}return res};
  const hit=()=>box().then(c=>c.match(r,{ignoreSearch:true}).then(m=>m||(r.mode==='navigate'?c.match(sc.href):undefined)));
  if(font){e.respondWith(hit().then(m=>{const net=fetch(r).then(put).catch(()=>m||Response.error());return m||net}));return}
  if(/\.mp3$/.test(u.pathname)){e.respondWith(hit().then(m=>m||fetch(r).then(put)));return}
  e.respondWith(new Promise((yes,no)=>{let done=false;const fin=x=>{if(!done){done=true;x?yes(x):no(new TypeError('offline'))}};
    const slow=setTimeout(()=>hit().then(m=>{m&&fin(m)}),4000);
    fetch(new Request(u.href,{cache:'no-cache',credentials:'same-origin'})).then(put).then(res=>{clearTimeout(slow);fin(res)},()=>{clearTimeout(slow);hit().then(fin)})}));
});
