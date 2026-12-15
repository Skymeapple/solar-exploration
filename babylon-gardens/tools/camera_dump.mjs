// Dump every shot's camera (pos, target, fov) for tools/audio.py, which pans synced sound
// effects with the camera's real basis. Each shot is sampled over [t0 - 0.5, t1 + 0.5] (its handles).
// usage: node tools/camera_dump.mjs [step]  ->  JSON {shotName: [[t, px,py,pz, tx,ty,tz, fov], ...]}
import { SHOTS, cameraForShot } from '../src/camera.js';
const dt = Number(process.argv[2] || 0.05);
const out = {};
for (const s of SHOTS) {
  const rows = [];
  const n = Math.round((s.t1 - s.t0 + 1) / dt);
  for (let i = 0; i <= n; i++) {
    const t = s.t0 - 0.5 + i * dt; const c = cameraForShot(s, t);
    rows.push([+t.toFixed(4), c.pos.x, c.pos.y, c.pos.z, c.target.x, c.target.y, c.target.z, c.fov]);
  }
  out[s.name] = rows;
}
process.stdout.write(JSON.stringify(out));
