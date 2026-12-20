/* The drummer in 3D (Alper 15 Dec 2026: "animations that look like a real person"): a lit, skinned human (the
   MakeHuman base mesh, skeleton and weights, all CC0; built by scripts/build_human.py into media/drummer.txt, a GLB in base64) posed
   every frame from the same joints the 2D figure computes (MOE: shoulder, elbow, wrist, grip, stick ends, in inches,
   the player's right +x). Here the drummer's right is -x (a right-handed world), so every point goes through X().
   Bones have no rest rotation: a bone is aimed by turning its rest direction onto the wanted one, in world space, and
   its local turn is its parent's world turn undone. */
import * as THREE from './three.module.min.js';

const X = q => new THREE.Vector3(-q[0], q[1], q[2]);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ---- the model file (our own GLB: positions, normals, colours, joints, weights, a bone tree with offsets only)
let MODEL = null;
// the app's wait between heavy steps (Drum Lab rule 1: the sound never waits for the screen): the app makes it wait
// while something plays and hands the sound ahead first; without it a step follows at once
let YIELD = () => Promise.resolve();
export function setYield(f) { YIELD = f }
async function loadModel(url) {
  const txt = (await (await fetch(url)).text()).trim(); await YIELD();
  const b = atob(txt), u8 = new Uint8Array(b.length); await YIELD();
  for (let i = 0; i < b.length; i++) { u8[i] = b.charCodeAt(i); if ((i & 262143) === 262143) await YIELD() }
  const buf = u8.buffer, dv = new DataView(buf);
  const jl = dv.getUint32(12, true), js = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl)));
  const bin = 20 + jl + 8;
  const acc = i => {
    const a = js.accessors[i], v = js.bufferViews[a.bufferView], n = { VEC3: 3, VEC4: 4, SCALAR: 1, MAT4: 16 }[a.type];
    const T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array, 5121: Uint8Array }[a.componentType];
    return new T(buf.slice(bin + v.byteOffset, bin + v.byteOffset + v.byteLength), 0, a.count * n);
  };
  const pr = js.meshes[0].primitives[0], g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(acc(pr.attributes.POSITION), 3));
  g.setAttribute('color', new THREE.BufferAttribute(acc(pr.attributes.COLOR_0), 3, js.accessors[pr.attributes.COLOR_0].normalized));
  g.setAttribute('skinIndex', new THREE.BufferAttribute(acc(pr.attributes.JOINTS_0), 4));
  g.setAttribute('skinWeight', new THREE.BufferAttribute(acc(pr.attributes.WEIGHTS_0), 4));
  g.setIndex(new THREE.BufferAttribute(acc(pr.indices), 1)); await YIELD();
  g.computeVertexNormals(); await YIELD();
  const joints = js.skins[0].joints, nodes = js.nodes;
  return { g, joints, nodes, tails: js.extras.tails };
}

// ---- one drummer (bones are per figure; the geometry is shared)
function drummer(M) {
  const bones = {}, list = [];
  M.joints.forEach(ni => { const n = M.nodes[ni], b = new THREE.Bone(); b.name = n.name; b.position.fromArray(n.translation || [0, 0, 0]); bones[n.name] = b; list.push(b) });
  M.joints.forEach(ni => (M.nodes[ni].children || []).forEach(c => bones[M.nodes[ni].name].add(bones[M.nodes[c].name])));
  const root = list.find(b => !b.parent);
  // skin and cloth: a soft sheen at grazing angles (velvety, as skin and cotton look), little specular
  const mesh = new THREE.SkinnedMesh(M.g, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .62, metalness: 0, sheen: .15, sheenRoughness: .6,
    sheenColor: new THREE.Color(0xffd2bf), specularIntensity: .35, side: THREE.DoubleSide }));
  mesh.add(root); mesh.bind(new THREE.Skeleton(list)); mesh.frustumCulled = false;
  // rest positions in the world (the mesh sits at the origin, no rotation)
  const restHead = {}, restDir = {};
  root.updateMatrixWorld(true);
  list.forEach(b => { restHead[b.name] = new THREE.Vector3().setFromMatrixPosition(b.matrixWorld) });
  list.forEach(b => { const t = M.tails[b.name]; restDir[b.name] = t ? V3(...t).sub(restHead[b.name]).normalize() : V3(0, 1, 0) });
  return { mesh, bones, list, root, restHead, restDir };
}

// world rotation of each bone, set top-down; a bone left alone keeps its parent's
function poser(D) {
  const wq = null, tq = new THREE.Quaternion();
  // the parent's real world turn, from the scene graph (bones in between that were left alone count too)
  const parentQ = b => b.parent.getWorldQuaternion(tq).clone();
  function reset() { D.list.forEach(b => b.quaternion.identity()) }
  function setWorld(name, q) { const b = D.bones[name]; b.quaternion.copy(parentQ(b).invert().multiply(q)) }
  function follow(name) { D.bones[name].quaternion.identity() }
  function aim(name, dir, roll, to) { // turn the bone's rest direction (or the rest line to joint 'to') onto dir (world)
    const r0 = to ? D.restHead[to].clone().sub(D.restHead[name]).normalize() : D.restDir[name];
    const q = new THREE.Quaternion().setFromUnitVectors(r0, dir.clone().normalize());
    if (roll) q.premultiply(new THREE.Quaternion().setFromAxisAngle(dir.clone().normalize(), roll));
    setWorld(name, q);
  }
  function headPos(name) { D.bones[name].updateWorldMatrix(true, false); return new THREE.Vector3().setFromMatrixPosition(D.bones[name].matrixWorld) }
  return { reset, setWorld, follow, aim, headPos, wq };
}

