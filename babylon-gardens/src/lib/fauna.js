// Wildlife and working animals of late-October Babylon. Everything is a pure function of time t (seconds), with no
// wrap-around, so nothing teleports between frames.
//   - laughing doves and rock doves on and over the summit; barn swallows hawking over the river and promenade
//   - great and little egrets and a grey heron on a low-water mud bar; a line of egrets flying to roost in s1
//   - great white pelicans in the channel; house sparrows and a hoopoe on the summit walk
//   - bitumen-coated coracles (quffa) and a pack donkey. No water buffalo (a Sasanian / early Islamic introduction).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mulberry32 } from './rng.js';
import * as L from './layout.js';
import { makePerson } from './people.js';

const V3 = THREE.Vector3;
const std = (c, r = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...extra });
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const bez = (a, c, b, u) => a.clone().multiplyScalar((1 - u) * (1 - u)).addScaledVector(c, 2 * u * (1 - u)).addScaledVector(b, u * u);

// s1 low glide over the river: where the egret line and the mud bar are framed (see camera.js)
export const MUDBAR = [[-186, 232], [-172, 205], [-158, 180], [-145, 152], [-133, 122], [-124, 95], [-116, 70]]; // centre line, head to tail
export const MUDBAR_W = [9, 12, 11, 10, 9, 7, 4]; // half-widths

/* ===================== Flying birds ===================== */
function birdGeo(kind) {
  const k = { dove: { body: [0.15, 0.065], wing: [0.3, 0.14] }, egret: { body: [0.3, 0.085], wing: [0.72, 0.24] }, swallow: { body: [0.085, 0.032], wing: [0.17, 0.06] } }[kind];
  const bodyG = new THREE.SphereGeometry(1, 8, 6); bodyG.scale(k.body[1], k.body[1], k.body[0]);
  const headG = new THREE.SphereGeometry(k.body[1] * 0.8, 6, 5).translate(0, k.body[1] * 0.5, k.body[0] * 0.95);
  const extra = [];
  if (kind === 'egret') { // neck retracted, legs trailing, dagger bill
    extra.push(new THREE.CylinderGeometry(0.014, 0.014, 0.55, 4).rotateX(Math.PI / 2).translate(0, -0.02, -0.5));
    extra.push(new THREE.ConeGeometry(0.018, 0.15, 4).rotateX(Math.PI / 2).translate(0, k.body[1] * 0.5, k.body[0] * 1.25));
  }
  // vertex colours multiply the per-bird instance colour: dove tails are slate-grey with a dark band, primaries dark
  const tint = (g, c) => { const n = g.toNonIndexed(); n.deleteAttribute('uv'); const a = new Float32Array(n.attributes.position.count * 3); for (let i = 0; i < a.length; i += 3) { a[i] = c[0]; a[i + 1] = c[1]; a[i + 2] = c[2]; } n.setAttribute('color', new THREE.BufferAttribute(a, 3)); return n; };
  const parts = [tint(bodyG, [1, 1, 1]), tint(headG, kind === 'dove' ? [0.95, 0.9, 0.92] : [1, 1, 1]), ...extra.map((g) => tint(g, [1, 1, 1]))];
  if (kind === 'dove') {
    parts.push(tint(new THREE.BoxGeometry(0.075, 0.016, 0.14).translate(0, 0.012, -0.2), [0.62, 0.64, 0.72])); // tail
    parts.push(tint(new THREE.BoxGeometry(0.078, 0.018, 0.035).translate(0, 0.013, -0.255), [0.28, 0.28, 0.3])); // dark terminal band
    parts.push(tint(new THREE.ConeGeometry(0.009, 0.03, 4).rotateX(Math.PI / 2).translate(0, k.body[1] * 0.45, k.body[0] * 0.95 + k.body[1] * 0.8), [0.25, 0.22, 0.22])); // bill
    for (const sx of [-1, 1]) {
      parts.push(tint(new THREE.BoxGeometry(0.014, 0.034, 0.034).translate(sx * 0.042, k.body[1] * 0.3, k.body[0] * 0.72), [0.62, 0.52, 0.48])); // dark neck patch
      parts.push(tint(new THREE.CylinderGeometry(0.006, 0.006, 0.045, 4).translate(sx * 0.022, -k.body[1] - 0.018, 0.01), [0.9, 0.42, 0.4])); // coral legs
    }
  }
  if (kind === 'swallow') for (const s of [-1, 1]) parts.push(tint(new THREE.BoxGeometry(0.008, 0.004, 0.11).rotateY(s * 0.25).translate(s * 0.015, 0, -0.12), [1, 1, 1])); // forked tail streamers
  const body = mergeGeometries(parts);
  const wing = new THREE.BufferGeometry(); const [ws, wd] = k.wing;
  wing.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, wd * 0.5, ws, 0, wd * 0.15, ws * 0.95, 0, -wd * 0.35, 0, 0, -wd * 0.5, 0, 0, wd * 0.5, ws * 0.95, 0, -wd * 0.35], 3)); wing.computeVertexNormals();
  const tipC = kind === 'dove' ? [0.42, 0.42, 0.46] : kind === 'egret' ? [0.97, 0.97, 0.97] : [1, 1, 1];
  wing.setAttribute('color', new THREE.Float32BufferAttribute([1, 1, 1, ...tipC, ...tipC, 1, 1, 1, 1, 1, 1, ...tipC], 3));
  return { body, wing };
}

