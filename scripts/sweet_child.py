"""Sweet Child O' Mine (Guns N' Roses): full song from the chart screenshots Alper sent (3 pages, 14 Dec 2026; the
chart's source and transcriber are not named on the site). 146 bars in play order (the chart's repeats and 1st/2nd
endings written out); eighth grid, the intro and the ending lines on the fine grid (sixteenth triplets on the ride in
the intro, quarter-note triplets in the ending).
Verses: eighths on the hi-hat, kick 1, 2&, 3, 4&, snare 2 and 4. Choruses and solos: the ride with crashes on 1 and
2&, kick 1, 2&, 3&. Interlude: the ride bell on the beats, the ride on the &s. Bridge 1: the hi-hat with a cross-stick on
2 and 4. Fills: snare and floor tom together in eighths, flams on the snare.
Not in the app yet, written the nearest way (the MuseScore file is the same):
  - ride bell (interlude, intro): an accented ride note;
  - cross-stick (bridge 1 on 2 and 4, bridge 2 on 2): a snare note; the tip and the line name say so.
Chart as written: the turnaround bars 24, 40 and 48 have the snare on the & of 1 (kept).
Form against the record (sung lines, lrclib, times only): verse 1 (bar 16), chorus 1 (32), verse 2 (48) and chorus 2
(64) fit a straight line at ~125.6 BPM with bar 0 at 15.4 s; the outro's first sung line falls at the start of the
ending (bar 137). The record (5:56) runs ~60 s past the chart's last bar: the chart's ending is shorter than the
record's. The record's intro before bar 0 (~15 s of guitar) is not in the chart.
Sync: Topic audio oMfMUfgjiLg (Guns N' Roses - Topic, album version). NOT MEASURED from the audio: the straight line
above. Measure it (notes.md, method) or have Alper send a screen recording with the click on.
Run from the repo root: python3 scripts/sweet_child.py   (safe to run twice), then musescore.py apply, levels6.py and
easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]


def bar(n=8, **kw):
    """kw: instrument -> positions; a position is a step or (step, code)."""
    out = {}
    for k, v in kw.items():
        s = ['-'] * n
        for p in v:
            if isinstance(p, tuple): s[p[0]] = p[1]
            else: s[p] = 'x'
        out[k.upper()] = ''.join(s)
    return out


def fine(b):
    """an eighth-grid bar on the fine grid (12 steps an eighth)"""
    return {k: ''.join(c + '-' * 11 for c in v) for k, v in b.items()}


ALL, ANDS, BEATS = range(8), (1, 3, 5, 7), (0, 2, 4, 6)
BELL = tuple((p, 'X') for p in BEATS)                                       # ride bell, written as an accent
# verses (hi-hat)
VC  = bar(cr=(0,), hh=range(1, 8), sn=(2, 6), bd=(0, 3, 4, 7))
V   = bar(hh=ALL, sn=(2, 6), bd=(0, 3, 4, 7))
V20 = bar(hh=ALL, sn=(2, 6), bd=(0, 3, 4, 5, 7))
V47 = bar(hh=ALL, sn=(2, 6), bd=(0, 3, 4))
V24 = bar(hh=(0, 1, 2, 3), cr=(4, 6), sn=(1, 4, 6), bd=(0, 3, 5, 7))        # turnaround (snare on 1&, as charted)
# choruses and solos (ride, crash on 1 and 2&)
Q1  = bar(cr=(0, 3), rd=(1, 2, 4, 5, 6, 7), sn=(2, 6), bd=(0, 3, 5))
Q2  = bar(cr=(0, 3), rd=(1, 2, 4, 5, 6, 7), sn=(2, 6), bd=(0, 3, 5, 7))
Q3  = bar(cr=(0,), rd=range(1, 8), sn=(2, 6), bd=(0, 3, 4, 7))
Q4  = bar(rd=ALL, sn=(2, 6), bd=(0, 3, 4, 7))
QF  = bar(rd=(0, 1, 2, 3, 4), cr=(5, 6), sn=(2, 5, 6), bd=(0, 3, 4))
QE  = bar(cr=(0, 4, 6), rd=(1, 2, 3), sn=(2,), bd=(0, 4, 6))               # crash quarters on 3 and 4
# interlude (bell on the beats, ride on the &s)
B33 = bar(cr=(0,), rd=(1, 3, 5, 7) + BELL[1:], sn=(2, 6), bd=(0, 4, 7))
B34 = bar(rd=ANDS + BELL, sn=(2, 6), bd=(0, 4, 7))
B36 = bar(rd=ANDS + BELL, sn=(2, 6), bd=(0, 3, 4))
B39 = bar(rd=ANDS + BELL, sn=(2, 6), bd=(0, 3, 4, 7))
B40 = bar(rd=(0, 2, 3), cr=(1, 4, 6), sn=(1, 4, 6), bd=(0, 3, 5, 7))
# fills: snare + floor tom eighths, flams
F1  = bar(cr=(0,), sn=ALL, ft=range(1, 8))
F2  = bar(sn=(0, 1, 2, 3, 4, (6, 'f')), ft=(0, 1, 2, 3, 4), bd=(5, 7))
F4  = bar(sn=(0, 1, 2, 3, 4, (6, 'f')), ft=(0, 1, 2, 3, 4), bd=(5,))
F3  = bar(sn=(0, 1, 2, 3, 4, 5, (6, 'f')), ft=(0, 1, 2, 3, 4, 5), bd=(7,))
# bridges: hi-hat, cross-stick (written as snare) on 2 and 4
K77 = bar(hh=((0, 'o'),) + tuple(range(1, 8)), sn=(2, 6), bd=(0, 3))
K78 = bar(hh=ALL, sn=(2, 6), bd=(0, 3))
K80 = bar(hh=ALL, sn=(2, 6), bd=(1, 3, 4))
K88 = bar(hh=range(6), sn=(2, (6, 'f'), (7, 'f')), bd=(0, 3, 4))
K89 = bar(cr=(0,), hh=range(1, 8), sn=(2, 6), bd=(0, 3, 5))
K90 = bar(hh=ALL, sn=(2, 6), bd=(0, 3, 5, 7))
K91 = bar(cr=(0,), sn=(0,), t2=range(1, 8), ft=range(1, 8))
K92 = bar(t1=(0,), t2=(2,), ft=(0, 2), sn=((4, 'f'), (6, 'f')), bd=(1, 3, 5, 7))
# intro and ending on the fine grid (24 steps a beat)
I1  = bar(96, cr=(0,), bd=(0,), rd=(84, 88, 92))                           # sixteenth triplet on 4&
I2  = bar(96, rd=((0, 'X'),))                                               # ride bell on 1
Q103 = fine(bar(cr=(0, 3), rd=(1, 2, 4, 5), sn=(2, (6, 'f')), bd=(0, 3, 5)))
Q106 = fine(bar(cr=(0, 3), rd=(1, 2, 4, 5), sn=(2, (6, 'f')), bd=(0, 3, 5, 7)))
QT  = bar(96, cr=range(0, 96, 16), bd=range(0, 96, 16))                    # quarter-note triplets
E107 = bar(96, cr=(0,), rd=(24, 48, 72), bd=(0,))
E108 = bar(96, cr=(0, 48), rd=(24, 72), bd=(0, 48))
E109 = bar(96, cr=(0,), bd=(0,))
fQ1 = fine(Q1)


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


V1 = [VC, V, V, V20, V, V, V, V24]
V2 = [VC, V, V, V20, V, V, V47, V24]
C2a = [Q1, Q1, Q3, Q4, Q1, Q1]
lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 8}, I1, I2, I1, I2, I1, I2, fine(F1), fine(F2)], sub=24),
  L('Kıta 1', 'Couplet 1', 'Verse 1', V1 * 2),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [Q1, Q2, Q3, Q4, Q1, Q1, Q3, QF]),
  L('Ara (ride çanı)', 'Tussenstuk (ride-bel)', 'Interlude (ride bell)', [B33, B34, B34, B36, B36, B36, B39, B40]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', V2 * 2),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', C2a + [Q3, QF] + C2a + [F1, F4]),
  L('Gitar solosu 1', 'Gitaarsolo 1', 'Guitar solo 1', [Q1] * 15 + [F1, F3]),
  L('Gitar solosu 2', 'Gitaarsolo 2', 'Guitar solo 2', ([Q1] * 3 + [QE]) * 4),
  L('Köprü 1 (cross-stick)', 'Brug 1 (cross-stick)', 'Bridge 1 (cross-stick)', [K77, K78, K78, K80, K78, K78, K78, K80]),
  L('Köprü 2', 'Brug 2', 'Bridge 2', [K78, K78, K78, K88, K89, K90, K91, K92]),
  L('Köprü 3', 'Brug 3', 'Bridge 3', ([Q1] * 3 + [QE]) * 2),
  L('Bitiş', 'Slot', 'Ending', [fQ1, fQ1, Q103, QT, fQ1, Q106, E107, E108, E109], sub=24),
]
# bridge 2: the cross-stick is on 2 only (4 is a real snare); same notes, so the bars stay as written
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 146, n
for l in lines:
    R = 96 if l.get('sub') == 24 else 8
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == R, (l['name']['en'], k, len(v))
# provisional map: straight line through the verse and chorus starts the sung lines give
pts = [(16, 46.12), (32, 76.29), (48, 107.01), (64, 137.78)]
mx = sum(p for p, _ in pts) / len(pts); my = sum(t for _, t in pts) / len(pts)
k = sum((p - mx) * (t - my) for p, t in pts) / sum((p - mx) ** 2 for p, _ in pts)
t0 = my - k * mx
M = [[0, round(t0, 3)], [n, round(t0 + k * n, 3)]]
ex = {
  "id": "sweet-child", "cat": "sarki", "artist": "Guns N' Roses", "genre": "rock", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 2, "bpm": 96, "goal": 126, "songBpm": 126,
  "title": T("Sweet Child O' Mine", "Sweet Child O' Mine", "Sweet Child O' Mine"),
  "tip": T(
    "Kıtalar hi-hat'te: kick 1, 2'nin ve'si, 3, 4'ün ve'si; trampet 2 ve 4. Nakarat ve solo ride'da, crash 1'de ve 2'nin ve'sinde; kick 1, 2'nin ve'si, 3'ün ve'si. Ara bölümde vuruşlar ride'ın çanında (notada aksanlı ride), ve'ler ride'da. Köprü 1'de 2 ve 4 cross-stick, Köprü 2'de 2 cross-stick, 4 trampet (notada trampet olarak yazılı). Ataklar trampet ve yer tomu birlikte sekizlik, sonda flam.",
    "Coupletten op de hi-hat: kick op 1, de en van 2, 3, de en van 4; snare op 2 en 4. Refrein en solo op de ride, crash op 1 en de en van 2; kick op 1, de en van 2, de en van 3. In het tussenstuk de tellen op de bel van de ride (in de noten een ride met accent), de en's op de ride. Brug 1: cross-stick op 2 en 4, brug 2: cross-stick op 2, snare op 4 (in de noten als snare). Fills: snare en floortom samen in achtsten, aan het eind een flam.",
    "Verses on the hi-hat: kick on 1, the & of 2, 3, the & of 4; snare on 2 and 4. Chorus and solos on the ride, crash on 1 and the & of 2; kick on 1, the & of 2, the & of 3. In the interlude the beats are on the ride bell (written as an accented ride), the &s on the ride. Bridge 1: cross-stick on 2 and 4, bridge 2: cross-stick on 2, snare on 4 (written as snare). Fills: snare and floor tom together in eighths, a flam at the end."),
  "ytq": "Guns N' Roses Sweet Child O' Mine",
  "yt": {"id": "oMfMUfgjiLg", "map": M},
  "lines": lines,
}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map (not measured)', M, f'{240 / k:.2f} BPM')
