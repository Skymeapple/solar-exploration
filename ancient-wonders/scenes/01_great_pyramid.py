"""01 - The Great Pyramid of Khufu (Akhet-Khufu), Giza, c. 2560 BCE.

Built from research/01_great_pyramid.md. Origin = pyramid centre at base, +Y north.
Moment: just after completion (yr ~27 of Khufu), mid-October, late inundation,
16:30 solar time: sun elevation ~15 deg, azimuth ~251 deg.
No Khafre/Menkaure pyramids, no Sphinx (later). No camels, horses, wheels, pulleys.

r3: the haulers drag a seated red-granite king (Khafre type, 2.75 m) on a sledge up a prepared
track toward the pyramid (water poured before the runners, a time-caller on the sledge); the Tura stone barge rows
downstream (north) with its mast and sail struck; varied shot lengths; closing shot is a slow
push from the east into the pyramid's silhouette as the sun slips behind the pyramidion.
"""
import math, random
import numpy as np
import bpy
import bmesh
import wonders as W
from wonders import Vector
from mathutils import Matrix, Euler

SUN_ELEV, SUN_AZ = 15.0, 251.0
RENDER = dict(exposure=0.0)

BASE = 230.33
HEIGHT = 146.6
HALF = BASE / 2
SLOPE = HEIGHT / HALF            # tan(51.84 deg)
PYR_TIP_H = 1.5                  # pyramidion height
WATER_Z = -39.3

# haul road (shot 3): the statue, landed at the southern harbour, is dragged north-north-west up a
# prepared track past the east side of the quarry toward the pyramid (the track ends south of the
# queens' pyramids, where it turns for the temple). Looking along it, the pyramid stands ahead of the
# crew and the low sun comes from the camera side, out of frame.
HAUL_S0 = (250.0, -480.0)        # sledge centre at frame 1
HAUL_END = (180.0, -235.0)       # end of the visible track
HAUL_LEN = math.hypot(HAUL_END[0] - HAUL_S0[0], HAUL_END[1] - HAUL_S0[1])
HAUL_HEAD = math.atan2(HAUL_END[1] - HAUL_S0[1], HAUL_END[0] - HAUL_S0[0])   # travel direction (math angle)
HAUL_SPEED = 0.42                # m/s
HAUL_Z = 0.4
# quarry south-east of the pyramid (the main Khufu quarry)
QX, QY = 60.0, -335.0
QAX, QAY = 110.0, 65.0         # quarry pit half sizes
QSTEP, QW = 4.3, 14.0          # bench height and width


def height_fn(X, Y):
    """Giza plateau (z~0) with escarpment ~40 m down to the flooded valley in the east."""
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    r = np.sqrt(X ** 2 + Y ** 2)
    plateau = 0.25 * W.fbm(X, Y, 0.02, 4, seed=1) + 1.2 * W.fbm(X, Y, 0.004, 4, seed=2) * W.smoothstep(350, 900, r)
    # gentle rise to the west / south-west desert with dunes
    west = W.smoothstep(-500, -4000, X) * (14 + 6 * W.fbm(X, Y, 0.0015, 4, seed=3))
    dunes = W.smoothstep(-900, -2500, X) * 2.5 * np.abs(W.fbm(X, Y, 0.006, 3, seed=4))
    # escarpment line (wavy, slightly SE trending)
    xe = 690 + 70 * W.fbm(Y, Y * 0.3, 0.004, 3, seed=5) - 0.08 * Y
    drop = W.smoothstep(xe - 140, xe + 60, X)
    z = plateau + west + dunes - drop * 40.6
    # floodplain: below water except dikes and village mounds
    fp = drop
    mounds = np.clip(W.fbm(X, Y, 0.0025, 4, seed=7) * 3.0 - 0.45, 0, 1.6) * 2.6
    dikes = 1.9 * np.exp(-((np.mod(Y + 0.15 * X, 900) - 450) / 10.0) ** 2) + 1.9 * np.exp(-((np.mod(X - 0.1 * Y, 1300) - 650) / 10.0) ** 2)
    edge_bank = 2.5 * np.exp(-((X - (xe + 120)) / 45.0) ** 2)     # dry strip at foot of escarpment
    z = z + fp * (mounds + dikes * W.smoothstep(900, 1100, X) + edge_bank)
    # harbour-town mound (raised bank with palms) at the edge of the She-Khufu basin
    z = z + fp * 3.6 * np.exp(-(((X - 1150) / 85.0) ** 2 + ((Y - 70) / 70.0) ** 2) ** 1.5)
    # quarry pit (the terraced faces are explicit meshes; the terrain only makes room for them)
    inset = np.minimum(QAX - np.abs(X - QX), QAY - np.abs(Y - QY))
    z = z - 16.5 * W.smoothstep(0.5, 8.0, inset)
    # haul road: levelled strip for the statue transport
    hx, hy = math.cos(HAUL_HEAD), math.sin(HAUL_HEAD)
    rx, ry = X - HAUL_S0[0], Y - HAUL_S0[1]
    along = rx * hx + ry * hy; across = -rx * hy + ry * hx
    road = np.exp(-(across / 12.0) ** 2) * W.smoothstep(-90, -50, along) * W.smoothstep(HAUL_LEN + 20, HAUL_LEN, along)
    z = z * (1 - road) + HAUL_Z * road
    # Mokattam hills on the far eastern horizon
    z = z + W.smoothstep(14000, 20000, X) * (120 + 60 * W.fbm(X, Y, 0.0004, 3, seed=8))
    return z


def person(name, *a, calf_kilt=True, **k):
    """W.make_person plus two scene fixes: a flatter nose (the toolkit cone reads as a beak in profile)
    and, for Old Kingdom officials, a calf-length long kilt (hem raised from 0.22*s to 0.40*s)."""
    root = W.make_person(name, *a, **k)
    s_ = root['s']
    nose = bpy.data.objects.get(name + '_nose')
    if nose is not None:
        c = Vector((0, -0.098 * s_, 1.595 * s_))
        for v in nose.data.vertices:
            d = v.co - c
            v.co = c + Vector((d.x * 0.8, d.y * 0.55, d.z * 0.7))
    if calf_kilt and k.get('garment') == 'long_kilt':
        g = bpy.data.objects.get(name + '_g')
        if g is not None:
            z0, z1, n0 = 0.22 * s_, 0.6 * s_, 0.40 * s_
            for v in g.data.vertices:
                if v.co.z < z1:
                    v.co.z = n0 + (max(v.co.z, z0) - z0) / (z1 - z0) * (z1 - n0)
    if k.get('garment') in ('kilt', 'long_kilt'):
        _kilt_hips(root)
    return root


def _kilt_hips(root):
    """r6 (people): the toolkit kilt is a straight frustum, so it reads as a tube with no pelvis inside.
    Re-shape it over a hip / gluteal mass centred at z 0.9*s: +18 % width, +32 % at the back (buttocks),
    +5 % at the front, easing out fast toward the belt (the waist stays narrow) and slowly toward the hem."""
    g = bpy.data.objects.get(root.name + '_g')
    if g is None or g.get('hips_done'):
        return
    s_ = root['s']
    zc = 0.9 * s_
    for v in g.data.vertices:
        dz = v.co.z - zc
        f = math.exp(-(dz / ((0.055 if dz > 0 else 0.16) * s_)) ** 2)
        v.co.x *= 1 + 0.18 * f
        v.co.y *= 1 + (0.32 if v.co.y > 0 else 0.05) * f
    g.data.update()
    g['hips_done'] = 1


def shendyt_panel(root, mat, bottom=None, name=None):
    """r6 (people): the pleated front panel of the shendyt / official's kilt: a trapezoid (half-width
    0.06*s at the belt -> 0.11*s at the bottom) of 11 knife pleats (zigzag, 0.006*s deep), laid 4 mm
    proud of the kilt front from the belt down to `bottom` (default: 0.55*s, above the knee, so the
    swinging thigh never meets it). Parented to the figure root (walkers only: it does not follow a lean)."""
    g = bpy.data.objects.get(root.name + '_g')
    if g is None:
        return None
    s_ = root['s']
    V = [v.co.copy() for v in g.data.vertices]
    ztop = max(v.z for v in V) - 0.02 * s_
    zbot = bottom if bottom is not None else 0.55 * s_
    zbot = max(zbot, min(v.z for v in V) + 0.04 * s_)

    def front_y(z):
        c = [v.y for v in V if abs(v.x) < 0.045 * s_ and abs(v.z - z) < 0.05 * s_]
        return min(c) if c else -0.12 * s_
    bm = bmesh.new()
    nr, npl = 7, 11
    rows = []
    for r in range(nr):
        t = r / (nr - 1)
        z = ztop + (zbot - ztop) * t
        hw = (0.06 + 0.05 * t) * s_
        y0 = front_y(z) - 0.004 - 0.006 * s_ * t
        row = []
        for c in range(2 * npl + 1):
            u = c / (2 * npl)
            x = -hw + 2 * hw * u
            y = y0 - (0.006 * s_ if c % 2 else 0.0) + 0.02 * s_ * (2 * u - 1) ** 2 * 0.0
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for r in range(nr - 1):
        for c in range(2 * npl):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    ob = W.bm_to_obj(name or (root.name + '_panel'), bm, mat)
    for cl in g.users_collection:
        if ob.name not in cl.objects:
            cl.objects.link(ob)
    ob.parent = root
    ob.matrix_parent_inverse.identity()
    sm = ob.modifiers.new('sol', 'SOLIDIFY'); sm.thickness = 0.004; sm.offset = 1.0
    return ob


def walker_fix(root, arm_in=0.06, elbow=-0.25, panel=True):
    """r6 (people): after walk(): the free arms roll in toward the body (no lit gap from armpit to
    wrist) and bend slightly at the elbow (no dead rods); a pleated shendyt panel on kilts. walk() keys
    only rotation x on the arm pivots, so the roll (y) and the elbow bend stay static under the swing."""
    for side, sg in (('L', -1), ('R', 1)):
        arm, el = W._arm_objs(root, side)
        if 'hold_pose' in arm:
            continue
        arm.rotation_euler.y = sg * arm_in
        if el is not None:
            el.rotation_euler.x = elbow
    if panel:
        g = bpy.data.objects.get(root.name + '_g')
        if g is not None and g.active_material is not None:
            shendyt_panel(root, g.active_material)


def road_dist(x, y):
    """Distance (m) from (x, y) to the haul-track centreline segment."""
    hx, hy = math.cos(HAUL_HEAD), math.sin(HAUL_HEAD)
    rx, ry = x - HAUL_S0[0], y - HAUL_S0[1]
    a = min(max(rx * hx + ry * hy, -60.0), HAUL_LEN)
    return math.hypot(rx - a * hx, ry - a * hy)


def hz(x, y):
    return float(height_fn(np.array([x]), np.array([y]))[0])


def segment_wall(name, p0, p1, width, height, mat, bottom=-48.0, batter=0.0):
    """Sloped straight structure (causeway) between p0,p1 (xyz top centreline)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0); d.z = 0; d.normalize()
    sx = Vector((-d.y, d.x, 0))
    w0, w1 = width / 2, width / 2 - batter
    v = []
    for p in (p0, p1):
        v += [p + sx * w0 + Vector((0, 0, bottom - p.z)), p - sx * w0 + Vector((0, 0, bottom - p.z)),
              p - sx * w1 + Vector((0, 0, height)), p + sx * w1 + Vector((0, 0, height))]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return W.obj_from_mesh(name, v, f, mat)


def hollow_rect(name, cx, cy, ix, iy, thick, h, z, mat, gaps=()):
    """Rectangular enclosure wall; gaps: list of (side, a, b) open spans."""
    objs = []
    sides = {
        'S': ((cx, cy - iy / 2 - thick / 2), (ix + 2 * thick, thick), 'X'),
        'N': ((cx, cy + iy / 2 + thick / 2), (ix + 2 * thick, thick), 'X'),
        'W': ((cx - ix / 2 - thick / 2, cy), (thick, iy), 'Y'),
        'E': ((cx + ix / 2 + thick / 2, cy), (thick, iy), 'Y'),
    }
    for k, ((x, y), (sx, sy), ax) in sides.items():
        spans = [(-1e9, 1e9)]
        for g in gaps:
            if g[0] == k:
                spans = [(-1e9, g[1]), (g[2], 1e9)]
        L = sx if ax == 'X' else sy
        for a, b in spans:
            a = max(a, -L / 2); b = min(b, L / 2)
            if b - a < 0.5:
                continue
            c = (a + b) / 2
            if ax == 'X':
                objs.append(W.box('%s_%s' % (name, k), (b - a, sy, h), (x + c, y, z + h / 2), mat))
            else:
                objs.append(W.box('%s_%s' % (name, k), (sx, b - a, h), (x, y + c, z + h / 2), mat))
    return objs


def _sine_mod(ob, path, index, amp, period_frames, phase=0.0, offset=0.0):
    """Additive sine on an (already keyed) channel."""
    for fc in W.fcurves_of(ob):
        if fc.data_path == path and fc.array_index == index:
            md = fc.modifiers.new('FNGENERATOR')
            md.function_type = 'SIN'
            md.amplitude = amp
            md.phase_multiplier = 2 * math.pi / period_frames
            md.phase_offset = phase
            md.value_offset = offset
            md.use_additive = True


def sash(root, s, mat, name):
    """Lector priest's broad white sash, worn diagonally from the left shoulder to the right hip."""
    bm = bmesh.new()
    pts = []
    tilt = math.radians(38)
    for k in range(25):
        a = 2 * math.pi * k / 24
        x, y = 0.168 * math.cos(a), 0.118 * math.sin(a)
        z = 0.0
        # tilt about the body's Y axis (left shoulder high = +X high for the anatomical left)
        xr = x * math.cos(tilt); zr = x * math.sin(tilt) + z
        pts.append(Vector((xr * s, y * s - 0.004 * s, (1.2 + zr) * s)))
    W._tube(bm, pts, [0.022 * s] * len(pts), 6)
    o = W.bm_to_obj(name, bm, mat, smooth=True)
    for c in root.users_collection:
        if o.name not in c.objects:
            c.objects.link(o)
    o.parent = root
    o.scale = (1.0, 1.0, 1.0)
    return o


def _hexa(bm, z0, z1, b, t, cb=(0.0, 0.0), ct=(0.0, 0.0)):
    """Tapered block: bottom half-sizes b=(hx, hy) centred cb at z0, top half-sizes t centred ct at z1."""
    vs = []
    for (z, (hx, hy), (cx, cy)) in ((z0, b, cb), (z1, t, ct)):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(bm.verts.new((cx + sx * hx, cy + sy * hy, z)))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])


def _loft(bm, rings, segs=16):
    """Closed lofted tube through elliptical rings [(cx, rx, ry, z)]: centre x, half-width x, half-width y, height."""
    vs = []
    for (cx, rx, ry, z) in rings:
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            ring.append(bm.verts.new((cx + rx * math.cos(a), ry * math.sin(a), z)))
        vs.append(ring)
    for i in range(len(vs) - 1):
        for k in range(segs):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % segs], vs[i + 1][(k + 1) % segs], vs[i + 1][k]))
    bm.faces.new(list(reversed(vs[0]))); bm.faces.new(vs[-1])


