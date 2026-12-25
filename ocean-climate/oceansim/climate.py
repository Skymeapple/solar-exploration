"""Climate impact of ocean heat transport, using the climlab energy-balance model.

A zonal-mean, annual-mean EBM (climlab.EBM: A+BT outgoing longwave, annual
insolation, ice-albedo feedback, diffusive atmospheric heat transport) is given a
*prescribed* ocean heat transport OHT(lat); its convergence heats the surface.
Varying OHT while everything else is fixed isolates what the ocean circulation
does to surface climate.
"""

import warnings

import numpy as np

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import climlab
    from climlab.process.energy_budget import ExternalEnergySource

RADIUS = 6.373e6  # climlab's Earth radius
PW = 1e15


def oht_profile(lat, sym_pw=1.45, cross_eq_pw=0.4, n=9.0):
    """Observed-like global ocean heat transport [PW], positive northward.

    A hemispherically antisymmetric part (wind-driven subtropical cells and gyres;
    peak ``sym_pw`` near 18 deg) plus a northward cross-equatorial part
    (``cross_eq_pw`` at the equator) that represents the Atlantic overturning.
    Defaults give ~1.8 PW at 18N and ~-1.1 PW at 18S, cf. Trenberth & Caron (2001),
    Ganachaud & Wunsch (2003), Forget & Ferreira (2019).
    """
    phi = np.deg2rad(np.asarray(lat, float))
    shape = np.sin(phi) * np.cos(phi) ** n
    phi_pk = np.arctan(1 / np.sqrt(n))
    shape = shape / (np.sin(phi_pk) * np.cos(phi_pk) ** n)
    return sym_pw * shape + cross_eq_pw * np.cos(phi) ** 2


def convergence(oht_pw_bounds, lat_bounds):
    """Heating [W/m2] of each latitude band from OHT [PW] given at band edges."""
    phi = np.deg2rad(lat_bounds)
    area = 2 * np.pi * RADIUS**2 * np.diff(np.sin(phi))
    return -np.diff(np.asarray(oht_pw_bounds) * PW) / area


def run_ebm(oht_func=None, num_lat=90, years=40.0, D=0.555, ts_init=None, **params):
    """Integrate the EBM to equilibrium. ``oht_func(lat_bounds) -> PW`` (or None)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = climlab.EBM(num_lat=num_lat, D=D, **params)
        if ts_init is not None:
            m.Ts[:] = np.asarray(ts_init).reshape(m.Ts.shape)
        oht_b = np.zeros(num_lat + 1) if oht_func is None else np.asarray(oht_func(m.lat_bounds), float)
        oht_b[0] = oht_b[-1] = 0.0
        src = ExternalEnergySource(state=m.state, timestep=m.timestep)
        src.heating_rate["Ts"] = convergence(oht_b, m.lat_bounds).reshape(m.Ts.shape)
        m.add_subprocess("ocean_heat_transport", src)
        m.integrate_years(years, verbose=False)
    lat = np.asarray(m.lat)
    w = np.cos(np.deg2rad(lat))
    ts = np.asarray(m.Ts).ravel()
    ice = np.asarray(m.icelat).ravel()
    return dict(
        lat=lat,
        lat_bounds=np.asarray(m.lat_bounds),
        Ts=ts,
        oht_pw=oht_b,
        aht_pw=np.asarray(m.heat_transport).ravel(),
        ocean_heating_wm2=np.asarray(src.heating_rate["Ts"]).ravel(),
        ASR=np.asarray(m.ASR).ravel(),
        OLR=np.asarray(m.OLR).ravel(),
        global_mean_Ts=float((ts * w).sum() / w.sum()),
        nh_mean_Ts=float((ts * w)[lat > 0].sum() / w[lat > 0].sum()),
        sh_mean_Ts=float((ts * w)[lat < 0].sum() / w[lat < 0].sum()),
        eq_pole_gradient=float(ts[np.abs(lat) < 10].mean() - ts[np.abs(lat) > 70].mean()),
        ice_edge_south=float(ice[0]),
        ice_edge_north=float(ice[-1]),
        toa_imbalance=float(((np.asarray(m.ASR).ravel() - np.asarray(m.OLR).ravel()) * w).sum() / w.sum()),
    )
