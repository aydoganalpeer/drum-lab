"""Roxanne (The Police): full song from the drum chart Alper sent (11 Dec 2026), written in play order
(repeats and the D.S. al Coda opened up), plus its verse groove as two Common beats (Bilinen beat'ler) exercises.
Run from the repo root: python3 scripts/roxanne.py   (safe to run twice)"""
import json, sys
P = 'exercises.json'
d = json.load(open(P))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}

def bar(**k):
    """8th-note strings (8 chars) become the 16th grid; 16-char strings stay as they are"""
    o = {}
    for n, v in k.items():
        if isinstance(v, str) and len(v) == 8: v = ''.join(c + '-' for c in v)
        o[n] = v
    return o

# ---- the chart's bars (positions: 1 & 2 & 3 & 4 &) ----
PU  = bar(HH="-------o")                                              # pickup: open hi-hat on 4&
I1  = bar(HH="xxxxxxxo")                                              # guitar and hi-hat only
I3  = bar(HH="xxxxxxxo", SN="--x-----", BD="-x------")                # kick on 1&, snare on 2
I8  = bar(HH="xxxxxx--", SN="--x---f-", BD="-x-----x", CR="-------x")  # flam on 4, crash + kick on 4&
STP = bar(CR="t-------", BD="x-------")                               # crash rings on (tied), kick on 1
TRP = {"HH": "---------------------xxx"}                              # 16th-note triplet on 4& (grid of 6 per beat)
V   = bar(HH="xxxxxxxo", SN="--x---x-", BD="-x------")                # verse groove
V1  = bar(HH="xoxxxxxo", SN="--x---x-", BD="-x------")                # open on 1& and 4&
E1b = bar(HH="xxxxx---", SN="--x--x--", T1="------x-", BD="-x-----x", CR="-------x")
E2b = bar(HH="xxxxx---", SN="--x-----", T2="-----x--", FT="------x-", BD="-x-----x", CR="-------x")
PUo = bar(HH="-------o")
PUa = bar(HH="-------X")                                              # accented hi-hat into the pre-chorus
PA  = bar(HH="XxXxXXxX", SN="--x-----", BD="-x------", T2="------xx")  # accents 1 2 3 3& 4&, tom 2 on 4 4&
PB  = bar(HH="XxXxXXxX", SN="--x-----", BD="-x------", FT="------xx")  # floor tom on 4 4&
P6  = bar(HH="XxXxX---", SN="--x-----", BD="-x-----x", T2="-----x--", FT="------x-", CR="-------x")
P7  = bar(CR="t-------", BD="x-------", T1="-----xxx", FT="-----xxx")
P8  = bar(T1="xxxx----", FT="xxxx----", SN="----f---", HH="-----o--", BD="-----x-x", HF="------x-", CR="-------x")
KC  = "xx-xxx-x"                                                       # chorus kick: 1 1& 2& 3 3& 4&
C1  = bar(HH="xxxxxxxx", SN="--x---x-", BD="-x--xx-x")
C2  = bar(HH="xxxxxoxo", SN="--x---x-", BD=KC)                         # open on 3& and 4&
C3  = bar(CR="x-------", HH="-xxxxxxx", SN="--x---x-", BD=KC)          # crash on 1
C8  = bar(CR="--x-----", HH="xx-xxoxo", SN="--x---x-", BD=KC)          # crash on 2
C10 = bar(CR="--x--x-x", HH="xx-xx---", SN="--x---x-", BD=KC)          # crashes on 2, 3&, 4&; snare alone on 4
T1b = bar(HH="xxxxxxxx", SN="--x---x-", BD="x-------")
T2b = {"HH": "x-x-x-x-x-x-x-xx", "SN": "----x-------xx--"}            # 16ths on beat 4: snare snare hat hat
B1  = bar(HH="xxxxxxxo", SN="--x-----", BD="-x------")                # bridge: no snare on 4 in the first bar
O6  = bar(HH="xxxhhhhh", SN="--x---x-", BD=KC)                         # half-open hi-hat (diamonds) from 2&
O7  = bar(CR="x-------", HH="-hhhhhhh", SN="--x---x-", BD=KC)
O8  = bar(CR="-----x-x", HH="hhhhh-h-", SN="--x---x-", BD=KC)
O9  = bar(HH="hhhhhhhh", SN="--x---x-", BD=KC)
O12 = bar(CR="-----x-x", HH="hhhhh-h-", SN="--x-x-x-", BD="xx-x-x-x")  # snare on 2, 3 and 4
O13 = bar(CR="xxxxxxxx", SN="x-x-x-x-", BD="-x-x-x-x")                # crash on every eighth
FD  = bar(RD="xxxxxxxx", T1="x---x---", SN="--x---x-", BD="-x-x-x-x")  # fade: ride, tom 1 on 1 and 3

