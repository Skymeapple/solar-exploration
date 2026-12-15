// Procedural textures, all drawn at load time from code (no external images).
import * as THREE from 'three';
import { mulberry32, makeNoise2D } from './rng.js';

const noise = makeNoise2D(7);

function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function tex(c, { repeat = true, srgb = true, aniso = 8 } = {}) {
  const t = new THREE.CanvasTexture(c);
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = aniso; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  t.needsUpdate = true; return t;
}
const clamp = (v, a = 0, b = 255) => Math.max(a, Math.min(b, v));

// Converts a height canvas (grey) into a tangent-space normal map
function heightToNormal(hc, strength = 2.0) {
  const w = hc.width, h = hc.height; const src = hc.getContext('2d').getImageData(0, 0, w, h).data;
  const out = canvas(w, h); const ctx = out.getContext('2d'); const img = ctx.createImageData(w, h); const d = img.data;
  const H = (x, y) => src[(((y + h) % h) * w + ((x + w) % w)) * 4] / 255;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = (H(x + 1, y) - H(x - 1, y)) * strength, dy = (H(x, y + 1) - H(x, y - 1)) * strength;
    let nx = -dx, ny = dy, nz = 1; const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
    const i = (y * w + x) * 4; d[i] = (nx * 0.5 + 0.5) * 255; d[i + 1] = (ny * 0.5 + 0.5) * 255; d[i + 2] = (nz * 0.5 + 0.5) * 255; d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0); return tex(out, { srgb: false });
}

function grainify(ctx, w, h, amt, seed = 3, scale = 0.05) {
  const img = ctx.getImageData(0, 0, w, h); const d = img.data; const r = mulberry32(seed);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4; const n = (noise.fbm(x * scale, y * scale, 3) - 0.5) * amt + (r() - 0.5) * amt * 0.5;
    d[i] = clamp(d[i] + n); d[i + 1] = clamp(d[i + 1] + n); d[i + 2] = clamp(d[i + 2] + n);
  }
  ctx.putImageData(img, 0, 0);
}

/* ---------- Baked-brick masonry (Neo-Babylonian ~33 cm square bricks, bitumen/gypsum joints) ----------
   Texture spans 4 m x 4 m; courses ~ 9.5 cm (8 cm brick + joint). */
export function brickTextures({ base = [196, 165, 116], joint = [92, 78, 62], seed = 11, size = 1024, weather = 1 } = {}) {
  const r = mulberry32(seed);
  const c = canvas(size, size), ctx = c.getContext('2d');
  const hc = canvas(size, size), hx = hc.getContext('2d');
  ctx.fillStyle = `rgb(${joint})`; ctx.fillRect(0, 0, size, size);
  hx.fillStyle = '#202020'; hx.fillRect(0, 0, size, size);
  const courses = 42, ch = size / courses, bw = size / 12; // 33 cm brick = size/12
  for (let row = 0; row < courses; row++) {
    const off = (row % 2) * bw * 0.5; const header = row % 4 === 3; // header courses show half-bricks
    const w = header ? bw * 0.5 : bw;
    for (let x = -bw; x < size + bw; x += w) {
      const v = (r() - 0.5) * 34; const warm = (r() - 0.5) * 16;
      const burnt = r() < 0.06 ? -45 : 0;
      ctx.fillStyle = `rgb(${clamp(base[0] + v + warm + burnt)},${clamp(base[1] + v + burnt)},${clamp(base[2] + v - warm + burnt * 0.8)})`;
      const gx = x + off + 1.2, gy = row * ch + 1.2;
      ctx.fillRect(gx, gy, w - 2.4, ch - 2.4);
      hx.fillStyle = `rgb(${200 + r() * 40|0},${200},${200})`; hx.fillRect(gx, gy, w - 2.4, ch - 2.4);
      // occasional stamped brick (Nebuchadnezzar stamped his bricks) – subtle square
      if (r() < 0.02) { ctx.strokeStyle = 'rgba(80,60,40,0.25)'; ctx.strokeRect(gx + w * 0.3, gy + ch * 0.2, w * 0.4, ch * 0.6); }
    }
  }
  grainify(ctx, size, size, 22 * weather, seed, 0.02);
  // streaks of weathering and salt efflorescence near the bottom
  for (let i = 0; i < 60 * weather; i++) {
    const x = r() * size, len = 40 + r() * 260; const g = ctx.createLinearGradient(x, 0, x, len);
    g.addColorStop(0, 'rgba(60,45,30,0.10)'); g.addColorStop(1, 'rgba(60,45,30,0)');
    ctx.fillStyle = g; ctx.fillRect(x, r() * size, 2 + r() * 8, len);
  }
  return { map: tex(c), normalMap: heightToNormal(hc, 3.0) };
}

