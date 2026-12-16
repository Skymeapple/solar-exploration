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
  const throne = T.glazedTextures({ rows: ['palmette', 'lion'], ground: [26, 66, 146], seed: 23, joints: true });
  const lime = T.plasterTextures({ base: [214, 202, 178], seed: 6 });
  const pavers = T.squarePaverTextures({});
  const palmLog = T.palmLogTexture({}); palmLog.repeat.set(1, 4);
  const plainGlaze = T.glazedTextures({ rows: [], seed: 24, band: false, ground: [40, 78, 130] });
  const M = {
    brick: triplanar(new THREE.MeshStandardMaterial({ map: brick.map, normalMap: brick.normalMap, roughness: 0.92 }), 0.25, 1.0),
    brickFar: triplanar(new THREE.MeshStandardMaterial({ map: brick.map, roughness: 0.92 }), 0.25),
    gallery: triplanar(new THREE.MeshStandardMaterial({ map: brickDark.map, normalMap: brickDark.normalMap, roughness: 0.95, color: 0x9a8a78 }), 0.25, 1.0),
    mud: triplanar(new THREE.MeshStandardMaterial({ map: mud.map, normalMap: mud.normalMap, roughness: 0.97 }), 0.2, 0.8),
    paving: triplanar(new THREE.MeshStandardMaterial({ map: paving.map, normalMap: paving.normalMap, roughness: 0.9 }), 0.5, 0.8),
    soil: triplanar(new THREE.MeshStandardMaterial({ map: T.gardenGroundTexture({}), roughness: 1 }), 0.12),
    ishtar: triplanar(new THREE.MeshStandardMaterial({ map: ishtar.map, normalMap: ishtar.normalMap, roughness: 0.2, metalness: 0.0 }), 1 / 8, 1.2),
    lions: triplanar(new THREE.MeshStandardMaterial({ map: lions.map, normalMap: lions.normalMap, roughness: 0.2 }), 1 / 8, 1.2),
    throne: triplanar(new THREE.MeshStandardMaterial({ map: throne.map, normalMap: throne.normalMap, roughness: 0.4 }), 1 / 8, 0.6),
    glaze: triplanar(new THREE.MeshStandardMaterial({ map: plainGlaze.map, normalMap: plainGlaze.normalMap, roughness: 0.18 }), 1 / 8, 0.45),
    limestone: triplanar(new THREE.MeshStandardMaterial({ map: lime.map, normalMap: lime.normalMap, roughness: 0.8, color: 0xe6dccb }), 0.35, 0.7),
    bitumen: new THREE.MeshStandardMaterial({ color: 0x2c2520, roughness: 0.35 }),
    timber: new THREE.MeshStandardMaterial({ color: 0x4e3826, roughness: 0.85 }),
    cedar: new THREE.MeshStandardMaterial({ color: 0x8a5a36, roughness: 0.7 }),
    roof: triplanar(new THREE.MeshStandardMaterial({ map: mud.map, roughness: 1, color: 0xc8b49a }), 0.2),
    gold: new THREE.MeshStandardMaterial({ color: 0xd4a640, roughness: 0.3, metalness: 1 }),
    // summit walk: square pavers in stack bond (the lower walks keep the small running-bond brick)
    pavingSq: triplanar(new THREE.MeshStandardMaterial({ map: pavers.map, normalMap: pavers.normalMap, roughness: 0.88 }), 0.5, 0.8),
    // pavilion posts: dressed palm logs (UV-mapped cylinders: rings run round the shaft, 4 repeats up a 4.6 m post)
    palmPost: new THREE.MeshStandardMaterial({ map: palmLog, normalMap: palmLog.userData.normalMap, color: 0xb09a88, roughness: 0.92 }),
  };
  M.palmPost.normalMap.wrapS = M.palmPost.normalMap.wrapT = THREE.RepeatWrapping; M.palmPost.normalMap.repeat.set(1, 4);
  M.pavingSq.color.setRGB(1.08, 1.0, 0.92);
  M.paving.color.setRGB(1.06, 1.0, 0.94); // pass-6 lighting: summit paving in shade read olive under the cool shadow grade
  for (const k of ['ishtar', 'lions', 'throne', 'glaze']) M[k].userData.envExplicit = 0.9; // glazes reflect the sky, not the brown ground disc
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
function arcadeShape(len, h, par, { archW = 3.0, archH = 3.7, spacing = 7, gap = 0, skip = 0, avoid = [], avoidR = 0 } = {}) {
  const s = new THREE.Shape(); const hl = len / 2; const top = h + par;
  s.moveTo(-hl, 0); s.lineTo(hl, 0); s.lineTo(hl, top);
  if (gap) { s.lineTo(gap / 2, top); s.lineTo(gap / 2, h); s.lineTo(-gap / 2, h); s.lineTo(-gap / 2, top); }
  s.lineTo(-hl, top); s.closePath();
  const n = Math.floor((len - 4) / spacing); const start = -((n - 1) * spacing) / 2; const rr = archW / 2; const spring = archH - rr;
  s.userData = { centres: [] };
  for (let k = 0; k < n; k++) {
    let cx = start + k * spacing; if (Math.abs(cx) < skip) continue;
    for (const a of avoid) if (Math.abs(cx - a) < avoidR) cx = a + Math.sign(cx - a || 1) * avoidR; // push clear of the avoided points
    const hole = new THREE.Path(); hole.moveTo(cx - rr, 0.001); hole.lineTo(cx + rr, 0.001); hole.lineTo(cx + rr, spring); hole.absarc(cx, spring, rr, 0, Math.PI, false); hole.lineTo(cx - rr, 0.001);
    s.holes.push(hole); s.userData.centres.push(cx);
  }
  return s;
}
// place a wall shape built in XY, extruded by depth; outward normal direction (nx,nz); centre (cx,cz) of the outer face, base y
function placeWall(shape, depth, cx, y, cz, nx, nz) {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments: 8 });
  g.translate(0, 0, -depth); // outer face at z=0
  const ang = Math.atan2(nx, nz); g.rotateY(ang); g.translate(cx, y, cz); return g;
}
// split an interval [a,b] around gaps [[c,halfwidth],...]
function splitRun(a, b, gaps) {
  let segs = [[a, b]];
  for (const [c, hw] of gaps) segs = segs.flatMap(([u, v]) => (c + hw <= u || c - hw >= v) ? [[u, v]] : [[u, c - hw], [c + hw, v]].filter(([p, q]) => q - p > 0.3));
  return segs;
}

