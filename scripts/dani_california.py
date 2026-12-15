"""Dani California (Red Hot Chili Peppers): full song from the PDF chart Alper sent (14 Dec 2026; the chart's source and
transcriber are not named on the site). 111 bars, sixteenth grid, in play order (the chart's D.S. and 1st/2nd endings
written out); the last line on the fine grid for its eighth-note triplet.
Main groove: eighths on the hi-hat, kick 1, 1&, 3, 3&, snare 2, 2a and 4; a crash on 1 starts each verse. Chorus: the
crash in eighths, kick 1, 1&, 3&, snare 2, 2a, 3e, 4. Bridge: snare 2, 2a, 4, 4a. Guitar solo: the chorus groove on the
ride. Ending: kick 1, 1&, 3, 3&, snare 2 and 4, a triplet fill down the toms and a last crash.
Form (the chart's, "repeat NX" read as N times in all; checked against the sung lines, lrclib, times only): intro 6,
verse 1 8, verse 2 9, chorus 1 9, interlude 4, verse 3 9, chorus 2 9, bridge 8, verse 4 11, chorus 3 9, chorus 4 9,
guitar solo 15, ending 5. The verse lines sit 8 bars apart (verse 1 to 2), 30 (to verse 3) and 56 (to verse 4), as this
form has them. The solo: the chart's 2-bar repeat says "7X", which would make the song ~15 s longer than the record;
3 times (6 bars) fits the record's length. Not checked against the audio: measure it.
Sync: Topic audio E-KQz4ZSvOk ("Provided to YouTube by Warner Records", The Studio Album Collection 1991-2011; the
Stadium Arcadium upload could not be reached from here). Measured 15 Dec (Alper: "senkron sorunlu") in the app's browser
on his Mac (in-page capture of the audio, calibration bias ~0): beats tracked through the whole record (~96 BPM, a live
drummer, bars 2.42-2.58 s), one map point a bar in scripts/dani_california_map.json. Bar 0 = 0.401 s, the first beat;
the kick/snare profile of every 4-bar window fits the chart's groove on the beat (kick 1, 1&, 3, 3&; snare 2 and 4),
and the loud chorus bars start where the form puts them (23, 45, 73, 82). The 14 Dec straight line from the sung lines
had bar 0 at 0.649 s: a quarter of a second late, and drifting.
Run from the repo root: python3 scripts/dani_california.py   (safe to run twice), then musescore.py apply, levels6.py and
easier.py"""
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


EV = (0, 2, 4, 6, 8, 10, 12, 14)                          # eighths
G   = bar(hh=EV, bd=(0, 2, 8, 10), sn=(4, 7, 12))          # main groove
GC  = bar(cr=(0,), hh=EV[1:], bd=(0, 2, 8, 10), sn=(4, 7, 12))
V2a = bar(cr=(0,), hh=EV[1:], bd=(0, 10), sn=(4, 12))      # verse 2 end: kick 1 and 3&
V2b = bar(hh=(0, 2, 4, 6, 8), bd=(0, 8), sn=(4, 10, 11, 12, 13, 14, 15))   # fill: 3& 3a, 4 e & a
C1  = bar(cr=EV, bd=(0, 2, 10), sn=(4, 7, 9, 12))         # chorus
Ca  = bar(cr=EV, bd=(0, 2, 10), sn=(4, 7, 12, 15))
Cb  = bar(cr=EV, bd=(2, 10), sn=(4, 7, 12))
Cf  = bar(cr=(0, 2, 4, 6), bd=(2,), sn=(4, 8, 9, 10, 11), t1=(12, 13), ft=(14, 15))   # chorus 4 end, down the toms
P4  = bar(hh=(0, 2, 4, 6, 8, 10), bd=(0, 2, 8, 10), sn=(4, 7, 12, 13), t1=(14,))       # interlude end
B1  = bar(cr=(0,), hh=EV[1:], bd=(0, 2, 8, 10), sn=(4, 7, 12, 15))                     # bridge
B2  = bar(hh=EV, bd=(0, 2, 8, 10), sn=(4, 7, 12, 15))
BE  = bar(hh=(0, 2, 4, 6), bd=(0, 2), sn=(4, (8, 'f')))                                # flam on 3, rest on 4
V3a = bar(cr=(0,), hh=EV[1:], bd=(0, 2, 10), sn=(4, 7, 12, 15))                        # verse 4: the chorus figures on the hi-hat
V3b = bar(hh=EV, bd=(2, 10, 14), sn=(4, 7, 12))
V3c = bar(cr=(0,), hh=EV[1:], bd=(0, 10), sn=(4, 7, 12))
V3d = bar(hh=(0, 2, 4, 6, 8), bd=(0, 2, 8), sn=(4, 6, 10, 11, 12, 13, 14, 15))
S1  = bar(cr=(0,), rd=EV[1:], bd=(0, 2, 10), sn=(4, 7, 9, 12))                        # solo: chorus groove on the ride
S2  = bar(rd=EV, bd=(0, 2, 10), sn=(4, 7, 9, 12))
S4  = bar(rd=EV, bd=(0, 2, 10), sn=(4, 7, 12, 15))
S5  = bar(rd=(0, 2, 4, 6, 8, 10), bd=(2, 10), sn=(4, 7, 12), t1=(13,), ft=(14, 15))
F = 96                                                     # ending line: fine grid, 24 steps a beat
E1  = bar(F, rd=tuple(range(0, 96, 12)), bd=(0, 12, 48, 60), sn=(24, 72))
E4  = bar(F, rd=(0, 12, 24, 36), bd=(0, 12), sn=(24, (48, 'f')), t1=(56,), ft=(64, 72))   # triplet down the toms, hold
END = bar(F, cr=(0,), bd=(0,))


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


