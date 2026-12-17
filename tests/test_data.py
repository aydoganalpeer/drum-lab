"""Data test (spec: değişmez 6, içerik motoru bozmaz): exercises.json is consistent before anything is published."""
import json, re
from common import ROOT, Report

INS = ['SN', 'BD', 'HH', 'CR', 'FT', 'T1', 'T2', 'RD', 'HF']
NOTE_CHARS = set('-xXhogfFdDt.bc')


def run(quick=False):
    R = Report('Veri')
    d = json.load(open(ROOT / 'exercises.json'))
    th = json.load(open(ROOT / 'theory.json'))
    E = d['exercises']
    ids = [e['id'] for e in E]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    R.check(not dup, f'egzersiz id\'leri tekil ({len(ids)} egzersiz)' + (f': {dup}' if dup else ''))
    exs, tops = set(ids), {t['id'] for t in d['topics']}
    lessons = {l['id'] for l in th['lessons']}
    tdup = sorted({i for i in [t['id'] for t in d['topics']] if [t['id'] for t in d['topics']].count(i) > 1})
    R.check(not tdup, 'konu id\'leri tekil' + (f': {tdup}' if tdup else ''))

    # every reference points at something that exists
    bad = []
    def ref(kind, v, where):
        ok = v in {'ex': exs, 'd': tops, 't': lessons}[kind]
        if not ok: bad.append(f'{where}: {kind}:{v}')
    def walk(o, where):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('ex', 'e') and isinstance(v, str): ref('ex', v, where)
                elif k == 'd' and isinstance(v, str): ref('d', v, where)
                elif k == 't' and isinstance(v, str): ref('t', v, where)
                elif k == 'song' and isinstance(v, list): [ref('ex', x, where) for x in v]
                elif k == 'read' and isinstance(v, list): [ref('t', x, where) for x in v]
                elif k in ('items', 'steps') and isinstance(v, list) and v and all(isinstance(x, str) for x in v):
                    for x in v:
                        m = re.match(r'^(e|d|t):(.+)$', x)
                        if m: ref({'e': 'ex', 'd': 'd', 't': 't'}[m[1]], m[2], where)
                        else: ref('ex', x, where)
                else: walk(v, where)
        elif isinstance(o, list):
            for x in o: walk(x, where)
    for k, v in d['paths'].items():
        if k in ('mini', 'firstSongs'): [ref('ex', x, 'paths.' + k) for x in v]
        else: walk(v, 'paths.' + k)
    for t in d['topics']:
        walk(t.get('steps', []), 'konu ' + t['id']); walk(t.get('easy', []), 'konu ' + t['id'])
        if t.get('theory'): ref('t', t['theory'], 'konu ' + t['id'])
    for e in E:
        walk(e.get('easy', []), e['id'])
        if e.get('full'): ref('ex', e['full'], e['id'] + '.full')
        for s in e.get('songs', []) or []: ref('ex', s, e['id'] + '.songs')
        for g in e.get('grooves', []) or []: ref('ex', g if isinstance(g, str) else g.get('ex') or g.get('id') or g.get('e'), e['id'] + '.grooves')
    R.check(not bad, f'bütün bağlantılar var olan bir şeye gidiyor' + (f': {bad[:8]}' if bad else ''))

    # notation: every bar's instrument strings have the same length, the same along a line, known signs only
    probs = []
    def lines_of(e):
        for l in e.get('lines', []) or []: yield l
        for v in e.get('variants', []) or []:
            for l in v.get('lines', []): yield l
    for e in E:
        for l in lines_of(e):
            lens = set()
            for b in l['bars']:
                ls = {len(b[k]) for k in INS if isinstance(b.get(k), str)}
                if len(ls) > 1: probs.append(f"{e['id']}: ölçüde farklı uzunluklar {ls}")
                for k in INS:
                    if isinstance(b.get(k), str) and set(b[k]) - NOTE_CHARS: probs.append(f"{e['id']}: bilinmeyen işaret {set(b[k]) - NOTE_CHARS}")
                    # ride bell only on the ride, cross-stick only on the snare
                    if isinstance(b.get(k), str) and ('b' in b[k] and k != 'RD' or 'c' in b[k] and k != 'SN'): probs.append(f"{e['id']}: {k} satırında çan/cross-stick")
                lens |= ls
            if len(lens) > 1: probs.append(f"{e['id']}: satırda farklı uzunluklar {lens}")
    R.check(not probs, 'nota yazımı tutarlı (ölçü uzunlukları, işaretler)' + (f': {probs[:6]}' if probs else ''))

    # songs with sound: official audio id, a bar map that only goes forward and covers what is played
    mp = []
    n_map = 0
    for e in E:
        y = e.get('yt')
        if not y: continue
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}', y.get('id', '')): mp.append(f"{e['id']}: YouTube id yok/bozuk")
        m = y.get('map')
        if not m: continue
        n_map += 1
        if any(b[0] <= a[0] or b[1] <= a[1] for a, b in zip(m, m[1:])): mp.append(f"{e['id']}: harita geri gidiyor")
        if e.get('song') and e.get('lines'):
            total = sum(b.get('mr', 1) if isinstance(b, dict) and b.get('mr') else 1 for l in e['lines'] for b in l['bars'])
            need = total
            if m[-1][0] < need: mp.append(f"{e['id']}: harita {m[-1][0]}. ölçüde bitiyor, şarkı {need} ölçü")
        if e.get('clip') and m[-1][0] < e['clip']: mp.append(f"{e['id']}: harita kesitten ({e['clip']} ölçü) kısa")
    R.check(not mp, f'şarkı haritaları ileri gidiyor ve çalınanı kapsıyor ({n_map} harita)' + (f': {mp[:6]}' if mp else ''))

    # points checked on a real device, independently of how the map was made (17 Dec 2026: the Scar Tissue map was made
    # with the in-page recorder's delay left out, so the drums came 0.36 s after the song on Alper's iPhone)
    VERIFIED = {('scar-tissue', 4): 10.82, ('senkop-3', 0): 10.82}   # Kıta 1's crash: 11 Dec measurement, Alper's iPhone recording
    vb = []
    for (eid, bar), t in VERIFIED.items():
        e = next(x for x in E if x['id'] == eid)
        got = dict(map(tuple, e['yt']['map'])).get(bar)
        if got is None or abs(got - t) > .04: vb.append(f'{eid} ölçü {bar}: {got} s, olmalı {t} s')
    R.check(not vb, f'haritalar cihazda doğrulanmış noktalarda ({len(VERIFIED)} nokta, ±40 ms)' + (f': {vb}' if vb else ''))

    # MuseScore: every notation goes out as MusicXML and comes back the same; Alper's files in notation/ are applied
    import sys
    sys.path.insert(0, str(ROOT / 'scripts'))
    import musescore as MS
    ms_bad, ms_n = [], 0
    for e in E:
        if not (e.get('lines') or e.get('variants')): continue
        ms_n += 1
        f = ROOT / 'tests' / '.cache' / 'ms.musicxml'; f.parent.mkdir(parents=True, exist_ok=True)
        try:
            f.write_text(MS.export(e), encoding='utf-8')
            if MS.apply_file(e, f, force=True)[2]: ms_bad.append(e['id'])
        except MS.Bad as x: ms_bad.append(f"{e['id']}: {x}")
    R.check(not ms_bad, f'MuseScore dosyası gidip geliyor ({ms_n} nota)' + (f': {ms_bad[:6]}' if ms_bad else ''))
    stale = []
    for f in sorted((ROOT / 'notation').glob('*.musicxml')):
        e = next((x for x in E if x['id'] == f.stem), None)
        try:
            if e is None or MS.apply_file(e, f, force=True)[2]: stale.append(f.stem)
        except MS.Bad as x: stale.append(f'{f.stem}: {x}')
    R.check(not stale, 'notation/ içindeki MuseScore notaları exercises.json\'da' + (f' (musescore.py apply): {stale}' if stale else ''))
    return R


if __name__ == '__main__':
    run().show()
