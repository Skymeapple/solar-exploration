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
import { addContactShadow } from './lib/people.js';
import * as Fauna from './lib/fauna.js';
import { buildPlanting } from './lib/planting.js';
import * as L from './lib/layout.js';
import { mulberry32 } from './lib/rng.js';
import { makeClouds } from './lib/clouds.js';
import { SHOTS, cameraAt, cameraForShot } from './camera.js';

const params = new URLSearchParams(location.search);
const WIDTH = +(params.get('w') || 1920), HEIGHT = +(params.get('h') || 804);

const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(WIDTH, HEIGHT);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.62;
const BASE_EXPOSURE = 0.62;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene(); window.__scene = scene;
const camera = new THREE.PerspectiveCamera(35, WIDTH / HEIGHT, 0.3, 30000);
const fog = new THREE.FogExp2(new THREE.Color(0.86, 0.74, 0.58), 0.00030);
scene.fog = fog;

/* ---------------- Sky & sun ---------------- */
const sky = new Sky(); sky.scale.setScalar(4000); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
// blend the sky's horizon into the aerial-perspective fog colour (same formula as FOG_GLSL at infinity)
function patchSkyHaze(mat) {
  mat.uniforms.hazeCol = { value: fog.color }; mat.uniforms.hazeSunCol = G.fogSunColor; mat.uniforms.hazeSunDir = G.fogSunDir;
  mat.fragmentShader = mat.fragmentShader.replace('uniform vec3 up;', 'uniform vec3 up; uniform vec3 hazeCol; uniform vec3 hazeSunCol; uniform vec3 hazeSunDir;')
    .replace('gl_FragColor = vec4( retColor, 1.0 );', `float hzA = exp( -max( direction.y, 0.0 ) * 16.0 );
      vec3 hzC = mix( hazeCol, hazeSunCol, pow( max( dot( direction, hazeSunDir ), 0.0 ), 6.0 ) * 0.85 ) * 1.05;
      retColor = mix( retColor, hzC, hzA );
      gl_FragColor = vec4( retColor, 1.0 );`);
  mat.needsUpdate = true;
}
patchSkyHaze(sky.material);
const su = sky.material.uniforms;
su.turbidity.value = 9.5; su.rayleigh.value = 2.8; su.mieCoefficient.value = 0.012; su.mieDirectionalG.value = 0.9;
const clouds = makeClouds(); scene.add(clouds);
const sun = new THREE.DirectionalLight(0xffffff, 3.2); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0001; sun.shadow.normalBias = 0.6; sun.shadow.radius = 2.5;
scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xb8c4d8, 0x8a6a48, 0.05); scene.add(hemi);
const sunDir = new THREE.Vector3();

// Late October, late afternoon at Babylon (32.5 N): sun low in the WSW, over the river.
function sunAt(t, azOverride) {
  const elev = THREE.MathUtils.degToRad(8.0 - t * 0.075); // sinks ~8 degrees over the minute (time-lapse)
  const az = THREE.MathUtils.degToRad(azOverride ?? (247 + t * 0.05));    // azimuth from north, clockwise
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
const envRTs = [];
function updateEnv() {
  const s2 = new THREE.Scene(); const sk = new Sky(); patchSkyHaze(sk.material); sk.scale.setScalar(1000); s2.add(sk); const cl2 = makeClouds(); cl2.position.y = 3200; s2.add(cl2);
  for (const k of Object.keys(su)) if (sk.material.uniforms[k]) sk.material.uniforms[k].value = su[k].value.clone ? su[k].value.clone() : su[k].value;
  if (scene.environment) scene.environment.dispose();
  for (const r of envRTs) r.dispose(); envRTs.length = 0;
  const crt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType }); const cc = new THREE.CubeCamera(1, 3000, crt); cc.update(renderer, s2);
  river.material.uniforms.tSky.value = crt.texture;
  // the IBL also gets a warm ground hemisphere (sunlit alluvium & brick) so shadowed faces receive bounce light
  const s3 = s2; const gd = new THREE.Mesh(new THREE.CircleGeometry(990, 48).rotateX(-Math.PI / 2).translate(0, -2, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.62, 0.44, 0.27).multiplyScalar(0.55), side: THREE.DoubleSide, fog: false })); s3.add(gd);
  const crt2 = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType }); new THREE.CubeCamera(1, 3000, crt2).update(renderer, s3);
  scene.environment = pmrem.fromCubemap(crt2.texture).texture; scene.environmentIntensity = 0.9;
  const skyRT = pmrem.fromCubemap(crt.texture); const skyEnv = skyRT.texture; // sky only, for mirror-like surfaces
  envRTs.push(crt, crt2, skyRT);
  s2.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material && o !== sk) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => m.dispose()); });
  scene.traverse((o) => { const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []; for (const m of ms) if (m.userData && m.userData.envExplicit !== undefined) { m.envMap = skyEnv; m.envMapIntensity = m.userData.envExplicit; m.needsUpdate = true; } });
}

