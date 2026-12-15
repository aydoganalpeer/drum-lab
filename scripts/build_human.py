"""Builds the drummer for Drum Lab's 3D technique figures: the MakeHuman base mesh with its default skeleton and weights
(all three released as CC0), body only plus eyes and a hair cap, coloured as clothes (t-shirt, trousers, shoes), skin
and hair, written as one skinned GLB. Bones have no rest rotation (only offsets), so a bone's world rotation is the
product of its chain and directions are easy to aim. Units: inches (the figure code works in inches).

python3 build_human.py <makehuman folder with base.obj, default.mhskel, default_weights.mhw> <out.glb>"""
import json, struct, sys
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
DM2IN = 3.937  # MakeHuman units are decimetres

# --- mesh
V, faces, G = [], [], None
for line in open(f'{SRC}/base.obj'):
    if line.startswith('v '): V.append([float(x) for x in line.split()[1:4]])
    elif line.startswith('g '): G = line.split()[1]
    elif line.startswith('f '): faces.append((G, [int(t.split('/')[0]) - 1 for t in line.split()[1:]]))
V = np.array(V)
# a young man: the three young male targets averaged (MakeHuman's macro targets, CC0), a little more muscle
import glob, os
def target(path, w):
    for line in open(path):
        if line[:1].isdigit():
            i, x, y, z = line.split(); V[int(i)] += w * np.array([float(x), float(y), float(z)])
for e in ('caucasian', 'african', 'asian'):
    f = f'{SRC}/{e}-male-young.target'
    if os.path.exists(f): target(f, 1 / 3)
if os.path.exists(f'{SRC}/universal-male-young-maxmuscle-averageweight.target'): target(f'{SRC}/universal-male-young-maxmuscle-averageweight.target', .3)
KEEP = {'body': 'body', 'helper-l-eye': 'eye', 'helper-r-eye': 'eye'}
tris, part = [], []
for g, f in faces:
    if g not in KEEP: continue
    for k in range(1, len(f) - 1):
        tris.append((f[0], f[k], f[k + 1])); part.append(KEEP[g])
tris = np.array(tris)
used = np.unique(tris); remap = -np.ones(len(V), int); remap[used] = np.arange(len(used))
P = V[used] * DM2IN; T = remap[tris]
vpart = np.empty(len(used), object)
for (a, b, c), pp in zip(T, part):
    for i in (a, b, c):
        if vpart[i] is None or pp != 'body': vpart[i] = pp

# --- skeleton: joint positions are the centres of the helper cubes named in the skeleton file
sk = json.load(open(f'{SRC}/default.mhskel'))
J = {k: V[v].mean(0) * DM2IN for k, v in sk['joints'].items()}
bones = sk['bones']
order = []
def visit(n):
    order.append(n)
    for k, b in bones.items():
        if b['parent'] == n: visit(k)
for k, b in bones.items():
    if b['parent'] is None: visit(k)
head = {k: J[bones[k]['head']] for k in order}; tail = {k: J[bones[k]['tail']] for k in order}
bi = {k: i for i, k in enumerate(order)}

# --- proportions of the Drum Lab figure (shoulders 7.3 in from the middle, hips to shoulders 19 in, arm 12 + 10.5 in):
# the whole body 1.12 times, the arms another 1.12 (each bone below the shoulder moves out along the arm, the skin
# between follows its weights)
SC = 7.3 / head['upperarm01.L'][0]
ARM = 22.5 / (SC * (np.linalg.norm(head['lowerarm01.L'] - head['upperarm01.L']) + np.linalg.norm(head['wrist.L'] - head['lowerarm01.L'])))
print('scale', round(SC, 3), 'arms', round(ARM, 3), 'hips to shoulders', round(SC * (head['upperarm01.L'][1] - head['upperleg01.L'][1]), 1))
P = P * SC
for k in head: head[k] = head[k] * SC; tail[k] = tail[k] * SC

