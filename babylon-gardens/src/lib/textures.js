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
export function glazedTextures({ rows = ['bull', 'dragon'], ground = [28, 62, 140], animal = '#d6a64a', size = 1024, seed = 21, band = true, palmettes = false, joints = false } = {}) {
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
  if (!band || joints) {
    // plain glaze (and the pavilion surround): vertical head joints staggered every other course, in both the colour and the height map, so the
    // courses read as bricks rather than horizontal louvres under frontal sun
    ctx.fillStyle = 'rgba(14,18,30,0.85)'; hx.fillStyle = '#3a3a3a';
    for (let row = 0; row < courses; row++) {
      const off = (row % 2) * bw * 0.5;
      for (let x = off - bw; x < size + bw; x += bw) { ctx.fillRect(Math.round(x) - 2, row * ch, 3, ch); hx.fillRect(Math.round(x) - 2, row * ch, 3, ch); }
    }
  }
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

export function gardenGroundTexture({ size = 1024, seed = 13 } = {}) {
  const c = canvas(size, size), ctx = c.getContext('2d'); const r = mulberry32(seed);
  ctx.fillStyle = '#5f4a32'; ctx.fillRect(0, 0, size, size);
  grainify(ctx, size, size, 34, seed, 0.02); grainify(ctx, size, size, 16, seed + 3, 0.12);
  // clods and darker damp patches (beds are flood-irrigated)
  for (let i = 0; i < 9000; i++) {
    const x = r() * size, y = r() * size; const dk = r() < 0.55; const v = dk ? 0.62 + r() * 0.2 : 1.1 + r() * 0.25;
    ctx.fillStyle = `rgba(${95 * v | 0},${76 * v | 0},${52 * v | 0},${0.35 + r() * 0.4})`;
    ctx.beginPath(); ctx.ellipse(x, y, 1 + r() * 3.5, 0.8 + r() * 2.2, r() * 6.3, 0, 7); ctx.fill();
  }
  // mulch: straw, chaff and leaf litter
  for (let i = 0; i < 7000; i++) {
    const x = r() * size, y = r() * size; const a = r() * 6.3, l = 2 + r() * 6; const k = r();
    ctx.strokeStyle = k < 0.6 ? `rgba(${150 + r() * 40 | 0},${128 + r() * 30 | 0},${80 + r() * 20 | 0},${0.35 + r() * 0.35})` : `rgba(${120 + r() * 40 | 0},${84 + r() * 20 | 0},${40},${0.3 + r() * 0.3})`;
    ctx.lineWidth = 0.6 + r() * 1.1; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); ctx.stroke();
  }
  // sparse, patchy low herbs and seedlings only where the noise allows (earth dominates)
  for (let i = 0; i < 9000; i++) {
    const x = r() * size, y = r() * size; const n = noise.fbm(x * 0.006 + 20, y * 0.006, 3);
    if (n < 0.56 || r() < 0.55) continue;
    const g = 80 + r() * 70; ctx.fillStyle = `rgba(${g * 0.7 | 0},${g | 0},${g * 0.42 | 0},${0.3 + r() * 0.2})`;
    ctx.beginPath(); ctx.ellipse(x, y, 1.2 + r() * 3, 0.8 + r() * 1.8, r() * 6.3, 0, 7); ctx.fill();
  }
  return tex(c);
}

