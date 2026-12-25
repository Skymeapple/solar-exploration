"""Parameterised Atlantic-sector + circumpolar-channel ocean, built on Veros.

This is the standard Veros/pyOM2 ``acc`` configuration (a 60 deg wide basin from
40S to 44N joined to a re-entrant Southern Ocean channel, 2 km deep) with a small
number of *forcing/geometry switches* added so that controlled experiments can be
run.  No model numerics are touched: all dynamics, mixing closures and the
equation of state are the unmodified Veros 1.7 primitive-equation core.

Experiment configuration (all optional, see ``DEFAULTS``):

  res            horizontal refinement factor (1 -> 2 deg, 2 -> 1 deg)
  dt_factor      multiplies both model time steps (convergence testing)
  so_wind        multiplies the Southern Ocean (channel) zonal wind stress
  nh_wind        multiplies the northern-basin zonal wind stress
  hosing_sv      freshwater flux [Sv] added north of ``hosing_lat`` (compensated
                 elsewhere so that the global-mean salinity is conserved)
  warming        uniform increase of the restoring temperature [K]
  polar_amp      additional warming at the northern boundary, ramping linearly
                 from 0 at 20N [K]
  close_drake    close the circumpolar channel with a land bridge
  kappa_factor   multiplies the background vertical diffusivity
  no_surface_heat  switch off surface heat exchange (conservation test)
"""

import json
import os

from veros import veros_routine
from veros.core.operators import numpy as npx, update, at
from veros.distributed import global_min, global_max
from veros.setups.acc import ACCSetup
from veros.variables import allocate, Variable

YEAR = 365 * 86400.0

DEFAULTS = dict(
    name="ctrl",
    res=1,
    dt_factor=1.0,
    so_wind=1.0,
    nh_wind=1.0,
    hosing_sv=0.0,
    hosing_lat=30.0,
    warming=0.0,
    polar_amp=0.0,
    close_drake=False,
    kappa_factor=1.0,
    no_surface_heat=False,
    years=1.0,
    restart_in=None,
    avg_years=1.0,
)


def load_config():
    cfg = dict(DEFAULTS)
    cfg.update(json.loads(os.environ.get("OCEAN_CFG", "{}")))
    unknown = set(cfg) - set(DEFAULTS)
    if unknown:
        raise KeyError(f"unknown config keys: {sorted(unknown)}")
    return cfg


class SectorOcean(ACCSetup):
    cfg = dict(DEFAULTS)

    @veros_routine
    def set_parameter(self, state):
        super().set_parameter(state)
        s, c = state.settings, self.cfg
        res = int(c["res"])
        s.identifier = c["name"]
        s.description = "Sector ocean experiment: " + json.dumps(c, sort_keys=True)
        s.nx, s.ny = 30 * res, 42 * res
        s.dt_mom = 4800.0 * c["dt_factor"] / res
        s.dt_tracer = 43200.0 * c["dt_factor"] / res
        s.A_h = (2.0 / res * s.degtom) ** 3 * 2e-11
        s.kappaH_min = 2e-5 * c["kappa_factor"]
        s.runlen = YEAR * c["years"]
        s.restart_output_filename = "{identifier}.restart.h5"
        if c["restart_in"]:
            s.restart_input_filename = c["restart_in"]
        state.var_meta.update(
            fw_flux=Variable("fw_flux", ("xt", "yt"), "m/s", "Surface freshwater flux (hosing)"),
        )

    @veros_routine
    def set_grid(self, state):
        super().set_grid(state)
        vs = state.variables
        res = int(self.cfg["res"])
        vs.dxt = update(vs.dxt, at[...], 2.0 / res)
        vs.dyt = update(vs.dyt, at[...], 2.0 / res)

    @veros_routine
    def set_topography(self, state):
        vs = state.variables
        x, y = npx.meshgrid(vs.xt, vs.yt, indexing="ij")
        if self.cfg["close_drake"]:
            vs.kbot = (x > 2.0).astype("int")
        else:
            vs.kbot = npx.logical_or(x > 2.0, y < -20).astype("int")

    @veros_routine
    def set_initial_conditions(self, state):
        super().set_initial_conditions(state)
        vs, s, c = state.variables, state.settings, self.cfg

        # --- wind stress scaling (TKE surface forcing is rebuilt consistently) ---
        fac = npx.where(vs.yt < -20, c["so_wind"], npx.where(vs.yt > 10, c["nh_wind"], 1.0))
        vs.surface_taux = vs.surface_taux * fac[None, :]
        vs.forc_tke_surface = update(
            vs.forc_tke_surface,
            at[2:-2, 2:-2],
            npx.sqrt((0.5 * (vs.surface_taux[2:-2, 2:-2] + vs.surface_taux[1:-3, 2:-2]) / s.rho_0) ** 2) ** 1.5,
        )

        # --- restoring temperature perturbation ---
        yt_max = global_max(vs.yt.max())
        ramp = npx.clip((vs.yt - 20.0) / (yt_max - 20.0), 0.0, 1.0)
        vs.t_star = vs.t_star + c["warming"] + c["polar_amp"] * ramp
        if c["no_surface_heat"]:
            vs.t_rest = vs.t_rest * 0.0

        # --- freshwater hosing, compensated to conserve global-mean salinity ---
        vs.fw_flux = allocate(state.dimensions, ("xt", "yt"))
        if c["hosing_sv"] != 0.0:
            mask = vs.maskT[:, :, -1]
            area = vs.area_t * mask
            box = area * (vs.yt[None, :] > c["hosing_lat"])
            a_box = box[2:-2, 2:-2].sum()
            a_tot = area[2:-2, 2:-2].sum()
            flux = c["hosing_sv"] * 1e6
            vs.fw_flux = (flux / a_box) * (box > 0) * mask - (flux / a_tot) * mask

    @veros_routine
    def set_forcing(self, state):
        vs = state.variables
        vs.forc_temp_surface = vs.t_rest * (vs.t_star - vs.temp[:, :, -1, vs.tau])
        # virtual salt flux: freshwater input dilutes the surface layer
        vs.forc_salt_surface = -vs.salt[:, :, -1, vs.tau] * vs.fw_flux

    @veros_routine
    def set_diagnostics(self, state):
        s, d, c = state.settings, state.diagnostics, self.cfg
        d["averages"].output_variables = (
            "temp", "salt", "u", "v", "w", "psi", "rho", "p_hydro", "surface_taux",
            "forc_temp_surface", "forc_salt_surface", "K_gm", "kappaH",
        )
        d["averages"].output_frequency = YEAR * c["avg_years"]
        d["averages"].sampling_frequency = s.dt_tracer
        d["overturning"].output_frequency = YEAR * c["avg_years"]
        d["overturning"].sampling_frequency = s.dt_tracer * 2
        d["energy"].output_frequency = YEAR * c["avg_years"]
        d["energy"].sampling_frequency = s.dt_tracer * 2


def build(cfg=None):
    """Return a configured (not yet set-up) Veros simulation object."""
    full = dict(DEFAULTS)
    full.update(cfg or {})
    SectorOcean.cfg = full
    return SectorOcean()
