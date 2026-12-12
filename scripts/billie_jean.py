"""Billie Jean (Michael Jackson): full song from the chart Alper sent (12 Dec 2026: a phone photo of the chart's first page,
bars 1-55; he asked for the full song "with this", the source is not named on the site). 143 bars, sixteenth grid.
The groove hardly changes: eighth-note hi-hat, kick on 1 and 3, snare on 2 and 4. From the chart: drum intro 2, bass line 8,
keyboard riff 4, verses 1-2 20 (the last bar: snare on 4, 4& and 4a with an open hi-hat on 4&), pre-chorus 8 (open hi-hat
on 4& every other bar, on 2& and 4& in the last two), chorus 12 (crash on 1, then kick on 3 with the floor tom on 3a in the
2nd bar, open 4& in the last bar), verses 3-4 20 (open 4& in the 12th bar). Past the first page the album form, sections
from the sung lines (lrclib, times only): pre-chorus 2 8, chorus 2 8 (its first half), chorus 3 12, an instrumental chorus
12 (the vocal comes back in its last bars), outro 29 to the fade. Past bar 81 the open hi-hats are where the record has
them (clear 7 kHz sustain on 4& / 2&).
Sync: album audio Kr4EQDVETuA ("Provided to YouTube by Epic", 4:54). Beat tracking through the whole song (≈117 BPM,
drifting slowly, up to ±85 ms off a straight line), one map point a bar from a local fit (scripts/billie_jean_map.json),
checked against every eighth-note hit (median 3 ms, p90 9 ms). The downbeat as on the kids' song map (Alper's ear and the
sung lines: verse 1 at bar 14, chorus at 42, verse 3 at 54); that older map runs ≈40 ms early against the hits, so the
first-song loop (`bj-beat-a`) now uses this map too.
Run from the repo root: python3 scripts/billie_jean.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
MAP = json.load(open('scripts/billie_jean_map.json'))

E8 = "x-x-x-x-x-x-x-x-"
SN = "----x-------x---"
BD = "x-------x-------"
G    = {"HH": E8, "SN": SN, "BD": BD}
O4   = {"HH": "x-x-x-x-x-x-x-o-", "SN": SN, "BD": BD}                  # open hi-hat on 4&
O2   = {"HH": "x-x-o-x-x-x-x-x-", "SN": SN, "BD": BD}                  # open hi-hat on 2&
O24  = {"HH": "x-x-o-x-x-x-x-o-", "SN": SN, "BD": BD}
FILL = {"HH": "x-x-x-x-x-x-x-o-", "SN": "----x-------x-xx", "BD": BD}  # snare 4, 4&, 4a
CRB  = {"CR": "x---------------", "HH": "--x-x-x-x-x-x-x-", "SN": SN, "BD": BD}
K3   = {"HH": E8, "SN": SN, "BD": BD, "FT": "-----------x----"}         # floor tom on 3a
SIM = {"sim": True}

def L(tr_, nl, en, bars):
    return {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}

def seq(n, marks):
    """n bars of the groove; marks = {index: bar}; repeats of the plain groove written as %"""
    out, prev = [], None
    for i in range(n):
        b = marks.get(i, G)
        out.append(SIM if (b is G and prev is G) else b); prev = b
    return out

pre = [G, O4, G, O4, G, O4, O24, O24]
chorus = seq(12, {0: CRB, 1: K3, 11: O4})
# past the chart's first page (bars 82-142): open hi-hats where the record has them
def tail(start, n, o4=(), o2=()):
    m = {}
    for b in range(start, start + n):
        a, c = b in o4, b in o2
        if a or c: m[b - start] = O24 if (a and c) else (O4 if a else O2)
    return m
O4S, O2S = {86, 93, 94, 98, 109, 110, 121, 122, 128}, {90, 113, 114, 130, 132}
ch2 = seq(8, {**tail(82, 8, O4S, O2S), 0: CRB, 1: K3})
ch3 = seq(12, tail(90, 12, O4S, O2S))
inst = seq(12, tail(102, 12, O4S, O2S))
outro = seq(29, tail(114, 29, O4S, O2S))

lines = [
  L('Davul girişi', 'Drumintro', 'Drum intro', seq(2, {})),
  L('Bas', 'Baslijn', 'Bass line', seq(8, {})),
  L('Klavye', 'Keyboard', 'Keyboard riff', seq(4, {})),
  L('Kıta 1–2', 'Couplet 1–2', 'Verses 1–2', seq(20, {19: FILL})),
  L('Ön nakarat 1', 'Pre-refrein 1', 'Pre-chorus 1', pre),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', chorus),
  L('Kıta 3–4', 'Couplet 3–4', 'Verses 3–4', seq(20, {11: O4, 19: FILL})),
  L('Ön nakarat 2', 'Pre-refrein 2', 'Pre-chorus 2', pre),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', ch2),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', ch3),
  L('Ara (enstrümantal)', 'Tussenstuk (instrumentaal)', 'Interlude (instrumental)', inst),
  L('Çıkış (ses kısılarak biter)', 'Outro (fade-out)', 'Outro (fades out)', outro),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 143, n
assert len(MAP) == n + 1, len(MAP)
ex = {
  "id": "billie-jean-full", "cat": "sarki", "artist": "Michael Jackson", "genre": "pop", "song": True, "start": 0,
  "level": 1, "ts": "4/4", "sub": 4, "bpm": 90, "goal": 117, "songBpm": 117,
  "title": T("Billie Jean", "Billie Jean", "Billie Jean"),
  "tip": T(
    "Bütün şarkı neredeyse tek groove: hi-hat sekizlik, kick 1 ve 3, trampet 2 ve 4. Asıl iş temposu sabit ve sakin tutmak; hiç hızlanma. Ön nakaratta bazı ölçülerde 4'ün &'inde hi-hat açılır; kıtaların son ölçüsünde 4'te kısa bir trampet atağı var.",
    "Bijna het hele nummer is één groove: hi-hat in achtsten, kick op 1 en 3, snare op 2 en 4. Het echte werk is het tempo strak en rustig houden; nooit versnellen. In het pre-refrein gaat de hi-hat in sommige maten open op de en van 4; in de laatste maat van de coupletten een korte snarefill op 4.",
    "Almost the whole song is one groove: eighths on the hi-hat, kick on 1 and 3, snare on 2 and 4. The real job is keeping the tempo steady and calm; never rush. In the pre-chorus the hi-hat opens on the & of 4 in some bars; the last bar of the verses has a short snare fill on 4."),
  "ytq": "Michael Jackson Billie Jean",
  "yt": {"id": "Kr4EQDVETuA", "map": [[i, t] for i, t in enumerate(MAP)]},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
# the first-song loop (intro + verses 1-2 on the basic beat) leads on to the full song, on the same map
bj = E[[e['id'] for e in E].index('bj-beat-a')]
bj['yt']['map'] = [[i, MAP[i]] for i in range(bj['clip'] + 1)]
bj['full'] = ex['id']
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars', len(MAP), 'map points; bj-beat-a clip', bj['clip'])
