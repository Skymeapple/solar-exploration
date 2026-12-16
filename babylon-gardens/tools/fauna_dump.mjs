// Dump located sound sources for tools/audio.py: waders (the wader block of src/main.js, evaluated with fauna.js and
// layout.js in scope), the summit doves' perches, sparrow spots and hoopoe (src/lib/fauna.js), and the s5 musicians
// (harpist, lyre player in src/main.js).
// usage: node tools/fauna_dump.mjs -> JSON {waders, doves, sparrows, hoopoe, musicians: {harp, lyre}}
import fs from 'fs';
const img = (w = 1, h = 1) => ({ data: new Uint8ClampedArray(Math.max(1, w * h) * 4), width: w, height: h });
const ctx = new Proxy(function () {}, { get: (t, k) => (k === 'canvas' ? {} : (k === 'getImageData' ? (x, y, w, h) => img(w, h) : (k === 'createImageData' ? (w, h) => img(w, h) : ctx))),
  apply: () => ctx, set: () => true });
globalThis.document = globalThis.document || { createElement: () => ({ width: 0, height: 0, getContext: () => ctx, style: {} }) };
const Fauna = await import('../src/lib/fauna.js');
const L = await import('../src/lib/layout.js');
const main = fs.readFileSync(new URL('../src/main.js', import.meta.url), 'utf8');
const fsrc = fs.readFileSync(new URL('../src/lib/fauna.js', import.meta.url), 'utf8');
const top = L.TIERS[L.TIERS.length - 1]; const walkY = top.y1 + L.WALK; const soilY = top.y1 + (L.SOIL_TOP ?? 0.95); const yTop = walkY;
const out = {};
try {
  const a = main.indexOf('const wd = [];'), b = main.indexOf('Fauna.wadingBirds(wd)');
  out.waders = new Function('Fauna', 'L', main.slice(a, main.lastIndexOf('\n', b)) + '\nreturn wd;')(Fauna, L).map((w) => ({ x: w.x, y: w.y, z: w.z, kind: w.kind }));
} catch (e) { out.waders = []; }
const arr = (re, src) => { const m = src.match(re); return m ? new Function('return ' + m[1])() : []; };
out.doves = arr(/const perch = (\[[\s\S]*?\]);/, fsrc).map(([x, z, T]) => ({ x, y: Math.abs(z) > 5.5 ? soilY : walkY, z, T }));
out.sparrows = arr(/const spots = (\[\[[\s\S]*?\]\]);/, fsrc.slice(fsrc.indexOf('house sparrows'))).map(([x, z, w]) => ({ x, y: w ? walkY : soilY, z }));
const hm = fsrc.match(/hp\.position\.set\(\s*(-?[\d.]+)\s*,\s*([^,]+),\s*(-?[\d.]+)\s*\)/);
if (hm) { const yy = hm[2].trim(); out.hoopoe = [+hm[1], yy === 'walkY' ? walkY : yy === 'soilY' ? soilY : (isNaN(+yy) ? walkY : +yy), +hm[3]]; }
out.musicians = {};
for (const prop of ['harp', 'lyre']) {
  const m = main.match(new RegExp(`prop: '${prop}' \\}, (-?[\\d.]+), (\\w+), (-?[\\d.]+)`));
  if (m) out.musicians[prop] = [+m[1], m[2] === 'yTop' ? yTop + 1.2 : +m[2] + 1.2, +m[3]];   // ~instrument height above the walk
}
process.stdout.write(JSON.stringify(out));