/* ===================== THE HANGING GARDENS ===================== */
// One-sided "theatre" (Diodorus 2.10.2) built against the west side of the Southern Palace: five 5 m
// terraces stepping down towards the river; massive walls (3 m) with few, deep, rebated openings into the
// galleries (royal lodgings) between buttress strips; stair on the axis; chutes on solid piers at z = CASCADE_Z.
export function buildGardens(M) {
  const grp = new THREE.Group(); grp.name = 'gardens';
  const pavingSq = [];
  const walls = [], galleries = [], slabs = [], soil = [], paving = [], merl = [], steps = [], bitumen = [], kerbs = [], stone = [], glz = [];
  const H = 5, P = L.PARAPET, D = 3, PT = 0.7, ZH = 60;
  const notchGaps = [[0, L.STAIR_W / 2], ...L.CASCADE_Z.map((c) => [c, 1.0])];
  // east wall joining the palace, full height, and bitumen plinth band along the river front & flanks
  walls.push(box(61.5, 0, -ZH, L.PALACE.x0, L.TIERS[4].y1, ZH));
  bitumen.push(box(L.TIERS[0].xw - 0.12, 0, -ZH - 0.12, 63, 0.55, -ZH + 0.5), box(L.TIERS[0].xw - 0.12, 0, ZH - 0.5, 63, 0.55, ZH + 0.12));
  for (const t of L.TIERS) {
    const nx = L.TIERS[t.i + 1]; const xEnd = nx ? nx.xw : 63;
    // west face: massive wall, few rebated openings, buttress strips
    const sh = arcadeShape(2 * ZH, H, 0, { archW: 3.0, archH: 3.6, spacing: 12, skip: 7.5, avoid: L.CASCADE_Z, avoidR: 3.9 });
    walls.push(placeWall(sh, D, t.xw, t.y0, 0, -1, 0));
    bitumen.push(box(t.xw - 0.12, t.y0 + (t.i ? 0.4 : 0), -ZH, t.xw + 0.01, t.y0 + (t.i ? 0.75 : 0.55), ZH));
    const frames = sh.userData.centres;
    for (const cz of frames) { // stepped (rebated) frame around each opening; limestone lintel over the outer member
      const royal = t.i <= 2 && Math.abs(Math.abs(cz) - 12) < 1.5; // lodgings nearest the stair: blue-glazed inner frame
      for (const [d, w, top] of [[0.22, 0.45, 4.25], [0.44, 0.25, 4.05]]) {
        const tgt = d > 0.3 && royal ? glz : walls;
        tgt.push(box(t.xw - d, t.y0 + 0.4, cz - 1.5 - w, t.xw, t.y0 + top - 0.45, cz - 1.5), box(t.xw - d, t.y0 + 0.4, cz + 1.5, t.xw, t.y0 + top - 0.45, cz + 1.5 + w));
        if (d < 0.3) stone.push(box(t.xw - d - 0.04, t.y0 + top - 0.45, cz - 1.5 - w - 0.3, t.xw, t.y0 + top, cz + 1.5 + w + 0.3));
        else tgt.push(box(t.xw - d, t.y0 + top - 0.45, cz - 1.5 - w, t.xw, t.y0 + top, cz + 1.5 + w));
      }
    }
    // limestone socle course over the bitumen band (west face and flanks), broken at the openings and the stair
    const sy0 = t.y0 + (t.i ? 0.75 : 0.55), sy1 = t.y0 + 1.6;
    for (const [a, b] of splitRun(-ZH, ZH, [[0, L.STAIR_W / 2 + 0.6], ...L.CASCADE_Z.map((c) => [c, 0.7]), ...frames.map((c) => [c, 1.5 + 0.47])])) stone.push(box(t.xw - 0.32, sy0, a, t.xw, sy1, b));
    for (const sg of [-1, 1]) stone.push(box(t.xw - 0.32, sy0, sg > 0 ? ZH : -ZH - 0.32, 61.5, sy1, sg > 0 ? ZH + 0.32 : -ZH));
    for (let z = -ZH + 1.5; z <= ZH - 1.5; z += 3) { // buttress strips, avoiding frames, stair and chutes
      if (Math.abs(z) < L.STAIR_W / 2 + 1.2 || frames.some((c) => Math.abs(z - c) < 2.6) || L.CASCADE_Z.some((c) => Math.abs(z - c) < 1.0)) continue;
      walls.push(box(t.xw - 0.25, t.y0, z - 0.3, t.xw, t.y1, z + 0.3));
    }
    // west parapet (notched for the stair and the chute heads) + stepped merlons
    for (const [a, b] of splitRun(-ZH, ZH, notchGaps)) { walls.push(box(t.xw, t.y1, a, t.xw + PT, t.y1 + P, b)); merl.push([t.xw + PT / 2, a, t.xw + PT / 2, b, t.y1 + P]); }
    // flank walls (N & S): sheer, buttressed; parapet only on the exposed run
    for (const sg of [-1, 1]) {
      walls.push(box(t.xw, t.y0, sg > 0 ? ZH - 1.5 : -ZH, 61.5, t.y1, sg > 0 ? ZH : -ZH + 1.5));
      for (let x = t.xw + 1.8; x < 61; x += 3.5) walls.push(box(x - 0.3, t.y0, sg > 0 ? ZH : -ZH - 0.25, x + 0.3, t.y1, sg > 0 ? ZH + 0.25 : -ZH));
      walls.push(box(t.xw, t.y1, sg > 0 ? ZH - PT : -ZH, xEnd, t.y1 + P, sg > 0 ? ZH : -ZH + PT));
      for (const [a, b] of (!nx && sg < 0 ? splitRun(t.xw, xEnd, [[L.CISTERN.x0 + 2.75, 2.2]]) : [[t.xw, xEnd]])) merl.push([a, sg * (ZH - PT / 2), b, sg * (ZH - PT / 2), t.y1 + P]);
    }
    if (!nx) { walls.push(box(61.5, t.y1, -ZH, 63, t.y1 + P, ZH)); merl.push([62.25, -ZH, 62.25, ZH, t.y1 + P]); }
    // dark gallery rooms behind the openings
    galleries.push(box(t.xw + D + 3.2, t.y0, -ZH + 2, 61, t.y1 - 0.9, ZH - 2));
    walls.push(box(t.xw + D, t.y1 - 0.9, -ZH + 1.5, t.xw + D + 3.2, t.y1 - 0.85, ZH - 1.5)); // room ceilings
    // roof slab (stone beams + reeds/bitumen/brick/lead build-up)
    slabs.push(box(t.xw + D - 0.01, t.y1 - 0.9, -ZH + 1.5, xEnd, t.y1, ZH - 1.5));
    (nx ? paving : pavingSq).push(box(t.xw + PT, t.y1, -ZH + PT, xEnd + (nx ? 0.5 : -1.5), t.y1 + L.WALK, ZH - PT)); // summit (no tier above): square pavers
    // raised planting beds (soil ~1 m over the slab), brick kerbs
    for (const [x0, z0, x1, z1] of L.bedRects(t.i)) {
      soil.push(box(x0, t.y1 + L.WALK - 0.05, z0, x1, t.y1 + L.SOIL_TOP, z1));
      const ky = t.y1 + L.SOIL_TOP + 0.12, k = 0.28;
      kerbs.push(box(x0 - k, t.y1 + L.WALK, z0 - k, x1 + k, ky, z0), box(x0 - k, t.y1 + L.WALK, z1, x1 + k, ky, z1 + k), box(x0 - k, t.y1 + L.WALK, z0, x0, ky, z1), box(x1, t.y1 + L.WALK, z0, x1 + k, ky, z1));
    }
    // monumental stair up to this tier from the one below (or the riverside quay)
    const below = t.i ? L.TIERS[t.i - 1].y1 + L.WALK : 0.1; const run = 12; const yT = t.y1 + L.WALK; const nSteps = Math.round((yT - below) / 0.165);
    for (let k = 0; k < nSteps; k++) {
      const x0 = t.xw - run + (k / nSteps) * run; const yTop = below + (k + 1) / nSteps * (yT - below);
      steps.push(box(x0, Math.max(below - 0.5, 0), -L.STAIR_W / 2, t.xw + PT + 0.01, yTop, L.STAIR_W / 2));
    }
    for (const sgn of [-1, 1]) {
      const g = new THREE.BoxGeometry(Math.hypot(run, yT - below), 0.9, 0.7); const ang = Math.atan2(yT - below, run);
      g.rotateZ(ang); g.translate(t.xw - run / 2, (below + yT) / 2 + 0.45, sgn * (L.STAIR_W / 2 + 0.35)); walls.push(g);
      walls.push(box(t.xw - run - 0.4, below, sgn * (L.STAIR_W / 2) - 0.35 + 0.35 * sgn, t.xw - run + 0.4, below + 1.6, sgn * (L.STAIR_W / 2) + 0.35 + 0.35 * sgn));
    }
  }
  grp.add(mesh(walls, M.brick, { name: 'garden-walls' }));
  grp.add(mesh(stone, M.limestone, { name: 'limestone' }));
  grp.add(mesh(glz, M.glaze, { name: 'lodging-glaze' }));
  grp.add(mesh(galleries, M.gallery, { name: 'galleries' }));
  grp.add(mesh(slabs, M.brick, { name: 'slabs' }));
  grp.add(mesh(kerbs, M.brick, { name: 'kerbs' }));
  grp.add(mesh(bitumen, M.bitumen, { name: 'bitumen-bands', cast: false }));
  grp.add(mesh(soil, M.soil, { name: 'soil', cast: false }));
  grp.add(mesh(paving.concat(steps), M.paving, { name: 'paving' }));
  if (pavingSq.length) grp.add(mesh(pavingSq, M.pavingSq, { name: 'summit-paving' }));
  grp.add(crenellations(merl, M.brick, 0.8));
  return grp;
}

