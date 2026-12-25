"""Arbiter A, cards P1 and P2: products of SU(n) factors. Dynkin labels and a pruned dynamic programme over all irreps."""
import itertools, json, sys
from arbiter_a import anomaly, dim, irreps


def one(n):
    return (0,) * (n - 1)


def charge(a):
    """Cubic index for n >= 3; for SU(2) the Dynkin index (doublet = 1), of which only the parity matters."""
    if len(a) == 1:
        d = a[0] + 1
        return d * (d * d - 1) // 6
    return anomaly(a) if any(a) else 0


def vec(ns, r):
    ds, tot = [dim(a) for a in r], 1
    for d in ds:
        tot *= d
    return tot, tuple(charge(a) * (tot // d) % (2 if n == 2 else 1 << 62) if n == 2 else charge(a) * (tot // d)
                      for n, a, d in zip(ns, r, ds))


def conj(r):
    return tuple(a[::-1] for a in r)


def items(ns, bound):
    """(dim, charges, irrep, complex?, charged under every factor?), one per conjugate pair, largest first."""
    out, lists = [], [[(1, one(n))] + sorted((dim(a), a) for a in irreps(n, bound)) for n in ns]

    def rec(i, d, r):
        if i == len(ns):
            r = tuple(r)
            if r >= conj(r) and any(map(any, r)):
                tot, v = vec(ns, r)
                cx = r != conj(r)
                if cx or any(v):
                    out.append((tot, v, r, cx, all(map(any, r))))
            return
        for e, a in lists[i]:
            if d * e > bound:
                break
            rec(i + 1, d * e, r + [a])
    rec(0, 1, [])
    return sorted(out, reverse=True)


def minimum(ns, bound, tied):
    """Least dimension <= bound, and all minimizers. `tied`: need a complex irrep charged under every factor."""
    its = items(ns, bound)
    flag = [cx and (al or not tied) for _, _, _, cx, al in its]
    k = len(ns)
    # best charge per dimension still available, as integers scaled by S, rounded up: a safe lower bound on cost
    S, rho = 10 ** 6, [[0] * k for _ in range(len(its) + 1)]
    more = [False] * (len(its) + 1)
    for i in range(len(its) - 1, -1, -1):
        d, v = its[i][:2]
        rho[i] = [max(rho[i + 1][j], -(-abs(v[j]) * S // d)) for j in range(k)]
        more[i] = more[i + 1] or flag[i]

    def alive(i, x, ok, c):
        if not ok and not more[i]:
            return False
        for j in range(k):
            if x[j]:
                if rho[i][j] == 0 or c + abs(x[j]) * S // rho[i][j] > bound:
                    return False
        return True
    state = {((0,) * k, False): (0, [()])}
    for i, (d, v, r, cx, _) in enumerate(its):
        new = {}
        for (x, ok), (c, ws) in state.items():
            top = (bound - c) // d if cx else min(1, (bound - c) // d)
            for m in range(-top if cx else 0, top + 1):
                y = tuple((x[j] + m * v[j]) % 2 if ns[j] == 2 else x[j] + m * v[j] for j in range(k))
                cost, ok2 = c + abs(m) * d, ok or (m != 0 and flag[i])
                if not alive(i + 1, y, ok2, cost):
                    continue
                old = new.get((y, ok2))
                if old is None or cost < old[0]:
                    new[y, ok2] = (cost, [w + ((r, m),) if m else w for w in ws])
                elif cost == old[0]:
                    old[1].extend(w + ((r, m),) if m else w for w in ws)
        state = new
    best = state.get(((0,) * k, True))
    if best is None:
        return None, []

    def neg(w):
        return tuple((r, -m if r != conj(r) else m) for r, m in w)
    return best[0], sorted({max(w, neg(w)) for w in best[1]})


def check_witness(ns, w, tied):
    tot, ch, net = 0, [0] * len(ns), {}
    for *r, m in w:
        r = tuple(map(tuple, r))
        if len(r) != len(ns) or any(len(a) != n - 1 or min(a) < 0 for a, n in zip(r, ns)) or m <= 0:
            return None, "malformed witness"
        d, v = vec(ns, r)
        tot += m * d
        ch = [c + m * x for c, x in zip(ch, v)]
        if r != conj(r) and (all(map(any, r)) or not tied):
            net[max(r, conj(r))] = net.get(max(r, conj(r)), 0) + (m if r > conj(r) else -m)
    if any(c % 2 if n == 2 else c for c, n in zip(ch, ns)):
        return None, f"anomalous: {ch}"
    if not any(net.values()):
        return None, "no net complex irrep of the required kind"
    return tot, ""


def p1(c):
    ns = (c["M"], c["N"])
    tot, why = check_witness(ns, c["witness"], True)
    if tot != c["min"]:
        return False, why or f"witness has dimension {tot}"
    best, ws = minimum(ns, tot, True)
    return best == tot, f"minimum {best}, {len(ws)} minimizers: {ws}"


def p2(c):
    m = c["min"]
    tot, why = check_witness(c["group"], c["witness"], False)
    if tot != m:
        return False, why or f"witness has dimension {tot}"
    found = {}
    for k in (1, 2, 3):
        for ns in itertools.combinations_with_replacement(range(2, m + 1), k):
            if max(ns) > 2:
                best, ws = minimum(ns, m, False)
                if best is not None:
                    for w in ws:            # keep the part of the group that acts
                        act = [j for j in range(k) if any(any(r[j]) for r, _ in w)]
                        key = (best, tuple(ns[j] for j in act), tuple((tuple(r[j] for j in act), x) for r, x in w))
                        found[key] = 1
    s = sorted(found)
    ok = bool(s) and s[0][0] == m and {g for _, g, _ in s} == {tuple(c["group"])}
    return ok, f"{len(s)} contents up to {m} over products of at most 3 factors: {s}"


if __name__ == "__main__":
    c = json.load(sys.stdin)
    ok, why = {"P1": p1, "P2": p2}[c["kind"]](c)
    print(json.dumps({"verdict": "pass" if ok else "fail", "diagnostic": why}))
