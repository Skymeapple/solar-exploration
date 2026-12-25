/* The long walk: a cave wall, seven million years, one walker.
 *
 * createScene(canvas).render(t, w, h) draws the frame at t seconds (0 to 15).
 * Every frame is a pure function of t, so the page and the video share this file.
 *
 * Each frame: canvas 2D paints pigment (red channel = red ochre, green = manganese black,
 * blue = white kaolin), then a WebGL shader rubs that pigment into a relief-lit rock wall. */
const createScene = (() => {
const DUR = 15, V = 1.25;                       // seconds; walking speed, metres of wall per second
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rad = d => d * Math.PI / 180;
const rng = s => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };

/* ---------- anatomy ----------
 * Head outlines share 16 points, so any two can be blended: nape, occiput x2, vault x3, forehead,
 * brow, nasion, nose tip, nose base, upper lip, lower lip, chin, under-chin, throat.
 * Origin is the ear; 1 unit is about 21 cm. */
const H = {
  ape:  [-.30,-.36,-.40,-.12,-.43,.07,-.33,.25,-.05,.33,.15,.27,.27,.21,.43,.21,.40,.09,.51,-.05,.60,-.13,.74,-.22,.71,-.35,.57,-.46,.40,-.47,.02,-.37],
  aus:  [-.30,-.36,-.41,-.12,-.44,.10,-.34,.30,-.04,.38,.18,.32,.30,.23,.43,.19,.40,.08,.50,-.06,.57,-.13,.68,-.22,.66,-.34,.54,-.46,.38,-.48,.02,-.37],
  par:  [-.32,-.38,-.42,-.12,-.44,.10,-.32,.31,-.02,.44,.16,.31,.28,.20,.44,.20,.44,.08,.49,-.05,.52,-.13,.60,-.24,.60,-.38,.55,-.54,.38,-.58,.02,-.44],
  hab:  [-.30,-.36,-.43,-.12,-.46,.11,-.36,.34,-.04,.44,.21,.38,.34,.27,.45,.18,.42,.07,.53,-.07,.55,-.14,.63,-.22,.61,-.33,.51,-.45,.36,-.48,.02,-.36],
  ere:  [-.31,-.37,-.47,-.10,-.55,.10,-.42,.33,-.05,.43,.23,.38,.37,.28,.50,.20,.45,.07,.60,-.09,.54,-.16,.59,-.23,.57,-.34,.49,-.46,.34,-.50,.02,-.37],
  hei:  [-.31,-.38,-.47,-.12,-.54,.11,-.43,.39,-.04,.52,.25,.45,.39,.31,.51,.20,.46,.07,.62,-.10,.53,-.17,.56,-.24,.55,-.34,.48,-.47,.34,-.52,.02,-.37],
  nea:  [-.31,-.38,-.50,-.12,-.62,.08,-.47,.37,-.06,.50,.24,.44,.40,.31,.51,.20,.48,.08,.69,-.10,.56,-.18,.58,-.25,.55,-.35,.45,-.48,.32,-.52,.02,-.37],
  sap:  [-.29,-.38,-.41,-.14,-.50,.11,-.42,.42,-.05,.59,.26,.51,.41,.31,.44,.14,.42,.05,.58,-.11,.46,-.18,.49,-.25,.47,-.34,.47,-.47,.34,-.53,.02,-.37],
};
/* S stature m | leg hip height/S | arm length/S | lean, bend in degrees | w build | belly | nk neck angle | fur | hd head scale m */
const sp = (h, S, leg, arm, lean, bend, w, belly, nk, fur, hd) => ({ S, leg, arm, lean, bend, w, belly, nk, fur, hd, h: H[h] });
const SPECIES = {
  sahel: sp('ape', 1.22, .43, .43, 24, 24, 1.10, .60, 52, 1.0, .205),
  ardi:  sp('ape', 1.24, .44, .43, 15, 16, 1.02, .50, 44, .95, .20),
  afar:  sp('aus', 1.30, .46, .385, 8, 8, 1.03, .55, 36, .75, .20),
  hab:   sp('hab', 1.36, .47, .37, 6, 6, 1.00, .35, 32, .5, .20),
  ere:   sp('ere', 1.72, .52, .335, 4, 2, 1.00, .10, 24, .12, .212),
  hei:   sp('hei', 1.75, .515, .33, 4, 1, 1.12, .12, 22, .05, .218),
  sap:   sp('sap', 1.72, .525, .325, 2, 0, .92, .05, 14, 0, .208),
  par:   sp('par', 1.34, .455, .385, 9, 9, 1.16, .75, 38, .8, .215),
  nal:   sp('hab', 1.46, .49, .355, 5, 4, .86, .12, 28, .3, .185),
  flo:   sp('ere', 1.08, .455, .385, 6, 6, 1.02, .30, 30, .3, .160),
  nea:   sp('nea', 1.64, .485, .315, 5, 2, 1.24, .15, 24, .03, .222),
  den:   sp('nea', 1.70, .495, .32, 4, 2, 1.22, .18, 24, .03, .228),
};
const mix = (a, b, k) => {
  const o = {}; for (const i in a) if (i !== 'h') o[i] = lerp(a[i], b[i], k);
  o.h = a.h.map((v, i) => lerp(v, b.h[i], k)); return o;
};

/* ---------- story ---------- */
const STAGES = [
  { k: 'sahel', t: 1.05, n: 'Sahelanthropus', c: 'may already walk upright' },
  { k: 'ardi', t: 2.65, n: 'Ardipithecus', c: 'climbs, and walks' },
  { k: 'afar', t: 4.15, n: 'Australopithecus', c: 'leaves footprints in ash' },
  { k: 'hab', t: 5.60, n: 'Homo habilis', c: 'breaks stone to an edge' },
  { k: 'ere', t: 7.10, n: 'Homo erectus', c: 'keeps fire' },
  { k: 'hei', t: 8.70, n: 'Homo heidelbergensis', c: 'hunts big game' },
  { k: 'sap', t: 10.30, n: 'Homo sapiens', c: 'paints the wall' },
].map(s => ({ ...s, x: s.t * V }));
/* Other human relatives: when they join, their place beside the walker, and when they stop for good. */
const OTHERS = [
  { k: 'par', n: 'Paranthropus', a: 3.9, from: 5.2, off: 1.50, end: 6.75, ph: .3 },
  { k: 'nal', n: 'Homo naledi', a: 7.7, from: -5.2, off: -.95, end: 10.05, ph: .1 },
  { k: 'ere', n: 'Homo erectus', a: 8.6, from: 5.2, off: 1.28, end: 10.75, ph: .62 },
  { k: 'flo', n: 'Homo floresiensis', a: 9.2, from: 5.8, off: 2.80, end: 11.18, ph: .45 },
  { k: 'den', n: 'Denisovan', a: 8.9, from: 5.6, off: 2.02, end: 11.42, ph: .8 },
  { k: 'nea', n: 'Neanderthal', a: 9.35, from: -5.0, off: -.98, end: 11.62, ph: .15 },
];
const YEARS = [[0, 7e6], [1.05, 7e6], [2.65, 4.4e6], [4.15, 3.66e6], [5.6, 2.2e6], [6.75, 1.2e6], [7.1, 1e6], [8.7, 6e5], [9.7, 3e5],
  [10.05, 2.4e5], [10.75, 1.1e5], [11.18, 5e4], [11.62, 4e4], [12.4, 2e4], [13.1, 1]];
const yearAt = t => {
  for (let i = 1; i < YEARS.length; i++) if (t <= YEARS[i][0]) {
    const [a, y] = YEARS[i - 1], [b, z] = YEARS[i]; return Math.exp(lerp(Math.log(y), Math.log(z), clamp((t - a) / (b - a))));
  } return 1;
};
const yearText = t => {
  const y = yearAt(t);
  if (y < 500) return ['Today', ''];
  if (y >= 995e3) return [(y / 1e6).toFixed(1) + ' million', 'years ago'];
  const s = y > 1e5 ? 1e4 : y > 1e4 ? 1e3 : 100;
  return [(Math.round(y / s) * s).toLocaleString('en-US'), 'years ago'];
};
const bodyAt = x => {
  const t = x / V; let i = 0; while (i < STAGES.length - 1 && t > STAGES[i + 1].t) i++;
  const a = STAGES[i], b = STAGES[Math.min(i + 1, STAGES.length - 1)];
  // Hold near each stage, change in between.
  return mix(SPECIES[a.k], SPECIES[b.k], a === b ? 0 : ss(.22, .82, (t - a.t) / (b.t - a.t)));
};

/* ---------- walking ---------- */
const bump = (p, c, w) => { let d = p - c; d -= Math.round(d); return Math.exp(-d * d / (w * w)); };
const PITCH = [[0, 20], [.09, 0], [.38, 0], [.5, -22], [.62, -58], [.76, -38], [.9, 8], [1, 20]];
const pitch = p => { for (let i = 1; i < PITCH.length; i++) if (p <= PITCH[i][0]) { const a = PITCH[i - 1], b = PITCH[i]; return lerp(a[1], b[1], ss(a[0], b[0], p)); } return 0; };
const legPose = (P, p, hip) => {
  p -= Math.floor(p);
  const L = P.leg * P.S, ank = .046 * P.S, th = (L - ank) * .515, sh = (L - ank) * .515;
  const hipA = rad(7 + P.bend * .9 + 23 * Math.cos(2 * Math.PI * (p + .03)) + 5 * bump(p, .82, .12));
  const knee = rad(5 + P.bend * 1.6 + 13 * bump(p, .13, .08) + 56 * bump(p, .73, .125));
  const k = [hip[0] + th * Math.sin(hipA), hip[1] - th * Math.cos(hipA)], a = hipA - knee;
  const an = [k[0] + sh * Math.sin(a), k[1] - sh * Math.cos(a)], f = rad(pitch(p));
  const fl = P.S * lerp(.158, .185, clamp((P.fur - .4) * 2)), low = (x, y) => an[1] + x * Math.sin(f) + y * Math.cos(f);
  return { k, an, f, fl, low: Math.min(low(-.27 * fl, -ank), low(.45 * fl, -ank)), p };
};
const speed = P => { const a = legPose(P, .14, [0, 0]).an[0], b = legPose(P, .42, [0, 0]).an[0]; return (a - b) / .28; };
/* Phase along the wall, integrated so that planted feet do not slide while the body changes. */
const DX = .02, PHASE = [0], STEPS = [];
for (let x = -4, i = 0; x < 24; x += DX, i++) {
  PHASE.push(PHASE[i] + DX / speed(bodyAt(x)));
  if (Math.floor(PHASE[i + 1] * 2) > Math.floor(PHASE[i] * 2)) STEPS.push(x);
}
const phaseAt = x => { const q = clamp((x + 4) / DX, 0, PHASE.length - 2), i = q | 0; return lerp(PHASE[i], PHASE[i + 1], q - i); };

/* ---------- drawing a body in pigment ---------- */
const spline = (c, P, closed = true) => {
  const n = P.length, g = i => P[closed ? (i + n) % n : clamp(i, 0, n - 1)];
  c.moveTo(...P[0]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = g(i - 1), b = g(i), d = g(i + 1), e = g(i + 2), k = 1 / 6;
    c.bezierCurveTo(b[0] + (d[0] - a[0]) * k, b[1] + (d[1] - a[1]) * k, d[0] - (e[0] - b[0]) * k, d[1] - (e[1] - b[1]) * k, d[0], d[1]);
  }
  if (closed) c.closePath();
};
/* A muscle: stations along a bone, each [position 0..1, front width, back width]. */
const limb = (a, b, st) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, f = [], r = [];
  for (const [s, u, v] of st) { const x = a[0] + dx * s, y = a[1] + dy * s; f.push([x + nx * u, y + ny * u]); r.unshift([x - nx * v, y - ny * v]); }
  return p => spline(p, [...f, ...r]);
};
const disc = (x, y, r) => p => { p.moveTo(x + r, y); p.arc(x, y, r, 0, 7); };

