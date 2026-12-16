// Shader patches shared by all materials:
//  * height-fog with sun in-scattering (atmospheric perspective, Mesopotamian dust haze)
//  * triplanar world-space mapping for masonry (no UV bookkeeping, correct brick scale everywhere)
//  * wind sway + leaf translucency for vegetation
import * as THREE from 'three';

export const G = {
  uTime: { value: 0 },
  fogSunDir: { value: new THREE.Vector3(0, 0.2, 1).normalize() },
  fogSunColor: { value: new THREE.Color(1.0, 0.75, 0.45) },
  uWind: { value: 1.0 },
};

const C = THREE.ShaderChunk;
C.fog_pars_vertex = `#ifdef USE_FOG\n varying vec3 vFogWorld;\n#endif`;
C.fog_vertex = `#ifdef USE_FOG
  vec4 fogWP = vec4( transformed, 1.0 );
  #ifdef USE_BATCHING
    fogWP = batchingMatrix * fogWP;
  #endif
  #ifdef USE_INSTANCING
    fogWP = instanceMatrix * fogWP;
  #endif
  vFogWorld = ( modelMatrix * fogWP ).xyz;
#endif`;
C.fog_pars_fragment = `#ifdef USE_FOG
  uniform vec3 fogColor; varying vec3 vFogWorld;
  uniform float fogDensity; uniform float fogNear; uniform float fogFar;
  uniform vec3 fogSunDir; uniform vec3 fogSunColor;
#endif`;
export const FOG_GLSL = `
  vec3 fogRay = vFogWorld - cameraPosition;
  float fogDist = length( fogRay );
  vec3 fogDirV = fogRay / max( fogDist, 1e-3 );
  float fogH = 0.012; float hc = max( cameraPosition.y, 0.0 ); float dy = fogRay.y;
  float hInt = abs( dy ) > 0.05 ? ( exp( -fogH * hc ) - exp( -fogH * ( hc + dy ) ) ) / ( fogH * dy ) : exp( -fogH * hc );
  float fogInt = fogDensity * fogDist * ( 0.25 + 0.75 * hInt );
  float fogFactor = 1.0 - exp( -fogInt );
  float sunAmt = pow( max( dot( fogDirV, fogSunDir ), 0.0 ), 6.0 );
  vec3 fogCol = mix( fogColor, fogSunColor, sunAmt * 0.85 );
`;
C.fog_fragment = `#ifdef USE_FOG
${FOG_GLSL}
  gl_FragColor.rgb = mix( gl_FragColor.rgb, fogCol, fogFactor );
#endif`;

// Chains onBeforeCompile hooks and wires shared uniforms.
function hook(m, key, fn) {
  const prev = m.userData._hooks || []; prev.push(fn); m.userData._hooks = prev;
  m.userData._key = (m.userData._key || '') + key;
  m.onBeforeCompile = (sh) => {
    sh.uniforms.fogSunDir = G.fogSunDir; sh.uniforms.fogSunColor = G.fogSunColor; sh.uniforms.uTime = G.uTime; sh.uniforms.uWind = G.uWind;
    for (const f of m.userData._hooks) f(sh);
  };
  m.customProgramCacheKey = () => m.userData._key;
}
export function patchFog(m) { if (!m.userData._hooks) hook(m, 'fog', () => { }); }

