"""02 - The Hanging Gardens of Babylon, c. 580 BCE (Nebuchadnezzar II).

Built from research/02_hanging_gardens.md. Origin = centre of the garden footprint at
city ground level, +Y north, +X east. The gardens (120 x 120 m, 5 tiers, top ~23 m)
step up from the Euphrates river wall (W) to the Southern Palace (E), on the palace's
W/NW riverfront (Reade's placement). Mid-April, ~1 h before sunset: sun elev 12 deg,
azimuth 280 deg (WNW); dusk pull-back at elev 5 deg.

Lifting machinery: chain-of-pots (bucket chain) in an enclosed shaft at the SW corner,
with a windlass house over it, and shadufs at river level. NO Archimedes screw.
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
SHAFT = (-58.4, -55.3)      # shaft cell (x and y range, SW corner of tier 0)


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
    city = (X > RIVER_WALL_X + 1.0) & (np.abs(Y) < 1250)
    z = np.where(city, np.maximum(z, 0.0) * 0 + 0.0 + 0.05 * W.fbm(X, Y, 0.05, 2, seed=5), z)
    return z


# ---------------------------------------------------------------------------
# mesh accumulators (one object per material keeps the object count low)
# ---------------------------------------------------------------------------
BMS = {}


def bm_of(key):
    if key not in BMS:
        BMS[key] = bmesh.new()
    return BMS[key]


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
        objs[key] = W.bm_to_obj('M_' + key, bm, mats[key])
    BMS.clear()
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
    NV = 10
    for k in range(NV + 1):
        w = GAL * k / NV
        z = z0 + VAULT_SPRING + math.sqrt(max(0, R * R - (w - GAL / 2) ** 2)) - (R - VAULT_RISE)
        prof.append((vi - s * w, z))
    add_quads('vault', [[P(gal_lo, v, z) for v, z in prof], [P(gal_hi, v, z) for v, z in prof]])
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
        if i == 0:
            add_box('brick', SHAFT[1], EAST, -gy, gy, z0, z0 + H)          # core
            add_box('brick', x_w + T, x_w + INSET, gy, y_s - T, z0, z0 + H)  # NW corner block
            add_box('brick', -55.3, -54.9, -y_s + T, -gy, z0, z0 + H)      # S gallery end wall (shaft side)
        else:
            add_box('brick', x_w + INSET, EAST, -gy, gy, z0, z0 + H)
            add_box('brick', x_w + T, x_w + INSET, gy, y_s - T, z0, z0 + H)
            add_box('brick', x_w + T, x_w + INSET, -y_s + T, -gy, z0, z0 + H)
        # soil strips (top of this tier not covered by the next one)
        zt = z0 + H
        if i < NT - 1:
            xn, yn = xw(i + 1), ys(i + 1)
            ylo = -(y_s - PARA_T)
            wy0 = -53.6 if i == 0 else ylo
            sw = (x_w + PARA_T, xn, wy0, y_s - PARA_T, zt)
            sn = (xn, EAST, yn, y_s - PARA_T, zt)
            ss = ((-53.6 if i == 0 else xn), EAST, ylo, -yn, zt)
            for (a, b, c, d, z) in (sw, sn, ss):
                add_box('soil', a, b, c, d, z - 0.35, z + 0.04)
            strips.append(dict(tier=i, side='W', rect=sw, back=('x', xn)))
            strips.append(dict(tier=i, side='N', rect=sn, back=('y', yn)))
            strips.append(dict(tier=i, side='S', rect=ss, back=('y', -yn)))
        else:
            r = (x_w + PARA_T, EAST, -(y_s - PARA_T), y_s - PARA_T, zt)
            add_box('soil', r[0], r[1], r[2], r[3], zt - 0.35, zt + 0.04)
            strips.append(dict(tier=i, side='T', rect=r, back=None))
    # podium plinth / pavement around the foot
    add_box('pave', -HALF - 3, EAST, -HALF - 3, HALF + 3, -0.3, 0.06)
    # windlass house over the bucket-chain shaft (SW corner of tier 0)
    hx0, hx1 = -60.0, -53.4
    zb, zh = TH - 0.4, TH + 4.0
    add_box('brick', hx0, hx1, hx0, hx0 + 0.8, zb, zh)
    add_box('brick', hx0, hx0 + 0.8, hx0, hx1, zb, zh)
    add_box('brick', hx0, hx1, hx1 - 0.8, hx1, zb, zh)
    add_box('brick', hx1 - 0.8, hx1, hx0, hx0 + 2.0, zb, zh)              # E wall with door
    add_box('brick', hx1 - 0.8, hx1, hx0 + 3.8, hx1, zb, zh)
    add_box('brick', hx1 - 0.8, hx1, hx0 + 2.0, hx0 + 3.8, zh - 1.2, zh)
    add_box('beam', hx0 - 0.3, hx1 + 0.3, hx0 - 0.3, hx1 + 0.3, zh, zh + 0.35)
    W.merlons('HutMerlonsS', hx1 - hx0, 'X', zh + 0.35, ((hx0 + hx1) / 2, hx0 + 0.3, 0), MATS['brick'], h=1.1, w=0.7, gap=0.6, depth=0.6)
    W.merlons('HutMerlonsW', hx1 - hx0, 'Y', zh + 0.35, (hx0 + 0.3, (hx0 + hx1) / 2, 0), MATS['brick'], h=1.1, w=0.7, gap=0.6, depth=0.6)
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
    # header tank on the top terrace (SW) and the second windlass house beside it
    tx0, ty0 = xw(NT - 1) + 2.0, -ys(NT - 1) + 2.0
    zt = ztop(NT - 1)
    add_box('brick', tx0, tx0 + 7, ty0, ty0 + 0.6, zt, zt + 1.2)
    add_box('brick', tx0, tx0 + 7, ty0 + 4.4, ty0 + 5, zt, zt + 1.2)
    add_box('brick', tx0, tx0 + 0.6, ty0, ty0 + 5, zt, zt + 1.2)
    add_box('brick', tx0 + 6.4, tx0 + 7, ty0, ty0 + 5, zt, zt + 1.2)
    add_box('bitumen', tx0 + 0.6, tx0 + 6.4, ty0 + 0.6, ty0 + 4.4, zt, zt + 0.3)
    hx = tx0 + 8.0
    add_box('brick', hx, hx + 5, ty0, ty0 + 5, zt, zt + 3.6)
    add_box('beam', hx - 0.3, hx + 5.3, ty0 - 0.3, ty0 + 5.3, zt + 3.6, zt + 3.9)
    add_box('dark', hx - 0.05, hx + 0.3, ty0 + 1.8, ty0 + 3.2, zt, zt + 2.2)   # doorway (shadowed)
    return strips, faces, (tx0, ty0, zt)


# ---------------------------------------------------------------------------
# vegetation helpers
# ---------------------------------------------------------------------------

def make_blob_cluster(name, n, spread, height, r_rng, mat, seed, flat=0.6, sub=2, disp=0.35, leaves=0, leaf_size=0.12, core=True, lobed=False):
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
        ob = leafify(ob, mat, leaves, leaf_size, seed + 1, only=not core, lobed=lobed)
    return ob


def make_drape(name, width, length, mats, seed):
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
    ob = leafify(ob, leaf, int(width * length * 110), 0.15, seed + 7)
    if flower is not None:
        bm2 = bmesh.new()
        for k in range(int(width * 4)):
            m = Matrix.Translation((rnd.uniform(-width / 2, width / 2), -0.55 + rnd.uniform(-0.15, 0.1), rnd.uniform(-length * 0.7, 0.3)))
            bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=0.08, matrix=m)
        fo = W.bm_to_obj(name + '_f', bm2, flower)
        ob = W.join([ob, fo], name)
    return ob


def leafify(ob, leaf_mat, n, size, seed, elong=0.55, out=0.04, only=False, lobed=False):
    """Cover the leaf-material surfaces of a template with individual leaf cards (reads up close)."""
    rnd = random.Random(seed)
    me = ob.data
    idx = [i for i, m in enumerate(me.materials) if m == leaf_mat]
    polys = [(Vector(p.center), Vector(p.normal), p.area) for p in me.polygons if p.material_index in idx]
    if not polys:
        return ob
    cum = np.cumsum([a for _, _, a in polys])
    bm = bmesh.new()
    for k in range(n):
        c, nrm, _ = polys[int(np.searchsorted(cum, rnd.random() * cum[-1]))]
        if nrm.length < 1e-6:
            continue
        t = nrm.orthogonal().normalized()
        t = Matrix.Rotation(rnd.uniform(0, 6.283), 3, nrm) @ t
        t = (t + nrm * rnd.uniform(-0.5, 0.7) + Vector((0, 0, -0.35))).normalized()
        b = nrm.cross(t).normalized()
        L = size * rnd.uniform(0.7, 1.3); Wd = L * elong
        o = c + nrm * size * rnd.uniform(-0.3, 1.0) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * size * 0.5
        if lobed:   # grape-like palmate leaf: 5 lobes with sinuses
            pts = [o]
            for j, (ang, rr) in enumerate([(-1.25, 0.55), (-0.95, 0.38), (-0.7, 0.85), (-0.35, 0.55), (0.0, 1.0),
                                           (0.35, 0.55), (0.7, 0.85), (0.95, 0.38), (1.25, 0.55)]):
                pts.append(o + (t * math.cos(ang) + b * math.sin(ang)) * L * rr)
        else:
            pts = [o, o + t * L * 0.3 + b * Wd * 0.5, o + t * L * 0.72 + b * Wd * 0.38, o + t * L,
                   o + t * L * 0.72 - b * Wd * 0.38, o + t * L * 0.3 - b * Wd * 0.5]
        bm.faces.new([bm.verts.new(q) for q in pts])
    nm = ob.name
    lo = W.bm_to_obj(nm + '_lv', bm, leaf_mat)
    if only:
        bpy.data.objects.remove(ob, do_unlink=True)
        lo.name = nm
        return lo
    return W.join([ob, lo], nm)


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


def dress_babylonian(root, name, height, mc, kind, hair='#17110D', shawl='#C79A3A', fringe='#C79A3A', veil=None):
    """Neo-Babylonian details on a toolkit figure: shoulder-length hair with curled ends, long square beard,
    a fringed shawl wrapped diagonally over the left shoulder, and a fringed hem."""
    s = height / 1.7
    def M(key, col, rough=0.85):
        k = (key, col)
        if k not in mc:
            mc[k] = W.mat('%s_%s' % (key, col), col, rough=rough, var=0.08, var_scale=25)
        return mc[k]
    parts = []
    bm = bmesh.new()
    _ellipsoid(bm, Vector((0, 0.045, 1.5)) * s, Vector((0.105, 0.085, 0.115)) * s)
    for k in range(7):                                   # curled ends along the nape
        a = math.pi * (0.15 + 0.7 * k / 6)
        _ellipsoid(bm, Vector((0.1 * math.cos(a), 0.05 + 0.05 * math.sin(a), 1.39)) * s, Vector((0.03, 0.03, 0.03)) * s, 8)
    if kind == 'man':
        _ellipsoid(bm, Vector((0, -0.07, 1.45)) * s, Vector((0.066, 0.042, 0.105)) * s)
        for k in range(3):                               # curled rows at the beard tip
            _ellipsoid(bm, Vector((-0.04 + k * 0.04, -0.08, 1.355)) * s, Vector((0.022, 0.022, 0.022)) * s, 8)
    o = W.bm_to_obj(name + '_hairB', bm, M('hairB', hair, 0.6), smooth=True); parts.append(o)
    if veil:
        bm = bmesh.new()
        _ellipsoid(bm, Vector((0, 0.03, 1.56)) * s, Vector((0.122, 0.125, 0.135)) * s)
        _ellipsoid(bm, Vector((0, 0.07, 1.36)) * s, Vector((0.15, 0.085, 0.22)) * s)
        parts.append(W.bm_to_obj(name + '_veil', bm, M('veil', veil), smooth=True))
    if kind in ('man', 'woman'):
        # diagonal shawl: band from the left shoulder to the right hip
        bm = bmesh.new()
        tilt = math.radians(38)
        pts = []
        for k in range(25):
            th = 2 * math.pi * k / 24
            x, y = 0.205 * math.cos(th), 0.15 * math.sin(th)
            pts.append(Vector((x * math.cos(tilt), y, x * math.sin(tilt) + 1.2)) * s)
        W._tube(bm, pts, [0.05 * s] * len(pts), 8)
        parts.append(W.bm_to_obj(name + '_shawl', bm, M('shawl', shawl), smooth=True))
        # fringes: tassels along the shawl's lower edge and around the hem
        bm = bmesh.new()
        for k in range(26):
            th = math.pi * (0.55 + 0.9 * k / 25)
            x, y = 0.215 * math.cos(th), 0.16 * math.sin(th)
            c = Vector((x * math.cos(tilt), y, x * math.sin(tilt) + 1.2 - 0.07)) * s
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((0.012 * s, 0.012 * s, 0.07 * s, 1)))
        for k in range(44):
            th = 2 * math.pi * k / 44
            c = Vector((0.226 * math.cos(th), 0.175 * math.sin(th), 0.1)) * s
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Rotation(th, 4, 'Z') @
                                  Matrix.Diagonal((0.018 * s, 0.012 * s, 0.09 * s, 1)))
        parts.append(W.bm_to_obj(name + '_fringe', bm, M('fringe', fringe, 0.6)))
    for o in parts:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        for c in root.users_collection:
            c.objects.link(o)
        o.parent = root
    return root


def person(name, mc, coll, kind='gardener', seed=0, female=False):
    rnd = random.Random(seed)
    sk = rnd.choice(SKINS)
    if kind == 'courtier':
        cl = rnd.choice(['#8E2F25', '#2E3F6E', '#D8CCAE'])
        r = W.make_person(name, 1.72, skin=sk, garment='robe', cloth=cl, belt_color='#C79A3A', headgear='fillet',
                          headgear_color=rnd.choice(['#E8E1CC', '#C9A23A']), beard=False, hair='#17110D',
                          collar_color='#B8862E', mats_cache=mc, collection=coll, seed=seed)
        sh = {'#8E2F25': '#C79A3A', '#2E3F6E': '#8E2F25', '#D8CCAE': '#2E3F6E'}[cl]
        return dress_babylonian(r, name, 1.72, mc, 'man', shawl=sh, fringe=rnd.choice(['#C79A3A', '#D8CCAE']))
    if kind == 'lady':
        cl = rnd.choice(['#2E3F6E', '#8E2F25', '#C79A3A'])
        r = W.make_person(name, 1.6, skin=sk, garment='robe', cloth=cl, female=True, belt_color='#8E2F25',
                          headgear='fillet', headgear_color='#C9A23A', collar_color='#9E3A2A', mats_cache=mc,
                          collection=coll, seed=seed)
        return dress_babylonian(r, name, 1.6, mc, 'woman', shawl='#8E2F25' if cl != '#8E2F25' else '#2E3F6E',
                                fringe='#C79A3A', veil='#E3DAC2')
    if kind == 'lifter':
        r = W.make_person(name, rnd.uniform(1.62, 1.72), skin=rnd.choice(SKINS[2:]), garment='kilt',
                          cloth=rnd.choice(['#D8CCAE', '#CFC3A2', '#BDAE8A']), beard=rnd.random() < 0.6,
                          hair='#17110D', mats_cache=mc, collection=coll, seed=seed)
        return r
    h = rnd.uniform(1.62, 1.72)
    r = W.make_person(name, h, skin=sk, garment='tunic',
                      cloth=rnd.choice(['#D8CCAE', '#CFC3A2', '#E0D6BC']), belt_color='#7A5A3A',
                      headgear=rnd.choice([None, 'cap', 'fillet']), headgear_color='#BDAE8A', beard=False,
                      hair='#17110D', mats_cache=mc, collection=coll, seed=seed)
    return dress_babylonian(r, name, h, mc, 'worker')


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


MATS = {}


def build(quality):
    W.reset(seed=2)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.12, sun_strength=4.6, aerosol=3.2, air=1.2,
          ground_color='#A88A62', sun_kelvin=3700)
    W.set_fog(dist=2600, color='#D6BE98', strength=1.0, maxf=0.85, start=80)

    # ---------------- materials ----------------
    brick = W.mat('BakedBrick', '#C4A06A', rough=0.85, var=0.1, var_scale=0.12, var_color='#A8844F',
                  courses=dict(h=0.09, w=0.016, depth=0.42, vjoint=0.34, block_var=0.1), bump=0.08, bump_scale=6,
                  dirt=0.18, dirt_color='#7E6A4E')
    coping = W.mat('BrickCoping', '#B89660', rough=0.85, var=0.1, var_scale=0.5)
    vault = W.mat('VaultBrick', '#B8935D', rough=0.9, var=0.12, var_scale=0.3,
                  courses=dict(h=0.09, w=0.016, depth=0.45, vjoint=0.34, block_var=0.12))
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
    pom_leaf = W.mat_leaf('PomegranateLeaf', '#3F5E26', 0.35, var_color='#58772F')
    pom_flower = W.mat('PomFlower', '#D2431E', 0.5, translucent=0.3)
    fig_leaf = W.mat_leaf('FigLeaf', '#4A6A2A', 0.35, var_color='#6B8634')
    tam_leaf = W.mat_leaf('TamariskLeaf', '#7D8B63', 0.35, var_color='#A99396')
    tam_flower = W.mat('TamFlower', '#C9959A', 0.7, translucent=0.3)
    cyp_leaf = W.mat_leaf('CypressLeaf', '#2D4326', 0.3, var_color='#3B5530')
    jun_leaf = W.mat_leaf('JuniperLeaf', '#3E5236', 0.3, var_color='#56644A')
    pine_leaf = W.mat_leaf('PineLeaf', '#2F4A2C', 0.3, var_color='#46603A')
    pop_leaf = W.mat_leaf('PoplarLeaf', '#677A45', 0.4, var_color='#8A9A62')
    wil_leaf = W.mat_leaf('WillowLeaf', '#71913F', 0.45, var_color='#93A85A')
    vine_leaf = W.mat_leaf('VineLeaf', '#4E7A2C', 0.45, var_color='#7A9A3A')
    herb_leaf = W.mat_leaf('Herbs', '#4F6E2E', 0.35, var_color='#738A3C')
    herb2_leaf = W.mat_leaf('HerbsLight', '#7A9440', 0.4, var_color='#98A85A')
    herb3_leaf = W.mat_leaf('HerbsBlue', '#55715A', 0.35, var_color='#6F8A6A')
    shrub_leaf = W.mat_leaf('Shrubs', '#3B5726', 0.35, var_color='#5D7630')
    caper_flower = W.mat('CaperFlower', '#EDE4E8', 0.6, translucent=0.3)
    reed_m = W.mat_leaf('Reeds', '#7C8A45', 0.4, var_color='#A39A5A')
    MATS.update(brick=brick, vault=vault, beam=beam, stair=stair, soil=soil, pave=pave, bitumen=bitumen,
                dark=dark, mud=mud, walls=walls_m, glaze_b=glaze_b, glaze_y=glaze_y, glaze_w=glaze_w,
                coping=coping, terracotta=terracotta, wood=wood)

    # ---------------- terrain & river ----------------
    earth = W.mat('PackedEarth', '#9A7E58', rough=0.95, var=0.18, var_scale=0.02, var_color='#86704E', bump=0.2, bump_scale=0.5)
    W.box('CityGround', (1500 + 94, 1240 + INNER_WALL_Y, 0.2), ((1500 - 94) / 2, (INNER_WALL_Y - 1240) / 2, -0.06), earth)
    W.terrain('Terrain', height_fn, half_extent=16000, n=700, center=(0, 0), mat=ground, core=0.06, power=2.8)
    W.water_plane('Euphrates', 50000, WATER_Z, water)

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
    # ---------------- shaft interior: chain of pots, well ----------------
    sx = (SHAFT[0] + SHAFT[1]) / 2
    # well curb and water
    curb = W.lathe('WellCurb', [(1.25, 0.0), (1.25, 0.7), (1.05, 0.7), (1.05, 0.05)], segs=28, mat=brick)
    curb.location = (sx, sx, 0.05)
    wd = W.lathe('WellWater', [(1.06, 0.0), (0.0, 0.0)], segs=24, mat=water); wd.location = (sx, sx, 0.4)
    pot_t = W.lathe('PotT', [(0.0, -0.2), (0.1, -0.19), (0.17, -0.08), (0.17, 0.06), (0.11, 0.16), (0.1, 0.2), (0.12, 0.22)], segs=12, mat=terracotta)
    W.hide_template(pot_t)
    chain_coll = W.coll('Chain')
    for leg, sgn in ((-0.35, 1), (0.35, -1)):
        root = bpy.data.objects.new('ChainLeg%d' % sgn, None); W.link(root, chain_coll)
        root.location = (sx + leg, sx, 0)
        bmr = bmesh.new()
        for dy in (-0.12, 0.12):
            W._tube(bmr, [(sx + leg, sx + dy, -1.0), (sx + leg, sx + dy, 9.0)], [0.025, 0.025], 5)
        W.bm_to_obj('ChainRope%d' % sgn, bmr, rope, chain_coll)
        for k in range(17):
            z = -0.6 + k * 0.6
            p = W.instance(pot_t, (0, 0, z), (0 if sgn > 0 else math.pi, 0, 0), 1.0, chain_coll)
            p.parent = root
        root.keyframe_insert('location', index=2, frame=1)
        root.location.z = 0.6 * sgn
        root.keyframe_insert('location', index=2, frame=1 + 36)
        for fc in W.fcurves_of(root):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
            fc.modifiers.new('CYCLES')
    # spill of water from the tipping pots into the well
    add_box('water', sx - 0.05, sx + 0.05, sx - 0.5, sx - 0.42, 0.5, 4.2)
    ld = bpy.data.lights.new('ShaftLamp', 'POINT'); ld.energy = 0.0; ld.shadow_soft_size = 0.15
    ld.color = W.blackbody_rgb(2100)
    shaft_lamp = bpy.data.objects.new('ShaftLamp', ld); W.link(shaft_lamp)
    shaft_lamp.location = (-55.6, -55.6, 2.1)
    lampm = W.mat_emission('OilFlame', '#FFB050', 30.0)
    add_box('brick', -55.9, -55.3, -55.9, -55.3, 1.5, 1.9)
    fl = W.lathe('Flame', [(0.0, 0.0), (0.03, 0.03), (0.0, 0.1)], 8, lampm); fl.location = (-55.6, -55.6, 1.92)

    # ---------------- plants: templates ----------------
    T_ = {}
    T_['date'] = [W.make_palm('DateP%d' % k, height=random.uniform(9, 13), kind='date', seed=k, mats=(palm_trunk, palm_leaf), fronds=24) for k in range(3)]
    T_['date_tall'] = [W.make_palm('DatePT%d' % k, height=random.uniform(15, 19), kind='date', seed=50 + k, mats=(palm_trunk, palm_leaf)) for k in range(2)]
    T_['pom'] = [add_flowers(W.make_tree('Pom%d' % k, height=3.8, crown_r=2.0, kind='broadleaf', seed=10 + k, mats=(bark, pom_leaf), trunk_r=0.12, clumps=12),
                             'Pom%d' % k, pom_flower, 40, 2.9, 1.7, 0.9, seed=k, size=0.1) for k in range(3)]
    T_['fig'] = [W.make_tree('Fig%d' % k, height=5.5, crown_r=3.0, kind='broadleaf', seed=20 + k, mats=(bark, fig_leaf), trunk_r=0.2) for k in range(2)]
    T_['tam'] = [add_flowers(W.make_tree('Tam%d' % k, height=5.0, crown_r=2.8, kind='olive', seed=30 + k, mats=(bark, tam_leaf), trunk_r=0.18),
                             'Tam%d' % k, tam_flower, 30, 3.3, 2.2, 1.0, seed=30 + k, size=0.14) for k in range(2)]
    T_['cyp'] = [W.make_tree('Cyp%d' % k, height=random.uniform(9, 13), crown_r=1.5, kind='cypress', seed=40 + k, mats=(bark, cyp_leaf), trunk_r=0.2) for k in range(3)]
    T_['jun'] = [W.make_tree('Jun%d' % k, height=5.0, crown_r=2.2, kind='cypress', seed=45 + k, mats=(bark, jun_leaf), trunk_r=0.2) for k in range(2)]
    T_['pine'] = [W.make_tree('Pine%d' % k, height=10, crown_r=3.8, kind='acacia', seed=60 + k, mats=(bark, pine_leaf), trunk_r=0.28, crown_flat=0.8) for k in range(2)]
    T_['poplar'] = [W.make_tree('EuPoplar%d' % k, height=9, crown_r=3.2, kind='broadleaf', seed=70 + k, mats=(bark, pop_leaf), trunk_r=0.25, crown_flat=0.9) for k in range(2)]
    T_['willow'] = [W.make_tree('Willow%d' % k, height=7, crown_r=4.0, kind='broadleaf', seed=80 + k, mats=(bark, wil_leaf), trunk_r=0.3, crown_flat=0.6) for k in range(2)]
    T_['herb'] = [make_blob_cluster('Herb%d' % k, 16, 1.5, 0.15, (0.25, 0.45), [herb_leaf, herb2_leaf, herb3_leaf][k], 90 + k, disp=0.15,
                                    leaves=1400, leaf_size=0.1, core=False) for k in range(3)]
    T_['shrub'] = [make_blob_cluster('Shrub%d' % k, 8, 0.9, 0.6, (0.45, 0.75), shrub_leaf, 95 + k, flat=0.8, disp=0.2, leaves=900, leaf_size=0.13) for k in range(3)]
    # leaf cards on the broadleaf crowns (pomegranate, fig, poplar, willow) and smooth shading
    for key, lm, n, sz, el in (('pom', pom_leaf, 1800, 0.11, 0.4), ('fig', fig_leaf, 1500, 0.24, 0.8),
                               ('pine', pine_leaf, 1800, 0.22, 0.12), ('cyp', cyp_leaf, 1200, 0.14, 0.3),
                               ('jun', jun_leaf, 900, 0.14, 0.3),
                               ('poplar', pop_leaf, 1500, 0.16, 0.7), ('willow', wil_leaf, 1500, 0.16, 0.25)):
        T_[key] = [leafify(o, lm, n, sz, 900 + j, elong=el) for j, o in enumerate(T_[key])]
    for lst in T_.values():
        for o in lst:
            if o.type == 'MESH':
                o.data.shade_smooth()
    T_['reed'] = [W.make_reeds('Reed%d' % k, n=110, radius=2.6, height=3.0, mat=reed_m, seed=100 + k) for k in range(3)]
    T_['drape'] = [make_drape('Drape%d' % k, random.uniform(2.0, 3.6), random.uniform(2.2, 3.8),
                              (vine_leaf if k % 2 else shrub_leaf, [caper_flower, pom_flower, None][k % 3]), 110 + k) for k in range(6)]
    for lst in T_.values():
        for o in lst:
            W.hide_template(o)
    veg = W.coll('GardenVeg')
    rnd = random.Random(7)

    def plant(t, x, y, z, s=1.0, coll=veg):
        return W.instance(t, (x, y, z), (0, 0, rnd.uniform(0, 6.283)), s * rnd.uniform(0.85, 1.15), coll)

    def blocked(x, y):
        if STAIR_X[0] - 1.5 < x < STAIR_X[1] + 1.5 and y < -20:
            return True
        if x < -51 and y < -51:
            return True
        for (cx, cu, zb) in casc:
            if abs(x - cx) < 4 and abs(y - cu) < 2.5:
                return True
        tx0, ty0, _ = tank
        if tx0 - 1 < x < tx0 + 14 and ty0 - 1 < y < ty0 + 6:
            return True
        return False

    for st in strips:
        x0, x1, y0, y1, z = st['rect']
        area = (x1 - x0) * (y1 - y0)
        z = z + 0.02
        top = st['side'] == 'T'
        # groundcover: herbs, leeks, low shrubs - keeps the soil lush
        for k in range(int(area / 7)):
            x, y = rnd.uniform(x0 + 0.6, x1 - 0.6), rnd.uniform(y0 + 0.6, y1 - 0.6)
            if blocked(x, y) or (top and abs(x - WALK_X) < 2.0):
                continue
            plant(rnd.choice(T_['herb'] + T_['shrub'][:1]), x, y, z, 1.0)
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
        dens = 26.0 if not top else 30.0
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
            if top:
                pool = (T_['cyp'] * 3 + T_['pine'] * 2 + T_['pom'] * 4 + T_['date'] + T_['jun'] * 2 +
                        T_['fig'] * 2 + T_['tam'] * 2 + T_['date_tall'][:1])
            else:
                pool = T_['pom'] * 5 + T_['tam'] * 2 + T_['fig'] * 3 + T_['jun'] * 2 + T_['date'] * 2 + T_['cyp'] * 2
            t = rnd.choice(pool)
            nm = t.name
            if dback < 3.2 and not (nm.startswith('Date') or nm.startswith('Cyp') or nm.startswith('Jun')):
                t = rnd.choice(T_['date'] + T_['cyp'])
            if top and WALK_X - 11 < x < WALK_X - 3.6 and abs(y) < 22:   # palms W of the walk: sun filters under the fronds
                t = rnd.choice(T_['date'] + T_['date_tall'][:1])
            if abs(x + 7.8) < 7.0 and y < -18 and not t.name.startswith('Pom'):   # keep the rack-focus sightline clear
                t = rnd.choice(T_['pom'] + T_['herb'])
            plant(t, x, y, z)
    # drapes over every terrace face
    for (side, i, cs, v, a, b) in faces:
        ztp = ztop(i) + PARA_H + 0.1
        u = a + 1.0 + rnd.uniform(0, 1.5)
        while u < b - 1.5:
            w = rnd.choice(T_['drape'])
            if side == 'S' and STAIR_X[0] - 2 < u < STAIR_X[1] + 2:
                u += 3; continue
            if side == 'W' and i == 0 and u < -51:
                u += 3; continue
            sc = rnd.uniform(0.8, 1.2)
            if side == 'W':
                W.instance(w, (v - 0.05, u, ztp), (0, 0, -math.pi / 2), sc, veg)
            elif side == 'N':
                W.instance(w, (u, v + 0.05, ztp), (0, 0, math.pi), sc, veg)
            else:
                W.instance(w, (u, v - 0.05, ztp), (0, 0, 0), sc, veg)
            u += rnd.uniform(3.5, 7.5)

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
    while y > y0w + 3.0:
        for sgn in (-1, 1):
            r_ = (k * 7 + (sgn > 0) * 3) % 10
            if sgn < 0 and k % 2 == 1:
                t = T_['date'][k % 3]; sc = 0.95
            elif r_ in (0, 5):
                t = T_['cyp'][k % 3]; sc = 0.8
            elif r_ in (2, 7):
                t = T_['fig'][k % 2]; sc = 0.75
            elif r_ == 9:
                t = T_['date'][k % 3]; sc = 0.9
            else:
                t = T_['pom'][(k + sgn) % 3]; sc = 1.05
            xx = WALK_X + sgn * (3.0 if sgn < 0 else 3.4) + rnd.uniform(-0.3, 0.3)
            W.instance(t, (xx, y + rnd.uniform(-0.4, 0.4), zt + 0.04), (0, 0, rnd.uniform(0, 6.3)), sc * rnd.uniform(0.9, 1.1), veg)
            # flowering herbs at the foot of the avenue
            W.instance(rnd.choice(T_['herb']), (WALK_X + sgn * 2.3, y + 1.5, zt + 0.04), (0, 0, rnd.uniform(0, 6.3)), 0.7, veg)
        k += 1
        y -= 3.3

    # ---------------- river wall, quay ledge, shadufs ----------------
    add_box('walls', RIVER_WALL_X, RIVER_WALL_X + 7, -1240, INNER_WALL_Y + 10, -9.0, RIVER_WALL_TOP)
    tw = W.coll('Towers')
    for k in range(int((INNER_WALL_Y + 1240) / 20.0)):
        y = -1240 + 10 + k * 20.0
        add_box('walls', RIVER_WALL_X - 2.2, RIVER_WALL_X + 7, y - 2.2, y + 2.2, -9.0, RIVER_WALL_TOP + 2.4)
    W.merlons('RiverMerlons', INNER_WALL_Y + 1240, 'Y', RIVER_WALL_TOP, (RIVER_WALL_X + 0.4, (INNER_WALL_Y - 1240) / 2 + 5, 0), walls_m,
              h=1.5, w=0.9, gap=0.9, depth=0.7)
    # quay ledge at river level (below the wall), stairs down to it, bitumen-sealed
    add_box('walls', RIVER_WALL_X - 5, RIVER_WALL_X, -420, 120, -9.0, LEDGE_TOP)
    add_box('bitumen', RIVER_WALL_X - 5.05, RIVER_WALL_X - 4.6, -420, 120, WATER_Z - 0.4, WATER_Z + 0.5)
    # cistern on the ledge fed by shadufs, culvert into the wall
    add_box('brick', RIVER_WALL_X - 1.9, RIVER_WALL_X - 0.0, -104, -80, LEDGE_TOP, LEDGE_TOP + 0.9)
    add_box('water', RIVER_WALL_X - 1.6, RIVER_WALL_X - 0.3, -103.7, -80.3, LEDGE_TOP, LEDGE_TOP + 0.78)
    add_box('dark', RIVER_WALL_X - 0.05, RIVER_WALL_X + 0.2, -83.0, -81.4, LEDGE_TOP + 0.9, LEDGE_TOP + 2.1)
    mc = {}
    people = W.coll('People')
    shad = W.coll('Shadufs')
    shadufs = []
    for k, y in enumerate((-100.0, -93.0, -86.0)):
        px, pz = RIVER_WALL_X - 3.4, LEDGE_TOP
        # two uprights and crossbar
        for dy in (-0.7, 0.7):
            add_box('wood', px - 0.12, px + 0.12, y + dy - 0.12, y + dy + 0.12, pz, pz + 3.0)
        add_box('wood', px - 0.1, px + 0.1, y - 0.85, y + 0.85, pz + 2.85, pz + 3.05)
        piv = bpy.data.objects.new('ShadufPiv%d' % k, None); W.link(piv, shad)
        piv.location = (px, y, pz + 2.95)
        bmp = bmesh.new()
        W._tube(bmp, [(1.8, 0, 0), (-3.9, 0, 0)], [0.07, 0.05], 6)   # pole: short end toward wall, long to river
        pole = W.bm_to_obj('ShadufPole%d' % k, bmp, wood, shad); pole.parent = piv
        cw = W.lathe('Counterweight%d' % k, [(0.0, -0.35), (0.3, -0.25), (0.35, 0.0), (0.25, 0.25), (0.0, 0.3)], 10, mud, shad)
        cw.parent = piv; cw.location = (1.8, 0, -0.1)
        bmr = bmesh.new(); W._tube(bmr, [(-3.9, 0, 0), (-3.9, 0, -2.4)], [0.015, 0.015], 4)
        rp = W.bm_to_obj('ShadufRope%d' % k, bmr, rope, shad); rp.parent = piv
        bk = W.lathe('ShadufBucket%d' % k, [(0.0, -0.25), (0.18, -0.2), (0.22, 0.05), (0.2, 0.08)], 10, bitumen, shad)
        bk.parent = piv; bk.location = (-3.9, 0, -2.6)
        piv.rotation_euler = (0, 0, 0)
        sine_rot(piv, 1, math.radians(16), 4.5, phase=k * 2.1)
        shadufs.append(piv)
        # the lifter at the long end, a second man at the cistern
        p = person('ShadufMan%d' % k, mc, people, 'lifter', seed=400 + k)
        p.location = (RIVER_WALL_X - 4.5, y + 0.6, pz); p.rotation_euler = (0, 0, math.radians(-90))
        p2 = person('CisternMan%d' % k, mc, people, 'gardener', seed=410 + k)
        p2.location = (RIVER_WALL_X - 2.4, y - 2.0, pz); p2.rotation_euler = (0, 0, math.radians(90 + k * 30))
    # porters walking on the ledge toward the camera of shot 2
    for k in range(3):
        p = person('Porter%d' % k, mc, people, 'gardener', seed=420 + k)
        W.walk(p, [(RIVER_WALL_X - 3.0 + k * 0.6, -70 - k * 3.0, LEDGE_TOP), (RIVER_WALL_X - 3.0 + k * 0.6, -140 - k * 3.0, LEDGE_TOP)], speed=1.0)
        set_z_track(p, LEDGE_TOP)

    # ---------------- gallery figure and garden people ----------------
    gl = person('WaterLifter', mc, people, 'lifter', seed=430)
    gl.location = (-56.6, -52.6, 0.06); gl.rotation_euler = (0, 0, math.radians(15))
    # top terrace walk: courtier, lady and gardener walking west to the parapet (shot 5)
    walkers = [('Courtier', 'courtier', (WALK_X + 0.45, 10.0), 0.85), ('Lady', 'lady', (WALK_X - 0.5, 11.2), 0.85),
               ('Gardener', 'gardener', (WALK_X - 0.2, 7.2), 0.85)]
    for nm, kind, (x, y), sp in walkers:
        p = person(nm, mc, people, kind, seed=sum(map(ord, nm)))
        W.walk(p, [(x, y, zt + 0.06), (x, y - 30, zt + 0.06)], speed=sp)
        set_z_track(p, zt + 0.06)
    # gardeners at work on the strips (static, baked & instanced)
    gard = [W.bake_person(person('G%d' % k, mc, people, 'gardener', seed=500 + k), 'GardBaked%d' % k) for k in range(3)]
    for g in gard:
        W.hide_template(g)
    for k in range(26):
        st = rnd.choice([s for s in strips if s['side'] != 'T'])
        x0, x1, y0, y1, z = st['rect']
        x, y = rnd.uniform(x0 + 1, x1 - 1), rnd.uniform(y0 + 1, y1 - 1)
        if blocked(x, y):
            continue
        W.instance(rnd.choice(gard), (x, y, z + 0.04), (0, 0, rnd.uniform(0, 6.28)), 1.0, people)
    # elite strollers on the top terrace (static)
    elite = [W.bake_person(person('E%d' % k, mc, people, 'courtier' if k % 2 == 0 else 'lady', seed=600 + k), 'EliteBaked%d' % k) for k in range(2)]
    for g in elite:
        W.hide_template(g)
    for (x, y) in ((30, 1.0), (31, -1.0), (44, 0.6), (-3, 12)):  # on soil beside the beds
        W.instance(rnd.choice(elite), (x, y, zt + 0.08), (0, 0, rnd.uniform(0, 6.28)), 1.0, people)
    # people on the strip between river wall and gardens
    for k in range(10):
        W.instance(rnd.choice(gard), (rnd.uniform(-90, -66), rnd.uniform(-60, 60), 0.05), (0, 0, rnd.uniform(0, 6.28)), 1.0, people)

    # ---------------- Southern Palace ----------------
    px0, px1, py0, py1 = EAST, 250.0, -200.0, 120.0
    pw = 6.0
    PH = 14.0
    add_box('walls', px0, px1, py0, py0 + pw, 0, PH)
    add_box('walls', px0, px1, py1 - pw, py1, 0, PH)
    add_box('walls', px0, px0 + pw, py0, py1, 0, PH)
    add_box('walls', px1 - pw, px1, py0, py1, 0, PH)
    # buttresses (Babylonian recessed façade) on N, S, W
    for x in np.arange(px0 + 6, px1 - 3, 8.0):
        add_box('walls', x - 1.6, x + 1.6, py0 - 1.2, py0, 0, PH + 0.6)
        add_box('walls', x - 1.6, x + 1.6, py1, py1 + 1.2, 0, PH + 0.6)
    for y in np.arange(py0 + 6, py1 - 3, 8.0):
        if -HALF < y < HALF:
            continue
        add_box('walls', px0 - 1.2, px0, y - 1.6, y + 1.6, 0, PH + 0.6)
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
    stages = [(91.5, 91.5, 33.0), (78.0, 78.0, 18.0), (60.0, 60.0, 6.0), (51.0, 51.0, 6.0), (42.0, 42.0, 6.0), (33.0, 33.0, 6.0)]
    z = 0.0
    for (bx, by, h) in stages:
        add_box('zig', zx - bx / 2, zx + bx / 2, zy - by / 2, zy + by / 2, z, z + h)
        # buttress pilasters
        nb = int(bx / 4.5)
        for k in range(nb):
            u = -bx / 2 + 2.25 + k * 4.5
            for s in (-1, 1):
                add_box('zig', zx + u - 0.8, zx + u + 0.8, zy + s * by / 2 - (0.6 if s < 0 else 0), zy + s * by / 2 + (0.6 if s > 0 else 0), z, z + h - 0.3)
                add_box('zig', zx + s * bx / 2 - (0.6 if s < 0 else 0), zx + s * bx / 2 + (0.6 if s > 0 else 0), zy + u - 0.8, zy + u + 0.8, z, z + h - 0.3)
        z += h
    add_box('glaze_b', zx - 12, zx + 12, zy - 10.5, zy + 10.5, z, z + 15.0)
    W.merlons('ZigTopM', 24, 'X', z + 15, (zx, zy - 10.1, 0), glaze_b, h=1.4, w=1.0, gap=0.8, depth=0.7)
    # south triple stair (main perpendicular stair) up to the first stages
    for k in range(66):
        zz = (k + 1) * 0.5
        add_box('zig', zx - 4.5, zx + 4.5, zy - 45.75 - 60 + zz / 0.55, zy - 45.75, zz - 0.5 - 2, zz)
    # temenos wall
    tw0 = 205.0
    for (a, b, c, d) in ((zx - tw0, zx + tw0, zy + tw0 - 4, zy + tw0), (zx - tw0, zx + tw0, zy - tw0, zy - tw0 + 4),
                         (zx - tw0, zx - tw0 + 4, zy - tw0, zy + tw0), (zx + tw0 - 4, zx + tw0, zy - tw0, zy + tw0)):
        add_box('walls', a, b, c, d, 0, 9.0)
    # Esagila (temple of Marduk) south of the temenos
    add_box('mud', zx - 40, zx + 40, zy - 340, zy - 260, 0, 16.0)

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
    # north of the inner wall (outer city) and on the west bank (new city)
    for k in range(1500):
        if k < 900:
            x = hr.uniform(-90, 1500); y = hr.uniform(INNER_WALL_Y + 25, 1250)
        else:
            x = hr.uniform(-1300, -300); y = hr.uniform(-1300, 900)
            if hr.random() < 0.5:
                continue
        w_, d_ = hr.uniform(7, 15), hr.uniform(7, 15)
        add_box('mud', x, x + w_, y, y + d_, -0.2, hr.uniform(3.5, 6.5))

    MATS['zig'] = W.mat('ZigBrick', '#B8925E', rough=0.9, var=0.12, var_scale=0.05, var_color='#9C7A4B',
                        courses=dict(h=0.09, w=0.016, depth=0.3, vjoint=0.34), dirt=0.15, dirt_color='#7A654A')
    flush(MATS)

    # ---------------- palms & fields across the river and around the city ----------------
    land = W.coll('Landscape')
    def fast_scatter(templates, n, x0, x1, y0, y1, mask_fn, seed, scale=(0.85, 1.2)):
        rg = np.random.default_rng(seed)
        X = rg.uniform(x0, x1, n * 4); Y = rg.uniform(y0, y1, n * 4)
        ok = mask_fn(X, Y)
        X, Y = X[ok][:n], Y[ok][:n]
        Z = height_fn(X, Y)
        r2 = random.Random(seed)
        for x, y, z in zip(X, Y, Z):
            W.instance(r2.choice(templates), (float(x), float(y), float(z) - 0.1), (0, 0, r2.uniform(0, 6.283)),
                       r2.uniform(*scale), land)
    palms = T_['date'] * 3 + T_['date_tall']
    # west-bank groves: dense near the river, clumped further out
    fast_scatter(palms, 9000, -3000, -255, -3500, 3500,
                 lambda X, Y: (W.fbm(X, Y, 0.004, 3, seed=21) > 0.05 - 0.4 * np.exp(-np.maximum(0, river_xc(Y) - 80 - X) / 400.0)) &
                              (height_fn(X, Y) > -0.5), 5)
    fast_scatter(palms, 4500, -90, 3000, -3500, 3500,
                 lambda X, Y: ~((Y < INNER_WALL_Y + 20) & (Y > -1260) & (X < 1500)) & (W.fbm(X, Y, 0.004, 3, seed=22) > 0.0), 6)
    # palms & poplars inside the city (courtyard gardens)
    def in_city(r):
        x = r.uniform(-90, 1500); y = r.uniform(-1250, INNER_WALL_Y - 5)
        return x, y
    def avoid_city(x, y):
        return (-75 < x < EAST + 6 and -75 < y < 75) or (px0 - 4 < x < px1 + 4 and py0 - 4 < y < py1 + 4) or \
               (abs(x - zx) < 210 and abs(y - zy) < 210) or (x < -70 and -120 < y < 100)
    W.scatter(T_['date'] + T_['poplar'], 500, in_city, None, seed=8, scale=(0.8, 1.1), collection=land, avoid_fn=avoid_city)
    # riverside strip between river wall and gardens: a few palms & poplars, kept off the sun line
    for (x, y) in ((-88, 72), (-80, 85), (-90, -78), (-74, -88), (-92, 40), (-90, -25)):
        plant(rnd.choice(T_['date_tall'] + T_['date']), x, y, 0.05, coll=land)
    # willows, poplars and reeds along the west bank waterline
    def waterline(r):
        for _ in range(60):
            y = r.uniform(-1800, 1800)
            xc = float(river_xc(np.array([y]))[0])
            x = xc - r.uniform(58, 78)
            z = float(height_fn(np.array([x]), np.array([y]))[0])
            if WATER_Z - 0.6 < z < WATER_Z + 1.5:
                return x, y
        return 90000, 90000
    W.scatter(T_['reed'], 900, waterline, height_fn, seed=9, scale=(0.8, 1.3), collection=land)
    def bankline(r):
        for _ in range(60):
            y = r.uniform(-1800, 1800)
            xc = float(river_xc(np.array([y]))[0])
            x = xc - r.uniform(75, 100)
            z = float(height_fn(np.array([x]), np.array([y]))[0])
            if z > WATER_Z + 0.8:
                return x, y
        return 90000, 90000
    W.scatter(T_['willow'] * 2 + T_['poplar'] + T_['tam'], 260, bankline, height_fn, seed=10, scale=(0.9, 1.3), collection=land)
    # reeds at the foot of the quay ledge (south of the site)
    for k in range(10):
        y = -440 - k * 14 + rnd.uniform(-4, 4)
        plant(rnd.choice(T_['reed']), RIVER_WALL_X - 9.5, y, WATER_Z - 0.4, coll=land)
    # irrigation canals on the west bank (water strips flush with the fields)
    cm = W.mat_water('Canal', color='#56664E', rough=0.04, wave_scale=1.0, wave_strength=0.1)
    for k in range(7):
        x = -420 - k * 380
        W.box('CanalNS%d' % k, (4.0, 7000, 0.2), (x, 0, float(height_fn(np.array([x]), np.array([0.0]))[0]) + 0.02), cm)
    for k in range(6):
        y = -2400 + k * 900
        W.box('CanalEW%d' % k, (3600, 3.0, 0.2), (-2100, y, 0.04), cm)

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
        # boatman (and sometimes a cargo of jars)
        b = person('Boatman%d' % k, mc, boats, 'lifter', seed=700 + k)
        b.parent = q; b.location = (0.3, 0, -0.33 * s)
        if k % 2 == 0:
            for j in range(4):
                jar = W.instance(pot_t, (-0.4 + (j % 2) * 0.5, -0.4 + (j // 2) * 0.6, -0.2 * s), (0, 0, 0), 1.6, boats)
                jar.parent = q
        oar = bmesh.new(); W._tube(oar, [(0.6, 0.3, 1.2), (-1.4, 0.4, -0.6)], [0.03, 0.03], 5)
        oo = W.bm_to_obj('QuffaOar%d' % k, oar, wood, boats); oo.parent = q
        quffas.append(q)
    # reed boats (bundled Phragmites, upswept ends)
    for k, (x, y, r, L) in enumerate([(-132, -96, 1.55, 9.0), (-205, -40, 1.6, 12.0), (-160, -250, 1.5, 10.0), (-200, 140, 1.7, 8.0),
                                      (-215, -340, 1.6, 14.0)]):
        b = W.make_boat('ReedBoat%d' % k, 'skiff', L, mats=dict(wood=reedbundle), sail=False, collection=boats)
        b.rotation_euler = (0, 0, r - math.pi)
        drift(b, (x, y, WATER_Z + 0.05), (x + 0.5, y - L * 1.1, WATER_Z + 0.05), fr)
        for j in range(2):
            pm = person('ReedBoatMan%d_%d' % (k, j), mc, boats, 'lifter', seed=750 + k * 3 + j)
            pm.parent = b; pm.location = (-L * 0.25 + j * L * 0.35, 0, 0.1)
            pm.rotation_euler = (0, 0, math.pi / 2)
        pole = bmesh.new(); W._tube(pole, [(L * 0.1, 0.2, 2.6), (L * 0.25, 0.8, -2.0)], [0.035, 0.03], 5)
        po = W.bm_to_obj('Pole%d' % k, pole, wood, boats); po.parent = b
    # a cargo boat (merchant) moored at the quay further south
    mb = W.make_boat('Merchant', 'merchant', 16, mats=dict(wood=wood, rope=rope), sail=True, cargo='#BFA47A', collection=boats,
                     sail_color='#D9CDB2')
    mb.location = (RIVER_WALL_X - 13, -300, WATER_Z + 0.1); mb.rotation_euler = (0, 0, math.pi / 2)

    # ---------------- birds ----------------
    for k in range(9):   # egrets low over the river, flying north
        root, wings = W.make_bird('Egret%d' % k, span=1.0, color='#ECE8E0')
        x0 = -150 - (k % 3) * 4 + random.uniform(-2, 2); y0 = -230 - k * 3.5
        W.fly_line(root, wings, (x0, y0, WATER_Z + 9 + (k % 4) * 0.8), (x0 - 10, y0 + 340, WATER_Z + 14), 24 * 14, flap_hz=2.2)
    for k in range(14):  # doves circling over the gardens
        root, wings = W.make_bird('Dove%d' % k, span=0.55, color='#8E8A86')
        W.fly_circle(root, wings, (random.uniform(-30, 20), random.uniform(-30, 30)), random.uniform(15, 45),
                     random.uniform(30, 50), period_s=random.uniform(9, 16), phase=random.uniform(0, 6.3), flap_hz=4.0)
    for k in range(3):   # white storks gliding high
        root, wings = W.make_bird('Stork%d' % k, span=2.0, color='#E8E4DC')
        W.fly_circle(root, wings, (random.uniform(-250, -120), random.uniform(-150, 100)), random.uniform(60, 110),
                     random.uniform(60, 90), period_s=random.uniform(25, 35), phase=random.uniform(0, 6.3), glide=True, flap_hz=0.6)

    # ---------------- shots (60 s) ----------------
    def light(elev, sun_s, kelvin, sky_s, expo=0.0, lamp=0.0):
        def f():
            W.set_sun(elev, SUN_AZ + (12 - elev) * 0.25, strength=sun_s, kelvin=kelvin)
            W.S['sky_bg'].inputs['Strength'].default_value = sky_s
            bpy.context.scene.view_settings.exposure = expo
            shaft_lamp.data.energy = lamp
        return f
    golden = light(SUN_ELEV, 4.6, 3700, 0.12)
    garden = light(SUN_ELEV, 4.6, 3700, 0.12, expo=0.7)
    gallery = light(SUN_ELEV, 4.6, 3700, 0.12, expo=1.4, lamp=60.0)
    dusk = light(5.0, 3.2, 2900, 0.09, expo=0.2)
    zt = ztop(NT - 1)
    # rack-focus line: from the S edge of the top terrace toward Etemenanki
    c6 = Vector((-7.6, -23.6, zt + 1.75))
    zig_aim = Vector((zx, zy, 55.0))
    d6 = (zig_aim - c6).normalized()
    near6 = c6 + d6 * 2.6
    spray = make_blob_cluster('VineSpray', 14, 0.55, 0.9, (0.18, 0.3), vine_leaf, 333, disp=0.05, leaves=520,
                              leaf_size=0.12, core=False, lobed=True)
    spray.location = (near6.x - 0.85, near6.y, near6.z - 0.75)
    bms = bmesh.new(); W._tube(bms, [(near6.x - 0.85, near6.y, zt), (near6.x - 0.83, near6.y, zt + 2.2)], [0.05, 0.04], 6)
    W.bm_to_obj('VinePost', bms, wood)
    shots = [
        W.Shot('plain', 0, 9, [(0, (380, -1520, 170), (-80, -660, 15), 24),
                               (9, (340, -1380, 160), (-90, -560, 15), 24)], setup=golden),
        W.Shot('quay', 9, 9, [(0, (RIVER_WALL_X - 3.6, -141, LEDGE_TOP + 1.5), (RIVER_WALL_X - 16, -40, LEDGE_TOP + 1.0), 35),
                              (9, (RIVER_WALL_X - 3.7, -119, LEDGE_TOP + 1.55), (RIVER_WALL_X - 17, -10, LEDGE_TOP + 1.4), 35)],
               setup=golden, shake=0.01),
        W.Shot('reveal', 18, 12, [(0, (-142, -118, WATER_Z + 1.8), (-100, -40, 4.0), 28),
                                  (5, (-150, -128, 14.0), (-70, -25, 9.0), 28),
                                  (12, (-156, -128, 38.0), (-8, 2, 11.0), 28)], setup=golden),
        W.Shot('gallery', 30, 9, [(0, (-57.2, -22, 1.65), (-56.9, -60, 2.4), 21),
                                  (9, (-57.0, -44, 1.6), (-56.9, -60, 3.2), 21)], setup=gallery, shake=0.006),
        W.Shot('terrace', 39, 9, [(0, (WALK_X + 0.35, 17.6, zt + 1.3), (WALK_X - 0.2, -40, zt + 3.0), 35),
                                  (9, (WALK_X + 0.3, 10.0, zt + 1.3), (WALK_X + 0.1, -48, zt + 3.2), 35)],
               setup=garden, shake=0.008),
        W.Shot('rack', 48, 7, [(0, tuple(c6), tuple(near6), 85), (1.5, tuple(c6), tuple(near6), 85),
                               (4.5, tuple(c6 + Vector((0.3, 0, 0))), tuple(zig_aim), 85),
                               (7, tuple(c6 + Vector((0.4, 0, 0))), tuple(zig_aim), 85)], fstop=2.0, setup=golden),
        W.Shot('dusk', 55, 5, [(0, (-175, 115, 32), (0, -12, 12), 35),
                               (5, (-235, 170, 62), (0, -30, 10), 35)], setup=dusk),
    ]
    return shots
