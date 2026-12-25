"""Coupled DC conduction and heat flow in the plane of the board (GetDP, Picard iteration).

Plan-view model with two temperatures per point: T1 of the current-carrying copper and T2 of the
board beneath it (sheet conductance G = sum(k t) of the stack, cooled from both faces). They are
linked by an interface conductance gc [W/m^2/K] that stands for the through-thickness path
between the trace and the planes. gc -> infinity recovers the plain single-temperature sheet
model. The copper conductivity depends on T1, which closes the electro-thermal loop.
"""
import numpy as np

from .thermal import Grid
from .tools import getdp, workdir

PRO = r"""
Group { Board = Region[{1, 2, 3}]; Cu = Region[{2, 3}]; Inlet = Region[{20}]; Outlet = Region[{21}]; }
Function {
  Gb = %(g_board)r;  Gcu = %(kcu)r * %(tcu)r;
  gc[Region[2]] = %(gc_wide)r;  gc[Region[3]] = %(gc_neck)r;
  hs = %(hs)r;  alpha = %(alpha)r;  sig0 = %(tcu)r / %(rho)r;  Jin = %(jin)r;
  sigma[] = sig0 / (1 + alpha * $1);
}
Constraint {
  { Name Volt; Case { { Region Outlet; Value 0.; } } }
  { Name TInit; Type Init; Case { { Region Board; Value 0.; } } }
  { Name T1Init; Type Init; Case { { Region Cu; Value 0.; } } }
}
Jacobian { { Name Vol; Case { { Region All; Jacobian Vol; } } } { Name Sur; Case { { Region All; Jacobian Sur; } } } }
Integration { { Name I1; Case { { Type Gauss; Case {
  { GeoElement Quadrangle; NumberOfPoints 4; } { GeoElement Line; NumberOfPoints 3; } } } } } }
FunctionSpace {
  { Name Hv; Type Form0;
    BasisFunction { { Name sn; NameOfCoef vn; Function BF_Node; Support Region[{Cu, Inlet, Outlet}]; Entity NodesOf[All]; } }
    Constraint { { NameOfCoef vn; EntityType NodesOf; NameOfConstraint Volt; } } }
  { Name Ht; Type Form0;
    BasisFunction { { Name sn; NameOfCoef Tn; Function BF_Node; Support Board; Entity NodesOf[All]; } }
    Constraint { { NameOfCoef Tn; EntityType NodesOf; NameOfConstraint TInit; } } }
  { Name Ht1; Type Form0;
    BasisFunction { { Name sn; NameOfCoef T1n; Function BF_Node; Support Cu; Entity NodesOf[All]; } }
    Constraint { { NameOfCoef T1n; EntityType NodesOf; NameOfConstraint T1Init; } } }
}
Formulation {
  { Name Elec; Type FemEquation;
    Quantity { { Name v; Type Local; NameOfSpace Hv; } { Name T1; Type Local; NameOfSpace Ht1; } }
    Equation {
      Galerkin { [ sigma[{T1}] * Dof{d v}, {d v} ]; In Cu; Jacobian Vol; Integration I1; }
      Galerkin { [ -Jin, {v} ]; In Inlet; Jacobian Sur; Integration I1; }
    } }
  { Name Therm; Type FemEquation;
    Quantity { { Name v; Type Local; NameOfSpace Hv; } { Name T; Type Local; NameOfSpace Ht; }
               { Name T1; Type Local; NameOfSpace Ht1; } }
    Equation {
      Galerkin { [ Gb * Dof{d T}, {d T} ]; In Board; Jacobian Vol; Integration I1; }
      Galerkin { [ hs * Dof{T}, {T} ]; In Board; Jacobian Vol; Integration I1; }
      Galerkin { [ gc[] * Dof{T}, {T} ]; In Cu; Jacobian Vol; Integration I1; }
      Galerkin { [ -gc[] * Dof{T1}, {T} ]; In Cu; Jacobian Vol; Integration I1; }
      Galerkin { [ Gcu * Dof{d T1}, {d T1} ]; In Cu; Jacobian Vol; Integration I1; }
      Galerkin { [ gc[] * Dof{T1}, {T1} ]; In Cu; Jacobian Vol; Integration I1; }
      Galerkin { [ -gc[] * Dof{T}, {T1} ]; In Cu; Jacobian Vol; Integration I1; }
      Galerkin { [ -sigma[{T1}] * SquNorm[{d v}], {T1} ]; In Cu; Jacobian Vol; Integration I1; }
    } }
}
Resolution {
  { Name Coupled;
    System { { Name E; NameOfFormulation Elec; } { Name H; NameOfFormulation Therm; } }
    Operation {
      InitSolution[H];
      For i In {1:%(iters)d}
        Generate[E]; Solve[E]; Generate[H]; Solve[H];
      EndFor
      Generate[E]; Solve[E];
      PostOperation[Out];
    } }
}
PostProcessing {
  { Name ET; NameOfFormulation Therm;
    Quantity {
      { Name T; Value { Term { [ {T} ]; In Board; Jacobian Vol; } } }
      { Name T1; Value { Term { [ {T1} ]; In Cu; Jacobian Vol; } } }
      { Name v; Value { Term { [ {v} ]; In Cu; Jacobian Vol; } } }
      { Name P; Value { Integral { [ sigma[{T1}] * SquNorm[{d v}] ]; In Cu; Jacobian Vol; Integration I1; } } }
      { Name Qloss; Value { Integral { [ hs * {T} ]; In Board; Jacobian Vol; Integration I1; } } }
      { Name Vin; Value { Integral { [ {v} ]; In Inlet; Jacobian Sur; Integration I1; } } }
    } }
}
PostOperation {
  { Name Out; NameOfPostProcessing ET; Operation {
      Print[ T, OnElementsOf Board, Format Table, File "T.txt" ];
      Print[ T1, OnElementsOf Cu, Format Table, File "T1.txt" ];
      Print[ P[Cu], OnGlobal, Format Table, File "P.txt" ];
      Print[ Qloss[Board], OnGlobal, Format Table, File "Qloss.txt" ];
      Print[ Vin[Inlet], OnGlobal, Format Table, File "Vin.txt" ];
  } }
}
"""


