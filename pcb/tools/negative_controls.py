#!/usr/bin/env python3
"""Do the acceptance checks have teeth?  Plant one physics error at a time in a solver input
and require the corresponding experiment to FAIL.  Writes results/negative_controls.csv."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments import em_lines, em_pdn, em_planes, thermal          # noqa: E402
from pcbsim.formulas import plane_cavity_modes                       # noqa: E402
from pcbsim.tools import Checks, write_csv                           # noqa: E402


def cavity(chk):
    f, z = em_planes.fdtd_plane_pair("nc_cavity", False)
    found = em_planes.peaks(f, z)
    modes = [m for m in plane_cavity_modes(em_planes.A, em_planes.B, em_planes.ER) if m[0] < em_planes.FMAX - 0.2e9]
    chk.below("E4", "cavity resonances, FDTD vs exact", max(abs(em_planes.match(found, m[0]) / m[0] - 1) for m in modes), 0.005)


CONTROLS = [
    ("eps", "dielectric constant 5 % low in the field solver", em_lines.e1_stripline),
    ("k", "all thermal conductivities 10 % high", thermal.t2_spreading),
    ("spice_l", "capacitor inductance 10 % high in the netlist", em_pdn.e6_pdn),
    ("pmc", "FDTD mesh not shifted half a cell at the magnetic wall", cavity),
]

rows, ok = [], True
for key, what, fn in CONTROLS:
    os.environ["PCB_FAULT"] = key
    chk = Checks()
    fn(chk)
    os.environ.pop("PCB_FAULT")
    caught = [f"{r['experiment']} {r['check']}" for r in chk.failed]
    ok &= bool(caught)
    rows.append((key, what, len(caught), len(chk.rows), "caught" if caught else "MISSED", caught[0] if caught else ""))
    print(f"{key}: {'caught by ' + str(len(caught)) + ' checks' if caught else 'MISSED'}")
os.environ.pop("PCB_FAULT", None)
write_csv("negative_controls.csv", ["fault", "what was planted", "checks_failed", "checks_run", "verdict", "first_failing_check"], rows)
sys.exit(0 if ok else 1)
