"""Vultures (John Mayer): full song from the PDF chart Alper sent (13 Dec 2026; the chart's source and transcriber are
not named on the site). 101 bars, sixteenth grid; bar 0 is the pickup (snare on 4), so our bar n = the chart's bar n+1.
One groove all through (eighth-note hi-hat, kick 1 and 3, snare 2 and 4) with three kick shapes: 1-3, 1-3-3& and
1-3-4&. Every 4th bar ends a phrase: an open hi-hat on 3& (or on 3 and 3&), the hi-hat closed with the foot on 4,
mostly with a kick on 3& and 4&. A crash (on the record a dark ride used as a crash) on 1 at the re-intro, chorus 2,
both solos, chorus 3 and three times in the outro. The keyboard solo ends with a snare figure on 3 e & a / 4
(the e a ghost note), verse 3 with snare on 3& and 4, the outro has two other one-bar variations.
Sections (the chart's, they match the sung lines: lrclib, times only, verse 1 at bar 9, chorus at 17, verse 2 at 29,
verse 3 at 61): intro 9, verse 1 8, chorus 1 8, re-intro 4, verse 2 8, chorus 2 8, guitar solo 8, keyboard solo 8,
verse 3 8, chorus 3 8, outro 24 (fades out).
Sync: album audio 9WDkazi__Bw, the map the first-song loop (`vultures`) already uses (measured from the audio on
11 Dec, checked ±8 ms); its bars are the same as here. The loop gets `full: 'vultures-full'`, so its page leads on to
this song ("Hazır mısın? Tam şarkı").
Run from the repo root: python3 scripts/vultures.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
E = d['exercises']; ids = [e['id'] for e in E]
loop = E[ids.index('vultures')]

def e8(pos, ch='x'):
    """eighth-note positions (0..7) on the 16th grid"""
    s = ['-'] * 16
    for p in pos: s[2 * p] = ch
    return ''.join(s)

def bar(hh=range(8), o=(), bd=(0, 4), sn=(2, 6), hf=(), cr=False):
    b = {}
    h = ['-'] * 16
    for p in hh: h[2 * p] = 'x'
    for p in o: h[2 * p] = 'o'
    if cr: h[0] = '-'
    b["HH"] = ''.join(h)
    if cr: b["CR"] = e8([0])
    b["SN"] = e8(sn); b["BD"] = e8(bd)
    if hf: b["HF"] = e8(hf)
    return b

A  = bar()                                   # kick 1, 3
B  = bar(bd=(0, 4, 5))                       # kick 1, 3, 3&
C  = bar(bd=(0, 4, 7))                       # kick 1, 3, 4&
G  = bar(bd=(0, 5, 7))                       # kick 1, 3&, 4& (outro)
AC = bar(cr=True)                            # crash on 1
END = dict(hh=(0, 1, 2, 3, 4, 6, 7), o=(5,), hf=(6,))
E1 = bar(hh=(0, 1, 2, 3, 6, 7), o=(4, 5), bd=(0, 4, 5), hf=(6,))       # open 3 and 3&
E2 = bar(bd=(0, 4, 5, 7), **END)                                       # open 3&, kick 3& and 4&
E4 = bar(bd=(0, 4, 5), **END)                                          # open 3&, kick 3&
E5 = bar(hh=(0, 1, 2, 3, 4, 7), o=(5,), bd=(0, 4, 5, 7), hf=(6,))      # as E2, no hi-hat on 4
E3 = bar(hh=(0, 1, 2, 3), o=(4, 5), bd=(0, 4, 5, 7), hf=(7,))          # open 3 and 3&, foot on 4&
E7 = bar(hh=(0, 1, 2, 3, 6, 7), o=(4, 5), bd=(0, 4, 5, 7), hf=(6,))    # open 3 and 3&, kick 3& and 4&
F3 = bar(bd=(0, 4, 7), sn=(2, 5, 6))                                   # snare 2, 3&, 4
FV = {"HH": "x-x-x-x-x-------", "SN": "----x-----x-x---", "BD": "x-------x-----x-"}   # verse 3 end
FK = {"HH": "x-x-x-x-x-------", "SN": "----x----gxxx---", "BD": "x-------x-----x-"}   # keyboard solo end
PICK = {"SN": e8([6])}

def L(tr_, nl, en, bars):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev) else dict(b)); prev = b
    return {"name": T(tr_, nl, en), "bars": out}

lines = [
  L('Giriş', 'Intro', 'Intro', [PICK, A, B, A, B, A, B, A, E1]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [A, C, A, C, A, C, A, E2]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [A, B, A, B, A, B, A, E3]),
  L('Giriş tekrar', 'Intro herhaald', 'Re-intro', [AC, B, A, E4]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [A, C, A, C, A, C, A, E4]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [AC, B, A, E4, A, B, A, E5]),
  L('Gitar solosu', 'Gitaarsolo', 'Guitar solo', [AC, C, A, E4, A, C, A, E2]),
  L('Klavye solosu', 'Keyboardsolo', 'Keyboard solo', [AC, B, A, E2, A, E2, A, FK]),
  L('Kıta 3', 'Couplet 3', 'Verse 3', [A, C, A, C, A, C, A, FV]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [AC, E4, A, E2, A, E2, A, E7]),
  L('Çıkış (ses kısılarak biter)', 'Outro (fade-out)', 'Outro (fades out)',
    [AC, E7, A, E2, A, E2, AC, F3, A, C, A, B, A, G, A, E2, AC, B, A, B, A, B, A, E2]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 101, n
M = [p for p in loop['yt']['map'] if p[0] <= n]
if M[-1][0] < n:
    (a, ta), (b, tb) = [p for p in loop['yt']['map'] if p[0] < n][-1], [p for p in loop['yt']['map'] if p[0] > n][0]
    M.append([n, round(ta + (tb - ta) * (n - a) / (b - a), 3)])
ex = {
  "id": "vultures-full", "cat": "sarki", "artist": "John Mayer", "genre": "rock", "song": True, "start": 0,
  "level": 3, "ts": "4/4", "sub": 4, "bpm": 80, "goal": 98, "songBpm": 98,
  "title": T("Vultures", "Vultures", "Vultures"),
  "tip": T(
    "Şarkı baştan sona tek groove: hi-hat sekizlik (vuruşlarda sağ el biraz vurgulu), kick 1 ve 3, trampet 2 ve 4; kick bazen 3'ün ve'sinde, bazen 4'ün ve'sinde de var. Her dördüncü ölçünün sonunda hi-hat 3'ün ve'sinde açılır ve 4'te ayakla kapanır. Ses seviyesini hep aynı tut, rahat ve gevşek çal.",
    "Het hele nummer is één groove: hi-hat in achtsten (rechterhand iets geaccentueerd op de tellen), kick op 1 en 3, snare op 2 en 4; de kick soms ook op de en van 3 of van 4. Aan het eind van elke vierde maat gaat de hi-hat open op de en van 3 en dicht met de voet op 4. Houd het volume gelijk, speel ontspannen.",
    "One groove all through: eighths on the hi-hat (the right hand slightly accented on the beats), kick on 1 and 3, snare on 2 and 4; the kick sometimes also on the & of 3 or of 4. At the end of every fourth bar the hi-hat opens on the & of 3 and closes with the foot on 4. Keep the same volume all the way, play relaxed."),
  "ytq": "John Mayer Vultures",
  "yt": {"id": loop['yt']['id'], "map": M},
  "lines": lines,
}
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
loop['full'] = ex['id']
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars', len(M), 'map points, last', M[-1])
