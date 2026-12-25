"""Query the SCEC CVM-S4 velocity model (established Fortran code, built by tools/setup.sh) on a grid over
the Los Angeles box and reduce each vertical column to the structural quantities used in the study.

Output: data/structure_grid.csv, one row per column:
  z10, z25  depth [km] at which Vs first reaches 1.0 / 2.5 km/s (z25 = thickness of the sedimentary cover)
  moho      depth [km] at which Vp first reaches 7.6 km/s
  mu_d      shear modulus rho*Vs^2 [GPa] at d = 2, 5, 10, 15 km
"""
import os, subprocess, sys
import numpy as np, pandas as pd

EXT = os.environ.get("QUAKE_EXT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ext"))
CVMS = os.path.join(EXT, "scec_cvms")
BOX = dict(lat0=33.40, lat1=34.60, lon0=-119.20, lon1=-117.20)
DLL = 0.02                                       # grid spacing, degrees (~2 km)
DEPTHS = np.arange(0.0, 40.0001, 0.2) * 1000.0   # metres
CHUNK = 200000

def query(lat, lon, dep):
    """Vp, Vs [m/s] and density [kg/m3] from CVM-S4 at arrays of points (depth in metres)."""
    out = []
    for i in range(0, len(lat), CHUNK):
        s = slice(i, i + CHUNK)
        inp = f"{len(lat[s])}\n" + "\n".join(f"{a:.5f} {b:.5f} {c:.1f}" for a, b, c in zip(lat[s], lon[s], dep[s])) + "\n"
        r = subprocess.run([os.path.join(CVMS, "src", "cvms_txt"), os.path.join(CVMS, "data", "s")],
                           input=inp, capture_output=True, text=True, check=True)
        rows = [ln.split() for ln in r.stdout.splitlines()]
        rows = [x for x in rows if len(x) == 6]
        assert len(rows) == len(lat[s]), (len(rows), r.stderr[-300:])
        out.append(np.array(rows, float)[:, 3:])
    return np.vstack(out)

def first_depth(v, thresh):
    """Depth [km] of first sample with v >= thresh along axis 1 (nan if never)."""
    hit = v >= thresh
    idx = hit.argmax(1)
    return np.where(hit.any(1), DEPTHS[idx] / 1000.0, np.nan)

if __name__ == "__main__":
    lats = np.arange(BOX["lat0"] + DLL / 2, BOX["lat1"], DLL)
    lons = np.arange(BOX["lon0"] + DLL / 2, BOX["lon1"], DLL)
    LA, LO = np.meshgrid(lats, lons, indexing="ij")
    la, lo = LA.ravel(), LO.ravel()
    n, nz = len(la), len(DEPTHS)
    v = query(np.repeat(la, nz), np.repeat(lo, nz), np.tile(DEPTHS, n)).reshape(n, nz, 3)
    vp, vs, rho = v[..., 0], v[..., 1], v[..., 2]
    mu = rho * vs ** 2 / 1e9
    df = pd.DataFrame(dict(lat=la, lon=lo, z10=first_depth(vs, 1000.0), z25=first_depth(vs, 2500.0),
                           moho=first_depth(vp, 7600.0)))
    for d in (2, 5, 10, 15):
        k = int(round(d / 0.2))
        df[f"mu_{d}"] = mu[:, k]; df[f"vs_{d}"] = vs[:, k] / 1000.0
    df.round(4).to_csv("data/structure_grid.csv", index=False)
    np.savez_compressed("data/structure_profiles.npz", lat=la, lon=lo, depth_km=DEPTHS / 1000, vs=vs.astype("f4"),
                        vp=vp.astype("f4"), rho=rho.astype("f4"))
    print(df.describe().round(2).to_string())
