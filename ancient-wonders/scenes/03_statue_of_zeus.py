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
from mathutils import Quaternion

SUN_ELEV, SUN_AZ = 15.0, 88.5
SUNSHAFT_W = 300.0
SUNSHAFT_POOL_W = 200.0
ENTRANT_RAKE_W = 2500.0          # r7: raking fill linked to the shot-3 entrants only (garment folds)
POOL_CLAMP = 2.5               # r6: clamp direct in shot 4 only (sun-slab kerb no longer clips)
CELLA_FILL_W = 110.0            # r6 (light r5): 55 -> 110 W at 5500 K, a cool counter-note in shots 5-7
GLINT_W = 120.0                 # r6: iris catchlight (EyeGlint)
# r5 (light r4 [major]): was 18.5 / 86. Ray casts from the cella floor toward the sun showed that at 18.5 / 86
# the beam through the door was clipped by the front architrave and the pronaos columns before it reached the
# pool. At 15 / 88.5 (some 15-20 min earlier in the morning) an unbroken slab of
# sun runs from the threshold across the floor, over the pool and onto the base front and the footstool.
RENDER = dict(exposure=0.0)
EXT_EXPOSURE = -0.25
INT_EXPOSURE = 0.9
# subjects for lib/motion_check.py crop warnings
SUBJECTS = {'valley': ['RoofBody'], 'east_front': ['Tympanum1'], 'threshold': ['Zeus_head', 'Zeus_body'],
            'pool': ['FootstoolFrieze'], 'reveal': ['Zeus_head'], 'detail': ['Nike_head', 'Nike_feet', 'Zeus_head'],
            'closing': ['Zeus_body', 'Nike_head']}
