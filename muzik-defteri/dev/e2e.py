"""Müzik defteri: uçtan uca kontrol. Uygulamayı gerçek tarayıcıda açar, her donanımı kullanıcı gibi dener,
sonra uygulamanın kendi kontrollerini (checks.js) sayfanın içinde koşar. İki kez: Claude'un içindeymiş gibi (sahte claude nesnesiyle)
ve Claude'un dışında, GitHub adresindeki gibi (/drum-lab/muzik-defteri/ altında, servis çalışanıyla, internet kesilerek).
Çalıştır (site klasöründen):  python3 dev/e2e.py [ekran görüntüsü klasörü]   sonra: python3 dev/write-run.py
GitHub sürümündeki Claude sahte bir api.anthropic.com ile denenir (api_route); gerçek API'ye istek gitmez, gerçek anahtar kullanılmaz.
Aynı adresteki Drum Lab ile birlikte yaşama kontrolü için depo kökü gerekir: klasör depodaysa kendiliğinden bulunur, değilse MD_ROOT=<drum-lab>.
Gerekenler: playwright (chromium), numpy. Varsa mido ve music21 ile dışa aktarılan dosyalar da doğrulanır."""
import asyncio, base64, io, json, os, re, struct, sys, threading, time, wave, zipfile, datetime, functools, http.server, subprocess, tempfile, urllib.parse
import numpy as np
from playwright.async_api import async_playwright
SITE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp(); os.makedirs(OUT,exist_ok=True)
RES=[]
_up=os.path.dirname(SITE); ROOT=os.environ.get('MD_ROOT') or (_up if os.path.exists(os.path.join(_up,'sw.js')) and os.path.exists(os.path.join(_up,'index.html')) else None)
PRE='/drum-lab/muzik-defteri/'; NET=dict(down=False)
class Srv(http.server.SimpleHTTPRequestHandler):
    """/ -> site (Claude'daki gibi); /drum-lab/muzik-defteri/ -> site, /drum-lab/ -> depo kökü (GitHub'daki gibi). NET['down']: internet kesik."""
    protocol_version='HTTP/1.0'
    def log_message(s,*a): pass
    def translate_path(s,path):
        p=urllib.parse.unquote(path.split('?')[0].split('#')[0])
        if p.startswith(PRE): return os.path.join(SITE,*[x for x in p[len(PRE):].split('/') if x not in('','..')])+('/' if p.endswith('/') else '')
        if ROOT and p.startswith('/drum-lab/'): return os.path.join(ROOT,*[x for x in p[len('/drum-lab/'):].split('/') if x not in('','..')])+('/' if p.endswith('/') else '')
        return os.path.join(SITE,*[x for x in p.split('/') if x not in('','..')])+('/' if p.endswith('/') else '')
    def do_GET(s):
        if NET['down']:
            try: s.connection.shutdown(2)
            except OSError: pass
            s.close_connection=True; return
        super().do_GET()
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()   # yalnız servis çalışanının önbelleği internetsiz açabilsin
SHARE=r'''
window.__saved=[];window.__deny=0;navigator.canShare=d=>!!(d&&d.files&&d.files.length);
navigator.share=async d=>{if(window.__deny){window.__deny--;throw new DOMException('gesture','NotAllowedError')}const f=d.files[0],b=new Uint8Array(await f.arrayBuffer());let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));window.__saved.push([f.name,btoa(s),f.type])};
'''
PERS=r"window.__persist=0;try{const st=navigator.storage;if(st){const o=st.persist&&st.persist.bind(st);st.persist=()=>{window.__persist++;return o?o():Promise.resolve(false)}}}catch(e){}"
KEY='sk-'+'ant-'+'api03-'+'TESTKEY'*4+'-0000'  # uydurma; gerçek anahtar biçimine benzeyen bir yazı depoda durmasın diye parçalı
WRONG='sk-'+'ant-'+'api03-'+'YANLIS'*5; API_LOG=[]; API_MODE=dict(m='ok')
ANS=dict(say="Melodin A notasında asılı kalıyor. Altına az hareket koyalım.",cards=[dict(title="Askıda",why="Nefes alan, karar vermeyen bir hava.",do=dict(part="A",chords=["Dm9","G7sus4","Fmaj9","A7sus4"],comp="long",bass="pedal")),dict(title="Ride açık",why="Boşluklu.",do=dict(part="A",drums=dict(steps=2,ride="x..x..x.",kick="o......."))),dict(title="Bozuk",why="",do=dict(chords=["Hx"]))],next=["Daha koyu olsun"])
def sse_body(text,err=None):
    """Claude API'sinin akış biçimi: önce düşünme bloğu (cevap değildir), sonra metin parçaları."""
    ev=[dict(type='message_start',message=dict(id='msg_x',type='message',role='assistant',content=[],model='claude-sonnet-5-6',stop_reason=None,usage=dict(input_tokens=10,output_tokens=1))),
        dict(type='content_block_start',index=0,content_block=dict(type='thinking',thinking='',signature='')),dict(type='content_block_delta',index=0,delta=dict(type='thinking_delta',thinking='{"say":"bu düşünce, cevap değil"}')),dict(type='content_block_delta',index=0,delta=dict(type='signature_delta',signature='Eq')),dict(type='content_block_stop',index=0),
        dict(type='content_block_start',index=1,content_block=dict(type='text',text='')),dict(type='ping')]
    cut=len(text)//2 if err else len(text)
    ev+=[dict(type='content_block_delta',index=1,delta=dict(type='text_delta',text=text[k:k+23])) for k in range(0,cut,23)]
    ev+=[dict(type='error',error=err)] if err else [dict(type='content_block_stop',index=1),dict(type='message_delta',delta=dict(stop_reason='end_turn',stop_sequence=None),usage=dict(output_tokens=50)),dict(type='message_stop')]
    return ''.join(f"event: {e['type']}\ndata: {json.dumps(e,ensure_ascii=False)}\n\n" for e in ev)
async def api_route(route):
    rq=route.request; cors={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'POST, OPTIONS'}
    if rq.method=='OPTIONS': return await route.fulfill(status=204,headers=cors)
    h=rq.headers; b=json.loads(rq.post_data or '{}'); API_LOG.append((rq.url,h,b)); m=API_MODE['m']; J_=lambda st,t,msg: route.fulfill(status=st,headers={**cors,'content-type':'application/json'},body=json.dumps(dict(type='error',error=dict(type=t,message=msg),request_id='req_x')))
    if h.get('x-api-key')!=KEY: return await J_(401,'authentication_error','invalid x-api-key')
    if m=='credit': return await J_(400,'invalid_request_error','Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits.')
    if m=='noeffort' and 'output_config' in b: return await J_(400,'invalid_request_error','output_config.effort: Extra inputs are not permitted')
    if m=='down': return await route.abort()
    if m=='slow': await asyncio.sleep(1.5)
    last=b['messages'][-1]['content']; text='tamam' if 'Parçanın' not in last else ('İşte öneri:\n```json\n'+json.dumps(ANS,ensure_ascii=False)+'\n```\nUmarım işine yarar.' if m=='fence' else json.dumps(ANS,ensure_ascii=False))
    try: await route.fulfill(status=200,headers={**cors,'content-type':'text/event-stream; charset=utf-8'},body=sse_body(text,dict(type='overloaded_error',message='Overloaded') if m=='mid' else None))
    except Exception: pass
IPHONE='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
# ---- sahte söyleyen: uygulamanın tıklarını izler; aynı ses saatinde, tıka göre söyler ve (hoparlör gibi) tıkı gecikmeyle mikrofona sızdırır ----
FAKE=r"""window.__ticks=[];window.__bs=0;window.__fk={lat:.13,bleed:1,mode:'sing',seq:[],beat:.75,dest:null,armed:false};
(()=>{const OS=OscillatorNode.prototype.start;OscillatorNode.prototype.start=function(when){const f=this.frequency.value,F=window.__fk;if((f===5600||f===6800)&&F.dest&&this.context===F.dest.context){window.__ticks.push([f,when]);const c=this.context;
  if(F.bleed){const o=c.createOscillator(),g=c.createGain(),t=when+F.lat;o.frequency.value=f;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.06,t+.0004);g.gain.setTargetAtTime(0,t+.0004,.004);o.connect(g);g.connect(F.dest);OS.call(o,t);o.stop(t+.03)}
  if(F.armed){F.armed=false;const bt=F.beat,t1=when+4*bt+F.lat;
    if(F.mode==='sing'){const sp=bt/12;F.seq.forEach(([p,l,m],i)=>{const nx=F.seq[i+1],t=t1+p*sp,d=Math.min(l*sp*.9,nx?(nx[0]-p)*sp-.045:9),o=c.createOscillator(),g=c.createGain(),lp=c.createBiquadFilter(),l2=c.createBiquadFilter();o.type='sawtooth';o.frequency.value=440*2**((m-69)/12);lp.type=l2.type='lowpass';lp.frequency.value=l2.frequency.value=1600;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.25,t+.006);g.gain.setValueAtTime(.25,t+d-.03);g.gain.linearRampToValueAtTime(0,t+d);o.connect(lp);lp.connect(l2);l2.connect(g);g.connect(F.dest);OS.call(o,t);o.stop(t+d+.01)})}
    if(F.mode==='clap'){for(let i=0;i<8;i++){const t=t1+i*bt,o=c.createOscillator(),g=c.createGain();o.type='square';o.frequency.value=900;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.3,t+.003);g.gain.setTargetAtTime(0,t+.003,.02);o.connect(g);g.connect(F.dest);OS.call(o,t);o.stop(t+.12)}}}}
  return OS.apply(this,arguments)};
 const BS=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(){if(this.buffer&&this.buffer.duration>7)window.__bs++;return BS.apply(this,arguments)};
 const gum=async()=>{const c=__md.S.ensure(),F=window.__fk;F.dest=c.createMediaStreamDestination();F.armed=true;return F.dest.stream};try{Object.defineProperty(MediaDevices.prototype,'getUserMedia',{value:gum,configurable:true,writable:true})}catch(e){}try{if(!navigator.mediaDevices)Object.defineProperty(navigator,'mediaDevices',{value:{},configurable:true});Object.defineProperty(navigator.mediaDevices,'getUserMedia',{value:gum,configurable:true,writable:true})}catch(e){}})();
"""
SEQ=[[0,6,62],[6,6,65],[12,3,69],[15,3,67],[18,6,65],[24,12,62],[36,6,60],[42,6,62],[48,6,65],[54,6,65],[60,12,64],[72,24,62]]
async def sung_take(pg,J,need,lat,bleed):
    """Mırıldan penceresi açıkken: tıkla söyle, bitir, kontrol ekranını bekle. Dönen: (tıklar, kontrol durumu)"""
    bpm=await J(pg,'__md.song.bpm'); beat=60/bpm
    await J(pg,"(()=>{window.__ticks.length=0;Object.assign(__fk,{lat:%s,bleed:%d,mode:'sing',seq:%s,beat:%s})})()"%(lat,bleed,json.dumps(SEQ),beat))
    await pg.click('#mic'); await pg.wait_for_timeout(int((4+8.6)*beat*1000+700)); lab=await pg.locator('#mic').text_content(); await pg.click('#mic'); await pg.wait_for_selector('#rN',timeout=12000); await pg.wait_for_timeout(300)
    tk=await J(pg,'__ticks'); rv=await J(pg,'({how:__md.rv.tk.how,lag:__md.rv.tk.click?__md.rv.tk.click.lag:null,lat:__md.rv.tk.lat,grid:__md.rv.fit.grid,out:__md.rv.out,info:document.getElementById("rI").textContent})')
    need('ölçü' in lab and 'Söyle' in lab,'kayıt sırasında düğme: '+lab); return tk,rv,beat
async def cal_run(pg,stall=0):
    """Kulaklık ayarını bir kez koşar, sonuç yazısını döndürür. stall: sayım sırasında sayfayı bu kadar ms dondurur."""
    fin="['Yeniden','Yeniden ölç'].includes(document.getElementById('mic').textContent)"
    await pg.click('#mic'); await pg.wait_for_function('!'+fin+"&&document.getElementById('mic').textContent!=='Başla'",timeout=6000)
    if stall: await pg.wait_for_timeout(300); await pg.evaluate("(()=>{const t=performance.now();while(performance.now()-t<%d);})()"%stall)
    await pg.wait_for_function(fin,timeout=15000); return await pg.locator('#hT').text_content()
async def hum_checks(pg,J,need,chk,shot,pfx,saved=True):
    async with chk('D1',pfx+'Tıkla söyle (hoparlör): tık kayıt boyunca sürüyor, gecikme kayıttaki tıktan ölçülüyor, ritim tam oturuyor'):
        await pg.click('#e1'); await pg.wait_for_timeout(200); need(await pg.locator('#hC').is_checked() and await pg.locator('#hK').count()==1,'tıkla söyle varsayılan değil'); tk,rv,beat=await sung_take(pg,J,need,.13,1)
        gaps=[b[1]-a[1] for a,b in zip(tk,tk[1:])]; need(len(tk)>=12 and tk[0][0]==6800 and tk[1][0]==5600 and tk[4][0]==6800 and all(abs(g-beat)<.001 for g in gaps),('tıklar',len(tk),gaps[:4]))
        need(rv['how']=='click' and .13<=rv['lag']<.33 and rv['grid']==3 and 'Tıkı kayıtta duydum' in rv['info'],rv); need([e[0] for e in rv['out']]==[s[0] for s in SEQ],('başlangıçlar',[e[0] for e in rv['out']])); need(all((e[2]-s[2])%12==0 for e,s in zip(rv['out'],SEQ)),'sesler'); need(all(abs(e[1]-s[1])<=3 for e,s in zip(rv['out'],SEQ)),'uzunluklar'); await shot(pg,'w_tikla' if pfx else 'p_tikla')
    async with chk('D1',pfx+'Kontrol ekranı: bir adım kaydırma, en küçük notayı elle seçme, kayıtla notaları birlikte dinleme'):
        P='__md.rv.out.map(e=>e[0])'; p0=[s[0] for s in SEQ]; await pg.click('#rR'); need(await J(pg,P)==[x+3 for x in p0],'geç'); await pg.click('#rL'); await pg.click('#rL'); g2=await J(pg,P); need(g2[:-1]==[x-3 for x in p0][1:] and g2[-1]>=90 and 'Ölçü başından önce başlayan 1 nota' in await pg.locator('#rI').text_content(),('erken',g2)); await pg.click('#rR'); need(await J(pg,P)==p0)
        await pg.select_option('#rG','6'); q=await J(pg,P); need(all(x%6==0 for x in q) and len(q)<len(p0),('sekizlik',q)); await pg.select_option('#rG','0'); need(await J(pg,P)==p0,'kendisi bulsun')
        n0=await J(pg,'__bs'); await pg.click('#rC'); await pg.wait_for_timeout(500); need(await J(pg,'__md.S.playing') and await J(pg,'__bs')==n0+1,'kayıt ve notalar birlikte çalmıyor'); await pg.click('#rB'); await pg.wait_for_timeout(200)
    async with chk('D1',pfx+'Yanlış çıkan kayıt indirilebiliyor: ses ve bulunanlar dosyada; onaylanan melodi parçaya giriyor'):
        if saved:
            await pg.click('#rX'); await pg.wait_for_timeout(700); sv=dict((x[0],x[1]) for x in await J(pg,'__saved')); need('mirildanma-kaydi.json' in sv,list(sv)); d=json.loads(base64.b64decode(sv['mirildanma-kaydi.json'])); pcm=base64.b64decode(d['pcm'])
            need(d['v']==1 and d['sr'] in(16000,22050) and d['how']=='click' and len(pcm)>d['sr']*2*6 and [e[0] for e in d['out']]==[s[0] for s in SEQ] and len(d['raw'])==len(SEQ) and len(d['clicks'])>=12,{k:v for k,v in d.items() if k not in('pcm','raw','out','clicks')})
        await pg.click('#rOk'); await pg.wait_for_timeout(400); need(await J(pg,'__md.song.parts.A.mel.map(e=>e[0])')==[s[0] for s in SEQ],'parçaya giren başlangıçlar')
        if await J(pg,'__md.S.playing'): await pg.click('#bPlay')
    async with chk('D1',pfx+'Kulaklık ayarı: sekiz vuruştan gecikme bulunup saklanıyor; hoparlörde ayara gerek olmadığı söyleniyor'):
        await pg.click('[data-t=m]'); await pg.wait_for_timeout(100); await pg.click('#tHum'); await pg.wait_for_timeout(200); await pg.click('#hK'); await pg.wait_for_timeout(200)
        await J(pg,"Object.assign(__fk,{lat:.21,bleed:0,mode:'clap',beat:.6})")
        for k in range(3):   # uygulama "kayıt takıldı, yeniden dene" derse kullanıcı gibi yeniden denenir
            tx=await cal_run(pg)
            if 'takıldı' not in tx: break
        need('Tamam: gecikme' in tx,tx); ms=int(re.search(r'(\d+) ms',tx).group(1)); need(170<ms<380,ms)
        need(abs(await J(pg,"JSON.parse(localStorage.getItem('md.humLat')).v")*1000-ms)<1)
        await J(pg,"Object.assign(__fk,{lat:.09,bleed:1,mode:'clap',beat:.6})")
        for k in range(3):
            tx=await cal_run(pg)
            if 'takıldı' not in tx: break
        need('hoparlör' in tx,tx); need(abs(await J(pg,"JSON.parse(localStorage.getItem('md.humLat')).v")*1000-ms)<1,'hoparlör ölçümü kulaklık ayarını ezdi')
    async with chk('D1',pfx+'Sayım sırasında sayfa takılırsa yanlış kulaklık ayarı saklanmıyor'):
        v0=await J(pg,"localStorage.getItem('md.humLat')"); await J(pg,"Object.assign(__fk,{lat:.09,bleed:1,mode:'clap',beat:.6})"); tx=await cal_run(pg,900); need(('takıldı' in tx or 'hoparlör' in tx) and await J(pg,"localStorage.getItem('md.humLat')")==v0,(tx,v0))
    async with chk('D1',pfx+'Kulaklıkla (tık kayıtta yok) ayar kullanılıyor, ritim yine tam; ayar yoksa uyarı ve kaydırma var'):
        await pg.click('#kB'); await pg.wait_for_timeout(200); need('Kulaklık ayarı kayıtlı' in await pg.locator('#hL').text_content()); tk,rv,beat=await sung_take(pg,J,need,.21,0); need(rv['how']=='cal' and rv['lag'] is None and 'Kulaklık ayarını kullandım' in rv['info'],rv); need([e[0] for e in rv['out']]==[s[0] for s in SEQ],('başlangıçlar',[e[0] for e in rv['out']]))
        await pg.click('#rNo'); await pg.wait_for_timeout(200); await J(pg,"localStorage.removeItem('md.humLat')"); tk,rv,beat=await sung_take(pg,J,need,.21,0); need(rv['how']=='guess' and 'duyamadım' in rv['info'] and await pg.locator('#rL').count()==1,rv); await pg.click('.x'); await pg.wait_for_timeout(150)
# ---- ölçü şeridi: 11 ölçülük deneme parçası (her ölçüde bir nota, 5. ölçü boş) ----
BARS11={'v':1,'id':'ptestbars','name':'On bir ölçü','bpm':76,'num':4,'den':4,'root':2,'scale':'dorian','swing':0,'ms':'piano','cs':'piano','parts':{'A':{'bars':11,'mel':[[b*48+(6 if b%2 else 0),12,[62,64,65,67,69][b%5]] for b in range(11) if b!=4],'bass':[],'bm':'root','ch':['']*22,'cm':'long','cv':'','dr':[]}},'form':[{'p':'A','n':1,'on':'mcbd','x':''}],'vol':{'m':1,'c':.8,'b':.9,'d':.8},'skip':[],'updated':1}
SEEDB="try{if(!sessionStorage.getItem('sb')){sessionStorage.setItem('sb','1');localStorage.setItem('md.songs',JSON.stringify({ptestbars:%s}))}}catch(e){}\n"%json.dumps(BARS11)
BN="[...document.getElementById('bn').children]"
async def bn_xy(pg,i): return await pg.evaluate("(()=>{const c=document.getElementById('bn').children[%d].getBoundingClientRect();return[c.left+c.width/2,c.top+c.height/2]})()"%i)
async def bn_st(pg): await pg.wait_for_timeout(140); return await pg.evaluate("[__md.ui.bar,"+BN+".map((c,i)=>c.classList.contains('on')?i:-1).filter(i=>i>=0),document.querySelector('#pg span')?document.querySelector('#pg span').textContent:'']")
FP="(()=>{window.__fp=null;const f=()=>{const p=__md.S.playing?__md.S.pos():null;if(p!==null&&p>=0){window.__fp=p;return}requestAnimationFrame(f)};f()})()"
async def first_pos(pg,act): await pg.evaluate(FP); await act(); await pg.wait_for_function('window.__fp!==null',timeout=5000,polling=10); return await pg.evaluate('window.__fp')
async def bar_checks(pg,J,need,chk,shot,pfx,wide=False):
    await pg.click('#bSongs'); await pg.wait_for_timeout(250); await pg.click(".li[data-id='ptestbars'] button"); await pg.wait_for_timeout(400)
    mel0=await J(pg,'JSON.stringify(__md.song.parts.A.mel)'); v=4 if wide else 2
    async with chk('D5',pfx+'Ölçü şeridi: istenen ölçüye tek dokunuşla gidiliyor, son ölçü de görünüyor, nota yazılmıyor'):
        g=await J(pg,"(()=>{const e=document.getElementById('bn'),r=e.getBoundingClientRect(),c=e.children[0].getBoundingClientRect(),k=document.getElementById('roll').getBoundingClientRect();return[e.hidden,e.children.length,r.left>=0&&r.right<=innerWidth,Math.round(c.height),Math.round(c.width),e.getAttribute('role'),r.bottom<=k.top+1]})()")
        need(g[0]==False and g[1]==11 and g[2] and g[3]>=30 and g[4]>=16 and g[5]=='slider' and g[6],g); s=await bn_st(pg); need(s[0]==0 and s[1]==list(range(v)),s)
        has=await J(pg,BN+".map((c,i)=>c.classList.contains('has')?i:-1).filter(i=>i>=0)"); need(has==[0,1,2,3,5,6,7,8,9,10],has)
        x,y=await bn_xy(pg,7)
        if wide: await pg.mouse.click(x,y)
        else: await pg.touchscreen.tap(x,y)
        s=await bn_st(pg); need(s[0]==7 and s[1]==list(range(7,7+v)) and s[2]==f'8–{7+v} / 11',('8. ölçü',s))
        x,y=await bn_xy(pg,0); await pg.mouse.click(x,y); s=await bn_st(pg); need(s[0]==0 and s[1]==list(range(v)),('1. ölçü',s))
        x,y=await bn_xy(pg,10); await pg.mouse.click(x,y); s=await bn_st(pg); await pg.wait_for_timeout(250); s2=await bn_st(pg); need(s==s2 and s[0]==11-v and s[1]==list(range(11-v,11)) and s[2]==(f'{12-v}–11 / 11'),('11. ölçü',s,s2))
        need(await J(pg,'JSON.stringify(__md.song.parts.A.mel)')==mel0 and await pg.locator('#bUndo').is_disabled(),'şerit nota değiştirdi'); await shot(pg,('d_' if wide else 'w_' if pfx else 'p_')+'olcu_seridi')
    async with chk('D5',pfx+'Ölçü şeridi sürüklenince görüntü parmağı izliyor'):
        x1,y=await bn_xy(pg,10); x0,_=await bn_xy(pg,0); seen=[]; await pg.mouse.move(x1,y); await pg.mouse.down()
        for k in range(1,21): await pg.mouse.move(x1+(x0-x1)*k/20,y+(6 if k%2 else -6)); seen.append(await J(pg,'__md.ui.bar'))
        await pg.mouse.up(); s=await bn_st(pg); need(s[0]==0 and seen==sorted(seen,reverse=True) and len(set(seen))>=(3 if wide else 5),(seen,s)); await pg.mouse.move(x1,y); need((await bn_st(pg))[0]==0,'parmak kalkınca da izliyor'); need(await J(pg,'JSON.stringify(__md.song.parts.A.mel)')==mel0)
    async with chk('D5',pfx+'‹ › birer ölçü gidiyor, son ölçüye kadar varıyor ve aynı yoldan dönüyor'):
        fw=[(await bn_st(pg))[0]]
        for k in range(10): await J(pg,"document.getElementById('pR').click()"); fw.append((await bn_st(pg))[0])
        bk=[]
        for k in range(10): await J(pg,"document.getElementById('pL').click()"); bk.append((await bn_st(pg))[0])
        need(fw[:4]==[0,1,2,3] and fw[-1]==11-v and bk[-1]==0 and bk[:3]==[10-v,9-v,8-v],(fw,bk))
        await pg.keyboard.press('End'); a=(await bn_st(pg))[0]; await pg.keyboard.press('ArrowLeft'); b_=(await bn_st(pg))[0]; await pg.keyboard.press('Home'); c_=(await bn_st(pg))[0]; need([a,b_,c_]==[11-v,10-v,0],[a,b_,c_])
    async with chk('D5',pfx+'Çalarken elle gezince görüntü yerinde kalıyor, çalan ölçü şeritte görünüyor; yeniden çalınca izliyor'):
        await pg.click('#bPlay'); await pg.wait_for_timeout(350); x,y=await bn_xy(pg,9); await pg.mouse.click(x,y); await pg.wait_for_timeout(1100)
        r=await J(pg,"[__md.S.playing,__md.ui.bar,"+BN+".findIndex(c=>c.classList.contains('now')),Math.floor(__md.S.pos()/48)]"); need(r[0] and r[1]==(7 if wide else 9) and r[2]==r[3] and r[2] in(0,1),r)
        await pg.click('#bPlay'); await pg.wait_for_timeout(200); need(await J(pg,BN+".every(c=>!c.classList.contains('now'))"),'durunca çizgi kalmamalı')
        need(await J(pg,BN+".findIndex(c=>c.classList.contains('begn'))")==9); f=await first_pos(pg,lambda:pg.click('#bPlay')); b_=await J(pg,'__md.ui.bar'); need(432-1<=f<432+24 and b_==(7 if wide else 9),(f,b_)); await pg.click('#bPlay'); await J(pg,"document.getElementById('pL').click()"); await J(pg,"document.getElementById('pL').click()")
        x,y=await bn_xy(pg,0); await pg.mouse.click(x,y); await J(pg,"document.getElementById('pR').click()"); f=await first_pos(pg,lambda:pg.click('#bPlay')); await pg.wait_for_timeout(250); b_=await J(pg,'__md.ui.bar'); await pg.click('#bPlay'); need(f<24 and b_==0,('yeniden çalınca izlemeli',f,b_))
    async with chk('D12',pfx+'Ölçüye dokunup Çal’a basınca oradan çalıyor, şeritte işareti duruyor; 1’e dokununca baştan; gezmek başlangıcı değiştirmiyor'):
        ST=BN+".findIndex(c=>c.classList.contains('begn'))"; x,y=await bn_xy(pg,3); await pg.mouse.click(x,y); await pg.wait_for_timeout(120); need(await J(pg,ST)==3); need(await J(pg,"(()=>{const r="+BN+".map(c=>{const q=c.getBoundingClientRect();return[q.top,q.height].join()});return new Set(r).size})()")==1,'işaretli hücre kaymış'); f=await first_pos(pg,lambda:pg.click('#bPlay')); await pg.click('#bPlay'); need(144<=f<144+24,f); await shot(pg,('d_' if wide else 'w_' if pfx else 'p_')+'baslangic')
        for k in range(2): await J(pg,"document.getElementById('pR').click()")
        need(await J(pg,ST)==3,'gezmek başlangıcı değiştirdi'); await J(pg,'document.activeElement&&document.activeElement.blur()'); f=await first_pos(pg,lambda:pg.keyboard.press('Space')); await pg.keyboard.press('Space'); need(144<=f<144+24,('Boşluk',f))
        await pg.click('[data-t=b]'); await pg.wait_for_timeout(150); need(await J(pg,ST)==3); await pg.click('[data-t=m]'); await pg.wait_for_timeout(150); await pg.click('#lpB')
        for i in(5,6): x,y=await bn_xy(pg,i); await pg.mouse.click(x,y); await pg.wait_for_timeout(60)
        x,y=await bn_xy(pg,8); await pg.mouse.click(x,y); f=await first_pos(pg,lambda:pg.click('#bPlay')); await pg.click('#bPlay'); need(240-1<=f<240+24 and await J(pg,'__md.loop')=={'a':5,'b':7},('döngü',f)); await pg.click('#lpB')
        x,y=await bn_xy(pg,0); await pg.mouse.click(x,y); await pg.wait_for_timeout(120); need(await J(pg,ST)==-1); f=await first_pos(pg,lambda:pg.click('#bPlay')); await pg.click('#bPlay'); need(f<24,('baştan',f)); need(await J(pg,'JSON.stringify(__md.song.parts.A.mel)')==mel0)
    async with chk('D5',pfx+'Ölçü şeridi melodi, akor, bas ve davulda var; trafikte yok'):
        out=[]
        for t in 'ctbdm': await pg.click(f'[data-t={t}]'); await pg.wait_for_timeout(200); out.append(await J(pg,"document.getElementById('bn').hidden"))
        need(out==[False,True,False,False,False],out)
    async with chk('D15',pfx+'Bölüm birer ölçü uzayıp kısalıyor: 11, 12, 13 ve geri'):
        await pg.click('#bBars'); await pg.wait_for_timeout(200); need(await pg.locator('#bCnt').text_content()=='11 ölçü'); await pg.click('#bPls'); await pg.click('#bPls'); await pg.wait_for_timeout(150)
        r=await J(pg,"[__md.song.parts.A.bars,__md.song.parts.A.ch.length,document.getElementById('bCnt').textContent,document.getElementById('bn').children.length,__md.ui.bar]"); need(r==[13,26,'13 ölçü',13,13-v],r)
        await pg.click('#bMin'); await pg.click('#bMin'); await pg.click('#bMin'); await pg.wait_for_timeout(150); r=await J(pg,"[__md.song.parts.A.bars,__md.song.parts.A.mel.every(e=>e[0]+e[1]<=480),__md.song.parts.A.mel.length,document.getElementById('bn').children.length]"); need(r==[10,True,9,10],r)
        await pg.click('.x'); await pg.wait_for_timeout(150)
        for k in range(5): await pg.click('#bUndo')
        await pg.wait_for_timeout(150); need(await J(pg,'JSON.stringify(__md.song.parts.A.mel)')==mel0 and await J(pg,'__md.song.parts.A.bars')==11,'geri alınca 11 ölçüye dönmeli')
    if wide:
        async with chk('D5','Geniş ekranda 6 ölçünün son ikisi de görünüyor; hepsi sığınca sayfa düğmeleri kalkıyor'):
            await pg.click('#bBars'); await pg.wait_for_timeout(150)
            for k in range(5): await pg.click('#bMin')
            await pg.click('.x'); await pg.wait_for_timeout(200); await pg.keyboard.press('End'); s=await bn_st(pg); await pg.wait_for_timeout(250); s2=await bn_st(pg); need(s==s2 and s[0]==2 and s[2]=='3–6 / 6' and s[1]==[2,3,4,5],(s,s2))
            await pg.click('#bBars'); await pg.wait_for_timeout(150); await pg.click('#bMin'); await pg.click('#bMin'); await pg.click('.x'); await pg.wait_for_timeout(200); need(await J(pg,"[document.getElementById('bn').hidden,__md.ui.bar,!document.getElementById('pR')]")==[False,0,True])
    else:
        async with chk('D21',pfx+'Ölçü şeridi 16 ölçüde de ekrana sığıyor'):
            await pg.click('#bBars'); await pg.wait_for_timeout(150)
            for k in range(5): await pg.click('#bPls')
            need(await pg.locator('#bPls').is_disabled() and await J(pg,'__md.song.parts.A.bars')==16); await pg.click('.x'); await pg.wait_for_timeout(200)
            for w in (390,360):
                await pg.set_viewport_size({'width':w,'height':740}); await pg.wait_for_timeout(250)
                g=await J(pg,"(()=>{const e=document.getElementById('bn'),r=e.getBoundingClientRect(),W=[...e.children].map(c=>c.getBoundingClientRect().width),T=[...e.children].map(c=>c.scrollWidth<=c.clientWidth+1);return[e.children.length,r.right<=innerWidth,Math.min(...W)>=15,T.every(Boolean),document.documentElement.scrollWidth<=innerWidth]})()"); need(g==[16,True,True,True,True],(w,g))
            await pg.set_viewport_size({'width':390,'height':740}); await pg.wait_for_timeout(150); x,y=await bn_xy(pg,15); await pg.mouse.click(x,y); s=await bn_st(pg); need(s[0]==14 and s[1]==[14,15],s); await shot(pg,('w_' if pfx else 'p_')+'olcu_seridi_16')