/* ---------- Foliage cards (alpha) ---------- */
// Alpha-tested cards lose coverage in the box-filtered mips (alpha averages below the test threshold), so distant
// canopies thin to bare twigs and sparkle. Build the chain by hand: each level's alpha is rescaled so the share of
// texels passing the test matches level 0 (Castano's coverage-preserving mips), and transparent texels take the
// mean leaf colour so bilinear filtering does not pull dark fringes in. Uploaded as ImageData (unpremultiplied).
function coverageMips(t, thr = 0.3) { if (globalThis.NOCOV) return t;
  const c = t.image; const W = c.width, H = c.height; const T8 = thr * 255;
  const cov = (d, s) => { let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] * s > T8) n++; return n / (d.length / 4); };
  const fix = (id, s) => {
    const d = id.data; let r = 0, g = 0, b = 0, w = 0;
    for (let i = 0; i < d.length; i += 4) { const a = d[i + 3]; if (a > 8) { r += d[i] * a; g += d[i + 1] * a; b += d[i + 2] * a; w += a; } }
    if (w) { r /= w; g /= w; b /= w; }
    for (let i = 0; i < d.length; i += 4) { if (s !== 1) d[i + 3] = Math.min(255, d[i + 3] * s); if (d[i + 3] < 8) { d[i] = r; d[i + 1] = g; d[i + 2] = b; } }
    return id;
  };
  const id0 = c.getContext('2d').getImageData(0, 0, W, H); const target = cov(id0.data, 1);
  const mips = [fix(id0, 1)]; let w = W, h = H;
  while (w > 1 || h > 1) {
    w = Math.max(1, w >> 1); h = Math.max(1, h >> 1);
    const m = canvas(w, h), x = m.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, w, h);
    const id = x.getImageData(0, 0, w, h); let lo = 1, hi = 1;
    if (cov(id.data, 1) < target) { hi = 16; for (let k = 0; k < 14; k++) { const mid = (lo + hi) / 2; if (cov(id.data, mid) < target) lo = mid; else hi = mid; } }
    mips.push(fix(id, hi));
  }
  t.mipmaps = mips; t.generateMipmaps = false; t.needsUpdate = true; return t;
}
const cardTex = (c, thr = 0.3) => coverageMips(tex(c, { repeat: false }), thr);

