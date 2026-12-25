// High altocumulus/cirrus deck lit by the low sun (procedural fbm), drawn just after the sky.
import * as THREE from 'three';
import { G } from './materials.js';
export function makeClouds() {
  const geo = new THREE.PlaneGeometry(90000, 90000, 1, 1); geo.rotateX(Math.PI / 2);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: false,
    uniforms: { uTime: G.uTime, sunDir: G.fogSunDir, sunColor: G.fogSunColor, uCam: { value: new THREE.Vector3() } },
    vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `
      uniform float uTime; uniform vec3 sunDir; uniform vec3 sunColor; varying vec3 vW;
      float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float noise(vec2 p){ vec2 i=floor(p), f=fract(p); vec2 u=f*f*(3.0-2.0*f);
        return mix(mix(hash(i),hash(i+vec2(1,0)),u.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x), u.y); }
      float fbm(vec2 p){ float s=0.0,a=0.5; for(int i=0;i<6;i++){ s+=a*noise(p); p=p*2.03+vec2(1.7,9.2); a*=0.5; } return s; }
      void main(){
        vec2 p = vW.xz*0.00022 + vec2(uTime*0.0016, uTime*0.0006);
        float n = fbm(p + 0.35*vec2(fbm(p*1.7), fbm(p*1.7+3.1)));
        float streak = fbm(vec2(p.x*0.6, p.y*3.0) + 7.0);
        float d = smoothstep(0.52, 0.78, n*0.75 + streak*0.35);
        vec3 V = normalize(vW - cameraPosition);
        float horizon = smoothstep(0.0, 0.10, V.y);
        float fwd = pow(max(dot(V, sunDir), 0.0), 4.0);
        // thin edges glow gold, thick cores pick up a cooler mauve underside
        vec3 lit = sunColor * (1.1 + 3.0*fwd) * vec3(1.0,0.8,0.62);
        // underside: blue skylight from above + warm bounce, darker in thick cores
        vec3 skyl = vec3(0.42,0.50,0.66)*0.75 + vec3(0.30,0.20,0.14)*0.35;
        vec3 shade = mix(skyl, vec3(0.50,0.42,0.44)*0.8, 0.5);
        vec3 col = mix(lit, shade, smoothstep(0.35, 1.0, d)*0.6);
        gl_FragColor = vec4(col*0.85, d*0.75*horizon);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const m = new THREE.Mesh(geo, mat); m.position.y = 3200; m.renderOrder = -9; m.frustumCulled = false; m.name = 'clouds';
  return m;
}
