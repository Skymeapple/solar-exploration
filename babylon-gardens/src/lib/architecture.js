// Architecture of Neo-Babylonian Babylon around the Hanging Gardens.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import * as T from './textures.js';
import { triplanar, G } from './materials.js';
import { mulberry32 } from './rng.js';
import * as L from './layout.js';

const box = (x0, y0, z0, x1, y1, z1) => { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return g; };
const ni = (g) => (g.index ? g.toNonIndexed() : g);
function merged(list) { const gs = list.map(ni); gs.forEach((g) => { if (!g.attributes.uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); }); return mergeGeometries(gs); }
function mesh(geos, mat, { cast = true, recv = true, name = '' } = {}) { const m = new THREE.Mesh(merged(geos), mat); m.castShadow = cast; m.receiveShadow = recv; m.name = name; return m; }

export function makeMaterials() {
  const brick = T.brickTextures({ seed: 11 });
  const brickDark = T.brickTextures({ base: [150, 124, 88], seed: 12 });
  const mud = T.plasterTextures({ base: [190, 163, 124], seed: 5 });
  const paving = T.brickTextures({ base: [180, 150, 108], joint: [70, 60, 50], seed: 14, weather: 0.5 });
  const ishtar = T.glazedTextures({ rows: ['bull', 'dragon'], ground: [30, 80, 148], seed: 21 });
  const lions = T.glazedTextures({ rows: ['lion', 'lion'], ground: [32, 84, 150], seed: 22 });
  const throne = T.glazedTextures({ rows: ['palmette', 'lion'], ground: [26, 66, 146], seed: 23 });
  const plainGlaze = T.glazedTextures({ rows: [], seed: 24, band: false });
  const M = {
    brick: triplanar(new THREE.MeshStandardMaterial({ map: brick.map, normalMap: brick.normalMap, roughness: 0.92 }), 0.25, 1.0),
    brickFar: triplanar(new THREE.MeshStandardMaterial({ map: brick.map, roughness: 0.92 }), 0.25),
    gallery: triplanar(new THREE.MeshStandardMaterial({ map: brickDark.map, normalMap: brickDark.normalMap, roughness: 0.95, color: 0x9a8a78 }), 0.25, 1.0),
    mud: triplanar(new THREE.MeshStandardMaterial({ map: mud.map, normalMap: mud.normalMap, roughness: 0.97 }), 0.2, 0.8),
    paving: triplanar(new THREE.MeshStandardMaterial({ map: paving.map, normalMap: paving.normalMap, roughness: 0.9 }), 0.5, 0.8),
    soil: triplanar(new THREE.MeshStandardMaterial({ map: T.gardenGroundTexture({}), roughness: 1 }), 0.12),
    ishtar: triplanar(new THREE.MeshStandardMaterial({ map: ishtar.map, normalMap: ishtar.normalMap, roughness: 0.32, metalness: 0.0 }), 1 / 8, 1.2),
    lions: triplanar(new THREE.MeshStandardMaterial({ map: lions.map, normalMap: lions.normalMap, roughness: 0.32 }), 1 / 8, 1.2),
    throne: triplanar(new THREE.MeshStandardMaterial({ map: throne.map, normalMap: throne.normalMap, roughness: 0.32 }), 1 / 8, 1.2),
    glaze: triplanar(new THREE.MeshStandardMaterial({ map: plainGlaze.map, roughness: 0.3 }), 1 / 8),
    bitumen: new THREE.MeshStandardMaterial({ color: 0x1b1714, roughness: 0.55 }),
    timber: new THREE.MeshStandardMaterial({ color: 0x6b4a2e, roughness: 0.85 }),
    cedar: new THREE.MeshStandardMaterial({ color: 0x8a5a36, roughness: 0.7 }),
    roof: triplanar(new THREE.MeshStandardMaterial({ map: mud.map, roughness: 1, color: 0xc8b49a }), 0.2),
    gold: new THREE.MeshStandardMaterial({ color: 0xd4a640, roughness: 0.3, metalness: 1 }),
  };
  return M;
}

