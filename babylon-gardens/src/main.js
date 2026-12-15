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
const su = sky.material.uniforms;
su.turbidity.value = 9.5; su.rayleigh.value = 2.2; su.mieCoefficient.value = 0.012; su.mieDirectionalG.value = 0.9;
const clouds = makeClouds(); scene.add(clouds);
const sun = new THREE.DirectionalLight(0xffffff, 3.2); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0001; sun.shadow.normalBias = 0.6; sun.shadow.radius = 2.5;
scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xb8c4d8, 0x8a6a48, 0.05); scene.add(hemi);
const sunDir = new THREE.Vector3();

// Late October, late afternoon at Babylon (32.5 N): sun low in the WSW, over the river.
function sunAt(t) {
  const elev = THREE.MathUtils.degToRad(8.0 - t * 0.075); // sinks ~8 degrees over the minute (time-lapse)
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
  // the IBL also gets a warm ground hemisphere (sunlit alluvium & brick) so shadowed faces receive bounce light
  const s3 = s2; const gd = new THREE.Mesh(new THREE.CircleGeometry(990, 48).rotateX(-Math.PI / 2).translate(0, -2, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.62, 0.44, 0.27).multiplyScalar(0.55), side: THREE.DoubleSide, fog: false })); s3.add(gd);
  const crt2 = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType }); new THREE.CubeCamera(1, 3000, crt2).update(renderer, s3);
  scene.environment = pmrem.fromCubemap(crt2.texture).texture; scene.environmentIntensity = 0.9;
  const skyEnv = pmrem.fromCubemap(crt.texture).texture; // sky only, for mirror-like surfaces
  scene.traverse((o) => { const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []; for (const m of ms) if (m.userData && m.userData.envExplicit !== undefined) { m.envMap = skyEnv; m.envMapIntensity = m.userData.envExplicit; m.needsUpdate = true; } });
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
{ const sl = new THREE.Mesh(new THREE.BoxGeometry(2.4, 3.4, L.MOAT.z1 - L.MOAT.z0 + 4).translate(L.RIVER.xEast + 1.2, -1.1, (L.MOAT.z0 + L.MOAT.z1) / 2), M.brickFar); sl.receiveShadow = true; sl.castShadow = true; scene.add(sl); } // sluice where the moat meets the river

const gardens = A.buildGardens(M); scene.add(gardens);
const pav = A.buildPavilion(M); scene.add(pav.grp);
const palace = A.buildPalace(M); scene.add(palace);
scene.add(A.buildWalls(M));
scene.add(A.buildZiggurat(M));
scene.add(A.buildBridge(M));
scene.add(A.buildNorthPalace(M));
const ws = A.buildWaterStair(M); scene.add(ws.grp);
const casc = W.buildCascades(scene, stillWater, ws.cistern); scene.add(casc.grp); anim.push((t) => casc.mats[0].userData.animate(t));
// water in the shadufs' basins
{
  const g = []; for (const b of ws.basins) { if (b.river) continue; const p = new THREE.PlaneGeometry(3.4, 2.0).rotateX(-Math.PI / 2).translate(b.x, b.y + 0.02, b.z); g.push(p); }
  for (const [x0, z0, x1, z1, y] of ws.water) g.push(new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, y, (z0 + z1) / 2));
  for (const p of g) { const m = new THREE.Mesh(p, stillWater); m.receiveShadow = true; scene.add(m); }
}

const reserved = [
  [-82, -260, 70, 160], [L.PALACE.x0 - 8, L.PALACE.z0 - 8, L.PALACE.x1 + 8, L.PALACE.z1 + 8],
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
// shadufs on the water stair, one operator each
const W0 = L.WATERSTAIR; const shadufs = [];
for (let k = 0; k < W0.stages; k++) {
  const lo = ws.basins[k], hi = ws.basins[k + 1];
  const sh = Life.makeShaduf(new THREE.Vector3(lo.x, lo.y, lo.z), new THREE.Vector3(hi.x, hi.y, hi.z), hi.y - 0.45, 300 + k);
  scene.add(sh.grp);
  const op = P({ type: 'labourer', robe: [0xcdbb98, 0xb9a27a, 0xd8c8a8][k % 3], trim: 0x7a5a3a, seed: 40 + k }, lo.x - 0.9, lo.y - 0.45, W0.z + 0.55, 0.35);
  shadufs.push({ sh, op });
}
anim.push((t) => shadufs.forEach(({ sh, op }) => { const s = sh.update(t); op.pull(1 - s.k); op.head.rotation.x = -0.25 * s.k; }));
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
const donk = Fauna.makeDonkey(); scene.add(donk.g);
const driver = P({ type: 'labourer', robe: 0xb59a74, trim: 0x5a3a2a, seed: 91 }, -68, 0.1, 50);
anim.push((t) => { const z = 70 - ((t * 1.0 + 30) % 160); donk.g.position.set(-67, 0.1, z); donk.g.rotation.y = Math.PI / 2; donk.walk(t * 5); driver.g.position.set(-66, 0.1, z - 1.8); driver.g.rotation.y = Math.PI; driver.walk(t * 4.2); });
for (const z of [-5.5, 5.5]) { const g = P({ type: 'courtier', robe: 0x8a2a20, trim: 0x2a2a2a, seed: 95 + z, prop: 'spear' }, -73.5, 0.1, z, -Math.PI / 2); anim.push((t) => g.idle(t * 0.4)); }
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
      col = mix(col, col*vec3(0.94,1.0,1.04), (1.0-smoothstep(0.0,0.45,l))*0.18);
      col = mix(col, col*vec3(1.07,1.0,0.9), smoothstep(0.35,1.0,l)*0.6);
      col *= vec3(1.03, 1.0, 0.95);
      col = mix(vec3(l), col, 1.08); // gentle saturation
      // filmic S-curve: deeper blacks, brighter highlights, mid-grey pivot
      vec3 cc = clamp(col, 0.0, 1.0); col = mix(col, cc*cc*(3.0-2.0*cc), 0.3);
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
  // depth range tight around the framed volume -> precise depth, small constant bias; normal bias ~1.5 texels
  const c = sun.shadow.camera; c.left = -radius; c.right = radius; c.top = radius; c.bottom = -radius; c.near = Math.max(1, 1500 - 1.6 * radius); c.far = 1500 + 1.6 * radius; c.updateProjectionMatrix();
  sun.shadow.normalBias = 1.5 * (2 * radius / 4096); sun.shadow.bias = -0.5 * (2 * radius / 4096) / (3.2 * radius);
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
  renderer.toneMappingExposure = BASE_EXPOSURE * (view.exposure ?? 1);
  composer.render();
}
window.renderAt = (t) => { const v = cameraAt(t); render(v, t); return v.shot; };
window.renderShot = (i, t) => { const v = cameraForShot(SHOTS[i], t); render(v, t); return v.shot; };
window.renderView = (o) => { render({ pos: new THREE.Vector3(...o.pos), target: new THREE.Vector3(...o.target), fov: o.fov || 35, shadowRadius: o.shadowRadius, shadowCenter: o.shadowCenter ? new THREE.Vector3(...o.shadowCenter) : null, dof: o.dof }, o.t ?? 0); };
window.SHOTS = SHOTS;
window.stats = () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles, geos: renderer.info.memory.geometries });
window.ready = true;
