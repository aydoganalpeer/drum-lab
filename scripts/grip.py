"""Solve a realistic matched (American) grip for the right hand of the 3D drummer: the stick between the thumb's pad
and the index finger's middle phalanx (the fulcrum), across the palm diagonally to the heel of the hand, the butt a
little out of it; middle, ring and little finger wrapped round it loosely, fingers together; nothing through the stick.
Skinned mesh (linear blend), stick radius 0.29 in, 16 in long, held a third from the butt. Writes media/grip.json,
which js/hum.js applies (run again after scripts/build_human.py). python3 scripts/grip.py [starts, default 6]: about
20 s; several random starts, the best kept (some get stuck with the stick through the hand).
Alper 16 Dec 2026: "eller bozuk görünüyor ... gerçekçi şekilde çiz baget kavrayışını"."""
import json, sys
import numpy as np
from scipy.optimize import minimize
import os
from grip_model import load, qaxis, qmul, qmat
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

M = load(f'{ROOT}/media/drummer.txt'); bi = M['bi']; H0 = M['head']; T0 = M['tail']
S = 'R'; w0 = H0[bi['wrist.' + S]]
X = H0[bi['finger3-1.R']] - w0; X /= np.linalg.norm(X)
Z = H0[bi['finger2-1.R']] - H0[bi['finger5-1.R']]; Z -= X * (Z @ X); Z /= np.linalg.norm(Z)
Y = np.cross(X, Z)                       # back of the hand (fingers curl to -Y)
B = np.stack([X, Y, Z])                   # rows: world -> hand
loc = lambda p: (p - w0) @ B.T            # world point -> hand frame
RS, SL, FUL = .29, 16.0, 16 / 3

HAND = [n for n in M['names'] if n.endswith('.R') and n.startswith(('finger', 'metacarpal'))]
hb = [bi[n] for n in HAND] + [bi['wrist.R']]
sub = [bi['wrist.R']] + [i for i in M['order'] if i in hb and i != bi['wrist.R']]
mask = np.isin(M['J'], hb); wsum = (M['W'] * mask).sum(1)
# and the forearm near the wrist (the stick must not go through it either)
fa = np.isin(M['J'], [bi['lowerarm02.R'], bi['lowerarm01.R']]); fsum = (M['W'] * fa).sum(1)
near = np.linalg.norm(M['pos'] - w0, axis=1) < 4.5
vids = np.where((wsum > .35) | ((fsum > .35) & near))[0]
dom = np.array([M['names'][M['J'][v, np.argmax(M['W'][v])]] for v in vids])
P0 = M['pos'][vids]

NB = len(M['names']); JV = M['J'][vids]; WV = M['W'][vids]; DV = P0[:, None, :] - H0[JV]
def fk(local):
    R = {}; Hh = {}
    for i in sub:
        p = M['parent'][i]; L = qmat(local[i]) if i in local else np.eye(3)
        if i == bi['wrist.R']: R[i] = L; Hh[i] = H0[i]
        else: R[i] = R[p] @ L; Hh[i] = Hh[p] + R[p] @ (H0[i] - H0[p])
    return R, Hh
def skin(R, Hh):
    Ra = np.tile(np.eye(3), (NB, 1, 1)); Ha = H0.copy()
    for i in R: Ra[i] = R[i]; Ha[i] = Hh[i]
    return np.einsum('nk,nkij,nkj->ni', WV, Ra[JV], DV) + np.einsum('nk,nki->ni', WV, Ha[JV])

def rdir(n): d = T0[bi[n]] - H0[bi[n]]; return d / np.linalg.norm(d)
FL = {}
for k in '2345':
    for j in '123':
        n = f'finger{k}-{j}.R'; a = np.cross(Y, rdir(n)); FL[n] = a / np.linalg.norm(a)
# thumb: flexion toward the palm and across it (to the little finger's side)
for j in '23':
    n = f'finger1-{j}.R'; d = rdir(n); d2 = -.7 * Y - .7 * Z; d2 -= d * (d2 @ d); a = np.cross(d, d2); FL[n] = a / np.linalg.norm(a)

def rotvec(v):
    a = np.linalg.norm(v); return np.array([0, 0, 0, 1.]) if a < 1e-9 else qaxis(v / a, a)

def local_of(x):
    L = {}
    for m, k in enumerate('2345'):
        a1, s, a2 = x[3 * m: 3 * m + 3]
        L[bi[f'finger{k}-1.R']] = qmul(qaxis(Y, s), qaxis(FL[f'finger{k}-1.R'], a1))
        L[bi[f'finger{k}-2.R']] = qaxis(FL[f'finger{k}-2.R'], a2)
        L[bi[f'finger{k}-3.R']] = qaxis(FL[f'finger{k}-3.R'], .75 * a2)
    L[bi['finger1-1.R']] = rotvec(x[12:15])
    L[bi['finger1-2.R']] = qaxis(FL['finger1-2.R'], x[15]); L[bi['finger1-3.R']] = qaxis(FL['finger1-3.R'], x[16])
    return L

