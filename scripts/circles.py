"""Circles (Post Malone): full song from the beginner (level 1) drum video with sheet music Alper sent (15 Dec 2026; the
video, its channel and the transcriber are not named on the site). 105 bars, eighth grid, in play order, the sheet's own sections
(I intro, A verse, B chorus, C bridge).
How it was read: the video's frames were taken in the app's browser (canvas copy of each frame, 1920x1080); the sheet
at the bottom of the video turns a page (4 bars) every 8 s, each new page was kept and read bar by bar.
Grooves: P, the basic beat (hi-hat in eighths, kick 1 and 3, snare 2 and 4), with a crash on 1 at the start of a
phrase (PC). Verse 1 starts on the kick alone in quarters (K); verse 2 starts with kick and snare in quarters, no
hi-hat (Q). Fills in the last bar of a phrase, eighths from the & of 3: snare (F0), snare then tom 1 (F1), snare and
floor tom together (F2), and F3 (kick 1, snare 3, tom 1 on 3&, snare and floor tom on 4 4&). Bridge: 4 bars rest, then
the hi-hat on 2 and 4 and a snare pickup into the last chorus. The song ends on a crash.
Form against the record (15 Dec, measured in the app's browser on Alper's Mac, in-page capture of the official audio,
calibration bias ~0): the sheet is the record bar for bar (guitar intro 8 bars, the drums in at bar 8, the quiet bridge
at 80-87 with the snare pickup on 3& 4 4& of bar 87, the crash at 88), except the last chorus: the video's audio has
8 bars of it and the end, the record has 16 (like the other choruses) and ends on the crash at bar 104. So Chorus 3 is
written as Chorus 1 and 2, then the end: 105 bars.
Sync: official audio pQV0WEdT_OE (Post Malone, "Circles (Official Audio)"). Beats tracked through the record (a steady
120.1 BPM), one map point a bar in scripts/circles_map.json; bar 0 = 0.517 s, the first beat of the guitar.
Run from the repo root: python3 scripts/circles.py   (safe to run twice), then musescore.py apply, levels6.py and
easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]

P   = {"HH": "xxxxxxxx", "SN": "--x---x-", "BD": "x---x---"}
PC  = {"CR": "x-------", "HH": "-xxxxxxx", "SN": "--x---x-", "BD": "x---x---"}
F0  = {"HH": "xxxx----", "SN": "--x--xxx", "BD": "x---x---"}
F1  = {"HH": "xxxx----", "SN": "--x--xx-", "T1": "-------x", "BD": "x---x---"}
F2  = {"HH": "xxxx----", "SN": "--x--xxx", "FT": "-----xxx", "BD": "x---x---"}
F3  = {"SN": "----x-xx", "T1": "-----x--", "FT": "------xx", "BD": "x-------"}
KC  = {"CR": "x-------", "BD": "x-x-x-x-"}
K   = {"BD": "x-x-x-x-"}
Q1  = {"CR": "x-------", "SN": "------x-", "BD": "x-x-x---"}
Q2  = {"SN": "--x---x-", "BD": "x---x---"}
Q4  = {"SN": "--x-----", "BD": "x---x---"}
H24 = {"HH": "--x---x-"}
H4  = {"SN": "-----xxx"}
END = {"CR": "x-------", "BD": "x-------"}


def L(tr_, nl, en, bars):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return {"name": T(tr_, nl, en), "bars": out}


lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 8}, PC, P, P, P, P, P, P, F0]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [KC, K, K, K, K, K, K, K, PC, P, P, P, P, P, P, F0]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [PC, P, P, P, P, P, P, F1, PC, P, P, P, P, P, P, F2]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [Q1, Q2, Q2, Q4, P, P, P, P, P, P, P, P, P, P, P, F3]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [PC, P, P, P, P, P, P, F1, PC, P, P, P, P, P, P, F2]),
  L('Köprü', 'Brug', 'Bridge', [{"mr": 4}, H24, H24, H24, H4]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [PC, P, P, P, P, P, P, F1, PC, P, P, P, P, P, P, F2, END]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 105, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == 8, (l['name']['en'], k, v)
try:
    M = json.load(open('scripts/circles_map.json'))       # measured from the official audio, one point a bar
except FileNotFoundError:
    M = [[0, 0.0], [n, round(n * 2.0, 3)]]
assert M[-1][0] == n, M[-1]
ex = {
  "id": "circles", "cat": "sarki", "artist": "Post Malone", "genre": "pop", "song": True, "start": 0,
  "level": 1, "ts": "4/4", "sub": 2, "bpm": 90, "goal": 120, "songBpm": 120,
  "title": T("Circles", "Circles", "Circles"),
  "tip": T(
    "Temel ritim: hi-hat sekizlik, kick 1 ve 3, trampet 2 ve 4. İlk kıta sadece kick'le başlar (dört dörtlük), ikinci kıta kick ve trampetle. Bölüm sonlarında 3'ün ve'sinden itibaren sekizlik atak. Köprüde 4 ölçü sus, sonra 2 ve 4'te hi-hat.",
    "Basisritme: hi-hat in achtsten, kick op 1 en 3, snare op 2 en 4. Het eerste couplet begint met alleen de kick (vier kwarten), het tweede met kick en snare. Aan het eind van een deel een fill in achtsten vanaf de en van 3. In de brug 4 maten rust, dan de hi-hat op 2 en 4.",
    "Basic beat: eighths on the hi-hat, kick on 1 and 3, snare on 2 and 4. Verse 1 starts with the kick alone (four quarter notes), verse 2 with kick and snare. At the end of a section an eighth-note fill from the & of 3. In the bridge 4 bars rest, then the hi-hat on 2 and 4."),
  "ytq": "Post Malone Circles",
  "yt": {"id": "pQV0WEdT_OE", "map": M},
  "lines": lines,
}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', M[0], M[-1], f'{240 * n / (M[-1][1] - M[0][1]):.1f} BPM')
