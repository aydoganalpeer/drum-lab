/* Mırıldanmadan notaya: perde takibi (YIN), nota ayırma, tona ve ölçüye oturtma. DOM yok. */
const H=(()=>{
const med=a=>{const b=[...a].sort((x,y)=>x-y);return b[b.length>>1]};
/* ---- süzgeçler ---- */
function biq(x,b0,b1,b2,a1,a2){const y=new Float32Array(x.length);let z1=0,z2=0;for(let i=0;i<x.length;i++){const v=x[i],o=b0*v+z1;z1=b1*v-a1*o+z2;z2=b2*v-a2*o;y[i]=o}return y}
function lp(x,sr,fc,q){const w=2*Math.PI*fc/sr,al=Math.sin(w)/(2*q),c=Math.cos(w),a0=1+al;return biq(x,(1-c)/2/a0,(1-c)/a0,(1-c)/2/a0,-2*c/a0,(1-al)/a0)}
function bp(x,sr,fc,q){const w=2*Math.PI*fc/sr,al=Math.sin(w)/(2*q),c=Math.cos(w),a0=1+al;return biq(x,al/a0,0,-al/a0,-2*c/a0,(1-al)/a0)}
/* ses bandı: 3 kHz üstü (kayıt tıkı orada) süzülür, ~22-24 kHz'e indirilir */
function voice(sig,rate){let y=sig;if(rate>12000)for(const q of[.5098,.6013,.9,2.5629])y=lp(y,rate,Math.min(3000,rate*.42),q);const f=Math.max(1,Math.floor(rate/22050));if(f===1)return[y,rate];const n=Math.floor(y.length/f),z=new Float32Array(n);for(let i=0;i<n;i++)z[i]=y[i*f];return[z,rate/f]}
/* ses -> özellikler: 10 ms'de perde (f, kesirli MIDI; 0 = sessiz), 5 ms'de dört bantta enerji */
function feat(sig,rate){
  const[y,sr]=voice(sig,rate),W=Math.round(.034*sr),hop=Math.round(.01*sr),lo=Math.floor(sr/2400),hi=Math.ceil(sr/70),N=Math.max(0,Math.floor((y.length-W-hi)/hop));
  const f=new Float32Array(N),rms=new Float32Array(N),D=new Float32Array(hi+2);
  for(let i=0;i<N;i++){const o=i*hop;let e=0;for(let j=0;j<W;j++)e+=y[o+j]*y[o+j];rms[i]=Math.sqrt(e/W)}
  const sr2=[...rms].sort((a,b)=>a-b),pk=sr2[Math.floor(N*.95)]||0,nz=sr2[Math.floor(N*.08)]||0,th=Math.max(pk*.07,nz*2.2<pk*.4?nz*2.2:0,.0008);
  for(let i=0;i<N;i++){if(rms[i]<th)continue;const o=i*hop;let sum=0,best=-1;D[0]=1;
    for(let t=1;t<=hi;t++){let d=0;for(let j=0;j<W;j++){const z=y[o+j]-y[o+j+t];d+=z*z}sum+=d;D[t]=sum?d*t/sum:1;if(t>lo&&D[t-1]<.18&&D[t]>=D[t-1]){best=t-1;break}}
    if(best<0){let m=1;for(let t=lo;t<hi;t++)if(D[t]<m){m=D[t];best=t}if(m>.32)continue}
    const a=D[best-1],b=D[best],c=D[best+1],q=a+c-2*b,p=best+(q?(a-c)/(2*q):0);f[i]=69+12*Math.log2(sr/p/440)}
  for(let i=0;i<N;i++){if(!f[i])continue;const w=[];for(let j=Math.max(0,i-22);j<Math.min(N,i+23);j++)if(f[j])w.push(f[j]);if(w.length>8){const m=med(w);if(Math.abs(Math.abs(f[i]-m)-12)<1.2)f[i]+=f[i]<m?12:-12}}
  /* bant enerjileri: sesli ünsüzden ünlüye geçiş (na, la) toplam enerjide değil orta bantlarda görünür */
  const h5=Math.round(.005*sr),M=Math.floor(y.length/h5),FC=[230,620,1250,2250],L=[],k=Math.exp(-1/(.006*sr));
  for(const fc of FC){const z=bp(y,sr,fc,1.1),e=new Float32Array(M);let a=0;for(let i=0,j=0;i<z.length&&j<M;i++){a=a*k+z[i]*z[i]*(1-k);if((i+1)%h5===0)e[j++]=a}const s=[...e].sort((p,q)=>p-q),fl=Math.max(Math.min(s[Math.floor(M*.1)]*4,s[Math.floor(M*.9)]*.004),s[Math.floor(M*.97)]*2e-4,1e-10);for(let j=0;j<M;j++)e[j]=Math.log(e[j]+fl);L.push(e)}
  const odf=new Float32Array(M),lv=new Float32Array(M);for(let j=0;j<M;j++){let s=0,t=0;for(const e of L){if(j>2){const d=e[j]-e[j-3];if(d>0)s+=d}t+=Math.exp(e[j])}odf[j]=s;lv[j]=Math.log(t)}
  return{f,rms,N,odf,lv,M,L}}
/* ses -> [{s,d,m,k,c}] saniye, saniye, kesirli MIDI. Nota başı sesin atağından (ünlünün açıldığı an) ya da perdenin değiştiği andan alınır.
   k: e enerji atağı, p perde basamağı, v ses başlangıcı. Dönen dizinin .maybe alanı: emin olunamayan adaylar (ızgarayı bilen karar verir). */
function notes(sig,rate,dbg){
  const F=feat(sig,rate),{f,N,odf,lv,M,L}=F,h=.01,g=new Float32Array(N);
  for(let i=0;i<N;i++){if(!f[i])continue;const w=[];for(let j=Math.max(0,i-2);j<Math.min(N,i+3);j++)if(f[j])w.push(f[j]);if(w.length>=2)g[i]=med(w)}
  const runs=[];for(let i=0;i<N;){if(!g[i]){i++;continue}let j=i,last=i;while(j<N&&(g[j]||j-last<=3)){if(g[j])last=j;j++}runs.push([i,last+1]);i=last+1}
  const voicedIn=(a,b)=>{let n=0;for(let i=Math.max(0,a);i<Math.min(N,b);i++)if(g[i])n++;return n},firstV=(a,b)=>{for(let i=Math.max(0,a);i<Math.min(N,b);i++)if(g[i])return i;return-1};
  const C=[];
  /* enerji atakları. mr: orta bantların atağın hemen öncesine göre yükselişi (ünlünün açılması). vd: atağın hemen öncesi, daha öncesine göre ne kadar çukur.
     Kesin: sessizlikten sonra, kapanıştan sonra patlama, ya da çukurdan sonra belirgin açılma. Gerisi "belki". */
  for(let j=6;j<M-2;j++){const v=odf[j];if(v<1.2)continue;let mx=true;for(let z=j-6;z<=j+6;z++)if(z>=0&&z<M&&odf[z]>v){mx=false;break}if(!mx)continue;
    /* yalnız sesin bulunduğu bantlar sayılır (kapalı ağız mırıltısında ses yalnız alt bantlardadır); en az değişen bant dışarıda kalır (ünlü açılırken alt bant değişmez) */
    const rs=[],dp=[];let top=-1e9;const pk=[];for(let b=0;b<4;b++){let m=-1e9;for(let z=j;z<Math.min(M,j+20);z++)m=Math.max(m,L[b][z]);pk.push(m);top=Math.max(top,m)}
    for(let b=0;b<4;b++){if(pk[b]<top-3)continue;let pre=0;for(let z=j-5;z<=j-3;z++)pre+=L[b][Math.max(0,z)]/3;let c2=-1e9;for(let z=j;z<Math.min(M,j+9);z++)c2=Math.max(c2,L[b][z]);let hi=-1e9;for(let z=Math.max(0,j-40);z<j-8;z++)hi=Math.max(hi,L[b][z]);rs.push(c2-pre);dp.push(hi-pre)}
    const nA=rs.length,kk=Math.max(1,nA-1),avg=a=>3*a.sort((x,y)=>y-x).slice(0,kk).reduce((x,y)=>x+y,0)/kk,mr=avg(rs),vd=avg(dp),vN=v*4/nA;
    const t=(j-1)*.005,i=Math.round(t/h),as=voicedIn(i-9,i-1)<2,fv=firstV(i-1,i+17);if(fv<0)continue;
    let c=0;if(as||(vN>=4&&vd>=6)||(mr>=3.6&&vd>=3&&vN>=1.6))c=1;else if(mr>=1.8&&vd>=1.5)c=Math.min(.95,.3+.12*(mr-1.8)+.04*(vd-1.5));if(!c)continue;
    C.push({t,k:'e',w:v,mr,vd,as,c,fv})}
  /* perde basamakları */
  const stepAt=(i,r0,r1)=>{const A=[],B=[];for(let z=i-6;z<i;z++)if(z>=r0&&g[z])A.push(g[z]);for(let z=i+1;z<=i+6&&z<r1;z++)if(g[z])B.push(g[z]);if(A.length<4||B.length<4)return null;const a=med(A),b=med(B);return{a,b,d:Math.abs(b-a),sa:Math.max(...A)-Math.min(...A),sb:Math.max(...B)-Math.min(...B)}};
  for(const[r0,r1]of runs){let lastOn=r0;for(let i=r0+5;i<r1-4;i++){const s=stepAt(i,r0,r1);if(!s||s.d<.7)continue;if(s.sa>.9+s.d*.3||s.sb>.9+s.d*.3)continue;
      let best=true;for(let z=i-4;z<=i+4;z++){if(z===i)continue;const s2=stepAt(z,r0,r1);if(s2&&s2.d>s.d+1e-6&&!(s2.sa>.9+s2.d*.3||s2.sb>.9+s2.d*.3)){best=false;break}}if(!best)continue;
      const P=[],Nx=[];for(let z=Math.max(lastOn,i-30);z<i;z++)if(g[z])P.push(g[z]);for(let z=i+2;z<Math.min(r1,i+16);z++)if(g[z])Nx.push(g[z]);if(Nx.length<4||P.length<3||Math.abs(med(Nx)-med(P))<.6)continue;
      let c=i;const mid=(s.a+s.b)/2;for(let z=i-3;z<=i+3;z++)if(z>r0&&z<r1&&g[z-1]&&g[z]&&(g[z-1]-mid)*(g[z]-mid)<=0){c=z-.5;break}
      C.push({t:c*h,k:'p',w:s.d,c:1});lastOn=Math.round(c);i+=4}}
  for(const[r0]of runs)C.push({t:r0*h,k:'v',w:0,c:1,as:true,fv:r0});
  C.sort((a,b)=>a.t-b.t);
  /* Yakın adaylar tek başlangıçtır. Kural: patlamalı ünsüzde (t, k, d, b) nota başı patlamadır (davulcu "ta ka" derken vuruş odur);
     sesli ünsüzde (n, m, l) nota başı ünlünün açıldığı andır (orta bantların en çok yükseldiği atak); ataktan hemen sonraki perde oturması ayrı nota değildir. */
  const O=[],MB=[],used=new Set();
  for(let a=0;a<C.length;a++){const A=C[a];if(A.c<1||used.has(a))continue;const i0=Math.round(A.t/h),G=[];
    for(let b=a;b<C.length;b++){const c=C[b],dt=c.t-A.t;if(dt>=.17)break;if(dt<.1||(c.c>=1&&voicedIn(i0+1,Math.round(c.t/h)-1)<=1)||(c.k==='e'&&dt<.125)){if(dt>=.1&&c.c>=1&&c.k==='p')continue;G.push(b)}}
    const E=G.map(b=>C[b]).filter(c=>c.k==='e'),Es=E.filter(c=>c.c>=1);let r;
    if(!Es.length){r=A;if(A.k==='p'){if(O.length&&A.t-O[O.length-1].t<.11){G.forEach(b=>C[b].k==='p'&&used.add(b));continue}/* perde ünsüz sırasında değişir: zaman, ardından gelen açılmanınki */
        let best=null;for(const e of C)if(e.k==='e'&&e.t>A.t-.08&&e.t<A.t+.12&&(!best||e.mr>best.mr))best=e;if(best){r={...A,t:best.t};C.forEach((e,b)=>{if(e===best)used.add(b)})}}}
    else r=Es[0];
    for(const b of G){if(C[b].c>=1||C[b].t<=r.t+.07)used.add(b)}for(let b=a;b<C.length&&C[b].t<r.t+.1;b++)if(C[b].t>r.t)used.add(b);
    O.push({...r,c:1,as:G.some(b=>C[b].as)})}
  O.sort((a,b)=>a.t-b.t);
  C.forEach((c,b)=>{if(c.c<1&&c.k==='e'&&!used.has(b)&&!O.some(o=>c.t-o.t<.1&&o.t-c.t<.07))MB.push(c)});
  const build=(On)=>{const out=[];for(let k=0;k<On.length;k++){const o=On[k],i0=Math.max(0,Math.round(o.t/h)),nx=k+1<On.length?Math.round(On[k+1].t/h):N;let i1=i0;const w=[];for(let i=i0;i<Math.min(N,nx);i++)if(g[i]){w.push(g[i]);i1=i+1}
      if(w.length<4){const p=out[out.length-1];continue}
      const sk=Math.min(6,Math.floor(w.length*.3)),core=w.length>5?w.slice(sk,Math.max(sk+3,w.length-1)):w;out.push({s:o.t,d:Math.max(.03,i1*h+.015-o.t),m:med(core),k:o.k,c:o.c,w:o.w})}return out};
  const r=build(O);
  /* emin olunamayanlar: yalnız bir notanın içinde, kenarlardan uzakta kalanlar aday */
  r.maybe=MB.filter(c=>r.some(n=>c.t>n.s+.1&&c.t<n.s+n.d-.05)).map(c=>({t:c.t,c:c.c,mr:c.mr,vd:c.vd}));
  r.split=(times)=>{const On=[...O,...times.map(t=>({t,k:'e',c:.5,w:1}))].sort((a,b)=>a.t-b.t);const q=build(On);q.maybe=[];q.split=r.split;return q};
  if(dbg)dbg.F=F,dbg.O=O,dbg.runs=runs,dbg.C=C;
  return r}
/* şarkı söyleyenin kaydığı ince akort (-.5 .. .5) */
function tune(ns){let x=0,y=0;for(const n of ns){const a=2*Math.PI*n.m;x+=Math.cos(a)*n.d;y+=Math.sin(a)*n.d}return Math.atan2(y,x)/(2*Math.PI)}
/* tona en iyi oturan kaydırma */
function shift(ms,ds,root,pcs){if(ms.every(m=>pcs.includes(((m%12)+12)%12)))return 0;let b=0,bs=-1e9;const L=ms.length-1;for(let k=-6;k<=5;k++){let s=-Math.abs(k)*.03,t=0;ms.forEach((m,i)=>{const pc=((m+k)%12+12)%12,w=ds[i];t+=w;s+=pcs.includes(pc)?w:-w*1.6;if(i===L&&pc===root)s+=.35;if(i===0&&(pc===root||pc===(root+7)%12))s+=.15;if(pc===root)s+=w*.12});if(s>bs){bs=s;b=k}}return b}
/* kayıttan tempo tahmini: başlangıçlar arası sekizlik ızgara hatası */
function tempo(ns,prior=80){if(ns.length<4)return prior;const o=ns.map(n=>n.s-ns[0].s);let b=prior,bs=1e9;for(let t=50;t<=140;t++){const st=30/t;let e=0;for(const x of o){const r=x/st;e+=Math.min(.5,Math.abs(r-Math.round(r)))}e=e/o.length+Math.abs(Math.log2(t/prior))*.05;if(e<bs){bs=e;b=t}}return b}
/* o: {bpm, grid(tick), Q, off(sn), root, pcs, snap, trans, lo, hi} -> [[t,l,midi]] */
function quant(ns,o){if(!ns.length)return[];const tk=o.bpm*o.Q/60,tu=o.exact?0:tune(ns);let ms=ns.map(n=>Math.round(n.m-tu));const ds=ns.map(n=>n.d);
  if(o.trans){const k=shift(ms,ds,o.root,o.pcs);ms=ms.map(m=>m+k)}
  if(o.lo){let c=med(ms),k=0;while(c+k<o.lo)k+=12;while(c+k>o.hi)k-=12;ms=ms.map(m=>m+k)}
  if(o.snap)ms=ms.map((m,i)=>{if(o.pcs.includes(((m%12)+12)%12))return m;const fr=ns[i].m-tu-Math.round(ns[i].m-tu);for(const d of fr>=0?[1,-1,2,-2]:[-1,1,-2,2])if(o.pcs.includes((((m+d)%12)+12)%12))return m+d;return m});
  let off=o.off??ns[0].s;
  if(o.off!=null){let b=0,bs=1e9;for(let d=-.08;d<=.26;d+=.01){let e=0;for(const n of ns){const r=(n.s-o.off-d)*tk/o.grid;e+=Math.abs(r-Math.round(r))}e+=Math.abs(d-.06)*1.5;if(e<bs){bs=e;b=d}}off+=b}
  const g=o.grid,r=[];ns.forEach((n,i)=>{const t=Math.max(0,Math.round((n.s-off)*tk/g)*g),nx=ns[i+1],gap=nx?nx.s-(n.s+n.d):9;let e=Math.round((n.s+n.d-off)*tk/g)*g;if(nx&&gap<.16)e=Math.round((nx.s-off)*tk/g)*g;r.push([t,Math.max(g,e-t),ms[i],n.d])});
  const q=[];for(const n of r){const p=q[q.length-1];if(p&&p[0]===n[0]){if(n[3]>p[3])q[q.length-1]=n;continue}if(p&&p[0]+p[1]>n[0])p[1]=n[0]-p[0];q.push(n)}return q.map(n=>n.slice(0,3))}
/* ---- kayıt tıkı: dar bantlı, tiz ve kısa. Ses bandının (3 kHz altı) dışında kalır; kayıtta aranıp gecikme ölçülür ---- */
const CLICK={f:[5600,6800],len:.018,tau:.004};
/* clicks: [[t, vurgulu mu]] kayıt zaman çizgisinde planlanan anlar. Dönen: {lag (sn), z, n} ya da null (tık kayıtta yok: kulaklık) */
function clickLag(sig,rate,clicks,o={}){if(rate<15000||!clicks||clicks.length<3)return null;const B=Math.round(rate/1000),n=Math.floor(sig.length/B),D=[];
  for(const fq of CLICK.f){const w=2*Math.PI*fq/rate,cw=Math.cos(w),sw=Math.sin(w),I=new Float32Array(n),Qd=new Float32Array(n);let c=1,s=0;for(let b=0;b<n;b++){let a=0,q=0;const o0=b*B;for(let i=0;i<B;i++){const x=sig[o0+i];a+=x*c;q+=x*s;const c2=c*cw-s*sw;s=s*cw+c*sw;c=c2}const m=Math.hypot(c,s);c/=m;s/=m;I[b]=a;Qd[b]=q}
    const e=new Float32Array(n);for(let b=3;b<n;b++)e[b]=Math.hypot(I[b]+I[b-1]+I[b-2]+I[b-3],Qd[b]+Qd[b-1]+Qd[b-2]+Qd[b-3]);const d=new Float32Array(n);for(let b=3;b<n;b++)d[b]=Math.max(0,e[b]-e[b-3]);D.push(d)}
  /* blok süresi tam 1 ms olmayabilir (44,1 kHz): zamanlar blok hızıyla çevrilir */const br=rate/B,R=Math.round((o.max||.48)*br);const ix=clicks.map(([t,a])=>[Math.round(t*br),a?1:0]).filter(([b])=>b>=0&&b+R<n);if(ix.length<3)return null;
  /* Önce sayım ölçüsündeki tıklar: o sırada kimse söylemez. Vuruşun üstüne söylenen "ta" ya da el çırpma da tiz bantta ses verir ve tıkla aynı hizadadır;
     sayımda görünmeyen bir tık, tık değildir. Sayım yoksa bütün tıklar kullanılır. */
  const nC=o.lead!=null?ix.filter(([b])=>b<(o.lead-.01)*br).length:0,use=nC>=2?ix.slice(0,nC):ix;
  const score=L=>{const s=new Float32Array(R);for(const[b,a]of L){const d=D[a];/* her tık kendi en yüksek değerine göre ölçeklenir: tek bir gürültü hepsini bastırmasın */let m=1e-9;for(let k=0;k<R;k++)m=Math.max(m,d[b+k]);for(let k=0;k<R;k++)s[k]+=Math.min(1,d[b+k]/m)}return s},hit=(b,a,k0)=>{const d=D[a];let m=0;for(let k=-2;k<=2;k++)m=Math.max(m,d[b+k0+k]||0);const w=[];for(let k=0;k<R;k+=3)w.push(d[b+k]);return m>6*(med(w)+1e-7)};
  let sc=score(use),bk=0;for(let k=1;k<R;k++)if(sc[k]>sc[bk])bk=k;const s2=[...sc].sort((a,b)=>a-b),md=s2[R>>1],mad=med([...sc].map(v=>Math.abs(v-md)))||1e-6,z=(sc[bk]-md)/(1.4826*mad+.02*use.length);
  let okU=0,ok=0;for(const[b,a]of use)if(hit(b,a,bk))okU++;for(const[b,a]of ix)if(hit(b,a,bk))ok++;
  if(z<7||okU<(nC>=2?Math.max(2,Math.ceil(use.length*.75)):Math.max(3,Math.min(5,use.length*.3))))return null;
  /* ağırlık merkezi (bütün tıklarla): 1 ms altı */
  sc=score(ix);let a=0,q=0;for(let k=Math.max(0,bk-2);k<=Math.min(R-1,bk+2);k++){a+=sc[k]*k;q+=sc[k]}return{lag:(a/q-2.5)/br,z,n:ok}}
/* ---- ızgaraya oturtma: her vuruşun alt bölmesi (dörtlük / sekizlik / onaltılık / üçleme) kayıttan bulunur ---- */
const SETS={1:[0],2:[0,6],4:[0,3,6,9],3:[0,4,8]};
/* u: nota başlangıçları, tahmini ölçü başına göre saniye. o: {grid (0 = kendisi bulsun), range (ince kayma sınırı sn), tri (üçleme olur mu), Q}
   Dönen: {d (sn), pos[], sub[] (her notanın vuruşundaki bölme), grid (kullanılan en küçük adım), mix} */
function fit(u,sp,o={}){const Q=o.Q||12,bt=Q*sp,rng=o.range??.045,forced=o.grid||0,n=u.length;if(!n)return{d:0,pos:[],sub:[],grid:forced||6,mix:false};
  const nearest=(x,st)=>Math.round(x/st)*st;
  /* 1) ince kayma: her nota en iyi açıklayan ızgaraya göre, ince ızgara cezalı */
  const G=forced?[[forced,0]]:[[Q,0],[Q/2,64e-6],[Q/4,225e-6]].concat(o.tri===false?[]:[[Q/3,225e-6]]),cap=(.3*bt)**2;
  const cost=d=>{let s=0;for(const x of u){let b=1e9;for(const[g,pen]of G){const st=g*sp,r=x-d-nearest(x-d,st);b=Math.min(b,r*r+pen)}s+=Math.min(b,cap)}return s+n*(d/(rng*1.6+.02))**2*4e-4};
  let d=0,bc=1e9;for(let x=-rng;x<=rng+1e-9;x+=.002){const c=cost(x);if(c<bc){bc=c;d=x}}
  const assign=d=>{const P=u.map(x=>(x-d)/sp),pos=new Array(n),sub=new Array(n);
    if(forced){for(let i=0;i<n;i++){pos[i]=nearest(P[i],forced);sub[i]=forced}return{pos,sub,grid:forced,mix:false}}
    const by={};P.forEach((p,i)=>{const k=Math.floor((p+1.5)/Q);(by[k]=by[k]||[]).push(i)});
    /* her vuruş için model karşılaştırması: artıklar (σ = 22 ms) + bölme inceldikçe ceza; bir bölme türü kayıtta yeterince kanıt bulduysa cezası düşer */
    const S2=2*.022*.022,res=(k,S)=>{let s=0;for(const i of by[k]){const x=P[i]-k*Q;let b=1e9;for(const q of[...S,Q])b=Math.min(b,Math.abs(x-q));s+=Math.min((b*sp)**2/S2,40)}return s},tri=o.tri!==false;
    let e4=0,e3=0;for(const k in by){const r2=res(k,SETS[2]);e4+=Math.max(0,r2-res(k,SETS[4]));if(tri)e3+=Math.max(0,r2-res(k,SETS[3]))}
    /* onaltılık mı üçleme mi: kayıt bütününe hangisi daha iyi oturuyorsa o baskın; öbürü ancak o vuruşta açık kanıt varsa */
    let tt4=0,tt3=0;for(const k in by){const r1=res(k,SETS[1]),r2=res(k,SETS[2])+3;tt4+=Math.min(r1,r2,res(k,SETS[4])+4);tt3+=tri?Math.min(r1,r2,res(k,SETS[3])+4):1e9}
    const maj=tt3<tt4-1?3:4,C2=3,C4=(e4>=14?4:10)+(maj===3?1:0),C3=(e3>=14?4:10)+(maj===4?1:0),ch={};
    for(const k in by){const c=[[1,res(k,SETS[1])],[2,res(k,SETS[2])+C2],[4,res(k,SETS[4])+C4]];if(tri)c.push([3,res(k,SETS[3])+C3]);ch[k]=c.reduce((a,b)=>b[1]<a[1]-1e-9?b:a)[0]}
    let grid=Q,t3=false,t4=false;for(const k in by){const S=SETS[ch[k]];for(const i of by[k]){const x=P[i]-k*Q;let b=0,bd=1e9;for(const q of[...S,Q]){const e=Math.abs(x-q);if(e<bd){bd=e;b=q}}pos[i]=k*Q+b;sub[i]=ch[k]}if(ch[k]===3)t3=true;if(ch[k]===4)t4=true;grid=Math.min(grid,ch[k]===1?Q:ch[k]===2?Q/2:ch[k]===4?Q/4:Q/3)}
    return{pos,sub,grid,mix:t3&&t4}};
  let A=assign(d);const rs=u.map((x,i)=>x-d-A.pos[i]*sp),m=med(rs);if(Math.abs(m)>.004){const d2=Math.max(-rng,Math.min(rng,d+m));if(d2!==d){d=d2;A=assign(d)}}
  return{d,...A}}
/* tıkla söylenmiş kayıt: o {bpm, Q, lead (ilk ölçü başı, kayıt saatinde sn), clicks, grid (0 = kendisi), lat (bilinen gecikme: ayardan), tri, bars}
   Dönen: {raw (ham notalar), off (ölçü başının kayıttaki yeri), lat, how: click|cal|guess, grid, mix, pos, click} */
function take(sig,rate,o){const Q=o.Q||12,sp=60/o.bpm/Q;let ns=notes(sig,rate);const cl=o.clicks?clickLag(sig,rate,o.clicks,{lead:o.lead}):null,how=cl?'click':o.lat!=null?'cal':'guess',lat=cl?cl.lag:o.lat??o.prior??.11;
  const sub=()=>ns.map(n=>n.s-o.lead-lat),F=(g)=>fit(sub(),sp,{Q,grid:g??o.grid,range:how==='guess'?Math.min(.14,.42*(Q/2)*sp):.05,tri:o.tri});
  let f=F();
  /* emin olunamayan başlangıçlar: yalnız ızgaraya (en çok sekizlik inceliğinde ya da notaların zaten kullandığı incelikte) oturuyorsa nota sayılır */
  if(ns.maybe&&ns.maybe.length){const add=[];for(const c of ns.maybe){const x=c.t-o.lead-lat-f.d;for(const[g,need]of[[Q/2,.35],[f.grid,.62]]){if(g>Q/2)continue;const st=g*sp,r=x-Math.round(x/st)*st,p=Math.round(x/st)*g;if(c.c>=need&&Math.abs(r)<=Math.min(.035,.2*st)&&!f.pos.includes(p)){add.push(c.t);break}}}if(add.length){ns=ns.split(add);f=F()}}
  return{raw:ns,off:o.lead+lat+f.d,lat:lat+f.d,how,grid:f.grid,mix:f.mix,pos:f.pos,sub:f.sub,click:cl}}
/* ızgaraya oturmuş notalar -> [[t,l,midi]]. o {bpm,Q,off,pos,sub (fit'ten) ya da grid, root,pcs,snap,trans,lo,hi,exact} */
function place(ns,o){if(!ns.length)return[];const Q=o.Q||12,sp=60/o.bpm/Q,tu=o.exact?0:tune(ns);let ms=ns.map(n=>Math.round(n.m-tu));const ds=ns.map(n=>n.d);
  if(o.trans){const k=shift(ms,ds,o.root,o.pcs);ms=ms.map(m=>m+k)}
  if(o.lo){let c=med(ms),k=0;while(c+k<o.lo)k+=12;while(c+k>o.hi)k-=12;ms=ms.map(m=>m+k)}
  if(o.snap)ms=ms.map((m,i)=>{if(o.pcs.includes(((m%12)+12)%12))return m;const fr=ns[i].m-tu-Math.round(ns[i].m-tu);for(const d of fr>=0?[1,-1,2,-2]:[-1,1,-2,2])if(o.pcs.includes((((m+d)%12)+12)%12))return m+d;return m});
  const f=o.pos?o:fit(ns.map(n=>n.s-o.off),sp,{Q,grid:o.grid,range:0,tri:o.tri}),snapEnd=(x,i)=>{const s=f.sub[i],k=Math.floor(x/Q+1e-6),S=s>4?null:SETS[s]||SETS[2];if(!S){return Math.round(x/s)*s}let b=0,bd=1e9;for(const q of[...S,Q]){const e=Math.abs(x-k*Q-q);if(e<bd){bd=e;b=q}}return k*Q+b},stp=i=>{const s=f.sub[i];return s>4?s:s===1?Q/2:s===2?Q/2:s===4?Q/4:Q/3};
  const r=[];ns.forEach((n,i)=>{const t=f.pos[i],nx=ns[i+1],gap=nx?nx.s-(n.s+n.d):9,g=stp(i);let e=snapEnd((n.s+n.d-o.off)/sp,i);if(nx&&gap<Math.max(.16,.5*g*sp))e=f.pos[i+1];r.push([t,Math.max(g,e-t),ms[i],n.d])});
  const q=[];for(const n of r){const p=q[q.length-1];if(p&&p[0]===n[0]){if(n[3]>p[3])q[q.length-1]=n;continue}if(p&&p[0]+p[1]>n[0])p[1]=n[0]-p[0];q.push(n)}return q.map(n=>n.slice(0,3))}
/* ölçü başından önce başlayan notalar: döngüde yerleri son ölçünün sonudur */
function wrap(n,B){const neg=n.filter(e=>e[0]<0);if(!neg.length)return{n,pick:0};const ps=n.filter(e=>e[0]>=0),L=Math.max(1,Math.ceil((Math.max(B,...ps.map(e=>e[0]+e[1]))-1e-6)/B))*B,o=[...ps];let pick=0;for(const e of neg){const t=e[0]+L;if(t>=0&&!o.some(z=>z[0]<t+e[1]&&z[0]+z[1]>t)){o.push([t,Math.min(e[1],L-t),e[2]]);pick++}}o.sort((x,y)=>x[0]-y[0]);return{n:o,pick}}
/* güçlü ataklar (el çırpma, "ta"): kulaklık ayarı için */
function onsets(sig,rate){const{odf,lv,M}=feat(sig,rate),o=[];for(let j=6;j<M-10;j++){const v=odf[j];if(v<3)continue;let mx=true;for(let z=j-14;z<=j+14;z++)if(z>=0&&z<M&&odf[z]>v){mx=false;break}if(!mx)continue;let a=1e9,b=-1e9;for(let z=Math.max(0,j-16);z<j-1;z++)a=Math.min(a,lv[z]);for(let z=j;z<j+9;z++)b=Math.max(b,lv[z]);if(b-a>=1.5)o.push((j-1)*.005)}return o}
/* kaydı küçült: ~16 kHz, 16 bit (tık bandı içinde kalır) */
function pcm16(sig,rate){const f=Math.max(1,Math.floor(rate/16000)),sr=rate/f;let y=sig;if(f>1)for(const q of[.5098,.6013,.9,2.5629])y=lp(y,rate,sr*.45,q);const n=Math.floor(y.length/f),d=new Int16Array(n);for(let i=0;i<n;i++)d[i]=Math.max(-32767,Math.min(32767,Math.round(y[i*f]*32767)));return{d,sr}}
/* ton bulma: söylenen notalara en iyi oturan kök ve gam, en iyiden başlayarak */
const PRI={dorian:.065,minor:.06,major:.06,mixolydian:.03,lydian:.02,phrygian:0,harmonic:-.02,melodic:-.02,hicaz:-.02};
function keys(ns,SC,exact){if(!ns.length)return[];const tu=exact?0:tune(ns),W=ns.reduce((a,n)=>a+n.d,0),w=new Array(12).fill(0),pc=n=>((Math.round(n.m-tu)%12)+12)%12;for(const n of ns)w[pc(n)]+=n.d/W;
  const last=pc(ns[ns.length-1]),first=pc(ns[0]),long=pc(ns.reduce((a,n)=>n.d>a.d?n:a)),out=[];
  for(let r=0;r<12;r++)for(const k in SC){const iv=SC[k].i||SC[k];let s=0;for(let p=0;p<12;p++)if(w[p])s+=iv.includes((p-r+12)%12)?w[p]:-1.6*w[p];
    s+=(last===r?.3:0)+(long===r?.12:0)+(first===r?.08:first===(r+7)%12?.05:0)+w[r]*.25+w[(r+7)%12]*.1+(PRI[k]||0);out.push({root:r,scale:k,score:s})}
  return out.sort((a,b)=>b.score-a.score)}
return{notes,feat,tune,shift,tempo,quant,keys,CLICK,clickLag,fit,take,place,wrap,onsets,pcm16}})();
if(typeof module!=='undefined')module.exports=H;
