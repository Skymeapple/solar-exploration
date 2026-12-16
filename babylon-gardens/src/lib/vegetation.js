// Vegetation generators. Every species is built once as geometry and drawn with InstancedMesh.
// Season: late October at Babylon. Irrigated gardens are still green, but fig, pomegranate, quince, vine and the
// Euphrates poplar are starting to turn; dates, pomegranates and quinces are ripe; tamarisk and reeds are in plume.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mulberry32 } from './rng.js';
import * as T from './textures.js';
import { foliage, triplanar } from './materials.js';

const V3 = THREE.Vector3; const UP = new V3(0, 1, 0);

/* ---------- geometry helpers ---------- */
// points: array of V3 card centres. Normals point away from the crown centre (soft volumetric shading).
// plates: share of near-horizontal cards (cedar foliage plates); hang: share of vertical drooping sprays.
function cardCluster(points, { size = 1.0, center = new V3(), upBias = 0.35, r = Math.random, sizeJitter = 0.4, hang = 0, plates = 0 }) {
  const pos = [], nor = [], uv = [], idx = [];
  points.forEach((p) => {
    const s = size * (1 - sizeJitter / 2 + r() * sizeJitter);
    const n = p.clone().sub(center); n.y += upBias * n.length(); n.normalize();
    let ax, bx; const mode = r(); let c = p;
    if (mode < plates) {
      ax = new V3(r() - 0.5, 0, r() - 0.5).normalize();
      bx = new V3().crossVectors(ax, UP).normalize();
      const tilt = (r() - 0.5) * 0.8; bx.multiplyScalar(Math.cos(tilt)).addScaledVector(UP, Math.sin(tilt));
      n.lerp(UP, 0.55).normalize();
    } else if (mode < plates + hang) {
      ax = new V3(r() - 0.5, 0, r() - 0.5).normalize(); bx = UP.clone(); c = p.clone().addScaledVector(UP, -s * 0.35);
    } else {
      ax = new V3(r() - 0.5, r() - 0.5, r() - 0.5).normalize();
      bx = new V3().crossVectors(ax, new V3(r() - 0.5, r() - 0.5, r() - 0.5)).normalize();
    }
    const a = ax.multiplyScalar(s / 2), b = bx.multiplyScalar(s / 2);
    const base = pos.length / 3;
    for (const q of [c.clone().sub(a).sub(b), c.clone().add(a).sub(b), c.clone().add(a).add(b), c.clone().sub(a).add(b)]) { pos.push(q.x, q.y, q.z); nor.push(n.x, n.y, n.z); }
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

// position + normal + vertex colour only (so different primitives can be merged into one vertex-coloured mesh)
function colored(g, col, jit = 0, r = Math.random) {
  const ng = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(ng.attributes)) if (k !== 'position' && k !== 'normal') ng.deleteAttribute(k);
  const n = ng.attributes.position.count; const c = new Float32Array(n * 3); const k = 1 + (r() - 0.5) * jit;
  for (let i = 0; i < n; i++) { c[i * 3] = col.r * k; c[i * 3 + 1] = col.g * k; c[i * 3 + 2] = col.b * k; }
  ng.setAttribute('color', new THREE.BufferAttribute(c, 3)); return ng;
}
const C = (hex) => new THREE.Color(hex);

function crownPoints(shape, n, R, H, base, r) {
  const pts = []; const offs = [0, 1, 2, 3, 4, 5].map(() => [(r() - 0.5) * 0.28, (r() - 0.5) * 0.28]);
  let guard = 0;
  while (pts.length < n && guard++ < n * 400) {
    let x = (r() * 2 - 1), y = r(), z = (r() * 2 - 1);
    let ok = false; const rr = Math.hypot(x, z);
    if (shape === 'sphere') { const d = Math.hypot(x, (y - 0.5) * 2, z); ok = d < 1 && d > 0.45; }
    else if (shape === 'spindle') { const prof = Math.pow(Math.sin(Math.PI * Math.pow(y, 0.75)), 0.9); ok = rr < prof && rr > prof * 0.55; }
    else if (shape === 'cone') { const prof = Math.pow(1 - y, 0.85) * 0.92 + 0.08; ok = rr < prof && rr > prof * 0.45; }
    else if (shape === 'umbrella') ok = Math.hypot(x, (y - 0.6) * 3, z) < 1 && y > 0.35;
    else if (shape === 'irregular') { const lobe = 0.75 + 0.35 * Math.sin(Math.atan2(z, x) * 3 + y * 5); const d = Math.hypot(x, (y - 0.5) * 2, z); ok = d < lobe && d > 0.4 * lobe; }
    else if (shape === 'tiered') { // cedar of Lebanon: flat, layered plates, widest at the bottom, drooping at the tips
      const L = 5; const layer = Math.min(L - 1, Math.floor(y * L)); const ly = (layer + 0.5) / L; const lr = 1 - layer * 0.16;
      ok = Math.abs(y - ly) < 0.065 && rr < lr && rr > 0.1;
      if (ok) { y -= 0.05 * (rr / lr) * (rr / lr); x += offs[layer][0]; z += offs[layer][1]; }
    }
    else if (shape === 'bush') ok = Math.hypot(x, (y - 0.4) * 2.2, z) < 1;
    if (ok) pts.push(new V3(x * R, base + y * H, z * R));
  }
  return pts;
}

/* ---------- species ---------- */
const MATS = {};
// Cheap view-independent transmission / sky-and-bounce fill for foliage: light scattered through the crown, strongest on
// the side facing away from the sun, but present everywhere, so dense masses (cypress, juniper, cedar) in the low
// sun's shade are dark green rather than black holes. Chained after the materials.js foliage() hook.
function transmit(m, k = 0.3) {
  const prev = m.onBeforeCompile; const key = m.customProgramCacheKey.bind(m);
  m.onBeforeCompile = (sh) => {
    prev(sh); sh.uniforms.uTransK = { value: k };
    // fruit painted into the leaf cards is opaque: red-dominant texels (pomegranate, r-g ~0.3 in linear) get no
    // transmission, so in contre-jour (s5a) they silhouette as dark garnet beads instead of glowing scarlet. Autumn-yellow
    // leaves (r-g < 0.15) keep it; quince ochre is about half masked. Applied to the foliage() back-light term too.
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uTransK;\nfloat fruitKeep( vec3 c ) { return 1.0 - 0.97 * smoothstep( 0.12, 0.28, c.r - c.g ); }')
      .replace('gl_FragColor.rgb += diffuseColor.rgb * fogSunColor * uTransl', 'gl_FragColor.rgb += diffuseColor.rgb * fogSunColor * fruitKeep( diffuseColor.rgb ) * uTransl')
      .replace('#include <fog_fragment>', `
      #ifdef USE_FOG
      { vec3 Lv = normalize( ( viewMatrix * vec4( fogSunDir, 0.0 ) ).xyz );
        float back = max( dot( -normalize( normal ), Lv ), 0.0 );
        gl_FragColor.rgb += diffuseColor.rgb * fogSunColor * uTransK * ( 0.35 + 0.65 * back ) * fruitKeep( diffuseColor.rgb ); }
      #endif
      #include <fog_fragment>`);
  };
  m.customProgramCacheKey = () => key() + `_tr${k}_fm`; return m;
}
function leafMat(key, texOpts, foliageOpts = {}, matOpts = {}, trans = 0.3) {
  if (MATS[key]) return MATS[key];
  const map = texOpts.type === 'needle' ? T.needleCardTexture(texOpts) : T.leafCardTexture(texOpts);
  const m = new THREE.MeshStandardMaterial({ map, alphaTest: 0.3, side: THREE.DoubleSide, roughness: 0.75, metalness: 0, alphaToCoverage: true, ...matOpts });
  foliage(m, foliageOpts); if (trans) transmit(m, trans); MATS[key] = m; return m;
}
const barkMat = (() => { let m; return () => m || (m = (() => { const t = T.plasterTextures({ base: [92, 76, 60], seed: 77, size: 256 }); const mm = new THREE.MeshStandardMaterial({ color: 0xffffff, map: t.map, normalMap: t.normalMap, roughness: 0.95 }); triplanar(mm, 1.5, 1.0); foliage(mm, { amp: 0.25, flutter: 0, transl: 0, keepNormals: false }); return mm; })()); })();

// old grapevine stock: grey-brown, exfoliating in long shaggy strips (static: it is tied to the arbour post, no wind)
const stockMat = (() => { let m; return () => m || (m = (() => { const t = T.plasterTextures({ base: [74, 64, 54], seed: 79, size: 256 }); const mm = new THREE.MeshStandardMaterial({ color: 0xffffff, map: t.map, normalMap: t.normalMap, roughness: 0.97 }); triplanar(mm, 6.0, 1.0); return mm; })()); })();
const smoothstepJS = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// autumn: list of [share of instances, rgb multiplier] (per-instance leaf tint); stems: extra leaning stems from the base
export const SPECIES = {
  pomegranate: { shape: 'sphere', R: 2.2, H: 3.2, trunk: 1.4, cards: 230, card: 1.05, tex: { seed: 33, hue: [92, 120, 42], leaf: [8, 3], count: 160, yellow: 0.06, fruit: { n: 2, r: 15, col: '#9c2a1a', hi: '#e07a50', rim: '#4a120a', calyx: '#5a1a10', split: 0.25 } }, fol: { amp: 0.25, flutter: 0.03 }, autumn: [[0.3, [1.35, 1.2, 0.5]]], stems: 2 },
  fig: { shape: 'umbrella', R: 4.2, H: 4.0, trunk: 2.2, cards: 260, card: 1.6, tex: { seed: 34, hue: [88, 128, 52], leaf: [11, 9], count: 70, lobed: true, yellow: 0.06 }, fol: { amp: 0.2, flutter: 0.04 }, autumn: [[0.25, [1.3, 1.15, 0.6]]] },
  // Cydonia: broad leaves with felted grey backs; few large, lumpy, pear-shaped deep golden-ochre fruit (not lemon-yellow)
  quince: { shape: 'sphere', R: 2.4, H: 3.4, trunk: 1.6, cards: 220, card: 1.05, tex: { seed: 35, hue: [104, 122, 88], under: [150, 160, 140], leaf: [8, 5], count: 130, yellow: 0.06, fruit: { n: 2, r: 13, col: '#a88420', hi: '#d0b45a', rim: '#6e5212', pear: true, fuzz: 'rgba(220,214,190,0.35)' } }, fol: { amp: 0.25, flutter: 0.03 }, autumn: [[0.2, [1.3, 1.1, 0.55]]] },
  // Populus euphratica: grey-green, glaucous, open and irregular, often leaning or multi-stemmed; turns gold in Oct-Nov
  poplar: { shape: 'irregular', R: 3.4, H: 8.0, trunk: 3.6, cards: 240, card: 1.5, tex: { seed: 36, hue: [132, 142, 112], leaf: [6, 4], count: 120, yellow: 0.12 }, fol: { amp: 0.35, flutter: 0.06 }, autumn: [[0.3, [1.3, 1.12, 0.55]], [0.1, [1.45, 1.2, 0.4]]], stems: 2, tilt: 0.12 },
  willow: { shape: 'sphere', R: 3.2, H: 5.0, trunk: 2.4, cards: 300, card: 1.5, tex: { seed: 37, hue: [96, 120, 60], leaf: [10, 2], count: 170 }, fol: { amp: 0.4, flutter: 0.05 }, autumn: [[0.15, [1.2, 1.15, 0.7]]] },
  // tamarisk: feathery glaucous grey-green with pale pink plumes at the twig tips on part of the instances
  tamarisk: { shape: 'irregular', R: 2.6, H: 3.6, trunk: 1.0, cards: 260, card: 1.3, upBias: 0.1, hang: 0.5, tex: { type: 'needle', seed: 42, col: [142, 152, 132], density: 1100, len: 8, lw: 1.2 }, fol: { amp: 0.35, flutter: 0.05, transl: 0.2 }, stems: 3, tilt: 0.1,
    bloom: { frac: 0.6, cards: 40, card: 1.0, tex: { type: 'needle', seed: 46, col: [236, 170, 190], density: 500, len: 4, lw: 1.3 } } },
  cypress: { shape: 'spindle', R: 1.25, H: 11, trunk: 0.6, cards: 520, card: 1.3, tex: { type: 'needle', seed: 43, col: [36, 56, 36], density: 1300, len: 7 }, fol: { amp: 0.18, flutter: 0.02, transl: 0.12 }, core: 0.45, trans: 0.45, tilt: 0.015, mat: { alphaTest: 0.4 } }, // alphaTest 0.4: less edge 'hair' against bright sky
  juniper: { shape: 'cone', R: 1.6, H: 5.0, trunk: 0.4, cards: 300, card: 1.0, tex: { type: 'needle', seed: 47, col: [46, 64, 52], density: 1300, len: 5 }, fol: { amp: 0.2, flutter: 0.02, transl: 0.12 }, core: 0.3, trans: 0.45, tilt: 0.04 },
  cedar: { shape: 'tiered', R: 5.0, H: 10, trunk: 3.0, cards: 750, card: 2.0, plates: 0.8, tex: { type: 'needle', seed: 44, col: [44, 66, 58], density: 1500, len: 6 }, fol: { amp: 0.15, flutter: 0.02, transl: 0.15 }, trans: 0.45 },
  // Aleppo / Calabrian pine (Zagros import): irregular, open, conical-to-rounded, yellow-green
  pine: { shape: 'irregular', R: 3.2, H: 6.5, trunk: 3.5, cards: 260, card: 1.4, tex: { type: 'needle', seed: 45, col: [78, 100, 58], density: 900, len: 11 }, fol: { amp: 0.15, flutter: 0.02, transl: 0.3 }, trans: 0.45, tilt: 0.06 },
  oak: { shape: 'irregular', R: 3.4, H: 5.0, trunk: 2.2, cards: 260, card: 1.4, tex: { seed: 48, hue: [84, 104, 60], leaf: [8, 4], count: 120, yellow: 0.05 }, fol: { amp: 0.2, flutter: 0.03 }, autumn: [[0.25, [1.25, 1.05, 0.6]]] },
  olive: { shape: 'sphere', R: 2.3, H: 2.8, trunk: 1.3, cards: 200, card: 1.0, tex: { seed: 49, hue: [118, 128, 104], leaf: [7, 1.6], count: 200 }, fol: { amp: 0.22, flutter: 0.04, transl: 0.4 }, stems: 2, tilt: 0.08 },
  almond: { shape: 'sphere', R: 2.4, H: 3.0, trunk: 1.4, cards: 190, card: 1.05, tex: { seed: 50, hue: [100, 124, 64], leaf: [8, 2], count: 150, yellow: 0.15 }, fol: { amp: 0.25, flutter: 0.04 }, autumn: [[0.5, [1.35, 1.15, 0.55]]] },
  shrub: { shape: 'bush', R: 0.9, H: 1.1, trunk: 0, cards: 46, card: 0.7, tex: { seed: 38, hue: [70, 104, 50], leaf: [6, 3], count: 160 }, fol: { amp: 0.4, flutter: 0.03 } },
  // myrtle / box: dark small-leaved hedging
  hedge: { shape: 'bush', R: 0.8, H: 1.0, trunk: 0, cards: 40, card: 0.65, tex: { seed: 52, hue: [48, 74, 44], leaf: [4, 2], count: 220 }, fol: { amp: 0.3, flutter: 0.02 } },
  herb: { shape: 'bush', R: 0.5, H: 0.6, trunk: 0, cards: 18, card: 0.55, tex: { seed: 39, hue: [92, 120, 60], leaf: [4, 2], count: 200 }, fol: { amp: 0.4, flutter: 0.02 } },
  // grey aromatic herbs (thyme, sage, wormwood) for variety in the herb beds
  herbGrey: { shape: 'bush', R: 0.45, H: 0.5, trunk: 0, cards: 16, card: 0.5, tex: { seed: 53, hue: [122, 130, 104], leaf: [3, 1.4], count: 260 }, fol: { amp: 0.4, flutter: 0.02 } },
};
export const CROWN_R = Object.fromEntries(Object.entries(SPECIES).map(([k, s]) => [k, s.R]));

function buildSpecies(name) {
  const s = SPECIES[name]; const r = mulberry32(name.length * 997 + s.cards);
  const parts = {};
  // leaves
  const pts = crownPoints(s.shape, s.cards, s.R, s.H, s.trunk, r);
  const center = new V3(0, s.trunk + s.H * 0.5, 0);
  parts.leaves = cardCluster(pts, { size: s.card, center, r, upBias: s.upBias ?? 0.35, hang: s.hang || 0, plates: s.plates || 0 });
  // trunk + branches (conifers carry no scaffold branches: their foliage hides the stem)
  if (s.trunk > 0) {
    const gs = []; const top = new V3((r() - 0.5) * 0.4, s.trunk + s.H * 0.35, (r() - 0.5) * 0.4);
    const tr = Math.max(0.12, s.R * 0.07);
    gs.push(branchCyl(new V3(0, -0.3, 0), top, tr, tr * 0.6, 7));
    const conifer = ['spindle', 'tiered', 'cone'].includes(s.shape);
    const nb = conifer ? 0 : 5;
    for (let i = 0; i < nb; i++) {
      const a = i / nb * Math.PI * 2 + r(); const from = top.clone().multiplyScalar(0.6 + r() * 0.3);
      const to = new V3(Math.cos(a) * s.R * 0.55, s.trunk + s.H * (0.4 + r() * 0.3), Math.sin(a) * s.R * 0.55);
      gs.push(branchCyl(from, to, tr * 0.55, tr * 0.2, 5));
    }
    for (let k = 0; k < (s.stems || 0); k++) { // multi-stemmed habit
      const a = r() * Math.PI * 2; const to = new V3(Math.cos(a) * s.R * 0.32, s.trunk + s.H * (0.2 + r() * 0.2), Math.sin(a) * s.R * 0.32);
      gs.push(branchCyl(new V3(0, -0.3, 0), to, tr * 0.7, tr * 0.35, 5));
    }
    if (s.shape === 'tiered') for (let l = 0; l < 5; l++) for (let k = 0; k < 6; k++) {
      const a = k * Math.PI / 3 + l * 0.7 + r() * 0.3; const lr = 1 - l * 0.16; const y = s.trunk + ((l + 0.5) / 5) * s.H - 0.15;
      gs.push(branchCyl(new V3(0, y - 0.3, 0), new V3(Math.cos(a) * s.R * 0.8 * lr * 0.8, y, Math.sin(a) * s.R * 0.8 * lr * 0.8), tr * 0.4, tr * 0.12, 4));
    }
    parts.trunk = mergeGeometries(gs.map((g) => g.toNonIndexed()));
  }
  if (s.core) { // dense dark inner volume so a cypress / juniper reads as solid, kept well inside the needle shell
    const prof = []; for (let i = 0; i <= 12; i++) {
      const y = i / 12; const p = s.shape === 'cone' ? Math.pow(1 - y, 0.85) * 0.92 + 0.08 : Math.pow(Math.sin(Math.PI * Math.pow(y, 0.75)), 0.9);
      prof.push(new THREE.Vector2(p * s.R * s.core + 0.01, s.trunk + y * s.H * 0.82));
    }
    parts.core = new THREE.LatheGeometry(prof, 10);
  }
  if (s.bloom) { // pink plumes at the crown periphery
    const all = crownPoints(s.shape, s.bloom.cards * 4, s.R, s.H, s.trunk, r);
    const outer = all.filter((p) => Math.hypot(p.x, (p.y - center.y) * 2 * s.R / s.H, p.z) > s.R * 0.62).slice(0, s.bloom.cards);
    parts.bloom = cardCluster(outer, { size: s.bloom.card, center, r, upBias: 0.3, hang: 0.5 });
  }
  return parts;
}

const CACHE = {};
/**
 * Plants a species at an array of {x,y,z,s,rot,tint}. Returns a Group of InstancedMeshes.
 * Per instance: brightness variation, optional tint, and the species' autumn shares.
 */
export function plant(name, spots, { castShadow = true, tint = null } = {}) {
  const s = SPECIES[name]; const parts = CACHE[name] || (CACHE[name] = buildSpecies(name));
  const grp = new THREE.Group(); grp.name = name;
  const r = mulberry32(spots.length * 31 + name.length);
  const mats = {
    leaves: leafMat(name, s.tex, s.fol, s.mat || {}, s.trans ?? 0.3),
    trunk: barkMat(),
    core: parts.core ? (() => { const m = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.075, 0.11, 0.065), roughness: 1 }); foliage(m, { amp: s.fol.amp, flutter: 0, transl: 0, keepNormals: false }); return transmit(m, 0.3); })() : null,
    bloom: s.bloom ? leafMat(name + '_bloom', s.bloom.tex, { ...s.fol, transl: 0.5 }) : null,
  };
  const dummy = new THREE.Object3D();
  const inst = spots.map((p) => {
    const tl = p.tilt ?? s.tilt ?? 0.03;
    dummy.position.set(p.x, p.y, p.z); dummy.rotation.set((r() - 0.5) * 2 * tl, p.rot ?? r() * 6.28, (r() - 0.5) * 2 * tl); dummy.scale.setScalar(p.s ?? (0.8 + r() * 0.45)); dummy.updateMatrix();
    const v = 0.84 + r() * 0.28; const c = [v, v, v];
    for (const t of [tint, p.tint]) if (t) for (let k = 0; k < 3; k++) c[k] *= t[k];
    let rr = r(); for (const [f, k] of (p.autumn === false ? [] : s.autumn || [])) { if (rr < f) { for (let j = 0; j < 3; j++) c[j] *= k[j]; break; } rr -= f; }
    return { m: dummy.matrix.clone(), c: new THREE.Color(...c), bloom: s.bloom && r() < s.bloom.frac };
  });
  for (const key of ['trunk', 'core', 'leaves', 'bloom']) {
    if (!parts[key]) continue;
    const list = key === 'bloom' ? inst.filter((o) => o.bloom) : inst; if (!list.length) continue;
    const im = new THREE.InstancedMesh(parts[key], mats[key], list.length);
    list.forEach((o, i) => { im.setMatrixAt(i, o.m); if (key === 'leaves') im.setColorAt(i, o.c); if (key === 'bloom') im.setColorAt(i, new THREE.Color(0.9 + (i % 3) * 0.06, 0.9, 0.9)); });
    im.castShadow = castShadow && key !== 'bloom'; im.receiveShadow = true; im.frustumCulled = false; grp.add(im);
  }
  return grp;
}

