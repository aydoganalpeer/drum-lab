"""Stevie Ray Vaughan & Double Trouble - Pride and Joy (album version, Texas Flood 1983; Alper sent a scrolling
drum-sheet video, 23 Dec 2026; the video, its channel and the transcriber are not named on the site): the full song,
114 bars, triplet grid (6 steps a beat: the eighth triplets on 0, 2, 4, the second note of a "diddle" on 5), in play
order, numbered as the sheet: bars 1-3 are the guitar alone (a three-bar rest), bar 4 the drum pickup.
How it was read: the video's frames were taken in the app's browser (canvas copy of each frame, 1920x1080), the
scrolling strip every 3 s (six strips an image), then every fill at full resolution.
The sheet (standard drum map; measured on the frame: the cymbal x sits on the top line, F5): x on the top line = ride
(quarters, on every beat), x on a ledger line above = crash, C5 = snare, E5 = high tom, A4 = floor tom, F4 = kick;
note in brackets = ghost note (g). A slash through the stem of the last triplet note (sticking "LL") = two notes in
its place (a diddle: steps 4 and 5 of the beat, both ghost notes). The sheet says "Optional - HH stepping throughout"
(the foot on the hi-hat, not written: said in the tip).
The groove: ride + kick on every beat, snare on 2 and 4, a ghost note on the last triplet of every beat; bars differ
only in the diddles (on 2 and/or 4), the last triplet played as a full snare note (no brackets, "L") and the fills.
Sections (12-bar blues, double bar lines every 12 bars; vocal lines from lrclib timestamps only): intro 1-16 (guitar
alone 1-3, drum pickup 4, then 12 bars), verse 1 17-28, verse 2 29-40, verse 3 41-52 (stop-time 41-43, fill 44),
guitar solo 53-64 and 65-76, verse 4 77-88 (stop-time 77-79, fill 80), verse 5 89-100, outro 101-112, ending 113-114
(bar 113 is a free-time 5/4 bar on the sheet: here a 4/4 bar without its first, empty beat; the map follows the record).
Sync: album audio I3MTGhRC82s ("Pride and Joy (Official Audio)", stevierayvaughnVEVO, 3:43), map in
scripts/pride_and_joy_map.json, measured from the record in the app's browser on Alper's Mac (in-page capture, recorder
delay 0.3705 s measured at 60 s; one map point a bar). The guitar plays alone from 2.9 s; the drum pickup's first note
(let of 1 in bar 4) at 8.77 s, bar 5 (ride + kick) at 10.41 s; bars 1-3 are drawn back from bar 4 at its tempo. The
bars were placed by fitting every bar's written hits (kick to the low band, snare and toms to the middle and high
bands, cymbals to the high band; ghost notes left out) to the record, bar by bar with a dynamic program (bar lengths
1.72-2.12 s): a plain beat tracker had slipped one beat in the stop-time of bars 77-79 (the band rushes there: bars of
1.77-1.84 s); the fill of bar 80 fits the record best of all bars. Bar 44 by hand (85.17 s: its kicks on 1 and 3; the
fit had taken bar 43's last ghost note for its first beat). The sung lines (lrclib, +2.9 s for this upload's silence)
start just before bars 17, 41, 77 and 89. ~120 BPM in the intro, ~127 from bar 17 (the sheet: 122, then 128). Bar 112:
an extra point on beat 3 (its hits on 1 and 2 keep the tempo, the rest of the bar and the free-time bar 113 follow the
record: its snare/tom eighths from 217.2 s, the last crash at 218.66 s).
Run from the repo root: python3 scripts/pride_and_joy.py (safe to run twice), then musescore.py apply,
song_levels.py --write, levels6.py, easier.py"""
import json, sys
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
YT = 'I3MTGhRC82s'
W = 24                                   # 6 steps a beat


def B(w=W, **rows):
    """rows: instrument -> {step: code}"""
    out = {}
    for k, v in rows.items():
        if not v: continue
        s = ['-'] * w
        for i, c in v.items(): s[i] = c
        out[k] = ''.join(s)
    return out


def S(*steps, c='x'):
    return {s: c for s in steps}


def G(dd=(), solid=(), ride=(0, 1, 2, 3), back=(1, 3), kick=(0, 1, 2, 3), upto=4, **extra):
    """a groove bar: beats numbered 1-4 in dd (diddle on the last triplet) and solid (last triplet a full snare note);
    upto: the groove runs through this many beats (the rest comes from extra)"""
    rows = {'RD': {}, 'SN': {}, 'BD': {}}
    for b in range(upto):
        p = 6 * b
        if b in ride: rows['RD'][p] = 'x'
        if b in kick: rows['BD'][p] = 'x'
        if b in back: rows['SN'][p] = 'x'
        if b + 1 in solid: rows['SN'][p + 4] = 'x'
        else:
            rows['SN'][p + 4] = 'g'
            if b + 1 in dd: rows['SN'][p + 5] = 'g'
    for k, v in extra.items():
        rows.setdefault(k, {}).update(v)
    return B(**rows)