/* ---------- stepped (Mesopotamian) merlons along a polyline ---------- */
const MERLON = (() => { const s = 1; return merged([box(-0.55, 0, -0.35, 0.55, 0.45, 0.35), box(-0.38, 0.45, -0.35, 0.38, 0.85, 0.35), box(-0.2, 0.85, -0.35, 0.2, 1.2, 0.35)]); })();
export function crenellations(segments, mat, scale = 1) {
  // segments: [x0,z0,x1,z1,y]
  const mats = []; const d = new THREE.Object3D();
  for (const [x0, z0, x1, z1, y] of segments) {
    const len = Math.hypot(x1 - x0, z1 - z0); const n = Math.max(1, Math.floor(len / (1.6 * scale)));
    for (let k = 0; k < n; k++) { const t = (k + 0.5) / n; d.position.set(x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t); d.rotation.set(0, -Math.atan2(z1 - z0, x1 - x0), 0); d.scale.setScalar(scale); d.updateMatrix(); mats.push(d.matrix.clone()); }
  }
  const im = new THREE.InstancedMesh(MERLON, mat, mats.length); mats.forEach((m, i) => im.setMatrixAt(i, m)); im.castShadow = true; im.receiveShadow = true; return im;
}

/* ---------- arcade wall: vaulted gallery openings (Strabo: 'vaulted, arched') ---------- */
function arcadeShape(len, h, par, { archW = 3.0, archH = 3.7, spacing = 7, gap = 0, skip = 0 } = {}) {
  const s = new THREE.Shape(); const hl = len / 2; const top = h + par;
  s.moveTo(-hl, 0); s.lineTo(hl, 0); s.lineTo(hl, top);
  if (gap) { s.lineTo(gap / 2, top); s.lineTo(gap / 2, h); s.lineTo(-gap / 2, h); s.lineTo(-gap / 2, top); }
  s.lineTo(-hl, top); s.closePath();
  const n = Math.floor((len - 4) / spacing); const start = -((n - 1) * spacing) / 2; const rr = archW / 2; const spring = archH - rr;
  for (let k = 0; k < n; k++) {
    const cx = start + k * spacing; if (Math.abs(cx) < skip) continue;
    const hole = new THREE.Path(); hole.moveTo(cx - rr, 0.001); hole.lineTo(cx + rr, 0.001); hole.lineTo(cx + rr, spring); hole.absarc(cx, spring, rr, 0, Math.PI, false); hole.lineTo(cx - rr, 0.001);
    s.holes.push(hole);
  }
  return s;
}
// place a wall shape built in XY, extruded by depth; outward normal direction (nx,nz); centre (cx,cz) of the outer face, base y
function placeWall(shape, depth, cx, y, cz, nx, nz) {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments: 8 });
  g.translate(0, 0, -depth); // outer face at z=0
  const ang = Math.atan2(nx, nz); g.rotateY(ang); g.translate(cx, y, cz); return g;
}

