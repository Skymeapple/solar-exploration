"""Arbiter B, cards U1 and U2: every cheaper content is excluded by an exact dual certificate.

For integers (l1, l2, l3) summing to zero, l . (1/alpha - b x - sum delta_b t) must vanish at unification. If its
largest possible value over all allowed inputs, scales and masses is negative, unification is impossible. Directions are
found by scanning; only the exact evaluation counts. No certificate found means `unknown`, never `fail`.
"""
import json, sys
from fractions import Fraction as Q
from itertools import product
from math import gcd

LO, HI = Q(381149, 10 ** 6), Q(6276283, 10 ** 6)
B0 = (Q(41, 10), -Q(19, 6), Q(-7))


def inputs(delta):
    pts = [(Q(3, 5) * (1 - s) * a, s * a) for a in (Q("127.906"), Q("127.954")) for s in (Q("0.23104"), Q("0.2314"))]
    g = [1 / Q("0.1153"), 1 / Q("0.1207")]
    v = [[p[0] for p in pts], [p[1] for p in pts], g]
    return [(min(x) - delta, max(x) + delta) for x in v]


def colour(p, q):
    """(dimension, index) by restricting to SU(2) x U(1); an SU(2) irrep of dimension m has index (m^3-m)/12."""
    d = t = 0
    for a, b in product(range(q, p + q + 1), range(q + 1)):
        m = a - b + 1
        d += m
        t += Q(m ** 3 - m, 12)
    return d, t


def shift(p, q, n, Y, kind):
    d, t = colour(p, q)
    selfconj = (p == q and n % 2 and Y == 0)
    if kind == "S":
        w, dof = (Q(1, 2), 1) if selfconj else (Q(1), 2)     # weight relative to a complex scalar
    else:
        w, dof = (Q(2), 2) if selfconj else (Q(4), 4)        # one Weyl fermion counts as two complex scalars
    return dof * d * n, (w * Q(1, 5) * Y ** 2 * d * n, w / 3 * Q(n ** 3 - n, 12) * d, w / 3 * t * n)


def integral(p, q, n, Y):
    """Colour-singlet bound states have integer charge: triality fixes Y + T3 modulo 1."""
    return (6 * Y + 2 * (p - q) - 3 * (n - 1)) % 6 == 0


GUT = {(0, 0, 2): {3}, (1, 0, 1): {-2, 4}, (1, 0, 2): {1, -5}, (0, 0, 1): {6}, (2, 0, 1): {-4}, (0, 0, 3): {0, 6},
       (1, 1, 1): {0}}


def table(card, top):
    out = []
    for p in range(top):
        for q in range(p + 1):
            d = (p + 1) * (q + 1) * (p + q + 2) // 2
            for n in range(1, top // d + 1):
                if card == "U2":
                    six = GUT.get((p, q, n), ())
                else:
                    best = min(abs(k) for k in range(-6, 7) if integral(p, q, n, Q(k, 6)))
                    six = (best,)       # sign is irrelevant; larger |Y| only raises b1 further
                for k in six:
                    for kind in "SF":
                        c, b = shift(p, q, n, Q(k, 6), kind)
                        if c <= top and any(b):
                            out.append((c, b, (p, q, n, k, kind)))
    return sorted(out)


def bound(l, sets, box, xmin):
    """Exact maximum of the certificate function; it is convex in x, so the ends suffice."""
    base = sum(max(a * lo, a * hi) for a, (lo, hi) in zip(l, box))
    gain = sum(max(Q(0), -sum(a * c for a, c in zip(l, b))) for b in sets)
    drift = sum(a * c for a, c in zip(l, B0))
    return base + max(-x * drift + gain * (x - LO) for x in (xmin, HI))


def directions(free):
    out = set()
    for a, b in product(range(-60, 61), repeat=2):
        if (a or b) and gcd(a, b) == 1 and not (free and a < 0):     # free s >= 0 lowers equation 1: need l1 >= 0
            out.add((a, b, -a - b))
    return sorted(out, key=lambda l: max(map(abs, l)))


def check(c):
    box, xmin, D, card = inputs(Q(c["delta"])), Q(c["xmin"]), c["cost"], c["kind"]
    x, cost = Q(c["x"]), 0
    rng = [[lo - b * x, hi - b * x] for (lo, hi), b in zip(box, B0)]
    if not xmin <= x <= HI:
        return "fail", "scale"
    for p, q, n, Y, kind, t in c["content"]:
        Y, t = Q(Y), Q(t)
        if not integral(p, q, n, Y) or t < 0 or t > x - LO:
            return "fail", "multiplet"
        if card == "U2" and 6 * Y not in GUT.get((p, q, n), ()):
            return "fail", "not in the SU(5) list"
        k, b = shift(p, q, n, Y, kind)
        cost += k
        rng = [[lo - s * t, hi - s * t] for (lo, hi), s in zip(rng, b)]
    if max([lo for lo, _ in rng] + [Q(1)]) > min(hi for _, hi in rng):
        return "fail", "couplings do not meet"
    if cost != D:
        return "fail", f"cost {cost}"
    cat, dirs, pool = table(card, D - 1), directions(card == "U1"), []
    fl = [[(float(sum(a * z for a, z in zip(l, B0)))), [float(-sum(a * z for a, z in zip(l, b))) for _, b, _ in cat],
           float(sum(max(a * lo, a * hi) for a, (lo, hi) in zip(l, box)))] for l in dirs]
    n = [0, 0]
    small, xs = min(z[0] for z in cat), (float(xmin), float(HI))
    miss = []

    def excluded(idx):
        sets = [cat[i][1] for i in idx]
        for l in pool:
            if bound(l, sets, box, xmin) < 0:
                return True
        best = min(range(len(dirs)), key=lambda j: (fl[j][2] + max(-x * fl[j][0] + (x - float(LO)) * sum(
            max(0.0, fl[j][1][i]) for i in idx) for x in xs)) / max(map(abs, dirs[j])))
        if bound(dirs[best], sets, box, xmin) < 0:
            pool.insert(0, dirs[best])
            return True
        return False

    def rec(i, left, idx):
        if left < small:
            n[0] += 1
            if not excluded(idx):
                miss.append([cat[j][2] for j in idx])
            return
        for j in range(i, len(cat)):
            if cat[j][0] <= left:
                rec(j, left - cat[j][0], idx + [j])
        # leaving `left` unused while something later in the order no longer fits is covered by a larger set
    rec(0, D - 1, [])
    if miss:
        return "unknown", f"no certificate for {len(miss)} of {n[0]} sets, e.g. {miss[0]}"
    return "pass", f"{n[0]} maximal sets excluded by {len(pool)} certificates {pool[:6]}"


if __name__ == "__main__":
    v, why = check(json.load(sys.stdin))
    print(json.dumps({"verdict": v, "diagnostic": why}))
