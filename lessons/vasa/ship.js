// Paper-theatre drawing of Vasa, shared by the lesson page and the video.
// Cutaway seen from the bow looking aft, so the ship's port side is on the viewer's right.
// Units: 20 = 1 metre. Origin: centreline at the waterline. y points down.
const Vasa = (() => {
  const C = { red: '#c22b20', deep: '#8d1a16', gold: '#f2b632', oak: '#8a4b22', plank: '#b8703a', pale: '#e0a568',
    ink: '#1f1613', bronze: '#4b5a3c', sail: '#fff6df', stone: '#7d8a8a', sea: '#17808a', deepSea: '#0b4a55' };
  const n = v => +v.toFixed(2);
  const cut = (d, fill, o = 4) => `<path d="${d}" transform="translate(${o} ${o * 1.3})" fill="#1f1613" opacity=".22"/><path d="${d}" fill="${fill}"/>`;

  // k widens the hull (1 = as built)
  const hullPath = (k = 1) => { const x = v => n(v * k);
    return `M0 98C${x(40)} 96 ${x(84)} 88 ${x(104)} 52C${x(116)} 30 ${x(118)} 12 ${x(117)} 0C${x(115)} -40 ${x(102)} -80 ${x(97)} -120L${x(-97)} -120C${x(-102)} -80 ${x(-115)} -40 ${x(-117)} 0C${x(-118)} 12 ${x(-116)} 30 ${x(-104)} 52C${x(-84)} 88 ${x(-40)} 96 0 98Z`; };

  const man = (x, y, i, run, dir) => {
    const coat = ['#c22b20', '#17606a', '#f2b632', '#fff6df', '#6b3a1c', '#3f6f52'][i % 6], s = Math.sin(run + i * 1.7) * 7;
    return `<g transform="translate(${n(x)} ${n(y - Math.abs(s) * .3)}) scale(${dir} 1)"><path d="M0 -13L${n(s)} 0M0 -13L${n(-s)} 0" stroke="#1f1613" stroke-width="3.2" stroke-linecap="round"/><path d="M-5 -12L-4 -25Q0 -28 4 -25L5 -12Z" fill="${coat}"/><path d="M0 -23L${n(6 + s * .4)} -17" stroke="${coat}" stroke-width="3" stroke-linecap="round"/><circle cy="-30" r="4.3" fill="#e9b48a"/><path d="M-6 -32Q0 -40 6 -32Z" fill="#1f1613"/></g>`; };

  const gun = (side, x, y, open) => `<g transform="translate(${n(side * x)} ${y}) scale(${side} 1)">` +
    `<path d="M-34 9h20l3-8h-20z" fill="${C.deep}"/><circle cx="-30" cy="10" r="4" fill="${C.ink}"/><circle cx="-16" cy="10" r="4" fill="${C.ink}"/>` +
    `<path d="M-38 -5L${open ? 16 : -6} -3V3L-38 5Z" fill="${C.bronze}"/><circle cx="-39" r="4" fill="${C.bronze}"/></g>`;
  const port = (side, x, y, open) => open
    ? `<path d="M${n(side * (x - 6))} ${y - 9}h${side * 9}v18h${-side * 9}z" fill="${C.ink}"/><path d="M${n(side * (x + 2))} ${y - 10}l${side * 17} -13" stroke="${C.red}" stroke-width="5"/>`
    : `<path d="M${n(side * x)} ${y - 11}v22" stroke="${C.red}" stroke-width="7"/>`;

  // o: heel, beam, lowerOpen, upperGuns 0-1, ballast (tonnes), men [{x,run,dir}], sail 0-1, flood (y level or null), id
  function ship(o = {}) {
    const { heel = 0, beam = 1, lowerOpen = true, upperGuns = true, ballast = 120, crew = null, sail = 1, flood = null, id = 'v', belly = 0 } = o;
    const h = hullPath(beam), b = beam;
    let s = '';
    // masts and sails
    s += cut('M-5 -100L-3 -730H3L5 -100Z', C.oak, 3);
    if (sail > 0) {
      const f = belly * 14;
      s += cut(`M-150 -520Q0 ${n(-512 - f)} 150 -520Q${n(166 + f)} -410 158 -${n(520 - 205 * sail)}Q0 ${n(-520 + 205 * sail - 26 - f)} -158 -${n(520 - 205 * sail)}Q${n(-142 + f)} -410 -150 -520Z`, C.sail, 6);
      s += cut(`M-92 -690Q0 ${n(-684 - f)} 92 -690Q${n(118 + f)} -610 138 -${n(690 - 150 * sail)}Q0 ${n(-690 + 150 * sail - 22 - f)} -138 -${n(690 - 150 * sail)}Q${n(-104 + f)} -610 -92 -690Z`, C.sail, 6);
      s += `<path d="M-50 -515V-335M50 -515V-335M-40 -685V-560M40 -685V-560" stroke="#d8c08c" stroke-width="2"/>`;
    }
    s += `<path d="M-162 -520H162M-102 -690H102" stroke="${C.oak}" stroke-width="7" stroke-linecap="round"/>`;
    s += `<path d="M${n(-96 * b)} -118L0 -560L${n(96 * b)} -118M${n(-84 * b)} -118L0 -560M${n(84 * b)} -118L0 -560" stroke="${C.ink}" stroke-width="1.6" fill="none"/>`;
    s += cut(`M3 -730h${n(46 + belly * 12)}l-14 12l14 12H3z`, '#1f6fa8', 3) + `<path d="M3 -720.500h40v5H3zM16 -730h5v24h-5z" fill="${C.gold}"/>`;
    // sterncastle with its carvings
    s += cut(`M${n(-92 * b)} -98L-78 -232Q-64 -240 -62 -262Q-34 -262 -26 -282Q0 -304 26 -282Q34 -262 62 -262Q64 -240 78 -232L${n(92 * b)} -98Z`, C.red, 6);
    s += `<path d="M-79 -226H79M-84 -178H84" stroke="${C.gold}" stroke-width="6"/><path d="M-60 -256H60" stroke="${C.gold}" stroke-width="4"/>`;
    for (const x of [-58, -29, 0, 29, 58]) s += `<path d="M${x - 9} -184v-20q9 -14 18 0v20z" fill="#ffe9a8" stroke="${C.gold}" stroke-width="3"/><path d="M${x} -210v26" stroke="${C.deep}" stroke-width="1.500"/>`;
    for (const x of [-70, -44, 44, 70]) s += `<circle cx="${x}" cy="-160" r="4" fill="${C.gold}"/><path d="M${x - 5} -154h10l-2 24h-6z" fill="${C.gold}"/>`;
    s += `<path d="M-17 -252Q-20 -238 0 -230Q20 -238 17 -252Z" fill="#1f6fa8" stroke="${C.gold}" stroke-width="3"/><path d="M0 -250v15M-5 -249l5 8l5 -8" stroke="${C.gold}" stroke-width="3" fill="none"/>`;
    s += `<path d="M-14 -268l4 -14l6 8l4 -12l4 12l6 -8l4 14z" fill="${C.gold}"/>`;
    // hull, cut open
    s += cut(h, C.oak, 6);
    s += `<clipPath id="${id}h"><path d="${h}"/></clipPath><g clip-path="url(#${id}h)"><g transform="scale(${n(.93)} .95)"><path d="${h}" fill="#5a2d14"/></g>`;
    s += `<path d="M-140 -106H140V-54H-140Z" fill="#74401d"/><path d="M-140 -54H140V-8H-140Z" fill="#673618"/>`;
    const top = 88 - ballast * .2;
    s += `<clipPath id="${id}i"><path d="${h}" transform="scale(.93 .95)"/></clipPath><g clip-path="url(#${id}i)">`;
    for (let r = 0, y = 92; y > top; r++, y -= 9) for (let x = -112; x < 116; x += 14) s += `<ellipse cx="${x + (r % 2) * 7}" cy="${y}" rx="8" ry="5.600" fill="${['#7d8a8a', '#95a2a1', '#69767a'][(x + r * 3 + 999) % 3]}"/>`;
    s += `</g>`;
    s += `<path d="M-140 -106H140M-140 -54H140M-140 -8H140" stroke="${C.pale}" stroke-width="7"/><path d="M0 -106V96" stroke="${C.oak}" stroke-width="9"/></g>`;
    s += `<path d="${h}" fill="none" stroke="${C.plank}" stroke-width="7"/><path d="M${n(-97 * b)} -120H${n(97 * b)}" stroke="#74401d" stroke-width="0"/>`;
    for (const d of [-1, 1]) {
      s += port(d, 105 * b, -76, true) + port(d, 113 * b, -30, lowerOpen);
      if (upperGuns) s += gun(d, 106 * b, -74, true);
      s += gun(d, 113 * b, -28, lowerOpen);
    }
    if (flood !== null) s += `<g clip-path="url(#${id}h)"><path transform="rotate(${n(-heel)})" d="M-300 ${n(flood)}Q-150 ${n(flood - 5)} 0 ${n(flood)}T300 ${n(flood)}V400H-300Z" fill="#3fb4bb" opacity=".8"/></g>`;
    if (crew) s += crew.map((m, i) => man(m.x, -108 - (i % 3 === 0 ? 5 : i % 3 === 1 ? 2 : 0), i, m.run, m.dir)).join('') + `<path d="M${n(-98 * b)} -112L${n(-97 * b)} -124M${n(98 * b)} -112L${n(97 * b)} -124" stroke="${C.gold}" stroke-width="7"/>`;
    return `<g transform="rotate(${n(heel)})">${s}</g>`;
  }

  // A strip of paper waves, filled down to y = bottom
  function waves(x0, x1, y, amp, len, phase, fill, bottom, op = 1) {
    let x = x0 - len * 2 + ((phase % len) + len) % len, d = `M${n(x)} ${n(y)}`;
    while (x < x1 + len) { d += `q${n(len * .5)} ${n(amp * 1.6)} ${n(len)} 0`; x += len; }
    return `<path d="${d}V${bottom}H${x0 - len * 2}Z" fill="${fill}" opacity="${op}"/>`;
  }

  // Stockholm in paper: far roofs, then the castle Tre Kronor with its round tower
  function city(x0, x1, y, far, near, castle = 330) {
    let s = '', d = '', i = 0;
    for (let x = x0; x < x1; i++) { const w = 44 + (i * 37) % 38, h = 60 + (i * 53) % 62; d += `M${x} ${y}v${-h}l${w / 2} -28l${w / 2} 28v${h}z`; if (i % 7 === 3) d += `M${x + 8} ${y - h}v-60l${w / 2 - 8} -110l${w / 2 - 8} 110v60z`; x += w - 1; }
    s += `<path d="${d}" fill="${far}"/>`;
    const c = x0 + castle; d = `M${c} ${y}v-150h260v150zM${c + 92} ${y - 140}v-130h76v130zM${c + 84} ${y - 266}h92l-16 -34h-60z`;
    s += `<path d="${d}" fill="${near}"/><path d="M${c + 130} ${y - 300}v-44" stroke="${near}" stroke-width="5"/>`;
    for (const [a, b] of [[-15, -340], [15, -340], [0, -358]]) s += `<path d="M${c + 130 + a - 9} ${y + b}l-2 -12l6 5l5 -8l5 8l6 -5l-2 12z" fill="#c22b20"/>`;
    for (let k = 0; k < 6; k++) s += `<path d="M${c + 18 + k * 42} ${y - 96}h14v26h-14z" fill="${far}"/>`;
    d = ''; i = 0;
    for (let x = c + 270; x < x1; i++) { const w = 52 + (i * 29) % 34, h = 42 + (i * 41) % 40; d += `M${x} ${y}v${-h}l${w / 2} -30l${w / 2} 30v${h}z`; x += w + ((i % 4) === 2 ? 30 : -1); }
    return s + `<path d="${d}" fill="${near}"/>`;
  }
  return { C, ship, waves, city, cut, n };
})();