/* ---------- Glazed brick friezes (Ishtar Gate / Processional Way / Throne Room) ---------- */
function quadruped(ctx, kind, x, y, s, body, dark) {
  // x,y = feet line centre; s = scale (px per unit); profile facing right
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = body; ctx.strokeStyle = dark; ctx.lineWidth = 0.035; ctx.lineJoin = 'round';
  const leg = (lx, top, w, bend = 0, claw = false) => {
    ctx.beginPath(); ctx.moveTo(lx - w / 2, -top); ctx.lineTo(lx + w / 2, -top); ctx.lineTo(lx + w * 0.35 + bend, -0.05); ctx.lineTo(lx + w * 0.6 + bend, 0); ctx.lineTo(lx - w * 0.45 + bend, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
    if (claw) { ctx.beginPath(); ctx.moveTo(lx + bend, 0); ctx.lineTo(lx + 0.12 + bend, 0.02); ctx.stroke(); }
  };
  if (kind === 'lion') {
    leg(-0.55, 0.62, 0.17, -0.08); leg(0.5, 0.62, 0.18, 0.1); leg(-0.35, 0.62, 0.16, 0.06); leg(0.32, 0.62, 0.17, -0.04);
    ctx.beginPath(); ctx.ellipse(0, -0.78, 0.72, 0.24, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); // body
    ctx.beginPath(); ctx.moveTo(-0.7, -0.85); ctx.bezierCurveTo(-1.0, -0.9, -1.05, -1.3, -0.9, -1.35); ctx.stroke(); // tail
    ctx.beginPath(); ctx.arc(-0.9, -1.35, 0.06, 0, 7); ctx.fill();
    ctx.fillStyle = dark; ctx.globalAlpha = 0.55; // mane
    ctx.beginPath(); ctx.ellipse(0.55, -0.92, 0.28, 0.32, -0.3, 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1; ctx.fillStyle = body;
    ctx.beginPath(); ctx.ellipse(0.78, -1.02, 0.17, 0.14, 0.2, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); // head
    ctx.beginPath(); ctx.moveTo(0.9, -0.98); ctx.lineTo(1.0, -0.94); ctx.lineTo(0.9, -0.9); ctx.fillStyle = '#b02a20'; ctx.fill(); // open mouth
  } else if (kind === 'bull') {
    leg(-0.5, 0.6, 0.15); leg(0.48, 0.6, 0.15); leg(-0.32, 0.6, 0.14); leg(0.3, 0.6, 0.14);
    ctx.beginPath(); ctx.ellipse(0, -0.8, 0.66, 0.27, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0.45, -0.9); ctx.lineTo(0.8, -1.1); ctx.lineTo(0.9, -0.8); ctx.lineTo(0.55, -0.62); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0.78, -1.08); ctx.quadraticCurveTo(0.95, -1.45, 0.65, -1.5); ctx.lineWidth = 0.06; ctx.stroke(); ctx.lineWidth = 0.035; // horn
    ctx.beginPath(); ctx.moveTo(-0.64, -0.85); ctx.quadraticCurveTo(-0.8, -0.5, -0.72, -0.25); ctx.stroke();
    ctx.fillStyle = dark; ctx.globalAlpha = 0.45; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(-0.3 + i * 0.12, -0.95 + (i % 2) * 0.05, 0.04, 0, 7); ctx.fill(); } ctx.globalAlpha = 1;
  } else { // mušḫuššu: serpent head & horn, scaly body, feline forelegs, raptor hind legs, scorpion tail
    leg(0.42, 0.62, 0.14); leg(0.28, 0.62, 0.13);
    leg(-0.45, 0.62, 0.15, 0.1, true); leg(-0.3, 0.62, 0.13, 0.12, true);
    ctx.beginPath(); ctx.ellipse(0, -0.78, 0.62, 0.2, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0.4, -0.85); ctx.bezierCurveTo(0.65, -1.0, 0.62, -1.35, 0.78, -1.45); ctx.lineTo(0.84, -1.35); ctx.bezierCurveTo(0.72, -1.2, 0.8, -0.95, 0.55, -0.7); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(0.88, -1.44, 0.13, 0.06, 0.1, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0.8, -1.48); ctx.lineTo(0.68, -1.7); ctx.lineWidth = 0.05; ctx.stroke(); ctx.lineWidth = 0.035;
    ctx.beginPath(); ctx.moveTo(-0.6, -0.8); ctx.bezierCurveTo(-0.95, -0.85, -0.95, -1.25, -0.75, -1.3); ctx.lineWidth = 0.07; ctx.stroke(); ctx.lineWidth = 0.035;
    ctx.fillStyle = dark; ctx.globalAlpha = 0.35; for (let i = 0; i < 10; i++) { ctx.beginPath(); ctx.arc(-0.45 + i * 0.1, -0.8 + (i % 2) * 0.06, 0.035, 0, 7); ctx.fill(); } ctx.globalAlpha = 1;
  }
  ctx.restore();
}

