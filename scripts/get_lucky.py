"""Daft Punk - Get Lucky (feat. Pharrell Williams and Nile Rodgers), album version (Random Access Memories, 2013, 6:09).
Read from a drum-cover video with the score under it (23 Dec 2026, my own pick for the disco lesson; the video, its
channel and the transcriber are not named on the site).
How it was read: the video's frames were taken in the app's browser (canvas copy, 1920x1080); the score is one line at
the bottom that scrolls, the bar being played is shaded yellow; each bar was cut out at the time it is played and
tiled with its number (15 bars a picture), then the unusual bars at full size.
The sheet (177 bars, 116 BPM; bar 59 is a 3/4 bar, its own line here): x above the top line = hi-hat, circled x =
open hi-hat, x below the staff = hi-hat foot, bracketed x on a ledger line = crash (each new phrase), triangle on the
top line = finger clicks (the breakdown), triangle on the snare line = clap. The kit plays neither: here they are a
cross-stick (c) on 2 and 4, the way a drummer covers them.
The grooves: four on the floor with eighths on the hi-hat and a sixteenth on 4-a (G), the same with an open hi-hat at
the end of the 4th and 8th bar of each phrase (G2, G3); the robot part has sixteenths on the hi-hat, no hi-hat on the
snare, and two kick figures in beat 1 (K2, K3).
Sync: the official album audio 4D7u5KF7SP8 ("Get Lucky (feat. Pharrell Williams and Nile Rodgers)", Daft Punk - Topic,
"Provided to YouTube by Columbia", 6:09; the "Official Audio" on the Daft Punk channel is the 4:09 radio edit), map in
scripts/get_lucky_map.json, measured from the record in the app's browser (in-page capture, recorder delay 0.3705 s).
Section names: scripts/get_lucky_plan.json (from where the record's sung lines fall, lrclib timestamps only).
Run from the repo root: python3 scripts/get_lucky.py (safe to run twice), then the song pipeline (CLAUDE.md)."""
import json, sys
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
YT = '4D7u5KF7SP8'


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


Q4 = (0, 4, 8, 12)
H16 = (0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15)          # sixteenths, none on the snare
G = B(HH=S(0, 2, 4, 6, 8, 10, 12, 14, 15), SN=S(4, 12), BD=S(*Q4))
G2 = B(HH={**S(0, 2, 4, 6, 8, 9, 10, 12), 14: 'o'}, SN=S(4, 12), BD=S(*Q4))
G3 = B(HH={**S(0, 2, 4, 6, 8, 13), 10: 'o', 14: 'o'}, SN=S(4, 12), BD=S(*Q4), HF=S(12))
G3b = B(HH={**S(0, 2, 4, 6, 8, 9, 13), 10: 'o', 14: 'o'}, SN=S(4, 12), BD=S(*Q4), HF=S(12))
C = B(CR=S(0), HH=S(2, 4, 6, 8, 10, 12, 14, 15), SN=S(4, 12), BD=S(*Q4), HF=S(0))
C16 = B(CR=S(0), HH=S(*H16[1:]), SN=S(4, 12), BD=S(0, 1, 2, 4, 8, 12, 15), HF=S(0))
K2 = B(HH=S(*H16), SN=S(4, 12), BD=S(0, 2, 4, 8, 12))
K3 = B(HH=S(*H16), SN=S(4, 12), BD=S(0, 1, 2, 4, 8, 12, 15))
E16 = B(HH={**S(0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 13), 14: 'o'}, SN=S(4, 12), BD=S(0, 1, 2, 4, 8, 12))
CL = B(HH=S(0, 2, 4, 6, 8, 10, 12, 14), SN=S(4, 12, c='c'), BD=S(*Q4))       # the claps: cross-stick
SNAP = B(SN=S(4, 12, c='c'))                                                     # finger clicks: cross-stick
SNAP1 = B(SN=S(4, 12, c='c'), HF=S(0))
FILL88 = B(SN={4: 'c', 12: 'x'}, HH={8: 'x', 10: 'o', 13: 'x', 14: 'o'}, BD=S(12), HF=S(12))
END = B(HF=S(0))
B59 = B(HH=S(0, 2, 4, 6, 8, 10, 11), SN=S(0, 8), BD=S(0, 4, 8))                # 3/4: beats 2-4 of G

PH = [C, G, G, G2, G, G, G, G3]                  # the eight-bar phrase
BARS = {}
for s in (1, 9, 17, 25, 33, 41, 49, 65, 153, 161, 169):
    for k, b in enumerate(PH): BARS[s + k] = b