SIDE_EXPOSURE = 0.7              # shots 6/7: a touch lower-key than the reveal
INT_SPP = 2.0
DETAIL_SPP = 0.7                 # r5b: shot 6 (f/0.14 DOF) at plain final samples (denoised), for the frame budget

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
    """Hammered gold drapery strewn with small glass inlays (Pausanias 5.11.1: 'figures of animals and the
    flowers of the lily'): pale three-lobed lilies and, in about a fifth of the cells, coloured animals."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    tc = n.new('ShaderNodeTexCoord')
    SC = 4.0
    vor = n.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = SC
    L.new(tc.outputs['Object'], vor.inputs['Vector'])
    sepc = n.new('ShaderNodeSeparateColor'); L.new(vor.outputs['Color'], sepc.inputs[0])

    def math_(op, a=None, b=None, va=None, vb=None, vc=None, c=None):
        nd = n.new('ShaderNodeMath'); nd.operation = op
        for k, (src, val) in enumerate(((a, va), (b, vb), (c, vc))):
            if src is not None:
                L.new(src, nd.inputs[k])
            elif val is not None:
                nd.inputs[k].default_value = val
        return nd.outputs[0]
    sub = n.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'
    L.new(tc.outputs['Object'], sub.inputs[0]); L.new(vor.outputs['Position'], sub.inputs[1])
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(sub.outputs[0], sep.inputs[0])
    # r5 (history r4): Pausanias 5.11.1, "figures of animals and the flowers of the lily". Each selected cell
    # holds either a three-lobed lily (one upright petal, two reflexed petals curling down, a collar and a
    # stem) in pale glass, or (~20 % of cells) a small walking animal in coloured glass. (u, v) is a
    # pseudo-2D frame in the cell: v = object Z (up), u = the horizontal offset.
    u = math_('MULTIPLY', math_('ADD', sep.outputs['X'], sep.outputs['Y']), vb=0.72 * 3.3)   # ~13 cm motifs
    v = math_('MULTIPLY', math_('ADD', sep.outputs['Z'], math_('MULTIPLY', sep.outputs['X'], vb=0.35)), vb=3.3)
    ua = math_('ABSOLUTE', u)

    def ell(uu, cu, cv, ru, rv, vv=None):
        du = math_('DIVIDE', math_('SUBTRACT', uu, vb=cu), vb=ru)
        dv = math_('DIVIDE', math_('SUBTRACT', vv if vv is not None else v, vb=cv), vb=rv)
        return math_('LESS_THAN', math_('ADD', math_('MULTIPLY', du, du), math_('MULTIPLY', dv, dv)), vb=1.0)
    # lily
    l_up = ell(u, 0.0, 0.1, 0.055, 0.15)
    droop = math_('MULTIPLY', math_('POWER', math_('MAXIMUM', math_('SUBTRACT', ua, vb=0.03), vb=0.0), vb=2.0), vb=3.2)
    vrel = math_('ADD', v, droop)                                   # v + 3.2 (|u|-0.03)^2: petals curl down
    l_side = ell(ua, 0.12, 0.06, 0.11, 0.042, vv=vrel)
    l_col = ell(u, 0.0, -0.04, 0.085, 0.028)
    l_stem = math_('MULTIPLY', math_('LESS_THAN', ua, vb=0.014),
                   math_('MULTIPLY', math_('LESS_THAN', v, vb=-0.04), math_('GREATER_THAN', v, vb=-0.2)))
    lily = math_('MAXIMUM', math_('MAXIMUM', l_up, l_side), math_('MAXIMUM', l_col, l_stem))
    # animal (a walking quadruped: body, neck and head, four legs, tail)
    a_body = ell(u, 0.0, 0.02, 0.15, 0.055)
    a_head = math_('MAXIMUM', ell(u, 0.2, 0.1, 0.05, 0.035), ell(u, 0.15, 0.06, 0.04, 0.05))
    legs = None
    for lu in (-0.11, -0.07, 0.07, 0.11):
        lg = math_('MULTIPLY', math_('LESS_THAN', math_('ABSOLUTE', math_('SUBTRACT', u, vb=lu)), vb=0.014),
                   math_('MULTIPLY', math_('LESS_THAN', v, vb=0.0), math_('GREATER_THAN', v, vb=-0.13)))
        legs = lg if legs is None else math_('MAXIMUM', legs, lg)
    a_tail = ell(u, -0.17, 0.05, 0.045, 0.012)
    animal = math_('MAXIMUM', math_('MAXIMUM', a_body, a_head), math_('MAXIMUM', legs, a_tail))
    is_an = math_('LESS_THAN', sepc.outputs[2], vb=0.2)
    motif = math_('ADD', math_('MULTIPLY', animal, is_an), math_('MULTIPLY', lily, math_('SUBTRACT', b=is_an, va=1.0)))
    centre = l_col
    sel = math_('GREATER_THAN', sepc.outputs[1], vb=0.42)
    msk_n = n.new('ShaderNodeMath'); msk_n.operation = 'MULTIPLY'
    L.new(motif, msk_n.inputs[0]); L.new(sel, msk_n.inputs[1])
    msk = msk_n
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = W.hexc('#3A5E8E')
    e[1].position = 0.4; e[1].color = W.hexc('#4E7A4E')
    e3 = e.new(0.72); e3.color = W.hexc('#8E3A3A')
    L.new(sepc.outputs[0], ramp.inputs['Fac'])
    pmix = n.new('ShaderNodeMix'); pmix.data_type = 'RGBA'          # lilies white glass, animals coloured
    L.new(math_('SUBTRACT', b=is_an, va=1.0), pmix.inputs['Factor'])
    L.new(ramp.outputs['Color'], pmix.inputs['A']); pmix.inputs['B'].default_value = W.hexc('#CBBD92')
    ramp_col = pmix.outputs['Result']
    gold = W.hexc('#E8B85A')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    gmix = n.new('ShaderNodeMix'); gmix.data_type = 'RGBA'
    L.new(nz.outputs['Fac'], gmix.inputs['Factor'])
    gmix.inputs['A'].default_value = gold; gmix.inputs['B'].default_value = W.hexc('#D9A040')
    cmix = n.new('ShaderNodeMix'); cmix.data_type = 'RGBA'
    L.new(msk.outputs[0], cmix.inputs['Factor'])
    L.new(gmix.outputs['Result'], cmix.inputs['A']); L.new(ramp_col, cmix.inputs['B'])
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
    mx.inputs['A'].default_value = W.hexc('#4A6EA6'); mx.inputs['B'].default_value = W.hexc('#E2B04A')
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


# ----------------------------------------------------------------------------
# relief panels: height-field method from film 04 (copied, extended with horse teams)
# ----------------------------------------------------------------------------

R_MARBLE, R_GROUND, R_RED, R_BLUE, R_OCHRE, R_BORDER, R_HAIR = 0, 1, 2, 3, 4, 5, 6
MANTLES = (R_RED, R_BLUE, R_OCHRE)


def _ell(X, Z, cx, cz, ax, az, d, p=0.5):
    q = 1.0 - ((X - cx) / ax) ** 2 - ((Z - cz) / az) ** 2
    return d * np.clip(q, 0, None) ** p


def _rell(X, Z, cx, cz, ax, az, ang, d, p=0.5):
    c, s_ = math.cos(ang), math.sin(ang)
    x = (X - cx) * c + (Z - cz) * s_
    z = -(X - cx) * s_ + (Z - cz) * c
    return d * np.clip(1.0 - (x / ax) ** 2 - (z / az) ** 2, 0, None) ** p, z


def _cap(X, Z, p0, p1, r, d, p=0.5):
    vx, vz = p1[0] - p0[0], p1[1] - p0[1]
    L2 = vx * vx + vz * vz + 1e-12
    t = np.clip(((X - p0[0]) * vx + (Z - p0[1]) * vz) / L2, 0, 1)
    dx = X - (p0[0] + t * vx); dz = Z - (p0[1] + t * vz)
    return d * np.clip(1.0 - (dx * dx + dz * dz) / (r * r), 0, None) ** p


def _folds(phase, amp):
    """Rounded ridges separated by sharp V grooves (what reads as carved drapery)."""
    return amp * (np.abs(np.sin(np.pi * phase)) ** 0.5 - 0.62)


def relief_field(X, Z, kind, f, s, mantle, seed):
    """One standing figure, 1.65*s m tall, feet at Z=0. X: horizontal (+ = viewer's right).
    kind: 'draped' | 'female' | 'veiled' (mantle over the head: Alcestis) | 'hermes' (nude, chlamys,
    petasos, kerykeion) | 'thanatos' (nude winged youth, sword). f: head facing, -1..1 (+-1 = profile).
    Returns height (m, proud of the ground) and region codes (-1 = none)."""
    rnd = random.Random(seed)
    X = X / s; Z = Z / s
    H = np.zeros(X.shape); REG = np.full(X.shape, -1, np.int8)

    def put(h, reg):
        m = h > H
        H[m] = h[m]; REG[m] = reg
        return m
    wl = rnd.choice((-1, 1))                 # weight leg side
    m_ = rnd.choice((-1, 1))                 # side of the mantle-covered shoulder
    nude = kind in ('hermes', 'thanatos')
    female = kind in ('female', 'veiled')
    cx = 0.03 * wl * np.clip(1 - np.abs(Z - 0.95) / 0.55, 0, 1)      # contrapposto hip shift
    zh = 1.53
    hx = 0.012 * f
    if kind == 'thanatos':                   # wings behind (lower relief), feathers in rows
        for sd in (-1, 1):
            w_, zl = _rell(X, Z, sd * 0.3, 1.18, 0.15, 0.44, -sd * 0.38, 0.075)
            w_ = w_ + np.where(w_ > 0, _folds(zl / 0.055, 0.008), 0)
            put(np.clip(w_, 0, None), R_OCHRE)
    if not nude:
        wz = np.interp(Z, [0.0, 0.04, 0.25, 0.55, 0.9, 1.05, 1.2, 1.32, 1.38],
                       [0.0, 0.25, 0.23, 0.2, 0.215 if female else 0.2, 0.175, 0.195, 0.225, 0.0])
        dz = np.interp(Z, [0.0, 0.04, 0.3, 0.9, 1.15, 1.3, 1.38], [0.0, 0.06, 0.09, 0.11, 0.122, 0.112, 0.0])
        q = 1 - ((X - cx) / np.maximum(wz, 1e-3)) ** 2
        put(dz * np.clip(q, 0, None) ** 0.55, R_MARBLE)
        put(_ell(X, Z, 0, 1.3, 0.235, 0.085, 0.112), R_MARBLE)                        # shoulders
        put(_ell(X, Z, -wl * 0.085, 0.52, 0.085, 0.2, 0.118), R_MARBLE)               # free knee
        for sd in (-1, 1):                                                              # toes under the hem
            put(_ell(X, Z, sd * 0.085 + (0.03 * sd if sd == -wl else 0), 0.03, 0.06, 0.032, 0.08), R_MARBLE)
        # covered arm (mantle side)
        put(_cap(X, Z, (m_ * 0.21, 1.3), (m_ * 0.245, 0.98), 0.06, 0.125), R_MARBLE)
        put(_cap(X, Z, (m_ * 0.245, 0.98), (m_ * 0.12, 0.86), 0.055, 0.13), R_MARBLE)
        # chiton folds below the mantle: deep verticals, swinging a little
        zlo = 0.42 + 0.07 * X * m_ + rnd.uniform(-0.04, 0.04)
        wgt = np.clip(H / 0.045, 0, 1)
        ph = (X - cx) / 0.058 + 0.18 * np.sin(Z * 7 + seed)
        ch = Z < zlo
        H += np.where(ch, _folds(ph, 0.02) * wgt, 0)
        # upper chiton (chest): fine radiating folds
        up = Z > 1.0
        H += np.where(up, _folds((X - cx) / 0.032 + (Z - 1.3) * 2 * np.sign(X), 0.006) * wgt, 0)
        # himation: from the hem at zlo up diagonally over the m_ shoulder (veiled: over the head)
        ztop = 1.0 + 0.55 * np.clip((X * m_ + 0.22) / 0.44, 0, 1)
        if kind == 'veiled':
            ztop = np.full(X.shape, 1.9)
        man = (Z > zlo) & (Z < ztop) & (H > 0.01)
        roll = np.clip(1 - np.abs(Z - ztop) / 0.035, 0, 1)
        H += np.where(man, 0.02 + 0.016 * roll, 0)
        # tension folds running diagonally from the shoulder to the hip, sagging into catenaries below
        ph2 = (Z - 1.5 * m_ * X - 3.0 * (X - 0.08 * m_) ** 2) / 0.11 + 0.35 * np.sin(X * 9 + seed) + 0.12 * np.sin(Z * 13)
        amp2 = 0.02 * (0.55 + 0.45 * np.sin(X * 17 + Z * 5 + seed))
        H += np.where(man & (roll < 0.3), _folds(ph2, 1.0) * amp2 * wgt, 0)
        REG[man] = mantle
        REG[man & (Z - zlo < 0.045)] = R_BORDER                                         # painted hem border
        REG[(Z < 0.075) & (H > 0.01) & ~man] = R_BORDER                                 # chiton hem band
        # free arm bent across the chest, hand holding the mantle edge
        put(_cap(X, Z, (-m_ * 0.215, 1.3), (-m_ * 0.25, 1.05), 0.052, 0.13), R_MARBLE)
        put(_cap(X, Z, (-m_ * 0.25, 1.05), (m_ * 0.02, 1.14), 0.047, 0.145), R_MARBLE)
        put(_ell(X, Z, m_ * 0.05, 1.15, 0.045, 0.036, 0.15), R_MARBLE)
        put(_ell(X, Z, m_ * 0.12, 0.84, 0.035, 0.045, 0.135), R_MARBLE)               # other hand
    else:
        put(_ell(X, Z, 0.0, 1.12, 0.19, 0.27, 0.12, 0.45), R_MARBLE)                    # torso
        put(_ell(X, Z, 0.0, 1.31, 0.23, 0.07, 0.11), R_MARBLE)
        put(_ell(X, Z, cx * 0 + 0.03 * wl, 0.88, 0.165, 0.12, 0.115), R_MARBLE)          # pelvis
        for sd in (-1, 1):
            free = sd == -wl
            hip = (sd * 0.085 + 0.03 * wl, 0.88)
            knee = (sd * 0.09 + (-sd * 0.035 if free else 0.0), 0.48)
            ank = (sd * 0.075 + (sd * 0.06 if free else 0.0), 0.09 if free else 0.07)
            put(_cap(X, Z, hip, knee, 0.075, 0.115), R_MARBLE)
            put(_cap(X, Z, knee, ank, 0.055, 0.105), R_MARBLE)
            put(_ell(X, Z, ank[0] + sd * 0.02, 0.035, 0.065, 0.032, 0.09), R_MARBLE)
        # muscle planes: pectorals, abdomen
        H += _ell(X, Z, -0.075, 1.24, 0.08, 0.05, 0.01) + _ell(X, Z, 0.075, 1.24, 0.08, 0.05, 0.01)
        H -= _ell(X, Z, 0.0, 1.05, 0.012, 0.12, 0.006)
        # arms: one hanging (kerykeion / sword), one gesturing
        put(_cap(X, Z, (-m_ * 0.215, 1.3), (-m_ * 0.26, 1.02), 0.052, 0.12), R_MARBLE)
        put(_cap(X, Z, (-m_ * 0.26, 1.02), (-m_ * 0.27, 0.8), 0.045, 0.12), R_MARBLE)
        put(_ell(X, Z, -m_ * 0.27, 0.76, 0.035, 0.045, 0.125), R_MARBLE)
        put(_cap(X, Z, (m_ * 0.215, 1.3), (m_ * 0.3, 1.08), 0.052, 0.125), R_MARBLE)
        put(_cap(X, Z, (m_ * 0.3, 1.08), (m_ * 0.4, 1.2), 0.045, 0.13), R_MARBLE)
        put(_ell(X, Z, m_ * 0.43, 1.22, 0.04, 0.035, 0.13), R_MARBLE)
        # chlamys pinned at the shoulder, falling behind the gesturing arm
        ch_ = _ell(X, Z, m_ * 0.2, 1.08, 0.15, 0.32, 0.125, 0.45) + _cap(X, Z, (-0.22, 1.34), (0.22, 1.3), 0.045, 0.002)
        ch_ = np.maximum(ch_, _cap(X, Z, (-0.22, 1.34), (0.22, 1.3), 0.045, 0.127))
        mm = put(ch_, mantle)
        H += np.where(mm, _folds((X - m_ * 0.2) / 0.05 + 0.3 * Z, 0.012) * np.clip(H / 0.05, 0, 1), 0)
        if kind == 'hermes':     # kerykeion in the hanging hand
            put(_cap(X, Z, (-m_ * 0.27, 0.72), (-m_ * 0.3, 1.36), 0.014, 0.14), R_OCHRE)
            put(_ell(X, Z, -m_ * 0.3, 1.4, 0.035, 0.04, 0.14), R_OCHRE)
        else:                    # sheathed sword
            put(_cap(X, Z, (-m_ * 0.27, 0.78), (-m_ * 0.12, 0.46), 0.022, 0.13), R_OCHRE)
    # neck, head with simple classical face planes
    put(_cap(X, Z, (0.0, 1.33), (hx, 1.46), 0.05, 0.1), R_MARBLE)
    if kind == 'veiled':
        put(_ell(X, Z, hx - f * 0.02, zh + 0.025, 0.135, 0.16, 0.135), mantle)
    hd = _ell(X, Z, hx, zh, 0.09 + 0.014 * abs(f), 0.118, 0.152)
    put(hd, R_MARBLE)
    inh = hd > 0
    if abs(f) > 0.6:            # profile: brow, nose and chin on the silhouette
        put(_ell(X, Z, hx + f * 0.1, zh + 0.035, 0.022, 0.016, 0.125), R_MARBLE)
        put(_ell(X, Z, hx + f * 0.11, zh - 0.008, 0.026, 0.028, 0.12), R_MARBLE)
        put(_ell(X, Z, hx + f * 0.088, zh - 0.072, 0.028, 0.026, 0.115), R_MARBLE)
        H -= _ell(X, Z, hx + f * 0.07, zh + 0.012, 0.016, 0.009, 0.012)                # eye
        H -= _ell(X, Z, hx + f * 0.085, zh - 0.045, 0.018, 0.004, 0.008)               # lips
    else:                       # three-quarter / frontal
        H += _ell(X, Z, hx + f * 0.05, zh - 0.008, 0.017, 0.036, 0.024)                # nose ridge
        H += _ell(X, Z, hx + f * 0.03, zh + 0.035, 0.07, 0.012, 0.01)                  # brow
        for e in (-1, 1):
            H -= _ell(X, Z, hx + f * 0.05 + e * 0.034 * (1 - 0.35 * abs(f)), zh + 0.014, 0.017, 0.01, 0.012)
        H -= _ell(X, Z, hx + f * 0.05, zh - 0.046, 0.02, 0.005, 0.007)                 # mouth
        H += _ell(X, Z, hx + f * 0.042, zh - 0.083, 0.03, 0.02, 0.012)                 # chin
    if kind == 'veiled':
        REG[inh & ((Z > zh + 0.06) | (f * (X - hx) < -0.06))] = mantle
    else:
        hair = inh & ((Z > zh + 0.042 - 0.02 * np.abs(X - hx) / 0.09) | ((f * (X - hx) < -0.04) & (abs(f) > 0.3)))
        H += np.where(hair, 0.006 * np.sin(X * 280 + Z * 60) * np.sin(Z * 240), 0)
        REG[hair] = R_HAIR
        if female:              # bun at the back of the head
            put(_ell(X, Z, hx - (f if f else 1) * 0.095, zh + 0.03, 0.05, 0.045, 0.125), R_HAIR)
        if kind == 'hermes':    # petasos
            put(_ell(X, Z, hx, zh + 0.1, 0.16, 0.024, 0.15), mantle)
            put(_ell(X, Z, hx, zh + 0.12, 0.085, 0.045, 0.16), mantle)
    H = np.clip(H, 0, None) * s
    REG[H < 0.003] = -1
    return H, REG


def _blur1(a, sig, axis, wrap):
    r = int(3 * sig) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    pad = [(0, 0)] * a.ndim; pad[axis] = (r, r)
    ap = np.pad(a, pad, mode='wrap' if wrap else 'edge')
    out = np.zeros_like(a)
    n = a.shape[axis]
    for i, kv in enumerate(k):
        out += kv * np.take(ap, np.arange(i, i + n), axis=axis)
    return out


def relief_heights(U, Zs, figs, wrap_L=None, depth=1.0, fillet=0.03):
    """Combine figures on a U x Z grid. figs: (u0, z0, kind, f, s, mantle, seed)."""
    UU, ZZ = np.meshgrid(U, Zs, indexing='ij')
    H = np.zeros(UU.shape); REG = np.full(UU.shape, -1, np.int8)
    for (u0, z0, kind, f, s, mantle, seed) in figs:
        X = UU - u0
        if wrap_L:
            X = (X + wrap_L / 2) % wrap_L - wrap_L / 2
        kb = kind.split('|')[0]
        rows = np.where(np.abs(X[:, 0]) < (1.45 if kb in ('horse', 'chariot', 'rider', 'greek', 'amazon', 'fallen') else
                                           0.8 if kb in ('seated', 'seated_f') else 0.62) * s)[0]
        if len(rows) == 0:
            continue
        h, r = relief_any(X[rows], ZZ[rows] - z0, kind, f, s, mantle, seed)
        sub = H[rows]; rs = REG[rows]
        m = h > sub
        sub[m] = h[m]; rs[m] = r[m]
        H[rows] = sub; REG[rows] = rs
    H *= depth
    du = U[1] - U[0]
    Hb = _blur1(_blur1(H, fillet / du, 0, bool(wrap_L)), fillet / du, 1, False)
    H = np.maximum(H, Hb * 0.9)                     # fillet / skirt into the ground
    # fade to zero at the top and bottom of the field
    zf = np.clip(np.minimum(ZZ - Zs[0], Zs[-1] - ZZ) / 0.02, 0, 1)
    H *= zf
    REG[REG < 0] = R_GROUND
    REG[(H < 0.004)] = R_GROUND
    return H, REG


def grid_object(name, P, REG, mats, wrap_u=False):
    NU, NV = P.shape[:2]
    iu = np.arange(NU if wrap_u else NU - 1); jv = np.arange(NV - 1)
    I, J = np.meshgrid(iu, jv, indexing='ij')
    a = I * NV + J; b = ((I + 1) % NU) * NV + J
    faces = np.stack([a, b, b + 1, a + 1], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.reshape(-1, 3).tolist(), [], faces.tolist())
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', REG[I, J].ravel().astype(np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(faces), dtype=bool))
    me.update()
    ob = bpy.data.objects.new(name, me); W.link(ob)
    return ob


def plane_relief(name, origin, n, width, height, figs, mats, cell=0.008, depth=1.0, fillet=0.03):
    """Planar relief panel centred on `origin` (bottom-centre), outward normal n; u along z x n."""
    n = Vector(n).normalized(); t = Vector((0, 0, 1)).cross(n)
    NU = int(width / cell) + 1; NV = int(height / cell) + 1
    U = np.linspace(-width / 2, width / 2, NU); Zs = np.linspace(0, height, NV)
    H, REG = relief_heights(U, Zs, figs, depth=depth, fillet=fillet)
    UU, ZZ = np.meshgrid(U, Zs, indexing='ij')
    o = np.array(origin); tn = np.array(t); nn = np.array(n)
    P = o + UU[..., None] * tn + ZZ[..., None] * np.array((0, 0, 1.0)) + H[..., None] * nn
    return grid_object(name, P, REG, mats)


# compositions (BM 1206: Hermes Psychopompos, Thanatos, Alcestis and attendants): (kind, facing)
DRUM_SETS = [
    [('hermes', 0.9), ('veiled', -0.4), ('thanatos', -0.9), ('draped', 0.4), ('female', 1.0), ('draped', -0.3)],
    [('female', 0.4), ('draped', -1.0), ('veiled', 0.3), ('hermes', -0.5), ('female', 1.0), ('draped', 0.0)],
    [('veiled', 1.0), ('thanatos', -0.4), ('draped', 0.5), ('female', -1.0), ('draped', 0.9), ('female', -0.3)],
]
DRUM_R = 0.79

def horse_field(X, Z, f, s, seed, prance=True):
    """Relief horse in figure units (withers ~1.15 of a 1.65 figure), head toward f (+1 = viewer's right)."""
    rnd = random.Random(seed)
    X = X / s * f; Z = Z / s                 # mirror so the horse always faces +X here
    H = np.zeros(X.shape); REG = np.full(X.shape, -1, np.int8)

    def put(h, reg):
        m = h > H
        H[m] = h[m]; REG[m] = reg
    put(_ell(X, Z, 0.0, 0.98, 0.56, 0.21, 0.13, 0.45), R_MARBLE)                  # barrel
    put(_ell(X, Z, 0.36, 1.02, 0.2, 0.2, 0.135), R_MARBLE)                        # chest / shoulder
    put(_ell(X, Z, -0.4, 1.0, 0.2, 0.2, 0.13), R_MARBLE)                          # haunch
    put(_cap(X, Z, (0.42, 1.08), (0.64, 1.42), 0.1, 0.13), R_MARBLE)              # neck
    hd, _ = _rell(X, Z, 0.77, 1.38, 0.17, 0.065, -0.75, 0.13)
    put(hd, R_MARBLE)                                                             # head, nose down
    put(_ell(X, Z, 0.66, 1.55, 0.02, 0.05, 0.13), R_MARBLE)                      # ear
    mane = _cap(X, Z, (0.36, 1.16), (0.6, 1.52), 0.05, 0.145)
    put(mane, R_HAIR)
    H += np.where(REG == R_HAIR, 0.006 * np.sin(Z * 220 + X * 90), 0)
    legs = [((0.38, 0.85), (0.44, 0.45), (0.42, 0.04)), ((-0.42, 0.85), (-0.5, 0.45), (-0.44, 0.04)),
            ((-0.3, 0.85), (-0.3, 0.45), (-0.26, 0.04))]
    if prance:                               # near foreleg raised and bent
        legs.append(((0.3, 0.85), (0.52, 0.62), (0.58, 0.42)))
    else:
        legs.append(((0.3, 0.85), (0.32, 0.45), (0.3, 0.04)))
    for a, b, c in legs:
        put(_cap(X, Z, a, b, 0.06, 0.12), R_MARBLE)
        put(_cap(X, Z, b, c, 0.04, 0.115), R_MARBLE)
        put(_ell(X, Z, c[0] + 0.02, c[1], 0.045, 0.035, 0.115), R_MARBLE)
    put(_cap(X, Z, (-0.55, 1.05), (-0.7, 0.6), 0.045, 0.11), R_HAIR)               # tail
    H = np.clip(H, 0, None) * s
    REG[H < 0.003] = -1
    return H, REG


def fighter_field(X, Z, kind, f, s, seed):
    """Amazonomachy figures in figure units (1.65*s tall), facing f (+1 = viewer's right).
    'greek': nude hoplite in a lunge (front leg bent forward, rear leg straight back), crested helmet, round
    aspis raised on the front arm, spear thrust overhand from the raised rear arm. 'amazon': the same lunge in
    a short belted chiton with a Phrygian cap and a crescent pelta. 'fallen': a wounded Amazon sunk to the
    ground on one arm, the other raised, her shield lying beside her."""
    rnd = random.Random(seed)
    X = X / s * f; Z = Z / s
    H = np.zeros(X.shape); REG = np.full(X.shape, -1, np.int8)

    def put(h, reg):
        m = h > H
        H[m] = h[m]; REG[m] = reg
    if kind == 'fallen':
        put(_ell(X, Z, -0.22, 0.1, 0.27, 0.06, 0.07), R_OCHRE)                          # shield on the ground
        for a, b, c in (((-0.35, 0.2), (-0.62, 0.3), (-0.95, 0.07)), ((-0.35, 0.17), (-0.7, 0.13), (-1.02, 0.05))):
            put(_cap(X, Z, a, b, 0.07, 0.11), R_MARBLE)
            put(_cap(X, Z, b, c, 0.05, 0.105), R_MARBLE)
        put(_ell(X, Z, -0.33, 0.22, 0.17, 0.11, 0.115), R_RED)                          # chiton over the hips
        t_, _ = _rell(X, Z, -0.05, 0.36, 0.27, 0.12, 0.42, 0.12)
        put(t_, R_MARBLE)                                                                # torso, rising to the head
        put(_cap(X, Z, (0.14, 0.47), (0.22, 0.26), 0.045, 0.125), R_MARBLE)              # propping arm
        put(_cap(X, Z, (0.22, 0.26), (0.3, 0.06), 0.04, 0.12), R_MARBLE)
        put(_cap(X, Z, (0.1, 0.5), (0.28, 0.76), 0.042, 0.13), R_MARBLE)                 # raised arm, pleading
        put(_cap(X, Z, (0.28, 0.76), (0.36, 0.98), 0.036, 0.135), R_MARBLE)
        put(_ell(X, Z, 0.3, 0.6, 0.085, 0.095, 0.13), R_MARBLE)                          # head, bowed
        put(_ell(X, Z, 0.27, 0.66, 0.09, 0.07, 0.125), R_BLUE)                           # cap
        H = np.clip(H, 0, None) * s
        REG[H < 0.003] = -1
        return H, REG
    amazon = kind in ('amazon', 'amazon_r')
    recoil = kind == 'amazon_r'
    lean = rnd.uniform(0.25, 0.4)
    if recoil:
        # r5 (history/people/structure r4): the defender recoils instead of mirroring the attacker. Weight on
        # the bent REAR leg, the front leg straight out, the torso leaning back, the pelta raised high over the
        # head and the spear held low to parry.
        lean = -rnd.uniform(0.2, 0.3)
        put(_cap(X, Z, (-0.04, 0.8), (-0.3, 0.5), 0.075, 0.115), R_MARBLE)              # rear thigh, bent
        put(_cap(X, Z, (-0.3, 0.5), (-0.36, 0.07), 0.055, 0.11), R_MARBLE)
        put(_ell(X, Z, -0.3, 0.035, 0.08, 0.032, 0.09), R_MARBLE)
        put(_cap(X, Z, (0.05, 0.8), (0.27, 0.45), 0.07, 0.105), R_MARBLE)                # front leg, straight out
        put(_cap(X, Z, (0.27, 0.45), (0.46, 0.08), 0.05, 0.1), R_MARBLE)
        put(_ell(X, Z, 0.52, 0.035, 0.075, 0.03, 0.085), R_MARBLE)
        put(_ell(X, Z, -0.02, 0.82, 0.16, 0.11, 0.115), R_MARBLE)                       # pelvis
        t_, _ = _rell(X, Z, -0.1, 1.06, 0.18, 0.27, -lean, 0.125)
        put(t_, R_MARBLE)
    else:
        kx = rnd.uniform(0.32, 0.4)                                                      # front knee
        ax_ = -rnd.uniform(0.5, 0.6)                                                     # rear foot
        # legs: front leg bent forward ~35-45 deg, rear leg straight back
        put(_cap(X, Z, (0.05, 0.86), (kx, 0.52), 0.075, 0.115), R_MARBLE)
        put(_cap(X, Z, (kx, 0.52), (kx + 0.05, 0.07), 0.055, 0.11), R_MARBLE)
        put(_ell(X, Z, kx + 0.1, 0.035, 0.08, 0.032, 0.09), R_MARBLE)
        put(_cap(X, Z, (-0.04, 0.86), (ax_ * 0.5, 0.46), 0.072, 0.105), R_MARBLE)
        put(_cap(X, Z, (ax_ * 0.5, 0.46), (ax_, 0.08), 0.052, 0.1), R_MARBLE)
        put(_ell(X, Z, ax_ - 0.03, 0.035, 0.075, 0.03, 0.085), R_MARBLE)
        put(_ell(X, Z, 0.0, 0.88, 0.16, 0.11, 0.115), R_MARBLE)                          # pelvis
        t_, _ = _rell(X, Z, 0.08 + 0.1 * lean, 1.12, 0.18, 0.27, -lean, 0.125)
        put(t_, R_MARBLE)                                                                # torso leaning in
    sx = 0.14 + 0.25 * lean if not recoil else -0.2
    if amazon:                                                                           # short belted chiton
        sk = _ell(X, Z, 0.03 if not recoil else -0.02, 0.78, 0.24, 0.17, 0.13)
        put(np.where(Z > 0.62, sk, 0), R_RED)
        tc, _ = _rell(X, Z, (0.08 + 0.1 * lean) if not recoil else -0.1, 1.14 if not recoil else 1.08, 0.19, 0.22, -lean, 0.13)
        put(np.where(Z > 1.0, tc, 0), R_RED)
        H += np.where(REG == R_RED, _folds((X - 0.3 * Z) / 0.045, 0.006), 0)
    # head and headgear
    hx, hz = (sx + 0.1, 1.5) if not recoil else (sx - 0.02, 1.47)
    put(_ell(X, Z, hx, hz, 0.08, 0.1, 0.135), R_MARBLE)
    if amazon:
        cp, _ = _rell(X, Z, hx - 0.01, hz + 0.08, 0.1, 0.075, 0.5, 0.14)
        put(cp, R_BLUE)                                                                  # Phrygian cap
        put(_ell(X, Z, hx + 0.05, hz + 0.13, 0.04, 0.03, 0.14), R_BLUE)
        put(_cap(X, Z, (hx - 0.08, hz - 0.02), (hx - 0.12, hz - 0.17), 0.03, 0.12), R_HAIR)
    else:
        put(_ell(X, Z, hx - 0.01, hz + 0.04, 0.092, 0.085, 0.14), R_HAIR)               # helmet bowl
        put(_cap(X, Z, (hx - 0.16, hz + 0.1), (hx + 0.04, hz + 0.17), 0.035, 0.145), R_OCHRE)   # crest
    if recoil:
        # spear arm low, the spear slanting up across the body to parry
        put(_cap(X, Z, (sx - 0.02, 1.3), (sx + 0.06, 1.08), 0.048, 0.12), R_MARBLE)
        put(_cap(X, Z, (sx + 0.06, 1.08), (sx + 0.22, 1.02), 0.04, 0.125), R_MARBLE)
        d_ = np.array((0.88, 0.47)); h_ = np.array((sx + 0.22, 1.02))
        put(_cap(X, Z, tuple(h_ - 0.45 * d_), tuple(h_ + 0.75 * d_), 0.013, 0.15), R_OCHRE)
        # shield arm raised high: the pelta held over the head, facing the blow
        put(_cap(X, Z, (sx + 0.06, 1.36), (sx + 0.2, 1.6), 0.045, 0.12), R_MARBLE)
        cx_, cz_ = sx + 0.24, 1.72
        pel = _ell(X, Z, cx_, cz_, 0.19, 0.16, 0.155)
        cut = _ell(X, Z, cx_ + 0.04, cz_ + 0.14, 0.11, 0.08, 1.0) > 0
        put(np.where(cut, 0, pel), R_OCHRE)
    else:
        # spear arm raised back, thrusting overhand
        sh = (sx - 0.06, 1.33)
        el = (sx - 0.26, 1.47)
        hd = (sx - 0.12, 1.64)
        put(_cap(X, Z, sh, el, 0.05, 0.12), R_MARBLE)
        put(_cap(X, Z, el, hd, 0.042, 0.125), R_MARBLE)
        d_ = np.array((0.86, -0.5)); h_ = np.array(hd)
        put(_cap(X, Z, tuple(h_ - 0.5 * d_), tuple(h_ + rnd.uniform(0.95, 1.15) * d_), 0.013, 0.15), R_OCHRE)
        # shield arm forward, shield raised
        put(_cap(X, Z, (sx + 0.04, 1.3), (sx + 0.2, 1.18), 0.05, 0.12), R_MARBLE)
        if amazon:                                                                       # crescent pelta
            cx_, cz_ = sx + 0.26, 1.3
            pel = _ell(X, Z, cx_, cz_, 0.2, 0.17, 0.155)
            cut = _ell(X, Z, cx_, cz_ + 0.15, 0.12, 0.09, 1.0) > 0
            put(np.where(cut, 0, pel), R_OCHRE)
        else:                                                                            # round aspis, a flat disc
            cx_, cz_ = sx + 0.28, 1.17
            rr = np.sqrt((X - cx_) ** 2 + (Z - cz_) ** 2)
            # r5 (structure r4): a flat disc (depth ~0.3 x radius) with a raised rim, not a protruding dome
            asp = 0.075 * np.clip(1 - (rr / 0.27) ** 2, 0, None) ** 0.15 + 0.014 * np.clip(1 - np.abs(rr - 0.25) / 0.02, 0, 1)
            put(asp, R_OCHRE)
    H = np.clip(H, 0, None) * s
    REG[H < 0.003] = -1
    return H, REG


def seated_field(X, Z, base, f, s, mantle, seed):
    """r6 (people r5: Pheidias' base showed seated deities): a draped god seated on a throne, facing
    sign(f): the standing figure's upper body lowered onto the seat, thighs forward over the lap, shins down,
    feet on a footstool, the throne (back post, seat block) in low relief behind."""
    d = 1.0 if f >= 0 else -1.0
    drop = 0.42
    h, r = relief_field(X + d * 0.06 * s, Z + drop * s, base, f, s, mantle, seed)
    keep = (Z / s + drop) > 0.9
    H = np.where(keep, h, 0.0); REG = np.where(keep, r, -1).astype(np.int8)
    Xs, Zs = X / s, Z / s

    def put(hh, reg):
        hh = hh * s
        m = hh > H
        H[m] = hh[m]; REG[m] = reg
    thr = 0.045 * (((Xs * d > -0.3) & (Xs * d < 0.14) & (Zs > 0.04) & (Zs < 0.47)) |
                   ((Xs * d > -0.31) & (Xs * d < -0.22) & (Zs > 0.04) & (Zs < 1.02)))
    put(thr.astype(float), R_OCHRE)                                                   # throne
    put(_cap(Xs, Zs, (-d * 0.08, 0.53), (d * 0.36, 0.5), 0.105, 0.125), mantle)      # thighs under the mantle
    put(_cap(Xs, Zs, (d * 0.36, 0.5), (d * 0.42, 0.07), 0.08, 0.118), mantle)        # shins, drape falling
    put(_ell(Xs, Zs, d * 0.47, 0.035, 0.07, 0.03, 0.09), R_MARBLE)                   # feet
    put(0.03 * (((Xs * d) > 0.3) & ((Xs * d) < 0.6) & (Zs < 0.02)).astype(float), R_OCHRE)   # footstool
    fz = (Zs < 0.55) & (H > 0.02 * s)
    H += np.where(fz & ((Xs * d) > 0.28), _folds((Xs * d) / 0.035 + Zs * 0.5, 0.012) * s, 0)
    H = np.clip(H, 0, None)
    REG[H < 0.003] = -1
    return H, REG


def relief_any(X, Z, kind, f, s, mantle, seed):
    """relief_field plus horse teams: 'horse', 'chariot' (Helios: horse, wheel and driver) and 'rider'
    (Selene sitting side-saddle); fighter_field kinds 'greek', 'amazon', 'fallen'. A '|n' suffix narrows the
    figure to 0.74 of its width (a three-quarter turn)."""
    mod = ''
    if '|' in kind:
        kind, mod = kind.split('|', 1)
        if 'n' in mod:
            X = X / 0.74
    if 't' in mod:
        # r6 (structure r5): a turning figure: the upper body twisted ~15 deg (a shear growing with height)
        X = X - (0.07 * (1 if f >= 0 else -1)) * np.clip((Z / s - 0.6) / 0.9, 0, 1) * s
    if 's' in mod and kind in ('draped', 'female', 'veiled'):
        # r6: a stepping leg: the hem and the free leg carried forward (toward the facing side) below the knee
        X = X - (0.1 * (1 if f >= 0 else -1)) * np.clip((0.55 - Z / s) / 0.55, 0, 1) * s
    if kind in ('seated', 'seated_f'):
        return seated_field(X, Z, 'female' if kind == 'seated_f' else 'draped', f, s, mantle, seed)
    if kind in ('greek', 'amazon', 'amazon_r', 'fallen'):
        return fighter_field(X, Z, kind, f, s, seed)
    if kind not in ('horse', 'chariot', 'rider'):
        return relief_field(X, Z, kind, f, s, mantle, seed)
    H, REG = horse_field(X - 0.25 * s * f, Z, f, s, seed, prance=kind != 'rider')
    def merge(h, r, scale=1.0):
        m = h * scale > H
        H[m] = h[m] * scale; REG[m] = r[m]
    if kind == 'chariot':
        # r6 (history r5, Paus. 5.11.8): Helios drives a TEAM: three more horses staggered behind the near one,
        # each 0.08 m further forward and in lower relief, so their heads and forelegs show ahead of it
        for j in (3, 2, 1):
            hj, rj = horse_field(X - 0.25 * s * f - j * 0.08 * f, Z + 0.01 * j, f, s, seed + 17 * j, prance=True)
            merge(hj, rj, 1.0 - 0.2 * j)
        cx, cz = -0.62 * f * s, 0.36 * s                                          # wheel behind the horse
        rr = np.sqrt((X - cx) ** 2 + (Z - cz) ** 2)
        ring = 0.13 * s * np.clip(1 - ((rr - 0.33 * s) / (0.045 * s)) ** 2, 0, None) ** 0.5
        spokes = np.zeros(X.shape)
        for k in range(4):
            a = k * math.pi / 4
            spokes = np.maximum(spokes, _cap(X, Z, (cx - 0.3 * s * math.cos(a), cz - 0.3 * s * math.sin(a)),
                                             (cx + 0.3 * s * math.cos(a), cz + 0.3 * s * math.sin(a)), 0.018 * s, 0.11 * s))
        merge(np.maximum(ring, spokes), np.full(X.shape, R_OCHRE, np.int8))
        merge(_cap(X, Z, (cx - 0.1 * f * s, 0.62 * s), (cx + 0.5 * f * s, 0.62 * s), 0.06 * s, 0.12 * s),
              np.full(X.shape, R_OCHRE, np.int8))                                    # car box
        h, r = relief_field(X - cx + 0.05 * f * s, Z - 0.42 * s, 'draped', f, s * 0.85, mantle, seed + 1)
        merge(h, r, 0.85)                                                         # Helios driving
    else:
        h, r = relief_field(X - 0.1 * f * s, Z - 0.62 * s, 'female', f * 0.6, s * 0.72, mantle, seed + 1)
        merge(h, r, 1.05)                                                         # Selene on horseback
    return H, REG


def lion_couchant(name, mat, s=1.0):
    """Couchant lion for the footstool (front +X, ~1 m long at s=1): body, haunches, extended forepaws
    with paws, a big maned head with muzzle and ears, tail curled along the flank."""
    J = [(0, 0, 0.27), (-0.36, 0, 0.25), (0.26, 0, 0.33), (0.43, 0, 0.42), (0.6, 0, 0.37),
         (0.32, 0.12, 0.14), (0.76, 0.13, 0.05), (0.32, -0.12, 0.14), (0.76, -0.13, 0.05),
         (-0.3, 0.15, 0.14), (-0.02, 0.17, 0.06), (-0.3, -0.15, 0.14), (-0.02, -0.17, 0.06)]
    E = [(0, 1), (0, 2), (2, 3), (3, 4), (2, 5), (5, 6), (2, 7), (7, 8), (1, 9), (9, 10), (1, 11), (11, 12)]
    R = [0.19, 0.19, 0.21, 0.16, 0.085, 0.07, 0.05, 0.07, 0.05, 0.12, 0.055, 0.12, 0.055]
    body = W.skeleton_statue(name + '_b', J, E, R, mat, subdiv=2)
    a = Acc()
    a.ell((0.36, 0, 0.42), (0.17, 0.23, 0.25), sub=3)                          # mane core
    for ring, (rx, rr, n_) in enumerate(((0.43, 0.19, 12), (0.37, 0.225, 14), (0.3, 0.24, 16))):
        for k in range(n_):                                                       # overlapping swept locks
            th = 2 * math.pi * (k + 0.5 * ring) / n_
            c = Vector((rx, rr * math.cos(th), 0.42 + rr * 1.02 * math.sin(th)))
            d = Vector((-0.6, math.cos(th) * 0.55, math.sin(th) * 0.55 - 0.25)).normalized()
            # r4: elongated swept tube locks (length ~3x width), curling at the tip
            side = Vector((0, -math.sin(th), math.cos(th)))
            pts_ = [c - d * 0.04, c + d * 0.05, c + d * 0.12 + side * 0.02 * (1 if k % 2 else -1)]
            a.tube(pts_, [0.026, 0.024, 0.012], 8)
    a.ell((0.5, 0, 0.31), (0.08, 0.11, 0.09), sub=2)                             # chest ruff (raised: forelegs show)
    a.tube([(-0.5, 0.0, 0.2), (-0.55, 0.2, 0.06), (-0.25, 0.26, 0.04), (0.05, 0.25, 0.05)], [0.03, 0.025, 0.022, 0.03], 6)
    det = a.obj(name + '_d', mat, smooth=True)
    ob = W.join([body, det], name)
    remesh_smooth(ob, 0.02, 2, 0.5)
    # crisp features kept out of the remesh: muzzle, brow, nose, ears, big paws with toe pads
    b = Acc()
    b.ell((0.64, 0, 0.34), (0.1, 0.08, 0.075), sub=2)                            # muzzle
    b.ell((0.72, 0, 0.36), (0.035, 0.045, 0.03), sub=2)                          # nose
    b.ell((0.58, 0, 0.45), (0.07, 0.12, 0.045), sub=2)                           # brow
    b.ell((0.66, 0, 0.27), (0.06, 0.06, 0.03), sub=2)                            # chin
    for sd in (-1, 1):
        b.ell((0.47, sd * 0.12, 0.56), (0.035, 0.045, 0.055), sub=1)             # ears
        b.ell((0.6, sd * 0.065, 0.415), (0.02, 0.025, 0.012), sub=1)             # eye ridge
        b.tube([(0.42, sd * 0.13, 0.17), (0.6, sd * 0.13, 0.1), (0.76, sd * 0.13, 0.07)], [0.06, 0.05, 0.05], 10)  # forelegs
        b.ell((0.84, sd * 0.13, 0.06), (0.12, 0.085, 0.065), sub=2)              # forepaws (1.5x)
        for t in (-1, 0, 1):
            b.ell((0.94, sd * 0.13 + t * 0.045, 0.04), (0.03, 0.025, 0.03), sub=1)   # toes
        b.ell((0.02, sd * 0.17, 0.05), (0.09, 0.06, 0.05), sub=2)               # hind paws
    feat = b.obj(name + '_f', mat, smooth=True)
    ob = W.join([ob, feat], name)
    ob.scale = (s, s, s)
    return ob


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
    # r6 (history r5, Paus. 5.10.4): it hangs OUTSIDE, on the gable apex under the Nike (the r5 disc sat on the
    # tympanum behind the central Zeus figure and could not be seen): a gilt disc r 0.6 m with a raised
    # Gorgoneion boss (face, dark eyes, red tongue, a ring of snake locks)
    sh = W.lathe('SpartanShield', [(0.0, 0.0), (0.55, 0.0), (0.62, 0.05), (0.6, 0.09), (0.42, 0.1), (0.3, 0.13), (0.0, 0.14)],
                 segs=40, mat=M['gold'])
    sh_c = Vector((CORN_OX + 0.06, 0, ENT_TOP + ROOF_H + 0.05))
    sh.rotation_euler = (0, math.pi / 2, 0); sh.location = sh_c
    gg = Acc()
    gg.ell(sh_c + Vector((0.2, 0, 0.0)), (0.08, 0.19, 0.22), sub=3)                      # the Gorgon's face
    for k in range(14):                                                                 # snake locks
        a_ = 2 * math.pi * k / 14
        p1 = sh_c + Vector((0.16, 0.2 * math.cos(a_), 0.22 * math.sin(a_)))
        p2 = sh_c + Vector((0.15, 0.3 * math.cos(a_ + 0.25), 0.32 * math.sin(a_ + 0.25)))
        p3 = sh_c + Vector((0.14, 0.38 * math.cos(a_ - 0.05), 0.38 * math.sin(a_ - 0.05)))
        gg.tube([p1, p2, p3], [0.03, 0.026, 0.018], 6)
    gg.obj('GorgoneionBoss', M['gold_hair'], smooth=True, coll=col)
    ge = Acc()
    for sd in (-1, 1):
        ge.ell(sh_c + Vector((0.27, sd * 0.07, 0.05)), (0.02, 0.035, 0.025), sub=2)
    ge.obj('GorgoneionEyes', M['blackstone'], smooth=True, coll=col)
    gt = Acc(); gt.ell(sh_c + Vector((0.27, 0, -0.12)), (0.02, 0.03, 0.05), sub=2)
    gt.obj('GorgoneionTongue', M['red'], smooth=True, coll=col)

    build_pediments(M)


def build_pediments(M):
    """East: chariot race of Pelops & Oinomaos (Zeus centre). West: Lapiths & Centaurs (Apollo centre)."""
    col = W.coll('Pediments')
    mar, paint = M['pmarble'], M['pmarble_paint']
    floor_z = ENT_TOP
    def hmax(d):
        return (ROOF_H - 0.25) * (1 - abs(d) / (ROOF_HY - 0.1))
    # slot list: (y, kind, height scale (fraction of available), facing sign toward centre)
    # r7 (history r6): Zeus clearly taller than the flankers, who stand in pairs (Oinomaos & Sterope, Pelops &
    #    Hippodameia): 0.9 m within a pair, ~1.7 m from the centre; flankers 0.9/0.88 -> 0.8/0.79 of the height
    east = [(0, 'stand', 0.95), (-1.75, 'stand', 0.8), (1.75, 'stand', 0.8), (-2.65, 'stand', 0.79), (2.65, 'stand', 0.79),
            (-5.6, 'quadriga', 0.9), (5.6, 'quadriga', 0.9), (-8.0, 'kneel', 0.95), (8.0, 'kneel', 0.95),
            (-9.5, 'seated', 0.95), (9.5, 'seated', 0.95), (-11.4, 'recline', 1.0), (11.4, 'recline', 1.0)]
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
                # r6 (history r5): one solid relief mass for the four overlapped bodies behind the near horse,
                # so the team reads as a block of horses, not a row of stick legs
                sh_ = hm / 1.85
                tm = Acc()
                tm.ell(Vector((xf - sx * 0.3, y + math.copysign(0.45, y), floor_z + 1.22 * sh_)), (0.3, 1.25 * sh_, 0.3 * sh_), sub=3)
                tm.ell(Vector((xf - sx * 0.3, y - math.copysign(0.45 * sh_, y) + math.copysign(0.45, y), floor_z + 1.6 * sh_)),
                       (0.28, 0.35 * sh_, 0.22 * sh_), sub=2)                                   # the necks
                tm.obj('PedTeamMass', mar, smooth=True, coll=col)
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
                # r6 (history r5): river gods (Alpheios, Kladeos) lying full length along the raking cornice,
                # ~1.5 m from toe to crown, propped on the rear elbow, heads toward the centre (was ~0.8 m lumps)
                fg = figure('PedFig', 1.62, mar, pose='recline', subdiv=1)
                fg.rotation_euler = (0, 0, -math.pi / 2 if y > 0 else math.pi / 2)
                if y < 0:
                    fg.scale = (1, -1, 1)          # mirror: the propped arm stays at the back on both sides
                fg.location = (xf + sx * 0.3, y, floor_z + 0.12)
                rk = Acc()                                              # the rocky bank he lies on
                rk.ell(Vector((xf + sx * 0.1, y + math.copysign(0.25, y), floor_z + 0.03)), (0.38, 0.85, 0.14), sub=2)
                rk.obj('PedRiverBank', paint, smooth=True, coll=col)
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
    kb.obj('PoolKerb', M['kerb'], coll=col)
    W.box('PoolFloor', (POOL_X1 - POOL_X0 - 2 * kw, 2 * POOL_Y - 2 * kw, 0.06), ((POOL_X0 + POOL_X1) / 2, 0, SZ + 0.02), M['blackstone'])
    W.box('OilFilm', (POOL_X1 - POOL_X0 - 2 * kw, 2 * POOL_Y - 2 * kw, 0.02), ((POOL_X0 + POOL_X1) / 2, 0, SZ + 0.08), M['oil'])

    # oil lamps on bronze lampstands
    lamps = []
    lamp_pos = [(-3.5, 3.15, BZ), (-3.5, -3.15, BZ), (POOL_X1 + 0.5, 3.55, SZ), (POOL_X1 + 0.5, -3.55, SZ),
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
    ad.energy = 180.0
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
    fd.energy = CELLA_FILL_W; fd.color = W.blackbody_rgb(5500)
    fo = bpy.data.objects.new('CellaFill', fd); W.link(fo, col)
    fo.location = (CX1 - 0.3, 0, SZ + 4.5)
    fo.rotation_euler = Vector((-1, 0, 0.12)).to_track_quat('-Z', 'Y').to_euler()
    # broad up-facing card under the beams: daylight from the door bounced off the floor onto the ceiling
    # (r4: 28 -> 200 W and 8 x 26 m so the coffers and beams no longer crush to black)
    sk = bpy.data.lights.new('CeilingSkyBounce', 'AREA'); sk.shape = 'RECTANGLE'; sk.size = 26.0; sk.size_y = 8.0
    sk.energy = 200.0; sk.color = (0.85, 0.88, 1.0)
    sko = bpy.data.objects.new('CeilingSkyBounce', sk); W.link(sko, col)
    sko.location = ((CX0 + CX1) / 2, 0, BEAM_Z - 0.4)
    sko.rotation_euler = (math.pi, 0, 0)          # faces up
    # r5: the r4 'SunPatch' fake is gone. The sun itself now reaches the cella floor, the pool and the base
    # through the door (SUN_ELEV 15, SUN_AZ 88.5: see the note at SUN_ELEV). Against the lamp-and-fill-lit
    # interior that real slab measured only ~1.4x the floor around it, so a 'SunShaft' area light in the
    # door, the size of the part of the doorway the sun actually reaches past the pronaos columns (2.7 x 5 m,
    # south of the axis), aimed along the sun
    # direction with a 2 deg spread, adds to the same slab (the eye's contrast between sun and shade).
    sh_ = bpy.data.lights.new('SunShaft', 'AREA'); sh_.shape = 'RECTANGLE'; sh_.size = 2.7; sh_.size_y = 5.0
    sh_.energy = SUNSHAFT_W; sh_.color = W.blackbody_rgb(4600)
    try:
        sh_.spread = math.radians(2)
    except Exception:
        pass
    sho = bpy.data.objects.new('SunShaft', sh_); W.link(sho, col)
    sho.location = (CX1 - 0.2, -0.75, SZ + 2.8)
    sho.rotation_euler = (-sun_d).to_track_quat('-Z', 'Y').to_euler()
    # head key: warm lamplight from above and to the statue's right-front (the south-gallery lamps), so the
    # face is modelled by top-side light (shadowed sockets, lit brow and beard) rather than lit from below
    hk = bpy.data.lights.new('HeadKey', 'AREA'); hk.shape = 'DISK'; hk.size = 1.2
    hk.energy = 200.0; hk.color = tuple(0.6 * c + 0.4 for c in W.blackbody_rgb(3000))
    hko = bpy.data.objects.new('HeadKey', hk); W.link(hko, col)
    head_c = U(0.0, 0, 0.79)
    hko.location = head_c + Vector((1.8, -3.8, 3.8))    # r5b: higher and more to the side, 200 W (sole face key)
    hko.rotation_euler = (head_c - hko.location).to_track_quat('-Z', 'Y').to_euler()
    # cool rim from the upper north-west (daylight bounce off the ceiling) so the back locks read in silhouette
    rd = bpy.data.lights.new('HairRim', 'AREA'); rd.shape = 'DISK'; rd.size = 1.0
    rd.energy = 70.0; rd.color = tuple(0.5 * c + 0.5 for c in W.blackbody_rgb(5200))
    rmo = bpy.data.objects.new('HairRim', rd); W.link(rmo, col)
    rmo.location = head_c + Vector((-2.6, 2.8, 2.6))
    rmo.rotation_euler = (head_c - rmo.location).to_track_quat('-Z', 'Y').to_euler()
    # a smaller key from the same lamps picks out the Nike on the right hand
    nk = bpy.data.lights.new('NikeKey', 'AREA'); nk.shape = 'DISK'; nk.size = 0.6
    nk.energy = 55.0; nk.color = hk.color
    nko = bpy.data.objects.new('NikeKey', nk); W.link(nko, col)
    nike_c = U(0.31, -0.215, 0.42)
    nko.location = nike_c + Vector((1.8, -3.0, 2.4))
    nko.rotation_euler = (nike_c - nko.location).to_track_quat('-Z', 'Y').to_euler()
    for o_ in (ao, fo, sko, hko, nko, rmo, sho):
        o_.visible_camera = False
        o_.visible_glossy = o_ in (ao, hko, nko)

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
    # relief (Paus. 5.11.8): the birth of Aphrodite among the gods, framed by Helios driving his chariot up
    # (viewer's left) and Selene riding down (right). Gold figures in a height field on the dark stone.
    rmats = [M['gold_relief'], M['blackstone'], gold, M['gold_bronze'], gold, gold, M['gold_hair']]
    # r4: smaller figures (0.5 m) in overlapping pairs and threes (spacing ~0.75 of a figure width, every other
    # figure narrowed to a three-quarter turn), heads turned toward the centre, where Eros receives Aphrodite
    # rising from the sea and Peitho crowns her, that group 1.25x; Helios' team fills two slots at the left.
    sF = 0.5 / 1.65
    # r5 (structure r4): Helios' team 1.5x (the horse was ~60 % of a standing figure), Selene's horse 1.3x
    # r6 (people / structure r5): two seated deities (Zeus-like elder at the left, Hera-like veiled goddess at
    # the right: Pheidias' base showed the gods seated and standing), four more figures in three-quarter turn
    # ('|n' narrow + '|t' twist), and stepping legs ('|s') on about a third, so the god row is no longer a
    # fence of frontal columns
    comp = [(-2.5, 'chariot', 1.0, 1.5),
            (-1.98, 'draped|s', 0.6, 1.0), (-1.84, 'female|nt', 0.9, 1.0), (-1.62, 'hermes', 0.5, 1.0),
            (-1.25, 'seated', 0.8, 1.0),
            (-0.82, 'veiled|nt', 0.6, 1.0), (-0.68, 'female|s', 0.9, 1.0), (-0.53, 'draped|n', 0.4, 1.0),
            (-0.24, 'thanatos', 1.0, 1.25), (0.02, 'female', 0.0, 1.25), (0.25, 'female|n', -0.8, 1.25),
            (0.55, 'draped|ts', -0.6, 1.0), (0.7, 'female|n', -1.0, 1.0),
            (1.02, 'hermes', -0.9, 1.0), (1.17, 'female|nt', -0.3, 1.0), (1.31, 'draped|ns', -0.7, 1.0),
            (1.72, 'seated_f', -0.6, 1.0), (1.98, 'draped|nt', 0.3, 1.0),
            (2.58, 'rider', -1.0, 1.3)]
    figs = []
    for i, (u, kind, f, k) in enumerate(comp):
        z0 = 0.004 if not (kind == 'female' and f == 0.0) else 0.02                    # Aphrodite rising
        figs.append((u, z0, kind, f, sF * k, MANTLES[i % 3], 3000 + i * 7))
    br = plane_relief('BaseRelief', (BASE_X1 + 0.004, 0.0, SZ + 0.22), (1, 0, 0), 2 * BASE_Y - 0.4, 0.66, figs, rmats,
                      cell=0.006, depth=1.0, fillet=0.012)
    relink(br, col)

    # --- footstool with gold lions ---
    fx0, fx1 = -6.0, -4.0
    W.box('Footstool', (fx1 - fx0, 4.0, 0.62), ((fx0 + fx1) / 2, 0, BZ + 0.31), ebony)
    W.box('FootstoolTop', (fx1 - fx0 + 0.1, 4.1, 0.18), ((fx0 + fx1) / 2, 0, BZ + 0.71), gold)
    # footstool front: Theseus and the Athenians fighting the Amazons (Paus. 5.11.7), gold on ebony
    fmats = [M['footstool_relief'], ebony, gold, M['gold_bronze'], gold, gold, M['gold_hair']]
    # r4: duels of lunging fighters overlapping 20-30 %, spears crossing over the shields; at the centre
    # Theseus strides over a fallen Amazon
    sA = 0.48 / 1.65
    # r5: no mirror duels. Every Greek lunges to the right; the Amazons recoil (weight back, pelta raised high),
    # one lies fallen and one charges on horseback, each in its own slot; Theseus duels at the centre.
    # r6 (people r5): one duel mirrored (a Greek lunging left at an Amazon recoiling left), the rest as r5
    comp = [(-1.66, 'greek', 1.0), (-1.32, 'fallen', -1.0), (-0.86, 'amazon_r', 1.0), (-0.5, 'greek', -1.0),
            (-0.02, 'greek', 1.0), (0.33, 'amazon_r', -1.0), (0.86, 'greek', 1.0), (1.42, 'rider', -1.0)]
    figs = [(u, 0.004, kind, f, sA, MANTLES[i % 3], 4100 + i * 11) for i, (u, kind, f) in enumerate(comp)]
    fr = plane_relief('FootstoolFrieze', (fx1 + 0.004, 0.0, BZ + 0.04), (1, 0, 0), 3.9, 0.55, figs, fmats,
                      cell=0.0045, depth=1.0, fillet=0.008)
    relink(fr, col)
    for sd in (-1, 1):
        ln = lion_couchant('FootLion%d' % sd, gold, s=1.3)
        relink(ln, col)
        ln.location = (fx1 - 0.95, sd * 2.5, BZ); ln.rotation_euler = (0, 0, 0)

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


def remesh_smooth(ob, voxel, iters, factor=0.5):
    """Fuse overlapping primitives into one skin (voxel remesh) and soften it (as in film 06)."""
    rm = ob.modifiers.new('remesh', 'REMESH')
    rm.mode = 'VOXEL'; rm.voxel_size = voxel; rm.adaptivity = 0.0
    sm = ob.modifiers.new('smooth', 'SMOOTH'); sm.iterations = iters; sm.factor = factor
    W.apply_modifiers(ob)
    ob.data.shade_smooth()
    return ob


def relink(ob, col):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)
    return ob


EYE_X = 0.37
EYE_Z = 0.085          # head-sphere z of the eye centre (Zeus: lowered, see HeadFrame.eye_z)


def _g2(a, b, ca, cb, sa, sb):
    return math.exp(-((a - ca) / sa) ** 2 - ((b - cb) / sb) ** 2)


def _blade(acc, base, dirv, nrm, L, Wd, cup=0.15):
    """Lanceolate leaf / feather vane as a folded quad: base, two shoulders, tip."""
    dirv = dirv.normalized()
    perp = nrm.cross(dirv).normalized()
    n2 = dirv.cross(perp).normalized()
    tip = base + dirv * L
    s1 = base + dirv * (0.42 * L) + perp * (Wd / 2) - n2 * (cup * Wd)
    s2 = base + dirv * (0.42 * L) - perp * (Wd / 2) - n2 * (cup * Wd)
    acc.quad(base, s1, tip, s2)


def _feather(acc, base, dirv, nrm, L, Wd, th):
    dirv = dirv.normalized()
    perp = nrm.cross(dirv).normalized()
    n2 = dirv.cross(perp).normalized()
    R = Matrix((dirv, perp, n2)).transposed().to_4x4()
    acc.ell(base + dirv * (L / 2), (L / 2, Wd / 2, th), R, sub=2)


class HeadFrame:
    """Classical head built on a unit sphere in head space (x lateral, y depth with the face at -y,
    z up) and mapped to world with the face toward +X. Facial relief after film 06's Rhodian head,
    tuned for the Elean-coin Zeus: a straight brow-nose line, deep-set almond eyes under heavy lids,
    a calm level mouth, a broad forehead swelling."""

    def __init__(self, c, rl, rf, ru, female=False, nose=0.22, eyeballs=False, eye_z=EYE_Z, eye_s=1.0, almond=None):
        self.c, self.rl, self.rf, self.ru = Vector(c), rl, rf, ru
        self.female, self.nose, self.eyeballs = female, nose, eyeballs
        self.eye_z, self.eye_s = eye_z, eye_s
        # r6 (people [major], history): almond = dict(x, a, hu, hl) in head-sphere units: an explicit almond
        # opening (eyes_almond) in a shallow orbit, with a forward brow shelf, cheekbone masses and
        # nasolabial furrows sculpted into the face
        self.almond = almond
        self._nohollow = False

    def w(self, p):
        return self.c + Vector((-p.y * self.rf, p.x * self.rl, p.z * self.ru))

    def disp(self, x, z):
        ax = abs(x)
        d = 0.032 * _g2(ax, z, 0.32, 0.225, 0.32, 0.085)              # brow ridge, softened into the forehead
        if not self.female:
            d += 0.02 * _g2(ax, z, 0.14, 0.36, 0.2, 0.11)              # forehead swelling (Zeus type)
        ez, es = self.eye_z, self.eye_s
        if self.almond:
            A = self.almond
            ex, a, hu, hl = A['x'], A['a'], A['hu'], A['hl']
            d += 0.05 * _g2(x, z, 0.0, ez + 0.15, 0.11, 0.07)                  # glabella -> nose root
            # brow shelf: a forward ridge whose lower edge sits just over the upper lid, so it shades it
            bz = ez + hu + 0.065
            d += A.get('brow', 0.10) * _g2(ax, z, ex + 0.02, bz, 0.22, 0.05 if z > bz else 0.028)   # crisp lower edge
            d += 0.03 * _g2(ax, z, ex, ez + hu + 0.16, 0.25, 0.07)             # soft forehead above the shelf
            if not self._nohollow:
                d -= A.get('hollow', 0.10) * _g2(ax, z, ex, ez - 0.005, a * 1.0, (hu + hl) * 0.6)   # orbit
            d += A.get('cheek', 0.075) * _g2(ax, z, 0.46, ez - 0.2, 0.13, 0.08)  # cheekbone masses
            d -= 0.05 * _g2(ax, z, 0.5, -0.33, 0.11, 0.08)                     # hollow under the cheekbone
            d -= 0.05 * _g2(ax, z, 0.68, ez + 0.13, 0.07, 0.09)                # temple hollow
            d -= 0.04 * _g2(x, z, 0.0, -0.47, 0.2, 0.05)                       # upper lip under the moustache
            # nasolabial furrow (nostril wing -> mouth corner) with the cheek fold standing beside it
            u_ = (ax - 0.16) * 0.42 + (z + 0.28) * -0.91                       # along the furrow
            v_ = (ax - 0.16) * 0.91 - (z + 0.28) * -0.42                       # across it (+ = lateral)
            if -0.04 < u_ < 0.3:
                fall = math.exp(-((u_ - 0.11) / 0.12) ** 2)
                d -= 0.035 * fall * math.exp(-(v_ / 0.025) ** 2)
                d += 0.03 * fall * math.exp(-((v_ - 0.06) / 0.04) ** 2)
            d += 0.015 * _g2(x, z, 0.0, -0.6, 0.17, 0.04)                      # fuller lower lip
        elif self.eye_s > 1.0:
            # r5 (people/history r4 [major]): a larger almond (1.4x), 0.04 lower, under a heavy upper lid
            # standing ~0.024 proud and a brow ridge that overhangs it, so the gaze is deep-set
            # r5b (coordinator): sculpted planes after the Phidian type (Elean coins, Otricoli): a strong
            # brow shelf that flows through the glabella into a straight nose bridge, deep orbits under it,
            # a broad zygomatic plane with a soft hollow below, a temple hollow defining the plane's edge,
            # nasolabial grooves and a fuller lower lip
            d += 0.085 * _g2(ax, z, 0.3, ez + 0.17, 0.2, 0.05)                 # brow shelf
            d += 0.05 * _g2(x, z, 0.0, ez + 0.15, 0.11, 0.07)                  # glabella -> nose root
            d -= 0.17 * _g2(ax, z, EYE_X, ez, 0.17 * es, 0.065 * es)          # deep orbit
            d += 0.04 * _g2(ax, z, EYE_X, ez + 0.07 * es, 0.15 * es, 0.022)   # upper lid fold
            d += 0.02 * _g2(ax, z, EYE_X, ez - 0.065 * es, 0.14 * es, 0.018)  # lower lid
            d += 0.07 * _g2(ax, z, 0.5, ez - 0.14, 0.14, 0.08)                 # zygomatic plane
            d -= 0.06 * _g2(ax, z, 0.48, -0.32, 0.11, 0.09)                    # hollow under the cheekbone
            d -= 0.05 * _g2(ax, z, 0.66, ez + 0.13, 0.07, 0.09)                # temple hollow
            d -= 0.04 * _g2(x, z, 0.0, -0.47, 0.2, 0.05)                       # upper lip under the moustache
            d -= 0.025 * _g2(ax, z, 0.23, -0.34, 0.035, 0.08)                  # nasolabial groove
            d += 0.015 * _g2(x, z, 0.0, -0.6, 0.17, 0.04)                      # fuller lower lip
        else:
            d -= 0.11 * _g2(ax, z, EYE_X, ez, 0.2, 0.068)                   # deep eye sockets
            d += 0.028 * _g2(ax, z, EYE_X, ez + 0.049, 0.16, 0.02)          # heavy upper lids
            d += 0.012 * _g2(ax, z, EYE_X, ez - 0.055, 0.15, 0.016)         # lower lids
        if self.eyeballs:
            d += 0.052 * _g2(ax, z, EYE_X, ez - 0.007, 0.1, 0.04)
        if -0.36 < z < 0.30:                                            # straight nose continuing the brow
            prof = (0.30 - z) / 0.58 if z > -0.28 else max(0.0, 1 - (-0.28 - z) / 0.08)
            wdt = 0.09 + 0.055 * max(0.0, -z)
            d += self.nose * prof * math.exp(-(x / wdt) ** 4)
        d += 0.045 * _g2(ax, z, 0.12, -0.31, 0.06, 0.05)               # nostril wings
        d -= 0.02 * _g2(x, z, 0.0, -0.40, 0.05, 0.04)                  # philtrum
        d += 0.05 * _g2(x, z, 0.0, -0.475, 0.22, 0.045)                # upper lip
        d -= 0.045 * _g2(x, z, 0.0, -0.530, 0.25, 0.016)               # level mouth line
        d -= 0.022 * _g2(ax, z, 0.25, -0.545, 0.04, 0.04)              # mouth corners, not upturned
        d += 0.06 * _g2(x, z, 0.0, -0.590, 0.19, 0.045)                # full lower lip
        d -= 0.035 * _g2(x, z, 0.0, -0.675, 0.20, 0.035)               # labiomental groove
        d += (0.11 if self.female else 0.06) * _g2(x, z, 0.0, -0.830, 0.27, 0.11)   # chin
        if not self.almond:
            d += 0.022 * _g2(ax, z, 0.56, 0.00, 0.14, 0.10)            # cheekbones
        return d

    def shape(self, d, face=True):
        d = d.normalized()
        x, y, z = d
        sx = sy = 1.0
        if z < 0:                                   # jaw: square, back of the jaw pulled in
            t = -z
            sx *= 1 - 0.16 * t ** 2.2
            sy *= (1 - 0.45 * t ** 1.3) if y > 0 else (1 - 0.06 * t ** 2)
        if y < 0:                                   # flatter facial plane
            sy *= 1 - 0.14 * max(0.0, -y) ** 3
        if self.eye_s > 1.0 and y < 0:              # r5b: the sides of the face turn back at the cheekbones
            sx *= 1 - 0.07 * max(0.0, -y) ** 2
        p = Vector((x * sx, y * sy, z))
        if face:
            wf = max(0.0, min(1.0, (-y - 0.22) / 0.40))
            if wf > 0:
                p = p + p.normalized() * (self.disp(x, z) * wf)
        return p

    def face_fwd(self, x, z):
        q = 1 - x * x - z * z
        if q <= 0.0004:
            return None
        return -self.shape(Vector((x, -math.sqrt(q), z))).y

    def head_mesh(self, name, mat, col):
        bm = bmesh.new()
        if self.almond:                              # finer grid for the crisper eye / brow / cheek forms
            bmesh.ops.create_uvsphere(bm, u_segments=192, v_segments=144, radius=1.0)
        else:
            bmesh.ops.create_uvsphere(bm, u_segments=112, v_segments=84, radius=1.0)
        for v in bm.verts:
            v.co = self.w(self.shape(v.co))
        return W.bm_to_obj(name, bm, mat, collection=col, smooth=True)

    def eyes(self, name, m_white, m_iris, m_pupil, col, gaze_down=0.05, m_lash=None, m_lid=None):
        """Inlaid eyes: a white stone ball in the socket, framed by the lids into an almond; a dark
        iris and pupil set in it, gazing a little down toward the worshipper. With eye_s > 1 (r5 Zeus):
        a larger opening, an iris disc at ~45 % of the opening width with a darker core, and a thin
        bronze lash plate along the upper lid edge (m_lash)."""
        a, b, c_, l_, d_ = Acc(), Acc(), Acc(), Acc(), Acc()
        X = Vector((1, 0, 0))
        es, ez = self.eye_s, self.eye_z
        for s in (-1, 1):
            de = Vector((s * EYE_X, -math.sqrt(1 - EYE_X ** 2 - ez ** 2), ez))
            floor = self.w(self.shape(de))
            erf = 0.16 * self.rf
            ctr = floor + X * ((0.09 + 0.03 * (es - 1)) * self.rf - erf)
            ry, rz = 0.25 * self.rl * es, 0.13 * self.ru * (1.0 if es <= 1.0 else 0.85 * es)
            a.ell(ctr, (erf, ry, rz), sub=3)
            g = Vector((1.0, -s * 0.05, -gaze_down)).normalized()
            ip = ctr + Vector((g.x * erf, g.y * ry, g.z * rz))
            rot = g.to_track_quat('X', 'Z').to_matrix().to_4x4()
            if es > 1.0:
                ip = ip + Vector((0, 0, 0.012 * self.ru))       # iris tucked under the upper lid
                b.ell(ip - g * (0.004 * self.rf), (0.012 * self.rf, 0.15 * self.rl, 0.15 * self.rl), rot, sub=3)
                c_.ell(ip + g * (0.002 * self.rf), (0.010 * self.rf, 0.07 * self.rl, 0.07 * self.rl), rot, sub=2)
                if m_lash is not None:
                    # heavy upper lid: an ivory shell over the top of the eyeball whose lower edge arcs over
                    # the iris (covers its top), with a thin bronze lash plate just showing beneath it
                    lc = ctr + Vector((0.0, 0.0, 0.66 * rz))
                    d_.ell(lc + Vector((0.008 * self.rf, 0, 0)), (erf * 1.1, ry * 1.04, rz * 0.52), sub=3)
                    l_.ell(lc + Vector((-0.002 * self.rf, 0, -0.05 * rz)), (erf * 1.06, ry * 0.98, rz * 0.52), sub=3)
                    # r5b: lower lid shell, so the opening is an almond (about -0.5 .. +0.14 rz)
                    d_.ell(ctr + Vector((0.004 * self.rf, 0, -0.86 * rz)), (erf * 1.05, ry * 0.96, rz * 0.38), sub=3)
            else:
                # soft-edged iris: a wide, thin warm-brown halo and a slightly raised dark-brown core
                b.ell(ip - g * (0.004 * self.rf), (0.012 * self.rf, 0.112 * self.rl, 0.1 * self.rl), rot, sub=2)
                c_.ell(ip + g * (0.002 * self.rf), (0.010 * self.rf, 0.080 * self.rl, 0.074 * self.rl), rot, sub=2)
        out = [a.obj(name + '_eyes', m_white, smooth=True, coll=col), b.obj(name + '_irisrim', m_iris, smooth=True, coll=col),
               c_.obj(name + '_iriscore', m_pupil, smooth=True, coll=col)]
        if m_lash is not None and es > 1.0:
            out.append(l_.obj(name + '_lashes', m_lash, smooth=True, coll=col))
            out.append(d_.obj(name + '_lids', m_lid or m_white, smooth=True, coll=col))
        return out

    def face_pt(self, x, z, hollow=True):
        """World point of the face surface at head-sphere (x, z); hollow=False: without the orbit hollow
        (the 'lid plane')."""
        q = max(1e-4, 1 - x * x - z * z)
        self._nohollow = not hollow
        p = self.w(self.shape(Vector((x, -math.sqrt(q), z))))
        self._nohollow = False
        return p

    def face_n(self, x, z, hollow=True, e=0.01):
        tx = self.face_pt(x + e, z, hollow) - self.face_pt(x - e, z, hollow)
        tz = self.face_pt(x, z + e, hollow) - self.face_pt(x, z - e, hollow)
        n = tz.cross(tx).normalized()
        return n if n.x > 0 else -n

    def eyes_almond(self, name, m_white, m_iris, m_pupil, m_lid, col, gaze_down=0.1, r_up=0.03, r_lo=0.018,
                    iris_frac=0.4, n_phi=48):
        """r6 inlaid eyes: an almond opening (pointed corners, height:width ~0.4) between a convex rolled
        upper lid that catches the key light and a thinner lower lid, both lofted from the face surface; a
        light ivory-stone eyeball sitting just behind the lid plane; an iris disc of iris_frac of the
        opening width (dark stone, polished, so it carries a catchlight) with a darker core."""
        A = self.almond
        ex, a, hu, hl, ez = A['x'], A['a'], A['hu'], A['hl'], self.eye_z
        a_e, b_e, c_e, lid = Acc(), Acc(), Acc(), []
        for s in (-1, 1):
            def edge(phi):
                t = math.cos(phi)
                if math.sin(phi) >= 0:
                    zz = ez + hu * (1 - t * t) * (1 - 0.22 * t)          # upper arc, peak toward the nose
                else:
                    zz = ez - hl * (1 - t * t) ** 1.1 * (1 + 0.18 * t)   # lower arc, lowest a little outward
                return ex + a * t, zz + 0.012 * t                        # outer corner slightly higher
            ring_cols = []
            for k in range(n_phi):
                phi = 2 * math.pi * k / n_phi
                up = math.sin(phi) >= 0
                xe, ze = edge(phi)
                r = r_up if up else r_lo
                # outer point of the lid skin: beyond the almond, on the face (sunk a little into it)
                xo = ex + (xe - ex) * 1.55 + 0.03 * math.cos(phi)
                zo = ez + (ze - ez) * 1.9 + (0.05 if up else -0.035) * abs(math.sin(phi)) ** 0.5
                prof = []
                for sv, off in ((0.0, -0.2), (0.25, 0.0), (0.5, 0.25), (0.72, 0.65), (0.88, 0.95)):
                    # from the hollowed face (sunk a little into it) up to the lid plane, then proud of it
                    xx, zz = xo + (xe - xo) * sv, zo + (ze - zo) * sv
                    bl = min(1.0, sv / 0.6) ** 2 * (3 - 2 * min(1.0, sv / 0.6))
                    P = self.face_pt(s * xx, zz, hollow=True).lerp(self.face_pt(s * xx, zz, hollow=False), bl)
                    n = self.face_n(s * xx, zz, hollow=bl < 0.5)
                    prof.append(P + n * (r * off if sv > 0 else -0.004))
                P0 = self.face_pt(s * xe, ze, hollow=False)
                n0 = self.face_n(s * xe, ze, hollow=False)
                ctr0 = self.face_pt(s * ex, ez, hollow=False)
                inward = (ctr0 - P0); inward = (inward - n0 * inward.dot(n0)).normalized()
                prof.append(P0 + n0 * r * 0.75 + inward * r * 0.55)           # the rolled lid edge
                prof.append(P0 + n0 * r * 0.05 + inward * r * 0.75)
                prof.append(P0 - n0 * r * 1.8 + inward * r * 0.35)            # tucked behind into the eyeball
                ring_cols.append(prof)
            lid.append([list(rw) for rw in zip(*ring_cols)])
            # eyeball: front just behind the lid plane, flattened, aligned to the face normal at the eye
            C0 = self.face_pt(s * ex, ez, hollow=False)
            nc = self.face_n(s * ex, ez, hollow=False)
            dep = A.get('ball_depth', 0.1)
            rot = nc.to_track_quat('X', 'Z').to_matrix().to_4x4()
            ball_c = C0 - nc * (dep + 0.006)
            a_e.ell(ball_c, (dep, 1.6 * a * self.rl, 1.25 * (hu + hl) * self.ru), rot, sub=4)
            # iris: a polished dark stone lens on the eyeball front, gazing a little down and inward
            g = Quaternion(Vector((0, 0, 1)), -s * 0.06) @ nc
            g = (g + Vector((0, 0, -gaze_down))).normalized()
            ri = iris_frac * a * self.rl
            ip = ball_c + Vector((g.x * dep, g.y * dep, g.z * dep * 0.9)) + nc * 0.0015
            ip = ip + Vector((0, 0, 0.12 * hu * self.ru))
            rg = g.to_track_quat('X', 'Z').to_matrix().to_4x4()
            b_e.ell(ip, (0.010, ri, ri), rg, sub=4)
            c_e.ell(ip + g * 0.0035, (0.008, ri * 0.42, ri * 0.42), rg, sub=3)
        out = [a_e.obj(name + '_eyes', m_white, smooth=True, coll=col), b_e.obj(name + '_irisrim', m_iris, smooth=True, coll=col),
               c_e.obj(name + '_iriscore', m_pupil, smooth=True, coll=col)]
        bm = bmesh.new()
        for rings in lid:
            R = [[bm.verts.new(tuple(p)) for p in ring] for ring in rings]
            n_ = len(R[0])
            for i in range(len(R) - 1):
                for k in range(n_):
                    k2 = (k + 1) % n_
                    bm.faces.new((R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k]))
        lo = W.bm_to_obj(name + '_lids', bm, m_lid, collection=col, smooth=True)
        lo.modifiers.new('sub', 'SUBSURF').levels = 1
        out.append(lo)
        return out

    def scalp(self, d, lift=1.0):
        d = d.normalized()
        return self.w(Vector((d.x * 1.05 * lift, d.y * 1.04 * lift + 0.02, d.z * 1.02 * lift + 0.03)))

    def hair(self, name, mat, col, long_locks=True, voxel=0.014, bun=False):
        """Hair parted at the centre, thick wavy locks sweeping back over the temples and ears (film 06
        method); for Zeus long locks falling behind the neck to the shoulders (Elean coins)."""
        bm = bmesh.new()
        rnd = random.Random(6)
        cap = Matrix.Translation(self.w(Vector((0, 0.22, 0.18)))) @ Matrix.Diagonal((self.rf * 0.97, self.rl * 0.98, self.ru * 0.92, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=1.0, matrix=cap)
        rl = self.rl
        for s in (-1, 1):
            for k in range(18):
                yk = -0.80 + k * 0.09
                pts, rad = [], []
                n = 14
                for i in range(n + 1):
                    u = i / n
                    a_ = 0.10 + u * (1.45 if yk > -0.55 else 1.25)
                    wave = 0.07 * math.sin(u * math.pi * 3.0 + k * 0.9)
                    yy = yk + 0.25 * u * (1 if yk > -0.6 else 0.6) + wave
                    d = Vector((s * math.sin(a_), yy, math.cos(a_)))
                    if d.normalized().z < -0.15 and yy < 0.25:
                        break
                    pts.append(self.scalp(d, 0.99 + 0.02 * math.sin(u * math.pi)))
                    rad.append(rl * (0.2 * (1.0 - 0.40 * u) + 0.035 * rnd.random()))
                if len(pts) > 2:
                    W._tube(bm, pts, rad, 7)
        for k in range(9):                               # back of the skull to the nape
            xk = -0.6 + k * 0.15
            pts, rad = [], []
            for i in range(11):
                u = i / 10
                a_ = 0.35 + u * 1.6
                d = Vector((xk * (1 - 0.3 * u) + 0.05 * math.sin(u * 9 + k), math.sin(a_), math.cos(a_)))
                pts.append(self.scalp(d, 1.0))
                rad.append(rl * 0.21 * (1 - 0.4 * u))
            W._tube(bm, pts, rad, 7)
        for k in range(12):                              # front: hair rising from the hairline and rolling back
            xk = -0.66 + k * 0.12
            pts, rad = [], []
            for i in range(9):
                u = i / 8
                dv = Vector((xk * (1 + 0.35 * u), -0.92 + 0.75 * u, 0.44 + 0.5 * u + 0.05 * math.sin(3 * u + k)))
                pts.append(self.scalp(dv, 1.0 + 0.03 * math.sin(math.pi * u)))
                rad.append(rl * (0.15 + 0.06 * math.sin(math.pi * u)))
            W._tube(bm, pts, rad, 7)
        for s in (-1, 1):                                # temples: locks sweeping down over the ears to the beard
            for k in range(5):
                pts, rad = [], []
                for i in range(9):
                    u = i / 8
                    pts.append(self.scalp(Vector((s * (0.7 + 0.25 * u), -0.55 + 0.12 * k + 0.25 * u, 0.42 - 0.75 * u)), 1.0))
                    rad.append(rl * (0.17 - 0.04 * u))
                W._tube(bm, pts, rad, 7)
        if long_locks:
            # volume (Elean coin): thick rolled locks along the wreath line, above and below it, so the
            # wreath sits IN the hair, and a full mass at the temples (+0.06-0.08 head-heights)
            for row, (zb, lift, rr) in enumerate(((0.46, 1.1, 0.2), (0.62, 1.12, 0.19), (0.8, 1.08, 0.17))):
                for k in range(26):
                    th0 = math.radians(-160 + 320 * k / 25)
                    pts, rad = [], []
                    for i in range(7):
                        u = i / 6
                        th = th0 + 0.16 * u * (1 if th0 > 0 else -1)          # S-lock sweeping back
                        zz = zb + 0.08 * math.sin(math.pi * u) * (1 if k % 2 else -1) - 0.04 * u
                        d = Vector((math.sin(th), -math.cos(th), zz))
                        pts.append(self.scalp(d, lift + 0.025 * math.sin(math.pi * u)))
                        rad.append(rl * rr * (0.75 + 0.35 * math.sin(math.pi * u)))
                    W._tube(bm, pts, rad, 7)
            for s in (-1, 1):                            # temple masses over the ears
                for k in range(4):
                    c = self.scalp(Vector((s * 0.9, -0.42 + 0.16 * k, 0.22 - 0.1 * k)), 1.08)
                    r = rl * 0.24
                    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0,
                                               matrix=Matrix.Translation(c) @ Matrix.Diagonal((r, r * 0.8, r * 1.1, 1)))
            for k in range(14):                          # long locks behind the neck onto the shoulders
                xk = -0.78 + k * (1.56 / 13)
                pts, rad = [], []
                for i in range(15):
                    u = i / 14
                    if u < 0.3:
                        a_ = 0.9 + u / 0.3 * 1.2
                        d = Vector((xk * (1 - 0.2 * u), math.sin(a_), math.cos(a_)))
                        pts.append(self.scalp(d, 1.02))
                    else:
                        t = (u - 0.3) / 0.7
                        wv = 0.06 * math.sin(8 * t + k * 1.3)
                        pts.append(self.w(Vector((xk * (0.88 + 0.55 * t) + wv, 0.8 + 0.42 * t, -0.42 - 1.45 * t))))
                    rad.append(rl * (0.19 - 0.06 * u))
                W._tube(bm, pts, rad, 7)
            for s in (-1, 1):                            # locks behind the ears, down the sides of the neck
                for k in range(3):
                    pts, rad = [], []
                    for i in range(11):
                        t = i / 10
                        wv = 0.05 * math.sin(7 * t + k * 2.0)
                        pts.append(self.w(Vector((s * (0.84 + 0.3 * t + 0.07 * k) + wv, 0.22 + 0.14 * k - 0.05 * t, -0.12 - 1.5 * t))))
                        rad.append(rl * (0.17 - 0.06 * t))
                    W._tube(bm, pts, rad, 7)
        if bun:                                          # krobylos knot at the back
            bc = self.w(Vector((0, 1.0, 0.05)))
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0,
                                       matrix=Matrix.Translation(bc) @ Matrix.Diagonal((0.42 * self.rf, 0.5 * self.rl, 0.4 * self.ru, 1)))
        ob = W.bm_to_obj(name, bm, mat, collection=col, smooth=True)
        return remesh_smooth(ob, voxel, 8, 0.5)

    def beard_pt(self, u, v, lift):
        z = -0.22 - 1.45 * v
        vv = min(1.0, max(0.0, v))
        # jaw width at the top, swelling to ~1.3x the jaw below the chin (Elean coin: broad rounded beard)
        hw = 0.99 + 0.32 * min(1.0, max(0.0, (v - 0.35) / 0.45)) ** 1.2 - 0.12 * max(0.0, v - 0.95) / 0.2
        x = u * hw
        ff = self.face_fwd(x, z) if (z > -0.97 and abs(x) < 0.99) else None
        fm = (0.66 + 0.45 * vv) * math.sqrt(max(0.0, 1 - min(1.0, abs(u)) ** 2))
        f = max(ff + 0.02 if ff is not None else -1.0, fm)
        return self.w(Vector((x, -(f + lift), z)))

    @staticmethod
    def beard_top(u):
        """Upper beard boundary (v) along the line ear lobe -> nostril base: low at the front, rising a
        little toward the ear; the cheeks above stay ivory."""
        return 0.06 + 0.08 * (1 - min(1.0, abs(u)))

    def beard(self, name, mat, col, voxel=0.013):
        """Full rounded beard of S-shaped locks in three main tiers (each ~0.03 head-heights proud of the
        next) below a cheek band that starts on the ear-lobe -> nostril line; the lower edge is a convex U
        reaching ~0.15 head-heights onto the chest; drooping moustache with an ivory gap above the lip."""
        bm = bmesh.new()
        rnd = random.Random(11)
        # (v0, u positions, length, lift): cheek band then three tiers from the chin downward
        tiers = [(None, (0.62, 0.74, 0.86, 0.96), 0.3, 0.05),
                 (0.3, (0.05, 0.18, 0.31, 0.44, 0.57, 0.7, 0.83, 0.95), 0.42, 0.1),
                 (0.55, (0.08, 0.22, 0.36, 0.5, 0.64, 0.78, 0.92), 0.42, 0.07),
                 (0.8, (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.93), 0.38, 0.04)]
        for (v0_, us, L, lf) in tiers:
            for s in (-1, 1):
                for u0 in us:
                    u0s = s * u0 + rnd.uniform(-0.02, 0.02)
                    v0 = self.beard_top(u0) if v0_ is None else (v0_ + ((0.09 if u0 < 0.25 else 0.05) if (v0_ == 0.3 and u0 < 0.4) else 0.0))
                    ph = rnd.uniform(0, 6.3)
                    # convex U-shaped lower edge: locks shorten toward the sides
                    LL = L * rnd.uniform(0.92, 1.08) * (1 - 0.38 * u0 * u0 if v0_ is not None else 1.0)
                    pts, rad = [], []
                    n = 12
                    for i in range(n + 1):
                        t = i / n
                        v = v0 + LL * t
                        # S-lock: a full sine period across the lock
                        u = u0s * (1 - 0.12 * t) + 0.06 * math.sin(2 * math.pi * t + ph) * (0.4 + 0.6 * t)
                        lift = lf - 0.08 * (1 - t) ** 3 + 0.03 * math.sin(math.pi * t)
                        pts.append(self.beard_pt(u, v, lift))
                        rad.append(self.rl * 0.15 * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.3 + t * 1.2))))
                    ve = v0 + LL
                    for (dv, dl, rr) in ((0.025, 0.03, 0.6), (0.01, 0.055, 0.5), (-0.015, 0.05, 0.4)):
                        pts.append(self.beard_pt(u, ve + dv, lf + dl))
                        rad.append(self.rl * 0.15 * rr)
                    W._tube(bm, pts, rad, 7)
        for vi in range(13):                               # core mass under the locks (keeps cheeks and lips free)
            v = 0.1 + vi * 0.075
            for ui in range(11):
                u = -1.0 + ui * 0.2
                if v < self.beard_top(u) + 0.04 or (abs(u) < 0.5 and v < 0.36):
                    continue
                if v > 1.05 - 0.3 * u * u:                  # inside the U
                    continue
                c = self.beard_pt(u, v, -0.04)
                r = self.rl * 0.17
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((r, r, r * 1.2, 1)))
        ob = W.bm_to_obj(name, bm, mat, collection=col, smooth=True)
        ob = remesh_smooth(ob, voxel, 6, 0.5)
        # r5b: the moustache is built apart from the remeshed beard (6 smoothing passes thinned it to a line):
        # two thick drooping locks that cover the upper lip and overlap the corners of the lower lip
        bm = bmesh.new()
        for s in (-1, 1):
            xz = [(0.02, -0.39), (0.12, -0.425), (0.22, -0.47), (0.31, -0.53), (0.39, -0.61), (0.45, -0.72)]
            pts, rad = [], []
            for i, (x, z) in enumerate(xz):
                ff = self.face_fwd(s * x, z) or 0.6
                pts.append(self.w(Vector((s * x, -(ff + 0.03), z))))
                rad.append(self.rl * (0.06 - 0.006 * i))
            W._tube(bm, pts, rad, 10)
            for k in range(3):                             # lock grooves along the moustache
                pts = []
                for i, (x, z) in enumerate(xz[:-1]):
                    ff = self.face_fwd(s * x, z) or 0.6
                    pts.append(self.w(Vector((s * x, -(ff + 0.06), z + (k - 1) * 0.022))))
                W._tube(bm, pts, [self.rl * 0.022] * len(pts), 6)
        mo = W.bm_to_obj(name + '_moustache', bm, mat, collection=col, smooth=True)
        sm_ = mo.modifiers.new('sub', 'SUBSURF'); sm_.levels = 1; sm_.render_levels = 2
        return ob

    def wreath(self, name, m_leaf, m_band, col, n_side=17, leaf_len=0.42, leaf_w=0.1, lift=1.2, z0=0.5, z1=0.72,
               ties=True, out=0.18, spread=(0.55, -0.5), band_r=0.035):
        """Olive wreath: a band round the head with paired lanceolate leaves all pointing toward the
        front, where the two branches meet over the forehead."""
        lv = Acc(); bd = Acc()
        L = leaf_len * self.rl; Wd = leaf_w * self.rl
        def band_pt(th):
            return self.scalp(Vector((math.sin(th), -math.cos(th), z0 + (z1 - z0) * (1 - math.cos(th)) / 2)), lift)
        ths = [math.radians(-168 + 336 * i / 60) for i in range(61)]
        bd.tube([band_pt(t) for t in ths], [band_r * self.rl] * len(ths), 6)
        for s in (-1, 1):
            for k in range(n_side):
                th = s * math.radians(8 + 158 * k / (n_side - 1))
                p = band_pt(th)
                fwd = (band_pt(th - s * 0.05) - p).normalized()          # along the band toward the front
                nrm = (p - self.c).normalized()
                for side, ang in ((1, spread[0]), (-1, spread[1])):
                    q = Quaternion(nrm, ang + 0.1 * math.sin(k * 2.3))
                    dv = q @ fwd
                    dv = (dv + nrm * out).normalized()
                    _blade(lv, p + nrm * 0.01 * self.rl, dv, nrm, L * (0.85 + 0.15 * ((k + side) % 2)), Wd)
        out = []
        o = lv.obj(name + '_leaves', m_leaf, smooth=True, coll=col)
        so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.012 * self.rl / 0.47
        out.append(o)
        if ties:                                                         # ribbon ends tied at the back
            for s in (-1, 1):
                p = band_pt(math.radians(178) * s)
                bd.tube([p, p + Vector((-0.25 * self.rf, s * 0.12 * self.rl, -0.6 * self.ru)),
                         p + Vector((-0.35 * self.rf, s * 0.2 * self.rl, -1.3 * self.ru))],
                        [0.04 * self.rl, 0.035 * self.rl, 0.025 * self.rl], 6)
        out.append(bd.obj(name + '_band', m_band, smooth=True, coll=col))
        return out