// birds: array of { fn(t) -> {p, dir, flap, rate, ph, hidden, wingsOff, pitch}, col }
function flock(kind, birds, flapRate) {
  const { body, wing } = birdGeo(kind); const mat = std(0xffffff, 0.8, { side: THREE.DoubleSide, vertexColors: true }); const n = birds.length;
  const B = new THREE.InstancedMesh(body, mat, n), WL = new THREE.InstancedMesh(wing, mat, n), WR = new THREE.InstancedMesh(wing, mat, n);
  const col = new THREE.Color();
  birds.forEach((b, i) => { col.set(b.col); B.setColorAt(i, col); col.multiplyScalar(b.wingK ?? 1); WL.setColorAt(i, col); WR.setColorAt(i, col); });
  const grp = new THREE.Group(); grp.name = kind;
  for (const m of [B, WL, WR]) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; grp.add(m); }
  const d = new THREE.Object3D(); const zero = new THREE.Matrix4().makeScale(0, 0, 0);
  const update = (t) => {
    birds.forEach((b, i) => {
      const s = b.fn(t);
      if (s.hidden) { B.setMatrixAt(i, zero); WL.setMatrixAt(i, zero); WR.setMatrixAt(i, zero); return; }
      d.position.copy(s.p); d.scale.set(1, 1, 1); d.rotation.set(0, 0, 0); d.lookAt(s.p.clone().add(s.dir)); if (s.pitch) d.rotateX(s.pitch); d.updateMatrix(); B.setMatrixAt(i, d.matrix);
      if (s.wingsOff) { // folded along the back
        const base = d.matrix.clone(); d.translateY(0.03); d.rotateY(1.42); d.scale.set(0.55, 1, 0.8); d.updateMatrix(); WL.setMatrixAt(i, d.matrix);
        d.position.copy(s.p); d.rotation.set(0, 0, 0); d.scale.set(1, 1, 1); d.lookAt(s.p.clone().add(s.dir)); if (s.pitch) d.rotateX(s.pitch); d.translateY(0.03); d.rotateY(-1.42); d.scale.set(-0.55, 1, 0.8); d.updateMatrix(); WR.setMatrixAt(i, d.matrix);
        if (s.shape) { d.position.copy(s.p); d.rotation.set(0, 0, 0); d.lookAt(s.p.clone().add(s.dir)); if (s.pitch) d.rotateX(s.pitch); d.scale.set(...s.shape); d.updateMatrix(); B.setMatrixAt(i, d.matrix); }
        return;
      }
      const fl = (s.flap ?? 1) * Math.sin(t * flapRate * (b.rate ?? 1) + (b.ph ?? 0)) * 0.85 + (s.bias ?? 0);
      d.rotateZ(fl); d.updateMatrix(); WL.setMatrixAt(i, d.matrix);
      d.rotateZ(-fl); d.rotateZ(-fl); d.scale.set(-1, 1, 1); d.updateMatrix(); WR.setMatrixAt(i, d.matrix);
    });
    B.instanceMatrix.needsUpdate = WL.instanceMatrix.needsUpdate = WR.instanceMatrix.needsUpdate = true;
  };
  return { grp, update };
}

