"""Arbiter B. Partitions, hook-content dimensions, cubic index by U(1) branching, depth-first search.

Shares no code or formula with arbiter A. The cubic index is computed from the definition: tr(Y^3) for
Y = diag(1,...,1,-(N-1)), by branching SU(N) -> SU(N-1) x U(1) and summing over interlacing partitions.
"""
import itertools, json, sys
from functools import lru_cache
from math import comb, gcd

VERSION = "B-1"


@lru_cache(None)
def hdim(p, n):
    """dim of the GL(n) irrep with partition p, by hook-content."""
    conj = [sum(1 for x in p if x > j) for j in range(p[0])] if p and p[0] else []
    num = den = 1
    for i, row in enumerate(p):
        for j in range(row):
            num *= n + j - i
            den *= row - j + conj[j] - i - 1
    return num // den


def index3(p, n):
    p = tuple(p) + (0,) * (n - len(p))
    tot = 0
    for q in itertools.product(*[range(p[i + 1], p[i] + 1) for i in range(n - 1)]):
        y = sum(q) - (n - 1) * (sum(p) - sum(q))
        tot += hdim(q, n - 1) * y ** 3
    unit = (n - 1) - (n - 1) ** 3
    assert tot % unit == 0
    return tot // unit


def conj_part(p, n):
    p = tuple(p) + (0,) * (n - len(p))
    q = tuple(p[0] - x for x in reversed(p))
    return q


def parts(n, bound):
    """Partitions with < n rows and dim <= bound, grown by adding columns no longer than the last one."""
    out = []

    def rec(cols):
        for h in range(1, (cols[-1] if cols else n - 1) + 1):
            c = cols + [h]
            p = tuple(sum(1 for x in c if x > i) for i in range(n))
            if hdim(p, n) <= bound:
                out.append(p)
                rec(c)
    rec([])
    return out


def solve(n, bound, strict):
    """All net contents with dimension < bound (strict) or <= bound, by depth-first search on the big irreps."""
    lim = bound - 1 if strict else bound
    pairs = {}
    for p in parts(n, lim):
        q = conj_part(p, n)
        if q != p:
            pairs[max(p, q)] = (hdim(p, n), index3(max(p, q), n))
    fund = max((1,) + (0,) * (n - 1), conj_part((1,), n))
    it = sorted(((d, a, p) for p, (d, a) in pairs.items() if p != fund), reverse=True)
    fa = pairs[fund][1] if fund in pairs else None
    sols = []

    def rec(i, cost, an, acc):
        if i == len(it):
            if fa is None:
                m = 0
                if an:
                    return
            else:
                m = -an * fa                    # fa = +-1
            c = cost + abs(m) * n
            if c <= lim and (m or acc):
                sols.append((c, acc + ((fund, m),) if m else acc))
            return
        d, a, p = it[i]
        for m in range(-((lim - cost) // d), (lim - cost) // d + 1):
            rec(i + 1, cost + abs(m) * d, an + m * a, acc + ((p, m),) if m else acc)
    rec(0, 0, 0, ())
    return sols


def g1(c):
    n, m = c["N"], c["min"]
    net, tot, an = {}, 0, 0
    for a, k in c["witness"]:
        if len(a) != n - 1 or min(a) < 0 or k <= 0:
            return False, "malformed witness"
        p = tuple(sum(a[i:]) for i in range(n - 1)) + (0,)
        q = conj_part(p, n)
        tot += k * hdim(p, n)
        an += k * index3(p, n)
        if p != q:
            net[max(p, q)] = net.get(max(p, q), 0) + (k if p > q else -k)
    if tot != m or an or not any(net.values()):
        return False, f"bad witness: dim {tot}, anomaly {an}, net {net}"
    low = solve(n, m, True)
    return (not low), f"{len(low)} solutions below {m}" + (f", e.g. {min(low)}" if low else "")


def ten_minus_tenbar(n, k):
    """Weights of [k] restricted to SU(5): choose j of the 5 indices and k-j singlets; j=2 is 10, j=3 is 10bar."""
    cnt = [0] * 6
    for sing in range(0, n - 5 + 1):
        if 0 <= k - sing <= 5:
            cnt[k - sing] += comb(n - 5, sing)
    return cnt[2] - cnt[3], cnt[4] - cnt[1]     # 10 - 10bar, 5bar - 5


def g2_solutions(n, lim):
    """Enumerate by increasing total |multiplicity| cost with a stack; check families from the 5bar count too."""
    ks = list(range(1, (n + 1) // 2))
    data = [(comb(n, k), index3((1,) * k, n), *ten_minus_tenbar(n, k)) for k in ks]
    stack, sols = [((), 0)], []
    while stack:
        v, cost = stack.pop()
        i = len(v)
        if i == len(ks):
            if v and sum(x * d[1] for x, d in zip(v, data)) == 0 \
                    and sum(x * d[2] for x, d in zip(v, data)) == 3 and gcd(*v) == 1:
                assert sum(x * d[3] for x, d in zip(v, data)) == 3
                sols.append((cost, n, v))
            continue
        for x in range(-((lim - cost) // data[i][0]), (lim - cost) // data[i][0] + 1):
            stack.append((v + (x,), cost + abs(x) * data[i][0]))
    return sorted(sols)


def g2(c):
    s = g2_solutions(c["N"], c["min"])
    ok = bool(s) and s[0][0] == c["min"] and (c["min"], c["N"], tuple(c["content"])) in s
    return ok, f"solutions up to {c['min']}: {s}"


def g2all(c):
    s = sorted(x for n in range(6, c["min"] + 2) if n * (n - 1) // 2 <= c["min"] for x in g2_solutions(n, c["min"]))
    ok = bool(s) and s[0][0] == c["min"] and (c["min"], c["N"], tuple(c["content"])) in s
    return ok, f"solutions up to {c['min']} over all N: {s}"


def spinor_dims(bound):
    """Minimal complex irreps outside SU(N): SO(4k+2) half-spinors 2^(2k); E6's 27. Tensors of SO are real."""
    out, k = [], 2
    while 4 ** k <= bound:
        out.append((4 ** k, f"SO({4*k+2})"))
        k += 1
    return out + ([(27, "E6")] if bound >= 27 else [])


def g3(c):
    m = c["min"]
    hits = spinor_dims(m)
    for n in range(3, m + 1):
        hits += [(s[0], f"SU({n})") for s in solve(n, m, False)]
    ok = bool(hits) and min(hits)[0] == m and {h[1] for h in hits} == {c["group"]}
    return ok, f"hits up to {m}: {sorted(hits)}"


CHECK = {"G1": g1, "G2": g2, "G2all": g2all, "G3": g3}
if __name__ == "__main__":
    claim = json.load(sys.stdin)
    ok, why = CHECK[claim["kind"]](claim)
    print(json.dumps({"verdict": "pass" if ok else "fail", "diagnostic": why}))
