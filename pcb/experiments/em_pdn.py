"""E6: power-distribution impedance and decoupling iteration (ngspice AC analysis)."""
import numpy as np
from scipy.signal import find_peaks

from pcbsim.tools import EPS0, MU0, fault, ngspice, workdir, write_csv

A, B, ER = 60e-3, 40e-3, 4.3
Z_TARGET = 0.10                     # ohm: 3.3 V rail, 3 % ripple, 1 A load step
F_LO, F_HI = 1e4, 2e8               # band in which the board (not the package) sets the impedance
VRM = dict(R=5e-3, L=30e-9)
BULK = dict(C=100e-6, R=15e-3, L=3e-9)
C100N = dict(C=100e-9, R=25e-3, L=1.0e-9)       # 0402 with ordinary via fan-out
C10N = dict(C=10e-9, R=40e-3, L=1.0e-9)
C1U = dict(C=1e-6, R=12e-3, L=1.0e-9)


def plane_c(d):
    return EPS0 * ER * A * B / d


def branch_z(f, br):
    w = 2 * np.pi * f
    return br["R"] + 1j * w * br["L"] + 1 / (1j * w * br["C"])


def analytic(f, caps, d):
    """Impedance of the lumped network, computed independently of ngspice."""
    w = 2 * np.pi * f
    y = 1 / (VRM["R"] + 1j * w * VRM["L"]) + 1j * w * plane_c(d)
    for br, n in caps:
        y = y + n / branch_z(f, br)
    return 1 / y


def spice(name, caps, d):
    wd = workdir(name)
    net = ["* PDN seen from the IC supply pins", f"Rv vrm n1 {VRM['R']}", f"Lv n1 0 {VRM['L']}",
           f"Cp vrm 0 {plane_c(d):.6e}", "I1 0 vrm AC 1"]
    k = 0
    for br, n in caps:
        for _ in range(n):
            k += 1
            ind = br["L"] * (1.1 if fault("spice_l") else 1.0)
            net += [f"Rc{k} vrm a{k} {br['R']}", f"Lc{k} a{k} b{k} {ind}", f"Cc{k} b{k} 0 {br['C']}"]
    net += [".ac dec 400 1e3 3e9", ".control", "run", "wrdata z.txt vr(vrm) vi(vrm)", ".endc", ".end"]
    (wd / "pdn.cir").write_text("\n".join(net) + "\n")
    ngspice("pdn.cir", wd)
    a = np.loadtxt(wd / "z.txt")
    return a[:, 0], a[:, 1] + 1j * a[:, 3]


def grid(name, d, caps_at, nx=30, ny=20, port=(30e-3, 20e-3)):
    """Distributed plane model (validated in E4) with decoupling capacitors at given positions."""
    wd = workdir(name)
    dx, dy = A / nx, B / ny
    rs = 2 * 1.72e-8 / 35e-6
    node = lambda i, j: f"n{i}_{j}"
    net = ["* plane grid with capacitors"]
    for i in range(nx):
        for j in range(ny):
            net.append(f"C{i}_{j} {node(i, j)} 0 {EPS0 * ER * dx * dy / d:.6e}")
            if i + 1 < nx:
                net += [f"Lx{i}_{j} {node(i, j)} x{i}_{j} {MU0 * d * dx / dy:.6e}",
                        f"Rx{i}_{j} x{i}_{j} {node(i + 1, j)} {rs * dx / dy:.6e}"]
            if j + 1 < ny:
                net += [f"Ly{i}_{j} {node(i, j)} y{i}_{j} {MU0 * d * dy / dx:.6e}",
                        f"Ry{i}_{j} y{i}_{j} {node(i, j + 1)} {rs * dy / dx:.6e}"]
    at = lambda xy: node(min(int(xy[0] / dx), nx - 1), min(int(xy[1] / dy), ny - 1))
    for k, (br, xy) in enumerate(caps_at):
        n = at(xy)
        net += [f"Rd{k} {n} da{k} {br['R']}", f"Ld{k} da{k} db{k} {br['L']}", f"Cd{k} db{k} 0 {br['C']}"]
    p = at(port)
    net += [f"I1 0 {p} AC 1", ".ac dec 60 1e6 2e9", ".control", "run", f"wrdata z.txt vr({p}) vi({p})",
            ".endc", ".end"]
    (wd / "grid.cir").write_text("\n".join(net) + "\n")
    ngspice("grid.cir", wd)
    a = np.loadtxt(wd / "z.txt")
    return a[:, 0], a[:, 1] + 1j * a[:, 3]


def worst(f, z, lo=F_LO, hi=F_HI):
    m = (f >= lo) & (f <= hi)
    i = np.argmax(abs(z[m]))
    return float(abs(z[m])[i]), float(f[m][i])


