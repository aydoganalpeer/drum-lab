/* Ses motoru: örnekler (CC0: Virtuosity Drums, VCSL, VSCO 2 CE, Karoryfer Black And Green Guitars), yedek sentez, ileriye dönük zamanlayıcı. */
const S=(()=>{
const pn=[],pc={C:0,E:4,Gs:8};for(let o=1;o<7;o++)for(const n in pc)pn.push(['p_'+n+o,12*(o+1)+pc[n]]);
const MEL={piano:pn,vibe:[['F2',53],['A2',57],['C3',60],['E3',64],['G3',67],['B3',71],['D4',74],['F4',77],['A4',81],['C5',84],['E5',88]].map(a=>['v_'+a[0],a[1]]),
 bass:[['E0',28],['G0',31],['As0',34],['C1',36],['E1',40],['Fs1',42],['A1',45],['Cs2',49],['E2',52],['Gs2',56],['B2',59]].map(a=>['b_'+a[0],a[1]]),
 gtr:[['G2',43],['As2',46],['Cs3',49],['E3',52],['G3',55],['As3',58],['Cs4',61],['E4',64],['G4',67],['As4',70],['Cs5',73],['E5',76]].map(a=>['g_'+a[0],a[1]])};
const DRM={crash:[['crash_1_1'],['crash_1_1'],['crash_3_1']],ride:[['ride_1_1','ride_1_2'],['ride_2_1','ride_2_2'],['ride_3_1','ride_3_2']],hh:[['hh_1_1','hh_2_1'],['hh_2_1','hh_2_2','hh_3_1','hh_3_2'],['hh_4_1']],ped:[['ped_1_1'],['ped_2_1'],['ped_2_1']],ht:[['ht_4'],['ht_9'],['ht_14']],sn:[['sn_4','sn_9'],['sn_16','sn_24'],['sn_32']],rim:[['rim_8'],['rim_13'],['rim_13']],lt:[['lt_4'],['lt_9'],['lt_14']],kick:[['kick_1','kick_2'],['kick_3'],['kick_4']]};
const DG={crash:.42,ride:.4,hh:.26,ped:.26,ht:.6,sn:.5,rim:.42,lt:.7,kick:.85}, PAN={crash:-.35,ride:.35,hh:-.3,ped:-.3,ht:-.12,lt:.3,sn:0,rim:0,kick:0}, WET={m:.3,c:.26,b:.04,d:.13}, LV={m:.8,c:.42,b:.85,d:1};
const all=[...pn.filter(a=>a[1]>=44&&a[1]<=88),...MEL.bass].map(a=>a[0]).concat(Object.values(DRM).flat(2),pn.map(a=>a[0]),MEL.vibe.map(a=>a[0]),MEL.gtr.map(a=>a[0])).filter((x,i,a)=>a.indexOf(x)===i);
const LATE=.006;let ctx=null,G=null,buf={},loaded=0,rr={},vol={m:1,c:.8,b:.9,d:.8},onload=()=>{};
const live=new Set();
async function load(){let i=0;const D=new (self.OfflineAudioContext||self.webkitOfflineAudioContext)(1,1,44100);
  const one=async n=>{for(let k=0;k<3;k++)try{const r=await fetch('s/'+n+'.mp3');if(!r.ok)throw 0;const b=await r.arrayBuffer(),a=await new Promise((y,z)=>{const p=D.decodeAudioData(b,y,z);p&&p.then&&p.then(y,z)});const x=a.getChannelData(0);let pk=0;for(let j=0;j<x.length;j+=2)pk=Math.max(pk,Math.abs(x[j]));let s=0;while(s<x.length&&Math.abs(x[s])<pk*.03)s++;const o=Math.max(0,s/a.sampleRate-.002),N=Math.min(x.length,Math.floor((o+.25)*a.sampleRate));let p2=0,k=Math.floor(o*a.sampleRate);for(let j=k;j<N;j++)p2=Math.max(p2,Math.abs(x[j]));while(k<N&&Math.abs(x[k])<p2*.25)k++;const t=k/a.sampleRate-o;buf[n]={a,o,t,d:Math.max(0,t-LATE)};return}catch(e){await new Promise(r=>setTimeout(r,400*(k+1)))}};
  await Promise.all(Array.from({length:6},async()=>{while(i<all.length){await one(all[i++]);onload(++loaded,all.length)}}))}
let irc={};function ir(c){const sr=c.sampleRate;if(irc[sr])return irc[sr];const n=Math.floor(sr*2.6),b=c.createBuffer(2,n,sr);let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/1073741823.5-1;for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);let l=0;for(let i=0;i<n;i++){const t=i/n,k=.5-.42*t;l+=k*(rnd()-l);d[i]=l*Math.pow(1-t,3.2)*(i<sr*.012?i/(sr*.012):1)}}return irc[sr]=b}
function graph(c){const out=c.createGain(),cp=c.createDynamicsCompressor(),rv=c.createConvolver(),wet=c.createGain();out.gain.value=.9;cp.threshold.value=-8;cp.ratio.value=8;cp.attack.value=.003;cp.release.value=.18;rv.buffer=ir(c);wet.gain.value=1.1;rv.connect(wet);wet.connect(out);out.connect(cp);cp.connect(c.destination);const bus={};for(const k of'mcbd'){const g=c.createGain(),w=c.createGain();g.gain.value=LV[k]*vol[k];w.gain.value=WET[k];g.connect(out);g.connect(w);w.connect(rv);bus[k]=g}const x=c.createGain(),xg=c.createGain();xg.gain.value=.5;x.connect(xg);xg.connect(out);bus.x=x;
  /* gitarın pedalları: tempoya bağlı, iki kulağa sırayla giden, her turda koyulaşan delay; sonu uzun reverb'e karışır */
  const gi=c.createGain(),dA=c.createDelay(2),dB=c.createDelay(2),fb=c.createGain(),lo=c.createBiquadFilter(),ret=c.createGain(),wr=c.createGain(),gw=c.createGain();lo.type='lowpass';lo.frequency.value=1900;fb.gain.value=.46;ret.gain.value=.5;wr.gain.value=.5;gw.gain.value=.75;gi.connect(bus.c);gi.connect(gw);gw.connect(rv);
  const pan=(n,p)=>{if(!c.createStereoPanner)return n;const q=c.createStereoPanner();q.pan.value=p;n.connect(q);return q};gi.connect(dA);dA.connect(dB);dB.connect(lo);lo.connect(fb);fb.connect(dA);pan(dA,-.65).connect(ret);pan(dB,.65).connect(ret);const rc=c.createGain();rc.gain.value=LV.c;ret.connect(rc);rc.connect(out);ret.connect(wr);wr.connect(rv);
  const an=c.createAnalyser();an.fftSize=2048;ret.connect(an);
  return{c,out,bus,xg,gi,ret,an,echo(on){const n=c.currentTime;for(const[g,v,k]of[[ret.gain,.5,.25],[fb.gain,.46,.02]]){g.cancelScheduledValues(0);g.setTargetAtTime(on?v:0,n,on?.01:k)}},tempo(sp){const d=Math.min(1.9,Math.max(.18,9*sp));for(const n of[dA,dB])n.delayTime.setValueAtTime(d,c.currentTime)}}}