export function makeBirds() {
  const grp = new THREE.Group(); grp.name = 'birds'; const r = mulberry32(808); const parts = [];
  const top = L.TIERS[4]; const walkY = top.y1 + L.WALK; const soilY = top.y1 + L.SOIL_TOP;
  // laughing dove (pinkish-brown) / rock dove (blue-grey); kept darker than life so the s5 exposure doesn't clip them white
  const doveCol = () => (r() < 0.6 ? [0x7a6a64, 0x806e66, 0x74645e][Math.floor(r() * 3)] : [0x60666f, 0x6a707a, 0x5c626a][Math.floor(r() * 3)]); // greyed: the warm key supplies the vinous tone

  /* --- doves --- */
  const doves = [];
  // a flock wheeling above the summit, clear of the tree tops (seen as the camera climbs in s6)
  for (let i = 0; i < 20; i++) {
    const R = 12 + r() * 13, y = 40 + r() * 6, ph = r() * 6.28, w = (8 + r() * 2) / R, cz = (r() - 0.5) * 8;
    const pos = (t) => new V3(30 + Math.cos(t * w + ph) * R, y + Math.sin(t * 0.7 + ph * 3) * 1.5, cz + Math.sin(t * w + ph) * R * 0.85);
    doves.push({ col: doveCol(), ph: r() * 9, rate: 0.9 + r() * 0.2, fn: (t) => { const p = pos(t); return { p, dir: pos(t + 0.05).sub(p), flap: Math.sin(t * 0.6 + ph) > 0.5 ? 0.15 : 1 }; } });
  }
  // doves pecking on the summit walk and the bed edges beside the s5 camera; some take off as the royal party nears
  // four sit on the open walk (|z| < 2) and are put up by the royal party as it approaches (40-45 s)
  const perch = [
    [19.5, 3.2, null], [20.4, 2.6, null], [21.8, -3.4, null], [22.6, -1.4, null], [23.5, 3.9, 43.2], [24.4, 1.2, 43.6], [25.6, -4.1, 41.5],
    [26.8, -0.9, 42.2], [27.9, 2.9, 40.2], [28.2, 1.6, 40.8], [29.6, -2.4, 39.0], [18.2, -4.4, null], [21.0, 5.9, null], [26.0, -6.0, null],
  ];
  perch.forEach(([x, z, T], i) => {
    const y = (Math.abs(z) > 5.5 ? soilY : walkY) + 0.105; const yaw = r() * 6.28; const P0 = new V3(x, y, z); // body centre on its legs
    const side = z === 0 ? 1 : Math.sign(z); const P2 = new V3(x + 4 + r() * 6, 31 + r() * 3, side * (11 + r() * 3)); const P1 = new V3(x + 1, y + 2.5, z + side * 3);
    const dur = 1.4 + r() * 0.6, ph = r() * 20, hop = r() * 10;
    doves.push({ col: doveCol(), ph: r() * 9, rate: 1.1, fn: (t) => {
      if (T === null || t < T) { // pecking walk: head-bob pitch, occasional short hops and turns
        const k = Math.max(0, Math.sin(t * 2.6 + ph)); const hopU = ((t + hop) % 7.3); const hp = hopU < 0.35 ? Math.sin(hopU / 0.35 * Math.PI) * 0.12 : 0;
        const a = yaw + Math.floor((t + hop) / 7.3) * 0.9;
        return { p: P0.clone().add(new V3(Math.cos(a) * 0.15 * Math.floor((t + hop) / 7.3 % 3), hp, 0)), dir: new V3(Math.sin(a), 0, Math.cos(a)), pitch: 0.55 * k * k - 0.05, wingsOff: hp === 0, shape: [1, 1.1, 1] };
      }
      const u = (t - T) / dur; if (u > 1) return { hidden: true }; // settled into the trees
      const p = bez(P0, P1, P2, smooth(0, 1, u) * 0.6 + u * 0.4); const q = bez(P0, P1, P2, Math.min(1, smooth(0, 1, u + 0.03) * 0.6 + (u + 0.03) * 0.4));
      return { p, dir: q.sub(p).lengthSq() > 1e-6 ? q.sub(p) : new V3(0, 1, 0.2), flap: 1 };
    } });
  });
  // a pair crossing low over the walk in mid-shot (between the tree lines)
  for (let i = 0; i < 3; i++) {
    const T0 = 39.5 + i * 2.7, x = 25 + i * 2.2, y = 28.4 + i * 0.6, dz = i % 2 ? 1 : -1;
    const A = new V3(x - 2, y + 1, -dz * 16), B = new V3(x + 3, y + 1.5, dz * 16), Cc = new V3(x, y - 0.8, 0);
    doves.push({ col: doveCol(), ph: r() * 9, rate: 1.1, fn: (t) => { const u = (t - T0) / 2.6; if (u < 0 || u > 1) return { hidden: true }; const p = bez(A, Cc, B, u); return { p, dir: bez(A, Cc, B, Math.min(1, u + 0.02)).sub(p), flap: 1 }; } });
  }
  parts.push(flock('dove', doves, 30));

  /* --- egrets flying to roost across the s1 frame: a loose echelon, linear in t (never wraps) --- */
  const egrets = []; const E0 = new V3(-201, L.RIVER.level + 9.5, 58), E1 = new V3(-101, L.RIVER.level + 7.5, 128); const ev = E1.clone().sub(E0).divideScalar(9);
  const side = new V3(-ev.z, 0, ev.x).normalize(); const back = ev.clone().normalize();
  for (let i = 0; i < 7; i++) {
    const rank = Math.ceil(i / 2), s = i === 0 ? 0 : (i % 2 ? 1 : -1);
    const off = side.clone().multiplyScalar(s * rank * 2.4).addScaledVector(back, -rank * 3.2 - r() * 1.2).add(new V3(0, (r() - 0.5) * 0.8, 0));
    const ph = r() * 6, sp = 0.96 + r() * 0.08;
    egrets.push({ col: 0xf2efe6, wingK: 1, ph, rate: sp, fn: (t) => { const p = E0.clone().addScaledVector(ev, t * sp).add(off); p.y += Math.sin(t * 1.3 + ph) * 0.25; const glide = Math.sin(t * 0.8 + ph) > 0.55; return { p, dir: ev, flap: glide ? 0.12 : 1, bias: glide ? 0.05 : 0 }; } });
  }
  // a second, later group crossing further upstream (framed at the end of s1)
  const F0 = new V3(-200, L.RIVER.level + 9.5, 20), F1 = new V3(-110, L.RIVER.level + 7.5, 85); const fv = F1.clone().sub(F0).divideScalar(9); const fs = new V3(-fv.z, 0, fv.x).normalize();
  for (let i = 0; i < 5; i++) {
    const off = fs.clone().multiplyScalar((i % 2 ? 1 : -1) * Math.ceil(i / 2) * 2.2).addScaledVector(fv.clone().normalize(), -Math.ceil(i / 2) * 3 - r()); const ph = r() * 6, sp = 0.95 + r() * 0.1;
    egrets.push({ col: 0xf2efe6, ph, rate: sp, fn: (t) => { const p = F0.clone().addScaledVector(fv, t * sp).add(off); p.y += Math.sin(t * 1.2 + ph) * 0.25; const glide = Math.sin(t * 0.7 + ph) > 0.6; return { p, dir: fv, flap: glide ? 0.12 : 1, bias: glide ? 0.05 : 0 }; } });
  }
  parts.push(flock('egret', egrets, 17.6));

  /* --- barn swallows hawking low over the river and the promenade --- */
  const swallows = [];
  for (let i = 0; i < 28; i++) {
    const cx = -125 + r() * 65, cz = -90 + r() * 230, R = 7 + r() * 16, low = r() < 0.55;
    const y = low ? L.RIVER.level + 1.2 + r() * 4 : 14 + r() * 18; const w = (9 + r() * 4) / R, ph = r() * 6.28;
    const pos = (t) => { const a = t * w + ph; return new V3(cx + Math.cos(a) * R + Math.sin(a * 2.3) * 3, y + Math.sin(a * 1.7) * (low ? 0.8 : 3), cz + Math.sin(a * 1.3) * R); };
    swallows.push({ col: r() < 0.5 ? 0x1e2230 : 0x262a36, ph: r() * 9, rate: 0.9 + r() * 0.2, fn: (t) => { const p = pos(t); return { p, dir: pos(t + 0.04).sub(p), flap: Math.sin(t * 1.9 + ph) > 0.3 ? 0.1 : 1, bias: 0.1 }; } });
  }
  // three swooping over the walk in the s5a reverse shot (37.5-42 s, camera at x ~44 looking west into the sun): dark
  // silhouettes in the bright sky gap between the cypresses. They fly mostly along the view axis (out over the camera
  // and away down the arbour, then one back toward the lens), so they stay in that narrow gap for 1-2 s each instead of
  // flicking across it behind the dark crowns. Pitched nose-up (swooping), so the lens sees the wing planes from below
  // rather than edge-on. One-shot swoops, hidden outside their window (no wrap).
  for (const [T0, dur, P0, Pc, P2] of [
    [38.35, 2.3, [41, 29.8, 2.5], [31, 29.2, 1.2], [18, 32.0, -3.5]],
    [38.7, 2.4, [41.5, 29.6, -1.5], [32, 29.0, -2.2], [17, 31.4, 2.5]],
    [40.0, 2.2, [17, 32.0, 4.0], [29, 29.0, 1.5], [41, 28.9, -2.0]],
  ]) {
    const A = new V3(...P0), Cc = new V3(...Pc), B = new V3(...P2);
    const ph = T0 * 2.7; // fixed phases: no extra draws from r(), so every later bird keeps its pass-4 timing
    swallows.push({ col: 0x141720, ph: T0 * 1.3, rate: 1, fn: (t) => { const u = (t - T0) / dur; if (u < 0 || u > 1) return { hidden: true }; const p = bez(A, Cc, B, u); return { p, dir: bez(A, Cc, B, Math.min(1, u + 0.02)).sub(p), pitch: -0.75, flap: Math.sin(t * 2.3 + ph) > 0.2 ? 0.25 : 1, bias: 0.1 }; } });
  }
  parts.push(flock('swallow', swallows, 40));

  /* --- house sparrows hopping at the summit bed edges --- */
  {
    // Passer domesticus (male-type plumage, ~15 cm): body tilted nose-up with a cocked tail, head forward on the breast,
    // conical bill, grey crown, black bib, pale cheeks, dark-streaked chestnut folded wings with a buff wing-bar.
    // Vertex colours multiply the per-bird instance colour (as birdGeo does), so each part keeps its own tint.
    const tc = (x, c) => { const n = x.toNonIndexed(); n.deleteAttribute('uv'); const a = new Float32Array(n.attributes.position.count * 3); for (let i = 0; i < a.length; i += 3) { a[i] = c[0]; a[i + 1] = c[1]; a[i + 2] = c[2]; } n.setAttribute('color', new THREE.BufferAttribute(a, 3)); return n; };
    const tilt = (x) => x.rotateX(-0.25).translate(0, 0.012, 0); // nose up 0.25 rad about the body centre
    const g = new THREE.SphereGeometry(1, 8, 6); g.scale(0.038, 0.04, 0.07); g.translate(0, 0.06, 0); tilt(g);
    const belly = new THREE.SphereGeometry(1, 7, 5); belly.scale(0.033, 0.03, 0.055); belly.translate(0, 0.048, 0.008); tilt(belly);
    const tl = new THREE.BoxGeometry(0.03, 0.008, 0.065).translate(0, 0.066, -0.095); tilt(tl);
    const sp = [tc(g, [0.85, 0.72, 0.6]), tc(belly, [1.3, 1.32, 1.36]), tc(tl, [0.62, 0.54, 0.48])]; // brown mantle, grey-white underparts
    sp.push(tc(new THREE.SphereGeometry(0.03, 8, 6).translate(0, 0.09, 0.062), [0.95, 0.82, 0.7])); // head (chestnut nape)
    sp.push(tc(new THREE.SphereGeometry(1, 7, 4, 0, Math.PI * 2, 0, Math.PI * 0.45).scale(0.031, 0.022, 0.028).translate(0, 0.1, 0.066), [0.7, 0.78, 0.95])); // grey crown cap
    sp.push(tc(new THREE.BoxGeometry(0.034, 0.036, 0.014).translate(0, 0.07, 0.088), [0.08, 0.07, 0.07])); // black bib, bold enough to read at screen size
    for (const sx of [-1, 1]) {
      sp.push(tc(new THREE.BoxGeometry(0.006, 0.018, 0.022).translate(sx * 0.025, 0.086, 0.07), [1.6, 1.58, 1.55])); // pale cheek
      sp.push(tc(new THREE.SphereGeometry(1, 6, 4).scale(0.008, 0.016, 0.038).rotateX(-0.25).translate(sx * 0.03, 0.072, -0.01), [0.62, 0.44, 0.32])); // folded wing (rounded, dark-streaked chestnut)
      sp.push(tc(new THREE.BoxGeometry(0.006, 0.004, 0.05).rotateX(-0.25).translate(sx * 0.012, 0.099, -0.005), [0.35, 0.25, 0.18])); // dark mantle streak
      sp.push(tc(new THREE.BoxGeometry(0.013, 0.006, 0.05).rotateX(-0.25).translate(sx * 0.0302, 0.078, 0.0), [1.5, 1.38, 1.15])); // buff wing-bar
      sp.push(tc(new THREE.CylinderGeometry(0.0035, 0.0035, 0.03, 4).translate(sx * 0.012, 0.015, 0.0), [0.75, 0.6, 0.52])); // legs
    }
    sp.push(tc(new THREE.ConeGeometry(0.011, 0.024, 4).rotateX(Math.PI / 2).translate(0, 0.087, 0.098), [0.45, 0.42, 0.4])); // bill
    const geo = mergeGeometries(sp);
    // three on the walk inside the s5 lens (|z| 3-4.5, outboard of the arbour posts), the rest on the bed edges
    const spots = [[23.8, -3.4, 1], [26.6, -4.1, 1], [27.3, 3.3, 1], [19.3, 6.3], [20.1, 5.7], [22.7, -5.8], [23.3, -6.4], [27.4, 5.9], [17.4, -6.1]];
    const im = new THREE.InstancedMesh(geo, std(0xffffff, 0.95, { vertexColors: true }), spots.length); const c = new THREE.Color();
    spots.forEach((_, i) => im.setColorAt(i, c.set(i % 3 ? 0x6a6662 : 0x605a54))); // greyer, so the warm s5 key does not push them orange
    im.castShadow = true; im.frustumCulled = false; grp.add(im); const d = new THREE.Object3D(); const ph = spots.map(() => r() * 10);
    parts.push({ grp: new THREE.Group(), update: (t) => {
      spots.forEach(([x, z, onWalk], i) => { const u = (t + ph[i]) % 2.3; const hop = u < 0.25 ? Math.sin(u / 0.25 * Math.PI) * 0.08 : 0; const n = Math.floor((t + ph[i]) / 2.3);
        const a = ph[i] + n * 1.9; d.position.set(x + Math.sin(n * 2.1 + i) * 0.2, (onWalk ? walkY : soilY) + hop, z + Math.cos(n * 1.7 + i) * 0.15); d.rotation.set(Math.max(0, Math.sin(t * 5 + ph[i])) * 0.5, a, 0); d.updateMatrix(); im.setMatrixAt(i, d.matrix); });
      im.instanceMatrix.needsUpdate = true;
    } });
  }
  /* --- a hoopoe probing the soil beside the walk --- */
  {
    const hp = new THREE.Group(); const buff = std(0x6a5446, 1.0), blk = std(0x1c1a18, 0.8), wht = std(0xe8e0d0, 0.8), blk2 = std(0x2a2420, 0.9);
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), buff); body.scale.set(0.85, 0.85, 1.5); body.position.y = 0.12; hp.add(body);
    // bold zebra barring across the folded wings and lower back: five alternating bands wrapping over the back
    for (let k = 0; k < 5; k++) for (const sx of [-1, 0, 1]) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(sx ? 0.02 : 0.07, sx ? 0.04 : 0.014, 0.03), k % 2 ? wht : blk);
      b.position.set(sx * 0.048, sx ? 0.135 : 0.178 - k * 0.006, -0.0 - k * 0.032); if (sx) b.rotation.z = -sx * 0.5; hp.add(b);
    }
    const tail = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.012, 0.12), blk); tail.position.set(0, 0.13, -0.17); hp.add(tail);
    const tband = new THREE.Mesh(new THREE.BoxGeometry(0.062, 0.014, 0.022), wht); tband.position.set(0, 0.13, -0.17); hp.add(tband); // white tail band
    // short dark legs (with a toe each) under the belly: a hoopoe squats low, showing only ~2-3 cm of tarsus,
    // so the body is lowered 0.03 onto 3.5 cm legs (pass 5 had 9 cm stilts that read as a wader)
    for (const o of hp.children) o.position.y -= 0.03;
    for (const sx of [-1, 1]) {
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.035, 4), blk2); leg.position.set(sx * 0.02, 0.0175, 0.01); leg.rotation.x = 0.25; hp.add(leg);
      const toe = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.004, 0.03), blk2); toe.position.set(sx * 0.02, 0.002, 0.018); hp.add(toe);
    }
    const head = new THREE.Group(); head.position.set(0, 0.18 - 0.03, 0.08); hp.add(head);
    head.add(new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), buff));
    // long decurved bill: two cone segments, the outer one bent further down
    const bill = new THREE.Group(); bill.position.set(0, -0.01, 0.035); head.add(bill);
    const b1 = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.0075, 0.06, 5).translate(0, 0.03, 0), blk); b1.rotation.x = Math.PI / 2 + 0.25; bill.add(b1);
    const b2 = new THREE.Mesh(new THREE.ConeGeometry(0.004, 0.055, 5).translate(0, 0.0275, 0), blk); b2.position.set(0, -Math.sin(0.25) * 0.06, Math.cos(0.25) * 0.06); b2.rotation.x = Math.PI / 2 + 0.6; bill.add(b2);
    const crest = new THREE.Group(); head.add(crest);
    for (let k = 0; k < 5; k++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.06, 0.02), k === 2 ? buff : buff); f.position.set(0, 0.04, -0.03 + k * 0.012); f.rotation.x = -0.9 + k * 0.4; const tip = new THREE.Mesh(new THREE.BoxGeometry(0.009, 0.015, 0.021), blk); tip.position.y = 0.03; f.add(tip); crest.add(f); }
    hp.position.set(24.5, walkY, -2.6); hp.rotation.y = -2.2; /* on the walk edge, inside the s5 lens */ hp.traverse((o) => { if (o.isMesh) o.castShadow = true; }); grp.add(hp);
    parts.push({ grp: new THREE.Group(), update: (t) => { const k = Math.max(0, Math.sin(t * 1.9)); head.rotation.x = k * k * 1.0; body.rotation.x = k * 0.25; crest.scale.y = (Math.sin(t * 0.45) > 0.7) ? 1.6 : 0.7; crest.rotation.x = (Math.sin(t * 0.45) > 0.7) ? -0.3 : 0.6; hp.rotation.y = -2.2 + Math.floor(t / 3.1) * 0.7; } });
  }
  for (const p of parts) grp.add(p.grp);
  const update = (t) => parts.forEach((p) => p.update(t));
  return { grp, update };
}

