"""Dream On (Aerosmith): full song from the drum chart Alper sent (12 Dec 2026), written in play order.
The chart has no section names; the names here come from where the sung lines fall on the bars (lrclib times only).
% bars are {"sim": true} (they play the bar before, crash included). Repeats are written out.
Sync map (scripts/dream_on_map.json), measured from the official audio (89dGC8de0CA, Aerosmith channel, "Official audio",
album version 4:28) in the app's browser: the first guitar note (0.653 s) is bar 0, the ride comes in at 37.444 s = bar 12;
DP beat tracking from there (≈76 BPM rising to ≈81, the chart's 70 is too slow), every drum bar checked against the chart's
hits (all within ±20 ms); the stops' rest bars follow the guitar. Sung line starts (lrclib, times only) fall on bars 12, 32,
40, 53, 59 and 73.
Run from the repo root: python3 scripts/dream_on.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
RES = 16                                   # 4 beats x 4 sixteenths

def q(b, k=0): return (b - 1) * 4 + k      # beat b (1-4), its k-th 16th (0 = the beat, 2 = the &)

def bar(**parts):
    out = {}
    for k, v in parts.items():
        s = ['-'] * RES
        for i in v: s[i] = 'x'
        out[k] = ''.join(s)
    return out

B4 = [q(1), q(2), q(3), q(4)]
E8 = [q(b, k) for b in (1, 2, 3, 4) for k in (0, 2)]
SIM = {"sim": True}

RQ = bar(RD=B4)                                                        # ride on the quarter notes
TT = bar(T1=E8, FT=E8)                                                 # tom 1 + floor tom together, eighths
G  = bar(RD=E8, BD=[q(1), q(2, 2), q(3)], SN=[q(2), q(4)])            # the groove: kick 1, 2&, 3; snare 2 and 4
CS = bar(CR=[0], BD=[0])                                               # stop: crash + kick on 1
CQ = bar(CR=B4, BD=B4)                                                 # crash + kick on every beat
F1 = bar(RD=[q(1), q(2)], T1=[q(2, 3), q(3)], FT=[q(3, 2), q(4)], SN=[q(4, 2)])
F2 = bar(T1=[q(1), q(1, 1), q(3, 1), q(3, 2)], T2=[q(1, 3), q(2), q(3, 3), q(4)], FT=[q(2, 2), q(2, 3), q(4, 1), q(4, 2)])
F3 = bar(CR=[q(1), q(2)], BD=[q(1), q(2)], FT=[q(3), q(3, 1), q(3, 2), q(3, 3), q(4), q(4, 1), q(4, 2)])

def L(tr_, nl, en, bars):
    return {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}

lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 12}]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [RQ, RQ] + [SIM] * 8 + [TT, TT]),
  L('Ön nakarat', 'Pre-chorus', 'Pre-chorus', [G, G, G, G]),
  L('Ara 1', 'Tussenstuk 1', 'Interlude 1', [CS, {"mr": 3}]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [RQ] + [SIM] * 6 + [F1]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [G, SIM, SIM, SIM, TT, TT]),
  L('Ara 2', 'Tussenstuk 2', 'Interlude 2', [CS, {"mr": 6}]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [G, SIM, SIM, SIM, TT, TT]),
  L('“Dream on”', '“Dream on”', '“Dream on”', [G, SIM, CQ, F2, G, SIM, CQ, F3, G, SIM, SIM, SIM, TT, TT]),
  L('Son nakarat', 'Laatste refrein', 'Last chorus', [G] + [SIM] * 7 + [TT, TT, CS]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 84, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == RES, (l['name']['en'], k, len(v))
ex = {
  "id": "dream-on", "cat": "sarki", "artist": "Aerosmith", "genre": "rock", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 4, "bpm": 72, "goal": 78, "songBpm": 78,
  "title": T("Dream On", "Dream On", "Dream On"),
  "tip": T(
    "Davul uzun bir gitar girişinden sonra ride’da dörtlüklerle girer. Nakaratlarda ride sekizlik, kick 1, 2’nin &’i ve 3’te, trampet 2 ve 4. Yükselişlerde tom 1 ile yer tomu birlikte sekizlik çalar. Duraklarda (crash + kick) sus ölçülerini sayarak bekle.",
    "Na een lang gitaarintro komen de drums binnen met kwarten op de ride. In de refreinen de ride in achtsten, kick op 1, de en van 2 en 3, snare op 2 en 4. In de opbouw spelen tom 1 en de floor tom samen achtsten. Bij de stops (crash + kick) tel je de rustmaten af.",
    "After a long guitar intro the drums come in with quarter notes on the ride. In the choruses the ride plays eighths, the kick 1, the & of 2 and 3, the snare 2 and 4. In the build-ups tom 1 and the floor tom play eighths together. At the stops (crash + kick) count the rest bars."),
  "ytq": "Aerosmith Dream On",
  "yt": {"id": "89dGC8de0CA", "map": json.load(open('scripts/dream_on_map.json'))},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars')