/* ---------------- Build the world ---------------- */
const M = A.makeMaterials();
const anim = []; // functions(t)

// ground (alluvial plain) leaving gaps for river and moat
{
  const gm = triplanar(new THREE.MeshStandardMaterial({ map: T.groundTexture({}), roughness: 1 }), 1 / 36);
  const parts = [[L.RIVER.xEast, -12000, 14000, L.MOAT.z0], [L.MOAT.x1, L.MOAT.z0, 14000, L.MOAT2.z0], [L.RIVER.xEast, L.MOAT.z1, L.MOAT.x1, 12000], [L.MOAT.x1, L.MOAT2.z1, 14000, 12000], [L.MOAT2.x1, L.MOAT2.z0, 14000, L.MOAT2.z1], [-14000, -12000, L.RIVER.xWest, 12000]];
  for (const [x0, z0, x1, z1] of parts) { const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 1, 1); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, 0, (z0 + z1) / 2); const m = new THREE.Mesh(g, gm); m.receiveShadow = true; scene.add(m); }
  // river bed (seen at shallow angles through the water edge) and moat banks
  const bed = new THREE.Mesh(new THREE.PlaneGeometry(L.RIVER.xEast - L.RIVER.xWest, 24000).rotateX(-Math.PI / 2).translate((L.RIVER.xEast + L.RIVER.xWest) / 2, L.RIVER.level - 3, 0), new THREE.MeshStandardMaterial({ color: 0x2a2a1c })); scene.add(bed);
  for (const [x0, x1, z0, z1] of [[L.RIVER.xEast, L.MOAT.x1, L.MOAT.z0, L.MOAT.z1], [L.MOAT2.x0, L.MOAT2.x1, L.MOAT2.z0, L.MOAT2.z1]]) { // brick-lined banks (+ end walls)
    for (const z of [z0 - 1, z1 + 1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0 + 2, 4, 2).translate((x0 + x1) / 2, -2, z), M.brickFar); m.receiveShadow = true; scene.add(m); }
    for (const ex of x1 === L.MOAT.x1 ? [x1 + 1] : [x0 - 1, x1 + 1]) { const e = new THREE.Mesh(new THREE.BoxGeometry(2, 4, z1 - z0 + 4).translate(ex, -2, (z0 + z1) / 2), M.brickFar); e.receiveShadow = true; scene.add(e); }
  }
  // garden promenade paving between quay and garden front
  for (const [z0, z1] of [[-115, -21.55], [-20.45, 20.45], [21.55, 62]]) { const prom = new THREE.Mesh(new THREE.BoxGeometry(22, 0.1, z1 - z0).translate(-71, 0.05, (z0 + z1) / 2), M.paving); prom.receiveShadow = true; scene.add(prom); } // cut for the two drains
}

const fogUniform = fog;
const river = W.buildRiver(scene, fogUniform); scene.add(river); W.hookSkyless(river, [sky, clouds], renderer);
const stillWater = W.stillWaterMaterial(); anim.push((t) => stillWater.userData.animate(t));
const moatWater = W.stillWaterMaterial(); moatWater.roughness = 0.14; moatWater.userData.envExplicit = 0.55; // rougher than the cascade pools: no sky 'laser line' to the horizon
anim.push((t) => moatWater.userData.animate(t)); scene.add(W.buildMoat(moatWater));
{ const sl = new THREE.Mesh(new THREE.BoxGeometry(2.4, 3.4, L.MOAT.z1 - L.MOAT.z0 + 4).translate(L.RIVER.xEast + 1.2, -1.1, (L.MOAT.z0 + L.MOAT.z1) / 2), M.brickFar); sl.receiveShadow = true; sl.castShadow = true; scene.add(sl); } // sluice where the moat meets the river

