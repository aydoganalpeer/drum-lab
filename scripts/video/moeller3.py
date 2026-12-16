"""Moeller technique, textbook posture, two angles (FRONT above, SIDE below), from one 3D model (rig3.py).
python3 moeller3.py still SCENE T OUT.png | all
MOE_3D=<dir>: the figure is the 3D drummer (frames from r3d.html, <dir>/<scene>/<frame>.jpg, front panel over side
panel, same cameras as Front/Side below); only the notes, the trail and the hit rings are drawn here."""
import math, os, subprocess, sys, wave, array
import cairocffi as cairo
from core import W as WPX, H as HPX, FPS, OR, BG, text, wrap, seg, ease, fade_at
import rig3 as R
from moe_txt import L, LANG

PINK = (0xe0 / 255, 0x47 / 255, 0x9e / 255)
BODYC, LIMB1, LIMB2 = (.19, .19, .22), (.33, .33, .37), (.42, .42, .47)
STICKC, BEAD = (.91, .79, .6), (.96, .88, .72)
FY0, FY1, SY0, SY1 = 300, 1020, 1030, 1670
F3D = os.environ.get('MOE_3D'); CUR = {'name': None, 'i': 0, 'img': None, 'key': None}


def img3d():
    """the 3D picture of the current frame as a cairo surface (or None without MOE_3D)"""
    if not F3D: return None
    key = (CUR['name'], CUR['i'])
    if CUR['key'] != key:
        from PIL import Image
        im = Image.open(f"{F3D}/{CUR['name']}/{CUR['i']:05d}.jpg").convert('RGBA')
        CUR['img'] = cairo.ImageSurface.create_for_data(bytearray(im.tobytes('raw', 'BGRA')), cairo.FORMAT_RGB24, im.width, im.height, im.width * 4)
        CUR['key'] = key
    return CUR['img']

# ---------- keys: (phase, dx, dy, dz, swivel, tip height, hit)   wrist = W0 + (dx, dy, dz), inches
DN = (0, -0.3, 0, 0, 0.0)
CYCLE = [(0.000, *DN, 'D'), (0.120, 0, 0, 0, 0, 1.5, None), (0.250, 0, .1, 0, 0, 2.6, None), (0.333, 0, 0, 0, 0, 0.0, 'T'),
         (0.450, 0, 0, 0, 0, 1.5, None), (0.580, .2, .8, -.2, 5, 1.3, None), (0.667, .4, 2.2, -.5, 12, 0.0, 'U'),
         (0.800, 1.2, 6.5, -1.6, 30, 5.5, None), (0.900, .9, 5.0, -1.2, 24, 14.0, None)]
LIFT = [(0.00, 0, 0, 0, 0, 1.5, None), (0.10, 0, .05, 0, 0, 1.6, None), (0.40, 1.2, 6.5, -1.6, 30, 5.5, None),
        (0.56, .9, 5.0, -1.2, 24, 14.0, None), (0.70, *DN, 'D'), (0.80, 0, 0, 0, 0, 1.5, None)]
DT = [(0.00, *DN, 'D'), (0.12, 0, 0, 0, 0, 1.5, None), (0.36, 0, .8 * .5, -.1, 3, 1.4, None),
      (0.50, .4, 2.2, -.5, 12, 0.0, 'U'), (0.70, 1.2, 6.5, -1.6, 30, 5.5, None), (0.86, .9, 5.0, -1.2, 24, 14.0, None)]
IDLE = [(0.0, 0, 0, 0, 0, 1.5, None), (0.5, 0, .25, 0, 0, 2.0, None)]


def interp(K, u):
    u %= 1.0; n = len(K)
    i = max(j for j in range(n) if K[j][0] <= u); j = (i + 1) % n
    t0, t1 = K[i][0], K[j][0] + (1 if j == 0 else 0)

    def tan(k, c, side):
        p, q = (k - 1) % n, (k + 1) % n
        tp = K[p][0] - (1 if p > k else 0); tq = K[q][0] + (1 if q < k else 0); tk = K[k][0]
        if c == 5 and K[k][6]:
            return -2.0 * K[p][5] / (tk - tp) if side == 'in' else 1.5 * K[q][5] / (tq - tk)
        return (K[q][c] - K[p][c]) / (tq - tp)
    dt = t1 - t0; s = (u - t0) / dt
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    v = [h00 * K[i][c] + h10 * dt * tan(i, c, 'out') + h01 * K[j][c] + h11 * dt * tan(j, c, 'in') for c in range(1, 6)]
    v[4] = max(0.0, v[4]); return v


