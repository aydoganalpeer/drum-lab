"""Kontrol koşusunun özetini dev/last-run.json'a yazar; uygulamadaki Donanım kontrolü ekranı bunu gösterir.
Çalıştır (site klasöründen, ikisi de yeşilken):  node dev/run-checks.js /tmp/node.json && python3 dev/e2e.py /tmp/e2e && python3 dev/write-run.py /tmp/node.json /tmp/e2e/e2e.json"""
import json, os, sys, datetime
node=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/node.json')); e2e=json.load(open(sys.argv[2] if len(sys.argv)>2 else '/tmp/e2e/e2e.json'))['results']
allr=node+e2e; bad=[r for r in allr if r['st']=='fail']; caps={}
for r in allr: c=caps.setdefault(r['cap'],[0,0]); c[1]+=1; c[0]+=r['st']!='fail'
AY=['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık']; d=datetime.date.today()
out=dict(date=f'{d.day} {AY[d.month-1]} {d.year}',**{'pass':len(allr)-len(bad)},total=len(allr),node=len(node),browser=len(e2e),caps=dict(sorted(caps.items(),key=lambda x:int(x[0][1:]))),failed=[dict(cap=r['cap'],name=r['name']) for r in bad])
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'last-run.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(f"{out['pass']}/{out['total']} (mantık {out['node']}, tarayıcı {out['browser']})"+(' KIRMIZI VAR' if bad else ''))
sys.exit(1 if bad else 0)
