"""Section and cymbal labels on songs (spec "Bölüm adları ve ride/hi-hat uyarısı", Alper 15 Dec 2026).

- every song section (line) shows its name above its first bar
- where the right hand moves from the hi-hat to the ride (or back), that bar shows "Ride" (or "Hi-hat"); worked out from
  the notes: a bar counts as hi-hat when it has hi-hat notes and no ride notes, as ride when it has ride notes and no
  hi-hat notes; the label goes on the first bar whose cymbal differs from the last bar that had one (not on the first)
- the cymbal it moves to is drawn blue in the first 2 written bars from the change (not counting % bars)
- the labels do not cover the count above the staff
- exercises that are not songs get no such labels"""
from playwright.sync_api import sync_playwright
from common import BY_ID, Report, launch, page, server

SONGS = ['californication', 'roxanne', 'faded']
WORD = {'RD': 'Ride', 'HH': 'Hi-hat'}


def expected(ex):
    """[(line, bar, cue)] in play order, from the notes as written (a bar marked sim repeats the bar before it)"""
    out, last = [], None
    for li, l in enumerate(ex['lines']):
        prev = None
        for bi, b in enumerate(l['bars']):
            if b.get('mr'): prev = None; continue
            if b.get('sim') and prev is not None: b = prev
            prev = b
            hh = any(c not in '-.' for c in b.get('HH', '')); rd = any(c not in '-.' for c in b.get('RD', ''))
            st = 'RD' if rd and not hh else 'HH' if hh and not rd else None
            if st and last and st != last: out.append((li, bi, WORD[st]))
            if st: last = st
    return out


def blue_lines(ex):
    """lines that should hold blue noteheads (same rule as the engine: CUEN = 2 written bars from a change)"""
    out, last, left = set(), None, 0
    for li, l in enumerate(ex['lines']):
        prev = None
        for b in l['bars']:
            if b.get('mr'): prev = None; continue
            sim = bool(b.get('sim')) and prev is not None
            if sim: b2 = prev
            else: b2 = b
            prev = b2
            hh = any(c not in '-.' for c in b2.get('HH', '')); rd = any(c not in '-.' for c in b2.get('RD', ''))
            st = 'RD' if rd and not hh else 'HH' if hh and not rd else None
            cue = bool(st and last and st != last)
            if cue: left = 2
            if st and st != last and not cue: left = 0
            if st and left > 0 and not sim: out.add(li); left -= 1
            if st: last = st
    return out


def run(quick=False):
    R = Report('Bölüm adları ve ride/hi-hat uyarısı')
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, "localStorage.setItem('dp.songMode',JSON.stringify(false));", phone=False, scale=1)
        for eid in SONGS:
            ex = BY_ID[eid]; want = expected(ex)
            pg.goto(url + '#e-' + eid); pg.wait_for_timeout(1500)
            names_ok, got, overlap, blue = True, [], [], set()
            chips = pg.locator('.secs button')
            for li, l in enumerate(ex['lines']):
                chips.nth(li).click(); pg.wait_for_timeout(250)
                r = pg.evaluate("""() => { const el = [...document.querySelectorAll('.line')].find(e => !e.hidden && !e.classList.contains('peek'));
                  if (!el) return null; const rows = [...el.querySelectorAll('.row')];
                  const lab = [...el.querySelectorAll('.blab')].map(s => ({bar: +s.dataset.bar, name: (s.querySelector('b') || {}).textContent || '', cue: (s.querySelector('i') || {}).textContent || '',
                    bottom: s.getBoundingClientRect().bottom, row: rows.indexOf(s.closest('.row'))}));
                  const cnt = rows.map(r => { const c = [...r.querySelectorAll('.cnt')].map(e => e.getBoundingClientRect().top); return c.length ? Math.min(...c) : null; });
                  const blue = el.querySelectorAll('svg [fill="#2f7de1"]').length;
                  return {lab, cnt, blue}; }""")
                if r is None: names_ok = False; continue
                if r['blue']: blue.add(li)
                first = [x for x in r['lab'] if x['bar'] == 0 and x['name']]
                if not first or first[0]['name'] != l['name']['tr']: names_ok = False
                for x in r['lab']:
                    if x['cue']: got.append((li, x['bar'], x['cue']))
                    top = r['cnt'][x['row']] if 0 <= x['row'] < len(r['cnt']) else None
                    if top is not None and x['bottom'] > top + 1: overlap.append((li, x['bar']))
            R.check(names_ok, f'{ex["title"]["tr"]}: her bölümün ilk ölçüsünde bölüm adı ({len(ex["lines"])} bölüm)')
            R.check(got == want, f'{ex["title"]["tr"]}: ride/hi-hat uyarıları notadaki geçişlerde ({len(want)} geçiş'
                    + ('' if got == want else f'; beklenen {want[:6]}, çıkan {got[:6]}') + ')')
            wb = blue_lines(ex)
            R.check(blue == wb, f'{ex["title"]["tr"]}: geçilen zil ilk 2 ölçüde mavi ({len(wb)} bölümde)' + ('' if blue == wb else f'; beklenen {sorted(wb)}, çıkan {sorted(blue)}'))
            R.check(not overlap, f'{ex["title"]["tr"]}: yazılar sayımın üstüne binmiyor' + (f' ({overlap[:4]})' if overlap else ''))
        pg.goto(url + '#e-beat-a'); pg.wait_for_timeout(1200)
        R.check(pg.locator('.blab').count() == 0, 'şarkı olmayan egzersizde bölüm/ride yazısı yok')
        b.close()
    return R