/* ===================== THE HANGING GARDENS ===================== */
export function buildGardens(M) {
  const grp = new THREE.Group(); grp.name = 'gardens';
  const walls = [], galleries = [], slabs = [], soil = [], paving = [], merl = [], steps = [], bitumen = [];
  for (const t of L.TIERS) {
    const H = 5, P = L.PARAPET, D = 1.2;
    const lenNS = t.xe - t.xw, lenEW = 2 * t.zh;
    // west face: arcade with central stair notch
    walls.push(placeWall(arcadeShape(lenEW, H, P, { gap: L.STAIR_W, skip: 6 }), D, t.xw, t.y0, 0, -1, 0));
    // north + south faces
    for (const sgn of [-1, 1]) walls.push(placeWall(arcadeShape(lenNS, H, P, {}), D, (t.xw + t.xe) / 2, t.y0, sgn * t.zh, 0, sgn));
    // east face (towards palace) — solid, buttressed
    walls.push(placeWall(arcadeShape(lenEW, H, P, { spacing: 1e9 }), D, t.xe, t.y0, 0, 1, 0));
    // gallery interior core (dark vault behind arches)
    galleries.push(box(t.xw + 4.5, t.y0, -t.zh + 4.5, t.xe - 1, t.y1, t.zh - 4.5));
    // vault ceiling slab + terrace build-up (bitumen/reeds, brick, lead are hidden; we show the top)
    slabs.push(box(t.xw + 0.2, t.y1 - 0.9, -t.zh + 0.2, t.xe - 0.2, t.y1, t.zh - 0.2));
    soil.push(box(t.xw + 1.25, t.y1, -t.zh + 1.25, t.xe - 1.25, t.y1 + 0.35, t.zh - 1.25));
    // stepped crenellations on parapet (gap at stair)
    const yc = t.y1 + P;
    merl.push([t.xw, -t.zh, t.xw, -L.STAIR_W / 2, yc], [t.xw, L.STAIR_W / 2, t.xw, t.zh, yc]);
    merl.push([t.xw, -t.zh, t.xe, -t.zh, yc], [t.xw, t.zh, t.xe, t.zh, yc], [t.xe, -t.zh, t.xe, t.zh, yc]);
    // paved walk at the foot of the next tier's facade
    const nx = L.TIERS[t.i + 1];
    if (nx) paving.push(box(nx.xw - 3, t.y1 + 0.36, -nx.zh - 2.5, nx.xw, t.y1 + 0.4, nx.zh + 2.5), box(nx.xw, t.y1 + 0.36, -nx.zh - 2.5, nx.xe, t.y1 + 0.4, -nx.zh), box(nx.xw, t.y1 + 0.36, nx.zh, nx.xe, t.y1 + 0.4, nx.zh + 2.5));
    // monumental stair up to this tier from the one below (or the riverside quay)
    const below = t.i ? L.TIERS[t.i - 1].y1 + 0.4 : 0; const run = 12; const nSteps = Math.round((t.y1 + 0.4 - below) / 0.165);
    for (let k = 0; k < nSteps; k++) {
      const x0 = t.xw - run + (k / nSteps) * run; const yTop = below + (k + 1) / nSteps * (t.y1 + 0.4 - below);
      steps.push(box(x0, Math.max(below - 0.5, 0), -L.STAIR_W / 2, t.xw + 0.6, yTop, L.STAIR_W / 2));
    }
    // stair balustrades (sloped walls)
    for (const sgn of [-1, 1]) {
      const g = new THREE.BoxGeometry(Math.hypot(run, t.y1 - below), 0.9, 0.7); const ang = Math.atan2(t.y1 - below, run);
      g.rotateZ(ang); g.translate(t.xw - run / 2, (below + t.y1) / 2 + 0.55, sgn * (L.STAIR_W / 2 + 0.35)); walls.push(g);
      walls.push(box(t.xw - run - 0.4, below, sgn * (L.STAIR_W / 2) - 0.35 + 0.35 * sgn, t.xw - run + 0.4, below + 1.6, sgn * (L.STAIR_W / 2) + 0.35 + 0.35 * sgn));
    }
  }
  // bitumen-sealed basin rims & rills for cascades
  grp.add(mesh(walls, M.brick, { name: 'garden-walls' }));
  grp.add(mesh(galleries, M.gallery, { name: 'galleries' }));
  grp.add(mesh(slabs, M.brick, { name: 'slabs' }));
  grp.add(mesh(soil, M.soil, { name: 'soil', cast: false }));
  grp.add(mesh(paving.concat(steps), M.paving, { name: 'paving' }));
  grp.add(crenellations(merl, M.brick, 0.8));
  return grp;
}