function rosette(ctx, x, y, r, petal = '#f1ead0', centre = '#d39b2c') {
  ctx.fillStyle = petal;
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; ctx.beginPath(); ctx.ellipse(x + Math.cos(a) * r * 0.55, y + Math.sin(a) * r * 0.55, r * 0.42, r * 0.2, a, 0, 7); ctx.fill(); }
  ctx.fillStyle = centre; ctx.beginPath(); ctx.arc(x, y, r * 0.28, 0, 7); ctx.fill();
}

// Glazed wall: rows of animals on lapis-blue ground. kinds: array per row. Texture = 8 m wide x 8 m tall
export function glazedTextures({ rows = ['bull', 'dragon'], ground = [28, 62, 140], animal = '#d6a64a', size = 1024, seed = 21, band = true, palmettes = false } = {}) {
  const r = mulberry32(seed);
  const c = canvas(size, size), ctx = c.getContext('2d');
  const hc = canvas(size, size), hx = hc.getContext('2d');
  // individual glazed bricks
  const courses = 84, ch = size / courses, bw = size / 24;
  for (let row = 0; row < courses; row++) for (let x = -bw; x < size + bw; x += bw) {
    const off = (row % 2) * bw * 0.5; const v = (r() - 0.5) * 22;
    ctx.fillStyle = `rgb(${clamp(ground[0] + v * 0.6)},${clamp(ground[1] + v * 0.8)},${clamp(ground[2] + v)})`;
    ctx.fillRect(x + off, row * ch, bw - 1, ch - 1);
  }
  hx.fillStyle = '#5a5a5a'; hx.fillRect(0, 0, size, size);
  for (let row = 0; row < courses; row++) { hx.fillStyle = '#3a3a3a'; hx.fillRect(0, row * ch + ch - 1, size, 1); }
  const nRows = rows.length; const rowH = size / nRows;
  rows.forEach((kind, i) => {
    const y0 = i * rowH; const feet = y0 + rowH * 0.82; const s = rowH * 0.42;
    if (kind === 'palmette') {
      // throne room facade: stylised columns with volutes and palmettes
      for (let k = 0; k < 4; k++) {
        const cx = (k + 0.5) * size / 4; ctx.fillStyle = '#e9d9a6'; ctx.fillRect(cx - 10, y0 + rowH * 0.25, 20, rowH * 0.62);
        for (const sgn of [-1, 1]) { ctx.beginPath(); ctx.arc(cx + sgn * 26, y0 + rowH * 0.25, 18, 0, 7); ctx.strokeStyle = '#e9d9a6'; ctx.lineWidth = 7; ctx.stroke(); }
        ctx.fillStyle = '#d7a83d'; for (let p = 0; p < 7; p++) { const a = -Math.PI / 2 + (p - 3) * 0.32; ctx.beginPath(); ctx.ellipse(cx + Math.cos(a) * 30, y0 + rowH * 0.18 + Math.sin(a) * 30, 18, 6, a, 0, 7); ctx.fill(); }
        hx.fillStyle = '#c8c8c8'; hx.fillRect(cx - 10, y0 + rowH * 0.25, 20, rowH * 0.62);
      }
      return;
    }
    const n = 2; const flip = false;
    for (let k = 0; k < n; k++) {
      const cx = (k + 0.5) * size / n;
      const kd = kind === 'alt' ? (k % 2 ? 'dragon' : 'bull') : kind;
      const body = kd === 'dragon' ? '#e8dcc0' : animal; const dark = kd === 'dragon' ? '#7a5a2e' : '#6a4518';
      quadruped(ctx, kd, cx, feet, s, body, dark);
      hx.save(); hx.filter = 'blur(2px)'; quadruped(hx, kd, cx, feet, s, '#d0d0d0', '#b0b0b0'); hx.restore();
    }
    if (band) {
      for (let k = 0; k < 16; k++) { rosette(ctx, (k + 0.5) * size / 16, y0 + rowH * 0.93, rowH * 0.045); }
      ctx.fillStyle = '#e6dcc0'; ctx.fillRect(0, y0 + rowH * 0.88, size, 3); ctx.fillRect(0, y0 + rowH * 0.98, size, 3);
    }
  });
  grainify(ctx, size, size, 10, seed, 0.03);
  return { map: tex(c), normalMap: heightToNormal(hc, 4.0) };
}

