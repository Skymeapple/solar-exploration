"""The Solstice Tree: dimensions, constellations and choreography (no Blender needed).

Units: 1.0 = radius of the closed bauble. Time in seconds, 0..15.
"""
import math

DUR, FPS = 15.0, 24
PLANETS = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
# Heliocentric ecliptic longitude, degrees, 2026-12-25 00:00 TDB (JPL Horizons)
LON = [259.13, 130.10, 92.81, 125.35, 137.87, 13.72, 63.63, 3.16]
LON_OFFSET = -182.0                       # orientation of the object on the table
RING_R = [0.200 + 0.089 * k for k in range(8)]
PLANET_R = [0.034, 0.042, 0.043, 0.039, 0.078, 0.062, 0.054, 0.053]
SPIN = [2.6, 1.93, 1.62, 1.35, 0.95, 0.75, 0.58, 0.48]   # turns during the show, inner fastest
FLAT_Z, SUN_R = 0.05, 0.105
TREE_Z0, TREE_DZ, SUN_GAP = 0.16, 0.236, 0.29
SLEEVE_LEN = 0.66
PETAL_OPEN = 127.0

# RA (hours), Dec (deg) of the stars, and the lines between them
CONST = {
 "Orion": ([(5.92,7.4),(5.42,6.3),(5.68,-1.9),(5.60,-1.2),(5.53,-0.3),(5.80,-9.7),(5.24,-8.2),(5.59,9.9)],
           [(0,2),(2,3),(3,4),(4,1),(2,5),(4,6),(0,7),(7,1),(5,6)]),
 "Taurus": ([(4.60,16.5),(4.48,19.2),(4.33,15.6),(4.38,17.5),(5.44,28.6),(5.63,21.1),(4.01,12.5)],
           [(0,2),(2,3),(3,1),(1,4),(0,5),(2,6)]),
 "Gemini": ([(7.58,31.9),(7.76,28.0),(6.73,25.1),(6.38,22.5),(7.34,22.0),(6.63,16.4),(7.07,20.6),(6.75,12.9)],
           [(0,2),(2,3),(1,4),(4,6),(6,5),(0,1),(4,7)]),
 "Auriga": ([(5.28,46.0),(5.99,44.9),(5.99,37.2),(5.44,28.6),(4.95,33.2),(5.03,43.8)],
           [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)]),
 "Canis Major": ([(6.75,-16.7),(6.38,-18.0),(7.14,-26.4),(6.98,-29.0),(7.40,-29.3),(7.06,-15.6),(6.34,-30.1)],
           [(0,1),(0,2),(2,3),(2,4),(0,5),(3,6)]),
 "Perseus": ([(3.41,49.9),(3.08,53.5),(3.72,47.8),(3.96,40.0),(3.90,31.9),(3.14,41.0),(2.84,55.9)],
           [(6,1),(1,0),(0,2),(2,3),(3,4),(0,5)]),
 "Cassiopeia": ([(0.15,59.1),(0.68,56.5),(0.95,60.7),(1.43,60.2),(1.91,63.7)],
           [(0,1),(1,2),(2,3),(3,4)]),
 "Ursa Major": ([(11.06,61.8),(11.03,56.4),(11.90,53.7),(12.26,57.0),(12.90,56.0),(13.40,54.9),(13.79,49.3)],
           [(0,1),(1,2),(2,3),(3,0),(3,4),(4,5),(5,6)]),
}


def constellation(name, size=0.30):
    """Stars as local (x, y) on a petal, centred, longest side = 2*size. East is left, as in the sky."""
    st, ln = CONST[name]
    d0 = sum(d for _, d in st) / len(st)
    r0 = sum(r for r, _ in st) / len(st)
    p = [(-(r - r0) * 15 * math.cos(math.radians(d0)), d - d0) for r, d in st]
    xs, ys = [a for a, _ in p], [b for _, b in p]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    s = 2 * size / max(max(xs) - min(xs), max(ys) - min(ys))
    return [((x - cx) * s, (y - cy) * s) for x, y in p], ln


def ss(a, b, t):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * x * (x * (6 * x - 15) + 10)


