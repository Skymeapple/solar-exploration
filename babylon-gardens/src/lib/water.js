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
      waterColor: { value: new THREE.Color(0.11, 0.13, 0.085) }, uSunI: { value: 6.0 }, tSky: { value: null },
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
        vec4 rr = texture2D(tDiffuse, ruv); vec3 Rd = reflect(-V, n); Rd.y = abs(Rd.y); vec3 skyR = textureCube(tSky, Rd).rgb; vec3 refl = mix(skyR, rr.rgb, rr.a);
        // silty Euphrates body colour lit by sun & sky
        vec3 body = waterColor * (0.35 + 0.65*max(sunDir.y,0.0)) * (sunColor*0.9 + vec3(0.25,0.3,0.35));
        vec3 col = mix(body, refl, clamp(fres*0.95 + 0.06, 0.0, 1.0));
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
  const m = new THREE.MeshStandardMaterial({ color: 0x3c4636, roughness: 0.06, metalness: 0.0, normalMap: n, normalScale: new THREE.Vector2(0.25, 0.25), envMapIntensity: 1.4 });
  m.userData.animate = (t) => { n.offset.set(t * 0.01, t * 0.017); };
  return m;
}

export function buildCascades(scene, waterMat) {
  const grp = new THREE.Group(); grp.name = 'cascades';
  const map = T.cascadeTexture({}); map.wrapS = map.wrapT = THREE.RepeatWrapping;
  const fallMat = new THREE.MeshStandardMaterial({ map, transparent: true, opacity: 1.0, roughness: 0.08, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.5 });
  fallMat.userData.animate = (t) => { map.offset.y = t * 1.6; };
  const rills = [], falls = [], foamPts = [];
  const add = (g, list) => list.push(g);
  for (const t of L.TIERS) {
    for (const z of L.CASCADE_Z) {
      // sheet of water over the arcade face of this tier, from its parapet down to the terrace below
      const top = t.y1 + 0.55, bot = t.y0 + (t.i ? 0.4 : 0.05); const h = top - bot;
      const g = new THREE.PlaneGeometry(3.2, h, 1, 8); g.rotateY(-Math.PI / 2);
      const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); const s = (h / 2 - y) / h; p.setX(i, -0.35 - 1.1 * s * s); }
      g.translate(t.xw, bot + h / 2, z); g.computeVertexNormals(); falls.push(g);
      foamPts.push([t.xw - 1.4, bot + 0.2, z]);
      // rill (channel) across this tier's terrace, feeding the fall at its west edge
      const xEnd = L.TIERS[t.i + 1] ? L.TIERS[t.i + 1].xw : 14;
      if (t.i < 4) rills.push([t.xw + 0.5, t.y1 + 0.37, z, xEnd - 0.5]);
    }
  }
  // summit rill from the cistern to both cascade heads
  rills.push([14, L.TIERS[4].y1 + 0.37, 0, 14]);
  // ground pool at the foot of each lowest cascade, draining to the river
  const fallsMesh = new THREE.Mesh(mergeAll(falls), fallMat); fallsMesh.renderOrder = 2; grp.add(fallsMesh);
  // rills: channel water + bitumen-lined edges
  const rg = [], edge = [];
  for (const [x0, y, z, x1] of rills) {
    if (x0 === x1) { // N-S summit rill
      rg.push(boxG(13.3, y + 0.02, -38, 14.7, y + 0.05, 24.8)); edge.push(boxG(12.9, y - 0.2, -38, 13.3, y + 0.15, 24.8), boxG(14.7, y - 0.2, -38, 15.1, y + 0.15, 24.8));
      for (const zz of L.CASCADE_Z) rg.push(boxG(12.4, y + 0.02, zz - 0.7, 13.3, y + 0.05, zz + 0.7));
      continue;
    }
    rg.push(boxG(x0, y + 0.02, z - 0.7, x1, y + 0.05, z + 0.7));
    edge.push(boxG(x0, y - 0.2, z - 1.1, x1, y + 0.15, z - 0.7), boxG(x0, y - 0.2, z + 0.7, x1, y + 0.15, z + 1.1));
    // basin where the fall from above lands
    rg.push(boxG(x1 - 3.2, y + 0.03, z - 2.2, x1 - 0.2, y + 0.06, z + 2.2));
    edge.push(boxG(x1 - 3.6, y - 0.2, z - 2.6, x1 - 0.2, y + 0.3, z - 2.2), boxG(x1 - 3.6, y - 0.2, z + 2.2, x1 - 0.2, y + 0.3, z + 2.6), boxG(x1 - 3.6, y - 0.2, z - 2.6, x1 - 3.2, y + 0.3, z + 2.6));
  }
  for (const z of L.CASCADE_Z) { rg.push(boxG(-66, 0.05, z - 2.5, -61, 0.1, z + 2.5), boxG(L.RIVER.xEast, 0.05, z - 0.6, -66, 0.1, z + 0.6)); edge.push(boxG(-66.4, -0.2, z - 2.9, -61, 0.4, z - 2.5), boxG(-66.4, -0.2, z + 2.5, -61, 0.4, z + 2.9)); }
  const wm = new THREE.Mesh(mergeAll(rg), waterMat); wm.receiveShadow = true; grp.add(wm);
  const bm = new THREE.Mesh(mergeAll(edge), new THREE.MeshStandardMaterial({ color: 0x2a221c, roughness: 0.6 })); bm.receiveShadow = true; bm.castShadow = true; grp.add(bm);
  // spray/foam particles at the foot of every fall
  const r = mulberry32(5); const N = foamPts.length * 70; const pos = new Float32Array(N * 3); const seeds = new Float32Array(N);
  foamPts.forEach(([x, y, z], k) => { for (let i = 0; i < 70; i++) { const j = k * 70 + i; pos[j * 3] = x + (r() - 0.5) * 1.6; pos[j * 3 + 1] = y + r() * 0.8; pos[j * 3 + 2] = z + (r() - 0.5) * 3.6; seeds[j] = r(); } });
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); pg.setAttribute('seed', new THREE.BufferAttribute(seeds, 1));
  const pm = new THREE.PointsMaterial({ map: T.softSprite(), size: 0.9, transparent: true, opacity: 0.35, depthWrite: false, color: 0xe8f0f0, sizeAttenuation: true });
  pm.onBeforeCompile = (sh) => { sh.uniforms.uTime = G.uTime; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime; attribute float seed;').replace('#include <begin_vertex>', '#include <begin_vertex>\n float ph = fract(uTime*0.8 + seed); transformed.y += ph*1.2; transformed.x -= ph*0.8;'); };
  pm.customProgramCacheKey = () => 'foam';
  const pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 3; grp.add(pts);
  return { grp, mats: [fallMat, waterMat] };
}

function boxG(x0, y0, z0, x1, y1, z1) { const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return g.toNonIndexed(); }
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
function mergeAll(gs) { return mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g))); }

export function buildMoat(waterMat) {
  const g = new THREE.PlaneGeometry(3200, L.MOAT.z1 - L.MOAT.z0); g.rotateX(-Math.PI / 2); g.translate(1400, -1.4, (L.MOAT.z0 + L.MOAT.z1) / 2);
  const m = new THREE.Mesh(g, waterMat); m.receiveShadow = true; m.name = 'moat'; return m;
}
