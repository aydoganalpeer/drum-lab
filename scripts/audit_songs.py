"""Notation check over every song (23 Dec 2026, Alper: "hepsini yap"): prints, per song, bars worth a look: empty bars
that are not written as rests, hi-hat and ride at the same step, a drum used only once or twice in the whole song, a bar
that differs by one note from two equal bars on each side (A A B A A: a typo or a real variation), and a change of
cymbal (hi-hat <-> ride) inside one section. Nothing is changed. Run from the repo root: python3 scripts/audit_songs.py"""
import json, collections, sys
d = json.load(open('exercises.json'))
LANES = ('HH', 'RD', 'CR', 'T1', 'T2', 'SN', 'FT', 'BD', 'HF')
out = collections.defaultdict(list)


def norm(b):
    return {k: v for k, v in b.items() if k in LANES and set(v) != {'-'}}


for e in d['exercises']:
    if not (e.get('song') and e.get('lines')): continue
    sid = e['id']; bars = []; prev = None; n = 0
    lane_cnt = collections.Counter()
    for l in e['lines']:
        sub = l.get('sub', e.get('sub', 4))
        for b in l['bars']:
            if b.get('mr'): n += b['mr']; prev = None; continue
            n += 1
            bb = prev if b.get('sim') else b; prev = bb
            nb = norm(bb or {})
            bars.append((n, l['name']['tr'], sub, nb))
            for k, v in nb.items(): lane_cnt[k] += sum(c != '-' for c in v)
    # 1 empty bars (no notes, not a rest)
    for n_, sec, sub, nb in bars:
        if not nb: out[sid].append(f'{n_} ({sec}): boş ölçü (sus olarak yazılmamış)')
    # 2 hi-hat and ride at the same step
    for n_, sec, sub, nb in bars:
        if 'HH' in nb and 'RD' in nb:
            both = [i for i, (a, c) in enumerate(zip(nb['HH'], nb['RD'])) if a != '-' and c != '-']
            if both: out[sid].append(f'{n_} ({sec}): hi-hat ve ride aynı anda (adım {both[:4]})')
    # 3 a lane used only once or twice in the whole song
    for k, c in lane_cnt.items():
        if c <= 2 and k not in ('CR',):
            where = [n_ for n_, s, sub, nb in bars if k in nb]
            out[sid].append(f'{k} tüm şarkıda sadece {c} nota (ölçü {where})')
    # 4 one-note odd-one-out: prev == next, this bar differs by one note
    for i in range(2, len(bars) - 2):
        a, b, c = bars[i - 1][3], bars[i][3], bars[i + 1][3]
        if a != c or a == b or bars[i - 1][2] != bars[i][2] or bars[i - 2][3] != a or bars[i + 2][3] != a: continue
        diff = 0
        for k in set(a) | set(b):
            x, y = a.get(k, '-' * len(next(iter(b.values()), '-'))), b.get(k)
            if y is None: y = '-' * len(x)
            if len(x) != len(y): diff = 99; break
            diff += sum(p != q for p, q in zip(x, y))
        if diff == 1: out[sid].append(f'{bars[i][0]} ({bars[i][1]}): komşularından tek bir notayla farklı')
    # 5 cymbal switches inside a section (HH <-> RD) without the section changing
    for i in range(1, len(bars)):
        p, q = bars[i - 1], bars[i]
        if p[1] != q[1]: continue
        pc = 'RD' if 'RD' in p[3] and 'HH' not in p[3] else 'HH' if 'HH' in p[3] and 'RD' not in p[3] else None
        qc = 'RD' if 'RD' in q[3] and 'HH' not in q[3] else 'HH' if 'HH' in q[3] and 'RD' not in q[3] else None
        if pc and qc and pc != qc: out[sid].append(f'{q[0]} ({q[1]}): bölüm içinde {pc} → {qc}')

for sid, items in out.items():
    print('==', sid, len(items))
    for it in items[:40]: print('   ', it)
