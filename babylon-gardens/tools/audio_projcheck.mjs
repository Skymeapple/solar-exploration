import * as THREE from 'three';
import { SHOTS, cameraForShot } from '../src/camera.js';
import fs from 'fs';
const E = JSON.parse(fs.readFileSync(process.argv[2])).events;
const s3 = SHOTS.find(s => s.name === 's3_shadufs');
let ok = 0, n = 0, maxd = 0;
for (const e of E) {
  const c = cameraForShot(s3, e.tmid);
  const cam = new THREE.PerspectiveCamera(c.fov, 1920 / 804, 0.1, 5000);
  cam.position.copy(c.pos); cam.lookAt(c.target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const v = new THREE.Vector3(...e.src).project(cam);
  n++; if (Math.sign(v.x) === Math.sign(e.x_ndc) || Math.abs(v.x) < 0.02) ok++;
  if (Math.abs(v.x) < 3) maxd = Math.max(maxd, Math.abs(v.x - e.x_ndc));
}
console.log(`three.js projection sign agrees ${ok}/${n}; max |dx_ndc| (on/near screen) ${maxd.toFixed(3)}`);
