"""Arbiter A. Dynkin labels, Weyl dimension formula, cubic index from sum((lambda+rho)^3), dynamic programme.

Reads one claim (JSON) on stdin, prints a verdict (JSON). Standard library only; exact integers throughout.
"""
import json, sys
from fractions import Fraction
from math import comb, gcd

VERSION = "A-1"


def dim(a):
    """Weyl dimension of the SU(len(a)+1) irrep with Dynkin labels a."""
    n = len(a) + 1
    num = den = 1
    for i in range(n - 1):
        s = 0
        for j in range(i, n - 1):
            s += a[j]
            if s:
                num *= s + j - i + 1
                den *= j - i + 1
    return num // den


def p3(a):
    """Sum of cubes of the traceless vector lambda+rho, times n^3 (integer)."""
    n = len(a) + 1
    l = [sum(a[i:]) + n - 1 - i for i in range(n)]
    t = sum(l)
    return sum((n * x - t) ** 3 for x in l)


def anomaly(a):
    n = len(a) + 1
    f = (1,) + (0,) * (n - 2)
    q = Fraction(dim(a) * p3(a), n * p3(f))
    assert q.denominator == 1
    return int(q)


def irreps(n, bound):
    """All nontrivial irreps with dim <= bound. Complete because dim strictly increases in every label."""
    seen, todo = set(), [(0,) * (n - 1)]
    while todo:
        a = todo.pop()
        for k in range(n - 1):
            b = a[:k] + (a[k] + 1,) + a[k + 1:]
            if b not in seen and dim(b) <= bound:
                seen.add(b)
                todo.append(b)
    return seen


def minimum(n, bound):
    """Least dimension <= bound of a chiral anomaly-free rep, with every minimizer (one per conjugate pair).

    Conjugate pairs and real irreps only add dimension, so each complex pair {r, rbar} carries one signed integer.
    """
    items = [(dim(a), anomaly(a), a) for a in irreps(n, bound) if a > a[::-1]]
    items.sort()
    state = {(0, False): (0, [()])}
    for d, A, a in items:
        new = {}
        for (x, nz), (c, ws) in state.items():
            m = 0
            while c + m * d <= bound:
                for s in ((0,) if m == 0 else (m, -m)):
                    key = (x + s * A, nz or s != 0)
                    cost = c + m * d
                    w2 = [w + ((a, s),) if s else w for w in ws]
                    old = new.get(key)
                    if old is None or cost < old[0]:
                        new[key] = (cost, w2)
                    elif cost == old[0]:
                        old[1].extend(w2)
                m += 1
        state = new
    best = state.get((0, True))
    if best is None:
        return None, []
    canon = {max(tuple(sorted(w)), tuple(sorted((a, -s) for a, s in w))) for w in best[1]}
    return best[0], sorted(canon)


def norm_witness(w):
    """[[labels, multiplicity], ...] -> net signed multiplicities on canonical members of conjugate pairs."""
    net = {}
    for a, m in w:
        a = tuple(a)
        b = a[::-1]
        if a == b:
            continue
        k, s = (a, 1) if a > b else (b, -1)
        net[k] = net.get(k, 0) + s * m
    return {k: v for k, v in net.items() if v}


def check_g1(c):
    n, m = c["N"], c["min"]
    w = c["witness"]
    if any(len(a) != n - 1 or min(a) < 0 or k <= 0 for a, k in w):
        return False, "malformed witness"
    if sum(k * dim(tuple(a)) for a, k in w) != m:
        return False, "witness has the wrong dimension"
    if sum(k * anomaly(tuple(a)) for a, k in w):
        return False, "witness is anomalous"
    if not norm_witness(w):
        return False, "witness is vector-like"
    best, ws = minimum(n, m)
    if best != m:
        return False, f"smaller solution of dimension {best}: {ws}"
    return True, f"exhaustive to {m}; minimizers up to conjugation: {ws}"


# --- G2: totally antisymmetric irreps, SU(5) families
def ak(n, k):
    return anomaly(tuple(int(i == k - 1) for i in range(n - 1)))


def fam(n, k):
    c = lambda j: comb(n - 5, j) if 0 <= j <= n - 5 else 0
    return c(k - 2) - c(k - 3)      # number of 10 minus number of 10bar in [k]


