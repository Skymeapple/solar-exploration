"""T4: power trace with a neck-down - coupled current flow and heating (GetDP)."""
from functools import lru_cache

import numpy as np

from pcbsim import electrothermal as et
from pcbsim.thermal import Grid3, Thermal, axis
from pcbsim.tools import write_csv

from .thermal import ALPHA_CU, CU, FR4_AX, H_AIR, K_CU, K_FR4_XY, RHO_CU, T_CU, sheet_conductance, stackup, trace_model

BOARD_X, BOARD_Y = 50e-3, 40e-3
W_TRACE = 3e-3


def g_board(n_layers):
    return sheet_conductance(stackup(n_layers, (False, False)))


def run(name, current, neck_w=None, neck_l=6e-3, tcu=T_CU, layers=4, alpha=ALPHA_CU, iters=12, w=W_TRACE, fine=1.0,
        two_temp=False):
    """Coupled plan-view model. two_temp=False: single-temperature sheet model (first version).
    two_temp=True: trace and board temperatures linked by the calibrated constriction resistance."""
    yc, xc = BOARD_Y / 2, BOARD_X / 2
    nw = neck_w or w
    n = lambda k: max(2, int(round(k * fine)))
    ys = axis([0, yc - w / 2, yc - nw / 2, yc + nw / 2, yc + w / 2, BOARD_Y] if neck_w else
              [0, yc - w / 2, yc + w / 2, BOARD_Y],
              [n(26), n(8), n(6), n(8), n(26)] if neck_w else [n(26), n(12), n(26)],
              [-1.12, 1.0, 1.0, 1.0, 1.12] if neck_w else [-1.12, 1.0, 1.12])
    if neck_w:
        xs = axis([0, xc - neck_l / 2 - 4e-3, xc - neck_l / 2, xc + neck_l / 2, xc + neck_l / 2 + 4e-3, BOARD_X],
                  [n(20), n(14), n(max(8, neck_l / 0.3e-3)), n(14), n(20)], [-1.1, -1.15, 1.0, 1.15, 1.1])
    else:
        xs = np.linspace(0, BOARD_X, n(60) + 1)

    def copper(x, y):
        neck = bool(neck_w) and abs(x - xc) < neck_l / 2
        if abs(y - yc) >= (nw / 2 if neck else w / 2):
            return 0
        return 3 if neck else 2

    gc = {}
    if two_temp:
        gc = dict(gc_wide=1 / (constriction(w, layers, tcu) * w), gc_neck=1 / (constriction(nw, layers, tcu) * nw))
    return et.solve(name, xs, ys, copper, ("left", yc - w / 2, yc + w / 2), ("right", yc - w / 2, yc + w / 2),
                    current, g_board(layers), tcu, H_AIR, RHO_CU, alpha, iters=iters, **gc)


