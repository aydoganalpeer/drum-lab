"""Moeller core (rig, keys, helpers). Was: Moeller technique explainer: a side-view arm, wrist and stick over a snare, drawn with cairo, 1080x1920 at 30 fps.
python3 moeller.py still SCENE T OUT.png   one frame
python3 moeller.py render SCENE            one scene -> scenes/SCENE.mp4
python3 moeller.py audio                   soundtrack -> audio.wav"""
import math, os, subprocess, sys, wave
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
SH = (190, 830)                      # shoulder
L1, L2, LH, LS, LB = 270, 255, 34, 420, 70   # upper arm, forearm, wrist->grip, stick (grip->tip), butt
HEAD = 1190                           # drum head height
DX0, DX1 = 700, 1040
OR = (1, 0x7a / 255, 0x1a / 255)
BG = (0x14 / 255, 0x14 / 255, 0x15 / 255)
FONT = 'Inter'
R = math.radians

# keyframes: (time in the cycle 0..1, upper arm deg, forearm deg, tip height over the head px, hit)
CYCLE = [(0.000, 72, 12, 0, 'D'), (0.120, 74, 8, 22, None), (0.250, 74, 6, 60, None), (0.333, 74, 8, 0, 'T'),
         (0.450, 73, 6, 35, None), (0.580, 70, 0, 30, None), (0.667, 66, -8, 0, 'U'), (0.800, 55, -35, 300, None),
         (0.900, 58, -15, 470, None)]
LIFT = [(0.00, 74, 8, 25, None), (0.10, 73.5, 7, 26, None), (0.40, 55, -35, 300, None), (0.56, 58, -15, 470, None),
        (0.70, 72, 12, 0, 'D'), (0.80, 74, 8, 22, None)]
IDLE = [(0.0, 74, 8, 25, None), (0.5, 73, 6, 34, None)]


def interp(K, u):
    """periodic Hermite through the keys; at a hit the tip comes in fast and bounces out"""
    u %= 1.0
    n = len(K)
    i = max(j for j in range(n) if K[j][0] <= u)
    j = (i + 1) % n
    t0, t1 = K[i][0], K[j][0] + (1 if j == 0 else 0)

    def tan(k, c, side):
        p, q = (k - 1) % n, (k + 1) % n
        tp = K[p][0] - (1 if p > k else 0); tq = K[q][0] + (1 if q < k else 0); tk = K[k][0]
        if c == 3 and K[k][4]:
            if side == 'in': return -2.0 * K[p][3] / (tk - tp)
            return 1.5 * K[q][3] / (tq - tk)
        return (K[q][c] - K[p][c]) / (tq - tp)

    dt = t1 - t0; s = (u - t0) / dt
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    out = []
    for c in (1, 2, 3):
        v = h00 * K[i][c] + h10 * dt * tan(i, c, 'out') + h01 * K[j][c] + h11 * dt * tan(j, c, 'in')
        out.append(v)
    out[2] = max(0.0, out[2])
    return out


def rig(a1, a2, hgt):
    e = (SH[0] + L1 * math.cos(R(a1)), SH[1] + L1 * math.sin(R(a1)))
    w = (e[0] + L2 * math.cos(R(a2)), e[1] + L2 * math.sin(R(a2)))
    g = (w[0] + LH * math.cos(R(a2)), w[1] + LH * math.sin(R(a2)))
    s = max(-1, min(1, (HEAD - hgt - g[1]) / LS)); a3 = math.asin(s)
    tip = (g[0] + LS * math.cos(a3), g[1] + LS * math.sin(a3))
    butt = (g[0] - LB * math.cos(a3), g[1] - LB * math.sin(a3))
    return dict(e=e, w=w, g=g, tip=tip, butt=butt, a2=R(a2), a3=a3)


def hits_of(K, u0, u1):
    """hit keys passed in (u0, u1], as (u, type)"""
    out = []
    for c in range(math.floor(u0), math.floor(u1) + 1):
        for k in K:
            if k[4] and u0 < c + k[0] <= u1: out.append((c + k[0], k[4]))
    return sorted(out)


# ---------- drawing helpers
def text(ctx, s, x, y, size, rgb=(1, 1, 1), bold=True, align='c', alpha=1.0):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    xx = x - ext[4] / 2 if align == 'c' else x - ext[4] if align == 'r' else x
    ctx.move_to(xx, y); ctx.set_source_rgba(*rgb, alpha); ctx.show_text(s)
    return ext[4]


def wrap(ctx, s, x, y, size, maxw, rgb=(1, 1, 1), bold=False, alpha=1.0, lh=1.32):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    lines, cur = [], ''
    for wd in s.split(' '):
        t = (cur + ' ' + wd).strip()
        if ctx.text_extents(t)[4] > maxw and cur: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur)
    for i, l in enumerate(lines): text(ctx, l, x, y + i * size * lh, size, rgb, bold, 'c', alpha)
    return len(lines)