/* ===================== Mud bar and low-water margins ===================== */
// Late October is the Euphrates' lowest water: a low sand-and-mud bar lies in mid-channel and silt shelves line the quays.
export function makeMudbar() {
  const grp = new THREE.Group(); grp.name = 'mudbar'; const r = mulberry32(515); const lv = L.RIVER.level;
  const cl = MUDBAR.map(([x, z]) => new V3(x, 0, z)); const curve = new THREE.CatmullRomCurve3(cl, false, 'centripetal');
  const NS = 90, NW = 18; const pos = [], col = [], idx = [];
  // Euphrates low-water silt: grey-buff when dry, dark grey-brown at the wet margin (not green-slate)
  const wet = new THREE.Color(0x64543e), mud = new THREE.Color(0x84704e), silt = new THREE.Color(0xb8986a), c = new THREE.Color();
  const hw = (u) => { const f = u * (MUDBAR_W.length - 1); const i = Math.min(MUDBAR_W.length - 2, Math.floor(f)); return MUDBAR_W[i] + (MUDBAR_W[i + 1] - MUDBAR_W[i]) * (f - i); };
  for (let i = 0; i <= NS; i++) {
    const u = i / NS; const p = curve.getPoint(u); const tg = curve.getTangent(u); const nrm = new V3(-tg.z, 0, tg.x).normalize();
    const W = hw(u) * (1 + 0.18 * Math.sin(u * 23 + 1) + 0.1 * Math.sin(u * 51));
    const end = Math.min(1, u * 8, (1 - u) * 6);
    for (let j = 0; j <= NW; j++) {
      const w = j / NW * 2 - 1; const ww = W * w * (1.35 - 0.35 * end); const ridge = Math.pow(Math.max(0, 1 - w * w), 0.6);
      const h = lv - 0.55 + (0.55 + 0.42 * end) * ridge + (r() - 0.5) * 0.04 + 0.05 * Math.sin(p.z * 0.4 + w * 3);
      pos.push(p.x + nrm.x * ww, h, p.z + nrm.z * ww);
      const above = h - lv; c.copy(above < 0.05 ? wet : above < 0.22 ? mud : silt).lerp(above < 0.22 ? mud : silt, Math.min(1, Math.max(0, (above - 0.02) * 4)) * 0.5);
      c.multiplyScalar(0.9 + r() * 0.2); col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < NS; i++) for (let j = 0; j < NW; j++) { const a = i * (NW + 1) + j, b = a + NW + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
  // the near-horizontal bar is lit mostly by the blue sky (the sun is only ~6 deg up), so it read slate: warm albedo plus a
  // faint warm bounce term (light thrown back off the sunlit quay and water) keep it buff
  // A damped (0.55) response to the blue-sky environment plus a stronger warm bounce keeps the bar buff silt (hue ~40)
  // instead of olive-khaki. (A sky-only envExplicit map at 0.4 was tried: it turned the bar dark brown.)
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, side: THREE.DoubleSide, emissive: 0x34200c, envMapIntensity: 0.55 });
  const bar = new THREE.Mesh(g, mat); bar.receiveShadow = true; grp.add(bar);
  // silt shelves at the foot of both quays (irregular width, sloping under the water)
  const shelf = (x0, dir, z0, z1, seed) => {
    const rr = mulberry32(seed); const n = Math.round((z1 - z0) / 4); const p = [], cc = [], id = [];
    for (let i = 0; i <= n; i++) { const z = z0 + (z1 - z0) * i / n; const w = 3 + 2.5 * (0.5 + 0.5 * Math.sin(z * 0.05 + seed)) + rr() * 1.2;
      for (const [k, h] of [[0, lv + 0.18], [0.55, lv + 0.06], [1, lv - 0.35]]) { p.push(x0 + dir * w * k, h + (rr() - 0.5) * 0.03, z); const cl2 = (h > lv + 0.1 ? mud : wet).clone().multiplyScalar(0.9 + rr() * 0.2); cc.push(cl2.r, cl2.g, cl2.b); } }
    for (let i = 0; i < n; i++) for (let j = 0; j < 2; j++) { const a = i * 3 + j, b = a + 3; id.push(a, b, a + 1, a + 1, b, b + 1); }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); sg.setAttribute('color', new THREE.Float32BufferAttribute(cc, 3)); sg.setIndex(id); sg.computeVertexNormals();
    const m = new THREE.Mesh(sg, mat); m.receiveShadow = true; grp.add(m);
  };
  shelf(L.RIVER.xWest + 3, 1, -1200, 1200, 3); // west quay inner face at xWest + 3
  shelf(L.RIVER.xEast - 6, -1, -1200, L.WALL_N.z, 5); // east quay north of the city wall (6 m thick)
  shelf(L.RIVER.xEast - 3, -1, L.WALL_N.z, 600, 7);
  return grp;
}
// points on the bar for planting / birds: u along the bar 0..1, w across -1 (west) .. 1 (east)
export function mudbarPoint(u, w) {
  const curve = new THREE.CatmullRomCurve3(MUDBAR.map(([x, z]) => new V3(x, 0, z)), false, 'centripetal');
  const p = curve.getPoint(u), tg = curve.getTangent(u); const nrm = new V3(-tg.z, 0, tg.x).normalize();
  const f = u * (MUDBAR_W.length - 1); const i = Math.min(MUDBAR_W.length - 2, Math.floor(f)); const W = MUDBAR_W[i] + (MUDBAR_W[i + 1] - MUDBAR_W[i]) * (f - i);
  // nrm points west (-x) for this south-east running bar: flip so w > 0 is east
  const s = nrm.x < 0 ? -1 : 1; const ww = w * W * s;
  const end = Math.min(1, u * 8, (1 - u) * 6); const ridge = Math.pow(Math.max(0, 1 - w * w), 0.6);
  return new V3(p.x + nrm.x * ww, L.RIVER.level - 0.55 + (0.55 + 0.42 * end) * ridge, p.z + nrm.z * ww);
}

