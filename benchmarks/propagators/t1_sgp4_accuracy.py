"""Test 1: jaxsgp4 accuracy against the reference SGP4 (Vallado C++, via python-sgp4).

Two data sets:
  * the Starlink TLE catalogue shipped with jaxsgp4, propagated 0..14 days;
  * Vallado's official SGP4 verification set (SGP4-VER.TLE), which also contains
    deep-space (period >= 225 min) and edge-case orbits.

Run once in FP32 (JAX default) and once with --x64.
Usage: python t1_sgp4_accuracy.py [--x64] [--nsat N]
"""
import argparse, json, os, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--x64", action="store_true")
ap.add_argument("--nsat", type=int, default=2000)
args = ap.parse_args()

import jax
if args.x64:
    jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
import numpy as np
import sgp4
from sgp4.api import Satrec, WGS72
import jaxsgp4
from jaxsgp4 import tle2sat, tle2sat_array, sgp4 as jsgp4

tag = "fp64" if args.x64 else "fp32"
out = {"precision": tag}

# ---------------------------------------------------------------- Starlink
path = os.path.join(os.path.dirname(jaxsgp4.__file__), "data", "starlink.txt")
lines = [l.rstrip("\n") for l in open(path)]
l1 = [lines[i + 1] for i in range(0, len(lines) - 2, 3)]
l2 = [lines[i + 2] for i in range(0, len(lines) - 2, 3)]
rng = np.random.default_rng(0)
idx = np.sort(rng.choice(len(l1), size=min(args.nsat, len(l1)), replace=False))
l1 = [l1[i] for i in idx]; l2 = [l2[i] for i in idx]
tmin = np.concatenate([np.linspace(0, 1440, 97), np.linspace(1440, 14 * 1440, 105)[1:]])

sats = tle2sat_array(l1, l2)
f = jax.jit(jax.vmap(jax.vmap(jsgp4, in_axes=(None, 0)), in_axes=(0, None)))
rv_j, err_j = f(sats, jnp.asarray(tmin))
rv_j = np.asarray(rv_j, dtype=np.float64); err_j = np.asarray(err_j)

rv_c = np.zeros_like(rv_j); err_c = np.zeros(err_j.shape, int)
for s, (a, b) in enumerate(zip(l1, l2)):
    sat = Satrec.twoline2rv(a, b, WGS72)
    for k, t in enumerate(tmin):
        e, r, v = sat.sgp4_tsince(float(t))
        err_c[s, k] = e; rv_c[s, k, :3] = r; rv_c[s, k, 3:] = v

ok = (err_c == 0) & (err_j == 0)
dpos = np.linalg.norm(rv_j[..., :3] - rv_c[..., :3], axis=-1) * 1000.0  # m
dvel = np.linalg.norm(rv_j[..., 3:] - rv_c[..., 3:], axis=-1) * 1000.0  # m/s
dpos = np.where(ok, dpos, np.nan); dvel = np.where(ok, dvel, np.nan)
checkpoints = {"epoch": 0, "1 h": 60, "1 d": 1440, "7 d": 7 * 1440, "14 d": 14 * 1440}
out["starlink"] = {
    "n_sat": len(l1),
    "error_code_mismatch": int(np.sum(err_c != err_j)),
    "pos_err_m": {k: {"median": float(np.nanmedian(dpos[:, np.argmin(abs(tmin - v))])),
                      "max": float(np.nanmax(dpos[:, np.argmin(abs(tmin - v))]))}
                  for k, v in checkpoints.items()},
    "pos_err_max_m_all": float(np.nanmax(dpos)),
    "vel_err_max_mm_s_all": float(np.nanmax(dvel) * 1000),
}
np.save(os.path.join(os.path.dirname(__file__), "results", f"t1_starlink_curve_{tag}.npy"),
        np.stack([tmin, np.nanmedian(dpos, 0), np.nanmax(dpos, 0)]))

# ---------------------------------------------------------- Vallado set
ver = os.path.join(os.path.dirname(sgp4.__file__), "SGP4-VER.TLE")
vl = [l.rstrip("\n") for l in open(ver) if l.strip() and not l.startswith("#")]
cases = []
for i in range(0, len(vl), 2):
    a, b = vl[i], vl[i + 1]
    start, stop, step = map(float, b[69:].split())
    b = b[:69]
    sat = Satrec.twoline2rv(a, b, WGS72)
    period = 2 * np.pi / sat.no_kozai
    ts = np.arange(start, stop + 1e-9, step)
    js = tle2sat(a, b)
    rvj, ej = jax.vmap(jsgp4, in_axes=(None, 0))(js, jnp.asarray(ts))
    rvj = np.asarray(rvj, np.float64); ej = np.asarray(ej)
    worst = 0.0; mism = 0; nref_ok = 0
    for k, t in enumerate(ts):
        e, r, v = sat.sgp4_tsince(float(t))
        if e != int(ej[k]):
            mism += 1
        if e == 0:
            nref_ok += 1
            if ej[k] == 0:
                worst = max(worst, float(np.linalg.norm(rvj[k, :3] - np.array(r))))
    cases.append({"satnum": a[2:7].strip(), "period_min": round(float(period), 1),
                  "deep_space": bool(period >= 225), "n_points": len(ts),
                  "max_pos_err_km": worst, "error_code_mismatches": mism,
                  "jax_reported_error_on_any_point": bool(np.any(ej != 0))})
near = [c for c in cases if not c["deep_space"]]
deep = [c for c in cases if c["deep_space"]]
out["vallado"] = {
    "n_cases": len(cases), "n_near_earth": len(near), "n_deep_space": len(deep),
    "near_earth_max_pos_err_km": max(c["max_pos_err_km"] for c in near),
    "deep_space_median_max_err_km": float(np.median([c["max_pos_err_km"] for c in deep])),
    "deep_space_silently_wrong": sum(1 for c in deep if c["max_pos_err_km"] > 1
                                     and not c["jax_reported_error_on_any_point"]),
    "cases": cases,
}

with open(os.path.join(os.path.dirname(__file__), "results", f"t1_{tag}.json"), "w") as fh:
    json.dump(out, fh, indent=1)
s = out["starlink"]; v = out["vallado"]
print(f"[{tag}] Starlink n={s['n_sat']}  err-code mismatches={s['error_code_mismatch']}")
for k, d in s["pos_err_m"].items():
    print(f"   {k:>5}: median {d['median']:.3g} m   max {d['max']:.3g} m")
print(f"[{tag}] Vallado: near-Earth {v['n_near_earth']} cases, max err {v['near_earth_max_pos_err_km']*1e3:.3g} m")
print(f"[{tag}] Vallado: deep-space {v['n_deep_space']} cases, median of max err {v['deep_space_median_max_err_km']:.4g} km, "
      f"silently wrong (>1 km, no error code): {v['deep_space_silently_wrong']}")
