{
const $ = id => document.getElementById(id), rad = Math.PI / 180, TAU = 2 * Math.PI;
const NAMES = ['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune'];
$('tree').innerHTML = ['The Sun', ...NAMES].map((n, i) => `<li style="width:${i ? 24 + i * 9.4 : 26}%">${n}</li>`).join('');

// ---- the same choreography as design.py
const OFF = -182, RING = k => .2 + .089 * k, SPIN = [2.6, 1.93, 1.62, 1.35, .95, .75, .58, .48];
const clamp = x => Math.min(1, Math.max(0, x));
const ss = (a, b, t) => { const x = clamp((t - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
const back = (a, b, t, k) => { let x = clamp((t - a) / (b - a)); x = x * x * (3 - 2 * x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2; };
const START = .7, END = 13.2;

const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const music = new Audio('music.mp3'); music.preload = 'auto';
let t = START, dir = 0, sound = true, lon = longitudes(2026, 12, 25), from = lon.slice(), to = lon.slice(), turn = 1, day = [2026, 12, 25];
let az = -100, el = 0, bars = 0, room = 1, dragged = false, down = null;

const canvas = $('c'), R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05;
R.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, .1, 80);
cam.up.set(0, 0, 1);

// A little studio for the enamel and brass to reflect
{
  const s = new THREE.Scene(), lamp = (x, y, z, r, c, i) => {
    const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i) })); m.position.set(x, y, z); s.add(m); };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ color: 0x0d2430, side: THREE.BackSide })));
  const floor = new THREE.Mesh(new THREE.CircleGeometry(28, 48), new THREE.MeshBasicMaterial({ color: 0x26333f })); floor.position.z = -5; s.add(floor);
  lamp(-10, -10, 11, 3, 0xffc890, 14); lamp(11, 8, 9, 2.8, 0x9cc4ff, 12); lamp(9, -13, 3, 2.4, 0xcfe2ff, 3); lamp(-14, 2, 2, 2, 0xffb070, 4);
  scene.environment = new THREE.PMREMGenerator(R).fromScene(s, .02).texture;
}
const light = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); scene.add(l); };
light(0xffd2a0, 1.5, -4, -4, 5); light(0x86b4ff, 1.1, 4, 4, 4);
const glow = new THREE.PointLight(0xffa850, 0, 6, 1.6); scene.add(glow);

function radial(stops, size = 128) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), h = size / 2, q = g.createRadialGradient(h, h, 0, h, h, h);
  stops.forEach(([p, s]) => q.addColorStop(p, s)); g.fillStyle = q; g.fillRect(0, 0, size, size); return new THREE.CanvasTexture(c);
}
const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: radial([[0, 'rgba(255,205,130,.85)'], [.18, 'rgba(255,170,80,.32)'], [1, 'rgba(255,140,40,0)']]), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); scene.add(halo);
const snow = new THREE.Mesh(new THREE.CircleGeometry(5.5, 72), new THREE.MeshBasicMaterial({ map: radial([[0, 'rgba(18,30,44,1)'], [.09, 'rgba(44,62,84,1)'], [.22, 'rgba(104,128,154,.9)'], [.5, 'rgba(58,84,108,.5)'], [1, 'rgba(20,45,60,0)']], 512), transparent: true, depthWrite: false })); snow.position.z = -1.2; scene.add(snow);
const flakes = Array.from({ length: 220 }, () => [Math.random() * 9 - 4.5, Math.random() * 9 - 4.5, Math.random() * 5.5, .25 + Math.random() * .35, Math.random() * TAU]);
const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(660), 3));
const fp = new THREE.Points(fg, new THREE.PointsMaterial({ size: .045, map: radial([[0, '#fff'], [.4, 'rgba(255,255,255,.7)'], [1, 'rgba(255,255,255,0)']], 32), transparent: true, depthWrite: false, opacity: .8 })); fp.frustumCulled = false; scene.add(fp);

