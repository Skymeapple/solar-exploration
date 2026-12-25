import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from veros import runtime_settings as rs  # noqa: E402

rs.backend = "numpy"
rs.force_overwrite = False  # Veros refuses force_overwrite in restart runs
rs.loglevel = "error"

from veros import veros_routine  # noqa: E402
from oceansim import sector  # noqa: E402

STEP_YEARS = 43200.0 / sector.YEAR  # one default tracer step, in years


class Recorder(sector.SectorOcean):
    """SectorOcean that accumulates surface fluxes and time-mean v in memory."""

    @veros_routine
    def after_timestep(self, state):
        vs, s = state.variables, state.settings
        area = np.asarray(vs.area_t * vs.maskT[:, :, -1])[2:-2, 2:-2]
        self.heat_in = getattr(self, "heat_in", 0.0) + float(
            (np.asarray(vs.forc_temp_surface)[2:-2, 2:-2] * area).sum() * s.dt_tracer
        )
        self.salt_in = getattr(self, "salt_in", 0.0) + float(
            (np.asarray(vs.forc_salt_surface)[2:-2, 2:-2] * area).sum() * s.dt_tracer
        )
        self.nrec = getattr(self, "nrec", 0) + 1
        if self.nrec > getattr(self, "skip", 0):
            self.v_sum = getattr(self, "v_sum", 0.0) + np.asarray(vs.v[..., vs.tau])
            self.v_n = getattr(self, "v_n", 0) + 1


def content(sim, name):
    """Volume integral of a tracer over the wet domain."""
    vs = sim.state.variables
    w = np.asarray(vs.area_t[:, :, None] * vs.dzt[None, None, :] * vs.maskT)[2:-2, 2:-2]
    return float((np.asarray(getattr(vs, name)[..., vs.tau])[2:-2, 2:-2] * w).sum())


@pytest.fixture
def make_sim(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def _make(steps=0, skip=0, **cfg):
        full = dict(sector.DEFAULTS)
        full.update(cfg)
        # half a step short of the target so float round-off cannot add an extra step
        full["years"] = max(steps - 0.5, 0.0) * STEP_YEARS * full["dt_factor"] / full["res"]
        full["avg_years"] = 1000.0
        Recorder.cfg = full
        sim = Recorder()
        sim.skip = skip
        sim.setup()
        return sim

    return _make
