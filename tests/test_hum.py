"""The 3D drummer (Alper 15 Dec 2026: "animations that look like a real person"): js/hum.js and media/drummer.glb.

Chromium with its software WebGL: the Moeller figure loads the 3D drummer, draws it, and while it plays every frame
puts each wrist on its target and the index finger's middle joint against its stick; the "3B insan" switch goes back
to the 2D figure. (WebKit, iPhone: the same code; the 2D figure stays where WebGL is missing.)"""
from playwright.sync_api import sync_playwright
from common import ENGINE, Report, page, server

HOOK = "window.__dlKeep3D=1;window.__fit=[];window.__dlHum=(u,f)=>{if(u!=null)__fit.push(f)};"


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
            R.check(lit > .08, f'{ex}: 3B davulcu çizildi ({lit:.0%} aydınlık)')
            pg.evaluate('__fit.length=0'); pg.locator('.moec button').nth(1).click(); pg.wait_for_timeout(6000); pg.locator('.moec button').nth(1).click()
            fit = pg.evaluate('__fit')
            reach = max(max(f['R']['reach'], f['L']['reach']) for f in fit) if fit else 99
            stick = max(max(f['R']['stick'], f['L']['stick']) for f in fit) if fit else 99
            R.check(len(fit) > 60 and reach < .3, f'{ex}: bilek hedefinde (en çok {reach:.2f} in, {len(fit)} kare)')
            R.check(stick < 1.3, f'{ex}: baget elde (başparmakla işaret parmağının arası bagete en çok {stick:.2f} in)')
        pg.locator('.moem3 input').uncheck(); pg.wait_for_timeout(300)
        R.check(pg.locator('.moe.is3d').count() == 0, '"3B insan" kapatınca 2B figür')
        b.close()
    R.check(not errs, f'sayfa hatası yok {errs[:2]}')
    return R


if __name__ == '__main__':
    run().show()
