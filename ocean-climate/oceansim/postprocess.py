"""Load experiment output and reduce it to time series and window-mean fields."""

import glob
import os

# Readers must never take the HDF5 file lock: a running Veros model re-opens its
# output files for appending and aborts if somebody else holds the lock.
os.environ.setdefault("HDF5_USE_FILE_LOCKING", "FALSE")

import numpy as np  # noqa: E402
import xarray as xr  # noqa: E402

from . import diagnostics as D  # noqa: E402

YEAR_DAYS = 365.0


class Run:
    """One experiment = one or more consecutive output segments (directories)."""

    def __init__(self, root, *segments):
        self.name = segments[-1]
        avg, ovt = [], []
        for seg in segments:
            a = glob.glob(os.path.join(root, seg, "*.averages.nc"))
            o = glob.glob(os.path.join(root, seg, "*.overturning.nc"))
            if not a:
                raise FileNotFoundError(f"no output for segment {seg} in {root}")
            avg.append(xr.open_dataset(a[0]))
            ovt.append(xr.open_dataset(o[0])[["vsf_depth", "bolus_depth"]])
        self.ds = xr.concat(avg, "Time") if len(avg) > 1 else avg[0]
        self.ov = xr.concat(ovt, "Time") if len(ovt) > 1 else ovt[0]
        n = min(len(self.ds.Time), len(self.ov.Time))
        self.ds, self.ov = self.ds.isel(Time=slice(0, n)), self.ov.isel(Time=slice(0, n))
        self.g = D.Grid(self.ds)
        self.mask = self.g.ocean_mask(self.ds)
        # end-of-year time stamps -> model year covered by each annual mean (1-based)
        self.years = np.round(self.ds.Time.values / YEAR_DAYS).astype(int)

    # ------------------------------------------------------------------ helpers
    def idx(self, y0, y1):
        sel = np.where((self.years >= y0) & (self.years <= y1))[0]
        if len(sel) == 0:
            raise ValueError(f"{self.name}: no data for years {y0}-{y1} (have {self.years[0]}-{self.years[-1]})")
        return sel

    def mean(self, var, y0, y1):
        src = self.ov if var in ("vsf_depth", "bolus_depth") else self.ds
        return src[var].isel(Time=self.idx(y0, y1)).mean("Time").values

    def residual_moc(self, y0, y1):
        return D.residual_overturning(self.mean("vsf_depth", y0, y1), self.mean("bolus_depth", y0, y1))

    def eulerian_moc(self, y0, y1):
        return D.residual_overturning(self.mean("vsf_depth", y0, y1), 0.0)

    def storage(self, y0, y1):
        """dH/dt per latitude row [W] over the window, from annual-mean heat content."""
        g = self.g
        h = lambda i: D.heat_content_by_lat(self.ds.temp.isel(Time=i).values, g)  # noqa: E731
        sel = self.idx(y0, y1)
        i0, i1 = sel[0], sel[-1]
        start = 0.5 * (h(i0 - 1) + h(i0)) if i0 > 0 else h(i0)
        end = 0.5 * (h(i1) + h(i1 + 1)) if i1 + 1 < len(self.years) else h(i1)
        t0 = (self.years[i0] - 1.0) if i0 > 0 else (self.years[i0] - 0.5)
        t1 = self.years[i1] if i1 + 1 < len(self.years) else (self.years[i1] - 0.5)
        return (end - start) / ((t1 - t0) * YEAR_DAYS * 86400.0)

    def heat_transports(self, y0, y1):
        """Northward heat transport [PW] at yu: total (surface flux minus storage),
        resolved-flow advective part and the remainder (parameterised eddies + diffusion)."""
        g = self.g
        total = D.heat_transport_implied(self.mean("forc_temp_surface", y0, y1), g, self.storage(y0, y1))
        sel = self.idx(y0, y1)
        adv = np.mean(
            [D.heat_transport_advective(self.ds.v.isel(Time=i).values, self.ds.temp.isel(Time=i).values, g) for i in sel],
            axis=0,
        )
        return dict(total=total, advective=adv, eddy=total - adv)

    # ------------------------------------------------------------------ scalar time series
    def timeseries(self):
        g, m = self.g, self.mask
        out = {k: [] for k in ("year", "acc_sv", "amoc_sv", "amoc_eulerian_sv", "so_cell_sv", "mean_temp", "sst",
                               "sst_north", "surface_heat_wm2", "oht_20n_adv_pw", "thermocline_m", "mean_salt",
                               "deep_temp")}
        north = (g.yt > 30)[:, None] * m[-1]
        deep = m & (g.zt < -1000)[:, None, None]
        for i, yr in enumerate(self.years):
            d = self.ds.isel(Time=i)
            o = self.ov.isel(Time=i)
            temp = d.temp.values
            res = D.residual_overturning(o.vsf_depth.values, o.bolus_depth.values)
            eul = D.residual_overturning(o.vsf_depth.values, 0.0)
            out["year"].append(int(yr))
            out["acc_sv"].append(float(D.acc_transport(d.u.values, g).mean()))
            out["amoc_sv"].append(D.amoc_index(res, g))
            out["amoc_eulerian_sv"].append(D.amoc_index(eul, g))
            so = res[np.ix_(g.zw <= -250, g.yu <= -20)]
            out["so_cell_sv"].append(float(np.nanmax(so)))
            out["mean_temp"].append(D.volume_mean(temp, g, m))
            out["mean_salt"].append(D.volume_mean(d.salt.values, g, m))
            out["deep_temp"].append(D.volume_mean(temp, g, deep))
            out["sst"].append(D.area_mean_surface(temp[-1], g, m[-1]))
            out["sst_north"].append(D.area_mean_surface(temp[-1], g, north))
            out["surface_heat_wm2"].append(D.RHO0 * D.CP * D.area_mean_surface(d.forc_temp_surface.values, g, m[-1]))
            adv = D.heat_transport_advective(d.v.values, temp, g)
            out["oht_20n_adv_pw"].append(float(np.interp(20.0, g.yu, adv)))
            out["thermocline_m"].append(D.thermocline_depth(temp, g, m))
        return {k: np.array(v) for k, v in out.items()}
