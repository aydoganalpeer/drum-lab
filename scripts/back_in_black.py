"""Back in Black (AC/DC): full song from the drum chart Alper sent (12 Dec 2026), written in play order.
The fine grid (sub 24 = 24 steps a beat) is used because the solo's last bar ends on a 32nd-note pickup and the next bar
opens with quarter-note triplets. % bars are {"sim": true}. The outro (a repeat with no count) is written out as the album
plays it until the fade: three times and half of a fourth. Different id from the kids' song `back-in-black` (that one is a short loop), same album audio.
Sync map (scripts/back_in_black_map.json), measured from the album audio (9vWNauaZAgg) in the app's browser: the count-off's
hi-hat quarters (bar 0 at 0.57 s, bar 1 at 3.247 s), the first crash at 5.905 s = bar 2; DP beat tracking (≈90 BPM, ≈92 from
verse 2, ≈97 in the bridge, ≈92.5 in the outro), every bar checked against the chart's hits (median 5 ms); the riff bars match
clearly better at this phase than 2 beats off. Agrees with the kids' song map (bars 0-27). Sung lines (lrclib, times only)
start on bars 10, 18, 22, 34, 38, 58, 62; the vocals end at bar 84 (outro).
Run from the repo root: python3 scripts/back_in_black.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
RES = 96

def q(b, k=0): return (b - 1) * 24 + k * 6          # beat b, its k-th 16th
def t32(b, k): return (b - 1) * 24 + k * 3          # beat b, its k-th 32nd
def qt(k): return k * 16                            # k-th quarter-note triplet of beats 1-2

def bar(**parts):
    out = {}
    for k, v in parts.items():
        s = ['-'] * RES
        for i in v:
            if isinstance(i, tuple): s[i[0]] = i[1]
            else: s[i] = 'x'
        out[k] = ''.join(s)
    return out

E8 = [q(b, k) for b in (1, 2, 3, 4) for k in (0, 2)]
SIM = {"sim": True}
F = lambda i: (i, 'f')                              # flam

CD = bar(HH=[q(1), q(2), q(3), q(4)])                                          # count-off on the hi-hat
CG = bar(CR=[0], HH=E8[1:], BD=[q(1), q(3)], SN=[q(2), q(4)])                  # crash + the basic beat
G  = bar(HH=E8, BD=[q(1), q(3)], SN=[q(2), q(4)])
RA = bar(HH=[q(1), q(1, 2), q(2, 1), q(3), q(3, 3)], SN=[q(2), q(2, 3), q(3, 2), q(4, 1), q(4, 2)],
         BD=[q(1), q(2, 1), q(3), q(3, 3)])                                    # the riff bar
RA16 = bar(HH=[q(1), q(1, 2), q(2, 1), q(3), q(3, 3)], SN=[q(2), q(2, 3), q(3, 2), q(4, 1), q(4, 2), q(4, 3)],
           BD=[q(1), q(2, 1), q(3), q(3, 3)])
RB = bar(HH=[q(1), q(1, 2), q(2, 1)], CR=[q(3), q(3, 3), q(4, 2)], SN=[q(2), q(2, 3), q(3, 2), q(4, 1)],
         BD=[q(1), q(2, 1), q(3), q(3, 3), q(4, 2)])
CK = bar(CR=[0], HH=E8[1:], BD=[q(1), q(3), q(3, 2), q(4, 2)], SN=[q(2), q(4)])
HT = bar(CR=[q(1), q(1, 3), q(2, 2)], BD=[q(1), q(1, 3), q(2, 2)], SN=[F(q(4))])      # the "Back in black" hits
CX = bar(CR=[0], HH=E8[1:6], BD=[q(1), q(3), q(3, 2)], SN=[q(2), F(q(4)), F(q(4, 2))])
S4 = bar(HH=[q(1), q(1, 2), q(2), q(3, 2), q(4)], CR=[q(2, 2), q(3), q(4, 2)], BD=[q(1), q(2, 2), q(3), q(4, 2)], SN=[q(2), q(4)])
S2 = bar(HH=E8, BD=[q(1), q(3), q(4, 2)], SN=[q(2), q(4)])
S3 = bar(CR=[q(1), q(3)], HH=[q(1, 2), q(2), q(2, 2), q(3, 2), q(4), q(4, 2)], BD=[q(1), q(2, 2), q(3), q(4, 2)], SN=[q(2), q(4)])
SE = bar(CR=[q(1), q(3), q(3, 3), q(4, 2)], HH=[q(1, 2), q(2), q(2, 2)], SN=[q(2), t32(4, 7)], BD=[q(1), q(2, 2), q(3), q(3, 3), q(4, 2)])
PT = bar(SN=[0, q(4)], CR=[qt(1), qt(2), q(3)], BD=[qt(1), qt(2), q(3)], HH=[q(3, 2), q(4), q(4, 2)])   # quarter-note triplets
B1 = bar(CR=[0], BD=[0], SN=[F(q(4, 2))])
B2 = bar(CR=[q(1), q(3), q(3, 3), q(4, 2)], SN=[q(2, 3), q(3, 2), q(4, 1)], BD=[q(1), q(3), q(3, 3), q(4, 2)])
BS = bar(CR=[q(1), q(2), q(3), q(4, 2)], HH=[q(1, 2), q(2, 2), q(3, 2), q(4)], SN=[q(2), q(3), q(4)], BD=[q(1), q(2), q(3), q(4, 2)])
BS2 = bar(CR=[q(1), q(2), q(3), q(4, 2)], HH=[q(1, 2), q(2, 2), q(3, 2), q(4)], SN=[q(1), q(2), q(3), q(4)], BD=[q(1), q(2), q(3), q(4, 2)])
FL = bar(CR=[q(1), q(2)], HH=[q(1, 2), q(2, 2), q(3)], SN=[q(1), q(2), q(3), q(3, 2), q(3, 3), q(4)], BD=[q(1), q(2), q(3)],
         T1=[q(4, 1)], FT=[q(4, 2), q(4, 3)])
E1 = bar(CR=[0], HH=E8[1:], BD=[q(1), q(3), q(3, 2)], SN=[q(2), q(4), q(4, 2)])
E2 = bar(CR=[q(1), q(1, 3), q(2, 2)], BD=[q(1), q(1, 3), q(2, 2)], SN=[F(q(3)), F(q(4))])
E3 = bar(CR=[0], BD=[0])
E4 = bar(SN=[F(q(3)), q(3, 3), q(4)], BD=[q(4, 2)])

def L(tr_, nl, en, bars):
    return {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}

verse = [CG, G, SIM, RA, CG, G, SIM, RA16]
pre = [CG, SIM, SIM, SIM]
cho = [SIM, SIM, CK, HT]
lines = [
  L('Sayım', 'Inteller', 'Count-off', [CD, CD]),
  L('Giriş', 'Intro', 'Intro', [CG, G, G, RA, CG, G, SIM, RB]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', verse),
  L('Ön nakarat 1', 'Pre-chorus 1', 'Pre-chorus 1', pre),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', cho),
  L('Kıta 2', 'Couplet 2', 'Verse 2', verse),
  L('Ön nakarat 2', 'Pre-chorus 2', 'Pre-chorus 2', pre),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', cho),
  L('Gitar solosu', 'Gitaarsolo', 'Guitar solo', [CG, G, CG, S4] * 3 + [CG, S2, S3, SE]),
  L('Ön nakarat 3', 'Pre-chorus 3', 'Pre-chorus 3', [PT, CG, SIM, SIM]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [SIM, SIM, CX, HT]),
  L('Köprü', 'Brug', 'Bridge', [B1, B2, BS, BS2, SIM, SIM, SIM, FL]),
  L('Ön nakarat 4', 'Pre-chorus 4', 'Pre-chorus 4', [CG] + [SIM] * 5),
  L('Nakarat 4', 'Refrein 4', 'Chorus 4', [E1, E2, E3, E4]),
  L('Çıkış (ses kısılarak biter)', 'Outro (fade-out)', 'Outro (fades out)', [CG, G, CG, S4] * 3 + [CG, G]),   # the album fades out during the 4th time
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars'])
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == RES, (l['name']['en'], k, len(v))
ex = {
  "id": "back-in-black-full", "cat": "sarki", "artist": "AC/DC", "genre": "rock", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 24, "bpm": 88, "goal": 92, "songBpm": 92,
  "title": T("Back in Black", "Back in Black", "Back in Black"),
  "tip": T(
    "Şarkı iki ölçü hi-hat sayımıyla başlar. Temel beat: hi-hat sekizlik, kick 1 ve 3, trampet 2 ve 4. Her dört ölçünün sonunda gitar riff’iyle birlikte çalınan riff ölçüsü var: trampet ve kick riff’in vuruşlarını çalar, önce yavaş ve sayarak çal. Nakaratta crash’li vuruşlar (1, 1’in a’sı, 2’nin &’i) ve 4’te flam. Köprüde trampet her vuruşta, crash 1, 2, 3 ve 4’ün &’inde.",
    "Het nummer begint met twee maten inteller op de hi-hat. De basisbeat: hi-hat in achtsten, kick op 1 en 3, snare op 2 en 4. Aan het eind van elke vier maten zit de riffmaat die samen met de gitaarriff gaat: snare en kick spelen de tellen van de riff, speel die eerst langzaam en tel mee. In het refrein de crashslagen (1, de a van 1, de en van 2) en een flam op 4. In de brug de snare op elke tel, crash op 1, 2, 3 en de en van 4.",
    "The song starts with a two-bar count-off on the hi-hat. The basic beat: eighths on the hi-hat, kick on 1 and 3, snare on 2 and 4. At the end of every four bars comes the riff bar that goes with the guitar riff: snare and kick play the riff's hits, play it slowly first and count. In the chorus the crash hits (1, the a of 1, the & of 2) and a flam on 4. In the bridge the snare on every beat, crash on 1, 2, 3 and the & of 4."),
  "ytq": "AC/DC Back in Black",
  "yt": {"id": "9vWNauaZAgg", "map": json.load(open('scripts/back_in_black_map.json'))},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars')
