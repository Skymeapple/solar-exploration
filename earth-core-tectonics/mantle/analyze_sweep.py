#!/usr/bin/env python3
"""Reduce the mantle sweep to one row per run.

Diagnostics (time-averaged over the last `frac` of each run):
  vrms      volume RMS velocity
  vsurf     RMS velocity of the top boundary
  M         surface mobility  vsurf / vrms   (plates move if M ~ 1, stagnant lid if M << 1)
  Tavg      mean temperature
  q_top     heat flow out of the surface
  q_cmb     heat flow from the core into the mantle (0 for an insulating CMB)
  f_core    q_cmb / q_top
  balance   (q_top - q_cmb - H) / q_top   -> 0 in statistical steady state (energy conservation)
  wd_err    |viscous dissipation - buoyancy work| / work  (mechanical energy balance of the solver)
Regime from the time series of M: 'mobile' (M >~ 0.3 throughout), 'episodic' (alternates between\nlocked and moving), 'sluggish' (slow, steady creep of the lid) or 'stagnant' (M < 0.2 throughout).

usage: analyze_sweep.py <sweep dir> <out.csv> [frac=0.5]
"""
import sys, os, glob, csv, re
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from aspect_stats import read_statistics, col, time_average


def classify(M):
    lo, hi, mean = np.percentile(M, 5), np.percentile(M, 95), M.mean()
    if hi < 0.2:
        return "stagnant"
    if lo < 0.2 and hi >= 0.3:
        return "episodic"
    if mean < 0.3:
        return "sluggish"
    return "mobile"


def analyze(d, frac):
    name = os.path.basename(d)
    m = re.match(r"(ins|T[\d.]+)_H([\d.]+)_sy([\d.]+)_r(\d)(_cold)?$", name)
    if not m:
        return None
    c = read_statistics(os.path.join(d, "statistics"))
    t = col(c, "Time (seconds)")
    if len(t) < 20:
        return None
    t0 = t[-1] * (1 - frac)
    vrms = col(c, "RMS velocity (m/s)")
    vsurf = col(c, "RMS velocity on boundary", '"top"')
    M = vsurf / vrms
    H = float(m.group(2))
    avg = lambda y: time_average(t, y, t0)
    q_top = avg(col(c, "Outward heat flux through", '"top"'))
    q_cmb = -avg(col(c, "Outward heat flux through", '"bottom"'))
    err = col(c, "Error")   # TosiPostprocessor: relative mismatch dissipation vs. buoyancy work
    sel = t >= t0
    return dict(name=name, core=m.group(1), H=H, sigma_y=float(m.group(3)), ref=int(m.group(4)),
                ic="cold" if m.group(5) else "hot", t_end=t[-1],
                vrms=avg(vrms), vsurf=avg(vsurf), M=avg(M), M_p05=np.percentile(M[sel], 5),
                M_p95=np.percentile(M[sel], 95), regime=classify(M[sel]),
                Tavg=avg(col(c, "Average temperature")), q_top=q_top, q_cmb=q_cmb,
                f_core=q_cmb / q_top, balance=(q_top - q_cmb - H) / q_top,
                wd_err=float(np.median(np.abs(err[sel]))))


def main():
    sweep, out = sys.argv[1], sys.argv[2]
    frac = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    rows = [r for r in (analyze(os.path.dirname(s), frac)
                        for s in sorted(glob.glob(os.path.join(sweep, "*", "statistics")))) if r]
    rows.sort(key=lambda r: (r["ref"], r["ic"], r["core"], r["sigma_y"]))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.5g}" if isinstance(v, float) else v) for k, v in r.items()})
    for r in rows:
        print(f"{r['name']:24s} t={r['t_end']:.2f} {r['regime']:9s} M={r['M']:.3f} [{r['M_p05']:.2f},{r['M_p95']:.2f}] "
              f"vrms={r['vrms']:7.1f} T={r['Tavg']:.3f} qtop={r['q_top']:.2f} qcmb={r['q_cmb']:.2f} "
              f"bal={r['balance']:+.3f} wd={r['wd_err']:.3f}")


if __name__ == "__main__":
    main()
