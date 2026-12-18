"""KATSEYE - Gabriela (Alper sent a drum score video, 18 Dec 2026): the full song, 58 bars at 73 BPM.
Sixteenths on the hi-hat all through; two bars of groove that alternate: open hi-hat on the "and" of 1 (kick 1, 2a, 3),
then kick 1, 2a, 3, 3& and an open hi-hat on the "and" of 4. Every fourth bar the hi-hat doubles the "a" of 1 (two 32nds)
and the kick adds the e of 4. The grid is 24 steps a beat (as Smoke on the Water) for those 32nds.
Sync: album audio G-fCOEZnnTs (KATSEYE - Topic, 3:18); map in scripts/gabriela_map.json (measured from the record).
Run from the repo root: python3 scripts/gabriela.py (safe to run twice), then musescore.py apply, levels6.py, easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
W = 96   # steps a bar: 24 a beat, a 16th = 6 steps, a 32nd = 3


def bar(**parts):
    """parts: instrument -> {16th step (int) or 32nd position (float, e.g. 3.5): code}"""
    out = {}
    for k, v in parts.items():
        s = ['-'] * W
        for i, c in v.items(): s[round(i * 6)] = c
        out[k] = ''.join(s)
    return out


def hh(opens=(), skip=(), double=False, last8=False):
    """16ths on the hi-hat; opens: 16th steps played open; double: the a of 1 as two 32nds; last8: 4& is an eighth"""
    h = {i: 'x' for i in range(16) if i not in skip}
    if last8: h.pop(15, None)
    for i in opens: h[i] = 'o'
    if double: h[3.5] = 'x'
    return h


S24 = {4: 'x', 12: 'x'}
K1, K2, K2D = {0: 'x', 7: 'x', 8: 'x'}, {0: 'x', 7: 'x', 8: 'x', 10: 'x'}, {0: 'x', 7: 'x', 8: 'x', 10: 'x', 13: 'x'}
REST = {"mr": 1}
G1 = bar(HH=hh(opens=[2]), SN=S24, BD=K1)                               # open on the & of 1
G1C = bar(CR={0: 'x'}, HH=hh(opens=[2], skip=[0]), SN=S24, BD=K1)       # ... crash on 1
G2 = bar(HH=hh(opens=[14], last8=True), SN=S24, BD=K2)                  # kick on 3&, open on 4&
G3 = bar(HH=hh(opens=[2, 14], last8=True), SN=S24, BD=K2)               # both open notes
G2D = bar(HH=hh(opens=[14], last8=True, double=True), SN=S24, BD=K2D)   # the double on 1a, kick on 4e
G3D = bar(HH=hh(opens=[2, 14], last8=True, double=True), SN=S24, BD=K2D)
F26 = bar(SN={10: 'f', 12: 'x', 14: 'x'})                               # flam on 3&, snare 4 and 4&
B41 = bar(HH=hh(), SN=S24)                                              # bridge: hi-hat and snare only
B42 = bar(HH={i: 'x' for i in range(8)}, SN={4: 'x'})
B43 = bar(HH=hh(), SN={4: 'x', 12: 'x', 15: 'x'}, BD=K1)
B44 = bar(HH=hh(last8=True), SN={4: 'x', 9: 'x', 12: 'x'}, BD=K2)


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


CH = [G1C, G2, G1, G2D, G1, G2, G1, G2D, G1, G2, G1, G2D]
lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 10}]),
  L('Kıta', 'Couplet', 'Verse', [G1, G2, G1, G2D, G1, G2, G1, G2D]),
  L('Ön nakarat', 'Pre-chorus', 'Pre-chorus', [REST, G3, G1, G3D, G1, G3, G1, F26]),
  L('Nakarat', 'Refrein', 'Chorus', CH),
  L('Köprü', 'Brug', 'Bridge', [{"mr": 2}, B41, B42, B43, B44, B43, REST]),
  L('Son nakarat', 'Laatste refrein', 'Last chorus', CH),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 58, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == W, (l['name']['en'], k, len(v))
try:
    M = json.load(open('scripts/gabriela_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "gabriela", "cat": "sarki", "artist": "KATSEYE", "genre": "pop", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 24, "bpm": 60, "goal": 73, "songBpm": 73,
  "title": T("Gabriela", "Gabriela", "Gabriela"),
  "tip": T(
    "Hi-hat baştan sona onaltılık. İki ölçülük groove sırayla gelir: 1. ölçüde 1'in “ve”sinde açık hi-hat, kick 1'de, 2'nin a'sında ve 3'te; 2. ölçüde kick 3'ün “ve”sinde de, 4'ün “ve”sinde açık hi-hat. Her dördüncü ölçüde 1'in a'sı iki otuzikilik (hızlı bir çift vuruş) ve kick 4'ün e'sinde de. Trampet hep 2 ve 4'te.",
    "Zestienden op de hi-hat, van begin tot eind. Een groove van twee maten wisselt af: in maat 1 open hi-hat op 1-en, kick op 1, de a van 2 en 3; in maat 2 ook kick op 3-en en open hi-hat op 4-en. Elke vierde maat is de a van 1 twee tweeëndertigsten (een snelle dubbele slag) en speelt de kick ook op de e van 4. De snare speelt steeds 2 en 4.",
    "Sixteenths on the hi-hat from start to end. A two-bar groove alternates: in bar 1 an open hi-hat on the “and” of 1, kick on 1, the a of 2 and 3; in bar 2 the kick also plays the “and” of 3 and the hi-hat opens on the “and” of 4. Every fourth bar the a of 1 is two 32nds (a quick double) and the kick also plays the e of 4. The snare stays on 2 and 4."),
  "ytq": "KATSEYE Gabriela",
  "lines": lines,
}
if M: ex["yt"] = {"id": "G-fCOEZnnTs", "map": M}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', (M[0], M[-1]) if M else None)

if '--hits' in __import__('sys').argv:
    H = []
    for l in lines:
        prev = None
        for b in l['bars']:
            if 'mr' in b: H += [[]] * b['mr']; prev = None; continue
            bb = prev if b.get('sim') else b; prev = bb
            h = [[i / 6, 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            h += [[i / 6, 2] for i, c in enumerate(bb.get('SN', '')) if c != '-']
            H.append(h)
    json.dump(H, open('/tmp/gabriela_hits.json', 'w'))
