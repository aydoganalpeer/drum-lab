"""Stevie Wonder - Superstition (album version; Alper sent a scrolling drum-sheet video, 23 Dec 2026; the video, its
channel and the transcriber are not named on the site): the full song, 112 bars, 16th grid (bar 32: 24 steps a beat
for the sextuplet fill), in play order.
How it was read: the video's frames were taken in the app's browser (canvas copy of each frame, 1920x1080), one frame
for every position of the scrolling sheet, then every system again at full resolution, bar by bar.
The sheet (MuseScore drum map): x above the top line = hi-hat, circled x = open hi-hat, "O" over a hi-hat note = open,
"+" = closed (over a note without hi-hat: closed with the foot, HF), hollow diamond above the top line = half-open
hi-hat (h, the app's own sign), x on the second line (D5) = a soft hi-hat note between the main strokes, written here as
a ghost hi-hat (g) (asked Alper what it is), grace note = flam (f). Kick on every beat, snare on 2 and 4 unless the bar
says otherwise.
Sections (from the sheet's lyric syllables, not copied: only where the lines fall): intro 1-13 (snare pickup, drums,
then the band), verse 1 14-29, chorus 1 30-37, verse 2 38-53, chorus 2 54-61, interlude 62-69 (half-open hi-hat and
the hits of bars 62-65), verse 3 70-85, chorus 3 86-93, outro 94-112 (fades out).
Sync: album audio ftdZ363R9kQ ("Superstition", Stevie Wonder, "Provided to YouTube by Universal Music Group",
Talking Book, 4:26), map in scripts/superstition_map.json, measured from the record in the app's browser on Alper's Mac
(in-page capture, recorder delay 0.3705 s measured at 60 s and 120 s; DP beat tracking, one map point a bar). The drums
start alone: snare on 3 of bar 1 at 0.05 s, bar 2 at 1.29 s; the band speeds up from ~97 to ~105 BPM. The bar phase was
checked on the written fills: bars 57 and 65 match the record hit for hit at this phase. Light swing on the 16ths
(hi-hat "e" at 0.30 of the beat, "a" at 0.78; the sheet says "bounce rhythm"): swing 0.15.
Run from the repo root: python3 scripts/superstition.py (safe to run twice), then musescore.py apply,
song_levels.py --write, levels6.py, easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
YT = 'ftdZ363R9kQ'


def mk(w):
    def bar(**parts):
        """parts: instrument -> {16th step (may be fractional): code}"""
        out = {}
        for k, v in parts.items():
            if not v: continue
            s = ['-'] * w
            for i, c in v.items(): s[round(i * w / 16)] = c
            out[k] = ''.join(s)
        return out
    return bar


bar16, bar24 = mk(16), mk(96)
BEATS, BACK = (0, 4, 8, 12), (4, 12)


def hh(spec):
    """'0o 2 4 6' -> {0: 'o', 2: 'x', 4: 'x', 6: 'x'}"""
    out = {}
    for t in spec.split():
        n = ''.join(c for c in t if c.isdigit()); c = t[len(n):] or 'x'
        out[int(n)] = c
    return out


def S(*steps, c='x'):
    return {(s[0] if isinstance(s, tuple) else s): (s[1] if isinstance(s, tuple) else c) for s in steps}


def G(h, sn=BACK, bd=BEATS, w=16, **kw):
    """a groove bar: hi-hat spec, snare and kick steps, other rows as dicts"""
    b = bar24 if w == 96 else bar16
    parts = dict(HH=hh(h) if isinstance(h, str) else h, SN=S(*sn) if not isinstance(sn, dict) else sn,
                 BD=S(*bd) if not isinstance(bd, dict) else bd)
    parts.update(kw)
    return b(**parts)


# the main grooves
STD = G('0 2 4 6 8 10 12 14')
V7 = G('0 2 4 6 7 8 10 12 14')                     # 16th on the "a" of 2
O0 = G('0o 2 4 6 8 10 12 14')                      # open on 1, closed on the "and"
O02 = G('0o 2o 4 6 8 10 12 14')                     # open on 1 and its "and", closed on 2
ENDF = lambda **kw: G('0 2 4 6 8 10', sn=(4, 11, 12, 14, 15), **kw)
TURN = G('0 2 4 6 8 10', sn=(4, 12, 13, 14, 15), bd=(0, 4, 8, 11))   # snare 16ths on 4, kick on 3a
SN44 = lambda h='0 2 4 6 8 10 12', **kw: G(h, sn=(4, 12, 14, 15), **kw)

INTRO = [
  bar16(SN=S(8, 12, 14, 15)),
  G('0 2 4 6 7 8 9 10 12 14 15'),
  G('0 2 4 6 7 8 10 11 12 13 14'),
  G('0 2 4 6 7 8 10 11 12 13 14 15'),
  G('0 2 4 6 7 8 10 12 13 14 15'),
  G('0 2 4 6 7 8 10 12 13 14 15'),
  G('0 2 4 6 7 8 10 11 12 13 14 15'),
  G('0 2 3 4 6 7 8 10 11 12 13 14 15'),
  G('0 2 3 4 6 7 8', sn=(4, 10, 12, 13, 14, 15)),
  G('0o 2o 4 6 7 8 10 11 12 14'),
  SN44(bd=(0, 4, 8, 10, 12)),
  G('0o 2 4 6 7 8 10 12 14 15'),
  V7,
]
VERSE1 = [V7, V7, V7, V7, G('0 2 4 6 8 10 11 12 14'), STD, G('0 2 4 6 7 8 10 12 14 15'), TURN,
          G('0o 2 4 6 7 8 10 12 14'), SN44(), G('0o 2 4 6 8 10 12 14 15'), STD,
          G('0 2 4 6 8 10 11 12 14'), STD, G('0 2 4 6 8 10 12 14 15'), TURN]
CHORUS1 = [
  G('0o 2 4 6 8 10 12 14', bd=(0, 4, 8, 12, 14), w=96),
  G('0 2 4 6 8 10', sn=(4, 11, 12, 14, 15), bd=(0, 5, 6, 8, 12), w=96),
  # sextuplet on 4: three on the snare, three on the high tom
  G('0 2 4 6 8 10', sn={4: 'x', 7: 'x', 9: 'x', 12: 'x', 12 + 2 / 3: 'x', 12 + 4 / 3: 'x'}, bd=(0, 8, 11),
    T1={14: 'x', 14 + 2 / 3: 'x', 14 + 4 / 3: 'x'}, w=96),
  bar24(SN=S(0, 3, 6, 8, 9), T1=S(5, 10, 11), T2=S(12, 13), FT=S(14), BD=S(1), HH={7: 'o'}, HF=S(8)),
  G('0o 2o 4 6 8 10 12 14', w=96),
  SN44(bd=(0, 4, 8, 10, 12), w=96),
  G('0o 2o 4 6 8 10o 12 14', sn=(4, 12, 15), bd=(0, 4, 7, 8, 12), w=96),
  G('0 2o 4 6 7 8 9o 12 14', sn=(4, 14), bd=(0, 4, 8, 12, 15), HF=S(10), w=96),
]
VERSE2 = [O0, STD, STD, ENDF(bd=BEATS), STD, V7, STD,
          G('0 2 4 6 8', sn=(4, 9, 10, 11, 12, 13, 14, 15), bd=(0, 4, 7, 8, 12)),
          G('0o 2o 4 6 8 10 12 14 15'), SN44(), O0, G('0 2 4 6 8 10', sn=(4, 12, 14, 15)),
          V7, STD, STD, G('0 2 4 6 8 13o', sn=(4, 10, 11, 12, 14, 15), bd=(0, 4, 7, 8), HF=S(14))]
CHORUS2 = [
  G('0o 2o 4 6 8o 10o 12 14'),
  G('0 2o 4 6 8 9g 10o 12 13 14o', sn=(4,), bd=(0, 7, 8, 11, 12, 14)),
  G('0 2o 4 6', sn=(4, 7, 9, 14), bd=(0, 8), T1=S(8, 10, 11, 13)),
  bar16(FT=S(0, 3, 4), BD=S(1, 7, 10, 13), SN=S(6, 9, 11, 12, 15), HH={13: 'o'}, HF=S(14)),
  G('0o 2o 4 6 8 10 12 14o'),
  G('0 2 4 6 8', sn=(4, 9, 10, 11, 12, 13, 14, 15)),
  G('0o 2o 4 6 8 10 12 14', bd=(0, 4, 7, 8, 14)),
  G('0 2o 4 6 8 9g 10o 12 14', bd=(0, 4, 7, 8, 14)),
]
INTER = [
  bar16(HH={0: 'o', 1: 'g', 2: 'h', 3: 'h', 5: 'h', 6: 'h', 8: 'h', 11: 'h', 12: 'h', 13: 'h', 14: 'h'}, BD=S(0, 4, 8)),
  bar16(HH=S(0, 2, 4, 6, 8, c='h'), SN=S(4, 7, 9, 10, 11), T1=S(13, 14, 15), BD=S(0, 8, 12)),
  bar16(HH={0: 'o', 1: 'g', 2: 'g', 3: 'o', 6: 'o', 8: 'o', 9: 'g', 10: 'g', 12: 'g', 13: 'h', 14: 'h'},
        BD=S(0, 3, 5, 6, 8, 11, 13, 14)),
  bar16(HH=S(0, 2, 3, 5, 6, c='h'), BD=S(0, 3, 5, 6), SN=S(7, 8, 9), T1=S(10, 11), T2=S(12, 13), FT=S(14, 15)),
  G('0o 2o 4 6 8 9g 10 11o 12 14', bd=(0, 7, 8, 12)),
  G('0 1g 2o 4 6 8', sn=(4, 9, 10, 11, 12, 13, 14, 15), bd=(0, 4, 7, 8, 12)),
  G('0o 2o 4 6 8 9g 10o 12 14', bd=(0, 7, 8, 12)),
  G('0 2o 4 6 8', sn=(4, 10, 12, 14, 15)),
]
VERSE3 = [G('0o 2o 4 6 8 10 12 14', bd=(0, 4, 7, 8, 12, 14)), G('0 2 4 6 8 10o 12 14'), STD,
          G('0 2o 4 6 8', sn=(4, 9, 10, 12, 13, 14, 15)),
          O0, G('0 2o 4 6 8 10o 12 14'), G('0 2o 4 6 8 10 12 14'),
          G('0 2o 4 6 8', sn=(4, 9, 10, 11, 12, 13, 14, 15), bd=(0, 4, 7, 8, 12)),
          G('0o 2o 4 6 8 10o 12 14', bd=(0, 4, 7, 8)),
          G('0 2 4 6 8 12 14', sn=(4, 9, 10, 11, 13, 15)),
          G('0 2o 4 6 8 10 12 14', bd=(0, 4, 7, 8, 12)),
          G('0 2o 4 6 8 10o', sn=(4, 12, 13, 14), bd=(0, 4, 8, 12, 15), HF=S(12)),
          O0, G('0 2 4 6 8 10 12 14', bd=(0, 4, 8, 11, 14)), G('0 2 4 6 7 8 10o 12 14o'),
          G('0 2o 4 6 8', sn=(4, 10, 11, 12, 13, 14, 15))]
CHORUS3 = [
  G('0o 2o 4 6 8 10o 11o 12 13 14o', sn=(4,)),
  G('0 2o 4 6 8 12', sn=(4, 9, 10, 11, 13, 14), bd=(0, 7, 8, 12, 15)),
  G('0o 2o 4 6', sn=(4, 7, 8, 9, 11), bd=(0, 12), T1=S(13), T2=S(14)),
  bar16(SN={0: 'f', 6: 'x', 9: 'x', 11: 'x', 12: 'x'}, BD=S(1, 4, 7), HH={14: 'o'}),
  G('0o 2 4 6 8 10 12 14', bd=(0, 4, 8, 12, 14)),
  G('0 2o 4 6 8 10o 12', sn={4: 'x', 14: 'f'}),
  O0,
  G('0 2o 4 6 8 10o 12', sn=(4, 14, 15)),
]
OUTRO = [
  G('0o 2o 4 6 8 9 10 12 14'),
  G('0 2 4 6 8 12o', sn=(4, 9, 10, 12, 14), bd=(0, 4, 7, 8, 12, 14)),
  G('0o 2 4 6 8 10o 12 14o'),
  G('0 2o 4 5 6 7o 9o 11o 13', sn=(4, 12, 14, 15), bd=(0, 4, 8, 10, 12), HF=S(12)),
  G('0o 2o 4 6 8 10 12 14o'),
  G('0 2o 4 6o 13o', sn=(4, 8, 9, 10, 11, 12, 14, 15), HF=S(8, 14)),
  G('0o 2o 4 6 8 10 12 14o', bd=(0, 4, 8, 12, 14)),
  G('0 2o 4 6 15', sn=(4, 8, 9, 10, 11, 12, 13, 14)),
  G('0o 2o 4 6 7 8 10o 12 14'),
  G('0 2o 4 6', sn=(4, 7, 8, 9, 10, 11, 12, 13, 14, 15)),
  G('0o 2o 4 6 8 10o 12 14', bd=(0, 4, 8, 12, 14)),
  G('0 2o 4 6', sn={4: 'x', 8: 'f', 10: 'f', 14: 'x'}, bd=(0, 4, 7, 15), T1=S(12, 13)),
  G('0o 2o 4 6 8 9 10o 12 13 14o'),
  G('0 2o 4 6 8 13o', sn=(4, 7, 9, 10, 11, 12, 14, 15), HF=S(14)),
  G('0o 2o 4 6 8 10 11o 13 14o', sn=(4, 14), HF=S(12)),
  G('0 1 2o 4 5 6', sn=(4, 7, 8, 9, 12, 13, 14), bd=(0, 3, 5, 6), T1=S(10, 11)),
  G('0o 2 4 6 8 10o 12 14', bd=(0, 4, 8, 12, 14)),
  G('0o 4 6', sn=(8, 9, 10, 11, 12, 14), bd=(0, 4, 7)),
  G('0o 2 4 6 8 10 12 14', bd=(0, 4, 7, 8, 12, 14)),
]


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', INTRO),
  L('Kıta 1', 'Couplet 1', 'Verse 1', VERSE1),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', CHORUS1, sub=24),
  L('Kıta 2', 'Couplet 2', 'Verse 2', VERSE2),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', CHORUS2),
  L('Ara', 'Tussenstuk', 'Interlude', INTER),
  L('Kıta 3', 'Couplet 3', 'Verse 3', VERSE3),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', CHORUS3),
  L('Çıkış', 'Outro', 'Outro', OUTRO),
]
n = sum(len(l['bars']) for l in lines); assert n == 112, n
for l in lines:
    w = 96 if l.get('sub') == 24 else 16
    for b in l['bars']:
        for k, v in b.items():
            if k != 'sim': assert len(v) == w, (l['name']['en'], k, len(v))
try:
    M = json.load(open('scripts/superstition_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "superstition", "cat": "sarki", "artist": "Stevie Wonder", "genre": "funk", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 4, "bpm": 70, "goal": 100, "songBpm": 100, "swing": 0.15,
  "title": T("Superstition", "Superstition", "Superstition"),
  "tip": T(
    "Funk'ın en bilinen groove'larından: kick her vuruşta, trampet 2 ve 4'te, hi-hat'te onaltılıklar. Hi-hat'in açılıp kapandığı yerlere dikkat: notanın üstündeki “o” açık, sonraki nota kapalı; çoğu bölümün başında 1'de açık hi-hat var. Ara bölümünde yarı açık hi-hat (içi boş karo) ve vuruşlar; Nakarat 1'in 3. ölçüsünde 4'te altılık (sextuplet). Önce yavaş, hi-hat'i rahat tutarak çal.",
    "Een van de bekendste funkgrooves: kick op elke tel, snare op 2 en 4, zestienden op de hi-hat. Let op waar de hi-hat open en dicht gaat: de “o” boven de noot is open, de volgende noot dicht; aan het begin van de meeste delen een open hi-hat op 1. In het tussenstuk halfopen hi-hat (open ruit) en accenten; in maat 3 van Refrein 1 een sextool op 4. Speel eerst langzaam, met een losse hi-hathand.",
    "One of the best-known funk grooves: kick on every beat, snare on 2 and 4, sixteenths on the hi-hat. Watch where the hi-hat opens and closes: the “o” above a note is open, the next note closed; most sections start with an open hi-hat on 1. In the interlude half-open hi-hat (hollow diamond) and hits; bar 3 of Chorus 1 has a sextuplet on 4. Play it slowly first, with a relaxed hi-hat hand."),
  "ytq": "Stevie Wonder Superstition",
  "lines": lines,
}
if M: ex["yt"] = {"id": YT, "map": M}
if ex['id'] in ids:
    old = E[ids.index(ex['id'])]
    for k in ('variants', 'lvDef', 'easy', 'swing'):
        if k in old and k not in ex: ex[k] = old[k]
    E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', (M[0], M[-1]) if M else None)

if '--hits' in __import__('sys').argv:
    H = []
    for l in lines:
        w = 96 if l.get('sub') == 24 else 16; prev = None
        for b in l['bars']:
            bb = prev if b.get('sim') else b; prev = bb
            h = [[round(i * 16 / w, 3), 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            h += [[round(i * 16 / w, 3), 2] for k in ('SN', 'T1', 'T2', 'FT') for i, c in enumerate(bb.get(k, '')) if c != '-']
            h += [[round(i * 16 / w, 3), 3] for i, c in enumerate(bb.get('HH', '')) if c != '-']
            H.append(h)
    json.dump(H, open('/tmp/sup_hits.json', 'w'))
