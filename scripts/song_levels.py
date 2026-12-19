"""Easier levels of a song, made from its full notation (19 Dec 2026, a first try for Alper to judge; nothing here goes into
exercises.json by itself). The form, the sections and the number of bars stay the same, so every level plays with the song
on the same bar map. Per beat:
  level 1  kick + snare on the beats: the snare where the song has a snare (or a tom) on the beat itself, the kick where the
           song has a kick on the beat, and on 1 and 3 when the song kicks somewhere in that beat and no snare is on it (in a
           fill beat, see level 3, only on 1)
  level 2  level 1 + a quarter on the cymbal the song uses in that beat (crash where the song crashes on the beat, the ride
           where it rides, else the hi-hat, closed); the foot hi-hat on the beat where the hands rest
  level 3  the song's own notes on the eighths (no 16ths, no ghost notes, flams and drags as plain notes, open hi-hats kept);
           in a beat that is a fill (no cymbal, two or more snare/tom notes) the kick only on the downbeat
  level 4  the song as written
Usage: python3 scripts/song_levels.py <id> [<id> ...] [--mscz DIR]   writes drafts/levels/<id>.json (the variants) and, with
--mscz, MuseScore files "<Title> - Seviye N.mscz" and PNG pages of each level into DIR."""
import json, sys, copy, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
T = lambda tr, nl, en: {"tr": tr, "nl": nl, "en": en}
NAMES = {1: T('Kick + trampet', 'Kick + snare', 'Kick + snare'),
         2: T('+ dörtlük hi-hat', '+ kwarten op de hi-hat', '+ quarter notes on the hi-hat'),
         3: T('Sekizlikler', 'Achtsten', 'Eighth notes'),
         4: T('Kayıttaki gibi', 'Zoals op de plaat', 'As on the record')}
CYM, DRUMS = ('HH', 'RD', 'CR'), ('SN', 'T1', 'T2', 'FT')


def lanes(bar):
    return {k: v for k, v in bar.items() if k not in ('sim', 'mr', 'cue') and isinstance(v, str)}


def level_bar(bar, sub, lv):
    """one bar of the song -> the same bar at level lv (None = a rest bar)"""
    L = lanes(bar); W = 4 * sub
    hit = lambda k, i: k in L and i < len(L[k]) and L[k][i] not in '-' and L[k][i] != 'g'
    out = {}
    put = lambda k, i, c='x': out.setdefault(k, ['-'] * W).__setitem__(i, c)
    for b in range(4):
        p, span = b * sub, range(b * sub, (b + 1) * sub)
        cym = [k for k in CYM if any(hit(k, i) for i in span)]
        drum = sum(hit(k, i) for k in DRUMS for i in span)
        fill = not cym and drum >= 2
        if lv in (1, 2):
            sn = any(hit(k, p) for k in DRUMS)
            if sn: put('SN', p)
            if (hit('BD', p) or (b in (0, 2) and not sn and any(hit('BD', i) for i in span))) and not (fill and b): put('BD', p)
            if lv == 2:
                if hit('CR', p): put('CR', p)
                elif 'RD' in cym: put('RD', p, 'b' if all(L['RD'][i] in '-b' for i in span) else 'x')
                elif cym: put('HH', p)
                elif hit('HF', p): put('HF', p)
        else:
            step = max(1, sub // 2)
            for k, s in L.items():
                for i in span:
                    if i % step or not hit(k, i): continue
                    if k == 'BD' and fill and i != 0: continue
                    c = s[i]
                    c = c if (k == 'HH' and c == 'o') or (k == 'RD' and c == 'b') or (k == 'SN' and c == 'c') else 'x'
                    put(k, i, c)
    return {k: ''.join(v) for k, v in out.items()} or None


def level_lines(ex, lv):
    out = []
    for l in ex['lines']:
        sub = l.get('sub', ex.get('sub', 4)); bars = []; prev = None
        for b in l['bars']:
            if 'mr' in b: bars.append({'mr': b['mr']}); prev = None; continue
            src = prev if b.get('sim') else b; prev = src
            nb = level_bar(src, sub, lv)
            if nb is None:
                if bars and 'mr' in bars[-1]: bars[-1]['mr'] += 1
                else: bars.append({'mr': 1})
            elif bars and 'mr' not in bars[-1] and not bars[-1].get('sim') and bars[-1] == nb: bars.append({'sim': True})
            elif bars and bars[-1].get('sim') and last_real(bars) == nb: bars.append({'sim': True})
            else: bars.append(nb)
        nl = {k: v for k, v in l.items() if k != 'bars'}; nl['bars'] = bars
        out.append(nl)
    return out


def last_real(bars):
    for b in reversed(bars):
        if not b.get('sim'): return b if 'mr' not in b else None


def count(lines, ex):
    return sum(b.get('mr', 1) for l in lines for b in l['bars'])


def main(a):
    ids = [x for x in a if not x.startswith('--') and (a.index(x) == 0 or a[a.index(x) - 1] != '--mscz')]
    out = Path(a[a.index('--mscz') + 1]) if '--mscz' in a else None
    d = json.load(open(ROOT / 'exercises.json')); E = {e['id']: e for e in d['exercises']}
    (ROOT / 'drafts' / 'levels').mkdir(parents=True, exist_ok=True)
    pairs = []
    for i in ids:
        ex = E[i]; n0 = count(ex['lines'], ex); V = []
        for lv in (1, 2, 3):
            ls = level_lines(ex, lv); assert count(ls, ex) == n0, (i, lv)
            V.append({'lv': lv, 'name': NAMES[lv], 'lines': ls})
        V.append({'lv': 4, 'name': NAMES[4], 'lines': ex['lines']})
        json.dump(V, open(ROOT / 'drafts' / 'levels' / f'{i}.json', 'w'), ensure_ascii=False, indent=1)
        print(i, n0, 'ölçü, 4 seviye ->', f'drafts/levels/{i}.json')
        if out:
            title = ex['title']['tr'] if isinstance(ex['title'], dict) else ex['title']
            for v in V[:3]:
                e2 = copy.deepcopy(ex); e2['lines'] = v['lines']; e2['id'] = f"{i}-s{v['lv']}"
                e2['title'] = f"{title} - Seviye {v['lv']} ({v['name']['tr']})"
                pairs.append((e2, out / f"{title} - Seviye {v['lv']}.mscz"))
    if out and pairs:
        import musescore
        musescore.to_mscz(pairs)
        for e2, f in pairs:
            subprocess.run([musescore.mscore4(), '-o', str(f.with_suffix('.png')), str(f)], capture_output=True, timeout=300)
        print(len(pairs), '.mscz + png ->', out)


if __name__ == '__main__':
    main(sys.argv[1:])
