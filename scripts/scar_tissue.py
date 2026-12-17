"""Scar Tissue (Red Hot Chili Peppers): the full song from the scrolling drum chart video Alper sent (17 Dec 2026; the video,
its channel and the transcriber are not named on the site). 78 bars, 16th grid, swung 16ths (the chart: "swung 16ths",
a 16th pair = a triplet quarter and eighth), the chart's own sections. Alper: this is the hardest level; he writes the
easier levels in MuseScore and sends them back.
How it was read: the video in the app's browser on Alper's Mac, its frames compared in the page to find the page turns (a
page = 2 systems of 2 bars, every 10.7 s), each page and every fill bar taken at the display's resolution and read bar by bar.
The groove: hi-hat in eighths, kick 1, 1a, 3&, snare 2, 2a, 4; every second bar a ghost snare on the e of 1 (B); open
hi-hat on 4& (on 4 and 4& before a new section), crash on 1 of a section. Instrumentals: no open hi-hat, kick on 3e 3& (I)
or the plain groove. Fills on beat 3-4: open hi-hat on 3, snare 3&, 16ths on snare and toms. Bars 35-38 (verse 4): the hands rest,
the hi-hat foot on 2 and 4 (a flam on 1 of 35, a drag into the fill at the end of 38). The end: a ritardando with eighth
triplets around the kit and a crash with the kick under a fermata.
Sections against the record (synced-lyrics line times only, lrclib): verse lines at 12.7, 34.0, 71.7, 93.7 and 142.5 s and
chorus lines at 23.2, 44.3, 83.0, 104.1 and 153.8 s fall in the chart's sections, so the chart's 4 bars where the hands rest
(35-38) are verse 4 and its "verse 4" (53) is verse 5; the instrumentals are at 60.5-71.7 s (interlude), 121.6-142.5 s
(guitar solo) and from 167.2 s (outro solo).
Sync: album audio tpYdGgzCW-M (Red Hot Chili Peppers - Topic, 3:36; the same as the beat exercise senkop-3). The map, one
point a bar, in scripts/scar_tissue_map.json, measured 17 Dec in the app's browser on Alper's Mac (in-page capture of the
record, calibration from the player clock, spread 3 ms): each bar's written kick, snare and crash (with the swing) against
the record's onsets, all bars at once with a smooth tempo (a Viterbi path), ~89.2 BPM, bar 4 (verse 1, crash) = 10.823 s.
Against the grid an eighth note away the kick and snare fit 3 times worse. The capture first left out the recorder's own delay
(0.364 s; Alper's iPhone recording of 17 Dec: the drums came that much after the song); the map file is corrected, and
agrees with the separate 11 Dec measurement of the verse (tests/test_data.py checks bar 4). Bars 0-2 (guitar alone) continue the tempo
backwards; bar 77 (the fermata) gets 2.75 s.
Run from the repo root: python3 scripts/scar_tissue.py   (safe to run twice), then musescore.py apply, levels6.py and
easier.py"""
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


H8 = "x-x-x-x-x-x-x-x-"            # hi-hat in eighths
H8O = "x-x-x-x-x-x-x-o-"           # open on 4&
H8OO = "x-x-x-x-x-x-o-o-"          # open on 4 and 4&
HC = "--x-x-x-x-x-x-x-"            # crash on 1 takes the hi-hat's place
HCO = "--x-x-x-x-x-x-o-"
KA, SA = "x--x------x-----", "----x--x----x---"     # kick 1, 1a, 3&; snare 2, 2a, 4
SB = "-g--x--x----x---"                              # ... with the ghost on the e of 1
CR1 = "x---------------"

