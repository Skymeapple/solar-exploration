"""Download the SCEDC earthquake catalog (public AWS bucket scedc-pds) and keep the Los Angeles study box.

Output: data/catalog_la.csv.gz  (time, lat, lon, depth_km, mag, magtype, quality, evid)
"""
import io, sys, urllib.request, concurrent.futures as cf
import pandas as pd

BASE = "https://scedc-pds.s3.amazonaws.com/earthquake_catalogs/SCEC_DC/{}.catalog"
BOX = dict(lat0=33.40, lat1=34.60, lon0=-119.20, lon1=-117.20)   # study box
Y0, Y1 = 1981, 2025

def one(year):
    txt = urllib.request.urlopen(BASE.format(year), timeout=120).read().decode("ascii", "replace")
    rows = []
    for ln in txt.splitlines():
        if not ln or ln[0] == "#":
            continue
        p = ln.split()
        if len(p) < 11 or p[2] != "eq":            # earthquakes only: drops quarry blasts, sonic booms, ...
            continue
        try:
            rows.append((p[0].replace("/", "-") + "T" + p[1], float(p[6]), float(p[7]), float(p[8]),
                         float(p[4]), p[5], p[9], int(p[10]), p[3]))
        except ValueError:
            continue
    return rows

if __name__ == "__main__":
    with cf.ThreadPoolExecutor(8) as ex:
        allrows = [r for rows in ex.map(one, range(Y0, Y1 + 1)) for r in rows]
    df = pd.DataFrame(allrows, columns="time lat lon depth_km mag magtype quality evid geotype".split())
    n_all = len(df)
    df = df[(df.lat >= BOX["lat0"]) & (df.lat <= BOX["lat1"]) & (df.lon >= BOX["lon0"]) & (df.lon <= BOX["lon1"])]
    df = df[df.geotype == "l"].drop(columns="geotype")          # local events
    df.to_csv("data/catalog_la.csv.gz", index=False)
    print(f"{n_all} earthquakes {Y0}-{Y1} in southern California; {len(df)} in the LA box")
    print(df.mag.describe().to_string()); print(df.sort_values('mag').tail(8).to_string())
