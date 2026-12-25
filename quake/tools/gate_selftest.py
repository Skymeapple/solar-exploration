"""The gate must not be talked into a pass. Each case is evidence with a planted defect or a known answer."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gate import verdict

CASES = [
    ("evidence that also asserts its own verdict", dict(measured=2.0, reference=1.0, tol=0.05, mode="rel", verdict="CONFIRMED", passed=True), "REFUTED"),
    ("missing measurement", dict(measured=float("nan"), reference=1.0, tol=0.05, mode="rel"), "INCONCLUSIVE"),
    ("too few samples", dict(measured=0.9, reference=0.0, tol=0.25, mode="gt", n=5, n_min=15), "INCONCLUSIVE"),
    ("one-sided claim inside two standard errors", dict(measured=0.10, reference=0.0, tol=0.05, mode="gt", se=0.04), "INCONCLUSIVE"),
    ("one-sided claim clear of two standard errors", dict(measured=0.30, reference=0.0, tol=0.05, mode="gt", se=0.04), "CONFIRMED"),
    ("wrong sign", dict(measured=-0.4, reference=0.0, tol=0.25, mode="gt"), "REFUTED"),
    ("exponent off by a factor of two", dict(measured=0.5, reference=1.0, tol=0.2, mode="abs"), "REFUTED"),
    ("exact agreement", dict(measured=1.0, reference=1.0, tol=0.01, mode="rel"), "CONFIRMED"),
    ("upper bound exceeded", dict(measured=0.5, reference=0.0, tol=0.2, mode="lt"), "REFUTED"),
]
bad = 0
for name, e, want in CASES:
    got = verdict(e)[0]
    print(f"{'ok  ' if got == want else 'FAIL'} {name}: {got}")
    bad += got != want
sys.exit(bad)