# ---- dikey gezinme (üst/alt oktav) ve ölçü döngüsü ----
STARTS="(()=>{const o=AudioBufferSourceNode.prototype.start;window.__st=[];AudioBufferSourceNode.prototype.start=function(t){window.__st.push(+(t||0));return o.apply(this,arguments)}})();\n"
async def cell(pg,r,tk): return await pg.evaluate("(()=>{const G=__md.G,b=document.getElementById('roll').getBoundingClientRect();return[b.left+G.gut+(%s-G.x0)*G.tw,b.top+G.top+(%s+.5)*G.rh]})()"%(tk,r))
async def loop_checks(pg,J,need,chk,shot,pfx,wide=False):
    await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(250); await pg.click(".li[data-id='ptestbars'] button"); await pg.wait_for_timeout(400); tag='d_' if wide else 'w_' if pfx else 'p_'
    MEL='JSON.stringify(__md.song.parts.A.mel)'; mel0=await J(pg,MEL); R="__md.G.R.map(r=>r.m)"
    async with chk('D5',pfx+'▲ bir üst oktavı gösteriyor, notalar yerinden oynamıyor, oraya dokununca üst oktavda nota yazılıyor'):
        r0=await J(pg,R); g=await J(pg,"['vU','vD'].map(i=>{const b=document.getElementById(i).getBoundingClientRect(),k=document.getElementById('roll').getBoundingClientRect(),e=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return[b.width>=40&&b.height>=32,b.top>=k.top-1&&b.bottom<=k.bottom+1,e&&e.id===i]})"); need(g==[[True]*3]*2,g)
        await pg.click('#vU'); await pg.wait_for_timeout(150); r1=await J(pg,R); need(r1[0]==r0[0]+12 or r1[-1]==r0[-1]+12,(r0,r1)); need(await J(pg,MEL)==mel0,'notalar oynadı'); need(len(r1)>=8 and '▼' in await pg.locator('#vD').text_content() and await pg.locator('#vD').text_content()!='▼',await pg.locator('#vD').text_content())
        x,y=await cell(pg,0,27); await pg.mouse.click(x,y); await pg.wait_for_timeout(120); m=await J(pg,"__md.song.parts.A.mel.map(e=>e[2])"); need(max(m)==r1[0] and len(m)==11,(m,r1[0])); await shot(pg,tag+'ust_oktav')
        await pg.click('#bUndo'); need(await J(pg,MEL)==mel0); await pg.click('#vD'); await pg.wait_for_timeout(120); need((await J(pg,R))[-1]==r0[-1],'▼ geri dönmedi')
    async with chk('D5',pfx+'Nota adları sürüklenince alan parmağı izliyor; dokununca yalnız ses veriyor'):
        r0=await J(pg,R); x,y=await cell(pg,2,0); x=(await pg.locator('#roll').bounding_box())['x']+20; rh=await J(pg,'__md.G.rh')
        await pg.mouse.move(x,y); await pg.mouse.down(); seen=[]
        for k in range(1,11): await pg.mouse.move(x,y+rh*k/2); await pg.wait_for_timeout(25); seen.append((await J(pg,R))[-1])
        await pg.mouse.up(); await pg.wait_for_timeout(120); r1=await J(pg,R); up=await J(pg,'__md.T.scStep(__md.song,%d,5)'%r0[-1]); need(r1[-1]==up and seen==sorted(seen) and len(set(seen))>=4,(r0[-1],r1[-1],up,seen)); need(await J(pg,MEL)==mel0,'sürükleme nota değiştirdi')
        await pg.mouse.click(x,y); await pg.wait_for_timeout(120); need(await J(pg,R)==r1 and await J(pg,MEL)==mel0,'dokunma alanı oynattı')
    async with chk('D5',pfx+'C8’e kadar çıkılıyor, orada da ses var; tuşlar görünen oktava geliyor'):
        for k in range(6): await pg.click('#vU'); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(120); r=await J(pg,R); need(105<=r[0]<=108,r); po=await J(pg,"[...document.querySelectorAll('#keys [data-m]')].map(b=>+b.dataset.m)"); need(po[0]>=r[-1]-12 and max(po)<=108 and po[0]>=84,(po,r)); lab=await pg.locator('#keys .r').first.text_content(); need(lab.strip()[-1].isdigit(),lab)
        z=await J(pg,"(async()=>{const o=[];for(const ms of['piano','vibe'])for(const n of[96,102,108]){const b=await __md.S.render([{t:0,l:12,k:'m',n,v:.75}],12,120,ms,'piano',.5),d=b.getChannelData(0);let p=0;for(let i=0;i<d.length;i++)p=Math.max(p,Math.abs(d[i]));o.push([ms,n,+p.toFixed(3)])}return o})()"); need(all(a[2]>.02 for a in z),z)
        for k in range(12): await pg.click('#vD'); await pg.wait_for_timeout(25)
        await pg.wait_for_timeout(120); r=await J(pg,R); need(36<=r[-1]<=39,r)
    async with chk('D5',pfx+'Başka bölüme ya da katmana geçince alan yine bütün notaları gösteriyor'):
        await pg.click('[data-t=b]'); await pg.wait_for_timeout(150); need(await J(pg,'__md.view')==None and not await J(pg,"document.getElementById('vU').hidden")); await pg.click('[data-t=d]'); await pg.wait_for_timeout(150); need(await J(pg,"document.getElementById('vU').hidden")); await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(250); await pg.click(".li[data-id='ptestbars'] button"); await pg.wait_for_timeout(300); await pg.click('[data-t=m]'); await pg.wait_for_timeout(200); need(await J(pg,'__md.view')==None and await J(pg,"(()=>{const R=__md.G.R.map(r=>r.m);return __md.song.parts.A.mel.every(e=>R.includes(e[2]))})()"))
    POS="(async()=>{const o=[],t=performance.now();while(performance.now()-t<%d){const p=__md.S.pos();if(p!==null)o.push(p);await new Promise(r=>setTimeout(r,15))}return[Math.min(...o),Math.max(...o),o.filter((p,i)=>i&&p<o[i-1]-20).length,"+BN+".map((c,i)=>c.classList.contains('lp')?i:-1).filter(i=>i>=0)]})()"
    async with chk('D12',pfx+'Ölçü döngüsü: iki ölçüye dokununca yalnız onlar dönüyor, dönüş kaymasız'):
        g=await J(pg,"(()=>{const b=document.getElementById('lpB').getBoundingClientRect(),s=document.getElementById('bn').getBoundingClientRect();return[b.width>=40,b.height>=34,b.right<=s.left,s.right<=innerWidth]})()"); need(g==[True]*4,g)
        await pg.click('#lpB'); need(await J(pg,"document.getElementById('bn').classList.contains('pk')")); x,y=await bn_xy(pg,2); await pg.mouse.click(x,y); x,y=await bn_xy(pg,3); await pg.mouse.click(x,y); await pg.wait_for_timeout(150)
        need(await J(pg,'__md.loop')=={'a':2,'b':4} and await J(pg,"document.getElementById('lpB').getAttribute('aria-pressed')")=='true',await J(pg,'__md.loop')); await shot(pg,tag+'dongu')
        await J(pg,"window.__st.length=0"); await pg.click('#bPlay'); await pg.wait_for_timeout(120); r=await J(pg,POS%14500); need(r[0]>=95.9 and r[1]<192.1 and r[2]>=2 and r[3]==[2,3],r)
        st=await J(pg,'window.__st'); bpm=await J(pg,'__md.song.bpm'); L=96*60/bpm/12; st=sorted(st); need(len(st)>=5,st); d=[st[i+2]-st[i] for i in range(len(st)-2)]; need(all(abs(q-L)<.001 for q in d),(L,d)); need(abs((st[1]-st[0])-54*60/bpm/12)<.001,(st[:3]))
    async with chk('D12',pfx+'Çalarken şeridi sürükleyip başka ölçüler seçiliyor: çalma durmuyor, vuruş kaymıyor'):
        await J(pg,"window.__p0=__md.S.P"); ph=await J(pg,"(()=>{const P=__md.S.P;return((__md.S.ctx.currentTime-P.t0)/P.sp%48+48)%48-__md.S.ctx.currentTime/P.sp%48})()")
        await pg.click('#lpB'); need(await J(pg,'__md.loop')==None); await pg.click('#lpB'); x0,y=await bn_xy(pg,5); x1,_=await bn_xy(pg,8); await pg.mouse.move(x0,y); await pg.mouse.down()
        for k in range(1,9): await pg.mouse.move(x0+(x1-x0)*k/8,y)
        await pg.mouse.up(); await pg.wait_for_timeout(120); need(await J(pg,'__md.loop')=={'a':5,'b':9},await J(pg,'__md.loop')); r=await J(pg,"[__md.S.playing,__md.S.P===window.__p0]"); need(r==[True,True],r)
        ph2=await J(pg,"(()=>{const P=__md.S.P;return((__md.S.ctx.currentTime-P.t0)/P.sp%48+48)%48-__md.S.ctx.currentTime/P.sp%48})()"); dd=(ph2-ph)%48; need(min(dd,48-dd)<.05,(ph,ph2)); r=await J(pg,POS%2500); need(r[0]>=239.9 and r[1]<432.1 and r[3]==[5,6,7,8],r); need(await J(pg,'__md.ui.bar<=8&&__md.ui.bar+__md.G.vis>5'),'görüntü döngüde değil')
        await pg.click('#lpB'); await pg.wait_for_timeout(100); need(await J(pg,'[__md.loop,__md.S.playing]')==[None,True]); await pg.click('#bPlay')
    async with chk('D12',pfx+'Tek ölçü döngüsü; “Çalarken yaz” döngünün içine yazıyor'):
        await pg.click('#lpB'); x,y=await bn_xy(pg,4); await pg.mouse.click(x,y); await pg.wait_for_timeout(350); await pg.mouse.click(x,y); await pg.wait_for_timeout(120); need(await J(pg,'__md.loop')=={'a':4,'b':5}); m0=await J(pg,"__md.song.parts.A.mel.length")
        await pg.click('#bRec'); await pg.wait_for_function('__md.S.pos()>200&&__md.S.pos()<215',timeout=12000,polling=15); await pg.evaluate("(()=>{const b=document.querySelector('#keys [data-m]');b.setPointerCapture=()=>{};b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:1}));setTimeout(()=>b.onpointerup(),160)})()"); await pg.wait_for_timeout(450); await pg.click('#bRec'); await pg.wait_for_timeout(150)
        n=await J(pg,"__md.song.parts.A.mel.filter(e=>e[0]>=192&&e[0]<240)"); need(len(n)==1 and n[0][0]+n[0][1]<=240 and await J(pg,"__md.song.parts.A.mel.length")==m0+1,(n,m0)); await pg.click('#bUndo'); need(await J(pg,MEL)==mel0)
    async with chk('D12',pfx+'Döngü akor ekranında sürüyor ve şeritte görünüyor; Trafik parçanın tamamını çalıyor'):
        await pg.click('[data-t=c]'); await pg.wait_for_timeout(200); need(await J(pg,"[document.getElementById('bn').hidden,__md.loop&&__md.loop.a,"+BN+".length]")==[False,4,11]); x,y=await bn_xy(pg,7); await pg.mouse.click(x,y); await pg.wait_for_timeout(150); need(await J(pg,"[__md.ui.slot,"+BN+".findIndex(c=>c.classList.contains('on'))]")==[14,7]); g=await J(pg,"(()=>{const c=document.getElementById('dom').querySelector('[data-i=\"14\"]').getBoundingClientRect(),k=document.getElementById('dom').getBoundingClientRect();return c.top>=k.top-1&&c.bottom<=k.bottom+1})()"); need(g,'seçilen ölçü görünmüyor'); await shot(pg,tag+'dongu_akor')
        await pg.click('[data-t=t]'); await pg.wait_for_timeout(150); await pg.click('#bPlay'); await pg.wait_for_timeout(500); r=await J(pg,"[document.getElementById('bnr').hidden,__md.loop,__md.S.pos()<60,__md.S.P.len]"); await pg.click('#bPlay'); need(r==[True,None,True,528],r); await pg.click('[data-t=m]'); await pg.wait_for_timeout(150); need(await J(pg,'__md.loop')=={'a':4,'b':5}); await pg.click('#lpB')
    if not wide:
        async with chk('D21',pfx+'Üst çubuktaki düğmelerin yazısı sığıyor'):
            for w in (393,360):
                await pg.set_viewport_size({'width':w,'height':740}); await pg.wait_for_timeout(150); g=await J(pg,"[...document.querySelectorAll('#top button:not([hidden])')].filter(b=>b.id!=='bSongs'&&b.offsetWidth).map(b=>[b.id,b.scrollWidth<=b.clientWidth+1,b.getBoundingClientRect().right<=innerWidth])"); need(all(a[1] and a[2] for a in g) and len(g)>=4,(w,g))
            await pg.set_viewport_size({'width':390,'height':740})
# ---- yakınlaştırma ve kesintisiz kaydırma ----
ZV="[__md.G.vis,__md.ui.bar,__md.ui.bar+__md.G.vis]"
async def zoom_checks(pg,J,need,chk,shot,pfx,wide=False,cdp=None):
    await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(250); await pg.click(".li[data-id='ptestbars'] button"); await pg.wait_for_timeout(400); tag='d_' if wide else 'w_' if pfx else 'p_'
    MEL='JSON.stringify(__md.song.parts.A.mel)'; mel0=await J(pg,MEL); W=lambda ms=140: pg.wait_for_timeout(ms); wk='WebKit' in pfx
    async def zb(i): await J(pg,f"document.getElementById('{i}').click()"); await W()
    async def cl(r,tk): return await cell(pg,r,tk)
    async with chk('D5',pfx+'Yakınlaştırma düğmeleri: ölçüler büyüyüp küçülüyor, yarım ölçüden bölümün tamamına; notalar değişmiyor, seçim saklanıyor'):
        g=await J(pg,"['zO','zI'].map(i=>{const b=document.getElementById(i).getBoundingClientRect();return b.width>=40&&b.height>=34})"); need(g==[True,True],g); v0,_,_=await J(pg,ZV); tw0=await J(pg,'__md.G.tw'); seen=[v0]
        for k in range(8):
            if await J(pg,"document.getElementById('zI').disabled"): break
            await zb('zI'); seen.append((await J(pg,ZV))[0])
        need(seen==sorted(seen,reverse=True) and len(set(seen))==len(seen) and seen[-1]==.5 and await J(pg,'__md.G.tw')>tw0*1.9,seen); need(await J(pg,'__md.G.tw*6')>=(150 if wide else 80),'yarım ölçüde sekizlik dar'); await shot(pg,tag+'yakin')
        out=[]
        for k in range(12):
            if await J(pg,"document.getElementById('zO').disabled"): break
            await zb('zO'); out.append((await J(pg,ZV))[0])
        need(out==sorted(out) and out[-1]==11 and await J(pg,BN+".every(c=>c.classList.contains('on'))") and not await J(pg,"!!document.getElementById('pR')"),out); await shot(pg,tag+'uzak'); await W(400); need(await J(pg,"JSON.parse(localStorage.getItem('md.ui')).zm")==11 and await J(pg,MEL)==mel0)
    async with chk('D5',pfx+'4. ölçüye dokununca 4–5 birlikte görünüyor; 4’ün sonundan başlayan nota 5’e uzuyor, ekran yerinden oynamıyor'):
        await J(pg,"(()=>{__md.ui.zm=2;__md.ui.bar=0})()"); await zb('zI'); await zb('zO'); need((await J(pg,ZV))[0]==2,await J(pg,ZV)); x,y=await bn_xy(pg,3); await pg.mouse.click(x,y); await W(); z=await J(pg,ZV); need(z==[2,3,5],z)
        a=await cl(1,3*48+45); b=await cl(1,4*48+15); await pg.mouse.move(*a); await pg.mouse.down()
        for k in range(1,9): await pg.mouse.move(a[0]+(b[0]-a[0])*k/8,a[1])
        await pg.mouse.up(); await W(); n=await J(pg,"__md.song.parts.A.mel.filter(e=>e[0]===186)"); need(len(n)==1 and n[0][1]==24,n); need(await J(pg,ZV)==[2,3,5],'ekran oynadı'); await shot(pg,tag+'olcu_4_5'); await pg.click('#bUndo'); need(await J(pg,MEL)==mel0)
    async with chk('D5',pfx+'Nota kenara sürüklenip tutulunca görüntü kayıyor, nota ölçü çizgisini aşıyor'):
        await pg.keyboard.press('Home'); x,y=await bn_xy(pg,2); await pg.mouse.click(x,y); await W(); need(await J(pg,ZV)==[2,2,4],await J(pg,ZV)); a=await cl(2,3*48+33); await pg.mouse.move(*a); await pg.mouse.down(); bx=await pg.locator('#roll').bounding_box(); ex=bx['x']+bx['width']-4
        for k in range(1,6): await pg.mouse.move(a[0]+(ex-a[0])*k/5,a[1])
        await W(150); need((await J(pg,ZV))[1]==2,'hemen kaymamalı'); await pg.wait_for_function('__md.ui.bar>2.6',timeout=6000); m=await J(pg,ZV); await pg.mouse.up(); await W(); e=await J(pg,ZV); await W(300); need(abs((await J(pg,ZV))[1]-e[1])<1e-6,'parmak kalkınca da kayıyor')
        n=await J(pg,"__md.song.parts.A.mel.filter(e=>e[0]===174)"); need(len(n)==1 and n[0][0]+n[0][1]>=192+24 and n[0][0]+n[0][1]<=(e[2]+.2)*48,(n,m,e)); await pg.click('#bUndo'); need(await J(pg,MEL)==mel0)
    async with chk('D5',pfx+'İki parmakla yakınlaştırma: parmakların arası yerinde kalıyor, nota yazılmıyor'):
        x,y=await bn_xy(pg,2); await pg.keyboard.press('Home'); await J(pg,"__md.ui.zm=4"); await pg.mouse.click(x,y); await W(200); b=await pg.locator('#roll').bounding_box(); cy=b['y']+b['height']*.45; g=await J(pg,'[__md.G.gut,__md.G.w]'); cx=b['x']+g[0]+(g[1]-g[0])*.5; at="__md.G.x0+(%s-__md.G.gut)/__md.G.tw"%(cx-b['x']); await zb('zO'); await zb('zI'); need((await J(pg,ZV))[0]==4,await J(pg,ZV)); t0=await J(pg,at)
        async def two(d0,d1,sh=0):
            P=lambda d,s: [(cx-d+s,cy),(cx+d+s,cy)]
            if cdp:
                q=lambda ps:[{'x':p[0],'y':p[1],'id':i+1} for i,p in enumerate(ps)]
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':q(P(d0,0)[:1])}); await W(30); await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':q(P(d0,0))})
                for k in range(1,11): await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':q(P(d0+(d1-d0)*k/10,sh*k/10))}); await W(12)
                await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':q(P(d1,sh)[:1])}); await W(20); await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            else: await pg.evaluate("([cx,cy,d0,d1,sh])=>{const c=document.getElementById('roll'),o=c.setPointerCapture;c.setPointerCapture=()=>{};const E=(t,i,x)=>c.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:900+i,pointerType:'touch',isPrimary:i===0,clientX:x,clientY:cy,button:t==='pointermove'?-1:0}));E('pointerdown',0,cx-d0);E('pointerdown',1,cx+d0);for(let k=1;k<=10;k++){const d=d0+(d1-d0)*k/10,s=sh*k/10;E('pointermove',0,cx-d+s);E('pointermove',1,cx+d+s)}E('pointerup',1,cx+d1+sh);E('pointermove',0,cx-d1+sh+40);E('pointerup',0,cx-d1+sh);c.setPointerCapture=o}",[cx,cy,d0,d1,sh])
            await W()
        await two(35,70); z=await J(pg,ZV); t1=await J(pg,at); need(abs(z[0]-2)<.12 and abs(t1-t0)<3,(z,t0,t1)); need(await J(pg,MEL)==mel0 and await pg.locator('#bUndo').is_disabled(),'iki parmak nota yazdı')
        await two(70,35); z=await J(pg,ZV); need(abs(z[0]-4)<.25 and await J(pg,MEL)==mel0,z); p0=z[1]; await two(50,50,-110 if wide else -60); z=await J(pg,ZV); need(z[1]>p0+.3 and abs(z[0]-4)<.3 and await J(pg,MEL)==mel0,('iki parmakla kaydırma',p0,z))
        r=await cl(0,z[1]*48+8); await pg.mouse.click(*r); await W(); need(len(await J(pg,'__md.song.parts.A.mel'))==11,'sonra tek dokunuş nota yazmalı'); await pg.click('#bUndo'); need(await J(pg,MEL)==mel0)
    if not wk:
        async with chk('D5',pfx+'İzleme dörtgeni ve klavye: açıp kapama imlecin altını tutuyor, yana kaydırma kesintisiz, − ve + çalışıyor'):
            await pg.keyboard.press('Home'); await J(pg,"__md.ui.zm=4"); x,y=await bn_xy(pg,2); await pg.mouse.click(x,y); await zb('zO'); await zb('zI'); b=await pg.locator('#roll').bounding_box(); g=await J(pg,'[__md.G.gut,__md.G.w]'); mx=b['x']+g[0]+(g[1]-g[0])*.6; at="__md.G.x0+(%s-__md.G.gut)/__md.G.tw"%(mx-b['x']); await pg.mouse.move(mx,b['y']+b['height']*.4); t0=await J(pg,at); v0=(await J(pg,ZV))[0]
            await pg.keyboard.down('Control')
            for k in range(6): await pg.mouse.wheel(0,-10)
            await pg.keyboard.up('Control'); await W(); z=await J(pg,ZV); t1=await J(pg,at); need(z[0]<v0*.75 and abs(t1-t0)<1.5 and await J(pg,'devicePixelRatio')==(1 if wide else 2),(v0,z,t0,t1))
            p=z[1]; await pg.mouse.wheel(90,0); await W(); z2=await J(pg,ZV); tw=await J(pg,'__md.G.tw*48'); dx=90/(1 if wide else 2); need(abs(z2[1]-p-dx/tw)<.02 and abs(z2[0]-z[0])<1e-6,(p,z2,dx/tw)); await pg.mouse.wheel(-4000,0); await W(); need((await J(pg,ZV))[1]==0)
            await pg.keyboard.press('-'); a=(await J(pg,ZV))[0]; await pg.keyboard.press('-'); b_=(await J(pg,ZV))[0]; await pg.keyboard.press('+'); c_=(await J(pg,ZV))[0]; need(a<b_ and c_==a,(z2[0],a,b_,c_)); need(await J(pg,MEL)==mel0)
    async with chk('D5',pfx+'Çalarken notaya dokununca ekran çalışılan yerde kalıyor'):
        await pg.keyboard.press('Home'); await J(pg,"(()=>{__md.ui.zm=2;__md.ui.bar=0;__md.song.bpm=240})()"); await zb('zI'); await zb('zO'); await pg.click('#bPlay'); await W(250); a=await cl(0,20); await pg.mouse.click(*a); await pg.wait_for_function('__md.S.pos()>110',timeout=8000,polling=20); z=await J(pg,ZV); need(z==[2,0,2],z); await pg.click('#bPlay'); await pg.click('#bPlay'); await pg.wait_for_function('__md.S.pos()>104',timeout=8000,polling=20); z=await J(pg,ZV); await pg.click('#bPlay'); need(z==[2,2,4],('yeniden çalınca izlemeli',z)); await pg.click('#bUndo'); await J(pg,"__md.song.bpm=76"); need(await J(pg,MEL)==mel0)
    if not wide:
        async with chk('D5',pfx+'Bölümün tamamı küçücük görünürken dokunmak nota yazmıyor, oraya yaklaşıyor'):
            for k in range(9):
                if await J(pg,"document.getElementById('zO').disabled"): break
                await zb('zO')
            need((await J(pg,ZV))[0]==11); x,y=await cl(3,7*48+20); await pg.touchscreen.tap(x,y); await W(200); z=await J(pg,ZV); need(z[0]==2 and z[1]<=7.4<z[2] and await J(pg,MEL)==mel0,z)
            await J(pg,"delete __md.ui.zm")
async def clen_checks(pg,J,need,chk,shot,pfx):
    tag='w_' if pfx else 'p_'
    async with chk('D9',pfx+'Akor uzunluğu ekrandan seçiliyor: tek akora ya da hepsine; çalarken de değişiyor, geri alınıyor'):
        await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(250); await pg.click(".li[data-id='ptestbars'] button"); await pg.wait_for_timeout(300); await pg.click('[data-t=c]'); await pg.wait_for_timeout(200)
        need(await pg.locator('#bLen').count()==0,'akor yokken uzunluk düğmesi olmamalı'); await pg.click('#keys button >> nth=0'); await pg.wait_for_timeout(150); await pg.click('[data-i="8"]'); await pg.wait_for_timeout(100); await pg.click('#keys button >> nth=2'); await pg.wait_for_timeout(150)
        need(await J(pg,"[...document.querySelectorAll('.vb')].every(b=>!b.offsetWidth)"),'▲ ▼ akor ekranında görünmemeli'); need('1 ölçü' in await pg.locator('#bLen').text_content())
        hits="(()=>[...new Set(__md.T.comp(__md.song,__md.song.parts.A).map(e=>e[0]/48))].sort((a,b)=>a-b))()"; h0=await J(pg,hits); need(h0==list(range(11)),h0)
        await pg.click('#bLen'); await pg.wait_for_timeout(200); g=await J(pg,"[...document.querySelectorAll('#dlg [data-c]')].map(b=>{const r=b.getBoundingClientRect();return r.height>=40&&r.left>=0&&r.right<=innerWidth})"); need(len(g)==12 and all(g),g); await shot(pg,tag+'akor_uzunlugu'); await pg.click('#dlg [data-w="a"] [data-c="2"]'); await pg.wait_for_timeout(150); h=await J(pg,hits); need(h==[0,2,4,6,8,10],h); need('2 ölçü' in await pg.locator('#bLen').text_content())
        await pg.click('#bPlay'); await pg.wait_for_timeout(300); await pg.click('#bLen'); await pg.wait_for_timeout(150); await pg.click('#dlg [data-w="1"] [data-c="q"]'); await pg.wait_for_timeout(150); h=await J(pg,hits); need(h[:3]==[0,2,4] and h[2:7]==[4,4.25,4.5,4.75,5] and len(h)==2+28,h); need(await J(pg,'__md.S.playing'),'çalma durdu'); await pg.click('#bPlay')
        await pg.click('[data-i="0"]'); await pg.wait_for_timeout(100); need('2 ölçü' in await pg.locator('#bLen').text_content()); await pg.click('#bUndo'); await pg.click('#bUndo'); await pg.wait_for_timeout(100); need(await J(pg,hits)==h0,'geri alınmadı')
        for k in range(2): await pg.click('#bUndo')
        await pg.click('[data-t=m]')
def rec(cap,name,ok,note=''): RES.append(dict(cap=cap,name=name,st='ok' if ok else 'fail',note=str(note)[:300])); print(('  ok   ' if ok else '  FAIL ')+cap+' '+name+(' :: '+str(note)[:200] if note and not ok else ''))
class chk:
    def __init__(s,cap,name): s.cap,s.name=cap,name
    async def __aenter__(s): return s
    async def __aexit__(s,t,e,tb):
        rec(s.cap,s.name,e is None,e or ''); return True
def need(c,m=''):
    if not c: raise AssertionError(m or 'beklenen olmadı')
def synth(mel,path,sr=48000,seed=1):
    rng=np.random.default_rng(seed); y=[]; ph=0
    for m,d in mel:
        n=int(sr*d); t=np.arange(n)/sr
        if not m: y.append(np.zeros(n)); continue
        mm=m+rng.normal(0,.12)+.22*np.sin(2*np.pi*5.5*t)-.8*np.exp(-t/.04); f=440*2**((mm-69)/12); p=ph+2*np.pi*np.cumsum(f)/sr; ph=p[-1]
        y.append(sum(np.sin(k*p)/k**1.5 for k in range(1,7))*np.minimum(1,t/.05)*np.minimum(1,(t[-1]-t)/.06)*.2)
    y=np.concatenate([np.zeros(int(sr*.25))]+y+[np.zeros(int(sr*.4))]); y+=rng.normal(0,.003,len(y))
    w=wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes()); w.close()
# ---------- parçaya bakış, akış, geçişler, sakin ekran ----------
def _flow():
    f=[74,79,76,78]; g=[72,79,76,74]; mel=[[i*24+k*6,6,m] for i in range(8) for k,m in enumerate(f if i<4 else g)]
    P=lambda **k:{**{'bars':4,'mel':mel,'bass':[[0,12,43],[48,12,36]],'bm':'own','ch':['Gmaj7','','Cmaj7','','Em7','','D',''],'cm':'long','cv':'','cl':'','cx':{},'dr':[]},**k}
    return {'v':1,'id':'pakis','name':'Akış','bpm':150,'num':4,'den':4,'root':7,'scale':'major','swing':0,'ms':'piano','cs':'piano','parts':{'A':P(),'B':P(mel=[[0,12,74],[30,6,76],[48,24,79],[96,24,78],[144,36,74]])},'form':[{'p':'A','n':1,'on':'mb','x':''},{'p':'B','n':1,'on':'mb','x':''}],'vol':{'m':1,'c':.8,'b':.9,'d':.9},'skip':['dr'],'updated':1}
SEEDF="try{if(!sessionStorage.getItem('sf')){sessionStorage.setItem('sf','1');localStorage.setItem('md.inst','1');localStorage.setItem('md.songs',JSON.stringify({pakis:%s}))}}catch(e){}\n"%json.dumps(_flow())
# “Claude’a götür” penceresinden uygulamanın kendi önerilerine
async def panel(pg):
    await pg.click('#gAi'); await pg.wait_for_timeout(200)
    if await pg.locator('#gtL').count(): await pg.click('#gtL'); await pg.wait_for_timeout(300)
