"""Find, for every grain, one orbit whose projection hits all three pictures.

Orbit: 6 unknowns. Demands: (x, y) on screen at three instants = 6 equations.
Fixing the grain's place in picture 2 leaves 4 unknowns (depth, velocity) and
4 equations, solved by Newton's method. Which grain of picture 1 becomes which
grain of pictures 2 and 3 is free, so we launch a random orbit, see where it
lands, and ask it to land on the nearest unclaimed grain of the same pigment.
"""
import sys, time, numpy as np, cv2, math
from numba import njit, prange
from scipy.spatial import cKDTree
from orbits import *
from pictures import CREAM, CORAL, OCHRE, TEAL, BLUE
# usage: solve.py GRAINS PIGMENT SECONDS   (one process per pigment)   |   solve.py merge
N, KP, LIMIT = (int(v) for v in sys.argv[1:4]) if sys.argv[1] != "merge" else (0, 0, 0)
rng = np.random.default_rng(7+KP)
if sys.argv[1] == "merge":
    z = [np.load(f"build/dust{k}.npy") for k in range(5)]
    S = np.concatenate(z); k = np.concatenate([np.full(len(a), i, np.uint8) for i, a in enumerate(z)]); o = rng.permutation(len(S))
    np.savez("build/dust.npz", S=S[o], k=k[o]); print(len(S), "orbits"); sys.exit()
SHARE = [.26, .15, .10, .19, .30]
PAL = np.array([CREAM, CORAL, OCHRE, TEAL, BLUE], float)
B = np.array([basis(*v) for v in VIEW])

def targets(i):
    im = cv2.imread(f"build/{i}.png")[:, :, ::-1].astype(float)
    m = im.max(2); hue = im/np.maximum(m, 1)[..., None]; pal = PAL/PAL.max(1, keepdims=True)
    cls = np.argmin(((hue[:, :, None]-pal)**2).sum(-1), -1); dens = (m/255)**1.5*(m > 18)
    out = []
    for k, sh in enumerate(SHARE):
        if k != KP: out.append(None); continue
        p = (dens*(cls == k)).ravel(); n = round(N*sh); cdf = np.cumsum(p)
        # stratified draw along the raster: even coverage, little clumping
        ix = np.searchsorted(cdf, (np.arange(n)+rng.random(n))/n*cdf[-1])
        y, x = np.divmod(ix, W); out.append(np.c_[x+rng.random(n), y+rng.random(n)]-np.array(STAR[i]))
    return out

@njit(cache=True)
def proj(B, x, y, z):
    a = B[0,0]*x+B[0,1]*y+B[0,2]*z; b = B[1,0]*x+B[1,1]*y+B[1,2]*z; c = B[2,0]*x+B[2,1]*y+B[2,2]*z
    k = F/max(.2, D-c)
    return a*k, -b*k, c

@njit(cache=True)
def shot(B, p, q):
    k = (D-q[0])/F; a, b, c = p[0]*k, -p[1]*k, q[0]
    x = B[1,0,0]*a+B[1,1,0]*b+B[1,2,0]*c; y = B[1,0,1]*a+B[1,1,1]*b+B[1,2,1]*c; z = B[1,0,2]*a+B[1,1,2]*b+B[1,2,2]*c
    s1 = kepler(x,y,z,q[1],q[2],q[3],-T); s3 = kepler(x,y,z,q[1],q[2],q[3],T)
    u1 = proj(B[0], s1[0], s1[1], s1[2]); u3 = proj(B[2], s3[0], s3[1], s3[2])
    return u1, u3, s1, s3, (x, y, z), s1[6] and s3[6]

@njit(parallel=True, cache=True)
def launch(B, P, Q):
    O = np.full((len(P), 4), 1e9)
    for i in prange(len(P)):
        r = shot(B, P[i], Q[i])
        if r[5]: O[i,0], O[i,1], O[i,2], O[i,3] = r[0][0], r[0][1], r[1][0], r[1][1]
    return O