/* ---------- royal pavilion + vine pergola on the summit terrace ---------- */
export function buildPavilion(M) {
  const grp = new THREE.Group(); const t = L.TIERS[4]; const y = t.y1 + 0.35;
  const cols = [], roof = [], beams = [];
  // pavilion: cedar roof on palm-trunk columns standing on stone bases (Philo: stone columns, palm beams)
  const px0 = 34, px1 = 52, pz0 = -12, pz1 = 12;
  for (let x = px0; x <= px1; x += 4.5) for (const z of [pz0, pz1]) { cols.push(new THREE.CylinderGeometry(0.3, 0.36, 5.2, 12).translate(x, y + 2.6 + 0.4, z)); cols.push(box(x - 0.6, y, z - 0.6, x + 0.6, y + 0.4, z + 0.6)); }
  roof.push(box(px0 - 1.5, y + 5.6, pz0 - 1.5, px1 + 1.5, y + 6.1, pz1 + 1.5));
  for (let x = px0; x <= px1; x += 1.2) beams.push(box(x - 0.15, y + 5.3, pz0 - 1.2, x + 0.15, y + 5.6, pz1 + 1.2));
  // back wall of the pavilion with glazed throne-room style panel
  const back = box(px1 + 0.5, y, pz0, px1 + 1.5, y + 5.6, pz1);
  grp.add(mesh(cols, M.paving, { name: 'pav-cols' }));
  grp.add(mesh(beams, M.cedar, { name: 'pav-beams' }));
  grp.add(mesh(roof, M.brick, { name: 'pav-roof' }));
  grp.add(mesh([back], M.throne, { name: 'pav-back' }));
  grp.add(crenellations([[px0 - 1.5, pz0 - 1.5, px1 + 1.5, pz0 - 1.5, y + 6.1], [px0 - 1.5, pz1 + 1.5, px1 + 1.5, pz1 + 1.5, y + 6.1], [px0 - 1.5, pz0 - 1.5, px0 - 1.5, pz1 + 1.5, y + 6.1]], M.brick, 0.45));
  // pergolas (vine walks) on tier 1 and summit
  const posts = [], rails = []; const pergolas = [[L.TIERS[1], -48, -30], [L.TIERS[1], 30, 48], [L.TIERS[4], 18, 30]];
  const vineSpots = [];
  for (const [tt, z0, z1] of pergolas) {
    const yy = tt.y1 + 0.35; const xs = tt.i === 4 ? [16, 22] : [tt.xw + 6, tt.xw + 10];
    for (let z = z0; z <= z1; z += 3) for (const x of xs) posts.push(box(x - 0.12, yy, z - 0.12, x + 0.12, yy + 2.8, z + 0.12));
    for (const x of xs) rails.push(box(x - 0.1, yy + 2.8, z0, x + 0.1, yy + 3.0, z1));
    for (let z = z0; z <= z1; z += 1.0) rails.push(box(xs[0] - 0.4, yy + 3.0, z - 0.05, xs[1] + 0.4, yy + 3.1, z + 0.05));
    vineSpots.push({ x0: xs[0], x1: xs[1], z0, z1, y: yy + 3.1 });
  }
  grp.add(mesh(posts.concat(rails), M.timber, { name: 'pergola' }));
  return { grp, vineSpots };
}

/* ===================== SOUTHERN PALACE ===================== */
export function buildPalace(M) {
  const grp = new THREE.Group(); grp.name = 'palace'; const P = L.PALACE; const r = mulberry32(44);
  const walls = [], inner = [], merl = [], glaze = [];
  const H = 18, th = 6;
  // outer enceinte with projecting towers (Neo-Babylonian buttressed walls)
  const ring = [[P.x0, P.z0, P.x1, P.z0], [P.x1, P.z0, P.x1, P.z1], [P.x1, P.z1, P.x0, P.z1], [P.x0, P.z1, P.x0, P.z0]];
  for (const [x0, z0, x1, z1] of ring) {
    const minx = Math.min(x0, x1), maxx = Math.max(x0, x1), minz = Math.min(z0, z1), maxz = Math.max(z0, z1);
    walls.push(box(minx - (x0 === x1 ? th / 2 : 0), 0, minz - (z0 === z1 ? th / 2 : 0), maxx + (x0 === x1 ? th / 2 : 0), H, maxz + (z0 === z1 ? th / 2 : 0)));
    merl.push([x0, z0, x1, z1, H]);
    const len = Math.hypot(x1 - x0, z1 - z0); const n = Math.floor(len / 16);
    for (let k = 0; k <= n; k++) { const t = k / n; const x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t; walls.push(box(x - 2.6, 0, z - 2.6, x + 2.6, H + 3, z + 2.6)); merl.push([x - 2.6, z - 2.6, x + 2.6, z - 2.6, H + 3], [x - 2.6, z + 2.6, x + 2.6, z + 2.6, H + 3]); }
  }
  // pilaster relief on the outer walls (rhythm of shallow buttresses between towers)
  for (const [x0, z0, x1, z1] of ring) { const len = Math.hypot(x1 - x0, z1 - z0); for (let d = 4; d < len; d += 4) { if (d % 16 < 3 || d % 16 > 13) continue; const t = d / len; const x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t; walls.push(box(x - 0.7, 0, z - 0.7, x + 0.7, H - 1.2, z + 0.7).translate(x0 === x1 ? (x0 === P.x0 ? -th / 2 : th / 2) : 0, 0, z0 === z1 ? (z0 === P.z0 ? -th / 2 : th / 2) : 0)); } walls.push(box(Math.min(x0, x1) - th / 2 - 0.4, H - 1.6, Math.min(z0, z1) - th / 2 - 0.4, Math.max(x0, x1) + th / 2 + 0.4, H - 1.0, Math.max(z0, z1) + th / 2 + 0.4)); }
  // five courtyards in a row W->E with building ranges between (Koldewey's plan, simplified)
  const courts = [[95, 140], [150, 190], [200, 250], [262, 300], [305, 326]];
  for (const [cx0, cx1] of courts) {
    // north range
    const hN = 11 + r() * 5, hS = 12 + r() * 6;
    inner.push(box(cx0, 0, P.z0 + 3, cx1, hN, P.z0 + 40)); merl.push([cx0, P.z0 + 40, cx1, P.z0 + 40, hN]);
    inner.push(box(cx0, 0, P.z1 - 70, cx1, hS, P.z1 - 3)); merl.push([cx0, P.z1 - 70, cx1, P.z1 - 70, hS]);
    inner.push(box(cx1, 0, P.z0 + 3, cx1 + 8, 13, P.z1 - 3));
  }
  // throne room (south of the central court) with glazed facade facing the court
  inner.push(box(200, 0, 52, 252, 20, 100));
  glaze.push(box(200, 0.5, 51.2, 252, 19.5, 52.1));
  merl.push([200, 52, 252, 52, 20]);
  grp.add(mesh(walls, M.brick, { name: 'palace-walls' }));
  grp.add(mesh(inner, M.mud, { name: 'palace-inner' }));
  grp.add(mesh(glaze, M.throne, { name: 'throne-facade' }));
  grp.add(crenellations(merl, M.brick, 1.0));
  // courtyard paving
  grp.add(mesh([box(P.x0, 0.02, P.z0, P.x1, 0.06, P.z1)], M.paving, { cast: false, name: 'palace-paving' }));
  return grp;
}

