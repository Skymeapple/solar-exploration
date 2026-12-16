// Human figures (Neo-Babylonian costume), their poses and walk cycle, and the shaduf rig.
// Everything is animated as a pure function of time t (seconds).
import * as THREE from 'three';
import { mulberry32 } from './rng.js';

const V3 = THREE.Vector3;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const lerp = (a, b, k) => a + (b - a) * k;
const frac = (x) => x - Math.floor(x);
const std = (c, r = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...extra });
const hexs = (c) => '#' + new THREE.Color(c).getHexString();

/* ------------------------------------------------------------------ costume textures */
const texCache = new Map();
function canvasTex(key, w, h, draw) {
  if (texCache.has(key)) return texCache.get(key);
  const c = document.createElement('canvas'); c.width = w; c.height = h; const ctx = c.getContext('2d'); draw(ctx, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 4; t.needsUpdate = true; texCache.set(key, t); return t;
}
function weave(ctx, w, h, seed, amt) {
  const img = ctx.getImageData(0, 0, w, h); const d = img.data; const r = mulberry32(seed);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4; const n = (r() - 0.5) * amt + (((x >> 1) + (y >> 1)) % 2 ? amt * 0.25 : -amt * 0.25);
    d[i] = clamp(d[i] + n, 0, 255); d[i + 1] = clamp(d[i + 1] + n, 0, 255); d[i + 2] = clamp(d[i + 2] + n, 0, 255);
  }
  ctx.putImageData(img, 0, 0);
}
// Garment cloth. The canvas bottom is v = 0 (hem of a lathe / cuff of a sleeve): trim band + bead-like fringe.
// q = (girth per u-repeat) / (height per v-span): rosettes are drawn squashed by q so they read round on the body.
function garmentTex(base, trim, { hem = true, rosette = 0, stripe = 0, q = 0.42 } = {}) {
  return canvasTex(`g${base}-${trim}-${hem}-${rosette}-${stripe}-${q}`, 128, 128, (ctx, S) => {
    ctx.fillStyle = hexs(base); ctx.fillRect(0, 0, S, S); weave(ctx, S, S, 7, 14);
    if (stripe) { ctx.globalAlpha = 0.35; ctx.fillStyle = hexs(stripe); for (let x = 0; x < S; x += 16) ctx.fillRect(x, 0, 2, S); ctx.globalAlpha = 1; }
    if (rosette) { // gold appliqué rosettes (Marduk-apla-iddina kudurru, Neo-Babylonian temple textile texts)
      ctx.fillStyle = hexs(rosette); const qx = q > 1 ? 1 / q : 1, qy = q > 1 ? 1 : q;
      for (let y = 4, row = 0; y < S * (hem ? 0.8 : 1); y += 16 * Math.min(1, q), row++) for (let x = (row % 2) * 8 + 4; x < S; x += 16) {
        for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; ctx.beginPath(); ctx.ellipse(x + Math.cos(a) * 2.4 * qx, y + Math.sin(a) * 2.4 * qy, 1.2 * qx, 1.2 * qy, 0, 0, 7); ctx.fill(); }
        ctx.beginPath(); ctx.ellipse(x, y, 1.1 * qx, 1.1 * qy, 0, 0, 7); ctx.fill();
      }
    }
    if (hem) {
      ctx.fillStyle = hexs(trim); ctx.fillRect(0, S * 0.84, S, S * 0.1);
      ctx.fillStyle = hexs(rosette || base); ctx.fillRect(0, S * 0.865, S, S * 0.012);
      ctx.fillStyle = hexs(trim); for (let x = 0; x < S; x += 3) ctx.fillRect(x, S * 0.94, 1.6, S * 0.06); // fringe tassels
    }
  });
}
// Flat shawl band: patterned band in the top 70 %, open fringe (alpha) in the bottom 30 %.
function bandTex(base, edge) {
  return canvasTex(`b${base}-${edge}`, 128, 64, (ctx, W, H) => {
    ctx.clearRect(0, 0, W, H); const bh = H * 0.7;
    ctx.fillStyle = hexs(base); ctx.fillRect(0, 0, W, bh); weave(ctx, W, Math.floor(bh), 11, 12);
    ctx.fillStyle = hexs(edge); ctx.fillRect(0, 2, W, 3); ctx.fillRect(0, bh - 6, W, 3);
    for (let x = 4; x < W; x += 10) ctx.fillRect(x, bh * 0.42, 4, 4);
    ctx.fillStyle = hexs(base); for (let x = 0; x < W; x += 4) ctx.fillRect(x, bh, 2, H - bh - (x % 8 ? 2 : 0));
  });
}
function wickerTex() {
  return canvasTex('wicker', 128, 128, (ctx, S) => {
    ctx.fillStyle = '#8a7046'; ctx.fillRect(0, 0, S, S);
    for (let r = 6; r < 64; r += 5) { ctx.strokeStyle = r % 10 ? '#6e5634' : '#a48a5a'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.arc(64, 64, r, 0, 7); ctx.stroke(); }
    ctx.strokeStyle = 'rgba(60,44,26,0.6)'; ctx.lineWidth = 1; for (let k = 0; k < 24; k++) { const a = k * Math.PI / 12; ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(64 + Math.cos(a) * 64, 64 + Math.sin(a) * 64); ctx.stroke(); }
  });
}

// Beard: near-black with horizontal rows of small tight curls (the 'ribbed' Assyro-Babylonian beard).
function beardTex(rows) {
  return canvasTex(`beard${rows}`, 64, 128, (ctx, W, H) => {
    ctx.fillStyle = '#21170f'; ctx.fillRect(0, 0, W, H); const r = mulberry32(17 + rows); const rh = H / rows;
    for (let k = 0; k < rows; k++) {
      const yc = (k + 0.5) * rh; const gr = ctx.createLinearGradient(0, k * rh, 0, (k + 1) * rh); gr.addColorStop(0, 'rgba(70,52,36,0.55)'); gr.addColorStop(0.7, 'rgba(30,22,15,0)'); gr.addColorStop(1, 'rgba(6,4,2,0.9)');
      ctx.fillStyle = gr; ctx.fillRect(0, k * rh, W, rh);
      for (let x = (k % 2) * 3.5 + 2, i = 0; x < W; x += 7, i++) { // filled curl spirals with a dark centre
        const cy = yc + (r() - 0.5) * 2, cx = x + (r() - 0.5), rad = Math.min(2.9, rh * 0.25);
        ctx.fillStyle = '#3a2a1e'; ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = '#1a120b'; ctx.lineWidth = 0.8; ctx.beginPath(); ctx.arc(cx, cy, rad * 0.55, 0.6, 5.6); ctx.stroke();
        ctx.fillStyle = '#0c0805'; ctx.fillRect(cx - 0.5, cy - 0.5, 1, 1);
      }
    }
  });
}

// Mud-brick (sun-dried, mud-plastered joints) for the shaduf operators' steps; tile = 0.5 m.
function mudTex() {
  return canvasTex('mudbrick', 128, 128, (ctx, S) => {
    ctx.fillStyle = '#8d6f4e'; ctx.fillRect(0, 0, S, S); weave(ctx, S, S, 23, 26);
    ctx.fillStyle = 'rgba(70,52,34,0.75)'; const ch = S / 6;
    for (let k = 0; k < 6; k++) { ctx.fillRect(0, k * ch, S, 2); for (let x = (k % 2) * S / 4; x < S; x += S / 2) ctx.fillRect(x, k * ch, 2, ch); }
  });
}
// scale a BoxGeometry's per-face UVs to its world size (texture tile in metres)
function boxUV(geo, w, h, d, tile) {
  const uv = geo.attributes.uv; const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let i = 0; i < 4; i++) { const j = f * 4 + i; uv.setXY(j, uv.getX(j) * dims[f][0] / tile, uv.getY(j) * dims[f][1] / tile); }
  return geo;
}

