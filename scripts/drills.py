"""Günlük drill (deneme, Alper 15 Aralık 2026): beginners' 5-minute daily set, written into exercises.json as `drills`.

Each drill has three blocks, played in order, each for a set time (seconds) that only runs while the player plays:
  clap  - rhythmic solfège: clap and count a 4-bar card made from the level's figures (RFIG names in index.html)
  read  - a 4-bar reading card on the snare (the reading generator's settings, taken from a reading level)
  beat  - a groove from the building-block parts (G24 numbers: first half + second half), hi-hat in quarters or eighths
The cards change every day (seeded by the date); "↻" gives another one. Safe to run again."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / 'exercises.json'
d = json.load(open(P))
ex = {e['id']: e for e in d['exercises']}
gen = lambda i: ex[i]['gen']

D = [
    dict(id='1', title={'tr': 'Dörtlük his', 'nl': 'Kwartgevoel', 'en': 'Quarter-note feel'},
         desc={'tr': "4'lük, 2'lik, 1'lik nota ve sus · hi-hat dörtlük",
               'nl': 'Kwart, halve en hele noten en rusten · hi-hat in kwarten',
               'en': 'Quarter, half and whole notes and rests · hi-hat in quarters'},
         blocks=[dict(k='clap', sec=120, bpm=60, goal=80, nb=4, f=['q', 'qr', 'h', 'hr', 'w'], fnew=[]),
                 dict(k='read', sec=90, bpm=60, goal=80, nb=4, gen=gen('oku-2-1')),
                 dict(k='beat', sec=90, bpm=60, goal=80, hh='q', parts=[[8, 8], [1, 8], [1, 1]],
                      tip={'tr': "Hi-hat her vuruşta (1 2 3 4), trampet 2 ve 4'te.",
                           'nl': 'Hi-hat op elke tel (1 2 3 4), snare op 2 en 4.',
                           'en': 'Hi-hat on every beat (1 2 3 4), snare on 2 and 4.'})]),
    dict(id='2', title={'tr': 'Sekizlik his', 'nl': 'Achtstegevoel', 'en': 'Eighth-note feel'},
         desc={'tr': "8'lik nota gelir · hi-hat sekizlik · Parça 1 ve 2",
               'nl': 'Achtste noten komen erbij · hi-hat in achtsten · deel 1 en 2',
               'en': 'Eighth notes come in · hi-hat in eighths · parts 1 and 2'},
         blocks=[dict(k='clap', sec=120, bpm=60, goal=80, nb=4, f=['q', 'qr', 'h', 'e'], fnew=['e']),
                 dict(k='read', sec=90, bpm=60, goal=80, nb=4, gen=gen('oku-3-1')),
                 dict(k='beat', sec=90, bpm=60, goal=90, hh='e', parts=[[1, 1], [1, 8], [1, 2], [2, 1]],
                      tip={'tr': 'Hi-hat sekizlik: 1 ve 2 ve 3 ve 4 ve. Eşit ve hafif.',
                           'nl': 'Hi-hat in achtsten: 1 en 2 en 3 en 4 en. Gelijk en licht.',
                           'en': 'Hi-hat in eighths: 1 and 2 and 3 and 4 and. Even and light.'})]),
    dict(id='3', title={'tr': 'Sekizlik sus', 'nl': 'Achtsterust', 'en': 'Eighth rests'},
         desc={'tr': "8'lik sus gelir · Parça 1–5",
               'nl': 'Achtste rusten komen erbij · delen 1–5',
               'en': 'Eighth rests come in · parts 1–5'},
         blocks=[dict(k='clap', sec=120, bpm=60, goal=90, nb=4, f=['q', 'qr', 'e', 'er'], fnew=['er']),
                 dict(k='read', sec=90, bpm=60, goal=90, nb=4, gen=gen('oku-4-1')),
                 dict(k='beat', sec=90, bpm=70, goal=100, hh='e', parts=[[1, 3], [3, 1], [2, 2], [1, 5], [5, 1]],
                      tip={'tr': "Kick'leri sayarak yerleştir; hi-hat hiç durmasın.",
                           'nl': 'Tel de bassdrum mee; de hi-hat stopt nooit.',
                           'en': "Count the kicks into place; the hi-hat never stops."})]),
    dict(id='4', title={'tr': "İlk 16'lıklar", 'nl': 'Eerste zestienden', 'en': 'First sixteenths'},
         desc={'tr': "16'lık nota gelir · bütün parçalar karışık",
               'nl': 'Zestiende noten komen erbij · alle delen door elkaar',
               'en': 'Sixteenth notes come in · all parts mixed'},
         blocks=[dict(k='clap', sec=120, bpm=60, goal=80, nb=4, f=['q', 'qr', 'e', 's'], fnew=['s']),
                 dict(k='read', sec=90, bpm=60, goal=80, nb=4, gen=gen('oku-8-1')),
                 dict(k='beat', sec=90, bpm=70, goal=100, hh='e', parts=[[4, 3], [3, 7], [1, 6], [7, 1], [2, 5]],
                      tip={'tr': "Kick'leri sayarak yerleştir; hi-hat hiç durmasın.",
                           'nl': 'Tel de bassdrum mee; de hi-hat stopt nooit.',
                           'en': "Count the kicks into place; the hi-hat never stops."})]),
]
d['drills'] = D
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('drills:', [x['id'] for x in D])