/* ===================== CITY WALLS, MOAT, ISHTAR GATE, PROCESSIONAL WAY ===================== */
export function buildWalls(M) {
  const grp = new THREE.Group(); grp.name = 'walls'; const merl = [], bw = [], ish = [], lion = [];
  const xs = [L.RIVER.xEast + 2, 1500];
  for (const W of [L.WALL_N, L.WALL_N2]) {
    for (const [a, b] of [[xs[0], L.GATE.x - 16], [L.GATE.x + 16, xs[1]]]) {
      bw.push(box(a, 0, W.z - W.thick / 2, b, W.h, W.z + W.thick / 2)); merl.push([a, W.z - W.thick / 2, b, W.z - W.thick / 2, W.h]);
      for (let x = a + 4; x < b; x += 20) { bw.push(box(x - 4, 0, W.z - W.thick / 2 - 2.5, x + 4, W.towerH, W.z + W.thick / 2 + 0.5)); merl.push([x - 4, W.z - W.thick / 2 - 2.5, x + 4, W.z - W.thick / 2 - 2.5, W.towerH], [x - 4, W.z - W.thick / 2 - 2.5, x - 4, W.z + W.thick / 2 + 0.5, W.towerH], [x + 4, W.z - W.thick / 2 - 2.5, x + 4, W.z + W.thick / 2 + 0.5, W.towerH]); }
    }
  }
  // riverside quay wall (Nabopolassar/Nebuchadnezzar baked brick in bitumen) and city wall along the river
  bw.push(box(L.RIVER.xEast - 3, L.RIVER.level - 2, L.WALL_N.z, L.RIVER.xEast, 0.6, 2400));
  bw.push(box(L.RIVER.xEast - 6, L.RIVER.level - 2, -2400, L.RIVER.xEast, 0.6, L.WALL_N.z));
  bw.push(box(L.RIVER.xWest, L.RIVER.level - 2, -2400, L.RIVER.xWest + 3, 0.6, 2400));
  // riverside city wall north of the garden & south of it (low, towered), leaving the garden front open to the river
  for (const [z0, z1] of [[150, 2400]]) {
    bw.push(box(L.RIVER.xEast + 2, 0, z0, L.RIVER.xEast + 8, 11, z1)); merl.push([L.RIVER.xEast + 2, z0, L.RIVER.xEast + 2, z1, 11]);
    for (let z = z0 + 10; z < z1; z += 22) { bw.push(box(L.RIVER.xEast + 0.5, 0, z - 3.5, L.RIVER.xEast + 8, 14, z + 3.5)); merl.push([L.RIVER.xEast + 0.5, z - 3.5, L.RIVER.xEast + 0.5, z + 3.5, 14]); }
  }
  // west bank quay wall + towers (the city straddled the Euphrates)
  for (let z = -100; z < 2400; z += 24) bw.push(box(L.RIVER.xWest - 8, 0, z - 3.5, L.RIVER.xWest - 1, 12, z + 3.5));
  bw.push(box(L.RIVER.xWest - 8, 0, -100, L.RIVER.xWest - 2, 9, 2400)); merl.push([L.RIVER.xWest - 2, -100, L.RIVER.xWest - 2, 2400, 9]);

  // Ishtar Gate: main (inner) gate between the walls + forward gate, glazed with aurochs & mušḫuššu
  const gx = L.GATE.x;
  const passage = (x0, z0, x1, z1, h) => { // gate block with arched passage along z
    const s = new THREE.Shape(); const hw = (x1 - x0) / 2; s.moveTo(-hw, 0); s.lineTo(hw, 0); s.lineTo(hw, h); s.lineTo(-hw, h); s.closePath();
    const hole = new THREE.Path(); const pw = 3.6, ps = 9; hole.moveTo(-pw, 0.01); hole.lineTo(pw, 0.01); hole.lineTo(pw, ps); hole.absarc(0, ps, pw, 0, Math.PI, false); hole.lineTo(-pw, 0.01); s.holes.push(hole);
    const g = new THREE.ExtrudeGeometry(s, { depth: z1 - z0, bevelEnabled: false, curveSegments: 10 }); g.translate((x0 + x1) / 2, 0, z0); return g;
  };
  ish.push(passage(gx - 16, L.WALL_N.z - 6, gx + 16, L.WALL_N.z + 6, 26));
  ish.push(passage(gx - 12, L.WALL_N2.z - 5, gx + 12, L.WALL_N2.z + 3, 18));
  for (const sx of [-1, 1]) {
    ish.push(box(gx + sx * 16 - 5, 0, L.WALL_N.z - 9, gx + sx * 16 + 5, 31, L.WALL_N.z + 7));
    ish.push(box(gx + sx * 12 - 4, 0, L.WALL_N2.z - 8, gx + sx * 12 + 4, 21, L.WALL_N2.z + 3));
    merl.push([gx + sx * 16 - 5, L.WALL_N.z - 9, gx + sx * 16 + 5, L.WALL_N.z - 9, 31], [gx + sx * 12 - 4, L.WALL_N2.z - 8, gx + sx * 12 + 4, L.WALL_N2.z - 8, 21]);
  }
  merl.push([gx - 11, L.WALL_N.z - 6, gx + 11, L.WALL_N.z - 6, 26], [gx - 8, L.WALL_N2.z - 5, gx + 8, L.WALL_N2.z - 5, 18]);
  // Processional Way north of the gate: walls with striding lions (60 per side in antiquity)
  const pz0 = -420, pz1 = L.WALL_N2.z - 8;
  for (const sx of [-1, 1]) {
    const x = gx + sx * (L.PROC.half + 6);
    lion.push(box(x - 3, 0, pz0, x + 3, 12, pz1)); merl.push([x - sx * 3, pz0, x - sx * 3, pz1, 12]);
    for (let z = pz0 + 10; z < pz1; z += 24) { lion.push(box(x - 4, 0, z - 3, x + 4, 14.5, z + 3)); }
  }
  // bridge/causeway over the moat
  bw.push(box(gx - L.PROC.half, -1, L.MOAT.z0, gx + L.PROC.half, 0.3, L.MOAT.z1));
  grp.add(mesh(bw, M.brick, { name: 'city-walls' }));
  grp.add(mesh(ish, M.ishtar, { name: 'ishtar-gate' }));
  grp.add(mesh(lion, M.lions, { name: 'processional-way' }));
  grp.add(crenellations(merl, M.brick, 1.1));
  // processional way paving: limestone slabs with red breccia edges
  const pav = new THREE.MeshStandardMaterial({ color: 0xcfc3ad, roughness: 0.8 });
  grp.add(mesh([box(gx - L.PROC.half, 0.01, pz0, gx + L.PROC.half, 0.08, 1200)], pav, { cast: false, name: 'proc-paving' }));
  return grp;
}