/* ---------- Date palm (Phoenix dactylifera) ---------- */
let PALM; const PALM_VARIANTS = {};
const DATE_COLS = [0xb0661e, 0x9a5a1e, 0xc8862a, 0x8a4418, 0xc8962e]; // amber, amber-brown, orange, deep amber, khalal yellow
const TAMR = [0x6e3014, 0x5e2a12, 0x7a3a1a]; // fully ripe tamr: deep amber-brown to dark brown (~30 % of bunches)
const dateCol = (r) => (r() < 0.3 ? TAMR[Math.floor(r() * TAMR.length)] : DATE_COLS[Math.floor(r() * DATE_COLS.length)]);

// One fruiting bunch: an orange stalk arching out from between the frond bases and drooping, carrying a pendant
// broom of orange strands loaded with dates (late-October tamr/rutab stage, amber to orange-brown).
function dateBunch(top, a, r, out) {
  const dir = new V3(Math.cos(a), 0, Math.sin(a)); const stalk = C(0xc98a2b); const base = C(dateCol(r));
  const P0 = top.clone().addScaledVector(dir, 0.26).add(new V3(0, -0.35, 0));
  const P1 = P0.clone().addScaledVector(dir, 0.42).add(new V3(0, 0.05, 0));
  const P2 = P0.clone().addScaledVector(dir, 0.72).add(new V3(0, -0.3, 0));
  const P3 = P0.clone().addScaledVector(dir, 0.82).add(new V3(0, -0.85 - r() * 0.25, 0));
  out.push(colored(branchCyl(P0, P1, 0.045, 0.04, 5), stalk, 0.1, r), colored(branchCyl(P1, P2, 0.04, 0.035, 5), stalk, 0.1, r), colored(branchCyl(P2, P3, 0.035, 0.03, 5), stalk, 0.1, r));
  const L = 0.5 + r() * 0.3, W = 0.3 + r() * 0.06;
  const lean = dir.clone().multiplyScalar(0.12);
  for (let k = 0; k < 14; k++) { // strands (spikelets)
    const b = r() * Math.PI * 2, rad = W * 0.5 * (0.5 + r() * 0.5);
    const end = P3.clone().add(new V3(Math.cos(b) * rad, -L * (0.75 + r() * 0.25), Math.sin(b) * rad)).add(lean);
    out.push(colored(branchCyl(P3, end, 0.009, 0.007, 3), stalk, 0.15, r));
  }
  // inner mass so the bunch reads solid from a distance
  const core = new THREE.IcosahedronGeometry(1, 1); core.scale(0.16, Math.max(0.27, L * 0.45), 0.16); core.translate(P3.x + lean.x * 0.5, P3.y - L * 0.48, P3.z + lean.z * 0.5);
  out.push(colored(core, base.clone().multiplyScalar(0.72), 0.1, r));
  const dg = new THREE.OctahedronGeometry(1, 0);
  for (let k = 0; k < 56; k++) {
    const u = Math.pow(r(), 0.8); const b = r() * Math.PI * 2; const rad = W * 0.5 * (1 - 0.55 * u) * (0.55 + 0.45 * Math.sqrt(r()));
    const g = dg.clone(); g.scale(0.024, 0.038, 0.024); g.rotateZ((r() - 0.5) * 0.8); g.rotateY(r() * 3);
    g.translate(P3.x + Math.cos(b) * rad + lean.x * u, P3.y - 0.06 - u * L, P3.z + Math.sin(b) * rad + lean.z * u);
    const c = base.clone(); if (r() < 0.15) c.set(dateCol(r));
    out.push(colored(g, c, 0.25, r));
  }
}

