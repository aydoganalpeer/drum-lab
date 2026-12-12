"""Seven Nation Army (The White Stripes): full song from the chart Alper sent (12 Dec 2026, first page only; he said to
finish it with the same parts, "the same things repeat"; the chart's source is never named on the site). 117 bars, fine
grid (sub 24: straight eighths in the build bars and quarter-note triplets in the chorus).
Page 1 as written (repeats opened): intro 4 rest + 4 kick and floor tom on every beat, verse 8 + 8 with the snare on 2
and 4, a 2-bar build (crash + kick on 1, then eighths: kick + floor tom + snare on the beats, floor tom + snare on the
&s), chorus 8 (crash quarters, kick 1-3, snare 2-4, a quarter-note triplet on 3-4 in every 3rd bar), build, crash stop +
3 rest + 4 kick, verse 2 16, build, chorus x4 16, build. The rest follows the album with the same parts: crash stop + 3
rest + 4 kick, verse 3 16, build, chorus 8, crash stop, a bar of silence and the last hit.
Sync: album audio D_QLxj8jCF0 ("Provided to YouTube by Legacy Recordings", 3:52). Tempo drifts (≈120-125 BPM, up to
±250 ms off one straight line) and the riff-only bars after each stop run slower, so the map has one point a bar
(scripts/seven_nation_army_map.json): beat tracking through the song, bar starts from a local fit of the tracked beats,
checked against the quarter-note hits (median 6 ms, p90 15 ms). The downbeat is Meg White's: her kick comes in at bar 4
(9.23 s) and the chart's form from there puts the chorus at bar 26 (51.98 s), where her quarter-note triplets fall on beat
3 of every 3rd chorus bar (all three choruses agree); kick on 1 and 3, snare on 2 and 4. Jack White's riff and the vocal
lines start on beat 3 of that grid, which is why an earlier map counted from the riff felt two beats early. Crash stops at
bars 36 (71.56 s) and 80, kick back at bars 40 (79.91 s) and 84 (166.67 s), the final hit at bar 116 (229.22 s).
Run from the repo root: python3 scripts/seven_nation_army.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
RES = 96
MAP = json.load(open('scripts/seven_nation_army_map.json'))

def q(b, k=0): return (b - 1) * 24 + k * 6          # beat b, its k-th 16th

def bar(**parts):
    out = {}
    for k, v in parts.items():
        s = ['-'] * RES
        for i in v: s[i] = 'x'
        out[k] = ''.join(s)
    return out

Q4 = [q(1), q(2), q(3), q(4)]
E6 = [q(2), q(2, 2), q(3), q(3, 2), q(4), q(4, 2)]
TRI = [48, 64, 80]                                     # quarter-note triplet on beats 3-4
KF    = bar(BD=Q4, FT=Q4)                              # kick + floor tom on every beat
KFS   = bar(BD=Q4, FT=Q4, SN=[q(2), q(4)])             # + snare on 2 and 4
BUILD = bar(CR=[0], BD=Q4, FT=E6, SN=E6)               # crash + kick on 1, then eighths
CH    = bar(CR=Q4, BD=[q(1), q(3)], SN=[q(2), q(4)])   # chorus
CHT   = bar(CR=[q(1), q(2)] + TRI, BD=[q(1), 48, 64], SN=[q(2), 80])
STOP  = bar(CR=[0], BD=[0])
SIM = {"sim": True}

def L(tr_, nl, en, bars):
    return {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}

verse = [KF] + [SIM] * 7 + [KFS] + [SIM] * 7
phrase = [CH, SIM, CHT, CH]
again = [STOP, {"mr": 3}, KF, SIM, SIM, SIM]
lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 4}, KF, SIM, SIM, SIM]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', verse),
  L('Köprü 1', 'Brug 1', 'Build 1', [BUILD, SIM]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', phrase * 2),
  L('Köprü 2', 'Brug 2', 'Build 2', [BUILD, SIM]),
  L('Ara 1', 'Tussenstuk 1', 'Interlude 1', again),
  L('Kıta 2', 'Couplet 2', 'Verse 2', verse),
  L('Köprü 3', 'Brug 3', 'Build 3', [BUILD, SIM]),
  L('Nakarat 2 (gitar solosu)', 'Refrein 2 (gitaarsolo)', 'Chorus 2 (guitar solo)', phrase * 4),
  L('Köprü 4', 'Brug 4', 'Build 4', [BUILD, SIM]),
  L('Ara 2', 'Tussenstuk 2', 'Interlude 2', again),
  L('Kıta 3', 'Couplet 3', 'Verse 3', verse),
  L('Köprü 5', 'Brug 5', 'Build 5', [BUILD, SIM]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', phrase * 2),
  L('Bitiş', 'Slot', 'Ending', [STOP, {"mr": 1}, STOP]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 117, n
assert len(MAP) == n + 1, len(MAP)
ex = {
  "id": "seven-nation-army", "cat": "sarki", "artist": "The White Stripes", "genre": "rock", "song": True, "start": 0,
  "level": 2, "ts": "4/4", "sub": 24, "bpm": 90, "goal": 123, "songBpm": 123,
  "title": T("Seven Nation Army", "Seven Nation Army", "Seven Nation Army"),
  "tip": T(
    "Kıtada her vuruşta kick ve yer tomu birlikte; ikinci yarıda 2 ve 4'te trampet eklenir. Köprüde 1'de crash, sonra sekizlikler (vuruşlarda kick de var). Nakaratta dörtlük crash, kick 1 ve 3, trampet 2 ve 4; her üçüncü ölçüde 3-4'te dörtlük triplet. Gitar riff'i şarkı boyunca senin ölçünün 3. vuruşunda başlar: sayarken buna dikkat et.",
    "In het couplet kick en floortom samen op elke tel; in de tweede helft komt de snare op 2 en 4 erbij. In de brug een crash op 1, dan achtsten (op de tellen ook de kick). In het refrein een crash in kwarten, kick op 1 en 3, snare op 2 en 4; elke derde maat een kwarttriool op 3-4. Het gitaarriff begint het hele nummer op tel 3 van jouw maat: let daarop als je telt.",
    "In the verse kick and floor tom together on every beat; in the second half the snare comes in on 2 and 4. In the build a crash on 1, then eighths (the kick too on the beats). In the chorus quarter notes on the crash, kick on 1 and 3, snare on 2 and 4; every third bar a quarter-note triplet on 3-4. The guitar riff starts on beat 3 of your bar all through the song: keep that in mind when you count."),
  "ytq": "The White Stripes Seven Nation Army",
  "yt": {"id": "D_QLxj8jCF0", "map": [[i, t] for i, t in enumerate(MAP)]},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars', len(MAP), 'map points')
