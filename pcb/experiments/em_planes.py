"""E4: power/ground plane pair as a resonant cavity (openEMS FDTD, exact reference, ngspice grid)."""
import numpy as np
from scipy.signal import find_peaks

from pcbsim.formulas import plane_cavity_modes
from pcbsim.tools import C0, EPS0, MU0, fault, ngspice, workdir, write_csv

A, B, D, ER, TAND = 60e-3, 40e-3, 1.0e-3, 4.3, 0.02
PORT = (7.25e-3, 5.25e-3)
PULLBACK = 1.0e-3               # dielectric extends this far beyond the plane edges (open case)
FMAX = 2.7e9
RSHEET = 2 * 1.72e-8 / 35e-6     # both planes, ohm per square


def fdtd_plane_pair(name, open_edges, cell=0.5e-3):
    """Input impedance seen by a port between the planes. open_edges=False: ideal magnetic walls."""
    from CSXCAD import ContinuousStructure
    from openEMS import openEMS

    sim = workdir(name)
    fdtd = openEMS(EndCriteria=1e-5, NrTS=400000)
    fdtd.SetGaussExcite(FMAX / 2, FMAX / 2)
    csx = ContinuousStructure()
    fdtd.SetCSX(csx)
    mesh = csx.GetGrid()
    mesh.SetDeltaUnit(1.0)
    kappa = 2 * np.pi * 1.5e9 * EPS0 * ER * TAND
    fr4 = csx.AddMaterial("FR4", epsilon=ER, kappa=kappa)
    half = 0.0 if fault("pmc") else cell / 2
    if open_edges:
        fr4.AddBox([-PULLBACK, -PULLBACK, 0], [A + PULLBACK, B + PULLBACK, D])
        m = 30e-3
        fdtd.SetBoundaryCond(["PML_8"] * 6)
        pec = csx.AddMetal("planes")
        pec.AddBox([0, 0, 0], [A, B, 0], priority=10)
        pec.AddBox([0, 0, D], [A, B, D], priority=10)
        for ax, L in (("x", A), ("y", B)):
            mesh.AddLine(ax, np.arange(-half - 2 * cell, L + 3 * cell, cell))
            mesh.AddLine(ax, [0, L, -m, L + m])
            mesh.SmoothMeshLines(ax, 3e-3, 1.3)
        mesh.AddLine("z", np.linspace(0, D, 5))
        mesh.AddLine("z", [-m, D + m])
        mesh.SmoothMeshLines("z", 3e-3, 1.3)
    else:
        # openEMS puts a magnetic wall half a cell inside the outermost mesh line, so the mesh
        # starts half a cell outside the cavity to place the wall exactly on its edge.
        fr4.AddBox([-half, -half, 0], [A + half, B + half, D])
        fdtd.SetBoundaryCond(["PMC", "PMC", "PMC", "PMC", "PEC", "PEC"])
        mesh.AddLine("x", np.arange(-half, A + cell, cell))
        mesh.AddLine("y", np.arange(-half, B + cell, cell))
        mesh.AddLine("z", np.linspace(0, D, 3))
    px, py = PORT
    if fault("pmc"):
        px, py = px + cell / 2, py - cell / 2      # keep the port on a mesh line of the unshifted grid
    port = fdtd.AddLumpedPort(1, 50, [px, py, 0], [px, py, D], "z", excite=1.0, priority=5)
    fdtd.Run(str(sim), cleanup=True, verbose=0)
    f = np.linspace(0.3e9, FMAX, 4801)
    port.CalcPort(str(sim), f)
    return f, port.uf_tot / port.if_tot


