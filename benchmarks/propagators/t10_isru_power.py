"""Test 10: energy and power budget for making methalox on Mars (ISRU).

Process: CO2 from the atmosphere + water from the ground ->
    electrolysis   2 H2O -> 2 H2 + O2          (4 H2O per CH4: 2 new + 2 recycled)
    Sabatier       CO2 + 4 H2 -> CH4 + 2 H2O   (exothermic)
    net            CO2 + 2 H2O -> CH4 + 2 O2   (O/F 4.0; the engine wants 3.6, so O2 is in surplus)
then liquefaction of CH4 and the O2 the engine needs.

Computed, not assumed: reaction enthalpies / Gibbs energies and the reversible and
thermoneutral cell voltages (Cantera, checked against the textbook 1.229 / 1.481 V),
ideal liquefaction work (Cantera real-fluid CH4 and O2), ideal CO2 compression work,
heating needed to win water from ice or hydrated regolith, the Sun-Mars geometry for
every sol of the production period (Horizons ephemeris + IAU Mars pole), and the
propellant mass and production time (from t9 and t7).
ASSUMED (block below): cell voltage, cryocooler and compressor efficiencies, the water
source, atmospheric transmission, array efficiency and mass, battery figures.
"""
import json, math, os
import numpy as np
import cantera as ct

from horizons_lib import HERE, DAY, AU, horizons, jd, cal

R = lambda f: os.path.join(HERE, "results", f)
F, RGAS = 96485.33212, 8.314462618
M_CH4, M_O2, M_H2O, M_CO2 = 16.04246e-3, 31.9988e-3, 18.01528e-3, 44.0095e-3

# ------------------------------------------------------------------ ASSUMPTIONS
A = {
    "cell_voltage_V": 1.8,          # PEM electrolyser at practical current density (1.6-2.0)
    "cryo_fraction_of_carnot": 0.2, # large cryocoolers (0.1-0.3)
    "compressor_eff": 0.3,          # CO2 acquisition from ~650 Pa, isothermal efficiency
    "co2_pressure_Pa": 650.0, "co2_delivery_Pa": 1.0e5, "T_mars_K": 210.0,
    "excavation_kJ_per_kg": 50.0,   # digging + hauling per kg of material moved
    "aux_fraction": 0.10,           # pumps, controls, thermal control, gas cleanup
    "solar_cell_eff": 0.25, "array_derate": 0.85,     # dust, temperature, wiring
    "array_kg_per_m2": 2.0,
    "battery_roundtrip": 0.90, "battery_Wh_per_kg": 150.0, "battery_DoD": 0.8,
    # daily-mean transmission of sunlight to a horizontal surface (direct + diffuse);
    # rough values for optical depth 0.5 / 1 / 3 (global dust storm), not computed here
    "transmission": {"tau 0.5": 0.70, "tau 1": 0.55, "tau 3 (dust storm)": 0.30},
    "fission_unit_kWe": 40.0, "fission_unit_t": 6.0,  # public NASA design target, not verified
}
WATER_SOURCES = {   # mass fraction of water in the dug material, temperature it must reach
    "ice-rich deposit (90% ice)": {"w": 0.90, "T": 280.0, "mode": "melt"},
    "icy regolith (30% ice)": {"w": 0.30, "T": 280.0, "mode": "melt"},
    "hydrated regolith (8% water, 300 C)": {"w": 0.08, "T": 573.0, "mode": "bake"},
}
# -------------------------------------------------------------------------------
out = {"assumptions": A}

# ---- 1. thermodynamics with Cantera --------------------------------------------
gas = ct.Solution("gri30.yaml")
T0, P0 = 298.15, ct.one_atm


def hg(sp, T=T0):   # molar h and g of an ideal-gas species at P0 (J/mol)
    gas.TPX = T, P0, {sp: 1.0}
    return gas.enthalpy_mole / 1e3, gas.gibbs_mole / 1e3


w = ct.Water()
w.TQ = T0, 0.0; hl, sl = w.enthalpy_mass, w.entropy_mass
w.TQ = T0, 1.0; hv, sv = w.enthalpy_mass, w.entropy_mass
psat = w.P
dh_vap = (hv - hl) * M_H2O                                   # J/mol
dg_vap = RGAS * T0 * math.log(P0 / psat)                     # liquid -> vapour at 1 atm
h = {s: hg(s)[0] for s in ("H2O", "H2", "O2", "CH4", "CO2")}
g = {s: hg(s)[1] for s in ("H2O", "H2", "O2", "CH4", "CO2")}
h["H2O(l)"], g["H2O(l)"] = h["H2O"] - dh_vap, g["H2O"] - dg_vap

