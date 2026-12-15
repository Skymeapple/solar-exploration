// People, shadufs, birds, boats and a donkey. All animated as pure functions of time t (seconds).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mulberry32 } from './rng.js';
import * as T from './textures.js';
import * as L from './layout.js';

const V3 = THREE.Vector3;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const std = (c, r = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...extra });

/* ===================== Human figures and shadufs: see people.js ===================== */
import { makePerson, walker, makeShaduf, operateShaduf } from './people.js';
export { makePerson, walker, makeShaduf, operateShaduf };

/* ===================== Birds: doves over the garden, egrets on the river, swifts at dusk ===================== */
export function makeBirds() {
  const grp = new THREE.Group(); grp.name = 'birds'; const r = mulberry32(808);
  const flocks = [];
  const kinds = {
    dove: { body: [0.13, 0.07], wing: [0.32, 0.13], col: 0xb8b4ac, n: 46, speed: 9, flap: 9 },
    egret: { body: [0.28, 0.08], wing: [0.65, 0.22], col: 0xf2efe6, n: 9, speed: 7, flap: 3.4 },
    swift: { body: [0.09, 0.04], wing: [0.24, 0.06], col: 0x2a2620, n: 26, speed: 15, flap: 13 },
  };
  for (const [name, k] of Object.entries(kinds)) {
    const bodyG = new THREE.SphereGeometry(1, 8, 6); bodyG.scale(k.body[1], k.body[1], k.body[0]);
    const headG = new THREE.SphereGeometry(k.body[1] * 0.8, 6, 5).translate(0, k.body[1] * 0.6, k.body[0] * 0.95);
    let extra = []; if (name === 'egret') { extra.push(new THREE.CylinderGeometry(0.02, 0.02, 0.5, 4).rotateX(Math.PI / 2).translate(0, 0, -0.45)); extra.push(new THREE.ConeGeometry(0.02, 0.14, 4).rotateX(Math.PI / 2).translate(0, k.body[1] * 0.6, k.body[0] * 1.2)); }
    const bg = mergeGeometries([bodyG, headG, ...extra].map((g) => g.toNonIndexed()));
    const wingG = new THREE.BufferGeometry(); const [ws, wd] = k.wing;
    wingG.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, wd * 0.5, ws, 0, wd * 0.15, ws * 0.95, 0, -wd * 0.35, 0, 0, -wd * 0.5, 0, 0, wd * 0.5, ws * 0.95, 0, -wd * 0.35], 3)); wingG.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ color: k.col, roughness: 0.8, side: THREE.DoubleSide });
    const B = new THREE.InstancedMesh(bg, mat, k.n), WL = new THREE.InstancedMesh(wingG, mat, k.n), WR = new THREE.InstancedMesh(wingG, mat, k.n);
    for (const m of [B, WL, WR]) { m.castShadow = true; m.frustumCulled = false; grp.add(m); }
    const birds = []; for (let i = 0; i < k.n; i++) birds.push({ ph: r() * 100, rad: r(), h: r(), sp: 0.8 + r() * 0.4, off: new V3((r() - 0.5) * 2, (r() - 0.5), (r() - 0.5) * 2) });
    flocks.push({ name, k, B, WL, WR, birds });
  }
  const d = new THREE.Object3D(); const m4 = new THREE.Matrix4();
  const path = {
    // doves wheel above the summit terrace and settle around the pavilion over the shot (flock path)
    dove: (b, t) => { const a = t * 0.22 * b.sp + b.ph; const R = 30 + b.rad * 22; return new V3(20 + Math.cos(a) * R, 36 + b.h * 10 + Math.sin(a * 2.3) * 3, Math.sin(a) * R * 0.8); },
    egret: (b, t) => { const a = t * 0.05 * b.sp + b.ph; return new V3(-150 + Math.sin(a * 0.7) * 50 + b.off.x * 10, L.RIVER.level + 3 + b.h * 7, -260 + ((t * 6 * b.sp + b.ph * 30) % 900)); },
    swift: (b, t) => { const a = t * 0.6 * b.sp + b.ph; const R = 40 + b.rad * 40; return new V3(-20 + Math.cos(a) * R, 40 + b.h * 25 + Math.sin(a * 3) * 6, -20 + Math.sin(a * 1.3) * R); },
  };
  const update = (t) => {
    for (const f of flocks) {
      f.birds.forEach((b, i) => {
        const p = path[f.name](b, t); const q = path[f.name](b, t + 0.05); const dir = q.clone().sub(p).normalize();
        d.position.copy(p); d.lookAt(p.clone().add(dir)); d.updateMatrix(); f.B.setMatrixAt(i, d.matrix);
        const glide = f.name === 'egret' ? 0.4 : 0.15; const fl = Math.sin(t * f.k.flap * b.sp + b.ph * 7) * (0.85 - glide * (Math.sin(t * 0.5 + b.ph) > 0.6 ? 1 : 0));
        d.rotateZ(fl); d.updateMatrix(); f.WL.setMatrixAt(i, d.matrix);
        d.rotateZ(-fl); d.rotateY(Math.PI); d.rotateZ(fl); d.rotateZ(0); d.updateMatrix();
        // mirror wing: rotate 180 around up then flap with opposite sign
        d.position.copy(p); d.lookAt(p.clone().add(dir)); d.rotateZ(-fl); d.scale.set(-1, 1, 1); d.updateMatrix(); f.WR.setMatrixAt(i, d.matrix); d.scale.set(1, 1, 1);
      });
      f.B.instanceMatrix.needsUpdate = f.WL.instanceMatrix.needsUpdate = f.WR.instanceMatrix.needsUpdate = true;
    }
  };
  return { grp, update, flocks };
}