def build_nike(M, col, loc, rot_z, scale_h=2.0):
    """The Nike on Zeus's palm: ivory flesh, gold peplos with an overfold, gold hair in a knot with a
    wreath, gold feathered wings from the shoulder blades; she turns to Zeus and lifts a wreath to
    him, a red taenia hanging from her other hand. Built in human units (1.7 m) under a scaled root."""
    ivory, gold = M['ivory'], M['gold']
    root = bpy.data.objects.new('Nike', None); W.link(root, col)
    parts = []

    def own(o):
        o.parent = root
        parts.append(o)
        return o
    # body: torso and bare arms (the right arm lifts the wreath toward Zeus)
    J = [('pelvis', (0, 0, 0.95), (0.1, 0.14)), ('waist', (0, 0, 1.08), (0.08, 0.11)), ('chest', (0.005, 0, 1.25), (0.092, 0.128)),
         ('neckb', (0.0, 0, 1.41), (0.05, 0.065)), ('neck', (0.014, 0, 1.49), 0.041),
         ('shR', (-0.005, -0.162, 1.372), 0.045), ('elR', (0.14, -0.22, 1.35), 0.037), ('wrR', (0.28, -0.25, 1.5), 0.027),
         ('haR', (0.32, -0.252, 1.545), 0.025),
         ('shL', (-0.005, 0.162, 1.372), 0.045), ('elL', (0.04, 0.215, 1.135), 0.035), ('wrL', (0.13, 0.215, 0.96), 0.025),
         ('haL', (0.16, 0.205, 0.9), 0.024)]
    nm = [j[0] for j in J]
    E = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'neckb'), ('neckb', 'neck'), ('neckb', 'shR'), ('shR', 'elR'),
         ('elR', 'wrR'), ('wrR', 'haR'), ('neckb', 'shL'), ('shL', 'elL'), ('elL', 'wrL'), ('wrL', 'haL')]
    own(W.skeleton_statue('Nike_body', [j[1] for j in J], [(nm.index(a), nm.index(b)) for a, b in E],
                          [j[2] for j in J], ivory, subdiv=2, collection=col))
    # head tilted up toward Zeus's face
    HF = HeadFrame((0.022, 0, 1.588), 0.072, 0.094, 0.11, female=True, nose=0.2, eyeballs=True)
    hp = [HF.head_mesh('Nike_head', ivory, col), HF.hair('Nike_hair', M['gold_hair'], col, long_locks=False, voxel=0.0045, bun=True)]
    hp += HF.wreath('Nike_headwreath', M['olive_leaf'], gold, col, n_side=9, leaf_len=0.42, leaf_w=0.11, lift=1.16, ties=False)
    piv = Vector((0.014, 0, 1.49))
    Tm = Matrix.Translation(piv) @ Matrix.Rotation(-0.33, 4, 'Y') @ Matrix.Translation(-piv)
    for o in hp:
        o.data.transform(Tm)
        own(o)
    # peplos (gold) with deep vertical folds, bust, the left knee pressing through, hem trailing back
    prof = [(0.02, 0.2, 0.27, 0.10), (0.15, 0.185, 0.25, 0.09), (0.4, 0.165, 0.22, 0.07), (0.7, 0.15, 0.2, 0.05),
            (0.92, 0.135, 0.185, 0.035), (1.05, 0.1, 0.14, 0.02), (1.15, 0.104, 0.145, 0.015), (1.27, 0.11, 0.152, 0.012),
            (1.36, 0.09, 0.172, 0.01), (1.415, 0.05, 0.085, 0.0)]

    def pf(z):
        for (za, *a), (zb, *b) in zip(prof[:-1], prof[1:]):
            if za <= z <= zb:
                t = (z - za) / (zb - za)
                return [a[i] + (b[i] - a[i]) * t for i in range(3)]
        return prof[-1][1:] if z > prof[-1][0] else prof[0][1:]

    def ppt(z, th, grow=0.0):
        ax_, ay_, amp = pf(z)
        c_, s_ = math.cos(th), math.sin(th)
        r = 1 + amp * (0.7 * math.sin(13 * th + 3 * z) + 0.3 * math.sin(29 * th + 5 * z))
        x = ax_ * c_ * r - 0.07 * max(0.0, (0.6 - z) / 0.6) ** 1.5
        y = ay_ * s_ * r
        if c_ > 0:
            x += (0.036 * (_g2(y, z, 0.066, 1.235, 0.05, 0.06) + _g2(y, z, -0.066, 1.235, 0.05, 0.06))
                  + 0.04 * _g2(y, z, 0.075, 0.52, 0.07, 0.22)) * c_
        if grow:
            hl = math.hypot(x, y) or 1.0
            x += x / hl * grow; y += y / hl * grow
        return Vector((x, y, z))
    nseg = 64
    zs = [0.02 + (1.415 - 0.02) * (i / 30) ** 0.9 for i in range(31)]
    rings = [[ppt(z, 2 * math.pi * k / nseg) for k in range(nseg)] for z in zs]
    pe = own(loft('Nike_peplos', rings, gold, closed=True, solid=0.012, coll=col))
    pe.modifiers.new('sub', 'SUBSURF').levels = 1
    # overfold (apoptygma) from the shoulders to the hips, hem dipping at the sides
    rings = []
    for i in range(14):
        t = i / 13
        ring = []
        for k in range(nseg):
            th = 2 * math.pi * k / nseg
            zh = 0.9 - 0.09 * math.sin(th) ** 2 + 0.015 * math.sin(9 * th)
            z = 1.37 + (zh - 1.37) * t
            ring.append(ppt(z, th, grow=0.012 + 0.03 * t * t))
        rings.append(ring)
    ov = own(loft('Nike_overfold', rings, gold, closed=True, solid=0.01, coll=col))
    ov.modifiers.new('sub', 'SUBSURF').levels = 1
    # feet with gold sandals peeping from the hem
    ft = Acc(); so = Acc()
    for sd, fx in ((1, 0.19), (-1, 0.12)):
        ft.ell(Vector((fx, sd * 0.07, 0.035)), (0.07, 0.036, 0.03), sub=2)
        so.box((0.2, 0.08, 0.016), Vector((fx - 0.03, sd * 0.07, 0.008)))
    own(ft.obj('Nike_feet', ivory, smooth=True, coll=col)); own(so.obj('Nike_soles', gold, coll=col))
    # wings: bone along the leading edge, three rows of coverts, secondaries, a fan of primaries
    wa = Acc()
    for sd in (-1, 1):
        P0 = Vector((-0.085, sd * 0.075, 1.33))
        A = Vector((-0.5, sd * 0.42, 0.76)).normalized()
        B0 = Vector((-0.45, sd * 0.2, -0.87))
        B = (B0 - A * A.dot(B0)).normalized()
        N = A.cross(B).normalized()
        if N.x > 0:
            N = -N                                         # N points to the wing's back (away from her front)
        A2 = (A + Vector((-0.45, sd * 0.05, 0.05))).normalized()
        P1 = P0 + A * 0.34
        P2 = P1 + A2 * 0.26

        def LE(t):
            return P0.lerp(P1, t / 0.55) if t < 0.55 else P1.lerp(P2, (t - 0.55) / 0.45)
        wa.tube([P0, LE(0.27), P1, LE(0.78), P2], [0.045, 0.036, 0.03, 0.022, 0.012], 8)
        for i in range(9):                                  # primaries
            f = i / 8
            t = 0.55 + 0.45 * f
            dv = B.lerp(A2, 0.12 + 0.72 * f)
            _feather(wa, LE(t) + B * 0.03 + N * (-0.006 * (i % 2)), dv, N, 0.44 + 0.2 * f, 0.075 - 0.02 * f, 0.009)
        for i in range(11):                                 # secondaries
            t = i / 10 * 0.55
            _feather(wa, LE(t) + B * 0.05 + N * 0.004, B + A * (0.08 + 0.3 * t), N, 0.34 + 0.12 * t / 0.55, 0.08, 0.009)
        for r in range(3):                                  # coverts, rows overlapping like tiles
            for i in range(12):
                t = (i + 0.5) / 12 * (0.97 if r == 0 else 0.88)
                _feather(wa, LE(t) + B * (0.0 + 0.06 * r) + N * (0.012 * (3 - r) + 0.008), B + A * 0.35, N,
                         0.1 + 0.055 * r, 0.06, 0.012)
    own(wa.obj('Nike_wings', gold, smooth=True, coll=col))
    # the wreath she lifts toward Zeus, and the taenia hanging from her left hand
    hand = Vector((0.32, -0.252, 1.545))
    up = Vector((-0.45, 0, 1)).normalized()
    side = Vector((0, 1, 0))
    nrm = side.cross(up).normalized()
    cw = hand + up * 0.105 + Vector((0.03, 0, 0))
    wl = Acc(); wb = Acc()
    ring = [cw + (up * math.cos(2 * math.pi * k / 32) + side * math.sin(2 * math.pi * k / 32)) * 0.1 for k in range(33)]
    wb.tube(ring, [0.009] * 33, 6)
    for k in range(26):
        a_ = 2 * math.pi * k / 26
        p = cw + (up * math.cos(a_) + side * math.sin(a_)) * 0.1
        tang = (-up * math.sin(a_) + side * math.cos(a_))
        rad = (p - cw).normalized()
        for sgn in (1, -1):
            _blade(wl, p, (tang + rad * 0.45 * sgn + nrm * 0.2).normalized(), nrm, 0.055, 0.018)
    o = own(wl.obj('Nike_wreath_leaves', M['olive_leaf'], smooth=True, coll=col))
    o.modifiers.new('sol', 'SOLIDIFY').thickness = 0.004
    own(wb.obj('Nike_wreath_band', gold, smooth=True, coll=col))
    hl = Vector((0.16, 0.205, 0.9))
    rings = []
    for i in range(12):
        t = i / 11
        c_ = hl + Vector((0.04 * math.sin(3 * t) - 0.02 * t, 0.02 * math.sin(5 * t), -0.62 * t))
        tw = 0.6 * math.sin(4 * t)
        dx = Vector((math.cos(tw), math.sin(tw), 0)) * 0.028
        rings.append([c_ - dx, c_ + dx])
    ta = own(loft('Nike_taenia', rings, M['red_ribbon'], solid=0.006, coll=col))
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    s = scale_h / 1.7
    root.scale = (s, s, s)
    return root


