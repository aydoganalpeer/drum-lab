"""Sync check, 23 Dec 2026 (Alper: "hepsini yap"). Every full song's album audio was recorded in the app's browser on
Alper's Mac (in-page capture, one tab at a time, each take calibrated from the first sample after a seek to 60 s), and
each bar of the map was compared with the sheet's kick and snare onsets (scripts/ unchanged by the check itself).
Most songs read -6...+3 ms in 8-bar windows (Scar Tissue, measured twice: -1 ms on average); these maps were off:
  Billie Jean (full, and its first-song loop) -45 ms, Clint Eastwood -31, Like a Stone -28, Roxanne -27, Faded -16
  (the map later than the record: the app's drums came that much after the record's), and Livin' on a Prayer from
  bar ~84 on -27...-39 ms (smaller wobbles before).
This script moves them onto the same footing as the rest (-1 ms): SHIFT adds a constant to every time of the map,
CURVE a smoothed per-bar correction (Livin'). It changes the yt.map of each exercise that uses that map (the full song
and its clips; the kids' Billie Jean has its own older map and is left alone) and the files the song scripts read, so
a rerun of a song script keeps the fix. Each map's first time is checked before it is changed, so running it twice
changes nothing. Run from the repo root: python3 scripts/sync_fix.py (report), --write (apply)."""
import json, re, sys

W = '--write' in sys.argv
d = json.load(open('exercises.json'))
E = {e['id']: e for e in d['exercises']}

# song: (seconds to add, exercises with this map, expected first map time of the first exercise)
SHIFT = {
  'billie-jean-full': (-0.045, ['billie-jean-full', 'bj-beat-a'], 0.218),
  'clint-eastwood': (-0.031, ['clint-eastwood'], -0.403),
  'like-a-stone': (-0.028, ['like-a-stone'], 0.22),
  'roxanne': (-0.027, ['roxanne', 'roxanne-verse'], -0.51),
  'faded': (-0.016, ['faded'], 0.235),
}
# Livin' on a Prayer: per bar of the full map, ms (median of 9 bars of the measured deviation, then a 5-bar mean), +1 ms
LIVIN_MS = [-4, -4, -4, -4, -4, -4, -7, -10, -16, -21, -16, -16, -16, -16, -21, -16, -10, -10, -4, -10, -10, -10, -10, -10,
            -10, -10, -4, -4, -4, -10, -4, -4, 2, 2, 2, -4, -10, -4, -4, -4, -10, -10, -10, -4, 2, 2, 2, 2, 2, 2, 2, 2, 2,
            -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -10, -10, -4, -10, -10, -10, -21, -10, -10, -10, -10, -10, -10, -4, 2,
            2, 2, -4, -4, -10, -10, -39, -39, -39, -39, -39, -39, -39, -39, -27, -27, -27, -27, -27, -27, -27, -27, -27,
            -27, -27, -27, -27, -33, -33, -33, -33, -33, -33, -33, -33, -27, -27, -27, -27, -27, -27]
LIVIN_FIRST = 14.57


def smooth(v, r=2):
    return [sum(v[max(0, i - r):i + r + 1]) / len(v[max(0, i - r):i + r + 1]) for i in range(len(v))]


def moved(m, f):
    return [[b, round(t + f(t), 3)] for b, t in m]


changes = []
for song, (dt, ids, first) in SHIFT.items():
    m0 = E[ids[0]]['yt']['map']
    if first is not None and abs(m0[0][1] - first) > 0.0005:
        print('skip', song, '(first map time', m0[0][1], 'not', first, ': already moved?)'); continue
    for i in ids:
        changes.append((i, moved(E[i]['yt']['map'], lambda t, dt=dt: dt)))
    print(f'{song}: {dt * 1000:+.0f} ms on', ', '.join(ids))

lv = E['livin-on-a-prayer']['yt']['map']
if abs(lv[0][1] - LIVIN_FIRST) > 0.0005:
    print('skip livin (already moved?)')
else:
    c = [x / 1000 + 0.001 for x in smooth([v + 0.0 for v in LIVIN_MS])]
    tt = [t for _, t in lv]

    def corr(t):          # interpolate the per-bar correction over the full map's times
        if t <= tt[0]: return c[0]
        for k in range(1, len(tt)):
            if t <= tt[k]: a = (t - tt[k - 1]) / (tt[k] - tt[k - 1]); return c[k - 1] + a * (c[k] - c[k - 1])
        return c[-1]
    for i in ('livin-on-a-prayer', 'blok-livin-on-a-prayer-31'):
        changes.append((i, moved(E[i]['yt']['map'], corr)))
    print('livin-on-a-prayer: per bar', round(min(c) * 1000), '...', round(max(c) * 1000), 'ms, also blok-livin-on-a-prayer-31')

if W:
    for i, m in changes: E[i]['yt']['map'] = m
    json.dump(d, open('exercises.json', 'w'), ensure_ascii=False, indent=1)
    # files the song scripts read
    bj = json.load(open('scripts/billie_jean_map.json'))          # a list of bar times
    if abs(bj[0] - 0.218) < 0.0005:
        json.dump([round(t - 0.045, 3) for t in bj], open('scripts/billie_jean_map.json', 'w'))
    rx = json.load(open('scripts/roxanne_map.json'))
    if abs(rx[0][1] + 0.51) < 0.0005:
        json.dump([[b, round(t - 0.027, 3)] for b, t in rx], open('scripts/roxanne_map.json', 'w'))
    s = open('scripts/clint_eastwood.py').read()
    s = s.replace('mp = [[0, -0.403], [118, 336.694]]', 'mp = [[0, -0.434], [118, 336.663]]  # sync check 23 Dec: -31 ms;', 1)
    open('scripts/clint_eastwood.py', 'w').write(s)
    s = open('scripts/faded.py').read()
    s = s.replace("MAP = [[i, round(x, 3)] for i, x in enumerate(pts) if i in keep]",
                  "MAP = [[i, round(x - 0.016, 3)] for i, x in enumerate(pts) if i in keep]   # sync check 23 Dec: -16 ms", 1)
    open('scripts/faded.py', 'w').write(s)
    print('written')