function figure(c, P, phase, x, gy, col, o = {}) {
  const { S, w } = P, m = S * w, torch = o.torch || 0, spear = o.spear || 0, stone = o.stone || 0;
  let A = legPose(P, phase, [0, 0]), B = legPose(P, phase + .5, [0, 0]);
  const hip = [0, -Math.min(A.low, B.low)];
  A = legPose(P, phase, hip); B = legPose(P, phase + .5, hip);
  const layer = parts => {
    // Reserve a bare line round each layer, as the painters of Chauvet did, then fill it.
    const p = new Path2D(); parts.forEach(f => { const q = new Path2D(); f(q); p.addPath(q); });
    c.lineJoin = 'round'; c.strokeStyle = '#000'; c.lineWidth = .030 * S; c.stroke(p); c.fillStyle = col; c.fill(p, 'nonzero');
  };
  const each = parts => { // several shapes, one silhouette
    c.lineJoin = 'round'; c.strokeStyle = '#000'; c.lineWidth = .030 * S;
    const ps = parts.map(f => { const q = new Path2D(); f(q); return q; });
    ps.forEach(q => c.stroke(q)); c.fillStyle = col; ps.forEach(q => c.fill(q));
  };
  const leg = (L, h) => {
    const an = .046 * S, r = (u, v) => [L.an[0] + u * Math.cos(L.f) - v * Math.sin(L.f), L.an[1] + u * Math.sin(L.f) + v * Math.cos(L.f)];
    const curl = L.p > .4 && L.p < .66 ? ss(.4, .55, L.p) * (1 - ss(.6, .66, L.p)) : 0, f = L.fl;
    return [
      limb(h, L.k, [[-.06, .040 * m, .050 * m], [.2, .056 * m, .058 * m], [.55, .046 * m, .044 * m], [.88, .034 * m, .031 * m], [1.04, .029 * m, .026 * m]]),
      disc(...L.k, .031 * m),
      limb(L.k, L.an, [[-.05, .030 * m, .026 * m], [.12, .029 * m, .036 * m], [.32, .025 * m, .046 * m], [.62, .020 * m, .027 * m], [.9, .017 * m, .017 * m], [1.02, .017 * m, .018 * m]]),
      p => spline(p, [r(-.018 * S, .016 * S), r(-.29 * f, -.35 * an), r(-.27 * f, -an), r(.05 * f, -an * .93), r(.45 * f, -an), r(.72 * f, -an + curl * .1 * f), r(.71 * f, -an * .62 + curl * .1 * f), r(.42 * f, -an * .42), r(.12 * f, .25 * an), r(.018 * S, .02 * S)]),
    ];
  };
  // Trunk, in a frame that leans with the spine
  const T = (.83 - P.leg) * S, le = rad(P.lean), sway = .008 * S * Math.sin(phase * 4 * Math.PI);
  const loc = (u, v) => { const b = le * (1 + .5 * v); return [hip[0] + Math.sin(b) * v * T + Math.cos(b) * u * m, hip[1] + Math.cos(b) * v * T - Math.sin(b) * u * m + sway * v]; };
  const trunk = p => spline(p, [[-.028, -.10], [-.070, -.05], [-.080, .06], [-.074, .19], [-.052, .34], [-.060, .54], [-.074, .72], [-.062, .90], [-.036, 1.04],
    [.026, 1.05], [.046, .94], [.076, .76], [.066 + .012 * P.belly, .54], [.050 + .050 * P.belly, .30], [.050 + .026 * P.belly, .10], [.034, -.08]].map(q => loc(...q)));
  // Neck and head
  const nb = loc(-.006, .95), na = rad(P.nk), nl = .125 * S, ear = [nb[0] + Math.sin(na) * nl, nb[1] + Math.cos(na) * nl];
  const hs = P.hd, tilt = rad(-P.fur * 5 + 1.5 * Math.sin(phase * 4 * Math.PI + 1)), ct = Math.cos(tilt), st = Math.sin(tilt);
  const hp = (u, v) => [ear[0] + (u * ct - v * st) * hs, ear[1] + (u * st + v * ct) * hs + .012 * S];
  const pts = []; for (let i = 0; i < 32; i += 2) pts.push(hp(P.h[i], P.h[i + 1]));
  const neck = limb(nb, ear, [[-.15, .050 * m, .052 * m], [.3, .036 * m, .042 * m], [.75, .033 * m, .040 * m], [1.05, .032 * m, .038 * m]]);
  // Arms
  const sh = loc(.004, .84), up = P.arm * S * .53, fo = P.arm * S * .47;
  const arm = (q, raise, bendMore) => {
    const sw = Math.cos(2 * Math.PI * q), a1 = lerp(rad(-2 + 21 * sw + P.lean * .3), rad(62 + 3 * sw), raise);
    const a2 = a1 + lerp(rad(17 + 11 * sw + P.fur * 6 + bendMore), rad(92 - 4 * sw), raise);
    const e = [sh[0] + up * Math.sin(a1), sh[1] - up * Math.cos(a1)], h = [e[0] + fo * Math.sin(a2), e[1] - fo * Math.cos(a2)];
    const n = [Math.sin(a2), -Math.cos(a2)], hl = lerp(.055, .062, P.fur) * S, tip = [h[0] + n[0] * hl, h[1] + n[1] * hl];
    const th = [h[0] + n[0] * hl * .55 + Math.cos(a2) * .022 * S, h[1] + n[1] * hl * .55 + Math.sin(a2) * .022 * S];
    return { h: [h[0] + n[0] * hl * .6, h[1] + n[1] * hl * .6], tip, parts: [disc(...sh, .034 * m),
      limb(sh, e, [[-.08, .032 * m, .034 * m], [.25, .030 * m, .032 * m], [.6, .025 * m, .025 * m], [1.02, .019 * m, .020 * m]]), disc(...e, .020 * m),
      limb(e, h, [[-.04, .019 * m, .020 * m], [.25, .024 * m, .023 * m], [.7, .016 * m, .016 * m], [1.02, .012 * m, .012 * m]]),
      limb(h, tip, [[-.12, .011 * S, .011 * S], [.35, .017 * S, .016 * S], [.75, .015 * S, .014 * S], [1.05, .006 * S, .007 * S]]),
      limb(h, th, [[0, .007 * S, .007 * S], [.6, .006 * S, .006 * S], [1, .004 * S, .004 * S]])] };
  };
  c.save(); c.translate(x, gy);
  const far = arm(phase, 0, 14 * spear), near = arm(phase + .5, torch, stone * 40);
  const stick = (a, ang, l0, l1, wd, tipL) => { // a pole held at a
    const d = [Math.sin(ang), Math.cos(ang)], q = (l, u) => [a[0] + d[0] * l - d[1] * u, a[1] + d[1] * l + d[0] * u];
    layer([p => { p.moveTo(...q(-l0, wd)); p.lineTo(...q(l1, wd * .8)); if (tipL) { p.lineTo(...q(l1, wd * 2.4)); p.lineTo(...q(l1 + tipL, 0)); p.lineTo(...q(l1, -wd * 2.4)); } p.lineTo(...q(l1, -wd * .8)); p.lineTo(...q(-l0, -wd)); p.closePath(); }]);
    return q(l1, 0);
  };
  each(far.parts);
  if (spear > .02) stick(far.h, rad(38), .95 * spear, 1.0 * spear, .010, .13 * spear);
  each(leg(B, hip));
  let fire = null;
  if (torch > .02) { const q = stick(near.h, rad(12), .16 * torch, .34 * torch, .015, 0); fire = [q[0] + x, q[1] + gy]; }
  const bodyParts = [...leg(A, hip), trunk, neck, p => spline(p, pts)];
  each(bodyParts);
  // Hair and fur: short strokes off the back, head and arms
  if (P.fur > .02) {
    c.strokeStyle = col; c.lineCap = 'round'; c.lineWidth = .007 * S; c.beginPath();
    const R = rng(9), tuft = (q, dx, dy) => { const l = (.022 + .022 * R()) * S * P.fur; c.moveTo(...q); c.lineTo(q[0] + dx * l, q[1] + dy * l); };
    for (let v = -.02; v < 1; v += .035) { const b = v < .1 ? .068 : v < .24 ? .058 : v < .6 ? .044 : .056; tuft(loc(-b, v), -.75, -.75 + .3 * R()); }
    for (let i = 0; i < 22; i++) { const j = i / 22 * 5, a = pts[j | 0], b = pts[(j | 0) + 1], f = j % 1; tuft([lerp(a[0], b[0], f), lerp(a[1], b[1], f)], -.8, .15 - .5 * R()); }
    for (let i = 0; i < 12; i++) { const f = i / 12; tuft([lerp(hip[0], A.k[0], f) - .040 * m, lerp(hip[1], A.k[1], f)], -.6, -.8); }
    c.stroke();
  }
  each(near.parts);
  if (stone > .02) { const r = .046 * stone, [a, b] = near.tip; layer([p => { [[-1, -.4], [-.5, .8], [.4, .9], [1.25, .1], [.5, -.9]].forEach(([u, v], i) => p[i ? 'lineTo' : 'moveTo'](a + u * r, b + v * r)); p.closePath(); }]); }
  // The eye, a bare dot of rock
  c.fillStyle = '#000'; c.beginPath(); c.arc(...hp(.315, .055), .026 * hs * 1.1, 0, 7); c.fill();
  c.restore();
  return { fire, top: gy + Math.max(...pts.map(p => p[1])), head: x + ear[0] };
}

