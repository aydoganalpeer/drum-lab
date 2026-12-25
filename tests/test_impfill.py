"""Improvised fills (Alper, 25 Dec 2026): only bars and beats, the fill every 2 / 4 / 8 bars, 1 beat / 2 beats / 1 bar / 2 bars
long, the metronome goes on and a voice says the bar number at the start of every bar.

- the page draws one row per bar with four beats, no notation; the fill's beats are the last ones of the phrase
- every choice gives the right number of bars and fill beats; 2 bars of fill is not offered in a 2-bar phrase
- playing: the voice says 1, 2, 3 … on every bar's first beat, a bar apart, the beat being played lights up,
  no late or lost notes; the choice is kept after a reload"""
from playwright.sync_api import sync_playwright
from common import Report, launch, page, server

FILL = {'1 vuruş': 1, '2 vuruş': 2, '1 ölçü': 4, '2 ölçü': 8}


def run():
    R = Report('Doğaçlama atak (sadece ölçüler, sesli ölçü sayısı)')
    with server() as url, sync_playwright() as p:
        b = launch(p); errs = []
        pg = page(b, 'window.__dl2D=1;window.__says=[];window.__dlSay=(n,t)=>window.__says.push([n,t]);', errors=errs)
        pg.goto(url + '#e-atak-dogacla'); pg.wait_for_selector('.phc', timeout=15000)
        R.check(pg.locator('.phrow').count() == 4 and pg.locator('.phc.fl').count() == 4, 'ilk açılış: 4 ölçü, atak 4. ölçü')
        R.check(pg.locator('.rows svg').count() == 0, 'nota çizilmez, sadece ölçüler')
        segs = pg.locator('.fctl .seg')
        for n in (2, 4, 8):
            segs.nth(0).get_by_role('button', name=f'{n} ölçü').click(); pg.wait_for_timeout(250)
            for name, f in FILL.items():
                btn = segs.nth(1).get_by_role('button', name=name)
                if n == 2 and f == 8:
                    R.check(btn.is_disabled(), '2 ölçüde bir: 2 ölçülük atak seçilemez'); continue
                btn.click(); pg.wait_for_timeout(200)
                fl = pg.eval_on_selector_all('.phc', 'els=>els.map(e=>e.classList.contains("fl")?1:0)')
                ok = len(fl) == n * 4 and fl == [0] * (n * 4 - f) + [1] * f
                R.check(ok, f'{n} ölçüde bir, atak {name}: {n} ölçü, son {f} vuruş atak' + ('' if ok else f' ({fl})'))
        # play: 4 bars, 1 bar of fill, 80 BPM
        segs.nth(0).get_by_role('button', name='4 ölçü').click(); segs.nth(1).get_by_role('button', name='1 ölçü').click()
        pg.wait_for_timeout(300)
        pg.locator('button.play').first.click()
        lit = []
        for _ in range(14):
            pg.wait_for_timeout(700); lit.append(pg.evaluate("[...document.querySelectorAll('.phc')].findIndex(c=>c.classList.contains('on'))"))
        says = pg.evaluate('window.__says')
        bpm = 80                                   # the exercise's tempo (a fresh page has no saved tempo)
        nums = [s[0] for s in says]
        R.check(len(says) >= 3 and nums == [i % 4 + 1 for i in range(len(nums))], f'ses ölçü numaralarını sırayla söyler ({nums})')
        gaps = [round(says[i + 1][1] - says[i][1], 3) for i in range(len(says) - 1)]
        R.check(all(abs(g - 4 * 60 / bpm) < 0.002 for g in gaps), f'her ölçünün başında, bir ölçü arayla ({gaps}, {bpm} BPM)')
        R.check(len({x for x in lit if x >= 0}) >= 6, f'çalınan vuruş yanar ({lit})')
        d = pg.evaluate('window.__dlDiag().cur')
        R.check(d['late'] == 0 and d['miss'] == 0, f"geç ya da kayıp yok (geç {d['late']}, kayıp {d['miss']})")
        pg.locator('button.play').first.click()
        segs.nth(0).get_by_role('button', name='8 ölçü').click(); segs.nth(1).get_by_role('button', name='2 vuruş').click()
        pg.reload(); pg.wait_for_selector('.phc', timeout=15000)
        R.check(pg.locator('.phrow').count() == 8 and pg.locator('.phc.fl').count() == 2, 'seçim saklanır (8 ölçü, 2 vuruş)')
        R.check(not errs, 'hata yok' + (' (' + '; '.join(errs[:2]) + ')' if errs else ''))
        b.close()
    return R


if __name__ == '__main__':
    run().show()
