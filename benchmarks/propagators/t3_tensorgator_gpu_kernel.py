"""Test 3: does Tensorgator's float32 CUDA kernel reproduce its float64 CPU path?

No GPU is needed: run with NUMBA_ENABLE_CUDASIM=1 and numba executes the very same
kernel source on the CPU (slowly), with float32 arithmetic. This checks the
kernel's logic and its float32 bookkeeping, not its speed. Caveat: in the
simulator math.sin/cos return float64, so transcendental rounding is *better*
than on a real GPU; the result is a lower bound on the real float32 error.
"""
import json, os
os.environ.setdefault("NUMBA_ENABLE_CUDASIM", "1")
import numpy as np
if os.environ["NUMBA_ENABLE_CUDASIM"] == "1":
    # The simulator does not implement libdevice fmaf/rintf (they return None).
    # Exact stand-ins: a float32*float32 product is exact in float64, so this is a true fma.
    from numba.cuda import libdevice
    libdevice.fmaf = lambda a, b, c: np.float32(np.float64(a) * np.float64(b) + np.float64(c))
    libdevice.rintf = lambda x: np.float32(np.rint(x))
    libdevice.fma = lambda a, b, c: a * b + c
    libdevice.rint = np.rint
from tensorgator.constants import RE
from tensorgator.propagation import satellite_positions

rng = np.random.default_rng(1)
n = 6
el = np.column_stack([RE + rng.uniform(350e3, 1200e3, n), rng.uniform(0, 0.01, n),
                      np.radians(rng.uniform(30, 98, n)), rng.uniform(0, 2 * np.pi, n),
                      rng.uniform(0, 2 * np.pi, n), rng.uniform(0, 2 * np.pi, n)])
el = np.vstack([el, [RE + 20200e3, 0.01, np.radians(55), 1, 2, 3]])  # GPS-like
times = np.linspace(0, 30 * 86400, 241)

out = {}
for frame in ("eci", "ecef"):
    cpu = satellite_positions(times, el, backend="cpu", return_frame=frame)
    gpu = satellite_positions(times, el, backend="cuda", return_frame=frame)
    d = np.linalg.norm(np.asarray(gpu, np.float64) - cpu, axis=-1)
    out[frame] = {"max_err_m_30d": float(d.max()), "mean_err_m_30d": float(d.mean()),
                  "max_err_m_1d": float(d[:, times <= 86400].max())}
    print(f"{frame}: GPU(float32) vs CPU(float64)  1 d max {out[frame]['max_err_m_1d']:.2f} m, "
          f"30 d max {out[frame]['max_err_m_30d']:.2f} m, mean {out[frame]['mean_err_m_30d']:.2f} m")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "t3.json"), "w"), indent=1)
