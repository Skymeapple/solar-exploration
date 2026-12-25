#!/usr/bin/env python3
"""Independent reference: CH4(l)/O2(l) rocket performance computed with Cantera.

Writes data/ref/cantera_rocket.csv. `set` = `same` uses the simulator's species list,
`full` uses every C/H/O gas species in nasa_gas.yaml (measures truncation error).
"""
import csv, math, pathlib
import cantera as ct
from scipy.optimize import brentq, minimize_scalar
from gen_thermo import NAMES

H_CH4L, H_O2L = -89.233e6, -12.979e6           # J/kmol, NBP liquids (NASA CEA reactant library)
M_CH4, M_O2 = 12.011 + 4 * 1.008, 2 * 15.999
G0 = 9.80665
allsp = ct.Species.list_from_file("nasa_gas.yaml")
cho = [s for s in allsp if {k.upper() for k in s.composition} <= {"C", "H", "O"} and s.charge == 0]
sets = {"same": [s for s in cho if s.name in NAMES], "full": cho}
assert len(sets["same"]) == len(NAMES), "species list mismatch"

def case(species, of, pc, eps, frozen):
    g = ct.Solution(thermo="ideal-gas", species=species)
    n_f, n_o = 1 / M_CH4, of / M_O2
    h = (n_f * H_CH4L + n_o * H_O2L) / (1 + of)
    X = {"CH4": n_f, "O2": n_o}
    g.TPX = 3500, pc, X
    g.equilibrate("TP", solver="auto", rtol=1e-10)
    g.HP = h, pc
    g.equilibrate("HP", solver="auto", rtol=1e-11, max_steps=5000)
    Tc, s, Yc, mw, h0 = g.T, g.s, g.Y.copy(), g.mean_molecular_weight, g.h
    xs = {n: g[n].X[0] for n in ("H2O", "CO2", "CO", "OH")}
    def at(p):
        if frozen: g.SPY = s, p, Yc
        else:
            g.SP = s, p; g.equilibrate("SP", solver="auto", rtol=1e-11, max_steps=5000)
        u = math.sqrt(max(2 * (h0 - g.h), 0)); return g.density * u, u, g.T
    r = minimize_scalar(lambda x: -at(x * pc)[0], bounds=(0.4, 0.7), method="bounded",
                        options=dict(xatol=1e-7))
    flux, cstar = -r.fun, pc / -r.fun
    x = brentq(lambda lp: flux / at(math.exp(lp))[0] - eps, math.log(pc * 1e-5), math.log(pc * 0.3), xtol=1e-11)
    pe = math.exp(x); _, ue, Te = at(pe)
    ivac = (ue + pe * eps / flux) / G0
    return dict(Tc=Tc, mw=mw, cstar=cstar, pe=pe, Te=Te, ivac=ivac, **{"x" + k: v for k, v in xs.items()})

rows = []
for of, pc, eps in [(2.8, 7e6, 40), (3.2, 20e6, 34.34), (3.6, 30e6, 34.34), (3.6, 30e6, 100),
                    (3.6, 1e6, 20), (4.0, 30e6, 34.34), (4.6, 10e6, 60)]:
    for frozen in (0, 1):
        for name in ("same", "full"):
            rows.append(dict(set=name, frozen=frozen, of=of, pc=pc, eps=eps, **case(sets[name], of, pc, eps, frozen)))
p = pathlib.Path(__file__).parent.parent / "data/ref/cantera_rocket.csv"
with p.open("w", newline="") as fh:
    w = csv.DictWriter(fh, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print("wrote", p, "cantera", ct.__version__, "full-set species:", len(cho))