/* ---------- royal pavilion + vine pergola on the summit terrace ---------- */
export function buildPavilion(M) {
  const grp = new THREE.Group(); const t = L.TIERS[4]; const y = t.y1 + L.WALK;
  const cols = [], bases = [], roof = [], beams = [], wall = [], dark = [], glz = [], runner = [];
  // garden kiosk (cf. Ashurbanipal relief BM 124939): dark palm-trunk posts on low bitumen-black stone
  // bases carrying palm-log beams and a reed-and-clay roof, against a brick wall with a glazed doorway.
  const { x0: px0, x1: px1, z0: pz0, z1: pz1 } = L.PAVILION; const ph = 4.6;
  // pass-6 N6-1: a 24 m clear span is impossible in palm or cedar, so the front and middle rows get a column pair
  // at z +-6 (clear of the 12 m central bay before the doorway), girders run along z on the three column rows,
  // and the rafters run front to back, each spanning ~6.75 m between girders
  const pmx = (px0 + px1) / 2, colPos = [];
  for (const x of [px0, pmx, px1]) for (const z of [pz0, pz1]) colPos.push([x, z]);
  for (const x of [px0, pmx]) for (const z of [-6, 6]) colPos.push([x, z]);
  for (const [x, z] of colPos) {
    cols.push(new THREE.CylinderGeometry(0.22, 0.26, ph, 10, 6).translate(x, y + 0.25 + ph / 2, z));
    bases.push(new THREE.CylinderGeometry(0.42, 0.46, 0.25, 12).translate(x, y + 0.125, z));
  }
  for (const z of [pz0, pz1]) beams.push(box(px0 - 0.9, y + ph + 0.25, z - 0.25, px1 + 0.4, y + ph + 0.65, z + 0.25));
  for (const x of [px0, pmx]) beams.push(box(x - 0.25, y + ph + 0.25, pz0 - 0.25, x + 0.25, y + ph + 0.65, pz1 + 0.25)); // cedar girders (the back row bears on the wall)
  // limestone runner on the royal axis from the arbour to the pavilion (Berossus: 'stone terraces'); 8 mm proud of the pavers
  runner.push(box(17, y, -1.2, px0 - 0.2, y + 0.008, 1.2));
  for (let z = pz0 - 1.1; z <= pz1 + 1.11; z += 0.9) beams.push(new THREE.CylinderGeometry(0.13, 0.13, px1 - px0 + 1.4, 7).rotateZ(Math.PI / 2).translate((px0 + px1) / 2 - 0.2, y + ph + 0.8, z)); // palm-log rafters, into the back wall
  roof.push(box(px0 - 1.1, y + ph + 0.93, pz0 - 1.3, px1 + 0.5, y + ph + 1.18, pz1 + 1.3));
  // back wall with rebated doorway & glazed surround
  const wx0 = px1 + 0.5, wx1 = px1 + 1.5, wTop = y + ph + 1.4;
  wall.push(box(wx0, y, pz0 - 1.3, wx1, wTop, -1.9), box(wx0, y, 1.9, wx1, wTop, pz1 + 1.3), box(wx0, y + 3.4, -1.9, wx1, wTop, 1.9));
  glz.push(box(wx0 - 0.12, y, -2.6, wx0 + 0.01, y + 4.1, -1.9), box(wx0 - 0.12, y, 1.9, wx0 + 0.01, y + 4.1, 2.6), box(wx0 - 0.12, y + 3.4, -2.6, wx0 + 0.01, y + 4.1, 2.6));
  wall.push(box(wx0 - 0.22, y, -1.9, wx0, y + 3.4, -1.55), box(wx0 - 0.22, y, 1.55, wx0, y + 3.4, 1.9));
  // open doorway into a shadowed inner chamber: dark reveals, ceiling and back wall, cedar leaves swung inwards
  dark.push(box(wx1, y - 0.05, -3, wx1 + 1.8, y + 3.4, -1.9), box(wx1, y - 0.05, 1.9, wx1 + 1.8, y + 3.4, 3), box(wx1, y + 3.4, -3, wx1 + 1.8, y + 3.7, 3), box(wx1 + 1.8, y - 0.05, -3, wx1 + 2.4, y + 3.7, 3), box(wx0 - 0.3, y - 0.05, -1.9, wx1 + 1.8, y + 0.005, 1.9));
  // limestone plinth along the garden face of the back wall (either side of the glazed surround)
  bases.push(box(wx0 - 0.16, y, pz0 - 1.3, wx0, y + 0.45, -2.62), box(wx0 - 0.16, y, 2.62, wx0, y + 0.45, pz1 + 1.3));
  bases.push(box(wx0 - 0.3, y, -1.9, wx1 + 0.2, y + 0.1, 1.9)); // limestone threshold
  const leaves = [];
  for (const sg of [-1, 1]) leaves.push(new THREE.BoxGeometry(0.08, 3.3, 1.75).translate(0, 1.65, -sg * 0.875).rotateY(-sg * 70 * Math.PI / 180).translate(wx1 + 0.06, y + 0.02, sg * 1.86)); // pivot on the inner face, swung into the chamber
  grp.add(mesh(cols, M.palmPost || M.timber, { name: 'pav-cols' }));
  grp.add(mesh(bases, M.limestone, { name: 'pav-bases' }));
  { const rm = M.limestone.clone(); rm.color = new THREE.Color(0xf4c894); rm.roughness = 0.97; if (M.limestone.onBeforeCompile) { rm.onBeforeCompile = M.limestone.onBeforeCompile; rm.customProgramCacheKey = () => 'runner-stone'; } grp.add(mesh(runner, rm, { name: 'royal-runner', cast: false })); } // worn, warm limestone: the polished-white version read as a cold strip in shade
  grp.add(mesh(beams, M.timber, { name: 'pav-beams' }));
  grp.add(mesh(roof, M.roof, { name: 'pav-roof' }));
  grp.add(mesh(wall, M.brick, { name: 'pav-back' }));
  grp.add(mesh(glz, M.throne, { name: 'pav-glaze' }));
  grp.add(mesh(dark, new THREE.MeshStandardMaterial({ color: 0x0e0b08, roughness: 1 }), { name: 'pav-door' }));
  grp.add(mesh(leaves, M.cedar, { name: 'pav-door-leaves' }));
  grp.add(crenellations([[wx0 + 0.5, pz0 - 1.3, wx0 + 0.5, pz1 + 1.3, wTop]], M.brick, 0.6));
  // pergolas (vine walks) on tier 1 and summit
  // vine arbours: two on tier 1 (in the beds) and the royal walk on the summit axis (Garden Party relief)
  const posts = [], rails = [], postBases = []; const vineSpots = []; const kerbs = [], pits = [];
  for (const z0 of [-48, 30]) {
    const tt = L.TIERS[1], yy = tt.y1 + L.SOIL_TOP, xs = [tt.xw + 6, tt.xw + 10], z1 = z0 + 18;
    for (let z = z0; z <= z1; z += 3) for (const x of xs) posts.push(box(x - 0.12, yy, z - 0.12, x + 0.12, yy + 2.8, z + 0.12));
    for (const x of xs) rails.push(box(x - 0.1, yy + 2.8, z0, x + 0.1, yy + 3.0, z1));
    for (let z = z0; z <= z1; z += 1.0) rails.push(box(xs[0] - 0.4, yy + 3.0, z - 0.05, xs[1] + 0.4, yy + 3.1, z + 0.05));
    vineSpots.push({ x0: xs[0], x1: xs[1], z0, z1, y: yy + 3.1, axis: 'z' });
  }
  { // summit arbour over the royal walk, x 17..31, posts at z = +-2.9 on the paving
    const yy = t.y1 + L.WALK, x0 = 20, x1 = 31, zs = [-2.9, 2.9];
    for (let x = x0; x <= x1 + 0.01; x += 3.5) for (const z of zs) { const sz = Math.sign(z), px = x - 0.12, pz = sz * 3.40; /* vine pit: 0.4 m of soil in a 4 cm brick kerb, clear of the 0.5 m post base */ kerbs.push(box(px - 0.24, yy, pz - 0.24, px + 0.24, yy + 0.07, pz - 0.2), box(px - 0.24, yy, pz + 0.2, px + 0.24, yy + 0.07, pz + 0.24), box(px - 0.24, yy, pz - 0.2, px - 0.2, yy + 0.07, pz + 0.2), box(px + 0.2, yy, pz - 0.2, px + 0.24, yy + 0.07, pz + 0.2)); pits.push(box(px - 0.2, yy, pz - 0.2, px + 0.2, yy + 0.03, pz + 0.2)); posts.push(box(x - 0.11, yy + 0.25, z - 0.11, x + 0.11, yy + 3.3, z + 0.11)); postBases.push(box(x - 0.25, yy, z - 0.25, x + 0.25, yy + 0.25, z + 0.25)); }
    for (const z of zs) rails.push(box(x0, yy + 3.3, z - 0.1, x1, yy + 3.5, z + 0.1));
    for (let x = x0; x <= x1 + 0.01; x += 0.9) rails.push(box(x - 0.05, yy + 3.5, zs[0] - 0.4, x + 0.05, yy + 3.6, zs[1] + 0.4));
    vineSpots.push({ x0, x1, z0: zs[0], z1: zs[1], y: yy + 3.6, axis: 'x' });
  }
  grp.add(mesh(posts.concat(rails), M.timber, { name: 'pergola' }));
  grp.add(mesh(postBases, M.limestone, { name: 'arbour-bases' }));
  grp.add(mesh(kerbs, M.brick, { name: 'vine-kerbs' })); grp.add(mesh(pits, M.soil, { name: 'vine-pits', cast: false }));
  return { grp, vineSpots };
}

