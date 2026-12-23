"""“Zor mu geldi?” (Too hard?): for every exercise and topic, its easier version(s), written to `easy`.
Alper's idea (11 Dec 2026): a student opens a groove that is too hard -> “try this simpler one first”.

Kinds (the app labels them):
  step  : the closest easier groove (the same groove with something taken away)
  base  : the simplest version (the first stage it is built on)
  parts : the 2/4 building blocks (Yapı taşları) the bar is made of
  beat  : the song's beat on its own, without the song
  prev  : the step before it in its topic
  level : the level before (reading)
  try   : chosen by hand
  {"t": lesson}  the theory lesson that explains it from the start
  {"d": topic}   (topics) the topic to practise first
Grooves: B is an easier version of A when every note of B is also in A (same time signature and feel) and B comes
earlier in the curriculum (Groove topics in order). An open or half-open hi-hat counts as a hi-hat plus “opening”,
so the same beat with a closed hi-hat is easier; a ghost note is its own thing, so the beat without it is easier.
Hand-written `easier` (a lesson id, an exercise id, or a list of them) comes first.
Run from the repo root after changing exercises or topics: python3 scripts/easier.py   (safe to run twice)"""
import json
from fractions import Fraction as Fr
from collections import Counter

P = 'exercises.json'
d = json.load(open(P))
X = d['exercises']; E = {e['id']: e for e in X}
TOP = d['topics']
TH = {l['id'] for l in json.load(open('theory.json'))['lessons'] if not l.get('soon')}

# ---------- notes as sets ----------
CYM = {'HH': 'CY', 'RD': 'CY', 'CR': 'CY'}
def feats(bar, n_res):
    out = set()
    for k, v in bar.items():
        if not isinstance(v, str) or not k.isupper(): continue
        L = len(v)
        for i, c in enumerate(v):
            if c in '-. ts': continue
            p = Fr(i, L)
            if k in CYM:
                if c == 'g': out.add(('CYg', p)); continue
                out.add(('CY', p))
                if c == 'X': out.add(('CYa', p))
                if c == 'o': out.add(('HHo', p))
                if c == 'h': out.add(('HHh', p))
                if c == 'b': out.add(('RDb', p))   # ride bell: a ride note plus the bell
            elif c == 'g': out.add((k + 'g', p))
            else:
                out.add((k, p))
                if c == 'c': out.add((k + 'c', p))   # cross-stick: a snare note plus the stroke
                if c in 'fFdD': out.add((k + 'f', p))
                if c in 'XFD': out.add((k + 'a', p))
    return frozenset(out)

def bars_of(e):
    """the exercise's bars as note sets (repeat signs resolved), with its time signature and feel"""
    out = []
    for l in e.get('lines', []):
        prev = None
        bs = l.get('bars', [])
        for i, b in enumerate(bs):
            if b.get('mr'): continue
            if b.get('sim') and prev is not None: b = prev
            out.append(b); prev = b
    out = out[e.get('pre', 0):]
    fs = [feats(b, 0) for b in out]
    return [f for f in fs if f]

def feel(e):
    s = e.get('sub', 2)
    return 'tri' if s in (3, 6) else 'str'

def pattern(e):
    """note sets of a groove-like exercise; a full song uses its most common bar"""
    if e.get('builder') or not e.get('lines'): return None
    bs = bars_of(e)
    if not bs: return None
    if e.get('song') or e['cat'] == 'sarki':
        c = Counter(bs).most_common(1)[0][0]
        return [c]
    return bs

BEATS = {}
def inside(b, a, nb):
    """b's notes are all in a, and b keeps every cymbal note a has on a beat
    (a hi-hat only on the “and”s is not an easier version of eighth notes)"""
    if not b <= a: return False
    for n, p in a:
        if n == 'CY' and (p * nb).denominator == 1 and ('CY', p) not in b: return False
    return True

def subset(B, A, nb=4):
    """every bar of B is inside the matching bar of A (B repeats over A)"""
    if len(B) == 1:
        hits = sum(1 for a in A if inside(B[0], a, nb))
        return hits * 2 >= len(A) and inside(B[0], A[0], nb)
    n = max(len(A), len(B))
    if n % len(B) or n % len(A): return False
    return all(inside(B[i % len(B)], A[i % len(A)], nb) for i in range(n))

size = lambda pat: sum(len(b) for b in pat) / len(pat)