P = G()                                   # plain: ghost notes only
D24, D2, D4 = G(dd=(2, 4)), G(dd=(2,)), G(dd=(4,))
S4 = G(solid=(4,))

# fills and stops
PICKUP = B(SN={4: 'x', 6: 'x', 8: 'x', 10: 'x', 12: 'x', 14: 'x', 16: 'x', 18: 'x', 20: 'x', 22: 'X'},
           FT=S(4, 6, 8, 10, 12, 14, 16, 18, 20), BD=S(6, 12, 18))
CHORDS = B(SN={**S(0, 2, 4, 6, 8, 10, 12, 14, 16, 18), 20: 'g', 22: 'X'},
           FT=S(0, 2, 4, 6, 8, 10, 12, 14, 16, 18), BD=S(0, 6, 12, 18))
TURN = G(upto=2, RD={12: 'x'}, BD=S(12, 18), SN={14: 'x', 16: 'x', 18: 'x', 20: 'g', 22: 'X'}, FT=S(14, 16, 18))
STOP1 = B(SN={0: 'x', 20: 'g', 22: 'x'}, BD=S(0, 18), T1=S(16, 17))
STOP2 = lambda tom: B(SN={0: 'x', 20: 'g', 22: 'x'}, BD=S(0, 18), **{tom: S(16)})
STOP3 = B(SN={0: 'x', 22: 'g'}, BD=S(0))

BARS = {   # the sheet's bar numbers
  1: {'mr': 3},                          # bars 1-3: the guitar alone
  4: PICKUP,
  5: D24, 6: D24, 7: D24, 8: D24, 9: D24, 10: D24, 11: D24, 12: D24, 13: D24, 14: D24, 15: D2, 16: G(solid=(2,)),
  17: P, 18: P, 19: P, 20: P, 21: S4, 22: G(solid=(2,), CR=S(10)), 23: P, 24: P, 25: D2, 26: P, 27: D4, 28: P,
  29: P, 30: P, 31: P, 32: P, 33: G(solid=(2, 4)), 34: D2, 35: P, 36: P, 37: P, 38: P, 39: P,
  40: G(upto=2, RD=S(12, 18), BD=S(12, 18), T1=S(16), FT=S(20), SN=S(22)),
  41: STOP1, 42: STOP2('T1'), 43: STOP3, 44: CHORDS,
  45: D4, 46: D24, 47: P, 48: P, 49: P, 50: S4, 51: P, 52: D4,
  53: P, 54: P, 55: P, 56: TURN, 57: P, 58: S4, 59: P,
  60: G(upto=3, RD=S(18), BD=S(18), SN={18: 'x', 22: 'X'}, FT=S(20)),
  61: B(CR=S(0, 16), RD=S(6, 12), BD=S(0, 6, 12, 18), SN={4: 'g', 6: 'x', 10: 'g', 16: 'x', 22: 'x'}),
  62: G(upto=2, RD=S(12, 18), BD=S(12, 18), FT=S(14, 20, 22), T1=S(16)),
  63: G(dd=(4,), ride=(1, 2, 3), CR=S(0)), 64: G(dd=(4,), solid=(2,)),
  65: P, 66: P, 67: P, 68: S4,
  69: G(upto=3, RD=S(18), BD=S(18), SN=S(18)),
  70: B(CR=S(0), RD=S(6, 12, 18), BD=S(0, 6, 12, 18), SN={4: 'x', 10: 'x', 16: 'x', 20: 'g', 22: 'x'}),
  71: P, 72: D4, 73: P, 74: P, 75: P,
  76: G(upto=2, RD=S(12, 18), BD=S(12, 18), SN={16: 'x', 20: 'g', 22: 'x'}),
  77: STOP2('T1'), 78: STOP2('FT'), 79: STOP3, 80: CHORDS,
  81: P, 82: D2, 83: P, 84: P, 85: P, 86: P, 87: P, 88: S4,
  89: P, 90: P, 91: P, 92: P, 93: G(solid=(2, 4), CR=S(22)), 94: G(solid=(4,), ride=(1, 2, 3)),
  95: P, 96: P, 97: P, 98: P, 99: P, 100: TURN,
  101: P, 102: P, 103: P, 104: TURN, 105: P, 106: P, 107: P, 108: P, 109: P, 110: P,
  111: B(RD=S(0, 6, 12), BD=S(0, 6, 12), SN={4: 'g', 6: 'x', 10: 'x'}, T1=S(16, 18, 22)),
  112: B(RD=S(0), CR=S(6, 10), BD=S(0, 6, 10), FT=S(4)),
  # 96 steps (16ths too): the free-time bar without its empty first beat, and the last hit
  113: B(96, SN=S(18, 24, 48), T1=S(36, 60), FT=S(72)),
  114: B(96, CR=S(0), BD=S(0)),
}


