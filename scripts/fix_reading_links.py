"""Put the reading links in the paths back where they belong (14 Dec 2026).

scripts/reading_levels.py moved the paths' reading ids from the old 15 levels to the new 16 (level 5, tied notes, came
in): every level above 4 moved up by one. It did that on every run, not once, so after a few runs the paths pointed
2-6 levels too high: "Okumayı geliştir" steps 3-9 at levels 7-22 (17-22 do not exist), "Sıfırdan başlayanlar" Senkop at
the triplet level (12) instead of syncopation (6), and its 16ths step at 6/8 (14) instead of 16ths (8). The new data test
(tests/test_data.py) found the missing ones. The lists below are the paths as they were right after the first, correct
run (commit 0d2d49c), with what was changed in them since (fill-8 deleted). reading_levels.py no longer remaps.
Safe to run twice. Run from the repo root: python3 scripts/fix_reading_links.py"""
import json
FILE = 'exercises.json'
d = json.load(open(FILE))

OKUMA = {  # step index -> items of the "Okumayı geliştir" path
    0: [{"t": "nota-degerleri"}, {"d": "okuma-1"}, {"d": "okuma-2"}, {"e": "oku-2-sinav"}],
    1: [{"d": "okuma-3"}, {"d": "okuma-4"}, {"e": "oku-4-sinav"}],
    2: [{"d": "okuma-5"}, {"t": "sus-noktali"}, {"d": "okuma-6"}, {"e": "beat-f"}, {"e": "oku-6-sinav"}],
    3: [{"t": "yapi-taslari"}, {"d": "okuma-7"}, {"e": "g24-3"}, {"e": "oku-7-sinav"}],
    4: [{"d": "okuma-8"}, {"d": "okuma-9"}, {"e": "hh16-1"}, {"e": "oku-9-sinav"}],
    5: [{"d": "okuma-10"}, {"d": "okuma-11"}, {"e": "kick16-3"}, {"e": "oku-11-sinav"}],
    6: [{"d": "okuma-12"}, {"d": "okuma-13"}, {"e": "livin-on-a-prayer"}, {"e": "oku-13-sinav"}],
    7: [{"d": "okuma-14"}, {"e": "oku-14-sinav"}],
    8: [{"d": "okuma-15"}, {"e": "rud-flam"}, {"d": "okuma-16"}, {"e": "oku-16-sinav"}],
}
BEGIN = {  # "Sıfırdan başlayanlar": wrong reading id -> right one, only in these steps
    10: {"oku-12-1": "oku-6-1", "oku-12-2": "oku-6-2", "oku-12-sinav": "oku-6-sinav"},
    13: {"oku-14-1": "oku-8-1"},
}
for p in d['paths']['pro']:
    if p['id'] == 'okuma':
        for i, items in OKUMA.items(): p['steps'][i]['items'] = items
    if p['id'] == 'baslangic':
        for i, m in BEGIN.items():
            p['steps'][i]['items'] = [{k: m.get(v, v) for k, v in it.items()} for it in p['steps'][i]['items']]
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print('ok')
