#!/usr/bin/env python3
"""Do the checks have teeth? Plant one physics bug at a time in a throw-away copy of the simulator
and require the verification run to fail. Usage: python3 tools/mutation_test.py"""
import os, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
MUTANTS = [  # description, file, original, replacement
    ("Sun's GM off by one part per million", "Solar/Orbit.lean", "muSun : Float := 1.3271244004127942e11", "muSun : Float := 1.3271257275371946e11"),
    ("relativity term: 4 GM/r -> 3 GM/r", "Solar/Orbit.lean", "4 * gm / d - v.dot v", "3 * gm / d - v.dot v"),
    ("Runge-Kutta stage weight 2 -> 1.99", "Solar/Orbit.lean", ".smul 2 (f k3[i]!)", ".smul 1.99 (f k3[i]!)"),
    ("Lambert arrival velocity uses wrong radius", "Solar/Orbit.lean", "let f := 1 - yz / a", "let f := 1 - yz / b"),
    ("Lambert ignores the long way round", "Solar/Orbit.lean", "(if cr.z < 0 then -1 else 1)", "(if cr.z < 0 then 1 else 1)"),
    ("sunlight pulls instead of pushes", "Solar/Orbit.lean", "a := a + .smul (a1", "a := a - .smul (a1"),
    ("finite burn ignores mass loss", "Solar/Orbit.lean", "let k4 := f (m - mdot * h) ", "let k4 := f m "),
    ("energy flux omits pressure work", "Solar/GasDyn.lean", "(c.e + w.p) * w.u⟩", "c.e * w.u⟩"),
    ("wall pressure on diverging duct dropped", "Solar/GasDyn.lean", " + lam * w[i]!.p * (ar - al)", ""),
    ("slope limiter disabled (first order)", "Solar/GasDyn.lean", "then 2 * a * b / (a + b) else 0", "then 0 * a else 0"),
    ("entropy polynomial: last term /4 -> /5", "Solar/Engine.lean", "(c 3 / 3 + T * c 4 / 4)", "(c 3 / 3 + T * c 4 / 5)"),
    ("methane enthalpy off by 0.1 %", "Solar/Engine.lean", "-89.233e6", "-89.144e6"),
    ("exit pressure thrust omitted", "Solar/Engine.lean", "(ue + e.p * eps / fm) / g0", "ue / g0"),
    ("area-Mach exponent wrong", "Solar/Kernels.lean", "((γ + 1) / (2 * (γ - 1)))", "(γ / (2 * (γ - 1)))"),
    ("payload formula sign", "Solar/Kernels.lean", "(Transc.exp (dv / ve) - 1)", "(Transc.exp (dv / ve) + 1)"),
]

def trial(m):
    name, file, old, new = m
    with tempfile.TemporaryDirectory() as d:
        w = pathlib.Path(d) / "sim"
        shutil.copytree(ROOT, w, ignore=shutil.ignore_patterns(".git", "proofs", "results", "__pycache__"))
        p = w / file; t = p.read_text()
        if t.count(old) != 1: return name, "INVALID (pattern found %d times)" % t.count(old), False
        p.write_text(t.replace(old, new))
        b = subprocess.run(["lake", "build"], cwd=w, capture_output=True, text=True)
        if b.returncode: return name, "INVALID (does not compile)", False
        r = subprocess.run([".lake/build/bin/solar"], cwd=w, capture_output=True, text=True, timeout=300)
        ids = re.findall(r"FAIL\s+(\S+)", r.stdout)
        if r.returncode == 1 and (ids or "uncaught" in r.stderr): return name, "caught by " + (", ".join(ids) or "solver error"), True
        return name, "SURVIVED", False

with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as ex: res = list(ex.map(trial, MUTANTS))
out = ["| planted bug | outcome |", "|---|---|"] + [f"| {n} | {o} |" for n, o, _ in res]
(ROOT / "results/mutation_test.md").write_text("\n".join(out) + "\n")
print("\n".join(out)); print(f"{sum(k for *_, k in res)} of {len(res)} caught")
sys.exit(0 if all(k for *_, k in res) else 1)