function buildPalm(variant, lod = 0) {
  const r = mulberry32(900 + variant * 7 + lod * 31); const H = lod ? 11 + variant * 2.2 : 10.5 + variant * 1.1;
  // gently curving trunk
  const lean = new V3((r() - 0.5) * (1.2 + variant * 0.35), 0, (r() - 0.5) * (1.2 + variant * 0.35));
  const pathPt = (t) => new V3(lean.x * t * t, t * H, lean.z * t * t);
  const curve = new THREE.CatmullRomCurve3([0, 0.25, 0.5, 0.75, 1].map(pathPt));
  const trunk = new THREE.TubeGeometry(curve, lod > 1 ? 2 : lod ? 4 : 14, 0.3, lod > 1 ? 4 : lod ? 5 : 8, false);
  // taper: scale radius by height (slight swelling at the foot, none under the crown)
  const p = trunk.attributes.position; const top = pathPt(1);
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); const t = y / H; const c = pathPt(t); const k = 1.15 - 0.3 * t + (t < 0.05 ? (0.05 - t) * 4 : 0); p.setXYZ(i, c.x + (p.getX(i) - c.x) * k, y, c.z + (p.getZ(i) - c.z) * k); }
  trunk.computeVertexNormals();
  { // lower 40 % of the trunk darker and greyer (old weathered boots, soil splash)
    const cA = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const t = p.getY(i) / H; const k = t < 0.4 ? 0.72 + 0.28 * (t / 0.4) : 1; cA[i * 3] = k * (t < 0.4 ? 0.97 : 1); cA[i * 3 + 1] = k; cA[i * 3 + 2] = k * (t < 0.4 ? 1.02 : 1); }
    trunk.setAttribute('color', new THREE.BufferAttribute(cA, 3));
  }
  const uvA = trunk.attributes.uv; for (let i = 0; i < uvA.count; i++) uvA.setXY(i, uvA.getX(i) * 2, uvA.getY(i) * H / 1.6); // one 10-row lattice tile per 1.6 m: boots ~16 cm apart
  // fronds
  const pos = [], nor = [], uv = [], col = [], idx = [];
  const NF = lod > 1 ? 9 : lod ? 16 : 26 + (variant % 3) * 3; // lod 2: very cheap far orchard palms
  for (let f = 0; f < NF; f++) {
    const age = f / NF; // 0 young (upright) .. 1 old (drooping)
    const az = f * 2.39996 + r() * 0.3; const elev = THREE.MathUtils.lerp(1.15, -0.5, age) + (r() - 0.5) * 0.25;
    const L = 3.6 + r() * 1.0 - age * 0.4; const W = lod > 1 ? 1.6 : 1.25; const segs = lod > 1 ? 2 : lod ? 3 : 9;
    const dir0 = new V3(Math.cos(az) * Math.cos(elev), Math.sin(elev), Math.sin(az) * Math.cos(elev));
    const side = new V3(-Math.sin(az), 0, Math.cos(az));
    const dry = lod && age > 0.86; // garden palms are pruned of dead fronds; countryside palms keep a few
    const base = pos.length / 3;
    let P = top.clone().add(new V3(0, 0.2, 0)); let d = dir0.clone();
    for (let k = 0; k <= segs; k++) {
      const t = k / segs; const up = new V3().crossVectors(side, d).normalize().multiplyScalar(-1);
      const w = W * Math.sin(Math.min(1, t * 1.3) * Math.PI * 0.5 + 0.12) * (1 - t * 0.5);
      const fold = up.clone().multiplyScalar(w * 0.45);
      const L1 = P.clone().sub(side.clone().multiplyScalar(w / 2)).add(fold), C0 = P.clone(), R1 = P.clone().add(side.clone().multiplyScalar(w / 2)).add(fold);
      for (const [v, u] of [[L1, 0], [C0, 0.5], [R1, 1]]) { pos.push(v.x, v.y, v.z); nor.push(up.x * 0.6, Math.abs(up.y) * 0.6 + 0.4, up.z * 0.6); uv.push(u, t); }
      const c = dry ? [0.62, 0.5, 0.33] : [1, 1, 1]; for (let j = 0; j < 3; j++) col.push(...c);
      P = P.add(d.clone().multiplyScalar(L / segs)); d.y -= 0.11 + age * 0.06; d.normalize();
    }
    for (let k = 0; k < segs; k++) { const a = base + k * 3; idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4, a + 1, a + 4, a + 2, a + 2, a + 4, a + 5); }
  }
  const fr = new THREE.BufferGeometry();
  fr.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); fr.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  fr.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); fr.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); fr.setIndex(idx);
  // crown extras (vertex-coloured): leaf-base 'boot' under the crown + fruit. 'full' = 8-10 bunches, 'few' = partly harvested
  const boot = [];
  if (!lod) for (let j = 0; j < 3; j++) for (let k = 0; k < 12; k++) {
    const a = k / 12 * Math.PI * 2 + j * 0.26 + r() * 0.1; const y = top.y - 0.1 - j * 0.3; const o = new V3(Math.cos(a), 0, Math.sin(a)), sd = new V3(-Math.sin(a), 0, Math.cos(a));
    const b0 = top.clone().setY(y).addScaledVector(o, 0.25), b1 = top.clone().setY(y + 0.34).addScaledVector(o, 0.42);
    const q = [b0.clone().addScaledVector(sd, -0.09), b0.clone().addScaledVector(sd, 0.09), b1.clone().addScaledVector(sd, 0.05), b1.clone().addScaledVector(sd, -0.05)];
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([q[0], q[1], q[2], q[0], q[2], q[3]].flatMap((v) => [v.x, v.y, v.z]), 3)); g.computeVertexNormals();
    const nA = g.attributes.normal; for (let i = 0; i < nA.count; i++) nA.setXYZ(i, o.x * 0.8, 0.6, o.z * 0.8);
    boot.push(colored(g, C(0x7a6448), 0.3, r));
  }
  const full = [...boot], few = [...boot];
  if (!lod) {
    const NB = 8 + (variant % 3); const a0 = r() * 6.28;
    for (let b = 0; b < NB; b++) { const tmp = []; dateBunch(top, a0 + b / NB * Math.PI * 2 + (r() - 0.5) * 0.3, r, tmp); full.push(...tmp); if (b % 4 === 1) few.push(...tmp); }
  } else if (lod === 1) { // far LOD: four simple amber bunches
    for (let b = 0; b < 4; b++) {
      const a = b * 1.57 + r(); const dir = new V3(Math.cos(a), 0, Math.sin(a)); const P0 = top.clone().addScaledVector(dir, 0.3).add(new V3(0, -0.4, 0)); const P1 = P0.clone().addScaledVector(dir, 0.6).add(new V3(0, -0.8, 0));
      const s = colored(branchCyl(P0, P1, 0.05, 0.04, 3), C(0xc98a2b), 0.1, r); const g = new THREE.OctahedronGeometry(1, 0); g.scale(0.17, 0.33, 0.17); g.translate(P1.x, P1.y - 0.3, P1.z);
      const c = colored(g, C(b === 1 ? TAMR[0] : DATE_COLS[b % 4]), 0.2, r); full.push(s, c); if (b < 2) few.push(s, c);
    }
  }
  return { trunk, fronds: fr, full: full.length ? mergeGeometries(full) : null, few: few.length ? mergeGeometries(few) : null };
}

