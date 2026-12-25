"""Generator for cards U1 and U2 (needs scipy). Floating-point search; writes proposals_u.json for the ledger to seal."""
import json, os
from fractions import Fraction as F
from scipy.optimize import linprog
import arbiter_a4 as a      # multiplet arithmetic only; arbiter B shares none of it


def solve(bs, box, xmin):
    """Maximize the margin eps. Variables x, u, eps, t_k."""
    k = len(bs)
    A, b = [], []
    for i in range(3):              # lo + eps <= value + u <= hi - eps, where value = b x + sum(delta_b t)
        row = [float(a.BSM[i]), 1.0]
        t = [float(z[i]) for z in bs]
        A.append([-r for r in row] + [1.0] + [-r for r in t]); b.append(-float(box[i][0]))
        A.append(row + [1.0] + t); b.append(float(box[i][1]))
    for j in range(k):
        r = [0.0] * (3 + k); r[0], r[3 + j] = -1.0, 1.0
        A.append(r); b.append(-float(a.XM))
    r = linprog([0, 0, -1] + [0] * k, A_ub=A, b_ub=b,
                bounds=[(float(xmin) + 1e-9, float(a.XMAX) - 1e-9), (1, None), (None, 1)] + [(0, None)] * k)
    return r


def search(card, delta, xmin):
    box = a.boxes(F(delta))
    for D in range(3, 60):
        cat = a.catalogue(card, D)
        for s in a.multisets(cat, D, D):
            idx = [i for i, m in s.items() for _ in range(m)]
            r = solve([cat[i][1] for i in idx], box, F(xmin))
            if r.status == 0 and r.x[2] > 1e-7:
                f = lambda v: str(F(v).limit_denominator(10 ** 9))
                return dict(kind=card, delta=delta, xmin=xmin, cost=D, x=f(r.x[0]),
                            content=[[*cat[i][2][:3], str(cat[i][2][3]), cat[i][3],
                                      f(max(0.0, min(t, r.x[0] - float(a.XM) - 1e-8)))] for i, t in zip(idx, r.x[3:])])


if __name__ == "__main__":
    out = [search(c, d, x) for c in ("U1", "U2") for x in ("5.034912", "5.145230") for d in ("0", "1/2", "1", "3/2")]
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "proposals_u.json"), "w"), indent=1)
    for o in out:
        print(o["kind"], "x>=", o["xmin"], "delta", o["delta"], "cost", o["cost"],
              [(tuple(z[:3]), z[3], z[4]) for z in o["content"]])
