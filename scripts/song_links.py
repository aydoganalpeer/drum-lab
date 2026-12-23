"""Songs under a lesson's beat (23 Dec 2026, Alper: from a lesson, one tap to a song with that groove): each lesson
exercise below gets these songs in its "songs" list (shown on its page under the songs heading), after the ones it
already had (clips written by other scripts stay first). Chosen by the song's main groove: the same kick and snare
as the lesson, the cymbal may differ (ride, crash, quarter notes).
Safe to run twice. Run from the repo root after the scripts that write exercises: python3 scripts/song_links.py"""
import json
FILE = 'exercises.json'
LINKS = {
  'beat-a': ['billie-jean-full', 'less-i-know', 'circles', 'island-in-the-sun', 'levitating'],   # kick 1 and 3
  'beat-b': ['21-guns'],                                   # kick 1, 1&, 3, 3& (crash eighths in the song)
  'beat-g': ['apt'],                                       # kick 1, 2&, 3&
  'g44-1-2': ['yellow-easy', 'like-a-stone', 'clint-eastwood'],   # kick 1, 3, 3&
  'g44-3-1': ['last-christmas', 'dream-on'],               # kick 1, 2&, 3 (Dream On on the ride)
  'kick-and-2': ['animal'],                                # kick 1 and 2&
  'senkop-1': ['dani-california'],                         # snare on the "a" of 2 (and kick 1&, 3&)
  'senkop-3': ['scar-tissue'],                             # the clip -> the whole song
  'senkop-4': ['californication'],
  'roxanne-verse': ['roxanne'],
  'vultures': ['vultures-full'],
  'bb-shuffle': ['pride-and-joy'],                         # shuffle: Pride and Joy on the ride, ghost notes
  'shuf-ghost-24': ['pride-and-joy'],
  'stil-disko': ['get-lucky'],                             # four on the floor, open hi-hat
}
d = json.load(open(FILE))
E = {e['id']: e for e in d['exercises']}
n = 0
for lid, songs in LINKS.items():
    e = E[lid]
    for s in songs:
        assert s in E and E[s].get('song'), s
    cur = list(e.get('songs') or [])
    for s in songs:
        if s not in cur: cur.append(s); n += 1
    e['songs'] = cur
json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)
print(n, 'yeni bağlantı,', len(LINKS), 'ders')
