"""Dua Lipa feat. DaBaby - Levitating (Alper sent a drum score video, 18 Dec 2026): the full song, 86 bars at 103 BPM, 16th grid.
One groove nearly throughout: hi-hat in eighths, kick on 1 and 3, snare on 2 and 4 (every second bar also on the "and"
of 3), crash on 1 every second bar. Endings of sections on snare + floor tom together (written as two heads). The first
and third bridges on the ride (in the video the right hand moves to the big right cymbal), the last pre-chorus in half
time, chorus 3 without drums.
The score follows the DaBaby version (his rap in place of verse 2: 16 bars from the break to pre-chorus 2).
Sync: album audio 5G-rzr2FxTw (Dua Lipa - Topic, "Levitating (feat. DaBaby)", 3:23); map in scripts/levitating_map.json (measured from
the record).
Run from the repo root: python3 scripts/levitating.py (safe to run twice), then musescore.py apply, levels6.py, easier.py"""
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


E8, E8C = "x-x-x-x-x-x-x-x-", "--x-x-x-x-x-x-x-"      # eighths, eighths after a crash on 1
E5 = "x-x-x-x-x-------"                               # eighths up to 3
SN, SN2 = "----x-------x---", "----x-----x-x---"      # snare on 2 and 4; ... and on the "and" of 3
BD = "x-------x-------"                               # kick on 1 and 3
CH = lambda *steps: {s: 'x' for s in steps}           # snare + floor tom together
REST = {"mr": 1}

A1 = bar(CR={0: 'x'}, HH=E8C, SN=SN, BD=BD)          # the groove, crash on 1
A = bar(HH=E8, SN=SN, BD=BD)
A2 = bar(HH=E8, SN=SN2, BD=BD)
R1 = bar(CR={0: 'x'}, RD=E8C, SN=SN, BD=BD)          # the same on the ride
R = bar(RD=E8, SN=SN, BD=BD)
R2 = bar(RD=E8, SN=SN2, BD=BD)
PU = bar(SN=CH(10, 12), FT=CH(10, 12))               # pickup: snare + floor tom on 3& and 4
B12 = bar(HH=E8, SN="----x-----x-x---", FT=CH(10, 12), BD=BD)
B14 = bar(CR={0: 'x', 10: 'x', 12: 'x'}, SN="--x-x-x-x-x-x---", FT=CH(2, 4, 6, 8), BD={0: 'x'})
C22 = bar(HH=E5, SN="----x-----x-x---", FT=CH(10, 12), BD=BD)
K38 = bar(HH="x-x-------------", SN={12: 'x'}, BD={0: 'x'})          # end of the rap: rests on 2 and 3, snare on 4
D54 = bar(RD=E5, SN=SN[:8] + '-' * 8, T1={10: 'x'}, T2={12: 'x'}, FT={14: 'x'}, BD=BD)
D58 = bar(RD=E5, SN="----x-----x-x-x-", FT=CH(10, 12, 14), BD=BD)
E62 = bar(HH=E5, SN="----x-----x-----", T1={12: 'x'}, T2={14: 'x'}, BD=BD)
E66 = bar(HH={0: 'x'}, SN="--x-x-x-x-x-x-x-", FT=CH(2, 4, 6, 8, 10, 12, 14), BD={0: 'x'})
H1 = bar(CR={0: 'x'}, HH=E8C, SN={8: 'x'}, BD={0: 'x'})             # half time: snare on 3
H = bar(HH=E8, SN={8: 'x'}, BD={0: 'x'})
H70 = bar(HH=E8, SN={8: 'x', 12: 'x'}, BD={0: 'x'})
END = bar(HH={0: 'x'}, CR={8: 'x'}, SN="--x-x-x---------", FT=CH(2, 4, 6), BD={0: 'x', 8: 'x'})


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


