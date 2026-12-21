"""02 - The Hanging Gardens of Babylon, c. 580 BCE (Nebuchadnezzar II).

Built from research/02_hanging_gardens.md. Origin = centre of the garden footprint at
city ground level, +Y north, +X east. The gardens (120 x 120 m, 5 tiers, top ~23 m)
step up from the Euphrates river wall (W) to the Southern Palace (E), on the palace's
W/NW riverfront (Reade's placement). Mid-April, ~1 h before sunset: sun elev 12 deg,
azimuth 280 deg (WNW); dusk pull-back at elev 5 deg.

Lifting machinery (r2, director's decision): a RELAY OF SHADUFS climbs the W faces. River
shadufs fill a cistern on the quay ledge; a culvert and channel feed a basin at the foot of the
gardens; on every tier one shaduf lifts to a landing built against the arcade pier and a second
lifts over the parapet into a basin on the terrace above, whose channel feeds the next relay and
finally the header tank on the top terrace. The shaduf is the only lifting device securely
attested in Neo-Babylonian/Assyrian art. NO Archimedes screw, NO chain-of-pots.
West bank (r2): the inner city straddles the river (Herodotus 1.180): a walled western quarter
with a quay wall, the Imgur-Enlil continued west and a stone-pier bridge ~46 m S of Etemenanki
(as in film 08).
Roofing of the galleries: shallow segmental brick vaults behind round-arched arcades
(Strabo's vaults), soil ~1.6 m deep on top, plain baked brick (#C4A06A) with dark
bitumen joints; glazed brick only on the Ishtar Gate, throne room and ziggurat shrine.
"""
import math, random
import bpy, bmesh
import numpy as np
import wonders as W
from wonders import Vector, Matrix

SUN_ELEV, SUN_AZ = 12.0, 280.0
RENDER = dict(exposure=0.0)
GAL_E = (160.0, 35.0, 30.0)     # r6: gallery fill cards ArchSky / ArchSkyB / ArchSkyC (W); r5 300 / 140 / 110
# subjects for lib/motion_check.py (flags crops > 10 %)
SUBJECTS = {'terrace': ['Courtier_wrap', 'Lady_wrap', 'Courtier_hair', 'Lady_headshawl'],   # upper bodies
            # r5: GardenBlock is a render-hidden box proxy of the terraced block (tiers + crowns, z 0-32)
            'plain': ['GardenBlock'], 'reveal': ['GardenBlock'], 'dusk': ['GardenBlock'],
            'rack': ['Etemenanki0', 'Etemenanki_Shrine']}

# ---------------- garden geometry ----------------
NT = 5                      # tiers
TH = 4.6                    # tier rise
SET_W = 11.0                # set-back on the river (W) side
SET_NS = 8.0                # set-back on the N and S flanks
HALF = 60.0                 # half footprint (120 x 120 m)
EAST = 60.0                 # palace side (tiers run up to the palace wall)
T = 1.6                     # arcade (outer) wall thickness
GAL = 3.1                   # gallery passage width (Diodorus: 10 ft)
INSET = T + GAL             # core set back from the face
PARA_H, PARA_T = 0.9, 0.8   # parapet
ARCH_W, ARCH_SPRING = 3.0, 2.1
BAY = 9.9                   # arch rhythm
VAULT_SPRING, VAULT_RISE = 3.7, 0.6
WATER_Z = -4.2
RIVER_WALL_X = -100.0       # outer (river) face of the quay wall
RIVER_WALL_TOP = 6.0
LEDGE_TOP = -3.0
ZIG = (-20.0, -900.0)       # Etemenanki
GATE = (300.0, 222.0)       # Ishtar Gate (on the inner wall line)
INNER_WALL_Y = 222.0
STAIR_X = (18.5, 21.5)
WALK_X = 20.0                # N-S walk on the top terrace, leading to the stair head
# shot-5 camera path (x, y) start -> end: starts ~3.5 m behind the strollers and lets them walk away
# (camera travel ~45 % of theirs) while arcing 1.85 m east and panning ~5 deg back onto them
T5_CAM = ((WALK_X - 0.95, 16.2), (WALK_X + 0.9, 12.8))
WEST_QUAY_X = -236.0       # river face of the west-bank quay wall (inner city, western quarter)
WEST_WALL_X = -1050.0      # west wall of the western quarter
CITY_S = -1250.0           # south wall line
BRIDGE_Y = -946.0          # stone-pier bridge, ~46 m S of Etemenanki's centre (as in 08)


def xw(i):
    return -HALF + SET_W * i


def ys(i):
    return HALF - SET_NS * i


def ztop(i):
    return TH * (i + 1)


def river_xc(Y):
    Y = np.asarray(Y, dtype=float)
    a = np.abs(Y)
    wig = W.smoothstep(1300, 2600, a) * 260 * np.sin((Y - 1300 * np.sign(Y)) / 1500.0)
    return -168.0 + wig


def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    xc = river_xc(Y)
    d = np.abs(X - xc)
    # east bank inside the city is the quay wall (x=-100) near the site; natural bank far away
    halfw = np.where(np.abs(Y) < 1250, np.where(X > xc, RIVER_WALL_X - 6 - xc, 68.0), 68.0)
    halfw = np.where(X > xc, np.where(np.abs(Y) < 1250, halfw, 66.0), 68.0)
    bank = W.smoothstep(halfw - 2, halfw + 14, d)
    bed = -9.0
    flat = 0.25 * W.fbm(X, Y, 0.01, 3, seed=2) + 0.5 * W.fbm(X, Y, 0.0015, 3, seed=3) * W.smoothstep(1500, 3000, np.abs(X) + np.abs(Y))
    z = bed + (9.0 + flat) * bank
    # inside the river wall the city ground is level
    city = ((X > RIVER_WALL_X + 1.0) | ((X < WEST_QUAY_X - 6.0) & (X > WEST_WALL_X - 8.0) & (Y > CITY_S - 8.0) & (Y < INNER_WALL_Y + 12.0))) & (np.abs(Y) < 1250)
    z = np.where(city, np.maximum(z, 0.0) * 0 + 0.0 + 0.05 * W.fbm(X, Y, 0.05, 2, seed=5), z)
    return z


# ---------------------------------------------------------------------------
# mesh accumulators (one object per material keeps the object count low)
# ---------------------------------------------------------------------------
BMS = {}
BMS_N = {}
BM_CHUNK = 400       # bmesh ops slow down as a bmesh grows: start a new chunk every 400 calls


def bm_of(key):
    n, cur = BMS_N.get(key, (0, key))
    if n >= BM_CHUNK:
        cur = '%s#%d' % (key, len([k for k in BMS if k.split('#')[0] == key]))
        n = 0
    BMS_N[key] = (n + 1, cur)
    if cur not in BMS:
        BMS[cur] = bmesh.new()
    return BMS[cur]


def add_box(key, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3:
        return
    bmesh.ops.create_cube(bm_of(key), size=1.0,
                          matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @
                          Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))


def add_quads(key, pts_grid):
    """pts_grid: list of rows of xyz; adds quad faces between consecutive rows."""
    bm = bm_of(key)
    rows = [[bm.verts.new(p) for p in r] for r in pts_grid]
    for a, b in zip(rows[:-1], rows[1:]):
        for k in range(len(a) - 1):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))


def add_poly_prism(key, poly_uz, ax, v0, v1):
    """Extrude a convex polygon given in (u, z) along v from v0 to v1. ax='X': u->x, v->y."""
    bm = bm_of(key)
    def P(u, v, z):
        return (u, v, z) if ax == 'X' else (v, u, z)
    f0 = [bm.verts.new(P(u, v0, z)) for u, z in poly_uz]
    f1 = [bm.verts.new(P(u, v1, z)) for u, z in poly_uz]
    bm.faces.new(f0); bm.faces.new(list(reversed(f1)))
    n = len(poly_uz)
    for k in range(n):
        bm.faces.new((f0[k], f0[(k + 1) % n], f1[(k + 1) % n], f1[k]))


def flush(mats):
    objs = {}
    for key, bm in BMS.items():
        objs[key] = W.bm_to_obj('M_' + key, bm, mats[key.split('#')[0]])
    BMS.clear(); BMS_N.clear()
    return objs


# ---------------------------------------------------------------------------
# terraces
# ---------------------------------------------------------------------------

def arcade_face(axis, u0, u1, vf, s, z0, gal_lo, gal_hi, para_gaps=(), key='brick'):
    """One terrace face: arcade wall + gallery vault + cornice + parapet.

    axis 'Y': the face runs along Y (west face, v = x); axis 'X': runs along X (N/S faces, v = y).
    s: outward sign along v. Wall occupies v in [vf, vf - s*T]. Returns opening centres (u)."""
    H = TH
    def P(u, v, z):
        return (v, u, z) if axis == 'Y' else (u, v, z)
    def box_uv(ua, ub, va, vb, za, zb, k=key):
        (x0, y0, _), (x1, y1, _) = P(ua, va, 0), P(ub, vb, 0)
        add_box(k, x0, x1, y0, y1, za, zb)
    vi = vf - s * T          # inner face of the arcade wall
    vb = vf - s * INSET      # core face
    # openings on the BAY rhythm, centred in the gallery range
    span = gal_hi - gal_lo - 4.0
    n = max(1, int(span / BAY) + 1)
    c0 = (gal_lo + gal_hi) / 2 - (n - 1) * BAY / 2
    cs = [c0 + k * BAY for k in range(n)]
    # piers (full height)
    edges = [u0] + sum([[c - ARCH_W / 2, c + ARCH_W / 2] for c in cs], []) + [u1]
    for a, b in zip(edges[0::2], edges[1::2]):
        box_uv(a, b, vf, vi, z0, z0 + H)
    # spandrels + arch soffits
    r = ARCH_W / 2
    zs = z0 + ARCH_SPRING
    NA = 10
    for c in cs:
        for v in (vf, vi):
            row_arc = [P(c - r * math.cos(math.pi * k / NA), v, zs + r * math.sin(math.pi * k / NA)) for k in range(NA + 1)]
            row_top = [P(c - r * math.cos(math.pi * k / NA), v, z0 + H) for k in range(NA + 1)]
            add_quads(key, [row_arc, row_top])
        add_quads(key, [[P(c - r * math.cos(math.pi * k / NA), vf, zs + r * math.sin(math.pi * k / NA)) for k in range(NA + 1)],
                        [P(c - r * math.cos(math.pi * k / NA), vi, zs + r * math.sin(math.pi * k / NA)) for k in range(NA + 1)]])
    # gallery: segmental vault + slab over it
    R = (GAL ** 2 / 4 + VAULT_RISE ** 2) / (2 * VAULT_RISE)
    prof = []
    NV = 16
    for k in range(NV + 1):
        w = GAL * k / NV
        z = z0 + VAULT_SPRING + math.sqrt(max(0, R * R - (w - GAL / 2) ** 2)) - (R - VAULT_RISE)
        prof.append((vi - s * w, z))
    # r6 (light review): the brick courses are procedural in object Z. On the flat crown of a segmental
    # vault Z hardly changes, so the middle 1.1 m of every vault fell inside ONE course: a smooth band with
    # two hard joint lines along its edges (the "dark slot" along the crown in shot 4). Each vault vertex
    # now carries 'arcz' = spring height + arc length along the profile, and the vault material reads
    # its courses from it (see fix_vault_courses), so the courses follow the curve evenly to the crown.
    bm = bm_of('vault')
    lay = bm.verts.layers.float.get('arcz') or bm.verts.layers.float.new('arcz')
    arc = [0.0]
    for (v0_, z0_), (v1_, z1_) in zip(prof, prof[1:]):
        arc.append(arc[-1] + math.hypot(v1_ - v0_, z1_ - z0_))
    ra = [bm.verts.new(P(gal_lo, v, z)) for v, z in prof]
    rb = [bm.verts.new(P(gal_hi, v, z)) for v, z in prof]
    for k in range(len(prof)):
        ra[k][lay] = rb[k][lay] = z0 + VAULT_SPRING + arc[k]
    for k in range(len(prof) - 1):
        bm.faces.new((ra[k], ra[k + 1], rb[k + 1], rb[k]))
    box_uv(gal_lo, gal_hi, vi, vb, z0 + VAULT_SPRING + VAULT_RISE, z0 + H)
    # cornice band and parapet (with optional gaps)
    box_uv(u0, u1, vf + s * 0.18, vf - s * 0.6, z0 + H - 0.35, z0 + H)
    segs = [(u0, u1)]
    for g0, g1 in para_gaps:
        new = []
        for a, b in segs:
            if g1 <= a or g0 >= b:
                new.append((a, b))
            else:
                if g0 > a: new.append((a, g0))
                if g1 < b: new.append((g1, b))
        segs = new
    for a, b in segs:
        box_uv(a, b, vf, vf - s * PARA_T, z0 + H, z0 + H + PARA_H)
        box_uv(a, b, vf + s * 0.08, vf - s * (PARA_T + 0.08), z0 + H + PARA_H, z0 + H + PARA_H + 0.12, 'coping')
    return cs


def fix_vault_courses(vmat):
    """r6: route the vault material's course pattern through the 'arcz' attribute (arc length) instead
    of object Z (see arcade_face)."""
    nt = vmat.node_tree
    att = nt.nodes.new('ShaderNodeAttribute'); att.attribute_name = 'arcz'; att.attribute_type = 'GEOMETRY'
    n = 0
    for nd in nt.nodes:
        if nd.type == 'SEPXYZ':
            for lk in list(nd.outputs['Z'].links):
                to = lk.to_socket
                nt.links.remove(lk)
                nt.links.new(att.outputs['Fac'], to)
                n += 1
    return n


def build_terraces():
    """Returns dict with strips for planting, faces for drapes."""
    strips, faces = [], []
    for i in range(NT):
        x_w, y_s, z0 = xw(i), ys(i), TH * i
        H = TH
        gy = y_s - INSET
        # W face (runs along Y)
        cw = arcade_face('Y', -y_s, y_s, x_w, -1, z0, -gy, gy)
        faces.append(('W', i, cw, x_w, -y_s, y_s))
        gx0 = x_w + INSET
        gap = [STAIR_X] if True else []
        stair_gap = [(STAIR_X[0] - 0.2, STAIR_X[1] + 0.2)]
        cn = arcade_face('X', x_w + T, EAST, y_s, 1, z0, gx0, EAST - 1.0)
        cs_ = arcade_face('X', x_w + T, EAST, -y_s, -1, z0, gx0, EAST - 1.0, para_gaps=stair_gap)
        faces.append(('N', i, cn, y_s, x_w, EAST))
        faces.append(('S', i, cs_, -y_s, x_w, EAST))
        # core
        add_box('brick', x_w + INSET, EAST, -gy, gy, z0, z0 + H)
        add_box('brick', x_w + T, x_w + INSET, gy, y_s - T, z0, z0 + H)
        add_box('brick', x_w + T, x_w + INSET, -y_s + T, -gy, z0, z0 + H)
        # soil strips (top of this tier not covered by the next one)
        zt = z0 + H
        if i < NT - 1:
            xn, yn = xw(i + 1), ys(i + 1)
            ylo = -(y_s - PARA_T)
            sw = (x_w + PARA_T, xn, ylo, y_s - PARA_T, zt)
            sn = (xn, EAST, yn, y_s - PARA_T, zt)
            ss = (xn, EAST, ylo, -yn, zt)
            for (a, b, c, d, z) in (sw, sn, ss):
                # r6 (light review): the soil slab started 0.35 m down (z0 + 4.25), BELOW the gallery vault
                # crown (z0 + 4.3), so its dark underside poked through the crown of every gallery: the
                # hard-edged "slot" along the vault in shot 4. It now starts above the vault slab.
                add_box('soil', a, b, c, d, z - 0.25, z + 0.04)
            strips.append(dict(tier=i, side='W', rect=sw, back=('x', xn)))
            strips.append(dict(tier=i, side='N', rect=sn, back=('y', yn)))
            strips.append(dict(tier=i, side='S', rect=ss, back=('y', -yn)))
        else:
            r = (x_w + PARA_T, EAST, -(y_s - PARA_T), y_s - PARA_T, zt)
            add_box('soil', r[0], r[1], r[2], r[3], zt - 0.25, zt + 0.04)     # r6: clear of the vault crown
            strips.append(dict(tier=i, side='T', rect=r, back=None))
    # podium plinth / pavement around the foot
    add_box('pave', -HALF - 3, EAST, -HALF - 3, HALF + 3, -0.3, 0.06)
    # monumental stair on the S flank (Strabo), climbing the set-backs to the top terrace
    slope = TH / SET_NS
    y_start = -HALF - SET_NS
    y_end = -ys(NT - 1)
    ztop_ = ztop(NT - 1)
    nsteps = int(ztop_ / 0.25)
    for k in range(nsteps):
        z = (k + 1) * 0.25
        yk = y_start + z / slope
        add_box('stair', STAIR_X[0], STAIR_X[1], yk - 0.43, y_end, z - 0.25 - 0.6, z)
    for xs_ in ((STAIR_X[0] - 0.5, STAIR_X[0]), (STAIR_X[1], STAIR_X[1] + 0.5)):
        bm = bm_of('brick')
        L = (y_end - y_start)
        v = []
        for (yy, zz) in ((y_start, -0.2), (y_end, ztop_ - 0.2), (y_end, ztop_ + 1.0), (y_start, 1.0)):
            v.append((yy, zz))
        f0 = [bm.verts.new((xs_[0], yy, zz)) for yy, zz in v]
        f1 = [bm.verts.new((xs_[1], yy, zz)) for yy, zz in v]
        bm.faces.new(f0); bm.faces.new(list(reversed(f1)))
        for k in range(4):
            bm.faces.new((f0[k], f0[(k + 1) % 4], f1[(k + 1) % 4], f1[k]))
    # header tank on the top terrace (SW), filled by the last shaduf of the relay
    tx0, ty0 = xw(NT - 1) + 2.0, -ys(NT - 1) + 2.0
    zt = ztop(NT - 1)
    add_box('brick', tx0, tx0 + 7, ty0, ty0 + 0.6, zt, zt + 1.2)
    add_box('brick', tx0, tx0 + 7, ty0 + 4.4, ty0 + 5, zt, zt + 1.2)
    add_box('brick', tx0, tx0 + 0.6, ty0, ty0 + 5, zt, zt + 1.2)
    add_box('brick', tx0 + 6.4, tx0 + 7, ty0, ty0 + 5, zt, zt + 1.2)
    add_box('bitumen', tx0 + 0.6, tx0 + 6.4, ty0 + 0.6, ty0 + 4.4, zt, zt + 0.3)
    return strips, faces, (tx0, ty0, zt)


# ---------------------------------------------------------------------------
# vegetation helpers
# ---------------------------------------------------------------------------

