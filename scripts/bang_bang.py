"""Jessie J, Ariana Grande, Nicki Minaj - Bang Bang (Alper sent a drum cover video with its score, 18 Dec 2026): the
full song, 122 bars at 150 BPM, 16th grid (the rap's first line 24 steps a beat, for a 16th triplet).
Verses: hits that follow the vocal (snare, flams, toms), open hi-hat on 1 closed by the foot. Choruses: two-bar groove,
crash and kick on 1, snare on 3 (and 4), hi-hat in eighths; the last two choruses on the ride, then crash quarters.
Sync: album audio, map in scripts/bang_bang_map.json (measured from the record).
Run from the repo root: python3 scripts/bang_bang.py (safe to run twice), then musescore.py apply, levels6.py, easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
YT = 'YswhUHH6Ufc'   # album audio: "Bang Bang (Official Audio)", Jessie J's channel, 3:18


def mk(w):
    def bar(**parts):
        """parts: instrument -> {16th step (may be fractional): code}"""
        out = {}
        for k, v in parts.items():
            s = ['-'] * w
            for i, c in v.items(): s[round(i * w / 16)] = c
            out[k] = ''.join(s)
        return out
    return bar


bar, bar24 = mk(16), mk(96)
H8 = {i: 'x' for i in range(0, 16, 2)}
FILLP = dict(SN={i: 'x' for i in range(8)}, T1={8: 'x', 9: 'x', 10: 'x', 11: 'x'}, T2={12: 'x', 13: 'x'}, FT={14: 'x', 15: 'x'})
# verse: the hits follow the vocal
V1P = dict(HH={0: 'o'}, SN={0: 'x'}, HF={2: 'x'})          # open hi-hat on 1, closed by the foot on 1&
V1, V2, V3 = bar(**V1P), bar(T1={10: 'x'}, T2={12: 'x'}, BD={14: 'x'}), bar(SN={0: 'x'})
V4 = bar(SN={8: 'f', 12: 'f'}, BD={10: 'x', 14: 'x'})
W1 = bar(CR={0: 'x'}, SN={0: 'x', 6: 'x', 8: 'x', 12: 'x'})
W2 = bar(SN={2: 'x', 4: 'x', 8: 'x'}, FT={12: 'x'}, BD={14: 'x'})
W3 = bar(HH={0: 'o'}, HF={2: 'x'}, SN={0: 'x', 6: 'x', 8: 'x', 12: 'x'})
W4 = bar(SN={2: 'x', 4: 'x', 8: 'f', 12: 'f'}, BD={10: 'x', 14: 'x'})
FILL = bar(**FILLP)
VERSE = [V1, V2, V3, V4, V1, V2, V3, V4, W1, W2, W3, W4, W1, W2, W3, FILL]
# chorus: crash and kick on 1, snare on 3
X1 = bar(CR={0: 'x'}, HH={i: 'x' for i in (4, 6, 8, 10, 12, 14)}, SN={8: 'x', 12: 'x'}, BD={0: 'x', 6: 'x'})
X2 = bar(HH=H8, SN={8: 'x'}, BD={2: 'x', 4: 'x', 10: 'x'})
X3 = bar(HH=H8, SN={8: 'x', 12: 'x'}, BD={0: 'x', 6: 'x'})
X4 = bar(HH={0: 'x', 2: 'x', 4: 'x', 6: 'x', 8: 'x', 10: 'x', 12: 'o'}, SN={8: 'x', 14: 'x'}, BD={2: 'x', 4: 'x', 10: 'x'})
Y1 = bar(CR={0: 'x'}, HH={4: 'x', 8: 'x', 12: 'x', 14: 'x'}, SN={6: 'x', 12: 'x'}, BD={0: 'x', 10: 'x'})
Y2 = bar(HH={0: 'x', 4: 'x', 8: 'x', 12: 'o'}, SN={2: 'x', 8: 'x', 12: 'x'}, BD={6: 'x', 10: 'x'})
Y3 = bar(CR={0: 'x'}, HH={4: 'x', 8: 'x', 12: 'x', 14: 'x'}, SN={0: 'x', 6: 'x', 12: 'x'}, BD={10: 'x'})
Y3B = bar(CR={0: 'x'}, HH={4: 'x', 8: 'x', 12: 'o'}, SN={0: 'x', 6: 'x', 12: 'x'}, BD={10: 'x'})
F24 = bar(HH={0: 'x', 4: 'x', 8: 'o'}, SN={2: 'x', 8: 'x', 10: 'x', 11: 'x', 12: 'x', 13: 'x', 14: 'x', 15: 'x'}, BD={6: 'x'})
F32 = bar(HH={0: 'x', 4: 'o'}, HF={8: 'x'}, SN={2: 'x', 6: 'x', 7: 'x', 8: 'x'}, T1={10: 'x'}, FT={12: 'x'}, BD={14: 'x'})
F97 = bar(HH={0: 'x', 4: 'x', 8: 'o'}, SN={2: 'x', 8: 'x'}, T1={10: 'x', 11: 'x'}, T2={12: 'x', 13: 'x'}, FT={14: 'x', 15: 'x'}, BD={6: 'x'})
CHORUS = [X1, X2, X3, X4, Y1, Y2, Y3, F24, X1, X2, X3, X4, Y1, Y2, Y3, F32]
# the rap (its own 24-step line for the 16th triplet in bar 2)
RAP = [bar24(**V1P), bar24(T2={14: 'x', 14 + 2 / 3: 'x'}, FT={15 + 1 / 3: 'x'}),
       bar24(BD={0: 'x'}, SN={6: 'f'}, T1={10: 'f'}, T2={14: 'x'}),
       bar24(SN={0: 'x', 8: 'x', 12: 'x'}, FT={2: 'x'}, HH={8: 'o', 12: 'o'}, BD={6: 'x', 10: 'x', 14: 'x'}),
       bar24(SN={0: 'x', 4: 'x', 5: 'x', 6: 'x'}, T1={2: 'x', 8: 'x', 9: 'x', 10: 'x'}, T2={12: 'x', 14: 'x', 15: 'x'}),
       bar24(FT={0: 'x'}, SN={2: 'x', 4: 'x', 5: 'x', 12: 'x'}, T1={6: 'x'}, CR={8: 'x', 12: 'x'}, BD={8: 'x', 12: 'x'}),
       bar24(T1={0: 'x', 10: 'x'}, SN={2: 'x', 4: 'x', 5: 'x', 6: 'x', 8: 'x'}, T2={12: 'x', 13: 'x'}, FT={14: 'x'}),
       bar24(SN={8: 'f', 12: 'x'}, HH={12: 'o'}, BD={10: 'x', 14: 'x'})]
Z1 = bar(CR={0: 'x'}, SN={0: 'x', 6: 'x', 8: 'x', 12: 'f'}, BD={2: 'x', 4: 'x', 10: 'x', 14: 'x'})
Z2 = bar(SN={2: 'x', 4: 'x', 8: 'f'}, FT={12: 'x'}, BD={0: 'x', 6: 'x', 10: 'x', 14: 'x'})
Z4 = bar(SN={2: 'x', 4: 'x', 8: 'f', 12: 'x', 13: 'x', 14: 'x', 15: 'x'}, BD={0: 'x', 6: 'x', 10: 'x'})
CRK = bar(CR={0: 'x'}, BD={0: 'x'})
# the last choruses on the ride, then crash quarters
R1 = bar(CR={0: 'x'}, RD={i: 'x' for i in (4, 6, 8, 10, 12, 14)}, SN={8: 'x', 12: 'x'}, BD={0: 'x', 6: 'x'})
R2 = bar(RD={i: 'x' for i in (0, 2, 4, 6, 8, 10, 12)}, SN={8: 'x', 14: 'x'}, BD={2: 'x', 4: 'x', 10: 'x'})
R4 = bar(RD={0: 'x', 2: 'x', 4: 'x', 6: 'x'}, CR={8: 'x', 12: 'x'}, SN={8: 'x', 12: 'x'}, BD={2: 'x', 4: 'x', 10: 'x', 14: 'x'})
Q1 = bar(CR={0: 'x', 4: 'x', 8: 'x', 14: 'x'}, SN={4: 'x', 8: 'x', 14: 'x'}, BD={0: 'x', 12: 'x'})
Q2 = bar(CR={2: 'x', 8: 'x'}, SN={2: 'x', 8: 'x', 10: 'x', 11: 'x', 12: 'x', 13: 'x', 14: 'x', 15: 'x'}, BD={0: 'x', 4: 'x', 6: 'x'})
Q4 = bar(CR={2: 'x', 8: 'x', 12: 'x'}, SN={2: 'x', 8: 'x', 12: 'x'}, BD={0: 'x', 4: 'x', 6: 'x', 10: 'x', 14: 'x'})
E1 = bar(CR={0: 'x'}, SN={0: 'x'})


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Kıta 1', 'Couplet 1', 'Verse 1', VERSE),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', CHORUS),
  L('Kıta 2', 'Couplet 2', 'Verse 2', VERSE),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', CHORUS),
  L('Rap 1', 'Rap 1', 'Rap 1', RAP, sub=24),
  L('Rap 2', 'Rap 2', 'Rap 2', [W1, W2, W3, W4, W1, W2, W3, W4]),
  L('Rap 3', 'Rap 3', 'Rap 3', [Z1, Z2, Z1, Z4]),
  L('Ara', 'Break', 'Break', [CRK, {"mr": 3}, FILL]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [X1, X2, X3, X4, Y1, Y2, Y3, F97, X1, X2, X3, X4, Y1, Y2, Y3B, FILL]),
  L('Nakarat 4', 'Refrein 4', 'Chorus 4', [R1, R2, R1, R4, Q1, Q2, Q1, Q4]),
  L('Nakarat 5', 'Refrein 5', 'Chorus 5', [R1, R2, R1, R4]),
  L('Bitiş', 'Slot', 'Ending', [E1, V4, V1, FILL, CRK]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 122, n
for l in lines:
    w = 96 if l.get('sub') == 24 else 16
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == w, (l['name']['en'], k, len(v))
try:
    M = json.load(open('scripts/bang_bang_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "bang-bang", "cat": "sarki", "artist": "Jessie J, Ariana Grande, Nicki Minaj", "genre": "pop", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 4, "bpm": 110, "goal": 150, "songBpm": 150,
  "title": T("Bang Bang", "Bang Bang", "Bang Bang"),
  "tip": T(
    "Kıtalarda davul şarkıcıyı takip eder: trampet vuruşları, flam'lar ve tomlar; 1'de açık hi-hat, 1'in “ve”sinde ayakla kapanır. Nakaratta iki ölçülük groove: 1'de crash ve kick, trampet 3'te (ve 4'te), hi-hat sekizlik. Son iki nakarat ride'da, sonra dörtlük crash'ler. Rap 1'in 2. ölçüsünde 4'ün “ve”sinde onaltılık triplet var.",
    "In de coupletten volgt de drum de zang: snareslagen, flams en toms; open hi-hat op 1, met de voet dicht op 1-en. In het refrein een groove van twee maten: crash en kick op 1, snare op 3 (en 4), hi-hat in achtsten. De laatste twee refreinen op de ride, daarna crash in kwarten. In maat 2 van Rap 1 staat een zestiende triool op 4-en.",
    "In the verses the drums follow the vocal: snare hits, flams and toms; open hi-hat on 1, closed by the foot on the “and” of 1. In the chorus a two-bar groove: crash and kick on 1, snare on 3 (and 4), eighths on the hi-hat. The last two choruses on the ride, then crash quarters. Bar 2 of Rap 1 has a 16th triplet on the “and” of 4."),
  "ytq": "Jessie J Ariana Grande Nicki Minaj Bang Bang",
  "lines": lines,
}
if M: ex["yt"] = {"id": YT, "map": M}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', (M[0], M[-1]) if M else None)

if '--hits' in __import__('sys').argv:
    H = []
    for l in lines:
        w = 96 if l.get('sub') == 24 else 16; prev = None
        for b in l['bars']:
            if 'mr' in b: H += [[]] * b['mr']; prev = None; continue
            bb = prev if b.get('sim') else b; prev = bb
            h = [[round(i * 16 / w, 3), 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            h += [[round(i * 16 / w, 3), 2] for k in ('SN', 'T1', 'T2', 'FT') for i, c in enumerate(bb.get(k, '')) if c != '-']
            H.append(h)
    json.dump(H, open('/tmp/bang_hits.json', 'w'))