def build_statue(granite, nemes_mat, name='KingStatue'):
    """Seated king on a block throne, 4th-dynasty type (Khafre valley-temple statues), a little over
    life-size: 2.75 m from plinth to the top of the nemes. Lofted torso with pectorals and a narrow
    waist, rounded deltoids, arms fused to the flanks, right fist and left open hand on the knees,
    shendyt over the thighs, nemes with carved stripes (separate object, nemes_mat), uraeus, beard,
    a smoothed face; sema-tawy panel on the throne sides. Front = +X, plinth bottom at z=0.
    Returns (body, nemes); the nemes is parented to the body."""
    blk = bmesh.new(); org = bmesh.new(); nm = bmesh.new()
    _hexa(blk, 0.0, 0.24, (0.95, 0.52), (0.95, 0.52), (0.33, 0), (0.33, 0))               # plinth
    _hexa(blk, 0.24, 1.02, (0.42, 0.46), (0.42, 0.46), (-0.15, 0), (-0.15, 0))            # throne block
    _hexa(blk, 1.02, 1.5, (0.07, 0.46), (0.07, 0.46), (-0.27, 0), (-0.27, 0))             # low back, against the torso
    for sy in (-1, 1):                                                                     # sema-tawy panels
        _hexa(blk, 0.38, 0.9, (0.3, 0.012), (0.3, 0.012), (-0.15, sy * 0.465), (-0.15, sy * 0.465))
    # legs: shins (vertical) and thighs (horizontal), feet on the plinth
    for sy in (-1, 1):
        W._tube(org, [(0.66, sy * 0.13, 0.3), (0.66, sy * 0.13, 0.66), (0.64, sy * 0.135, 1.0)], [0.085, 0.1, 0.11], 12)
        W._tube(org, [(0.66, sy * 0.135, 1.08), (0.3, sy * 0.145, 1.13), (0.0, sy * 0.15, 1.17)], [0.125, 0.145, 0.16], 12)
        _hexa(blk, 0.24, 0.33, (0.15, 0.06), (0.13, 0.05), (0.76, sy * 0.13), (0.74, sy * 0.13))
    # shendyt over the lap, belt
    _hexa(blk, 1.06, 1.33, (0.26, 0.3), (0.24, 0.29), (0.1, 0), (0.1, 0))
    W._tube(org, [(0.0, 0, 1.3), (0.0, 0, 1.37)], [0.2, 0.2], 16)
    # torso: lofted hips -> narrow waist -> chest -> broad rounded shoulders
    _loft(org, [(0.0, 0.15, 0.21, 1.22), (0.0, 0.13, 0.17, 1.45), (0.01, 0.14, 0.2, 1.62),
                (0.02, 0.15, 0.26, 1.8), (0.01, 0.14, 0.28, 1.95), (0.0, 0.12, 0.25, 2.06), (0.0, 0.08, 0.12, 2.12)])
    for sy in (-1, 1):
        W._ell(org, (0.1, sy * 0.1, 1.83), (0.065, 0.1, 0.065), 12)                         # pectorals
        W._ell(org, (0.0, sy * 0.27, 2.0), (0.1, 0.09, 0.1), 12)                           # deltoids
        # arm fused to the flank down to the elbow, forearm along the thigh to the knee
        W._tube(org, [(0.0, sy * 0.29, 2.0), (-0.01, sy * 0.28, 1.75), (0.0, sy * 0.26, 1.5),
                      (0.25, sy * 0.24, 1.36), (0.52, sy * 0.2, 1.3)], [0.085, 0.075, 0.068, 0.058, 0.05], 10)
    W._ell(org, (0.6, -0.17, 1.3), (0.075, 0.055, 0.06), 10)                               # right fist
    _hexa(blk, 1.24, 1.27, (0.09, 0.05), (0.09, 0.05), (0.6, 0.17), (0.6, 0.17))           # left hand flat
    # neck, head, face
    W._tube(org, [(0.0, 0, 2.08), (0.01, 0, 2.3)], [0.075, 0.07], 12)
    W._ell(org, (0.02, 0, 2.4), (0.115, 0.1, 0.135), 16)
    W._ell(org, (0.125, 0, 2.385), (0.025, 0.02, 0.04), 8)                                  # nose, blended
    W._ell(org, (0.105, 0, 2.43), (0.02, 0.085, 0.018), 8)                                  # brow
    W._ell(org, (0.115, 0, 2.325), (0.015, 0.035, 0.012), 8)                                # lips
    W._tube(org, [(0.1, 0, 2.29), (0.11, 0, 2.17)], [0.025, 0.03], 8)                       # false beard
    # nemes: cap (face left open), wings behind the ears, lappets on the chest, queue, uraeus
    W._ell(nm, (-0.03, 0, 2.45), (0.14, 0.135, 0.14), 16)
    _hexa(nm, 2.18, 2.44, (0.07, 0.21), (0.08, 0.14), (-0.04, 0), (-0.02, 0))
    for sy in (-1, 1):
        _hexa(nm, 1.9, 2.22, (0.018, 0.05), (0.018, 0.045), (0.08, sy * 0.15), (0.07, sy * 0.14))
    _hexa(nm, 2.0, 2.3, (0.04, 0.05), (0.05, 0.08), (-0.15, 0), (-0.13, 0))
    W._tube(nm, [(0.12, 0, 2.5), (0.15, 0, 2.55), (0.14, 0, 2.6)], [0.015, 0.012, 0.009], 6)
    for bmx in (blk, org, nm):
        bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces[:])
    o1 = W.bm_to_obj(name + '_blk', blk, granite)
    bv = o1.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.02; bv.segments = 2; bv.limit_method = 'ANGLE'
    o2 = W.bm_to_obj(name + '_org', org, granite, smooth=True)
    body = W.join([o1, o2], name)
    nem = W.bm_to_obj(name + '_nemes', nm, nemes_mat, smooth=True)
    nem.parent = body
    return body, nem


def _casing_courses(m, z_thin=60.0, h0=1.25, h1=0.9, groove=0.6):
    """Tura casing joints (r5, history): the toolkit course mask in object Z gets courses of 1.25 m that
    narrow to 0.9 m above z 60 (z' = z + max(z - 60, 0) * (1.25 / 0.9 - 1)), and the joint mask is also
    fed into the bump as a shallow groove, so the fine joints catch the grazing sun on the lit west face
    as well as reading as a darker line on the shaded north face."""
    nt = m.node_tree; n = nt.nodes; L = nt.links
    div = next(nd for nd in n if nd.type == 'MATH' and nd.operation == 'DIVIDE'
               and abs(nd.inputs[1].default_value - h0) < 1e-6 and nd.inputs[0].is_linked)
    zsrc = div.inputs[0].links[0].from_socket

    def op(o, a, b):
        nd = n.new('ShaderNodeMath'); nd.operation = o
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]
    zp = op('ADD', zsrc, op('MULTIPLY', op('MAXIMUM', op('SUBTRACT', zsrc, z_thin), 0.0), h0 / h1 - 1.0))
    L.new(zp, div.inputs[0])
    # the joint mask is the factor of the colour mix whose B is the dark joint colour (depth multiply)
    jm = next(nd for nd in n if nd.type == 'MATH' and nd.operation == 'MULTIPLY'
              and nd.inputs[0].is_linked and nd.inputs[0].links[0].from_node.type == 'MATH'
              and nd.inputs[0].links[0].from_node.operation in ('MAXIMUM', 'LESS_THAN'))
    joint = jm.inputs[0].links[0].from_socket
    bp = next((nd for nd in n if nd.type == 'BUMP'), None)
    if bp is not None and bp.inputs['Height'].is_linked:
        hsrc = bp.inputs['Height'].links[0].from_socket
        L.new(op('SUBTRACT', hsrc, op('MULTIPLY', joint, groove)), bp.inputs['Height'])


def _grove_litter(trunks, coll, n_fronds=300, n_leaves=600, seed=5):
    """r6 (nature): fallen, dried palm fronds (2-3.2 m, a midrib strip with the leaflets as a ragged
    tapering blade, lying curved on the ground) and small leaf-litter cards (#6E5A3A) under the palms
    of the harbour grove, within 1.2 x the crown radius (~5 m) of each trunk. One merged mesh, two
    materials."""
    rnd = random.Random(seed)
    frond_m = W.mat('DeadFrond', '#8A7048', 0.9, var=0.25, var_scale=3, var_color='#5E4A30')
    leaf_m = W.mat('LeafLitter', '#6E5A3A', 0.95, var=0.3, var_scale=6, var_color='#4A3C28')
    bm = bmesh.new()
    pts = [t for t in trunks]
    if not pts:
        return None
    for k in range(n_fronds + n_leaves):
        tx_, ty_ = rnd.choice(pts)
        a = rnd.uniform(0, 2 * math.pi); r = 5.0 * math.sqrt(rnd.random()) * 1.2
        x0, y0 = tx_ + r * math.cos(a), ty_ + r * math.sin(a)
        yaw = rnd.uniform(0, 2 * math.pi)
        cy, sy = math.cos(yaw), math.sin(yaw)
        if k < n_fronds:
            Lf = rnd.uniform(2.0, 3.2); nseg = 6; bend = rnd.uniform(-0.25, 0.25)
            vs = []
            for i in range(nseg + 1):
                t = i / nseg
                u = Lf * t; w = (0.32 * math.sin(math.pi * min(1.0, t * 1.15)) + 0.03) * rnd.uniform(0.7, 1.1)
                lx, ly = u, bend * u * u / Lf
                for sd in (-1, 1):
                    px = lx - sd * w * (ly / max(Lf, 1e-3)); py = ly + sd * w
                    X = x0 + px * cy - py * sy; Y = y0 + px * sy + py * cy
                    vs.append(bm.verts.new((X, Y, hz(X, Y) + 0.03 + 0.04 * t)))
            for i in range(nseg):
                f = bm.faces.new((vs[2 * i], vs[2 * i + 1], vs[2 * i + 3], vs[2 * i + 2])); f.material_index = 0
        else:
            sz = rnd.uniform(0.12, 0.3)
            z0 = hz(x0, y0) + 0.015
            q = []
            for (u, v) in ((-1, -0.6), (1, -0.6), (1, 0.6), (-1, 0.6)):
                q.append(bm.verts.new((x0 + sz * (u * cy - v * sy), y0 + sz * (u * sy + v * cy), z0)))
            f = bm.faces.new(q); f.material_index = 1
    ob = W.bm_to_obj('GroveLitter', bm, frond_m, coll)
    ob.data.materials.append(leaf_m)
    return ob


def _grove_floor(m, centre=(1150.0, 60.0), radii=(125.0, 105.0), silt='#6E604A', litter='#4A3C28'):
    """r5 (nature): the floor of the irrigated grove on the harbour mound is silt and leaf litter, not pale
    dune sand. Inside an elliptical mask round the grove (object = world XY; it fades out over the outer
    quarter, and is zero everywhere else on the plateau-wide ground material, so the rest of the terrain
    is unchanged) the ground colour is mixed with silt at 60-85 % through an 8 m noise, then with a
    dark litter tint (0-85 %) through a finer (1.7 m) patchy noise. The review's #8A7A5E / #6E6444 are
    lighter than the ground's existing low-land tint here (#55652E / #4A3F2A, which renders as the 'pale
    sand' of r4 under the low sun) and measured lighter (floor patch 140/107/68 -> 162/127/92), so the
    silt and litter are darker, greyer browns."""
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = next(nd for nd in n if nd.type == 'BSDF_PRINCIPLED')
    src = p.inputs['Base Color'].links[0].from_socket
    tc = next(nd for nd in n if nd.type == 'TEX_COORD')

    def op(o, a, b=None):
        nd = n.new('ShaderNodeMath'); nd.operation = o
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    dx = op('DIVIDE', op('SUBTRACT', sep.outputs['X'], centre[0]), radii[0])
    dy = op('DIVIDE', op('SUBTRACT', sep.outputs['Y'], centre[1]), radii[1])
    d = op('SQRT', op('ADD', op('MULTIPLY', dx, dx), op('MULTIPLY', dy, dy)))
    mr = n.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0.75; mr.inputs['From Max'].default_value = 1.0   # (Cycles' smoothstep
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0         # needs min < max)
    L.new(d, mr.inputs['Value'])
    mask = mr.outputs['Result']
    out = src
    # (noise Fac clusters round 0.5, so the ranges are narrow: silt 60-85 %, litter 0-85 % in 1.7 m patches)
    for col, scale, lo, hi, a0, amt in ((silt, 1.0 / 8.0, 0.4, 0.6, 0.6, 0.85), (litter, 0.2, 0.45, 0.55, 0.0, 0.8)):
        nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
        nz.inputs['Detail'].default_value = 4
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        nm = n.new('ShaderNodeMapRange'); nm.inputs['From Min'].default_value = lo
        nm.inputs['From Max'].default_value = hi; nm.inputs['To Min'].default_value = a0
        nm.inputs['To Max'].default_value = amt
        L.new(nz.outputs['Fac'], nm.inputs['Value'])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        L.new(op('MULTIPLY', nm.outputs['Result'], mask), mx.inputs['Factor'])
        L.new(out, mx.inputs['A']); mx.inputs['B'].default_value = W.hexc(col)
        out = mx.outputs['Result']
    L.new(out, p.inputs['Base Color'])
    # damp, matted silt has almost no sheen: the r4 'pale sand' look is mostly the grazing specular of
    # the plateau sand toward the low sun (contre-jour), so the grove floor drops it (0.3 -> 0.04)
    # r6: the r5 drop to 0.04 did nothing visible: with Principled v2 any IOR level above 0 keeps the
    # Fresnel rise toward grazing, and from the 3 m crane start the floor is seen at 3-10 deg, so the
    # 'pale sand' was a grazing sheen of the bright sky (a pure-red test albedo rendered 203/108/73,
    # with the level at 0 181/23/0). The grove floor now has no specular at all (level 0 at mask 1).
    L.new(op('SUBTRACT', 0.3, op('MULTIPLY', mask, 0.3)), p.inputs['Specular IOR Level'])