BARS[32] = G3b
BARS.update({57: C, 58: G, 59: B59, 60: G2, 61: G, 62: G, 63: G, 64: G3b})
BARS.update({73: C, 74: G, 75: G, 76: G2})
BARS[77] = SNAP1
for m in range(78, 88): BARS[m] = SNAP
BARS[88] = FILL88
for k, b in enumerate([C, G, G, G2, G, G, G, G3, G, G, G, G3]): BARS[89 + k] = b
for r in range(11):
    for k, b in enumerate([C16, K2, K3, E16]): BARS[101 + 4 * r + k] = b
for m in range(145, 152): BARS[m] = CL
BARS[152] = G3
BARS[177] = END
assert sorted(BARS) == list(range(1, 178)), [m for m in range(1, 178) if m not in BARS]

try:
    PLAN = json.load(open('scripts/get_lucky_plan.json'))    # [[section name tr, nl, en, [sheet bars...]], ...]
except FileNotFoundError:
    PLAN = None
try:
    M = json.load(open('scripts/get_lucky_map.json'))
except FileNotFoundError:
    M = None


def L(names, ms, **kw):
    out, prev = [], None
    for m in ms:
        if m == 0: out.append({'mr': 1}); prev = None; continue
        bb = BARS[m]
        out.append({"sim": True} if (prev is not None and bb is prev) else dict(bb)); prev = bb
    r = dict({"name": T(*names), "bars": out}, **kw)
    if 59 in ms: r['ts'] = '3/4'
    return r


lines = [L(p[:3], p[3]) for p in PLAN] if PLAN else [L(('Albüm', 'Album', 'Album'), list(range(1, 178)))]
n = sum(b.get('mr', 1) for l in lines for b in l['bars'])
for l in lines:
    R = 12 if l.get('ts') == '3/4' else 16
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == 16, (l['name']['en'], k, len(v))
ex = {
  "id": "get-lucky", "cat": "sarki", "artist": "Daft Punk", "genre": "funk", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 4, "bpm": 80, "goal": 116, "songBpm": 116,
  "title": T("Get Lucky", "Get Lucky", "Get Lucky"),
  "tip": T(
    "Disko: kick her vuruşta (four on the floor), trampet 2 ve 4'te, hi-hat sekizlik ve 4'ün “a”sında bir onaltılık. Her sekiz ölçülük cümlenin başında crash; 4. ve 8. ölçünün sonunda açık hi-hat. Robot bölümünde (“We've come too far”) hi-hat onaltılık çalar, trampet vuruşunda hi-hat yok; 1. vuruşta kick iki ya da üç onaltılık. Kayıttaki alkış ve parmak şıklatmalarını cross-stick'le çal. Önce yavaş, kick'i dümdüz tut.",
    "Disco: kick op elke tel (four on the floor), snare op 2 en 4, achtsten op de hi-hat en een zestiende op de “a” van 4. Aan het begin van elke zin van acht maten een crash; aan het eind van de 4e en 8e maat een open hi-hat. In het robotdeel (“We've come too far”) speelt de hi-hat zestienden, zonder hi-hat op de snaretel; op tel 1 twee of drie zestienden op de kick. De klappen en vingerknippen van de plaat speel je als cross-stick. Speel eerst langzaam, met een kaarsrechte kick.",
    "Disco: kick on every beat (four on the floor), snare on 2 and 4, eighths on the hi-hat plus a sixteenth on the “a” of 4. A crash at the start of every eight-bar phrase; an open hi-hat at the end of the 4th and 8th bar. In the robot part (“We've come too far”) the hi-hat plays sixteenths, leaving out the snare beats, and beat 1 has two or three sixteenths on the kick. Play the record's claps and finger clicks as a cross-stick. Play it slowly first, keeping the kick dead straight."),
  "ytq": "Daft Punk Get Lucky",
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
if '--dry' not in sys.argv:
    json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', (M[0], M[-1]) if M else None)

if '--hits' in sys.argv:      # per bar of the play order: [beat position (0-4), kind] (1 kick, 2 snare, 3 cymbal)
    H = []
    for l in lines:
        prev = None
        for b in l['bars']:
            if b.get('mr'): H += [[]] * b['mr']; continue
            bb = prev if b.get('sim') else b; prev = bb
            h = [[i / 4, 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            h += [[i / 4, 2] for i, c in enumerate(bb.get('SN', '')) if c not in '-gc']
            h += [[i / 4, 3] for k in ('HH', 'CR') for i, c in enumerate(bb.get(k, '')) if c != '-']
            H.append(h)
    json.dump(H, open('/tmp/gl/hits.json', 'w'))
