"""Glitch test (spec Kural 1; değişmez 7 ses kaybolmaz, 8 çizim sesi bozmaz, 9 teşhis).

Alper 16 Dec 2026: "senkron tıkır tıkır, glitch olmamalı, ses bazen gelmiyor: bunların olmaması lazım, her zaman".
What can go wrong on a phone is made to happen here, on purpose, and the sound must not notice:
- the 3D drummer drawn on a CPU slowed down 4 times (Chromium; in WebKit at full speed, its drawing is in software here)
- Play pressed the moment a Moeller page opens, while the 3D drummer is still loading: it waits until the stop
- the page stalled for 280 ms every 1.3 s (another app, the YouTube player, a big drawing), in "Sadece davul" and in
  "Şarkıyla" mode (fake YouTube player)
- a sound file that does not come the first two times (a bad moment on the network)
- the audio system stopped by the phone in the middle of a play
Measured: every sound the app starts, how far ahead of its time (late = negative); in "Sadece davul" the hits against
the notation; the play record (#teshis) must say what happened, and must say it when a stall is too long to hide (1.2 s)."""
import re
from playwright.sync_api import sync_playwright
from common import BY_ID, ENGINE, Report, page, server
import test_play

ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required']
BLOCK = "window.__dg=()=>window.__dlDiag?__dlDiag():{cur:null,list:[]};window.__block=(ms,every)=>{window.__blk=setInterval(()=>{const e=performance.now()+ms;while(performance.now()<e);},every)};"


def launch(p):
    return p.webkit.launch() if ENGINE == 'webkit' else p.chromium.launch(args=ARGS)


def heads(r):
    h = [a['h'] * 1000 for a in r['au']]
    return h, [x for x in h if x < 0]


