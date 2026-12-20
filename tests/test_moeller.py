"""Moeller topic and play-along figure (spec 5, Alper 15 Dec 2026).

- the topic comes right after Başlangıç in Teknik ve rudimentler (Alper 15 Dec: grip and a clean stroke first) and links
  back to it, with the patience box, the video in the student's language (media/moeller-tr.mp4)
  and its 6 chapter buttons, and the steps in Alper's order: Down–Up (right, left, both), then Down–Tap–Up
- the figure follows the player's clock: its beat runs smoothly at the tempo (no freeze and jump between steps)
- at every note the playing hand's stick tip is on the head (under 0.3 in); between two notes of a hand it is in the air;
  an accent comes from above (the tip is high just before it)
- the front view is mirrored by default
- hi-hat (Alper 15 Dec 2026): after Down–Up on the snare the same eighths on the hi-hat (right hand crossed over), then
  inside a groove (hi-hat right, backbeat left, kick 1 and 3); the topic says why the hi-hat matters; the same contact
  checks with the tip measured from the hi-hat's top cymbal"""
import json, re
from playwright.sync_api import sync_playwright
from common import BY_ID, EX, Report, launch, page, server

BPM = {'moe-du-r': 90, 'moe-dtu-rl': 70, 'moe-hh-r': 90, 'moe-grv': 80}
HOOK = ("window.__dl2D=1;window.__an=[];window.__arm=[];window.__dlAnim=(u,r,l,a)=>{__an.push([u,r,l,performance.now()]);if(a)__arm.push(a.R)};"
        "localStorage.setItem('dp.bpm.moe-du-r','90');localStorage.setItem('dp.bpm.moe-dtu-rl','70');localStorage.setItem('dp.bpm.moe-hh-r','90');localStorage.setItem('dp.bpm.moe-grv','80');")


def notes(ex):
    """per hand ('R'/'L'): [(beat, accent)], and the loop length in beats"""
    l, sub = ex['lines'][0], ex['sub']
    row = lambda k: ''.join(b.get(k, '-' * len(next(iter(b.values())))) for b in l['bars'])
    sn, hh, st = row('SN'), row('HH'), l.get('st')
    out = {'R': [], 'L': []}
    for i in range(len(sn)):
        if st:  # one line with its sticking (snare or hi-hat)
            c = sn[i] if sn[i] in 'xX' else hh[i]
            if c in 'xX': out[st[i]].append((i / sub, c == 'X'))
        else:   # groove: hi-hat right, the backbeat left (a full stroke)
            if hh[i] in 'xX': out['R'].append((i / sub, hh[i] == 'X'))
            if sn[i] in 'xX': out['L'].append((i / sub, True))
    return out, len(sn) / sub


def check_run(R, name, an, ex, arm=None):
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
    # less arm (Alper 20 Dec 2026, "çok fazla koldan"; a teacher's video frame by frame): on the snare the wrist rises at most
    # 3.5 in, the elbow opens at most 25 deg, and the wrist turns the stick more than the elbow moves
    if arm and ex['id'] in ('moe-du-r', 'moe-dtu-rl'):
        import math
        def ang(a, o, b):
            u, v = [a[k] - o[k] for k in range(3)], [b[k] - o[k] for k in range(3)]
            return math.degrees(math.acos(sum(x * y for x, y in zip(u, v)) / math.dist(a, o) / math.dist(b, o)))
        el = [ang(a['S'], a['E'], a['W']) for a in arm]; wr = [ang(a['E'], a['W'], a['tip']) for a in arm]; wy = [a['W'][1] for a in arm]
        de, dw, dy = max(el) - min(el), max(wr) - min(wr), max(wy) - min(wy)
        R.check(dy < 3.5 and de < 25 and dw > de, f'{name}: az kol, çok bilek (bilek {dy:.1f} in kalkıyor, dirsek {de:.0f}°, bilek açısı {dw:.0f}°)')


def run(quick=False):
    R = Report('Moeller ve birlikte çalan figür')
    errs = []
    with server() as url, sync_playwright() as p:
        b = launch(p)
        pg = page(b, 'window.__dl2D=1;', errors=errs)
        pg.goto(url + '#k-rudiment'); pg.wait_for_timeout(1200)
        first = pg.locator('.tops li h2').first.inner_text()
        tops = pg.locator('.tops li h2').all_inner_texts()
        R.check('Başlangıç' in tops[0] and 'Moeller' in tops[1], f'Teknik bölümünde ilk iki konu: {tops[0].splitlines()[0]}, {tops[1].splitlines()[0]}')
        pg.goto(url + '#d-moeller'); pg.wait_for_timeout(1500)
        R.check(pg.locator('.first').count() == 0 and pg.locator('a.tlink[href="#d-baslangic"]').count() == 1, 'Moeller Başlangıç’tan sonra: "Önce bunu bitir" bağlantısı')
        R.check('Günde 5–10 dakika' in pg.locator('.tip').first.inner_text(), 'sabır kutusu')
        R.check('Neden hi-hat?' in pg.locator('.tip').nth(1).inner_text(), 'hi-hat kutusu: neden önemli')
        src = pg.locator('.vidb video').get_attribute('src') or ''
        R.check(src.endswith('media/moeller-tr.mp4'), f'video Türkçe: {src}')
        R.check(pg.locator('.vch button').count() == 6, f'videoda {pg.locator(".vch button").count()} bölüm düğmesi')
        steps = [x for x in pg.locator('.tsteps li').all_inner_texts() if not x.startswith('↓')]  # '↓': the easier topic before it
        want = [BY_ID[s['ex']]['title']['tr'] for s in next(t for t in EX['topics'] if t['id'] == 'moeller')['steps']]
        ids = [s['ex'] for s in next(t for t in EX['topics'] if t['id'] == 'moeller')['steps']]
        R.check(ids == ['moe-du-r', 'moe-du-l', 'moe-du-rl', 'moe-hh-r', 'moe-grv', 'moe-dtu-r', 'moe-dtu-l', 'moe-dtu-rl'] and len(steps) == 8,
                f'adımlar: trampette Down–Up, hi-hat’te, groove içinde, sonra Down–Tap–Up ({len(steps)})')
        pg.close()
        for eid, secs in (('moe-du-r', 7), ('moe-dtu-rl', 8), ('moe-hh-r', 7), ('moe-grv', 8)):
            q = page(b, HOOK, errors=errs)
            q.goto(url + '#e-' + eid); q.wait_for_timeout(1500)
            if eid == 'moe-du-r':
                R.check(q.locator('.moem input').is_checked(), 'ayna görünümü varsayılan')
            q.locator('button.play').first.click(); q.wait_for_timeout(secs * 1000)
            an = q.evaluate('__an'); arm = q.evaluate('__arm'); q.locator('button.play').first.click(); q.close()
            check_run(R, eid, an, BY_ID[eid], arm)
        b.close()
    R.check(not errs, 'sayfa hatası yok' + (': ' + errs[0] if errs else ''))
    return R


if __name__ == '__main__':
    run().show()
