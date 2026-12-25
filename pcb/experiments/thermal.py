"""T1-T3, T5, T6: heat conduction in the board stack (GetDP), with exact references."""
import numpy as np

from pcbsim.formulas import ipc2221_current, ipc2221_rise, plate_disc_source, slab_heating_transient
from pcbsim.thermal import Grid, Thermal, axis
from pcbsim.tools import write_csv

K_CU, K_FR4_Z, K_FR4_XY = 385.0, 0.3, 0.8        # W/m/K (FR-4 is anisotropic: glass weave in-plane)
RC_CU, RC_FR4 = 8960 * 385.0, 1850 * 1100.0      # J/m^3/K
T_CU = 35e-6
RHO_CU, ALPHA_CU = 1.72e-8 * (1 + 0.00393 * 5), 0.00385   # copper at 25 C ambient
H_AIR = 10.0                                     # W/m^2/K, natural convection plus radiation

CU = dict(kx=K_CU, ky=K_CU, rhoc=RC_CU)
FR4_AX = dict(kx=K_FR4_XY, ky=K_FR4_Z, rhoc=RC_FR4)   # (in-plane, through-thickness)


def stackup(n_layers, outer_cu=(True, True)):
    """(thickness, material) from the bottom up for a 1.6 mm board. Inner layers are solid planes."""
    pp, core = 0.2e-3, None
    if n_layers == 2:
        seq = [("fr4", 1.6e-3 - 2 * T_CU)]
    elif n_layers == 4:
        seq = [("fr4", pp), ("cu", T_CU), ("fr4", 1.6e-3 - 2 * pp - 4 * T_CU), ("cu", T_CU), ("fr4", pp)]
    else:
        c = (1.6e-3 - 3 * pp - 6 * T_CU) / 2
        seq = [("fr4", pp), ("cu", T_CU), ("fr4", c), ("cu", T_CU), ("fr4", pp), ("cu", T_CU),
               ("fr4", c), ("cu", T_CU), ("fr4", pp)]
    return [("cu" if outer_cu[0] else "fr4", T_CU)] + seq + [("cu" if outer_cu[1] else "fr4", T_CU)]


def t1_stack(chk):
    """Principle: layers in series add as t/k; a film coefficient adds 1/h."""
    lay = stackup(4)
    ys = axis(np.concatenate([[0], np.cumsum([t for _, t in lay])]), [2 if m == "cu" else 8 for m, _ in lay])
    edges = np.cumsum([t for _, t in lay])
    g = Grid(np.linspace(0, 1e-3, 3), ys, lambda x, y: 1 if lay[int(np.searchsorted(edges, y))][0] == "cu" else 2)
    g.boundary(10, "bottom")
    g.boundary(11, "top")
    q = 2000.0
    m = Thermal("t1_stack", g, {1: CU, 2: FR4_AX}, conv={10: 50.0}, flux={11: q}).solve()
    exact = q * (1 / 50.0 + sum(t / (K_CU if mat == "cu" else K_FR4_Z) for mat, t in lay))
    chk.close("T1", "series stack with film coefficient vs sum(t/k)+1/h", m.at(0, ys[-1]), exact, 1e-5)
    chk.close("T1", "energy balance: convected / applied", m.q_conv, q * 1e-3, 1e-6)
    return m.at(0, ys[-1]), exact


def disc_model(name, lay, a, R, Q, h=H_AIR, via_kz=None, bottom_h=None, transient=None, probes=()):
    """Axisymmetric board of radius R, uniform heat flux over r<a on the top face.
    lay: [(material, thickness)] bottom-up with 'cu', 'fr4' or 'pad' (copper for r<a_pad only).
    via_kz: effective through-thickness conductivity of the FR-4 under the source (thermal vias)."""
    tot = np.concatenate([[0], np.cumsum([t for _, t in lay])])
    ys = axis(tot, [2 if m != "fr4" else max(4, int(t / 60e-6)) for m, t in lay])
    xs = axis([0, a, 3 * a, R], [16, 24, 40], [-1.15, 1.08, 1.06])
    mats = {1: CU, 2: FR4_AX}
    if via_kz:
        mats[3] = dict(kx=K_FR4_XY, ky=via_kz, rhoc=RC_FR4)

    def reg(x, y):
        m = lay[int(np.searchsorted(tot[1:], y))][0]
        if m == "cu":
            return 1
        if m.startswith("pad"):
            return 1 if x < float(m[3:] or a) else 2
        return 3 if (via_kz and x < a) else 2

    g = Grid(xs, ys, reg)
    g.boundary(10, "bottom")
    g.boundary(11, "top", lo=a)
    g.boundary(12, "top", hi=a)
    conv = {10: bottom_h if bottom_h is not None else h, 11: h, 12: h}
    return Thermal(name, g, mats, conv=conv, flux={12: Q / (np.pi * a ** 2)}, axisym=True,
                   transient=transient, probes=probes), tot[-1]


