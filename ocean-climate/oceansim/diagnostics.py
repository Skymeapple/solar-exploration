"""Physical diagnostics for sector-ocean output (annual-mean Veros NetCDF files).

All functions take plain numpy arrays / xarray datasets on the Veros C-grid:
tracers at (zt, yt, xt), u at (zt, yt, xu), v at (zt, yu, xt), w at (zw, yt, xt).
``xu[i]`` is the eastern face of T-cell i, ``yu[j]`` its northern face and
``zw[k]`` its upper face.
"""

import numpy as np

# constants identical to the ones used inside Veros
RADIUS = 6370e3
OMEGA = np.pi / 43082.0
RHO0 = 1024.0
CP = 3991.86795711963
GRAV = 9.81
DEPTH = 2060.0
SV = 1e6
PW = 1e15


def coriolis(lat):
    return 2 * OMEGA * np.sin(np.deg2rad(lat))


def beta(lat):
    return 2 * OMEGA * np.cos(np.deg2rad(lat)) / RADIUS


class Grid:
    def __init__(self, ds):
        self.xt, self.xu = ds.xt.values, ds.xu.values
        self.yt, self.yu = ds.yt.values, ds.yu.values
        self.zt, self.zw = ds.zt.values, ds.zw.values
        self.dlon = np.deg2rad(self.xt[1] - self.xt[0])
        self.dlat = np.deg2rad(self.yt[1] - self.yt[0])
        self.dz = np.diff(np.concatenate([[-DEPTH], self.zw]))  # thickness of T cells
        self.dy = RADIUS * self.dlat
        self.dx_t = RADIUS * np.cos(np.deg2rad(self.yt)) * self.dlon  # zonal width at T/u rows
        self.dx_u = RADIUS * np.cos(np.deg2rad(self.yu)) * self.dlon  # zonal width at v rows
        self.area_t = self.dx_t * self.dy  # (yt,)

    def ocean_mask(self, ds):
        """Wet T-cells, shape (zt, yt, xt)."""
        t = ds.temp.isel(Time=0).values
        return np.isfinite(t) & (ds.salt.isel(Time=0).values > 1.0)


def _f(a):
    return np.nan_to_num(np.asarray(a, dtype=float))


# ----------------------------------------------------------------------------- transports
def acc_transport(u, g, lat_max=-20.0):
    """Zonal volume transport [Sv] through every meridional section of the channel."""
    sel = g.yt < lat_max
    tr = (_f(u)[:, sel, :] * g.dz[:, None, None] * g.dy).sum(axis=(0, 1)) / SV
    return tr  # function of xu


def overturning_from_v(v, g):
    """Eulerian meridional overturning streamfunction [Sv] at (zw, yu), integrated
    upward from the sea floor; positive = clockwise (northward flow above)."""
    vt = (_f(v) * g.dx_u[None, :, None]).sum(axis=2) * g.dz[:, None]  # (zt, yu) m3/s
    return np.cumsum(vt, axis=0) / SV * -1.0 + vt.sum(axis=0)[None, :] / SV


def heat_transport_advective(v, temp, g):
    """Northward heat transport by the resolved annual-mean flow [PW] at yu."""
    t_v = 0.5 * (_f(temp) + np.roll(_f(temp), -1, axis=1))
    wet = (np.abs(_f(temp)) > 0) & (np.abs(np.roll(_f(temp), -1, axis=1)) > 0)
    t_v = np.where(wet, t_v, 0.0)
    flux = _f(v) * t_v * g.dx_u[None, :, None] * g.dz[:, None, None]
    return RHO0 * CP * flux.sum(axis=(0, 2)) / PW


def heat_content_by_lat(temp, g):
    """rho0 cp * integral of T over x and z, per latitude row [J] at yt."""
    return RHO0 * CP * (_f(temp) * g.dz[:, None, None] * g.area_t[None, :, None]).sum(axis=(0, 2))


def heat_transport_implied(qsurf, g, storage=None):
    """Northward heat transport implied by the surface heat flux [PW] at yu.

    qsurf is the Veros ``forc_temp_surface`` (m K / s, positive into the ocean).
    With closed southern boundary, OHT(yu_j) = sum_{j' <= j} (Q - dH/dt).
    ``storage`` is dH/dt per latitude row [W] (optional).
    """
    q = RHO0 * CP * (_f(qsurf) * g.area_t[:, None]).sum(axis=1)  # W per row
    if storage is not None:
        q = q - storage
    return np.cumsum(q) / PW


