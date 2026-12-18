"""The 3D drummer (Alper 15 Dec 2026: "animations that look like a real person"): js/hum.js and media/drummer.txt.

Chromium with its software WebGL: the Moeller figure loads the 3D drummer, draws it, and while it plays every frame
puts each wrist on its target and the hand's fulcrum on its stick, the hand turning about the wrist with the stick's tip
where the 2D figure has it; the "3B insan" switch goes back
to the 2D figure. The lesson figures (posture, pedals) draw the same drummer with the full kit: feet on their ankles. (WebKit, iPhone: the same code; the 2D figure stays where WebGL is missing.)"""
from playwright.sync_api import sync_playwright
from common import ENGINE, Report, page, server

HOOK = "window.__dlKeep3D=1;window.__fit=[];window.__dlHum=(u,f)=>{if(u!=null)__fit.push(f)};window.__les3=[];window.__dlLes3=f=>__les3.push(f);"


def run():
    R = Report('3B davulcu (gerçek insan figürü)')
    if ENGINE != 'chromium':
        R.check(True, 'sadece Chromium (yazılım WebGL ile)'); return R
    errs = []
    with server() as url, sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = page(b, HOOK, errors=errs, scale=1)
        for ex in ('moe-du-r', 'moe-grv'):
            pg.goto(url + '#e-' + ex); pg.wait_for_selector('.moe.is3d', timeout=30000); pg.wait_for_timeout(500)
            img = pg.locator('.moe').first.screenshot()
            from PIL import Image; import io
            im = Image.open(io.BytesIO(img)).convert('L'); hist = im.histogram(); lit = sum(hist[90:]) / sum(hist)
            R.check(lit > .05, f'{ex}: 3B davulcu çizildi ({lit:.0%} aydınlık)')
            pg.evaluate('__fit.length=0'); pg.locator('.moec button').nth(1).click(); pg.wait_for_timeout(9000); pg.locator('.moec button').nth(1).click()  # 9 s: the software renderer gives ~8 frames a second while the other tests run
            fit = pg.evaluate('__fit')
            reach = max(max(f['R']['reach'], f['L']['reach']) for f in fit) if fit else 99
            stick = max(max(f['R']['stick'], f['L']['stick']) for f in fit) if fit else 99
            R.check(len(fit) > 60 and reach < .3, f'{ex}: bilek hedefinde (en çok {reach:.2f} in, {len(fit)} kare)')
            R.check(stick < .2, f'{ex}: baget elde (elin dayanak noktası bagette, en çok {stick:.2f} in)')
            # the hand turns about the wrist; the stick's tip still where the 2D figure has it (strokes land as before)
            tip = max(max(f['R'].get('tip', 0), f['L'].get('tip', 0)) for f in fit) if fit else 99
            R.check(tip < .3, f'{ex}: el bilekten döner, bagetin ucu 2B figürdeki yerde (en çok {tip:.2f} in)')
        # lessons: the same drummer, the whole kit, the feet on the pedals
        from PIL import Image; import io
        for les, k, what in (('oturus', 0, 'oturuş'), ('oturus', 9, 'tam set'), ('bas-davul-teknigi', 2, 'kick vuruşu'), ('bas-davul-teknigi', 7, 'hi-hat ayağı')):
            pg.goto(url + '#t-' + les); pg.wait_for_selector('.lescv'); pg.wait_for_timeout(300)
            if k: pg.evaluate('__les3.length=0'); pg.locator('.lesdots button').nth(k).click()
            pg.wait_for_timeout(2500)
            fits = pg.evaluate('__les3')
            im = Image.open(io.BytesIO(pg.locator('.lescv').first.screenshot())).convert('L'); hist = im.histogram(); lit = sum(hist[90:]) / sum(hist)
            feet = max(max(x for x in f['feet'] if x is not None) for f in fits) if fits else 99
            R.check(len(fits) > 0 and lit > .04, f'ders {what}: 3B çizildi ({lit:.0%} aydınlık, {len(fits)} kare)')
            R.check(feet < .4, f'ders {what}: ayaklar yerinde (bilek en çok {feet:.2f} in)')
        pg.goto(url + '#e-moe-grv'); pg.wait_for_selector('.moe.is3d', timeout=30000)
        pg.locator('.moem3 input').uncheck(); pg.wait_for_timeout(300)
        R.check(pg.locator('.moe.is3d').count() == 0, '"3B insan" kapatınca 2B figür')
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