# r6: Zeus's eye opening in head-sphere units (centre x, half-width a, upper / lower heights; ~1 : 0.4)
ZEUS_ALMOND = dict(x=0.39, a=0.2, hu=0.075, hl=0.045, brow=0.16, hollow=0.10, cheek=0.075, ball_depth=0.1)
RH_D = (-0.035, 0.073, -0.163)   # right-hand offset from the round-2 pose (hand now rests on the lap)


def build_zeus(M, col):
    ivory, gold, drape = M['ivory'], M['gold'], M['himation']
    # ---- body (skin-modifier skeleton, human units scaled by K) ----
    J = [
        ('pelvis', (0.0, 0, 0.13), (0.13, 0.165)), ('waist', (0.015, 0, 0.30), (0.12, 0.14)),
        ('chest', (0.005, 0, 0.48), (0.138, 0.182)), ('neckb', (-0.005, 0, 0.635), (0.07, 0.085)),
        ('neck', (-0.002, 0, 0.70), 0.056), ('head', (0.012, 0, 0.80), (0.066, 0.058)), ('crown', (-0.013, 0, 0.845), 0.05),
        ('chin', (0.04, 0, 0.74), 0.03),
        ('shL', (-0.01, 0.185, 0.615), 0.062), ('elL', (0.02, 0.37, 0.47), 0.044), ('haL', (0.10, 0.42, 0.58), 0.036),
        ('shR', (-0.01, -0.185, 0.615), 0.062), ('elR', (0.06, -0.26, 0.35), 0.044), ('haR', (0.285, -0.212, 0.222), 0.034),
        ('hipL', (0.03, 0.10, 0.10), 0.1), ('knL', (0.45, 0.125, 0.07), 0.068), ('anL', (0.47, 0.13, -0.398), 0.034),
        ('hipR', (0.03, -0.10, 0.10), 0.1), ('knR', (0.47, -0.125, 0.07), 0.068), ('anR', (0.53, -0.13, -0.398), 0.034),
    ]
    names = [j[0] for j in J]
    pos = {j[0]: U(*j[1]) for j in J}
    E = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'neckb'), ('neckb', 'neck'), ('neck', 'head'), ('head', 'crown'),
         ('head', 'chin'), ('neckb', 'shL'), ('shL', 'elL'), ('elL', 'haL'), ('neckb', 'shR'), ('shR', 'elR'), ('elR', 'haR'),
         ('pelvis', 'hipL'), ('hipL', 'knL'), ('knL', 'anL'), ('pelvis', 'hipR'), ('hipR', 'knR'),
         ('knR', 'anR')]      # feet are built separately below (lofted wedge + toes, own fine remesh)
    radii = [tuple(r * K for r in j[2]) if isinstance(j[2], tuple) else j[2] * K for j in J]
    body = W.skeleton_statue('Zeus_body', [tuple(pos[n]) for n in names], [(names.index(a), names.index(b)) for a, b in E],
                             radii, ivory, subdiv=2, collection=col)
    # musculature masses (ivory), fused to the skin body by a voxel remesh + smoothing (as in film 06)
    mu = Acc()
    for sd in (-1, 1):
        # pectorals: broad, thin plates following the deep ribcage, lower edge rising toward the armpit
        mu.ell(U(0.11, sd * 0.084, 0.55), (0.0145 * K, 0.09 * K, 0.046 * K),
               Matrix.Rotation(sd * 0.3, 4, 'Z') @ Matrix.Rotation(sd * 0.24, 4, 'X'), sub=3)
        mu.ell(U(0.112, sd * 0.09, 0.51), (0.008 * K, 0.08 * K, 0.011 * K),
               Matrix.Rotation(sd * 0.3, 4, 'Z') @ Matrix.Rotation(sd * 0.24, 4, 'X'), sub=2)       # crisp lower shelf
        mu.ell(U(-0.005, sd * 0.195, 0.6), (0.055 * K, 0.05 * K, 0.065 * K), sub=3)                       # deltoids
        mu.ell(U(-0.035, sd * 0.09, 0.655), (0.05 * K, 0.09 * K, 0.04 * K), Matrix.Rotation(sd * 0.45, 4, 'X'), sub=3)  # trapezius
        mu.ell(U(-0.04, sd * 0.14, 0.47), (0.06 * K, 0.04 * K, 0.09 * K), sub=2)                           # lats
        for z in (0.44, 0.39, 0.34):
            mu.ell(U(0.112, sd * 0.03, z), (0.013 * K, 0.027 * K, 0.021 * K), sub=2)                      # rectus abdominis
        mu.ell(U(0.07, sd * 0.1, 0.36), (0.03 * K, 0.036 * K, 0.06 * K), sub=2)        # obliques
        mu.tube([U(0.06, sd * 0.02, 0.628), U(0.045, sd * 0.1, 0.632), U(0.015, sd * 0.175, 0.64)], [0.012 * K] * 3, 8)  # clavicles
        mu.tube([UH(-0.02, sd * 0.05, 0.75), UH(0.02, sd * 0.035, 0.69), U(0.06, sd * 0.016, 0.632)], [0.016 * K, 0.017 * K, 0.014 * K], 8)  # sternomastoid
    mu.ell(U(0.095, 0, 0.3), (0.035 * K, 0.08 * K, 0.045 * K), sub=3)
    mu.ell(U(0.065, 0, 0.49), (0.06 * K, 0.15 * K, 0.1 * K), sub=3)   # flat, deep ribcage front: no cleavage under the pectorals
    # arms: biceps/triceps, elbow, forearm extensor/flexor masses oriented along the bones
    def along(p0, p1, t, rl, rw, rh, off=(0, 0, 0), sub=2):
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0)
        q = d.normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
        mu.ell(U(*(p0 + d * t + Vector(off))), (rl * K, rw * K, rh * K), q, sub=sub)
    for sh_, el_, ha_, sd in (((-0.01, -0.185, 0.615), (0.06, -0.26, 0.35), (0.285, -0.212, 0.222), -1),
                              ((-0.01, 0.185, 0.615), (0.02, 0.37, 0.47), (0.10, 0.42, 0.58), 1)):
        along(sh_, el_, 0.42, 0.08, 0.036, 0.038, off=(0.018, 0, 0))            # biceps
        along(sh_, el_, 0.4, 0.09, 0.034, 0.036, off=(-0.02, sd * 0.008, 0))  # triceps
        mu.ell(U(el_[0] - 0.03, el_[1] + sd * 0.005, el_[2] - 0.005), (0.022 * K, 0.022 * K, 0.022 * K), sub=2)   # olecranon
        along(el_, ha_, 0.28, 0.1, 0.04, 0.036, off=(0, sd * 0.012, 0.01))    # extensor mass
        along(el_, ha_, 0.32, 0.1, 0.034, 0.032, off=(0, -sd * 0.008, -0.01)) # flexor mass
        along(el_, ha_, 0.82, 0.04, 0.026, 0.02)                              # wrist
    mu_o = mu.obj('Zeus_muscle', ivory, smooth=True, coll=col)
    torso = W.join([body, mu_o], 'Zeus_body')
    remesh_smooth(torso, 0.025, 7, 0.5)
    relink(torso, col)
    # hands (kept crisp, not remeshed): right palm up with separated curled fingers; left fist on the sceptre
    hd = Acc()
    def RH(x, y, z):   # right hand, lowered to rest on the lap by the knee under the Nike
        return U(x + RH_D[0], y + RH_D[1], z + RH_D[2])
    hd.ell(RH(0.345, -0.288, 0.398), (0.045 * K, 0.038 * K, 0.016 * K), sub=3)
    for f in range(4):
        y = -0.308 + f * 0.0135
        L_ = (0.034, 0.04, 0.038, 0.03)[f]
        pts = [RH(0.382, y, 0.402), RH(0.382 + L_ * 0.6, y, 0.404), RH(0.382 + L_, y, 0.414), RH(0.382 + L_ * 1.12, y, 0.426)]
        hd.tube(pts, [0.006 * K, 0.0056 * K, 0.005 * K, 0.0036 * K], 8)
        hd.ell(pts[-1], (0.0036 * K, 0.0036 * K, 0.0036 * K), sub=1)
    hd.tube([RH(0.33, -0.262, 0.4), RH(0.355, -0.252, 0.408), RH(0.375, -0.25, 0.418)], [0.009 * K, 0.0075 * K, 0.006 * K], 8)
    hd.ell(U(0.085, 0.428, 0.578), (0.028 * K, 0.022 * K, 0.04 * K), sub=3)
    for f in range(4):
        z = 0.553 + f * 0.0145
        pts = []
        for k in range(6):
            th = math.radians(-150 + 50 * k)
            pts.append(U(0.10 + 0.016 * math.cos(th), 0.42 + 0.016 * math.sin(th), z))
        hd.tube(pts, [0.0066 * K] * 6, 8)
    hd.tube([U(0.088, 0.405, 0.6), U(0.108, 0.403, 0.607), U(0.118, 0.415, 0.6)], [0.008 * K, 0.007 * K, 0.006 * K], 8)
    ho = hd.obj('Zeus_hands', ivory, smooth=True, coll=col)
    ho.modifiers.new('sub', 'SUBSURF').levels = 1

    # ---- the head: Elean-coin type (Hadrianic coins of Elis) ----
    HF = HeadFrame(UH(0.02, 0, 0.80), 0.064 * K, 0.085 * K, 0.097 * K, female=False, nose=0.25, eye_z=0.045, eye_s=1.2,
                   almond=ZEUS_ALMOND)
    HF.head_mesh('Zeus_head', M['ivory_face'], col)   # r5b: less SSS on the face so its planes model
    HF.eyes_almond('Zeus', M['eye_white'], M['eye'], M['eye_pupil'], M['ivory_face'], col, gaze_down=0.12)
    hair = HF.hair('Zeus_hair', M['gold_hair'], col, long_locks=True, voxel=0.014)
    HF.beard('Zeus_beard', M['gold_hair'], col, voxel=0.013)
    # r6 (history): a GOLD olive wreath whose leaves read: 14 pairs a side of larger polished-gold lanceolate
    # leaves, set at ~30 deg to the band and tilted out of the hair, so they break the silhouette at the temples
    HF.wreath('Zeus_wreath', M['gold_leaf'], gold, col, n_side=14, leaf_len=0.5, leaf_w=0.14, lift=1.2, out=0.42,
              spread=(0.52, -0.52), band_r=0.04)
    # ---- gold sandals (Paus. 5.11.1: "golden are the sandals of the god") and separated toes ----
    # r6 (structure): a thin sandal, 0.010 U (7.4 cm) on the footstool top (was a 0.016 U plinth)
    SOLE_T = 0.010
    SOLE_TOP = (SZ + 1.90 + SOLE_T * K - P0.z) / K   # U-z of the sole top
    sa = Acc(); sl = Acc(); toes = Acc(); nails = Acc(); toe_o = Acc()
    for sd, ax, tx in ((1, 0.47, 0.60), (-1, 0.53, 0.66)):
        y0 = sd * 0.135
        # r6 (structure r5): the sole is the foot's outline: a rounded heel under the heel mass, widening to
        # the forefoot (toe span + 0.006 U), and a rounded toe end that follows the toe tips (+0.008 U), so no
        # toe overhangs it (the r5 ellipse narrowed under the toes and they splayed past it)
        tl_ = tx - 0.012
        tips_ = [0.022, 0.027, 0.018, 0.009, -0.001]
        ycs_ = [-0.0405, -0.0125, 0.0114, 0.0332, 0.0531]
        hcx, HR = ax - 0.024, 0.037
        outl = [(hcx + HR * math.cos(math.radians(a_)), HR * math.sin(math.radians(a_))) for a_ in range(90, 271, 15)]
        outl += [(ax + 0.04, -0.05), (tl_ - 0.02, -0.057), (tl_ + tips_[0] * 0.55, -0.058)]
        outl += [(tl_ + tips_[k] + 0.008, ycs_[k]) for k in range(5)]
        outl += [(tl_ + 0.002, 0.064), (tl_ - 0.02, 0.0645), (ax + 0.04, 0.052)]
        for _ in range(2):                                        # Chaikin rounding
            nw = []
            for k in range(len(outl)):
                p_, q_ = outl[k], outl[(k + 1) % len(outl)]
                nw += [(0.75 * p_[0] + 0.25 * q_[0], 0.75 * p_[1] + 0.25 * q_[1]),
                       (0.25 * p_[0] + 0.75 * q_[0], 0.25 * p_[1] + 0.75 * q_[1])]
            outl = nw
        bot = [sl.bm.verts.new(U(x, y0 + sd * yl, SOLE_TOP - SOLE_T)) for x, yl in outl]
        top = [sl.bm.verts.new(U(x, y0 + sd * yl, SOLE_TOP)) for x, yl in outl]
        n_ = len(bot)
        for k in range(n_):
            sl.bm.faces.new((bot[k], bot[(k + 1) % n_], top[(k + 1) % n_], top[k]))
        sl.bm.faces.new(list(reversed(bot))); sl.bm.faces.new(top)
        # straps: over the instep, toe thong, ankle ring, heel strap; a palmette boss on the instep
        xi = ax + 0.06
        arc = [U(xi, y0 - 0.04, SOLE_TOP), U(xi, y0 - 0.034, SOLE_TOP + 0.03), U(xi - 0.004, y0, SOLE_TOP + 0.052),
               U(xi, y0 + 0.034, SOLE_TOP + 0.03), U(xi, y0 + 0.04, SOLE_TOP)]
        sa.tube(arc, [0.0055 * K] * 5, 8)
        bt = tx + 0.024
        sa.tube([U(bt, y0 - sd * 0.016, SOLE_TOP + 0.002), U(bt - 0.03, y0 - sd * 0.008, SOLE_TOP + 0.03),
                 U(xi - 0.004, y0, SOLE_TOP + 0.052)], [0.004 * K] * 3, 8)
        ring = [U(ax - 0.006 + 0.046 * math.cos(2 * math.pi * k / 16), y0 + 0.046 * math.sin(2 * math.pi * k / 16), SOLE_TOP + 0.075)
                for k in range(17)]
        sa.tube(ring, [0.0055 * K] * 17, 8)
        sa.tube([U(ax - 0.052, y0, SOLE_TOP + 0.075), U(ax - 0.06, y0, SOLE_TOP + 0.03), U(ax - 0.05, y0, SOLE_TOP)], [0.005 * K] * 3, 8)
        sa.ell(U(xi + 0.004, y0, SOLE_TOP + 0.056), (0.01 * K, 0.012 * K, 0.004 * K), sub=2)
        # r5 foot (structure r4 [major]): the shin tapers to a slim ankle with malleoli; the dorsum is lofted
        # from the ankle to the toe line (half-height 0.045 -> 0.008 U, half-width 0.034 -> 0.052 U) and ENDS at
        # the toe line (section length shrinks 0.05 -> 0.016 U), so it no longer buries the toes. The toes are a
        # separate, un-remeshed object: five fanned tubes (big toe r 0.0135 U, then 0.0105 -> 0.0075 U, splayed
        # 4 deg apart, 0.004 U gaps, second toe longest as in the Greek canon), standing 0.006-0.01 U proud of
        # the dorsum front, with rounded tips and nail plates, so a toe line breaks the silhouette from the front.
        toes.tube([U(ax - 0.002, y0, -0.30), U(ax, y0, -0.36), U(ax + 0.002, y0, SOLE_TOP + 0.075)],
                  [0.042 * K, 0.034 * K, 0.031 * K], 12)                                       # lower shin -> ankle
        for sm_ in (-1, 1):
            toes.ell(U(ax - 0.004, y0 + sm_ * 0.029, SOLE_TOP + 0.07), (0.012 * K, 0.008 * K, 0.012 * K), sub=2)  # malleoli
        toes.ell(U(ax - 0.024, y0, SOLE_TOP + 0.03), (0.03 * K, 0.028 * K, 0.03 * K), sub=3)  # heel
        tl = tx - 0.012                                                                           # toe line
        for k in range(25):                                    # dense sections: no terracing on the dorsum
            t = k / 24
            hz = 0.045 + (0.008 - 0.045) * t ** 0.9
            hw = 0.034 + (0.052 - 0.034) * t
            rx = 0.05 + (0.016 - 0.05) * t
            toes.ell(U(ax + (tl - rx - ax) * t, y0 - sd * 0.006 * t, SOLE_TOP + hz * 0.98), (rx * K, hw * K, hz * K), sub=3)
        # instep tendon ridge from the ankle to the big toe, so the dorsum is not a plain dome
        toes.tube([U(ax + 0.02, y0 - sd * 0.008, SOLE_TOP + 0.066), U((ax + tl) / 2, y0 - sd * 0.022, SOLE_TOP + 0.034),
                   U(tl - 0.012, y0 - sd * 0.034, SOLE_TOP + 0.017)], [0.009 * K, 0.007 * K, 0.006 * K], 8)
        toe_r = [0.0135, 0.0105, 0.0094, 0.0084, 0.0075]
        toe_tip = [0.022, 0.027, 0.018, 0.009, -0.001]           # tip beyond the toe line (second toe longest)
        gap = 0.004
        yc = y0 - sd * 0.054
        for k in range(5):
            r = toe_r[k]
            yc += sd * r
            ang = math.radians(1.0 * (k - 2)) * sd               # r6: aimed forward, 4 deg of fan in all
            L = 0.03 + toe_tip[k]                                 # from the root inside the dorsum to the tip
            d = Vector((math.cos(ang), math.sin(ang), 0.0))
            root = Vector((tl - 0.03, y0 + (yc - y0) * 0.97, SOLE_TOP + r * 1.0))   # r6: lower, ~0.005 U proud
            tip = Vector((root.x + d.x * L, yc + d.y * L * 0.3, SOLE_TOP + r * 0.95))
            # r5b: each toe tapers from a broad, flat-topped root to a narrow rounded tip; the big toe has a
            # clear interphalangeal joint (knuckle bulge, then a waist); the outer toes curl slightly under
            # (knuckle up, tip down and pulled back)
            curl = max(0, k - 2) * 0.22
            tip = tip - d * (r * 0.5 * curl)
            tip.z = SOLE_TOP + r * (0.62 - 0.12 * curl)
            q_ = Matrix.Rotation(ang, 4, 'Z')
            prof_ = ((0.0, 1.0, 1.25), (0.25, 0.97, 1.22), (0.45, 0.93, 1.2 + 0.25 * curl), (0.62, 0.84, 1.08 + 0.2 * curl),
                     (0.78, 0.74, 0.95), (0.9, 0.64, 0.8))
            for t_, rr, hz_ in prof_:
                pp = root.lerp(tip, t_); pp.z = SOLE_TOP + r * hz_ * (0.72 if t_ > 0.3 else 0.85)
                if t_ > 0.7:
                    pp.z = SOLE_TOP + r * (hz_ * 0.75 - 0.1 * curl)
                toe_o.ell(U(*pp), (r * 0.62 * K, r * rr * K, r * rr * 0.6 * K), q_, sub=3)   # flat-topped phalanx
            if k == 0:                       # big toe: joint bulge and the waist beyond it
                pj = root.lerp(tip, 0.5); pj.z = SOLE_TOP + r * 1.02
                toe_o.ell(U(*pj), (r * 0.32 * K, r * 1.06 * K, r * 0.68 * K), q_, sub=3)
            toe_o.ell(U(*(tip - d * r * 0.3)), (r * 0.55 * K, r * 0.6 * K, r * 0.45 * K), q_, sub=3)   # narrow tip
            nails.ell(U(tip.x - r * 0.55, tip.y, tip.z + r * 0.38), (r * 0.36 * K, r * 0.42 * K, 0.0011 * K),
                      q_ @ Matrix.Rotation(-0.2, 4, 'Y'), sub=2)
            yc += sd * (r + gap)
    sa.obj('Zeus_sandal_straps', gold, smooth=True, coll=col)
    sl.obj('Zeus_sandal_soles', gold, coll=col)
    feet_o = toes.obj('Zeus_feet', ivory, smooth=True, coll=col)
    remesh_smooth(feet_o, 0.012, 2, 0.5)       # 1.2 cm voxels (dorsum, heel, ankle only)
    to_ = toe_o.obj('Zeus_toes', ivory, smooth=True, coll=col)
    sst = to_.modifiers.new('sub', 'SUBSURF'); sst.levels = 1; sst.render_levels = 1
    nails.obj('Zeus_toenails', M['ivory_nail'], smooth=True, coll=col)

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
                    fr_ = (q.x - p[0]) / max(1e-6, rr)                  # r6: hem dips 0.02 U over the instep
                    q.z -= 0.02 * max(0.0, fr_) ** 2
                ring.append(U(*q))
            rings.append(ring)
        o = loft(name, rings, drape, closed=True, solid=0.06, coll=col)
        ss_ = o.modifiers.new('sub', 'SUBSURF'); ss_.levels = 1; ss_.render_levels = 1
        return o
    for sd, sx, ph0 in ((1, 0.475, 0.0), (-1, 0.53, 1.3)):
        # r6 (structure r5): from the calf down the cover follows the shin (radius -> shin + ~0.02 U, folds
        # shallower, no bell) and falls to just over the ankle strap, so no bare ivory 'peg' shows under it
        pts = [(0.0, sd * 0.1, 0.115), (0.2, sd * 0.112, 0.112), (0.38, sd * 0.12, 0.1), (0.46, sd * 0.124, 0.06),
               (sx, sd * 0.126, -0.03), (sx, sd * 0.128, -0.14), (sx, sd * 0.13, -0.25), (sx + 0.006, sd * 0.13, -0.33),
               (sx + 0.01, sd * 0.13, -0.392)]
        radii = [0.12, 0.112, 0.1, 0.094, 0.078, 0.074, 0.07, 0.062, 0.058]
        amps = [0.03, 0.05, 0.06, 0.07, 0.1, 0.12, 0.12, 0.1, 0.09]
        leg_cover('Zeus_himation_leg%d' % sd, pts, radii, amps, nf=7 if sd > 0 else 8, ph0=ph0)
    # lap sheet bridging the thighs (diagonal tension folds toward the left knee)
    rings = []
    for i in range(13):
        t = i / 12
        xs = 0.04 + 0.45 * t
        zt = 0.31 - 0.1 * t - 0.03 * t * t
        ring = []
        for k in range(41):
            y = -0.21 + 0.42 * k / 40
            knee = math.exp(-((abs(y) - 0.125) / 0.055) ** 2)           # cloth stretched over the knees
            sag = min(0.04, 0.028 + 0.012 * t * t) * math.exp(-(y / 0.075) ** 2)   # hammock, r5: <= 0.04 U
            z = zt - sag + 0.012 * knee * t - 2.2 * max(0.0, abs(y) - 0.12) ** 2
            # catenary folds slung from knee to knee (U-shaped ridges), strongest toward the front
            u_ = max(0.0, 1 - (y / 0.13) ** 2)
            z += 0.008 * (0.3 + 0.7 * t) * math.sin((xs + 0.07 * u_) * 2 * math.pi / 0.055) * u_
            z += 0.004 * math.sin(y * 55 + t * 9) * (1 - u_)
            # front edge follows the knee spheres and recedes between them
            x = xs + (0.035 * knee - 0.03 * math.exp(-(y / 0.07) ** 2)) * t ** 3 + 0.006 * math.sin(y * 40)
            ring.append(U(x, y, z))
        rings.append(ring)
    # r4: no frilled brim. The front edge turns down over the knees (never more than knee + 0.01 U proud) in
    # 6 shallow vertical folds springing from the knee crowns, which flare only in the bottom 15 %, and ends
    # in a rolled hem.
    last = rings[-1]
    hem = []
    for j, dz in enumerate((0.025, 0.05, 0.075, 0.095)):
        tj = (j + 1) / 4
        ring = []
        for k, p_ in enumerate(last):
            y = -0.21 + 0.42 * k / 40
            q = (p_ - P0) / K
            knee = math.exp(-((abs(y) - 0.125) / 0.055) ** 2)
            fold = math.sin((y + 0.21) / 0.42 * 6 * math.pi) * (0.02 + 0.03 * max(0.0, (tj - 0.85) / 0.15))
            x = min(q.x + 0.004 * tj, 0.47 + 0.068 + 0.01) + fold * 0.5 * (0.4 + 0.6 * knee)
            ring.append(U(x, q.y, q.z - dz * (0.55 + 0.45 * knee)))
        rings.append(ring)
    for p_ in rings[-1]:
        hem.append(p_)
    lo_ = loft('Zeus_himation_lapsheet', rings, drape, solid=0.06, coll=col)
    hm = Acc(); hm.tube(hem[1:-1], [0.0125 * K] * (len(hem) - 2), 8)
    hm.obj('Zeus_himation_hem', drape, smooth=True, coll=col)
    lo_.modifiers.new('sub', 'SUBSURF').levels = 1
    # curtain hanging between the knees down to the footstool in deep vertical folds. r5 (structure r4
    # [major]): it now starts UNDER the lap hem (z 0.12 U, tucked 0.07 U back) so no black cavity opens
    # between the knees from below; folds 0.02 -> 0.055 U deep with alternating ridge widths (warped phase),
    # and a V of tension folds running from each knee down toward the shins.
    rings = []
    for i in range(13):
        t = i / 12
        z = 0.12 - 0.51 * t
        ring = []
        for k in range(49):
            u = -1 + 2 * k / 48
            y = 0.118 * u
            top_drop = 0.015 * (1 - u * u) * (1 - t)
            ph = u * 4.5 * math.pi + 0.4 + 0.7 * math.sin(u * 2.25 * math.pi)
            fold = (0.02 + 0.035 * t) * math.sin(ph)
            vfold = 0.022 * math.exp(-((abs(u) - (0.85 - 1.1 * t)) / 0.13) ** 2) * max(0.0, 1 - t / 0.65)
            xb = 0.53 - 0.075 * max(0.0, 1 - t / 0.22)
            x = xb - 0.03 * u + fold - 0.01 * (1 - u * u) + vfold
            x -= 0.04 * (1 - u * u) * min(1.0, t / 0.5)        # r6: recessed between the shins, not a flat screen
            zz = z - top_drop + (0.012 * math.sin(u * 7) if i == 12 else 0)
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
    widths = [0.23, 0.2, 0.19, 0.19, 0.2, 0.22, 0.23, 0.25, 0.28, 0.3, 0.32]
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
            bulge = 0.05 * math.sqrt(max(0.0, 1 - u * u)) + fold - 0.03 * u * u * u * u
            ring.append(p + Lt * (widths[i] * K / 2) * u + out * (K * bulge))
        rings.append(ring)
    mo = loft('Zeus_himation_shoulder', rings, drape, solid=0.1, coll=col)
    ss = mo.modifiers.new('sub', 'SUBSURF'); ss.levels = 1; ss.render_levels = 1
    # the mantle wraps diagonally from behind the left shoulder across the lower torso to the right hip
    # (coin / reconstruction type): the right pectoral and right arm stay bare, the belly and left side
    # are under the gold, the upper edge is a thick rolled fold
    def wrap_top(ph):
        t = min(1.0, max(0.0, (ph + 75.0) / 120.0))
        return 0.315 + 0.3 * t ** 1.15
    def wrap_pt(ph, z, off=0.0):
        r = math.radians(ph)
        ry = 0.198 + 0.05 * max(0.0, (z - 0.5) / 0.1)
        rx = 0.158 + 0.01 * max(0.0, (0.45 - z) / 0.15)
        return Vector((0.01 + (rx + off) * math.cos(r), (ry + off) * math.sin(r), z))
    rings = []
    phs = [-78 + 186 * k / 40 for k in range(41)]
    for i in range(9):
        t = i / 8
        ring = []
        for ph in phs:
            zt = wrap_top(ph)
            z = 0.27 + (zt - 0.27) * t
            fold = 0.008 * math.sin(math.radians(ph) * 7 + z * 30) * (0.4 + 0.6 * (1 - t))
            ring.append(U(*wrap_pt(ph, z, 0.012 + fold)))
        rings.append(ring)
    wr = loft('Zeus_himation_wrap', rings, drape, solid=0.05, coll=col)
    wr.modifiers.new('sub', 'SUBSURF').levels = 1
    edge = [U(*wrap_pt(ph, wrap_top(ph) + 0.004, 0.028)) for ph in phs[::2]]
    a = Acc(); a.tube(edge, [(0.025 + 0.005 * math.sin(k * 1.7)) * K for k in range(len(edge))], 10)
    a.obj('Zeus_himation_wraproll', drape, smooth=True, coll=col)
    # the mantle continues over the left shoulder and wraps the upper arm (only the forearm and the
    # sceptre hand stay bare), with a loose fold hanging under the arm
    leg_cover('Zeus_himation_sleeve',
              [(-0.04, 0.14, 0.645), (-0.015, 0.195, 0.632), (0.0, 0.25, 0.598), (0.008, 0.3, 0.556), (0.014, 0.338, 0.52)],
              [0.072, 0.068, 0.061, 0.056, 0.059], [0.04, 0.06, 0.08, 0.1, 0.12], nf=6, ph0=0.7)
    rings = []
    for i in range(7):
        t = i / 6
        ring = []
        for k in range(15):
            u = k / 14
            y = 0.2 + 0.14 * u
            ztop = 0.6 - 0.27 * (y - 0.2) / 0.34 * 0.9 - 0.04
            x = -0.02 + 0.03 * u + 0.012 * math.sin(u * 5 * math.pi + i * 0.5) * (0.3 + t)
            z = ztop - (0.05 + 0.13 * t) * (1 - 0.35 * u) - 0.015 * math.sin(u * math.pi) * t
            ring.append(U(x, y + 0.035 * t * (1 - u), z))
        rings.append(ring)
    hf = loft('Zeus_himation_armfold', rings, drape, solid=0.05, coll=col)
    hf.modifiers.new('sub', 'SUBSURF').levels = 1
    # ---- Nike on the right palm (hand resting on the lap), turned out toward the worshipper, raising her wreath ----
    build_nike(M, col, U(0.345 + RH_D[0], -0.288 + RH_D[1], 0.414 + RH_D[2]), math.radians(15), scale_h=2.4)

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