export function leafCardTexture({ size = 256, seed = 31, hue = [70, 110, 45], leaf = [9, 4], count = 140, fruit = null, lobed = false, yellow = 0, under = null } = {}) {
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d');
  ctx.clearRect(0, 0, size, size);
  // twig
  ctx.strokeStyle = 'rgba(70,52,34,1)'; ctx.lineWidth = 2;
  for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(size / 2, size); ctx.quadraticCurveTo(size * (0.3 + r() * 0.4), size * 0.6, size * (0.15 + r() * 0.7), size * (0.1 + r() * 0.4)); ctx.stroke(); }
  for (let i = 0; i < count * 1.7; i++) {
    const a = r() * Math.PI * 2, rad = Math.sqrt(r()) * size * 0.42; const x = size / 2 + Math.cos(a) * rad, y = size * 0.46 + Math.sin(a) * rad * 0.95;
    const shade = 0.78 + r() * 0.34; let [h0, h1, h2] = hue;
    if (yellow && r() < yellow) { const k = r(); h0 = 165 + k * 45; h1 = 135 + k * 25; h2 = 45 + k * 10; }
    else if (under && r() < 0.3) [h0, h1, h2] = under; // felted grey leaf backs turned up
    ctx.fillStyle = `rgb(${clamp(h0 * shade + (r() - 0.5) * 20)},${clamp(h1 * shade + (r() - 0.5) * 20)},${clamp(h2 * shade)})`;
    ctx.save(); ctx.translate(x, y); ctx.rotate(r() * Math.PI * 2);
    ctx.beginPath();
    if (lobed) { for (let l = 0; l < 5; l++) { const la = (l - 2) * 0.5; ctx.ellipse(Math.sin(la) * leaf[0] * 0.6, -Math.cos(la) * leaf[0] * 0.6, leaf[0] * 0.5, leaf[1] * 0.8, la, 0, 7); } }
    else ctx.ellipse(0, 0, leaf[0], leaf[1], 0, 0, 7);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,220,0.1)'; ctx.lineWidth = 0.6; ctx.beginPath(); ctx.moveTo(-leaf[0] * 0.8, 0); ctx.lineTo(leaf[0] * 0.8, 0); ctx.stroke();
    ctx.restore();
  }
  // ripe fruit (8-12 cm): pomegranate leathery red with a yellow blush and calyx crown; quince golden, pear-shaped
  if (fruit) for (let i = 0; i < fruit.n; i++) {
    const x = size * (0.2 + r() * 0.6), y = size * (0.28 + r() * 0.5); const fr = fruit.r * (0.85 + r() * 0.3);
    const ry = fruit.pear ? fr * 1.12 : fr, rx = fruit.pear ? fr * 0.86 : fr;
    ctx.fillStyle = 'rgba(30,22,12,0.35)'; ctx.beginPath(); ctx.ellipse(x + 1.5, y + 2, rx, ry, 0, 0, 7); ctx.fill();
    const g = ctx.createRadialGradient(x - rx * 0.35, y - ry * 0.3, 1, x, y, Math.max(rx, ry)); g.addColorStop(0, fruit.hi); g.addColorStop(0.55, fruit.col); g.addColorStop(1, fruit.rim || fruit.col);
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, (r() - 0.5) * 0.4, 0, 7); ctx.fill();
    if (fruit.split && r() < fruit.split) { // late October: a share of pomegranates have split, showing crimson arils
      ctx.fillStyle = '#5a0e14'; ctx.beginPath(); ctx.moveTo(x - rx * 0.1, y - ry * 0.55); ctx.lineTo(x + rx * 0.5, y + ry * 0.1); ctx.lineTo(x - rx * 0.05, y + ry * 0.45); ctx.lineTo(x - rx * 0.35, y); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#c0303a'; for (let a = 0; a < 6; a++) { ctx.beginPath(); ctx.arc(x + (r() - 0.3) * rx * 0.5, y + (r() - 0.5) * ry * 0.6, 1.3, 0, 7); ctx.fill(); }
    }
    if (fruit.calyx) { ctx.fillStyle = fruit.calyx; ctx.beginPath(); ctx.moveTo(x - 3, y + ry - 1); ctx.lineTo(x, y + ry + 4); ctx.lineTo(x + 3, y + ry - 1); ctx.closePath(); ctx.fill(); }
    if (fruit.pear) { // quince: lumpy pear neck above the body, dark calyx eye below, short stalk
      const g2 = ctx.createRadialGradient(x - rx * 0.2, y - ry * 0.75, 1, x, y - ry * 0.7, rx * 0.65); g2.addColorStop(0, fruit.hi); g2.addColorStop(1, fruit.col);
      ctx.fillStyle = g2; ctx.beginPath(); ctx.ellipse(x + (r() - 0.5) * 2, y - ry * 0.7, rx * 0.6, ry * 0.55, (r() - 0.5) * 0.5, 0, 7); ctx.fill();
      ctx.fillStyle = 'rgba(60,40,14,0.9)'; ctx.beginPath(); ctx.arc(x, y + ry - 2, 2, 0, 7); ctx.fill();
      ctx.strokeStyle = 'rgba(70,52,34,1)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x, y - ry * 1.2); ctx.lineTo(x + 1, y - ry * 1.2 - 4); ctx.stroke();
    }
    if (fruit.fuzz) { // downy grey bloom over the skin, heaviest on the shaded side
      ctx.strokeStyle = fruit.fuzz; ctx.lineWidth = 1; for (let k = 0; k < 14; k++) { const a = r() * 6.28, d = Math.sqrt(r()); ctx.beginPath(); ctx.arc(x + Math.cos(a) * rx * d * 0.8 + 1, y + Math.sin(a) * ry * d * 0.8 + 1, 1.5, 0, 7); ctx.stroke(); }
      ctx.fillStyle = fruit.fuzz; ctx.beginPath(); ctx.ellipse(x + rx * 0.25, y + ry * 0.2, rx * 0.6, ry * 0.65, 0, 0, 7); ctx.fill();
    }
  }
  return cardTex(c, 0.3);
}

export function needleCardTexture({ size = 256, seed = 41, col = [52, 78, 46], density = 900, len = 10, lw = 1.6 } = {}) {
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d');
  for (let i = 0; i < density; i++) {
    const a = r() * Math.PI * 2, rad = Math.pow(r(), 0.7) * size * 0.45; const x = size / 2 + Math.cos(a) * rad, y = size / 2 + Math.sin(a) * rad;
    const s = 0.55 + r() * 0.7; ctx.strokeStyle = `rgba(${clamp(col[0] * s) | 0},${clamp(col[1] * s) | 0},${clamp(col[2] * s) | 0},1)`; ctx.lineWidth = lw + r() * lw;
    const b = r() * Math.PI * 2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(b) * len, y + Math.sin(b) * len); ctx.stroke();
  }
  return cardTex(c, 0.3);
}