# ---------- curriculum order (Groove topics in order, then Styles) ----------
gtops = sorted([t for t in TOP if t['cat'] == 'temel'], key=lambda t: t.get('no', 99)) + [t for t in TOP if t['cat'] == 'stil']
order_min, order_max = {}, {}
k = 0
for t in gtops:
    for s in t['steps'] + ([{'ex': t['test']}] if t.get('test') else []):
        i = s['ex']; order_min.setdefault(i, k); order_max[i] = k; k += 1
INF = 10 ** 6
# Piece 8 (hands only) is the very first rhythm in the lessons and in the beginner path, though it is last in its topic
order_min['g24-8'] = -1

def is_practice(e):
    return (e['cat'] in ('temel', 'stil') and not e.get('clip') and not e.get('artist') and not e.get('builder')
            and not e.get('sample') and not e.get('song') and e['id'] in order_min)

PAT = {i: pattern(e) for i, e in E.items() if e['cat'] in ('temel', 'stil', 'sarki')}
CAND = [i for i in PAT if PAT[i] and is_practice(E[i])]

def groove_easier(a):
    A = PAT.get(a); ea = E[a]
    if not A: return []
    loose = bool(ea.get('clip') or ea.get('artist') or ea.get('song') or a not in order_max)
    oa = INF if loose else order_max[a]
    subs = []
    for b in CAND:
        if b == a: continue
        eb = E[b]
        if eb.get('ts') != ea.get('ts') or feel(eb) != feel(ea): continue
        if order_min[b] >= oa: continue
        B = PAT[b]
        if not subset(B, A, int(str(ea.get('ts', '4/4')).split('/')[0])): continue
        if not loose and size(B) >= size(A) and all(x <= y for x, y in zip(B, A)) and set(B) == set(A): continue
        if not loose and size(B) >= size(A): continue
        subs.append(b)
    if not subs: return []
    # drop duplicates (same notes): keep the one that comes first
    seen, uniq = {}, []
    for b in sorted(subs, key=lambda b: order_min[b]):
        key = tuple(sorted(PAT[b]))
        if key in seen: continue
        seen[key] = b; uniq.append(b)
    step = max(uniq, key=lambda b: (size(PAT[b]), order_min[b]))
    base = min(uniq, key=lambda b: order_min[b])
    out = [{"e": step, "k": "beat" if loose else "step"}]
    if base != step: out.append({"e": base, "k": "base"})
    return out

# building blocks: a 4/4 bar made of two 2/4 parts of the groove builder
PARTS = {i: PAT.get(i) or pattern(E[i]) for i in E if i.startswith('g24-')}
def half(fs, h):
    return frozenset((n, (p - Fr(h, 2)) * 2) for n, p in fs if Fr(h, 2) <= p < Fr(h + 1, 2))
def parts_of(a):
    ea = E[a]; A = PAT.get(a)
    if not A or ea.get('ts') != '4/4' or feel(ea) != 'str' or len(set(A)) != 1: return None
    got = []
    for h in (0, 1):
        hb = half(A[0], h); m = None
        for pid, pp in PARTS.items():
            if pp and pp[0] == hb: m = pid; break
        if not m: return None
        got.append(m)
    return got

# ---------- topics ----------
def topic_of(i):
    """the topic that gives the exercise the most context (not the list of 26 rudiments)"""
    best = None
    for t in TOP:
        if t['id'] == 'rud-26': continue
        items = [s['ex'] for s in t['steps']] + ([t['test']] if t.get('test') else [])
        if i in items:
            ix = items.index(i)
            if best is None or ix > best[1]: best = (t, ix, items)
    return best

def prev_topic(t):
    sib = sorted([x for x in TOP if x['cat'] == t['cat'] and x['id'] != 'rud-26'], key=lambda x: x.get('no', 99))
    i = sib.index(t)
    return sib[i - 1] if i > 0 else None

