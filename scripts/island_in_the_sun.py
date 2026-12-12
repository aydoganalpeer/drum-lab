"""Island in the Sun (Weezer): full song from a chart screenshot Alper sent (12 Dec 2026), arranged in the album's form.
The chart is a simple one (the basic beat almost throughout) and its road map (repeat, D.S. al Coda) does not match the album
after the second chorus, so the bars are laid out as the album plays them; sections from where the sung lines fall
(lrclib, times only): intro 8, verse 8, chorus 8, "hip hip" 4, verse 8, chorus 8 + 8, "hip hip" 4, guitar 8, chorus 8 + 8,
outro 14. The chart's details stay where they fall in its own play order up to there: a crash on beat 4 at the end of the
verses and choruses, and the kick on the & of 3 in the bars after the second chorus.
Sync: album audio beX-9wW5rL0 (Weezer, "Provided to YouTube by Universal Music Group", Green Album). The recording is on a
steady tempo, 114.63 BPM: every tracked beat from the drums' entrance on is within ±29 ms of one straight line, so the
map is that line (bar 0 at 0.416 s, the drums come in at bar 2 = 4.603 s).
Run from the repo root: python3 scripts/island_in_the_sun.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
RES = 8

def bar(**parts):
    out = {}
    for k, v in parts.items():
        s = ['-'] * RES
        for i in v: s[i] = 'x'
        out[k] = ''.join(s)
    return out

E8 = list(range(8))
G  = bar(HH=E8, BD=[0, 4], SN=[2, 6])                          # the basic beat
G4 = bar(HH=[0, 1, 2, 3, 4, 5, 7], CR=[6], BD=[0, 4], SN=[2, 6])  # crash on beat 4
K3 = bar(HH=E8, BD=[0, 4, 5], SN=[2, 6])                       # kick on the & of 3
K3C = bar(HH=[0, 1, 2, 3, 4, 5, 7], CR=[6], BD=[0, 4, 5], SN=[2, 6])
END = bar(CR=[0], BD=[0])
SIM = {"sim": True}

def L(tr_, nl, en, bars):
    return {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}

sec8 = [G] + [SIM] * 6 + [G4]
lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 2}, G] + [SIM] * 5),
  L('Kıta 1', 'Couplet 1', 'Verse 1', sec8),
  L('Nakarat 1', 'Refrein 1', 'Chorus 1', sec8),
  L('Ara 1', 'Tussenstuk 1', 'Interlude 1', [G, SIM, SIM, SIM]),
  L('Kıta 2', 'Couplet 2', 'Verse 2', sec8),
  L('Nakarat 2', 'Refrein 2', 'Chorus 2', sec8),
  L('Nakarat 2 (tekrar)', 'Refrein 2 (herhaling)', 'Chorus 2 (again)', [G, SIM, SIM, G4, G, K3, G, K3]),
  L('Ara 2', 'Tussenstuk 2', 'Interlude 2', [G, K3C, G, SIM]),
  L('Gitar', 'Gitaar', 'Guitar', [G] + [SIM] * 7),
  L('Nakarat 3', 'Refrein 3', 'Chorus 3', sec8),
  L('Nakarat 3 (tekrar)', 'Refrein 3 (herhaling)', 'Chorus 3 (again)', sec8),
  L('Çıkış', 'Outro', 'Outro', [G] + [SIM] * 12 + [END]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 94, n
B0, BEAT = 0.4158577575254608, 0.5234174195703049
ex = {
  "id": "island-in-the-sun", "cat": "sarki", "artist": "Weezer", "genre": "rock", "song": True, "start": 0,
  "level": 2, "ts": "4/4", "sub": 2, "bpm": 100, "goal": 115, "songBpm": 115,
  "title": T("Island in the Sun", "Island in the Sun", "Island in the Sun"),
  "tip": T(
    "Neredeyse bütün şarkı temel beat: hi-hat sekizlik, kick 1 ve 3, trampet 2 ve 4. Kıta ve nakaratların son ölçüsünde 4’te hi-hat yerine crash. İkinci nakaratın tekrarında birkaç ölçüde kick 3’ün &’inde de var. Davul 2 ölçü gitardan sonra girer.",
    "Bijna het hele nummer is de basisbeat: hi-hat in achtsten, kick op 1 en 3, snare op 2 en 4. In de laatste maat van de coupletten en refreinen een crash op 4 in plaats van de hi-hat. In de herhaling van het tweede refrein zit in een paar maten ook een kick op de en van 3. De drums komen binnen na 2 maten gitaar.",
    "Almost the whole song is the basic beat: eighths on the hi-hat, kick on 1 and 3, snare on 2 and 4. In the last bar of the verses and choruses a crash on 4 instead of the hi-hat. In the repeat of the second chorus a few bars also have a kick on the & of 3. The drums come in after 2 bars of guitar."),
  "ytq": "Weezer Island in the Sun",
  "yt": {"id": "beX-9wW5rL0", "map": [[0, round(B0, 3)], [n, round(B0 + 4 * n * BEAT, 3)]]},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars', ex['yt']['map'])
