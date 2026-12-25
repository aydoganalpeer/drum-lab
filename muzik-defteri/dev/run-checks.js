/* Saf mantık kontrolleri. Çalıştır: node dev/run-checks.js  (site klasörünün içinden) */
const CHK=require('../checks.js');
CHK.run().then(r=>{const bad=r.filter(x=>x.st==='fail');for(const c of CHK.sum(r))if(c.L.length)console.log((c.st==='ok'?'✓':'✕')+' '+c.id.padEnd(4)+c.n+'  ('+c.L.length+')');for(const x of bad)console.log('   ✕ '+x.cap+' '+x.name+': '+x.note);console.log(`\n${r.length-bad.length}/${r.length} kontrol geçti`);if(process.argv[2])require('fs').writeFileSync(process.argv[2],JSON.stringify(r));process.exit(bad.length?1:0)});
