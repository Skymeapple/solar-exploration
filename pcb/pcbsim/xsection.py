"""2-D electrostatic field solver for PCB cross-sections (Gmsh mesh + GetDP finite elements).

Gives the per-unit-length capacitance matrix of a set of traces over ground, with and without
the dielectrics, and from those the inductance matrix, impedances and effective permittivity
of the quasi-TEM modes.
"""
import numpy as np

from .tools import C0, EPS0, fault, gmsh, getdp, read_scalar, workdir

PRO = r"""
Group {
%(groups)s
  Dom = Region[{%(domtags)s}];
}
Function {
  eps0 = 8.8541878128e-12;
  DefineConstant[ Air = 0 ];
%(eps)s
}
Constraint {
  { Name Volt; Case {
      { Region Gnd; Value 0.; }
%(volts)s
  } }
  { Name Volt2; Case { { Region Region[{Gnd, Conds}]; Value 0.; } } }
}
Jacobian { { Name Vol; Case { { Region All; Jacobian Vol; } } } }
Integration { { Name I1; Case { { Type Gauss; Case {
  { GeoElement Triangle; NumberOfPoints 6; } } } } } }
FunctionSpace {
  { Name H1; Type Form0;
    BasisFunction {
      { Name sn; NameOfCoef vn; Function BF_Node; Support Region[{Dom, Gnd, Conds}]; Entity NodesOf[All]; }
      { Name sn2; NameOfCoef ve; Function BF_Node_2E; Support Region[{Dom, Gnd, Conds}]; Entity EdgesOf[All]; }
    }
    Constraint {
      { NameOfCoef vn; EntityType NodesOf; NameOfConstraint Volt; }
      { NameOfCoef ve; EntityType EdgesOf; NameOfConstraint Volt2; }
    }
  }
}
Formulation {
  { Name Es; Type FemEquation;
    Quantity { { Name v; Type Local; NameOfSpace H1; } }
    Equation { Galerkin { [ epsr[] * Dof{d v}, {d v} ]; In Dom; Jacobian Vol; Integration I1; } }
  }
}
Resolution {
  { Name Es; System { { Name A; NameOfFormulation Es; } }
    Operation { Generate[A]; Solve[A]; PostOperation[W]; } }
}
PostProcessing {
  { Name Es; NameOfFormulation Es;
    Quantity {
      { Name v; Value { Term { [ {v} ]; In Dom; Jacobian Vol; } } }
      { Name W; Value { Integral { [ eps0 * epsr[] / 2 * SquNorm[{d v}] ]; In Dom; Jacobian Vol; Integration I1; } } }
    }
  }
}
PostOperation {
  { Name W; NameOfPostProcessing Es; Operation { Print[ W[Dom], OnGlobal, Format Table, File "W.txt" ]; } }
  { Name Map; NameOfPostProcessing Es; Operation { Print[ v, OnElementsOf Dom, File "v.pos" ]; } }
}
"""


