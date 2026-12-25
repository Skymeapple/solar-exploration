// Renders the 15 second film frame by frame in headless Chromium and pipes it to ffmpeg.
//   node render.mjs out.mp4 [audio.wav] [fps]      full film
//   node render.mjs --stills dir 0.7 2.1 ...       single frames as PNG
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.dirname(fileURLToPath(import.meta.url)), args = process.argv.slice(2);
const html = `<!doctype html><meta charset=utf-8><link rel=stylesheet href=/fonts/fonts.css><script src=/scenes.js></script>`;
const server = createServer(async (q, r) => {
  try { r.setHeader('content-type', q.url.endsWith('.css') ? 'text/css' : q.url.endsWith('.js') ? 'text/javascript' : q.url === '/' ? 'text/html' : 'font/woff2'); r.end(q.url === '/' ? html : await readFile(path.join(root, path.normalize(q.url)))); }
  catch { r.statusCode = 404; r.end(); }
}).listen(0);
await once(server, 'listening');
const browser = await chromium.launch();
const open = async () => {
  const p = await browser.newPage();
  p.on('pageerror', e => { console.error(e); process.exit(1); });
  await p.goto(`http://localhost:${server.address().port}/`);
  await p.evaluate(async () => {
    await Promise.all(['100px "Yeseva One"', '40px "Josefin Sans"', '600 40px "Josefin Sans"'].map(f => document.fonts.load(f)));
    await document.fonts.load('100px XJP', 'メ'); await document.fonts.load('100px XETH', 'መ');
    const mk = () => Object.assign(document.createElement('canvas'), { width: 1920, height: 1080 });
    const main = mk(), layer = mk(), g = main.getContext('2d', { willReadFrequently: true }); layer.getContext('2d', { willReadFrequently: true });
    window.frame = async (t, type = 'image/jpeg') => {
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      XMAS.drawFilm(g, t, layer);
      return main.toDataURL(type, .97).split(',')[1];
    };
  });
  return p;
};
if (args[0] === '--stills') {
  await mkdir(args[1], { recursive: true }); const p = await open();
  for (const t of args.slice(2)) await writeFile(path.join(args[1], `t${(+t).toFixed(2).padStart(5, '0')}.png`), Buffer.from(await p.evaluate(t => frame(t, 'image/png'), +t), 'base64'));
} else {
  const [file, audio, f = 60] = args, fps = +f, total = 15 * fps, N = 4;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', fps, '-i', '-', ...(audio ? ['-i', audio, '-c:a', 'aac', '-b:a', '224k'] : []),
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-maxrate', '12M', '-bufsize', '18M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-t', '15', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = once(ff, 'close'), pages = await Promise.all(Array.from({ length: N }, open));
  for (let i = 0; i < total; i += N) {
    const shots = await Promise.all(pages.map((p, j) => i + j < total ? p.evaluate(t => frame(t), (i + j) / fps) : null));
    for (const s of shots) if (s && !ff.stdin.write(Buffer.from(s, 'base64'))) await once(ff.stdin, 'drain');
    if (i % (fps * 1) < N) console.log(`${(i / fps).toFixed(0)}s`);
  }
  ff.stdin.end(); const [code] = await done; if (code) process.exitCode = code;
}
await browser.close(); server.close();
