"""01 - The Great Pyramid of Khufu (Akhet-Khufu), Giza, c. 2560 BCE.

Built from research/01_great_pyramid.md. Origin = pyramid centre at base, +Y north.
Moment: just after completion (yr ~27 of Khufu), mid-October, late inundation,
16:30 solar time: sun elevation ~15 deg, azimuth ~251 deg.
No Khafre/Menkaure pyramids, no Sphinx (later). No camels, horses, wheels, pulleys.

r2: the haulers drag a red-granite royal statue on a sledge for the mortuary temple (Djehutihotep
model: water poured before the runners, a time-caller on the sledge); the Tura stone barge rows
downstream (north) with its mast and sail struck; varied shot lengths; closing shot is a slow
push from the east into the pyramid's silhouette as the sun slips behind the pyramidion.
"""
import math, random
import numpy as np
import bpy
import bmesh
import wonders as W
from wonders import Vector

SUN_ELEV, SUN_AZ = 15.0, 251.0
RENDER = dict(exposure=0.0)

BASE = 230.33
HEIGHT = 146.6
HALF = BASE / 2
SLOPE = HEIGHT / HALF            # tan(51.84 deg)
PYR_TIP_H = 1.5                  # pyramidion height
WATER_Z = -39.3

# haul road (shot 3): the statue is dragged out from the pyramid-side workshops toward the south-west,
# 700 m from the pyramid, so a low front three-quarter camera looks back at it with the pyramid behind
HAUL_S0 = (-431.0, -552.0)       # sledge centre at frame 1
HAUL_HEAD = math.radians(216.0)  # travel direction (math angle, CCW from +X)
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
    road = np.exp(-(across / 22.0) ** 2) * W.smoothstep(-160, -90, along) * W.smoothstep(160, 90, along)
    z = z * (1 - road) + HAUL_Z * road
    # Mokattam hills on the far eastern horizon
    z = z + W.smoothstep(14000, 20000, X) * (120 + 60 * W.fbm(X, Y, 0.0004, 3, seed=8))
    return z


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


def build_statue(granite, name='KingStatue'):
    """Polished red-granite striding king, Old Kingdom canon, carved as one stone block: base, back
    pillar to the shoulders, left foot forward, arms fused to the sides with clenched fists, pleated
    shendyt kilt with belt, broad shoulders, nemes head-cloth with lappets and uraeus, false beard,
    face (brow, nose, lips). Front = +X, base bottom at z=0; ~6.5 m tall."""
    bm_blk = bmesh.new()      # bevelled blocks (flat shaded)
    bm_org = bmesh.new()      # organic parts (smooth)
    Zb = 0.7
    _hexa(bm_blk, 0.0, Zb, (1.4, 0.78), (1.4, 0.78), (0.42, 0), (0.42, 0))                # base
    _hexa(bm_blk, Zb, 5.3, (0.26, 0.5), (0.24, 0.46), (-0.52, 0), (-0.5, 0))              # back pillar
    # legs: left (+Y) striding forward, right vertical; feet
    W._tube(bm_org, [(0.86, 0.27, Zb + 0.22), (0.5, 0.27, Zb + 1.55), (0.08, 0.27, 3.0)], [0.2, 0.27, 0.37], 12)
    W._tube(bm_org, [(-0.04, -0.27, Zb + 0.22), (-0.04, -0.27, Zb + 1.55), (0.0, -0.27, 3.0)], [0.2, 0.27, 0.37], 12)
    _hexa(bm_blk, Zb, Zb + 0.26, (0.45, 0.18), (0.38, 0.15), (1.02, 0.27), (0.98, 0.27))
    _hexa(bm_blk, Zb, Zb + 0.26, (0.45, 0.18), (0.38, 0.15), (0.12, -0.27), (0.08, -0.27))
    # kilt, belt and front tab
    _hexa(bm_blk, 2.7, 3.62, (0.44, 0.6), (0.36, 0.52))
    _hexa(bm_blk, 3.55, 3.72, (0.37, 0.53), (0.36, 0.52))
    _hexa(bm_blk, 2.85, 3.6, (0.05, 0.22), (0.05, 0.12), (0.47, 0.02), (0.39, 0.02))
    # torso (broad, tapered) with chest, shoulders and neck
    _hexa(bm_blk, 3.66, 5.32, (0.31, 0.5), (0.34, 0.8))
    for sy in (-1, 1):
        W._ell(bm_org, (0.0, sy * 0.8, 5.2), (0.3, 0.27, 0.27), 12)                         # shoulders
        _hexa(bm_blk, 3.4, 5.2, (0.17, 0.16), (0.19, 0.18), (0.04, sy * 0.66), (0.0, sy * 0.86))   # arms, carved against the body
        W._ell(bm_org, (0.06, sy * 0.68, 3.28), (0.2, 0.17, 0.21), 10)                      # fists
        W._tube(bm_org, [(0.27, sy * 0.68, 3.28), (0.33, sy * 0.68, 3.28)], [0.07, 0.07], 8)  # emblematic staff end
    W._tube(bm_org, [(0.0, 0, 5.25), (0.02, 0, 5.72)], [0.24, 0.21], 12)                    # neck
    # head and face
    W._ell(bm_org, (0.04, 0, 5.98), (0.32, 0.28, 0.4), 16)
    _hexa(bm_blk, 6.02, 6.1, (0.04, 0.22), (0.03, 0.2), (0.33, 0), (0.33, 0))              # brow ridge
    _hexa(bm_blk, 5.86, 6.04, (0.07, 0.06), (0.025, 0.045), (0.36, 0), (0.36, 0))          # nose
    _hexa(bm_blk, 5.76, 5.8, (0.03, 0.1), (0.03, 0.1), (0.34, 0), (0.34, 0))               # lips
    _hexa(bm_blk, 5.28, 5.68, (0.06, 0.06), (0.07, 0.08), (0.36, 0), (0.3, 0))             # false beard
    # nemes: cap, side wings over the shoulders, lappets, queue, brow band, uraeus
    W._ell(bm_org, (-0.1, 0, 6.08), (0.39, 0.37, 0.38), 16)
    _hexa(bm_blk, 5.45, 6.05, (0.2, 0.56), (0.16, 0.38), (-0.12, 0), (-0.08, 0))
    for sy in (-1, 1):
        _hexa(bm_blk, 4.85, 5.55, (0.05, 0.12), (0.05, 0.11), (0.2, sy * 0.43), (0.16, sy * 0.42))
    _hexa(bm_blk, 5.15, 5.9, (0.1, 0.16), (0.12, 0.26), (-0.42, 0), (-0.38, 0))
    W._tube(bm_org, [(0.2, -0.33, 6.16), (0.3, 0, 6.18), (0.2, 0.33, 6.16)], [0.035, 0.035, 0.035], 6)
    W._tube(bm_org, [(0.3, 0, 6.18), (0.36, 0, 6.3), (0.33, 0, 6.38)], [0.05, 0.035, 0.025], 6)
    for bmx in (bm_blk, bm_org):
        bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces[:])
    o1 = W.bm_to_obj(name + '_blk', bm_blk, granite)
    bv = o1.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.07; bv.segments = 3; bv.limit_method = 'ANGLE'
    o2 = W.bm_to_obj(name + '_org', bm_org, granite, smooth=True)
    return W.join([o1, o2], name)


