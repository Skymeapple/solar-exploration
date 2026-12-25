#!/usr/bin/env python3
"""Scale the simulated core result to the Earth.

The simulations give  dT_lateral ~= C * F_conv / (rho c_p U)  with C = O(1-10)
(the exact statement is F_conv = rho c_p <u_r T'>; C absorbs the imperfect
correlation of radial flow and temperature anomaly).  Here we evaluate that
relation, and an independent thermal-wind estimate, with Earth values.

usage: earth_scaling.py [C_low C_high]
"""
import sys

C_lo, C_hi = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (3.0, 10.0)

# --- outer core (order-of-magnitude literature values) ---
rho, cp = 1.0e4, 850.0            # kg/m^3, J/kg/K
U = 4.0e-4                        # m/s  (~13 km/yr, from geomagnetic secular variation)
A_cmb = 1.52e14                   # m^2
d_core = 2.26e6                   # m, outer-core shell thickness
Omega, alpha, g = 7.29e-5, 1.2e-5, 10.7
# --- mantle ---
dT_mantle_lateral = 500.0         # K, order of lateral anomalies above the CMB
D_mantle, v_plate = 2.89e6, 0.04  # m, m/yr
yr = 3.156e7

print("Core-side lateral temperature variations at the CMB")
for Q_TW in (5.0, 15.0):
    q = Q_TW * 1e12 / A_cmb
    base = q / (rho * cp * U)
    print(f"  Q_cmb = {Q_TW:4.0f} TW -> q = {q*1e3:5.1f} mW/m^2 ; q/(rho cp U) = {base:.1e} K ; "
          f"dT = C x that = {C_lo*base:.0e} .. {C_hi*base:.0e} K")
tw = 2 * Omega * U / (alpha * g)
print(f"  thermal-wind estimate 2 Omega U / (alpha g) = {tw:.1e} K")
print(f"  ratio to mantle-side lateral anomalies (~{dT_mantle_lateral:.0f} K): {tw/dT_mantle_lateral:.0e}")
t_core = d_core / U / yr
t_mantle = D_mantle / v_plate
print(f"Overturn times: core {t_core:.0f} yr, mantle {t_mantle:.1e} yr, ratio {t_mantle/t_core:.0e}")