@njit(parallel=True, cache=True)
def newton(B, P, Q, G, relax):
    n = len(P); ok = np.zeros(n, np.bool_); S = np.zeros((n, 6))
    for i in prange(n):
        q = Q[i].copy(); good = False; J = np.empty((4,4)); f = np.empty(4)
        for it in range(14):
            r = shot(B, P[i], q)
            if not r[5]: break
            f[0], f[1], f[2], f[3] = r[0][0]-G[i,0], r[0][1]-G[i,1], r[1][0]-G[i,2], r[1][1]-G[i,3]
            e = np.abs(f).max()
            if e < 1e-3: good = True; break
            if it >= 5 and e > 60 or it >= 9 and e > 2: break      # hopeless: give the slot to another orbit
            bad = False
            for j in range(4):
                h = 1e-6; q[j] += h; t = shot(B, P[i], q); q[j] -= h
                if not t[5]: bad = True; break
                J[0,j], J[1,j], J[2,j], J[3,j] = (t[0][0]-r[0][0])/h, (t[0][1]-r[0][1])/h, (t[1][0]-r[1][0])/h, (t[1][1]-r[1][1])/h
            if bad or abs(np.linalg.det(J)) < 1e2: break
            d = np.linalg.solve(J, -f); m = np.abs(d).max()
            if m > .25: d *= .25/m
            q += d
        if not good: continue
        x, y, z = r[4]; u, v, w = q[1], q[2], q[3]
        rr = math.sqrt(x*x+y*y+z*z); a = 1/(2/rr-u*u-v*v-w*w)
        hx, hy, hz = y*w-z*v, z*u-x*w, x*v-y*u; h2 = hx*hx+hy*hy+hz*hz
        rp = a*(1-math.sqrt(max(0, 1-h2/a)))
        if rp < .12/relax or a > 5*relax or (hy < 0 and relax < 1.4): continue
        if max(abs(q[0]), abs(r[0][2]), abs(r[1][2])) > 2.1*relax: continue
        fast = 0.
        for k, s in ((0, r[2]), (1, (x,y,z,u,v,w,True)), (2, r[3])):
            a1 = B[k,0,0]*s[3]+B[k,0,1]*s[4]+B[k,0,2]*s[5]; b1 = B[k,1,0]*s[3]+B[k,1,1]*s[4]+B[k,1,2]*s[5]
            fast = max(fast, a1*a1+b1*b1)
        if fast > (1.35*relax)**2: continue
        ok[i] = True; S[i,0], S[i,1], S[i,2], S[i,3], S[i,4], S[i,5] = x, y, z, u, v, w
    return ok, S

A, M, C = targets(0), targets(1), targets(2)
t0 = time.time(); a, m, c = A[KP], M[KP], C[KP]; states = []

def attempt(a, m, c, relax, K=100_000, keep_near=20_000):
    """One round: launch K random orbits off picture 2, aim each at nearby targets, return the hits."""
    L = len(m); reps = max(1, min(60, K//L)); im = np.tile(np.arange(L), reps) if L < K else rng.integers(0, L, K)
    P = m[im]; n = len(P); dep = rng.normal(0, .75, n); kk = (D-dep)/F
    X = P[:,:1]*kk[:,None]*B[1,0]-P[:,1:]*kk[:,None]*B[1,1]+dep[:,None]*B[1,2]
    r = np.linalg.norm(X, axis=1, keepdims=True)
    v = np.cross([0,1.,0], X)+rng.normal(0, .45, (n,3))*r; v /= np.linalg.norm(v, axis=1, keepdims=True)
    if relax > 1.4: v *= rng.choice([-1, 1], (n,1), p=[.3,.7])
    v *= np.sqrt(1/r)*rng.uniform(.55, 1.25, (n,1))
    Q = np.c_[dep, v]; O = launch(B, P, Q); g = np.abs(O).max(1) < 1e4
    im, P, Q, O = im[g], P[g], Q[g], O[g]
    near = lambda t, o: tuple(z[:,0] for z in cKDTree(t).query(o, k=[rng.integers(1, min(6, len(t))+1)]))
    da, ia = near(a, O[:,:2]); dc, ic = near(c, O[:,2:])
    j = np.argsort(da+dc)[:keep_near]; j = j[(da+dc)[j] < 900]
    ok, S = newton(B, P[j], Q[j], np.c_[a[ia[j]], c[ic[j]]], relax)
    return ia[j][ok], im[j][ok], ic[j][ok], S[ok]

# pass 1: every target is claimed exactly once
stall = rnd = 0; n = len(m)
while len(m) and stall < 8 and time.time()-t0 < LIMIT*.6:
    ia, im, ic, S = attempt(a, m, c, 1+min(.35, rnd/40), keep_near=max(20_000, len(m)))
    ua, um, uc = np.zeros(len(a),bool), np.zeros(len(m),bool), np.zeros(len(c),bool); keep = []
    for j in range(len(S)):
        if ua[ia[j]] or um[im[j]] or uc[ic[j]]: continue
        ua[ia[j]] = um[im[j]] = uc[ic[j]] = True; keep.append(j)
    states.append(S[keep]); stall = stall+1 if len(keep) < len(m)*.003+1 else 0; rnd += 1
    a, m, c = a[~ua], m[~um], c[~uc]
print(f"pigment {KP}: {n-len(m)}/{n} in pass 1, {time.time()-t0:.0f}s", flush=True)

# pass 2: the hard-to-reach leftovers of one picture may share easy targets in the other two
left = [a, m, c]; full = [A[KP], M[KP], C[KP]]; t1 = time.time(); budget = (LIMIT-(t1-t0))/3
for w in range(3):
    t2 = time.time(); stall = rnd = 0
    while len(left[w]) and stall < 12 and time.time()-t2 < budget:
        tr = list(full); tr[w] = left[w]
        hit = attempt(*tr, 1+min(.7, rnd/30)); _, first = np.unique(hit[w], return_index=True)
        states.append(hit[3][first]); mask = np.ones(len(left[w]), bool); mask[hit[w][first]] = False
        stall = stall+1 if len(first) < len(mask)*.02+1 else 0; left[w] = left[w][mask]; rnd += 1
S = np.concatenate(states)
print(f"pigment {KP}: {len(S)} orbits, still unfilled {[len(x) for x in left]} of {n}, {time.time()-t0:.0f}s", flush=True)
np.save(f"build/dust{KP}.npy", S)
