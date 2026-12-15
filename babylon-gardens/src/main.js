import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { G, finalizeMaterials, triplanar } from './lib/materials.js';
import * as T from './lib/textures.js';
import * as A from './lib/architecture.js';
import * as V from './lib/vegetation.js';
import * as W from './lib/water.js';
import * as Life from './lib/life.js';
import * as L from './lib/layout.js';
import { mulberry32 } from './lib/rng.js';
import { makeClouds } from './lib/clouds.js';
import { SHOTS, cameraAt, cameraForShot } from './camera.js';

const params = new URLSearchParams(location.search);
const WIDTH = +(params.get('w') || 1920), HEIGHT = +(params.get('h') || 804);

const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(WIDTH, HEIGHT);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.55;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, WIDTH / HEIGHT, 0.3, 30000);
const fog = new THREE.FogExp2(new THREE.Color(0.86, 0.74, 0.58), 0.00030);
scene.fog = fog;

/* ---------------- Sky & sun ---------------- */
const sky = new Sky(); sky.scale.setScalar(4000); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
const su = sky.material.uniforms;
su.turbidity.value = 9.5; su.rayleigh.value = 2.2; su.mieCoefficient.value = 0.009; su.mieDirectionalG.value = 0.9;
const clouds = makeClouds(); scene.add(clouds);
const sun = new THREE.DirectionalLight(0xffffff, 3.2); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.6; sun.shadow.radius = 2.5;
scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xb8c4d8, 0x8a6a48, 0.12); scene.add(hemi);
const sunDir = new THREE.Vector3();

// Late October, late afternoon at Babylon (32.5 N): sun low in the WSW, over the river.
function sunAt(t) {
  const elev = THREE.MathUtils.degToRad(9.5 - t * 0.085); // sinks ~8 degrees over the minute (time-lapse)
  const az = THREE.MathUtils.degToRad(247 + t * 0.05);    // azimuth from north, clockwise
  sunDir.set(Math.sin(az) * Math.cos(elev), Math.sin(elev), -Math.cos(az) * Math.cos(elev)).normalize();
  su.sunPosition.value.copy(sunDir);
  G.fogSunDir.value.copy(sunDir);
  const e = Math.max(0, Math.sin(elev));
  const warm = new THREE.Color().setRGB(1.0, 0.52 + e * 0.8, 0.22 + e * 0.9); // lower sun -> redder
  sun.color.copy(warm); sun.intensity = 4.2 + e * 5.0;
  G.fogSunColor.value.setRGB(1.0, 0.62 + e * 0.5, 0.33 + e * 0.6).multiplyScalar(0.85);
  return elev;
}

/* ---------------- Environment map from the sky ---------------- */
const pmrem = new THREE.PMREMGenerator(renderer);
function updateEnv() {
  const s2 = new THREE.Scene(); const sk = new Sky(); sk.scale.setScalar(1000); s2.add(sk); const cl2 = makeClouds(); cl2.position.y = 3200; s2.add(cl2);
  for (const k of Object.keys(su)) if (sk.material.uniforms[k]) sk.material.uniforms[k].value = su[k].value.clone ? su[k].value.clone() : su[k].value;
  if (scene.environment) scene.environment.dispose();
  const crt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType }); const cc = new THREE.CubeCamera(1, 3000, crt); cc.update(renderer, s2);
  river.material.uniforms.tSky.value = crt.texture;
  scene.environment = pmrem.fromCubemap(crt.texture).texture; scene.environmentIntensity = 0.38;
}

/* ---------------- Build the world ---------------- */
const M = A.makeMaterials();
const anim = []; // functions(t)

