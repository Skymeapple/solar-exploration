"""Check the claim independently of the solver.

1. Integrate each sampled grain's equation of motion numerically (DOP853, no
   Kepler formula) from ONE starting state through all three pictures.
2. Compare with the closed-form path the film is drawn from.
3. Measure how far each grain is from the drawn picture it should be in.
"""
import numpy as np, cv2, sys
from scipy.integrate import solve_ivp
from orbits import *
from pictures import CREAM, CORAL, OCHRE, TEAL, BLUE
z = np.load("build/dust.npz"); S, K = z["S"], z["k"]; s0 = -T-5.5
start = propagate(S, s0)
idx = np.random.default_rng(1).choice(len(S), 1500, replace=False); worst = 0
f = lambda t, y: np.concatenate([y[3:], -y[:3]/(y[:3]@y[:3])**1.5])
err = np.zeros((len(idx), 3)); chance = err.copy()
PAL = np.array([CREAM, CORAL, OCHRE, TEAL, BLUE], float); PAL /= PAL.max(1, keepdims=True); dist = []
for i in range(3):
    im = cv2.imread(f"build/{i}.png")[:, :, ::-1].astype(float); m = im.max(2); h = im/np.maximum(m, 1)[..., None]
    c = np.argmin(((h[:, :, None]-PAL)**2).sum(-1), -1)
    dist.append([cv2.distanceTransform(((c != k) | (m <= 18)).astype(np.uint8), cv2.DIST_L2, 5) for k in range(5)])
def px(x, i, shift=0.):
    Bm, c = camera((i-1)*T); a, b, w = Bm@x; q = F/(D-w); return c[0]+a*q, c[1]-b*q
def miss(p, i, k): x, y = p; return dist[i][k][int(np.clip(y, 0, H-1)), int(np.clip(x, 0, W-1))]
for j, g in enumerate(idx):
    r = solve_ivp(f, (s0, T), start[g], method="DOP853", rtol=1e-11, atol=1e-12, t_eval=[-T, 0, T])
    for i in range(3):
        p = px(r.y[:3, i], i); e = px(propagate(S[g:g+1], (i-1)*T)[0, :3], i)
        err[j, i] = np.hypot(p[0]-e[0], p[1]-e[1]); chance[j, i] = miss(p, i, K[g])
print(f"{len(S)} grains; {len(idx)} integrated numerically from a single starting state")
print(f"numerical path vs film: worst {err.max():.2e} px")
print("distance outside its picture (px): max", chance.max(0).round(3))
ok = err.max() < .1 and chance.max() < 1.5
print("PASS" if ok else "FAIL"); sys.exit(not ok)