/* ---------- Plaster / mud render for ordinary houses ---------- */
export function plasterTextures({ base = [184, 156, 118], seed = 5, size = 512 } = {}) {
  const c = canvas(size, size), ctx = c.getContext('2d');
  ctx.fillStyle = `rgb(${base})`; ctx.fillRect(0, 0, size, size);
  grainify(ctx, size, size, 40, seed, 0.015); grainify(ctx, size, size, 14, seed + 1, 0.2);
  const hc = canvas(size, size); const hx = hc.getContext('2d'); hx.drawImage(c, 0, 0);
  return { map: tex(c), normalMap: heightToNormal(hc, 1.5) };
}

/* ---------- Ground: alluvial plain / dusty paths ---------- */
export function groundTexture({ size = 1024, seed = 9 } = {}) {
  const c = canvas(size, size), ctx = c.getContext('2d'); const img = ctx.createImageData(size, size); const d = img.data; const r = mulberry32(seed);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const n = noise.fbm(x * 0.008, y * 0.008, 5), m = noise.fbm(x * 0.05 + 50, y * 0.05, 3);
    const i = (y * size + x) * 4; const g = r() * 14;
    d[i] = clamp(178 + (n - 0.5) * 60 + (m - 0.5) * 24 + g); d[i + 1] = clamp(152 + (n - 0.5) * 55 + (m - 0.5) * 20 + g); d[i + 2] = clamp(112 + (n - 0.5) * 40 + g); d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0); return tex(c);
}

// Garden soil with low ground-cover planting
export function gardenGroundTexture({ size = 1024, seed = 13 } = {}) {
  const c = canvas(size, size), ctx = c.getContext('2d'); const r = mulberry32(seed);
  ctx.fillStyle = '#6e5c3f'; ctx.fillRect(0, 0, size, size);
  grainify(ctx, size, size, 40, seed, 0.02);
  for (let i = 0; i < 26000; i++) {
    const x = r() * size, y = r() * size; const n = noise.fbm(x * 0.006, y * 0.006, 3);
    if (n < 0.4 && r() < 0.6) continue;
    const g = 95 + r() * 80; ctx.fillStyle = `rgba(${g * 0.62 | 0},${g | 0},${g * 0.36 | 0},${0.6 + r() * 0.4})`;
    ctx.beginPath(); ctx.ellipse(x, y, 1.5 + r() * 4, 0.8 + r() * 2, r() * 6.3, 0, 7); ctx.fill();
  }
  return tex(c);
}

