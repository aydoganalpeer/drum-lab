"""Drum Lab ⇄ MuseScore (14 Dec 2026): the notation in exercises.json as MusicXML files that MuseScore opens, and back.

  python3 scripts/musescore.py export <id> [<id> ...] [--out DIR] [--mscz]   one <id>.musicxml per exercise (default
        ./musescore); --mscz: MuseScore 4 files instead, with scripts/musescore.mss (section names on the left)
  python3 scripts/musescore.py import <file> [--id ID] [--write] [--force]
        read a file Alper edited (.mscz through MuseScore 4, .musicxml or .mxl) back into its exercise. Without --write it only reports which bars
        changed. With --write it changes exercises.json and keeps the file as notation/<id>.musicxml.
  python3 scripts/musescore.py apply      read every notation/*.musicxml in again: run it after any script that writes
                                          exercises.json (Alper's edits win over what the scripts generate)
  python3 scripts/musescore.py check [<id> ...] [--musescore]
        export, read back and compare every exercise (or the ones named); --musescore re-saves each file with MuseScore
        first (mscore3 in the container), as if Alper had opened and saved it

Alper edits the notation in MuseScore instead of writing it again. MuseScore's standard drum set; hands voice 1 (stems
up), feet voice 2 (stems down). Each line (song section, kid song level) starts with a rehearsal mark carrying its name and
on a new system; the names are how a file is split back into lines, so they must stay as they are. Kept both ways:
accent, ghost note (in brackets), flam and drag (grace notes), open and half-open hi-hat, hi-hat foot, tie, sticking (R/L/B
as lyrics), % bars, rests of several bars, repeats, 1st/2nd endings, segno/coda/To Coda/Fine/D.S./D.C., dynamics, text,
"Sıra sende" bars, time signatures, triplets (sub 3 and 6, all places written), fine grid (32nds with 16th triplets),
6/8, 12/8 and aksak meters.

Reading back changes only the bars that changed: every other bar keeps exactly what exercises.json had (written rests,
% signs, etc.), compared bar by bar in order (inserted or removed bars are found too). A song's audio map counts bars:
if a synced song's bar count changes, import refuses until the map has been measured again (or --force).
"""
import difflib, json, os, re, subprocess, sys, tempfile, zipfile, xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / 'exercises.json'
NOTA = ROOT / 'notation'
INS = ['CR', 'HH', 'RD', 'T1', 'T2', 'SN', 'FT', 'BD', 'HF']
CODE = {'-': 0, '.': 0, ' ': 0, 'x': 1, 'X': 2, 'g': 3, 'o': 4, 'f': 5, 'd': 6, 'D': 7, 'F': 8, 't': 9, 's': 10, 'h': 11, 'b': 12, 'c': 13}
CH = {1: 'x', 2: 'X', 3: 'g', 4: 'o', 5: 'f', 6: 'd', 7: 'D', 8: 'F', 9: 't', 10: 's', 11: 'h', 12: 'b', 13: 'c'}
# our drum -> (MuseScore drum set pitch, display step, octave, notehead, voice: 1 hands, 2 feet)
KIT = {'CR': (49, 'A', 5, 'x', 1), 'HH': (42, 'G', 5, 'x', 1), 'RD': (51, 'F', 5, 'x', 1), 'T1': (50, 'E', 5, None, 1),
       'T2': (47, 'D', 5, None, 1), 'SN': (38, 'C', 5, None, 1), 'FT': (43, 'A', 4, None, 1), 'BD': (36, 'F', 4, None, 2),
       'HF': (44, 'D', 4, 'x', 2)}
OPEN_HH, HALF_HH = 46, 23  # 23: half-open hi-hat in common drum maps; its own sound, so MuseScore keeps its diamond head
BELL, XSTICK = 53, 37  # ride bell (diamond on the ride line) and cross-stick (x on the snare): the drum set's own pieces
NAMES = {49: 'Crash Cymbal 1', 42: 'Closed Hi-Hat', 46: 'Open Hi-Hat', 23: 'Half-Open Hi-Hat', 51: 'Ride Cymbal 1', 53: 'Ride Bell', 37: 'Side Stick', 50: 'High Tom', 47: 'Low-Mid Tom',
         38: 'Acoustic Snare', 43: 'High Floor Tom', 36: 'Bass Drum 1', 44: 'Pedal Hi-Hat'}
# MuseScore drum set pitches back to our drums, other kit pieces from its palette included
PITCH = {35: 'BD', 36: 'BD', 37: 'SN', 38: 'SN', 39: 'SN', 40: 'SN', 41: 'FT', 43: 'FT', 45: 'T2', 47: 'T2', 48: 'T1', 50: 'T1',
         42: 'HH', 46: 'HH', 23: 'HH', 44: 'HF', 49: 'CR', 52: 'CR', 55: 'CR', 57: 'CR', 51: 'RD', 53: 'RD', 59: 'RD'}
POS = {('A', 5): 'CR', ('G', 5): 'HH', ('F', 5): 'RD', ('E', 5): 'T1', ('D', 5): 'T2', ('C', 5): 'SN', ('A', 4): 'FT',
       ('G', 4): 'FT', ('F', 4): 'BD', ('E', 4): 'BD', ('D', 4): 'HF'}
DIV = 24  # divisions a quarter: 32nds, eighth and sixteenth triplets all fit
BIN = [(F(4), 'whole', 0), (F(3), 'half', 1), (F(2), 'half', 0), (F(3, 2), 'quarter', 1), (F(1), 'quarter', 0),
       (F(3, 4), 'eighth', 1), (F(1, 2), 'eighth', 0), (F(3, 8), '16th', 1), (F(1, 4), '16th', 0), (F(3, 16), '32nd', 1),
       (F(1, 8), '32nd', 0)]
START_REP, END_REP = ('segno', 'coda'), ('tocoda', 'fine', 'dscoda', 'dsfine', 'dcfine', 'dccoda')
JUMP = {'tocoda': ('To Coda', 'tocoda="coda"'), 'fine': ('Fine', 'fine="yes"'), 'dscoda': ('D.S. al Coda', 'dalsegno="segno"'),
        'dsfine': ('D.S. al Fine', 'dalsegno="segno"'), 'dcfine': ('D.C. al Fine', 'dacapo="yes"'), 'dccoda': ('D.C. al Coda', 'dacapo="yes"')}
WORDS = {'tocoda': 'tocoda', 'fine': 'fine', 'dsalcoda': 'dscoda', 'dsalfine': 'dsfine', 'dcalfine': 'dcfine', 'dcalcoda': 'dccoda',
         'coda': 'coda', 'segno': 'segno'}