/* ---------- hands ---------- */
const HAND = (() => { // palm and five fingers, wrist at the bottom, about 1 unit tall
  const F = [[-.17, .10, -.40, .34, .062], [-.145, .30, -.225, .70, .055], [-.045, .33, -.06, .84, .058], [.06, .32, .095, .78, .056], [.15, .27, .235, .60, .048]];
  return (c, cut) => {
    c.beginPath(); spline(c, [[-.13, -.42], [-.15, -.12], [-.22, .06], [-.20, .26], [-.06, .36], [.10, .35], [.20, .26], [.19, .04], [.13, -.14], [.13, -.42]]); c.fill();
    F.forEach(([a, b, d, e, r], i) => { if (cut === i) { d = lerp(a, d, .55); e = lerp(b, e, .55); }
      c.beginPath(); limb([a, b], [d, e], [[-.15, r * 1.12, r * 1.12], [.45, r, r], [.85, r * .92, r * .92], [1, r * .6, r * .6]])(c); c.fill(); });
  };
})();
const HANDS = (() => {
  const R = rng(77), out = [];
  for (let i = 0; i < 900 && out.length < 34; i++) {
    const x = lerp(-.3, 20.2, R()), y = lerp(3.05, 6.9, R()), s = lerp(.78, 1.22, R());
    if (out.some(h => Math.hypot(h.x - x, (h.y - y) * 1.05) < .80 * (h.s + s))) continue;
    out.push({ x, y, s, a: (R() - .5) * .9, flip: R() < .5 ? -1 : 1, c: R(), cut: -1, r: 1 + (R() * 1e6 | 0) });
  }
  out.sort((a, b) => (b.x - a.x) + (b.r - a.r) * 5e-6); // from the torch outwards, loosely
  out.forEach((h, i) => h.t = 12.15 + 1.75 * Math.pow(i / out.length, .8));
  return out;
})();