def back(a, b, t, k=1.1):
    """Ease out with a small mechanical overshoot."""
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    x = x * x * (3 - 2 * x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def pose(t):
    """Everything that moves, as plain numbers."""
    P = {}
    P["petal"] = [PETAL_OPEN * back(2.2 + 0.13 * ((i * 3) % 8), 4.6 + 0.13 * ((i * 3) % 8), t, 0.6) for i in range(8)]
    rise = [ss(7.7 + 0.10 * k, 10.5 + 0.10 * k, t) for k in range(8)]
    P["rise"] = rise
    P["ring_z"] = [FLAT_Z + rise[k] * (TREE_Z0 + TREE_DZ * (7 - k) - FLAT_Z) for k in range(8)]
    sr = ss(7.6, 10.5, t)
    P["sun_z"] = FLAT_Z + 0.03 + sr * (TREE_Z0 + 7 * TREE_DZ + SUN_GAP - FLAT_Z - 0.03)
    # gears start with the petals, run, and coast to a stop at the real sky at t = 10.9
    left = 1 - ss(2.2, 10.9, t)
    P["ring_a"] = [math.radians(LON[k] + LON_OFFSET) - 2 * math.pi * SPIN[k] * left for k in range(8)]
    # leaves hang folded under the rings, then flare as each ring climbs (deg above horizontal)
    P["leaf_hi"] = [-90 + 64 * rise[k] for k in range(8)]
    P["leaf_lo"] = [-90 + 34 * rise[k] for k in range(8)]
    # planets sit on their rings, then slide out past the leaf tips to hang as baubles
    P["planet_r"] = [RING_R[k] + (0.150 + 0.008 * k) * ss(8.3 + 0.1 * k, 10.6 + 0.1 * k, t) for k in range(8)]
    P["star"] = back(10.9, 11.75, t, 2.2) if t > 10.9 else 0.0
    P["sun_e"] = 0.15 + 0.85 * ss(1.0, 3.0, t) + 1.3 * ss(10.9, 11.6, t) - 0.7 * ss(11.7, 13.2, t)
    P["bulb"] = [ss(8.3 + 0.32 * (7 - k), 8.8 + 0.32 * (7 - k), t) for k in range(8)]
    P["shake"] = 0.6 * math.sin(t * 38) * ss(0.8, 1.4, t) * (1 - ss(1.8, 2.4, t))   # deg
    return P


def camera(t):
    """(azimuth deg, elevation deg, distance, target xyz)."""
    K = [  # t, az, el, dist, tx, tz
        (0.0, -124, 12, 3.9, 0.0, 0.22),
        (2.3, -106, 12, 6.8, 0.0, 0.04),
        (5.3, -92, 60, 8.3, 0.0, 0.00),
        (7.6, -84, 46, 5.0, 0.0, 0.05),
        (10.8, -92, 10, 10.6, -1.15, 0.62),
        (15.0, -101, 6, 9.3, -1.05, 0.66),
    ]
    n = len(K)
    i = max(j for j in range(n) if K[j][0] <= min(t, K[-2][0] + 1e9)) if t < K[-1][0] else n - 2
    i = min(i, n - 2)
    a, b = K[i], K[i + 1]
    h = b[0] - a[0]
    u = (t - a[0]) / h

    def slope(j, c):
        if j in (0, n - 1):
            return 0.0 if j == 0 else (K[j][c] - K[j - 1][c]) / (K[j][0] - K[j - 1][0]) * 0.5
        d0 = (K[j][c] - K[j - 1][c]) / (K[j][0] - K[j - 1][0])
        d1 = (K[j + 1][c] - K[j][c]) / (K[j + 1][0] - K[j][0])
        return 0.0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)      # monotone, no overshoot

    def f(c):
        m0, m1 = slope(i, c) * h, slope(i + 1, c) * h
        return ((2*u**3 - 3*u*u + 1) * a[c] + (u**3 - 2*u*u + u) * m0
                + (-2*u**3 + 3*u*u) * b[c] + (u**3 - u*u) * m1)
    return f(1), f(2), f(3), (f(4), 0.0, f(5))
