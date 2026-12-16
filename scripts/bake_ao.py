"""Darken the creases of the hands (ambient occlusion baked into the vertex colours of media/drummer.txt): the hands as
they hold the sticks (media/grip.json), each vertex looking out over its half sphere for the hand itself and the stick
within 1.3 in. The right hand is worked out, the left takes the mirror image. Run after build_human.py and grip.py:
python3 scripts/bake_ao.py (about a minute)."""
import base64, json, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grip_model import load, qmat
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = f'{ROOT}/media/drummer.txt'
M = load(PATH); bi = M['bi']; H0 = M['head']; GR = json.load(open(f'{ROOT}/media/grip.json'))
S = 'R'
local = {bi[n]: np.array(q) for n, q in GR[S]['rot'].items()}
# world rotations and heads with only the hand's bones turned (rest pose elsewhere)
n = len(M['names']); R = np.zeros((n, 3, 3)); H = np.zeros((n, 3))
for i in M['order']:
    p = M['parent'][i]; L = qmat(local[i]) if i in local else np.eye(3)
    if p < 0: R[i] = L; H[i] = H0[i]
    else: R[i] = R[p] @ L; H[i] = H[p] + R[p] @ (H0[i] - H0[p])
J, W, P0 = M['J'], M['W'], M['pos']
V = np.einsum('nk,nkij,nkj->ni', W, R[J], P0[:, None, :] - H0[J]) + np.einsum('nk,nki->ni', W, H[J])
T = M['idx']
fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
for k in range(3): np.add.at(N, T[:, k], fn)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
# the hand: vertices leaning on the wrist or below it
hand = set(i for i, nm in enumerate(M['names']) if nm.endswith('.' + S) and nm.startswith(('finger', 'metacarpal', 'wrist')))
wh = (W * np.isin(J, list(hand))).sum(1); tgt = np.where(wh > .05)[0]
w0 = H0[bi['wrist.' + S]]; sp = w0 + np.array(GR[S]['p']); su = np.array(GR[S]['u']); su /= np.linalg.norm(su); RS = GR['stick']['r']
cen = V[T].mean(1); tree = cKDTree(cen)
rng = np.random.default_rng(1); K = 48; RAD = 1.3
def hemi(nrm):
    a = rng.random(K); b = rng.random(K); r = np.sqrt(a); th = 2 * np.pi * b
    loc = np.stack([r * np.cos(th), r * np.sin(th), np.sqrt(1 - a)], 1)
    t1 = np.cross(nrm, [1, 0, 0] if abs(nrm[0]) < .9 else [0, 1, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(nrm, t1)
    return loc[:, :1] * t1 + loc[:, 1:2] * t2 + loc[:, 2:] * nrm
def stick_hit(o, d):
    # rays o + t d against the infinite cylinder of the stick (radius RS), t in (0, RAD)
    oc = o - sp; dp = d - np.outer(d @ su, su); op = oc - (oc @ su) * su
    a = (dp * dp).sum(1); b = 2 * dp @ op; c = op @ op - RS * RS; disc = b * b - 4 * a * c
    t = np.where(disc > 0, (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a + 1e-12), np.inf)
    return (t > 1e-3) & (t < RAD)
ao = np.ones(len(V))
for v in tgt:
    o = V[v] + N[v] * .01; d = hemi(N[v])
    ids = tree.query_ball_point(V[v], RAD + .5)
    tri = V[T[ids]]; e1 = tri[:, 1] - tri[:, 0]; e2 = tri[:, 2] - tri[:, 0]
    pv = np.cross(d[:, None, :], e2[None]); det = (e1[None] * pv).sum(2)
    inv = 1 / np.where(np.abs(det) < 1e-9, 1e-9, det); tv = o - tri[:, 0]
    uu = (tv[None] * pv).sum(2) * inv; qv = np.cross(tv, e1); vv = (d[:, None, :] * qv[None]).sum(2) * inv; tt = (e2[None] * qv[None]).sum(2) * inv
    hit = ((uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 1e-3) & (tt < RAD)).any(1) | stick_hit(o, d)
    ao[v] = 1 - hit.mean()
# the left hand: the mirror image (x -> -x) of the right hand's vertices
mir = cKDTree(M['pos'] * [-1, 1, 1]); dist, j = mir.query(M['pos'][tgt])
aoL = ao.copy()
for i, jj, dd in zip(tgt, j, dist):
    if dd < .05: aoL[jj] = ao[i]
ao = np.minimum(ao, aoL)
f = .45 + .55 * ao ** 1.2   # strong enough to read in the creases, the open skin untouched
# write the colours back into the GLB
b = bytearray(base64.b64decode(open(PATH).read().strip()))
jl = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + jl]); bin0 = 20 + jl + 8
if js.get('extras', {}).get('ao'): sys.exit('already baked: run build_human.py first')
a = js['accessors'][js['meshes'][0]['primitives'][0]['attributes']['COLOR_0']]; bv = js['bufferViews'][a['bufferView']]
o0 = bin0 + bv['byteOffset']; col = np.frombuffer(bytes(b[o0:o0 + a['count'] * 3]), np.uint8).reshape(-1, 3).astype(float)
col = np.clip(np.round(col * f[:, None]), 0, 255).astype(np.uint8)
b[o0:o0 + a['count'] * 3] = col.tobytes()
# mark it: build_human.py leaves "ao": false in the extras; swap it for "ao": true and a space (same length)
chunk = bytes(b[20:20 + jl])
for old, new in ((b'"ao": false', b'"ao": true '), (b'"ao":false', b'"ao":true ')):
    k = chunk.find(old)
    if k >= 0: b[20 + k:20 + k + len(old)] = new; break
else: sys.exit('no "ao" flag in the file: build it with build_human.py')
open(PATH, 'w').write(base64.b64encode(bytes(b)).decode())
print('hand vertices', len(tgt), 'ao min', ao[tgt].min().round(2), 'mean', ao[tgt].mean().round(2))