def pose(K, u):
    dx, dy, dz, sw, h = interp(K, u)
    return R.arm(R.BODY, R.add(R.W0, (dx, dy, dz)), sw, h, 1)


LEFT = R.arm(R.BODY, (-R.W0[0], R.W0[1], R.W0[2]), 0, 1.5, -1)


def hits_of(K, u0, u1):
    out = []
    for c in range(math.floor(u0), math.floor(u1) + 1):
        for k in K:
            if k[6] and u0 < c + k[0] <= u1: out.append((c + k[0], k[6]))
    return sorted(out)


def make_hit_cache(sc):
    hs, prev = [], sc.ufun(0) - 1e-9
    for i in range(1, int(sc.T * 240) + 1):
        t = i / 240; u = sc.ufun(t)
        for _, k in hits_of(sc.K, prev, u): hs.append((t, k))
        prev = u
    def f(t):
        best = None
        for th, k in hs:
            if th <= t + 1e-9: best = (th, k)
            else: break
        return best
    f.hits = hs; return f


# ---------- views
class Side:
    def __init__(self, K, ox, oy): self.K, self.ox, self.oy = K, ox, oy
    def p(self, q): return (self.ox + self.K * q[2], self.oy - self.K * q[1]), self.K


class Front:
    # camera at (0, yc, zc), looking toward the player and tipped down by `pitch` degrees
    def __init__(self, F, ox, oy, zc=40.0, yc=12.0, pitch=0.0):
        self.F, self.ox, self.oy, self.zc, self.yc, self.pitch = F, ox, oy, zc, yc, pitch
        a = math.radians(pitch); self.sa, self.ca = math.sin(a), math.cos(a)
    def p(self, q):
        dy, dz = q[1] - self.yc, q[2] - self.zc
        depth = -dy * self.sa - dz * self.ca; up = dy * self.ca - dz * self.sa
        s = self.F / depth; return (self.ox - s * q[0], self.oy - s * up), s


VIEWS = {
    # front: from about 9 ft, long lens (16 Dec 2026, a camera 40 in away made the drum look like a bucket), from above
    # like a lesson filmed standing (16°: the backs of the hands, the sticks meeting in the middle of the head, as in
    # Alper's photos); oy keeps the snare where the level camera had it
    'wide': (Front(1700, WPX / 2, FY0 + 140 + 160, zc=105.0, yc=42.0, pitch=16.3), Side(11.0, WPX / 2 + 70, SY0 + 345)),
    'close': (Front(2380, WPX / 2, FY0 + 419, zc=105.0, yc=42.0, pitch=16.3), Side(17.5, WPX / 2 + 150, SY0 + 528)),
}


def limb(ctx, V, a, b, r, col, alpha=1):
    (pa, sa), (pb, sb) = V.p(a), V.p(b)
    seg(ctx, pa, pb, 2 * r * (sa + sb) / 2, col, alpha)


def ball(ctx, V, c, r, col, alpha=1):
    (p, s) = V.p(c); ctx.set_source_rgba(*col, alpha); ctx.arc(p[0], p[1], r * s, 0, 2 * math.pi); ctx.fill()


def poly(ctx, V, pts, col, alpha=1):
    P = [V.p(q)[0] for q in pts]; ctx.move_to(*P[0]); [ctx.line_to(*q) for q in P[1:]]; ctx.close_path()
    ctx.set_source_rgba(*col, alpha); ctx.fill()


def ring(V, y, r=R.SNR, c=(0, 0)):
    return [(c[0] + r * math.cos(a), y, c[1] + r * math.sin(a)) for a in [i * math.pi / 36 for i in range(73)]]


B = R.BODY


def throne(ctx, V, front):
    hz = B.hip[2]; y = B.seat_y
    if front:
        top = ring(V, y, 7.5, (0, hz)); poly(ctx, V, top, (.24, .24, .27))
    else:
        poly(ctx, V, [(0, y, hz - 7.5), (0, y, hz + 7.5), (0, y - 3, hz + 7.5), (0, y - 3, hz - 7.5)], (.24, .24, .27))
    limb(ctx, V, (0, y - 3, hz), (0, -17, hz), .7, (.33, .33, .36))
    for a in (-1, 1): limb(ctx, V, (0, -17, hz), (a * 9, -24, hz + (5 if front else a * 8)), .45, (.33, .33, .36))