def build(quality):
    W.reset(seed=11)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.075, sun_strength=6.8, aerosol=2.0, air=1.1,
          ground_color='#A88A5E', sun_kelvin=3700)
    W.set_fog(**FOG_DAY)

    # ---------------- materials ----------------
    casing = W.mat('TuraCasing', '#EDE4D0', rough=0.3, spec=0.45, var=0.04, var_scale=0.08,
                   courses=dict(h=1.25, w=0.03, depth=0.15, vjoint=2.6, block_var=0.05), bump=0.15, bump_scale=3)
    tip = W.mat('Pyramidion', '#F0E6CE', rough=0.12, spec=0.7, metal=0.0)
    queen_casing = W.mat('QueenCasing', '#E9E0CB', rough=0.35, var=0.04, var_scale=0.1,
                         courses=dict(h=1.0, w=0.025, depth=0.14, vjoint=2.0, block_var=0.05), bump=0.1)
    pavement = W.mat('Pavement', '#E1D8C2', rough=0.45, var=0.05, var_scale=0.2,
                     courses=dict(h=1e6, w=0, depth=0), bump=0.05)
    mastaba = W.mat('Mastaba', '#DED4BD', rough=0.7, var=0.06, var_scale=0.05, dirt=0.25, dirt_color='#B9A98C')
    mudbrick = W.mat('Mudbrick', '#8A6A4A', rough=0.95, var=0.12, var_scale=0.3,
                     courses=dict(h=0.18, w=0.015, depth=0.15, vjoint=0.38))
    granite = W.mat('RedGranite', '#9C5A4E', rough=0.3, var=0.25, var_scale=40, var_color='#3E2C28')
    statue_granite = W.mat('StatueGranite', '#6A3128', rough=0.36, spec=0.3, var=0.5, var_scale=45, var_color='#221817')
    basalt = W.mat('Basalt', '#3A3A38', rough=0.4, var=0.1, var_scale=3)
    wall_l = W.mat('EnclosureWall', '#D8CDB6', rough=0.75, var=0.06, var_scale=0.1, dirt=0.2)
    ground = W.mat_ground('Plateau', ['#D2B286', '#BC9C6E', '#A48860'], scale=0.006, detail_scale=0.12,
                          slope_rock='#B08E64', bump=0.25, bump_scale=0.8,
                          low=(-35.5, -33.0, '#55652E', '#4A3F2A'))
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
    papyrus = W.mat_leaf('Papyrus', '#6F8A3A', 0.4, var_color='#91A04C')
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
    for kq in range(3):
        top = -QSTEP * kq + (0.15 if kq == 0 else 0.0)
        ox_, oy_ = QAX - QW * kq, QAY - QW * kq
        ix_, iy_ = ox_ - QW, oy_ - QW
        hgt = top + 17.5
        for sgn in (-1, 1):
            W.box('QBench%d' % kq, (2 * ox_, QW, hgt), (QX, QY + sgn * (oy_ - QW / 2), top - hgt / 2), qface)
            W.box('QBench%d' % kq, (QW, 2 * iy_, hgt), (QX + sgn * (ox_ - QW / 2), QY, top - hgt / 2), qface)
    fx, fy = QAX - 3 * QW, QAY - 3 * QW
    W.box('QFloor', (2 * fx, 2 * fy, 4.6), (QX, QY, -QSTEP * 3 - 2.3), qface)
    # half-cut blocks in rows on the floor (channels between them), loose blocks on the benches
    for i in range(10):
        for j in range(4):
            if rnd.random() < 0.25:
                continue
            W.box('QCut', (1.9, 1.3, 1.1), (QX - fx + 4 + i * 2.3, QY - fy + 4 + j * 1.7, -QSTEP * 3 + 0.55), blk_m)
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
        if y > QY + 40:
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
                       trunk_r=0.7, crown_flat=0.55, mats=(tree_bark, syc_leaf), card_density=0.5) for i in range(2)]
    aca = [W.make_tree('Acacia%d' % i, height=7, crown_r=4.5, kind='acacia', seed=30 + i, mats=(tree_bark, acacia_leaf),
                       card_density=0.4) for i in range(2)]
    pap = [W.make_reeds('Papyrus%d' % i, n=40, radius=2.0, height=3.2, mat=papyrus, seed=40 + i, kind='papyrus', rays=60)
           for i in range(2)]
    reeds = [W.make_reeds('Reeds%d' % i, n=50, radius=2.3, height=2.4, mat=reed_m, seed=50 + i) for i in range(2)]
    templates = date_p + dom_p + syc + aca + pap + reeds
    for o in templates:
        W.hide_template(o)
    trees = dom_p * 3 + syc + aca + date_p  # dom palms dominate; date palms sparse
    veg = W.coll('Vegetation')
    crane0 = Vector((1205, 95))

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
    W.scatter(trees, 2200, on_land_near_water, height_fn, seed=3, scale=(0.8, 1.2), collection=veg,
              mode='cluster', cluster_sigma=30.0, avoid_fn=keep_clear)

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
    for i in range(24):
        x = 1120 + grnd.uniform(-60, 80); y = 70 + grnd.uniform(-60, 60)
        if (Vector((x, y)) - crane0).length < 9:
            continue
        z = hz(x, y)
        if z > WATER_Z + 0.3:
            W.instance(grnd.choice(dom_p + date_p), (x, y, z - 0.1), (0, 0, grnd.uniform(0, 6.3)), grnd.uniform(0.9, 1.15), veg)

    def grove_floor(rnd):
        for _ in range(40):
            x = 1150 + rnd.uniform(-110, 90); y = 60 + rnd.uniform(-90, 90)
            if hz(x, y) > WATER_Z + 0.4:
                return x, y
        return 20000, 20000
    W.scatter_herbs(500, grove_floor, height_fn, seed=12, collection=veg, kinds=('tuft', 'halfa', 'halfa', 'dry'),
                    cluster_sigma=5.0)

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
    for i, ox in enumerate(oar_x):
        for sd in (-1, 1):
            bm = bmesh.new()
            a = 0.22
            inb = Vector((0, -sd * 1.25 * math.cos(0.2), 1.25 * math.sin(0.2)))
            outb = Vector((0, sd * 4.9 * math.cos(a), -4.9 * math.sin(a)))
            W._tube(bm, [inb, outb], [0.075, 0.065], 8)
            bdc = outb + Vector((0, sd * 0.45, -0.1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=W.Matrix.Translation(bdc) @
                                  W.Matrix.Rotation(-sd * a, 4, 'X') @ W.Matrix.Diagonal((0.42, 1.2, 0.06, 1)))
            oar = W.bm_to_obj('Oar%d_%d' % (i, sd), bm, wet_oar, boats, smooth=False)
            oar.parent = barge
            oar.location = (ox, sd * beam * 0.44, gun_z)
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
            spl = W.bm_to_obj('Splash%d_%d' % (i, sd), bm, foam, boats, loc=(0, sd * 4.4, -gun_z + 0.03))
            spl.parent = oar
            spl.scale = (1, 1, 1)
            for ax in (0, 1):
                spl.keyframe_insert('scale', index=ax, frame=1)
                for fc in W.fcurves_of(spl):
                    if fc.data_path == 'scale' and fc.array_index == ax:
                        fc.keyframe_points[0].co.y = 0.0
                _sine_mod(spl, 'scale', ax, 0.75, STROKE, phase=ph + math.pi / 2, offset=0.75)
            rw = W.make_person('Rower%d_%d' % (i, sd), random.uniform(1.62, 1.72), skin=random.choice(skins),
                               garment='kilt', cloth=random.choice(whites), hair_style=random.choice(['cropped', 'shaved']),
                               mats_cache=mc, collection=boats, seed=600 + i * 2 + sd)
            W.hold(None, rw, pose='pull', lean_deg=14)
            rw.parent = barge
            rw.location = (ox + 0.6, sd * (beam * 0.44 - 1.22), deck_z)
            rw.rotation_euler = (math.radians(14), 0, -math.pi / 2)
            rw.keyframe_insert('rotation_euler', index=0, frame=1)
            _sine_mod(rw, 'rotation_euler', 0, math.radians(11), STROKE, phase=ph + math.pi)
    sm = W.make_person('Steersman', 1.7, skin='#6E4428', garment='kilt', hair_style='cropped', mats_cache=mc,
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
    sled_root = bpy.data.objects.new('SledRoot', None); W.link(sled_root, people)
    sl_parts = []
    for sy in (-0.95, 0.95):                                  # runners with upturned fronts
        sl_parts.append(W.box('Runner', (7.0, 0.36, 0.34), (0, sy, 0.17), wood, bevel=0.03))
        sl_parts.append(W.box('RunnerTip', (1.0, 0.36, 0.32), (3.8, sy, 0.42), wood, rot=(0, -0.55, 0), bevel=0.03))
    for k in range(8):
        sl_parts.append(W.box('Crossbeam', (0.26, 2.45, 0.22), (-3.1 + k * 0.88, 0, 0.44), wood, bevel=0.02))
    sl_parts.append(W.box('SledDeck', (3.4, 2.0, 0.08), (0.42, 0, 0.56), wood))
    sl_parts.append(W.box('ToggleBar', (0.2, 2.6, 0.2), (3.45, 0, 0.45), wood))
    statue = build_statue(statue_granite)
    statue.location = (0, 0, 0.6)
    sl_parts.append(statue)
    # lashings: ropes from the runners over the base, a padded band round the legs
    bm = bmesh.new()
    for sx in (-0.9, 0.5, 1.6):
        W._tube(bm, [(sx, -1.0, 0.3), (sx, -0.8, 1.32), (sx, 0.8, 1.32), (sx, 1.0, 0.3)], [0.04] * 4, 5)
    W._tube(bm, [(0.2 + 0.62 * math.cos(a), 0.68 * math.sin(a), 2.05) for a in np.linspace(0, 2 * math.pi, 17)], [0.05] * 17, 5)
    sl_parts.append(W.bm_to_obj('Lashing', bm, rope, people, smooth=True))
    # wet strip in front of the runners (water is poured there continuously)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=20, radius=1.0)
    for v in bm.verts:
        v.co.x *= 2.2; v.co.y *= 1.5
    sl_parts.append(W.bm_to_obj('WetPatch', bm, wet_m, people, loc=(5.0, 0.9, 0.012)))
    # dust kicked up at the runners and under the crew: thin, low volumes that travel with the sledge
    dust = bpy.data.materials.new('Dust'); dust.use_nodes = True
    nt = dust.node_tree; nt.nodes.clear()
    vo = nt.nodes.new('ShaderNodeVolumePrincipled'); vo.inputs['Color'].default_value = W.hexc('#CDB08A')
    vo.inputs['Density'].default_value = 0.35
    ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vo.outputs[0], ou.inputs['Volume'])
    for (cx, cy, rx, ry_, rz, dens) in [(3.2, 0.95, 1.6, 0.8, 0.45, 1.0), (3.2, -0.95, 1.6, 0.8, 0.45, 1.0),
                                       (-3.6, 0.0, 1.8, 1.6, 0.5, 0.6)]:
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

    # 4 ropes x 12 men (a ~60 t granite colossus); men alternate sides of their rope, gripping hand on it
    ROPES = (-2.5, -0.85, 0.85, 2.5)
    ROW0, ROWD = 8.0, 1.15
    k = 0
    grips = {r: [] for r in ROPES}
    for ri, ry in enumerate(ROPES):
        for row in range(12):
            left = (row + ri) % 2 == 0                         # man on the +Y (left-of-travel) side of the rope
            side = 'L' if left else 'R'                         # 'L' socket = anatomical right hand (-Y side)
            gx = ROW0 + row * ROWD + random.uniform(-0.12, 0.12)
            p = W.make_person('Hauler%d' % k, height=random.uniform(1.58, 1.74), skin=random.choice(skins),
                              garment=random.choice(['kilt', 'kilt', 'loincloth']), cloth=random.choice(whites),
                              hair_style=random.choice(['cropped', 'shaved', 'cropped']), mats_cache=mc,
                              collection=people, seed=k)
            W.hold(None, p, pose='pull', lean_deg=random.uniform(13, 20))
            p.rotation_euler.z = heading
            bpy.context.view_layer.update()
            so_z = W.hand_socket(p, side).matrix_world.translation.z
            place_walker(p, gx, ry, side, stride=random.uniform(21, 24))
            grips[ry].append((gx, so_z))
            k += 1
    for ry in ROPES:
        g = sorted(grips[ry])
        hz_ = sum(z for _, z in g) / len(g)
        pts_r = [Vector((3.45, ry * 0.5, 0.45)), Vector((g[0][0] - 0.9, ry, hz_ - 0.12))]
        pts_r += [Vector((gx, ry, gz)) for gx, gz in g]
        pts_r.append(Vector((g[-1][0] + 0.5, ry, g[-1][1] - 0.05)))
        bm = bmesh.new()
        W._tube(bm, pts_r, [0.032] * len(pts_r), 6)
        r_o = W.bm_to_obj('HaulRope%d' % int(ry * 10), bm, rope, people, smooth=True)
        r_o.parent = sled_root
    # water-pourer walking ahead of the runners on the camera side, jar tipped, a stream to the sand
    wp = W.make_person('WaterPourer', 1.66, skin='#7A4E33', garment='kilt', cloth='#F1ECDF', hair_style='cropped',
                       mats_cache=mc, collection=people, seed=91)
    jar = W.lathe('PourJar', [(0.0, 0.0), (0.1, 0.02), (0.17, 0.15), (0.16, 0.29), (0.08, 0.4), (0.06, 0.46),
                              (0.075, 0.49)], 14, jar_m)
    W.link(jar, people)
    W.hold(jar, wp, side='L', pose='front', rot=(1.9, 0, 0), offset=(0.0, -0.05, -0.05))
    jar.scale = (1.35, 1.35, 1.35)
    wp.rotation_euler = (0, 0, heading + 0.8)
    bpy.context.view_layer.update()
    wbase = L3(5.5, 1.7)
    W.walk(wp, [tuple(wbase), tuple(wbase + hd * (D3 + 0.5))], speed=HAUL_SPEED, stride_deg=22, arm_deg=6)
    wp.rotation_euler.z = heading + 0.8                      # half turned toward the camera side as he pours
    wp.location = wbase
    bpy.context.view_layer.update()
    mouth = jar.matrix_world @ Vector((0, 0, 0.49))
    gnd = mouth.copy(); gnd.z = HAUL_Z + 0.02
    gnd += (mouth - wp.matrix_world.translation).normalized() * 0.0
    bm = bmesh.new()
    W._tube(bm, [mouth, mouth.lerp(gnd, 0.5) + Vector((0, 0, 0.03)), gnd], [0.03, 0.025, 0.04], 6)
    st_o = W.bm_to_obj('PourStream', bm, water_pour, people, smooth=True)
    st_o.parent = sled_root
    st_o.matrix_parent_inverse = sled_root.matrix_world.inverted()
    # time-caller on the front of the statue base, facing the crew, arm raised, beating the time
    tc = W.make_person('TimeCaller', 1.7, skin='#8D5A3B', garment='kilt', cloth='#F4F0E4', hair_style='cropped',
                       mats_cache=mc, collection=people, seed=93, pose='raised')
    W.set_pose(tc, 'raised', side='R')
    tc.parent = sled_root; tc.location = (1.55, 0.5, 1.3); tc.rotation_euler = (0, 0, math.pi / 2 - 0.35)
    # overseer with staff on the near side, ahead
    ov = W.make_person('Overseer', 1.72, skin='#8D5A3B', garment='long_kilt', cloth='#F2EEE2', headgear='wig',
                       headgear_color='#14100C', collar_color='#3D8C8A', sandals=True, mats_cache=mc, collection=people, seed=92)
    staff = W.box('Staff', (0.035, 0.035, 1.9), (0, 0, 0), wood)
    W.link(staff, people)
    W.hold(staff, ov, side='L', pose='front', offset=(0, 0, 0.35))
    obase = L3(2.0, 4.0)
    W.walk(ov, [tuple(obase), tuple(obase + hd * (D3 + 0.5))], speed=HAUL_SPEED, stride_deg=22)
    # water-carriers with laden donkeys on the far side
    for i in range(3):
        dk = W.make_donkey('Donkey%d' % i, height=1.05 + 0.05 * i, load='panniers' if i != 1 else 'sacks',
                           collection=people, seed=70 + i)
        a3 = L3(-2.0 + i * 3.4, -6.5 - 0.4 * i); b3 = a3 + hd * 9.0
        W.walk_quadruped(dk, [(a3.x, a3.y, HAUL_Z), (b3.x, b3.y, HAUL_Z)], speed=0.62, end_frame=T3 + 10)
    kp = W.make_person('DonkeyKeeper', 1.64, skin='#6E4428', garment='loincloth', hair_style='shaved', mats_cache=mc,
                       collection=people, seed=95)
    stick = W.box('Stick', (0.025, 0.025, 1.1), (0, 0, 0), wood); W.link(stick, people)
    W.hold(stick, kp, side='L', pose='carry', offset=(0, 0, -0.1), rot=(0.4, 0, 0))
    kbase = L3(-3.5, -7.6)
    W.walk(kp, [tuple(kbase), tuple(kbase + hd * 9.0)], speed=0.62, stride_deg=20)
    # a relief gang waiting beside the road behind the sledge (static)
    rest_t = []
    for i in range(4):
        rp = W.make_person('RestT%d' % i, random.uniform(1.6, 1.7), skin=random.choice(skins), garment='kilt',
                           cloth=random.choice(whites), hair_style=random.choice(['cropped', 'shaved']), mats_cache=mc,
                           collection=people, seed=400 + i, pose=['hand_on_hip', 'arms_down', 'greet', 'arm_forward'][i])
        rest_t.append(W.bake_person(rp, 'RestBaked%d' % i))
    for o in rest_t:
        W.hide_template(o)
    for i in range(10):
        q3 = L3(-random.uniform(8, 22), random.choice([-1, 1]) * random.uniform(5, 9))
        W.instance(random.choice(rest_t), (q3.x, q3.y, HAUL_Z), (0, 0, random.uniform(0, 6.3)), 1.0, people)

    # ---- Shot 5: officials and a lector priest walking along the north face pavement ----
    sash_m = W.mat('Sash', '#FAF8F2', 0.9)
    for i in range(4):
        y0 = HALF + 6
        lector = (i == 0)
        p = W.make_person('Priest%d' % i, 1.68, skin=random.choice(skins), garment='long_kilt',
                          cloth='#F4F0E6', headgear='wig' if i in (2, 3) else None, headgear_color='#14100C',
                          hair_style='shaved' if i < 2 else None, sandals=True,
                          collar_color='#3D8C8A' if i % 2 == 0 else None, mats_cache=mc, collection=people, seed=200 + i)
        if lector:
            sash(p, p['s'], sash_m, 'LectorSash')
            roll = W.box('Papyrus_roll', (0.05, 0.05, 0.3), (0, 0, 0), W.mat('PapRoll', '#E6D9A8', 0.8))
            W.link(roll, people)
            W.hold(roll, p, side='L', pose='front', rot=(1.57, 0, 0))
        d5 = Vector((1, -1, 0)).normalized(); q5 = Vector((1, 1, 0)).normalized()
        a5 = Vector((-HALF - 19, HALF + 19, 0.1)) + d5 * (5.5 + i * 1.3) + q5 * (-1.6 + (i % 2) * 2.4 - i * 0.2)
        W.walk(p, [tuple(a5), tuple(a5 + d5 * 9.0)], speed=0.85)

    # scattered figures at valley temple quay, temple court, plateau (static, distant), varied poses
    statics = []
    poses = [None, 'arm_forward', 'hand_on_hip', 'greet', None, 'arm_forward']
    for i in range(6):
        official = i in (1, 4)
        statics.append(W.make_person('Stat%d' % i, random.uniform(1.6, 1.72), skin=random.choice(skins),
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
            else:
                x = QX + random.uniform(-1, 1) * (QAX - QW * kq - 3)
                y = QY + random.choice([-1, 1]) * (QAY - QW * kq - random.uniform(2, QW - 2))
            z = -QSTEP * kq
        W.instance(random.choice(baked), (x, y, z), (0, 0, random.uniform(0, 6.3)), 1.0, people)
    # quarrymen: men swinging mauls / pounders over the half-cut blocks on the floor and at the faces,
    # and three small gangs dragging blocks on sledges toward the ramp
    qm = []
    for i in range(3):
        qp = W.make_person('Quarryman%d' % i, random.uniform(1.6, 1.7), skin=skins[i * 2], garment='kilt',
                           cloth=whites[i], hair_style='cropped' if i else 'shaved', mats_cache=mc, collection=people,
                           seed=500 + i, pose='raised' if i < 2 else 'arm_forward')
        if i < 2:
            W.set_pose(qp, 'raised', side='R')
        qm.append(W.bake_person(qp, 'QuarrymanBaked%d' % i))
    qp = W.make_person('QHauler', 1.66, skin=skins[1], garment='kilt', cloth=whites[2], hair_style='cropped',
                       mats_cache=mc, collection=people, seed=510)
    W.hold(None, qp, pose='pull', lean_deg=18)
    qh = W.bake_person(qp, 'QHaulerBaked')
    for o in qm + [qh]:
        W.hide_template(o)
    qrnd = random.Random(31)
    for i in range(10):
        for j in range(4):
            if qrnd.random() < 0.45:
                continue
            W.instance(qrnd.choice(qm), (QX - fx + 4 + i * 2.3 + 1.1, QY - fy + 4 + j * 1.7 + 0.8, -QSTEP * 3),
                       (0, 0, qrnd.uniform(0, 6.3)), 1.0, people)
    for i in range(24):
        kq = qrnd.randrange(0, 3)
        x = QX + qrnd.uniform(-1, 1) * (QAX - QW * kq - 6)
        y = QY + qrnd.choice([-1, 1]) * (QAY - QW * (kq + 1) + 1.2)
        W.instance(qrnd.choice(qm), (x, y, -QSTEP * (kq + 1)), (0, 0, qrnd.uniform(0, 6.3)), 1.0, people)
    for (x, y, rz) in [(66, -374.5, 0.4), (69, -373.5, 2.8), (72.5, -375, 1.6), (63, -376, 4.2)]:
        W.instance(qrnd.choice(qm), (x, y, -QSTEP), (0, 0, rz), 1.0, people)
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
    hm = W.make_person('Herdsman', 1.66, skin='#6E4428', garment='loincloth', hair_style='cropped', mats_cache=mc,
                       collection=herd, seed=96, pose='arm_forward')
    hm.location = (1113, 78, max(hz(1113, 78), WATER_Z + 0.3)); hm.rotation_euler = (0, 0, 2.6)

    # ---------------- birds ----------------
    for i in range(4):
        root, wings = W.make_bird('Kite%d' % i, species='kite')
        W.fly_circle(root, wings, (random.uniform(-100, 400), random.uniform(-300, 200)), random.uniform(60, 140),
                     random.uniform(80, 200), period_s=random.uniform(18, 30), phase=random.uniform(0, 6.3), glide=True, flap_hz=0.5)
    # shot 1: sacred ibis skein low over the flood, close to the camera, flying north
    W.flock('egret', 5, (1060, -10, hz(1060, -10) if hz(1060, -10) > WATER_Z else WATER_Z), mode='stand', seed=5,
            name='Egret')
    # kites over the haul road
    for i in range(2):
        root, wings = W.make_bird('KiteH%d' % i, species='kite')
        W.fly_circle(root, wings, (HAUL_S0[0] + 20 * i, HAUL_S0[1] + 40), 30 + 10 * i, 45 + 12 * i, period_s=22,
                     phase=i * 2.0, glide=True, flap_hz=0.4)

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
    C1a = cam_from(B0, 156, 56, 5.5); C1b = cam_from(B1, 164, 46, 5.0)
    A1a = aim_at(C1a, az_of(C1a, (0, 0)) - 8.5, -0.6); A1b = aim_at(C1b, az_of(C1b, (0, 0)) - 8.0, -0.9)
    # sacred ibis skein crossing ~50 m in front of the camera, flying north; Egyptian geese rafting
    cm = ((C1a[0] + C1b[0]) / 2, (C1a[1] + C1b[1]) / 2)
    W.flock('ibis', 9, (cm[0] + 50 * math.cos(math.radians(171)), cm[1] + 50 * math.sin(math.radians(171)), Z + 11.5),
            heading=80, mode='v', frames=8 * 24, seed=3, name='Ibis')
    W.flock('goose', 7, (C1a[0] + 80 * math.cos(math.radians(178)), C1a[1] + 80 * math.sin(math.radians(178)), Z),
            mode='raft', seed=4, name='Goose')
    # closing shot: two officials and a donkey with its keeper walking toward the pyramid, backlit
    u6 = Vector((-math.sin(math.radians(SUN_AZ + 180)), -math.cos(math.radians(SUN_AZ + 180)), 0))
    p6 = Vector((-u6.y, u6.x, 0))
    c6 = Vector((CLOSE_CAM1[0], CLOSE_CAM1[1], 0))
    for i, (fwd, lat, kind) in enumerate([(62, -5.0, 'off'), (63.5, -4.0, 'off'), (66, 3.5, 'keeper')]):
        a6 = c6 + u6 * fwd + p6 * lat; a6.z = hz(a6.x, a6.y)
        b6 = a6 + u6 * 18; b6.z = hz(b6.x, b6.y)
        if kind == 'off':
            f6 = W.make_person('Walker6_%d' % i, 1.7, skin=skins[i], garment='long_kilt', cloth='#F2EEE2', headgear='wig',
                               headgear_color='#14100C', sandals=True, mats_cache=mc, collection=people, seed=700 + i)
        else:
            f6 = W.make_person('Walker6_%d' % i, 1.64, skin='#6E4428', garment='kilt', hair_style='cropped',
                               mats_cache=mc, collection=people, seed=700 + i)
        W.walk(f6, [tuple(a6), tuple(b6)], speed=1.05, stride_deg=22)
    dk6 = W.make_donkey('Donkey6', height=1.08, load='sacks', collection=people, seed=77)
    a6 = c6 + u6 * 68 + p6 * 4.6
    W.walk_quadruped(dk6, [(a6.x, a6.y), ((a6 + u6 * 18).x, (a6 + u6 * 18).y)], speed=1.05, height_fn=height_fn,
                     end_frame=15 * 24 + 5)
    # shot 3: low front three-quarter, 30 deg off the rope axis on the left of the travel line,
    # looking back at the statue with the pyramid behind; slow lateral dolly with the crew
    hd3 = Vector((math.cos(HAUL_HEAD), math.sin(HAUL_HEAD), 0))
    S3 = Vector((HAUL_S0[0], HAUL_S0[1], HAUL_Z))
    lt3 = Vector((-hd3.y, hd3.x, 0))
    C3a = S3 + hd3 * 15.5 + lt3 * 8.0 + Vector((0, 0, 1.3))
    C3b = S3 + hd3 * (15.5 + D3 * 0.85) + lt3 * 6.6 + Vector((0, 0, 1.4))
    A3a = S3 + hd3 * 2.5 - lt3 * 0.6 + Vector((0, 0, 2.6))
    A3b = S3 + hd3 * (D3 + 2.5) - lt3 * 0.6 + Vector((0, 0, 2.7))
    shots = [
        # 1: low over the flood: the stone barge rows downstream, sail struck; camera trucks 65 m
        #    for parallax, the pyramid on the left third of the horizon, ibis skein crossing close
        W.Shot('flood', 0, 8, [(0, C1a, A1a, 50), (8, C1b, A1b, 50)],
               setup=light(-0.55)),
        # 2: harbour: crane up through the palm grove to reveal valley temple, causeway, pyramid
        W.Shot('harbour', 8, 10, [(0, (1205, 95, Z + 3.0), (900, -30, Z + 18), 50),
                                  (4.5, (1214, 78, Z + 13), (700, -30, Z + 24), 46),
                                  (10, (1235, 40, Z + 60), (0, 0, 52), 40)],
               setup=light(-0.45)),
        # 3: the statue transport: long-ish lens, camera tracks with the sledge; crew in the lower
        #    half, the pyramid whole behind them
        W.Shot('haulers', 18, 12, [(0, C3a, A3a, 24), (12, C3b, A3b, 24)], fstop=11.0, shake=0.008,
               setup=light(-0.6)),
        # 4: aerial from the south over the terraced quarry (workers on the benches) to the pyramid
        W.Shot('orbit', 30, 7, [(0, (78, -381, -2.6), (45, -250, 8), 22),
                                (7, (62, -420, 26), (35, -220, 24), 22)],
               setup=light(-0.6)),
        # 5: ground level at the north face, looking up the 51.8 deg slope; priests for scale
        W.Shot('slope', 37, 8, [(0, (-HALF - 19, HALF + 19, 1.1), (-HALF + 15, HALF - 15, 9), 20),
                                (8, (-HALF - 17.5, HALF + 17.5, 1.2), (-75, 75, 40), 20)], shake=0.006,
               setup=light(-0.55)),
        # 6: closing: slow push and crane-down from the east into the pyramid's silhouette; the sun
        #    slips behind the pyramidion (contre-jour), causeway and temple in the foreground
        W.Shot('silhouette', 45, 15, [(0, CLOSE_CAM0, (0, 0, 78), 30),
                                      (15, CLOSE_CAM1, (0, 0, 71), 36)],
               setup=light(-1.1, sun_int=1.0, fog=dict(FOG_DAY, maxf=0.6))),
    ]
    return shots


FOG_DAY = dict(dist=5200, color='#C8AE86', strength=0.6, maxf=0.62, start=350, far=(6000.0, 16000.0))


def _close_cam(d, z):
    """Camera on the line from the apex toward the sun's opposite azimuth (sun behind the apex)."""
    a = math.radians(SUN_AZ + 180)
    return (math.sin(a) * d, math.cos(a) * d, z)


CLOSE_CAM0 = _close_cam(800, 50)
CLOSE_CAM1 = _close_cam(520, 4.5)


def light(expo, sun_int=0.25, fog=None):
    def setup():
        sc = bpy.context.scene
        sc.view_settings.exposure = expo
        try:
            sc.view_settings.use_white_balance = True
            sc.view_settings.white_balance_temperature = WB_TEMP
        except Exception:
            pass
        W.S['sky_node'].sun_intensity = sun_int
        W.set_fog(**(fog or FOG_DAY))
    return setup


WB_TEMP = 7200.0
