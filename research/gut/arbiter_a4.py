"""Arbiter A, cards U1 and U2: one-loop unification as a linear programme, decided by an exact rational simplex."""
import json, sys
from fractions import Fraction as F

XM, XMAX = F("0.381149"), F("6.276283")
BSM = (F(41, 10), F(-19, 6), F(-7))


def boxes(delta):
    a, s, g = (F("127.906"), F("127.954")), (F("0.23104"), F("0.23140")), (F("0.1153"), F("0.1207"))
    return [(F(3, 5) * (1 - s[1]) * a[0] - delta, F(3, 5) * (1 - s[0]) * a[1] + delta),
            (s[0] * a[0] - delta, s[1] * a[1] + delta), (1 / g[1] - delta, 1 / g[0] + delta)]


def su3(p, q):
    d = (p + 1) * (q + 1) * (p + q + 2) // 2
    return d, F(d, 8) * (F(p * p + q * q + p * q, 3) + p + q)


def allowed(p, q, n, Y):
    """No fractionally charged free particle: Y = -(p-q)/3 + (n-1)/2 mod 1."""
    return (Y + F(p - q, 3) - F(n - 1, 2)).denominator == 1


def item(p, q, n, Y, kind):
    """(cost, delta b) of one multiplet. kind S or F."""
    d3, t3 = su3(p, q)
    real = p == q and n % 2 == 1 and Y == 0
    u = (1 if real else 2) * (1 if kind == "S" else 4)      # units of a real scalar's contribution
    b = (F(u, 10) * Y * Y * d3 * n, F(u, 6) * F(n * (n * n - 1), 12) * d3, F(u, 6) * t3 * n)
    return d3 * n * (1 if real else 2) * (1 if kind == "S" else 2), b


SU5 = [(0, 0, 2, F(1, 2)), (1, 0, 1, F(-1, 3)), (1, 0, 1, F(2, 3)), (1, 0, 2, F(1, 6)), (0, 0, 1, F(1)),
       (2, 0, 1, F(-2, 3)), (0, 0, 3, F(1)), (1, 1, 1, F(0)), (0, 0, 3, F(0)), (1, 0, 2, F(-5, 6))]


