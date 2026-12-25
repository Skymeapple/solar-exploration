"""Champion and challenger: propose, screen, confirm on fresh worlds, promote, record.

The simulator supplies unlimited unseen data, so every confirmation uses seeds never used before.
That, plus a significance budget that shrinks each time it is spent, is what stops an automated
loop from promoting its own luck.
"""
import hashlib, json, math, os, pathlib, pickle, time
from multiprocessing import get_context
import numpy as np
from . import gates, model, world

HOME = pathlib.Path(__file__).parent / "registry"
CACHE = world.ROOT / ".jepa_cache"
ALPHA, SCREEN, CONFIRM = 0.05, 2, 6
MIN_GAIN = 0.05                                   # do not churn versions for less than 5%
GRID = dict(lam=(0.003, 0.01, 0.03, 0.1, 0.3), rollout=(1, 2, 4, 8), width=(128, 256), zdim=(8, 16, 32),
            residual=(False, True), inverse=(0.0, 0.1), pair=(False, True))


def digest(*files):
    h = hashlib.sha256()
    for f in files: h.update((pathlib.Path(__file__).parent / f).read_bytes())
    return h.hexdigest()[:16]


def battery_hash(): return digest("world.py", "gates.py")   # changing the exam voids old certificates


def _job(j):
    """Train and examine one recipe. Cached by code, recipe and seed, so interrupted runs resume."""
    c, seed = j
    key = hashlib.sha256(repr((digest("world.py", "gates.py", "model.py"), sorted(vars(c).items()), seed)).encode()).hexdigest()[:24]
    f = CACHE / f"{key}.pkl"                      # local files written by this program only
    if f.exists(): return pickle.loads(f.read_bytes())
    ad, log = model.train(c, seed); g, d = gates.run(ad, seed)
    out = dict(config=c, seed=seed, log=log, gates=g, diag=d, score=gates.score(ad, seed), state=ad.net.state_dict())
    CACHE.mkdir(exist_ok=True); tmp = f.with_suffix(f".{os.getpid()}"); tmp.write_bytes(pickle.dumps(out)); tmp.replace(f)
    return out


def train_many(jobs, workers=None):
    with get_context("spawn").Pool(min(workers or os.cpu_count(), len(jobs))) as p: return p.map(_job, jobs, chunksize=1)


def neighbours(c):
    """Every recipe one notch away on one knob."""
    out = {}
    for k, vals in GRID.items():
        i = vals.index(getattr(c, k))
        for j in (i - 1, i + 1):
            if 0 <= j < len(vals): out[f"{k} {vals[i]} -> {vals[j]}"] = {k: vals[j]}
    return out


def alpha_at(k): return ALPHA * 6 / (math.pi ** 2 * k ** 2)     # sums to ALPHA over all k


def decide(old, new, alpha):
    """Paired one-sided t-test on log error. Returns (promote, relative change, p)."""
    from scipy import stats
    d = np.log(np.asarray(new)) - np.log(np.asarray(old))
    change = float(np.exp(d.mean()) - 1)
    p = float(stats.ttest_1samp(d, 0, alternative="less").pvalue) if d.std() > 0 else 1.0
    return bool(p < alpha and change < -MIN_GAIN), change, p


def gate_check(old, new):
    """Reason to refuse a challenger that predicts better, or '' if there is none.

    A released champion is protected: the challenger must pass every hard gate on at least as many seeds.
    A candidate that is itself failing gates only has to be overtaken in total distance from the limits,
    otherwise one marginal gate could veto every route to a releasable model.
    """
    clean = lambda rs: sum(not gates.failed(r["gates"]) for r in rs)
    gap = lambda rs: float(np.mean([sum(g.shortfall for g in r["gates"]) for r in rs]))
    if clean(new) < clean(old): return f"passes all gates on {clean(new)} seeds, champion on {clean(old)}"
    if clean(old) < len(old) and gap(new) > gap(old): return f"further from the gate limits ({gap(new):.2f} against {gap(old):.2f})"
    return ""


def read(name, default=None):
    f = HOME / name; return json.loads(f.read_text()) if f.exists() else default


def record(entry):
    with (HOME / "ledger.jsonl").open("a") as fh: fh.write(json.dumps(entry) + "\n")


def ledger():
    f = HOME / "ledger.jsonl"; return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []


def install(version, runs, note):
    """The first confirmation seed ships, not the best one: picking the luckiest would overstate the result."""
    r = runs[0]; ad = model.Adapter(_net(r)); model.save(ad, HOME / "champion.npz")
    released = all(not gates.failed(x["gates"]) for x in runs)
    card = dict(version=version, status="released" if released else "candidate", note=note, config=vars(r["config"]),
                train_seed=r["seed"], battery=battery_hash(), weights=_sha(HOME / "champion.npz"),
                seeds_tested=[x["seed"] for x in runs], seeds_passing_all=sum(not gates.failed(x["gates"]) for x in runs),
                reference=reference(ad), score_au=round(float(np.exp(np.mean([np.log(x["score"]) for x in runs]))), 5),
                gates={g.id: dict(median=float(f"{np.median(v):.4g}"), worst=float(f"{(max if g.op == '<' else min)(v):.4g}"),
                                  limit=f"{g.op} {g.limit:g}") for i, g in enumerate(r["gates"])
                       for v in [[x["gates"][i].value for x in runs]]})
    (HOME / "champion.json").write_text(json.dumps(card, indent=1) + "\n")
    return card


