"""Smooth pictures (Alper 20 Dec 2026: "daha smooth olması lazım, step step gidiyor").

1. On an iPhone the audio clock moves in steps of the audio buffer (10-20 ms; more with AirPods). Here the clock is made to
   move in 21.3 ms steps (1024 samples at 48 kHz). The Moeller figure, drawn from the player's clock every frame, must
   still move on every frame: no frame where it stands still, no frame where it jumps twice as far.
2. The 3D picture's resolution follows the device: frames that cost too much (__dlQ3Cost adds milliseconds) lower it to
   1 pixel to the point instead of dropping frames."""
from playwright.sync_api import sync_playwright
from common import Report, launch, page, server

QUANT = ("(()=>{const P=(window.BaseAudioContext||window.AudioContext).prototype,d=Object.getOwnPropertyDescriptor(P,'currentTime');"
         "Object.defineProperty(P,'currentTime',{configurable:true,get(){const t=d.get.call(this);return Math.floor(t/.0213)*.0213}})})();")
HOOK = "window.__dl2D=1;window.__fr=[];window.__dlAnim=(u)=>__fr.push([u,performance.now()]);"


def run():
    R = Report('Akıcı çizim: adım adım değil')
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, QUANT + HOOK, errors=errs, scale=1)
        pg.goto(url + '#e-moe-du-r'); pg.wait_for_selector('.moecv'); pg.wait_for_timeout(800)
        pg.locator('button.play').first.click(); pg.wait_for_timeout(5000)
        fr = pg.evaluate('__fr'); pg.locator('button.play').first.click()
        fr = [f for f in fr if f[0] is not None][30:]   # after the count, steady
        steps = []
        for (u0, p0), (u1, p1) in zip(fr, fr[1:]):
            if u1 < u0 or p1 - p0 > 40: continue   # a loop back to the start, or a slow frame of the machine
            steps.append((u1 - u0) / (p1 - p0))
        steps.sort()
        med = steps[len(steps) // 2] if steps else 0
        still = sum(1 for x in steps if x < .2 * med)
        jump = sum(1 for x in steps if x > 1.8 * med)
        R.check(len(steps) > 100 and still == 0 and jump <= len(steps) * .02,
                f'ses saati 21 ms adımlarla giderken Moeller figürü her karede ilerliyor: {len(steps)} kare, duran {still}, iki kat atlayan {jump}')
        pg.close()

        pg = page(b, "window.__dlKeep3D=1;window.__dlQ3Cost=25;", errors=errs)
        pg.goto(url + '#t-baget-tutusu'); pg.wait_for_selector('.lescv'); pg.wait_for_timeout(9000)
        q0 = pg.evaluate('__dlQ3()')
        pg.locator('.les').first.locator('.lesdots button').nth(5).click()
        pg.wait_for_function("()=>__dlQ3().q<=1", timeout=40000)
        q1 = pg.evaluate('__dlQ3()')
        R.check(q0['max'] >= 2 and q1['q'] == 1, f'pahalı karelerde 3B çözünürlük kendiliğinden düşüyor: {q0["q"]} → {q1["q"]} (kare {q1["e"]} ms)')
        # the stage's canvas is in the page (iOS 17+: drawImage from a WebGL canvas outside the document is very slow,
        # WebKit bug 266181), out of sight; and the 3D frames are on #teshis
        st = pg.evaluate("(()=>{const c=document.querySelector('canvas.stage3');if(!c)return null;const r=c.getBoundingClientRect(),cs=getComputedStyle(c);return {in:document.contains(c),w:r.width,op:cs.opacity,pe:cs.pointerEvents}})()")
        f3 = pg.evaluate('__dlF3()')
        pg.goto(url + '#teshis'); pg.wait_for_timeout(500)
        txt = pg.locator('main, body').first.inner_text()
        R.check(st and st['in'] and st['w'] <= 1 and st['op'] == '0' and st['pe'] == 'none' and f3['n'] > 5 and '3B çizim' in txt,
                f'3B tuval sayfada ve görünmez ({st}); 3B kareler teşhis sayfasında ({f3["n"]} kare)')
        pg.close()
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
