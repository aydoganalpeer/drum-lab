"""Ariana Grande - Last Christmas (Alper sent a drum score video, 18 Dec 2026): the full song, 80 bars at 103 BPM, 16th grid.
Two grooves: chorus 1 and verse 1 with cross-stick on 2 and 4 and the kick on 1 and 3& (hi-hat in eighths); the other
choruses with the snare on 2 and 4 and the kick on 1, 2& and 3. Choruses 5 and 6 on a loose (open) hi-hat, verse 2 and
the fade-out on the ride bell (the score's triangle heads; in the video the right hand leaves the hi-hat). 'c' on the
snare = cross-stick, 'b' on the ride = bell, 'o' on the hi-hat = open.
Sync: album audio ReK9MVrOq0w (Ariana Grande - Last Christmas (Audio), 3:24); map in scripts/last_christmas_map.json
(measured from the record).
Run from the repo root: python3 scripts/last_christmas.py (safe to run twice), then musescore.py apply, levels6.py, easier.py"""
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


H4, H8, H8C = "x---x---x---x---", "x-x-x-x-x-x-x-x-", "--x-x-x-x-x-x-x-"   # quarters, eighths, eighths after a crash
O8, O8C = "o-o-o-o-o-o-o-o-", "--o-o-o-o-o-o-o-"                          # the same, open
R8, R8C = "b-b-b-b-b-b-b-b-", "--b-b-b-b-b-b-b-"                          # ride bell in eighths
CS, SN = "----c-------c---", "----x-------x---"                           # cross-stick / snare on 2 and 4
BDV, BDC = "x---------x-----", "x-----x-x-------"                        # kick: verse 1 and 3&, chorus 1, 2& and 3
REST = {"mr": 1}
A1 = bar(CR={0: 'x'}, HH=H8C, SN=CS, BD=BDV)                      # verse groove, crash on 1
A = bar(HH=H8, SN=CS, BD=BDV)
V1E = bar(HH="x-x-o-----------", SN={4: 'c'}, BD={0: 'x'})        # end of chorus 1: open hi-hat on 2&, rest on 3 and 4
V2E = bar(HH={8: 'x'}, CR={12: 'x'}, SN={12: 'x'}, BD={10: 'x'})  # end of verse 1: rest on 1 and 2, crash + snare on 4
B1 = bar(CR={0: 'x'}, HH=H8C, SN=SN, BD=BDC)                      # chorus groove, crash on 1
B = bar(HH=H8, SN=SN, BD=BDC)
C1E = bar(HH="x-x-x-x-x-------", SN={4: 'x'}, T2={10: 'x'}, FT={12: 'x'}, BD="x-----x---------")   # tom on 3&, floor tom on 4
F36 = bar(HH="x-x-x-x-x-x-o---", SN="----x-------x-xx", BD=BDC)  # open hi-hat on 4, snare 16ths into the next chorus
F44 = bar(HH="x-x-x-x-x-x-o---", SN=SN, BD=BDC)
CRK = bar(CR={0: 'x'}, BD={0: 'x'})                               # the bridge: crash and kick, then rests
BLD = bar(CR={0: 'x', 12: 'x'}, SN="--x-x-x-x-x-x---", T1="--x-x-x-x-x-----", BD={0: 'x'})   # snare + tom eighths, crescendo
B1o = bar(CR={0: 'x'}, HH=O8C, SN=SN, BD=BDC)                     # choruses 4 and 5: open hi-hat
Bo = bar(HH=O8, SN=SN, BD=BDC)
F60 = bar(HH="o-o-o-o-o-o-o---", SN="----x-------x-xx", BD=BDC)
B1r = bar(CR={0: 'x'}, RD=R8C, SN=SN, BD=BDC)                     # last chorus and the fade-out: ride bell
Br = bar(RD=R8, SN=SN, BD=BDC)
F76 = bar(RD="b-b-b-b-b-b-b---", SN="----x-------x-xx", BD=BDC)


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 3}, bar(HH=H4)]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [A1, A, A, A, A, A, A, V1E]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [B1, B, B, B, B, B, B, C1E]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [A1, A, A, A, A, A, A, V2E]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [B1, B, B, B, B, B, B, F36]),
  L('Nakarat 4', 'Refrein 4', 'Chorus 4', [B1, B, B, B, B, B, B, F44]),
  L('Köprü', 'Brug', 'Bridge', [CRK, {"mr": 5}, bar(HH=H4), BLD]),
  L('Nakarat 5', 'Refrein 5', 'Chorus 5', [B1o, Bo, Bo, Bo, Bo, Bo, Bo, F60]),
  L('Nakarat 6', 'Refrein 6', 'Chorus 6', [B1o, Bo, Bo, Bo, Bo, Bo, Bo, F60]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [B1r, Br, Br, Br, Br, Br, Br, F76]),
  L('Bitiş (sesi kısılır)', 'Slot (fade-out)', 'Ending (fade-out)', [B1r, Br, Br, Br]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 80, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == 16, (l['name']['en'], k, v)
try:
    M = json.load(open('scripts/last_christmas_map.json'))    # measured from the album audio
except FileNotFoundError:
    M = None
ex = {
  "id": "last-christmas", "cat": "sarki", "artist": "Ariana Grande", "genre": "pop", "song": True, "start": 0,
  "level": 2, "ts": "4/4", "sub": 4, "bpm": 80, "goal": 103, "songBpm": 103,
  "title": T("Last Christmas", "Last Christmas", "Last Christmas"),
  "tip": T(
    "İki groove var. İlk nakaratta ve ilk kıtada trampette cross-stick (bagetin sapı trampetin kenarında) 2 ve 4'te, kick 1'de ve 3'ün “ve”sinde. Öbür nakaratlarda trampet 2 ve 4'te, kick 1'de, 2'nin “ve”sinde ve 3'te. Hi-hat hep sekizlik. Nakarat 5 ve 6'da hi-hat açık (gevşek) çalınır, kıta 2'de ve bitişte sağ el ride çanına geçer. Köprüdeki sus ölçülerinde saymaya devam et.",
    "Er zijn twee grooves. In het eerste refrein en het eerste couplet cross-stick (de stok op de rand van de snare) op 2 en 4, kick op 1 en 3-en. In de andere refreinen snare op 2 en 4, kick op 1, 2-en en 3. De hi-hat speelt steeds achtsten. In refrein 5 en 6 open (losse) hi-hat, in couplet 2 en het slot gaat de rechterhand naar de bel van de ride. Blijf tellen in de rustmaten van de brug.",
    "There are two grooves. In the first chorus and the first verse cross-stick (the stick across the snare rim) on 2 and 4, kick on 1 and the “and” of 3. In the other choruses snare on 2 and 4, kick on 1, the “and” of 2 and 3. The hi-hat plays eighths throughout. Choruses 5 and 6 on a loose open hi-hat, verse 2 and the ending move the right hand to the ride bell. Keep counting through the rest bars of the bridge."),
  "ytq": "Ariana Grande Last Christmas",
  "lines": lines,
}
if M: ex["yt"] = {"id": "ReK9MVrOq0w", "map": M}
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
    json.dump(H, open('/tmp/last_christmas_hits.json', 'w'))
