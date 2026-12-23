"""Clint Eastwood (Gorillaz): full song from the drum chart Alper sent (11 Dec 2026); the chart says 82 BPM, the album audio is 84.0, written in play order.
Run from the repo root: python3 scripts/clint_eastwood.py"""
import json, sys
P = 'exercises.json'
d = json.load(open(P))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
A   = {"HH": "x-x-x-x-x-x-x-x-", "SN": "----x-------x---", "BD": "x-------x-x-----"}
A2  = {"HH": "x-x-x-x-x-x-x---", "SN": "----x-------x---", "BD": "x-------x-x-----"}            # hi-hat stops on 4&
BRK = {"HH": "x-x-x-x---------", "SN": "----x-----------", "BD": "x-------x-x-x-x-", "CR": "--------x-x-x-x-"}  # crash + kick eighths on 3 & 4 &
BRT = {"HH": "x-x-x-----------", "SN": "----x-----------", "T1": "------x---------", "BD": "x-------x-x-x-x-", "CR": "--------x-x-x-x-"}  # tom on 2&
STP = {"HH": "x-x-x-----------", "SN": "----x-----------", "BD": "x---------------", "FT": "--------x-------"}  # stop: floor tom on 3, rest on 4
PU  = {"CR": "--------x-x-x-x-", "BD": "--------x-x-x-x-"}
def run(n, first=A):  # first bar written, the rest as bar-repeat signs (as in the chart)
    return [dict(first)] + [dict(A, sim=True) for _ in range(n - 1)]
L = lambda tr, nl, en, bars: {"name": T(tr, nl, en), "bars": bars}
lines = [
  L('Giriş', 'Intro', 'Intro', [dict(PU)] + run(4)),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', run(9) + [dict(BRK)]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', run(7) + [dict(A2)] + run(7) + [dict(BRK)]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', run(9) + [dict(BRK)]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', run(7) + [dict(BRT)] + run(7) + [dict(STP)]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', run(9) + [dict(BRK)]),
  L('Köprü', 'Brug', 'Bridge', run(15) + [dict(BRK)]),
  L('Ara', 'Tussenstuk', 'Interlude', run(9) + [dict(BRK)]),
  L('Çıkış', 'Outro', 'Outro', run(25)),
]
n = sum(len(l['bars']) for l in lines); assert n == 118, n
mp = [[0, -0.434], [118, 336.663]]  # sync check 23 Dec: -31 ms;  # album audio, constant 84.01 BPM (measured 11 Dec, windows within 3 ms); bar 0 = the pickup, its beat 3 at 1.0 s
ex = {
  "id": "clint-eastwood", "cat": "sarki", "artist": "Gorillaz", "genre": "hiphop", "song": True, "start": 0,
  "level": 1, "ts": "4/4", "sub": 4, "bpm": 84, "goal": 84,
  "title": T("Clint Eastwood", "Clint Eastwood", "Clint Eastwood"),
  "tip": T(
    "Bütün şarkı tek bir groove: hi-hat sekizlik, trampet 2 ve 4'te, kick 1, 3 ve 3'ün “ve”sinde. Nakaratların son ölçüsünde 3 & 4 &'te crash ve kick birlikte. Kıta 2'nin ortasında 2'nin “ve”sinde tom, sonunda bir durak: 3'te yer tomu, 4'te sus. 𝄎 işareti bir önceki ölçüyü tekrarla demek. Bölüm düğmeleriyle istediğin yere atla.",
    "Het hele nummer is één groove: achtsten op de hi-hat, snare op 2 en 4, kick op 1, 3 en 3-en. In de laatste maat van elk refrein crash en kick samen op 3 en 4 en. Halverwege couplet 2 een tom op 2-en, aan het eind een stop: floortom op 3, rust op 4. Het teken 𝄎 betekent: herhaal de vorige maat. Spring met de knoppen naar elk deel.",
    "The whole song is one groove: eighths on the hi-hat, snare on 2 and 4, kick on 1, 3 and the “and” of 3. In the last bar of each chorus, crash and kick together on 3 & 4 &. Halfway through verse 2 a tom on the “and” of 2, and at its end a stop: floor tom on 3, rest on 4. The 𝄎 sign means repeat the previous bar. Jump anywhere with the section buttons."),
  "ytq": "Gorillaz Clint Eastwood",
  "yt": {"id": "I7yqFVEvdY0", "map": mp},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars', len(mp), 'map points')
