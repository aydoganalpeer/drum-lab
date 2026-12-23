"""ROSÉ & Bruno Mars - APT. (album version, rosie 2024; Alper sent a drum-cover video with the score under it, 23 Dec
2026; the video, its channel and the transcriber are not named on the site): the full song, 104 bars, 16th grid, in
play order: four bars of rest (the record starts with the sung chant, no drums), then the sheet's 100 bars.
How it was read: the video's frames were taken in the app's browser (canvas copy of each frame, 1920x1080); the score
is one four-bar system at the bottom that turns like a page (25 pages, found by comparing the frames every 0.5 s),
every page read, then the unusual bars at full resolution.
The sheet: x above the top line = hi-hat (eighths), "o" above it = open, "+" = closed; circled x (a half note at the
start of a section) = crash: in the video the drummer hits the left crash there (bar 61 at 104 s); grace note = flam
(f); "%" = the bar again. "HH open~" over bar 59 and at the start of the bridge (61) and of pre-chorus 3 (81): the
hi-hat is played open (o) there, to the end of that section (my reading; asked Alper).
Sections (the sheet's labels: Intro, Aメロ = verse, Bメロ = pre-chorus, Inter = the chorus chant, Cメロ = bridge,
Ending; bar numbers here are the sheet's, the app's are 4 more): rest 4 bars, intro 1-8, verse 1 9-16 (build bar 16: snare on 2, 3, 4, kick on 4&), pre-chorus 1 17-24 (a bar of rest at
24), chorus 1 25-32, verse 2 33-40 (rest, flams on 3 and 4), pre-chorus 2 41-48, chorus 2 49-56, break 57-60 (hi-hat
alone), bridge 61-80 (crash figures 75-76, stops 77-79), pre-chorus 3 81-92, last chorus 93-100.
Sync: album audio DiTd771WumE ("APT.", ROSÉ - Topic, "Provided to YouTube by Atlantic Records", rosie, 2:50), map in
scripts/apt_map.json, measured from the record in the app's browser on Alper's Mac (in-page capture, recorder delay
0.3705 s measured at 60 s). The record keeps a strict 149.00 BPM: the sheet's bars fitted to the record (kick to the low
band, snare to the middle and high bands, cymbals to the high band) give one bar = 1.6107 s, the sheet's bar 1 (the
first kick) at 6.72 s; eight-bar windows stay within 10 ms of that grid where the drums are clear (intro, verse 1,
chorus 1), so the map is a straight line from the start of the record (0.28 s: the chant starts on 1; the audio at
0.24 s).
Run from the repo root: python3 scripts/apt.py (safe to run twice), then musescore.py apply, song_levels.py --write,
levels6.py, easier.py"""
import json, sys
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
YT = 'DiTd771WumE'


def B(**rows):
    out = {}
    for k, v in rows.items():
        if not v: continue
        s = ['-'] * 16
        for i, c in v.items(): s[i] = c
        out[k] = ''.join(s)
    return out


def S(*steps, c='x'):
    return {s: c for s in steps}


E8 = (0, 2, 4, 6, 8, 10, 12, 14)
A = B(HH=S(*E8), SN=S(4, 12), BD=S(0, 6, 10))                               # the groove
AE = B(HH={**S(0, 2, 4, 6, 8, 10), 12: 'o'}, SN=S(4, 12), BD=S(0, 6, 10))   # open hi-hat on 4
BUILD = B(HH={**S(0, 2, 4, 6, 8, 10), 12: 'o'}, SN=S(4, 8, 12), BD=S(0, 6, 10, 14))
CB = B(CR=S(0), HH=S(4, 6, 8, 10, 12, 14), SN=S(4, 12), BD=S(0, 6, 10))    # crash on 1, hi-hat from 2
REST = {'mr': 1}
FLAMS = B(SN=S(8, 12, c='f'), BD=S(10))
# the hi-hat open ("HH open~")
Ao = B(HH=S(*E8, c='o'), SN=S(4, 12), BD=S(0, 6, 10))
AEo = B(HH=S(0, 2, 4, 6, 8, 10, 12, c='o'), SN=S(4, 12), BD=S(0, 6, 10))
CBo = B(CR=S(0), HH=S(4, 6, 8, 10, 12, 14, c='o'), SN=S(4, 12), BD=S(0, 6, 10))
Q4o = B(HH=S(0, 2, 4, 8, 12, c='o'), SN=S(4, 8, 12), BD=S(0, 6, 10, 14))  # snare in quarters on 2, 3, 4
END = B(HH=S(0, 2, 4, 8), SN={4: 'x', 8: 'x', 12: 'f'}, BD=S(0, 6, 10))