/* ------------------------------------------------------------------ body profiles (bottom -> top) */
const V2 = (P) => P.map(([r, y]) => new THREE.Vector2(r, y));
function radiusAt(P, y) { // P: [[r, y]...] sorted by y
  if (y <= P[0][1]) return P[0][0];
  for (let i = 1; i < P.length; i++) if (y <= P[i][1]) { const [r0, y0] = P[i - 1], [r1, y1] = P[i]; return lerp(r0, r1, (y - y0) / (y1 - y0)); }
  return P[P.length - 1][0];
}
function bodyProfile(female, hem, flare, w = 1) {
  const s = (r) => r * w;
  if (female) return [[s(0.14) + flare, hem], [s(0.15) + flare * 0.6, hem + 0.14], [s(0.165), 0.72], [s(0.145), 0.95], [s(0.135), 1.05], [s(0.16), 1.2], [s(0.18), 1.3], [s(0.175), 1.38], [0.11, 1.43], [0.052, 1.47]];
  return [[s(0.15) + flare, hem], [s(0.145) + flare * 0.6, hem + 0.12], [s(0.155), 0.75], [s(0.152), 0.95], [s(0.15), 1.02], [s(0.165), 1.18], [s(0.2), 1.33], [s(0.19), 1.39], [0.12, 1.44], [0.055, 1.47]];
}
// lathe v follows the point index, so profiles are resampled to even height steps (texture not smeared)
const even = (P, n = 12) => Array.from({ length: n + 1 }, (_, i) => { const y = P[0][1] + (P[P.length - 1][1] - P[0][1]) * i / n; return [radiusAt(P, y), y]; });
const split = (P, y0, y1) => { // sub-profile between y0 and y1 with interpolated ends
  const out = [[radiusAt(P, y0), y0]]; for (const p of P) if (p[1] > y0 && p[1] < y1) out.push(p); out.push([radiusAt(P, y1), y1]); return out;
};
// band wrapped around a lathe body: centre line y = yc + tilt*cos(theta - phase)
function wrapBand(P, yc, tilt, phase, w, fr, pad = 0.013, seg = 32, rep = 3) {
  const pos = [], uv = [], idx = []; const rows = [[w / 2, 1], [-w / 2, 0.3], [-w / 2 - fr, 0]];
  for (let i = 0; i <= seg; i++) {
    const th = (i / seg) * Math.PI * 2; const cy = yc + tilt * Math.cos(th - phase);
    for (const [dy, v] of rows) {
      const y = cy + dy; const r = radiusAt(P, v === 0 ? cy - w / 2 : y) + pad + (v === 0 ? 0.008 : 0);
      pos.push(r * Math.sin(th), y, r * Math.cos(th)); uv.push((i / seg) * rep, v);
    }
  }
  for (let i = 0; i < seg; i++) for (let j = 0; j < 2; j++) { const a = i * 3 + j, b = a + 3; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

/* ------------------------------------------------------------------ two-bone IK helpers */
const _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _t = new V3(), _p = new V3(), _e = new V3(), _f = new V3(), _x = new V3(), _y = new V3(), _z = new V3();
const ARM_A = 0.3, ARM_B = 0.29;
// Arm: aim the hand at `target` (in the shoulder's parent space) with the elbow toward `pole`; blend weight w with the rest pose.
function solveArm(arm, target, pole, w = 1) {
  if (w <= 0.001) return;
  _t.copy(target).sub(arm.sh.position); let d = _t.length(); const tn = _t.normalize();
  d = clamp(d, 0.1, ARM_A + ARM_B - 0.002);
  const beta = Math.acos(clamp((ARM_A * ARM_A + d * d - ARM_B * ARM_B) / (2 * ARM_A * d), -1, 1));
  _p.copy(pole).addScaledVector(tn, -pole.dot(tn)); if (_p.lengthSq() < 1e-6) _p.set(0, -1, 0).addScaledVector(tn, tn.y); _p.normalize();
  _e.copy(tn).multiplyScalar(ARM_A * Math.cos(beta)).addScaledVector(_p, ARM_A * Math.sin(beta));
  _f.copy(tn).multiplyScalar(d).sub(_e);
  _y.copy(_e).normalize().negate();                       // local -y = upper arm direction
  _z.copy(_f).addScaledVector(_y, -_f.dot(_y)); if (_z.lengthSq() < 1e-8) _z.copy(_p); _z.normalize();
  _x.crossVectors(_y, _z);
  _m.makeBasis(_x, _y, _z); _q.setFromRotationMatrix(_m);
  const flex = Math.acos(clamp(-_y.dot(_f.normalize()), -1, 1));
  if (w >= 0.999) { arm.sh.quaternion.copy(_q); arm.el.rotation.set(-flex, 0, 0); }
  else { arm.sh.quaternion.slerp(_q, w); arm.el.rotation.set(lerp(arm.el.rotation.x, -flex, w), 0, 0); }
}
const LEG_A = 0.4, LEG_B = 0.39, ANKLE = 0.07;
// Leg (sagittal plane): foot sole at local height fy and forward position fz; hip at (hy, hz).
function solveLeg(leg, hy, hz, fz, fy, pitch = 0) {
  const dz = fz - hz, dy = (fy + ANKLE) - hy; let d = Math.hypot(dz, dy); d = clamp(d, 0.2, LEG_A + LEG_B - 0.0005);
  const alpha = Math.atan2(dz, -dy);
  const beta = Math.acos(clamp((LEG_A * LEG_A + d * d - LEG_B * LEG_B) / (2 * LEG_A * d), -1, 1));
  const knee = Math.PI - Math.acos(clamp((LEG_A * LEG_A + LEG_B * LEG_B - d * d) / (2 * LEG_A * LEG_B), -1, 1));
  leg.hip.rotation.set(-(alpha + beta), 0, 0); leg.knee.rotation.set(knee, 0, 0); leg.ankle.rotation.set(alpha + beta - knee + pitch, 0, 0);
}

/* ------------------------------------------------------------------ person */
const SKIN = [0x8d5a3b, 0x7a4b30, 0x9a6744, 0x6e4329, 0x85553a];
const HAIR = 0x1a120c;
// types: king, queen, courtier, eunuch, priest, woman, gardener, labourer, guard
export function makePerson(opts = {}) {
  const r = mulberry32(opts.seed ?? 1);
  const type = opts.type || 'gardener';
  const female = type === 'woman' || type === 'queen';
  const long = !['gardener', 'labourer', 'guard'].includes(type);
  const elite = ['king', 'queen', 'courtier', 'eunuch'].includes(type);
  const beardless = female || type === 'priest' || type === 'eunuch' || !!opts.beardless;
  const skinCol = SKIN[Math.floor(r() * SKIN.length)];
  const scale = (opts.scale ?? (0.96 + r() * 0.08)) * (female ? 0.94 : 1);
  const wJit = 0.95 + r() * 0.1;
  const robeCol = opts.robe ?? 0xb9a27a, trimCol = opts.trim ?? 0x7a4a2a;
  const skin = std(skinCol, 0.68), hair = std(HAIR, 0.55), dark = std(0x16100c, 0.5);
  const robeTex = garmentTex(robeCol, trimCol, { rosette: opts.rosette || 0, q: long ? 0.42 : 0.55 }); robeTex.repeat.set(3, 1);
  const bodTex = garmentTex(robeCol, trimCol, { hem: false, rosette: opts.rosette || 0, q: 0.55 }); bodTex.repeat.set(3, 1);
  const robeMat = new THREE.MeshStandardMaterial({ map: robeTex, roughness: 0.92, side: THREE.DoubleSide });
  const bodMat = new THREE.MeshStandardMaterial({ map: bodTex, roughness: 0.92, side: THREE.DoubleSide });
  const sleeveTex = garmentTex(robeCol, trimCol, { rosette: opts.rosette || 0, q: 1.4 });
  const sleeveMat = new THREE.MeshStandardMaterial({ map: sleeveTex, roughness: 0.92 });

  const g = new THREE.Group(); const body = new THREE.Group(); g.add(body);
  const upper = new THREE.Group(); upper.position.y = 0.95; body.add(upper); // hip pivot: bending happens here
  const U = (m, y = 0) => { m.position.y += y - 0.95; upper.add(m); return m; };

  // garment: skirt (stays with the legs) + bodice (bends with the upper body)
  const hemY = long ? 0.05 : (type === 'guard' ? 0.52 : 0.48);
  const prof = bodyProfile(female, hemY, long ? (female ? 0.07 : 0.09) : 0.065, wJit);
  // the bodice laps 5 mm over the skirt from 0.82 up to the belt, so when the upper body bends at the hip its
  // lower edge flares out at the back like loose cloth instead of opening a seam
  const skirt = new THREE.Mesh(new THREE.LatheGeometry(V2(even(split(prof, hemY, 1.01), Math.round((1.01 - hemY) / 0.045))), 18), robeMat);
  const skirtP = new THREE.Group(); skirtP.position.y = 0.86; body.add(skirtP); skirt.position.y = -0.86; skirtP.add(skirt); // pivots at the hips
  const bodiceP = even(split(prof, 0.82, 1.47), 26).map(([rr, y]) => [y < 1.02 ? rr + 0.005 : rr, y]); bodiceP.push([0.0, 1.475]);
  const bodice = new THREE.Mesh(new THREE.LatheGeometry(V2(bodiceP.map(([rr, y]) => [rr, y - 0.95])), 18), bodMat); upper.add(bodice);
  // belt (broad on tunics)
  const beltW = long ? 0.06 : 0.09;
  const beltR = radiusAt(prof, 1.0) + 0.012;
  const belt = new THREE.Mesh(new THREE.CylinderGeometry(beltR, beltR + 0.004, beltW, 18), std(type === 'guard' ? 0x3a2618 : trimCol, 0.8)); U(belt, 1.0);
  if (type === 'guard') { const bk = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.07, 0.02), std(0xa07a40, 0.35, { metalness: 0.7 })); bk.position.set(0, 1.0 - 0.95, beltR + 0.01); upper.add(bk); }
  // flat fringed shawl wrapped diagonally (left shoulder -> right hip), Nabonidus stele / kudurru dress
  if (long && !female && type !== 'priest') {
    const sc = opts.shawl ?? trimCol;
    const bm = new THREE.MeshStandardMaterial({ map: bandTex(sc, opts.shawlEdge ?? robeCol), roughness: 0.9, side: THREE.DoubleSide, alphaTest: 0.5 });
    const band = new THREE.Mesh(wrapBand(prof, 1.17, 0.13, Math.PI / 2, 0.11, 0.05), bm); band.position.y = -0.95; upper.add(band);
    if (type === 'king') { const b2 = new THREE.Mesh(wrapBand(prof, 0.8, 0.07, -Math.PI / 2, 0.09, 0.06), bm); body.add(b2); }
  }

  // ---- head
  const head = new THREE.Group(); U(head, 1.5);
  head.add(new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.058, 0.14, 10).translate(0, -0.03, 0.005), skin));
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.105, 18, 14), skin); skull.scale.set(0.9, 1.08, 1); skull.position.y = 0.1; head.add(skull);
  // jaw tessellated finely enough that its intersection with the skull leaves no jagged seam on the chin
  const jaw = new THREE.Mesh(new THREE.SphereGeometry(0.07, 20, 14), skin); jaw.scale.set(0.92, 0.75, 0.9); jaw.position.set(0, 0.04, 0.025); head.add(jaw);
  // soft, slightly beaked nose (a faceted cone shaded its underside black and read as a muzzle)
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), skin); nose.scale.set(0.8, 1.15, 1.25); nose.position.set(0, 0.088, 0.1); head.add(nose);
  for (const s of [-1, 1]) {
    const ear = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), skin); ear.scale.set(0.45, 1, 0.75); ear.position.set(s * 0.093, 0.095, 0); head.add(ear);
    // large almond eye outlined in kohl, dull sclera (Babylonian/Assyrian convention), flat dark iris
    const scl = new THREE.Mesh(new THREE.SphereGeometry(0.016, 10, 6), std(0xb3a184, 0.7)); scl.scale.set(1.5, 0.62, 0.25); scl.position.set(s * 0.036, 0.117, 0.0935); head.add(scl);
    const iris = new THREE.Mesh(new THREE.SphereGeometry(0.0095, 8, 6), std(0x24160e, 0.5)); iris.scale.z = 0.35; iris.position.set(s * 0.036, 0.117, 0.0952); head.add(iris);
    const lid = new THREE.Mesh(new THREE.BoxGeometry(0.052, 0.006, 0.012), hair); lid.position.set(s * 0.036, 0.1255, 0.0935); lid.rotation.z = -s * 0.08; head.add(lid);
    const low = new THREE.Mesh(new THREE.BoxGeometry(0.044, 0.003, 0.01), hair); low.position.set(s * 0.037, 0.1095, 0.0955); low.rotation.z = s * 0.06; head.add(low);
    const brow = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.011, 0.014), type === 'priest' ? std(0x2a1d14, 0.6) : hair); brow.position.set(s * 0.036, 0.137, 0.093); brow.rotation.z = -s * 0.12; head.add(brow);
  }
  const mouth = new THREE.Mesh(new THREE.BoxGeometry(0.036, 0.008, 0.01), std(0x5a2a22, 0.6)); mouth.position.set(0, 0.058, 0.098); head.add(mouth);
  // hair: cap tilted back (hairline at the forehead, low at the nape) + bunched shoulder-length hair
  if (type !== 'priest') {
    const hr = new THREE.Mesh(new THREE.SphereGeometry(0.114, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), hair); hr.position.set(0, 0.105, -0.008); hr.rotation.x = -0.55; hr.scale.set(0.93, 1.05, 1.03); head.add(hr);
    if (!female) {
      const nape = new THREE.Mesh(new THREE.SphereGeometry(0.085, 12, 8), hair); nape.scale.set(1.3, type === 'labourer' || type === 'gardener' ? 0.75 : 0.95, 0.8); nape.position.set(0, 0.0, -0.078); head.add(nape);
    }
  }
  if (!beardless) { // squared beard: one tapered block; the ribbed curl rows are in the texture (no proud ridges)
    const L = type === 'king' ? 0.25 : (type === 'courtier' ? 0.2 : type === 'guard' ? 0.15 : 0.12);
    const rows = Math.max(3, Math.round(L / 0.045)); const top = 0.054; // starts under the lower lip
    const bMat = new THREE.MeshStandardMaterial({ map: beardTex(rows), roughness: 0.75 });
    // rounded in plan (front face bowed), tapering to a squared lower edge; the front slopes slightly forward
    const bg = new THREE.BoxGeometry(0.15, L, 0.095, 8, 5, 2); const pa = bg.attributes.position;
    for (let i = 0; i < pa.count; i++) { const k = (pa.getY(i) + L / 2) / L, x = pa.getX(i), z = pa.getZ(i);
      const front = (z + 0.0475) / 0.095; pa.setX(i, x * lerp(0.86, 1, k)); pa.setZ(i, z - front * 5.5 * x * x - (1 - k) * 0.004); }
    bg.computeVertexNormals();
    const bd = new THREE.Mesh(bg, bMat); bd.position.set(0, top - L / 2, 0.058); head.add(bd);
    if (type === 'king') for (let k = 0; k < 8; k++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.012, 6, 5), hair); c.position.set(-0.058 + k * 0.0166, top - L + 0.004, 0.1); head.add(c); }
    // sideburns stop below the cheekbone, so the cheek above y 0.13 shows skin
    for (const s of [-1, 1]) { const sb = new THREE.Mesh(new THREE.BoxGeometry(0.024, 0.09, 0.08), bMat); sb.position.set(s * 0.083, 0.085, 0.02); head.add(sb); }
    // narrow moustache raised clear of the lower lip, its ends curled down: a 1 cm strip of lip shows between
    // moustache and beard (Nabonidus stele)
    const mo = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.014, 0.025), hair); mo.position.set(0, 0.078, 0.103); head.add(mo);
    for (const s of [-1, 1]) { const ce = new THREE.Mesh(new THREE.SphereGeometry(0.008, 6, 5), hair); ce.position.set(s * 0.04, 0.07, 0.1); head.add(ce); }
    mouth.geometry.dispose(); mouth.geometry = new THREE.BoxGeometry(0.032, 0.009, 0.012); mouth.material = std(0x6a3428, 0.6); mouth.position.set(0, 0.064, 0.108);
  }
  // ---- headgear
  const gold = std(0xc79a35, 0.45, { metalness: 0.75 }); // rougher: the diadem must not blow out to white in low sun
  const fillet = (col, y = 0.122, rr = 0.111) => { const f = new THREE.Mesh(new THREE.TorusGeometry(rr, 0.012, 6, 24), std(col, 0.7)); f.rotation.x = Math.PI / 2 - 0.3; f.position.set(0, y, -0.006); head.add(f); return f; };
  if (type === 'king') {
    // Neo-Babylonian royal cap: tall, slightly tapering, rounded top; diadem band with lappets down the back
    const capTex = garmentTex(opts.cap ?? 0x7a2a22, 0xc79a35, { hem: false, rosette: 0xc9a040, q: 0.95 }).clone(); capTex.repeat.set(3, 1); capTex.needsUpdate = true;
    const capMat = new THREE.MeshStandardMaterial({ map: capTex, roughness: 0.8 });
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.084, 0.11, 0.22, 20, 1, true), capMat); cap.position.y = 0.25; head.add(cap);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(0.084, 20, 8, 0, Math.PI * 2, 0, Math.PI / 2), capMat); dome.scale.y = 0.62; dome.position.y = 0.36; head.add(dome);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.113, 0.116, 0.045, 20), gold); band.position.y = 0.155; head.add(band);
    for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; const ro = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.006, 8), gold); ro.rotation.x = Math.PI / 2; ro.rotation.z = 0; ro.position.set(Math.sin(a) * 0.118, 0.155, Math.cos(a) * 0.118); ro.lookAt(Math.sin(a) * 2, 0.155, Math.cos(a) * 2); head.add(ro); }
    for (const s of [-1, 1]) { const lap = new THREE.Mesh(new THREE.BoxGeometry(0.036, 0.44, 0.006), std(opts.cap ?? 0x7a2a22, 0.8)); lap.geometry.translate(0, -0.22, 0); lap.position.set(s * 0.032, 0.15, -0.118); lap.rotation.x = 0.17; head.add(lap); const tip = new THREE.Mesh(new THREE.BoxGeometry(0.036, 0.04, 0.008), gold); tip.position.y = -0.42; lap.add(tip); }
  } else if (type === 'courtier' || type === 'eunuch') {
    fillet(opts.fillet ?? trimCol);
  } else if (type === 'gardener' || type === 'labourer') {
    if (opts.headband !== false) fillet(opts.fillet ?? 0xb4a07a, 0.12, 0.112);
  } else if (type === 'guard') {
    const bronze = std(0x8a6a3a, 0.35, { metalness: 0.7 });
    const helm = new THREE.Mesh(new THREE.ConeGeometry(0.121, 0.25, 16, 1, true), bronze); helm.position.y = 0.255; head.add(helm);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.121, 0.011, 6, 20), bronze); rim.rotation.x = Math.PI / 2; rim.position.y = 0.132; head.add(rim);
    for (const s of [-1, 1]) { const ch = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.075, 0.06), bronze); ch.position.set(s * 0.108, 0.1, 0.03); head.add(ch); }
  } else if (female) {
    // mantle drawn over the head: open hood (gap at the face) + drape over the shoulders and down the back
    const vc = opts.veil ?? 0xc9b48c;
    const vMat = new THREE.MeshStandardMaterial({ map: garmentTex(vc, opts.veilTrim ?? trimCol), roughness: 0.92, side: THREE.DoubleSide });
    vMat.map.repeat.set(2, 1);
    const hp = [[0.215, -0.13], [0.19, -0.075], [0.152, -0.03], [0.132, 0.04], [0.13, 0.12], [0.114, 0.19], [0.072, 0.238], [0.0, 0.252]];
    const hood = new THREE.Mesh(new THREE.LatheGeometry(V2(hp), 24, Math.PI * 0.3, Math.PI * 1.4), vMat); head.add(hood);
    // coloured trim band along both face edges of the hood, so the cloth reads as cloth (not hair)
    const trimM = std(opts.veilTrim ?? trimCol, 0.8, { side: THREE.DoubleSide }); const hpT = hp.map(([rr, y]) => [rr + 0.004, y]);
    for (const ph of [Math.PI * 0.3, Math.PI * 1.7 - Math.PI * 0.055]) head.add(new THREE.Mesh(new THREE.LatheGeometry(V2(hpT), 3, ph, Math.PI * 0.055), trimM));
    // the attendant's mantle stops at the thigh (a knee-length one read as a conical sack from behind)
    const mp = even([type === 'woman' ? [0.282, 0.8] : [0.27, 0.55], [0.285, 0.85], [0.29, 1.15], [0.285, 1.3], [0.25, 1.38], [0.2, 1.42]], 16).map(([rr, y]) => [rr, y - 0.95]);
    const mantle = new THREE.Mesh(new THREE.LatheGeometry(V2(mp), 20, Math.PI * 0.56, Math.PI * 0.88), vMat); upper.add(mantle);
    if (type === 'woman') { // fringed trim strips down both vertical edges of the mantle, so its back reads as draped cloth
      const mpT = mp.map(([rr, y]) => [rr + 0.005, y]);
      for (const ph of [Math.PI * 0.56, Math.PI * 1.44 - Math.PI * 0.045]) upper.add(new THREE.Mesh(new THREE.LatheGeometry(V2(mpT), 2, ph, Math.PI * 0.045), trimM));
    }
    if (type === 'queen') {
      const di = new THREE.Mesh(new THREE.CylinderGeometry(0.128, 0.134, 0.04, 22, 1, true), gold); di.position.y = 0.155; head.add(di);
      for (let k = -3; k <= 3; k++) { const a = k * 0.42; const ro = new THREE.Mesh(new THREE.SphereGeometry(0.013, 8, 6), gold); ro.scale.z = 0.4; ro.position.set(Math.sin(a) * 0.135, 0.155, Math.cos(a) * 0.135); ro.lookAt(Math.sin(a) * 2, 0.155, Math.cos(a) * 2); head.add(ro); }
    }
    // dark hair at the forehead (above the brows) and down the temples inside the hood
    const fr = new THREE.Mesh(new THREE.SphereGeometry(0.113, 16, 6, Math.PI * 0.2, Math.PI * 0.6, Math.PI * 0.14, Math.PI * 0.2), hair); fr.position.set(0, 0.1, 0.0); head.add(fr);
    for (const ph of [-Math.PI * 0.08, Math.PI * 0.8]) { const tm = new THREE.Mesh(new THREE.SphereGeometry(0.115, 8, 8, ph, Math.PI * 0.28, Math.PI * 0.14, Math.PI * 0.4), hair); tm.position.set(0, 0.1, -0.005); head.add(tm); }
    for (const s of [-1, 1]) { const er = new THREE.Mesh(new THREE.TorusGeometry(0.012, 0.003, 4, 10), gold); er.position.set(s * 0.096, 0.065, 0.01); er.rotation.y = Math.PI / 2; head.add(er); }
  }

  // ---- arms (shoulder pivots in the upper body)
  const sleeveLen = type === 'king' ? 0.31 : (long ? 0.27 : 0.13);
  const arm = (side) => {
    const sh = new THREE.Group(); sh.position.set(side * 0.2 * wJit, 1.36 - 0.95, 0); upper.add(sh);
    sh.add(new THREE.Mesh(new THREE.SphereGeometry(0.052, 10, 8), sleeveMat));
    sh.add(new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.042, 0.3, 8).translate(0, -0.15, 0), skin));
    const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.06, long ? 0.058 : 0.056, sleeveLen, 10, 1, true).translate(0, -sleeveLen / 2, 0), sleeveMat); sh.add(sl);
    const el = new THREE.Group(); el.position.y = -ARM_A; sh.add(el);
    el.add(new THREE.Mesh(new THREE.SphereGeometry(0.043, 8, 6), skin));
    const fa = new THREE.Mesh(new THREE.CylinderGeometry(0.041, 0.032, 0.26, 8).translate(0, -0.13, 0), skin); el.add(fa);
    if (type === 'king') { // long sleeves to the wrist (dossier sec. 6): a second sleeve over the forearm
      fa.visible = false; const s2 = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.043, 0.24, 10, 1, true).translate(0, -0.12, 0), sleeveMat); el.add(s2);
      const wr = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 8).translate(0, -0.25, 0), skin); el.add(wr);
    }
    if (elite && type !== 'king') { const bang = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.007, 4, 12), gold); bang.rotation.x = Math.PI / 2; bang.position.y = -0.23; el.add(bang); }
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.042, 10, 8), skin); hand.scale.set(0.8, 1.3, 0.6); hand.position.y = -ARM_B; el.add(hand);
    return { sh, el, hand, side };
  };
  const aL = arm(1), aR = arm(-1);

  // ---- legs: hip -> knee -> ankle; feet bare (labour) or in sandals with heel caps (elites, guards)
  const sandal = std(0x6a4a30, 0.8);
  const shod = elite || type === 'guard' || type === 'woman';
  const leg = (side) => {
    const hip = new THREE.Group(); hip.position.set(side * 0.085 * wJit, 0.86, 0); body.add(hip);
    const th = new THREE.Mesh(new THREE.CylinderGeometry(0.054, 0.047, LEG_A, 8).translate(0, -LEG_A / 2, 0), skin); hip.add(th);
    const knee = new THREE.Group(); knee.position.y = -LEG_A; hip.add(knee);
    const kn = new THREE.Mesh(new THREE.SphereGeometry(0.048, 8, 6), skin); knee.add(kn);
    const sn = new THREE.Mesh(new THREE.CylinderGeometry(0.046, 0.033, LEG_B, 8).translate(0, -LEG_B / 2, 0), skin); knee.add(sn);
    const ankle = new THREE.Group(); ankle.position.y = -LEG_B; knee.add(ankle);
    const fg = new THREE.BoxGeometry(0.08, 0.055, 0.2); { const pa = fg.attributes.position; for (let i = 0; i < pa.count; i++) if (pa.getZ(i) > 0) { pa.setX(i, pa.getX(i) * 0.8); pa.setY(i, -0.0275 + (pa.getY(i) + 0.0275) * 0.6); } fg.computeVertexNormals(); }
    const foot = new THREE.Mesh(fg, skin); foot.position.set(0, -ANKLE + 0.0275 + (shod ? 0.014 : 0), 0.045); ankle.add(foot);
    if (shod) {
      const sole = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.014, 0.2), sandal); sole.position.set(0, -ANKLE + 0.007, 0.042); ankle.add(sole);
      const heel = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.03, 0.03), sandal); heel.position.set(0, -ANKLE + 0.025, -0.055); ankle.add(heel);
      const strap = new THREE.Mesh(new THREE.BoxGeometry(0.086, 0.012, 0.02), sandal); strap.position.set(0, -ANKLE + 0.055, 0.06); ankle.add(strap);
    }
    if (long) th.visible = kn.visible = sn.visible = false;
    return { hip, knee, ankle, side, foot };
  };
  const lL = leg(1), lR = leg(-1);

  // ---- props
  let prop = null; const hold = {}; // hold.L / hold.R : () => target point in g-local space
  if (opts.prop === 'basket') {
    prop = new THREE.Group(); const bk = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.15, 0.2, 14, 1, true), new THREE.MeshStandardMaterial({ map: wickerTex(), color: 0xd8c090, roughness: 0.95, side: THREE.DoubleSide })); prop.add(bk);
    const fill = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 6, 0, Math.PI * 2, 0, Math.PI * 0.35), std(opts.load ?? 0x6a4a2a, 0.95)); fill.position.y = -0.1; prop.add(fill);
    const pad = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.025, 5, 12), std(0xb8a47a)); pad.rotation.x = Math.PI / 2; pad.position.y = -0.11; prop.add(pad);
    prop.position.set(0, 1.85 - 0.95, 0); upper.add(prop);
    hold.Lu = new V3(0.2, 1.8 - 0.95, 0.04); // left hand steadies the rim (upper-body space)
  }
  if (opts.prop === 'jar') {
    prop = new THREE.Group(); const jar = new THREE.Mesh(new THREE.SphereGeometry(0.12, 14, 10), std(0xa86a42, 0.75)); jar.scale.set(1, 1.2, 1); prop.add(jar);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 0.09, 10), std(0xa86a42, 0.75)); neck.position.y = 0.16; prop.add(neck);
    const lip = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.012, 5, 12), std(0x9a5e3a)); lip.rotation.x = Math.PI / 2; lip.position.y = 0.205; prop.add(lip);
    prop.position.set(0, 1.86 - 0.95, 0); prop.rotation.z = 0.08; upper.add(prop);
    hold.Lu = new V3(0.13, 1.84 - 0.95, 0.03);
  }
  let spear = null, shield = null;
  if (opts.prop === 'spear' || type === 'guard') {
    spear = new THREE.Group(); const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.018, 2.3, 6).translate(0, 1.15, 0), std(0x6b4a2e)); spear.add(shaft);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.032, 0.22, 4), std(0x9a7a48, 0.35, { metalness: 0.75 })); tip.scale.z = 0.35; tip.position.y = 2.41; spear.add(tip);
    const butt = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.06, 6), std(0x9a7a48, 0.35, { metalness: 0.7 })); butt.rotation.x = Math.PI; butt.position.y = 0.03; spear.add(butt);
    spear.position.set(-0.29, 0.005, 0.14); g.add(spear);
    hold.R = new V3(-0.29, 1.08, 0.14);
  }
  if (type === 'guard') {
    shield = new THREE.Group();
    const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.035, 24), [new THREE.MeshStandardMaterial({ color: 0x6e5634, roughness: 0.9 }), new THREE.MeshStandardMaterial({ map: wickerTex(), roughness: 0.95 }), new THREE.MeshStandardMaterial({ color: 0x5a4428, roughness: 0.95 })]);
    shield.add(disc); const boss = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2), std(0x9a7a48, 0.3, { metalness: 0.8 })); boss.position.y = 0.018; shield.add(boss);
    const rimS = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.014, 5, 28), std(0x8a6a3a, 0.4, { metalness: 0.6 })); rimS.rotation.x = Math.PI / 2; shield.add(rimS);
    shield.rotation.z = -Math.PI / 2; shield.position.set(0.075, -0.13, 0.02); aL.el.add(shield);
    // short sword at the left hip on a baldric
    const sc = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.5, 0.025), std(0x3a2618, 0.7)); sc.position.set(0.21, 0.82, 0.07); sc.rotation.set(0.25, 0, 0.3); body.add(sc);
    const hilt = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.03), std(0x8a6a3a, 0.4, { metalness: 0.6 })); hilt.position.y = 0.3; sc.add(hilt);
  }
  if (opts.prop === 'hoe') { // short-handled hoe: shaft + broad blade
    prop = new THREE.Group(); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.02, 1, 6).translate(0, 0.5, 0), std(0x6b4a2e)); prop.add(sh);
    const bl = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.015, 0.2), std(0x6a5a46, 0.6, { metalness: 0.3 })); bl.position.set(0, 1.0, -0.08); bl.rotation.x = 0.4; prop.add(bl);
    upper.add(prop); prop.visible = true;
  }
  let parasol = null;
  if (opts.prop === 'parasol') {
    // Assyrian royal parasol (Ashurnasirpal II, Sennacherib at Lachish): small steep cone, knob finial,
    // a fringe of tassels round the rim (no drum valance) and a narrow cloth flap hanging at the rear
    parasol = new THREE.Group(); const red = 0x8e2a20;
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 1, 6).translate(0, 0.5, 0), std(0x5a3a22)); parasol.add(pole);
    const top = new THREE.Group(); parasol.add(top);
    const cMat = new THREE.MeshStandardMaterial({ map: garmentTex(0xb88a4a, red, { rosette: 0xd8b050, q: 0.8 }), roughness: 0.85, side: THREE.DoubleSide });
    // slightly convex (domed) cone, rim 0.46 m radius, 0.37 m tall
    const cp = even([[0.46, -0.18], [0.43, -0.1], [0.37, -0.01], [0.28, 0.08], [0.16, 0.15], [0.0, 0.19]], 10);
    const can = new THREE.Mesh(new THREE.LatheGeometry(V2(cp.map(([rr, y]) => [rr, y])), 22), cMat); top.add(can);
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.06, 0.06, 10), gold); crown.position.y = 0.19; top.add(crown);
    const fin = new THREE.Mesh(new THREE.SphereGeometry(0.042, 10, 8), gold); fin.position.y = 0.25; top.add(fin);
    const tMat = new THREE.MeshStandardMaterial({ map: bandTex(red, 0xd8b050), roughness: 0.85, side: THREE.DoubleSide, alphaTest: 0.5 });
    tMat.map = tMat.map.clone(); tMat.map.repeat.set(4, 1); tMat.map.needsUpdate = true;
    const val = new THREE.Mesh(new THREE.CylinderGeometry(0.465, 0.47, 0.08, 24, 1, true), tMat); val.position.y = -0.18 - 0.032; top.add(val);
    // short curtain lip at the rear rim, trailing back away from the king (a tall vertical flap read as a hanging
    // panel or sign beside his head); canopy cloth with the valance's red trim and fringe along its lower edge
    const flap = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.26).translate(0, -0.13, 0), new THREE.MeshStandardMaterial({ map: garmentTex(0xb88a4a, red, { q: 1.3 }), roughness: 0.85, side: THREE.DoubleSide })); flap.position.set(0, -0.17, -0.45); flap.rotation.x = 0.55; top.add(flap);
    flap.visible = false; // even trailing, from the s5 camera the flap still read as a box under the rim: the domed canopy with its tassel valance is the parasol
    g.add(parasol); parasol.userData = { pole, top, flap };
    rigParasol(parasol, new V3(0.0, 0.58, 0.27), new V3(opts.parasolOffset ?? 0.45, 2.46, opts.parasolAhead ?? 0.78));
  }
  // musicians (Ashurbanipal garden-party and Til-Tuba reliefs): vertical angular harp, lyre
  let instr = null; const wood = std(0x5a3a22, 0.6);
  // Plucking: note onsets per hand (sorted times). A synthetic rhythm is used unless rig.setCues(times) is given
  // the score's onsets (build/music_cues.json). Each onset: the hand moves to its string just before, then flicks
  // out through it (60 ms) and relaxes back (~200 ms), a 10-14 cm motion that reads at film scale.
  const ons = { R: [], L: [] };
  const synth = (twoHands) => { const rr = mulberry32((opts.seed || 0) * 31 + 7); ons.R = []; ons.L = []; let t = rr() * 0.3, n = 0;
    while (t < 90) { if (rr() < 0.82) { (twoHands && n % 2 ? ons.L : ons.R).push(t); n++; if (twoHands && rr() < 0.12) (n % 2 ? ons.L : ons.R).push(t + 0.01); } t += [0.3, 0.3, 0.45, 0.15, 0.3][Math.floor(rr() * 5)]; }
    ons.R.sort((a, b) => a - b); ons.L.sort((a, b) => a - b); };
  const lastOn = (arr, t) => { let lo = 0, hi = arr.length - 1, i = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (arr[m] <= t) { i = m; lo = m + 1; } else hi = m - 1; } return i; };
  const strIdx = (i, n) => { const x = Math.sin(i * 12.9898 + (opts.seed || 0) * 4.1) * 43758.5453; return Math.floor((x - Math.floor(x)) * n); };
  // returns { k: string coordinate 0..n-1 (blended toward the next note), f: flick 0..1 }
  const pluckState = (arr, t, n) => {
    const i = lastOn(arr, t); const dt = i < 0 ? 9 : t - arr[i]; const next = arr[i + 1];
    const f = dt < 0.06 ? dt / 0.06 : Math.exp(-(dt - 0.06) / 0.2);
    let k = i < 0 ? n / 2 : strIdx(i, n); if (next !== undefined) { const kn = strIdx(i + 1, n); k = lerp(k, kn, smooth(next - 0.14, next - 0.02, t)); }
    return { k, f };
  };
  const strings = (pairs) => { const pos = []; for (const [a, b] of pairs) pos.push(a.x, a.y, a.z, b.x, b.y, b.z);
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); return new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0xd8c8a0 })); };
  if (opts.prop === 'harp') { // sound-box rising from the chest, slanting forward; horizontal arm at the bottom; strings vertical
    instr = new THREE.Group(); const B0 = new V3(0.03, 0.98, 0.14), T0 = new V3(0.03, 1.86, 0.62); const dl = T0.clone().sub(B0); const len = dl.length();
    const sbx = new THREE.Mesh(new THREE.BoxGeometry(0.1, len, 0.13), wood); sbx.position.copy(B0).addScaledVector(dl, 0.5); sbx.quaternion.setFromUnitVectors(new V3(0, 1, 0), dl.clone().normalize()); instr.add(sbx);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.12, 8), gold); cap.position.copy(T0).addScaledVector(dl, 0.06 / len); cap.quaternion.copy(sbx.quaternion); instr.add(cap);
    const armH = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.66, 7).rotateX(Math.PI / 2), wood); armH.position.set(0.03, 0.97, 0.45); instr.add(armH);
    const pr = []; for (let i = 0; i < 8; i++) { const z = 0.24 + i * 0.05; pr.push([new V3(0.03, 0.985, z), new V3(0.03, 0.98 + (z - 0.14) * dl.y / dl.z - 0.04, z)]); }
    instr.add(strings(pr));
    for (let i = 0; i < 4; i++) { const ts = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.014, 0.16, 5), std(0x8e2a20, 0.8)); ts.position.set(0.03 + (i - 1.5) * 0.012, 0.88, 0.76 - i * 0.012); instr.add(ts); }
    g.add(instr);
    synth(true); instr.userData.twoHands = true;
    instr.userData.hands = (t) => { // right hand plucks from the -x side of the string plane, left hand from the +x side
      const R = pluckState(ons.R, t, 6), Lh = pluckState(ons.L, t, 6);
      return { R: new V3(0.03 - 0.035 - 0.12 * R.f, 1.16 + 0.025 * R.k - 0.05 * R.f, 0.24 + 0.05 * R.k + 0.03 * R.f),
        L: new V3(0.03 + 0.035 + 0.12 * Lh.f, 1.22 + 0.025 * Lh.k - 0.05 * Lh.f, 0.26 + 0.045 * Lh.k + 0.03 * Lh.f) }; };
  }
  if (opts.prop === 'lyre') { // box resonator at the chest, two diverging arms and a yoke, held tilted outward
    instr = new THREE.Group(); const box = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.17, 0.07), wood); box.position.y = 0.085; instr.add(box);
    const armsL = []; for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.018, 0.46, 6), wood); a.position.set(s * 0.16, 0.38, 0); a.rotation.z = -s * 0.18; instr.add(a); armsL.push(a); }
    const yoke = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.5, 6).rotateZ(Math.PI / 2), wood); yoke.position.set(0, 0.6, 0); instr.add(yoke);
    const pr = []; for (let i = 0; i < 6; i++) { const x = -0.1 + i * 0.04; pr.push([new V3(x, 0.17, 0.03), new V3(x * 1.35, 0.59, 0.0)]); } instr.add(strings(pr));
    instr.position.set(0.1, 1.0, 0.3); instr.rotation.set(-0.35, 0, 0.42); g.add(instr);
    synth(false); instr.userData.twoHands = false;
    instr.userData.hands = (t) => { instr.updateMatrix(); const R = pluckState(ons.R, t, 6); const xs = -0.1 + 0.04 * R.k;
      return { L: new V3(0.2, 0.42 + 0.01 * R.f, -0.02).applyMatrix4(instr.matrix), R: new V3(xs * 1.15 + 0.06 * R.f, 0.33 - 0.05 * R.f, 0.05 + 0.13 * R.f).applyMatrix4(instr.matrix) }; };
  }
  let whisk = null;
  if (opts.prop === 'whisk') { // fly-whisk held up over the shoulder (attendants behind the king on Assyrian reliefs)
    // gold-capped handle rising from the fist; a tuft of white horsehair strands drooping from its top
    whisk = new THREE.Group(); const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.013, 0.36, 6).translate(0, 0.12, 0), gold); whisk.add(stick);
    const hairM = std(0xe8e0cc, 0.95); const wr = mulberry32(5); whisk.userData.strands = [];
    for (let k = 0; k < 16; k++) { const a = k / 16 * Math.PI * 2 + 0.2 * wr(); const st = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.001, 0.32, 3).translate(0, -0.16, 0), hairM);
      st.position.set(0, 0.3, 0); whisk.add(st); whisk.userData.strands.push({ st, a, k: wr() * 6.3 }); }
    whisk.position.set(0, -ARM_B, 0); aR.el.add(whisk);
    hold.R = new V3(-0.2, 1.3, 0.24);
  }
  let flower = null;
  if (opts.prop === 'flower') { // lotus held up in the right hand (Ashurbanipal garden relief: the queen with a flower)
    // raised in front of the chest so it reads against the blue robe, not the pale veil: an open five-petal
    // corolla, cream with a faint pink edge (vertex colours), around a closed central bud; scaled up 1.6x
    flower = new THREE.Group(); const lot = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.7, side: THREE.DoubleSide });
    const cream = new THREE.Color(0xf4ecd8), pink = new THREE.Color(0xe8b8a8);
    const petalGeo = (rad, len) => { const pg = new THREE.SphereGeometry(rad, 8, 6); pg.scale(1, len / (2 * rad), 0.35); pg.translate(0, len / 2, 0);
      const pa = pg.attributes.position, col = []; for (let i = 0; i < pa.count; i++) { const c = cream.clone().lerp(pink, smooth(0.55, 1, pa.getY(i) / len)); col.push(c.r, c.g, c.b); }
      pg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return pg; };
    flower.add(new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.25, 4).translate(0, 0.08, 0), std(0x5a6a2a, 0.8)));
    const cal = new THREE.Mesh(new THREE.SphereGeometry(0.014, 8, 6), std(0x5a6a2a, 0.8)); cal.scale.y = 0.7; cal.position.y = 0.2; flower.add(cal);
    const pg = petalGeo(0.016, 0.07);
    for (let k = 0; k < 5; k++) { const a = k * Math.PI * 2 / 5; const pet = new THREE.Mesh(pg, lot); pet.position.set(0, 0.2, 0); pet.rotation.set(0.62, a, 0, 'YXZ'); flower.add(pet); } // petals splayed outward
    const bud = new THREE.Mesh(petalGeo(0.013, 0.055), lot); bud.position.y = 0.2; flower.add(bud);
    flower.scale.setScalar(1.6); flower.position.set(0, -ARM_B, 0); aR.el.add(flower);
    hold.R = new V3(-0.1, 0.98, 0.3); // blossom (0.3 m up the stem) sits at the upper chest (~1.27 m), not at the chin
  }
  let bowl = null;
  if (opts.prop === 'bowl') { bowl = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 6, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std(0xb08a40, 0.35, { metalness: 0.7, side: THREE.DoubleSide })); bowl.position.set(0, 1.04, 0.3); g.add(bowl); }
  if (opts.prop === 'sceptre') { // long royal staff carried upright in the left hand (Nabonidus stele)
    const st = new THREE.Group(); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.02, 1.62, 7).translate(0, 0.81, 0), std(0x4a2a1a, 0.55)); st.add(sh);
    const k = new THREE.Mesh(new THREE.SphereGeometry(0.034, 10, 8), gold); k.position.y = 1.64; st.add(k);
    const f = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.02, 0.05, 8), gold); f.position.y = 0.02; st.add(f);
    st.position.set(0.24, 0.0, 0.26); g.add(st); hold.L = new V3(0.24, 1.12, 0.26); // gripped at chest height, forearm forward
  }
  g.scale.setScalar(scale);
  g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const rig = { g, body, upper, head, aL, aR, lL, lR, long, type, female, elite, prop, parasol, spear, shield, stride: long ? 0.7 : 1.1, seed: opts.seed || 0 };

  // diagnostics: lowest sole point of each foot relative to the root, and hand positions (world)
  rig.diag = () => {
    g.updateMatrixWorld(true); const out = { sole: [], hands: [] }; const base = g.position.y;
    for (const lg of [lL, lR]) { let m = 1e9; const f = lg.foot; f.geometry.computeBoundingBox(); const bb = f.geometry.boundingBox;
      for (const x of [bb.min.x, bb.max.x]) for (const z of [bb.min.z, bb.max.z]) { const v = new V3(x, bb.min.y, z); f.localToWorld(v); m = Math.min(m, v.y); }
      out.sole.push(+(m - base - (shod ? 0.014 * scale : 0)).toFixed(3)); }
    for (const a of [aL, aR]) { const v = new V3(); a.hand.getWorldPosition(v); out.hands.push(v.toArray().map((x) => +x.toFixed(3))); }
    return out;
  };
  /* ---------------- pose machinery ---------------- */
  const setArmRest = (a, fwd = 0.06, el = -0.18) => { a.sh.rotation.set(fwd, 0, a.side * (long ? 0.09 : 0.07)); a.el.rotation.set(el, 0, 0); };
  const legsStand = (spread = 0, hyDrop = 0, hz = 0, fzL = 0.02, fzR = -0.02) => {
    body.position.set(0, hyDrop, hz); const hy = 0.86 + hyDrop;
    solveLeg(lL, hy, hz, fzL, 0); solveLeg(lR, hy, hz, fzR, 0); rig.skirtFollow();
  };
  const base = () => { upper.rotation.set(0, 0, 0); head.rotation.set(0, 0, 0); setArmRest(aL); setArmRest(aR); };
  const toUpper = (pG) => { g.updateMatrixWorld(true); const w = pG.clone().applyMatrix4(g.matrixWorld); return upper.worldToLocal(w); };
  const worldToUpper = (pW) => { g.updateMatrixWorld(true); return upper.worldToLocal(pW.clone()); };
  const POLE_L = new V3(0.8, -0.5, -0.6), POLE_R = new V3(-0.8, -0.5, -0.6);
  // hand holds applied after every pose (props carried in the hands)
  const applyHolds = () => {
    if (hold.Lu) { upper.updateMatrixWorld(true); solveArm(aL, hold.Lu, new V3(1, 0.2, -0.3)); }
    if (hold.R) solveArm(aR, toUpper(hold.R), POLE_R);
    if (hold.L) solveArm(aL, toUpper(hold.L), POLE_L);
    if (parasol) { const u = parasol.userData; solveArm(aL, toUpper(u.hL), POLE_L); solveArm(aR, toUpper(u.hR), POLE_R); }
    if (whisk) { // keep the handle upright, leaning back over the shoulder, whatever the forearm does
      g.updateMatrixWorld(true); const qe = new THREE.Quaternion(); aR.el.getWorldQuaternion(qe); const qg = new THREE.Quaternion(); g.getWorldQuaternion(qg);
      const tt = rig.clock || 0; const fl = 0.25 * Math.sin(2 * Math.PI * 0.6 * tt); // slow side-to-side flick
      const dir = new V3(0.05 + 0.42 * Math.sin(fl), 0.9, -0.42 * Math.cos(fl)).normalize().applyQuaternion(qg).applyQuaternion(qe.invert()); whisk.quaternion.setFromUnitVectors(new V3(0, 1, 0), dir);
      for (const { st, a, k } of whisk.userData.strands) { const d = 0.4 + 0.12 * Math.sin(2 * Math.PI * 0.9 * tt + k) - 0.3 * fl * Math.sin(a); st.rotation.set(0.15 + d * Math.cos(a), 0, d * Math.sin(a)); }
    }
    if (flower) { g.updateMatrixWorld(true); const qe = new THREE.Quaternion(); aR.el.getWorldQuaternion(qe); const qg = new THREE.Quaternion(); g.getWorldQuaternion(qg);
      flower.quaternion.setFromUnitVectors(new V3(0, 1, 0), new V3(0.22, 1, 0.45).normalize().applyQuaternion(qg).applyQuaternion(qe.invert())); }
    if ((type === 'queen' || type === 'woman') && !hold.Lu && !hold.L) { // left forearm folded at the waist
      const sw = 0.02 * Math.sin((rig.clock || 0) * 1.3); solveArm(aL, toUpper(new V3(0.02, 1.02 + sw, 0.16)), POLE_L); }
    if (instr) { const h = instr.userData.hands(rig.clock || 0); solveArm(aL, toUpper(h.L), POLE_L); solveArm(aR, toUpper(h.R), POLE_R); }
    if (bowl) { solveArm(aL, toUpper(new V3(0.1, 1.04, 0.3)), POLE_L); solveArm(aR, toUpper(new V3(-0.1, 1.04, 0.3)), POLE_R); }
  };
  // short tunics swing forward with the thighs when crouching/stepping, so the thighs never poke through
  rig.skirtFollow = () => { skirtP.rotation.x = long ? 0 : 0.55 * Math.min(0, (lL.hip.rotation.x + lR.hip.rotation.x) / 2 + 0.05); };
  rig.applyHolds = applyHolds; rig.toUpper = toUpper; rig.worldToUpper = worldToUpper; rig.solveArm = solveArm; rig.POLE_L = POLE_L; rig.POLE_R = POLE_R;

  // standing at rest; attention = no head turning (guards)
  rig.stand = (t, { attention = type === 'guard', look = 1 } = {}) => {
    rig.clock = t;
    base(); legsStand(0, -0.004, 0, 0.03, -0.01);
    const sd = (opts.seed || 0) * 1.7; const b = Math.sin(t * 1.4 + sd);
    upper.rotation.x = 0.01 * b; aL.sh.rotation.x += 0.02 * b; aR.sh.rotation.x -= 0.02 * b;
    if (!attention) { head.rotation.y = Math.sin(t * 0.23 + sd) * 0.32 * look; head.rotation.x = Math.sin(t * 0.17 + sd) * 0.05; }
    applyHolds();
  };
  rig.idle = rig.stand;
  // walking: c = cycle position (1 cycle = 2 steps), D = distance per cycle; amt 0..1 blends from standing
  const DUTY = 0.6;
  rig.walkCycle = (c, D = rig.stride, amt = 1) => {
    base(); const A = 0.3 * D * amt; const lift = (long ? 0.045 : 0.07) * Math.min(1, amt * 1.5);
    const feet = [];
    for (const [lg, off] of [[lL, 0], [lR, 0.5]]) {
      const p = frac(c + off); let fz, fy = 0, pitch = 0, stance;
      if (p < DUTY) { const s = p / DUTY; fz = A * (1 - 2 * s); stance = true; pitch = 0; }
      else { const s = (p - DUTY) / (1 - DUTY); const e = s * s * (3 - 2 * s); fz = -A + 2 * A * e; fy = lift * Math.sin(Math.PI * s); pitch = 0.35 * Math.sin(Math.PI * s) * (s < 0.5 ? 1 : -0.6) * amt; stance = false; }
      feet.push({ lg, fz, fy, pitch, stance });
    }
    let hy = 0.855; for (const f of feet) if (f.stance) hy = Math.min(hy, ANKLE + Math.sqrt(0.784 * 0.784 - f.fz * f.fz));
    hy -= 0.008 * amt; body.position.set(0, hy - 0.86, 0);
    for (const f of feet) solveLeg(f.lg, hy, 0, f.fz, f.fy, f.pitch);
    rig.skirtFollow();
    const s = Math.sin(c * Math.PI * 2) * amt; const swing = (rig.elite || type === 'priest') ? (female ? 0.14 : 0.2) : (female ? 0.22 : 0.38);
    const elb = (rig.elite || type === 'priest') && !female ? -0.35 : -0.22;
    aL.sh.rotation.x = 0.05 - s * swing; aR.sh.rotation.x = 0.05 + s * swing; aL.el.rotation.x = elb - Math.max(0, s) * 0.15; aR.el.rotation.x = elb - Math.max(0, -s) * 0.15;
    upper.rotation.y = s * 0.05; upper.rotation.x = 0.03 * amt; skirt.rotation.y = -s * 0.03;
    applyHolds();
  };
  rig.walk = (phase, amt = 1) => rig.walkCycle(phase / (Math.PI * 2), rig.stride, amt);
  // simple rope pull (k 0..1) kept for compatibility
  rig.pull = (k) => { base(); legsStand(0, -0.06 * k, -0.04 * k, 0.12, -0.1); upper.rotation.x = 0.3 * k; aL.sh.rotation.x = -2.6 + k * 1.6; aR.sh.rotation.x = -2.5 + k * 1.6; aL.el.rotation.x = aR.el.rotation.x = -0.3; };
  // gardening at a raised bed in front (bed surface ~0.55 m above the feet, ~0.6 m ahead)
  const act = opts.activity || (opts.prop === 'hoe' ? 'hoe' : 'weed');
  const fq = 0.85 + ((opts.seed || 0) * 0.37 % 1) * 0.3;
  rig.tend = (t) => {
    base(); const ph = t * 2.0 * fq + (opts.seed || 0);
    if (act === 'hoe') {
      const s = 0.5 + 0.5 * Math.sin(ph); const chop = Math.pow(s, 2.2);
      legsStand(0, -0.07, -0.07, 0.16, -0.14); upper.rotation.x = 0.42 + 0.1 * chop;
      // hoe in g-local: grip end G, blade end B (B lifted on the back-swing)
      const B = new V3(0.02, 0.62 + 0.35 * (1 - chop), 0.82 - 0.15 * (1 - chop)), G = new V3(0.0, 1.0 + 0.12 * (1 - chop), 0.3);
      const dir = B.clone().sub(G); const len = dir.length(); dir.normalize();
      const Gu = toUpper(G), Bu = toUpper(B); const du = Bu.clone().sub(Gu).normalize();
      prop.position.copy(Gu).addScaledVector(du, -0.1); prop.quaternion.setFromUnitVectors(new V3(0, 1, 0), du); prop.scale.set(1, (len + 0.1) / 1.0, 1);
      prop.children[1].scale.set(1, 1 / prop.scale.y, 1);
      solveArm(aR, Gu.clone().addScaledVector(du, 0.0), POLE_R); solveArm(aL, Gu.clone().addScaledVector(du, 0.3), POLE_L);
    } else if (act === 'prune') {
      const s = Math.sin(ph * 0.7); legsStand(0, -0.02, -0.02, 0.1, -0.06); upper.rotation.x = 0.12;
      head.rotation.x = 0.28; // cutting back the outer shoots of the shrub on the bed in front (crown ~1.45 m)
      solveArm(aR, toUpper(new V3(-0.06 + 0.05 * s, 1.32 + 0.06 * Math.sin(ph * 1.3), 0.6)), POLE_R);
      solveArm(aL, toUpper(new V3(0.14, 1.28 + 0.04 * s, 0.56)), POLE_L);
    } else { // weeding / working the soil by hand at the bed edge
      const s = Math.sin(ph); legsStand(0, -0.12, -0.1, 0.18, -0.12); upper.rotation.x = 0.62 + 0.05 * s; head.rotation.x = 0.15;
      solveArm(aR, toUpper(new V3(-0.12, 0.66 + 0.06 * Math.max(0, s), 0.62 + 0.04 * s)), POLE_R);
      solveArm(aL, toUpper(new V3(0.15, 0.67 + 0.05 * Math.max(0, -s), 0.58)), POLE_L);
    }
  };
  rig.gesture = (t, w = 1, look = 0) => { rig.stand(t, { look: 1 - w }); head.rotation.y = lerp(head.rotation.y, look, w);
    solveArm(aR, toUpper(new V3(-0.32 + 0.04 * Math.sin(t * 1.1), 1.35 + 0.1 * w + Math.sin(t * 0.7) * 0.05, 0.42 + 0.06 * w)), POLE_R, w); };
  // both hands on an oar/pole mesh (cylinder along its local y, length = geometry height): each hand grips the
  // shaft point nearest its shoulder, kept 0.3 m apart. Call after posing the oar each frame.
  rig.holdOar = (oar, w = 1) => {
    oar.updateMatrixWorld(true); g.updateMatrixWorld(true); const len = oar.geometry.parameters?.height ?? 2;
    const a0 = new V3(0, -len / 2, 0).applyMatrix4(oar.matrixWorld), a1 = new V3(0, len / 2, 0).applyMatrix4(oar.matrixWorld); const ax = a1.clone().sub(a0); const L2 = ax.lengthSq();
    const ks = [aR, aL].map((a) => { const sp = new V3(); a.sh.getWorldPosition(sp); return clamp(sp.sub(a0).dot(ax) / L2, 0.05, 0.95); });
    const mid = (ks[0] + ks[1]) / 2, half = Math.max(Math.abs(ks[0] - ks[1]) / 2, 0.15 / Math.sqrt(L2)); const sgn = ks[0] >= ks[1] ? 1 : -1;
    solveArm(aR, worldToUpper(a0.clone().addScaledVector(ax, mid + sgn * half)), POLE_R, w); solveArm(aL, worldToUpper(a0.clone().addScaledVector(ax, mid - sgn * half)), POLE_L, w);
  };
  // score onsets for this player's instrument; the harp alternates hands (two onsets within 40 ms = both hands)
  rig.setCues = (times) => { if (!instr || !times || !times.length) return; const ts = [...times].sort((a, b) => a - b); ons.R = []; ons.L = [];
    if (!instr.userData.twoHands) { ons.R = ts; return; } let h = 0; for (const t of ts) { h ^= 1; (h ? ons.R : ons.L).push(t); } };
  rig.play = (t) => { rig.clock = t; rig.stand(t, { look: 0.25 }); head.rotation.x = 0.12; };
  if (prop && opts.prop === 'hoe') prop.visible = true;
  return rig;
}

