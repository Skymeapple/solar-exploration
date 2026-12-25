"""Tier-2 numerical check (needs scipy): do the one-loop minimizers still unify at two loops?

Gauge two-loop terms only (Machacek-Vaughn), Yukawa couplings neglected, one-loop matching at each threshold.
Prints the largest M_G each content reaches with inputs inside the 3 sigma boxes, at one and at two loops.
"""
from fractions import Fraction as F
from math import exp, log, pi
from scipy.optimize import linprog
import arbiter_a4 as a

B2 = [[199 / 50, 27 / 10, 44 / 5], [9 / 10, 35 / 6, 12], [11 / 10, 9 / 2, -26]]
CG = (0, 2, 3)
MZ = 91.188


def two(p, q, n, Y, kind):
    d3, t3 = a.su3(p, q)
    real = p == q and n % 2 and Y == 0
    C = (0.6 * float(Y) ** 2, (n * n - 1) / 4, (p * p + q * q + p * q) / 3 + p + q)
    S = (0.6 * float(Y) ** 2 * d3 * n, n * (n * n - 1) / 12 * d3, float(t3) * n)
    w = (0.5 if real else 1) * (1 if kind == "S" else 1)
    if kind == "S":         # complex scalar: 4 C S, plus 2/3 C(G) S on the diagonal
        return [[w * S[i] * (4 * C[j] + (2 / 3 * CG[i] if i == j else 0)) for j in range(3)] for i in range(3)]
    return [[2 * w * S[i] * (2 * C[j] + (10 / 3 * CG[i] if i == j else 0)) for j in range(3)] for i in range(3)]


def shifts(items, x, ts, start):
    """Two-loop minus one-loop value of 1/alpha_i at M_G. RK4 in s = ln(mu/M_Z)/2pi."""
    one = [[float(z) for z in a.item(*it)[1]] for it in items]
    tw = [two(*it) for it in items]
    on = sorted(x - t for t in ts)
    cuts = [0.0] + [s for s in on if 0 < s < x] + [x]
    y, lin = list(start), list(start)
    for lo, hi in zip(cuts, cuts[1:]):
        act = [k for k in range(len(items)) if x - ts[k] <= lo + 1e-12]
        b = [float(a.BSM[i]) + sum(one[k][i] for k in act) for i in range(3)]
        bb = [[B2[i][j] + sum(tw[k][i][j] for k in act) for j in range(3)] for i in range(3)]
        f = lambda v: [-b[i] - sum(bb[i][j] / v[j] for j in range(3)) / (4 * pi) for i in range(3)]
        N = 200; h = (hi - lo) / N
        for _ in range(N):
            k1 = f(y); k2 = f([u + h / 2 * k for u, k in zip(y, k1)]); k3 = f([u + h / 2 * k for u, k in zip(y, k2)])
            k4 = f([u + h * k for u, k in zip(y, k3)])
            y = [u + h / 6 * (p + 2 * q + 2 * r + s) for u, p, q, r, s in zip(y, k1, k2, k3, k4)]
        lin = [u - b[i] * (hi - lo) for i, u in enumerate(lin)]
    return [u - v for u, v in zip(y, lin)]


def best(items, box, sh, heavy=None):
    """Largest x with the couplings meeting, given shifts sh, with no lower limit on M_G.
    With heavy = k: the largest mass of multiplet k, subject to M_G >= 5e15 GeV."""
    k, A, b = len(items), [], []
    for i in range(3):
        r = [float(a.BSM[i]), 1.0] + [float(a.item(*it)[1][i]) for it in items]
        A.append([-z for z in r]); b.append(-float(box[i][0]) - sh[i])
        A.append(r); b.append(float(box[i][1]) + sh[i])
    for j in range(k):
        r = [0.0] * (2 + k); r[0], r[2 + j] = -1.0, 1.0
        A.append(r); b.append(-float(a.XM))
    obj = [-1.0, 0.0] + [float(j == heavy) for j in range(k)]
    return linprog(obj, A_ub=A, b_ub=b, bounds=[(0.5 if heavy is None else 5.034912, float(a.XMAX)), (1, None)] + [(0, None)] * k)