/* ===================== ETEMENANKI (the ziggurat) & ESAGILA ===================== */
export function buildZiggurat(M) {
  const grp = new THREE.Group(); grp.name = 'etemenanki'; const { x, z } = L.ETEMENANKI;
  // stages after the Esagila Tablet: 91 m base; total height ~91 m
  const st = [[91, 33], [78, 18], [60, 6], [51, 6], [42, 6], [33, 6]]; let y = 0; const g = [], merl = [], glaze = [];
  for (const [w, h] of st) {
    g.push(box(x - w / 2, y, z - w / 2, x + w / 2, y + h, z + w / 2));
    // buttress niches (pilasters) characteristic of temple architecture
    const n = Math.floor(w / 6); for (let k = 0; k <= n; k++) { const o = -w / 2 + (k / n) * w; for (const s of [-1, 1]) { g.push(box(x + o - 0.9, y, z + s * w / 2 - 0.6, x + o + 0.9, y + h, z + s * w / 2 + 0.6)); g.push(box(x + s * w / 2 - 0.6, y, z + o - 0.9, x + s * w / 2 + 0.6, y + h, z + o + 0.9)); } }
    y += h;
  }
  // summit temple, glazed blue (Herodotus 1.181; Nebuchadnezzar: 'bricks glazed with lapis-blue')
  glaze.push(box(x - 12, y, z - 10.5, x + 12, y + 15, z + 10.5)); merl.push([x - 12, z - 10.5, x + 12, z - 10.5, y + 15], [x - 12, z + 10.5, x + 12, z + 10.5, y + 15], [x - 12, z - 10.5, x - 12, z + 10.5, y + 15], [x + 12, z - 10.5, x + 12, z + 10.5, y + 15]);
  // triple staircase on the south side
  for (let k = 0; k < 40; k++) { const t = k / 40; g.push(box(x - 5, 0, z + 45.5 + 50 * (1 - t), x + 5, 33 * (t + 1 / 40), z + 45.5 + 50 * (1 - t) + 1.3)); }
  for (const sx of [-1, 1]) for (let k = 0; k < 30; k++) { const t = k / 30; g.push(box(x + sx * 38 - 3, 0, z + 45.5 + 1, x + sx * 38 + 3, 33 * (t + 1 / 30), z + 45.5 + 4)); }
  // temenos wall (enclosure ~ 400 m square)
  const tw = [[x - 200, z - 200, x + 200, z - 200], [x - 200, z + 200, x + 200, z + 200], [x - 200, z - 200, x - 200, z + 200], [x + 200, z - 200, x + 200, z + 200]];
  for (const [a, b, c, d] of tw) { g.push(box(Math.min(a, c) - 2, 0, Math.min(b, d) - 2, Math.max(a, c) + 2, 9, Math.max(b, d) + 2)); merl.push([a, b, c, d, 9]); }
  grp.add(mesh(g, M.brickFar, { name: 'zig' }));
  grp.add(mesh(glaze, M.glaze, { name: 'zig-temple' }));
  grp.add(crenellations(merl, M.brickFar, 1.4));
  // Esagila (temple of Marduk)
  const e = L.ESAGILA; const eg = [box(e.x - 43, 0, e.z - 40, e.x + 43, 16, e.z + 40)]; const em = [];
  for (let k = -43; k <= 43; k += 10) { eg.push(box(e.x + k - 2, 0, e.z - 42, e.x + k + 2, 19, e.z - 38)); }
  em.push([e.x - 43, e.z - 40, e.x + 43, e.z - 40, 16], [e.x - 43, e.z + 40, e.x + 43, e.z + 40, 16]);
  grp.add(mesh(eg, M.mud, { name: 'esagila' })); grp.add(crenellations(em, M.mud, 1.2));
  return grp;
}

