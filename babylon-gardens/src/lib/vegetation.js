// Vegetation generators. Every species is built once as geometry and drawn with InstancedMesh.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mulberry32 } from './rng.js';
import * as T from './textures.js';
import { foliage, triplanar } from './materials.js';

const V3 = THREE.Vector3;

/* ---------- geometry helpers ---------- */
function cardCluster(points, { size = 1.0, center = new V3(), upBias = 0.35, r = Math.random, sizeJitter = 0.4, hang = 0 }) {
  // points: array of V3 card centres. Normals point away from the crown centre (soft volumetric shading).
  const pos = [], nor = [], uv = [], idx = [];
  points.forEach((p, i) => {
    const s = size * (1 - sizeJitter / 2 + r() * sizeJitter);
    const n = p.clone().sub(center); n.y += upBias * n.length(); n.normalize();
    // random card orientation
    const ax = new V3(r() - 0.5, r() - 0.5, r() - 0.5).normalize();
    const bx = new V3().crossVectors(ax, new V3(r() - 0.5, r() - 0.5, r() - 0.5)).normalize();
    if (hang) { ax.set(r() - 0.5, 0, r() - 0.5).normalize(); bx.set(0, 1, 0); }
    const a = ax.multiplyScalar(s / 2), b = bx.multiplyScalar(s / 2);
    const base = pos.length / 3;
    const corners = [p.clone().sub(a).sub(b), p.clone().add(a).sub(b), p.clone().add(a).add(b), p.clone().sub(a).add(b)];
    corners.forEach((c) => { pos.push(c.x, c.y, c.z); nor.push(n.x, n.y, n.z); });
    uv.push(0, 0, 1, 0, 1, 1, 0, 1);
    idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); return g;
}

function branchCyl(a, b, r0, r1, seg = 6) {
  const d = b.clone().sub(a); const len = d.length();
  const g = new THREE.CylinderGeometry(r1, r0, len, seg, 1, true); g.translate(0, len / 2, 0);
  const q = new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), d.normalize());
  g.applyQuaternion(q); g.translate(a.x, a.y, a.z); return g;
}

function crownPoints(shape, n, R, H, base, r) {
  const pts = [];
  while (pts.length < n) {
    const x = (r() * 2 - 1), y = r(), z = (r() * 2 - 1);
    let ok = false, rr = Math.hypot(x, z);
    if (shape === 'sphere') ok = Math.hypot(x, (y - 0.5) * 2, z) < 1 && Math.hypot(x, (y - 0.5) * 2, z) > 0.45;
    else if (shape === 'spindle') { const prof = Math.pow(Math.sin(Math.PI * Math.pow(y, 0.75)), 0.9); ok = rr < prof && rr > prof * 0.55; }
    else if (shape === 'umbrella') ok = Math.hypot(x, (y - 0.6) * 3, z) < 1 && y > 0.35;
    else if (shape === 'irregular') { const lobe = 0.75 + 0.35 * Math.sin(Math.atan2(z, x) * 3 + y * 5); ok = Math.hypot(x, (y - 0.5) * 2, z) < lobe && Math.hypot(x, (y - 0.5) * 2, z) > 0.4 * lobe; }
    else if (shape === 'tiered') { const layer = Math.floor(y * 5); const ly = layer / 5 + 0.1; const lr = 1 - layer * 0.17; ok = Math.abs(y - ly) < 0.05 && rr < lr && rr > 0.15; }
    else if (shape === 'bush') ok = Math.hypot(x, (y - 0.4) * 2.2, z) < 1;
    if (ok) pts.push(new V3(x * R, base + y * H, z * R));
  }
  return pts;
}

/* ---------- species ---------- */
const MATS = {};
function leafMat(key, texOpts, foliageOpts = {}, matOpts = {}) {
  if (MATS[key]) return MATS[key];
  const map = texOpts.type === 'needle' ? T.needleCardTexture(texOpts) : T.leafCardTexture(texOpts);
  const m = new THREE.MeshStandardMaterial({ map, alphaTest: 0.3, side: THREE.DoubleSide, roughness: 0.75, metalness: 0, alphaToCoverage: true, ...matOpts });
  foliage(m, foliageOpts); MATS[key] = m; return m;
}
const barkMat = (() => { let m; return () => m || (m = (() => { const t = T.plasterTextures({ base: [92, 76, 60], seed: 77, size: 256 }); const mm = new THREE.MeshStandardMaterial({ color: 0xffffff, map: t.map, normalMap: t.normalMap, roughness: 0.95 }); triplanar(mm, 1.5, 1.0); foliage(mm, { amp: 0.25, flutter: 0, transl: 0, keepNormals: false }); return mm; })()); })();

