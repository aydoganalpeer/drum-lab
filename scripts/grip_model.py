"""For scripts/grip.py: load media/drummer.txt (GLB in base64): rest bone heads, tails, parents, skin; forward kinematics and skinning for
bones without rest rotation (local rotation only, offsets from the parent's head)."""
import base64, json, struct
import numpy as np

def load(path):
    b = base64.b64decode(open(path).read().strip())
    jl = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + jl]); bin0 = 20 + jl + 8
    def acc(i):
        a = js['accessors'][i]; v = js['bufferViews'][a['bufferView']]
        n = {'VEC3': 3, 'VEC4': 4, 'SCALAR': 1}[a['type']]; dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
        return np.frombuffer(b[bin0 + v['byteOffset']: bin0 + v['byteOffset'] + v['byteLength']], dt)[:a['count'] * n].reshape(a['count'], n) if n > 1 else np.frombuffer(b[bin0 + v['byteOffset']: bin0 + v['byteOffset'] + v['byteLength']], dt)[:a['count']]
    pr = js['meshes'][0]['primitives'][0]
    pos = acc(pr['attributes']['POSITION']).astype(float); J = acc(pr['attributes']['JOINTS_0']).astype(int); W = acc(pr['attributes']['WEIGHTS_0']).astype(float)
    idx = acc(pr['indices']).reshape(-1, 3)
    joints = js['skins'][0]['joints']; nodes = js['nodes']
    names = [nodes[n]['name'] for n in joints]; ni = {n: i for i, n in enumerate(joints)}
    parent = [-1] * len(joints)
    for i, n in enumerate(joints):
        for c in nodes[n].get('children', []):
            if c in ni: parent[ni[c]] = i
    off = np.array([nodes[n].get('translation', [0, 0, 0]) for n in joints], float)
    head = np.zeros_like(off)
    order = []
    def visit(i):
        order.append(i)
        for k in range(len(joints)):
            if parent[k] == i: visit(k)
    for i in range(len(joints)):
        if parent[i] < 0: visit(i)
    for i in order: head[i] = off[i] + (head[parent[i]] if parent[i] >= 0 else 0)
    tails = js['extras']['tails']
    tail = np.array([tails.get(n, head[i] + [0, .5, 0]) for i, n in enumerate(names)], float)
    return dict(pos=pos, J=J, W=W, idx=idx, names=names, bi={n: i for i, n in enumerate(names)}, parent=parent, head=head, tail=tail, order=order, col=acc(pr['attributes']['COLOR_0']))

def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])
def qaxis(ax, ang):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); s = np.sin(ang / 2); return np.array([ax[0] * s, ax[1] * s, ax[2] * s, np.cos(ang / 2)])
def qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def fk(M, local, root=None):
    """local: {bone index: quaternion}; returns world rotation matrices and heads (the rest pose elsewhere)"""
    n = len(M['names']); R = np.zeros((n, 3, 3)); H = np.zeros((n, 3))
    for i in M['order']:
        p = M['parent'][i]; L = qmat(local[i]) if i in local else np.eye(3)
        if p < 0: R[i] = L; H[i] = M['head'][i]
        else: R[i] = R[p] @ L; H[i] = H[p] + R[p] @ (M['head'][i] - M['head'][p])
    return R, H

def skin(M, R, H, vids):
    v = M['pos'][vids]; J = M['J'][vids]; W = M['W'][vids]; out = np.zeros_like(v)
    for k in range(4):
        j = J[:, k]; w = W[:, k][:, None]
        out += w * (np.einsum('nij,nj->ni', R[j], v - M['head'][j]) + H[j])
    return out