/* ===================== HOUSES (flat-roofed courtyard houses on a street grid) ===================== */
export function buildCity(M, reserved) {
  const r = mulberry32(99); const houses = []; const palmSpots = [];
  const inRes = (x, z, m = 0) => reserved.some(([x0, z0, x1, z1]) => x > x0 - m && x < x1 + m && z > z0 - m && z < z1 + m);
  const area = (X0, Z0, X1, Z1, step = 46) => {
    for (let bx = X0; bx < X1; bx += step) for (let bz = Z0; bz < Z1; bz += step) {
      // each block: a ring of houses around small courts; streets 6-8 m
      const n = 5 + Math.floor(r() * 4);
      for (let k = 0; k < n; k++) {
        const w = 8 + r() * 9, d = 8 + r() * 9, h = 4.5 + r() * 4.5 + (r() < 0.12 ? 3 : 0);
        const x = bx + 4 + r() * (step - 8 - w), z = bz + 4 + r() * (step - 8 - d);
        if (inRes(x + w / 2, z + d / 2, 6)) continue;
        houses.push([x, z, w, d, h]);
      }
      if (r() < 0.35 && !inRes(bx + step / 2, bz + step / 2, 8)) palmSpots.push({ x: bx + step / 2 + (r() - 0.5) * 10, y: 0, z: bz + step / 2 + (r() - 0.5) * 10 });
    }
  };
  area(-60, -100, 1500, 2200);                // east city (inside walls)
  area(-1400, -100, L.RIVER.xWest - 12, 2200); // west city across the river
  const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, 0.5, 0);
  const im = new THREE.InstancedMesh(geo, M.mud, houses.length);
  const roofGeo = new THREE.BoxGeometry(1, 0.35, 1); roofGeo.translate(0, 0.175, 0);
  const d = new THREE.Object3D(); const c = new THREE.Color();
  houses.forEach(([x, z, w, dd, h], i) => {
    d.position.set(x + w / 2, 0, z + dd / 2); d.scale.set(w, h, dd); d.rotation.set(0, 0, 0); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
    const v = 0.82 + r() * 0.28; const warm = r() * 0.08; im.setColorAt(i, c.setRGB(v + warm, v, v - warm * 1.5));
  });
  im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; im.name = 'houses';
  return { mesh: im, palmSpots, houses };
}