def run():
    R = Report('Takılma: ses hiç kaybolmaz, hiç geç kalmaz (3B, donmalar, yüklenemeyen ses, duran ses sistemi)')
    with server() as url, sync_playwright() as p:
        b = launch(p)

        def open_ex(eid, song=False, cpu=1, extra='', errs=None, wait3d=False):
            pg = page(b, test_play.INIT % ('true' if song else 'false') + BLOCK + extra, cpu=cpu if ENGINE == 'chromium' else 1, errors=errs)
            pg.goto(url + '#e-' + eid)
            if wait3d: pg.wait_for_selector('.moe.is3d', timeout=90000)
            else: pg.wait_for_selector('button.play', timeout=60000)
            return pg

        def measure(pg, secs, block=None, sec=None):
            if sec:
                pg.get_by_role('button', name=re.compile('^' + re.escape(sec) + r'\s*\d')).first.click(); pg.wait_for_timeout(800)
            pg.evaluate('__fr.length=0;__lt.length=0;__au.length=0;__hits.length=0;__snd.length=0;window.__t0=performance.now()')
            pg.locator('button.play').first.click()
            if block: pg.wait_for_timeout(1500); pg.evaluate(f'__block({block[0]},{block[1]})')
            pg.wait_for_timeout(int(secs * 1000))
            r = pg.evaluate('({au:__au,hits:__hits,snd:__snd,is3d:!!document.querySelector(".moe.is3d"),dg:__dg()})')
            pg.evaluate('clearInterval(window.__blk)')
            pg.locator('button.play').first.click(); pg.wait_for_timeout(400)
            r['last'] = pg.evaluate('__dg().list[0]||null')
            return r

        # 1. the 3D drummer on a slow CPU
        errs = []
        pg = open_ex('moe-du-r', cpu=4, extra='window.__dlKeep3D=1;', errs=errs, wait3d=True); pg.wait_for_timeout(2000)
        r = measure(pg, 12)
        h, late = heads(r)
        d = r['last'] or {}
        R.check(r['is3d'] and len(h) > 20 and not late and not d.get('late') and not d.get('miss'),
                f'3B davulcu' + (', işlemci 4 kat yavaş' if ENGINE == 'chromium' else '') + f': {len(h)} ses, geç {len(late)}, kayıtta geç {d.get("late")} kayıp {d.get("miss")}, en az pay {min(h or [0]):.0f} ms, en uzun takılma {d.get("gap")} ms')
        pg.close()

        # 2. Play the moment the page opens: the 3D drummer waits until the stop, the sound is never late
        pg = open_ex('moe-du-r', cpu=4, extra='window.__dlKeep3D=1;', errs=errs)
        r = measure(pg, 8)
        h, late = heads(r)
        try: pg.wait_for_selector('.moe.is3d', timeout=60000); after = True
        except Exception: after = False
        made = pg.evaluate('__dg().made3'); t0, t1 = (r['last'] or {}).get('at0', 0), (r['last'] or {}).get('at1', 0)   # the play itself
        # the stage is made before Play (a fast engine had it ready) or after the stop, never while playing
        R.check(not late and len(h) > 10 and (made is None or made < t0 or made >= t1),
                f'sayfa açılır açılmaz çal: {len(h)} ses, geç {len(late)}; 3B sahnesi çalarken kurulmadı ('
                + ('çalmadan önce hazırdı' if made is not None and made < t0 else 'durunca kuruldu') + f'; kuruldu {made}, çalma {t0}–{t1})')
        R.check(after, 'durunca 3B davulcu geldi')
        pg.close()

        # 3. stalls of 280 ms every 1.3 s, drums only: nothing late, every written hit played
        eid, sec = 'smoke-on-the-water', 'Nakarat 2'
        pg = open_ex(eid, errs=errs); pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1200)
        r = measure(pg, 12, block=(280, 1300), sec=sec)
        h, late = heads(r)
        d = r['last'] or {}
        bpm = pg.evaluate("+(document.querySelector('.bv span')||{}).textContent||0")
        exp, res = test_play.written(eid, sec)
        dur = 60 / bpm / (res // 4)
        t0 = r['hits'][0][2] if r['hits'] else 0
        got = sorted((exp[0][0] + round((t - t0) / dur), k, v) for k, v, t in r['hits'])
        want = sorted(x for x in exp if got and x[0] <= got[-1][0])
        R.check(not late and got == want and len(got) > 30 and not d.get('late'),
                f'280 ms donmalar, sadece davul: {len(h)} ses, geç {len(late)}, {len(got)} vuruş notayla ' + ('aynı' if got == want else 'FARKLI') + f'; ses payı en çok {d.get("look")} s')
        pg.close()

        # 4. the same stalls with the song (fake YouTube player): no drum note skipped, none late
        pg = open_ex(eid, song=True, errs=errs); pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1200)
        r = measure(pg, 12, block=(280, 1300), sec=sec)
        h, late = heads(r)
        d = r['last'] or {}
        R.check(not late and len(r['hits']) > 30 and d.get('miss') == 0 and not d.get('late'),
                f'280 ms donmalar, şarkıyla: {len(r["hits"])} vuruş, geç {len(late)}, atlanan {d.get("miss")}')
        pg.close()

        # 5. the record tells the truth: a 1.2 s stall (longer than any look-ahead) is written down and shown after the stop
        pg = open_ex(eid, errs=errs); pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1200)
        r = measure(pg, 4.5, block=(1200, 3000), sec=sec)
        d = r['last'] or {}
        warn = pg.evaluate("(()=>{const e=document.querySelector('.dgw');return e&&!e.hidden?e.textContent:''})()")
        R.check(bool(d.get('late')) and d.get('ok') is False and 'geç' in warn, f'1,2 s donma kayda geçti ({d.get("late")} geç, {d.get("lateMs")} ms) ve çalardan sonra yazıldı: "{warn[:60]}"')
        pg.goto(url + '#teshis'); pg.wait_for_timeout(600)
        rows = pg.locator('.dg tr').count()
        R.check(rows >= 2 and 'temiz' in pg.locator('.dgs').inner_text(), f'#teshis sayfası: {rows - 1} çalma listeleniyor')
        pg.close()
        pg = open_ex(eid, song=True, errs=errs); pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1200)
        r = measure(pg, 5, block=(1200, 3000), sec=sec)
        d = r['last'] or {}
        R.check(bool(d.get('miss') or d.get('late')), f'şarkıyla 1,2 s donma kayda geçti: atlanan {d.get("miss")}, geç {d.get("late")}')
        pg.close()

        # 6. a sound file that fails twice still plays (and is not counted missing)
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, service_workers='block')
        fails = {'n': 0}
        def flaky(route):
            if fails['n'] < 2: fails['n'] += 1; route.abort()
            else: route.continue_()
        ctx.route('**/sounds/snare.mp3', flaky)
        pg = page(b, test_play.INIT % 'false' + BLOCK, errors=errs, ctx=ctx)
        pg.goto(url + '#e-' + eid); pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(2500)
        r = measure(pg, 5, sec=sec)
        d = r['last'] or {}
        sn = sum(1 for k, v, t in r['hits'] if k == 'SN'); snd = sum(1 for x in r['snd'] if x.startswith('snare'))
        R.check(fails['n'] == 2 and sn > 0 and snd >= sn and not d.get('miss') and not d.get('loadN'),
                f'trampet sesi iki kez gelmedi, üçüncüde geldi ({fails["n"]} hata): {sn} trampet vuruşu, {snd} trampet sesi, kayıp {d.get("miss")}')
        pg.close(); ctx.close()

        # 7. the phone stops the audio in the middle of a play: it comes back, the drums go on, the record says so
        pg = open_ex(eid, errs=errs,
                     extra="window.__ctx=[];(()=>{const A=window.AudioContext||window.webkitAudioContext;const W=function(...a){const c=new A(...a);__ctx.push(c);return c};W.prototype=A.prototype;window.AudioContext=W;window.webkitAudioContext=W})();")
        pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1200)
        pg.evaluate('__snd.length=0'); pg.locator('button.play').first.click(); pg.wait_for_timeout(2000)
        pg.evaluate('__ctx[0].suspend()'); pg.wait_for_timeout(1500)
        n0 = pg.evaluate('__snd.length'); pg.wait_for_timeout(1500); n1 = pg.evaluate('__snd.length')
        st = pg.evaluate('__ctx[0].state'); pg.locator('button.play').first.click(); pg.wait_for_timeout(300)
        d = pg.evaluate('__dg().list[0]||{}')
        R.check(st == 'running' and n1 > n0 and d.get('stops', 0) >= 1, f'ses sistemi durdu: kendiliğinden geri geldi ({st}), davul sürdü ({n1 - n0} ses), kayıtta {d.get("stops")} durma')
        pg.close()

        # 8. Alper's Mac, 19 Dec: one 444 ms stall in a calm play made a late sound (the floor was 0.35 s). Now the floor is
        # 0.5 s (0.6 s with the 3D drummer) and a device that stalled long before starts its plays with more sound ahead;
        # the record says what filled the longest frame (Chromium: Long Animation Frames)
        ONE = "setTimeout(()=>{const e=performance.now()+%d;while(performance.now()<e);},0)"

        def single(pg, ms, secs=7, sec=None):
            if sec:
                pg.get_by_role('button', name=re.compile('^' + re.escape(sec) + r'\s*\d')).first.click(); pg.wait_for_timeout(800)
            pg.evaluate('__au.length=0;__hits.length=0')
            pg.locator('button.play').first.click(); pg.wait_for_timeout(4000)
            look = pg.evaluate('__dg().look'); pg.evaluate(ONE % ms); pg.wait_for_timeout(int(secs * 1000) - 4000)
            r = pg.evaluate('({au:__au})'); pg.locator('button.play').first.click(); pg.wait_for_timeout(400)
            return heads(r), look, pg.evaluate('__dg()')

        pg = open_ex(eid, errs=errs); pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1200)
        (h, late), look, g = single(pg, 450, sec=sec); d = g['list'][0] if g['list'] else {}
        R.check(len(h) > 20 and not late and not d.get('late') and look >= .5,
                f'sakin çalmada tek 450 ms donma (Alper’in Mac’i): {len(h)} ses, geç {len(late)}, ses payı {look} s, takılma {d.get("gap")} ms')
        why = d.get('why') or {}
        if ENGINE == 'chromium':
            R.check(why.get('ms', 0) >= 400 and why.get('fms', 0) >= 400,
                    f'kayıt en uzun kareyi yazdı: {why.get("ms")} ms, en uzun iş {why.get("fn")} {why.get("fms")} ms ({why.get("src")})')
        pg.close()
        pg = open_ex(eid, errs=errs, extra="localStorage.setItem('dp.lkHist','[600]');"); pg.wait_for_selector('.sheet svg', timeout=60000); pg.wait_for_timeout(1200)
        (h, late), look, g = single(pg, 800, sec=sec); d = g['list'][0] if g['list'] else {}
        R.check(len(h) > 20 and not late and not d.get('late') and look >= .85 and g.get('floor', 0) >= .85,
                f'daha önce 600 ms takılan cihaz: payı {look} s ile başladı, tek 800 ms donmada geç {len(late)}')
        pg.close()
        pg = open_ex('moe-grv', extra='window.__dlKeep3D=1;', errs=errs, wait3d=True); pg.wait_for_timeout(1500)
        pg.locator('button.play').first.click(); pg.wait_for_timeout(3000)
        look = pg.evaluate('__dg().look'); is3d = pg.evaluate('!!document.querySelector(".moe.is3d")')
        pg.locator('button.play').first.click(); pg.wait_for_timeout(400)
        R.check(is3d and look >= .6, f'3B davulcu çizilirken ses payı {look} s (en az 0,6)')
        pg.close()

        if errs: R.check(False, f'sayfa hatası {errs[:2]}')
        b.close()
    return R


if __name__ == '__main__':
    run().show()