REPLAY = ("I1", "I2", "D1", "D3", "A1", "A2", "P1", "P2", "T1")       # smooth quantities, safe across machines


def reference(ad, seed=1):
    """Gate values on one fixed data set, stored with the model at certification."""
    return dict(seed=seed, values={g.id: float(f"{g.value:.6g}") for g in gates.run(ad, seed)[0] if g.id in REPLAY})


def replay(ad, card):
    """Gates allow a margin; the shipped file should show none. Returns the values that moved by over 1%."""
    ref = card["reference"]; now = reference(ad, ref["seed"])["values"]
    return [k for k, v in ref["values"].items() if abs(now[k] - v) > 0.01 * abs(v) + 1e-5]


def _net(r):
    n = model.JEPA(r["config"]); n.load_state_dict(r["state"]); return n


def _sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def champion():
    """Load the shipped model, refusing weights that differ from the ones that were examined."""
    card = read("champion.json")
    if card is None: raise SystemExit("no champion yet: run  python3 -m jepa evolve")
    if _sha(HOME / "champion.npz") != card["weights"]: raise SystemExit("champion.npz does not match its certificate")
    return card, model.load(model.Config.load(card["config"]), HOME / "champion.npz")


def fresh(k, n, base): return [base + 100 * k + i for i in range(n)]


def evolve(generations, patience=2, say=print):
    HOME.mkdir(exist_ok=True); L = ledger(); k = max((e["gen"] for e in L), default=0)
    if read("champion.json") is None:
        c = model.Config(); runs = train_many([(c, s) for s in fresh(0, CONFIRM, 20_000)])
        card = install(1, runs, "LeWorldModel-style baseline")
        record(dict(gen=0, change="baseline", decision="installed", score=card["score_au"], status=card["status"], passing=card["seeds_passing_all"]))
        say(f"v1 baseline: {card['score_au']:.4f} AU, {card['status']}")
    misses = 0
    for _ in range(generations):
        k += 1; card = read("champion.json"); c = model.Config.load(card["config"]); t0 = time.time()
        tried = {tuple(sorted(e["delta"].items())) for e in L if e.get("from") == card["version"]}
        cand = {n: d for n, d in neighbours(c).items() if tuple(sorted(d.items())) not in tried}
        if not cand: say("every neighbour has been tried"); break
        seeds = fresh(k, SCREEN, 30_000)
        def screen(cs):
            rs = train_many([(x, s) for x in cs for s in seeds])
            return [np.log([r["score"] for r in rs[i * SCREEN:(i + 1) * SCREEN]]) for i in range(len(cs))]
        base, *rest = screen([c] + [c.replace(**d) for d in cand.values()])
        gain = {n: float((x - base).mean()) for n, x in zip(cand, rest)}
        good = sorted((n for n in gain if gain[n] < 0), key=gain.get); merged = {}
        for n in good[:3]:
            if not set(cand[n]) & set(merged): merged.update(cand[n])
        if len(merged) > 1 and tuple(sorted(merged.items())) not in tried:
            n = " + ".join(m for m in good[:3] if all(merged[a] == b for a, b in cand[m].items()))
            cand[n] = merged; gain[n] = float((screen([c.replace(**merged)])[0] - base).mean())
        best = min(gain, key=gain.get)
        entry = {"gen": k, "from": card["version"], "change": best, "delta": cand[best],
                 "screen": {n: round(math.exp(g) - 1, 3) for n, g in sorted(gain.items(), key=lambda x: x[1])}}
        if gain[best] > math.log(1 - MIN_GAIN):
            entry.update(delta={}, decision="stop: nothing screened better"); record(entry); L.append(entry)
            say(f"gen {k}: nothing screened better ({best}, {entry['screen'][best]:+.1%})"); break
        seeds = fresh(k, CONFIRM, 20_000)
        rs = train_many([(x, s) for x in (c, c.replace(**cand[best])) for s in seeds]); old, new = rs[:CONFIRM], rs[CONFIRM:]
        ok, change, p = decide([r["score"] for r in old], [r["score"] for r in new], alpha_at(k)); veto = gate_check(old, new)
        entry.update(confirm_change=round(change, 4), p=float(f"{p:.3g}"), alpha=float(f"{alpha_at(k):.3g}"), veto=veto,
                     decision="promoted" if ok and not veto else "rejected")
        if ok and not veto:
            card = install(card["version"] + 1, new, best); entry.update(version=card["version"], score=card["score_au"], status=card["status"], passing=card["seeds_passing_all"]); misses = 0
        else: misses += 1
        record(entry); L.append(entry)
        say(f"gen {k}: {best}: {change:+.1%}, p={p:.2g} (needs {alpha_at(k):.2g}), gates: {veto or 'no objection'} -> {entry['decision']}"
            f"{' v%d %s' % (card['version'], card['status']) if entry['decision'] == 'promoted' else ''}  [{time.time() - t0:.0f} s]")
        if misses >= patience: break
