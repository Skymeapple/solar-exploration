"""Arbiter B, card G2s: antisymmetric irreps including the self-conjugate [N/2]. Extends arbiter_b, left unchanged."""
import itertools, json, sys
from math import comb, gcd
from arbiter_b import index3, ten_minus_tenbar


def solutions(n, lim):
    ks = range(1, n // 2 + 1)
    rng = [range(0 if 2 * k == n else -(lim // comb(n, k)), lim // comb(n, k) + 1) for k in ks]
    data = [(comb(n, k), index3((1,) * k, n), *ten_minus_tenbar(n, k)) for k in ks]
    out = []
    for v in itertools.product(*rng):
        cost = sum(abs(x) * d[0] for x, d in zip(v, data))
        if cost <= lim and all(sum(x * d[j] for x, d in zip(v, data)) == t for j, t in ((1, 0), (2, 3), (3, 3))) \
                and gcd(*v) == 1:
            out.append((cost, n, v))
    return out


if __name__ == "__main__":
    c = json.load(sys.stdin)
    m = c["min"]
    s = sorted(x for n in range(6, m + 2) if n * (n - 1) // 2 <= m for x in solutions(n, m))
    ok = bool(s) and s[0][0] == m and (m, c["N"], tuple(c["content"])) in s
    print(json.dumps({"verdict": "pass" if ok else "fail", "diagnostic": f"solutions up to {m}: {s}"}))
