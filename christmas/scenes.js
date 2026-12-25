// Eight Christmas scenes, a title, and a finale tree. Every picture is a pure function of time,
// drawn with Canvas 2D in a 1920x1080 space, so the page can play it live and render.mjs can
// step it frame by frame.
const XMAS = (() => {
  const W = 1920, H = 1080, TAU = Math.PI * 2;
  let c; // current drawing context

  // ---------- small helpers ----------
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = k => { k = clamp(k); return k * k * (3 - 2 * k); };
  const out = k => 1 - (1 - clamp(k)) ** 3;
  const back = k => { k = clamp(k) - 1; return 1 + 2.2 * k ** 3 + 1.2 * k ** 2; };
  const { sin, cos, abs, floor, PI } = Math;
  const rng = s => () => {
    s = (s + 0x6D2B79F5) | 0;
    let x = Math.imul(s ^ (s >>> 15), 1 | s);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
  const canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
  const cache = new Map();
  const once = (key, make) => (cache.has(key) || cache.set(key, make()), cache.get(key));

  const vgrad = (y0, y1, ...stops) => {
    const g = c.createLinearGradient(0, y0, 0, y1);
    stops.forEach((s, i) => Array.isArray(s) ? g.addColorStop(s[0], s[1]) : g.addColorStop(i / (stops.length - 1), s));
    return g;
  };
  const hgrad = (x0, x1, ...s) => {
    const g = c.createLinearGradient(x0, 0, x1, 0);
    s.forEach((k, i) => g.addColorStop(i / (s.length - 1), k));
    return g;
  };
  const fill = f => { c.fillStyle = f; c.fill(); };
  const stroke = (s, w) => { c.strokeStyle = s; c.lineWidth = w; c.stroke(); };
  const rect = (x, y, w, h, f) => { c.fillStyle = f; c.fillRect(x, y, w, h); };
  const poly = (pts, f) => { c.beginPath(); pts.forEach(p => c.lineTo(p[0], p[1])); c.closePath(); if (f) fill(f); };
  const disc = (x, y, r, f) => { c.beginPath(); c.arc(x, y, r, 0, TAU); fill(f); };
  const oval = (x, y, a, b, f, rot = 0) => { c.beginPath(); c.ellipse(x, y, a, b, rot, 0, TAU); fill(f); };
  const path = (d, f) => { c.fillStyle = f; c.fill(new Path2D(d)); };
  const line = (d, s, w) => { c.strokeStyle = s; c.lineWidth = w; c.stroke(new Path2D(d)); };
  const at = (x, y, fn, s = 1, r = 0) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); fn(); c.restore(); };
  const sky = (...s) => rect(-600, -600, W + 1200, H + 1200, vgrad(0, H, ...s));

  const rgba = (hex, a) => {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
  };
  const sprite = col => once('glow' + col, () => {
    const s = canvas(128, 128), g = s.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    [[0, 1], [.12, .62], [.35, .2], [.65, .05], [1, 0]].forEach(([o, a]) => r.addColorStop(o, rgba(col, a)));
    g.fillStyle = r; g.fillRect(0, 0, 128, 128);
    return s;
  });
  const glow = (x, y, r, col, a = 1) => {
    if (a <= 0) return;
    const pa = c.globalAlpha, pc = c.globalCompositeOperation;
    c.globalAlpha = pa * Math.min(1, a); c.globalCompositeOperation = 'lighter';
    c.drawImage(sprite(col), x - r, y - r, r * 2, r * 2);
    c.globalAlpha = pa; c.globalCompositeOperation = pc;
  };
  const bulb = (x, y, r, col, a = 1) => { glow(x, y, r * 5, col, a * .75); disc(x, y, r, col); disc(x, y, r * .5, `rgba(255,255,255,${.75 * a})`); };

  const starPath = (x, y, r1, r2, n, rot = -PI / 2) => {
    c.beginPath();
    for (let i = 0; i < n * 2; i++) {
      const r = i % 2 ? r2 : r1, a = rot + i * PI / n;
      c.lineTo(x + cos(a) * r, y + sin(a) * r);
    }
    c.closePath();
  };
  const stars = (seed, n, t, y1 = 620, col = '#fff6dc') => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const x = r() * 2300 - 190, y = r() ** 1.3 * y1, s = .7 + r() ** 5 * 3, tw = .45 + .55 * sin(t * (1 + r() * 3) + r() * 9) ** 2;
      c.globalAlpha = tw * (1 - y / y1 * .8);
      disc(x, y, s, col);
    }
    c.globalAlpha = 1;
  };
  const snow = (seed, n, t, size = 1, speed = 1, a = .9) => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const z = .35 + r() * .9, sx = r() * 2300, sy = r() * 1200, ph = r() * 9;
      const x = (sx + sin(t * .9 + ph) * 34 * z - t * 26 * speed * z + 4600) % 2300 - 190, y = (sy + t * 95 * z * speed) % 1200 - 60;
      c.globalAlpha = a * (.35 + z * .5);
      disc(x, y, (1.2 + z * 2.6) * size, '#fff');
    }
    c.globalAlpha = 1;
  };
  const bokeh = (seed, n, t, cols, y0, y1, a = .22) => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const x = r() * 2300 - 190, y = lerp(y0, y1, r()), s = 14 + r() * 40, k = cols[floor(r() * cols.length)];
      c.globalAlpha = a * (.5 + .5 * sin(t * 1.4 + r() * 9));
      c.globalCompositeOperation = 'lighter';
      disc(x + sin(t * .4 + i) * 12, y, s, k);
    }
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  };
  const ridge = (seed, y, amp, f, step = 26) => {
    const r = rng(seed), a = r() * 9, b = r() * 9, d = r() * 9;
    c.beginPath(); c.moveTo(-500, H + 500);
    for (let x = -500; x <= W + 500; x += step)
      c.lineTo(x, y - amp * (.55 * sin(x * .0021 * f + a) + .3 * sin(x * .0052 * f + b) + .15 * sin(x * .013 * f + d)));
    c.lineTo(W + 500, H + 500); c.closePath();
  };
  // A hanging cable from a to b with bulbs along it.
  const garland = (x0, y0, x1, y1, sag, n, cols, t, r = 5, wire = 'rgba(20,12,20,.7)') => {
    c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo((x0 + x1) / 2, (y0 + y1) / 2 + sag * 2, x1, y1); stroke(wire, 2);
    for (let i = 0; i <= n; i++) {
      const k = i / n, x = lerp(x0, x1, k), y = lerp(lerp(y0, (y0 + y1) / 2 + sag * 2, k), lerp((y0 + y1) / 2 + sag * 2, y1, k), k);
      bulb(x, y + r, r, cols[i % cols.length], .6 + .4 * sin(t * 5 + i * 1.9));
    }
  };
  const person = (x, y, h, coat, o = {}) => at(x, y, () => {
    // base at the feet, unit height 100
    if (!o.robe) { rect(-9, -26, 7, 26, o.leg || '#1c1622'); rect(2, -26, 7, 26, o.leg || '#1c1622'); }
    path(o.robe ? 'M-17,0 C-19,-40 -17,-74 0,-79 C17,-74 19,-40 17,0 Z' : 'M-16,-20 C-18,-52 -15,-76 0,-78 C15,-76 18,-52 16,-20 Z', coat);
    path(o.robe ? 'M3,-78 C17,-74 19,-40 17,0 L7,0 C10,-34 9,-60 3,-78Z' : 'M3,-78 C15,-76 18,-52 16,-20 L7,-20 C9,-46 8,-64 3,-78Z', 'rgba(20,8,40,.28)');
    disc(0, -88, 10.5, o.skin || '#c98d66');
    if (o.hood) path('M-13,-76 C-17,-104 -6,-103 1,-103 C13,-102 15,-88 13,-76 C9,-82 8,-94 0,-96 C-8,-94 -8,-84 -13,-76Z', coat);
    if (o.hair) path('M-11,-85 C-13,-102 11,-103 11,-87 C6,-95 -3,-95 -11,-85Z', o.hair);
    if (o.hat) { path('M-11,-93 C-9,-108 8,-112 19,-97 C12,-99 12,-96 11,-93Z', o.hat); rect(-12, -95, 24, 5, '#fff'); disc(19, -97, 4, '#fff'); }
    if (o.scarf) { rect(-10, -80, 20, 6, o.scarf); rect(4, -78, 6, 22, o.scarf); }
    if (o.candle) { rect(12, -58, 4, 14, '#fff3d0'); glow(14, -62, 60, '#ffb347', .55 + .2 * sin(o.candle * 9 + x)); oval(14, -63, 2.6, 5.5, '#fff1b8'); }
  }, h / 100 * (1), 0);

  const conifer = (x, y, h, col, lit, snowy) => at(x, y, () => {
    rect(-5, -8, 10, 14, '#2a1a18');
    for (let i = 0; i < 5; i++) {
      const yb = -4 - i * 18, w = 31 - i * 5.6, top = yb - 31;
      path(`M0,${top} C${w * .3},${top + 14} ${w * .7},${yb - 8} ${w},${yb} Q${w * .5},${yb + 5} 0,${yb + 4} Q${-w * .5},${yb + 5} ${-w},${yb} C${-w * .7},${yb - 8} ${-w * .3},${top + 14} 0,${top}Z`, col);
      path(`M0,${top} C${w * .3},${top + 14} ${w * .7},${yb - 8} ${w},${yb} Q${w * .6},${yb + 4} ${w * .28},${yb + 4} Q${w * .3},${yb - 12} 0,${top}Z`, lit);
      if (snowy) path(`M0,${top - 1} C${-w * .3},${top + 13} ${-w * .7},${yb - 9} ${-w},${yb - 1} Q${-w * .72},${yb - 1} ${-w * .5},${yb - 5} Q${-w * .3},${yb - 3} ${-w * .1},${yb - 13} Q${w * .1},${yb - 15} ${w * .22},${yb - 18} Q${w * .1},${top + 9} 0,${top - 1}Z`, snowy);
    }
  }, h / 108);

  const palm = (x, y, h, lean, trunk, leaf, lit, t = 0) => {
    const tx = x + lean * h, ty = y - h;
    c.beginPath(); c.moveTo(x - h * .025, y); c.quadraticCurveTo(x + lean * h * .15, y - h * .55, tx, ty);
    c.quadraticCurveTo(x + lean * h * .15 + h * .03, y - h * .5, x + h * .035, y); fill(trunk);
    for (let i = 0; i < 11; i++) {
      const a = -PI * .5 + (i - 5) * .5 + sin(t * 1.3 + i) * .03, L = h * (.42 + .06 * sin(i * 7)), dx = cos(a), dy = sin(a);
      const ex = tx + dx * L, ey = ty + dy * L * .6 + L * .42, mx = tx + dx * L * .6, my = ty + dy * L * .75 - L * .05;
      c.beginPath(); c.moveTo(tx, ty); c.quadraticCurveTo(mx, my - L * .05, ex, ey); c.quadraticCurveTo(mx - dx * L * .05, my + L * .2, tx, ty); fill(i % 2 ? leaf : lit);
      c.strokeStyle = i % 2 ? leaf : lit; c.lineWidth = h * .007; c.beginPath();
      for (let k = .2; k < 1; k += .085) {
        const q = 1 - k, px = q * q * tx + 2 * q * k * mx + k * k * ex, py = q * q * ty + 2 * q * k * my + k * k * ey;
        c.moveTo(px, py); c.lineTo(px + dx * L * .05, py + L * .2 * (1.05 - k * .6));
      }
      c.stroke();
    }
  };
  const windows = (x, y, w, h, nx, ny, seed, cols, p = .6, t = 0) => {
    const r = rng(seed), gw = w / nx, gh = h / ny;
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const on = r() < p, k = cols[floor(r() * cols.length)];
      if (on) { c.globalAlpha = .55 + .45 * r(); rect(x + i * gw + gw * .22, y + j * gh + gh * .25, gw * .56, gh * .5, k); }
    }
    c.globalAlpha = 1;
  };
  const ripple = (seed, n, y0, y1, cols, t, spread = 2300, x0 = -190, a = .5) => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const k = r() ** 1.4, y = lerp(y0, y1, k), w = (20 + r() * 110) * (.35 + k), x = x0 + r() * spread + sin(t * .8 + r() * 9) * 14;
      c.globalAlpha = a * (.3 + .7 * abs(sin(t * 1.5 + r() * 9)));
      oval(x, y, w, 1.4 + k * 3, cols[floor(r() * cols.length)]);
    }
    c.globalAlpha = 1;
  };
  const firework = (x, y, r, k, col, seed) => {
    if (k <= 0 || k >= 1) return;
    const q = rng(seed), g = out(k);
    glow(x, y, r * 1.5, col, (1 - k) * .55);
    for (let i = 0; i < 46; i++) {
      const a = i / 46 * TAU + q() * .1, d = r * g * (i % 2 ? 1 : .62) * (.92 + q() * .12), dx = cos(a), dy = sin(a);
      const px = x + dx * d, py = y + dy * d + k * k * r * .28;
      c.globalAlpha = (1 - k) ** .8; c.globalCompositeOperation = 'lighter';
      c.globalCompositeOperation = 'source-over'; c.beginPath(); c.moveTo(x + dx * d * .62, y + dy * d * .62 + k * k * r * .12); c.lineTo(px, py); stroke(col, 2.6);
      disc(px, py, 3.6, '#fffbe6');
    }
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
  };

  // ---------- scenes ----------
  // draw(t, L): L(depth, fn, rise) draws fn on a parallax layer. star = [x, y, depth] is where the travelling star rests.

  function sydney(t, L) {
    L(.05, () => {
      sky('#0b8fa8', [.35, '#5cc4c0'], [.55, '#ffe0a3'], [.62, '#ffc27a'], [1, '#ffb070']);
      glow(1010, 520, 700, '#ffd27a', .7); disc(1010, 520, 78, '#fff6d6'); glow(1010, 520, 210, '#fff0b8', .6);
      for (const [x, y, s] of [[250, 215, 1.2], [820, 130, .8], [1660, 250, 1.35]]) at(x + t * 8, y, () =>
        path('M-150,20 C-150,-6 -110,-14 -92,-8 C-84,-46 -22,-54 -4,-22 C22,-46 70,-32 74,-6 C112,-16 150,-2 150,20Z', 'rgba(255,250,232,.72)'), s);
    });
    L(.18, () => {
      ridge(5, 600, 26, 1.6); fill('#3e8f93');
      // Harbour Bridge
      const bx = 130, bw = 740, y = 584;
      c.strokeStyle = '#1f5f6b';
      for (const [rise, w] of [[262, 11], [212, 8]]) { c.beginPath(); c.moveTo(bx + 34, y - (rise > 240 ? 34 : 0)); c.quadraticCurveTo(bx + bw / 2, y - rise * 1.55, bx + bw - 34, y - (rise > 240 ? 34 : 0)); c.lineWidth = w; c.stroke(); }
      const arc = (k, r, o) => y - o * (1 - 2 * k * (1 - k)) - 0 - 2 * k * (1 - k) * r * 1.55;
      for (let i = 1; i < 26; i++) {
        const k = i / 26, x = lerp(bx + 34, bx + bw - 34, k), a = arc(k, 262, 34), b = arc(k, 212, 0);
        c.beginPath(); c.moveTo(x, a); c.lineTo(x, b); c.lineTo(lerp(bx + 34, bx + bw - 34, (i + 1) / 26), arc((i + 1) / 26, 262, 34)); stroke('#1f5f6b', 3);
        c.beginPath(); c.moveTo(x, b); c.lineTo(x, y - 44); stroke('#1f5f6b', 2);
      }
      rect(bx - 260, y - 50, bw + 420, 13, '#1f5f6b');
      for (const x of [bx + 2, bx + bw - 46]) { rect(x, y - 124, 44, 150, '#d9b48a'); rect(x + 26, y - 124, 18, 150, '#a9805f'); rect(x - 5, y - 130, 54, 10, '#efd0a4'); }
      for (let i = 0; i < 44; i++) bulb(bx - 240 + i * 27, y - 54, 2.6, ['#ff5148', '#ffe58a', '#46d9a5'][i % 3], .5 + .5 * sin(t * 5 + i));
    });
    L(.3, () => {
      // Opera House
      rect(-600, 600, 3200, 700, vgrad(600, 1080, '#ffc98a', [.06, '#5fc1b8'], [.4, '#128c9d'], [1, '#086074']));
      ripple(8, 150, 612, 900, ['#fff2c4', '#ffe0a0', '#a9ede0'], t);
      const g = c.createLinearGradient(0, 610, 0, 900); g.addColorStop(0, 'rgba(255,240,190,.75)'); g.addColorStop(1, 'rgba(255,240,190,0)');
      poly([[965, 604], [1055, 604], [1130, 900], [880, 900]], g);
      at(1250, 610, () => {
        path('M-240,0 L330,0 L352,34 L-270,34Z', '#b98a6b'); path('M-240,0 L330,0 L333,9 L-246,9Z', '#e7bd92');
        const sail = (x, w, h, f) => at(x, 0, () => {
          c.scale(f, 1);
          path(`M0,0 C${w * .02},${-h * .55} ${w * .35},${-h * .92} ${w},${-h} C${w * .76},${-h * .66} ${w * .72},${-h * .3} ${w * .78},0Z`, '#fff5df');
          path(`M${w * .34},0 C${w * .4},${-h * .5} ${w * .6},${-h * .85} ${w},${-h} C${w * .76},${-h * .66} ${w * .72},${-h * .3} ${w * .78},0Z`, '#f3cfa6');
          path(`M${w * .62},0 C${w * .62},${-h * .45} ${w * .76},${-h * .8} ${w},${-h} C${w * .76},${-h * .66} ${w * .72},${-h * .3} ${w * .78},0Z`, '#8f6a63');
          line(`M0,0 C${w * .02},${-h * .55} ${w * .35},${-h * .92} ${w},${-h}`, '#c98f70', 3.5); c.strokeStyle = 'rgba(190,140,100,.4)'; c.lineWidth = 1.5;
          for (let k = .16; k < .7; k += .14) { c.beginPath(); c.moveTo(w * k, 0); c.quadraticCurveTo(w * (k + .02), -h * .6, w * .92, -h * .97); c.stroke(); }
        });
        sail(320, 100, 92, -1); sail(236, 110, 110, -1);
        sail(-216, 128, 118, 1); sail(-138, 158, 172, 1); sail(-30, 190, 226, 1);
      });
      // sailing boats
      for (const [x, s, k] of [[890, .6, '#ff5a4f'], [420, 1, '#fff7e6'], [620, .55, '#ffd15c']]) at(x - t * 10, 660 + s * 26 + sin(t * 2 + x) * 3, () => {
        path('M-34,0 L36,0 L24,13 L-24,13Z', '#7b2d35'); path('M2,-4 L2,-86 Q34,-40 34,-6Z', k); path('M-3,-4 L-3,-74 Q-26,-36 -28,-6Z', '#fff7e6');
      }, s, sin(t * 1.6 + x) * .04);
    });
    L(.62, () => {
      // the wave and a surfing Santa
      const s = sin(t * 2) * 7;
      path(`M-500,${890 + s} C-60,${850} 330,${905} 640,${858} C820,${824} 930,${742 + s} 1120,${742 + s} C1010,${800} 1080,${882} 1290,${868} C1560,${846} 1800,${884} 2500,${852} L2500,1500 L-500,1500Z`, vgrad(740, 1080, '#7fe0d0', [.35, '#17a0aa'], [1, '#07647a']));
      path(`M640,${858} C820,${824} 930,${742 + s} 1120,${742 + s} C1072,${762} 1044,${800} 1052,${836} C1000,${790} 900,${846} 640,${858}Z`, '#c9fff0');
      for (let i = 0; i < 26; i++) disc(1120 - i * 14 + sin(t * 3 + i) * 4, 744 + s + (i * i) * .16 + sin(i * 5) * 5, 15 - i * .3, '#fff');
      for (let i = 0; i < 18; i++) { const k = (t * .9 + i * .37) % 1; c.globalAlpha = 1 - k; disc(1100 + i * 6 + k * 60, 744 - sin(k * PI) * 60 - i * 2, 4, '#fff'); } c.globalAlpha = 1;
      at(850, 792 + s * .8, () => {
        path('M-128,10 C-70,24 70,20 146,-14 C80,-10 -60,-12 -128,10Z', '#ffd24a'); path('M-100,12 C-50,19 60,14 120,-6 L112,-6 C50,6 -50,8 -100,12Z', '#e8423f');
        path('M-50,2 L-34,-44 L-4,-58 L6,-34 L-22,-26 L-30,4Z', '#d42a35'); path('M48,-4 L40,-42 L6,-58 L-6,-36 L20,-26 L28,0Z', '#b81f2e');
        path('M-54,8 L-52,-6 L-28,-4 L-26,8Z', '#2a1b22'); path('M26,4 L26,-10 L50,-12 L56,2Z', '#2a1b22');
        path('M-30,-46 C-36,-92 -14,-122 8,-122 C36,-118 38,-76 30,-46 Q0,-34 -30,-46Z', '#e33a3f'); path('M10,-122 C36,-118 38,-76 30,-46 Q22,-41 12,-40 C22,-70 20,-100 10,-122Z', '#b81f2e');
        path('M-32,-58 Q0,-44 33,-58 L31,-47 Q0,-33 -31,-47Z', '#2a1b22'); rect(-6, -54, 13, 11, '#ffd24a');
        path('M-18,-112 C-54,-108 -78,-94 -98,-104 L-100,-90 C-76,-76 -46,-84 -18,-90Z', '#e33a3f'); disc(-104, -98, 9, '#2a1b22');
        path('M20,-114 C54,-120 74,-138 90,-150 L100,-140 C84,-112 54,-96 24,-92Z', '#c9242f'); disc(100, -150, 9, '#2a1b22');
        disc(6, -136, 19, '#f3b48c'); path('M-13,-136 C-16,-104 0,-94 10,-94 C26,-98 30,-118 25,-136 C18,-124 -4,-124 -13,-136Z', '#fff');
        path('M-16,-142 C-20,-176 14,-184 40,-160 C54,-150 54,-140 60,-134 C46,-138 34,-150 26,-142Z', '#e33a3f'); path('M-18,-146 Q6,-156 28,-144 L27,-135 Q6,-146 -17,-137Z', '#fff'); disc(60, -132, 8, '#fff');
        path('M-6,-139 h9 v6 h-9z M8,-139 h11 v6 h-11z', '#1d1620');
      }, 1.18, -.12 + sin(t * 2.2) * .05);
    });
    L(1, () => {
      path('M-600,1010 C-100,950 500,1010 1000,986 C1400,960 1700,900 2600,930 L2600,1600 L-600,1600Z', vgrad(900, 1100, '#ffe3a6', '#e5a766'));
      path('M-600,1002 C-100,942 500,1002 1000,978 C1400,952 1700,892 2600,922 L2600,936 C1700,906 1400,968 1000,994 C500,1018 -100,958 -600,1018Z', 'rgba(255,255,255,.85)');
      // Norfolk pine dressed for summer
      at(1700, 1040, () => {
        rect(-9, -700, 18, 720, '#6d4536');
        const r = rng(21), cols = ['#ff4b45', '#ffd34d', '#fff5df', '#ff8a3c'];
        for (let i = 0; i < 9; i++) {
          const y = -140 - i * 66, w = 236 - i * 23, sw = sin(t * 1.4 + i * .6) * 5;
          for (const f of [-1, 1]) {
            path(`M0,${y - 18} C${f * w * .4},${y + 2} ${f * w * .8},${y - 6} ${f * (w + sw)},${y - 44} C${f * w * .9},${y + 14} ${f * w * .4},${y + 40} 0,${y + 24}Z`, f < 0 ? '#1d7a5a' : '#0f5a4a');
            path(`M0,${y - 18} C${f * w * .4},${y + 2} ${f * w * .8},${y - 6} ${f * (w + sw)},${y - 44} C${f * w * .8},${y + 6} ${f * w * .4},${y + 14} 0,${y - 4}Z`, f < 0 ? '#36a274' : '#1c7a5c');
          }
          for (let j = 0; j < 5; j++) { const q = (j - 2) / 2.2, bx = q * w * .82, by = y + 24 - q * q * 34; disc(bx, by + 8, 13 - i * .5, cols[(i + j) % 4]); disc(bx - 4, by + 4, 4, 'rgba(255,255,255,.8)'); }
        }
        disc(0, 0, 60, 'rgba(0,0,0,0)');
      }, 1, .012 * sin(t));
      oval(1710, 1046, 190, 16, 'rgba(150,80,50,.35)');
      // parcels on the sand
      for (const [x, y, w, h, k, r] of [[1770, 986, 100, 74, '#e33a3f', '#fff5df'], [1560, 996, 82, 60, '#0f9aa3', '#ffd34d']]) { rect(x, y, w, h, k); rect(x + w * .7, y, w * .3, h, 'rgba(60,10,40,.2)'); rect(x + w * .42, y, w * .16, h, r); path(`M${x + w / 2},${y} q-34,-34 -38,-8 q8,14 38,8 q34,-34 38,-8 q-8,14 -38,8`, r); }
    });
    L(1.7, () => palm(2230, 1180, 900, -.08, '#5b3240', '#0c4f50', '#126663', t));
  }

  function tokyo(t, L) {
    L(.05, () => { sky('#120c3a', '#3a1f73', [.55, '#a83f8c'], [.72, '#ff8f8a'], [1, '#ffc0a0']); stars(3, 90, t, 420); });
    L(.15, () => {
      const r = rng(77);
      for (let i = 0, x = -420; x < 2300; i++) { const w = 60 + r() * 90, h = 130 + r() * 230; rect(x, 720 - h, w, h + 60, i % 2 ? '#5b2f80' : '#6a3888'); windows(x, 726 - h, w, h, floor(w / 16), floor(h / 22), i, ['#ffd9a0', '#ff9fc0'], .35); x += w + r() * 12; }
    });
    L(.28, () => {
      // Tokyo Tower
      const X = 1230, top = 150, base = 800, w = y => 12 + 190 * ((y - top) / (base - top)) ** 2.3;
      glow(X, 520, 520, '#ff6a2a', .5); glow(X, 640, 300, '#ffb050', .45);
      rect(X - 3, 96, 6, 90, '#ffe9d0');
      for (const f of [-1, 1]) { c.beginPath(); for (let y = top; y <= base; y += 10) c.lineTo(X + f * w(y), y); for (let y = base; y >= top; y -= 10) c.lineTo(X + f * (w(y) - 5 - 26 * ((y - top) / (base - top))), y); fill(f < 0 ? '#ff7a34' : '#e5491f'); }
      c.lineWidth = 3.5; let y = top + 12, i = 0;
      while (y < base - 60) { const n = y + 14 + w(y) * .55; c.beginPath(); c.moveTo(X - w(y), y); c.lineTo(X + w(n), n); c.moveTo(X + w(y), y); c.lineTo(X - w(n), n); c.moveTo(X - w(n), n); c.lineTo(X + w(n), n); c.strokeStyle = i % 5 < 3 ? '#ff8c42' : '#fff1de'; c.stroke(); y = n; i++; }
      for (const [y, a, b] of [[290, 32, 24], [560, 92, 44]]) { rect(X - a, y, a * 2, b, '#fff3e0'); rect(X, y, a, b, '#e6b9a8'); for (let k = 0; k < a / 7; k++) rect(X - a + 5 + k * 14, y + b * .3, 8, b * .4, '#ffbf4d'); }
      for (let k = 0; k < 18; k++) { const y = 190 + k * 34; bulb(X - w(y), y, 3, '#ffe6a0', .5 + .5 * sin(t * 6 - k)); bulb(X + w(y), y, 3, '#ffe6a0', .5 + .5 * sin(t * 6 - k)); }
      path(`M${X - 110},${base} Q${X},${base - 150} ${X + 110},${base} Z`, '#8d2c62');
    });
    L(.42, () => {
      const r = rng(12);
      for (const [x, w, h, k] of [[-260, 210, 560, '#2a1658'], [-40, 190, 420, '#33196a'], [160, 170, 610, '#241250'], [340, 220, 380, '#3a1e70'], [1500, 170, 400, '#33196a'], [1680, 210, 590, '#241250'], [1900, 190, 460, '#2f1862']]) {
        rect(x, 840 - h, w, h + 50, k); rect(x + w * .75, 840 - h, w * .25, h + 50, 'rgba(10,4,40,.35)');
        windows(x + 6, 856 - h, w - 12, h - 20, floor(w / 20), floor(h / 25), x + 999, ['#ffe2a6', '#ffc27a', '#a8d8ff'], .55);
      }
      for (const [x, y, k, s] of [[212, 330, '#ff3f7f', 'クリスマス'], [1752, 350, '#37e0e6', 'おめでとう']]) {
        rect(x, y, 62, 330, '#160a38'); c.strokeStyle = k; c.lineWidth = 4; c.strokeRect(x + 4, y + 4, 54, 322); glow(x + 31, y + 165, 260, k, .35);
        c.fillStyle = '#fff'; c.font = '700 42px "XJP", serif'; c.textAlign = 'center'; [...s].forEach((g, i) => c.fillText(g, x + 31, y + 60 + i * 58));
      }
    });
    L(.7, () => {
      // wet avenue
      rect(-600, 800, 3200, 800, vgrad(800, 1080, '#ff9c96', [.12, '#8d3f93'], [.5, '#34206e'], [1, '#150b3c']));
      const g = c.createLinearGradient(0, 800, 0, 1080); g.addColorStop(0, 'rgba(255,140,70,.8)'); g.addColorStop(1, 'rgba(255,90,60,0)');
      poly([[1150, 802], [1310, 802], [1390, 1080], [1070, 1080]], g);
      ripple(31, 120, 815, 1080, ['#ffb38a', '#7fc8ff', '#ff86c8', '#fff'], t, 1700, 380, .38);
      // illuminated trees in perspective, far to near
      for (let i = 6; i >= 0; i--) for (const f of [-1, 1]) {
        const z = 1 / (.42 + i * .33), x = 1230 + f * 330 * z, y = 800 + 70 * z, h = 285 * z, blue = i % 2;
        const k1 = blue ? '#6fc3ff' : '#ffe0a0', k2 = blue ? '#3a78ff' : '#ffac4d', r = rng(i * 7 + f + 60);
        if (x < -300 || x > 2300) continue;
        glow(x, y - h * .74, h * .8, k2, .8);
        c.strokeStyle = '#2a1245'; c.lineCap = 'round';
        for (let b = 0; b < 7; b++) { const a = -PI / 2 + (b - 3) * .24; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x, y - h * .5, x + cos(a) * h * .55, y - h * .42 + sin(a) * h * .6); c.lineWidth = z * 2.4; c.stroke(); }
        for (let b = 0; b < 230; b++) {
          const a = r() * TAU, d = r() ** .6, bx = x + cos(a) * d * h * .42, by = y - h * .74 + sin(a) * d * h * .34, tw = .4 + .6 * sin(t * 4 + r() * 20) ** 2;
          c.globalAlpha = tw; disc(bx, by, (1.2 + r() * 1.7) * z * 1.25, r() < .3 ? '#fff' : k1);
        }
        c.globalAlpha = 1;
        for (let b = 0; b < 12; b++) disc(x + sin(b * 1.6) * z * 4, y - b * h * .035, 1.5 * z, k1);
        glow(x, y + h * .2, h * .4, k2, .3);
      }
      c.lineCap = 'butt';
    });
    L(.9, () => {
      const b = abs(sin(t * 3)) * 3;
      oval(1240, 1010, 110, 12, 'rgba(10,0,40,.5)');
      person(1206, 1008 - b, 200, '#e8dcc8', { hair: '#1a1020', scarf: '#d42a4a', skin: '#f1c7a5' });
      person(1276, 1008 - 3 + b, 218, '#3c2f86', { hair: '#1a1020', scarf: '#ffd06a', skin: '#e9b993' });
      // clear umbrella
      at(1246, 790, () => { c.globalAlpha = .55; path('M-140,20 C-130,-90 130,-90 140,20 Q118,2 94,20 Q70,2 47,20 Q24,2 0,20 Q-24,2 -47,20 Q-70,2 -94,20 Q-118,2 -140,20Z', '#e8408c'); c.globalAlpha = 1; line('M-140,20 C-130,-90 130,-90 140,20 M0,-64 L0,120 M0,-62 Q-50,-30 -47,20 M0,-62 Q50,-30 47,20', '#fff0f6', 3); });
      for (const [x, y, h, k] of [[860, 940, 130, '#1d1048'], [908, 944, 122, '#472070'], [1560, 950, 134, '#1d1048'], [1660, 958, 142, '#58246a'], [1022, 880, 74, '#1d1048'], [1420, 884, 78, '#1d1048']]) person(x, y, h, k, { skin: '#6a3a68', leg: '#120830' });
    });
    L(1.3, () => snow(9, 150, t, 1.2, .8));
  }

  // A San Fernando style parol: a five-point star inside rings of coloured petals.
  function parol(x, y, R, t, cols, seed = 0, sway = 0) {
    at(x, y, () => {
      glow(0, 0, R * 2.3, cols[0], .4);
      for (const f of [-1, 1]) for (let i = 0; i < 7; i++) line(`M${f * R * .5},${R * .75} Q${f * R * (.55 + i * .03)},${R * 1.2} ${f * R * (.42 + i * .05) + sin(t * 2 + i) * R * .03},${R * 1.75}`, cols[i % 3], R * .022);
      disc(0, 0, R, '#2a0c3e');
      for (let ring = 5; ring >= 1; ring--) {
        const n = 20, r0 = R * (.1 + ring * .17);
        for (let j = 0; j < n; j++) {
          const a = j / n * TAU + (ring % 2) * PI / n, k = cols[((ring + floor(t * 3.4) + (j % 2)) % cols.length + cols.length) % cols.length];
          oval(cos(a) * r0, sin(a) * r0, R * .1, R * (.035 + ring * .018), k, a);
          oval(cos(a) * r0, sin(a) * r0, R * .045, R * (.012 + ring * .008), 'rgba(255,255,255,.65)', a);
        }
      }
      c.lineJoin = 'round';
      starPath(0, 0, R * .98, R * .42, 5); c.globalAlpha = .34; fill('#fff3c0'); c.globalAlpha = 1; stroke('#fff3cf', R * .035);
      for (let i = 0; i < 5; i++) { const a = -PI / 2 + i * TAU / 5; c.beginPath(); c.moveTo(0, 0); c.lineTo(cos(a) * R * .98, sin(a) * R * .98); stroke('rgba(255,243,207,.7)', R * .018); }
      disc(0, 0, R * .13, '#fffbe8'); glow(0, 0, R * .7, '#fff2b0', .8);
      c.beginPath(); c.arc(0, 0, R, 0, TAU); stroke('#ffd86b', R * .04);
      for (let i = 0; i < 40; i++) { const a = i / 40 * TAU; c.globalAlpha = (i + floor(t * 8)) % 3 ? .45 : 1; disc(cos(a) * R, sin(a) * R, R * .026, '#fff'); } c.globalAlpha = 1;
    }, 1, sway);
  }

  function manila(t, L) {
    L(.05, () => { sky('#1a0638', '#4a0f63', [.6, '#a01f6d'], [.82, '#f0604f'], [1, '#ffb35c']); stars(14, 130, t, 560); glow(960, 860, 900, '#ff7a3c', .4); });
    L(.2, () => { for (const [x, h, l] of [[110, 400, .1], [330, 320, -.08], [1640, 360, .06], [1840, 440, -.12], [1480, 280, .1]]) palm(x, 830, h, l, '#2e0a3c', '#2e0a3c', '#3c0f49', t); ridge(4, 800, 18, 2); fill('#2e0a3c'); });
    L(.36, () => at(1010, 850, () => {
      // Baroque stone church
      rect(-250, -330, 500, 350, hgrad(-250, 250, '#e6a46c', '#a4506a')); path('M-250,-330 C-190,-340 -190,-420 -120,-430 C-90,-490 90,-490 120,-430 C190,-420 190,-340 250,-330Z', hgrad(-250, 250, '#f2b87c', '#ad5870'));
      path('M-60,-452 L0,-528 L60,-452Z', '#d98a68'); rect(-4, -590, 8, 66, '#ffe9b0'); rect(-20, -572, 40, 8, '#ffe9b0');
      for (const f of [-1, 1]) { const x = f < 0 ? -390 : 250; rect(x, -420, 140, 440, f < 0 ? '#d58c62' : '#8f4060'); rect(x - 8, -300, 156, 14, '#ffd59a'); rect(x - 8, -426, 156, 14, '#ffd59a'); path(`M${x},-426 C${x + 6},-500 ${x + 134},-500 ${x + 140},-426Z`, f < 0 ? '#b2566a' : '#7a3058'); rect(x + 66, -540, 8, 60, '#ffe9b0'); rect(x + 54, -526, 32, 7, '#ffe9b0'); for (const y of [-385, -255, -120]) { path(`M${x + 42},${y + 76} V${y + 28} a28,28 0 0 1 56,0 V${y + 76}Z`, '#ffcf6a'); glow(x + 70, y + 40, 90, '#ffb040', .5); } }
      for (const y of [-330, -170]) { rect(-256, y - 8, 512, 14, '#ffdca4'); }
      for (let i = 0; i < 6; i++) rect(-236 + i * 90 + (i > 2 ? 0 : 0), -324, 20, 344, 'rgba(255,226,170,.55)');
      path('M-66,20 V-86 a66,66 0 0 1 132,0 V20Z', '#ffdf8a'); glow(0, -50, 260, '#ffb040', .8); path('M-46,20 V-80 a46,46 0 0 1 92,0 V20Z', '#fff6cf');
      for (const x of [-158, 158]) path(`M${x - 28},-10 V-88 a28,28 0 0 1 56,0 V-10Z`, '#ffcf6a');
      disc(0, -250, 44, '#ffdf8a'); for (let i = 0; i < 8; i++) line(`M0,-250 L${cos(i * PI / 4) * 44},${-250 + sin(i * PI / 4) * 44}`, '#a4506a', 4); glow(0, -250, 130, '#ffb040', .5);
      const cs = ['#ff4d7e', '#ffe06a', '#4be3c0', '#ff9640'];
      for (const f of [-1, 1]) { garland(f * 250, -330, 0, -470, 14, 16, cs, t, 4); garland(f * 390, -425, f * 60, -430, 40, 18, cs, t + 1, 4); garland(f * 250, -170, 0, -170, 24, 14, cs, t, 4); }
    }));
    L(.6, () => {
      path('M-600,850 H2600 V1600 H-600Z', vgrad(850, 1080, '#d9614f', [.25, '#7a1f5c'], [1, '#24083a']));
      ripple(6, 80, 862, 1060, ['#ffd98a', '#ff8fb0', '#7be8d0'], t, 1900, 100, .3);
      const r = rng(9);
      for (let i = 0; i < 34; i++) { const x = 330 + r() * 1420, d = r(), y = 890 + d * 90; person(x, y, 84 + d * 70, ['#3a0f4c', '#541a5e', '#7a2560', '#2a0a40'][i % 4], { skin: '#8d4a52', leg: '#1c0630', hair: '#1c0630', candle: i % 3 ? 0 : t + i }); }
    });
    L(.85, () => {
      const cs = ['#ff3f74', '#ffd23f', '#27d3b0', '#ff8a2b', '#4d8bff'];
      line('M-400,60 Q500,250 1000,60 T2400,80', 'rgba(255,220,170,.5)', 3);
      parol(300, 250, 108, t + .4, ['#ffd23f', '#ff3f74', '#27d3b0'], 1, sin(t * 1.3) * .06);
      parol(560, 430, 70, t + 1.1, ['#27d3b0', '#ffd23f', '#4d8bff'], 2, sin(t * 1.5 + 1) * .07);
      parol(1690, 300, 128, t + 2, ['#4d8bff', '#ff3f74', '#ffd23f'], 3, sin(t * 1.2 + 2) * .05);
      parol(1450, 170, 74, t + .8, ['#ff8a2b', '#ffd23f', '#ff3f74'], 4, sin(t * 1.6 + 3) * .07);
      line('M1010,-300 V110', 'rgba(255,220,170,.6)', 3);
      parol(1010, 330, 215, t, cs, 0, sin(t * 1.1) * .025);
    });
    L(1.5, () => { parol(1880, 820, 170, t + 3, ['#ff3f74', '#ffd23f', '#ff8a2b', '#27d3b0'], 5, sin(t) * .04); bokeh(4, 16, t, ['#ff9a4a', '#ff4f88', '#ffe07a'], 600, 1080, .16); });
  }

  function lalibela(t, L) {
    L(.05, () => { sky('#0c1440', '#273a7c', [.42, '#a35a86'], [.58, '#ffa566'], [1, '#ffcb7a']); stars(41, 220, t, 520); glow(1380, 560, 700, '#ffb060', .6); });
    L(.14, () => { ridge(8, 520, 60, 1.5); fill('#8b4d7c'); });
    L(.22, () => { ridge(18, 566, 50, 2.2); fill('#7b3550'); for (let i = 0; i < 16; i++) { const x = i * 150 - 200 + sin(i * 9) * 50, s = .6 + (i % 3) * .22; at(x, 578 + sin(i * 4) * 14, () => { rect(-3, -44, 6, 50, '#3c1838'); oval(0, -56, 58, 15, '#4a2444'); oval(-14, -62, 40, 10, '#6b3350'); }, s); } });
    L(.5, () => {
      // Bete Giyorgis, cut down into the rock: extruded cross inside a square pit
      const cx = 1130, cy = 610, S = 80, a = .62, HZ = 4.7;
      const pr = (x, y, z) => [cx + (x * cos(a) - y * sin(a)) * S * 1.22, cy + (x * sin(a) + y * cos(a)) * S * .62 - (z - HZ) * S * .6 + 90];
      path('M-600,590 C200,560 900,600 1400,572 C1900,560 2200,590 2600,580 V1700 H-600Z', vgrad(570, 1080, '#e2794a', [.4, '#b8472f'], [1, '#6a1f2a']));
      const rr = rng(5);
      for (let i = 0; i < 90; i++) { const x = rr() * 2400 - 250, y = 610 + rr() ** 1.2 * 470; line(`M${x},${y} q${40 + rr() * 60},${-8 + rr() * 16} ${90 + rr() * 140},${rr() * 10}`, i % 2 ? 'rgba(90,20,30,.28)' : 'rgba(255,190,120,.25)', 3 + rr() * 5); }
      const q = 4.15, sq = [[-q, -q], [q, -q], [q, q], [-q, q]], topS = sq.map(p => pr(p[0], p[1], HZ)), bot = sq.map(p => pr(p[0], p[1], 0));
      c.save(); poly(topS); c.clip();
      poly(topS, '#4a1424'); poly([topS[0], topS[1], bot[1], bot[0]], vgrad(topS[0][1], bot[1][1], '#c4543a', '#5a1a2a')); poly([topS[0], topS[3], bot[3], bot[0]], vgrad(topS[0][1], bot[3][1], '#8f3230', '#421225'));
      for (let i = 1; i < 9; i++) { line(`M${pr(-q, -q, i * .55).join()} L${pr(q, -q, i * .55).join()}`, 'rgba(50,10,25,.25)', 3); line(`M${pr(-q, -q, i * .55).join()} L${pr(-q, q, i * .55).join()}`, 'rgba(30,5,20,.25)', 3); }
      poly(bot, '#5d1f2c');
      const w = 1, l = 2.55, X = [[-w, -l], [w, -l], [w, -w], [l, -w], [l, w], [w, w], [w, l], [-w, l], [-w, w], [-l, w], [-l, -w], [-w, -w]];
      const faces = X.map((p, i) => { const n = X[(i + 1) % 12], nx = n[1] - p[1], ny = p[0] - n[0]; return { p, n, vis: nx * sin(a) + ny * cos(a), side: nx * cos(a) - ny * sin(a), d: ((p[0] + n[0]) * sin(a) + (p[1] + n[1]) * cos(a)) / 2 }; }).filter(f => f.vis > .01).sort((u, v) => u.d - v.d);
      for (const f of faces) {
        const right = f.side > 0, A = pr(...f.p, HZ), B = pr(...f.n, HZ), C = pr(...f.n, 0), D = pr(...f.p, 0);
        poly([A, B, C, D], right ? vgrad(A[1], C[1], '#ffb277', '#a03c33') : vgrad(A[1], C[1], '#b14a3c', '#5b1a2c'));
        const m = (k, z) => { const u = lerp(f.p[0], f.n[0], k), v = lerp(f.p[1], f.n[1], k); return pr(u, v, z); };
        for (const z of [3.35, 1.7]) line(`M${m(0, z).join()} L${m(1, z).join()}`, right ? '#ffd09a' : '#d0694a', 5);
        for (const [k, z, h] of [[.5, 2.1, .95], [.5, .5, .8]]) { poly([m(k - .13, z + h), m(k + .13, z + h), m(k + .13, z), m(k - .13, z)], '#ffc55c'); const g = m(k, z + h / 2); glow(g[0], g[1], 80, '#ff9a3a', .6); }
      }
      const top = k => X.map(p => pr(p[0] * k + 0, p[1] * k, HZ));
      const crossTop = d => [[-w + d, -l + d], [w - d, -l + d], [w - d, -w + d], [l - d, -w + d], [l - d, w - d], [w - d, w - d], [w - d, l - d], [-w + d, l - d], [-w + d, w - d], [-l + d, w - d], [-l + d, -w + d], [-w + d, -w + d]].map(p => pr(p[0], p[1], HZ));
      poly(crossTop(0), '#ffb06e'); poly(crossTop(.22), '#8f3a34'); poly(crossTop(.3), '#ffbf80'); poly(crossTop(.5), '#8f3a34'); poly(crossTop(.57), '#ffcf94');
      c.restore();
      poly(topS); stroke('#ffb984', 6);
      // pilgrims in white round the rim, back edge first
      const ppl = []; const r = rng(66);
      for (const [u, v, n, o] of [[0, 1, 26, .22], [3, 0, 22, .22], [1, 2, 22, .5], [2, 3, 24, .5]]) for (let i = 0; i < n; i++) { const k = i / n + r() * .02, A = topS[u], B = topS[v], ox = (A[0] + B[0]) / 2 - (topS[0][0] + topS[2][0]) / 2, oy = (A[1] + B[1]) / 2 - (topS[0][1] + topS[2][1]) / 2; ppl.push([lerp(A[0], B[0], k) + ox * o * .16 * (1 + r()), lerp(A[1], B[1], k) + oy * o * .3 * (1 + r()) + 4, r()]); }
      ppl.sort((p, q) => p[1] - q[1]).forEach(([x, y, k], i) => person(x, y, 40 + (y - 500) * .085, ['#fff6e6', '#f3dcc8', '#ffe8cc'][i % 3], { robe: 1, hood: 1, skin: '#5a2f28', candle: i % 3 ? 0 : t + i }));
    });
    L(1.25, () => {
      path('M-600,1120 C0,1070 500,1130 1000,1110 C1500,1090 2000,980 2700,1000 V1800 H-600Z', '#3d0f22');
      const r = rng(17);
      for (let i = 0; i < 15; i++) { const x = 820 + i * 92 + r() * 30, y = 1235 + r() * 24 - abs(i - 5.5) ** 1.6 * 4; person(x, y + sin(t * 2 + i) * 3, 232 + r() * 46, i % 2 ? '#f6e2d2' : '#fff4e2', { robe: 1, hood: 1, skin: '#4a2520', candle: i % 2 ? t + i : 0 }); }
      // processional umbrella and crosses
      at(1700, 880 + sin(t * 2) * 5, () => { rect(-4, -10, 8, 320, '#8a4a20'); path('M-150,0 C-130,-110 130,-110 150,0Z', '#c81f4b'); path('M-50,-79 C-20,-60 -16,-30 -18,0 H18 C16,-30 20,-60 50,-79 C20,-88 -20,-88 -50,-79Z', '#ffcc45'); path('M60,-77 C110,-60 140,-34 150,0 H84 C84,-30 76,-56 60,-77Z', '#8f1440'); for (let i = 0; i < 16; i++) { line(`M${-146 + i * 19.5},0 v26`, '#ffcc45', 5); } disc(0, -88, 9, '#ffe08a'); });
      at(1545, 900, () => { rect(-4, 0, 8, 260, '#8a4a20'); line('M0,-110 V0 M-52,-56 H52', '#ffd66a', 13); c.beginPath(); c.arc(0, -56, 34, 0, TAU); stroke('#ffd66a', 8); starPath(0, -56, 26, 12, 4, 0); fill('#fff0b8'); glow(0, -56, 170, '#ffc04a', .5); });
    });
  }

  function lapland(t, L) {
    L(.05, () => {
      sky('#030a24', '#06224a', [.55, '#0b4c66'], [.7, '#2c8a88'], [1, '#8fd6c0']); stars(22, 260, t, 640);
      const s = once('aur', () => { const k = canvas(32, 256), g = k.getContext('2d'), q = g.createLinearGradient(0, 0, 0, 256); q.addColorStop(0, 'rgba(150,60,255,0)'); q.addColorStop(.35, 'rgba(140,80,255,.35)'); q.addColorStop(.72, 'rgba(60,255,170,.8)'); q.addColorStop(.93, 'rgba(190,255,190,.95)'); q.addColorStop(1, 'rgba(60,255,170,0)'); g.fillStyle = q; g.fillRect(0, 0, 32, 256); const m = g.createLinearGradient(0, 0, 32, 0); m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(.5, '#000'); m.addColorStop(1, 'rgba(0,0,0,0)'); g.globalCompositeOperation = 'destination-in'; g.fillStyle = m; g.fillRect(0, 0, 32, 256); return k; });
      c.globalCompositeOperation = 'lighter';
      for (const [y0, amp, h, sp, a, f] of [[420, 90, 330, .55, .5, 1], [300, 70, 260, .4, .34, 1.6], [530, 50, 230, .7, .3, 2.2]])
        for (let x = -300; x < 2250; x += 12) {
          const w = x * .0022 * f, y = y0 + amp * sin(w + t * sp) + amp * .5 * sin(w * 2.3 - t * sp * 1.4), k = .35 + .65 * (.5 + .5 * sin(w * 3.1 + t * 1.2 + sin(w * 7 + t))) * (.6 + .4 * sin(x * .045 + t * 1.6) * sin(x * .017 - t));
          c.globalAlpha = a * k * .52; const hh = h * (.7 + .5 * sin(w * 4 + t * .9) ** 2); c.drawImage(s, x - 24, y - hh, 48, hh);
        }
      c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    });
    L(.18, () => { ridge(10, 690, 80, 1.1); fill(vgrad(600, 800, '#4e9fae', '#a9dcd6')); ridge(13, 742, 34, 2.4); fill('#2b6c84'); });
    L(.3, () => { const r = rng(4); for (let i = 0; i < 62; i++) conifer(-260 + i * 40 + r() * 20, 800 + r() * 14, 80 + r() * 110, '#0f3d57', '#0a3049', 'rgba(160,220,225,.45)'); });
    L(.5, () => {
      path('M-600,800 C200,770 700,820 1200,794 C1700,770 2100,800 2700,780 V1700 H-600Z', vgrad(780, 1080, '#c9f0ea', [.3, '#86c0d6'], [1, '#2f5f95']));
      for (const [x, y, h] of [[620, 842, 330], [740, 850, 240], [1560, 838, 350], [1690, 850, 420], [1840, 856, 330], [470, 856, 260]]) { oval(x + 26, y, h * .32, 11, 'rgba(20,60,110,.35)'); conifer(x, y, h, '#0d4150', '#07303f', '#eafcf8'); }
      // log cabin
      at(1160, 880, () => {
        oval(20, 8, 300, 24, 'rgba(20,60,110,.35)'); glow(0, -70, 480, '#ffa03c', .55);
        for (let i = 0; i < 7; i++) { rect(-210, -26 - i * 24, 280, 24, i % 2 ? '#8a4a30' : '#9c5636'); disc(-210, -14 - i * 24, 12, '#c98455'); disc(-210, -14 - i * 24, 6, '#8a4a30'); }
        path('M70,0 V-170 L150,-268 L230,-170 V0Z', '#6d3528'); for (let i = 1; i < 10; i++) line(`M${70 + Math.max(0, i - 7) * 20},${-i * 24} H${230 - Math.max(0, i - 7) * 20}`, '#4f241f', 3);
        path('M-250,-160 L-160,-300 H160 L62,-160Z', '#e9fbf8'); path('M-250,-160 L62,-160 L62,-142 Q20,-128 -30,-144 Q-90,-126 -140,-144 Q-200,-128 -250,-144Z', '#bfe6ea'); path('M150,-300 L262,-152 L240,-140 L150,-262 L66,-150 L48,-160Z', '#f7fffd');
        rect(-90, -352, 46, 70, '#6d3528'); rect(-96, -362, 58, 14, '#f7fffd');
        for (let i = 0; i < 9; i++) { const k = (t * .28 + i / 9) % 1; c.globalAlpha = .4 * (1 - k); disc(-67 + sin(k * 6 + i) * 16 + k * 70, -370 - k * 220, 13 + k * 42, '#d8ecf2'); } c.globalAlpha = 1;
        for (const [x, y] of [[-160, -112], [-60, -112]]) { rect(x - 6, y - 6, 72, 72, '#d8a070'); rect(x, y, 60, 60, '#ffd878'); rect(x + 28, y, 4, 60, '#a5613c'); rect(x, y + 28, 60, 4, '#a5613c'); glow(x + 30, y + 30, 130, '#ffb84a', .75); }
        path('M120,0 V-92 a30,30 0 0 1 60,0 V0Z', '#c93a3a'); c.beginPath(); c.arc(150, -74, 17, 0, TAU); stroke('#2f8a5a', 9); disc(150, -56, 5, '#ffd24a');
        path('M-160,10 L-40,10 L10,70 L-240,70Z', 'rgba(255,200,100,.28)');
        garland(-250, -148, 62, -148, 9, 16, ['#ffd870', '#ff5a4a', '#6fe0a8'], t, 4); garland(66, -146, 150, -258, 8, 7, ['#ffd870'], t, 4); garland(150, -258, 240, -140, 8, 7, ['#ffd870'], t + 1, 4);
      }, 1.12);
    });
    const deer = (x, y, s, f, k, nod) => at(x, y, () => {
      c.scale(f, 1); const dk = '#4a2a2c';
      for (const [a, b] of [[-52, 0], [-34, 1], [38, 0], [54, 1]]) path(`M${a - 8},-84 L${a + 9},-84 L${a + 4},-40 L${a + 5},0 L${a - 5},0 L${a - 5},-40Z`, b ? dk : k);
      path('M-74,-118 C-60,-142 20,-134 58,-140 C80,-138 78,-92 60,-80 C20,-66 -30,-70 -62,-78 C-80,-86 -82,-104 -74,-118Z', k); path('M-62,-78 C-30,-70 20,-66 60,-80 C40,-92 -30,-90 -70,-92Z', '#e9d3bd'); path('M-74,-118 q-16,4 -12,20 l14,-6z', '#f5e6d4');
      at(58, -122, () => {
        path('M-22,8 C-4,-30 8,-56 24,-70 L46,-54 C36,-30 26,8 6,34Z', '#e9d3bd'); path('M16,-70 C26,-88 48,-82 62,-66 C78,-58 82,-46 74,-42 C58,-38 38,-42 24,-50Z', k); disc(78, -50, 5, '#2a1518'); disc(45, -67, 3.4, '#170b10'); path('M18,-72 l-20,-6 l12,16z', dk);
        line('M26,-78 C10,-110 -10,-126 -4,-164 M8,-108 C-10,-112 -22,-122 -24,-140 M-6,-134 C6,-140 14,-150 14,-164 M32,-80 C36,-112 24,-134 40,-168 M31,-116 C46,-122 52,-134 52,-148 M34,-82 C48,-84 56,-94 60,-106', '#d9b48c', 6);
        line('M-14,16 Q2,22 20,-10', '#d42a3a', 9); disc(2, 20, 6, '#ffd24a');
      }, 1, nod);
    }, s);
    L(.85, () => {
      path('M-600,960 C100,920 700,985 1300,950 C1800,925 2100,960 2700,930 V1800 H-600Z', vgrad(930, 1090, '#effffb', '#7fb0d8'));
      oval(1520, 972, 130, 12, 'rgba(20,60,120,.35)'); deer(1520, 972, 1.25, -1, '#8a5a48', .06 * sin(t * 1.5)); oval(820, 976, 100, 10, 'rgba(20,60,120,.35)'); deer(820, 976, .95, 1, '#7a4c40', .3 + .06 * sin(t * 1.2 + 2));
      for (const [x, y] of [[1010, 980], [1090, 1000], [1180, 984], [1290, 1008]]) { rect(x - 13, y - 22, 26, 24, '#dff6fa'); glow(x, y - 16, 110, '#ffa53c', .75); disc(x, y - 12, 8, '#ffe9a8'); }
    });
    L(1.7, () => { conifer(1990, 1330, 980, '#06263a', '#041c2d', '#a9d9e4'); });
    L(1.3, () => snow(19, 130, t, 1.25, .6));
  }

  function strasbourg(t, L) {
    L(.05, () => { sky('#22174f', '#5c2f7a', [.5, '#c8567e'], [.7, '#ff9e78'], [1, '#ffd09a']); stars(15, 80, t, 380); });
    L(.16, () => {
      // cathedral with its single spire
      at(1420, 790, () => {
        const k = '#7c3d78', d = '#642f69';
        rect(-130, -400, 260, 420, k); rect(50, -400, 80, 420, d); path('M-130,-400 H-20 L-28,-560 H-122Z', k); path('M-116,-556 L-75,-760 L-34,-556Z', k); path('M-75,-760 L-34,-556 H-62Z', d); rect(-77, -800, 4, 50, k); rect(-86, -788, 22, 4, k);
        for (let i = 0; i < 6; i++) for (const f of [-1, 1]) path(`M${-75 + f * (40 - i * 6.2)},${-560 - i * 32} l${f * 9},-24 l${-f * 14},4z`, k);
        disc(0, -270, 56, '#ffb873'); disc(0, -270, 20, d); for (let i = 0; i < 12; i++) line(`M0,-270 L${cos(i * PI / 6) * 56},${-270 + sin(i * PI / 6) * 56}`, d, 4); glow(0, -270, 170, '#ff9a4a', .5);
        for (const x of [-96, -64, 64, 96]) for (const y of [-180, -360]) path(`M${x - 9},${y + 80} V${y} l9,-16 l9,16 V${y + 80}Z`, '#d9708a'); path('M-34,20 V-90 L0,-150 L34,-90 V20Z', '#ffb873'); for (const x of [-120, -40, 40, 120]) path(`M${x - 8},-400 L${x},-450 L${x + 8},-400Z`, d);
      }, .92);
      ridge(3, 760, 10, 3); fill('#8a4478');
    });
    const house = (x, y, w, h, wall, shade, wood, seed, roof = '#6b2a3e') => at(x, y, () => {
      const r = rng(seed), g = w * .82;
      rect(0, -h, w, h, wall); rect(w * .78, -h, w * .22, h, shade);
      path(`M${-w * .08},${-h} L${w / 2},${-h - g} L${w * 1.08},${-h}Z`, wall); path(`M${w / 2},${-h - g} L${w * 1.08},${-h} H${w * .78}Z`, shade);
      c.lineCap = 'butt'; const n = 3, fh = h / n;
      for (let f = 0; f < n; f++) {
        const yy = -h + f * fh; rect(-w * .02, yy - 5, w * 1.04, 11, wood);
        for (let i = 0; i <= 3; i++) rect(i * w / 3 - (i ? i == 3 ? 9 : 4 : 0), yy, 9, fh, wood);
        if (f < 2) for (const i of [0, 1, 2]) {
          const wx = i * w / 3 + w / 6, ww = w * .13; if (r() < .45) line(`M${i * w / 3 + 6},${yy + fh} L${i * w / 3 + w / 3 - 4},${yy + 6} M${i * w / 3 + 6},${yy + 6} L${i * w / 3 + w / 3 - 4},${yy + fh}`, wood, 6);
          rect(wx - ww / 2 - 4, yy + fh * .22, ww + 8, fh * .52, wood); const on = r() < .85; rect(wx - ww / 2, yy + fh * .26, ww, fh * .44, on ? '#ffd880' : '#5a3a6a'); if (on) glow(wx, yy + fh * .48, w * .22, '#ffae48', .55); rect(wx - 2, yy + fh * .26, 4, fh * .44, wood);
          const sh = ['#2f7a62', '#b93444', '#35608f'][seed % 3]; rect(wx - ww / 2 - ww * .42, yy + fh * .22, ww * .38, fh * .52, sh); rect(wx + ww / 2 + ww * .05, yy + fh * .22, ww * .38, fh * .52, sh); rect(wx - ww * .75, yy + fh * .75, ww * 1.5, 9, '#fff');
        }
      }
      line(`M${w * .5},${-h - g} V${-h} M${w * .25},${-h - g * .5} V${-h} M${w * .75},${-h - g * .5} V${-h} M${w * .18},${-h - g * .38} H${w * .82} M${w * .25},${-h} L${w * .5},${-h - g * .38} L${w * .75},${-h}`, wood, 8);
      rect(w * .43, -h - g * .32, w * .14, g * .24, wood); rect(w * .45, -h - g * .3, w * .1, g * .2, '#ffd880'); glow(w * .5, -h - g * .2, w * .2, '#ffae48', .5);
      path(`M${-w * .16},${-h + 14} L${w / 2},${-h - g - 34} L${w * 1.16},${-h + 14} L${w * 1.06},${-h + 14} L${w / 2},${-h - g + 14} L${-w * .06},${-h + 14}Z`, roof);
      path(`M${-w * .16},${-h + 6} L${w / 2},${-h - g - 46} L${w * 1.16},${-h + 6} Q${w * 1.1},${-h + 2} ${w * 1.06},${-h - 8} L${w / 2},${-h - g - 14} L${-w * .05},${-h - 8} Q${-w * .1},${-h + 4} ${-w * .16},${-h + 6}Z`, '#fff6f4');
      garland(-w * .1, -h + 14, w * 1.1, -h + 14, 10, 13, ['#ffe39a', '#ff7a5a'], t + seed, 4);
    });
    L(.42, () => {
      house(-190, 850, 250, 370, '#f7d9b0', '#d79a86', '#6a2a38', 4); house(80, 850, 230, 430, '#e88f78', '#b85a66', '#5a2232', 5); house(330, 850, 260, 350, '#ffe9c4', '#dca992', '#6a2a38', 6); house(610, 850, 210, 400, '#f2b25e', '#c5744f', '#5a2232', 7);
      house(1500, 850, 230, 380, '#f7d9b0', '#d79a86', '#6a2a38', 8); house(1750, 850, 260, 440, '#d9707a', '#a44660', '#4f1c30', 9); house(2030, 850, 240, 360, '#ffe9c4', '#dca992', '#6a2a38', 10);
    });
    L(.6, () => {
      path('M-600,850 C200,836 1200,850 2700,840 V1700 H-600Z', vgrad(840, 1080, '#ffe0cc', [.3, '#e8a6b0'], [1, '#7a4a88'])); ripple(2, 50, 870, 1060, ['#fff', '#ffd9a0'], 0, 1900, 100, .5);
      // the great tree
      at(1160, 900, () => {
        glow(0, -330, 620, '#ffb050', .5); oval(0, 4, 230, 20, 'rgba(80,30,90,.4)'); conifer(0, 0, 700, '#1f6a50', '#124a41', 'rgba(255,246,240,.8)');
        const r = rng(71), cs = ['#ffe39a', '#ff5a52', '#fff', '#ffc04a'];
        for (let i = 0; i < 150; i++) { const k = r(), y = -40 - k * 560, w = 180 * (1 - k * .93) + 4, x = (r() * 2 - 1) * w * .92; bulb(x, y, 2.5 + r() * 3, cs[i % 4], .35 + .65 * sin(t * 4 + r() * 20) ** 2); }
        for (let i = 0; i < 26; i++) { const k = r(), y = -40 - k * 520, w = 165 * (1 - k * .93), x = (r() * 2 - 1) * w; disc(x, y, 10, i % 2 ? '#d92b3f' : '#ffc94d'); disc(x - 3, y - 3, 3, 'rgba(255,255,255,.8)'); }
      });
    });
    const stall = (x, y, s, k, item) => at(x, y, () => {
      glow(0, -100, 260, '#ffae48', .6); rect(-130, -170, 260, 170, '#6a2f35'); rect(-118, -158, 236, 96, '#ffcf74'); rect(-118, -158, 236, 26, '#e8963e');
      for (let i = 0; i < 9; i++) item(-100 + i * 25, -76, i); rect(-140, -66, 280, 16, '#a85a40'); rect(-130, -50, 260, 50, '#87403a'); for (let i = 0; i < 9; i++) rect(-126 + i * 29, -50, 3, 50, '#6a2f35');
      for (let i = 0; i < 8; i++) { const a = -160 + i * 40; path(`M${a * .84},-236 L${(a + 40) * .84},-236 L${a + 40},-160 a20,18 0 0 1 -40,0Z`, i % 2 ? '#fff3e6' : k); }
      path('M-146,-232 C-130,-262 -60,-256 0,-264 C70,-256 130,-260 146,-232 Q100,-222 60,-232 Q0,-220 -50,-232 Q-100,-222 -146,-232Z', '#fffafa');
      garland(-160, -150, 160, -150, 10, 12, ['#ffe39a', '#ff6a5a', '#8be0b0'], t + x, 5);
    }, s);
    L(.8, () => {
      stall(820, 970, 1.12, '#d6303f', (x, y, i) => { disc(x, y, 11, ['#d6303f', '#ffd24a', '#3f8f78'][i % 3]); disc(x - 3, y - 4, 3, '#fff'); });
      stall(1530, 965, 1.18, '#2f7a62', (x, y) => { path(`M${x},${y - 14} C${x - 16},${y - 30} ${x - 24},${y - 8} ${x},${y + 8} C${x + 24},${y - 8} ${x + 16},${y - 30} ${x},${y - 14}Z`, '#a8502e'); });
      garland(-200, 330, 1160, 250, 120, 40, ['#ffe39a'], t, 5); garland(1160, 250, 2200, 330, 110, 32, ['#ffe39a'], t + 2, 5);
      const cs = ['#8f2a48', '#2f4f7f', '#3f6f5a', '#c4553f', '#5a2f6f', '#d9a050'], sk = ['#e9b48c', '#a5684a', '#f3c9a5'];
      [[650, 160], [990, 150], [1040, 168], [1090, 110], [1220, 164], [1280, 156], [1335, 104], [1730, 170], [1790, 158]].forEach(([x, h], i) => person(x + sin(t * .8 + i) * 5, 1000 + (i % 3) * 10, h, cs[i % 6], { skin: sk[i % 3], hat: i % 3 == 1 && '#d6303f', hair: i % 3 != 1 && '#3a1c28', scarf: cs[(i + 3) % 6] }));
    });
    L(1.35, () => { snow(29, 190, t, 1.3, .8); });
  }

  function rio(t, L) {
    L(.05, () => {
      sky('#071a4a', '#143f86', [.45, '#3f6fb0'], [.6, '#f08a7a'], [.7, '#ffc47a'], [1, '#ffd890']); stars(52, 120, t, 420);
      const f = [[330, 260, 230, '#ff5f8a', 0], [1720, 230, 260, '#ffd45a', .55], [935, 165, 150, '#5ff0c8', 1.1], [1500, 360, 170, '#ff8a4a', 1.5]];
      f.forEach(([x, y, r, k, o], i) => firework(x, y, r, ((t + 2.4 - o) % 2.2) / 1.7, k, i + 3));
    });
    L(.14, () => {
      path('M-500,760 V640 C-300,600 -200,620 -80,560 C20,500 60,470 110,470 C190,480 200,590 300,610 C380,640 420,600 520,620 V760Z', '#4c5f9c');
      path('M1500,760 C1560,640 1600,600 1650,520 C1690,440 1760,430 1800,510 C1830,560 1850,560 1880,500 C1910,440 1960,450 2000,540 C2060,640 2200,640 2500,660 V760Z', '#4c5f9c');
    });
    L(.24, () => {
      // Corcovado
      path('M240,790 C360,700 460,660 540,560 C590,480 620,400 668,352 C684,340 704,340 718,354 C770,410 790,520 880,600 C1000,690 1130,680 1250,790Z', vgrad(340, 790, '#3c5796', '#24507a')); path('M700,346 C770,410 790,520 880,600 C1000,690 1130,680 1250,790 H840 C800,640 720,520 700,346Z', '#1b3a6a');
      glow(694, 290, 190, '#fff0c0', .75);
      at(694, 356, () => {
        path('M-17,0 C-15,-50 -17,-88 -20,-104 L-108,-112 L-112,-122 L-104,-126 L-22,-130 L-9,-138 H9 L22,-130 L104,-126 L112,-122 L108,-112 L20,-104 C17,-88 15,-50 17,0Z', '#fff8e4');
        path('M-62,-109 L-20,-104 L-16,-70 C-34,-84 -52,-92 -62,-109Z M62,-109 L20,-104 L16,-70 C34,-84 52,-92 62,-109Z', '#f0dcc0'); path('M4,-138 H9 L22,-130 L104,-126 L112,-122 L108,-112 L20,-104 C17,-88 15,-50 17,0 H5 C9,-50 8,-100 4,-138Z', '#dcb9a2');
        oval(0, -152, 12, 16, '#fff8e4'); path('M3,-168 C16,-166 15,-140 4,-137Z', '#dcb9a2'); rect(-24, 0, 48, 14, '#b98f92');
      }, 1.12);
      ridge(23, 770, 26, 2.6); fill('#174a64');
      const r = rng(8); for (let i = 0; i < 260; i++) { const x = r() * 2300 - 200, y = 772 + r() * 34; c.globalAlpha = .5 + .5 * sin(t * 2 + i); disc(x, y, 1.5 + r() * 2.4, ['#ffe39a', '#ffb45a', '#fff'][i % 3]); } c.globalAlpha = 1;
    });
    L(.42, () => {
      rect(-600, 806, 3200, 900, vgrad(806, 1080, '#ffb27a', [.1, '#c86d86'], [.4, '#2f5f98'], [1, '#07204c']));
      // floating tree and its reflection
      const X = 1180, B = 850, hh = 640, cs = ['#36e08a', '#ffe066', '#ff5470', '#58b8ff', '#ffffff'], ph = floor(t * 1.4);
      const tree = (dir, al) => {
        c.globalAlpha = al; poly([[X - 205, B], [X, B - dir * hh], [X + 205, B]], dir > 0 ? hgrad(X - 205, X + 205, '#0f6f5a', '#063c46') : 'rgba(20,150,110,.35)');
        for (let row = 0; row < 26; row++) {
          const k = row / 26, y = B - dir * (k * hh), w = 205 * (1 - k), n = Math.max(2, floor(w / 8.5));
          for (let i = 0; i <= n; i++) {
            const q = i / n * 2 - 1, a = q * 1.5 + t * .7 + k * 5, band = floor(((a / TAU * 5 + k * 5) % 5 + 5) % 5), wob = dir > 0 ? 0 : sin(y * .08 + t * 4) * 7;
            c.globalAlpha = al * (.55 + .45 * sin(t * 5 + i * 2 + row)); disc(X + q * w * .97 + wob, y, dir > 0 ? 3.6 : 3, cs[(band + ph) % 5]);
          }
        }
        c.globalAlpha = 1;
      };
      c.save(); c.beginPath(); c.rect(-600, B, 3200, 900); c.clip(); tree(-1, .5); c.restore();
      ripple(61, 170, 820, 1080, ['#ffd9a0', '#7fd8ff', '#ff9fb0', '#1a3f78', '#7ff0c0'], t, 2300, -190, .42);
      glow(X, B - 260, 620, '#4affb0', .32); glow(X, B - 120, 420, '#ffd45a', .3);
      path(`M${X - 270},${B - 6} H${X + 270} L${X + 236},${B + 24} H${X - 236}Z`, '#0b2a50'); for (let i = 0; i < 28; i++) bulb(X - 258 + i * 19, B - 4, 3.4, '#ffe39a', .5 + .5 * sin(t * 6 + i));
      tree(1, 1);
      for (let i = 0; i < 9; i++) { const y = B - 40 - i * 66, w = 205 * (1 - (40 + i * 66) / hh); c.beginPath(); c.ellipse(X, y, w, w * .12, 0, 0, PI); stroke('rgba(255,245,200,.75)', 3); }
      for (const [x, y, s, k] of [[790, 900, .9, '#ff5470'], [1560, 890, .8, '#ffe066'], [1640, 960, 1.2, '#36e08a']]) at(x + sin(t * .7 + x) * 10, y + sin(t * 2 + x) * 3, () => { path('M-70,0 C-40,22 40,22 74,-4 L66,18 Q0,34 -58,18Z', '#0a1f42'); path('M-70,0 C-40,18 40,18 74,-4 L70,6 C30,24 -40,24 -66,10Z', k); person(-16, 8, 62, '#fff0d8', { skin: '#7a4632', hat: '#d6303f' }); person(18, 8, 58, '#ff9a5a', { skin: '#5a3024', hair: '#1a0c14' }); glow(60, -14, 60, '#ffd070', .8); }, s);
    });
    L(1.1, () => { path('M900,1130 C1200,1010 1500,1060 1700,1000 C1900,950 2200,960 2700,900 V1800 H900Z', '#04203a'); const r = rng(33); for (let i = 0; i < 26; i++) { const x = 1290 + i * 30, a = -PI / 2 + (r() - .5) * 1.5, l = 90 + r() * 120, y = 1080 - (x - 1290) * .1; path(`M${x},${y} q${cos(a - .5) * l * .6},${sin(a - .5) * l * .6} ${cos(a) * l},${sin(a) * l} q${-cos(a + .4) * l * .5},${-sin(a + .4) * l * .5 + 20} ${-cos(a) * l + 14},${-sin(a) * l}`, i % 2 ? '#0a4550' : '#0f5c58'); }
      for (const [x, y, k] of [[1450, 1000, '#ff4f78'], [1600, 1010, '#ff8a3c'], [1750, 965, '#ff4f78']]) at(x, y, () => { for (let i = 0; i < 5; i++) oval(cos(i * TAU / 5) * 22, sin(i * TAU / 5) * 22, 23, 15, k, i * TAU / 5); disc(0, 0, 9, '#ffd24a'); }, 1, sin(t + x) * .1); });
    L(1.7, () => palm(1980, 1240, 1120, -.1, '#041a34', '#04263c', '#08384a', t));
  }

  function pinata(x, y, R, t, sway) {
    at(x, y, () => {
      line(`M0,-900 V${-R * .4}`, '#ffe9c0', 4); const ck = ['#ff2f7d', '#ffb51f', '#17b8a6', '#7a3fe0', '#ff6a2b', '#2f8fff', '#ff2f7d'];
      glow(0, 0, R * 2.6, '#ffb040', .45);
      for (let i = 0; i < 7; i++) at(0, 0, () => {
        const k = ck[i], w = R * .27; path(`M${-w},${-R * .42} L0,${-R * 1.5} L${w},${-R * .42}Z`, k); path(`M0,${-R * 1.5} L${w},${-R * .42} H${w * .2}Z`, 'rgba(60,0,60,.24)');
        for (let j = 1; j < 6; j++) { const q = j / 6, yy = lerp(-R * .42, -R * 1.5, q), ww = w * (1 - q); c.beginPath(); for (let z = 0; z <= 8; z++) c.lineTo(-ww + z / 8 * ww * 2, yy + (z % 2 ? 0 : R * .05)); stroke(j % 2 ? '#fff4d8' : '#ffd84a', R * .045); }
        for (let j = -2; j <= 2; j++) line(`M0,${-R * 1.5} Q${j * R * .06},${-R * 1.66} ${j * R * .1 + sin(t * 5 + j + i) * R * .03},${-R * 1.8}`, j % 2 ? '#fff4d8' : k, R * .025);
      }, 1, (i + .0) * TAU / 7);
      disc(0, 0, R * .56, '#ff2f7d'); for (let j = 5; j >= 1; j--) { c.beginPath(); for (let z = 0; z <= 40; z++) { const a = z / 40 * TAU, r = R * (.56 * j / 5) * (z % 2 ? 1 : .9); c.lineTo(cos(a) * r, sin(a) * r); } c.closePath(); fill(['#ffd84a', '#17b8a6', '#fff4d8', '#ff6a2b', '#ff2f7d'][j - 1]); }
    }, 1, sway);
  }

  function oaxaca(t, L) {
    L(.05, () => { sky('#2a0a52', '#7a1470', [.45, '#e5306f'], [.66, '#ff7a3f'], [.8, '#ffc04a'], [1, '#ffd978']); stars(62, 120, t, 430); });
    L(.14, () => { ridge(31, 700, 70, 1.3); fill('#a8286a'); ridge(35, 748, 30, 2.2); fill('#861f62'); });
    L(.34, () => at(1180, 850, () => {
      // Santo Domingo: two capped towers
      const a = '#f3b070', b = '#c9684f', d = '#8f3350';
      rect(-210, -390, 420, 400, hgrad(-210, 210, '#ffc684', b)); path('M-210,-390 Q-120,-396 -100,-440 Q0,-500 100,-440 Q120,-396 210,-390Z', '#f0a266');
      for (const f of [-1, 1]) { const x = f < 0 ? -350 : 210; rect(x, -500, 140, 510, f < 0 ? a : b); rect(x + 100, -500, 40, 510, 'rgba(100,20,60,.3)'); for (const y of [-500, -350, -190]) rect(x - 9, y, 158, 14, '#ffdba0'); path(`M${x + 2},-500 C${x + 4},-600 ${x + 136},-600 ${x + 138},-500Z`, f < 0 ? '#2f9a92' : '#1c6f78'); for (let i = 1; i < 4; i++) line(`M${x + 70},-576 Q${x + 35 * i},-560 ${x + 35 * i},-502`, 'rgba(255,240,200,.5)', 4); rect(x + 60, -612, 20, 40, '#ffdba0'); rect(x + 67, -660, 6, 50, '#fff0c0'); rect(x + 55, -646, 30, 6, '#fff0c0'); path(`M${x + 40},-370 V-440 a30,30 0 0 1 60,0 V-370Z`, '#5a1a48'); path(`M${x + 58},-392 Q${x + 60},-440 ${x + 70},-442 Q${x + 80},-440 ${x + 82},-392Z`, '#ffc64a'); path(`M${x + 44},-212 V-270 a26,26 0 0 1 52,0 V-212Z`, '#ffcf6a'); glow(x + 70, -240, 90, '#ffb040', .5); }
      for (const x of [-190, -100, 80, 170]) { rect(x, -380, 20, 390, '#ffdba0'); rect(x + 13, -380, 7, 390, '#d98a5a'); } for (const y of [-388, -210]) rect(-218, y, 436, 14, '#ffe6b4');
      for (const x of [-140, 125]) for (const y of [-330, -150]) { path(`M${x - 18},${y + 80} V${y + 18} a18,18 0 0 1 36,0 V${y + 80}Z`, d); person(x, y + 80, 58, '#ffe6b4', { robe: 1, skin: '#ffdba0' }); }
      path('M-60,10 V-100 a60,60 0 0 1 120,0 V10Z', '#7a2440'); path('M-48,10 V-96 a48,48 0 0 1 96,0 V10Z', '#ffd06a'); glow(0, -50, 260, '#ffa53a', .8); path('M-34,-240 V-310 a34,34 0 0 1 68,0 V-240Z', '#ffd06a'); glow(0, -280, 130, '#ffa53a', .6);
      for (const f of [-1, 1]) { garland(f * 350, -500, f * 210, -390, 20, 9, ['#ffe39a'], t, 4); garland(f * 210, -390, 0, -462, 6, 12, ['#ffe39a'], t, 4); }
    }, 1.08));
    L(.56, () => {
      path('M-600,846 H2700 V1700 H-600Z', vgrad(846, 1080, '#ff9a50', [.25, '#c23a5e'], [1, '#4a0f4a'])); for (let i = 0; i < 9; i++) line(`M-600,${860 + i * i * 3.4} H2700`, 'rgba(70,10,60,.18)', 3); for (let i = -14; i < 16; i++) line(`M${1180 + i * 60},848 L${1180 + i * 330},1180`, 'rgba(70,10,60,.16)', 3);
      // colourful low houses
      for (const [x, w, h, k, s] of [[-260, 230, 200, '#17a89a', '#0f7a7a'], [-30, 220, 240, '#ffb52e', '#d47a2a'], [190, 230, 190, '#ff5a86', '#c43670'], [420, 230, 220, '#4f7be8', '#3a4fb0'], [1680, 230, 210, '#ffb52e', '#d47a2a'], [1910, 240, 240, '#17a89a', '#0f7a7a']]) { rect(x, 850 - h, w, h, k); rect(x + w * .8, 850 - h, w * .2, h, s); rect(x - 4, 844 - h, w + 8, 14, '#fff0d0'); path(`M${x + 34},850 V${850 - h * .55} h52 V850Z`, '#7a2440'); rect(x + w * .55, 850 - h * .66, 54, 62, '#ffe08a'); line(`M${x + w * .55 + 18},${850 - h * .66} v62 M${x + w * .55 + 36},${850 - h * .66} v62`, '#7a2440', 3); glow(x + w * .55 + 27, 850 - h * .5, 90, '#ffb040', .5); }
      // posada procession
      const cs = ['#fff0dc', '#17a89a', '#ff4f88', '#ffb52e', '#6a3fd0', '#fff0dc', '#ff6a2b'];
      for (let i = 0; i < 15; i++) { const x = 720 + i * 66, y = 930 + (i % 3) * 14; person(x + sin(t + i) * 4, y - abs(sin(t * 3 + i)) * 4, 118 + (i % 4) * 9, cs[i % 7], { robe: i % 2, skin: ['#9a5a3c', '#7a4230', '#b87450'][i % 3], hair: '#2a0c1c', leg: '#3a1038', candle: i % 2 ? t + i : 0 }); }
    });
    L(.8, () => {
      // papel picado
      const cs = ['#ff2f7d', '#ffc01f', '#17c2ae', '#7a4fe8', '#ff6a2b', '#fff4dc'];
      const row = (x0, y0, x1, y1, sag, n, s, o) => {
        const q = k => [lerp(x0, x1, k), lerp(y0, y1, k) + sag * 4 * k * (1 - k)]; c.beginPath(); for (let k = 0; k <= 1.001; k += .04) c.lineTo(...q(k)); stroke('#fff0d0', 2.5);
        for (let i = 0; i < n; i++) { const [x, y] = q((i + .5) / n), [xx, yy] = q((i + .6) / n); at(x, y, () => {
          c.transform(1, 0, sin(t * 2.4 + i * .8 + o) * .16, 1, 0, 0); c.beginPath(); c.moveTo(-48, 0); c.lineTo(48, 0); c.lineTo(48, 76); for (let z = 0; z < 6; z++) c.quadraticCurveTo(48 - z * 16 - 8, 98, 48 - z * 16 - 16, 76); c.closePath();
          for (const [a, b, r] of [[-30, 18, 6], [30, 18, 6], [-32, 62, 6], [32, 62, 6], [-14, 72, 4], [14, 72, 4]]) { c.moveTo(a + r, b); c.arc(a, b, r, 0, TAU); }
          for (let p = 0; p < 8; p++) { const g = p * PI / 4; c.moveTo(cos(g) * 9, 40 + sin(g) * 9); c.lineTo(cos(g + .3) * 17, 40 + sin(g + .3) * 17); c.lineTo(cos(g) * 26, 40 + sin(g) * 26); c.lineTo(cos(g - .3) * 17, 40 + sin(g - .3) * 17); c.closePath(); }
          c.fillStyle = cs[(i + o) % 6]; c.fill('evenodd');
        }, s, Math.atan2(yy - y, xx - x)); }
      };
      row(-300, 60, 2300, 40, 60, 24, .82, 0); row(-300, 190, 1190, 60, 90, 13, 1, 2); row(1190, 60, 2300, 230, 90, 10, 1, 4);
    });
    L(1, () => pinata(820, 440, 132, t, sin(t * 1.8) * .1));
    L(1.25, () => {
      for (let i = 0; i < 9; i++) { const x = 900 + i * 118, y = 1052 - abs(i - 4) * 5; path(`M${x - 28},${y} L${x - 32},${y - 66} l8,-6 l8,6 l8,-6 l8,6 l8,-6 l8,6 l8,-6 l8,6 L${x + 28},${y}Z`, vgrad(y - 70, y, '#ffb04a', '#fff0a0')); starPath(x, y - 34, 13, 6, 5); fill('#e8702a'); glow(x, y - 24, 130, '#ff9a2a', .6 + .15 * sin(t * 9 + i * 3)); }
      for (const [x, y, s, r] of [[1620, 1060, 1.5, .2], [1790, 990, 1.9, .5], [1930, 1090, 1.6, 0], [1720, 1130, 1.3, .9], [1500, 1130, 1.1, .4]]) at(x, y, () => {
        for (let i = 0; i < 6; i++) at(0, 0, () => path('M0,0 C30,-26 74,-24 104,0 C74,24 30,26 0,0Z', i % 2 ? '#0f5c4a' : '#17785a'), 1, i * TAU / 6 + .3);
        for (let i = 0; i < 8; i++) at(0, 0, () => { path('M0,0 C22,-26 58,-26 88,0 C58,26 22,26 0,0Z', '#e3203f'); path('M0,0 C22,26 58,26 88,0Z', '#b3143a'); }, 1, i * TAU / 8);
        for (let i = 0; i < 6; i++) at(0, 0, () => { path('M0,0 C14,-18 36,-18 54,0 C36,18 14,18 0,0Z', '#ff4a5a'); path('M0,0 C14,18 36,18 54,0Z', '#d62345'); }, 1, i * TAU / 6 + .3);
        for (let i = 0; i < 6; i++) disc(cos(i) * 8, sin(i) * 8, 5, '#ffd84a');
      }, s, r + sin(t + x) * .03);
    });
  }

  const scenes = [
    { id: 'sydney', place: 'Sydney', country: 'Australia', greet: 'Merry Christmas', lang: 'en', star: [1700, 330, 1], ink: '#0a4a5c', focus: [1010, 700, 1.25], draw: sydney },
    { id: 'tokyo', place: 'Tokyo', country: 'Japan', greet: 'メリークリスマス', lang: 'ja', star: [1230, 92, .28], ink: '#1a0d48', focus: [1230, 560, 1.25], draw: tokyo },
    { id: 'manila', place: 'Manila', country: 'Philippines', greet: 'Maligayang Pasko', lang: 'fil', star: [1010, 330, .85], ink: '#2a0a42', focus: [1010, 430, 1.4], draw: manila },
    { id: 'lalibela', place: 'Lalibela', country: 'Ethiopia', greet: 'መልካም ገና', lang: 'am', star: [1130, 170, .1], ink: '#4a1226', focus: [1130, 640, 1.25], draw: lalibela },
    { id: 'rovaniemi', place: 'Rovaniemi', country: 'Finland', greet: 'Hyvää joulua', lang: 'fi', star: [1250, 190, .12], ink: '#0a3054', focus: [1220, 700, 1.3], draw: lapland },
    { id: 'strasbourg', place: 'Strasbourg', country: 'France', greet: 'Joyeux Noël', lang: 'fr', star: [1160, 208, .6], ink: '#35104a', focus: [1160, 620, 1.2], draw: strasbourg },
    { id: 'rio', place: 'Rio de Janeiro', country: 'Brazil', greet: 'Feliz Natal', lang: 'pt', star: [1180, 200, .42], ink: '#06234e', focus: [1130, 560, 1.15], draw: rio },
    { id: 'oaxaca', place: 'Oaxaca', country: 'Mexico', greet: 'Feliz Navidad', lang: 'es', star: [820, 440, 1], ink: '#520f4c', focus: [1000, 580, 1.2], draw: oaxaca },
  ];

  // ---------- camera ----------
  const place = (cam, d, enter = 1) => { const k = 1 + .035 * (cam + 1) * (.4 + d), rise = (1 - back(enter * 1.5 - d * .28)) * d * 190; return { k, dx: -cam * d * 80, dy: rise }; };
  const project = (p, cam, enter) => { const m = place(cam, p[2], enter); return [W / 2 + (p[0] - W / 2 + m.dx) * m.k, H / 2 + (p[1] - H / 2 + m.dy) * m.k]; };

  function paper(g) {
    const tile = once('paper', () => { const s = canvas(256, 256), q = s.getContext('2d'), d = q.createImageData(256, 256), r = rng(3); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() - .5) * 90; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 34; } q.putImageData(d, 0, 0); return s; });
    g.save(); g.globalCompositeOperation = 'overlay'; g.fillStyle = g.createPattern(tile, 'repeat'); g.fillRect(0, 0, W, H); g.restore();
  }
  function bloom(g, amt = .3) {
    const [a, b, d] = once('bloom', () => [canvas(480, 270), canvas(240, 135), canvas(120, 68)]);
    let src = g.canvas; for (const k of [a, b, d]) { const q = k.getContext('2d'); q.globalCompositeOperation = 'copy'; q.imageSmoothingQuality = 'high'; q.filter = 'none'; q.drawImage(src, 0, 0, k.width, k.height); if (k !== a) { q.globalCompositeOperation = 'source-over'; q.filter = 'blur(2.5px)'; q.drawImage(src, 0, 0, k.width, k.height); } src = k; }
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'screen'; g.imageSmoothingQuality = 'high'; g.globalAlpha = amt; g.drawImage(d, 0, 0, g.canvas.width, g.canvas.height); g.globalAlpha = amt * .5; g.drawImage(b, 0, 0, g.canvas.width, g.canvas.height); g.restore();
  }
  const vignette = (a = .4) => { const g = c.createRadialGradient(W / 2, H * .46, H * .45, W / 2, H / 2, W * .66); g.addColorStop(0, 'rgba(10,0,30,0)'); g.addColorStop(1, `rgba(10,0,30,${a})`); rect(0, 0, W, H, g); };

  // The travelling star.
  function star(x, y, r, t, a = 1) {
    c.save(); c.globalAlpha = a; glow(x, y, r * 7, '#ffcf5a', .8); glow(x, y, r * 3, '#fff3c0', 1);
    starPath(x, y, r * 2.1, r * .16, 4, t * .25); fill('#fff0b0'); starPath(x, y, r * 1.35, r * .2, 4, PI / 4 + t * .25); fill('#ffd766'); starPath(x, y, r, r * .44, 5, -PI / 2 + sin(t * 1.5) * .12); fill('#fffbe6'); c.restore();
  }

  // Draw one scene in 1920x1080 space onto ctx (caller sets any outer scale).
  function drawScene(i, ctx, t, cam = 0, o = {}) {
    const keep = c; c = ctx; const s = scenes[i], e = o.enter ?? 1;
    s.draw(t, (d, fn) => { const m = place(cam, d, e); c.save(); c.translate(W / 2, H / 2); c.scale(m.k, m.k); c.translate(-W / 2 + m.dx, -H / 2 + m.dy); fn(); c.restore(); });
    c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    if (o.star !== false) { const p = project(s.star, cam, e); star(p[0], p[1], 26 + 3 * sin(t * 5), t); }
    if (o.finish !== false) { vignette(); bloom(c); paper(c); }
    c = keep;
  }

  const FONT = '"Yeseva One","XJP","XETH",Georgia,serif', SANS = '"Josefin Sans","Avenir Next",sans-serif';
  function caption(i, k, kOut) {
    const s = scenes[i], a = out(k * 2.2) * (1 - kOut); if (a <= 0) return;
    c.save(); c.globalAlpha = a; const g = c.createRadialGradient(120, H, 0, 120, H, 1050); g.addColorStop(0, rgba(s.ink, .95)); g.addColorStop(.45, rgba(s.ink, .7)); g.addColorStop(1, rgba(s.ink, 0)); rect(0, 0, W, H, g);
    c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.font = `${s.lang == 'en' || /[ -~]/.test(s.greet[0]) ? 116 : 104}px ${FONT}`;
    const letters = [...s.greet], full = c.measureText(s.greet).width; let x = 96; c.save(); if (full > 1000) c.scale(1000 / full, 1000 / full); const f = full > 1000 ? 1000 / full : 1;
    letters.forEach((ch, j) => { const q = out(k * 3.2 - j * .06), w = c.measureText(letters.slice(0, j + 1).join('')).width; c.globalAlpha = a * q; c.fillStyle = '#fffaf0'; c.fillText(ch, 96 / f + w - c.measureText(ch).width, (930 + (1 - q) * 46) / f); });
    c.restore(); c.globalAlpha = a * out(k * 3 - .5); c.font = `600 42px ${SANS}`; c.fillStyle = '#ffdf8c'; c.fillText(`${s.place}, ${s.country}`, 100, 1002); c.restore();
  }

  // ---------- title ----------
  function drawTitle(t, dur) {
    sky('#050824', '#101a52', [.55, '#2b2f7e'], [.75, '#7a4a94'], [1, '#ff9c78']); stars(100, 330, t, 900);
    const k = out(t / dur), R = 2300, cy = 1090 + R - 330 * (.55 + .45 * k);
    glow(960, cy - R + 10, 1100, '#ffb070', .5);
    c.save(); c.beginPath(); c.arc(960, cy, R, 0, TAU); c.shadowColor = '#7fd0ff'; c.shadowBlur = 70; fill('#1b3f8a'); c.shadowBlur = 0; c.clip();
    rect(0, 0, W, H, vgrad(cy - R, H, '#3f8fd0', [.12, '#1d4a94'], [1, '#0a1748']));
    c.translate(960, cy); c.rotate(-.05 + t * .035);
    const r = rng(303);
    for (let j = 0; j < 7; j++) { const a = -PI / 2 - .5 + j * .165 + r() * .03; for (let b = 0; b < 7; b++) { const aa = a + (r() - .5) * .1, d = R - 30 - r() * 240; oval(cos(aa) * d, sin(aa) * d, 60 + r() * 90, 26 + r() * 40, '#12376f', aa + PI / 2); } for (let b = 0; b < 46; b++) { const aa = a + (r() + r() - 1) * .07, d = R - 24 - r() * 260, x = cos(aa) * d, y = sin(aa) * d; glow(x, y, 8 + r() * 20, '#ffc860', .5 + .5 * sin(t * 4 + b)); disc(x, y, 1.6 + r(), '#fff0c0'); } }
    c.restore();
    const a = out(t * 2.6); c.save(); c.textAlign = 'center'; c.globalAlpha = a; c.fillStyle = '#fffaf0';
    c.font = `${lerp(136, 148, k)}px ${FONT}`; c.fillText('Christmas', 960, 400 + (1 - a) * 30); c.font = `${lerp(84, 90, k)}px ${FONT}`; c.fillText('around the world', 960, 512 + (1 - a) * 40); c.restore();
  }

  // ---------- finale tree ----------
  // Local box 1000 wide x 1080 high; the star sits at (500, 92).
  const HANG = [[500, 292, 74], [372, 452, 84], [622, 440, 84], [262, 660, 96], [500, 628, 96], [734, 652, 96], [368, 852, 104], [636, 850, 104]];
  const bough = () => once('tree', () => {
    const s = canvas(1000, 1080), keep = c; c = s.getContext('2d'); const r = rng(808);
    path('M470,960 H530 L540,1060 H460Z', '#3a1a24');
    const greens = ['#062c30', '#0a3f3c', '#0f5548', '#187056', '#2b8f66'];
    c.lineCap = 'round';
    for (let pass = 0; pass < 5; pass++) for (let y = 120; y < 985; y += 11) {
      const k = (y - 110) / 875, tier = (k * 7) % 1, w = (24 + 400 * k ** .95) * (.8 + .2 * tier);
      for (let i = 0; i < 6 + k * 34; i++) {
        const q = r() * 2 - 1, x = 500 + q * w * (1 - pass * .05), yy = y + q * q * 26 + r() * 12, a = PI / 2 - q * 1.05 + (r() - .5) * .5, l = 16 + r() * 26 + k * 14;
        c.beginPath(); c.moveTo(x, yy); c.quadraticCurveTo(x + cos(a) * l * .6, yy + sin(a) * l * .45, x + cos(a) * l, yy + sin(a) * l * .7); stroke(greens[Math.min(4, Math.max(0, pass + (q < -.2 && r() < .5 ? 1 : 0) - (q > .4 ? 1 : 0)))], 5.5 - pass * .85);
      }
    }
    c = keep; return s;
  });
  function bauble(i, x, y, r, t, tex, k) {
    if (k <= 0) return; const s = back(k), sw = sin(t * 1.5 + i) * .05;
    at(x, y - r, () => {
      glow(0, r, r * 2, '#ffcf70', .32); c.save(); c.beginPath(); c.arc(0, r, r, 0, TAU); c.clip();
      const [fx, fy, z] = scenes[i].focus, h = r * 2 * z * 1.06, w = h * 16 / 9; c.drawImage(tex, clamp(-fx / W * w, r - w, -r), r + clamp(-fy / H * h, r - h, -r), w, h);
      let g = c.createRadialGradient(-r * .25, r * .7, r * .3, 0, r, r); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.72, 'rgba(20,0,40,.08)'); g.addColorStop(1, 'rgba(20,0,40,.62)'); c.fillStyle = g; c.fillRect(-r, 0, r * 2, r * 2); c.restore();
      c.beginPath(); c.arc(0, r, r - 2, 0, TAU); stroke('#ffd98a', 4); c.lineCap = 'round'; c.beginPath(); c.arc(0, r, r * .84, PI * 1.08, PI * 1.38); stroke('rgba(255,255,255,.85)', r * .07); c.beginPath(); c.arc(0, r, r * .84, PI * 1.45, PI * 1.49); c.stroke();
      rect(-r * .15, -r * .12, r * .3, r * .17, '#e8b04a'); rect(r * .02, -r * .12, r * .13, r * .17, '#a86a2a'); c.beginPath(); c.arc(0, -r * .17, r * .08, 0, TAU); stroke('#ffd98a', 3);
    }, s, sw);
  }
  function drawTree(t, tex, k = 1, withStar = true) {
    // k: 0..1 build-up
    glow(500, 560, 760, '#ffb050', .3); oval(500, 1056, 330, 22, 'rgba(0,0,20,.4)'); c.drawImage(bough(), 0, 0);
    const cs = ['#ffe39a', '#ff6a5a', '#fff', '#ffc24a', '#7fe8d0'];
    for (let row = 0; row < 8; row++) { const y = 190 + row * 104, w = 40 + 385 * ((y - 110) / 875) ** .95; for (let j = 0; j <= 8 + row * 4; j++) { const q = j / (8 + row * 4) * 2 - 1, on = clamp(k * 3 - row * .16 - (q + 1) * .1); bulb(500 + q * w * .97, y + 34 * (1 - q * q) + q * 18, 4.2, cs[(j + row) % 5], on * (.55 + .45 * sin(t * 4 + j * 1.7 + row))); } }
    HANG.forEach(([x, y, r], i) => bauble(i, x, y, r, t, tex(i), clamp(k * 3 - .25 - i * .17)));
    if (withStar) star(500, 92, 34 + 3 * sin(t * 5), t);
  }
  const small = Array(8);
  const texture = (i, t, live = true, w = 640) => { const s = small[i] ||= canvas(w, w * 9 / 16); if (live || !s.done) { const q = s.getContext('2d'); q.setTransform(w / W, 0, 0, w / W, 0, 0); drawScene(i, q, t, 0, { finish: false }); s.done = 1; } return s; };

  function backdrop(t) { sky('#0b0f3c', '#2a1a5e', [.6, '#7a2a6a'], [.85, '#d8566a'], [1, '#ff9a6a']); stars(500, 220, t, 760); bokeh(77, 26, t, ['#ffb050', '#ff6a8a', '#7fd0ff'], 300, 1080, .13); }
  function drawFinale(t) {
    backdrop(t); path('M-100,1010 C400,960 1000,1010 1400,985 C1700,970 1900,1000 2100,980 V1200 H-100Z', vgrad(970, 1080, '#fff0ea', '#d99ab8'));
    c.save(); c.translate(850, 0); drawTree(t + 9, i => texture(i, t + 1), clamp(t / 1.5), false); c.restore();
    snow(401, 160, t + 5, 1.2, .8);
    c.save(); c.textAlign = 'left'; [['Merry', 460, 0], ['Christmas,', 610, .12], ['everywhere', 760, .24]].forEach(([s, y, d]) => { const q = out((t - .35 - d) * 2.4); c.globalAlpha = q; c.font = `142px ${FONT}`; c.fillStyle = '#fffaf0'; c.fillText(s, 120, y + (1 - q) * 50); }); c.restore();
  }

  // ---------- the 15 second film: 11 bars of a waltz ----------
  const DUR = 15, BAR = DUR / 11, FIN = BAR * 9;
  const starAt = (i, cam, t) => i < 0 ? [960, lerp(720, 640, out(t / BAR)), 26] : i > 7 ? [1350, 92, 34] : [...project(scenes[i].star, cam, 1), 26];
  function drawFilm(ctx, T, layer) {
    // layer: a second canvas of the same size, used while two scenes overlap
    const PRE = .3, POST = .34; // the star leaves early and the next scene opens as it lands
    const seg = clamp(floor(T / BAR), 0, 9), idx = seg === 0 ? -1 : Math.min(8, seg - 1), start = idx < 0 ? 0 : (idx + 1) * BAR, local = T - start;
    const len = idx === 8 ? BAR * 2 : BAR, camAt = l => clamp(-1 + 2 * (l + PRE) / (BAR + PRE + POST), -1, 1);
    const paint = (g, i, l) => { c = g; if (i < 0) drawTitle(T, BAR); else if (i > 7) drawFinale(l + PRE); else drawScene(i, g, l + 1.2, camAt(l), { star: false, finish: false, enter: (l + PRE) / .8 }); c = g; };
    const cap = (i, l) => { if (i >= 0 && i < 8) caption(i, clamp((l - .19) / .8), clamp((l - BAR + .2) / .2)); };
    c = ctx; let sp;
    const opening = idx < 8 && local > len - PRE, closing = idx >= 0 && local < POST;
    const pose = i => starAt(i, camAt(T - (i + 1) * BAR), T);
    if (opening || closing) {
      const a = opening ? idx : idx - 1, b = a + 1, tb = (b + 1) * BAR, k = (T - tb + PRE) / (PRE + POST);
      paint(ctx, a, T - (a + 1) * BAR); cap(a, T - (a + 1) * BAR);
      const A = pose(a), B = pose(b), f = ease(k * 1.7), arc = sin(f * PI); sp = [lerp(A[0], B[0], f) , lerp(A[1], B[1], f) - arc * 130, lerp(A[2], B[2], f) + arc * 14];
      const rr = 2500 * clamp((k - .22) / .78) ** 2.1;
      const g2 = layer.getContext('2d'); g2.setTransform(ctx.getTransform()); paint(g2, b, T - tb); c = ctx;
      c.save(); starPath(sp[0], sp[1], rr * 1.5, rr * .72, 5, -PI / 2 + k * .9); c.save(); c.clip(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(layer, 0, 0); c.restore();
      if (rr > 4) { c.lineJoin = 'round'; c.globalCompositeOperation = 'lighter'; stroke('rgba(255,190,80,.35)', 46); stroke('rgba(255,225,140,.6)', 18); stroke('#fffbe0', 6); } c.restore();
      cap(b, T - tb);
      const r = rng(b * 31); // stardust shed along the arc
      for (let j = 0; j < 90; j++) { const u = r() * .95, ang = r() * TAU, sp0 = r() * 90, age = k * 1.7 - u; if (age < 0) continue; const q = ease(u), x = lerp(A[0], B[0], q) + cos(ang) * sp0 * age * 1.6, y = lerp(A[1], B[1], q) - sin(q * PI) * 130 + sin(ang) * sp0 * age * 1.6 + age * age * 90, al = clamp(1 - age * .85) * clamp(1.6 - k * 1.3); glow(x, y, 9 + r() * 20, j % 3 ? '#ffd25a' : '#ffffff', al); }
    } else { paint(ctx, idx, local); cap(idx, local); const p = pose(idx); sp = p; }
    c = ctx; star(sp[0], sp[1], sp[2] + 3 * sin(T * 5), T, idx < 0 ? out(T * 2) : 1);
    if (idx === 8) { const k = local / .7; if (k < 1) { c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = (1 - k) * .7; c.beginPath(); c.arc(sp[0], sp[1], 60 + 900 * out(k), 0, TAU); stroke('#ffe39a', 14 * (1 - k)); c.restore(); } }
    vignette(.34); bloom(c); paper(c);
    if (T < .25) rect(0, 0, W, H, `rgba(5,6,28,${1 - T / .25})`);
  }

  return { W, H, DUR, BAR, scenes, HANG, drawScene, drawFilm, texture,
    drawHero(ctx, t, live) { c = ctx; c.globalAlpha = 1; drawTree(t, i => texture(i, t, live === i), 1); } };
})();
if (typeof window !== 'undefined') window.XMAS = XMAS;
