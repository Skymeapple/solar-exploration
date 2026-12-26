"""Arbiter A, card G2s: antisymmetric irreps including the self-conjugate [N/2]. Extends arbiter_a, left unchanged."""
import json, sys
from math import comb, gcd
from arbiter_a import ak, fam


def solutions(n, bound):
    ks = list(range(2, n // 2 + 1))
    out = []

    def rec(i, cost, an, f, acc):
        if i == len(ks):
            v = (-an,) + acc
            tot = cost + abs(an) * n
            if tot <= bound and f == 3 and gcd(*v) == 1:
                out.append((tot, n, v))
            return
        k = ks[i]
        top = (bound - cost) // comb(n, k)
        for m in range(0 if 2 * k == n else -top, top + 1):
            rec(i + 1, cost + abs(m) * comb(n, k), an + m * ak(n, k), f + m * fam(n, k), acc + (m,))
    rec(0, 0, 0, 0, ())
    return out


if __name__ == "__main__":
    c = json.load(sys.stdin)
    m, found, n = c["min"], [], 6
    while comb(n, 2) <= m:          # three families need some [k], 2 <= k <= N-2, of dimension >= C(N,2)
        found += solutions(n, m)
        n += 1
    found.sort()
    ok = bool(found) and found[0][0] == m and (m, c["N"], tuple(c["content"])) in found
    print(json.dumps({"verdict": "pass" if ok else "fail", "diagnostic": f"N=6..{n-1}, up to {m}: {found}"}))