SILENT = 'Sıra sende'  # a "your turn" bar: shown, not played


class Bad(Exception):
    pass


def tx(v):
    return v.get('tr') if isinstance(v, dict) else (v or '')


def grid(ts, want, grp):
    """the app's grid (index.html grid()), plus the length of a step and the groups a bar is written in, in quarters"""
    TN, TD = map(int, str(ts or '4/4').split('/'))
    compound = TD == 8 and TN % 3 == 0 and not grp
    sub = 3 if compound else (want if want in (1, 2, 3, 4, 6, 24) else 2)
    tup = not compound and sub in (3, 6)
    beats = TN // 3 if compound else TN
    six = 2 if compound else 0 if tup else F(2 if TD == 8 else 4, sub)
    if compound: groups = [F(3, 2)] * beats
    elif grp: groups = [F(g, 2) for g in grp]
    elif TD == 8: groups = [F(1, 2)] * TN
    else: groups = [F(4, TD)] * TN
    return dict(ts=f'{TN}/{TD}', grp=bool(grp) and not compound and TD == 8, TN=TN, TD=TD, sub=sub, tup=tup, res=beats * sub, stepQ=F(six, 4) if six else F(1, sub),
                groups=groups, barQ=F(TN * 4, TD))


def slots(ex):
    """the lines one file holds, in order, each with the rehearsal mark that starts it"""
    out, ls = [], ex.get('lines') or []
    for i, l in enumerate(ls):
        out.append(dict(line=l, label=tx(l.get('name')) or (f'Satır {i + 1}' if len(ls) > 1 or ex.get('variants') else ''),
                        G=grid(l.get('ts') or ex.get('ts'), l.get('sub') or ex.get('sub') or 2, None if l.get('ts') else ex.get('grp'))))
    for v in ex.get('variants') or []:
        base = f"Seviye {v.get('lv')}" + (f": {tx(v.get('name'))}" if v.get('name') else '')
        for j, l in enumerate(v.get('lines') or []):   # a song's top level (orig) uses the song's own lines
            lab = base + (f' · {tx(l.get("name"))}' if l.get('name') else '' if j == 0 else f' ({j + 1})')
            out.append(dict(line=l, label=lab, G=grid(l.get('ts') or v.get('ts') or ex.get('ts'), l.get('sub') or v.get('sub') or ex.get('sub') or 2,
                                                        None if (l.get('ts') or v.get('ts')) else ex.get('grp'))))
    return out


# ---------------------------------------------------------------- one bar = a "unit": what both sides are compared on
def hits(b, res):
    if b.get('mr'): return frozenset()
    out = set()
    for k in INS:
        s = str(b.get(k) or '')
        for i, ch in enumerate(s[:res]):
            v = CODE.get(ch, 0)
            if v: out.add((i, k, v))
    return frozenset(out)


def resolve(bars, res):
    """the notes each bar plays, % bars filled in as the app does (prep in index.html)"""
    c = [hits(b, res) for b in bars]
    for bi, b in enumerate(bars):
        if b.get('sim') and bi: c[bi] = c[bi - 1]
    for bi, b in enumerate(bars):
        if b.get('sim2') and bi > 1 and bi + 1 < len(bars): c[bi], c[bi + 1] = c[bi - 2], c[bi - 1]
    return c


def marks(b):
    """(marks at the start of a bar, marks at its end)"""
    sm, em = {}, {}
    if b.get('sec'): sm['sec'] = b['sec']
    if b.get('beg'): sm['beg'] = b['beg']
    if b.get('dyn'): sm['dyn'] = b['dyn']
    if b.get('silent'): sm['silent'] = True
    rs = b.get('rep') or []
    rs = [rs] if isinstance(rs, str) else rs
    if [r for r in rs if r in START_REP]: sm['rep'] = tuple(sorted(r for r in rs if r in START_REP))
    if [r for r in rs if r in END_REP]: em['rep'] = tuple(sorted(r for r in rs if r in END_REP))
    if b.get('txt'): em['txt'] = b['txt']
    if b.get('end'): em['end'] = b['end']
    v = b.get('volta')
    if v:
        n, kind = int(v[0] or 0), v[1]
        if kind in ('both', 'begin'): sm['volta'] = n
        if kind == 'mid': sm['vmid'] = True
        if kind in ('both', 'end'): em['volta'] = True
    return sm, em


def stick_of(st, bi, res):
    s = (st or '')[bi * res:(bi + 1) * res].ljust(res)
    return tuple(ch.upper() if ch.upper() in 'RLB' else ' ' for ch in s)


def units(slot):
    l, res = slot['line'], slot['G']['res']
    bars, st = l['bars'], l.get('st') or ''
    c = resolve(bars, res)
    out = []
    for bi, b in enumerate(bars):
        n = max(1, round(b['mr'])) if b.get('mr') else 1
        sm, em = marks(b)
        mode = 1 if b.get('sim') and bi else 2 if (b.get('sim2') or (bi and bars[bi - 1].get('sim2'))) else 0
        for k in range(n):
            out.append(dict(bi=bi, k=k, n=n, c=c[bi] if k == 0 else frozenset(), stick=stick_of(st, bi, res) if k == 0 else (' ',) * res,
                            sm=sm if k == 0 else {}, em=em if k == n - 1 else {}, mode=mode))
    return out


UNACC = {2: 1, 7: 6, 8: 5}
ACC = {1: 2, 6: 7, 5: 8}
ACC_FIRST = ['SN', 'T1', 'T2', 'FT', 'HH', 'RD', 'CR', 'BD', 'HF']  # who gets a chord's accent when only the chord is known


def canon(c):
    """notes with the accents per chord, not per note: MuseScore keeps an accent on the whole chord (one voice, one time)"""
    out, acc = set(), set()
    for s, k, v in c:
        if v in UNACC: acc.add((s, KIT[k][4])); v = UNACC[v]
        out.add((s, k, v))
    return frozenset(out) | frozenset(('ACC', s, vo) for s, vo in acc)


def fix_acc(c, old=frozenset()):
    """which note of an accented chord carries the accent: as before where the chord was there before, else by ACC_FIRST"""
    ch = {}
    for s, k, v in c: ch.setdefault((s, KIT[k][4]), []).append((k, v))
    oc = {}
    for s, k, v in old: oc.setdefault((s, KIT[k][4]), []).append((k, v))
    out = set(c)
    for key, hs in ch.items():
        n = sum(v in UNACC for _, v in hs)
        if not n or n == len(hs) or len(hs) < 2: continue
        base = sorted((k, UNACC.get(v, v)) for k, v in hs)
        prev = oc.get(key)
        if prev and sorted((k, UNACC.get(v, v)) for k, v in prev) == base and any(v in UNACC for _, v in prev): want = dict(prev)
        else:
            top = min((k for k, v in hs if (UNACC.get(v, v)) in ACC), key=ACC_FIRST.index, default=None)
            want = {k: (ACC[UNACC.get(v, v)] if k == top and n == 1 else v) for k, v in hs}
            if n > 1: continue
        for k, v in hs: out.discard((key[0], k, v)); out.add((key[0], k, want[k]))
    return frozenset(out)