export function palmFrondTexture({ size = 512, seed = 51 } = {}) {
  const r = mulberry32(seed); const c = canvas(size / 4, size), ctx = c.getContext('2d'); const W = size / 4, H = size;
  ctx.strokeStyle = '#a3925c'; ctx.lineWidth = 3.4; ctx.beginPath(); ctx.moveTo(W / 2, H); ctx.lineTo(W / 2, 0); ctx.stroke();
  for (let y = H * 0.97; y > 4; y -= 6.5) {
    const t = 1 - y / H; const len = W * 0.48 * Math.sin(Math.min(1, (1 - t) * 1.25) * Math.PI * 0.5 + 0.15) * (t < 0.08 ? t / 0.08 : 1);
    for (const s of [-1, 1]) {
      const yy = y + (s > 0 ? 3 : 0);
      if (t < 0.15) { // short stiff spines near the frond base
        ctx.strokeStyle = '#a08f5e'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(W / 2, yy); ctx.lineTo(W / 2 + s * 6, yy - 5); ctx.stroke(); continue;
      }
      const sh = 0.78 + r() * 0.36; const ex = W / 2 + s * len, ey = yy - len * 0.9 + (r() - 0.5) * 4;
      ctx.strokeStyle = `rgb(${118 * sh | 0},${134 * sh | 0},${104 * sh | 0})`; ctx.lineWidth = 3.0;
      ctx.beginPath(); ctx.moveTo(W / 2, yy); ctx.lineTo(ex, ey); ctx.stroke();
      ctx.strokeStyle = 'rgba(215,222,195,0.35)'; ctx.lineWidth = 0.9; // light fold line of the V-folded pinna
      ctx.beginPath(); ctx.moveTo(W / 2 + s * 2, yy - 1); ctx.lineTo(ex - s * 2, ey + 1); ctx.stroke();
    }
  }
  return cardTex(c, 0.4);
}

export function palmLogTexture({ size = 256, seed = 63 } = {}) {
  // a dressed date-palm log (kiosk post, cf. BM 124939): the leaf bases are trimmed off, leaving close, slightly
  // wavy horizontal scar rings over coarse vertical fibre; dark brown so the posts still read as silhouettes
  const c = canvas(size, size), ctx = c.getContext('2d'); const r = mulberry32(seed);
  const hc = canvas(size, size), hx = hc.getContext('2d');
  ctx.fillStyle = 'rgb(86,66,46)'; ctx.fillRect(0, 0, size, size); hx.fillStyle = '#909090'; hx.fillRect(0, 0, size, size);
  for (let i = 0; i < 900; i++) { const x = r() * size, y = r() * size, l = 6 + r() * 30, v = (r() - 0.5) * 40; ctx.strokeStyle = `rgba(${86 + v | 0},${66 + v * 0.8 | 0},${46 + v * 0.6 | 0},0.6)`; ctx.lineWidth = 1 + r(); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (r() - 0.5) * 2, y + l); ctx.stroke(); }
  const NR = 12, dy = size / NR;
  for (let k = 0; k < NR; k++) { const y0 = k * dy + (r() - 0.5) * 3;
    for (let x = 0; x <= size; x += 4) { const y = y0 + 2.5 * Math.sin(x / size * 6.283 * 2 + k); ctx.fillStyle = 'rgba(34,24,16,0.85)'; ctx.fillRect(x, y, 4, 2.5); ctx.fillStyle = 'rgba(140,112,82,0.45)'; ctx.fillRect(x, y + 2.5, 4, 1.5);
      hx.fillStyle = '#303030'; hx.fillRect(x, y, 4, 2.5); hx.fillStyle = '#c0c0c0'; hx.fillRect(x, y + 2.5, 4, 2); } }
  grainify(ctx, size, size, 12, seed, 0.04);
  const t = tex(c); t.userData.normalMap = heightToNormal(hc, 2.5); return t;
}