BARS = {
  0: {'mr': 4},                          # the chant before the drums
  1: A, 2: A, 3: A, 4: AE, 5: A, 6: A, 7: A, 8: AE,
  9: A, 10: A, 11: A, 12: AE, 13: A, 14: A, 15: A, 16: BUILD,
  17: CB, 18: A, 19: A, 20: AE, 21: A, 22: A, 23: A, 24: REST,
  25: CB, 26: A, 27: A, 28: AE, 29: A, 30: A, 31: A, 32: AE,
  33: REST, 34: FLAMS, 35: A, 36: AE, 37: A, 38: A, 39: A, 40: BUILD,
  41: CB, 42: A, 43: A, 44: AE, 45: A, 46: A, 47: A, 48: REST,
  49: CB, 50: A, 51: A, 52: AE, 53: A, 54: A, 55: A, 56: AE,
  57: B(HH=S(*E8), BD=S(0)), 58: B(HH=S(*E8)), 59: B(HH=S(*E8, c='o')),
  60: B(HH=S(0, 2, 4, 6, c='o'), SN=S(8, 12, c='f'), BD=S(10, 14)),
  61: CBo, 62: Ao, 63: Ao, 64: Q4o,
  65: CBo, 66: Ao, 67: Ao, 68: B(HH=S(0, 2, 4, 8, c='o'), SN=S(4, 8, 10, 11, 12), BD=S(0, 6, 14)),
  69: CBo, 70: Ao, 71: Ao, 72: Q4o,
  73: CBo, 74: B(HH=S(0, 2, 4, 6, 8, 10, 12, c='o'), SN=S(4, 12), BD=S(0, 6, 10, 14)),
  75: B(CR=S(0, 6, 12), SN=S(4, 10), BD=S(0, 6, 12)),
  76: B(SN=S(0, 6, 12), CR=S(2, 8, 12), BD=S(2, 8, 10, 14)),
  77: B(CR=S(0), BD=S(0)), 78: B(CR=S(0), BD=S(0)), 79: B(CR=S(0), BD=S(0)),
  80: B(CR=S(0), HH=S(8, 12, c='o'), SN=S(8, 12), BD=S(0, 10, 14)),
  81: CBo, 82: Ao, 83: Ao, 84: Ao, 85: CBo, 86: Ao, 87: Ao, 88: AEo, 89: CBo, 90: Ao, 91: Ao, 92: Q4o,
  93: CB, 94: A, 95: A, 96: AE, 97: CB, 98: A, 99: A, 100: END,
}


def L(tr_, nl, en, a, b, **kw):
    out, prev = [], None
    for m in range(a, b + 1):
        bb = BARS[m]
        out.append({"sim": True} if (prev is not None and bb is prev and 'mr' not in bb) else dict(bb)); prev = bb
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', 0, 8),
  L('Kıta 1', 'Couplet 1', 'Verse 1', 9, 16),
  L('Ön nakarat 1', 'Pre-chorus 1', 'Pre-chorus 1', 17, 24),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', 25, 32),
  L('Kıta 2', 'Couplet 2', 'Verse 2', 33, 40),
  L('Ön nakarat 2', 'Pre-chorus 2', 'Pre-chorus 2', 41, 48),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', 49, 56),
  L('Ara', 'Break', 'Break', 57, 60),
  L('Köprü', 'Brug', 'Bridge', 61, 80),
  L('Ön nakarat 3', 'Pre-chorus 3', 'Pre-chorus 3', 81, 92),
  L('Son nakarat', 'Laatste refrein', 'Last chorus', 93, 100),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 104, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == 16, (l['name']['en'], k, len(v))
try:
    M = json.load(open('scripts/apt_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "apt", "cat": "sarki", "artist": "ROSÉ & Bruno Mars", "genre": "pop", "song": True, "start": 0,
  "level": 2, "ts": "4/4", "sub": 4, "bpm": 100, "goal": 149, "songBpm": 149,
  "title": T("APT.", "APT.", "APT."),
  "tip": T(
    "Hızlı ama basit bir pop beat'i: hi-hat'te sekizlikler, trampet 2 ve 4'te, kick 1'de, 2'nin “ve”sinde ve 3'ün “ve”sinde. Çoğu dört ölçülük grubun sonunda 4'te açık hi-hat (“o”). Bölüm başlarında 1'de crash. Köprüde ve son ön nakaratta hi-hat açık çalınır; köprünün sonunda crash'li vuruşlar ve duraklar var. Önce yavaş, kick'i rahat oturtarak çal.",
    "Een snelle maar simpele popbeat: achtsten op de hi-hat, snare op 2 en 4, kick op 1, op de “en” van 2 en op de “en” van 3. Aan het eind van de meeste groepen van vier maten een open hi-hat op 4 (“o”). Aan het begin van een deel een crash op 1. In de brug en het laatste pre-chorus speel je de hi-hat open; aan het eind van de brug accenten met crash en stops. Speel eerst langzaam, met een rustige kick.",
    "A fast but simple pop beat: eighths on the hi-hat, snare on 2 and 4, kick on 1, on the “and” of 2 and on the “and” of 3. At the end of most four-bar groups an open hi-hat on 4 (“o”). A crash on 1 where a section starts. In the bridge and the last pre-chorus the hi-hat is played open; the end of the bridge has crash hits and stops. Play it slowly first, keeping the kick relaxed."),
  "ytq": "ROSÉ Bruno Mars APT.",
  "lines": lines,
}
if M: ex["yt"] = {"id": YT, "map": M}
if ex['id'] in ids:
    old = E[ids.index(ex['id'])]
    for k in ('variants', 'lvDef', 'easy'):
        if k in old and k not in ex: ex[k] = old[k]
    E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', (M[0], M[-1]) if M else None)

if '--hits' in sys.argv:      # for checking the map: [beat position in the bar (0-4), kind] per bar
    H = []
    for l in lines:
        prev = None
        for b in l['bars']:
            if b.get('mr'): H += [[]] * b['mr']; continue
            bb = prev if b.get('sim') else b; prev = bb
            h = [[i / 4, 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            h += [[i / 4, 2] for i, c in enumerate(bb.get('SN', '')) if c not in '-g']
            h += [[i / 4, 3] for k in ('HH', 'CR') for i, c in enumerate(bb.get(k, '')) if c != '-']
            H.append(h)
    json.dump(H, open('/tmp/apt_hits.json', 'w'))