def sig(u, last=False):
    on = {s for s, _, _ in u['c']}
    em = {k: v for k, v in u['em'].items() if not (last and k == 'end' and v == 'end')}
    return (canon(u['c']), tuple(ch if i in on else ' ' for i, ch in enumerate(u['stick'])), tuple(sorted(u['sm'].items())), tuple(sorted(em.items())))


# ---------------------------------------------------------------- export
def note_xml(vo, L, typ, dots, tm, tup, k, v, chord, tie, lyric):
    p_, ds, oc, head, _ = KIT[k]
    if k == 'HH' and v in (4, 11): p_ = OPEN_HH if v == 4 else HALF_HH
    if v == 10: ds, oc, head = 'B', 4, 'slash'
    if k == 'HH' and v == 11: head = 'diamond'  # half-open, as the app draws it (MuseScore keeps the head, not the sign)
    if k == 'RD' and v == 12: p_, head = BELL, 'diamond'
    if k == 'SN' and v == 13: p_, head = XSTICK, 'x'
    heads = f'<notehead parentheses="yes">{head or "normal"}</notehead>' if v == 3 else f'<notehead>{head}</notehead>' if head else ''
    ties = ''.join(f'<tie type="{t}"/>' for t in tie)
    nots = ''.join(f'<tied type="{t}"/>' for t in tie)
    if tup: nots += f'<tuplet type="{tup}" bracket="yes"/>'
    if v in (2, 7, 8): nots += '<articulations><accent/></articulations>'
    if k == 'HH' and v == 4: nots += '<technical><open-string placement="above"/></technical>'
    if k == 'HH' and v == 11: nots += '<technical><half-muted placement="above"/></technical>'
    tmx = f'<time-modification><actual-notes>{tm[0]}</actual-notes><normal-notes>{tm[1]}</normal-notes></time-modification>' if tm else ''
    lyr = f'<lyric number="1"><syllabic>single</syllabic><text>{lyric}</text></lyric>' if lyric else ''
    return ('<note>' + ('<chord/>' if chord else '') + f'<unpitched><display-step>{ds}</display-step><display-octave>{oc}</display-octave></unpitched>'
            f'<duration>{int(L * DIV)}</duration>{ties}<instrument id="P1-I{p_}"/><voice>{vo}</voice><type>{typ}</type>' + '<dot/>' * dots +
            f'{tmx}<stem>{"up" if vo == 1 else "down"}</stem>{heads}' + '<!--B-->' + (f'<notations>{nots}</notations>' if nots else '') + f'{lyr}</note>')


def rest_xml(vo, L, typ, dots, tm=None, tup=None):
    return (f'<note><rest/><duration>{int(L * DIV)}</duration><voice>{vo}</voice><type>{typ}</type>' + '<dot/>' * dots +
            (f'<time-modification><actual-notes>{tm[0]}</actual-notes><normal-notes>{tm[1]}</normal-notes></time-modification>' if tm else '') +
            (f'<notations><tuplet type="{tup}" bracket="yes"/></notations>' if tup else '') + '</note>')


def write_voice(o, vo, on, chord, G):
    """notes and rests of one voice in one bar; on: {quarter position: hits}; chord(p, L, typ, dots, tm, tup) writes one"""
    def binary(a, z, ps):
        def rests(x, y):
            while x < y:
                L, t, d = next(r for r in BIN if r[0] <= y - x)
                o.append(rest_xml(vo, L, t, d)); x += L
        pos = a
        for j, p in enumerate(ps):
            rests(pos, p)
            L, t, d = next(r for r in BIN if r[0] <= (ps[j + 1] if j + 1 < len(ps) else z) - p)
            chord(p, L, t, d, None, None); pos = p + L
        rests(pos, z)

    def tuplet(a, z, n, typ, tm):
        slot = (z - a) / n
        for k in range(n):
            p = a + k * slot; tup = 'start' if k == 0 else 'stop' if k == n - 1 else None
            if p in on: chord(p, slot, typ, 0, tm, tup)
            else: o.append(rest_xml(vo, slot, typ, 0, tm, tup))

    def group(a, z, g):
        ps = sorted(p for p in on if a <= p < z)
        if not ps: binary(a, z, ps)
        elif G['tup'] and g == 1: tuplet(a, z, G['sub'], 'eighth' if G['sub'] == 3 else '16th', (G['sub'], 2 if G['sub'] == 3 else 4))
        elif all(((p - a) * 8).denominator == 1 for p in ps): binary(a, z, ps)
        elif g == 1 and all(((p - a) * 3).denominator == 1 for p in ps): tuplet(a, z, 3, 'eighth', (3, 2))
        elif g == 1 and all(((p - a) * 6).denominator == 1 for p in ps): tuplet(a, z, 6, '16th', (6, 4))
        else:
            for h0 in (a, a + g / 2):  # half a beat at a time: straight 32nds or a 16th triplet
                p2 = sorted(p for p in ps if h0 <= p < h0 + g / 2)
                if all(((p - h0) * 8).denominator == 1 for p in p2): binary(h0, h0 + g / 2, p2)
                elif all(((p - h0) * 6).denominator == 1 for p in p2): tuplet(h0, h0 + g / 2, 3, '16th', (3, 2))
                else: raise Bad(f'{[str(p) for p in p2]} vuruştaki notalar yazılamıyor')

    a = F(0)
    for g in G['groups']:
        o0 = len(o)
        group(a, a + g, g)
        if G.get('grp'):  # aksak: beam each group (2, 2, 3) as the app does, not as MuseScore's default for the meter
            ix = [i for i in range(o0, len(o)) if '<!--B-->' in o[i] and '<chord/>' not in o[i] and re.search(r'<type>(eighth|16th|32nd)</type>', o[i])]
            for n, i in enumerate(ix if len(ix) > 1 else []):
                b = f'<beam number="1">{"begin" if n == 0 else "end" if n == len(ix) - 1 else "continue"}</beam>'
                k = i
                while True:  # the note and the rest of its chord
                    o[k] = o[k].replace('<!--B-->', b); k += 1
                    if k >= len(o) or '<chord/>' not in o[k]: break
        a += g


