"""03 - The Statue of Zeus at Olympia (Pheidias), Temple of Zeus, c. 430 BCE.

Built from research/03_statue_of_zeus.md. Origin = centre of the temple stylobate in plan,
Altis ground at z=0, stylobate top at z=SZ (=1.5, three-step krepis), +Y north, +X east.
Temple axis E-W, entrance east. Moment: early August, ~06:50 local solar time
(sun elevation 18.5 deg, azimuth 86 deg): the beam passes the east colonnade, the
pronaos and the bronze doors and lands on the oil pool in front of the statue.
Excluded as later: Nike of Paionios, Philippeion, Leonidaion, Echo Stoa, Metroon,
Nymphaeum, stadium tunnel. No Zanes (4th c.).
"""
import math, random
import numpy as np
import bpy, bmesh
import wonders as W
from wonders import Vector, Matrix

SUN_ELEV, SUN_AZ = 18.5, 86.0
RENDER = dict(exposure=0.0)
EXT_EXPOSURE = -0.25
INT_EXPOSURE = 1.2
INT_SPP = 2.0

# ---------------- temple dimensions ----------------
SZ = 1.5                        # stylobate top
HX, HY = 32.06, 13.84           # stylobate half extents (64.12 x 27.68)
COL_H = 10.43
SHAFT_H = 9.46                  # + echinus 0.52 + abacus 0.45
EN_A, EN_F, EN_C = 1.57, 1.75, 0.68
ARCH_Z0 = SZ + COL_H
FRIEZE_Z0 = ARCH_Z0 + EN_A
CORN_Z0 = FRIEZE_Z0 + EN_F
ENT_TOP = CORN_Z0 + EN_C        # 15.93
ROOF_HY = 14.45
ROOF_H = ROOF_HY * math.tan(math.radians(15))
FRONT_Y = [-12.35, -7.45, -2.48, 2.48, 7.45, 12.35]
FLANK_X = [-30.6 + i * 5.1 for i in range(13)]
ARCH_OX, ARCH_OY = 31.9, 13.62  # architrave outer faces
TYMP_X = 31.62                  # tympanum face (recessed)
CORN_OX, CORN_OY = 32.45, 14.3  # cornice outer faces
# cella (interior)
CX0, CX1 = -13.7, 15.0
CY = 6.65
WALL = 1.2
DOOR_W, DOOR_H = 4.7, 9.0
ANTA_X = 23.5
LOW_TOP, GAL_Z, UP_TOP, BEAM_Z, CEIL_Z = SZ + 5.8, SZ + 6.75, SZ + 12.15, SZ + 12.85, SZ + 13.4
INNER_Y = 3.95
INNER_X = [12.3 - i * 3.95 for i in range(7)]
# statue group
K = 7.4                         # colossal scale factor (human units -> metres)
P0 = Vector((-9.3, 0.0, SZ + 5.6))   # seat surface under the hip centre
BASE_X0, BASE_X1, BASE_Y, BASE_H = -13.2, -3.27, 3.325, 1.1
BZ = SZ + BASE_H
POOL_X0, POOL_X1, POOL_Y = -2.6, 3.6, 3.0


def U(x, y, z):
    return P0 + Vector((x, y, z)) * K


def UH(x, y, z):
    """Head-local coordinates (head set slightly back/up for an upright, un-hunched carriage)."""
    return U(x - 0.013, y, z + 0.005)


# ----------------------------------------------------------------------------
# small geometry helpers
# ----------------------------------------------------------------------------
I4 = Matrix.Identity(4)


class Acc:
    """Accumulate many primitives into one bmesh (one object, one material)."""

    def __init__(self):
        self.bm = bmesh.new()

    def box(self, size, loc, rot=None):
        m = Matrix.Translation(loc) @ (rot or I4) @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)

    def ell(self, c, r, rot=None, sub=2):
        m = Matrix.Translation(c) @ (rot or I4) @ Matrix.Diagonal((r[0], r[1], r[2], 1))
        bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=1.0, matrix=m)

    def uvs(self, c, r, rot=None, u=16, v=10):
        m = Matrix.Translation(c) @ (rot or I4) @ Matrix.Diagonal((r[0], r[1], r[2], 1))
        bmesh.ops.create_uvsphere(self.bm, u_segments=u, v_segments=v, radius=1.0, matrix=m)

    def cyl(self, p0, p1, r0, r1=None, segs=12):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        q = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        m = Matrix.Translation((p0 + p1) / 2) @ q
        bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segs, radius1=r0,
                              radius2=r0 if r1 is None else r1, depth=d.length, matrix=m)

    def tube(self, pts, radii, segs=8):
        W._tube(self.bm, pts, radii, segs)

    def quad(self, a, b, c, d):
        vs = [self.bm.verts.new(p) for p in (a, b, c, d)]
        self.bm.faces.new(vs)

    def tri(self, a, b, c):
        vs = [self.bm.verts.new(p) for p in (a, b, c)]
        self.bm.faces.new(vs)

    def obj(self, name, mat, smooth=False, coll=None):
        return W.bm_to_obj(name, self.bm, mat, collection=coll, smooth=smooth)


def loft(name, rings, mat, closed=False, solid=0.0, smooth=True, coll=None):
    bm = bmesh.new()
    R = [[bm.verts.new(tuple(p)) for p in ring] for ring in rings]
    n = len(R[0])
    for i in range(len(R) - 1):
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            bm.faces.new((R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k]))
    ob = W.bm_to_obj(name, bm, mat, collection=coll, smooth=smooth)
    if solid:
        md = ob.modifiers.new('sol', 'SOLIDIFY'); md.thickness = solid; md.offset = -1
    return ob