/* ---------- Foliage cards (alpha) ---------- */
// broadleaf: pomegranate / fig / poplar style leaf sprays
export function leafCardTexture({ size = 256, seed = 31, hue = [70, 110, 45], leaf = [9, 4], count = 140, fruit = null, lobed = false } = {}) {
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d');
  ctx.clearRect(0, 0, size, size);
  // twig
  ctx.strokeStyle = 'rgba(70,52,34,1)'; ctx.lineWidth = 2;
  for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(size / 2, size); ctx.quadraticCurveTo(size * (0.3 + r() * 0.4), size * 0.6, size * (0.15 + r() * 0.7), size * (0.1 + r() * 0.4)); ctx.stroke(); }
  for (let i = 0; i < count * 1.7; i++) {
    const a = r() * Math.PI * 2, rad = Math.sqrt(r()) * size * 0.42; const x = size / 2 + Math.cos(a) * rad, y = size * 0.46 + Math.sin(a) * rad * 0.95;
    const shade = 0.6 + r() * 0.6; const [h0, h1, h2] = hue;
    ctx.fillStyle = `rgb(${clamp(h0 * shade + (r() - 0.5) * 20)},${clamp(h1 * shade + (r() - 0.5) * 20)},${clamp(h2 * shade)})`;
    ctx.save(); ctx.translate(x, y); ctx.rotate(r() * Math.PI * 2);
    ctx.beginPath();
    if (lobed) { for (let l = 0; l < 5; l++) { const la = (l - 2) * 0.5; ctx.ellipse(Math.sin(la) * leaf[0] * 0.6, -Math.cos(la) * leaf[0] * 0.6, leaf[0] * 0.5, leaf[1] * 0.8, la, 0, 7); } }
    else ctx.ellipse(0, 0, leaf[0], leaf[1], 0, 0, 7);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,220,0.18)'; ctx.lineWidth = 0.7; ctx.beginPath(); ctx.moveTo(-leaf[0] * 0.8, 0); ctx.lineTo(leaf[0] * 0.8, 0); ctx.stroke();
    ctx.restore();
  }
  if (fruit) for (let i = 0; i < fruit.n; i++) {
    const x = size * (0.2 + r() * 0.6), y = size * (0.25 + r() * 0.5);
    const g = ctx.createRadialGradient(x - 2, y - 2, 1, x, y, fruit.r); g.addColorStop(0, fruit.hi); g.addColorStop(1, fruit.col);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, fruit.r, 0, 7); ctx.fill();
  }
  const t = tex(c, { repeat: false }); return t;
}

// feathery tamarisk / cypress sprays
export function needleCardTexture({ size = 256, seed = 41, col = [52, 78, 46], density = 900, len = 10 } = {}) {
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d');
  for (let i = 0; i < density; i++) {
    const a = r() * Math.PI * 2, rad = Math.pow(r(), 0.7) * size * 0.45; const x = size / 2 + Math.cos(a) * rad, y = size / 2 + Math.sin(a) * rad;
    const s = 0.55 + r() * 0.7; ctx.strokeStyle = `rgba(${col[0] * s | 0},${col[1] * s | 0},${col[2] * s | 0},1)`; ctx.lineWidth = 1.6 + r() * 1.6;
    const b = r() * Math.PI * 2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(b) * len, y + Math.sin(b) * len); ctx.stroke();
  }
  return tex(c, { repeat: false });
}