// ground (alluvial plain) leaving gaps for river and moat
{
  const gm = triplanar(new THREE.MeshStandardMaterial({ map: T.groundTexture({}), roughness: 1 }), 1 / 36);
  const parts = [[L.RIVER.xEast, -12000, 14000, L.MOAT.z0], [L.RIVER.xEast, L.MOAT.z1, 14000, 12000], [-14000, -12000, L.RIVER.xWest, 12000]];
  for (const [x0, z0, x1, z1] of parts) { const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 1, 1); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, 0, (z0 + z1) / 2); const m = new THREE.Mesh(g, gm); m.receiveShadow = true; scene.add(m); }
  // river bed (seen at shallow angles through the water edge) and moat banks
  const bed = new THREE.Mesh(new THREE.PlaneGeometry(L.RIVER.xEast - L.RIVER.xWest, 24000).rotateX(-Math.PI / 2).translate((L.RIVER.xEast + L.RIVER.xWest) / 2, L.RIVER.level - 3, 0), new THREE.MeshStandardMaterial({ color: 0x2a2a1c })); scene.add(bed);
  const mb = new THREE.Mesh(new THREE.BoxGeometry(14000, 4, 2).translate(L.RIVER.xEast + 7000, -2, L.MOAT.z1 + 1), M.brickFar); mb.receiveShadow = true; scene.add(mb);
  const mb2 = mb.clone(); mb2.position.z = L.MOAT.z0 - L.MOAT.z1 - 2; scene.add(mb2);
  // garden promenade paving between quay and garden front
  const prom = new THREE.Mesh(new THREE.BoxGeometry(22, 0.1, 270).translate(-71, 0.05, 20), M.paving); prom.receiveShadow = true; scene.add(prom);
}

const fogUniform = fog;
const river = W.buildRiver(scene, fogUniform); scene.add(river); W.hookSkyless(river, [sky, clouds], renderer);
const stillWater = W.stillWaterMaterial(); anim.push((t) => stillWater.userData.animate(t));
scene.add(W.buildMoat(stillWater));

const gardens = A.buildGardens(M); scene.add(gardens);
const pav = A.buildPavilion(M); scene.add(pav.grp);
const palace = A.buildPalace(M); scene.add(palace);
scene.add(A.buildWalls(M));
scene.add(A.buildZiggurat(M));
scene.add(A.buildBridge(M));
const ws = A.buildWaterStair(M); scene.add(ws.grp);
const casc = W.buildCascades(scene, stillWater); scene.add(casc.grp); anim.push((t) => casc.mats[0].userData.animate(t));
// water in the shadufs' basins
{
  const g = []; for (const b of ws.basins) { const p = new THREE.PlaneGeometry(3.6, 2.2).rotateX(-Math.PI / 2).translate(b.x, b.y - 0.02, b.z); g.push(p); }
  for (const p of g) { const m = new THREE.Mesh(p, stillWater); m.receiveShadow = true; scene.add(m); }
}

const reserved = [
  [-82, -260, 70, 160], [L.PALACE.x0 - 8, L.PALACE.z0 - 8, L.PALACE.x1 + 8, L.PALACE.z1 + 8],
  [L.ETEMENANKI.x - 205, L.ETEMENANKI.z - 205, L.ETEMENANKI.x + 205, L.ETEMENANKI.z + 205],
  [L.ESAGILA.x - 55, L.ESAGILA.z - 55, L.ESAGILA.x + 55, L.ESAGILA.z + 55],
  [L.PROC.x - 16, -2000, L.PROC.x + 16, 2400], [-2000, -2000, 3000, L.WALL_N.z + 6], [L.RIVER.xWest - 12, -3000, L.RIVER.xEast + 14, 3000],
  [-82, L.BRIDGE_Z - 10, 0, L.BRIDGE_Z + 10],
];
const city = A.buildCity(M, reserved); scene.add(city.mesh);

