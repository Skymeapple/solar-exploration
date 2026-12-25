"""Heat conduction on tensor-product meshes with GetDP: planar or axisymmetric, steady or transient.

Temperatures are rises above ambient. Geometry is a grid of rectangles, which is all a PCB
cross-section needs, so the mesh is written directly (quadrangles, graded where asked).
"""
import numpy as np

from .tools import fault, getdp, workdir


def graded(a, b, n, ratio=1.0):
    """n cells from a to b; ratio>1 makes cells grow geometrically from a towards b."""
    if abs(ratio - 1) < 1e-12:
        return np.linspace(a, b, n + 1)
    w = ratio ** (np.arange(n) / max(n - 1, 1))
    return a + (b - a) * np.concatenate([[0], np.cumsum(w)]) / w.sum()


def axis(breaks, cells, ratios=None):
    """Join graded segments between consecutive breakpoints."""
    out = [breaks[0]]
    for i in range(len(breaks) - 1):
        r = ratios[i] if ratios else 1.0
        seg = graded(breaks[i], breaks[i + 1], cells[i], abs(r))
        if r < 0:                                  # negative ratio: cells shrink towards the end
            seg = breaks[i] + breaks[i + 1] - seg[::-1]
        out.extend(seg[1:])
    return np.array(out)


class Grid:
    """Tensor grid; `region(xc, yc)` gives the material tag of a cell (0 = no element)."""

    def __init__(self, xs, ys, region):
        self.xs, self.ys = np.asarray(xs), np.asarray(ys)
        nx, ny = len(xs) - 1, len(ys) - 1
        xc, yc = (self.xs[:-1] + self.xs[1:]) / 2, (self.ys[:-1] + self.ys[1:]) / 2
        self.tag = np.array([[region(x, y) for y in yc] for x in xc], dtype=int)
        self.nx, self.ny = nx, ny
        self.edges = []                            # (physical tag, node a, node b)

    def nid(self, i, j):
        return i * (self.ny + 1) + j + 1

    def boundary(self, tag, side, lo=-np.inf, hi=np.inf, at=None):
        """Tag element edges on a line x=at ('x') or y=at ('y') between lo and hi (default: outer)."""
        if side in ("left", "right"):
            i = 0 if side == "left" else self.nx
            self._line("x", self.xs[i], lo, hi, tag)
        elif side in ("bottom", "top"):
            j = 0 if side == "bottom" else self.ny
            self._line("y", self.ys[j], lo, hi, tag)
        else:
            self._line(side, at, lo, hi, tag)

    def _line(self, ax, at, lo, hi, tag):
        e = 1e-12
        if ax == "x":
            i = int(np.argmin(abs(self.xs - at)))
            for j in range(self.ny):
                if self.ys[j] >= lo - e and self.ys[j + 1] <= hi + e:
                    self.edges.append((tag, self.nid(i, j), self.nid(i, j + 1)))
        else:
            j = int(np.argmin(abs(self.ys - at)))
            for i in range(self.nx):
                if self.xs[i] >= lo - e and self.xs[i + 1] <= hi + e:
                    self.edges.append((tag, self.nid(i, j), self.nid(i + 1, j)))

    def write(self, path):
        L = ["$MeshFormat", "2.2 0 8", "$EndMeshFormat", "$Nodes", str((self.nx + 1) * (self.ny + 1))]
        for i, x in enumerate(self.xs):
            for j, y in enumerate(self.ys):
                L.append(f"{self.nid(i, j)} {float(x)!r} {float(y)!r} 0")
        L.append("$EndNodes")
        el = [f"1 2 {t} {t} {a} {b}" for t, a, b in self.edges]
        for i in range(self.nx):
            for j in range(self.ny):
                t = self.tag[i, j]
                if t:
                    el.append(f"3 2 {t} {t} {self.nid(i, j)} {self.nid(i + 1, j)} "
                              f"{self.nid(i + 1, j + 1)} {self.nid(i, j + 1)}")
        L += ["$Elements", str(len(el))] + [f"{k + 1} {s}" for k, s in enumerate(el)] + ["$EndElements"]
        path.write_text("\n".join(L) + "\n")