async def use_checks(pg,J,need,chk,shot,pfx,wide=False,ai=True):
    await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(250); await pg.click(".li[data-id='pakis'] button"); await pg.wait_for_timeout(400); tag='g_' if wide else 'w_' if pfx else 'p_'
    R="__md.G.R.map(r=>r.m)"; VIS="(id=>{const e=document.getElementById(id),r=e.getBoundingClientRect();return!e.hidden&&r.height>0})"; TOAST="document.getElementById('toast').textContent"
    async with chk('D5',pfx+'Nota alanı yazılan notaların çevresinde; bölüm değişince ve nota koyunca satırlar yerinden oynamıyor'):
        r0=await J(pg,R); need(r0[0]>=79 and r0[-1]<=72 and r0[0]-r0[-1]<=22,r0); await pg.click('[data-p=B]'); await pg.wait_for_timeout(200); r1=await J(pg,R); need(r1==r0,(r0,r1))
        b=await pg.locator('#roll').bounding_box(); g=await J(pg,'[__md.G.gut,__md.G.top,__md.G.rh,__md.G.tw]'); n=await J(pg,'__md.song.parts.B.mel.length'); await pg.mouse.click(b['x']+g[0]+g[3]*21,b['y']+g[1]+g[2]*.5); await pg.wait_for_timeout(150); need(await J(pg,'__md.song.parts.B.mel.length')==n+1 and await J(pg,R)==r0,'en üst satıra nota koyunca alan kaydı'); await pg.click('#bUndo'); await pg.click('[data-p=A]'); await pg.wait_for_timeout(150)
    async with chk('D4',pfx+'Tuşlar melodinin olduğu oktavda açılıyor'):
        k=await J(pg,"[...document.querySelectorAll('#keys [data-m]')].map(b=>+b.dataset.m)"); need(k[0]<=76<=k[-1],k)
    async with chk('D13',pfx+'Yapacak bir şey kalmayınca ipucu çubuğu kayboluyor; istenirse hepsi kapanıyor'):
        a=await J(pg,"[document.getElementById('guide').hidden,document.getElementById('gT').textContent]"); need(not a[0],a) # iki bölüm, trafik kısa: hâlâ bir adım var
        await pg.click('#gSkip'); await pg.wait_for_timeout(150); need(await J(pg,"document.getElementById('guide').hidden&&document.getElementById('guide').getBoundingClientRect().height===0"),'çubuk hâlâ duruyor: '+await pg.locator('#gT').text_content()); await shot(pg,tag+'sakin')
        await pg.click('#bUndo'); await pg.wait_for_timeout(100); need(not await J(pg,"document.getElementById('guide').hidden"),'geri alınca gelmedi'); await pg.click('#bSongs'); await pg.click('#tipB'); await pg.wait_for_timeout(100); need('kapalı' in await pg.locator('#tipB').text_content() and await J(pg,"document.getElementById('guide').hidden")); await pg.keyboard.press('Escape'); await pg.click('#bSongs'); await pg.click('#tipB'); need('açık' in await pg.locator('#tipB').text_content()); await pg.keyboard.press('Escape'); await pg.click('#gSkip')
    async with chk('D12',pfx+'Ölçü menüsünden “Buradan çal” o ölçüden başlıyor, bölüm sonunda başa dönüyor'):
        b=await pg.locator('#roll').bounding_box(); v=await J(pg,'[__md.ui.bar,__md.G.vis,__md.G.gut,__md.G.tw]'); t=v[0]+v[1]-1; await pg.mouse.click(b['x']+v[2]+v[3]*48*(v[1]-1)+10,b['y']+10); await pg.wait_for_selector('#mG'); ps=await first_pos(pg,lambda:pg.click('#mG')); need(t*48-1<=ps<t*48+24 and await J(pg,'__md.S.playing'),(t,ps)); await pg.click('#bPlay')
    if wide:
        async with chk('D12',pfx+'⇧ Boşluk görünen ölçüden çalıyor, Boşluk durduruyor'):
            await pg.keyboard.press('2'); await pg.wait_for_timeout(100); await pg.click('#dom [data-i="4"]'); await pg.keyboard.press('Shift+Space'); await pg.wait_for_timeout(250); ps=await J(pg,'__md.S.pos()'); need(ps is not None and 95<=ps<140,ps); await pg.keyboard.press('Space'); need(not await J(pg,'__md.S.playing')); await pg.keyboard.press('1'); await pg.wait_for_timeout(100)
    async with chk('D11',pfx+'Tempo 320’ye kadar çıkıyor; 220 üstünde Mırıldan yavaşlatmayı söylüyor'):
        b0=await J(pg,'__md.song.bpm'); await pg.click('#bKey'); await J(pg,"(()=>{const k=document.getElementById('kT');k.value=300;k.dispatchEvent(new Event('input',{bubbles:true}));k.dispatchEvent(new Event('change',{bubbles:true}))})()"); await pg.keyboard.press('Escape'); need(await J(pg,'__md.song.bpm')==300,await J(pg,'__md.song.bpm')); await pg.click('#tHum') if await pg.locator('#tHum').count() else await pg.locator('button',has_text='Mırıldan').first.click(); await pg.wait_for_selector('#hSlow',state='visible',timeout=3000); await pg.keyboard.press('Escape'); await pg.click('#bUndo'); need(await J(pg,'__md.song.bpm')==b0,await J(pg,'__md.song.bpm'))
    async with chk('D12',pfx+'Döngüdeki ölçüler birlikte kopyalanıp başka yere yapışıyor'):
        await pg.click('#lpB'); x0,y0=await bn_xy(pg,0); x1,y1=await bn_xy(pg,1); await pg.mouse.click(x0,y0); await pg.wait_for_timeout(60); await pg.mouse.click(x1,y1); await pg.wait_for_timeout(200)
        b=await pg.locator('#roll').bounding_box(); v=await J(pg,'[__md.G.gut,__md.G.tw]'); await pg.mouse.click(b['x']+v[0]+10,b['y']+10); await pg.wait_for_selector('#mL'); await pg.click('#mL'); await pg.click('#lpB'); await pg.wait_for_timeout(100)
        await J(pg,"(()=>{__md.ui.bar=2})()"); await pg.click('[data-t=c]'); await pg.click('[data-t=m]'); x2,y2=await bn_xy(pg,2); await pg.mouse.click(x2,y2); await pg.wait_for_timeout(150); o=await J(pg,'__md.ui.bar'); await pg.mouse.click(b['x']+v[0]+(await J(pg,'__md.G.tw'))*48*(2-o)+10,b['y']+10); await pg.wait_for_selector('#mP'); need('2 ölçüyü' in await pg.locator('#mP').text_content(),await pg.locator('#mP').text_content()); await pg.click('#mP'); await pg.wait_for_timeout(120)
        need(await J(pg,"(()=>{const m=__md.song.parts.A.mel,f=(a,b)=>JSON.stringify(m.filter(e=>e[0]>=a&&e[0]<b).map(e=>[e[0]-a,e[1],e[2]]));return m.length===32&&f(0,96)===f(96,192)})()"),'kopya aynı değil'); await pg.click('#bUndo')
    async with chk('D15',pfx+'Trafik’te hiç çalmayan katman söyleniyor; tek dokunuşla her blokta açılıyor'):
        await pg.click('[data-t=t]'); await pg.wait_for_timeout(200); t=await pg.locator('.nb').text_content(); need('Akor' in t and await pg.locator('.nb').count()==1,t); await shot(pg,tag+'kapali_katman'); await pg.click('.nb [data-on]'); await pg.wait_for_timeout(150); v=await J(pg,"[__md.song.form.map(f=>f.on),document.querySelectorAll('.nb').length]"); need(v==[['mcb','mcb'],0],v)
        await pg.click('#bUndo'); await pg.wait_for_timeout(120); await pg.click('.nb [data-ok]'); await pg.wait_for_timeout(120); v=await J(pg,"[__md.song.form.map(f=>f.on),document.querySelectorAll('.nb').length]"); need(v==[['mb','mb'],0],v)
    async with chk('D15',pfx+'“Geçişi dinle” önceki bölümün son iki ölçüsünden giriyor'):
        need(await pg.locator('.blk [data-a=tr]').count()==1); await pg.click('.blk [data-a=tr]'); await pg.wait_for_timeout(250); ps=await J(pg,'__md.S.pos()'); need(95<=ps<140,ps); need(await J(pg,"document.querySelectorAll('.blk')[0].classList.contains('now')")); await pg.click('#bPlay')
    async with chk('D15',pfx+'Sekiz bölüm açılabiliyor, hepsi seçilebiliyor'):
        n0=await J(pg,'JSON.stringify(__md.song)'); await pg.click('[data-t=m]')
        for x in 'CDEFGH': await pg.click('[data-p="+"]'); await pg.click('#pC'); await pg.wait_for_timeout(60)
        v=await J(pg,"[Object.keys(__md.song.parts).join(''),document.querySelectorAll('[data-p=\"+\"]').length,__md.song.form.length]"); need(v==['ABCDEFGH',1,8],v); await pg.click('[data-p="+"]'); need(await J(pg,"[document.querySelectorAll('[data-ty=n]').length,document.querySelectorAll('[data-rp]').length]")==[0,8],'dokuzuncu harf öneriliyor'); await pg.keyboard.press('Escape'); await pg.click('[data-p=H]'); need(await J(pg,"__md.ui.part")=='H'); await shot(pg,tag+'sekiz_bolum')
        for i in range(6): await pg.click('#bUndo')
        await pg.click('[data-p=A]'); need(await J(pg,"Object.keys(__md.song.parts).join('')")=='AB')
    async with chk('D14',pfx+'“Parçama bak” Claude olmadan bulguları sayıyor; dokununca o ölçüye gidiyor'):
        await J(pg,"(()=>{__md.song.parts.B.mel=__md.song.parts.B.mel.filter(e=>e[0]<96)})()"); await panel(pg); await pg.locator('#qs button',has_text='Parçama bak').click(); await pg.wait_for_timeout(200)
        T=await J(pg,"[...document.querySelectorAll('.pt')].map(e=>e.textContent)"); need(any('B, 3. ölçü' in x and '3–4' in x for x in T),T); await shot(pg,tag+'parcama_bak'); await pg.locator('.pt',has_text='B, 3. ölçü').last.click(); await pg.wait_for_timeout(350); v=await J(pg,"[__md.ui.part,__md.ui.l,__md.ui.bar<=2&&__md.ui.bar+__md.G.vis>2,document.getElementById('ai').classList.contains('open')]"); need(v==['B','m',True,False],v)
        z=await J(pg,"[...document.querySelectorAll('.pt')].map(e=>[e.getBoundingClientRect().height,e.scrollHeight-e.clientHeight])"); need(min(a for a,_ in z)>=44,z)
    async with chk('D22',pfx+'Kopyala ve yapıştır: parça panodan tek hareketle geliyor, yazı alanına dokunmuyor'):
        j=await J(pg,"(()=>{const d=new DataTransfer(),e=new ClipboardEvent('copy',{clipboardData:d,bubbles:true,cancelable:true});document.body.dispatchEvent(e);return d.getData('text/plain')})()"); o=json.loads(j); need(o['md']==1 and o['songs'][0]['id']=='pakis',j[:80])
        s=o['songs'][0]; s['id']='pyeni'; s['name']='Telefondan gelen'; s['updated']=9e12; PASTE="(t,el)=>{const d=new DataTransfer();d.setData('text/plain',t);(el?document.querySelector(el):document.body).dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}"
        await pg.evaluate("([t])=>(%s)(t)"%PASTE,['{"merhaba":1}']); await pg.wait_for_timeout(100); need(await J(pg,'__md.song.id')=='pakis'); await pg.evaluate("([t])=>(%s)(t,'#sayT')"%PASTE,[json.dumps(o)]); await pg.wait_for_timeout(100); need(await J(pg,'__md.song.id')=='pakis','yazı alanına yapıştırınca parça açıldı')
        await pg.evaluate("([t])=>(%s)(t)"%PASTE,[json.dumps(o)]); await pg.wait_for_timeout(200); need(await J(pg,'__md.song.id')=='pyeni' and 'geldi' in await J(pg,TOAST),await J(pg,TOAST))
# ---------- parçaya göre yazma tarzı ----------
async def style_checks(pg,J,need,chk,shot,pfx,ai=True):
    tag='w_' if 'WebKit' in pfx else 'g_' if pfx else 'p_'; FORM="__md.song.form.map(f=>f.p+f.n+f.on+(f.o?'!':''))"; NOTES='JSON.stringify(__md.song.parts)'
    async def opn(): await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(200); await pg.click(".li[data-id='pakis'] button"); await pg.wait_for_timeout(300)
    async def d21(w):
        bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,w+': '+'; '.join(r['name']+' '+r['note'] for r in bad)); need(await J(pg,'document.documentElement.scrollWidth<=innerWidth'),w+': yana taşıyor')
    async with chk('D25',pfx+'Boş parçada tarz seçiliyor; seçmeden de başlanıyor, ritimde davul öne geçiyor'):
        await J(pg,"document.getElementById('bSongs').click()"); await pg.click('#nw'); await pg.wait_for_selector('#empty [data-st]'); need(await J(pg,"[document.querySelector('#empty [aria-pressed=true]').textContent,__md.song.st]")==['Serbest','']); a=await J(pg,"[...document.querySelectorAll('#empty>div:not(.st) button')].map(b=>b.id)"); need(a[0]=='e1',a); await d21('boş parça'); await shot(pg,tag+'tarz_bos')
        await pg.click('#empty [data-st=rit]'); a=await J(pg,"[...document.querySelectorAll('#empty>div:not(.st) button')].map(b=>b.id)"); need(a[0]=='e3' and a.count('e3')==1,a); await pg.click('#e3'); await pg.wait_for_timeout(150); t=await pg.locator('#gT').text_content(); need('ritim' in t.lower(),t); need(await J(pg,'__md.song.st')=='rit')
    async with chk('D25',pfx+'Tarz Parçalar’dan değişiyor; notalar aynı, geri alınıyor, yenileyince duruyor'):
        await opn(); n0=await J(pg,NOTES); f0=await J(pg,FORM); await pg.click('#bSongs'); await pg.wait_for_timeout(150); await shot(pg,tag+'tarz_parcalar'); await pg.click('dialog [data-st=mel]'); need(await J(pg,"[__md.song.st,document.querySelector('dialog [data-st=mel]').getAttribute('aria-pressed')]")==['mel','true']); await pg.keyboard.press('Escape'); need(await J(pg,NOTES)==n0 and await J(pg,FORM)==f0); await pg.click('#bUndo'); need((await J(pg,'__md.song.st'))==''); await pg.click('#bRedo'); await pg.wait_for_timeout(1400); need(await J(pg,"JSON.parse(localStorage.getItem('md.songs')).pakis.st")=='mel')
    async with chk('D25',pfx+'Melodi ve form: akor, bas, davul istenmiyor; tema–açık–tema dinlenip alınıyor'):
        t=await pg.locator('#gT').text_content(); need(not any(w in t for w in('hava ver','ne davul girer','kökünde duruyor')),t); await pg.click('[data-t=t]'); await pg.wait_for_timeout(150); await d21('trafik, melodi ve form'); need(await pg.locator('.nb').count()==0,'melodi parçasında kapalı akor uyarısı'); f0=await J(pg,FORM); n0=await J(pg,NOTES); await pg.click('#tFi'); await pg.wait_for_timeout(350); k=await pg.locator('.card').count(); need(k>=2,k); await shot(pg,tag+'tema_acik_tema')
        await pg.locator('.card',has_text='form üstünde açık').last.locator('button').first.click(); await pg.wait_for_timeout(350); need(await J(pg,"!!__md.pv&&__md.S.playing&&__md.pv.song.form.some(f=>f.o)") and await J(pg,FORM)==f0,'dinlerken asıl form değişti'); await pg.locator('.card',has_text='form üstünde açık').last.locator('button.k').click(); await pg.wait_for_timeout(300); v=await J(pg,FORM); need(v==f0+['A1b!','B1b!']+f0,v); need(await J(pg,NOTES)==n0,'notalar değişti'); await J(pg,"__md.S.playing&&document.getElementById('bPlay').click()"); await pg.wait_for_timeout(200); await d21('trafik, açık bloklarla'); await shot(pg,tag+'tarz_trafik')
    async with chk('D25',pfx+'Trafik’te “Doğaçlama” bloğu açıyor ve kapatıyor; yeni blok susturulan katmanı açmıyor'):
        await pg.click('.blk >> nth=2 >> [data-a=op]'); v=await J(pg,"[__md.song.form[2].on,__md.song.form[2].o||0]"); need(v==['mb',0],v); await pg.click('.blk >> nth=2 >> [data-a=op]'); v=await J(pg,"[__md.song.form[2].on,__md.song.form[2].o]"); need(v==['b',1],v); n=await J(pg,'__md.song.form.length'); await pg.click('[data-add=A]'); v=await J(pg,"[__md.song.form.length,__md.song.form.at(-1).on,__md.song.form.at(-1).o||0]"); need(v==[n+1,'mb',0],v); await pg.click('#bUndo')
    if ai:
        async with chk('D25',pfx+'Lead sheet melodi parçasında akorsuz iniyor, kutuyla akorlu; ipucu da kapanıyor'):
            need('Kâğıdı' in await pg.locator('#gGo').text_content(),await pg.locator('#gT').text_content()); await pg.click('#gGo'); need(not await J(pg,"document.getElementById('xH').checked")); await shot(pg,tag+'kagit'); await J(pg,'__saved.length=0'); await pg.click('#xL'); await pg.wait_for_function('__saved.length===1'); await pg.click('#xH'); await pg.click('#xL'); await pg.wait_for_function('__saved.length===2'); X=[base64.b64decode(b).decode('utf-8') for _,b in await J(pg,'__saved')]; need('<harmony>' not in X[0] and 'Akorlar açık' in X[0] and 'doğaçlama' in X[0] and '<harmony>' in X[1] and X[0].count('<step>')==X[1].count('<step>'),[len(x) for x in X]); __import__('xml.etree.ElementTree').etree.ElementTree.fromstring(X[0].split('dtd">',1)[1]); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150); need(await J(pg,"document.getElementById('guide').hidden"),await pg.locator('#gT').text_content())
        async with chk('D25',pfx+'Claude’a götürülen metin parçanın tarzını ve açık yerini söylüyor'):
            await pg.click('#gAi'); await pg.wait_for_selector('#gtG'); u=urllib.parse.unquote(await pg.locator('#gtG').get_attribute('href')); need('Yazma tarzı: Melodi ve form' in u and 'doğaçlama' in u,u[:400]); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150)
    async with chk('D25',pfx+'Ritim ve katmanlar: katman katman girişi kuruluyor'):
        await pg.click('#bSongs'); await pg.click('dialog [data-st=rit]'); await pg.keyboard.press('Escape'); await J(pg,"(()=>{const s=__md.song;s.form=[{p:'A',n:1,on:'mcb',x:''}];s.parts.A.dr=[[0,'kick',.65],[24,'sn',.65]]})()"); await pg.click('[data-t=m]'); await pg.click('[data-p=A]'); await pg.click('[data-t=t]'); t=await pg.locator('#tFi').text_content(); need(t=='Katman katman',t); await pg.click('#tFi'); await pg.wait_for_timeout(350); await pg.locator('.card',has_text='Alttan yukarı').last.locator('button.k').click(); await pg.wait_for_timeout(300); v=await J(pg,FORM); need(v==['A1d','A1bd','A1cbd','A1mcbd','A2mcbd'],v); await J(pg,"__md.S.playing&&document.getElementById('bPlay').click()"); await pg.click('[data-t=m]')
# ---------- ambient gitar ----------
async def gtr_checks(pg,J,need,chk,shot,pfx):
    async with chk('D10',pfx+'Ambient gitar: nota açılarak geliyor, perdesi doğru, delay ve uzun sönme var, kırpılma yok'):
        z=await J(pg,"""(async()=>{const R=async(cs,ns,l,tail)=>{const b=await __md.S.render(ns.map(n=>({t:0,l,k:'c',n,v:.6})),l,120,'piano',cs,tail);return b},rms=(d,a,z)=>{let q=0;for(let i=a;i<z;i++)q+=d[i]*d[i];return Math.sqrt(q/(z-a))},o={};
          const b=await R('gtr',[57],48,5),d=b.getChannelData(0),sr=b.sampleRate;o.bas=rms(d,sr*.02|0,sr*.07|0);o.dolu=rms(d,sr*.6|0,sr*1.0|0);o.kuyruk=rms(d,sr*3.6|0,sr*4.2|0);const p=(await R('piano',[57],48,5)).getChannelData(0);o.pbas=rms(p,sr*.02|0,sr*.07|0);o.pkuyruk=rms(p,sr*3.6|0,sr*4.2|0);
          o.perde=[];for(const n of[45,57,64,71,76]){const x=(await R('gtr',[n],48,.2)).getChannelData(0),F=440*2**((n-69)/12);let best=0,at=0;for(let c=-60;c<=60;c+=3){const f=F*2**(c/1200);let a=0,q=0;for(let i=0;i<sr*1.2;i++){const w=2*Math.PI*f*i/sr,h=Math.sin(Math.PI*i/(sr*1.2)),y=x[(sr*.5|0)+i]*h;a+=y*Math.cos(w);q+=y*Math.sin(w)}const m=a*a+q*q;if(m>best){best=m;at=c}}o.perde.push(at)}
          const k=await R('gtr',[48,55,59,62,64,67],96,2);let mx=0;for(let c=0;c<2;c++)for(const v of k.getChannelData(c)){if(!isFinite(v))mx=99;mx=Math.max(mx,Math.abs(v))}o.tepe=mx;return o})()"""); need(z['bas']<z['dolu']*.25 and z['pbas']>z['bas']*2,('açılış',z)); need(z['kuyruk']>z['dolu']*.03 and z['kuyruk']>z['pkuyruk']*3,('kuyruk',z)); need(all(abs(c)<=12 for c in z['perde']),('perde',z['perde'])); need(.02<z['tepe']<1,z['tepe'])
    async with chk('D10',pfx+'Ambient gitar: akor değişince eski akorun sesi yenisine bulaşmıyor'):
        z=await J(pg,"""(async()=>{const A=[55,59,62,64],B=[56,60,62,65],b=await __md.S.render([...A.map(n=>({t:0,l:48,k:'c',n,v:.5})),...B.map(n=>({t:48,l:48,k:'c',n,v:.5}))],96,131,'vibe','gtr',1),d=b.getChannelData(0),e=b.getChannelData(1),sr=b.sampleRate,bar=240/131,a=Math.round(sr*(bar*1.45+.02)),N=Math.round(sr*bar*.5);
          const P=n=>{const F=440*2**((n-69)/12);let c=0,s=0;for(let i=0;i<N;i++){const w=2*Math.PI*F*i/sr,h=Math.sin(Math.PI*i/N)**2,y=(d[a+i]+e[a+i])*h;c+=y*Math.cos(w);s+=y*Math.sin(w)}return Math.hypot(c,s)};return{eski:[55,59,64].map(P),yeni:[56,60,65].map(P)}})()"""); r=max(z['eski'])/(sum(z['yeni'])/3); need(r<.25,('bulaşma',round(r,2),z))
    async with chk('D10',pfx+'Bas akortlu: her nota en çok 15 sent kayık (atakta da)'):
        z=await J(pg,"""(async()=>{const o={},A=[];for(let n=28;n<=57;n++)A.push({t:(n-28)*48,l:36,k:'b',n,v:.7});const b=await __md.S.render(A,1440,120,'piano','piano',.2),d=b.getChannelData(0),sr=b.sampleRate,N=Math.round(sr*.4);for(let n=28;n<=57;n++){const a=Math.round(sr*((n-28)*2+.02+.05)),F=440*2**((n-69)/12);let S=0,W=0;
          for(const h of[1,2,3]){let best=0,at=0;for(let c=-60;c<=60;c+=4){const f=F*h*2**(c/1200);let x=0,y=0;for(let i=0;i<N;i+=2){const w=2*Math.PI*f*i/sr,g=Math.sin(Math.PI*i/N)**2*d[a+i];x+=g*Math.cos(w);y+=g*Math.sin(w)}const m=Math.hypot(x,y);if(m>best){best=m;at=c}}if(Math.abs(at)<60){S+=best*at;W+=best}}o[n]=Math.round(S/W)}return o})()"""); bad={k:v for k,v in z.items() if abs(v)>15}; need(not bad,('kayık',bad,z))
    async with chk('D10',pfx+'Ambient gitar: akor geç kalmıyor, çeyrek saniyede yerinde'):
        z=await J(pg,"""(async()=>{const b=await __md.S.render([55,59,62,64].map(n=>({t:0,l:96,k:'c',n,v:.5})),96,131,'vibe','gtr',.5),d=b.getChannelData(0),e=b.getChannelData(1),sr=b.sampleRate,R=(a,z)=>{let q=0;for(let i=a*sr|0;i<(z*sr|0);i++)q+=d[i]*d[i]+e[i]*e[i];return Math.sqrt(q/((z-a)*sr))};return R(.2,.3)/R(.8,1.4)})()"""); need(z>.6,('çeyrek saniyede oran',round(z,2)))
    async with chk('D28',pfx+'Tenor, gitar ve 1958 bas akortlu: her nota en çok 12 sent kayık'):
        z=await J(pg,"""(async()=>{const o={},T0={tenor:[57,81],egtr:[45,81],kb:[31,57]};for(const q in T0){const[lo,hi]=T0[q],A=[];for(let n=lo,i=0;n<=hi;n+=3,i++)A.push({t:i*48,l:30,k:q==='kb'?'b':'m',n,v:.7,i:q});const b=await __md.S.render(A,A.length*48,120,q==='kb'?'piano':q,'piano',.2),d=b.getChannelData(0),sr=b.sampleRate,N=Math.round(sr*.35);A.forEach((e,i)=>{const a=Math.round(sr*(i*2+.02+.12)),F=440*2**((e.n-(q==='tenor'?12:0)-69)/12);let S=0,W=0;
          for(const h of[1,2,3]){let best=0,at=0;for(let c=-60;c<=60;c+=4){const f=F*h*2**(c/1200);let x=0,y=0;for(let j=0;j<N;j++){const w=2*Math.PI*f*j/sr,g=Math.sin(Math.PI*j/N)**2*d[a+j];x+=g*Math.cos(w);y+=g*Math.sin(w)}const m=Math.hypot(x,y);if(m>best){best=m;at=c}}if(Math.abs(at)<60){S+=best*at;W+=best}}o[q+e.n]=W?Math.round(S/W):99})}return o})()"""); bad={k:v for k,v in z.items() if abs(v)>12}; need(not bad,('kayık',bad,z))
    async with chk('D28',pfx+'Tenor uzun notada sönmüyor, dikişi duyulmuyor (sekiz saniye)'):
        z=await J(pg,"""(async()=>{const b=await __md.S.render([{t:0,l:192,k:'m',n:60,v:.7}],192,120,'tenor','piano',.3),d=b.getChannelData(0),sr=b.sampleRate,R=(a,z)=>{let q=0;for(let i=a*sr|0;i<(z*sr|0);i++)q+=d[i]*d[i];return Math.sqrt(q/((z-a)*sr))},r=[];for(let t=.5;t<7.5;t+=.1)r.push(R(t,t+.1));let j=0,m=0;for(let i=.5*sr|0;i<7.5*sr;i++){m=Math.max(m,Math.abs(d[i]));j=Math.max(j,Math.abs(d[i]-2*d[i-1]+d[i-2]))}return[Math.min(...r)/Math.max(...r),j/m]})()"""); need(z[0]>.45 and z[1]<.35,z)
    async with chk('D28',pfx+'Sesler’deki Grup düğmesi üç çalgıyı birlikte seçiyor, tek geri alla dönüyor; fırça yalnız açık bölümde, daire satırı geliyor; çalarken hata yok'):
        await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(200); await pg.click(".li[data-id='pakis'] button"); await pg.wait_for_timeout(200); await pg.click('[data-t=c]'); g0=await J(pg,"[__md.song.ms,__md.song.cs,__md.song.bs||'']"); await pg.locator('#tMix').scroll_into_view_if_needed(); await pg.click('#tMix'); await pg.click('dialog #mGr'); need(await J(pg,"[__md.song.ms,__md.song.cs,__md.song.bs]")==['tenor','egtr','kb']); await shot(pg,'grup_sesler'+('_'+pfx[0] if pfx else '')); await pg.keyboard.press('Escape'); await pg.click('#bUndo'); need(await J(pg,"[__md.song.ms,__md.song.cs,__md.song.bs||'']")==g0); await pg.click('#bRedo')
        await pg.click('[data-t=m]'); await pg.locator('#tMix').scroll_into_view_if_needed(); await pg.click('#tMix'); await pg.check('dialog #mOne'); await pg.click('dialog [data-ms=egtr]'); need(await J(pg,"[__md.song.ms,__md.song.parts[__md.ui.part].ms]")==['tenor','egtr'],'bölümün çalgısı'); await pg.uncheck('dialog #mOne'); need(await J(pg,"[__md.song.ms,__md.song.parts[__md.ui.part].ms===undefined]")==['tenor',True]); await pg.keyboard.press('Escape'); await pg.click('#bUndo'); await pg.click('#bUndo')
        await pg.click('[data-t=d]'); await pg.wait_for_timeout(200); n0=await pg.locator('#keys [data-d]').count(); need(await pg.locator('#keys [data-d=st]').count()==0,'bagette daire tuşu'); await pg.locator('#tK [data-v=br]').scroll_into_view_if_needed(); await pg.click('#tK [data-v=br]'); await pg.wait_for_timeout(200); need(await pg.locator('#keys [data-d]').count()==n0+1 and await pg.locator('#keys [data-d=st]').count()==1,'daire tuşu gelmedi'); need(await J(pg,"[__md.song.parts[__md.ui.part].dk,Object.values(__md.song.parts).filter(p=>p.dk==='br').length]")==['br',1]); await pg.select_option('#tD','stir'); await pg.wait_for_timeout(1500); need(await J(pg,'__md.S.playing')); await shot(pg,'firca'+('_'+pfx[0] if pfx else '')); await pg.click('#bPlay')
        for _ in range(3): await pg.click('#bUndo')
        need(await J(pg,"[__md.song.ms,__md.song.cs,__md.song.bs||'',Object.values(__md.song.parts).some(p=>p.dk)]")==g0+[False],'geri al')
    async with chk('D29',pfx+'Şiddet bölümün menüsünden seçiliyor; yalnız o bölüm kısılıyor ve gerçekten daha kısık duyuluyor'):
        await pg.click('[data-t=m]'); await pg.click('#bBars'); await pg.wait_for_timeout(150); await pg.click('dialog [data-dy="-2"]'); await pg.wait_for_timeout(150); need(await pg.locator('dialog [data-dy="-2"]').get_attribute('aria-pressed')=='true'); await shot(pg,'siddet'+('_'+pfx[0] if pfx else '')); await pg.keyboard.press('Escape'); need(await J(pg,"[__md.song.parts[__md.ui.part].dy,Object.values(__md.song.parts).filter(p=>p.dy).length]")==[-2,1])
        z=await J(pg,"""(async()=>{const q=k=>{let s=0;for(const x of k.getChannelData(0))s+=x*x;return Math.sqrt(s)},s=JSON.parse(JSON.stringify(__md.song)),p=__md.ui.part,L=s.parts[p].bars*T.barT(s),a=q(await __md.S.render(T.events(s,p),L,s.bpm,s.ms,s.cs,1));delete s.parts[p].dy;return a/q(await __md.S.render(T.events(s,p),L,s.bpm,s.ms,s.cs,1))})()"""); need(.15<z<.65,('oran',z)); await pg.click('#bUndo'); need(await J(pg,"!__md.song.parts[__md.ui.part].dy"))
    async with chk('D10',pfx+'Ambient gitar Sesler’den seçiliyor; çalarken hata yok, durunca yankı da susuyor'):
        await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(200); await pg.click(".li[data-id='pakis'] button"); await pg.wait_for_timeout(200); await pg.click('[data-t=c]'); await pg.locator('button:visible',has_text='Ses').first.click(); await pg.click('dialog [data-cs=gtr]'); need(await J(pg,'__md.song.cs')=='gtr'); await shot(pg,'gitar_sesler' if not pfx else 'gitar_sesler_'+pfx[0]); await pg.keyboard.press('Escape'); await pg.click('#bPlay'); z=[]
        for k in range(12): await pg.wait_for_timeout(250); z.append(await J(pg,'__md.S.echo()'))
        need(await J(pg,'__md.S.playing') and max(z)>.002,('çalarken yankı yok',z)); await pg.click('#bPlay'); await pg.wait_for_timeout(1500); e=await J(pg,'__md.S.echo()'); need(e<max(z)*.05,('durunca yankı',e,max(z))); await pg.click('#bUndo')
# ---------- riff: ikinci ses (D26) ----------
async def riff_checks(pg,J,need,chk,shot,pfx):
    tag='w_' if 'WebKit' in pfx else 'g_' if pfx else 'p_'; MEL='JSON.stringify(__md.song.parts.A.mel)'; RF='(__md.song.parts[__md.ui.part].rf||[])'
    async def cell(col,row):
        b=await pg.locator('#roll').bounding_box(); return b['x']+60+col*28,b['y']+60+row*30
    async def tap(col,row): x,y=await cell(col,row); await pg.mouse.click(x,y); await pg.wait_for_timeout(200)
    async with chk('D26',pfx+'“+ Riff” ile ikinci ses açılıyor; dokununca riff yazılıyor, melodi yerinde kalıyor; geri alınıyor'):
        await pg.evaluate("document.getElementById('bSongs').click()"); await pg.wait_for_timeout(200); await pg.click(".li[data-id='pakis'] button"); await pg.wait_for_timeout(250); await pg.click('[data-p=A]'); await pg.click('[data-t=m]'); m0=await J(pg,MEL); need(await J(pg,"!Object.values(__md.song.parts).some(p=>p.rf)"),'eski parçaya riff alanı yazılmış'); need(await pg.locator('#tHum').count()==1)
        await pg.locator('#tRa').scroll_into_view_if_needed(); await pg.click('#tRa'); await pg.wait_for_timeout(200); need(await pg.locator('#tRf [aria-pressed=true]').text_content()=='Riff'); need(await J(pg,"(()=>{const r=document.getElementById('tRf').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})()"),'Melodi/Riff düğmesi görünmüyor'); need(await pg.locator('#tHum').count()==0 and await pg.locator('#tTw').count()==0,'riff yazarken melodi araçları duruyor')
        await tap(1,2); await tap(4,4); n=await J(pg,RF+'.length'); need(n==2,('riff notası',n)); need(await J(pg,MEL)==m0,'melodi değişti'); await shot(pg,tag+'riff'); await pg.click('#bUndo'); need(await J(pg,RF+'.length')==1); await pg.click('#bRedo'); need(await J(pg,RF+'.length')==2)
    async with chk('D26',pfx+'Melodi / Riff düğmesi sesi değiştiriyor; her dokunuş yalnız seçili sese; silme de öyle'):
        await pg.click('#tRf [data-v=mel]'); await pg.wait_for_timeout(200); need(await pg.locator('#tHum').count()==1); r0=await J(pg,'JSON.stringify('+RF+')'); n0=await J(pg,'__md.song.parts.A.mel.length'); await tap(6,1); need(await J(pg,'__md.song.parts.A.mel.length')!=n0,'melodiye nota gelmedi'); need(await J(pg,'JSON.stringify('+RF+')')==r0,'riff değişti'); await pg.click('#bUndo'); await pg.click('#tRf [data-v=rf]'); await pg.wait_for_timeout(200); m0=await J(pg,MEL); await tap(1,2); need(await J(pg,RF+'.length')==1,'riff notası silinmedi'); need(await J(pg,MEL)==m0,'silerken melodi değişti'); await pg.click('#bUndo')
    async with chk('D26',pfx+'Riff çalarken duyuluyor (melodiden hafif), oktavı ve düzeyi ayrı ayarlanıyor, sayfa sağlam'):
        e=await J(pg,"(()=>{const T=__md.T,s=__md.song,E=T.events(s,'A');return[E.filter(e=>e.r).length,Math.max(...E.filter(e=>e.r).map(e=>e.v)),Math.min(...E.filter(e=>e.k==='m'&&!e.r).map(e=>e.v))]})()") if await J(pg,'!!__md.T') else None
        need(e is None or (e[0]==2 and e[1]<e[2]),e); m0=await J(pg,MEL); a=await J(pg,RF+'.map(e=>e[2])'); await pg.locator('#tOd').scroll_into_view_if_needed(); await pg.click('#tOd'); b=await J(pg,RF+'.map(e=>e[2])'); need([x-12 for x in a]==b and await J(pg,MEL)==m0,(a,b)); await pg.click('#bUndo')
        await pg.locator('#tMix').scroll_into_view_if_needed(); await pg.click('#tMix'); await pg.wait_for_selector('dialog [data-v=r]'); await J(pg,"(()=>{const i=document.querySelector('dialog [data-v=r]');i.value='1';i.dispatchEvent(new Event('input',{bubbles:true}))})()"); need(await J(pg,'__md.song.vol.r')==1); await pg.keyboard.press('Escape'); await pg.click('#bPlay'); await pg.wait_for_timeout(900); need(await J(pg,'__md.S.playing')); await pg.click('#bPlay')
        bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['name']+' '+r['note'] for r in bad)); bad=[r for r in await J(pg,"__md.CHK.run({only:'D26'})") if r['st']=='fail']; need(not bad,'; '.join(r['name']+' '+r['note'] for r in bad)); need(await J(pg,'document.documentElement.scrollWidth<=innerWidth'),'yana taşıyor')
