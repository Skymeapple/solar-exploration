"""Thin wrappers that run the external solvers and collect acceptance checks."""
import csv
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
RESULTS = ROOT / "results"
DOCS = ROOT / "docs"

EPS0 = 8.8541878128e-12
MU0 = 1.25663706212e-6
C0 = 299792458.0


def fault(name):
    """True when a deliberate physics error is switched on (tools/negative_controls.py)."""
    return os.environ.get("PCB_FAULT") == name


def workdir(name):
    d = BUILD / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(cmd, cwd, log="run.log", timeout=3600):
    env = dict(os.environ, OMP_NUM_THREADS=os.environ.get("OMP_NUM_THREADS", "4"))
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True,
                       timeout=timeout, env=env)
    (Path(cwd) / log).write_text(p.stdout + "\n--- stderr ---\n" + p.stderr)
    if p.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed in {cwd} (see {log}):\n{(p.stdout + p.stderr)[-1500:]}")
    return p.stdout


def gmsh(geo, dim, cwd, order=1):
    msh = Path(geo).with_suffix(".msh")
    run(["gmsh", geo, f"-{dim}", "-order", order, "-format", "msh2", "-o", msh, "-v", 2],
        cwd, "gmsh.log")
    return msh


def getdp(pro, msh, resolution, cwd, post=None, numbers=None):
    cmd = ["getdp", pro, "-msh", msh, "-solve", resolution, "-v", 2,
           "-ksp_type", "preonly", "-pc_type", "lu", "-pc_factor_mat_solver_type", "mumps"]
    if post:
        cmd += ["-pos", post]
    for k, v in (numbers or {}).items():
        cmd += ["-setnumber", k, repr(float(v))]
    return run(cmd, cwd, "getdp.log")


def read_scalar(path):
    """Last number of a GetDP 'Format Table' global output."""
    return float(Path(path).read_text().split()[-1])


def ngspice(netlist, cwd):
    return run(["ngspice", "-b", netlist], cwd, "ngspice.log")


class Checks:
    """Acceptance criteria. Each records value, reference, error and pass/fail."""

    def __init__(self):
        self.rows = []

    def close(self, exp, name, value, ref, tol, note=""):
        """Relative agreement |value/ref - 1| <= tol."""
        err = abs(value / ref - 1.0)
        self._add(exp, name, value, ref, err, tol, err <= tol, "rel", note)

    def absolute(self, exp, name, value, ref, tol, note=""):
        err = abs(value - ref)
        self._add(exp, name, value, ref, err, tol, err <= tol, "abs", note)

    def below(self, exp, name, value, limit, note=""):
        self._add(exp, name, value, limit, value, limit, value <= limit, "max", note)

    def above(self, exp, name, value, limit, note=""):
        self._add(exp, name, value, limit, value, limit, value >= limit, "min", note)

    def _add(self, exp, name, value, ref, err, tol, ok, kind, note):
        self.rows.append(dict(experiment=exp, check=name, value=f"{value:.6g}", reference=f"{ref:.6g}",
                              error=f"{err:.3g}", tolerance=f"{tol:.3g}", kind=kind,
                              result="PASS" if ok else "FAIL", note=note))
        print(f"  [{'PASS' if ok else 'FAIL'}] {exp} {name}: {value:.6g} vs {ref:.6g} "
              f"({kind} err {err:.3g}, tol {tol:.3g})")

    def write(self, path):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(self.rows[0]))
            w.writeheader()
            w.writerows(self.rows)

    @property
    def failed(self):
        return [r for r in self.rows if r["result"] != "PASS"]


def write_csv(name, header, rows):
    if os.environ.get("PCB_FAULT"):
        return                      # never let a deliberately wrong run overwrite results
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([f"{x:.6g}" if isinstance(x, float) else x for x in r])