A1 = bar(CR=CR1, HH=HCO, SN=SA, BD=KA)      # crash on 1, open on 4&
A0 = bar(HH=H8O, SN=SA, BD=KA)              # no ghost, open on 4&
B = bar(HH=H8O, SN=SB, BD=KA)               # ghost on 1e, open on 4&
B2 = bar(HH=H8OO, SN=SB, BD=KA)             # ... open on 4 and 4&
AC = bar(CR=CR1, HH=HC, SN=SA, BD=KA)       # instrumental: crash, no open hi-hat
AP = bar(HH=H8, SN=SA, BD=KA)               # the plain groove
I1 = bar(CR=CR1, HH=HCO, SN=SA, BD="x--x-----xx-----")   # instrumental 1: kick on 3e and 3&
I0 = bar(HH=H8O, SN=SA, BD="x--x-----xx-----")
PICK = bar(SN={13: 'X', 14: 'X', 15: 'g'})               # bar 4: two accents and a ghost into the verse
# fills: open hi-hat on 3, snare 3&, 16ths from 4 (kick on 3 under them)
F22 = bar(CR=CR1, HH={2: 'x', 4: 'x', 6: 'x', 8: 'o'}, SN={4: 'x', 7: 'x', 10: 'x', 12: 'x', 13: 'x'}, T1={14: 'x'}, BD={0: 'x', 3: 'x', 8: 'x'})
F26 = bar(HH={0: 'x', 2: 'x', 4: 'x', 6: 'x', 8: 'x', 10: 'o'}, HF={12: 'x'}, SN={4: 'x', 7: 'x', 12: 'x', 13: 'x'}, T1={14: 'x'}, BD={0: 'x', 3: 'x', 10: 'x'})
F44 = bar(CR=CR1, HH={2: 'x', 4: 'x', 6: 'x', 8: 'o'}, SN={4: 'x', 7: 'x', 10: 'x', 12: 'x'}, T1={13: 'x', 14: 'x'}, FT={15: 'x'}, BD={0: 'x', 3: 'x', 8: 'x'})
F56 = bar(CR=CR1, HH={2: 'x', 4: 'x', 6: 'x', 8: 'o'}, SN={4: 'x', 7: 'x', 10: 'x', 12: 'x'}, T1={13: 'x'}, FT={14: 'x', 15: 'x'}, BD={0: 'x', 3: 'x', 8: 'x'})
# instrumental endings: snare 2 2&, kick 2a, snare 3e, kick 3a
F48 = bar(CR={15: 'x'}, HH=H8, SN=SA, BD=KA)                                   # crash on 4a into the next phrase
F52 = bar(HH=H8, SN="----x-x--x--x--x", BD="x--x---x---x----")                # ... snare 4 and 4a
F66 = bar(CR={15: 'x'}, HH=H8, SN="----x-x--x--x---", BD="x--x---x---x----")  # ... snare 4, crash 4a
F74 = bar(HH=H8, SN="----x-x--x--x-x-", BD="x--x---x---x----")                # ... snare 4 and 4&
E1 = bar(CR=CR1, HH=HC, SN="----x--x----x--x", BD=KA)   # the last instrumental: snare 4 and 4a
E0 = bar(HH=H8, SN="----x--x----x--x", BD=KA)
# bars 35-38: hands rest, hi-hat foot on 2 and 4
FOOT = {4: 'x', 12: 'x'}
R35 = bar(SN={0: 'f'}, HF=FOOT)
R36 = bar(HF=FOOT)
R38 = bar(HF=FOOT, SN={10: 'd', 12: 'x'}, T1={13: 'x', 14: 'x'}, FT={15: 'x'})
# the end (its own line on a 24-step grid: eighth triplets in bar 77)
def b24(**parts):
    out = {}
    for k, v in parts.items():
        s = ['-'] * 96
        for i, c in v.items(): s[i] = c
        out[k] = ''.join(s)
    return out
q = lambda st: st * 6            # a 16th step on the 24 grid
tr = lambda beat, k: (beat - 1) * 24 + k * 8   # an eighth triplet: beat 1-4, k 0-2
END75 = b24(CR={0: 'x'}, HH={q(i): 'x' for i in (2, 4, 6, 8, 10, 12, 14)}, SN={q(4): 'x', q(7): 'x', q(12): 'x', q(15): 'x'}, BD={q(0): 'x', q(3): 'x', q(10): 'x'})
END76 = b24(HH={q(i): 'x' for i in range(0, 16, 2)}, SN={q(4): 'x', q(7): 'x', q(12): 'x', q(15): 'g'}, BD={q(0): 'x', q(3): 'x', q(10): 'x'})
END77 = b24(HH={q(0): 'x', q(2): 'x', q(4): 'x', q(6): 'x'}, SN={q(4): 'x', tr(3, 0): 'x', tr(3, 1): 'x', tr(3, 2): 'x'},
            T1={tr(4, 0): 'x', tr(4, 1): 'x'}, FT={tr(4, 2): 'x'}, BD={q(0): 'x', q(3): 'x'})
END78 = b24(CR={0: 'x'}, BD={0: 'x'})


