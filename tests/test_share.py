"""The "Send" button (Alper, 25 Dec 2026: share a topic with students so they can look at it).

- topic, exercise and theory lesson pages have the button
- with the phone's share sheet (navigator.share) it is handed one English message (Alper, 25 Dec 18:38): the page's English
  title, its link (an exercise: at its level and tempo, as the homework link) and how to put the app on the phone
- without one, a small panel opens: the same message to copy and a WhatsApp link with it"""
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
from common import Report, launch, page, server

STUB = "window.__shared=null;navigator.share=d=>{window.__shared=d;return Promise.resolve()};"
NOSHARE = "try{Object.defineProperty(Navigator.prototype,'share',{value:undefined,configurable:true});delete navigator.share}catch(e){}"


def run():
    R = Report('Gönder düğmesi (konu, egzersiz, ders)')
    with server() as url, sync_playwright() as p:
        b = launch(p); errs = []
        pg = page(b, 'window.__dl2D=1;' + STUB, errors=errs)
        for hsh, title_part in (('#d-ritim-alfabesi', 'Rhythm alphabet'), ('#t-ritim-alfabesi', 'The rhythm alphabet'), ('#e-alfabe-1', 'Letters A–D')):
            pg.goto(url + hsh); btn = pg.locator('button.shb')
            btn.first.wait_for(timeout=15000)
            R.check(btn.count() == 1, f'{hsh}: Gönder düğmesi var')
            btn.click(); pg.wait_for_timeout(300)
            d = pg.evaluate('window.__shared') or {}
            want = hsh + ('--0--60' if hsh.startswith('#e-') else '')
            txt = str(d.get('text', ''))
            ok = (want + '\n') in txt and title_part in txt and title_part in str(d.get('title', '')) and 'Add to Home Screen' in txt and 'url' not in d
            R.check(ok, f'{hsh}: paylaşma menüsüne İngilizce mesaj gider: başlık, link, kurulum ({d})')
        pg.close()
        pg = page(b, 'window.__dl2D=1;' + NOSHARE, errors=errs)
        pg.goto(url + '#d-ritim-alfabesi'); pg.locator('button.shb').wait_for(timeout=15000)
        R.check(pg.evaluate('typeof navigator.share') == 'undefined', 'paylaşma menüsü olmayan tarayıcı')
        pg.locator('button.shb').click(); pg.wait_for_timeout(300)
        pop = pg.locator('.shpop')
        R.check(pop.count() == 1, 'menü yoksa küçük panel açılır')
        val = pop.locator('.hwl').input_value() if pop.count() else ''
        wa = pop.locator('a').get_attribute('href') if pop.count() else ''
        R.check('#d-ritim-alfabesi\n' in val and 'Rhythm alphabet' in val and 'Install app' in val, f'panelde kopyalanacak İngilizce mesaj ({val[:80]}…)')
        R.check(wa.startswith('https://wa.me/?text=') and unquote(wa[len('https://wa.me/?text='):]) == val, 'WhatsApp linkinde aynı mesaj')
        pg.locator('button.shb').click(); pg.wait_for_timeout(200)
        R.check(pg.locator('.shpop').count() == 0, 'ikinci dokunuş paneli kapatır')
        R.check(not errs, 'hata yok' + (' (' + '; '.join(errs[:2]) + ')' if errs else ''))
        b.close()
    return R


if __name__ == '__main__':
    run().show()