def g2_all(n, bound, families=3):
    """Every net content (n_1..n_K), K < n/2, with cost <= bound."""
    K = (n - 1) // 2
    A = [ak(n, k) for k in range(1, K + 1)]
    F = [fam(n, k) for k in range(1, K + 1)]
    D = [comb(n, k) for k in range(1, K + 1)]
    out = []

    def rec(k, cost, an, f, acc):
        if k == 0:
            m = -an                 # [1] has anomaly 1 and contains no 10
            tot = cost + abs(m) * n
            if tot <= bound and f == families:
                v = (m,) + acc
                if gcd(*v) == 1:
                    out.append((tot, v))
            return
        top = (bound - cost) // D[k]
        for m in range(-top, top + 1):
            rec(k - 1, cost + abs(m) * D[k], an + m * A[k], f + m * F[k], (m,) + acc)
    rec(K - 1, 0, 0, 0, ())
    return sorted(out)


def check_g2(c):
    n, m, v = c["N"], c["min"], tuple(c["content"])
    sols = g2_all(n, m)
    if (m, v) not in sols:
        return False, "content is not a valid solution of that dimension"
    if sols[0][0] != m:
        return False, f"smaller solution {sols[0]}"
    return True, f"exhaustive to {m}; minimizers: {[s[1] for s in sols]}"


def check_g2_all(c):
    """Minimum over every N >= 6. For [k] with 2 <= k <= N-2, dim >= C(N,2), and families need some k >= 2."""
    m = c["min"]
    found, n = [], 6
    while comb(n, 2) <= m:
        found += [(t, n, v) for t, v in g2_all(n, m)]
        n += 1
    found.sort()
    if not found or found[0][0] != m:
        return False, f"minimum is {found[0] if found else None}"
    if (m, c["N"], tuple(c["content"])) not in found:
        return False, "stated minimizer is wrong"
    return True, f"N = 6..{n-1} exhaustive, larger N excluded by C(N,2) > {m}; minimizers {found}"


# --- G3: every simple group
def roots(cartan):
    r = len(cartan)
    pos = {tuple(int(i == j) for j in range(r)) for i in range(r)}
    todo = list(pos)
    while todo:                     # simply laced: b + alpha_i is a root iff <b, alpha_i> = -1
        b = todo.pop()
        for i in range(r):
            if sum(b[j] * cartan[j][i] for j in range(r)) == -1:
                g = b[:i] + (b[i] + 1,) + b[i + 1:]
                if g not in pos:
                    pos.add(g)
                    todo.append(g)
    return pos


def small_complex(cartan, conj, bound):
    R, r = roots(cartan), len(cartan)

    def d(a):
        num = den = 1
        for b in R:
            num *= sum(b[i] * (a[i] + 1) for i in range(r))
            den *= sum(b)
        return num // den
    seen, todo = set(), [(0,) * r]
    while todo:
        a = todo.pop()
        for k in range(r):
            b = a[:k] + (a[k] + 1,) + a[k + 1:]
            if b not in seen and d(b) <= bound:
                seen.add(b)
                todo.append(b)
    return sorted((d(a), a) for a in seen if tuple(a[conj[i]] for i in range(r)) != a)


def graph(r, edges):
    c = [[2 * (i == j) for j in range(r)] for i in range(r)]
    for i, j in edges:
        c[i][j] = c[j][i] = -1
    return c


def check_g3(c):
    """Only SU(N>=3), SO(4k+2) with k>=2 and E6 have complex irreps; the last two have no cubic anomaly."""
    m, hits = c["min"], []
    n = 3
    while n <= m:                   # a nontrivial irrep of SU(N) has dimension >= N
        b, w = minimum(n, m)
        if b is not None:
            hits.append((b, f"SU({n})", str(w)))
        n += 1
    r = 5
    while 2 * r <= m:               # a nontrivial irrep of SO(2r), r >= 5, has dimension >= 2r
        g = graph(r, [(i, i + 1) for i in range(r - 2)] + [(r - 3, r - 1)])
        conj = list(range(r - 2)) + [r - 1, r - 2]
        hits += [(d, f"SO({2*r})", str(a)) for d, a in small_complex(g, conj, m)]
        r += 2
    e6 = graph(6, [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5)])
    hits += [(d, "E6", str(a)) for d, a in small_complex(e6, [4, 3, 2, 1, 0, 5], m)]
    hits.sort()
    ok = bool(hits) and hits[0][0] == m and [h[1] for h in hits] == [c["group"]]
    return ok, f"all chiral anomaly-free minima up to {m}: {hits}"


CHECK = {"G1": check_g1, "G2": check_g2, "G2all": check_g2_all, "G3": check_g3}
if __name__ == "__main__":
    claim = json.load(sys.stdin)
    ok, why = CHECK[claim["kind"]](claim)
    print(json.dumps({"verdict": "pass" if ok else "fail", "diagnostic": why}))
