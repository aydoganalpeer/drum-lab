"""Günlük drill (trial, Alper 15 Dec 2026; data: scripts/drills.py, exercises.json `drills`).

- #drill lists every drill
- #drill-N shows its three blocks (clap and count, read on the snare, play a beat); the first one is open, with notes
- a block's time runs only while it plays; when it is up the block stops at the end of its round, a "Sonraki" button
  opens the next block, and the next block starts playing by itself
- after the last block: the done screen, and today counts in "days in a row" (on the list page too)
- the clap and reading cards are on one line (snare); the beat has hi-hat, snare and kick
- the cards change with the date and with "Başka kart"
The run uses a copy of the data with short blocks (3 s) and a fast tempo, so it takes about half a minute."""
import json, re
from playwright.sync_api import sync_playwright
from common import EX, ROOT, Report, launch, page, server

HOOK = "window.__hits=[];window.__dlHit=(k,v,t)=>__hits.push(k);"


def fast_data():
    d = json.loads((ROOT / 'exercises.json').read_text())
    for D in d['drills']:
        for b in D['blocks']:
            b['sec'], b['bpm'] = 3, 160
    return json.dumps(d, ensure_ascii=False)


def card_svg(pg):
    return pg.evaluate("[...document.querySelectorAll('.drb .vf-stavenote')].map(n=>n.getBoundingClientRect().x|0).join()+'/'+[...document.querySelectorAll('.drb .vf-stavenote')].map(n=>n.getBoundingClientRect().y|0).join()")


def run(quick=False):
    R = Report('Günlük drill')
    errs, data = [], fast_data()
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, HOOK, errors=errs)
        pg.route(re.compile(r'.*/exercises\.json(\?.*)?$'), lambda r: r.fulfill(body=data, content_type='application/json'))
        pg.goto(url + '#drill'); pg.wait_for_timeout(1500)
        n = pg.locator('.drl li').count()
        R.check(n == len(EX['drills']), f'liste: {n} drill (verilerde {len(EX["drills"])})')

        pg.goto(url + '#drill-2'); pg.wait_for_timeout(2000)
        chips = pg.locator('.drs button')
        R.check(chips.count() == 3, f'3 adım görünüyor ({chips.count()})')
        R.check(chips.nth(0).get_attribute('aria-pressed') == 'true', 'ilk adım açık')
        notes = pg.locator('.drb .vf-stavenote').count()
        R.check(notes > 0, f'ilk kartta nota var ({notes})')
        t0 = pg.locator('.drtm b').inner_text(); pg.wait_for_timeout(1200)
        R.check(pg.locator('.drtm b').inner_text() == t0, f'çalmazken süre durur ({t0})')

        keys = []
        for i in range(3):
            if i == 0:
                pg.locator('button.play').first.click()
            pg.wait_for_timeout(2200)
            R.check(pg.evaluate('__hits.length') > 0, f'{i + 1}. adım çalıyor')
            try:
                done = '.drdone' if i == 2 else '.drnx'
                pg.wait_for_selector(done, timeout=30000)
                ok = True
            except Exception:
                ok = False
            R.check(ok, f'{i + 1}. adım: süre dolunca tur sonunda bitti')
            if not ok: break
            pg.wait_for_timeout(600)
            keys.append(set(pg.evaluate('__hits')))
            n0 = pg.evaluate('__hits.length'); pg.wait_for_timeout(800)
            R.check(pg.evaluate('__hits.length') == n0, f'{i + 1}. adım bitince ses durdu')
            pg.evaluate('__hits.length=0')
            if i < 2:
                R.check(pg.locator('.drs button.dn').count() == i + 1, f'{i + 1}. adım işaretlendi (✓)')
                pg.locator('.drnx').click()
                R.check(chips.nth(i + 1).get_attribute('aria-pressed') == 'true', f'"Sonraki" {i + 2}. adımı açtı')
        if len(keys) == 3:
            R.check(keys[0] == {'SN'} and keys[1] == {'SN'}, f'alkış ve okuma tek satır ({sorted(keys[0])}, {sorted(keys[1])})')
            R.check({'HH', 'SN', 'BD'} <= keys[2], f'ritim: hi-hat, trampet, kick ({sorted(keys[2])})')
            txt = pg.locator('.drdone').inner_text()
            R.check('1 gün üst üste' in txt, 'bitiş ekranı: 1 gün üst üste')
            pg.goto(url + '#drill'); pg.wait_for_timeout(1200)
            R.check('1 gün' in pg.locator('.drtag').inner_text(), 'liste sayfasında gün sayısı')
        pg.close()

        # the cards change with the date and with "Başka kart"
        svgs = []
        for day in ['2026-12-15T12:00:00', '2026-12-16T12:00:00', '2026-12-15T12:00:00']:
            q = page(b, '', errors=errs)
            q.clock.set_fixed_time(day)
            q.goto(url + '#drill-1'); q.wait_for_timeout(1500)
            svgs.append(card_svg(q))
            if len(svgs) == 3:
                q.get_by_role('button', name=re.compile('Başka kart')).click(); q.wait_for_timeout(800)
                svgs.append(card_svg(q))
            q.close()
        R.check(svgs[0] == svgs[2], 'aynı gün aynı kart')
        R.check(svgs[0] != svgs[1], 'ertesi gün başka kart')
        R.check(svgs[2] != svgs[3], '"Başka kart" yeni kart getirir')
        b.close()
    R.check(not errs, 'sayfa hatası yok' + (': ' + errs[0] if errs else ''))
    return R


if __name__ == '__main__':
    run().show()