function ensure(){if(ctx&&ctx.state==='closed')ctx=null;if(!ctx){try{if(navigator.audioSession)navigator.audioSession.type='playback'}catch(e){}ctx=new (self.AudioContext||self.webkitAudioContext)({latencyHint:'interactive'});G=graph(ctx)}if(ctx.state!=='running')ctx.resume().catch(()=>{});return ctx}
function rebuild(){try{ctx&&ctx.close()}catch(e){}ctx=null;live.clear();return ensure()}
/* sessiz döngü: iPhone'da sessiz mod anahtarı açıkken de duyulsun */
let sil=null;function unmute(){if(sil||('audioSession' in navigator))return;const n=800,b=new Uint8Array(44+n),d=new DataView(b.buffer),w=(o,s)=>[...s].forEach((c,i)=>b[o+i]=c.charCodeAt(0));w(0,'RIFF');d.setUint32(4,36+n,true);w(8,'WAVEfmt ');d.setUint32(16,16,true);d.setUint16(20,1,true);d.setUint16(22,1,true);d.setUint32(24,8000,true);d.setUint32(28,8000,true);d.setUint16(32,1,true);d.setUint16(34,8,true);w(36,'data');d.setUint32(40,n,true);b.fill(128,44);sil=new Audio(URL.createObjectURL(new Blob([b],{type:'audio/wav'})));sil.loop=true;sil.play().catch(()=>{sil=null})}
const near=(set,m)=>{let b=null;for(const[n,k]of set)if(buf[n]&&(!b||Math.abs(k-m)<Math.abs(b[1]-m)))b=[n,k];return b&&(Math.abs(b[1]-m)<13||(m>b[1]&&m-b[1]<=24))?b:null};
function env(g,p,at,dur,v,a,r){g.setValueAtTime(0,at);g.linearRampToValueAtTime(v,at+a);const e=Math.max(at+a+.01,at+dur);g.setValueAtTime(v,e);g.setTargetAtTime(0,e,r/3)}
function osc(gr,e,at,dur,kind){const c=gr.c,g=c.createGain(),f=c.createBiquadFilter(),F=440*2**((e.n-69)/12),pad=kind==='pad',a=pad?.22:.03,r=pad?.9:.25,v=e.v*(pad?.11:.3);f.type='lowpass';f.frequency.value=pad?Math.min(2200,F*3.2):Math.min(5200,F*5);const L=[];for(const[t,d,w]of pad?[['sawtooth',-6,.5],['sawtooth',7,.5],['sine',0,.8]]:[['triangle',0,1],['sine',3,.5]]){const o=c.createOscillator(),q=c.createGain();o.type=t;o.frequency.value=F;o.detune.value=d;q.gain.value=w;o.connect(q);q.connect(f);if(!pad){const l=c.createOscillator(),z=c.createGain();l.frequency.value=5;z.gain.setValueAtTime(0,at);z.gain.linearRampToValueAtTime(9,at+.6);l.connect(z);z.connect(o.detune);l.start(at);L.push(l)}o.start(at);L.push(o)}f.connect(g);env(g.gain,0,at,dur,v,a,r);g.connect(gr.bus[e.k]);const end=at+Math.max(dur,a)+r*2.2;L.forEach(o=>o.stop(end));return{g,s:L,end}}
/* tek ses çal: e={k,n,v}, inst=enstrüman adı */
function voice(gr,e,at,dur,inst){const c=gr.c;
  if(e.k==='x'){const o=c.createOscillator(),g=c.createGain();o.frequency.value=e.n?1760:1175;g.gain.setValueAtTime(e.n?.5:.3,at);g.gain.exponentialRampToValueAtTime(.001,at+.05);o.connect(g);g.connect(gr.bus.x);o.start(at);o.stop(at+.06);return{g,s:[o],end:at+.06}}
  if(e.k==='d'){const L=DRM[e.n][e.v<.5?0:e.v>.77?2:1].filter(n=>buf[n]),g=c.createGain();let v=DG[e.n]*(e.v<.5?.45*(e.v/.4):e.v>.77?1.15:.75*(e.v/.65));
    if(!L.length){const b=c.createBuffer(1,2205,44100),d=b.getChannelData(0);for(let i=0;i<2205;i++)d[i]=(e.n==='kick'||e.n==='lt'||e.n==='ht'?Math.sin(i*(e.n==='kick'?.009:.02)*(1.6-i/2205)):Math.random()*2-1)*(1-i/2205)**3;const s=c.createBufferSource();s.buffer=b;g.gain.value=v*.6;s.connect(g);g.connect(gr.bus.d);s.start(at);return{g,s:[s],end:at+.06}}
    const i=rr[e.n]=((rr[e.n]??-1)+1),B=buf[L[i%L.length]],s=c.createBufferSource();s.buffer=B.a;s.playbackRate.value=1+((i*37)%7-3)*.0025;g.gain.value=v*(1+((i*53)%5-2)*.025);s.connect(g);let o=g;if(c.createStereoPanner){o=c.createStereoPanner();o.pan.value=PAN[e.n]||0;g.connect(o)}o.connect(gr.bus.d);const ts=at-B.d,t0=Math.max(ts,c.currentTime);s.start(t0,B.o+(t0-ts));return{g,s:[s],end:at+B.a.duration}}
  const set=e.k==='b'?'bass':inst;
  if(set==='gtr'){const b=near(MEL.gtr,e.n);if(!b)return osc(gr,e,at,dur,'pad');/* ses pedalı: vuruş duyulmaz, nota açılarak gelir, ağır ağır söner */
    const B=buf[b[0]],s=c.createBufferSource(),g=c.createGain(),rt=2**((e.n-b[1])/12),a=Math.max(.05,Math.min(.5,dur*.4)),r=1.5;s.buffer=B.a;s.playbackRate.value=rt;env(g.gain,0,at,dur,e.v*1.5,a,r);s.connect(g);let o=g;if(c.createStereoPanner){o=c.createStereoPanner();o.pan.value=((e.n*5)%7-3)*.11;g.connect(o)}o.connect(e.k==='c'?gr.gi:gr.bus[e.k]);s.start(at,B.o);const end=Math.min(at+dur+r*2,at+(B.a.duration-B.o)/rt);s.stop(end);return{g,s:[s],end}}
  if(set==='pad'||set==='soft')return osc(gr,e,at,dur,set);
  const b=near(MEL[set],e.n);if(!b)return osc(gr,e,at,dur,'soft');
  const B=buf[b[0]],s=c.createBufferSource(),g=c.createGain(),rt=2**((e.n-b[1])/12),r=set==='vibe'?.7:set==='bass'?.12:.3,v=e.v*(set==='vibe'?.62:set==='bass'?1.05:.95);s.buffer=B.a;s.playbackRate.value=rt;env(g.gain,0,at,dur,v,.002,r);s.connect(g);
  if(set==='piano'){const f=c.createBiquadFilter();f.type='lowpass';f.frequency.value=1200+e.v*e.v*9000;g.connect(f);f.connect(gr.bus[e.k])}else g.connect(gr.bus[e.k]);
  s.start(at,B.o);const end=Math.min(at+dur+r*2.4,at+B.a.duration/rt);s.stop(end);return{g,s:[s],end}}