// two joints: where the middle joint goes between a and the target t, bending toward the pole
function ik2(a, t, la, lb, pole) {
  const d = t.clone().sub(a), n = Math.min(d.length(), la + lb - 1e-3), u = d.clone().normalize();
  const x = (la * la - lb * lb + n * n) / (2 * n), h = Math.sqrt(Math.max(0, la * la - x * x));
  const p = pole.clone().sub(a); p.sub(u.clone().multiplyScalar(p.dot(u))).normalize();
  return a.clone().add(u.multiplyScalar(x)).add(p.multiplyScalar(h));
}

// ---- the kit and the room: the standard kit of the lessons (LES's KIT in index.html, inches, the snare head's centre
// at the origin); pedals as in LES (kick under the right foot, hi-hat under the left; boards turn about the heel)
const N3 = a => { const l = Math.hypot(...a); return a.map(v => v / l) };
const FL = -24, HZ = -8.4, BLN = 11.6;
const KIT3 = {
  snare: { c: [0, 0, 0], n: [0, 1, 0], r: 7, d: 5.5 },
  kick: { c: [9, -13, 7.5], n: [0, 0, -1], r: 11, d: 16, kick: true },
  tom: { c: [3.5, 10, 10], n: N3([-.08, .9, -.42]), r: 6, d: 8 },
  ftom: { c: [21, .5, -3], n: [0, 1, 0], r: 8, d: 14 },
  ride: { c: [22, 14, 9], n: N3([-.18, 1, -.22]), r: 10.5 },
  crash: { c: [-12, 25, 14], n: N3([.2, 1, -.3]), r: 8.5 },
};
const HH3 = { c: [-11.5, 8.5, 3], r: 7 }, PX = { 1: 9.4, '-1': -10.2 }, AXLE = [9.4, FL + 7.2, 4.6];
function kit(scene) {
  // all two-sided: the mirrored views turn the faces round
  const DS = THREE.DoubleSide, S = {}, metal = new THREE.MeshStandardMaterial({ color: 0xc4c7cf, metalness: .45, roughness: .35, side: DS });
  const shell = new THREE.MeshPhysicalMaterial({ color: 0x55607a, metalness: .25, roughness: .4, clearcoat: .7, clearcoatRoughness: .25, side: DS }); // lacquered
  const headM = new THREE.MeshStandardMaterial({ color: 0xeeeeea, roughness: .55, side: DS });
  const brass = new THREE.MeshStandardMaterial({ color: 0xe2bd66, metalness: .2, roughness: .42, side: DS });
  const dark = new THREE.MeshStandardMaterial({ color: 0x26262b, roughness: .8, side: DS });
  const reso = new THREE.MeshStandardMaterial({ color: 0x202026, roughness: .6, side: DS });
  const plate = new THREE.MeshStandardMaterial({ color: 0x8a8a94, metalness: .5, roughness: .4, side: DS });
  const felt = new THREE.MeshStandardMaterial({ color: 0xece6d8, roughness: .9, side: DS });
  const rod = (a, b, r, m) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 10), m); c.set = (a, b) => { const A = X(a), B = X(b), d = B.clone().sub(A);
    c.scale.set(1, Math.max(.01, d.length()), 1); c.position.copy(A.add(B).multiplyScalar(.5)); c.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()) }; c.set(a, b); return c };
  // the floor: a soft pool of light that fades out, so no edge shows in any view
  const fc = document.createElement('canvas'); fc.width = fc.height = 256;
  const fg = fc.getContext('2d'), gr = fg.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(58,58,66,1)'); gr.addColorStop(.55, 'rgba(44,44,51,.9)'); gr.addColorStop(1, 'rgba(30,30,34,0)');
  fg.fillStyle = gr; fg.fillRect(0, 0, 256, 256);
  const ft = new THREE.CanvasTexture(fc); ft.colorSpace = THREE.SRGBColorSpace;
  const floor = new THREE.Mesh(new THREE.CircleGeometry(80, 64), new THREE.MeshBasicMaterial({ map: ft, transparent: true, depthWrite: false, side: DS }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = FL; scene.add(floor);
  // drums: shell, batter head (white), bottom or front head, rims; turned onto the drum's normal
  const drum = o => { const g = new THREE.Group();
    const sh = new THREE.Mesh(new THREE.CylinderGeometry(o.r, o.r, o.d - .2, 48, 1, true), shell); sh.position.y = -o.d / 2; g.add(sh);
    const hd = new THREE.Mesh(new THREE.CircleGeometry(o.r - .05, 48), headM); hd.rotation.x = -Math.PI / 2; hd.position.y = .01; g.add(hd);
    const bt = new THREE.Mesh(new THREE.CircleGeometry(o.r - .05, 48), o.kick ? reso : dark); bt.rotation.x = Math.PI / 2; bt.position.y = -o.d - .01; g.add(bt);
    [0, -o.d].forEach(y => { const r = new THREE.Mesh(new THREE.TorusGeometry(o.r + .05, .22, 8, 48), metal); r.rotation.x = Math.PI / 2; r.position.y = y; g.add(r) });
    g.quaternion.setFromUnitVectors(V3(0, 1, 0), X(o.n).normalize()); g.position.copy(X(o.c)); return g };
  const cymbal = (r, n) => { const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.CylinderGeometry(1.8, r, .3, 48, 1, true), brass));
    const bell = new THREE.Mesh(new THREE.SphereGeometry(1.9, 24, 8, 0, 2 * Math.PI, 0, Math.PI / 2), brass); bell.scale.y = .45; bell.position.y = .1; g.add(bell);
    if (n) g.quaternion.setFromUnitVectors(V3(0, 1, 0), X(n).normalize()); return g };
  const piece = (k, ...m) => { const g = new THREE.Group(); m.forEach(x => g.add(x)); scene.add(g); S[k] = g; return g };
  const D = Math.PI / 180, ring3 = (n, f) => Array.from({ length: n }, (_, i) => f(i));
  const K = KIT3;
  piece('snare', drum(K.snare), rod([0, -K.snare.d - .2, 0], [0, -10, 0], .35, metal),
    ...ring3(3, i => { const a = i * 120 * D; return rod([0, -10, 0], [7 * Math.sin(a), FL, 7 * Math.cos(a)], .25, metal) }));
  piece('kick', drum(K.kick), ...[-1, 1].map(s => rod([K.kick.c[0] + s * 8, K.kick.c[1] - 5, K.kick.c[2] + 4], [K.kick.c[0] + s * 12, FL, K.kick.c[2] + 7], .3, metal)));
  piece('tom', drum(K.tom), rod([K.tom.c[0] - K.tom.n[0] * K.tom.d, K.tom.c[1] - K.tom.n[1] * K.tom.d, K.tom.c[2] - K.tom.n[2] * K.tom.d], [K.tom.c[0] + 1, -2, K.tom.c[2] + 4], .45, metal));
  piece('ftom', drum(K.ftom), ...[30, 150, 270].map(a => rod([K.ftom.c[0] + (K.ftom.r + .4) * Math.sin(a * D), -3, K.ftom.c[2] + (K.ftom.r + .4) * Math.cos(a * D)],
    [K.ftom.c[0] + (K.ftom.r + 2) * Math.sin(a * D), FL, K.ftom.c[2] + (K.ftom.r + 2) * Math.cos(a * D)], .3, metal)));
  ['ride', 'crash'].forEach(k => { const o = K[k], c = cymbal(o.r, o.n); c.position.copy(X(o.c));
    piece(k, c, rod([o.c[0], o.c[1] - .5, o.c[2]], [o.c[0] + (k === 'ride' ? 3 : -2), FL, o.c[2] + 4], .35, metal)) });
  // hi-hat: the bottom cymbal fixed, the top one at the height the left foot gives it (st.hhTop)
  const hc = HH3.c, hTop = cymbal(HH3.r), hBot = cymbal(HH3.r); hBot.rotation.x = Math.PI; hBot.position.copy(X([hc[0], hc[1] - .7, hc[2]]));
  piece('hh', hTop, hBot, rod([hc[0], FL + 3, hc[2]], [hc[0], hc[1] + 1.4, hc[2]], .3, metal),
    ...ring3(3, i => { const a = (i * 120 + 30) * D; return rod([hc[0], FL + 5, hc[2]], [hc[0] + 6 * Math.sin(a), FL, hc[2] + 6 * Math.cos(a)], .25, metal) }));
  S.hhTop = y => hTop.position.copy(X([hc[0], y, hc[2]]));
  // pedals: a base plate, the board (moved by set()), the kick's beater on its axle, the hi-hat's pull rod
  [1, -1].forEach(s => { const x = PX[s], z1 = s > 0 ? 5.4 : 3.6;
    const base = new THREE.Mesh(new THREE.BoxGeometry(4.4, .5, z1 - HZ + 1.4), plate); base.position.copy(X([x, FL + .25, (HZ - 1.4 + z1) / 2]));
    const board = new THREE.Mesh(new THREE.BoxGeometry(3.6, .55, BLN), plate), parts = [base, board];
    let link, beat, ball;
    if (s > 0) { parts.push(...[-1.9, 1.9].map(dx => rod([x + dx, FL, AXLE[2]], [x + dx, AXLE[1], AXLE[2]], .32, metal)));
      link = rod([0, 0, 0], [0, 1, 0], .18, metal); beat = rod([0, 0, 0], [0, 1, 0], .2, metal); ball = new THREE.Mesh(new THREE.SphereGeometry(.95, 16, 12), felt); parts.push(link, beat, ball) }
    else { link = rod([0, 0, 0], [0, 1, 0], .22, metal); parts.push(link) }
    const g = piece(s > 0 ? 'pedR' : 'pedL', ...parts);
    g.set = p => { // p: {at0 (heel end of the board, top face), a (board angle), bb (beater ball, kick)}
      const a = p.a, u = [0, Math.sin(a), Math.cos(a)], o = [0, Math.cos(a), -Math.sin(a)], at = (d, k) => [x, p.at0[1] + d * u[1] + k * o[1], p.at0[2] + d * u[2] + k * o[2]];
      board.position.copy(X(at(BLN / 2, -.275))); board.rotation.set(-a, 0, 0);
      const end = at(BLN, 0);
      if (s > 0) { link.set(end, [x, AXLE[1] - .4, AXLE[2] - 1]); beat.set(AXLE, p.bb); ball.position.copy(X(p.bb)) }
      else link.set(end, [hc[0], FL + 4.5, hc[2]]);
    };
    g.beater = on => { if (beat) beat.visible = ball.visible = on };
  });
  // throne: the seat, the post down to its three feet on the floor
  const seat = new THREE.Mesh(new THREE.CylinderGeometry(7.5, 7.2, 3, 32), dark), post = rod([0, 0, 0], [0, 1, 0], .8, metal), feet = [0, 1, 2].map(() => rod([0, 0, 0], [0, 1, 0], .45, metal));
  const th = piece('throne', seat, post, ...feet);
  th.set = (y, z) => { seat.position.copy(X([0, y - 1.5, z])); post.set([0, y - 3, z], [0, FL + 5, z]);
    feet.forEach((f, i) => { const a = i * 120 * D; f.set([0, FL + 5, z], [9 * Math.sin(a), FL, z + 9 * Math.cos(a)]) }) };
  return S;
}
function stick() {
  // a real drumstick's shape (turned: round butt, straight body, a taper into a thin neck, an oval tip), 16 in, with
  // a faint wood grain along it
  const pr = [[0, 0], [.2, .02], [.27, .08], [.29, .3], [.29, 11.6], [.28, 12.6], [.24, 13.7], [.18, 14.7], [.135, 15.25], [.15, 15.45], [.19, 15.68],
    [.18, 15.86], [.12, 15.96], [0, 16]].map(([r, y]) => new THREE.Vector2(r, y));
  const gc = document.createElement('canvas'); gc.width = 64; gc.height = 512; const gg = gc.getContext('2d');
  gg.fillStyle = '#e8c999'; gg.fillRect(0, 0, 64, 512);
  for (let i = 0; i < 46; i++) { const x = Math.random() * 64, w = .6 + Math.random() * 1.6; gg.fillStyle = `rgba(150,105,55,${.06 + Math.random() * .12})`; gg.fillRect(x, 0, w, 512) }
  const tex = new THREE.CanvasTexture(gc); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = THREE.RepeatWrapping;
  const wood = new THREE.MeshStandardMaterial({ map: tex, roughness: .5, side: THREE.DoubleSide });
  const geo = new THREE.LatheGeometry(pr, 20), body = new THREE.Mesh(geo, wood), g = new THREE.Group(); g.add(body);
  g.userData = { body };
  /* motion blur (Alper 20 Dec 2026: "hâlâ kare kare", while the phone drew 60 frames a second without a miss): a fast stick
     moves up to 3 cm from one frame to the next and, drawn sharp, is seen as separate positions; a camera blurs it (the
     sticks in the teacher's video are a smear when they move). So between where the stick was a frame ago and where it is,
     faint copies of it, fainter the older they are; only when it moved more than 0.25 in at the tip within one frame. */
  const NB = 6, ghosts = [];
  for (let k = 0; k < NB; k++) {
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: .5, side: THREE.DoubleSide, transparent: true, opacity: .42 * (k + 1) / (NB + 1), depthWrite: false }));
    m.visible = false; m.renderOrder = 1; g.add(m); ghosts.push(m);
  }
  const place = (o, butt, tip) => { const d = tip.clone().sub(butt), L = d.length(); o.scale.set(1, L / 16, 1); o.position.copy(butt); o.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()) };
  let pb = null, pt = null, pn = 0;
  g.set = (butt, tip) => { // from butt to tip (three coordinates)
    const n = performance.now();
    if (pt && pt.distanceToSquared(tip) < 1e-10 && pb.distanceToSquared(butt) < 1e-10) { if (n - pn > 30) ghosts.forEach(m => m.visible = false); pn = n; return } // the same pose again (a second view, or standing still)
    const moved = pt ? pt.distanceTo(tip) : 0, show = !!pt && moved > .25 && n - pn < 120 && !window.__dlStill;
    ghosts.forEach((m, k) => { m.visible = show; if (show) { const f = (k + 1) / (NB + 1); place(m, pb.clone().lerp(butt, f), pt.clone().lerp(tip, f)) } });
    place(body, butt, tip); pb = butt.clone(); pt = tip.clone(); pn = n;
  };
  g.blur = () => ghosts.filter(m => m.visible).length;   // test hook
  return g;
}