W = json.load(open(f'{SRC}/default_weights.mhw'))['weights']
acc = [dict() for _ in range(len(used))]
for bn, lst in W.items():
    if bn not in bi: continue
    for vi, w in lst:
        r = remap[vi]
        if r >= 0: acc[r][bi[bn]] = acc[r].get(bi[bn], 0) + w
JN = np.zeros((len(used), 4), np.uint16); WT = np.zeros((len(used), 4), np.float32)
delta = {k: np.zeros(3) for k in order}
for side in 'LR':
    sh, el, wr = head[f'upperarm01.{side}'], head[f'lowerarm01.{side}'], head[f'wrist.{side}']
    d1, d2 = (el - sh) * (ARM - 1), (wr - el) * (ARM - 1)
    def below(n, top):
        while n is not None:
            if n == top: return True
            n = bones[n]['parent']
        return False
    for k in order:
        if below(k, f'wrist.{side}'): delta[k] = d1 + d2
        elif below(k, f'lowerarm01.{side}'): delta[k] = d1 + (d2 if k == f'lowerarm02.{side}' else 0) * 0
for k in order:
    head[k] = head[k] + delta[k]
    tail[k] = tail[k] + delta[k] + (delta[k] * 0)
# tails of the bones just above a moved joint follow it
for k in order:
    for c in order:
        if bones[c]['parent'] == k and np.any(delta[c] != delta[k]) and np.allclose(tail[k] - delta[k], head[c] - delta[c]): tail[k] = head[c]
for i, d in enumerate(acc):
    tw = sum(d.values()) or 1
    P[i] = P[i] + sum(delta[order[j]] * w / tw for j, w in d.items())
    top = sorted(d.items(), key=lambda x: -x[1])[:4]
    if not top: top = [(bi['head'], 1.0)] if vpart[i] != 'body' else [(0, 1.0)]
    s = sum(w for _, w in top)
    for k, (j, w) in enumerate(top): JN[i, k] = j; WT[i, k] = w / s

# --- colours: by the strongest bone and the height
SKIN, SHIRT, PANTS, SHOE, HAIR, EYE = (0.78, 0.55, 0.42), (0.20, 0.36, 0.62), (0.13, 0.15, 0.19), (0.88, 0.88, 0.86), (0.16, 0.11, 0.08), (0.95, 0.95, 0.95)
waist = (head['spine03'][1] + head['spine04'][1]) / 2 if 'spine04' in head else head['spine03'][1]
C = np.zeros((len(used), 3), np.float32)
eye = (J['joint-l-eye'] if 'joint-l-eye' in J else head['eye.L']) * SC if False else head['eye.L']
hc = (head['head'] + tail['head']) / 2
nk = head['neck01']
for i in range(len(used)):
    if vpart[i] == 'eye':
        side = 'L' if P[i, 0] > 0 else 'R'; ec = head[f'eye.{side}']
        d = P[i] - ec; a = np.degrees(np.arccos(max(-1, min(1, d[2] / (np.linalg.norm(d) + 1e-9)))))
        C[i] = (0.05, 0.04, 0.04) if a < 11 else (0.30, 0.20, 0.13) if a < 24 else EYE; continue
    b = order[JN[i, 0]]; y = P[i, 1]
    if b in ('head', 'jaw') or b.startswith(('temporalis', 'levator', 'oculi', 'orbicularis', 'special', 'eye')):
        q = P[i] - eye
        if (q[1] > 1.15 and P[i, 2] < eye[2] + .2) or (q[1] > 2.0) or (P[i, 2] < hc[2] - .6 and q[1] > -1.6): C[i] = HAIR; continue
    if b.startswith(('foot', 'toe')): c = SHOE
    elif b.startswith(('upperleg', 'lowerleg', 'pelvis')) or (b in ('root', 'spine05', 'spine04') and y < waist): c = PANTS
    elif b.startswith(('spine', 'clavicle', 'shoulder', 'breast', 'root', 'neck')):
        # a round neckline: lower in front, rising toward the shoulders
        q = P[i] - nk; ax = min(1, abs(q[0]) / 2.6)
        line = -1.35 + 1.0 * ax * ax - (.45 * (1 - ax) if q[2] > .4 else 0)
        c = SKIN if q[1] > line else SHIRT
    elif b.startswith('upperarm'):
        side = b[-1]; sh = head[f'upperarm01.{side}']; el = tail[f'upperarm02.{side}']
        t = np.dot(P[i] - sh, el - sh) / np.dot(el - sh, el - sh)
        c = SHIRT if t < .45 else SKIN
    else: c = SKIN
    C[i] = c