const kill=(v,at,f=.02)=>{try{v.g.gain.cancelScheduledValues(at);v.g.gain.setTargetAtTime(0,at,f);v.s.forEach(o=>o.stop(at+f*6))}catch(e){}};
/* ---- çalıcı ---- */
let P=null,tm=null,onend=()=>{};
const lat=()=>ctx?(ctx.outputLatency||ctx.baseLatency||.01):0;
function pump(){if(!P)return;const c=ctx,now=c.currentTime,ah=document.hidden?1.6:.3;
  if(P.cnt.length&&P.cnt[0].at<now+ah){const e=P.cnt.shift();live.add({v:voice(G,{k:'x',n:e.n},Math.max(now,e.at)),at:e.at})}
  let guard=0;while(P&&guard++<4000){const L=P.ev.length;if(P.i>=L){if(!P.loop){if(now>P.t0+P.len*P.sp+.05){stop();onend()}return}if(!P.len)return;if(P.t0+P.len*P.sp>now+ah)return;P.t0+=P.len*P.sp;P.i=0;P.lap++;if(!L)return;continue}
    const e=P.ev[P.i],at=P.t0+e.t*P.sp;if(at>=now+ah)return;P.i++;if(at<now-.06)continue;const v=voice(G,e,Math.max(at,now),e.l*P.sp,e.k==='c'?P.cs:P.ms);live.add({v,at})}
  if(live.size>40)for(const x of live)if(x.v.end<now)live.delete(x)}
