// Dump the shadufs as built in the scene, for tools/audio.py: pivot P, dip point D, pour point U, operator
// stand, timing, and a sampled trace of the bucket / spill (spill.visible = tilt > 0.3) from update(t).
// Basins follow architecture.js buildWaterStair (basin 0 = the river); makeShaduf is called exactly as in main.js.
// usage: node tools/shaduf_dump.mjs [t0 t1 dt] -> JSON [{k, P, D, U, stand, period, off, river, upper, lower, trace:[[t, bx,by,bz, spill, lift]]}]
import fs from 'fs';
import * as THREE from 'three';
// minimal DOM stub: people.js paints canvas textures, which are irrelevant to positions and timing
const img = (w = 1, h = 1) => ({ data: new Uint8ClampedArray(Math.max(1, w * h) * 4), width: w, height: h });
const ctx = new Proxy(function () {}, { get: (t, k) => (k === 'canvas' ? {} : (k === 'getImageData' ? (x, y, w, h) => img(w, h) : (k === 'createImageData' ? (w, h) => img(w, h) : ctx))),
  apply: () => ctx, set: () => true });
globalThis.document = { createElement: () => ({ width: 0, height: 0, getContext: () => ctx, style: {} }) };
const L = await import('../src/lib/layout.js');
const { makeShaduf } = await import('../src/lib/people.js');
const [t0, t1, dt] = (process.argv.length > 4 ? process.argv.slice(2).map(Number) : [16, 30, 0.02]);
// basins: parse the two basins.push lines of buildWaterStair so the dump follows architecture.js edits
const arch = fs.readFileSync(new URL('../src/lib/architecture.js', import.meta.url), 'utf8');
const body = arch.slice(arch.indexOf('export function buildWaterStair'));
const W = L.WATERSTAIR; const basins = [];
const m0 = body.match(/basins\.push\(\{\s*x:\s*([^,]+),\s*y:\s*([^,]+),\s*z:\s*([^,]+),\s*river: true/);
basins.push({ x: eval(m0[1].replace(/W\./g, 'W.').replace(/L\./g, 'L.')), y: eval(m0[2]), z: eval(m0[3]), river: true });
const loopHead = body.match(/for \(let k = (\d+); k <= W\.stages; k\+\+\) \{\s*const x = ([^;]+); const y = ([^;]+);/);
const bp = body.match(/basins\.push\(\{\s*x,\s*y:\s*([^,]+),\s*z:\s*([^}]+)\}\)/);
for (let k = +loopHead[1]; k <= W.stages; k++) { const x = eval(loopHead[2]); const y = eval(loopHead[3]); basins.push({ x, y: eval(bp[1]), z: eval(bp[2]) }); }
const V = (p) => [p.x, p.y, p.z];
const out = [];
for (let k = 0; k < W.stages; k++) {
  const lo = basins[k], hi = basins[k + 1];
  const sh = makeShaduf(new THREE.Vector3(lo.x, lo.y, lo.z), new THREE.Vector3(hi.x, hi.y, hi.z), lo.river ? 0.6 : hi.y - 0.45, 300 + k, { river: !!lo.river, quayX: L.RIVER.xEast });
  const trace = [];
  for (let t = t0; t <= t1 + 1e-9; t += dt) { const s = sh.update(t); trace.push([+t.toFixed(3), ...V(s.bucket), sh.grp.children.some((c) => false) ? 1 : 0, s.k, s.u]); }
  // spill visibility: the spill mesh is the last mesh using the transparent water material; read .visible per sample
  const spillMesh = sh.grp.children.find((c) => c.material && c.material.transparent && c.material.opacity === 0.55);
  for (const row of trace) { sh.update(row[0]); row[4] = spillMesh ? (spillMesh.visible ? 1 : 0) : 0; }
  out.push({ k, P: V(sh.P), D: V(sh.info.D), U: V(sh.info.U), stand: V(sh.stand), period: sh.period, off: sh.off, river: sh.river,
             lower: V(lo), upper: V(hi), ropeL: sh.info.ropeL, trace });
}
process.stdout.write(JSON.stringify(out));
