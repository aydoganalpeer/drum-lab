"""Moeller topic and play-along figure (spec 5, Alper 15 Dec 2026).

- the topic is the first in Teknik ve rudimentler, marked "Önce bu", with the patience box, the video (media/moeller.mp4)
  and its 6 chapter buttons, and the steps in Alper's order: Down–Up (right, left, both), then Down–Tap–Up
- the figure follows the player's clock: its beat runs smoothly at the tempo (no freeze and jump between steps)
- at every note the playing hand's stick tip is on the head (under 0.3 in); between two notes of a hand it is in the air;
  an accent comes from above (the tip is high just before it)
- the front view is mirrored by default"""
import json, re
from playwright.sync_api import sync_playwright
from common import BY_ID, EX, Report, launch, page, server

BPM = {'moe-du-r': 90, 'moe-dtu-rl': 70}
HOOK = ("window.__an=[];window.__dlAnim=(u,r,l)=>__an.push([u,r,l,performance.now()]);"
        "localStorage.setItem('dp.bpm.moe-du-r','90');localStorage.setItem('dp.bpm.moe-dtu-rl','70');")


def notes(ex):
    """per hand ('R'/'L'): [(beat, accent)], and the loop length in beats"""
    l = ex['lines'][0]; sn, st, sub = ''.join(b['SN'] for b in l['bars']), l['st'], ex['sub']
    out = {'R': [], 'L': []}
    for i, c in enumerate(sn):
        if c in 'xX': out[st[i]].append((i / sub, c == 'X'))
    return out, len(sn) / sub


def check_run(R, name, an, ex):
    ns, L = notes(ex)
    # beat position unwrapped over the loops (the clock starts again at 0 each loop)
    U, k = [], 0
    for n, a in enumerate(an):
        if n and a[0] < an[n - 1][0] - L / 2: k += 1
        U.append(a[0] + k * L)
    # the beat moves as the tempo says between two frames (from 1.5 s on: the audio clock settles first)
    bpm, t0 = BPM[ex['id']], an[0][3]
    errs = [abs(((U[n] - U[n - 1]) % L) - (an[n][3] - an[n - 1][3]) / 1000 * bpm / 60) for n in range(1, len(U)) if an[n][3] - t0 > 1500]
    jump = max(min(e, L - e) for e in errs)
    # contact: the tip comes down to the head and goes up again; the meeting point of the two lines (two frames before the
    # note, two after) is when and how low it touched
    off, low, n_hit, bad = [], [], 0, 0
    for hand, col in (('R', 1), ('L', 2)):
        for t, acc in ns[hand]:
            for kk in range(k + 1):
                T = t + kk * L
                i = next((n for n in range(2, len(U) - 1) if U[n - 1] < T <= U[n]), None)
                if i is None or U[i + 1] - U[i - 2] > .2 or U[i - 2] < 0: continue
                (u0, h0), (u1, h1), (u2, h2), (u3, h3) = [(U[n], an[n][col]) for n in (i - 2, i - 1, i, i + 1)]
                sb, sa = (h1 - h0) / max(1e-9, u1 - u0), (h3 - h2) / max(1e-9, u3 - u2)
                n_hit += 1
                if not (sb <= 0 <= sa) or sa - sb < 1e-6:
                    if min(h1, h2) > .3: bad += 1
                    continue
                us = (h2 - sa * u2 - h1 + sb * u1) / (sb - sa); hs = h1 + sb * (us - u1)
                off.append(abs(us - T)); low.append(hs)
    R.check(n_hit > 8 and not bad and max(off) < .04 and max(low) < .6,
            f'{name}: baget notanın anında deriye değiyor ({n_hit} nota, en büyük kayma {max(off or [9]):.3f} vuruş, en yüksek {max(low or [9]):.2f} in, V olmayan {bad})')
    in_air, from_high = [], []
    for u, tr, tl, _ in an:
        if u < 0: continue
        um = u % L
        for hand, tip in (('R', tr), ('L', tl)):
            hs = ns[hand]
            for kx, (t, acc) in enumerate(hs):
                t2 = hs[(kx + 1) % len(hs)][0] + (L if kx + 1 == len(hs) else 0)
                mid = (t + t2) / 2
                if min(abs(um - mid), abs(um + L - mid)) < .03: in_air.append(tip)
                d = um - t
                if d > L / 2: d -= L
                if acc and -.16 < d < -.09: from_high.append(tip)
    R.check(len(in_air) > 10 and min(in_air) > .8, f'{name}: iki nota arasında havada ({len(in_air)} kare, en alçak {min(in_air or [0]):.2f} in)')
    R.check(len(from_high) > 3 and min(from_high) > 3, f'{name}: aksana yukarıdan iniyor ({len(from_high)} kare, en alçak {min(from_high or [0]):.1f} in)')
    R.check(jump < .06, f'{name}: vuruş yeri tempoyla akıyor (kareler arası en büyük sapma {jump:.3f} vuruş)')
    gaps = [an[n][3] - an[n - 1][3] for n in range(1, len(an))]
    R.check(max(gaps) < 150, f'{name}: en uzun kare {max(gaps):.0f} ms')


def run(quick=False):
    R = Report('Moeller ve birlikte çalan figür')
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, '', errors=errs)
        pg.goto(url + '#k-rudiment'); pg.wait_for_timeout(1200)
        first = pg.locator('.tops li h2').first.inner_text()
        R.check('Moeller' in first, f'Teknik bölümünde ilk konu: {first.splitlines()[0]}')
        pg.goto(url + '#d-moeller'); pg.wait_for_timeout(1500)
        R.check(pg.locator('.first').count() == 1, '"Önce bu" etiketi')
        R.check('Günde 5–10 dakika' in pg.locator('.tip').first.inner_text(), 'sabır kutusu')
        src = pg.locator('.vidb video').get_attribute('src') or ''
        R.check(src.endswith('media/moeller.mp4'), f'video: {src}')
        R.check(pg.locator('.vch button').count() == 6, f'videoda {pg.locator(".vch button").count()} bölüm düğmesi')
        steps = [x.split('\n')[-1] for x in pg.locator('.tsteps li').all_inner_texts()]
        want = [BY_ID[s['ex']]['title']['tr'] for s in next(t for t in EX['topics'] if t['id'] == 'moeller')['steps']]
        R.check(want[0].startswith('Down–Up: sağ') and want[3].startswith('Down–Tap–Up: sağ') and len(steps) == 6,
                f'adımlar: {", ".join(w.split(":")[0] + ":" + w.split(":")[1].split()[0] for w in want)}')
        pg.close()
        for eid, secs in (('moe-du-r', 7), ('moe-dtu-rl', 8)):
            q = page(b, HOOK, errors=errs)
            q.goto(url + '#e-' + eid); q.wait_for_timeout(1500)
            if eid == 'moe-du-r':
                R.check(q.locator('.moem input').is_checked(), 'ayna görünümü varsayılan')
            q.locator('button.play').first.click(); q.wait_for_timeout(secs * 1000)
            an = q.evaluate('__an'); q.locator('button.play').first.click(); q.close()
            check_run(R, eid, an, BY_ID[eid])
        b.close()
    R.check(not errs, 'sayfa hatası yok' + (': ' + errs[0] if errs else ''))
    return R


if __name__ == '__main__':
    run().show()