function start(o){stop();const c=ensure();unmute();const sp=60/o.bpm/12;P={...o,sp,t0:0,i:0,lap:0,cnt:[]};G.tempo(sp);G.echo(true);const base=c.currentTime+.07;const from=o.from||0;let t=base;if(o.count){o.count.forEach(([tk,n])=>P.cnt.push({at:base+tk*sp,n}));t=base+o.countLen*sp}P.t0=t-from*sp;P.i=P.ev.findIndex(e=>e.t>=from-.001);if(P.i<0)P.i=P.ev.length;clearInterval(tm);tm=setInterval(pump,25);pump();
  const c0=c.currentTime,me=P;setTimeout(()=>{if(P===me&&ctx.currentTime-c0<.05){rebuild();start({...o,count:null})}},700)}
function update(o){if(!P)return;const now=ctx.currentTime,edge=Math.max(now,now+.02);let tk=(now-P.t0)/P.sp;const sp=60/o.bpm/12;if(tk<0&&P.loop&&P.lap&&P.len){P.t0-=P.len*P.sp;P.lap--;tk+=P.len}/* off: ölçü döngüsünün bölüm içindeki başı. Döngü değişince çalan yer içindeyse sürer, değilse aynı vuruştan döngüye girer. */const cin=tk<0,od=cin?0:(P.off||0)-(o.off||0);if(o.len!==P.len||sp!==P.sp||od){tk+=od;if(P.loop&&o.len&&!cin)tk=((tk%o.len)+o.len)%o.len;P.t0=now-tk*sp}
  for(const x of live)if(x.at>edge){kill(x.v,now,.002);live.delete(x)}Object.assign(P,o,{sp});const lim=(edge-P.t0)/sp;P.i=P.ev.findIndex(e=>e.t>lim);if(P.i<0)P.i=P.ev.length}
