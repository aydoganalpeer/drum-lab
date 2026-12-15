"""A seated drummer in 3D, in inches, with textbook proportions (sources in the chat):
- hips a little above the knees, thighs sloping slightly down; snare flat, its head ~2 in above the thighs
- upper arm 12 in, forearm 10.5 in; elbow angle 90-110 deg when the stick strikes the centre
- stick 16 in, held a third of the way from the butt; matched grip, the two sticks form a V of about 60 deg
- down stroke stops 1-2 in above the head; full height: the tip ~14 in up
World: x = the player's right, y = up, z = forward (away from the player). Snare head centre = (0, 0, 0)."""
import math

L1, L2 = 12.0, 10.5
HAND, HDROP = 2.6, 0.7
STK = 16.0; FUL = STK / 3; TIPL = STK - FUL
YAW = math.radians(30)          # each stick 30 deg inward: a 60 deg V
SNR, SND = 7.0, 5.5             # snare radius, depth
SHY, SHX = 15.8, 7.3            # shoulder height over the head, half shoulder width
LEAN = math.radians(8)
TARGET = (0.9, 0.0, -0.6)       # right stick tip at the strike


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a): n = norm(a); return mul(a, 1 / n)


def ik(S, W, swivel_deg, side=1):
    """elbow for shoulder S and wrist W; swivel 0 = elbow down and a little out, + = raised and out"""
    a = unit(sub(W, S)); d = min(norm(sub(W, S)), L1 + L2 - 1e-3)
    r0 = unit((0.35 * side, -1.0, 0.05))
    u = unit(sub(r0, mul(a, dot(r0, a)))); v = cross(a, u)
    if dot(v, (side, 0, 0)) < 0: v = mul(v, -1)          # + swivel turns the elbow outward
    s = math.radians(swivel_deg); pole = add(mul(u, math.cos(s)), mul(v, math.sin(s)))
    along = (L1 * L1 - L2 * L2 + d * d) / (2 * d); rad = math.sqrt(max(0, L1 * L1 - along * along))
    return add(add(S, mul(a, along)), mul(pole, rad))


class Body:
    def __init__(self, zs):
        self.zs = zs
        self.S = {1: (SHX, SHY, zs), -1: (-SHX, SHY, zs)}
        self.hip = (0, SHY - 19 * math.cos(LEAN), zs - 19 * math.sin(LEAN))
        hz = self.hip[2]
        self.hipj = {s: (3.8 * s, self.hip[1], hz) for s in (1, -1)}
        self.knee = {s: (8.6 * s, self.hip[1] - 1.8, hz + 16.8) for s in (1, -1)}
        self.ankle = {s: (9.2 * s, -20.6, self.knee[s][2] + 2.6) for s in (1, -1)}
        self.toe = {s: (9.6 * s, -23.4, self.ankle[s][2] + 8.5) for s in (1, -1)}
        self.head = (0, SHY + 9.6, zs + 1.6)
        self.seat_y = self.hip[1] - 3.6


def arm(body, W, swivel, h, side=1):
    """joints for a wrist W, elbow swivel and tip height h (the stick turns at the grip to reach h)"""
    S = body.S[side]; E = ik(S, W, swivel, side)
    fd = unit(sub(W, E))
    G = add(add(W, mul(fd, HAND)), (0, -HDROP, 0))
    ph = math.asin(max(-1, min(1, (h - G[1]) / TIPL)))
    sd = (-side * math.sin(YAW) * math.cos(ph), math.sin(ph), math.cos(YAW) * math.cos(ph))
    return dict(S=S, E=E, W=W, G=G, tip=add(G, mul(sd, TIPL)), butt=sub(G, mul(sd, FUL)), pitch=ph, sd=sd)


def solve_rest(zs, iters=60):
    """the wrist that puts the right tip on TARGET with the stick 8 deg down; returns (body, W0)"""
    b = Body(zs); W = (6.8, 2.6, -11.0)
    for _ in range(iters):
        A = arm(b, W, 0, 0.0)
        err = sub(TARGET, A['tip'])
        W = (W[0] + .6 * err[0], W[1], W[2] + .6 * err[2])
        # keep the stick ~8 deg down at the strike: grip height = TIPL * sin 8
        W = (W[0], W[1] + .6 * (TIPL * math.sin(math.radians(8)) - A['G'][1]), W[2])
    return b, W


def elbow_angle(A):
    u, v = unit(sub(A['S'], A['E'])), unit(sub(A['W'], A['E']))
    return math.degrees(math.acos(max(-1, min(1, dot(u, v)))))


def setup(target_angle=100.0):
    lo, hi = -30.0, -14.0
    for _ in range(40):
        mid = (lo + hi) / 2; b, W = solve_rest(mid); ang = elbow_angle(arm(b, W, 0, 0))
        if ang < target_angle: hi = mid      # too bent: move the player back (more negative z)
        else: lo = mid
    b, W = solve_rest((lo + hi) / 2)
    return b, W


BODY, W0 = setup()

if __name__ == '__main__':
    A = arm(BODY, W0, 0, 0)
    print('shoulder z', round(BODY.zs, 2), 'W0', [round(c, 2) for c in W0])
    print('elbow angle', round(elbow_angle(A), 1), 'stick pitch', round(math.degrees(A['pitch']), 1))
    print('tip', [round(c, 2) for c in A['tip']], 'grip', [round(c, 2) for c in A['G']])
    print('knee', [round(c, 2) for c in BODY.knee[1]], 'hip', [round(c, 2) for c in BODY.hip], 'seat y', round(BODY.seat_y, 2))
    print('thigh top at knee', round(BODY.knee[1][1] + 2.8, 2), '(head at 0)')
    print('hip above knee', round(BODY.hip[1] - BODY.knee[1][1], 2))