def legs(ctx, V, sides):
    for s in sides:
        limb(ctx, V, B.hipj[s], B.knee[s], 2.9, BODYC)
        limb(ctx, V, B.knee[s], B.ankle[s], 2.0, BODYC)
        limb(ctx, V, B.ankle[s], B.toe[s], 1.3, BODYC)


def torso(ctx, V, front):
    sh, hip = (0, R.SHY, B.zs), B.hip
    if front:
        poly(ctx, V, [(8.2, R.SHY + 1, B.zs), (6.4, hip[1] - 1, hip[2]), (-6.4, hip[1] - 1, hip[2]), (-8.2, R.SHY + 1, B.zs)], BODYC)
        limb(ctx, V, (0, R.SHY, B.zs), (0, R.SHY + 4, B.zs + .6), 2.2, BODYC)
    else:
        # back and front outlines along the leaning spine
        ax = R.unit(R.sub(sh, hip)); nz = (0, -ax[2], ax[1])     # forward normal in the y-z plane
        pts = [R.add(hip, R.mul(nz, -4.6)), R.add(sh, R.mul(nz, -4.2)), R.add(R.add(sh, (0, 1.5, 0)), R.mul(nz, 0)),
               R.add(sh, R.mul(nz, 4.4)), R.add(R.add(hip, R.mul(ax, 8)), R.mul(nz, 4.8)), R.add(hip, R.mul(nz, 4.6))]
        poly(ctx, V, pts, BODYC)
        limb(ctx, V, sh, (0, R.SHY + 4, B.zs + .8), 2.2, BODYC)
    ball(ctx, V, B.head, 4.4, BODYC)


def snare(ctx, V, front, flash=0, kind=None, hitp=None):
    if front:
        top, bot = ring(V, 0), ring(V, -R.SND)
        for a in (-1, 1): limb(ctx, V, (0, -R.SND - 2, 0), (a * 8, -24, 5), .35, (.33, .33, .36))
        limb(ctx, V, (0, -R.SND - 2, 0), (0, -24, -9), .35, (.33, .33, .36))
        P1, P2 = [V.p(q)[0] for q in top], [V.p(q)[0] for q in bot]
        ctx.move_to(*P1[0]); [ctx.line_to(*q) for q in P1[:37]]; [ctx.line_to(*q) for q in reversed(P2[:37])]; ctx.close_path()
        ctx.set_source_rgb(.24, .24, .28); ctx.fill()
        for i in range(3, 36, 6):
            a = i * math.pi / 36; c, s_ = math.cos(a) * R.SNR, math.sin(a) * R.SNR
            limb(ctx, V, (c, -1.2, s_), (c, -4.3, s_), .35, (.62, .62, .67))
        ctx.move_to(*P1[0]); [ctx.line_to(*q) for q in P1[1:]]; ctx.close_path()
        ctx.set_source_rgb(.55, .55, .6); ctx.set_line_width(6); ctx.stroke_preserve(); ctx.set_source_rgb(.9, .9, .92); ctx.fill()
    else:
        for a in (-1, 1): limb(ctx, V, (0, -R.SND - 2, 0), (0, -24, a * 8), .35, (.33, .33, .36))
        poly(ctx, V, [(0, 0, -R.SNR), (0, 0, R.SNR), (0, -R.SND, R.SNR), (0, -R.SND, -R.SNR)], (.24, .24, .28))
        for i in range(5): z = -R.SNR + 1.4 + i * (2 * R.SNR - 2.8) / 4; limb(ctx, V, (0, -1.2, z), (0, -4.3, z), .35, (.62, .62, .67))
        limb(ctx, V, (0, 0, -R.SNR - .2), (0, 0, R.SNR + .2), .35, (.9, .9, .92))
    flash_ring(ctx, V, flash, kind, hitp)


def flash_ring(ctx, V, flash, kind, hitp):
    if flash > 0 and hitp:
        big = {'D': 1.0, 'U': .45, 'T': .35}[kind]; rr = .6 + (1 - flash) * 4.5 * big
        P = [V.p(q)[0] for q in ring(V, 0.05, rr, (hitp[0], hitp[2]))]
        ctx.move_to(*P[0]); [ctx.line_to(*q) for q in P[1:]]
        ctx.set_line_width(4); ctx.set_source_rgba(*OR, flash * (.4 + .6 * big)); ctx.stroke()


