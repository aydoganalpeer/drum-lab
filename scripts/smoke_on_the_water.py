"""Smoke on the Water (Deep Purple): full song from the drum chart Alper sent (12 Dec 2026), written in play order.
The chart's fills mix 32nd notes and 16th-note triplets in one bar, so the song uses the fine grid: sub 24 = 24 steps a
beat (a 16th = 6 steps, a 32nd = 3, a 16th triplet = 4). Repeats are written out (intro 13-16 twice, outro twice), and a
% bar is {"sim": true}, which plays the bar before it, crash included, as the chart's % does.
Sync map (scripts/smoke_on_the_water_map.json): measured from the official album audio (qK7j_EERgT4, 2024 remaster) in the
app's browser: DP beat tracking from the hi-hat entrance (17.61 s = bar 8), checked bar by bar against the chart's hits
(median shift 5 ms); bars 0-7 from the guitar riff (each riff starts a 2-bar phrase: 0.351, 4.65, 8.951, 13.275 s).
Sung line starts (lrclib, times only) fall on bars 24, 40, 54, 70, 112, 128. The album's outro is longer than the chart's:
the chart's 6-bar outro group is played 4 times (24 bars) and the fade ends around bar 158.
Run from the repo root: python3 scripts/smoke_on_the_water.py   (safe to run twice), then easier.py and levels6.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
RES = 96                                   # 4 beats x 24 steps

def q(b, k=0): return (b - 1) * 24 + k * 6          # beat b (1-4), its k-th 16th (0 = the beat, 2 = the &)
def t32(b, k): return (b - 1) * 24 + k * 3          # beat b, its k-th 32nd (0-7)
def tr(b, k): return (b - 1) * 24 + k * 4           # beat b, its k-th 16th-triplet note (0-5; 3-5 = from the &)

def bar(**parts):
    """parts: instrument -> list of steps; a step may be (step, char) for another mark ('t' = tied, not played)"""
    out = {}
    for k, v in parts.items():
        s = ['-'] * RES
        for i in v:
            if isinstance(i, tuple): s[i[0]] = i[1]
            else: s[i] = 'x'
        out[k] = ''.join(s)
    return out

B4 = [q(1), q(2), q(3), q(4)]                       # the four beats
ALL16 = [q(b, k) for b in (1, 2, 3, 4) for k in range(4)]
HH16 = [x for x in ALL16 if x not in (q(2), q(4))]  # 16ths on the hi-hat, the snare takes 2 and 4
E8 = [q(b, k) for b in (1, 2, 3, 4) for k in (0, 2)]
SIM = {"sim": True}

IH  = bar(HH=ALL16)                                                    # intro: hi-hat alone
P   = bar(HH=HH16, SN=[q(2), q(4)])                                    # intro: + snare
R   = bar(HH=HH16, SN=[q(2), q(4)], BD=B4)                             # the riff groove
RC  = bar(CR=[0], HH=[x for x in HH16 if x], SN=[q(2), q(4)], BD=B4)
F20 = bar(HH=[q(1, k) for k in range(4)], BD=[0],
          SN=[t32(2, 0)] + [t32(2, k) for k in range(4, 8)] + [t32(3, 0), t32(3, 2), t32(3, 6), t32(3, 7)] + [t32(4, 0), t32(4, 2), t32(4, 4)])
V   = bar(HH=E8, SN=[q(2), q(4)], BD=[q(1), q(1, 2), q(3), q(3, 2)])  # verse: kick 1 & 3 &, snare 2 and 4
VC  = bar(CR=[0], HH=E8[1:], SN=[q(2), q(4)], BD=[q(1), q(1, 2), q(3), q(3, 2)])
V28 = bar(HH=E8[:4], BD=[q(1), q(1, 2)], SN=[q(2), q(3, 1), q(3, 2)], T1=[q(3), q(3, 3)], T2=[q(4)], FT=[q(4, 1), q(4, 2)])
F36 = bar(FT=[0, tr(4, 2)], SN=[t32(1, k) for k in range(4, 8)] + [t32(2, 0)] + [t32(2, k) for k in range(4, 8)] + [q(3), q(3, 2), tr(4, 0)],
          T1=[tr(4, 1)], BD=[q(4, 2)])
C1  = bar(CR=[0], HH=[q(2), q(3), q(4)], BD=[q(1), q(3), q(3, 2)], SN=[q(2), q(4)])          # chorus
C2  = bar(CR=[0], HH=[q(2), q(3)], BD=[q(1), q(3)], SN=[q(2), q(4, 1), q(4, 2)], T1=[q(4)])
C3  = bar(CR=[0, q(4, 2)], HH=[q(2), q(3), q(4)], BD=[q(1), q(2, 2), q(3, 2), q(4, 2)], SN=[q(2), q(3), q(4)])
C4  = bar(CR=[(0, 't'), q(4)], HH=[q(2)], BD=[q(1, 2), q(4)], SN=[q(2), q(3, 1), q(3, 2), q(3, 3)], T1=[q(3)])
C5  = bar(CR=[0], HH=[q(2), q(3), q(4)], BD=[q(1), q(3, 2), q(4, 2)], SN=[q(2), q(3)])
C6  = bar(CR=[0], HH=[q(2), q(3)], BD=[q(1)], SN=[q(2), q(3), tr(3, 3), tr(3, 4), tr(3, 5), q(4)])
C2b = bar(CR=[0], HH=[q(2), q(3)], BD=[q(1), q(3), q(3, 2)], SN=[q(2), tr(4, 1), tr(4, 2), q(4, 2)], T1=[tr(4, 0)])
C6b = bar(CR=[0], HH=[q(2), q(3)], BD=[q(1), q(4)], SN=[q(2), q(3), tr(3, 3), q(4, 2)], T1=[tr(3, 4)], FT=[tr(3, 5)])
C7  = bar(CR=[0], HH=[q(2), q(3), q(3, 2)], BD=[q(1)], SN=[q(2), q(3), q(3, 2), tr(4, 1), tr(4, 2), q(4, 2)], T1=[tr(4, 0)])
F50 = bar(HH=[q(1, k) for k in range(4)] + [t32(2, 2)], BD=[0, q(4, 2)],
          SN=[t32(2, 0)] + [t32(2, k) for k in range(4, 8)] + [q(3), q(3, 1), q(3, 3), q(4)], T1=[q(3, 2), q(4, 1)])
V58 = bar(HH=E8[:6], BD=[q(1), q(1, 2), q(3), q(3, 2)], SN=[q(2), q(4, 2), q(4, 3)], FT=[q(4)])
F66 = bar(T1=[q(1), q(3), q(3, 1), q(3, 2)], SN=[q(1, 1), q(1, 3), q(2), q(2, 1), q(2, 3)], T2=[q(3, 3)],
          FT=[tr(4, 0), tr(4, 1), tr(4, 2), q(4, 2)])
F108 = bar(HH=[q(1, k) for k in range(4)], BD=[0], SN=[q(2), q(2, 1), q(2, 3)], T1=[q(3), q(3, 1)], T2=[q(3, 3)], FT=[q(4), q(4, 1), q(4, 2)])
V112 = bar(CR=[0], HH=E8[1:6], BD=[q(1), q(1, 2), q(3), q(3, 2)], SN=[q(2), q(4, 1), q(4, 2)], T1=[q(4)])
F116 = bar(HH=[q(1), q(2, 2), q(3, 2)], SN=[q(1), tr(1, 3), q(2, 2), q(3, 2)], T1=[tr(1, 4), q(4), q(4, 1)], T2=[tr(1, 5)], BD=[q(2)], FT=[q(4, 2)])
F124 = bar(SN=[q(1), q(1, 1), q(1, 2), q(3)], T1=[q(2), q(2, 1), q(2, 2)], T2=[q(3, 1), q(3, 2), q(3, 3)], FT=[q(4), q(4, 1), q(4, 2)])
SC  = bar(CR=[0], SN=ALL16, BD=B4)                                     # guitar solo: 16ths on the snare
S   = bar(SN=ALL16, BD=B4)
S88 = bar(SN=[q(b, k) for b in (1, 2) for k in range(4)] + [q(3), q(3, 1), q(3, 3)] + [t32(4, 0), t32(4, 2), t32(4, 3), t32(4, 4)], BD=B4)
S92 = bar(SN=[q(1), q(1, 1), q(1, 3), q(2), q(2, 1), q(2, 3), q(3, 2), q(3, 3)], T1=[q(3)], T2=[q(4, 1)], FT=[q(4, 2), q(4, 3)], BD=B4)
S95 = bar(SN=[q(b, k) for b in (1, 2, 3) for k in range(4)] + [q(4), q(4, 2)], BD=B4)
S96 = bar(SN=[0] + [tr(1, k) for k in (3, 4, 5)] + [tr(b, k) for b in (2, 3) for k in range(6)] + [tr(4, k) for k in (0, 1, 2)] + [q(4, 2)])
B97 = bar(CR=[0], HH=[q(2), q(3), q(4)], BD=[q(1), q(3, 2), q(4, 3)], SN=[q(2), q(4)])       # after the solo
B98 = bar(HH=[q(1), q(2)], BD=[q(1), q(1, 2)], SN=[q(2), t32(3, 2), t32(3, 3), t32(3, 4), t32(3, 6), q(4, 1), q(4, 2)], FT=[q(3)])
B99 = bar(CR=[0], HH=[q(2), q(3), q(4)], BD=[q(1), q(2, 3), q(3), q(3, 2)], SN=[q(2), q(4)])
B100 = bar(HH=[q(1), q(2)], CR=[q(3, 2), q(4, 2)], SN=[q(1), q(2), t32(2, 6), t32(2, 7), q(3), q(4, 2)], BD=[q(1, 2), q(3, 2)])

def sticking(nbars, marks):   # marks: (bar index in the line, step, letter)
    st = [' '] * (nbars * RES)
    for bi, stp, ch in marks: st[bi * RES + stp] = ch
    return ''.join(st)
RRLL = lambda bi, b: [(bi, t32(b, 4), 'R'), (bi, t32(b, 5), 'R'), (bi, t32(b, 6), 'L'), (bi, t32(b, 7), 'L')]

def L(tr_, nl, en, bars, marks=None):
    l = {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}
    if marks: l["st"] = sticking(len(bars), marks)
    return l
intro = [{"mr": 8}] + [IH] * 4 + [P] * 8 + [R] * 3 + [F20]
outro = [RC, R, SIM, SIM, SIM, SIM]
lines = [
  L('Giriş', 'Intro', 'Intro', intro, RRLL(len(intro) - 1, 2) + [(len(intro) - 1, t32(3, 6), 'L'), (len(intro) - 1, t32(3, 7), 'L')]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [VC, V, SIM, VC, VC, SIM, SIM, V28, VC, SIM, SIM, SIM, VC, SIM, SIM, F36], RRLL(15, 1) + RRLL(15, 2)),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [C1, C2, C3, C4, C5, C6]),
  L('Riff', 'Riff', 'Riff', [RC, R, R, R, R, R, R, F50], RRLL(7, 2)),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [VC, V, SIM, SIM, VC, V, SIM, V58, VC, V, SIM, SIM, SIM, SIM, SIM, F66]),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', [C1, C2b, C3, C4, C1, C2b]),
  L('Riff 2', 'Riff 2', 'Riff 2', [RC, R, SIM, SIM, SIM, SIM, SIM, R]),
  L('Gitar solosu', 'Gitaarsolo', 'Guitar solo', [SC, S, SIM, SIM, SIM, SIM, SIM, S88, SC, S, SIM, S92, SC, S, S95, S96]),
  L('Ara', 'Break', 'Break', [B97, B98, B99, B100]),
  L('Riff 3', 'Riff 3', 'Riff 3', [RC, R, SIM, SIM, SIM, SIM, SIM, F108]),
  L('Kıta 3', 'Couplet 3', 'Verse 3', [VC, V, SIM, V112, VC, SIM, SIM, F116, VC, V, SIM, VC, V, SIM, SIM, F124]),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', [C1, C6b, C3, C4, C1, C7]),
  L('Çıkış (ses kısılarak biter)', 'Outro (fade-out)', 'Outro (fades out)', outro * 4),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 158, n
for l in lines:
    for b in l['bars']:
        for k, v in b.items():
            if k not in ('sim', 'mr'): assert len(v) == RES, (l['name']['en'], k, len(v))
ex = {
  "id": "smoke-on-the-water", "cat": "sarki", "artist": "Deep Purple", "genre": "rock", "song": True, "start": 0,
  "level": 4, "ts": "4/4", "sub": 24, "bpm": 112, "goal": 115, "songBpm": 115,
  "title": T("Smoke on the Water", "Smoke on the Water", "Smoke on the Water"),
  "tip": T(
    "Şarkı gitarın riff’iyle başlar; davul önce hi-hat’te 16’lıklarla girer, sonra trampet 2 ve 4’te, sonra kick her vuruşta. Kıtada hi-hat sekizlik, kick 1 ve 3’te ikişer sekizlik (1 & 3 &), trampet 2 ve 4. Nakaratta hi-hat dörtlük ve kick yer değiştirir. Ataklarda 32’likler (R R L L) ve 16’lık triplet’ler var: önce yavaş çal. Gitar solosunda trampette düz 16’lıklar, kick dörtlük.",
    "Het nummer begint met de gitaarriff; de drums komen eerst binnen met 16den op de hi-hat, dan de snare op 2 en 4, dan de kick op elke tel. In het couplet hi-hat in achtsten, kick twee achtsten op 1 en 3 (1 en 3 en), snare op 2 en 4. In het refrein hi-hat in kwarten en een kick die verschuift. In de fills zitten 32sten (R R L L) en 16de triolen: speel ze eerst langzaam. In de gitaarsolo gewone 16den op de snare, kick in kwarten.",
    "The song starts with the guitar riff; the drums come in first with 16ths on the hi-hat, then the snare on 2 and 4, then the kick on every beat. In the verse eighths on the hi-hat, two eighths on the kick on 1 and 3 (1 & 3 &), snare on 2 and 4. In the chorus quarter notes on the hi-hat and a kick that moves around. The fills have 32nd notes (R R L L) and 16th-note triplets: play them slowly first. In the guitar solo straight 16ths on the snare, kick on the quarter notes."),
  "ytq": "Deep Purple Smoke on the Water Machine Head",
  "yt": {"id": "qK7j_EERgT4", "map": json.load(open('scripts/smoke_on_the_water_map.json'))},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars')
