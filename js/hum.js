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
async function loadModel(url) {
  const b = atob((await (await fetch(url)).text()).trim()), u8 = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u8[i] = b.charCodeAt(i);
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
  g.setIndex(new THREE.BufferAttribute(acc(pr.indices), 1));
  g.computeVertexNormals();
  const joints = js.skins[0].joints, nodes = js.nodes;
  return { g, joints, nodes, tails: js.extras.tails };
}

// ---- one drummer (bones are per figure; the geometry is shared)
function drummer(M) {
  const bones = {}, list = [];
  M.joints.forEach(ni => { const n = M.nodes[ni], b = new THREE.Bone(); b.name = n.name; b.position.fromArray(n.translation || [0, 0, 0]); bones[n.name] = b; list.push(b) });
  M.joints.forEach(ni => (M.nodes[ni].children || []).forEach(c => bones[M.nodes[ni].name].add(bones[M.nodes[c].name])));
  const root = list.find(b => !b.parent);
  const mesh = new THREE.SkinnedMesh(M.g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .72, metalness: 0, side: THREE.DoubleSide }));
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

// ---- the kit and the room
function kit(scene) {
  // all two-sided: the mirrored front view turns the faces round
  const DS = THREE.DoubleSide, S = {}, metal = new THREE.MeshStandardMaterial({ color: 0xc4c7cf, metalness: .45, roughness: .35, side: DS });
  const shell = new THREE.MeshStandardMaterial({ color: 0x3a3d48, metalness: .3, roughness: .45, side: DS });
  const headM = new THREE.MeshStandardMaterial({ color: 0xeeeeea, roughness: .55, side: DS });
  const brass = new THREE.MeshStandardMaterial({ color: 0xd9b25a, metalness: .4, roughness: .38, side: THREE.DoubleSide });
  const dark = new THREE.MeshStandardMaterial({ color: 0x26262b, roughness: .8, side: DS });
  const floor = new THREE.Mesh(new THREE.CircleGeometry(90, 48), new THREE.MeshStandardMaterial({ color: 0x2b2b32, roughness: 1, side: DS }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -24; scene.add(floor);
  // snare: head at y 0, 14 in across, 5.5 in deep
  const sn = new THREE.Group();
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(7, 7, 5.3, 48, 1, true), shell); sh.position.y = -2.75; sn.add(sh);
  const hd = new THREE.Mesh(new THREE.CircleGeometry(6.95, 48), headM); hd.rotation.x = -Math.PI / 2; hd.position.y = .01; sn.add(hd);
  [0, -5.5].forEach(y => { const r = new THREE.Mesh(new THREE.TorusGeometry(7.05, .22, 8, 48), metal); r.rotation.x = Math.PI / 2; r.position.y = y; sn.add(r) });
  const bot = new THREE.Mesh(new THREE.CircleGeometry(6.95, 32), dark); bot.rotation.x = Math.PI / 2; bot.position.y = -5.5; sn.add(bot);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(.35, .35, 17.5, 10), metal); post.position.y = -14.6; sn.add(post);
  [0, 2.1, 4.2].forEach(a => { const l = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, 9, 8), metal); l.position.set(Math.sin(a) * 3.2, -20.6, Math.cos(a) * 3.2); l.rotation.set(Math.cos(a) * .75, 0, -Math.sin(a) * .75); sn.add(l) });
  scene.add(sn); S.snare = sn;
  // hi-hat (shown when the right hand plays it)
  const hh = new THREE.Group(), cym = y => { const c = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 7, .35, 48, 1, true), brass); c.position.y = y; return c };
  const top = cym(0), botC = cym(-.7); botC.rotation.x = Math.PI; hh.add(top, botC);
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(.35, .35, 33, 10), metal); rod.position.y = -17; hh.add(rod);
  hh.position.copy(X([-11.5, 8.5 - .17, 3])); scene.add(hh); S.hh = hh;
  // throne
  const th = new THREE.Group();
  const seat = new THREE.Mesh(new THREE.CylinderGeometry(7.5, 7.2, 3, 32), dark); th.add(seat);
  const tp = new THREE.Mesh(new THREE.CylinderGeometry(.8, .8, 17, 10), metal); tp.position.y = -10; th.add(tp);
  S.throne = th; scene.add(th);
  return S;
}
function stick() {
  const g = new THREE.Group(), wood = new THREE.MeshStandardMaterial({ color: 0xe7c999, roughness: .55, side: THREE.DoubleSide });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.27, .3, 1, 14), wood); g.add(body);
  const bead = new THREE.Mesh(new THREE.SphereGeometry(.34, 14, 10), wood); bead.scale.set(1, 1.5, 1); g.add(bead);
  g.userData = { body, bead };
  g.set = (butt, tip) => { // from butt to tip (three coordinates)
    const d = tip.clone().sub(butt), L = d.length(), u = d.clone().normalize();
    body.scale.set(1, L - .4, 1); body.position.copy(butt.clone().add(u.clone().multiplyScalar((L - .4) / 2)));
    body.quaternion.setFromUnitVectors(V3(0, 1, 0), u); bead.position.copy(tip.clone().sub(u.clone().multiplyScalar(.25))); bead.quaternion.copy(body.quaternion);
  };
  return g;
}