def arm_draw(ctx, V, A, col, alpha=1, stick_first=True):
    limb(ctx, V, A['S'], A['E'], 1.9, LIMB1, alpha)
    limb(ctx, V, A['E'], A['W'], 1.55, LIMB2, alpha)


def stick_hand(ctx, V, A, col, alpha=1):
    limb(ctx, V, A['butt'], A['tip'], .3, STICKC, alpha)
    ball(ctx, V, A['tip'], .42, BEAD, alpha)
    mid = R.mul(R.add(A['W'], A['G']), .5)
    limb(ctx, V, A['W'], A['G'], 1.45, col, alpha); ball(ctx, V, mid, 1.75, col, alpha)


def trail(ctx, V, pts):
    P = [V.p(q)[0] for q in pts]
    for i in range(1, len(P)):
        f = i / len(P); seg(ctx, P[i - 1], P[i], 3 + 8 * f, OR, f * .7)


def guides(ctx, V, a=1.0):
    ctx.set_dash([10, 12]); ctx.set_line_width(2)
    for hgt, lab in ((14, L('high')), (1.5, L('low'))):
        p0, p1 = V.p((0, hgt, -10))[0], V.p((0, hgt, 9.5))[0]
        ctx.set_source_rgba(1, 1, 1, .22 * a); ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()
        text(ctx, lab, p1[0] + 4, p1[1] - 10, 24, (.7, .7, .74), False, 'r', a)
    ctx.set_dash([])


def panel(ctx, y0, y1, fill=True):
    r = 26; ctx.new_path()
    ctx.arc(24 + r, y0 + r, r, math.pi, 1.5 * math.pi); ctx.arc(WPX - 24 - r, y0 + r, r, 1.5 * math.pi, 0)
    ctx.arc(WPX - 24 - r, y1 - r, r, 0, .5 * math.pi); ctx.arc(24 + r, y1 - r, r, .5 * math.pi, math.pi); ctx.close_path()
    if fill: ctx.set_source_rgb(.105, .105, .115); ctx.fill_preserve()
    ctx.clip()


def scene_draw(ctx, view, A, flash=0, kind=None, hitp=None, tips=None, guide_a=0, notes=None):
    VF, VS = VIEWS[view]
    img = img3d()
    if img:
        ctx.save(); panel(ctx, FY0, FY1); ctx.set_source_surface(img, 24, FY0); ctx.paint()
        flash_ring(ctx, VF, flash, kind, hitp)
        if tips: trail(ctx, VF, tips)
        if notes: notes(ctx, VF, VS, 'front')
        ctx.restore(); text(ctx, L('front'), 56, FY0 + 50, 26, (.62, .62, .67), True, 'l')
        ctx.save(); panel(ctx, SY0, SY1); ctx.set_source_surface(img, 24, SY0 - (FY1 - FY0)); ctx.paint()
        flash_ring(ctx, VS, flash, kind, hitp)
        if guide_a: guides(ctx, VS, guide_a)
        if tips: trail(ctx, VS, tips)
        if notes: notes(ctx, VF, VS, 'side')
        ctx.restore(); text(ctx, L('side'), 56, SY0 + 50, 26, (.62, .62, .67), True, 'l')
        return
    # FRONT: far to near
    ctx.save(); panel(ctx, FY0, FY1)
    throne(ctx, VF, True); torso(ctx, VF, True); legs(ctx, VF, (1, -1))
    arm_draw(ctx, VF, LEFT, PINK, .92); arm_draw(ctx, VF, A, OR)
    snare(ctx, VF, True, flash, kind, hitp)
    if tips: trail(ctx, VF, tips)
    stick_hand(ctx, VF, LEFT, PINK, .92); stick_hand(ctx, VF, A, OR)
    if notes: notes(ctx, VF, VS, 'front')
    ctx.restore()
    text(ctx, L('front'), 56, FY0 + 50, 26, (.62, .62, .67), True, 'l')
    # SIDE (seen from the player's right): far (left side) to near
    ctx.save(); panel(ctx, SY0, SY1)
    throne(ctx, VS, False); legs(ctx, VS, (-1,)); torso(ctx, VS, False)
    arm_draw(ctx, VS, LEFT, PINK, .55); stick_hand(ctx, VS, LEFT, PINK, .55)
    snare(ctx, VS, False, flash, kind, hitp)
    legs(ctx, VS, (1,))
    if guide_a: guides(ctx, VS, guide_a)
    if tips: trail(ctx, VS, tips)
    arm_draw(ctx, VS, A, OR); stick_hand(ctx, VS, A, OR)
    if notes: notes(ctx, VF, VS, 'side')
    ctx.restore()
    text(ctx, L('side'), 56, SY0 + 50, 26, (.62, .62, .67), True, 'l')


