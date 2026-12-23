"""Herbie Hancock - Cantaloupe Island (Empyrean Isles, 1964; Alper sent a drum-transcription video, 23 Dec 2026; the video,
its channel and the transcriber are not named on the site). The video shows the score up to bar 93 (the start of the
piano solo; the rest is in the transcriber's paid PDF), so the song here is those 93 bars: intro, two themes, three
trumpet-solo choruses and the first eight bars of the piano solo. The record goes on after that without notation.
How it was read: the video's frames in the app's browser, every system drawn at full resolution and read bar by bar.
The sheet's signs (jazz notation): x above the top line = ride cymbal (8ths all through), x on the top line with "o" =
open hi-hat (the hits on 4), x below the staff = hi-hat with the foot (1, 2, 3, 4 from the second theme on), x on a
ledger line = crash (bar 85), notes in brackets = ghost notes, "z" on a stem = buzz stroke (written as a plain snare
note here), "z" over a dotted quarter = press roll into the next hit (bars 46-48, 78-79: written as snare 16ths).
Form (16-bar choruses: 8 bars groove, 4 bars hits, 4 bars groove): pickup 1, intro 2-5, theme 6-21, theme 22-37,
trumpet solo 38-53, 54-69, 70-85, piano solo 86-93.
Sync: album audio otFVFLtRF_s ("Cantaloupe Island (Remastered 1999/Rudy Van Gelder Edition)", Herbie Hancock,
"Provided to YouTube by Universal Music Group", 5:34), map in scripts/cantaloupe_island_map.json, measured from the record
in the app's browser on Alper's Mac (in-page capture, recorder delay 0.3709 s measured at 60 s; DP beat tracking, one
point a bar). The tracker locked onto the offbeats (snare on 2&, ride eighths); the downbeat is half a beat later: there
the written hits of bars 14-17 and 46-49 (kick on 1 and 2&) sit on the record's strongest onsets, and kick and snare
score best (per 8-bar window -17..0 ms, -6 ms taken off). Pickup snare at 0.65 s, bar 2 at 0.91 s; ~110-118 BPM.
Run from the repo root: python3 scripts/cantaloupe_island.py (safe to run twice), then musescore.py apply,
song_levels.py --write, levels6.py, easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
YT = 'otFVFLtRF_s'


def mk(w):
    def bar(**parts):
        out = {}
        for k, v in parts.items():
            if not v: continue
            s = ['-'] * w
            for i, c in v.items(): s[round(i * w / 16)] = c
            out[k] = ''.join(s)
        return out
    return bar


bar16, bar24 = mk(16), mk(96)
R8 = tuple(range(0, 16, 2))
FOOT = (0, 4, 8, 12)


def S(*steps, c='x'):
    """steps: 6 or (6, 'g')"""
    return {(s[0] if isinstance(s, tuple) else s): (s[1] if isinstance(s, tuple) else c) for s in steps}


def G(bd, sn, rd=R8, hf=(), w=16, **kw):
    b = bar24 if w == 96 else bar16
    parts = dict(RD=rd if isinstance(rd, dict) else S(*rd), BD=S(*bd) if not isinstance(bd, dict) else bd,
                 SN=S(*sn) if not isinstance(sn, dict) else sn, HF=S(*hf))
    parts.update(kw)
    return b(**parts)


g = lambda s: (s, 'g')
F = lambda bd, sn, **kw: G(bd, sn, hf=FOOT, **kw)          # groove with the hi-hat foot on every beat
HITA = lambda w=16: G((0, 6), (), rd={0: 'X', 4: 'x', 6: 'X', 10: 'x'}, HH={12: 'o'}, w=w)   # open hi-hat on 4
HITB = lambda w=16: G((0, 6), {12: 'X'}, rd={0: 'X', 4: 'x', 6: 'X', 10: 'x'}, w=w)           # snare on 4
HITR = lambda w=16: G((0, 6), (10, 11, 12, 13, 14, 15), rd={0: 'X', 4: 'x', 6: 'X'}, w=w)     # roll into the next hit
RD9 = {0: 'x', 2: 'x', 4: 'x', 6: 'x', 8: 'x', 9: 'X', 12: 'x', 14: 'x'}                     # ride accent on 3e

A2, A3, A4, A5 = (G((0, 2, 12), (6, g(14), g(15))), G((0, 2, 10, 12), (6, g(14), g(15))),
                  G((0, 2, 12), (6, 14)), G((0, 2, 10), (6, 14)))
INTRO = [bar16(SN=S(14)), A2, A3, A4, A5]
THEME1 = [A2, A3, A4, A5, G((0, 2, 12), (6, g(14))), A3, A3, G((0, 2, 8, 10), (6, g(14))),
          HITA(), HITA(), HITA(), HITB(),
          G((0,), (6, g(12), 14)), G((0, 2), (6, g(12), 14)), G((0, 2), (6, g(14), g(15))), G((0, 2), (6, g(12), g(14)))]
F1 = F((0, 2), (6, g(12), 14))
THEME2 = [F1, F1, F1, F1, F1,
          F((0, 2, 10), (6, 12, g(14), g(15))),
          F((0, 2, 9), (6, 12, g(14), g(15)), rd=RD9),
          G((0, 2, 10), (6, g(12)), rd=(0, 2, 4, 6, 8, 10, 12), hf=(0, 4), HH={14: 'o'}),
          HITA(), HITA(), HITA(), G((0, 6), (12,), rd={0: 'X', 4: 'x', 6: 'X'}),
          F((0, 12), (6, g(14))), F((0, 2, 12), (6, g(14))), F((0, 2, 12), (6, 14)), F((0, 2, 14), (6, 12))]
T41, T44 = F((0, 2, 10), (6, 12, 14)), F((0, 2, 10), (6, 14))
SOLO1 = [F((0, 2, 10, 12), (6, g(14))), F((0, 2, 10), (6, g(12), g(14), g(15))), F((0, 2, 10), (6, 12, g(14), g(15))),
         T41, T41, F((0, 2, 8, 10), (6, 14)), T44, T44,
         HITR(), HITR(), HITR(), G((0, 6), (), rd={0: 'X', 4: 'x', 6: 'X', 10: 'x', 12: 'x'}, T1=S(14)),
         F((0,), (6, g(12), 14)), F((0, 2), (6, g(12), 14)), F((0, 2, 8, 10), (6, g(12), 14)), F((0, 2, 10, 12), (6, 14))]
W = 96
T55 = F((0, 2, 10), (6, g(12), 14), w=W)
ACC = {0: 'X', 2: 'X', 4: 'x', 6: 'x', 8: 'x', 10: 'X', 12: 'x', 14: 'x'}
T58 = F((0, 2, 10), (6, 14), rd=ACC, w=W)
T66 = F((0, 2), (6, g(12), 14), w=W)
SOLO2 = [F((0, 2, 10, 12), (6, 14), w=W), T55, T55,
         G((0, 2, 8, 12), (5, 10, 14), rd={0: 'x', 2: 'x', 4: 'x', 5: 'X', 8: 'x', 10: 'x', 12: 'x', 14: 'x'}, hf=(0, 4), w=W),
         T58, T58, T58, T58,
         # sextuplet on the snare on 4, then 16ths on tom 1, then on the floor tom
         G((0, 6), {12 + i * 2 / 3: 'x' for i in range(6)}, rd={0: 'X', 4: 'x', 6: 'X', 10: 'x'}, w=W),
         G((0, 6), (), rd={0: 'X', 4: 'x', 6: 'X'}, T1=S(10, 11, 12, 13, 14, 15), w=W),
         G((0, 6), (), rd={0: 'X', 4: 'x', 6: 'X'}, FT=S(10, 11, 12, 13, 14, 15), w=W),
         G((0, 6), {12: 'X'}, rd={0: 'X', 4: 'x', 6: 'X'}, w=W),
         T66, T66, F({0: 'x', 2: 'x', 12: 'g'}, (6, 14), w=W), F((0, 2), (6, 14), w=W)]
T70 = F((0, 2, 10), (6, g(12), 14))
SOLO3 = [T70, F((0, 2, 10), (g(4), 6, g(12), 14)), T70,
         F((0, 6, 10), (3, 8, g(12), 14), rd={0: 'x', 2: 'x', 3: 'X', 6: 'x', 8: 'x', 10: 'x', 12: 'x', 14: 'x'}),
         F((0, 2), (6, 12, 14, 15)), F((0, 2, 10), (6, g(12), 14)), F((0, 2, 8, 10), (6, g(12), 14)), F((0, 2, 10), (6, 14)),
         HITR(), HITR(), G((0, 6), (10, 11, 12, 13, 14, 15), rd={0: 'X', 4: 'x'}, HH={6: 'o'}), HITB(),
         G((0, 8, 10), (6, g(12), 14)), G((0, 2, 8, 10), (6, g(12), 14)), G((0, 2, 8, 10), (6, g(12), 14)),
         G((0, 2, 8, 10), (6,), rd=(0, 2, 4, 6, 8, 10, 12), CR=S(14))]
T88 = F((0, 2, 9), (6, 12, g(14), g(15)), rd=RD9)
PIANO = [G((0, 2, 10), (6, g(12), 14)), F((0, 2, 10), (6, 14)), T88,
         F((0, 2, 13), (4, g(6), g(7), g(12), 15)), F((0, 2, 12), (6, 14)), T88,
         F((0, 2, 8, 10), (g(6), g(7), g(12), 15)), F((0, 2, 10), (6, g(12), 14))]


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', INTRO),
  L('Tema 1', 'Thema 1', 'Theme 1', THEME1),
  L('Tema 2', 'Thema 2', 'Theme 2', THEME2),
  L('Trompet solosu 1', 'Trompetsolo 1', 'Trumpet solo 1', SOLO1),
  L('Trompet solosu 2', 'Trompetsolo 2', 'Trumpet solo 2', SOLO2, sub=24),
  L('Trompet solosu 3', 'Trompetsolo 3', 'Trumpet solo 3', SOLO3),
  L('Piyano solosu', 'Pianosolo', 'Piano solo', PIANO),
]
n = sum(len(l['bars']) for l in lines); assert n == 93, n
for l in lines:
    w = 96 if l.get('sub') == 24 else 16
    for b in l['bars']:
        for k, v in b.items():
            if k != 'sim': assert len(v) == w, (l['name']['en'], k, len(v))
try:
    M = json.load(open('scripts/cantaloupe_island_map.json'))
except FileNotFoundError:
    M = None
ex = {
  "id": "cantaloupe-island", "cat": "sarki", "artist": "Herbie Hancock", "genre": "jazz", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 4, "bpm": 80, "goal": 113, "songBpm": 113,
  "title": T("Cantaloupe Island", "Cantaloupe Island", "Cantaloupe Island"),
  "tip": T(
    "Düz sekizlik caz-funk groove'u: ride'da sekizlikler, kick 1 ve 1'in “ve”sinde, trampet 2'nin “ve”sinde, 4'te sık sık hayalet notalar. İkinci temadan itibaren hi-hat'i ayakla her vuruşta çal. Her 16 ölçünün ortasında 4 ölçülük vuruşlar var (ride'da 1, 2 ve 2'nin “ve”si; 4'te açık hi-hat, trampet ya da trampet/tom 16'lıkları). Nota piyano solosunun ilk 8 ölçüsünde bitiyor, kayıt devam ediyor.",
    "Straight-eighth jazzfunkgroove: achtsten op de ride, kick op 1 en 1-en, snare op 2-en, vaak ghostnotes op 4. Vanaf het tweede thema de hi-hat met de voet op elke tel. Midden in elke 16 maten zitten 4 maten accenten (ride op 1, 2 en 2-en; op 4 open hi-hat, snare of zestienden op snare/toms). De noten stoppen na de eerste 8 maten van de pianosolo, de plaat gaat door.",
    "A straight-eighth jazz-funk groove: eighths on the ride, kick on 1 and the “and” of 1, snare on the “and” of 2, often ghost notes on 4. From the second theme on, the hi-hat foot on every beat. In the middle of every 16 bars there are 4 bars of hits (ride on 1, 2 and the “and” of 2; on 4 an open hi-hat, a snare, or 16ths on snare/toms). The notation ends after the first 8 bars of the piano solo; the record goes on."),
  "ytq": "Herbie Hancock Cantaloupe Island",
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

if '--rows' in __import__('sys').argv:
    out = []
    for l in lines:
        w = 96 if l.get('sub') == 24 else 16; prev = None
        for b in l['bars']:
            bb = prev if b.get('sim') else b; prev = bb
            def row(keys):
                s = ['0'] * 16
                for k in keys:
                    for i, c in enumerate(bb.get(k, '')):
                        if c != '-': s[min(15, round(i * 16 / w))] = '1'
                return ''.join(s)
            out.append(row(['BD']) + row(['SN', 'T1', 'T2', 'FT']) + row(['RD', 'HH', 'CR']))
    open('/tmp/cant_rows.txt', 'w').write(json.dumps(out, separators=(',', ':')))
