#!/usr/bin/env python3
"""Fetch barycentric (ICRF-aligned ecliptic J2000) state vectors from JPL Horizons.

Output: data/ref/horizons.csv  body,day,x,y,z,vx,vy,vz   [km, km/s]
day = days since 2026-01-01 00:00 TDB (JD 2461041.5).
"""
import csv, pathlib, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

BODIES = [("Sun", "10"), ("Mercury", "199"), ("Venus", "299"), ("Earth", "399"),
          ("Moon", "301"), ("Mars", "4"), ("Jupiter", "5"), ("Saturn", "6"),
          ("Uranus", "7"), ("Neptune", "8")]
JD0 = 2461041.5
STEP, SPAN = 73, 3650

def get(q, tries=5):
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=30).read().decode()
        except OSError:
            if k == tries - 1: raise
            time.sleep(2 ** k)

def fetch(item):
    name, code = item
    q = dict(format="text", COMMAND=f"'{code}'", OBJ_DATA="NO", MAKE_EPHEM="YES",
             EPHEM_TYPE="VECTORS", CENTER="'500@0'", START_TIME=f"'JD{JD0}'",
             STOP_TIME=f"'JD{JD0 + SPAN}'", STEP_SIZE=f"'{STEP}d'", OUT_UNITS="KM-S",
             VEC_TABLE="2", CSV_FORMAT="YES")
    text = get(q)
    body = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    rows = []
    for line in body:
        f = [s.strip() for s in line.split(",")]
        rows.append([name, f"{float(f[0]) - JD0:g}"] + f[2:8])
    return rows

def main():
    out = pathlib.Path(__file__).parent.parent / "data/ref/horizons.csv"
    with ThreadPoolExecutor(2) as ex, out.open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("body,day,x,y,z,vx,vy,vz".split(","))
        for rows in ex.map(fetch, BODIES):
            w.writerows(rows)
    print("wrote", out)


if __name__ == "__main__":
    main()