// ---- planets are painted here, since their film textures are procedural
function paint(k) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 128; const g = c.getContext('2d');
  let s = 7 + k * 13; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const base = ['#9c9187', '#e3b368', '#1c56b5', '#bb4a22', '#e2b98d', '#dcb878', '#7fcdd0', '#2a57cf'][k]; g.fillStyle = base; g.fillRect(0, 0, 256, 128);
  const blob = (col, n, r, a) => { g.fillStyle = col; g.globalAlpha = a; for (let i = 0; i < n; i++) { const x = rnd() * 256, y = 14 + rnd() * 100, q = r * (.4 + rnd()); for (const o of [-256, 0, 256]) { g.beginPath(); g.ellipse(x + o, y, q * 1.6, q, rnd() * 3, 0, 7); g.fill(); } } g.globalAlpha = 1; };
  const bands = (cs) => { let y = 0; while (y < 128) { const h = 5 + rnd() * 12; g.fillStyle = cs[Math.floor(rnd() * cs.length)]; g.globalAlpha = .75; g.fillRect(0, y, 256, h); y += h; } g.globalAlpha = 1; };
  if (k === 0) blob('#5e554d', 60, 5, .5); if (k === 1) { bands(['#f1cf92', '#d59a4c', '#e8bd78']); }
  if (k === 2) { blob('#3c7d3a', 16, 13, 1); blob('#8b7d45', 8, 7, .8); blob('#ffffff', 26, 7, .6); g.fillStyle = '#fff'; g.fillRect(0, 0, 256, 9); g.fillRect(0, 119, 256, 9); }
  if (k === 3) { blob('#7c2a12', 22, 11, .55); blob('#e08a52', 14, 8, .4); g.fillStyle = '#fbeee6'; g.fillRect(0, 0, 256, 7); }
  if (k === 4) { bands(['#a8613a', '#f3dcbc', '#d79c6b', '#f8ead4', '#8d4a2b']); g.fillStyle = '#b0401f'; g.beginPath(); g.ellipse(150, 82, 17, 9, 0, 0, 7); g.fill(); }
  if (k === 5) bands(['#c89a58', '#efd7a2', '#dcb878']); if (k === 7) bands(['#2450c4', '#3a6de0', '#1c3fa8']);
  const x = new THREE.CanvasTexture(c); x.encoding = THREE.sRGBEncoding; return x;
}

const N = {}, mats = {}; let leaves = [], gift = null;
const M4 = THREE.Matrix4, tmp = new M4(), a4 = new M4(), b4 = new M4();

function assemble(g) {
  gift = g.scene;
  gift.traverse(o => { N[o.name] = o; });
  const spec = {
    'crimson enamel': { color: 0x9c0a12, metalness: .2, roughness: .22, clearcoat: 1 }, 'midnight enamel': { color: 0x0a1f58, metalness: .2, roughness: .25, clearcoat: 1 },
    'satin gold': { color: 0xffc06a, metalness: 1, roughness: .28 }, 'gold': { color: 0xffbe62, metalness: 1, roughness: .18 },
    'star inlay': { color: 0xffd08a, metalness: 1, roughness: .2, emissive: 0xffa850, emissiveIntensity: .35 }, 'sun': { color: 0xffc060, emissive: 0xffc070, emissiveIntensity: 2.2 },
    'star glass': { color: 0xffd9a0, roughness: .25, emissive: 0xffa040, emissiveIntensity: .9, flatShading: true } };
  for (const m of Object.values(spec)) { m.side = THREE.DoubleSide; for (const c of ['color', 'emissive']) if (m[c]) m[c] = new THREE.Color(m[c]).convertSRGBToLinear(); }
  gift.traverse(o => { if (!o.isMesh) return; const n = o.material.name;
    if (!mats[n]) mats[n] = spec[n] ? new THREE.MeshPhysicalMaterial(spec[n]) : n.startsWith('bulb') ? new THREE.MeshStandardMaterial({ color: 0x5a2c0c, emissive: 0xffa040, emissiveIntensity: 0, roughness: .3 }) : o.material;
    o.material = mats[n]; });
  const leafGeo = N.leaf.geometry; N.leaf.visible = false;
  const lm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: .25, roughness: .34, clearcoat: .5, side: THREE.DoubleSide });
  for (let k = 0; k < 8; k++) {
    N['petal_' + k].rotation.order = 'ZYX';
    const n = Math.round(TAU * RING(k) / .043), im = new THREE.InstancedMesh(leafGeo, lm, n * 2), info = [], col = new THREE.Color(); im.frustumCulled = false;
    for (let j = 0; j < n * 2; j++) { info.push([TAU * (j % n + (j < n ? 0 : .5)) / n, (.135 + .0105 * k) * (.88 + Math.random() * .22), Math.random() * 8 - 4, (Math.random() * 18 - 9) * rad, j < n]); col.setHSL(.39 + Math.random() * .03, .80, .19 + Math.random() * .12).convertSRGBToLinear(); im.setColorAt(j, col); }
    N['ring_' + k].add(im); leaves.push([im, info]);
    const pr = [.034, .042, .043, .039, .078, .062, .054, .053][k], ball = new THREE.Mesh(new THREE.SphereGeometry(pr * 1.012, 36, 24), new THREE.MeshPhysicalMaterial({ map: paint(k), roughness: .32, clearcoat: .8, metalness: .05 }));
    ball.rotation.x = Math.PI / 2; const holder = new THREE.Group(); holder.position.z = pr + .024; holder.add(ball); N['planet_' + k].add(holder);
  }
  scene.add(gift); $('open').disabled = false; say('Tap the bauble, or press Open the gift.');
  if (calm) { t = END; $('open').textContent = 'Close the gift'; tell(); }
}