D = dict
sim = lambda b: D(b, sim=True)
def R(b):
    """the chorus on the ride (Alper, 15 Dec: "in Roxanne the choruses are ride, not hi-hat"): hi-hat notes move to the ride,
    open and half-open hi-hat become plain ride notes (Alper, 15 Dec: the half-open part of the last chorus is ride too)"""
    o = dict(b)
    if 'HH' in o:
        o['RD'] = o.pop('HH').replace('o', 'x').replace('h', 'x')
    return o
L = lambda tr, nl, en, bars, **k: dict({"name": T(tr, nl, en), "bars": bars}, **k)
FADE = 12
lines = [
  L('Giriş', 'Intro', 'Intro', [D(PU), D(I1), sim(I1), D(I3), sim(I3), sim(I3), sim(I3), D(I3), D(I8), D(STP)]),  # the chart's 2-bar repeat of two equal bars = two % signs
  L('Giriş: triplet', 'Intro: triool', 'Intro: triplet', [D(TRP)], sub=6),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [D(V), sim(V), sim(V), sim(V), D(V1), D(E1b), D(STP), D(PUo)]),
  L('Kıta 1 (tekrar)', 'Couplet 1 (herhaling)', 'Verse 1 (repeat)', [D(V), sim(V), sim(V), sim(V), D(V), D(E2b), D(STP), D(PUa)]),
  L('Ön nakarat 1', 'Pre-chorus 1', 'Pre-chorus 1', [D(PA), D(PB), D(PA), D(PB), D(PA), D(P6), D(P7), D(P8)]),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', [R(C1), R(C2), R(C3), R(C2), R(C3), R(C2), R(C3), R(C8), R(C3), R(C10)]),
  L('Ara', 'Tussenstuk', 'Link', [D(T1b), D(T2b)]),
  L('Köprü', 'Brug', 'Bridge', [D(B1), D(V), sim(V), D(V1)]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [D(V), sim(V), sim(V), sim(V), D(V1), D(E1b), D(STP), D(PUo)]),
  L('Kıta 2 (tekrar)', 'Couplet 2 (herhaling)', 'Verse 2 (repeat)', [D(V), sim(V), sim(V), sim(V), D(V), D(E2b), D(STP), D(PUa)]),
  L('Ön nakarat 2', 'Pre-chorus 2', 'Pre-chorus 2', [D(PA), D(PB), D(PA), D(PB), D(PA), D(P6), D(P7), D(P8)]),
  # the album's outro chorus is 8 bars longer than the chart: its 4-bar half-open phrase comes three times
  L('Son nakarat', 'Slotrefrein', 'Outro chorus', [R(C3), R(C2), R(C3), R(C2), R(C3), R(O6), R(O7), R(O8)]
    + [R(O9), sim(R(O9)), R(O7), R(O8)] * 2 + [R(O9), sim(R(O9)), R(O7), R(O12), D(O13), sim(O13)]),
  L('Çıkış (ses kısılarak biter)', 'Outro (fade-out)', 'Outro (fades out)', [D(FD)] + [sim(FD) for _ in range(FADE - 1)]),
]
n = sum(len(l['bars']) for l in lines)
# bar map measured from the album audio (11-12 Dec 2026): DP beat tracking, then per-bar drum-template fit (see CLAUDE.md)
MAP = json.load(open('scripts/roxanne_map.json'))
assert MAP[-1][0] == n, (MAP[-1], n)

