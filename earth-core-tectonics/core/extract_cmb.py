#!/usr/bin/env python3
"""Store CMB temperature, CMB heat flux and near-CMB radial velocity maps of a MagIC run
(average over the second half of the snapshots) as .npz.

usage: extract_cmb.py <core workdir> <magic python dir> <run> <out.npz>
"""
import sys, os, glob
import numpy as np

work, pydir, name, out = sys.argv[1:5]
sys.path.insert(0, pydir)
import matplotlib
matplotlib.use("Agg")
from magic import MagicGraph

os.chdir(os.path.join(work, name))
n = len(glob.glob(f"G_*.{name}"))
T = q = ur = None
k = 0
for i in range(n // 2 + 1, n + 1):
    g = MagicGraph(ivar=i, tag=name, quiet=True)
    r = g.radius
    h1, h2 = r[1] - r[0], r[2] - r[0]
    dTdr = (-(h1 + h2) / (h1 * h2)) * g.entropy[:, :, 0] + (h2 / (h1 * (h2 - h1))) * g.entropy[:, :, 1] \
           - (h1 / (h2 * (h2 - h1))) * g.entropy[:, :, 2]
    ibl = np.argmin(abs(r - (r[0] - 0.1)))
    Ti, qi, ui = g.entropy[:, :, 0], -dTdr, g.vr[:, :, ibl]
    T, q, ur = (Ti, qi, ui) if T is None else (T + Ti, q + qi, ur + ui)
    k += 1
phi = np.linspace(0, 2 * np.pi, T.shape[0], endpoint=False)
np.savez_compressed(os.path.join(os.getcwd(), out) if not os.path.isabs(out) else out,
                    phi=phi.astype("f4"), theta=g.colatitude.astype("f4"),
                    T=(T / k).astype("f4"), q=(q / k).astype("f4"), ur=(ur / k).astype("f4"), n_snap=k)
print(out, T.shape, "snapshots:", k)