export const SPECIES = {
  pomegranate: { shape: 'sphere', R: 2.2, H: 3.2, trunk: 1.4, cards: 230, card: 1.05, tex: { seed: 33, hue: [64, 104, 40], leaf: [8, 3], count: 160, fruit: { n: 6, r: 7, col: '#8e1a14', hi: '#d8553c' } }, fol: { amp: 0.25, flutter: 0.03 } },
  fig: { shape: 'umbrella', R: 4.2, H: 4.0, trunk: 2.2, cards: 260, card: 1.6, tex: { seed: 34, hue: [70, 112, 46], leaf: [11, 9], count: 70, lobed: true }, fol: { amp: 0.2, flutter: 0.04 } },
  quince: { shape: 'sphere', R: 2.4, H: 3.4, trunk: 1.6, cards: 220, card: 1.05, tex: { seed: 35, hue: [86, 116, 52], leaf: [8, 5], count: 130, fruit: { n: 6, r: 7, col: '#c9a227', hi: '#f2e07a' } }, fol: { amp: 0.25, flutter: 0.03 } },
  poplar: { shape: 'irregular', R: 3.6, H: 8.5, trunk: 4.5, cards: 380, card: 1.5, tex: { seed: 36, hue: [98, 118, 78], leaf: [7, 5], count: 150 }, fol: { amp: 0.35, flutter: 0.06 } },
  willow: { shape: 'sphere', R: 3.2, H: 5.0, trunk: 2.4, cards: 300, card: 1.5, tex: { seed: 37, hue: [96, 120, 60], leaf: [10, 2], count: 170 }, fol: { amp: 0.4, flutter: 0.05 } },
  tamarisk: { shape: 'irregular', R: 2.6, H: 3.6, trunk: 1.0, cards: 260, card: 1.3, tex: { type: 'needle', seed: 42, col: [110, 120, 98], density: 800, len: 8 }, fol: { amp: 0.35, flutter: 0.05 }, bloom: true },
  cypress: { shape: 'spindle', R: 1.25, H: 11, trunk: 0.6, cards: 360, card: 1.1, tex: { type: 'needle', seed: 43, col: [40, 62, 38], density: 1300, len: 7 }, fol: { amp: 0.18, flutter: 0.02 }, core: true },
  cedar: { shape: 'tiered', R: 5.0, H: 10, trunk: 3.0, cards: 420, card: 1.7, tex: { type: 'needle', seed: 44, col: [52, 74, 50], density: 1200, len: 6 }, fol: { amp: 0.15, flutter: 0.02 } },
  pine: { shape: 'umbrella', R: 4.0, H: 4.0, trunk: 7.0, cards: 300, card: 1.5, tex: { type: 'needle', seed: 45, col: [54, 80, 48], density: 1200, len: 9 }, fol: { amp: 0.15, flutter: 0.02 } },
  shrub: { shape: 'bush', R: 0.9, H: 1.1, trunk: 0, cards: 46, card: 0.7, tex: { seed: 38, hue: [70, 104, 50], leaf: [6, 3], count: 160 }, fol: { amp: 0.4, flutter: 0.03 } },
  herb: { shape: 'bush', R: 0.5, H: 0.6, trunk: 0, cards: 18, card: 0.55, tex: { seed: 39, hue: [92, 120, 60], leaf: [4, 2], count: 200 }, fol: { amp: 0.4, flutter: 0.02 } },
};