// Parasol: pole from bottom B to canopy centre C (both in the bearer's root space); hands on the pole.
function rigParasol(par, B, C) {
  const u = par.userData; const d = C.clone().sub(B); const L = d.length(); const dn = d.clone().normalize();
  u.pole.position.copy(B); u.pole.quaternion.setFromUnitVectors(new V3(0, 1, 0), dn); u.pole.scale.set(1, L + 0.05, 1);
  u.top.position.copy(C); // canopy stays level; flap hangs at the rear rim
  u.hL = B.clone().addScaledVector(dn, 0.44 * L); u.hR = B.clone().addScaledVector(dn, 0.28 * L);
}

/* ------------------------------------------------------------------ contact shadow */
// Soft dark radial decal on the ground under a figure (child of rig.g, so it follows the walk), for figures lit
// from behind the camera whose cast shadow falls out of view. Horizontal, 1 cm above the ground, no depth write.
let contactMat = null;
export function addContactShadow(rig, radius = 0.36, opacity = 0.6) {
  if (!contactMat) {
    // gradient dense out past the robe hem, soft outer edge
    const tex = canvasTex('contact', 64, 64, (ctx, S) => { const gr = ctx.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
      gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(0.6, 'rgba(0,0,0,0.95)'); gr.addColorStop(0.75, 'rgba(0,0,0,0.5)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); ctx.clearRect(0, 0, S, S); ctx.fillStyle = gr; ctx.fillRect(0, 0, S, S); });
    tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
    contactMat = new THREE.MeshBasicMaterial({ map: tex, color: 0x000000, transparent: true, opacity, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  }
  const sc = rig.g.scale.x || 1;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2 * radius / sc, 2 * radius / sc).rotateX(-Math.PI / 2), contactMat);
  m.position.y = 0.01 / sc; m.castShadow = m.receiveShadow = false; m.renderOrder = 1; m.name = 'contact-shadow'; rig.g.add(m); return m;
}

/* ------------------------------------------------------------------ walking along paths */
// walker(rig, path, speed, t0, loop, opts) -> fn(t)
//   opts.start: time the walk starts (rig stands before), opts.ease: ease-in seconds (smoothstep speed ramp)
//   opts.stopEase: seconds of deceleration into the end of the path (start mode)
//   opts.phaseOff: per-walker step phase offset (cycles); opts.pingpong + opts.dwell: walk back and forth, pausing to turn
//   Leg phase is driven by distance travelled, so feet never slide; feet stay on the path's y.
export function walker(rig, path, speed, t0 = 0, loop = true, o = {}) {
  const pts = path.map((p) => new V3(...p)); const segs = []; let total = 0;
  for (let i = 0; i < pts.length - 1; i++) { const l = pts[i].distanceTo(pts[i + 1]); segs.push(l); total += l; }
  const D = o.stride ?? rig.stride; const off = o.phaseOff ?? 0; const dwell = o.dwell ?? 1.4;
  const at = (d) => { let i = 0; while (i < segs.length - 1 && d > segs[i]) { d -= segs[i]; i++; } const a = pts[i], b = pts[i + 1]; return { p: a.clone().lerp(b, clamp(d / segs[i], 0, 1)), yaw: Math.atan2(b.x - a.x, b.z - a.z) }; };
  return (t) => {
    let pos, yaw, cum, amt = 1;
    if (o.pingpong) {
      const legT = total / speed, half = legT + dwell; const tt = Math.max(0, t + t0); const n = Math.floor(tt / half); const r = tt - n * half;
      const fwd = n % 2 === 0; const dl = Math.min(total, r * speed); const d = fwd ? dl : total - dl;
      const q = at(d); pos = q.p; yaw = q.yaw + (fwd ? 0 : Math.PI); cum = n * total + dl;
      if (r > legT) { const k = smooth(0, 1, (r - legT) / dwell); yaw += Math.PI * k; amt = 0; }
      else amt = smooth(0, 0.6, r) * (1 - smooth(legT - 0.5, legT, r)) * 0.999 + 0.001;
    } else if (o.start !== undefined) {
      const E = o.ease ?? 1.2; const tau = Math.max(0, t - o.start); let d;
      if (tau < E) { const u = tau / E; d = speed * E * (u * u * u - u * u * u * u / 2); amt = u * u * (3 - 2 * u); } else d = speed * (tau - E / 2);
      if (o.stopEase) { // decelerate to a halt at the end of the path over stopEase seconds
        const Eo = o.stopEase, d0 = total - speed * Eo / 2;
        if (d > d0) { const x = clamp((d - d0) / (speed * Eo), 0, 1); d = d0 + speed * Eo * (x - x * x / 2); amt *= 1 - smooth(0.55, 1, x); if (x >= 1) amt = 0; }
      }
      d = Math.min(d, total); if (d >= total) amt = 0; const q = at(d); pos = q.p; yaw = q.yaw; cum = d;
    } else {
      let d = (t + t0) * speed; cum = d; d = loop ? ((d % total) + total) % total : Math.min(d, total); const q = at(d); pos = q.p; yaw = q.yaw;
    }
    rig.g.position.copy(pos); rig.g.rotation.y = yaw; rig.clock = t;
    if (amt < 0.002) rig.stand(t, { look: 0.4 }); else rig.walkCycle(cum / D + off, D, amt);
    return { pos, yaw, amt };
  };
}

/* ------------------------------------------------------------------ shaduf (counterpoise water-lifting sweep) */
// lower, upper: water surface points of the two basins (V3). platformY: top of the platform the posts stand on.
// opts.river: the lower 'basin' is the river below the quay (opts.quayX: river face of the quay coping, x).
// Returns { grp, update(t), P, stand, tipDip, ... }.
// Timing: period = 6.5 + r()*1.5, off = r()*period with r = mulberry32(seed) (the audio track depends on it).
export function makeShaduf(lower, upper, platformY, seed, opts = {}) {
  const grp = new THREE.Group(); const wood = std(0x6b4a2e, 0.9); const r = mulberry32(seed);
  const river = !!opts.river; const westX = upper.x - 2.3; // west edge of the upper platform
  // River: the operator stands at the edge of the quay coping; the bucket dips in open water 0.3 m off the
  // quay face, the frame stands on the coping and the beam pours into basin 1. Stair: the operator stands on a
  // mud-brick step built against the tank rim (STEP_H above the lower platform), beside the rope, so it stays in
  // his reach through the whole lift. D and U share z, so the pivot lies due north of their midpoint.
  const qx = opts.quayX ?? (westX - 0.3); const lowPlat = lower.y - 0.45; const STEP_H = opts.geo?.h ?? 2.1;
  // dip point D (bucket centre in the lower water) and pour point U (over the upper tank)
  const G = { dx: 1.55, ux: -1.4, sx: 0.45, sz: -1.2, ...(opts.geo || {}) };
  const D = river ? new V3(qx - 3.3, lower.y - 0.05, lower.z - 0.6) : new V3(lower.x + G.dx, lower.y - 0.05, lower.z - 0.72);
  const U = river ? new V3(upper.x - 1.0, upper.y + 0.4, lower.z - 0.6) : new V3(upper.x + G.ux, upper.y + 0.4, lower.z - 0.72);
  const stand = river ? new V3(qx - 2.9, platformY, D.z + 0.3) : new V3(D.x + G.sx, lowPlat + STEP_H, lower.z + G.sz);
  const La = river ? 4.2 : 4.0, Ls = 1.7;
  // tip height at the dip (rope length follows); the pivot sits midway between the dip and pour tip heights so
  // the beam rocks about the horizontal (+-0.4 rad) and the rope barely drifts while lifting
  const tipA = river ? stand.y + 1.5 : stand.y + 1.0; const ropeL = tipA - 0.1 - D.y;
  const tipB = U.y + 0.1 + ropeL; const hv = (tipB - tipA) / 2; const dh = Math.sqrt(La * La - hv * hv);
  const M = D.clone().add(U).multiplyScalar(0.5); const c = Math.hypot(U.x - D.x, U.z - D.z) / 2; const o = Math.sqrt(Math.max(0, dh * dh - c * c));
  const P = new V3(M.x, tipA + hv, M.z - o); // on the perpendicular bisector of D-U, north of the tanks
  const cfg = (T) => { const dx = T.x - P.x, dz = T.z - P.z; const dh = Math.hypot(dx, dz); const above = T.y + 0.1 + ropeL > P.y;
    const pitch = (above ? 1 : -1) * Math.acos(clamp(dh / La, 0, 1)); const ty = P.y + La * Math.sin(pitch); return { yaw: Math.atan2(-dz, dx), pitch, rope: ty - T.y - 0.1 }; };
  const A = cfg(D), B = cfg(U);
  // frame: two posts across the mean beam direction, crossbar on top, swivel block
  const my = (A.yaw + B.yaw) / 2; const perp = new V3(Math.sin(my), 0, Math.cos(my));
  for (const s of [-1, 1]) { const px = P.x + perp.x * s * 0.36; const gy0 = !river && px < westX ? lowPlat : platformY; const h = P.y - 0.12 - gy0; const post = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.12, h, 7), wood); post.position.set(px, gy0 + h / 2, P.z + perp.z * s * 0.36); post.castShadow = true; grp.add(post);
    const fork = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.12, 0.2), wood); fork.position.set(post.position.x, P.y - 0.14, post.position.z); grp.add(fork); }
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.95, 7), wood); bar.quaternion.setFromUnitVectors(new V3(0, 1, 0), perp); bar.position.set(P.x, P.y - 0.08, P.z); bar.castShadow = true; grp.add(bar);
  if (!river) { // mud-brick step for the operator built against the tank rim, two treads down to the platform
    // (the top tread runs over the rim to the tank lining; the bucket dips just west of it)
    const mud = new THREE.MeshStandardMaterial({ map: mudTex(), roughness: 0.97 }); const x1 = lower.x + 2.3;
    // treads run 0.8 m west of the operator; on the north side (facing the s3 camera) every riser is halved by a
    // half-height block, so the flight rises in even 1/6 steps and reads as a stair, not a pedestal
    const flight = [[-2.8, -2.59, 1], [-2.59, -2.38, 2], [-2.38, -2.17, 3], [-2.17, -1.96, 4], [-1.96, -1.75, 5]].map(([a, b, k]) => [a, b, STEP_H * k / 6]);
    for (const [z0, z1, hh] of [...flight, [-1.75, -0.92, STEP_H]]) {
      const x0 = stand.x - (z1 > -1.0 ? 0.45 : 0.8);
      const st = new THREE.Mesh(boxUV(new THREE.BoxGeometry(x1 - x0, hh, z1 - z0), x1 - x0, hh, z1 - z0, 0.5), mud); st.position.set((x0 + x1) / 2, lowPlat + hh / 2, lower.z + (z0 + z1) / 2); st.castShadow = st.receiveShadow = true; grp.add(st);
    }
  }
  const yawG = new THREE.Group(); yawG.position.copy(P); grp.add(yawG); const pitchG = new THREE.Group(); yawG.add(pitchG);
  const swivel = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.1, 0.16), wood); swivel.position.y = -0.02; yawG.add(swivel);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.075, La + Ls, 8).rotateZ(Math.PI / 2).translate((La - Ls) / 2, 0.03, 0), wood); pole.castShadow = true; pitchG.add(pole);
  const cw = new THREE.Mesh(new THREE.SphereGeometry(0.34, 12, 9), std(0x7d6448, 1)); cw.scale.set(1, 0.85, 0.95); cw.position.set(-Ls, -0.08, 0); cw.castShadow = true; pitchG.add(cw); // clay counterweight
  const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 4).translate(0, -0.5, 0), std(0x8a7a5a)); rope.castShadow = true; grp.add(rope);
  const bucket = new THREE.Group(); const bk = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.12, 0.3, 12, 1, true), std(0x4a3626, 0.7, { side: THREE.DoubleSide })); bucket.add(bk);
  const bb = new THREE.Mesh(new THREE.CircleGeometry(0.12, 12).rotateX(Math.PI / 2).translate(0, -0.15, 0), std(0x3a2a1e, 0.7, { side: THREE.DoubleSide })); bucket.add(bb);
  const bail = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.008, 4, 12, Math.PI), std(0x5a4430)); bail.position.y = 0.15; bucket.add(bail);
  bucket.traverse((o) => { if (o.isMesh) o.castShadow = true; }); grp.add(bucket);
  const spill = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.12, 1, 8, 1, true).translate(0, -0.5, 0), new THREE.MeshStandardMaterial({ color: 0xa9b8b0, transparent: true, opacity: 0.55, roughness: 0.1 })); grp.add(spill);
  const period = 6.5 + r() * 1.5, off = r() * period;
  const eu = new THREE.Euler(), ey = new THREE.Euler();
  const update = (t) => {
    const u = ((t + off) % period) / period; // 0..1 cycle
    // dip (0-.15) lift (.15-.45) swing (.45-.6) pour (.6-.72) return (.72-1)
    const lift = smooth(0.12, 0.45, u) * (1 - smooth(0.75, 0.98, u));
    const swing = smooth(0.4, 0.6, u) * (1 - smooth(0.72, 0.9, u));
    const yaw = A.yaw + (B.yaw - A.yaw) * swing; const pitch = A.pitch + (B.pitch - A.pitch) * lift;
    yawG.rotation.y = yaw; pitchG.rotation.z = pitch;
    const tip = new V3(La, 0, 0).applyEuler(eu.set(0, 0, pitch)).applyEuler(ey.set(0, yaw, 0)).add(P);
    const rl = A.rope + (B.rope - A.rope) * lift; rope.position.copy(tip); rope.scale.y = rl;
    const tilt = smooth(0.6, 0.66, u) * (1 - smooth(0.7, 0.75, u));
    bucket.position.copy(tip).add(new V3(0, -rl - 0.1, 0)); bucket.rotation.set(0, yaw, tilt * 1.6);
    spill.visible = tilt > 0.3; spill.position.copy(bucket.position).add(new V3(Math.cos(yaw) * 0.12, 0, -Math.sin(yaw) * 0.12)); spill.scale.y = Math.max(0.01, bucket.position.y - upper.y);
    return { k: lift, swing, u, tip, rope: rl, bucket: bucket.position };
  };
  const tipDip = new V3(D.x, D.y + 0.1 + ropeL, D.z);
  return { grp, update, P, stand, tipDip, period, off, river, info: { A, B, D, U, ropeL, La } };
}