def add_field_blocks(m, scale=0.0055, amount=0.6):
    """August Elis: tint the ground by rectangular field blocks (a Chebyshev Voronoi on world XY, rotated 18
    deg) mixed over the existing base colour. Each block kind has its own texture: harvested stubble in
    0.6 m stripes (#B9A46A / #9C8752), ploughed earth (#7A5E44) with darker furrows, vineyards as rows of
    green goblet vines (0.9 m, 1.8 m grid, jittered) on dry soil, and pale fallow/threshing floors. On slopes from ~4 deg (full by ~10 deg) a
    patchy maquis / oak-scrub mask (#5A5A36, 40 %) covers the ground."""
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = next(nd for nd in n if nd.type == 'BSDF_PRINCIPLED')
    bc = p.inputs['Base Color']
    if not bc.links:
        return
    src = bc.links[0].from_socket
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(18))
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    vo = n.new('ShaderNodeTexVoronoi'); vo.distance = 'CHEBYCHEV'; vo.inputs['Scale'].default_value = scale
    L.new(mp.outputs['Vector'], vo.inputs['Vector'])
    sepc = n.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], sepc.inputs[0])
    fid = sepc.outputs[0]
    sxyz = n.new('ShaderNodeSeparateXYZ'); L.new(mp.outputs['Vector'], sxyz.inputs[0])

    def math_(op, a, b=None):
        nd = n.new('ShaderNodeMath'); nd.operation = op
        for i_, v_ in enumerate((a, b)):
            if v_ is None:
                continue
            if isinstance(v_, (int, float)):
                nd.inputs[i_].default_value = v_
            else:
                L.new(v_, nd.inputs[i_])
        return nd.outputs[0]

    def mix_(fac, a, b):
        nd = n.new('ShaderNodeMix'); nd.data_type = 'RGBA'
        if isinstance(fac, (int, float)):
            nd.inputs['Factor'].default_value = fac
        else:
            L.new(fac, nd.inputs['Factor'])
        for key, v_ in (('A', a), ('B', b)):
            if isinstance(v_, str):
                nd.inputs[key].default_value = W.hexc(v_)
            else:
                L.new(v_, nd.inputs[key])
        return nd.outputs['Result']
    # 0.6 m stripes across each block (stubble rows / plough furrows)
    stripe = math_('GREATER_THAN', math_('SINE', math_('MULTIPLY', sxyz.outputs['X'], 2 * math.pi / 0.6)), 0.0)
    # r5 (nature r4 [major]): vineyards as low green goblet bushes, not a pegboard of dots: 0.7-1.2 m blobs
    # (#5A6434) on a 1.8 m grid, jittered +-0.45 m per stock, ragged edges, ~8 % of the stocks missing, on
    # brown soil (#9A8659) so the field reads as a mottled green-brown block, not dark rivets on sand
    cx_ = math_('FLOOR', math_('MULTIPLY', sxyz.outputs['X'], 1 / 1.8))
    cy_ = math_('FLOOR', math_('MULTIPLY', sxyz.outputs['Y'], 1 / 1.8))
    cc = n.new('ShaderNodeCombineXYZ'); L.new(cx_, cc.inputs[0]); L.new(cy_, cc.inputs[1])
    wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(cc.outputs[0], wn.inputs['Vector'])
    wsep = n.new('ShaderNodeSeparateColor'); L.new(wn.outputs['Color'], wsep.inputs[0])
    gx = math_('SUBTRACT', math_('FRACT', math_('MULTIPLY', sxyz.outputs['X'], 1 / 1.8)), math_('ADD', math_('MULTIPLY', wsep.outputs[0], 0.5), 0.25))
    gy = math_('SUBTRACT', math_('FRACT', math_('MULTIPLY', sxyz.outputs['Y'], 1 / 1.8)), math_('ADD', math_('MULTIPLY', wsep.outputs[1], 0.5), 0.25))
    vn = n.new('ShaderNodeTexNoise'); vn.inputs['Scale'].default_value = 2.2; vn.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], vn.inputs['Vector'])
    rag = math_('MULTIPLY', math_('SUBTRACT', vn.outputs['Fac'], 0.5), 0.07)
    rsz = math_('ADD', math_('MULTIPLY', wsep.outputs[2], 0.07), 0.04)          # stock size 0.7-1.2 m
    d2 = math_('ADD', math_('ADD', math_('MULTIPLY', gx, gx), math_('MULTIPLY', gy, gy)), rag)
    dot = math_('MULTIPLY', math_('LESS_THAN', d2, rsz), math_('GREATER_THAN', wsep.outputs[2], 0.08))
    dot_dark = math_('MULTIPLY', dot, math_('LESS_THAN', d2, math_('MULTIPLY', rsz, 0.35)))
    stub = mix_(stripe, '#B9A46A', '#9C8752')
    plough = mix_(stripe, '#7A5E44', '#684E38')
    # r6 (nature r5): no more vine dots in the ground shader. The near vineyards are real vine rows
    # (W.vine_rows in build_vegetation); far 'vineyard' blocks read as tilled rows: 2.2 m stripes of
    # #8E7A52 between #9A8659 with a faint green flecking of the stocks
    vstripe = math_('GREATER_THAN', math_('SINE', math_('MULTIPLY', sxyz.outputs['Y'], 2 * math.pi / 2.2)), 0.35)
    vine = mix_(math_('MULTIPLY', dot, 0.35), mix_(vstripe, '#9A8659', '#8E7A52'), '#5A6434')
    col_ = mix_(math_('LESS_THAN', fid, 0.75), '#B3A272', vine)      # fallow: straw, not sand
    col_ = mix_(math_('LESS_THAN', fid, 0.55), col_, plough)
    col_ = mix_(math_('LESS_THAN', fid, 0.35), col_, stub)
    out = mix_(amount, src, col_)
    # maquis / oak scrub fading in from ~4 deg slope, full by ~10 deg, patchy (the Elis hills are gentle)
    geo = n.new('ShaderNodeNewGeometry')
    nz = n.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], nz.inputs[0])
    slope = math_('MULTIPLY', math_('SUBTRACT', 0.998, nz.outputs['Z']), 1.0 / 0.012)
    slope = math_('MINIMUM', math_('MAXIMUM', slope, 0.0), 1.0)
    nn = n.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 0.05; nn.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nn.inputs['Vector'])
    patch = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', nn.outputs['Fac'], 0.42), 6.0), 0.0), 1.0)
    # ... and on all high ground (terrain above ~12 m: the Elis hills), whatever the slope
    oz = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], oz.inputs[0])
    high = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', oz.outputs['Z'], 12.0), 1.0 / 18.0), 0.0), 1.0)
    scrub = math_('MULTIPLY', math_('MULTIPLY', math_('MAXIMUM', slope, high), patch), 0.4)
    out = mix_(scrub, out, '#5A5A36')
    # r6 (nature r5): the Elis hills beyond ~600 m: August straw (#B9A46A) with darker maquis patches (#6A6A3E,
    # ~25 % cover) instead of sand
    rr_ = math_('SQRT', math_('ADD', math_('MULTIPLY', oz.outputs['X'], oz.outputs['X']),
                               math_('MULTIPLY', oz.outputs['Y'], oz.outputs['Y'])))
    far_ = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', rr_, 600.0), 1.0 / 250.0), 0.0), 1.0)
    mq = n.new('ShaderNodeTexNoise'); mq.inputs['Scale'].default_value = 0.012; mq.inputs['Detail'].default_value = 6
    mq.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], mq.inputs['Vector'])
    mqm = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', mq.outputs['Fac'], 0.56), 12.0), 0.0), 1.0)
    straw = mix_(mqm, mix_(0.25, '#B9A46A', src), '#6A6A3E')
    out = mix_(math_('MULTIPLY', far_, 0.85), out, straw)
    L.new(out, bc)


