#!/usr/bin/env python3
"""Store the last ASPECT snapshot of a run as a small .npz (x, z, T, vx, vz, viscosity)
plus the time series of surface mobility, so figures can be rebuilt without the raw output.

usage: extract_snapshot.py <run dir> <out.npz>
"""
import sys, glob, os
import numpy as np
import meshio
sys.path.insert(0, os.path.dirname(__file__))
from aspect_stats import read_statistics, col

run, out = sys.argv[1], sys.argv[2]
f = sorted(glob.glob(os.path.join(run, "solution", "*.vtu")))[-1]
m = meshio.read(f)
c = read_statistics(os.path.join(run, "statistics"))
t = col(c, "Time (seconds)")
np.savez_compressed(
    out,
    x=m.points[:, 0].astype("f4"), z=m.points[:, 1].astype("f4"),
    T=m.point_data["T"].astype("f4"), vx=m.point_data["velocity"][:, 0].astype("f4"),
    vz=m.point_data["velocity"][:, 1].astype("f4"), eta=m.point_data["viscosity"].astype("f4"),
    t=t.astype("f4"),
    vrms=col(c, "RMS velocity (m/s)").astype("f4"),
    vsurf=col(c, "RMS velocity on boundary", '"top"').astype("f4"),
    q_top=col(c, "Outward heat flux through", '"top"').astype("f4"),
    q_cmb=(-col(c, "Outward heat flux through", '"bottom"')).astype("f4"),
)
print(out, len(m.points), "points,", len(t), "steps")
