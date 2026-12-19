"""Volume (Alper 19 Dec 2026: "ses seviyelerini ayarlama: davulun sesi, müziğin sesi, metronomun sesi").

- the player has a "Ses seviyesi" button; it opens sliders for drums, metronome and (with the song) music
- a slider change is heard at once, also while playing: the drums' or the metronome's own gain under the bus follows it
- drums at 0: the notes are still scheduled at the same times (only silent), so turning them up again is in time
- the music slider sets the YouTube player's volume; on iPhone/iPad (where a page can only mute it) it turns the drums and the
  metronome up over the music instead (×2.5 just above 0), with a note; at 0 the music is muted
- Play with the song before YouTube is ready: the button shows it is loading, the song starts when it is ready
- the output never goes over full scale (a soft clipper after the limiter), even with the drums at most
- the levels and the open panel are remembered on the device"""
import re
from playwright.sync_api import sync_playwright
from common import EX, ENGINE, Report, launch, page, server

SPY = "window.__snd=0;window.__dlSnd=()=>{__snd++};"


def slide(pg, k, v):
    pg.evaluate("([k,v])=>{const e=document.querySelector('.mix input[data-k='+k+']');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", [k, v])


def run():
    R = Report('Ses seviyeleri: davul, müzik, metronom')
    ex = next(e for e in EX['exercises'] if e.get('cat') == 'temel' and not e.get('yt') and not e.get('anim') and not e.get('clip'))
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, SPY + "localStorage.setItem('dp.opts',JSON.stringify({click:true,drums:true}));", errors=errs)
        pg.goto(url + '#e-' + ex['id']); pg.wait_for_selector('.sheet svg'); pg.wait_for_timeout(600)
        btn = pg.locator('button.volb')
        R.check(btn.count() == 1 and pg.locator('.mix').is_hidden(), 'çalarda "Ses seviyesi" düğmesi var, panel kapalı başlıyor')
        btn.click(); pg.wait_for_timeout(150)
        ks = pg.evaluate("[...document.querySelectorAll('.mix input')].filter(e=>e.offsetParent).map(e=>e.dataset.k)")
        R.check(ks == ['d', 'c'], f'sadece davul çalışmasında davul ve metronom kaydırıcısı ({ks})')
        pg.locator('button.play').first.click()
        pg.wait_for_function("()=>{const m=__dlMix();return m.g&&m.g.d!=null}", timeout=8000); pg.wait_for_timeout(300)
        m0 = pg.evaluate('__dlMix()')
        R.check(m0['g'] and abs(m0['g'].get('d', 0) - 1) < .01 and abs(m0['g'].get('c', 0) - 1) < .01,
                f'varsayılan seviye eskisiyle aynı ({m0["g"]})')
        slide(pg, 'd', 0); slide(pg, 'c', 100); pg.wait_for_timeout(300)
        n0 = pg.evaluate("__snd"); m1 = pg.evaluate("__dlMix()")
        R.check(m1['g']['d'] < .01, f'çalarken davul 0: davul kanalı hemen sessiz ({m1["g"]["d"]})')
        R.check(m1['g']['c'] > 1.7, f'metronom en yüksek: tık kanalı ×1,8 ({m1["g"]["c"]})')
        pg.wait_for_timeout(1500); n1 = pg.evaluate('__snd')
        R.check(n1 >= n0 + 3, f'davul sessizken de vuruşlar zamanında planlanıyor (1,5 s içinde {n1 - n0})')
        slide(pg, 'd', 50); pg.wait_for_timeout(300)
        g = pg.evaluate('__dlMix()')['g']['d']
        R.check(abs(g - (50 / 75) ** 2) < .02, f'davul yarıda: kanal {g:.2f}')
        pg.locator('button.play').first.click(); pg.wait_for_timeout(300)
        pg.reload(); pg.wait_for_selector('.sheet svg'); pg.wait_for_timeout(500)
        v = pg.evaluate("[...document.querySelectorAll('.mix input')].map(e=>e.dataset.k+'='+e.value)")
        R.check(pg.locator('.mix').is_visible() and v[:2] == ['d=50', 'c=100'], f'sayfa yenilenince seviyeler ve açık panel duruyor ({v})')
        pg.close()

        # with the song: the music slider drives the player's volume (not on iPhone/iPad: a note instead)
        init = SPY + "localStorage.setItem('dp.songMode','true');localStorage.setItem('dp.opts',JSON.stringify({sCin:0,sDrums:true}));localStorage.setItem('dp.mixOpen','true');"
        for iphone in ([False, True] if ENGINE == 'chromium' else [True]):
            if iphone and ENGINE == 'chromium':
                pg = page(b, init + "Object.defineProperty(navigator,'platform',{get:()=>'MacIntel'});Object.defineProperty(navigator,'maxTouchPoints',{get:()=>5});", errors=errs)
            else:
                pg = page(b, init, errors=errs)
            pg.goto(url + '#e-smoke-on-the-water'); pg.wait_for_selector('.sheet svg'); pg.wait_for_timeout(1500)
            who = 'iPhone/iPad' if iphone else 'bilgisayar/Android'
            mrow = pg.locator('.mix input[data-k=m]')
            if not iphone:
                R.check(mrow.is_visible(), f'{who}: şarkıyla modunda müzik kaydırıcısı var')
                slide(pg, 'm', 40); pg.wait_for_timeout(200)
                vols = [e['v'] for e in pg.evaluate('__ylog') if e['ev'] == 'vol']
                R.check(vols and vols[-1] == 40, f'{who}: müzik 40 → YouTube sesi 40 ({vols[-3:]})')
                pg.get_by_role('button', name=re.compile('Sadece davul')).first.click(); pg.wait_for_timeout(300)
                R.check(mrow.is_hidden(), f'{who}: "Sadece davul"da müzik kaydırıcısı gizli')
            else:
                slide(pg, 'm', 40); pg.wait_for_timeout(150)
                mx = pg.evaluate('__dlMix()'); vols = [e['v'] for e in pg.evaluate('__ylog') if e['ev'] == 'vol']
                R.check(mrow.is_visible() and pg.locator('.mixn').is_visible() and not vols and abs(mx['bal'] - 1.9) < .01,
                        f'{who}: müzik kaydırıcısı var (notuyla); 40 → davul ve metronom müziğin üstüne ×{mx["bal"]}, YouTube sesine dokunulmuyor')
                slide(pg, 'm', 0); pg.wait_for_timeout(150)
                ev = [e['ev'] for e in pg.evaluate('__ylog') if e['ev'] in ('mute', 'unmute')]
                R.check(ev[-1:] == ['mute'] and pg.evaluate('__dlMix()')['bal'] == 1, f'{who}: en solda müzik susuyor ({ev[-2:]})')
                slide(pg, 'm', 100); pg.wait_for_timeout(150)
                ev = [e['ev'] for e in pg.evaluate('__ylog') if e['ev'] in ('mute', 'unmute')]
                R.check(ev[-1:] == ['unmute'], f'{who}: geri açınca müzik geliyor')
            pg.close()

        # Play before YouTube is ready (a slow phone: 2.5 s): the button shows it is loading, then the song starts by itself
        pg = page(b, init + "localStorage.setItem('mockReady','2500');localStorage.setItem('dp.opts',JSON.stringify({sCin:0,sDrums:true}));", errors=errs)
        pg.goto(url + '#e-smoke-on-the-water'); pg.wait_for_selector('.sheet svg'); pg.wait_for_timeout(300)
        pg.locator('button.play').first.click(); pg.wait_for_timeout(200)
        busy = pg.evaluate("document.querySelector('button.play').getAttribute('aria-busy')")
        pg.wait_for_timeout(3500)
        played = [e for e in pg.evaluate('__ylog') if e['ev'] == 'play']
        cur = pg.evaluate('__dlDiag().cur') or {}
        busy2 = pg.evaluate("document.querySelector('button.play').getAttribute('aria-busy')")
        R.check(busy == 'true' and played and cur.get('mode') == 'song' and busy2 is None,
                f'YouTube hazır olmadan Çal: düğme "yükleniyor" ({busy}), hazır olunca şarkı kendisi başlıyor ({len(played)} play, çalma: {cur.get("mode")})')
        pg.locator('button.play').first.click(); pg.close()

        # nothing goes over full scale: the app's own output chain, a big hit (crash, kick, snare, tom) with the drums at most
        pg = page(b, errors=errs)
        pg.goto(url + '#e-' + ex['id']); pg.wait_for_selector('.sheet svg')
        pk = pg.evaluate("""async()=>{const sr=48000,oc=new OfflineAudioContext(2,sr*2,sr),B={};
          for(const n of ['kick','snare-acc','hh-acc','crash','tom-floor']){const r=await fetch('sounds/'+n+'.mp3');B[n]=await oc.decodeAudioData(await r.arrayBuffer())}
          const m=oc.createGain();m.gain.value=.7*1.78*2.5;m.connect(__dlOutChain(oc));
          const hit=(n,t)=>{const s=oc.createBufferSource();s.buffer=B[n];s.connect(m);s.start(t)};
          for(let k=0;k<6;k++){const t=.05+k*.25;hit('hh-acc',t);hit('kick',t);if(k%2)hit('snare-acc',t);if(k%3==0){hit('crash',t);hit('tom-floor',t)}}
          const o=await oc.startRendering();let p=0;for(let c=0;c<2;c++)for(const v of o.getChannelData(c))p=Math.max(p,Math.abs(v));return p}""")
        R.check(pk < .97, f'en yüksek davul + iPhone müzik dengesinde bile ses taşmıyor (tepe {pk:.3f})')
        pg.close()
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
