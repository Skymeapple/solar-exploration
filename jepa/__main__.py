"""python3 -m jepa verify | faults | certify | evolve | status      (run from the repository root)

  verify    examine the shipped model on unseen data; exit 1 unless every hard gate passes
  faults    plant known defects and require the battery to reject each one
  certify   retrain the shipped recipe on new seeds and examine every copy
  evolve    look for a better recipe and promote it only on confirmed evidence
  status    show the current version and its history
"""
import argparse, csv, importlib, sys
import numpy as np
from . import evolve, faults, gates, model, world

RESULTS = world.ROOT / "results"


def show(gs, ds=()):
    for g in gs: print(f"  {'pass' if g.ok else 'FAIL'}  {g.id}  {g.what}: {g.value:.4g}   [{g.op} {g.limit:g}]")
    for d in ds: print(f"  info  {d.id}  {d.what}: {d.value:.4g}")


def write(name, head, rows):
    with (RESULTS / name).open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)


def verify(a):
    stale, moved = False, []
    if a.adapter:
        mod, fn = a.adapter.split(":"); sys.path.insert(0, ""); ad = getattr(importlib.import_module(mod), fn)()
        print(f"external model {a.adapter}")
    else:
        card, ad = evolve.champion(); stale = card["battery"] != evolve.battery_hash()
        moved = [] if stale else evolve.replay(ad, card)
        print(f"model v{card['version']} ({card['status']}), training seed {card['train_seed']}")
    bad = []
    for s in range(a.seed, a.seed + a.repeats):
        g, d = gates.run(ad, s); print(f"\nexamination seed {s}"); show(g, d); bad += gates.failed(g)
    print(f"\n{'FAILED: ' + ', '.join(sorted(set(bad))) if bad else 'all hard gates passed'}")
    if stale: print("STALE: the gates changed since this model was certified; run  python3 -m jepa certify")
    if moved: print("CHANGED: the model no longer reproduces its certified values: " + ", ".join(moved))
    return bool(bad or stale or moved)


def cmd_faults(a):
    card, shipped = evolve.champion(); c = model.Config.load(card["config"]); s = a.seed
    names = list(faults.TRAINED); jobs = [(c, s), (c, s + 1)] + [(c.replace(**faults.TRAINED[n][1]), s) for n in names]
    (ref, other, *rs) = evolve.train_many(jobs)
    A, B = (model.Adapter(evolve._net(r)) for r in (ref, other))
    rows, healthy = [], ref
    def row(name, why, gs, ds, loss=None):
        f = gates.failed(gs); dv = {d.id: d.value for d in ds}
        rows.append([name, why, " ".join(f), "" if loss is None else f"{loss:.3g}", f"{dv['d1']:.1f}", f"{dv['d2']:.2f}", f"{dv['d3']:.2g}"])
        print(f"  {'caught' if f else 'MISSED' if name != 'sound model' else 'clean '}  {name}: {' '.join(f) or '-'}"
              f"   (loss {rows[-1][3] or 'n/a'}, rank {rows[-1][4]}, SIGReg {rows[-1][5]}, latent error {rows[-1][6]})")
    row("sound model", "no defect", ref["gates"], ref["diag"], ref["log"]["pred_loss"])
    for n, r in zip(names, rs): row(n, faults.TRAINED[n][0], r["gates"], r["diag"], r["log"]["pred_loss"])
    for n, (why, f) in faults.WRAPPED.items(): row(n, why, *gates.run(f(A, B), s))
    write("jepa_faults.csv", ["fault", "description", "gates_failed", "training_loss", "effective_rank", "sigreg", "latent_error"], rows)
    print("\nburn-scale error on the shipped model: noticed by the gates / by replay of its certified values")
    for x in (0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3):
        w = faults.Wrap(shipped, pred=lambda z, u: shipped.predict(z, (1 + x) * u))
        print(f"  {x:.0%}: {' '.join(gates.failed(gates.run(w, s)[0])) or '-'} / {' '.join(evolve.replay(w, card)) or '-'}")
    missed = [r[0] for r in rows[1:] if not r[2]]; dirty = bool(rows[0][2])
    print(f"\n{len(rows) - 1 - len(missed)} of {len(rows) - 1} planted faults caught; sound model {'WRONGLY REJECTED' if dirty else 'accepted'}")
    return bool(missed or dirty)


def certify(a):
    import json
    card, ad = evolve.champion(); c = model.Config.load(card["config"])
    rs = evolve.train_many([(c, s) for s in range(a.seed, a.seed + a.repeats)])
    write("jepa_certificate.csv", ["seed", "score_au", "failed", *gates.SPEC, *gates.DIAG],
          [[r["seed"], f"{r['score']:.4g}", " ".join(gates.failed(r["gates"])), *(f"{g.value:.4g}" for g in r["gates"] + r["diag"])] for r in rs])
    for i, g in enumerate(rs[0]["gates"]):
        v = [r["gates"][i].value for r in rs]; n = sum(r["gates"][i].ok for r in rs)
        print(f"  {n}/{len(rs)}  {g.id}  {g.what}: median {np.median(v):.4g}, worst {(max if g.op == '<' else min)(v):.4g}  [{g.op} {g.limit:g}]")
    ok = sum(not gates.failed(r["gates"]) for r in rs)
    print(f"\n{ok} of {len(rs)} retrained copies pass every hard gate")
    if ok == len(rs):
        card.update(status="released", battery=evolve.battery_hash(), reference=evolve.reference(ad))
    else: card.update(status="candidate")
    card["certified"] = dict(seeds=[r["seed"] for r in rs], passing=ok)
    (evolve.HOME / "champion.json").write_text(json.dumps(card, indent=1) + "\n")
    return ok < len(rs)


def status(a):
    card, _ = evolve.champion(); print(f"v{card['version']} {card['status']}: {card['score_au']} AU median error after 120 days\n")
    for e in evolve.ledger():
        print(f"  gen {e['gen']}: {e['change']} -> {e['decision']}" + (f" ({e['confirm_change']:+.1%}, p={e['p']}, needed {e['alpha']})" if "p" in e else ""))
    return False


def main():
    p = argparse.ArgumentParser(prog="jepa", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="cmd", required=True)
    v = q.add_parser("verify"); v.add_argument("--seed", type=int, default=500); v.add_argument("--repeats", type=int, default=1)
    v.add_argument("--adapter", metavar="MODULE:FACTORY", help="examine your own model instead")
    f = q.add_parser("faults"); f.add_argument("--seed", type=int, default=700)
    c = q.add_parser("certify"); c.add_argument("--seed", type=int, default=950); c.add_argument("--repeats", type=int, default=8)
    e = q.add_parser("evolve"); e.add_argument("-n", "--generations", type=int, default=3)
    q.add_parser("status")
    a = p.parse_args()
    run = dict(verify=verify, faults=cmd_faults, certify=certify, status=status,
               evolve=lambda a: bool(evolve.evolve(a.generations, say=lambda m: print(m, flush=True))))[a.cmd]
    sys.exit(int(run(a)))


if __name__ == "__main__": main()