/* ---- Triplanar masonry ---- */
export function triplanar(m, scale = 0.25, normalScale = 1.0) {
  // texture repeats every 1/scale metres
  hook(m, `tri${scale}`, (sh) => {
    sh.uniforms.triScale = { value: scale }; sh.uniforms.triNS = { value: normalScale };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vTriPos; varying vec3 vTriN;')
      .replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
        { vec4 tp = vec4( transformed, 1.0 ); vec3 tn = objectNormal;
          #ifdef USE_INSTANCING
            tp = instanceMatrix * tp; tn = mat3( instanceMatrix ) * tn;
          #endif
          vTriPos = ( modelMatrix * tp ).xyz; vTriN = normalize( mat3( modelMatrix ) * tn ); }`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vTriPos; varying vec3 vTriN; uniform float triScale; uniform float triNS;
        vec3 triW() { vec3 w = pow( abs( normalize( vTriN ) ), vec3( 6.0 ) ); return w / ( w.x + w.y + w.z ); }`)
      .replace('#include <map_fragment>', `
        #ifdef USE_MAP
        { vec3 w = triW(); vec3 p = vTriPos * triScale;
          vec4 cx = texture2D( map, vec2( p.z, p.y ) ); vec4 cy = texture2D( map, vec2( p.x, p.z ) ); vec4 cz = texture2D( map, vec2( p.x, p.y ) );
          diffuseColor *= cx * w.x + cy * w.y + cz * w.z; }
        #endif`)
      .replace('#include <normal_fragment_maps>', `
        #ifdef USE_NORMALMAP
        { vec3 N = normalize( vTriN ); vec3 w = triW(); vec3 p = vTriPos * triScale;
          vec3 tX = texture2D( normalMap, vec2( p.z, p.y ) ).xyz * 2.0 - 1.0; tX.xy *= triNS;
          vec3 tY = texture2D( normalMap, vec2( p.x, p.z ) ).xyz * 2.0 - 1.0; tY.xy *= triNS;
          vec3 tZ = texture2D( normalMap, vec2( p.x, p.y ) ).xyz * 2.0 - 1.0; tZ.xy *= triNS;
          tX = vec3( tX.xy * vec2( sign( N.x ), 1.0 ) + N.zy, abs( tX.z ) * N.x );
          tY = vec3( tY.xy + N.xz, abs( tY.z ) * N.y );
          tZ = vec3( tZ.xy * vec2( -sign( N.z ), 1.0 ) + N.xy, abs( tZ.z ) * N.z );
          vec3 wn = normalize( tX.zyx * w.x + tY.xzy * w.y + tZ.xyz * w.z );
          normal = normalize( ( viewMatrix * vec4( wn, 0.0 ) ).xyz ); }
        #endif`);
  });
  // three needs a uv-less map path: force USE_MAP / USE_NORMALMAP defines with dummy uv
  return m;
}

/* ---- Vegetation: wind + translucency + outward-normal cards ---- */
export function foliage(m, { amp = 0.25, flutter = 0.04, transl = 0.6, keepNormals = true } = {}) {
  hook(m, `fol${amp}_${flutter}_${transl}_${keepNormals}`, (sh) => {
    sh.uniforms.uTransl = { value: transl };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uTime; uniform float uWind;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        { vec3 iw = vec3( 0.0 );
          #ifdef USE_INSTANCING
            iw = ( modelMatrix * instanceMatrix * vec4( 0.0, 0.0, 0.0, 1.0 ) ).xyz;
          #else
            iw = ( modelMatrix * vec4( 0.0, 0.0, 0.0, 1.0 ) ).xyz;
          #endif
          float h = max( transformed.y, 0.0 );
          float sway = ${amp.toFixed(3)} * uWind * h * 0.1;
          float ph = iw.x * 0.071 + iw.z * 0.053;
          transformed.x += ( sin( uTime * 1.1 + ph ) + 0.4 * sin( uTime * 2.3 + ph * 1.7 ) ) * sway;
          transformed.z += ( cos( uTime * 0.9 + ph * 1.3 ) ) * sway * 0.6;
          transformed += normal * sin( uTime * 5.0 + dot( transformed, vec3( 3.1, 2.3, 1.7 ) ) + ph ) * ${flutter.toFixed(3)} * uWind; }`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uTransl;')
      .replace('#include <fog_fragment>', `
        #ifdef USE_FOG
        { vec3 vd = normalize( vFogWorld - cameraPosition );
          float bl = pow( max( dot( vd, fogSunDir ), 0.0 ), 3.0 );
          gl_FragColor.rgb += diffuseColor.rgb * fogSunColor * uTransl * bl * 1.4; }
        #endif
        #include <fog_fragment>`);
    if (keepNormals) sh.fragmentShader = sh.fragmentShader.replace('normal *= faceDirection;', '');
  });
  return m;
}

// Collect all materials in the scene and ensure fog uniforms are wired.
export function finalizeMaterials(scene) {
  scene.traverse((o) => {
    if (!o.material) return; const ms = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of ms) if (m.fog !== false && !m.userData._hooks && !m.isShaderMaterial) patchFog(m);
  });
}