/**
 * Date palms at {x,y,z,s,rot,v,fruit}. fruit: 'full' | 'few' (partly harvested). lod 1 = cheap countryside palms.
 */
export function palms(spots, { castShadow = true, lod = 0, cull = false } = {}) {
  if (!PALM) {
    const frondMap = T.palmFrondTexture({}); const bark = T.palmTrunkTexture({});
    PALM = {
      frondMat: foliage(new THREE.MeshStandardMaterial({ map: frondMap, vertexColors: true, alphaTest: 0.4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.7 }), { amp: 0.1, flutter: 0.08, transl: 0.6 }),
      trunkMat: foliage(new THREE.MeshStandardMaterial({ map: bark, normalMap: bark.userData.normalMap, normalScale: new THREE.Vector2(2.5, 2.5), roughness: 0.95, vertexColors: true }), { amp: 0.06, flutter: 0, transl: 0, keepNormals: false }),
      fruitMat: foliage(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, side: THREE.DoubleSide }), { amp: 0.06, flutter: 0, transl: 0.15, keepNormals: false }),
    };
  }
  const nV = lod ? 3 : 5;
  const variants = PALM_VARIANTS[lod] || (PALM_VARIANTS[lod] = Array.from({ length: nV }, (_, v) => buildPalm(v, lod)));
  const grp = new THREE.Group(); grp.name = 'palms'; const r = mulberry32(spots.length + 5 + lod);
  const byVar = variants.map(() => []);
  const dummy = new THREE.Object3D();
  spots.forEach((s) => {
    const v = s.v ?? Math.floor(r() * nV); const tl = lod ? 0.1 : 0.16; // grove palms lean toward the light and the open, up to ~9 deg
    dummy.position.set(s.x, s.y, s.z); dummy.rotation.set((r() - 0.5) * tl * 2, s.rot ?? r() * 6.28, (r() - 0.5) * tl * 2); dummy.scale.setScalar(s.s ?? (0.6 + r() * 0.65)); dummy.updateMatrix();
    const fruit = s.fruit ?? (r() < (lod ? 0.4 : 0.25) ? 'few' : 'full');
    const k = 0.85 + r() * 0.25; byVar[v % nV].push({ m: dummy.matrix.clone(), fruit, c: new THREE.Color(k * (0.97 + r() * 0.06), k, k * 0.95) });
  });
  byVar.forEach((list, v) => {
    if (!list.length) return; const g = variants[v];
    const add = (geo, mat, items, shadow, colors = false) => {
      if (!geo || !items.length) return; const im = new THREE.InstancedMesh(geo, mat, items.length);
      items.forEach((o, i) => { im.setMatrixAt(i, o.m); if (colors) im.setColorAt(i, o.c); });
      im.castShadow = shadow; im.receiveShadow = true; im.frustumCulled = cull; if (cull) im.computeBoundingSphere(); grp.add(im);
    };
    add(g.trunk, PALM.trunkMat, list, castShadow); add(g.fronds, PALM.frondMat, list, castShadow, true);
    add(g.full, PALM.fruitMat, list.filter((o) => o.fruit === 'full'), false); add(g.few, PALM.fruitMat, list.filter((o) => o.fruit === 'few'), false);
  });
  return grp;
}

