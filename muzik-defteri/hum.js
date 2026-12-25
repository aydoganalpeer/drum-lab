/* Mırıldanmadan notaya: perde takibi (YIN), nota ayırma, tona ve ölçüye oturtma. DOM yok. */
const H=(()=>{
const med=a=>{const b=[...a].sort((x,y)=>x-y);return b[b.length>>1]};
function down(x,sr){const f=Math.max(1,Math.floor(sr/22050)),n=Math.floor(x.length/f),y=new Float32Array(n);for(let i=0;i<n;i++){let a=0;for(let k=0;k<f;k++)a+=x[i*f+k];y[i]=a/f}return[y,sr/f]}
/* ses -> [{s,d,m}] saniye, saniye, kesirli MIDI */
function notes(sig,rate){
  const[y,sr]=down(sig,rate),W=Math.round(.034*sr),hop=Math.round(.01*sr),h=hop/sr,lo=Math.floor(sr/2400),hi=Math.ceil(sr/70),N=Math.max(0,Math.floor((y.length-W-hi)/hop));
  const f=new Float32Array(N),rms=new Float32Array(N),D=new Float32Array(hi+1);
  for(let i=0;i<N;i++){const o=i*hop;let e=0;for(let j=0;j<W;j++)e+=y[o+j]*y[o+j];rms[i]=Math.sqrt(e/W)}
  const pk=[...rms].sort((a,b)=>a-b)[Math.floor(N*.95)]||0,nz=[...rms].sort((a,b)=>a-b)[Math.floor(N*.08)]||0,th=Math.max(pk*.07,nz*2.2<pk*.4?nz*2.2:0,.0008);
  for(let i=0;i<N;i++){if(rms[i]<th)continue;const o=i*hop;let sum=0,best=-1;D[0]=1;
    /* ilk derin çukurda dur: yüksek seslerde (ıslık) hesap erken biter */
    for(let t=1;t<=hi;t++){let d=0;for(let j=0;j<W;j++){const z=y[o+j]-y[o+j+t];d+=z*z}sum+=d;D[t]=sum?d*t/sum:1;if(t>lo&&D[t-1]<.18&&D[t]>=D[t-1]){best=t-1;break}}
    if(best<0){let m=1;for(let t=lo;t<hi;t++)if(D[t]<m){m=D[t];best=t}if(m>.32)continue}
    const a=D[best-1],b=D[best],c=D[best+1],q=a+c-2*b,p=best+(q?(a-c)/(2*q):0);f[i]=69+12*Math.log2(sr/p/440)}
  /* oktav sıçramalarını komşulara göre düzelt */
  for(let i=0;i<N;i++){if(!f[i])continue;const w=[];for(let j=Math.max(0,i-22);j<Math.min(N,i+23);j++)if(f[j])w.push(f[j]);if(w.length>8){const m=med(w);if(Math.abs(Math.abs(f[i]-m)-12)<1.2)f[i]+=f[i]<m?12:-12}}
  const g=new Float32Array(N);for(let i=0;i<N;i++){if(!f[i])continue;const w=[];for(let j=Math.max(0,i-4);j<Math.min(N,i+5);j++)if(f[j])w.push(f[j]);if(w.length>=4)g[i]=med(w)}
  const out=[];let i=0;
  while(i<N){if(!g[i]){i++;continue}let j=i;while(j<N&&(g[j]||(j+5<N&&(g[j+1]||g[j+2]||g[j+3]||g[j+4]))))j++;
    /* sesli bölge [i,j): perde kaymasına ve hece girişine göre böl */
    let st=i,ref=[];const cut=[i];
    for(let k=i;k<j;k++){if(!g[k])continue;ref.push(g[k]);if(ref.length<7)continue;const m=med(ref.slice(-40));let far=0;for(let z=k;z<Math.min(j,k+7);z++)if(g[z]&&Math.abs(g[z]-m)>.7)far++;if(far>=6){const nx=[];for(let z=k+5;z<Math.min(j,k+14);z++)if(g[z])nx.push(g[z]);if(nx.length>3&&Math.abs(med(nx)-m)>.65){cut.push(k);st=k;ref=[]}}}
    for(let k=i+8;k<j-8;k++){const v=rms[k];let a=0,b=0;for(let z=1;z<=9;z++){a=Math.max(a,rms[k-z]||0);b=Math.max(b,rms[k+z]||0)}if(v<.5*Math.min(a,b)&&v<=rms[k-1]&&v<=rms[k+1]&&!cut.some(c=>Math.abs(c-k)<9))cut.push(k)}
    cut.sort((a,b)=>a-b);cut.push(j);
    for(let c=0;c+1<cut.length;c++){const w=[];for(let k=cut[c];k<cut[c+1];k++)if(g[k])w.push(g[k]);if(!w.length)continue;const core=w.length>12?w.slice(Math.floor(w.length*.2),Math.ceil(w.length*.9)):w;out.push({s:cut[c]*h,d:(cut[c+1]-cut[c])*h,m:med(core)})}
    i=j}
  /* kısa kaymaları sonraki notaya kat */
  const r=[];for(const n of out){const p=r[r.length-1];if(n.d<.085){if(p&&n.s-(p.s+p.d)<.03){p.d=n.s+n.d-p.s}continue}if(p&&n.s-(p.s+p.d)<.02&&Math.abs(p.m-n.m)<.35&&p.d<.12){p.d=n.s+n.d-p.s;continue}r.push({...n})}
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
/* ton bulma: söylenen notalara en iyi oturan kök ve gam, en iyiden başlayarak */
const PRI={dorian:.065,minor:.06,major:.06,mixolydian:.03,lydian:.02,phrygian:0,harmonic:-.02,melodic:-.02,hicaz:-.02};
function keys(ns,SC,exact){if(!ns.length)return[];const tu=exact?0:tune(ns),W=ns.reduce((a,n)=>a+n.d,0),w=new Array(12).fill(0),pc=n=>((Math.round(n.m-tu)%12)+12)%12;for(const n of ns)w[pc(n)]+=n.d/W;
  const last=pc(ns[ns.length-1]),first=pc(ns[0]),long=pc(ns.reduce((a,n)=>n.d>a.d?n:a)),out=[];
  for(let r=0;r<12;r++)for(const k in SC){const iv=SC[k].i||SC[k];let s=0;for(let p=0;p<12;p++)if(w[p])s+=iv.includes((p-r+12)%12)?w[p]:-1.6*w[p];
    s+=(last===r?.3:0)+(long===r?.12:0)+(first===r?.08:first===(r+7)%12?.05:0)+w[r]*.25+w[(r+7)%12]*.1+(PRI[k]||0);out.push({root:r,scale:k,score:s})}
  return out.sort((a,b)=>b.score-a.score)}
return{notes,tune,shift,tempo,quant,keys}})();
if(typeof module!=='undefined')module.exports=H;