# r6: vineyard blocks (centre x, y, length along the rows, width, row direction deg) in the shot-1 foreground
VINE_BLOCKS = [(8, -150, 64, 36, 18), (62, -168, 40, 30, 22), (138, -72, 46, 52, 104), (176, -118, 40, 34, 14),
               (-40, -132, 44, 30, 8)]


def build_vegetation(M):
    col = W.coll('Vegetation')
    bark = M['bark']
    plane_l = W.mat_leaf('PlaneLeaf', '#556B2C', var_color='#6F8236')
    olive_l = W.mat_leaf('OliveLeaf', '#7C8463', var_color='#9AA07E', under_color='#B9BCA4')
    poplar_l = W.mat_leaf('WhitePoplarLeaf', '#6E7A52', var_color='#84906A', translucency=0.45, under_color='#D8DCD0')
    pine_l = W.mat_leaf('PineNeedle', '#56692E', var_color='#6E7E3C')
    cyp_l = W.mat_leaf('CypLeaf', '#2F3D22', var_color='#3E4C2A')
    olean_l = W.mat_leaf('OleanderLeaf', '#4E6A30', var_color='#C7708A')
    planes = [W.make_tree('Plane%d' % i, height=random.uniform(16, 20), crown_r=7.5, kind='broadleaf', seed=60 + i, mats=(M['plane_bark'], plane_l), trunk_r=0.55, clumps=18,
                           crown='lobed', leaf_shape='lobed') for i in range(3)]
    olives = [W.make_tree('WildOlive%d' % i, height=random.uniform(5.5, 7), crown_r=3.6, kind='olive', seed=70 + i, mats=(bark, olive_l), trunk_r=0.3) for i in range(3)]
    poplars = [W.make_tree('WhitePoplar%d' % i, height=random.uniform(15, 19), crown_r=5.5, kind='white_poplar', seed=80 + i, mats=(M['poplar_bark'], poplar_l), trunk_r=0.45) for i in range(2)]
    pines = [W.make_tree('AleppoPine%d' % i, height=random.uniform(10, 14), crown_r=4.5, kind='pine', seed=90 + i, mats=(bark, pine_l), trunk_r=0.35) for i in range(3)]
    cyps = [W.make_tree('Cypress%d' % i, height=random.uniform(11, 14), crown_r=1.6, kind='cypress', seed=95 + i, mats=(bark, cyp_l)) for i in range(2)]
    oleanders = [W.make_tree('Oleander%d' % i, height=2.8, crown_r=1.9, kind='multistem', seed=99 + i, mats=(bark, olean_l, W.mat_leaf('OleanderBloom', '#E08AA8')), trunk_r=0.08, bloom='#E08AA8') for i in range(2)]
    oaks = [W.make_tree('ValoniaOak%d' % i, height=random.uniform(8, 11), crown_r=5.0, kind='broadleaf', seed=120 + i,
                        mats=(bark, W.mat_leaf('OakLeaf', '#5E6A3C', var_color='#7C805A')), trunk_r=0.4, clumps=10)
            for i in range(2)]
    olives_far = [W.make_tree('GroveOlive%d' % i, height=random.uniform(5, 6.5), crown_r=3.2, kind='olive', seed=74 + i, mats=(bark, olive_l), trunk_r=0.28, card_density=0.4) for i in range(2)]
    reeds = [W.make_reeds('Reeds%d' % i, n=80, radius=2.4, height=2.6, mat=W.mat_leaf('Reed', '#8A8A4A', var_color='#B0A060'), seed=110 + i) for i in range(2)]
    # far LOD templates (solid crown masses, no cards) for the hill scatters beyond ~400 m
    lod_s = W.lod_crown_scale(4.0, 1100, lens=24, res_x=1280)
    pines_lod = [W.make_tree('AleppoPineLOD%d' % i, height=random.uniform(10, 13), crown_r=4.5, kind='pine', seed=140 + i,
                             mats=(bark, pine_l), trunk_r=0.35, far_lod=True, lod_scale=lod_s) for i in range(2)]
    olives_lod = [W.make_tree('OliveLOD%d' % i, height=6, crown_r=3.4, kind='olive', seed=150 + i,
                              mats=(bark, olive_l), trunk_r=0.3, far_lod=True, lod_scale=lod_s) for i in range(2)]
    scrub_l = W.mat_leaf('ScrubOakLeaf', '#4E5432', var_color='#62663E')
    scrub_lod = [W.make_tree('ScrubOakLOD%d' % i, height=random.uniform(3.5, 5.5), crown_r=3.2, kind='multistem', seed=160 + i,
                             mats=(bark, scrub_l), trunk_r=0.12, far_lod=True, lod_scale=lod_s) for i in range(3)]
    # r6 (nature r5 [major]): the hero white poplars framing shot 2 (3-10 m from the camera) get their own
    # dense-card templates (PASS 6 split crowns + card_density 2.5) so the crown reads as foliage
    poplars_hero = [W.make_tree('WhitePoplarHero%d' % i, height=random.uniform(15, 19), crown_r=5.5, kind='white_poplar',
                                seed=80 + i, mats=(M['poplar_bark'], poplar_l), trunk_r=0.45, card_density=2.5) for i in range(2)]
    for o in planes + olives + poplars + pines + cyps + oleanders + reeds + olives_far + oaks + pines_lod + olives_lod + scrub_lod + poplars_hero:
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
    def kladeos(r):     # a 30-60 m riparian band, clumped (not an avenue)
        y = r.uniform(-420, 200)
        return -205 + 14 * math.sin(y / 80.0) + r.uniform(-30, 30), y
    W.scatter(planes + poplars * 2 + oleanders, 170, kladeos, height_fn, seed=6, scale=(0.7, 1.25), collection=col,
              mode='cluster', cluster_sigma=12.0)
    # white poplars (the sacred fuel tree) at the edges of the shot-2 frame, silver undersides in the wind
    for (x, y, sc_) in [(44.0, -20.5, 1.0), (41.0, 21.5, 0.95), (52.0, 24.0, 1.05)]:
        W.instance(poplars_hero[int(x) % 2], (x, y, float(height_fn(np.array([x]), np.array([y]))[0])), (0, 0, x), sc_, col)
    def alph(r):
        x = r.uniform(-1500, 1500)
        yc = -420 + 45 * math.sin(x / 320.0) + 20 * math.sin(x / 97.0)
        return x, yc + r.choice([-1, 1]) * r.uniform(45, 90)
    W.scatter(planes + poplars * 2 + oleanders * 2, 760, alph, height_fn, seed=7, scale=(0.7, 1.2), collection=col,
              mode='cluster', cluster_sigma=14.0)
    W.scatter(reeds, 420, alph, height_fn, seed=8, scale=(0.8, 1.3), collection=col, mode='cluster', cluster_sigma=8.0)
    # Kronos hill: Aleppo pine with some cypress
    def kronos(r):
        a = r.uniform(0, 2 * math.pi); rr = 140 * math.sqrt(r.uniform(0.0, 1))
        return -5 + 1.1 * rr * math.cos(a), 300 + 0.9 * rr * math.sin(a)
    W.scatter(pines * 4 + cyps, 620, kronos, height_fn, seed=9, scale=(0.75, 1.2), collection=col,
              avoid_fn=lambda x, y: y < 160)
    # olive groves and scattered oaks in the valley
    def valley(r):
        return r.uniform(-1200, 1400), r.uniform(-360, 900)
    vav = lambda x, y: (-90 < x < 120 and -70 < y < 170) or (150 < x < 400 and 80 < y < 155) or abs(y + 420 + 45 * math.sin(x / 320.0)) < 110
    W.scatter(oaks * 2 + pines + olives, 500, valley, height_fn, seed=10, scale=(0.8, 1.2), collection=col, avoid_fn=vav,
              mode='cluster', cluster_sigma=25.0)
    # olive groves in field blocks, planted in rows
    rb = random.Random(31)
    blocks = [(rb.uniform(-1100, 1300), rb.uniform(-300, 850), rb.uniform(90, 220), rb.uniform(70, 180)) for _ in range(14)]
    def grove(r):
        bx, by, bw, bh = r.choice(blocks)
        return bx + r.uniform(-bw / 2, bw / 2), by + r.uniform(-bh / 2, bh / 2)
    W.scatter(olives_far * 3 + olives, 2600, grove, height_fn, seed=12, scale=(0.85, 1.1), collection=col, avoid_fn=vav,
              mode='rows', row_spacing=9.0, row_dir=18.0, row_jitter=0.12, row_gap=0.08)
    # r6 (nature r5): vineyards in the shot-1 foreground as real rows of staked vines (PASS 6 vine_rows):
    # 2.2 m between rows, 1.2 m in the row, jittered only along it, bush size 0.6-1.3, a tilled stripe per row,
    # each block with its own row direction
    vine_wood = W.mat('VineWood', '#5A4632', rough=0.9)
    vine_leaf = W.mat_leaf('VineLeaf', '#6E7E3A', var_color='#8C9848')
    vines = [W.hide_template(W.make_vine('Vine%d' % i, seed=i, mats=(vine_wood, vine_leaf))) for i in range(3)]
    tilled = W.mat('Tilled', '#8E7A52', rough=0.95, var=0.1, var_scale=2.0)
    for k, (bx, by, bw, bh, ang) in enumerate(VINE_BLOCKS):
        W.vine_rows(vines, (bx, by), (bw, bh), row_dir=ang, height_fn=height_fn, seed=40 + k, tilled_mat=tilled,
                    collection=col, avoid_fn=avoid, max_slope=12, scale=(0.5, 1.0), gap=0.1)
    # August ground cover: dry grass and herb clumps round the Altis and the east forecourt
    def gc(r):
        return r.uniform(-75, 105), r.uniform(-55, 125)
    W.scatter_herbs(900, gc, height_fn, seed=21, collection=col, mode='cluster', cluster_sigma=5.0,
                    avoid_fn=lambda x, y: (abs(x) < HX + 4 and abs(y) < HY + 4) or (30 < x < 100 and abs(y) < 9)
                    or (x - 50) ** 2 + (y - 44) ** 2 < 18 ** 2,
                    kinds=('dry', 'dry', 'tuft', 'halfa', 'herb'), grass_height=0.4)

    # trampled festival ground right in front of the shot-2 camera: denser dry clumps either side of the path
    def gc2(r):
        return r.uniform(56, 92), r.uniform(-18, 14)
    W.scatter_herbs(320, gc2, height_fn, seed=22, collection=col, mode='cluster', cluster_sigma=3.0,
                    avoid_fn=lambda x, y: abs(y + 2.5) < 4.0, kinds=('dry', 'dry', 'tuft', 'halfa'), grass_height=0.35)

    def south(r):
        return r.uniform(-2500, 2500), r.uniform(-1600, -700)
    W.scatter(pines_lod * 2 + olives_lod, 900, south, height_fn, seed=11, scale=(0.9, 1.3), collection=col)
    # oak scrub / maquis clumps on the Elis hills (north, west, east and across the Alpheios), all > 600 m away
    def hills(r):
        k = r.random()
        if k < 0.4:
            return r.uniform(-1800, 2000), r.uniform(950, 2200)
        if k < 0.6:
            return r.uniform(-2400, -1100), r.uniform(-650, 900)
        if k < 0.8:
            return r.uniform(1400, 2600), r.uniform(-650, 900)
        return r.uniform(-2500, 2500), r.uniform(-1900, -1150)
    W.scatter(scrub_lod, 4000, hills, height_fn, seed=13, scale=(0.8, 1.4), collection=col, mode='cluster',
              cluster_sigma=40.0)