class CrossSection:
    """Layered dielectric over a ground plane at y=0, optional top ground, rectangular traces.

    layers: list of (thickness, eps_r) from the bottom up.  traces: list of (x_centre, y_bottom,
    width, thickness); thickness 0 gives an ideal zero-thickness strip.  Lengths in metres.
    The side walls are electric-flux (Neumann) boundaries `width` apart.
    """

    def __init__(self, name, layers, traces, width, top_ground=False, lc_fine=None, lc_far=None,
                 lc_edge=None):
        self.name, self.layers, self.traces = name, layers, traces
        self.width, self.top_ground = width, top_ground
        wmin = min(t[2] for t in traces)
        self.lc_fine = lc_fine or wmin / 40
        self.lc_far = lc_far or sum(l[0] for l in layers) / 12
        self.lc_edge = lc_edge or self.lc_fine / 30
        self.dir = workdir(name)
        self._mesh()

    def _mesh(self):
        # The mesh is drawn in millimetres: per-unit-length energy in 2-D does not depend on the
        # length unit, and OpenCASCADE bounding boxes need a tolerance well above 1e-7.
        S, e = 1e3, 1e-4
        W = self.width * S
        H = sum(l[0] for l in self.layers) * S
        layers = [(h * S, er) for h, er in self.layers]
        traces = [tuple(v * S for v in t) for t in self.traces]
        lc_fine, lc_far, lc_edge = self.lc_fine * S, self.lc_far * S, self.lc_edge * S
        g = ['SetFactory("OpenCASCADE");']
        y = 0.0
        for i, (h, _) in enumerate(layers):
            g.append(f"Rectangle({i + 1}) = {{{-W / 2!r}, {y!r}, 0, {W!r}, {h!r}}};")
            y += h
        surf = [str(i + 1) for i in range(len(layers))]
        curv = []
        for j, (xc, yb, w, t) in enumerate(traces):
            if t > 0:
                g.append(f"Rectangle({100 + j}) = {{{xc - w / 2!r}, {yb!r}, 0, {w!r}, {t!r}}};")
                surf.append(str(100 + j))
            else:
                g.append(f"Point({1000 + 2 * j}) = {{{xc - w / 2!r}, {yb!r}, 0}};")
                g.append(f"Point({1001 + 2 * j}) = {{{xc + w / 2!r}, {yb!r}, 0}};")
                g.append(f"Line({1000 + j}) = {{{1000 + 2 * j}, {1001 + 2 * j}}};")
                curv.append(str(1000 + j))
        tools = f"Curve{{{','.join(curv)}}};" if curv else ""
        g.append(f"BooleanFragments{{ Surface{{{','.join(surf)}}}; {tools} Delete; }}{{}}")
        g.append("metal() = {};")
        for j, (xc, yb, w, t) in enumerate(traces):
            box = f"{xc - w / 2 - e!r}, {yb - e!r}, {-e!r}, {xc + w / 2 + e!r}, {yb + t + e!r}, {e!r}"
            g.append(f"c{j}() = Curve In BoundingBox{{{box}}};")
            g.append(f"Physical Curve({200 + j}) = {{c{j}()}};")
            if t > 0:
                g.append(f"m{j}() = Surface In BoundingBox{{{box}}}; metal() += m{j}();")
        y = 0.0
        for i, (h, _) in enumerate(layers):
            g.append(f"d{i}() = Surface In BoundingBox{{{-W / 2 - e!r}, {y - e!r}, {-e!r}, "
                     f"{W / 2 + e!r}, {y + h + e!r}, {e!r}}};")
            g.append(f"d{i}() -= metal();")
            g.append(f"Physical Surface({i + 1}) = {{d{i}()}};")
            y += h
        g.append(f"gnd() = Curve In BoundingBox{{{-W / 2 - e!r}, {-e!r}, {-e!r}, {W / 2 + e!r}, {e!r}, {e!r}}};")
        if self.top_ground:
            g.append(f"gnd() += Curve In BoundingBox{{{-W / 2 - e!r}, {H - e!r}, {-e!r}, "
                     f"{W / 2 + e!r}, {H + e!r}, {e!r}}};")
        g.append("Physical Curve(300) = {gnd()};")
        alltr = "".join(f"c{j}()," for j in range(len(traces))).rstrip(",")
        # Fields fall as the square root of distance from a conductor edge, so the mesh is graded
        # geometrically towards the trace corners (field 4) inside a uniformly fine band (field 2).
        g += [f"Field[1] = Distance; Field[1].CurvesList = {{{alltr}}}; Field[1].Sampling = 200;",
              f"Field[2] = Threshold; Field[2].InField = 1; Field[2].SizeMin = {lc_fine!r}; "
              f"Field[2].SizeMax = {lc_far!r}; Field[2].DistMin = {lc_fine * 2!r}; "
              f"Field[2].DistMax = {lc_far * 6!r};",
              f"pts() = PointsOf{{ Curve{{{alltr}}}; }};",
              "Field[3] = Distance; Field[3].PointsList = {pts()};",
              f"Field[4] = MathEval; Field[4].F = \"{lc_edge!r} + 0.35*F3\";",
              "Field[5] = Min; Field[5].FieldsList = {2, 4};",
              "Background Field = 5;",
              "Mesh.MeshSizeExtendFromBoundary = 0; Mesh.MeshSizeFromPoints = 0; "
              "Mesh.MeshSizeFromCurvature = 0; Mesh.Algorithm = 6;"]
        geo = self.dir / "xs.geo"
        geo.write_text("\n".join(g) + "\n")
        self.msh = gmsh(geo, 2, self.dir)  # straight-sided mesh; p=2 comes from hierarchical edge functions
        self.nodes = int(self.msh.read_text().split("$Nodes")[1].split()[0])
        nl, nt = len(self.layers), len(self.traces)
        groups = "\n".join(f"  D{i} = Region[{{{i + 1}}}];" for i in range(nl))
        groups += "\n" + "\n".join(f"  C{j} = Region[{{{200 + j}}}];" for j in range(nt))
        groups += "\n  Gnd = Region[{300}];\n  Conds = Region[{%s}];" % ",".join(str(200 + j) for j in range(nt))
        scale = 0.95 if fault("eps") else 1.0
        eps = "\n".join(f"  epsr[D{i}] = (Air ? 1. : {er * scale!r});" for i, (_, er) in enumerate(self.layers))
        volts = "\n".join(f"      {{ Region C{j}; Value V{j}; }}" for j in range(nt))
        defs = "DefineConstant[ " + ", ".join(f"V{j} = 0" for j in range(nt)) + " ];\n"
        (self.dir / "xs.pro").write_text(defs + PRO % dict(
            groups=groups, domtags=",".join(str(i + 1) for i in range(nl)), eps=eps, volts=volts))

    def energy(self, volts, air=False):
        nums = {f"V{j}": v for j, v in enumerate(volts)}
        nums["Air"] = 1.0 if air else 0.0
        getdp("xs.pro", self.msh.name, "Es", self.dir, numbers=nums)
        return read_scalar(self.dir / "W.txt")

    def cap_matrix(self, air=False):
        """Maxwell capacitance matrix [F/m] from field energies W = 1/2 V^T C V."""
        n = len(self.traces)
        C = np.zeros((n, n))
        unit = np.eye(n)
        for i in range(n):
            C[i, i] = 2 * self.energy(unit[i], air)
        for i in range(n):
            for j in range(i + 1, n):
                C[i, j] = C[j, i] = self.energy(unit[i] + unit[j], air) - (C[i, i] + C[j, j]) / 2
        return C

    def rlgc(self):
        """Return (L [H/m], C [F/m]) matrices; L from the air-filled capacitance."""
        C = self.cap_matrix(False)
        Ca = self.cap_matrix(True)
        L = np.linalg.inv(Ca) / C0 ** 2
        return L, C

    def single(self):
        """Z0 and effective permittivity of the first trace alone (others grounded)."""
        C = 2 * self.energy([1.0] + [0.0] * (len(self.traces) - 1), False)
        Ca = 2 * self.energy([1.0] + [0.0] * (len(self.traces) - 1), True)
        return 1.0 / (C0 * np.sqrt(C * Ca)), C / Ca