export function squarePaverTextures({ base = [178, 150, 110], joint = [74, 62, 50], n = 6, seed = 15, size = 1024 } = {}) {
  // square baked-brick pavers (~33 cm, cf. the Processional Way's brick bed) in stack bond, bedded and jointed in bitumen
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d'); const hc = canvas(size, size), hx = hc.getContext('2d');
  ctx.fillStyle = `rgb(${joint})`; ctx.fillRect(0, 0, size, size); hx.fillStyle = '#202020'; hx.fillRect(0, 0, size, size);
  const w = size / n, g = 3;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = (r() - 0.5) * 14, warm = (r() - 0.5) * 8, burnt = r() < 0.03 ? -22 : 0; // baked brick of one firing: low tile-to-tile variation
    ctx.fillStyle = `rgb(${clamp(base[0] + v + warm + burnt)},${clamp(base[1] + v + burnt)},${clamp(base[2] + v - warm + burnt * 0.8)})`; ctx.fillRect(i * w + g, j * w + g, w - 2 * g, w - 2 * g);
    hx.fillStyle = `rgb(${190 + r() * 50 | 0},200,200)`; hx.fillRect(i * w + g, j * w + g, w - 2 * g, w - 2 * g);
    if (r() < 0.05) { ctx.strokeStyle = 'rgba(80,60,40,0.3)'; ctx.lineWidth = 2; ctx.strokeRect(i * w + w * 0.3, j * w + w * 0.3, w * 0.4, w * 0.4); } } // stamped brick
  grainify(ctx, size, size, 20, seed, 0.02);
  for (let i = 0; i < 40; i++) { const x = r() * size, y = r() * size, rad = 20 + r() * 90; const gg = ctx.createRadialGradient(x, y, 0, x, y, rad); gg.addColorStop(0, 'rgba(60,45,30,0.10)'); gg.addColorStop(1, 'rgba(60,45,30,0)'); ctx.fillStyle = gg; ctx.fillRect(x - rad, y - rad, 2 * rad, 2 * rad); } // wear
  return { map: tex(c), normalMap: heightToNormal(hc, 3.0) };
}

export function palmTrunkTexture({ size = 256 } = {}) {
  // persistent leaf-base 'boots' in a diamond lattice: interlocking rhombs on half-offset rows, each lit on its upper
  // face and shadowed where the cut petiole stands proud at the lower edge, with dark fibrous gaps between
  const c = canvas(size, size), ctx = c.getContext('2d'); const r = mulberry32(61);
  const hc = canvas(size, size), hx = hc.getContext('2d'); hx.fillStyle = '#1a1a1a'; hx.fillRect(0, 0, size, size);
  // boots ~2x larger than before (5 x 10 per tile, was 8 x 16; NR stays even so the half-offset rows tile) with wider,
  // darker gaps, so the banding survives the mip chain and reads at 20-60 m (s4 grove) instead of a smooth tan pole
  ctx.fillStyle = '#241c12'; ctx.fillRect(0, 0, size, size);
  const NC = 5, NR = 10, w = size / NC, dy = size / NR, gap = 5;
  for (let row = -1; row <= NR + 1; row++) for (let k = -1; k <= NC; k++) {
    const x = (k + (row & 1) * 0.5) * w + w / 2, y = row * dy; const s = 0.82 + r() * 0.32;
    const hw = w / 2 - gap * 0.7, hh = dy - gap * 0.7;
    const path = (g) => { g.beginPath(); g.moveTo(x, y - hh); g.lineTo(x + hw, y); g.lineTo(x, y + hh); g.lineTo(x - hw, y); g.closePath(); };
    const g = ctx.createLinearGradient(x, y - hh, x, y + hh);
    g.addColorStop(0, `rgb(${168 * s | 0},${144 * s | 0},${110 * s | 0})`); g.addColorStop(0.55, `rgb(${122 * s | 0},${100 * s | 0},${74 * s | 0})`); g.addColorStop(1, `rgb(${52 * s | 0},${40 * s | 0},${28 * s | 0})`); // stronger top-lit / under-shadowed contrast survives the mips
    ctx.fillStyle = g; path(ctx); ctx.fill();
    ctx.strokeStyle = 'rgba(60,44,28,0.5)'; ctx.lineWidth = 1; for (let f = 0; f < 4; f++) { const fx = x + (r() - 0.5) * hw; ctx.beginPath(); ctx.moveTo(fx, y - hh * 0.6); ctx.lineTo(fx + (r() - 0.5) * 4, y + hh * 0.6); ctx.stroke(); } // fibre
    const gh = hx.createLinearGradient(x, y - hh, x, y + hh); gh.addColorStop(0, '#606060'); gh.addColorStop(0.75, '#e0e0e0'); gh.addColorStop(1, '#909090');
    hx.fillStyle = gh; path(hx); hx.fill();
  }
  grainify(ctx, size, size, 14, 4, 0.05);
  const t = tex(c); t.userData.normalMap = heightToNormal(hc, 3.0); return t;
}