/* ---------------- Planting ---------------- */
const R = mulberry32(2024);
const yTop0 = () => L.TIERS[4].y1 + 0.35;
{ const pv = new THREE.Mesh(new THREE.BoxGeometry(19, 0.08, 5.4).translate(23.5, L.TIERS[4].y1 + 0.38, 0), M.paving); pv.receiveShadow = true; scene.add(pv); }
const groups = { pomegranate: [], fig: [], quince: [], poplar: [], willow: [], tamarisk: [], cypress: [], cedar: [], pine: [], shrub: [], herb: [] };
const palmSpots = [], palmFar = [], reedSpots = [], vineSpots = [];
const avoid = (z) => Math.abs(z) < 6.5 || L.CASCADE_Z.some((c) => Math.abs(z - c) < 3);
for (const t of L.TIERS) {
  const y = t.y1 + 0.35; const nx = L.TIERS[t.i + 1];
  const x0 = t.xw + 2.2, x1 = nx ? nx.xw - 3.8 : 32;
  const zLim = t.zh - 2.2;
  // west strip (deep): trees in staggered rows
  const rows = nx ? 3 : 4; const dz = t.i === 4 ? 5.5 : 6.2;
  for (let rI = 0; rI < rows; rI++) {
    const x = x0 + (x1 - x0) * (rows === 1 ? 0.5 : rI / (rows - 1));
    for (let z = -zLim; z <= zLim; z += dz) {
      const zz = z + (rI % 2) * dz / 2 + (R() - 0.5) * 1.5; if (avoid(zz) || Math.abs(zz) > zLim) continue;
      const p = { x: x + (R() - 0.5) * 1.4, y, z: zz };
      const roll = R();
      if (t.i === 0) (roll < 0.45 ? groups.pomegranate : roll < 0.8 ? groups.quince : groups.shrub).push(p);
      else if (t.i === 1) { if (Math.abs(zz) > 28 && Math.abs(zz) < 50 && rI < 2) continue; (roll < 0.45 ? groups.fig : roll < 0.85 ? groups.pomegranate : groups.tamarisk).push(p); }
      else if (t.i === 2) (roll < 0.6 ? palmSpots : groups.fig).push({ ...p, s: 0.62 + R() * 0.25 });
      else if (t.i === 3) (roll < 0.55 ? palmSpots : groups.cypress).push({ ...p, s: roll < 0.55 ? 0.7 + R() * 0.25 : 0.8 + R() * 0.3 });
      else { if (Math.abs(zz) < 7.5 || (zz > 16 && zz < 32 && x < 24) || (zz > 0 && zz < 22 && x > 13)) { if (zz > 7.5 && zz < 16 && R() < 0.7) groups.pomegranate.push({ ...p, s: 0.6 }); continue; } (roll < 0.45 ? groups.cypress : roll < 0.7 ? groups.cedar : roll < 0.88 ? groups.pine : palmSpots).push({ ...p, s: 0.75 + R() * 0.35 }); }
    }
  }
  // under-planting: herbs & shrubs along the parapet and the walk
  for (let z = -zLim; z <= zLim; z += 1.7) { if (avoid(z)) continue; groups.herb.push({ x: t.xw + 1.6 + R() * 0.4, y, z: z + R() * 0.6 }); if (R() < 0.5) groups.shrub.push({ x: x0 + R() * (x1 - x0), y, z: z + R() }); }
  // narrow N/S strips: shrubs and pomegranates
  if (nx) for (const sgn of [-1, 1]) for (let x = nx.xw + 1; x < nx.xe - 1; x += 2.3) { const z = sgn * (nx.zh + 2.5 + 1.2); (R() < 0.25 ? groups.pomegranate : groups.shrub).push({ x, y, z, s: R() < 0.25 ? 0.6 : 0.9 }); }
  // trailing vines over the parapet: west (except stair & cascades), north and south faces
  const vy = t.y1 + L.PARAPET + 0.3;
  for (let z = -t.zh + 1.5; z < t.zh - 1.5; z += 2.1) { if (avoid(z) || R() < 0.18) continue; vineSpots.push({ x: t.xw - 0.08, y: vy, z, ry: -Math.PI / 2, len: 1.6 + R() * 3.1 }); }
  for (const sgn of [-1, 1]) for (let x = t.xw + 1.5; x < t.xe - 1.5; x += 2.1) { if (R() < 0.25) continue; vineSpots.push({ x, y: vy, z: sgn * (t.zh + 0.08), ry: sgn > 0 ? 0 : Math.PI, len: 1.4 + R() * 3.2 }); }
}
// summit: processional axis lined with cypresses
for (let x = 15.5; x < 32; x += 4.2) { groups.cypress.push({ x, y: yTop0(), z: -5.6, s: 0.8 }); groups.shrub.push({ x, y: yTop0(), z: 5.0, s: 0.8 }); groups.shrub.push({ x: x + 2.1, y: yTop0(), z: 5.4, s: 0.7 }); }
for (let x = 15; x < 33; x += 1.6) for (const z of [-3.6, 3.6]) groups.herb.push({ x, y: yTop0(), z });
// pergola vines (grapes) as leaf canopy
for (const s of pav.vineSpots) for (let z = s.z0; z <= s.z1; z += 1.1) for (let x = s.x0 - 0.3; x <= s.x1 + 0.3; x += 1.1) groups.shrub.push({ x, y: s.y - 0.5, z, s: 0.9 });

