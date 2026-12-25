#!/usr/bin/env python3
"""Run every PCB experiment, write results/*.csv and results/verification.csv.

Exit status is non-zero if any acceptance check fails.  Usage: run_all.py [em] [thermal] [E4 T2 ...]
"""
import sys
import time

from experiments import electrothermal, em_crosstalk, em_lines, em_pdn, em_planes, em_return_path, thermal
from pcbsim.tools import RESULTS, Checks


def main(argv):
    chk = Checks()
    state = {}

    def e3(c):
        _, data = em_lines.e3_crosstalk_fields(c)
        em_crosstalk.e3_crosstalk_time(c, data)

    def t5(c):
        state["t5"] = thermal.t5_vias(c)

    def t6(c):
        if "t5" not in state:
            state["t5"] = thermal.t5_vias(Checks())
        _, _, models, geom = state["t5"]
        thermal.t6_transient(c, (models["F"], geom))

    steps = [("E1", "em", em_lines.e1_stripline), ("E2", "em", em_lines.e2_microstrip), ("E3", "em", e3),
             ("E4", "em", em_planes.e4_planes), ("E5", "em", em_return_path.e5_return_path),
             ("E6", "em", em_pdn.e6_pdn), ("T1", "thermal", thermal.t1_stack),
             ("T2", "thermal", thermal.t2_spreading), ("T3", "thermal", thermal.t3_trace),
             ("T4", "thermal", electrothermal.t4_electrothermal), ("T5", "thermal", t5), ("T6", "thermal", t6)]
    want = set(argv)
    RESULTS.mkdir(exist_ok=True)
    timing = []
    for name, group, fn in steps:
        if want and name not in want and group not in want:
            continue
        print(f"== {name}: {(fn.__doc__ or fn.__name__).strip().splitlines()[0]}", flush=True)
        t0 = time.time()
        fn(chk)
        timing.append((name, time.time() - t0))
        print(f"   {name} took {timing[-1][1]:.0f} s", flush=True)
    if not want:
        chk.write(RESULTS / "verification.csv")
    n, bad = len(chk.rows), chk.failed
    print(f"\n{n - len(bad)} of {n} checks passed" + ("" if not bad else ":"))
    for r in bad:
        print(f"  FAIL {r['experiment']} {r['check']}: {r['value']} vs {r['reference']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
