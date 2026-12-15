// People, shadufs, birds, boats and a donkey. All animated as pure functions of time t (seconds).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mulberry32 } from './rng.js';
import * as T from './textures.js';
import * as L from './layout.js';

const V3 = THREE.Vector3;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const std = (c, r = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...extra });

/* ===================== Human figures (Neo-Babylonian costume) =====================
 * long: ankle-length fringed robe (king, courtier, priest, woman); short: knee tunic (gardener, labourer)
 * Men bearded with shoulder-length hair; women veiled/shawled. Heights ~1.65 m (men), 1.55 m (women).
 */
const SKIN = [0x8d5a3b, 0x7a4b30, 0x9a6744, 0x6e4329];
// lathe profiles listed bottom -> top
function robeProfile(hem, flare) { // full garment from hem to neck
  const P = [[0.15 + flare, hem], [0.14 + flare * 0.7, hem + 0.12], [0.155, 0.75], [0.15, 1.0], [0.165, 1.18], [0.2, 1.33], [0.19, 1.39], [0.12, 1.44], [0.055, 1.47]];
  return P.map(([r, y]) => new THREE.Vector2(r, y));
}
function kiltProfile() { return [[0.2, 0.52], [0.185, 0.6], [0.16, 0.85], [0.155, 1.02], [0.15, 1.04]].map(([r, y]) => new THREE.Vector2(r, y)); }
function torsoProfile() { return [[0.15, 1.0], [0.16, 1.15], [0.2, 1.32], [0.19, 1.39], [0.12, 1.44], [0.055, 1.47]].map(([r, y]) => new THREE.Vector2(r, y)); }
export function makePerson(opts = {}) {
  const r = mulberry32(opts.seed ?? 1);
  const type = opts.type || 'gardener';
  const female = type === 'woman' || type === 'queen';
  const long = !['gardener', 'labourer'].includes(type);
  const scale = (opts.scale ?? 1) * (female ? 0.94 : 1);
  const robeCol = opts.robe ?? 0xcdbb98; const trimCol = opts.trim ?? 0x8c2f22;
  const skin = std(SKIN[Math.floor(r() * SKIN.length)], 0.7);
  const hair = std(0x1a120c, 0.6);
  const robeTex = T.clothTexture('#' + new THREE.Color(robeCol).getHexString(), '#' + new THREE.Color(trimCol).getHexString(), {});
  robeTex.wrapS = THREE.RepeatWrapping; robeTex.repeat.set(3, 1);
  const robeMat = new THREE.MeshStandardMaterial({ map: robeTex, roughness: 0.9, side: THREE.DoubleSide });
  const g = new THREE.Group(); const body = new THREE.Group(); g.add(body);
  // robe / tunic (lathe)
  const robe = new THREE.Mesh(new THREE.LatheGeometry(long ? robeProfile(0.04, 0.09) : kiltProfile(), 16), robeMat);
  body.add(robe);
  if (!long) { const torso = new THREE.Mesh(new THREE.LatheGeometry(torsoProfile(), 14), type === 'gardener' ? robeMat : skin); body.add(torso); if (type === 'gardener') robe.geometry = new THREE.LatheGeometry(robeProfile(0.5, 0.05), 16); }
  // shawl wrapped diagonally with fringe (Neo-Babylonian fashion) for the long-robed
  if (long) { const sh = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.045, 6, 14), std(trimCol, 0.9)); sh.position.y = 1.18; sh.rotation.set(Math.PI / 2 + 0.5, 0.2, 0); sh.scale.set(1, 1.15, 1); body.add(sh); }
  // belt
  const belt = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.06, 12), std(trimCol)); belt.position.y = 1.0; body.add(belt);
  // neck + head
  const head = new THREE.Group(); head.position.y = 1.5; body.add(head);
  head.add(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.12, 8).translate(0, -0.04, 0), skin));
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.105, 14, 12), skin); skull.scale.set(0.9, 1.08, 1); skull.position.y = 0.1; head.add(skull);
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.05, 5), skin); nose.rotation.x = Math.PI / 2; nose.position.set(0, 0.09, 0.1); head.add(nose);
  // hair: shoulder-length, bunched at the nape
  const hr = new THREE.Mesh(new THREE.SphereGeometry(0.115, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.62), hair); hr.position.set(0, 0.12, -0.01); head.add(hr);
  const nape = new THREE.Mesh(new THREE.SphereGeometry(0.085, 10, 8), hair); nape.scale.set(1.3, 0.8, 0.8); nape.position.set(0, 0.0, -0.07); head.add(nape);
  if (!female) { // long squared beard
    const bd = new THREE.Mesh(new THREE.BoxGeometry(0.15, type === 'gardener' || type === 'labourer' ? 0.12 : 0.2, 0.08), hair); bd.position.set(0, -0.02 - (type === 'king' ? 0.04 : 0), 0.06); head.add(bd);
  }
  // headgear
  if (type === 'king') { const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.095, 0.11, 0.3, 14), std(0xe8e2d0, 0.8)); cap.position.y = 0.33; head.add(cap); const top = new THREE.Mesh(new THREE.SphereGeometry(0.095, 12, 6, 0, 6.3, 0, 1.6), std(0xe8e2d0)); top.position.y = 0.48; head.add(top); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.112, 0.112, 0.05, 14), std(0xc79a35, 0.35, { metalness: 0.8 })); band.position.y = 0.2; head.add(band); }
  else if (type === 'courtier' || type === 'priest') { const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.105, type === 'priest' ? 0.16 : 0.12, 12), std(type === 'priest' ? 0xeee8da : opts.capCol ?? 0x7a2a1c)); cap.position.y = 0.24; head.add(cap); }
  else if (female) { const veil = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.55, 14, 1, true), new THREE.MeshStandardMaterial({ color: opts.veil ?? 0xd8c7a0, roughness: 0.9, side: THREE.DoubleSide })); veil.position.set(0, -0.02, -0.02); head.add(veil); if (type === 'queen') { const di = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.015, 6, 16), std(0xd3a43a, 0.3, { metalness: 1 })); di.rotation.x = Math.PI / 2; di.position.y = 0.17; head.add(di); } }
  else if (type === 'gardener' || type === 'labourer') { const band = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.02, 5, 12), std(0xcfc2a2)); band.rotation.x = Math.PI / 2; band.position.y = 0.14; head.add(band); }
  // arms (shoulder pivots)
  const arm = (side) => {
    const sh = new THREE.Group(); sh.position.set(side * 0.21, 1.36, 0); body.add(sh);
    const upper = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.045, 0.3, 8).translate(0, -0.15, 0), long || type === 'gardener' ? robeMat : skin); sh.add(upper);
    const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
    el.add(new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.035, 0.27, 8).translate(0, -0.135, 0), skin));
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), skin); hand.position.y = -0.29; el.add(hand);
    return { sh, el };
  };
  const aL = arm(1), aR = arm(-1);
  // legs (visible below tunic; sandals)
  const leg = (side) => { const hp = new THREE.Group(); hp.position.set(side * 0.08, 0.86, 0); body.add(hp); const l = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.04, 0.84, 8).translate(0, -0.42, 0), skin); hp.add(l); const ft = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.05, 0.22), std(0x4a3420)); ft.position.set(0, -0.85, 0.05); hp.add(ft); return hp; };
  const lL = leg(1), lR = leg(-1);
  if (long) { lL.visible = lR.visible = true; lL.children[0].visible = lR.children[0].visible = false; }
  // props
  let prop = null;
  if (opts.prop === 'basket') { prop = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.14, 0.18, 12), std(0xa88a55)); prop.position.set(0, 1.78, 0); body.add(prop); }
  if (opts.prop === 'jar') { prop = new THREE.Mesh(new THREE.SphereGeometry(0.15, 10, 8), std(0xa86a42, 0.8)); prop.scale.set(1, 1.3, 1); aR.el.add(prop); prop.position.set(0, -0.42, 0.03); }
  if (opts.prop === 'spear') { prop = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 2.3, 5), std(0x6b4a2e)); prop.position.set(0, -0.2, 0.05); aR.el.add(prop); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.18, 6), std(0x9a8a70, 0.4, { metalness: 0.8 })); tip.position.y = 1.2; prop.add(tip); }
  if (opts.prop === 'parasol') { prop = new THREE.Group(); const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 2.6, 5), std(0x6b4a2e)); stick.position.y = 1.0; prop.add(stick); const canopy = new THREE.Mesh(new THREE.ConeGeometry(0.75, 0.35, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0xc9b37a, roughness: 0.8, side: THREE.DoubleSide })); canopy.position.y = 2.3; prop.add(canopy); const fr = new THREE.Mesh(new THREE.CylinderGeometry(0.76, 0.76, 0.12, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0x9c2a22, roughness: 0.8, side: THREE.DoubleSide })); fr.position.y = 2.1; prop.add(fr); prop.position.set(0, 0, 0.55); body.add(prop); }
  if (opts.prop === 'hoe') { prop = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1.3, 5), std(0x6b4a2e)); prop.position.set(0, -0.3, 0.1); prop.rotation.x = 1.2; aR.el.add(prop); }
  g.scale.setScalar(scale);
  g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const rig = { g, body, head, aL, aR, lL, lR, long, type };

  // pose functions
  rig.walk = (phase, amt = 1) => {
    const s = Math.sin(phase) * amt; aL.sh.rotation.x = s * 0.45; aR.sh.rotation.x = -s * 0.45; aL.el.rotation.x = -0.25; aR.el.rotation.x = -0.25;
    lL.rotation.x = -s * 0.5; lR.rotation.x = s * 0.5; body.position.y = Math.abs(Math.cos(phase)) * 0.03 * amt; robe.rotation.y = s * 0.04;
  };
  rig.idle = (t) => { const s = Math.sin(t * 0.9 + (opts.seed || 0)); aL.sh.rotation.x = 0.05 + s * 0.03; aR.sh.rotation.x = 0.05 - s * 0.03; aL.el.rotation.x = -0.15; aR.el.rotation.x = -0.15; head.rotation.y = Math.sin(t * 0.3 + (opts.seed || 0)) * 0.35; lL.rotation.x = lR.rotation.x = 0; body.rotation.x = 0; };
  rig.pull = (k) => { // k 0..1 : rope pulled down
    aL.sh.rotation.x = -2.6 + k * 1.6; aR.sh.rotation.x = -2.5 + k * 1.6; aL.el.rotation.x = -0.3; aR.el.rotation.x = -0.3; body.rotation.x = k * 0.25; lL.rotation.x = 0.2; lR.rotation.x = -0.2;
  };
  rig.tend = (t) => { // hoeing / tending plants
    const s = Math.sin(t * 2.2 + (opts.seed || 0)); body.rotation.x = 0.55 + s * 0.12; aL.sh.rotation.x = -1.0 + s * 0.4; aR.sh.rotation.x = -1.1 + s * 0.4; aL.el.rotation.x = -0.4; aR.el.rotation.x = -0.4; lL.rotation.x = 0.35; lR.rotation.x = -0.1;
  };
  rig.gesture = (t) => { rig.idle(t); aR.sh.rotation.x = -0.9 + Math.sin(t * 0.7) * 0.15; aR.sh.rotation.z = -0.2; aR.el.rotation.x = -0.6; };
  return rig;
}

