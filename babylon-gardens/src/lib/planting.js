// Planting plan for the terraces, the summit "mountain" garden, the river bar and the countryside.
// Trees go only inside layout bedRects(i), on the soil surface y1 + SOIL_TOP, with Poisson-style spacing and
// margins so trunks stay >= 0.8 m from bed edges and crowns overhang the parapet / walks only a little.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import * as L from './layout.js';
import * as V from './vegetation.js';
import { mulberry32 } from './rng.js';
import { mudbarPoint } from './fauna.js';

const PALM_R = 2.6; // spacing radius of a date-palm crown at scale 1 (fronds are high, so margins use the trunk)

export function buildPlanting(scene, { M, pav, city }) {
  const R = mulberry32(2024);
  const groups = Object.fromEntries(Object.keys(V.SPECIES).map((k) => [k, []]));
  const palmSpots = [], palmFar = [], reedSpots = [], barReeds = [], vineSpots = [], ridges = [], tubs = [];
  const rnd = (a, b) => a + R() * (b - a);
  const pergolas = (pav && pav.vineSpots) || [];
  const keepOut = pergolas.map((s) => [Math.min(s.x0, s.x1) - 1.2, s.z0 - 1.2, Math.max(s.x0, s.x1) + 1.2, s.z1 + 1.2]);
  keepOut.push([L.PAVILION.x0 - 0.5, L.PAVILION.z0 - 0.5, L.PAVILION.x1 + 4.5, L.PAVILION.z1 + 0.5]);
  const inRect = (x, z, [a, b, c, d], m = 0) => x > a - m && x < c + m && z > b - m && z < d + m;

  /* ---- Poisson-style filling of one bed ---- */
  // mix: [{ k: species | 'palm', w: weight, s: [min, max] }]; ov: allowed crown overhang [west, east, z-sides] in m
  function fillBed(rect, y, mix, placed, { tries = 1.0, spacing = 0.78, ov = [1.2, 1.2, 1.0] } = {}) {
    const [x0, z0, x1, z1] = rect; const area = (x1 - x0) * (z1 - z0); const W = mix.reduce((a, m) => a + m.w, 0);
    for (let k = 0; k < area * tries; k++) {
      let u = R() * W, sp = mix[0]; for (const m of mix) { if ((u -= m.w) <= 0) { sp = m; break; } }
      const s = rnd(sp.s[0], sp.s[1]); const palm = sp.k === 'palm';
      const rc = (palm ? PALM_R : V.CROWN_R[sp.k]) * s; const rm = palm ? 0 : rc;
      const mW = Math.max(palm ? 1.2 : 0.8, rm - ov[0]), mE = Math.max(palm ? 1.2 : 0.8, rm - ov[1]), mZ = Math.max(palm ? 1.2 : 0.8, rm - ov[2]);
      if (x1 - x0 < mW + mE || z1 - z0 < 2 * mZ) continue;
      const x = x0 + mW + R() * (x1 - x0 - mW - mE), z = z0 + mZ + R() * (z1 - z0 - 2 * mZ);
      if (keepOut.some((q) => inRect(x, z, q, rm * 0.6))) continue;
      if (L.CASCADE_Z.some((c) => Math.abs(z - c) < (palm ? 2.2 : rc + 1.6))) continue; // keep crowns off the chutes
      if (placed.some((q) => Math.hypot(q.x - x, q.z - z) < (q.rc + rc) * spacing)) continue;
      placed.push({ x, z, rc });
      if (palm) palmSpots.push({ x, y, z, s }); else groups[sp.k].push({ x, y, z, s });
    }
  }
  // understorey: herbs, aromatic grey herbs and shrubs in the gaps between trunks (earth stays visible)
  function underplant(rect, y, placed, density = 0.16) {
    const [x0, z0, x1, z1] = rect; const n = (x1 - x0) * (z1 - z0) * density;
    for (let k = 0; k < n; k++) {
      const x = rnd(x0 + 0.5, x1 - 0.5), z = rnd(z0 + 0.5, z1 - 0.5);
      if (keepOut.some((q) => inRect(x, z, q, -0.8)) || placed.some((q) => Math.hypot(q.x - x, q.z - z) < 1.2)) continue;
      const u = R(); (u < 0.45 ? groups.herb : u < 0.75 ? groups.herbGrey : groups.shrub).push({ x, y, z, s: rnd(0.7, 1.1) });
    }
  }
  // irrigation basins: low earth ridges outlining a rectangle, planted with herbs / vegetables at 0.8 m pitch
  function herbBasins(x0, z0, x1, z1, y, cell = 3.2) {
    const nx = Math.max(1, Math.round((x1 - x0) / cell)), nz = Math.max(1, Math.round((z1 - z0) / cell)); const dx = (x1 - x0) / nx, dz = (z1 - z0) / nz;
    for (let i = 0; i <= nx; i++) ridges.push([x0 + i * dx, z0, x0 + i * dx, z1, y]);
    for (let j = 0; j <= nz; j++) ridges.push([x0, z0 + j * dz, x1, z0 + j * dz, y]);
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
      const kind = R(); const g = kind < 0.5 ? groups.herb : kind < 0.85 ? groups.herbGrey : groups.shrub;
      for (let x = x0 + i * dx + 0.55; x < x0 + (i + 1) * dx - 0.3; x += 0.8) for (let z = z0 + j * dz + 0.55; z < z0 + (j + 1) * dz - 0.3; z += 0.8) if (R() < 0.85) g.push({ x: x + (R() - 0.5) * 0.15, y, z: z + (R() - 0.5) * 0.15, s: g === groups.shrub ? 0.5 : rnd(0.65, 0.95) });
    }
  }

  /* ---- terraces 0-3: orchard, fruit trees, palms and cypress ---- */
  const MIX = [
    [{ k: 'pomegranate', w: 0.4, s: [0.8, 1.1] }, { k: 'quince', w: 0.18, s: [0.8, 1.1] }, { k: 'fig', w: 0.15, s: [0.7, 0.85] }, { k: 'almond', w: 0.05, s: [0.8, 1] }, { k: 'olive', w: 0.14, s: [0.85, 1.05] }, { k: 'pomegranate', w: 0.08, s: [0.8, 1.0] }], // no palms: keeps the s4 foreground clear
    [{ k: 'fig', w: 0.3, s: [0.7, 0.9] }, { k: 'pomegranate', w: 0.28, s: [0.85, 1.15] }, { k: 'tamarisk', w: 0.12, s: [0.8, 1.1] }, { k: 'olive', w: 0.1, s: [0.85, 1.1] }, { k: 'quince', w: 0.12, s: [0.85, 1.1] }, { k: 'almond', w: 0.08, s: [0.8, 1] }],
    [{ k: 'palm', w: 0.55, s: [0.55, 0.95] }, { k: 'fig', w: 0.2, s: [0.7, 0.85] }, { k: 'quince', w: 0.1, s: [0.85, 1.05] }, { k: 'pomegranate', w: 0.1, s: [0.85, 1.05] }, { k: 'almond', w: 0.05, s: [0.8, 1] }],
    [{ k: 'palm', w: 0.5, s: [0.55, 1.0] }, { k: 'cypress', w: 0.3, s: [0.8, 1.1] }, { k: 'pomegranate', w: 0.1, s: [0.85, 1.1] }, { k: 'olive', w: 0.1, s: [0.85, 1.05] }],
  ];
  for (let i = 0; i < 4; i++) {
    const t = L.TIERS[i]; const y = t.y1 + L.SOIL_TOP; const placed = [];
    for (const rect of L.bedRects(i)) {
      const [x0, z0, x1, z1] = rect;
      // lowest tier: kitchen-garden basins of herbs and vegetables (Merodach-baladan list) beside the stair
      if (i === 0 && Math.abs(z0 + z1) / 2 < 15) {
        const zb = z0 < 0 ? [z0 + 0.3, z1 - 0.4] : [z0 + 0.4, z1 - 0.3];
        herbBasins(x0 + 0.4, zb[0], x0 + 7.6, zb[1], y);
        fillBed([x0 + 8, z0, x1, z1], y, MIX[i], placed);
      } else fillBed(rect, y, MIX[i], placed);
      underplant(rect, y, placed);
      // myrtle / box clumps along the walk edge
      for (let z = z0 + 1; z < z1 - 1; z += rnd(2.2, 3.4)) if (R() < 0.55) groups.hedge.push({ x: x1 - 0.55, y, z, s: rnd(0.75, 1.0) });
    }
  }

  /* ---- summit: the 'mountain' garden ---- */
  {
    const t = L.TIERS[4]; const y = t.y1 + L.SOIL_TOP; const walkY = t.y1 + L.WALK; const placed = [];
    const beds = L.bedRects(4);
    // the beds flanking the processional axis, framed by the s5 camera (looking east from x ~12-16)
    for (const sg of [-1, 1]) {
      const bed = beds.find((b) => (sg > 0 ? b[1] >= 5 && b[1] < 6 : b[3] <= -5 && b[3] > -6) && b[0] < 20);
      if (!bed) continue; const [x0, , x1] = bed;
      // inner row at |z| ~9: junipers and cypresses (foliage to the ground)
      let k = 0; for (let x = x0 + 1.6; x < x1 - 2.5; x += rnd(2.8, 3.4), k++) {
        const z = sg * (x > 22 ? rnd(6.8, 7.2) : rnd(8.6, 9.4)); const sp = k % 3 === 1 ? 'cypress' : 'juniper'; const s = sp === 'cypress' ? rnd(0.68, 0.82) : rnd(0.75, 0.88);
        groups[sp].push({ x, y, z, s }); placed.push({ x, z, rc: V.CROWN_R[sp] * s });
      }
      // outer row at |z| 12-14: cedars and pines
      k = sg > 0 ? 1 : 0; for (let x = x0 + 2.8; x < x1 - 1.5; x += rnd(5.2, 6.2), k++) {
        const z = sg * rnd(12.3, 13.8); const sp = k % 2 ? 'pine' : 'cedar'; const s = sp === 'cedar' ? rnd(0.68, 0.8) : rnd(0.75, 0.9);
        groups[sp].push({ x, y, z, s }); placed.push({ x, z, rc: V.CROWN_R[sp] * s * 0.7 });
      }
      // at the far end of the walk, framing the pavilion in the narrow s5 lens (fov 20, ~ +-5 m at x 26): a cypress pair
      // on the bed lip, pomegranate standards in square brick-kerbed tree pits on the walk edge (tree pits along walks
      // are attested in Neo-Assyrian / Achaemenid gardens) and a low myrtle hedge. The royal walk |z| < 2.5 and the
      // arbour posts (z +-2.9) stay clear; the pits stand outboard of the posts at |z| 4.6.
      groups.cypress.push({ x: x1 - 0.9, y: walkY, z: sg * 4.9, s: 0.7, rot: sg > 0 ? 0.4 : 2.1 }); placed.push({ x: x1 - 0.9, z: sg * 4.9, rc: 0.9 });
      // the +z middle tub sits east of the gardener working the bed at (24.6, 5.0); the priest stands at (29.3, 3.75)
      for (const x of sg > 0 ? [21.5, 26.2, 28.0] : [21.5, 25, 28.5]) {
        const tz = sg > 0 && x > 27 ? 4.75 : 4.6;
        tubs.push({ x, z: sg * tz }); groups.pomegranate.push({ x, y: walkY + 0.3, z: sg * tz, s: 0.55, tilt: 0.02, autumn: false, tint: [1.05, 1.0, 0.9] });
      }
      for (let x = 22.2; x < x1 - 1.6; x += 1.25) groups.hedge.push({ x: x + (R() - 0.5) * 0.3, y: walkY, z: sg * 5.3, s: 0.5 + R() * 0.08 });
      // herb basins between the walk and the trees
      const za = sg > 0 ? 5.85 : -6.75, zb = sg > 0 ? 6.75 : -5.85;
      herbBasins(x0 + 0.5, za, 22, zb, y, 2.6);
      for (let x = x0 + 1.4; x < 21; x += 2.7) groups.hedge.push({ x, y, z: sg * 7.6, s: 0.7 });
      fillBed([x0, sg > 0 ? 15 : bed[1], x1, sg > 0 ? bed[3] : -15], y, [{ k: 'oak', w: 0.4, s: [0.7, 0.85] }, { k: 'almond', w: 0.3, s: [0.8, 1] }, { k: 'juniper', w: 0.3, s: [0.8, 1] }], placed, { ov: [1.5, 1.5, 1.5] });
    }
    const MOUNT = [{ k: 'cedar', w: 0.2, s: [0.7, 0.95] }, { k: 'pine', w: 0.2, s: [0.75, 1.0] }, { k: 'cypress', w: 0.18, s: [0.75, 1.0] }, { k: 'juniper', w: 0.15, s: [0.8, 1.05] }, { k: 'oak', w: 0.12, s: [0.75, 0.95] }, { k: 'palm', w: 0.08, s: [0.7, 0.9] }, { k: 'almond', w: 0.04, s: [0.8, 1] }, { k: 'olive', w: 0.03, s: [0.85, 1] }];
    for (const rect of beds) {
      const flank = Math.min(Math.abs(rect[1]), Math.abs(rect[3])) < 6 && rect[0] < 20;
      if (!flank) fillBed(rect, y, MOUNT, placed, { ov: [1.5, 1.5, 1.2] });
      underplant(rect, y, placed, flank ? 0.1 : 0.14);
    }
  }

  /* ---- trailing grapevine and caper over the parapets ---- */
  for (const t of L.TIERS) {
    const nx = L.TIERS[t.i + 1]; const vy = t.y1 + L.PARAPET + 0.08;
    const kindAt = (s) => (Math.sin(s * 0.11 + t.i * 1.7) + (R() - 0.5) * 0.8 > 0 ? 'grape' : 'caper');
    const vlen = (kind) => (kind === 'caper' ? 0.6 + R() * 0.6 : 1.6 + R() * 3.1); // caper hangs in short rounded clumps
    for (let z = -t.zh + 1.5; z < t.zh - 1.5; z += 1.4 + R() * 1.6) {
      if (Math.abs(z) < 5.5 || L.CASCADE_Z.some((c) => Math.abs(z - c) < 3.0) || R() < 0.18) continue;
      const kind = kindAt(z); vineSpots.push({ x: t.xw - 0.08, y: vy, z: z + (R() - 0.5) * 0.6, ry: -Math.PI / 2 + (R() - 0.5) * 0.5, len: vlen(kind), kind });
    }
    // flank parapets: only along each tier's exposed run; none on the north flank where the feeder wall stands (x > -36)
    const xe = nx ? nx.xw : t.xe;
    for (const sgn of [-1, 1]) for (let x = t.xw + 1.5; x < xe - 1.5; x += 1.4 + R() * 1.6) {
      if (R() < 0.3 || (sgn < 0 && x > -36)) continue;
      const kind = kindAt(x + 50 * sgn); vineSpots.push({ x, y: vy, z: sgn * (t.zh + 0.08), ry: (sgn > 0 ? 0 : Math.PI) + (R() - 0.5) * 0.5, len: kind === 'caper' ? vlen(kind) : 1.4 + R() * 3.2, kind });
    }
  }

  /* ---- promenade palms: none north of z -28, keeping the s3 view of the water stair and the s4 camera path clear ---- */
  for (let z = -100; z < 150; z += 14) {
    const zz = z + R() * 3;
    if (Math.abs(zz) < 10 || L.CASCADE_Z.some((c) => Math.abs(zz - c) < 6) || zz < -28) continue;
    palmSpots.push({ x: -79, y: 0, z: zz, s: 0.65 + R() * 0.45 });
  }

  /* ---- the low-water mud bar: reeds and tamarisk on its west half, camelthorn scrub ---- */
  for (let u = 0.02; u < 0.97; u += 0.0065) {
    const n = 2 + (R() < 0.5 ? 1 : 0);
    for (let k = 0; k < n; k++) { const w = -0.25 - R() * 0.62; const p = mudbarPoint(u, w); if (p.y < L.RIVER.level - 0.25) continue; barReeds.push({ x: p.x + (R() - 0.5) * 0.8, y: p.y - 0.15, z: p.z + (R() - 0.5) * 0.8, s: rnd(0.75, 1.05) }); }
  }
  for (const [u, w] of [[0.05, -0.3], [0.09, 0.05], [0.16, -0.45], [0.31, -0.35]]) { const p = mudbarPoint(u, w); groups.tamarisk.push({ x: p.x, y: p.y - 0.1, z: p.z, s: rnd(0.8, 1.05), autumn: false, tint: [1.1, 1.05, 0.95] }); }
  for (let k = 0; k < 10; k++) { const p = mudbarPoint(rnd(0.05, 0.6), rnd(-0.2, 0.25)); groups.shrub.push({ x: p.x, y: p.y - 0.15, z: p.z, s: rnd(0.4, 0.65), tint: [0.92, 0.95, 0.68] }); }
  // reed beds on the silt shelves north of the city (natural-looking banks beyond the walls)
  const wallLines = [L.WALL_OUT ? L.WALL_OUT.z : -345, L.WALL_N2.z];
  for (let z = -900; z < L.WALL_N.z - 25; z += 1.2) {
    if (wallLines.some((wz) => Math.abs(z - wz) < 9)) continue;
    if (R() < 0.8) reedSpots.push({ x: L.RIVER.xEast - 6 - 1 - R() * 3, y: L.RIVER.level - 0.2, z: z + R(), s: rnd(0.75, 1.05) });
    if (R() < 0.8) reedSpots.push({ x: L.RIVER.xWest + 3 + 1 + R() * 3, y: L.RIVER.level - 0.2, z: z + R(), s: rnd(0.75, 1.05) });
  }

  /* ---- countryside: riparian 'tugai' clumps of Euphrates poplar, tamarisk and scrub; date groves ---- */
  const NP = [L.NPALACE.x0 - 10, L.NPALACE.z0 - 10, L.NPALACE.x1 + 10, L.NPALACE.z1 + 10];
  const offRoads = (x, z) => !inRect(x, z, NP) && !(Math.abs(x - L.PROC.x) < 16 && z < L.BRIDGE_Z + 16) && !(Math.abs(z - L.BRIDGE_Z) < 16 && x > L.RIVER.xEast && x < L.PROC.x + 16);
  const tugai = (cx, cz, xmin, xmax) => {
    const n = 3 + Math.floor(R() * 5);
    for (let k = 0; k < n; k++) { const x = Math.min(xmax, Math.max(xmin, cx + (R() - 0.5) * 12)), z = cz + (R() - 0.5) * 12; if (offRoads(x, z)) groups.poplar.push({ x, y: 0, z, s: rnd(0.75, 1.15) }); }
    for (let k = 0; k < 2 + R() * 2; k++) { const x = Math.min(xmax, Math.max(xmin, cx + (R() - 0.5) * 16)), z = cz + (R() - 0.5) * 16; if (offRoads(x, z)) groups.tamarisk.push({ x, y: 0, z, s: rnd(0.7, 1.1) }); }
    for (let k = 0; k < 3 + R() * 3; k++) { const x = Math.min(xmax, Math.max(xmin, cx + (R() - 0.5) * 18)), z = cz + (R() - 0.5) * 18; if (offRoads(x, z)) groups.shrub.push({ x, y: 0, z, s: rnd(0.6, 1.0), tint: [0.9, 0.95, 0.7] }); }
    if (R() < 0.25) groups.willow.push({ x: Math.min(xmax, Math.max(xmin, cx + (R() - 0.5) * 10)), y: 0, z: cz + (R() - 0.5) * 10 });
  };
  for (let z = -2000; z < L.MOAT.z0 - 25; z += rnd(24, 40)) if (R() < 0.8) tugai(L.RIVER.xEast + 14 + R() * 12, z, L.RIVER.xEast + 7, L.RIVER.xEast + 34);
  for (let z = -2000; z < 2400; z += rnd(26, 44)) if (R() < 0.75) tugai(L.RIVER.xWest - 20 - R() * 6, z, L.RIVER.xWest - 34, L.RIVER.xWest - 12);
  // date-palm groves on the plain north of the moat (orchards) and west of the river, and in the city
  for (let i = 0; i < 2600; i++) {
    const x = -60 + R() * 2200, z = -2600 + R() * 2380; if (z > L.MOAT.z0 - 25 || Math.abs(x - L.GATE.x) < 30 || !offRoads(x, z)) continue;
    const grove = Math.sin(x * 0.004) + Math.cos(z * 0.005 + 1); if (grove < 0.2) continue; palmFar.push({ x, y: 0, z, s: 0.7 + R() * 0.4 });
  }
  // dense orchard cores (gisimmaru groves ~8 m apart) on a jittered grid inside the heart of the grove mask, with a
  // sparse shrub understorey; cheap far-LOD palms, no shadows
  const groveShrubs = [], palmGrove = []; let nGrove = 0;
  for (let x = -56; x < 2140 && nGrove < 7000; x += 8) for (let z = -2596; z < L.MOAT.z0 - 30 && nGrove < 7000; z += 8) {
    if (Math.sin(x * 0.004) + Math.cos(z * 0.005 + 1) < 1.45 || R() > 0.85) continue;
    const px = x + (R() - 0.5) * 5, pz = z + (R() - 0.5) * 5; if (Math.abs(px - L.GATE.x) < 30 || !offRoads(px, pz)) continue;
    palmGrove.push({ x: px, y: 0, z: pz, s: 0.65 + R() * 0.45 }); nGrove++;
    if (R() < 0.12) groveShrubs.push({ x: px + (R() - 0.5) * 6, y: 0, z: pz + (R() - 0.5) * 6, s: 0.7 + R() * 0.5, tint: [0.9, 0.95, 0.7] });
  }
  for (let i = 0; i < 1400; i++) { const x = -2400 + R() * 2100, z = -2600 + R() * 5000; if (x > L.RIVER.xWest - 25) continue; if (z > -110 && x > -1400) continue; palmFar.push({ x, y: 0, z, s: 0.7 + R() * 0.4 }); }
  for (const p of (city && city.palmSpots) || []) if (offRoads(p.x, p.z)) palmFar.push({ ...p, s: 0.6 + R() * 0.3 });

  /* ---- build ---- */
  const counts = {};
  for (const [name, spots] of Object.entries(groups)) if (spots.length) { scene.add(V.plant(name, spots)); counts[name] = spots.length; }
  if (groveShrubs.length) scene.add(V.plant('shrub', groveShrubs, { castShadow: false }));
  if (palmGrove.length) scene.add(V.palms(palmGrove, { castShadow: false, lod: 2, cull: true }));
  scene.add(V.palms(palmSpots)); scene.add(V.palms(palmFar, { castShadow: false, lod: 1 }));
  scene.add(V.reeds(reedSpots)); scene.add(V.reeds(barReeds, { castShadow: false })); scene.add(V.vines(vineSpots));
  if (pergolas.length) scene.add(V.pergolaVines(pergolas));
  if (tubs.length && M && M.brick) { // tree pits: a 1.3 m square kerb of buff brick, 0.35 m high (as the bed kerbs), soil inside
    const yT = L.TIERS[4].y1 + L.WALK; const h = 0.35, a = 0.65, k = 0.12; const kb = [], sl = [];
    for (const { x, z } of tubs) {
      kb.push(new THREE.BoxGeometry(2 * a, h, k).translate(x, yT + h / 2, z - a + k / 2), new THREE.BoxGeometry(2 * a, h, k).translate(x, yT + h / 2, z + a - k / 2));
      kb.push(new THREE.BoxGeometry(k, h, 2 * a - 2 * k).translate(x - a + k / 2, yT + h / 2, z), new THREE.BoxGeometry(k, h, 2 * a - 2 * k).translate(x + a - k / 2, yT + h / 2, z));
      sl.push(new THREE.BoxGeometry(2 * a - 2 * k, 0.04, 2 * a - 2 * k).translate(x, yT + h - 0.07, z));
    }
    const m = new THREE.Mesh(mergeGeometries(kb), M.brick); m.castShadow = m.receiveShadow = true; m.name = 'tree-pits'; scene.add(m);
    if (M.soil) { const ms = new THREE.Mesh(mergeGeometries(sl), M.soil); ms.receiveShadow = true; scene.add(ms); }
  }
  if (ridges.length && M && M.soil) {
    const gs = ridges.map(([x0, z0, x1, z1, y]) => { const lx = Math.abs(x1 - x0) + 0.26, lz = Math.abs(z1 - z0) + 0.26; return new THREE.BoxGeometry(lx, 0.14, lz).translate((x0 + x1) / 2, y + 0.05, (z0 + z1) / 2); });
    const m = new THREE.Mesh(mergeGeometries(gs), M.soil); m.receiveShadow = true; m.name = 'basin-ridges'; scene.add(m);
  }
  Object.assign(counts, { palms: palmSpots.length, palmFar: palmFar.length, groveCore: nGrove, reeds: reedSpots.length + barReeds.length, vines: vineSpots.length });
  return { counts };
}