def make_blob_cluster(name, n, spread, height, r_rng, mat, seed, flat=0.6, sub=2, disp=0.35, leaves=0, leaf_size=0.12, core=True, lobed=False, hi=False):
    rnd = random.Random(seed)
    bm = bmesh.new()
    for k in range(n):
        a = rnd.uniform(0, 6.283); rr = spread * math.sqrt(rnd.random())
        rad = rnd.uniform(*r_rng)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, rad * flat * 0.6 + rnd.uniform(0, height)))
        m = Matrix.Translation(c) @ Matrix.Diagonal((rad, rad, rad * flat, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=m)
    ob = W.bm_to_obj(name, bm, mat, smooth=True)
    d = ob.modifiers.new('d', 'DISPLACE')
    tex = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tex.noise_scale = 0.35
    d.texture = tex; d.strength = disp
    W.apply_modifiers(ob)
    if leaves:
        ob = leafify(ob, mat, leaves, leaf_size, seed + 1, only=not core, lobed=lobed, hi=hi)
    return ob


def make_drape(name, width, length, mats, seed, shape='leaf'):
    """Vine / caper curtain hanging from z=0 down; spread along local X, thin in Y (outward = -Y)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    leaf, flower = mats
    ns = max(4, int(width / 0.45))
    for k in range(ns):
        x = -width / 2 + width * (k + rnd.uniform(0.1, 0.9)) / ns
        L = length * rnd.uniform(0.45, 1.0)
        nb = max(3, int(L / 0.32))
        for j in range(nb):
            t = j / nb
            rad = 0.42 * (1 - 0.55 * t) * rnd.uniform(0.75, 1.2)
            c = Vector((x + rnd.uniform(-0.12, 0.12), -0.25 - 0.35 * math.sin(t * 2.2) + rnd.uniform(-0.1, 0.1), 0.25 - t * L))
            m = Matrix.Translation(c) @ Matrix.Diagonal((rad, rad * 0.75, rad * 1.25, 1))
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=m)
    # mass along the parapet top
    for k in range(int(width / 0.6)):
        x = -width / 2 + (k + 0.5) * 0.6
        m = Matrix.Translation((x, 0.1, 0.35)) @ Matrix.Diagonal((0.55, 0.6, 0.45, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=m)
    ob = W.bm_to_obj(name, bm, leaf, smooth=True)
    d = ob.modifiers.new('d', 'DISPLACE')
    tex = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tex.noise_scale = 0.25
    d.texture = tex; d.strength = 0.22
    W.apply_modifiers(ob)
    ob = leafify(ob, leaf, int(width * length * 110), 0.15 if shape != 'lobed' else 0.13, seed + 7, shape=shape, droop=0.6)
    if flower is not None:
        bm2 = bmesh.new()
        for k in range(int(width * 4)):
            m = Matrix.Translation((rnd.uniform(-width / 2, width / 2), -0.55 + rnd.uniform(-0.15, 0.1), rnd.uniform(-length * 0.7, 0.3)))
            bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=0.08, matrix=m)
        fo = W.bm_to_obj(name + '_f', bm2, flower)
        ob = W.join([ob, fo], name)
    return ob


def _cordate_outline(nv=26, teeth=17, tooth=0.018, deep=0.0):
    """Vitis-like leaf outline in (along, across) units of the blade length: rounded, 5 shallow lobes,
    small teeth, a deep petiolar sinus at the base (origin = petiole junction). deep > 0: palmate
    5-lobed blade whose sinuses cut in by `deep` of the radius (hero spray)."""
    pts = []
    for j in range(nv):
        ph = -math.pi + 2 * math.pi * (j + 0.5) / nv          # 0 = tip direction
        if deep > 0:
            lobe = (0.5 + 0.5 * math.cos(5 * ph)) ** 0.45          # rounded lobes, narrow sinuses
            r = 0.5 * (1.0 - deep + deep * lobe) * (1 - 0.15 * abs(ph) / math.pi) + tooth * (abs(math.cos(0.5 * teeth * ph)) - 0.5)
        else:
            r = 0.5 * (1.0 + 0.16 * math.cos(5 * ph) * (1 - 0.6 * abs(ph) / math.pi)) + tooth * (abs(math.cos(0.5 * teeth * ph)) - 0.5)
        r *= 1.0 - 0.62 * math.exp(-((abs(ph) - math.pi) / 0.32) ** 2)   # petiolar sinus
        pts.append((0.42 + r * math.cos(ph), 0.95 * r * math.sin(ph)))
    return pts


CORDATE = _cordate_outline(48, 25, 0.03)          # r4 drape outline (kept for reference; r5 uses VITIS below)


# r5 (nature review): Vitis blade -- 5 lobes with the middle lobe longest, wider than long (w/l ~1.1),
# a deep OPEN petiolar sinus, 3-5 irregular forward-pointing teeth per lobe (+-40 % in size). Several
# variants per spray so no two neighbouring leaves share an outline.
def vitis_outline(seed=0, nv=150, tooth=0.075, wl=1.1):
    """Vitis vinifera blade, (along, across) in blade-length units, origin at the petiole junction."""
    rnd = random.Random(seed)
    # lobes: (centre angle, length, angular half-width); middle lobe longest
    jit = lambda a: a * rnd.uniform(0.92, 1.08)
    lobes = [(0.0, 1.0, 0.42)]
    for s in (-1, 1):
        lobes.append((s * jit(0.85), jit(0.86), 0.36))
        lobes.append((s * jit(1.8), jit(0.64), 0.32))
    base = 0.62   # r6 (nature): side sinuses shallower (were 0.46: deeply cut, read as maple)
    def body(ph):
        r = base
        for (a, L, w) in lobes:
            d = (ph - a + math.pi) % (2 * math.pi) - math.pi
            r = max(r, base + (L - base) * max(0.0, 1 - (abs(d) / (w * 1.5)) ** 1.7))   # r6: rounded lobe tips (were acuminate)
        # deep open petiolar sinus at the base (ph = +-pi)
        dd = math.pi - abs(ph)
        r *= 1.0 - 0.88 * math.exp(-(dd / 0.55) ** 2)
        return r
    # irregular teeth: walk the outline, 3-5 teeth per lobe -> about 4 * 5 = 20-24 teeth round the blade
    ntooth = rnd.randint(22, 26)
    step = 2 * math.pi * 0.82 / ntooth
    edges = [-math.pi * 0.82 + (i + (rnd.uniform(-0.3, 0.3) if 0 < i < ntooth else 0)) * step for i in range(ntooth + 1)]
    amps = [tooth * rnd.uniform(0.6, 1.4) for _ in edges]
    def teeth(ph):
        if abs(ph) > math.pi * 0.82:
            return 0.0
        for i in range(len(edges) - 1):
            if edges[i] <= ph < edges[i + 1]:
                t = (ph - edges[i]) / (edges[i + 1] - edges[i])
                # asymmetric tooth: slow rise toward the tip side, sharp drop
                return 0.8 * amps[i] * math.sin(math.pi * t) ** 0.6     # r6: broad, blunt teeth
        return 0.0
    pts = []
    for j in range(nv):
        ph = -math.pi + 2 * math.pi * (j + 0.5) / nv
        r = body(ph) + teeth(ph) * body(ph)
        pts.append((r * math.cos(ph), wl * r * math.sin(ph)))
    # normalise: blade length (along) = 1, origin at petiole junction (the sinus base)
    us = [p[0] for p in pts]
    umin, umax = min(us), max(us)
    j0 = min(range(nv), key=lambda j: abs(abs(-math.pi + 2 * math.pi * (j + 0.5) / nv) - math.pi))
    u0 = pts[j0][0]
    L = umax - umin
    return [((u - u0) / L, v / L) for u, v in pts], -u0 / L     # outline, polar centre (star-shaped about it)

VITIS = [vitis_outline(s_, nv=48) for s_ in range(6)]            # drapes / canopy / figs (r6: 72 -> 48 verts, ~2 per tooth; render time)
VITIS_HI = [vitis_outline(10 + s_, nv=150) for s_ in range(8)]   # hero spray (shot 6)


_TK_VIS_HORIZON = W._visible_horizon


def _visible_horizon_02(cam, dmax):
    """r5: the toolkit's visible-horizon fog clamp (made for dune deserts) reads the river bank 60-80 m
    away as the ground horizon for the river-level cameras (quay, reveal: the analytic terrain under the
    water is the river bed at -9 m), pulls the near-ground fog ramp in to 20-200 m and buries the
    gardens and the quay in a fog wall. Here a 'visible horizon' nearer than 1.5 km is ignored; the
    toolkit's h-based clamp still applies."""
    dv = _TK_VIS_HORIZON(cam, dmax)
    return dv if (dv is None or dv > 1500.0) else None


W._visible_horizon = _visible_horizon_02


_TK_PALM_TRUNK = W._palm_trunk


def _palm_trunk_fine(bm, p0, lean_xy, h, r0, r1, rnd, boots=True, course=0.24, segs=14, k_r=0.69):
    """Local date-palm trunk (structure review r3): the toolkit trunk is 0.64 m across with a coarse
    zig-zag boot silhouette. Here the radius is k_r x the toolkit's (0.32->0.22 m at the foot), the
    leaf-base rings are twice as dense and their radial relief is halved, so the edge reads as texture."""
    p0 = Vector(p0)
    r0 *= k_r; r1 *= k_r
    segs = 18
    # r6 (structure review): a slight S-bow (up to 0.1 m) across the lean, so trunks are not straight posts
    ba = rnd.uniform(0, 2 * math.pi); bow = rnd.uniform(0.06, 0.11)
    bx, by = math.cos(ba) * bow, math.sin(ba) * bow
    def centre(t):
        sb = math.sin(2 * math.pi * t) * (1 - 0.3 * t)
        return p0 + Vector((lean_xy[0] * t * t * h + bx * sb, lean_xy[1] * t * t * h + by * sb, t * h))
    specs = []
    n = max(6, int(h / (course * 0.5)))
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t
        ragged = 1.0 + 0.10 * max(0.0, (t - 0.85) / 0.15)
        specs.append((centre(t), r * (0.975 + 0.015 * math.sin(i * 2.7)), 0.0 if i % 2 == 0 else 0.5))
        if i < n:
            specs.append((centre((i + 0.62) / n), r * 1.08 * ragged, 0.5 if i % 2 == 0 else 0.0))
    lay = bm.verts.layers.float.get(W.LEAF_AO_ATTR) or bm.verts.layers.float.new(W.LEAF_AO_ATTR)
    rings = []
    for j, (c, r, off) in enumerate(specs):
        outer = boots and j % 2 == 1
        ring = []
        for k in range(segs):
            tipv = outer and (k + j // 2) % 2 == 0
            rr = r * (1.035 if tipv else 0.985) if outer else r
            v = bm.verts.new(c + Vector((math.cos(2 * math.pi * (k + off) / segs) * rr,
                                         math.sin(2 * math.pi * (k + off) / segs) * rr, 0)))
            v[lay] = 0.0 if tipv else (0.4 if outer else 0.7)
            ring.append(v)
        rings.append(ring)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    return specs[-1][0]


def fine_palm(name, k_r=0.69, **kw):
    """W.make_palm with the local slimmer, finer trunk (the toolkit function is swapped in only for this call)."""
    W._palm_trunk = lambda *a, **k: _palm_trunk_fine(*a, k_r=k_r, **k)
    try:
        return W.make_palm(name, **kw)
    finally:
        W._palm_trunk = _TK_PALM_TRUNK


def leafify(ob, leaf_mat, n, size, seed, elong=0.55, out=0.04, only=False, lobed=False, **kw):
    """Leaf cards on the leaf-material faces. lobed / shape='lobed': rounded cordate grape leaves
    (scene-local outline, as nature review asked); other shapes use the toolkit leafify."""
    hi = kw.pop('hi', False)
    if not (lobed or kw.get('shape') == 'lobed'):
        return W.leafify(ob, leaf_mat, n, size, seed, elong=elong, out=out, only=only, **kw)
    droop = kw.get('droop', 0.35)
    src_mat = kw.get('src_mat', leaf_mat)       # r6: sample another material's faces (limb tips)
    zmin, rmin = kw.get('zmin', -1e9), kw.get('rmin', 0.0)
    jit_m = kw.get('jitter', size * 0.4)          # r6: absolute jitter (m) for limb-tip clusters
    rnd = random.Random(seed)
    me = ob.data
    idx = [i for i, m in enumerate(me.materials) if m == src_mat]
    polys = [(Vector(p.center), Vector(p.normal), p.area) for p in me.polygons if p.material_index in idx
             and p.center.z > zmin and math.hypot(p.center.x, p.center.y) > rmin]
    if not polys:
        return ob
    cum = np.cumsum([a for _, _, a in polys])
    bm = bmesh.new()
    for k in range(int(n)):
        c, nrm, _ = polys[int(np.searchsorted(cum, rnd.random() * cum[-1]))]
        if nrm.length < 1e-6:
            continue
        t = nrm.orthogonal().normalized()
        t = Matrix.Rotation(rnd.uniform(0, 6.283), 3, nrm) @ t
        t = (t + nrm * rnd.uniform(-0.3, 0.5) + Vector((0, 0, -droop))).normalized()
        b = nrm.cross(t).normalized()
        L = size * rnd.uniform(0.75, 1.3)
        o = c + nrm * size * rnd.uniform(-0.2, 0.9) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jit_m
        cup = rnd.uniform(0.0, 0.12)
        fold = rnd.uniform(0.04, 0.10)      # r5: blade folded along the midrib (vein crease catches light)
        outline, cu = rnd.choice(VITIS_HI if hi else VITIS)
        vs = []
        for (u, v) in outline:
            vs.append(bm.verts.new(o + t * (u * L) + b * (v * L) + nrm * (cup * L * (v * v) * 2.0 + fold * L * abs(v))))
        cv = bm.verts.new(o + t * (cu * L))           # polar centre: fan triangulation keeps the fold
        ring = vs
        for j in range(len(ring)):
            bm.faces.new((cv, ring[j], ring[(j + 1) % len(ring)]))
    nm = ob.name
    lo = W.bm_to_obj(nm + '_lv', bm, leaf_mat)
    if only:
        bpy.data.objects.remove(ob, do_unlink=True)
        lo.name = nm
        return lo
    return W.join([ob, lo], nm)


def bed_herb(name, mat, flower_mat=None, radius=0.35, height=0.3, seed=0, leaf_size=0.06, flowers=0.08,
             density=1.0, shape='leaf'):
    """r5 (nature/structure reviews): garden herb clump that does not read as a mossy cushion. 6-10
    small overlapping blobs of mixed heights plus 3-5 upright sprigs give an irregular silhouette;
    the core is displaced (cloud noise 0.15 m) and culled inside the overlaps; 30 % of the leaf cards
    sit up to 3 card-lengths outside the skin and 10 % inside it. shape='blade' gives leek / garlic
    straps instead of leaves."""
    rnd = random.Random(seed)
    blobs = []
    for k in range(rnd.randint(6, 10)):
        a = rnd.uniform(0, 2 * math.pi); rr = radius * 0.72 * math.sqrt(rnd.random())
        rad = radius * rnd.uniform(0.2, 0.42)
        h = height * rnd.uniform(0.45, 1.2)
        blobs.append((Vector((math.cos(a) * rr, math.sin(a) * rr, h * 0.5)), (rad, rad * rnd.uniform(0.7, 1.0), h * 0.5)))
    for k in range(rnd.randint(3, 5)):          # upright sprigs breaking the dome outline
        a = rnd.uniform(0, 2 * math.pi); rr = radius * rnd.uniform(0.2, 0.75)
        h = height * rnd.uniform(1.0, 1.45)
        rad = radius * rnd.uniform(0.08, 0.14)
        blobs.append((Vector((math.cos(a) * rr, math.sin(a) * rr, h * 0.55)), (rad, rad, h * 0.45)))
    W.leaf_ao(mat)
    cr = W._crown(name, blobs, mat, disp=0.08 * radius / 0.35, noise=0.15, sub=2, cull=True)
    n = int(density * 1600 * (radius / 0.35) ** 2)
    if shape == 'blade':
        cr = W.leafify(cr, mat, n, leaf_size * 2.2, seed + 1, elong=0.1, shape='blade', droop=-0.6, spread=0.35,
                       outer=0.3, outer_dist=leaf_size * 2.5, inner=0.1)
    else:
        cr = W.leafify(cr, mat, n, leaf_size, seed + 1, elong=0.45, droop=0.1, spread=0.7,
                       outer=0.3, outer_dist=leaf_size * 3.0, inner=0.1)
    if flower_mat is not None and flowers > 0:
        cr = W.leafify(cr, mat, int(n * flowers), leaf_size * 0.7, seed + 2, elong=0.95, shape='round', droop=-0.2,
                       card_mat=flower_mat, spread=0.9, outer=0.4, outer_dist=leaf_size * 2.0)
    cr.name = name
    W._set_ao(cr, (0, 0, height * 0.4), radius, 0.45, flat=height / max(radius, 0.05))
    return cr


def ragged(ob, mat, n, size, seed, dist):
    """r5: an extra pass of outlier leaf cards round a lobed crown (sampled on its leaf faces and pushed
    up to `dist` m outward, 20 % inward), so the overlapping lobes merge into one irregular mass instead
    of reading as separate green balls."""
    return W.leafify(ob, mat, n, size, seed, elong=0.6, droop=0.3, spread=0.8, outer=0.75, outer_dist=dist,
                     inner=0.2, inner_dist=dist)


def add_flowers(tree, name, mat, n, centre_z, rad, rz, seed, size=0.12):
    rnd = random.Random(seed)
    bm = bmesh.new()
    for k in range(n):
        a = rnd.uniform(0, 6.283); e = rnd.uniform(-0.6, 1.0)
        p = Vector((math.cos(a) * rad * math.cos(e), math.sin(a) * rad * math.cos(e), centre_z + rz * math.sin(e)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=size, matrix=Matrix.Translation(p))
    fo = W.bm_to_obj(name + '_fl', bm, mat)
    return W.join([tree, fo], name)


# ---------------------------------------------------------------------------
# people helpers
# ---------------------------------------------------------------------------
SKINS = ['#C49A73', '#A87A55', '#8E6342', '#7A5235', '#B08560']


def _ellipsoid(bm, c, r, segs=12):
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(6, segs // 2), radius=1.0,
                              matrix=Matrix.Translation(c) @ Matrix.Diagonal((r[0], r[1], r[2], 1)))


def _attach(root, objs):
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        for c in root.users_collection:
            c.objects.link(o)
        o.parent = root


def babylonian_extras(root, name, mc, female, shawl_col, fringe_col, hair_col='#17110D', veil_col=None, curls=True):
    """Scene-side upgrades of the toolkit 'babylonian' figure (people review r2):
    - the narrow diagonal shawl band is replaced by a BROAD fringed wrap wound 1.5 turns round the body
      from under the arms (z 1.27) to the knees (z ~0.7), fringe along its lower edge, hem fringe kept;
    - curled_babylonian (curls=True, now unused: the toolkit builds two overlapping curl rows since r4): two rows of nape curls;
    - women: the head-shawl's back panel falls to mid-back with folds."""
    s = root.get('s', 1.0)
    fw, hipw = (0.86, 1.08) if female else (1.0, 1.0)
    rebuild_sleeves(root, name)
    for ch in list(root.children):
        if ch.name.startswith(name + '_shawl') or ch.name.startswith(name + '_fringe'):
            bpy.data.objects.remove(ch, do_unlink=True)
    def M(key, col, rough=0.85):
        k = (key, col)
        if k not in mc:
            mc[k] = W.mat('%s_%s' % (key, col), col, rough=rough, var=0.08, var_scale=25)
        return mc[k]
    out = []
    # r6 (people review [major]): the r5 wrap was two flat horizontal bands standing 3.4-4.8 cm off the
    # body with square cut ends (cardboard layers). Now a true spiral (Neo-Assyrian diagonal): 1.5 turns
    # whose band rises 0.12*s across the back from the right hip (-X) to the left shoulder (+X), laid
    # 0.01*s over the robe (sampled from the draped robe mesh, so it rides over its folds), with tucked,
    # tapered ends, soft folds and a 0.008*s rolled upper edge.
    robe = bpy.data.objects.get(name + '_g')
    NA_, ZB_ = 48, 0.02 * s
    rmax = {}
    if robe is not None:
        mw = root.matrix_world.inverted() @ robe.matrix_world
        for v in robe.data.vertices:
            p_ = mw @ v.co
            k_ = (int(math.floor(p_.z / ZB_)), int(math.floor((math.atan2(p_.y, p_.x) % (2 * math.pi)) / (2 * math.pi) * NA_)))
            rmax[k_] = max(rmax.get(k_, 0.0), math.hypot(p_.x, p_.y))
    def robe_r(th, zz):
        kz, ka = int(math.floor(zz / ZB_)), int(math.floor((th % (2 * math.pi)) / (2 * math.pi) * NA_))
        return max([rmax.get((kz + dz, (ka + da) % NA_), 0.0) for dz in (-1, 0, 1) for da in (-1, 0, 1)])
    bm = bmesh.new(); N, R = 144, 6
    TURN = 3 * math.pi
    BAND = 0.19
    grid = []
    for j in range(R):
        row = []
        for i in range(N + 1):
            th = TURN * i / N
            u = i / N
            end = min(1.0, th / 0.5, (TURN - th) / 0.35)          # tucked start, tapered hanging end
            zc = 1.13 - 0.30 * u + 0.03 * math.cos(th)          # 0.1 drop per half turn + tilt: 0.16 rise across the back (0.12 read level)
            hb = 0.5 * BAND * (0.35 + 0.65 * end)
            z = zc + hb * (1 - 2 * j / (R - 1)) - 0.004 * math.sin(7 * th + 1.3 * j)
            rx, ry = W._body_r(z, fw, hipw)
            ang = math.atan2(math.sin(th) * ry, math.cos(th) * rx)
            rb = math.hypot(math.cos(th) * rx, math.sin(th) * ry) * s
            rr = max(rb + 0.01 * s, robe_r(ang, z * s) + 0.007 * s)
            rr += 0.003 * s * (0.5 + 0.5 * math.sin(11 * th + j)) * (j / (R - 1))   # soft folds toward the lower edge
            rr -= 0.006 * s * (1 - end)                          # ends tuck in against the robe
            row.append(bm.verts.new((math.cos(ang) * rr, math.sin(ang) * rr, z * s)))
        grid.append(row)
    for a, b in zip(grid, grid[1:]):
        for i in range(N):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    edge = [Vector(v.co) for v in grid[-1]]
    top = [Vector(v.co) for v in grid[0]]
    o = W.bm_to_obj(name + '_wrap', bm, M('shawl', shawl_col, 0.88), smooth=True)
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.004 * s; sol.offset = -1.0
    out.append(o)
    bmr = bmesh.new()                                            # rolled upper edge
    rpts = [p_ + Vector((p_.x, p_.y, 0)).normalized() * 0.002 * s for p_ in top[2:-2]]
    W._tube(bmr, rpts, [0.004 * s] * len(rpts), 6)
    out.append(W.bm_to_obj(name + '_wrapedge', bmr, M('shawl', shawl_col, 0.88), smooth=True))
    bmf = bmesh.new()
    for i in range(0, N + 1, 1):
        th = TURN * i / N
        c = edge[i] - Vector((0, 0, 0.03 * s))
        bmesh.ops.create_cube(bmf, size=1, matrix=Matrix.Translation(c) @ Matrix.Rotation(th, 4, 'Z') @
                              Matrix.Diagonal((0.009 * s, 0.006 * s, 0.06 * s, 1)))
    for k in range(64):
        th = 2 * math.pi * k / 64
        rh = max(math.hypot(0.226 * math.cos(th), 0.175 * math.sin(th)) * s, robe_r(th, 0.075 * s) + 0.004 * s)   # r6: rides on the draped hem
        bmesh.ops.create_cube(bmf, size=1, matrix=Matrix.Translation(Vector((rh * math.cos(th), rh * math.sin(th), 0.075 * s))) @
                              Matrix.Rotation(th, 4, 'Z') @ Matrix.Diagonal((0.011 * s, 0.01 * s, 0.055 * s, 1)))
    out.append(W.bm_to_obj(name + '_fringe2', bmf, M('fringe', fringe_col, 0.6)))
    if curls:
        bmc = bmesh.new()
        for (z, Rr, n_) in ((1.395, 0.122, 9), (1.345, 0.118, 8)):
            for k in range(n_):
                a = math.pi * (0.12 + 0.76 * k / (n_ - 1))
                _ellipsoid(bmc, Vector((Rr * math.cos(a), 0.02 + Rr * math.sin(a), z)) * s, Vector((0.035, 0.035, 0.035)) * s, 10)
        out.append(W.bm_to_obj(name + '_curls', bmc, M('hairC', hair_col, 0.55), smooth=True))
    if veil_col:
        # r5: the toolkit head-shawl flares to a 0.49 m bell at z 1.36 (a lampshade over the shoulders);
        # pull its lower rows in so it follows the neck and trapezius and meets the back panel below
        hso = bpy.data.objects.get(name + '_headshawl')
        if hso is not None:
            for v in hso.data.vertices:
                z = v.co.z / s
                if z < 1.56:
                    t_ = W.smoothstep(1.56, 1.36, z)
                    v.co.x *= 1.0 - 0.26 * t_
                    v.co.y = 0.016 * s + (v.co.y - 0.016 * s) * (1.0 - 0.14 * t_)
            hso.data.update()
        # r5 (people review): the r4 panel was a 0.5 m-wide half-tube from the head down = a box with
        # square shoulders and straight sides (the "red bottle"). Now it follows the body: narrow behind
        # the head, sloping over the trapezius to the shoulder blades (inside the deltoids, so the arms
        # and shoulders read beside it), tapering x0.8 toward the waist, the lower edge flaring 2 cm and
        # the hem dipping 5 cm in a curve at the centre; 3 vertical fold ridges grow toward the hem.
        prof = [(1.52, 0.085, 0.085), (1.46, 0.14, 0.11), (1.41, 0.185, 0.135), (1.30, 0.19, 0.15),
                (1.15, 0.165, 0.142), (1.02, 0.152, 0.138)]
        def pr(z):
            for (z0, w0, d0), (z1, w1, d1) in zip(prof, prof[1:]):
                if z >= z1:
                    t_ = (z0 - z) / (z0 - z1)
                    return w0 + (w1 - w0) * t_, d0 + (d1 - d0) * t_
            return prof[-1][1], prof[-1][2]
        # r6 (people review): the r5 panel still read as a smooth, evenly lit slab. Five fold ridges now
        # (0.012*s deep at the shoulder blades, growing to 0.02*s at the hem, broad troughs between them,
        # slightly irregular spacing), and the lower 20 % swings +-0.02 rad with the walk (shape key
        # 'swing', keyed by animate_veil_swing()).
        bmv = bmesh.new(); U, V = 64, 16
        rows = []
        RIDGES = [0.24, 0.37, 0.5, 0.62, 0.77]          # ridge positions across the panel (0..1)
        def fold(a):
            q = (a / math.pi - 0.15) / 0.7
            return sum(math.exp(-((q - rc) / 0.045) ** 2) for rc in RIDGES) - 0.35 * sum(
                math.exp(-((q - (r0 + r1) / 2) / 0.04) ** 2) for r0, r1 in zip(RIDGES, RIDGES[1:]))
        for j in range(V):
            t = j / (V - 1)
            z = 1.52 - 0.50 * t
            hw, dp = pr(z)
            fl = 0.02 * max(0.0, (t - 0.8) / 0.2)       # lower edge flares out
            dep = (0.012 + 0.008 * t) * min(1.0, t / 0.25)   # folds start below the nape
            rows.append([bmv.verts.new((
                (hw + fl) * fw / 0.86 * math.cos(a) * s,
                (0.03 + (dp + fl) * math.sin(a) + dep * fold(a) + 0.004 * t * math.sin(11 * a)) * s,
                (z - 0.05 * t * t * math.sin(a) ** 2 - 0.012 * t * math.cos(5 * a)) * s))   # hem dips 5 cm at the centre
                for a in [math.pi * (0.15 + 0.7 * i / (U - 1)) for i in range(U)]])
        for a_, b_ in zip(rows, rows[1:]):
            for i in range(U - 1):
                bmv.faces.new((a_[i], a_[i + 1], b_[i + 1], b_[i]))
        vo = W.bm_to_obj(name + '_veilback', bmv, mc.get(('veil', veil_col)) or M('veil', veil_col), smooth=True)
        sv = vo.modifiers.new('sol', 'SOLIDIFY'); sv.thickness = 0.008 * s
        # swing shape key: the lower 20 % of the panel rotates 0.02 rad about a hinge at 80 % height
        vo.shape_key_add(name='Basis')
        kb = vo.shape_key_add(name='swing'); kb.slider_min = -1.0
        z_h = (1.52 - 0.50 * 0.8) * s
        for v, kv in zip(vo.data.vertices, kb.data):
            if v.co.z < z_h:
                d_ = z_h - v.co.z
                kv.co = Vector((v.co.x, v.co.y + 0.02 * d_ * 2.5, v.co.z))   # 0.02 rad x lever, exaggerated x2.5 for the 0.1 m lever
        # r6 (coordinator): rolled front edge on the head-shawl's face opening (it was a raw shell edge)
        if hso is not None:
            me_ = hso.data
            cnt = {}
            for e in me_.edges:
                cnt[e.key] = 0
            for pl in me_.polygons:
                for ek in pl.edge_keys:
                    cnt[ek] = cnt.get(ek, 0) + 1
            bmh = bmesh.new()
            for (i0, i1), c_ in cnt.items():
                p0, p1 = me_.vertices[i0].co, me_.vertices[i1].co
                if c_ == 1 and p0.y < 0.02 * s and p1.y < 0.02 * s and min(p0.z, p1.z) > 1.37 * s:
                    W._tube(bmh, [Vector(p0) + Vector((0, -0.002 * s, 0)), Vector(p1) + Vector((0, -0.002 * s, 0))], [0.006 * s, 0.006 * s], 6)
            if len(bmh.verts):
                he = W.bm_to_obj(name + '_hoodedge', bmh, mc.get(('veil', veil_col)) or M('veil', veil_col), smooth=True)
                he.parent = hso.parent; he.matrix_parent_inverse = hso.matrix_parent_inverse.copy()
                he.location = hso.location; he.rotation_euler = hso.rotation_euler
                for c in list(he.users_collection):
                    c.objects.unlink(he)
                for c in hso.users_collection:
                    c.objects.link(he)
            else:
                bmh.free()
        out.append(vo)
    _attach(root, out)
    return root


def rebuild_sleeves(root, name):
    """r6 (people review [major]): the toolkit 'babylonian' short sleeve is an open 12-sided cylinder
    (r 0.056-0.062*s, flat-cut end) standing off the upper arm: a box on the shoulder from behind.
    Replaced in place (same object, parent and material) by a sleeve that starts over the deltoid at
    0.06*s, tapers to 0.048*s (r6 first try 0.07 -> 0.055 read as puffed sleeves), has 4 soft folds, a hem cut on a 15 deg slant (lower at the back and
    outside) and a rounded, rolled hem that turns in toward the arm."""
    s = root.get('s', 1.0)
    for sd, side in (('L', -1), ('R', 1)):
        o = bpy.data.objects.get(name + '_sleeve' + sd)
        if o is None:
            continue
        bm = bmesh.new()
        NS, NR = 20, 9
        cx, cy = side * 0.010 * s, 0.006 * s
        rows = []
        # r7 (people review [major]: "square shoulder pads"): the open, level top ring at z -0.005*s stood
        # 1-2 cm outside the deltoid as a flat shoulder line with hard corners. The sleeve body now starts
        # 0.03*s lower with a narrower top (0.060 -> 0.052*s, still tapering to 0.048*s at the same hem), and
        # an extra shoulder-cap ring (r 0.045*s, centred slightly inboard) above it follows the trapezius
        # slope (0.025*s higher on the neck side than at the shoulder point), so the cloth blends into the
        # cloth-coloured deltoid / robe instead of ending in a shelf.
        cap = []
        for i in range(NS):
            a = 2 * math.pi * i / NS
            ca, sa = math.cos(a), math.sin(a)
            u_ = -side * ca                                   # +1 on the neck side, -1 at the shoulder point
            r = 0.045 * s
            cap.append(bm.verts.new((-side * 0.004 * s + ca * r * 0.92, cy + sa * r, -0.012 * s + 0.0125 * s * u_)))
        rows.append(cap)
        for j in range(NR):
            t = j / (NR - 1)
            for_hem = []
            for i in range(NS):
                a = 2 * math.pi * i / NS
                ca, sa = math.cos(a), math.sin(a)
                slant = math.tan(math.radians(15)) * 0.055 * s * (0.6 * sa + 0.8 * side * ca)   # back (+Y) and outside lower
                z = -0.035 * s - t * (0.16 * s) - t * slant
                r = (0.052 - 0.004 * t) * s * (1 + 0.04 * math.sin(4 * a + 0.7) * t)
                if j == NR - 1:
                    r -= 0.004 * s                       # hem turns in toward the arm
                rx_ = r * (1.0 if j > 1 else 0.92)
                # r7: the top row is centred on the shoulder pivot, flush (+2 mm) with the toolkit's round
                # shoulder (r 0.058*s) at z -0.035*s, and drifts out to cx with the arm toward the hem
                for_hem.append(bm.verts.new((cx * t + ca * rx_, cy + sa * r, z)))
            rows.append(for_hem)
        for a_, b_ in zip(rows, rows[1:]):
            for i in range(NS):
                bm.faces.new((a_[i], a_[(i + 1) % NS], b_[(i + 1) % NS], b_[i]))
        hem = [Vector(v.co) for v in rows[-1]]
        W._tube(bm, hem + [hem[0], hem[1]], [0.0045 * s] * (NS + 2), 6)     # rolled hem
        me = o.data
        bm.to_mesh(me); bm.free()
        me.shade_smooth()
        for md in list(o.modifiers):
            if md.type == 'SOLIDIFY':
                md.thickness = 0.004 * s


COURT_CLOTH = ['#8E2F25', '#2E3F6E', '#D8CCAE', '#6E5A2E', '#9C6B2E']


def person(name, mc, coll, kind='gardener', seed=0, pose=None):
    """Neo-Babylonian figures from the toolkit: long fringed robe + wrapped fringed shawl + belt
    (garment='babylonian'), shoulder-length curled hair and square beard, fillet; women with an open
    head-shawl (face visible); labourers in a short kilt or tunic, bare feet."""
    rnd = random.Random(seed)
    sk = rnd.choice(SKINS)
    if kind == 'courtier':
        cl = rnd.choice(COURT_CLOTH)
        sh = rnd.choice([c for c in COURT_CLOTH if c != cl])
        fr = rnd.choice(['#C79A3A', '#D8CCAE', '#8E2F25'])
        r = W.make_person(name, rnd.uniform(1.68, 1.76), skin=sk, garment='babylonian', cloth=cl,
                          shawl_color=sh, fringe_color=fr,
                          belt_color=rnd.choice(['#5A3A22', '#8E2F25', '#C79A3A']),
                          hair_style='curled_babylonian', headgear='fillet',
                          headgear_color=rnd.choice(['#C9A23A', '#8E2F25', '#E8E1CC']), hair='#17110D',
                          sandals=True, pose=pose, hands='open', mats_cache=mc, collection=coll, seed=seed)
        return babylonian_extras(r, name, mc, False, sh, fr, curls=False)
    if kind == 'lady':
        cl = rnd.choice(['#2E3F6E', '#8E2F25', '#C79A3A', '#D8CCAE', '#5E6E3A'])
        sh = rnd.choice(['#8E2F25', '#2E3F6E', '#E3DAC2'])
        hs = rnd.choice([c for c in ['#E3DAC2', '#C9B48A', '#8E2F25'] if c != cl])   # r5: veil never the robe colour
        r = W.make_person(name, rnd.uniform(1.56, 1.64), skin=sk, garment='babylonian', cloth=cl, female=True,
                          shawl_color=sh, fringe_color='#C79A3A', belt_color='#8E2F25', hair_style='long',
                          head_shawl=hs, sandals=True, pose=pose, hands='open',
                          mats_cache=mc, collection=coll, seed=seed)
        return babylonian_extras(r, name, mc, True, sh, '#C79A3A', veil_col=hs, curls=False)
    if kind == 'lifter':
        return W.make_person(name, rnd.uniform(1.62, 1.72), skin=rnd.choice(SKINS[2:]), garment='kilt',
                             cloth=rnd.choice(['#D8CCAE', '#CFC3A2', '#BDAE8A']), beard=rnd.random() < 0.6,
                             hair_style=rnd.choice(['long', 'cropped', 'curled_babylonian']), hair='#17110D',
                             pose=pose, hands='open', mats_cache=mc, collection=coll, seed=seed)
    h = rnd.uniform(1.62, 1.72)
    return W.make_person(name, h, skin=sk, garment=rnd.choice(['tunic', 'tunic', 'kilt']),
                         cloth=rnd.choice(['#D8CCAE', '#CFC3A2', '#E0D6BC', '#B9A27A']), belt_color='#7A5A3A',
                         headgear=rnd.choice([None, None, 'fillet']), headgear_color='#BDAE8A',
                         beard=rnd.random() < 0.7, hair_style=rnd.choice(['long', 'curled_babylonian', 'cropped']),
                         hair='#17110D', pose=pose, hands='open', mats_cache=mc, collection=coll, seed=seed)


def set_z_track(root, z):
    for fc in W.fcurves_of(root):
        if fc.data_path == 'location' and fc.array_index == 2:
            for kp in fc.keyframe_points:
                kp.co.y = z


def sine_rot(ob, index, amp, period_s, phase=0.0, fps=24):
    ob.keyframe_insert('rotation_euler', index=index, frame=1)
    for fc in W.fcurves_of(ob):
        if fc.data_path == 'rotation_euler' and fc.array_index == index:
            md = fc.modifiers.new('FNGENERATOR'); md.function_type = 'SIN'
            md.amplitude = amp
            md.phase_multiplier = 2 * math.pi / (period_s * fps)
            md.phase_offset = phase
            md.use_additive = True


def drift(ob, p0, p1, frames=24 * 12):
    ob.location = p0; ob.keyframe_insert('location', frame=1)
    ob.location = p1; ob.keyframe_insert('location', frame=1 + frames)
    W._linear_fcurves(ob)


def shaduf(name, x, y, z_base, post_h, L, Ls, rope, dirx, c_deg, amp_deg, period, phase, coll, mats, yaw=0.0, grip=0.6):
    """Shaduf: A-frame posts (along Y) with a swinging pole in the X-Z plane.

    Long arm (length L) points to +X if dirx > 0 else -X; the pole's elevation swings around c_deg
    (degrees, negative = long end down) by +-amp_deg. The rope and bucket hang from an empty at the
    pole tip that counter-rotates, so they stay PLUMB whatever the pole angle. Returns the pivot."""
    wood, rope_m, mud, bitumen = mats
    zp = z_base + post_h
    for dy in (-0.7, 0.7):
        add_box('wood', x - 0.11, x + 0.11, y + dy - 0.11, y + dy + 0.11, z_base, zp + 0.12)
    add_box('wood', x - 0.09, x + 0.09, y - 0.85, y + 0.85, zp + 0.06, zp + 0.24)
    piv = bpy.data.objects.new(name + 'Piv', None); W.link(piv, coll)
    piv.location = (x, y, zp)
    piv.rotation_euler = (0, math.radians(-c_deg), (0 if dirx > 0 else math.pi) + math.radians(yaw))
    bmp = bmesh.new()
    W._tube(bmp, [(L, 0, 0), (L * 0.5, 0, 0.02), (-Ls, 0, 0)], [0.045, 0.06, 0.075], 6)
    pole = W.bm_to_obj(name + 'Pole', bmp, wood, coll); pole.parent = piv
    bmw = bmesh.new()
    bmesh.ops.create_icosphere(bmw, subdivisions=3, radius=1.0, matrix=Matrix.Diagonal((0.34, 0.31, 0.26, 1)))
    for v in bmw.verts:                       # lumpy hand-packed clay
        v.co *= 1.0 + 0.06 * math.sin(5 * v.co.x / 0.34 + 2 * v.co.y / 0.31) * math.cos(4 * v.co.z / 0.26)
    cw = W.bm_to_obj(name + 'Weight', bmw, mud, coll, smooth=True)
    cw.parent = piv; cw.location = (-Ls + 0.2, 0, -0.12)
    tip = bpy.data.objects.new(name + 'Tip', None); W.link(tip, coll)
    tip.parent = piv; tip.location = (L, 0, 0); tip.rotation_euler = (0, math.radians(c_deg), 0)
    bmr = bmesh.new(); W._tube(bmr, [(0, 0, 0), (0, 0, -rope)], [0.014, 0.014], 4)
    rp = W.bm_to_obj(name + 'Rope', bmr, rope_m, coll); rp.parent = tip
    bk = W.lathe(name + 'Bucket', [(0.0, -0.45), (0.16, -0.43), (0.21, -0.25), (0.2, -0.04), (0.17, 0.0)], 10, bitumen, coll)
    bk.parent = tip; bk.location = (0, 0, -rope)
    bmh = bmesh.new(); W._tube(bmh, [(-0.17, 0, -rope), (0, 0, -rope + 0.18), (0.17, 0, -rope)], [0.01] * 3, 4)
    hd = W.bm_to_obj(name + 'Handle', bmh, rope_m, coll); hd.parent = tip
    sine_rot(piv, 1, math.radians(amp_deg), period, phase=phase)
    sine_rot(tip, 1, -math.radians(amp_deg), period, phase=phase)
    gr = bpy.data.objects.new(name + 'Grip', None); W.link(gr, coll)     # where the operator's rope is tied
    gr.parent = piv; gr.location = (grip * L, 0, -0.05)
    return piv, gr


ROPE_ME = []


def tie_rope(name, a, b, mat, coll):
    """Rope from empty/socket a to object b that follows both (Stretch To, as in film 07)."""
    if not ROPE_ME:
        bm = bmesh.new()
        W._tube(bm, [(0, 0, 0), (0, 1.0, 0)], [0.013, 0.013], 5)
        o = W.bm_to_obj('PullRopeT', bm, mat)
        ROPE_ME.append(o.data); bpy.data.objects.remove(o)
    ro = bpy.data.objects.new(name, ROPE_ME[0]); W.link(ro, coll)
    ro.parent = a
    c = ro.constraints.new('STRETCH_TO'); c.target = b; c.volume = 'NO_VOLUME'; c.rest_length = 1.0
    return ro


MATS = {}


def build(quality):
    import time as _time
    _t0 = [_time.time()]
    def _t(label):
        print('BUILDSTEP %-14s %.1fs' % (label, _time.time() - _t0[0]), flush=True); _t0[0] = _time.time()
    W.reset(seed=2)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.12, sun_strength=4.6, aerosol=3.2, air=1.2,
          ground_color='#A88A62', sun_kelvin=3700)
    W.set_fog(dist=4800, color='#D6BE98', strength=1.0, maxf=0.68, start=150)

    # ---------------- materials ----------------
    brick = W.mat('BakedBrick', '#C4A06A', rough=0.85, var=0.1, var_scale=0.12, var_color='#A8844F',
                  courses=dict(h=0.09, w=0.016, depth=0.42, vjoint=0.34, block_var=0.1), bump=0.08, bump_scale=6,
                  dirt=0.18, dirt_color='#7E6A4E')
    coping = W.mat('BrickCoping', '#B89660', rough=0.85, var=0.1, var_scale=0.5)
    vault = W.mat('VaultBrick', '#A6834F', rough=0.9, var=0.12, var_scale=0.3,     # r6: #B8935D -> lamp-smoked, darker soffit
                  courses=dict(h=0.09, w=0.016, depth=0.45, vjoint=0.34, block_var=0.12))
    fix_vault_courses(vault)        # r6: courses follow the vault curve (no flat band along the crown)
    beam = W.mat('Limestone', '#D9CBB0', rough=0.7, var=0.08, var_scale=0.4)
    stair = W.mat('StairBrick', '#BE9A64', rough=0.85, var=0.1, var_scale=0.3,
                  courses=dict(h=0.25, w=0.02, depth=0.35, vjoint=0.34))
    soil = W.mat('Soil', '#6E5638', rough=0.95, var=0.25, var_scale=0.6, var_color='#4E3E2A', bump=0.4, bump_scale=3)
    pave = W.mat('Pavement', '#B89868', rough=0.9, var=0.12, var_scale=0.2,
                 courses=dict(h=1e6, w=0.0, depth=0.0), dirt=0.0)
    bitumen = W.mat('Bitumen', '#1E1A16', rough=0.35, spec=0.6)
    dark = W.mat('Shadow', '#0E0B08', rough=0.9)
    mud = W.mat('MudPlaster', '#B5946A', rough=0.92, var=0.12, var_scale=0.05, var_color='#9F7F58')
    walls_m = W.mat('CityWall', '#B9966A', rough=0.88, var=0.1, var_scale=0.08,
                    courses=dict(h=0.09, w=0.016, depth=0.3, vjoint=0.34), dirt=0.15, dirt_color='#6E5E45')
    glaze_b = W.mat('GlazeBlue', '#1F4E96', rough=0.25, spec=0.6, var=0.12, var_scale=2.0, var_color='#2A5FA8',
                    courses=dict(h=0.09, w=0.012, depth=0.25, vjoint=0.34))
    glaze_y = W.mat('GlazeGold', '#D9A43A', rough=0.25, spec=0.6)
    glaze_w = W.mat('GlazeWhite', '#E8E1CC', rough=0.25, spec=0.6)
    ground = W.mat_ground('Alluvium', ['#6F6A3C', '#8A6E4B', '#56662E'], scale=0.004, detail_scale=0.03,
                          bump=0.2, bump_scale=0.6, low=(-8.5, -2.0, '#5B5636', '#6A5A3E'))
    water = W.mat_water('Euphrates', color='#5F6F55', rough=0.05, wave_scale=0.5, wave_strength=0.25,
                        anim_speed=0.012)
    terracotta = W.mat('Terracotta', '#A5603A', rough=0.6, var=0.15, var_scale=8)
    wood = W.mat('Wood', '#6B4E33', 0.75, var=0.2, var_scale=5)
    rope = W.mat('Rope', '#8A7550', 0.9)
    reedbundle = W.mat('ReedBundle', '#A89562', 0.85, var=0.2, var_scale=4, bump=0.3, bump_scale=30)
    palm_trunk = W.mat('PalmTrunk', '#6E5A44', 0.9, bump=0.4, bump_scale=20)
    palm_leaf = W.mat_leaf('DatePalmLeaf', '#56693A', 0.4, var_color='#7A8045')
    bark = W.mat('Bark', '#57473A', 0.9)
    pom_leaf = W.mat_leaf('PomegranateLeaf', '#456A26', 0.5, var_color='#5E7F2F')
    pom_flower = W.mat('PomFlower', '#D2431E', 0.5, translucent=0.3)
    fig_leaf = W.mat_leaf('FigLeaf', '#4E702C', 0.5, var_color='#6E8A36')
    tam_leaf = W.mat_leaf('TamariskLeaf', '#7D8B63', 0.35, var_color='#A99396')
    tam_flower = W.mat('TamFlower', '#C9959A', 0.7, translucent=0.3)
    cyp_leaf = W.mat_leaf('CypressLeaf', '#2D4326', 0.3, var_color='#3B5530')
    jun_leaf = W.mat_leaf('JuniperLeaf', '#3E5236', 0.3, var_color='#56644A')
    pine_leaf = W.mat_leaf('PineLeaf', '#2F4A2C', 0.3, var_color='#46603A')
    pop_leaf = W.mat_leaf('PoplarLeaf', '#677A45', 0.4, var_color='#8A9A62')
    wil_leaf = W.mat_leaf('WillowLeaf', '#71913F', 0.45, var_color='#93A85A')
    vine_leaf = W.mat_leaf('VineLeaf', '#6A9A36', 0.55, var_color='#9AB64A', under_color='#A3B07A')   # r5: pale underside   # young April shoots: pale
    herb_leaf = W.mat_leaf('Herbs', '#4F6E2E', 0.5, var_color='#738A3C')
    herb2_leaf = W.mat_leaf('HerbsLight', '#7A9440', 0.4, var_color='#98A85A')
    herb3_leaf = W.mat_leaf('HerbsBlue', '#55715A', 0.35, var_color='#6F8A6A')
    shrub_leaf = W.mat_leaf('Shrubs', '#3B5726', 0.35, var_color='#5D7630')
    caper_flower = W.mat('CaperFlower', '#EDE4E8', 0.6, translucent=0.3)
    caper_leaf = W.mat_leaf('CaperLeaf', '#5E7A3E', 0.45, var_color='#7E9050')
    myrtle_leaf = W.mat_leaf('MyrtleLeaf', '#33512A', 0.4, var_color='#4C6A32')
    fl_white = W.mat('FlWhite', '#EEE9DC', 0.6, translucent=0.3)
    fl_purple = W.mat('FlPurple', '#8A5FA8', 0.6, translucent=0.3)
    fl_yellow = W.mat('FlYellow', '#DDB83A', 0.6, translucent=0.3)
    fl_red = W.mat('FlRed', '#C8302A', 0.55, translucent=0.3)
    tendril_m = W.mat('Tendril', '#8FAA4A', 0.6)
    vine_bud = W.mat('VineBud', '#A9B95E', 0.6)
    reed_m = W.mat_leaf('Reeds', '#6C7A3A', 0.4, var_color='#8E9A52')     # r5: green culms / leaves (nature)
    reed_plume = W.mat_leaf('ReedPlumeQ', '#8E7462', 0.35, var_color='#A48A6E')   # r5: lighter buff-purple panicles
    MATS.update(brick=brick, vault=vault, beam=beam, stair=stair, soil=soil, pave=pave, bitumen=bitumen,
                dark=dark, mud=mud, walls=walls_m, glaze_b=glaze_b, glaze_y=glaze_y, glaze_w=glaze_w,
                coping=coping, terracotta=terracotta, wood=wood)

    # ---------------- terrain & river ----------------
    earth = W.mat('PackedEarth', '#9A7E58', rough=0.95, var=0.18, var_scale=0.02, var_color='#86704E', bump=0.2, bump_scale=0.5)
    W.box('CityGround', (1500 + 94, 1240 + INNER_WALL_Y, 0.2), ((1500 - 94) / 2, (INNER_WALL_Y - 1240) / 2, -0.06), earth)
    W.terrain('Terrain', height_fn, half_extent=16000, n=700, center=(0, 0), mat=ground, core=0.06, power=2.8)
    W.water_plane('Euphrates', 50000, WATER_Z, water)

    _t('terrain')
    # ---------------- the gardens ----------------
    strips, faces, tank = build_terraces()
    # water cascades between tiers (W faces, on piers), with basins
    casc = []
    for i in range(1, NT):
        f = [f_ for f_ in faces if f_[0] == 'W' and f_[1] == i][0]
        cs = f[2]
        for k in (len(cs) // 2 - 1, len(cs) // 2):
            if 0 <= k < len(cs) - 1:
                u = (cs[k] + cs[k + 1]) / 2 + (0.0 if k % 2 else 0.0)
                x = xw(i)
                zb = TH * i
                add_box('brick', x - 2.2, x - 0.2, u - 1.1, u + 1.1, zb, zb + 0.5)
                add_box('water', x - 2.0, x - 0.4, u - 0.9, u + 0.9, zb, zb + 0.46)
                add_box('water', x - 0.32, x - 0.12, u - 0.22, u + 0.22, zb + 0.3, zb + TH + 0.1)
                add_box('brick', x - 0.6, x + 0.1, u - 0.35, u + 0.35, zb + TH - 0.1, zb + TH + 0.15)
                casc.append((x, u, zb))
    # channel on the top terrace from the header tank along the west parapet
    zt4 = ztop(NT - 1)
    add_box('bitumen', xw(NT - 1) + 1.0, xw(NT - 1) + 1.5, -ys(NT - 1) + 7, ys(NT - 1) - 2, zt4 + 0.0, zt4 + 0.12)
    MATS['water'] = water
    pot_t = W.lathe('PotT', [(0.0, -0.2), (0.1, -0.19), (0.17, -0.08), (0.17, 0.06), (0.11, 0.16), (0.1, 0.2), (0.12, 0.22)], segs=12, mat=terracotta)
    W.hide_template(pot_t)
    _t('terraces')
    # ---------------- shaduf relay up the W faces ----------------
    shad = W.coll('Shadufs')
    smats = (wood, rope, mud, bitumen)
    relay = []          # (tier, y, rects to keep free of plants)
    def basin(x0, x1, y0, y1, z, h=0.5):
        add_box('brick', x0, x1, y0, y1, z, z + 0.12)
        for (a_, b_, c_, d_) in ((x0, x1, y0, y0 + 0.14), (x0, x1, y1 - 0.14, y1), (x0, x0 + 0.14, y0, y1), (x1 - 0.14, x1, y0, y1)):
            add_box('brick', a_, b_, c_, d_, z, z + h)
        add_box('water', x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, z + 0.1, z + h - 0.08)
    def channel(x0, x1, y0, y1, z):
        add_box('bitumen', x0, x1, y0, y1, z - 0.05, z + 0.14)
        add_box('water', x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.06, z + 0.02, z + 0.12)
    face_w = {f_[1]: f_[2] for f_ in faces if f_[0] == 'W'}
    def pier_y(i, want):
        cs = face_w[i]
        ps = [(cs[k] + cs[k + 1]) / 2 for k in range(len(cs) - 1)]
        return min(ps, key=lambda p_: abs(p_ - want))
    relay_y = [pier_y(i, -16.0) for i in range(NT)]
    relay_grips = []
    for i in range(NT):
        xf, z0, yr = xw(i), TH * i, relay_y[i]
        zl = z0 + 2.6                                   # landing top
        # landing against the pier, steps up its S side
        add_box('brick', xf - 4.6, xf, yr - 1.5, yr + 1.5, z0 - 0.05, zl)
        add_box('coping', xf - 4.7, xf, yr - 1.6, yr + 1.6, zl - 0.12, zl)
        for k in range(8):
            zz = z0 + (k + 1) * 2.6 / 8
            add_box('stair', xf - 1.2 - (7 - k) * 0.42, xf - 1.2 - (7 - k) * 0.42 + 0.42, yr - 2.4, yr - 1.5, z0 - 0.05, zz)
        basin(xf - 4.95, xf - 3.9, yr - 1.3, yr + 0.1, zl)                  # receives stage A (pole yawed 12 deg)
        channel(xf - 3.9, xf - 1.6, yr - 0.2, yr + 0.2, zl)
        basin(xf - 1.6, xf - 0.3, yr - 0.8, yr + 0.8, zl)                   # stage B dips here
        # lower basin on the strip below (ground for tier 0)
        basin(xf - 5.95, xf - 4.7, yr - 1.4, yr + 0.2, z0 + (0.04 if i else 0.06))
        # chute over the parapet and the basin on the terrace above
        add_box('bitumen', xf - 0.75, xf + 1.0, yr - 0.32, yr + 0.32, ztop(i) + PARA_H + 0.12, ztop(i) + PARA_H + 0.2)
        add_box('bitumen', xf - 0.75, xf + 1.0, yr - 0.32, yr - 0.26, ztop(i) + PARA_H + 0.2, ztop(i) + PARA_H + 0.3)
        add_box('bitumen', xf - 0.75, xf + 1.0, yr + 0.26, yr + 0.32, ztop(i) + PARA_H + 0.2, ztop(i) + PARA_H + 0.3)
        add_box('water', xf + 0.75, xf + 0.85, yr - 0.12, yr + 0.12, ztop(i) + 0.4, ztop(i) + PARA_H + 0.18)
        basin(xf + 0.85, xf + 2.1, yr - 0.8, yr + 0.8, ztop(i) + 0.04)
        if i < NT - 1:   # channel along the strip to the next relay's lower basin
            yn = relay_y[i + 1]
            xe = xw(i + 1) - 5.4
            channel(xf + 2.1, xe + 0.2, yr - 0.2, yr + 0.2, ztop(i) + 0.04)
            if abs(yn - yr) > 0.1:
                channel(xe - 0.2, xe + 0.2, min(yr, yn) - 0.2, max(yr, yn) + 0.2, ztop(i) + 0.04)
        else:            # into the W parapet channel and the header tank
            channel(xf + 2.1, xf + 2.6, -ys(NT - 1) + 7, yr + 0.2, ztop(i) + 0.04)
        # stage A: posts on the strip, long arm E; stage B: posts on the landing
        relay_grips.append((shaduf('RelayA%d' % i, xf - 8.0, yr, z0, 3.6, 3.4, 1.7, 0.9, 1, -11.0, 27.0, 5.2 + 0.3 * i, i * 1.7, shad, smats, yaw=-12.0)[1],
                            shaduf('RelayB%d' % i, xf - 3.65, yr, zl, 3.6, 3.4, 1.7, 0.9, 1, -9.0, 29.0, 5.0 + 0.25 * i, i * 1.7 + 2.4, shad, smats)[1]))
        relay.append((i, yr, (xf - 10.0, xf + 0.2, yr - 3.0, yr + 2.0), (xf - 0.2, xf + 6.2, yr - 1.6, yr + 1.6)))
    # river cistern -> culvert -> channel across the riverside strip -> foot of the relay
    yc = -100.0
    channel(RIVER_WALL_X + 7, -80.0, yc - 0.3, yc + 0.3, 0.06)
    channel(-80.4, -79.6, yc - 0.3, relay_y[0] + 0.3, 0.06)
    channel(-79.6, xw(0) - 5.95, relay_y[0] - 0.3, relay_y[0] + 0.3, 0.06)
    # gallery: cool skylight through the W arches of tier 0 (off except in the gallery shot)
    gal_lights = []
    for c in face_w[0]:
        ld = bpy.data.lights.new('ArchSky%d' % len(gal_lights), 'AREA')
        ld.shape = 'RECTANGLE'; ld.size = 2.6; ld.size_y = 2.8; ld.energy = 0.0
        ld.color = W.blackbody_rgb(6500)
        lo = bpy.data.objects.new(ld.name, ld); W.link(lo)
        lo.location = (xw(0) + 0.9, c, 1.9); lo.rotation_euler = (0, -math.pi / 2, 0)
        lo.visible_camera = False
        gal_lights.append(ld)
    # r4 (light review): the ArchSky cards light the INNER wall; the arch-side wall only saw orange bounce
    # (166/93/1). A second 6500 K card per bay on the inner side faces W onto the arch wall: the cool
    # skylight bounced off the far side of the passage.
    gal_lights2 = []
    for c in face_w[0]:
        ld = bpy.data.lights.new('ArchSkyB%d' % len(gal_lights2), 'AREA')
        ld.shape = 'RECTANGLE'; ld.size = 2.6; ld.size_y = 2.8; ld.energy = 0.0
        ld.color = W.blackbody_rgb(6500)
        lo = bpy.data.objects.new(ld.name, ld); W.link(lo)
        lo.location = (xw(0) + INSET - 0.35, c, 1.9); lo.rotation_euler = (0, math.pi / 2, 0)
        lo.visible_camera = False
        gal_lights2.append(ld)
    # r5 (light review): the floor and vault never went cool. A down-facing 6500 K card under the vault
    # crown of every bay puts a cool skylight term on the floor between the warm sun patches.
    gal_lights3 = []
    for c in face_w[0]:
        ld = bpy.data.lights.new('ArchSkyC%d' % len(gal_lights3), 'AREA')
        ld.shape = 'RECTANGLE'; ld.size = 1.2; ld.size_y = 4.0; ld.energy = 0.0
        ld.color = W.blackbody_rgb(6500)
        lo = bpy.data.objects.new(ld.name, ld); W.link(lo)
        # r6 (light review): tilted 25 deg toward the arch side (it lit the floor straight down and nothing else)
        lo.location = (xw(0) + T + GAL / 2, c, VAULT_SPRING - 0.1); lo.rotation_euler = (0, math.radians(25.0), 0)
        lo.visible_camera = False
        gal_lights3.append(ld)
    # soft sky-coloured fill above the top-terrace walk (garden shot only)
    fd = bpy.data.lights.new('WalkFill', 'AREA'); fd.shape = 'RECTANGLE'; fd.size = 8.0; fd.size_y = 40.0
    fd.energy = 0.0; fd.color = tuple(W.hexc('#BFD0E8')[:3])
    walk_fill = bpy.data.objects.new('WalkFill', fd); W.link(walk_fill)
    walk_fill.location = (WALK_X, 0.0, ztop(NT - 1) + 14.0); walk_fill.visible_camera = False
    # second, low fill from behind the shot-5 camera (N end of the walk) facing S along the avenue
    fd2 = bpy.data.lights.new('WalkFillLow', 'AREA'); fd2.shape = 'RECTANGLE'; fd2.size = 9.0; fd2.size_y = 3.0
    fd2.energy = 0.0; fd2.color = tuple(W.hexc('#D8DCE0')[:3])
    walk_fill2 = bpy.data.objects.new('WalkFillLow', fd2); W.link(walk_fill2)
    walk_fill2.location = (WALK_X - 1.0, 24.0, ztop(NT - 1) + 2.6); walk_fill2.rotation_euler = (-math.pi / 2, 0, 0)
    walk_fill2.visible_camera = False

    _t('relay')
    zt = ztop(NT - 1)
    veg = W.coll('GardenVeg')
    rnd = random.Random(7)

    def plant(t, x, y, z, s=1.0, coll=veg):
        s = s * rnd.uniform(0.85, 1.15)
        return W.instance(t, (x, y, z), (0, 0, rnd.uniform(0, 6.283)),
                          (s * rnd.uniform(0.88, 1.12), s * rnd.uniform(0.88, 1.12), s * rnd.uniform(0.85, 1.2)), coll)

    def blocked(x, y):
        if STAIR_X[0] - 1.5 < x < STAIR_X[1] + 1.5 and y < -20:
            return True
        for (_, _, ra, rb) in relay:
            for (a_, b_, c_, d_) in (ra, rb):
                if a_ < x < b_ and c_ < y < d_:
                    return True
        for (cx, cu, zb) in casc:
            if abs(x - cx) < 4 and abs(y - cu) < 2.5:
                return True
        tx0, ty0, _ = tank
        if tx0 - 1 < x < tx0 + 14 and ty0 - 1 < y < ty0 + 6:
            return True
        return False

    # ---------------- river wall, quay ledge, shadufs ----------------
    def merlon_ring(name, wx, wy, mat_, h=1.3, w=0.8, gap=0.7, d=0.6):
        parts = [W.merlons(name + 'a', wx, 'X', 0, (0, wy / 2 - d / 2, 0), mat_, h=h, w=w, gap=gap, depth=d),
                 W.merlons(name + 'b', wx, 'X', 0, (0, -wy / 2 + d / 2, 0), mat_, h=h, w=w, gap=gap, depth=d),
                 W.merlons(name + 'c', wy - 2 * d, 'Y', 0, (wx / 2 - d / 2, 0, 0), mat_, h=h, w=w, gap=gap, depth=d),
                 W.merlons(name + 'd', wy - 2 * d, 'Y', 0, (-wx / 2 + d / 2, 0, 0), mat_, h=h, w=w, gap=gap, depth=d)]
        bpy.context.view_layer.update()
        o = W.join(parts, name)
        return W.hide_template(o)
    tw = W.coll('Towers')
    add_box('walls', RIVER_WALL_X, RIVER_WALL_X + 7, -1240, INNER_WALL_Y + 10, -9.0, RIVER_WALL_TOP)
    ring_r = merlon_ring('RiverTowerMerlons', 9.2, 4.4, walls_m, h=1.4, w=0.8, gap=0.75)
    for k in range(int((INNER_WALL_Y + 1240) / 20.0)):
        y = -1240 + 10 + k * 20.0
        add_box('walls', RIVER_WALL_X - 2.2, RIVER_WALL_X + 7.4, y - 2.2, y + 2.2, -9.0, RIVER_WALL_TOP + 2.4)   # proud of both faces (no coplanar AO)
        W.instance(ring_r, (RIVER_WALL_X + 2.4, y, RIVER_WALL_TOP + 2.4), (0, 0, 0), 1.0, tw)
    W.merlons('RiverMerlons', INNER_WALL_Y + 1240, 'Y', RIVER_WALL_TOP, (RIVER_WALL_X + 0.4, (INNER_WALL_Y - 1240) / 2 + 5, 0), walls_m,
              h=1.5, w=0.9, gap=0.9, depth=0.7)
    # quay ledge at river level (below the wall), bitumen-sealed
    add_box('walls', RIVER_WALL_X - 5, RIVER_WALL_X, -420, 120, -9.0, LEDGE_TOP)
    add_box('bitumen', RIVER_WALL_X - 5.05, RIVER_WALL_X - 4.6, -420, 120, WATER_Z - 0.4, WATER_Z + 0.5)
    # cistern on the ledge (clear of the towers at y=-110/-90), fed by three shadufs; culvert into the wall
    add_box('brick', RIVER_WALL_X - 1.9, RIVER_WALL_X - 0.0, -107, -93, LEDGE_TOP, LEDGE_TOP + 0.9)
    add_box('water', RIVER_WALL_X - 1.6, RIVER_WALL_X - 0.3, -106.7, -93.3, LEDGE_TOP, LEDGE_TOP + 0.78)
    add_box('dark', RIVER_WALL_X - 0.05, RIVER_WALL_X + 0.2, -100.8, -99.2, LEDGE_TOP + 0.1, LEDGE_TOP + 1.3)
    mc = {}
    people = W.coll('People')

    def operator(name, x, y, z, rot_z, period, phase, grip, kind='lifter', seed=0):
        """Shaduf man standing under the pole: both arms up, hauling on a short rope tied to the pole
        (Stretch To from each hand socket to the pole's grip empty), arms pulling down in time."""
        p_ = person(name, mc, people, kind, seed=seed)
        p_.location = (x, y, z); p_.rotation_euler = (0, 0, rot_z)
        for sd in ('L', 'R'):
            W.set_pose(p_, 'raised', sd)
        for k_, nm in enumerate(p_['limbs'][2:4]):
            sh = bpy.data.objects[nm]
            sh.rotation_euler.x = -2.35
            sine_rot(sh, 0, 0.42, period, phase=phase + 0.15 * k_)
        for sd in ('L', 'R'):
            tie_rope(name + 'Pull' + sd, W.hand_socket(p_, sd), grip, rope, people)
        return p_
    for k, y in enumerate((-105.5, -100.0, -94.5)):
        per, ph = 4.6 + 0.4 * k, k * 2.1
        _, grip = shaduf('RiverShaduf%d' % k, RIVER_WALL_X - 3.6, y, LEDGE_TOP, 2.2, 3.2, 1.6, 1.09, -1, -17.5, 22.5, per, ph, shad,
                         smats, grip=0.4)
        # spout from the ledge edge (under the raised bucket) back into the cistern
        add_box('wood', RIVER_WALL_X - 5.7, RIVER_WALL_X - 1.9, y - 0.22, y + 0.22, LEDGE_TOP + 0.5, LEDGE_TOP + 0.58)
        add_box('wood', RIVER_WALL_X - 5.7, RIVER_WALL_X - 1.9, y - 0.22, y - 0.17, LEDGE_TOP + 0.58, LEDGE_TOP + 0.72)
        add_box('wood', RIVER_WALL_X - 5.7, RIVER_WALL_X - 1.9, y + 0.17, y + 0.22, LEDGE_TOP + 0.58, LEDGE_TOP + 0.72)
        add_box('water', RIVER_WALL_X - 5.6, RIVER_WALL_X - 1.9, y - 0.15, y + 0.15, LEDGE_TOP + 0.58, LEDGE_TOP + 0.61)
        for xx in (RIVER_WALL_X - 4.9, RIVER_WALL_X - 2.6):
            add_box('wood', xx - 0.06, xx + 0.06, y - 0.06, y + 0.06, LEDGE_TOP, LEDGE_TOP + 0.5)
        # the nearest operator (k=0) stands on the camera side of the spout trough so he reads whole in shot 2
        operator('ShadufMan%d' % k, RIVER_WALL_X - 4.72, y + (-0.45 if k == 0 else 0.42), LEDGE_TOP, -math.pi / 2, per, ph, grip, seed=400 + k)
    # jar carriers at the cistern
    for k in range(2):
        p2 = person('CisternMan%d' % k, mc, people, 'gardener', seed=410 + k)
        p2.location = (RIVER_WALL_X - 2.6, -108.6 + k * 17.2, LEDGE_TOP); p2.rotation_euler = (0, 0, math.radians(90 + k * 160))
        jar = W.instance(pot_t, (0, 0, 0), (0, 0, 0), 1.15, people)
        # r7 (people): the jar sat in front of the head ("pot-headed" in 2/0155): moved back onto the shoulder
        W.hold(jar, p2, 'L', pose='shoulder', offset=(-0.14, 0.04, 0.06))
    # porters walking on the ledge toward the camera of shot 2, sacks and jars on the shoulder
    sack_m = W.mat('Sack', '#B9A57E', 0.95, var=0.1, var_scale=8)
    for k in range(3):
        p = person('Porter%d' % k, mc, people, 'gardener', seed=420 + k)
        if k == 1:
            prop = W.instance(pot_t, (0, 0, 0), (0, 0, 0), 1.15, people)
        else:
            bms_ = bmesh.new(); _ellipsoid(bms_, Vector((0, 0, 0)), Vector((0.2, 0.32, 0.17)), 10)
            prop = W.bm_to_obj('PorterSack%d' % k, bms_, sack_m, people, smooth=True)
        W.hold(prop, p, 'L', pose='shoulder', offset=(0, 0.14, 0.08))
        W.walk(p, [(RIVER_WALL_X - 3.0 + k * 0.6, -70 - k * 3.0, LEDGE_TOP), (RIVER_WALL_X - 3.0 + k * 0.6, -140 - k * 3.0, LEDGE_TOP)],
               speed=1.0 - 0.06 * k)
        set_z_track(p, LEDGE_TOP)
    # relay operators on the terraces (one under each bucket)
    for i in range(NT):
        xf, z0, yr = xw(i), TH * i, relay_y[i]
        ga, gb = relay_grips[i]
        operator('RelayManA%d' % i, xf - 6.45, yr - 0.35, z0 + (0.04 if i else 0.06), math.pi / 2, 5.2 + 0.3 * i, i * 1.7, ga, seed=440 + i)
        operator('RelayManB%d' % i, xf - 2.05, yr + 0.32, z0 + 2.6, math.pi / 2, 5.0 + 0.25 * i, i * 1.7 + 2.4, gb, seed=450 + i)
    # a water-carrier on the tier-0 landing stair and a gardener at the top basin
    wc = person('StairCarrier', mc, people, 'gardener', seed=460)
    wc.location = (xw(0) - 2.67, relay_y[0] - 1.95, 1.31); wc.rotation_euler = (0, 0, math.pi / 2)
    W.hold(W.instance(pot_t, (0, 0, 0), (0, 0, 0), 1.15, people), wc, 'L', pose='shoulder', offset=(0, 0.12, 0.1))
    MATS['soot'] = W.mat('NicheSoot', '#5A4230', rough=0.95, var=0.15, var_scale=0.15)
    # tier-0 W gallery (shot 4): oil-lamp niches on the inner wall and a water-carrier passing the camera
    lampm = W.mat_emission('OilFlame', '#FFB050', 25.0)
    xi = xw(0) + INSET                                   # inner (core) face of the gallery
    for k, yl in enumerate((-43.0, -37.5, -26.0)):
        add_box('soot', xi - 0.03, xi + 0.02, yl - 0.32, yl + 0.32, 1.25, 1.95)     # soot-stained niche back
        add_box('brick', xi - 0.16, xi, yl - 0.36, yl + 0.36, 1.18, 1.26)            # sill
        lamp = W.lathe('GalLamp%d' % k, [(0.0, 0.0), (0.06, 0.01), (0.07, 0.035), (0.0, 0.03)], 10, terracotta)
        lamp.location = (xi - 0.09, yl, 1.26)
        fl = W.lathe('GalFlame%d' % k, [(0.0, 0.0), (0.012, 0.015), (0.0, 0.05)], 8, lampm); fl.location = (xi - 0.13, yl, 1.29)
        ld = bpy.data.lights.new('GalLampL%d' % k, 'POINT'); ld.energy = 6.0; ld.shadow_soft_size = 0.05
        ld.color = W.blackbody_rgb(2000)
        lo = bpy.data.objects.new(ld.name, ld); W.link(lo); lo.location = (xi - 0.2, yl, 1.36)
    # r6 (light): the tier-0 gallery floor was the pale podium pavement (#B89868), whose bounce lit the
    # vault almost as brightly as the sun patches. Baked-brick paving (33 cm square bricks, #A2825A).
    galpave = W.mat('GalleryPaving', '#A2825A', rough=0.9, var=0.12, var_scale=0.5, var_color='#8E7048',
                    courses=dict(h=0.335, w=0.018, depth=0.5, vjoint=0.335, block_var=0.12))
    gy0 = ys(0) - INSET
    W.box('GalleryFloor', (GAL, 0.02, 2 * gy0), (xw(0) + T + GAL / 2, 0.0, 0.065), galpave, rot=(math.pi / 2, 0, 0))
    gw = person('GalleryWalker', mc, people, 'gardener', seed=470)
    W.hold(W.instance(pot_t, (0, 0, 0), (0, 0, 0), 1.15, people), gw, 'L', pose='shoulder', offset=(0, 0.12, 0.1))
    W.walk(gw, [(-56.05, -27.5, 0.075), (-56.05, -52.0, 0.075)], speed=1.0)
    set_z_track(gw, 0.075)

    _t('river')
    # ---------------- garden people ----------------
    hoe_bm = bmesh.new()
    W._tube(hoe_bm, [(0, 0, -0.55), (0, 0, 0.95)], [0.018, 0.018], 6)
    bmesh.ops.create_cube(hoe_bm, size=1, matrix=Matrix.Translation((0, -0.1, 0.97)) @ Matrix.Diagonal((0.16, 0.2, 0.025, 1)))
    hoe_t = W.hide_template(W.bm_to_obj('HoeT', hoe_bm, wood))
    # top terrace walk: courtier, lady and gardener (hoe on the shoulder) strolling S along the walk
    # (shot 5). Shots render in shot-local time (frame 1 = shot start), so the walk is keyed from
    # frame -23 (1 s before the cut) and lasts ~25 s: they never stop or swing their legs on the spot.
    f5 = 1 - 24
    walkers = [('Courtier', 'courtier', (WALK_X + 0.4, 12.35), 0.85), ('Lady', 'lady', (WALK_X - 0.45, 13.5), 0.85),
               ('Gardener', 'gardener', (WALK_X + 0.95, 10.4), 0.85)]
    for nm, kind, (x, y), sp in walkers:
        p = person(nm, mc, people, kind, seed=sum(map(ord, nm)))
        if kind == 'gardener':
            # r6 (coordinator / people): the r5 hoe sat blade-up behind his head. Now the hand holds the shaft
            # in front of his right shoulder, the shaft runs back over the shoulder and across his back,
            # dropping slightly, and the hoe head hangs blade-down behind his LEFT shoulder blade, so the
            # camera behind him sees shaft and head clear of his head (r6_02/p5).
            db_ = Vector((0.55, 0.75, -0.14)).normalized()           # grip -> blade (root frame: +Y back, +X left)
            f_ = Vector((0.0, 0.0, -1.0))                             # hoe head hangs down
            f_ = (f_ - db_ * f_.dot(db_)).normalized()
            zx_ = db_; yx_ = -f_; xx_ = yx_.cross(zx_)
            rm_ = Matrix((xx_, yx_, zx_)).transposed()
            W.hold(W.instance(hoe_t, (0, 0, 0), (0, 0, 0), 1.0, people), p, 'L', pose='shoulder',
                   offset=(0.0, 0.04, -0.02), rot=tuple(rm_.to_euler()))
        W.walk(p, [(x, y, zt + 0.06), (x, y - 21.5, zt + 0.06)], speed=sp, start_frame=f5, arm_deg=17)
        set_z_track(p, zt + 0.06)
        vb_ = bpy.data.objects.get(nm + '_veilback')
        if vb_ is not None and vb_.data.shape_keys:            # r6: the panel's lower 20 % swings with the walk
            kb_ = vb_.data.shape_keys.key_blocks['swing']
            for fr_k in range(f5, 24 * 9, 4):
                kb_.value = math.sin(2 * math.pi * (fr_k - f5) / (1.15 * 24))
                kb_.keyframe_insert('value', frame=fr_k)
    # gardeners at work on the strips (static, baked & instanced): hoes, baskets on the head, jars
    basket_t = W.hide_template(W.lathe('BasketT', [(0.0, 0.0), (0.16, 0.0), (0.24, 0.16), (0.25, 0.2), (0.0, 0.2)], 14, reedbundle))
    gard = []
    for k in range(5):
        g = person('G%d' % k, mc, people, 'gardener', seed=500 + k)
        if k in (0, 3):
            W.hold(W.instance(hoe_t, (0, 0, 0), (0, 0, 0), 1.0), g, 'L', pose='shoulder', offset=(0, 0.1, 0.0), rot=(0.5, 0, 0))
        elif k == 1:
            bsk = W.instance(basket_t, (0, 0, 0), (0, 0, 0), 1.0); bsk.parent = g; bsk.location = (0, 0, 1.71 * g['s'])
            W.set_pose(g, 'raised', 'L')
        elif k == 2:
            W.hold(W.instance(pot_t, (0, 0, 0), (0, 0, 0), 1.6), g, 'L', pose='carry', offset=(0, 0, -0.12))
        else:
            W.hold(W.instance(hoe_t, (0, 0, 0), (0, 0, 0), 1.0), g, 'L', pose='front', rot=(0.9, 0, 0))
        gard.append(W.hide_template(W.bake_person(g, 'GardBaked%d' % k)))
    for k in range(34):
        st = rnd.choice([s_ for s_ in strips if s_['side'] != 'T'])
        x0, x1, y0, y1, z = st['rect']
        x, y = rnd.uniform(x0 + 1, x1 - 1), rnd.uniform(y0 + 1, y1 - 1)
        if blocked(x, y):
            continue
        W.instance(rnd.choice(gard), (x, y, z + 0.04), (0, 0, rnd.uniform(0, 6.28)), 1.0, people)
    # elite strollers on the top terrace (static)
    elite = []
    for k in range(4):
        e = person('E%d' % k, mc, people, 'courtier' if k % 2 == 0 else 'lady', seed=600 + k,
                   pose=['greet', None, 'hand_on_hip', 'point'][k])
        elite.append(W.hide_template(W.bake_person(e, 'EliteBaked%d' % k)))
    for j, (x, y, r) in enumerate(((30, 1.0, 2.6), (31, -1.0, -0.4), (44, 0.6, 1.2), (-3, 12, 4.0), (8, -10, 1.0), (45, -2.2, 4.4))):
        W.instance(elite[j % 4], (x, y, zt + 0.08), (0, 0, r), 1.0, people)
    # people on the strip between river wall and gardens
    for k in range(10):
        x, y = rnd.uniform(-90, -68), rnd.uniform(-60, 60)
        if abs(y - relay_y[0]) < 3 or abs(x + 80) < 2:
            continue
        W.instance(rnd.choice(gard), (x, y, 0.05), (0, 0, rnd.uniform(0, 6.28)), 1.0, people)

    _t('people')
    # ---------------- boats on the Euphrates ----------------
    boats = W.coll('Boats')
    fr = 24 * 13
    # quffa coracles (round bitumen-coated baskets)
    quffa_m = W.mat('QuffaBitumen', '#2A221B', rough=0.45, spec=0.55, var=0.15, var_scale=6)
    qprof = [(0.0, -0.45), (0.9, -0.42), (1.45, -0.2), (1.6, 0.15), (1.5, 0.4), (1.45, 0.45), (1.38, 0.4), (1.45, 0.1), (1.3, -0.15), (0.8, -0.33), (0.0, -0.35)]
    quffas = []
    for k, (x, y, s, dy) in enumerate([(-128, -118, 1.0, -10), (-150, -60, 1.25, -12), (-188, -150, 1.1, -9),
                                       (-140, -205, 1.3, -11), (-175, 30, 1.0, -10), (-122, 60, 0.9, -8)]):
        q = W.lathe('Quffa%d' % k, [(r * s, z * s) for r, z in qprof], 24, quffa_m, boats)
        q.location = (x, y, WATER_Z)
        drift(q, (x, y, WATER_Z + 0.02), (x + 1.0, y + dy, WATER_Z + 0.02), fr)
        sine_rot(q, 2, 0.4, 9.0, phase=k)
        # boatman paddling (and sometimes a cargo of jars)
        b = person('Boatman%d' % k, mc, boats, 'lifter', seed=700 + k)
        b.parent = q; b.location = (0.3, 0, -0.33 * s); b.rotation_euler = (0, 0, math.pi / 2)
        if k % 2 == 0:
            for j in range(4):
                jar = W.instance(pot_t, (-0.4 + (j % 2) * 0.5, -0.4 + (j // 2) * 0.6, -0.2 * s), (0, 0, 0), 1.6, boats)
                jar.parent = q
        oar = bmesh.new(); W._tube(oar, [(0, 0, 0.6), (0, 0, -1.6)], [0.03, 0.03], 5)
        bmesh.ops.create_cube(oar, size=1, matrix=Matrix.Translation((0, 0, -1.75)) @ Matrix.Diagonal((0.03, 0.18, 0.45, 1)))
        oo = W.bm_to_obj('QuffaOar%d' % k, oar, wood, boats)
        bpy.context.view_layer.update()
        W.hold(oo, b, 'L', pose='front', rot=(0.55, 0.35, 0))
        quffas.append(q)
    # reed boats (bundled Phragmites, upswept ends)
    for k, (x, y, r, L) in enumerate([(-132, -96, 1.55, 9.0), (-205, -40, 1.6, 12.0), (-160, -250, 1.5, 10.0), (-200, 140, 1.7, 8.0),
                                      (-215, -340, 1.6, 14.0)]):
        b = W.make_boat('ReedBoat%d' % k, 'skiff', L, mats=dict(wood=reedbundle), sail=False, collection=boats)
        b.rotation_euler = (0, 0, r - math.pi)
        drift(b, (x, y, WATER_Z + 0.05), (x + 0.5, y - L * 1.1, WATER_Z + 0.05), fr)
        bpy.context.view_layer.update()
        for j in range(2):
            pm = person('ReedBoatMan%d_%d' % (k, j), mc, boats, 'lifter', seed=750 + k * 3 + j)
            pm.parent = b; pm.location = (-L * 0.25 + j * L * 0.35, 0, 0.1)
            pm.rotation_euler = (0, 0, math.pi / 2)
            bpy.context.view_layer.update()
            pole = bmesh.new(); W._tube(pole, [(0, 0, 1.1), (0, 0, -3.9)], [0.032, 0.028], 5)
            po = W.bm_to_obj('Pole%d_%d' % (k, j), pole, wood, boats)
            W.hold(po, pm, 'L' if j == 0 else 'R', pose='front', rot=(0.42, 0.15 * (1 - 2 * j), 0))
    # a cargo boat (merchant) moored at the quay further south
    mb = W.make_boat('Merchant', 'merchant', 16, mats=dict(wood=wood, rope=rope), sail=True, cargo='#BFA47A', collection=boats,
                     sail_color='#D9CDB2')
    mb.location = (RIVER_WALL_X - 13, -300, WATER_Z + 0.1); mb.rotation_euler = (0, 0, math.pi / 2)

    _t('boats')
    # ---------------- birds ----------------
    birds = W.coll('Birds')
    # egrets flying S low over the water toward the quay camera, crossing ~40 m ahead mid-shot (shot 2)
    egrets = W.flock('egret', 6, (RIVER_WALL_X - 26, -100, WATER_Z + 5.0), heading=-95, mode='line', frames=7 * 24, start=1,
                     seed=3, collection=birds)
    # Egretta garzetta is white: own material, albedo #F2F0EA + a small emission (0.4) so it stays white backlit against the sky
    eg_m = None
    def _desc(o):
        yield o
        for c in o.children:
            yield from _desc(c)
    for root, _w in egrets:
        for o in _desc(root):
            if o.type != 'MESH':
                continue
            for sl in o.material_slots:
                if sl.material and sl.material.name.startswith('bird_F6F5F0'):
                    if eg_m is None:
                        eg_m = sl.material.copy(); eg_m.name = 'EgretWhite'
                        for nd in eg_m.node_tree.nodes:
                            if nd.type == 'BSDF_PRINCIPLED':
                                col = tuple(W.hexc('#F2F0EA')[:3]) + (1.0,)
                                if not nd.inputs['Base Color'].is_linked:
                                    nd.inputs['Base Color'].default_value = col
                                nd.inputs['Emission Color'].default_value = col
                                nd.inputs['Emission Strength'].default_value = 0.4
                    sl.material = eg_m
    # sacred ibis in a skein passing through the reveal; white storks soaring over the river
    W.flock('ibis', 7, (-120, -40, 26), heading=70, mode='v', frames=13 * 24, start=1, seed=4, collection=birds)
    W.flock('stork', 5, (-150, -60, 55), mode='circle', radius=38, seed=5, collection=birds, total_frames=1500)
    # doves wheeling over the gardens; swallows down the top-terrace walk (shot 5)
    W.flock('dove', 12, (5, 5, 34), mode='circle', radius=28, seed=6, collection=birds, total_frames=1500)
    W.flock('swallow', 5, (WALK_X - 1.5, -6, zt + 5.5), heading=-92, mode='loose', frames=10 * 24, start=1,
            seed=7, collection=birds)
    # ducks rafting near the quay
    W.flock('duck', 7, (RIVER_WALL_X - 30, -88, WATER_Z), mode='raft', seed=8, collection=birds, total_frames=1500)

    _t('birds')
    # ---------------- Southern Palace ----------------
    px0, px1, py0, py1 = EAST, 250.0, -200.0, 120.0
    pw = 6.0
    PH = 14.0
    add_box('walls', px0, px1, py0, py0 + pw, 0, PH)
    add_box('walls', px0, px1, py1 - pw, py1, 0, PH)
    add_box('walls', px0, px0 + pw, py0, py1, 0, PH)
    add_box('walls', px1 - pw, px1, py0, py1, 0, PH)
    # buttresses (Babylonian recessed façade) on N, S, W
    # (Koldewey): stepped double buttresses, and deep vertical niche slots in each bay between them
    MATS['niche'] = W.mat('NicheShade', '#7E6446', rough=0.95, var=0.1, var_scale=0.2)
    for x in np.arange(px0 + 6, px1 - 3, 8.0):
        for (ya, yb, yc, yd) in ((py0 - 1.2, py0, py0 - 1.8, py0 - 1.1), (py1, py1 + 1.2, py1 + 1.1, py1 + 1.8)):
            add_box('walls', x - 1.6, x + 1.6, ya, yb, 0, PH + 0.6)
            add_box('walls', x - 0.8, x + 0.8, yc, yd, 0, PH + 1.4)
        for yy in (py0 - 0.04, py1 - 0.02):
            add_box('niche', x + 3.4, x + 4.6, yy, yy + 0.06, 1.0, PH - 2.0)
    for y in np.arange(py0 + 6, py1 - 3, 8.0):
        if -HALF < y < HALF:
            continue
        add_box('walls', px0 - 1.2, px0, y - 1.6, y + 1.6, 0, PH + 0.6)
        add_box('walls', px0 - 1.8, px0 - 1.1, y - 0.8, y + 0.8, 0, PH + 1.4)
        add_box('niche', px0 - 0.04, px0 + 0.02, y + 3.4, y + 4.6, 1.0, PH - 2.0)
    W.merlons('PalMerN', px1 - px0, 'X', PH, ((px0 + px1) / 2, py1 - 0.4, 0), walls_m, h=1.6, w=1.0, gap=1.0, depth=0.8)
    W.merlons('PalMerS', px1 - px0, 'X', PH, ((px0 + px1) / 2, py0 + 0.4, 0), walls_m, h=1.6, w=1.0, gap=1.0, depth=0.8)
    W.merlons('PalMerW1', py1 - HALF, 'Y', PH, (px0 + 0.4, (py1 + HALF) / 2, 0), walls_m, h=1.6, w=1.0, gap=1.0, depth=0.8)
    W.merlons('PalMerW2', -HALF - py0, 'Y', PH, (px0 + 0.4, (-HALF + py0) / 2, 0), walls_m, h=1.6, w=1.0, gap=1.0, depth=0.8)
    # five courtyards in a row (W -> E), room blocks around them
    courts = [(75, 120, -130, -80), (125, 160, -140, -85), (165, 205, -150, -90), (210, 240, -140, -95), (95, 150, -40, 20)]
    prng = random.Random(3)
    for gx in np.arange(px0 + pw, px1 - pw, 14.0):
        for gy in np.arange(py0 + pw, py1 - pw, 14.0):
            cx, cy = gx + 7, gy + 7
            if any(a - 3 < cx < b + 3 and c - 3 < cy < d + 3 for a, b, c, d in courts):
                continue
            if cx < EAST + 4:
                continue
            h = prng.uniform(9, 12.5)
            add_box('mud', gx, min(gx + 14, px1 - pw), gy, min(gy + 14, py1 - pw), 0, h)
    # throne room (52 x 17) on the S side of the central court, glazed N facade
    add_box('walls', 160, 212, -172, -155, 0, 18.0)
    add_box('glaze_b', 162, 210, -155.2, -154.9, 1.0, 16.0)
    for k in range(24):
        add_box('glaze_y', 163 + k * 2.0, 164 + k * 2.0, -155.35, -155.2, 11.5, 13.0)
        add_box('glaze_w', 163.3 + k * 2.0, 163.7 + k * 2.0, -155.35, -155.2, 4.5, 4.9)

    # ---------------- inner city walls (Imgur-Enlil + Nemetti-Enlil) & Ishtar Gate ----------------
    for (yy, th_, hh) in ((INNER_WALL_Y, 6.5, 12.0), (INNER_WALL_Y + 12, 3.7, 10.0)):
        for (xa, xb) in ((RIVER_WALL_X, GATE[0] - 12), (GATE[0] + 12, 1500)):
            add_box('walls', xa, xb, yy, yy + th_, 0, hh)
            n = int((xb - xa) / 20)
            for k in range(n):
                x = xa + 10 + k * 20
                add_box('walls', x - 4, x + 4, yy - 2, yy + th_ + 2, 0, hh + 3.5)
            W.merlons('IWm%d_%d' % (yy, xa), xb - xa, 'X', hh, ((xa + xb) / 2, yy + 0.4, 0), walls_m, h=1.4, w=0.9, gap=0.9, depth=0.7)
    gx_, gy_ = GATE
    # front gate (lower, 12 m) and rear gate (23 m) towers, blue glaze with gold beasts
    for (y0g, y1g, hh) in ((INNER_WALL_Y - 8, INNER_WALL_Y + 4, 23.0), (INNER_WALL_Y + 6, INNER_WALL_Y + 22, 12.0)):
        for s in (-1, 1):
            add_box('glaze_b', gx_ + s * 3, gx_ + s * 12, y0g, y1g, 0, hh)
        add_box('glaze_b', gx_ - 3, gx_ + 3, y0g, y1g, 7.5 if hh < 15 else 12.0, hh)
        for row in range(int(hh / 3.2)):
            z = 1.6 + row * 3.0
            for s in (-1, 1):
                for k in range(3):
                    add_box('glaze_y', gx_ + s * (4.5 + k * 2.2) - 0.6, gx_ + s * (4.5 + k * 2.2) + 0.6, y0g - 0.15, y0g, z, z + 0.9)
        W.merlons('GateM%d' % hh, 22, 'X', hh, (gx_, y0g + 0.4, 0), glaze_b, h=1.5, w=1.0, gap=0.9, depth=0.8)
    # processional way south from the gate, flanked by glazed walls (lions)
    add_box('pave', gx_ - 10, gx_ + 10, -500, INNER_WALL_Y - 8, -0.1, 0.12)
    for s in (-1, 1):
        add_box('glaze_b', gx_ + s * 13 - 1.5, gx_ + s * 13 + 1.5, 140, INNER_WALL_Y - 8, 0, 8.0)
        for k in range(18):
            y = 145 + k * 4.2
            add_box('glaze_y', gx_ + s * 11.4 - 0.08, gx_ + s * 11.4 + 0.08, y, y + 2.0, 2.0, 3.2)

    # ---------------- Etemenanki (ziggurat) & temenos ----------------
    zx, zy = ZIG
    # r5: the shared toolkit ziggurat W.etemenanki() is built after the brick material exists (below)
    # temenos wall
    tw0 = 205.0
    for (a, b, c, d) in ((zx - tw0, zx + tw0, zy + tw0 - 4, zy + tw0), (zx - tw0, zx + tw0, zy - tw0, zy - tw0 + 4),
                         (zx - tw0, zx - tw0 + 4, zy - tw0 + 4.05, zy + tw0 - 4.05), (zx + tw0 - 4, zx + tw0, zy - tw0 + 4.05, zy + tw0 - 4.05)):
        add_box('walls', a, b, c, d, 0, 9.0)
    # Esagila (temple of Marduk) south of the temenos
    add_box('mud', zx - 40, zx + 40, zy - 340, zy - 260, 0, 16.0)

    _t('palace-gate')
    # ---------------- western quarter of the inner city (across the Euphrates) ----------------
    # quay wall with crenellated towers on the W bank, the Imgur-Enlil continued west along the N
    # line, a W wall and a S wall; a stone-pier bridge with a timber deck ~46 m S of Etemenanki.
    WQ = WEST_QUAY_X
    add_box('walls', WQ - 7, WQ, CITY_S, INNER_WALL_Y + 10, -9.0, RIVER_WALL_TOP)
    W.merlons('WestQuayMerlons', INNER_WALL_Y + 10 - CITY_S, 'Y', RIVER_WALL_TOP, (WQ - 0.4, (INNER_WALL_Y + 10 + CITY_S) / 2, 0),
              walls_m, h=1.5, w=0.9, gap=0.9, depth=0.7)
    for k in range(int((INNER_WALL_Y + 10 - CITY_S) / 20.0)):
        y = CITY_S + 10 + k * 20.0
        add_box('walls', WQ - 7.4, WQ + 2.2, y - 2.2, y + 2.2, -9.0, RIVER_WALL_TOP + 2.4)
        W.instance(ring_r, (WQ - 2.4, y, RIVER_WALL_TOP + 2.4), (0, 0, math.pi), 1.0, tw)
    ring_c = merlon_ring('CityTowerMerlons', 8.0, 10.5, walls_m, h=1.4, w=0.9, gap=0.9)
    for (xa, xb, ya, yb, hh, along) in ((WEST_WALL_X, WQ - 7, INNER_WALL_Y, INNER_WALL_Y + 6.5, 12.0, 'X'),
                                        (WEST_WALL_X, WQ - 7, CITY_S - 6.5, CITY_S, 11.0, 'X'),
                                        (WEST_WALL_X - 6.5, WEST_WALL_X, CITY_S - 6.5, INNER_WALL_Y + 6.5, 12.0, 'Y')):
        add_box('walls', xa, xb, ya, yb, 0, hh)
        L_ = (xb - xa) if along == 'X' else (yb - ya)
        for k in range(int(L_ / 20)):
            if along == 'X':
                xc_, yc_ = xa + 10 + k * 20, (ya + yb) / 2
                add_box('walls', xc_ - 4, xc_ + 4, ya - 2, yb + 2, 0, hh + 3.5)
                W.instance(ring_c, (xc_, yc_, hh + 3.5), (0, 0, 0), 1.0, tw)
            else:
                xc_, yc_ = (xa + xb) / 2, ya + 10 + k * 20
                add_box('walls', xa - 2, xb + 2, yc_ - 4, yc_ + 4, 0, hh + 3.5)
                W.instance(ring_c, (xc_, yc_, hh + 3.5), (0, 0, math.pi / 2), 1.0, tw)
        W.merlons('WWm%d_%d' % (int(xa), int(ya)), L_, along, hh, ((xa + xb) / 2, (ya + yb) / 2, 0), walls_m, h=1.4, w=0.9, gap=0.9, depth=0.7)
    _t('westwalls')
    # the bridge: 9 boat-shaped baked-brick/stone piers (21 x 6 m) and a timber deck
    stone = W.mat('BridgeStone', '#BFA982', rough=0.85, var=0.12, var_scale=0.3,
                  courses=dict(h=0.45, w=0.02, depth=0.3, vjoint=0.5), dirt=0.25, dirt_color='#5E5242')
    MATS['stone'] = stone
    x_a, x_b = RIVER_WALL_X - 5, WQ
    for k in range(9):
        xc_ = x_a + (k + 0.5) * (x_b - x_a) / 9.0
        add_box('stone', xc_ - 3.0, xc_ + 3.0, BRIDGE_Y - 9.0, BRIDGE_Y + 9.0, -9.0, 2.2)
        add_poly_prism('stone', [(BRIDGE_Y + 9.0, -9.0), (BRIDGE_Y + 12.0, -9.0), (BRIDGE_Y + 9.0, 2.2)], 'Y', xc_ - 3.0, xc_ + 3.0)
        add_poly_prism('stone', [(BRIDGE_Y - 9.0, -9.0), (BRIDGE_Y - 9.0, 2.2), (BRIDGE_Y - 12.0, -9.0)], 'Y', xc_ - 3.0, xc_ + 3.0)
    add_box('wood', x_b, x_a, BRIDGE_Y - 3.0, BRIDGE_Y + 3.0, 2.2, 2.7)
    for sgn in (-1, 1):
        add_box('wood', x_b, x_a, BRIDGE_Y + sgn * 2.9 - 0.08, BRIDGE_Y + sgn * 2.9 + 0.08, 2.7, 3.7)
    add_box('dark', RIVER_WALL_X - 0.1, RIVER_WALL_X + 0.2, BRIDGE_Y - 2.4, BRIDGE_Y + 2.4, 2.7, 5.6)
    add_box('dark', WQ - 0.2, WQ + 0.1, BRIDGE_Y - 2.4, BRIDGE_Y + 2.4, 2.7, 5.6)
    _t('bridge')
    # houses of the western quarter (denser near the river), a few temples
    wr = random.Random(23)
    for k in range(1700):
        x = WQ - 10 - (WQ - 10 - WEST_WALL_X - 12) * wr.random() ** 1.3
        y = wr.uniform(CITY_S + 10, INNER_WALL_Y - 12)
        if abs(y - BRIDGE_Y) < 14 and x > WQ - 60:
            continue
        w_, d_ = wr.uniform(7, 15), wr.uniform(7, 15)
        h = wr.uniform(3.5, 7.0)
        add_box('mud', x, x + w_, y, y + d_, -0.2, h)
        if wr.random() < 0.3:
            add_box('mud', x + 1, x + 4, y + 1, y + 4, h, h + 2.2)
    for (tx, ty, tw_, td_, th_) in ((-420, -760, 60, 45, 13.0), (-640, -240, 50, 50, 12.0), (-360, -1080, 40, 55, 11.0), (-820, 40, 55, 40, 12.0)):
        add_box('walls', tx, tx + tw_, ty, ty + td_, 0, th_)
        add_box('mud', tx + 8, tx + tw_ - 8, ty + 8, ty + td_ - 8, th_, th_ + 3.0)

    _t('westhouses')
    # ---------------- the city: houses (mud-brick, flat roofs) ----------------
    hr = random.Random(11)
    for k in range(2600):
        x = hr.uniform(-92, 1500); y = hr.uniform(-1250, INNER_WALL_Y - 5)
        if -75 < x < EAST + 1 and -75 < y < 75:
            continue
        if px0 - 12 < x < px1 + 12 and py0 - 12 < y < py1 + 12:
            continue
        if abs(x - zx) < tw0 + 10 and abs(y - zy) < tw0 + 10:
            continue
        if abs(x - gx_) < 18 and y > -500:
            continue
        if x < -60 and y > -120 and y < 100:
            continue
        w_, d_ = hr.uniform(7, 16), hr.uniform(7, 16)
        h = hr.uniform(3.5, 7.5)
        add_box('mud', x, x + w_, y, y + d_, -0.2, h)
        if hr.random() < 0.3:
            add_box('mud', x + 1, x + 4, y + 1, y + 4, h, h + 2.2)
    _t('easthouses')
    # north of the inner wall (outer city) and on the west bank (new city)
    for k in range(1500):
        if k < 900:
            x = hr.uniform(-90, 1500); y = hr.uniform(INNER_WALL_Y + 25, 1250)
        else:   # outer city north of the western quarter
            x = hr.uniform(WEST_WALL_X, WEST_QUAY_X - 20); y = hr.uniform(INNER_WALL_Y + 25, 900)
            if hr.random() < 0.4:
                continue
        w_, d_ = hr.uniform(7, 15), hr.uniform(7, 15)
        add_box('mud', x, x + w_, y, y + d_, -0.2, hr.uniform(3.5, 6.5))

    _t('city')
    MATS['zig'] = W.mat('ZigBrick', '#B8925E', rough=0.9, var=0.12, var_scale=0.05, var_color='#9C7A4B',
                        courses=dict(h=0.09, w=0.016, depth=0.3, vjoint=0.34), dirt=0.15, dirt_color='#7A654A')
    flush(MATS)
    for ob_ in bpy.data.objects:          # r6: smooth vault soffits (no facet steps near the crown)
        if ob_.name.startswith('M_vault') and ob_.type == 'MESH':
            ob_.data.shade_smooth()
    # r5: Etemenanki from the toolkit (same model as film 08): six stages, pilasters on every stage, the
    # glazed temple, and the southern triple stair of 0.5 m step slabs with the lateral flights running
    # ALONG the south face (foot x = +-45 m, top of stage 1 at x = +-4.5 m), as at Ur (Schmid).
    W.etemenanki(origin=(zx, zy), mats={'lower': MATS['zig'], 'shrine': glaze_b}, buttresses='all')

    _t('flush')
    def vine_extras(name, spread, height, n_tendril, n_bud, seed):
        """Curled tendrils and small green inflorescence clusters (Vitis in mid-April)."""
        r_ = random.Random(seed)
        bmt = bmesh.new()
        for k in range(n_tendril):
            c = Vector((r_.uniform(-spread, spread), r_.uniform(-spread, spread), r_.uniform(-height, height)))
            ax = r_.uniform(0, 6.283); pts = []
            for j in range(14):
                t = j / 13.0
                rr = 0.05 * (1 - 0.6 * t)
                pts.append(c + Vector((math.cos(ax) * t * 0.22 + rr * math.cos(t * 14), math.sin(ax) * t * 0.22 + rr * math.sin(t * 14), -0.12 * t + rr * math.sin(t * 9))))
            W._tube(bmt, pts, [0.004] * len(pts), 4)
        o1 = W.bm_to_obj(name + '_t', bmt, tendril_m)
        bmb = bmesh.new()
        for k in range(n_bud):
            c = Vector((r_.uniform(-spread, spread), r_.uniform(-spread, spread), r_.uniform(-height, height) - 0.08))
            for j in range(9):
                bmesh.ops.create_icosphere(bmb, subdivisions=1, radius=0.008,
                                           matrix=Matrix.Translation(c + Vector((r_.uniform(-0.012, 0.012), r_.uniform(-0.012, 0.012), -j * 0.005))))
        o2 = W.bm_to_obj(name + '_b', bmb, vine_bud)
        return W.join([o1, o2], name)

    # ---------------- plants: templates ----------------
    # several templates per species with different seeds, heights and crown shapes, so no two
    # neighbouring crowns repeat; instances also get anisotropic scale and random yaw.
    T_ = {}
    pr_ = random.Random(41)
    T_['date'] = [fine_palm('DateP%d' % k, height=pr_.uniform(8.5, 13), kind='date', seed=k, mats=(palm_trunk, palm_leaf),
                              fronds=pr_.randint(20, 28), lean=pr_.uniform(0.04, 0.14), season='flower',
                              offshoots=[0, 2, 0, 3, 1][k], skirt=(k % 2 == 1)) for k in range(5)]
    T_['date_tall'] = [fine_palm('DatePT%d' % k, k_r=0.8, height=pr_.uniform(15, 20), kind='date', seed=50 + k,
                                   mats=(palm_trunk, palm_leaf), lean=pr_.uniform(0.06, 0.16), season='flower',
                                   skirt=(k == 1)) for k in range(3)]
    _t('palms')
    T_['pom'] = [W.make_tree('Pom%d' % k, height=pr_.uniform(3.0, 4.4), crown_r=pr_.uniform(1.5, 2.2), kind='multistem',
                             seed=10 + k, mats=(bark, pom_leaf, pom_flower), trunk_r=0.06, bloom='#D8432A',
                             leaf_size=0.085, card_density=1.0, max_cards=15000, core_ao=0.0, ao=0.3,
                             crown_flat=0.6, crown='lobed', lobes=[7, 8, 9, 7][k]) for k in range(4)]
    T_['pom'] = [ragged(o, pom_leaf, 5000, 0.085, 700 + k, 0.45) for k, o in enumerate(T_['pom'])]
    _t('pom')
    T_['fig'] = []
    for k in range(2):
        f_ = W.make_tree('Fig%d' % k, height=pr_.uniform(4.5, 6.0), crown_r=pr_.uniform(2.6, 3.3),
                         kind='broadleaf', seed=20 + k, mats=(bark, fig_leaf), clumps=[5, 4, 6][k],
                         trunk_r=0.13, crown_flat=0.75, cards=False, core_ao=0.3, ao=0.3)
        f_ = leafify(f_, fig_leaf, 14000, 0.11, 920 + k, elong=0.95, shape='lobed', droop=0.25)   # r5: 0.2 -> 0.11 m, x2.7
        # r6 (structure / nature): the scaffold limbs of Fig1 rose bare above its leaf clumps (the "slingshot"
        # Y in 5/0096, found by ray probe). Leaf clusters now clothe every limb face above 45 % of the tree
        # height and off the trunk axis (cards within 0.25 m of the bark), so no limb ends bare.
        hh_ = f_.dimensions.z
        f_ = leafify(f_, fig_leaf, 4000, 0.11, 940 + k, elong=0.95, shape='lobed', droop=0.25, src_mat=bark,
                     zmin=0.45 * hh_, rmin=0.25, jitter=0.25)
        T_['fig'].append(f_)
    T_['fig'].append(W.make_tree('Fig2', height=pr_.uniform(4.5, 6.0), crown_r=pr_.uniform(2.6, 3.3), kind='broadleaf',
                                 seed=22, mats=(bark, fig_leaf), trunk_r=0.13, crown_flat=0.75, crown='lobed', lobes=6,
                                 leaf_shape='lobed', leaf_size=0.12, card_density=2.0, max_cards=16000, ao=0.3))
    T_['fig'][2] = ragged(T_['fig'][2], fig_leaf, 5000, 0.12, 722, 0.6)
    _t('fig')
    T_['tam'] = [W.make_tree('Tam%d' % k, height=pr_.uniform(4.0, 6.0), crown_r=pr_.uniform(2.2, 3.0), kind='tamarisk',
                             seed=30 + k, mats=(bark, tam_leaf, tam_flower), trunk_r=0.12, bloom=True, max_cards=12000) for k in range(3)]
    T_['cyp'] = [W.make_tree('Cyp%d' % k, height=pr_.uniform(8, 13), crown_r=pr_.uniform(1.2, 1.7), kind='cypress',
                             seed=40 + k, mats=(bark, cyp_leaf), trunk_r=0.2, leaf_size=0.09, card_density=2.6,
                             max_cards=22000, disp=0.16) for k in range(4)]   # r5: 0.24-0.39 m facets -> 9 cm sprays
    T_['jun'] = [W.make_tree('Jun%d' % k, height=pr_.uniform(4, 6), crown_r=pr_.uniform(1.8, 2.4), kind='cypress',
                             seed=45 + k, mats=(bark, jun_leaf), trunk_r=0.2, leaf_size=0.09, card_density=2.6,
                             max_cards=16000, disp=0.2) for k in range(2)]
    T_['pine'] = [W.make_tree('Pine%d' % k, height=pr_.uniform(8, 11), crown_r=pr_.uniform(3.2, 4.2), kind='pine',
                              seed=60 + k, mats=(bark, pine_leaf), trunk_r=0.25) for k in range(3)]
    _t('tam-pine')
    T_['oleander'] = [W.make_tree('Oleander%d' % k, height=pr_.uniform(2.0, 2.8), crown_r=pr_.uniform(1.1, 1.5),
                                  kind='multistem', seed=150 + k, mats=(bark, shrub_leaf), trunk_r=0.04, crown='lobed',
                                  bloom=['#E08AA8', '#F0E6E0'][k]) for k in range(2)]
    T_['myrtle'] = [W.make_tree('Myrtle%d' % k, height=pr_.uniform(1.3, 1.9), crown_r=pr_.uniform(0.8, 1.1),
                                kind='multistem', seed=160 + k, mats=(bark, myrtle_leaf), trunk_r=0.03, crown='lobed',
                                lobes=4, leaf_size=0.07, card_density=1.5) for k in range(2)]
    # r6 (nature [major]): Myrtle0 (ray probe, right of the path in 5/0096) still read as 8-10 stacked smooth
    # balls. Fewer, larger lobes (4) that merge, bigger 7 cm cards at x1.5 density, and a bed_herb-style
    # outlier pass (75 % of 3000 cards pushed up to 0.2 m out), so the outline is ragged, not beaded.
    T_['myrtle'] = [ragged(o, myrtle_leaf, 3000, 0.07, 760 + k, 0.2) for k, o in enumerate(T_['myrtle'])]
    T_['oleander'] = [ragged(o, shrub_leaf, 3000, 0.09, 770 + k, 0.25) for k, o in enumerate(T_['oleander'])]
    T_['poplar'] = [W.make_tree('EuPoplar%d' % k, height=pr_.uniform(8, 11), crown_r=pr_.uniform(2.6, 3.4), kind='broadleaf',
                                seed=70 + k, mats=(bark, pop_leaf), trunk_r=0.25, crown_flat=0.9, card_density=0.4) for k in range(3)]
    T_['willow'] = [W.make_tree('Willow%d' % k, height=pr_.uniform(6, 8), crown_r=pr_.uniform(3.4, 4.4), kind='broadleaf',
                                seed=80 + k, mats=(bark, wil_leaf), trunk_r=0.3, crown_flat=0.6, card_density=0.4) for k in range(2)]
    T_['tam_far'] = [W.make_tree('TamFar%d' % k, height=pr_.uniform(4, 6), crown_r=2.6, kind='tamarisk', seed=130 + k,
                                 mats=(bark, tam_leaf), trunk_r=0.12, card_density=0.4) for k in range(2)]
    # herbs and flowers: coriander/caper (white), thyme/sage (purple), fennel/chamomile (yellow),
    # anemone/poppy (red), leeks and garlic (blue-green), lettuce (light)
    _t('shrubs-far')
    herb_specs = [(herb_leaf, fl_white, 0.9, 0.45), (herb3_leaf, fl_purple, 0.8, 0.35), (herb2_leaf, fl_yellow, 0.95, 0.6),
                  (herb_leaf, fl_red, 0.7, 0.3), (herb3_leaf, None, 0.85, 0.5), (herb2_leaf, fl_white, 0.75, 0.3),
                  (herb_leaf, fl_purple, 1.0, 0.4)]
    T_['herb'] = [bed_herb('Herb%d' % k, mat=lm, flower_mat=fm, radius=r_, height=h_, seed=90 + k, leaf_size=0.06,
                           flowers=0.14 if fm is not None else 0.0, density=0.8, shape='blade' if k == 4 else 'leaf')
                  for k, (lm, fm, r_, h_) in enumerate(herb_specs)]       # r5: Herb4 = leek / garlic straps
    T_['shrub'] = T_['myrtle'] + T_['oleander'][:1] + [bed_herb('Shrub%d' % k, mat=shrub_leaf, flower_mat=[None, caper_flower][k],
                                                                radius=0.9, height=[0.9, 0.7][k], seed=95 + k, leaf_size=0.08,
                                                                flowers=0.08, density=0.75) for k in range(2)]
    _t('herbs')
    T_['reed'] = [W.make_reeds('Reed%d' % k, n=110, radius=2.6, height=3.0, mat=reed_m, seed=100 + k) for k in range(3)]
    # r6 (nature): toolkit pass-6 frond panicles (top 20 % of culms, alpha 0.7); the scene's opaque plume
    # colour is dropped so the semi-transparent toolkit plume material is used
    T_['reed_q'] = [W.make_reeds('ReedQ%d' % k, n=180, radius=1.8, height=2.8, mat=reed_m, seed=120 + k) for k in range(2)]
    T_['drape'] = [make_drape('Drape%d' % k, pr_.uniform(2.0, 3.6), pr_.uniform(2.4, 4.2),
                              ([vine_leaf, shrub_leaf, vine_leaf, caper_leaf][k % 4], [caper_flower, pom_flower, None, caper_flower, fl_purple, None][k % 6]),
                              110 + k, shape='lobed' if k % 2 == 0 else 'leaf') for k in range(8)]
    for lst in T_.values():
        for o in lst:
            W.hide_template(o)
    _t('drapes')
    for st in strips:
        x0, x1, y0, y1, z = st['rect']
        area = (x1 - x0) * (y1 - y0)
        z = z + 0.02
        top = st['side'] == 'T'
        # groundcover: beds of herbs, leeks and flowers (one kind per ~5 m bed), low shrubs between
        for k in range(int(area / 3.2)):
            x, y = rnd.uniform(x0 + 0.5, x1 - 0.5), rnd.uniform(y0 + 0.5, y1 - 0.5)
            if blocked(x, y) or (top and abs(x - WALK_X) < 2.0):
                continue
            bed = (int(math.floor(x / 5.0)) * 7 + int(math.floor(y / 5.0)) * 13) % len(T_['herb'])
            t = T_['herb'][bed] if rnd.random() < 0.8 else rnd.choice(T_['herb'] + T_['shrub'])
            plant(t, x, y, z, 1.0)
        # shrubs along the parapet (overhanging)
        if not top:
            n_ed = int(max(x1 - x0, y1 - y0) / 3.0)
            for k in range(n_ed):
                if st['side'] == 'W':
                    x, y = x0 + 0.4, rnd.uniform(y0, y1)
                elif st['side'] == 'N':
                    x, y = rnd.uniform(x0, x1), y1 - 0.4
                else:
                    x, y = rnd.uniform(x0, x1), y0 + 0.4
                if blocked(x, y):
                    continue
                plant(rnd.choice(T_['shrub']), x, y, z, 1.1)
        # trees
        dens = 19.0 if not top else 28.0
        for k in range(int(area / dens)):
            x, y = rnd.uniform(x0 + 1.0, x1 - 1.0), rnd.uniform(y0 + 1.0, y1 - 1.0)
            if blocked(x, y) or (top and abs(x - WALK_X) < 3.6):
                continue
            # distance to the next tier face behind
            dback = 99
            if st['back']:
                ax, val = st['back']
                dback = abs((x if ax == 'x' else y) - val)
            r = rnd.random()
            if top:   # the imported 'mountain' trees (cypress, pine, juniper) crown the top terrace
                pool = (T_['cyp'] * 2 + T_['pine'] * 2 + T_['pom'] * 3 + T_['date'] + T_['jun'] * 2 +
                        T_['fig'] * 2 + T_['tam'] * 2 + T_['date_tall'][:1] + T_['oleander'])
            else:
                pool = (T_['pom'] * 3 + T_['tam'] * 2 + T_['fig'] * 2 + T_['jun'] + T_['date'] + T_['cyp'] +
                        T_['oleander'] + T_['myrtle'])
            t = rnd.choice(pool)
            nm = t.name
            if dback < 3.2 and not (nm.startswith('Date') or nm.startswith('Cyp') or nm.startswith('Jun') or nm.startswith('Tam')):
                t = rnd.choice(T_['date'][:2] + T_['cyp'] + T_['jun'] + T_['tam'] + T_['oleander'])
            if top and WALK_X - 11 < x < WALK_X - 3.6 and abs(y) < 22:   # palms W of the walk: sun filters under the fronds
                t = rnd.choice(T_['date'] + T_['date_tall'][:1])
            if abs(x + 7.8) < 7.0 and y < -18 and not t.name.startswith('Pom'):   # keep the rack-focus sightline clear
                t = rnd.choice(T_['pom'] + T_['herb'])
            plant(t, x, y, z)
    _t('planting')
    # drapes over every terrace face
    for (side, i, cs, v, a, b) in faces:
        ztp = ztop(i) + PARA_H + 0.1
        u = a + 1.0 + rnd.uniform(0, 1.5)
        while u < b - 1.5:
            w = rnd.choice(T_['drape'])
            if side == 'S' and STAIR_X[0] - 2 < u < STAIR_X[1] + 2:
                u += 3; continue
            if side == 'W' and (abs(u - relay_y[i]) < 3.4 or (i == 0 and abs(u + 29.7) < 4.5)):
                u += 2; continue
            sc = rnd.uniform(0.8, 1.2)
            if side == 'W':
                W.instance(w, (v - 0.05, u, ztp), (0, 0, -math.pi / 2), sc, veg)
            elif side == 'N':
                W.instance(w, (u, v + 0.05, ztp), (0, 0, math.pi), sc, veg)
            else:
                W.instance(w, (u, v - 0.05, ztp), (0, 0, 0), sc, veg)
            u += rnd.uniform(2.2, 4.2) if side == 'W' else rnd.uniform(3.0, 6.0)

    # top terrace pergola with vines (S edge, used for the rack-focus foreground) and along the path
    zt = ztop(NT - 1)
    for k in range(7):
        x = -12 + k * 3.0
        for y in (-22.0, -19.0):
            add_box('wood', x - 0.1, x + 0.1, y - 0.1, y + 0.1, zt, zt + 2.6)
    add_box('wood', -12.2, 6.2, -22.15, -21.85, zt + 2.6, zt + 2.8)
    add_box('wood', -12.2, 6.2, -19.15, -18.85, zt + 2.6, zt + 2.8)
    for k in range(13):
        add_box('wood', -12 + k * 1.5 - 0.06, -12 + k * 1.5 + 0.06, -22.3, -18.7, zt + 2.8, zt + 2.9)
    vine_top = make_blob_cluster('VineCanopy', 40, 1.0, 0.1, (0.35, 0.6), vine_leaf, 300, flat=0.5, sub=1, disp=0.15, leaves=500, leaf_size=0.16, lobed=True)
    vine_top = W.join([vine_top, vine_extras('VineCanopyX', 1.0, 0.3, 14, 10, 301)], 'VineCanopy')
    W.hide_template(vine_top)
    for k in range(16):
        W.instance(vine_top, (-11.5 + k * 1.15, -20.5 + rnd.uniform(-0.8, 0.8), zt + 2.95), (0, 0, rnd.uniform(0, 6)),
                   (1.3, 1.6, 0.7), veg)
    for k in range(7):
        W.instance(T_['drape'][1], (-12 + k * 3.0, -22.2, zt + 2.9), (0, 0, 0), (0.6, 1, 0.7), veg)
    # N-S garden walk on the top terrace, from the palace side to the head of the S stair:
    # baked-brick paving in bitumen, brick kerbs, a running rill and an avenue of pomegranate, fig and cypress
    y0w, y1w = -ys(NT - 1) + PARA_T, ys(NT - 1) - PARA_T
    paving = W.mat('BrickPaving', '#B99563', rough=0.85, var=0.15, var_scale=0.6, var_color='#A07E50',
                   courses=dict(h=0.34, w=0.025, depth=0.6, vjoint=0.34, block_var=0.12), bump=0.15, bump_scale=8)
    W.box('GardenWalk', (2.4, 0.2, y1w - y0w), (WALK_X, (y0w + y1w) / 2, zt - 0.02), paving, rot=(math.pi / 2, 0, 0))
    for sgn in (-1, 1):
        add_box('coping', WALK_X + sgn * 1.2, WALK_X + sgn * 1.45, y0w, y1w, zt - 0.1, zt + 0.2)
    add_box('bitumen', WALK_X + 1.5, WALK_X + 2.0, y0w, y1w, zt - 0.1, zt + 0.12)
    rill = W.mat_water('Rill', color='#4E6050', rough=0.03, wave_scale=4.0, wave_strength=0.5, anim_speed=0.08)
    W.box('RillWater', (0.36, y1w - y0w, 0.1), (WALK_X + 1.75, (y0w + y1w) / 2, zt + 0.06), rill)
    k = 0
    y = y1w - 2.0
    rpalm = random.Random(88)        # r6: palm lean / jitter
    while y > y0w + 3.0:
        for sgn in (-1, 1):
            r_ = (k * 7 + (sgn > 0) * 3) % 10
            if sgn < 0 and (k % 2 == 1 or y > -8):   # W row in the shot-5 view: palms (high fronds, light gets in)
                t = T_['date'][k % 5]; sc = 0.95
            elif r_ in (0, 5):
                t = T_['cyp'][k % 4]; sc = 0.8
            elif r_ in (2, 7):
                t = T_['fig'][k % 3]; sc = 0.75
            elif r_ == 9:
                t = T_['date'][(k + 2) % 5]; sc = 0.9
            else:
                t = T_['pom'][(k + sgn) % 4]; sc = 1.05
            xx = WALK_X + sgn * ((3.6 if y > -8 else 3.0) if sgn < 0 else 4.0) + rnd.uniform(-0.3, 0.3)
            if t.name.startswith('Date'):
                # r6 (structure review): the W-row palms read as a colonnade (vertical, equal spacing). Each
                # trunk now leans 2-6 deg in a random direction, sits up to 1.1 m off the row rhythm and
                # 0.6 m off the row line, and varies more in height.
                # (own random stream: the shared `rnd` sequence, and so the rest of the layout, is unchanged)
                la_, ld_ = rpalm.uniform(0, 2 * math.pi), math.radians(rpalm.uniform(2.0, 6.0))
                yj_, yaw_, sc_ = rnd.uniform(-0.4, 0.4), rnd.uniform(0, 6.3), rnd.uniform(0.9, 1.1)
                W.instance(t, (xx + rpalm.uniform(-0.6, 0.6) * (sgn < 0), y + yj_ * 2.75, zt + 0.04),
                           (ld_ * math.cos(la_), ld_ * math.sin(la_), yaw_), sc * (sc_ - 1.0) * 1.6 + sc * rpalm.uniform(0.93, 1.07), veg)
            else:
                W.instance(t, (xx, y + rnd.uniform(-0.4, 0.4), zt + 0.04), (0, 0, rnd.uniform(0, 6.3)), sc * rnd.uniform(0.9, 1.1), veg)
            # flowering herbs at the foot of the avenue
            W.instance(rnd.choice(T_['herb']), (WALK_X + sgn * 2.3, y + 1.5, zt + 0.04), (0, 0, rnd.uniform(0, 6.3)), 0.7, veg)
        k += 1
        y -= 3.3


    # ---------------- fields, canals and palm groves around the city ----------------
    land = W.coll('Landscape')
    def in_west_city(X, Y):
        return (X > WEST_WALL_X - 12) & (X < WEST_QUAY_X + 2) & (Y > CITY_S - 12) & (Y < INNER_WALL_Y + 14)
    def in_east_city(X, Y):
        return (X > RIVER_WALL_X - 6) & (X < 1500) & (Y > -1262) & (Y < INNER_WALL_Y + 20)
    def fast_scatter(templates, n, x0, x1, y0, y1, mask_fn, seed, scale=(0.85, 1.2)):
        rg = np.random.default_rng(seed)
        X = rg.uniform(x0, x1, n * 6); Y = rg.uniform(y0, y1, n * 6)
        ok = mask_fn(X, Y)
        X, Y = X[ok][:n], Y[ok][:n]
        Z = height_fn(X, Y)
        r2 = random.Random(seed)
        for x, y, z in zip(X, Y, Z):
            sc = r2.uniform(*scale)
            W.instance(r2.choice(templates), (float(x), float(y), float(z) - 0.1), (0, 0, r2.uniform(0, 6.283)),
                       (sc, sc, sc * r2.uniform(0.85, 1.15)), land)
    # irrigation canals: N-S on the west bank beyond the wall, E-W south of the city on both banks
    cm = W.mat_water('Canal', color='#56664E', rough=0.04, wave_scale=1.0, wave_strength=0.1)
    cx_list = [WEST_WALL_X - 300 - k * 420 for k in range(5)]
    cy_list = [-1500 - k * 520 for k in range(4)] + [1400 + k * 600 for k in range(4)]
    for k, x in enumerate(cx_list):
        W.box('CanalNS%d' % k, (4.0, 7000, 0.2), (x, 0, float(height_fn(np.array([x]), np.array([0.0]))[0]) + 0.02), cm)
    for k, y in enumerate(cy_list):
        W.box('CanalEW%d' % k, (5800, 3.0, 0.2), (-500, y, 0.04), cm)
    cxa = np.array(cx_list); cya = np.array(cy_list)
    def canal_d(X, Y):
        dx = np.min(np.abs(X[:, None] - cxa[None, :]), axis=1)
        dy = np.min(np.abs(Y[:, None] - cya[None, :]), axis=1)
        return np.minimum(dx, dy)
    def river_d(X, Y):
        return np.abs(np.abs(X - river_xc(Y)) - 70.0)
    # barley fields (green and ripening gold in April), fallow and flax, between the canals
    f_mats = [W.mat('BarleyGreen', '#6F8434', 0.9, var=0.22, var_scale=0.04, var_color='#8C9A44'),
              W.mat('BarleyGold', '#B3A052', 0.9, var=0.2, var_scale=0.04, var_color='#C7B464'),
              W.mat('BarleyRipe', '#9C9446', 0.9, var=0.2, var_scale=0.04, var_color='#B7A85A'),
              W.mat('Fallow', '#8E7754', 0.95, var=0.15, var_scale=0.05)]
    fr_ = random.Random(31)
    fbm_ = {}
    def field(x0, x1, y0, y1, k):
        cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
        X = np.array([x0, x1, x0, x1, cx_]); Y = np.array([y0, y0, y1, y1, cy_])
        z = float(np.max(height_fn(X, Y)))
        if z < -0.4:
            return
        add_box('field%d' % fr_.choice([0, 0, 1, 1, 2, 3]), x0, x1, y0, y1, z - 0.16, z + 0.04)
    nf = 0
    # west bank beyond the wall
    for xa, xb in zip([WEST_WALL_X - 60] + cx_list[:-1], cx_list):
        xa_, xb_ = xb + 70, xa - 70
        if xb_ - xa_ < 60:
            continue
        y = -3200.0
        while y < 3200:
            L_ = fr_.uniform(140, 300)
            nx = fr_.choice([1, 2, 2, 3])
            for j in range(nx):
                u0 = xa_ + (xb_ - xa_) * j / nx + 4; u1 = xa_ + (xb_ - xa_) * (j + 1) / nx - 4
                field(u0, u1, y + 4, y + L_ - 4, nf); nf += 1
            y += L_
    # south of the city (east bank: foreground of the opening shot) and north of the outer city
    for (xa_, xb_, ya_, yb_) in ((-60, 2200, -3200, -1330), (-60, 2200, 1300, 3000), (1560, 3200, -1300, 1300),
                                 (WEST_WALL_X - 40, -330, -3200, -1340), (WEST_WALL_X - 40, -330, 1000, 3000)):
        x = xa_
        while x < xb_:
            W_ = fr_.uniform(160, 320); y = ya_
            while y < yb_:
                L_ = fr_.uniform(120, 260)
                X = np.array([x + W_ / 2]); Y = np.array([y + L_ / 2])
                if canal_d(X, Y)[0] > 45:
                    field(x + 4, x + W_ - 4, y + 4, min(y + L_, yb_) - 4, nf); nf += 1
                y += L_
            x += W_
    _t('fields')
    flush(dict(MATS, **{'field%d' % k: m_ for k, m_ in enumerate(f_mats)}))
    palms = T_['date'] * 2 + T_['date_tall']
    # date groves: dense, 6-8 m apart, lining the canals and the river; clumps elsewhere
    def grove_mask(X, Y):
        near = (canal_d(X, Y) < 55) | (river_d(X, Y) < 140)
        clump = W.fbm(X, Y, 0.004, 3, seed=21) > 0.18
        return (near | clump) & ~in_west_city(X, Y) & ~in_east_city(X, Y) & (height_fn(X, Y) > -0.5)
    fast_scatter(palms, 9000, -3600, -60, -3600, 3600, grove_mask, 5)
    _t('palmsW')
    fast_scatter(palms, 4500, -90, 3400, -3600, 3600, grove_mask, 6)
    # a continuous 20-40 m date-palm band on both banks wherever the river runs outside the walls
    def bank_band(X, Y):
        return (np.abs(np.abs(X - river_xc(Y)) - 92.0) < 18.0) & ~in_west_city(X, Y) & ~in_east_city(X, Y) & \
               ((Y > INNER_WALL_Y + 14) | (Y < CITY_S - 12)) & (height_fn(X, Y) > -0.3)
    fast_scatter(palms, 3200, -800, 600, -3600, 3600, bank_band, 12, scale=(0.8, 1.15))
    # palms & poplars in courtyard gardens inside both halves of the city
    def in_city(r):
        if r.random() < 0.35:
            return r.uniform(WEST_WALL_X + 10, WEST_QUAY_X - 12), r.uniform(CITY_S + 10, INNER_WALL_Y - 10)
        return r.uniform(-90, 1500), r.uniform(-1250, INNER_WALL_Y - 5)
    def avoid_city(x, y):
        return (-75 < x < EAST + 6 and -75 < y < 75) or (px0 - 4 < x < px1 + 4 and py0 - 4 < y < py1 + 4) or \
               (abs(x - zx) < 210 and abs(y - zy) < 210) or (x < -70 and -120 < y < 100 and x > -110)
    _t('palmsE')
    W.scatter(T_['date'] + T_['poplar'][:1], 1600, in_city, None, seed=8, scale=(0.8, 1.1), collection=land, avoid_fn=avoid_city,
              mode='cluster', cluster_n=70, cluster_sigma=9.0)   # r5 (nature): palm groves ~6-7 m apart, not 40 m sticks
    # riverside strip between river wall and gardens: a few palms, kept off the sun line and the channel
    for (x, y) in ((-88, 72), (-84, 85), (-90, -78), (-72, -88), (-92, 40), (-88, -32), (-70, 30)):
        plant(rnd.choice(T_['date_tall'] + T_['date']), x, y, 0.05, coll=land)
    # Euphrates bank forest (Populus euphratica, tamarisk, willow) with a reed fringe, outside the walls
    def waterline(r):
        for _ in range(60):
            y = r.choice([r.uniform(-3200, -1300), r.uniform(300, 3200)])
            xc = float(river_xc(np.array([y]))[0])
            side = r.choice([-1, 1])
            x = xc + side * r.uniform(58, 78)
            z = float(height_fn(np.array([x]), np.array([y]))[0])
            if WATER_Z - 0.6 < z < WATER_Z + 1.5:
                return x, y
        return 90000, 90000
    W.scatter(T_['reed'], 1400, waterline, height_fn, seed=9, scale=(0.8, 1.3), collection=land)
    def bankline(r):
        for _ in range(60):
            y = r.choice([r.uniform(-3200, -1300), r.uniform(300, 3200)])
            xc = float(river_xc(np.array([y]))[0])
            side = r.choice([-1, 1])
            x = xc + side * r.uniform(74, 110)
            z = float(height_fn(np.array([x]), np.array([y]))[0])
            if z > WATER_Z + 0.8:
                return x, y
        return 90000, 90000
    W.scatter(T_['willow'] + T_['poplar'] * 2 + T_['tam_far'] * 2, 900, bankline, height_fn, seed=10, scale=(0.9, 1.3),
              collection=land, mode='cluster')
    # reeds at the foot of the quay ledge, in frame of the quay shot, and further south
    # r4: a continuous fringe every ~1.6 m along the ledge foot from just N of the shadufs (y -90) on
    for k, y in enumerate(np.arange(-90.0, -6.0, 1.6)):
        plant(T_['reed_q'][k % 2], RIVER_WALL_X - 6.3 - rnd.uniform(0, 0.9), y + rnd.uniform(-0.5, 0.5), WATER_Z - 0.4,
              rnd.uniform(0.8, 1.0), coll=land)
    for k in range(10):
        y = -440 - k * 14 + rnd.uniform(-4, 4)
        plant(rnd.choice(T_['reed']), RIVER_WALL_X - 9.5, y, WATER_Z - 0.4, coll=land)

    _t('bank')
    _t('boats')
    _t('birds')
    # ---------------- shots (60 s) ----------------
    # per-shot handles: leaf-AO strength (scales the toolkit leaf_ao darkening) and river roughness
    ao_scales = []
    for m_ in bpy.data.materials:
        if not m_.get('tk_ao') or not m_.node_tree:
            continue
        nt = m_.node_tree
        for nd in list(nt.nodes):
            if nd.type == 'ATTRIBUTE' and nd.attribute_name == 'leaf_ao':
                for lk in list(nd.outputs['Factor'].links):
                    if lk.to_node.type == 'MIX':
                        mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
                        mm.inputs[1].default_value = 1.0
                        to = lk.to_socket
                        nt.links.remove(lk)
                        nt.links.new(nd.outputs['Factor'], mm.inputs[0]); nt.links.new(mm.outputs[0], to)
                        ao_scales.append(mm)
    river_bsdf = [nd for nd in water.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED']
    river_rough = [nd.inputs['Roughness'].default_value for nd in river_bsdf]
    DAY_FOG = dict(dist=4800, color='#D6BE98', strength=1.0, maxf=0.68, start=150)
    sun_ang0 = W.S['sun'].data.angle
    spp_q = W.QUALITY.get(quality, (0, 0, 0, 0))[2]
    def light(elev, sun_s, kelvin, sky_s, expo=0.0, gal=0.0, gal2=0.0, gal3=0.0, fill=0.0, fill2=0.0, ao=1.0, rough=None, fog=DAY_FOG,
              sun_angle=None, final_spp=None):
        def f():
            # r6 (final-frame time): per-shot sample count at final quality only (other qualities untouched)
            if quality == 'final' and spp_q:
                sc_ = bpy.context.scene
                sc_.cycles.samples = final_spp or spp_q
                sc_.cycles.adaptive_min_samples = max(4, sc_.cycles.samples // 4)
            W.set_sun(elev, SUN_AZ + (12 - elev) * 0.25, strength=sun_s, kelvin=kelvin)
            W.S['sun'].data.angle = math.radians(sun_angle) if sun_angle else sun_ang0
            W.S['sky_bg'].inputs['Strength'].default_value = sky_s
            bpy.context.scene.view_settings.exposure = expo
            for ld in gal_lights:
                ld.energy = gal
            for ld in gal_lights2:
                ld.energy = gal2
            for ld in gal_lights3:
                ld.energy = gal3
            walk_fill.data.energy = fill
            walk_fill2.data.energy = fill2
            for mm in ao_scales:
                mm.inputs[1].default_value = ao
            for nd, r0 in zip(river_bsdf, river_rough):
                nd.inputs['Roughness'].default_value = r0 if rough is None else rough
            W.set_fog(**fog)
        return f
    plain_l = light(SUN_ELEV, 4.6, 3700, 0.12, fog=dict(DAY_FOG, dist=4000, maxf=0.7, start=300, far=(3500, 9000)))
    golden = light(SUN_ELEV, 4.6, 3700, 0.12)
    # r6: shot 5 at final quality renders 20 samples (28): -25 % CPU per frame, no visible difference after
    # denoising (r6_02/tf4/cmp.png: mean abs difference 1.6 levels)
    garden = light(SUN_ELEV, 4.6, 3700, 0.12, expo=1.5, fill=1500.0, fill2=900.0, ao=0.5, final_spp=20)
    # r6 (light review [major]): the three stacked fill-card sets (300 / 140 / 110 W) made the gallery a
    # flat lightbox (luma 167, p5 130, p95 222). Cut to a skylight hint; the sun patches carry the space.
    gallery = light(SUN_ELEV, 4.6, 3700, 0.12, expo=0.4, gal=GAL_E[0], gal2=GAL_E[1], gal3=GAL_E[2], sun_angle=0.5)
    rack_l = light(SUN_ELEV, 4.6, 3700, 0.12, expo=-0.3)
    dusk = light(5.0, 3.2, 2900, 0.09, expo=0.8, rough=0.03,
                 fog=dict(dist=3000, color='#9E7E70', strength=0.45, maxf=0.6, start=200))
    # rack-focus line: from the S edge of the top terrace toward Etemenanki
    c6 = Vector((-7.6, -23.6, zt + 1.75))
    zig_aim = Vector((zx, zy, 55.0))
    def zig_r(cp, deg=-5.0):
        # r5 (cinema): aim 5 deg right of Etemenanki, so it sits on the left third and the vine owns the right
        v = zig_aim - cp
        return cp + Matrix.Rotation(math.radians(deg), 3, 'Z') @ v
    d6 = (zig_aim - c6).normalized()
    near6 = c6 + d6 * 2.6
    spray = make_blob_cluster('VineSpray', 14, 0.55, 0.9, (0.18, 0.3), vine_leaf, 333, disp=0.05, leaves=520,
                              leaf_size=0.12, core=False, lobed=True, hi=True)
    spray.location = (near6.x - 0.85, near6.y, near6.z - 0.75)
    ex = vine_extras('VineSprayX', 0.3, 0.25, 12, 9, 334)       # tendrils + flower clusters in the focus plane
    ex.location = (near6.x - 0.5, near6.y, near6.z - 0.15)
    # r4: a tendril and a flower cluster ON the focus plane (2.6 m from the lens at frame 11)
    rt6 = d6.cross(Vector((0, 0, 1))).normalized(); up6 = rt6.cross(d6).normalized()
    for j, (u_, v_) in enumerate(((0.10, 0.02), (0.15, -0.07))):
        exf = vine_extras('VineFocus%d' % j, 0.01, 0.01, 1, 1, 340 + j)
        exf.location = c6 + (d6 + rt6 * u_ + up6 * v_).normalized() * 2.6
    # r5 (nature): a shoot tip arching out of the spray with its tendril in silhouette against the sky
    # (upper middle of frame 11, on the 2.6 m focus plane), not lost inside the leaf mass
    ca = c6 + (d6 + rt6 * 0.15 + up6 * (-0.005)).normalized() * 2.62
    cb = c6 + (d6 + rt6 * (-0.035) + up6 * 0.05).normalized() * 2.6
    cm_ = (ca + cb) / 2 + up6 * 0.07
    bmc_ = bmesh.new()
    W._tube(bmc_, [ca, (ca + cm_) / 2 + up6 * 0.02, cm_, (cm_ + cb) / 2 + up6 * 0.01, cb], [0.007, 0.006, 0.005, 0.004, 0.003], 6)
    # coiled tendril hanging from the shoot tip
    tp = []
    for j in range(26):
        t_ = j / 25.0
        rr = 0.022 * (1 - 0.55 * t_)
        tp.append(cb + rt6 * (-0.05 * t_ + rr * math.cos(t_ * 17)) + up6 * (0.03 * t_ - 0.15 * t_ * t_) + d6 * (rr * math.sin(t_ * 17)))
    W._tube(bmc_, tp, [0.0022] * len(tp), 5)
    # a second, forked tendril reaching up
    tp2 = []
    for j in range(20):
        t_ = j / 19.0
        rr = 0.016 * (1 - 0.5 * t_)
        tp2.append(cm_ + rt6 * (0.02 * t_ + rr * math.cos(t_ * 15)) + up6 * (0.11 * t_) + d6 * (rr * math.sin(t_ * 15)))
    W._tube(bmc_, tp2, [0.002] * len(tp2), 5)
    W.bm_to_obj('VineShootTip', bmc_, tendril_m)
    bms = bmesh.new(); W._tube(bms, [(near6.x - 0.85, near6.y, zt), (near6.x - 0.83, near6.y, zt + 2.2)], [0.05, 0.04], 6)
    W.bm_to_obj('VinePost', bms, wood)
    # shot 5: no card shrubs or tree crowns within 3 m of the camera path (flat card facets at the lens)
    (ax_, ay_), (bx_, by_) = T5_CAM
    def _seg_d(x, y):
        dx, dy = bx_ - ax_, by_ - ay_
        t = max(0.0, min(1.0, ((x - ax_) * dx + (y - ay_) * dy) / (dx * dx + dy * dy)))
        return math.hypot(x - ax_ - t * dx, y - ay_ - t * dy)
    n_cull = 0
    for ob in list(veg.objects):
        dn = ob.data.name if ob.data else ''
        if dn.startswith(('Myrtle', 'Shrub', 'Oleander', 'Pom', 'Fig', 'Tam', 'Jun', 'Cyp', 'Pine')) and \
                ob.location.z > zt - 1.0 and _seg_d(ob.location.x, ob.location.y) < 3.0:
            bpy.data.objects.remove(ob, do_unlink=True); n_cull += 1
    print('shot-5 camera-path cull:', n_cull, flush=True)
    # r7 (nature [major] / structure): the pale, flat-faceted "crumpled paper" mass in the top-left corner of
    # shot 5 (x 0-120, y 0-210 for the whole shot) is the E-avenue cypress at (23.8, 5.1), 8-12 m from the lens
    # (ray probe r7_02/p1.log; not a fig / pomegranate). Its sunlit spray core reads as facets at that size, so
    # it is moved 2.4 m east, just outside the left frame edge for all of shot 5.
    for ob in list(veg.objects):
        dn = ob.data.name if ob.data else ''
        if dn.startswith('Cyp') and abs(ob.location.x - (WALK_X + 4.0)) < 0.6 and -2.0 < ob.location.y < 10.0 \
                and ob.location.z > zt - 1.0:
            ob.location.x += 2.4
            print('shot-5 corner cypress moved:', ob.name, tuple(round(c, 2) for c in ob.location), flush=True)
    # r5: render-hidden box proxy of the garden block for motion_check SUBJECTS
    pbm = bmesh.new()
    bmesh.ops.create_cube(pbm, size=1.0, matrix=Matrix.Translation((0.0, 0.0, 16.0)) @ Matrix.Diagonal((120.0, 120.0, 32.0, 1)))
    gb = W.bm_to_obj('GardenBlock', pbm, None)
    gb.hide_render = True; gb.visible_camera = False; gb.visible_shadow = False
    WZ, RW, LT = WATER_Z, RIVER_WALL_X, LEDGE_TOP
    shots = [
        # 1. the plain: a long descending drift from the SE over barley and palm groves; the gardens'
        #    block between Etemenanki and the palace, the river and the western quarter beyond
        W.Shot('plain', 0, 9, [(0, (380, -1250, 170), (-60, -620, 10), 24),
                               (9, (187, -650, 95), (-60, 0, 20), 50)], setup=plain_l),
        # 2. the quay: walking pace along the ledge, shadufs filling the cistern, egrets ahead
        W.Shot('quay', 9, 7, [(0, (RW - 12.0, -141, LT + 1.5), (RW - 42, -40, LT + 1.2), 35),
                              (7, (RW - 5.0, -124, LT + 1.55), (RW - 29, -16, LT + 1.5), 35)],
               setup=golden, shake=0.01),
        # 3. hero crane reveal from the river: the relay of shadufs climbing the terraces
        W.Shot('reveal', 16, 13, [(0, (-142, -118, WZ + 1.8), (-100, -40, 4.0), 28),
                                  (5.5, (-150, -128, 14.0), (-70, -25, 9.0), 28),
                                  (13, (-152, -116, 36.0), (-22, -6, 10.0), 28)], setup=golden),
        # 4. inside the tier-0 gallery: dolly N along the vault, turn into an arch mouth and look out
        #    at the tier-0 shaduf relay
        # final-render fix: since r5 the exit path crossed the arcade wall (x -60..-58.4) at y ~ -34,
        # through the pier, giving ~0.75 s of black. The path is shifted north so it leaves through
        # the middle of the arch centred at y = -29.7 (3.0 m wide); targets shifted with it.
        W.Shot('gallery', 29, 9, [(0, (-56.9, -42.6, 1.65), (-57.0, -3.6, 2.3), 21),
                                  (5.0, (-57.3, -30.6, 1.65), (-58.2, -3.6, 2.3), 21),
                                  (9, (-63.0, -28.6, 1.7), (-68.1, -13.65, 2.9), 21)], setup=gallery, shake=0.006),   # r5: 1.5 m further out, 6 deg left
        # 5. the top-terrace walk: strollers on the left third, the avenue receding on the right
        #    (camera W of the group: facing S, east is screen-left)
        W.Shot('terrace', 38, 8, [(0, (T5_CAM[0][0], T5_CAM[0][1], zt + 1.35), (WALK_X - 0.55, -40, zt + 2.6), 35),
                                  (8, (T5_CAM[1][0], T5_CAM[1][1], zt + 1.4), (WALK_X - 4.0, -46, zt + 2.8), 35)],
               setup=garden, shake=0.008),
        # 6. rack focus: young vine leaves -> Etemenanki 900 m S in the haze
        W.Shot('rack', 46, 5.5, [(0, tuple(c6), tuple(near6), 85), (1.2, tuple(c6), tuple(near6), 85),
                                 (3.6, tuple(c6 + Vector((0.3, 0, 0))), tuple(zig_r(c6 + Vector((0.3, 0, 0)))), 85),
                                 (5.5, tuple(c6 + Vector((0.38, 0, 0))), tuple(zig_r(c6 + Vector((0.38, 0, 0)))), 85)], fstop=2.0, setup=rack_l),
        # 7. closing: from high over the palace (SE), a slow crane down toward the stepped gardens
        #    seen against the sunset river and the western quarter (contre-jour, new direction)
        # r6 (cinema): the r5 end (above the roofs at z 16) left the lower 38 % of the frame a flat, unlit
        # wall and roof boxes; the reviewer's (150, -140, 19.5) was rendered and still showed the facing wall
        # (r6_02/c7/C1). The crane now descends from over the palace's S front onto the W palace wall-walk
        # (eye 1.8 m above the walk): the merlon row and their shadow stripes recede as a leading line into
        # the stepped gardens, which stand against the sunset sky (r6_02/c7/C3).
        W.Shot('dusk', 51.5, 8.5, [(0, (98, -228, 35), (-36, 46, 27), 35),
                                   (8.5, (63.5, -185, 15.8), (-30, 20, 22), 35)], setup=dusk),
    ]
    return shots
