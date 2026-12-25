#!/usr/bin/env python
"""Run one sector-ocean experiment.

    python run_experiment.py OUTDIR '{"name": "ctrl", "years": 100}'

Output (annual-mean NetCDF, overturning, energy, restart) is written to OUTDIR.
"""
import json
import os
import sys
import time

outdir, cfg = sys.argv[1], json.loads(sys.argv[2])
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
if cfg.get("restart_in"):
    cfg["restart_in"] = os.path.abspath(cfg["restart_in"])
os.makedirs(outdir, exist_ok=True)
os.chdir(outdir)

from veros import runtime_settings as rs  # noqa: E402

rs.backend = "numpy"
rs.force_overwrite = not cfg.get("restart_in")  # Veros forbids overwriting in restart runs
rs.loglevel = os.environ.get("VEROS_LOGLEVEL", "warning")

from oceansim.sector import build  # noqa: E402

sim = build(cfg)
sim.setup()
t0 = time.time()
sim.run()
with open(f"{cfg.get('name', 'ctrl')}.done.json", "w") as f:
    json.dump(dict(cfg=cfg, wall_seconds=time.time() - t0), f)
print("DONE", cfg.get("name"), f"{time.time() - t0:.0f}s")
