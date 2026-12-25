"""E5: microstrip in 3-D (openEMS FDTD) over a solid ground plane and over a slot in it."""
import json

import numpy as np

from pcbsim.formulas import microstrip_hj
from pcbsim.tools import C0, RESULTS, workdir, write_csv
from pcbsim.xsection import CrossSection

H, W, ER = 0.2, 0.36, 4.3          # mm
LEN, YMAX, ZAIR = 12.0, 7.0, 3.0   # half length, half width, air above/below [mm]
SLOT_W, SLOT_L = 0.5, 10.0
FMAX = 10e9
DY = 0.06                          # mesh step across the trace [mm]
WD = W - 2 * DY / 3                # drawn strip width


def lines_graded(edges, fine, coarse, lo, hi, ratio=1.3):
    """Mesh lines: `fine` cells around each edge, growing geometrically to `coarse`."""
    pts = set()
    for e in edges:
        pts.update(np.round(e + fine * np.arange(-2, 3), 6))
    for e in sorted(edges):
        for sgn in (-1, 1):
            x, d = e + sgn * 2 * fine, fine
            while lo < x < hi:
                d = min(d * ratio, coarse)
                x += sgn * d
                if lo < x < hi and all(abs(x - q) > 0.6 * min(d, coarse) for q in pts):
                    pts.add(round(x, 6))
    pts.update([lo, hi])
    return np.array(sorted(pts))


def simulate(name, slot=False, bridge_at=None):
    """Return f, S11, S21, Z0, eps_eff. bridge_at: y-offset [mm] of a 0.5 mm copper bridge
    over the slot (a stitching connection), or None."""
    from CSXCAD import ContinuousStructure
    from openEMS import openEMS

    sim = workdir(name)
    fdtd = openEMS(EndCriteria=1e-4, NrTS=120000)
    fdtd.SetGaussExcite(FMAX / 2, FMAX / 2)
    fdtd.SetBoundaryCond(["PML_8", "PML_8", "MUR", "MUR", "MUR", "MUR"])
    csx = ContinuousStructure()
    fdtd.SetCSX(csx)
    mesh = csx.GetGrid()
    mesh.SetDeltaUnit(1e-3)
    xe = [-SLOT_W / 2, SLOT_W / 2]
    mesh.AddLine("x", lines_graded(xe, 0.08, 0.25, -LEN, LEN))
    # Copper edges must lie on mesh lines: an edge between lines gives a comb-like strip that
    # slows the wave (8 % in an air-filled control run; see the report).
    # A zero-thickness FDTD sheet acts about a third of a cell wider than drawn (edge singularity),
    # so the strip is drawn on lines DY/3 inside its true edges (the usual 1/3-2/3 rule).
    ye = [-WD / 2, WD / 2, -SLOT_L / 2, SLOT_L / 2]
    if bridge_at is not None:
        ye += [bridge_at, bridge_at + 0.5]
    mesh.AddLine("y", lines_graded(ye, DY, 0.3, -YMAX, YMAX))
    mesh.AddLine("y", 0)
    mesh.AddLine("z", np.linspace(0, H, 5))
    mesh.AddLine("z", lines_graded([0, H], 0.05, 0.3, -ZAIR, ZAIR))
    for ax in "xyz":
        l = np.unique(np.round(mesh.GetLines(ax), 6))
        keep = [l[0]]
        for v in l[1:]:
            if v - keep[-1] > 0.03:
                keep.append(v)
        mesh.SetLines(ax, keep)
    sub = csx.AddMaterial("FR4", epsilon=ER)
    sub.AddBox([-LEN, -YMAX, 0], [LEN, YMAX, H])
    pec = csx.AddMetal("copper")
    if not slot:
        pec.AddBox([-LEN, -YMAX, 0], [LEN, YMAX, 0], priority=10)
    else:
        pec.AddBox([-LEN, -YMAX, 0], [-SLOT_W / 2, YMAX, 0], priority=10)
        pec.AddBox([SLOT_W / 2, -YMAX, 0], [LEN, YMAX, 0], priority=10)
        pec.AddBox([-SLOT_W / 2, SLOT_L / 2, 0], [SLOT_W / 2, YMAX, 0], priority=10)
        pec.AddBox([-SLOT_W / 2, -YMAX, 0], [SLOT_W / 2, -SLOT_L / 2, 0], priority=10)
        if bridge_at is not None:
            pec.AddBox([-SLOT_W / 2, bridge_at, 0], [SLOT_W / 2, bridge_at + 0.5, 0], priority=10)
    ports = [
        fdtd.AddMSLPort(1, pec, [-LEN, -WD / 2, H], [-3.0, WD / 2, 0], "x", "z", excite=-1,
                        FeedShift=2.0, MeasPlaneShift=5.0, priority=10),
        fdtd.AddMSLPort(2, pec, [LEN, -WD / 2, H], [3.0, WD / 2, 0], "x", "z", MeasPlaneShift=5.0, priority=10),
    ]
    pec.AddBox([-3.0, -WD / 2, H], [3.0, WD / 2, H], priority=10)
    fdtd.Run(str(sim), cleanup=True, verbose=0)
    f = np.linspace(0.2e9, FMAX, 491)
    for p in ports:
        p.CalcPort(str(sim), f)      # waves referenced to the line's own impedance
    s11 = ports[0].uf_ref / ports[0].uf_inc
    s21 = ports[1].uf_ref / ports[0].uf_inc
    z0 = np.real(ports[0].Z_ref)
    ee = (np.real(ports[0].beta) * C0 / (2 * np.pi * f)) ** 2
    cells = mesh.GetQtyLines("x") * mesh.GetQtyLines("y") * mesh.GetQtyLines("z")
    return dict(f=f, s11=s11, s21=s21, z0=z0, ee=ee, cells=cells)