def surface_heat_flux_wm2(qsurf):
    return RHO0 * CP * np.asarray(qsurf)


# ----------------------------------------------------------------------------- balances
def sverdrup_streamfunction(taux, g, mask_t):
    """Sverdrup-balance barotropic streamfunction [Sv] at (yt, xu).

    beta * V = curl_z(tau) / rho0 with V the depth-integrated meridional velocity;
    integrated westward from the eastern wall of the basin.
    taux: (yt, xu) zonal wind stress [N/m2]; mask_t: (yt, xt) wet surface cells.
    """
    lat = np.deg2rad(g.yt)
    tau_zonal = _row_profile(taux)
    curl = -np.gradient(tau_zonal * np.cos(lat), lat) / (RADIUS * np.cos(lat))
    v_sv = curl / (RHO0 * beta(g.yt))  # m2/s
    wet = mask_t.astype(float)
    # psi(x) = - integral_x^{xE} V dx  (psi = 0 on the eastern wall; V = d psi / dx)
    vdx = v_sv[:, None] * g.dx_t[:, None] * wet
    psi = -(np.cumsum(vdx[:, ::-1], axis=1)[:, ::-1])
    # shift from T-cell centres to the western face (xu[i-1]) convention -> value at xu[i]
    psi_u = np.roll(psi, -1, axis=1)
    psi_u[:, -1] = 0.0
    return psi_u / SV


def _row_profile(field2d):
    """Zonal mean over non-zero entries of a (y, x) field."""
    a = _f(field2d)
    n = (a != 0).sum(axis=1)
    return np.where(n > 0, a.sum(axis=1) / np.maximum(n, 1), 0.0)


def thermal_wind_terms(v, rho, g):
    """Both sides of the thermal-wind relation  f dv/dz = -(g/rho0) d(rho)/dx.

    Returned at (zw[:-1], yu, xu): v is averaged zonally to xu, rho meridionally
    to yu, and the density gradient is taken across the xu face.
    """
    v, rho = np.asarray(v, float), np.asarray(rho, float)
    v_u = 0.5 * (v + np.roll(v, -1, axis=2))
    rho_v = 0.5 * (rho + np.roll(rho, -1, axis=1))
    drdx = (np.roll(rho_v, -1, axis=2) - rho_v) / g.dx_u[None, :, None]
    dvdz = (v_u[1:] - v_u[:-1]) / np.diff(g.zt)[:, None, None]
    lhs = coriolis(g.yu)[None, :, None] * dvdz
    rhs = -GRAV / RHO0 * 0.5 * (drdx[1:] + drdx[:-1])
    return lhs, rhs


def thermal_wind_check(v, rho, g, lat_range=(14.0, 38.0), x_range=(10.0, 54.0), z_range=(-2000.0, -250.0)):
    """Interior-basin samples of both thermal-wind terms (flattened, finite only)."""
    lhs, rhs = thermal_wind_terms(v, rho, g)
    zz = g.zw[:-1]
    sel = np.ix_(
        (zz >= z_range[0]) & (zz <= z_range[1]),
        (g.yu >= lat_range[0]) & (g.yu <= lat_range[1]),
        (g.xu >= x_range[0]) & (g.xu <= x_range[1]),
    )
    a, b = lhs[sel].ravel(), rhs[sel].ravel()
    ok = np.isfinite(a) & np.isfinite(b)
    return a[ok], b[ok]


def ekman_transport_theory(taux, g):
    """Zonally integrated meridional Ekman transport [Sv] at yt: -tau_x L / (rho0 f)."""
    tau = _f(taux)
    length = ((tau != 0) * g.dx_t[:, None]).sum(axis=1)
    f = coriolis(g.yt)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(f != 0, -_row_profile(taux) * length / (RHO0 * f), np.nan) / SV


def ekman_transport_model(v, g):
    """Surface-layer meridional transport [Sv] at yu, diagnosed as the extremum of
    the Eulerian overturning streamfunction in the upper 300 m.

    In a zonally re-entrant channel without topography the zonally integrated
    geostrophic meridional flow vanishes at every depth, so this equals the
    Ekman transport exactly; in a walled basin it also contains a geostrophic part.
    """
    psi = overturning_from_v(v, g)  # (zw, yu), zero at the surface
    upper = g.zw >= -300.0
    sub = psi[upper]
    idx = np.abs(sub).argmax(axis=0)
    return sub[idx, np.arange(sub.shape[1])]