// ---- a figure: a renderer on a canvas, the drummer, the kit; draw(state) poses and renders front and side views
export async function create(canvas, base) {
  if (!MODEL) MODEL = loadModel(base + 'media/drummer.txt');
  const M = await MODEL, D = drummer(M), P = poser(D);
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: !!window.__dlStill });
  R.outputColorSpace = THREE.SRGBColorSpace; R.setClearColor(0x1b1b1f, 1); R.autoClear = false;
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xf4f1ea, 0x2a2a33, 1.25));
  const key = new THREE.DirectionalLight(0xffffff, 2.1); key.position.set(-30, 60, 70); scene.add(key);
  const rim = new THREE.DirectionalLight(0xbfd6ff, .9); rim.position.set(40, 30, -60); scene.add(rim);
  // everything that is drawn sits in one group: mirrored (scale x -1) for the mirror view, so three.js turns the faces
  // and the normals round with it
  const world = new THREE.Group(); scene.add(world);
  world.add(D.mesh);
  const K = kit(world), sR = stick(), sL = stick(); world.add(sR, sL);
  const camF = new THREE.PerspectiveCamera(34, 1, 1, 400), camS = new THREE.PerspectiveCamera(30, 1, 1, 400);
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
  function frameQ(f0, n0, a0, f, n, a) { // the turn that takes the rest frame onto the wanted one
    const m0 = new THREE.Matrix4().makeBasis(f0, n0, a0), m1 = new THREE.Matrix4().makeBasis(f, n, a);
    return new THREE.Quaternion().setFromRotationMatrix(m1.multiply(m0.transpose()));
  }
  const wristAt = {};
  // fingers round the stick: the index's first joint under it, the others loosely, the thumb along it
  function curls(s) {
    const H = hand[s], c = (b, ang) => { const bn = D.bones[b]; if (bn) bn.quaternion.copy(new THREE.Quaternion().setFromAxisAngle(H.ac, ang * (s === 'R' ? 1 : -1))) };
    [['2', [.65, 1.25, .7]], ['3', [.85, 1.25, .75]], ['4', [.95, 1.2, .75]], ['5', [1.05, 1.15, .7]]].forEach(([k, a3]) => a3.forEach((g, j) => c(`finger${k}-${j + 1}.${s}`, g)));
    c(`finger1-2.${s}`, .25); c(`finger1-3.${s}`, .2);
  }
  // where the stick goes through the curled hand, from the wrist, in the rest frame
  P.reset(); ['R', 'L'].forEach(s => { curls(s); D.mesh.updateMatrixWorld(true);
    const ip = P.headPos('finger2-2.' + s), th = P.headPos('finger1-3.' + s), w = D.restHead['wrist.' + s];
    hand[s].gp = ip.clone().add(th).multiplyScalar(.5).sub(w) });
  P.reset();
  function pose(st) {
    P.reset();
    // trunk: the hips on the throne, the spine leaning onto the shoulders of the 2D figure
    const hip = X(st.hip), shm = X(st.shoulders), q = new THREE.Quaternion().setFromUnitVectors(spine0.clone().normalize(), shm.clone().sub(hip).normalize());
    D.root.position.copy(hip.clone().sub(hipMid0.clone().sub(rootRest).applyQuaternion(q)));
    P.setWorld(D.root.name, q);
    // head a little down, toward the snare
    P.setWorld('neck01', new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), .18).multiply(q));
    // arms: the hand along the stick, palm turned down and in (American grip, 45 deg); the wrist where that puts the
    // grip on the stick; the elbow toward the 2D figure's elbow
    [['R', st.R, -1], ['L', st.L, 1]].forEach(([s, A, inw]) => {
      const butt = X(A.butt), tip = X(A.tip), sd = tip.clone().sub(butt).normalize(), Gp = X(A.G);
      const down = V3(0, -1, 0), inv = V3(inw, 0, 0);
      let n = down.clone().multiplyScalar(Math.cos(Math.PI / 4)).add(inv.multiplyScalar(Math.sin(Math.PI / 4)));
      n.sub(sd.clone().multiplyScalar(n.dot(sd))).normalize();
      const f = sd.clone().multiplyScalar(Math.cos(.42)).add(n.clone().multiplyScalar(Math.sin(.42))).normalize();
      n = n.clone().sub(f.clone().multiplyScalar(n.dot(f))).normalize();
      const H = hand[s], a = new THREE.Vector3().crossVectors(f, n).normalize().multiplyScalar(Math.sign(H.ac.dot(new THREE.Vector3().crossVectors(H.f, H.n))) || 1);
      const qh = frameQ(H.f, H.n, H.ac, f, n, a);
      const wristT = Gp.clone().sub(H.gp.clone().applyQuaternion(qh)); wristAt[s] = wristT;
      P.follow('clavicle.' + s); P.follow('shoulder01.' + s);
      const S0 = P.headPos('upperarm01.' + s), el = ik2(S0, wristT, LA, LB, X(A.E));
      P.aim('upperarm01.' + s, el.clone().sub(S0), 0, 'lowerarm01.' + s); P.follow('upperarm02.' + s);
      const E0 = P.headPos('lowerarm01.' + s); P.aim('lowerarm01.' + s, wristT.clone().sub(E0), 0, 'wrist.' + s); P.follow('lowerarm02.' + s);
      P.setWorld('wrist.' + s, qh);
      curls(s);
      (s === 'R' ? sR : sL).set(butt, tip);
    });
    // legs: hip, knee and ankle of the 2D figure, the foot toward the toes
    [['R', 1], ['L', -1]].forEach(([s, k]) => {
      P.follow('pelvis.' + s);
      const H0 = P.headPos('upperleg01.' + s), an = X(st.legs[k].ankle), kn = ik2(H0, an, LT, LS, X(st.legs[k].knee).add(V3(0, 2, 6)));
      P.aim('upperleg01.' + s, kn.clone().sub(H0), 0, 'lowerleg01.' + s); P.follow('upperleg02.' + s);
      const K0 = P.headPos('lowerleg01.' + s); P.aim('lowerleg01.' + s, an.clone().sub(K0), 0, 'foot.' + s); P.follow('lowerleg02.' + s);
      P.aim('foot.' + s, X(st.legs[k].toe).sub(an));
    });
    K.hh.visible = !!st.hh;
    K.throne.position.copy(X([0, st.seat - 1.5, st.hip[2]]));
    // how well it fits (tests): the wrist on its target, the index finger's middle joint against the stick
    D.mesh.updateMatrixWorld(true);
    const fit = {};
    [['R', st.R], ['L', st.L]].forEach(([s, A]) => {
      const b = X(A.butt), t = X(A.tip), u = t.clone().sub(b).normalize(), f = P.headPos('finger2-2.' + s).add(P.headPos('finger1-3.' + s)).multiplyScalar(.5).sub(b);
      fit[s] = { stick: f.clone().sub(u.multiplyScalar(f.dot(u))).length(), reach: P.headPos('wrist.' + s).distanceTo(wristAt[s]), d: P.headPos('upperarm01.' + s).distanceTo(wristAt[s]), L: LA + LB };
    });
    return fit;
  }
  function render(o) { // o: {W, H, Hf, mir}: front view on top (mirrored like the 2D one), side view below
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    if (canvas.width !== Math.round(o.W * dpr) || canvas.height !== Math.round(o.H * dpr)) { R.setPixelRatio(dpr); R.setSize(o.W, o.H, false) }
    R.setScissorTest(true); R.setViewport(0, 0, o.W, o.H); R.setScissor(0, 0, o.W, o.H); R.clear();
    // front
    const hf = o.Hf, wide = !!o.wide;
    camF.aspect = o.W / hf; camF.fov = wide ? 40 : 33; camF.position.set(wide ? 3 : 0, 24, 62); camF.lookAt(wide ? 3.5 : 0, 7, -10); camF.updateProjectionMatrix();
    world.scale.x = o.mir ? -1 : 1; // the drummer's right on the right, as in a mirror
    R.setViewport(0, o.H - hf, o.W, hf); R.setScissor(0, o.H - hf, o.W, hf); R.render(scene, camF);
    world.scale.x = 1;
    // side, from the drummer's right
    const sh = o.H - hf - 6;
    camS.aspect = o.W / sh; camS.fov = 30; camS.position.set(-80, 8, -10); camS.lookAt(0, 4, -10); camS.updateProjectionMatrix();
    R.setViewport(0, 0, o.W, sh); R.setScissor(0, 0, o.W, sh); R.render(scene, camS);
    R.setScissorTest(false);
  }
  return { pose, render, three: { scene, D, R, world, K } };
}