const gardens = A.buildGardens(M); scene.add(gardens);
const pav = A.buildPavilion(M); scene.add(pav.grp);
const palace = A.buildPalace(M); scene.add(palace);
scene.add(A.buildWalls(M));
scene.add(A.buildZiggurat(M));
scene.add(A.buildBridge(M));
scene.add(A.buildNorthPalace(M));
const ws = A.buildWaterStair(M); scene.add(ws.grp);
const casc = W.buildCascades(scene, stillWater, ws.cistern, M); scene.add(casc.grp); anim.push((t) => casc.mats[0].userData.animate(t));
// water in the shadufs' basins
{
  const g = []; for (const b of ws.basins) { if (b.river) continue; const p = new THREE.PlaneGeometry(3.4, 2.0).rotateX(-Math.PI / 2).translate(b.x, b.y + 0.02, b.z); g.push(p); }
  for (const [x0, z0, x1, z1, y] of ws.water) g.push(new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, y, (z0 + z1) / 2));
  for (const p of g) { const m = new THREE.Mesh(p, stillWater); m.receiveShadow = true; scene.add(m); }
}

const reserved = [
  [-82, -260, 70, 62], [-72, 62, 62, 94], [L.PALACE.x0 - 8, L.PALACE.z0 - 8, L.PALACE.x1 + 8, L.PALACE.z1 + 8],
  [L.ETEMENANKI.x - 205, L.ETEMENANKI.z - 205, L.ETEMENANKI.x + 205, L.ETEMENANKI.z + 205],
  [L.ESAGILA.x - 55, L.ESAGILA.z - 55, L.ESAGILA.x + 55, L.ESAGILA.z + 55],
  [L.PROC.x - 16, -2000, L.PROC.x + 16, L.BRIDGE_Z + 16], [L.RIVER.xEast, L.BRIDGE_Z - 16, L.PROC.x + 16, L.BRIDGE_Z + 16], [-2000, -2000, 3000, L.WALL_N.z + 6], [L.RIVER.xWest - 12, -3000, L.RIVER.xEast + 14, 3000],
];
const city = A.buildCity(M, reserved); scene.add(city.mesh);

/* ---------------- Planting ---------------- */
const planting = buildPlanting(scene, { M, pav, city }); window.plantCounts = planting.counts;

