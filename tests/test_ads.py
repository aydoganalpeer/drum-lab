"""YouTube ads (Alper 19 Dec 2026: "YouTube reklamı çıkınca ilk bastığımda şarkı çalmadan önce davul partisi başlamış oluyor.
Senkronize gitsin. Reklam bittikten sonra başlasın her şey.")

The fake player (tests/ytmock.js, mockAd) plays an ad at the first Play, in the two ways a player can show one: "playing"
with the song's time standing still, or a shorter video of its own (its own time, duration and id). In both:
- no drum note is heard while the ad plays; the count (which starts at once, on our clock) stops as soon as the ad is
  known: at once when the player shows another video, after 1 s when the song's time does not move
- after the ad the song starts and the drums are with it (as in test_sync)
- a song whose drums start with the song (count on our clock) counts again after the ad, and lands on time"""
import re
from playwright.sync_api import sync_playwright
from common import BY_ID, Report, launch, page, server
from test_sync import m2t

SPY = ("window.__ctx=[];(()=>{const A=window.AudioContext||window.webkitAudioContext;const W=function(...a){const c=new A(...a);__ctx.push(c);return c};"
       "W.prototype=A.prototype;window.AudioContext=W;window.webkitAudioContext=W})();window.__sh=[];window.__clk=[];"
       "window.__dlHit=(k,v,at,f,lat)=>{const c=__ctx[0];__sh.push([k,f,at,c.currentTime,lat||0,window.__ytTrue?__ytTrue():0,performance.now()])};"
       "const S0=OscillatorNode.prototype.start;OscillatorNode.prototype.start=function(t){const c=this.context;"
       "__clk.push({at:t,now:c.currentTime,p:performance.now()});return S0.apply(this,arguments)};"
       # cutBus fades the bus out (0, time constant 6 ms): what was scheduled before it and comes after it is never heard
       "window.__cut=[];const T0=AudioParam.prototype.setTargetAtTime;AudioParam.prototype.setTargetAtTime=function(v,t,c){"
       "if(v===0&&Math.abs(c-.006)<1e-6)__cut.push({t,p:performance.now()});return T0.apply(this,arguments)};")


def silent(at, p, cuts):
    """scheduled at page time p for ctx time at: cut before it sounded"""
    return any(c['p'] >= p and c['t'] <= at for c in cuts)


def heard_p(at, now, lat, p):
    """page time (ms) when a sound scheduled at ctx time `at` is heard"""
    return p + (at + lat - now) * 1000


def run():
    R = Report('YouTube reklamı: reklam bitmeden davul ve sayım yok, sonra senkron')
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        for kind in ('frozen', 'dur'):
            what = 'reklam "çalıyor" ama şarkının saati duruyor' if kind == 'frozen' else 'reklam kendi saatiyle, kısa bir video'
            # 1. music before the drums (Smoke on the Water, Nakarat 2): the drums wait for the song
            eid = 'smoke-on-the-water'
            pg = page(b, SPY + f"localStorage.setItem('dp.songMode','true');localStorage.setItem('dp.opts',JSON.stringify({{sCin:0,sDrums:true}}));localStorage.setItem('mockAd','{kind}:3000');", errors=errs)
            pg.goto(url + '#e-' + eid); pg.wait_for_selector('.sheet svg'); pg.wait_for_timeout(1200)
            pg.get_by_role('button', name=re.compile(r'^Nakarat 2\s*\d')).first.click(); pg.wait_for_timeout(600)
            pg.locator('button.play').first.click(); pg.wait_for_timeout(9000)
            sh, log, cuts = pg.evaluate('__sh'), pg.evaluate('__ylog'), pg.evaluate('__cut'); pg.locator('button.play').first.click(); pg.close()
            end = next((e['p'] for e in log if e['ev'] == 'adend'), None)
            early = [s for s in sh if (end is None or heard_p(s[2], s[3], s[4], s[6]) < end) and not silent(s[2], s[6], cuts)]
            mp = BY_ID[eid]['yt']['map']
            err = [((s[5] + (s[2] + s[4] - s[3])) - m2t(mp, s[1])) * 1000 for s in sh if end and s[6] > end + 1000]
            worst = max((abs(e) for e in err), default=None)
            R.check(end is not None and not early and len(err) > 10 and worst <= 35,
                    f'{what}, müzikle başlayan bölüm: reklamda {len(early)} davul sesi; sonra {len(err)} ses, en kötü {worst if worst is None else round(worst)} ms (sınır 35)')

            # 2. the drums start with the song (Billie Jean, 1-bar count on our clock): count again after the ad, on time
            eid = 'billie-jean-full'
            pg = page(b, SPY + f"localStorage.setItem('dp.songMode','true');localStorage.setItem('dp.opts',JSON.stringify({{sCin:1,sDrums:true}}));localStorage.setItem('mockAd','{kind}:3000');localStorage.setItem('dp.ytLag','0.18');", errors=errs)
            pg.goto(url + '#e-' + eid); pg.wait_for_selector('.sheet svg'); pg.wait_for_timeout(1200)
            pg.locator('button.play').first.click(); pg.wait_for_timeout(10000)
            sh, clk, log, cuts = pg.evaluate('__sh'), pg.evaluate('__clk'), pg.evaluate('__ylog'), pg.evaluate('__cut'); pg.locator('button.play').first.click(); pg.close()
            end = next((e['p'] for e in log if e['ev'] == 'adend'), None)
            early = [s for s in sh if (end is None or heard_p(s[2], s[3], s[4], s[6]) < end) and not silent(s[2], s[6], cuts)]
            # the count starts at once; an ad is known at once (another video) or after 1 s of the song's time not moving:
            # no count beat may sound after that while the ad plays
            ad_start = next((e['p'] for e in log if e['ev'] == 'state' and e['s'] == 1), None)
            clk_ad = [c for c in clk if end and ad_start and ad_start + 1250 < c['p'] + (c['at'] - c['now']) * 1000 < end and not silent(c['at'], c['p'], cuts)]
            dup = len(sh) - len({(s[0], round(s[1], 4)) for s in sh if s[6] > (end or 0)}) - len([s for s in sh if s[6] <= (end or 0)])
            clk_after = [c for c in clk if end and c['p'] > end]
            mp = BY_ID[eid]['yt']['map']
            err = [((s[5] + (s[2] + s[4] - s[3])) - m2t(mp, s[1])) * 1000 for s in sh if end and s[6] > end + 1500]
            worst = max((abs(e) for e in err), default=None)
            R.check(end is not None and not early and not clk_ad and len(clk_after) >= 4 and len(err) > 10 and worst <= 70 and dup == 0,
                    f'{what}, davulla başlayan şarkı: reklamda {len(early)} davul, {len(clk_ad)} sayım sesi; reklamdan sonra sayım '
                    f'({len(clk_after)} tık) ve {len(err)} davul sesi, en kötü {worst if worst is None else round(worst)} ms (sınır 70), çift nota {dup}')
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