/* ===================== Wading birds ===================== */
// kinds: 'great' (great egret, winter: yellow bill, black legs, ~1 m), 'little' (little egret: black bill, yellow feet),
// 'heron' (grey heron ~0.95 m: grey back, white head and neck, black eye-stripe and crest, yellow dagger bill)
export function wadingBirds(spots) {
  const grp = new THREE.Group(); grp.name = 'waders';
  const white = std(0xf3f0e8, 0.7), grey = std(0x8a8e92, 0.8), pale = std(0xdedcd4, 0.8), black = std(0x1c1c1a, 0.7), yellow = std(0xd8b030, 0.5), legDark = std(0x222018, 0.6), legHeron = std(0x8a7a52, 0.7);
  const rigs = [];
  spots.forEach((s, i) => {
    const kind = s.kind || (s.heron ? 'heron' : 'great'); const heron = kind === 'heron', little = kind === 'little';
    const b = new THREE.Group(); const bodyM = heron ? grey : white; const legLen = heron ? 0.62 : 0.56;
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), bodyM); body.scale.set(0.8, 0.9, 1.75); body.position.y = legLen + 0.08; body.rotation.x = -0.2; b.add(body);
    if (heron) { const sh = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.06, 0.12), black); sh.position.set(0, legLen + 0.16, 0.14); b.add(sh); const tl = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.04, 0.2), std(0x5e6266)); tl.position.set(0, legLen + 0.05, -0.28); tl.rotation.x = 0.3; b.add(tl); }
    else { const pl = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.02, 0.26), white); pl.position.set(0, legLen + 0.03, -0.3); pl.rotation.x = 0.35; b.add(pl); }
    const neck = new THREE.Group(); neck.position.set(0, legLen + 0.15, 0.2); b.add(neck);
    const nm = heron ? pale : white; const nl = heron ? 0.42 : 0.4;
    const n1 = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.045, nl * 0.55, 6).translate(0, nl * 0.27, 0), nm); n1.rotation.x = 0.45; neck.add(n1);
    const upper = new THREE.Group(); upper.position.set(0, Math.cos(0.45) * nl * 0.55, Math.sin(0.45) * nl * 0.55); neck.add(upper);
    const n2 = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.03, nl * 0.5, 6).translate(0, nl * 0.25, 0), nm); n2.rotation.x = -0.35; upper.add(n2);
    const head = new THREE.Group(); head.position.set(0, Math.cos(0.35) * nl * 0.5, -Math.sin(0.35) * nl * 0.5); upper.add(head);
    head.add(new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6).scale(0.9, 0.9, 1.2), heron ? pale : white));
    const bk = new THREE.Mesh(new THREE.ConeGeometry(0.017, heron ? 0.16 : 0.14, 5), little ? black : yellow); bk.rotation.x = Math.PI / 2; bk.position.set(0, -0.005, 0.12); head.add(bk);
    if (heron) { for (const sx of [-1, 1]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.014, 0.08), black); st.position.set(sx * 0.04, 0.012, -0.01); head.add(st); } const cr = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.003, 0.16, 4), black); cr.rotation.x = -1.2; cr.position.set(0, 0.02, -0.1); head.add(cr); }
    if (little) { const cr = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.002, 0.12, 4), white); cr.rotation.x = -1.3; cr.position.set(0, 0.03, -0.08); head.add(cr); }
    for (const sx of [-1, 1]) {
      const l = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.01, legLen, 4), heron ? legHeron : legDark); l.position.set(sx * 0.05, legLen / 2, 0.02); b.add(l);
      if (little) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.012, 0.08), yellow); f.position.set(sx * 0.05, 0.006, 0.04); b.add(f); }
    }
    b.position.set(s.x, s.y, s.z); b.rotation.y = s.ry ?? i; b.scale.setScalar(s.k ?? (little ? 0.6 : heron ? 1.0 : 1.0));
    b.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    grp.add(b); rigs.push({ neck, upper, head, period: 6.5 + (i % 5) * 1.7, ph: i * 2.3, yaw: b.rotation.y, b, still: !!s.still });
  });
  const update = (t) => rigs.forEach((g, i) => {
    // slow scanning, then a fast strike (neck shoots forward-down ~0.15 s) and recovery, then a swallow-lift
    const u = (t + g.ph) % g.period; let k = 0;
    if (!g.still) { if (u < 0.15) k = u / 0.15; else if (u < 0.5) k = 1 - (u - 0.15) / 0.35; }
    const scan = Math.sin(t * 0.5 + g.ph);
    g.neck.rotation.x = 1.15 * k - 0.1 * Math.max(0, scan); g.upper.rotation.x = 0.55 * k; g.head.rotation.x = 0.4 * k + (u > 0.5 && u < 1.1 ? -0.4 * Math.sin((u - 0.5) / 0.6 * Math.PI) : 0);
    g.neck.rotation.y = 0.25 * Math.sin(t * 0.3 + g.ph);
  });
  return { grp, update };
}

