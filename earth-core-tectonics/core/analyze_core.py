#!/usr/bin/env python3
"""Reduce the MagIC core runs: how laterally uniform is the CMB temperature?

Units (MagIC, flux boundary): length d (shell thickness), time d^2/nu,
temperature d*|dT/dr|_cmb (the flux temperature scale), Pr = 1 so Pe = Re.

Per run (averaged over the stored snapshots G_*.tag):
  Re        RMS velocity from the kinetic-energy time series (last half)
  dT_shell  mean radial temperature drop  T_icb - <T_cmb>
  dT_cmb    lateral RMS deviation of the CMB temperature
  dT_mid    lateral RMS deviation at mid shell
  Fc_mid    convective heat flux <u_r T'> at mid shell (snapshot mean)
  Fk_mid    conductive heat flux -d<T>/dr at mid shell
  flux_bal  (Fc_mid + Fk_mid) / (r_o/r_mid)^2  -> 1 in thermal equilibrium (energy conservation)
  C         dT_mid * Pe / Fc_mid : the O(1-10) constant in  dT ~ C F_conv / (rho c_p U)
  q_rms     lateral RMS of the CMB heat flux / its mean, evaluated by finite differences;
            ~0 for a homogeneous boundary (doubles as a radial-resolution check)
  c_Tq      correlation of CMB temperature anomaly with CMB heat-flux anomaly
  c_urq     correlation of radial velocity 0.1 d below the CMB with CMB heat-flux anomaly

usage: analyze_core.py <core workdir> <magic python dir> <out.csv> run1 run2 ...
"""
import sys, os, glob, csv
import numpy as np


def lateral_stats(field, w):
    mean = (field * w).sum() / w.sum()
    return mean, np.sqrt((((field - mean) ** 2) * w).sum() / w.sum())


def corr(a, b, w):
    a = a - (a * w).sum() / w.sum()
    b = b - (b * w).sum() / w.sum()
    den = np.sqrt((a * a * w).sum() * (b * b * w).sum())
    return float((a * b * w).sum() / den) if den > 0 else float("nan")


def analyze(work, name):
    from magic import MagicGraph
    d = os.path.join(work, name)
    cwd = os.getcwd()
    os.chdir(d)
    try:
        ek = np.loadtxt(f"e_kin.{name}")
        half = ek[:, 0] >= 0.5 * ek[-1, 0]
        n = len(glob.glob(f"G_*.{name}"))
        acc = {k: [] for k in ("dT_shell", "dT_cmb", "dT_mid", "q_rms", "c_Tq", "Fc_mid", "Fk_mid")}
        ur_mean = None
        for i in range(n // 2 + 1, n + 1):               # second half of the snapshots
            g = MagicGraph(ivar=i, tag=name, quiet=True)
            r, th = g.radius, g.colatitude
            w = np.sin(th)[None, :] * np.ones((g.entropy.shape[0], 1))
            T = g.entropy
            Tcmb, dTcmb = lateral_stats(T[:, :, 0], w)
            Ticb, _ = lateral_stats(T[:, :, -1], w)
            imid = np.argmin(abs(r - 0.5 * (r[0] + r[-1])))
            Tm, dTmid = lateral_stats(T[:, :, imid], w)
            acc["Fc_mid"].append(float((g.vr[:, :, imid] * (T[:, :, imid] - Tm) * w).sum() / w.sum()))
            Tbar = [lateral_stats(T[:, :, k], w)[0] for k in (imid - 1, imid + 1)]
            acc["Fk_mid"].append(float(-(Tbar[1] - Tbar[0]) / (r[imid + 1] - r[imid - 1])))
            # heat flux at the CMB: -dT/dr from a 3-point one-sided stencil
            h1, h2 = r[1] - r[0], r[2] - r[0]
            dTdr = (-(h1 + h2) / (h1 * h2)) * T[:, :, 0] + (h2 / (h1 * (h2 - h1))) * T[:, :, 1] \
                   - (h1 / (h2 * (h2 - h1))) * T[:, :, 2]
            q = -dTdr
            qm, qs = lateral_stats(q, w)
            ibl = np.argmin(abs(r - (r[0] - 0.1)))
            acc["dT_shell"].append(Ticb - Tcmb)
            acc["dT_cmb"].append(dTcmb)
            acc["dT_mid"].append(dTmid)
            acc["q_rms"].append(qs / qm)
            acc["c_Tq"].append(corr(T[:, :, 0], q, w))
            ur_mean = g.vr[:, :, ibl] if ur_mean is None else ur_mean + g.vr[:, :, ibl]
            qlast = q
        vol = 4 * np.pi / 3 * (r[0] ** 3 - r[-1] ** 3)
        Re = float(np.sqrt(2 * (ek[half, 1] + ek[half, 2]).mean() / vol))
        out = dict(name=name, Ra=g.ra, Ek=g.ek, n_theta=len(th), n_r=len(r), t_end=float(ek[-1, 0]),
                   n_snap=len(acc["dT_cmb"]), Re=Re)
        for k in ("dT_shell", "dT_cmb", "dT_mid", "Fc_mid", "Fk_mid", "q_rms", "c_Tq"):
            out[k] = float(np.mean(acc[k]))
        out["c_urq"] = corr(ur_mean, qlast, w)   # snapshot-mean flow vs (stationary) flux pattern
        rmid = r[np.argmin(abs(r - 0.5 * (r[0] + r[-1])))]
        out["flux_bal"] = float((out["Fc_mid"] + out["Fk_mid"]) / (r[0] / rmid) ** 2)
        out["C"] = out["dT_mid"] * Re / out["Fc_mid"]
        out["rel_cmb"] = out["dT_cmb"] / out["dT_shell"]
        return out
    finally:
        os.chdir(cwd)


def main():
    work, pydir, outcsv = sys.argv[1:4]
    sys.path.insert(0, pydir)
    import matplotlib
    matplotlib.use("Agg")
    rows = [analyze(work, n) for n in sys.argv[4:]]
    with open(outcsv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.5g}" if isinstance(v, float) else v) for k, v in r.items()})
    for r in rows:
        print("  ".join(f"{k}={v:.4g}" if isinstance(v, float) else f"{k}={v}" for k, v in r.items()))


if __name__ == "__main__":
    main()