// riverbank & countryside vegetation
for (let z = -2400; z < L.WALL_N.z - 4; z += 3.2) { if (R() < 0.75) reedSpots.push({ x: L.RIVER.xEast - 4 - R() * 6, y: L.RIVER.level - 0.3, z }); if (R() < 0.6) reedSpots.push({ x: L.RIVER.xWest + 4 + R() * 6, y: L.RIVER.level - 0.3, z }); }
for (let z = L.WALL_N.z; z < 2400; z += 5) { if (R() < 0.35) reedSpots.push({ x: L.RIVER.xWest + 4 + R() * 4, y: L.RIVER.level - 0.3, z }); if (z > 170 && R() < 0.3) reedSpots.push({ x: L.RIVER.xEast - 4 - R() * 3, y: L.RIVER.level - 0.3, z }); }
for (let z = -2000; z < L.MOAT.z0 - 20; z += 9) { if (R() < 0.5) groups.poplar.push({ x: L.RIVER.xEast + 6 + R() * 14, y: 0, z }); if (R() < 0.3) groups.willow.push({ x: L.RIVER.xEast + 8 + R() * 16, y: 0, z }); if (R() < 0.3) groups.tamarisk.push({ x: L.RIVER.xEast + 10 + R() * 20, y: 0, z }); }
for (let z = -2000; z < 2400; z += 10) { if (R() < 0.4) groups.poplar.push({ x: L.RIVER.xWest - 14 - R() * 10, y: 0, z }); }
// date-palm groves on the plain north of the moat (orchards) and in the city
for (let i = 0; i < 2600; i++) { const x = -60 + R() * 2200, z = -2600 + R() * 2380; if (z > L.MOAT.z0 - 25 || (Math.abs(x - L.GATE.x) < 30)) continue; const grove = Math.sin(x * 0.004) + Math.cos(z * 0.005 + 1); if (grove < 0.2) continue; palmFar.push({ x, y: 0, z, s: 0.7 + R() * 0.4 }); }
for (let i = 0; i < 1400; i++) { const x = -2400 + R() * 2100, z = -2600 + R() * 5000; if (x > L.RIVER.xWest - 25) continue; if (z > -110 && x > -1400) continue; palmFar.push({ x, y: 0, z, s: 0.7 + R() * 0.4 }); }
for (const p of city.palmSpots) palmFar.push({ ...p, s: 0.6 + R() * 0.3 });
// a few palms and tamarisks along the promenade and the palace forecourt
for (let z = -100; z < 150; z += 14) { if (Math.abs(z) < 10 || L.CASCADE_Z.some((c) => Math.abs(z - c) < 6)) continue; palmSpots.push({ x: -79, y: 0, z: z + R() * 3, s: 0.8 + R() * 0.25 }); }