# --- normals
N = np.zeros_like(P)
fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
for k in range(3): np.add.at(N, T[:, k], fn)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12

# --- GLB
bufs, views, accs = [], [], []
def add(arr, comp, typ, target=None, minmax=False):
    data = arr.tobytes(); off = sum(len(b) for b in bufs)
    pad = (-len(data)) % 4; bufs.append(data + b'\0' * pad)
    v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: v['target'] = target
    views.append(v)
    a = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(arr), 'type': typ}
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    if comp == 5121: a['normalized'] = True
    accs.append(a); return len(accs) - 1
pos = add(P.astype(np.float32), 5126, 'VEC3', 34962, True)
col = add(np.round(C * 255).astype(np.uint8), 5121, 'VEC3', 34962)  # normals are worked out in the browser
jnt = add(JN, 5123, 'VEC4', 34962)
wgt = add(WT, 5126, 'VEC4', 34962)
idx = add(T.astype(np.uint16 if len(used) < 65535 else np.uint32).reshape(-1), 5123 if len(used) < 65535 else 5125, 'SCALAR', 34963)
ibm = np.zeros((len(order), 4, 4), np.float32)
for k, n in enumerate(order):
    m = np.eye(4, dtype=np.float32); m[:3, 3] = -head[n]; ibm[k] = m.T  # column-major
ibma = add(ibm.reshape(len(order), 16), 5126, 'MAT4')
nodes = [{'name': 'drummer', 'mesh': 0, 'skin': 0}]
for k, n in enumerate(order):
    p = bones[n]['parent']; t = head[n] - (head[p] if p else 0)
    nodes.append({'name': n, 'translation': [float(x) for x in t], 'children': [1 + bi[c] for c in order if bones[c]['parent'] == n]})
for nd in nodes[1:]:
    if not nd['children']: del nd['children']
roots = [1 + bi[n] for n in order if bones[n]['parent'] is None]
gltf = {'asset': {'version': '2.0', 'generator': 'Drum Lab build_human.py (MakeHuman CC0 assets)'},
        'scene': 0, 'scenes': [{'nodes': [0] + roots}], 'nodes': nodes,
        'meshes': [{'primitives': [{'attributes': {'POSITION': pos, 'COLOR_0': col, 'JOINTS_0': jnt, 'WEIGHTS_0': wgt}, 'indices': idx, 'material': 0}]}],
        'materials': [{'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'metallicFactor': 0, 'roughnessFactor': .75}}],
        'skins': [{'joints': [1 + k for k in range(len(order))], 'inverseBindMatrices': ibma, 'skeleton': roots[0]}],
        'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': sum(len(b) for b in bufs)}],
        'extras': {'tails': {n: [float(x) for x in tail[n]] for n in order}}}
js = json.dumps(gltf, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
bin_ = b''.join(bufs)
glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js \
    + struct.pack('<II', len(bin_), 0x004E4942) + bin_
# .txt: the GLB in base64, so every host serves it (the artifact copy does not serve .glb)
import base64
with open(OUT, 'wb') as f: f.write(base64.b64encode(glb) if OUT.endswith('.txt') else glb)
print('vertices', len(used), 'triangles', len(T), 'bones', len(order), 'bytes', 12 + 16 + len(js) + len(bin_))
print('height (in)', round(P[:, 1].max() - P[:, 1].min(), 1), 'shoulders', head['upperarm01.L'].round(2), head['upperarm01.R'].round(2))
