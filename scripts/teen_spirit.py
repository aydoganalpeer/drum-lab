"""Smells Like Teen Spirit (Nirvana): the full song from the drum cover video with a notation strip Alper sent (17 Dec 2026;
the video, its channel and the transcriber are not named on the site). 141 bars, 16th grid, the chart's bars in play order.
Alper: this is the hardest level; he writes the easier levels in MuseScore and sends them back.
How it was read: the video in the app's browser on Alper's Mac; the strip under the video turns a page (4 bars, numbered)
every 8.2 s; page turns found from the frames in the page, each page and every fill bar taken at the display's resolution.
Notation: the circled x (on 1 of a section, and on every eighth in the loud end of each chorus and the outro) is the
crash; x with "o" above is an open hi-hat.
Grooves: the intro / chorus groove (IA, IB): crash on 1, open hi-hat eighths, kick 1, 1a, 3, 3&, 3a, 4&, snare 2, 2a, 3e,
4 (IA: the crash rings over the & of 1); the loud end of the chorus and the outro (C): the same on the crash, from bar 133 snare 2, 3, 4 and kick 1, 1a, 2a, 3e,
3a, 4& (D); the verse (V):
closed hi-hat eighths, kick 1, 1&, 3, 3&, snare 2 and 4, open on 4& every second bar; the pre-chorus (PA, PB): the verse
beat with open hi-hat (PA: a crash on 1). Fills: the intro fill (bar 4: flam on the snare, kick, open hi-hat, kick on each
beat), snare 16ths from the & of 3 (FA), snare and kick 16ths (FB). After each chorus 4 bars with a 16th-note triplet on the
kick and floor tom (its own line, 24 steps a beat).
Sync: album audio, map in scripts/teen_spirit_map.json (measured from the record; moved 0.364 s earlier on 17 Dec:
the recorder's delay had been left out, as in Scar Tissue).
Run from the repo root: python3 scripts/teen_spirit.py   (safe to run twice), then musescore.py apply, levels6.py and
easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]


def bar(n=16, **parts):
    out = {}
    for k, v in parts.items():
        if isinstance(v, str): out[k] = v
        else:
            s = ['-'] * n
            for i, c in v.items(): s[i] = c
            out[k] = ''.join(s)
    return out


O8 = {i: 'o' for i in range(2, 16, 2)}          # open hi-hat eighths after the crash
KI, SI = {0: 'x', 3: 'x', 8: 'x', 10: 'x', 11: 'x', 14: 'x'}, {4: 'x', 7: 'x', 9: 'x', 12: 'x'}
IA = bar(CR={0: 'x'}, HH={i: 'o' for i in range(4, 16, 2)}, SN=SI, BD=KI)       # dotted crash: no hi-hat on the & of 1
IB = bar(CR={0: 'x'}, HH=O8, SN=SI, BD=KI)
IBH = bar(HH={0: 'x', **O8}, SN=SI, BD=KI)                                     # bar 96: hi-hat on 1, no crash
C = bar(CR={i: 'x' for i in range(0, 16, 2)}, SN=SI, BD=KI)                    # the same on the crash
D = bar(CR={i: 'x' for i in range(0, 16, 2)}, SN={4: 'x', 8: 'x', 12: 'x'}, BD={0: 'x', 3: 'x', 7: 'x', 9: 'x', 11: 'x', 14: 'x'})   # the outro from bar 133
KV, SV = {0: 'x', 2: 'x', 8: 'x', 10: 'x'}, {4: 'x', 12: 'x'}
V = bar(HH="x-x-x-x-x-x-x-x-", SN=SV, BD=KV)
VO = bar(HH="x-x-x-x-x-x-x-o-", SN=SV, BD=KV)
VE = bar(HH="x-x-x-x-x-x-o---", SN=SV, BD=KV)                                  # open hi-hat and snare on 4, held
PA = bar(CR={0: 'x'}, HH={i: 'o' for i in range(4, 16, 2)}, SN=SV, BD=KV)
PB = bar(HH={i: 'o' for i in range(0, 16, 2)}, SN=SV, BD=KV)
PE = bar(HH={0: 'o', 2: 'o', 4: 'o', 6: 'o', 8: 'o', 10: 'o', 12: 'o'}, SN=SV, BD=KV)
H4 = bar(HH={0: 'o', 4: 'o', 8: 'o', 12: 'o'})                                  # bar 3: open hi-hat quarters
INF = bar(SN={0: 'f', 4: 'f', 8: 'f', 12: 'f'}, HH={2: 'o', 6: 'o', 10: 'o'}, BD={1: 'x', 3: 'x', 5: 'x', 7: 'x', 9: 'x', 11: 'x', 14: 'x'})
FA = bar(CR={0: 'x'}, HH={2: 'o', 4: 'o', 6: 'o', 8: 'o'}, SN={4: 'x', 7: 'x', 10: 'x', 11: 'x', 12: 'x', 13: 'x', 14: 'x', 15: 'x'}, BD={0: 'x', 3: 'x', 8: 'x'})
FB = bar(SN={0: 'x', 1: 'x', 2: 'x', 3: 'x', 4: 'x', 5: 'x', 6: 'x', 7: 'x', 8: 'x', 9: 'x', 10: 'x', 12: 'f'},
         BD={0: 'x', 2: 'x', 4: 'x', 6: 'x', 8: 'x', 11: 'x', 14: 'x'})
END1 = bar(CR={0: 'x', 2: 'x', 4: 'x', 6: 'x', 8: 'x', 10: 'x'}, SN={4: 'x', 8: 'x', 12: 'f'}, BD={0: 'x', 3: 'x', 7: 'x', 9: 'x', 11: 'x', 14: 'x'})
END2 = bar(CR={0: 'x'}, BD={0: 'x'})


# the 4 bars after each chorus, 24 steps a beat (a 16th-note triplet on the & of 2)
def b24(**parts):
    out = {}
    for k, v in parts.items():
        s = ['-'] * 96
        for i, c in v.items(): s[i] = c
        out[k] = ''.join(s)
    return out


q = lambda st: st * 6
TRI = b24(CR={0: 'x'}, HH={q(4): 'o', q(10): 'o'}, SN={q(4): 'x', q(8): 'x'}, BD={q(0): 'x', q(2): 'x', 36: 'x', 40: 'x', q(10): 'x'}, FT={44: 'x'})
P46 = b24(CR={0: 'x'}, HH={q(i): 'o' for i in (4, 6, 8, 10, 12, 14)}, SN={q(4): 'x', q(8): 'x'}, FT={q(12): 'x'},
          BD={q(i): 'x' for i in (0, 2, 7, 9, 11, 13, 15)})
P82 = b24(CR={0: 'x'}, HH={q(i): 'o' for i in (4, 6, 8, 10, 12)}, SN={q(4): 'x', q(8): 'x'}, FT={q(12): 'x'},
          BD={q(i): 'x' for i in (0, 2, 7, 9, 11, 13, 15)})
P48 = b24(CR={0: 'x'}, HH={q(4): 'o', q(6): 'o', q(8): 'o'}, SN={q(i): 'x' for i in (4, 10, 11, 12, 13, 14, 15)}, BD={q(i): 'x' for i in (0, 2, 6, 8)})


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


verse = [V, VO, V, VO, V, VO, V, VO, V, VO, V, VE]
lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 2}, H4, INF]),
  L('Giriş 2', 'Intro 2', 'Intro 2', [IA, IB, IB, IB, IB, IB, IB, FA]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', verse),
  L('Ön nakarat 1', 'Pre-refrein 1', 'Pre-chorus 1', [PA, PB, PA, PE, PA, PB, PA, FB]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [IA] * 8 + [C] * 4),
  L('Ara 1', 'Tussenspel 1', 'Interlude 1', [TRI, P46, TRI, P48], sub=24),
  L('Kıta 2', 'Couplet 2', 'Verse 2', verse),
  L('Ön nakarat 2', 'Pre-refrein 2', 'Pre-chorus 2', [PA, PE, PA, PE, PA, PB, PA, FB]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [IA] + [IB] * 7 + [C] * 4),
  L('Ara 2', 'Tussenspel 2', 'Interlude 2', [TRI, P82, TRI, P48], sub=24),
  L('Gitar solosu', 'Gitaarsolo', 'Guitar solo', [IA] + [IB] * 10 + [IBH, IB, IB, IB, FA]),
  L('Kıta 3', 'Couplet 3', 'Verse 3', verse),
  L('Ön nakarat 3', 'Pre-refrein 3', 'Pre-chorus 3', [PA, PE, PA, PE, PA, PB, PA, FB]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [IA] + [IB] * 7),
  L('Çıkış', 'Outro', 'Outro', [C] * 4 + [D] * 7 + [END1, END2]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 141, n
for l in lines:
    w = 96 if l.get('sub') == 24 else 16
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == w, (l['name']['en'], k, v)
try:
    M = json.load(open('scripts/teen_spirit_map.json'))
except FileNotFoundError:
    M = [[0, 0.0], [n, round(n * 240 / 117, 3)]]
YT = 'ljUtuoFt-8c'   # Nirvana - Topic, the album version (5:02)
try:
    YT = json.load(open('scripts/teen_spirit_yt.json'))['id']
except FileNotFoundError:
    pass
ex = {
  "id": "teen-spirit", "cat": "sarki", "artist": "Nirvana", "genre": "rock", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 4, "bpm": 95, "goal": 117, "songBpm": 117,
  "title": T("Smells Like Teen Spirit", "Smells Like Teen Spirit", "Smells Like Teen Spirit"),
  "tip": T(
    "Giriş ve nakarat groove'u: crash'ten sonra açık hi-hat sekizlik, kick 1, 1a, 3, 3&, 3a ve 4&, trampet 2, 2a, 3e ve 4. Kıtada kapalı hi-hat, kick 1, 1&, 3, 3&, trampet 2 ve 4. Nakaratın sonu ve çıkış aynı groove'u crash'te çalar. Nakarattan sonraki 4 ölçüde kick ve yer tomunda 16'lık triplet.",
    "Groove van intro en refrein: na de crash open hi-hat in achtsten, kick op 1, 1a, 3, 3&, 3a en 4&, snare op 2, 2a, 3e en 4. In het couplet gesloten hi-hat, kick op 1, 1&, 3, 3&, snare op 2 en 4. Het eind van het refrein en de outro spelen dezelfde groove op de crash. Na elk refrein 4 maten met een zestiende-triool op kick en floor tom.",
    "Intro and chorus groove: after the crash open hi-hat eighths, kick on 1, 1a, 3, 3&, 3a and 4&, snare on 2, 2a, 3e and 4. In the verse a closed hi-hat, kick on 1, 1&, 3, 3&, snare on 2 and 4. The end of the chorus and the outro play the same groove on the crash. After each chorus 4 bars with a 16th-note triplet on the kick and floor tom."),
  "ytq": "Nirvana Smells Like Teen Spirit",
  "yt": {"id": YT, "map": M},
  "lines": lines,
}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', M[0], M[-1])
