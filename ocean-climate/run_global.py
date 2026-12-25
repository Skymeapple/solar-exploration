"""Realistic-geometry cross-check: Veros' standard global 4-degree setup.

    python run_global.py OUTDIR NAME YEARS [WARMING_K] [RESTART_FILE]

Needs network access to the Veros asset server for the forcing files.
WARMING_K is added to the sea-surface temperature the model is restored to.
"""
import os
import sys
import time

outdir, name, years = sys.argv[1], sys.argv[2], float(sys.argv[3])
warming = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
restart = os.path.abspath(sys.argv[5]) if len(sys.argv) > 5 else None
os.makedirs(outdir, exist_ok=True)
os.chdir(outdir)

from veros import runtime_settings as rs  # noqa: E402

rs.backend = "numpy"
rs.force_overwrite = restart is None
rs.loglevel = os.environ.get("VEROS_LOGLEVEL", "warning")

from veros import veros_routine  # noqa: E402
from veros.setups.global_4deg.global_4deg import GlobalFourDegreeSetup  # noqa: E402

YEAR = 360 * 86400.0  # the setup's forcing calendar


class Global(GlobalFourDegreeSetup):
    @veros_routine
    def set_parameter(self, state):
        super().set_parameter(state)
        s = state.settings
        s.identifier = name
        s.runlen = years * YEAR
        s.restart_output_filename = "{identifier}.restart.h5"
        if restart:
            s.restart_input_filename = restart

    @veros_routine
    def set_initial_conditions(self, state):
        super().set_initial_conditions(state)
        vs = state.variables
        vs.sst_clim = vs.sst_clim + warming

    @veros_routine
    def set_diagnostics(self, state):
        super().set_diagnostics(state)
        d = state.diagnostics
        d["snapshot"].output_frequency = 0.0
        d["averages"].output_variables = ["temp", "salt", "u", "v", "psi", "forc_temp_surface"]
        d["averages"].output_frequency = YEAR
        d["averages"].sampling_frequency = 86400.0
        d["overturning"].output_frequency = YEAR
        d["overturning"].sampling_frequency = 5 * 86400.0


t0 = time.time()
sim = Global()
sim.setup()
sim.run()
open(f"{name}.done", "w").write(f"{time.time() - t0:.0f}\n")