def export(ex):
    S = slots(ex)
    if not S: raise Bad(f"{ex['id']}: nota yok")
    U = [units(s) for s in S]
    used = sorted({KIT[k][0] for us in U for u in us for _, k, _ in u['c']} |
                  ({OPEN_HH} if any(k == 'HH' and v == 4 for us in U for u in us for _, k, v in u['c']) else set()) |
                  ({HALF_HH} if any(k == 'HH' and v == 11 for us in U for u in us for _, k, v in u['c']) else set()) |
                  ({BELL} if any(k == 'RD' and v == 12 for us in U for u in us for _, k, v in u['c']) else set()) |
                  ({XSTICK} if any(k == 'SN' and v == 13 for us in U for u in us for _, k, v in u['c']) else set()))
    o = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
         '<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">',
         '<score-partwise version="4.0">', f'<work><work-title>{escape(tx(ex.get("title")))}</work-title></work>',
         '<identification>' + (f'<creator type="composer">{escape(ex["artist"])}</creator>' if ex.get('artist') else '') +
         f'<encoding><software>Drum Lab</software></encoding><miscellaneous><miscellaneous-field name="drumlab-id">{escape(ex["id"])}</miscellaneous-field></miscellaneous></identification>',
         '<part-list><score-part id="P1"><part-name>Drumset</part-name>']
    o += [f'<score-instrument id="P1-I{p}"><instrument-name>{NAMES[p]}</instrument-name></score-instrument>' for p in used]
    o += [f'<midi-instrument id="P1-I{p}"><midi-channel>10</midi-channel><midi-unpitched>{p + 1}</midi-unpitched></midi-instrument>' for p in used]
    o.append('</score-part></part-list><part id="P1">')
    mno, prev_ts, mode = 0, None, 0
    total = sum(len(us) for us in U)
    for si, (s, us) in enumerate(zip(S, U)):
        G = s['G']; res = G['res']; barD = int(G['barQ'] * DIV)
        ties = set()  # (unit, step, drum) a tie starts from
        for ui, u in enumerate(us):
            for st_, k, v in u['c']:
                if v != 9: continue
                for uj in range(ui, -1, -1):
                    prev = [x for x, kk, vv in us[uj]['c'] if kk == k and vv and (uj < ui or x < st_)]
                    if prev: ties.add((uj, max(prev), k)); break
        for ui, u in enumerate(us):
            mno += 1; last = mno == total
            o.append(f'<measure number="{mno}">')
            if ui == 0 and si > 0: o.append('<print new-system="yes"/>')
            attrs = []
            if mno == 1: attrs.append(f'<divisions>{DIV}</divisions><key><fifths>0</fifths></key>')
            if G['ts'] != prev_ts:  # aksak: 2+2+3, so MuseScore beams the groups as the app does
                beats = '+'.join(str(int(g * 2)) for g in G['groups']) if G.get('grp') else G['TN']
                attrs.append(f'<time><beats>{beats}</beats><beat-type>{G["TD"]}</beat-type></time>')
            if mno == 1: attrs.append('<clef><sign>percussion</sign><line>2</line></clef>')
            ms = []
            if u['mode'] != mode:
                if mode: ms.append('<measure-repeat type="stop"/>')
                if u['mode']: ms.append(f'<measure-repeat type="start" slashes="1">{u["mode"]}</measure-repeat>')
                mode = u['mode']
            if ms: attrs.append('<measure-style>' + ''.join(ms) + '</measure-style>')
            if attrs: o.append('<attributes>' + ''.join(attrs) + '</attributes>')
            prev_ts = G['ts']
            sm, em = u['sm'], u['em']
            if sm.get('beg') == 'repeat' or 'volta' in sm:
                o.append('<barline location="left">' + ('<bar-style>heavy-light</bar-style>' if sm.get('beg') == 'repeat' else '') +
                         (f'<ending number="{sm["volta"]}" type="start">{sm["volta"]}.</ending>' if 'volta' in sm else '') +
                         ('<repeat direction="forward"/>' if sm.get('beg') == 'repeat' else '') + '</barline>')
            d = lambda inner, place='above', sound='': o.append(f'<direction placement="{place}"><direction-type>{inner}</direction-type>{sound}</direction>')
            if mno == 1 and (ex.get('songBpm') or ex.get('bpm')):
                bpm = ex.get('songBpm') or ex.get('bpm')
                d(f'<metronome><beat-unit>quarter</beat-unit><per-minute>{bpm}</per-minute></metronome>', sound=f'<sound tempo="{bpm}"/>')
            if ui == 0 and s['label']: d(f'<rehearsal>{escape(s["label"])}</rehearsal>')
            if sm.get('sec'): d(f'<rehearsal>{escape(sm["sec"])}</rehearsal>')
            for r in sm.get('rep', ()): d(f'<{r}/>', sound=f'<sound {r}="{r}"/>')
            if sm.get('dyn'): d(f'<dynamics><{sm["dyn"]}/></dynamics>', 'below')
            if sm.get('silent'): d(f'<words font-weight="bold">{SILENT}</words>')
            if not u['c'] or u['mode']:  # a % bar is written as a rest: MuseScore 4 then shows the % sign alone
                o.append(f'<note><rest measure="yes"/><duration>{barD}</duration><voice>1</voice></note>')
            else:
                on1 = {st_ * G['stepQ'] for st_, k, _ in u['c'] if KIT[k][4] == 1}
                for vo in (1, 2):
                    if vo == 2: o.append(f'<backup><duration>{barD}</duration></backup>')
                    on = {}
                    for st_, k, v in sorted(u['c'], key=lambda h: (h[0], INS.index(h[1]))):
                        if KIT[k][4] == vo: on.setdefault(st_ * G['stepQ'], []).append((st_, k, v))
                    if not on:
                        o.append(f'<forward><duration>{barD}</duration><voice>{vo}</voice></forward>'); continue

                    def chord(p, L, typ, dots, tm, tup, on=on, vo=vo, ui=ui, u=u, on1=on1):
                        hs = on[p]
                        for st_, k, v in hs:  # grace notes first: one for a flam, two for a drag
                            g = 1 if v in (5, 8) else 2 if v in (6, 7) else 0
                            _, ds, oc, head, _ = KIT[k]
                            for _ in range(g):
                                o.append('<note><grace' + (' slash="yes"' if g == 1 else '') + f'/><unpitched><display-step>{ds}</display-step><display-octave>{oc}</display-octave></unpitched>'
                                         f'<instrument id="P1-I{KIT[k][0]}"/><voice>{vo}</voice><type>{"eighth" if g == 1 else "16th"}</type><stem>{"up" if vo == 1 else "down"}</stem>' +
                                         (f'<notehead>{head}</notehead>' if head else '') + '</note>')
                        ch = u['stick'][hs[0][0]].strip()
                        for c, (st_, k, v) in enumerate(hs):
                            tie = (['stop'] if v == 9 else []) + (['start'] if (ui, st_, k) in ties else [])
                            lyr = ch if c == 0 and ch and (vo == 1 or p not in on1) else ''
                            o.append(note_xml(vo, L, typ, dots, tm, tup if c == 0 else None, k, v, c > 0, tie, lyr))
                    write_voice(o, vo, on, chord, G)
            if em.get('txt') or em.get('rep'):
                # marks at the end of a bar go on its last note: at the bar line itself MuseScore 4 loses them in .mscz
                back = barD - int(max([st_ * G['stepQ'] for st_, _, _ in u['c']], default=0) * DIV)
                if back: o.append(f'<backup><duration>{back}</duration></backup>')
                if em.get('txt'): d(f'<words>{escape(em["txt"])}</words>')
                for r in em.get('rep', ()): d(f'<words>{JUMP[r][0]}</words>', sound=f'<sound {JUMP[r][1]}/>')
                if back: o.append(f'<forward><duration>{back}</duration></forward>')
            right = ''
            if em.get('end') == 'repeat': right += '<bar-style>light-heavy</bar-style>'
            elif em.get('end') == 'double': right += '<bar-style>light-light</bar-style>'
            elif em.get('end') == 'end' or last: right += '<bar-style>light-heavy</bar-style>'
            if em.get('volta'): right += f'<ending number="{volta_no(us, ui)}" type="{"stop" if em.get("end") == "repeat" else "discontinue"}"/>'
            if em.get('end') == 'repeat': right += '<repeat direction="backward"/>'
            if right: o.append(f'<barline location="right">{right}</barline>')
            o.append('</measure>')
    o.append('</part></score-partwise>')
    return '\n'.join(o).replace('<!--B-->', '')