def spice_plane_grid(nx=30, ny=20):
    """The same plane pair as a lumped L-C grid (the usual PDN circuit model) solved by ngspice."""
    d = workdir("e4_spice")
    dx, dy = A / nx, B / ny
    w = 2 * np.pi * 1.5e9
    lines = ["* plane pair as LC grid"]
    node = lambda i, j: f"n{i}_{j}"
    for i in range(nx):
        for j in range(ny):
            c = EPS0 * ER * dx * dy / D
            lines.append(f"C{i}_{j} {node(i, j)} 0 {c:.6e}")
            lines.append(f"G{i}_{j} {node(i, j)} 0 {node(i, j)} 0 {w * c * TAND:.6e}")
            # series resistance: two 35 um copper sheets (also keeps the DC operating point regular)
            if i + 1 < nx:
                lines.append(f"Lx{i}_{j} {node(i, j)} x{i}_{j} {MU0 * D * dx / dy:.6e}")
                lines.append(f"Rx{i}_{j} x{i}_{j} {node(i + 1, j)} {RSHEET * dx / dy:.6e}")
            if j + 1 < ny:
                lines.append(f"Ly{i}_{j} {node(i, j)} y{i}_{j} {MU0 * D * dy / dx:.6e}")
                lines.append(f"Ry{i}_{j} y{i}_{j} {node(i, j + 1)} {RSHEET * dy / dx:.6e}")
    pi, pj = int(PORT[0] / dx), int(PORT[1] / dy)
    lines += [f"I1 0 {node(pi, pj)} AC 1", ".ac lin 1201 0.3e9 2.7e9", ".control", "run",
              f"wrdata z.txt vr({node(pi, pj)}) vi({node(pi, pj)})", ".endc", ".end"]
    (d / "grid.cir").write_text("\n".join(lines) + "\n")
    ngspice("grid.cir", d)
    a = np.loadtxt(d / "z.txt")
    return a[:, 0], a[:, 1] + 1j * a[:, 3]


def peaks(f, z):
    r = z.real
    idx, _ = find_peaks(r, prominence=0.05 * r.max())
    return f[idx]


def match(found, target):
    return found[np.argmin(abs(found - target))]


def e4_planes(chk):
    """Principle: a plane pair is a 2-D cavity; f_mn = c/(2 sqrt(er)) sqrt((m/a)^2 + (n/b)^2)."""
    modes = [m for m in plane_cavity_modes(A, B, ER) if m[0] < FMAX - 0.2e9]
    f1, z1 = fdtd_plane_pair("e4_cavity_pmc", False)
    f2, z2 = fdtd_plane_pair("e4_cavity_open", True)
    f3, z3 = spice_plane_grid()
    p1, p2, p3 = peaks(f1, z1), peaks(f2, z2), peaks(f3, z3)
    rows, e_fdtd, e_spice, shift = [], 0, 0, []
    for fe, m, n in modes:
        a, b, c = match(p1, fe), match(p2, fe), match(p3, fe)
        e_fdtd, e_spice = max(e_fdtd, abs(a / fe - 1)), max(e_spice, abs(c / fe - 1))
        shift.append(b / fe - 1)
        rows.append((f"TM{m}{n}", fe / 1e9, a / 1e9, c / 1e9, b / 1e9, a / fe - 1, c / fe - 1, b / fe - 1))
    chk.below("E4", f"cavity resonances, FDTD vs exact ({len(modes)} modes)", e_fdtd, 0.005)
    chk.below("E4", "cavity resonances, ngspice LC grid vs exact", e_spice, 0.01)
    chk.below("E4", "open edges lower every resonance (max shift)", max(shift), 0.0, "fringing fields")
    chk.above("E4", "open-edge shift stays small (min shift)", min(shift), -0.04)
    write_csv("em_plane_modes.csv", ["mode", "f_exact_GHz", "f_fdtd_pmc_GHz", "f_spice_grid_GHz",
                                    "f_fdtd_open_GHz", "err_fdtd", "err_spice", "shift_open"], rows)
    step = 4
    write_csv("em_plane_impedance.csv", ["f_GHz", "absZ_fdtd_pmc", "absZ_fdtd_open", "absZ_spice_grid"],
              [(f1[i] / 1e9, abs(z1[i]), abs(z2[i]), float(np.interp(f1[i], f3, abs(z3))))
               for i in range(0, len(f1), step)])
    return dict(f=f1, z_pmc=z1, z_open=z2, f_spice=f3, z_spice=z3, modes=modes)