// ---- a figure: a renderer on a canvas, the drummer, the kit. pose(state) puts the drummer and the kit in place;
// render(o) draws the Moeller figure's front and side views, view(c) one lesson view with the 2D view's own camera.
// The app shares one renderer between all its figures (stage(): one WebGL context, each figure copies the picture into
// its 2D canvas and draws its notes over it); create(canvas) makes a separate one (the video tool).
let STAGE = null;
// The stage's canvas sits in the page, out of sight (Alper 20 Dec 2026: "ders animasyonları kare kare takılıyor"): on iOS 17
// and later, drawImage from a WebGL canvas that is not in the document is very slow, and fast once it is added to it
// (WebKit bug 266181). Every figure copies this canvas every frame.
export function stage(base) {
  if (STAGE) return STAGE;
  const c = document.createElement('canvas'); c.className = 'stage3'; c.setAttribute('aria-hidden', 'true');
  c.style.cssText = 'position:fixed;left:0;top:0;width:1px;height:1px;opacity:0;pointer-events:none;z-index:-1';
  (document.body || document.documentElement).appendChild(c);
  return STAGE = create(c, base);
}
export async function create(canvas, base) {
  if (!MODEL) MODEL = loadModel(base + 'media/drummer.txt');
  const M = await MODEL, D = drummer(M), P = poser(D);
  // the grip (scripts/grip.py, on this mesh): each hand's finger and thumb turns round the stick, the stick's line in
  // the hand (a point at the fulcrum from the wrist, the direction butt -> tip) and the back of the hand, at rest
  let GR = null;
  try { const g = window.__dlGripData || await (await fetch(base + 'media/grip.json')).json();
    GR = {}; ['R', 'L'].forEach(s => { const o = g[s]; GR[s] = { p: V3(...o.p), u: V3(...o.u).normalize(), back: V3(...o.back), rot: Object.entries(o.rot).map(([n, q]) => [n, new THREE.Quaternion(...q)]) } });
  } catch (e) { GR = null }
  await YIELD();
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: !!window.__dlStill });
  R.outputColorSpace = THREE.SRGBColorSpace; R.setClearColor(0x1b1b1f, 1); R.autoClear = false;
  R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.0; // film-like light and colour
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xf4f1ea, 0x2a2a33, 1.0));
  const key = new THREE.DirectionalLight(0xffffff, 2.1); key.position.set(-30, 60, 70); scene.add(key);
  const rim = new THREE.DirectionalLight(0xbfd6ff, .9); rim.position.set(40, 30, -60); scene.add(rim);
  const fill = new THREE.DirectionalLight(0xffffff, .55); fill.position.set(70, 25, 10); scene.add(fill);
  // everything that is drawn sits in one group: mirrored (scale x -1) for the mirror view, so three.js turns the faces
  // and the normals round with it
  const world = new THREE.Group(); scene.add(world);
  world.add(D.mesh);
  const K = kit(world), sR = stick(), sL = stick(); world.add(sR, sL);
  // wristbands: right orange, left pink, the app's hand colours (sweatbands, like many drummers wear)
  const band = c => { const m = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.26, 1.5, 28), new THREE.MeshStandardMaterial({ color: c, roughness: .92, side: THREE.DoubleSide })); world.add(m); return m };
  const bands = { R: band(0xff7a1a), L: band(0xe0479e) };
  const camF = new THREE.PerspectiveCamera(34, 1, 1, 400), camS = new THREE.PerspectiveCamera(30, 1, 1, 400);
  const camP = new THREE.PerspectiveCamera(), camO = new THREE.OrthographicCamera();
  // hand frames at rest: forward (wrist to the middle knuckle), across (pinky to index), palm normal
  const hand = {};
  ['R', 'L'].forEach(s => {
    const w = D.restHead['wrist.' + s], m = D.restHead['finger3-1.' + s], ix = D.restHead['finger2-1.' + s], pk = D.restHead['finger5-1.' + s];
    const f = m.clone().sub(w).normalize(), ac = ix.clone().sub(pk); ac.sub(f.clone().multiplyScalar(ac.dot(f))).normalize();
    hand[s] = { f, ac, n: new THREE.Vector3().crossVectors(f, ac).normalize(), grip: m.clone().sub(w).length() * .78 };
  });
  const spine0 = D.restHead['upperarm01.L'].clone().add(D.restHead['upperarm01.R']).multiplyScalar(.5).sub(D.restHead['upperleg01.L'].clone().add(D.restHead['upperleg01.R']).multiplyScalar(.5));
  const hipMid0 = D.restHead['upperleg01.L'].clone().add(D.restHead['upperleg01.R']).multiplyScalar(.5);
  const rootRest = D.restHead[D.root.name];
  const lenOf = (a, b) => D.restHead[a].distanceTo(D.restHead[b]);
  const LA = lenOf('upperarm01.R', 'lowerarm01.R'), LB = lenOf('lowerarm01.R', 'wrist.R');
  const LT = lenOf('upperleg01.R', 'lowerleg01.R'), LS = lenOf('lowerleg01.R', 'foot.R');
  const scaleQ = (q, k) => { const w = Math.max(-1, Math.min(1, q.w)), an = 2 * Math.acos(w), sn = Math.sqrt(1 - w * w); // the same turn, k times as far
    return sn < 1e-6 ? q.clone() : new THREE.Quaternion().setFromAxisAngle(V3(q.x / sn, q.y / sn, q.z / sn), an * k) };
  function frameQ(f0, n0, a0, f, n, a) { // the turn that takes the rest frame onto the wanted one
    const m0 = new THREE.Matrix4().makeBasis(f0, n0, a0), m1 = new THREE.Matrix4().makeBasis(f, n, a);
    return new THREE.Quaternion().setFromRotationMatrix(m1.multiply(m0.transpose()));
  }
  const wristAt = {}, gripAt = {}, poleAt = {}, openAt = {}, tipAt = {}, G3At = {};
  // fingers round the stick: the index's first joint under it, the others loosely, the thumb along it
  function curls(s, f = 1) { // f: 1 round the stick, less for a relaxed empty hand
    const H = hand[s], c = (b, ang) => { const bn = D.bones[b]; if (bn) bn.quaternion.copy(new THREE.Quaternion().setFromAxisAngle(H.ac, ang * f * (s === 'R' ? 1 : -1))) };
    [['2', [.65, 1.25, .7]], ['3', [.85, 1.25, .75]], ['4', [.95, 1.2, .75]], ['5', [1.05, 1.15, .7]]].forEach(([k, a3]) => a3.forEach((g, j) => c(`finger${k}-${j + 1}.${s}`, g)));
    c(`finger1-2.${s}`, .25); c(`finger1-3.${s}`, .2);
  }
  // where the stick goes through the curled hand, from the wrist, in the rest frame: between the thumb's base joint and
  // the index finger's knuckle, so it lies in the hand (from between thumb and index finger out under the heel), not
  // in the fingertips
  P.reset(); ['R', 'L'].forEach(s => { curls(s); D.mesh.updateMatrixWorld(true);
    const ip = P.headPos('finger2-1.' + s), th = P.headPos('finger1-2.' + s), w = D.restHead['wrist.' + s];
    hand[s].gp = ip.clone().add(th).multiplyScalar(.5).sub(w) });
  P.reset();
  const ALL = ['snare', 'kick', 'tom', 'ftom', 'hh', 'ride', 'crash', 'pedR', 'pedL'];
  function pose(st) {
    P.reset(); D.list.forEach(b => b.scale.set(1, 1, 1));
    // what shows: the lessons say it (st.show); the Moeller figure has the snare and, for grooves, the hi-hat
    const show = st.show || { snare: true, hh: !!st.hh, body: true };
    ALL.forEach(k => { K[k].visible = !!show[k] });
    const body = show.body !== false, sticks = body && st.sticks !== false;
    D.mesh.visible = body; sR.visible = sL.visible = sticks; bands.R.visible = bands.L.visible = body;
    K.hhTop(st.hhTop != null ? st.hhTop : 8.33);
    if (st.ped) [1, -1].forEach(k => { if (st.ped[k]) K[k > 0 ? 'pedR' : 'pedL'].set(st.ped[k]) });
    K.pedR.beater(show.kick !== false);
    // trunk: the hips on the throne, the spine leaning onto the shoulders of the 2D figure
    const hip = X(st.hip), shm = X(st.shoulders), q = new THREE.Quaternion().setFromUnitVectors(spine0.clone().normalize(), shm.clone().sub(hip).normalize());
    // the body turned about the hips (the lessons' 'yaw' step); the rig's turn is the other way round in this world
    if (st.yaw) q.premultiply(new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), -st.yaw));
    D.root.position.copy(hip.clone().sub(hipMid0.clone().sub(rootRest).applyQuaternion(q)));
    P.setWorld(D.root.name, q);
    // head a little down, toward the snare
    // and a little nod with the beat (st.head, radians; index.html's nod)
    P.setWorld('neck01', new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), .18 + (st.head || 0)).multiply(q));
    // arms: the hand along the stick, palm turned down and in (American grip, 45 deg); the wrist where that puts the
    // grip on the stick; the elbow toward the 2D figure's elbow
    [['R', st.R, -1], ['L', st.L, 1]].forEach(([s, A, inw]) => {
      let butt = X(A.butt), tip = X(A.tip); const sd = tip.clone().sub(butt).normalize(), Gp = X(A.G);
      // American grip, the back of the hand up and out 45 deg; the stick lies in the hand as the grip has it, the wrist
      // where that puts the fulcrum on the grip point. Without the grip data: the older hand frame below.
      // the palm down and in (70 deg from down: American grip, toward French), for both hands alike: H.n is the back of the right hand but the palm of the left
      // one (mirror hands), so the right hand's H.n goes up and out
      const PA = 70 * Math.PI / 180, pw = V3(0, -Math.cos(PA), 0).add(V3(-inw * Math.sin(PA), 0, 0));
      pw.sub(sd.clone().multiplyScalar(pw.dot(sd))).normalize();
      const f = sd.clone().multiplyScalar(Math.cos(.42)).add(pw.clone().multiplyScalar(Math.sin(.42))).normalize();
      let n = pw.clone().multiplyScalar(s === 'R' ? -1 : 1); n = n.sub(f.clone().multiplyScalar(n.dot(f))).normalize();
      const H = hand[s], a = new THREE.Vector3().crossVectors(f, n).normalize().multiplyScalar(Math.sign(H.ac.dot(new THREE.Vector3().crossVectors(H.f, H.n))) || 1);
      let qh = frameQ(H.f, H.n, H.ac, f, n, a), wristT = Gp.clone().sub(H.gp.clone().applyQuaternion(qh));
      const gr = GR && GR[s];
      P.follow('clavicle.' + s); P.follow('shoulder01.' + s);
      // the shoulder follows the arm a little as the wrist rises (A.so, inches, from index.html's arm): the collarbone turns
      if (A.so && (A.so[1] || A.so[2])) {
        const c0 = P.headPos('clavicle.' + s), u0 = P.headPos('upperarm01.' + s), l0 = u0.clone().sub(c0).normalize();
        const turn = new THREE.Quaternion().setFromUnitVectors(l0, u0.add(X(A.so)).sub(c0).normalize());
        P.setWorld('clavicle.' + s, turn.multiply(D.bones['clavicle.' + s].getWorldQuaternion(new THREE.Quaternion()))); P.follow('shoulder01.' + s);
      }
      const S0 = P.headPos('upperarm01.' + s);
      if (gr) {
        // American grip: the back of the hand 45 deg between up and out; the elbow 15 deg further out than the 2D
        // figure's, about the shoulder-wrist line. Both stay put, so the wrist itself bends as the stick goes up and down.
        const b0 = gr.back.clone().sub(gr.u.clone().multiplyScalar(gr.back.dot(gr.u))).normalize(), w0 = new THREE.Vector3().crossVectors(gr.u, b0);
        const RA = 25 * Math.PI / 180; // back of the hand 25° from up, toward the outside (American grip, as in the photos)
        const qOf = dir => { const bw = V3(0, Math.cos(RA), 0).add(V3(inw * Math.sin(RA), 0, 0)); bw.sub(dir.clone().multiplyScalar(bw.dot(dir))).normalize();
          return frameQ(gr.u, b0, w0, dir, bw, new THREE.Vector3().crossVectors(dir, bw)) };
        // The hand turns about the wrist with its stick (the 2D figure turns the stick about the grip point, so its
        // forearm would go up and down instead of the wrist bending): the wrist sits where the fulcrum is the 2D grip
        // point when the stick is neutral to the forearm (6 deg below its line); then the stick's pitch is found again so
        // that its tip is where the 2D figure has it (the strokes land as before).
        const TL = tip.distanceTo(Gp), FL = Gp.distanceTo(butt), hz = V3(sd.x, 0, sd.z).normalize();
        const dirOf = ph => hz.clone().multiplyScalar(Math.cos(ph)).add(V3(0, Math.sin(ph), 0));
        const fd = X(A.W).sub(X(A.E)).normalize(), phN = Math.asin(Math.max(-1, Math.min(1, fd.y))) - 6 * Math.PI / 180;
        const W3 = Gp.clone().sub(gr.p.clone().applyQuaternion(qOf(dirOf(phN)))), ty = tip.y;
        let ph = Math.asin(Math.max(-1, Math.min(1, sd.y))), G3 = Gp;
        for (let k = 0; k < 6; k++) { G3 = W3.clone().add(gr.p.clone().applyQuaternion(qOf(dirOf(ph)))); ph = Math.asin(Math.max(-1, Math.min(1, (ty - G3.y) / TL))) }
        const dir = dirOf(ph); qh = qOf(dir); G3 = W3.clone().add(gr.p.clone().applyQuaternion(qh));
        butt = G3.clone().sub(dir.clone().multiplyScalar(FL)); tip = G3.clone().add(dir.clone().multiplyScalar(TL)); wristT = W3;
        poleAt[s] = X(A.E).sub(S0).applyAxisAngle(W3.clone().sub(S0).normalize(), 15 * Math.PI / 180 * -inw).add(S0);
        openAt[s] = Math.max(0, Math.min(1, (ph - phN) / .6)); tipAt[s] = Math.abs(tip.y - ty); G3At[s] = G3;
      }
      wristAt[s] = wristT; gripAt[s] = gr && { q: qh.clone(), p: gr.p, G: G3At[s] }; if (!gr) poleAt[s] = null;
      const el = ik2(S0, wristT, LA, LB, poleAt[s] || X(A.E));
      P.aim('upperarm01.' + s, el.clone().sub(S0), 0, 'lowerarm01.' + s); P.follow('upperarm02.' + s);
      const E0 = P.headPos('lowerarm01.' + s); P.aim('lowerarm01.' + s, wristT.clone().sub(E0), 0, 'wrist.' + s); P.follow('lowerarm02.' + s);
      P.setWorld('wrist.' + s, qh);
      // the grip; squeezed (tight) further, and as the tip rises the back three fingers ease off (they close again into the
      // stroke); 22 % since 20 Dec 2026 (14 before): in a teacher's video they open visibly as the stick pivots up
      if (gr && sticks) { const k = st.tight && s === 'R' ? 1.15 : 1, ko = 1 - .22 * (openAt[s] || 0);
        gr.rot.forEach(([n, q]) => { const b = D.bones[n]; if (!b) return; const kk = k * (/^finger[345]-/.test(n) ? ko : 1); b.quaternion.copy(kk === 1 ? q : scaleQ(q, kk)) }) }
      else curls(s, sticks ? (st.tight && s === 'R' ? 1.22 : 1) : .45);
      { const w = P.headPos('wrist.' + s), e = P.headPos('lowerarm01.' + s), fa = w.clone().sub(e).normalize(), ac = H.ac.clone().applyQuaternion(qh);
        ac.sub(fa.clone().multiplyScalar(ac.dot(fa))).normalize();
        const b = bands[s]; b.position.copy(w.clone().sub(fa.clone().multiplyScalar(1.15)));
        b.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(ac, fa, new THREE.Vector3().crossVectors(ac, fa)));
        b.scale.set(1, 1, .8); }
      (s === 'R' ? sR : sL).set(butt, tip);
    });
    // legs: hip, knee and ankle of the 2D figure, the foot toward the toes
    [['R', 1], ['L', -1]].forEach(([s, k]) => {
      P.follow('pelvis.' + s);
      const H0 = P.headPos('upperleg01.' + s), an = X(st.legs[k].ankle), kn = ik2(H0, an, LT, LS, X(st.legs[k].knee).add(V3(0, 2, 6)));
      P.aim('upperleg01.' + s, kn.clone().sub(H0), 0, 'lowerleg01.' + s); P.follow('upperleg02.' + s);
      const K0 = P.headPos('lowerleg01.' + s); P.aim('lowerleg01.' + s, an.clone().sub(K0), 0, 'foot.' + s); P.follow('lowerleg02.' + s);
      const lg = st.legs[k];
      if (lg.ball) { // a foot on a pedal: the sole from the ankle onto the ball of the foot, the toes on to the toe
        P.aim('foot.' + s, X(lg.ball).sub(an), 0, 'toe3-1.' + s);
        ['1', '2', '3', '4', '5'].forEach(n => P.aim(`toe${n}-1.${s}`, X(lg.toe).sub(X(lg.ball)), 0, `toe${n}-2.${s}`));
      } else P.aim('foot.' + s, X(lg.toe).sub(an));
      if (show[k > 0 ? 'legR' : 'legL'] === false) D.bones['upperleg01.' + s].scale.setScalar(1e-4);
    });
    K.throne.set(st.seat, st.hip[2]);
    // how well it fits (tests): the wrist on its target, the index finger's middle joint against the stick
    D.mesh.updateMatrixWorld(true);
    const fit = {};
    [['R', st.R], ['L', st.L]].forEach(([s, A]) => {
      // the hand's fulcrum (the grip's point between thumb and index finger) on the stick's third
      const g = gripAt[s], f = g ? P.headPos('wrist.' + s).add(g.p.clone().applyQuaternion(g.q)) : P.headPos('finger2-1.' + s).add(P.headPos('finger1-2.' + s)).multiplyScalar(.5);
      fit[s] = { stick: f.distanceTo(g && g.G ? g.G : X(A.G)), tip: tipAt[s] || 0, reach: P.headPos('wrist.' + s).distanceTo(wristAt[s]), d: P.headPos('upperarm01.' + s).distanceTo(wristAt[s]), L: LA + LB };
    });
    fit.feet = [1, -1].map(k => show[k > 0 ? 'legR' : 'legL'] === false ? null : P.headPos('foot.' + (k > 0 ? 'R' : 'L')).distanceTo(X(st.legs[k].ankle)));
    return fit;
  }
  function render(o) { // o: {W, H, Hf, mir}: front view on top (mirrored like the 2D one), side view below
    size(o.W, o.H, o.dpr);
    R.setScissorTest(true); R.setViewport(0, 0, o.W, o.H); R.setScissor(0, 0, o.W, o.H); R.clear();
    // front
    const hf = o.Hf, wide = !!o.wide;
    // from about 9 ft away at head height, a long lens: little perspective, the arms bend and the forearms come toward
    // the camera as they do (a close, high camera made the arms hang and the drum look like a bucket)
    const cf = window.__dlCamF; // test hook: look from elsewhere ({pos, look, fov})
    camF.aspect = o.W / hf; camF.fov = cf ? cf.fov : wide ? 27 : 22; camF.position.set(...(cf ? cf.pos : [wide ? 3 : 0, 42, 104])); camF.lookAt(...(cf ? cf.look : [wide ? 3.5 : 0, wide ? 6 : 8, -12])); camF.updateProjectionMatrix();
    world.scale.x = o.mir ? -1 : 1; // the drummer's right on the right, as in a mirror
    R.setViewport(0, o.H - hf, o.W, hf); R.setScissor(0, o.H - hf, o.W, hf); R.render(scene, camF);
    world.scale.x = 1;
    // side, from the drummer's right
    const sh = o.H - hf - 6;
    camS.aspect = o.W / sh; camS.fov = 30; camS.position.set(-92, 9, -10); camS.lookAt(0, 5.5, -10); camS.updateProjectionMatrix();
    R.setViewport(0, 0, o.W, sh); R.setScissor(0, 0, o.W, sh); R.render(scene, camS);
    R.setScissorTest(false);
  }
  function size(W, H, dpr) {
    dpr = dpr || Math.min(2, window.devicePixelRatio || 1);
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) { R.setPixelRatio(dpr); R.setSize(W, H, false) }
  }
  // one lesson view, with the camera of the 2D view (LES makeView: c = {kind, mir, k, ox, oy, zc, yc}), so the notes
  // drawn over it land on the right places: 'front' in perspective from (0, yc, zc); 'side' (from the right), 'sideL'
  // (from the left) and 'top' orthographic, k pixels to the inch
  function view(c, W, H, dpr) {
    size(W, H, dpr); R.setScissorTest(false); R.setViewport(0, 0, W, H); R.clear();
    let cam;
    if (c.kind === 'front') {
      camP.position.set(0, c.yc, c.zc); camP.quaternion.identity(); camP.updateMatrixWorld(true);
      camP.projectionMatrix.makePerspective(-c.ox / c.k, (W - c.ox) / c.k, c.oy / c.k, (c.oy - H) / c.k, 1, 500);
      camP.projectionMatrixInverse.copy(camP.projectionMatrix).invert();
      world.scale.x = c.mir ? -1 : 1; cam = camP;
    } else {
      const k = c.kind; camO.position.set(k === 'side' ? -200 : k === 'sideL' ? 200 : 0, k === 'top' ? 200 : 0, 0);
      camO.up.set(0, k === 'top' ? 0 : 1, k === 'top' ? 1 : 0); camO.lookAt(0, 0, 0);
      camO.left = -c.ox / c.k; camO.right = (W - c.ox) / c.k; camO.top = c.oy / c.k; camO.bottom = (c.oy - H) / c.k; camO.near = 1; camO.far = 500;
      camO.updateProjectionMatrix(); camO.updateMatrixWorld(true);
      world.scale.x = k === 'top' && c.mir === false ? -1 : 1; cam = camO;
    }
    R.render(scene, cam); world.scale.x = 1;
  }
  // a close look at the right hand on its stick (the grip lesson): from az/el (deg) in the hand's own frame (x from the
  // wrist to the knuckles, y the back of the hand, z the thumb side), around the grip point; everything of the body
  // but the hand cut away (clipping box), the kit and the other stick hidden. Returns the screen points of the notes.
  const camH = new THREE.PerspectiveCamera(32, 1, .5, 200), clip = [0, 1, 2, 3, 4, 5].map(() => new THREE.Plane());
  const head = new THREE.DirectionalLight(0xffffff, 0); scene.add(head); // a light from the camera, for the close-ups
  R.localClippingEnabled = true;
  function hand3(o, A, W, H, dpr) {
    size(W, H, dpr); R.setScissorTest(false); R.setViewport(0, 0, W, H); R.clear();
    D.mesh.updateMatrixWorld(true);
    const q = D.bones['wrist.R'].getWorldQuaternion(new THREE.Quaternion());
    const Xh = hand.R.f.clone().applyQuaternion(q), Zh = hand.R.ac.clone().applyQuaternion(q), Yh = new THREE.Vector3().crossVectors(Xh, Zh).normalize();
    const G = X(A.G), C = G.clone().add(Xh.clone().multiplyScalar(-.6)), a = o.az * Math.PI / 180, e = o.el * Math.PI / 180;
    const dir = Xh.clone().multiplyScalar(Math.cos(e) * Math.sin(a)).add(Yh.clone().multiplyScalar(Math.sin(e))).add(Zh.clone().multiplyScalar(Math.cos(e) * Math.cos(a)));
    camH.position.copy(C.clone().add(dir.multiplyScalar(o.dist || 19))); camH.up.copy(Yh); camH.lookAt(C); camH.aspect = W / H; camH.updateProjectionMatrix(); camH.updateMatrixWorld(true);
    [[Xh, 9], [Xh.clone().negate(), 6.2], [Yh, 4.5], [Yh.clone().negate(), 5], [Zh, 5], [Zh.clone().negate(), 5]].forEach(([n, d], i) => clip[i].setFromNormalAndCoplanarPoint(n, C.clone().sub(n.clone().multiplyScalar(d))));
    const keep = [];
    scene.traverse(x => { if (x.isMesh && x.visible && x !== D.mesh && x.parent !== sR && x !== bands.R) { keep.push(x); x.visible = false } });
    D.mesh.material.clippingPlanes = clip; bands.R.material.clippingPlanes = clip;
    head.position.copy(camH.position.clone().add(Yh.clone().multiplyScalar(6))); head.target.position.copy(C); head.target.updateMatrixWorld(); head.intensity = .7;
    R.render(scene, camH); head.intensity = 0;
    D.mesh.material.clippingPlanes = null; bands.R.material.clippingPlanes = null; keep.forEach(x => { x.visible = true });
    const scr = v => { const p = v.clone().project(camH); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H] }, hp = n => P.headPos(n);
    return { fulcrum: scr(G), thumb: scr(hp('finger1-3.R')), index: scr(hp('finger2-2.R')), loose: scr(hp('finger4-3.R')), butt: scr(X(A.butt)),
      gap: scr(hp('finger1-2.R').add(hp('finger2-1.R')).multiplyScalar(.5)) };
  }
  // the shaders are compiled now, while nothing plays (the app waits for that), not at the first frame of a play
  await YIELD(); try { R.compile(scene, camF) } catch (e) { }
  return { pose, render, view, hand3, canvas, blur: () => sR.blur() + sL.blur(), three: { scene, D, R, world, K } };
}
