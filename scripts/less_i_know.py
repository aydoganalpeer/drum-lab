"""The Less I Know the Better (Tame Impala): full song from the chart screenshots Alper sent (14 Dec 2026; the chart's
source and transcriber are not named on the site). 105 bars, eighth grid, in play order. The chart's first bar (a
whole rest) is left out: the record starts with the drums.
Grooves: eighths on the hi-hat all through; the kick and snare in quarters. A: kick 1 and 3, snare 2 and 4 (the basic
beat). B: kick 1, 3 and 4, snare 2. C: kick 1, snare 2, 3 and 4. D: snare on all four. H: kick 1, snare 4. K: kick 1
and 2, snare 3 and 4. The last bar: crash and kick on 1, held.
Form (the chart's labels; the verse label sits one bar later than the chart's own line break): intro 12, verse 1 20,
chorus 1 20, verse 2 16, chorus 2 8, bridge 16, outro 13. Checked against the sung lines (lrclib, times only): verse 1,
verse 2, chorus 2 and the outro start where this form puts them, at ~116 BPM.
Sync: tameimpalaVEVO "(Audio)" 2SUwOgmvzK4 (official audio). Measured 15 Dec (Alper: "senkron sorunlu") in the app's
browser on his Mac (in-page capture, calibration bias ~0): beats tracked through the record (~117 BPM, 0.51 s a beat),
one map point a bar in scripts/less_i_know_map.json. The kick/snare profile fits the chart on the beat (kick 1 and 3,
snare 2 and 4), which leaves two places for the bar line. 15 Dec morning the bar was put at the first sound (0.84 s);
Alper (iPhone screen recording, then "2 beat kayık, ölçü yanlış") heard the bars 2 beats off; moved by 2 beats. Then
(second recording): "the 1s are right, but the notes are one bar early". So bar 0 is the kick at 1.865 s: the record's
first 1.2 s (from 0.66 s) is a pickup before the chart's first bar. The sung lines now start one bar before the verse
and chorus bars of this form (11.1, 31.3, 51.3, 67.4, 91.8): the drums change one bar after the singing comes in. The
14 Dec line (bar 0 at 0 s, 2.069 s a bar) was 1.9 s early at the start.
Run from the repo root: python3 scripts/less_i_know.py   (safe to run twice), then musescore.py apply, levels6.py and
easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]


def row(pos, n=8, ch='x'):
    s = ['-'] * n
    for p in pos: s[p] = ch
    return ''.join(s)


def bar(**kw):
    return {k.upper(): row(v) for k, v in kw.items() if v}


HH = tuple(range(8))
A = bar(hh=HH, bd=(0, 4), sn=(2, 6))
B = bar(hh=HH, bd=(0, 4, 6), sn=(2,))
C = bar(hh=HH, bd=(0,), sn=(2, 4, 6))
D = bar(hh=HH, sn=(0, 2, 4, 6))
H = bar(hh=HH, bd=(0,), sn=(6,))
K = bar(hh=HH, bd=(0, 2), sn=(4, 6))
F = bar(cr=(0,), bd=(0,))


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', [A] * 3 + [D] + [A] * 7 + [B]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [A] * 7 + [C] + [A] * 7 + [C] + [A, A, D, H]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [A] * 7 + [C] + [A] * 7 + [B] + [A] * 3 + [B]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [A] * 7 + [C] + [A] * 5 + [C, D, H]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [A] * 7 + [K]),
  L('Köprü', 'Brug', 'Bridge', [A] * 15 + [B]),
  L('Çıkış', 'Outro', 'Outro', ([A] * 3 + [B]) * 3 + [F]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 105, n
M = json.load(open('scripts/less_i_know_map.json'))   # measured 15 Dec, one point a bar (see the docstring)
assert len(M) == n + 1, len(M)
ex = {
  "id": "less-i-know", "cat": "sarki", "artist": "Tame Impala", "genre": "rock", "song": True, "start": 0,
  "level": 1, "ts": "4/4", "sub": 2, "bpm": 90, "goal": 116, "songBpm": 116,
  "title": T("The Less I Know the Better", "The Less I Know the Better", "The Less I Know the Better"),
  "tip": T(
    "Şarkı baştan sona hi-hat'te sekizlik; kick ve trampet hep vuruşta (çeyrek). Temel ritim: kick 1 ve 3, trampet 2 ve 4. Çeşitleri: 4'te trampet yerine kick, ya da 3'te kick yerine trampet. Bölüm sonlarında dört vuruş da trampet. Şarkı davulla başlar, sayımı dinle.",
    "Het hele nummer achtsten op de hi-hat; kick en snare altijd op de tel (kwarten). Basisritme: kick op 1 en 3, snare op 2 en 4. Varianten: op 4 een kick in plaats van de snare, of op 3 een snare in plaats van de kick. Aan het eind van een deel vier snares. Het nummer begint met de drums: luister naar het aftellen.",
    "Eighths on the hi-hat all the way through; kick and snare always on the beat (quarters). Basic beat: kick on 1 and 3, snare on 2 and 4. Variations: a kick instead of the snare on 4, or a snare instead of the kick on 3. At the end of a section, snare on all four beats. The song starts with the drums: listen to the count-in."),
  "ytq": "Tame Impala The Less I Know the Better",
  "yt": {"id": "2SUwOgmvzK4", "map": M},
  "lines": lines,
}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', M[0], M[-1], f'{240 * n / (M[-1][1] - M[0][1]):.1f} BPM')