for (const [name, spots] of Object.entries(groups)) if (spots.length) scene.add(V.plant(name, spots));
scene.add(V.palms(palmSpots));
scene.add(V.palms(palmFar, { castShadow: false, lod: 1 }));
scene.add(V.reeds(reedSpots));
scene.add(V.vines(vineSpots));

/* ---------------- Life ---------------- */
const people = [];
const P = (o, x, y, z, ry = 0) => { const p = Life.makePerson(o); p.g.position.set(x, y, z); p.g.rotation.y = ry; scene.add(p.g); people.push(p); return p; };
// shadufs on the water stair, one operator each
const W0 = L.WATERSTAIR; const shadufs = [];
for (let k = 0; k < W0.stages; k++) {
  const lo = ws.basins[k], hi = ws.basins[k + 1];
  const sh = Life.makeShaduf(new THREE.Vector3(lo.x, lo.y, lo.z), new THREE.Vector3(hi.x, hi.y, hi.z), hi.y - 0.45, 300 + k);
  scene.add(sh.grp);
  const op = P({ type: 'labourer', robe: [0xcdbb98, 0xb9a27a, 0xd8c8a8][k % 3], trim: 0x7a5a3a, seed: 40 + k }, hi.x - 1.2, hi.y - 0.45, W0.z - 2.6, Math.PI / 2);
  shadufs.push({ sh, op });
}
anim.push((t) => shadufs.forEach(({ sh, op }) => { const s = sh.update(t); op.pull(s.k); }));
// royal party on the summit terrace, by the pavilion (king, queen, courtiers, guards)
const yTop = L.TIERS[4].y1 + 0.35;
const king = P({ type: 'king', robe: 0x9c2a22, trim: 0x2d4f9a, seed: 1 }, 30, yTop, -4, -Math.PI / 2);
const queen = P({ type: 'queen', robe: 0x2f5aa0, trim: 0xd29a2a, veil: 0xe0b860, seed: 2 }, 30.2, yTop, -2.6, -Math.PI / 2);
const cour1 = P({ type: 'courtier', robe: 0xb5813c, trim: 0x7a2a1c, seed: 3 }, 31.5, yTop, -6.2, -Math.PI / 2);
const cour2 = P({ type: 'courtier', robe: 0xe2d6bb, trim: 0x9c2a22, seed: 4, capCol: 0x2d4f9a }, 32.5, yTop, -1.5, -Math.PI / 2);
const priest = P({ type: 'priest', robe: 0xf0ebdf, trim: 0xcfc4a8, seed: 5 }, 36, yTop, 4.5, -Math.PI / 2);
for (const z of [-4.2, 4.2]) P({ type: 'courtier', robe: 0x8a2a20, trim: 0x2a2a2a, seed: 6 + z, prop: 'spear' }, 33.0, yTop, z, -Math.PI / 2);
const royalWalk = Life.walker(king, [[34, yTop, -0.75], [16.5, yTop, -0.75], [34, yTop, -0.75]], 0.5, 0);
const queenWalk = Life.walker(queen, [[34, yTop, 0.75], [16.5, yTop, 0.75], [34, yTop, 0.75]], 0.5, 0);
const para = P({ type: 'labourer', robe: 0xe2d6bb, trim: 0x9c2a22, seed: 7, prop: 'parasol' }, 36, yTop, -0.2);
const paraWalk = Life.walker(para, [[35.6, yTop, -0.1], [18.1, yTop, -0.1], [35.6, yTop, -0.1]], 0.5, 0);
const c1Walk = Life.walker(cour1, [[36.5, yTop, -1.6], [19, yTop, -1.6], [36.5, yTop, -1.6]], 0.5, 0);
const c2Walk = Life.walker(cour2, [[37, yTop, 1.6], [19.5, yTop, 1.6], [37, yTop, 1.6]], 0.5, 0);
anim.push((t) => { const tt = Math.max(0, t - 35.5); royalWalk(tt); queenWalk(tt); paraWalk(tt); para.aR.sh.rotation.x = -1.3; para.aR.el.rotation.x = -0.9; para.aL.sh.rotation.x = -1.1; para.aL.el.rotation.x = -1.0; c1Walk(tt); c2Walk(tt); priest.idle(t); });
people.filter((p) => p.type === 'courtier' && p !== cour1 && p !== cour2).forEach((g) => anim.push((t) => g.idle(t * 0.5)));
// gardeners on the terraces
const gardenerSpots = [[0, -36], [1, 40], [2, -14], [2, 33], [3, 16], [0, 12], [1, -9], [3, -30]];
gardenerSpots.forEach(([ti, z], i) => {
  const tt = L.TIERS[ti]; const g = P({ type: 'gardener', robe: [0xd9c9a6, 0xc8b28a, 0xbfa57e][i % 3], trim: 0x8a6a3a, seed: 60 + i, prop: i % 3 === 0 ? 'hoe' : null }, tt.xw + 4 + (i % 3) * 3, tt.y1 + 0.35, z, -Math.PI / 2 + (i % 2) * 0.8);
  anim.push((t) => g.tend(t));
});
// porters with baskets on their heads walking along the terrace walks
[[0, 1], [2, -1], [1, 1]].forEach(([ti, dir], i) => {
  const tt = L.TIERS[ti], nx = L.TIERS[ti + 1]; const x = nx.xw - 1.5; const y = tt.y1 + 0.4;
  const g = P({ type: 'labourer', robe: 0xcfbf9c, trim: 0x6a4a2a, seed: 80 + i, prop: 'basket' }, x, y, 0);
  const wk = Life.walker(g, [[x, y, -dir * 40], [x, y, dir * 40]], 0.9, i * 11, true);
  anim.push((t) => { wk(t); g.aL.sh.rotation.x = -2.9; g.aL.el.rotation.x = -0.4; });
});
// promenade: woman with water jar, man with donkey, guards at the stair foot
const woman = P({ type: 'woman', robe: 0x9a2f26, trim: 0x2f4f8a, veil: 0xcdb68a, seed: 90, prop: 'jar' }, -72, 0.1, -40);
const wW = Life.walker(woman, [[-74, 0.1, -60], [-74, 0.1, 60]], 0.75, 4, true); anim.push(wW);
const donk = Life.makeDonkey(); scene.add(donk.g);
const driver = P({ type: 'labourer', robe: 0xb59a74, trim: 0x5a3a2a, seed: 91 }, -68, 0.1, 50);
anim.push((t) => { const z = 70 - ((t * 1.0 + 30) % 160); donk.g.position.set(-67, 0.1, z); donk.g.rotation.y = Math.PI / 2; donk.walk(t * 5); driver.g.position.set(-66, 0.1, z - 1.8); driver.g.rotation.y = Math.PI; driver.walk(t * 4.2); });
for (const z of [-5.5, 5.5]) { const g = P({ type: 'courtier', robe: 0x8a2a20, trim: 0x2a2a2a, seed: 95 + z, prop: 'spear' }, -73.5, 0.1, z, -Math.PI / 2); anim.push((t) => g.idle(t * 0.4)); }
const birds = Life.makeBirds(); scene.add(birds.grp); anim.push(birds.update);
const waders = Life.wadingBirds([
  { x: -86, y: L.RIVER.level - 0.2, z: -150, ry: 2 }, { x: -88, y: L.RIVER.level - 0.2, z: -172, ry: 4 }, { x: -85, y: L.RIVER.level - 0.2, z: -190, ry: 1, heron: true },
  { x: -84.5, y: L.RIVER.level - 0.2, z: 160 }, { x: -229, y: L.RIVER.level - 0.2, z: 40, ry: 5 },
]); scene.add(waders.grp); anim.push(waders.update);
const boats = Life.makeBoats(); scene.add(boats.grp); anim.push(boats.update);

