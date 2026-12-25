"""Test 4: CPU throughput on the paper's workload (full Starlink catalogue x 1000 steps),
plus how far Tensorgator's J2 model lands from SGP4 when both start from the same TLEs.

No GPU was available, so the GPU speed claims (jaxsgp4 3.8 ms on A100, Tensorgator
5 ms kernel on RTX 3080) are NOT reproduced here. The models differ (SGP4 has drag and
more perturbation terms), so speed is not a like-for-like contest.
"""
import json, os, time
import numpy as np
import jax, jax.numpy as jnp
import jaxsgp4
from jaxsgp4 import tle2sat_array, sgp4 as jsgp4
from sgp4.api import Satrec, SatrecArray, WGS72
from tensorgator.prop_cpu import propagate_constellation_cpu
from tensorgator.constants import MU, RE, J2

HERE = os.path.dirname(os.path.abspath(__file__))
L = [l.rstrip("\n") for l in open(os.path.join(os.path.dirname(jaxsgp4.__file__), "data", "starlink.txt"))]
l1 = [L[i + 1] for i in range(0, len(L) - 2, 3)]
l2 = [L[i + 2] for i in range(0, len(L) - 2, 3)]
N, T = len(l1), 1000
tmin = np.linspace(0, 1440, T)          # one day, minutes
npos = N * T


def best(fn, r=3):
    ts = []
    for _ in range(r):
        t0 = time.perf_counter(); fn(); ts.append(time.perf_counter() - t0)
    return min(ts)


res = {"n_sat": N, "n_steps": T, "cpu_threads": os.cpu_count(), "seconds": {}}

# reference C++ SGP4 (single thread, vectorised entry point)
sats = [Satrec.twoline2rv(a, b, WGS72) for a, b in zip(l1, l2)]
arr = SatrecArray(sats)
jd0 = np.array([s.jdsatepoch for s in sats]); fr0 = np.array([s.jdsatepochF for s in sats])
# SatrecArray takes one shared time grid, so use a common start (latest epoch).
start = (jd0 + fr0).max()
jd = np.floor(start) + np.zeros(T); fr = (start - np.floor(start)) + tmin / 1440.0
res["seconds"]["python-sgp4 (Vallado C++), 1 thread"] = best(lambda: arr.sgp4(jd, fr))

# jaxsgp4, JIT + vmap on CPU
jsats = tle2sat_array(l1, l2)
f = jax.jit(jax.vmap(jax.vmap(jsgp4, in_axes=(None, 0)), in_axes=(0, None)))
tj = jnp.asarray(tmin, jnp.float32)
f(jsats, tj)[0].block_until_ready()      # compile
res["seconds"]["jaxsgp4 FP32, XLA CPU"] = best(lambda: f(jsats, tj)[0].block_until_ready())

# Tensorgator CPU (numba, parallel) from the TLE mean elements
def a_matching(n_tle, e, i):
    """Semi-major axis whose Tensorgator mean-anomaly rate (n0 + J2 term) equals SGP4's secular rate (satrec.mdot)."""
    a = (MU / n_tle ** 2) ** (1 / 3)
    for _ in range(20):
        n0 = np.sqrt(MU / a ** 3)
        j2s = n0 * RE ** 2 * J2 / (a ** 2 * (1 - e * e) ** 2)
        n_tot = n0 + 0.75 * j2s * np.sqrt(1 - e * e) * (2 - 3 * np.sin(i) ** 2)
        a *= (n_tot / n_tle) ** (2 / 3)
    return a
el = np.array([[a_matching(s.mdot / 60, s.ecco, s.inclo), s.ecco, s.inclo, s.nodeo, s.argpo, s.mo]
               for s in sats])
ts = tmin * 60.0
propagate_constellation_cpu(el[:10], ts)  # compile
res["seconds"]["Tensorgator CPU (numba, all cores)"] = best(lambda: propagate_constellation_cpu(el, ts))

for k, v in res["seconds"].items():
    print(f"{k:40s} {v*1e3:9.1f} ms   {npos/v/1e6:7.1f} M positions/s")

# --- Tensorgator vs SGP4 on the same TLEs (sample of 500 sats) ---
idx = np.random.default_rng(0).choice(N, 500, replace=False)
tt = np.array([0, 60, 1440, 3 * 1440, 7 * 1440], float)
tg = propagate_constellation_cpu(el[idx], tt * 60.0) / 1000.0
d = np.zeros((len(idx), len(tt)))
for j, s in enumerate(idx):
    for k, t in enumerate(tt):
        e, r, v = sats[s].sgp4_tsince(t)
        d[j, k] = np.linalg.norm(tg[j, k] - np.array(r)) if e == 0 else np.nan
res["tensorgator_vs_sgp4_km"] = {lab: {"median": float(np.nanmedian(d[:, k])), "p90": float(np.nanpercentile(d[:, k], 90))}
                                 for k, lab in enumerate(["epoch", "1 h", "1 d", "3 d", "7 d"])}
for k, v in res["tensorgator_vs_sgp4_km"].items():
    print(f"Tensorgator vs SGP4 at {k:>5}: median {v['median']:.2f} km, p90 {v['p90']:.2f} km")
json.dump(res, open(os.path.join(HERE, "results", "t4.json"), "w"), indent=1)