// Date-palm frond: rachis down the centre of the card, stiff leaflets in a V
export function palmFrondTexture({ size = 512, seed = 51 } = {}) {
  const r = mulberry32(seed); const c = canvas(size / 4, size), ctx = c.getContext('2d'); const W = size / 4, H = size;
  ctx.strokeStyle = '#8a7a45'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(W / 2, H); ctx.lineTo(W / 2, 0); ctx.stroke();
  for (let y = H * 0.97; y > 4; y -= 4.2) {
    const t = 1 - y / H; const len = W * 0.48 * Math.sin(Math.min(1, (1 - t) * 1.25) * Math.PI * 0.5 + 0.15) * (t < 0.08 ? t / 0.08 : 1);
    for (const s of [-1, 1]) {
      const sh = 0.75 + r() * 0.4; ctx.strokeStyle = `rgb(${88 * sh | 0},${112 * sh | 0},${70 * sh | 0})`; ctx.lineWidth = 2.1;
      ctx.beginPath(); ctx.moveTo(W / 2, y); ctx.lineTo(W / 2 + s * len, y - len * 0.55 + (r() - 0.5) * 4); ctx.stroke();
    }
  }
  return tex(c, { repeat: false });
}

// Palm trunk: persistent leaf-base 'diamond' pattern
export function palmTrunkTexture({ size = 256 } = {}) {
  const c = canvas(size, size), ctx = c.getContext('2d'); const r = mulberry32(61);
  ctx.fillStyle = '#6e5a42'; ctx.fillRect(0, 0, size, size);
  for (let row = 0; row < 16; row++) for (let k = 0; k < 6; k++) {
    const x = (k + (row % 2) * 0.5) * size / 6, y = row * size / 16; const s = 0.8 + r() * 0.35;
    ctx.fillStyle = `rgb(${120 * s | 0},${100 * s | 0},${74 * s | 0})`;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + size / 12, y + size / 32); ctx.lineTo(x, y + size / 16); ctx.lineTo(x - size / 12, y + size / 32); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(40,30,20,0.6)'; ctx.stroke();
  }
  grainify(ctx, size, size, 18, 4, 0.05); return tex(c);
}

// Reeds (Phragmites) with autumn plumes
export function reedTexture({ size = 256, seed = 71 } = {}) {
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d');
  for (let i = 0; i < 46; i++) {
    const x = size * (0.1 + r() * 0.8), top = size * (0.05 + r() * 0.3), lean = (r() - 0.5) * 30; const g = 0.7 + r() * 0.4;
    ctx.strokeStyle = `rgb(${120 * g | 0},${130 * g | 0},${70 * g | 0})`; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(x, size); ctx.quadraticCurveTo(x + lean * 0.3, size * 0.5, x + lean, top); ctx.stroke();
    for (let l = 0; l < 4; l++) { const ly = size - (size - top) * (0.2 + l * 0.18); ctx.beginPath(); ctx.moveTo(x + lean * (1 - ly / size), ly); ctx.quadraticCurveTo(x + 18 * (l % 2 ? 1 : -1), ly - 8, x + 26 * (l % 2 ? 1 : -1), ly + 10); ctx.strokeStyle = `rgb(${96 * g | 0},${122 * g | 0},${62 * g | 0})`; ctx.stroke(); }
    if (r() < 0.7) { ctx.fillStyle = `rgba(${170 + r() * 30 | 0},${140 + r() * 20 | 0},${110},0.95)`; ctx.beginPath(); ctx.ellipse(x + lean, top + 8, 4, 13, lean * 0.01, 0, 7); ctx.fill(); }
  }
  return tex(c, { repeat: false });
}

