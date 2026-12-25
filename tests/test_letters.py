"""Letter cards of the rhythm alphabet (Alper, 25 Dec 2026: "notalarla göstermek yerine DVD'de anlattığı gibi").

- an exercise with `letters` opens as letter cards: one card per beat, its letter worked out from the notes
  (A ●--- … P ----, triplets Q ●-- … X ---; `mode` acc = the accents, ghost = the ghost notes, else every note)
- "Nota" shows the same exercise as notation (no cards), "Harfler" brings the cards back, and the choice is kept
- while it plays, the dot being played lights up (no late or lost notes)"""
from playwright.sync_api import sync_playwright
from common import BY_ID, Report, launch, page, server

L4 = {'1000': 'A', '0100': 'B', '0010': 'C', '0001': 'D', '1100': 'E', '0110': 'F', '0011': 'G', '1001': 'H',
      '1010': 'I', '0101': 'J', '1110': 'K', '0111': 'L', '1011': 'M', '1101': 'N', '1111': 'O', '0000': 'P'}
L3 = {'100': 'Q', '010': 'R', '001': 'S', '110': 'T', '011': 'U', '101': 'V', '111': 'W', '000': 'X'}


def expected(ex):
    sp = ex['letters']; lane = sp.get('lane', 'SN'); mode = sp.get('mode', 'hit'); sub = ex['sub']
    hit = (lambda c: c in 'XDF') if mode == 'acc' else (lambda c: c == 'g') if mode == 'ghost' else (lambda c: c not in '-.ts')
    out = []
    for l in ex['lines']:
        for b in l['bars']:
            s = b.get(lane, '-' * (4 * sub))
            for i in range(0, len(s), sub):
                key = ''.join('1' if hit(c) else '0' for c in s[i:i + sub])
                out.append((L3 if sub == 3 else L4)[key])
    return out


def run():
    R = Report('Harf kartları (ritim alfabesi)')
    ids = [i for i, e in BY_ID.items() if e.get('letters')]
    R.check(len(ids) >= 13, f'{len(ids)} egzersizde harf kartı')
    with server() as url, sync_playwright() as p:
        b = launch(p)
        for i in ids:
            errs = []
            pg = page(b, 'window.__dl2D=1;', errors=errs)
            pg.goto(url + '#e-' + i); pg.wait_for_selector('.abcard', timeout=15000)
            got = pg.eval_on_selector_all('.abname', 'els=>els.map(e=>e.textContent)')
            want = expected(BY_ID[i])
            R.check(got == want, f'{i}: harfler notayla aynı' + ('' if got == want else f' ({got[:8]} ≠ {want[:8]})'))
            R.check(not errs, f'{i}: hata yok' + (' (' + '; '.join(errs[:2]) + ')' if errs else ''))
            pg.close()
        errs = []
        pg = page(b, 'window.__dl2D=1;', errors=errs)
        pg.goto(url + '#e-alfabe-1'); pg.wait_for_selector('.abcard', timeout=15000)
        pg.locator('.abvw button').nth(1).click(); pg.wait_for_timeout(600)
        R.check(pg.locator('.abcard').count() == 0 and pg.locator('.rows svg, .sheet svg').count() > 0, '"Nota": notayla çizilir')
        pg.reload(); pg.wait_for_timeout(2500)
        R.check(pg.locator('.abcard').count() == 0, 'seçim saklanır (yeniden açınca nota)')
        pg.locator('.abvw button').nth(0).click(); pg.wait_for_timeout(600)
        R.check(pg.locator('.abcard').count() == 20, '"Harfler": kartlar geri gelir')
        pg.locator('button.play').first.click()
        lit = []; pg.wait_for_timeout(4000)   # the count-in bar first (60 BPM)
        for _ in range(8):
            pg.wait_for_timeout(700); lit.append(pg.evaluate("[...document.querySelectorAll('.abd')].findIndex(d=>d.classList.contains('on'))"))
        R.check(len({x for x in lit if x >= 0}) >= 4, f'çalarken çalınan nokta yanar ({lit})')
        d = pg.evaluate('window.__dlDiag().cur')
        R.check(d['late'] == 0 and d['miss'] == 0, f"geç ya da kayıp nota yok (geç {d['late']}, kayıp {d['miss']})")
        R.check(not errs, 'hata yok' + (' (' + '; '.join(errs[:2]) + ')' if errs else ''))
        b.close()
    return R


if __name__ == '__main__':
    run().show()