// Shaduf operator: faces the rope and keeps both hands on it whenever it hangs within reach: hauls it down
// hand over hand on the return, holds it through the dip and guides it up as the counterweight lifts; while the
// beam swings the bucket over the upper tank he steadies and tips the bucket by its rim if it is within reach.
// Reach comes from turning, a forward step of the leading foot, a hip shift, a crouch for low grips and a
// forward lean solved so the arms just reach. Pure function of t.
export function operateShaduf(rig, sh) {
  const S = sh.stand; rig.g.position.copy(S);
  const yaw0 = Math.atan2(sh.tipDip.x - S.x, sh.tipDip.z - S.z);
  const ARM = ARM_A + ARM_B - 0.02;
  const reach = (along, lat, rel, hz, hy, lam) => Math.hypot(along - hz - 0.41 * Math.sin(lam), rel - (hy + 0.09 + 0.41 * Math.cos(lam)), 0.17 + lat);
  // body solve toward a target point (world): returns the pose and the remaining reach deficit
  const solve = (T) => {
    const dx = T.x - S.x, dz = T.z - S.z; const hd = Math.hypot(dx, dz); const rel = T.y - S.y;
    const yawT = Math.atan2(dx, dz); const dyaw = clamp(Math.atan2(Math.sin(yawT - yaw0), Math.cos(yawT - yaw0)), -1.0, 1.0);
    const yaw = yaw0 + dyaw; const along = hd * Math.cos(yawT - yaw), lat = Math.abs(hd * Math.sin(yawT - yaw));
    const crouch = clamp((1.12 - rel) * 0.4, 0, 0.17); const hy = 0.86 - crouch;
    const hz = clamp((along - 0.35) * 0.45, -0.03, 0.13); const step = clamp(along - 0.25, 0.1, sh.river ? 0.05 : 0.22); // river: toes stay on the quay coping
    const dAt = (l) => reach(along, lat, rel, hz, hy, l);
    let lam = 0;
    if (dAt(0) > ARM) { const top = rel > 1.45 ? 0.2 : 0.7; let a = 0, b = top; if (dAt(b) > ARM) lam = b; else { for (let i = 0; i < 18; i++) { const m = (a + b) / 2; if (dAt(m) > ARM) a = m; else b = m; } lam = b; } }
    return { yaw, hy, hz, step, lam, def: dAt(lam) - ARM };
  };
  return (t) => {
    const s = sh.update(t); const tip = s.tip, u = s.u, bk = s.bucket;
    // candidate 1: the rope, as near chest height as it allows
    const lo = bk.y + 0.32, hi = tip.y - 0.12; const gy = hi < lo ? hi : clamp(S.y + 1.22, lo, hi);
    const rope = new V3(tip.x, gy, tip.z); const A = solve(rope);
    // candidate 2: the near rim of the bucket
    const toS = new V3(S.x - bk.x, 0, S.z - bk.z); const dS = toS.length(); toS.multiplyScalar(1 / Math.max(1e-6, dS));
    const rim = bk.clone().addScaledVector(toS, 0.15).add(new V3(0, 0.1, 0)); const B = solve(rim);
    const useRim = B.def < A.def - 0.05 && A.def > 0.02; const C = useRim ? B : A; const grip = useRim ? rim : rope;
    const w = 1 - smooth(0.0, 0.16, C.def); const lean = C.lam * w + 0.04;
    rig.stand(t, { attention: true });
    rig.g.position.copy(S); let yaw = lerp(yaw0, C.yaw, Math.max(w, 0.6));
    // out of reach (swing and pour): turn body and head to watch the bucket empty
    const yB = Math.atan2(bk.x - S.x, bk.z - S.z); const dB = Math.atan2(Math.sin(yB - yaw), Math.cos(yB - yaw)); const kB = 0.7 * (1 - smooth(0.0, 0.6, w));
    yaw += dB * kB; rig.g.rotation.y = yaw;
    const hzW = C.hz * w - 0.03 * (1 - w), hyW = lerp(0.86, C.hy, w);
    rig.body.position.set(0, hyW - 0.86, hzW); solveLegPair(rig, hyW, hzW, lerp(0.1, C.step, w), -0.14);
    rig.upper.rotation.set(lean, 0, 0);
    // look at the hands, or follow the bucket up and over when it is out of reach
    const lookUp = Math.atan2(bk.y + 0.3 - (S.y + 1.55), Math.max(0.4, Math.hypot(bk.x - S.x, bk.z - S.z)));
    rig.head.rotation.set(lerp(-clamp(lookUp, -0.3, 0.6), 0.25, w) - lean * 0.6 * w, clamp(dB * (1 - kB), -0.9, 0.9) * (1 - smooth(0.0, 0.6, w)), 0);
    // hands: hand over hand on the rope while hauling it down on the return; either side of the rim on the bucket
    let gR, gL;
    if (useRim) { const side = new V3(-toS.z, 0, toS.x).multiplyScalar(0.11); gR = grip.clone().add(side); gL = grip.clone().sub(side); }
    else { const hh = (u > 0.74 || u < 0.08) ? Math.sin(((u + 0.26) % 1) * 55) * 0.07 : 0; gR = grip.clone().add(new V3(0, hh - 0.04, 0)); gL = grip.clone().add(new V3(0, 0.09 - hh, 0)); }
    // between grips (swing and pour, grip out of reach) the hands wait at chest height in front of the body, ready
    // to catch the returning rope: IK to explicit ready points, then blend toward the grip as it comes into reach
    // (a plain FK ready pose was dragged back down by the grip solve toward the low, out-of-reach bucket)
    const ready = (sx) => rig.worldToUpper(rig.g.localToWorld(new V3(sx, 1.18, 0.3)));
    solveArm(rig.aR, ready(-0.14), rig.POLE_R, 1); solveArm(rig.aL, ready(0.14), rig.POLE_L, 1);
    const wArm = smooth(0.15, 0.45, w);
    solveArm(rig.aR, rig.worldToUpper(gR), new V3(-1, -0.4, -0.2), wArm); solveArm(rig.aL, rig.worldToUpper(gL), new V3(1, -0.4, -0.2), wArm);
    return { s, w, rim: useRim };
  };
}
function solveLegPair(rig, hy, hz, fzL, fzR) { solveLeg(rig.lL, hy, hz, fzL, 0); solveLeg(rig.lR, hy, hz, fzR, 0); rig.skirtFollow(); }
