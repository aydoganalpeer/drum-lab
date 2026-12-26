/* Deney tezgâhı ölçümü. node eval.js <boru: old|new> [süzgeç] [--grid=oracle|default] [--json=dosya] */
const fs=require('fs'),path=require('path');const OUT=process.env.BENCH_OUT||path.join(__dirname,'out');
const args=process.argv.slice(2),pipeName=args[0]||'old',filt=args.find((a,i)=>i>0&&!a.startsWith('--'))||'',opt=Object.fromEntries(args.filter(a=>a.startsWith('--')).map(a=>a.slice(2).split('=')));
const SITE=opt.site||path.join(__dirname,'..','..');const H=require(path.join(SITE,'hum.js'));
function wav(f){const b=fs.readFileSync(f),sr=b.readUInt32LE(24),n=(b.length-44)>>1,x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=b.readInt16LE(44+2*i)/32768;return[x,sr]}
const med=a=>{if(!a.length)return NaN;const b=[...a].sort((x,y)=>x-y);return b[b.length>>1]};
const PIPES={
 /* eski akış: sayım bitişi biliniyor (off), kayıt boyunca tık yok; ızgara kullanıcının seçtiği */
 old(tk,x,sr,grid){const ns=H.notes(x,sr).filter(q=>q.s+q.d>tk.lead-.1);return{raw:ns,grid,out:ns.length?H.quant(ns,{bpm:tk.bpm,grid,Q:12,off:tk.lead,exact:false,snap:0,trans:0,lo:0,root:0,pcs:[0,1,2,3,4,5,6,7,8,9,10,11]}):[]}},
 /* yeni akış: tık zamanları (bağlam saati) biliniyor; gecikme ve alt bölme kayıttan bulunur */
 new(tk,x,sr,grid){const cal=opt.cal?tk.lat+(+opt.cal):undefined,r=H.take(x,sr,{bpm:tk.bpm,Q:12,lead:tk.lead,clicks:tk.cond==='eski'?null:tk.clicks,grid:grid||0,lat:tk.bleed==null?cal:undefined});
   const out=H.place(r.raw,{bpm:tk.bpm,Q:12,off:r.off,pos:r.pos,sub:r.sub,exact:false,snap:0,trans:0,lo:0,root:0,pcs:[0,1,2,3,4,5,6,7,8,9,10,11]});return{raw:r.raw,out,grid:r.grid,lat:r.lat,how:r.how,clk:r.click?r.click.lag:null}}};
const files=fs.readdirSync(OUT).filter(f=>f.endsWith('.json')&&f.includes(filt)&&(!opt.cond||opt.cond.split(',').some(c=>f.includes('_'+c+'_')))).sort(),part=opt.part?opt.part.split('/').map(Number):[0,1];
const rows=[];
for(let fi=0;fi<files.length;fi++){if(fi%part[1]!==part[0])continue;const tk=JSON.parse(fs.readFileSync(path.join(OUT,files[fi])));const[x,sr]=wav(path.join(OUT,tk.name+'.wav'));
  const grid=opt.grid==='default'?6:opt.grid==='auto'?0:tk.grid;let r;const t0=Date.now();try{r=PIPES[pipeName](tk,x,sr,grid)}catch(e){r={raw:[],out:[],err:String(e&&e.stack||e).slice(0,300)}}
  const T=tk.notes,D=r.out,Ts=new Set(T.map(n=>n[0])),Ds=new Set(D.map(n=>n[0]));let tp=0,pOk=0,pcOk=0,lOk=0,lEx=0;
  for(const n of T){const d=D.find(z=>z[0]===n[0]);if(!d)continue;tp++;if(d[2]===n[2])pOk++;if(((d[2]-n[2])%12+12)%12===0)pcOk++;if(Math.abs(d[1]-n[1])<=(r.grid||tk.grid))lOk++;if(d[1]===n[1])lEx++}
  /* ham başlangıç hatası: en yakın eşleşme */
  const errs=[];for(const o of tk.on){let b=null;for(const q of r.raw){const e=q.s-o;if(Math.abs(e)<.13&&(b===null||Math.abs(e)<Math.abs(b)))b=e}if(b!==null)errs.push(b)}
  const bias=med(errs),jit=med(errs.map(e=>Math.abs(e-bias)));
  rows.push({name:tk.name,cond:tk.cond,style:tk.style,mel:tk.mel,bpm:tk.bpm,nT:T.length,nD:D.length,tp,pOk,pcOk,lOk,lEx,perfect:tp===T.length&&D.length===T.length,rawN:r.raw.length,bias,jit,lat:tk.lat,gotLat:r.lat,clk:r.clk,gotGrid:r.grid,tGrid:tk.grid,how:r.how,ms:Date.now()-t0,err:r.err})}
if(opt.json)fs.writeFileSync(opt.json,JSON.stringify(rows));
else{const agg=(key)=>{const g={};for(const r of rows)(g[r[key]]=g[r[key]]||[]).push(r);return Object.entries(g).map(([k,R])=>{const s=f=>R.reduce((a,r)=>a+f(r),0);return{[key]:k,kayit:R.length,tam:(100*s(r=>r.perfect)/R.length).toFixed(0)+'%',bulunan:(100*s(r=>r.tp)/s(r=>r.nT)).toFixed(1)+'%',fazla:(100*s(r=>r.nD-r.tp)/s(r=>r.nD||1)).toFixed(1)+'%',ses:(100*s(r=>r.pOk)/Math.max(1,s(r=>r.tp))).toFixed(1)+'%',uzunluk:(100*s(r=>r.lOk)/Math.max(1,s(r=>r.tp))).toFixed(1)+'%',oynama_ms:(1000*med(R.map(r=>r.jit).filter(x=>x===x))).toFixed(0)}})};
  for(const k of(opt.by||'cond,style,mel').split(','))console.table(agg(k));const bad=rows.filter(r=>r.err);if(bad.length)console.log('HATA',bad.length,bad[0].name,bad[0].err)}