# ---------- hand-chosen ----------
HAND = {
    'first-fill': ['beat-a'], 'form-builder': ['first-fill'], 'atak-calisma': ['first-fill', 'form-builder'],
    'fill-16-toms': ['form-builder'], 'paradiddle-fill': ['paradiddle', 'fill-16-toms'],
    'rud-flam-para': ['paradiddle'], 'rud-flam-pdd': ['rud-pdd'], 'rud-dp1': ['paradiddle'], 'rud-dp2': ['rud-dp1'],
    'the-reason': ['blok-the-reason-11'], '21-guns': ['blok-21-guns-12'], 'radioactive': ['blok-radioactive-3313'],
    'livin-on-a-prayer': ['blok-livin-on-a-prayer-31'], 'sunflower': ['blok-sunflower-38'], 'roxanne': ['roxanne-verse'],
    'senkop-3-orig': ['senkop-3'], 'groove-builder': ['g24-1'], 'offbeat-b': ['offbeat-a'], 'offbeat-1': ['offbeat-b', 'beat-a'], 'kid-2': ['kid-1'], 'kid-3': ['kid-2'],
    'kick-1and': ['beat-a'], 'last-nite': ['beat-a'], 'faded': ['beat-a'], 'dani-california': ['kick-1and', 'beat-a'], 'less-i-know': ['beat-a'], 'californication': ['beat-a'], 'circles': ['beat-a'], 'sweet-child': ['beat-c', 'beat-g'], 'scar-tissue': ['senkop-3', 'beat-a'], 'teen-spirit': ['kick-1and', 'beat-a'], 'animal': ['kick-and-2', 'beat-a'], 'gabriela': ['hh16-1', 'beat-a'], 'superstition': ['hh16-1', 'beat-a'], 'cantaloupe-island': ['beat-a'], 'pride-and-joy': ['shuf-ghost-24', 'bb-shuffle'], 'apt': ['beat-a'], 'get-lucky': ['stil-disko', 'beat-a'], 'bang-bang': ['beat-a'], 'last-christmas': ['beat-a'], 'levitating': ['beat-a'], 'vultures-full': ['vultures', 'beat-a'], 'seven-nation-army': ['beat-a'], 'blind-128': ['bb-128'], 'nem-68': ['bb-68'],
    # no easier groove: the lesson on how the bar is counted (Alper, 12 Dec)
    'bb-68': ['olcu-isaretleri'], 'bb-128': ['olcu-isaretleri'], 'bb-shuffle': ['shuf-intro', 'shuffle'],
    # rudiments: the one that is really simpler, not just the one before in the list
    'rud-flam-acc': ['rud-flam'], 'rud-flamacue': ['rud-flam-acc'], 'rud-flam-pdd': ['rud-pdd', 'rud-flam-para'],
    'rud-l25': ['rud-sdt'], 'rud-dp1': ['paradiddle', 'rud-drag'],
    # road-map signs: the sign it builds on (dynamics and long rests build on none)
    'isaret-volta': ['isaret-tekrar'], 'isaret-dc-fine': ['isaret-tekrar'], 'isaret-dc-coda': ['isaret-dc-fine'],
    # mixed reading: the level it mixes
    'oku-k-1': ['oku-6-1'], 'oku-k-3': ['oku-12-1'], 'oku-k-4': ['oku-15-1', 'oku-16-1'], 'oku-bs-1': ['oku-k-1'], 'oku-bs-2': ['oku-k-2'],
    'oku-16-1': ['rud-flam', 'rud-drag'],
}
# the step before in the topic is not an easier version for these (Alper, 12 Dec: never offer something harder)
NOPREV = {'rud-5', 'rud-pdd', 'rud-flam-acc', 'rud-flamacue', 'rud-flam-pdd', 'rud-l25', 'rud-dp1',
          'isaret-volta', 'isaret-dc-fine', 'isaret-dc-coda', 'isaret-dinamik', 'isaret-uzun-sus', 'isaret-sarki',
          'oku-k-1', 'oku-k-3', 'oku-k-4', 'oku-bs-1', 'oku-bs-2'}
# reading levels: the earlier level that is really the easier version (a new time signature is not an easier sixteenth)
LEVEL_EASY = {'okuma-8': 'okuma-3', 'okuma-11': 'okuma-9', 'okuma-12': 'okuma-3', 'okuma-14': 'okuma-12', 'okuma-15': 'okuma-9'}
# groove topics all build on the basic beats (the topic before is not always a prerequisite: Shuffle -> Common beats)
TOPIC_HAND = {'stiller': 'temel-beat', **{t['id']: 'temel-beat' for t in TOP if t['cat'] == 'temel' and t['id'] != 'temel-beat'}}

def entry(x, k='try'):
    if x in TH and x not in E: return {"t": x}
    return {"e": x, "k": k}

