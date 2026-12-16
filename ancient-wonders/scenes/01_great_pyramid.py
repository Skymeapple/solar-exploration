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

# haul road (shot 3): the statue is dragged east along y = HAUL_Y on the plateau south of the pyramid
HAUL_Y = -860.0
HAUL_X0 = -14.0                  # sledge centre at frame 1
HAUL_SPEED = 0.42                # m/s
HAUL_Z = 0.4
# quarry south-east of the pyramid (the main Khufu quarry)
QX, QY = 60.0, -335.0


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
    # quarry: terraced cut south-east of the pyramid (worked faces in 3 benches, ~13 m deep)
    rq = np.sqrt(((X - QX) / 115.0) ** 2 + ((Y - QY) / 70.0) ** 2)
    q = np.clip((1.0 - rq) / 0.45, 0.0, 1.0) * 3.0
    bench = np.floor(q) + W.smoothstep(0.86, 1.0, q - np.floor(q))
    z = z - 4.3 * np.minimum(bench, 3.0)
    # haul road: levelled strip for the statue transport
    road = np.exp(-((Y - HAUL_Y) / 16.0) ** 2) * W.smoothstep(-420, -250, X) * W.smoothstep(420, 250, X)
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


def build_statue(granite, gilt):
    """Red-granite striding king (Old Kingdom canon: left foot forward, fists clenched, kilt, white
    crown, false beard, back pillar), ~4.3 m on its base. Returns one baked mesh (front = -Y)."""
    H = 3.9
    st = W.make_person('KingStatue', height=H, skin='#9C5A4E', garment='kilt', cloth='#9C5A4E',
                       hair_style='shaved', hands=True, seed=7)
    s = st['s']
    W.set_pose(st, 'arms_down')
    hipR = bpy.data.objects[st['limbs'][1]]          # +X pivot = anatomical LEFT leg -> forward
    hipL = bpy.data.objects[st['limbs'][0]]
    hipR.rotation_euler.x = -0.30
    hipL.rotation_euler.x = 0.06
    # white crown (hedjet)
    prof = [(0.0, 0.0), (0.104, 0.0), (0.1, 0.05), (0.082, 0.17), (0.062, 0.27), (0.052, 0.32),
            (0.06, 0.37), (0.046, 0.405), (0.0, 0.425)]
    cr = W.lathe('KingCrown', [(r * s, z * s) for r, z in prof], 20, granite)
    cr.location = (0, 0.012 * s, 1.6 * s); cr.parent = st
    for c in st.users_collection:
        if cr.name not in c.objects:
            c.objects.link(cr)
    # false beard
    bd = W.box('KingBeard', (0.035 * s, 0.03 * s, 0.09 * s), (0, -0.075 * s, 1.47 * s), granite)
    bd.parent = st
    # base and back pillar
    bs = W.box('KingBase', (0.62 * s, 1.0 * s, 0.16 * s), (0, -0.05 * s, -0.08 * s), granite)
    bs.parent = st
    bp = W.box('KingPillar', (0.3 * s, 0.1 * s, 1.36 * s), (0, 0.15 * s, 0.68 * s), granite)
    bp.parent = st
    for o in (bd, bs, bp):
        for c in st.users_collection:
            if o.name not in c.objects:
                c.objects.link(o)
    bpy.context.view_layer.update()
    # lift so the base sits at z=0
    st.location.z = 0.16 * s
    ob = W.bake_person(st, 'KingStatueBaked')
    for i in range(len(ob.data.materials)):
        ob.data.materials[i] = granite
    ob.scale = (1.22, 1.22, 1.0)          # stone canon: broad shoulders, arms carved against the body
    return ob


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
    statue_granite = W.mat('StatueGranite', '#9A5848', rough=0.22, spec=0.6, var=0.3, var_scale=60, var_color='#3A2A26')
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

    # quarry: spoil heaps, abandoned blocks and a ramp at the north lip
    blk_m = W.mat('QuarryBlock', '#CDB48C', 0.85, var=0.12, var_scale=1.2)
    for i in range(40):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0.15, 0.75)
        x = QX + math.cos(a) * 115 * rr; y = QY + math.sin(a) * 70 * rr
        W.box('QBlock', (rnd.uniform(1.2, 2.4), rnd.uniform(1.0, 1.8), rnd.uniform(0.8, 1.3)),
              (x, y, hz(x, y) + 0.45), blk_m, rot=(0, 0, rnd.uniform(0, 3.14)))
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        x = QX + math.cos(a) * 150; y = QY + math.sin(a) * 100
        if y > QY + 40:
            continue
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co.x *= rnd.uniform(14, 24); v.co.y *= rnd.uniform(10, 18); v.co.z *= rnd.uniform(3, 5)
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
    skins = ['#8D5A3B', '#6E4428', '#A86F4C', '#7A4E33']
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
    # oars with rowers (rowers face aft, stroke ~2.4 s)
    STROKE = 2.4 * 24
    oar_x = [9.6, 8.2, 6.8, -9.4]
    for i, ox in enumerate(oar_x):
        for sd in (-1, 1):
            bm = bmesh.new()
            a = 0.42
            inb = Vector((0, -sd * 1.25 * math.cos(0.2), 1.25 * math.sin(0.2)))
            outb = Vector((0, sd * 4.6 * math.cos(a), -4.6 * math.sin(a)))
            W._tube(bm, [inb, outb], [0.04, 0.035], 6)
            bdc = outb + Vector((0, sd * 0.25, -0.1))
            bmesh.ops.create_cube(bm, size=1.0, matrix=W.Matrix.Translation(bdc) @
                                  W.Matrix.Rotation(-sd * a, 4, 'X') @ W.Matrix.Diagonal((0.32, 0.9, 0.04, 1)))
            oar = W.bm_to_obj('Oar%d_%d' % (i, sd), bm, wood, boats, smooth=False)
            oar.parent = barge
            oar.location = (ox, sd * beam * 0.44, gun_z)
            oar.rotation_euler = (0, 0, 0)
            oar.keyframe_insert('rotation_euler', frame=1)
            ph = i * 0.25
            _sine_mod(oar, 'rotation_euler', 2, 0.32 * sd, STROKE, phase=ph)
            _sine_mod(oar, 'rotation_euler', 0, 0.09 * sd, STROKE, phase=ph + math.pi / 2)
            rw = W.make_person('Rower%d_%d' % (i, sd), random.uniform(1.62, 1.72), skin=random.choice(skins),
                               garment='kilt', cloth='#E8E2D2', hair_style=random.choice(['cropped', 'shaved']),
                               mats_cache=mc, collection=boats, seed=600 + i * 2 + sd)
            W.hold(None, rw, pose='pull', lean_deg=14)
            rw.parent = barge
            rw.location = (ox - 0.75, sd * (beam * 0.44 - 1.0), deck_z)
            rw.rotation_euler = (math.radians(14), 0, -math.pi / 2)
            rw.keyframe_insert('rotation_euler', index=0, frame=1)
            _sine_mod(rw, 'rotation_euler', 0, math.radians(10), STROKE, phase=ph + math.pi)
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
    sled_root = bpy.data.objects.new('SledRoot', None); W.link(sled_root, people)
    sl_parts = []
    for sy in (-0.8, 0.8):                                    # runners with upturned fronts
        sl_parts.append(W.box('Runner', (5.2, 0.3, 0.32), (0, sy, 0.16), wood))
        sl_parts.append(W.box('RunnerTip', (0.9, 0.3, 0.3), (2.85, sy, 0.38), wood, rot=(0, -0.55, 0)))
    for k in range(6):
        sl_parts.append(W.box('Crossbeam', (0.24, 2.0, 0.2), (-2.2 + k * 0.88, 0, 0.42), wood))
    sl_parts.append(W.box('SledDeck', (3.0, 1.7, 0.08), (0, 0, 0.56), wood))
    statue = build_statue(statue_granite, None)
    statue.location = (0, 0, 0.6); statue.rotation_euler = (0, 0, math.pi / 2)
    sl_parts.append(statue)
    # lashings: ropes from the runner ends over the statue's base and legs
    bm = bmesh.new()
    for sx in (-1.25, 1.25):
        for sy in (-1, 1):
            W._tube(bm, [(sx, sy * 0.85, 0.35), (sx * 0.45, sy * 0.55, 1.15), (sx * 0.2, sy * 0.3, 1.6)], [0.035] * 3, 5)
    W._tube(bm, [(0.95 * math.cos(a), 0.62 * math.sin(a), 1.2) for a in np.linspace(0, 2 * math.pi, 17)], [0.04] * 17, 5)
    sl_parts.append(W.bm_to_obj('Lashing', bm, rope, people, smooth=True))
    # wet patch in front of the runners (water is poured there continuously)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=1.0)
    for v in bm.verts:
        v.co.x *= 1.6; v.co.y *= 1.1
    sl_parts.append(W.bm_to_obj('WetPatch', bm, wet_m, people, loc=(3.9, 0, 0.012)))
    for o in sl_parts:
        o.parent = sled_root
    T3 = 13 * 24
    D3 = HAUL_SPEED * T3 / 24
    sled_root.location = (HAUL_X0, HAUL_Y, HAUL_Z); sled_root.keyframe_insert('location', frame=1)
    sled_root.location = (HAUL_X0 + D3, HAUL_Y, HAUL_Z); sled_root.keyframe_insert('location', frame=1 + T3)
    W._linear_fcurves(sled_root)
    hd = Vector((1, 0, 0))
    heading = math.atan2(-hd.x, hd.y) + math.pi           # walk()'s heading for +X travel

    def place_walker(p, grip_world_rel, side, speed=HAUL_SPEED, stride=16):
        """Set p so that its hand socket `side` sits at grip_world_rel (relative to sled frame-1 position)."""
        p.location = (0, 0, 0)
        p.rotation_euler = (p.get('lean', 0.0), 0, heading)
        bpy.context.view_layer.update()
        so = W.hand_socket(p, side).matrix_world.translation.copy()
        so.z = 0
        base = Vector((HAUL_X0, HAUL_Y, HAUL_Z)) + grip_world_rel - so
        base.z = HAUL_Z
        W.walk(p, [tuple(base), tuple(base + hd * (D3 + 0.5))], speed=speed, stride_deg=stride, arm_deg=10)
        return base

    # 4 ropes x 9 men, men alternate sides of their rope; the gripping hand is on the rope
    ROPES = (-2.4, -0.8, 0.8, 2.4)
    ROW0, ROWD = 4.4, 1.2
    k = 0
    grips = {r: [] for r in ROPES}
    for ri, ry in enumerate(ROPES):
        for row in range(9):
            left = (row + ri) % 2 == 0                         # man on the +Y (left-of-travel) side of the rope
            side = 'L' if left else 'R'                         # 'L' socket = anatomical right hand (-Y side)
            gx = ROW0 + row * ROWD + random.uniform(-0.12, 0.12)
            p = W.make_person('Hauler%d' % k, height=random.uniform(1.6, 1.72), skin=random.choice(skins),
                              garment=random.choice(['kilt', 'kilt', 'loincloth']), cloth='#EDE8DA',
                              hair_style=random.choice(['cropped', 'shaved', 'cropped']), mats_cache=mc,
                              collection=people, seed=k)
            W.hold(None, p, pose='pull', lean_deg=random.uniform(14, 19))
            p.rotation_euler.z = heading
            bpy.context.view_layer.update()
            so_z = W.hand_socket(p, side).matrix_world.translation.z
            place_walker(p, Vector((gx, ry, 0)), side, stride=random.uniform(21, 24))
            grips[ry].append((gx, so_z))
            k += 1
    for ry in ROPES:
        g = sorted(grips[ry])
        hz_ = sum(z for _, z in g) / len(g)
        pts_r = [Vector((2.6, ry * 0.6, 0.45)), Vector((g[0][0] - 0.8, ry, hz_ - 0.12))]
        pts_r += [Vector((gx, ry, gz)) for gx, gz in g]
        pts_r.append(Vector((g[-1][0] + 0.5, ry, g[-1][1] - 0.05)))
        bm = bmesh.new()
        W._tube(bm, pts_r, [0.028] * len(pts_r), 6)
        r_o = W.bm_to_obj('HaulRope%d' % int(ry * 10), bm, rope, people, smooth=True)
        r_o.parent = sled_root
    # water-pourer walking just ahead of the runners, jar tipped, a stream to the sand
    wp = W.make_person('WaterPourer', 1.66, skin='#7A4E33', garment='kilt', hair_style='cropped', mats_cache=mc,
                       collection=people, seed=91)
    jar = W.lathe('PourJar', [(0.0, 0.0), (0.09, 0.02), (0.15, 0.14), (0.14, 0.26), (0.07, 0.36), (0.055, 0.42),
                              (0.065, 0.44)], 14, jar_m)
    W.link(jar, people)
    sock = W.hold(jar, wp, side='L', pose='front', rot=(1.9, 0, 0), offset=(0.0, -0.05, -0.05))
    wp.rotation_euler = (0, 0, heading - 0.25)
    bpy.context.view_layer.update()
    wbase = Vector((HAUL_X0 + 3.55, HAUL_Y, HAUL_Z))
    W.walk(wp, [tuple(wbase), tuple(wbase + hd * (D3 + 0.5))], speed=HAUL_SPEED, stride_deg=22, arm_deg=6)
    wp.rotation_euler.z = heading - 0.35
    # stream: from the jar mouth down to the wet patch, parented to the sledge (moves with it)
    bpy.context.view_layer.update()
    bm = bmesh.new()
    W._tube(bm, [Vector((3.75, 0.2, 1.05)), Vector((3.95, 0.12, 0.6)), Vector((4.0, 0.08, 0.02))],
            [0.025, 0.02, 0.03], 6)
    st_o = W.bm_to_obj('PourStream', bm, water_pour, people, smooth=True)
    st_o.parent = sled_root
    # time-caller standing on the sledge deck in front of the statue, arm raised, clapping the beat
    tc = W.make_person('TimeCaller', 1.68, skin='#8D5A3B', garment='kilt', hair_style='cropped', mats_cache=mc,
                       collection=people, seed=93, pose='raised')
    tc.parent = sled_root; tc.location = (1.15, -0.35, 0.6); tc.rotation_euler = (0, 0, -math.pi / 2 + 0.4)
    # overseer with staff on the near side, a scribe walking with him
    ov = W.make_person('Overseer', 1.72, skin='#8D5A3B', garment='long_kilt', cloth='#F2EEE2', headgear='wig',
                       headgear_color='#14100C', collar_color='#3D8C8A', sandals=True, mats_cache=mc, collection=people, seed=92)
    staff = W.box('Staff', (0.035, 0.035, 1.9), (0, 0, 0), wood)
    W.link(staff, people)
    W.hold(staff, ov, side='L', pose='front', offset=(0, 0, 0.35))
    obase = Vector((HAUL_X0 + 6.5, HAUL_Y - 4.6, HAUL_Z))
    W.walk(ov, [tuple(obase), tuple(obase + hd * (D3 + 0.5))], speed=HAUL_SPEED, stride_deg=22)
    # water-carriers with laden donkeys bringing jars, on the far side
    for i in range(3):
        dk = W.make_donkey('Donkey%d' % i, height=1.05 + 0.05 * i, load='panniers' if i != 1 else 'sacks',
                           collection=people, seed=70 + i)
        x0 = HAUL_X0 + 5.0 + i * 3.4
        W.walk_quadruped(dk, [(x0, HAUL_Y + 11.0 + 0.4 * i, HAUL_Z), (x0 + 9.0, HAUL_Y + 11.0 + 0.4 * i, HAUL_Z)],
                         speed=0.62, end_frame=T3 + 10)
    kp = W.make_person('DonkeyKeeper', 1.64, skin='#6E4428', garment='loincloth', hair_style='shaved', mats_cache=mc,
                       collection=people, seed=95)
    stick = W.box('Stick', (0.025, 0.025, 1.1), (0, 0, 0), wood); W.link(stick, people)
    W.hold(stick, kp, side='L', pose='carry', offset=(0, 0, -0.1), rot=(0.4, 0, 0))
    kbase = Vector((HAUL_X0 + 3.2, HAUL_Y + 12.0, HAUL_Z))
    W.walk(kp, [tuple(kbase), tuple(kbase + hd * 9.0)], speed=0.62, stride_deg=20)
    # a second gang resting / waiting beside the road further on (static)
    rest_t = []
    for i in range(4):
        rp = W.make_person('RestT%d' % i, random.uniform(1.6, 1.7), skin=random.choice(skins), garment='kilt',
                           hair_style=random.choice(['cropped', 'shaved']), mats_cache=mc, collection=people,
                           seed=400 + i, pose=['hand_on_hip', 'arms_down', 'greet', 'arm_forward'][i])
        rest_t.append(W.bake_person(rp, 'RestBaked%d' % i))
    for o in rest_t:
        W.hide_template(o)
    for i in range(9):
        x = HAUL_X0 + 26 + random.uniform(0, 14); y = HAUL_Y + random.choice([-1, 1]) * random.uniform(5, 9)
        W.instance(random.choice(rest_t), (x, y, HAUL_Z), (0, 0, random.uniform(0, 6.3)), 1.0, people)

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
        W.walk(p, [(-HALF + 3 - i * 2.2, y0 + (i % 2) * 1.2, 0.1), (-HALF + 33 - i * 2.2, y0 + (i % 2) * 1.2, 0.1)], speed=0.9)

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
    for i in range(80):
        if i < 30:
            x, y = 800 + random.uniform(-30, 45), -50 + random.uniform(-60, 60); z = -37.5
        elif i < 48:
            x, y = tx + random.uniform(-14, 18), random.uniform(-18, 18); z = 0.1
        elif i < 60:
            # beside the causeway
            x = tx + 24 + random.uniform(0, 150); y = (-9 * (x - tx - 22) / (330 - tx - 22)) + random.choice([-11, 11])
            z = hz(x, y)
        else:
            x, y = QX + random.uniform(-80, 80), QY + random.uniform(-45, 45); z = hz(x, y)
        W.instance(random.choice(baked), (x, y, z), (0, 0, random.uniform(0, 6.3)), 1.0, people)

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
        W.fly_circle(root, wings, (HAUL_X0 + 10 + 20 * i, HAUL_Y + 40), 30 + 10 * i, 45 + 12 * i, period_s=22,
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
    C1a = cam_from(B0, 156, 72, 6.5); C1b = cam_from(B1, 164, 58, 5.5)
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
        W.Shot('haulers', 18, 12, [(0, (HAUL_X0 + 3.0, HAUL_Y - 25.0, HAUL_Z + 1.55), (HAUL_X0 + 3.4, HAUL_Y, HAUL_Z + 2.5), 45),
                                   (12, (HAUL_X0 + 3.0 + D3 * 0.85, HAUL_Y - 24.0, HAUL_Z + 1.6),
                                    (HAUL_X0 + 3.4 + D3 * 0.9, HAUL_Y, HAUL_Z + 2.55), 45)],
               fstop=11.0, shake=0.01, setup=light(-0.7)),
        # 4: wide orbit over the quarry around the SE corner: queens' pyramids, mortuary temple
        W.Shot('orbit', 30, 7, [(0, (430, -360, 62), (35, -80, 40), 24),
                                (7, (230, -520, 85), (30, -90, 42), 24)],
               setup=light(-0.6)),
        # 5: ground level at the north face, looking up the 51.8 deg slope; priests for scale
        W.Shot('slope', 37, 8, [(0, (-HALF - 13, HALF + 16, 1.6), (-60, 61, 30), 18),
                                (8, (-HALF - 18, HALF + 10, 1.65), (-62, 57, 33), 18)], fstop=11, shake=0.01,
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