# ---------- scenes
def u_const(period, u0=0.0): return lambda t: u0 + t / period


def u_tempo(sections, u0):
    def f(t):
        u, tt, b0 = u0, t, 0
        for beats, bpm in sections:
            spb, end = 60 / bpm, b0 + beats
            span = (end - u) * spb
            if tt <= span: return u + tt / spb
            tt -= span; u = b0 = end
        return u + tt / (60 / sections[-1][1])
    return f


class Scene:
    def __init__(self, name, T, K, ufun, view='close', gain=1.0):
        self.name, self.T, self.K, self.ufun, self.view, self.gain = name, T, K, ufun, view, gain


SCENES = {
    's1': Scene('s1', 3.6, IDLE, u_const(3.0), 'wide'),
    's2': Scene('s2', 13.0, IDLE, u_const(3.0), 'wide'),
    's3': Scene('s3', 10.5, LIFT, u_const(5.0)),
    's4': Scene('s4', 22.0, DT, u_tempo([(3, 60 / 4.4), (12, 66)], 0.82)),
    's5': Scene('s5', 11.6, CYCLE, u_const(3.6, 0.72)),
    's6': Scene('s6', 22.4, CYCLE, u_tempo([(8, 50), (8, 70), (8, 90)], -0.3)),
    's7': Scene('s7', 10.0, CYCLE, u_const(1.0, 0.5), gain=.45),
    's8': Scene('s8', 4.0, IDLE, u_const(3.0), 'wide'),
}
ORDER = ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8']

POSTURE = [  # (start time, caption, what to draw)
    (0.6, L('p1'), 'back'),
    (2.6, L('p2'), 'thigh'),
    (4.6, L('p3'), 'snare'),
    (6.6, L('p4', a=f'{R.elbow_angle(R.arm(R.BODY, R.W0, 0, 0)):.0f}'), 'elbow'),
    (8.6, L('p5'), 'vee'),
    (10.6, L('p6'), 'grip'),
]