function buildSpecies(name) {
  const s = SPECIES[name]; const r = mulberry32(name.length * 997 + s.cards);
  const parts = {};
  // leaves
  const pts = crownPoints(s.shape, s.cards, s.R, s.H, s.trunk, r);
  const center = new V3(0, s.trunk + s.H * 0.5, 0);
  parts.leaves = cardCluster(pts, { size: s.card, center, r });
  // trunk + scaffold branches
  if (s.trunk > 0) {
    const gs = []; const top = new V3((r() - 0.5) * 0.4, s.trunk + s.H * 0.35, (r() - 0.5) * 0.4);
    const tr = Math.max(0.12, s.R * 0.07);
    gs.push(branchCyl(new V3(0, -0.3, 0), top, tr, tr * 0.6, 7));
    const nb = s.shape === 'spindle' ? 0 : 5;
    for (let i = 0; i < nb; i++) {
      const a = i / nb * Math.PI * 2 + r(); const from = top.clone().multiplyScalar(0.6 + r() * 0.3);
      const to = new V3(Math.cos(a) * s.R * 0.7, s.trunk + s.H * (0.4 + r() * 0.35), Math.sin(a) * s.R * 0.7);
      gs.push(branchCyl(from, to, tr * 0.55, tr * 0.2, 5));
    }
    if (s.shape === 'tiered') for (let l = 0; l < 5; l++) for (let k = 0; k < 4; k++) { const a = k * 1.57 + l; const y = s.trunk + (l / 5 + 0.1) * s.H; gs.push(branchCyl(new V3(0, y, 0), new V3(Math.cos(a) * s.R * (1 - l * 0.17), y + 0.2, Math.sin(a) * s.R * (1 - l * 0.17)), tr * 0.4, tr * 0.15, 4)); }
    parts.trunk = mergeGeometries(gs.map((g) => g.toNonIndexed()));
  }
  if (s.core) { // dense dark core so a cypress reads as solid
    const prof = []; for (let i = 0; i <= 12; i++) { const y = i / 12; prof.push(new THREE.Vector2(Math.pow(Math.sin(Math.PI * Math.pow(y, 0.75)), 0.9) * s.R * 0.62 + 0.01, s.trunk + y * s.H)); }
    parts.core = new THREE.LatheGeometry(prof, 10);
  }
  return parts;
}

const CACHE = {};
/**
 * Plants a species at an array of {x,y,z,s,rot}. Returns a Group of InstancedMeshes.
 */
export function plant(name, spots, { castShadow = true, tint = null } = {}) {
  const s = SPECIES[name]; const parts = CACHE[name] || (CACHE[name] = buildSpecies(name));
  const grp = new THREE.Group(); grp.name = name;
  const r = mulberry32(spots.length * 31 + name.length);
  const mats = {
    leaves: leafMat(name, s.tex, s.fol),
    trunk: barkMat(),
    core: (() => { const m = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.10, 0.16, 0.09), roughness: 0.9 }); foliage(m, { amp: s.fol.amp, flutter: 0, transl: 0.2, keepNormals: false }); return m; })(),
  };
  const dummy = new THREE.Object3D(); const col = new THREE.Color();
  for (const key of ['trunk', 'core', 'leaves']) {
    if (!parts[key]) continue;
    const im = new THREE.InstancedMesh(parts[key], mats[key], spots.length);
    spots.forEach((p, i) => {
      dummy.position.set(p.x, p.y, p.z); dummy.rotation.set(0, p.rot ?? r() * 6.28, 0); dummy.scale.setScalar(p.s ?? (0.8 + r() * 0.45)); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix);
      if (key === 'leaves') {
        const v = 0.82 + r() * 0.3; col.setRGB(v * (tint ? tint[0] : 1), v * (tint ? tint[1] : 1), v * (tint ? tint[2] : 1));
        if (s.bloom && r() < 0.6) col.setRGB(1.25, 0.95, 1.05); // tamarisk in autumn bloom: pinkish haze
        im.setColorAt(i, col);
      }
    });
    im.castShadow = castShadow; im.receiveShadow = true; im.frustumCulled = false; grp.add(im);
  }
  return grp;
}