def sheet_conductance(lay):
    return sum(t * (K_CU if m == "cu" else K_FR4_XY) for m, t in lay)


def t2_spreading(chk):
    """Principle: lateral spreading is governed by sheet conductance sum(k t) and the fin length
    sqrt(G / (h_top + h_bottom)); copper planes dominate G."""
    a, R, Q = 5e-3, 50e-3, 2.0
    # (a) code verification: a homogeneous 1 mm copper disc is a thin plate to within Bi ~ 1e-5
    m, top = disc_model("t2_cu_plate", [("cu", 1e-3)], a, R, Q)
    m.solve()
    G = K_CU * 1e-3
    ref0, refR = float(plate_disc_source(0.0, Q, a, R, G, 2 * H_AIR)), float(plate_disc_source(R, Q, a, R, G, 2 * H_AIR))
    chk.close("T2", "copper plate centre rise, FEM vs Bessel solution", m.at(0, 0.5e-3), ref0, 0.003)
    chk.close("T2", "copper plate rim rise, FEM vs Bessel solution", m.at(R, 0.5e-3), refR, 0.003)
    chk.close("T2", "energy balance: convected / applied", m.q_conv, Q, 1e-4)
    # (b) the experiment: real stackups
    rows, prof = [], {}
    for name, lay in (("2-layer, no planes", stackup(2, (False, False))),
                      ("4-layer, 2 planes", stackup(4, (False, False))),
                      ("6-layer, 4 planes", stackup(6, (False, False)))):
        m, top = disc_model("t2_" + name[:7].replace(" ", ""), lay, a, R, Q)
        m.solve()
        G = sheet_conductance(lay)
        r, T = m.profile_y(0.0)                       # bottom face
        peak, far = m.at(0, top), m.at(3 * a, top)
        far_ref = float(plate_disc_source(3 * a, Q, a, R, G, 2 * H_AIR))
        rows.append((name, G * 1e3, np.sqrt(G / (2 * H_AIR)) * 1e3, peak, float(plate_disc_source(0, Q, a, R, G, 2 * H_AIR)),
                     far, far_ref, m.at(R, top)))
        prof[name] = (r, m.profile_y(top)[1], plate_disc_source(r, Q, a, R, G, 2 * H_AIR))
    chk.below("T2", "plate theory at r = 3a, worst stackup (rel err)", max(abs(r[5] / r[6] - 1) for r in rows), 0.05)
    chk.above("T2", "two planes cut the peak rise by (factor)", rows[0][3] / rows[1][3], 3.0)
    chk.below("T2", "four planes vs two: further gain is smaller (factor)", rows[1][3] / rows[2][3], 1.6)
    write_csv("th_spreading.csv", ["stackup", "G_mW_per_K", "fin_length_mm", "peak_rise_FEM_K", "peak_rise_plate_K",
                                  "rise_r15mm_FEM_K", "rise_r15mm_plate_K", "rim_rise_FEM_K"], rows)
    write_csv("th_spreading_profiles.csv", ["r_mm"] + [f"{n} {k}" for n in prof for k in ("FEM", "plate")],
              [[float(prof["2-layer, no planes"][0][i] * 1e3)] + [float(prof[n][j][i]) for n in prof for j in (1, 2)]
               for i in range(len(prof["2-layer, no planes"][0]))])
    return rows, prof