def catalogue(card, top):
    """Every multiplet of cost <= top. U1 lists the smallest |Y| only; the free variable s covers all larger ones."""
    irr = []
    if card == "U2":
        irr = SU5
    else:
        for p in range(top + 1):
            for q in range(p + 1):
                if su3(p, q)[0] > top:
                    break
                for n in range(1, top // su3(p, q)[0] + 1):
                    ys = [F(k, 6) for k in range(-3, 4) if allowed(p, q, n, F(k, 6))]
                    irr.append((p, q, n, min(ys, key=lambda y: (abs(y), y))))
    out = []
    for r in irr:
        for kind in "SF":
            c, b = item(*r, kind)
            if c <= top and any(b):
                out.append((c, b, r, kind))
    return sorted(out, key=lambda z: (z[0], z[2], z[3]))


def feasible(A, b):
    """Is there v >= 0 with A v = b? Phase-1 simplex, Bland's rule, exact."""
    m, n = len(A), len(A[0])
    T = [[x if b[i] >= 0 else -x for x in A[i]] + [F(int(i == j)) for j in range(m)] + [abs(b[i])] for i in range(m)]
    basis = list(range(n, n + m))
    z = [sum(T[i][j] for i in range(m)) if not n <= j < n + m else F(0) for j in range(n + m + 1)]
    while True:
        j = next((j for j in range(n) if z[j] > 0), None)
        if j is None:
            return z[-1] == 0
        r = min((T[i][-1] / T[i][j], basis[i], i) for i in range(m) if T[i][j] > 0)[2]
        pv = T[r][j]
        T[r] = [x / pv for x in T[r]]
        for i in range(m):
            if i != r and T[i][j]:
                f = T[i][j]
                T[i] = [x - f * y if y else x for x, y in zip(T[i], T[r])]
        f = z[j]
        z = [x - f * y if y else x for x, y in zip(z, T[r])]
        basis[r] = j


def can_unify(bs, box, xmin, free_y):
    """bs: list of (multiplicity, delta b). Variables: y=x-xmin, u-1, s, e1..e3, t_k, then slacks."""
    k = len(bs)
    n = 6 + k + 4 + k
    rows, rhs = [], []
    for i in range(3):
        r = [F(0)] * n
        r[0], r[1], r[3 + i] = -BSM[i], F(-1), F(1)
        if i == 0 and free_y:
            r[2] = F(-1)
        for j, (_, b) in enumerate(bs):
            r[6 + j] = -b[i]
        rows.append(r)
        rhs.append(1 - box[i][0] + BSM[i] * xmin)
    for i in range(3):
        r = [F(0)] * n
        r[3 + i] = r[6 + k + i] = F(1)
        rows.append(r)
        rhs.append(box[i][1] - box[i][0])
    r = [F(0)] * n
    r[0] = r[6 + k + 3] = F(1)
    rows.append(r)
    rhs.append(XMAX - xmin)
    for j, (m, _) in enumerate(bs):
        r = [F(0)] * n
        r[6 + j], r[0], r[6 + k + 4 + j] = F(1), F(-m), F(1)
        rows.append(r)
        rhs.append(m * (xmin - XM))
    return feasible(rows, rhs)


def multisets(cat, lo, hi):
    """Multisets of catalogue entries with lo <= cost <= hi, as {index: multiplicity}."""
    def rec(i, left, acc):
        if i == len(cat) or cat[i][0] > left:
            if hi - left >= lo:
                yield dict(acc)
            return
        for m in range(left // cat[i][0] + 1):
            yield from rec(i + 1, left - m * cat[i][0], acc + [(i, m)] if m else acc)
    yield from rec(0, hi, [])


def check(c):
    box, xmin, D, free = boxes(F(c["delta"])), F(c["xmin"]), c["cost"], c["kind"] == "U1"
    x, tot = F(c["x"]), 0
    lo, hi = [], []
    if not xmin <= x <= XMAX:
        return False, "M_G out of range"
    ch = [box[i][0] - BSM[i] * x for i in range(3)], [box[i][1] - BSM[i] * x for i in range(3)]
    for p, q, n, Y, kind, t in c["content"]:
        Y, t = F(Y), F(t)
        if not allowed(p, q, n, Y) or not 0 <= t <= x - XM or kind not in ("S", "F"):
            return False, "bad multiplet"
        if c["kind"] == "U2" and (p, q, n, Y) not in SU5:
            return False, "multiplet not in 5, 10, 15, 24"
        cost, b = item(p, q, n, Y, kind)
        tot += cost
        for side in ch:
            for i in range(3):
                side[i] -= b[i] * t
    if max(max(ch[0]), 1) > min(ch[1]):
        return False, "witness does not unify"
    if tot != D:
        return False, f"witness costs {tot}"
    cat = catalogue(c["kind"], D)
    small = cat[0][0]                   # a set with room for one more multiplet is covered by the larger set
    tried = 0
    for s in multisets([z for z in cat if z[0] < D], D - small, D - 1):
        tried += 1
        if can_unify([(m, cat[i][1]) for i, m in s.items()], box, xmin, free):
            return False, f"cheaper: {[(cat[i][2:], m) for i, m in s.items()]}"
    wins = []
    for s in multisets(cat, D, D):
        bs = [(m, cat[i][1]) for i, m in s.items()]
        if can_unify(bs, box, xmin, False):
            a, z = xmin, XMAX           # highest M_G: feasibility is monotone in the lower limit
            for _ in range(14):
                mid = (a + z) / 2
                a, z = (mid, z) if can_unify(bs, box, mid, False) else (a, mid)
            wins.append(([(*cat[i][2][:3], str(cat[i][2][3]), cat[i][3], m) for i, m in s.items()], round(float(a), 4)))
    return True, f"{tried} maximal cheaper sets excluded; minimizers with max x: {wins}"


if __name__ == "__main__":
    ok, why = check(json.load(sys.stdin))
    print(json.dumps({"verdict": "pass" if ok else "fail", "diagnostic": why}))