def volta_no(us, ui):
    for j in range(ui, -1, -1):
        if 'volta' in us[j]['sm']: return us[j]['sm']['volta']
    return 1


# ---------------------------------------------------------------- read a file
def load_xml(path):
    path = Path(path)
    if path.suffix.lower() == '.mxl':
        z = zipfile.ZipFile(path)
        try: name = ET.fromstring(z.read('META-INF/container.xml')).find('.//rootfile').get('full-path')
        except KeyError: name = next(n for n in z.namelist() if n.endswith('.xml') and not n.startswith('META-INF'))
        return ET.fromstring(z.read(name))
    if path.suffix.lower() in ('.mscz', '.mscx'):  # MuseScore's own file: MuseScore 4 turns it into MusicXML
        out = Path(tempfile.mkdtemp()) / (path.stem + '.musicxml')
        subprocess.run([mscore4(), '-o', str(out), str(path)], capture_output=True, timeout=300)
        if not out.exists(): raise Bad(f'MuseScore 4 {path.name} dosyasını açamadı')
        return ET.parse(out).getroot()
    return ET.parse(path).getroot()


def read(path):
    """the file as measures: {c: {(quarter, drum, value)}, stick: {quarter: R/L/B}, reh: [texts], sm, em, mode, ts}"""
    root = load_xml(path)
    if root.tag == 'score-timewise': raise Bad('timewise MusicXML desteklenmiyor')
    inst = {}
    for mi in root.iter('midi-instrument'):
        u = mi.find('midi-unpitched')
        if u is not None: inst[mi.get('id')] = int(u.text) - 1
    parts = root.findall('part')
    if len(parts) != 1: raise Bad(f'dosyada {len(parts)} çalgı var; sadece davul olmalı')
    out, warn = [], []
    div, ts, mode, open_end = DIV, '4/4', 0, False
    for m in parts[0].findall('measure'):
        mn = len(out) + 1
        x = dict(c={}, stick={}, reh=[], sm={}, em={}, mode=0, ts=ts, n=mn)
        for at in m.findall('attributes'):
            if at.find('divisions') is not None: div = int(at.find('divisions').text)
            t = at.find('time')
            if t is not None and t.find('beats') is not None:
                ts = f"{sum(int(b) for b in t.find('beats').text.split('+'))}/{int(t.find('beat-type').text)}"; x['ts'] = ts
            for r in at.findall('measure-style/measure-repeat'):
                mode = int((r.text or '1').strip() or 1) if r.get('type') == 'start' else 0
        x['mode'] = mode
        cursor, prev_on, pend = F(0), F(0), {}
        reps = set()
        for el in m:
            if el.tag == 'backup': cursor -= F(int(el.find('duration').text), div)
            elif el.tag == 'forward': cursor += F(int(el.find('duration').text), div)
            elif el.tag == 'barline':
                loc, rp, en, style = el.get('location', 'right'), el.find('repeat'), el.find('ending'), el.findtext('bar-style')
                if rp is not None and rp.get('direction') == 'forward': x['sm']['beg'] = 'repeat'
                if rp is not None and rp.get('direction') == 'backward': x['em']['end'] = 'repeat'
                elif loc == 'right' and style == 'light-light': x['em']['end'] = 'double'
                elif loc == 'right' and style == 'light-heavy': x['em']['end'] = 'end'
                if en is not None and en.get('type') == 'start':
                    nums = re.findall(r'\d+', en.get('number') or '1'); x['sm']['volta'] = int(nums[0]) if nums else 1
                if en is not None and en.get('type') in ('stop', 'discontinue'): x['em']['volta'] = True
            elif el.tag == 'direction':
                if el.find('direction-type/metronome') is not None: continue
                snd = el.find('sound')
                for dt in el.findall('direction-type'):
                    r = dt.find('rehearsal')
                    if r is not None and (r.text or '').strip(): x['reh'].append(r.text.strip())
                    if dt.find('segno') is not None: reps.add('segno')
                    if dt.find('coda') is not None: reps.add('coda')
                    dy = dt.find('dynamics')
                    if dy is not None and len(dy): x['sm']['dyn'] = dy[0].tag if dy[0].tag != 'other-dynamics' else (dy[0].text or '')
                    w = dt.find('words')
                    if w is not None and (w.text or '').strip():
                        t = w.text.strip(); key = re.sub(r'[\s.]', '', t.lower())
                        if t.lower() == SILENT.lower(): x['sm']['silent'] = True
                        elif key in WORDS: reps.add(WORDS[key])
                        elif key in ('\ue047', '\U0001d10b'): reps.add('segno')  # MuseScore 4 writes the signs as SMuFL glyphs
                        elif key in ('\ue048', '\ue049', '\U0001d10c'): reps.add('coda')
                        elif snd is not None and snd.get('dalsegno'): reps.add('dsfine' if 'fine' in key else 'dscoda')
                        elif snd is not None and snd.get('dacapo'): reps.add('dcfine' if 'fine' in key else 'dccoda')
                        elif snd is not None and snd.get('tocoda'): reps.add('tocoda')
                        elif snd is not None and snd.get('fine'): reps.add('fine')
                        elif 'txt' in x['em']: warn.append(f'{mn}. ölçü: ikinci yazı "{t}" alınmadı')
                        else: x['em']['txt'] = t
            elif el.tag == 'note':
                chord, grace, rest = el.find('chord') is not None, el.find('grace') is not None, el.find('rest') is not None
                dur = F(int(el.findtext('duration') or 0), div)
                on = prev_on if chord else cursor
                if not chord and not grace:
                    cursor += dur; prev_on = on
                if rest: continue
                un, ins = el.find('unpitched'), el.find('instrument')
                pitch = inst.get(ins.get('id')) if ins is not None else None
                k = PITCH.get(pitch) if pitch is not None else None
                if k is None and un is not None: k = POS.get((un.findtext('display-step'), int(un.findtext('display-octave') or 0)))
                if k is None:
                    warn.append(f'{mn}. ölçü: tanınmayan davul ({pitch or (un.findtext("display-step") if un is not None else "?")}), alınmadı'); continue
                if grace:
                    pend[k] = pend.get(k, 0) + 1; continue
                nh = el.find('notehead')
                acc = el.find('notations/articulations/accent') is not None or el.find('notations/articulations/strong-accent') is not None
                v = 1
                if nh is not None and nh.get('parentheses') == 'yes': v = 3
                if nh is not None and (nh.text or '') == 'slash': v = 10
                tech = el.find('notations/technical')
                if k == 'HH' and pitch == HALF_HH: v = 11
                elif k == 'HH' and (pitch == OPEN_HH or (tech is not None and (tech.find('open-string') is not None or tech.find('open') is not None))):
                    v = 11 if tech is not None and tech.find('half-muted') is not None else 4
                if k == 'HH' and pitch is None and nh is not None and (nh.text or '') == 'diamond': v = 11
                head = (nh.text or '') if nh is not None else ''
                if k == 'RD' and (pitch == BELL or (pitch is None and head == 'diamond')): v = 12
                if k == 'SN' and (pitch == XSTICK or (pitch is None and head in ('x', 'cross'))): v = 13
                g = pend.pop(k, 0)
                if g == 1: v = 8 if acc else 5
                elif g >= 2: v = 7 if acc else 6
                elif acc and v == 1: v = 2
                if any(t.get('type') == 'stop' for t in el.findall('tie')) or any(t.get('type') == 'stop' for t in el.findall('notations/tied')): v = 9
                x['c'][(on, k)] = max(v, x['c'].get((on, k), 0)) if v != 9 else 9
                ly = el.find('lyric/text')
                if ly is not None and (ly.text or '').strip().upper() in ('R', 'L', 'B'): x['stick'][on] = ly.text.strip().upper()
        if reps & set(START_REP): x['sm']['rep'] = tuple(sorted(reps & set(START_REP)))
        if reps & set(END_REP): x['em']['rep'] = tuple(sorted(reps & set(END_REP)))
        if 'volta' not in x['sm'] and open_end and 'volta' not in x['em']: x['sm']['vmid'] = True
        if 'volta' in x['sm']: open_end = True
        if 'volta' in x['em']: open_end = False
        out.append(x)
    # MuseScore 4 writes a % bar out with the marks of the bar it repeats (section name, segno...): those are not this bar's
    orig = [(list(x['reh']), dict(x['sm']), dict(x['em'])) for x in out]
    for i, x in enumerate(out):
        md = x['mode']
        if md and i >= md:
            reh0, sm0, em0 = orig[i - md]
            if x['reh'] == reh0: x['reh'] = []
            for key in ('sec', 'dyn', 'rep', 'silent'):
                if key in x['sm'] and x['sm'][key] == sm0.get(key): del x['sm'][key]
            for key in ('txt', 'rep'):
                if key in x['em'] and x['em'][key] == em0.get(key): del x['em'][key]
    if out and out[-1]['em'].get('end') == 'end': out[-1]['final'] = True
    title = root.findtext('work/work-title') or root.findtext('movement-title') or ''
    did = next((f.text for f in root.iter('miscellaneous-field') if f.get('name') == 'drumlab-id'), None)
    return out, warn, title, did