def stick(x):
    p = x[17:20]; th, ph = x[20], x[21]
    u = np.array([np.cos(ph) * np.cos(th), np.sin(ph), np.cos(ph) * np.sin(th)])   # hand frame: x fwd, y back, z thumb
    return p, u

G = {'idx': ['finger2-2.R'], 'thu': ['finger1-3.R'], 'f3': ['finger3-2.R', 'finger3-3.R'], 'f4': ['finger4-2.R', 'finger4-3.R'],
     'f5': ['finger5-2.R', 'finger5-3.R'], 'heel': ['wrist.R', 'metacarpal4.R', 'metacarpal3.R']}
GI = {g: np.isin(dom, ns) for g, ns in G.items()}
TGT = {'idx': (0., 30), 'thu': (0., 40), 'f3': (.02, 14), 'f4': (.05, 10), 'f5': (.1, 6), 'heel': (.06, 12)}

# how far each fingertip comes back under the stick toward the palm (in), and the weight of that wish
CURL = {'2': -.1, '3': .3, '4': .3, '5': .2}; WC = float(os.environ.get('GRIP_WC', 20))


def softmin(v, t=.04): m = v.min(); return m - t * np.log(np.exp(-(v - m) / t).sum())

def parts(x):
    R, Hh = fk(local_of(x)); V = skin(R, Hh); Lv = (V - w0) @ B.T
    p, u = stick(x); d = Lv - p; t = d @ u; rad = np.linalg.norm(d - np.outer(t, u), axis=1)
    on = (t > -FUL) & (t < SL - FUL)
    return R, Hh, Lv, p, u, t, rad, on

def cost(x, verbose=False):
    R, Hh, Lv, p, u, t, rad, on = parts(x)
    pen = np.sum(np.maximum(0, RS + .02 - rad[on]) ** 2) * 300
    c = 0; info = {}
    for g, (tau, wg) in TGT.items():
        m = GI[g] & on
        gap = softmin(rad[m] - RS) if m.any() else 3
        c += wg * (gap - tau) ** 2; info[g] = round(float(gap), 3)
        if g in ('idx', 'thu'):   # the fulcrum: thumb and index finger meet the stick at its third (p)
            tt = t[m][np.argmin(rad[m])] if m.any() else 0; c += 1.5 * tt ** 2; info[g + 't'] = round(float(tt), 2)
    # the butt end a little out of the heel of the hand (behind it along the hand), the tip well past the fingers
    butt = p - FUL * u; c += 4 * max(0, butt[0] - .2) ** 2 + 4 * max(0, -1.2 - butt[0]) ** 2
    # fingers together: neighbouring last phalanges about a finger's width apart
    tips = {k: Hh[bi[f'finger{k}-3.R']] for k in '2345'}
    for a, b in (('2', '3'), ('3', '4'), ('4', '5')):
        dd = np.linalg.norm(tips[a] - tips[b]); c += 6 * (dd - .82) ** 2
    # the stick lies on the palm side of the hand (under the palm, not through it): along the palm its axis stays below
    # the palm's surface (y about -1.1) by about its radius
    for tq in np.linspace(-FUL + .5, 2.5, 9):
        q = p + tq * u
        if .3 < q[0] < 4.6: c += 20 * max(0, q[1] + 1.25) ** 2
    # the thumb lies along the stick (nearly straight, pointing to the tip), its pad on the stick's back-and-thumb side
    hd = lambda n: B @ (R[bi[n]] @ rdir(n))
    tu = [float(hd(n) @ u) for n in ('finger1-2.R', 'finger1-3.R')]
    c += 12 * max(0, .75 - tu[0]) ** 2 + 16 * max(0, .9 - tu[1]) ** 2
    Yp = np.array([0, 1., 0]) - u * u[1]; Yp /= np.linalg.norm(Yp); Zp = np.array([0, 0, 1.]) - u * u[2]; Zp /= np.linalg.norm(Zp)
    m = GI['thu'] & on
    if m.any():
        q = Lv[m][np.argmin(rad[m])] - p; q -= u * (q @ u); q /= np.linalg.norm(q) + 1e-9
        side = float(q @ (.7 * Yp + .7 * Zp) / np.linalg.norm(.7 * Yp + .7 * Zp)); c += 10 * max(0, .7 - side) ** 2; info['thside'] = round(side, 2)
    # fingers wrap round it: each fingertip past the stick's middle on the far side from the palm (the pads under it)
    wrap, curl = {}, {}
    Fp = np.array([1., 0, 0]) - u * u[0]; Fp -= Yp * (Fp @ Yp); Fp /= np.linalg.norm(Fp)   # the fingers' way, across the stick
    for k, need in (('2', .3), ('3', .3), ('4', .25), ('5', .1)):
        n = f'finger{k}-3.R'; tp = (Hh[bi[n]] + R[bi[n]] @ (T0[bi[n]] - H0[bi[n]]) - w0) @ B.T
        d = tp - p; d -= u * (d @ u); wy = float(-(d @ Yp)); wrap[k] = round(wy, 2); c += 8 * max(0, need - wy) ** 2
        # ... and close to it (curled round, not hooked out past it), the last phalanx across the stick, not along it
        tr = float(np.linalg.norm(d)); c += 10 * max(0, tr - (RS + (.55 if k == '5' else .45))) ** 2
        c += 6 * max(0, abs(float(hd(n) @ u)) - .45) ** 2
        # ... and round it: the tip comes back under the stick toward the palm (not left hanging out in front of it).
        # Alper 16 Dec 2026: "eller bagetleri sarsın" (seen from the front the stick looked stuck on, the fingers hanging)
        fw = float(d @ Fp); curl[k] = round(fw, 2); c += WC * max(0, CURL[k] - (-fw)) ** 2
    info['wrap'] = wrap; info['curl'] = curl; info['thumb'] = [round(v, 2) for v in tu]
    # a natural curl: the middle joints bend well (round the stick), the knuckles not hooked to their limit
    for m in (1, 2, 3):
        c += 3 * max(0, 1.35 - x[3 * m + 2]) ** 2 + 3 * max(0, x[3 * m] - 1.2) ** 2
    c += .02 * np.sum(x[:17] ** 2)
    if verbose: info.update(pen=round(float(pen), 4), butt=butt.round(2), tipdist=[round(float(np.linalg.norm(tips[a] - tips[b])), 2) for a, b in (('2', '3'), ('3', '4'), ('4', '5'))]); return c + pen, info
    return c + pen

