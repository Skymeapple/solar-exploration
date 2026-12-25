// Renders scene.html frame by frame.  node render.mjs <outDir> [t1,t2,...]
import { createRequire } from 'module'; import { fileURLToPath } from 'url'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2], only = process.argv[3]?.split(',').map(Number), FPS = 30, N = 450, W = 4;
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch(), url = 'file://' + fileURLToPath(new URL('scene.html', import.meta.url));
const jobs = only ? only.map(t => [t, `t${t}.jpg`]) : Array.from({ length: N }, (_, i) => [i / FPS, `f${String(i).padStart(4, '0')}.jpg`]);
await Promise.all(Array.from({ length: W }, async (_, w) => {
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => { console.error(e); process.exit(1); });
  await p.goto(url); await p.evaluate(() => Promise.all([...document.fonts].map(f => f.load())));
  for (let i = w; i < jobs.length; i += W) { await p.evaluate(t => draw(t), jobs[i][0]); await p.screenshot({ path: `${out}/${jobs[i][1]}`, type: 'jpeg', quality: 95 }); }
}));
await b.close();
