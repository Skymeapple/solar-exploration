// Dump located bird sources for tools/audio.py (call panning): the waders built in src/main.js
// (its wader block is evaluated with fauna.js / layout.js in scope) and the hoopoe in fauna.js.
// usage: node tools/fauna_dump.mjs -> JSON {waders: [{x,y,z,kind}], hoopoe: [x,y,z]}
import fs from 'fs';
import * as Fauna from '../src/lib/fauna.js';
import * as L from '../src/lib/layout.js';
const main = fs.readFileSync(new URL('../src/main.js', import.meta.url), 'utf8');
const a = main.indexOf('const wd = [];'), b = main.indexOf('Fauna.wadingBirds(wd)');
const block = main.slice(a, main.lastIndexOf('\n', b));
const waders = new Function('Fauna', 'L', block + '\nreturn wd;')(Fauna, L);
const fsrc = fs.readFileSync(new URL('../src/lib/fauna.js', import.meta.url), 'utf8');
const m = fsrc.match(/hp\.position\.set\(\s*(-?[\d.]+)\s*,\s*([^,]+),\s*(-?[\d.]+)\s*\)/);
const top = L.TIERS[L.TIERS.length - 1].y1 + (L.SOIL_TOP ?? 0.95);
const hy = m && /^-?[\d.]+$/.test(m[2].trim()) ? +m[2] : top;
process.stdout.write(JSON.stringify({ waders: waders.map((w) => ({ x: w.x, y: w.y, z: w.z, kind: w.kind })), hoopoe: m ? [+m[1], hy, +m[3]] : null }));