class Grid3:
    """Tensor grid of hexahedra; `region(x, y, z)` gives the material tag (0 = no element)."""

    def __init__(self, xs, ys, zs, region):
        self.xs, self.ys, self.zs = map(np.asarray, (xs, ys, zs))
        self.n = (len(xs) - 1, len(ys) - 1, len(zs) - 1)
        c = [(a[:-1] + a[1:]) / 2 for a in (self.xs, self.ys, self.zs)]
        self.tag = np.array([[[region(x, y, z) for z in c[2]] for y in c[1]] for x in c[0]], dtype=int)
        self.faces = []

    def nid(self, i, j, k):
        return (i * (self.n[1] + 1) + j) * (self.n[2] + 1) + k + 1

    def face_z(self, tag, z, where=lambda x, y: True):
        """Tag the cell faces lying in the plane z (nearest grid plane) whose centres satisfy `where`."""
        k = int(np.argmin(abs(self.zs - z)))
        for i in range(self.n[0]):
            for j in range(self.n[1]):
                if where((self.xs[i] + self.xs[i + 1]) / 2, (self.ys[j] + self.ys[j + 1]) / 2):
                    self.faces.append((tag, self.nid(i, j, k), self.nid(i + 1, j, k),
                                       self.nid(i + 1, j + 1, k), self.nid(i, j + 1, k)))

    def write(self, path):
        nx, ny, nz = self.n
        L = ["$MeshFormat", "2.2 0 8", "$EndMeshFormat", "$Nodes", str((nx + 1) * (ny + 1) * (nz + 1))]
        for i, x in enumerate(self.xs):
            for j, y in enumerate(self.ys):
                for k, z in enumerate(self.zs):
                    L.append(f"{self.nid(i, j, k)} {float(x)!r} {float(y)!r} {float(z)!r}")
        L.append("$EndNodes")
        el = [f"3 2 {t} {t} {a} {b} {c} {d}" for t, a, b, c, d in self.faces]
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    t = self.tag[i, j, k]
                    if t:
                        n = self.nid
                        el.append(f"5 2 {t} {t} {n(i, j, k)} {n(i + 1, j, k)} {n(i + 1, j + 1, k)} {n(i, j + 1, k)} "
                                  f"{n(i, j, k + 1)} {n(i + 1, j, k + 1)} {n(i + 1, j + 1, k + 1)} {n(i, j + 1, k + 1)}")
        L += ["$Elements", str(len(el))] + [f"{k + 1} {s}" for k, s in enumerate(el)] + ["$EndElements"]
        path.write_text("\n".join(L) + "\n")