def wedge(name, p_lo, p_hi, width, mat, h0, h1):
    """Ramp along X from x=p_lo (height h0) to x=p_hi (height h1), centred y=0."""
    w = width / 2
    v = [(p_lo, -w, -0.3), (p_hi, -w, -0.3), (p_hi, w, -0.3), (p_lo, w, -0.3),
         (p_lo, -w, h0), (p_hi, -w, h1), (p_hi, w, h1), (p_lo, w, h0)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return W.obj_from_mesh(name, v, f, mat)


def gable_plate(name, x, half_w, h, mat, thick=0.06):
    v = [(x, -half_w, 0), (x, half_w, 0), (x, 0, h), (x - thick, -half_w, 0), (x - thick, half_w, 0), (x - thick, 0, h)]
    f = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    return W.obj_from_mesh(name, v, f, mat)


def principled(m):
    return [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]


# ----------------------------------------------------------------------------
# custom materials
# ----------------------------------------------------------------------------

def mat_himation(name):
    """Hammered gold drapery with glass/enamel inlays (lilies, small animals) as sparse spots."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    tc = n.new('ShaderNodeTexCoord')
    vor = n.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 2.2
    L.new(tc.outputs['Object'], vor.inputs['Vector'])
    sepc = n.new('ShaderNodeSeparateColor'); L.new(vor.outputs['Color'], sepc.inputs[0])
    lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.13
    L.new(vor.outputs['Distance'], lt.inputs[0])
    gt = n.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.45
    L.new(sepc.outputs[1], gt.inputs[0])
    msk = n.new('ShaderNodeMath'); msk.operation = 'MULTIPLY'
    L.new(lt.outputs[0], msk.inputs[0]); L.new(gt.outputs[0], msk.inputs[1])
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = W.hexc('#2E6DB0')
    e[1].position = 0.45; e[1].color = W.hexc('#3E8F5C')
    e3 = e.new(0.78); e3.color = W.hexc('#E8E2D0')
    L.new(sepc.outputs[0], ramp.inputs['Fac'])
    gold = W.hexc('#F2BE55')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    gmix = n.new('ShaderNodeMix'); gmix.data_type = 'RGBA'
    L.new(nz.outputs['Fac'], gmix.inputs['Factor'])
    gmix.inputs['A'].default_value = gold; gmix.inputs['B'].default_value = W.hexc('#D9A040')
    cmix = n.new('ShaderNodeMix'); cmix.data_type = 'RGBA'
    L.new(msk.outputs[0], cmix.inputs['Factor'])
    L.new(gmix.outputs['Result'], cmix.inputs['A']); L.new(ramp.outputs['Color'], cmix.inputs['B'])
    L.new(cmix.outputs['Result'], p.inputs['Base Color'])
    inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(msk.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], p.inputs['Metallic'])
    rr = n.new('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value = 0.33; rr.inputs['To Max'].default_value = 0.06
    L.new(msk.outputs[0], rr.inputs['Value']); L.new(rr.outputs['Result'], p.inputs['Roughness'])
    bn = n.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = 9.0; bn.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], bn.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.02
    L.new(bn.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], p.inputs['Normal'])
    W._finish_material(m, p.outputs[0], True)
    return m


def mat_bands(name, c1, c2, period=0.5, rough=0.6, axis='XY'):
    """Alternating painted bands (egg-and-dart / meander suggestion) along X+Y."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = rough
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'
    L.new(sep.outputs['X'], ad.inputs[0]); L.new(sep.outputs['Y'], ad.inputs[1])
    dv = n.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = period
    L.new(ad.outputs[0], dv.inputs[0])
    fr = n.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = 0.5
    L.new(dv.outputs[0], fr.inputs[0])
    st = n.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.25
    L.new(fr.outputs[0], st.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(st.outputs[0], mx.inputs['Factor'])
    mx.inputs['A'].default_value = W.hexc(c1); mx.inputs['B'].default_value = W.hexc(c2)
    L.new(mx.outputs['Result'], p.inputs['Base Color'])
    W._finish_material(m, p.outputs[0], True)
    return m


def mat_zband(name, c_low, c_high, z_split, rough=0.75, var=0.05):
    """Interior stucco wall: painted dado below z_split (object Z), cream above."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = rough
    tc = n.new('ShaderNodeTexCoord')
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = z_split
    L.new(sep.outputs['Z'], lt.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.2
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    hi = n.new('ShaderNodeMix'); hi.data_type = 'RGBA'
    L.new(nz.outputs['Fac'], hi.inputs['Factor'])
    hi.inputs['A'].default_value = W.hexc(c_high)
    hi.inputs['B'].default_value = tuple(c * (1 - var) for c in W.hexc(c_high)[:3]) + (1,)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(lt.outputs[0], mx.inputs['Factor'])
    L.new(hi.outputs['Result'], mx.inputs['A']); mx.inputs['B'].default_value = W.hexc(c_low)
    L.new(mx.outputs['Result'], p.inputs['Base Color'])
    W._finish_material(m, p.outputs[0], True)
    return m


def mat_coffer(name):
    """Painted wooden coffer panels: blue ground with small gold stars."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = 0.6
    tc = n.new('ShaderNodeTexCoord')
    vor = n.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 1.1
    L.new(tc.outputs['Object'], vor.inputs['Vector'])
    lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.09
    L.new(vor.outputs['Distance'], lt.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(lt.outputs[0], mx.inputs['Factor'])
    mx.inputs['A'].default_value = W.hexc('#1F3F7A'); mx.inputs['B'].default_value = W.hexc('#E2B04A')
    L.new(mx.outputs['Result'], p.inputs['Base Color'])
    L.new(lt.outputs[0], p.inputs['Metallic'])
    W._finish_material(m, p.outputs[0], True)
    return m


def mat_oil(name):
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = W.hexc('#17140C')
    p.inputs['Roughness'].default_value = 0.015
    p.inputs['IOR'].default_value = 1.47
    p.inputs['Specular IOR Level'].default_value = 0.6
    p.inputs['Specular Tint'].default_value = W.hexc('#E8D9A8')
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 0.8; nz.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['W'].default_value = 0; nz.inputs['W'].keyframe_insert('default_value', frame=0)
    nz.inputs['W'].default_value = 3; nz.inputs['W'].keyframe_insert('default_value', frame=1500)
    W._linear_fcurves(m.node_tree)
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.03; bp.inputs['Distance'].default_value = 0.01
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], p.inputs['Normal'])
    W._finish_material(m, p.outputs[0], True)
    return m


def mat_volume(name, density, anis=0.3, color='#FFF4E0'):
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes
    v = n.new('ShaderNodeVolumeScatter')
    v.inputs['Density'].default_value = density
    v.inputs['Anisotropy'].default_value = anis
    v.inputs['Color'].default_value = W.hexc(color)
    nt.links.new(v.outputs[0], n['Material Output'].inputs['Volume'])
    return m


def mat_smoke(name):
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    v = n.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = W.hexc('#B8B2A8')
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    fade = n.new('ShaderNodeMapRange')
    fade.inputs['From Min'].default_value = 0.0; fade.inputs['From Max'].default_value = 30.0
    fade.inputs['To Min'].default_value = 1.0; fade.inputs['To Max'].default_value = 0.0
    L.new(sep.outputs['Z'], fade.inputs['Value'])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.75
    mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 0.35
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    L.new(mr.outputs['Result'], mu.inputs[0]); L.new(fade.outputs['Result'], mu.inputs[1])
    L.new(mu.outputs[0], v.inputs['Density'])
    nt.links.new(v.outputs[0], n['Material Output'].inputs['Volume'])
    return m


# ----------------------------------------------------------------------------
# terrain
# ----------------------------------------------------------------------------

def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    # Altis: flat precinct
    m_alt = (1 - W.smoothstep(100, 170, np.abs(X - 15))) * (1 - W.smoothstep(105, 165, np.abs(Y - 35)))
    rough = 0.05 * W.fbm(X, Y, 0.08, 3, seed=1)
    roll = 3.0 + 5.5 * W.fbm(X, Y, 0.005, 4, seed=4) + 2.0 * W.fbm(X, Y, 0.02, 3, seed=6)
    # Kronos hill (pine-clad cone, ~60 m above the Altis) to the north
    d = ((X + 5) / 150.0) ** 2 + ((Y - 300) / 125.0) ** 2
    kronos = 62 * np.exp(-d ** 1.25)
    # wider hills north, and across the Alpheios to the south
    north = W.smoothstep(380, 1000, Y) * (55 + 35 * W.fbm(X, Y, 0.0025, 4, seed=2))
    south = W.smoothstep(-700, -1200, Y) * (80 + 45 * W.fbm(X, Y, 0.0025, 4, seed=3))
    westh = W.smoothstep(-450, -1100, X) * (40 + 25 * W.fbm(X, Y, 0.003, 3, seed=5)) * W.smoothstep(-650, -350, Y)
    easth = W.smoothstep(600, 1400, X) * (35 + 25 * W.fbm(X, Y, 0.003, 3, seed=8)) * W.smoothstep(-650, -350, Y)
    # stadium embankments (5th c. Stadium III) east of the Altis
    stad = W.smoothstep(150, 175, X) * (1 - W.smoothstep(380, 405, X))
    emb = 5.0 * (np.exp(-((Y - 92) / 9.0) ** 2) + np.exp(-((Y - 140) / 9.0) ** 2)) * stad
    z = rough + (1 - m_alt) * (roll + north + south + westh + easth + emb) + kronos * (1 - 0.85 * m_alt)
    # Alpheios channel (meandering, ~400 m south) and Kladeos (west side)
    yc = -420 + 45 * np.sin(X / 320.0) + 20 * np.sin(X / 97.0)
    z = z - 6.5 * np.exp(-((Y - yc) / 60.0) ** 2) * (1 - m_alt)
    xc = -205 + 14 * np.sin(Y / 80.0)
    kl = 7.0 * np.exp(-((X - xc) / 13.0) ** 2) * (1 - W.smoothstep(150, 260, Y))
    z = z - kl
    # floodplain: keep the low valley gently flat near the river
    return z


WATER_Z = -2.6


# ----------------------------------------------------------------------------
# figures (small statues: Nike, Graces, pediment groups, reliefs, votives)
# ----------------------------------------------------------------------------
FJ = {
    'pelvis': (0, 0, 0.95), 'chest': (0, 0, 1.28), 'neck': (0, 0, 1.47), 'head': (0.01, 0, 1.6),
    'crown': (0, 0, 1.68), 'shL': (0, 0.19, 1.42), 'shR': (0, -0.19, 1.42),
    'elL': (0, 0.24, 1.14), 'elR': (0, -0.24, 1.14), 'haL': (0.05, 0.25, 0.88), 'haR': (0.05, -0.25, 0.88),
    'hipL': (0, 0.09, 0.92), 'hipR': (0, -0.09, 0.92), 'knL': (0.01, 0.1, 0.5), 'knR': (0.01, -0.1, 0.5),
    'anL': (0, 0.1, 0.08), 'anR': (0, -0.1, 0.08), 'toL': (0.12, 0.1, 0.02), 'toR': (0.12, -0.1, 0.02)}
FR = {'pelvis': (0.11, 0.14), 'chest': (0.11, 0.155), 'neck': 0.055, 'head': 0.088, 'crown': 0.078,
      'shL': 0.06, 'shR': 0.06, 'elL': 0.042, 'elR': 0.042, 'haL': 0.036, 'haR': 0.036,
      'hipL': 0.08, 'hipR': 0.08, 'knL': 0.056, 'knR': 0.056, 'anL': 0.04, 'anR': 0.04, 'toL': 0.035, 'toR': 0.035}
FE = [('pelvis', 'chest'), ('chest', 'neck'), ('neck', 'head'), ('head', 'crown'), ('chest', 'shL'), ('shL', 'elL'),
      ('elL', 'haL'), ('chest', 'shR'), ('shR', 'elR'), ('elR', 'haR'), ('pelvis', 'hipL'), ('hipL', 'knL'),
      ('knL', 'anL'), ('anL', 'toL'), ('pelvis', 'hipR'), ('hipR', 'knR'), ('knR', 'anR'), ('anR', 'toR')]

POSES = {
    'stand': {},
    'stride': {'knL': (0.15, 0.1, 0.5), 'anL': (0.22, 0.1, 0.08), 'toL': (0.34, 0.1, 0.02),
               'knR': (-0.06, -0.1, 0.5), 'anR': (-0.2, -0.1, 0.12), 'toR': (-0.09, -0.1, 0.02)},
    'arms_up': {'elL': (0.02, 0.33, 1.6), 'haL': (0.06, 0.3, 1.86), 'elR': (0.02, -0.33, 1.6), 'haR': (0.06, -0.3, 1.86)},
    'offer': {'elR': (0.16, -0.22, 1.22), 'haR': (0.42, -0.2, 1.32), 'elL': (0.05, 0.3, 1.2), 'haL': (0.2, 0.35, 1.05)},
    'fight': {'elR': (0.0, -0.33, 1.55), 'haR': (0.15, -0.3, 1.8), 'elL': (0.2, 0.25, 1.3), 'haL': (0.45, 0.25, 1.35),
              'knL': (0.25, 0.1, 0.52), 'anL': (0.3, 0.1, 0.08), 'toL': (0.42, 0.1, 0.02),
              'knR': (-0.12, -0.1, 0.5), 'anR': (-0.3, -0.1, 0.12), 'toR': (-0.2, -0.1, 0.02)},
    'kneel': {'pelvis': (0, 0, 0.55), 'chest': (0.02, 0, 0.88), 'neck': (0.03, 0, 1.07), 'head': (0.05, 0, 1.2),
              'crown': (0.04, 0, 1.28), 'shL': (0.02, 0.19, 1.02), 'shR': (0.02, -0.19, 1.02),
              'elL': (0.1, 0.24, 0.78), 'elR': (0.12, -0.22, 0.78), 'haL': (0.32, 0.22, 0.8), 'haR': (0.34, -0.2, 0.82),
              'hipL': (0, 0.09, 0.52), 'hipR': (0, -0.09, 0.52), 'knL': (0.42, 0.1, 0.5), 'anL': (0.45, 0.1, 0.08),
              'toL': (0.57, 0.1, 0.02), 'knR': (0.05, -0.1, 0.06), 'anR': (-0.38, -0.1, 0.08), 'toR': (-0.46, -0.1, 0.03)},
    'seated': {'pelvis': (0, 0, 0.22), 'chest': (0.01, 0, 0.56), 'neck': (0.02, 0, 0.75), 'head': (0.04, 0, 0.88),
               'crown': (0.03, 0, 0.96), 'shL': (0.01, 0.19, 0.7), 'shR': (0.01, -0.19, 0.7),
               'elL': (0.12, 0.24, 0.48), 'elR': (0.12, -0.24, 0.48), 'haL': (0.3, 0.14, 0.52), 'haR': (0.3, -0.14, 0.52),
               'hipL': (0, 0.09, 0.2), 'hipR': (0, -0.09, 0.2), 'knL': (0.38, 0.1, 0.45), 'anL': (0.48, 0.1, 0.06),
               'toL': (0.6, 0.1, 0.02), 'knR': (0.38, -0.1, 0.42), 'anR': (0.5, -0.1, 0.06), 'toR': (0.62, -0.1, 0.02)},
    'recline': {'pelvis': (0, 0, 0.24), 'chest': (0.33, 0, 0.42), 'neck': (0.5, 0, 0.56), 'head': (0.6, 0, 0.66),
                'crown': (0.68, 0, 0.72), 'shL': (0.45, 0.17, 0.52), 'shR': (0.42, -0.17, 0.45),
                'elL': (0.25, 0.25, 0.5), 'elR': (0.38, -0.22, 0.13), 'haL': (0.05, 0.25, 0.42), 'haR': (0.55, -0.22, 0.06),
                'hipL': (0, 0.09, 0.22), 'hipR': (0, -0.09, 0.2), 'knL': (-0.4, 0.14, 0.3), 'anL': (-0.8, 0.12, 0.1),
                'toL': (-0.9, 0.12, 0.16), 'knR': (-0.42, -0.08, 0.12), 'anR': (-0.83, -0.1, 0.06), 'toR': (-0.92, -0.1, 0.12)},
}


def figure(name, h, mat, pose='stand', robe=None, wings=None, subdiv=1, mat2=None):
    """Small statue (front +X) built at the origin, joined into one object (feet on z=0)."""
    J = dict(FJ); J.update(POSES[pose])
    s = h / 1.7
    keys = list(J.keys())
    verts = [tuple(c * s for c in J[k]) for k in keys]
    edges = [(keys.index(a), keys.index(b)) for a, b in FE]
    radii = [tuple(r * s for r in FR[k]) if isinstance(FR[k], tuple) else FR[k] * s for k in keys]
    parts = [W.skeleton_statue(name + '_b', verts, edges, radii, mat, subdiv=subdiv)]
    if robe is not None and pose in ('stand', 'arms_up', 'offer', 'stride', 'fight'):
        rm = mat2 or mat
        prof = [(0.12 * s, 1.36 * s), (0.17 * s, 1.25 * s), (0.135 * s, 1.0 * s), (0.18 * s, 0.6 * s),
                (0.24 * s, 0.2 * s), (0.27 * s, 0.03 * s)]
        if robe == 'short':
            prof = prof[:4] + [(0.2 * s, 0.55 * s)]
        sk = W.lathe(name + '_robe', prof, segs=16, mat=rm)
        sk.scale = (0.8, 1.0, 1.0)
        parts.append(sk)
    if wings:
        a = Acc()
        for sd in (-1, 1):
            root_ = Vector((-0.07 * s, sd * 0.07 * s, 1.36 * s))
            # wing: shoulder -> wrist arc, then a fan of long feathers sweeping down/back
            arm = [root_, root_ + Vector((-0.15 * s, sd * 0.2 * s, 0.22 * s)), root_ + Vector((-0.3 * s, sd * 0.3 * s, 0.5 * s))]
            for f in range(13):
                t = f / 12
                base = arm[1].lerp(arm[2], t) if t > 0.3 else arm[0].lerp(arm[1], t / 0.3)
                L_ = (0.35 + 0.45 * (1 - abs(t - 0.6))) * s
                dirv = Vector((-0.55, sd * 0.25, -1.0 + 1.3 * t)).normalized()
                side = Vector((0.6, sd * 0.2, 0.3)).normalized() * 0.11 * s
                tip = base + dirv * L_
                a.quad(base - side, base + side, tip + side * 0.55, tip - side * 0.25)
            a.tube(arm, [0.035 * s, 0.03 * s, 0.02 * s], 6)
        wo = a.obj(name + '_w', mat2 or mat, smooth=True)
        sol = wo.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.02 * s
        parts.append(wo)
    return W.join(parts, name)


def horse(name, mat, s=1.0, rear=False):
    """Horse (front +X), hooves on z=0. s=1 -> ~1.55 m at withers."""
    J = [(-0.75, 0, 1.25), (-0.45, 0, 1.32), (0.0, 0, 1.28), (0.45, 0, 1.38), (0.72, 0, 1.78), (0.92, 0, 1.75), (1.12, 0, 1.45),
         (0.45, 0.17, 1.15), (0.48, 0.17, 0.6), (0.48, 0.17, 0.05), (0.45, -0.17, 1.15), (0.5, -0.17, 0.6), (0.5, -0.17, 0.05),
         (-0.45, 0.17, 1.15), (-0.6, 0.17, 0.55), (-0.5, 0.17, 0.05), (-0.45, -0.17, 1.15), (-0.6, -0.17, 0.55), (-0.5, -0.17, 0.05),
         (-0.95, 0, 0.7)]
    if rear:
        J[9] = (0.75, 0.17, 0.75); J[8] = (0.65, 0.17, 0.95); J[12] = (0.8, -0.17, 0.8); J[11] = (0.7, -0.17, 1.0)
    E = [(2, 1), (1, 0), (2, 3), (3, 4), (4, 5), (5, 6), (3, 7), (7, 8), (8, 9), (3, 10), (10, 11), (11, 12),
         (1, 13), (13, 14), (14, 15), (1, 16), (16, 17), (17, 18), (0, 19)]
    R = [0.2, 0.3, (0.3, 0.27), 0.28, 0.13, 0.12, 0.07, 0.1, 0.06, 0.05, 0.1, 0.06, 0.05, 0.13, 0.07, 0.05, 0.13, 0.07, 0.05, 0.05]
    order = [2] + [i for i in range(len(J)) if i != 2]
    J2 = [tuple(c * s for c in J[i]) for i in order]
    R2 = [tuple(r * s for r in R[i]) if isinstance(R[i], tuple) else R[i] * s for i in order]
    E2 = [(order.index(a), order.index(b)) for a, b in E]
    return W.skeleton_statue(name, J2, E2, R2, mat, subdiv=1)


def lion(name, mat, s=1.0, couchant=True):
    """Lion (front +X), ~1.0 m long at s=1; couchant = lying with forepaws extended."""
    if couchant:
        J = [(0, 0, 0.28), (-0.35, 0, 0.25), (0.28, 0, 0.36), (0.42, 0, 0.42), (0.55, 0, 0.38),
             (0.3, 0.12, 0.12), (0.62, 0.12, 0.05), (0.3, -0.12, 0.12), (0.62, -0.12, 0.05),
             (-0.3, 0.14, 0.12), (-0.05, 0.14, 0.05), (-0.3, -0.14, 0.12), (-0.05, -0.14, 0.05), (-0.65, 0.1, 0.05)]
        E = [(0, 1), (0, 2), (2, 3), (3, 4), (2, 5), (5, 6), (2, 7), (7, 8), (1, 9), (9, 10), (1, 11), (11, 12), (1, 13)]
        R = [0.2, 0.18, 0.22, 0.17, 0.09, 0.07, 0.05, 0.07, 0.05, 0.1, 0.05, 0.1, 0.05, 0.03]
    else:
        J = [(0, 0, 0.55), (-0.35, 0, 0.55), (0.3, 0, 0.62), (0.45, 0, 0.78), (0.6, 0, 0.72),
             (0.32, 0.12, 0.35), (0.34, 0.12, 0.03), (0.32, -0.12, 0.35), (0.34, -0.12, 0.03),
             (-0.35, 0.13, 0.3), (-0.4, 0.13, 0.03), (-0.35, -0.13, 0.3), (-0.4, -0.13, 0.03), (-0.6, 0, 0.7)]
        E = [(0, 1), (0, 2), (2, 3), (3, 4), (2, 5), (5, 6), (2, 7), (7, 8), (1, 9), (9, 10), (1, 11), (11, 12), (1, 13)]
        R = [0.18, 0.16, 0.2, 0.17, 0.09, 0.07, 0.045, 0.07, 0.045, 0.09, 0.045, 0.09, 0.045, 0.03]
    J = [tuple(c * s for c in j) for j in J]
    R = [r * s for r in R]
    return W.skeleton_statue(name, J, E, R, mat, subdiv=1)


def eagle(name, mat, s=1.0, mat_eye=None):
    """Eagle with half-raised wings perched on a sceptre (feet at z=0, front +X)."""
    a = Acc()
    a.ell((0, 0, 0.32 * s), (0.16 * s, 0.13 * s, 0.26 * s), Matrix.Rotation(-0.3, 4, 'Y'))
    a.ell((0.09 * s, 0, 0.6 * s), (0.08 * s, 0.07 * s, 0.075 * s))
    a.cyl((0.15 * s, 0, 0.6 * s), (0.25 * s, 0, 0.56 * s), 0.035 * s, 0.008 * s, 8)
    a.ell((-0.2 * s, 0, 0.12 * s), (0.18 * s, 0.09 * s, 0.03 * s), Matrix.Rotation(0.6, 4, 'Y'))
    for sd in (-1, 1):
        b = Vector((-0.02 * s, sd * 0.1 * s, 0.48 * s))
        pts = [b, b + Vector((-0.15 * s, sd * 0.35 * s, 0.28 * s)), b + Vector((-0.25 * s, sd * 0.62 * s, 0.42 * s)),
               b + Vector((-0.35 * s, sd * 0.6 * s, 0.1 * s)), b + Vector((-0.3 * s, sd * 0.25 * s, -0.3 * s))]
        a.tri(pts[0], pts[1], pts[4]); a.tri(pts[1], pts[2], pts[3]); a.tri(pts[1], pts[3], pts[4])
        for f in range(5):
            t = f / 4
            q = pts[2].lerp(pts[3], t)
            a.cyl(q, q + Vector((-0.12 * s, sd * 0.06 * s, -0.08 * s)), 0.025 * s, 0.005 * s, 5)
        a.cyl((0.0, sd * 0.05 * s, 0.1 * s), (0.04 * s, sd * 0.05 * s, 0.0), 0.025 * s, 0.02 * s, 6)
    o = a.obj(name, mat, smooth=True)
    sol = o.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.02 * s
    return o


def tripod_cauldron(name, mat, s=1.0):
    a = Acc()
    a.uvs((0, 0, 1.2 * s), (0.55 * s, 0.55 * s, 0.38 * s), u=16, v=8)
    for k in range(3):
        th = 2 * math.pi * k / 3
        a.cyl((math.cos(th) * 0.45 * s, math.sin(th) * 0.45 * s, 1.1 * s), (math.cos(th) * 0.55 * s, math.sin(th) * 0.55 * s, 0), 0.05 * s, 0.04 * s, 6)
        a.cyl((math.cos(th) * 0.35 * s, math.sin(th) * 0.35 * s, 1.5 * s), (math.cos(th) * 0.35 * s, math.sin(th) * 0.35 * s, 1.9 * s), 0.04 * s, 0.04 * s, 6)
        a.uvs((math.cos(th) * 0.35 * s, math.sin(th) * 0.35 * s, 1.95 * s), (0.16 * s, 0.03 * s, 0.16 * s),
              Matrix.Rotation(th, 4, 'Z'), u=10, v=6)
    return a.obj(name, mat, smooth=True)


# ----------------------------------------------------------------------------
# Doric column template
# ----------------------------------------------------------------------------

def doric_column(name, mat, cap_mat=None):
    shaft = W.column_mesh(name + '_shaft', SHAFT_H, 1.125, 0.87, flutes=20, flute_depth=0.045, segs_per_flute=4,
                          rings=14, entasis=0.006, mat=mat, arris=True)
    ech = W.lathe(name + '_ech', [(0.86, 0), (0.9, 0.05), (0.87, 0.09), (0.92, 0.13), (0.88, 0.16), (1.0, 0.22),
                                   (1.16, 0.33), (1.29, 0.45), (1.33, 0.52)], segs=40, mat=cap_mat or mat)
    ech.location.z = SHAFT_H
    ab = W.box(name + '_ab', (2.72, 2.72, 0.45), (0, 0, SHAFT_H + 0.52 + 0.225), cap_mat or mat)
    return W.join([shaft, ech, ab], name)


# ----------------------------------------------------------------------------
# the temple of Zeus
# ----------------------------------------------------------------------------

def build_temple(M):
    st, marble = M['stucco'], M['marble']
    col = W.coll('Temple')
    # krepis: three steps + stylobate, foundations below ground
    W.box('Euthynteria', (2 * HX + 3.4, 2 * HY + 3.4, 0.6), (0, 0, -0.25), M['stone'])
    for i, (ex, z) in enumerate([(1.0, 0.25), (0.5, 0.75), (0.0, 1.25)]):
        W.box('Step%d' % i, (2 * (HX + ex), 2 * (HY + ex), 0.5), (0, 0, z), st)
    wedge('Ramp', HX + 0.9, HX + 13.5, 6.0, M['stone'], SZ, 0.0)
    # floors
    W.box('CellaFloor', (CX1 - CX0, 2 * CY, 0.04), ((CX0 + CX1) / 2, 0, SZ + 0.0), M['floor'])

    # peristyle (instanced column template)
    tmpl = doric_column('DoricColumn', st, M['stucco_cap'])
    W.hide_template(tmpl)
    pos = set()
    for y in FRONT_Y:
        pos.add((FLANK_X[0], y)); pos.add((FLANK_X[-1], y))
    for x in FLANK_X:
        pos.add((x, FRONT_Y[0])); pos.add((x, FRONT_Y[-1]))
    for (x, y) in sorted(pos):
        W.instance(tmpl, (x, y, SZ), (0, 0, random.uniform(0, 0.3)), 1.0, col)
    # pronaos / opisthodomos: distyle in antis
    for xs in (ANTA_X - 0.6, -(ANTA_X - 0.6)):
        for y in (-2.62, 2.62):
            W.instance(tmpl, (xs, y, SZ), (0, 0, 0), (0.9, 0.9, 1.0), col)

    # entablature ring: architrave, frieze, cornice
    def ring(name, ox, oy, ix, iy, z0, z1, mat):
        h = z1 - z0; zc = (z0 + z1) / 2
        W.box(name + 'E', (ox - ix, 2 * oy, h), ((ox + ix) / 2, 0, zc), mat)
        W.box(name + 'W', (ox - ix, 2 * oy, h), (-(ox + ix) / 2, 0, zc), mat)
        W.box(name + 'N', (2 * ix, oy - iy, h), (0, (oy + iy) / 2, zc), mat)
        W.box(name + 'S', (2 * ix, oy - iy, h), (0, -(oy + iy) / 2, zc), mat)
    ring('Architrave', ARCH_OX, ARCH_OY, ARCH_OX - 2.3, ARCH_OY - 2.3, ARCH_Z0, FRIEZE_Z0 - 0.18, st)
    ring('Taenia', ARCH_OX + 0.06, ARCH_OY + 0.06, ARCH_OX - 2.3, ARCH_OY - 2.3, FRIEZE_Z0 - 0.18, FRIEZE_Z0, M['red'])
    ring('Frieze', ARCH_OX - 0.12, ARCH_OY - 0.12, ARCH_OX - 2.3, ARCH_OY - 2.3, FRIEZE_Z0, CORN_Z0, st)
    ring('Geison', CORN_OX, CORN_OY, ARCH_OX - 2.3, ARCH_OY - 2.3, CORN_Z0 + 0.12, ENT_TOP - 0.18, st)
    ring('GeisonSoffit', CORN_OX - 0.02, CORN_OY - 0.02, ARCH_OX - 2.3, ARCH_OY - 2.3, CORN_Z0, CORN_Z0 + 0.12, M['blue'])
    ring('Cymation', CORN_OX + 0.04, CORN_OY + 0.04, ARCH_OX - 2.3, ARCH_OY - 2.3, ENT_TOP - 0.18, ENT_TOP, M['eggdart'])

    # triglyphs (blue-black, 3 glyphs) + regulae with guttae (red) under them
    tg = Acc(); rg = Acc(); mut = Acc()
    tw, th = 0.95, EN_F
    def triglyph(c, axis, out):
        # c = position along the face, out = outward normal sign; axis 'X' = east/west face (varies in y)
        for g in range(3):
            off = (g - 1) * 0.33
            if axis == 'X':
                x = out * (ARCH_OX - 0.12 + 0.05); y = c + off
                tg.box((0.12, 0.22, th), (x, y, FRIEZE_Z0 + th / 2))
                rg.box((0.08, 0.95 / 3 * 0.9, 0.08), (out * (ARCH_OX + 0.04), c + off, FRIEZE_Z0 - 0.26))
            else:
                y = out * (ARCH_OY - 0.12 + 0.05); x = c + off
                tg.box((0.22, 0.12, th), (x, y, FRIEZE_Z0 + th / 2))
                rg.box((0.95 / 3 * 0.9, 0.08, 0.08), (c + off, out * (ARCH_OY + 0.04), FRIEZE_Z0 - 0.26))
        if axis == 'X':
            tg.box((0.06, tw, 0.12), (out * (ARCH_OX - 0.12 + 0.03), c, CORN_Z0 - 0.06))
            mut.box((0.5, tw, 0.08), (out * (CORN_OX - 0.35), c, CORN_Z0 + 0.04))
        else:
            tg.box((tw, 0.06, 0.12), (c, out * (ARCH_OY - 0.12 + 0.03), CORN_Z0 - 0.06))
            mut.box((tw, 0.5, 0.08), (c, out * (CORN_OY - 0.35), CORN_Z0 + 0.04))
    nf = 11
    for i in range(nf):
        c = -ARCH_OY + 0.12 + tw / 2 + i * (2 * (ARCH_OY - 0.12) - tw) / (nf - 1)
        triglyph(c, 'X', 1); triglyph(c, 'X', -1)
    nl = 25
    for i in range(nl):
        c = -ARCH_OX + 0.12 + tw / 2 + i * (2 * (ARCH_OX - 0.12) - tw) / (nl - 1)
        triglyph(c, 'Y', 1); triglyph(c, 'Y', -1)
    tg.obj('Triglyphs', M['triglyph'], coll=col)
    rg.obj('Regulae', M['red'], coll=col)
    mut.obj('Mutules', M['blue'], coll=col)

    # cella walls (interior faces at +-CY; east wall with the great door)
    wz0, wz1 = SZ, ENT_TOP - 0.05
    hz = (wz0 + wz1) / 2; hh = wz1 - wz0
    for sd in (-1, 1):
        W.box('CellaWall%d' % sd, (2 * ANTA_X, WALL, hh), (0, sd * (CY + WALL / 2), hz), M['wall'])
    W.box('WestWall', (WALL, 2 * CY, hh), (CX0 - WALL / 2, 0, hz), M['wall'])
    # east wall pieces around the door
    sidew = CY - DOOR_W / 2
    for sd in (-1, 1):
        W.box('EastWall%d' % sd, (WALL, sidew, hh), (CX1 + WALL / 2, sd * (DOOR_W / 2 + sidew / 2), hz), M['wall'])
    W.box('EastLintel', (WALL, DOOR_W, wz1 - (SZ + DOOR_H)), (CX1 + WALL / 2, 0, (wz1 + SZ + DOOR_H) / 2), M['wall'])
    # door frame moulding (painted) and bronze door leaves opened inward
    fr = Acc()
    for sd in (-1, 1):
        fr.box((0.25, 0.35, DOOR_H + 0.35), (CX1 + WALL + 0.1, sd * (DOOR_W / 2 + 0.17), SZ + (DOOR_H + 0.35) / 2))
    fr.box((0.3, DOOR_W + 1.0, 0.45), (CX1 + WALL + 0.12, 0, SZ + DOOR_H + 0.4))
    fr.obj('DoorFrame', M['ochre'], coll=col)
    for sd in (-1, 1):
        lw = DOOR_W / 2
        d = W.box('DoorLeaf%d' % sd, (lw, 0.14, DOOR_H - 0.05), (CX1 - lw / 2 - 0.05, sd * (DOOR_W / 2 + 0.1), SZ + DOOR_H / 2), M['bronze'])
        st_ = Acc()
        for k in range(5):
            st_.box((lw - 0.2, 0.2, 0.12), (CX1 - lw / 2 - 0.05, sd * (DOOR_W / 2 + 0.1), SZ + 0.8 + k * 1.9))
        st_.obj('DoorBands%d' % sd, M['bronze_dark'], coll=col)
    # opisthodomos back wall (closed) and pronaos ceiling level entablature over the distyle
    for xs in (ANTA_X - 0.6, -(ANTA_X - 0.6)):
        W.box('InAntisArch', (2.0, 2 * (CY + WALL), 1.6), (xs, 0, ARCH_Z0 + 0.8), st)
        W.box('InAntisFrieze', (1.8, 2 * (CY + WALL), ENT_TOP - 0.05 - (ARCH_Z0 + 1.6)), (xs, 0, (ARCH_Z0 + 1.6 + ENT_TOP - 0.05) / 2), st)
    # pteron/pronaos ceiling slab (covers everything under the roof)
    W.box('PteronCeiling', (2 * (ARCH_OX - 0.3), 2 * (ARCH_OY - 0.3), 0.7), (0, 0, ENT_TOP - 0.4), M['ceiling_wood'])

    # roof: body prism + marble tile slabs + cover tiles + ridge
    W.prism_x('RoofBody', 2 * TYMP_X, 2 * ROOF_HY, ROOF_H, (0, 0, ENT_TOP), st)
    for sx in (-1, 1):
        gp = gable_plate('Tympanum%d' % sx, sx * (TYMP_X + 0.03) if sx > 0 else -(TYMP_X - 0.03), ROOF_HY - 0.2, ROOF_H - 0.15, M['blue'])
        gp.location.z = ENT_TOP
    rl = 2 * (CORN_OX + 0.15)
    slope_len = math.hypot(ROOF_HY + 0.4, ROOF_H)
    ang = math.atan2(ROOF_H, ROOF_HY)
    tiles = Acc(); covers = Acc()
    for sd in (-1, 1):
        rot = Matrix.Rotation(-sd * ang, 4, 'X')
        cy = sd * (ROOF_HY + 0.4) / 2; cz = ENT_TOP + ROOF_H / 2 + 0.12
        cy -= sd * 0.2
        tiles.box((rl, slope_len, 0.22), (0, cy, cz), rot)
        n = int(rl / 0.68)
        for i in range(n):
            x = -rl / 2 + (i + 0.5) * rl / n
            covers.box((0.2, slope_len, 0.16), (x, cy, cz + 0.17 / math.cos(ang)), rot)
    tiles.box((rl, 0.5, 0.3), (0, 0, ENT_TOP + ROOF_H + 0.25))
    tiles.obj('RoofTiles', M['tile'], coll=col)
    covers.obj('CoverTiles', M['tile'], coll=col)
    # raking cornice on both gables
    rk = Acc(); rkp = Acc()
    for sx in (-1, 1):
        for sd in (-1, 1):
            rot = Matrix.Rotation(-sd * ang, 4, 'X')
            L_ = math.hypot(ROOF_HY + 0.3, ROOF_H)
            c = Vector((sx * (CORN_OX - 0.45), sd * (ROOF_HY + 0.3) / 2, ENT_TOP + ROOF_H / 2 - 0.1))
            rk.box((1.0, L_, 0.6), c, rot)
            rkp.box((1.06, L_, 0.18), c + Vector((sx * 0.03, 0, 0.34)), rot)
    rk.obj('RakingCornice', st, coll=col)
    rkp.obj('RakingSima', M['eggdart'], coll=col)
    # sima with lion-head waterspouts along the flanks
    lh = Acc()
    for sd in (-1, 1):
        for x in np.arange(-30.6, 30.7, 2.55):
            lh.ell((x, sd * (CORN_OY + 0.12), ENT_TOP - 0.05), (0.16, 0.16, 0.15), sub=1)
            lh.cyl((x, sd * (CORN_OY + 0.12), ENT_TOP - 0.08), (x, sd * (CORN_OY + 0.4), ENT_TOP - 0.12), 0.05, 0.04, 6)
    lh.obj('LionSpouts', M['marble'], coll=col)

    # acroteria: gilt-bronze Nike at each apex, gilt tripod-cauldrons at the corners
    nike_a = figure('AcroNike', 2.6, M['gold_bronze'], pose='arms_up', robe='long', wings=True)
    W.hide_template(nike_a)
    for sx in (-1, 1):
        W.box('AcroBase%d' % sx, (1.0, 1.4, 0.5), (sx * (CORN_OX - 0.5), 0, ENT_TOP + ROOF_H + 0.5), st)
        W.instance(nike_a, (sx * (CORN_OX - 0.5), 0, ENT_TOP + ROOF_H + 0.75), (0, 0, 0 if sx > 0 else math.pi), 1.0, col)
        for sd in (-1, 1):
            W.box('AcroCornerBase', (1.3, 1.3, 0.35), (sx * (CORN_OX - 0.6), sd * (CORN_OY - 0.6), ENT_TOP + 0.17), st)
            tc = tripod_cauldron('Tripod', M['gold_bronze'], 1.0)
            tc.location = (sx * (CORN_OX - 0.6), sd * (CORN_OY - 0.6), ENT_TOP + 0.35)
    # Spartan gold shield (after Tanagra, 457) under the east acroterion
    sh = W.lathe('SpartanShield', [(0.0, 0.0), (0.55, 0.0), (0.62, 0.05), (0.6, 0.09), (0.0, 0.14)], segs=32, mat=M['gold'])
    sh.rotation_euler = (0, math.pi / 2, 0); sh.location = (TYMP_X + 0.05, 0, ENT_TOP + ROOF_H - 0.85)

    build_pediments(M)


def build_pediments(M):
    """East: chariot race of Pelops & Oinomaos (Zeus centre). West: Lapiths & Centaurs (Apollo centre)."""
    col = W.coll('Pediments')
    mar, paint = M['pmarble'], M['pmarble_paint']
    floor_z = ENT_TOP
    def hmax(d):
        return (ROOF_H - 0.25) * (1 - abs(d) / (ROOF_HY - 0.1))
    # slot list: (y, kind, height scale (fraction of available), facing sign toward centre)
    east = [(0, 'stand', 0.95), (-2.0, 'stand', 0.9), (2.0, 'stand', 0.9), (-3.3, 'stand', 0.88), (3.3, 'stand', 0.88),
            (-5.6, 'quadriga', 0.9), (5.6, 'quadriga', 0.9), (-8.0, 'kneel', 0.95), (8.0, 'kneel', 0.95),
            (-9.6, 'seated', 0.95), (9.6, 'seated', 0.95), (-11.0, 'seated', 0.9), (11.0, 'seated', 0.9),
            (-12.6, 'recline', 1.0), (12.6, 'recline', 1.0)]
    west = [(0, 'stand', 0.95), (-1.9, 'fight', 0.9), (1.9, 'fight', 0.9), (-3.6, 'centaur', 0.95), (3.6, 'centaur', 0.95),
            (-5.6, 'fight', 0.85), (5.6, 'fight', 0.85), (-7.4, 'centaur', 0.95), (7.4, 'centaur', 0.95),
            (-9.4, 'kneel', 0.95), (9.4, 'kneel', 0.95), (-11.0, 'kneel', 0.85), (11.0, 'kneel', 0.85),
            (-12.6, 'recline', 1.0), (12.6, 'recline', 1.0)]
    for sx, slots in ((1, east), (-1, west)):
        xf = sx * (TYMP_X + 0.45)
        for k, (y, kind, f) in enumerate(slots):
            hm = hmax(y) * f
            face = -math.copysign(1, y) if y != 0 else 0
            rz = math.atan2(face, 0) if y != 0 else (0 if sx > 0 else math.pi)
            rz_out = 0 if sx > 0 else math.pi
            if kind == 'quadriga':
                for j in range(4):
                    hs = horse('PedHorse', mar, s=hm / 1.85)
                    hs.location = (xf - sx * 0.12 * j, y + math.copysign(0.3 * j, y), floor_z)
                    hs.rotation_euler = (0, 0, math.atan2(-math.copysign(1, y), 0) + (0.5 * math.pi * 0 ))
                    hs.rotation_euler = (0, 0, math.pi / 2 if y < 0 else -math.pi / 2)
                continue
            if kind == 'centaur':
                hs = horse('Centaur', mar, s=hm / 2.1)
                hs.rotation_euler = (0, 0, math.pi / 2 if y < 0 else -math.pi / 2)
                hs.location = (xf, y, floor_z)
                tor = figure('CentaurTorso', hm * 0.62, mar, pose='fight')
                tor.location = (xf, y + (0.9 if y < 0 else -0.9) * hm / 2.1, floor_z + hm * 0.6)
                tor.rotation_euler = (0, 0, rz_out + (0.6 if y < 0 else -0.6))
                continue
            if kind == 'recline':
                fg = figure('PedFig', 1.7 * min(1.0, hm / 0.75), mar, pose='recline')
                fg.rotation_euler = (0, 0, -math.pi / 2 if y > 0 else math.pi / 2)
                fg.location = (xf, y, floor_z)
                continue
            base_h = {'stand': 1.7, 'fight': 1.75, 'kneel': 1.28, 'seated': 0.98}[kind]
            h = 1.7 * hm / base_h
            robe = 'long' if kind == 'stand' and k in (1, 2, 3, 4) else ('short' if kind in ('stand', 'fight') else None)
            fg = figure('PedFig', h, mar, pose=kind, robe=robe, mat2=paint)
            fg.location = (xf, y, floor_z)
            fg.rotation_euler = (0, 0, rz_out + (0.0 if kind in ('stand',) else (0.7 if y < 0 else -0.7)))
    return col


# ----------------------------------------------------------------------------
# cella interior
# ----------------------------------------------------------------------------

def build_cella(M):
    col = W.coll('Cella')
    tmpl = bpy.data.objects['DoricColumn']
    low_s = (LOW_TOP - SZ) / COL_H
    up_s = (UP_TOP - GAL_Z) / COL_H
    for x in INNER_X:
        for sd in (-1, 1):
            W.instance(tmpl, (x, sd * INNER_Y, SZ), (0, 0, 0), (0.5, 0.5, low_s), col)
            W.instance(tmpl, (x, sd * INNER_Y, GAL_Z), (0, 0, 0), (0.39, 0.39, up_s), col)
    xa, xb = CX0, CX1
    L_ = xb - xa; xc = (xa + xb) / 2
    for sd in (-1, 1):
        W.box('LowArch%d' % sd, (L_, 1.0, LOW_TOP + 0.7 - LOW_TOP), (xc, sd * INNER_Y, LOW_TOP + 0.35), M['wall_plain'])
        W.box('LowArchBand%d' % sd, (L_, 1.04, 0.14), (xc, sd * INNER_Y, LOW_TOP + 0.63), M['eggdart'])
        W.box('Gallery%d' % sd, (L_, CY - INNER_Y + 0.5, GAL_Z - LOW_TOP - 0.7),
              (xc, sd * (INNER_Y - 0.5 + (CY - INNER_Y + 0.5) / 2), (LOW_TOP + 0.7 + GAL_Z) / 2), M['wall_plain'])
        W.box('GalleryRail%d' % sd, (L_, 0.12, 0.9), (xc, sd * (INNER_Y - 0.45), GAL_Z + 0.45), M['ceiling_wood'])
        W.box('UpArch%d' % sd, (L_, 0.85, BEAM_Z - UP_TOP), (xc, sd * INNER_Y, (UP_TOP + BEAM_Z) / 2), M['wall_plain'])
        W.box('UpArchBand%d' % sd, (L_, 0.88, 0.12), (xc, sd * INNER_Y, BEAM_Z - 0.06), M['eggdart'])
    # coffered wooden ceiling: transverse beams + painted coffers
    bm = Acc()
    nb = 15
    for i in range(nb):
        x = xa + 0.4 + i * (L_ - 0.8) / (nb - 1)
        bm.box((0.45, 2 * CY, CEIL_Z - BEAM_Z), (x, 0, (BEAM_Z + CEIL_Z) / 2))
    for sd in (-1, 0, 1):
        bm.box((L_, 0.35, 0.3), (xc, sd * (CY - 0.2) if sd else 0, CEIL_Z - 0.15))
    bm.obj('CeilingBeams', M['ceiling_wood'], coll=col)
    W.box('Coffers', (L_, 2 * CY, 0.3), (xc, 0, CEIL_Z + 0.15), M['coffer'])

    # the oil pool: Parian marble kerb, black stone floor, oil film
    kb = Acc()
    kw, kh = 0.28, 0.2
    kb.box((POOL_X1 - POOL_X0, kw, kh), ((POOL_X0 + POOL_X1) / 2, POOL_Y - kw / 2, SZ + kh / 2))
    kb.box((POOL_X1 - POOL_X0, kw, kh), ((POOL_X0 + POOL_X1) / 2, -POOL_Y + kw / 2, SZ + kh / 2))
    kb.box((kw, 2 * POOL_Y, kh), (POOL_X1 - kw / 2, 0, SZ + kh / 2))
    kb.box((kw, 2 * POOL_Y, kh), (POOL_X0 + kw / 2, 0, SZ + kh / 2))
    kb.obj('PoolKerb', M['marble'], coll=col)
    W.box('PoolFloor', (POOL_X1 - POOL_X0 - 2 * kw, 2 * POOL_Y - 2 * kw, 0.06), ((POOL_X0 + POOL_X1) / 2, 0, SZ + 0.02), M['blackstone'])
    W.box('OilFilm', (POOL_X1 - POOL_X0 - 2 * kw, 2 * POOL_Y - 2 * kw, 0.02), ((POOL_X0 + POOL_X1) / 2, 0, SZ + 0.08), M['oil'])

    # oil lamps on bronze lampstands
    lamps = []
    lamp_pos = [(-3.7, 2.95, BZ), (-3.7, -2.95, BZ), (POOL_X1 + 0.5, 2.6, SZ), (POOL_X1 + 0.5, -2.6, SZ),
                (-1.6, 5.3, SZ), (-1.6, -5.3, SZ), (-8.0, 5.3, SZ), (-8.0, -5.3, SZ), (7.0, 5.3, SZ), (7.0, -5.3, SZ),
                (-12.6, 3.0, BZ), (-12.6, -3.0, BZ),
                (-4.6, 4.7, GAL_Z), (-4.6, -4.7, GAL_Z), (-10.2, 4.7, GAL_Z), (-10.2, -4.7, GAL_Z)]
    stand = Acc(); bowls = Acc(); flames = Acc()
    for i, (x, y, z) in enumerate(lamp_pos):
        h = 1.25 if z != SZ else 1.45
        for k in range(3):
            th = 2 * math.pi * k / 3
            stand.cyl((x, y, z + 0.25), (x + 0.25 * math.cos(th), y + 0.25 * math.sin(th), z), 0.025, 0.02, 5)
        stand.cyl((x, y, z + 0.2), (x, y, z + h), 0.03, 0.025, 8)
        stand.cyl((x, y, z + h), (x, y, z + h + 0.03), 0.16, 0.16, 12)
        bowls.uvs((x, y, z + h + 0.07), (0.13, 0.08, 0.05), u=12, v=6)
        bowls.cyl((x + 0.12, y, z + h + 0.08), (x + 0.2, y, z + h + 0.09), 0.03, 0.025, 6)
        flames.ell((x + 0.21, y, z + h + 0.17), (0.025, 0.025, 0.07), sub=1)
        ld = bpy.data.lights.new('Lamp%d' % i, 'POINT')
        ld.energy = 40.0 if z == SZ else 32.0
        ld.color = tuple(0.6 * c + 0.4 for c in W.blackbody_rgb(2100))
        ld.shadow_soft_size = 0.12
        lo = bpy.data.objects.new('Lamp%d' % i, ld); W.link(lo, col)
        lo.location = (x + 0.21, y, z + h + 0.19)
        ld.keyframe_insert('energy', frame=1)
        for fc in W.fcurves_of(ld):
            md = fc.modifiers.new('NOISE'); md.scale = 3.0 + i * 0.3; md.strength = ld.energy * 0.35; md.phase = i * 7.1
        lamps.append(lo)
    stand.obj('LampStands', M['bronze'], coll=col)
    bowls.obj('LampBowls', M['bronze'], coll=col)
    fl = flames.obj('LampFlames', M['flame'], coll=col)
    fl.visible_shadow = False

    # warm light thrown up by the sunlit oil (caustic is not path-traced cheaply: fake with an area light)
    sun_d = W.sun_vector(SUN_ELEV, SUN_AZ)
    refl = Vector((-sun_d.x, -sun_d.y, sun_d.z))
    ad = bpy.data.lights.new('PoolBounce', 'AREA')
    ad.shape = 'RECTANGLE'; ad.size = 2.6; ad.size_y = 2.4
    ad.energy = 900.0
    ad.color = W.blackbody_rgb(3600)
    try:
        ad.spread = math.radians(70)
    except Exception:
        pass
    ao = bpy.data.objects.new('PoolBounce', ad); W.link(ao, col)
    ao.location = (1.9, -1.7, SZ + 0.15)
    ao.rotation_euler = refl.to_track_quat('-Z', 'Y').to_euler()
    # dim cool fill (skylight from the door bouncing about the cella)
    fd = bpy.data.lights.new('CellaFill', 'AREA'); fd.shape = 'RECTANGLE'; fd.size = 4.5; fd.size_y = 8.5
    fd.energy = 220.0; fd.color = W.blackbody_rgb(5600)
    fo = bpy.data.objects.new('CellaFill', fd); W.link(fo, col)
    fo.location = (CX1 - 0.3, 0, SZ + 4.5)
    fo.rotation_euler = Vector((-1, 0, 0.12)).to_track_quat('-Z', 'Y').to_euler()
    sk = bpy.data.lights.new('CeilingSkyBounce', 'AREA'); sk.shape = 'RECTANGLE'; sk.size = 22.0; sk.size_y = 6.0
    sk.energy = 260.0; sk.color = (0.72, 0.82, 1.0)
    sko = bpy.data.objects.new('CeilingSkyBounce', sk); W.link(sko, col)
    sko.location = ((CX0 + CX1) / 2 + 2, 0, BEAM_Z - 0.4)
    hk = bpy.data.lights.new('HeadKey', 'AREA'); hk.shape = 'DISK'; hk.size = 1.6
    hk.energy = 90.0; hk.color = W.blackbody_rgb(5200)
    hko = bpy.data.objects.new('HeadKey', hk); W.link(hko, col)
    head_c = U(0.0, 0, 0.79)
    hko.location = head_c + Vector((4.6, -3.6, 2.4))
    hko.rotation_euler = (head_c - hko.location).to_track_quat('-Z', 'Y').to_euler()
    for o_ in (ao, fo, sko, hko):
        o_.visible_camera = False
        o_.visible_glossy = False if o_ is not ao else True

    # thin dust in the door shaft (cheap homogeneous scatter, confined to the beam corridor)
    # (a homogeneous dust volume in the shaft was tried and dropped: noisy and slow at thumb spp)
    return lamps


# ----------------------------------------------------------------------------
# the statue group: base, throne, footstool, Zeus, Nike, sceptre
# ----------------------------------------------------------------------------

def build_statue(M):
    col = W.coll('Statue')
    ivory, gold, ebony = M['ivory'], M['gold'], M['ebony']
    # --- base (dark Eleusinian stone) with gold relief band ---
    W.box('StatueBase', (BASE_X1 - BASE_X0, 2 * BASE_Y, BASE_H - 0.2), ((BASE_X0 + BASE_X1) / 2, 0, SZ + 0.1 + (BASE_H - 0.2) / 2), M['blackstone'])
    W.box('BasePlinth', (BASE_X1 - BASE_X0 + 0.24, 2 * BASE_Y + 0.24, 0.12), ((BASE_X0 + BASE_X1) / 2, 0, SZ + 0.06), M['blackstone'])
    W.box('BaseCap', (BASE_X1 - BASE_X0 + 0.2, 2 * BASE_Y + 0.2, 0.12), ((BASE_X0 + BASE_X1) / 2, 0, BZ - 0.06), M['blackstone'])
    gb = Acc()
    gb.box((0.04, 2 * BASE_Y + 0.22, 0.05), (BASE_X1 + 0.11, 0, BZ - 0.13))
    gb.box((0.04, 2 * BASE_Y + 0.26, 0.05), (BASE_X1 + 0.13, 0, SZ + 0.15))
    for sd in (-1, 1):
        gb.box((BASE_X1 - BASE_X0 + 0.22, 0.04, 0.05), ((BASE_X0 + BASE_X1) / 2, sd * (BASE_Y + 0.11), BZ - 0.13))
    gb.obj('BaseGoldBands', gold, coll=col)
    # relief: birth of Aphrodite among the gods (gold figures on the front face)
    rf = figure('ReliefFig', 0.62, gold, pose='stand', robe='long', subdiv=1)
    W.hide_template(rf)
    rf2 = figure('ReliefFig2', 0.62, gold, pose='offer', robe='long', subdiv=1)
    W.hide_template(rf2)
    for i in range(13):
        y = -BASE_Y + 0.4 + i * (2 * BASE_Y - 0.8) / 12
        src = rf if i % 2 else rf2
        o = W.instance(src, (BASE_X1 + 0.02, y, SZ + 0.24), (0, 0, (0.4 if y < 0 else -0.4) if i != 6 else 0), 1.0, col)
        o.scale = (0.35, 1.0, 1.0)

    # --- footstool with gold lions ---
    fx0, fx1 = -6.0, -4.0
    W.box('Footstool', (fx1 - fx0, 4.0, 0.62), ((fx0 + fx1) / 2, 0, BZ + 0.31), ebony)
    W.box('FootstoolTop', (fx1 - fx0 + 0.1, 4.1, 0.18), ((fx0 + fx1) / 2, 0, BZ + 0.71), gold)
    W.box('FootstoolFrieze', (0.05, 3.6, 0.3), (fx1 + 0.02, 0, BZ + 0.36), M['gold_relief'])
    for sd in (-1, 1):
        ln = lion('FootLion%d' % sd, gold, s=0.75, couchant=True)
        ln.location = (fx1 + 0.12, sd * 1.55, BZ); ln.rotation_euler = (0, 0, 0)

    # --- the throne (ebony frame, gold, ivory, gems) ---
    tx0, tx1, ty = -11.45, -6.35, 2.6
    legx = (-6.6, -10.8)
    legp = [(0.34, 0.0), (0.3, 0.25), (0.22, 0.4), (0.2, 1.1), (0.26, 1.25), (0.2, 1.4), (0.19, 2.6), (0.27, 2.75),
            (0.22, 2.9), (0.2, 3.5), (0.3, 3.62), (0.34, 3.75)]
    for x in legx:
        for sd in (-1, 1):
            lg = W.lathe('ThroneLeg', legp, segs=20, mat=ebony)
            lg.location = (x, sd * (ty - 0.2), BZ)
            for zz in (0.32, 1.25, 2.75, 3.68):
                rr = W.lathe('LegRing', [(0.33, -0.07), (0.36, 0.0), (0.33, 0.07)], segs=20, mat=gold)
                rr.location = (x, sd * (ty - 0.2), BZ + zz)
    seat_z0, seat_z1 = SZ + 4.75, SZ + 5.3
    W.box('SeatFrame', (tx1 - tx0, 2 * ty, seat_z1 - seat_z0), ((tx0 + tx1) / 2, 0, (seat_z0 + seat_z1) / 2), ebony, bevel=0.04)
    W.box('SeatFrontGold', (0.06, 2 * ty, 0.22), (tx1 + 0.02, 0, (seat_z0 + seat_z1) / 2), gold)
    W.box('SeatCushion', (tx1 - tx0 - 0.25, 2 * ty - 0.3, P0.z - seat_z1 + 0.02), ((tx0 + tx1) / 2 - 0.1, 0, (seat_z1 + P0.z) / 2), M['purple'])
    # Panainos' screens: dark blue towards the door, painted on the sides
    W.box('ScreenFront', (0.06, 2 * (ty - 0.45), seat_z0 - BZ - 0.4), (legx[0] + 0.05, 0, (BZ + 0.3 + seat_z0 - 0.1) / 2), M['panainos_blue'])
    for sd in (-1, 1):
        W.box('ScreenSide%d' % sd, (legx[0] - legx[1] - 0.5, 0.06, seat_z0 - BZ - 0.4), ((legx[0] + legx[1]) / 2, sd * (ty - 0.2), (BZ + 0.3 + seat_z0 - 0.1) / 2), M['panainos_paint'])
    # crossbars (gold, with small figures of Herakles & Theseus vs Amazons)
    cb = Acc()
    for sd in (-1, 1):
        cb.box((legx[0] - legx[1], 0.22, 0.22), ((legx[0] + legx[1]) / 2, sd * (ty - 0.2), BZ + 2.75))
    cb.box((0.22, 2 * ty - 0.4, 0.22), (legx[0], 0, BZ + 2.75))
    cb.obj('Crossbars', gold, coll=col)
    fA = figure('AmazonFig', 0.75, gold, pose='fight', subdiv=1); W.hide_template(fA)
    for sd in (-1, 1):
        for j in range(5):
            W.instance(fA, (legx[1] + 0.6 + j * 0.8, sd * (ty - 0.2), BZ + 2.86), (0, 0, (j % 2) * math.pi + math.pi / 2), 1.0, col)
    # four dancing Nikes on each leg (front legs carry them visibly)
    dn = figure('DanceNike', 0.55, gold, pose='arms_up', robe='long', wings=True, subdiv=1); W.hide_template(dn)
    for x in legx:
        for sd in (-1, 1):
            for k in range(4):
                th = math.pi / 4 + k * math.pi / 2
                W.instance(dn, (x + 0.34 * math.cos(th), sd * (ty - 0.2) + 0.34 * math.sin(th), BZ + 1.28), (0, 0, th), 1.0, col)
    # armrests on sphinx supports
    arm_z = SZ + 5.6 + 0.28 * K
    for sd in (-1, 1):
        W.box('Armrest%d' % sd, (tx1 - tx0 - 0.5, 0.5, 0.32), ((tx0 + tx1) / 2 - 0.2, sd * (ty - 0.22), arm_z - 0.16), ebony, bevel=0.03)
        W.box('ArmrestGold%d' % sd, (tx1 - tx0 - 0.45, 0.54, 0.08), ((tx0 + tx1) / 2 - 0.2, sd * (ty - 0.22), arm_z + 0.03), gold)
        sp = lion('Sphinx%d' % sd, gold, s=1.75, couchant=False)
        sp.location = (tx1 - 0.85, sd * (ty - 0.22), seat_z1)
        sp.scale = (1.0, 0.75, 1.0)
        a = Acc()
        a.ell((tx1 - 0.85 + 0.95, sd * (ty - 0.22), seat_z1 + 1.45), (0.16, 0.15, 0.2))
        a.box((0.5, 0.05, 0.9), (tx1 - 0.85 - 0.1, sd * (ty - 0.22) + sd * 0.17, seat_z1 + 1.25), Matrix.Rotation(0.5, 4, 'Y'))
        a.obj('SphinxHeadWing%d' % sd, gold, smooth=True, coll=col)
        # Theban youth seized by the sphinx (ivory)
        yo = figure('ThebanYouth%d' % sd, 1.3, ivory, pose='recline', subdiv=1)
        yo.location = (tx1 - 0.3, sd * (ty - 0.22), seat_z1 - 0.05); yo.rotation_euler = (0, 0, math.pi)
        yo.scale = (0.9, 0.9, 0.9)
    # tall back: ebony posts, ivory panel framed in gold, gems
    back_top = BZ + 10.0
    for sd in (-1, 1):
        W.box('BackPost%d' % sd, (0.55, 0.5, back_top - seat_z0), (tx0 + 0.3, sd * (ty - 0.2), (seat_z0 + back_top) / 2), ebony, bevel=0.03)
        W.lathe('BackFinial%d' % sd, [(0.32, 0), (0.36, 0.08), (0.3, 0.18), (0.36, 0.28), (0.0, 0.4)], segs=16, mat=gold).location = (tx0 + 0.3, sd * (ty - 0.2), back_top)
    W.box('BackPanel', (0.3, 2 * ty - 0.6, back_top - 0.4 - seat_z1), (tx0 + 0.3, 0, (seat_z1 + back_top - 0.4) / 2), ivory)
    W.box('BackTopRail', (0.6, 2 * ty, 0.4), (tx0 + 0.3, 0, back_top - 0.2), ebony, bevel=0.03)
    fr = Acc()
    for k in range(4):
        z = seat_z1 + 0.5 + k * (back_top - seat_z1 - 1.2) / 3
        fr.box((0.08, 2 * ty - 0.7, 0.1), (tx0 + 0.48, 0, z))
    for yy in (-1.3, 0.0, 1.3):
        fr.box((0.08, 0.1, back_top - seat_z1 - 0.8), (tx0 + 0.48, yy, (seat_z1 + back_top - 0.3) / 2))
    fr.box((0.08, 2 * ty, 0.12), (tx0 + 0.62, 0, back_top - 0.42))
    fr.obj('BackGoldFrame', gold, coll=col)
    gem_r, gem_b = Acc(), Acc()
    for i in range(16):
        y = -ty + 0.25 + i * (2 * ty - 0.5) / 15
        (gem_r if i % 2 else gem_b).uvs((tx1 + 0.07, y, (seat_z0 + seat_z1) / 2 + 0.12), (0.06, 0.08, 0.08), u=8, v=6)
        (gem_b if i % 2 else gem_r).uvs((tx0 + 0.62, y, back_top - 0.2), (0.07, 0.08, 0.08), u=8, v=6)
    gem_r.obj('GemsRed', M['gem_red'], coll=col)
    gem_b.obj('GemsBlue', M['gem_blue'], coll=col)
    # three Graces and three Horai above the back
    gr = figure('Grace', 1.15, gold, pose='stand', robe='long', subdiv=1, mat2=gold); W.hide_template(gr)
    for sd in (-1, 1):
        for j in range(3):
            W.instance(gr, (tx0 + 0.35, sd * (1.0 + j * 0.55), back_top), (0, 0, 0), 1.0, col)

    build_zeus(M, col)


def build_zeus(M, col):
    ivory, gold, drape = M['ivory'], M['gold'], M['himation']
    # ---- body (skin-modifier skeleton, human units scaled by K) ----
    J = [
        ('pelvis', (0.0, 0, 0.13), (0.13, 0.165)), ('waist', (0.015, 0, 0.30), (0.12, 0.14)),
        ('chest', (0.0, 0, 0.47), (0.125, 0.165)), ('neckb', (-0.005, 0, 0.635), (0.07, 0.085)),
        ('neck', (-0.002, 0, 0.70), 0.056), ('head', (0.012, 0, 0.80), (0.066, 0.058)), ('crown', (-0.013, 0, 0.845), 0.05),
        ('chin', (0.067, 0, 0.74), 0.04),
        ('shL', (-0.01, 0.185, 0.615), 0.062), ('elL', (0.02, 0.37, 0.47), 0.044), ('haL', (0.10, 0.42, 0.58), 0.036),
        ('shR', (-0.01, -0.185, 0.615), 0.062), ('elR', (0.05, -0.265, 0.355), 0.044), ('haR', (0.32, -0.285, 0.385), 0.034),
        ('hipL', (0.03, 0.10, 0.10), 0.1), ('knL', (0.45, 0.125, 0.07), 0.068), ('anL', (0.47, 0.13, -0.41), 0.042), ('toL', (0.60, 0.14, -0.475), 0.034),
        ('hipR', (0.03, -0.10, 0.10), 0.1), ('knR', (0.47, -0.125, 0.07), 0.068), ('anR', (0.53, -0.13, -0.41), 0.042), ('toR', (0.66, -0.14, -0.475), 0.034),
    ]
    names = [j[0] for j in J]
    pos = {j[0]: U(*j[1]) for j in J}
    E = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'neckb'), ('neckb', 'neck'), ('neck', 'head'), ('head', 'crown'),
         ('head', 'chin'), ('neckb', 'shL'), ('shL', 'elL'), ('elL', 'haL'), ('neckb', 'shR'), ('shR', 'elR'), ('elR', 'haR'),
         ('pelvis', 'hipL'), ('hipL', 'knL'), ('knL', 'anL'), ('anL', 'toL'), ('pelvis', 'hipR'), ('hipR', 'knR'),
         ('knR', 'anR'), ('anR', 'toR')]
    radii = [tuple(r * K for r in j[2]) if isinstance(j[2], tuple) else j[2] * K for j in J]
    body = W.skeleton_statue('Zeus_body', [tuple(pos[n]) for n in names], [(names.index(a), names.index(b)) for a, b in E],
                             radii, ivory, subdiv=2, collection=col)
    # musculature masses (ivory): pectorals, deltoids, abdomen, forearm/hands
    mu = Acc()
    for sd in (-1, 1):
        mu.ell(U(0.074, sd * 0.062, 0.55), (0.02 * K, 0.06 * K, 0.04 * K), Matrix.Rotation(sd * 0.45, 4, 'Z') @ Matrix.Rotation(0.15, 4, 'Y'), sub=3)
        mu.ell(U(-0.005, sd * 0.195, 0.6), (0.055 * K, 0.05 * K, 0.065 * K), sub=3)
        for z in (0.44, 0.39, 0.34):
            mu.ell(U(0.118, sd * 0.03, z), (0.02 * K, 0.028 * K, 0.022 * K), sub=2)
        mu.ell(U(0.07, sd * 0.1, 0.36), (0.03 * K, 0.036 * K, 0.06 * K), sub=2)        # obliques
        mu.tube([U(0.06, sd * 0.02, 0.628), U(0.045, sd * 0.1, 0.632), U(0.015, sd * 0.175, 0.64)], [0.012 * K] * 3, 8)  # clavicles
    mu.ell(U(0.095, 0, 0.3), (0.035 * K, 0.08 * K, 0.045 * K), sub=3)
    # arms: biceps/triceps, elbow, forearm extensor/flexor masses oriented along the bones
    def along(p0, p1, t, rl, rw, rh, off=(0, 0, 0), sub=2):
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0)
        q = d.normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
        mu.ell(U(*(p0 + d * t + Vector(off))), (rl * K, rw * K, rh * K), q, sub=sub)
    for sh_, el_, ha_, sd in (((-0.01, -0.185, 0.615), (0.05, -0.265, 0.355), (0.32, -0.285, 0.385), -1),
                              ((-0.01, 0.185, 0.615), (0.02, 0.37, 0.47), (0.10, 0.42, 0.58), 1)):
        along(sh_, el_, 0.5, 0.08, 0.04, 0.042, off=(0.018, 0, 0))            # biceps
        along(sh_, el_, 0.45, 0.09, 0.038, 0.04, off=(-0.02, sd * 0.008, 0))  # triceps
        mu.ell(U(el_[0] - 0.03, el_[1] + sd * 0.005, el_[2] - 0.005), (0.022 * K, 0.022 * K, 0.022 * K), sub=2)   # olecranon
        along(el_, ha_, 0.28, 0.1, 0.04, 0.036, off=(0, sd * 0.012, 0.01))    # extensor mass
        along(el_, ha_, 0.32, 0.1, 0.034, 0.032, off=(0, -sd * 0.008, -0.01)) # flexor mass
        along(el_, ha_, 0.82, 0.04, 0.026, 0.02)                              # wrist
    # right hand, palm up, fingers slightly curled, thumb out (the Nike stands on it)
    mu.ell(U(0.345, -0.288, 0.398), (0.045 * K, 0.038 * K, 0.016 * K), sub=3)
    for f in range(4):
        y = -0.306 + f * 0.0125
        L_ = (0.034, 0.04, 0.038, 0.03)[f]
        mu.tube([U(0.382, y, 0.402), U(0.382 + L_ * 0.6, y, 0.404), U(0.382 + L_, y, 0.414), U(0.382 + L_ * 1.12, y, 0.426)],
                [0.0068 * K, 0.0062 * K, 0.0056 * K, 0.004 * K], 8)
    mu.tube([U(0.33, -0.262, 0.4), U(0.355, -0.252, 0.408), U(0.375, -0.25, 0.418)], [0.009 * K, 0.0075 * K, 0.006 * K], 8)
    # left hand gripping the sceptre: fist with four wrapped fingers and the thumb over them
    mu.ell(U(0.085, 0.428, 0.578), (0.028 * K, 0.022 * K, 0.04 * K), sub=3)
    for f in range(4):
        z = 0.553 + f * 0.014
        pts = []
        for k in range(6):
            th = math.radians(-150 + 50 * k)
            pts.append(U(0.10 + 0.016 * math.cos(th), 0.42 + 0.016 * math.sin(th), z))
        mu.tube(pts, [0.0072 * K] * 6, 8)
    mu.tube([U(0.088, 0.405, 0.6), U(0.108, 0.403, 0.607), U(0.118, 0.415, 0.6)], [0.008 * K, 0.007 * K, 0.006 * K], 8)
    mu.obj('Zeus_muscle', ivory, smooth=True, coll=col)
    # face: one sculpted ivory head mesh (displaced ellipsoid) - brow, sockets, straight nose, cheekbones, lips
    face_c = UH(0.02, 0, 0.80)
    gs = lambda u, v, cu, cv, su, sv: math.exp(-((u - cu) / su) ** 2 - ((v - cv) / sv) ** 2)

    def face_dx(u, v):
        d = 0.0
        for sd in (-1, 1):
            d += 0.008 * gs(u, v, sd * 0.03, 0.031, 0.022, 0.009)      # brow ridges
            d -= 0.012 * gs(u, v, sd * 0.031, 0.01, 0.015, 0.011)      # eye sockets
            d += 0.005 * gs(u, v, sd * 0.047, -0.006, 0.016, 0.012)    # cheekbones
            d += 0.005 * gs(u, v, sd * 0.011, -0.031, 0.006, 0.006)    # nostril wings
            d -= 0.003 * gs(u, v, sd * 0.026, -0.052, 0.006, 0.01)     # mouth corners
        d += 0.004 * gs(u, v, 0, 0.03, 0.01, 0.012)                     # glabella
        if -0.04 < v < 0.03:                                            # straight Greek nose, brow to tip
            t = (0.03 - v) / 0.062
            d += (0.007 + 0.019 * min(1.0, t) ** 1.2) * math.exp(-(u / (0.0065 + 0.005 * t)) ** 2) * min(1.0, (v + 0.04) / 0.008)
        d += 0.009 * gs(u, v, 0, -0.05, 0.018, 0.0045)                  # upper lip
        d += 0.011 * gs(u, v, 0, -0.061, 0.015, 0.005)                  # lower lip
        d -= 0.005 * gs(u, v, 0, -0.0555, 0.021, 0.0018)                # lip line
        return d

    def face_pt(d):
        x, y, z = d
        a = 0.086 if x > 0 else 0.094
        b = 0.071 * (1 - 0.16 * max(0.0, -z))
        p = Vector((x * a, y * b, z * (0.104 if z > 0 else 0.1)))
        if x > 0:
            p.x += face_dx(p.y, p.z) * min(1.0, x * 2.2)
        return p
    fb = bmesh.new()
    bmesh.ops.create_uvsphere(fb, u_segments=96, v_segments=64, radius=1.0)
    for vt in fb.verts:
        vt.co = face_c + face_pt(vt.co.normalized()) * K
    W.bm_to_obj('Zeus_face', fb, ivory, collection=col, smooth=True)

    def face_front(u, v):
        y_, z_ = u / 0.071, v / 0.104
        return 0.086 * math.sqrt(max(0.0, 1 - y_ * y_ - z_ * z_)) + face_dx(u, v)
    ey = Acc(); ir = Acc()
    for sd in (-1, 1):
        fx = 0.02 + face_front(sd * 0.031, 0.01)
        ey.ell(UH(fx - 0.0012, sd * 0.031, 0.81), (0.0055 * K, 0.0128 * K, 0.0058 * K), sub=2)
        ir.ell(UH(fx + 0.003, sd * 0.03, 0.8105), (0.0018 * K, 0.0062 * K, 0.0062 * K), sub=2)
    ir.obj('Zeus_irises', M['eye'], smooth=True, coll=col)
    ey.obj('Zeus_eyes', M['eye_white'], smooth=True, coll=col)
    # ---- hair, beard, moustache (gold) ----
    hb = Acc()
    hb.ell(UH(-0.022, 0, 0.84), (0.1 * K, 0.088 * K, 0.074 * K), Matrix.Rotation(0.32, 4, 'Y'), sub=3)   # hair cap
    hb.ell(UH(-0.012, 0, 0.885), (0.07 * K, 0.068 * K, 0.03 * K), sub=3)
    hb.ell(UH(0.018, 0, 0.872), (0.073 * K, 0.077 * K, 0.046 * K), sub=3)   # hair over the crown, hairline
    for k in range(13):                                                         # curls along the hairline
        th = (k / 12 - 0.5) * 2.7
        hb.ell(UH(0.02 + 0.074 * math.cos(th), 0.074 * math.sin(th), 0.866 - 0.01 * abs(math.sin(th))), (0.014 * K, 0.014 * K, 0.012 * K), sub=1)
    hb.ell(UH(0.072, 0, 0.662), (0.046 * K, 0.064 * K, 0.064 * K), Matrix.Rotation(-0.25, 4, 'Y'), sub=3)   # beard
    hb.ell(UH(0.094, 0, 0.64), (0.033 * K, 0.045 * K, 0.05 * K), Matrix.Rotation(-0.35, 4, 'Y'), sub=2)
    for sd in (-1, 1):
        hb.ell(UH(0.116, sd * 0.019, 0.756), (0.007 * K, 0.022 * K, 0.0055 * K), Matrix.Rotation(sd * 0.4, 4, 'X'), sub=2)  # moustache
        hb.ell(UH(0.05, sd * 0.058, 0.728), (0.03 * K, 0.022 * K, 0.058 * K), sub=2)          # beard cheeks
        for k in range(4):                                                         # long locks to the shoulders
            y0 = sd * (0.065 + 0.012 * k)
            hb.tube([UH(-0.02 - 0.02 * k, y0, 0.82), UH(-0.035 - 0.02 * k, sd * (0.09 + 0.01 * k), 0.73),
                     UH(-0.03 - 0.02 * k, sd * (0.1 + 0.012 * k), 0.64)], [0.022 * K, 0.02 * K, 0.012 * K], 8)
    for k in range(9):                                                             # beard curls
        th = (k / 8 - 0.5) * 2.2
        hb.ell(UH(0.09 + 0.02 * math.cos(th), 0.05 * math.sin(th), 0.65 + 0.012 * (k % 3)), (0.016 * K, 0.016 * K, 0.02 * K), sub=1)
    hb.obj('Zeus_hair', M['gold_hair'], smooth=True, coll=col)
    # ---- olive wreath (gold sprays with green glass leaves) ----
    wl = Acc(); wg = Acc()
    for k in range(46):
        th = math.pi * 0.95 * (k / 45 * 2 - 1)
        c = UH(0.0 + 0.1 * math.cos(th), 0.092 * math.sin(th), 0.872 + 0.006 * math.cos(th))
        tang = Vector((-math.sin(th), math.cos(th), 0))
        rot = tang.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(0.5 if k % 2 else -0.5, 4, 'Z')
        (wl if k % 3 else wg).ell(c, (0.022 * K, 0.007 * K, 0.004 * K), rot, sub=1)
    wl.obj('Wreath_leaves', M['olive_glass'], smooth=True, coll=col)
    wg.obj('Wreath_gold', gold, smooth=True, coll=col)
    # ---- gold sandals ----
    sa = Acc()
    for sd, ax in ((1, 0.47), (-1, 0.53)):
        sa.box((0.19 * K, 0.075 * K, 0.012 * K), U(ax + 0.08, sd * 0.135, -0.488))
        sa.box((0.02 * K, 0.08 * K, 0.012 * K), U(ax + 0.02, sd * 0.135, -0.44))
    sa.obj('Zeus_sandals', gold, coll=col)
    toes = Acc()
    for sd, tx in ((1, 0.60), (-1, 0.66)):
        for k in range(5):
            yy = sd * (0.135 + (k - 2) * 0.016 * sd * -1)
            toes.ell(U(tx + 0.012 - abs(k - 1) * 0.006, sd * 0.14 + (k - 2) * 0.016, -0.468),
                     (0.016 * K, (0.008 if k else 0.011) * K, 0.01 * K), sub=2)
    toes.obj('Zeus_toes', ivory, smooth=True, coll=col)

    # ---- the himation: wrapped across the lap and both legs, falling in vertical folds ----
    def leg_cover(name, pts, radii, amps, nf=7, ph0=0.0):
        rings = []
        nseg = 36
        for i, p in enumerate(pts):
            a_ = pts[max(0, i - 1)]; b_ = pts[min(len(pts) - 1, i + 1)]
            T = (Vector(b_) - Vector(a_)).normalized()
            ax = T.cross(Vector((0, 1, 0)))
            if ax.length < 1e-3:
                ax = Vector((0, 0, 1))
            ax.normalize(); bx = T.cross(ax).normalized()
            ring = []
            for k in range(nseg):
                th = 2 * math.pi * k / nseg
                rr = radii[i] * (1 + amps[i] * math.sin(nf * th + ph0 + 0.35 * i) + 0.4 * amps[i] * math.sin(2 * nf * th + 1.7 * i))
                q = Vector(p) + (ax * math.cos(th) + bx * math.sin(th)) * rr
                if i == len(pts) - 1:
                    q.z += 0.012 * math.sin(3 * th + ph0)
                ring.append(U(*q))
            rings.append(ring)
        o = loft(name, rings, drape, closed=True, solid=0.06, coll=col)
        ss_ = o.modifiers.new('sub', 'SUBSURF'); ss_.levels = 1; ss_.render_levels = 1
        return o
    for sd, sx, ph0 in ((1, 0.475, 0.0), (-1, 0.53, 1.3)):
        pts = [(0.0, sd * 0.1, 0.115), (0.2, sd * 0.112, 0.112), (0.38, sd * 0.12, 0.1), (0.46, sd * 0.124, 0.06),
               (sx, sd * 0.126, -0.03), (sx, sd * 0.128, -0.14), (sx, sd * 0.13, -0.26), (sx + 0.005, sd * 0.13, -0.375)]
        radii = [0.11, 0.1, 0.088, 0.084, 0.072, 0.07, 0.074, 0.084]
        amps = [0.03, 0.05, 0.06, 0.07, 0.1, 0.12, 0.14, 0.16]
        leg_cover('Zeus_himation_leg%d' % sd, pts, radii, amps, nf=7 if sd > 0 else 8, ph0=ph0)
    # lap sheet bridging the thighs (diagonal tension folds toward the left knee)
    rings = []
    for i in range(9):
        t = i / 8
        xs = 0.04 + 0.43 * t
        zt = 0.29 - 0.1 * t - 0.03 * t * t
        ring = []
        for k in range(25):
            y = -0.21 + 0.42 * k / 24
            z = zt - 0.028 * math.exp(-(y / 0.07) ** 2) - 2.2 * max(0.0, abs(y) - 0.12) ** 2 + 0.009 * math.sin(y * 55 + t * 9)
            ring.append(U(xs + 0.01 * math.sin(y * 40), y, z))
        rings.append(ring)
    lo_ = loft('Zeus_himation_lapsheet', rings, drape, solid=0.06, coll=col)
    lo_.modifiers.new('sub', 'SUBSURF').levels = 1
    # curtain hanging between the knees down to the footstool in deep vertical folds
    rings = []
    for i in range(9):
        t = i / 8
        z = 0.03 - 0.45 * t
        sag = 0.03 * (1 - t)
        ring = []
        for k in range(33):
            u = -1 + 2 * k / 32
            y = 0.115 * u
            top_drop = 0.05 * (1 - u * u) * (1 - t)
            x = 0.53 - 0.03 * u + 0.022 * math.sin(u * 4.5 * math.pi + 0.4) * (0.5 + 0.7 * t) - 0.01 * (1 - u * u)
            zz = z - top_drop + (0.01 * math.sin(u * 7) if i == 8 else 0)
            ring.append(U(x, y, zz))
        rings.append(ring)
    cu = loft('Zeus_himation_curtain', rings, drape, solid=0.06, coll=col)
    cu.modifiers.new('sub', 'SUBSURF').levels = 1
    # himation end falling from the left thigh beside the throne seat
    rings = []
    for i in range(8):
        t = i / 7
        z = 0.12 - 0.5 * t
        ring = []
        for k in range(17):
            u = -1 + 2 * k / 16
            x = 0.12 + 0.18 * u
            y = 0.225 + 0.018 * math.sin(u * 3.5 * math.pi + i * 0.3) * (0.4 + t)
            ring.append(U(x, y, z + 0.02 * (1 - u * u) * t))
        rings.append(ring)
    sf = loft('Zeus_himation_fall', rings, drape, solid=0.06, coll=col)
    sf.modifiers.new('sub', 'SUBSURF').levels = 1
    gc = Acc(); gc.ell(U(0.07, 0, 0.2), (0.085 * K, 0.17 * K, 0.1 * K), sub=3)
    gc.obj('Zeus_himation_groin', drape, smooth=True, coll=col)
    # rolled upper edge of the himation around the waist
    roll = []
    for k in range(25):
        ph = math.radians(-110 + 220 * k / 24)
        roll.append(U(0.02 + 0.15 * math.cos(ph), 0.185 * math.sin(ph), 0.31 - 0.03 * math.sin(ph)))
    a = Acc(); a.tube(roll, [0.035 * K] * len(roll), 10); a.obj('Zeus_himation_roll', drape, smooth=True, coll=col)
    # mantle over the left shoulder and down the back: a thick rounded band hugging the body
    path = [U(0.12, 0.2, 0.28), U(0.11, 0.15, 0.36), U(0.105, 0.125, 0.44), U(0.125, 0.125, 0.52), U(0.1, 0.15, 0.6),
            U(0.04, 0.185, 0.655), U(-0.04, 0.195, 0.66), U(-0.11, 0.18, 0.6), U(-0.14, 0.13, 0.48), U(-0.14, 0.07, 0.36),
            U(-0.13, 0.02, 0.27)]
    widths = [0.2, 0.17, 0.16, 0.16, 0.16, 0.17, 0.19, 0.22, 0.26, 0.28, 0.3]
    rings = []
    for i, p in enumerate(path):
        a_ = path[max(0, i - 1)]; b_ = path[min(len(path) - 1, i + 1)]
        T = (b_ - a_).normalized()
        out = (p - Vector((P0.x, P0.y, p.z)))
        if 4 <= i <= 6:
            out = out.normalized() + Vector((0, 0, 0.6))
        out.normalize()
        Lt = T.cross(out).normalized()
        out = Lt.cross(T).normalized()
        ring = []
        nk_ = 17
        for k in range(nk_):
            u = -1 + 2 * k / (nk_ - 1)
            fold = 0.012 * math.sin(u * 8 + i * 0.9)
            bulge = 0.035 * math.sqrt(max(0.0, 1 - u * u)) + fold - 0.03 * u * u * u * u
            ring.append(p + Lt * (widths[i] * K / 2) * u + out * (K * bulge))
        rings.append(ring)
    mo = loft('Zeus_himation_shoulder', rings, drape, solid=0.1, coll=col)
    ss = mo.modifiers.new('sub', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
    # ---- Nike on the right palm (ivory flesh, gold dress and wings) ----
    nk = figure('Nike', 2.0, ivory, pose='offer', robe='long', wings=True, mat2=gold, subdiv=2)
    nk.location = U(0.36, -0.29, 0.43)
    nk.rotation_euler = (0, 0, math.radians(25))
    a = Acc()   # her wreath and ribbon (taenia)
    hand = U(0.36, -0.29, 0.43) + Matrix.Rotation(math.radians(25), 3, 'Z') @ Vector((0.42 * 2 / 1.7, -0.2 * 2 / 1.7, 1.32 * 2 / 1.7))
    rp = [hand + Vector((0.05 * i, -0.02 * i, -0.18 * i + 0.04 * math.sin(i))) for i in range(7)]
    a.tube(rp, [0.03] * 7, 6)
    a.obj('Nike_taenia', M['red_ribbon'], smooth=True, coll=col)
    wr = W.lathe('Nike_wreath', [(0.16, -0.02), (0.19, 0.0), (0.16, 0.02), (0.13, 0.0), (0.16, -0.02)], segs=16, mat=gold)
    wr.location = U(0.36, -0.29, 0.43) + Vector((0.15, 0.55, 1.25))
    wr.rotation_euler = (0, math.radians(80), 0)

    # ---- sceptre with eagle (left hand) ----
    hx, hy = U(0.10, 0.42, 0.58).x, U(0.10, 0.42, 0.58).y
    s_bot, s_top = BZ, SZ + 11.25
    sc = Acc()
    sc.cyl((hx, hy, s_bot), (hx, hy, s_top), 0.075, 0.065, 12)
    sc.obj('Sceptre', M['gold'], smooth=True, coll=col)
    bands = Acc()
    for z in np.arange(s_bot + 0.6, s_top - 0.2, 0.9):
        bands.cyl((hx, hy, z), (hx, hy, z + 0.12), 0.09, 0.09, 12)
    bands.cyl((hx, hy, s_top - 0.05), (hx, hy, s_top + 0.08), 0.16, 0.12, 12)
    bands.obj('SceptreInlays', M['enamel_blue'], smooth=True, coll=col)
    eg = eagle('Eagle', gold, s=1.05)
    eg.location = (hx, hy, s_top + 0.08)
    eg.rotation_euler = (0, 0, math.radians(-15))


# ----------------------------------------------------------------------------
# the Altis
# ----------------------------------------------------------------------------

def build_altis(M):
    col = W.coll('Altis')
    st = M['stucco']
    tmpl = bpy.data.objects['DoricColumn']
    # Heraion (Doric, 18.75 x 50, 6 x 16, terracotta roof, disc acroterion)
    hx0, hy0 = -62.0, 95.0
    gz = float(height_fn(np.array([hx0]), np.array([hy0]))[0])
    W.box('Heraion_krepis', (52, 20.8, 1.6), (hx0, hy0, gz - 0.2), M['stone'])
    hz = gz + 0.6
    for i in range(16):
        for j in (0, 5):
            W.instance(tmpl, (hx0 - 23.4 + i * 3.12, hy0 - 7.8 + j * 3.12, hz), (0, 0, 0), (0.46, 0.46, 0.5), col)
    for j in range(1, 5):
        for i in (0, 15):
            W.instance(tmpl, (hx0 - 23.4 + i * 3.12, hy0 - 7.8 + j * 3.12, hz), (0, 0, 0), (0.46, 0.46, 0.5), col)
    W.box('Heraion_cella', (38, 10.7, 5.2), (hx0, hy0, hz + 2.6), M['mudbrick'])
    W.box('Heraion_socle', (38.1, 10.8, 1.0), (hx0, hy0, hz + 0.5), M['stone'])
    W.box('Heraion_ent', (50, 18.2, 1.8), (hx0, hy0, hz + 5.2 + 0.9), M['wood_paint'])
    W.prism_x('Heraion_roof', 51, 19.6, 19.6 / 2 * math.tan(math.radians(16)), (hx0, hy0, hz + 7.0), M['terracotta'])
    disc = W.lathe('Heraion_disc', [(0.0, 0.0), (1.15, 0.0), (1.15, 0.25), (0.0, 0.25)], segs=24, mat=M['terracotta_paint'])
    disc.rotation_euler = (0, math.pi / 2, 0); disc.location = (hx0 - 25.6, hy0, hz + 7.0 + 2.81 + 0.9)
    # Pelopion: low mound with pentagonal enclosure
    px, py = -22.0, 52.0
    W.lathe('Pelopion_mound', [(16, -0.3), (13, 0.8), (7, 2.0), (0, 2.4)], segs=32, mat=M['ground_local']).location = (px, py, 0)
    pw = Acc()
    for k in range(5):
        a0 = 2 * math.pi * k / 5; a1 = 2 * math.pi * (k + 1) / 5
        p0 = Vector((px + 17 * math.cos(a0), py + 17 * math.sin(a0), 0.6)); p1 = Vector((px + 17 * math.cos(a1), py + 17 * math.sin(a1), 0.6))
        d = p1 - p0
        pw.box((d.length, 0.7, 1.4), (p0 + p1) / 2, Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'))
    pw.obj('Pelopion_wall', M['stone'], coll=col)
    # great ash altar of Zeus (NE of the temple) + smoke
    ax_, ay_ = 50.0, 44.0
    W.lathe('Altar_prothysis', [(6.5, -0.3), (6.5, 1.0), (5.8, 1.1), (0, 1.1)], segs=36, mat=M['stone']).location = (ax_, ay_, 0)
    W.lathe('Altar_ash', [(5.2, 1.0), (4.0, 3.5), (2.4, 6.2), (1.4, 7.0), (0, 7.1)], segs=36, mat=M['ash']).location = (ax_, ay_, 0)
    W.box('Altar_steps', (3.0, 2.2, 1.1), (ax_, ay_ - 6.6, 0.5), M['stone'])
    sm = W.lathe('AltarSmoke', [(1.2, 0.0), (2.0, 6), (3.5, 14), (5.5, 24), (6.0, 30), (0.0, 30.5)], segs=16, mat=M['smoke'])
    sm.location = (ax_, ay_, 7.0); sm.rotation_euler = (0.12, -0.18, 0)
    fire = Acc(); fire.ell((ax_, ay_, 7.15), (1.0, 1.0, 0.35), sub=2); fire.obj('AltarEmbers', M['embers'], coll=col)
    # treasuries on the terrace below Kronos hill (facing south)
    for i, x in enumerate(np.linspace(-30, 78, 9)):
        y = 140.0
        z = float(height_fn(np.array([x]), np.array([y]))[0])
        w_, d_ = random.uniform(6.5, 8.5), random.uniform(9.5, 12.5)
        W.box('Treasury%d_base' % i, (w_ + 1.2, d_ + 1.2, 1.4), (x, y, z - 0.2), M['stone'])
        W.box('Treasury%d' % i, (w_, d_ - 2.2, 6.0), (x, y + 1.1, z + 3.5), st)
        for sx in (-1, 1):
            W.instance(tmpl, (x + sx * w_ * 0.2, y - d_ / 2 + 0.6, z + 0.5), (0, 0, 0), (0.33, 0.33, 0.56), col)
        W.box('Treasury%d_ent' % i, (w_, d_, 1.2), (x, y, z + 6.5 + 0.6), st)
        r = W.prism_x('Treasury%d_roof' % i, d_ + 0.4, w_ + 0.6, (w_ + 0.6) / 2 * math.tan(math.radians(15)), (0, 0, 0), M['tile'])
        r.rotation_euler = (0, 0, math.pi / 2); r.location = (x, y, z + 7.7)
    # terrace retaining wall
    W.box('TerraceWall', (120, 2.0, 4.0), (24, 131, 0.8), M['stone'])
    # Altis precinct wall (low), gaps for gates
    wa = Acc()
    for (x0, y0, x1, y1) in [(-75, -55, 105, -55), (105, -55, 105, 128), (-75, -55, -75, 128)]:
        d = Vector((x1 - x0, y1 - y0, 0)); n = int(d.length / 10)
        for k in range(n):
            if k in (n // 2, n // 2 + 1) and x0 != x1:
                continue
            p = Vector((x0, y0, 0)) + d * ((k + 0.5) / n)
            wa.box((d.length / n if x0 != x1 else 0.8, d.length / n if x0 == x1 else 0.8, 1.6), (p.x, p.y, 0.6))
    wa.obj('AltisWall', M['stone'], coll=col)
    # Pheidias' workshop just west of the temple (outside the Altis wall)
    W.box('Workshop', (32, 14.5, 13.0), (-97, -2, 6.3), st)
    W.prism_x('Workshop_roof', 33, 15.5, 7.75 * math.tan(math.radians(15)), (-97, -2, 12.8), M['terracotta'])
    # Bouleuterion (two apsidal halls, south, 6th-5th c.)
    for k, y in enumerate((-78, -100)):
        W.box('Bouleuterion%d' % k, (30, 13, 6.5), (20, y, 3.1), st)
        W.prism_x('BouleuterionRoof%d' % k, 30.5, 13.8, 6.9 * math.tan(math.radians(15)), (20, y, 6.35), M['terracotta'])
    # bronze votive statues on stepped bases along the processional ways
    vb = [figure('Votive%d' % i, random.uniform(1.9, 2.3), M['bronze_new'], pose=p, subdiv=1)
          for i, p in enumerate(['stand', 'stride', 'offer', 'fight'])]
    for v in vb:
        W.hide_template(v)
    rnd = random.Random(31)
    vbases = Acc()
    spots = []
    for i in range(34):
        side = rnd.random()
        if side < 0.4:
            x, y = rnd.uniform(36, 95), rnd.choice([-1, 1]) * rnd.uniform(9, 30)
        elif side < 0.7:
            x, y = rnd.uniform(-60, 40), rnd.uniform(22, 38)
        else:
            x, y = rnd.uniform(-40, 30), rnd.uniform(-45, -22)
        if (x - ax_) ** 2 + (y - ay_) ** 2 < 120:
            continue
        spots.append((x, y))
        vbases.box((1.3, 1.3, 0.5), (x, y, 0.25)); vbases.box((1.0, 1.0, 1.1), (x, y, 1.05))
        W.instance(rnd.choice(vb), (x, y, 1.6), (0, 0, rnd.uniform(0, 6.3)), 1.0, col)
    vbases.obj('VotiveBases', M['marble'], coll=col)
    return spots


def build_vegetation(M):
    col = W.coll('Vegetation')
    bark = M['bark']
    plane_l = W.mat_leaf('PlaneLeaf', '#556B2C', var_color='#6F8236')
    olive_l = W.mat_leaf('OliveLeaf', '#7C8463', var_color='#9AA07E')
    poplar_l = W.mat_leaf('PoplarLeaf', '#7A8A5A', var_color='#B8C2A2')
    pine_l = W.mat_leaf('PineLeaf', '#3B4A28', var_color='#4E5C30')
    cyp_l = W.mat_leaf('CypLeaf', '#2F3D22', var_color='#3E4C2A')
    olean_l = W.mat_leaf('OleanderLeaf', '#4E6A30', var_color='#C7708A')
    planes = [W.make_tree('Plane%d' % i, height=random.uniform(16, 20), crown_r=7.5, kind='broadleaf', seed=60 + i, mats=(M['plane_bark'], plane_l), trunk_r=0.55, clumps=18) for i in range(3)]
    olives = [W.make_tree('WildOlive%d' % i, height=random.uniform(5.5, 7), crown_r=3.6, kind='olive', seed=70 + i, mats=(bark, olive_l), trunk_r=0.3) for i in range(3)]
    poplars = [W.make_tree('Poplar%d' % i, height=random.uniform(15, 19), crown_r=2.8, kind='poplar', seed=80 + i, mats=(M['poplar_bark'], poplar_l), trunk_r=0.35) for i in range(2)]
    pines = [W.make_tree('AleppoPine%d' % i, height=random.uniform(10, 14), crown_r=4.5, kind='broadleaf', seed=90 + i, mats=(bark, pine_l), trunk_r=0.35, clumps=10, crown_flat=0.55) for i in range(3)]
    cyps = [W.make_tree('Cypress%d' % i, height=random.uniform(11, 14), crown_r=1.6, kind='cypress', seed=95 + i, mats=(bark, cyp_l)) for i in range(2)]
    oleanders = [W.make_tree('Oleander%d' % i, height=2.6, crown_r=1.8, kind='broadleaf', seed=99 + i, mats=(bark, olean_l), trunk_r=0.08, clumps=8) for i in range(2)]
    reeds = [W.make_reeds('Reeds%d' % i, n=80, radius=2.4, height=2.6, mat=W.mat_leaf('Reed', '#8A8A4A', var_color='#B0A060'), seed=110 + i) for i in range(2)]
    for o in planes + olives + poplars + pines + cyps + oleanders + reeds:
        W.hide_template(o)

    def avoid(x, y):
        if abs(x) < 48 and abs(y) < 24:
            return True
        if 30 < x < 115 and abs(y) < 22:
            return True
        if (x + 62) ** 2 / 33 ** 2 + (y - 95) ** 2 / 14 ** 2 < 1:
            return True
        if (x - 50) ** 2 + (y - 44) ** 2 < 15 ** 2:
            return True
        if abs(x + 97) < 20 and abs(y + 2) < 11:
            return True
        if 120 < y < 152 and -40 < x < 90:
            return True
        if abs(x - 20) < 20 and -110 < y < -70:
            return True
        return False
    # Altis groves: plane trees (main shade), white poplars, a few wild olives
    def altis(r):
        return r.uniform(-72, 102), r.uniform(-52, 125)
    W.scatter(planes * 3 + poplars + olives, 85, altis, height_fn, seed=5, scale=(0.8, 1.15), collection=col, avoid_fn=avoid)
    # the sacred wild olive (kallistephanos) near the opisthodomos
    for (x, y) in [(-44, 12), (-47, -6), (-41, -15)]:
        W.instance(olives[0], (x, y, 0), (0, 0, random.uniform(0, 6)), 1.1, col)
    # Pelopion trees
    for k in range(6):
        a = k * 1.05
        W.instance(planes[k % 3] if k % 2 else poplars[0], (-22 + 9 * math.cos(a), 52 + 9 * math.sin(a), 1.2), (0, 0, a), 0.8, col)
    # Kladeos & Alpheios banks: planes, poplars, oleander, reeds
    def kladeos(r):
        y = r.uniform(-420, 200)
        return -205 + 14 * math.sin(y / 80.0) + r.choice([-1, 1]) * r.uniform(12, 30), y
    W.scatter(planes + poplars * 2 + oleanders, 150, kladeos, height_fn, seed=6, scale=(0.8, 1.2), collection=col)
    def alph(r):
        x = r.uniform(-1500, 1500)
        yc = -420 + 45 * math.sin(x / 320.0) + 20 * math.sin(x / 97.0)
        return x, yc + r.choice([-1, 1]) * r.uniform(45, 90)
    W.scatter(planes + poplars * 2 + oleanders * 2, 520, alph, height_fn, seed=7, scale=(0.7, 1.2), collection=col)
    W.scatter(reeds, 260, alph, height_fn, seed=8, scale=(0.8, 1.3), collection=col)
    # Kronos hill: Aleppo pine with some cypress
    def kronos(r):
        a = r.uniform(0, 2 * math.pi); rr = 140 * math.sqrt(r.uniform(0.0, 1))
        return -5 + 1.1 * rr * math.cos(a), 300 + 0.9 * rr * math.sin(a)
    W.scatter(pines * 4 + cyps, 620, kronos, height_fn, seed=9, scale=(0.75, 1.2), collection=col,
              avoid_fn=lambda x, y: y < 160)
    # olive groves and scattered oaks in the valley
    def valley(r):
        return r.uniform(-1200, 1400), r.uniform(-360, 900)
    W.scatter(olives * 4 + planes + pines, 2400, valley, height_fn, seed=10, scale=(0.8, 1.2), collection=col,
              avoid_fn=lambda x, y: (-90 < x < 120 and -70 < y < 170) or (150 < x < 400 and 80 < y < 155))
    def south(r):
        return r.uniform(-2500, 2500), r.uniform(-1600, -700)
    W.scatter(pines * 2 + olives, 900, south, height_fn, seed=11, scale=(0.9, 1.3), collection=col)


def build_people(M):
    mc = {}
    col = W.coll('People')
    skins = ['#B9845A', '#A87850', '#9A6A45', '#8E5B3A', '#B07C55']
    cloths = ['#D9CDB0', '#D9CDB0', '#9E3B2E', '#D9A23A', '#3E5C8A', '#6B4A2E', '#D9CDB0']
    rnd = random.Random(7)

    def pilgrim(name, seed, kind='pilgrim'):
        r = random.Random(seed)
        if kind == 'hellanodikes':
            return W.make_person(name, r.uniform(1.66, 1.76), skin=r.choice(skins), garment='chiton', cloth='#D9CDB0',
                                 cloak_color='#5A2346', beard=True, headgear='fillet', headgear_color='#D9CDB0',
                                 mats_cache=mc, collection=col, seed=seed)
        if kind == 'priest':
            return W.make_person(name, r.uniform(1.66, 1.74), skin=r.choice(skins), garment='robe', cloth='#ECE6D6',
                                 beard=True, headgear='fillet', headgear_color='#5E7A3A', mats_cache=mc, collection=col, seed=seed)
        g = r.choice(['chiton', 'chiton', 'himation', 'tunic'])
        c = r.choice(cloths)
        return W.make_person(name, r.uniform(1.6, 1.76), skin=r.choice(skins), garment=g, cloth=c,
                             cloth2=r.choice(cloths) if g == 'himation' else None,
                             cloak_color=r.choice(cloths) if (g == 'chiton' and r.random() < 0.5) else None,
                             beard=r.random() < 0.8, hair=r.choice(['#1A1410', '#2A1C12', '#3A2A1C']),
                             headgear=r.choice([None, None, None, 'petasos', 'fillet']), headgear_color='#8A6A3A',
                             belt_color='#6B4A2E' if r.random() < 0.4 else None, mats_cache=mc, collection=col, seed=seed)
    # walkers on the ramp and the east forecourt (shot 2)
    for i in range(11):
        y = rnd.uniform(-2.2, 2.2)
        x0 = 47 + i * 2.6 + rnd.uniform(-0.8, 0.8)
        pts = [(x0, y, 0.0)]
        if x0 > HX + 13.5:
            pts.append((HX + 13.5, y, 0.0))
        pts += [(HX + 0.9, y * 0.6, SZ), (HX - 6, y * 0.6, SZ), (CX1 + 2, y * 0.4, SZ)]
        p = pilgrim('Walker%d' % i, 100 + i, 'hellanodikes' if i == 3 else 'pilgrim')
        W.walk(p, pts, speed=rnd.uniform(0.9, 1.15))
    # pilgrims entering the cella through the door (shot 3 silhouettes)
    for i in range(3):
        y = (-0.8, 0.7, -0.1)[i]
        p = pilgrim('Entrant%d' % i, 150 + i)
        W.walk(p, [(CX1 + 4.5 + i * 1.6, y, SZ), (CX1 - 9, y * 0.5, SZ)], speed=0.75)
    # static crowds outside (baked & instanced)
    statics = [W.bake_person(pilgrim('Stat%d' % i, 200 + i, 'hellanodikes' if i == 0 else ('priest' if i == 1 else 'pilgrim')),
                             'StaticPilgrim%d' % i) for i in range(9)]
    for s in statics:
        W.hide_template(s)
    for i in range(110):
        r = rnd.random()
        if r < 0.35:   # around the altar
            a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(8, 16)
            x, y = 50 + rr * math.cos(a), 44 + rr * math.sin(a)
            rz = math.atan2(-(50 - x), (44 - y)) + math.pi
        elif r < 0.65:   # east forecourt
            x, y = rnd.uniform(36, 70), rnd.uniform(-16, 16); rz = math.radians(-90) + rnd.uniform(-0.8, 0.8)
        elif r < 0.8:  # along the south flank
            x, y = rnd.uniform(-30, 30), rnd.uniform(-22, -16.5); rz = rnd.uniform(0, 6.3)
        else:
            x, y = rnd.uniform(-60, 95), rnd.uniform(25, 120); rz = rnd.uniform(0, 6.3)
        if abs(x) < HX + 1.5 and abs(y) < HY + 1.5:
            continue
        W.instance(rnd.choice(statics[2:] + statics[:1]), (x, y, float(height_fn(np.array([x]), np.array([y]))[0])), (0, 0, rz), 1.0, col)
    # interior: priest beside the base, phaidryntai tending the oil, awed pilgrims
    W.instance(statics[1], (-2.95, 1.9, SZ), (0, 0, math.radians(60)), 1.0, col)
    ph = [W.bake_person(W.make_person('Phaidryntes%d' % i, 1.7, skin='#A87850', garment='tunic', cloth='#ECE6D6', beard=i == 0,
                                      belt_color='#6B4A2E', mats_cache=mc, collection=col, seed=300 + i), 'PhaidBaked%d' % i) for i in range(2)]
    for p_, (x, y, r) in zip(ph, [(POOL_X1 + 0.5, -2.5, -60), (-1.0, POOL_Y + 0.45, 0)]):
        p_.location = (x, y, SZ); p_.rotation_euler = (0, 0, math.radians(r))
    vess = Acc(); vess.uvs((POOL_X1 + 0.3, -2.1, SZ + 0.85), (0.14, 0.14, 0.18), u=12, v=8)
    vess.obj('OilJug', M['terracotta_paint'], smooth=True, coll=col)
    for (x, y, r, k) in [(5.0, 4.9, -100, 2), (9.4, -2.7, -80, 3), (9.6, 0.4, -95, 4), (2.0, 5.4, -110, 5),
                         (-6.5, 5.0, -150, 6), (11.5, -4.8, -70, 7), (4.6, -5.2, -60, 8)]:
        W.instance(statics[k], (x, y, SZ), (0, 0, math.radians(r)), 1.0, col)


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------

QUAL = ['thumb']


def set_exposure(v, keys=None, spp_mult=1.0):
    def f():
        sc = bpy.context.scene
        sc.cycles.samples = int(round(W.QUALITY[QUAL[0]][2] * spp_mult))
        interior = spp_mult > 1.0
        sc.cycles.sample_clamp_indirect = 1.5 if interior else 8.0
        sc.cycles.blur_glossy = 2.0 if interior else 1.0
        if sc.animation_data:
            sc.animation_data_clear()
        sc.view_settings.exposure = v
        if keys:
            for fr, val in keys:
                sc.view_settings.exposure = val
                sc.view_settings.keyframe_insert('exposure', frame=fr)
    return f


def build(quality):
    W.reset(seed=3)
    QUAL[0] = quality
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.12, sun_strength=5.0, aerosol=2.4, air=1.0,
          ground_color='#B8A27A', sun_kelvin=3900)
    W.set_fog(dist=2600, color='#D9CBB0', strength=1.0, maxf=0.85, start=120)

    M = {}
    M['stucco'] = W.mat('Stucco', '#E6DECD', rough=0.7, var=0.05, var_scale=0.6, bump=0.05, bump_scale=6,
                        dirt=0.12, dirt_color='#C9BBA0')
    M['stucco_cap'] = W.mat('StuccoCap', '#E8E0CF', rough=0.65, var=0.04, var_scale=0.8)
    M['wall'] = mat_zband('CellaWallPaint', '#7A2A22', '#E3D8C2', SZ + 1.4)
    M['wall_plain'] = W.mat('InteriorStucco', '#DCCFB6', rough=0.75, var=0.05, var_scale=1.0)
    M['stone'] = W.mat('ShellyLimestone', '#C2B391', rough=0.85, var=0.12, var_scale=1.5, bump=0.3, bump_scale=10,
                       courses=dict(h=0.5, w=0.015, depth=0.15, vjoint=1.2, block_var=0.05))
    M['floor'] = W.mat('CellaFloor', '#CFC4AE', rough=0.55, var=0.06, var_scale=0.8,
                       courses=dict(h=1e6, w=0, depth=0))
    M['marble'] = W.mat('ParianMarble', '#EFEBE2', rough=0.45, var=0.03, var_scale=1.0, sss=0.15, sss_radius=(0.9, 0.8, 0.7))
    M['pmarble'] = W.mat('PedimentMarble', '#EDE7DA', rough=0.5, var=0.03, var_scale=2.0)
    M['pmarble_paint'] = W.mat('PedimentPainted', '#7D8CA6', rough=0.6, var=0.2, var_scale=3.0, var_color='#A8746A')
    M['tile'] = W.mat('MarbleTiles', '#EFEBE2', rough=0.45, var=0.05, var_scale=0.6, dirt=0.05, dirt_color='#BDB39F')
    M['blue'] = W.mat('PaintBlue', '#1F4E9A', rough=0.6)
    M['red'] = W.mat('PaintRed', '#A8322A', rough=0.6)
    M['ochre'] = W.mat('PaintOchre', '#C99A3A', rough=0.6)
    M['triglyph'] = W.mat('TriglyphBlue', '#1B2436', rough=0.55)
    M['eggdart'] = mat_bands('EggDart', '#A8322A', '#1F4E9A', period=0.36)
    M['ceiling_wood'] = W.mat('CeilingWood', '#4A3020', rough=0.7, var=0.15, var_scale=4)
    M['coffer'] = mat_coffer('Coffers')
    M['bronze'] = W.mat('Bronze', '#8C5A2B', rough=0.35, metal=1.0, var=0.15, var_scale=3)
    M['bronze_dark'] = W.mat('BronzeDark', '#5A3A1E', rough=0.4, metal=1.0)
    M['bronze_new'] = W.mat('VotiveBronze', '#9A6A3A', rough=0.32, metal=1.0, var=0.2, var_scale=2, var_color='#6E4A2A')
    M['gold'] = W.mat('Gold', '#F2BE55', rough=0.25, metal=1.0, bump=0.08, bump_scale=10)
    M['gold_hair'] = W.mat('GoldHair', '#F6D27A', rough=0.24, metal=1.0, bump=0.35, bump_scale=14)
    M['gold_relief'] = W.mat('GoldRelief', '#E8B24C', rough=0.3, metal=1.0, bump=1.0, bump_scale=5)
    M['gold_bronze'] = W.mat('GiltBronze', '#E3AE4E', rough=0.28, metal=1.0, var=0.1, var_scale=2)
    M['himation'] = mat_himation('Himation')
    M['ivory'] = W.mat('Ivory', '#E9DCC2', rough=0.3, sss=0.6, sss_radius=(1.0, 0.65, 0.4), var=0.04, var_scale=1.5,
                       spec=0.5, coat=0.15, courses=dict(h=0.62, w=0.006, depth=0.12, vjoint=0.48))
    M['ebony'] = W.mat('Ebony', '#1C1410', rough=0.35, var=0.15, var_scale=8, coat=0.3)
    M['purple'] = W.mat('PurpleCloth', '#4A1C3A', rough=0.9)
    M['gem_red'] = W.mat('GemRed', '#8A1C2B', rough=0.02)
    M['gem_blue'] = W.mat('GemBlue', '#2A5DA8', rough=0.02)
    for g in (M['gem_red'], M['gem_blue']):
        principled(g).inputs['Transmission Weight'].default_value = 0.6
    M['enamel_blue'] = W.mat('EnamelBlue', '#2E6DB0', rough=0.08)
    M['olive_glass'] = W.mat('OliveGlass', '#4E7A3A', rough=0.08, metal=0.3)
    M['eye'] = W.mat('EyeStone', '#1A1612', rough=0.1)
    M['eye_white'] = W.mat('EyeGlassWhite', '#CFC6B4', rough=0.12)
    M['red_ribbon'] = W.mat('RibbonRed', '#A8322A', rough=0.5)
    M['blackstone'] = W.mat('BlackStone', '#26272A', rough=0.4, var=0.08, var_scale=2.0)
    M['oil'] = mat_oil('OliveOil')
    M['panainos_blue'] = W.mat('PanainosBlue', '#1B2E66', rough=0.7)
    M['panainos_paint'] = W.mat('PanainosPaint', '#1B2E66', rough=0.7, var=0.6, var_scale=1.2, var_color='#B07A3A')
    M['flame'] = W.mat_emission('Flame', W.blackbody_rgb(1800) + (1,), 25.0)
    M['smoke'] = mat_smoke('AltarSmoke')
    M['embers'] = W.mat_emission('Embers', '#FF6A1E', 6.0, fog=True)
    M['ash'] = W.mat('Ash', '#9D978C', rough=0.95, var=0.2, var_scale=0.8, bump=0.4, bump_scale=3)
    M['mudbrick'] = W.mat('Mudbrick', '#B08E66', rough=0.9, var=0.1, var_scale=1.2)
    M['terracotta'] = W.mat('Terracotta', '#A65A3A', rough=0.7, var=0.12, var_scale=1.5)
    M['terracotta_paint'] = W.mat('TerracottaPaint', '#B8663E', rough=0.6, var=0.3, var_scale=4, var_color='#1A1A1A')
    M['wood_paint'] = W.mat('PaintedWood', '#6B3A22', rough=0.7, var=0.3, var_scale=2, var_color='#1F4E9A')
    M['bark'] = W.mat('Bark', '#5A4A3A', 0.9)
    M['plane_bark'] = W.mat('PlaneBark', '#9A9278', 0.85, var=0.4, var_scale=3, var_color='#6E6A50')
    M['poplar_bark'] = W.mat('PoplarBark', '#C8C4B4', 0.85, var=0.3, var_scale=4, var_color='#6A6658')
    ground = W.mat_ground('AltisGround', ['#968652', '#757040', '#8A7C4C'], scale=0.01, detail_scale=0.25,
                          slope_rock='#9C8862', bump=0.3, bump_scale=2.0, low=(-2.2, 0.5, '#7C7A48', '#8C8456'))
    M['ground_local'] = W.mat('PelopionGrass', '#9C9058', rough=0.95, var=0.25, var_scale=0.5, var_color='#7A7A44')

    W.terrain('Terrain', height_fn, half_extent=6000, n=700, center=(0, 0), mat=ground, core=0.06, power=2.6)
    W.water_plane('Rivers', 14000, WATER_Z, W.mat_water('Alpheios', color='#5A6A4E', rough=0.06, wave_scale=0.5,
                                                         wave_strength=0.3, anim_speed=0.01), loc=(0, 0))

    build_temple(M)
    build_cella(M)
    build_statue(M)
    build_altis(M)
    build_vegetation(M)
    build_people(M)

    # birds: black kite circling, swallows over the Altis
    rt, wg = W.make_bird('Kite', span=1.5, color='#2E241C')
    W.fly_circle(rt, wg, (30, -40), 70, 70, period_s=26, glide=True, flap_hz=0.4)
    for i in range(6):
        rt, wg = W.make_bird('Swallow%d' % i, span=0.32, color='#1C2030')
        W.fly_circle(rt, wg, (random.uniform(20, 70), random.uniform(-20, 20)), random.uniform(8, 18), random.uniform(6, 14),
                     period_s=random.uniform(4, 7), phase=random.uniform(0, 6), flap_hz=5)

    # ---------------- shots (60 s) ----------------
    Z = SZ
    head = UH(0.02, 0, 0.80)
    nike = U(0.38, -0.29, 0.43) + Vector((0, 0, 1.1))
    eagle_p = Vector((U(0.10, 0.42, 0.58).x, U(0.10, 0.42, 0.58).y, SZ + 11.7))
    shots = [
        # 1: valley establishing - descending drone from over the Alpheios toward the Altis
        W.Shot('valley', 0, 9, [(0, (175, -420, 118), (-5, 40, 4), 24),
                                (9, (115, -175, 46), (-5, 25, 8), 24)], setup=set_exposure(EXT_EXPOSURE)),
        # 2: east facade - slow dolly up the axis behind pilgrims, tilting up to the pediment and Nike acroterion
        W.Shot('east_front', 9, 9, [(0, (84, -9, 2.2), (32, 0, 8.0), 35),
                                    (9, (60, -4.5, 2.6), (32, 0, ENT_TOP + 2.0), 35)], setup=set_exposure(EXT_EXPOSURE)),
        # 3: threshold - push through the bronze doors; exposure adapts to the dark cella
        W.Shot('threshold', 18, 8, [(0, (27.5, 0.6, Z + 1.7), (-8, 0, Z + 6.0), 28),
                                    (8, (11.5, 0.2, Z + 1.9), (-8, 0, Z + 6.8), 28)],
               setup=set_exposure(EXT_EXPOSURE, [(1, 0.3), (70, 0.6), (192, INT_EXPOSURE)], spp_mult=INT_SPP)),
        # 4: cella and pool - low crane over the oil; the gold is seen reflected before the god himself
        W.Shot('pool', 26, 10, [(0, (6.6, -1.3, Z + 1.7), (-2.6, -0.2, Z + 0.9), 35),
                                (5, (6.9, -1.1, Z + 2.3), (-3.2, 0, Z + 1.8), 35),
                                (10, (7.8, -0.6, Z + 3.8), (-8.0, 0, Z + 7.6), 35)],
               setup=set_exposure(INT_EXPOSURE, spp_mult=INT_SPP)),
        # 5: reveal - 18 mm at eye height on the pool kerb, tilt from the footstool lions to the face
        W.Shot('reveal', 36, 10, [(0, (-2.3, -2.75, Z + 1.75), (-4.6, -0.3, Z + 1.5), 18),
                                  (10, (-1.6, -0.35, Z + 1.75), (head.x + 0.3, 0, head.z - 1.6), 18)],
               setup=set_exposure(INT_EXPOSURE, spp_mult=INT_SPP)),
        # 6: detail - 85 mm crane at gallery height: Nike on the palm, rack across to the eagle sceptre
        W.Shot('detail', 46, 8, [(0, (4.6, -3.5, Z + 9.4), tuple(nike.lerp(head, 0.62)), 50),
                                 (8, (2.4, -3.3, Z + 9.7), tuple(nike.lerp(head, 0.68)), 50)], fstop=5.6,
               setup=set_exposure(INT_EXPOSURE - 0.55, spp_mult=INT_SPP)),
        # 7: pull back to the door - the god fills the cella
        W.Shot('pullback', 54, 6, [(0, (3.0, 0, Z + 2.2), (-8.5, 0, Z + 8.6), 30),
                                   (6, (14.3, 0, Z + 2.4), (-8.5, 0, Z + 7.4), 30)],
               setup=set_exposure(INT_EXPOSURE, spp_mult=INT_SPP)),
    ]
    return shots
