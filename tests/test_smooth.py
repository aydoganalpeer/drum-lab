"""Smooth pictures (Alper 20 Dec 2026: "daha smooth olması lazım, step step gidiyor").

1. On an iPhone the audio clock moves in steps of the audio buffer (10-20 ms; more with AirPods). Here the clock is made to
   move in 21.3 ms steps (1024 samples at 48 kHz). The Moeller figure, drawn from the player's clock every frame, must
   still move on every frame: no frame where it stands still, no frame where it jumps twice as far.
2. The 3D picture's resolution follows the device: frames that cost too much (__dlQ3Cost adds milliseconds) lower it to
   1 pixel to the point instead of dropping frames.
3. The moving lesson figure shows the 3D canvas itself instead of copying it every frame (slow on iPhones): in its box,
   aligned, the same picture; a figure that copies takes the canvas back."""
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
        hid = st and st['w'] <= 1 and st['op'] == '0'
        R.check(st and st['in'] and st['pe'] == 'none' and (hid or st['op'] == '1') and f3['n'] > 5 and '3B çizim' in txt,
                f'3B tuval sayfada (görünmez ya da bir ders figüründe doğrudan: {st}); 3B kareler teşhis sayfasında ({f3["n"]} kare)')
        pg.close()

        # direct 3D: the moving lesson figure shows the WebGL canvas itself under its own (see-through) canvas, no copy;
        # the picture is the same as the copied one; a figure that copies (Moeller, under the exercise) takes it back
        import io
        from PIL import Image, ImageChops
        shots = {}
        for mode in ('direct', 'copy'):
            pg = page(b, "window.__dlKeep3D=1;window.__dlLesT=0.9;" + ("window.__dlNoDirect3=1;" if mode == 'copy' else ''), errors=errs)
            pg.goto(url + '#t-baget-tutusu'); pg.wait_for_selector('.lescv'); pg.wait_for_timeout(9000)
            pg.locator('.les').first.locator('.lesdots button').nth(5).click(); pg.wait_for_timeout(1500)
            d = pg.evaluate("__dlDir3()")
            al = pg.evaluate("(()=>{const c=document.querySelector('canvas.stage3'),v=document.querySelector('.lescv'),a=c.getBoundingClientRect(),b=v.getBoundingClientRect();return {inBox:v.parentNode.contains(c),dx:Math.abs(a.x-b.x)+Math.abs(a.y-b.y),dw:Math.abs(a.width-b.width)+Math.abs(a.height-b.height),clear:v.classList.contains('d3')}})()")
            shots[mode] = Image.open(io.BytesIO(pg.locator('.lescv').first.screenshot())).convert('RGB')
            if mode == 'direct':
                R.check(d['shown'] and d['own'] and al['inBox'] and al['dx'] < 1 and al['dw'] < 1 and al['clear'],
                        f'hareketli ders adımında 3B tuval doğrudan görünüyor, ders kutusunda ve hizalı ({d}, {al})')
                # the Moeller figure under the exercise plays: it copies, so it takes the canvas back; after it the lesson shows it again
                pg.locator('figure.fig button.play').first.click(); pg.wait_for_timeout(1500)
                d2 = pg.evaluate("__dlDir3()")
                pg.locator('figure.fig button.play').first.click(); pg.wait_for_timeout(1500)
                d3 = pg.evaluate("__dlDir3()")
                R.check(not d2['shown'] and d3['shown'], f'Moeller figürü çalarken tuvali geri alıyor ({d2}), durunca ders yine doğrudan gösteriyor ({d3})')
            pg.close()
        # motion blur: with the animation clock moving 1/60 s a frame (a phone at 60 frames a second), the falling and
        # rebounding stick leaves faint copies between its last two positions; none while it stands still at the top
        pg = page(b, "window.__dlKeep3D=1;window.__dlLesT=0;", errors=errs)
        pg.goto(url + '#t-baget-tutusu'); pg.wait_for_selector('.lescv'); pg.wait_for_timeout(9000)
        pg.locator('.les').first.locator('.lesdots button').nth(5).click(); pg.wait_for_timeout(800)
        pg.evaluate("window.__dlLesT=0.30;window.__run=1;(function f(){if(!window.__run)return;window.__dlLesT+=1/60;if(window.__dlLesT>1.1)window.__dlLesT=0.30;requestAnimationFrame(f)})()")
        seen = max(pg.evaluate('__dlBlur()') or 0 for _ in range(40) if pg.wait_for_timeout(25) is None)
        pg.evaluate("window.__run=0;window.__dlLesT=0.1"); pg.wait_for_timeout(600)
        still = pg.evaluate('__dlBlur()')
        R.check(seen >= 6 and still == 0, f'hızlı bagette hareket bulanıklığı var ({seen} kopya), dururken yok ({still})')
        pg.close()
        a, c = shots['direct'], shots['copy']
        diff = ImageChops.difference(a.resize(c.size), c).convert('L')
        mean = sum(i * n for i, n in enumerate(diff.histogram())) / (c.size[0] * c.size[1])
        R.check(a.size == c.size and mean < 6, f'doğrudan gösterilen resim kopyalananla aynı (ortalama fark {mean:.1f}/255)')
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