# ---------- formdaki yerler: A, A2, B, C, B2 ayrı ayrı (D27) ----------
PLC="__md.T.places(__md.song).map(x=>x.lb+(x.first?'':'='+x.of)).join(' ')"
async def place_checks(pg,J,need,chk,shot,pfx,wide=False,cdp=None):
    tag='w_' if 'WebKit' in pfx else 'g_' if pfx else 'p_'; W=lambda ms=160: pg.wait_for_timeout(ms); MD=lambda k:f"JSON.stringify(__md.song.parts.{k})"; NOW="[__md.lab,__md.ui.part,__md.ui.pl]"; TOAST="document.getElementById('toast').textContent"
    sg=_flow(); sg.update(id='pyer',name='Yerler',updated=2,form=[{'p':'A','n':2,'on':'mb','x':'gir'},{'p':'B','n':1,'on':'mcb','x':''},{'p':'C','n':1,'on':'mcb','x':''},{'p':'B','n':1,'on':'mcb','x':'ikinci'}]); sg['parts']['C']={**sg['parts']['A'],'mel':[[0,24,71],[48,24,74],[96,48,76],[144,36,71]]}
    async def opn():
        if await J(pg,"document.getElementById('dlg').open"): await pg.keyboard.press('Escape')
        await J(pg,"(s=>{__md.songs.pyer=s})("+json.dumps(sg)+")"); await pg.evaluate("document.getElementById('bSongs').click()"); await W(200); await pg.click(".li[data-id='pyer'] button"); await W(200); await pg.click('[data-t=m]'); await pg.click('[data-p=A]'); await W()
    async def tap(r,tk): x,y=await cell(pg,r,tk); await pg.mouse.click(x,y); await W()
    async with chk('D27',pfx+'Şerit formun sırasını gösteriyor: A, A2, B, C, B2; tekrar olan yer neyin aynısı olduğunu söylüyor, ekrana sığıyor'):
        await opn(); need(await J(pg,PLC)=='A A2=A B C B2=B',await J(pg,PLC)); v=await J(pg,"[...document.querySelectorAll('#parts button')].map(b=>[b.dataset.p,b.textContent,b.getAttribute('aria-label')])"); need([x[0] for x in v]==['A','A2','B','C','B2','+'] and v[1][1]=='A2=A' and 'B ile aynı' in v[4][2],v)
        await pg.click('[data-p=B2]'); await W(); need(await J(pg,NOW)==['B2','B',4],await J(pg,NOW)); g=await J(pg,"(()=>{const s=document.querySelector('#parts [aria-pressed=true]').getBoundingClientRect(),p=document.querySelector('#parts [data-p=\"+\"]').getBoundingClientRect(),b=document.getElementById('bBars').getBoundingClientRect();return[document.querySelectorAll('#parts [aria-pressed=true]').length,s.left>=0&&s.right<=innerWidth,p.left>=0&&p.right<=innerWidth+1,b.right<=innerWidth,document.documentElement.scrollWidth<=innerWidth,Math.min(s.width,s.height)>=38]})()"); need(g==[1,True,True,True,True,True],g); await shot(pg,tag+'yerler_serit')
    async with chk('D27',pfx+'İkinci B’ye nota koyunca yalnız o değişiyor; ekran kaymıyor, döngü kalıyor; geri alınca yeniden B ile aynı'):
        await pg.click('#lpB'); x,y=await bn_xy(pg,0); await pg.mouse.click(x,y); await W(60); x,y=await bn_xy(pg,1); await pg.mouse.click(x,y); await W(); VW="[__md.G.R.map(r=>r.m),__md.ui.bar,__md.G.vis,__md.loop]"; v0=await J(pg,VW); need(v0[3]=={'a':0,'b':2},v0); b0=await J(pg,MD('B')); await tap(1,18)
        need(await J(pg,PLC)=='A A2=A B C B2',await J(pg,PLC)); need(await J(pg,NOW)==['B2','B2',4],await J(pg,NOW)); need(await J(pg,MD('B'))==b0,'B de değişti'); need(await J(pg,'__md.song.parts.B2.mel.length-__md.song.parts.B.mel.length')==1); need(await J(pg,VW)==v0,('görüntü ya da döngü oynadı',v0,await J(pg,VW))); need('B2 artık ayrı' in await J(pg,TOAST),await J(pg,TOAST)); need(await J(pg,"document.querySelector('#parts [data-p=B2]').textContent")=='B2'); await shot(pg,tag+'yerler_ayrildi')
        await pg.click('#bUndo'); need(await J(pg,PLC)=='A A2=A B C B2=B' and await J(pg,NOW)==['B2','B',4] and await J(pg,MD('B'))==b0,await J(pg,NOW)); await pg.click('#bRedo'); need(await J(pg,PLC)=='A A2=A B C B2' and await J(pg,NOW)==['B2','B2',4],await J(pg,NOW)); await pg.click('#bUndo'); await pg.click('#lpB'); await W()
    async with chk('D27',pfx+'Nota sürüklenirken ekran yerinde duruyor, yalnız o yerin notası taşınıyor; geri bırakılırsa yer ayrılmıyor'):
        n=await J(pg,'__md.song.parts.B.mel[0]'); i=await J(pg,'__md.G.R.findIndex(r=>r.m===__md.song.parts.B.mel[0][2])'); b0=await J(pg,'JSON.stringify(__md.song)'); u0=await J(pg,"document.getElementById('bUndo').disabled"); r0=await J(pg,'__md.G.R.map(r=>r.m)'); x,y=await cell(pg,i,3); x2,y2=await cell(pg,i+2,3); await pg.mouse.move(x,y); await pg.mouse.down()
        for k in range(1,7): await pg.mouse.move(x+(x2-x)*k/6,y+(y2-y)*k/6); await W(20)
        need(await J(pg,'__md.G.R.map(r=>r.m)')==r0,'sürüklerken satırlar kaydı')
        for k in range(1,7): await pg.mouse.move(x2+(x-x2)*k/6,y2+(y-y2)*k/6); await W(20)
        await pg.mouse.up(); await W(); need(await J(pg,'JSON.stringify(__md.song)')==b0 and await J(pg,"document.getElementById('bUndo').disabled")==u0,'hiçbir şey değişmediği hâlde ayrıldı: '+await J(pg,PLC))
        await pg.mouse.move(x,y); await pg.mouse.down()
        for k in range(1,7): await pg.mouse.move(x+(x2-x)*k/6,y+(y2-y)*k/6); await W(20)
        await pg.mouse.up(); await W(); m=await J(pg,'__md.G.R[%d].m'%(i+2)); need(await J(pg,'__md.song.parts.B.mel[0]')==n and await J(pg,'__md.song.parts.B2.mel[0]')==[n[0],n[1],m],await J(pg,'__md.song.parts.B2')); await pg.click('#bUndo'); need(await J(pg,'JSON.stringify(__md.song.parts)')==json.dumps(json.loads(b0)['parts'],ensure_ascii=False,separators=(',',':')),'geri alınca eski hâl gelmedi')
    if cdp:
        async with chk('D27',pfx+'İki parmakla yakınlaştırırken ilk parmak yeri ayırmıyor'):
            b0=await J(pg,'JSON.stringify(__md.song.parts)+JSON.stringify(__md.song.form)'); b=await pg.locator('#roll').bounding_box(); q=lambda *L:[{'x':b['x']+x,'y':b['y']+y,'id':i} for i,(x,y) in enumerate(L)]; T=lambda t,p: cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':p})
            await T('touchStart',q((130,150))); await W(30); need(await J(pg,PLC)=='A A2=A B C B2','ilk parmak nota koymadı: '+await J(pg,PLC)); await T('touchStart',q((130,150),(230,150))); await W(30); await T('touchMove',q((110,150),(260,150))); await W(30); await T('touchEnd',[]); await W(); need(await J(pg,'JSON.stringify(__md.song.parts)+JSON.stringify(__md.song.form)')==b0 and await J(pg,NOW)==['B2','B',4],(await J(pg,PLC),await J(pg,NOW))); await J(pg,'(()=>{__md.ui.zm=0;__md.ui.bar=0})()'); await pg.click('[data-t=c]'); await pg.click('[data-t=m]'); await W()
    async with chk('D27',pfx+'A değişince onun aynısı olan A2 de değişiyor ve bu bir kez söyleniyor; ×2’nin ikincisi tek başına ayrılıyor, süre aynı'):
        await J(pg,"(()=>{try{localStorage.removeItem('md.plH')}catch(e){}})()"); await pg.click('[data-p=A]'); await W(); L0=await J(pg,'__md.T.formSeq(__md.song).len'); n=await J(pg,'__md.song.parts.A.mel.length'); await tap(0,21); need(await J(pg,PLC)=='A A2=A B C B2=B' and await J(pg,'__md.song.parts.A.mel.length')==n+1,await J(pg,PLC)); need('A2' in await J(pg,TOAST),await J(pg,TOAST)); a0=await J(pg,MD('A'))
        await pg.click('[data-p=A2]'); await W(); await tap(0,27); need(await J(pg,PLC)=='A A2 B C B2=B',await J(pg,PLC)); need(await J(pg,MD('A'))==a0 and await J(pg,NOW)==['A2','A2',1]); f=await J(pg,"__md.song.form.map(f=>f.p+f.n+f.on+f.x)"); need(f==['A1mbgir','A21mb','B1mcb','C1mcb','B1mcbikinci'],f); need(await J(pg,'__md.T.formSeq(__md.song).len')==L0); await pg.click('#bUndo'); await pg.click('#bUndo'); need(await J(pg,PLC)=='A A2=A B C B2=B' and await J(pg,'__md.song.form[0].n')==2)
    async with chk('D27',pfx+'Akor, bas, davul ve uzunluk da yalnız seçili yerde değişiyor; tempo ve ton hiçbir yeri ayırmıyor'):
        await pg.click('[data-p=B2]'); b0=await J(pg,MD('B')); await pg.click('[data-t=c]'); await W(); await pg.locator('#keys button').nth(3).click(); await W(); need(await J(pg,PLC)=='A A2=A B C B2' and await J(pg,MD('B'))==b0 and await J(pg,'__md.song.parts.B2.ch[0]!==__md.song.parts.B.ch[0]'),'akor: '+await J(pg,PLC)); await pg.click('#bUndo')
        await pg.click('[data-t=d]'); await W(); await pg.select_option('#tD','even'); await W(300); need(await J(pg,PLC)=='A A2=A B C B2' and await J(pg,MD('B'))==b0 and await J(pg,'__md.song.parts.B2.dr.length')>0 and await J(pg,'__md.S.playing'),'davul: '+await J(pg,PLC)); await pg.click('#bPlay'); await pg.click('#bUndo')
        await pg.click('[data-t=b]'); await W(); await pg.select_option('#tB','pedal'); await W(); need(await J(pg,PLC)=='A A2=A B C B2' and await J(pg,MD('B'))==b0,'bas: '+await J(pg,PLC)); await pg.click('#bUndo'); await pg.click('[data-t=m]'); await W()
        await pg.click('#bBars'); await pg.click('dialog [data-n="2"]'); await W(); need(await J(pg,"[__md.song.parts.B.bars,__md.song.parts.B2.bars,document.getElementById('bBars').textContent]")==[4,2,'2 ölçü'] and await J(pg,MD('B'))==b0); await pg.click('#bUndo')
        await pg.click('#bKey'); await pg.click('dialog [data-r="9"]'); await pg.click('dialog [data-m="3/4"]'); await J(pg,"(()=>{const k=document.getElementById('kT');k.value=120;k.dispatchEvent(new Event('input',{bubbles:true}))})()"); await pg.keyboard.press('Escape'); await W(); need(await J(pg,PLC)=='A A2=A B C B2=B' and await J(pg,'[__md.song.root,__md.song.num,__md.song.bpm]')==[9,3,120] and await J(pg,NOW)==['B2','B',4],await J(pg,PLC))
        for k in range(3): await pg.click('#bUndo')
        need(await J(pg,MD('B'))==b0 and await J(pg,PLC)=='A A2=A B C B2=B')
    async with chk('D27',pfx+'“Şaşırt” önerisi seçili yere: dinle, vazgeç, al; B aynı kalıyor'):
        b0=await J(pg,MD('B')); await pg.click('#tTw'); await W(300); await pg.locator('#log .card button',has_text='Dinle').last.click(); await W(300); need(await J(pg,"[!!__md.pv,__md.lab,__md.ui.part]")==[True,'B2','B2'],await J(pg,NOW)); await pg.locator('#log .card button',has_text='Dinle').last.click(); await W(); need(not await J(pg,'!!__md.pv') and await J(pg,PLC)=='A A2=A B C B2=B' and await J(pg,NOW)==['B2','B',4],await J(pg,NOW))
        await pg.locator('#log .card button.k').last.evaluate('b=>b.click()'); await W(300); need(await J(pg,PLC)=='A A2=A B C B2' and await J(pg,MD('B'))==b0 and await J(pg,NOW)==['B2','B2',4],await J(pg,PLC)); 
        if await J(pg,'__md.S.playing'): await pg.click('#bPlay')
        await J(pg,"document.getElementById('ai').classList.contains('open')&&document.getElementById('aiX').click()"); await pg.click('#bUndo'); await W(350); need(await J(pg,PLC)=='A A2=A B C B2=B')
    async with chk('D27',pfx+'“+” penceresi: önce yeri, sonra ne geleceği; var olan bölüm sıradaki adını alıyor, yenisi istenen yere giriyor'):
        await pg.click('[data-p="+"]'); need('En sona' in await pg.locator('#pN').text_content()); need(await pg.locator('[data-rp=B] small').text_content()=='B3 olur',await pg.locator('[data-rp=B] small').text_content()); await pg.click('[data-at="1"]'); need('A2 ile B arasına' in await pg.locator('#pN').text_content(),await pg.locator('#pN').text_content()); need(await J(pg,"[...document.querySelectorAll('[data-rp] small')].map(e=>e.textContent)")==['A3 olur','',''],await J(pg,"[...document.querySelectorAll('[data-rp] small')].map(e=>e.textContent)")); g=await J(pg,"(()=>{const d=document.getElementById('dlg');return[d.scrollWidth<=d.clientWidth+1,[...d.querySelectorAll('button')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})]})()"); need(g==[True,True],g); await shot(pg,tag+'yerler_ekle')
        await pg.click('[data-rp=A]'); await W(); need(await J(pg,PLC)=='A A2=A A3=A B C B2=B' and await J(pg,NOW)==['A3','A',2],(await J(pg,PLC),await J(pg,NOW))); await pg.click('#bUndo'); need(await J(pg,PLC)=='A A2=A B C B2=B')
        await pg.click('[data-p=C]'); await pg.click('[data-p="+"]'); await pg.click('[data-at="2"]'); await pg.click('#pC'); await W(); need(await J(pg,PLC)=='A A2=A B D C B2=B' and await J(pg,NOW)==['D','D',3] and await J(pg,MD('D'))==await J(pg,MD('C')),(await J(pg,PLC),await J(pg,NOW))); await pg.click('#bUndo')
        await pg.click('[data-p="+"]'); await pg.click('[data-at="-1"]'); await pg.click('#pE'); await W(); need(await J(pg,PLC)=='D A A2=A B C B2=B' and await J(pg,NOW)==['D','D',0] and await J(pg,'__md.song.parts.D.mel.length')==0,(await J(pg,PLC),await J(pg,NOW))); await pg.click('#bUndo'); need(await J(pg,PLC)=='A A2=A B C B2=B')
    async with chk('D27',pfx+'Bölüm penceresi yerin durumunu söylüyor: ayır, yeniden aynı yap, formdan çıkar'):
        await pg.click('[data-p=B2]'); await pg.click('#bBars'); need('B2 bölümü' in await pg.locator('dialog h2').text_content() and 'B ile aynı' in await pg.locator('#bSay').text_content()); await pg.click('#bSpl'); await W(); need(await J(pg,PLC)=='A A2=A B C B2' and await J(pg,NOW)==['B2','B2',4]); await tap(1,18); await pg.click('#bBars'); need('ayrı' in await pg.locator('#bSay').text_content()); await shot(pg,tag+'yerler_pencere'); await pg.click('#bJn'); await W(); need(await J(pg,PLC)=='A A2=A B C B2=B' and await J(pg,NOW)==['B2','B',4] and not await J(pg,"'B2' in __md.song.parts"))
        await pg.click('[data-p=B]'); await pg.click('#bBars'); need('B2' in await pg.locator('#bSay').text_content(),'B, B2 ile ortak olduğunu söylemiyor'); await pg.click('#bDel'); await W(); need(await J(pg,PLC)=='A A2=A C B' and await J(pg,'__md.song.form.at(-1).x')=='ikinci',await J(pg,PLC)); await pg.click('#bUndo'); need(await J(pg,PLC)=='A A2=A B C B2=B')
        await pg.click('[data-p=A]'); await pg.click('#bBars'); need(await pg.locator('#bDel').count()==1); await pg.click('#bDel'); await W(); need(await J(pg,PLC)=='A B C B2=B',await J(pg,PLC)); await pg.click('[data-p=A]'); await pg.click('#bBars'); need(await pg.locator('#bDel').count()==0,'tek A silinebiliyor'); await pg.keyboard.press('Escape'); await pg.click('#bUndo')
    async with chk('D27',pfx+'Trafik’te satırlar aynı adları taşıyor; ⋯ ile altına ekleniyor, yeni satır görünüp parlıyor, tekrarlar satırlara ayrılıyor'):
        await pg.click('[data-t=t]'); await W(); NM="[...document.querySelectorAll('.blk>button')].map(b=>b.textContent.trim())"; need(await J(pg,NM)==['A–A2','B','C','B2= B'],await J(pg,NM)); await pg.click('.blk[data-i="1"] [data-a=mn]'); need(await pg.locator('dialog h2').text_content()=='B'); await shot(pg,tag+'yerler_menu'); await pg.click('#qN'); need('B ile C arasına' in await pg.locator('#pN').text_content()); await pg.click('[data-rp=C]'); await W(500)
        need(await J(pg,"[__md.ui.l,__md.song.form.map(f=>f.p).join(' ')]")==['t','A B C C B'],await J(pg,"__md.song.form")); need(await J(pg,NM)==['A–A2','B','C','C2= C','B2= B'],await J(pg,NM)); g=await J(pg,"(()=>{const r=document.querySelector('.blk[data-i=\"2\"]'),a=r.getBoundingClientRect(),k=document.getElementById('dom').getBoundingClientRect();return[r.classList.contains('nw'),a.top>=k.top-1&&a.bottom<=k.bottom+1]})()"); need(g==[True,True],g); await shot(pg,tag+'yerler_trafik'); await pg.click('#bUndo')
        await pg.click('.blk[data-i="0"] [data-a=mn]'); await pg.click('#qT'); await W(); need(await J(pg,NM)==['A','A2= A','B','C','B2= B'],await J(pg,NM)); await pg.click('.blk[data-i="4"] [data-a=mn]'); await pg.click('#qS'); await W(); need(await J(pg,PLC)=='A A2=A B C B2'); await pg.click('.blk[data-i="4"] [data-a=up]'); await pg.click('.blk[data-i="3"] [data-a=up]'); await W(); need(await J(pg,PLC)=='A A2=A B B2 C',await J(pg,PLC)); need(await J(pg,NM)==['A','A2= A','B','B2','C'],await J(pg,NM))
        await pg.click('#tAdd'); await pg.click('[data-rp=A]'); await W(500); need(await J(pg,NM)==['A','A2= A','B','B2','C','A3= A'],await J(pg,NM)); r=await J(pg,"[...document.querySelectorAll('.blk')].map(b=>[b.scrollWidth<=b.clientWidth+1,b.firstElementChild.scrollWidth<=b.firstElementChild.clientWidth+1,b.getBoundingClientRect().right<=innerWidth])"); need(all(all(x) for x in r),r)
        await pg.click('.blk[data-i="3"] [data-a=mn]'); await pg.click('#qE'); await W(); need(await J(pg,'[__md.ui.l,__md.lab]')==['m','B2'],await J(pg,NOW))
    async with chk('D27',pfx+'Sayfa yenilenince ayrı yerler, sıra ve seçili yer duruyor; cihaz kontrolleri yeşil'):
        await tap(1,30); p0=await J(pg,PLC); s0=await J(pg,'JSON.stringify([__md.song.parts,__md.song.form])'); await W(200); await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await W(400); need(await J(pg,'__md.song.id')=='pyer' and await J(pg,PLC)==p0 and await J(pg,'JSON.stringify([__md.song.parts,__md.song.form])')==s0 and await J(pg,'__md.lab')=='B2',(p0,await J(pg,PLC),await J(pg,NOW)))
        for l in 'mt': await pg.click(f'[data-t={l}]'); await W(200); bad=[r for c in ('D27','D21') for r in await J(pg,"__md.CHK.run({dev:true,only:'%s'})"%c) if r['st']=='fail']; need(not bad,l+' '+'; '.join(r['name']+' '+r['note'] for r in bad))
        if not wide:
            await opn()
            for k in 'DEFGH': await pg.click('[data-p="+"]'); await pg.click('#pC'); await W(60)
            for w in (390,360):
                await pg.set_viewport_size({'width':w,'height':740}); await W(250); await pg.click('[data-t=t]'); await pg.click('[data-t=m]')
                for k in ('A','H'): await pg.click(f'[data-p={k}]'); await W(120); g=await J(pg,"(()=>{const s=document.querySelector('#parts [aria-pressed=true]').getBoundingClientRect(),p=document.querySelector('#parts [data-p=\"+\"]').getBoundingClientRect();return[s.left>=0&&s.right<=p.left+1,p.right<=innerWidth+1,document.documentElement.scrollWidth<=innerWidth,__md.G.rh>=11,__md.ui.part]})()"); need(g==[True,True,True,True,k],(w,k,g))
            await pg.set_viewport_size({'width':390,'height':740}); await W(200); await shot(pg,tag+'yerler_uzun')
# ---------- Intro, Vamp, birleştirme ve ad: az ve büyük bölüm (D27) ----------
async def form_checks(pg,J,need,chk,shot,pfx,wide=False):
    tag='w_' if 'WebKit' in pfx else 'g_' if pfx else 'p_'; W=lambda ms=200: pg.wait_for_timeout(ms); NM="__md.T.places(__md.song).map(x=>x.nm+(x.first?'':'='+x.on)).join(' ')"; TOAST="document.getElementById('toast').textContent"
    SES="JSON.stringify(__md.T.formSeq(__md.song).ev.map(e=>[Math.round(e.t),Math.round(e.l),e.k,e.n,Math.round(e.v*100)].join()).sort())"
    sg=_flow(); sg.update(id='pbuyuk',name='Büyük',updated=4,form=[{'p':p,'n':1,'on':on,'x':x} for p,on,x in(('A','m','riff'),('A','mb','bas girer'),('B','mcb','soru'),('C','mcb','cevap'),('B','mcb',''),('A','mb','döner'))]); sg['parts']['C']={**sg['parts']['A'],'mel':[[0,24,71],[48,24,74],[96,48,76],[144,36,71]],'cv':'cl'}
    async def row(i,b): await pg.click(f'.blk[data-i="{i}"] [data-a=mn]'); await pg.click(b); await W()
    async def fits(): return await J(pg,"(()=>{const d=document.getElementById('dlg');return d.scrollWidth<=d.clientWidth+1&&[...d.querySelectorAll('button')].filter(b=>b.offsetWidth).every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})})()")
    async with chk('D27',pfx+'“+ Intro” en başa giriyor, bir sonraki bölümün altlığını alıyor; şeritte adıyla, yazısı sığıyor'):
        await J(pg,"(s=>{__md.songs.pbuyuk=s})("+json.dumps(sg)+")"); await pg.evaluate("document.getElementById('bSongs').click()"); await W(); await pg.click(".li[data-id='pbuyuk'] button"); await W(); await pg.click('[data-t=t]'); await W(); await pg.click('#tIn'); need('Intro ekle' in await pg.locator('dialog h2').text_content() and 'En başa' in await pg.locator('#pN').text_content() and 'A altlığını' in await pg.locator('#pD').text_content() and await fits(),await pg.locator('dialog').text_content()); await shot(pg,tag+'intro'); await pg.click('#pD'); await W(400)
        need(await J(pg,NM)=='Intro A A2=A B C B2=B A3=A',await J(pg,NM)); v=await J(pg,"[__md.song.parts.I.mel.length,JSON.stringify(__md.song.parts.I.bass)===JSON.stringify(__md.song.parts.A.bass),__md.song.form[0].on.includes('m'),document.querySelectorAll('#tIn').length,document.querySelector('.blk>button').textContent.trim()]"); need(v==[0,True,True,0,'Intro'],v)
        await pg.click('[data-p=I]'); await W(); need(await J(pg,'[__md.ui.l,__md.lab]')==['m','I']); g=await J(pg,"[...document.querySelectorAll('#parts button')].filter(b=>b.scrollWidth>b.clientWidth+1).map(b=>b.textContent)"); need(g==[],('şeritte sığmayan ad',g)); need(await pg.locator('#parts [aria-pressed=true]').text_content()=='Intro')
    async with chk('D27',pfx+'“+ Vamp” seçilen yerin arkasına ×4 giriyor, tek yer sayılıyor; ×4 çalıyor, doğaçlamaya açılabiliyor'):
        await pg.click('[data-t=t]'); await W(); await pg.click('#tVa'); need('Vamp ekle' in await pg.locator('dialog h2').text_content()); await pg.click('[data-at="4"]'); need('C ile B2 arasına' in await pg.locator('#pN').text_content() and 'C bölümünün altlığı ×4' in await pg.locator('#pT').text_content() and await fits(),await pg.locator('#pT').text_content()); L0=await J(pg,'__md.T.formSeq(__md.song).len'); await pg.click('#pD'); await W(500); need(await J(pg,NM)=='Intro A A2=A B C Vamp B2=B A3=A',await J(pg,NM)); v=await J(pg,"[__md.song.form[5].n,__md.song.form[5].x,__md.T.formSeq(__md.song).len-%d,document.querySelectorAll('.blk[data-i=\"5\"] [data-a=op]').length,document.querySelector('.blk[data-i=\"5\"]').classList.contains('nw')]"%L0); need(v==[4,'işaretle çık',4*4*48,1,True],v); await shot(pg,tag+'vamp')
        r=await J(pg,"[...document.querySelectorAll('.blk')].map(b=>[b.scrollWidth<=b.clientWidth+1,b.firstElementChild.scrollWidth<=b.firstElementChild.clientWidth+1])"); need(all(all(x) for x in r),r); await pg.click('#bUndo'); await pg.click('#bUndo'); need(await J(pg,NM)=='A A2=A B C B2=B A3=A',await J(pg,NM))
        await pg.click('#tAdd'); await pg.click('[data-ty=I]'); need('En başa' in await pg.locator('#pN').text_content()); await pg.click('[data-ty=V]'); need('En sona' in await pg.locator('#pN').text_content()); await pg.click('[data-ty=n]'); need(await pg.locator('#pD').is_hidden() and 'kopyala' in await pg.locator('#pC').text_content()); await pg.keyboard.press('Escape')
    async with chk('D27',pfx+'“Altındakiyle birleştir”: altı yer dört büyük bölüme iniyor, duyulan aynı; bir geri almada eskisi geliyor'):
        s0=await J(pg,SES); await row(0,'#qM'); need(await J(pg,NM)=='A B C B2=B A2' and await J(pg,SES)==s0,await J(pg,NM)); need('8 ölçü' in await J(pg,TOAST),await J(pg,TOAST)); await row(1,'#qM'); await row(1,'#qM'); need(await J(pg,NM)=='A B A2' and await J(pg,SES)==s0,await J(pg,NM)); need(await J(pg,"['A','B','A2'].map(k=>__md.song.parts[k].bars)")==[8,12,4]); await shot(pg,tag+'birlesti')
        await pg.click('[data-t=c]'); await pg.click('[data-p=B]'); await W(); need(await pg.locator('#dom .bar').count()==12); await pg.click('#bPlay'); await W(500); need(await J(pg,'__md.S.playing')); await pg.click('#bPlay'); await pg.click('[data-t=t]'); await W(); await pg.click('#bUndo'); need(await J(pg,NM)=='A B B2 A2' and await J(pg,SES)==s0,await J(pg,NM)); await pg.click('#bRedo')
        await pg.click('.blk[data-i="0"] [data-a=mn]'); need('A + B' in await pg.locator('#qM').text_content()); await pg.keyboard.press('Escape'); await J(pg,"(()=>{__md.T.setBars(__md.song,__md.song.parts.A,8)})()"); await row(0,'#qM'); need('20 ölçü' in await J(pg,TOAST) and await J(pg,NM)=='A B A2',await J(pg,TOAST))
    async with chk('D27',pfx+'“Adını değiştir”: bölüm yeni harfini alıyor, kullanılan harf çeşitleme oluyor; notalar aynı'):
        s0=await J(pg,SES); await row(1,'#qA'); need(await pg.locator('[data-nm=A] small').text_content()=='A2 olur' and await fits(),await pg.locator('[data-nm=A] small').text_content()); await shot(pg,tag+'ad'); await pg.click('[data-nm=C]'); await W(); need(await J(pg,NM)=='A C A2' and await J(pg,SES)==s0,await J(pg,NM)); await pg.click('[data-p=A2]'); await W(); await pg.click('#bBars'); await pg.click('#bNm'); await pg.click('[data-nm=D]'); await W(); need(await J(pg,NM)=='A C D' and await J(pg,'__md.lab')=='D'); await pg.click('#bBars'); need(await pg.locator('#bMg').count()==0); await pg.keyboard.press('Escape'); await pg.click('[data-p=A]'); await pg.click('#bBars'); await pg.click('#bNm'); need(await pg.locator('[data-nm=B]').is_disabled()); await pg.keyboard.press('Escape'); await pg.click('#bUndo'); await pg.click('#bUndo'); need(await J(pg,NM)=='A B A2')
        bad=[r for c in ('D27','D21') for r in await J(pg,"__md.CHK.run({dev:true,only:'%s'})"%c) if r['st']=='fail']; need(not bad,'; '.join(r['name']+' '+r['note'] for r in bad))
    if wide:
        async with chk('D27',pfx+'Q ve W önceki ve sonraki bölüme geçiyor; çalarken de; yazı alanında geçmiyor'):
            await pg.click('[data-p=A]'); await pg.keyboard.press('w'); need(await J(pg,'__md.lab')=='B'); await pg.keyboard.press('w'); await pg.keyboard.press('w'); need(await J(pg,'__md.lab')=='A2'); await pg.keyboard.press('q'); need(await J(pg,'__md.lab')=='B'); await pg.keyboard.press('Space'); await W(300); await pg.keyboard.press('q'); await W(200); need(await J(pg,'[__md.lab,__md.S.playing,__md.S.P.len]')==['A',True,8*48],await J(pg,'[__md.lab,__md.S.playing]')); await pg.keyboard.press('Space'); await pg.click('#gAi'); await pg.fill('#gtQ',''); await pg.locator('#gtQ').press_sequentially('ww'); need(await J(pg,'__md.lab')=='A'); await pg.keyboard.press('Escape'); need(await J(pg,"(()=>{const h=document.querySelector('#pr .hint');return!h||h.scrollWidth<=h.clientWidth+1})()"),'ipucu satırı sığmıyor')