def split(ms, S):
    """the file's measures cut into our lines by their rehearsal marks"""
    starts, j = [0], 0
    for s in S[1:]:
        j = next((i for i in range(j + 1, len(ms)) if s['label'] in ms[i]['reh']), None)
        if j is None: raise Bad(f'"{s["label"]}" bölüm işareti bulunamadı (bölüm adları olduğu gibi kalmalı)')
        starts.append(j)
    out = []
    for si, s in enumerate(S):
        chunk = [dict(m, reh=list(m['reh'])) for m in ms[starts[si]:starts[si + 1] if si + 1 < len(S) else len(ms)]]
        if s['label'] and chunk and s['label'] in chunk[0]['reh']: chunk[0]['reh'].remove(s['label'])
        out.append(chunk)
    return out


def file_units(chunk, G, warn, prev_c=None):
    res, stepQ, out = G['res'], G['stepQ'], []
    for x in chunk:
        if x['ts'] != G['ts']: raise Bad(f"{x['n']}. ölçü: ölçü sayısı {x['ts']}, bu bölümde {G['ts']} olmalı")
        c, stick = set(), [' '] * res
        for (on, k), v in x['c'].items():
            i = on / stepQ
            if i.denominator != 1 or not 0 <= i < res:
                raise Bad(f"{x['n']}. ölçü: {k} notası ({float(on) + 1:.3g}. vuruş) bu bölümün ızgarasına oturmuyor")
            c.add((int(i), k, v))
        for on, ch in x['stick'].items():
            i = on / stepQ
            if i.denominator == 1 and 0 <= i < res: stick[int(i)] = ch
        sm, em = dict(x['sm']), dict(x['em'])
        if x['reh']:
            sm['sec'] = x['reh'][0]
            if len(x['reh']) > 1: warn.append(f"{x['n']}. ölçü: fazla bölüm işareti {x['reh'][1:]} alınmadı")
        c = frozenset(c)
        if not c and x['mode'] and out: c = out[-x['mode']]['c'] if len(out) >= x['mode'] else frozenset()  # a % bar written as a rest
        out.append(dict(c=c, stick=tuple(stick), sm=sm, em=em, mode=x['mode'], n_file=x['n'], final=x.get('final')))
    return out


