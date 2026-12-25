# Crustal structure and earthquakes near Los Angeles

How the crust under Los Angeles shapes how often earthquakes happen and how large they get: patterns measured in
the earthquake catalog, reproduced or contradicted by an earthquake-cycle simulator, and checked against physical
laws. Results and analysis: **[docs/REPORT.md](docs/REPORT.md)**. Every verdict is in
[`results/ledger.csv`](results/ledger.csv).

This study is independent of the rocket and mission work in the rest of the repository.

## Programs and data

| What | Source |
|---|---|
| QDYN, quasi-dynamic rate-and-state earthquake-cycle simulator | github.com/ydluo/qdyn, pinned commit |
| CVM-S4, SCEC Southern California 3-D velocity model, Fortran code and data | github.com/SCECcode/cvms, pinned commit |
| Earthquake catalog 1981-2025 | Southern California Earthquake Data Center, public bucket `scedc-pds` |

## Run it

Needs gfortran, an MPI Fortran wrapper, and Python with numpy, scipy, pandas, matplotlib and termcolor.

```bash
tools/setup.sh ext
```

```bash
python3 fetch_catalog.py && python3 structure.py && python3 observe.py && python3 tiles.py
```

```bash
python3 verify_code.py && python3 tools/qdyn_benchmark.py
```

```bash
for s in sweeps fresh la complex; do python3 simulate.py $s; done
```

```bash
python3 analyze_sim.py && python3 compare.py && python3 gate.py && python3 plots.py
```

The simulations take about an hour on four cores. `gate.py` exits non-zero if a check of the code itself fails.

| File | Role |
|---|---|
| `fetch_catalog.py`, `structure.py` | inputs: catalog for the study box; CVM-S4 sampled on a 2 km grid |
| `observe.py`, `tiles.py` | measured patterns and the observational evidence |
| `qd.py` | QDYN set up as a fault column through a given crustal structure |
| `verify_code.py`, `tools/qdyn_benchmark.py` | the simulator against closed-form laws, an independent stress kernel and its own benchmark |
| `simulate.py`, `analyze_sim.py`, `compare.py` | experiments, their evidence, and simulation against observation |
| `gate.py` | the only place a verdict is issued |