/* ---------------- Post-processing ---------------- */
const rt = new THREE.WebGLRenderTarget(WIDTH, HEIGHT, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, camera));
const bokeh = new BokehPass(scene, camera, { focus: 100, aperture: 0.0, maxblur: 0.004 }); bokeh.enabled = false; composer.addPass(bokeh);
const bloom = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.28, 0.55, 0.92); composer.addPass(bloom);
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uRes: { value: new THREE.Vector2(WIDTH, HEIGHT) }, uFade: { value: 1 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse; uniform float uTime; uniform vec2 uRes; uniform float uFade; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uTime*7.13) * 43758.5453); }
    void main(){
      vec2 uv = vUv; vec2 c = uv - 0.5;
      // subtle lateral chromatic aberration toward the frame edges (anamorphic lens character)
      float ca = 0.0012 * dot(c,c) * 4.0;
      vec3 col = vec3(texture2D(tDiffuse, uv + c*ca).r, texture2D(tDiffuse, uv).g, texture2D(tDiffuse, uv - c*ca).b);
      // warm highlights / slightly teal-cool shadows
      float l = dot(col, vec3(0.299,0.587,0.114));
      col = mix(col, col*vec3(0.94,1.0,1.04), (1.0-smoothstep(0.0,0.45,l))*0.35);
      col = mix(col, col*vec3(1.07,1.0,0.9), smoothstep(0.35,1.0,l)*0.6);
      col *= vec3(1.03, 1.0, 0.95);
      col = mix(vec3(l), col, 1.06); // gentle saturation
      // vignette
      col *= 1.0 - 0.28*pow(length(c*vec2(1.0,0.75))*1.35, 2.2);
      // film grain
      col += (h(uv*uRes) - 0.5) * 0.028;
      gl_FragColor = vec4(col*uFade, 1.0);
    }`,
});
composer.addPass(grade);

/* ---------------- Frame API ---------------- */
finalizeMaterials(scene);
let envBuilt = false;
function setTime(t) {
  G.uTime.value = t; grade.uniforms.uTime.value = t;
  for (const f of anim) f(t);
}
function frameShadow(target, radius) {
  sun.target.position.copy(target);
  sun.position.copy(target).addScaledVector(sunDir, 1500);
  const c = sun.shadow.camera; c.left = -radius; c.right = radius; c.top = radius; c.bottom = -radius; c.near = 100; c.far = 3500; c.updateProjectionMatrix();
}
function render(view, t) {
  sunAt(t);
  if (!envBuilt) { updateEnv(); envBuilt = true; }
  setTime(t);
  camera.position.copy(view.pos); camera.up.set(0, 1, 0); camera.lookAt(view.target); sky.position.copy(view.pos);
  if (view.roll) camera.rotateZ(view.roll);
  camera.fov = view.fov; camera.updateProjectionMatrix();
  frameShadow(view.shadowCenter || view.target, view.shadowRadius || 160);
  bokeh.enabled = !!view.dof; if (view.dof) { bokeh.uniforms.focus.value = view.dof.focus ?? view.pos.distanceTo(view.target); bokeh.uniforms.aperture.value = view.dof.aperture; bokeh.uniforms.maxblur.value = view.dof.maxblur ?? 0.006; }
  grade.uniforms.uFade.value = view.fade ?? 1;
  composer.render();
}
window.renderAt = (t) => { const v = cameraAt(t); render(v, t); return v.shot; };
window.renderShot = (i, t) => { const v = cameraForShot(SHOTS[i], t); render(v, t); return v.shot; };
window.renderView = (o) => { render({ pos: new THREE.Vector3(...o.pos), target: new THREE.Vector3(...o.target), fov: o.fov || 35, shadowRadius: o.shadowRadius, shadowCenter: o.shadowCenter ? new THREE.Vector3(...o.shadowCenter) : null, dof: o.dof }, o.t ?? 0); };
window.SHOTS = SHOTS;
window.stats = () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, geos: renderer.info.memory.geometries });
window.ready = true;