def neck_3d(name, current, neck_w, neck_l=6e-3, tcu=T_CU, layers=4, alpha=ALPHA_CU, w=W_TRACE, fine=1.0):
    """Reference: full 3-D conduction through the stack (quarter model). The current density is
    taken uniform in each section of the trace; heating follows the local temperature."""
    lay = stackup(layers, (False, False))[:-1]
    tot = np.concatenate([[0], np.cumsum([tk for _, tk in lay])])
    hb = tot[-1]
    n = lambda k: max(2, int(round(k * fine)))
    zs = np.concatenate([axis(tot, [2 if m == "cu" else n(max(4, tk / 150e-6)) for m, tk in lay]), [hb + tcu / 2, hb + tcu]])
    xs = axis([0, neck_l / 2, neck_l / 2 + 4e-3, BOARD_X / 2], [n(10), n(14), n(14)], [1.0, 1.15, 1.12])
    if neck_w < w:
        ys = axis([0, neck_w / 2, w / 2, BOARD_Y / 2], [n(4), n(8), n(24)], [1.0, 1.0, 1.12])
    else:
        ys = axis([0, w / 2, BOARD_Y / 2], [n(10), n(24)], [1.0, 1.12])
    in_cu = lambda x, y: y < (neck_w / 2 if x < neck_l / 2 else w / 2)

    def reg(x, y, z):
        if z > hb:
            return (5 if x < neck_l / 2 else 4) if in_cu(x, y) else 0
        return 1 if lay[int(np.searchsorted(tot[1:], z))][0] == "cu" else 2

    g = Grid3(xs, ys, zs, reg)
    g.face_z(10, 0.0)
    g.face_z(11, hb, lambda x, y: not in_cu(x, y))
    g.face_z(12, hb + tcu, in_cu)
    q = lambda wd: current ** 2 * RHO_CU / (wd * tcu) ** 2
    mats = {1: CU, 2: FR4_AX, 4: dict(kx=K_CU, ky=K_CU, q=q(w), qT=q(w) * alpha),
            5: dict(kx=K_CU, ky=K_CU, q=q(neck_w), qT=q(neck_w) * alpha)}
    m = Thermal(name, g, mats, conv={10: H_AIR, 11: H_AIR, 12: H_AIR}).solve()
    return dict(peak=float(m.T.max()), p_el=4 * m.q_gen, q_loss=4 * m.q_conv, nodes=len(m.T))


@lru_cache(maxsize=None)
def constriction(w, layers, tcu=T_CU):
    """Thermal resistance per unit length [K m/W] between a trace and the mid-plane temperature the
    sheet model computes: the through-thickness path the sheet model leaves out. Calibrated
    at low current from the cross-section model (T3) of a long trace of the same width."""
    cur = 1.0
    _, full = trace_model("t4_cal_x", w, cur, t=tcu, feedback=False, board_w=BOARD_Y, planes=layers == 4)
    sheet = run("t4_cal_s", cur, tcu=tcu, layers=layers, alpha=0.0, w=w)["peak"]
    return (full - sheet) / (cur ** 2 * RHO_CU / (w * tcu))


