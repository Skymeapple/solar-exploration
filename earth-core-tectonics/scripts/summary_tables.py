#!/usr/bin/env python3
"""Print the markdown result tables used in the README from results/*.csv."""
import csv, os

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")


def load(name):
    with open(os.path.join(RES, name)) as f:
        return list(csv.DictReader(f))


m = load("mantle_sweep.csv")
f = lambda r, k: float(r[k])
label = lambda c: "insulating" if c == "ins" else c.replace("T", "T_cmb = ")

print("### Regime map (H = 3, 16x16 sweep; cells: regime, mobility M)\n")
cores = ["ins", "T0.8", "T0.9", "T1.0", "T1.1"]
sys_ = sorted({f(r, "sigma_y") for r in m if r["ref"] == "4" and r["H"] == "3" and r["ic"] == "hot"})
print("| sigma_y | " + " | ".join(label(c) for c in cores) + " |\n|" + "---|" * (len(cores) + 1))
for s in sys_:
    cells = []
    for c in cores:
        rr = [r for r in m if r["core"] == c and f(r, "sigma_y") == s and r["ref"] == "4" and r["H"] == "3" and r["ic"] == "hot"]
        cells.append(f"{rr[0]['regime']} ({f(rr[0], 'M'):.2f})" if rr else "")
    print(f"| {s:g} | " + " | ".join(cells) + " |")

print("\n### Resolution check (H = 3): 16x16 vs 32x32\n")
print("| case | M 16/32 | v_rms 16/32 | q_top 16/32 | q_cmb 16/32 | regime 16/32 | energy err 16/32 |\n|---|---|---|---|---|---|---|")
for r5 in [r for r in m if r["ref"] == "5"]:
    r4 = [r for r in m if r["ref"] == "4" and all(r[k] == r5[k] for k in ("core", "H", "sigma_y", "ic"))]
    if not r4:
        continue
    r4 = r4[0]
    print(f"| {label(r5['core'])}, sigma_y = {r5['sigma_y']} | {f(r4,'M'):.3f} / {f(r5,'M'):.3f} | {f(r4,'vrms'):.1f} / {f(r5,'vrms'):.1f} | "
          f"{f(r4,'q_top'):.2f} / {f(r5,'q_top'):.2f} | {f(r4,'q_cmb'):.2f} / {f(r5,'q_cmb'):.2f} | {r4['regime']} / {r5['regime']} | "
          f"{f(r4,'wd_err'):.3f} / {f(r5,'wd_err'):.3f} |")

print("\n### Mobile-lid state at sigma_y = 1 (finest available resolution)\n")
print("| core condition | H | plate speed | v_rms | surface heat flow | core heat flow | core share | mean T |\n|---|---|---|---|---|---|---|---|")
rows = {}
for r in m:
    if f(r, "sigma_y") == 1 and r["ic"] == "hot" and r["regime"] == "mobile":
        k = (r["core"], r["H"])
        if k not in rows or r["ref"] > rows[k]["ref"]:
            rows[k] = r
for (c, H), r in sorted(rows.items(), key=lambda kv: (kv[0][1] != "3", kv[0][0] != "ins", kv[0][0], kv[0][1])):
    print(f"| {label(c)} | {H} | {f(r,'vsurf'):.1f} | {f(r,'vrms'):.1f} | {f(r,'q_top'):.2f} | {f(r,'q_cmb'):.2f} | {100*f(r,'f_core'):.0f} % | {f(r,'Tavg'):.3f} |")

print("\n### Internal heating and initial-condition series (T_cmb = 1.0, 16x16)\n")
print("| H | initial condition | sigma_y | regime | M | q_top | q_cmb | mean T |\n|---|---|---|---|---|---|---|---|")
for r in sorted([r for r in m if r["core"] == "T1.0" and r["ref"] == "4" and f(r, "sigma_y") in (1, 2, 2.5, 4)],
                key=lambda r: (r["ic"], f(r, "H"), f(r, "sigma_y"))):
    if r["ic"] == "hot" and r["H"] == "3" and f(r, "sigma_y") == 2 and not any(x["ic"] == "cold" for x in m):
        continue
    print(f"| {r['H']} | {r['ic']} | {r['sigma_y']} | {r['regime']} | {f(r,'M'):.2f} | {f(r,'q_top'):.2f} | {f(r,'q_cmb'):.2f} | {f(r,'Tavg'):.3f} |")

if os.path.exists(os.path.join(RES, "core_runs.csv")):
    c = load("core_runs.csv")
    print("\n### Core runs (MagIC, Ek = 1e-3, Pr = 1)\n")
    print("| run | Ra | Pe = Re | t_end | dT_mid | dT_cmb | F_conv | C = dT_mid Pe / F_conv | flux balance | q_rms(CMB) | corr(T_cmb, q_cmb) |\n|" + "---|" * 11)
    for r in c:
        print(f"| {r['name']} | {f(r,'Ra'):.0e} | {f(r,'Re'):.1f} | {f(r,'t_end'):.2f} | {f(r,'dT_mid'):.3f} | {f(r,'dT_cmb'):.3f} | "
              f"{f(r,'Fc_mid'):.2f} | {f(r,'C'):.2f} | {f(r,'flux_bal'):.2f} | {f(r,'q_rms'):.3f} | {f(r,'c_Tq'):+.2f} |")