def residual_overturning(vsf_depth, bolus_depth):
    """Residual (Eulerian + parameterised-eddy) overturning [Sv] at (zw, yu) in the
    usual sign convention (positive = northward upper limb).  Veros integrates
    upward from the bottom, hence the sign flip; the surface value is zero by
    construction (no flow through the sea surface)."""
    psi = -(np.asarray(vsf_depth, float) + np.asarray(bolus_depth, float)) / SV
    psi[-1] = 0.0
    return psi


def amoc_index(psi, g, lat_min=0.0, z_max=-250.0):
    """Maximum of the overturning streamfunction north of ``lat_min`` below ``z_max``."""
    sel = np.ix_(g.zw <= z_max, g.yu >= lat_min)
    return float(np.nanmax(psi[sel]))


# ----------------------------------------------------------------------------- bulk measures
def volume_mean(field, g, mask):
    w = g.dz[:, None, None] * g.area_t[None, :, None] * mask
    return float((_f(field) * w).sum() / w.sum())


def area_mean_surface(field2d, g, mask2d):
    w = g.area_t[:, None] * mask2d
    return float((_f(field2d) * w).sum() / w.sum())


def thermocline_depth(temp, g, mask, lat_range=(-10.0, 30.0)):
    """Integral thermocline depth scale [m]: int (T-Tb) z dz / int (T-Tb) dz, basin mean."""
    sel = (g.yt >= lat_range[0]) & (g.yt <= lat_range[1])
    w = (g.area_t[None, :, None] * mask)[:, sel, :]
    prof = (_f(temp)[:, sel, :] * w).sum(axis=(1, 2)) / w.sum(axis=(1, 2))
    anom = prof - prof[0]
    return float(-(anom * g.zt * g.dz).sum() / (anom * g.dz).sum())


def steric_height(rho, rho_ref, g, mask):
    """Area-mean steric sea-level change [m] relative to a reference density field."""
    d = -(_f(rho) - _f(rho_ref)) / RHO0 * g.dz[:, None, None] * mask
    return area_mean_surface(d.sum(axis=0), g, mask[-1])


# ----------------------------------------------------------------------------- channel momentum balance
def channel_meridional_transport(u, taux, g, a_h, lat_max=-20.0, z_bottom_layer=-1700.0):
    """Zonally integrated northward transport [Sv] above the bottom boundary layer
    in the re-entrant channel, predicted from the zonal momentum balance.

    With no walls there is no zonal pressure gradient, so in steady state
        -f V = tau_x / rho0 + int F_visc dz          (per unit zonal length)
    Returns (lat, inviscid, viscous): the classical Ekman value (-tau L / rho0 f)
    and the value including Veros' harmonic lateral friction (cosine-scaled A_h,
    free-slip walls) evaluated from the zonal-mean zonal velocity.
    """
    sel = g.yt < lat_max
    cost, cosu = np.cos(np.deg2rad(g.yt)), np.cos(np.deg2rad(g.yu))
    ub = _f(u).mean(axis=2)  # channel rows are ocean at every longitude
    flux = a_h * cosu[None, :-1] ** 2 * (ub[:, 1:] - ub[:, :-1]) / g.dy  # at yu[j], j = 0..ny-2
    flux = np.concatenate([np.zeros((ub.shape[0], 1)), flux], axis=1)  # southern wall: free slip
    fric = (flux[:, 1:] - flux[:, :-1]) / (cost[None, :-1] * g.dy)  # du/dt at yt[:-1]
    above = g.zw - g.dz >= z_bottom_layer
    f_int = np.zeros(len(g.yt))
    f_int[:-1] = (fric * g.dz[:, None])[above].sum(axis=0)
    length = g.dx_t * len(g.xt)
    tau = _row_profile(taux)
    f = coriolis(g.yt)
    inviscid = -(tau / RHO0) * length / f / SV
    viscous = -(tau / RHO0 + f_int) * length / f / SV
    return g.yt[sel], inviscid[sel], viscous[sel]


def interior_overturning_at(v, g, depth=1100.0):
    """Eulerian overturning streamfunction [Sv] at mid-depth, interpolated to yt."""
    psi = overturning_from_v(v, g)
    k = int(np.argmin(np.abs(g.zw + depth)))
    return np.interp(g.yt, g.yu, psi[k])