/* ---------- Date palm (Phoenix dactylifera) ---------- */
let PALM; const PALM_VARIANTS = {};
function buildPalm(variant, lod = 0) {
  const r = mulberry32(900 + variant); const H = 11 + variant * 2.2;
  // gently curving trunk
  const lean = new V3((r() - 0.5) * 1.6, 0, (r() - 0.5) * 1.6);
  const pathPt = (t) => new V3(lean.x * t * t, t * H, lean.z * t * t);
  const curve = new THREE.CatmullRomCurve3([0, 0.25, 0.5, 0.75, 1].map(pathPt));
  const trunk = new THREE.TubeGeometry(curve, lod ? 4 : 14, 0.3, lod ? 5 : 8, false);
  // taper: scale radius by height
  const p = trunk.attributes.position; const top = pathPt(1);
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); const t = y / H; const c = pathPt(t); const k = 1.15 - 0.3 * t + (t > 0.93 ? (t - 0.93) * 6 : 0); p.setXYZ(i, c.x + (p.getX(i) - c.x) * k, y, c.z + (p.getZ(i) - c.z) * k); }
  trunk.computeVertexNormals();
  // UV: repeat bark pattern vertically
  const uvA = trunk.attributes.uv; for (let i = 0; i < uvA.count; i++) uvA.setXY(i, uvA.getX(i) * 2, uvA.getY(i) * H / 1.2);
  // fronds
  const pos = [], nor = [], uv = [], col = [], idx = [];
  const NF = lod ? 16 : 30;
  for (let f = 0; f < NF; f++) {
    const age = f / NF; // 0 young (upright) .. 1 old (drooping)
    const az = f * 2.39996 + r() * 0.3; const elev = THREE.MathUtils.lerp(1.15, -0.55, age) + (r() - 0.5) * 0.25;
    const L = 3.6 + r() * 1.0 - age * 0.4; const W = 1.25; const segs = lod ? 3 : 9;
    const dir0 = new V3(Math.cos(az) * Math.cos(elev), Math.sin(elev), Math.sin(az) * Math.cos(elev));
    const side = new V3(-Math.sin(az), 0, Math.cos(az));
    const dry = age > 0.86; const base = pos.length / 3;
    let P = top.clone().add(new V3(0, 0.2, 0)); let d = dir0.clone();
    for (let k = 0; k <= segs; k++) {
      const t = k / segs; const up = new V3().crossVectors(side, d).normalize().multiplyScalar(-1);
      const w = W * Math.sin(Math.min(1, t * 1.3) * Math.PI * 0.5 + 0.12) * (1 - t * 0.5);
      const fold = up.clone().multiplyScalar(w * 0.28);
      const L1 = P.clone().sub(side.clone().multiplyScalar(w / 2)).add(fold), C = P.clone(), R1 = P.clone().add(side.clone().multiplyScalar(w / 2)).add(fold);
      for (const [v, u] of [[L1, 0], [C, 0.5], [R1, 1]]) { pos.push(v.x, v.y, v.z); nor.push(up.x * 0.6, Math.abs(up.y) * 0.6 + 0.4, up.z * 0.6); uv.push(u, t); }
      const c = dry ? [0.62, 0.5, 0.33] : [1, 1, 1]; for (let j = 0; j < 3; j++) col.push(...c);
      P = P.add(d.clone().multiplyScalar(L / segs)); d.y -= 0.11 + age * 0.06; d.normalize();
    }
    for (let k = 0; k < segs; k++) { const a = base + k * 3; idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4, a + 1, a + 4, a + 2, a + 2, a + 4, a + 5); }
  }
  const fr = new THREE.BufferGeometry();
  fr.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); fr.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  fr.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); fr.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); fr.setIndex(idx);
  // date bunches (ripe in late October: amber-brown)
  const dates = []; for (let b = 0; b < 5; b++) { const a = b * 1.3 + r(); const g = new THREE.SphereGeometry(0.2, 6, 5); g.scale(1, 1.7, 1); g.translate(top.x + Math.cos(a) * 0.5, top.y - 0.45, top.z + Math.sin(a) * 0.5); dates.push(g); }
  return { trunk, fronds: fr, dates: mergeGeometries(dates) };
}