/* ---------- shaders ---------- */
const VS = `attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
/* Bakes one repeating 8 m square of limestone: slope in rg, height in b, stain in a. */
const BAKE = `precision highp float;varying vec2 v;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n(vec2 p,float r){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);
 float a=h1(mod(i,r)),b=h1(mod(i+vec2(1,0),r)),c=h1(mod(i+vec2(0,1),r)),d=h1(mod(i+1.,r));return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}
float fb(vec2 p,float r,float g){float s=0.,a=.5;for(int i=0;i<8;i++){s+=a*n(p*r+float(i)*17.,r);r*=2.;a*=g;}return s;}
float ht(vec2 p){vec2 w=vec2(fb(p,4.,.5),fb(p+.37,4.,.5));vec2 q=p+(w-.5)*.10;
 float b=fb(q,3.,.52),r=1.-abs(2.*fb(q+.21,5.,.5)-.98);float crack=smoothstep(.955,1.,r);
 float pit=smoothstep(.70,.86,n(q*90.,90.))*.05+smoothstep(.74,.9,n(q*37.+.3,37.))*.07;
 float strat=fb(vec2(q.x*1.,q.y*1.)+w*.05,9.,.55);
 return b*1.25+strat*.30-crack*.075-pit*.55;}
void main(){float e=1./2048.;float c=ht(v),x=ht(v+vec2(e,0.)),y=ht(v+vec2(0.,e));
 vec2 g=vec2(x-c,y-c)/e;gl_FragColor=vec4(clamp(g*.045+.5,0.,1.),clamp(c*.9-.12,0.,1.),fb(v+.6,6.,.6));}`;
const FS = `precision highp float;varying vec2 v;
uniform sampler2D rock,paint;uniform vec2 res,cam,torch;uniform float view,t,fire,wide,open;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
float fb(vec2 p){return n(p)*.5+n(p*2.1+3.)*.27+n(p*4.3+7.)*.15+n(p*8.7)*.08;}
void main(){
 float asp=res.x/res.y;vec2 w=cam+(v-.5)*vec2(view,view/asp);
 vec4 a=texture2D(rock,w/8.),b=texture2D(rock,(mat2(.8,.6,-.6,.8)*w)/19.+.31);
 vec2 g=(a.rg-.5)*1.0+(b.rg-.5)*1.1;float h=mix(a.b,b.b,.4),st=mix(a.a,b.a,.5);
 vec4 f=texture2D(rock,w/2.1+.17);g+=(f.rg-.5)*.55;
 // pigment follows the rock: edges wander, hollows hold more, high grains stay bare
 vec2 wob=(vec2(n(w*46.),n(w*46.+9.))-.5)*.009+(f.rg-.5)*.012;
 vec2 uv=v+wob/vec2(view,view/asp);
 vec3 p=texture2D(paint,uv).rgb;
 vec2 px=vec2(.011,0.)/view;vec3 blur=(texture2D(paint,uv+px).rgb+texture2D(paint,uv-px).rgb+texture2D(paint,uv+px.yx*asp).rgb+texture2D(paint,uv-px.yx*asp).rgb)*.25;
 float grain=fb(w*34.)*.55+f.b*.35+h1(floor(w*150.))*.22;float tooth=clamp((grain-.18)/.72,0.,1.);
 vec3 dens=smoothstep(tooth*.72,tooth*.72+.34,p*1.05);
 dens*=.80+.34*fb(w*5.+20.);
 dens=mix(dens,dens*1.16,clamp((p-blur)*3.,0.,1.));
 float line=smoothstep(.04,.34,texture2D(paint,v).b)*(.80+.2*smoothstep(.15,.5,grain)); // lettering stays crisp
 // limestone
 vec3 lime=mix(vec3(.78,.55,.30),vec3(.95,.80,.55),smoothstep(.25,.75,h));
 lime=mix(lime,vec3(.80,.42,.20),smoothstep(.50,.72,st)*.55);
 lime=mix(lime,vec3(.98,.90,.74),smoothstep(.62,.36,st)*.40);
 lime*=.90+.2*n(w*90.);lime*=1.-.28*smoothstep(.30,.12,h);
 vec3 c=lime;
 c=mix(c,c*vec3(.05,.045,.05)+vec3(.030,.018,.020),clamp(dens.g,0.,1.)*.95);
 c=mix(c,vec3(.50,.062,.030)*(.72+.5*grain),clamp(dens.r,0.,1.)*.95);
 // light: cold daylight from the cave mouth first, then the fire they carry
 vec3 N=normalize(vec3(-g*.92,1.));
 vec3 L0=normalize(vec3(-.72,.62,.52));float d0=max(dot(N,L0),0.);
 vec2 q=(v-.5)*vec2(asp,1.);
 float mouth=mix(.42,1.25,exp(-dot(q-vec2(-.35,.28),q-vec2(-.35,.28))*1.15));
 vec3 grey=vec3(dot(c,vec3(.33,.5,.17)));
 vec3 cold=mix(grey,c,.42)*vec3(.62,.86,1.12)*(d0*1.25+.42)*mouth;
 vec2 dl=torch-w;float R=mix(3.3,17.,wide);float fl=.93+.05*sin(t*17.)*sin(t*7.3+1.)+.05*(n(vec2(t*9.,2.))-.5)*2.;
 float hz=mix(.85,2.6,wide);vec3 L=normalize(vec3(dl,hz));float dist=length(dl);
 float at=fl/(1.+pow(dist/R,2.)*1.35);float front=dist+(fb(w*1.3)-.5)*1.7+(h-.5)*.9;float ring=1.-smoothstep(-.55,.75,front-fire*14.);
 float df=max(dot(N,L),0.);
 vec3 warm=c*mix(vec3(1.34,.90,.52),vec3(1.24,1.0,.74),clamp(at*1.15-.15,0.,1.))*(df*1.30+.22)*at;
 warm+=c*vec3(.95,.62,.34)*mix(.20,.34,wide)*(d0*.9+.4);
 float on=clamp(ring*smoothstep(0.,.04,fire),0.,1.);
 vec3 col=mix(cold,warm,on);
 col+=vec3(1.,.55,.18)*smoothstep(.55,0.,abs(front-fire*14.))*(1.-smoothstep(.05,.6,fire))*step(.001,fire)*.35;
 // the flame itself
 if(fire>0.){vec2 z=(w-torch)*vec2(1.,1.)/mix(.95,1.25,wide);float s=smoothstep(0.,.08,fire);z.y+=.03;
  float y=clamp(z.y/.36,0.,1.);z.x+=(n(vec2(z.x*5.,z.y*7.-t*6.5))-.5)*.16*y+(n(vec2(3.,t*3.))-.5)*.07*y*y+.05*y*y;
  float wd=.074*pow(1.-y,.65)*(.55+1.35*sqrt(y+.02))*s;float body=smoothstep(wd,wd*.35,abs(z.x))*smoothstep(-.045,.0,z.y)*smoothstep(.36,.22,z.y);
  float core=smoothstep(wd*.62,0.,abs(z.x))*smoothstep(-.02,.03,z.y)*smoothstep(.22,.05,z.y);
  col+=vec3(1.,.50,.12)*exp(-dist*dist*6.)*.40*s*fl;
  col=mix(col,vec3(2.4,.72,.06),body*.95);col=mix(col,vec3(4.,3.3,1.9),core);}
 float vg=1.-smoothstep(.45,1.15,length(q*vec2(1.12,1.25)))*.62;col*=vg*open;
 col=col*(1.+col*.10)/(1.+col*.24);col=pow(clamp(col,0.,1.),vec3(.90));
 col=mix(col,col*col*(3.-2.*col),.38);
 vec3 clay=mix(vec3(.86,.93,.97),vec3(1.,.93,.78),on);col*=1.-.38*smoothstep(.03,.5,blur.b)*open;col=mix(col,clay,line*open);
 col+=(h1(gl_FragCoord.xy+fract(t)*91.)-.5)*.014;
 gl_FragColor=vec4(col,1.);}`;

return function createScene(canvas, opts = {}) {
  const gl = canvas.getContext('webgl', { antialias: false, preserveDrawingBuffer: !!opts.capture, alpha: false });
  if (!gl) return null;
  const prog = fs => {
    const p = gl.createProgram();
    for (const [k, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {
      const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o);
      if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o);
    }
    gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); return p;
  };
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const tex = (wrap, min) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x);
    for (const [k, q] of [[gl.TEXTURE_WRAP_S, wrap], [gl.TEXTURE_WRAP_T, wrap], [gl.TEXTURE_MIN_FILTER, min], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, q); return x; };
  const N = 2048, rock = tex(gl.REPEAT, gl.LINEAR_MIPMAP_LINEAR);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, N, N, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
  const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, rock, 0);
  gl.viewport(0, 0, N, N); gl.useProgram(prog(BAKE)); gl.drawArrays(gl.TRIANGLES, 0, 3);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.generateMipmap(gl.TEXTURE_2D);
  const pt = tex(gl.CLAMP_TO_EDGE, gl.LINEAR), P = prog(FS); gl.useProgram(P);
  const U = {}; for (const k of ['rock', 'paint', 'res', 'cam', 'torch', 'view', 't', 'fire', 'wide', 'open']) U[k] = gl.getUniformLocation(P, k);
  gl.uniform1i(U.rock, 0); gl.uniform1i(U.paint, 1); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  const pc = document.createElement('canvas'), c = pc.getContext('2d', { willReadFrequently: false });

  const text = (s, x, y, size, a, font = '800', align = 'center') => {
    if (a <= .01) return; c.save(); c.translate(x, y); c.scale(1, -1); c.font = `${font} 100px "Alegreya Sans", "Gill Sans", sans-serif`; c.scale(size / 100, size / 100);
    c.textAlign = align; c.textBaseline = 'alphabetic'; c.fillStyle = `rgba(0,0,255,${a})`; c.fillText(s, 0, 0); c.restore();
  };

  function camera(t, w, h) {
    const asp = w / h, lx = t * V, z = ss(11.55, 13.5, t), near = clamp(asp * 3.55, 3.7, 6.3);
    // Zoom in log space so that the pull-back feels even.
    const view = Math.exp(lerp(Math.log(near), Math.log(20.3), z)), vh = view / asp;
    const cx = lerp(lx + near * .045, 10.0, Math.pow(z, .72)), ground = lerp(.70, asp > 1.2 ? .66 : .56, z);
    return { view, vh, cx, cy: vh * (ground - .5), z, asp };
  }

  function render(t, w = canvas.width, h = canvas.height) {
    t = clamp(t, 0, DUR - .001);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    if (pc.width !== w || pc.height !== h) { pc.width = w; pc.height = h; }
    const C = camera(t, w, h), asp = C.asp, k = w / C.view, lx = t * V, left = C.cx - C.view / 2 - 1.6, right = C.cx + C.view / 2 + 1.6;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = '#000'; c.fillRect(0, 0, w, h);
    c.setTransform(k, 0, 0, -k, w / 2 - C.cx * k, h / 2 + C.cy * k);
    const vis = x => x > left && x < right, zoomed = C.z, fade = 1 - ss(.0, .6, zoomed);

    // Hands, blown on at the end
    for (const H of HANDS) {
      const a = clamp((t - H.t) / .34); if (a <= 0) continue;
      const e = 1 - Math.pow(1 - a, 3), ch = H.c < .66 ? '255,0,0' : '0,255,0', R = rng(H.r);
      c.save(); c.translate(H.x, H.y); c.rotate(H.a); c.scale(H.s * H.flip, H.s); c.translate(0, -.2);
      for (let i = 0; i < 9; i++) { const b = i / 9 * 6.28, x = Math.cos(b) * .20 + (R() - .5) * .2, y = .26 + Math.sin(b) * .30 + (R() - .5) * .2, r = .50 * (.55 + .45 * e) * (.8 + R() * .4);
        const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${ch},${.62 * e})`); g.addColorStop(.55, `rgba(${ch},${.34 * e})`); g.addColorStop(1, `rgba(${ch},0)`);
        c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
      c.fillStyle = `rgba(${ch},${.6 * e})`;
      for (let i = 0; i < 46; i++) { const b = R() * 6.28, r = (.55 + R() * .42) * e, q = .004 + R() * .010; c.beginPath(); c.arc(Math.cos(b) * r * .9, .24 + Math.sin(b) * r, q, 0, 7); c.fill(); }
      c.fillStyle = '#000'; HAND(c, H.cut); c.restore();
    }

    // Footprints, one for each step taken
    STEPS.forEach((x, i) => {
      if (x > lx || !vis(x)) return; const P = bodyAt(x), s = P.S * .15, a = ss(0, .25, lx - x) * .74;
      c.save(); c.translate(x + .02, i % 2 ? -.100 : -.178); c.scale(s, s * (i % 2 ? 1 : -1)); c.fillStyle = `rgba(255,0,0,${a})`;
      c.beginPath(); spline(c, [[-.5, 0], [-.42, .15], [-.1, .11], [.22, .20], [.40, .12], [.42, -.08], [.25, -.19], [-.05, -.13], [-.40, -.15]]); c.fill();
      const splay = P.fur * .12; [[.53 - splay * .5, .13 + splay, .075], [.56, .03, .05], [.54, -.05, .045], [.50, -.115, .04], [.44, -.17, .036]].forEach(q => { c.beginPath(); c.arc(...q, 0, 7); c.fill(); });
      c.restore();
    });

    // Figures left behind on the wall, frozen in the step they were taking
    for (const s of STAGES) {
      if (!vis(s.x)) continue; const a = s.k === 'sap' ? ss(.7, 1.5, lx - s.x) : ss(.55, 1.5, lx - s.x);
      if (a > .01) figure(c, SPECIES[s.k], phaseAt(s.x), s.x, 0, `rgba(255,0,0,${a * lerp(.70, .92, zoomed)})`, { torch: s.k === 'ere' ? 1 : 0, spear: s.k === 'hei' ? 1 : 0, stone: s.k === 'hab' ? 1 : 0 });
    }
    // The others: they join, they walk, they stop
    const heads = [];
    for (const o of OTHERS) {
      if (t < o.a) continue; const u = Math.min(t, o.end), off = lerp(o.from, o.off, ss(o.a, o.a + 1.7, u)), x = u * V + off; if (!vis(x)) continue;
      const S = SPECIES[o.k], stop = ss(o.end - .02, o.end + .8, t), a = lerp(.97, lerp(.66, .88, zoomed), stop);
      // distance walked, from when they joined
      const f = figure(c, S, o.ph + (u * V + off) / speed(S), x, .10, `rgba(0,255,0,${a})`, { spear: o.k === 'nea' || o.k === 'den' ? 1 : 0, torch: 0 });
      heads.push([o, f, x, ss(o.a + .8, o.a + 1.4, t) * lerp(1, .62, stop) * fade]);
      const age = t - o.end; // the last of them goes to dust
      if (age > 0 && age < 1.7) { const R = rng(o.ph * 1e4 | 0); c.fillStyle = `rgba(0,255,0,${.85 * (1 - age / 1.7)})`;
        for (let i = 0; i < 260; i++) { const px = x + (R() - .5) * .42 * S.S, py = .1 + R() * S.S, vx = -.25 - R() * .8, vy = .15 + R() * .55, d = age * (.4 + R()); c.beginPath(); c.arc(px + vx * d, py + vy * d - .25 * d * d, .003 + R() * .006, 0, 7); c.fill(); } }
    }
    // The walker
    const torch = ss(6.55, 7.05, t), lead = figure(c, bodyAt(lx), phaseAt(lx), lx, 0, 'rgb(255,0,0)',
      { torch, stone: ss(5.1, 5.5, t) * (1 - ss(6.2, 6.5, t)), spear: ss(8.0, 8.5, t) * (1 - ss(9.7, 10.1, t)) });

    // Lettering in white clay
    const narrow = asp < 1.1, ns = clamp(C.view * (narrow ? .052 : .036), .10, .225);
    const L0 = C.cx - C.view / 2, clear = C.view * (narrow ? .56 : .30); // keep names out of the year and the flame
    for (const [o, f, x, a] of heads) text(o.n, f.head, f.top + .10, ns * .62, a * ss(clear - .2, clear + .1, x - L0) * (1 - ss(C.view - .45, C.view - .1, x - L0))
      * (lead.fire && f.top > 1.5 ? ss(.35, .65, Math.abs(f.head - lead.fire[0])) : 1) * ss(.4, .75, Math.abs(f.head - lead.head)), 'italic 500');
    for (const s of STAGES) {
      const a = ss(s.t - .75, s.t - .30, t) * (1 - ss(s.t + 1.25, s.t + 1.6, t)) * fade; if (a <= 0) continue;
      const x = s.x + (narrow ? 0 : .12); text(s.n, x, -.30 - ns * .80, ns, a, 'italic 800'); text(s.c, x, -.30 - ns * 1.62, ns * .66, a, '500');
    }
    const U0 = C.cx - C.view / 2, top = C.cy + C.vh / 2, m = C.view * .042, big = C.view * (narrow ? .085 : .052);
    if (!opts.bare) {
      const [n, l] = yearText(t), a = ss(.35, .9, t) * (1 - ss(11.9, 12.4, t));
      text(n, U0 + m, top - m - big * .72, big, a, '800', 'left'); text(l, U0 + m, top - m - big * 1.36, big * .5, a, '500', 'left');
      const e = ss(13.0, 13.6, t), e2 = ss(13.5, 14.1, t), y = -C.vh * (C.asp > 1.2 ? .155 : .10), q = C.view * (narrow ? .05 : .046);
      text('For most of the walk, we had company.', C.cx, y, q, e, '800');
      text('We are the only human species still walking.', C.cx, y - q * .95, q * .56, e2, '500');
    }

    gl.viewport(0, 0, w, h); gl.useProgram(P);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, pt); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, pc);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, rock);
    const T = lead.fire || [lx + .6, 1.9];
    gl.uniform2f(U.res, w, h); gl.uniform2f(U.cam, C.cx, C.cy); gl.uniform2f(U.torch, T[0], T[1] + .04); gl.uniform1f(U.view, C.view); gl.uniform1f(U.t, t);
    gl.uniform1f(U.fire, Math.max(0, (t - 7.05) / 1.6)); gl.uniform1f(U.wide, ss(11.6, 13.4, t)); gl.uniform1f(U.open, ss(-.35, .7, t));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return { render, DUR, STAGES, OTHERS, stepTimes: STEPS.map(x => x / V).filter(x => x >= 0 && x < DUR), handTimes: HANDS.map(h => h.t), yearText };
};
})();
