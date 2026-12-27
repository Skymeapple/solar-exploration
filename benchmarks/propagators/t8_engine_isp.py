"""Test 8: LOX/CH4 engine specific impulse from thermochemistry, two independent codes.

  * Our implementation on Cantera (GRI-Mech 3.0 species): adiabatic equilibrium
    combustion at chamber pressure, then isentropic expansion either in shifting
    equilibrium or frozen at chamber composition. The throat is located as the
    maximum of mass flux, the exit by the requested area ratio.
  * Reference: NASA CEA through RocketCEA (same assumptions: infinite-area
    combustor, propellants injected as LOX at 90.17 K and liquid CH4 at 111.64 K).
Then a Raptor-class design-point sweep (chamber pressure, mixture ratio, nozzle
area ratio). The ideal numbers are turned into delivered Isp with an efficiency
factor that is an ASSUMPTION (range given), not a measured engine property.
"""
import json, os
import numpy as np
import cantera as ct
from scipy.optimize import brentq, minimize_scalar
from rocketcea.cea_obj import CEA_Obj

HERE = os.path.dirname(os.path.abspath(__file__))
G0 = 9.80665
BAR = 1e5
PSI = 6894.757
# Injection enthalpies of the cryogenic liquids (NASA CEA thermo data, J/mol):
H_LOX = -12979.0      # O2(L) at 90.17 K
H_LCH4 = -89233.0     # CH4(L) at 111.643 K
M_O2, M_CH4 = 31.9988e-3, 16.04246e-3


def chamber(pc, mr, gas):
    """Equilibrium chamber state for mixture ratio mr = m_O2 / m_CH4."""
    y_o, y_f = mr / (1 + mr), 1 / (1 + mr)
    h = y_o * H_LOX / M_O2 + y_f * H_LCH4 / M_CH4            # J/kg of mixture
    y0 = {"O2": y_o, "CH4": y_f}

    def dh(T):  # the cold liquids sit below any frozen-reactant state, so solve on T at equilibrium
        gas.TPY = T, pc, y0
        gas.equilibrate("TP")
        return gas.h - h
    brentq(dh, 1500.0, 4500.0, xtol=1e-6)
    return gas


def expand(gas0, p, frozen):
    g = ct.Solution("gri30.yaml")
    g.TPY = gas0.T, gas0.P, gas0.Y
    s, h0 = gas0.s, gas0.h
    g.SP = s, p                                             # composition held fixed
    if not frozen:
        g.equilibrate("SP")
    v = np.sqrt(max(2 * (h0 - g.h), 0.0))
    return g, v


def performance(pc, mr, eps, frozen=False, pa=0.0):
    gas = chamber(pc, mr, ct.Solution("gri30.yaml"))

    def flux(p):
        g, v = expand(gas, p, frozen); return g.density * v
    th = minimize_scalar(lambda x: -flux(x * pc), bounds=(0.35, 0.75), method="bounded",
                         options={"xatol": 1e-7})
    g_star = -th.fun

    def area_ratio(p):
        return g_star / flux(p)
    pe = brentq(lambda x: area_ratio(x * pc) - eps, 1e-7, th.x * 0.999, xtol=1e-12) * pc
    ge, ve = expand(gas, pe, frozen)
    isp_vac = (ve + pe / (ge.density * ve)) / G0
    isp_amb = (ve + (pe - pa) / (ge.density * ve)) / G0
    cstar = pc / g_star
    return {"Tc": gas.T, "Isp_vac": isp_vac, "Isp_amb": isp_amb, "cstar": cstar, "pe_bar": pe / BAR,
            "Te": ge.T}


cea = CEA_Obj(oxName="LOX", fuelName="CH4")
out = {"comparison": [], "design": {}}

