"""Observed patterns: how seismicity in the LA box varies with crustal structure (CVM-S4).

Writes results/obs_*.csv and prints a summary. Every number here is a measurement on the catalog
(evidence class: proxy_measured); nothing in this file decides whether a claim passed.
"""
import numpy as np, pandas as pd

RNG = np.random.default_rng(20261225)
DM = 0.01                      # magnitude binning of the catalog
KM_LAT = 111.19

def load():
    cat = pd.read_csv("data/catalog_la.csv.gz", parse_dates=["time"])
    g = pd.read_csv("data/structure_grid.csv")
    lats, lons = np.sort(g.lat.unique()), np.sort(g.lon.unique())
    i = np.clip(np.searchsorted(lats, cat.lat.values + 0.01) - 1, 0, len(lats) - 1)
    j = np.clip(np.searchsorted(lons, cat.lon.values + 0.01) - 1, 0, len(lons) - 1)
    cat["cell"] = i * len(lons) + j
    g = g.sort_values(["lat", "lon"]).reset_index(drop=True)
    for c in ("z25", "moho", "mu_10", "mu_5"):
        cat[c] = g[c].values[cat.cell.values]
    return cat, g

def mc_maxc(m, corr=0.2):
    """Completeness magnitude: maximum curvature (mode of 0.1 bins) + 0.2 (Woessner & Wiemer 2005)."""
    h, e = np.histogram(m, bins=np.arange(-0.05, 7.06, 0.1))
    return round(e[h.argmax()] + 0.05 + corr, 2)

def bvalue(m, mc):
    """Aki (1965) maximum-likelihood b with Shi & Bolt (1982) standard error."""
    x = m[m >= mc - 1e-9]
    n = len(x)
    if n < 50:
        return np.nan, np.nan, n
    b = np.log10(np.e) / (x.mean() - (mc - DM / 2))
    se = 2.3 * b * b * np.sqrt(((x - x.mean()) ** 2).sum() / (n * (n - 1)))
    return b, se, n

def gk_decluster(cat):
    """Gardner & Knopoff (1974) window declustering; returns boolean mask of mainshocks."""
    c = cat.sort_values("mag", ascending=False)
    t = cat.time.values.astype("datetime64[s]").astype(float) / 86400.0
    x = cat.lon.values * KM_LAT * np.cos(np.radians(34.0)); y = cat.lat.values * KM_LAT
    alive = np.ones(len(cat), bool); main = np.zeros(len(cat), bool)
    pos = {idx: k for k, idx in enumerate(cat.index)}
    for idx, m in zip(c.index, c.mag.values):
        k = pos[idx]
        if not alive[k]:
            continue
        main[k] = True
        d = 10 ** (0.1238 * m + 0.983)
        tw = 10 ** (0.032 * m + 2.7389) if m >= 6.5 else 10 ** (0.5409 * m - 0.547)
        near = (np.hypot(x - x[k], y - y[k]) <= d) & (t >= t[k] - tw / 10) & (t <= t[k] + tw)   # short foreshock window
        alive[near] = False
    return main

def binned(cat, g, col, edges, mc, label):
    area_cell = (0.02 * KM_LAT) * (0.02 * KM_LAT * np.cos(np.radians(34.0)))
    yrs = (cat.time.max() - cat.time.min()).days / 365.25
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        s = cat[(cat[col] >= lo) & (cat[col] < hi)]
        area = ((g[col] >= lo) & (g[col] < hi)).sum() * area_cell
        sm = s[s.mag >= mc]
        b, se, n = bvalue(sm.mag.values, mc)
        d = sm.depth_km.values
        boot = [np.percentile(RNG.choice(d, len(d)), 95) for _ in range(200)] if len(d) > 50 else [np.nan]
        md = sm[sm.main]
        rows.append(dict(bin=f"{lo:g}-{hi:g}", lo=lo, hi=hi, area_km2=area, n=n, n_main=len(md),
                         rate=n / area / yrs * 1e3, rate_main=len(md) / area / yrs * 1e3,
                         b=b, b_se=se, d05=np.percentile(d, 5) if n else np.nan,
                         d50=np.median(d) if n else np.nan, d95=np.percentile(d, 95) if n else np.nan,
                         d95_se=np.std(boot), frac_above_z25=(d < s.loc[sm.index, "z25"]).mean() if n else np.nan,
                         mmax=s.mag.max() if len(s) else np.nan))
    out = pd.DataFrame(rows); out.to_csv(f"results/obs_{label}.csv", index=False)
    return out

if __name__ == "__main__":
    cat, g = load()
    mc = mc_maxc(cat.mag.values)
    # completeness is worst right after Northridge and before the 1990s network upgrades: be conservative
    mc_by_era = {f"{a}-{b}": mc_maxc(cat[(cat.time.dt.year >= a) & (cat.time.dt.year <= b)].mag.values)
                 for a, b in ((1981, 1989), (1990, 1999), (2000, 2009), (2010, 2025))}
    MC = max(max(mc_by_era.values()), mc)
    cat["main"] = gk_decluster(cat[cat.mag >= MC].copy()).reindex(cat.index, fill_value=False) if False else False
    sub = cat[cat.mag >= MC].copy(); sub["main"] = gk_decluster(sub); cat.loc[sub.index, "main"] = sub.main
    b, se, n = bvalue(cat.mag.values, MC)
    print(f"Mc by era {mc_by_era}; adopted Mc = {MC}; N(M>=Mc) = {n}; b = {b:.3f} +- {se:.3f}; "
          f"mainshocks after declustering = {int(cat.main.sum())}")
    pd.DataFrame([dict(mc=MC, n=n, b=b, b_se=se, n_main=int(cat.main.sum()), **{f"mc_{k}": v for k, v in mc_by_era.items()})]
                 ).to_csv("results/obs_summary.csv", index=False)
    pd.set_option("display.width", 250)
    print("\n-- by sediment thickness z25 [km]")
    print(binned(cat, g, "z25", [0, 0.2, 1, 2, 3, 4.5, 11], MC, "by_z25").round(3).to_string(index=False))
    print("\n-- by shear modulus at 10 km [GPa]")
    print(binned(cat, g, "mu_10", [15, 34, 36.5, 38.5, 40.5, 51], MC, "by_mu10").round(3).to_string(index=False))
    print("\n-- by Moho depth [km]")
    print(binned(cat, g, "moho", [19, 27, 29, 31, 34, 40], MC, "by_moho").round(3).to_string(index=False))
    print("\n-- b by hypocentral depth [km]")
    rows = []
    for lo, hi in ((0, 4), (4, 8), (8, 12), (12, 16), (16, 25)):
        s = cat[(cat.depth_km >= lo) & (cat.depth_km < hi)]
        bb, ss, nn = bvalue(s.mag.values, MC)
        sm_ = s[s.main]; bm, sm2, nm = bvalue(sm_.mag.values, MC)
        rows.append(dict(depth=f"{lo}-{hi}", n=nn, b=bb, b_se=ss, n_main=nm, b_main=bm, b_main_se=sm2))
    d = pd.DataFrame(rows); d.to_csv("results/obs_b_by_depth.csv", index=False); print(d.round(3).to_string(index=False))
    cat.to_csv("data/catalog_la_attr.csv", index=False)