def posture_notes(t):
    on = [k for t0, _, k in POSTURE if t >= t0]
    al = {k: ease((t - t0) / .4) for t0, _, k in POSTURE}

    def notes(ctx, VF, VS, which):
        lw = 3; C = (.45, .8, 1.0)
        if which == 'side':
            if 'back' in on:
                a = al['back']; p0, p1 = VS.p(R.add(B.hip, (0, -1, 0)))[0], VS.p(R.add((0, R.SHY, B.zs), (0, 9, 1.3)))[0]
                ctx.set_dash([8, 8]); seg(ctx, p0, p1, lw, C, a); ctx.set_dash([])
                v1 = VS.p((0, R.SHY + 8, B.hip[2]))[0]; ctx.set_dash([4, 8]); seg(ctx, p0, v1, 2, (1, 1, 1), .35 * a); ctx.set_dash([])
                text(ctx, '8°', p1[0] + (-34 if F3D else 26), p1[1] + (6 if F3D else 30), 28, C, True, 'c', a)
            if 'thigh' in on:
                a = al['thigh']; p0, p1 = VS.p(B.hipj[1])[0], VS.p(B.knee[1])[0]
                seg(ctx, p0, p1, lw, C, a); ctx.set_source_rgba(*C, a)
                for q in (p0, p1): ctx.arc(q[0], q[1], 7, 0, 2 * math.pi); ctx.fill()
                text(ctx, L('hip'), p0[0] - 6, p0[1] - 16, 24, C, True, 'c', a); text(ctx, L('knee'), p1[0], p1[1] + 40, 24, C, True, 'c', a)
            if 'snare' in on:
                a = al['snare']; z = -R.SNR - 1.2
                p0, p1 = VS.p((0, B.knee[1][1] + 2.8, z))[0], VS.p((0, 0, z))[0]
                seg(ctx, (p0[0], p0[1]), (p1[0], p1[1]), lw, C, a)
                for q in (p0, p1): seg(ctx, (q[0] - 10, q[1]), (q[0] + 10, q[1]), lw, C, a)
                text(ctx, L('in2'), p0[0] - 18, (p0[1] + p1[1]) / 2 + 9, 24, C, True, 'r', a)
            if 'elbow' in on:
                a = al['elbow']; A = R.arm(B, R.W0, 0, 0)
                pe = VS.p(A['E'])[0]; ps, pw = VS.p(A['S'])[0], VS.p(A['W'])[0]
                a0, a1 = math.atan2(ps[1] - pe[1], ps[0] - pe[0]), math.atan2(pw[1] - pe[1], pw[0] - pe[0])
                if a1 < a0: a0, a1 = a1, a0
                if a1 - a0 > math.pi: a0, a1 = a1, a0 + 2 * math.pi
                ctx.new_path(); ctx.arc(pe[0], pe[1], 34, a0, a1); ctx.set_line_width(lw); ctx.set_source_rgba(*C, a); ctx.stroke()
                text(ctx, f'{R.elbow_angle(A):.0f}°', pe[0] + 30, pe[1] - 30, 28, C, True, 'l', a)
        else:
            if 'vee' in on:
                a = al['vee']
                for A in (R.arm(B, R.W0, 0, 1.5), LEFT):
                    p0, p1 = VF.p(A['G'])[0], VF.p(A['tip'])[0]
                    ctx.set_dash([6, 6]); seg(ctx, p0, (p1[0] + (p1[0] - p0[0]) * .25, p1[1] + (p1[1] - p0[1]) * .25), 2, C, a); ctx.set_dash([])
                pt = VF.p((0, 3.5, -2))[0]; text(ctx, '60°', pt[0], pt[1], 30, C, True, 'c', a)
            if 'grip' in on:
                a = al['grip']
                for A in (R.arm(B, R.W0, 0, 1.5), LEFT):
                    p = VF.p(A['G'])[0]; ctx.new_path(); ctx.arc(p[0], p[1], 30, 0, 2 * math.pi); ctx.set_line_width(lw); ctx.set_source_rgba(*C, a); ctx.stroke()
                text(ctx, '⅓', VF.p(R.arm(B, R.W0, 0, 1.5)['G'])[0][0] - 60, VF.p(R.arm(B, R.W0, 0, 1.5)['G'])[0][1] + 10, 30, C, True, 'c', a)
    return notes


def notation(ctx, u, kind, y=1812):
    n = 3 if kind == 'tri' else 2
    sp, gw, x0 = (52 if n == 3 else 70), 240, 92
    ctx.set_source_rgba(1, 1, 1, .45); ctx.set_line_width(3); ctx.move_to(60, y); ctx.line_to(WPX - 60, y); ctx.stroke()
    cur = math.floor(u * n) % (4 * n) if u >= 0 else -1
    names = ['trip', 'let'] if n == 3 else ['&']
    for gi in range(4):
        xs = [x0 + gi * gw + 30 + k * sp for k in range(n)]
        for k, x in enumerate(xs):
            i = gi * n + k; on = i == cur; col = OR if on else (1, 1, 1)
            ctx.save(); ctx.translate(x, y); ctx.rotate(-.35); ctx.scale(14, 10.5); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgb(*col); ctx.fill()
            seg(ctx, (x + 12, y - 4), (x + 12, y - 84), 3.5, (1, 1, 1))
            if k == 0: text(ctx, '>', x, y + 44, 36, col, True, 'c')
            lab = str(gi + 1) if k == 0 else names[k - 1]
            text(ctx, lab, x + 2, y + 92, 32 if k == 0 else 28, col, k == 0, 'c', 1 if on else .7)
        ctx.set_source_rgb(1, 1, 1); ctx.rectangle(xs[0] + 10, y - 92, xs[-1] - xs[0] + 4, 10); ctx.fill()
        if n == 3: text(ctx, '3', (xs[0] + xs[-1]) / 2 + 12, y - 104, 26, (.85, .85, .88), True, 'c')


