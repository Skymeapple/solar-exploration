"""Driver for QDYN (Luo, Ampuero, Galvez, van den Ende & Idini 2017), the quasi-dynamic rate-and-state
earthquake-cycle simulator, set up as a vertical fault column through a given crustal structure.

The crustal structure enters through four numbers:
  z_sed   thickness of velocity-strengthening sedimentary cover [km]   (CVM-S4: depth to Vs = 2.5 km/s)
  d_seis  base of the velocity-weakening (seismogenic) layer [km]       (catalog: D95)
  mu      shear modulus of the seismogenic layer [GPa]                  (CVM-S4: rho*Vs^2)
  vs      shear-wave speed [km/s]                                       (CVM-S4)
QDYN's elastic medium is a homogeneous half-space, so mu and vs are single values per run.
"""
import os, sys, glob, shutil, tempfile
import numpy as np, pandas as pd

EXT = os.environ.get("QUAKE_EXT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ext"))
sys.path.insert(0, os.path.join(EXT, "qdyn", "src"))
from pyqdyn import qdyn

YR = 365.25 * 86400.0
OX_COLS = ("t", "x", "y", "z", "v", "theta", "tau", "tau_dot", "slip", "sigma")

DEFAULT = dict(z_sed=0.0, d_seis=15.0, mu=32.0, vs=3.4, dc=0.008, a=0.015, amb_vw=-0.004, amb_vs=0.010,
               ramp=1.5, sig_max=50.0, sig_grad=15.0, sig0=2.0, vpl_mm_yr=1.0, depth=32.0, n=512,
               tmax_yr=20000.0, acc=1e-7)

def friction_profile(z_km, c):
    """a, b, sigma[Pa] with depth: strengthening cover, weakening seismogenic layer, strengthening root."""
    top0, top1 = c["z_sed"], c["z_sed"] + c["ramp"]          # cover -> weakening over `ramp` km
    bot0, bot1 = c["d_seis"], c["d_seis"] + 2 * c["ramp"]    # weakening -> root
    amb = np.interp(z_km, [0, top0, top1, bot0, bot1, 1e3],
                    [c["amb_vs"], c["amb_vs"], c["amb_vw"], c["amb_vw"], c["amb_vs"], c["amb_vs"]])
    a = np.full_like(z_km, c["a"])
    sigma = np.minimum(c["sig_max"], c["sig0"] + c["sig_grad"] * z_km) * 1e6
    return a, a - amb, sigma

def theory(c):
    """Closed-form length scales for the weakening layer (Rice 1993; Rubin & Ampuero 2005)."""
    mu, dc, sig = c["mu"] * 1e9, c["dc"], c["sig_max"] * 1e6
    a, b = c["a"], c["a"] - c["amb_vw"]
    lb = mu * dc / (b * sig)
    linf = lb / (np.pi * (1 - a / b) ** 2) if a / b > 0.3781 else 1.3774 * lb   # nucleation half-length
    w_vw = (c["d_seis"] - c["z_sed"] - c["ramp"]) * 1e3      # fully weakening width
    return dict(Lb=lb, Linf=linf, W_vw=w_vw, ruina=w_vw / linf)

def run(c_in, workdir=None, keep=False):
    """Run one fault column. Returns (events DataFrame, info dict)."""
    c = dict(DEFAULT); c.update(c_in)
    wd = workdir or tempfile.mkdtemp(prefix="qd_", dir=os.environ.get("QUAKE_TMP", tempfile.gettempdir()))
    os.makedirs(wd, exist_ok=True); cwd = os.getcwd(); os.chdir(wd)
    try:
        p = qdyn()
        vpl = c["vpl_mm_yr"] * 1e-3 / YR
        s = dict(MESHDIM=1, FINITE=3, N=c["n"], L=c["depth"] * 1e3, TMAX=c["tmax_yr"] * YR, V_PL=vpl,
                 MU=c["mu"] * 1e9, VS=c["vs"] * 1e3, SIGMA=c["sig_max"] * 1e6, ACC=c["acc"], DTTRY=100, SOLVER=1,
                 NTOUT_OT=20, NTOUT=10 ** 9, NXOUT=c["n"], OX_DYN=1, NXOUT_DYN=1, DYN_TH_ON=1e-2, DYN_TH_OFF=1e-3,
                 V_TH=1e-2, IC=c["n"] // 4, FRICTION_MODEL="RSF", MPI_PATH="/usr/bin/mpirun",
                 SET_DICT_RSF=dict(RNS_LAW=0, THETA_LAW=1, DC=c["dc"], V_SS=vpl, V_0=vpl, TH_0=0.99 * c["dc"] / vpl))
        p.settings(s); p.render_mesh()
        z = np.linspace(0, c["depth"], c["n"])               # same node convention as QDYN's Tse & Rice test
        a, b, sig = friction_profile(z, c)
        p.mesh_dict["A"][:] = a; p.mesh_dict["B"][:] = b; p.mesh_dict["SIGMA"][:] = sig
        p.write_input(); p.run(test=True)
        ev = events(c)
        vmax = pd.read_csv("output_vmax", header=None, skiprows=2, sep=r"\s+", usecols=[0], names=["t"])
        info = dict(c); info.update(theory(c)); info["t_end_yr"] = vmax.t.iloc[-1] / YR
        return ev, info
    finally:
        os.chdir(cwd)
        if not keep: shutil.rmtree(wd, ignore_errors=True)

def events(c):
    """Event catalog from QDYN's pre/post dynamic-event snapshots in the current directory."""
    rows = []
    n = len(glob.glob("output_dyn_post_*"))
    dz = None
    for i in range(1, n + 1):
        try:
            pre = pd.read_csv(f"output_dyn_pre_{i}", header=None, names=OX_COLS, sep=r"\s+", comment="#")
            post = pd.read_csv(f"output_dyn_post_{i}", header=None, names=OX_COLS, sep=r"\s+", comment="#")
        except FileNotFoundError:
            continue
        zz = (pre.x.values - pre.x.values.min()) / 1e3      # QDYN's x is centred; element 1 is the free surface
        slip = post.slip.values - pre.slip.values
        dtau = pre.tau.values - post.tau.values
        dz = np.gradient(zz) * 1e3
        rup = slip > max(0.05 * slip.max(), 1e-4)
        if not rup.any():
            continue
        w = dz[rup].sum()
        pot = (slip * dz)[rup].sum()                        # potency per unit strike length [m^2]
        m0 = c["mu"] * 1e9 * pot * w                        # assumes rupture length = rupture width
        rows.append(dict(t_yr=pre.t.iloc[0] / YR, hypo_km=zz[pre.v.values.argmax()], dur_s=post.t.iloc[0] - pre.t.iloc[0], width_km=w / 1e3,
                         top_km=zz[rup].min(), bot_km=zz[rup].max(), slip_mean=pot / w, slip_max=slip.max(),
                         potency=pot, stress_drop_mpa=(dtau * slip * dz)[rup].sum() / pot / 1e6,
                         mw=(np.log10(m0) - 9.05) / 1.5, surface=bool(zz[rup].min() < 0.2)))
    return pd.DataFrame(rows)

if __name__ == "__main__":
    import time; t0 = time.time()
    ev, info = run(dict(tmax_yr=float(sys.argv[1]) if len(sys.argv) > 1 else 8000))
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in info.items()})
    print(ev.round(3).to_string()); print(f"{time.time()-t0:.0f} s")