def L(tr_, nl, en, a, b, **kw):
    out, prev = [], None
    for m in range(a, b + 1):
        if m not in BARS: continue           # inside the multi-bar rest
        bb = BARS[m]
        out.append({"sim": True} if (prev is not None and bb is prev) else dict(bb)); prev = bb
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', 1, 16),
  L('Kıta 1', 'Couplet 1', 'Verse 1', 17, 28),
  L('Kıta 2', 'Couplet 2', 'Verse 2', 29, 40),
  L('Kıta 3', 'Couplet 3', 'Verse 3', 41, 52),
  L('Gitar solosu 1', 'Gitaarsolo 1', 'Guitar solo 1', 53, 64),
  L('Gitar solosu 2', 'Gitaarsolo 2', 'Guitar solo 2', 65, 76),
  L('Kıta 4', 'Couplet 4', 'Verse 4', 77, 88),
  L('Kıta 5', 'Couplet 5', 'Verse 5', 89, 100),
  L('Çıkış', 'Outro', 'Outro', 101, 112),
  L('Son', 'Slot', 'Ending', 113, 114, sub=24),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 114, n
for l in lines:
    w = 96 if l.get('sub') == 24 else W
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == w, (l['name']['en'], k, len(v))
try:
    M = json.load(open('scripts/pride_and_joy_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "pride-and-joy", "cat": "sarki", "artist": "Stevie Ray Vaughan", "genre": "blues", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 6, "bpm": 80, "goal": 127, "songBpm": 127,
  "title": T("Pride and Joy", "Pride and Joy", "Pride and Joy"),
  "tip": T(
    "Teksas shuffle'ı: ride'da dörtlükler, kick her vuruşta, trampet 2 ve 4'te; her vuruşun son triplet notası trampette hayalet nota (parantezli, çok hafif). Bazı ölçülerde 2 ve 4'ün son notası çift (iki hayalet nota, sol-sol). Kıta 3 ve Kıta 4 duraklarla (stop-time) başlar. İstersen sol ayakla hi-hat'e her vuruşta bas. Önce yavaş çal; hayalet notalar sallanan hissi verir, sesleri ride'ı ve backbeat'i bastırmasın.",
    "Texas shuffle: kwarten op de ride, kick op elke tel, snare op 2 en 4; de laatste triool van elke tel is een ghost note op de snare (tussen haakjes, heel zacht). In sommige maten is de laatste noot van 2 en 4 dubbel (twee ghost notes, links-links). Couplet 3 en 4 beginnen met stops (stop-time). Speel als je wilt met je linkervoet de hi-hat op elke tel. Speel eerst langzaam; de ghost notes geven het swingende gevoel, maar mogen de ride en de backbeat niet overstemmen.",
    "Texas shuffle: quarters on the ride, kick on every beat, snare on 2 and 4; the last triplet of every beat is a ghost note on the snare (in brackets, very soft). In some bars the last note of 2 and 4 is doubled (two ghost notes, left-left). Verses 3 and 4 start with stops (stop-time). If you like, step the hi-hat with your left foot on every beat. Play it slowly first; the ghost notes give the swing, but keep them under the ride and the backbeat."),
  "ytq": "Stevie Ray Vaughan Pride and Joy",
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
        w = 96 if l.get('sub') == 24 else W; prev = None
        for b in l['bars']:
            if b.get('mr'): H += [[]] * b['mr']; continue
            bb = prev if b.get('sim') else b; prev = bb
            h = [[round(i * 4 / w, 3), 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            h += [[round(i * 4 / w, 3), 2] for k in ('SN', 'T1', 'FT') for i, c in enumerate(bb.get(k, '')) if c not in '-g']
            h += [[round(i * 4 / w, 3), 3] for k in ('RD', 'CR') for i, c in enumerate(bb.get(k, '')) if c != '-']
            H.append(h)
    json.dump(H, open('/tmp/pj_hits.json', 'w'))
