# Solar exploration

Raptor-class rocket engine design and digital verification, leading to a vehicle and mission study for Mars and the wider solar system.

## Contents

- [`docs/complex-systems-study.md`](docs/complex-systems-study.md): a study of the system-level laws (feedback, synchronization, phase transitions, self-organized criticality, cascades, percolation, chaos) that govern interacting parts, each verified against its exact prediction, with consequences for engine and cluster design.
- `complex_systems/`: the simulations behind that study. Run them with `python -m complex_systems.run_all`. The quick-mode gates run with `pytest tests`.
- `results/complex_systems/`: results table (`RESULTS.md`), raw `results.json` and figures from the last full run.