// Trailing vines that spill over the terrace parapets
export function vineTexture({ size = 512, seed = 81 } = {}) {
  const r = mulberry32(seed); const W = size / 2, H = size; const c = canvas(W, H), ctx = c.getContext('2d');
  for (let s = 0; s < 9; s++) {
    let x = W * (0.08 + r() * 0.84), y = 0; const len = H * (0.45 + r() * 0.55);
    ctx.strokeStyle = 'rgba(70,60,35,1)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x, y);
    const pts = []; while (y < len) { x += (r() - 0.5) * 6; y += 6; ctx.lineTo(x, y); pts.push([x, y]); } ctx.stroke();
    for (const [px, py] of pts) {
      if (r() < 0.25) continue; const k = 2 + r() * 3 | 0;
      for (let j = 0; j < k; j++) {
        const sh = 0.6 + r() * 0.6; ctx.fillStyle = `rgb(${62 * sh | 0},${100 * sh | 0},${44 * sh | 0})`;
        ctx.beginPath(); ctx.ellipse(px + (r() - 0.5) * 16, py + (r() - 0.5) * 8, 4 + r() * 4, 3 + r() * 2.5, r() * 6, 0, 7); ctx.fill();
      }
      if (r() < 0.02) { ctx.fillStyle = '#4b2a4a'; for (let g = 0; g < 7; g++) { ctx.beginPath(); ctx.arc(px + (g % 3) * 3 - 3, py + 6 + (g / 3 | 0) * 3, 2, 0, 7); ctx.fill(); } }
    }
  }
  // dense mat at top
  for (let i = 0; i < 400; i++) { const sh = 0.5 + r() * 0.6; ctx.fillStyle = `rgb(${62 * sh | 0},${102 * sh | 0},${44 * sh | 0})`; ctx.beginPath(); ctx.ellipse(r() * W, r() * H * 0.12, 4 + r() * 4, 3 + r() * 2, r() * 6, 0, 7); ctx.fill(); }
  return tex(c, { repeat: false });
}

// Moving water sheet for cascades: streaks, alpha varying
export function cascadeTexture({ size = 256, seed = 91 } = {}) {
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d');
  ctx.fillStyle = 'rgba(150,175,175,0.22)'; ctx.fillRect(0, 0, size, size);
  for (let i = 0; i < 260; i++) {
    const x = r() * size, y = r() * size, len = 20 + r() * 80; const a = 0.15 + r() * 0.6;
    ctx.strokeStyle = `rgba(235,242,240,${a})`; ctx.lineWidth = 0.6 + r() * 2.2;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (r() - 0.5) * 3, y + len); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x, y - size); ctx.lineTo(x, y - size + len); ctx.stroke();
  }
  return tex(c, { srgb: true });
}

// Tiling water normal map from summed directional waves (seamless by integer wave numbers)
export function waterNormalTexture({ size = 512 } = {}) {
  const c = canvas(size, size), ctx = c.getContext('2d'); const img = ctx.createImageData(size, size); const d = img.data; const r = mulberry32(101);
  const waves = []; for (let i = 0; i < 28; i++) { const kx = Math.round((r() - 0.5) * 24), ky = Math.round((r() - 0.5) * 24); if (!kx && !ky) continue; waves.push([kx, ky, r() * 6.28, 1 / Math.hypot(kx, ky)]); }
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    let dx = 0, dy = 0; const u = x / size * Math.PI * 2, v = y / size * Math.PI * 2;
    for (const [kx, ky, ph, a] of waves) { const s = Math.cos(kx * u + ky * v + ph) * a; dx += s * kx; dy += s * ky; }
    let nx = -dx * 0.12, ny = -dy * 0.12, nz = 1; const l = Math.hypot(nx, ny, nz);
    const i = (y * size + x) * 4; d[i] = (nx / l * 0.5 + 0.5) * 255; d[i + 1] = (ny / l * 0.5 + 0.5) * 255; d[i + 2] = (nz / l * 0.5 + 0.5) * 255; d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0); return tex(c, { srgb: false });
}

// Soft round sprite (mist, dust motes)
export function softSprite(size = 64) {
  const c = canvas(size, size), ctx = c.getContext('2d'); const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.4, 'rgba(255,255,255,0.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, size, size); return tex(c, { repeat: false });
}

// Cloth with woven fringe band (for human figures)
export function clothTexture(base, fringe, { size = 128, stripes = true } = {}) {
  const c = canvas(size, size), ctx = c.getContext('2d'); ctx.fillStyle = base; ctx.fillRect(0, 0, size, size);
  grainify(ctx, size, size, 16, 3, 0.3);
  if (stripes) { ctx.fillStyle = fringe; ctx.fillRect(0, size * 0.9, size, size * 0.1); for (let x = 0; x < size; x += 4) ctx.fillRect(x, size * 0.86, 1.5, size * 0.04); }
  return tex(c);
}
