// One unbroken line that draws six things we know, laid out along a question mark.
// Shared by film.html (canvas) and index.html (SVG). y points down.
const LINE = (() => {
  const S = 92; // figure radius in world units
  const on = a => [300 * Math.cos(a * Math.PI / 180), 300 * Math.sin(a * Math.PI / 180)];
  const spots = [on(188), on(239), on(290), on(341), on(392), [92, 402]];

  // Catmull-Rom through points, for hand-drawn curves
  const smooth = (p, n = 14) => {
    const o = [];
    for (let i = 0; i < p.length - 1; i++) {
      const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], d = p[i + 2] || c;
      for (let j = 0; j < n; j++) {
        const t = j / n, f = k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t);
        o.push([f(0), f(1)]);
      }
    }
    return o.concat([p[p.length - 1]]);
  };
  const range = (n, f) => Array.from({ length: n + 1 }, (_, i) => f(i / n, i));

  // 1. Squares on a 3-4-5 triangle. Every corner has an even number of edges, so one stroke covers it.
  const triangle = () => {
    const A = [0, -3], B = [4, 0], C = [0, 0], T = [3, -7];
    return { p: [T, A, [-3, -3], [-3, 0], C, [0, 4], [4, 4], B, A, C, B, [7, -4], T].map(([x, y]) => [(x - 2) / 5.7, (y + 1.5) / 5.7]) };
  };
  // 2. Kepler ellipses sharing a focus and a closest point: what a burn at periapsis does.
  const orbits = () => {
    const q = .385, fx = -.53, p = [];
    const at = (e, th) => { const r = q * (1 + e) / (1 + e * Math.cos(th)); return [fx - r * Math.cos(th), -r * Math.sin(th)]; };
    for (const e of [0, .3, .47, .59]) p.push(...range(90, u => at(e, u * 2 * Math.PI)));
    p.push(...range(45, u => at(.59, u * Math.PI)));
    return { p, dots: [[fx, 0, 1.9]] };
  };
  // 3. Seven rings of a graphite sheet.
  const lattice = () => {
    const a = .37, v = (k, r) => [r * Math.cos(Math.PI + k * Math.PI / 3), r * Math.sin(Math.PI + k * Math.PI / 3)];
    const I = k => v(k, a), O = k => v(k, 2 * a), rim = [];
    for (let k = 0; k < 6; k++) { // rim between spoke k and k+1 has two outer corners
      const m = Math.PI + (k + .5) * Math.PI / 3, c = [Math.sqrt(3) * a * Math.cos(m), Math.sqrt(3) * a * Math.sin(m)];
      const w = i => { const g = Math.PI + (k + i) * Math.PI / 3; return [c[0] + a * Math.cos(g), c[1] + a * Math.sin(g)]; };
      rim.push(O(k), w(0), w(1));
    }
    const p = [...rim, O(0), I(0)];
    for (let k = 1; k < 6; k++) { p.push(I(k)); if (k !== 3) p.push(O(k), I(k)); }
    p.push(I(0), I(1), I(2), I(3), O(3));
    return { p, dots: [...rim, ...range(5, (_, k) => I(k))].map(([x, y]) => [x, y, 1.15]) };
  };
  // 4. Double helix: down one strand, up the other, then across the rungs.
  const helix = () => {
    const turn = 3 * Math.PI, tilt = .3;
    const at = (s, u) => { const x = s * .36 * Math.cos(u * turn), y = 2.04 * u - 1.02; return [x * Math.cos(tilt) - y * Math.sin(tilt), x * Math.sin(tilt) + y * Math.cos(tilt)]; };
    const p = [...range(100, u => at(1, u)), ...range(100, u => at(-1, 1 - u))];
    const N = 18; let s = -1;
    for (let i = 0; i < N; i++) { s = -s; p.push(...range(6, u => at(s, (i + u) / N))); }
    p.push(at(-s, 1));
    return { p };
  };
  // 5. An open book, writing first.
  const book = () => {
    const pg = (s, u, y) => [s * u, y - .16 * Math.sin(Math.PI * Math.pow(u, .75)) + .06 * u];
    const row = (s, y, a, b) => range(260, t => { const u = a + (b - a) * t, q = pg(s, u, y), w = Math.min(1, 8 * t, 8 * (1 - t)), g = t * 18 * Math.PI, h = .036 * w * (1 + .45 * Math.sin(t * 23 + y * 9)); return [q[0] + s * Math.sign(b - a) * .03 * w * Math.cos(g), q[1] + h * Math.sin(g)]; });
    const ys = [-.3, -.09, .12, .33], p = [[0, -.5]];
    ys.forEach((y, i) => p.push(...(i % 2 ? row(-1, y, .86, .14) : row(-1, y, .14, .86))));
    [...ys].reverse().forEach((y, i) => p.push(...(i % 2 ? row(1, y, .86, .14) : row(1, y, .14, .86))));
    p.push([0, -.5], ...range(30, u => pg(-1, u, -.5)), ...range(30, u => pg(-1, 1 - u, .58)), [0, -.5],
      ...range(30, u => pg(1, u, -.5)), ...range(30, u => pg(1, 1 - u, .58)));
    return { p };
  };
  // 6. Two people, face to face.
  const faces = () => {
    const f = [[.3, 1.16], [.12, .92], [.16, .7], [.36, .63], [.46, .55], [.465, .45], [.43, .36], [.475, .28], [.45, .21], [.495, .14], [.47, .06], [.55, .045], [.62, -.02], [.56, -.12], [.475, -.28], [.5, -.38], [.485, -.58], [.33, -.84], [0, -.99], [-.38, -.93], [-.65, -.66], [-.7, -.3], [-.57, .06], [-.45, .34], [-.46, .66], [-.54, .92]];
    const k = .66, L = f.map(([x, y]) => [(x - .8) * k, y * k]), R = f.map(([x, y]) => [(.8 - x) * k, y * k]).reverse();
    return { p: smooth([...R, [0, .84], ...L, [-.42, .84]], 12) };
  };

  const figs = [triangle, orbits, lattice, helix, book, faces].map((f, i) => {
    const { p, dots = [] } = f(), [cx, cy] = spots[i], w = ([x, y, r]) => [cx + x * S, cy + y * S, r];
    return { c: spots[i], p: p.map(w), dots: dots.map(w) };
  });

  // Join figures with Hermite curves that leave and arrive along the direction of the line.
  const join = (a, da, b, db, n = 40) => range(n, t => [0, 1].map(k => (2 * t ** 3 - 3 * t * t + 1) * a[k] + (t ** 3 - 2 * t * t + t) * da[k] + (3 * t * t - 2 * t ** 3) * b[k] + (t ** 3 - t * t) * db[k]));
  // [leave, arrive] handles for each gap, world units
  const handles = [[[30, -70], [110, 40]], [[0, -70], [90, 40]], [[60, 0], [70, 60]], [[60, 60], [-90, 60]], [[0, 150], [-130, -150]]];
  const tail = [0, 640], dot = [0, 748];

  const pts = [], marks = []; // marks: arc length where each figure starts and ends
  let len = 0; const cum = [];
  const add = q => { const l = pts[pts.length - 1]; if (l) { const d = Math.hypot(q[0] - l[0], q[1] - l[1]); if (d < 1e-6) return; len += d; } pts.push([q[0], q[1]]); cum.push(len); };
  figs.forEach((f, i) => {
    if (i) { const a = figs[i - 1].p; join(a[a.length - 1], handles[i - 1][0], f.p[0], handles[i - 1][1]).forEach(add); }
    f.p.forEach((q, j) => { add(q); if (!j) f.s0 = len; });
    f.s1 = len;
    // a bead appears when the pen first reaches it
    f.dots = f.dots.map(d => { let s = f.s0; for (let j = 0; j < pts.length; j++) if (cum[j] >= f.s0 && Math.hypot(pts[j][0] - d[0], pts[j][1] - d[1]) < 1) { s = cum[j]; break; } return [...d, s]; });
  });
  const e = figs[5].p[figs[5].p.length - 1];
  join(e, [110, 40], tail, [0, 260], 60).forEach(add);
  const path = (s0 = 0, s1 = len) => pts.filter((_, i) => cum[i] >= s0 - 1e-6 && cum[i] <= s1 + 1e-6).map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join('');
  return { pts, cum, len, figs, dot, S, path };
})();