def trace_model(name, w, current, t=T_CU, feedback=True, h=H_AIR, board_w=100e-3, planes=False):
    """Cross-section of a long trace on the top of a 1.6 mm board (per metre of length).
    Half model: symmetry at x = 0."""
    lay = stackup(4 if planes else 2, (False, False))[:-1]       # top copper layer replaced by the trace
    tot = np.concatenate([[0], np.cumsum([tk for _, tk in lay])])
    hb = tot[-1]
    ys = np.concatenate([axis(tot, [2 if m == "cu" else max(6, int(tk / 80e-6)) for m, tk in lay], None), [hb + t / 2, hb + t]])
    xs = axis([0, w / 2, 2 * w, board_w / 2], [8, 14, 40], [1.0, 1.15, 1.08])
    qv = current ** 2 * RHO_CU / (w * t) ** 2
    mats = {1: CU, 2: FR4_AX, 4: dict(kx=K_CU, ky=K_CU, q=qv, qT=qv * ALPHA_CU if feedback else 0.0)}

    def reg(x, y):
        if y > hb:
            return 4 if x < w / 2 else 0
        return 1 if lay[int(np.searchsorted(tot[1:], y))][0] == "cu" else 2

    g = Grid(xs, ys, reg)
    g.boundary(10, "bottom")
    g.boundary(11, "y", lo=w / 2, at=hb)
    g.boundary(12, "top", hi=w / 2)
    g.boundary(13, "x", lo=hb, at=w / 2)
    m = Thermal(name, g, mats, conv={10: h, 11: h, 12: h, 13: h}).solve()
    return m, m.at(0, hb + t)


def t3_trace(chk):
    """Principles: Joule heat I^2 rho / A; copper's resistance rises 0.39 %/K, so the rise is
    amplified to dT0 / (1 - alpha dT0); measured data (IPC-2221 charts) as an external anchor."""
    w, cur = 1.0e-3, 4.0
    m0, d0 = trace_model("t3_nofb", w, cur, feedback=False)
    m1, d1 = trace_model("t3_fb", w, cur, feedback=True)
    chk.close("T3", "rise with resistivity feedback vs dT0/(1-alpha dT0)", d1, d0 / (1 - ALPHA_CU * d0), 0.002)
    chk.close("T3", "energy balance: convected / generated (per half metre)", m1.q_conv, m1.q_gen, 1e-4)
    chk.close("T3", "generated power vs I^2 rho/A (1+alpha dT)", 2 * m1.q_gen, cur ** 2 * RHO_CU / (w * T_CU) * (1 + ALPHA_CU * d1), 0.002)
    rows = []
    for wi in (0.25e-3, 0.5e-3, 1e-3, 2e-3, 5e-3):
        for dT in (10.0, 30.0):
            i_ipc = ipc2221_current(dT, wi * T_CU)
            _, bare = trace_model("t3_sweep", wi, i_ipc)
            _, pl = trace_model("t3_sweep_p", wi, i_ipc, planes=True)
            _, lo = trace_model("t3_sweep_h", wi, i_ipc, h=7.0)
            rows.append((wi * 1e3, dT, i_ipc, bare, lo, pl, bare / dT, pl / dT))
    ratios = [r[6] for r in rows]
    chk.above("T3", "FEM / IPC-2221 rise at the chart current, min over widths", min(ratios), 0.5, "bare 1.6 mm board, h=10")
    chk.below("T3", "FEM / IPC-2221 rise at the chart current, max over widths", max(ratios), 2.0)
    chk.close("T3", "FEM / IPC-2221 rise, geometric mean over widths", float(np.exp(np.mean(np.log(ratios)))), 1.0, 0.25)
    chk.below("T3", "planes under the trace reduce the rise (max ratio to bare board)", max(r[5] / r[3] for r in rows), 0.6)
    write_csv("th_trace_ipc.csv", ["width_mm", "IPC2221_rise_K", "IPC2221_current_A", "FEM_rise_bare_K",
                                  "FEM_rise_bare_h7_K", "FEM_rise_with_planes_K", "FEM_over_IPC_bare", "FEM_over_IPC_planes"], rows)
    return rows