# ---- 1. code-to-code comparison ------------------------------------------
print("Cantera (ours) vs NASA CEA, vacuum Isp [s]")
print(f"{'Pc bar':>7}{'O/F':>6}{'eps':>6}{'mode':>8}{'ours':>9}{'CEA':>9}{'diff %':>8}{'Tc ours':>9}{'Tc CEA':>8}")
worst = 0.0
for pc in (100, 200, 300):
    for mr in (2.8, 3.2, 3.6, 4.0):
        for eps in (40, 150):
            for frozen in (False, True):
                ours = performance(pc * BAR, mr, eps, frozen)
                ref = cea.get_Isp(Pc=pc * BAR / PSI, MR=mr, eps=eps, frozen=int(frozen), frozenAtThroat=0)
                tc_ref = cea.get_Tcomb(Pc=pc * BAR / PSI, MR=mr) / 1.8
                d = 100 * (ours["Isp_vac"] / ref - 1)
                worst = max(worst, abs(d))
                out["comparison"].append({"Pc_bar": pc, "MR": mr, "eps": eps, "frozen": frozen,
                                          "Isp_ours": ours["Isp_vac"], "Isp_CEA": ref, "diff_pct": d,
                                          "Tc_ours": ours["Tc"], "Tc_CEA": tc_ref})
                if eps == 150 or mr in (3.6,):
                    print(f"{pc:7d}{mr:6.1f}{eps:6d}{'frozen' if frozen else 'shift':>8}"
                          f"{ours['Isp_vac']:9.2f}{ref:9.2f}{d:8.3f}{ours['Tc']:9.0f}{tc_ref:8.0f}")
print(f"worst |difference| over {len(out['comparison'])} cases: {worst:.3f} %")
out["max_abs_diff_pct"] = worst

# ---- 2. Raptor-class design sweep (CEA, shifting equilibrium) ---------------
print("\nDesign sweep (CEA, shifting): ideal vacuum Isp [s]")
sweep = {}
for pc in (200, 250, 300, 350):
    best = max(((cea.get_Isp(Pc=pc * BAR / PSI, MR=mr, eps=90), mr) for mr in np.arange(2.6, 4.21, 0.05)))
    sweep[pc] = {"best_MR_eps90": round(float(best[1]), 2), "Isp_at_best": best[0],
                 "Isp_MR3.6": {eps: cea.get_Isp(Pc=pc * BAR / PSI, MR=3.6, eps=eps) for eps in (35, 60, 90, 120, 200)}}
    print(f"  Pc {pc} bar: best O/F at eps 90 = {best[1]:.2f} ({best[0]:.1f} s); at O/F 3.6: " +
          ", ".join(f"eps {e}: {v:.1f}" for e, v in sweep[pc]["Isp_MR3.6"].items()))
out["design"]["sweep"] = sweep

# Sea-level nozzle check: ideal Isp at 1 atm for a sea-level-sized nozzle
sl = {eps: performance(300 * BAR, 3.6, eps, False, pa=101325.0) for eps in (25, 35, 45)}
for eps, r in sl.items():
    print(f"  sea-level nozzle eps {eps}: Isp(1 atm) {r['Isp_amb']:.1f} s, Isp(vac) {r['Isp_vac']:.1f} s, "
          f"exit pressure {r['pe_bar']:.2f} bar")
out["design"]["sea_level"] = {str(k): v for k, v in sl.items()}

# Delivered Isp: ideal shifting x efficiency (ASSUMED 0.94-0.97 for a large staged-combustion engine)
ideal_vac = cea.get_Isp(Pc=300 * BAR / PSI, MR=3.6, eps=90)
ideal_sl = sl[35]["Isp_amb"]
out["design"]["reference"] = {
    "Pc_bar": 300, "MR": 3.6, "vac_eps": 90, "sl_eps": 35,
    "ideal_vac_Isp": ideal_vac, "ideal_sl_Isp": ideal_sl,
    "efficiency_assumed": [0.94, 0.97],
    "delivered_vac_Isp_range": [0.94 * ideal_vac, 0.97 * ideal_vac],
    "delivered_sl_Isp_range": [0.94 * ideal_sl, 0.97 * ideal_sl],
}
r = out["design"]["reference"]
print(f"\nReference point Pc 300 bar, O/F 3.6: ideal vac Isp (eps 90) {ideal_vac:.1f} s -> delivered "
      f"{r['delivered_vac_Isp_range'][0]:.0f}-{r['delivered_vac_Isp_range'][1]:.0f} s at eta 0.94-0.97; "
      f"sea level (eps 35) {ideal_sl:.1f} s -> {r['delivered_sl_Isp_range'][0]:.0f}-{r['delivered_sl_Isp_range'][1]:.0f} s")
json.dump(out, open(os.path.join(HERE, "results", "t8.json"), "w"), indent=1, default=float)