def build_people(M):
    mc = {}
    col = W.coll('People')
    skins = ['#B9845A', '#A87850', '#9A6A45', '#8E5B3A', '#B07C55']
    cloths = ['#D9CDB0', '#E4DCCB', '#D9CDB0', '#C9B894', '#8E4A3E', '#B8975A', '#56688A', '#E4DCCB', '#7A6048']   # mostly undyed
    rnd = random.Random(7)

    def pilgrim(name, seed, kind='pilgrim', pose=None, hs='greek_short'):
        r = random.Random(seed)
        if pose == 'orans':     # Greek prayer: both arms raised forward, palms out (Berlin 'Praying Boy')
            g = r.choice(['himation', 'chiton'])
            p_ = W.make_person(name, r.uniform(1.62, 1.74), skin=r.choice(skins), garment=g, cloth=r.choice(cloths),
                               cloth2=r.choice(cloths) if g == 'himation' else None, beard=r.random() < 0.7,
                               hair=r.choice(['#1A1410', '#2A1C12', '#3A2A1C']), hair_style='greek_short', sandals=True,   # r5: no bowl
                               pose=None, mats_cache=mc, collection=col, seed=seed)
            W.set_pose(p_, 'orans')          # toolkit pass 2: both forearms raised in a V, open palms
            return p_
        if pose is None:
            pose = r.choice([None, None, 'arm_forward', 'hand_on_hip', 'greet'])
        if kind == 'hellanodikes':
            return W.make_person(name, r.uniform(1.66, 1.76), skin=r.choice(skins), garment='chiton', cloth='#D9CDB0',
                                 cloak_color='#5A2346', beard=True, headgear='fillet', headgear_color='#D9CDB0',
                                 hair_style='greek_short', sandals=True, pose=pose, mats_cache=mc, collection=col, seed=seed)
        if kind == 'priest':
            return W.make_person(name, r.uniform(1.66, 1.74), skin=r.choice(skins), garment='robe', cloth='#ECE6D6',
                                 beard=True, headgear='fillet', headgear_color='#5E7A3A', hair_style='long', sandals=True,
                                 pose=pose, mats_cache=mc, collection=col, seed=seed)
        g = r.choice(['chiton', 'chiton', 'himation', 'tunic'])
        c = r.choice(cloths)
        return W.make_person(name, r.uniform(1.6, 1.76), skin=r.choice(skins), garment=g, cloth=c,
                             cloth2=r.choice(cloths) if g == 'himation' else None,
                             cloak_color=r.choice(cloths) if (g == 'chiton' and r.random() < 0.5) else None,
                             beard=r.random() < 0.8, hair=r.choice(['#1A1410', '#2A1C12', '#3A2A1C']),
                             hair_style=hs, sandals=r.random() < 0.7, pose=pose,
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
        y = (0.75, 1.5, 0.25)[i]     # r5: north of the sun slab (south of the axis), so the slab reads
        p = pilgrim('Entrant%d' % i, 150 + i, hs='cropped')
        W.walk(p, [(CX1 + 4.5 + i * 1.6, y, SZ), (CX1 - 9, y * 0.5, SZ)], speed=0.75)
    # static crowds outside (baked & instanced)
    statics = [W.bake_person(pilgrim('Stat%d' % i, 200 + i, 'hellanodikes' if i == 0 else ('priest' if i == 1 else 'pilgrim')),
                             'StaticPilgrim%d' % i) for i in range(9)]
    prayers = [W.bake_person(pilgrim('Pray%d' % i, 260 + i, pose='orans'), 'PrayingPilgrim%d' % i) for i in range(2)]
    for s_ in prayers:
        W.hide_template(s_)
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
    # r5 (nature r4): sacrificial sheep with a herder in the south-east Altis, below the Great Altar
    W.make_flock('AltisFlock', (72.0, -14.0), n_sheep=10, n_goats=0, radius=6.5, height_fn=height_fn, collection=col,
                 seed=31, frames=(1, 240), heading=math.atan2(44.0 + 14.0, 50.0 - 72.0),
                 herder_kw=dict(garment='exomis', cloth='#B8A684', hair_style='greek_short', headgear='petasos',
                                headgear_color='#8A7350', sandals=True))
    # interior: priest beside the base, phaidryntai tending the oil, awed pilgrims
    W.instance(statics[1], (-2.7, 3.8, SZ), (0, 0, math.radians(75)), 1.0, col)   # r5: off the base relief
    ph = []
    for i in range(2):
        pr = W.make_person('Phaidryntes%d' % i, 1.7, skin='#A87850', garment='tunic', cloth='#ECE6D6', beard=i == 0,
                           belt_color='#6B4A2E', mats_cache=mc, collection=col, seed=300 + i)
        if i == 0:              # carries the oil jug by its handle
            jg = Acc(); jg.uvs((0, 0, -0.2), (0.12, 0.12, 0.16), u=12, v=8)
            jg.cyl((0, 0, -0.06), (0, 0, -0.01), 0.045, 0.035, 10)
            jug = jg.obj('OilJug', M['terracotta_paint'], smooth=True, coll=col)
            jug.location = (0, 0, 0)
            W.hold(jug, pr, 'L', 'carry')
        ph.append(W.bake_person(pr, 'PhaidBaked%d' % i))
    for p_, (x, y, r) in zip(ph, [(0.8, -POOL_Y - 0.45, 180), (-1.0, POOL_Y + 0.45, 0)]):
        p_.location = (x, y, SZ); p_.rotation_euler = (0, 0, math.radians(r))
    for (x, y, r, k) in [(9.4, -2.7, -80, 3), (9.6, 0.4, -95, 4), (-6.5, 5.0, -150, 6), (11.5, -4.8, -70, 7),
                         (4.6, -5.2, -60, 8)]:
        W.instance(statics[k], (x, y, SZ), (0, 0, math.radians(r)), 1.0, col)
    # pilgrims praying with raised hands at the south-east pool corner (foreground of the closing shot)
    for (x, y, r, k) in [(6.5, -3.6, -103, 0), (5.8, -4.25, -100, 1), (6.85, -4.0, -98, 1)]:
        W.instance(prayers[k], (x, y, SZ), (0, 0, math.radians(r)), 1.0, col)
    W.instance(statics[5], (2.0, 5.2, SZ), (0, 0, math.radians(-110)), 1.0, col)


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------

QUAL = ['thumb']


def set_exposure(v, keys=None, spp_mult=1.0, fog=None, focus=None, cam=None, interior=None, sunshaft=None,
                 clamp_direct=0.0, transp=32):
    """Per-shot setup: exposure (optionally keyed), samples, interior clamping, aerial fog, and an
    optional rack focus (focus = list of (frame, xyz) for a keyed focus empty on camera `cam`)."""
    def f():
        sc = bpy.context.scene
        sc.cycles.samples = int(round(W.QUALITY[QUAL[0]][2] * spp_mult))
        is_int = spp_mult > 1.0 if interior is None else interior
        sc.cycles.sample_clamp_indirect = 1.5 if is_int else 8.0
        sc.cycles.blur_glossy = 1.0
        sc.cycles.sample_clamp_direct = clamp_direct          # r6: 0 = off (all shots but the pool shot)
        sc.cycles.transparent_max_bounces = transp            # r6: 8 in shot 6 (no foliage in view), lib default 32
        if sc.animation_data:
            sc.animation_data_clear()
        sc.view_settings.exposure = v
        ss_ = bpy.data.lights.get('SunShaft')
        if ss_ is not None:
            ss_.energy = SUNSHAFT_W if sunshaft is None else sunshaft
        if keys:
            for fr, val in keys:
                sc.view_settings.exposure = val
                sc.view_settings.keyframe_insert('exposure', frame=fr)
        W.set_fog(**(fog or FOG_INT))
        if focus and cam:
            co = bpy.data.objects.get(cam)
            fe = bpy.data.objects.get(cam + '_focus') or bpy.data.objects.new(cam + '_focus', None)
            if fe.name not in sc.collection.objects:
                sc.collection.objects.link(fe)
            W.ease_keys(fe, 'location', [(fr, Vector(p_)) for fr, p_ in focus])
            co.data.dof.use_dof = True
            co.data.dof.focus_object = fe
    return f


FOG_EXT1 = dict(dist=5000.0, color='#D9CBB0', maxf=0.6, start=250.0, far=(5000.0, 14000.0))
FOG_EXT2 = dict(dist=8000.0, color='#D9CBB0', maxf=0.5, start=300.0, far=(5000.0, 14000.0))
FOG_INT = dict(dist=8000.0, color='#D9CBB0', maxf=0.5, start=300.0, far=(5000.0, 14000.0))


def build(quality):
    W.reset(seed=3)
    QUAL[0] = quality
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.12, sun_strength=5.0, aerosol=2.4, air=1.0,
          ground_color='#B8A27A', sun_kelvin=3900)
    W.set_fog(**FOG_EXT1)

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
    # r6 (light): the sunlit kerb top clipped to a flat strip: a rougher, a step darker marble with veining
    M['kerb'] = W.mat('PoolKerbMarble', '#D9D1C2', rough=0.55, var=0.08, var_scale=3.0, var_color='#BDB4A2',
                      sss=0.1, sss_radius=(0.9, 0.8, 0.7))
    M['pmarble'] = W.mat('PedimentMarble', '#EDE7DA', rough=0.5, var=0.03, var_scale=2.0)
    M['pmarble_paint'] = W.mat('PedimentPainted', '#7D8CA6', rough=0.6, var=0.2, var_scale=3.0, var_color='#A8746A')
    M['tile'] = W.mat('MarbleTiles', '#EFEBE2', rough=0.45, var=0.05, var_scale=0.6, dirt=0.05, dirt_color='#BDB39F')
    M['blue'] = W.mat('PaintBlue', '#1F4E9A', rough=0.6)
    M['red'] = W.mat('PaintRed', '#A8322A', rough=0.6)
    M['ochre'] = W.mat('PaintOchre', '#C99A3A', rough=0.6)
    M['triglyph'] = W.mat('TriglyphBlue', '#1B2436', rough=0.55)
    M['eggdart'] = mat_bands('EggDart', '#A8322A', '#1F4E9A', period=0.36)
    M['ceiling_wood'] = W.mat('CeilingWood', '#8A6A4A', rough=0.7, var=0.15, var_scale=4)
    M['coffer'] = mat_coffer('Coffers')
    M['bronze'] = W.mat('Bronze', '#8C5A2B', rough=0.35, metal=1.0, var=0.15, var_scale=3)
    M['bronze_dark'] = W.mat('BronzeDark', '#5A3A1E', rough=0.4, metal=1.0)
    M['bronze_new'] = W.mat('VotiveBronze', '#9A6A3A', rough=0.32, metal=1.0, var=0.2, var_scale=2, var_color='#6E4A2A')
    M['gold'] = W.mat('Gold', '#E8B85A', rough=0.2, metal=1.0, bump=0.06, bump_scale=10)
    M['gold_hair'] = W.mat('GoldHair', '#F6D27A', rough=0.24, metal=1.0, bump=0.35, bump_scale=14)
    M['gold_relief'] = W.mat('GoldRelief', '#E8B24C', rough=0.3, metal=1.0, bump=1.0, bump_scale=5)
    M['footstool_relief'] = W.mat('FootstoolRelief', '#A87A38', rough=0.5, metal=1.0, bump=0.8, bump_scale=5)
    M['gold_bronze'] = W.mat('GiltBronze', '#E3AE4E', rough=0.28, metal=1.0, var=0.1, var_scale=2)
    M['himation'] = mat_himation('Himation')
    # warm cream-to-honey ivory, darker than the gold so the metal carries the highlights
    # pale warm ivory against the gold: the defining chryselephantine contrast
    M['ivory'] = W.mat('Ivory', '#E2D2AE', rough=0.3, sss=0.2, sss_radius=(0.12, 0.06, 0.03), var=0.05, var_scale=1.5,
                       var_color='#CDB88E', spec=0.45, coat=0.06, courses=dict(h=0.62, w=0.006, depth=0.12, vjoint=0.48))
    M['ivory_face'] = W.mat('IvoryFace', '#E2D2AE', rough=0.36, sss=0.07, sss_radius=(0.06, 0.03, 0.015), var=0.05,
                            var_scale=1.5, var_color='#CDB88E', spec=0.45, coat=0.04)
    M['ebony'] = W.mat('Ebony', '#1C1410', rough=0.35, var=0.15, var_scale=8, coat=0.3)
    M['purple'] = W.mat('PurpleCloth', '#4A1C3A', rough=0.9)
    M['gem_red'] = W.mat('GemRed', '#8A1C2B', rough=0.02)
    M['gem_blue'] = W.mat('GemBlue', '#2A5DA8', rough=0.02)
    for g in (M['gem_red'], M['gem_blue']):
        principled(g).inputs['Transmission Weight'].default_value = 0.6
    M['enamel_blue'] = W.mat('EnamelBlue', '#2E6DB0', rough=0.08)
    M['olive_glass'] = W.mat('OliveGlass', '#4E7A3A', rough=0.08, metal=0.3)
    # r6 (history/people): inlaid eye: a pale ivory-stone sclera either side of a polished dark-stone iris
    M['eye'] = W.mat('EyeIrisRim', '#3A2A1C', rough=0.15)
    M['eye_white'] = W.mat('EyeStoneCream', '#EFE5CC', rough=0.3)
    M['eye_pupil'] = W.mat('EyeIrisCore', '#1A120C', rough=0.12)
    M['gold_leaf'] = W.mat('GoldLeaf', '#F2CC6A', rough=0.18, metal=1.0)      # r6: wreath leaves, paler than the hair
    M['olive_leaf'] = W.mat('OliveEnamel', '#5C7434', rough=0.22, metal=0.25, var=0.25, var_scale=40, var_color='#8C9A5A')
    M['ivory_nail'] = W.mat('IvoryNail', '#E8DAB8', rough=0.2)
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
    M['plane_bark'] = W.mat('PlaneBark', '#8E866C', 0.85, var=0.55, var_scale=3, var_color='#BDB49A')   # pale mottled plates
    M['poplar_bark'] = W.mat('PoplarBark', '#C8C4B4', 0.85, var=0.3, var_scale=4, var_color='#6A6658')
    ground = W.mat_ground('AltisGround', ['#A08C56', '#8A7C46', '#AC9A62'],   # r5: straw, a step off sand scale=0.01, detail_scale=0.25,
                          slope_rock='#9C8862', bump=0.3, bump_scale=2.0, low=(-2.2, 0.5, '#7C7A48', '#8C8456'))
    add_field_blocks(ground)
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
    # r5b: the face is modelled by the high side key alone: the frontal/low fills (oil bounce, door fill)
    # are light-linked away from the ivory head, eyes and lids, so they no longer fill the orbits and
    # flatten the face into a mask; the low oil lamps likewise (they lit the orbits from below)
    fx = bpy.data.collections.new('FaceFillExclude')
    for n_ in ('Zeus_head', 'Zeus_eyes', 'Zeus_lids', 'Zeus_irisrim', 'Zeus_iriscore'):
        if n_ in bpy.data.objects:
            fx.objects.link(bpy.data.objects[n_])
    for ln_ in ('PoolBounce', 'CellaFill') + tuple('Lamp%d' % i for i in range(16)):
        lo_ = bpy.data.objects[ln_]
        lo_.light_linking.receiver_collection = fx
        for co_ in fx.collection_objects:
            co_.light_linking.link_state = 'EXCLUDE'

    # r6: catchlight. A small, bright disk above the shot-6 camera path, seen only in gloss and linked to the
    # polished irises alone, so each iris carries a tiny highlight (the inlaid-stone gaze) without lighting
    # anything else
    eye_c = UH(0.1, 0, 0.81)
    gl = bpy.data.lights.new('EyeGlint', 'AREA'); gl.shape = 'DISK'; gl.size = 0.3
    gl.energy = GLINT_W; gl.color = tuple(0.6 * c + 0.4 for c in W.blackbody_rgb(3000))
    glo = bpy.data.objects.new('EyeGlint', gl); bpy.context.scene.collection.objects.link(glo)
    vcam = (Vector((8.4, -0.3, SZ + 9.15)) - eye_c).normalized()
    vup = (vcam + Vector((0, 0, 0.45))).normalized()
    glo.location = eye_c + vup * 5.0
    glo.rotation_euler = (eye_c - glo.location).to_track_quat('-Z', 'Y').to_euler()
    glo.visible_camera = False; glo.visible_diffuse = False; glo.visible_transmission = False
    gx = bpy.data.collections.new('EyeGlintRecv')
    for n_ in ('Zeus_irisrim', 'Zeus_iriscore'):
        gx.objects.link(bpy.data.objects[n_])
    glo.light_linking.receiver_collection = gx
    # r7 (people r6): the three entrants of shot 3 are lit from behind the camera (door daylight), so the
    # toolkit's PASS-7 garment folds had no shading and the chitons still read as slabs. A low raking fill from
    # the south (the sun side of the door), light-linked to the entrants alone, grazes their backs so the folds
    # shade; nothing else in the scene receives it, so the interior look is unchanged
    rx = bpy.data.collections.new('EntrantRakeRecv')
    for o_ in bpy.data.objects:
        if o_.name.startswith('Entrant') and o_.type == 'MESH':
            rx.objects.link(o_)
    rk_ = bpy.data.lights.new('EntrantRake', 'AREA'); rk_.shape = 'RECTANGLE'; rk_.size = 9.0; rk_.size_y = 1.2
    rk_.energy = ENTRANT_RAKE_W; rk_.color = W.blackbody_rgb(4600)
    rko = bpy.data.objects.new('EntrantRake', rk_); bpy.context.scene.collection.objects.link(rko)
    rko.location = (21.0, -5.0, SZ + 2.0)          # beside their path (x 22.7 -> 15 during shot 3)
    rko.rotation_euler = (Vector((21.6, 1.0, SZ + 1.1)) - rko.location).to_track_quat('-Z', 'Y').to_euler()
    rko.visible_camera = False; rko.visible_glossy = False
    rko.light_linking.receiver_collection = rx
    rk_.use_shadow = False      # the pronaos columns and jambs would shadow it (shadow linking cost ~25 % more)
    # birds: a black kite crossing the valley shot at ~50 m, swallows skimming the forecourt in shot 2
    W.flock('kite', 1, (125, -254, 71), heading=(0.89, 0.4), mode='line', frames=192, seed=3)
    W.flock('kite', 1, (60, 30, 55), mode='circle', radius=30, frames=192, seed=4, name='Kite2')
    W.flock('swallow', 7, (63, 1.5, 6.5), heading=100, mode='loose', frames=216, seed=5)

    # ---------------- shots (60 s) ----------------
    Z = SZ
    head = UH(0.02, 0, 0.80)
    nike = U(0.38, -0.29, 0.43) + Vector((0, 0, 1.1))
    eagle_p = Vector((U(0.10, 0.42, 0.58).x, U(0.10, 0.42, 0.58).y, SZ + 11.7))
    bpy.context.view_layer.update()
    _nh = bpy.data.objects['Nike_head']
    nike_face = sum((_nh.matrix_world @ Vector(c) for c in _nh.bound_box), Vector()) / 8.0
    zeus_eye = UH(0.1, 0, 0.81)
    shots = [
        # 1: valley establishing - descending drone from over the Alpheios toward the Altis (kite crosses)
        W.Shot('valley', 0, 8, [(0, (175, -420, 118), (-5, 40, 4), 24),
                                (8, (115, -175, 46), (-5, 25, 8), 24)], setup=set_exposure(EXT_EXPOSURE, fog=FOG_EXT1)),
        # 2: east facade - slow dolly up the axis behind pilgrims, tilting up to the pediment and Nike acroterion
        # r7 (cinema r6): a middle aim key above the straight blend, so the Nike acroterion keeps headroom
        #    mid-push (its wing tips were tangent to the top edge at frame 108: 2.2 %). +0.5 m (the suggestion)
        #    measured 4.2 %, so +1.0 m
        W.Shot('east_front', 8, 9, [(0, (84, -9, 2.2), (32, 0, 9.8), 35),
                                    (4.5, (72, -6.75, 2.4), (32, 0, 0.5 * (9.8 + ENT_TOP + 1.8) + 1.0), 35),
                                    (9, (60, -4.5, 2.6), (32, 0, ENT_TOP + 1.8), 35)],
               # r6 (light r5): +0.2 EV over the opening (frames 1-40) for the dark tree crowns either side
               setup=set_exposure(EXT_EXPOSURE, [(1, EXT_EXPOSURE + 0.2), (40, EXT_EXPOSURE)], fog=FOG_EXT2)),
        # 3: threshold - push through the bronze doors; exposure adapts to the dark cella (light reviewer's keys,
        #    rescaled from 7 s to 6 s)
        #    r5: the aim starts 1.5 m lower so the sun slab on the floor beyond the door (with the entrants'
        #    long shadows) is in frame, then rises to the god
        W.Shot('threshold', 17, 6, [(0, (27.5, 0.6, Z + 1.7), (-8, 0, Z + 4.5), 28),
                                    (6, (13.6, 0.25, Z + 1.9), (-8, 0, Z + 7.4), 28)],
               setup=set_exposure(EXT_EXPOSURE, [(1, -0.8), (34, -0.5), (82, 0.5), (144, 0.9)], spp_mult=INT_SPP)),
        # 4: the oil pool - low lateral move along the east kerb; the oil mirrors base, lions and lamps
        # r6 (cinema): target a further 0.25 m lower so the top edge sits under the sandals (no foot slivers)
        # r7 (cinema r6): the top edge cut the gold throne lions at the eyes. Lowering a further 0.15 m (the
        #    first suggestion) only moved the cut to mid-face, and a chest cut would need ~0.6 m and cut the
        #    footstool frieze; so the aim is raised 0.6 m instead (the reviewer's alternative): lions whole
        W.Shot('pool', 23, 9, [(0, (5.2, -2.9, Z + 1.2), (-6.0, -1.0, Z + 0.25), 35),
                               (9, (5.2, 1.5, Z + 1.25), (-6.0, 0.4, Z + 0.3), 35)],
               # r6 (light r5): the lowered aim shows more of the sunlit kerb and footstool top, which clipped
               # (3.7-4.7 % >= 250): the door-shaft boost is 300 -> SUNSHAFT_POOL_W in this shot only
               setup=set_exposure(INT_EXPOSURE, spp_mult=INT_SPP, sunshaft=SUNSHAFT_POOL_W, clamp_direct=POOL_CLAMP)),
        # 5: reveal - opens low on the footstool lion and the Amazon frieze, tilts up to hold on the chest (t=5),
        #    then pulls back over the pool to a heroic low angle, 35 mm, the head large in frame
        W.Shot('reveal', 32, 11, [(0, (-2.6, -1.0, Z + 1.35), (-4.6, -2.3, Z + 1.5), 32),
                                  (5, (-0.9, -1.0, Z + 1.9), (-8.0, 0.0, Z + 8.4), 28),      # beat: hold on the chest
                                  (11, (0.6, -0.35, Z + 1.75), (head.x + 0.3, 0, head.z - 0.6), 35)],
               setup=set_exposure(INT_EXPOSURE, spp_mult=INT_SPP)),
        # 6: detail - 40 mm from ~17 m at gallery height: a 6 m lateral crab across the nave with a 1.5 m rise,
        #    the Nike lower left held in focus to frame 60, then a 30-frame rack to Zeus's eye. f/0.12: the
        #    Nike and the face are only ~1.6 m apart in depth at 17 m, so a real lens would show no rack at all
        W.Shot('detail', 43, 7, [(0, (8.4, -2.8, Z + 8.7), tuple(nike_face.lerp(zeus_eye, 0.5) + Vector((-0.2, -0.45, -0.95))), 40),
                                 (7, (8.4, 2.2, Z + 9.6), tuple(nike_face.lerp(zeus_eye, 0.5) + Vector((-0.2, 0.3, -1.1))), 40)],
               fstop=0.14,
               setup=set_exposure(SIDE_EXPOSURE, spp_mult=DETAIL_SPP, interior=True, cam='Cam_detail', transp=8,
                                  focus=[(1, nike_face), (60, nike_face), (90, zeus_eye), (168, zeus_eye)])),
        # 7: closing - low and off-axis behind three praying pilgrims (orans) at the south-east pool corner: the
        #    camera sinks and pulls back from their raised hands until the god stands full height on the right
        #    third with headroom, the pilgrims dark against the lit south colonnade in the lower left (24 -> 20 mm)
        W.Shot('closing', 50, 10, [(0, (7.9, -3.05, Z + 1.75), (-6.0, -3.6, Z + 3.6), 24),
                                   (10, (9.0, -2.7, Z + 1.6), (head.x, -4.4, Z + 6.1), 17)],   # r6: end 0.4 m higher, 17 mm: base relief whole
               setup=set_exposure(INT_EXPOSURE, spp_mult=INT_SPP)),
    ]
    return shots