CASES = {
    "U1 min, cost 21: octet F + quintuplet S": [(1, 1, 1, F(0), "F"), (0, 0, 5, F(0), "S")],
    "U1 rival, cost 21: 2 octet S + quintuplet S": [(1, 1, 1, F(0), "S")] * 2 + [(0, 0, 5, F(0), "S")],
    "cost 17: sextet S + quintuplet S": [(2, 0, 1, F(1, 3), "S"), (0, 0, 5, F(0), "S")],
    "cost 13: octet S + quintuplet S": [(1, 1, 1, F(0), "S"), (0, 0, 5, F(0), "S")],
    "U2 min, cost 25: octet F + triplet F + triplet S":
        [(1, 1, 1, F(0), "F"), (0, 0, 3, F(0), "F"), (0, 0, 3, F(0), "S")],
    "U2 rival, cost 22: octet F + triplet F": [(1, 1, 1, F(0), "F"), (0, 0, 3, F(0), "F")],
    "cost 14: octet S + triplet F": [(1, 1, 1, F(0), "S"), (0, 0, 3, F(0), "F")],
}


def solve(items, box, mid, heavy=None):
    """Fixed point of (masses maximizing M_G) and (two-loop shifts). Returns one-loop x, two-loop x, masses, shifts."""
    sh, first = [0.0] * 3, None
    for it in range(60):
        r = best(items, box, sh, heavy)
        if r.status:
            return first, None, [], sh, 0
        x, ts = r.x[0], list(r.x[2:])
        first = x if it == 0 else first
        new = shifts(items, x, ts, mid)
        if max(abs(p - q) for p, q in zip(new, sh)) < 1e-5:
            break
        sh = [float(p + q) / 2 for p, q in zip(new, sh)]
    else:
        raise OverflowError("no convergence")
    return first, x, [f"{MZ * exp(2 * pi * (x - t)):.1e}" for t in ts], sh, r.x[1]


def scan(job):
    """Two-loop reach of one content; used for every cheaper set that unifies once the boxes are widened by 5/2."""
    cat, s = job
    if not a.can_unify([(m, cat[i][1]) for i, m in s.items()], a.boxes(F(5, 2)), F("5.034912"), False):
        return None
    box = a.boxes(F(0))
    items = [(*cat[i][2], cat[i][3]) for i, m in s.items() for _ in range(m)]
    try:
        one, x = solve(items, box, [float(sum(z) / 2) for z in box])[:2]
        return x if x is not None else "never meet, 1-loop" if one is None else "never meet, 2-loop", [(it[:3], str(it[3]), it[4]) for it in items]
    except OverflowError:
        return "failed", items


if __name__ == "__main__":
    box = a.boxes(F(0))
    mid = [float(sum(z) / 2) for z in box]
    show = lambda x: "none" if x is None else f"{MZ * exp(2 * pi * x):.2e}"
    for name, items in CASES.items():
        one, x, ms, sh, u = solve(items, box, mid)
        print(f"{name:50s} max M_G 1-loop {show(one)}  2-loop {show(x)}  masses {ms}  1/alpha_G {u:.1f}"
              f"  shifts {[round(z, 2) for z in sh]}")
    for name in ("U1 min, cost 21: octet F + quintuplet S", "U2 min, cost 25: octet F + triplet F + triplet S"):
        for loops in (1, 2):
            for k, it in enumerate(CASES[name]):
                if loops == 1:
                    r = best(CASES[name], box, [0.0] * 3, k)
                    m = f"{MZ * exp(2 * pi * (r.x[0] - r.x[2 + k])):.1e}"
                else:
                    m = solve(CASES[name], box, mid, k)[2][k]
                print(f"  heaviest {it[:3]} {it[4]} in '{name[:6]}' at {loops} loop(s), M_G >= 5e15: {m} GeV")
    from multiprocessing import Pool
    for card, D in (("U1", 21), ("U2", 25)):
        cat = a.catalogue(card, D - 1)
        jobs = [(cat, s) for s in a.multisets(cat, D - cat[0][0], D - 1)]
        with Pool(4) as p:
            res = [r for r in p.map(scan, jobs, 8) if r]
        ok = sorted((r for r in res if isinstance(r[0], float)), key=lambda r: -r[0])
        print(card, "maximal cheaper sets", len(jobs), "plausible", len(res), "reach computed", len(ok), "others",
              {k: sum(r[0] == k for r in res) for k in {r[0] for r in res if isinstance(r[0], str)}},
              "reaching 5e15 GeV:", sum(r[0] >= 5.034912 for r in ok))
        for r in ok[:5]:
            print("   ", show(r[0]), r[1])