dH_el = h["H2"] + 0.5 * h["O2"] - h["H2O(l)"]
dG_el = g["H2"] + 0.5 * g["O2"] - g["H2O(l)"]
E_rev, E_tn = dG_el / (2 * F), dH_el / (2 * F)
dH_sab = h["CH4"] + 2 * h["H2O"] - h["CO2"] - 4 * h["H2"]     # water as vapour (hot reactor)
dH_net = h["CH4"] + 2 * h["O2"] - h["CO2"] - 2 * h["H2O(l)"]
dG_net = g["CH4"] + 2 * g["O2"] - g["CO2"] - 2 * g["H2O(l)"]
print(f"water electrolysis: E_rev {E_rev:.4f} V (textbook 1.229), E_thermoneutral {E_tn:.4f} V (1.481)")
print(f"Sabatier dH {dH_sab/1e3:.1f} kJ/mol (textbook -165.0); net CO2 + 2H2O(l) -> CH4 + 2O2: "
      f"dH {dH_net/1e3:.1f} kJ/mol (= CH4 HHV, 890.6), dG {dG_net/1e3:.1f} kJ/mol (817.9)")
out["thermo"] = {"E_rev": E_rev, "E_tn": E_tn, "dH_sabatier_kJ": dH_sab / 1e3, "dH_net_kJ": dH_net / 1e3,
                 "dG_net_kJ": dG_net / 1e3}


def liquefaction_ideal(fluid, T_amb):
    """Minimum work (J/kg) to take gas at T_amb, 1 atm to saturated liquid at 1 atm,
    rejecting heat at T_amb."""
    fluid.TP = T_amb, P0; h1, s1 = fluid.enthalpy_mass, fluid.entropy_mass
    fluid.PQ = P0, 0.0; h2, s2, Tb = fluid.enthalpy_mass, fluid.entropy_mass, fluid.T
    return (h2 - h1) - T_amb * (s2 - s1), Tb, h1 - h2


T_rej = A["T_mars_K"] + 30.0                 # radiator runs warmer than ambient
w_ch4, Tb_ch4, q_ch4 = liquefaction_ideal(ct.Methane(), T_rej)
w_o2, Tb_o2, q_o2 = liquefaction_ideal(ct.Oxygen(), T_rej)
print(f"ideal liquefaction from {T_rej:.0f} K: CH4 {w_ch4/3.6e6*1e3:.1f} kWh/t (boils {Tb_ch4:.1f} K), "
      f"O2 {w_o2/3.6e6*1e3:.1f} kWh/t (boils {Tb_o2:.1f} K)")

# ---- 2. specific energy per tonne of propellant (kWh/t) ---------------------------
OF = json.load(open(R("t8.json")))["design"]["reference"]["MR"]
f_ch4 = 1 / (1 + OF)                                         # kg CH4 per kg propellant
n_ch4 = f_ch4 / M_CH4 * 1e3                                  # mol CH4 per tonne of propellant
kwh = lambda J: J / 3.6e6


def budget(src, V=A["cell_voltage_V"], cryo=A["cryo_fraction_of_carnot"], comp=A["compressor_eff"]):
    s = WATER_SOURCES[src]
    e = {}
    e["electrolysis"] = kwh(n_ch4 * 4 * 2 * F * V)
    co2_kg = n_ch4 * M_CO2 / 0.95                                # atmosphere is ~95% CO2
    e["CO2 acquisition"] = kwh(co2_kg / M_CO2 * 0.95 * RGAS * A["T_mars_K"] *
                               math.log(A["co2_delivery_Pa"] / A["co2_pressure_Pa"]) / comp / 0.95)
    water_kg = n_ch4 * 2 * M_H2O
    dug = water_kg / s["w"]
    if s["mode"] == "melt":     # warm ice to 0 C and melt it
        heat = water_kg * (1.85e3 * (273.15 - A["T_mars_K"]) + 334e3)
    else:                       # warm bound water and boil it off (dehydration enthalpy not included)
        heat = water_kg * (4.18e3 * (373.15 - A["T_mars_K"]) + 2257e3)
    heat += (dug - water_kg) * 0.8e3 * (s["T"] - A["T_mars_K"])  # warm the dry fraction too
    # Sabatier heat (~-165 kJ/mol at 300-400 C) is enough to melt ice; for baking at 300 C
    # only part of it is hot enough, take half. Electrolyser waste heat (~80 C) only melts ice.
    q_sab = -dH_sab * n_ch4
    q_el = n_ch4 * 4 * 2 * F * (V - E_tn)
    credit = q_sab + q_el if s["mode"] == "melt" else 0.5 * q_sab
    e["water: excavation"] = kwh(dug * A["excavation_kJ_per_kg"] * 1e3)
    e["water: heating (net of waste heat)"] = kwh(max(0.0, heat - credit))
    e["liquefaction"] = kwh(1e3 * (f_ch4 * w_ch4 + (1 - f_ch4) * w_o2) / cryo)
    e["auxiliaries"] = A["aux_fraction"] * sum(e.values())
    return e, kwh(heat), kwh(credit), dug / 1e3


