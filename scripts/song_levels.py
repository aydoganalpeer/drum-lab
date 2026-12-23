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
Levels 1 and 2 show every bar written out, no repeat sign (19 Dec, Alper: children are learning to read, they follow the
notes): the data keeps the repeat, the variant says noSim and the app draws the bar out.
A level that comes out the same as the next one up is left out and the levels are numbered again (a song in plain eighths has
no separate eighth level); the top level is the song itself (no lines of its own: the app uses the song's lines).
Usage: python3 scripts/song_levels.py <id> [<id> ...] [--mscz DIR]   writes drafts/levels/<id>.json (the variants) and, with
--mscz, MuseScore files "<Title> - Seviye N.mscz" and PNG pages of each level into DIR.
       python3 scripts/song_levels.py --write   puts the levels of the songs in IN_APP into exercises.json (variants, lvDef 4:
the song page opens as on the record, the level buttons above it); made again from the song's own lines every time, so run it
after a song's script (and musescore.py apply), before levels6.py and easier.py. 19 Dec 2026: Alper "uygulamaya ekle"."""
IN_APP = 'songs'   # every full song (cat sarki) but SKIP
SKIP = {'yellow-easy'}   # already an easy version of Yellow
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


LANES = ('SN', 'BD', 'HH', 'CR', 'FT', 'T1', 'T2', 'RD', 'HF')


def lanes(bar):
    return {k: v for k, v in bar.items() if k in LANES and isinstance(v, str)}


def meta(bar):
    """what a bar carries besides its notes (section name, repeat signs, endings, D.S./D.C., text, dynamics): kept on every level,
    so the play order (road) and the section labels stay the same"""
    return {k: v for k, v in bar.items() if k not in LANES and k not in ('sim', 'mr', 'cue')}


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


# Ladder B (19 Dec 2026, Alper showed a 5-level sheet of Teen Spirit: "bundan esinlen"; the method, not the sheet):
#   B1  the groove in quarters WITH the cymbal: a quarter on the song's cymbal (open where the song's hi-hat is open on the
#       beat: "loose"), kick + snare as level 1; a fill (the notes after the bar's last cymbal hit, three or more) in eighths
#   B2  the groove in eighths: the song's cymbal, kick and snare on the eighths; fills in eighths too (19 Dec, Alper: 16ths
#       from level 3)
#   B3  the song's syncopated snare too (its 16ths), the kick still only on the eighths outside fills, flams kept; in a
#       triplet line the notes on the eighths and eighth triplets
#   B4  the song as written
STYLE = {}   # ladder B for every song (19 Dec, Alper: "diğer şarkıları da bu mantıkla"); 'a' keeps ladder A
NAMES_B = {1: T('Dörtlük hi-hat', 'Hi-hat in kwarten', 'Quarter-note hi-hat'),
           2: T('Sekizlik groove', 'Groove in achtsten', 'Eighth-note groove'),
           3: T('Trampette senkoplar', 'Syncopen op de snare', 'Syncopated snare'),
           4: NAMES[4]}
# a triplet song on the 6-step grid (a shuffle with diddles): level B2 has no eighths to keep (nothing on the "and"),
# only the beats, and B3 the triplets without the ghost notes (23 Dec 2026, Pride and Joy; sub 3 keeps its names: there
# B2 keeps every triplet)
NAMES_T = {1: NAMES_B[1], 2: T('Dörtlük groove', 'Groove in kwarten', 'Quarter-note groove'),
           3: T("Triplet'ler, hayalet notasız", 'Triolen, zonder ghost notes', 'Triplets, no ghost notes'), 4: NAMES[4]}
# bars written by hand for one song: {id: {bar index from 0: {level: bar}}}
OVR = {'teen-spirit': {3: {   # the snare hits before the band: snare on the beats, kick on the "and"s
    1: {'SN': 'x---x---x---x---', 'BD': '--x---x---x---x-'},
    2: {'SN': 'x---x---x---x---', 'BD': '--x---x---x---x-', 'HH': '--o---o---o-----'},
    3: {'SN': 'f---f---f---f---', 'BD': '--x---x---x---x-', 'HH': '--o---o---o-----'}}}}


def level_bar_b(bar, sub, lv):
    L = lanes(bar); W = 4 * sub; e8 = max(1, sub // 2)
    hit = lambda k, i: k in L and i < len(L[k]) and L[k][i] not in '-' and L[k][i] != 'g'
    cyms = [i for k in CYM for i in range(W) if hit(k, i)]
    last = max(cyms) if cyms else -1
    region = [i for i in range(last + 1, W) if any(hit(k, i) for k in DRUMS)]
    fill0 = region[0] if len(region) >= 3 else W            # the fill starts here (W: no fill)
    out = {}
    put = lambda k, i, c='x': out.setdefault(k, ['-'] * W).__setitem__(i, c)
    trip = sub % 3 == 0 and sub >= 6
    for k in L:
        for i in range(W):
            if not hit(k, i): continue
            c = L[k][i]; plain = c if (k == 'HH' and c in 'oh') or (k == 'RD' and c == 'b') or (k == 'SN' and c == 'c') else 'x'
            if i >= fill0:                                   # the fill
                if k == 'BD' and (i if lv < 3 else i % e8): continue   # the kick in a fill: on 1 only (B3: on the eighths)
                short = W - fill0 <= sub * 3 // 2
                if lv <= 2 and i % e8: continue                        # levels 1-2: the fill in eighths (Alper, 19 Dec)
                put(k, i, (c if c in 'fd' and lv >= 3 else plain) if k in DRUMS else plain); continue
            if lv == 3:
                if k == 'BD' and i % e8 and not (trip and i % (sub // 3) == 0): continue
                if trip and i % e8 and i % (sub // 3): continue
                put(k, i, c if c in 'fdo' or (k == 'RD' and c == 'b') else plain); continue
            if lv == 2:
                if i % e8: continue
                put(k, i, plain); continue
    if lv == 1:                                                # quarters: per beat, as level 2 of ladder A but loose
        for b in range(4):
            p, span = b * sub, range(b * sub, min((b + 1) * sub, fill0))
            if p >= fill0: break
            sn = any(hit(k, p) for k in DRUMS)
            if sn: put('SN', p)
            if hit('BD', p) or (b in (0, 2) and not sn and any(hit('BD', i) for i in span)): put('BD', p)
            if hit('CR', p): put('CR', p)
            elif any(hit('RD', i) for i in span): put('RD', p)
            elif any(hit('HH', i) for i in span):
                hh = [L['HH'][i] for i in span if hit('HH', i)]
                put('HH', p, 'o' if (hit('HH', p) and L['HH'][p] == 'o') or (not hit('HH', p) and all(c == 'o' for c in hh)) else 'x')
            elif hit('HF', p): put('HF', p)
    return {k: ''.join(v) for k, v in out.items()} or None


def level_lines(ex, lv):
    out = []; st = STYLE.get(ex['id'], 'b'); ov = OVR.get(ex['id'], {}); at = 0
    for l in ex['lines']:
        sub = l.get('sub', ex.get('sub', 4)); bars = []; prev = None
        for b in l['bars']:
            m = meta(b)
            if 'mr' in b: bars.append(dict({'mr': b['mr']}, **m)); prev = None; at += b['mr']; continue
            src = prev if b.get('sim') else b; prev = src
            nb = None
            if src is not None:
                nb = ov[at][lv] if at in ov and lv in ov[at] else (level_bar_b if st == 'b' else level_bar)(src, sub, lv)
            at += 1
            if nb is None:                                   # a rest bar (a repeat sign right after a rest is one too)
                if bars and 'mr' in bars[-1] and not m and not meta(bars[-1]): bars[-1]['mr'] += 1
                else: bars.append(dict({'mr': 1}, **m))
                continue
            last = last_real(bars)
            if bars and 'mr' not in bars[-1] and last is not None and lanes(last) == nb: bars.append(dict({'sim': True}, **m))
            else: bars.append(dict(nb, **m))
        nl = {k: v for k, v in l.items() if k != 'bars'}; nl['bars'] = bars
        out.append(nl)
    return out


def last_real(bars):
    for b in reversed(bars):
        if not b.get('sim'): return b if 'mr' not in b else None
    return None


def count(lines, ex):
    return sum(b.get('mr', 1) for l in lines for b in l['bars'])


def flatbars(lines, sub0):
    out = []
    for l in lines:
        prev = None
        for b in l['bars']:
            if 'mr' in b: out += [None] * b['mr']; prev = None; continue
            src = prev if b.get('sim') else b; prev = src
            out.append(None if src is None else tuple(sorted((k, v) for k, v in lanes(src).items() if '-' * len(v) != v)))
    return out


def variants(ex):
    i = ex['id']; n0 = count(ex['lines'], ex); sub0 = ex.get('sub', 4); st = STYLE.get(i, 'b')
    cand = []
    for lv in (1, 2, 3):
        ls = level_lines(ex, lv); assert count(ls, ex) == n0, (i, lv)
        cand.append((lv, ls))
    cand.append((4, ex['lines']))
    keep = [c for j, c in enumerate(cand) if j == len(cand) - 1 or flatbars(c[1], sub0) != flatbars(cand[j + 1][1], sub0)]
    V = []
    for n, (src, ls) in enumerate(keep, 1):
        names = (NAMES_T if sub0 == 6 else NAMES_B) if st == 'b' else NAMES
        v = {'lv': n, 'name': names[src], 'level': min(n, ex.get('level', 4)) if src < 4 else ex.get('level', 4)}
        if src < 4: v['lines'] = ls
        else: v['orig'] = True
        if src <= 2: v['noSim'] = True
        V.append(v)
    return V


def songs(d):
    return [e['id'] for e in d['exercises'] if e.get('cat') == 'sarki' and e.get('lines') and e['id'] not in SKIP
            and (e.get('ts') or '4/4') == '4/4']


def write():
    d = json.load(open(ROOT / 'exercises.json')); ids = set(songs(d) if IN_APP == 'songs' else IN_APP); n = 0
    for e in d['exercises']:
        if e['id'] in ids:
            V = variants(e); e['variants'] = V; e['lvDef'] = V[-1]['lv']; n += 1
            print(e['id'], 'seviyeler', [v['lv'] for v in V])
    json.dump(d, open(ROOT / 'exercises.json', 'w'), ensure_ascii=False, indent=1)
    print(n, 'şarkı')


def written_out(lines):
    """the repeat signs replaced by the bars they repeat (what the app draws for noSim)"""
    out = []
    for l in lines:
        bars, prev = [], None
        for b in l['bars']:
            if b.get('sim') and prev is not None: bars.append(copy.deepcopy(prev)); continue
            bars.append(b); prev = None if 'mr' in b else b
        nl = dict(l); nl['bars'] = bars; out.append(nl)
    return out


def main(a):
    if '--write' in a: return write()
    out = Path(a[a.index('--mscz') + 1]) if '--mscz' in a else None
    png = '--png' in a
    d = json.load(open(ROOT / 'exercises.json')); E = {e['id']: e for e in d['exercises']}
    ids = [x for x in a if not x.startswith('--') and x != str(out)] or songs(d)
    (ROOT / 'drafts' / 'levels').mkdir(parents=True, exist_ok=True)
    pairs = []
    for i in ids:
        ex = E[i]; n0 = count(ex['lines'], ex); V = variants(ex)
        json.dump(V, open(ROOT / 'drafts' / 'levels' / f'{i}.json', 'w'), ensure_ascii=False, indent=1)
        print(i, n0, 'ölçü, seviyeler', [v['lv'] for v in V], '->', f'drafts/levels/{i}.json')
        if out:
            title = ex['title']['tr'] if isinstance(ex['title'], dict) else ex['title']
            title = ''.join(c for c in title if c.isalnum() or c in " .-_'").replace("'", '')
            for v in V:
                if 'lines' not in v: continue
                e2 = copy.deepcopy(ex); e2.pop('variants', None); e2['id'] = f"{i}-s{v['lv']}"
                e2['lines'] = written_out(v['lines']) if v.get('noSim') else v['lines']
                e2['title'] = f"{title} - Seviye {v['lv']} ({v['name']['tr']})"
                pairs.append((e2, out / f"{title} - Seviye {v['lv']}.mscz"))
    if out and pairs:
        import musescore
        musescore.to_mscz(pairs)
        if png:
            for e2, f in pairs:
                subprocess.run([musescore.mscore4(), '-o', str(f.with_suffix('.png')), str(f)], capture_output=True, timeout=300)
        print(len(pairs), '.mscz ->', out)


if __name__ == '__main__':
    main(sys.argv[1:])
