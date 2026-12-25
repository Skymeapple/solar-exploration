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

## PCB study

A separate study of electromagnetic and thermal behaviour of multilayer circuit boards, using
openEMS, GetDP and ngspice: **[pcb/docs/REPORT.md](pcb/docs/REPORT.md)**. See [pcb/README.md](pcb/README.md) to run it.