def t4_electrothermal(chk):
    """Principles: R = rho L / A; all electrical power leaves as heat; resistance and temperature
    feed back on each other; a constriction concentrates both current density and heating."""
    r0 = RHO_CU * BOARD_X / (W_TRACE * T_CU)
    cold = run("t4_cold", 0.01, two_temp=True)
    chk.close("T4", "uniform trace, cold: V/I vs rho L/(w t)", cold["v_in"] / 0.01, r0, 1e-6)
    hot = run("t4_uniform", 8.0, two_temp=True)
    chk.close("T4", "energy balance: Joule power / convected power", hot["p_el"], hot["q_loss"], 1e-4)
    chk.close("T4", "Joule power vs V*I at the terminals", hot["p_el"], hot["v_in"] * 8.0, 1e-4)
    chk.above("T4", "hot resistance exceeds cold resistance (ratio)", hot["v_in"] / 8.0 / r0, 1.01)
    # three models of the same uniform trace: cross-section (T3), 3-D, plan-view
    _, xsec = trace_model("t4_xm_x", W_TRACE, 6.0, board_w=BOARD_Y, planes=True)
    ref_u = neck_3d("t4_3d_uniform", 6.0, W_TRACE)
    chk.close("T4", "uniform trace: 3-D model vs cross-section model", ref_u["peak"], xsec, 0.02)
    chk.close("T4", "3-D model energy balance", ref_u["p_el"], ref_u["q_loss"], 1e-6)
    v1_u = run("t4_v1_uniform", 6.0)["peak"]
    chk.below("T4", "model v1 (one temperature) under-predicts the uniform trace (ratio to 3-D)", v1_u / ref_u["peak"], 0.9,
              "missing through-thickness path")
    chk.close("T4", "model v2 (two temperatures), uniform trace vs 3-D", run("t4_v2_uniform", 6.0, two_temp=True)["peak"],
              ref_u["peak"], 0.02)
    # numerical quality of the coupled solve and of the 3-D reference
    a, b = run("t4_it6", 8.0, neck_w=0.5e-3, iters=6, two_temp=True), run("t4_it12", 8.0, neck_w=0.5e-3, iters=12, two_temp=True)
    chk.below("T4", "Picard iteration: change in peak rise from 6 to 12 iterations", abs(a["peak"] / b["peak"] - 1), 1e-4)
    c = run("t4_fine", 8.0, neck_w=0.5e-3, fine=2.0, two_temp=True)
    chk.below("T4", "plan-view mesh: change in peak rise when halving cell size", abs(c["peak"] / b["peak"] - 1), 0.02)
    r3c, r3f = neck_3d("t4_3d_coarse", 8.0, 0.5e-3), neck_3d("t4_3d_fine", 8.0, 0.5e-3, fine=1.5)
    chk.below("T4", "3-D mesh: change in neck peak rise, 35k -> 110k nodes", abs(r3c["peak"] / r3f["peak"] - 1), 0.02)
    cases = [("A uniform 3 mm trace", dict()),
             ("B neck 0.5 x 6 mm", dict(neck_w=0.5e-3)),
             ("C neck 0.5 x 2 mm", dict(neck_w=0.5e-3, neck_l=2e-3)),
             ("D neck 1.0 x 6 mm", dict(neck_w=1.0e-3)),
             ("E neck 0.5 x 6 mm, 70 um copper", dict(neck_w=0.5e-3, tcu=2 * T_CU)),
             ("F as B on a 2-layer board", dict(neck_w=0.5e-3, layers=2)),
             ("G as F without resistivity feedback", dict(neck_w=0.5e-3, layers=2, alpha=0.0))]
    rows, fields = [], {}
    for name, kw in cases:
        v1 = run("t4_v1_" + name[0], 8.0, **kw)
        v2 = run("t4_v2_" + name[0], 8.0, two_temp=True, **kw)
        k3 = dict(kw)
        ref = neck_3d("t4_3d_" + name[0], 8.0, k3.pop("neck_w", W_TRACE), **k3)
        nw, tc = kw.get("neck_w", W_TRACE), kw.get("tcu", T_CU)
        rows.append((name, 8.0 / (nw * tc) / 1e6, v1["peak"], v2["peak"], ref["peak"], v2["peak"] / ref["peak"] - 1,
                     v2["v_in"] * 1e3, v2["p_el"], abs(v2["p_el"] / v2["q_loss"] - 1)))
        fields[name[0]] = v2
    v1r = {r[0][0]: r[2] for r in rows}
    rise = {r[0][0]: r[3] for r in rows}
    ref = {r[0][0]: r[4] for r in rows}
    chk.below("T4", "model v1 at the neck: ratio to 3-D (case B) - rejected", v1r["B"] / ref["B"], 0.6, "documented failure")
    chk.below("T4", "model v2 vs 3-D, all seven cases (max rel dev)", max(abs(r[5]) for r in rows), 0.12)
    chk.above("T4", "neck raises the peak (B/A)", rise["B"] / rise["A"], 1.5)
    chk.below("T4", "short neck runs cooler than long neck (C/B)", rise["C"] / rise["B"], 0.8)
    chk.above("T4", "planes matter: 2-layer / 4-layer peak (F/B)", rise["F"] / rise["B"], 2.0)
    chk.above("T4", "feedback amplifies the rise (F/G)", rise["F"] / rise["G"], 1.1)
    write_csv("th_electrothermal.csv", ["case", "neck_current_density_A_per_mm2", "peak_rise_v1_one_temp_K",
                                       "peak_rise_v2_two_temp_K", "peak_rise_3D_K", "v2_vs_3D", "voltage_drop_mV",
                                       "power_W", "energy_balance_err"], rows)
    return rows, fields