/* ===================== SOUTHERN PALACE ===================== */
export function buildPalace(M) {
  const grp = new THREE.Group(); grp.name = 'palace'; const P = L.PALACE; const r = mulberry32(44);
  const walls = [], inner = [], merl = [], glaze = [], wells = [];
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
  const courts = [[95, 140], [150, 190], [200, 250], [262, 300], [310, 345], [352, 380]];
  for (const [cx0, cx1] of courts) {
    // north range
    const hN = 11 + r() * 5, hS = 12 + r() * 6;
    inner.push(box(cx0, 0, P.z0 + 3, cx1, hN, P.z0 + 40)); merl.push([cx0, P.z0 + 40, cx1, P.z0 + 40, hN]);
    inner.push(box(cx0, 0, P.z1 - 70, cx1, hS, P.z1 - 3)); merl.push([cx0, P.z1 - 70, cx1, P.z1 - 70, hS]);
    // roofscape: parapet rims, light-well courts (dark) and stair/roof rooms so the ranges don't read as slabs from the air
    for (const [z0, z1, hh] of [[P.z0 + 3, P.z0 + 40, hN], [P.z1 - 70, P.z1 - 3, hS]]) {
      inner.push(box(cx0, hh, z0, cx1, hh + 0.8, z0 + 0.6), box(cx0, hh, z1 - 0.6, cx1, hh + 0.8, z1), box(cx0, hh, z0, cx0 + 0.6, hh + 0.8, z1), box(cx1 - 0.6, hh, z0, cx1, hh + 0.8, z1));
      const nw = Math.max(1, Math.floor((cx1 - cx0) / 18));
      for (let k = 0; k < nw; k++) { const wx = cx0 + (k + 0.5) * (cx1 - cx0) / nw; const wz = (z0 + z1) / 2 + (r() - 0.5) * (z1 - z0) * 0.3; const ws = 5 + r() * 4; wells.push(box(wx - ws, hh - 3.5, wz - ws * 0.8, wx + ws, hh + 0.02, wz + ws * 0.8)); inner.push(box(wx - ws - 0.5, hh, wz - ws * 0.8 - 0.5, wx + ws + 0.5, hh + 0.5, wz - ws * 0.8), box(wx - ws - 0.5, hh, wz + ws * 0.8, wx + ws + 0.5, hh + 0.5, wz + ws * 0.8 + 0.5)); }
      if (r() < 0.7) { const rx = cx0 + 3 + r() * (cx1 - cx0 - 10); const rz = z0 + 2 + r() * (z1 - z0 - 8); inner.push(box(rx, hh, rz, rx + 5, hh + 2.8, rz + 5)); }
    }
    inner.push(box(cx1, 0, P.z0 + 3, cx1 + 8, 13, P.z1 - 3));
  }
  // throne room (south of the central court) with glazed facade facing the court
  inner.push(box(200, 0, 26, 252, 20, 70));
  glaze.push(box(200, 0.5, 25.2, 252, 19.5, 26.1));
  merl.push([200, 26, 252, 26, 20]);
  // palace service range south of the garden (stores, kitchens), between the river wall and the palace's south-west corner
  const svc = [], svcBit = [], slits = [];
  { const r = mulberry32(55); let x = -70;
    while (x < 60) { const w = Math.min(60 - x, 14 + r() * 10), h = 9 + r() * 2.2;
      inner.push(box(x, 0, 64, x + w, h, 92)); merl.push([x, 64, x + w, 64, h], [x, 92, x + w, 92, h]);
      if (x === -70) { merl.push([x, 64, x, 92, h]); for (let z = 65.5; z < 92; z += 3.5) inner.push(box(x - 0.25, 1.3, z - 0.3, x, h, z + 0.3)); svc.push(box(x - 0.35, 0.5, 64, x, 1.3, 92)); svcBit.push(box(x - 0.2, 0, 64, x, 0.5, 92)); inner.push(box(x - 0.45, h - 1.2, 64, x, h - 0.9, 92)); for (let z = 65.5 + 1.75; z < 90.5; z += 3.5) slits.push(box(x - 0.02, 6, z - 0.25, x + 0.01, 7.2, z + 0.25)); }
      for (let z = x + 1.5; z < x + w - 0.5; z += 3.5) inner.push(box(z - 0.3, 1.3, 63.75, z + 0.3, h, 64));
      svc.push(box(x, 0.5, 63.65, x + w, 1.3, 64)); svcBit.push(box(x, 0, 63.8, x + w, 0.5, 64));
      if (r() < 0.6) inner.push(box(x + 3, h, 70 + r() * 8, x + 8, h + 2.6, 82));
      wells.push(box(x + w * 0.3, h - 0.5, 74, x + w * 0.7, h + 0.02, 82)); x += w; }
    walls.push(box(-70, 0, 92, 66, 11.5, 95)); merl.push([-70, 95, 66, 95, 11.5]); }
  grp.add(mesh(walls, M.brick, { name: 'palace-walls' }));
  grp.add(mesh(inner, M.mud, { name: 'palace-inner' }));
  grp.add(mesh(svc, M.limestone, { name: 'service-socle' })); grp.add(mesh(svcBit, M.bitumen, { name: 'service-bitumen', cast: false }));
  grp.add(mesh(slits, new THREE.MeshStandardMaterial({ color: 0x1a140f, roughness: 1 }), { name: 'service-slits', cast: false, recv: false }));
  grp.add(mesh(glaze, M.throne, { name: 'throne-facade' }));
  grp.add(mesh(wells, M.gallery, { name: 'palace-wells', cast: false }));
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
  // outer (Nebuchadnezzar) wall enclosing the Northern Palace, from the river to the east, with a gate on the Processional Way
  { const W = L.WALL_OUT;
    for (const [a, b] of [[L.RIVER.xEast + 2, L.PROC.x - 14], [L.PROC.x + 14, L.MOAT.x1]]) {
      bw.push(box(a, 0, W.z - W.thick / 2, b, W.h, W.z + W.thick / 2)); merl.push([a, W.z - W.thick / 2, b, W.z - W.thick / 2, W.h]);
      for (let x = a + 4; x < b; x += 22) { bw.push(box(x - 4, 0, W.z - W.thick / 2 - 2.5, x + 4, W.towerH, W.z + W.thick / 2 + 0.5)); merl.push([x - 4, W.z - W.thick / 2 - 2.5, x + 4, W.z - W.thick / 2 - 2.5, W.towerH]); }
    }
    for (const sx of [-1, 1]) { bw.push(box(L.PROC.x + sx * 14 - 5, 0, W.z - 8, L.PROC.x + sx * 14 + 5, W.towerH + 3, W.z + 6)); merl.push([L.PROC.x + sx * 14 - 5, W.z - 8, L.PROC.x + sx * 14 + 5, W.z - 8, W.towerH + 3]); }
    // return of the outer wall south to the inner walls
    bw.push(box(L.MOAT.x1 - W.thick / 2, 0, W.z - W.thick / 2, L.MOAT.x1 + W.thick / 2, W.h, L.WALL_N2.z)); merl.push([L.MOAT.x1 + W.thick / 2, W.z, L.MOAT.x1 + W.thick / 2, L.WALL_N2.z, W.h]);
    for (let z = W.z + 20; z < L.WALL_N2.z - 4; z += 22) { bw.push(box(L.MOAT.x1 - W.thick / 2 - 0.5, 0, z - 4, L.MOAT.x1 + W.thick / 2 + 2.5, W.towerH, z + 4)); merl.push([L.MOAT.x1 + W.thick / 2 + 2.5, z - 4, L.MOAT.x1 + W.thick / 2 + 2.5, z + 4, W.towerH]); }
    // riverside wall continued north to the outer wall
    bw.push(box(L.RIVER.xEast + 2, 0, W.z, L.RIVER.xEast + 7, 10, L.WALL_N2.z)); merl.push([L.RIVER.xEast + 2, W.z, L.RIVER.xEast + 2, L.WALL_N2.z, 10]);
  }
  // riverside quay wall (Nabopolassar/Nebuchadnezzar baked brick in bitumen) and city wall along the river
  bw.push(box(L.RIVER.xEast - 3, L.RIVER.level - 2, L.WALL_N.z, L.RIVER.xEast, 0, 2400)); // quay wall; coping cut at the two drain outfalls
  for (const [a, b] of splitRun(L.WALL_N.z, 2400, L.CASCADE_Z.map((c) => [c, 0.45]))) bw.push(box(L.RIVER.xEast - 3, 0, a, L.RIVER.xEast, 0.6, b));
  bw.push(box(L.RIVER.xEast - 6, L.RIVER.level - 2, -2400, L.RIVER.xEast, 0.6, L.WALL_N.z));
  bw.push(box(L.RIVER.xWest, L.RIVER.level - 2, -2400, L.RIVER.xWest + 3, 0.6, 2400));
  // riverside city wall north of the garden & south of it (low, towered), leaving the garden front open to the river
  // closing wall from the river wall to the garden's south flank, and a corner tower at its head
  bw.push(box(L.RIVER.xEast + 2, 0, 60.2, L.TIERS[0].xw, 9, 62)); merl.push([L.RIVER.xEast + 2, 61.1, L.TIERS[0].xw, 61.1, 9]);
  bw.push(box(L.RIVER.xEast + 0.5, 0, 60.2, L.RIVER.xEast + 9, 14, 68)); merl.push([L.RIVER.xEast + 0.5, 60.2, L.RIVER.xEast + 0.5, 68, 14], [L.RIVER.xEast + 0.5, 60.2, L.RIVER.xEast + 9, 60.2, 14], [L.RIVER.xEast + 0.5, 68, L.RIVER.xEast + 9, 68, 14], [L.RIVER.xEast + 9, 60.2, L.RIVER.xEast + 9, 68, 14]);
  // low quay breastwork in front of the service range (keeps the garden's river front open to the river, as the Diodoran theatre requires)
  bw.push(box(L.RIVER.xEast + 2, 0, 68, L.RIVER.xEast + 3.4, 2.0, 150)); merl.push([L.RIVER.xEast + 2.7, 68, L.RIVER.xEast + 2.7, 150, 2.0]);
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
  grp.add(mesh([box(gx - L.PROC.half, 0.01, pz0, gx + L.PROC.half, 0.08, L.BRIDGE_Z + L.PROC.half), box(L.RIVER.xEast, 0.012, L.BRIDGE_Z - L.PROC.half, gx - L.PROC.half, 0.082, L.BRIDGE_Z + L.PROC.half)], pav, { cast: false, name: 'proc-paving' }));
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
  // two lateral flights against the south face, rising from the corners towards the central stair
  for (const sx of [-1, 1]) for (let k = 0; k < 44; k++) { const t = k / 44, xa = x + sx * (44 - 35 * t), xb = x + sx * 9; g.push(box(Math.min(xa, xb), 0, z + 45.5, Math.max(xa, xb), 33 * (t + 1 / 44), z + 51.5)); }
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
  // far houses: plain blocks; near houses (< 700 m from the garden): courtyard houses with parapet rim & doorway
  const unitBox = (x0, y0, z0, x1, y1, z1, shade) => { const g = box(x0, y0, z0, x1, y1, z1).toNonIndexed(); const n = g.attributes.position.count; g.setAttribute('color', new THREE.Float32BufferAttribute(new Array(n * 3).fill(shade), 3)); return g; };
  const ringParts = [unitBox(0, 0, 0, 1, 1, 0.3, 1), unitBox(0, 0, 0.7, 1, 1, 1, 1), unitBox(0, 0, 0.3, 0.3, 1, 0.7, 1), unitBox(0.7, 0, 0.3, 1, 1, 0.7, 1), unitBox(0.3, 0, 0.3, 0.7, 0.02, 0.7, 0.62),
    unitBox(0, 1, 0, 1, 1.07, 0.035, 0.92), unitBox(0, 1, 0.965, 1, 1.07, 1, 0.92), unitBox(0, 1, 0.035, 0.035, 1.07, 0.965, 0.92), unitBox(0.965, 1, 0.035, 1, 1.07, 0.965, 0.92),
    unitBox(0.44, 0, -0.012, 0.56, 0.42, 0.001, 0.12)];
  const ringGeo = mergeGeometries(ringParts.map((g) => { g.deleteAttribute('uv'); return g; })); ringGeo.translate(-0.5, 0, -0.5);
  const blockGeo = mergeGeometries([unitBox(0, 0, 0, 1, 1, 1, 1), unitBox(0, 1, 0, 1, 1.07, 0.035, 0.92), unitBox(0, 1, 0.965, 1, 1.07, 1, 0.92), unitBox(0, 1, 0.035, 0.035, 1.07, 0.965, 0.92), unitBox(0.965, 1, 0.035, 1, 1.07, 0.965, 0.92), unitBox(0.6, 1, 0.55, 0.92, 1.38, 0.92, 0.95)].map((g) => { g.deleteAttribute('uv'); return g; })); blockGeo.translate(-0.5, 0, -0.5);
  const farGeo = new THREE.BoxGeometry(1, 1, 1); farGeo.translate(0, 0.5, 0);
  const houseMat = M.mud.clone(); houseMat.vertexColors = true; if (M.mud.onBeforeCompile) { houseMat.onBeforeCompile = M.mud.onBeforeCompile; houseMat.customProgramCacheKey = () => 'houses-vc'; }
  const near = [], mid = [], far = [];
  houses.forEach((hh) => { const [x, z, w, dd] = hh; const dist = Math.hypot(x + w / 2, z + dd / 2); (dist < 700 ? (w > 10 && dd > 10 ? near : mid) : far).push(hh); });
  const d = new THREE.Object3D(); const c = new THREE.Color();
  const palette = [[0.86, 0.76, 0.6], [0.8, 0.68, 0.5], [0.9, 0.84, 0.72], [0.74, 0.62, 0.46], [0.88, 0.8, 0.66]];
  const mk = (list, geo, mat, name) => {
    const im = new THREE.InstancedMesh(geo, mat, list.length);
    list.forEach(([x, z, w, dd, h], i) => {
      d.position.set(x + w / 2, 0, z + dd / 2); d.scale.set(w, h, dd); d.rotation.set(0, r() < 0.5 ? 0 : Math.PI, 0); d.updateMatrix(); im.setMatrixAt(i, d.matrix);
      const p = palette[Math.floor(r() * palette.length)]; const v = 0.9 + r() * 0.2; im.setColorAt(i, c.setRGB(p[0] * v * 1.12, p[1] * v * 1.12, p[2] * v * 1.12));
    });
    im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; im.name = name; return im;
  };
  const im = new THREE.Group(); im.name = 'houses';
  im.add(mk(near, ringGeo, houseMat, 'houses-court'), mk(mid, blockGeo, houseMat, 'houses-block'), mk(far, farGeo, M.mud, 'houses-far'));
  return { mesh: im, palmSpots, houses };
}