// Moves a rig along a closed/open path of points at speed m/s, as a pure function of t
export function walker(rig, path, speed, t0 = 0, loop = true) {
  const pts = path.map((p) => new V3(...p)); const segs = []; let total = 0;
  for (let i = 0; i < pts.length - 1; i++) { const l = pts[i].distanceTo(pts[i + 1]); segs.push(l); total += l; }
  return (t) => {
    let d = (t + t0) * speed; d = loop ? ((d % total) + total) % total : Math.min(d, total);
    let i = 0; while (i < segs.length - 1 && d > segs[i]) { d -= segs[i]; i++; }
    const a = pts[i], b = pts[i + 1]; const p = a.clone().lerp(b, Math.min(1, d / segs[i]));
    rig.g.position.copy(p); rig.g.rotation.y = Math.atan2(b.x - a.x, b.z - a.z);
    rig.walk((t + t0) * speed * 4.2, 1);
  };
}

/* ===================== Shaduf (counterpoise water-lifting sweep) ===================== */
export function makeShaduf(lower, upper, platformY, seed) {
  // lower, upper: V3 water points in basins. Pivot sits between them, to the north.
  const grp = new THREE.Group(); const wood = std(0x6b4a2e, 0.9); const r = mulberry32(seed);
  const P = new V3((lower.x + upper.x) / 2 + 0.3, platformY + 3.1, lower.z - 1.7);
  for (const s of [-1, 1]) { const post = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 3.1, 7), wood); post.position.set(P.x + s * 0.35, platformY + 1.55, P.z); post.castShadow = true; grp.add(post); }
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.9, 6), wood); bar.rotation.z = Math.PI / 2; bar.position.copy(P); grp.add(bar);
  const yawG = new THREE.Group(); yawG.position.copy(P); grp.add(yawG); const pitchG = new THREE.Group(); yawG.add(pitchG);
  const La = 4.6, Ls = 1.9;
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.07, La + Ls, 7).rotateZ(Math.PI / 2).translate((La - Ls) / 2, 0, 0), wood); pole.castShadow = true; pitchG.add(pole);
  const cw = new THREE.Mesh(new THREE.SphereGeometry(0.33, 10, 8), std(0x7d6448, 1)); cw.scale.set(1, 0.85, 0.95); cw.position.x = -Ls; cw.castShadow = true; pitchG.add(cw); // clay counterweight
  const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 4).translate(0, -0.5, 0), std(0x8a7a5a)); grp.add(rope);
  const bucket = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.13, 0.32, 10), std(0x4a3626, 0.7)); bucket.castShadow = true; grp.add(bucket);
  const spill = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.12, 1, 8, 1, true).translate(0, -0.5, 0), new THREE.MeshStandardMaterial({ color: 0xcfe0e0, transparent: true, opacity: 0.55, roughness: 0.1 })); grp.add(spill);
  const cfg = (T, rope) => { const dx = T.x - P.x, dz = T.z - P.z; const yaw = Math.atan2(-dz, dx); const sinp = (T.y + rope - P.y) / La; return { yaw, pitch: Math.asin(Math.max(-0.95, Math.min(0.95, sinp))) }; };
  const A = cfg(lower, 1.5), B = cfg(upper.clone().setY(upper.y + 0.5), 1.5);
  const period = 6.5 + r() * 1.5, off = r() * period;
  const update = (t) => {
    const u = ((t + off) % period) / period; // 0..1 cycle
    // dip (0-.15) lift (.15-.45) swing (.45-.6) pour (.6-.72) return (.72-1)
    const lift = smooth(0.12, 0.45, u) * (1 - smooth(0.75, 0.98, u));
    const swing = smooth(0.4, 0.6, u) * (1 - smooth(0.72, 0.9, u));
    const yaw = A.yaw + (B.yaw - A.yaw) * swing; const pitch = A.pitch + (B.pitch - A.pitch) * lift;
    yawG.rotation.y = yaw; pitchG.rotation.z = pitch;
    const tip = new V3(La, 0, 0).applyEuler(new THREE.Euler(0, 0, pitch)).applyEuler(new THREE.Euler(0, yaw, 0)).add(P);
    const ropeL = 1.5; rope.position.copy(tip); rope.scale.y = ropeL; rope.rotation.set(0, 0, 0);
    const tilt = smooth(0.6, 0.66, u) * (1 - smooth(0.7, 0.75, u));
    bucket.position.copy(tip).add(new V3(0, -ropeL - 0.1, 0)); bucket.rotation.set(0, yaw, tilt * 1.6);
    spill.visible = tilt > 0.3; spill.position.copy(bucket.position).add(new V3(0.1, 0, 0)); spill.scale.y = Math.max(0.01, bucket.position.y - upper.y);
    return { k: lift, swing };
  };
  return { grp, update, P };
}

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
