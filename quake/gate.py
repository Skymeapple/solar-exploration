"""The gate: the only place a verdict is issued.

Experiment scripts write evidence (a measured number, a reference number, a tolerance fixed in the source
before the run, and a named comparator) to results/evidence_*.json. They never say whether a claim passed.
This file recomputes each residual and issues CONFIRMED / REFUTED / INCONCLUSIVE, keeping three evidence
classes apart:

  machine_checked  simulator output against a closed-form law or against itself (convergence)
  proxy_measured   a measurement on the earthquake catalog or velocity model against a named comparator
  simulation_trend a trend across simulations against a qualitative expectation from theory
  sim_vs_obs       a simulated trend against an observed one (the weakest class: both sides are models
                   of the Earth, and agreement does not prove the mechanism)

Exit status is non-zero only if a claim in the `code` group fails: a refuted hypothesis about the Earth is
a result, a failed code check is a defect.
"""
import glob, json, math, sys
import pandas as pd

CLASS = {"residual": "machine_checked", "proxy": "proxy_measured", "sim_vs_obs": "sim_vs_obs", "sim_trend": "simulation_trend"}

def verdict(e):
    m, r, tol = e["measured"], e["reference"], e["tol"]
    if any(isinstance(x, float) and math.isnan(x) for x in (m, r)) or e.get("n", 1) < e.get("n_min", 0):
        return "INCONCLUSIVE", float("nan")
    mode = e.get("mode", "rel")
    if mode == "rel":   res = abs(m - r) / abs(r); ok = res <= tol
    elif mode == "abs": res = abs(m - r);          ok = res <= tol
    elif mode == "gt":  res = m - r;               ok = res > tol      # measured exceeds reference by more than tol
    elif mode == "lt":  res = r - m;               ok = res > -tol     # measured below reference + tol
    else: raise ValueError(mode)
    se = e.get("se")                              # a one-sided claim within 2 standard errors of its threshold is not settled
    margin = res - tol if mode == "gt" else res + tol
    if se is not None and mode in ("gt", "lt") and abs(margin) < 2 * se:
        return "INCONCLUSIVE", res
    return ("CONFIRMED" if ok else "REFUTED"), res

if __name__ == "__main__":
    rows = []
    for f in sorted(glob.glob("results/evidence_*.json")):
        group = f.split("evidence_")[1][:-5]
        for e in json.load(open(f)):
            v, res = verdict(e)
            rows.append(dict(id=e["id"], group=group, evidence_class=CLASS[e["kind"]], verdict=v, measured=e["measured"],
                             reference=e["reference"], residual=res, tol=e["tol"], se=e.get("se", float("nan")), mode=e.get("mode", "rel"),
                             comparator=e["comparator"], claim=e["claim"]))
    led = pd.DataFrame(rows)
    led.to_csv("results/ledger.csv", index=False, float_format="%.6g")
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
    print(led[["id", "evidence_class", "verdict", "measured", "reference", "tol", "mode", "claim"]].to_string(index=False))
    print("\n" + led.groupby(["evidence_class", "verdict"]).size().to_string())
    bad = led[(led.group == "code") & (led.verdict != "CONFIRMED")]
    sys.exit(1 if len(bad) else 0)
