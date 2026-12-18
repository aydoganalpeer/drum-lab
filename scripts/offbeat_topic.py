"""Off-beat hi-hat topic, as Alper asked on 18 Dec 2026 (with a picture of the groove written in one voice):
- all its beats written in one voice, every stem up, eighths beamed in half bars (`voices: 1`, `grp: [4, 4]`);
- built up step by step: first the hi-hat alone on the "and"s, then the snare on 2 and 4, then the kick on 1 and 3.
Run from the repo root (safe to run twice), then levels6.py and easier.py."""
import json
P = 'exercises.json'
d = json.load(open(P))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
byid = {e['id']: e for e in d['exercises']}
NOTE = {"voices": 1, "grp": [4, 4]}

new = [
  {"id": "offbeat-a", "cat": "temel", "level": 1, "ts": "4/4", "sub": 2, "bpm": 70, "goal": 110,
   "title": T("Off-beat: önce sadece hi-hat", "Off-beat: eerst alleen de hi-hat", "Off-beat: the hi-hat alone first"),
   "tip": T("Sadece hi-hat, vuruşların arasında. Yüksek sesle “1 ve 2 ve 3 ve 4 ve” say ve hi-hat’i yalnızca “ve”lerde vur; sayılarda el bekler.",
            "Alleen de hi-hat, tussen de tellen. Tel hardop “1 en 2 en 3 en 4 en” en sla de hi-hat alleen op de “en”; op de tellen wacht je hand.",
            "Just the hi-hat, between the beats. Count “1 and 2 and 3 and 4 and” out loud and hit the hi-hat only on the “and”s; on the numbers your hand waits."),
   "lines": [{"bars": [{"HH": "-x-x-x-x"}]}]},
  {"id": "offbeat-b", "cat": "temel", "level": 1, "ts": "4/4", "sub": 2, "bpm": 70, "goal": 110,
   "title": T("Off-beat: trampeti ekle", "Off-beat: de snare erbij", "Off-beat: add the snare"),
   "tip": T("Hi-hat yine “ve”lerde, trampet 2’de ve 4’te. Sağ el hi-hat, sol el trampet: eller sırayla çalıyor, hiç aynı anda değil.",
            "De hi-hat blijft op de “en”, de snare op 2 en 4. Rechterhand hi-hat, linkerhand snare: de handen spelen om de beurt, nooit tegelijk.",
            "The hi-hat stays on the “and”s, the snare goes on 2 and 4. Right hand hi-hat, left hand snare: the hands take turns, never together."),
   "lines": [{"bars": [{"HH": "-x-x-x-x", "SN": "--x---x-"}]}]},
]
for e in new:
    e.update(NOTE)
    if e['id'] in byid: byid[e['id']].clear(); byid[e['id']].update(e)
    else:
        i = d['exercises'].index(byid['offbeat-1'])
        d['exercises'].insert(i, e); byid[e['id']] = e
# the step that adds the kick: the old first beat of the topic
byid['offbeat-1']['title'] = T("Off-beat: kick’i ekle", "Off-beat: de kick erbij", "Off-beat: add the kick")
for i in ('offbeat-1', 'offbeat-2', 'offbeat-3'): byid[i].update(NOTE)

top = next(t for t in d['topics'] if t['id'] == 'offbeat')
top['steps'] = [{"ex": i} for i in ('offbeat-a', 'offbeat-b', 'offbeat-1', 'offbeat-2', 'offbeat-3')]
top['intro'] = T(
  "Hi-hat vuruşların arasına, “ve”lere geçiyor; kick ve trampet vuruşlarda kalıyor. Disko ve dans müziğinin tipik sesi. Adım adım kur: önce sadece hi-hat, sonra trampet, en son kick. Eller ve ayak sırayla çalıştığı için koordinasyonu güzel geliştirir. Her beat’i önce 70 BPM’de dört kez temiz çal, sonra 5’er BPM artır.",
  "De hi-hat schuift naar tussen de tellen, op de “en”; kick en snare blijven op de tellen. Het typische geluid van disco en dance. Bouw het stap voor stap op: eerst alleen de hi-hat, dan de snare, als laatste de kick. Omdat handen en voet om de beurt spelen, is het goed voor je coördinatie. Speel elke beat eerst vier keer netjes op 70 BPM en ga dan in stappen van 5 BPM omhoog.",
  "The hi-hat moves between the beats, onto the “and”s; kick and snare stay on the beats. The typical sound of disco and dance music. Build it up step by step: the hi-hat alone first, then the snare, the kick last. Since hands and foot take turns, it’s great for coordination. Play each beat cleanly four times at 70 BPM first, then go up in steps of 5 BPM.")
json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print('ok', [s['ex'] for s in top['steps']])
