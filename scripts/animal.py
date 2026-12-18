"""KATSEYE - Animal (Alper sent a drum score video, 18 Dec 2026): the full song, 97 bars at 150 BPM, 16th grid.
The groove changes by section: kick 1 and 2& with the snare on 2 and 4 (verse 1, no hi-hat), the same with the hi-hat in
quarters (pre-choruses, verse 2), hi-hat with cross-stick on 2 and 4 (choruses), the hi-hat in eighths (post-choruses, the
last chorus). Open hi-hat on 3 (closed on 4 by the foot or by the next hit). 'c' on the snare = cross-stick.
Sync: album audio vOfyxPRunFM (KATSEYE - Topic, 2:39); map in scripts/animal_map.json (measured from the record).
Run from the repo root: python3 scripts/animal.py (safe to run twice), then musescore.py apply, levels6.py, easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]


def bar(**parts):
    """parts: instrument -> {16th step: code} or a 16-character string"""
    out = {}
    for k, v in parts.items():
        if isinstance(v, str): out[k] = v
        else:
            s = ['-'] * 16
            for i, c in v.items(): s[i] = c
            out[k] = ''.join(s)
    return out


BDA, SNA = "x-----x---------", "----x-------x---"     # kick 1 and 2&, snare 2 and 4
H4, H8 = "x---x---x---x---", "x-x-x-x-x-x-x-x-"      # hi-hat in quarters, in eighths
REST = {"mr": 1}
A = bar(SN=SNA, BD=BDA)                                           # verse 1: no hi-hat
AO = bar(HH={8: 'o'}, HF={12: 'x'}, SN=SNA, BD=BDA)               # open hi-hat on 3, closed with the foot on 4
AOK = bar(HH={8: 'o'}, HF={12: 'x'}, SN=SNA, BD="x-----x-------x-")   # ... and a kick on 4&
Q = bar(HH=H4, SN=SNA, BD=BDA)                                    # hi-hat in quarters
QO = bar(HH="x---x---o---x---", SN=SNA, BD=BDA)                   # ... open on 3
QK = bar(HH=H4, SN=SNA, BD="x-----x-------x-")                    # ... kick on 4&
Q49 = bar(HH=H4, SN=SNA, T1={10: 'x'}, FT={14: 'x'}, BD=BDA)      # tom on 3&, floor tom on 4&
Q55 = bar(HH=H4, SN="----x-----x-x---", BD=BDA)                   # snare on 3&
X = bar(HH="----x-------x---", SN="----c-------c---")             # chorus: hi-hat and cross-stick on 2 and 4
X8 = bar(HH="----x-------x---", SN="----c-c-----c---")            # ... cross-stick on 2&
X33 = bar(HH="----x-x---------", SN="----c-c-----xxxx")           # into the post-chorus: snare 16ths on 4
X65 = bar(HH="----x-----------", SN="----c-c-----xxxx")
C = bar(SN="----c-------c---")                                    # break: cross-stick alone
C43 = bar(SN="----c-----------", BD="------------x-x-")
E8 = bar(HH=H8, SN=SNA, BD=BDA)                                   # hi-hat in eighths
E8C = bar(CR={0: 'x'}, HH="--x-x-x-x-x-x-x-", SN=SNA, BD=BDA)    # ... crash on 1
E8O = bar(HH="x-x-x-x-o---x-x-", SN=SNA, BD=BDA)                  # ... open on 3
F73 = bar(HH="x-x-x-x---------", SN="----x---xxxx----", T1="------------xx--", FT="--------------xx", BD=BDA)
ACC = bar(CR={0: 'x', 12: 'x'}, HH="----x-o-x-x---x-", SN=SNA, BD=BDA)   # crash on 1 and 4, open on 2&
P81 = bar(HH="--------x---x---", SN="--------x---x---", BD="----------x---x-")


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', [REST]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [A, A, A, AO, A, A, A, AOK, A, A, A, AO, A, A, A, AO]),
  L('Ön nakarat 1', 'Pre-chorus 1', 'Pre-chorus 1', [Q, Q, Q, QO, Q, Q, {"mr": 2}]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [X, X, X, X, X, X, X, X33]),
  L('Nakarat sonrası 1', 'Post-chorus 1', 'Post-chorus 1', [E8C, E8, E8, E8O, E8, E8, E8, E8O]),
  L('Ara', 'Break', 'Break', [C, C43]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [Q, QO, Q, Q, Q, Q49]),
  L('Ön nakarat 2', 'Pre-chorus 2', 'Pre-chorus 2', [Q, QK, Q, Q, Q, Q55, {"mr": 2}]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [X8, X8, X8, X8, X8, X8, X8, X65]),
  L('Nakarat sonrası 2', 'Post-chorus 2', 'Post-chorus 2', [E8C, E8, E8, E8O, E8, E8, E8, F73]),
  L('Dans arası', 'Dansbreak', 'Dance break', [ACC, E8, E8, E8O, ACC, E8, REST, P81]),
  L('Son nakarat', 'Laatste refrein', 'Last chorus', [E8C, E8, E8, E8O, E8, E8, E8, E8, E8, E8, E8, E8O, E8, E8O]),
  L('Bitiş', 'Slot', 'Ending', [{"mr": 2}]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 97, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == 16, (l['name']['en'], k, v)
try:
    M = json.load(open('scripts/animal_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "animal", "cat": "sarki", "artist": "KATSEYE", "genre": "pop", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 4, "bpm": 110, "goal": 150, "songBpm": 150,
  "title": T("Animal", "Animal", "Animal"),
  "tip": T(
    "Groove bölümden bölüme değişiyor: kıta 1'de hi-hat yok, kick 1'de ve 2'nin “ve”sinde, trampet 2 ve 4'te; ön nakaratta aynı beat'e dörtlük hi-hat eklenir. Nakaratta sadece hi-hat ve cross-stick (bagetin sapı trampetin kenarında) 2 ve 4'te. Nakarattan sonra hi-hat sekizlik. 3'te açık hi-hat: 4'te ayakla ya da bir sonraki vuruşla kapanır. Sus ölçülerinde saymaya devam et.",
    "De groove verandert per deel: in couplet 1 geen hi-hat, kick op 1 en 2-en, snare op 2 en 4; in de pre-chorus komt er hi-hat in kwarten bij. In het refrein alleen hi-hat en cross-stick (de stok op de rand van de snare) op 2 en 4. Na het refrein hi-hat in achtsten. Open hi-hat op 3: op 4 dicht met de voet of met de volgende slag. Blijf tellen in de rustmaten.",
    "The groove changes by section: in verse 1 no hi-hat, kick on 1 and the “and” of 2, snare on 2 and 4; in the pre-chorus quarter notes on the hi-hat join the same beat. In the chorus only hi-hat and cross-stick (the stick across the snare rim) on 2 and 4. After the chorus eighths on the hi-hat. Open hi-hat on 3: it closes on 4 with the foot or with the next hit. Keep counting through the rest bars."),
  "ytq": "KATSEYE Animal",
  "lines": lines,
}
if M: ex["yt"] = {"id": "vOfyxPRunFM", "map": M}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', (M[0], M[-1]) if M else None)

if __name__ == '__main__' and '--hits' in __import__('sys').argv:
    # per bar: [16th step, band] for the in-page fit (band 1 kick, 2 snare/cross-stick/toms), mr bars empty
    H = []
    for l in lines:
        prev = None
        for b in l['bars']:
            if 'mr' in b: H += [[]] * b['mr']; prev = None; continue
            bb = prev if b.get('sim') else b; prev = bb
            h = [[i, 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            h += [[i, 2] for k in ('SN', 'T1', 'FT') for i, c in enumerate(bb.get(k, '')) if c != '-']
            H.append(h)
    json.dump(H, open('/tmp/animal_hits.json', 'w'))