/* ===================== Great white pelicans resting on the river ===================== */
export function pelicans(spots) {
  // resting great white pelican: bulky low body with a faint pink autumn flush, head drawn back onto the shoulders
  // (neck folded in an S), the ~40 cm bill and yellow-orange pouch lying forward-down along the breast; the black
  // primaries show only as narrow dark edges along the rear flanks, plus a short tail.
  const grp = new THREE.Group(); grp.name = 'pelicans'; const wh = std(0xf4e8e0, 0.75), billM = std(0xe8b070, 0.5), pouch = std(0xe09a50, 0.55), dark = std(0x1e1c1c, 0.8), eye = std(0xe8c890, 0.6);
  const items = spots.map((s, i) => {
    const b = new THREE.Group();
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.34, 14, 10), wh); body.scale.set(0.95, 0.66, 1.55); body.position.y = 0.1; b.add(body);
    const back = new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 8), wh); back.scale.set(0.85, 0.5, 1.25); back.position.set(0, 0.22, -0.08); b.add(back); // folded wings
    for (const sx of [-1, 1]) { // black primaries: a narrow edge along each rear flank and crossed tips above the tail
      const ed = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.3), dark); ed.position.set(sx * 0.22, 0.2, -0.3); ed.rotation.y = sx * 0.25; b.add(ed); // half inside the folded-wing hump
      const tp = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.022, 0.22), dark); tp.position.set(sx * 0.04, 0.23, -0.46); tp.rotation.set(-0.15, -sx * 0.15, 0); b.add(tp); // tips meeting over the tail
    }
    const tail = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.03, 0.1), wh); tail.position.set(0, 0.17, -0.56); tail.rotation.x = -0.25; b.add(tail);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.12, 0.22, 10), wh); neck.position.set(0, 0.34, 0.33); neck.rotation.x = 0.5; b.add(neck);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.095, 10, 8), wh); head.scale.set(0.9, 0.95, 1.15); head.position.set(0, 0.44, 0.25); b.add(head);
    for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.014, 6, 4), eye); e.position.set(sx * 0.07, 0.46, 0.3); b.add(e); }
    const bill = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.5, 6), billM); bill.scale.set(0.8, 1, 0.7); bill.rotation.x = Math.PI / 2 + 0.35; bill.position.set(0, 0.36, 0.48); b.add(bill);
    const hook = new THREE.Mesh(new THREE.SphereGeometry(0.022, 6, 4), std(0xd07040, 0.5)); hook.scale.set(0.8, 0.8, 1.4); hook.position.set(0, 0.36 - Math.sin(0.35) * 0.25, 0.48 + Math.cos(0.35) * 0.25); b.add(hook); // reddish hooked tip
    const pch = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), pouch); pch.scale.set(1, 0.8, 3.2); pch.rotation.x = 0.35; pch.position.set(0, 0.3, 0.46); b.add(pch);
    b.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    b.scale.setScalar(s.k ?? 1.1); grp.add(b); return { b, s, ph: i * 1.7 };
  });
  const update = (t) => items.forEach(({ b, s, ph }) => {
    b.position.set(s.x + Math.sin(t * 0.1 + ph) * 0.6, L.RIVER.level - 0.02 + Math.sin(t * 1.2 + ph) * 0.02, s.z + t * (s.drift ?? 0.22));
    b.rotation.y = (s.ry ?? 0) + Math.sin(t * 0.15 + ph) * 0.25;
  });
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
    p.g.position.set(0.3, -0.05, 0); p.g.scale.setScalar(0.95); b.add(p.g);
    const oar = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 2.6, 5), std(0x6b4a2e)); oar.position.set(0.9, 0.2, 0.3); b.add(oar);
    if (cargo) for (let k = 0; k < 5; k++) { const j = new THREE.Mesh(new THREE.SphereGeometry(0.22, 8, 6), std(cargo === 'jars' ? 0xa86a42 : 0xc8a050, 0.8)); j.scale.set(1, 1.3, 1); j.position.set(-0.6 + (k % 3) * 0.35, 0.0, -0.5 + Math.floor(k / 3) * 0.6); b.add(j); }
    b.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    grp.add(b); boats.push({ b, p, oar, x, z, speed, seed });
  };
  // routes keep clear of the mid-channel bar (MUDBAR, x -186..-116, z 70..232)
  mk(-140, -150, 0.9, 'jars', 3); mk(-195, -20, 0.6, 'dates', 4); mk(-99, 112, 1.1, null, 5); mk(-205, 300, 0.7, 'jars', 6);
  const update = (t) => boats.forEach((o, i) => {
    o.b.position.set(o.x + Math.sin(t * 0.13 + i) * 3, L.RIVER.level + 0.15 + Math.sin(t * 1.3 + i) * 0.04, o.z + t * o.speed);
    o.b.rotation.y = t * 0.08 + i; o.b.rotation.z = Math.sin(t * 1.1 + i) * 0.03;
    if (typeof o.p.idle === 'function') o.p.idle(t);
    o.oar.rotation.set(Math.sin(t * 1.5 + i) * 0.5, 0, 0.9); if (o.p.holdOar) { o.oar.updateMatrixWorld(true); o.p.holdOar(o.oar); } else { if (o.p.aR) o.p.aR.sh.rotation.x = -0.8 + Math.sin(t * 1.5 + i) * 0.5; if (o.p.aL) o.p.aL.sh.rotation.x = -0.8 + Math.sin(t * 1.5 + i) * 0.5; }
  });
  return { grp, update };
}