# ---------------------------------------------------------------- merge a line
def bar_from(us, G):
    """a new bar (or {mr: n}) from file units"""
    u0, u1 = us[0], us[-1]
    b = {}
    if len(us) > 1 or not u0['c']:
        if len(us) > 1: b['mr'] = len(us)
    else:
        for k in INS:
            row = ['-'] * G['res']
            for s, kk, v in u0['c']:
                if kk == k: row[s] = CH[v]
            if any(ch != '-' for ch in row): b[k] = ''.join(row).rstrip('-').ljust(len(''.join(row).rstrip('-')))
            if k in b: b[k] = ''.join(row)
    sm, em = u0['sm'], u1['em']
    for key in ('sec', 'beg', 'dyn'):
        if sm.get(key): b[key] = sm[key]
    if sm.get('silent'): b['silent'] = True
    rs = list(sm.get('rep', ())) + list(em.get('rep', ()))
    if rs: b['rep'] = rs[0] if len(rs) == 1 else rs
    if em.get('txt'): b['txt'] = em['txt']
    if em.get('end') and not u1.get('final'): b['end'] = em['end']
    if 'volta' in sm: b['volta'] = [sm['volta'], 'both' if em.get('volta') else 'begin']
    elif sm.get('vmid'): b['volta'] = [0, 'mid']
    elif em.get('volta'): b['volta'] = [0, 'end']
    return b


def merge(slot, new, last_slot):
    """the line rebuilt from the file's units: bars that did not change are kept as they are. -> (line, changed, notes)"""
    l, G = slot['line'], slot['G']
    res, bars = G['res'], l['bars']
    old = units(slot)
    A = [sig(u, last_slot and i == len(old) - 1) for i, u in enumerate(old)]
    B = [sig(u, last_slot and i == len(new) - 1) for i, u in enumerate(new)]
    if A == B: return l, [], []
    match, pair, gone = {}, {}, 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1): match[j1 + k] = i1 + k
        if tag == 'replace':
            for k in range(min(i2 - i1, j2 - j1)): pair[j1 + k] = i1 + k
    new = [dict(u, c=fix_acc(u['c'], old[pair[j]]['c'] if j in pair else frozenset())) for j, u in enumerate(new)]
    keep_at = {}  # new unit index -> old bar index, where a whole old bar is matched in order
    for j in range(len(new)):
        i = match.get(j)
        if i is not None and old[i]['k'] == 0 and all(match.get(j + k) == i + k for k in range(old[i]['n'])): keep_at[j] = old[i]['bi']
    nb, nst, src, changed, j = [], [], [], [], 0
    while j < len(new):
        if j in keep_at:
            bi = keep_at[j]; n = old_n = old[next(i for i in range(len(old)) if old[i]['bi'] == bi)]['n']
            nb.append(bars[bi]); nst.append(''.join(stick_of(l.get('st'), bi, res))); src.append(bi); j += n; continue
        g = [new[j]]
        if not new[j]['c'] and not new[j]['mode'] and not any(ch.strip() for ch in new[j]['stick']):
            while (j + len(g) < len(new) and not g[-1]['em'] and j + len(g) not in keep_at and not new[j + len(g)]['c'] and not new[j + len(g)]['sm']
                   and not new[j + len(g)]['mode']):
                g.append(new[j + len(g)])
        b = bar_from(g, G)
        if g[0]['mode'] == 1 and nb and not b.get('mr') and canon(resolve(nb + [{}], res)[-1]) == canon(g[0]['c']):
            b = {k: v for k, v in b.items() if k not in INS}; b['sim'] = True
        on = {s for s, _, _ in g[0]['c']}
        nb.append(b); nst.append(''.join(ch if i in on else ' ' for i, ch in enumerate(g[0]['stick']))); src.append(None)
        changed.append(g[0]['n_file']); j += len(g)
    # a kept % bar must still repeat what it repeated (the bar before it may have changed)
    want = [None] * len(nb)
    k = 0
    for bi in range(len(nb)):
        want[bi] = new[k]['c']; k += max(1, round(nb[bi]['mr'])) if nb[bi].get('mr') else 1
    for bi in range(len(nb)):
        got = resolve(nb, res)
        if src[bi] is not None and canon(got[bi]) != canon(want[bi]):
            b = {kk: vv for kk, vv in nb[bi].items() if kk not in INS and kk not in ('sim', 'sim2')}
            for kk in INS:
                row = ['-'] * res
                for s, k2, v in want[bi]:
                    if k2 == kk: row[s] = CH[v]
                if any(ch != '-' for ch in row): b[kk] = ''.join(row)
            nb[bi] = b  # written out (a consequence of another change, not reported)
    gone = len(old) - len(new)
    notes = [f'{gone} ölçü silindi'] if gone > 0 else [f'{-gone} ölçü eklendi'] if gone < 0 else []
    line = dict(l)
    line['bars'] = nb
    st = ''.join(nst).rstrip()
    if st: line['st'] = st
    else: line.pop('st', None)
    if l.get('road'):
        omap = {s: i for i, s in enumerate(src) if s is not None}
        if not all(i in omap for i in l['road']): raise Bad(f'"{slot["label"] or "satır"}": çalma sırasındaki (road) bir ölçü silinmiş; road elle güncellenmeli')
        line['road'] = [omap[i] for i in l['road']]
        extra = [i + 1 for i, s in enumerate(src) if s is None and i not in line['road']]
        if extra: notes.append(f'yeni ölçüler {extra} çalma sırasında yok')
    return line, changed, notes


def played(l):
    n = lambda b: max(1, round(b['mr'])) if b.get('mr') else 1
    return sum(n(l['bars'][i]) for i in l['road']) if l.get('road') else sum(n(b) for b in l['bars'])