PRO = r"""
Group {
  Dom = Region[{%(dom)s}];
  Conv = Region[{%(conv)s}];
  Flux = Region[{%(flux)s}];
  Fix = Region[{%(fix)s}];
}
Function {
%(funcs)s
}
Constraint { { Name Temp; Case {
%(fixcases)s
} } }
%(initc)s
Jacobian {
  { Name Vol; Case { { Region All; Jacobian %(jvol)s; } } }
  { Name Sur; Case { { Region All; Jacobian %(jsur)s; } } }
}
Integration { { Name I1; Case { { Type Gauss; Case {
  { GeoElement Quadrangle; NumberOfPoints 4; } { GeoElement Line; NumberOfPoints 3; }
  { GeoElement Hexahedron; NumberOfPoints 6; } } } } } }
FunctionSpace {
  { Name H1; Type Form0;
    BasisFunction { { Name sn; NameOfCoef Tn; Function BF_Node; Support Region[{Dom, Conv, Flux, Fix}]; Entity NodesOf[All]; } }
    Constraint { { NameOfCoef Tn; EntityType NodesOf; NameOfConstraint Temp; }
%(initf)s }
  }
}
Formulation {
  { Name Th; Type FemEquation;
    Quantity { { Name T; Type Local; NameOfSpace H1; } }
    Equation {
      Galerkin { [ k[] * Dof{d T}, {d T} ]; In Dom; Jacobian Vol; Integration I1; }
      Galerkin { [ -q[], {T} ]; In Dom; Jacobian Vol; Integration I1; }
      Galerkin { [ -qT[] * Dof{T}, {T} ]; In Dom; Jacobian Vol; Integration I1; }
      Galerkin { [ h[] * Dof{T}, {T} ]; In Conv; Jacobian Sur; Integration I1; }
      Galerkin { [ -qs[], {T} ]; In Flux; Jacobian Sur; Integration I1; }
%(dt)s
    }
  }
}
Resolution {
  { Name Steady; System { { Name A; NameOfFormulation Th; } }
    Operation { Generate[A]; Solve[A]; PostOperation[Out]; } }
  { Name Transient; System { { Name A; NameOfFormulation Th; } }
    Operation { InitSolution[A];
      SaveSolution[A];
      TimeLoopTheta[0, %(tend)r, %(dtime)r, %(theta)r] { Generate[A]; Solve[A]; SaveSolution[A]; } } }
}
PostProcessing {
  { Name Th; NameOfFormulation Th;
    Quantity {
      { Name T; Value { Term { [ {T} ]; In Dom; Jacobian Vol; } } }
      { Name Qconv; Value { Integral { [ h[] * {T} ]; In Conv; Jacobian Sur; Integration I1; } } }
      { Name Qgen; Value { Integral { [ q[] + qT[] * {T} ]; In Dom; Jacobian Vol; Integration I1; } } }
      { Name Qy; Value { Integral { [ -CompY[ k[] * {d T} ] ]; In Dom; Jacobian Vol; Integration I1; } } }
    }
  }
}
PostOperation {
  { Name Out; NameOfPostProcessing Th; Operation {
      Print[ T, OnElementsOf Dom, Format Table, File "T.txt" ];
      Print[ Qconv[Conv], OnGlobal, Format Table, File "Qconv.txt" ];
      Print[ Qgen[Dom], OnGlobal, Format Table, File "Qgen.txt" ];
      Print[ Qy[Dom], OnGlobal, Format Table, File "Qy.txt" ];
  } }
  { Name Hist; NameOfPostProcessing Th; Operation {
%(probes)s
  } }
}
"""


