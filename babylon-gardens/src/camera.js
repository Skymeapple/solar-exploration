// Shot list: keyframed camera paths (centripetal Catmull-Rom), times in seconds of the final cut.
// Each shot is rendered with 0.5 s handles either side so the edit can dissolve between shots.
import * as THREE from 'three';
export const HANDLE = 0.5;
export const SHOTS = [
  { name: 's1_euphrates', t0: 0, t1: 9, shadowRadius: 220, shadowCenter: [-60, 0, 20],
    keys: [{ pos: [-186, 3.2, 255], target: [-80, 6, 70], fov: 36 }, { pos: [-172, 5.5, 178], target: [-55, 12, 22], fov: 36 }, { pos: [-152, 9.5, 102], target: [-28, 16, 0], fov: 36 }] },
  { name: 's2_establishing', t0: 9, t1: 18.5, shadowRadius: 420, shadowCenter: [40, 0, 40],
    keys: [{ pos: [-330, 55, -290], target: [10, 12, 40], fov: 34 }, { pos: [-300, 72, -210], target: [20, 10, 60], fov: 34 }, { pos: [-262, 92, -130], target: [30, 8, 80], fov: 34 }] },
  { name: 's3_shadufs', t0: 18.5, t1: 27.5, shadowRadius: 60, shadowCenter: [-60, 8, -68], dof: { aperture: 0.00012, maxblur: 0.005 },
    keys: [{ pos: [-75.5, 6.8, -78.5], target: [-67.5, 5.2, -66], fov: 40 }, { pos: [-66, 11.2, -79.5], target: [-58.5, 9.6, -66], fov: 40 }, { pos: [-56.5, 15.8, -80.5], target: [-49.5, 14.2, -66], fov: 40 }] },
  { name: 's4_cascades', t0: 27.5, t1: 37.5, shadowRadius: 120, shadowCenter: [-30, 10, -20],
    keys: [{ pos: [-79, 6, -47], target: [-56, 6, -24], fov: 40 }, { pos: [-71, 15, -49], target: [-40, 14, -22], fov: 40 }, { pos: [-59, 31, -51], target: [-6, 24, -16], fov: 40 }] },
  { name: 's5_summit', t0: 37.5, t1: 48, shadowRadius: 60, shadowCenter: [24, 25, 0], dof: { aperture: 0.00008, maxblur: 0.004 },
    keys: [{ pos: [17.0, 27.05, -1.4], target: [31, 26.7, 0], fov: 33 }, { pos: [19.2, 27.0, -1.0], target: [30, 26.65, 0], fov: 33 }, { pos: [21.2, 26.95, -0.7], target: [29, 26.6, 0], fov: 33 }] },
  { name: 's6_farewell', t0: 48, t1: 60, shadowRadius: 300, shadowCenter: [-20, 0, 10],
    keys: [{ pos: [21.6, 27.2, -0.6], target: [30, 26.8, 0], fov: 34 }, { pos: [-40, 45, 10], target: [20, 22, 0], fov: 38 }, { pos: [-170, 80, 70], target: [0, 14, 0], fov: 38 }, { pos: [-300, 108, 135], target: [20, 8, 20], fov: 38 }],
    fade: (t) => Math.min(1, Math.max(0, (60 - t) / 2.2)) },
];
const ease = (u) => u * u * (3 - 2 * u);
const lin = (u) => u;
export function cameraForShot(s, t) {
  const u = (t - s.t0) / (s.t1 - s.t0);
  // gentle ease only at film start/end, otherwise near-linear motion so cuts keep momentum
  const e = s === SHOTS[0] ? 0.15 * ease(u) + 0.85 * u : s === SHOTS[SHOTS.length - 1] ? 0.4 * ease(Math.min(1, Math.max(0, u))) + 0.6 * u : u;
  const pc = new THREE.CatmullRomCurve3(s.keys.map((k) => new THREE.Vector3(...k.pos)), false, 'centripetal');
  const tc = new THREE.CatmullRomCurve3(s.keys.map((k) => new THREE.Vector3(...k.target)), false, 'centripetal');
  // extrapolate a little for the handles
  const ec = Math.min(1, Math.max(0, e)); const over = e - ec;
  const pos = pc.getPoint(ec).add(pc.getTangent(ec).multiplyScalar(over * pc.getLength()));
  const target = tc.getPoint(ec).add(tc.getTangent(ec).multiplyScalar(over * tc.getLength()));
  const n = s.keys.length - 1; const fi = ec * n; const i = Math.min(n - 1, Math.floor(fi)); const f = fi - i;
  const fov = s.keys[i].fov + (s.keys[i + 1].fov - s.keys[i].fov) * f;
  return { shot: s.name, pos, target, fov, shadowRadius: s.shadowRadius, shadowCenter: s.shadowCenter ? new THREE.Vector3(...s.shadowCenter) : null, dof: s.dof, fade: s.fade ? s.fade(t) : 1 };
}
export function cameraAt(t) { const s = SHOTS.find((s) => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1]; return cameraForShot(s, t); }
// exported for the Node renderer (times only)
if (typeof window !== 'undefined') window.SHOT_TIMES = SHOTS.map((s) => ({ name: s.name, t0: s.t0, t1: s.t1 }));
