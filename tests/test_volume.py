"""Volume (Alper 19 Dec 2026: "ses seviyelerini ayarlama: davulun sesi, müziğin sesi, metronomun sesi").

- the player has a "Ses seviyesi" button; it opens sliders for drums, metronome and (with the song) music
- a slider change is heard at once, also while playing: the drums' or the metronome's own gain under the bus follows it
- drums at 0: the notes are still scheduled at the same times (only silent), so turning them up again is in time
- the music slider sets the YouTube player's volume; on iPhone/iPad (where a page cannot) a note takes its place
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
                vols = [e['v'] for e in pg.evaluate('__ylog') if e['ev'] == 'vol']
                R.check(mrow.count() == 0 and pg.locator('.mixn').is_visible() and not vols,
                        f'{who}: müzik kaydırıcısı yerine telefonun ses tuşları notu, YouTube sesine dokunulmuyor')
            pg.close()
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