# ---------- Claude’a götür: soru ve parça sohbete gider (D14) ----------
async def got_checks(pg,ctxo,J,need,chk,shot,pfx,solo=False,wide=False):
    tag='w_' if 'WebKit' in pfx else ('s_' if solo else '')+('g_' if wide else 'p_'); Q='B2 çok ani geliyor & biraz sert; nasıl yumuşatırız? #1'; W=lambda ms=200: pg.wait_for_timeout(ms); GOT=[]
    async def fake(route): GOT.append(route.request.url); await route.fulfill(status=200,content_type='text/html',body='<p>sohbet</p>')
    await ctxo.route('https://claude.ai/**',fake); await J(pg,"document.addEventListener('copy',e=>{const a=document.activeElement;window.__cp=a&&a.value?a.value:''},true)")
    sg=_flow(); sg.update(id='pgot',name='Götür <b>&',updated=3,form=[{'p':'A','n':2,'on':'mb','x':'gir'},{'p':'B','n':1,'on':'mcb','x':''},{'p':'B2','n':1,'on':'mcb','x':'ikinci'}]); sg['parts']['B2']={**sg['parts']['B'],'mel':sg['parts']['B']['mel'][:-1]}
    async with chk('D14',pfx+'“Claude’a götür”: yan panel yok; soru yazılınca sohbet soru ve parçanın bütün notalarıyla açılıyor, aynı metin panoda'):
        need(await J(pg,"[__md.env.sample,getComputedStyle(document.getElementById('ai')).visibility,document.getElementById('say').offsetHeight,Math.round(document.getElementById('app').getBoundingClientRect().width)===innerWidth]")==[False,'hidden',0,True],'uygulamanın içinde hâlâ Claude var')
        await J(pg,"(s=>{__md.songs.pgot=s})("+json.dumps(sg)+")"); await pg.evaluate("document.getElementById('bSongs').click()"); await W(); await pg.click(".li[data-id='pgot'] button"); await W(); await pg.click('[data-t=m]'); await pg.click('[data-p=B2]'); await W(); await pg.click('#gAi'); await pg.wait_for_selector('#gtQ'); need('Götür <b>&' in await pg.locator('dialog p').first.text_content() and 'B2, 1. ölçü, Melodi' in await pg.locator('dialog p').first.text_content(),await pg.locator('dialog p').first.text_content())
        await pg.fill('#gtQ',Q); h=await pg.locator('#gtG').get_attribute('href'); need(h.startswith('https://claude.ai/new?q=') and '#' not in h and '&' not in h,h[:80]); x=urllib.parse.parse_qs(urllib.parse.urlparse(h).query)['q'][0]; need(x.startswith(Q+'\n') and all(w in x for w in('kimlik pgot','açık yer: B2, 1. ölçü','[A] 4 ölçü','[B] 4 ölçü','[B2] 4 ölçü','Trafik: A×2(mb) "gir"','A, A2 (= A), B, B2')),x[:500]); need(('claude.ai/artifact/' in x)==(not solo),'defter bağlantısı'); await shot(pg,tag+'gotur')
        bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['name']+' '+r['note'] for r in bad)); g=await J(pg,"[...document.querySelectorAll('#dlg button,#dlg a')].every(b=>{const r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.height>=38})"); need(g,'düğmeler sığmıyor')
        async with ctxo.expect_page() as pp: await pg.click('#gtG')
        p2=await pp.value; await p2.wait_for_load_state(); need(len(GOT)==1 and urllib.parse.parse_qs(urllib.parse.urlparse(GOT[0]).query)['q'][0]==x,GOT[:1]); await p2.close(); need(await J(pg,'window.__cp')==x,'panodaki metin aynı değil'); need('panoda' in await pg.locator('#gtM').text_content()); need(await J(pg,'__md.song.id')=='pgot' and await J(pg,"document.getElementById('dlg').open"))
    async with chk('D14',pfx+'Kopyala aynı metni panoya koyuyor; hazır sorular kutuya yazılıyor; soru kapatınca kaybolmuyor'):
        await J(pg,"window.__cp=''"); await pg.click('#gtC'); await W(); need((await J(pg,'window.__cp')).startswith(Q) and 'Kopyalandı' in await pg.locator('#gtM').text_content()); await pg.click('.x'); await pg.click('#gAi'); need(await pg.locator('#gtQ').input_value()==Q); await pg.click('#gtS button >> nth=1'); need(await pg.locator('#gtQ').input_value()=='B2 nasıl daha akıcı olur?'); need('B2%20nas' in await pg.locator('#gtG').get_attribute('href')); await pg.fill('#gtQ',''); need(urllib.parse.unquote(await pg.locator('#gtG').get_attribute('href')).split('q=',1)[1].startswith('Bu parçama bakar mısın?'))
    async with chk('D14',pfx+'Uzun parça bağlantıya sığmazsa bağlantıda soru, panoda parçanın tamamı; uygulamanın kendi önerileri de buradan açılıyor'):
        await pg.click('.x'); await J(pg,"(()=>{const s=__md.song;for(const k of 'CDEFGH'){const p=JSON.parse(JSON.stringify(s.parts.A));__md.T.setBars(s,p,16);p.mel=[];for(let i=0;i<256;i++)p.mel.push([i*3,3,70+i%7]);s.parts[k]=p;s.form.push({p:k,n:1,on:'mcb',x:''})}})()"); await pg.click('#gAi'); await pg.fill('#gtQ',Q); h=urllib.parse.unquote(await pg.locator('#gtG').get_attribute('href')); need(len(h)<400 and Q in h and 'yapıştırıyorum' in h,len(h)); await J(pg,"window.__cp=''"); await pg.evaluate("document.getElementById('gtG').removeAttribute('target');document.getElementById('gtG').addEventListener('click',e=>e.preventDefault())"); await pg.click('#gtG'); c=await J(pg,'window.__cp'); need(len(c)>13000 and '[H] 16 ölçü' in c,len(c)); need('uzun' in await pg.locator('#gtM').text_content())
        await pg.click('#gtL'); await W(350); need(await pg.locator('#ai.open').count()==1 and 'Parçama bak' in await pg.locator('#qs').text_content()); await pg.click('#aiX'); await W(300)
        await pg.click('#bSongs'); await pg.click('#nw'); await W(); await pg.click('#gAi'); await W(); need(not await J(pg,"document.getElementById('dlg').open") and 'Önce parçaya' in await J(pg,"document.getElementById('toast').textContent"))
async def tall_checks(ctx,J,need,chk,shot):
    for w,h in((1440,870),(1280,640),(1024,560)):
        c,pg=await ctx(w,h,touch=False,pre=SEEDF)
        async with chk('D21',f'Uzun sohbette ekranın altı kesilmiyor ({w}×{h})'):
            await J(pg,"(()=>{const l=document.getElementById('log');for(let i=0;i<30;i++){const p=document.createElement('p');p.textContent='Uzun bir sohbet satırı, parça hakkında birkaç cümle daha. '.repeat(4);l.append(p)}document.getElementById('ai').classList.add('open')})()"); await pg.wait_for_timeout(450)
            v=await J(pg,"(()=>{const b=s=>Math.round(document.querySelector(s).getBoundingClientRect().bottom),l=document.getElementById('log');return[b('#app'),b('#tabs'),b('#ai'),innerHeight,l.scrollHeight>l.clientHeight+100,l.clientHeight,document.getElementById('roll').clientHeight]})()"); need(max(v[:3])<=v[3] and v[4] and v[5]>=120 and v[6]>=150,v)
            await shot(pg,f'g_uzun_sohbet_{w}')
        await c.close()

MOCK=r'''
window.__saved=[];window.__prompts=[];window.__opts=[];
const smp=async()=>({text:'x',truncated:false});smp.limits=async()=>({});
smp.json=async(i,o)=>{window.__prompts.push(i);window.__opts.push({effort:o.effort});const dp=i[i.length-1].content.includes('ayrıntılı inceleme isteği');const r={...(dp?{points:[{part:'A',bar:1,text:'Motif burada kuruluyor, bunu koru.'},{part:'b',bar:9,layer:'c',text:'Burada nefes var, bölüm açılıyor.'},{part:'Z',bar:1,text:'Olmayan bölüm'}]}:{}),say:"Melodin A notasında asılı kalıyor. Altına az hareket koyalım.",cards:[{title:"Askıda",why:"Nefes alan, karar vermeyen bir hava.",do:{part:"A",chords:["Dm9","G7sus4","Fmaj9","A7sus4"],comp:"long",bass:"pedal"}},{title:"Ride açık",why:"Boşluklu.",do:{part:"A",drums:{steps:2,ride:"x..x..x.",kick:"o......."}}},{title:"Bozuk",why:"",do:{chords:["Hx"]}}],next:["Daha koyu olsun"]};const t=JSON.stringify(r);for(let k=20;k<t.length;k+=60){await new Promise(z=>setTimeout(z,10));o.onText({text:t.slice(0,k),delta:""})}return r};
window.__store={};window.claude={use:async n=>n==='sample'?smp:n==='downloads'?{save:async({filename,data})=>{const b=new Uint8Array(await new Blob([data]).arrayBuffer());let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));window.__saved.push([filename,btoa(s)]);return{status:'saved'}}}:n==='db'?{collection:c=>({onSnapshot:f=>{setTimeout(()=>f({docs:(window.__seed||[]).map(d=>({data:()=>d})),metadata:{fromCache:false}}),40);return()=>{}},doc:id=>({set:async d=>{window.__store[id]=d}})})}:null};
navigator.requestMIDIAccess=async()=>{const i={name:'Test Keys'};window.__min=i;return{inputs:new Map([['1',i]]),onstatechange:null}};
'''
SHOTS=[]
# ---------- kayıt (D30), seçim, ölçü ekleme, klavyeden akor ----------
def _rsong():
    mel=[]
    for b in range(8): mel+=[[b*48,12,69],[b*48+12,12,72],[b*48+24,24,71-2*(b%2)]]
    P=lambda n,m,bs,ch: dict(bars=n,mel=m,bass=bs,bm='own',ch=ch,cm='long',cv='',cl='',cx={},dr=[])
    return dict(v=1,id='prec',name='Kayıt denemesi',bpm=120,num=4,den=4,root=9,scale='minor',swing=0,ms='egtr',cs='piano',st='',skip=[],vol=dict(m=1,c=.8,b=.9,d=.8),form=[dict(p='A',n=1,on='mcbd',x=''),dict(p='B',n=1,on='mcbd',x='')],parts=dict(A=P(8,mel,[[b*48,48,45 if b%2==0 else 41] for b in range(8)],['Am9','','Fmaj7','']*4),B=P(4,[[0,24,76],[144,36,74]],[[0,48,38]],['Dm9','']+['']*6)),updated=1700000000000)
SEEDR="try{if(!sessionStorage.getItem('sr')){sessionStorage.setItem('sr','1');localStorage.setItem('md.inst','1');localStorage.setItem('md.midi','1');localStorage.setItem('md.plH','1');localStorage.setItem('md.stH','1');localStorage.setItem('md.songs',JSON.stringify({prec:%s}));localStorage.setItem('md.ui',JSON.stringify({id:'prec',l:'m',part:'A'}))}}catch(e){}\n"%json.dumps(_rsong())+r"""
if(!navigator.requestMIDIAccess)navigator.requestMIDIAccess=0;navigator.requestMIDIAccess=async()=>{const i={name:'Test Keys'};window.__min=i;return{inputs:new Map([['1',i]]),onstatechange:null}};
/* L: [[bas, kalk, nota]] kaydın başından beri tık; kaydın kendi saatine göre basar */
window.__midi=(on,n)=>__min.onmidimessage({data:[on?144:128,n,90]});
window.__play=async L=>{const w=t=>new Promise(r=>setTimeout(r,t)),E=[];for(const[a,b,n]of L){E.push([a,1,n]);E.push([b,0,n])}E.sort((x,y)=>x[0]-y[0]||x[1]-y[1]);for(const[t,c,n]of E){while(__md.S.playing&&!(__md.S.abs()>=t))await w(2);__midi(c,n)}await w(30)};
"""
async def rec_checks(pg,J,need,chk,shot,pfx,wide=False):
    M="JSON.stringify(__md.song.parts.A.mel)"; W=pg.wait_for_timeout; tag='rw_' if wide else 'r_' if not pfx else 'rk_'; m0=await J(pg,M); mel0=json.loads(m0)
    A=lambda: J(pg,'__md.song.parts.A.mel')
    async def bar(i): x,y=await bn_xy(pg,i); await pg.mouse.click(x,y); await W(90)
    async def opts(**k):
        await pg.click('#bRo'); await W(60)
        for a,v in k.items():
            if a=='q': await pg.select_option('#oQ',str(v))
            elif a=='split': await pg.set_checked('#oB',bool(v))
            else: await pg.click(f'[data-o={a}] [data-v="{v}"]')
        await pg.click('.x')
    async def stopped(): await pg.wait_for_function('!__md.S.playing&&!__md.rec',timeout=15000); await W(120)
    async with chk('D30',pfx+'Kayıt seçilen ölçüden başlıyor: önce sayıyor, yazdığı yalnız oraya giriyor'):
        await bar(4); need('5. ölçüden yaz' in await pg.inner_text('#bRec'),await pg.inner_text('#bRec')); await pg.click('#bRec'); await W(350)
        r=await J(pg,"[__md.rec,__md.S.abs()<0,__md.ui.bar,document.getElementById('bRec').textContent,__md.S.P.len]"); need(r[0]=={'a':4,'b':8,'cl':48} and r[1] and r[2]==4 and r[3].startswith('Sayıyor') and r[4]==192,r); await shot(pg,tag+'sayim')
        await J(pg,"__play([[0,11,76],[12,23,77],[24,46,79]])"); await pg.click('#bRec'); await W(150); a=await A(); new=[e for e in a if e[2]>75]; need(new==[[192,12,76],[204,12,77],[216,24,79]],new); need([e for e in a if e[2]<=75]==mel0,'eski notalar değişti')
        need(await J(pg,'__md.take')=={'n':3,'a':4,'b':8,'raw':3},await J(pg,'__md.take')); need(await pg.locator('#tkP').count()==1 and '3 nota' in await pg.inner_text('#pr')); await shot(pg,tag+'bitti')
    async with chk('D30',pfx+'Biten kayıt: dinle oradan çalıyor; bütün kayıt tek geri al adımı, yinele geri getiriyor'):
        await pg.click('#tkP'); await W(250); need(await J(pg,'__md.S.pos()>=192')); await pg.click('#bPlay'); await pg.click('#bUndo'); need(await J(pg,M)==m0,'geri alınmadı'); need(await pg.locator('#tkP').count()==0 and await pg.locator('#bRec').count()==1); await pg.click('#bRedo'); need(len(await A())==len(mel0)+3); await pg.click('#bUndo')
    async with chk('D30',pfx+'Yerine yaz, iki ölçü, sonunda dur: eskiler o sırada susuyor, yalnız o ölçüler değişiyor'):
        await opts(len=2,rep=1,loop=0); await bar(2); need('3–4. ölçülere yaz' in await pg.inner_text('#bRec'),await pg.inner_text('#bRec')); await pg.click('#bRec'); await W(100); r=await J(pg,"[__md.S.P.ev.some(e=>e.k==='m'),__md.S.P.ev.some(e=>e.k==='b'),__md.S.P.loop,__md.S.P.len]"); need(r==[False,True,False,96],r)
        await J(pg,"__play([[0,23,64],[24,46,67],[48,92,65]])"); await stopped(); a=await A(); need([e for e in a if 96<=e[0]<192]==[[96,24,64],[120,24,67],[144,48,65]],[e for e in a if 96<=e[0]<192]); need([e for e in a if not 96<=e[0]<192]==[e for e in mel0 if not 96<=e[0]<192],'komşu ölçüler değişti')
    async with chk('D30',pfx+'Yeniden: son kaydı siler, aynı ölçüden baştan başlar; hiç çalınmazsa eskiler durur'):
        await pg.click('#tkR'); await W(250); need(await J(pg,M)==m0,'son kayıt silinmedi'); need(await J(pg,'__md.rec')=={'a':2,'b':4,'cl':48}); await pg.wait_for_function('__md.S.abs()>20',timeout=8000); await pg.click('#bRec'); await W(120); need(await J(pg,M)==m0 and await J(pg,'__md.take')==None,'boş kayıt notaları sildi')
    async with chk('D30',pfx+'Ritim sonradan değişiyor: üçleme kendiliğinden bulunuyor, sekizliğe ve geri çevrilebiliyor'):
        await pg.click('#bRec'); await J(pg,"__play([[0,3.6,69],[4,7.6,71],[8,11.6,72],[12,23,74],[24,27.6,72],[28,31.6,71],[32,35.6,69],[36,47,67]])"); await pg.click('#bRec'); await W(120); f="__md.song.parts.A.mel.filter(e=>e[0]>=96&&e[0]<144).map(e=>e[0]-96)"; r=await J(pg,f); need(r==[0,4,8,12,24,28,32,36],r)
        await pg.select_option('#tkQ','6'); await W(100); r=await J(pg,f); need(all(x%6==0 for x in r),r); await pg.select_option('#tkQ','0'); await W(100); r=await J(pg,f); need(r==[0,4,8,12,24,28,32,36],r); await pg.click('#tkX'); need(await J(pg,M)==m0,'Sil tek seferde silmedi')
        if await J(pg,'__md.S.playing'): await pg.click('#bPlay')
    async with chk('D30',pfx+'İlk notamda başla: basılana kadar bekliyor, ilk nota ölçünün başında, sonrakiler kaymıyor'):
        await opts(cnt='n',len=0,rep=0,loop=1); await bar(5); await pg.click('#bRec'); await W(300); need(await J(pg,'[__md.S.playing,__md.rec.a]')==[False,5]); await shot(pg,tag+'bekliyor')
        r=await J(pg,"""(async()=>{const w=t=>new Promise(r=>setTimeout(r,t)),sp=60000/120/12,t0=performance.now(),at=async(k,on,n)=>{while(performance.now()-t0<k*sp)await w(1);__midi(on,n)};await at(0,1,76);const a0=__md.S.abs();await at(10,0,76);await at(12,1,77);const a1=__md.S.abs();await at(22,0,77);await at(24,1,79);await at(46,0,79);await at(48,1,81);const a3=__md.S.abs();await at(70,0,81);await w(30);return[a0,a1,a3]})()"""); await pg.click('#bRec'); await W(120); a=[e for e in await A() if e[2]>75]; need(a==[[240,12,76],[252,12,77],[264,24,79],[288,24,81]],(a,r)); need(abs(r[0])<2 and abs(r[1]-12)<2.5 and abs(r[2]-48)<2.5,r); await pg.click('#bUndo')
    async with chk('D30',pfx+'Önceki ölçüyle giriş: bölüm içinde bir önceki ölçü, ilk ölçüde formda önden gelen bölümün sonu duyuluyor'):
        await opts(cnt='p'); await bar(3); await pg.click('#bRec'); r=await J(pg,"[__md.S.P.cnt.filter(c=>c.e).length,__md.rec.cl,__md.S.P.cnt.filter(c=>c.e).some(c=>c.e.k==='m')]"); need(r[0]>=2 and r[1]==48 and r[2],r); await pg.click('#bRec'); await pg.click('[data-p=B]'); await W(150); await pg.click('#bRec'); r=await J(pg,"__md.S.P.cnt.filter(c=>c.e).map(c=>c.e.n)"); need(len(r)>=1,r); await pg.click('#bRec'); await pg.click('[data-p=A]'); await W(150); await opts(cnt='1')
    async with chk('D30',pfx+'Yavaş kayıt: çalma yavaşlıyor, notalar yine doğru yerde, parçanın temposu aynı'):
        await opts(tp='0.7'); await bar(1); await pg.click('#bRec'); r=await J(pg,'[__md.S.P.bpm,__md.song.bpm]'); need(abs(r[0]-84)<.01 and r[1]==120,r); await J(pg,"__play([[0,11,76],[18,23,77],[24,46,79]])"); await pg.click('#bRec'); await W(120); a=[e for e in await A() if e[2]>75]; need([e[0] for e in a]==[48,66,72],a); await pg.click('#tkX'); await opts(tp='1')
    async with chk('D30',pfx+'Sol el basa, sağ el melodiye: tek kayıtta iki ses, tek geri al'):
        await opts(split=1); b0=await J(pg,'JSON.stringify(__md.song.parts.A.bass)'); await bar(6); await pg.click('#bRec'); await J(pg,"__play([[0,46,50],[0,23,76],[24,46,77]])"); await pg.click('#bRec'); await W(120); r=await J(pg,"[__md.song.parts.A.bass.filter(e=>e[2]===50),__md.song.parts.A.mel.filter(e=>e[2]>75)]"); need(r==[[[288,48,50]],[[288,24,76],[312,24,77]]],r); await pg.click('#bUndo'); need(await J(pg,M)==m0 and await J(pg,'JSON.stringify(__md.song.parts.A.bass)')==b0); await opts(split=0)
    async with chk('D30',pfx+'Devamını yaz: “+ 4 ölçü” bölümü uzatıyor, kayıt yeni ölçüden başlıyor; ayar penceresi sığıyor'):
        await pg.click('#bRo'); await W(80); g=await J(pg,"(()=>{const d=document.getElementById('dlg'),b=document.getElementById('oG').getBoundingClientRect();return[d.scrollWidth<=d.clientWidth+1,b.bottom<=innerHeight+1,b.height>=44]})()"); need(g==[True,True,True],g); await shot(pg,tag+'ayar'); await pg.click('#wP'); await W(120); need(await J(pg,'__md.song.parts.A.bars')==12 and '9' in await pg.inner_text('#oG'),await pg.inner_text('#oG')); await pg.click('.x'); await pg.click('#bUndo'); need(await J(pg,'__md.song.parts.A.bars')==8)
    async with chk('D30',pfx+'Basılı tutulan nota kayıt durunca da yazılıyor; davul kaydı da seçilen ölçüden'):
        await bar(4); await pg.click('#bRec'); await pg.wait_for_function('__md.S.abs()>=0',timeout=8000,polling=4); await J(pg,"__midi(1,76)"); await pg.wait_for_function('__md.S.abs()>=34',timeout=8000,polling=10); await pg.click('#bRec'); await W(100); await J(pg,"__midi(0,76)"); a=[e for e in await A() if e[2]==76]; need(len(a)==1 and a[0][0]==192 and a[0][1]>=30,a); await pg.click('#bUndo')
        await pg.click('[data-t=d]'); await W(150); await bar(3); await pg.click('#bRec'); await J(pg,"__play([[0,2,36],[12,14,38],[24,26,36],[36,38,38]])"); await pg.click('#bRec'); await W(100); r=await J(pg,"__md.song.parts.A.dr.map(e=>[e[0],e[1]])"); need(r==[[144,'kick'],[156,'sn'],[168,'kick'],[180,'sn']],r); await pg.click('#tkX'); await pg.click('[data-t=m]'); await W(150); need(await J(pg,M)==m0)
    async with chk('D30',pfx+'MIDI zamanlaması: sayfa 90 ms’ye kadar takılsa da her nota basıldığı anda yazılıyor (en çok 6 ms sapma)'):
        await opts(cnt='1',len=0,rep=0,loop=1,q=1); await bar(0); await pg.click('#bRec'); await pg.wait_for_function('__md.S.abs()>=-20',timeout=8000,polling=10)
        r=await J(pg,"""(async()=>{const S=__md.S,w=t=>new Promise(r=>setTimeout(r,t)),sp=60000/120/12,p0=(()=>{const v=[];for(let i=0;i<60;i++){const p=performance.now();v.push(p-S.tickAt(p)*sp)}v.sort((a,b)=>a-b);return v[30]})(),T=[0,12.3,17.6,24.4,35.8,48.5,52,56.2,60,71.5,84.3,96],E=[];T.forEach((t,i)=>{E.push([t,144,60+i]);E.push([t+6,128,60+i])});E.sort((a,b)=>a[0]-b[0]);let k=0;
          for(const[t,c,n]of E){const ts=p0+t*sp;while(performance.now()<ts)await w(1);const late=[0,35,90,10,60][k++%5],q=performance.now();while(performance.now()-q<late*.6);__min.onmidimessage({data:[c,n,90],timeStamp:ts})}await w(40);document.getElementById('bRec').click();await w(60);
          const m=__md.song.parts.A.mel.filter(e=>e[2]>=60&&e[2]<72&&![69,72,71].includes(e[2])||0);return{T,got:T.map((t,i)=>{const L=__md.song.parts.A.mel.filter(e=>e[2]===60+i).map(e=>e[0]);return L.reduce((a,b)=>Math.abs(b-t)<Math.abs(a-t)?b:a,1e9)})}})()"""); dev=[abs(a-b)*60000/120/12 for a,b in zip(r['T'],r['got'])]; print('       sapma ms:',[round(x,1) for x in dev]); need(max(dev)<=6,(r,dev)); await pg.click('#bUndo'); need(await J(pg,M)==m0); await opts(q=0)
    async with chk('D30',pfx+'Kayıt sürerken parça yerinde oynamıyor: notalar tur dönünce topluca yazılıyor, çalan ses kesilmiyor'):
        await opts(len=1); await bar(2); await pg.click('#bRec'); await J(pg,"(()=>{window.__up=0;const S=__md.S,u=S.update;S.update=o=>{window.__up++;return u(o)}})()"); await J(pg,"__play([[0,5,76],[12,17,77],[24,29,79]])"); r=await J(pg,'[__up,'+M+']'); need(r==[0,m0],'çalarken yeniden kuruldu'); await pg.wait_for_function('__md.S.abs()>52',timeout=8000,polling=10); r=await J(pg,'[__up,__md.song.parts.A.mel.filter(e=>e[2]>75).map(e=>[e[0],e[2]])]'); need(r[0]>=1 and r[1]==[[96,76],[108,77],[120,79]],r); await J(pg,"__play([[60,70,81]])"); await pg.click('#bRec'); await W(100); r=await J(pg,'__md.song.parts.A.mel.filter(e=>e[2]>75).map(e=>[e[0],e[2]])'); need(r==[[96,76],[108,77],[108,81],[120,79]],r); await pg.click('#bUndo'); need(await J(pg,M)==m0,'tek adımda geri alınmadı'); await opts(len=0)
    async with chk('D30',pfx+'Klavye ayarı: 45 ms geç basan için fark ölçülüyor ve sonraki kayıttan çıkarılıyor'):
        await pg.click('#bRo'); await pg.click('#oK'); await pg.click('#mic'); await J(pg,"""(async()=>{const S=__md.S,w=t=>new Promise(r=>setTimeout(r,t));await w(500);const sp=50,p=performance.now(),p0=p-S.tickAt(p)*sp;for(let b=4;b<16;b++){const ts=p0+b*12*sp+45+(b%3-1)*6;while(performance.now()<ts)await w(2);__min.onmidimessage({data:[144,60,90],timeStamp:ts});__min.onmidimessage({data:[128,60,0],timeStamp:ts+1})}})()"""); await pg.wait_for_function("document.getElementById('kcT').textContent.startsWith('Tamam')",timeout=8000); k=await J(pg,'__md.RO.kl'); need(abs(k-.045)<.006,k); await shot(pg,tag+'klavye'); await pg.click('#kcB'); need('45 ms' in await pg.inner_text('.dl') or '4' in await pg.inner_text('.dl')); await pg.click('.x')
        await opts(q=1); await bar(0); await pg.click('#bRec'); await pg.wait_for_function('__md.S.abs()>=-20',timeout=8000,polling=10); await J(pg,"""(async()=>{const S=__md.S,w=t=>new Promise(r=>setTimeout(r,t)),sp=60000/120/12,p=performance.now(),p0=p-S.tickAt(p)*sp;for(const t of[0,12,24,36]){const ts=p0+t*sp+45;while(performance.now()<ts)await w(2);__min.onmidimessage({data:[144,76,90],timeStamp:ts});await w(60);__min.onmidimessage({data:[128,76,0],timeStamp:ts+60})}document.getElementById('bRec').click();await w(60)})()"""); r=await J(pg,'__md.song.parts.A.mel.filter(e=>e[2]===76).map(e=>e[0])'); need(len(r)==4 and all(abs(a-b)<.2 for a,b in zip(r,[0,12,24,36])),r); await pg.click('#bUndo'); await pg.click('#bRo'); await pg.click('#oK'); await pg.click('#kcD'); need(await J(pg,'__md.RO.kl')==None); await pg.click('.x'); await opts(q=0)
    async with chk('D30',pfx+'Basış şiddeti yazılıyor, istenirse yazılmıyor'):
        await bar(1); P="(async()=>{const w=t=>new Promise(r=>setTimeout(r,t));while(!(__md.S.abs()>=0))await w(3);__min.onmidimessage({data:[144,76,25]});while(!(__md.S.abs()>=10))await w(3);__min.onmidimessage({data:[128,76,0]});document.getElementById('bRec').click();await w(60);return __md.song.parts.A.mel.filter(e=>e[2]===76)})()"; await pg.click('#bRec'); r=await J(pg,P); need(r==[[48,12,76,.38]],r); await pg.click('#bUndo'); need(await J(pg,M)==m0)
    async with chk('D7',pfx+'Akor ekranında klavyede basılan akorun adı görünüyor, dokununca konuyor ve sıradaki ölçüye geçiyor'):
        await pg.click('[data-t=c]'); await W(150); await bar(2); await J(pg,"(()=>{for(const n of[44,60,63,67])__midi(1,n);for(const n of[44,60,63,67])__midi(0,n)})()"); await W(80); need('Abmaj7' in await pg.inner_text('[data-hc] >> nth=0'),await pg.inner_text('#pr')); await shot(pg,tag+'akor'); await pg.click('[data-hc] >> nth=0'); await W(100); r=await J(pg,'[__md.song.parts.A.ch[4],__md.ui.slot]'); need(r==['Abmaj7',6],r); await pg.click('#bUndo')
    async with chk('D30',pfx+'Akorlar da çalarken yazılıyor: her akor kendi ölçüsüne'):
        await bar(4); await pg.click('#bRec'); await J(pg,"__play([[0,40,50],[0,40,65],[0,40,69],[0,40,72],[48,90,43],[48,90,62],[48,90,67],[48,90,71]])"); await pg.click('#bRec'); await W(120); r=await J(pg,'__md.song.parts.A.ch'); need(r[:8]==['Am9','','Fmaj7','']*2 and r[8]=='Dm7' and r[10]=='G' and r[12:]==['Am9','','Fmaj7',''],r); await pg.click('#tkX'); need((await J(pg,'__md.song.parts.A.ch'))[8]=='Am9'); await pg.click('[data-t=m]'); await W(150)
    async with chk('D5',pfx+'Seç: çevrelenen notalar seçiliyor, birlikte kayıyor; çıkıp inince aynı yere dönüyor'):
        await bar(0); await pg.evaluate("document.getElementById('tSel').scrollIntoView({inline:'center'})"); await pg.click('#tSel'); await W(80); b=await J(pg,"(()=>{const G=__md.G,r=document.getElementById('roll').getBoundingClientRect(),k=m=>G.R.findIndex(x=>x.m===m);return[k(74),k(65)]})()"); x0,y0=await cell(pg,max(0,b[0]),1); x1,y1=await cell(pg,b[1] if b[1]>=0 else 8,44); await pg.mouse.move(x0,y0); await pg.mouse.down(); await pg.mouse.move(x1,y1,steps=5); await pg.mouse.up(); await W(80); r=await J(pg,'__md.sel'); need(r==mel0[:3],r); await shot(pg,tag+'secim')
        await pg.click('#sU'); r=await J(pg,'__md.sel.map(e=>e[2])'); need(r==[71,74,72],r); await pg.click('#sD'); need(await J(pg,M)==m0); await pg.click('#sR'); need(await J(pg,'__md.sel.map(e=>e[0])')==[6,18,30]); await pg.click('#sL'); need(await J(pg,M)==m0)
        x,y=await cell(pg,await J(pg,"__md.G.R.findIndex(r=>r.m===69)"),3); x2,y2=await cell(pg,await J(pg,"__md.G.R.findIndex(r=>r.m===71)"),3); await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x,(y+y2)/2,steps=3); await pg.mouse.move(x,y2,steps=3); await pg.mouse.up(); await W(80); r=await J(pg,'__md.sel.map(e=>e[2])'); need(r==[71,74,72],r); await pg.click('#bUndo'); need(await J(pg,M)==m0)
    async with chk('D5',pfx+'Yerine oturt: çaldığın gibi yazılmış notalar seçilip vuruşa oturtuluyor'):
        if await pg.locator('#sE').count(): await pg.evaluate("document.getElementById('sE').scrollIntoView({inline:'center'})"); await pg.click('#sE')
        await opts(q=1); await bar(4); await pg.click('#bRec'); await J(pg,"__play([[0.4,9,76],[12.6,20,77],[24.4,33,79],[36.5,45,76]])"); await pg.click('#bRec'); await W(120); a=[e[0] for e in await A() if e[2]>75]; need(len(a)==4 and any(x%6 for x in a),a); await pg.click('#tkO'); x,y=await pg.evaluate("(()=>{const r=document.getElementById('roll').getBoundingClientRect(),G=__md.G;return[r.left+G.gut+(4*48+8-G.x0)*G.tw,r.top+10]})()"); await pg.mouse.click(x,y); await W(150); await pg.click('#mS'); await pg.evaluate("document.getElementById('sQ').scrollIntoView({inline:'center'})"); await pg.click('#sQ'); await W(80); a=[e[0] for e in await A() if e[2]>75]; need(a==[192,204,216,228],a); await pg.click('#bUndo'); await pg.click('#bUndo'); need(await J(pg,M)==m0)
        if await pg.locator('#sE').count(): await pg.evaluate("document.getElementById('sE').scrollIntoView({inline:'center'})"); await pg.click('#sE')
        await opts(q=0)
    async with chk('D5',pfx+'Seçileni arkasına bir daha yaz, kaydır, sil; her adım geri alınıyor; Bitti’den sonra dokunmak yine nota yazıyor'):
        await pg.evaluate("document.querySelector('#pr').scrollLeft=0"); await J(pg,"document.getElementById('bUndo').blur()"); await pg.click('#tSel') if await J(pg,"document.getElementById('tSel').getAttribute('aria-pressed')")=='false' else None
        await bar(7); await pg.evaluate("(()=>{const r=document.getElementById('roll').getBoundingClientRect();window.__bx=[r.left,r.top]})()"); nb=await J(pg,"__md.ui.bar"); x,y=await pg.evaluate("[__bx[0]+__md.G.gut+(7*48+8-__md.G.x0)*__md.G.tw,__bx[1]+10]"); await pg.mouse.click(x,y); await W(150); await pg.click('#mS'); await W(100); r=await J(pg,'__md.sel'); need(r==mel0[21:],r)
        await pg.click('#s2'); await W(150); r=await J(pg,'[__md.song.parts.A.bars,__md.sel]'); need(r[0]==9 and r[1]==[[e[0]+48,e[1],e[2]] for e in mel0[21:]],r); await pg.click('#sD'); await pg.evaluate("document.getElementById('sX').scrollIntoView({inline:'center'})"); await pg.click('#sX'); need(len([e for e in await A() if e[0]>=384])==0); 
        for _ in range(3): await pg.click('#bUndo')
        need(await J(pg,M)==m0 and await J(pg,'__md.song.parts.A.bars')==8); 
        if await pg.locator('#sE').count(): await pg.evaluate("document.getElementById('sE').scrollIntoView({inline:'center'})"); await pg.click('#sE')
        need(await J(pg,"document.getElementById('tSel').getAttribute('aria-pressed')")=='false'); await bar(0); x,y=await cell(pg,1,40); await pg.mouse.click(x,y); need(len(await A())==len(mel0)+1); await pg.click('#bUndo')
    async with chk('D15',pfx+'Ölçü menüsü: önüne boş ölçü, arkasına bir daha, çıkar; buradan yaz'):
        p0=await J(pg,'JSON.stringify(__md.song.parts.A)')
        async def menu(i): await bar(i); x,y=await pg.evaluate("(()=>{const r=document.getElementById('roll').getBoundingClientRect(),G=__md.G;return[r.left+G.gut+(%d*48+8-G.x0)*G.tw,r.top+10]})()"%i); await pg.mouse.click(x,y); await W(160)
        await menu(2); await shot(pg,tag+'menu'); await pg.click('#mI'); await W(150); r=await J(pg,"[__md.song.parts.A.bars,__md.song.parts.A.mel.some(e=>e[0]>=96&&e[0]<144),__md.song.parts.A.mel.filter(e=>e[0]>=144&&e[0]<192).length]"); need(r==[9,False,3],r); await pg.click('#bUndo'); need(await J(pg,'JSON.stringify(__md.song.parts.A)')==p0)
        await menu(1); await pg.click('#mD'); await W(150); r=await J(pg,"[__md.song.parts.A.bars,__md.song.parts.A.ch.filter((c,i)=>!(i%2)).slice(0,4),__md.song.parts.A.bass.slice(0,4).map(e=>e[2])]"); need(r==[9,['Am9','Fmaj7','Fmaj7','Am9'],[45,41,41,45]],r); await pg.click('#bUndo'); await menu(0); await pg.click('#mZ'); await W(150); need(await J(pg,'[__md.song.parts.A.bars,__md.song.parts.A.ch[0]]')==[7,'Fmaj7']); await pg.click('#bUndo'); need(await J(pg,'JSON.stringify(__md.song.parts.A)')==p0)
        await menu(3); await pg.click('#mR'); await W(200); need(await J(pg,'__md.rec&&__md.rec.a')==3); await pg.click('#bRec'); need(await J(pg,M)==m0)
    async with chk('D3',pfx+'Ritmi vur seçilen ölçülere: öbür ölçüler duruyor, önerilen sesler de yalnız oraya'):
        await pg.click('#bTap'); await pg.click('#wR [data-b="6"]'); need('7–8' in await pg.inner_text('#tpT'),await pg.inner_text('#tpT'))
        await J(pg,"(async()=>{const w=t=>new Promise(r=>setTimeout(r,t)),M=document.getElementById('mic'),h=()=>M.onpointerdown(new PointerEvent('pointerdown',{cancelable:true}));h();for(const t of[0,12,18,24,48]){while(!(__md.S.pos()!==null&&__md.S.pos()>=t))await w(2);h()}})()"); await pg.wait_for_function('!__md.S.playing',timeout=20000); await W(300); a=await A(); need([e for e in a if e[0]<288]==[e for e in mel0 if e[0]<288],'öbür ölçüler değişti'); need([e[0] for e in a if e[0]>=288]==[288,300,306,312,336],a); await pg.click('.card button.k >> nth=0'); await W(200); a=await A(); need([e for e in a if e[0]<288]==[e for e in mel0 if e[0]<288] and len({e[2] for e in a if e[0]>=288})>1,'sesler yanlış yere'); await pg.click('#bUndo'); await pg.click('#bUndo'); need(await J(pg,M)==m0)
        if await pg.locator('#ai.open').count(): await pg.click('#aiX')
    async with chk('D1',pfx+'Söylenen ya da az önce çalınan, seçilen ölçüden konuyor; gerisi duruyor'):
        await bar(2); await J(pg,"__md.review({ns:[{s:0,d:.4,m:76},{s:.5,d:.4,m:77},{s:1,d:.9,m:79}],exact:1,snap:0,trans:0})"); await W(150); need('3. ölçüden' in await pg.inner_text('#rW [aria-pressed=true]')); await pg.click('#rOk'); await W(250); a=await A(); need([e for e in a if 96<=e[0]<144]==[[96,12,76],[108,12,77],[120,24,79]] and [e for e in a if not 96<=e[0]<144]==[e for e in mel0 if not 96<=e[0]<144],a); need(await J(pg,'__md.S.pos()>=96')); await pg.click('#bPlay'); await pg.click('#bUndo'); need(await J(pg,M)==m0)
    async with chk('D22',pfx+'Parça dosyası sayfanın üstüne bırakılınca açılıyor'):
        await J(pg,"(()=>{const s=JSON.parse(JSON.stringify(__md.song));s.name='Bırakılan';const d=new DataTransfer();d.items.add(new File([JSON.stringify(s)],'x.json',{type:'application/json'}));dispatchEvent(new DragEvent('drop',{dataTransfer:d,bubbles:true,cancelable:true}))})()"); await W(300); r=await J(pg,'[__md.song.name,__md.song.id!=="prec",Object.keys(__md.songs).length]'); need(r==['Bırakılan',True,2],r); await pg.click('#bSongs'); await W(150); await pg.click(".li[data-id='prec'] button"); await W(200); need(await J(pg,M)==m0)
    if wide:
        async with chk('D30',pfx+'Klavyeden: R yazar ve bitirir, ⇧R yeniden; ⇧ sürükle seçer, oklar, ⌘D, ⌘C / ⌘V, Sil, Esc'):
            K=pg.keyboard; await bar(1); await K.press('r'); await W(200); need(await J(pg,'__md.rec&&__md.rec.a')==1); await J(pg,"__play([[0,11,76]])"); await K.press('r'); await W(120); need(len(await A())==len(mel0)+1); await K.press('Shift+R'); await W(200); need(await J(pg,M)==m0 and await J(pg,'__md.rec.a')==1); await K.press('r'); await W(100)
            await bar(0); RW="[72,69].map(m=>__md.G.R.findIndex(x=>x.m===m))"; b=await J(pg,RW); x0,y0=await cell(pg,b[0],1); x1,y1=await cell(pg,b[1],44); await K.down('Shift'); await pg.mouse.move(x0,y0); await pg.mouse.down(); await pg.mouse.move(x1,y1,steps=4); await pg.mouse.up(); await K.up('Shift'); await W(60); need(await J(pg,'__md.sel')==mel0[:3]); await K.press('ArrowDown'); await K.press('Shift+ArrowUp'); r=await J(pg,'__md.sel.map(e=>e[2])'); need(r==[79,83,81],r); await K.press('Alt+ArrowDown'); need(await J(pg,'__md.sel.map(e=>e[2])')==[78,82,80]); await K.press('ArrowRight'); need(await J(pg,'__md.sel[0][0]')==6); await K.press('Control+d'); await W(100); need(await J(pg,'__md.sel[0][0]')==54); await K.press('Delete'); need(await J(pg,'__md.sel.length')==0)
            for _ in range(6): await K.press('Control+z')
            need(await J(pg,M)==m0,await J(pg,M)); await bar(0); await W(150); await J(pg,"window.__cd=null;addEventListener('copy',e=>{window.__cd=e.clipboardData.getData('text')})"); b=await J(pg,RW); x0,y0=await cell(pg,b[0],1); x1,y1=await cell(pg,b[1],44); await K.down('Shift'); await pg.mouse.move(x0,y0); await pg.mouse.down(); await pg.mouse.move(x1,y1,steps=4); await pg.mouse.up(); await K.up('Shift'); await K.press('Control+c'); await W(80); c=await J(pg,'__cd'); need(c and json.loads(c).get('mdsel')==1 and len(json.loads(c)['ev'])==3,c); await K.press('Escape'); need(await J(pg,'__md.sel.length')==0)
            await bar(7); await J(pg,"(()=>{const d=new DataTransfer();d.setData('text',window.__cd);dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))})()"); await W(80); r=await J(pg,'__md.sel.map(e=>[e[0],e[2]])'); need(r==[[336,69],[348,72],[360,71]],r); await K.press('Control+z'); need(await J(pg,M)==m0)
    async with chk('D21',pfx+'Kayıt, seçim ve akor satırları ekrandan taşmıyor'):
        need(await J(pg,'document.documentElement.scrollWidth<=innerWidth')); need(await J(pg,"[...document.querySelectorAll('#pr button')].every(b=>b.getBoundingClientRect().height>=36)"))
