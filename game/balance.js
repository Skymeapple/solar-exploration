// Plays whole careers without a screen and checks that the game is sound and fairly paced.
// Careers are independent, so they are shared out over the CPU cores.
// Usage: node game/balance.js [careers] [hp dmg base]   (the last three try other difficulty values)
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');
const Sim = require('./sim.js');
const N = +process.argv[2] || 24, CAP = 60;
['hp', 'dmg', 'base'].forEach((k, i) => { if (process.argv[3 + i]) Sim.HARD[k] = +process.argv[3 + i]; });
const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
const median = a => [...a].sort((x, y) => x - y)[a.length >> 1];
let failed = 0;
const check = (name, ok, detail) => { console.log(`${ok ? 'pass' : 'FAIL'}  ${name}: ${detail}`); if (!ok) failed++; };

function fly(meta, seed, focus) {
  const r = Sim.newRun(meta, seed);
  let steps = 0;
  while (!r.over && steps++ < 60 * 60 * 40) { Sim.step(r); if (r.offer) Sim.choose(r, Sim.autoPick(r, meta, focus)); }
  return r;
}
function career(seed, focus, buying = true) {
  const meta = Sim.newMeta(), runs = [];
  while (runs.length < CAP && !meta.wins) {
    const r = fly(meta, seed * 1000 + runs.length, focus);
    runs.push({ p: Sim.progress(r), t: r.t, over: r.over });
    Sim.finish(r, meta); if (buying) Sim.autoBuy(meta);
  }
  return { wins: meta.wins, runs };
}

// One mid-career ship that starts with a finished ability, so only the branch differs.
function branch(id, br, seed) {
  const meta = Sim.newMeta(); Object.assign(meta.lab, { yield: 4, hull: 4, reactor: 2 });
  meta.run = { leg: 0, hull: 160, xp: 0, picks: 0, queue: 1, over100: 0, order: id === 'pulse' ? [id] : ['pulse', id], kills: 0, dealt: {},
    ab: { pulse: { lv: 2, br: null }, [id]: { lv: 6, br } } };
  return Sim.progress(fly(meta, seed));
}
const JOBS = { career, branch };

function runAll(jobs) {
  const out = []; let next = 0, done = 0;
  return new Promise((resolve, reject) => {
    for (let i = 0; i < Math.min(jobs.length, require('os').availableParallelism()); i++) {
      const w = new Worker(__filename, { argv: process.argv.slice(2) });
      const feed = () => next < jobs.length ? w.postMessage([next, jobs[next++]]) : w.terminate();
      w.on('message', ([k, v]) => { out[k] = v; if (++done === jobs.length) resolve(out); feed(); });
      w.on('error', reject); feed();
    }
  });
}

async function main() {
  const a = fly(Sim.newMeta(), 7), b = fly(Sim.newMeta(), 7);
  check('same seed, same flight', a.t === b.t && a.kills === b.kills, `${a.t.toFixed(2)} s, ${a.kills} kills`);

  const seq = n => Array.from({ length: n }, (_, i) => i + 1), focuses = ['balanced', 'firepower', 'survival'];
  const forks = Object.keys(Sim.ABILITIES).flatMap(id => ['A', 'B'].map(br => [id, br]));
  const jobs = [
    ...focuses.flatMap(f => seq(N).map(s => ['career', s, f])),
    ...seq(6).map(s => ['career', s, 'balanced', false]),
    ...forks.flatMap(f => seq(N).map(s => ['branch', ...f, 5000 + s])),
  ];
  const res = await runAll(jobs), all = res.slice(0, 3 * N), idle = res.slice(3 * N, 3 * N + 6), forkRes = res.slice(3 * N + 6);

  focuses.forEach((f, i) => {
    const cs = all.slice(i * N, i * N + N), wins = cs.filter(c => c.wins).length, len = cs.map(c => c.runs.length);
    check(`${f}: every career reaches the heliopause`, wins === N, `${wins}/${N}`);
    check(`${f}: median first win on flight 8-25`, median(len) >= 8 && median(len) <= 25, `${median(len)}, range ${Math.min(...len)}-${Math.max(...len)}`);
  });
  const runs = all.flatMap(c => c.runs);
  check('every flight ends', runs.concat(idle.flatMap(c => c.runs)).every(r => r.over), `${runs.length} flights`);
  const first = all.map(c => c.runs[0].p);
  check('first flight ends between legs 1 and 5', mean(first) > 1 && mean(first) < 5, `mean ${mean(first).toFixed(2)}`);
  const gain = all.map(c => mean(c.runs.slice(-3).map(r => r.p)) - mean(c.runs.slice(0, 3).map(r => r.p)));
  check('later flights go further', gain.every(d => d > 0), `last three beat first three by ${mean(gain).toFixed(1)} legs`);
  const lucky = idle.filter(c => c.wins).length;
  check('lab upgrades are needed to win', lucky <= 1, `${lucky}/6 careers win without them in ${CAP} flights`);
  const strength = forks.map((f, i) => mean(forkRes.slice(i * N, i * N + N)));
  check('no branch is a trap', Math.min(...strength) > 0.6 * mean(strength), `weakest ${Math.min(...strength).toFixed(1)}, mean ${mean(strength).toFixed(1)} legs`);

  console.log('\nAverage distance by flight:', seq(20).map(i => { const v = all.map(c => c.runs[i - 1]).filter(Boolean); return v.length ? mean(v.map(r => r.p)).toFixed(1) : '-'; }).join(' '));
  console.log('Average flight:', (mean(runs.map(r => r.t)) / 60).toFixed(1), 'min; winning flight:', (mean(runs.filter(r => r.over === 'won').map(r => r.t)) / 60).toFixed(1), 'min');
  console.log('\nBranch strength (legs reached by a mid-career ship starting with the finished ability):');
  forks.forEach(([id, br], i) => console.log(`  ${Sim.ABILITIES[id].name.padEnd(16)}${Sim.ABILITIES[id][br].name.padEnd(14)}${strength[i].toFixed(2)}`));
  process.exit(failed ? 1 : 0);
}
if (isMainThread) main();
else parentPort.on('message', ([k, [job, ...args]]) => parentPort.postMessage([k, JOBS[job](...args)]));