def via_cell(name, pitch, pad=True, drill=0.3e-3, plating=25e-6, board=1.6e-3):
    """One plated via in its share of board (axisymmetric cell of equal area).
    pad=False: both faces held isothermal (ideal). pad=True: heat enters a 35 um copper pad by
    uniform flux and leaves through a 35 um copper layer held at ambient on its outer face."""
    ri, ro, b = drill / 2 - plating, drill / 2, pitch / np.sqrt(np.pi)
    xs = axis([ri, ro, b], [4, 30], [1.0, 1.08])
    if pad:
        ys = axis([0, T_CU, board - T_CU, board], [3, 60, 3])
        reg = lambda x, y: 1 if (x < ro or y < T_CU or y > board - T_CU) else 2
    else:
        ys = axis([0, board], [40])
        reg = lambda x, y: 1 if x < ro else 2
    g = Grid(xs, ys, reg)
    g.boundary(10, "bottom")
    g.boundary(11, "top")
    if pad:
        q = 1.0 / (np.pi * (b ** 2 - ri ** 2))
        m = Thermal(name, g, {1: CU, 2: FR4_AX}, fix={10: 0.0}, flux={11: q}, axisym=True).solve()
        x, T = m.profile_y(board)
        return float(np.trapezoid(T * x, x) / np.trapezoid(x, x))        # mean pad rise per watt
    m = Thermal(name, g, {1: CU, 2: FR4_AX}, fix={10: 0.0, 11: 1.0}, axisym=True).solve()
    return 1.0 / (-m.q_y / board)


def via_parallel(pitch, drill=0.3e-3, plating=25e-6, board=1.6e-3):
    ri, ro = drill / 2 - plating, drill / 2
    g = K_CU * np.pi * (ro ** 2 - ri ** 2) + K_FR4_Z * (pitch ** 2 - np.pi * ro ** 2)
    return board / g


def t5_vias(chk):
    """Principle: a via is a copper tube in parallel with the laminate; N vias help only until
    something else (spreading and convection) dominates the path to ambient."""
    r_ideal, r_par = via_cell("t5_cell_ideal", 1.0e-3, pad=False), via_parallel(1.0e-3)
    chk.close("T5", "via cell, isothermal faces, FEM vs parallel-path formula", r_ideal, r_par, 1e-4)
    rows = []
    for p in (0.6e-3, 0.8e-3, 1.0e-3, 1.5e-3, 2.5e-3):
        r = via_cell("t5_cell", p)
        rows.append((p * 1e3, via_parallel(p), r, via_parallel(p) / r, r * p ** 2 * 1e6))
    chk.below("T5", "pad-fed via vs parallel-path formula, pitch 0.6-2.5 mm (max rel dev)",
              max(abs(r[3] - 1) for r in rows), 0.06)
    write_csv("th_via_cell.csv", ["pitch_mm", "R_parallel_K_per_W", "R_FEM_pad_fed_K_per_W", "efficiency",
                                 "R_times_area_K_mm2_per_W"], rows)
    # board level: 2 W device on a 5x5 mm pad (equal-area disc), 4-layer board of 70x70 mm equal area
    a, R, Q = 2.82e-3, 39.5e-3, 2.0
    kz = lambda n: (board_kz(n, a))
    cases = [("A no vias, pad only", stackup(4, (False, False))[:-1] + [("pad", T_CU)], None, None),
             ("B 4 vias", stackup(4, (False, False))[:-1] + [("pad", T_CU)], kz(4), None),
             ("C 9 vias", stackup(4, (False, False))[:-1] + [("pad", T_CU)], kz(9), None),
             ("D 16 vias", stackup(4, (False, False))[:-1] + [("pad", T_CU)], kz(16), None),
             ("E 25 vias", stackup(4, (False, False))[:-1] + [("pad", T_CU)], kz(25), None),
             ("F 9 vias + copper pours both sides", stackup(4, (True, True)), kz(9), None),
             ("G as F on 2-layer board (no planes)", stackup(2, (True, True)), kz(9), None),
             ("H as F with heat sink on the back (h=100)", stackup(4, (True, True)), kz(9), 100.0)]
    out, models = [], {}
    for name, lay, k, hb in cases:
        m, top = disc_model("t5_board_" + name[0], lay, a, R, Q, via_kz=k, bottom_h=hb)
        m.solve()
        out.append((name, m.at(0, top), m.at(0, top) / Q, m.at(0, 0.0), m.at(R, top), abs(m.q_conv / Q - 1)))
        models[name[0]] = (lay, k, hb)
    rise = {r[0][0]: r[1] for r in out}
    chk.below("T5", "energy balance, all board cases (max rel err)", max(r[5] for r in out), 1e-4)
    chk.above("T5", "first 9 vias cut the rise by (K)", rise["A"] - rise["C"], 3.0)
    chk.below("T5", "9 -> 25 vias gains less than 0 -> 9 (ratio of gains)", (rise["C"] - rise["E"]) / (rise["A"] - rise["C"]), 0.3)
    chk.above("T5", "copper pours gain more than 16 extra vias (ratio)", (rise["C"] - rise["F"]) / (rise["C"] - rise["E"]), 1.0)
    write_csv("th_via_board.csv", ["case", "pad_rise_K", "theta_ja_K_per_W", "back_rise_under_pad_K", "rim_rise_K",
                                  "energy_balance_err"], out)
    return rows, out, models, (a, R, Q)