class Thermal:
    """materials: {tag: dict(kx, ky, q=0, qT=0, rhoc=0)}; conv: {tag: h}; flux: {tag: W/m^2};
    fix: {tag: temperature rise}.  q_y is the volume integral of the upward heat flux."""

    def __init__(self, name, grid, materials, conv=None, flux=None, fix=None, axisym=False,
                 transient=None, probes=()):
        self.dir, self.grid, self.axisym = workdir(name), grid, axisym
        fl = lambda d: {t: float(v) for t, v in (d or {}).items()}
        conv, flux, fix = fl(conv), fl(flux), fl(fix)
        materials = {t: {k: float(v) for k, v in m.items()} for t, m in materials.items()}
        if fault("k"):
            materials = {t: dict(m, kx=1.1 * m["kx"], ky=1.1 * m["ky"]) for t, m in materials.items()}
        grid.write(self.dir / "m.msh")
        F = []
        for t, m in materials.items():
            # 2-D: (x, y) = (in-plane, through-thickness); 3-D: z is through-thickness ('ky')
            kd = (m["kx"], m["kx"], m["ky"]) if isinstance(grid, Grid3) else (m["kx"], m["ky"], m["kx"])
            F.append(f"  k[Region[{t}]] = TensorDiag[{kd[0]!r}, {kd[1]!r}, {kd[2]!r}];")
            F.append(f"  q[Region[{t}]] = {m.get('q', 0.0)!r};  qT[Region[{t}]] = {m.get('qT', 0.0)!r};"
                     f"  rhoc[Region[{t}]] = {m.get('rhoc', 0.0)!r};")
        for t, hv in conv.items():
            F.append(f"  h[Region[{t}]] = {hv!r};")
        for t, v in flux.items():
            F.append(f"  qs[Region[{t}]] = {v!r};")
        if not conv:
            F.append("  h[] = 0.;")
        if not flux:
            F.append("  qs[] = 0.;")
        tr = transient or dict(tend=1.0, dt=1.0, theta=1.0)
        probes = "\n".join(f'      Print[ T, OnPoint {{{x!r}, {y!r}, 0}}, Format TimeTable, File "probe{i}.txt" ];'
                           for i, (x, y) in enumerate(probes))
        lst = lambda d: ",".join(str(t) for t in d) if d else ""
        (self.dir / "th.pro").write_text(PRO % dict(
            dom=lst(materials), conv=lst(conv), flux=lst(flux), fix=lst(fix), funcs="\n".join(F),
            fixcases="\n".join(f"  {{ Region Region[{t}]; Value {v!r}; }}" for t, v in fix.items()),
            initc="Constraint { { Name Init; Type Init; Case { { Region Dom; Value 0.; } } } }" if transient else "",
            initf="                 { NameOfCoef Tn; EntityType NodesOf; NameOfConstraint Init; }" if transient else "",
            jvol="VolAxi" if axisym else "Vol", jsur="SurAxi" if axisym else "Sur",
            dt="      Galerkin { DtDof[ rhoc[] * Dof{T}, {T} ]; In Dom; Jacobian Vol; Integration I1; }"
            if transient else "", tend=tr["tend"], dtime=tr["dt"], theta=tr["theta"], probes=probes))
        self.nprobes = len(probes.splitlines())

    def solve(self):
        """Steady solution: nodal field as (x, y, T) arrays plus generated and convected power."""
        getdp("th.pro", "m.msh", "Steady", self.dir)
        pts = {}
        for line in (self.dir / "T.txt").read_text().splitlines():
            v = line.split()
            n = (len(v) - 5) // 4          # type, number, n*(x y z), three padding zeros, n values
            c = np.array(v[2:2 + 3 * n], float).reshape(n, 3)
            for xyz, t in zip(map(tuple, c), map(float, v[5 + 3 * n:])):
                pts[xyz] = t
        a = np.array([xyz + (t,) for xyz, t in pts.items()])
        if isinstance(self.grid, Grid3):
            rd = lambda f: float((self.dir / f).read_text().split()[-1])
            self.x, self.y, self.z, self.T = a.T
            self.q_conv, self.q_gen = rd("Qconv.txt"), rd("Qgen.txt")
            return self
        scale = 2 * np.pi if self.axisym else 1.0
        rd = lambda f: float((self.dir / f).read_text().split()[-1]) * scale
        self.x, self.y, self.T = a[:, 0], a[:, 1], a[:, 3]
        self.q_conv, self.q_gen, self.q_y = rd("Qconv.txt"), rd("Qgen.txt"), rd("Qy.txt")
        return self

    def at(self, x, y):
        i = np.argmin((self.x - x) ** 2 + (self.y - y) ** 2)
        return float(self.T[i])

    def profile_y(self, y, tol=1e-12):
        m = abs(self.y - y) < tol
        o = np.argsort(self.x[m])
        return self.x[m][o], self.T[m][o]

    def transient(self):
        for i in range(self.nprobes):
            (self.dir / f"probe{i}.txt").unlink(missing_ok=True)
        getdp("th.pro", "m.msh", "Transient", self.dir, post="Hist")
        out = []
        for i in range(self.nprobes):
            a = np.loadtxt(self.dir / f"probe{i}.txt")
            out.append((a[:, 1], a[:, -1]))      # columns: step, time, x, y, z, value
        return out