def apply_file(ex, path, force=False):
    """-> (new exercise, report lines, changed?)"""
    ms, warn, _, _ = read(path)
    S = slots(ex)
    chunks = split(ms, S)
    ex2 = json.loads(json.dumps(ex))
    S2 = slots(ex2)
    rep, any_change, prev = [], False, None
    for si, (s, s2, chunk) in enumerate(zip(S, S2, chunks)):
        us = file_units(chunk, s['G'], warn)
        line, changed, notes = merge(s, us, si == len(S) - 1)
        if line is not s['line']:
            if played(line) != played(s['line']) and (ex.get('yt') or ex.get('song')) and not force:
                raise Bad(f'"{s["label"] or ex["id"]}": ölçü sayısı {played(s["line"])} → {played(line)}; şarkının ses haritası (yt.map) '
                          'yeniden ölçülmeden yazılmaz (--force)')
            s2['line'].clear(); s2['line'].update(line); any_change = True
            rep.append(f'{s["label"] or "nota"}: ' + (f'{len(changed)} ölçü değişti (dosyada {", ".join(map(str, changed[:12]))}{"…" if len(changed) > 12 else ""})'
                       if changed else 'ölçü değişmedi') + (f'; {"; ".join(notes)}' if notes else '') + f'; {played(s["line"])} → {played(line)} ölçü')
    return ex2, rep + [f'uyarı: {w}' for w in warn], any_change


def mscore4():
    ms = os.environ.get('DL_MSCORE4') or '/tmp/ms4/mscore4'
    if not Path(ms).exists(): raise Bad('MuseScore 4 yok (/tmp/ms4/mscore4: kurulumu docs/notes.md\'de)')
    return ms


def to_mscz(pairs):
    """[(exercise, path.mscz)]: MuseScore's own files, made by MuseScore 4 with our style (section names on the left)"""
    tmp = Path(tempfile.mkdtemp()); job = []
    for ex, out in pairs:
        f = tmp / f"{ex['id']}.musicxml"; f.write_text(export(ex), encoding='utf-8')
        Path(out).parent.mkdir(parents=True, exist_ok=True); job.append({'in': str(f), 'out': str(out)})
    (tmp / 'job.json').write_text(json.dumps(job, ensure_ascii=False))
    subprocess.run([mscore4(), '-S', str(ROOT / 'scripts' / 'musescore.mss'), '-j', str(tmp / 'job.json')], capture_output=True, timeout=1800)
    missing = [j['out'] for j in job if not Path(j['out']).exists()]
    if missing: raise Bad(f'MuseScore 4 şunları yazamadı: {missing[:5]}')


def save(d):
    json.dump(d, open(FILE, 'w'), ensure_ascii=False, indent=1)


def find_ex(E, path, want=None):
    if want: return E[want]
    _, _, title, did = read(path)
    if did in E: return E[did]
    m = Path(path).stem
    if m in E: return E[m]
    if m.split(' ')[0] in E: return E[m.split(' ')[0]]  # exercise files are named "<id> <title>"
    hit = [e for e in E.values() if title and title.strip().lower() == tx(e.get('title')).strip().lower() and (e.get('lines') or e.get('variants'))]
    if len(hit) > 1:  # the same song as a full song and a kid song: the one whose section names are all in the file
        ms = read(path)[0]; reh = {r for m in ms for r in m['reh']}
        hit = [e for e in hit if all(not s['label'] or s['label'] in reh for s in slots(e))]
    if len(hit) == 1: return hit[0]
    raise Bad(f'hangi egzersiz olduğu bulunamadı ("{title}"): --id ile ver')


def check(ids, via_musescore=False):
    d = json.load(open(FILE)); E = {e['id']: e for e in d['exercises']}
    tmp = Path('/tmp/dl-ms'); tmp.mkdir(exist_ok=True)
    bad = 0
    for i in ids:
        try:
            f = tmp / f'{i}.musicxml'; f.write_text(export(E[i]), encoding='utf-8')
            if via_musescore:
                g = tmp / f'{i}.ms.musicxml'; g.unlink(missing_ok=True)
                subprocess.run(['mscore3', '-o', str(g), str(f)], env={'QT_QPA_PLATFORM': 'offscreen', 'PATH': '/usr/bin:/bin', 'HOME': '/tmp'},
                               capture_output=True, timeout=300)
                if not g.exists(): raise Bad('MuseScore kaydedemedi')
                f = g
            ex2, rep, changed = apply_file(E[i], f, force=True)
            if changed or rep: bad += 1; print(f'{i}: FARK ' + ' | '.join(rep))
        except Bad as e:
            bad += 1; print(f'{i}: HATA {e}')
    print(f'{len(ids) - bad}/{len(ids)} aynı')
    return bad


def main(a):
    cmd = a[0] if a else ''
    flags = {x for x in a if x.startswith('--')}
    val = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    args = [x for j, x in enumerate(a[1:], 1) if not x.startswith('--') and a[j - 1] not in ('--out', '--id')]
    d = json.load(open(FILE)); E = {e['id']: e for e in d['exercises']}
    if cmd == 'export':
        out = Path(val('--out') or 'musescore'); out.mkdir(parents=True, exist_ok=True)
        if '--mscz' in flags: to_mscz([(E[i], out / f'{i}.mscz') for i in args]); print(f'{len(args)} .mscz yazıldı', out)
        else:
            for i in args: (out / f'{i}.musicxml').write_text(export(E[i]), encoding='utf-8'); print('yazıldı', out / f'{i}.musicxml')
    elif cmd == 'import':
        path = Path(args[0]); ex = find_ex(E, path, val('--id'))
        ex2, rep, changed = apply_file(ex, path, '--force' in flags)
        print(f'{ex["id"]}: ' + ('değişiklik yok' if not changed else '') + ('\n  ' + '\n  '.join(rep) if rep else ''))
        if '--write' in flags:
            NOTA.mkdir(exist_ok=True)
            root = load_xml(path)
            ET.ElementTree(root).write(NOTA / f'{ex["id"]}.musicxml', encoding='UTF-8', xml_declaration=True)
            if changed:
                d['exercises'] = [ex2 if e['id'] == ex['id'] else e for e in d['exercises']]; save(d); print('exercises.json yazıldı')
            print('saklandı', NOTA / f'{ex["id"]}.musicxml')
    elif cmd == 'apply':
        n = 0
        for f in sorted(NOTA.glob('*.musicxml')):
            ex2, rep, changed = apply_file(E[f.stem], f, '--force' in flags)
            if changed:
                d['exercises'] = [ex2 if e['id'] == f.stem else e for e in d['exercises']]; E[f.stem] = ex2; n += 1
                print(f'{f.stem}: ' + ' | '.join(rep))
        if n: save(d)
        print(f'MuseScore notaları: {len(list(NOTA.glob("*.musicxml")))} dosya, {n} egzersiz güncellendi')
    elif cmd == 'check':
        ids = args or [e['id'] for e in d['exercises'] if e.get('lines') or e.get('variants')]
        return 1 if check(ids, '--musescore' in flags) else 0
    else:
        print(__doc__)
    return 0


if __name__ == '__main__':
    try: sys.exit(main(sys.argv[1:]))
    except Bad as e: print('HATA:', e); sys.exit(1)
