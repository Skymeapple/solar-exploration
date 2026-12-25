# Solar exploration

Raptor-class rocket engine design and digital verification, leading to a vehicle and mission study for Mars and the wider solar system.

## The simulator

A Lean 4 program covering engine thermochemistry, compressible nozzle flow, N-body orbital mechanics and
Earth-Mars mission analysis. Every run repeats all experiments and checks them against exact solutions,
an independent code (Cantera), JPL ephemerides and flown spacecraft trajectories.
Results and analysis: **[docs/REPORT.md](docs/REPORT.md)**.

Install [elan](https://github.com/leanprover/elan), then from the repository root:

```bash
lake build
```

```bash
.lake/build/bin/solar
```

The run takes a few seconds, writes `results/*.csv`, and exits non-zero if any check fails.
Pass `engine`, `gas` or `orbit` to run one part.

The proofs are a separate package because they need Mathlib (a download of several GB):

```bash
cd proofs && lake exe cache get && lake build
```

| Path | Contents |
|---|---|
| `Solar/Kernels.lean` | formulas written once for any number type; run on `Float`, proved on `ℝ` |
| `Solar/Engine.lean`, `GasDyn.lean`, `Orbit.lean` | the physics models |
| `Solar/Exp/` | the experiments and their acceptance criteria |
| `proofs/` | theorems about the kernels, with an axiom audit |
| `data/ref/` | reference data; regenerate with `tools/fetch_*.py` and `tools/gen_cantera_ref.py` |
| `tools/mutation_test.py` | plants physics bugs and requires the checks to catch them |
| `tools/plots.py` | figures in `docs/` |

## Complex-systems study

[`docs/complex-systems-study.md`](docs/complex-systems-study.md) covers the system-level laws that govern interacting parts: feedback, synchronization, phase transitions, self-organized criticality, cascades, percolation and chaos. Each law is checked against its exact prediction by an independent simulation, and the study draws consequences for engine and cluster design. It needs Python with the packages in `requirements.txt`:

```bash
pip install -r requirements.txt
```

```bash
python -m complex_systems.run_all
```

The full run takes about 10 minutes and writes `results/complex_systems/`. The quick-mode gates run in under a minute:

```bash
pytest tests
```

| Path | Contents |
|---|---|
| `complex_systems/` | the eight studies and the runner |
| `tests/` | quick-mode verification gates |
| `results/complex_systems/` | results table (`RESULTS.md`), `results.json` and figures from the last full run |