/* ---------------- Life ---------------- */
const people = [];
const P = (o, x, y, z, ry = 0) => { const p = Life.makePerson(o); p.g.position.set(x, y, z); p.g.rotation.y = ry; scene.add(p.g); people.push(p); return p; };
// shadufs on the water stair (north flank), one operator each. Shaduf k lifts from basins[k] (k = 0: the river)
// to basins[k+1]; the operator stands on a step on the platform of the lower tank (k = 0: on the quay coping).
const W0 = L.WATERSTAIR; const shadufs = [];
const LAB = [0xb9a27a, 0xa08a68, 0xc2ad86, 0x9c8462]; // undyed wool / linen tunics
for (let k = 0; k < W0.stages; k++) {
  const lo = ws.basins[k], hi = ws.basins[k + 1];
  // river shaduf (k = 0): frame and operator on the quay coping (top y 0.6), bucket dipping in open water off its face
  const sh = Life.makeShaduf(new THREE.Vector3(lo.x, lo.y, lo.z), new THREE.Vector3(hi.x, hi.y, hi.z), lo.river ? 0.6 : hi.y - 0.45, 300 + k, { river: !!lo.river, quayX: L.RIVER.xEast });
  scene.add(sh.grp);
  const op = P({ type: 'labourer', robe: LAB[k % 4], trim: 0x6a4a2a, seed: 40 + k, headband: k % 3 !== 1 }, sh.stand.x, sh.stand.y, sh.stand.z);
  shadufs.push({ sh, op, run: Life.operateShaduf(op, sh) });
}
anim.push((t) => shadufs.forEach((s) => s.run(t)));
// royal party on the summit: they leave the pavilion at 35.5 s and walk west down the arbour axis toward the
// s5 camera (sun low in the WSW behind it). Everyone keeps within |z| < 2.5 (arbour posts at z = +-2.9).
const yTop = L.TIERS[4].y1 + L.WALK;
const ROYAL = { start: 36.5, ease: 1.2 };
const party = [];
const royal = (o, x, z, off, len = 19, extra = {}) => { const p = P(o, x, yTop, z, -Math.PI / 2); const f = Life.walker(p, [[x, yTop, z], [x - len, yTop, z]], 0.72, 0, false, { ...ROYAL, phaseOff: off, ...extra }); party.push(f); return p; };
// staged in depth over ~5 m: king and parasol, queen and her attendant, then two courtiers
const king = royal({ type: 'king', robe: 0x8e2620, trim: 0x2d4a8a, rosette: 0xc9a040, shawl: 0x2d4a8a, shawlEdge: 0xc79a35, seed: 1, prop: 'sceptre', cap: 0x6a1e1a }, 34.0, -0.75, 0);
const queen = royal({ type: 'queen', robe: 0x2f4f8e, trim: 0x8e2a20, rosette: 0xc9a040, veil: 0xe3dccb, veilTrim: 0x8e2a20, seed: 2, prop: 'flower' }, 35.8, 0.75, 0.37); // bleached-linen veil, lotus in hand
// beardless long-robed attendant (sa resi) 0.8 m behind the king and 0.95 m to his right (z -1.7), so from the
// s5 front camera he and the pole stand clear of the king; the slanted pole carries the canopy over the king,
// centred a little to his right (z -0.95)
const bearer = royal({ type: 'eunuch', robe: 0xc4b08a, trim: 0x8e2a20, shawl: 0x8e2a20, seed: 7, prop: 'parasol', parasolOffset: 0.75, parasolAhead: 0.8 }, 34.8, -1.7, 0.21);
const attendant = royal({ type: 'woman', robe: 0xc6b08a, trim: 0x2f4f8a, veil: 0x8a6e52, veilTrim: 0x2f4f8a, seed: 8 }, 36.6, 1.0, 0.15); // undyed brown wool
const cour1 = royal({ type: 'eunuch', robe: 0xa8782f, trim: 0x7a2a1c, shawl: 0x7a2a1c, seed: 3, prop: 'whisk' }, 38.0, -1.75, 0.62);
// the second courtier stops at the pavilion edge, turns and points out the garden on the south side
const C2 = { x: 39.2, len: 5.6, stopEase: 1.6 };
const cour2 = P({ type: 'courtier', robe: 0xc9b58e, trim: 0x2d4a8a, shawl: 0x2d4a8a, fillet: 0x2d4a8a, seed: 4 }, C2.x, yTop, 1.75, -Math.PI / 2);
{
  const wk = Life.walker(cour2, [[C2.x, yTop, 1.75], [C2.x - C2.len, yTop, 1.75]], 0.72, 0, false, { ...ROYAL, phaseOff: 0.84, stopEase: C2.stopEase });
  const tStop = ROYAL.start + ROYAL.ease / 2 + (C2.len + 0.72 * C2.stopEase / 2) / 0.72;
  const sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
  party.push((t) => {
    wk(t); const k = sm(tStop - 0.7, tStop + 0.9, t);
    if (t > tStop) cour2.gesture(t, sm(tStop, tStop + 1.1, t), -0.25);
    cour2.g.rotation.y = -Math.PI / 2 + 1.05 * k;
  });
}
anim.push((t) => party.forEach((f) => f(t)));
// musicians by the pavilion entrance, turned toward the party and the arbour: vertical angular harp and lyre
// (Ashurbanipal's garden-party relief; the harp is heard in the score)
const harpist = P({ type: 'courtier', robe: 0xd8c9a4, trim: 0x8e2a20, shawl: 0x8e2a20, fillet: 0x8e2a20, seed: 11, prop: 'harp' }, 31.6, yTop, 2.55, -2.3); // harp seen three-quarter from the arbour
const lyrist = P({ type: 'eunuch', robe: 0x8e3424, trim: 0xd8c9a4, shawl: 0xd8c9a4, seed: 12, prop: 'lyre' }, 31.4, yTop, -2.55, Math.atan2(-1, 0.45));
anim.push((t) => { harpist.play(t); lyrist.play(t); });
// pluck at the score's note onsets when the sound team's cue export exists (else a synthetic rhythm; fail soft)
{
  const cues = await fetch('../build/music_cues.json').then((r) => (r.ok ? r.json() : null)).catch(() => null);
  if (Array.isArray(cues)) { for (const [p, k] of [[harpist, 'harp'], [lyrist, 'lyre']]) p.setCues(cues.filter((c) => c && c.instr === k).map((c) => +c.t).filter(Number.isFinite)); }
}
// guards at the pavilion entrance, facing across the axis; a shaven, beardless priest with an offering bowl
for (const z of [-3.6, 3.6]) { const g = P({ type: 'guard', robe: 0x7d2e20, trim: 0x2a3550, seed: 6 + z }, 32.0, yTop, z, z < 0 ? 0 : Math.PI); anim.push((t) => g.stand(t)); }
const priest = P({ type: 'priest', robe: 0xd6c9a8, trim: 0xa8946a, seed: 5, prop: 'bowl' }, 29.3, yTop, 3.75, Math.atan2(3.7, -3.7));
anim.push((t) => priest.stand(t, { look: 0.3 }));
// gardeners on the paved walks, working the raised beds in front of them
// (the pruners stand at a shrub on the bed: tier 2 z -16.2, tier 0 z 17.7)
const gardenerSpots = [[0, -36, 'hoe'], [1, 40, 'weed'], [2, -16.0, 'prune'], [2, 33, 'hoe'], [3, 16, 'weed'], [0, 17.5, 'prune'], [1, -9, 'hoe'], [3, -30, 'weed']];
gardenerSpots.forEach(([ti, z, act], i) => {
  const tt = L.TIERS[ti], nx = L.TIERS[ti + 1];
  const g = P({ type: 'gardener', robe: [0xc8b28a, 0xb09872, 0xbfa57e][i % 3], trim: 0x7a5a3a, seed: 60 + i, prop: act === 'hoe' ? 'hoe' : null, activity: act }, nx.xw - 2.48, tt.y1 + L.WALK, z, -Math.PI / 2);
  anim.push((t) => g.tend(t));
});
{ const g = P({ type: 'gardener', robe: 0xb09872, trim: 0x7a5a3a, seed: 69, activity: 'weed' }, 24.6, yTop, 5.0, 0); anim.push((t) => g.tend(t)); }
// porters with baskets on their heads, back and forth on the walks at the foot of the next wall
// (kept between the stair and the rill basins, or beyond the basins: they never cross water or stairs)
[[0, 23.6, 55], [1, -55, -23.6], [2, 7, 18.4]].forEach(([ti, z0, z1], i) => {
  const tt = L.TIERS[ti], nx = L.TIERS[ti + 1]; const x = nx.xw - 1.5; const y = tt.y1 + L.WALK;
  const g = P({ type: 'labourer', robe: [0xb6a07a, 0xa89070, 0xc0aa82][i], trim: 0x6a4a2a, seed: 80 + i, prop: 'basket', load: [0x6a4a2a, 0x8a6a3a, 0x5a4a2a][i] }, x, y, z0);
  anim.push(Life.walker(g, [[x, y, z0], [x, y, z1]], 0.9, i * 7.3, true, { pingpong: true, dwell: 1.6, phaseOff: i * 0.3 }));
});
// promenade: woman with a water jar on her head, a man driving a donkey, guards at the stair foot
const woman = P({ type: 'woman', robe: 0x8e2f26, trim: 0x2f4f8a, veil: 0xb8a37a, seed: 90, prop: 'jar' }, -74.6, 0.1, -18);
anim.push(Life.walker(woman, [[-74.6, 0.1, -18], [-74.6, 0.1, 18]], 0.65, 9, true, { pingpong: true, dwell: 2.0, stride: 0.7 }));
const donk = Fauna.makeDonkey(); scene.add(donk.g); donk.g.rotation.y = -Math.PI / 2;
// they walk north from z -1 and halt at z 56, short of the riverside wall closing the promenade at z 62
const driver = P({ type: 'labourer', robe: 0xa08a68, trim: 0x5a3a2a, seed: 91, headband: false }, -76.3, 0.1, -2.6);
const drW = Life.walker(driver, [[-76.3, 0.1, -2.6], [-76.3, 0.1, 54.4]], 0.95, 0, false, { phaseOff: 0.2 });
anim.push((t) => { const z = Math.min(56, -1 + Math.max(0, t) * 0.95); donk.g.position.set(-77.2, 0.1, z); donk.walk(z * Math.PI * 2 / 1.1); drW(t); });
for (const z of [-5.5, 5.5]) { const g = P({ type: 'guard', robe: 0x7d2e20, trim: 0x2a3550, seed: 95 + z }, -73.5, 0.1, z, -Math.PI / 2); anim.push((t) => g.stand(t)); }
// soft contact shadows under the royal party and the other summit figures: in the s5 front shot the sun is behind
// the camera, so their cast shadows fall out of view and the figures would float on the paving
people.filter((p) => Math.abs(p.g.position.y - yTop) < 0.01).forEach((p) => addContactShadow(p, 0.42, 0.7)); // pass-6 figures N29: a dense core at the hem, not a wide stain
window.__people = people; window.__shadufs = shadufs;
// wildlife (fauna.js): doves, swallows, egret line in s1; waders on the low-water mud bar; pelicans; coracles
scene.add(Fauna.makeMudbar());
const birds = Fauna.makeBirds(); scene.add(birds.grp); anim.push(birds.update);
{
  const wd = []; const mb = (u, w, kind, ry) => { const p = Fauna.mudbarPoint(u, w); wd.push({ x: p.x, y: Math.max(p.y, L.RIVER.level - 0.12) - 0.04, z: p.z, kind, ry }); };
  [[0.12, 'great', 2.4], [0.19, 'little', 0.6], [0.24, 'little', 3.9], [0.33, 'great', 1.2], [0.43, 'heron', 2.2], [0.5, 'great', 5.0], [0.6, 'little', 1.8], [0.68, 'great', 3.0], [0.78, 'little', 4.4], [0.86, 'great', 2.0]]
    .forEach(([u, k, ry], i) => mb(u, 0.74 + (i % 3) * 0.04, k, ry));
  mb(0.04, -0.7, 'great', 4.0); mb(0.08, -0.78, 'little', 1.0);
  for (const [z, k, ry] of [[62, 'little', 1.2], [98, 'little', 4.1], [-150, 'great', 2], [-178, 'heron', 4.4]]) wd.push({ x: L.RIVER.xEast - (z < L.WALL_N.z ? 6 : 3) - 2.2, y: L.RIVER.level + 0.06, z, kind: k, ry });
  const waders = Fauna.wadingBirds(wd); scene.add(waders.grp); anim.push(waders.update);
  const pel = Fauna.pelicans([{ x: -108, z: 150, ry: 3.6 }, { x: -105.5, z: 154, ry: 3.3 }, { x: -110, z: 157.5, ry: 3.9 }]); scene.add(pel.grp); anim.push(pel.update);
}
const boats = Fauna.makeBoats(); scene.add(boats.grp); anim.push(boats.update);