def big_label(ctx, lh, t, info, order):
    if lh:
        big, small = info[lh[1]]; dt = t - lh[0]; a = ease(dt / .08)
        text(ctx, big, WPX / 2, 1765, 84 + 14 * max(0, 1 - dt / .2), OR if lh[1] == 'D' else (1, 1, 1), True, 'c', a)
        text(ctx, small, WPX / 2, 1825, 40, (.85, .85, .88), False, 'c', a)
    xs = [WPX / 2 - 230, WPX / 2, WPX / 2 + 230] if len(order) == 3 else [WPX / 2 - 130, WPX / 2 + 130]
    for i, (k, lab) in enumerate(order):
        on = lh and lh[1] == k
        text(ctx, lab, xs[i], 1895, 36, OR if on else (.5, .5, .55), True, 'c')
        if i < len(order) - 1: text(ctx, '→', (xs[i] + xs[i + 1]) / 2, 1895, 32, (.42, .42, .47), False, 'c')


def draw(ctx, sc, t, cache):
    ctx.set_source_rgb(*BG); ctx.paint()
    u = sc.ufun(t); A = pose(sc.K, u)
    lh = cache(t); flash, kind, hitp = 0, None, None
    if lh and t - lh[0] < .35:
        flash = 1 - (t - lh[0]) / .35; kind = lh[1]; hitp = pose(sc.K, sc.ufun(lh[0]))['tip']
    want = sc.name in ('s3', 's5') or (sc.name == 's4' and u < 2.95)
    tips = None
    if want:
        tips = []
        for k in range(22, 0, -1):
            tk = t - k / FPS * (2 if sc.name == 's3' else 1)
            if tk >= 0: tips.append(pose(sc.K, sc.ufun(tk))['tip'])
        tips.append(A['tip'])
    notes = posture_notes(t) if sc.name == 's2' else None
    ga = fade_at(t, sc.T, .8, .4) if sc.name in ('s4', 's5', 's6') else 0
    scene_draw(ctx, sc.view, A, flash, kind, hitp, tips, ga, notes)
    overlay(ctx, sc, t, u, lh)
    a = fade_at(t, sc.T, .3, .3)
    if a < 1: ctx.set_source_rgba(*BG, 1 - a); ctx.paint()


def overlay(ctx, sc, t, u, lh):
    n = sc.name
    head = lambda s: text(ctx, s, WPX / 2, 120, 62, OR, True, 'c', ease(t / .5))
    if n == 's1':
        text(ctx, L('title'), WPX / 2, 150, 72, (1, 1, 1), True, 'c', ease((t - .2) / .6))
        text(ctx, L('sub'), WPX / 2, 235, 40, (.85, .85, .88), False, 'c', ease((t - .8) / .6))
    if n == 's2':
        head(L('sit'))
        cur = [p for p in POSTURE if t >= p[0]]
        if cur:
            t0, cap, _ = cur[-1]; nxt = [p[0] for p in POSTURE if p[0] > t0]; end = nxt[0] if nxt else sc.T
            a = min(ease((t - t0) / .3), ease((end - t) / .25)) if nxt else ease((t - t0) / .3)
            wrap(ctx, cap, WPX / 2, 190, 40, 960, (1, 1, 1), False, a)
        text(ctx, L('grip'), WPX / 2, 1770, 34, (.7, .7, .74), False, 'c')
    if n == 's3':
        head(L('whip'))
        ph = u % 1.0
        steps = [(0.00, 0.40, L('w1')),
                 (0.40, 0.58, L('w2')),
                 (0.58, 0.74, L('w3')),
                 (0.74, 1.00, L('w4'))]
        for s0, s1, s in steps:
            if s0 <= ph < s1:
                a = min(ease((ph - s0) / .04), ease((s1 - ph) / .03)) if s0 > 0 or u > .5 else ease((ph - .02) / .06)
                wrap(ctx, s, WPX / 2, 190, 40, 960, (1, 1, 1), False, a)
        text(ctx, L('slow'), WPX / 2, 1760, 32, (.6, .6, .65), False, 'c')
    if n == 's4':
        head(L('du'))
        slow = u < 3
        wrap(ctx, L('du1') if slow else L('du2'),
             WPX / 2, 190, 40, 960, (.9, .9, .92), False, 1)
        if slow:
            big_label(ctx, lh, t, {'D': ('DOWN', L('accUp')), 'U': ('UP', L('softUp'))},
                      (('D', 'Down'), ('U', 'Up')))
        else:
            notation(ctx, u - 3, 'pair')
    if n == 's5':
        head(L('dtu'))
        wrap(ctx, L('dtu1'), WPX / 2, 190, 40, 960, (.9, .9, .92), False, 1)
        big_label(ctx, lh, t, {'D': ('DOWN', L('accLow')), 'T': ('TAP', L('lowSoft')), 'U': ('UP', L('softUp'))},
                  (('D', 'Down'), ('T', 'Tap'), ('U', 'Up')))
    if n == 's6':
        head(L('tri'))
        bpm = 50 if u < 8 else 70 if u < 16 else 90
        text(ctx, L('wave', b=bpm), WPX / 2, 205, 42, (1, 1, 1), True, 'c')
        notation(ctx, u, 'tri')
    if n == 's7':
        head(L('watch'))
        tips = [(L('bad1'), L('good1')), (L('bad2'), L('good2'))]
        k = 0 if t < 5 else 1; tl = t - 5 * k
        bad, good = tips[k]; a = min(ease(tl / .4), ease((5 - tl) / .3)); b = min(ease((tl - .8) / .4), ease((5 - tl) / .3))
        text(ctx, '✗  ' + bad, WPX / 2, 205, 42, (.95, .45, .45), True, 'c', a)
        text(ctx, '✓', WPX / 2, 1765, 64, (.45, .85, .5), True, 'c', b)
        wrap(ctx, good, WPX / 2, 1835, 42, 980, (1, 1, 1), True, b)
    if n == 's8':
        text(ctx, L('end1'), WPX / 2, 150, 72, (1, 1, 1), True, 'c', ease((t - .2) / .6))
        text(ctx, L('end2'), WPX / 2, 235, 52, OR, True, 'c', ease((t - .8) / .6))
        text(ctx, 'Drum Lab', WPX / 2, 1800, 40, (.6, .6, .65), True, 'c', ease((t - 1.2) / .6))