def build(quality):
    W.reset(seed=11)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.075, sun_strength=6.8, aerosol=2.0, air=1.1,
          ground_color='#A88A5E', sun_kelvin=3700)
    W.set_fog(**FOG_DAY)

    # ---------------- materials ----------------
    casing = W.mat('TuraCasing', '#EDE4D0', rough=0.3, spec=0.45, var=0.04, var_scale=0.08,
                   courses=dict(h=1.25, w=0.025, depth=0.3, vjoint=2.1, block_var=0.05), bump=0.15, bump_scale=3)
    _casing_courses(casing)
    tip = W.mat('Pyramidion', '#F0E6CE', rough=0.12, spec=0.7, metal=0.0)
    queen_casing = W.mat('QueenCasing', '#E9E0CB', rough=0.35, var=0.04, var_scale=0.1,
                         courses=dict(h=1.0, w=0.025, depth=0.14, vjoint=2.0, block_var=0.05), bump=0.1)
    pavement = W.mat('Pavement', '#E1D8C2', rough=0.45, var=0.05, var_scale=0.2,
                     courses=dict(h=1e6, w=0, depth=0), bump=0.05)
    mastaba = W.mat('Mastaba', '#DED4BD', rough=0.7, var=0.06, var_scale=0.05, dirt=0.25, dirt_color='#B9A98C')
    mudbrick = W.mat('Mudbrick', '#8A6A4A', rough=0.95, var=0.12, var_scale=0.3,
                     courses=dict(h=0.18, w=0.015, depth=0.15, vjoint=0.38))
    granite = W.mat('RedGranite', '#9C5A4E', rough=0.3, var=0.25, var_scale=40, var_color='#3E2C28')
    statue_granite = W.mat('StatueGranite', '#8A4A3C', rough=0.4, spec=0.3, var=0.5, var_scale=45, var_color='#2E201C')
    # nemes: the same granite with the carved horizontal stripes of the headcloth
    nemes_m = W.mat('StatueNemes', '#8A4A3C', rough=0.4, spec=0.3, var=0.5, var_scale=45, var_color='#2E201C',
                    courses=dict(h=0.045, w=0.02, depth=0.75, vjoint=1e6))
    basalt = W.mat('Basalt', '#3A3A38', rough=0.4, var=0.1, var_scale=3)
    wall_l = W.mat('EnclosureWall', '#D8CDB6', rough=0.75, var=0.06, var_scale=0.1, dirt=0.2)
    ground = W.mat_ground('Plateau', ['#D2B286', '#BC9C6E', '#A48860'], scale=0.006, detail_scale=0.12,
                          slope_rock='#B08E64', bump=0.25, bump_scale=0.8,
                          low=(-35.5, -33.0, '#55652E', '#4A3F2A'))
    _grove_floor(ground)
    # inundation water carried red-brown silt
    water = W.mat_water('NileFlood', color='#4E3A28', rough=0.09, wave_scale=0.35, wave_strength=0.45,
                        anim_speed=0.01)
    wood = W.mat('Wood', '#6B4A2E', 0.7, var=0.2, var_scale=6)
    linen = W.mat('Linen', '#ECE6D6', 0.85, translucent=0.2)
    rope = W.mat('Rope', '#8A7550', 0.9)
    palm_trunk = W.mat('PalmTrunk', '#6E5A44', 0.9, bump=0.4, bump_scale=20)
    palm_leaf = W.mat_leaf('PalmLeaf', '#5B6B34', 0.35, var_color='#7A7F3E')
    dom_leaf = W.mat_leaf('DomLeaf', '#6C7638', 0.3, var_color='#8C8A4A')
    tree_bark = W.mat('Bark', '#5A4A3A', 0.9)
    syc_leaf = W.mat_leaf('SycLeaf', '#4A5E2C', 0.3, var_color='#647A35')
    acacia_leaf = W.mat_leaf('AcaciaLeaf', '#6B7A3A', 0.3, var_color='#8A8C4B')
    papyrus = W.mat_leaf('Papyrus', '#5E7A30', 0.1, var_color='#7E9440')
    reed_m = W.mat_leaf('Reed', '#7A8A45', 0.4, var_color='#9A9A55')
    jar_m = W.mat('JarClay', '#9A5A38', 0.8, var=0.1, var_scale=8)
    water_pour = W.mat('PourWater', '#B8B6A8', rough=0.05, spec=0.6, translucent=0.5)
    wet_m = W.mat('WetSand', '#7E6446', 0.6)

    # ---------------- terrain & water ----------------
    W.terrain('Terrain', height_fn, half_extent=26000, n=760, center=(400, 0), mat=ground, core=0.07, power=2.8)
    W.water_plane('Flood', 60000, WATER_Z, water, loc=(29000, 0))

    # ---------------- the pyramid ----------------
    t = PYR_TIP_H / SLOPE
    W.pyramid('GreatPyramid', BASE, HEIGHT, mat=casing, apex_cut=t)
    W.pyramid('Pyramidion', 2 * t, PYR_TIP_H, loc=(0, 0, HEIGHT - PYR_TIP_H), mat=tip)
    W.box('Pavement', (BASE + 20.4, BASE + 20.4, 0.55), (0, 0, -0.2), pavement)

    # enclosure wall (inner half-width 150), open on the east for the mortuary temple
    hollow_rect('Enclosure', 0, 0, 300, 300, 3.15, 8.0, -0.3, wall_l, gaps=[('E', -27, 27)])

    # mortuary temple abutting the east face: court ringed by granite pillars, basalt floor
    tx = HALF + 10.2 + 20
    hollow_rect('MortTemple', tx + 2, 0, 36, 48, 2.2, 7.0, -0.3, wall_l, gaps=[('W', -3, 3), ('E', -2.5, 2.5)])
    W.box('MT_floor', (36, 48, 0.4), (tx + 2, 0, -0.1), basalt)
    for i in range(10):
        for side in (-1, 1):
            W.box('MT_pillar', (1.05, 1.05, 6.2), (tx + 2 - 15 + i * 3.3, side * 21, 3.0), granite)
    for j in range(7):
        for side in (-1, 1):
            W.box('MT_pillarE', (1.05, 1.05, 6.2), (tx + 2 + side * 15, -15 + j * 5, 3.0), granite)
    W.box('MT_roofN', (36, 6, 0.8), (tx + 2, 21.5, 7.0), wall_l)
    W.box('MT_roofS', (36, 6, 0.8), (tx + 2, -21.5, 7.0), wall_l)

    # causeway: on a raised embankment from the temple gate, down the escarpment to the valley temple.
    # Built from short segments that follow the ground (+1.2 m), never buried in the plateau.
    cpath = [(tx + 22, 0.0), (330, -9.0), (480, -18.0), (560, -24.0), (640, -32.0), (720, -40.0), (800, -50.0)]
    pts = []
    for (x0, y0), (x1, y1) in zip(cpath[:-1], cpath[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 40))
        for k in range(n):
            u = k / n
            pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
    pts.append(cpath[-1])
    zs = []
    for (x, y) in pts:
        zs.append(max(hz(x, y), WATER_Z + 2.6) + 1.2)
    zs[0] = 0.0
    for k in range(1, len(zs)):           # never rises going down to the valley
        zs[k] = min(zs[k], zs[k - 1])
    for k in range(len(pts) - 1):
        a = (pts[k][0], pts[k][1], zs[k]); b = (pts[k + 1][0], pts[k + 1][1], zs[k + 1])
        # overlap segments slightly so bends stay closed
        da = Vector(b) - Vector(a); ext = da.normalized() * 1.5
        segment_wall('Causeway%d' % k, tuple(Vector(a) - ext * (1 if k else 0)), tuple(Vector(b) + ext), 18, 6.0, wall_l)
    # valley temple on a quay at the edge of the harbour basin
    W.battered_box('ValleyTemple', 46, 46, 11, 84, (826, -52, -38.2), wall_l)
    W.box('VT_quay', (90, 130, 3), (830, -50, -39.0), W.mat('Quay', '#CDBFA3', 0.8, var=0.08, var_scale=0.2))
    for i in range(6):
        W.box('VT_door_pillar', (1.4, 1.4, 6), (849.5, -60 + i * 3.5, -34.0), granite)

    # queens' pyramids G1a-c (separate, in a N-S row with ~10 m gaps) and cult pyramid G1d
    for i, (y, b) in enumerate([(-52, 49.0), (-110, 47.0), (-168, 46.0)]):
        W.pyramid('Queen%d' % i, b, b / 2 * SLOPE * 0.98, loc=(190, y, -0.2), mat=queen_casing)
        W.box('QueenChapel%d' % i, (8, 12, 4), (190 + b / 2 + 5, y, 1.7), wall_l)
    W.pyramid('CultPyramid', 21.75, 21.75 / 2 * SLOPE, loc=(138, -138, -0.2), mat=queen_casing)

    # boat pits: two sealed rectangular pits south (covered by limestone slabs), boat-shaped pits east
    for x in (-40, 40):
        for k in range(14):
            W.box('BoatPitSlab', (2.15, 3.0, 0.5), (x - 15 + k * 2.2, -HALF - 10.2 - 8, 0.05), pavement)
    for (bx, by, ang) in [(tx + 2, 40, 0.0), (tx + 2, -40, 0.0), (330, -32, -0.05)]:
        bm = bmesh.new()
        pp = []
        for k in range(24):
            th = 2 * math.pi * k / 24
            pp.append(bm.verts.new((25 * math.cos(th), 4.5 * math.sin(th) * abs(math.cos(th)) ** 0.2, 0.0)))
        bm.faces.new(pp)
        o = W.bm_to_obj('BoatPit', bm, basalt, loc=(bx, by, 0.12 if bx < 300 else hz(bx, by) + 0.12))
        o.rotation_euler = (0, 0, ang)

    # mastaba fields (West Field grid and East Field twin mastabas), long axis N-S
    rnd = random.Random(5)
    for gx in range(7):
        for gy in range(9):
            x = -215 - gx * 46 + rnd.uniform(-3, 3)
            y = -40 + gy * 33 + rnd.uniform(-2, 2)
            lx = rnd.uniform(12, 20); ly = rnd.uniform(22, 30); h = rnd.uniform(5, 7)
            if rnd.random() < 0.12:
                continue
            zz = hz(x, y) - 0.3
            W.battered_box('MastabaW', lx, ly, h, 76, (x, y, zz), mastaba)
            W.box('MastabaNiche', (0.3, 1.2, 2.4), (x + lx / 2 - 0.55, y - ly * 0.3, zz + 1.4), basalt)
            W.box('MastabaChapel', (4.0, 6.0, 3.0), (x + lx / 2 + 1.6, y - ly * 0.3, zz + 1.5), mudbrick)
    for gx in range(3):
        for gy in range(5):
            x = 240 + gx * 52; y = -60 - gy * 40
            W.battered_box('MastabaE', 20, 32, 6, 76, (x, y, hz(x, y) - 0.3), mastaba)
            W.battered_box('MastabaE2', 20, 32, 6, 76, (x + 22, y, hz(x + 22, y) - 0.3), mastaba)

    # quarry: a rectangular terraced pit, three benches of fresh-cut faces with block joints, a floor
    # being worked in a grid of half-cut blocks, spoil heaps on the rim, a ramp out at the north end
    qface = W.mat('QuarryFace', '#E0CFAB', 0.8, var=0.1, var_scale=0.6, var_color='#B89E74',
                  courses=dict(h=1.1, w=0.05, depth=0.25, vjoint=1.7, block_var=0.08), bump=0.2, bump_scale=4)
    blk_m = W.mat('QuarryBlock', '#D8C59E', 0.85, var=0.12, var_scale=1.2)
    # benches: each side built from ~12 m segments whose inner (cut) edge wanders +-0.6 m, so the faces
    # read as worked back unevenly rather than machined
    qj = random.Random(77)
    q_faces = []                                                 # r6: x-running cut faces (for the face workers)
    for kq in range(3):
        top = -QSTEP * kq + (0.15 if kq == 0 else 0.0)
        ox_, oy_ = QAX - QW * kq, QAY - QW * kq
        ix_, iy_ = ox_ - QW, oy_ - QW
        hgt = top + 17.5
        base_ = -QSTEP * (kq + 1)

        def lifts(top_, qj=qj):
            """r6 (structure): the face is cut back in ~1.1 m lifts, each set back 0.3 m (+-0.08) from the
            one below, so it reads as quarried bedrock, not a masonry wall: (height, protrusion) boxes."""
            H = top_ - base_
            out = []
            for L_ in (1, 2, 3):
                h_ = H - L_ * H / 4.0 + qj.uniform(-0.12, 0.12)
                out.append((h_, 0.3 * L_ + qj.uniform(-0.08, 0.08)))
            return out
        for sgn in (-1, 1):
            n_ = max(1, int(round(2 * ox_ / 12.0)))
            for k in range(n_):                                  # x-running sides (full length, corners)
                x0, x1 = QX - ox_ + 2 * ox_ * k / n_, QX - ox_ + 2 * ox_ * (k + 1) / n_
                inner = iy_ + qj.uniform(-0.6, 0.6)
                W.box('QBench%d' % kq, (x1 - x0 + 0.02, oy_ + 0.5 - inner, hgt),
                      ((x0 + x1) / 2, QY + sgn * (inner + oy_ + 0.5) / 2, top - hgt / 2), qface)
                lf_ = lifts(top)
                q_faces.append((kq, sgn, x0, x1, inner, max(d_ for _h, d_ in lf_)))
                for (h_, d_) in lf_:                             # r6: stepped lifts at the face foot
                    W.box('QLift%d' % kq, (x1 - x0 + 0.02, d_ + 0.4, h_),
                          ((x0 + x1) / 2, QY + sgn * (inner - d_ / 2 + 0.2), base_ + h_ / 2), qface)
            n_ = max(1, int(round(2 * iy_ / 12.0)))
            for k in range(n_):                                  # y-running sides
                # (r6: run 1.6 m past the corners, so no slit opens where an x side's face wanders back)
                y0, y1 = QY - iy_ - 1.6 + (2 * iy_ + 3.2) * k / n_, QY - iy_ - 1.6 + (2 * iy_ + 3.2) * (k + 1) / n_
                inner = ix_ + qj.uniform(-0.3, 0.3)          # r6: +-0.3 (the deeper offsets left black shaded slots in shot 4)
                W.box('QBench%d' % kq, (ox_ + 0.5 - inner, y1 - y0 + 0.02, hgt),
                      (QX + sgn * (inner + ox_ + 0.5) / 2, (y0 + y1) / 2, top - hgt / 2), qface)
                for (h_, d_) in lifts(top):
                    W.box('QLift%d' % kq, (d_ + 0.4, y1 - y0 + 0.02, h_),
                          (QX + sgn * (inner - d_ / 2 + 0.2), (y0 + y1) / 2, base_ + h_ / 2), qface)
    fx, fy = QAX - 3 * QW, QAY - 3 * QW
    # channel-cut block grids across the floor at different stages: half-cut (0.55 m) and deep-channelled
    # (1.1 m) grids, and the open low floor where whole grids have already been levered out and dragged off
    QFZ = -QSTEP * 3
    QGRID_A = (QX - fx + 4, QY - fy + 4, 10, 4)               # near the camera of shot 4 (workers)
    QGRIDS = [QGRID_A, (-5.0, -336.0, 8, 4), (14.0, -325.0, 6, 4), (28.0, -346.0, 6, 4), (84.0, -350.0, 6, 4),
              (100.0, -330.0, 6, 4), (40.0, -326.0, 6, 4)]
    # r6 (structure): every grid is cut into a raised, still-uncut bench (QBench_*) whose top is flush with
    # the block tops, so the blocks read as stone still bound to the bedrock and the only openings are the
    # 0.6-0.7 m channels (and the sockets of blocks already lifted out). One depth per grid.
    QGRID_H = [0.55, 0.55, 1.1, 0.55, 1.1, 0.55, 1.1]
    QCH = 0.65                                                 # channel width round the outer blocks
    QRING = 2.8                                                # width of the uncut bench round each grid
    QSOCKETS = {(0, 2, 1), (0, 5, 2), (0, 7, 0), (1, 3, 2)}    # blocks already levered out: empty sockets
    # r5: the channels are trenched 0.1 m below the low floor, with a rough pecked bottom (+-0.05 m noise);
    # the floor is a 0.5 m grid mesh (QFloorTop) on a box sunk under it
    foots = [(gx_ - 0.95 - QCH, gx_ + (ni - 1) * 2.6 + 0.95 + QCH, gy_ - 0.65 - QCH, gy_ + (nj - 1) * 2.0 + 0.65 + QCH)
             for (gx_, gy_, ni, nj) in QGRIDS]

    def rect_sub(r, holes):
        """Axis-aligned rectangle r minus the rectangles in holes -> list of disjoint rectangles."""
        out = [r]
        for h in holes:
            nxt = []
            for (x0, x1, y0, y1) in out:
                if h[0] >= x1 or h[1] <= x0 or h[2] >= y1 or h[3] <= y0:
                    nxt.append((x0, x1, y0, y1)); continue
                if h[0] > x0: nxt.append((x0, h[0], y0, y1))
                if h[1] < x1: nxt.append((h[1], x1, y0, y1))
                cx0, cx1 = max(x0, h[0]), min(x1, h[1])
                if h[2] > y0: nxt.append((cx0, cx1, y0, h[2]))
                if h[3] < y1: nxt.append((cx0, cx1, h[3], y1))
            out = [q for q in nxt if q[1] - q[0] > 0.05 and q[3] - q[2] > 0.05]
        return out
    # the uncut bench round each grid: a QRING-wide frame, clipped to the floor, never over another grid's
    # channels or an earlier frame (no coplanar overlaps)
    q_bench = []                                               # (x0, x1, y0, y1, top)
    placed = []
    fl = (QX - fx + 0.3, QX + fx - 0.3, QY - fy + 0.3, QY + fy - 0.3)
    for gi, (x0, x1, y0, y1) in enumerate(foots):
        top = QFZ + QGRID_H[gi]
        frame = [(x0 - QRING, x1 + QRING, y0 - QRING, y0), (x0 - QRING, x1 + QRING, y1, y1 + QRING),
                 (x0 - QRING, x0, y0, y1), (x1, x1 + QRING, y0, y1)]
        for r in frame:
            r = (max(r[0], fl[0]), min(r[1], fl[1]), max(r[2], fl[2]), min(r[3], fl[3]))
            if r[1] <= r[0] or r[3] <= r[2]:
                continue
            for q in rect_sub(r, foots + placed):
                q_bench.append(q + (top,))
                placed.append(q)

    def qground_z(x, y):
        """Walking height on the quarry floor: bench top inside a bench frame, else the (trenched) floor."""
        for (x0, x1, y0, y1, top) in q_bench:
            if x0 <= x <= x1 and y0 <= y <= y1:
                return top
        return float(qfloor_z([x], [y])[0])

    def in_foot(x, y, pad=0.0):
        return any(x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad for (x0, x1, y0, y1) in foots)

    def qfloor_z(X, Y):
        X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
        m = np.zeros_like(X)
        for (x0, x1, y0, y1) in foots:
            mx_ = np.clip(np.minimum(X - x0, x1 - X) / 0.15, 0, 1)
            my_ = np.clip(np.minimum(Y - y0, y1 - Y) / 0.15, 0, 1)
            m = np.maximum(m, mx_ * my_)
        rough = 0.05 * W.fbm(X, Y, 1.6, 3, seed=23)
        return QFZ + m * (-0.1 + rough)
    W.box('QFloor', (2 * fx, 2 * fy, 4.4), (QX, QY, QFZ - 0.2 - 2.2), qface)
    nfx, nfy = int(2 * fx / 0.5), int(2 * fy / 0.5)
    gxs = np.linspace(QX - fx, QX + fx, nfx + 1); gys = np.linspace(QY - fy, QY + fy, nfy + 1)
    GX, GY = np.meshgrid(gxs, gys)
    GZ = qfloor_z(GX, GY)
    verts = np.stack([GX.ravel() - QX, GY.ravel() - QY, GZ.ravel() - QFZ], 1)
    idx = np.arange(GX.size).reshape(GX.shape)
    faces = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
    W.obj_from_mesh('QFloorTop', [tuple(v) for v in verts], [tuple(f) for f in faces], qface, loc=(QX, QY, QFZ))
    # the bench frames: bedrock slabs from under the floor up to block-top height, sides pecked (bevel 4 cm)
    for k, (x0, x1, y0, y1, top) in enumerate(q_bench):
        W.box('QBench_%d' % k, (x1 - x0, y1 - y0, top - QFZ + 0.3), ((x0 + x1) / 2, (y0 + y1) / 2, (top + QFZ - 0.3) / 2),
              blk_m, bevel=0.04)
    # half-cut blocks: sizes vary +-12 %, edges bevelled 3 cm, each runs 0.12 m down into the trench floor
    qv = random.Random(78)
    q_blocks = []
    for gi, (gx_, gy_, ni, nj) in enumerate(QGRIDS):
        hb = QGRID_H[gi]
        for i in range(ni):
            for j in range(nj):
                r_ = qj.random()
                sx_ = 1.9 * (1 + qv.uniform(-0.12, 0.12)); sy_ = 1.3 * (1 + qv.uniform(-0.12, 0.12))
                if (gi, i, j) in QSOCKETS or (gi > 1 and r_ < 0.2):
                    continue                                    # already extracted: an empty socket
                bx_, by_ = gx_ + i * 2.6, gy_ + j * 2.0
                W.box('QCut', (sx_, sy_, hb + 0.12), (bx_, by_, QFZ + (hb - 0.12) / 2), blk_m, bevel=0.03)
                q_blocks.append((gi, i, j, bx_, by_, hb, sx_, sy_))
                # a few corner blocks are channelled on two sides only: their outer channels are not cut
                # yet, so they are still joined to the bench on those sides
                if (gi, i, j) in ((0, ni - 1, nj - 1), (1, ni - 1, nj - 1), (6, ni - 1, 0)):
                    sgy = 1 if j == nj - 1 else -1
                    fx0, fx1, fy0, fy1 = foots[gi]
                    ye = fy1 if sgy > 0 else fy0
                    yf = by_ + sgy * sy_ / 2
                    W.box('QBed', (fx1 - (bx_ + sx_ / 2) + 0.02, sy_, hb + 0.2),
                          ((fx1 + bx_ + sx_ / 2) / 2, by_, QFZ + hb / 2 - 0.1), blk_m)
                    W.box('QBed', (fx1 - (bx_ - sx_ / 2) + 0.02, abs(ye - yf) + 0.02, hb + 0.2),
                          ((fx1 + bx_ - sx_ / 2) / 2, (ye + yf) / 2, QFZ + hb / 2 - 0.1), blk_m)
    for _ in range(40):
        rnd.random()                                            # keep the old random stream for what follows
    # warm bounce from the sunlit west-facing faces into the shaded floor (camera-invisible fill)
    bl = bpy.data.lights.new('QuarryBounce', 'AREA')
    bl.shape = 'RECTANGLE'; bl.size = 60.0; bl.size_y = 20.0; bl.energy = 2000.0
    bl.color = (1.0, 0.72, 0.48)                                    # ~3500 K
    blo = bpy.data.objects.new('QuarryBounce', bl); W.link(blo, W.coll('Lights'))
    blo.location = (QX + fx - 1.0, QY, QFZ + 8.0)
    blo.rotation_euler = (0, math.pi / 2 - 0.35, 0)                  # emits toward -X (west), a little down
    blo.visible_camera = False
    # one bench face (south side of the floor) left part-cut in a stepped profile
    for k in range(14):
        xk = 28.0 + k * 1.75
        W.box('QStep', (1.7, 2.0, 1.1), (xk, QY - fy + 1.0, QFZ + 0.55), qface)
        if k < 10:
            W.box('QStep', (1.7, 1.0, 1.1), (xk + 0.4, QY - fy + 0.5, QFZ + 1.65), qface)
    for i in range(30):
        kq = rnd.randrange(0, 3)
        side = rnd.random()
        if side < 0.5:
            x = QX + rnd.uniform(-1, 1) * (QAX - QW * kq - 4); y = QY + rnd.choice([-1, 1]) * (QAY - QW * kq - rnd.uniform(3, 11))
        else:
            x = QX + rnd.choice([-1, 1]) * (QAX - QW * kq - rnd.uniform(3, 11)); y = QY + rnd.uniform(-1, 1) * (QAY - QW * kq - 4)
        W.box('QBlock', (rnd.uniform(1.2, 2.2), rnd.uniform(1.0, 1.6), rnd.uniform(0.8, 1.2)),
              (x, y, -QSTEP * kq + (0.15 if kq == 0 else 0) + 0.5), blk_m, rot=(0, 0, rnd.uniform(-0.3, 0.3)))
    # ramp from the floor up the north end
    ramp_len = 3 * QSTEP / math.tan(math.radians(13))
    W.box('QRamp', (8.0, ramp_len, 2.0), (QX + 30, QY + QAY - ramp_len * math.cos(math.radians(13)) / 2, -QSTEP * 1.5 - 1.0),
          W.mat('RampRubble', '#BFA57E', 0.95, var=0.15, var_scale=2), rot=(math.radians(13), 0, 0))
    for i in range(12):
        a = rnd.uniform(0, 2 * math.pi)
        x = QX + math.cos(a) * (QAX + 30); y = QY + math.sin(a) * (QAY + 28)
        if y > QY + 40 or road_dist(x, y) < 32:
            continue
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co.x *= rnd.uniform(12, 20); v.co.y *= rnd.uniform(8, 14); v.co.z *= rnd.uniform(3, 5)
        W.bm_to_obj('Spoil', bm, ground, loc=(x, y, hz(x, y) - 1.0), smooth=True)

    # workers' town (Heit el-Ghurab) low mudbrick blocks to the SSE at the plateau foot
    for i in range(70):
        x = 640 + rnd.uniform(0, 260); y = -1300 + rnd.uniform(-240, 240)
        z = hz(x, y)
        if z < WATER_Z + 0.4:
            continue
        W.box('TownHouse', (rnd.uniform(6, 14), rnd.uniform(6, 16), rnd.uniform(2.5, 3.5)), (x, y, z + 1.0), mudbrick)
    W.box('WallOfCrow', (10, 200, 10), (560, -1180, hz(560, -1180) + 3), W.mat('Crow', '#BFA780', 0.9, var=0.1))

    # ---------------- vegetation on the valley edge, dikes and mounds ----------------
    date_p = [W.make_palm('DatePalm%d' % i, height=random.uniform(10, 14), kind='date', seed=i, season='fruit',
                          skirt=(i == 1), offshoots=2 if i == 0 else 0, mats=(palm_trunk, palm_leaf)) for i in range(2)]
    dom_p = [W.make_palm('DomPalm%d' % i, height=random.uniform(9, 12), kind='dom', seed=10 + i,
                         mats=(palm_trunk, dom_leaf)) for i in range(3)]
    syc = [W.make_tree('Sycomore%d' % i, height=random.uniform(9, 11), crown_r=6.0, kind='sycomore_fig', seed=20 + i,
                       trunk_r=0.7, crown_flat=0.75, mats=(tree_bark, syc_leaf), card_density=1.2, disp=0.5,
                       crown='lobed', leaf_shape='lobed') for i in range(2)]
    aca = [W.make_tree('Acacia%d' % i, height=7, crown_r=4.5, kind='acacia', seed=30 + i, mats=(tree_bark, acacia_leaf),
                       card_density=1.0, disp=0.6, crown='lobed') for i in range(2)]
    # far versions (solid irregular crown masses) for the scatter beyond ~450 m of any camera
    # r5 (nature): the far crowns read as glossy green balls (shot 1 far bank). A matte dark leaf
    # (#3E4A26, roughness 0.8, no cards so no translucency), a ragged 0.25 R displacement and a
    # flattened umbrella crown (x0.6 in height, bole lengthened) for the sycomores
    far_leaf = W.mat('FarLeaf', '#3E4A26', rough=0.8, spec=0.2, var=0.35, var_scale=0.4, var_color='#56602F')
    far_leaf_a = W.mat('FarLeafAcacia', '#4E5A2C', rough=0.8, spec=0.2, var=0.35, var_scale=0.4, var_color='#66703A')
    syc_far = [W.make_tree('SycomoreFar%d' % i, height=10, crown_r=6.0, kind='sycomore_fig', seed=20 + i, trunk_r=0.7,
                           mats=(tree_bark, far_leaf), far_lod=True) for i in range(2)]
    aca_far = [W.make_tree('AcaciaFar%d' % i, height=7, crown_r=4.5, kind='acacia', seed=30 + i,
                           mats=(tree_bark, far_leaf_a), far_lod=True) for i in range(2)]
    for k, o in enumerate(syc_far + aca_far):
        R_, H_ = (6.0, 10.0) if k < 2 else (4.5, 7.0)
        if k < 2:
            zt = max(v.co.z for v in o.data.vertices)
            zcut = 0.3 * H_
            for v in o.data.vertices:
                if v.co.z > zcut:
                    v.co.z = zt - (zt - v.co.z) * 0.6
        tex = bpy.data.textures.new(o.name + '_rag', 'CLOUDS'); tex.noise_scale = 0.25 * R_
        tex.noise_depth = 3
        sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
        dm = o.modifiers.new('rag', 'DISPLACE'); dm.texture = tex; dm.strength = 1.2; dm.mid_level = 0.5
        W.apply_modifiers(o)
    pap = [W.make_reeds('Papyrus%d' % i, n=70, radius=2.0, height=3.2, mat=papyrus, seed=40 + i, kind='papyrus', rays=120)
           for i in range(2)]
    reed_plume = W.mat_leaf('ReedPlume', '#B49A6A', 0.6, var_color='#9C8258')
    reeds = [W.make_reeds('Reeds%d' % i, n=50, radius=2.3, height=2.4, mat=reed_m, seed=50 + i, plume_mat=reed_plume)
             for i in range(2)]
    templates = date_p + dom_p + syc + aca + syc_far + aca_far + pap + reeds
    for o in templates:
        W.hide_template(o)
    trees = dom_p * 3 + syc + aca + date_p  # dom palms dominate; date palms sparse
    veg = W.coll('Vegetation')
    crane0 = Vector((1205, 95))
    # r6 (light): a camera-invisible front fill from behind the shot-2 crane start, aimed WSW along the
    # view, so the backlit sycomore and acacia crowns and boles of the opening frames do not crush (r5:
    # 6.2 / 6.7 % of pixels < 8). Exposure cannot do it: the hazy sky beside the crowns already sits at
    # ~245. ~7 kW over 24 x 12 m gives ~0.6-0.9 W/m2 at 40-50 m (sun 6.8), i.e. a skylight-level lift.
    gf = bpy.data.lights.new('GroveFill', 'AREA')
    gf.shape = 'RECTANGLE'; gf.size = 24.0; gf.size_y = 12.0; gf.energy = 7000.0
    gf.color = (1.0, 0.93, 0.84)
    gfo = bpy.data.objects.new('GroveFill', gf); W.link(gfo, W.coll('Lights'))
    gfo.location = (1222.0, 104.0, WATER_Z + 9.0)
    _d = Vector((900 - 1222.0, -30 - 104.0, -4.0)).normalized()
    gfo.rotation_euler = _d.to_track_quat('-Z', 'Y').to_euler()
    gfo.visible_camera = False
    gfo.visible_glossy = False

    def on_land_near_water(rnd):
        for _ in range(60):
            x = rnd.uniform(700, 6000) if rnd.random() < 0.7 else rnd.uniform(700, 1700)
            y = rnd.uniform(-3500, 3500)
            z = hz(x, y)
            if WATER_Z + 0.25 < z < WATER_Z + 6.0:
                return x, y
        return 20000, 20000

    def keep_clear(x, y):     # no trees on the causeway, quay, or in the crane's opening frame
        if (Vector((x, y)) - crane0).length < 45:
            return True
        return 760 < x < 900 and -130 < y < 40
    NEAR_R = 450.0

    def near_cam(x, y):
        return (Vector((x, y)) - crane0).length < NEAR_R
    W.scatter(dom_p * 3 + syc_far + aca_far + date_p, 2000, on_land_near_water, height_fn, seed=3, scale=(0.8, 1.2),
              collection=veg, mode='cluster', cluster_sigma=30.0, avoid_fn=lambda x, y: keep_clear(x, y) or near_cam(x, y))

    def near_land(rnd):
        for _ in range(80):
            a_ = rnd.uniform(0, 2 * math.pi); r_ = NEAR_R * math.sqrt(rnd.random())
            x, y = crane0.x + r_ * math.cos(a_), crane0.y + r_ * math.sin(a_)
            if WATER_Z + 0.25 < hz(x, y) < WATER_Z + 6.0:
                return x, y
        return 20000, 20000
    W.scatter(trees, 60, near_land, height_fn, seed=13, scale=(0.8, 1.2), collection=veg,
              mode='cluster', cluster_sigma=30.0, avoid_fn=lambda x, y: keep_clear(x, y) or not near_cam(x, y))

    def shoreline(rnd):
        for _ in range(80):
            x = rnd.uniform(720, 3000); y = rnd.uniform(-2500, 2500)
            z = hz(x, y)
            if WATER_Z - 0.8 < z < WATER_Z + 0.5:
                return x, y
        return 20000, 20000
    W.scatter(pap + reeds, 700, shoreline, height_fn, seed=4, scale=(0.8, 1.3), collection=veg, mode='cluster',
              cluster_sigma=12.0)
    # the hero grove for the harbour crane shot: palms only (dom and date)
    grnd = random.Random(21)
    grove_trunks = []
    for i in range(24):
        x = 1120 + grnd.uniform(-60, 80); y = 70 + grnd.uniform(-60, 60)
        if (Vector((x, y)) - crane0).length < 9:
            continue
        z = hz(x, y)
        if z > WATER_Z + 0.3:
            W.instance(grnd.choice(dom_p + date_p), (x, y, z - 0.1), (0, 0, grnd.uniform(0, 6.3)), grnd.uniform(0.9, 1.15), veg)
            grove_trunks.append((x, y))

    # r6 (nature): from the top of the crane the grove it rose through is below frame and the palms seen
    # at the lower right (the dry bank strip at the escarpment foot, x 775-815) were a thin scatter that
    # read as trees standing in water: a block of date and doum palms at ~7 m spacing on that strip
    gb = 0
    for ix_ in range(7):
        for iy_ in range(21):
            x = 772 + ix_ * 7.0 + grnd.uniform(-2.2, 2.2); y = 45 + iy_ * 7.0 + grnd.uniform(-2.2, 2.2)
            z = hz(x, y)
            if z > WATER_Z + 0.35 and not keep_clear(x, y) and grnd.random() < 0.8:
                W.instance(grnd.choice(dom_p + date_p), (x, y, z - 0.1), (0, 0, grnd.uniform(0, 6.3)),
                           grnd.uniform(0.85, 1.15), veg)
                gb += 1
    print('r6 bank palms', gb)

    def grove_floor(rnd):
        for _ in range(40):
            x = 1150 + rnd.uniform(-110, 90); y = 60 + rnd.uniform(-90, 90)
            if hz(x, y) > WATER_Z + 0.4:
                return x, y
        return 20000, 20000
    W.scatter_herbs(1500, grove_floor, height_fn, seed=12, collection=veg, kinds=('tuft', 'halfa', 'halfa', 'dry'),
                    cluster_sigma=3.0)
    _grove_litter(grove_trunks, veg)

    # fallen limestone along the escarpment
    rock_m = W.mat('Rock', '#B39169', 0.9, var=0.2, var_scale=1.5, bump=0.5, bump_scale=4)
    rocks = []
    for i in range(4):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co *= 1 + 0.3 * random.uniform(-1, 1)
            v.co.z *= 0.6
        r = W.bm_to_obj('RockT%d' % i, bm, rock_m); W.hide_template(r); rocks.append(r)

    def escarp(rnd):
        for _ in range(60):
            x = rnd.uniform(520, 860); y = rnd.uniform(-1500, 1500)
            z = hz(x, y)
            if -36 < z < -2:
                return x, y
        return 30000, 30000
    W.scatter(rocks, 900, escarp, height_fn, seed=9, scale=(0.6, 3.0), collection=W.coll('Rocks'))

    # ---------------- boats ----------------
    boats = W.coll('Boats')
    mc = {}
    skins = ['#8D5A3B', '#6E4428', '#A86F4C', '#7A4E33', '#5C3923', '#9A6A4A', '#B0805C', '#80553C', '#674030']
    whites = ['#EDE8DA', '#E3DAC4', '#F3EFE4', '#D9CFB6', '#E8DEC6', '#CFC3A8']
    BL = 26.0
    barge = W.make_boat('StoneBarge', 'egypt_barge', BL, mats=dict(wood=wood, sail=linen, rope=rope), cargo='#E9E1CF',
                        sail=False, collection=boats)
    # downstream (north-west, with the flood current) under oars; mast and sail struck and stowed
    head1 = math.radians(112)
    B0 = Vector((2300, -175, WATER_Z)); bdir = Vector((math.cos(head1), math.sin(head1), 0))
    B_SPEED = 1.7
    barge.rotation_euler = (0, 0, head1)
    barge.location = B0; barge.keyframe_insert('location', frame=1)
    barge.location = B0 + bdir * B_SPEED * 12; barge.keyframe_insert('location', frame=1 + 12 * 24)
    W._linear_fcurves(barge)
    beam = BL * 0.22; dep = BL * 0.07
    gun_z = -dep * 0.55 + dep + 0.05            # gunwale height above the waterline
    deck_z = gun_z - 0.55
    # lowered bipod mast on a crutch, sail furled along it
    bm = bmesh.new()
    for sy in (-0.35, 0.35):
        W._tube(bm, [(-11.0, sy, deck_z + 2.6), (8.5, sy * 0.3, deck_z + 2.3)], [0.09, 0.07], 6)
    W._tube(bm, [(-10.5, 0, deck_z + 2.85), (5.5, 0, deck_z + 2.6)], [0.22, 0.22], 8)
    for cx in (-9.0, 7.5):
        for sy in (-0.5, 0.5):
            W._tube(bm, [(cx, sy, deck_z), (cx, -sy * 0.2, deck_z + 2.7)], [0.06, 0.06], 5)
    stow = W.bm_to_obj('StowedMast', bm, wood, boats, smooth=True)
    stow.data.materials.append(linen)
    stow.parent = barge
    # oars with rowers (rowers face aft, stroke ~2.4 s). Oar sweep, blade dip, splash and the rower's
    # body swing are all driven by the same phase-locked sine: handle x = +0.4 sin(phi); the rower leans
    # toward the stern (catch) when the handle is aft, the blade is down only during the pull.
    STROKE = 2.4 * 24
    wet_oar = W.mat('WetOar', '#4A3422', rough=0.18, spec=0.7)
    foam = W.mat('Splash', '#D9D2C2', rough=0.4, translucent=0.3)
    oar_x = [9.4, 7.9, 6.4, -8.6]
    # r5 (structure): each oar pivots over the rail on a thole block (0.15 m cube on the gunwale); the
    # loom sits on the block, 0.22 m above the gunwale line, so it passes over the rail instead of
    # coming out of the planking. The loom angle is 0.26 rad so the blade still dips (~0.25 m).
    THOLE = 0.15
    piv_z = gun_z + THOLE + 0.07
    thole_bm = bmesh.new()
    for i, ox in enumerate(oar_x):
        for sd in (-1, 1):
            bmesh.ops.create_cube(thole_bm, size=THOLE, matrix=W.Matrix.Translation(
                (ox, sd * beam * 0.44, gun_z + THOLE / 2)))
    thole = W.bm_to_obj('Tholes', thole_bm, wood, boats)
    thole.parent = barge
    for i, ox in enumerate(oar_x):
        for sd in (-1, 1):
            bm = bmesh.new()
            a = 0.26
            inb = Vector((0, -sd * 1.25 * math.cos(0.2), 1.25 * math.sin(0.2)))
            outb = Vector((0, sd * 4.9 * math.cos(a), -4.9 * math.sin(a)))
            W._tube(bm, [inb, outb], [0.075, 0.065], 8)
            bdc = outb + Vector((0, sd * 0.45, -0.1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=W.Matrix.Translation(bdc) @
                                  W.Matrix.Rotation(-sd * a, 4, 'X') @ W.Matrix.Diagonal((0.42, 1.2, 0.06, 1)))
            oar = W.bm_to_obj('Oar%d_%d' % (i, sd), bm, wet_oar, boats, smooth=False)
            oar.parent = barge
            oar.location = (ox, sd * beam * 0.44, piv_z)
            oar.rotation_euler = (0, 0, 0)
            oar.keyframe_insert('rotation_euler', frame=1)
            ph = i * 0.35
            _sine_mod(oar, 'rotation_euler', 2, 0.32 * sd, STROKE, phase=ph)
            _sine_mod(oar, 'rotation_euler', 0, -0.12 * sd, STROKE, phase=ph + math.pi / 2)
            # splash ring where the loom meets the water, pulsing while the blade is in
            bm = bmesh.new()
            bmesh.ops.create_circle(bm, cap_ends=True, segments=14, radius=0.7)
            for v in bm.verts:
                v.co.x *= 0.8
            spl = W.bm_to_obj('Splash%d_%d' % (i, sd), bm, foam, boats,
                              loc=(0, sd * piv_z / math.tan(a), -piv_z + 0.03))
            spl.parent = oar
            spl.scale = (1, 1, 1)
            for ax in (0, 1):
                spl.keyframe_insert('scale', index=ax, frame=1)
                for fc in W.fcurves_of(spl):
                    if fc.data_path == 'scale' and fc.array_index == ax:
                        fc.keyframe_points[0].co.y = 0.0
                _sine_mod(spl, 'scale', ax, 0.75, STROKE, phase=ph + math.pi / 2, offset=0.75)
            rw = person('Rower%d_%d' % (i, sd), random.uniform(1.62, 1.72), skin=random.choice(skins),
                               garment='kilt', cloth=random.choice(whites), hair_style=random.choice(['cropped', 'shaved']),
                               mats_cache=mc, collection=boats, seed=600 + i * 2 + sd)
            # r5: the stroke bends the rower at the waist pivot (legs braced on the deck), not the
            # whole figure about the feet: waist 14 +- 11 deg on the oar's phase
            W.hold(None, rw, pose='pull', lean_deg=14, stance='brace')
            rw.parent = barge
            rw.location = (ox + 0.6, sd * (beam * 0.44 - 1.22), deck_z)
            rw.rotation_euler = (0, 0, -math.pi / 2)
            wst = W.waist(rw)
            wst.keyframe_insert('rotation_euler', index=0, frame=1)
            _sine_mod(wst, 'rotation_euler', 0, math.radians(11), STROKE, phase=ph + math.pi)
    sm = person('Steersman', 1.7, skin='#6E4428', garment='kilt', hair_style='cropped', mats_cache=mc,
                       collection=boats, seed=640, pose='arm_forward')
    sm.parent = barge; sm.location = (-11.6, 0.6, deck_z + 0.35); sm.rotation_euler = (0, 0, math.pi / 2)

    for i, (x, y, north) in enumerate([(1450, 180, True), (1600, -260, False), (3400, 500, True), (2900, -900, False),
                                       (1300, -150, True), (4200, 300, False)]):
        r = math.radians(100 + 20 * random.random()) if north else math.radians(-80 - 20 * random.random())
        b = W.make_boat('Barge%d' % i, 'egypt_barge', random.uniform(16, 24), mats=dict(wood=wood, sail=linen, rope=rope),
                        cargo='#E9E1CF' if i % 2 == 0 else None, sail=not north, oars=0 if not north else 5,
                        collection=boats)
        b.location = (x, y, WATER_Z); b.rotation_euler = (0, 0, r)
    for i in range(8):
        sk = W.make_boat('Skiff%d' % i, 'skiff', random.uniform(5, 7), mats=dict(wood=W.mat('PapyrusBundle', '#A48F57', 0.85, var=0.15)),
                         sail=False, collection=boats)
        sk.location = (random.uniform(1000, 2600), random.uniform(-600, 600), WATER_Z); sk.rotation_euler = (0, 0, random.uniform(0, 6.3))

    # ---------------- people ----------------
    people = W.coll('People')
    # ---- Shot 3: the statue transport ----
    # Sledge frame: local +X = direction of travel, +Y = left of travel (the camera side).
    hd = Vector((math.cos(HAUL_HEAD), math.sin(HAUL_HEAD), 0))
    lt = Vector((-hd.y, hd.x, 0))
    S0 = Vector((HAUL_S0[0], HAUL_S0[1], HAUL_Z))

    def L3(lx, ly, lz=0.0):
        return S0 + hd * lx + lt * ly + Vector((0, 0, lz))
    # the prepared track: a strip of mud-plastered ground with timber sleepers set into it, running on
    # past the queens' pyramids, so the road is seen to lead to the pyramid; behind the sledge the mud
    # is still dark from the poured water
    track_m = W.mat('TrackMud', '#7A6246', 0.9, var=0.2, var_scale=0.6, var_color='#5E4A34')
    L_END = HAUL_LEN

    def strip(name, a0, a1, half, mat, dz):
        bm = bmesh.new()
        prev = None
        n = max(1, int((a1 - a0) / 4))
        for k in range(n + 1):
            a_ = a0 + (a1 - a0) * k / n
            row = [bm.verts.new(tuple(S0 + hd * a_ + lt * w_ + Vector((0, 0, dz)))) for w_ in (-half, half)]
            if prev:
                bm.faces.new((prev[0], prev[1], row[1], row[0]))
            prev = row
        return W.bm_to_obj(name, bm, mat, people)
    strip('HaulTrack', -40, L_END, 2.0, track_m, 0.015)
    strip('HaulTrackWet', -40, 2.2, 1.6, W.mat('TrackWet', '#4E3C2A', 0.45), 0.02)
    bm = bmesh.new()
    a_ = -40.0
    while a_ < L_END:
        c_ = S0 + hd * a_ + lt * random.uniform(-0.08, 0.08)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.LocRotScale(
            c_ + Vector((0, 0, 0.03)), Euler((0, 0, HAUL_HEAD + random.uniform(-0.06, 0.06))), (0.28, 3.0, 0.1)))
        a_ += random.uniform(1.3, 1.7)
    W.bm_to_obj('HaulSleepers', bm, W.mat('SleeperWood', '#3E2E20', 0.85, var=0.25, var_scale=4), people)
    sled_root = bpy.data.objects.new('SledRoot', None); W.link(sled_root, people)
    sl_parts = []
    for sy in (-0.72, 0.72):                                  # runners with upturned fronts
        sl_parts.append(W.box('Runner', (4.6, 0.3, 0.3), (0, sy, 0.15), wood, bevel=0.03))
        sl_parts.append(W.box('RunnerTip', (0.8, 0.3, 0.28), (2.6, sy, 0.36), wood, rot=(0, -0.55, 0), bevel=0.03))
    for k in range(6):
        sl_parts.append(W.box('Crossbeam', (0.22, 1.85, 0.18), (-1.95 + k * 0.78, 0, 0.39), wood, bevel=0.02))
    sl_parts.append(W.box('SledDeck', (3.1, 1.6, 0.08), (0.55, 0, 0.52), wood))
    sl_parts.append(W.box('ToggleBar', (0.18, 2.0, 0.18), (2.35, 0, 0.42), wood))
    statue, nemes = build_statue(statue_granite, nemes_m)
    statue.location = (0, 0, 0.56)
    sl_parts.append(statue)
    # lashings: two ropes from the runners over the plinth before the throne, one over the throne back, a band round
    # throne and shins
    bm = bmesh.new()
    for sx in (0.45, 0.95):                                   # over the plinth in front of the throne / the feet
        W._tube(bm, [(sx, -0.8, 0.3), (sx, -0.56, 0.82), (sx, 0.56, 0.82), (sx, 0.8, 0.3)], [0.035] * 4, 5)
    W._tube(bm, [(-0.38, -0.8, 0.3), (-0.38, -0.5, 2.08), (-0.38, 0.5, 2.08), (-0.38, 0.8, 0.3)], [0.035] * 4, 5)
    W._tube(bm, [(0.12 + 0.76 * math.cos(a), 0.53 * math.sin(a), 1.2) for a in np.linspace(0, 2 * math.pi, 21)], [0.04] * 21, 5)
    sl_parts.append(W.bm_to_obj('Lashing', bm, rope, people, smooth=True))
    # wet strip in front of the runners (water is poured there continuously)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=20, radius=1.0)
    for v in bm.verts:
        v.co.x *= 1.6; v.co.y *= 1.2
    sl_parts.append(W.bm_to_obj('WetPatch', bm, wet_m, people, loc=(3.3, -0.5, 0.03)))
    # dust kicked up at the runners and under the crew: thin, low volumes that travel with the sledge
    dust = bpy.data.materials.new('Dust'); dust.use_nodes = True
    nt = dust.node_tree; nt.nodes.clear()
    vo = nt.nodes.new('ShaderNodeVolumePrincipled'); vo.inputs['Color'].default_value = W.hexc('#CDB08A')
    vo.inputs['Density'].default_value = 0.35
    ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vo.outputs[0], ou.inputs['Volume'])
    for (cx, cy, rx, ry_, rz) in [(-2.4, 0.75, 1.2, 0.6, 0.4), (-2.4, -0.75, 1.2, 0.6, 0.4),
                                  (13.0, 0.0, 7.0, 2.6, 0.45)]:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co.x *= rx; v.co.y *= ry_; v.co.z *= rz
        sl_parts.append(W.bm_to_obj('Dust', bm, dust, people, loc=(cx, cy, 0.15), smooth=True))
    for o in sl_parts:
        o.parent = sled_root
    T3 = 13 * 24
    D3 = HAUL_SPEED * T3 / 24
    sled_root.rotation_euler = (0, 0, HAUL_HEAD)
    sled_root.location = S0; sled_root.keyframe_insert('location', frame=1)
    sled_root.location = S0 + hd * D3; sled_root.keyframe_insert('location', frame=1 + T3)
    W._linear_fcurves(sled_root)
    heading = math.atan2(-hd.x, hd.y) + math.pi           # walk()'s heading for travel along hd

    def place_walker(p, lx, ly, side, speed=HAUL_SPEED, stride=22):
        """Walk p along hd so that its hand socket `side` sits at sledge-local (lx, ly) at frame 1."""
        p.location = (0, 0, 0)
        p.rotation_euler = (p.get('lean', 0.0), 0, heading)
        bpy.context.view_layer.update()
        so = W.hand_socket(p, side).matrix_world.translation.copy()
        so.z = 0
        base = L3(lx, ly) - so
        base.z = HAUL_Z
        W.walk(p, [tuple(base), tuple(base + hd * (D3 + 0.5))], speed=speed, stride_deg=stride, arm_deg=10)
        return base

    # r5: the haulers' gait and heave are locked to the score's chant, a 2.0 s pull cycle on the 60 bpm
    # grid that starts at the shot-2 cut (film 8 s); shot 3 starts at film 18 s = 5 whole cycles later,
    # so shot-local frame 1 is on the grid. One short step per foot per cycle (0.42 m at 0.42 m/s), and
    # the body heaves forward at the waist (+3 deg) with the maximum on frames 1, 49, 97, ...
    PULL_T = 48
    PULL_W = 2 * math.pi / PULL_T

    def lock_pull(p, heave_deg=3.0):
        for nm in list(p['limbs'][:2]) + list(p.get('knees', [])):
            ob = bpy.data.objects[nm]
            for fc in W.fcurves_of(ob):
                for md in fc.modifiers:
                    if md.type == 'FNGENERATOR':
                        # walk() uses w and 2w (knee harmonic); keep the ratio, set w to the 2 s cycle
                        md.phase_multiplier = PULL_W * (2 if md.phase_multiplier > 1.5 * min(
                            m.phase_multiplier for m in fc.modifiers if m.type == 'FNGENERATOR') else 1)
        wst = W.waist(p)
        if wst is not None:
            wst.keyframe_insert('rotation_euler', index=0, frame=1)
            _sine_mod(wst, 'rotation_euler', 0, math.radians(heave_deg), PULL_T, phase=math.pi / 2 - PULL_W)

    # 4 ropes x 12 men for a ~6 t seated statue on wet sand (a generous crew: it must not stop on the slope);
    # men alternate sides of their rope, gripping hand on it
    ROPES = (-2.5, -0.85, 0.85, 2.5)
    ROW0, ROWD = 6.6, 1.15
    k = 0
    grips = {r: [] for r in ROPES}
    for ri, ry in enumerate(ROPES):
        for row in range(12):
            left = (row + ri) % 2 == 0                         # man on the +Y (left-of-travel) side of the rope
            side = 'L' if left else 'R'                         # 'L' socket = anatomical right hand (-Y side)
            gx = ROW0 + row * ROWD + random.uniform(-0.12, 0.12)
            p = person('Hauler%d' % k, height=random.uniform(1.58, 1.74), skin=random.choice(skins),
                              garment=random.choice(['kilt', 'kilt', 'loincloth']), cloth=random.choice(whites),
                              hair_style=random.choice(['cropped', 'shaved', 'cropped']), mats_cache=mc,
                              collection=people, seed=k)
            W.hold(None, p, pose='pull', lean_deg=random.uniform(13, 20))
            p.rotation_euler.z = heading
            bpy.context.view_layer.update()
            so_z = W.hand_socket(p, side).matrix_world.translation.z
            place_walker(p, gx, ry, side, stride=random.uniform(21, 24) * 0.65)    # 0.42 m steps
            lock_pull(p)
            grips[ry].append((gx, so_z))
            k += 1
    for ry in ROPES:
        g = sorted(grips[ry])
        hz_ = sum(z for _, z in g) / len(g)
        pts_r = [Vector((2.35, ry * 0.4, 0.42)), Vector((g[0][0] - 0.9, ry, hz_ - 0.12))]
        pts_r += [Vector((gx, ry, gz)) for gx, gz in g]
        pts_r.append(Vector((g[-1][0] + 0.5, ry, g[-1][1] - 0.05)))
        bm = bmesh.new()
        W._tube(bm, pts_r, [0.032] * len(pts_r), 6)
        r_o = W.bm_to_obj('HaulRope%d' % int(ry * 10), bm, rope, people, smooth=True)
        r_o.parent = sled_root
    # water-pourer riding on the front of the sledge (Djehutihotep): standing on the toggle bar over the
    # camera-side runner, bent forward, jar tipped so the water falls ~0.3 m ahead of the runner tips
    wp = person('WaterPourer', 1.66, skin='#7A4E33', garment='kilt', cloth='#F1ECDF', hair_style='cropped',
                       mats_cache=mc, collection=people, seed=91)
    jar = W.lathe('PourJar', [(0.0, 0.0), (0.1, 0.02), (0.17, 0.15), (0.16, 0.29), (0.08, 0.4), (0.06, 0.46),
                              (0.075, 0.49)], 14, jar_m)
    W.link(jar, people)
    W.hold(jar, wp, side='L', pose='front', rot=(2.2, 0, 0), offset=(0.0, -0.08, -0.05))
    W.hold(None, wp, side='R', pose='front')
    wp.parent = sled_root
    wp.location = (2.3, -0.62, 0.51)
    wp.rotation_euler = (math.radians(28), 0, math.pi / 2)            # front (-Y) along +X, bent forward
    bpy.context.view_layer.update()
    mouth = jar.matrix_world @ Vector((0, 0, 0.49))
    gnd = mouth.copy(); gnd.z = HAUL_Z + 0.02
    bm = bmesh.new()
    W._tube(bm, [mouth, mouth.lerp(gnd, 0.5) + Vector((0, 0, 0.02)), gnd], [0.03, 0.025, 0.045], 6)
    st_o = W.bm_to_obj('PourStream', bm, water_pour, people, smooth=True)
    st_o.parent = sled_root
    st_o.matrix_parent_inverse = sled_root.matrix_world.inverted()
    # time-caller standing on the statue's knees (as in the Djehutihotep scene), facing down the track to
    # the crew, clapping the rhythm (forearms up, hands meeting and parting once per beat, 1 s).
    # Statue at sledge z 0.56: thigh tops at the knee ~1.21, the hands on the knees ~1.27-1.36 above the
    # plinth, so his soles are at sledge z 1.84 over the knees (x 0.6).
    tc = person('TimeCaller', 1.7, skin='#8D5A3B', garment='kilt', cloth='#F4F0E4', hair_style='cropped',
                       mats_cache=mc, collection=people, seed=93)
    tc.parent = sled_root; tc.location = (0.6, 0.0, 1.84); tc.rotation_euler = (0, 0, math.pi / 2)
    for sd_, sg in (('L', -1), ('R', 1)):
        W._arm_pose(tc, sd_, (-1.25, -0.45, 0.0), (-0.95, 0.0, 0.0), hold_tag='clap')
        arm_, _el = W._arm_objs(tc, sd_)
        arm_.keyframe_insert('rotation_euler', index=1, frame=1)
        # hands meet (arms nearest the midline) at shot-local frames 1, 25, 49, ...: on the score's beats
        _sine_mod(arm_, 'rotation_euler', 1, 0.28 * sg, 24, phase=math.pi / 2 - 2 * math.pi / 24)
    # overseer with staff on the near side, ahead
    ov = person('Overseer', 1.72, skin='#8D5A3B', garment='long_kilt', cloth='#F2EEE2', headgear='wig',
                       headgear_color='#14100C', collar_color='#3D8C8A', sandals=True, mats_cache=mc, collection=people, seed=92)
    staff = W.box('Staff', (0.035, 0.035, 1.9), (0, 0, 0), wood)
    W.link(staff, people)
    W.hold(staff, ov, side='L', pose='front', offset=(0, 0, 0.35))
    obase = L3(12.0, -4.4)
    W.walk(ov, [tuple(obase), tuple(obase + hd * (D3 + 0.5))], speed=HAUL_SPEED, stride_deg=22)
    # r5 (people): not bolt upright: free hand on the hip, staff planted forward, and turned 30 deg
    # toward the crew (+lt, to his left) as he walks beside them
    W._arm_pose(ov, 'R', (0.25, -0.85, 0.0), (0.0, 1.75, 0.0), hold_tag='hip')
    ov.rotation_euler.z += math.radians(30)
    # laden donkeys beside the crew on the camera (east) side, walking a little faster
    for i in range(3):
        dk = W.make_donkey('Donkey%d' % i, height=1.05 + 0.05 * i, load='panniers' if i != 1 else 'sacks',
                           collection=people, seed=70 + i)
        a3 = L3(5.0 + i * 3.6, -6.2 - 0.5 * i); b3 = a3 + hd * 9.0
        W.walk_quadruped(dk, [(a3.x, a3.y, HAUL_Z), (b3.x, b3.y, HAUL_Z)], speed=0.62, end_frame=T3 + 10)
    kp = person('DonkeyKeeper', 1.64, skin='#6E4428', garment='loincloth', hair_style='shaved', mats_cache=mc,
                       collection=people, seed=95)
    stick = W.box('Stick', (0.025, 0.025, 1.1), (0, 0, 0), wood); W.link(stick, people)
    # r6 (people): the keeper's stick is held forward in a bent arm, angled toward the donkeys' rumps,
    # not hanging plumb from a straight arm (it read as the 'bolt upright' figure at the right of 0120)
    W.hold(stick, kp, side='L', pose='front', offset=(0, 0, 0.0), rot=(-0.55, 0, 0))
    kbase = L3(3.6, -7.4)
    W.walk(kp, [tuple(kbase), tuple(kbase + hd * 9.0)], speed=0.62, stride_deg=20)
    walker_fix(kp, panel=False)
    # a relief gang waiting beside the road on the far side (static)
    rest_t = []
    for i in range(4):
        rp = person('RestT%d' % i, random.uniform(1.6, 1.7), skin=random.choice(skins), garment='kilt',
                           cloth=random.choice(whites), hair_style=random.choice(['cropped', 'shaved']), mats_cache=mc,
                           collection=people, seed=400 + i, pose=['hand_on_hip', 'arms_down', 'greet', 'arm_forward'][i])
        rest_t.append(W.bake_person(rp, 'RestBaked%d' % i))
    for o in rest_t:
        W.hide_template(o)
    for i in range(10):
        q3 = L3(random.uniform(4, 22), random.uniform(6, 10))
        W.instance(random.choice(rest_t), (q3.x, q3.y, HAUL_Z), (0, 0, random.uniform(0, 6.3)), 1.0, people)
    # water-carriers on the near side: one walks up with a jar on his shoulder, two by their jars turn
    # toward the haulers
    rnd3 = random.Random(31)
    wc = person('WaterCarrier', 1.64, skin='#6E4428', garment='kilt', cloth=whites[3], hair_style='cropped',
                mats_cache=mc, collection=people, seed=97)
    sj = W.lathe('ShoulderJar', [(0.0, 0.0), (0.1, 0.02), (0.17, 0.15), (0.16, 0.29), (0.08, 0.4), (0.06, 0.46),
                                 (0.075, 0.49)], 14, jar_m)
    W.link(sj, people); sj.scale = (1.2, 1.2, 1.2)
    W.hold(sj, wc, side='R', pose='shoulder', offset=(0, 0.12, 0.0), rot=(0.3, 0, 0))
    cb = L3(7.0, -6.0)
    W.walk(wc, [tuple(cb), tuple(cb + hd * 9.0 + lt * 3.0)], speed=0.85, stride_deg=22)
    for i, (lx, ly) in enumerate([(4.5, -9.2), (6.3, -9.8)]):
        q3 = L3(lx, ly)
        tgt3 = L3(lx + 4.0, -2.8)                                    # the nearest haulers
        face = math.atan2(-(tgt3.x - q3.x), tgt3.y - q3.y) + math.pi
        W.instance(rest_t[1 + i], (q3.x, q3.y, HAUL_Z), (0, 0, face), 1.0, people)
    for i in range(4):
        q3 = L3(5.4 + rnd3.uniform(-0.8, 0.8), -10.4 + rnd3.uniform(-0.4, 0.4))
        jr = W.lathe('RestJar%d' % i, [(0.0, 0.0), (0.1, 0.02), (0.17, 0.15), (0.16, 0.29), (0.08, 0.4), (0.06, 0.46),
                                       (0.075, 0.49)], 14, jar_m)
        W.link(jr, people); jr.location = (q3.x, q3.y, HAUL_Z); jr.scale = (1.3, 1.3, 1.3)

    # ---- Shot 5: officials and a lector priest walking along the north face pavement ----
    sash_m = W.mat('Sash', '#FAF8F2', 0.9)
    for i in range(4):
        y0 = HALF + 6
        lector = (i == 0)
        p = person('Priest%d' % i, 1.68, skin=random.choice(skins), garment='long_kilt',
                          cloth='#F4F0E6', headgear='wig' if i in (2, 3) else None, headgear_color='#14100C',
                          hair_style='shaved' if i < 2 else None, sandals=True,
                          collar_color='#3D8C8A' if i % 2 == 0 else None, mats_cache=mc, collection=people, seed=200 + i)
        if lector:
            sash(p, p['s'], sash_m, 'LectorSash')
            roll = W.box('Papyrus_roll', (0.05, 0.05, 0.3), (0, 0, 0), W.mat('PapRoll', '#E6D9A8', 0.8))
            W.link(roll, people)
            W.hold(roll, p, side='L', pose='front', rot=(1.57, 0, 0))
        if i == 1:
            # r6 (people): an attendant carries the priest's wooden chest (offering / document box) on his
            # right shoulder, steadied by the raised hand
            chest = W.box('ShoulderChest', (0.42, 0.28, 0.26), (0, 0, 0), wood, bevel=0.015)
            W.link(chest, people)
            W.hold(chest, p, side='R', pose='shoulder', offset=(0, 0.15, 0.1))
        d5 = Vector((1, -1, 0)).normalized(); q5 = Vector((1, 1, 0)).normalized()
        a5 = Vector((-HALF - 19, HALF + 19, 0.1)) + d5 * (5.5 + i * 1.3) + q5 * (-1.6 + (i % 2) * 2.4 - i * 0.2)
        W.walk(p, [tuple(a5), tuple(a5 + d5 * 9.0)], speed=0.85)
        walker_fix(p)                                    # r6: arms in, elbows bent, pleated front panel

    # scattered figures at valley temple quay, temple court, plateau (static, distant), varied poses
    statics = []
    poses = [None, 'arm_forward', 'hand_on_hip', 'greet', None, 'arm_forward']
    for i in range(6):
        official = i in (1, 4)
        statics.append(person('Stat%d' % i, random.uniform(1.6, 1.72), skin=random.choice(skins),
                                     garment='long_kilt' if official else 'kilt',
                                     headgear='wig' if official else None,
                                     hair_style=None if official else random.choice(['cropped', 'shaved']),
                                     headgear_color='#14100C', mats_cache=mc, collection=people, seed=300 + i,
                                     pose=poses[i]))
    baked = [W.bake_person(s_, 'StaticPerson%d' % i) for i, s_ in enumerate(statics)]
    for b in baked:
        W.hide_template(b)
    for i in range(100):
        if i < 30:
            x, y = 800 + random.uniform(-30, 45), -50 + random.uniform(-60, 60); z = -37.5
        elif i < 48:
            x, y = tx + random.uniform(-14, 18), random.uniform(-18, 18); z = 0.1
        elif i < 60:
            # beside the causeway
            x = tx + 24 + random.uniform(0, 150); y = (-9 * (x - tx - 22) / (330 - tx - 22)) + random.choice([-11, 11])
            z = hz(x, y)
        else:
            kq = random.randrange(1, 4)
            if kq == 3:
                x, y = QX + random.uniform(-fx + 2, fx - 2), QY + random.uniform(-fy + 2, fy - 2)
                for _t in range(20):                            # r6: never inside a block grid
                    if not in_foot(x, y, 0.4):
                        break
                    x, y = QX + random.uniform(-fx + 2, fx - 2), QY + random.uniform(-fy + 2, fy - 2)
            else:
                x = QX + random.uniform(-1, 1) * (QAX - QW * kq - 3)
                y = QY + random.choice([-1, 1]) * (QAY - QW * kq - random.uniform(2, QW - 2))
            z = -QSTEP * kq if kq != 3 else qground_z(x, y)
        W.instance(random.choice(baked), (x, y, z), (0, 0, random.uniform(0, 6.3)), 1.0, people)
    # quarrymen (Rekhmire / Saqqara reliefs): bent over the block, wooden mallet swung from the shoulder
    # onto a copper chisel set on the stone, or a dolerite pounder held two-handed over the block.
    # Templates 0-1: mallet men baked at different points of the swing; template 2: pounder.
    # The men nearest the camera of shot 4 are live figures whose mallet arm swings on a 14-frame cycle.
    qm = []
    maul_wood = W.mat('MalletWood', '#7A5634', 0.75, var=0.2, var_scale=8)
    dolerite = W.mat('Dolerite', '#3C3A36', 0.6, var=0.2, var_scale=10)
    copper = W.mat('Copper', '#9A5A36', 0.4, metal=0.8)
    # r5 (people): top of the swing = shoulder -2.3 with the elbow -1.3, so the mallet head sits above and
    # just behind the head (a mason's short overhead stroke, not a hammer-thrower's reach); impact at
    # shoulder -1.2 with the elbow opened to -0.4. The lean is a waist bend (W.set_lean) with the legs
    # braced and both feet planted, not a tilt of the whole figure about the feet.
    STRIKE_UP, STRIKE_DOWN = -2.3, -1.2                          # mallet-arm pivot x at the top / at impact
    ELB_UP, ELB_DOWN = -1.3, -0.4

    def quarryman(name, seed, skin, cloth, hair, kind, arm_x=STRIKE_UP, elb_x=ELB_UP):
        qp = person(name, random.uniform(1.6, 1.7), skin=skin, garment='kilt', cloth=cloth, hair_style=hair,
                    mats_cache=mc, collection=people, seed=seed)
        bm = bmesh.new()
        if kind == 'mallet':
            W._tube(bm, [(0, 0, -0.08), (0, 0, 0.3)], [0.022, 0.024], 6)              # handle
            W._tube(bm, [(0, 0, 0.26), (0, 0, 0.5)], [0.075, 0.065], 10)              # club head
            mal = W.bm_to_obj(name + '_mallet', bm, maul_wood, people, smooth=True)
            W.hold(mal, qp, side='L', pose='front', rot=(2.2, 0, 0))                    # head forward-down
            W._arm_pose(qp, 'L', (arm_x, -0.25, 0.0), (elb_x, 0.0, 0.0), hold_tag='strike')
            bm = bmesh.new()
            W._tube(bm, [(0, 0, 0.06), (0, 0, -0.24)], [0.012, 0.009], 5)
            ch_ = W.bm_to_obj(name + '_chisel', bm, copper, people)
            W.hold(ch_, qp, side='R', pose='front')
            W._arm_pose(qp, 'R', (-0.3, -0.12, 0.0), (-0.6, 0.0, 0.0), hold_tag='front')   # chisel on the stone
            lean = 20
        else:
            W._ell(bm, (0, 0, 0), (0.16, 0.13, 0.14), 10)
            pnd = W.bm_to_obj(name + '_pounder', bm, dolerite, people, smooth=True)
            W.hold(pnd, qp, side='L', pose='front', offset=(0.17, -0.05, 0.0))
            W.hold(None, qp, side='R', pose='front')
            lean = 25
        W.set_lean(qp, lean, stance='brace')
        return qp
    # r6: template 3 is a mallet man at the moment of impact (head on the stone), used for most floor men
    for i, (kind, ax_, ex_) in enumerate([('mallet', STRIKE_UP, ELB_UP), ('mallet', -1.75, -0.85), ('pounder', 0, 0),
                                          ('mallet', STRIKE_DOWN, ELB_DOWN)]):
        qp = quarryman('Quarryman%d' % i, 500 + i, skins[(i * 2) % len(skins)], whites[i % len(whites)],
                       'cropped' if i else 'shaved', kind, ax_, ex_)
        qm.append(W.bake_person(qp, 'QuarrymanBaked%d' % i))

    def face_to(x, y, tx_, ty_):          # root yaw that turns a figure's front (-Y) toward (tx_, ty_)
        return math.atan2(-(tx_ - x), ty_ - y) + math.pi
    qp = person('QHauler', 1.66, skin=skins[1], garment='kilt', cloth=whites[2], hair_style='cropped',
                       mats_cache=mc, collection=people, seed=510)
    W.hold(None, qp, pose='pull', lean_deg=18, stance='brace')
    qh = W.bake_person(qp, 'QHaulerBaked')
    for o in qm + [qh]:
        W.hide_template(o)
    qrnd = random.Random(31)
    # r6 (structure): floor men stand IN a channel, square to the side face of the block they are cutting,
    # so that the mallet head at impact (measured on the template: 0.87-0.96 m ahead of the feet, 0.68 m
    # up, 0.24 m to the left) comes down on the block's top 0.4-0.6 m in from its arris, i.e. within
    # ~0.1 m of the stone; the frozen men are at impact (template 3) or at the top of the stroke
    # (template 0). Channels are 0.7 m wide (x) / 0.7 m (y), so the man stands at mid-channel.
    QCAM4 = Vector((8.0, -359.8))
    live = []
    blk_at = {(gi, i, j): (bx_, by_, hb, sx_, sy_) for (gi, i, j, bx_, by_, hb, sx_, sy_) in q_blocks}
    q_floor_men = []
    for (gi, i, j, bx_, by_, hb, sx_, sy_) in q_blocks:
        if hb > 0.6 or qrnd.random() < (0.35 if gi == 0 else 0.6):
            continue
        # the channel on the +x or -x side of the block (prefer one with a block or the bench beyond it)
        sgx = qrnd.choice([-1, 1])
        nb = blk_at.get((gi, i + sgx, j))
        if nb is not None:
            far_face = nb[0] - sgx * nb[3] / 2
        else:
            far_face = bx_ + sgx * (sx_ / 2 + QCH)              # the outer channel against the bench
        near_face = bx_ + sgx * sx_ / 2
        px_ = (near_face + far_face) / 2
        py_ = by_ + qrnd.uniform(-0.15, 0.15)
        yaw = face_to(px_, py_, bx_, py_)
        pz_ = float(qfloor_z([px_], [py_])[0])
        if gi == 0 and (Vector((px_, py_)) - QCAM4).length < 15.0 and len(live) < 6:
            live.append((px_, py_, pz_, yaw))
            continue
        tpl = qm[3] if qrnd.random() < 0.6 else qm[0]
        W.instance(tpl, (px_, py_, pz_), (0, 0, yaw), 1.0, people)
        q_floor_men.append((px_, py_, pz_, yaw, bx_, by_, hb, sx_, sy_))
    for k, (px_, py_, pz_, yaw_) in enumerate(live):
        a_mid, a_amp = (STRIKE_UP + STRIKE_DOWN) / 2, (STRIKE_DOWN - STRIKE_UP) / 2
        e_mid, e_amp = (ELB_UP + ELB_DOWN) / 2, (ELB_DOWN - ELB_UP) / 2
        qp = quarryman('QLive%d' % k, 520 + k, skins[(k * 3) % len(skins)], whites[k % len(whites)],
                       ['cropped', 'shaved'][k % 2], 'mallet', a_mid, e_mid)
        qp.location = (px_, py_, pz_)
        qp.rotation_euler = (0, 0, yaw_)
        # shoulder and elbow swing together on a 14-frame stroke: raised and cocked (-2.3 / -1.3) at the
        # sine's minimum, arm down and elbow opened (-1.2 / -0.4) at impact
        ph_ = qrnd.uniform(0, 2 * math.pi)
        arm_, el_ = W._arm_objs(qp, 'L')
        arm_.keyframe_insert('rotation_euler', index=0, frame=1)
        _sine_mod(arm_, 'rotation_euler', 0, a_amp, 14, phase=ph_)
        el_.keyframe_insert('rotation_euler', index=0, frame=1)
        _sine_mod(el_, 'rotation_euler', 0, e_amp, 14, phase=ph_)
    for i in range(24):
        kq = qrnd.randrange(0, 3)
        x = QX + qrnd.uniform(-1, 1) * (QAX - QW * kq - 6)
        sy_ = qrnd.choice([-1, 1])
        # r6: 1.9 m out from the cut face of the bench above (~1 m from its lowest lift, so the impact
        # template's mallet lands on the lift), facing it and working it back (r5 had them inside the bench)
        y = QY + sy_ * (QAY - QW * (kq + 1) - 1.9)
        for (fk, fs, fx0, fx1, finner, fd) in q_faces:
            if fk == kq and fs == sy_ and fx0 <= x <= fx1:
                y = QY + sy_ * (finner - fd - 0.9)               # impact head on the lowest lift's face
                break
        z = -QSTEP * (kq + 1) if kq < 2 else qground_z(x, y)
        W.instance(qm[qrnd.choice([0, 2, 3, 3])], (x, y, z), (0, 0, face_to(x, y, x, y + sy_) + qrnd.uniform(-0.1, 0.1)),
                   1.0, people)
    for (x, y) in [(66, -374.5), (69.3, -374.4), (66.2, -371.4), (69, -371.5)]:
        W.instance(qrnd.choice(qm), (x, y, -QSTEP), (0, 0, face_to(x, y, 67.5, -373.0)), 1.0, people)
    W.box('QCutNear', (2.0, 1.3, 1.1), (67.5, -373.0, -QSTEP + 0.55), blk_m)
    for g, (gx0, gy0, gz0) in enumerate([(QX - 12, QY - 14, -QSTEP * 3), (QX + 10, QY + 12, -QSTEP * 3),
                                         (QX - 70, QY + 44, -QSTEP * 1)]):
        W.box('QSled', (2.6, 1.2, 0.25), (gx0, gy0, gz0 + 0.13), wood)
        W.box('QSledBlock', (2.0, 1.1, 1.1), (gx0, gy0, gz0 + 0.8), blk_m)
        for r in range(4):
            for sd in (-1, 1):
                W.instance(qh, (gx0 + 2.6 + r * 1.1, gy0 + sd * 0.45, gz0), (0, 0, math.pi / 2), 1.0, people)
        bm = bmesh.new()
        for sd in (-1, 1):
            W._tube(bm, [(gx0 + 1.3, gy0 + sd * 0.3, gz0 + 0.4), (gx0 + 6.6, gy0 + sd * 0.3, gz0 + 1.0)], [0.03, 0.03], 5)
        W.bm_to_obj('QRope', bm, rope, people)

    # cattle grazing on the harbour mound (shot 2)
    herd = W.coll('Cattle')
    for i, (x, y, rz, coat) in enumerate([(1108, 62, 0.6, 'pied'), (1117, 52, 2.4, 'red'), (1101, 74, 4.0, 'redpied'),
                                          (1124, 68, 1.2, 'white')]):
        cw = W.make_cattle('Cow%d' % i, height=1.25 + 0.05 * (i % 2), coat=coat, collection=herd, seed=80 + i)
        cw.root.location = (x, y, max(hz(x, y), WATER_Z + 0.3))
        cw.root.rotation_euler = (0, 0, rz)
        W.graze(cw, 1, 300, seed=i)
    hm = person('Herdsman', 1.66, skin='#6E4428', garment='loincloth', hair_style='cropped', mats_cache=mc,
                       collection=herd, seed=96, pose='arm_forward')
    hm.location = (1113, 78, max(hz(1113, 78), WATER_Z + 0.3)); hm.rotation_euler = (0, 0, 2.6)
    # goats browsing at the edge of the cultivation on the harbour mound, with their herdsman (no sheep:
    # the woolly fat-tailed breed is not Old Kingdom)
    W.make_flock('Goats', (1142.0, 40.0), n_sheep=0, n_goats=7, radius=6.0, height_fn=height_fn, collection=herd,
                 seed=11, frames=(1, 240), herder=True,
                 herder_kw=dict(garment='loincloth', hair_style='cropped', skin='#6E4428'))

    # ---------------- birds ----------------
    for i in range(4):
        root, wings = W.make_bird('Kite%d' % i, species='kite')
        W.fly_circle(root, wings, (random.uniform(-100, 400), random.uniform(-300, 200)), random.uniform(60, 140),
                     random.uniform(80, 200), period_s=random.uniform(18, 30), phase=random.uniform(0, 6.3), glide=True, flap_hz=0.5)
    # little egrets standing on the harbour mound's shore (shot 2)
    W.flock('egret', 5, (1060, -10, hz(1060, -10) if hz(1060, -10) > WATER_Z else WATER_Z), mode='stand', seed=5,
            name='Egret')

    # ---------------- shots (60 s total) ----------------
    Z = WATER_Z
    # shot 1 framing: the barge sits right of frame centre, the pyramid on the left third
    def az_of(c, p):
        return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))
    def cam_from(bpos, ang, dist, h):
        return (bpos.x - dist * math.cos(math.radians(ang)), bpos.y - dist * math.sin(math.radians(ang)), Z + h)
    def aim_at(c, az, pitch, d=300.0):
        return (c[0] + d * math.cos(math.radians(az)), c[1] + d * math.sin(math.radians(az)),
                c[2] + d * math.tan(math.radians(pitch)))
    B1 = B0 + bdir * B_SPEED * 8
    # near-locked camera 45 m off the barge's mid-shot position with a fixed aim (a 3 m truck along the
    # barge's course for water parallax): the barge's 13.6 m of travel carries it ~40 % across the frame,
    # stern from ~0.26 to ~0.65, its bow leaving frame right at the end
    C1a = Vector(cam_from(B0 + bdir * B_SPEED * 2, 156, 45, 5.5))
    C1b = C1a + bdir * 3.0
    A1a = Vector(aim_at(C1a, az_of(C1a, (0, 0)) - 11.0, -0.6)); A1b = A1a + bdir * 3.0
    # sacred ibis skein crossing ~50 m in front of the camera, flying north; Egyptian geese rafting
    cm = ((C1a[0] + C1b[0]) / 2, (C1a[1] + C1b[1]) / 2)
    W.flock('ibis', 9, (cm[0] + 50 * math.cos(math.radians(171)), cm[1] + 50 * math.sin(math.radians(171)), Z + 11.5),
            heading=80, mode='v', frames=8 * 24, seed=3, name='Ibis')
    # r5 (nature): the skein is seen from below against the low sun and read mid-grey; the white plumage
    # gets a self-glow (emission 0.4; 0.1 as on the 02 egrets made no visible change) so it reads white with black head,
    # neck and wing tips
    for o in bpy.data.objects:
        if o.name.startswith('Ibis') and o.type == 'MESH':
            for ms in o.material_slots:
                m_ = ms.material
                if m_ is None or m_.get('r5_glow'):
                    continue
                bs = next((nd for nd in m_.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
                if bs is not None and min(bs.inputs['Base Color'].default_value[:3]) > 0.6:
                    bs.inputs['Emission Color'].default_value = (1.0, 0.98, 0.94, 1.0)
                    bs.inputs['Emission Strength'].default_value = 0.4
                    m_['r5_glow'] = 1
    W.flock('goose', 7, (C1a[0] + 80 * math.cos(math.radians(178)), C1a[1] + 80 * math.sin(math.radians(178)), Z),
            mode='raft', seed=4, name='Goose')
    # closing shot: two officials and a donkey with its keeper walking toward the pyramid, backlit
    u6 = Vector((-math.sin(math.radians(SUN_AZ + 180)), -math.cos(math.radians(SUN_AZ + 180)), 0))
    p6 = Vector((-u6.y, u6.x, 0))
    c6 = Vector((CLOSE_CAM1[0], CLOSE_CAM1[1], 0))
    # r5 (cinema): 30 m nearer than r4, so they end ~26-29 m ahead of the end camera (14 s at 1.05 m/s)
    # r6 (cinema): two groups, not one centred file: the officials on the left (end x ~0.35) and the keeper
    # with his donkey on the right (end x ~0.62); p6 points camera-left
    for i, (fwd, lat, kind) in enumerate([(11, 7.8, 'off'), (12.5, 7.0, 'off'), (14, -2.7, 'keeper')]):
        a6 = c6 + u6 * fwd + p6 * lat; a6.z = hz(a6.x, a6.y)
        b6 = a6 + u6 * 18; b6.z = hz(b6.x, b6.y)
        if kind == 'off':
            f6 = person('Walker6_%d' % i, 1.7, skin=skins[i], garment='long_kilt', cloth='#F2EEE2', headgear='wig',
                               headgear_color='#14100C', sandals=True, mats_cache=mc, collection=people, seed=700 + i)
        else:
            f6 = person('Walker6_%d' % i, 1.64, skin='#6E4428', garment='kilt', hair_style='cropped',
                               mats_cache=mc, collection=people, seed=700 + i)
        W.walk(f6, [tuple(a6), tuple(b6)], speed=1.05, stride_deg=22)
        walker_fix(f6)
    dk6 = W.make_donkey('Donkey6', height=1.08, load='sacks', collection=people, seed=77)
    a6 = c6 + u6 * 16 + p6 * -3.8
    W.walk_quadruped(dk6, [(a6.x, a6.y), ((a6 + u6 * 18).x, (a6 + u6 * 18).y)], speed=1.05, height_fn=height_fn,
                     end_frame=14 * 24 + 5)
    # shot 3 (r5, cinema): 10 s, 22 mm. From the east side, a push-in that gains on the sledge: the camera
    # starts 6 m behind and 7.5 m east of the statue's start (2.2 m up) and closes to 1 m behind / 5.5 m
    # east while the sledge drags 4.2 m on, so the statue grows from ~54 % to ~67 % of the frame height
    # and travels across the frame against the static pyramid (projected: statue box x 0.15-0.30 ->
    # 0.19-0.37; motion_check subj 5.5 %, scale 1.22). The aim keeps the queens' pyramids whole
    # (x <= 0.95, the r4 frame cut one at the right edge) and the apex ~0.1 below the top edge
    # (r4 left ~45 % empty sky). The reviewer's camera (5 m nearer, then 8 m across the track) was
    # projected first: the statue's head leaves the top of the 2.39:1 frame and the statue exits right.
    hd3 = Vector((math.cos(HAUL_HEAD), math.sin(HAUL_HEAD), 0))
    S3 = Vector((HAUL_S0[0], HAUL_S0[1], HAUL_Z))
    lt3 = Vector((-hd3.y, hd3.x, 0))
    C3a = S3 - hd3 * 6.0 - lt3 * 7.5 + Vector((0, 0, 2.2))
    C3b = S3 - hd3 * 1.0 - lt3 * 7.5 + Vector((0, 0, 2.2))     # r6: +2 m lateral travel (east) for parallax

    def yaw_pitch(c, yaw, pitch):
        return c + Vector((100 * math.cos(math.radians(yaw)), 100 * math.sin(math.radians(yaw)),
                           100 * math.tan(math.radians(pitch))))
    A3a = yaw_pitch(C3a, 131.5, 1.5)
    A3b = yaw_pitch(C3b, 131.2, 1.5)
    # shot 6 end (r5, cinema): aim 25 m right of the apex line (pyramid left of centre, its shadow running
    # out toward the lower right of frame); end lens 27 mm keeps the queens' pyramids whole
    r6 = Vector((-CLOSE_CAM1[1], CLOSE_CAM1[0], 0)).normalized()        # camera-right at the end position
    # r6 (cinema): the review's fix (end camera 12 m south) was projected first: it moves the queens by
    # < 0.01 of the width (they and the apex are both 350-500 m away) and takes the camera 1.4 deg off the
    # sun line, so the sun would show beside the upper slope. Instead the aim swings 40 m LEFT of the apex
    # line and the end lens opens to 25 mm: the queens' row clears the left edge (projected x 0.10-0.40),
    # the pyramid sits right of centre (apex 0.55, base 0.32-0.74), and the walkers split into two groups
    A6b = Vector((0, 0, 42)) + r6 * -40.0

    shots = [
        # 1: low over the flood: the stone barge rows downstream, sail struck, and crosses the frame
        #    past a near-locked camera; pyramid on the left third, ibis close
        W.Shot('flood', 0, 8, [(0, C1a, A1a, 50), (8, C1b, A1b, 50)],
               setup=light(-0.55)),
        # 2: harbour: crane up through the palm grove to reveal valley temple, causeway, pyramid
        W.Shot('harbour', 8, 10, [(0, (1205, 95, Z + 3.0), (900, -30, Z + 18), 50),
                                  (4.5, (1214, 78, Z + 13), (700, -30, Z + 24), 46),
                                  (10, (1250, 40, Z + 62), (0, 0, 52), 40)],
               # r5/r6 (light): +0.3 EV while the camera is down among the backlit crowns (r6: held to
               # frame 130, r5 eased from 60), easing back to the contre-jour -0.75 EV by frame 200
               setup=light(-0.75, expo_keys=[(1, -0.45), (130, -0.45), (200, -0.75)])),
        # 3: the statue transport: statue large on the left third, the crew pulling up the track to the
        #    pyramid on the right third
        W.Shot('haulers', 18, 10, [(0, C3a, A3a, 22), (10, C3b, A3b, 22)], fstop=11.0, shake=0.008,
               setup=light(-0.6)),
        # 4: from a bench in the quarry over the quarrymen at the half-cut blocks, craning up and back
        #    out of the pit to the pyramid beyond the north rim
        W.Shot('orbit', 28, 10, [(0, (8, -359.8, -6.8), (4, -338, -13.5), 24),
                                 (4.5, (9, -378, 2.0), (-12, -260, 8), 24),
                                 (10, (15, -410, 22), (42, -220, 26), 24)],
               setup=light(-0.6)),
        # 5: ground level at the north face, looking up the 51.8 deg slope; priests for scale
        W.Shot('slope', 38, 8, [(0, (-HALF - 19, HALF + 19, 1.1), (-HALF + 15, HALF - 15, 9), 20),
                                (8, (-HALF - 17.5, HALF + 17.5, 1.2), (-88, 62, 22), 20)], shake=0.006,
               setup=light(-0.55)),
        # 6: closing: slow push and crane-down from the east into the pyramid's silhouette; the sun
        #    slips behind the pyramidion (contre-jour), causeway and temple in the foreground
        W.Shot('silhouette', 46, 14, [(0, CLOSE_CAM0, (0, 0, 78), 30),
                                      (14, CLOSE_CAM1, A6b, 25)],
               setup=light(-1.1, sun_int=1.0, fog=dict(FOG_DAY, maxf=0.6))),
    ]
    return shots


FOG_DAY = dict(dist=5200, color='#C8AE86', strength=0.6, maxf=0.62, start=350, far=(6000.0, 16000.0))


def _close_cam(d, z):
    """Camera on the line from the apex toward the sun's opposite azimuth (sun behind the apex)."""
    a = math.radians(SUN_AZ + 180)
    return (math.sin(a) * d, math.cos(a) * d, z)


CLOSE_CAM0 = _close_cam(800, 50)
CLOSE_CAM1 = _close_cam(500, 4.5)


def light(expo, sun_int=0.25, fog=None, expo_keys=None):
    """Shot setup. expo_keys: optional [(shot-local frame, EV)] keyed on the view exposure (linear);
    every other shot clears that animation so a keyed exposure never leaks into the next shot."""
    def setup():
        sc = bpy.context.scene
        ad = sc.animation_data
        if ad and ad.action:
            for fc in [fc for fc in W.fcurves_of(sc) if fc.data_path == 'view_settings.exposure']:
                W.fcurves_of(sc).remove(fc)
        sc.view_settings.exposure = expo
        for f_, ev_ in (expo_keys or []):
            sc.view_settings.exposure = ev_
            sc.view_settings.keyframe_insert('exposure', frame=f_)
        if expo_keys:
            for fc in W.fcurves_of(sc):
                if fc.data_path == 'view_settings.exposure':
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'LINEAR'
        try:
            sc.view_settings.use_white_balance = True
            sc.view_settings.white_balance_temperature = WB_TEMP
        except Exception:
            pass
        W.S['sky_node'].sun_intensity = sun_int
        W.set_fog(**(fog or FOG_DAY))
    return setup


WB_TEMP = 7200.0


# r5: the near-ground fog is keyed per frame by the toolkit (W.fog_near_ground_keyed, called from
# render_shot), so the crane shots get the ramp for their own camera height on every frame.

# subjects for lib/motion_check.py (crop check)
# r5: the hero of each shot (shot 1: the stern rowers, who stay in frame while the bow leaves it; shot 3:
# the statue alone, so subj% measures it and not the pyramid). Shot 4 has no single hero (quarrymen at
# the start, the pyramid at the end) and is checked on move/pan.
SUBJECTS = {'flood': ['Rower3_1_g', 'Rower3_-1_g'], 'harbour': ['Pyramidion'], 'haulers': ['KingStatue'],
            'slope': ['Priest0_g', 'Priest1_g'], 'silhouette': ['Pyramidion', 'Walker6_0_g']}
