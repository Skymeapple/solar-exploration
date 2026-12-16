// Euphrates (planar reflection), garden pools/rills, and cascades.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import * as T from './textures.js';
import { G, FOG_GLSL } from './materials.js';
import * as L from './layout.js';
import { mulberry32 } from './rng.js';

let NORMAL;
const normalTex = () => NORMAL || (NORMAL = T.waterNormalTexture({}));

export function buildRiver(scene, fog) {
  const len = 6000; const w = L.RIVER.xEast - L.RIVER.xWest;
  const geo = new THREE.PlaneGeometry(w, len);
  const shader = {
    name: 'EuphratesShader', defines: (new URLSearchParams(location.search)).get('dbg') ? { DEBUG_REFL: 1 } : {},
    uniforms: {
      color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null },
      tNormal: { value: normalTex() }, uTime: G.uTime, sunDir: G.fogSunDir, sunColor: G.fogSunColor,
      fogColor: { value: fog.color }, fogDensity: { value: fog.density }, fogSunDir: G.fogSunDir, fogSunColor: G.fogSunColor,
      waterColor: { value: new THREE.Color(0.37, 0.41, 0.31).multiplyScalar(0.62) }, uSunI: { value: 6.0 }, tSky: { value: null },
    },
    vertexShader: /* glsl */`
      uniform mat4 textureMatrix; varying vec4 vUvR; varying vec3 vFogWorld;
      void main(){ vUvR = textureMatrix * vec4(position,1.0); vec4 wp = modelMatrix*vec4(position,1.0); vFogWorld = wp.xyz; gl_Position = projectionMatrix*viewMatrix*wp; }`,
    fragmentShader: /* glsl */`
      uniform sampler2D tDiffuse; uniform sampler2D tNormal; uniform float uTime; uniform vec3 sunDir; uniform vec3 sunColor;
      uniform vec3 fogColor; uniform float fogDensity; uniform vec3 fogSunDir; uniform vec3 fogSunColor; uniform vec3 waterColor; uniform float uSunI; uniform samplerCube tSky;
      varying vec4 vUvR; varying vec3 vFogWorld;
      vec3 sampleN(vec2 p){ return texture2D(tNormal,p).xzy*2.0-1.0; }
      void main(){
        vec2 p = vFogWorld.xz;
        // river flows south (+z): current advects ripples
        vec3 n = sampleN(p*0.021 + vec2(0.0, -uTime*0.018)) + sampleN(p*0.063 + vec2(uTime*0.006, -uTime*0.04)) + 0.5*sampleN(p*0.19 + vec2(-uTime*0.02,-uTime*0.07));
        n = normalize(vec3(n.x*0.55, 3.0, n.z*0.55));
        vec3 V = normalize(cameraPosition - vFogWorld); float dist = length(cameraPosition - vFogWorld);
        float fres = 0.025 + 0.975*pow(1.0 - max(dot(n,V),0.0), 5.0);
        vec2 ruv = vUvR.xy / vUvR.w + n.xz * 0.022 * clamp(80.0/dist, 0.2, 1.0);
        vec4 rr = texture2D(tDiffuse, ruv); vec3 Rd = reflect(-V, n); Rd.y = abs(Rd.y); vec3 skyR = textureCube(tSky, Rd).rgb; float ra = smoothstep(0.25, 0.75, rr.a); vec3 refl = mix(skyR, rr.rgb / max(rr.a, 0.05), ra); // coverage-thresholded: no sky speckle through alpha-tested leaves
        // silty Euphrates body colour lit by sun & sky
        vec3 body = waterColor * (0.35 + 0.65*max(sunDir.y,0.0)) * (sunColor*0.9 + vec3(0.25,0.3,0.35));
        vec3 col = mix(body, refl, clamp(fres*0.7 + 0.04, 0.0, 1.0));
        vec3 H = normalize(sunDir + V); float spec = pow(max(dot(n,H),0.0), 420.0) * uSunI + pow(max(dot(n,H),0.0), 60.0)*0.18;
        col += sunColor * spec;
        gl_FragColor = vec4(col,1.0);
        #ifdef DEBUG_REFL
        gl_FragColor = vec4(refl,1.0);
        #endif
        ${FOG_GLSL}
        gl_FragColor.rgb = mix(gl_FragColor.rgb, fogCol, fogFactor);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  };
  const river = new Reflector(geo, { textureWidth: 1280, textureHeight: 540, clipBias: 0.002, shader, multisample: 0 });
  const U = river.material.uniforms; U.uTime = G.uTime; U.sunDir = G.fogSunDir; U.sunColor = G.fogSunColor; U.fogSunDir = G.fogSunDir; U.fogSunColor = G.fogSunColor; U.fogColor = { value: fog.color };
  river.rotation.x = -Math.PI / 2; river.position.set((L.RIVER.xEast + L.RIVER.xWest) / 2, L.RIVER.level, 0); river.name = 'euphrates';
  return river;
}

// Small still water surfaces (pools, rills, moat, shaduf basins) use the environment map for reflection
export function hookSkyless(river, sky, renderer) {
  const orig = river.onBeforeRender;
  river.onBeforeRender = function (r, s, c) { const hide = Array.isArray(sky) ? sky : [sky]; hide.forEach((o) => (o.visible = false)); const cc = new THREE.Color(); r.getClearColor(cc); const ca = r.getClearAlpha(); r.setClearColor(0x000000, 0); orig.call(this, r, s, c); r.setClearColor(cc, ca); hide.forEach((o) => (o.visible = true)); };
}

export function stillWaterMaterial() {
  const n = normalTex().clone(); n.needsUpdate = true; n.wrapS = n.wrapT = THREE.RepeatWrapping; n.repeat.set(0.3, 0.3);
  const m = new THREE.MeshStandardMaterial({ color: 0x141a14, roughness: 0.04, metalness: 0.0, normalMap: n, normalScale: new THREE.Vector2(0.2, 0.2), envMapIntensity: 1.0 });
  m.userData.envExplicit = 1.0;
  m.userData.animate = (t) => { n.offset.set(t * 0.01, t * 0.017); };
  return m;
}

export function buildCascades(scene, waterMat, cistern, M = null) {
  // Narrow chutes (spouts) at z = CASCADE_Z, on solid piers of each terrace's west wall:
  // summit cistern -> channel along the summit's west edge -> notch in the parapet -> chute -> raised basin
  // at the foot of the wall on the terrace below -> rill across that terrace (bridged where the walk crosses)
  // -> next notch ... -> ground basin on the quay -> covered drain -> outfall into the Euphrates.
  const grp = new THREE.Group(); grp.name = 'cascades';
  const map = T.cascadeTexture({}); map.wrapS = map.wrapT = THREE.RepeatWrapping; map.repeat.set(0.35, 1);
  const fallMat = new THREE.MeshStandardMaterial({ map, color: 0xe8f0ee, transparent: true, opacity: 0.96, roughness: 0.25, depthWrite: false, side: THREE.DoubleSide });
  fallMat.userData.envExplicit = 0.8;
  fallMat.userData.animate = (t) => { map.offset.y = t * 1.6; };
  const falls = [], foamPts = [], rg = [], edge = [], stone = [], wet = [];
  const WK = L.WALK, CW = 1.6;
  const chute = (xTop, yTop, yBot, z, w = CW, face = null) => {
    if (face !== null) wet.push(boxG(face - 0.01, yBot, z - w / 2 - 0.1, face + 0.005, yTop - 0.3, z + w / 2 + 0.1)); // dark wet brick behind the fall (from 0.3 m below the lip, only a little wider than the sheet)
    const h = yTop - yBot; const g = new THREE.PlaneGeometry(w, h, 1, 10); g.rotateY(-Math.PI / 2);
    const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); const s = Math.min(1, Math.max(0, (h / 2 - y) / h)); p.setX(i, -0.25 - 0.9 * Math.sqrt(s) * s); p.setZ(i, p.getZ(i) * (1 + 0.25 * s)); }
    g.translate(xTop, yBot + h / 2, z); g.computeVertexNormals(); falls.push(g); foamPts.push([xTop - 1.0, yBot + 0.05, z, w]);
  };
  const channel = (x0, z0, x1, z1, yw, k = 0.22, top = 0.12, cheeks = edge) => { // water surface yw, bitumen-lined edges (top: cheek height above the water)
    rg.push(boxG(x0, yw - 0.03, z0, x1, yw, z1));
    if (z1 - z0 < x1 - x0) cheeks.push(boxG(x0, yw - 0.35, z0 - k, x1, yw + top, z0), boxG(x0, yw - 0.35, z1, x1, yw + top, z1 + k));
    else cheeks.push(boxG(x0 - k, yw - 0.35, z0, x0, yw + top, z1), boxG(x1, yw - 0.35, z0, x1 + k, yw + top, z1));
  };
  const basin = (x0, z0, x1, z1, yb, yw) => { // raised kerbed basin from floor yb, water yw
    rg.push(boxG(x0, yw - 0.03, z0, x1, yw, z1)); const k = 0.25, top = yw + 0.1;
    stone.push(boxG(x0 - k, yb, z0 - k, x1 + k, top, z0), boxG(x0 - k, yb, z1, x1 + k, top, z1 + k), boxG(x0 - k, yb, z0, x0, top, z1), boxG(x1, yb, z0, x1 + k, top, z1));
  };
  for (const t of L.TIERS) for (const z of L.CASCADE_Z) {
    const yw = t.y1 + WK + 0.05;   // channel water on this terrace
    // stone spout lip through the parapet notch
    stone.push(boxG(t.xw - 0.55, t.y1 + WK - 0.15, z - 1.0, t.xw + 0.7, t.y1 + WK - 0.02, z + 1.0));
    stone.push(boxG(t.xw - 0.55, t.y1 + WK - 0.02, z - 1.0, t.xw + 0.7, t.y1 + WK + 0.3, z - 0.82), boxG(t.xw - 0.55, t.y1 + WK - 0.02, z + 0.82, t.xw + 0.7, t.y1 + WK + 0.3, z + 1.0));
    rg.push(boxG(t.xw - 0.55, yw - 0.06, z - 0.82, t.xw + 0.7, yw - 0.03, z + 0.82));
    // receiving basin at the foot of this wall
    const below = L.TIERS[t.i - 1];
    const fy = below ? below.y1 + WK : 0.1; const by = fy + 0.42;
    chute(t.xw - 0.55, yw - 0.05, by, z, CW, t.xw);
    basin(t.xw - 1.9, z - 1.3, t.xw - 0.02, z + 1.3, fy, by);
    // rill across this terrace from the basin at the foot of the next wall (or the summit channel) to the lip
    const nx = L.TIERS[t.i + 1];
    if (nx) {
      channel(t.xw + 0.7, z - 0.35, nx.xw - 1.9 - 0.25, z + 0.35, yw, 0.22, 0.03);
      // slab bridge where the walk at the foot of the next wall crosses the rill
      stone.push(boxG(nx.xw - 3.2, t.y1 + WK, z - 0.75, nx.xw - 2.15, t.y1 + WK + 0.09, z + 0.75), boxG(nx.xw - 3.3, t.y1 + WK, z - 0.75, nx.xw - 3.2, t.y1 + WK + 0.05, z + 0.75), boxG(nx.xw - 2.15, t.y1 + WK, z - 0.75, nx.xw - 2.05, t.y1 + WK + 0.05, z + 0.75));
      // overflow spout from the basin into the rill
      stone.push(boxG(nx.xw - 2.4, nx.y0 + WK + 0.3, z - 0.15, nx.xw - 2.0, nx.y0 + WK + 0.38, z + 0.15));
    } else {
      channel(t.xw + 0.7, z - 0.35, L.SUMMIT_RILL_X - 0.4, z + 0.35, yw, 0.22, 0.03);
    }
  }
  // summit: outlet from the cistern, then N-S channel along x = SUMMIT_RILL_X, bridged at the stair head
  const t4 = L.TIERS[4], yw4 = t4.y1 + WK + 0.05, X = L.SUMMIT_RILL_X;
  if (cistern) { // horizontal stone spout through the cistern's west wall, falling into the summit channel
    const ox = cistern.outlet.x, oz = cistern.outlet.z;
    channel(X - 0.4, oz - 0.35, ox - 0.3, oz + 0.35, yw4, 0.22, 0.03);
    stone.push(boxG(ox - 0.7, cistern.y - 0.22, oz - 0.2, ox + 0.1, cistern.y - 0.1, oz + 0.2), boxG(ox - 0.7, cistern.y - 0.1, oz - 0.2, ox + 0.1, cistern.y - 0.02, oz - 0.14), boxG(ox - 0.7, cistern.y - 0.1, oz + 0.14, ox + 0.1, cistern.y - 0.02, oz + 0.2));
    if (cistern.y - 0.15 - yw4 > 0.2) chute(ox - 0.45, cistern.y - 0.15, yw4, oz, 0.3);
  }
  channel(X - 0.4, (cistern ? cistern.outlet.z - 0.35 : -24), X + 0.4, L.CASCADE_Z[1] + 0.35, yw4, 0.22, 0.03);
  stone.push(boxG(X - 0.75, t4.y1 + WK, -L.STAIR_W / 2 - 1.2, X + 0.75, t4.y1 + WK + 0.09, L.STAIR_W / 2 + 1.2)); // flush slab bridge at the stair head
  // ground level: drain from each ground basin across the quay to an outfall in the river wall
  for (const z of L.CASCADE_Z) {
    const x0 = L.TIERS[0].xw - 1.9;
    channel(L.RIVER.xEast - 3, z - 0.3, x0 - 0.25, z + 0.3, 0.05, 0.22, 0.07, stone); // stone-cheeked // sunk flush with the promenade, through a cut in the quay coping
    stone.push(boxG(L.RIVER.xEast - 3.6, -0.05, z - 0.45, L.RIVER.xEast, 0.02, z + 0.45));
    chute(L.RIVER.xEast - 2.8, 0.04, L.RIVER.level, z, 0.55);
  }
  const fallsMesh = new THREE.Mesh(mergeAll(falls), fallMat); fallsMesh.renderOrder = 2; grp.add(fallsMesh);
  const wetM = new THREE.Mesh(mergeAll(wet), (M && M.brick ? (() => { const m = M.brick.clone(); m.color = new THREE.Color(0x8a7a68); m.roughness = 0.3; if (M.brick.onBeforeCompile) { m.onBeforeCompile = M.brick.onBeforeCompile; m.customProgramCacheKey = () => 'wet-brick'; } return m; })() : new THREE.MeshStandardMaterial({ color: 0x726250, roughness: 0.4 }))); wetM.receiveShadow = true; grp.add(wetM);
  const wm = new THREE.Mesh(mergeAll(rg), waterMat); wm.receiveShadow = true; grp.add(wm);
  const bm = new THREE.Mesh(mergeAll(edge), new THREE.MeshStandardMaterial({ color: 0x2a221c, roughness: 0.6 })); bm.receiveShadow = true; bm.castShadow = true; grp.add(bm);
  const sm = new THREE.Mesh(mergeAll(stone), new THREE.MeshStandardMaterial({ color: 0xb8a487, roughness: 0.85 })); sm.receiveShadow = true; sm.castShadow = true; sm.name = 'stone-lips'; grp.add(sm);
  // fine spray where each chute strikes its basin
  const r = mulberry32(5); const NP = 90; const N = foamPts.length * NP; const pos = new Float32Array(N * 3); const seeds = new Float32Array(N);
  foamPts.forEach(([x, y, z, w], k) => { for (let i = 0; i < NP; i++) { const j = k * NP + i; const k2 = Math.min(1, w / 1.6); pos[j * 3] = x + (r() - 0.5) * 0.8 * k2; pos[j * 3 + 1] = y + r() * 0.3 * k2 - (i >= NP * k2 * k2 ? 500 : 0); pos[j * 3 + 2] = z + (r() - 0.5) * (w + 0.2); seeds[j] = r(); } }); // fewer, tighter puffs on narrow spouts
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); pg.setAttribute('seed', new THREE.BufferAttribute(seeds, 1));
  const pm = new THREE.PointsMaterial({ map: T.softSprite(), size: 0.8, transparent: true, opacity: 0.45, depthWrite: false, color: 0xe8f0f0, sizeAttenuation: true });
  pm.onBeforeCompile = (sh) => { sh.uniforms.uTime = G.uTime; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime; attribute float seed;').replace('#include <begin_vertex>', '#include <begin_vertex>\n float ph = fract(uTime*0.9 + seed); transformed.y += ph*0.5; transformed.x -= ph*0.4;'); };
  pm.customProgramCacheKey = () => 'foam';
  const pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 3; grp.add(pts);
  return { grp, mats: [fallMat, waterMat] };
}

function boxG(x0, y0, z0, x1, y1, z1) { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return g.toNonIndexed(); }
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
function mergeAll(gs) { return mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g))); }

export function buildMoat(waterMat) {
  // outer moat from the river's east bank to the outer wall's return; inner moat before the city walls east of it
  const grp = new THREE.Group(); grp.name = 'moat';
  for (const [x0, x1, z0, z1] of [[L.RIVER.xEast, L.MOAT.x1, L.MOAT.z0, L.MOAT.z1], [L.MOAT2.x0, L.MOAT2.x1, L.MOAT2.z0, L.MOAT2.z1]]) {
    const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, -1.4, (z0 + z1) / 2);
    const m = new THREE.Mesh(g, waterMat); m.receiveShadow = true; grp.add(m);
  }
  return grp;
}
