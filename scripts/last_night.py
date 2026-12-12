"""Last Nite (The Strokes): full song from the PDF drum chart Alper sent (12 Dec 2026; the source's name stays off the site),
written in play order (repeats, voltas and the D.S. al Coda opened up), 167 bars, eighth grid.
The chart is written at quarter = 205 (hi-hat on quarter notes); the album plays it at ≈208.
Form, as the chart's road map gives it and as the album plays it (sung lines from lrclib, times only, fall at bars 24, 44,
54, 70, 114, 130): intro 4 (3 bars of guitar + snare pickup on 3& and 4), band 20, verse 1 20 (the chart's segno
"chorus", two-bar kick figure 1-3-4& / 1&-3), pre-chorus 10 (the chart's "verse"), chorus 16 (half-open hi-hat; the
chart's "pre chorus"), D.S.: verse 2 20, then the coda: bridge 12 (4 bars without hi-hat, flams on the snare, then half-open
hi-hat), guitar solo 12, chorus 2 16 (4th volta: flam on 1 and stop), verse 3 20, outro 17 (ends with a flam on 1).
The section names are ours, by what each part does in the song; the chart labels them differently.
Sync: album audio phDGgIvwAmw ("Provided to YouTube by RCA Records Label", Is This It, 3:14). Guitar alone from 0.532 s
(bar 0), drums at 5.09 s (bar 4). Beat tracking through the whole song (≈208 BPM, drifting ±40 ms from a straight line),
map one point per bar from a local fit of the tracked beats; checked bar by bar against the quarter-note hits (median
3 ms, p90 9 ms). Kick shapes confirm the sections: 1-3-4& / 1&-3 in the verses, 1-2&-3& in the chorus and the bridge,
the chorus-2 stop at bar 129, the final flam at bar 166 (192.02 s).
Run from the repo root: python3 scripts/last_night.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
MAP = json.load(open('scripts/last_night_map.json'))

def bar(**k):
    return dict(k)

Q, QH = "x-x-x-x-", "h-h-h-h-"                       # hi-hat on quarters: closed / half-open
BS = "--x---x-"                                      # snare 2 and 4
A    = bar(HH=Q,  SN=BS, BD="x---x---")              # kick 1, 3
B    = bar(HH=Q,  SN=BS, BD="x--x-x--")              # kick 1, 2&, 3&
C1   = bar(HH=Q,  SN=BS, BD="x---x--x")              # kick 1, 3, 4&
C2   = bar(HH=Q,  SN=BS, BD="-x--x---")              # kick 1&, 3
Ah   = bar(HH=QH, SN=BS, BD="x---x---")
Bh   = bar(HH=QH, SN=BS, BD="x--x-x--")
C1h  = bar(HH=QH, SN=BS, BD="x---x--x")
C2h  = bar(HH=QH, SN=BS, BD="-x--x---")
Af   = bar(HH="x-x-x---", SN="--x---f-", BD="x---x---")   # flam on 4 into the chorus
BR1  = bar(SN="--f---f-", BD="x--x-x--")             # bridge: no hi-hat, flams on 2 and 4
BR2  = bar(SN="--f---f-", BD="-x--x---")
X4   = bar(HH=QH, SN="x-x-x-x-", BD="x-x-x-x-")      # snare and kick on every beat
PICK = bar(SN="-----xx-")                            # pickup: snare on 3& and 4
STOP = bar(SN="f-------")                            # flam on 1, then nothing
SIM = {"sim": True}

def L(tr_, nl, en, bars):
    return {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}

verse = ([C1, C2] * 3 + [A, SIM, SIM, SIM]) * 2
lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 3}, PICK]),
  L('Grup girer', 'De band komt erbij', 'Band comes in', [A, B] * 9 + [Ah, Bh]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', verse),
  L('Ön nakarat', 'Pre-refrein', 'Pre-chorus', [C1, C2] * 3 + [A, SIM, SIM, Af]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [Ah, Bh] * 8),
  L('Kıta 2', 'Couplet 2', 'Verse 2', verse),
  L('Köprü', 'Brug', 'Bridge', [BR1, BR2, BR1, BR2] + [Bh, C2h] * 4),
  L('Gitar solosu', 'Gitaarsolo', 'Guitar solo', [A] + [SIM] * 11),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [Ah, Bh] * 7 + [Ah, STOP]),
  L('Kıta 3', 'Couplet 3', 'Verse 3', verse),
  L('Çıkış', 'Outro', 'Outro', [A, SIM, SIM, SIM, C1h, C2h, C1h, C2h, Ah, SIM, X4, SIM, A, B, A, Bh, STOP]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 167, n
assert len(MAP) == n + 1, len(MAP)
ex = {
  "id": "last-nite", "cat": "sarki", "artist": "The Strokes", "genre": "rock", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 2, "bpm": 150, "goal": 208, "songBpm": 208,
  "title": T("Last Nite", "Last Nite", "Last Nite"),
  "tip": T(
    "Hızlı bir şarkı (≈208): hi-hat dörtlük, trampet 2 ve 4. Kıtalarda iki ölçülük kick figürü döner: 1, 3, 4& / 1&, 3. Nakaratta hi-hat yarı açık, kick 1, 2&, 3&. Köprüde hi-hat yok, trampette flam'lar. Şarkı 1'de bir flam'la biter. Yavaş başla, tempoyu yavaş yavaş artır.",
    "Een snel nummer (≈208): hi-hat in kwarten, snare op 2 en 4. In de coupletten keert een kickfiguur van twee maten terug: 1, 3, 4& / 1&, 3. In het refrein een halfopen hi-hat, kick op 1, 2& en 3&. In de brug geen hi-hat, flams op de snare. Het nummer eindigt met een flam op 1. Begin langzaam en verhoog het tempo stap voor stap.",
    "A fast song (≈208): quarter notes on the hi-hat, snare on 2 and 4. The verses keep coming back to a two-bar kick figure: 1, 3, 4& / 1&, 3. In the chorus a half-open hi-hat, kick on 1, 2& and 3&. In the bridge no hi-hat, flams on the snare. The song ends with a flam on 1. Start slow and raise the tempo step by step."),
  "ytq": "The Strokes Last Nite",
  "yt": {"id": "phDGgIvwAmw", "map": [[i, t] for i, t in enumerate(MAP)]},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars', len(MAP), 'map points')