def seg(ctx, a, b, wdt, rgb, alpha=1):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(wdt); ctx.set_source_rgba(*rgb, alpha)
    ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()


def drum(ctx, flash=0.0, kind=None, fx=None):
    cx, rx, ry = (DX0 + DX1) / 2, (DX1 - DX0) / 2, 20
    # stand
    for x0, x1 in ((cx - 40, cx - 150), (cx + 40, cx + 150)): seg(ctx, (cx, HEAD + 190), (x1, HEAD + 290), 8, (.35, .35, .38))
    seg(ctx, (cx, HEAD + 150), (cx, HEAD + 230), 12, (.35, .35, .38))
    # shell
    ctx.set_source_rgb(.22, .22, .26); ctx.rectangle(DX0, HEAD, DX1 - DX0, 150); ctx.fill()
    ctx.save(); ctx.translate(cx, HEAD + 150); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, math.pi); ctx.restore()
    ctx.set_source_rgb(.22, .22, .26); ctx.fill()
    for i in range(6):
        x = DX0 + 22 + i * (DX1 - DX0 - 44) / 5
        ctx.set_source_rgb(.62, .62, .67); ctx.rectangle(x - 7, HEAD + 40, 14, 70); ctx.fill()
    for y in (HEAD + 4, HEAD + 146):
        ctx.set_source_rgb(.55, .55, .6); ctx.rectangle(DX0 - 4, y - 6, DX1 - DX0 + 8, 12); ctx.fill()
    # head
    ctx.save(); ctx.translate(cx, HEAD); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgb(.9, .9, .92); ctx.fill()
    if flash > 0 and fx:
        big = {'D': 1.0, 'U': .45, 'T': .35}[kind]
        ctx.save(); ctx.translate(fx, HEAD); ctx.scale(1, .28)
        r = 20 + (1 - flash) * 110 * big
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.set_line_width(6); ctx.set_source_rgba(*OR, flash * (0.4 + .6 * big)); ctx.stroke()
        ctx.restore()


def body(ctx):
    ctx.set_source_rgb(.17, .17, .2)
    ctx.arc(120, 640, 78, 0, 2 * math.pi); ctx.fill()                       # head
    ctx.move_to(60, 740); ctx.curve_to(170, 720, 260, 760, 250, 880)          # back of the shoulder to chest
    ctx.line_to(230, 1430); ctx.line_to(-10, 1430); ctx.line_to(-10, 760); ctx.close_path(); ctx.fill()


def arm(ctx, P, dim=1.0):
    a = dim
    seg(ctx, SH, P['e'], 78, (.33, .33, .37), a)
    seg(ctx, P['e'], P['w'], 62, (.42, .42, .47), a)
    seg(ctx, P['butt'], P['tip'], 15, (.91, .79, .6), a)                      # stick
    ctx.set_source_rgba(.95, .86, .7, a); ctx.arc(*P['tip'], 10, 0, 2 * math.pi); ctx.fill()
    # hand: a rounded fist around the grip
    g, w = P['g'], P['w']
    ctx.save(); ctx.translate((w[0] + g[0]) / 2 + 6 * math.cos(P['a2']), (w[1] + g[1]) / 2 + 6 * math.sin(P['a2'])); ctx.rotate(P['a2'])
    ctx.scale(58, 38); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(*OR, a); ctx.fill()


def trail(ctx, pts, alpha=1.0):
    for i in range(1, len(pts)):
        f = i / len(pts)
        seg(ctx, pts[i - 1], pts[i], 3 + 9 * f, OR, alpha * f * .7)


def guides(ctx, a=1.0):
    ctx.set_dash([10, 12]); ctx.set_line_width(2)
    for hgt, lab in ((470, 'high'), (30, 'low')):
        ctx.set_source_rgba(1, 1, 1, .22 * a); ctx.move_to(560, HEAD - hgt); ctx.line_to(1060, HEAD - hgt); ctx.stroke()
        text(ctx, lab, 1062, HEAD - hgt - 10, 26, (.7, .7, .74), False, 'r', a)
    ctx.set_dash([])


def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)


def fade_at(t, T, fi=.35, fo=.35):
    return min(1, ease(t / fi), ease((T - t) / fo))


def make_hit_cache(sc):
    """time of each hit in the scene, for flashes and labels"""
    hs, n = [], int(sc.T * 240) + 1
    prev = sc.ufun(0) - 1e-9
    for i in range(1, n + 1):
        t = i / 240; u = sc.ufun(t)
        for uu, k in hits_of(sc.K, prev, u): hs.append((t, k))
        prev = u
    first = hits_of(sc.K, sc.ufun(0) - 1e-6, sc.ufun(0))
    hs = [(0.0, k) for _, k in first] + hs

    def f(t):
        best = None
        for th, k in hs:
            if th <= t + 1e-9: best = (th, k)
            else: break
        return best
    f.hits = hs
    return f


