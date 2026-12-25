#!/usr/bin/env python3
"""Flown Earth-Mars cruise trajectories (JPL navigation solutions) from Horizons.

data/ref/missions.csv  mission,body,day,x,y,z,vx,vy,vz  (SSB, ecliptic J2000, km, km/s)
Planet rows only at day 0 (initial conditions); spacecraft + Earth + Mars every 10 days.
"""
import csv, pathlib
from concurrent.futures import ThreadPoolExecutor
from fetch_horizons import BODIES, get
# name, SPK id, first cruise epoch (about 2 weeks after launch), days covered (ends about 2 weeks before landing)
MISSIONS = [("Curiosity", "-76", "2011-12-10", 220), ("InSight", "-189", "2018-05-20", 170),
            ("Perseverance", "-168", "2020-08-15", 170)]

def fetch(job):
    mission, body, code, start, stop = job
    q = dict(format="text", COMMAND=f"'{code}'", OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS",
             CENTER="'500@0'", OUT_UNITS="KM-S", VEC_TABLE="2", CSV_FORMAT="YES",
             START_TIME=f"'{start}'", STOP_TIME=f"'{stop}'", STEP_SIZE="'10d'")
    text = get(q)
    if "$$SOE" not in text: raise SystemExit(f"{job}: {text[-600:]}")
    rows = [[s.strip() for s in l.split(",")] for l in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    jd0 = float(rows[0][0])
    if body not in ("Craft", "Earth", "Mars"): rows = rows[:1]
    return [[mission, body, f"{float(r[0]) - jd0:g}"] + r[2:8] for r in rows]

def main():
    import datetime as dt
    jobs = [(m, b, c, s, str(dt.date.fromisoformat(s) + dt.timedelta(days=n)))
            for m, code, s, n in MISSIONS for b, c in BODIES + [("Craft", code)]]
    out = pathlib.Path(__file__).parent.parent / "data/ref/missions.csv"
    with ThreadPoolExecutor(2) as ex, out.open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow("mission,body,day,x,y,z,vx,vy,vz".split(","))
        for rows in ex.map(fetch, jobs): w.writerows(rows)
    print("wrote", out)

if __name__ == "__main__":
    main()