/* ---------- Reeds (Phragmites australis) ---------- */
export function reeds(spots, { castShadow = true } = {}) {
  const map = T.reedTexture({});
  // transl 0.35 (0.7 turned backlit beds rust-orange); low env response so sky-facing card backs don't frost lilac
  // warm floor so panicles in shade do not turn slate-violet
  const m = transmit(foliage(new THREE.MeshStandardMaterial({ map, color: new THREE.Color(0.98, 0.94, 0.88), alphaTest: 0.4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.9 }), { amp: 0.6, flutter: 0.06, transl: 0.35 }), 0.2);
  m.userData.envExplicit = 0.45; m.envMapIntensity = 0.45;
  const gs = []; for (let k = 0; k < 3; k++) { const g = new THREE.PlaneGeometry(3, 3.4); g.translate(0, 1.7, 0); g.rotateY(k * Math.PI / 3); gs.push(g); }
  const geo = mergeGeometries(gs); const nA = geo.attributes.normal; for (let i = 0; i < nA.count; i++) nA.setXYZ(i, 0, 1, 0);
  const im = new THREE.InstancedMesh(geo, m, spots.length); const d = new THREE.Object3D(); const r = mulberry32(17); const c = new THREE.Color();
  spots.forEach((p, i) => { const sc = p.s ?? 1; d.position.set(p.x, p.y, p.z); d.rotation.set((r() - 0.5) * 0.12, r() * 6.28, (r() - 0.5) * 0.12); d.scale.set(sc * (0.8 + r() * 0.4), sc * (0.8 + r() * 0.5), sc * (0.8 + r() * 0.4)); d.updateMatrix(); im.setMatrixAt(i, d.matrix); const k = 0.82 + r() * 0.3; im.setColorAt(i, c.setRGB(k, k, k * 0.92)); });
  im.receiveShadow = true; im.castShadow = castShadow; im.frustumCulled = false; return im;
}