export function reedTexture({ size = 256, seed = 71 } = {}) {
  const r = mulberry32(seed); const c = canvas(size, size), ctx = c.getContext('2d');
  const mix = (a, b, k) => a.map((v, i) => (v + (b[i] - v) * k) | 0);
  const tips = [];
  for (let i = 0; i < 52; i++) {
    const x = size * (0.08 + r() * 0.84), top = size * (0.1 + r() * 0.28), lean = (r() - 0.5) * 34; const g = 0.75 + r() * 0.35;
    const mid = [x + lean * 0.3, size * 0.55];
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = `rgb(${110 * g | 0},${122 * g | 0},${76 * g | 0})`; ctx.beginPath(); ctx.moveTo(x, size); ctx.quadraticCurveTo(x + lean * 0.1, size * 0.8, mid[0], mid[1]); ctx.stroke();
    ctx.strokeStyle = `rgb(${172 * g | 0},${152 * g | 0},${96 * g | 0})`; ctx.beginPath(); ctx.moveTo(mid[0], mid[1]); ctx.quadraticCurveTo(x + lean * 0.6, size * 0.35, x + lean, top); ctx.stroke();
    for (let l = 0; l < 5; l++) { // long blades, arching and drooping, half yellowed
      const u = 0.15 + l * 0.15; const ly = size - (size - top) * u; const lx = x + lean * u * u; const sd = l % 2 ? 1 : -1; const lc = mix([156, 146, 92], [112, 126, 78], r()).map((v) => v * g | 0);
      ctx.strokeStyle = `rgb(${lc})`; ctx.lineWidth = 1.8 - l * 0.15;
      ctx.beginPath(); ctx.moveTo(lx, ly); ctx.quadraticCurveTo(lx + sd * (14 + r() * 8), ly - 14 - r() * 8, lx + sd * (26 + r() * 10), ly + 4 + r() * 12); ctx.stroke();
    }
    if (r() < 0.88) tips.push([x + lean, top, lean]);
  }
  for (const [tx, ty, lean] of tips) { // panicles drawn last so they read against the culms
    const side = lean > 0 ? 1 : -1; const n = 8 + (r() * 5 | 0); const pc = r();
    for (let k = 0; k < n; k++) {
      const o = r() * 12; const sx = tx + side * o * 0.25, sy = ty + o; const L = 25 + r() * 10; const sp = (k / n - 0.3) * 1.2;
      const ex = sx + side * (L * (0.35 + sp * 0.4)), ey = sy + L * (0.75 - Math.abs(sp) * 0.2);
      const cr = pc < 0.68 ? [192, 174, 152] : [146, 116, 110];
      ctx.strokeStyle = `rgba(${cr[0]},${cr[1]},${cr[2]},0.75)`; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.quadraticCurveTo(sx + side * L * 0.35, sy + L * 0.1, ex, ey); ctx.stroke();
      ctx.strokeStyle = 'rgba(228,214,196,0.6)'; ctx.lineWidth = 0.9; ctx.beginPath(); ctx.moveTo(ex - side * 4, ey - 6); ctx.lineTo(ex, ey); ctx.stroke();
    }
  }
  return cardTex(c, 0.4);
}

