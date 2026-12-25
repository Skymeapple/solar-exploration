/* Renders scene.js to frames. Usage: node render.js OUTDIR [fps=60] [workers=4] [t1,t2,... for stills] */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [out, fps = 60, workers = 4, only] = process.argv.slice(2), root = path.join(__dirname, '..');
const font = f => fs.readFileSync(path.join(root, 'fonts', `alegreya-sans-latin-${f}.woff2`)).toString('base64');
const html = `<style>${['500-normal', '500-italic', '800-normal', '800-italic'].map(f => { const [w, s] = f.split('-');
  return `@font-face{font-family:"Alegreya Sans";font-weight:${w};font-style:${s};src:url(data:font/woff2;base64,${font(f)})}`; }).join('')}</style><canvas></canvas>`;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const times = only ? only.split(',').map(Number) : Array.from({ length: 15 * fps }, (_, i) => i / fps);
  const size = (process.env.SIZE || '1920x1080').split('x').map(Number); let next = 0;
  await Promise.all(Array.from({ length: Math.min(+workers, times.length) }, async (_, id) => {
    const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage();
    p.on('pageerror', e => { console.error(e); process.exit(1); }); p.on('console', m => m.type() === 'error' && console.error(m.text()));
    await p.setContent(html); await p.addScriptTag({ path: path.join(root, 'scene.js') });
    const meta = await p.evaluate(async () => { for (const f of ['500', 'italic 500', '800', 'italic 800']) await document.fonts.load(`${f} 20px "Alegreya Sans"`);
      window.s = createScene(document.querySelector('canvas'), { capture: true }); return { steps: s.stepTimes, hands: s.handTimes }; });
    if (!id) fs.writeFileSync(path.join(out, 'events.json'), JSON.stringify(meta));
    while (next < times.length) {
      const i = next++, d = await p.evaluate(([t, w, h]) => { s.render(t, w, h); return document.querySelector('canvas').toDataURL('image/jpeg', .97); }, [times[i], ...size]);
      fs.writeFileSync(path.join(out, only ? `t${times[i]}.jpg` : `f${String(i).padStart(4, '0')}.jpg`), Buffer.from(d.split(',')[1], 'base64'));
      if (i % 100 === 0) console.log(i, '/', times.length);
    }
    await b.close();
  }));
})();