// Egrets standing in the shallows / on the quay foot, and a grey heron
export function wadingBirds(spots) {
  const grp = new THREE.Group(); const white = std(0xf3f0e8, 0.7), grey = std(0x8f9294, 0.8), leg = std(0x222018, 0.6), bill = std(0xd8b030, 0.5);
  spots.forEach((s, i) => {
    const b = new THREE.Group(); const m = s.heron ? grey : white; const k = s.heron ? 1.35 : 1;
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), m); body.scale.set(0.8, 0.9, 1.8); body.position.y = 0.6; b.add(body);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.45, 6), m); neck.position.set(0, 0.88, 0.2); neck.rotation.x = 0.35; b.add(neck);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), m); head.position.set(0, 1.1, 0.28); b.add(head);
    const bk = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.16, 5), bill); bk.rotation.x = Math.PI / 2; bk.position.set(0, 1.1, 0.4); b.add(bk);
    for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.6, 4), leg); l.position.set(sx * 0.05, 0.3, 0); b.add(l); }
    b.position.set(s.x, s.y, s.z); b.rotation.y = s.ry ?? i; b.scale.setScalar(k); b.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    b.userData.head = head; b.userData.neck = neck; grp.add(b);
  });
  const update = (t) => grp.children.forEach((b, i) => { const s = Math.sin(t * 0.7 + i * 2.1); b.userData.neck.rotation.x = 0.35 + Math.max(0, s - 0.6) * 1.5; });
  return { grp, update };
}

/* ===================== Boats: round coracles (quffa) of bitumen-coated reed (Herodotus 1.194) ===================== */
export function makeBoats() {
  const grp = new THREE.Group(); grp.name = 'boats'; const bit = std(0x231c16, 0.45); const reedRim = std(0x9a8556, 0.9);
  const boats = [];
  const mk = (x, z, speed, cargo, seed) => {
    const b = new THREE.Group();
    const hull = new THREE.Mesh(new THREE.SphereGeometry(1.6, 18, 8, 0, Math.PI * 2, Math.PI * 0.5, Math.PI * 0.5), bit); hull.scale.set(1, 0.42, 1); b.add(hull);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(1.6, 0.08, 6, 24), reedRim); rim.rotation.x = Math.PI / 2; b.add(rim);
    const p = makePerson({ type: 'labourer', robe: 0xb9a88a, trim: 0x6a4a2a, seed });
    p.g.position.set(0.3, -0.35, 0); p.g.scale.setScalar(0.95); b.add(p.g);
    const oar = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 2.6, 5), std(0x6b4a2e)); oar.position.set(0.9, 0.2, 0.3); b.add(oar);
    if (cargo) for (let k = 0; k < 5; k++) { const j = new THREE.Mesh(new THREE.SphereGeometry(0.22, 8, 6), std(cargo === 'jars' ? 0xa86a42 : 0xc8a050, 0.8)); j.scale.set(1, 1.3, 1); j.position.set(-0.6 + (k % 3) * 0.35, 0.0, -0.5 + Math.floor(k / 3) * 0.6); b.add(j); }
    b.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    grp.add(b); boats.push({ b, p, oar, x, z, speed, seed });
  };
  mk(-140, -150, 0.9, 'jars', 3); mk(-195, -20, 0.6, 'dates', 4); mk(-120, 120, 1.1, null, 5); mk(-170, 300, 0.7, 'jars', 6);
  const update = (t) => boats.forEach((o, i) => {
    o.b.position.set(o.x + Math.sin(t * 0.13 + i) * 3, L.RIVER.level + 0.15 + Math.sin(t * 1.3 + i) * 0.04, o.z + t * o.speed);
    o.b.rotation.y = t * 0.08 + i; o.b.rotation.z = Math.sin(t * 1.1 + i) * 0.03;
    o.oar.rotation.set(Math.sin(t * 1.5 + i) * 0.5, 0, 0.9); o.p.idle(t); o.p.aR.sh.rotation.x = -0.8 + Math.sin(t * 1.5 + i) * 0.5; o.p.aL.sh.rotation.x = -0.8 + Math.sin(t * 1.5 + i) * 0.5;
  });
  return { grp, update };
}

/* ===================== Donkey with panniers ===================== */
export function makeDonkey() {
  const g = new THREE.Group(); const c = std(0x7c7064, 0.9), dark = std(0x3a332c, 0.9);
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.7, 4, 10), c); body.rotation.z = Math.PI / 2; body.position.y = 0.95; g.add(body);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.16, 0.55, 8), c); neck.position.set(0.55, 1.2, 0); neck.rotation.z = -0.7; g.add(neck);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.18, 0.18), c); head.position.set(0.82, 1.35, 0); head.rotation.z = -0.5; g.add(head);
  for (const s of [-1, 1]) { const ear = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.26, 5), dark); ear.position.set(0.7, 1.58, s * 0.06); ear.rotation.z = 0.3; g.add(ear); }
  const legs = []; for (const [x, z] of [[0.4, 0.15], [0.4, -0.15], [-0.4, 0.15], [-0.4, -0.15]]) { const l = new THREE.Group(); l.position.set(x, 0.8, z); const m = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.04, 0.8, 6).translate(0, -0.4, 0), c); l.add(m); g.add(l); legs.push(l); }
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.4, 0.2), std(0x9a8456)); p.position.set(0, 0.95, s * 0.36); g.add(p); }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  g.rotation.y = -Math.PI / 2; // local +x is forward; walker rotation will override
  const walk = (ph) => legs.forEach((l, i) => { l.rotation.z = Math.sin(ph + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI / 2 : 0)) * 0.35; });
  return { g, walk };
}