out_n = Counter()
for e in X:
    i = e['id']; L = []
    man = e.get('easier'); man = [man] if isinstance(man, str) else (man or [])
    for x in man + HAND.get(i, []):
        if x == i or (x not in E and x not in TH): continue
        L.append(entry(x))
    cat = e['cat']
    tp = topic_of(i)
    if cat in ('temel', 'stil', 'sarki') and not e.get('builder'):
        L += groove_easier(i)
        ps = parts_of(i)
        if ps and not i.startswith('g44-') and not i.startswith('g24-'):
            for pid in dict.fromkeys(ps): L.append({"e": pid, "k": "parts"})
    if tp and cat not in ('_mini',):
        t, ix, items = tp
        pe = E.get(items[ix - 1]) if ix > 0 else None
        song_like = pe is not None and bool(pe.get('clip') or pe.get('artist') or pe.get('song'))
        other_ts = pe is not None and (pe.get('ts') or '4/4') != (e.get('ts') or '4/4')  # 6/8 is not an easier 12/8
        # the step before is only offered when it really is easier: for grooves its notes must all be in this one
        # (Alper, 12 Dec: the first rhythm, Piece 8, got Piece 7 with kicks as its "easier" step)
        # (easier = its notes are all in this one, or fewer notes per bar and nothing this one does not have:
        #  no new drum, ghost note, accent or open hi-hat)
        harder = False
        if pe is not None and PAT.get(i) and PAT.get(pe['id']):
            kinds = lambda P: {n for b in P for n, _ in b}
            A, B = PAT[i], PAT[pe['id']]
            nb = int(str(e.get('ts', '4/4')).split('/')[0])
            easier = subset(B, A, nb) or (size(B) < size(A) and kinds(B) <= kinds(A))   # a step to the side (same amount) is not easier
            harder = feel(pe) != feel(e) or not easier or size(B) > size(A)
        elif pe is not None and (PAT.get(i) or PAT.get(pe['id'])) and cat in ('temel', 'stil'):
            harder = True   # a groove next to a builder page: no way to compare, leave it out
        if i in NOPREV: harder = True
        if pe and not any(x.get('e') == pe['id'] for x in L) and not song_like and not other_ts and not harder:
            L.append({"e": items[ix - 1], "k": "prev"})
        if cat in ('rudiment',) and ix > 1:
            L.append({"e": items[0], "k": "base"})
        if ix == 0 and cat in ('okuma',):
            pt = prev_topic(t)
            if t['id'] in LEVEL_EASY: pt = next(x for x in TOP if x['id'] == LEVEL_EASY[t['id']])
            if i in NOPREV: pt = None
            if pt: L.append({"e": pt['steps'][0]['ex'], "k": "level"})
        if t.get('theory') and t['theory'] in TH: L.append({"t": t['theory']})
    # children's reading: the example first, then the step before
    if i.startswith('kr-'):
        steps = d['paths'].get('kidread', [])
        for si, st in enumerate(steps):
            its = [x['ex'] for x in st['items']]
            if i in its:
                j = its.index(i)
                if j > 0: L.append({"e": its[0], "k": "prev"})
                elif si > 0:   # the example of the step before (a test step has none: go further back)
                    ex = next((st2['items'][0]['ex'] for st2 in reversed(steps[:si]) if st2['items'][0]['ex'].endswith('-ex')), None)
                    if ex: L.append({"e": ex, "k": "prev"})
    # unique, existing, max 3
    seen, clean = set(), []
    for x in L:
        key = x.get('e') or ('t:' + x.get('t', ''))
        if key in seen or (x.get('e') and x['e'] not in E) or x.get('e') == i: continue
        seen.add(key); clean.append(x)
    clean = clean[:3]
    # an empty list on purpose: without it the app falls back to the step before in the topic (Vultures before 6/8)
    e['easy'] = clean
    if clean: out_n['ex'] += 1

for t in TOP:
    pt = TOPIC_HAND.get(t['id'])
    if not pt:
        p = prev_topic(t) if t['id'] != 'rud-26' else None
        pt = p['id'] if p else None
    if pt: t['easy'] = [{"d": pt}]; out_n['topic'] += 1
    else: t.pop('easy', None)

json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
print(dict(out_n), 'of', len(X), 'exercises,', len(TOP), 'topics')