tbl = {}
for src in WATER_SOURCES:
    e, heat, credit, dug = budget(src)
    tbl[src] = {"breakdown_kWh_per_t": e, "total_kWh_per_t": sum(e.values()), "heat_needed_kWh_per_t": heat,
                "waste_heat_credit_kWh_per_t": credit, "material_dug_t_per_t": dug}
    print(f"\n{src}: {sum(e.values()):.0f} kWh per tonne of propellant (dig {dug:.1f} t/t)")
    for k, v in e.items():
        print(f"   {k:38s}{v:8.0f}")
out["specific_energy"] = tbl
base = "ice-rich deposit (90% ice)"
sens = {"cell_voltage": {V: sum(budget(base, V=V)[0].values()) for V in (1.6, 1.7, 1.8, 1.9, 2.0)},
        "cryo": {c: sum(budget(base, cryo=c)[0].values()) for c in (0.1, 0.2, 0.3)},
        "compressor": {c: sum(budget(base, comp=c)[0].values()) for c in (0.15, 0.3, 0.5)}}
ideal = kwh(dG_net * n_ch4)
print(f"\nthermodynamic floor (dG of net reaction only): {ideal:.0f} kWh/t;  sensitivity: " +
      "; ".join(f"{k}: " + ", ".join(f"{a}->{b:.0f}" for a, b in v.items()) for k, v in sens.items()))
out["sensitivity_kWh_per_t"] = sens
out["thermodynamic_floor_kWh_per_t"] = ideal

# ---- 3. sunlight at the Martian surface over each production period --------------
t_m, M = horizons("499", "2005-01-01", "2039-12-31", "1 d", center="500@10")
r = M[:, :3]; dist = np.linalg.norm(r, axis=1)
T = (t_m - 2451545.0) / 36525
# IAU 2009 Mars pole. (The IAU 2015 constants 317.269/54.433 need their very-long-period terms,
# +0.42 deg and -1.55 deg today, to land on the same axis; leaving them out tilts the pole 1.3 deg.)
a0, d0 = np.radians(317.68143 - 0.1061 * T), np.radians(52.88650 - 0.0609 * T)
pole = np.stack([np.cos(d0) * np.cos(a0), np.cos(d0) * np.sin(a0), np.sin(d0)], 1)
decl = np.degrees(np.arcsin(np.sum(-r / dist[:, None] * pole, 1)))        # sub-solar latitude
eq = [cal(t_m[i] + decl[i] / (decl[i] - decl[i + 1]), "%Y-%m-%d") for i in range(len(decl) - 1)
      if decl[i] < 0 <= decl[i + 1]]
print(f"\nMars northern spring equinoxes (Ls 0) from geometry: {', '.join(eq[7:12])}")
print("   published Mars-year starts: MY36 2021-02-07, MY37 2022-12-26, MY38 2024-11-12")
print(f"   max sub-solar latitude {decl.max():.2f} deg (obliquity 25.19); "
      f"perihelion {dist.min()/AU:.4f} AU, aphelion {dist.max()/AU:.4f} AU")
out["geometry_check"] = {"equinoxes": eq, "max_decl": float(decl.max()),
                         "perihelion_AU": float(dist.min() / AU), "aphelion_AU": float(dist.max() / AU)}

SOL = 88775.244
S0 = 1361.0                                                          # W/m^2 at 1 AU


def insolation(i, lat):
    """Top-of-atmosphere energy on a horizontal surface over one sol (kWh/m^2) and the
    daylight fraction."""
    phi, d = math.radians(lat), math.radians(decl[i])
    x = -math.tan(phi) * math.tan(d)
    h0 = math.pi if x <= -1 else 0.0 if x >= 1 else math.acos(x)
    S = S0 * (AU / dist[i]) ** 2
    q = S * SOL / math.pi * (h0 * math.sin(phi) * math.sin(d) + math.cos(phi) * math.cos(d) * math.sin(h0))
    return q / 3.6e6, h0 / math.pi


