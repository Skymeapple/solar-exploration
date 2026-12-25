// Shot list: keyframed camera paths (centripetal Catmull-Rom), times in seconds of the final cut.
// Each shot is rendered with 0.5 s handles either side so the edit can dissolve between shots.
import * as THREE from 'three';
export const HANDLE = 0.5;
export const SHOTS = [
  { name: 's1_euphrates', t0: 0, t1: 9, shadowRadius: 220, shadowCenter: [-60, 0, 20], exposure: 1.0, black: 0.07, white: 0.88,
    keys: [{ pos: [-186, 3.2, 255], target: [-80, 6, 70], fov: 36 }, { pos: [-172, 5.5, 178], target: [-55, 12, 22], fov: 36 }, { pos: [-152, 9.5, 102], target: [-28, 16, 0], fov: 36 }] },
  { name: 's2_establishing', t0: 9, t1: 18.5, shadowRadius: 900, shadowCenter: [60, 0, 120], exposure: 1.0, black: 0.08, white: 0.90,
    keys: [{ pos: [-300, 48, -250], target: [-5, 15, -8], fov: 32 }, { pos: [-250, 58, -185], target: [-12, 15, -15], fov: 32 }, { pos: [-195, 66, -130], target: [-18, 15, -22], fov: 32 }] },
  { name: 's3_shadufs', t0: 18.5, t1: 27.5, shadowRadius: 70, shadowCenter: [-58, 10, -70], exposure: 1.2, dof: { aperture: 0.00008, maxblur: 0.004 },
    keys: [{ pos: [-88, 7, -97], target: [-60, 13, -66], fov: 24 }, { pos: [-84, 10.5, -98], target: [-56, 16, -66], fov: 24 }, /* nudged off an exact point: at t=27.5 it rendered a one-frame glitch */ { pos: [-79.987, 14.007, -99.011], target: [-52, 19, -66], fov: 24 }] },
  { name: 's4_cascades', t0: 27.5, t1: 37.5, shadowRadius: 120, shadowCenter: [-30, 10, -20], exposure: 1.2,
    keys: [{ pos: [-79, 6, -47], target: [-56, 6, -21], fov: 40 }, { pos: [-71, 15, -49], target: [-40, 14, -21], fov: 40 }, { pos: [-59, 31, -51], target: [-6, 24, -16], fov: 40 }] },
  // reverse angle from the pavilion door, over the party's backs, west down the arbour into the low sun
  { name: 's5a_reverse', t0: 37.5, t1: 42, shadowRadius: 50, shadowCenter: [30, 25, 0], exposure: 0.92, bloomThreshold: 0.96, sunAz: 260, dof: { aperture: 0.00007, maxblur: 0.004 }, /* aperture 0.00007: softens the stippled backlit cypress edges */
    keys: [{ pos: [44.0, 27.4, -0.2], target: [22, 26.8, 0.2], fov: 34 }, { pos: [43.5, 27.3, -0.15], target: [22, 26.8, 0.2], fov: 33 }, { pos: [43.0, 27.2, -0.1], target: [22, 26.8, 0.2], fov: 32 }] },
  { name: 's5_summit', t0: 42, t1: 48, shadowRadius: 50, shadowCenter: [26, 25, 0], exposure: 1.5, sunAz: 260, dof: { aperture: 0.00006, maxblur: 0.004 },
    keys: [{ pos: [14.2, 26.6, -1.2], target: [30.6, 26.9, 0.2], fov: 20 }, { pos: [15.35, 26.6, -0.85], target: [30.3, 26.88, 0.2], fov: 20.5 }, { pos: [16.5, 26.6, -0.5], target: [30, 26.85, 0.2], fov: 21 }] },
  // continuous from the last pose of s5 (no dissolve): rise over the stair head, then pull back over the river
  { name: 's6_farewell', t0: 48, t1: 60, envT: 42, shadowRadius: 300, shadowCenter: [-20, 0, 10], exposure: 1.0, easeInOut: true, dofAt: (t) => { const k = Math.min(1, Math.max(0, (t - 48) / 1.5)); return k >= 1 ? null : { aperture: 0.00006 * (1 - k) * (1 - k), maxblur: 0.004 }; }, exposureAt: (e) => { const sm = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }; return e < 0.17 ? 1.5 + 0.2 * sm(e / 0.17) : 1.7 - 0.7 * sm((e - 0.17) / 0.3); }, blackAt: (e) => 0.04 * Math.min(1, Math.max(0, (e - 0.3) / 0.3)), whiteAt: (e) => 1 - 0.08 * Math.min(1, Math.max(0, (e - 0.3) / 0.3)),
    sunAzAt: (t) => { const k = Math.min(1, Math.max(0, (t - 48) / 6)); const kk = k * k * (3 - 2 * k); return 260 + ((247 + t * 0.05) - 260) * kk; },
    shadowAt: (e) => { const k = Math.min(1, e / 0.45); return { r: 50 + (900 - 50) * k * k, c: [26 + (40 - 26) * k, 25 - 25 * k, 10 * k] }; },
    keys: [{ pos: [16.5, 26.6, -0.5], target: [30, 26.85, 0.2], fov: 21 }, { pos: [6, 32, -0.8], target: [32, 27, 0], fov: 26 }, { pos: [-60, 58, 8], target: [24, 32, -2], fov: 33 }, { pos: [-205, 73, 62], target: [20, 56, -5], fov: 36 }],
    fade: (t) => Math.min(1, Math.max(0, (60 - t) / 2.2)) },
];
const ease = (u) => u * u * (3 - 2 * u);
const smoother = (u) => u * u * u * (u * (u * 6 - 15) + 10);
export function cameraForShot(s, t) {
  const u = (t - s.t0) / (s.t1 - s.t0);
  // near-linear (constant speed) motion so cuts keep momentum; s1 eases in, s6 eases in & out (smootherstep)
  const uc = Math.min(1, Math.max(0, u));
  const e = s === SHOTS[0] ? 0.15 * ease(u) + 0.85 * u : s.easeInOut ? 0.018 * uc + 0.982 * smoother(uc) : u;
  const pc = new THREE.CatmullRomCurve3(s.keys.map((k) => new THREE.Vector3(...k.pos)), false, 'centripetal');
  const tc = new THREE.CatmullRomCurve3(s.keys.map((k) => new THREE.Vector3(...k.target)), false, 'centripetal');
  pc.arcLengthDivisions = 400; tc.arcLengthDivisions = 400;
  // arc-length (constant speed) sampling; extrapolate a little for the handles
  const ec = Math.min(1, Math.max(0, e)); const over = e - ec;
  const pos = pc.getPointAt(ec).add(pc.getTangentAt(ec).multiplyScalar(over * pc.getLength()));
  const target = tc.getPointAt(ec).add(tc.getTangentAt(ec).multiplyScalar(over * tc.getLength()));
  // fov follows the same arc-length fraction through the keys
  const lens = pc.getLengths(400); const L = lens[lens.length - 1]; const n = s.keys.length - 1;
  const kd = s.keys.map((_, i) => lens[Math.round((i / n) * 400)] / L);
  let i = 0; while (i < n - 1 && ec > kd[i + 1]) i++;
  const f = Math.min(1, Math.max(0, (ec - kd[i]) / Math.max(1e-6, kd[i + 1] - kd[i])));
  const fov = s.keys[i].fov + (s.keys[i + 1].fov - s.keys[i].fov) * ease(f);
  const sh = s.shadowAt ? s.shadowAt(ec) : { r: s.shadowRadius, c: s.shadowCenter };
  const sunAz = s.sunAzAt ? s.sunAzAt(t) : s.sunAz;
  return { shot: s.name, envKey: s.name + (s.sunAzAt ? ':' + Math.round(sunAz) : ''), envT: s.envT ?? s.t0, sunAz, black: s.blackAt ? s.blackAt(ec) : (s.black ?? 0), white: s.whiteAt ? s.whiteAt(ec) : (s.white ?? 1), bloomThreshold: s.bloomThreshold, pos, target, fov, shadowRadius: sh.r, shadowCenter: sh.c ? new THREE.Vector3(...sh.c) : null, near: s.name.startsWith('s2') ? 1.0 : s.name.startsWith('s6') ? Math.min(1.0, 0.3 + 1.4 * ec) : 0.3, dof: s.dofAt ? s.dofAt(t) : s.dof, exposure: s.exposureAt ? s.exposureAt(ec) : s.exposure, fade: s.fade ? s.fade(t) : 1 };
}
export function cameraAt(t) { const s = SHOTS.find((s) => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1]; return cameraForShot(s, t); }
// exported for the Node renderer (times only)
if (typeof window !== 'undefined') window.SHOT_TIMES = SHOTS.map((s) => ({ name: s.name, t0: s.t0, t1: s.t1 }));
