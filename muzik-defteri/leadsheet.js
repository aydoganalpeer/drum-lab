/* Lead sheet: melodi, akorlar ve bölüm harfleri MusicXML olarak (MuseScore açar). DOM yok. */
const LS=(T=>{
const FIF=[0,-5,2,-3,4,-1,6,1,-4,3,-2,5],PAR={major:0,lydian:7,mixolydian:5,dorian:10,minor:3,phrygian:8,harmonic:3,melodic:3,hicaz:8};
const KIND={'':'major',m:'minor',maj7:'major-seventh',7:'dominant',m7:'minor-seventh',maj9:'major-ninth',9:'dominant-ninth',m9:'minor-ninth',6:'major-sixth',m6:'minor-sixth',sus2:'suspended-second',sus4:'suspended-fourth',m7b5:'half-diminished',dim:'diminished',dim7:'diminished-seventh',aug:'augmented',m11:'minor-11th',13:'dominant-13th',maj13:'major-13th',m13:'minor-13th',mmaj7:'major-minor',5:'power',11:'dominant-11th'};
const TYPE={48:['whole',0],36:['half',1],24:['half',0],18:['quarter',1],12:['quarter',0],9:['eighth',1],6:['eighth',0],3:['16th',0]};
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const AC={'-2':'flat-flat','-1':'flat',0:'natural',1:'sharp',2:'double-sharp'};
function fifths(s){let f=FIF[(s.root+PAR[s.scale])%12];const sp=T.spell(s),sg=T.pcs(s).reduce((a,pc)=>a+(sp[pc].includes('#')?1:sp[pc].length>1?-1:0),0);if(sg<0&&f>0)f-=12;if(sg>0&&f<0)f+=12;return Math.max(-7,Math.min(7,f))}
const keyAlt=f=>{const o={};'FCGDAEB'.split('').forEach((L,i)=>{o[L]=f>i?1:0});'BEADGCF'.split('').forEach((L,i)=>{if(-f>i)o[L]=-1});return o};
const sp1=n=>{const m=/^([A-G])(##|#|bb|b)?(-?\d+)?$/.exec(n);return{step:m[1],alter:({'#':1,'##':2,b:-1,bb:-2})[m[2]]||0,oct:m[3]===undefined?null:+m[3]}};
/* tek sesli çizgi: aynı anda başlayanlardan üstteki, üst üste binen kırpılır, zamanlar yazılabilir ızgaraya çekilir */
function line(s,p){const B=T.barT(s),L=p.bars*B,r=t=>{if(s.den===8)return Math.round(t/3)*3;if(t%3===0||t%4===0)return t;const a=Math.round(t/3)*3,b=Math.round(t/4)*4;return Math.abs(a-t)<=Math.abs(b-t)?a:b};
  const ev=[...p.mel].map(e=>[r(e[0]),Math.min(L,r(e[0]+e[1])),e[2]]).sort((a,b)=>a[0]-b[0]||b[2]-a[2]).filter((e,i,a)=>!i||e[0]!==a[i-1][0]);
  for(let i=0;i<ev.length-1;i++)ev[i][1]=Math.min(ev[i][1],ev[i+1][0]);return ev.filter(e=>e[1]>e[0])}
/* bir ölçüyü yazılabilir değerlere böl */
function measure(s,m,ev,hard){const B=T.barT(s),a0=m*B,d4=s.den===4,G=d4?null:T.pulses(s),M=d4?(s.num===4?[24]:s.num===5?[36]:[]):G.slice(1);
  const segs=[];let t=0;for(const e of ev){const a=Math.max(e[0],a0)-a0,b=Math.min(e[1],a0+B)-a0;if(b<=0||a>=B||b<=a)continue;if(a>t)segs.push({a:t,b:a,p:null});segs.push({a,b,p:e[2],tin:e[0]<a0,tout:e[1]>a0+B});t=b}if(t<B)segs.push({a:t,b:B,p:null});
  if(segs.length===1&&segs[0].p===null&&!hard.some(h=>h>0))return[{pos:0,dur:B,rest:true,whole:true}];
  const pts=new Set(hard);for(const g of segs){pts.add(g.a);pts.add(g.b)}
  const tri=[];if(d4)for(let k=0;k<s.num;k++)if([...pts].some(x=>x>12*k&&x<12*k+12&&x%3!==0))tri.push(k);
  const cuts=new Set(hard);for(const k of tri){cuts.add(12*k);cuts.add(12*k+12)}
  const inTri=x=>tri.includes(Math.floor(x/12)),crossM=(p,v)=>M.some(z=>p<z&&z<p+v),gs=p=>{let g=0;for(const z of G)if(z<=p)g=z;return g},ge=p=>{for(const z of G)if(z>p)return z;return B};
  const ok=(v,p,e,rest)=>{if(p+v>e)return false;
    if(d4){if(rest)return!crossM(p,v)&&(v===24?p%24===0&&B===48:v===12?p%12===0:v===6?p%6===0:v===3);
      if(v===48)return p===0&&B===48;if(v===36||v===24)return p%12===0;if(v===18)return p%12===0&&!crossM(p,v);if(v===12)return p%12===0||(p%12===6&&!crossM(p,v));if(v===9)return p%12===0||p%12===3;if(v===6)return p%12!==9;return v===3}
    const a=gs(p),z=ge(p),o=p-a;if(!rest&&G.includes(p)&&(G.includes(p+v)||p+v===B)&&v>=12)return true;if(p+v>z)return false;
    if(v===18)return o===0;if(v===12)return o%6===0;if(v===9)return!rest&&(o%6===0||(o+9)%6===0);if(v===6)return o%3===0&&(rest?o%6===0:true);return v===3};
  const out=[];for(const g of segs){const cs=[g.a,...[...cuts].filter(x=>x>g.a&&x<g.b).sort((x,y)=>x-y),g.b],first=out.length;
    for(let i=0;i<cs.length-1;i++){let p=cs[i];const e=cs[i+1];
      if(inTri(p)){const bs=Math.floor(p/12)*12;p=Math.round(p/4)*4;const e4=Math.round(e/4)*4;while(p<e4){const v=e4-p>=8&&(p-bs)%12<8?8:4;out.push({pos:p,dur:v,tm:true,type:v===8?'quarter':'eighth',dots:0,rest:g.p===null,p:g.p,beat:bs/12});p+=v}continue}
      p=Math.round(p/3)*3;const e3=Math.round(e/3)*3;while(p<e3){const v=[48,36,24,18,12,9,6,3].find(v=>TYPE[v]&&ok(v,p,e3,g.p===null))||3;out.push({pos:p,dur:v,type:TYPE[v][0],dots:TYPE[v][1],rest:g.p===null,p:g.p});p+=v}}
    if(g.p!==null)for(let i=first;i<out.length;i++){out[i].te=i>first||g.tin;out[i].ts=i<out.length-1||g.tout}}
  for(const k of tri){const b=out.filter(x=>x.tm&&x.beat===k);if(b.length){b[0].tup='start';b[b.length-1].tup2='stop'}}
  const grp=x=>d4?Math.floor(x.pos/12)+(x.tm?.5:0):gs(x.pos);let run=[];const flush=()=>{if(run.length>1)run.forEach((x,i)=>x.beam=i===0?'begin':i===run.length-1?'end':'continue');run=[]};
  for(const x of out){const bm=!x.rest&&(x.type==='eighth'||x.type==='16th');if(!bm||(run.length&&(grp(run[0])!==grp(x)||run[run.length-1].pos+run[run.length-1].dur!==x.pos)))flush();if(bm)run.push(x)}flush();
  return out}
function harmony(sym){if(sym==='N.C.')return'<harmony><root><root-step text="">C</root-step></root><kind text="N.C.">none</kind></harmony>';const c=T.parse(sym,true);if(!c)return'';const r=sp1(c.rn),sl=c.sym.split('/')[1],b=sl?sp1(sl):null,k=KIND[c.q];
  return`<harmony><root><root-step>${r.step}</root-step>${r.alter?`<root-alter>${r.alter}</root-alter>`:''}</root><kind text="${esc(c.q)}">${k||'other'}</kind>${b?`<bass><bass-step>${b.step}</bass-step>${b.alter?`<bass-alter>${b.alter}</bass-alter>`:''}</bass>`:''}</harmony>`}
/* o.ch false: akorsuz kâğıt (akorları çalan bulacak); melodi, form ve notlar aynı */
function xml(s,o={}){s={...s,parts:Object.fromEntries(Object.entries(s.parts).map(([k,p])=>{const m=T.paper(s,p.mel);return[k,m===p.mel?p:{...p,mel:m}]}))};const noCh=o.ch===false;if(noCh){s={...s,parts:Object.fromEntries(Object.entries(s.parts).map(([k,p])=>[k,{...p,ch:p.ch.map(()=>'')}]))}}const B=T.barT(s),f=fifths(s),ka=keyAlt(f),names=Object.keys(s.parts).sort(T.byName).filter(k=>s.parts[k].mel.length||s.parts[k].ch.some(Boolean));if(!names.length)return'';
  const traf=s.form.map(x=>T.say(x.p)+(x.n>1?'×'+x.n:'')+(x.o||x.x?' ('+[x.o?'doğaçlama':'',x.x].filter(Boolean).join(', ')+')':'')).join(' → ');let ms='',no=0;
  names.forEach((k,pi)=>{const p=s.parts[k],ev=line(s,p),h=T.half(s);
    for(let m=0;m<p.bars;m++){no++;const hard=[0];if(p.ch[2*m+1]&&T.parse(p.ch[2*m+1],true))hard.push(h);const el=measure(s,m,ev,hard),st={};let x=`<measure number="${no}">`;
      if(no>1&&(m%4===0))x+='<print new-system="yes"/>';
      if(no===1)x+=`<attributes><divisions>12</divisions><key><fifths>${f}</fifths></key><time><beats>${s.num}</beats><beat-type>${s.den}</beat-type></time><clef><sign>G</sign><line>2</line></clef></attributes><direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit><per-minute>${s.bpm}</per-minute></metronome></direction-type><sound tempo="${s.bpm}"/></direction>${s.swing?'<direction placement="above"><direction-type><words font-style="italic">Swing</words></direction-type></direction>':''}`;
      if(m===0)x+=`<direction placement="above"><direction-type><rehearsal>${T.say(k)}</rehearsal></direction-type></direction>`;
      for(const e of el){for(const[i,pos]of[[2*m,0],[2*m+1,h]])if(e.pos===pos&&p.ch[i])x+=harmony(p.ch[i]);
        if(e.whole){x+=`<note><rest measure="yes"/><duration>${B}</duration><voice>1</voice></note>`;continue}
        let n='<note>';if(e.rest)n+='<rest/>';else{const q=sp1(T.nn(s,e.p)),id=q.step+q.oct,cur=id in st?st[id]:ka[q.step]||0;e.acc=!e.te&&q.alter!==cur?AC[q.alter]:null;st[id]=q.alter;n+=`<pitch><step>${q.step}</step>${q.alter?`<alter>${q.alter}</alter>`:''}<octave>${q.oct}</octave></pitch>`}
        n+=`<duration>${e.dur}</duration>`;if(!e.rest){if(e.te)n+='<tie type="stop"/>';if(e.ts)n+='<tie type="start"/>'}
        n+=`<voice>1</voice><type>${e.type}</type>${'<dot/>'.repeat(e.dots)}${e.acc?`<accidental>${e.acc}</accidental>`:''}${e.tm?'<time-modification><actual-notes>3</actual-notes><normal-notes>2</normal-notes></time-modification>':''}${e.beam?`<beam number="1">${e.beam}</beam>`:''}`;
        const nt=(!e.rest&&e.te?'<tied type="stop"/>':'')+(!e.rest&&e.ts?'<tied type="start"/>':'')+(e.tup?'<tuplet type="start" bracket="yes"/>':'')+(e.tup2?'<tuplet type="stop"/>':'');if(nt)n+=`<notations>${nt}</notations>`;x+=n+'</note>'}
      if(m===p.bars-1)x+=`<barline location="right"><bar-style>${pi===names.length-1?'light-heavy':'light-light'}</bar-style></barline>`;ms+=x+'</measure>\n'}});
  return`<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 3.1 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n<score-partwise version="3.1"><work><work-title>${esc(s.name)}</work-title></work><identification><encoding><software>Müzik defteri</software></encoding></identification><defaults><scaling><millimeters>7.0556</millimeters><tenths>40</tenths></scaling><page-layout><page-height>1683</page-height><page-width>1190</page-width><page-margins type="both"><left-margin>85</left-margin><right-margin>85</right-margin><top-margin>85</top-margin><bottom-margin>85</bottom-margin></page-margins></page-layout></defaults><credit page="1"><credit-type>title</credit-type><credit-words default-x="595" default-y="1598" justify="center" valign="top" font-size="22">${esc(s.name)}</credit-words></credit><credit page="1"><credit-type>subtitle</credit-type><credit-words default-x="595" default-y="1540" justify="center" valign="top" font-size="12">${esc(T.keyName(s)+(noCh?' · Akorlar açık':'')+' · Trafik: '+traf)}</credit-words></credit><part-list><score-part id="P1"><part-name>Melodi</part-name><score-instrument id="P1-I1"><instrument-name>Piano</instrument-name></score-instrument><midi-instrument id="P1-I1"><midi-channel>1</midi-channel><midi-program>1</midi-program></midi-instrument></score-part></part-list>\n<part id="P1">\n${ms}</part></score-partwise>\n`}
/* her ölçünün süresi tam mı: kontrol için */
function verify(x,s){const B=T.barT(s),bad=[];let n=0;for(const m of x.split('<measure ').slice(1)){n++;let d=0;for(const q of m.matchAll(/<duration>(\d+)<\/duration>/g))d+=+q[1];if(d!==B)bad.push(n+':'+d)}return{n,bad}}
return{xml,verify,measure,line,fifths}})(typeof module!=='undefined'&&typeof T==='undefined'?require('./theory.js'):T);
if(typeof module!=='undefined')module.exports=LS;