/* ===================== Bridge on boat-shaped piers (Herodotus 1.186; Diodorus 2.8) ===================== */
export function buildBridge(M) {
  const g = []; const z = L.BRIDGE_Z;
  for (let x = L.RIVER.xWest + 10; x < L.RIVER.xEast - 5; x += 18) { g.push(box(x - 4.5, L.RIVER.level - 2, z - 3, x + 4.5, 2, z + 3)); }
  const deck = [box(L.RIVER.xWest, 2, z - 2.5, L.RIVER.xEast, 2.6, z + 2.5)];
  const grp = new THREE.Group(); grp.add(mesh(g, M.brickFar, { name: 'bridge-piers' })); grp.add(mesh(deck, M.timber, { name: 'bridge-deck' })); return grp;
}

/* ===================== Water stair (cascade of shadufs) + aqueduct ===================== */
export function buildWaterStair(M) {
  const W = L.WATERSTAIR; const g = [], bit = [], basins = [];
  for (let k = 0; k <= W.stages; k++) {
    const x = W.x0 + k * W.dx; const y = L.RIVER.level + k * W.dy;
    g.push(box(x - 2.3, L.RIVER.level - 1, W.z - 4, x + 2.3, y, W.z + 4));          // stepped platform
    bit.push(box(x - 1.9, y - 0.05, W.z + 1.2, x + 1.9, y + 0.5, W.z + 3.6));        // bitumen-lined basin
    basins.push({ x, y: y + 0.45, z: W.z + 2.4 });
  }
  // aqueduct channel on arches from the top of the water stair to the summit cistern
  const top = L.RIVER.level + W.stages * W.dy; const xs = W.x0 + W.stages * W.dx;
  const aq = [];
  const runE = [xs + 2.3, 30];
  aq.push(box(runE[0], top - 1.2, W.z - 1.2, runE[1], top + 0.4, W.z + 1.2));
  for (let x = runE[0] + 4; x < runE[1]; x += 6) aq.push(box(x - 0.9, 0, W.z - 1.1, x + 0.9, top - 1.2, W.z + 1.1));
  aq.push(box(28.8, top - 1.2, W.z, 31.2, top + 0.4, -38));
  for (let z = W.z + 6; z < -40; z += 6) aq.push(box(29.1, 0, z - 0.9, 30.9, top - 1.2, z + 0.9));
  const grp = new THREE.Group();
  grp.add(mesh(g, M.brick, { name: 'waterstair' })); grp.add(mesh(bit, M.bitumen, { name: 'basins' })); grp.add(mesh(aq, M.brick, { name: 'aqueduct' }));
  return { grp, basins, top };
}
