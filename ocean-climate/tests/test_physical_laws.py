"""Physical-law tests that run the real Veros model for a few steps to months."""
import numpy as np
import pytest

from conftest import content
from oceansim import diagnostics as D


def test_heat_and_salt_conserved_without_surface_fluxes(make_sim):
    """First law: an insulated ocean keeps its heat (and salt) content exactly,
    even while the wind is stirring it."""
    sim = make_sim(steps=40, no_surface_heat=True)
    h0, s0 = content(sim, "temp"), content(sim, "salt")
    sim.run()
    assert abs(content(sim, "temp") - h0) / abs(h0) < 1e-12
    assert abs(content(sim, "salt") - s0) / abs(s0) < 1e-12


def test_heat_budget_closes_against_surface_flux(make_sim):
    """Change in heat content equals the time-integrated surface heat flux."""
    sim = make_sim(steps=40)
    h0 = content(sim, "temp")
    sim.run()
    dh = content(sim, "temp") - h0
    assert abs(sim.heat_in) > 0
    assert abs(dh - sim.heat_in) / abs(sim.heat_in) < 1e-9


def test_hosing_is_compensated_and_salt_budget_closes(make_sim):
    sim = make_sim(steps=40, hosing_sv=0.1)
    vs = sim.state.variables
    area = np.asarray(vs.area_t * vs.maskT[:, :, -1])[2:-2, 2:-2]
    fw = np.asarray(vs.fw_flux)[2:-2, 2:-2]
    total_in = (fw * area)[fw > 0].sum()
    assert abs((fw * area).sum()) < 1e-9 * total_in  # no net volume/salt source
    assert 0.08e6 < total_in < 0.1e6  # 0.1 Sv minus the uniform compensation
    assert np.asarray(vs.yt)[2:-2][(fw > 0).any(axis=0)].min() > 30.0
    s0 = content(sim, "salt")
    sim.run()
    ds = content(sim, "salt") - s0
    assert abs(ds - sim.salt_in) / abs(sim.salt_in) < 1e-5  # limited by round-off of the 4e18 total
    assert abs(ds) / s0 < 1e-8  # global-mean salinity is (very nearly) conserved


def test_unforced_stratified_ocean_stays_at_rest(make_sim):
    """Hydrostatic equilibrium: level isopycnals, no wind, no heating -> no motion."""
    sim = make_sim(steps=20, so_wind=0.0, nh_wind=0.0, no_surface_heat=True)
    sim.run()
    vs = sim.state.variables
    for name in ("u", "v", "w"):
        assert np.abs(np.asarray(getattr(vs, name)[..., vs.tau])).max() < 1e-12


def test_channel_ekman_transport_matches_theory(make_sim):
    """Zonally integrated surface transport in the re-entrant channel equals
    -tau_x L / (rho0 f) (Ekman 1905), averaged over months 5-6 of a spin-up."""
    sim = make_sim(steps=360, skip=240)
    sim.run()
    vs = sim.state.variables
    v = np.moveaxis((sim.v_sum / sim.v_n)[2:-2, 2:-2, :], (0, 1, 2), (2, 1, 0))

    class G:
        pass

    g = G()
    g.yt, g.yu = np.asarray(vs.yt)[2:-2], np.asarray(vs.yu)[2:-2]
    g.zw = np.asarray(vs.zw)
    g.dz = np.asarray(vs.dzt)
    dlon = np.deg2rad(2.0)
    g.dx_t = D.RADIUS * np.cos(np.deg2rad(g.yt)) * dlon
    g.dx_u = D.RADIUS * np.cos(np.deg2rad(g.yu)) * dlon
    taux = np.asarray(vs.surface_taux)[2:-2, 2:-2].T
    theory = D.ekman_transport_theory(taux, g)  # at yt
    model = D.ekman_transport_model(v, g)  # at yu
    theory_u = 0.5 * (theory[:-1] + theory[1:])
    sel = (g.yu[:-1] > -38) & (g.yu[:-1] < -24)
    assert theory_u[sel].min() > 3.0  # northward, several Sv
    ratio = model[:-1][sel] / theory_u[sel]
    # The model sits 5-12 % below the inviscid value: with the large lateral
    # viscosity needed at 2 deg resolution, part of the wind stress is taken up by
    # horizontal friction instead of the Coriolis force.
    assert np.all((ratio > 0.85) & (ratio < 1.02)), ratio


def test_restart_is_bit_reproducible(make_sim, tmp_path):
    """A run interrupted and restarted gives the same answer as an uninterrupted one."""
    a = make_sim(steps=12, name="straight")
    a.run()
    b = make_sim(steps=6, name="part1")
    b.run()
    c = make_sim(steps=6, name="part2", restart_in=str(tmp_path / "part1.restart.h5"))
    c.run()
    assert int(a.state.variables.itt) == 12 and float(a.state.variables.time) == float(c.state.variables.time)
    for name in ("temp", "u", "v", "psi"):
        va, vc = a.state.variables, c.state.variables
        xa = np.asarray(getattr(va, name)[..., va.tau])
        xc = np.asarray(getattr(vc, name)[..., vc.tau])
        np.testing.assert_allclose(xc, xa, rtol=0, atol=1e-10 * max(1.0, np.abs(xa).max()))


def test_equation_of_state_against_teos10(make_sim):
    """Veros' nonlinear equation of state reproduces TEOS-10 (GSW) thermal
    expansion, haline contraction and compressibility to within 10 %."""
    gsw = pytest.importorskip("gsw")
    from veros.core import density

    sim = make_sim(steps=0)
    st = sim.state

    def veros_rho(s, t, p):
        s, t, p = np.broadcast_arrays(np.float64(s), np.float64(t), np.float64(p))
        return np.asarray(density.get_rho(st, s.copy(), t.copy(), p.copy()))

    def teos_rho(s, t, p):
        sa = gsw.SA_from_SP(s, p, -30.0, 30.0)
        return gsw.rho(sa, gsw.CT_from_pt(sa, t), p)

    t = np.array([2.0, 10.0, 20.0])
    for p in (0.0, 1000.0, 2000.0):
        d_veros = veros_rho(35.0, t + 2.0, p) - veros_rho(35.0, t - 2.0, p)
        d_teos = teos_rho(35.0, t + 2.0, p) - teos_rho(35.0, t - 2.0, p)
        np.testing.assert_allclose(d_veros[1:], d_teos[1:], rtol=0.10)  # 10 and 20 degC
        assert np.all(d_veros < 0) and np.all(d_teos < 0)
        s_veros = veros_rho(36.0, t, p) - veros_rho(34.0, t, p)
        s_teos = teos_rho(36.0, t, p) - teos_rho(34.0, t, p)
        np.testing.assert_allclose(s_veros, s_teos, rtol=0.10)
    c_veros = veros_rho(35.0, t, 2000.0) - veros_rho(35.0, t, 0.0)
    c_teos = teos_rho(35.0, t, 2000.0) - teos_rho(35.0, t, 0.0)
    np.testing.assert_allclose(c_veros, c_teos, rtol=0.10)