/* ===================== Bridge on boat-shaped piers (Herodotus 1.186; Diodorus 2.8) ===================== */
export function buildBridge(M) {
  const g = []; const z = L.BRIDGE_Z;
  const sh = new THREE.Shape(); sh.moveTo(0, -10.5); sh.lineTo(4.5, -5.5); sh.lineTo(4.5, 6.5); sh.lineTo(0, 10.5); sh.lineTo(-4.5, 6.5); sh.lineTo(-4.5, -5.5); sh.closePath();
  for (let x = L.RIVER.xWest + 12; x < L.RIVER.xEast - 6; x += 18) {
    const pg = new THREE.ExtrudeGeometry(sh, { depth: 2 - (L.RIVER.level - 2), bevelEnabled: false }); pg.rotateX(-Math.PI / 2); pg.translate(x, L.RIVER.level - 2, z); g.push(pg);
  }
  const deck = [box(L.RIVER.xWest, 2, z - 2.5, L.RIVER.xEast, 2.6, z + 2.5)];
  const grp = new THREE.Group(); grp.add(mesh(g, M.brickFar, { name: 'bridge-piers' })); grp.add(mesh(deck, M.timber, { name: 'bridge-deck' })); return grp;
}

/* ===================== Water stair (cascade of shadufs) + aqueduct ===================== */
export function buildWaterStair(M) {
  // Shaduf stair on the north flank. basins[0] = the river itself; basins[k] = brick tank on platform k.
  const W = L.WATERSTAIR; const g = [], bit = [], basins = [], water = [], rims = [];
  basins.push({ x: W.x0 - 1.6, y: L.RIVER.level, z: W.z + 2.4, river: true });
  for (let k = 1; k <= W.stages; k++) {
    const x = W.x0 + k * W.dx; const y = W.y1 + (k - 1) * W.dy;
    g.push(box(x - 2.3, k === 1 ? -0.2 : 0, W.z - 4, x + 2.3, y, W.z + 4));          // stepped platform
    bit.push(box(x - 2.3, 0, W.z - 4.12, x + 2.3, Math.min(y, 0.6), W.z - 4), box(x - 2.3, 0, W.z + 4, x + 2.3, Math.min(y, 0.6), W.z + 4.12));
    rims.push(box(x - 1.95, y - 0.05, W.z + 1.15, x + 1.95, y + 0.55, W.z + 1.4), box(x - 1.95, y - 0.05, W.z + 3.4, x + 1.95, y + 0.55, W.z + 3.65), box(x - 1.95, y - 0.05, W.z + 1.15, x - 1.7, y + 0.55, W.z + 3.65), box(x + 1.7, y - 0.05, W.z + 1.15, x + 1.95, y + 0.55, W.z + 3.65)); // brick basin rim
    bit.push(box(x - 1.7, y + 0.55, W.z + 1.4, x + 1.7, y + 0.6, W.z + 1.46), box(x - 1.7, y + 0.55, W.z + 3.34, x + 1.7, y + 0.6, W.z + 3.4)); // bitumen lining lip
    basins.push({ x, y: y + 0.45, z: W.z + 2.4 });
  }
  // workers' stair: a continuous flight up the north face of the platforms (a diagonal leading line)
  const fl = [], wsBit = [], wsStone = [], wsNiche = [];
  for (let k = 2; k <= W.stages; k++) {
    const xa = W.x0 + (k - 1) * W.dx - 2.3, xb = W.x0 + k * W.dx - 2.3, ya = W.y1 + (k - 2) * W.dy, yb = W.y1 + (k - 1) * W.dy; const n = 15;
    for (let i = 0; i < n; i++) fl.push(box(xa + (i / n) * (xb - xa), 0, W.z - 5.3, xb, ya + ((i + 1) / n) * (yb - ya), W.z - 4));
    fl.push(box(xa, 0, W.z - 5.55, xb, ya + 0.9, W.z - 5.3).translate(0, 0, 0)); // low outer kerb wall
    // articulate the tall north face: buttress strips, bitumen footing, limestone socle, blind niches on the high stages
    const zf = W.z - 5.55, top = ya + 0.9;
    wsBit.push(box(xa, 0, zf - 0.12, xb, 0.6, zf));
    wsStone.push(box(xa, 0.6, zf - 0.2, xb, 1.45, zf));
    for (const bx of [xa + 0.35, xb - 0.35]) if (top > 2.2) fl.push(box(bx - 0.3, 1.45, zf - 0.25, bx + 0.3, top, zf));
    if (top > 7) {
      const cx = (xa + xb) / 2, n0 = 2.4, n1 = Math.min(top - 1.4, 6.2);
      wsNiche.push(box(cx - 1.0, n0, zf - 0.02, cx + 1.0, n1, zf)); // shadowed niche back
      fl.push(box(cx - 1.3, n0 - 0.2, zf - 0.45, cx - 1.0, n1 + 0.3, zf), box(cx + 1.0, n0 - 0.2, zf - 0.45, cx + 1.3, n1 + 0.3, zf), box(cx - 1.3, n1, zf - 0.45, cx + 1.3, n1 + 0.3, zf));
      wsStone.push(box(cx - 1.4, n0 - 0.25, zf - 0.5, cx + 1.4, n0, zf));
    }
  }
  g.push(...fl);
  // short spill channel from each tank down to the next platform's tank is implicit (shaduf lifts it);
  // head tank spills into a bitumen-lined channel on a solid feeder wall built against the north flank
  const head = basins[W.stages]; const cy = head.y - 0.25; const C = L.CISTERN;
  const fw = [], ch = [], fwMerl = [], fwBit = [], fwStone = [];
  // ramp block linking the head platform to the feeder wall
  fw.push(box(head.x - 2.3, 0, W.z + 4, head.x + 2.3, cy - 0.3, -60));
  { // feeder wall (3.6 m thick) carried on tall arches like an aqueduct, string course and merlons on the crown
    const fx0 = head.x + 2.3, fx1 = C.x0 + 4.4, len = fx1 - fx0;
    // solid mass (Mesopotamian, not a Roman arcade): low culverts at the foot, buttress strips, bitumen plinth, limestone socle, string course
    const fsh = arcadeShape(len, cy - 0.3, 0, { archW: 3.0, archH: 4.2, spacing: 9 }); const fcx = (fx0 + fx1) / 2;
    fw.push(placeWall(fsh, 3.6, fcx, 0, -63.6, 0, -1));
    for (let x = fx0 + 1.5; x < fx1 - 1; x += 3) fw.push(box(x - 0.3, fsh.userData.centres.some((c) => Math.abs(fcx - c - x) < 2.0 || Math.abs(fcx + c - x) < 2.0) ? 5.1 : 0.6, -63.85, x + 0.3, cy - 1.0, -63.6));
    { // culverts are blind relieving arches: brick infill set 0.5 m back; plinth stops at each opening
      const ox = [...new Set(fsh.userData.centres.flatMap((c) => [fcx - c, fcx + c]))].sort((p, q) => p - q);
      for (const x of ox) fw.push(box(x - 1.5, 0, -63.1, x + 1.5, 4.2, -60.0));
      let a0 = fx0; for (const x of ox) { if (x - 1.5 > a0) fwBit.push(box(a0, 0, -63.72, x - 1.5, 0.6, -63.6)); a0 = x + 1.5; } if (a0 < fx1) fwBit.push(box(a0, 0, -63.72, fx1, 0.6, -63.6)); for (const x of ox) fwBit.push(box(x - 1.5, 0, -63.22, x + 1.5, 0.6, -63.1)); // the footing also runs across each blind culvert's infill
    }
    fwStone.push(box(fx0, 4.4, -63.95, fx1, 5.1, -63.6));
    fw.push(box(fx0, cy - 1.0, -63.95, fx1, cy - 0.6, -63.6));
    fwMerl.push([head.x - 1.0, -63.4, C.x0 + 4, -63.4, cy + 0.35]);
  }
  // channel on the crown: bitumen lining + brick cheeks, then a right-angle turn south into the cistern
  ch.push(box(head.x - 1.0, cy - 0.3, -63.2, C.x0 + 4, cy - 0.2, -60.4));
  fw.push(box(head.x - 1.0, cy - 0.3, -63.6, C.x0 + 4, cy + 0.35, -63.2), box(head.x - 1.0, cy - 0.3, -60.4, C.x0 + 1.5, cy + 0.35, -60.0));
  water.push([head.x - 1.0, -63.2, C.x0 + 4, -60.4, cy - 0.05]);
  // cistern on the summit (raised brick tank, bitumen lined)
  const ty = L.TIERS[4].y1 + L.WALK, top = cy - 0.1;
  fw.push(box(C.x0, ty, C.z0, C.x1, top, C.z0 + 0.5), box(C.x0, ty, C.z1 - 0.5, C.x1, top, C.z1), box(C.x0, ty, C.z0, C.x0 + 0.5, top, C.z1), box(C.x1 - 0.5, ty, C.z0, C.x1, top, C.z1));
  ch.push(box(C.x0 + 0.5, ty, C.z0 + 0.5, C.x1 - 0.5, ty + 0.1, C.z1 - 0.5));
  ch.push(box(C.x0 + 1.5, cy - 0.3, -60.4, C.x0 + 4, cy - 0.2, C.z0 + 0.5)); // inflow through the parapet
  fw.push(box(C.x0 + 1.1, cy - 0.3, -60.4, C.x0 + 1.5, cy + 0.35, C.z0 + 0.5), box(C.x0 + 4, cy - 0.3, -60.4, C.x0 + 4.4, cy + 0.35, C.z0 + 0.5));
  water.push([C.x0 + 1.5, -60.4, C.x0 + 4, C.z0 + 0.5, cy - 0.05], [C.x0 + 0.5, C.z0 + 0.5, C.x1 - 0.5, C.z1 - 0.5, top - 0.15]);
  const grp = new THREE.Group();
  grp.add(mesh(g, M.brick, { name: 'waterstair' })); grp.add(mesh(rims, M.paving, { name: 'basin-rims' })); grp.add(mesh(bit.concat(ch), M.bitumen, { name: 'basins' })); grp.add(mesh(fw, M.brick, { name: 'feeder-wall' })); grp.add(crenellations(fwMerl, M.brick, 0.6)); grp.add(mesh(fwBit, M.bitumen, { name: 'feeder-bitumen', cast: false })); grp.add(mesh(wsBit, M.bitumen, { name: 'ws-bitumen', cast: false })); grp.add(mesh(wsStone, M.limestone, { name: 'ws-stone' })); grp.add(mesh(wsNiche, M.brick, { name: 'ws-niches', cast: false })); /* blind niche: brick back in the frame's shadow (M.gallery read as open doorways) */ grp.add(mesh(fwStone, M.limestone, { name: 'feeder-stone' }));
  return { grp, basins, top: cy, water, cistern: { y: top - 0.15, outlet: { x: C.x0, z: C.z1 - 1.2 } } };
}

