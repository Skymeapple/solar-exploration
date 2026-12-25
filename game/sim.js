// Outbound: game rules. No drawing and no DOM, so the same code runs in the page and in balance.js.
const Sim = (() => {
  const W = 960, H = 540, SHIP_X = 170, SHIP_R = 22, SLOTS = 4, WAVE_TIME = 20, DT = 1 / 60;

  // How much tougher threats get per leg, and how hard they hit on the first one.
  const HARD = { hp: 1.62, dmg: 1.25, base: 2.6 };

  // Mean distance from the Sun in AU.
  const LEGS = [
    { name: 'Moon', au: 1.0, boss: 'Dead station' },
    { name: 'Mars', au: 1.52, boss: 'Stray moonlet' },
    { name: 'Ceres', au: 2.77, boss: 'Rubble giant' },
    { name: 'Jupiter', au: 5.2, boss: 'Trojan rock' },
    { name: 'Saturn', au: 9.54, boss: 'Ring breaker' },
    { name: 'Uranus', au: 19.2, boss: 'Ice titan' },
    { name: 'Neptune', au: 30.1, boss: 'Dark comet' },
    { name: 'Pluto', au: 39.5, boss: 'Frozen twin' },
    { name: 'Eris', au: 67.9, boss: 'Outer giant' },
    { name: 'Heliopause', au: 120, boss: 'Bow shock' },
  ];

  // Each ability has three shared steps, then forks into branch A or B for three more.
  // A step is [text shown to the player, change to the stats].
  const ABILITIES = {
    pulse: {
      name: 'Pulse laser', kind: 'fire', base: { cd: 0.5, dmg: 9, shots: 1, pierce: 0, split: 0 },
      steps: [
        ['Fires at the nearest threat', s => s],
        ['+40% damage', s => { s.dmg *= 1.4; }],
        ['Fires 2 bolts', s => { s.shots = 2; }],
      ],
      A: { name: 'Splitter', steps: [
        ['Bolts split in 2 on impact', s => { s.split = 2; }],
        ['+45% damage', s => { s.dmg *= 1.45; }],
        ['Bolts split in 4', s => { s.split = 4; }]] },
      B: { name: 'Lance', steps: [
        ['Bolts pass through 3 threats', s => { s.pierce = 3; }],
        ['+60% damage', s => { s.dmg *= 1.6; }],
        ['Fires 30% faster', s => { s.cd *= 0.7; }]] },
    },
    seeker: {
      name: 'Seeker probes', kind: 'fire', base: { cd: 2.2, dmg: 26, count: 1, blast: 60 },
      steps: [
        ['Launches a homing probe that explodes', s => s],
        ['+40% damage', s => { s.dmg *= 1.4; }],
        ['Launches 2 probes', s => { s.count = 2; }],
      ],
      A: { name: 'Swarm', steps: [
        ['Launches 4 probes', s => { s.count = 4; }],
        ['Launches 25% faster', s => { s.cd *= 0.75; }],
        ['Launches 6 probes', s => { s.count = 6; }]] },
      B: { name: 'Heavy charge', steps: [
        ['+90% damage', s => { s.dmg *= 1.9; }],
        ['+60% blast radius', s => { s.blast *= 1.6; }],
        ['+70% damage', s => { s.dmg *= 1.7; }]] },
    },
    arc: {
      name: 'Solar arc', kind: 'fire', base: { cd: 1.5, dmg: 15, chain: 3, range: 400, stun: 0, boss: 1 },
      steps: [
        ['Lightning jumps across 3 threats', s => s],
        ['+40% damage', s => { s.dmg *= 1.4; }],
        ['Jumps across 5 threats', s => { s.chain = 5; }],
      ],
      A: { name: 'Storm', steps: [
        ['Strikes 35% faster', s => { s.cd *= 0.65; }],
        ['Jumps across 9 threats', s => { s.chain = 9; }],
        ['+60% damage', s => { s.dmg *= 1.6; }]] },
      B: { name: 'Overload', steps: [
        ['Stuns threats for 0.6 s', s => { s.stun = 0.6; }],
        ['Triple damage to guardians', s => { s.boss = 3; }],
        ['+70% damage', s => { s.dmg *= 1.7; }]] },
    },
    well: {
      name: 'Gravity well', kind: 'fire', base: { cd: 5, dps: 14, radius: 95, life: 3, slow: 0.5, burst: 0, xp: 1 },
      steps: [
        ['Opens a well that slows and crushes', s => s],
        ['+40% damage', s => { s.dps *= 1.4; }],
        ['+35% radius', s => { s.radius *= 1.35; }],
      ],
      A: { name: 'Singularity', steps: [
        ['Collapses for 60 damage', s => { s.burst = 60; }],
        ['+60% crush damage', s => { s.dps *= 1.6; }],
        ['Collapses for 200 damage', s => { s.burst = 200; }]] },
      B: { name: 'Slingshot', steps: [
        ['Kills inside give double data', s => { s.xp = 2; }],
        ['Opens 35% more often', s => { s.cd /= 1.35; }],
        ['Double crush damage', s => { s.dps *= 2; }]] },
    },
    drones: {
      name: 'Guard drones', kind: 'guard', base: { count: 2, dps: 60, orbit: 74, heal: 0 },
      steps: [
        ['2 drones circle and cut threats', s => s],
        ['+40% damage', s => { s.dps *= 1.4; }],
        ['3 drones', s => { s.count = 3; }],
      ],
      A: { name: 'Wide patrol', steps: [
        ['5 drones on a wider orbit', s => { s.count = 5; s.orbit = 96; }],
        ['+50% damage', s => { s.dps *= 1.5; }],
        ['7 drones', s => { s.count = 7; }]] },
      B: { name: 'Salvager', steps: [
        ['Drone kills repair 2 hull', s => { s.heal = 2; }],
        ['+60% damage', s => { s.dps *= 1.6; }],
        ['Drone kills repair 5 hull', s => { s.heal = 5; }]] },
    },
    shield: {
      name: 'Magnetic shield', kind: 'guard', base: { cap: 45, regen: 12, blast: 0, repair: 0 },
      steps: [
        ['Absorbs 45 damage, then recharges', s => s],
        ['Absorbs 80', s => { s.cap = 80; }],
        ['Recharges twice as fast', s => { s.regen *= 2; }],
      ],
      A: { name: 'Reflector', steps: [
        ['Hits release a 60-damage shockwave', s => { s.blast = 60; }],
        ['Absorbs 160', s => { s.cap = 160; }],
        ['Shockwave deals 250', s => { s.blast = 250; }]] },
      B: { name: 'Regenerator', steps: [
        ['Repairs 2 hull/s while full', s => { s.repair = 2; }],
        ['Absorbs 140', s => { s.cap = 140; }],
        ['Repairs 5 hull/s while full', s => { s.repair = 5; }]] },
    },
  };
  const MAX = 6;

  // Permanent upgrades, bought with science between flights.
  const LAB = {
    yield: { name: 'Weapon yield', text: '+12% damage', cost: 12, grow: 1.5 },
    hull: { name: 'Hull plating', text: '+15 hull', cost: 10, grow: 1.45 },
    reactor: { name: 'Reactor', text: 'Abilities fire 6% more often', cost: 16, grow: 1.6, max: 10 },
    sensors: { name: 'Sensors', text: '+8% data from kills', cost: 14, grow: 1.55, max: 10 },
    repair: { name: 'Repair bay', text: 'Repairs +6% hull after each leg', cost: 14, grow: 1.6, max: 10 },
    start: { name: 'Head start', text: '+1 upgrade at launch', cost: 40, grow: 2.6, max: 5 },
  };

  const newMeta = () => ({
    v: 1, science: 0, flights: 0, tier: 0, best: 0, wins: 0, avg: null,
    lab: Object.fromEntries(Object.keys(LAB).map(k => [k, 0])), arms: {}, log: [], run: null,
  });

  const rng = seed => () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  const ladder = (id, branch) => ABILITIES[id].steps.concat(branch ? ABILITIES[id][branch].steps : []);
  function statsOf(id, level, branch) {
    const s = { ...ABILITIES[id].base };
    ladder(id, branch).slice(0, level).forEach(step => step[1](s));
    return s;
  }
  const labCost = (meta, k) => Math.round(LAB[k].cost * LAB[k].grow ** meta.lab[k]);
  const labOpen = (meta, k) => meta.lab[k] < (LAB[k].max ?? Infinity);

  function newRun(meta, seed) {
    const L = meta.lab, maxHull = 100 + 15 * L.hull;
    const run = {
      rand: rng(seed), t: 0, leg: 0, legT: 0, boss: null, bossDone: false, over: null,
      tier: meta.tier, dmgMul: 1.12 ** L.yield, cdMul: 0.94 ** L.reactor, xpMul: 1 + 0.08 * L.sensors,
      repair: 0.1 + 0.06 * L.repair, maxHull, hull: maxHull, shield: 0, sinceHit: 9,
      y: H / 2, vy: 0, goal: H / 2, think: 0, spawnT: 1, ang: 0,
      ab: {}, order: [], cds: {}, over100: 0, xp: 0, picks: 0, queue: 1 + L.start, offer: null,
      threats: [], bolts: [], probes: [], wells: [], fx: [], dealt: {}, kills: 0, id: 0,
    };
    // A page reload resumes at the start of the current leg.
    if (meta.run) {
      const c = meta.run;
      Object.assign(run, { leg: c.leg, hull: c.hull, xp: c.xp, picks: c.picks, queue: c.queue, over100: c.over100,
        order: [...c.order], kills: c.kills, dealt: { ...c.dealt } });
      c.order.forEach(id => { run.ab[id] = { ...c.ab[id] }; refresh(run, id); });
      run.shield = run.ab.shield ? run.ab.shield.s.cap : 0;
    }
    return run;
  }
  const checkpoint = r => ({
    leg: r.leg, hull: r.hull, xp: r.xp, picks: r.picks, queue: r.queue + (r.offer ? 1 : 0), over100: r.over100,
    order: [...r.order], kills: r.kills, dealt: { ...r.dealt },
    ab: Object.fromEntries(r.order.map(id => [id, { lv: r.ab[id].lv, br: r.ab[id].br }])),
  });

  const refresh = (r, id) => { r.ab[id].s = statsOf(id, r.ab[id].lv, r.ab[id].br); r.cds[id] ??= 0.4; };
  const need = r => 6 + 3.4 * r.picks;
  const progress = r => r.over === 'won' ? LEGS.length
    : r.leg + Math.min(0.9, r.legT / WAVE_TIME * 0.7 + (r.boss ? 0.2 * (1 - r.boss.hp / r.boss.max) : 0));

  // --- upgrade offers -------------------------------------------------------
  function makeOffer(r) {
    const pool = [];
    for (const id in ABILITIES) {
      const a = r.ab[id];
      if (!a) { if (r.order.length < SLOTS) pool.push([{ id, lv: 1, br: null }]); }
      else if (a.lv === 3) pool.push([{ id, lv: 4, br: 'A' }, { id, lv: 4, br: 'B' }]);
      else if (a.lv < MAX) pool.push([{ id, lv: a.lv + 1, br: a.br }]);
    }
    // The first pick is always a weapon, so a flight can never start unarmed.
    let list = r.order.length ? pool : pool.filter(p => ABILITIES[p[0].id].kind === 'fire');
    const out = [];
    while (out.length < 3 && list.length) {
      const p = list.splice(Math.floor(r.rand() * list.length), 1)[0];
      if (out.length + p.length <= 3) out.push(...p);
    }
    if (out.length < 3) out.push({ id: 'over', lv: r.over100 + 1, br: null });
    return out;
  }
  const describe = o => o.id === 'over'
    ? { name: 'Overcharge', text: '+8% damage from everything', branch: '' }
    : { name: ABILITIES[o.id].name, text: ladder(o.id, o.br)[o.lv - 1][0], branch: o.br ? ABILITIES[o.id][o.br].name : '' };

  function choose(r, i) {
    const o = r.offer[i];
    if (o.id === 'over') r.over100++;
    else {
      if (!r.ab[o.id]) { r.ab[o.id] = {}; r.order.push(o.id); }
      Object.assign(r.ab[o.id], { lv: o.lv, br: o.br });
      refresh(r, o.id);
      if (o.id === 'shield' && o.lv === 1) r.shield = r.ab.shield.s.cap;
    }
    r.offer = null;
  }

  // The autopilot prefers finishing what it owns, follows the chosen focus, and at a fork uses what
  // earlier flights taught it: `arms` holds how much further than usual each branch has flown.
  const armValue = a => a ? Math.max(-1.5, Math.min(1.5, a.v)) + 0.6 / Math.sqrt(a.n + 1) : 0.6;
  function autoPick(r, meta, focus = 'balanced') {
    let best = 0, top = -Infinity;
    r.offer.forEach((o, i) => {
      let v = r.rand() * 0.8;
      if (o.id === 'over') v -= 1;
      else {
        const kind = ABILITIES[o.id].kind;
        v += o.lv === 1 ? 1.2 : 0.4 + o.lv * 0.15;
        if (focus === 'firepower') v += kind === 'fire' ? 1 : -0.6;
        // Survival wants one guard early; two would leave too little firepower to beat guardians.
        if (focus === 'survival' && kind === 'guard') v += r.order.some(x => x !== o.id && ABILITIES[x].kind === 'guard') ? -0.6 : 0.8;
        if (o.br) v += armValue(meta.arms[o.id + o.br]);
      }
      if (v > top) { top = v; best = i; }
    });
    return best;
  }

  // --- flight ---------------------------------------------------------------
  const scaleHp = r => HARD.hp ** r.leg * 1.9 ** r.tier;
  const scaleDmg = r => HARD.base * HARD.dmg ** r.leg * 1.35 ** r.tier;

  function addThreat(r, kind, x, y, extra) {
    const k = { rock: [16, 95, 22, 12, 1], shard: [6, 210, 12, 8, 0.8], comet: [22, 135, 18, 16, 1.6], cluster: [42, 65, 36, 22, 2.4], boss: [0, 0, 0, 0, 0] }[kind];
    const t = { id: ++r.id, kind, x, y, hp: k[0] * scaleHp(r), v: k[1] * (0.85 + r.rand() * 0.3), vy: (r.rand() - 0.5) * 30,
      r: k[2], dmg: k[3] * scaleDmg(r), xp: k[4], stun: 0, slow: 1, spin: r.rand() * 6, hit: 0, ...extra };
    t.max = t.hp; r.threats.push(t); return t;
  }
  function spawnWave(r) {
    const roll = r.rand(), y = 50 + r.rand() * (H - 100), x = W + 50;
    if (roll < 0.42 || r.leg === 0 && roll < 0.7) addThreat(r, 'rock', x, y);
    else if (roll < 0.66) for (let i = 0; i < 3; i++) addThreat(r, 'shard', x + i * 34, Math.max(30, Math.min(H - 30, y + (i - 1) * 34)));
    else if (roll < 0.84) addThreat(r, 'comet', x, y);
    else addThreat(r, 'cluster', x, y);
  }
  function hit(r, t, dmg, src) {
    if (t.hp <= 0) return;
    dmg *= r.dmgMul * (1 + 0.08 * r.over100);
    r.dealt[src] = (r.dealt[src] || 0) + Math.min(dmg, t.hp);
    t.hp -= dmg; if (src !== 'well' && src !== 'drones') t.hit = 0.08;
    if (t.hp > 0) return;
    r.kills++;
    let xp = t.xp;
    if (r.wells.some(w => w.xp > 1 && Math.hypot(w.x - t.x, w.y - t.y) < w.radius)) xp *= 2;
    r.xp += xp * r.xpMul;
    if (src === 'drones' && r.ab.drones.s.heal) r.hull = Math.min(r.maxHull, r.hull + r.ab.drones.s.heal);
    r.fx.push({ k: 'burst', x: t.x, y: t.y, r: t.r });
    if (t.kind === 'cluster') for (const d of [-1, 1]) addThreat(r, 'rock', t.x, t.y + d * 20, { vy: d * 40 });
    if (t.boss) r.bossDone = true;
  }
  const area = (r, x, y, rad, dmg, src) => {
    for (const t of [...r.threats]) if (Math.hypot(t.x - x, t.y - y) < rad + t.r) hit(r, t, dmg, src);
  };
  function hurt(r, dmg) {
    r.sinceHit = 0;
    const sh = r.ab.shield;
    if (sh && r.shield > 0) {
      const a = Math.min(dmg, r.shield); r.shield -= a; dmg -= a;
      if (sh.s.blast) { r.fx.push({ k: 'ring', x: SHIP_X, y: r.y, r: 190 }); area(r, SHIP_X, r.y, 190, sh.s.blast, 'shield'); }
    }
    if (dmg > 0) { r.hull -= dmg; r.fx.push({ k: 'hurt', n: dmg }); }
    if (r.hull <= 0) { r.hull = 0; r.over = 'lost'; r.fx.push({ k: 'burst', x: SHIP_X, y: r.y, r: 70 }); }
  }

  const nearest = (r, x, y, max, skip) => {
    let b = null, bd = max;
    for (const t of r.threats) {
      if (t.hp <= 0 || t.x > W + 10 || skip && skip.has(t.id)) continue;
      const d = Math.hypot(t.x - x, t.y - y); if (d < bd) { bd = d; b = t; }
    }
    return b;
  };

  const CAST = {
    pulse(r, s) {
      const t = nearest(r, SHIP_X, r.y, 900); if (!t) return false;
      const a = Math.atan2(t.y - r.y, t.x - t.v * t.x / 1600 - SHIP_X);
      for (let i = 0; i < s.shots; i++) bolt(r, SHIP_X + 30, r.y + (i - (s.shots - 1) / 2) * 16, a, s.dmg, s.pierce, s.split, null);
    },
    seeker(r, s) {
      if (!nearest(r, SHIP_X, r.y, 900)) return false;
      for (let i = 0; i < s.count; i++)
        r.probes.push({ x: SHIP_X, y: r.y, a: (i - (s.count - 1) / 2) * 0.6 + (i % 2 ? 0.3 : -0.3), dmg: s.dmg, blast: s.blast, life: 4 });
    },
    arc(r, s) {
      let t = nearest(r, SHIP_X, r.y, s.range); if (!t) return false;
      const pts = [[SHIP_X + 20, r.y]], seen = new Set();
      for (let i = 0; i < s.chain && t; i++) {
        pts.push([t.x, t.y]); seen.add(t.id);
        if (s.stun) t.stun = t.boss ? s.stun / 3 : s.stun;
        const { x, y } = t;
        hit(r, t, s.dmg * (t.boss ? s.boss : 1), 'arc');
        t = nearest(r, x, y, 220, seen);
      }
      r.fx.push({ k: 'arc', pts });
    },
    well(r, s) {
      let b = null, n = 0;
      for (const t of r.threats) if (t.x < W - 40 && t.x > SHIP_X + 60) {
        const c = r.threats.reduce((q, u) => q + (Math.hypot(u.x - t.x, u.y - t.y) < s.radius ? 1 + u.r / 60 : 0), 0);
        if (c > n) { n = c; b = t; }
      }
      if (!b) return false;
      r.wells.push({ x: b.x - (b.boss ? 0 : 40), y: b.y, t: 0, ...s });
    },
  };
  const bolt = (r, x, y, a, dmg, pierce, split, from) =>
    r.bolts.push({ x, y, vx: Math.cos(a) * 760, vy: Math.sin(a) * 760, a, dmg, pierce, split, seen: new Set(from ? [from] : []) });

  // Look a second ahead at nine heights, and fly to the one with the least incoming damage.
  function steer(r) {
    let best = r.goal, low = Infinity;
    const aim = nearest(r, SHIP_X, r.y, 900);
    for (let i = 0; i < 9; i++) {
      const y = 50 + i * (H - 100) / 8;
      let c = Math.abs(y - r.y) * 0.012 + Math.abs(y - H / 2) * 0.004 + (aim ? Math.abs(y - aim.y) * 0.004 : 0);
      for (const t of r.threats) {
        const dx = t.x - SHIP_X; if (dx < -30 || dx > t.v * 1.9 + 60) continue;
        const ty = t.kind === 'comet' ? t.y + (y - t.y) * 0.3 : t.y + t.vy * dx / t.v;
        const gap = Math.abs(ty - y) - t.r - SHIP_R - 10;
        if (gap < 0) c += t.dmg / 5 * (1 + 60 / (dx + 60));
      }
      if (c < low) { low = c; best = y; }
    }
    r.goal = best;
  }

  function step(r) {
    if (r.over) return;
    if (r.offer) return;
    if (r.queue > 0) { r.queue--; r.offer = makeOffer(r); return; }
    if (r.xp >= need(r)) { r.xp -= need(r); r.picks++; r.queue++; return; }
    if (r.fx.length > 300) r.fx.length = 0;
    const dt = DT; r.t += dt; r.legT += dt; r.sinceHit += dt; r.ang += dt * 3.2;

    if (r.legT < WAVE_TIME) {
      r.spawnT -= dt;
      if (r.spawnT <= 0) { spawnWave(r); r.spawnT = (1.15 - 0.045 * r.leg) * (0.7 + r.rand() * 0.6); }
    } else if (!r.boss) {
      r.boss = addThreat(r, 'boss', W + 90, H / 2, { hp: 210 * scaleHp(r), v: 90, vy: 45, r: 62, dmg: 30 * scaleDmg(r), xp: 6 + r.leg, boss: true, gun: 1.5 });
      r.fx.push({ k: 'boss' });
    }

    if ((r.think -= dt) <= 0) { r.think = 0.1; steer(r); }
    r.vy += (Math.max(-190, Math.min(190, (r.goal - r.y) * 4)) - r.vy) * Math.min(1, dt * 7);
    r.y += r.vy * dt;

    for (const id of r.order) if (CAST[id] && (r.cds[id] -= dt) <= 0)
      r.cds[id] = CAST[id](r, r.ab[id].s) === false ? 0.1 : r.ab[id].s.cd * r.cdMul;
    if (r.ab.shield) {
      const s = r.ab.shield.s;
      if (r.sinceHit > 2.5) r.shield = Math.min(s.cap, r.shield + s.regen * dt);
      if (s.repair && r.shield >= s.cap) r.hull = Math.min(r.maxHull, r.hull + s.repair * dt);
    }
    if (r.ab.drones) for (const [x, y] of dronePos(r))
      for (const t of r.threats) if (Math.hypot(t.x - x, t.y - y) < t.r + 16) hit(r, t, r.ab.drones.s.dps * dt / r.cdMul, 'drones');

    for (const w of r.wells) {
      w.t += dt;
      for (const t of r.threats) {
        const d = Math.hypot(t.x - w.x, t.y - w.y); if (d > w.radius + t.r * 0.5) continue;
        t.slow = w.slow;
        if (!t.boss) { t.x += (w.x - t.x) * dt * 0.9; t.y += (w.y - t.y) * dt * 0.9; }
        hit(r, t, w.dps * dt, 'well');
      }
      if (w.t >= w.life && w.burst) { r.fx.push({ k: 'ring', x: w.x, y: w.y, r: w.radius }); area(r, w.x, w.y, w.radius, w.burst, 'well'); }
    }
    r.wells = r.wells.filter(w => w.t < w.life);

    const fresh = [];
    for (const b of r.bolts) {
      b.x += b.vx * dt; b.y += b.vy * dt;
      for (const t of r.threats) {
        if (t.hp <= 0 || b.seen.has(t.id) || Math.hypot(t.x - b.x, t.y - b.y) > t.r + 6) continue;
        b.seen.add(t.id); hit(r, t, b.dmg, 'pulse');
        for (let i = 0; i < b.split; i++) fresh.push([b.x, b.y, b.a + (i - (b.split - 1) / 2) * 0.5, b.dmg * 0.5, 0, 0, t.id]);
        if (b.pierce-- <= 0) { b.dead = true; break; }
      }
    }
    fresh.forEach(f => bolt(r, ...f));
    r.bolts = r.bolts.filter(b => !b.dead && b.x < W + 40 && b.x > -40 && b.y > -40 && b.y < H + 40);

    for (const p of r.probes) {
      p.life -= dt;
      const t = nearest(r, p.x, p.y, 900);
      if (t) { let d = Math.atan2(t.y - p.y, t.x - p.x) - p.a; d = Math.atan2(Math.sin(d), Math.cos(d)); p.a += Math.max(-6 * dt, Math.min(6 * dt, d)); }
      p.x += Math.cos(p.a) * 420 * dt; p.y += Math.sin(p.a) * 420 * dt;
      if (t && Math.hypot(t.x - p.x, t.y - p.y) < t.r + 10) {
        p.life = 0; r.fx.push({ k: 'blast', x: p.x, y: p.y, r: p.blast }); area(r, p.x, p.y, p.blast, p.dmg, 'seeker');
      }
    }
    r.probes = r.probes.filter(p => p.life > 0);

    for (const t of [...r.threats]) {
      if (t.hp <= 0) continue;
      t.hit -= dt; t.spin += dt;
      if (t.stun > 0) { t.stun -= dt; continue; }
      const v = t.slow; t.slow = 1;
      if (t.boss) {
        if (t.x > 770) t.x -= t.v * dt * v;
        t.y += t.vy * dt * v; if (t.y < 110 && t.vy < 0 || t.y > H - 110 && t.vy > 0) t.vy *= -1;
        if ((t.gun -= dt * v) <= 0) {
          // Guardians fire faster and harder over time, so a flight that cannot beat one still ends.
          t.gun = Math.max(0.35, 1.5 - (r.legT - WAVE_TIME) * 0.02);
          const s = addThreat(r, r.leg > 3 && r.rand() < 0.35 ? 'comet' : 'shard', t.x - 50, t.y);
          s.vy = (r.y - t.y) / ((t.x - SHIP_X) / s.v); s.xp = 0.2;
          s.dmg *= 1 + Math.max(0, r.legT - WAVE_TIME - 25) * 0.06;
        }
        continue;
      }
      if (t.kind === 'comet') t.vy += (Math.sign(r.y - t.y) * 75 - t.vy) * dt * 1.6;
      t.x -= t.v * dt * v; t.y += t.vy * dt * v;
      if (t.kind !== 'shard' && (t.y < t.r && t.vy < 0 || t.y > H - t.r && t.vy > 0)) t.vy *= -1;
      if (Math.hypot(t.x - SHIP_X, t.y - r.y) < t.r + SHIP_R) { t.hp = 0; r.fx.push({ k: 'burst', x: t.x, y: t.y, r: t.r }); hurt(r, t.dmg); if (r.over) return; }
    }
    r.threats = r.threats.filter(t => t.hp > 0 && t.x > -80);

    if (r.bossDone) {
      r.bossDone = false; r.boss = null; r.legT = 0; r.spawnT = 1.5; r.leg++;
      if (r.leg === LEGS.length) { r.over = 'won'; return; }
      r.hull = Math.min(r.maxHull, r.hull + r.maxHull * r.repair);
      r.fx.push({ k: 'leg' });
    }
  }
  const dronePos = r => {
    const s = r.ab.drones.s;
    return Array.from({ length: s.count }, (_, i) => { const a = r.ang + i * 2 * Math.PI / s.count; return [SHIP_X + Math.cos(a) * s.orbit, r.y + Math.sin(a) * s.orbit]; });
  };

  // --- between flights ------------------------------------------------------
  const scienceFor = r => {
    let n = 6 * progress(r);
    for (let i = 0; i < Math.min(r.leg, LEGS.length); i++) n += 5 * 1.3 ** i;
    return Math.round(n * 1.5 ** r.tier);
  };
  function finish(r, meta) {
    const p = progress(r), sci = scienceFor(r), usual = meta.avg ?? p;
    for (const id of r.order) if (r.ab[id].br) {
      const a = meta.arms[id + r.ab[id].br] ??= { n: 0, v: 0 };
      a.n++; a.v += (p - usual - a.v) / Math.min(a.n, 12);
    }
    meta.avg = usual + (p - usual) * 0.3;
    meta.science += sci; meta.flights++; meta.run = null;
    meta.log.push({ n: meta.flights, p: +p.toFixed(2), tier: r.tier, sci }); if (meta.log.length > 24) meta.log.shift();
    if (r.tier >= (meta.bestTier ?? 0)) { meta.best = r.tier > (meta.bestTier ?? 0) ? p : Math.max(meta.best, p); meta.bestTier = r.tier; }
    if (r.over === 'won') { meta.wins++; meta.tier++; meta.avg = null; }
    return sci;
  }
  function buy(meta, k) {
    const c = labCost(meta, k); if (!labOpen(meta, k) || meta.science < c) return false;
    meta.science -= c; meta.lab[k]++; return true;
  }
  function autoBuy(meta) {
    const got = [];
    for (;;) {
      const k = Object.keys(LAB).filter(k => labOpen(meta, k)).sort((a, b) => labCost(meta, a) - labCost(meta, b))[0];
      if (!buy(meta, k)) return got; got.push(k);
    }
  }

  return { HARD, W, H, SHIP_X, SLOTS, MAX, DT, WAVE_TIME, LEGS, ABILITIES, LAB, newMeta, newRun, checkpoint, step, choose, autoPick,
    describe, ladder, statsOf, need, progress, dronePos, finish, scienceFor, buy, autoBuy, labCost, labOpen, armValue };
})();
if (typeof module !== 'undefined') module.exports = Sim;