# start: fingers half curled, the stick from the heel (pinky side, palm side) to under the index finger's middle phalanx
p0 = np.array([5.1, -1.9, 1.5]); h = np.array([.9, -1.6, -1.4]); u0 = p0 - h; u0 /= np.linalg.norm(u0)
x0 = np.array([.5, 0, 1.0] * 4 + [0, 0, 0, .1, .1] + list(p0) + [np.arctan2(u0[2], u0[0]), np.arcsin(u0[1])])
bounds = [(0, 1.6), (-.35, .35), (0, 1.9)] * 4 + [(-1.4, 1.4)] * 3 + [(-.25, .45)] * 2 + [(3.5, 6.5), (-3.5, -.5), (-.5, 3)] + [(-.2, 1.3), (-.6, .6)]
# warm start: the last solution (scripts/grip_x.json), then random starts round it and round x0
XF = f'{ROOT}/scripts/grip_x.json'
try: xw = np.array(json.load(open(XF)))
except Exception: xw = x0
best = None
for trial in range(int(sys.argv[1]) if len(sys.argv) > 1 else 12):
    rng = np.random.default_rng(trial); base = xw if trial % 2 == 0 else x0
    xs = base + (rng.normal(0, .25 if trial > 1 else 0, len(x0)))
    xs = np.clip(xs, [b[0] for b in bounds], [b[1] for b in bounds])
    r = minimize(cost, xs, method='L-BFGS-B', bounds=bounds, options={'maxiter': 600})
    c, info = cost(r.x, True); print(trial, round(c, 4), info, flush=True)
    if best is None or c < best[0]: best = (c, r.x)
x = best[1]; json.dump([round(float(v), 5) for v in x], open(XF, 'w'))
print('x', np.round(x, 3).tolist())

# ---- out: local turns of the hand's bones (bones have no rest rotation, so these are turns about world axes at
# rest), the stick's line (a point at the fulcrum, relative to the wrist's head, and its direction butt -> tip) and
# the back of the hand, all in the rest pose's world; the left hand is the mirror image (x -> -x)
L = local_of(x); p, u = stick(x); pw = B.T @ p; uw = B.T @ u
R_ = {M['names'][i]: [round(float(v), 6) for v in q] for i, q in L.items()}
mir = lambda q: [q[0], -q[1], -q[2], q[3]]
out = {'R': {'rot': R_, 'p': pw.round(5).tolist(), 'u': uw.round(6).tolist(), 'back': Y.round(6).tolist()},
       'L': {'rot': {k.replace('.R', '.L'): mir(q) for k, q in R_.items()}, 'p': [-pw[0], pw[1], pw[2]], 'u': [-uw[0], uw[1], uw[2]], 'back': [-Y[0], Y[1], Y[2]]},
       'stick': {'r': RS, 'fulcrum': FUL}}
out['L']['p'] = [round(float(v), 5) for v in out['L']['p']]; out['L']['u'] = [round(float(v), 6) for v in out['L']['u']]; out['L']['back'] = [round(float(v), 6) for v in out['L']['back']]
json.dump(out, open(f'{ROOT}/media/grip.json', 'w'))
print('symmetry check wrist', H0[bi['wrist.R']].round(3), H0[bi['wrist.L']].round(3))
