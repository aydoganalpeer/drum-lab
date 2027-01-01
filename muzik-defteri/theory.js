/* Saf müzik mantığı: gamlar, akorlar, eşlik, öneri, MIDI ve zip. DOM yok; Node'da test edilir. */
const T=(()=>{
const Q=12, LET='CDEFGAB', LPC=[0,2,4,5,7,9,11];
const ROOTS=['C','Db','D','Eb','E','F','F#','G','Ab','A','Bb','B'], ALT={Db:'C#','F#':'Gb',Ab:'G#',Eb:'D#',Bb:'A#',B:'Cb'};
const SCALES={
 dorian:{n:'Dorian',i:[0,2,3,5,7,9,10],f:'gölgeli ama açık'},
 minor:{n:'Minör',i:[0,2,3,5,7,8,10],f:'hüzünlü, içe dönük'},
 major:{n:'Majör',i:[0,2,4,5,7,9,11],f:'aydınlık, net'},
 lydian:{n:'Lydian',i:[0,2,4,6,7,9,11],f:'aydınlık, havada asılı'},
 mixolydian:{n:'Mixolydian',i:[0,2,4,5,7,9,10],f:'sıcak, topraklı'},
 phrygian:{n:'Phrygian',i:[0,1,3,5,7,8,10],f:'karanlık, gergin'},
 hicaz:{n:'Hicaz',i:[0,1,4,5,7,8,10],f:'doğulu, keskin'},
 harmonic:{n:'Armonik minör',i:[0,2,3,5,7,8,11],f:'dramatik, eve çeken'},
 melodic:{n:'Melodik minör',i:[0,2,3,5,7,9,11],f:'gizemli, caz rengi'}};
const METERS=[[4,4],[3,4],[5,4],[6,8],[7,8],[2,4]];
const DR=[['crash','Crash',49],['ride','Ride',51],['hh','Hi-hat',42],['ped','HH pedal',44],['ht','Tom',48],['sn','Trampet',38],['rim','Cross-stick',37],['lt','Kat tomu',41],['kick','Kick',36],['st','Fırça dairesi',40]];
/* D28: bölümün davul takımı (p.dk: '' baget, 'br' fırça) ve hangi satırların göründüğü. Daire satırı yalnız fırçada ya da içinde nota varsa */
const isBr=p=>!!p&&p.dk==='br',lanes=p=>DR.filter(d=>d[0]!=='st'||isBr(p)||(p&&p.dr.some(e=>e[1]==='st'))).map(d=>isBr(p)&&d[0]==='rim'?[d[0],'Kenar',d[2]]:d[0]==='st'?[d[0],'Daire',d[2]]:d);
/* D29: bölümün şiddeti (p.dy: −2 fısıltı … 2 tepe). Bütün katmanlar birlikte kısılır ya da açılır; sesin rengi de buna uyar (sound.js) */
const DYN=[[-2,'Fısıltı',.36],[-1,'Kısık',.6],[0,'Normal',1],[1,'Güçlü',1.13],[2,'Tepe',1.26]],dynOf=p=>DYN.find(d=>d[0]===((p&&p.dy)||0))||DYN[2];
const QU={'':[0,4,7],m:[0,3,7],maj7:[0,4,7,11],7:[0,4,7,10],m7:[0,3,7,10],maj9:[0,4,7,11,14],9:[0,4,7,10,14],m9:[0,3,7,10,14],6:[0,4,7,9],m6:[0,3,7,9],69:[0,4,7,9,14],m69:[0,3,7,9,14],
 sus2:[0,2,7],sus4:[0,5,7],'7sus4':[0,5,7,10],'9sus4':[0,5,7,10,14],'13sus4':[0,5,10,14,21],m7b5:[0,3,6,10],dim:[0,3,6],dim7:[0,3,6,9],aug:[0,4,8],'7b9':[0,4,7,10,13],'7#9':[0,4,7,10,15],'7b5':[0,4,6,10],'7#5':[0,4,8,10],'7alt':[0,4,8,10,13],
 '7#11':[0,4,7,10,18],'9#11':[0,4,10,14,18],'maj7#11':[0,4,7,11,18],'maj9#11':[0,4,11,14,18],'maj7#5':[0,4,8,11],m11:[0,3,7,10,14,17],m13:[0,3,10,14,21],13:[0,4,10,14,21],maj13:[0,4,11,14,21],add9:[0,4,7,14],madd9:[0,3,7,14],5:[0,7],mmaj7:[0,3,7,11],mmaj9:[0,3,7,11,14],m7b9:[0,3,7,10,13],'7sus4b9':[0,5,7,10,13],'7b13':[0,4,7,10,20],11:[0,7,10,14,17],'7sus2':[0,2,7,10],'maj7sus2':[0,2,7,11],'maj7sus4':[0,5,7,11],'13b9':[0,4,10,13,21]};
const QA={M7:'maj7',M9:'maj9','Δ':'maj7','Δ7':'maj7','^7':'maj7',ma7:'maj7',ma9:'maj9','-':'m',min:'m','-7':'m7',min7:'m7','-9':'m9',min9:'m9','-11':'m11',min11:'m11',maj:'',M:'',sus:'sus4','7sus':'7sus4','9sus':'9sus4','13sus':'13sus4',sus7:'7sus4','ø':'m7b5','ø7':'m7b5','-7b5':'m7b5','°':'dim',o:'dim','°7':'dim7',o7:'dim7','+':'aug','+7':'7#5',alt:'7alt','6/9':'69','-6':'m6',min6:'m6','m(maj7)':'mmaj7',mM7:'mmaj7',mM9:'mmaj9','m(add9)':'madd9','(add9)':'add9',add2:'add9','2':'sus2','4':'sus4','maj7(#11)':'maj7#11','maj#11':'maj7#11','7(b9)':'7b9','7(#11)':'7#11','7(#9)':'7#9','7b9sus4':'7sus4b9','7sus4(b9)':'7sus4b9','7susb9':'7sus4b9',maj6:'6',M6:'6',mi:'m',mi7:'m7',mi9:'m9',dom7:'7',dom:'7',major:'',minor:'m','m6/9':'m69',maj69:'69',sus9:'9sus4','M7#11':'maj7#11','7#9#5':'7alt','7b9#5':'7alt','7#5#9':'7alt','7#5b9':'7alt','7b9b13':'7alt','7#9b13':'7alt',m7add11:'m11',minmaj7:'mmaj7',aug7:'7#5','7+':'7#5','maj7+':'maj7#5',min7b5:'m7b5',madd2:'madd9','m7b5b9':'m7b5'};
const pcOf=s=>{const m=/^([A-G])(bb|b|##|#)?$/.exec(s||'');if(!m)return null;const a={b:-1,bb:-2,'#':1,'##':2}[m[2]]||0;return (LPC[LET.indexOf(m[1])]+a+12)%12};
function parse(sym,loose){
  let s=String(sym||'').trim().replace(/♭/g,'b').replace(/♯/g,'#').replace(/\s+/g,'');
  const m=/^([A-G](?:b|#)?)(.*)$/.exec(s); if(!m)return null;
  let q=m[2].replace(/Maj|MAJ/g,'maj').replace(/Min|MIN/g,'min').replace(/Dim/g,'dim').replace(/Sus|SUS/g,'sus').replace(/Aug/g,'aug').replace(/Add|ADD/g,'add'),bass=null; const sl=/^(.*)\/([A-G](?:b|#)?)$/.exec(q); if(sl){q=sl[1];bass=sl[2]}
  const R=x=>Object.hasOwn(QU,x)?x:Object.hasOwn(QA,x)?QA[x]:null; let k=R(q);
  if(k===null&&loose){let z=q.replace(/[()]/g,'');k=R(z);while(k===null&&z.length>1){z=z.slice(0,-1);k=R(z)}}
  if(k===null)return null; const r=pcOf(m[1]),b=bass?pcOf(bass):r;
  return {root:r,rn:m[1],q:k,iv:QU[k],bass:b,sym:m[1]+k+(b!==r?'/'+bass:'')};
}
const spellFrom=(rn,iv)=>{const li=LET.indexOf(rn[0]),r=pcOf(rn),o={};let c=0,sg=0;iv.forEach((x,k)=>{const L=LET[(li+k)%7],pc=(r+x)%12,a=((pc-LPC[LET.indexOf(L)]+18)%12)-6;o[pc]=L+(a<0?'b'.repeat(-a):'#'.repeat(a));c+=Math.abs(a)>1?9:Math.abs(a);sg+=a});return {o,c,sg}};
const spCache={};
function spell(song){const k=song.root+song.scale;if(spCache[k])return spCache[k];const iv=SCALES[song.scale].i,a=ROOTS[song.root];let b=spellFrom(a,iv);if(ALT[a]){const c=spellFrom(ALT[a],iv);if(c.c<b.c)b=c}
  const o={...b.o};for(let p=0;p<12;p++)if(!o[p])o[p]=(b.sg<0?['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']:['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])[p];return spCache[k]=o}
const nn=(song,m,oct=true)=>{const s=spell(song)[((m%12)+12)%12];if(!oct)return s;const a=(s.match(/#/g)||[]).length-(s.slice(1).match(/b/g)||[]).length;return s+((m-LPC[LET.indexOf(s[0])]-a)/12-1)};
const noteNum=s=>{const m=/^([A-Ga-g])(bb|b|##|#)?(-?\d)$/.exec(String(s).trim().replace(/♭/g,'b').replace(/♯/g,'#'));if(!m)return null;const p=LPC[LET.indexOf(m[1].toUpperCase())]+({b:-1,bb:-2,'#':1,'##':2}[m[2]]||0);return 12*(+m[3]+1)+p};
const keyName=s=>spell(s)[s.root]+' '+SCALES[s.scale].n;
const pcs=s=>SCALES[s.scale].i.map(x=>(x+s.root)%12);
const inSc=(s,m)=>pcs(s).includes(((m%12)+12)%12);
const barT=s=>s.num*Q*4/s.den;
const pulses=s=>{if(s.den===4)return Array.from({length:s.num},(_,i)=>i*Q);return {6:[0,18],7:[0,12,24],9:[0,18,36],5:[0,18]}[s.num]||[0]};
const half=s=>s.den===8?({6:18,7:24,5:18}[s.num]||18):Math.ceil(s.num/2)*Q;
const newPart=(bars=4)=>({bars,mel:[],bass:[],bm:'root',ch:Array(bars*2).fill(''),cm:'long',cv:'',cl:'',cx:{},dr:[]});
const newSong=(o={})=>({v:1,id:'p'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),name:'Yeni parça',bpm:76,num:4,den:4,root:2,scale:'dorian',swing:0,ms:'piano',cs:'piano',parts:{A:newPart()},form:[{p:'A',n:1,on:'mcbd',x:''}],vol:{m:1,c:.8,b:.9,d:.8},st:'',skip:[],updated:0,...o});
/* yazma tarzı: parçanın içinde durur, notalara dokunmaz; yalnız ne sorulduğunu ve ne önerildiğini değiştirir */
/* I: Intro, V: Vamp. Bunlar kendi adıyla görünür ve bir satırları bir yerdir: Vamp ×4 tek yer, dört kez döner */
const PN=/^[A-IV]\d{0,2}$/,rk=k=>k[0]==='I'?'0':k[0],say=k=>k&&(k[0]==='I'||k[0]==='V')?(k[0]==='I'?'Intro':'Vamp')+(k[1]?' '+k.slice(1):''):k,keyOf=x=>String(x||'').trim().toUpperCase().replace(/^INTRO\s*/,'I').replace(/^VAMP\s*/,'V'),reps=r=>'IV'.includes(r.p[0])?1:r.n,byName=(a,b)=>rk(a)<rk(b)?-1:rk(a)>rk(b)?1:(+a.slice(1)||1)-(+b.slice(1)||1);
const STYLES=[['mel','Melodi ve form','Asıl yazı melodi ve formu. Akorlar açık kalır, birlikte çalarken bulunur; ortada doğaçlamaya yer vardır.'],['rit','Ritim ve katmanlar','Önce bir ritim. Bas, motif ve renk üstüne sırayla girer; parça katmanlarla büyür.'],['','Serbest','Belli bir yol yok, her katman eşit.']];
const styleOf=s=>STYLES.some(x=>x[0]===s.st)?s.st:'';
/* Nota alanının dikey penceresi. Kendi hâlinde bütün notaları gösterir (viewAuto); ▲ ▼ ya da nota adlarını sürüklemek pencereyi kaydırır, notalar yerinden oynamaz.
   Pencere {lo: en alttaki gam sesi, n: gam sesi sayısı}; k: kaç gam sesi yukarı (7 = bir oktav). */
const VR={m:[36,108],b:[24,72]};
function scStep(s,m,k){while(!inSc(s,m))m++;const d=k<0?-1:1;for(let n=Math.abs(k);n>0;){m+=d;if(inSc(s,m))n--}return m}
function viewAuto(s,ns,l,oct=0){const b=l==='b',z=b?4:2;let lo=(b?24:60)+(s.root+12-z)%12+z-(s.root>=9&&l==='m'?12:0)+oct*12,hi=lo+(b?16:17);if(ns.length){const[mn,mx]=VR[l];lo=Math.min(...ns)-2;hi=Math.max(...ns)+2;for(let k=0;hi-lo<(b?16:17);k++)k%2?hi++:lo--;if(hi>mx){lo-=hi-mx;hi=mx}if(lo<mn){hi=Math.max(hi,Math.min(mx,hi+mn-lo));lo=mn}lo=Math.min(lo,...ns);hi=Math.max(hi,...ns)}return{lo,hi}}
/* pencere hangi notalara göre kurulsun: bölümler birbirine yakın aralıktaysa hepsine (bölüm değişince satırlar yerinden oynamasın), değilse yalnız açık bölüme */
function fitNs(s,k,l,oct=0){const f=p=>(l==='b'?(p.bm==='own'?p.bass:bassLine(s,p)):[...p.mel,...(p.rf||[])]).map(e=>e[2]),own=f(s.parts[k]);if(!own.length&&oct)return own;const all=Object.values(s.parts).flatMap(f);return all.length&&Math.max(...all)-Math.min(...all)<=21?all:own}
function viewWin(s,ns,l,oct,w){const a=w||viewAuto(s,ns,l,oct),lo=scStep(s,a.lo,0);let n=0;for(let m=lo;m<=a.hi;m++)if(inSc(s,m))n++;return{lo,n:Math.max(8,Math.min(16,n))}}
function viewShift(s,w,k,l){const[mn,mx]=VR[l];let lo=scStep(s,w.lo,0);for(let i=Math.abs(k);i>0;i--){const x=scStep(s,lo,k<0?-1:1);if(k<0?x<mn:scStep(s,x,w.n-1)>mx)break;lo=x}return lo}
/* Ölçü döngüsü: olayların a–z arası, başa çekilmiş. Döngüyü aşan ses kesilir; önceden süren akor ve bas, başta yenisi yoksa yeniden vurulur. */
function loopEv(ev,a,z){const o=ev.filter(e=>e.t>=a-1e-6&&e.t<z-1e-6).map(e=>({...e,t:Math.max(0,e.t-a),l:Math.min(e.l,z-e.t)}));for(const k of['c','b'])if(!o.some(e=>e.k===k&&e.t<1e-6))for(const e of ev)if(e.k===k&&e.t<a-1e-6&&e.t+e.l>a+1)o.push({...e,t:0,l:Math.min(e.t+e.l,z)-a});return o.sort((x,y)=>x.t-y.t)}
/* görünen pencere: bar başlangıç, vis görünen ölçü sayısı; ikisi de kesirli olabilir. Sabit sayfa yok, son ölçü sona yaslanır */
const vClamp=(vis,n)=>Math.max(.5,Math.min(+vis||1,n));
function pageFix(bar,vis,n){return Math.max(0,Math.min(+bar||0,Math.max(0,n-vClamp(vis,n))))}
function pageOf(b,vis,n){return pageFix(Math.max(0,Math.min(n-1,b|0)),vis,n)}
function pageStep(bar,vis,n,d){return pageFix(d>0?Math.floor(bar+1e-6)+1:Math.ceil(bar-1e-6)-1,vis,n)}
/* yakınlaştırma basamakları: d>0 yaklaşır (daha az ölçü), d<0 uzaklaşır */
function zoomStep(vis,n,d){const Z=[.5,1,2,3,4,6,8,12,16].filter(z=>z<n);Z.push(n);return d>0?Z.filter(z=>z<vis-1e-3).pop()||Z[0]:Z.find(z=>z>vis+1e-3)||n}
/* görünen ölçüler: ucundan görünen (yüzde ikiden az) sayılmaz */
const seenBars=(bar,vis,n)=>[Math.max(0,Math.floor(bar+.02)),Math.min(n,Math.ceil(bar+vis-.02))];
/* Ölçü şeridi için: hangi ölçüde nota var. dur: olayın ikinci alanı uzunluk mu (melodi, bas) yoksa değil mi (davul). */
function barFill(ev,B,n,dur){const f=new Array(n).fill(false);for(const e of ev){const a=Math.floor((e[0]+1e-6)/B),z=dur?Math.floor((e[0]+Math.max(+e[1]||0,1e-3)-1e-3)/B):a;for(let b=Math.max(0,a);b<=Math.min(n-1,z);b++)f[b]=true}return f}
/* ---- formdaki yerler (D27) ---- Formun her geçişi ayrı bir yerdir: A, A2, B, C, B2… Bir yer dokunulmadıkça ilk gelişini izler; ayrılınca kendi hâli olur.
   parts anahtarı her zaman o bölümün ilk duyulduğu yerin adıdır (norm); aynı harfin öteki yerleri ya onu gösterir ya da kendi anahtarını taşır. */
function places(s){const o=[],c={},f={};s.form.forEach((r,i)=>{if(!s.parts[r.p])return;const L=r.p[0];for(let k=0;k<reps(r);k++){c[L]=(c[L]||0)+1;if(f[r.p]===undefined)f[r.p]=o.length;o.push({i,k,p:r.p,L,lb:L+(c[L]>1?c[L]:''),first:f[r.p]===o.length})}});for(const x of o){x.of=o[f[x.p]].lb;x.nm=say(x.lb);x.on=say(x.of);x.n=o.filter(y=>y.p===x.p).length}return o}
/* yalnız i. yerin bölümü ve adı: ekran her karede sorar, o yüzden liste kurmaz */
function placeAt(s,i){let j=0;for(const r of s.form){if(!s.parts[r.p])continue;if(i>=j&&i<j+reps(r)){const L=r.p[0];let c=0;for(const q of s.form){if(q===r){c+=i-j+1;break}if(s.parts[q.p]&&q.p[0]===L)c+=reps(q)}return{p:r.p,lb:L+(c>1?c:'')}}j+=reps(r)}return null}
/* bölüm adlarını yerleriyle eşitler; değişen adları döndürür (yoksa null) */
function norm(s){const P=places(s),m={},c={};for(const x of P){c[x.L]=(c[x.L]||0)+1;if(!(x.p in m))m[x.p]=x.lb}const K=Object.keys(s.parts);for(const k of[...K].sort(byName))if(!(k in m)){const L=k[0];c[L]=(c[L]||0)+1;m[k]=L+(c[L]>1?c[L]:'')}
  if(K.every(k=>m[k]===k))return null;const o={};for(const k of[...K].sort((a,b)=>byName(m[a],m[b])))o[m[k]]=s.parts[k];s.parts=o;for(const f of s.form)if(m[f.p])f.p=m[f.p];return m}
/* i. yeri tek başına bir satır yapar (A ×3 içinden biri gibi); satırın yerini döndürür. Yer sırası değişmez. */
function iso(s,i){const x=places(s)[i],r=s.form[x.i];if(reps(r)===1)return x.i;const L=[];if(x.k)L.push({...r,n:x.k});L.push({...r,n:1,x:x.k?'':r.x});if(x.k<r.n-1)L.push({...r,n:r.n-1-x.k,x:''});s.form.splice(x.i,1,...L);return x.i+(x.k?1:0)}
const TMP='99';
/* i. yere kendi kopyasını verir; geçici adını döndürür (ardından norm çağrılır) */
function split(s,i){const x=places(s)[i];if(!x)return null;const j=iso(s,i),t=x.L+TMP;s.parts[t]=JSON.parse(JSON.stringify(s.parts[x.p]));s.form[j]={...s.form[j],p:t};return t}
const drop0=(s,k)=>{if(!s.form.some(f=>f.p===k))delete s.parts[k]};
/* i. yer yeniden aynı harfin ilk yeriyle aynı olur; kendi hâli başka yerde çalmıyorsa silinir */
function join(s,i){const P=places(s),x=P[i],h=P.find(y=>y.L===x.L);if(!x||h.p===x.p)return false;const j=iso(s,i);s.form[j]={...s.form[j],p:h.p};drop0(s,x.p);return true}
/* p bölümünü at. yerin arkasına koyar (-1: en başa) ve yeni yerin sırasını döndürür */
function insertAt(s,at,p,on){const r={p,n:1,on:on||'mcbd',x:''},P=places(s);if(at<0||!P.length){s.form.unshift(r);return 0}at=Math.min(at,P.length-1);const x=P[at],f=s.form[x.i];if(x.k<reps(f)-1)s.form.splice(x.i,1,{...f,n:x.k+1},r,{...f,n:f.n-1-x.k,x:''});else s.form.splice(x.i+1,0,r);return at+1}
/* i. yeri formdan çıkarır; bölümü başka yerde çalmıyorsa onu da siler */
function removeAt(s,i){const x=places(s)[i];if(!x)return;s.form.splice(iso(s,i),1);drop0(s,x.p)}
/* ---- az ve büyük bölüm ---- i. yer ile arkasındaki tek bölüm olur, duyulan aynı kalır. Bir yarıda kapalı olan katmanın notaları o yarıda silinir (zaten duyulmuyordu);
   akorun çalımı ve dizilişi yarı yarıya p.cy'de saklanır; akorsuz başlayan ikinci yarı N.C. alır; kendiliğinden yürüyen bas yazılı notaya döner. */
function mergeNo(s,i){const P=places(s),x=P[i],y=P[i+1];if(!x||!y)return'Arkasında birleşecek bölüm yok.';const r=s.form[x.i],q=s.form[y.i];if((reps(r)===1&&r.n>1)||(reps(q)===1&&q.n>1))return'Dönen bir Vamp birleşmez; önce tekrarını ×1 yap.';if(!!r.o!==!!q.o)return'Biri doğaçlamaya açık, öteki değil; birleşmez.';{const g=s.parts[x.p],h=s.parts[y.p];if((g.ms||'')!==(h.ms||'')&&(g.mel.length||(g.rf||[]).length)&&(h.mel.length||(h.rf||[]).length))return'Melodilerini ayrı çalgılar çalıyor; birleşmez.';if((g.dy||0)!==(h.dy||0))return'Şiddetleri farklı; birleşirse biri kaybolur.';if(isBr(g)!==isBr(h)&&g.dr.length&&h.dr.length)return'Birinde fırça, ötekinde baget var; birleşmez.'}const n=s.parts[x.p].bars+s.parts[y.p].bars;return n>16?`Birlikte ${n} ölçü ederler; bir bölüm en çok 16 ölçü.`:null}
function merge(s,i){if(mergeNo(s,i))return-1;const P=places(s),x=P[i],y=P[i+1],a=iso(s,i),b=iso(s,i+1),r=s.form[a],q=s.form[b],on=[...'mcbd'].filter(l=>r.on.includes(l)||q.on.includes(l)),mute=(l,f)=>on.includes(l)&&!f.on.includes(l);
  const half2=(k,f)=>{const z=JSON.parse(JSON.stringify(s.parts[k])),ln=mute('b',f)||z.bm==='off'?[]:bassLine(s,z).map(e=>[Math.round(e[0]),Math.max(1,Math.round(e[1])),e[2]]);if(mute('m',f)){z.mel=[];if(z.rf)z.rf=[]}if(mute('d',f))z.dr=[];if(mute('c',f)||z.cm==='off')z.ch=z.ch.map(()=>'');z.st0={m:z.cm,v:z.cv||'',...(z.bm==='off'?{k:1}:{})};z.ln=ln;z.has=z.ch.some(c=>c&&c!==NC);return z};
  const p=half2(x.p,r),w=half2(y.p,q),T0=p.bars*barT(s),o=p.bars*2,sh=L=>L.map(e=>[e[0]+T0,e[1],...e.slice(2)]),lead=p.has||!w.has?p:w,m=newPart(p.bars+w.bars);if(p.dy)m.dy=p.dy;{const z=p.mel.length||(p.rf||[]).length?p:w;if(z.ms)m.ms=z.ms}if((p.dr.length?p:w.dr.length?w:p).dk==='br')m.dk='br';
  m.mel=[...p.mel,...sh(w.mel)];if(p.rf||w.rf)m.rf=[...(p.rf||[]),...sh(w.rf||[])];m.dr=[...p.dr,...sh(w.dr)];
  if(!on.includes('b')&&p.bm===w.bm&&p.bm!=='own'){m.bm=p.bm;m.bass=[]}else{m.bm='own';m.bass=[...p.ln,...sh(w.ln)]}
  if(p.has&&!w.ch[0])w.ch[0]=NC;m.ch=[...p.ch,...w.ch];m.cm=lead.cm;m.cv=lead.cv;m.cl=lead.cl;const cx={};for(const[z,d]of[[p,0],[w,o]])z.ch.forEach((c,k)=>{if(!c||c===NC)return;const l=(z.cx&&z.cx[k])??z.cl??'';if(l!==(m.cl||''))cx[k+d]=l});m.cx=cx;
  const cy={};for(const[z,d]of[[p,0],[w,o]])if(z.has){const Y={0:z.st0,...(z.cy||{})};for(const k in Y)cy[+k+d]=Y[k]}{const v=Object.values(cy);if(v.length>1||v.some(c=>c.k))m.cy=cy}
  const key=z=>JSON.stringify(Object.keys(z).sort().map(k=>[k,z[k]])),same=Object.keys(s.parts).find(k=>key(s.parts[k])===key(m)),t=same||x.L+'97';if(!same)s.parts[t]=m;
  s.form.splice(a,2,{...r,p:t,n:1,on:on.join(''),x:[r.x,q.x].filter(Boolean).join(' · ').slice(0,80)});if(x.p!==t)drop0(s,x.p);if(y.p!==t&&s.parts[y.p])drop0(s,y.p);return i}
/* i. yerin çaldığı bölümün harfini değiştirir (onu izleyen yerlerle birlikte); harf kullanılıyorsa onun bir çeşitlemesi olur: A2 */
function relabel(s,i,L){const P=places(s),x=P[i];if(!x||x.L===L||(x.L==='A'&&!P.some(y=>y.L==='A'&&y.p!==x.p)))return-1;const t=L+'97';s.parts[t]=s.parts[x.p];delete s.parts[x.p];for(const f of s.form)if(f.p===x.p)f.p=t;return places(s).findIndex(y=>y.i===x.i)}
/* ad (A, B2…) hangi bölümü gösteriyor: önce kendi hâli, sonra o addaki yer */
const partOf=(s,n)=>s.parts[n]?n:(places(s).find(x=>x.lb===n)||{}).p;
function setBars(s,p,n){n=Math.max(1,Math.min(16,n|0));const B=barT(s),L=n*B;p.bars=n;const c=p.ch.slice(0,n*2);while(c.length<n*2)c.push('');p.ch=c;for(const k of['mel','bass','rf'])if(p[k])p[k]=p[k].filter(e=>e[0]<L).map(e=>[e[0],Math.min(e[1],L-e[0]),...e.slice(2)]);p.dr=p.dr.filter(e=>e[0]<L);for(const k in p.cx||{})if(+k>=n*2)delete p.cx[k];for(const k in p.cy||{})if(+k>=n*2)delete p.cy[k]}
/* N.C.: akor burada susar, yeni akora kadar */
const NC='N.C.';
function spans(s,p){const B=barT(s),h=half(s),L=p.bars*B,o=[];p.ch.forEach((c,i)=>{if(!c)return;const x=c===NC?null:parse(c);if(!x&&c!==NC)return;const t=(i>>1)*B+(i&1?h:0),z=o[o.length-1];if(z&&!z.nc)z.l=t-z.t;if(x)o.push({t,l:L-t,c:x,i});else if(z)z.nc=1});return o}
const chordAt=(sp,t)=>{let r=null;for(const x of sp)if(x.t<=t)r=x;return r&&r.nc&&t>=r.t+r.l?null:r};
function voice(c,prev,keepRoot){
  let iv=[...c.iv]; if(iv.length>=5){iv=iv.filter(x=>x!==7);if(iv.length>=5||!keepRoot)iv=iv.filter(x=>x!==0)} if(iv.length>4)iv=iv.slice(0,4);
  const p=[...new Set(iv.map(x=>(c.root+x)%12))].sort((a,b)=>a-b);let best=null,bc=1e9;
  for(let r=0;r<p.length;r++){const rot=[...p.slice(r),...p.slice(0,r)];
    for(let L=48;L<=68;L++){if(L%12!==rot[0])continue;const v=[L];for(let i=1;i<rot.length;i++){let x=v[i-1]+1;while(x%12!==rot[i])x++;v.push(x)}
      const alts=[v];if(v.length===4){const d=[...v];d[2]-=12;alts.push(d.sort((a,b)=>a-b))}
      alts.forEach((w,ai)=>{if(w[0]<47||w[w.length-1]>79)return;const mean=w.reduce((a,b)=>a+b)/w.length;let k=.35*Math.abs(mean-62)-(ai?1:0);if(w[1]-w[0]<3&&w[0]<60)k+=3;for(let i=1;i<w.length;i++)if(w[i]-w[i-1]===1)k+=1;
        if(prev)k+=w.reduce((a,x)=>a+Math.min(...prev.map(y=>Math.abs(x-y))),0)*.8;if(k<bc){bc=k;best=w}})}}
  return best||p.map(x=>60+x)}
/* ---- küme sesler: akor sesleri ve yanlarındaki gerilimler yan yana, ikili aralıklarla dizilir ---- */
function cluster(c,prev,keepRoot,s){
  const cp=[...new Set(c.iv.map(x=>(c.root+x)%12))],sc=s?pcs(s):null,dia=!!sc&&cp.every(x=>sc.includes(x)),
    ten=(dia?[2,5,6,9]:c.iv.includes(3)?[2,5]:[2,9]).map(x=>(c.root+x)%12).filter(x=>!cp.includes(x)&&!cp.includes((x+11)%12)&&(!dia||sc.includes(x))),
    pool=[...cp,...ten],g=k=>{const x=c.iv.find(v=>k.includes(v));return x===undefined?-1:(c.root+x)%12},g3=g([3,4])<0?g([2,5]):g([3,4]),g7=g([10,11])<0?g([9]):g([10,11]),
    col=c.iv.filter(x=>x>11||x===6||x===8).map(x=>(c.root+x)%12),N=[],n=Math.min(4,pool.length);for(let m=55;m<=79;m++)if(pool.includes(m%12))N.push(m);
  let best=null,bk=-1e9;
  const go=(w,from)=>{if(w.length<n){for(let j=from;j<N.length&&N[j]<=w[0]+8;j++)go([...w,N[j]],j+1);return}
    const d=w.slice(1).map((x,i)=>x-w[i]),sec=d.filter(x=>x<=2).length,semi=d.filter(x=>x===1).length,ct=w.filter(x=>cp.includes(x%12)).length;
    if(d.some(x=>x>4)||sec<Math.min(2,n-1)||ct<Math.min(2,cp.length))return;
    let k=(w.some(x=>x%12===g3)?2.5:0)+(g7>=0&&w.some(x=>x%12===g7)?2.5:0)+(keepRoot&&w.some(x=>x%12===c.root)?1.5:0)+1.5*col.filter(x=>w.some(y=>y%12===x)).length+.7*sec+(semi===1?.5:semi>1?-.8*(semi-1):0)+.4*ct-.3*Math.abs(w.reduce((a,b)=>a+b)/n-63)-(d.some((x,i)=>x===1&&w[i]<57)?1.5:0);
    for(let i=1;i<d.length;i++)if(d[i]===1&&d[i-1]===1)k-=3;
    if(prev)k-=.35*w.reduce((a,x)=>a+Math.min(...prev.map(y=>Math.abs(x-y))),0);
    if(k>bk){bk=k;best=w}};
  for(let i=0;i<N.length&&N[i]<=71;i++)go([N[i]],i+1);
  return best||voice(c,prev,keepRoot)}
/* Akor uzunluğu: akor kendi süresi içinde hangi anlarda yeniden vurulur. p.cl bölümün ayarı, p.cx tek akorunki. '' = her ölçü, 2/4 = iki/dört ölçüde bir,
   hold = sonraki akora kadar tek vuruş, h = ikilik, q = dörtlük. Ölçü çizgisine göre sayılır. */
const CLEN=[['q','Dörtlük'],['h','İkilik'],['','1 ölçü'],['2','2 ölçü'],['4','4 ölçü'],['hold','Sonraki akora kadar']];
function chHits(s,x,m){const B=barT(s),z=x.t+x.l,o=[x.t];if(m==='hold')return o;const b0=Math.floor(x.t/B),st=m==='2'?2:m==='4'?4:1,in1=m==='q'?(s.den===8?pulses(s):Array.from({length:s.num},(_,i)=>i*Q*4/s.den)):m==='h'?[0,half(s)]:[0];for(let b=b0;b*B<z;b+=st)for(const d of in1){const t=b*B+d;if(t>x.t+1e-6&&t<z-1e-6)o.push(t)}return o}
/* p.cy (birleşmiş bölümde): {yer:{m:çalım,v:küme mi,k:bas yok mu}}, o yerden sonra akor böyle çalar; böylece birleşen iki yarı eskisi gibi duyulur */
function comp(s,p){const o=[],B=barT(s);let pv=null;if(p.cm==='off')return o;const cy=p.cy||{},ks=Object.keys(cy).map(Number).sort((a,b)=>a-b);let kr=p.bm==='off',cm=p.cm,cv=p.cv,j=0;
  for(const x of spans(s,p)){while(j<ks.length&&ks[j]<=x.i){const z=cy[ks[j++]];pv=null;cm=z.m;cv=z.v;kr=!!z.k}const v=cv==='cl'?cluster(x.c,pv,kr,s):voice(x.c,pv,kr);pv=v;
    if(cm==='long'){const hs=chHits(s,x,(p.cx&&p.cx[x.i])??p.cl??'');hs.forEach((t,k)=>{const e=hs[k+1]??x.t+x.l;for(const n of v)o.push([t,e-t,n,t%B?.44:.5])})}
    else if(cm==='broken'){const st=6,seq=[...v,...v.slice(1,-1).reverse()];for(let t=x.t,i=0;t<x.t+x.l;t+=st,i++)o.push([t,Math.min(st*3,x.t+x.l-t),seq[i%seq.length],i%seq.length?.42:.52])}
    else{for(let b=Math.floor(x.t/B)*B;b<x.t+x.l;b+=B){for(const[d,l,vv]of[[0,9,.55],[s.den===8?half(s):18,8,.45]]){const t=b+d;if(t>=x.t&&t<x.t+x.l)v.forEach(n=>o.push([t,Math.min(l,x.t+x.l-t),n,vv]))}}}}
  return o}
const bn=(pc,prev=36)=>{let b=null;for(let m=28;m<=50;m++)if(m%12===pc&&(b===null||Math.abs(m-prev)<Math.abs(b-prev)))b=m;return b};
function bassLine(s,p){if(p.bm==='own')return p.bass.map(e=>[...e,.7]);if(p.bm==='off')return[];const B=barT(s),o=[],sp=spans(s,p);let pv=36;
  if(p.bm==='pedal'){if(!sp.length)return o;const r=bn(s.root,36);for(let t=0;t<p.bars*B;t+=B)o.push([t,B,r,.68]);return o}
  sp.forEach((x,i)=>{const r=bn(x.c.bass,pv>43?38:pv),nx=sp[(i+1)%sp.length],end=x.t+x.l;pv=r;
    if(p.bm==='root'){for(let t=x.t;t<end;){const e=Math.min(end,(Math.floor(t/B)+1)*B);o.push([t,e-t,r,.7]);t=e}}
    else if(p.bm==='two'){for(let t=x.t;t<end;){const b=Math.floor(t/B)*B,e=Math.min(end,b+B),h=b+half(s);if(t<h&&e>h){const f=x.c.iv.includes(7)?7:(x.c.iv.includes(6)?6:x.c.iv.includes(8)?8:7);let y=r+f;if(y>48)y-=12;o.push([t,h-t,r,.72],[h,e-h,y,.62])}else o.push([t,e-t,r,.7]);t=e}}
    else{const st=s.den===8?6:Q,n=Math.max(1,Math.round(x.l/st)),tones=x.c.iv.slice(0,4).map(k=>k%12),nr=bn(nx.c.bass,r);let cur=r;const dir=nr>r||(nr===r&&r<38)?1:-1;
      for(let k=0;k<n;k++){let m=r;if(k===n-1&&n>1){const a=inSc(s,nr-dir*2)?nr-dir*2:nr-dir;m=n===2?(tones.includes(7)?(r+7>48?r-5:r+7):a):a}else if(k){const c=[];for(let y=cur-6;y<=cur+6;y++)if(y!==cur&&y>=28&&y<=52&&(tones.includes((y-r+120)%12)||(k%2&&inSc(s,y))))c.push(y);const want=cur+dir*3;c.sort((a,b)=>Math.abs(a-want)-Math.abs(b-want));m=c[0]??cur}
        if(m<28)m+=12;o.push([x.t+k*st,Math.min(st,end-x.t-k*st),m,k?.62:.72]);cur=m}pv=cur}});
  return o}
const warp=(s,t)=>{if(!s.swing)return t;const q=Math.floor(t/Q)*Q,r=t-q;return q+(r<=6?r*8/6:8+(r-6)*4/6)};
/* riff: melodinin altındaki ikinci ses (D26) */
const rfVol=s=>s.vol&&s.vol.r!=null?+s.vol.r:.6;
function events(s,name,on='mcbd'){const p=s.parts[name],o=[];if(!p)return o;const w=(t,l)=>{const a=warp(s,t);return[a,warp(s,t+l)-a]};
  const dy=dynOf(p)[2];if(on.includes('m')){let pe=-99;for(const e of [...p.mel].sort((a,b)=>a[0]-b[0])){const[t,l]=w(e[0],e[1]);o.push({t,l,k:'m',n:e[2],v:e[3]??.72+(e[0]%barT(s)===0?.08:0),...(e[0]-pe>=0&&e[0]-pe<=1?{lg:1}:{}),...(p.ms?{i:p.ms}:{})});pe=e[0]+e[1]}}
  /* tenor tek ses çalar: melodi ondayken riff gitara geçer */if(on.includes('m')&&p.rf){const v=.72*rfVol(s),mi=p.ms||s.ms,ri=mi==='tenor'?'egtr':p.ms||'';for(const e of p.rf){const[t,l]=w(e[0],e[1]);if(v>0)o.push({t,l,k:'m',n:e[2],v:e[3]!=null?e[3]*rfVol(s):v,r:1,...(ri?{i:ri}:{})})}}
  if(on.includes('c'))for(const e of comp(s,p)){const[t,l]=w(e[0],e[1]);o.push({t,l,k:'c',n:e[2],v:e[3]})}
  if(on.includes('b'))for(const e of bassLine(s,p)){const[t,l]=w(e[0],e[1]);o.push({t,l,k:'b',n:e[2],v:e[3],...(s.bs?{i:s.bs}:{})})}
  if(on.includes('d')){const B=barT(s),st=p.dr.filter(e=>e[1]==='st').map(e=>e[0]).sort((a,b)=>a-b),br=isBr(p);for(const e of p.dr){const[t]=w(e[0],3),l=e[1]==='st'?Math.max(6,Math.min(B,(st.find(x=>x>e[0]+.01)??p.bars*B)-e[0])):3;o.push({t,l,k:'d',n:e[1],v:e[2],...(br?{b:1}:{})})}}
  if(dy!==1)for(const e of o)e.v*=dy;
  return o.sort((a,b)=>a.t-b.t)}
function formSeq(s){const ev=[],bl=[];let t=0;s.form.forEach((f,i)=>{const p=s.parts[f.p];if(!p)return;const L=p.bars*barT(s);bl.push({i,t,l:L*f.n,p:f.p,one:L});for(let k=0;k<f.n;k++){for(const e of events(s,f.p,f.on))ev.push({...e,t:e.t+t});t+=L}});return{ev,len:t,bl}}
/* ---- Akor adayları ve hazır öneriler (Claude'suz, anında) ---- */
const FEEL=['ev gibi, dinleniyor','bir adım yana kayıyor','aynı ışık, başka oda','açılıyor, nefes alıyor','ayakta, ileri bakıyor','yumuşak bir dönüş','eve dönmeye hazır'];
function cands(s){const iv=SCALES[s.scale].i,sp=spell(s),at=(d,k)=>{const x=d+k;return iv[x%7]+12*Math.floor(x/7)},o=[];
  for(let d=0;d<7;d++){const r=iv[d],a=at(d,2)-r,b=at(d,4)-r,c=at(d,6)-r,n9=at(d,8)-r,f4=at(d,3)-r,rn=sp[(s.root+r)%12];
    const q={'4,7,11':'maj7','3,7,10':'m7','4,7,10':'7','3,6,10':'m7b5','3,6,9':'dim7','3,7,11':'mmaj7','4,8,11':'maj7#5','4,8,10':'7#5','4,6,10':'7b5'}[[a,b,c]]||(a===3?'m':'');
    const col=b===7?(a===4?(c===10?'çekişli':'aydınlık'):'gölgeli'):'huzursuz',push=(sym,f,ty)=>o.push({d,sym,feel:f,ty});
    push(rn+q,`${col}; ${FEEL[d]}`,'7'); if(n9===14&&QU[q.replace('7','9')]&&b===7)push(rn+q.replace('7','9'),`${col}, daha geniş; ${FEEL[d]}`,'9');
    if(f4===5&&b===7&&c===10)push(rn+'7sus4','askıda, açık; karar vermiyor','sus'); if(d&&b===7)push(rn+(a===3?'m':'')+'/'+sp[s.root],'altta ton sabit, üstü hareket ediyor','ped')}
  return o}
function fit(s,p,t0,t1,sym){const c=parse(sym);if(!c)return-9;const cp=c.iv.map(x=>(c.root+x)%12),pl=pulses(s);let a=0,w=0;for(const[t,l,n]of p.mel){const ov=Math.min(t+l,t1)-Math.max(t,t0);if(ov<=0)continue;const pc=n%12,k=ov*(pl.includes(t%barT(s))?1.5:1);w+=k;a+=k*(cp.includes(pc)?1:cp.includes((pc+11)%12)?-1.2:.2)}return w?a/w:0}
function suggest(s,p,i){const B=barT(s),h=half(s),t0=(i>>1)*B+(i&1?h:0),t1=(i&1)||p.ch[i+1]?(i&1?(i>>1)*B+B:t0+h):t0+B;return cands(s).map(c=>({...c,fit:fit(s,p,t0,t1,c.sym)})).sort((a,b)=>b.fit-a.fit||a.d-b.d)}
function progress(s,p,mood,seed=0){const B=barT(s),C=cands(s).filter(c=>mood==='still'?c.ty==='ped'||(c.d===0&&c.ty!=='7')||(c.d===0&&c.ty==='7'):mood==='wave'?c.ty!=='ped'&&c.ty!=='sus':c.ty!=='ped'),n=p.bars;
  const tr=(a,b,k)=>{const m=(b.d-a.d+7)%7,same=a.sym===b.sym;if(mood==='still')return same?(k%2?-.6:.2):b.d===a.d?-.4:.15;if(mood==='wave')return same||m===0?-1.2:(m===1||m===6?.6:m===2||m===5?.45:.15);return same||m===0?-1.5:(m===3?.8:m===1?.4:m===5?.3:.1)};
  let R=C.map((c,j)=>({s:(c.d===0?1.6:-1)+fit(s,p,0,B,c.sym)*2+((j*7+seed*13)%5)*.12*(seed?1:0)-(c.feel.startsWith('huzur')?.5:0),path:[c]}));
  for(let k=1;k<n;k++)R=C.map((c,j)=>{let b=null;for(const r of R){let v=r.s+tr(r.path[k-1],c,k)*1.3;if(!b||v>b.v)b={v,r}}const last=k===n-1,e=fit(s,p,k*B,k*B+B,c.sym)*2+(((j+1)*(k+3)*(seed+1)*5)%7)*.1*(seed?1:0)-(c.feel.startsWith('huzur')?.7:0)+(last&&mood==='trip'?(c.d===4||c.d===6||c.ty==='sus'?.9:0):0)-(last&&c.d===0&&n>2&&mood!=='still'?.8:0);return{s:b.v+e,path:[...b.r.path,c]}});
  return R.sort((a,b)=>b.s-a.s)[0].path.map(c=>c.sym)}
/* ---- Davul başlangıçları ---- */
function groove(s,id,bars){const B=barT(s),pl=pulses(s),o=[],q=s.den===4;for(let b=0;b<bars;b++){const z=b*B,h=(t,r,v)=>t<B&&o.push([z+t,r,v]);
  if(id==='swing'){pl.forEach((t,i)=>{h(t,'ride',i%2?.8:.65);if(q&&i%2)h(t+6,'ride',.45);if(i%2)h(t,'ped',.6)});h(0,'kick',.35)}
  else if(id==='open'){h(0,'ride',.6);pl.slice(1).forEach((t,i)=>h(t+(i%2&&q?6:0),'ride',.45));if(b%2===0)h(0,'kick',.45);else h(half(s)+6,'kick',.35);h(half(s),'ped',.5);if(b%4===3)h(B-6,'sn',.3)}
  else if(id==='even'){for(let t=0;t<B;t+=6)h(t,'ride',t%12?.42:.65);h(0,'kick',.75);if(q&&s.num>=4)h(30,'kick',.55);h(half(s),'rim',.65)}
  else if(id==='beat'){for(let t=0;t<B;t+=6)h(t,'hh',t%12?.42:.68);h(0,'kick',.8);if(q&&s.num>=4)h(30,'kick',.6);if(q)pl.forEach((t,i)=>i%2&&h(t,'sn',.8));else h(half(s),'sn',.8)}
  else if(id==='stir'){h(0,'st',.5);h(half(s),'st',.5);pl.forEach((t,i)=>{if(i%2)h(t,'sn',.4)});if(q&&b%2)h(B-6,'sn',.35);h(half(s),'ped',.4)}
  else if(id==='brush'){pl.forEach((t,i)=>{h(t,'sn',i%2?.45:.3);if(q)h(t+6,'sn',.25)});h(half(s),'ped',.55);h(0,'kick',.4)}}return o.sort((a,b)=>a[0]-b[0])}
/* ---- sürtüşen nota: akorun bir sesinin yarım ses üstünde uzun duran melodi notası ---- */
function clashes(s,p){const sp=spans(s,p),o=[];for(const e of p.mel){if(e[1]<Q)continue;for(const x of sp){const ov=Math.min(e[0]+e[1],x.t+x.l)-Math.max(e[0],x.t);if(ov<9)continue;const cp=x.c.iv.map(k=>(x.c.root+k)%12),pc=((e[2]%12)+12)%12;if(!cp.includes(pc)&&cp.includes((pc+11)%12)){o.push({t:Math.max(e[0],x.t),n:e[2],sym:x.c.sym,e});break}}}return o}
/* ---- ritme ses ver: ritim aynı kalır, seslere üç ayrı yön ---- */
const SHAPES=[
 ['Yay','Yükselir, ortada tepe yapar, eve döner.',x=>Math.sin(Math.PI*x)*.95,'home'],
 ['Soru, cevap','İlk yarı soru gibi havada kalır, ikinci yarı cevap verip eve iner.',x=>x<.5?.1+x*1.1:.75-(x-.5)*1.5,'home'],
 ['Az nota','Neredeyse tek ses, yalnız vurgularda kıpırdar. Boşluklu.',null,'home'],
 ['İniş','Yukarıdan başlar, basamak basamak eve iner.',x=>1-x,'home'],
 ['Dalga','Gider gelir, sonunda havada kalır.',(x,c)=>.5+.38*Math.sin(2*Math.PI*x*c),'open'],
 ['Tırmanış','Aşağıdan başlar, durmadan yükselir, açık biter.',x=>x*.9,'open']];
function contours(s,p,seed=0){const ev=[...p.mel].sort((a,b)=>a[0]-b[0]||b[2]-a[2]).filter((e,i,a)=>!i||e[0]!==a[i-1][0]);if(!ev.length)return[];
  const sp=spans(s,p),B=barT(s),pl=pulses(s),lad=[];for(let m=55;m<=88;m++)if(inSc(s,m))lad.push(m);
  const home=lad.findIndex(m=>m%12===s.root&&m>=60),N=7,cyc=Math.max(1,Math.round(p.bars/2)),span=Math.max(...ev.map(e=>e[0]+e[1])),n=ev.length;
  const near=(idx,ok)=>{for(const d of[0,1,-1,2,-2,3,-3])if(lad[idx+d]!==undefined&&ok(lad[idx+d]))return idx+d;return idx};
  return [0,1,2].map(k=>SHAPES[k+3*(seed%2)]).map(([name,why,f,fin])=>{let pv=null,rep=0;
    const mel=ev.map((e,i)=>{const x=n>1?e[0]/span:0,c=chordAt(sp,e[0]),strong=e[1]>=Q||pl.includes(e[0]%B);let idx;
      if(!f){idx=home+4;if(i&&e[0]%B===0)idx=home+(Math.floor(e[0]/B)%2?5:2);else if(e[1]>=2*Q)idx=home+(i%2?4:3)}
      else idx=home+Math.round(f(x,cyc)*N);
      if(strong&&c){const cp=c.c.iv.map(z=>(c.c.root+z)%12);idx=near(idx,m=>cp.includes(m%12))}
      if(pv!==null){if(idx-pv>4)idx=pv+4;if(pv-idx>4)idx=pv-4;if(idx===pv){rep++;if(f&&rep>1){idx+=f(Math.min(1,x+.05),cyc)>=f(x,cyc)?1:-1;rep=0}}else rep=0}
      if(i===n-1&&n>1){const ok=fin==='home'?m=>m%12===s.root:m=>m%12===(s.root+7)%12||m%12===lad[home+1]%12,c=[];for(let j=Math.max(0,pv-4);j<=Math.min(lad.length-1,pv+4);j++)if(ok(lad[j]))c.push(j);if(c.length)idx=c.sort((u,v)=>Math.abs(u-idx)-Math.abs(v-idx)||u-v)[0]}
      idx=Math.max(0,Math.min(lad.length-1,idx));pv=idx;return[e[0],e[1],lad[idx]]});
    return{name,why,mel}})}
/* ---- şaşırt: parça aynen kalır, tek bir küçük detay değişir ---- */
const FLAT=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'];
function twists(s,p,seed=0){
  const ev=[...p.mel].sort((a,b)=>a[0]-b[0]||b[2]-a[2]).map(e=>[e[0],e[1],e[2]]),n=ev.length,B=barT(s),L=p.bars*B;if(n<3)return[];
  const idx=ev.map((_,i)=>i),mid=idx.filter(i=>i>0&&i<n-1),cp=()=>ev.map(e=>[...e]),bar=e=>Math.floor(e[0]/B)+1,nm=m=>nn(s,m,false),okR=m=>m.every(e=>e[2]>=36&&e[2]<=108),
    out=(m,d)=>!inSc(s,m+d)?d:!inSc(s,m-d)?-d:0,PL=pulses(s);
  const build=v=>{const o=[],pick=a=>a.length?a[v%a.length]:undefined,add=(id,name,why,mel)=>{if(mel&&okR(mel)&&JSON.stringify(mel)!==JSON.stringify(ev))o.push({id,name,why,mel})};
    {const i=pick(mid.filter(i=>ev[i][1]>=6).sort((a,b)=>ev[b][1]-ev[a][1]||b-a));
      if(i!==undefined){const m=cp(),d=out(ev[i][2],v%2?1:-1);if(d){m[i][2]+=d;add('wrong','Tek yanlış nota',`${bar(ev[i])}. ölçüdeki ${nm(ev[i][2])} yarım ses ${d>0?'yukarıda':'aşağıda'} (${nm(m[i][2])}): gamın dışında tek bir nota. Gerisi aynı.`,m)}}}
    {const bo=e=>Math.floor(e[0]/B),b=pick([...new Set(ev.map(bo))].filter(b=>ev.filter(e=>bo(e)===b).length>=2).reverse());
      if(b!==undefined){const m=[];ev.forEach((e,i)=>{if(bo(e)!==b){m.push([...e]);return}const t=e[0]+6,nx=ev.slice(i+1).find(x=>bo(x)!==b),l=Math.min(e[1],Math.min(L,nx?nx[0]:L)-t);if(l>=3)m.push([t,l,e[2]])});
        add('shift','Kayan vurgu',`${b+1}. ölçü bir sekizlik geç giriyor. Notalar aynı, vurgu yer değiştiriyor.`,m)}}
    {const m=cp();m.pop();add('hang','Havada kalan cümle','Son nota yok. Cümle bitmiyor, soru gibi havada kalıyor.',m)}
    {const i=pick([...mid].sort((a,b)=>Math.abs(a-.6*n)-Math.abs(b-.6*n)||a-b));
      if(i!==undefined){const m=cp(),d=ev[i][2]+12<=86?12:-12;m[i][2]+=d;add('leap','Fırlayan nota',`${bar(ev[i])}. ölçüdeki ${nm(ev[i][2])} bir oktav ${d>0?'yukarıda':'aşağıda'}. Aynı nota, beklenmedik yerden.`,m)}}
    {const lb=Math.floor(ev[n-1][0]/B);let c=idx.filter(i=>Math.floor(ev[i][0]/B)===lb);if(c.length===n||c.length<2)c=idx.slice(-Math.max(2,Math.floor(n/3)));
      const d=v%2?-1:1,m=cp();c.forEach(i=>m[i][2]+=d);add('slip','Kayan zemin',`Son ${c.length} nota yarım ses ${d>0?'yukarıda':'aşağıda'}. Cümle bildik yoldan gidiyor, sonunda zemin kayıyor.`,m)}
    {let c=mid.filter(i=>ev[i][0]%B===0).concat(mid.filter(i=>ev[i][0]%B!==0&&PL.includes(ev[i][0]%B)));if(!c.length)c=[...mid].sort((a,b)=>ev[b][1]-ev[a][1]||a-b);const i=pick(c);
      if(i!==undefined){const m=cp();m.splice(i,1);add('rest','Susan nota',ev[i][0]%B===0?`${bar(ev[i])}. ölçünün başındaki nota yok: beklenen yerde sessizlik.`:`${bar(ev[i])}. ölçüdeki ${nm(ev[i][2])} yok: beklenen yerde sessizlik.`,m)}}
    {const i=pick(idx.filter(i=>i+1<n-1&&ev[i+1][0]>ev[i][0]).sort((a,b)=>Math.abs(a-.4*n)-Math.abs(b-.4*n)||a-b));
      if(i!==undefined){const m=cp();m[i][1]=ev[i+1][0]+ev[i+1][1]-ev[i][0];m.splice(i+1,1);add('hold','Uzayan nota',`${bar(ev[i])}. ölçüdeki ${nm(ev[i][2])} uzuyor ve sonraki notayı yutuyor: melodi bir an yerinde duruyor.`,m)}}
    {const m=cp(),e=m[n-1],d=out(e[2],v%2?-1:1);if(d){e[2]+=d;add('end','Yan kapıdan çıkış',`Son nota ${nm(ev[n-1][2])} değil, yarım ses ${d>0?'yukarısı':'aşağısı'} (${nm(e[2])}): cümle eve yan kapıdan giriyor.`,m)}}
    return o};
  return turn(build,seed)}
/* her dokunuşta sıradaki üç fikir; liste bitince aynı fikirlerin başka yerleri */
function turn(build,seed){const K=build(0).length;if(!K)return[];const o=[];for(let j=0;j<Math.min(3,K);j++){const a=seed*3+j,A=build(Math.floor(a/K)),x=A.find(y=>y.id===build(0)[a%K].id)||build(0)[a%K];if(!o.some(y=>y.id===x.id))o.push(x)}return o}
function chTwists(s,p,seed=0){
  const sp=spans(s,p);if(!sp.length)return[];const SP=spell(s),sc=pcs(s),nm=m=>SP[((m%12)+12)%12],rn=m=>{m=((m%12)+12)%12;return sc.includes(m)?SP[m]:FLAT[m]},B=barT(s),
    at=i=>(i>>1)+1+'. ölçü'+(i&1?'nün ikinci yarısında':'de'),bars=ch=>Array.from({length:p.bars},(_,i)=>ch[2*i]+(ch[2*i+1]?' | '+ch[2*i+1]:'')),
    set=(i,sym)=>{const c=[...p.ch];c[i]=sym;return{chords:bars(c)}},sl=c=>c.sym.includes('/')?c.sym.slice(c.sym.indexOf('/')):'',later=[...sp.slice(1).reverse(),sp[0]];
  const OPT=[[11,'maj7','büyük yedilisi'],[4,'maj7','üçlüsü'],[2,'m9','dokuzlusu'],[6,'maj7#11','artık dörtlüsü'],[10,'m7','yedilisi'],[7,'maj7','beşlisi'],[3,'m7','üçlüsü'],[5,'7sus4','dörtlüsü']],
    FL={'':'m',m:'',maj7:'m7',m7:'maj7','7':'m7',maj9:'m9',m9:'maj9','9':'m9','6':'m6',m6:'6',add9:'madd9',madd9:'add9','69':'m69',m69:'69'};
  const build=v=>{const o=[],pick=a=>a.length?a[v%a.length]:undefined,add=(id,name,why,d)=>{if(d)o.push({id,name,why,do:d})};
    {const cs=sp.map(x=>{let b=null;for(const e of p.mel){const ov=Math.min(e[0]+e[1],x.t+x.l)-Math.max(e[0],x.t);if(ov>=6&&(!b||ov>b.ov))b={ov,n:e[2],x}}return b}).filter(Boolean).sort((a,b)=>(a.x.i===0)-(b.x.i===0)||b.ov-a.ov),c=pick(cs);
      if(c){const m=c.n%12,r0=Math.floor(v/cs.length);for(let j=0;j<OPT.length;j++){const[iv,q,role]=OPT[(j+r0)%OPT.length],root=(m-iv+12)%12,y=parse(rn(root)+q);
          if(!y||root===c.x.c.root||y.iv.every(z=>sc.includes((root+z)%12)))continue;
          add('reh','Aynı nota, başka akor',`${at(c.x.i)} melodideki ${nm(m)} aynı kalıyor, altındaki akor ${c.x.c.sym} yerine ${y.sym}: aynı nota artık akorun ${role}.`,set(c.x.i,y.sym));break}}}
    {const x=pick(later.filter(x=>Object.hasOwn(FL,x.c.q)));
      if(x){const sym=x.c.rn+FL[x.c.q]+sl(x.c);add('flip','Işık değişsin',`${at(x.i)} ${x.c.sym} yerine ${sym}: kök aynı, ışık değişiyor.`,set(x.i,sym))}}
    {const f=sp[0].c,bn=sl(f)?sl(f).slice(1):f.rn,x=['root','two','walk'].includes(p.bm)?pick(sp.slice(1).filter(x=>x.c.bass===x.c.root&&x.c.root!==f.bass)):undefined;
      if(x){const sym=x.c.sym+'/'+bn;add('ped','Zemin kıpırdamasın',`${at(x.i)} akor değişiyor ama bas yerinden oynamıyor (${sym}): üstte hareket, altta inat.`,set(x.i,sym))}}
    {const c=[];for(let b=1;b<p.bars;b++)if(p.ch[2*b]&&!p.ch[2*b-1]){const pr=chordAt(sp,b*B-1);if(!pr||pr.c.sym!==p.ch[2*b])c.push(b)}
      const b=pick(c);if(b!==undefined){const ch=[...p.ch];ch[2*b-1]=ch[2*b];ch[2*b]='';add('early','Erken gelen akor',`${b+1}. ölçünün akoru yarım ölçü erken geliyor: zemin melodiden önce kayıyor.`,{chords:bars(ch)})}
      const e=pick([...c].reverse().concat(p.ch[0]&&!p.ch[2*p.bars-1]?[0]:[]));
      if(e!==undefined){const y=parse(p.ch[2*e]),i=e?2*e-1:2*p.bars-1,sym=y&&rn(y.root+1)+y.q;if(sym&&parse(sym))add('side','Yandan yaklaş',e?`${e+1}. ölçüye girmeden yarım ölçü ${sym}: hedefe yarım ses üstünden yaklaşıyor.`:`Son ölçünün ikinci yarısında ${sym}: başa dönerken ilk akora yarım ses üstünden yaklaşıyor.`,set(i,sym))}}
    if(p.cv!=='cl'&&p.cm!=='off')add('cluster','Küme seslerle','Akorlar aynı, sesleri yan yana diziliyor: ikili aralıklar birbirine sürtüyor, renk bulanıyor.',{voicing:'cluster'});
    return o};
  return turn(build,seed)}
/* vuruşlardan düz melodi: her nota bir sonrakine kadar, en çok iki vuruş */
function fromTaps(s,p,on){const L=p.bars*barT(s),r=60+s.root-(s.root>8?12:0)+7,t=[...new Set(on)].filter(x=>x>=0&&x<L).sort((a,b)=>a-b);return t.map((x,i)=>[x,Math.max(3,Math.min((t[i+1]??L)-x,2*Q)),r])}
const toDo=(s,k,mel)=>({part:k,melody:mel.map(e=>[Math.floor(e[0]/barT(s))+1,(e[0]%barT(s))/Q+1,e[1]/Q,nn(s,e[2])])});
/* ---- Claude ile alışveriş: parçayı metne, öneriyi parçaya çevirir ---- */
/* ---- tuşla çalınanın ritmi (D30) ---- u: nota başları (tık, sıralı), sp: bir tık kaç sn. Dönen {pos, sub, d (tık), sg (sn, çalanın oynaması)}.
   Her vuruşta en az şeyle açıklayan bölme seçilir (dörtlük, sekizlik, onaltılık, üçleme); onaltılık mı üçleme mi olduğu bütün cümleden anlaşılır (Viterbi: aile değiştirmek bedelli).
   Ölçüt çalanın kendi oynamasıdır (sg); sabit gecikme (d) ve cümle içinde yavaş kayma ayıklanır. Mırıldanma için hum.js'teki fit ayrı durur: orada ses daha gevşektir. */
const GSET={1:[0],2:[0,6],4:[0,3,6,9],3:[0,4,8]},GP={c2:.9,c4:3.6,c3:2.8,sw:2,in:4,dup:9,d:.035,lo:.007,hi:.021,sh:.55};
function gridFit(u,sp,o={}){const n=u.length,tri=o.tri!==false,P=o.P||GP;if(!n)return{pos:[],sub:[],d:0,sg:.012};const fam=tri?[0,4,3]:[0,4];/* 0: henüz yalnız dörtlük ve sekizlik duyuldu */
  const solve=(x,sg)=>{const by=[];x.forEach((p,i)=>{const k=Math.floor((p+1.6)/Q);if(!by.length||by[by.length-1].k!==k)by.push({k,L:[]});by[by.length-1].L.push(i)});const S2=2*sg*sg;
    const cst=(b,S)=>{let c=0,pr=null;const q=b.L.map(i=>{const r=x[i]-b.k*Q;let z=0,w=1e9;for(const g of[...GSET[S],Q]){const e=Math.abs(r-g);if(e<w){w=e;z=g}}c+=Math.min((w*sp)**2/S2,34);if(z===pr)c+=P.dup;pr=z;return z});return{c,q,S}};
    let st=fam.map((f,i)=>({c:i?1e6:0,h:null}));for(const b of by){const a=cst(b,1),e=cst(b,2);e.c+=P.c2;st=fam.map((f,j)=>{const L=[a,e];if(f){const z=cst(b,f);z.c+=f===3?P.c3:P.c4;L.push(z)}const m=L.reduce((u,v)=>v.c<u.c-1e-9?v:u);let pj=j,pc=st[j].c;if(f)st.forEach((s,i)=>{const w=s.c+(i?P.sw:P.in);if(i!==j&&w<pc){pc=w;pj=i}});return{c:pc+m.c,h:{p:st[pj].h,m,b}}})}
    const e=st.reduce((a,b)=>b.c<a.c-1e-9?b:a),pos=new Array(n),sub=new Array(n);for(let h=e.h;h;h=h.p)h.b.L.forEach((i,j)=>{pos[i]=h.b.k*Q+h.m.q[j];sub[i]=h.m.S});return{c:e.c,pos,sub}};
  /* sabit gecikme: bütün cümleyi en ucuza açıklayan kayma */let d=0,best=1e9,A=null;for(let z=-P.d;z<=P.d+1e-9;z+=.005){const r=solve(u.map(v=>v-z/sp),.014),c=r.c+(z/.03)**2;if(c<best){best=c;d=z/sp;A=r}}
  let sg=.014;const sh=new Array(n).fill(0);for(let it=0;it<3;it++){const e=u.map((v,i)=>v-d-A.pos[i]),s=[...e].sort((a,b)=>a-b),m=s[n>>1];d+=m;const a=e.map(v=>Math.abs(v-m)).sort((x,y)=>x-y);sg=Math.max(P.lo,Math.min(P.hi,(n<5?.014:a[n>>1]*1.4826*sp*(n<9?1.15:1))));
    /* yavaş kayma: komşu notaların ortak sapması */for(let i=0;i<n;i++){let w=0,t=0;for(let j=Math.max(0,i-5);j<=Math.min(n-1,i+5);j++){if(j===i)continue;const k=Math.exp(-(((u[j]-u[i])/22)**2));w+=k;t+=k*Math.max(-2,Math.min(2,e[j]-m))}sh[i]=w>.5?P.sh*t/(w+1):0}
    A=solve(u.map((v,i)=>v-d-sh[i]),sg)}
  return{pos:A.pos,sub:A.sub,d,sg}}

/* ---- çalınanı yaz (D30) ---- raw: [{s,e,m,k,v}] kaydın başından beri geçen tık (düzleştirilmiş, tur sayısıyla birlikte); m nota ya da davul satırı, k ses, v basış şiddeti.
   o: {sp (bir tık kaç sn), tri, cal (gecikme ayarı yapılmış), grid: 0 tam otur, kendisi bulsun | 12, 6, 4, 3 o adıma otur | 'h' hafif düzelt (sapmanın yarısından çoğu gider) | 1 çaldığım gibi}.
   Aynı anda basılanlar aynı yere oturur, birden çok ses üst üste kalabilir. Nota sonu bir sonrakinin başına yakınsa oraya bağlanır. Dönen sıra raw ile aynı: [{t,l,m,k,v}]; .sg çalanın oynaması, .d sabit sapması (sn) */
const r20=x=>Math.round(x*20)/20;
function played(raw,o){if(!raw.length)return[];const sp=o.sp,ix=raw.map((_,i)=>i).sort((a,b)=>raw[a].s-raw[b].s),C=[],of=[],near=Math.min(.045/sp,2.5),soft=o.grid===1||o.grid==='h',g0=soft?0:o.grid||0;
  for(const i of ix){const c=C[C.length-1],n=raw[i];if(c&&n.s-c.a<near&&!c.m.includes(n.m)){c.m.push(n.m);c.S+=n.s}else C.push({a:n.s,S:n.s,m:[n.m]});of[i]=C.length-1}
  const u=C.map(c=>c.S/c.m.length);let f;if(g0){/* seçilen adıma: önce bütün kaydın ortak sapması bulunur */let d=0,w=1e9;for(let z=-.035;z<=.0351;z+=.0025){let c=(z/.03)**2*u.length*1e-5;for(const x of u){const r=(x-z/sp)/g0;c+=Math.min(((r-Math.round(r))*g0*sp)**2,.0016)}if(c<w-1e-12){w=c;d=z/sp}}const pos=u.map(x=>Math.round((x-d)/g0)*g0),a=u.map((x,i)=>Math.abs(x-d-pos[i])).sort((x,y)=>x-y);f={pos,sub:u.map(()=>g0),d,sg:a[a.length>>1]*1.4826*sp}}else f=gridFit(u,sp,{tri:o.tri});
  const{pos,sub,d}=f,SB={1:[0,6],2:[0,6],4:[0,3,6,9],3:[0,4,8]},fr=!g0,end=(x,b,lg)=>{if(!fr)return Math.round(x/g0)*g0;const k=Math.floor(x/Q+1e-6);let z=0,w=1e9;for(const q of[...(SB[b]||SB[2]),Q]){const e=Math.abs(x-k*Q-q)-(lg&&q%Q===0?1.2:0);if(e<w){w=e;z=q}}return k*Q+z};
  const R=raw.map((n,i)=>{const c=of[i],t=pos[c],st=fr?{1:6,2:6,4:3,3:4}[sub[c]]||6:g0,X={m:n.m,k:n.k,v:n.v};let z=t+st;if(n.e!==undefined){let j=c+1;while(j<C.length&&pos[j]<=t)j++;
      /* parmak notadan biraz erken kalkar: uzun nota tam vuruşa yatkın */const ln=n.e-n.s,e=n.e-d;z=end(e+Math.min(2,.1*ln),sub[c],ln>9);
      if(j<C.length){const g=(u[j]-d)-e;if(g>=0?g<Math.max(.16/sp,.5*st,.22*ln):-g<Math.min(.13/sp,.6*st))z=pos[j]}z=Math.max(t+st,z)}
    if(!soft)return{t,l:z-t,...X};
    /* çaldığım gibi: sapma durur; ayar yapılmadıysa yalnız bütün kaydın ortak gecikmesi çıkarılır. Ölçü başından bir an önce basılan nota o ölçüde kalsın diye çizgiye alınır */
    const d0=o.cal||u.length<4?0:d,w=o.grid==='h'?.4:1,ds=w===1?n.s-d0:n.s-d,de=n.e===undefined?t+st:n.e-(w===1?d0:d);let a=t+w*(ds-t),b=w===1?de:z+w*(de-z);if(t%(o.B||48)===0&&a<t)a=t;a=r20(a);return{t:a,l:Math.max(1,r20(b-a)),...X}});
  R.sg=f.sg;R.d=d*sp;return R}
/* notalar ızgarada değilse (çaldığım gibi yazılmış) kâğıda oturmuş hâli: hep aynı ritim okuması */
const offG=L=>L.some(e=>![0,3,4,6,8,9].includes(r20(e[0]%Q))||e[1]%1);
function paper(s,L){if(!offG(L))return L;const sp=60/s.bpm/Q,N=played(L.map(e=>({s:e[0],e:e[0]+e[1],m:e[2],k:'m'})),{sp,grid:0,tri:s.den===4});return N.map((n,i)=>[Math.max(0,n.t),n.l,...L[i].slice(2)]).sort((a,b)=>a[0]-b[0])}
/* çalınanı eskisiyle birleştir. old: kayıttan önceki notalar ([t,l,m] ya da davulda [t,satır,v]); N: played çıktısı.
   o: {w0, W (pencerenin başı ve uzunluğu), B, rep (eskinin yerine), loop, reach (kaç tık kaydedildi), dr}. Yerine yazarken her ölçüde en son çaldığın tur kalır. */
function takeIn(old,N,o){const w0=o.w0,W=o.W,w1=w0+W,dr=o.dr;let L=[];for(const n of N){let t=n.t;if(t<0){if(t<-Q/2)continue;t=0}if(!o.loop&&t>=W-.01)continue;const lap=Math.floor(t/W),x=r20(w0+t-lap*W);L.push({lap,x,l:Math.min(n.l,w1-x),m:n.m,v:n.v})}
  if(!L.length)return old.map(e=>[...e]);let A=old.map(e=>[...e]);
  if(o.rep){const z=w0+Math.min(W,Math.max(o.reach||0,...L.map(n=>n.lap*W+n.x-w0+1))),last={};for(const n of L){const b=Math.floor(n.x/o.B);last[b]=Math.max(last[b]??0,n.lap)}L=L.filter(n=>n.lap===last[Math.floor(n.x/o.B)]);A=A.filter(e=>e[0]<w0||e[0]>=z);if(!dr)for(const e of A)if(e[0]<w0&&e[0]+e[1]>w0)e[1]=w0-e[0]}
  for(const n of L){if(dr){const e=A.find(e=>e[0]===n.x&&e[1]===n.m);if(e)e[2]=n.v;else A.push([n.x,n.m,n.v]);continue}
    A=A.filter(e=>e[2]!==n.m||e[0]+e[1]<=n.x||e[0]>=n.x+n.l||(e[0]<n.x&&(e[1]=n.x-e[0])>0));A.push([n.x,n.l,n.m,...(n.v==null?[]:[n.v])])}
  return A.sort((a,b)=>a[0]-b[0]||(dr?0:a[2]-b[2]))}
/* ---- basılan notaların adı (D30) ---- ns: midi notaları. En az kabulle açıklayan akorlar, en olası önce. En kalın nota bas sayılır. */
const QC={'':0,m:0,maj7:.2,7:.2,m7:.2,5:.3,sus2:.5,sus4:.5,6:.6,m6:.7,add9:.5,madd9:.5,maj9:.7,9:.7,m9:.7,'7sus4':.8,69:1,m69:1,m11:1.2,mmaj7:1,m7b5:.7,dim:.6,aug:.8,dim7:.8,'maj7#11':1};
function nameCh(ns,s){const M=[...new Set(ns)].sort((a,b)=>a-b);if(M.length<2)return[];const P=[...new Set(M.map(m=>m%12))],lo=M[0]%12,S0=spell(s),sp=['C','Db','D','Eb','E','F','F#','G','Ab','A','Bb','B'].map((x,i)=>pcs(s).includes(i)?S0[i]:x),o=[];
  for(const r of P)for(const q in QU){const iv=[...new Set(QU[q].map(x=>x%12))],rel=P.map(x=>(x-r+12)%12);if(rel.some(x=>!iv.includes(x)))continue;let c=QC[q]??1.6;for(const x of iv)if(!rel.includes(x))c+=x===7?.45:x===3||x===4?(iv.includes(x)?1.7:0):x===10||x===11?1.9:2.2;if(r!==lo)c+=1.1;o.push({sym:sp[r]+q+(r!==lo?'/'+sp[lo]:''),c})}
  const u={};return o.sort((a,b)=>a.c-b.c).filter(x=>parse(x.sym)&&!u[x.sym]&&(u[x.sym]=1)).filter((x,i,a)=>x.c<=a[0].c+2).slice(0,4).map(x=>x.sym)}
/* ---- seçilen notalar ve ölçüler (D5, D15) ---- */
/* gamda k basamak; gamın dışındaki nota kaymasını korur (la bemol bir basamak yukarıda si bemol olur) */
function shiftSc(s,m,k){let b=m;while(!inSc(s,b))b++;return scStep(s,b,k)+(m-b)}
const LY=['mel','rf','bass','dr'],mapBars=(s,p,f)=>{/* f: ölçü numarası -> yeni numara ya da -1 */const B=barT(s);return{k:i=>{const b=f(i>>1);return b<0?-1:2*b+(i&1)},t:t=>{const b=f(Math.floor(t/B));return b<0?-1:b*B+t%B}}},
 keyMap=(o,g)=>{const r={};for(const k in o||{}){const j=g(+k);if(j>=0)r[j]=o[k]}return r},govAt=(p,i)=>{while(i>=0&&!p.ch[i])i--;return i};
/* at ölçüsünün önüne n boş ölçü. Sığmazsa false */
function insBars(s,p,at,n){if(p.bars+n>16||n<1)return false;const m=mapBars(s,p,b=>b>=at?b+n:b);for(const k of LY)if(p[k])p[k]=p[k].map(e=>[m.t(e[0]),e[1],...e.slice(2)]);p.ch.splice(at*2,0,...Array(n*2).fill(''));p.cx=keyMap(p.cx,m.k);if(p.cy)p.cy=keyMap(p.cy,m.k);p.bars+=n;return true}
/* a–b ölçülerini bütün katmanlarıyla hemen arkasına bir daha yaz. Önceden süren ses kopyanın başında yeniden vurulur; arkaya taşan ses kopyadan taşar */
function dupBars(s,p,a,b){const n=b-a,B=barT(s),d=n*B,t0=a*B,t1=b*B,g=govAt(p,a*2),src={};if(p.bars+n>16||n<1)return false;
  for(const k of LY)if(p[k])src[k]=k==='dr'?p[k].filter(e=>e[0]>=t0&&e[0]<t1).map(e=>[e[0]+d,e[1],e[2]]):p[k].filter(e=>e[0]<t1&&e[0]+e[1]>t0).map(e=>{const x=Math.max(e[0],t0);return[x+d,e[0]+e[1]-x,...e.slice(2)]});
  for(const k in src)if(k!=='dr')for(const e of p[k])if(e[0]<t1&&e[0]+e[1]>t1)e[1]=t1-e[0];
  const ch=p.ch.slice(a*2,b*2),cx=Object.entries(p.cx||{}).filter(([k])=>k>=a*2&&k<b*2),cy=Object.entries(p.cy||{}).filter(([k])=>k>=a*2&&k<b*2);insBars(s,p,b,n);for(const k in src)p[k]=[...p[k],...src[k]].sort((x,y)=>x[0]-y[0]);
  for(let i=0;i<n*2;i++)p.ch[b*2+i]=ch[i];if(!ch[0]&&g>=0&&govAt(p,b*2)!==g)p.ch[b*2]=p.ch[g];for(const[k,v]of cx)p.cx[+k+n*2]=v;if(p.cy)for(const[k,v]of cy)p.cy[+k+n*2]=v;return true}
/* a–b ölçülerini bütün katmanlarıyla çıkar; arkası öne gelir. Hepsi çıkarılamaz */
function delBars(s,p,a,b){const n=b-a,B=barT(s),t0=a*B,t1=b*B,d=n*B;if(n<1||n>=p.bars)return false;const g=govAt(p,b*2),m=mapBars(s,p,x=>x>=b?x-n:x>=a?-1:x);
  for(const k of LY)if(p[k])p[k]=p[k].filter(e=>e[0]<t0||e[0]>=t1).map(e=>{if(k==='dr')return[m.t(e[0]),e[1],e[2]];const z=e[0]+e[1];return[m.t(e[0]),e[0]<t0&&z>t0?(z>t1?e[1]-d:t0-e[0]):e[1],...e.slice(2)]});
  const c=g>=a*2&&g<b*2&&b<p.bars?[p.ch[g],(p.cx||{})[g]]:null;p.ch.splice(a*2,n*2);p.cx=keyMap(p.cx,m.k);if(p.cy){const f=p.cy[0];p.cy=keyMap(p.cy,m.k);if(f&&!p.cy[0])p.cy[0]=f}if(c){p.ch[a*2]=c[0];if(c[1]!==undefined)p.cx[a*2]=c[1]}p.bars-=n;return true}
const rnd=x=>Math.round(x*100)/100;
/* ---- parçaya bakış ---- look: kurala bağlı, yeri belli bulgular (Claude olmadan da çalışır). analyze: Claude'a giden ayrıntılı döküm. İkisi de yargı vermez, yalnız sayar. */
const GEN=new Proxy({I:'Intro’nun',V:'Vamp’in',A:'A’nın',B:'B’nin',C:'C’nin',D:'D’nin',E:'E’nin',F:'F’nin',G:'G’nin',H:'H’nin'},{get:(o,k)=>o[k]||say(k)+'’'+(k.slice(-1)==='0'?{10:'un',20:'nin',30:'un',40:'ın'}[k.slice(1)]||'ın':{1:'in',2:'nin',3:'ün',4:'ün',5:'in',6:'nın',7:'nin',8:'in',9:'un'}[k.slice(-1)]||'nin')}),LAYN={m:'Melodi',c:'Akorlar',b:'Bas',d:'Davul'};
const hasL=(p,k)=>k==='m'?p.mel.length>0||!!(p.rf&&p.rf.length):k==='c'?p.ch.some(Boolean)&&p.cm!=='off':k==='b'?p.bm==='own'&&p.bass.length>0:p.dr.length>0;
const cpc=c=>[...new Set(c.iv.map(k=>(c.root+k)%12))];
const byT=L=>[...L].sort((a,b)=>a[0]-b[0]||b[2]-a[2]);
function alike(p,q){const K=new Set(q.mel.map(e=>e[0]+':'+e[2])),n=p.mel.filter(e=>K.has(e[0]+':'+e[2])).length;return{n,r:n/Math.max(1,Math.min(p.mel.length,q.mel.length))}}
function edges(s){const o=[],B=barT(s);for(let i=0;i+1<s.form.length;i++){const f=s.form[i],g=s.form[i+1],p=s.parts[f.p],q=s.parts[g.p];if(!p||!q||f.p===g.p)continue;const a=byT(p.mel).pop(),b=byT(q.mel)[0],m=f.on.includes('m')&&g.on.includes('m')&&a&&b,cs=spans(s,p).pop(),cd=spans(s,q)[0];o.push({i,p:f.p,q:g.p,f,g,a:m?a:null,b:m?b:null,leap:m?b[2]-a[2]:0,gap:m?p.bars*B-a[0]-a[1]+b[0]:0,da:p.mel.length/p.bars,db:q.mel.length/q.bars,cs:cs&&cs.c,cd:cd&&cd.c})}return o}
function look(s){const o=[],used=[...new Set(s.form.map(f=>f.p))].filter(k=>s.parts[k]),all=Object.keys(s.parts).sort(byName),any=all.some(k=>[...'mcbd'].some(l=>hasL(s.parts[k],l)));if(!any)return o;const add=(k,part,bar,l,text)=>o.push({k,part,bar,l,text});
  const st=styleOf(s),head=s.form.filter(f=>s.parts[f.p]&&!f.o);
  for(const l of st==='mel'?'m':'mcbd'){const w=used.filter(k=>hasL(s.parts[k],l)),off=w.filter(k=>!s.form.some(f=>f.p===k&&f.on.includes(l)));if(!off.length)continue;if(s.skip&&s.skip.includes('mu'+l))continue;if(off.length===w.length&&used.length>1)add('mute',off[0],1,'t',`${LAYN[l]} yazılı ama Trafik’te hiçbir yerde çalmıyor. Bilerek kapattıysan kalsın.`);else for(const k of off)add('mute',k,1,'t',`${GEN[k]} ${{m:'melodisi',c:'akorları',b:'bası',d:'davulu'}[l]} yazılı ama Trafik’te çalmıyor. Bilerek kapattıysan kalsın.`)}
  for(const k of all)if(!used.includes(k)&&[...'mcbd'].some(l=>hasL(s.parts[k],l)))add('unused',k,1,'t',`${say(k)} bölümü yazılı ama Trafik’te yok, parçada hiç duyulmuyor.`);
  const B=barT(s);if(st!=='rit')for(const k of used){const p=s.parts[k];if(p.mel.length<3)continue;const f=barFill(p.mel,B,p.bars,true);for(let b=0;b<p.bars;b++){if(f[b])continue;let z=b;while(z+1<p.bars&&!f[z+1])z++;if(z>b)add('empty',k,b+1,'m',`${GEN[k]} ${b+1}–${z+1}. ölçülerinde melodi yok. Nefes olabilir; değilse oraya bir devam ya da bitiş gerekiyor.`);b=z}}
  if(st!=='mel'&&used.some(k=>s.form.some(f=>f.p===k&&f.on.includes('c')&&f.on.includes('m')))){let n=0;for(const k of used){const p=s.parts[k];for(const c of clashes(s,p)){if(n>=3||s.skip&&s.skip.includes(`cl${k}${k[1]?'_':''}${c.t}.${c.n}.${c.sym}`))continue;n++;add('clash',k,Math.floor(c.t/B)+1,'m',`${nn(s,c.n)} notası ${c.sym} akoruna sürtüyor. Bilerekse kalsın; değilse notayı kaydır ya da akoru değiştir.`)}}}
  const seen=new Set();if(st!=='rit')for(const e of edges(s)){const id=e.p+e.q;if(seen.has(id)||!e.a)continue;const L=Math.abs(e.leap)>=12,hi=Math.max(e.da,e.db),lo=Math.min(e.da,e.db),D=hi>=3*Math.max(lo,.5)&&hi>=3;if(!L&&!D)continue;seen.add(id);add('jump',e.q,1,'m',`${say(e.p)} ile ${say(e.q)} arası sert: ${[L?`melodi ${nn(s,e.a[2])}’den ${nn(s,e.b[2])}’ye atlıyor`:'',D?`nota sayısı bir anda ${e.db<e.da?'seyreliyor':'kalabalıklaşıyor'}`:''].filter(Boolean).join(', ')}. Yumuşasın istersen ${say(e.q)}, ${GEN[e.p]} son sesine yakın başlasın.`)}
  if(st!=='rit')for(let i=0;i<used.length;i++)for(let j=i+1;j<used.length;j++){const p=s.parts[used[i]],q=s.parts[used[j]];if(used[i][1]||used[j][1]||Math.min(p.mel.length,q.mel.length)<6)continue;const a=alike(p,q);if(a.r>=.75)add('same',used[j],1,'m',`${used[i]} ile ${GEN[used[j]]} melodisi neredeyse aynı (${a.n} ortak nota). Bütünlük verir; ${used[j]} yeni bir yer olsun istiyorsan bir şeyi değişmeli.`)}
  const sq=head.map(f=>f.p[0]).filter(p=>!'IV'.includes(p)).filter((p,i,a)=>p!==a[i-1]),ds=[...new Set(sq)];
  if(st!=='rit'&&ds.length>=4&&ds.length===sq.length)add('return',ds[ds.length-1],1,'t',`${ds.length} ayrı bölüm arka arkaya geliyor (${ds.join(', ')}) ve hiçbiri geri dönmüyor. Bütünlük için bir tanesi sonda bir kez daha duyulabilir; en doğalı ${ds[0]}.`);
  if(st==='mel'&&used.some(k=>s.parts[k].mel.length)&&head.length>1&&!s.form.some(f=>f.o))add('open',head[head.length-1].p,1,'t','Tema var ama doğaçlamaya açık bir yer yok. “Tema–açık–tema” ile tek dokunuşta açılır.');
  if(st==='rit'){const fl=s.form.filter(f=>s.parts[f.p]),w=[...'mcbd'].filter(l=>used.some(k=>hasL(s.parts[k],l)));if(fl.length>1&&w.length>1&&fl.every(f=>w.every(l=>!hasL(s.parts[f.p],l)||f.on.includes(l))))add('layers',fl[0].p,1,'t','Bütün katmanlar baştan sona birlikte çalıyor. Sırayla girerlerse parça büyür: “Katman katman” bunu kurar.')}
  const z=[...s.form].reverse().find(f=>s.parts[f.p]&&f.on.includes('m')&&s.parts[f.p].mel.length);if(z&&s.form.length>1){const p=s.parts[z.p],e=byT(p.mel).pop(),d=(e[2]-s.root+120)%12;if(![0,3,4,7].includes(d))add('end',z.p,Math.floor(e[0]/B)+1,'m',`Parça ${nn(s,e[2])} sesinde açık kalıyor. Kapansın istersen son nota ${spell(s)[s.root]}’ye varabilir; açık kalması da bir seçim.`)}
  return o}
/* tarza göre hazır form fikirleri: kart olarak dinlenir. Notalara dokunmaz, yalnız sıra ve çalan katmanlar değişir */
function formIdeas(s,cur){const st=styleOf(s),row=(f,on,o)=>[f.p,f.n,on===undefined?f.on:on,o?'':f.x||'',o?'open':''],F=s.form.filter(f=>s.parts[f.p]&&f.p[0]!=='I'),pre=s.form.filter(f=>s.parts[f.p]&&f.p[0]==='I').map(f=>row(f)),o={L:[],push(x){this.L.push({...x,form:[...pre,...x.form]})}};if(!F.length)return o.L;
  if(st==='mel'){let i=F.findIndex(f=>f.o),head=(i<0?F:i?F.slice(0,i):F.filter(f=>!f.o)).filter(f=>f.on.includes('m')||s.parts[f.p].mel.length);if(!head.some(f=>s.parts[f.p].mel.length))return o.L;head=head.slice(0,8).map(f=>f.on.includes('m')?f:{...f,on:[...'mcbd'].filter(k=>k==='m'||f.on.includes(k)).join('')});
    const back=f=>{const r=f.on.replace('m','');return r||[...'cbd'].filter(k=>k==='c'?s.parts[f.p].ch.some(Boolean)&&s.parts[f.p].cm!=='off':k==='b'?s.parts[f.p].bm!=='off':s.parts[f.p].dr.length).join('')||'b'},T0=head.map(f=>row(f)),nm=head.map(f=>say(f.p)).filter((p,i,a)=>p!==a[i-1]).join(' '),first=head.find(f=>s.parts[f.p].mel.length)||head[0];
    o.push({name:'Tema, form üstünde açık, tema',why:`Doğaçlama temanın bütün formu üstünde döner (${nm}); melodi susar, sonra tema geri gelir.`,form:[...T0,...head.map(f=>row(f,back(f),1)),...T0]});
    if(head.length>1)o.push({name:`Tema, ${say(first.p)} üstünde açık, tema`,why:`Açık yer yalnız ${say(first.p)}: kısa ve akılda, istediğiniz kadar döner, işaretle temaya dönülür.`,form:[...T0,[first.p,4,back(first),'işaretle çık','open'],...T0]});
    if(head.length>2)o.push({name:`Tema, açık, sonda yalnız ${say(first.p)}`,why:`Dönüşte temanın tamamı değil yalnız ${say(first.p)} duyulur; parça söyleyip bırakır.`,form:[...T0,...head.map(f=>row(f,back(f),1)),row(first)]});return o.L}
  const k=st==='rit'&&F.some(f=>f.p===cur)?cur:(F[0]||{}).p,p=s.parts[k];if(!p)return o.L;const has=l=>hasL(p,l)||(l==='b'&&p.bm!=='own'&&p.bm!=='off'&&p.ch.some(Boolean)),W=[...'dbcm'].filter(has);if(W.length<2)return o.L;
  const on=L=>[...'mcbd'].filter(x=>L.includes(x)).join(''),build=L=>L.map((_,i)=>[k,1,on(L.slice(0,i+1)),'','']),rest=[];for(const f of F)if(f.p!==k&&!rest.some(r=>r[0]===f.p))rest.push(row(f));const N={d:'davul',b:'bas',c:'akor',m:'melodi'},lst=L=>L.map(x=>N[x]).join(', '),full=[k,2,on(W),'',''],R=[...W].reverse();
  o.push({name:'Alttan yukarı',why:`Sırayla girer: ${lst(W)}. Sonra hepsi birlikte${rest.length?', ardından öteki bölümler':''}.`,form:[...build(W),full,...rest]});
  o.push({name:`Önce ${N[R[0]]}, altı sonra`,why:`Ters sıra: ${lst(R)}. Zemin geldiğinde aynı ${N[R[0]]} başka duyulur.`,form:[...build(R),full,...rest]});
  o.push({name:'Kurul ve soyul',why:`Katmanlar girer, tepeden sonra aynı sırayla çekilir; sonda yalnız ${N[W[0]]} kalır.`,form:[...build(W),full,...rest,...build(W).reverse().slice(1)]});return o.L}
function analyze(s){const B=barT(s),used=[...new Set(s.form.map(f=>f.p))].filter(k=>s.parts[k]),ks=[...used,...Object.keys(s.parts).filter(k=>!used.includes(k)).sort(byName)].filter(k=>[...'mcbd'].some(l=>hasL(s.parts[k],l)));if(!ks.length)return'';const o=['Hesaplanan inceleme (notalardan sayıldı, kesin):'];
  for(const k of ks){const p=s.parts[k],m=byT(p.mel);let l=`[${say(k)}] ${p.bars} ölçü`;if(m.length){const N=m.map(e=>e[2]),bars=Array.from({length:p.bars},(_,b)=>{let r='';for(let t=b*B;t<(b+1)*B;t+=6)r+=m.some(e=>e[0]>=t&&e[0]<t+6)?'x':'.';return r}),st=N.slice(1).map((n,i)=>Math.abs(n-N[i])),lp=st.filter(x=>x>=5).length;l+=`; ${m.length} nota; ses aralığı ${nn(s,Math.min(...N))}–${nn(s,Math.max(...N))}; sekizliklerle ritim ${bars.join(' | ')}; en çok kullanılan sesler ${[...new Set(N)].sort((a,b)=>N.filter(x=>x===b).length-N.filter(x=>x===a).length).slice(0,4).map(n=>nn(s,n)).join(' ')}; ${st.length?Math.round(100*lp/st.length):0}% atlamalı`}
    if(p.bm==='own'&&p.bass.length&&p.ch.some(Boolean)){const sp=spans(s,p);let r=0,n=0;for(const e of p.bass){const c=chordAt(sp,e[0]);if(!c)continue;n++;if((e[2]-c.c.root+120)%12===0)r++}l+=`; bas ${p.bass.length} nota, ${r}/${n} akorun kökünde`}o.push(l)}
  {const h=s.form.filter(f=>s.parts[f.p]&&!f.o),op=s.form.filter(f=>s.parts[f.p]&&f.o),n=L=>L.reduce((a,f)=>a+f.n*s.parts[f.p].bars,0),sq=h.map(f=>f.p[0]).filter(p=>!'IV'.includes(p)).filter((p,i,a)=>p!==a[i-1]),rt=[...new Set(sq.filter((p,i)=>sq.indexOf(p)!==i))];o.push(`Form: ${h.map(f=>say(f.p)+(f.n>1?'×'+f.n:'')).join(' ')||'yok'}, ${n(h)} ölçü; geri dönen bölüm ${rt.join(', ')||'yok'}; doğaçlamaya açık yer ${op.length?op.map(f=>say(f.p)+(f.n>1?'×'+f.n:'')).join(' ')+', '+n(op)+' ölçü':'yok'}`)}
  for(let i=0;i<ks.length;i++)for(let j=i+1;j<ks.length;j++){const p=s.parts[ks[i]],q=s.parts[ks[j]];if(!p.mel.length||!q.mel.length)continue;const a=alike(p,q),n=Math.min(p.bars,q.bars),eq=[];for(let b=0;b<n;b++){const f=x=>byT(x.mel).filter(e=>e[0]>=b*B&&e[0]<(b+1)*B).map(e=>e[0]+':'+e[2]).join();if(f(p)&&f(p)===f(q))eq.push(b+1)}if(a.r>=.25)o.push(`${say(ks[i])} ile ${say(ks[j])}: ${a.n} ortak nota${eq.length?`, aynı ölçüler ${eq.join(', ')}`:''}`)}
  const sn=new Set();for(const e of edges(s)){const id=e.p+e.q+e.f.on+e.g.on;if(sn.has(id))continue;sn.add(id);const cm=e.cs&&e.cd?cpc(e.cs).filter(x=>cpc(e.cd).includes(x)).length:null,L=x=>[...x].map(k=>LAYN[k].toLowerCase()).join('+');o.push(`Geçiş ${say(e.p)} → ${say(e.q)}: ${e.a?`melodi ${nn(s,e.a[2])} → ${nn(s,e.b[2])} (${e.leap>0?'+':''}${e.leap} yarım ses), arada ${rnd(e.gap/Q)} vuruş`:'melodi bağlanmıyor'}${e.cs&&e.cd?`; akor ${e.cs.sym} → ${e.cd.sym} (${cm} ortak ses)`:''}; ölçü başına nota ${rnd(e.da)} → ${rnd(e.db)}${[...e.g.on].filter(k=>!e.f.on.includes(k)).length?'; giren '+L([...e.g.on].filter(k=>!e.f.on.includes(k))):''}${[...e.f.on].filter(k=>!e.g.on.includes(k)).length?'; çıkan '+L([...e.f.on].filter(k=>!e.g.on.includes(k))):''}`)}
  const L=look(s);if(L.length)o.push('Bulgular:',...L.map(x=>`- ${say(x.part)}, ${x.bar}. ölçü: ${x.text}`));return o.join('\n')}
const melReg=s=>{const N=Object.values(s.parts).flatMap(p=>p.mel.map(e=>e[2]));return N.length?nn(s,Math.min(...N))+'–'+nn(s,Math.max(...N)):'C4–A5'};
function describe(s,cur){const B=barT(s);const bb=t=>[Math.floor(t/B)+1,rnd((t%B)/Q+1)];
  let o=`Ad: ${s.name}\nTon: ${spell(s)[s.root]} ${s.scale} | Tempo: ${s.bpm} | Ölçü: ${s.num}/${s.den} | ${s.swing?'swing':'düz'} çalım\nYazma tarzı: ${STYLES.find(x=>x[0]===styleOf(s))[1]}\nMelodi alanı: ${melReg(s)}\nAçık bölüm: ${say(cur)}\n${(P=>P.some(x=>x.lb[1]||x.nm!==x.lb)?`Formdaki yerler, sırayla: ${P.map(x=>x.nm+(x.first?'':' (= '+x.on+')')).join(', ')}. “=” olan yer, gösterdiği bölümün aynısıdır; o adla öneri yazarsan yalnız o yer ayrılır.\n`:'')(places(s))}`;
  for(const[k,p]of Object.entries(s.parts).sort((a,b)=>byName(a[0],b[0]))){o+=`\n[${say(k)}] ${p.bars} ölçü${p.dy?', şiddet '+dynOf(p)[1].toLowerCase():''}${isBr(p)&&p.dr.length?', davul fırçayla':''}\nmelodi: ${p.mel.length?JSON.stringify([...p.mel].sort((a,b)=>a[0]-b[0]).map(e=>[...bb(e[0]),rnd(e[1]/Q),nn(s,e[2])])):'yok'}${p.rf&&p.rf.length?`\nriff (melodinin altındaki ikinci ses): ${JSON.stringify([...p.rf].sort((a,b)=>a[0]-b[0]).map(e=>[...bb(e[0]),rnd(e[1]/Q),nn(s,e[2])]))}`:''}\nakorlar: ${p.ch.some(Boolean)?JSON.stringify(Array.from({length:p.bars},(_,i)=>p.ch[2*i]+(p.ch[2*i+1]?' | '+p.ch[2*i+1]:''))):'yok'}\nakor çalımı: ${p.cm}${p.cm==='long'&&(p.cl||Object.keys(p.cx||{}).length)?', uzunluk '+[...new Set([p.cl||'',...Object.values(p.cx||{})])].map(k=>CLEN.find(c=>c[0]===k)?.[1]||'').join(' ve ').toLowerCase():''}${p.cv==='cl'?', küme seslerle':''}${Object.entries(p.cy||{}).filter(([k])=>+k).map(([k,z])=>`, ${(+k>>1)+1}. ölçüden sonra ${z.m}${z.v==='cl'?' küme seslerle':''}`).join('')}; bas: ${p.bm}${p.bm==='own'?' '+JSON.stringify(p.bass.map(e=>[...bb(e[0]),rnd(e[1]/Q),nn(s,e[2])])):''}\n`;
    const g=p.dr.some(e=>e[0]%6)?(p.dr.every(e=>e[0]%4===0)?4:3):6;o+=`davul: ${p.dr.length?'(vuruş başına '+Q/g+' adım) '+DR.map(([id])=>{const h=p.dr.filter(e=>e[1]===id);if(!h.length)return'';let r='';for(let t=0;t<p.bars*B;t+=g){const x=h.find(e=>Math.abs(e[0]-t)<g/2);r+=x?(x[2]>.77?'X':x[2]<.5?'o':'x'):'.';if((t+g)%B===0)r+='|'}return id+':'+r}).filter(Boolean).join('  '):'yok'}\n`}
  for(const[k,p]of Object.entries(s.parts).sort((a,b)=>byName(a[0],b[0]))){const cl=clashes(s,p);if(cl.length)o+=`\n[${say(k)}] akorla sürtüşen uzun notalar: ${cl.map(c=>nn(s,c.n)+' ('+(Math.floor(c.t/B)+1)+'. ölçü, '+c.sym+')').join(', ')}`}
  return o+`\nTrafik: ${s.form.map(f=>say(f.p)+(f.n>1?'×'+f.n:'')+'('+f.on+')'+(f.o?' doğaçlama':'')+(f.x?' "'+f.x+'"':'')).join(' → ')}`}
const E4=e=>Array.isArray(e)?e:e&&typeof e==='object'?[e.bar??e.measure??e.olcu??e.m,e.beat??e.vurus??e.b,e.len??e.dur??e.duration??e.length??e.l,e.note??e.pitch??e.nota??e.n]:[];
const DK={crash:'crash',ride:'ride',hh:'hh',hihat:'hh',hat:'hh',chh:'hh',ped:'ped',hhp:'ped',pedal:'ped',hhpedal:'ped',hihatpedal:'ped',ht:'ht',tom:'ht',hightom:'ht',racktom:'ht',sn:'sn',snare:'sn',sd:'sn',trampet:'sn',rim:'rim',crossstick:'rim',xstick:'rim',sidestick:'rim',lt:'lt',floortom:'lt',floor:'lt',lowtom:'lt',kattomu:'lt',kick:'kick',bd:'kick',bassdrum:'kick',kik:'kick'};
const SCN={'minör':'minor',aeolian:'minor','majör':'major',ionian:'major',dor:'dorian',lidyan:'lydian',miksolidyan:'mixolydian',frigyen:'phrygian'};
function patch(song,d,cur){const s=JSON.parse(JSON.stringify(song));if(!d||typeof d!=='object')throw Error('boş öneri');
  if(d.key){const m=/^([A-G](?:b|#)?)\s*-?\s*(\S+)/.exec(String(d.key).trim()),k=m&&(SCN[m[2].toLowerCase()]||m[2].toLowerCase());if(m&&SCALES[k]){s.root=pcOf(m[1]);s.scale=k}}
  if(d.bpm)s.bpm=Math.max(30,Math.min(320,Math.round(+d.bpm)||s.bpm));if(typeof d.swing==='boolean')s.swing=d.swing?1:0;
  const ds=Array.isArray(d.parts)?d.parts:[d];
  for(const x of ds){if(!x||typeof x!=='object'||!['bars','melody','chords','bass','comp','drums','voicing','chordLength'].some(k=>x[k]!=null))continue;
    const pn=keyOf(x.part);let name=PN.test(pn)?pn:cur,p=s.parts[name];if(!p){const i=places(s).findIndex(y=>y.lb===name);if(i>=0){name=split(s,i);p=s.parts[name]}else if(name[1]&&s.parts[name[0]]){p=s.parts[name]=JSON.parse(JSON.stringify(s.parts[name[0]]));if(!(Array.isArray(d.form)&&d.form.length))s.form.push({p:name,n:1,on:'mcbd',x:''})}}if(!p){p=s.parts[name]=newPart(Math.max(1,Math.min(16,+x.bars||(s.parts[partOf(s,cur)]||s.parts.A||newPart()).bars)));if(!s.form.some(f=>f.p===name))s.form.push({p:name,n:1,on:'mcbd',x:''})}
    const B=barT(s),mel=Array.isArray(x.melody)?x.melody.map(E4):null;let ch=x.chords;if(typeof ch==='string')ch=ch.split(/[|,]/);ch=Array.isArray(ch)?ch.map(c=>Array.isArray(c)?c.join(' | '):String(c??'')):null;
    const need=Math.min(16,Math.max(+x.bars||0,...(mel?mel.map(e=>Math.floor(+e[0])||0):[0]),ch?ch.length:0));if(need>p.bars||(+x.bars&&need!==p.bars))setBars(s,p,need);const L=p.bars*B;
    const notes=(a,lo,hi)=>a.map(e=>{let n=noteNum(e[3]),t=Math.round(((+e[0]-1)*B/Q+(+e[1]-1))*Q),l=Math.max(2,Math.round(+e[2]*Q));if(n===null||!(t>=0)||t>=L||!isFinite(l))return null;while(n<lo)n+=12;while(n>hi)n-=12;return[t,Math.min(l,L-t),n]}).filter(Boolean).sort((a,b)=>a[0]-b[0]);
    if(mel){const m=notes(mel,36,108);if(!m.length&&mel.length)throw Error('melodi okunamadı');p.mel=m}
    if(ch){const c=[];for(let i=0;i<p.bars;i++){const hv=String(ch[i]??'').split('|');for(let j=0;j<2;j++){const z=(hv[j]||'').trim();if(!z||/^(%|-+|—|N\.?C\.?|x|\/+)$/i.test(z)){c.push('');continue}const y=parse(z,true);if(!y)throw Error('akor okunamadı: '+z);c.push(y.sym)}}if(!c.some(Boolean))throw Error('akor yok');p.cx={};delete p.cy;p.ch=c;if(p.cm==='off')p.cm='long'}
    if(Array.isArray(x.bass)){p.bass=notes(x.bass.map(E4),28,55);p.bm='own'}else if(['root','two','pedal','walk','off'].includes(x.bass))p.bm=x.bass;
    if(['long','broken','comp','off'].includes(x.comp)){p.cm=x.comp;delete p.cy}{const c={quarter:'q',half:'h',1:'',2:'2',4:'4',hold:'hold'}[x.chordLength];if(c!==undefined){p.cl=c;p.cx={}}}if(['cluster','open'].includes(x.voicing)){p.cv=x.voicing==='cluster'?'cl':'';delete p.cy}
    if(x.drums&&typeof x.drums==='object'){const rows={};for(const k in x.drums){const id=DK[k.toLowerCase().replace(/[^a-z]/g,'')],v=x.drums[k];if(id)rows[id]=Array.isArray(v)?v.join('|'):String(v||'')}
      let st=+x.drums.steps;if(![1,2,3,4].includes(st)){const r=Object.values(rows).find(Boolean)||'',c=(r.includes('|')?r.split('|')[0]:r).replace(/\s/g,'').length,g=c/(B/Q);st=[1,2,3,4].includes(g)?g:2}
      const g=Q/st,o=[];for(const[id]of DR){const r=(rows[id]||'').replace(/[|\s]/g,'');if(!r)continue;for(let t=0,i=0;t<L;t+=g,i++){const c=r[i%r.length];if(c==='X')o.push([t,id,.95]);else if(c==='x')o.push([t,id,.65]);else if(c==='o'||c==='g')o.push([t,id,.35])}}if(!o.length)throw Error('davul okunamadı');p.dr=o.sort((a,b)=>a[0]-b[0])}}
  if(Array.isArray(d.form)&&d.form.length){const f=d.form.map(e=>{if(typeof e==='string'){e=keyOf(e);const y=/^([A-IV]\d{1,2})\b/.exec(e);if(y&&partOf(s,y[1]))return{p:y[1]};const m=/^([A-IV])\s*[X×*]?\s*(\d+)?/.exec(e);return m?{p:m[1],n:m[2]}:{}}return Array.isArray(e)?{p:e[0],n:e[1],on:e[2],x:e[3],o:e[4]}:e||{}}).map(e=>({...e,p:(n=>partOf(s,n)||(PN.test(n)&&s.parts[n[0]]?n[0]:n))(keyOf(e.p||e.part))})).filter(e=>s.parts[e.p]).slice(0,24).map(e=>({p:e.p,n:Math.max(1,Math.min(8,+(e.n??e.times??e.repeat)||1)),on:[...'mcbd'].filter(k=>String(e.on??e.layers??'mcbd').includes(k)).join(''),x:String(e.x??e.note??'').slice(0,80),...((v=>v&&v!=='false'&&v!=='0')(e.o??e.open)?{o:1}:{})}));if(f.length)s.form=f}
  norm(s);return s}
/* ---- MIDI ---- */
const vlq=n=>{const b=[n&127];while(n>>=7)b.unshift((n&127)|128);return b}, be=(n,k)=>Array.from({length:k},(_,i)=>(n>>>(8*(k-1-i)))&255), enc=new TextEncoder();
function track(list){list.sort((a,b)=>a.t-b.t||a.o-b.o);let l=0;const o=[];for(const e of list){o.push(...vlq(Math.max(0,e.t-l)),...e.b);l=Math.max(l,e.t)}o.push(0,255,47,0);return[77,84,114,107,...be(o.length,4),...o]}
const meta=(t,k,b,o=0)=>({t,o,b:[255,k,...vlq(b.length),...b]});
function midi(s,which){const F=formSeq(s),X=40,names={m:'Melodi',r:'Riff',c:'Akor',b:'Bas',d:'Davul'},is=(e,k)=>k==='r'?!!e.r:e.k===k&&!e.r,T0=[meta(0,3,[...enc.encode(s.name)]),meta(0,81,be(Math.round(6e7/s.bpm),3)),meta(0,88,[s.num,Math.log2(s.den),24,8])];
  const list=k=>{const o=[meta(0,3,[...enc.encode(names[k])])],ch={m:0,c:1,b:2,r:3,d:9}[k],on={};for(const e of F.ev)if(is(e,k)){const n=k==='d'?DR.find(d=>d[0]===e.n)[2]:e.n,a=Math.round(e.t*X),b=Math.max(a+10,Math.round((e.t+e.l)*X)-2);(on[n]=on[n]||[]).push([a,b,Math.max(1,Math.min(127,Math.round(e.v*115)))])}
    for(const n in on){on[n].sort((a,b)=>a[0]-b[0]);on[n].forEach((e,i)=>{const nx=on[n][i+1];if(nx&&nx[0]===e[0])return;const end=nx?Math.min(e[1],nx[0]-1):e[1];o.push({t:e[0],o:2,b:[144|ch,+n,e[2]]},{t:end,o:1,b:[128|ch,+n,0]})})}o.push({t:Math.round(F.len*X),o:3,b:[255,1,0]});return o};
  const hd=(f,n)=>[77,84,104,100,...be(6,4),...be(f,2),...be(n,2),...be(480,2)];
  if(which)return new Uint8Array([...hd(0,1),...track([...T0.slice(1),...list(which)])]);
  const mk=F.bl.map(b=>meta(Math.round(b.t*X),6,[...enc.encode(b.p+(s.form[b.i].n>1?' x'+s.form[b.i].n:'')+(s.form[b.i].x?' '+s.form[b.i].x:''))]));
  const ks=[...'mrcbd'].filter(k=>F.ev.some(e=>is(e,k)));return new Uint8Array([...hd(1,ks.length+1),...track([...T0,...mk]),...ks.flatMap(k=>track(list(k)))])}
const CT=(()=>{const t=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[i]=c>>>0}return t})();
const crc=b=>{let c=~0>>>0;for(const x of b)c=CT[(c^x)&255]^(c>>>8);return(~c)>>>0};
function zip(files){const le=(n,k)=>Array.from({length:k},(_,i)=>Math.floor(n/2**(8*i))&255),P=[],C=[];let off=0;for(const[name,data]of files){const n=enc.encode(name),d=typeof data==='string'?enc.encode(data):data,h=[...le(20,2),...le(2048,2),0,0,0,0,...le(0x5a21,2),...le(crc(d),4),...le(d.length,4),...le(d.length,4),...le(n.length,2),0,0];
  P.push(new Uint8Array([80,75,3,4,...h,...n]),d);C.push(new Uint8Array([80,75,1,2,20,0,...h,0,0,0,0,0,0,0,0,0,0,...le(off,4),...n]));off+=30+n.length+d.length}
  const cs=C.reduce((a,b)=>a+b.length,0);return new Blob([...P,...C,new Uint8Array([80,75,5,6,0,0,0,0,...le(files.length,2),...le(files.length,2),...le(cs,4),...le(off,4),0,0])],{type:'application/zip'})}
/* yedekten gelen parçaları deftere katar: aynı parçanın yenisi kalır, silinmiş olan geri gelir. Alınanların id'lerini döndürür. */
/* Claude'a götürülen metin (D14): soru, sonra parçanın tarifi. Bağlantıya sığsın diye nota listeleri kısa yazılır: ölçü-vuruş-uzunluk-nota */
function letter(s,cur,q,o={}){const d=describe(s,cur).replace(/\[\[[^\n]*?\]\]/g,x=>JSON.parse(x).map(e=>e.join('-').replace(/-0\./g,'-.')).join(' ')).replace(/\["[^\n]*?"\]/g,x=>JSON.parse(x).join(', ')).replace(/^Melodi alanı:.*\n/m,'').replace(/ “=” olan yer,[^\n]*/,'').replace(/^Açık bölüm:.*\n/m,'');
  return `${String(q||'').trim()||'Bu parçama bakar mısın?'}\n\nMüzik defteri parçam, kimlik ${s.id}${o.at?`, açık yer: ${o.at}`:''}${o.url?`. Defter: ${o.url}`:''}. Nota yazımı: ölçü-vuruş-uzunluk-nota (vuruş ve uzunluk dörtlük cinsinden).\n\n${d}`}
function mergeSongs(local,list){const got=[];for(const s of Array.isArray(list)?list:[]){if(!s||typeof s!=='object'||typeof s.id!=='string'||!s.parts||!Array.isArray(s.form))continue;const l=local[s.id];if(l&&!l.del&&(l.updated||0)>=(s.updated||0))continue;const c=JSON.parse(JSON.stringify(s));delete c.del;if(l&&l.del)c.updated=Math.max(c.updated||0,(l.updated||0)+1);local[s.id]=c;got.push(s.id)}return got}
/* Claude'un cevabından JSON nesnesini çıkarır: çıplak, ```json çitli ya da önünde arkasında yazı olabilir. Olmuyorsa undefined. */
function jsonFrom(x){x=String(x==null?'':x).trim();const f=/```(?:json)?\s*([\s\S]*?)```/i.exec(x);if(f)x=f[1].trim();const a=x.indexOf('{'),b=x.lastIndexOf('}');if(a<0||b<=a)return undefined;try{const v=JSON.parse(x.slice(a,b+1));return v&&typeof v==='object'&&!Array.isArray(v)?v:undefined}catch(e){return undefined}}
/* Claude API'sinin akışını (SSE) okur: parça parça gelen metni verince tamamlanan olayları döndürür; yarım kalan satır sonraki parçayı bekler. */
function sse(){let buf='';return chunk=>{buf+=chunk;const out=[];let i;while((i=buf.indexOf('\n'))>=0){const ln=buf.slice(0,i).replace(/\r$/,'');buf=buf.slice(i+1);if(ln.slice(0,5)!=='data:')continue;try{const v=JSON.parse(ln.slice(5));if(v&&typeof v==='object')out.push(v)}catch(e){}}return out}}
/* Öbür sürümden tek parça geldi; aynı parça burada da varsa ne olacak? l buradaki, s gelen, moved bu parçanın son taşındığı andaki updated değeri.
   new: burada yok | same: aynı hali zaten burada | replace: buradaki son taşımadan beri değişmemiş, gelen daha yeni | older: buradaki değişmemiş ama gelen daha eski
   both: buradaki de değişmiş (ya da hiç taşınmamış): gelen alınır, buradaki ayrı parça olarak saklanır. Hiçbir durumda iş kaybolmaz. */
function moveVerdict(l,s,moved){if(!l||l.del)return'new';const lu=l.updated||0,su=s.updated||0;if(lu===su)return'same';if(moved===undefined||lu!==moved)return'both';return su>lu?'replace':'older'}
return{gridFit,paper,played,takeIn,nameCh,shiftSc,insBars,dupBars,delBars,PN,say,keyOf,byName,places,placeAt,norm,split,join,insertAt,removeAt,mergeNo,merge,relabel,partOf,rfVol,moveVerdict,jsonFrom,sse,letter,mergeSongs,Q,ROOTS,SCALES,METERS,DR,lanes,isBr,DYN,dynOf,parse,spell,nn,noteNum,keyName,pcs,inSc,barT,pulses,half,newPart,newSong,setBars,STYLES,styleOf,formIdeas,fitNs,hasL,look,analyze,edges,CLEN,chHits,VR,scStep,viewAuto,viewWin,viewShift,loopEv,pageOf,pageFix,pageStep,zoomStep,seenBars,barFill,spans,chordAt,voice,cluster,comp,bassLine,warp,events,formSeq,cands,fit,suggest,progress,groove,describe,patch,midi,zip,pcOf,clashes,contours,twists,chTwists,fromTaps,toDo}})();
if(typeof module!=='undefined')module.exports=T;
