"""Unit tests of the analysis code on synthetic fields with known answers."""
import numpy as np

from oceansim import diagnostics as D


class SynGrid:
    def __init__(self, nx=30, ny=42, nz=15, y0=-40.0, d=2.0):
        self.xt = d * (np.arange(nx) - 0.5)
        self.xu = self.xt + d / 2
        self.yt = y0 + d * (np.arange(ny) - 0.5)
        self.yu = self.yt + d / 2
        self.dz = np.linspace(280.0, 20.0, nz)
        self.dz *= D.DEPTH / self.dz.sum()
        self.zw = -D.DEPTH + np.cumsum(self.dz)
        self.zt = self.zw - self.dz / 2
        self.dlon = self.dlat = np.deg2rad(d)
        self.dy = D.RADIUS * self.dlat
        self.dx_t = D.RADIUS * np.cos(np.deg2rad(self.yt)) * self.dlon
        self.dx_u = D.RADIUS * np.cos(np.deg2rad(self.yu)) * self.dlon
        self.area_t = self.dx_t * self.dy


def test_overturning_of_two_layer_flow():
    g = SynGrid()
    v = np.zeros((15, 42, 30))
    v[-1] = 0.1  # northward in the top cell ...
    v[0] = -0.1 * g.dz[-1] / g.dz[0]  # ... returned in the bottom cell
    psi = D.overturning_from_v(v, g)
    expected = 0.1 * g.dz[-1] * g.dx_u * 30 / D.SV
    np.testing.assert_allclose(psi[-1], 0.0, atol=1e-9)  # no flow through the surface
    np.testing.assert_allclose(psi[5], expected, rtol=1e-12)  # positive = clockwise
    np.testing.assert_allclose(D.ekman_transport_model(v, g), expected, rtol=1e-12)


def test_acc_transport_uniform_flow():
    g = SynGrid()
    u = np.full((15, 42, 30), 0.05)
    n_rows = (g.yt < -20).sum()
    np.testing.assert_allclose(D.acc_transport(u, g), 0.05 * D.DEPTH * n_rows * g.dy / D.SV, rtol=1e-12)


def test_implied_heat_transport_vanishes_at_closed_boundary():
    g = SynGrid()
    q = np.cos(np.deg2rad(g.yt * 3))[:, None] * np.ones((42, 30)) * 1e-6
    w = g.area_t[:, None] * np.ones((42, 30))
    q = q - (q * w).sum() / w.sum()  # zero net heating
    oht = D.heat_transport_implied(q, g)
    assert abs(oht[-1]) < 1e-9 * np.abs(oht).max()
    # 1 W/m2 over the first row only: transport just north of it equals row area
    q1 = np.zeros((42, 30))
    q1[0] = 1.0 / (D.RHO0 * D.CP)
    np.testing.assert_allclose(D.heat_transport_implied(q1, g)[0], 30 * g.area_t[0] / D.PW, rtol=1e-12)


def test_advective_heat_transport_of_overturning_cell():
    g = SynGrid()
    v = np.zeros((15, 42, 30))
    v[-1] = 0.1
    v[0] = -0.1 * g.dz[-1] / g.dz[0]
    temp = np.zeros((15, 42, 30))
    temp[-1], temp[0] = 20.0, 2.0
    oht = D.heat_transport_advective(v, temp, g)
    expected = D.RHO0 * D.CP * 0.1 * g.dz[-1] * g.dx_u * 30 * 18.0 / D.PW  # psi * dT
    np.testing.assert_allclose(oht, expected, rtol=1e-12)


def test_sverdrup_streamfunction_analytic():
    """tau_x = tau0 * sin(lat)/cos(lat)... choose tau_x cos(lat) = a*lat so curl is constant."""
    g = SynGrid(y0=10.0, ny=16)
    lat = np.deg2rad(g.yt)
    a = 0.05
    taux = (a * lat / np.cos(lat))[:, None] * np.ones((16, 30))
    mask = np.ones((16, 30), bool)
    psi = D.sverdrup_streamfunction(taux, g, mask)
    # V = curl/(rho0 beta) with curl = -a/(R cos lat); psi(x) = -V * (distance to eastern wall)
    v = -a / (D.RADIUS * np.cos(lat)) / (D.RHO0 * D.beta(g.yt))
    dist = g.dx_t[:, None] * (29 - np.arange(30))[None, :]
    np.testing.assert_allclose(psi[2:-2], (-v[:, None] * dist / D.SV)[2:-2], rtol=1e-3)
    assert np.all(psi[2:-2, :-1] > 0)  # negative curl -> anticyclonic (subtropical) gyre


def test_thermal_wind_recovers_geostrophic_shear():
    g = SynGrid()
    x = np.deg2rad(g.xt)[None, None, :] * D.RADIUS * np.cos(np.deg2rad(g.yt))[None, :, None]
    z = g.zt[:, None, None]
    rho = 1e-7 * x * np.exp(z / 500.0)  # density increasing eastward, surface intensified
    # thermal wind: dv/dz = -(g / (rho0 f)) d rho/dx  ->  v = -(g/(rho0 f)) 1e-7 * 500 exp(z/500)
    f = D.coriolis(g.yu)[None, :, None]
    f = np.where(f == 0, np.nan, f)  # equator: excluded by the check's latitude range
    v = -(D.GRAV / (D.RHO0 * f)) * 1e-7 * 500.0 * np.exp(z / 500.0) * np.ones((1, 1, 30))
    a, b = D.thermal_wind_check(v, rho, g)
    slope = np.polyfit(b, a, 1)[0]
    assert abs(slope - 1.0) < 0.03
    assert np.corrcoef(a, b)[0, 1] > 0.99


def test_coriolis_and_beta():
    np.testing.assert_allclose(D.coriolis(30.0), 7.292e-5, rtol=1e-3)
    np.testing.assert_allclose(D.beta(0.0), 2.29e-11, rtol=1e-2)
    assert D.coriolis(-45.0) == -D.coriolis(45.0)