/* ===================== Donkey with panniers (grey-dun ass with dorsal stripe and shoulder cross) ===================== */
export function makeDonkey() {
  const g = new THREE.Group(); const c = std(0x8a7f72, 0.9), dark = std(0x3a332c, 0.9), muzzle = std(0xcfc4b0, 0.9), belly = std(0xb0a696, 0.9), hoof = std(0x26211c, 0.8);
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.29, 0.72, 4, 12), c); body.rotation.z = Math.PI / 2; body.position.y = 0.98; g.add(body);
  const bel = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.6, 4, 10), belly); bel.rotation.z = Math.PI / 2; bel.position.y = 0.9; g.add(bel);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.18, 0.6, 10), c); neck.position.set(0.58, 1.24, 0); neck.rotation.z = -0.75; g.add(neck);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.2, 0.19), c); head.position.set(0.86, 1.38, 0); head.rotation.z = -0.55; g.add(head);
  const mz = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.17, 0.17), muzzle); mz.position.set(1.04, 1.25, 0); mz.rotation.z = -0.55; g.add(mz);
  const mane = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.1, 0.04), dark); mane.position.set(0.55, 1.38, 0); mane.rotation.z = -0.75; g.add(mane);
  for (const s of [-1, 1]) { const ear = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.3, 5), c); ear.position.set(0.72, 1.62, s * 0.07); ear.rotation.set(s * 0.25, 0, 0.35); g.add(ear); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.025, 0.08, 5), dark); tip.position.y = 0.12; ear.add(tip); }
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.02, 0.05), dark); stripe.position.set(0, 1.275, 0); g.add(stripe);
  const cross = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.02, 0.62), dark); cross.position.set(0.32, 1.255, 0); cross.rotation.x = 0; g.add(cross);
  for (const s of [-1, 1]) { const cr = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.22, 0.02), dark); cr.position.set(0.32, 1.15, s * 0.28); cr.rotation.x = s * 0.35; g.add(cr); }
  const tail = new THREE.Group(); tail.position.set(-0.65, 1.08, 0); g.add(tail);
  const tl = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.025, 0.5, 5).translate(0, -0.25, 0), c); tail.add(tl);
  const tuft = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.16, 6), dark); tuft.position.y = -0.52; tuft.rotation.x = Math.PI; tail.add(tuft); tail.rotation.z = -0.25;
  const legs = [];
  for (const [x, z] of [[0.42, 0.14], [0.42, -0.14], [-0.4, 0.14], [-0.4, -0.14]]) {
    const l = new THREE.Group(); l.position.set(x, 0.82, z);
    l.add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.042, 0.76, 7).translate(0, -0.38, 0), c));
    const h = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.06, 0.08), hoof); h.position.y = -0.79; l.add(h);
    g.add(l); legs.push(l);
  }
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.4, 0.2), std(0x9a8456)); p.position.set(0, 0.98, s * 0.38); g.add(p); }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  g.rotation.y = -Math.PI / 2; // local +x is forward; caller's rotation overrides
  const walk = (ph) => { legs.forEach((l, i) => { l.rotation.z = Math.sin(ph + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI / 2 : 0)) * 0.35; }); tail.rotation.x = Math.sin(ph * 0.5) * 0.15; };
  return { g, walk };
}
