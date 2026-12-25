# PCB electromagnetic and thermal study

Numerical experiments on a multilayer FR-4 board with openEMS (3-D FDTD), GetDP/Gmsh (finite
elements) and ngspice (circuits). Every run repeats all twelve experiments and checks them against
exact solutions, a second solver, or the IPC-2221 charts.
Results and analysis: **[docs/REPORT.md](docs/REPORT.md)**.

Install the solvers (Ubuntu 24.04, as root, about 15 minutes; openEMS is compiled from source):

```bash
./setup_tools.sh
```

```bash
. /opt/pcbenv/bin/activate
```

Run everything (about 10 minutes on 4 cores). Writes `results/*.csv` and exits non-zero if any
check fails. Pass `em`, `thermal`, or experiment names such as `E4 T2` to run a part.

```bash
python run_all.py
```

Plant four physics errors and require the checks to catch each one:

```bash
python tools/negative_controls.py
```

Redraw the figures in `docs/`:

```bash
python tools/plots.py
```

| Path | Contents |
|---|---|
| `pcbsim/xsection.py` | 2-D field solver for trace cross-sections: capacitance and inductance matrices |
| `pcbsim/thermal.py` | heat conduction: planar, axisymmetric, 3-D, steady and transient |
| `pcbsim/electrothermal.py` | coupled current flow and heating in the plane of the board |
| `pcbsim/formulas.py` | exact solutions and standard formulas used as references |
| `experiments/` | the experiments and their acceptance criteria |
| `results/verification.csv` | every check: value, reference, error, tolerance |
