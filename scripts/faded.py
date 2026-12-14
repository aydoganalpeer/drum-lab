"""Faded (Alan Walker): a simple full-song drum part in our own style (12 Dec 2026, Alper asked for it after a beginner
lesson video he liked; the arrangement idea is the usual beginner one, written our way, and nothing of the source is
named on the site). 80 bars, eighth grid.
Layers come in where the record's own beat comes in: verse on quarter-note hi-hat, pre-chorus adds the kick on 1 (where
the record's kick enters) and then the snare on 3 (where its claps enter), a stop bar before the first drop (the record
goes silent there after beat 1), drops on quarter-note crash with kick 1-3 / snare 2-4 and a fill every 4 bars (snare
on 3 & 4 &, then a whole-bar fill down the toms), and a crash on 1 to end each drop.
Form (album audio, sections from the record's energy and the sung lines, lrclib times only): intro 4 (piano), verse 1 8,
pre-chorus 1 8 (4 kick + 3 snare + stop), drop 1 16, verse 2 8, pre-chorus 2 13 (4 + 8 + a snare build into the drop:
the record keeps going there), drop 2 16, outro 7 (piano, fades out).
Sync: album audio zbxl4aiJo3M (Alan Walker - Topic, "Provided to YouTube by Sony Music Entertainment", 3:32). Steady
90.00 BPM: beats tracked in every section sit within ±12 ms of one straight line; bar 0 = the first piano chord, the
drop 1 downbeat (bar 20) right after the silent beats 2-4 of bar 19.
14 Dec: Alper heard it shifted. His iPhone screen recording (click on, song from the start): the first piano chord came
0.37 s before the app's bar 0 and the chord changes ~0.4 s before every bar line, while the clicks still sat on the
song's eighths: the whole map was late by about an eighth. 0.3389 s is the capture offset of the 11 Dec measuring setup
(notes.md, "Senkron kontrolü"); the 12 Dec measurement must have run with it uncorrected. Map moved 0.3389 s earlier:
bar 0 at 0.2355 s (was 0.5744), drop 1 at 53.567 s.
Run from the repo root: python3 scripts/faded.py   (safe to run twice), then levels6.py and easier.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}

Q = "x-x-x-x-"
H    = {"HH": Q}                                              # quarter-note hi-hat
HK   = {"HH": Q, "BD": "x-------"}                            # + kick on 1
HKS  = {"HH": Q, "BD": "x-------", "SN": "----x---"}          # + snare on 3
STOP = {"HH": "x-------", "BD": "x-------"}                   # beat 1, then silence
DR   = {"CR": Q, "BD": "x---x---", "SN": "--x---x-"}          # drop: crash quarters, kick 1-3, snare 2-4
F1   = {"CR": "x-x-----", "BD": "x-------", "SN": "--x-xxxx"} # snare on 3 & 4 &
F2   = {"SN": "xx------", "T1": "--xx----", "T2": "----xx--", "FT": "------xx"}  # down the toms
PF   = {"HH": "x-x-----", "BD": "x-------", "SN": "----xxxx"} # snare build into drop 2
END  = {"CR": "x-------", "BD": "x-------"}
SIM = {"sim": True}

def L(tr_, nl, en, bars):
    return {"name": T(tr_, nl, en), "bars": [dict(b) for b in bars]}

drop = [DR, SIM, SIM, F1, DR, SIM, SIM, F2] * 2
lines = [
  L('Giriş', 'Intro', 'Intro', [{"mr": 4}]),
  L('Kıta 1', 'Couplet 1', 'Verse 1', [H] + [SIM] * 7),
  L('Ön nakarat 1', 'Pre-refrein 1', 'Pre-chorus 1', [HK, SIM, SIM, SIM, HKS, SIM, SIM, STOP]),
  L('Drop 1', 'Drop 1', 'Drop 1', drop),
  L('Kıta 2', 'Couplet 2', 'Verse 2', [END, H] + [SIM] * 6),
  L('Ön nakarat 2', 'Pre-refrein 2', 'Pre-chorus 2', [HK, SIM, SIM, SIM, HKS] + [SIM] * 7 + [PF]),
  L('Drop 2', 'Drop 2', 'Drop 2', drop),
  L('Çıkış', 'Outro', 'Outro', [END, {"mr": 6}]),
]
n = sum(b.get('mr', 1) for l in lines for b in l['bars']); assert n == 80, n
B0, BAR = 0.2355, 2.666588   # 0.5744 - 0.3389 (14 Dec)
ex = {
  "id": "faded", "cat": "sarki", "artist": "Alan Walker", "genre": "pop", "song": True, "start": 0,
  "level": 2, "ts": "4/4", "sub": 2, "bpm": 70, "goal": 90, "songBpm": 90,
  "title": T("Faded", "Faded", "Faded"),
  "tip": T(
    "Katman katman kurulan bir şarkı: kıtada sadece dörtlük hi-hat, ön nakaratta önce 1'de kick, sonra 3'te trampet eklenir. Drop'tan önceki ölçüde 1'den sonra her şey susar. Drop'ta dörtlük crash, kick 1 ve 3, trampet 2 ve 4; her 4 ölçüde bir atak (önce trampette 3 & 4 &, sonra tomlara inen atak).",
    "Een nummer dat laag voor laag wordt opgebouwd: in het couplet alleen een hi-hat in kwarten, in het pre-refrein komt eerst de kick op 1 erbij en dan de snare op 3. In de maat voor de drop is alles na de 1 stil. In de drop een crash in kwarten, kick op 1 en 3, snare op 2 en 4; elke 4 maten een fill (eerst op de snare op 3 & 4 &, dan een fill naar de toms).",
    "A song built up layer by layer: in the verse only quarter notes on the hi-hat, in the pre-chorus first the kick on 1 comes in, then the snare on 3. In the bar before the drop everything stops after beat 1. In the drop quarter notes on the crash, kick on 1 and 3, snare on 2 and 4; a fill every 4 bars (first on the snare on 3 & 4 &, then a fill down the toms)."),
  "ytq": "Alan Walker Faded",
  "yt": {"id": "zbxl4aiJo3M", "map": [[0, B0], [n, round(B0 + n * BAR, 3)]]},
  "lines": lines,
}
E = d['exercises']; ids = [e['id'] for e in E]
if ex['id'] in ids: E[ids.index(ex['id'])] = ex
else:
    last = max(i for i, e in enumerate(E) if e.get('cat') == 'sarki'); E.insert(last + 1, ex)
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok', n, 'bars', ex['yt']['map'])
