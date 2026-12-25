"""Shared physics and camera. Units: GM of the star = 1. Star at the origin."""
import math, numpy as np
from numba import njit, prange
from pictures import STAR

T = 6.5                       # simulation time between pictures: at s = -T, 0, +T
D, F = 6.0, 2592.0            # camera distance, focal length in pixels (1080p)
W, H = 1920, 1080
VIEW = [(-1.15, .16), (0.0, -.05), (1.15, .10)]   # azimuth, elevation of the camera at each picture

def basis(az, el):
    """Rows: camera right, camera up, toward the camera."""
    ca, sa, ce, se = math.cos(az), math.sin(az), math.cos(el), math.sin(el)
    return np.array([[ca, 0, -sa], [-sa*se, ce, -ca*se], [sa*ce, se, ca*ce]])

@njit(cache=True, fastmath=False)
def kepler(x, y, z, u, v, w, dt):
    """Exact two-body motion (universal variables): state after time dt."""
    r0 = math.sqrt(x*x+y*y+z*z); vr = x*u+y*v+z*w
    al = 2/r0-(u*u+v*v+w*w)                            # 1/a, > 0 for bound orbits
    if al <= 1e-6: return x, y, z, u, v, w, False
    sa = math.sqrt(al)
    # solve in eccentric anomaly difference E
    ec, es = 1-r0*al, vr*sa
    # f is increasing and its root lies within 2e of M, so Halley steps kept inside
    # that bracket (bisecting when they leave it) always converge
    M = dt*al*sa; e = math.sqrt(ec*ec+es*es); lo, hi = M-2*e-1e-9, M+2*e+1e-9; E = M
    ok = False
    for _ in range(80):
        s, c = math.sin(E), math.cos(E)
        f = E-ec*s+es*(1-c)-M; fp = 1-ec*c+es*s; fpp = ec*s+es*c
        if f > 0: hi = E
        else: lo = E
        q = fp*fp-.5*f*fpp
        new = E-f*fp/q if q > 1e-12 else .5*(lo+hi)
        if abs(new-E) < 1e-12*(1+abs(M)): ok = True; break     # test before the bracket: at the root, E is its edge
        E = new if lo < new < hi else .5*(lo+hi)
    s, c = math.sin(E), math.cos(E); r = (1-ec*c+es*s)/al
    ff = 1-(1-c)/(al*r0); g = dt-(E-s)/(al*sa)
    fd = -s/(sa*r*r0); gd = 1-(1-c)/(al*r)
    return ff*x+g*u, ff*y+g*v, ff*z+g*w, fd*x+gd*u, fd*y+gd*v, fd*z+gd*w, ok

@njit(parallel=True, cache=True)
def propagate(S, dt):
    out = np.empty_like(S)
    for i in prange(len(S)):
        r = kepler(S[i,0],S[i,1],S[i,2],S[i,3],S[i,4],S[i,5],dt)
        out[i,0], out[i,1], out[i,2], out[i,3], out[i,4], out[i,5] = r[0], r[1], r[2], r[3], r[4], r[5]
    return out

def smooth(t): t = min(1, max(0, t)); return t*t*t*(t*(6*t-15)+10)

def camera(s):
    """Camera basis, lens shift and distance as a function of simulation time s."""
    az = 1.15*s/T
    q = s/T                                            # quadratics through the three pictures
    L = (q*(q-1)/2, 1-q*q, q*(q+1)/2) if abs(q) <= 1 else ((1-2*(q+1), 2*(q+1), 0) if q < -1 else (0, 0, 1))
    if q < -1:                                         # outside, ease back to the first/last framing
        L = (1, 0, 0)
    el = sum(a*v[1] for a, v in zip(L, VIEW))
    # lens shift: piecewise eased, exact at the pictures
    if q <= -1: c = STAR[0]
    elif q >= 1: c = STAR[2]
    else:
        i = 0 if q < 0 else 1; e = smooth(q+1-i)
        c = tuple(a+(b-a)*e for a, b in zip(STAR[i], STAR[i+1]))
    return basis(az, el), c