/* ===================== NORTHERN PALACE (outside Imgur-Enlil, between river & Processional Way) ===================== */
export function buildNorthPalace(M) {
  const P = L.NPALACE; const r = mulberry32(77); const walls = [], inner = [], merl = []; const H = 16, th = 5;
  const ring = [[P.x0, P.z0, P.x1, P.z0], [P.x1, P.z0, P.x1, P.z1], [P.x1, P.z1, P.x0, P.z1], [P.x0, P.z1, P.x0, P.z0]];
  for (const [x0, z0, x1, z1] of ring) {
    walls.push(box(Math.min(x0, x1) - th / 2, 0, Math.min(z0, z1) - th / 2, Math.max(x0, x1) + th / 2, H, Math.max(z0, z1) + th / 2)); merl.push([x0, z0, x1, z1, H]);
    const len = Math.hypot(x1 - x0, z1 - z0); const n = Math.floor(len / 18);
    for (let k = 0; k <= n; k++) { const t = k / n; const x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t; walls.push(box(x - 2.4, 0, z - 2.4, x + 2.4, H + 3, z + 2.4)); merl.push([x - 2.4, z - 2.4, x + 2.4, z - 2.4, H + 3], [x - 2.4, z + 2.4, x + 2.4, z + 2.4, H + 3]); }
  }
  for (let x = P.x0 + 12; x < P.x1 - 30; x += 52) {
    const w = 34 + r() * 8, h1 = 10 + r() * 5, h2 = 11 + r() * 6;
    inner.push(box(x, 0, P.z0 + 4, x + w, h1, P.z0 + 42)); merl.push([x, P.z0 + 42, x + w, P.z0 + 42, h1]);
    inner.push(box(x, 0, P.z1 - 46, x + w, h2, P.z1 - 4)); merl.push([x, P.z1 - 46, x + w, P.z1 - 46, h2]);
  }
  const grp = new THREE.Group(); grp.name = 'north-palace';
  grp.add(mesh(walls, M.brickFar || M.brick, { name: 'npalace-walls' })); grp.add(mesh(inner, M.mud, { name: 'npalace-inner' })); grp.add(crenellations(merl, M.brick, 1.0));
  grp.add(mesh([box(P.x0, 0.02, P.z0, P.x1, 0.06, P.z1)], M.paving, { cast: false, name: 'npalace-paving' }));
  return grp;
}
