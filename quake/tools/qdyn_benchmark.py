"""QDYN's own Tse & Rice (1986) regression test compares time series point by point at 1e-4, which a
different compiler or platform fails through event-timing drift. This re-runs that test in this build and
reports the physically meaningful differences: event times and peak slip rates against the frozen
benchmark shipped with QDYN. Writes results/evidence_qdyn.json for the gate.
"""
import json, os, sys, runpy
import numpy as np
EXT = os.environ.get("QUAKE_EXT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ext"))
here = os.path.abspath(os.path.dirname(__file__))
test = os.path.join(EXT, "qdyn", "test"); os.chdir(test); sys.path[:0] = [test, os.path.join(EXT, "qdyn", "src")]
src = open("test_suite.py").read().split("t0 = time()")[0]          # settings only, no runs
ns = {"__file__": os.path.join(test, "test_suite.py")}; exec(src, ns)
p = ns["qdyn"](); p.settings(ns["set_dict"])
t = ns["TestTseRice"](p); t.import_results(); t.run_test()
YR = 3600 * 24 * 365.0

def peaks(tt, lv):
    """Times and heights of slip-rate maxima above 1 mm/s."""
    i = np.where((lv[1:-1] > lv[:-2]) & (lv[1:-1] >= lv[2:]) & (lv[1:-1] > -3))[0] + 1
    keep = [i[0]] if len(i) else []
    for k in i[1:]:
        if tt[k] - tt[keep[-1]] > 0.1 * YR: keep.append(k)
        elif lv[k] > lv[keep[-1]]: keep[-1] = k
    return tt[keep] / YR, lv[keep]

tb, vb = peaks(t.frozen_results["RSF"]["t"], t.frozen_results["RSF"]["var2"])
tr, vr = peaks(t.test_results["RSF"]["t"], t.test_results["RSF"]["var2"])
print("benchmark event times [yr]:", np.round(tb, 3)); print("this build              :", np.round(tr, 3))
n = min(len(tb), len(tr))
E = [dict(id="Q1", claim="QDYN Tse & Rice benchmark: same number of earthquakes in 500 yr as the frozen reference",
          measured=float(len(tr)), reference=float(len(tb)), tol=0.5, mode="abs", kind="residual",
          comparator="frozen results shipped with QDYN (commit 5ba3c6b)"),
     dict(id="Q2", claim="QDYN Tse & Rice benchmark: largest event-time difference, as a fraction of the mean recurrence interval",
          measured=float(np.abs(tb[:n] - tr[:n]).max() / np.diff(tb).mean()), reference=0.0, tol=0.01, mode="abs",
          kind="residual", comparator="frozen results shipped with QDYN (commit 5ba3c6b)"),
     dict(id="Q3", claim="QDYN Tse & Rice benchmark: largest difference in log10 peak slip rate",
          measured=float(np.abs(vb[:n] - vr[:n]).max()), reference=0.0, tol=0.05, mode="abs", kind="residual",
          comparator="frozen results shipped with QDYN (commit 5ba3c6b)")]
for e in E: print(e["id"], e["measured"])
json.dump(E, open(os.path.join(here, "..", "results", "evidence_qdyn.json"), "w"), indent=1)