let last = -1, lastTurn = -1;
function pose(t) {
  for (let i = 0; i < 8; i++) N['petal_' + i].rotation.set(0, 127 * rad * back(2.2 + .13 * ((i * 3) % 8), 4.6 + .13 * ((i * 3) % 8), t, .6), TAU * i / 8);
  const spin = 1 - ss(2.2, 10.9, t);
  for (let k = 0; k < 8; k++) {
    const rise = ss(7.7 + .1 * k, 10.5 + .1 * k, t), r = N['ring_' + k];
    r.position.z = .05 + rise * (.11 + .236 * (7 - k)); r.rotation.z = (lon[k] + OFF) * rad - TAU * SPIN[k] * spin;
    N['planet_' + k].position.x = RING(k) + (.15 + .008 * k) * ss(8.3 + .1 * k, 10.6 + .1 * k, t);
    if (t !== last) { const [im, info] = leaves[k], grow = 1 + .28 * rise;
      info.forEach(([a, s, jt, jy, hi], j) => { const q = RING(k) + .003;
        tmp.makeTranslation(q * Math.cos(a), q * Math.sin(a), 0).multiply(a4.makeRotationZ(a + jy)).multiply(b4.makeRotationY((90 - (hi ? 64 : 34) * rise - jt) * rad)); s *= grow; tmp.scale(new THREE.Vector3(s, s, s)); im.setMatrixAt(j, tmp); });
      im.instanceMatrix.needsUpdate = true; }
    mats['bulb_' + k].emissiveIntensity = 3 * ss(8.3 + .32 * (7 - k), 8.8 + .32 * (7 - k), t) * (calm ? 1 : 1 + .3 * Math.sin(performance.now() / 200 + k * 1.9));
  }
  const z = .08 + ss(7.6, 10.5, t) * (.16 + 1.652 + .29 - .08), star = t > 10.9 ? back(10.9, 11.75, t, 2.2) : 0;
  N.sun.position.z = z; N.rays.scale.setScalar(Math.max(.001, star)); N.rays.visible = star > 0;
  const e = ss(1, 3, t); halo.position.set(0, 0, z); halo.scale.setScalar(.75 + 1.1 * star); halo.material.opacity = e * (.55 + .3 * star); glow.position.set(0, 0, z + .15); glow.intensity = 2.2 * e;
  gift.rotation.y = .6 * rad * Math.sin(t * 38) * ss(.8, 1.4, t) * (1 - ss(1.8, 2.4, t)); last = t;
}

function view(t) {
  const a = ss(2.2, 5.3, t), b = ss(7.4, 10.8, t);
  const E = 10 + 44 * a - 44 * b, half = 1.2 + 1.45 * a, tall = 1.5 + .75 * a + .45 * b, zc = -.02 + .6 * b;
  const f = Math.tan(cam.fov * rad / 2), d = Math.max(tall * room / f, half / (f * cam.aspect)) + .4;
  const e = Math.min(80, Math.max(2, E + el)) * rad, q = (az + 14 * a) * rad;
  cam.position.set(d * Math.cos(e) * Math.cos(q), d * Math.cos(e) * Math.sin(q), zc + d * Math.sin(e)); cam.lookAt(0, 0, zc);
}

