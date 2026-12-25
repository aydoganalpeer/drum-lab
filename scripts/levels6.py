"""Six levels, shown as stars (Alper, 12 Dec 2026): 1-2 Beginner, 3-4 Intermediate, 5-6 Advanced.

Writes `level` (1..6) for every exercise. Run it after any script that writes exercises
(reading_levels.py, a song script...), because those still write the old 1..3 levels.

  1  hands only, kick on the downbeats, quarter/eighth hi-hat, the basic beat
  2  one kick on an "and", first combinations, first songs on the basic beat, first fill, singles/doubles
  3  several kicks on the "and"s, open hi-hat with the kick, shuffle, 6/8 and 12/8, one-hand 16th hi-hat
  4  sixteenth kicks, two-hand 16ths, syncopated snare, shuffle variations, 5/8
  5  ghost notes, 7/8 and 9/8, 16th kick combinations, ghost-note shuffle
  6  the hardest: Purdie shuffle, double ghosts, odd meters with sixteenths, triple ratamacue
"""
import json, sys

P = 'exercises.json'
d = json.load(open(P))

LV = {
    # groove builder: Piece 8 (hands only) is the very first rhythm
    'g24-8': 1, 'g24-1': 1, 'g24-2': 2, 'g24-3': 2, 'g24-5': 2, 'g24-6': 2, 'g24-4': 3, 'g24-7': 3,
    'g44-1-1': 1, 'g44-1-2': 2, 'g44-1-3': 2, 'g44-3-1': 2, 'g44-2-1': 2, 'g44-1-5': 3, 'g44-4-3': 3, 'g44-7-6': 4,
    'groove-builder': 2,
    # basic beats
    'beat-a': 1, 'beat-b': 2, 'beat-c': 3, 'beat-d': 3, 'beat-e': 3, 'beat-g': 3, 'beat-f': 4,
    'rock-8': 1, 'kick-and-2': 2,
    # off-beat hi-hat
    'offbeat-a': 1, 'offbeat-b': 1, 'offbeat-1': 2, 'offbeat-3': 2, 'offbeat-2': 3,
    # open hi-hat
    'ohh-intro': 2, 'ohh-1': 2, 'ohh-2': 2, 'open-hh': 3, 'ohh-3': 3, 'ohh-kick-3': 3, 'ohh-kick-2': 3, 'ohh-kick-4': 3,
    'ohh-two-13': 4, 'ohh-two-34': 4,
    # 16th hi-hat and kick
    'hh16-1': 3, 'hh16-2': 3, 'hh16-3': 4, 'hh16-4': 4,
    'kick16-3': 4, 'kick16-a2': 4, 'kick16-4': 4, 'kick-rock': 4, 'kick-pop': 4, 'kick-hiphop': 4,
    'kick16-5': 5, 'kick16-6': 5, 'kick16-7': 5,
    # shuffle
    'shuf-intro': 3, 'bb-shuffle': 3, 'shuf-kick-3': 4, 'shuf-kick-2': 4, 'shuf-kick-23': 4, 'shuf-half': 4,
    'shuf-ghost-24': 5, 'shuf-ghost-1': 5, 'shuf-half-kick': 5,
    # common beats
    'vultures': 2, 'bb-68': 3, 'nem-68': 3, 'bb-128': 3, 'blind-128': 4, 'kick-1and': 3, 'roxanne-verse': 4,
    'bb-16-1': 4, 'bb-16-2': 4, 'bb-16-3': 5, 'senkop-1': 4, 'senkop-2': 4, 'senkop-3': 4, 'senkop-4': 4,
    'cant-stop-rhcp': 4, 'senkop-3-orig': 5, 'bb-16-4': 5, 'bb-16-5': 5, 'bb-16-6': 5, 'bb-16-8': 6,
    # odd time signatures
    'aksak-5-1': 4, 'aksak-5-2': 4, 'aksak-7-1': 5, 'aksak-9-1': 5, 'aksak-7-2': 6, 'aksak-5-3': 6, 'aksak-7-3': 6,
    # song clips (building blocks lesson, Billie Jean)
    'bj-beat-a': 1, 'blok-the-reason-11': 1, 'blok-21-guns-12': 2, 'blok-21-guns-22': 2, 'blok-sunflower-38': 2,
    'blok-radioactive-3313': 3, 'blok-livin-on-a-prayer-31': 3,
    # styles
    'stil-motown': 3, 'stil-reggaeton': 3, 'stil-disko': 4, 'stil-dortluk-senkop': 4, 'stil-halftime-shuffle': 6,
    # full songs
    'the-reason': 2, 'clint-eastwood': 2, '21-guns': 3, 'like-a-stone': 3, 'all-i-want': 3, 'sunflower': 3,
    'radioactive': 3, 'boulevard': 3, 'livin-on-a-prayer': 4, 'roxanne': 4, 'smoke-on-the-water': 4, 'dream-on': 3, 'back-in-black-full': 4, 'island-in-the-sun': 2, 'yellow': 3, 'yellow-easy': 2, 'last-nite': 3, 'faded': 2, 'seven-nation-army': 2, 'billie-jean-full': 1, 'vultures-full': 3, 'dani-california': 3, 'less-i-know': 1, 'californication': 3, 'circles': 1, 'sweet-child': 3, 'scar-tissue': 4, 'teen-spirit': 4, 'animal': 3, 'gabriela': 4, 'bang-bang': 4, 'last-christmas': 2, 'levitating': 2, 'superstition': 5, 'cantaloupe-island': 4, 'pride-and-joy': 5, 'apt': 2, 'get-lucky': 3,
    # fills
    'first-fill': 2, 'form-builder': 3, 'atak-calisma': 3, 'fill-16-toms': 4, 'paradiddle-fill': 5,
    # road map
    'isaret-tekrar': 1, 'isaret-olcu-tekrari': 1, 'isaret-dinamik': 1, 'isaret-volta': 2, 'isaret-dc-fine': 2,
    'isaret-uzun-sus': 2, 'isaret-ds-fine': 3, 'isaret-dc-coda': 3, 'isaret-ds-coda': 4, 'isaret-sarki': 4, 'isaret-sinav': 4,
    # rudiments
    # Moeller (spec 5): Down–Up is a first technique, the triplets come next
    'moe-du-r': 1, 'moe-du-l': 1, 'moe-du-rl': 2, 'moe-hh-r': 2, 'moe-grv': 3, 'moe-dtu-r': 2, 'moe-dtu-l': 2, 'moe-dtu-rl': 3,
    'rud-tek-4': 1, 'rud-tek-8': 1, 'single-stroke': 2, 'rud-aksan-kay': 3,
    'rud-cift-8': 2, 'double-stroke': 3, 'rud-5': 3, 'rud-7': 3, 'rud-9': 4, 'rud-10': 4, 'rud-11': 4, 'rud-13': 5, 'rud-15': 5,
    'paradiddle': 2, 'rud-dbl-para': 3, 'rud-pdd': 3,
    'rud-flam-hazir': 2, 'rud-flam': 2, 'rud-flam-tap': 3, 'rud-flam-acc': 4, 'rud-flam-para': 4, 'rud-flamacue': 5, 'rud-flam-pdd': 5,
    'rud-drag-acik': 2, 'rud-drag': 3, 'rud-sdt': 3, 'rud-ddt': 4, 'rud-l25': 4, 'rud-dp1': 5, 'rud-dp2': 6,
    'rud-rata-hazir': 3, 'rud-rata1': 4, 'rud-rata2': 5, 'rud-rata3': 6,
    # mixed reading
    'oku-k-1': 3, 'oku-k-2': 4, 'oku-k-3': 5, 'oku-k-4': 6, 'oku-bs-1': 3, 'oku-bs-2': 5, 'oku-bs-3': 6,
    # rhythm alphabet (25 Dec)
    'alfabe-1': 2, 'alfabe-2': 2, 'alfabe-3': 3, 'alfabe-hepsi': 3, 'alfabe-triplet': 3, 'alfabe-aksan': 3, 'alfabe-kick': 4,
    'alfabe-hh': 3, 'alfabe-ghost': 5, 'alfabe-kelime': 3, 'alfabe-3lu': 4, 'alfabe-5li': 5, 'alfabe-332': 4,
    'alfabe-sol': 3, 'alfabe-flam': 4, 'alfabe-7li': 5, 'alfabe-cumle': 3,
    'ritim-sec': 3,
}
# reading levels 1..16 (quarters ... ornaments) and rhythmic solfège 1..13
READ = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3, 8: 3, 9: 4, 10: 4, 11: 5, 12: 4, 13: 5, 14: 4, 15: 5, 16: 6}
SOLF = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4, 8: 4, 9: 4, 10: 5, 11: 5, 12: 5, 13: 6}

missing = []
for e in d['exercises']:
    i, c = e['id'], e['cat']
    if i in LV: e['level'] = LV[i]; continue
    parts = i.split('-')
    if c == 'okuma' and parts[0] == 'oku' and parts[1].isdigit(): e['level'] = READ[int(parts[1])]; continue
    if c == 'solfej' and parts[0] == 'solfej' and parts[1].isdigit(): e['level'] = SOLF[int(parts[1])]; continue
    if c in ('_kid', '_mini'): e['level'] = 1; continue
    missing.append((i, c, e.get('level')))
    e['level'] = min(6, max(1, 2 * (e.get('level') or 1) - 1))   # an old 1..3 level, until it gets its own line above

json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(sorted(Counter(e['level'] for e in d['exercises'] if e['cat'] not in ('_kid', '_mini')).items()))
if missing: print('not in the list (give them a level above):', missing, file=sys.stderr)