export function palms(spots, { castShadow = true, lod = 0 } = {}) {
  if (!PALM) {
    const frondMap = T.palmFrondTexture({}); const bark = T.palmTrunkTexture({});
    PALM = {
      frondMat: foliage(new THREE.MeshStandardMaterial({ map: frondMap, vertexColors: true, alphaTest: 0.4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.7 }), { amp: 0.06, flutter: 0.05, transl: 0.7 }),
      trunkMat: foliage(new THREE.MeshStandardMaterial({ map: bark, roughness: 0.95 }), { amp: 0.06, flutter: 0, transl: 0, keepNormals: false }),
      dateMat: foliage(new THREE.MeshStandardMaterial({ color: 0x5e3416, roughness: 0.55 }), { amp: 0.06, flutter: 0, transl: 0.2, keepNormals: false }),
    };
  }
  const variants = PALM_VARIANTS[lod] || (PALM_VARIANTS[lod] = [0, 1, 2].map((v) => buildPalm(v, lod)));
  const grp = new THREE.Group(); grp.name = 'palms'; const r = mulberry32(spots.length + 5);
  const byVar = [[], [], []]; spots.forEach((s, i) => byVar[s.v ?? (i % 3)].push(s));
  const dummy = new THREE.Object3D(); const col = new THREE.Color();
  byVar.forEach((list, v) => {
    if (!list.length) return; const g = variants[v];
    for (const [geo, mat] of [[g.trunk, PALM.trunkMat], [g.fronds, PALM.frondMat], [g.dates, PALM.dateMat]]) {
      const im = new THREE.InstancedMesh(geo, mat, list.length);
      list.forEach((p, i) => { dummy.position.set(p.x, p.y, p.z); dummy.rotation.set(0, p.rot ?? r() * 6.28, 0); dummy.scale.setScalar(p.s ?? (0.75 + r() * 0.4)); dummy.updateMatrix(); im.setMatrixAt(i, dummy.matrix); if (mat === PALM.frondMat) { const k = 0.85 + r() * 0.25; im.setColorAt(i, col.setRGB(k, k, k * 0.95)); } });
      im.castShadow = castShadow; im.receiveShadow = true; im.frustumCulled = false; grp.add(im);
    }
  });
  return grp;
}

/* ---------- Reeds (Phragmites australis) ---------- */
export function reeds(spots) {
  const map = T.reedTexture({});
  const m = foliage(new THREE.MeshStandardMaterial({ map, alphaTest: 0.4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.8 }), { amp: 0.6, flutter: 0.03, transl: 0.7 });
  const gs = []; for (let k = 0; k < 3; k++) { const g = new THREE.PlaneGeometry(3, 3.4); g.translate(0, 1.7, 0); g.rotateY(k * Math.PI / 3); gs.push(g); }
  const geo = mergeGeometries(gs); const nA = geo.attributes.normal; for (let i = 0; i < nA.count; i++) nA.setXYZ(i, 0, 1, 0);
  const im = new THREE.InstancedMesh(geo, m, spots.length); const d = new THREE.Object3D(); const r = mulberry32(17); const c = new THREE.Color();
  spots.forEach((p, i) => { d.position.set(p.x, p.y, p.z); d.rotation.set(0, r() * 6.28, 0); d.scale.set(1, 0.8 + r() * 0.5, 1); d.updateMatrix(); im.setMatrixAt(i, d.matrix); const k = 0.8 + r() * 0.3; im.setColorAt(i, c.setRGB(k, k, k * 0.9)); });
  im.receiveShadow = true; im.castShadow = true; im.frustumCulled = false; return im;
}

/* ---------- Vines trailing over parapets ---------- */
export function vines(spots) {
  // spots: {x,y,z, ry, len}
  const map = T.vineTexture({});
  const m = foliage(new THREE.MeshStandardMaterial({ map, alphaTest: 0.4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.75 }), { amp: -0.06, flutter: 0.03, transl: 0.5 });
  const g = new THREE.PlaneGeometry(2.4, 1, 1, 6); g.translate(0, -0.5, 0);
  // slight outward bulge so vines drape over the parapet lip
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setZ(i, 0.35 * Math.sin(-y * Math.PI) * (1 + y * 0.3)); }
  const nA = g.attributes.normal; for (let i = 0; i < nA.count; i++) nA.setXYZ(i, 0, 0.3, 1);
  const im = new THREE.InstancedMesh(g, m, spots.length); const d = new THREE.Object3D(); const r = mulberry32(19); const c = new THREE.Color();
  spots.forEach((s, i) => { d.position.set(s.x, s.y, s.z); d.rotation.set(0, s.ry, 0); d.scale.set(1 + r() * 0.4, s.len, 1); d.updateMatrix(); im.setMatrixAt(i, d.matrix); const k = 0.8 + r() * 0.35; im.setColorAt(i, c.setRGB(k, k, k)); });
  im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; return im;
}
