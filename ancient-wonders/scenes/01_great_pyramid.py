"""01 - The Great Pyramid of Khufu (Akhet-Khufu), Giza, c. 2560 BCE.

Built from research/01_great_pyramid.md. Origin = pyramid centre at base, +Y north.
Moment: just after completion (yr ~27 of Khufu), mid-October, late inundation,
16:30 solar time: sun elevation ~15 deg, azimuth ~251 deg.
No Khafre/Menkaure pyramids, no Sphinx (later). No camels, horses, wheels, pulleys.
"""
import math, random
import numpy as np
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
    # Mokattam hills on the far eastern horizon
    z = z + W.smoothstep(14000, 20000, X) * (120 + 60 * W.fbm(X, Y, 0.0004, 3, seed=8))
    return z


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


def build(quality):
    W.reset(seed=11)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.12, sun_strength=5.4, aerosol=2.0, air=1.1,
          ground_color='#B89A6E', sun_kelvin=3900)
    W.set_fog(dist=7000, color='#D8C7A8', strength=0.95, maxf=0.9, start=150)

    # ---------------- materials ----------------
    casing = W.mat('TuraCasing', '#EDE6D6', rough=0.3, spec=0.45, var=0.035, var_scale=0.08,
                   courses=dict(h=1.25, w=0.025, depth=0.10, vjoint=2.6, block_var=0.04), bump=0.05, bump_scale=3)
    tip = W.mat('Pyramidion', '#EEE6D2', rough=0.22, spec=0.55, metal=0.0)
    queen_casing = W.mat('QueenCasing', '#E9E1CF', rough=0.35, var=0.04, var_scale=0.1,
                         courses=dict(h=1.0, w=0.02, depth=0.1, vjoint=2.0, block_var=0.05))
    pavement = W.mat('Pavement', '#E4DCC8', rough=0.45, var=0.05, var_scale=0.2,
                     courses=dict(h=1e6, w=0, depth=0), bump=0.05)
    mastaba = W.mat('Mastaba', '#E2D9C4', rough=0.7, var=0.06, var_scale=0.05, dirt=0.25, dirt_color='#B9A98C')
    mudbrick = W.mat('Mudbrick', '#8A6A4A', rough=0.95, var=0.12, var_scale=0.3,
                     courses=dict(h=0.18, w=0.015, depth=0.15, vjoint=0.38))
    granite = W.mat('RedGranite', '#9C5A4E', rough=0.3, var=0.25, var_scale=40, var_color='#3E2C28')
    basalt = W.mat('Basalt', '#3A3A38', rough=0.4, var=0.1, var_scale=3)
    wall_l = W.mat('EnclosureWall', '#DCD2BC', rough=0.75, var=0.06, var_scale=0.1, dirt=0.2)
    ground = W.mat_ground('Plateau', ['#D6B88F', '#BFA074', '#A88E66'], scale=0.006, detail_scale=0.12,
                          slope_rock='#B39169', bump=0.25, bump_scale=0.8,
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

    # causeway: from temple east gate down to the valley temple (bends slightly), roofed corridor
    c0 = (tx + 22, 0, 0.0); c1 = (480, -18, -12.0); c2 = (800, -50, -36.0)
    segment_wall('Causeway1', c0, c1, 18, 6.0, wall_l)
    segment_wall('Causeway2', c1, c2, 18, 6.0, wall_l)
    # valley temple on a quay at the edge of the harbour basin
    vt = W.battered_box('ValleyTemple', 46, 46, 11, 84, (826, -52, -38.2), wall_l)
    W.box('VT_quay', (90, 130, 3), (830, -50, -39.0), W.mat('Quay', '#CDBFA3', 0.8, var=0.08, var_scale=0.2))
    for i in range(6):
        W.box('VT_door_pillar', (1.4, 1.4, 6), (849.5, -60 + i * 3.5, -34.0), granite)

    # queens' pyramids G1a-c and cult pyramid G1d
    for i, (y, b) in enumerate([(-55, 49.0), (-103, 47.0), (-150, 46.0)]):
        W.pyramid('Queen%d' % i, b, b / 2 * SLOPE * 0.98, loc=(190, y, -0.2), mat=queen_casing)
        W.box('QueenChapel%d' % i, (8, 14, 4), (190 + b / 2 + 5, y, 1.7), wall_l)
    W.pyramid('CultPyramid', 21.75, 21.75 / 2 * SLOPE, loc=(138, -138, -0.2), mat=queen_casing)

    # boat pits: two sealed rectangular pits south (covered by limestone slabs), boat-shaped pits east
    for x in (-40, 40):
        for k in range(14):
            W.box('BoatPitSlab', (2.15, 3.0, 0.5), (x - 15 + k * 2.2, -HALF - 10.2 - 8, 0.05), pavement)
    import bmesh
    for (bx, by, ang) in [(tx + 2, 40, 0.0), (tx + 2, -40, 0.0), (330, -32, -0.05)]:
        bm = bmesh.new()
        pts = []
        for k in range(24):
            th = 2 * math.pi * k / 24
            pts.append(bm.verts.new((25 * math.cos(th), 4.5 * math.sin(th) * abs(math.cos(th)) ** 0.2, 0.0)))
        bm.faces.new(pts)
        o = W.bm_to_obj('BoatPit', bm, basalt, loc=(bx, by, 0.12 if bx < 300 else -10.5))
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
            zz = float(height_fn(x, y)) - 0.3
            W.battered_box('MastabaW', lx, ly, h, 76, (x, y, zz), mastaba)
            W.box('MastabaNiche', (0.3, 1.2, 2.4), (x + lx / 2 - 0.55, y - ly * 0.3, zz + 1.4), basalt)
            W.box('MastabaChapel', (4.0, 6.0, 3.0), (x + lx / 2 + 1.6, y - ly * 0.3, zz + 1.5), mudbrick)
    for gx in range(3):
        for gy in range(5):
            x = 240 + gx * 52; y = -60 - gy * 40
            W.battered_box('MastabaE', 20, 32, 6, 76, (x, y, float(height_fn(x, y)) - 0.3), mastaba)
            W.battered_box('MastabaE2', 20, 32, 6, 76, (x + 22, y, float(height_fn(x + 22, y)) - 0.3), mastaba)

    # workers' town (Heit el-Ghurab) low mudbrick blocks to the SSE at the plateau foot
    for i in range(70):
        x = 640 + rnd.uniform(0, 260); y = -1300 + rnd.uniform(-240, 240)
        z = float(height_fn(x, y))
        if z < WATER_Z + 0.4:
            continue
        W.box('TownHouse', (rnd.uniform(6, 14), rnd.uniform(6, 16), rnd.uniform(2.5, 3.5)), (x, y, z + 1.0), mudbrick)
    W.box('WallOfCrow', (10, 200, 10), (560, -1180, float(height_fn(560, -1180)) + 3), W.mat('Crow', '#BFA780', 0.9, var=0.1))

    # ---------------- vegetation on the valley edge, dikes and mounds ----------------
    date_p = [W.make_palm('DatePalm%d' % i, height=random.uniform(10, 14), kind='date', seed=i, mats=(palm_trunk, palm_leaf)) for i in range(2)]
    dom_p = [W.make_palm('DomPalm%d' % i, height=random.uniform(9, 12), kind='dom', seed=10 + i, mats=(palm_trunk, dom_leaf)) for i in range(3)]
    syc = [W.make_tree('Sycamore%d' % i, height=random.uniform(9, 12), crown_r=5.5, kind='broadleaf', seed=20 + i, mats=(tree_bark, syc_leaf)) for i in range(2)]
    aca = [W.make_tree('Acacia%d' % i, height=7, crown_r=4.5, kind='acacia', seed=30 + i, mats=(tree_bark, acacia_leaf)) for i in range(2)]
    pap = [W.make_reeds('Papyrus%d' % i, n=70, radius=2.2, height=3.2, mat=papyrus, seed=40 + i, kind='papyrus') for i in range(2)]
    reeds = [W.make_reeds('Reeds%d' % i, n=90, radius=2.5, height=2.4, mat=papyrus, seed=50 + i) for i in range(2)]
    templates = date_p + dom_p + syc + aca + pap + reeds
    for o in templates:
        W.hide_template(o)
    trees = dom_p * 3 + syc + aca + date_p  # dom palms dominate; date palms sparse
    veg = W.coll('Vegetation')

    def on_land_near_water(rnd):
        for _ in range(60):
            x = rnd.uniform(700, 6000) if rnd.random() < 0.7 else rnd.uniform(700, 1700)
            y = rnd.uniform(-3500, 3500)
            z = float(height_fn(np.array([x]), np.array([y]))[0])
            if WATER_Z + 0.25 < z < WATER_Z + 6.0:
                return x, y
        return 20000, 20000
    W.scatter(trees, 2200, on_land_near_water, height_fn, seed=3, scale=(0.8, 1.2), collection=veg)

    def shoreline(rnd):
        for _ in range(80):
            x = rnd.uniform(720, 3000); y = rnd.uniform(-2500, 2500)
            z = float(height_fn(np.array([x]), np.array([y]))[0])
            if WATER_Z - 0.8 < z < WATER_Z + 0.5:
                return x, y
        return 20000, 20000
    W.scatter(pap + reeds, 700, shoreline, height_fn, seed=4, scale=(0.8, 1.3), collection=veg)
    # a hero grove for the harbour crane shot
    for i in range(22):
        x = 1120 + random.uniform(-60, 80); y = 70 + random.uniform(-60, 60)
        z = float(height_fn(x, y))
        if z > WATER_Z + 0.3:
            W.instance(random.choice(dom_p + date_p[:1]), (x, y, z - 0.1), (0, 0, random.uniform(0, 6.3)), random.uniform(0.9, 1.15), veg)
    # the harbour basin: a dry bank (artificial mound) where the grove stands
    W.terrain  # (bank comes from the edge_bank term in height_fn)

    # fallen limestone along the escarpment
    import bmesh as _bm
    rock_m = W.mat('Rock', '#B39169', 0.9, var=0.2, var_scale=1.5, bump=0.5, bump_scale=4)
    rocks = []
    for i in range(4):
        bm = _bm.new(); _bm.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co *= 1 + 0.3 * random.uniform(-1, 1)
            v.co.z *= 0.6
        r = W.bm_to_obj('RockT%d' % i, bm, rock_m); W.hide_template(r); rocks.append(r)
    def escarp(rnd):
        for _ in range(60):
            x = rnd.uniform(520, 860); y = rnd.uniform(-1500, 1500)
            z = float(height_fn(np.array([x]), np.array([y]))[0])
            if -36 < z < -2:
                return x, y
        return 30000, 30000
    W.scatter(rocks, 900, escarp, height_fn, seed=9, scale=(0.6, 3.0), collection=W.coll('Rocks'))

    # ---------------- boats ----------------
    barge = W.make_boat('StoneBarge', 'egypt_barge', 26, mats=dict(wood=wood, sail=linen, rope=rope), cargo='#E9E1CF')
    barge.location = (2300, -165, WATER_Z)
    barge.rotation_euler = (0, 0, math.pi)  # heading west, toward the harbour
    barge.keyframe_insert('location', frame=1)
    barge.location = (2285, -164, WATER_Z)
    barge.keyframe_insert('location', frame=240)
    W._linear_fcurves(barge)
    for i, (x, y, r) in enumerate([(1450, 180, 2.7), (1600, -260, 0.4), (3400, 500, 3.3), (2900, -900, 1.9),
                                   (1300, -150, 3.6), (4200, 300, 2.2)]):
        b = W.make_boat('Barge%d' % i, 'egypt_barge', random.uniform(16, 24), mats=dict(wood=wood, sail=linen, rope=rope),
                        cargo='#E9E1CF' if i % 2 == 0 else None, sail=(i % 3 != 2))
        b.location = (x, y, WATER_Z); b.rotation_euler = (0, 0, r)
    for i in range(8):
        sk = W.make_boat('Skiff%d' % i, 'skiff', random.uniform(5, 7), mats=dict(wood=W.mat('PapyrusBundle', '#A48F57', 0.85, var=0.15)), sail=False)
        sk.location = (random.uniform(1000, 2600), random.uniform(-600, 600), WATER_Z); sk.rotation_euler = (0, 0, random.uniform(0, 6.3))

    # ---------------- people ----------------
    mc = {}
    skins = ['#8D5A3B', '#6E4428', '#A86F4C', '#7A4E33']
    people = W.coll('People')
    # Shot 3: a gang hauling a sledge with a casing block across the plateau (south-east)
    cam3 = Vector((-25, -400, 1.5)); aim3 = Vector((-10, 0, 60))
    dirv = (aim3 - cam3); dirv.z = 0; dirv.normalize()
    perp = Vector((dirv.y, -dirv.x, 0))
    centre = cam3 + dirv * 22
    sl_start = centre - perp * 11; sl_end = centre + perp * 15
    head = perp  # hauling direction
    sledge_parts = []
    sl = W.box('Sledge', (3.4, 1.6, 0.35), (0, 0, 0.18), wood)
    blk = W.box('CasingBlock', (2.2, 1.4, 1.25), (0, 0, 0.98), W.mat('BlockTura', '#EAE3D1', 0.5, var=0.05, var_scale=2))
    import bpy
    sled_root = bpy.data.objects.new('SledRoot', None); W.link(sled_root, people)
    for o in (sl, blk):
        o.parent = sled_root
    sled_root.rotation_euler = (0, 0, math.atan2(head.y, head.x))
    z3 = float(height_fn(centre.x, centre.y))
    sled_root.location = (sl_start.x, sl_start.y, z3); sled_root.keyframe_insert('location', frame=1)
    sled_root.location = (sl_end.x, sl_end.y, z3); sled_root.keyframe_insert('location', frame=int(26 / 0.45 * 24))
    W._linear_fcurves(sled_root)
    # haulers: 2 ropes x 8 men
    k = 0
    for row in range(8):
        for side in (-1, 1):
            off = head * (4 + row * 1.25) + Vector((-head.y, head.x, 0)) * side * 0.9
            p = W.make_person('Hauler%d' % k, height=random.uniform(1.6, 1.72), skin=random.choice(skins),
                              garment=random.choice(['kilt', 'loincloth']), cloth='#EDE8DA', mats_cache=mc,
                              collection=people, seed=k)
            W.walk(p, [(sl_start + off).to_tuple(), (sl_end + off).to_tuple()], speed=0.45, stride_deg=20, arm_deg=8)
            for kp_obj in [p]:
                kp_obj.location.z = z3
            for fc in W.fcurves_of(p):
                if fc.data_path == 'location' and fc.array_index == 2:
                    for kp in fc.keyframe_points:
                        kp.co.y = z3
            k += 1
    # ropes
    for side in (-1, 1):
        bm = bmesh.new()
        a = Vector((1.7, side * 0.5, 0.5)); b = Vector((1.7 + 4 + 7 * 1.25, side * 0.9, 1.0))
        W._tube(bm, [a, b], [0.03, 0.03], 5)
        r = W.bm_to_obj('Rope%d' % side, bm, rope); r.parent = sled_root
    # water-pourer at the front of the sledge, overseer walking alongside
    wp = W.make_person('WaterPourer', 1.66, skin='#7A4E33', garment='kilt', mats_cache=mc, collection=people, seed=91)
    W.walk(wp, [(sl_start + head * 2.4).to_tuple(), (sl_end + head * 2.4).to_tuple()], speed=0.45, arm_deg=4)
    ov = W.make_person('Overseer', 1.7, skin='#8D5A3B', garment='long_kilt', cloth='#F2EEE2', headgear='wig',
                       headgear_color='#14100C', collar_color='#3D8C8A', mats_cache=mc, collection=people, seed=92)
    W.walk(ov, [(sl_start - perp * 2 + Vector((-head.y, head.x, 0)) * 3).to_tuple(), (sl_end - perp * 2 + Vector((-head.y, head.x, 0)) * 3).to_tuple()], speed=0.45)
    for o in (wp, ov):
        for fc in W.fcurves_of(o):
            if fc.data_path == 'location' and fc.array_index == 2:
                for kp in fc.keyframe_points:
                    kp.co.y = z3

    # Shot 5: officials and a lector priest walking along the north face pavement
    for i in range(4):
        y0 = HALF + 6
        p = W.make_person('Priest%d' % i, 1.68, skin=random.choice(skins), garment='long_kilt' if i else 'sheath',
                          cloth='#F4F0E6', headgear='wig' if i != 1 else None, headgear_color='#14100C',
                          collar_color='#3D8C8A' if i % 2 == 0 else None, mats_cache=mc, collection=people, seed=200 + i)
        W.walk(p, [(-HALF + 3 - i * 2.2, y0 + (i % 2) * 1.2, 0.1), (-HALF + 33 - i * 2.2, y0 + (i % 2) * 1.2, 0.1)], speed=0.9)
    # scattered figures at valley temple quay, temple court, plateau (static, distant)
    statics = []
    for i in range(6):
        statics.append(W.make_person('Stat%d' % i, random.uniform(1.6, 1.72), skin=random.choice(skins),
                                     garment=random.choice(['kilt', 'kilt', 'long_kilt']), headgear=random.choice([None, 'wig']),
                                     headgear_color='#14100C', mats_cache=mc, collection=people, seed=300 + i))
    baked = [W.bake_person(s, 'StaticPerson%d' % i) for i, s in enumerate(statics)]
    for b in baked:
        W.hide_template(b)
    for i in range(70):
        if i < 30:
            x, y = 800 + random.uniform(-30, 45), -50 + random.uniform(-60, 60); z = -37.5
        elif i < 45:
            x, y = tx + random.uniform(-14, 18), random.uniform(-18, 18); z = 0.1
        else:
            x, y = random.uniform(150, 600), random.uniform(-700, -250); z = float(height_fn(x, y))
        W.instance(random.choice(baked), (x, y, z), (0, 0, random.uniform(0, 6.3)), 1.0, people)

    # ---------------- birds ----------------
    for i in range(5):
        root, wings = W.make_bird('Kite%d' % i, span=1.5, color='#3A2E24')
        W.fly_circle(root, wings, (random.uniform(-100, 400), random.uniform(-300, 200)), random.uniform(60, 140),
                     random.uniform(80, 200), period_s=random.uniform(18, 30), phase=random.uniform(0, 6.3), glide=True, flap_hz=0.5)
    for i in range(9):  # egrets / ibises low over the flood, flying north in a line
        root, wings = W.make_bird('Ibis%d' % i, span=1.1, color='#ECE8E0')
        x0 = 2050 + i * 3.5; y0 = -260 - i * 2.5
        W.fly_line(root, wings, (x0, y0, WATER_Z + 10 + i * 0.3), (x0 - 40, y0 + 300, WATER_Z + 14), 240, flap_hz=2.2)

    # ---------------- shots (60 s total) ----------------
    Z = WATER_Z
    def expo(v):
        def f():
            bpy.context.scene.view_settings.exposure = v
        return f
    shots = [
        # 1: low aerial over the flood behind a stone barge, pyramid glinting on the horizon
        W.Shot('flood', 0, 10, [(0, (2398, -180, Z + 9), (0, 0, 40), 35),
                                (10, (2380, -177, Z + 8), (0, 0, 42), 36)], fstop=None, setup=expo(-1.0)),
        # 2: harbour basin crane-up through palms to reveal valley temple, causeway, pyramid
        W.Shot('harbour', 10, 10, [(0, (1205, 95, Z + 3.0), (900, -30, Z + 20), 50),
                                   (10, (1235, 40, Z + 62), (0, 0, 55), 40)], setup=expo(-0.7)),
        # 3: long lens, hauling crew in front of the casing (compression)
        W.Shot('haulers', 20, 10, [(0, (cam3.x - 2, cam3.y, cam3.z + z3), (centre.x - 1, centre.y, z3 + 2.6), 60),
                                   (10, (cam3.x + 4, cam3.y + 1, cam3.z + z3 + 0.3), (centre.x + 5, centre.y, z3 + 3.4), 60)],
               fstop=8.0, shake=0.012),
        # 4: wide orbit around the SE corner: queens' pyramids, mortuary temple, boat pits
        W.Shot('orbit', 30, 10, [(0, (420, -260, 55), (40, -40, 45), 24),
                                 (5, (330, -390, 68), (30, -50, 45), 24),
                                 (10, (190, -470, 82), (20, -40, 48), 24)]),
        # 5: ground level at the north face, looking up the 51.8 deg slope; priests for scale
        W.Shot('slope', 40, 10, [(0, (-HALF - 13, HALF + 16, 1.6), (-60, 61, 30), 18),
                                 (10, (-HALF - 19, HALF + 9, 1.65), (-62, 56, 34), 18)], fstop=11, shake=0.012),
        # 6: pull-back aerial west over the mastaba field, sun behind camera, shadow east
        W.Shot('pullback', 50, 10, [(0, (-420, 60, 70), (60, 0, 50), 35),
                                    (10, (-820, 140, 170), (120, -10, 30), 28)]),
    ]
    return shots