function stop(){clearInterval(tm);tm=null;const was=P;P=null;if(ctx&&was){const n=ctx.currentTime;G.echo(false);for(const x of live)kill(x.v,n,.03);live.clear()}}
const pos=()=>{if(!P)return null;let t=(ctx.currentTime-lat()-P.t0)/P.sp;if(P.loop&&P.len&&t<0&&P.lap)t+=P.len;return t<0?t:t+(P.off||0)};
/* ---- elle çalma ---- */
const held={};
function on(id,e,inst){ensure();unmute();off(id);const v=voice(G,e,ctx.currentTime+.001,e.k==='d'?0:30,inst);held[id]=v}
function off(id){const v=held[id];if(!v)return;delete held[id];if(v.drum)return;kill(v,ctx.currentTime,.09)}
function hit(e,inst,dur=.9){ensure();unmute();return voice(G,e,ctx.currentTime+.001,dur,inst)}
function chord(ns,inst,dur=1.4,bass){ensure();unmute();if(inst==='gtr'){dur=Math.max(dur,2.4);if(!P)G.echo(true)}ns.forEach((n,i)=>voice(G,{k:'c',n,v:.6},ctx.currentTime+.002+i*.012,dur,inst));if(bass)voice(G,{k:'b',n:bass,v:.7},ctx.currentTime+.002,dur,'bass')}
function setVol(v){vol={...v};if(G)for(const k of'mcbd')G.bus[k].gain.setTargetAtTime(LV[k]*vol[k],ctx.currentTime,.02)}
async function render(ev,len,bpm,ms,cs,tail=3){const sp=60/bpm/12,sr=44100,c=new (self.OfflineAudioContext||self.webkitOfflineAudioContext)(2,Math.ceil((len*sp+tail)*sr),sr),g=graph(c);g.tempo(sp);for(const e of ev)voice(g,e,.02+e.t*sp,e.l*sp,e.k==='c'?cs:ms);return new Promise((y,z)=>{c.oncomplete=e=>y(e.renderedBuffer);const p=c.startRendering();p&&p.then&&p.then(y,z)})}
function drone(root,onoff){if(drone.v){kill(drone.v,ctx.currentTime,.3);drone.v=null}if(onoff){ensure();unmute();const at=ctx.currentTime+.01,a=osc(G,{k:'c',n:root,v:.95},at,3600,'pad'),b=osc(G,{k:'c',n:root+7,v:.4},at,3600,'pad');drone.v={g:{gain:{cancelScheduledValues(t){a.g.gain.cancelScheduledValues(t);b.g.gain.cancelScheduledValues(t)},setTargetAtTime(x,t,f){a.g.gain.setTargetAtTime(x,t,f);b.g.gain.setTargetAtTime(x,t,f)}}},s:[...a.s,...b.s]}}}
/* ---- kendini ölçme: zamanlama ---- */
const onsets=(d,sr,th)=>{const o=[];let last=-1e9;for(let i=0;i<d.length;i++)if(Math.abs(d[i])>th){if(i-last>sr*.1)o.push(i/sr);last=i}return o};
/* hesap doğru mu: eşit aralıklı tıklamalar ses dosyasında da örneği örneğine eşit aralıklı mı; davul sesleri vuruştan ne kadar sonra geliyor */
async function testOffline(){const a=await render([0,1,2,3].map(i=>({t:i*24,l:1,k:'x',n:1,v:1})),96,120,'piano','piano',.2),o=onsets(a.getChannelData(0),a.sampleRate,.02);if(o.length!==4)return{ok:false,note:'4 tıklamadan '+o.length+' tanesi duyuldu'};let w=0;for(let i=1;i<4;i++)w=Math.max(w,Math.abs(o[i]-o[i-1]-1));
  let mx=0,mn=1e9,wn='';const list=[];for(const n of new Set(Object.values(DRM).flat(2))){const B=buf[n];if(!B)continue;const t=(B.t-B.d)*1000;list.push([n,+(B.t*1000).toFixed(1),+t.toFixed(1)]);if(t>mx){mx=t;wn=n}mn=Math.min(mn,t)}
  return{ok:w<.0001&&mx<=LATE*1000+.5&&list.length>20,ms:w*1000,att:mx,spread:mx-mn,worst:wn,list}}