ex = {
  "id": "roxanne", "cat": "sarki", "artist": "The Police", "genre": "rock", "song": True, "start": 0,
  "level": 2, "ts": "4/4", "sub": 4, "bpm": 134, "goal": 134,
  "title": T("Roxanne", "Roxanne", "Roxanne"),
  "tip": T(
    "Kıtada kick 1'e değil 1'in “ve”sine gelir, trampet 2 ve 4'te, 4'ün “ve”sinde hi-hat açılır: groove 1'e basmadan, havada gibi akar (Bilinen beat'ler'de tek başına çalışabilirsin). Ön nakaratta hi-hat'te aksanlar (1, 2, 3, 3&, 4&) ve 4'te tomlar; nakaratta kick hareketlenir, 3& ve 4&'te hi-hat açılır. Son nakaratta karo nota başı yarı açık hi-hat. Bölüm düğmeleriyle istediğin yere atla.",
    "In het couplet valt de kick niet op 1 maar op 1-en, snare op 2 en 4, op 4-en gaat de hi-hat open: de groove zweeft, zonder op de 1 te leunen (oefen hem los bij Bekende beats). In de pre-chorus accenten op de hi-hat (1, 2, 3, 3-en, 4-en) en toms op 4; in het refrein wordt de kick drukker en gaat de hi-hat open op 3-en en 4-en. In het slotrefrein is de ruitvormige noot een halfopen hi-hat. Spring met de knoppen naar elk deel.",
    "In the verse the kick lands on the “and” of 1, not on 1, snare on 2 and 4, and the hi-hat opens on the “and” of 4: the groove floats without leaning on the one (practise it on its own in Common beats). The pre-chorus has hi-hat accents (1, 2, 3, 3&, 4&) and toms on 4; in the chorus the kick gets busier and the hi-hat opens on 3& and 4&. In the outro chorus the diamond note head is a half-open hi-hat. Jump anywhere with the section buttons."),
  "ytq": "The Police Roxanne",
  "yt": {"id": "Cdu3a2arXdw", "map": MAP},
  "lines": lines,
}