const say = s => { $('say').textContent = s; };
function tell() {
  const d = new Date(day[0], day[1] - 1, day[2]).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  say(`The planets on ${d}.`);
}
function toggle() {
  if (!gift) return;
  const opening = !(dir > 0 || (dir === 0 && t > START)); $('open').textContent = opening ? 'Close the gift' : 'Open the gift';
  if (calm) { t = opening ? END : START; dir = 0; } else dir = opening ? 1 : -1;
  if (opening) { say(''); if (calm) tell(); if (sound && !calm) { music.currentTime = Math.max(t, START); music.play().catch(() => {}); } }
  else { music.pause(); say('Tap the bauble, or press Open the gift.'); }
}
function setDate() {
  const v = $('date').value.split('-').map(Number); if (v.length !== 3 || !(v[0] >= 1800 && v[0] <= 2050)) { say('Choose a date between 1800 and 2050.'); return; }
  day = v; from = lon.map(x => ((x % 360) + 360) % 360);
  to = longitudes(...v).map((x, k) => from[k] + ((x - from[k]) % 360 + 360) % 360 + (k < 4 ? 360 : 0)); turn = calm ? 1 : 0; if (calm) lon = to.slice();
  if (t <= START && dir <= 0) toggle(); else if (dir === 0) tell();
}
$('open').addEventListener('click', toggle);
$('date').addEventListener('change', setDate);
$('sound').addEventListener('click', () => { sound = !sound; $('sound').textContent = sound ? 'Music on' : 'Music off'; $('sound').setAttribute('aria-pressed', sound); music.muted = !sound; });
canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY, az, el]; dragged = false; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => { if (!down) return; const x = e.clientX - down[0], y = e.clientY - down[1]; if (Math.hypot(x, y) > 6) dragged = true; if (dragged) { az = down[2] - x * .35; el = down[3] + y * .25; } });
canvas.addEventListener('pointerup', () => { if (down && !dragged) toggle(); down = null; });
canvas.addEventListener('pointercancel', () => { down = null; });

function size() { const b = canvas.parentElement.getBoundingClientRect(); R.setSize(b.width, b.height, false); cam.aspect = b.width / b.height;
  bars = document.querySelector('.bar').offsetHeight + 20; room = b.height / (b.height - bars); cam.setViewOffset(b.width, b.height, 0, bars / 2, b.width, b.height); }
const watch = new ResizeObserver(size); watch.observe(canvas.parentElement); size();

let seen = true; const io = new IntersectionObserver(e => { seen = e[0].isIntersecting; }); io.observe(canvas);
let then = performance.now();
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.1, (now - then) / 1000); then = now; if (!seen) return;
  if (dir) { t += dt * (dir > 0 ? 1 : -3.2); if (dir > 0 && !music.paused && music.currentTime > START && Math.abs(music.currentTime - t) > .15) t = Math.min(END, music.currentTime);
    if (t >= END) { t = END; dir = 0; tell(); } if (t <= START) { t = START; dir = 0; } }
  if (turn < 1) { turn = Math.min(1, turn + dt / 3); const x = ss(0, 1, turn); lon = from.map((f, k) => f + (to[k] - f) * x); }
  if (!down && !calm && dir === 0) az += dt * 2.2;
  const s = calm ? 0 : now / 1000, p = fg.attributes.position; flakes.forEach(([x, y, z, v, q], i) => p.setXYZ(i, x + .14 * Math.sin(s * .9 + q), y, ((z - v * s) % 5.5 + 5.5) % 5.5 - 1.2)); p.needsUpdate = true;
  if (gift) pose(t); view(t); R.render(scene, cam);
}
requestAnimationFrame(frame);
new THREE.GLTFLoader().load('gift.glb', assemble, e => { if (e.total) say(`Unwrapping… ${Math.min(100, Math.round(e.loaded / e.total * 100))}%`); else say(`Unwrapping… ${(e.loaded / 1e6).toFixed(1)} MB`); }, () => say('The gift could not load. Reload the page to try again.'));
window.giftDebug = { seek: x => { t = x; dir = 0; }, lon: () => lon };
}
