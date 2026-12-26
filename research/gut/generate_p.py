"""Generator for card P1. Knows only [1], [2], {2} and bifundamentals; it proposes, it does not confirm."""
import itertools


def lab(n, *ks):
    a = [0] * (n - 1)
    for k in ks:
        a[k - 1] += 1
    return a


def bar(a):
    return a[::-1]


def propose(M, N):
    """Cheapest anomaly-free content with |multiplicities| <= 3; returns (dimension, witness)."""
    best = None
    one = lambda n: [0] * (n - 1)
    two = lambda n: ([(lab(n, 2), n * (n - 1) // 2, n - 4)] if n > 4 else []) + \
                    ([(lab(n, 1, 1), n * (n + 1) // 2, n + 4)] if n > 2 else [])
    small = [(a, one(N), d, A, 0) for a, d, A in two(M)] + [(one(M), a, d, 0, A) for a, d, A in two(N)]
    for x, y in itertools.product(range(4), range(-3, 4)):
        if M == 2 and y or not (x or y):
            continue                            # (2,Nbar) is the conjugate of (2,N)
        for ms in itertools.product(range(-3, 4), repeat=len(small)):
            am = (x + y) * N + sum(m * s[3] for m, s in zip(ms, small))
            an = (x - y) * M + sum(m * s[4] for m, s in zip(ms, small))
            if M == 2:
                am = 0
            parts = [(lab(M, 1), lab(N, 1), x, M * N), (lab(M, 1), lab(N, N - 1), y, M * N)]
            parts += [(s[0], s[1], m, s[2]) for m, s in zip(ms, small)]
            parts += [(lab(M, 1), one(N), -am, M), (one(M), lab(N, 1), -an, N)]
            if M == 2 and x * N % 2:
                parts.append((lab(2, 1), one(N), 1, 2))
            d = sum(abs(m) * dd for *_, m, dd in parts)
            if best is None or d < best[0]:
                best = (d, [[a, b, m] if m > 0 else [bar(a), bar(b), -m] for a, b, m, _ in parts if m])
    return best