# the verse groove as exercises in Common beats (Bilinen beat'ler), after Vultures
V0 = bar(HH="xxxxxxxx", SN="--x---x-", BD="-x------")
def cmap(m0, m1):
    """the song map cut to one section; bar 0 = the section's first bar"""
    from bisect import bisect_right
    xs = [p[0] for p in MAP]
    def at(m):
        i = max(0, min(len(MAP) - 2, bisect_right(xs, m) - 1)); a, b = MAP[i], MAP[i + 1]
        return a[1] + (m - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
    return [[k, round(at(m0 + k), 3)] for k in range(0, m1 - m0 + 1)]
v1 = sum(len(l['bars']) for l in lines[:2])  # first bar of verse 1
disp = [
  {"id": "kick-1and", "cat": "temel", "level": 2, "ts": "4/4", "sub": 2, "bpm": 70, "goal": 134,
   "title": T("Kick 1'in “ve”sinde", "Kick op 1-en", "Kick on the “and” of 1"),
   "tip": T("Alışılmadık bir groove: kick 1'de değil, bir sekizlik sonra 1'in “ve”sinde; 1'de sadece hi-hat çalar, trampet yine 2 ve 4'te. Reggae'den gelen bir his, groove 1'e basmadan havada akar (Roxanne'in kıtası böyle). Saymak yardımcı olur: “bir VE iki ve”. Önce yavaş, kick'i hi-hat'in ikinci notasına tam oturt.",
            "Een ongewone groove: de kick valt niet op 1 maar een achtste later, op 1-en; op 1 speelt alleen de hi-hat, de snare blijft op 2 en 4. Een gevoel uit de reggae, de groove zweeft zonder op de 1 te leunen (zo klinkt het couplet van Roxanne). Tellen helpt: “een EN twee en”. Eerst langzaam, de kick precies op de tweede hi-hatnoot.",
            "An unusual groove: the kick doesn't land on 1 but one eighth later, on the “and” of 1; on 1 only the hi-hat plays, and the snare stays on 2 and 4. A feel that comes from reggae: the groove floats without leaning on the one (that's Roxanne's verse). Counting helps: “one AND two and”. Slowly first, with the kick right on the second hi-hat note."),
   "lines": [{"bars": [{"HH": "xxxxxxxx", "SN": "--x---x-", "BD": "-x------"}]}]},
  {"id": "roxanne-verse", "cat": "temel", "artist": "The Police", "level": 2, "ts": "4/4", "sub": 2, "bpm": 134, "goal": 134, "clip": 4,
   "title": T("The Police – Roxanne: kıta", "The Police – Roxanne: couplet", "The Police – Roxanne: verse"),
   "tip": T("Roxanne'nin kıta groove'u: kick 1'in “ve”sinde, trampet 2 ve 4'te, 4'ün “ve”sinde açık hi-hat, sonraki 1'de ayakla kapat. Kıtanın ilk dört ölçüsü şarkıyla döngüde çalar. Şarkının tamamı Şarkı kütüphanesinde.",
            "De couplet-groove van Roxanne: kick op 1-en, snare op 2 en 4, open hi-hat op 4-en, op de volgende 1 met de voet dicht. De eerste vier maten van het couplet lopen in een loop mee met het nummer. Het hele nummer staat in de songbibliotheek.",
            "Roxanne's verse groove: kick on the “and” of 1, snare on 2 and 4, open hi-hat on the “and” of 4, closed with the foot on the next 1. The first four bars of the verse loop with the song. The full song is in the Song library."),
   "ytq": "The Police Roxanne", "yt": {"id": "Cdu3a2arXdw", "map": cmap(v1, v1 + 4)},
   "lines": [{"bars": [{"HH": "xxxxxxxo", "SN": "--x---x-", "BD": "-x------"}]}]},
]
E = d['exercises']
def put(x, after_cat):
    ids = [e['id'] for e in E]
    if x['id'] in ids: E[ids.index(x['id'])] = x
    else:
        last = max(i for i, e in enumerate(E) if e.get('cat') == after_cat); E.insert(last + 1, x)
put(ex, 'sarki')
for x in disp: put(x, 'temel')
# the old Displaced backbeat topic and its ids (12 Dec: Alper moved the groove to Common beats)
for old_id in ('disp-1', 'disp-roxanne'):
    E[:] = [e for e in E if e['id'] != old_id]
tops = d['topics']
if any(t['id'] == 'displaced' for t in tops):
    tops[:] = [t for t in tops if t['id'] != 'displaced']
    for t in tops:
        if t['cat'] == 'temel' and t.get('no', 0) >= 10: t['no'] -= 1
bil = next(t for t in tops if t['id'] == 'bilinen')
bil['steps'] = [st for st in bil['steps'] if st['ex'] not in ('disp-1', 'disp-roxanne', 'kick-1and', 'roxanne-verse')]
at = [st['ex'] for st in bil['steps']].index('bb-shuffle') + 1  # after 12/8 and shuffle (12 Dec: right after Vultures put it in front of 12/8)
bil['steps'][at:at] = [{"ex": "kick-1and"}, {"ex": "roxanne-verse"}]
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars;', len(MAP), 'map points; verse 1 starts at bar', v1)