V8 = [A1, A2, A, A2, A1, A2, A, A2]
lines = [
  L('Giriş', 'Intro', 'Intro', [REST, PU]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', V8),
  L('Ön nakarat 1', 'Pre-chorus 1', 'Pre-chorus 1', [A1, B12, A1, B14]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', V8[:7] + [C22]),
  L('Ara', 'Break', 'Break', [{"mr": 3}, PU]),
  L('Rap', 'Rap', 'Rap', V8 + V8[:3] + [K38]),
  L('Ön nakarat 2', 'Pre-chorus 2', 'Pre-chorus 2', [A1, B12, A1, B14]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', V8[:7] + [C22]),
  L('Köprü 1', 'Brug 1', 'Bridge 1', [R1, R2, R1, D54, R1, R2, R1, D58]),
  L('Köprü 2', 'Brug 2', 'Bridge 2', [A1, A, A, E62, A1, A, A, E66]),
  L('Ön nakarat 3 (yarım tempo)', 'Pre-chorus 3 (halftime)', 'Pre-chorus 3 (half time)', [H1, H, H, H70]),
  L('Nakarat 3 (davulsuz)', 'Refrein 3 (zonder drums)', 'Chorus 3 (no drums)', [{"mr": 4}]),
  L('Köprü 3', 'Brug 3', 'Bridge 3', [R1, R, R1, R2, R1, R, R1, B14]),
  L('Son nakarat', 'Laatste refrein', 'Last chorus', [A1, A2, A1, END]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 86, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == 16, (l['name']['en'], k, v)
try:
    M = json.load(open('scripts/levitating_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "levitating", "cat": "sarki", "artist": "Dua Lipa feat. DaBaby", "genre": "pop", "song": True, "start": 0,
  "level": 2, "ts": "4/4", "sub": 4, "bpm": 80, "goal": 103, "songBpm": 103,
  "title": T("Levitating", "Levitating", "Levitating"),
  "tip": T(
    "Neredeyse bütün şarkı tek groove: hi-hat sekizlik, kick 1 ve 3'te, trampet 2 ve 4'te; her ikinci ölçüde trampet 3'ün “ve”sinde de çalar. Bölüm sonlarında trampet ve yer tomu birlikte (notada iki nota başı). Köprü 1 ve 3'te sağ el ride'a geçer. Ön nakarat 3 yarım tempo (trampet sadece 3'te), nakarat 3'te davul susar: saymaya devam et.",
    "Bijna het hele nummer is één groove: hi-hat in achtsten, kick op 1 en 3, snare op 2 en 4; om de maat ook op 3-en. Aan het eind van een deel snare en floor tom samen (twee nootkoppen). In brug 1 en 3 gaat de rechterhand naar de ride. Pre-chorus 3 is halftime (snare alleen op 3), in refrein 3 zwijgen de drums: blijf tellen.",
    "Nearly the whole song is one groove: eighths on the hi-hat, kick on 1 and 3, snare on 2 and 4; every second bar also on the “and” of 3. Section endings put snare and floor tom together (two noteheads). In bridges 1 and 3 the right hand moves to the ride. Pre-chorus 3 is half time (snare only on 3), in chorus 3 the drums rest: keep counting."),
  "ytq": "Dua Lipa Levitating DaBaby",
  "lines": lines,
}
if M: ex["yt"] = {"id": "5G-rzr2FxTw", "map": M}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', (M[0], M[-1]) if M else None)

if __name__ == '__main__' and '--hits' in __import__('sys').argv:
    # per bar: [16th step, band] for the in-page fit (band 1 kick, 2 snare/toms), mr bars empty
    H_ = []
    for l in lines:
        prev = None
        for b in l['bars']:
            if 'mr' in b: H_ += [[]] * b['mr']; prev = None; continue
            bb = prev if b.get('sim') else b; prev = bb
            h = [[i, 1] for i, c in enumerate(bb.get('BD', '')) if c != '-']
            hs = sorted({i for k in ('SN', 'T1', 'T2', 'FT') for i, c in enumerate(bb.get(k, '')) if c != '-'})
            H_.append(h + [[i, 2] for i in hs])
    json.dump(H_, open('/tmp/levitating_hits.json', 'w'))