def _table(path):
    pts = {}
    for line in path.read_text().splitlines():
        v = line.split()
        n = (len(v) - 5) // 4
        c = np.array(v[2:2 + 3 * n], float).reshape(n, 3)
        for (x, y, _), t in zip(c, map(float, v[5 + 3 * n:])):
            pts[(x, y)] = t
    return np.array([(x, y, t) for (x, y), t in pts.items()])


def solve(name, xs, ys, copper, inlet, outlet, current, g_board, tcu, h, rho, alpha, kcu=385.0, iters=12,
          gc_wide=1e9, gc_neck=1e9):
    """copper(x, y) -> 0 (none), 2 (trace) or 3 (neck). inlet/outlet: (side, lo, hi) segments.
    gc_*: trace-to-board interface conductance; the default (very large) is the single-temperature
    sheet model. Returns peak copper rise, inlet voltage, electrical and convected power."""
    d = workdir(name)
    g = Grid(xs, ys, lambda x, y: copper(x, y) or 1)
    g.boundary(20, inlet[0], lo=inlet[1], hi=inlet[2])
    g.boundary(21, outlet[0], lo=outlet[1], hi=outlet[2])
    g.write(d / "m.msh")
    w_in = inlet[2] - inlet[1]
    (d / "et.pro").write_text(PRO % dict(g_board=float(g_board), kcu=float(kcu), tcu=float(tcu), hs=float(2 * h),
                                         alpha=float(alpha), rho=float(rho), jin=float(current / w_in), iters=iters,
                                         gc_wide=float(gc_wide), gc_neck=float(gc_neck)))
    getdp("et.pro", "m.msh", "Coupled", d)
    a, b = _table(d / "T.txt"), _table(d / "T1.txt")
    rd = lambda f: float((d / f).read_text().split()[-1])
    return dict(x=a[:, 0], y=a[:, 1], T=a[:, 2], x1=b[:, 0], y1=b[:, 1], T1=b[:, 2], peak=float(b[:, 2].max()),
                v_in=rd("Vin.txt") / w_in, p_el=rd("P.txt"), q_loss=rd("Qloss.txt"))
