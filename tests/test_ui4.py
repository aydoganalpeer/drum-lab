"""The new look (ui4, 17 Dec 2026; Alper: "daha anlaşılır, düzenli, profesyonel"; default for everyone since 13:10).

- it is the default; #tasarim-kapat (Settings: "Eski görünüme dön") turns the old look on for this device, #tasarim back
- one slim top bar; four places (Ana sayfa, Şarkılar, Kütüphane, Rehber): a tab bar at the bottom of a phone,
  links in the top bar on a computer; the right one is marked on every page; no tab bar on an exercise page
- the home page: "Kaldığın yerden" with the first line of that exercise's notation, and where to start;
  no first-songs list and no learning-path steps on it (Alper is rewriting those)
- Settings: section (Minik / Çocuk / Genç), language, install, diagnostics, back to the old look
- an exercise still plays in the new look (the same player and the same notes)"""
from playwright.sync_api import sync_playwright
from common import Report, launch, page, server

INIT = "localStorage.setItem('dp.lang',JSON.stringify('tr'));localStorage.setItem('dp.last',JSON.stringify('kick-pop'));" \
       "localStorage.setItem('dp.opts',JSON.stringify({sDrums:true,drums:true,count:false}));" \
       "window.__hits=[];window.__dlHit=(k)=>__hits.push(k);"


def run(quick=False):
    R = Report('Yeni görünüm (#tasarim)')
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, INIT, errors=errs)
        pg.goto(url + '#'); pg.wait_for_timeout(1200)
        R.check(pg.evaluate("document.body.classList.contains('ui4')"), 'varsayılan: yeni görünüm')
        pg.goto(url + '#tasarim-kapat'); pg.wait_for_timeout(1200)
        R.check(not pg.evaluate("document.body.classList.contains('ui4')"), '#tasarim-kapat eski görünümü açar')
        # the old look has a way back (Alper 20 Dec 2026 switched to it by accident and found none)
        nv = pg.locator('#newV')
        R.check(nv.is_visible() and 'Yeni görünüm' in nv.inner_text(), f'eski görünümde "Yeni görünüm" düğmesi var ({nv.inner_text() if nv.count() else None})')
        nv.click(); pg.wait_for_timeout(1500)
        R.check(pg.evaluate("document.body.classList.contains('ui4')") and not pg.locator('#newV').is_visible(), 'düğme yeni görünüme döndürüyor')
        pg.goto(url + '#tasarim-kapat'); pg.wait_for_timeout(1200)
        R.check(not pg.locator('#tabs4').is_visible(), 'eski görünümde sekme yok')

        pg.goto(url + '#tasarim'); pg.wait_for_timeout(1500)
        R.check(pg.evaluate("document.body.classList.contains('ui4')"), '#tasarim yeni görünümü açar')
        R.check(pg.evaluate('location.hash') == '', '#tasarim ana sayfaya döner')
        tabs = pg.locator('#tabs4 a')
        R.check(tabs.count() == 4 and pg.locator('#tabs4').is_visible(), f'telefonda 4 sekme görünüyor ({tabs.count()})')
        box = pg.locator('#tabs4').bounding_box()
        R.check(box and box['y'] > 600, 'sekmeler ekranın altında')
        R.check(pg.locator('#tabs4 a[aria-current=page]').get_attribute('data-t') == 'home', 'ana sayfa işaretli')
        top = pg.locator('header.top').bounding_box()
        R.check(top and top['height'] < 80, f'üst çubuk tek satır ({top and int(top["height"])} px)')
        R.check(pg.locator('.r4').count() == 1, '"Kaldığın yerden" var')
        R.check(pg.locator('.r4s .vf-stavenote').count() > 0, 'orada son egzersizin notası çizili')
        R.check(pg.locator('.u2first, .u2fs').count() == 0, 'ana sayfada ilk şarkılar listesi yok')
        R.check(pg.locator('.rows4 a[href="#d-baslangic"]').count() == 1, '"Davula yeni başlıyorum" var')

        for h, t in (('k-sarki', 'songs'), ('kutuphane', 'lib'), ('rehber', 'guide'), ('d-moeller', 'lib')):
            pg.goto(url + '#' + h); pg.wait_for_timeout(900)
            cur = pg.locator('#tabs4 a[aria-current=page]')
            R.check(cur.count() == 1 and cur.get_attribute('data-t') == t, f'#{h}: "{t}" sekmesi işaretli')

        pg.locator('#setB').click(); pg.wait_for_timeout(400)
        R.check(pg.locator('#set4').is_visible(), 'Ayarlar açılıyor')
        R.check(pg.locator('#set4 .opts4 a').count() == 3 and pg.locator('#set4 .opts4 button').count() == 3, 'bölüm ve dil seçenekleri')
        pg.locator('#set4 .opts4 button', has_text='English').click(); pg.wait_for_timeout(700)
        R.check(pg.evaluate('document.documentElement.lang') == 'en' and 'Songs' in pg.locator('#tabs4').inner_text(), 'dil Ayarlar\'dan değişiyor')
        pg.locator('#set4 .opts4 button', has_text='Türkçe').click(); pg.wait_for_timeout(500)
        pg.keyboard.press('Escape')

        pg.goto(url + '#e-kick-pop'); pg.wait_for_timeout(2000)
        R.check(not pg.locator('#tabs4').is_visible(), 'egzersiz sayfasında sekme çubuğu yok')
        pg.locator('.seg button', has_text='Sadece davul').click(); pg.wait_for_timeout(300)
        pg.locator('button.play').first.click(); pg.wait_for_timeout(2500)
        n = pg.evaluate('__hits.length')
        R.check(n > 4, f'yeni görünümde egzersiz çalıyor ({n} vuruş)')
        pg.locator('button.play').first.click()

        pg.goto(url + '#tasarim-kapat'); pg.wait_for_timeout(1200)
        R.check(not pg.evaluate("document.body.classList.contains('ui4')") and not pg.locator('#tabs4').is_visible(), '#tasarim-kapat eski görünüme döner')
        pg.close()

        cx = b.new_context(viewport={'width': 1280, 'height': 800})
        pd = page(b, INIT + "localStorage.setItem('dp.ui4','true');", ctx=cx, phone=False)
        pd.goto(url + '#kutuphane'); pd.wait_for_timeout(1200)
        tb = pd.locator('#tabs4').bounding_box()
        R.check(tb and tb['y'] < 60, 'bilgisayarda sekmeler üst çubukta')
        pd.close(); cx.close()
        b.close()
    R.check(not errs, 'sayfa hatası yok' + (': ' + '; '.join(errs[:3]) if errs else ''))
    return R