def db(x):
    return 20 * np.log10(np.abs(x))


def at(r, key, fq):
    return float(np.interp(fq, r["f"], np.abs(r[key])))


def e5_return_path(chk):
    """Principle: the return current flows in the plane directly under the trace; a slot across
    its path forces a detour that adds inductance, reflects and radiates. A nearby bridge fixes it."""
    cases = [("solid", dict()), ("slot", dict(slot=True)),
             ("bridge_3mm", dict(slot=True, bridge_at=3.0)),
             ("bridge_1mm", dict(slot=True, bridge_at=1.0)),
             ("bridge_0.3mm", dict(slot=True, bridge_at=0.3))]
    res = {n: simulate("e5_" + n, **kw) for n, kw in cases}
    solid = res["solid"]
    band = (solid["f"] > 1e9) & (solid["f"] < 6e9)
    z_fd, ee_fd = float(np.mean(solid["z0"][band])), float(np.mean(solid["ee"][band]))
    xs = CrossSection("e5_fem", [(H * 1e-3, ER), (6e-3, 1.0)], [(0, H * 1e-3, W * 1e-3, 0)], width=12e-3,
                      lc_fine=W * 1e-3 / 20)
    z_fem, ee_fem = xs.single()
    z_hj, ee_hj = microstrip_hj(W, H, ER)
    chk.close("E5", "microstrip Z0, 3-D FDTD vs 2-D FEM", z_fd, z_fem, 0.04)
    chk.close("E5", "microstrip eps_eff (1-6 GHz), FDTD vs FEM", ee_fd, ee_fem, 0.04)
    chk.below("E5", "solid plane: max |S11| 1-6 GHz [dB]", float(db(solid["s11"][band]).max()), -20.0)
    chk.above("E5", "solid plane: min |S21| 1-6 GHz [dB]", float(db(solid["s21"][band]).min()), -0.2)
    slot = res["slot"]
    loss = 1 - np.abs(slot["s11"]) ** 2 - np.abs(slot["s21"]) ** 2
    chk.above("E5", "slot: 1-|S11|^2-|S21|^2 >= 0 (passivity)", float(loss[band].min()), -0.02)
    chk.above("E5", "slot raises |S11| at 3 GHz by [dB]", db(at(slot, "s11", 3e9)) - db(at(solid, "s11", 3e9)), 10.0)
    # excess series inductance of the detour, from the low-frequency reflection |S11| = wL/(2 Z0)
    f_lo = 1e9
    ind = {n: at(r, "s11", f_lo) * 2 * z_fd / (2 * np.pi * f_lo) for n, r in res.items()}
    order = ["slot", "bridge_3mm", "bridge_1mm", "bridge_0.3mm"]
    chk.below("E5", "closer bridge -> less inductance (max ratio of successive cases)",
              max(ind[b] / ind[a] for a, b in zip(order, order[1:])), 0.9)
    chk.below("E5", "bridge at 0.3 mm: |S11| at 3 GHz [dB]", float(db(at(res["bridge_0.3mm"], "s11", 3e9))), -20.0)
    rows = [(n, r["cells"], ind[n] * 1e9, float(db(at(r, "s11", 1e9))), float(db(at(r, "s11", 3e9))),
             float(db(at(r, "s21", 3e9))), float(db(at(r, "s11", 6e9))), float(db(at(r, "s21", 6e9))),
             float(1 - at(r, "s11", 6e9) ** 2 - at(r, "s21", 6e9) ** 2)) for n, r in res.items()]
    write_csv("em_return_path.csv", ["case", "cells", "L_excess_nH", "S11_1GHz_dB", "S11_3GHz_dB", "S21_3GHz_dB",
                                    "S11_6GHz_dB", "S21_6GHz_dB", "power_lost_6GHz"], rows)
    write_csv("em_return_path_sparams.csv",
              ["f_GHz"] + [f"{k}_{n}_dB" for n in res for k in ("S11", "S21")],
              [[float(solid["f"][i] / 1e9)] + [float(db(res[n][k][i])) for n in res for k in ("s11", "s21")]
               for i in range(len(solid["f"]))])
    write_csv("em_microstrip_3way.csv", ["method", "Z0_ohm", "eps_eff"],
              [("openEMS 3-D FDTD", z_fd, ee_fd), ("GetDP 2-D FEM", float(z_fem), float(ee_fem)),
               ("Hammerstad-Jensen", float(z_hj), float(ee_hj))])
    return res