def frame(sc, t):
    CUR['name'], CUR['i'] = sc.name, min(round(sc.T * FPS) - 1, round(t * FPS))
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, WPX, HPX); c = cairo.Context(s); draw(c, sc, t, make_hit_cache(sc)); return s


def render(name):
    sc = SCENES[name]; cache = make_hit_cache(sc); D = 'scenes3' + ('' if LANG == 'en' else '-' + LANG); os.makedirs(D, exist_ok=True)
    tmp, out = f'{D}/{name}.part.mp4', f'{D}/{name}.mp4'
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{WPX}x{HPX}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, WPX, HPX); c = cairo.Context(s)
    for i in range(round(sc.T * FPS)):
        CUR['name'], CUR['i'] = name, i
        c.save(); draw(c, sc, i / FPS, cache); c.restore(); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)


def audio():
    def load(f):
        with wave.open(f) as w: return array.array('h', w.readframes(w.getnframes()))
    S = {'D': (load('snare-acc.wav'), 1.0), 'T': (load('snare-tap.wav'), .33), 'U': (load('snare-tap2.wav'), .42)}
    total = sum(SCENES[n].T for n in ORDER); N = int(total * 44100) + 44100; mix = [0.0] * N; off = 0.0
    for n in ORDER:
        sc = SCENES[n]
        if n not in ('s1', 's2', 's8'):
            for th, k in make_hit_cache(sc).hits:
                if th < .05 or th > sc.T - .05: continue
                smp, g = S[k]; g *= sc.gain; st = int((off + th) * 44100)
                for i, v in enumerate(smp):
                    if st + i < N: mix[st + i] += v * g
        off += sc.T
    k = 30000 / max(1, max(abs(v) for v in mix))
    with wave.open('audio3.wav', 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(array.array('h', (int(v * k) for v in mix)).tobytes())


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'still': frame(SCENES[sys.argv[2]], float(sys.argv[3])).write_to_png(sys.argv[4])
    elif c == 'all':
        for n in ORDER: render(n)
        if not os.path.exists('audio3.wav'): audio()
        D, sfx = 'scenes3' + ('' if LANG == 'en' else '-' + LANG), '' if LANG == 'en' else '_' + LANG
        open(f'list3{sfx}.txt', 'w').write(''.join(f"file '{D}/{n}.mp4'\n" for n in ORDER))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'list3{sfx}.txt', '-c', 'copy', f'video3{sfx}.mp4'], check=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'video3{sfx}.mp4', '-i', 'audio3.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', f'Moeller_posture_two_angles{sfx}.mp4'], check=True)