def board_kz(n_vias, a, drill=0.3e-3, plating=25e-6):
    """Effective through-thickness conductivity of the laminate under a pad of radius a with N vias."""
    ri, ro = drill / 2 - plating, drill / 2
    f = n_vias * np.pi * (ro ** 2 - ri ** 2) / (np.pi * a ** 2)
    return K_FR4_Z * (1 - n_vias * ro ** 2 / a ** 2) + K_CU * f


def t6_transient(chk, board_case):
    """Principle: heat capacity delays the rise; exact series solution for a heated slab."""
    L, k, rc, h, q = 0.8e-3, K_FR4_Z, RC_FR4, 200.0, 2.0e6
    tend, errs = 6.0, []
    ys = axis([-L, L], [160])
    for n in (8, 16, 120):
        g = Grid(np.linspace(0, 1e-4, 2), ys, lambda x, y: 1)
        g.boundary(10, "bottom")
        g.boundary(11, "top")
        m = Thermal("t6_slab", g, {1: dict(kx=k, ky=k, q=q, rhoc=rc)}, conv={10: h, 11: h},
                    transient=dict(tend=tend, dt=tend / n, theta=0.5), probes=[(0.0, 0.0)])
        t, T = m.transient()[0]
        ref = np.array([slab_heating_transient(0.0, ti, q, k, rc, L, h) for ti in t])
        errs.append(float(np.max(abs(T - ref)) / ref[-1]))
        if n == 120:
            hist = (t, T, ref)
    chk.below("T6", "heated slab step response vs exact series (finest step)", errs[-1], 2e-3)
    chk.above("T6", "Crank-Nicolson is second order: error ratio per halving", errs[0] / errs[1], 3.0)
    lay, kz, hb = board_case[0]
    a, R, Q = board_case[1]
    top = sum(tk for _, tk in lay)
    m, top = disc_model("t6_board", lay, a, R, Q, via_kz=kz, bottom_h=hb,
                        transient=dict(tend=1200.0, dt=4.0, theta=1.0), probes=[(0.0, top), (R, top)])
    (t, Tc), (_, Tr) = m.transient()
    m2, _ = disc_model("t6_board_ss", lay, a, R, Q, via_kz=kz, bottom_h=hb)
    ss = m2.solve().at(0, top)
    t63 = float(np.interp(0.632 * ss, Tc, t))
    t90 = float(np.interp(0.9 * ss, Tc, t))
    c_tot = sum(tk * (RC_CU if mm != "fr4" else RC_FR4) for mm, tk in lay) * np.pi * R ** 2
    tau_lumped = c_tot / (2 * H_AIR * np.pi * R ** 2)
    chk.close("T6", "board step response reaches the steady solution (20 min)", float(Tc[-1]), ss, 0.02)
    chk.below("T6", "pad responds faster than the whole-board time constant (t63/tau)", t63 / tau_lumped, 1.0)
    write_csv("th_transient_slab.csv", ["t_s", "T_FEM_K", "T_exact_K"], [(float(a_), float(b_), float(c_)) for a_, b_, c_ in zip(*hist)])
    write_csv("th_transient_board.csv", ["t_s", "pad_rise_K", "rim_rise_K"], [(float(a_), float(b_), float(c_)) for a_, b_, c_ in zip(t, Tc, Tr)])
    write_csv("th_transient_summary.csv", ["quantity", "value"],
              [("slab error dt=0.75s", errs[0]), ("slab error dt=0.375s", errs[1]), ("slab error dt=0.05s", errs[2]),
               ("board steady pad rise K", ss), ("board t63 s", t63), ("board t90 s", t90), ("lumped tau s", float(tau_lumped))])
    return errs, (t, Tc, Tr, ss, t63, t90, tau_lumped)
