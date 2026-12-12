"""Yellow (Coldplay): two versions from the charts Alper sent as screenshots (12 Dec 2026), both in the album's play order.
- `yellow`: the full song (library, Songs). Grooves: intro/interlude/bridge = hi-hat eighths, kick 1, 3, 3&, snare 2 and 4
  with a crash every 2 bars; verse = kick 1, 1&, 3, 3&, open hi-hat on the 4& of every other bar, ride in the 2 bars before
  the chorus; chorus = kick 1, 2&, 3&, crash every 2 bars; a crash + kick stop after the choruses and at the end.
  The chart's 2-bar repeat signs (they repeat the 2 bars before, crash included) are written out.
- `yellow-easy`: Alper's simpler chart, for an early step of the song-first path only (pathOnly: not in the library):
  the same three grooves and the same bars, no open hi-hat, no ride, a crash only where a section starts.
Both are laid out as the album plays: the full chart has one verse bar more than the record (21 vs 20) and 2-bar repeats
with crashes the record does not have (intro, interludes, bridge: a crash only where the part starts).
Sync: YouTube links the official video yKNxeF4KMsY as the album's track (the official Parachutes album playlist), so its
audio is used. Map (scripts/yellow_map.json), measured in the app's browser: the first guitar chord (2.166 s) is bar 0, the
drums come in at 13.256 s = bar 4; DP beat tracking (≈86.5-87.5 BPM, a human tempo), every drum bar checked against kick 1-3 /
snare 2-4 (median 5 ms). The kick patterns in the audio confirm the parts: intro 1, 3, 3&; verse 1, 1&, 3, 3&; chorus 1, 2&,
3& (bars 32-37 and 62-67); the stops at bars 38 and 68; the drums end at bar 90.
Run from the repo root: python3 scripts/yellow.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
RES = 8

def bar(**parts):
    out = {}
    for k, v in parts.items():
        s = ['-'] * RES
        for i in v:
            if isinstance(i, tuple): s[i[0]] = i[1]
            else: s[i] = 'x'
        out[k] = ''.join(s)
    return out

E8 = list(range(8))
Y   = bar(HH=E8, BD=[0, 4, 5], SN=[2, 6])                       # intro groove: kick 1, 3, 3&
YC  = bar(CR=[0], HH=E8[1:], BD=[0, 4, 5], SN=[2, 6])
V   = bar(HH=E8, BD=[0, 1, 4, 5], SN=[2, 6])                    # verse: kick 1, 1&, 3, 3&
VC  = bar(CR=[0], HH=E8[1:], BD=[0, 1, 4, 5], SN=[2, 6])
VO  = bar(HH=E8[:7] + [(7, 'o')], BD=[0, 1, 4, 5], SN=[2, 6])   # open hi-hat on 4&
VR  = bar(RD=E8, BD=[0, 1, 4, 5], SN=[2, 6])                    # ride before the chorus
C   = bar(HH=E8, BD=[0, 3, 5], SN=[2, 6])                       # chorus: kick 1, 2&, 3&
CC  = bar(CR=[0], HH=E8[1:], BD=[0, 3, 5], SN=[2, 6])
STOP = bar(CR=[0], BD=[0])
REST = {"mr": 1}
SIM = {"sim": True}

def L(tr_, nl, en, bars):
    out = {"name": T(tr_, nl, en), "bars": []}
    for b in bars:
        if 'mr' in b and out['bars'] and 'mr' in out['bars'][-1]: out['bars'][-1] = {"mr": out['bars'][-1]['mr'] + b['mr']}
        else: out['bars'].append(dict(b))
    return out

def form(easy):
    """the album's bars (see CLAUDE.md); easy drops the open hi-hat, the ride and the crashes inside a section"""
    if easy:
        y = lambda n: [YC] + [Y] * (n - 1)
        v1 = [VC] + [V] * 19
        v2 = [VC] + [V] * 13
        cho = [CC] + [C] * 5
    else:
        y = lambda n: [YC] + [Y] * (n - 1)             # the album has a crash only where these parts start
        VCO = dict(VC); VCO['HH'] = VC['HH'][:7] + 'o'
        v1 = [VCO] + [V, VO] * 8 + [V, VR, VR]          # open hi-hat on the 4& of every other bar, ride before the chorus
        v2 = [VCO] + [V, VO] * 5 + [V, VR, VR]
        cho = [CC, C] * 3
    return [
      ('Giriş', 'Intro', 'Intro', [{"mr": 4}] + y(8)),
      ('Kıta 1', 'Couplet 1', 'Verse 1', v1),
      ('Nakarat 1', 'Refrein 1', 'Chorus 1', cho + [STOP, REST]),
      ('Ara 1', 'Tussenstuk 1', 'Interlude 1', y(8)),
      ('Kıta 2', 'Couplet 2', 'Verse 2', v2),
      ('Nakarat 2', 'Refrein 2', 'Chorus 2', cho + [STOP, REST]),
      ('Ara 2', 'Tussenstuk 2', 'Interlude 2', y(8)),
      ('Köprü', 'Brug', 'Bridge', y(12)),
      ('Çıkış', 'Outro', 'Outro', [STOP, {"mr": 5}]),
    ]

