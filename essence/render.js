// node render.js <framesDir> [t1 t2 ...]   all 900 frames, or stills at the given seconds
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [out, ...ts] = process.argv.slice(2), FPS = 60, N = 15 * FPS; fs.mkdirSync(out, { recursive: true });
  const jobs = ts.length ? ts.map(t => [`s${t}.jpg`, +t]) : Array.from({ length: N }, (_, i) => [String(i).padStart(4, '0') + '.jpg', i / FPS]);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  await Promise.all([0, 1, 2, 3].map(async w => {
    const p = await b.newPage(); p.on('pageerror', e => console.error(e));
    await p.goto('file://' + path.join(__dirname, 'film.html')); await p.evaluate(() => ready);
    for (let i = w; i < jobs.length; i += 4) {
      const d = await p.evaluate(t => { render(t); return c.toDataURL('image/jpeg', .97); }, jobs[i][1]);
      fs.writeFileSync(path.join(out, jobs[i][0]), Buffer.from(d.split(',')[1], 'base64'));
    }
  }));
  await b.close();
})();
