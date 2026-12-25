"""E1-E3: transmission-line cross-sections with the Gmsh/GetDP field solver."""
import numpy as np

from pcbsim.formulas import microstrip_hj, stripline_z0_exact
from pcbsim.tools import write_csv
from pcbsim.xsection import CrossSection

ER = 4.3          # FR-4 at ~1 GHz
H_PREPREG = 0.2e-3
T_CU = 35e-6


def e1_stripline(chk):
    """Principle: TEM line impedance is set by the 2-D electrostatic field. Exact reference."""
    b, rows, errs = 1.0e-3, [], []
    w = 0.5e-3
    zex = stripline_z0_exact(w, b, ER)
    for i, f in enumerate((4, 8, 16, 32)):          # mesh refinement study
        xs = CrossSection(f"e1_conv{i}", [(b / 2, ER), (b / 2, ER)], [(0, b / 2, w, 0)], width=12 * b,
                          top_ground=True, lc_fine=w / f, lc_edge=w / (10 * f * f), lc_far=b / (1.5 * f))
        z, _ = xs.single()
        errs.append(abs(z / zex - 1))
        rows.append(("convergence", w / b, xs.nodes, z, zex, z / zex - 1))
    chk.below("E1", "stripline Z0 error, finest mesh", errs[-1], 5e-4, "vs Cohn exact")
    chk.below("E1", "stripline mesh convergence (err ratio fine/coarse)", errs[-1] / errs[0], 0.1)
    worst = 0
    for i, wb in enumerate((0.1, 0.25, 1.0, 2.0)):
        w = wb * b
        xs = CrossSection(f"e1_w{i}", [(b / 2, ER), (b / 2, ER)], [(0, b / 2, w, 0)], width=w + 12 * b,
                          top_ground=True, lc_fine=min(w, b) / 20)
        z, _ = xs.single()
        zex = stripline_z0_exact(w, b, ER)
        worst = max(worst, abs(z / zex - 1))
        rows.append(("sweep", wb, xs.nodes, z, zex, z / zex - 1))
    chk.below("E1", "stripline Z0 error over w/b = 0.1..2", worst, 2e-3, "vs Cohn exact")
    write_csv("em_stripline.csv", ["case", "w_over_b", "nodes", "Z0_fem_ohm", "Z0_exact_ohm", "rel_err"], rows)
    return rows


def microstrip(name, w, h=H_PREPREG, t=0.0, er=ER, **kw):
    air = 20 * h + 5 * w
    return CrossSection(name, [(h, er), (air, 1.0)], [(0, h, w, t)], width=2 * air, lc_fine=min(w, h) / 20, **kw)


def e2_microstrip(chk):
    """Principle: inhomogeneous dielectric gives a quasi-TEM mode with 1 < eps_eff < eps_r."""
    rows, wz, we = [], 0, 0
    for i, u in enumerate((0.5, 1.0, 1.85, 3.0, 5.0)):
        w = u * H_PREPREG
        z, ee = microstrip(f"e2_u{i}", w).single()
        zh, eh = microstrip_hj(w, H_PREPREG, ER)
        zt, et = microstrip(f"e2_t{i}", w, t=T_CU).single()
        wz, we = max(wz, abs(z / zh - 1)), max(we, abs(ee / eh - 1))
        rows.append((u, z, zh, z / zh - 1, ee, eh, zt, et))
    chk.below("E2", "microstrip Z0, FEM vs Hammerstad-Jensen (w/h 0.5..5)", wz, 0.01)
    chk.below("E2", "microstrip eps_eff, FEM vs Hammerstad-Jensen", we, 0.01)
    write_csv("em_microstrip.csv", ["w_over_h", "Z0_fem", "Z0_HJ", "rel_err", "eeff_fem", "eeff_HJ",
                                    "Z0_fem_35um", "eeff_fem_35um"], rows)
    return rows


def coupled(name, kind, w, s, h=H_PREPREG, t=T_CU):
    """Two parallel traces, edge-to-edge spacing s. kind: 'microstrip' or 'stripline'."""
    x = (w + s) / 2
    if kind == "microstrip":
        air = 20 * h + 5 * (2 * w + s)
        return CrossSection(name, [(h, ER), (air, 1.0)], [(-x, h, w, t), (x, h, w, t)], width=2 * air,
                            lc_fine=min(w, h, s) / 16)
    b = 2 * h + t
    return CrossSection(name, [(h, ER), (h + t, ER)], [(-x, h, w, t), (x, h, w, t)],
                        width=2 * w + s + 16 * b, top_ground=True, lc_fine=min(w, h, s) / 16)


def coupling_coeffs(L, C):
    """Weak-coupling crosstalk coefficients from the per-unit-length matrices.

    kb: saturated near-end ratio.  kf_per_s: far-end ratio = kf_per_s * length / rise time.
    """
    kl, kc = L[0, 1] / L[0, 0], -C[0, 1] / C[0, 0]
    td = np.sqrt(L[0, 0] * C[0, 0])
    return (kl + kc) / 4, (kc - kl) / 2 * td, kl, kc


def e3_crosstalk_fields(chk):
    """Principle: in a homogeneous dielectric L and C coupling are equal (far-end crosstalk
    cancels); over an inhomogeneous one (microstrip) inductive coupling exceeds capacitive."""
    w_ms, w_sl = 0.36e-3, 0.13e-3     # ~50 ohm on each layer type
    rows, data = [], {}
    for kind, w in (("microstrip", w_ms), ("stripline", w_sl)):
        for i, sw in enumerate((1.0, 2.0, 3.0, 5.0)):
            xs = coupled(f"e3_{kind}{i}", kind, w, sw * w)
            L, C = xs.rlgc()
            kb, kf, kl, kc = coupling_coeffs(L, C)
            z0 = np.sqrt(L[0, 0] / C[0, 0])
            ze = np.sqrt((L[0, 0] + L[0, 1]) / (C[0, 0] + C[0, 1]))
            zo = np.sqrt((L[0, 0] - L[0, 1]) / (C[0, 0] - C[0, 1]))
            rows.append((kind, sw, z0, ze, zo, 2 * zo, kl, kc, kb, kf * 1e12 * 1e-3))
            data[(kind, sw)] = (L, C)
    sl = [r for r in rows if r[0] == "stripline"]
    ms = [r for r in rows if r[0] == "microstrip"]
    chk.below("E3", "stripline |KL-KC|/KL (homogeneous: must cancel)", max(abs(r[6] - r[7]) / r[6] for r in sl), 0.02)
    chk.above("E3", "microstrip (KL-KC)/KL (inductive dominates)", min((r[6] - r[7]) / r[6] for r in ms), 0.2)
    chk.below("E3", "NEXT falls monotonically with spacing", max(b[8] / a[8] for a, b in zip(ms, ms[1:])), 0.8)
    write_csv("em_crosstalk_matrix.csv", ["kind", "s_over_w", "Z0", "Z_even", "Z_odd", "Z_diff", "KL", "KC",
                                         "K_next", "K_fext_ps_per_mm"], rows)
    return rows, data