/* ---------- Grapevine and caper trailing over parapets ---------- */
const VINE_MATS = {};
function vineMat(kind) {
  return VINE_MATS[kind] || (VINE_MATS[kind] = foliage(new THREE.MeshStandardMaterial({ map: T.vineTexture({ kind }), alphaTest: 0.4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.75 }), { amp: -0.06, flutter: 0.03, transl: 0.5 }));
}
export function vines(spots) {
  // spots: {x,y,z, ry, len, kind: 'grape' | 'caper'}
  const g = new THREE.PlaneGeometry(2.4, 1, 1, 6); g.translate(0, -0.5, 0);
  // slight outward bulge so vines drape over the parapet lip
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setZ(i, 0.35 * Math.sin(-y * Math.PI) * (1 + y * 0.3)); }
  const nA = g.attributes.normal; for (let i = 0; i < nA.count; i++) nA.setXYZ(i, 0, 0.3, 1);
  const grp = new THREE.Group(); grp.name = 'vines'; const d = new THREE.Object3D(); const r = mulberry32(19); const c = new THREE.Color();
  for (const kind of ['grape', 'caper']) {
    const list = spots.filter((s) => (s.kind || 'grape') === kind); if (!list.length) continue;
    const im = new THREE.InstancedMesh(g, vineMat(kind), list.length);
    list.forEach((s, i) => { d.position.set(s.x, s.y, s.z); d.rotation.set(0, s.ry, 0); d.scale.set(s.w ?? (kind === 'caper' ? 0.45 + r() * 0.3 : 1 + r() * 0.4), s.len, 1); d.updateMatrix(); im.setMatrixAt(i, d.matrix); const k = 0.8 + r() * 0.35; im.setColorAt(i, c.setRGB(k, k, k)); });
    im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; grp.add(im);
  }
  return grp;
}