/* ---------------- Post-processing ---------------- */
const rt = new THREE.WebGLRenderTarget(WIDTH, HEIGHT, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, camera));
const bokeh = new BokehPass(scene, camera, { focus: 100, aperture: 0.0, maxblur: 0.004 }); bokeh.enabled = false; composer.addPass(bokeh);
const bloom = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.28, 0.55, 0.92); composer.addPass(bloom);
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uRes: { value: new THREE.Vector2(WIDTH, HEIGHT) }, uFade: { value: 1 }, uBlack: { value: 0 }, uWhite: { value: 1 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse; uniform float uTime; uniform vec2 uRes; uniform float uFade; uniform float uBlack; uniform float uWhite; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uTime*7.13) * 43758.5453); }
    void main(){
      vec2 uv = vUv; vec2 c = uv - 0.5;
      // subtle lateral chromatic aberration toward the frame edges (anamorphic lens character)
      float ca = 0.0012 * dot(c,c) * 4.0;
      vec3 col = vec3(texture2D(tDiffuse, uv + c*ca).r, texture2D(tDiffuse, uv).g, texture2D(tDiffuse, uv - c*ca).b);
      // warm highlights / slightly teal-cool shadows
      float l = dot(col, vec3(0.299,0.587,0.114));
      col = mix(col, col*vec3(0.94,1.0,1.04), (1.0-smoothstep(0.0,0.45,l))*0.18);
      col = mix(col, col*vec3(1.07,1.0,0.9), smoothstep(0.35,1.0,l)*0.6);
      col *= vec3(1.03, 1.0, 0.95);
      col = mix(vec3(l), col, 1.08); // gentle saturation
      // filmic S-curve: deeper blacks, brighter highlights, mid-grey pivot
      vec3 cc = clamp(col, 0.0, 1.0); col = mix(col, cc*cc*(3.0-2.0*cc), 0.3);
      // black point (lifts haze-milky wides back to a true black)
      col = max(col - uBlack, 0.0) / (uWhite - uBlack);
      col = mix(col, 1.0 - 0.15 * exp(-(col - 0.85) / 0.15), step(0.85, col)); // soft shoulder: uWhite must not clip red on sunlit brick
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
let envBuilt = '';
function setTime(t) {
  G.uTime.value = t; grade.uniforms.uTime.value = t;
  for (const f of anim) f(t);
}
function frameShadow(target, radius) {
  sun.target.position.copy(target);
  sun.position.copy(target).addScaledVector(sunDir, 1500);
  // depth range tight around the framed volume -> precise depth, small constant bias; normal bias ~1.5 texels
  const c = sun.shadow.camera; c.left = -radius; c.right = radius; c.top = radius; c.bottom = -radius; c.near = Math.max(1, 1500 - 1.6 * radius); c.far = 1500 + 1.6 * radius; c.updateProjectionMatrix();
  sun.shadow.normalBias = 1.5 * (2 * radius / 4096); sun.shadow.bias = -0.5 * (2 * radius / 4096) / (3.2 * radius);
}
function render(view, t) {
  const envKey = (view.envKey ?? ('v' + Math.round(t))) + ':' + (view.sunAz ?? '');
  if (envKey !== envBuilt) { sunAt(view.envT ?? t, view.sunAz); updateEnv(); envBuilt = envKey; }
  sunAt(t, view.sunAz);
  setTime(t);
  camera.position.copy(view.pos); camera.up.set(0, 1, 0); camera.lookAt(view.target); sky.position.copy(view.pos);
  if (view.roll) camera.rotateZ(view.roll);
  camera.fov = view.fov; camera.near = view.near ?? 0.3; camera.updateProjectionMatrix();
  frameShadow(view.shadowCenter || view.target, view.shadowRadius || 160);
  bokeh.enabled = !!view.dof; if (view.dof) { bokeh.uniforms.focus.value = view.dof.focus ?? view.pos.distanceTo(view.target); bokeh.uniforms.aperture.value = view.dof.aperture; bokeh.uniforms.maxblur.value = view.dof.maxblur ?? 0.006; }
  grade.uniforms.uFade.value = view.fade ?? 1; grade.uniforms.uBlack.value = view.black ?? 0; grade.uniforms.uWhite.value = view.white ?? 1;
  bloom.threshold = view.bloomThreshold ?? 0.92;
  renderer.toneMappingExposure = BASE_EXPOSURE * (typeof view.exposure === 'function' ? view.exposure : (view.exposure ?? 1));
  composer.render();
}
window.renderAt = (t) => { const v = cameraAt(t); render(v, t); return v.shot; };
window.renderShot = (i, t) => { const v = cameraForShot(SHOTS[i], t); render(v, t); return v.shot; };
window.renderView = (o) => { render({ pos: new THREE.Vector3(...o.pos), target: new THREE.Vector3(...o.target), fov: o.fov || 35, shadowRadius: o.shadowRadius, shadowCenter: o.shadowCenter ? new THREE.Vector3(...o.shadowCenter) : null, dof: o.dof }, o.t ?? 0); };
window.SHOTS = SHOTS;
window.stats = () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, geos: renderer.info.memory.geometries });
window.ready = true;
