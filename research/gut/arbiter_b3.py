"""Arbiter B, cards P1 and P2: products of SU(n) factors. Partitions, branching indices, depth-first search for
anything strictly cheaper than the claim. The single-factor fundamentals are solved for, not searched."""
import itertools, json, sys
from fractions import Fraction
from arbiter_b import conj_part, hdim, index3, parts


def part(labels):
    return tuple(sum(labels[i:]) for i in range(len(labels))) + (0,)


def idx(p, n):
    if n == 2:                      # sum of squared weights / 2; the doublet gives 1
        j = p[0] - p[1]
        return sum(w * w for w in range(-j, j + 1, 2)) // 2
    return index3(p, n) if any(p) else 0


def irr(ns, ps):
    d = 1
    for p, n in zip(ps, ns):
        d *= hdim(p, n)
    return d, [idx(p, n) * (d // hdim(p, n)) for p, n in zip(ps, ns)]


def zero(ns, ch):
    return all(c % 2 == 0 if n == 2 else c == 0 for c, n in zip(ch, ns))


def cheaper(ns, lim, tied):
    """One content of dimension <= lim, or None. Exhaustive."""
    k, triv = len(ns), [(0,) * n for n in ns]
    fund = {tuple((1,) + (0,) * (ns[i] - 1) if i == j else triv[i] for i in range(k)): j for j in range(k)}
    its, seen = [], set()
    single = [[t] + sorted(parts(n, lim), key=lambda p: hdim(p, n)) for t, n in zip(triv, ns)]
    for ps in itertools.product(*single):
        d = 1
        for p, n in zip(ps, ns):
            d *= hdim(p, n)
        if d > lim or ps in seen or not any(map(any, ps)):
            continue
        qs = tuple(conj_part(p, n) for p, n in zip(ps, ns))
        seen |= {ps, qs}
        if ps in fund or qs in fund:
            continue
        d, ch = irr(ns, ps)
        cx = ps != qs
        if not cx and all(n != 2 or c % 2 == 0 for c, n in zip(ch, ns)):
            continue
        its.append((d, ch, ps, cx, cx and (all(map(any, ps)) or not tied)))
    its.sort(key=lambda t: (not t[4], -t[0]))   # irreps that can satisfy the chirality condition come first
    pure_ok = not tied and any(n > 2 for n in ns)
    # largest |charge|/dim among items i.. and the fundamentals
    tail = [[Fraction(1, n) for n in ns] for _ in range(len(its) + 1)]
    for i in range(len(its) - 1, -1, -1):
        tail[i] = [max(t, Fraction(abs(c), its[i][0])) for t, c in zip(tail[i + 1], its[i][1])]

    def rec(i, cost, ch, ok, acc):
        for c, n, t in zip(ch, ns, tail[i]):
            if n > 2 and cost + abs(c) / t > lim:
                return None
        if i == len(its) or (not ok and not its[i][4]):
            if not ok and not pure_ok:
                return None
            if i == len(its):
                tot, fl = cost, ok
                for c, n in zip(ch, ns):
                    m = c % 2 if n == 2 else abs(c)
                    tot += m * n
                    fl = fl or (not tied and n > 2 and m > 0)
                return (tot, acc) if fl and tot <= lim else None
        d, v, ps, cx, good = its[i]
        top = (lim - cost) // d
        for m in (range(-top, top + 1) if cx else range(min(top, 1) + 1)):
            s = rec(i + 1, cost + abs(m) * d, [a + m * b for a, b in zip(ch, v)], ok or (good and m != 0),
                    acc + ((ps, m),) if m else acc)
            if s:
                return s
        return None
    return rec(0, 0, [0] * k, False, ())


def witness(ns, w, tied):
    tot, ch, net = 0, [0] * len(ns), {}
    for *r, m in w:
        if m <= 0 or len(r) != len(ns) or any(len(a) != n - 1 for a, n in zip(r, ns)):
            return None, "malformed"
        ps = tuple(part(a) for a in r)
        qs = tuple(conj_part(p, n) for p, n in zip(ps, ns))
        d, v = irr(ns, ps)
        tot, ch = tot + m * d, [a + m * b for a, b in zip(ch, v)]
        if ps != qs and (not tied or all(map(any, ps))):
            key = min(ps, qs)
            net[key] = net.get(key, 0) + (m if ps == key else -m)
    if not zero(ns, ch):
        return None, f"anomalous {ch}"
    return (tot, "") if any(net.values()) else (None, "not chiral as required")


def p1(c):
    ns = (c["M"], c["N"])
    tot, why = witness(ns, c["witness"], True)
    if tot != c["min"]:
        return False, why or f"dimension {tot}"
    s = cheaper(ns, tot - 1, True)
    return s is None, f"cheaper: {s}"


def p2(c):
    tot, why = witness(c["group"], c["witness"], False)
    if tot != c["min"]:
        return False, why or f"dimension {tot}"
    for k in (1, 2, 3):
        for ns in itertools.combinations_with_replacement(range(2, tot + 1), k):
            if max(ns) > 2:
                s = cheaper(ns, tot - 1, False)
                if s:
                    return False, f"cheaper in {ns}: {s}"
                has = all(ns.count(n) >= c["group"].count(n) for n in set(c["group"]))
                if not has and cheaper(ns, tot, False):
                    return False, f"tie in {ns}"
    return True, f"nothing below {tot}, and no tie without the stated group, over products of at most 3 SU(n)"


if __name__ == "__main__":
    c = json.load(sys.stdin)
    ok, why = {"P1": p1, "P2": p2}[c["kind"]](c)
    print(json.dumps({"verdict": "pass" if ok else "fail", "diagnostic": why}))