/* ---------- Grapevine canopy on pergolas, with hanging bunches ---------- */
export function pergolaVines(rects) {
  // rects: {x0,x1,z0,z1,y} (y = top of the rails)
  const grp = new THREE.Group(); grp.name = 'pergola-vines'; const r = mulberry32(23);
  // late October: the arbour is still in full leaf, about a third of it yellowing
  const leafM = leafMat('grapeLeaf', { seed: 54, hue: [74, 104, 46], leaf: [8, 6], count: 120, lobed: true, yellow: 0.35 }, { amp: 0.1, flutter: 0.04, transl: 0.6 });
  const pts = []; const hangs = []; const fruit = []; const stocks = [];
  for (const s of rects) {
    const xa = Math.min(s.x0, s.x1) - 0.4, xb = Math.max(s.x0, s.x1) + 0.4, za = s.z0 - 0.3, zb = s.z1 + 0.3;
    const open = s.axis === 'x'; // the summit arbour over the royal walk stays dappled so the low sun reaches the walkers
    const n = Math.round((xb - xa) * (zb - za) * (open ? 2.4 : 2.2));
    for (let i = 0; i < n; i++) {
      // clumps along the rails/beams with gaps between, rather than a uniform slab
      const x = xa + r() * (xb - xa), z = za + r() * (zb - za);
      if (open && Math.sin(x * 1.7 + 1.3) * Math.sin(z * 2.1) > 0.6 && r() < 0.6) continue;
      pts.push(new V3(x, s.y + 0.05 + r() * 0.3, z));
    }
    const step = 0.9;
    if (s.axis === 'x') {
      for (let x = xa + 0.3; x <= xb - 0.3; x += step) for (const z of [za, zb]) if (r() < 0.6) hangs.push({ x: x + (r() - 0.5) * 0.4, y: s.y + 0.1, z: z + (r() - 0.5) * 0.2, ry: z === za ? Math.PI : 0, len: 0.6 + r() * 1.0, kind: 'grape' });
      // inner leafy fringes along the beams, just inboard of the posts: shoots trailing 0.5-1.2 m below the roof, so the
      // vine reads from the walk (low lens) and against the low sun (reverse shot). Ripe bunches hang among them.
      for (let x = xa + 0.45; x <= xb - 0.45; x += step) for (const z of [s.z0 + 0.3, s.z1 - 0.3]) {
        if (r() > 0.7) continue; const hx = x + (r() - 0.5) * 0.35, len = 0.5 + r() * 0.7; const bunch = r() < 0.5;
        // a fringe carrying a bunch is widened (0.8-1.0 m) so the bunch hangs inside the leaves, not bare below the beam
        hangs.push({ x: hx, y: s.y - 0.02, z, ry: z < 0 ? Math.PI : 0, len: bunch ? Math.max(len, 0.75) : len, kind: 'grape', w: bunch ? 0.8 + r() * 0.2 : 0.42 + r() * 0.3 });
        if (bunch) fruit.push(new V3(hx + (r() - 0.5) * 0.3, s.y - 0.12, z + (z < 0 ? 0.16 : -0.16)));
      }
      // a twisted grape stock up each post (trained arbour vine, cf. the Ashurbanipal 'Garden Party' relief), with a
      // leafy shoot down the inner face of the post
      for (let x = s.x0; x <= s.x1 + 0.01; x += 3.5) for (const z of [s.z0, s.z1]) {
        stocks.push({ x, z, y0: s.y - 3.6, y1: s.y - 0.25, ph: r() * 6.28 });
        // (on the outer face, bulging away from the walk, so the royal path |z| < 2.5 stays clear)
        hangs.push({ x: x + (r() - 0.5) * 0.1, y: s.y - 0.1, z: z + (z < 0 ? -0.13 : 0.13), ry: z < 0 ? Math.PI : 0, len: 1.6 + r() * 1.0, kind: 'grape', w: 0.24 + r() * 0.1 });
      }
    } else {
      for (let z = s.z0; z <= s.z1; z += step) for (const x of [xa, xb]) if (r() < 0.7) hangs.push({ x: x + (r() - 0.5) * 0.3, y: s.y + 0.1, z: z + (r() - 0.5) * 0.4, ry: x === xa ? -Math.PI / 2 : Math.PI / 2, len: 0.8 + r() * 1.4, kind: 'grape' });
      for (let k = 0; k < (xb - xa) * (zb - za) * 0.25; k++) fruit.push(new V3(xa + 0.4 + r() * (xb - xa - 0.8), s.y - 0.05, za + 0.3 + r() * (zb - za - 0.6)));
    }
  }
  if (stocks.length) {
    // An old trained vine: one gnarled, shaggy grey-brown trunk rooted in the paving joint just outboard of the post's
    // limestone base, tied up the post's outer corner (on its west side, which the s5 lens sees), rising nearly
    // straight with a slight sinuous wobble; only its top ~15 % twists half a turn over the rail onto the beams.
    // Posts: 0.22 m square at |z| 2.9 on 0.5 m bases, so the stock (|z| 3.04-3.32) stays outboard of the royal path;
    // its foot rises from a kerbed soil pit (architecture.js, centred |z| 3.40) just outboard of the post base.
    const gs = [];
    for (const st of stocks) {
      const sg = st.z < 0 ? -1 : 1, sx = -1, ph = st.ph, H = st.y1 - st.y0, zc = Math.abs(st.z);
      const pts = [];
      for (let i = 0; i <= 14; i++) {
        const u = i / 14; const y = st.y0 + u * H * 0.92;
        const k = smoothstepJS(0.0, 0.2, u); // foot beside the base, leaning in to the post corner above the base
        const xo = sx * (0.12 + 0.01 * k) + 0.02 * Math.sin(u * 7 + ph), zo = (zc + 0.42 - 0.28 * k) + 0.015 * Math.cos(u * 5 + ph);
        pts.push(new V3(st.x + xo, y, sg * zo));
      }
      // crown: half a turn up over the rail top and along the beam
      pts.push(new V3(st.x + sx * 0.2, st.y1 + 0.12, sg * (zc + 0.12)), new V3(st.x + sx * 0.32, st.y1 + 0.28, sg * zc),
        new V3(st.x + sx * 0.6, st.y1 + 0.33, sg * (zc - 0.08)), new V3(st.x + sx * 0.95, st.y1 + 0.32, sg * (zc - 0.05)));
      const curve = new THREE.CatmullRomCurve3(pts);
      const tg = new THREE.TubeGeometry(curve, 56, 1, 7, false);
      const p = tg.attributes.position, uvA = tg.attributes.uv; const c = new V3(); const len = curve.getLength();
      for (let i = 0; i < p.count; i++) {
        const u = uvA.getX(i), v = uvA.getY(i); curve.getPointAt(Math.min(1, u), c); const yL = u * len; // metres along the stock
        // 0.05 m at the foot tapering to 0.026, a 0.05 m root flare over the lowest 0.12 m, knots and shaggy ridges
        let rad = 0.05 - 0.024 * Math.min(1, u / 0.85) + 0.05 * Math.pow(Math.max(0, 1 - yL / 0.12), 2);
        rad *= 1 + 0.1 * Math.sin(yL * 9 + ph) * Math.sin(yL * 3.7) + 0.09 * Math.sin(v * 6.28 * 3 + yL * 2.5 + ph) + 0.05 * Math.sin(v * 6.28 * 7 - yL * 6) + 0.16 * Math.max(0, Math.sin(v * 6.28 * 7 + 0.4 * Math.sin(yL * 1.3 + ph))) - 0.06;
        p.setXYZ(i, c.x + (p.getX(i) - c.x) * rad, c.y + (p.getY(i) - c.y) * rad, c.z + (p.getZ(i) - c.z) * rad);
      }
      tg.computeVertexNormals(); gs.push(tg);
    }
    const m = new THREE.Mesh(mergeGeometries(gs), stockMat()); m.castShadow = true; m.receiveShadow = true; m.name = 'vine-stocks'; grp.add(m);
  }
  if (pts.length) {
    const g = new THREE.BufferGeometry(); const parts = [];
    // flat-ish leaf cards lying over the rails (normals up)
    const cc = cardCluster(pts, { size: 1.2, center: new V3(0, -1e4, 0), upBias: 0, r, plates: 1 }); parts.push(cc);
    const m = new THREE.Mesh(mergeGeometries(parts), leafM); m.castShadow = true; m.receiveShadow = true; grp.add(m); g.dispose();
  }
  if (hangs.length) grp.add(vines(hangs));
  if (fruit.length) {
    // ripe bunches: ~30 round berries in a tapering cone (0.09 m at the shoulder to 0.02 m over 0.25 m), dusty
    // blue-black bloom (matte, not glossy)
    const gs = []; const dg = new THREE.IcosahedronGeometry(1, 1);
    for (const f of fruit) {
      gs.push(colored(branchCyl(f, f.clone().add(new V3(0, -0.06, 0)), 0.008, 0.007, 3), C(0x5a4a2a), 0, r));
      const lean = (r() - 0.5) * 0.04;
      for (let k = 0; k < 30; k++) {
        const u = Math.pow(r(), 0.85); const b = r() * 6.28; const rad = (0.02 + 0.07 * Math.pow(1 - u, 1.2)) * Math.sqrt(0.35 + 0.65 * r());
        const g = dg.clone(); const br = 0.017 + r() * 0.005; g.scale(br, br * 1.08, br);
        g.translate(f.x + Math.cos(b) * rad + lean * u, f.y - 0.08 - u * 0.25, f.z + Math.sin(b) * rad);
        gs.push(colored(g, C(r() < 0.75 ? 0x3e2c40 : 0x5a4460), 0.25, r));
      }
    }
    const m = new THREE.Mesh(mergeGeometries(gs), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 })); m.castShadow = false; m.name = 'grape-bunches'; grp.add(m);
  }
  return grp;
}
