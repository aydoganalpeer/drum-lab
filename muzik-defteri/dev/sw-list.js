/* sw.js içindeki CORE listesini sitedeki dosyalardan üretir. Çalıştır: node dev/sw-list.js  (site klasörünün içinden)
   Dosya ekleyip çıkardıktan sonra çalıştır; run-checks.js listenin güncel olduğunu denetler. */
const fs=require('fs'),path=require('path'),root=path.join(__dirname,'..');
const list=()=>['./','manifest.webmanifest',...fs.readdirSync(root).filter(f=>/\.js$/.test(f)&&f!=='sw.js').sort(),'dev/last-run.json',
  ...fs.readdirSync(path.join(root,'icons')).filter(f=>/\.png$/.test(f)).sort().map(f=>'icons/'+f),
  ...fs.readdirSync(path.join(root,'s')).filter(f=>/\.mp3$/.test(f)).sort().map(f=>'s/'+f)];
module.exports={list};
if(require.main===module){const p=path.join(root,'sw.js'),s=fs.readFileSync(p,'utf8'),n=s.replace(/const CORE=\[[^\]]*\];/,'const CORE='+JSON.stringify(list())+';');if(n===s)console.log('sw.js güncel ('+list().length+' dosya)');else{fs.writeFileSync(p,n);console.log('sw.js yazıldı: '+list().length+' dosya')}}