VERSE = [GC] + [G] * 6
CHORUS = [C1] * 7
lines = [
  L('Giriş', 'Intro', 'Intro', [G, G, GC, G, G, G]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [GC] + [G] * 7),
  L('Kıta 2', 'Couplet 2', 'Verse 2', VERSE + [V2a, V2b]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', CHORUS + [Ca, Cb]),
  L('Ara', 'Tussenstuk', 'Interlude', [GC, G, G, P4]),
  L('Kıta 3', 'Couplet 3', 'Verse 3', VERSE + [V2a, V2b]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', CHORUS + [Ca, Cb]),
  L('Köprü', 'Brug', 'Bridge', [B1] + [B2] * 6 + [BE]),
  L('Kıta 4', 'Couplet 4', 'Verse 4', VERSE + [V3a, V3b, V3c, V3d]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', CHORUS + [Ca, Cb]),
  L('Nakarat 4', 'Refrein 4', 'Chorus 4', CHORUS + [Ca, Cf]),
  L('Gitar solosu (ride)', 'Gitaarsolo (ride)', 'Guitar solo (ride)', [S1, S2] * 3 + [S1, S4, S5] + [S1, S2] * 3),
  L('Bitiş', 'Slot', 'Ending', [E1, E1, E1, E4, END], sub=24),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 111, n
M = json.load(open('scripts/dani_california_map.json'))   # measured 15 Dec, one point a bar (see the docstring)
assert len(M) == n + 1, len(M)
ex = {
  "id": "dani-california", "cat": "sarki", "artist": "Red Hot Chili Peppers", "genre": "rock", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 4, "bpm": 76, "goal": 96, "songBpm": 96,
  "title": T("Dani California", "Dani California", "Dani California"),
  "tip": T(
    "Ana groove: hi-hat sekizlik, kick 1, 1'in ve'si, 3, 3'ün ve'si; trampet 2, 2'nin a'sı ve 4. Her kıta 1'de crash'le başlar. Nakaratta sağ el crash'te sekizlik çalar, trampet 3'ün e'sine de girer. Köprüde trampet 4'ün a'sında da var, gitar solosu nakarat groove'unu ride'da çalar. Önce yavaş, 2'nin a'sındaki trampeti tam yerine oturt.",
    "Hoofdgroove: hi-hat in achtsten, kick op 1, de en van 1, 3, de en van 3; snare op 2, de a van 2 en 4. Elk couplet begint met een crash op 1. In het refrein speelt de rechterhand achtsten op de crash en komt de snare ook op de e van 3. In de brug ook snare op de a van 4, de gitaarsolo speelt de refreingroove op de ride. Eerst langzaam: zet de snare op de a van 2 precies goed.",
    "Main groove: eighths on the hi-hat, kick on 1, the & of 1, 3 and the & of 3; snare on 2, the a of 2 and 4. Every verse starts with a crash on 1. In the chorus the right hand plays eighths on the crash and the snare also comes on the e of 3. The bridge adds the snare on the a of 4, the guitar solo plays the chorus groove on the ride. Start slow and get the snare on the a of 2 exactly in place."),
  "ytq": "Red Hot Chili Peppers Dani California",
  "yt": {"id": "E-KQz4ZSvOk", "map": M},
  "lines": lines,
}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', M[0], M[-1], f'{240 * n / (M[-1][1] - M[0][1]):.1f} BPM')
