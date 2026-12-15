"""Californication (Red Hot Chili Peppers): full song from the scrolling drum-sheet video Alper sent (15 Dec 2026; the
video, its channel and the transcriber are not named on the site). 130 bars (the sheet's 126 and 4 the video leaves out, see below), sixteenth grid, in play order, with the
sheet's own section labels (Intro, Verse, Instrumental, Chorus, Refrain, Solo (Guitar), Outro).
How it was read: the video's frames were taken in the app's browser (canvas copy of each frame, 1920x1080), every new
position of the scrolling sheet kept as a page, the pages lined up by their notation and stitched into one long strip,
then read bar by bar (bar numbers 1-126 printed on the sheet); unclear bars were read again from single frames.
Main groove (G): hi-hat in eighths, kick 1 and 3&, snare 2 and 4, ghost notes on 2a, 3e and 4a. G4o: the same with the hi-hat open on 4. CG: crash on 1. B: the basic
beat (kick 1 and 3, snare 2 and 4). C (refrain): crash on 1 and 3. Fills: snare sixteenths (F36), with the floor tom at
the end (F60, F106), snare and floor tom together (F118), down the toms (F96); refrain hits with a flam (F39). Ride or hi-hat as the sheet writes them (15 Dec, Alper: the ride parts are ride; first read wrongly as hi-hat): the sheet's x on the top line is the ride, above it the hi-hat; measured on every bar of the video: hi-hat in the intro, the verses and the instrumentals around them (bars 5-24, 41-60 and verse 5), the ride from Instrumental 2 on through the chorus and refrain, from Instrumental 5 through the guitar solo, and from Instrumental 7 to the end (RL lines). Half-open
hi-hat (h) and open hi-hat (o) where the sheet has them (V14, V24, F60, F105-F106).
Form against the record (15 Dec, measured in the app's browser on Alper's Mac, in-page capture of the album audio,
calibration bias ~0): the video's audio is 4 bars shorter than the album. The sheet's bars 1-39 are the record's bars
1-39 (the stop of bar 40 is in the record 4 bars later): the album's first refrain is 8 bars, like the second one, and
the video leaves its first half out. So Refrain 1 is written as Refrain 2 ([C, B, C75, V76, C, B, F39, stop]); from
there on the sheet's bar k is the record's bar k+4 (the stop bars of Instrumental 6 at 101-102, the last crash at 128,
all in place). 130 bars. Groove phase: the kick/snare profile fits on the beat in every 8-bar window (0 shift).
Sync: album audio A__cH65WRvE (Red Hot Chili Peppers, "Provided to YouTube by Warner Records", 5:29). Beats tracked
through the record (~96.5 BPM, a little slower in the guitar intro), one map point a bar in
scripts/californication_map.json; bar 0 = 0.18 s, the drums come in at bar 4 (10.69 s) after a ghost-note pickup.
Run from the repo root: python3 scripts/californication.py   (safe to run twice), then musescore.py apply, levels6.py
and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]


def row(pos, n=16, ch='x'):
    s = ['-'] * n
    for p in pos:
        if isinstance(p, tuple): s[p[0]] = p[1]
        else: s[p] = ch
    return ''.join(s)


def bar(n=16, **kw):
    return {k.upper(): row(v, n) for k, v in kw.items() if v}


EV = (0, 2, 4, 6, 8, 10, 12, 14)
GH = EV                                              # main groove: hi-hat in eighths
GS = (4, (7, 'g'), (9, 'g'), 12, (15, 'g'))          # snare 2 and 4, ghosts on 2a, 3e, 4a
G    = bar(hh=GH, sn=GS, bd=(0, 10))
G4o  = bar(hh=(0, 2, 4, 6, 8, 10, (12, 'o'), 14), sn=GS, bd=(0, 10))
CG   = bar(cr=(0,), hh=GH[1:], sn=GS, bd=(0, 10))
B    = bar(hh=EV, sn=(4, 12), bd=(0, 8))
BC   = bar(cr=(0,), hh=EV[1:], sn=(4, 12), bd=(0, 8))
Bh   = bar(hh=tuple((p, 'h') for p in EV), sn=(4, 12), bd=(0, 8))
B86  = bar(cr=(14,), hh=EV[:7], sn=(4, 12), bd=(0, 8))                 # crash on 4&
C    = bar(cr=(0, 8), hh=(2, 4, 6, 10, 12, 14), sn=(4, 12), bd=(0, 8))  # refrain: crash on 1 and 3
C75  = bar(cr=(0, 14), hh=(2, 4, 6, 8, 10, 12), sn=(4, 12), bd=(0, 8, 10, 14))
V14  = bar(hh=(0, 2, 4, 6, (8, 'h'), (10, 'h'), (12, 'o'), (14, 'o')), sn=(4, (7, 'g'), 12, (15, 'g')), bd=(0, 8))
V24  = bar(hh=(0, 2, (4, 'h'), (6, 'h'), (8, 'h'), (10, 'o')), sn=(4, (11, 'g'), 12), ft=(14,), bd=(0, 8))
V76  = bar(hh=EV, sn=(4, 7, 12), bd=(2, 10))
V122 = bar(hh=EV, sn=(4, 6, 9, 12), ft=(7,), bd=(2, 10))
F36  = bar(hh=(0, 2, 4, 6, 8), sn=(4, 9, 10, 11, 12, 13, 14, 15), bd=(0, 8))
F60  = bar(hh=(0, 2, (4, 'h'), (6, 'h'), (8, 'o')), sn=(4, 9, 10, 11, 12, 13), ft=(14, 15), bd=(0, 8))
F106 = bar(hh=tuple((p, 'o') for p in (0, 2, 4, 6, 8)), sn=(4, 9, 10, 11, 12, 13), ft=(14, 15), bd=(0, 8))
F118 = bar(hh=(0, 2, 4, 6, 8), sn=(4,) + tuple(range(9, 16)), ft=tuple(range(9, 16)), bd=(0, 8))
F96  = bar(cr=(0,), hh=(2, 4, 6, 8), sn=(4,), t1=(10,), t2=(12,), ft=(14,), bd=(0, 8))
F39  = bar(cr=(0, 10, 12, 14), hh=(2, 4, 6), sn=(4, (8, 'f')), bd=(0, 7, 10, 12, 14))   # refrain hits
F125 = bar(cr=(0, 10, 12, 14), hh=(2, 4, 6), sn=(4, 8), bd=(0, 10, 12, 14))
HIT  = bar(cr=(0,), bd=(0,))
UP   = bar(sn=((15, 'g'),))                          # the band rests, a ghost note on 4a leads back in
REST = {"mr": 1}


def ride(b):
    """the same bar with the hi-hat notes on the ride (the sheet writes them on the ride line)"""
    o = dict(b)
    if 'HH' in o: o['RD'] = o.pop('HH')
    return o


def RL(tr_, nl, en, bars):
    """a section the sheet plays on the ride: hi-hat notes become ride notes (bars stay shared, so % signs stay)"""
    memo = {}
    return L(tr_, nl, en, [memo.setdefault(id(b), ride(b)) if 'HH' in b else b for b in bars])


def L(tr_, nl, en, bars):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return {"name": T(tr_, nl, en), "bars": out}


lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 3}, UP, G, G, G, G]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [G, G, G, G4o, B, V14]),
  L('Ara 1', 'Instrumentaal 1', 'Instrumental 1', [G, G, G, G]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [G, G, G, G4o, B, V24]),
  RL('Ara 2', 'Instrumentaal 2', 'Instrumental 2', [CG, G, G, G]),
  RL('Nakarat 1', 'Refrein 1', 'Chorus 1', [CG, G, G, G, CG, G, G, F36]),
  RL('Nakarat sonu 1', 'Slot refrein 1', 'Refrain 1', [C, B, C75, V76, C, B, F39, UP]),
  L('Ara 3', 'Instrumentaal 3', 'Instrumental 3', [G, G, G, G]),
  L('Kıta 3', 'Couplet 3', 'Verse 3', [G, G, G, G4o, B, V14]),
  L('Ara 4', 'Instrumentaal 4', 'Instrumental 4', [G, G, G, G]),
  L('Kıta 4', 'Couplet 4', 'Verse 4', [G, G, G, G4o, B, F60]),
  RL('Ara 5', 'Instrumentaal 5', 'Instrumental 5', [CG, G, G, G]),
  RL('Nakarat 2', 'Refrein 2', 'Chorus 2', [CG, G, G, G, CG, G, G, F36]),
  RL('Nakarat sonu 2', 'Slot refrein 2', 'Refrain 2', [C, B, C75, V76, C, B, F39, UP]),
  RL('Gitar solosu', 'Gitaarsolo', 'Guitar solo', [G, G, G, G, B, B86, CG, G, G, G, BC, B86, BC, B, C, F96]),
  L('Ara 6', 'Instrumentaal 6', 'Instrumental 6', [HIT, {"mr": 2}, UP]),
  L('Kıta 5', 'Couplet 5', 'Verse 5', [G, G, G, G4o, Bh, F106]),
  RL('Ara 7', 'Instrumentaal 7', 'Instrumental 7', [CG, G, G, G]),
  RL('Nakarat 3', 'Refrein 3', 'Chorus 3', [CG, G, G, G, CG, G, CG, F118]),
  RL('Nakarat sonu 3', 'Slot refrein 3', 'Refrain 3', [C, C, C75, V122]),
  RL('Çıkış', 'Outro', 'Outro', [BC, C, F125, REST]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 130, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == 16, (l['name']['en'], k, v)
try:
    M = json.load(open('scripts/californication_map.json'))   # measured from the album audio, one point a bar
except FileNotFoundError:
    M = [[0, 0.0], [n, round(n * 2.5, 3)]]                     # placeholder until measured
assert M[-1][0] == n, M[-1]
ex = {
  "id": "californication", "cat": "sarki", "artist": "Red Hot Chili Peppers", "genre": "rock", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 4, "bpm": 76, "goal": 96, "songBpm": 96,
  "title": T("Californication", "Californication", "Californication"),
  "tip": T(
    "Ana groove: hi-hat sekizlik; kick 1 ve 3'ün ve'si; trampet 2 ve 4, hayalet notalar 2'nin a'sı, 3'ün e'si ve 4'ün a'sı. Nakaratlarda, nakarat sonlarında ve gitar solosunda sağ el ride'da, kıtalarda hi-hat'te. Nakarat sonunda crash 1 ve 3'te, kick 1 ve 3'te. Önce hayalet notalar olmadan çal, sonra çok hafif ekle.",
    "Hoofdgroove: hi-hat in achtsten; kick op 1 en de en van 3; snare op 2 en 4, ghostnoten op de a van 2, de e van 3 en de a van 4. In de refreinen en de gitaarsolo speelt de rechterhand op de ride, in de coupletten op de hi-hat. Aan het eind van het refrein crash op 1 en 3, kick op 1 en 3. Speel eerst zonder ghostnoten en voeg ze daarna heel zacht toe.",
    "Main groove: eighths on the hi-hat; kick on 1 and the & of 3; snare on 2 and 4, ghost notes on the a of 2, the e of 3 and the a of 4. In the choruses and the guitar solo the right hand plays the ride, in the verses the hi-hat. At the end of the chorus the crash is on 1 and 3, the kick on 1 and 3. Play it first without the ghost notes, then add them very softly."),
  "ytq": "Red Hot Chili Peppers Californication",
  "yt": {"id": "A__cH65WRvE", "map": M},
  "lines": lines,
}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', M[0], M[-1], f'{240 * n / (M[-1][1] - M[0][1]):.1f} BPM')
