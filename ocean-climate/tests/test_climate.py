"""Energy-conservation tests of the climlab energy-balance model set-up."""
import numpy as np
import pytest

from oceansim import climate as C


@pytest.fixture(scope="module")
def ref():
    return C.run_ebm(C.oht_profile, D=0.50)


def test_ocean_heat_transport_only_redistributes(ref):
    w = np.diff(np.sin(np.deg2rad(ref["lat_bounds"])))
    assert abs((ref["ocean_heating_wm2"] * w).sum() / w.sum()) < 1e-10
    assert ref["oht_pw"][0] == 0.0 and ref["oht_pw"][-1] == 0.0


def test_top_of_atmosphere_balance_at_equilibrium(ref):
    assert abs(ref["toa_imbalance"]) < 1e-3  # W/m2


def test_total_transport_equals_integrated_net_radiation(ref):
    """Atmosphere + ocean transport across a latitude = net radiation absorbed south of it."""
    area = 2 * np.pi * C.RADIUS**2 * np.diff(np.sin(np.deg2rad(ref["lat_bounds"])))
    implied = np.concatenate([[0.0], np.cumsum((ref["ASR"] - ref["OLR"]) * area)]) / C.PW
    total = ref["aht_pw"] + ref["oht_pw"]
    assert np.abs(total - implied).max() < 0.05
    assert 4.5 < np.abs(total).max() < 6.5  # observed peak is 5-6 PW


def test_oht_profile_matches_observed_magnitudes():
    lat = np.linspace(-90, 90, 721)
    h = C.oht_profile(lat)
    assert 1.6 < h.max() < 2.0 and 10 < lat[h.argmax()] < 25
    assert -1.3 < h.min() < -0.9
    assert abs(np.interp(0.0, lat, h) - 0.4) < 1e-12
    assert abs(h[0]) < 1e-12 and abs(h[-1]) < 1e-12


def test_removing_ocean_transport_cools_high_latitudes_and_warms_tropics(ref):
    no = C.run_ebm(None, D=0.50, ts_init=ref["Ts"])
    d = no["Ts"] - ref["Ts"]
    lat = ref["lat"]
    assert d[np.abs(lat) < 10].mean() > 1.0
    assert d[lat > 50].mean() < -2.0
    # Bjerknes compensation: the atmosphere carries more when the ocean carries nothing
    assert no["aht_pw"].max() > ref["aht_pw"].max()