export function vineTexture({ size = 512, seed = 81, kind = 'grape' } = {}) {
  const r = mulberry32(seed + (kind === 'caper' ? 7 : 0)); const W = size / 2, H = size; const c = canvas(W, H), ctx = c.getContext('2d');
  const grape = kind === 'grape';
  const leafCol = () => {
    if (!grape) { const sh = 0.7 + r() * 0.5; return `rgb(${96 * sh | 0},${128 * sh | 0},${100 * sh | 0})`; }
    const k = r(), sh = 0.65 + r() * 0.55;
    if (k < 0.74) return `rgb(${66 * sh | 0},${98 * sh | 0},${44 * sh | 0})`;
    if (k < 0.96) return `rgb(${clamp(146 * sh) | 0},${clamp(128 * sh) | 0},${54 * sh | 0})`;
    return `rgb(${clamp(110 * sh) | 0},${82 * sh | 0},${50 * sh | 0})`; // dull russet: a brighter red read as flowers
  };
  const leaf = (x, y, s) => {
    ctx.fillStyle = leafCol(); ctx.beginPath();
    if (grape) { const rot = r() * 6.3; for (let l = 0; l < 5; l++) { const la = rot + (l - 2) * 0.62; ctx.ellipse(x + Math.sin(la) * s * 0.55, y - Math.cos(la) * s * 0.55, s * 0.55, s * 0.32, la, 0, 7); } }
    else ctx.ellipse(x, y, s * 0.6, s * 0.55, 0, 0, 7);
    ctx.fill();
  };
  const strands = grape ? 9 : 13;
  // strands wander, ~30 % fork into a Y, and leaf clusters thin and shrink toward the tips (no blunt tassel ends);
  // caper is drawn as short rounded clumps
  const all = [];
  for (let s = 0; s < strands; s++) {
    let x = W * (0.08 + r() * 0.84), y = 0; const len = H * (grape ? 0.45 + r() * 0.55 : 0.6 + r() * 0.4); let drift = (r() - 0.5) * 1.5;
    ctx.strokeStyle = grape ? 'rgba(84,62,40,1)' : 'rgba(92,104,80,1)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x, y);
    const pts = []; while (y < len) { drift += (r() - 0.5) * 0.6; x += (r() - 0.5) * 6 + drift; y += 6; ctx.lineTo(x, y); pts.push([x, y, y / len]); } ctx.stroke();
    all.push(...pts);
    if (r() < 0.3 && pts.length > 8) { // Y-fork from a third of the way down
      const [fx, fy] = pts[Math.floor(pts.length * (0.25 + r() * 0.2))]; let bx = fx, by = fy; const sd = r() < 0.5 ? -1 : 1; const bl = (len - fy) * (0.5 + r() * 0.4);
      ctx.beginPath(); ctx.moveTo(bx, by); while (by < fy + bl) { bx += sd * (1.5 + r() * 2.5); by += 6; ctx.lineTo(bx, by); all.push([bx, by, 0.4 + 0.6 * (by - fy) / bl]); } ctx.stroke();
    }
  }
  {
    for (const [px, py, u] of all) {
      if (r() < 0.22 + 0.25 * u * u) continue; const k = 2 + r() * (3 - 1.2 * u) | 0; const sc = 1 - 0.3 * u;
      for (let j = 0; j < k; j++) leaf(px + (r() - 0.5) * 16 * sc, py + (r() - 0.5) * 8, (grape ? 8 + r() * 6 : 5 + r() * 3) * sc);
      if (grape && r() < 0.06) { ctx.fillStyle = r() < 0.7 ? '#3e2440' : '#5a3a52'; for (let g = 0; g < 12; g++) { const row = g < 4 ? 0 : g < 7 ? 1 : g < 9 ? 2 : g < 11 ? 3 : 4; ctx.beginPath(); ctx.arc(px + ((g % 4) - 1.5 + row * 0.3) * 2.6, py + 6 + row * 2.8, 1.9, 0, 7); ctx.fill(); } }
      if (!grape && r() < 0.012) { ctx.fillStyle = '#f1e6ea'; ctx.beginPath(); ctx.arc(px + (r() - 0.5) * 10, py, 3, 0, 7); ctx.fill(); }
    }
  }
  // dense mat at the top where the plant roots in the parapet bed
  for (let i = 0; i < 380; i++) leaf(r() * W, r() * H * 0.12, grape ? 7 + r() * 5 : 4 + r() * 3);
  return cardTex(c, 0.4);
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