MAP = json.load(open('scripts/yellow_map.json'))
TIP = {
  'yellow': T(
    "Üç groove var: girişte, arada ve köprüde kick 1, 3 ve 3’ün &’i; kıtada kick 1, 1’in &’i, 3, 3’ün &’i ve iki ölçüde bir 4’ün &’inde açık hi-hat; nakaratta kick 1, 2’nin &’i ve 3’ün &’i. Trampet hep 2 ve 4’te. Nakaratlardan sonra crash + kick’le durulur, bir ölçü beklenir.",
    "Er zijn drie grooves: in het intro, het tussenstuk en de brug kick op 1, 3 en de en van 3; in het couplet kick op 1, de en van 1, 3, de en van 3 en om de maat een open hi-hat op de en van 4; in het refrein kick op 1, de en van 2 en de en van 3. De snare altijd op 2 en 4. Na de refreinen een stop met crash + kick en een maat wachten.",
    "There are three grooves: in the intro, the interlude and the bridge kick on 1, 3 and the & of 3; in the verse kick on 1, the & of 1, 3, the & of 3 and every other bar an open hi-hat on the & of 4; in the chorus kick on 1, the & of 2 and the & of 3. The snare always on 2 and 4. After the choruses a stop with crash + kick and one bar of rest."),
  'yellow-easy': T(
    "Yellow’un sade hali: atak yok, açık hi-hat yok. Girişte kick 1, 3 ve 3’ün &’i; kıtada kick 1, 1’in &’i, 3, 3’ün &’i; nakaratta kick 1, 2’nin &’i, 3’ün &’i. Trampet hep 2 ve 4’te, crash sadece bölüm başlarında.",
    "Yellow in een eenvoudige versie: geen fills, geen open hi-hat. In het intro kick op 1, 3 en de en van 3; in het couplet kick op 1, de en van 1, 3, de en van 3; in het refrein kick op 1, de en van 2, de en van 3. De snare altijd op 2 en 4, een crash alleen aan het begin van een deel.",
    "Yellow in a simple version: no fills, no open hi-hat. In the intro kick on 1, 3 and the & of 3; in the verse kick on 1, the & of 1, 3, the & of 3; in the chorus kick on 1, the & of 2, the & of 3. The snare always on 2 and 4, a crash only where a section starts."),
}
E = d['exercises']
for eid, easy in (('yellow', False), ('yellow-easy', True)):
    lines = [L(*sec) for sec in form(easy)]
    n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == MAP[-1][0], (eid, n, MAP[-1][0])
    ex = {
      "id": eid, "cat": "sarki", "artist": "Coldplay", "genre": "rock", "song": True, "start": 0,
      "level": 2, "ts": "4/4", "sub": 2, "bpm": 80, "goal": 87, "songBpm": 87,
      "title": T("Yellow", "Yellow", "Yellow") if not easy else T("Yellow (kolay)", "Yellow (makkelijk)", "Yellow (easy)"),
      "tip": TIP[eid], "ytq": "Coldplay Yellow",
      "yt": {"id": "yKNxeF4KMsY", "map": MAP},
      "lines": lines,
    }
    if easy: ex["pathOnly"] = True
    ids = [e['id'] for e in E]
    if eid in ids: E[ids.index(eid)] = ex
    else:
        last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
    print('ok', eid, n, 'bars')
# the easy version is a song choice in an early step of the song-first path (Alper: "ilk steplerin birinde"):
# step 4 "Kick 2'nin ve'sinde" (the chorus has the kick on the & of 2; the verse also has it on the & of 1 and 3)
b2 = next(p for p in d['paths']['pro2'] if p['id'] == 'baslangic2')
for s in b2['steps']:
    if 'yellow-easy' in s.get('song', []): s['song'].remove('yellow-easy')
b2['steps'][3]['song'].append('yellow-easy')
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
