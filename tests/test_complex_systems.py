"""Quick-mode verification of every complex-systems study.

Each study compares simulation with a closed-form law; a failure here means
either the simulator or the analysis is wrong.
"""
import importlib

import matplotlib
import pytest

matplotlib.use("Agg")

from complex_systems import STUDIES  # noqa: E402


@pytest.mark.parametrize("name", STUDIES)
def test_study_quick(name):
    mod = importlib.import_module(f"complex_systems.{name}")
    res = mod.run(outdir=None, quick=True, seed=1)
    failed = [c for c in res.checks if not c.passed]
    assert not failed, "\n".join(f"{c.quantity}: predicted {c.predicted}, measured {c.measured}" for c in failed)


def test_feigenbaum_first_superstable_values():
    from complex_systems.chaos import superstable_parameters
    R = superstable_parameters(3)
    assert R[1] == pytest.approx(1 + 5 ** 0.5)
    assert R[2] == pytest.approx(3.4985616993, abs=1e-9)


def test_dhar_mean_avalanche_small_lattice():
    # 2x2 lattice: Delta = 4I - A(4-cycle); by symmetry 4x - 2x = 1, so every entry of Delta^-1 1 is 1/2
    from complex_systems.criticality import dhar_mean_avalanche
    assert dhar_mean_avalanche(2) == pytest.approx(0.5)


def test_hex_cluster_counts():
    from complex_systems.reliability import hex_cluster
    xy, edges = hex_cluster(3)
    assert len(xy) == 37 and len(edges) == 90