def e6_pdn(chk):
    """Principles: a capacitor is a series R-L-C; two different capacitances in parallel create an
    anti-resonance near 1/(2 pi sqrt(L C_small)); impedance above it is set by inductance."""
    d_std, d_thin = 1.065e-3, 0.1e-3          # plane spacing: standard 4-layer core, thin core
    low_l = lambda br: dict(br, L=0.45e-9)    # via-in-pad / short wide fan-out
    steps = [
        ("0 bulk capacitor only", [(BULK, 1)], d_std),
        ("1 add 4 x 100 nF", [(BULK, 1), (C100N, 4)], d_std),
        ("2 add 10 x 100 nF", [(BULK, 1), (C100N, 10)], d_std),
        ("3 spread values: 2x1uF 6x100nF 6x10nF", [(BULK, 1), (C1U, 2), (C100N, 6), (C10N, 6)], d_std),
        ("4 step 2 with low-inductance mounting", [(BULK, 1), (low_l(C1U), 2), (low_l(C100N), 10)], d_std),
    ]
    rows, curves, err = [], {}, 0
    for name, caps, d in steps:
        f, z = spice("e6_step" + name[0], caps, d)
        za = analytic(f, caps, d)
        err = max(err, float(np.max(abs(z / za - 1))))
        zmax, fmax = worst(f, z)
        n = sum(c[1] for c in caps) - 1
        rows.append((name, n, plane_c(d) * 1e12, zmax, fmax / 1e6, "yes" if zmax <= Z_TARGET else "no"))
        curves[name] = (f, z)
    chk.below("E6", "ngspice AC vs independent admittance sum (all steps)", err, 1e-3)
    # anti-resonance between the capacitor bank inductance and the plane capacitance
    f, z = curves[steps[1][0]]
    m = f > 5e7
    pk = f[m][np.argmax(abs(z[m]))]
    l_par = 1 / (4 / C100N["L"] + 1 / BULK["L"] + 1 / VRM["L"])
    chk.close("E6", "plane/decap anti-resonance vs 1/(2pi sqrt(L_parallel C_plane))", float(pk),
              1 / (2 * np.pi * np.sqrt(l_par * plane_c(d_std))), 0.02)
    # series resonance of one capacitor
    fz = np.logspace(6, 9, 6001)
    fs = fz[np.argmin(abs(branch_z(fz, C100N)))]
    chk.close("E6", "capacitor self-resonance vs 1/(2pi sqrt(LC))", float(fs),
              1 / (2 * np.pi * np.sqrt(C100N["L"] * C100N["C"])), 0.01)
    chk.above("E6", "baseline violates the target (max|Z|/target)", rows[0][3] / Z_TARGET, 1.0)
    chk.below("E6", "final design meets the target (max|Z|/target)", rows[-1][3] / Z_TARGET, 1.0)
    # anti-resonance between the bulk-capacitor/VRM inductance and the 100 nF bank (step 1)
    m = (f > 1e6) & (f < 2e7)
    pk2 = f[m][np.argmax(abs(z[m]))]
    l_up = 1 / (1 / VRM["L"] + 1 / BULK["L"]) + C100N["L"] / 4
    chk.close("E6", "bulk/100 nF anti-resonance vs 1/(2pi sqrt(L_loop C_bank))", float(pk2),
              1 / (2 * np.pi * np.sqrt(l_up * 4 * C100N["C"])), 0.03)
    chk.above("E6", "2.5x more 100 nF parts lowers the peak by less than 2.5x (step1/step2)",
              2.5 / (rows[1][3] / rows[2][3]), 1.2, "inductance-limited peak")
    # distributed check: the same capacitors near the IC and far from it, on the validated plane grid
    ic = (30e-3, 20e-3)
    near = [(low_l(C100N), (ic[0] + dx, ic[1] + dy)) for dx, dy in ((4e-3, 0), (-4e-3, 0), (0, 4e-3), (0, -4e-3))]
    far = [(low_l(C100N), p) for p in ((3e-3, 3e-3), (57e-3, 3e-3), (3e-3, 37e-3), (57e-3, 37e-3))]
    drow = []
    for d, tag in ((d_std, "1.065 mm core"), (d_thin, "0.1 mm core")):
        fn, zn = grid(f"e6_grid_near_{tag[:3]}", d, near, port=ic)
        ff, zf = grid(f"e6_grid_far_{tag[:3]}", d, far, port=ic)
        band = (fn > 2e7) & (fn < 3e8)
        zn_b, zf_b = float(abs(zn[band]).max()), float(abs(zf[band]).max())
        drow.append((tag, zn_b, zf_b, zf_b / zn_b))
        curves[f"grid near {tag}"] = (fn, zn)
        curves[f"grid far {tag}"] = (ff, zf)
    chk.above("E6", "thick core: far capacitors are worse than near (ratio of max|Z| 20-300 MHz)", drow[0][3], 1.3)
    chk.below("E6", "thin core makes placement matter less (far/near ratio thin vs thick)", drow[1][3] / drow[0][3], 0.9)
    write_csv("em_pdn_iterations.csv", ["step", "n_decaps", "C_plane_pF", "max_absZ_ohm", "at_MHz", "meets_0.1ohm"], rows)
    write_csv("em_pdn_placement.csv", ["planes", "maxZ_near_ohm", "maxZ_far_ohm", "far_over_near"], drow)
    fgrid = np.logspace(3, 9, 361)
    write_csv("em_pdn_curves.csv", ["f_Hz"] + [s[0] for s in steps],
              [[float(x)] + [float(np.interp(x, *map(np.asarray, (curves[s[0]][0], abs(curves[s[0]][1]))))) for s in steps]
               for x in fgrid])
    return rows, drow, curves