def L(tr_, nl, en, bars, **kw):
    out, prev = [], None
    for b in bars:
        out.append({"sim": True} if (prev is not None and b is prev and 'mr' not in b) else dict(b)); prev = b
    return dict({"name": T(tr_, nl, en), "bars": out}, **kw)


lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 3}, PICK]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [A1, B, B, B2]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [A1, B, A0, B]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [A0, B, B, B]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [A1, B, B, B, B, F22]),
  L('Ara', 'Tussenspel', 'Interlude', [I1, I0, I0, F26]),
  L('Kıta 3', 'Couplet 3', 'Verse 3', [A0, B, B, B]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [A1, B, B, B]),
  L('Kıta 4', 'Couplet 4', 'Verse 4', [R35, R36, R36, R38]),
  L('Nakarat 4', 'Refrein 4', 'Chorus 4', [A1, B, B, B, B2, F44]),
  L('Gitar solosu 1', 'Gitaarsolo 1', 'Guitar solo 1', [AC, AP, AP, F48, AC, AP, AP, F52]),
  L('Kıta 5', 'Couplet 5', 'Verse 5', [A1, B, B, F56]),
  L('Nakarat 5', 'Refrein 5', 'Chorus 5', [A1, B, B, B, B2, F44]),
  L('Gitar solosu 2', 'Gitaarsolo 2', 'Guitar solo 2', [AC, AP, AP, F66, AC, AP, AP, F52, E1, E0, AP, F74]),
  L('Bitiş', 'Slot', 'Ending', [END75, END76, END77, END78], sub=24),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 78, n
for l in lines:
    w = 96 if l.get('sub') == 24 else 16
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == w, (l['name']['en'], k, v)
try:
    M = json.load(open('scripts/scar_tissue_map.json'))    # measured from the album audio, one point a bar
except FileNotFoundError:
    M = [[3, 8.13], [4, 10.823], [20, 53.8], [n, round(10.823 + (n - 4) * 2.686, 3)]]   # from senkop-3, until measured
ex = {
  "id": "scar-tissue", "cat": "sarki", "artist": "Red Hot Chili Peppers", "genre": "rock", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 4, "swing": round(1 / 3, 4), "bpm": 75, "goal": 90, "songBpm": 90,
  "title": T("Scar Tissue", "Scar Tissue", "Scar Tissue"),
  "tip": T(
    "Swing'li onaltılıklar: 1 e & a'da e ve a geç gelir (triplet hissi). Groove: hi-hat sekizlik, kick 1, 1a ve 3&, trampet 2, 2a ve 4; iki ölçüde bir 1'in e'sinde hayalet nota, 4&'de açık hi-hat. Ataklar 3'te açık hi-hat, 3&'de trampetle başlar. Kıta 4'te eller durur, hi-hat ayakla 2 ve 4'te.",
    "Geswingde zestienden: de e en de a van 1 e & a komen later (triolengevoel). Groove: hi-hat in achtsten, kick op 1, 1a en 3&, snare op 2, 2a en 4; om de maat een ghost note op de e van 1, open hi-hat op 4&. Fills beginnen met open hi-hat op 3 en snare op 3&. In couplet 4 rusten de handen, de hi-hat met de voet op 2 en 4.",
    "Swung sixteenths: the e and the a of 1 e & a come late (a triplet feel). Groove: eighths on the hi-hat, kick on 1, 1a and 3&, snare on 2, 2a and 4; every other bar a ghost note on the e of 1, open hi-hat on 4&. Fills start with an open hi-hat on 3 and the snare on 3&. In verse 4 the hands rest, the hi-hat foot plays 2 and 4."),
  "ytq": "Red Hot Chili Peppers Scar Tissue",
  "yt": {"id": "tpYdGgzCW-M", "map": M},
  "lines": lines,
}
# the beat exercise senkop-3 (the first verse in a loop, its bar k = our bar k + 4) uses the same record: its old map
# (11 Dec) was an eighth note early (0.36 s): the pickup snares on 4e and 4& sound at 10.73 and 10.85 s and the crash and
# kick of verse 1 at 11.18 s, where this measurement puts them. It takes the measured bars now.
if 'senkop-3' in ids and len(M) > 20:
    S3 = E[ids.index('senkop-3')]
    S3['yt']['map'] = [[m - 4, t] for m, t in M if 3 <= m <= 22]
    S3['full'] = 'scar-tissue'   # "Hazır mısın? Tam şarkı" under the loop
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars, map', M[0], M[-1])