# production periods: plant lands with a cargo window, propellant is ready for the next return
t9 = json.load(open(R("t9.json")))
i_m = {int(np.floor(t)): k for k, t in enumerate(t_m)}
periods = []
for b in t9["outbound"]:
    if not b["profile"].startswith("cargo"):
        continue
    arr = jd(b["depart"] + " 00:00") + b["tof_d"]
    nxt = [x for x in t9["return_budget"] if x["profile"] == "min_vinf" and jd(x["depart_mars"] + " 00:00") > arr + 60]
    if not nxt:
        continue
    x = min(nxt, key=lambda x: x["depart_mars"])
    periods.append({"arrive": cal(arr, "%Y-%m-%d"), "depart": x["depart_mars"], "days": jd(x["depart_mars"] + " 00:00") - arr,
                    "prop_t": x["isru_prop_for_50t_t"], "return_window": x["window"]})

results = []
for p in periods:
    i0, i1 = i_m[int(np.floor(jd(p["arrive"] + " 00:00")))], i_m[int(np.floor(jd(p["depart"] + " 00:00")))]
    sols = (i1 - i0) * DAY / SOL
    for src in WATER_SOURCES:
        E = tbl[src]["total_kWh_per_t"] * p["prop_t"]                   # kWh
        P_kw = E / (sols * SOL / 3600)                                  # continuous plant power
        row = {**p, "water_source": src, "sols": sols, "energy_GWh": E / 1e6, "plant_kW": P_kw,
               "rate_t_per_sol": p["prop_t"] / sols, "fission_units": math.ceil(P_kw / A["fission_unit_kWe"])}
        for lat in (0, 20, 40):
            q = np.array([insolation(i, lat) for i in range(i0, i1)])    # per Earth day ~ per sol
            for case, tr in A["transmission"].items():
                need = P_kw * SOL / 3600 * (q[:, 1] + (1 - q[:, 1]) / A["battery_roundtrip"])   # kWh/sol
                yield_m2 = q[:, 0] * tr * A["solar_cell_eff"] * A["array_derate"]          # kWh/m^2/sol
                area_mean = need.sum() / yield_m2.sum()             # enough energy over the whole period
                area_worst = (need / np.maximum(yield_m2, 1e-9)).max()  # every sol self-sufficient
                row[f"lat{lat} {case}"] = {"area_m2_period": area_mean, "area_m2_worst_sol": area_worst,
                                           "min_TOA_kWh_m2": q[:, 0].min(), "mean_TOA_kWh_m2": q[:, 0].mean()}
        night = 1 - min(insolation(i, 40)[1] for i in range(i0, i1))    # longest night at 40N
        row["battery_t"] = P_kw * SOL / 3600 * night / A["battery_DoD"] / A["battery_Wh_per_kg"]
        row["longest_night_h_40N"] = night * SOL / 3600
        results.append(row)
        if True:
            c = row["lat40 tau 0.5"]
            print(f"{p['arrive']} -> {p['depart']} ({sols:.0f} sols, {p['prop_t']:.0f} t, {src}): "
                  f"{E/1e6:.2f} GWh, plant {P_kw:.0f} kW ({row['rate_t_per_sol']:.2f} t/sol) | 40N tau 0.5 array "
                  f"{c['area_m2_period']/1e4:.2f} ha (period) / {c['area_m2_worst_sol']/1e4:.2f} ha (worst sol), "
                  f"{c['area_m2_worst_sol']*A['array_kg_per_m2']/1e3:.0f} t; battery {row['battery_t']:.0f} t; "
                  f"or {row['fission_units']} x {A['fission_unit_kWe']:.0f} kWe fission units", flush=True)
out["periods"] = results

# latitude / dust table for the first period, base water source
r0 = next(x for x in results if x["water_source"] == base)
print(f"\narray area (ha) for {r0['arrive']} -> {r0['depart']}, {base}, worst-sol sizing:")
for lat in (0, 20, 40):
    print(f"   {lat:2d}N: " + ", ".join(f"{c}: {r0[f'lat{lat} {c}']['area_m2_worst_sol']/1e4:.2f}" for c in A["transmission"]) +
          f" | TOA mean {r0[f'lat{lat} tau 0.5']['mean_TOA_kWh_m2']:.2f}, min {r0[f'lat{lat} tau 0.5']['min_TOA_kWh_m2']:.2f} kWh/m2/sol")
daily = {lat: [insolation(i, lat)[0] for i in range(i_m[int(jd("2029-01-01 00:00"))], i_m[int(jd("2035-12-31 00:00"))])]
         for lat in (0, 20, 40)}
out["daily_TOA_2029_2035"] = {"start": "2029-01-01", **{str(k): v for k, v in daily.items()}}
json.dump(out, open(R("t10.json"), "w"), indent=1, default=float)