async def shot(pg,name): p=os.path.join(OUT,name+'.png'); await pg.screenshot(path=p); SHOTS.append(p)
async def main():
    httpd=http.server.ThreadingHTTPServer(('127.0.0.1',0),Srv); port=httpd.server_address[1]; threading.Thread(target=httpd.serve_forever,daemon=True).start(); URL=f'http://127.0.0.1:{port}/index.html'; ORG=f'http://127.0.0.1:{port}'; BASE=ORG+PRE
    mic=os.path.join(OUT,'mic.wav'); synth([(50,.375),(53,.375),(57,.75),(55,.375),(52,.375),(48,.375),(50,1.1)],mic)
    amaj=os.path.join(OUT,'amaj.wav'); synth([(57,.4),(61,.4),(64,.8),(62,.4),(61,.4),(59,.4),(57,1.2)],amaj,seed=3)
    errs=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',f'--use-file-for-fake-audio-capture={mic}%noloop'])
        async def ctx(w,h,touch=True,dark=False,pre=''):
            c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=2 if w<800 else 1,has_touch=touch,permissions=['microphone'],color_scheme='dark' if dark else 'light'); pg=await c.new_page()
            pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); pg.on('pageerror',lambda e:errs.append('ERR '+str(e)))
            await pg.add_init_script(pre+MOCK); await pg.goto(URL); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); await pg.wait_for_timeout(300); return c,pg
        J=lambda pg,x: pg.evaluate(x)
        # ---------- kayıt, seçim, ölçü ekleme: telefon ve geniş ekran ----------
        c,pg=await ctx(390,740,pre=SEEDR); await rec_checks(pg,J,need,chk,shot,''); await c.close()
        if os.environ.get('MD_ONLY')=='rec1': httpd.shutdown(); return
        c,pg=await ctx(1500,820,touch=False,pre=SEEDR); await rec_checks(pg,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        if os.environ.get('MD_ONLY')=='rec':
            wk=await p.webkit.launch(); cw=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE); pw=await cw.new_page(); pw.on('pageerror',lambda e:errs.append('ERR '+str(e))); await pw.add_init_script(SEEDR); await pw.goto(BASE); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300); await rec_checks(pw,J,need,chk,shot,'WebKit: '); await wk.close()
            rec('D21','Sayfada hata yok',not errs,'; '.join(dict.fromkeys(errs))[:300]); httpd.shutdown(); return
        # ---------- telefon: sıfırdan parça ----------
        c,pg=await ctx(390,740)
        await shot(pg,'p_bos')
        async with chk('D23','Claude’daki sürüm: solo değil, servis çalışanı kaydolmuyor, “Claude’a götür” yerinde, uygulamanın içinde Claude yok'):
            v=await J(pg,'(async()=>[document.documentElement.classList.contains("solo"),__md.env.solo,!!(navigator.serviceWorker&&await navigator.serviceWorker.getRegistration()),document.getElementById("gAi").textContent,!!document.getElementById("e4"),!!document.getElementById("e0")])()'); need(v==[False,False,False,'Claude’a götür',False,False],v)
            await pg.click('#bSongs'); need(await pg.locator('#ak').count()==0 and await J(pg,'__md.env.api===false&&__md.ping===null'),'Claude’daki sürümde API anahtarı yolu açık'); await pg.click('.x')
        async with chk('D21','Boş ekranda beş başlangıç yolu, yana taşma yok'):
            need(await pg.locator('#empty button:not([data-st])').count()==5 and await pg.locator('#empty [data-st]').count()==3); need(await J(pg,'document.documentElement.scrollWidth<=innerWidth'))
        async with chk('D1','Mikrofondan mırıldanma melodiye dönüyor'):
            await pg.click('#e1'); await pg.wait_for_timeout(200); await shot(pg,'p_mirildan'); await pg.uncheck('#hC'); await pg.click('#mic'); await pg.wait_for_timeout(4700); await pg.click('#mic'); await pg.wait_for_selector('#rN',timeout=8000); await pg.wait_for_timeout(300)
            t=await pg.locator('#rN').text_content(); need(t.split()==['D','F','A','G','E','C','D'],t); await shot(pg,'p_kontrol')
        async with chk('D2','Boş parçada ton kayıttan bulunuyor, seçenekler dinlenebiliyor'):
            need(await pg.locator('#rKs button').count()>=2); t=await pg.locator('#rKs button[aria-pressed=true]').text_content(); need(t.startswith('D Dorian'),t)
            await pg.click('#rNo'); need(await pg.locator('#mic').count()==1 and await pg.locator('#hF').count()==1,'“Yeniden söyle” boş pencere açtı'); await pg.set_input_files('#hF',mic); await pg.wait_for_selector('#rKs',timeout=8000); await pg.wait_for_timeout(200)
            await pg.click('#rKs button >> nth=1'); await pg.wait_for_timeout(250); need(await J(pg,'__md.S.playing')); await pg.click('#rKs button >> nth=0'); await pg.click('#rOk'); await pg.wait_for_timeout(400)
            v=await J(pg,'[__md.song.root,__md.song.scale,__md.song.parts.A.mel.length,__md.song.parts.A.mel.every(e=>__md.T.inSc(__md.song,e[2]))]'); need(v==[2,'dorian',7,True],v)
        async with chk('D13','Melodiden sonra sıradaki adım akor'):
            t=await pg.locator('#gT').text_content(); need('akor' in t.lower(),t)
        async with chk('D7','“Akor öner”: üç hava dinlenir, biri alınır'):
            await pg.click('#gGo'); await pg.wait_for_timeout(300); need(await pg.locator('.card').count()==3); await shot(pg,'p_akor_oner'); await pg.click('.card button >> nth=0'); await pg.wait_for_timeout(300); need(await J(pg,'!!__md.pv&&__md.S.playing')); await pg.click('.card button.k >> nth=0'); await pg.wait_for_timeout(300)
            v=await J(pg,'__md.song.parts.A.ch.filter(Boolean).length'); need(v>=3,v); need(await J(pg,'__md.pv===null'))
        await shot(pg,'p_akor')
        async with chk('D1','Ses dosyasından mırıldanma, var olan tona taşınıyor'):
            await pg.click('#bPlay') if await J(pg,'__md.S.playing') else None
            await pg.click('[data-t=m]'); await pg.click('#tHum'); await pg.set_input_files('#hF',amaj); await pg.wait_for_selector('#rN',timeout=8000); await pg.wait_for_timeout(200)
            need(await pg.locator('#rKs').count()==0,'akor varken ton yeniden sorulmamalı'); t=(await pg.locator('#rN').text_content()).split(); need(len(t)==7 and t[0]==t[-1],t); await pg.click('.x')
        async with chk('D4','Tuşlarda çalınan sonradan yakalanıyor'):
            for i in (1,3,5,4):
                bb=await pg.locator('#keys button').nth(i).bounding_box(); await pg.mouse.move(bb['x']+10,bb['y']+20); await pg.mouse.down(); await pg.wait_for_timeout(320); await pg.mouse.up(); await pg.wait_for_timeout(60)
            await pg.click('#bCap'); await pg.wait_for_timeout(200); t=await pg.locator('#rN').text_content(); need(t.split()==['D','F','A','G'],t); await pg.click('#rNo')
        async with chk('D6','MIDI klavye bağlanıyor'):
            await pg.click('#bKey'); await pg.click('#kMi'); await pg.wait_for_timeout(150); t=await pg.locator('#kMs').text_content(); need('Test Keys' in t,t); await shot(pg,'p_ton'); await pg.click('.x')
        async with chk('D4','Çalarken yaz: MIDI notası vurulduğu yere oturuyor'):
            await pg.click('#bRec')
            r=await J(pg,'''(async()=>{const w=t=>new Promise(r=>setTimeout(r,t)),S=__md.S;while(!(S.pos()>=12))await w(4);__min.onmidimessage({data:[144,74,90]});while(S.pos()<24)await w(4);__min.onmidimessage({data:[128,74,0]});await w(60);document.getElementById('bRec').click();await w(60);return __md.song.parts.A.mel.filter(e=>e[2]===74)})()'''); need(r==[[12,12,74]],r)
        async with chk('D5','Nota alanı: dokun ekle, sürükle uzat, dokun sil'):
            bx=await pg.locator('#roll').bounding_box(); a0=await J(pg,'JSON.stringify(__md.song.parts.A.mel)'); x,y=bx['x']+330,bx['y']+40
            await pg.mouse.move(x,y); await pg.mouse.down(); await pg.mouse.move(x+45,y,steps=4); await pg.mouse.up(); a1=json.loads(await J(pg,'JSON.stringify(__md.song.parts.A.mel)')); need(len(a1)==len(json.loads(a0))+1)
            await pg.mouse.move(x+4,y); await pg.mouse.down(); await pg.mouse.up(); need(await J(pg,'JSON.stringify(__md.song.parts.A.mel)')==a0,'silinmedi')
        async with chk('D12','Geri al ve yinele'):
            n=await J(pg,'__md.song.parts.A.mel.length'); await pg.click('#bUndo'); need(await J(pg,'__md.song.parts.A.mel.length')==n+1); await pg.click('#bRedo'); need(await J(pg,'__md.song.parts.A.mel.length')==n)
        async with chk('D16','Hazır ritim ve elle davul yazma'):
            await pg.click('[data-t=d]'); await pg.select_option('#tD','swing'); await pg.wait_for_timeout(400); v=await J(pg,'[__md.song.parts.A.dr.length,__md.song.parts.A.dr.some(e=>e[1]==="ride"),__md.song.parts.A.dr.some(e=>e[1]==="hh")]'); need(v==[36,True,False],v); await shot(pg,'p_davul')
            bx=await pg.locator('#roll').bounding_box(); await pg.mouse.click(bx['x']+bx['width']-12,bx['y']+bx['height']-12); need(await J(pg,'__md.song.parts.A.dr.length')==37)
        async with chk('D11','Çalarken yapılan değişiklik çalmayı durdurmuyor'):
            r=await J(pg,'''(async()=>{const S=__md.S,w=t=>new Promise(r=>setTimeout(r,t)),a=[];for(let i=0;i<30;i++){a.push(S.pos());document.querySelectorAll('#tV button')[i%3].click();if(i%5===0)document.querySelector('[data-d=sn]').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));await w(50)}return[S.playing,S.ctx.state,a[29]>a[0]]})()'''); need(r==[True,'running',True],r); await pg.click('#bPlay')
        async with chk('D15','Bölüm ekleme ve trafik'):
            await pg.click('[data-p="+"]'); await pg.click('#pC'); await pg.click('[data-t=t]'); await pg.wait_for_timeout(200); need(await pg.locator('.blk').count()==2); await pg.click('.blk >> nth=0 >> [data-k=d]'); await pg.click('.blk >> nth=1 >> [data-a="+"]')
            v=await J(pg,'__md.song.form.map(f=>[f.p,f.n,f.on])'); need(v==[['A',1,'mcb'],['B',2,'mcbd']],v); await shot(pg,'p_trafik')
            await pg.click('.blk >> nth=1 >> [data-a=go]'); await pg.wait_for_timeout(300); need(await J(pg,'__md.S.playing&&__md.S.pos()>=180'),'B bloğundan başlamadı'); await pg.click('#bPlay')
        async with chk('D12','Öneriyi dinle, al, geri al'):
            await pg.click('[data-t=c]'); n=await pg.locator('.card').count(); await pg.click('#tSug'); await pg.wait_for_timeout(300); need(await pg.locator('.card').count()==n+3,n); CHS='JSON.stringify(Object.values(__md.song.parts).map(p=>[p.ch,p.cm]))'; b0=await J(pg,CHS); await pg.click(f'.card >> nth={n+2} >> button >> nth=0'); await pg.wait_for_timeout(400); need(await J(pg,'!!__md.pv&&__md.S.playing&&'+CHS)==b0,'dinlerken asıl parça değişti'); await shot(pg,'p_dinle')
            await pg.click(f'.card >> nth={n+2} >> button.k'); await pg.wait_for_timeout(300); need(await J(pg,CHS)!=b0 and await J(pg,'__md.pv===null'),'alınmadı'); await pg.click('#bUndo'); need(await J(pg,CHS)==b0,'geri alınmadı')
            if await J(pg,'__md.S.playing'): await pg.click('#bPlay')
            if await pg.locator('#ai.open').count(): await pg.click('#aiX')
        async with chk('D18','Ableton paketi iniyor, dosyalar geçerli'):
            await pg.click('#bExp'); await pg.wait_for_timeout(200); await shot(pg,'p_aktar'); await pg.click('#xZ'); await pg.wait_for_timeout(500); sv=dict(await J(pg,'__saved')); zn=[k for k in sv if k.endswith('.zip')]; need(zn,'zip yok'); z=zipfile.ZipFile(io.BytesIO(base64.b64decode(sv[zn[0]]))); need(z.testzip() is None); nm=z.namelist(); need(sum(n.endswith('.mid') for n in nm)==5 and any(n.endswith('Trafik.txt') for n in nm),nm)
            open(os.path.join(OUT,'paket.zip'),'wb').write(base64.b64decode(sv[zn[0]]))
            try:
                import mido
                for n in nm:
                    if n.endswith('.mid'):
                        m=mido.MidiFile(file=io.BytesIO(z.read(n))); on=set()
                        for tr in m.tracks:
                            for x in tr:
                                if x.type=='note_on' and x.velocity: need(x.note not in on,'üst üste nota '+n); on.add(x.note)
                                elif x.type in('note_off','note_on'): on.discard(x.note)
                        need(not on and m.length>5,n)
            except ImportError: pass
        async with chk('D19','Lead sheet pakette, ölçüler tam, akorlar yerinde'):
            x=z.read([n for n in nm if n.endswith('.musicxml')][0]).decode(); need('<rehearsal>A</rehearsal>' in x and '<rehearsal>B</rehearsal>' in x and x.count('<harmony>')>=6)
            try:
                import music21,warnings; warnings.filterwarnings('ignore'); f=os.path.join(OUT,'lead.musicxml'); open(f,'w',encoding='utf-8').write(x); sc=music21.converter.parse(f); ms=list(sc.parts[0].getElementsByClass('Measure')); need(len(ms)==8,len(ms)); need(all(abs(m.duration.quarterLength-m.barDuration.quarterLength)<1e-6 for m in ms),'eksik ölçü')
            except ImportError: pass
        async with chk('D20','MP3 iniyor ve içinde ses var'):
            await pg.click('#xM'); await pg.wait_for_function('__saved.some(s=>s[0].endsWith(".mp3"))',timeout=90000); sv=dict(await J(pg,'__saved')); mp=[k for k in sv if k.endswith('.mp3')][0]; raw=base64.b64decode(sv[mp]); need(len(raw)>100000,len(raw)); f=os.path.join(OUT,'parca.mp3'); open(f,'wb').write(raw)
            r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-'],capture_output=True)
            if r.returncode==0: y=np.frombuffer(r.stdout,'<i2')/32768; need(np.sqrt((y**2).mean())>.01 and np.abs(y).max()<.999,'sessiz ya da kırpılmış')
            await pg.click('.x')
        async with chk('D17','Yenileyince parça yerinde, ortak depoya da yazılmış'):
            s0=await J(pg,'JSON.stringify(__md.song.parts)'); await pg.wait_for_timeout(1500); st=await J(pg,'Object.keys(__store).length'); await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total'); need(s0==await J(pg,'JSON.stringify(__md.song.parts)'),'parça değişmiş'); need(st>=1,'depoya yazılmadı')
        async with chk('D17','Kopya çıkarınca asıl parça duruyor'):
            await pg.click('#bSongs'); await pg.click('#cp'); await pg.wait_for_timeout(200); await pg.click('#bSongs'); need(await pg.locator('.li').count()==2); await shot(pg,'p_parcalar'); await pg.click('.x')
        async with chk('D17','Hepsini dosyaya al: bütün parçalar tek yedekte'):
            await pg.click('#bSongs'); await pg.click('#bkA'); await pg.wait_for_timeout(300); sv=dict(await J(pg,'__saved')); k=[x for x in sv if 'yedek' in x]; need(k,list(sv)); d=json.loads(base64.b64decode(sv[k[0]]).decode()); need(len(d['songs'])==2 and all('parts' in x for x in d['songs']),len(d.get('songs',[])))
            if await pg.locator('dialog[open] .x').count(): await pg.click('.x')
        # uygulamanın kendi kontrolleri, sayfanın içinde
        await pg.click('[data-t=m]'); await pg.click('#bSongs'); await pg.click('#ck'); await pg.wait_for_selector('.ck',timeout=30000); await pg.wait_for_timeout(300); await shot(pg,'p_kontrol_ekrani')
        await pg.wait_for_function('__md.lastChk',timeout=60000); await pg.wait_for_timeout(200); await shot(pg,'p_kontrol_sonuc'); inpage=await J(pg,'__md.lastChk'); await pg.click('.x')
        for r in inpage: rec(r['cap'],r['name']+' (uygulama içi)',r['st']!='fail',r['note'])
        for t in 'mcbdt':
            await pg.click(f'[data-t={t}]'); await pg.wait_for_timeout(120)
            for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})"): rec(r['cap'],r['name']+f' (390 piksel, {t})',r['st']!='fail',r['note'])
        await c.close()
        # ---------- telefon: tıkla mırıldanma (sahte söyleyen, uygulamanın kendi ses saatinde) ----------
        c,pg=await ctx(390,740,pre=FAKE)
        await hum_checks(pg,J,need,chk,shot,'')
        await c.close()
        # ---------- ölçü şeridi ve tek sayılı bölüm uzunlukları: telefon ve geniş ekran ----------
        c,pg=await ctx(390,740,pre=SEEDB); await bar_checks(pg,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(390,740,pre=SEEDB+STARTS); await loop_checks(pg,J,need,chk,shot,''); await clen_checks(pg,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(390,740,pre=SEEDB); await zoom_checks(pg,J,need,chk,shot,'',cdp=await c.new_cdp_session(pg)); await c.close()
        c,pg=await ctx(1100,760,touch=False,pre=SEEDB); await zoom_checks(pg,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDB); await bar_checks(pg,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDB+STARTS); await loop_checks(pg,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        # ---------- parçaya bakış, geçişler, sakin ekran ----------
        c,pg=await ctx(390,740,pre=SEEDF); await use_checks(pg,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDF); await use_checks(pg,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        await tall_checks(ctx,J,need,chk,shot)
        c,pg=await ctx(390,740,pre=SEEDF); await style_checks(pg,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(390,740,pre=SEEDF); await gtr_checks(pg,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(390,740,pre=SEEDF); await riff_checks(pg,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(390,740,pre=SEEDF); await form_checks(pg,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDF); await form_checks(pg,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        c,pg=await ctx(390,740,pre=SEEDF); await got_checks(pg,c,J,need,chk,shot,''); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDF); await got_checks(pg,c,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        c,pg=await ctx(390,740,pre=SEEDF); await place_checks(pg,J,need,chk,shot,'',cdp=await c.new_cdp_session(pg)); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDF); await place_checks(pg,J,need,chk,shot,'Geniş ekran: ',wide=True); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDF); await riff_checks(pg,J,need,chk,shot,'Geniş ekran: '); await c.close()
        c,pg=await ctx(1500,820,touch=False,pre=SEEDF); await style_checks(pg,J,need,chk,shot,'Geniş ekran: '); await c.close()
        # ---------- telefon: Şaşırt ve küme sesler ----------
        c,pg=await ctx(390,740); TS="document.getElementById('toast').textContent"; MEL='JSON.stringify(__md.song.parts.A.mel)'; CH='__md.song.parts.A.ch.join()'
        TIT="[...document.querySelectorAll('.card b')].map(b=>b.textContent)"
        async def quiet():
            if await J(pg,'__md.S.playing'): await pg.click('#bPlay'); await pg.wait_for_timeout(120)
        async with chk('D24','Şaşırt: melodide üç fikir; dinlerken parça değişmiyor, alınca değişiyor, geri alınıyor'):
            await pg.click('#e5'); await pg.wait_for_timeout(900); await quiet(); await pg.click('[data-t=m]'); await pg.wait_for_timeout(150); m0=await J(pg,MEL); need(await pg.locator('#ft #tTw').count()==1,'Şaşırt düğmesi yok')
            await pg.click('#tTw'); await pg.wait_for_timeout(300); t1=await J(pg,TIT); need(t1==['Tek yanlış nota','Kayan vurgu','Havada kalan cümle'] and await pg.locator('#ai.open').count()==1,t1); await shot(pg,'p_sasirt')
            await pg.click('.card >> nth=0 >> button >> nth=0'); await pg.wait_for_timeout(400); pm=await J(pg,'JSON.stringify(__md.pv.song.parts.A.mel)')
            v=await J(pg,'[!!__md.pv,__md.S.playing,__md.pv.song.parts.A.mel.filter(e=>!__md.T.inSc(__md.song,e[2])).length,__md.song.parts.A.mel.every(e=>__md.T.inSc(__md.song,e[2]))]'); need(v==[True,True,1,True] and await J(pg,MEL)==m0 and pm!=m0,v); await shot(pg,'p_sasirt_dinle')
            await pg.click('.card >> nth=0 >> button.k'); await pg.wait_for_timeout(300); need(await J(pg,MEL)==pm and await J(pg,'__md.pv===null') and await pg.locator('#ai.open').count()==0,'alınmadı'); await quiet()
            need(await J(pg,"[...document.querySelectorAll('#roll')].length")==1); await shot(pg,'p_sasirt_alindi'); await pg.click('#bUndo'); need(await J(pg,MEL)==m0,'geri alınmadı')
        async with chk('D24','Şaşırt: yeniden dokununca başka fikirler; dinlemeden “Al” da çalışıyor'):
            await pg.click('#tTw'); await pg.wait_for_timeout(300); t2=(await J(pg,TIT))[3:]; need(len(t2)==3 and not set(t2)&set(t1),t2); await pg.click('.card >> nth=5 >> button.k'); await pg.wait_for_timeout(300); m2=await J(pg,MEL); need(m2!=m0 and len(json.loads(m2))==len(json.loads(m0))-1,'Susan nota bir nota eksiltmedi'); await quiet(); await pg.click('#bUndo'); need(await J(pg,MEL)==m0)
            await pg.click('#bSongs'); await pg.click('#nw'); await pg.wait_for_timeout(200); await pg.click('#e2'); await pg.wait_for_timeout(150); await pg.click('#tTw'); await pg.wait_for_timeout(150); need('birkaç nota gerek' in await J(pg,TS) and await pg.locator('#ai.open').count()==0,'boş parçada uyarı yok')
            await pg.click('[data-t=c]'); await pg.wait_for_timeout(120); await pg.click('#tTw'); await pg.wait_for_timeout(150); need('akor gerek' in await J(pg,TS),'akorsuz parçada uyarı yok'); await J(pg,"(()=>{const k=Object.values(__md.songs).find(s=>s.name==='Örnek parça'&&!s.del).id;window.__ex=k})()"); await pg.click('#bSongs'); await pg.click(f'dialog[open] .li[data-id="{await J(pg,"__ex")}"] button >> nth=0'); await pg.wait_for_timeout(300); need(await J(pg,'__md.song.name')=='Örnek parça' and await J(pg,MEL)==m0)
        async with chk('D24','Küme: akor sesleri yan yana diziliyor, duyuluyor, çalarken açılıp kapanıyor, kayıtta kalıyor'):
            SPAN="(()=>{const s=__md.song,p=s.parts.A,o={};for(const e of __md.T.comp(s,p))(o[e[0]]=o[e[0]]||[]).push(e[2]);return Object.values(o).map(v=>Math.max(...v)-Math.min(...v))})()"
            await quiet(); await pg.click('[data-t=c]'); await pg.wait_for_timeout(150); need(await pg.locator('#tCl').get_attribute('aria-pressed')=='false' and await J(pg,'__md.song.parts.A.cv')=='')
            VIS="(()=>['tSug','tTw','tC','tCl','tMix'].every(i=>{const r=document.getElementById(i).getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.width>40&&r.height>=38}))()"
            need(await J(pg,VIS),'390 pikselde akor araçlarından biri ekranın dışında'); await pg.set_viewport_size({'width':360,'height':640}); await pg.wait_for_timeout(150); need(await J(pg,VIS) and await J(pg,'document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight+1'),'360 pikselde akor araçlarından biri ekranın dışında'); await pg.set_viewport_size({'width':390,'height':740}); await pg.wait_for_timeout(150)
            await J(pg,"(()=>{const S=__md.S,o=S.chord;window.__heard=[];S.chord=function(v){window.__heard.push([...v]);return o.apply(this,arguments)}})()")
            sa=await J(pg,SPAN); await pg.click('#tCl'); await pg.wait_for_timeout(300); sb=await J(pg,SPAN); h=await J(pg,'__heard')
            need(await pg.locator('#tCl').get_attribute('aria-pressed')=='true' and await J(pg,'__md.song.parts.A.cv')=='cl' and max(sb)<=8 and max(sa)>8 and 'Küme' in await J(pg,TS),(sa,sb)); need(len(h)==1 and len(h[0])==4 and max(h[0])-min(h[0])<=8,('duyulan akor küme değil',h)); await shot(pg,'p_kume')
            await pg.click('.bars button >> nth=2'); await pg.wait_for_timeout(150); h=await J(pg,'__heard'); need(len(h)==2 and max(h[1])-min(h[1])<=8,('akora dokununca açık ses duyuldu',h))
            r=await J(pg,"""(async()=>{const S=__md.S,w=t=>new Promise(r=>setTimeout(r,t));document.getElementById('bPlay').click();await w(500);const a=S.pos();document.getElementById('tCl').click();await w(350);const off=__md.song.parts.A.cv;document.getElementById('tCl').click();await w(350);return[S.playing,S.ctx.state,S.pos()>a,off,__md.song.parts.A.cv]})()"""); need(r==[True,'running',True,'','cl'],r); await quiet()
            await pg.wait_for_timeout(1500); await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); await pg.wait_for_timeout(300); need(await J(pg,'[__md.song.name,__md.song.parts.A.cv,__md.song.parts.B.cv]')==['Örnek parça','cl',''],'yenilenince küme kayboldu'); await pg.click('[data-t=c]'); await pg.wait_for_timeout(150); need(await pg.locator('#tCl').get_attribute('aria-pressed')=='true')
            for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})"): rec(r['cap'],r['name']+' (390 piksel, küme açık)',r['st']!='fail',r['note'])
            await pg.click('#tCl'); await pg.wait_for_timeout(200); need(await J(pg,'__md.song.parts.A.cv')=='' and 'Açık' in await J(pg,TS))
        async with chk('D24','Şaşırt: akorda tek bir yer oynuyor, melodi yerinde; “Küme seslerle” kartı kümeyi açıyor'):
            c0=await J(pg,CH); m0=await J(pg,MEL); n0=await pg.locator('.card').count(); await pg.click('#tTw'); await pg.wait_for_timeout(300); t3=(await J(pg,TIT))[n0:]; need(t3==['Aynı nota, başka akor','Işık değişsin','Erken gelen akor'],t3); await shot(pg,'p_sasirt_akor')
            await pg.click(f'.card >> nth={n0} >> button >> nth=0'); await pg.wait_for_timeout(400); v=await J(pg,"[!!__md.pv,__md.S.playing,__md.pv.song.parts.A.ch.filter((x,i)=>x!==__md.song.parts.A.ch[i]).length,JSON.stringify(__md.pv.song.parts.A.mel)]"); need(v[:3]==[True,True,1] and v[3]==m0 and await J(pg,CH)==c0,v)
            await pg.click(f'.card >> nth={n0} >> button.k'); await pg.wait_for_timeout(300); c1=await J(pg,CH); need(c1!=c0 and await J(pg,'__md.pv===null'),'alınmadı'); await quiet(); await pg.click('#bUndo'); need(await J(pg,CH)==c0)
            await pg.click('#tTw'); await pg.wait_for_timeout(300); t4=(await J(pg,TIT))[n0+3:]; need('Küme seslerle' in t4 and 'Yandan yaklaş' in t4,t4); i=n0+3+t4.index('Küme seslerle'); await pg.click(f'.card >> nth={i} >> button.k'); await pg.wait_for_timeout(300); need(await J(pg,'[__md.song.parts.A.cv,__md.song.parts.A.ch.join()]')==['cl',c0] and await pg.locator('#tCl').get_attribute('aria-pressed')=='true','kart kümeyi açmadı'); await quiet()
            bad=[r for r in await J(pg,"__md.CHK.run({only:'D24'})") if r['st']=='fail']; need(not bad,[(r['name'],r['note']) for r in bad][:3]); need(await J(pg,'document.documentElement.scrollWidth<=innerWidth'),'yana taşıyor')
        await c.close()
        # ---------- telefon, koyu tema: ritimden başla ----------
        c,pg=await ctx(360,640,dark=True)
        async with chk('D3','Ritmi vur: vuruşlar ölçüye oturuyor, üç yön öneriliyor, biri alınıyor'):
            await pg.click('#e6'); await pg.wait_for_timeout(200); await shot(pg,'k_ritim'); await pg.click('.x'); await pg.click('#empty #e2'); await pg.click('#bBars'); await pg.click('[data-n="1"]'); await pg.click('#bTap'); await pg.wait_for_timeout(150)
            await J(pg,'''(async()=>{const w=t=>new Promise(r=>setTimeout(r,t)),S=__md.S,m=document.getElementById('mic'),tap=()=>m.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}));tap();for(const t of[0,12,18,30]){while(!(S.pos()>=t-.4))await w(3);tap()}})()''')
            await pg.wait_for_selector('.card',timeout=15000); v=await J(pg,'__md.song.parts.A.mel'); need([e[0] for e in v]==[0,12,18,30] and len(set(e[2] for e in v))==1,v); need(await pg.locator('.card').count()==3); await shot(pg,'k_ses_ver')
            await pg.click('.card button.k >> nth=0'); await pg.wait_for_timeout(300); v2=await J(pg,'__md.song.parts.A.mel'); need([e[:2] for e in v2]==[e[:2] for e in v] and len(set(e[2] for e in v2))>1,v2)
        async with chk('D21','360 piksel genişlikte her katman taşmadan sığıyor'):
            for t in 'mcbdt':
                await pg.click(f'[data-t={t}]'); await pg.wait_for_timeout(150); need(await J(pg,'document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight'),t); await shot(pg,'k_'+t)
                bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,t+': '+'; '.join(r['note'] for r in bad))
        async with chk('D8','Sürtüşen nota: işaret ve yol gösterici'):
            await pg.click('[data-t=c]'); await pg.click('#bTyp'); await pg.fill('#ci','Em7'); await pg.click('#cf button'); await pg.wait_for_timeout(150)
            await J(pg,'(()=>{const s=__md.song;s.parts.A.mel=[[0,24,65],[24,12,67]];s.parts.A.bm="walk";s.parts.A.dr=[[0,"ride",.65]]})()'); await pg.click('[data-t=m]'); await pg.wait_for_timeout(200); need('sürtü' not in await pg.locator('#gT').text_content(),'sürtüşme uyarısı hâlâ ipucu çubuğunda'); await panel(pg); await pg.locator('#qs button',has_text='Parçama bak').click(); await pg.wait_for_timeout(200); t=' '.join(await pg.locator('.pt').all_text_contents()); need('sürtü' in t and 'Em7' in t,t); await shot(pg,'k_surtusme'); await J(pg,"document.getElementById('aiX').click()"); await pg.wait_for_timeout(300)
        await c.close()
        # ---------- bilgisayar ----------
        c,pg=await ctx(1280,800,touch=False)
        async with chk('D21','Bilgisayarda yan panel yok, nota alanı pencere boyu; örnek parça açılıyor ve çalıyor'):
            await pg.click('#e5'); await pg.wait_for_timeout(1200); need(await J(pg,'[__md.S.playing,getComputedStyle(document.getElementById("ai")).visibility,document.getElementById("roll").getBoundingClientRect().width>innerWidth-4]')==[True,'hidden',True]); await shot(pg,'b_ornek'); need(await J(pg,'document.documentElement.scrollWidth<=innerWidth'))
        async with chk('D4','Bilgisayar klavyesi tuşları çalıyor'):
            await pg.click('#bPlay'); n=await J(pg,'__md.S.ctx.currentTime'); await pg.keyboard.down('a'); await pg.wait_for_timeout(120); d=await pg.locator('#keys button.dn').count(); await pg.keyboard.up('a'); need(d==1,d)
        async with chk('D15','Örnek parçanın trafiği baştan sona çalıyor'):
            await pg.click('[data-t=t]'); await pg.click('#bPlay'); await pg.wait_for_timeout(700); need(await J(pg,'__md.S.playing&&document.querySelectorAll(".blk.now").length===1')); await shot(pg,'b_trafik'); await pg.click('#bPlay')
            bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
        await c.close()
        # ---------- bilgisayar, geniş ekran: gelişmiş kullanım ----------
        c,pg=await ctx(1440,900,touch=False)
        async with chk('D22','Bilgisayar: melodinin altında davul şeridi, tuş ipuçları, 1–5 kısayolları'):
            await pg.click('#e5'); await pg.wait_for_timeout(900); await pg.keyboard.press('Space'); await pg.wait_for_timeout(150); need(not await J(pg,'__md.S.playing'),'boşluk durdurmadı')
            need(await J(pg,'__md.G.gb>0'),'davul şeridi yok'); need(await pg.locator('#keys .kb').count()>=8,'tuş ipucu yok'); await shot(pg,'g_melodi')
            await pg.keyboard.press('4'); await pg.wait_for_timeout(200); need(await J(pg,'__md.ui.l==="d"&&__md.G.gt>0'),'davulda melodi şeridi yok'); await shot(pg,'g_davul')
            bx=await pg.locator('#roll').bounding_box(); await pg.mouse.click(bx['x']+400,bx['y']+24+12); await pg.wait_for_timeout(200); need(await J(pg,'__md.ui.l')=='m','şeride tıklayınca melodiye geçmedi')
            for k,l in(('2','c'),('3','b'),('5','t'),('1','m')):
                await pg.keyboard.press(k); await pg.wait_for_timeout(120); need(await J(pg,'__md.ui.l')==l,k)
                bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,l+': '+'; '.join(r['note'] for r in bad))
        async with chk('D22','Bilgisayar: sağ tık siler, R çalarken yazmayı açıp kapatır'):
            bx=await pg.locator('#roll').bounding_box(); n=await J(pg,'__md.song.parts.A.mel.length')
            pos=await J(pg,'(()=>{const G=__md.G,e=__md.song.parts.A.mel[0],i=G.R.findIndex(r=>r.m===e[2]);return[G.gut+(e[0]+2-G.x0)*G.tw,G.top+(i+.5)*G.rh]})()')
            await pg.mouse.click(bx['x']+pos[0],bx['y']+pos[1],button='right'); await pg.wait_for_timeout(100); need(await J(pg,'__md.song.parts.A.mel.length')==n-1,'silinmedi')
            await pg.keyboard.press('r'); await pg.wait_for_timeout(250); need(await pg.locator('#bRec.on').count()==1,'yazma açılmadı'); await pg.keyboard.press('r'); await pg.wait_for_timeout(150); need(await pg.locator('#bRec.on').count()==0 and not await J(pg,'__md.S.playing'))
        async with chk('D22','Ölçü kopyala ve yapıştır'):
            g=await J(pg,'[__md.G.gut,__md.G.tw,__md.G.B]'); await pg.mouse.click(bx['x']+g[0]+14,bx['y']+11); await pg.wait_for_timeout(150); await shot(pg,'g_olcu'); await pg.click('#mC'); await pg.mouse.click(bx['x']+g[0]+g[1]*g[2]*3+14,bx['y']+11); await pg.wait_for_timeout(150); await pg.click('#mP'); await pg.wait_for_timeout(100)
            v=await J(pg,'(()=>{const m=__md.song.parts.A.mel,B=__md.G.B;return[m.filter(e=>e[0]<B).map(e=>[e[0],e[1],e[2]]),m.filter(e=>e[0]>=3*B).map(e=>[e[0]-3*B,e[1],e[2]])]})()'); need(v[0]==v[1] and len(v[0])>0,v)
            await pg.keyboard.press('Control+z'); v2=await J(pg,'__md.song.parts.A.mel.filter(e=>e[0]>=3*__md.G.B).length'); need(v2==1,'geri alınmadı')
        await c.close()
        seed=json.dumps([dict(v=1,id='pSync',name='Telefonda yazılan',bpm=90,num=4,den=4,root=9,scale='minor',swing=0,ms='piano',cs='piano',parts=dict(A=dict(bars=2,mel=[[0,12,69],[12,12,72]],bass=[],bm='root',ch=['Am7','','',''],cm='long',dr=[])),form=[dict(p='A',n=1,on='mcbd',x='')],vol=dict(m=1,c=.8,b=.9,d=.8),skip=[],updated=1798000000000)],ensure_ascii=False)
        c,pg=await ctx(1024,768,touch=False,pre='window.__seed='+seed+';')
        async with chk('D22','Başka cihazda yazılan parça boş deftere kendiliğinden geliyor'):
            await pg.wait_for_timeout(400); v=await J(pg,'[__md.song.name,__md.song.parts.A.mel.length,__md.T.keyName(__md.song)]'); need(v==['Telefonda yazılan',2,'A Minör'],v); await shot(pg,'g_esit')
            bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
        await c.close()

        # ================= Claude'un dışında: GitHub sürümü =================
        serr=[]
        async def sctx(w,h,touch=True,pre='',ua=None,br=None,ext=True):
            c=await (br or b).new_context(viewport={'width':w,'height':h},device_scale_factor=2 if w<800 else 1,has_touch=touch,permissions=['microphone'] if not br else [],user_agent=ua,accept_downloads=True); pg=await c.new_page()
            pg.on('console',lambda m:serr.append(m.text) if m.type=='error' and 'fonts.g' not in m.text and 'Failed to load resource' not in m.text else None); pg.on('pageerror',lambda e:serr.append('ERR '+str(e)))
            if pre: await pg.add_init_script(pre)
            await c.route('https://api.anthropic.com/**',api_route)
            await pg.goto(BASE); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=40000); await pg.wait_for_timeout(300); return c,pg
        ready="(async()=>{if(!navigator.serviceWorker.controller)return null;const ch=new MessageChannel();return await new Promise(y=>{ch.port1.onmessage=e=>y(e.data);navigator.serviceWorker.controller.postMessage({t:'status'},[ch.port2]);setTimeout(()=>y(null),3000)})})()"
        async def cached(pg,sec=25):
            for _ in range(sec*2):
                r=await J(pg,ready)
                if r and r['have']>=r['need']: return r
                await pg.wait_for_timeout(500)
            return r
        # ---------- telefon ----------
        c,pg=await sctx(390,740,pre=SHARE+PERS)
        await shot(pg,'s_bos')
        async with chk('D23','GitHub sürümü açılıyor: “Claude’a götür” düğmesi var, Claude’a özel şeyler yok, ekran taşmıyor'):
            v=await J(pg,'[document.documentElement.classList.contains("solo"),__md.env.solo,__md.env.sample,document.getElementById("gAi").textContent,!!document.getElementById("e4"),document.querySelectorAll("#empty button:not([data-st])").length,document.title]'); need(v==[True,True,False,'Claude’a götür',False,5,'Müzik defteri'],v)
            bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
        async with chk('D1','GitHub sürümünde mikrofon tarayıcıdan açılıyor, mırıldanma melodiye dönüyor'):
            await pg.click('#e1'); await pg.wait_for_timeout(200); await pg.uncheck('#hC'); await pg.click('#mic'); await pg.wait_for_timeout(4700); await pg.click('#mic'); await pg.wait_for_selector('#rN',timeout=8000); await pg.wait_for_timeout(300)
            t=await pg.locator('#rN').text_content(); need(t.split()==['D','F','A','G','E','C','D'],t); await pg.click('#rOk'); await pg.wait_for_timeout(400); need(await J(pg,'__md.song.parts.A.mel.length')==7)
        async with chk('D23','İlk kayıtta tarayıcıdan kalıcı kayıt isteniyor'):
            need(await J(pg,'__persist')>=1 and await J(pg,'!!localStorage.getItem("md.songs")'))
        async with chk('D20','Telefonda yedek dosyası paylaşma penceresiyle veriliyor'):
            await pg.click('#bSongs'); await shot(pg,'s_parcalar'); await pg.click('#bk'); await pg.wait_for_timeout(300); sv=await J(pg,'__saved'); need(len(sv)==1 and sv[0][0].endswith('.json') and sv[0][2]=='application/json',[x[0] for x in sv]); d=json.loads(base64.b64decode(sv[0][1]).decode()); need(len(d['parts']['A']['mel'])==7)
            if await pg.locator('dialog[open] .x').count(): await pg.click('.x')
        async with chk('D20','Paylaşma yeni dokunuş isterse “Dosya hazır” penceresi çıkıyor, paket geçerli'):
            await J(pg,'window.__deny=1'); await pg.click('#bExp'); await pg.wait_for_timeout(200); need('paylaşma penceresi' in await pg.locator('dialog[open]').text_content()); await pg.click('#xZ'); await pg.wait_for_selector('#shG',timeout=4000); await shot(pg,'s_dosya_hazir'); await pg.click('#shG'); await pg.wait_for_timeout(400)
            sv=await J(pg,'__saved'); zz=[x for x in sv if x[0].endswith('.zip')]; need(len(zz)==1 and zz[0][2]=='application/zip',[x[0] for x in sv]); z=zipfile.ZipFile(io.BytesIO(base64.b64decode(zz[0][1]))); need(z.testzip() is None and any(n.endswith('Tamami.mid') for n in z.namelist()) and any(n.endswith('.musicxml') for n in z.namelist()),z.namelist()); need(await pg.locator('dialog[open]').count()==0,'pencere açık kaldı')
        async with chk('D23','Servis çalışanı devrede, bütün dosyalar bu cihazda'):
            await pg.wait_for_function('navigator.serviceWorker.controller',timeout=20000); r=await cached(pg); need(r and r['have']>=r['need']>80,r)
            v=[x for x in await J(pg,"__md.CHK.run({only:'D23'})")]; need(all(x['st']!='fail' for x in v) and [x for x in v if x['name']=='İnternetsiz açılma'][0]['st']=='ok',v)
        async with chk('D23','İnternet kesikken açılıyor, parça yerinde, çalıyor, paket yine hazırlanıyor'):
            NET['down']=True
            try:
                await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); await pg.wait_for_timeout(300); need(await J(pg,'__md.song.parts.A.mel.length')==7,'parça yok'); need(await J(pg,'document.documentElement.classList.contains("solo")'))
                await pg.click('#bPlay'); await pg.wait_for_timeout(500); need(await J(pg,'__md.S.playing'),'çalmıyor'); await pg.click('#bPlay'); await shot(pg,'s_internetsiz')
                await pg.click('#bExp'); await pg.click('#xZ'); await pg.wait_for_timeout(400); need(any(x[0].endswith('.zip') for x in await J(pg,'__saved')),'paket yok')
                if await pg.locator('dialog[open] .x').count(): await pg.click('.x')
            finally: NET['down']=False
        async with chk('D23','Uygulamanın kendi kontrolü GitHub sürümünde kırmızı vermiyor'):
            await pg.click('#bSongs'); await pg.click('#ck'); await pg.wait_for_function('__md.lastChk',timeout=60000); await pg.wait_for_timeout(200); await shot(pg,'s_kontrol'); r=await J(pg,'__md.lastChk'); bad=[x for x in r if x['st']=='fail']; need(not bad,[(x['cap'],x['name'],x['note']) for x in bad])
            w={x['name']:x['st'] for x in r if x['cap'] in('D14','D20','D23','D1')}; need(w.get('Claude bağlantısı')=='ok' and w.get('Dosya indirme')=='ok' and w.get('İnternetsiz açılma')=='ok' and w.get('Mikrofon')=='ok',w); await pg.click('.x')
        async with chk('D23','Önbellek silinirse bir sonraki açılışta kendini onarıyor'):
            await J(pg,"caches.delete('muzik-defteri-v1')"); await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); r=await cached(pg); need(r and r['have']>=r['need'],r)
            NET['down']=True
            try: await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000)
            finally: NET['down']=False
        await c.close()

        # ---------- GitHub sürümünde Claude: kendi API anahtarıyla (sahte api.anthropic.com) ----------
        c,pg=await sctx(390,740,pre=SHARE)
        ASK=lambda t: f"(()=>{{document.getElementById('sayT').value={json.dumps(t)};document.getElementById('sayB').click()}})()"
        async with chk('D14','GitHub sürümü: bağlı değilken “Claude’u bağla” yolu açık; anahtar olmayan ve yanlış anahtar kabul edilmiyor'):
            await pg.click('#e5'); await pg.wait_for_timeout(800); await pg.click('#bPlay'); need(await pg.locator('#gAi').text_content()=='Claude’a götür' and await pg.locator('#say').is_hidden())
            await pg.click('#bSongs'); await pg.click('#ak'); await pg.wait_for_timeout(200); await shot(pg,'a_bagla'); t=await pg.locator('dialog[open]').text_content(); need('API credits' in t and 'platform.claude.com/settings/keys' in t and 'sohbete' in t,t)
            bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
            await pg.fill('#akI','merhaba'); await pg.click('#akB'); await pg.wait_for_timeout(200); need('benzemiyor' in await pg.locator('#akM').text_content() and not API_LOG,'anahtar olmayan şey gönderildi')
            await pg.fill('#akI',WRONG); await pg.click('#akB'); await pg.wait_for_function("document.getElementById('akM').textContent.includes('kabul edilmedi')",timeout=8000); need(await J(pg,'!__md.env.api&&!__md.env.sample&&localStorage.getItem("md.key")===null'))
        async with chk('D14','Doğru anahtarla bağlanıyor: istek Claude API’sinin istediği biçimde, panel Claude’a dönüyor'):
            del API_LOG[:]; await pg.fill('#akI',KEY); await pg.click('#akB'); await pg.wait_for_function('__md.env.api&&!document.querySelector("dialog[open]")',timeout=8000); await pg.wait_for_timeout(200)
            u,h,bd=API_LOG[-1]; need(u=='https://api.anthropic.com/v1/messages' and h.get('x-api-key')==KEY and h.get('anthropic-version')=='2023-06-01' and h.get('anthropic-dangerous-direct-browser-access')=='true' and h.get('content-type')=='application/json',h)
            need(bd['model']=='claude-sonnet-5-6' and bd['stream'] is True and bd['max_tokens']>=1000 and bd['output_config']=={'effort':'low'} and bd['messages'][-1]['role']=='user',bd)
            need(await pg.locator('#gAi').text_content()=='Claude' and await pg.locator('#say').is_visible() and await pg.locator('#qs button').count()>=4 and 'Claude bağlandı' in await pg.locator('#log').text_content() and await pg.locator('#qs button:has-text("bağla")').count()==0); await shot(pg,'a_bagli')
        async with chk('D14','Soru yazılıyor: cevap akarak geliyor, düşünme metni görünmüyor, kartlar dinlenip alınıyor'):
            del API_LOG[:]; b0=await J(pg,'__md.song.parts.A.ch.join()'); await J(pg,ASK('Daha karanlık olsun')); await pg.wait_for_selector('.card',timeout=8000); await pg.wait_for_timeout(300); need(await pg.locator('.card').count()==2,await pg.locator('.card').count())
            t=await pg.locator('#log').text_content(); need('Melodin A notasında asılı kalıyor' in t and 'Daha karanlık olsun' in t and 'düşünce' not in t and 'okunamadı' not in t,t[-300:]); await shot(pg,'a_cevap')
            u,h,bd=API_LOG[-1]; need(bd.get('system','').startswith('Sen Müzik defteri') and 'SADECE şu JSON' in bd['system'],'kurallar system alanında değil'); last=bd['messages'][-1]; need(last['role']=='user' and 'Parçanın şu anki hali' in last['content'] and 'İstek: Daha karanlık olsun' in last['content'] and 'D dorian' in last['content'] and 'Dm9' in last['content'],last['content'][:200])
            await pg.click('.card >> nth=0 >> button >> nth=0'); await pg.wait_for_timeout(400); need(await J(pg,'!!__md.pv&&__md.S.playing&&__md.song.parts.A.ch.join()')==b0,'dinlerken asıl parça değişti'); await pg.click('.card >> nth=0 >> button.k'); await pg.wait_for_timeout(300); need(await J(pg,'__md.song.parts.A.ch.join()')=='Dm9,,G7sus4,,Fmaj9,,A7sus4,'); await pg.click('#bUndo'); need(await J(pg,'__md.song.parts.A.ch.join()')==b0)
            if await pg.locator('#ai.open').count()==0: await pg.click('#gAi')
        async with chk('D14','Karşılıklı konuşma: ikinci soru önceki soruyu ve cevabı da taşıyor, önerilen kısa istek düğme oluyor'):
            need('Daha koyu olsun' in await pg.locator('#qs').text_content(),'sonraki istek düğmesi yok'); await pg.click('#qs button:has-text("Daha koyu olsun")'); await pg.wait_for_function("document.querySelectorAll('.card').length>=4",timeout=8000)
            u,h,bd=API_LOG[-1]; R=[m['role'] for m in bd['messages']]; need(R==['user','assistant','user'] and 'Daha karanlık olsun' in bd['messages'][0]['content'] and 'Askıda' in bd['messages'][1]['content'] and 'İstek: Daha koyu olsun' in bd['messages'][2]['content'],R)
        async with chk('D14','Çitli cevap, kredi bitmesi, kopan bağlantı, yarıda gelen hata ve eski sunucu: hepsinde doğru şey söyleniyor'):
            n0=await pg.locator('.card').count(); API_MODE['m']='fence'; await J(pg,ASK('Bir de böyle')); await pg.wait_for_function(f"document.querySelectorAll('.card').length>={n0+2}",timeout=8000)
            for m,w in(('credit','API kredisi'),('down','Bağlantı kurulamadı'),('mid','çok yoğun')):
                API_MODE['m']=m; await J(pg,ASK('Dene '+m)); await pg.wait_for_function(f"[...document.querySelectorAll('#log .er')].some(e=>e.textContent.includes({json.dumps(w)}))",timeout=8000); need(await pg.locator('#sayB').text_content()=='Sor','düğme “Dur”da kaldı')
            API_MODE['m']='noeffort'; n1=await pg.locator('.card').count(); await J(pg,ASK('Eski sunucu')); await pg.wait_for_function(f"document.querySelectorAll('.card').length>={n1+2}",timeout=8000); need('output_config' not in API_LOG[-1][2] and 'output_config' in API_LOG[-2][2],'yeniden deneme yok')
            API_MODE['m']='slow'; await J(pg,ASK('Yavaş')); await pg.wait_for_timeout(350); need(await pg.locator('#sayB').text_content()=='Dur'); await pg.click('#sayB'); await pg.wait_for_function("document.getElementById('log').textContent.includes('Durdurdum.')",timeout=5000); await pg.wait_for_timeout(1500); API_MODE['m']='ok'
        async with chk('D14','Anahtar ekranda, yedekte ve test kancasında yok; sayfa yenilenince bağlı kalıyor; Donanım kontrolü Claude’u gerçekten yokluyor'):
            await pg.click('#aiX'); await pg.click('#bSongs'); await pg.click('#bkA'); await pg.wait_for_timeout(300); sv=await J(pg,'__saved'); bk=base64.b64decode(sv[-1][1]).decode(); need('yedek' in sv[-1][0] and KEY not in bk and 'sk-ant' not in bk,'anahtar yedekte')
            if await pg.locator('dialog[open] .x').count(): await pg.click('.x')
            need(await J(pg,f"!document.documentElement.outerHTML.includes({json.dumps(KEY)})&&!JSON.stringify(__md.env).includes('sk-ant')&&!Object.keys(__md).some(k=>{{try{{return String(__md[k]).includes({json.dumps(KEY[:20])})}}catch(e){{return false}}}})"),'anahtar sayfada ya da kancada')
            need(all(u.startswith('https://api.anthropic.com/') for u,h,bd in API_LOG),'anahtar başka adrese gitti')
            await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total&&__md.env.sample',timeout=30000); need(await pg.locator('#gAi').text_content()=='Claude' and await J(pg,'__md.env.api'))
            await pg.click('#bSongs'); await pg.click('#ck'); await pg.wait_for_function('__md.lastChk',timeout=60000); await pg.wait_for_timeout(200); r=await J(pg,'__md.lastChk'); w={x['name']:(x['st'],x['note']) for x in r if x['cap']=='D14'}; need(w.get('Claude bağlantısı')==('ok','Kendi API anahtarınla bağlı.') and w.get('Claude gerçekten cevap veriyor',('',''))[0]=='ok' and not [x for x in r if x['st']=='fail'],w); await shot(pg,'a_kontrol'); await pg.click('.x')
        async with chk('D14','Boş parçada “Claude’dan kıvılcım” geliyor; bağlantı kesilince anahtar siliniyor, panel önerilere dönüyor'):
            await pg.click('#bSongs'); await pg.click('#nw'); await pg.wait_for_timeout(300); need(await pg.locator('#e4').count()==1,'kıvılcım düğmesi yok'); n0=await pg.locator('.card').count(); await pg.click('#e4'); await pg.wait_for_function(f"document.querySelectorAll('.card').length>={n0+2}",timeout=8000); await pg.click('#aiX')
            await pg.click('#bSongs'); await pg.click('#ak'); await pg.wait_for_timeout(200); need('Bağlı.' in await pg.locator('dialog[open]').text_content()); await pg.click('#akT'); await pg.wait_for_function("document.getElementById('akM').textContent.includes('Çalışıyor')",timeout=8000); await shot(pg,'a_baglanti'); await pg.click('#akX'); await pg.wait_for_timeout(300)
            need(await J(pg,'localStorage.getItem("md.key")===null&&!__md.env.api&&!__md.env.sample&&__md.ping===null') and await pg.locator('#gAi').text_content()=='Claude’a götür' and await pg.locator('#e4').count()==0)
            await pg.click('#e5'); await pg.wait_for_timeout(500); await pg.click('#bPlay'); await panel(pg); need(await pg.locator('#say').is_hidden() and 'Parçama bak' in await pg.locator('#qs').text_content()); await pg.click('#aiX')
        await c.close()

        # ---------- iki sürüm arasında parça taşıma (kopyala - yapıştır) ----------
        LOADED='window.__md&&__md.S.loaded===__md.S.total'; CLIP=['clipboard-read','clipboard-write']
        cs=await b.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,permissions=CLIP); ps=await cs.new_page(); ps.on('pageerror',lambda e:serr.append('ERR '+str(e))); await ps.goto(BASE); await ps.wait_for_function(LOADED,timeout=40000)
        cc=await b.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,permissions=CLIP); pc=await cc.new_page(); pc.on('pageerror',lambda e:serr.append('ERR '+str(e))); await pc.add_init_script(MOCK); await pc.goto(URL); await pc.wait_for_function(LOADED,timeout=40000); await pc.wait_for_timeout(300)
        NS="Object.values(__md.songs).filter(s=>!s.del).length"; TOAST="document.getElementById('toast').textContent"
        async with chk('D23','GitHub sürümünden Claude’daki sürüme: parça kopyalanıyor, Claude’daki sürümde kaldığı yerden açılıyor ve oranın kaydına giriyor'):
            await ps.click('#e5'); await ps.wait_for_timeout(800); await ps.click('#bPlay'); sid=await J(ps,'__md.song.id'); mel=await J(ps,'JSON.stringify(__md.song.parts.A.mel)')
            await ps.click('#bSongs'); await ps.click('#mvC'); await ps.wait_for_selector('dialog[open] a.go',timeout=4000); t=await ps.locator('dialog[open]').text_content(); need('Parça kopyalandı' in t and 'Kopyalananı al' in t,t); need(await ps.locator('a.go').get_attribute('href')=='https://claude.ai/artifact/TTxCuvemYFhkq94mHUuotF'); await shot(ps,'m_kopyalandi')
            bad=[r for r in await J(ps,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
            txt=await J(ps,'navigator.clipboard.readText()'); d=json.loads(txt); need(d['songs'][0]['id']==sid and len(d['songs'])==1); await ps.click('.x')
            await pc.click('#bSongs'); await pc.click('#mvP'); await pc.wait_for_selector('#mvT',state='visible',timeout=3000); await shot(pc,'m_yapistir'); bad=[r for r in await J(pc,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
            await pc.fill('#mvT',txt); await pc.wait_for_function(f"__md.song.id==={json.dumps(sid)}&&!document.querySelector('dialog[open]')",timeout=4000); need(await J(pc,'JSON.stringify(__md.song.parts.A.mel)')==mel and await J(pc,'__md.song.name')=='Örnek parça' and 'geldi' in await J(pc,TOAST)); await pc.wait_for_timeout(1700); need(await J(pc,f'!!window.__store[{json.dumps(sid)}]'),'Claude’daki sürümün kaydına girmedi')
        async with chk('D23','Claude’la değişen parça geri gelince telefondaki eski halinin yerine geçiyor, kopya üremiyor; aynısı ikinci kez gelince bir şey olmuyor'):
            await pc.click('[data-t=c]'); await J(pc,"__md.preview({part:'A',chords:['Dm9','G7sus4','Fmaj9','A7sus4'],comp:'long',bass:'pedal'},'Askıda',null)"); await pc.wait_for_timeout(200); await pc.click('#gGo'); await pc.wait_for_timeout(300)
            if await J(pc,'__md.S.playing'): await pc.click('#bPlay')
            if await pc.locator('#ai.open').count(): await pc.click('#aiX')
            need(await J(pc,'__md.song.parts.A.ch.join()')=='Dm9,,G7sus4,,Fmaj9,,A7sus4,')
            await pc.click('#bSongs'); await pc.click('#mvC'); await pc.wait_for_selector('dialog[open] a.go',timeout=4000); need(await pc.locator('a.go').get_attribute('href')=='https://aydoganalpeer.github.io/drum-lab/muzik-defteri/' and 'GitHub sürümünü aç' in await pc.locator('dialog[open]').text_content()); txt2=await J(pc,'navigator.clipboard.readText()'); await pc.click('.x')
            await J(ps,f'navigator.clipboard.writeText({json.dumps(txt2)})'); await ps.click('#bSongs'); await ps.click('#mvP'); await ps.wait_for_function("__md.song.parts.A.ch.join()==='Dm9,,G7sus4,,Fmaj9,,A7sus4,'&&!document.querySelector('dialog[open]')",timeout=4000); need(await J(ps,NS)==1 and await J(ps,'__md.song.id')==sid,await J(ps,NS))
            await ps.reload(); await ps.wait_for_function(LOADED,timeout=30000); need(await J(ps,'__md.song.parts.A.ch.join()')=='Dm9,,G7sus4,,Fmaj9,,A7sus4,','yenilenince eski hali geldi')
            await ps.click('#bSongs'); await ps.click('#mvP'); await ps.wait_for_function(TOAST+".includes('zaten aynı')",timeout=4000); need(await J(ps,NS)==1)
        async with chk('D23','Aynı parça iki yerde de değişmişse ikisi de saklanıyor; parça olmayan yazı reddediliyor'):
            await ps.click('#bSongs'); await ps.fill('#nm','Telefonda değişti'); await ps.click('#nmB'); await ps.wait_for_timeout(200)
            await pc.click('#bSongs'); await pc.fill('#nm','Claude’da değişti'); await pc.click('#nmB'); await pc.wait_for_timeout(200); await pc.click('#bSongs'); await pc.click('#mvC'); await pc.wait_for_selector('dialog[open] a.go',timeout=4000); txt3=await J(pc,'navigator.clipboard.readText()'); await pc.click('.x')
            await J(ps,f'navigator.clipboard.writeText({json.dumps(txt3)})'); await ps.click('#bSongs'); await ps.click('#mvP'); await ps.wait_for_function("__md.song.name==='Claude’da değişti'",timeout=4000); v=await J(ps,"Object.values(__md.songs).filter(s=>!s.del).map(s=>s.name).sort()"); need(v==['Claude’da değişti','Telefonda değişti (buradaki hali)'],v); need('sakladım' in await J(ps,TOAST)); await shot(ps,'m_ikisi')
            await J(ps,"navigator.clipboard.writeText('merhaba, bu bir parça değil')"); await ps.click('#bSongs'); await ps.click('#mvP'); await ps.wait_for_selector('#mvT',state='visible',timeout=3000); await ps.fill('#mvT','{"say":"parça değil"}'); await ps.wait_for_function(TOAST+".includes('kopyalanmış bir parça değil')",timeout=4000); need(await J(ps,NS)==2); await ps.click('.x')
        async with chk('D23','Kopyalama izni verilmezse parça elle kopyalanacak biçimde gösteriliyor'):
            await J(pc,"(()=>{navigator.clipboard.writeText=()=>Promise.reject(new Error('izin yok'));document.execCommand=()=>false})()"); await pc.click('#bSongs'); await pc.click('#mvC'); await pc.wait_for_selector('#mvO',timeout=4000); d=json.loads(await pc.locator('#mvO').input_value()); need(d['songs'][0]['name']=='Claude’da değişti' and 'kopyalayamadı' in await pc.locator('dialog[open]').text_content()); await shot(pc,'m_elle'); await pc.click('.x')
        async with chk('D6','Claude’daki sürüm klavyeye izin alamayınca yol gösteriyor: parça kopyalanıyor, defterin kendi sayfası açılıyor; orada parça geliyor, klavye bağlanıyor, çalınan duyuluyor ve yazılıyor'):
            pc=await cc.new_page(); pc.on('pageerror',lambda e:serr.append('ERR '+str(e))); await pc.set_viewport_size({'width':1300,'height':820}); await pc.add_init_script(MOCK+"navigator.requestMIDIAccess=()=>Promise.reject(new DOMException('x','SecurityError'));"); await pc.goto(URL); await pc.wait_for_function(LOADED,timeout=40000); await pc.wait_for_timeout(300)
            await J(pc,"(()=>{const s=JSON.parse(JSON.stringify(__md.song));s.id='pikinci';s.name='İkinci parça';s.updated=5;__md.songs.pikinci=s})()"); nm=await J(pc,'__md.song.name'); s0=await J(pc,'__md.song.id'); need(await J(pc,'__md.song.parts.A.mel.length')>0); await pc.click('#bKey'); await pc.click('#kMi'); await pc.wait_for_selector('#kMo',timeout=3000); need('kendi sayfasında' in await pc.locator('#kMs').text_content()); await shot(pc,'k_izin_yok'); await pc.click('#kMo'); await pc.wait_for_selector('dialog[open] a.go',timeout=4000); need((await pc.locator('a.go').get_attribute('href')).endswith('/muzik-defteri/#klavye')); await shot(pc,'k_yol'); txt=await J(pc,'navigator.clipboard.readText()'); al=json.loads(txt); need(al['open']==s0 and al['songs'][0]['id']==s0 and len(al['songs'])==await J(pc,"Object.values(__md.songs).filter(s=>!s.del).length") and len(al['songs'])>=2,len(al['songs']))
            pk=await cs.new_page(); pk.on('pageerror',lambda e:serr.append('ERR '+str(e))); await pk.set_viewport_size({'width':1300,'height':820}); await pk.add_init_script("navigator.requestMIDIAccess=async()=>{const i={name:'Test Keys'};window.__min=i;return{inputs:new Map([['1',i]]),onstatechange:null}};"); await pk.goto(BASE+'#klavye'); await pk.wait_for_function(LOADED,timeout=40000); need(await J(pk,"document.getElementById('dlg').open&&location.hash===''"),'pencere açılmadı')
            await J(pk,"navigator.clipboard.writeText('parça değil')"); await pk.click('#klP'); await pk.wait_for_function("document.getElementById('klS').textContent.includes('bulamadım')",timeout=3000); await J(pk,f'navigator.clipboard.writeText({json.dumps(txt)})'); await pk.click('#klP'); await pk.wait_for_function(f"__md.song.id==={json.dumps(s0)}&&document.getElementById('dlg').open&&!document.getElementById('klP')",timeout=4000); need(nm in await pk.locator('#klS').text_content()); need(await J(pk,'(L=>L.every(i=>__md.songs[i]&&!__md.songs[i].del))('+json.dumps([s['id'] for s in al['songs']])+')'),'defterin tamamı gelmedi')
            await pk.click('#kMi'); await pk.wait_for_function("document.getElementById('kMs').textContent.includes('Test Keys')",timeout=3000); await J(pk,"(()=>{__min.onmidimessage({data:[144,76,90]});setTimeout(()=>__min.onmidimessage({data:[128,76,0]}),80)})()"); await pk.wait_for_timeout(160); need('Duyuyorum: E5' in await pk.locator('#kMs').text_content(),await pk.locator('#kMs').text_content()); await shot(pk,'k_bagli'); bad=[r for r in await J(pk,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad)); await pk.click('#klK'); need(not await J(pk,"document.getElementById('dlg').open"))
            await pk.click('[data-t=m]'); n0=await J(pk,'__md.song.parts[__md.ui.part].mel.length'); await pk.click('#bRec'); await J(pk,"(async()=>{const w=t=>new Promise(r=>setTimeout(r,t)),S=__md.S;while(!(S.pos()>=20))await w(4);__min.onmidimessage({data:[144,83,90]});await w(200);__min.onmidimessage({data:[128,83,0]});await w(60)})()"); await pk.click('#bRec'); need(await J(pk,'__md.song.parts[__md.ui.part].mel.some(e=>e[2]===83)'),'klavyeden çalınan yazılmadı')
            await pk.reload(); await pk.wait_for_function(LOADED,timeout=40000); need(not await J(pk,"document.getElementById('dlg').open") and await J(pk,'__md.song.id')==s0,'yenilenince pencere yeniden açıldı')
        async with chk('D6','Kendi sayfasında klavye penceresinde Cmd+V de parçayı getiriyor'):
            await pk.goto('about:blank'); await pk.goto(BASE+'#klavye'); await pk.wait_for_function(LOADED,timeout=40000); d=json.loads(txt); d={'md':1,'songs':d['songs'][:1]}; d['songs'][0]['id']='pklavye'; d['songs'][0]['name']='Yapıştırılan'; await pk.evaluate("([t])=>{const d=new DataTransfer();d.setData('text/plain',t);document.getElementById('klP').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}",[json.dumps(d)]); await pk.wait_for_function("__md.song.id==='pklavye'&&document.getElementById('dlg').open&&!document.getElementById('klP')",timeout=4000)
        await cs.close(); await cc.close()
        # ---------- mikrofon ham sesten okunur: kaydedici (MediaRecorder) olsa da olmasa da ----------
        for nm,pre in(('kaydedici (MediaRecorder) yokken','window.MediaRecorder=undefined;'),('kaydedicinin dosyası açılamaz olsa da (kaydedici kullanılmıyor)',"(()=>{const P=(self.AudioContext||self.webkitAudioContext).prototype,o=P.decodeAudioData;P.decodeAudioData=function(ab,y,z){if(ab&&ab.byteLength>4&&new DataView(ab).getUint32(0)===0x1A45DFA3){window.__rej=(window.__rej||0)+1;const e=new DOMException('x','EncodingError');z&&z(e);return Promise.reject(e)}return o.apply(this,arguments)}})();")):
            c,pg=await sctx(390,740,pre=pre)
            async with chk('D1','Mikrofon: '+nm+' ham sesten melodi çıkıyor'):
                await pg.click('#e1'); await pg.wait_for_timeout(200); await pg.uncheck('#hC'); await pg.click('#mic'); await pg.wait_for_timeout(4700); await pg.click('#mic'); await pg.wait_for_selector('#rN',timeout=8000); await pg.wait_for_timeout(300)
                t=await pg.locator('#rN').text_content(); need(t.split()==['D','F','A','G','E','C','D'],t); need(not await J(pg,'window.__rej||0'),'mikrofon yolu kaydedici dosyasına gitti'); await pg.click('#rOk'); await pg.wait_for_timeout(300); need(await J(pg,'__md.song.parts.A.mel.length')==7)
            await c.close()
        # ---------- bilgisayar ----------
        c,pg=await sctx(1280,800,touch=False)
        async with chk('D22','GitHub sürümü bilgisayarda: yan panel yok, uygulamanın kendi önerileri dinleniyor'):
            await pg.click('#e5'); await pg.wait_for_timeout(900); await pg.keyboard.press('Space'); need(await J(pg,'getComputedStyle(document.getElementById("ai")).position')=='fixed'); await pg.keyboard.press('2'); await panel(pg); need(await pg.locator('#ai.open').count()==1 and [x.strip() for x in await pg.locator('#qs button').all_text_contents()]==['Parçama bak','Hızlı akor önerisi','Şaşırt','Claude’a götür'] and await pg.locator('#say').is_hidden())
            await pg.click('#qs button:has-text("Hızlı akor önerisi")'); await pg.wait_for_timeout(400); need(await pg.locator('.card').count()>=2,'hazır öneri gelmedi'); await shot(pg,'s_oneri'); await pg.click('#aiX'); need(await J(pg,'document.documentElement.scrollWidth<=innerWidth'))
            bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
        async with chk('D24','GitHub sürümünde Claude bağlı değilken Şaşırt panelden de çalışıyor'):
            n0=await pg.locator('.card').count(); c0=await J(pg,'__md.song.parts.A.ch.join()'); await panel(pg); await pg.click('#qs button:has-text("Şaşırt")'); await pg.wait_for_timeout(300); need(await pg.locator('.card').count()==n0+3,'kart gelmedi')
            await pg.click(f'.card >> nth={n0} >> button.k'); await pg.wait_for_timeout(300); c1=await J(pg,'__md.song.parts.A.ch.join()'); need(c1!=c0 and await J(pg,'__md.pv===null') and await pg.locator('#ai.open').count()==0,(c0,c1)); await pg.keyboard.press('1'); await pg.wait_for_timeout(150); await panel(pg)
            need('Şaşırt' in [x.strip() for x in await pg.locator('#qs button').all_text_contents()],'melodi ekranında panelde Şaşırt yok'); await pg.click('#aiX'); await pg.click('#bUndo'); need(await J(pg,'__md.song.parts.A.ch.join()')==c0); await pg.keyboard.press('2'); await pg.wait_for_timeout(100)
            if await J(pg,'__md.S.playing'): await pg.keyboard.press('Space')
        async with chk('D20','Bilgisayarda Ableton paketi düz iniyor, dosyalar geçerli'):
            await pg.click('#bExp')
            async with pg.expect_download() as di: await pg.click('#xZ')
            d=await di.value; need(d.suggested_filename.endswith('Ableton.zip'),d.suggested_filename); f=os.path.join(OUT,'solo.zip'); await d.save_as(f); z=zipfile.ZipFile(f); need(z.testzip() is None and sum(n.endswith('.mid') for n in z.namelist())==5,z.namelist())
            if await pg.locator('dialog[open] .x').count(): await pg.click('.x')
        async with chk('D23','Bilgisayarda tarayıcı kurmayı öneriyorsa Parçalar’da “Uygulama olarak kur” çıkıyor ve çalışıyor'):
            await pg.click('#bSongs'); need(await pg.locator('#inst').count()==0,'öneri yokken düğme var'); await pg.click('.x')
            await J(pg,"(()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{window.__pr=(window.__pr||0)+1};e.userChoice=Promise.resolve({outcome:'accepted'});dispatchEvent(e);window.__pd=e.defaultPrevented})()")
            await pg.click('#bSongs'); need(await pg.locator('#inst').text_content()=='Uygulama olarak kur' and await J(pg,'__pd')); await pg.click('#inst'); await pg.wait_for_timeout(200); need(await J(pg,'window.__pr')==1 and await pg.locator('dialog[open]').count()==0)
        async with chk('D17','Yedek al, defteri boşalt, yedekten geri yükle'):
            await pg.click('#bSongs'); await pg.click('#cp'); await pg.wait_for_timeout(200); await pg.click('#bSongs')
            async with pg.expect_download() as di: await pg.click('#bkA')
            d=await di.value; f=os.path.join(OUT,'yedek.json'); await d.save_as(f); n0=await J(pg,'Object.keys(__md.songs).length'); need(n0==2,n0)
            if await pg.locator('dialog[open] .x').count(): await pg.click('.x')
            await J(pg,'localStorage.clear()'); await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); need(await J(pg,'Object.keys(__md.songs).length')==0)
            await pg.click('#bSongs'); await pg.set_input_files('#bi',f); await pg.wait_for_timeout(400); v=await J(pg,'[Object.keys(__md.songs).length,__md.song.parts.A.mel.length>0,!!localStorage.getItem("md.songs")]'); need(v==[2,True,True],v)
            await pg.click('#bSongs'); await pg.set_input_files('#bi',f); await pg.wait_for_timeout(300); need(await J(pg,'Object.keys(__md.songs).length')==2,'aynı yedek ikinci kez kopya üretti')
        await c.close()
        # ---------- iPhone Safari gibi: ana ekrana ekleme hatırlatması ----------
        c,pg=await sctx(360,640,ua=IPHONE)
        async with chk('D23','iPhone’da tarayıcıda açılınca ana ekrana ekleme önce geliyor, anlatımı var, ekran taşmıyor'):
            need(await pg.locator('#e0').count()==1 and await J(pg,'__md.env.ios&&!__md.env.home')); await shot(pg,'s_iphone_bos')
            bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
            await pg.click('#e0'); await pg.wait_for_timeout(200); t=await pg.locator('dialog[open]').text_content(); need('Ana Ekrana Ekle' in t and 'Paylaş' in t,t); await shot(pg,'s_iphone_nasil'); await pg.click('.x')
            await pg.click('#bSongs'); need(await pg.locator('#inst').text_content()=='Ana ekrana ekle'); await pg.click('#inst'); await pg.wait_for_timeout(200); need('Ana Ekrana Ekle' in await pg.locator('dialog[open]').text_content()); await pg.click('.x')
            await pg.click('#e5'); await pg.wait_for_timeout(700); await pg.click('#bPlay'); t=await pg.locator('#gT').text_content(); need('ana ekrana ekle' in t,t); await shot(pg,'s_iphone_adim')
            bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad))
            await pg.click('#gSkip'); await pg.wait_for_timeout(150); t=await pg.locator('#gT').text_content(); need('ana ekrana' not in t,t); await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); need('ana ekrana' not in await pg.locator('#gT').text_content(),'atlanan hatırlatma geri geldi')
            need(await J(pg,"__md.CHK.run({only:'D13'}).then(r=>r.every(x=>x.st==='ok'))"),'adım kontrolü bozuldu')
        await c.close()
        c,pg=await sctx(390,740,ua=IPHONE,pre="Object.defineProperty(Navigator.prototype,'standalone',{get:()=>true});")
        async with chk('D23','Ana ekrandan açılınca hatırlatma yok'):
            need(await pg.locator('#e0').count()==0 and await J(pg,'__md.env.home')); await pg.click('#bSongs'); need(await pg.locator('#inst').count()==0); await pg.click('.x')
        await c.close()
        # ---------- aynı adresteki Drum Lab ile birlikte ----------
        if ROOT:
            c=await b.new_context(viewport={'width':390,'height':740},has_touch=True); await c.route(lambda u: not u.startswith(ORG), lambda r: r.abort()); pg=await c.new_page(); perr=[]; pg.on('pageerror',lambda e:perr.append(str(e)))
            async with chk('D23','Drum Lab aynı adreste açıkken: defter kendi sayfasını açıyor, kendi servis çalışanı devralıyor, öbürünün önbelleğine dokunmuyor'):
                await pg.goto(ORG+'/drum-lab/',wait_until='domcontentloaded'); await pg.wait_for_function('navigator.serviceWorker.controller',timeout=30000); dt=await pg.title(); need('defteri' not in dt,dt); await pg.wait_for_timeout(1500)
                k0=await J(pg,'caches.keys()'); need('davul-pratik-v1' in k0,k0); n0=await J(pg,"caches.open('davul-pratik-v1').then(c=>c.keys()).then(k=>k.length)")
                del perr[:]; await pg.goto(BASE); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=40000); need(await pg.title()=='Müzik defteri' and await J(pg,'__md.env.solo')); need(not perr,perr)
                await pg.wait_for_function("navigator.serviceWorker.controller&&navigator.serviceWorker.controller.scriptURL.endsWith('/muzik-defteri/sw.js')",timeout=20000); r=await cached(pg); need(r and r['have']>=r['need'],r)
                k1=await J(pg,'caches.keys()'); need('davul-pratik-v1' in k1 and 'muzik-defteri-v1' in k1,k1)
            async with chk('D23','İnternet kesikken ikisi de kendi sayfasını açıyor'):
                NET['down']=True
                try:
                    await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); need(await pg.title()=='Müzik defteri')
                    await pg.goto(ORG+'/drum-lab/',wait_until='domcontentloaded'); need(await pg.title()==dt,await pg.title()); need(await J(pg,"caches.open('davul-pratik-v1').then(c=>c.keys()).then(k=>k.length)")>=n0,'Drum Lab önbelleği küçüldü')
                    await pg.goto(BASE); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=30000); need(await pg.title()=='Müzik defteri')
                finally: NET['down']=False
            await c.close()
        else: print('  (Drum Lab ile birlikte yaşama kontrolü atlandı: depo kökü yok, MD_ROOT ver)')
        rec('D23','GitHub sürümünde sayfada hata yok',not serr,'; '.join(dict.fromkeys(serr))[:300])
        await b.close()
        # ---------- iPhone'un tarayıcı motoru (WebKit) ----------
        try: wk=await p.webkit.launch()
        except Exception as e: wk=None; print('  (WebKit yok, iPhone motoru kontrolü atlandı: '+str(e)[:80]+')')
        if wk:
            # tıkla mırıldanma, iPhone'un motorunda (sahte söyleyen)
            cw=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE); pw=await cw.new_page(); herr=[]; pw.on('pageerror',lambda e:herr.append(str(e)))
            await pw.add_init_script(FAKE); await pw.goto(BASE); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300)
            await hum_checks(pw,J,need,chk,shot,'WebKit: ',saved=False); rec('D1','WebKit: mırıldanma akışında sayfa hatası yok',not herr,herr); await cw.close()
            cw=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE); pw=await cw.new_page(); berr=[]; pw.on('pageerror',lambda e:berr.append(str(e)))
            await pw.add_init_script(SEEDB); await pw.goto(BASE); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300)
            await bar_checks(pw,J,need,chk,shot,'WebKit: '); await J(pw,'try{sessionStorage.removeItem("sb")}catch(e){}'); await pw.reload(); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300); await zoom_checks(pw,J,need,chk,shot,'WebKit: '); rec('D5','WebKit: ölçü şeridinde sayfa hatası yok',not berr,berr); await cw.close()
            cw=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE); pw=await cw.new_page(); lerr=[]; pw.on('pageerror',lambda e:lerr.append(str(e)))
            await pw.add_init_script(SEEDB+STARTS); await pw.goto(BASE); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300)
            await loop_checks(pw,J,need,chk,shot,'WebKit: '); await clen_checks(pw,J,need,chk,shot,'WebKit: '); rec('D12','WebKit: oktav ve döngü akışında sayfa hatası yok',not lerr,lerr); await cw.close()
            cw=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE); pw=await cw.new_page(); uerr=[]; pw.on('pageerror',lambda e:uerr.append(str(e)))
            await pw.add_init_script(SEEDF); await pw.goto(BASE); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300)
            await use_checks(pw,J,need,chk,shot,'WebKit: ',ai=False); await style_checks(pw,J,need,chk,shot,'WebKit: ',ai=False); rec('D21','WebKit: yeni akışlarda sayfa hatası yok',not uerr,uerr); await cw.close()
            werr=[]; c=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE); pg=await c.new_page(); pg.on('pageerror',lambda e:werr.append(str(e)))
            # bu motorda sahte mikrofon yok: aynı melodiyi çalan bir ses akışı mikrofonun yerine geçer. Melodi önceden kaydedilmiş bir ses olarak çalınır:
            # Bu motorun ses saati bu makinede kayıt başlarken bazen yaklaşık 1 saniye donup zıplıyor ve akıştan ses kayboluyor (eski sürümde de aynı; 29 Aralık 2026'da
            # yan yana ölçüldü). __pt kaydın saatini ayrıca izler: donmuş kayıt geçersiz sayılır ve yenisi alınır; geçerli kayıtta notalar eksiksiz istenir
            await pg.add_init_script("(()=>{const o=AudioContext.prototype.createScriptProcessor;window.__pt=[];AudioContext.prototype.createScriptProcessor=function(...a){const n=o.apply(this,a),sr=this.sampleRate;window.__pt=[];n.addEventListener('audioprocess',e=>window.__pt.push(e.playbackTime*sr/e.inputBuffer.length));return n}})()")
            await pg.add_init_script("window.__gum=0;const __f=async()=>{window.__gum++;const A=__md.S.ensure(),C=new OfflineAudioContext(1,Math.round(A.sampleRate*5),A.sampleRate),o=C.createOscillator(),g=C.createGain();o.type='sawtooth';let t=.3;g.gain.value=0;for(const[m,du]of[[50,.375],[53,.375],[57,.75],[55,.375],[52,.375],[48,.375],[50,1.1]]){o.frequency.setValueAtTime(440*2**((m-69)/12),t);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.2,t+.04);g.gain.setValueAtTime(.2,t+du-.06);g.gain.linearRampToValueAtTime(0,t+du);t+=du}o.connect(g);g.connect(C.destination);o.start();const b=await C.startRendering(),d=A.createMediaStreamDestination(),s=A.createBufferSource();s.buffer=b;s.connect(d);s.start();return d.stream};try{Object.defineProperty(MediaDevices.prototype,'getUserMedia',{value:__f,configurable:true,writable:true})}catch(e){}try{Object.defineProperty(navigator.mediaDevices,'getUserMedia',{value:__f,configurable:true,writable:true})}catch(e){}")
            async with chk('D23','iPhone’un motorunda (WebKit) açılıyor, sesler yükleniyor, örnek parça çalıyor'):
                await pg.goto(BASE); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pg.wait_for_timeout(300); need(await J(pg,'__md.env.solo&&__md.env.ios') and await pg.locator('#e0').count()==1); await shot(pg,'w_bos')
                await pg.click('#e5'); await pg.wait_for_timeout(1200); need(await J(pg,'__md.S.playing'),'çalmıyor'); await shot(pg,'w_ornek'); await pg.click('#bPlay')
                bad=[r for r in await J(pg,"__md.CHK.run({dev:true,only:'D21'})") if r['st']=='fail']; need(not bad,'; '.join(r['note'] for r in bad)); need(not werr,werr)
            async with chk('D1','WebKit’te ses akışından mırıldanma melodiye dönüyor (kaydedici '+('var' if await J(pg,'typeof MediaRecorder')=='function' else 'yok')+')'):
                await pg.click('#bSongs'); await pg.click('#nw'); await pg.wait_for_timeout(200); await pg.click('#e1'); await pg.wait_for_timeout(200); await pg.uncheck('#hC'); ok=False
                for k in range(8):
                    await pg.click('#mic'); await pg.wait_for_timeout(4700); need(await J(pg,'__gum')==k+1,'akış istenmedi'); await pg.click('#mic'); await pg.wait_for_selector('#rN',timeout=10000); await pg.wait_for_timeout(300)
                    ok=await J(pg,"__pt.length>40&&__pt.every((p,i)=>!i||Math.abs(p-__pt[i-1]-1)<.4)"); t=await pg.locator('#rN').text_content()
                    if ok or k==7: break
                    await pg.click('#rNo'); await pg.wait_for_selector('#mic',timeout=5000); await pg.wait_for_timeout(300)
                print(f'       ({k+1}. kayıt'+('' if k==0 else f'; önceki {k} kayıtta ses motoru dondu, geçersiz')+')'); need(ok,'ses motoru sekiz kayıtta da dondu, ölçülemedi'); need(t.split()==['D','F','A','G','E','C','D'],t); await shot(pg,'w_mirildan'); await pg.click('#rOk'); await pg.wait_for_timeout(300); need(await J(pg,'__md.song.parts.A.mel.length')==7)
            async with chk('D24','WebKit’te Şaşırt ve Küme: fikir dinleniyor, alınıyor; küme sesle çalıyor'):
                m0=await J(pg,'JSON.stringify(__md.song.parts.A.mel)'); await pg.click('#tTw'); await pg.wait_for_timeout(300); need(await pg.locator('.card').count()==3,'kart yok'); await pg.click('.card >> nth=0 >> button >> nth=0'); await pg.wait_for_timeout(500); need(await J(pg,'!!__md.pv&&__md.S.playing&&__md.S.ctx.state==="running"'),'dinletmiyor'); await shot(pg,'w_sasirt')
                await pg.click('.card >> nth=0 >> button.k'); await pg.wait_for_timeout(300); m1=await J(pg,'JSON.stringify(__md.song.parts.A.mel)'); need(m1!=m0 and len(json.loads(m1))==7 and await J(pg,'__md.song.parts.A.mel.some(e=>!__md.T.inSc(__md.song,e[2]))'),'yanlış nota alınmadı')
                if await J(pg,'__md.S.playing'): await pg.click('#bPlay')
                await pg.click('[data-t=c]'); await pg.wait_for_timeout(150); await pg.click('#tSug'); await pg.wait_for_timeout(300); n=await pg.locator('.card').count(); await pg.click(f'.card >> nth={n-3} >> button.k'); await pg.wait_for_timeout(300)
                if await J(pg,'__md.S.playing'): await pg.click('#bPlay')
                await pg.click('#tCl'); await pg.wait_for_timeout(250); await pg.click('#bPlay'); await pg.wait_for_timeout(700); need(await J(pg,'[__md.song.parts.A.cv,__md.S.playing,__md.S.ctx.state]')==['cl',True,'running'] and not werr,werr); await shot(pg,'w_kume'); await pg.click('#bPlay'); await pg.click('[data-t=m]'); await pg.wait_for_timeout(120)
            async with chk('D14','WebKit’te Claude bağlanıyor ve akan cevaptan kartlar çıkıyor'):
                # servis çalışanı açıkken bu motorda istek araya alınamıyor; sahte API için ayrı, servis çalışansız bir pencere
                c2=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE,service_workers='block'); p2=await c2.new_page(); p2.on('pageerror',lambda e:werr.append(str(e))); await c2.route('https://api.anthropic.com/**',api_route); API_MODE['m']='ok'; del API_LOG[:]
                await p2.goto(BASE); await p2.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await p2.click('#e5'); await p2.wait_for_timeout(900); await p2.click('#bPlay'); await p2.click('#bSongs'); await p2.click('#ak'); await p2.fill('#akI',KEY); await p2.click('#akB'); await p2.wait_for_function('__md.env.api&&!document.querySelector("dialog[open]")',timeout=10000)
                await J(p2,"(()=>{document.getElementById('sayT').value='Buna akor öner';document.getElementById('sayB').click()})()"); await p2.wait_for_function("document.querySelectorAll('.card').length>=2",timeout=10000); need('asılı kalıyor' in await p2.locator('#log').text_content() and len(API_LOG)==2 and not werr,(len(API_LOG),werr)); await shot(p2,'w_claude'); await c2.close()
            async with chk('D23','WebKit’te kopyalanan parça yapıştırma kutusundan alınıyor'):
                await pg.click('#bSongs'); await pg.click('#mvP'); await pg.wait_for_selector('#mvT',state='visible',timeout=5000); await pg.fill('#mvT',txt3); await pg.wait_for_function("__md.song.name==='Claude’da değişti'&&!document.querySelector('dialog[open]')",timeout=5000); need(await J(pg,'__md.song.parts.A.ch.join()')=='Dm9,,G7sus4,,Fmaj9,,A7sus4,')
            async with chk('D23','WebKit’te uygulamanın kendi kontrolleri kırmızı vermiyor'):
                r=await J(pg,"__md.CHK.run({light:true})"); bad=[x for x in r if x['st']=='fail']; need(not bad,[(x['cap'],x['name'],x['note']) for x in bad][:4])
            async with chk('D23','WebKit’te servis çalışanı kuruluyor, internet kesikken açılıyor'):
                await pg.wait_for_function('navigator.serviceWorker&&navigator.serviceWorker.controller',timeout=20000); r=await cached(pg); need(r and r['have']>=r['need'],r)
                NET['down']=True
                try: await pg.reload(); await pg.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=40000); need(await J(pg,"__md.song.name==='Claude’da değişti'&&Object.values(__md.songs).some(s=>s.parts.A.mel.length===7)"),'parçalar yerinde değil')
                finally: NET['down']=False
            # gitar ve bas akordu: mikrofon kontrollerinden sonra, kendi sayfasında (uzun çevrimdışı kayıtlar yapıyor)
            cw=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE); pw=await cw.new_page(); await pw.add_init_script(SEEDF); await pw.goto(BASE); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300); await gtr_checks(pw,J,need,chk,shot,'WebKit: '); await riff_checks(pw,J,need,chk,shot,'WebKit: '); await place_checks(pw,J,need,chk,shot,'WebKit: '); await form_checks(pw,J,need,chk,shot,'WebKit: '); await cw.close()
            cw=await wk.new_context(viewport={'width':390,'height':740},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=IPHONE,service_workers='block'); pw=await cw.new_page(); await pw.add_init_script(SEEDF); await pw.goto(BASE); await pw.wait_for_function('window.__md&&__md.S.loaded===__md.S.total',timeout=60000); await pw.wait_for_timeout(300); await got_checks(pw,cw,J,need,chk,shot,'WebKit: ',solo=True); await cw.close()
            await c.close(); await wk.close()
    rec('D21','Sayfada hata yok',not errs,'; '.join(dict.fromkeys(errs))[:300])
    httpd.shutdown()
asyncio.run(main())
bad=[r for r in RES if r['st']=='fail']; warn=[r for r in RES if 'note' in r and r['st']=='ok' and False]
print(f"\n{len(RES)-len(bad)}/{len(RES)} uçtan uca kontrol geçti")
json.dump(dict(results=RES,shots=SHOTS),open(os.path.join(OUT,'e2e.json'),'w'),ensure_ascii=False)
sys.exit(1 if bad else 0)