/* canlı hat: sessiz tıklamalar gerçek zamanlayıcıdan geçer; çıkışta, ses iş parçacığında, tam hangi anda çıktıkları ölçülür */
async function testLive(){const c=ensure();if(c.state!=='running')return{warn:true,note:'Ses kapalı. Ekrana bir kez dokunup yeniden dene.'};
  stop();const hits=[],z=c.createGain();z.gain.value=0;let node=null,exact=true;
  try{if(!testLive.mod)testLive.mod=c.audioWorklet.addModule('tap.js');await testLive.mod;node=new AudioWorkletNode(c,'tap');node.port.onmessage=e=>hits.push(e.data)}
  catch(e){testLive.mod=null;exact=false;if(!c.createScriptProcessor)return{warn:true,note:'Bu tarayıcıda ölçülemiyor.'};const sr=c.sampleRate;let pos=0,last=-1e9;node=c.createScriptProcessor(1024,1,1);node.onaudioprocess=e=>{const d=e.inputBuffer.getChannelData(0);for(let i=0;i<d.length;i++)if(Math.abs(d[i])>.02){const k=pos+i;if(k-last>sr*.1)hits.push(k/sr);last=k}pos+=d.length}}
  G.bus.x.connect(node);node.connect(z);z.connect(c.destination);const g0=G.xg.gain.value;G.xg.gain.value=0;
  const n=9,bpm=150,ev=Array.from({length:n},(_,i)=>({t:i*12,l:1,k:'x',n:i%4?0:1,v:1}));await new Promise(r=>setTimeout(r,80));
  start({ev,len:n*12,loop:false,bpm,ms:'piano',cs:'piano'});const t0=P.t0,sp=P.sp;await new Promise(r=>{const a=performance.now(),iv=setInterval(()=>{if(!P||performance.now()-a>8000){clearInterval(iv);r()}},50)});await new Promise(r=>setTimeout(r,250));
  stop();try{G.bus.x.disconnect(node);node.disconnect();z.disconnect()}catch(e){}if(node.port)node.port.onmessage=null;else node.onaudioprocess=null;G.xg.gain.value=g0;
  let w=0;if(exact)hits.forEach((h,i)=>{w=Math.max(w,Math.abs(h-(t0+i*12*sp)))});else for(let i=1;i<hits.length;i++)w=Math.max(w,Math.abs(hits[i]-hits[i-1]-60/bpm));
  return{ok:hits.length===n&&w<(exact?.001:.003),n:hits.length,of:n,ms:w*1000,exact}}
const wake=()=>{if(ctx&&ctx.state!=='running'&&ctx.state!=='closed')ctx.resume().catch(()=>{})};
if(typeof document!=='undefined'){document.addEventListener('visibilitychange',()=>{if(!document.hidden)wake();pump()});document.addEventListener('pointerdown',wake,true)}
return{echo(){if(!G)return 0;const d=new Float32Array(2048);G.an.getFloatTimeDomainData(d);return Math.sqrt(d.reduce((a,b)=>a+b*b,0)/2048)},testOffline,testLive,load,get ctx(){return ctx},ensure,start,update,stop,pos,lat,on,off,hit,chord,setVol,render,drone,get playing(){return !!P},get loaded(){return loaded},total:all.length,set onload(f){onload=f},set onend(f){onend=f},get P(){return P}}})();
