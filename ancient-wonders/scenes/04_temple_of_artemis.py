"""04 - The Temple of Artemis at Ephesus (Late Classical / Hellenistic "Temple E"), c. 300-250 BCE.

Built from research/04_temple_of_artemis.md. Origin = temple centre at ground level (z=0 is the
marsh surface, ~2 m a.s.l.), +Y north, +X east. Main facade faces WEST (-X).
Moment: early September, ~17:45 local solar time: sun azimuth 262 deg, elevation 12 deg,
warm light on the west facade. Shot 7 switches to dusk (elevation 2 deg).

Plan (dipteral Ionic, 127 columns):
  outer ring 8 (W) x 9 (E) x 21 per flank, second ring behind it, inner flank rows aligned with the
  2nd front column, pronaos 4 x 4, opisthodomos 3 x 3.
  36 columnae caelatae = the 36 westernmost columns (two front rows + the first flank/pronaos bays);
  the 8 columns of the outermost west row stand on sculpted square pedestals.
"""
import math, random
import numpy as np
import bpy, bmesh
import wonders as W
from wonders import Vector, Matrix

SUN_ELEV, SUN_AZ = 12.0, 262.0
RENDER = dict(exposure=0.0)

# ---------------- key dimensions ----------------
STEP_N, STEP_H = 13, 0.2
Z0 = STEP_N * STEP_H                    # 2.6..2.7 m: top of crepidoma / stylobate
BASE_X, BASE_Y = 127.4, 73.4            # lowest step
TOP_X, TOP_Y = 118.0, 58.0              # top step (stylobate surface incl. margin)
COL_H = 17.65                           # base + shaft + capital
R_LOW, R_UP = 0.915, 0.775
BASE_H, CAP_H = 1.35, 1.0
SHAFT_H = COL_H - BASE_H - CAP_H        # 15.3
DRUM_H = 1.82
PED_H = 1.8
ARCH_Z = Z0 + COL_H                     # underside of architrave
ARCH_H = 1.75
DENT_H = 0.55
GEIS_H = 0.65
SIMA_H = 0.9
PITCH = math.radians(14.0)
WL = -0.55                              # water level of pools / lagoon (marsh ~ +0.0..0.5)

# column axes
XS = [-56.3 + i * 5.63 for i in range(21)]          # flank bays 5.63 m
Y_OUT = 26.0
FRONT_Y = [-26.0, -19.5, -12.6, -4.8, 4.8, 12.6, 19.5, 26.0]   # graded W front (9.6, 7.8, 6.9, 6.5)
REAR_Y = [-26.0 + 6.5 * i for i in range(9)]                    # 9 equal bays on the E rear
Y_IN = 19.5
WALL_IN, WALL_OUT = 12.0, 13.5           # sekos side walls (inner / outer face)
SEKOS_X0, SEKOS_X1 = -25.0, 30.0         # door wall / back wall
ANTA_W, ANTA_E = -46.6, 47.2

ALTAR_X = -106.0                         # ~30 m west of the lowest step


def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    r = np.sqrt(X ** 2 + Y ** 2)
    z = 0.25 + 0.18 * W.fbm(X, Y, 0.02, 3, seed=1) + 0.35 * W.fbm(X, Y, 0.004, 3, seed=2)
    # marsh pools around the sanctuary (not on the temenos)
    pools = np.clip(W.fbm(X, Y, 0.006, 4, seed=3) * 2.6 - 0.2, 0, 1)
    z -= 1.4 * pools * W.smoothstep(170, 260, r)
    # slope down toward the lagoon in the west; coast 1.6-2.4 km west
    coast = -1650 + 260 * W.fbm(Y, Y * 0.5, 0.0012, 3, seed=4)
    z -= 1.0 * W.smoothstep(-300, coast, X)
    z -= 4.0 * W.smoothstep(coast + 60, coast - 250, X)
    # the Cayster: a meandering channel north of the sanctuary, out to the lagoon
    yc = 820 + 260 * np.sin(X / 610.0) + 120 * np.sin(X / 233.0 + 1.0)
    z -= 1.9 * W.smoothstep(34, 12, np.abs(Y - yc)) * W.smoothstep(2600, 1800, X)
    # hero pool (shot 2) and no random pools around it
    hx, hy = -262.0, -52.0
    hd = ((X - hx) / 45.0) ** 2 + ((Y - hy) / 35.0) ** 2
    z += 1.4 * pools * W.smoothstep(170, 260, r) * np.exp(-hd)
    z -= 1.5 * np.exp(-(((X - (hx + 6.5)) / 6.0) ** 2 + ((Y - (hy + 2.0)) / 4.5) ** 2) ** 1.5)
    # dry temenos platform
    tem = np.exp(-((X / 230.0) ** 2 + (Y / 150.0) ** 2) ** 2)
    z = z * (1 - tem) + 0.05 * tem
    # Ayasoluk hill ~0.5 km NE (100 m)
    d = np.sqrt(((X - 380) / 260.0) ** 2 + ((Y - 420) / 220.0) ** 2)
    z += 100 * np.exp(-d ** 2 * 1.4) * (1 + 0.15 * W.fbm(X, Y, 0.01, 3, seed=5))
    # Mount Pion (Panayir Dag, 155 m) ~1.3 km SW
    d = np.sqrt(((X + 950) / 520.0) ** 2 + ((Y + 1250) / 380.0) ** 2)
    z += 150 * np.exp(-d ** 2 * 1.6) * (1 + 0.2 * W.fbm(X, Y, 0.008, 3, seed=6))
    # Mount Koressos (Bulbul Dag, 358 m): E-W ridge further south
    t = np.clip((X + 3200) / 4200.0, 0, 1)
    yr = -2900 - 300 * t
    d = np.abs(Y - yr) / 650.0
    z += 360 * np.exp(-d ** 2 * 1.3) * np.sin(np.pi * np.clip((X + 3600) / 5000.0, 0, 1)) ** 0.6 * (1 + 0.2 * W.fbm(X, Y, 0.005, 4, seed=7))
    # distant ranges N (Gallesion) and E (Cayster valley sides)
    z += W.smoothstep(4500, 9000, Y) * (520 + 250 * W.fbm(X, Y, 0.0007, 4, seed=8))
    z += W.smoothstep(-5000, -9000, Y) * (400 + 200 * W.fbm(X, Y, 0.0008, 4, seed=9))
    z += W.smoothstep(6000, 12000, X) * W.smoothstep(-3000, -1000, Y) * (300 + 150 * W.fbm(X, Y, 0.0009, 3, seed=10))
    return z


def hz(x, y):
    return float(height_fn(np.array([x]), np.array([y]))[0])


# ----------------------------------------------------------------------------
# small mesh helpers
# ----------------------------------------------------------------------------

def bm_box(bm, c, s, mi=0):
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((s[0], s[1], s[2], 1)))
    for v in r['verts']:
        for f in v.link_faces:
            f.material_index = mi
    return r


def bm_lathe(bm, profile, segs=48, mi=0, cap=True):
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((math.cos(2 * math.pi * k / segs) * r, math.sin(2 * math.pi * k / segs) * r, z)) for k in range(segs)])
    for j in range(len(rings) - 1):
        for k in range(segs):
            f = bm.faces.new((rings[j][k], rings[j][(k + 1) % segs], rings[j + 1][(k + 1) % segs], rings[j + 1][k]))
            f.material_index = mi; f.smooth = True
    if cap:
        if profile[-1][0] > 0:
            f = bm.faces.new(rings[-1]); f.material_index = mi
        if profile[0][0] > 0:
            f = bm.faces.new(list(reversed(rings[0]))); f.material_index = mi
    return rings


def bm_xform(bm, verts, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=verts)


def new_obj(name, bm, mats, smooth_all=False):
    ob = W.bm_to_obj(name, bm, mats)
    if smooth_all:
        ob.data.shade_smooth()
    return ob


def quad_mesh(name, verts, faces, mat):
    return W.obj_from_mesh(name, verts, faces, mat)


# ----------------------------------------------------------------------------
# Ionic order components
# ----------------------------------------------------------------------------

def capital_bm(D=0.97, R0=0.42, cx=0.9, cz=0.3, eye_r=0.125):
    """Ionic capital in local coords: z=0 top of shaft, volutes span X, faces at +-Y.
    materials: 0 marble, 1 gold, 2 red ground (egg-and-dart recesses)."""
    bm = bmesh.new()
    # astragal (bead) at the shaft top
    bm_lathe(bm, [(R_UP - 0.01, 0.0), (R_UP + 0.04, 0.02), (R_UP + 0.055, 0.05), (R_UP + 0.04, 0.08), (0.80, 0.09)], 64)
    # echinus with egg-and-dart
    NS, NE, NZ = 360, 24, 14
    rings = []
    for j in range(NZ + 1):
        t = j / NZ
        z = 0.09 + 0.36 * t
        r0 = 0.80 + 0.22 * (1 - (1 - t) ** 2)
        ring = []
        for k in range(NS):
            th = 2 * math.pi * k / NS
            u = (k / NS * NE) % 1.0
            ez = math.sin(math.pi * min(1, max(0, (t - 0.12) / 0.8)))
            if 0.06 < u < 0.76:
                m = 0.06 * math.sqrt(max(0.0, 1 - ((u - 0.41) / 0.35) ** 2)) * ez ** 0.5
            elif 0.84 < u < 0.9:
                m = 0.025 * ez * (1 - 0.6 * t)       # dart
            else:
                m = -0.03 * ez
            rr = r0 + m
            ring.append((bm.verts.new((math.cos(th) * rr, math.sin(th) * rr, z)), m))
        rings.append(ring)
    for j in range(NZ):
        for k in range(NS):
            a, b = rings[j][k], rings[j][(k + 1) % NS]
            c, d = rings[j + 1][(k + 1) % NS], rings[j + 1][k]
            f = bm.faces.new((a[0], b[0], c[0], d[0]))
            f.smooth = True
            if max(a[1], b[1], c[1], d[1]) < -0.012 and 0 < j < NZ - 1:
                f.material_index = 2
    top = bm.verts.new((0, 0, 0.45))
    for k in range(NS):
        bm.faces.new((rings[-1][k][0], rings[-1][(k + 1) % NS][0], top))
    # bolsters (pulvini): revolved about the Y axis, waisted by a balteus
    for sx in (-1, 1):
        prof = []
        n = 22
        for i in range(n + 1):
            y = -D + 0.06 + (2 * D - 0.12) * i / n
            a = abs(y) / (D - 0.06)
            r = R0 * (0.78 + 0.22 * a ** 2.2)
            if abs(y) < 0.14:
                r = R0 * 0.86 - 0.02 * math.cos(abs(y) / 0.14 * math.pi * 3)
            prof.append((r, y))
        rs = bm_lathe(bm, prof, 40, 0, cap=True)
        vs = [v for ring in rs for v in ring]
        bm_xform(bm, vs, Matrix.Translation((sx * cx, 0, cz)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    # canalis block between the volutes, and filler above the outer volute halves
    bm_box(bm, (0, 0, 0.655), (2 * cx, 2 * (D - 0.04), 0.29))
    bm_box(bm, (0, 0, 0.765), (2 * (cx + R0 * 0.75), 2 * (D - 0.05), 0.07))
    # abacus (two steps, the upper with an ovolo edge suggestion)
    bm_box(bm, (0, 0, 0.84), (1.92, 1.92, 0.08), 2)
    bm_box(bm, (0, 0, 0.94), (2.06, 2.06, 0.12))
    # volute faces: concave spiral channel, raised fillet, gilded eye
    k = math.log(R0 / eye_r) / (6 * math.pi)
    th0 = -math.pi / 3
    th_end = th0 + 6 * math.pi
    def rad(th):
        return R0 * math.exp(-k * (th - th0))
    NT, NSx = 270, 5
    for sy in (-1, 1):
        for mx in (-1, 1):
            ccx = mx * cx
            def P(r, th, yo):
                return Vector((ccx + mx * r * math.sin(th), sy * (D + yo), cz + r * math.cos(th)))
            # recessed backing disc
            ring = [bm.verts.new(P(R0 * 0.999, 2 * math.pi * i / 48, -0.07)) for i in range(48)]
            f = bm.faces.new(ring)
            if f.normal.y * sy < 0:
                f.normal_flip()
            # channel strip
            grid = []
            for i in range(NT + 1):
                th = th0 + (th_end - th0) * i / NT
                ro = rad(th)
                ri = rad(th + 2 * math.pi) if th + 2 * math.pi <= th_end else eye_r
                ri = max(ri, eye_r)
                grid.append([bm.verts.new(P(ro + (ri - ro) * s / NSx, th, -0.055 * math.sin(math.pi * s / NSx) - 0.005)) for s in range(NSx + 1)])
            for i in range(NT):
                for s in range(NSx):
                    f = bm.faces.new((grid[i][s], grid[i + 1][s], grid[i + 1][s + 1], grid[i][s + 1]))
                    f.smooth = True
                    if f.normal.y * sy < 0:
                        f.normal_flip()
            # raised fillet following the spiral, continuing as the lower edge of the canalis
            pts = []
            for i in range(0, NT + 1, 2):
                th = th0 + (th_end - th0) * i / NT
                pts.append(P(rad(th), th, 0.0))
            W._tube(bm, pts, [0.03 * (0.5 + 0.5 * rad(th0 + (th_end - th0) * i / NT) / R0) for i in range(0, NT + 1, 2)], 6)
            # gilded eye
            r = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=eye_r,
                                          matrix=Matrix.Translation(P(0, 0, -0.04)) @ Matrix.Diagonal((1, 0.3, 1, 1)))
            for v in r['verts']:
                for f in v.link_faces:
                    f.material_index = 1; f.smooth = True
        # canalis lower fillet (sagging line between the two spiral starts)
        x_s = cx - R0 * math.sin(-th0)
        pts = []
        for i in range(17):
            x = -x_s + 2 * x_s * i / 16
            pts.append(Vector((x, sy * (D + 0.0), cz + R0 * math.cos(th0) - 0.035 * math.cos(math.pi * x / (2 * x_s)))))
        W._tube(bm, pts, [0.03] * len(pts), 6)
        # upper canalis rim
        W._tube(bm, [Vector((-cx - 0.1, sy * (D - 0.01), 0.79)), Vector((cx + 0.1, sy * (D - 0.01), 0.79))], [0.025, 0.025], 6)
    return bm


def base_bm(with_plinth=True, z0=0.0):
    """Asiatic (Ephesian) base: square plinth, spira of two scotiae + double astragals, fluted torus."""
    bm = bmesh.new()
    zb = z0
    if with_plinth:
        bm_box(bm, (0, 0, z0 + 0.175), (2.4, 2.4, 0.35))
        zb = z0 + 0.35
    prof = [(1.12, zb), (1.12, zb + 0.04), (1.03, zb + 0.06), (0.97, zb + 0.10), (0.99, zb + 0.15), (1.06, zb + 0.18),
            (1.09, zb + 0.20), (1.06, zb + 0.22), (1.09, zb + 0.24), (1.06, zb + 0.26),
            (0.98, zb + 0.30), (0.95, zb + 0.34), (0.98, zb + 0.39), (1.05, zb + 0.42),
            (1.08, zb + 0.44), (1.05, zb + 0.46), (1.08, zb + 0.48), (1.04, zb + 0.51), (1.02, zb + 0.55)]
    # big horizontally fluted torus
    n = 24
    for i in range(1, n + 1):
        t = i / n
        z = zb + 0.55 + 0.42 * t
        r = 0.96 + 0.21 * math.sin(math.pi * (0.15 + 0.8 * t)) - 0.018 * abs(math.sin(t * math.pi * 7))
        prof.append((r, z))
    prof += [(0.95, zb + 0.97), (0.95, zb + 1.0), (R_LOW + 0.01, zb + 1.0)]
    bm_lathe(bm, prof, 72)
    return bm


def shaft_obj(name, h, r0, r1, mat):
    ob = W.column_mesh(name, h, r0, r1, flutes=24, flute_depth=0.09, segs_per_flute=10, rings=10,
                       entasis=0.004, mat=mat)
    try:
        ob.data.set_sharp_from_angle(angle=math.radians(35))
    except Exception:
        pass
    return ob


# ----------------------------------------------------------------------------
# relief figures (columnae caelatae)
# ----------------------------------------------------------------------------

RELIEF_SKIN = '#D9A97A'


def relief_figure(name, mc, seed, place_mat, height=1.6):
    rnd = random.Random(seed)
    female = rnd.random() < 0.5
    gar = rnd.choice(['chiton', 'himation'])
    p = W.make_person(name, height=height, skin=RELIEF_SKIN, garment=gar, cloth='#E6DFD2',
                      cloth2=rnd.choice(['#B07A68', '#8E9AAE', '#E3DACB', '#E3DACB', '#C2A27C']), hair='#6A4A2E',
                      female=female, beard=(not female and rnd.random() < 0.6), mats_cache=mc, seed=seed)
    # gestures: rotate an arm forward a little for variety
    limbs = p['limbs']
    a = bpy.data.objects[limbs[2 + rnd.randint(0, 1)]]
    a.rotation_euler = (0, math.radians(rnd.choice((-1, 1)) * rnd.uniform(15, 40)), 0)
    p.matrix_world = place_mat
    bpy.context.view_layer.update()
    return W.bake_person(p, name + '_b')


def _loft(bm, rings, mi, cap_top=True, cap_bot=True):
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for j in range(len(vr) - 1):
        for k in range(n):
            f = bm.faces.new((vr[j][k], vr[j][(k + 1) % n], vr[j + 1][(k + 1) % n], vr[j + 1][k]))
            f.material_index = mi; f.smooth = True
    if cap_bot:
        f = bm.faces.new(list(reversed(vr[0]))); f.material_index = mi
    if cap_top:
        f = bm.faces.new(vr[-1]); f.material_index = mi
    return vr


def relief_fig(bm, M, h, rnd, depth=0.6):
    """Draped standing figure for the sculpted drums, built in local coords (front = -Y),
    flattened in depth and transformed by M. Materials: 2 drapery, 3 skin, 4 mantle A, 5 mantle B."""
    before = set(bm.verts)
    s = h / 1.7
    sway = rnd.uniform(-0.05, 0.05)
    female = rnd.random() < 0.5
    ph = rnd.uniform(0, 6.3)
    segs = 28
    # chiton: loft from hem to shoulders with deep vertical folds on the front
    prof = [(0.02, 0.2), (0.1, 0.205), (0.3, 0.18), (0.5, 0.165), (0.62, 0.17 if female else 0.16), (0.7, 0.15),
            (0.78, 0.165), (0.83, 0.2), (0.86, 0.14), (0.875, 0.06)]
    rings = []
    for t, w in prof:
        z = t * 1.7 * s
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            front = max(0.0, -math.sin(th))
            fold = 1 + (0.13 * (1 - t) + 0.03) * math.sin(11 * th + ph + t * 2) * front
            x = math.cos(th) * w * s * fold + sway * math.sin(math.pi * t) * s
            y = math.sin(th) * w * s * 0.62 * fold * depth
            ring.append(Vector((x, y, z)))
        rings.append(ring)
    _loft(bm, rings, 2)
    # mantle (himation) draped diagonally over one shoulder down to the knees
    if rnd.random() < 0.65:
        mi = 4 if rnd.random() < 0.5 else 5
        rings = []
        tilt = rnd.choice((-1, 1)) * 0.12
        for t, w in [(0.3, 0.205), (0.42, 0.195), (0.55, 0.19), (0.68, 0.18), (0.8, 0.215), (0.84, 0.18)]:
            ring = []
            for k in range(segs):
                th = 2 * math.pi * k / segs
                front = max(0.0, -math.sin(th))
                z = (t + tilt * math.cos(th) * (1 if t < 0.8 else 0.3)) * 1.7 * s
                fold = 1 + 0.07 * math.sin(7 * th - 4 * t + ph) * front
                x = math.cos(th) * w * s * fold * 1.06 + sway * math.sin(math.pi * t) * s
                y = math.sin(th) * w * s * 0.66 * fold * depth
                ring.append(Vector((x, y, z)))
            rings.append(ring)
        _loft(bm, rings, mi)
    # neck + head + hair
    hz_ = 1.6 * s
    r = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.105 * s,
                                  matrix=Matrix.Translation((sway * 0.2, -0.01, hz_)) @ Matrix.Diagonal((0.9, 1.0 * depth + 0.25, 1.15, 1)))
    for v in r['verts']:
        for f in v.link_faces:
            f.material_index = 3; f.smooth = True
    r = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.112 * s,
                                  matrix=Matrix.Translation((sway * 0.2, 0.02, hz_ + 0.04 * s)) @ Matrix.Diagonal((0.95, 0.9 * depth + 0.2, 1.0 if not female else 1.1, 1)))
    for v in r['verts']:
        for f in v.link_faces:
            f.material_index = 2; f.smooth = True
    W._tube(bm, [Vector((0, 0, 1.45 * s)), Vector((0, -0.01, 1.53 * s))], [0.05 * s, 0.045 * s], 8)
    # arms: one hanging, one bent across the body or raised
    for side in (-1, 1):
        sh = Vector((side * 0.19 * s, 0, 1.42 * s))
        el = Vector((side * 0.23 * s, -0.03, 1.12 * s))
        pose = rnd.random()
        if pose < 0.4:
            hand = Vector((side * 0.06 * s, -0.12 * depth, 1.05 * s))
        elif pose < 0.6 and side > 0:
            el = Vector((side * 0.32 * s, -0.04, 1.4 * s)); hand = Vector((side * 0.34 * s, -0.06, 1.7 * s))
        else:
            hand = Vector((side * 0.22 * s, -0.04, 0.86 * s))
        a0 = len(bm.verts)
        W._tube(bm, [sh, el, hand], [0.065 * s, 0.052 * s, 0.042 * s], 7)
    for f in bm.faces:
        if f.material_index == 0 and all(v not in before for v in f.verts):
            pass
    new = [v for v in bm.verts if v not in before]
    for v in new:
        for f in v.link_faces:
            if f.material_index == 0:
                f.material_index = 3
                f.smooth = True
    bmesh.ops.transform(bm, matrix=M @ Matrix.Diagonal((1, 1, 1, 1)), verts=new)


def drum_obj(name, mats, mc, seed):
    """Sculpted lowest drum: a ring of life-size draped figures standing proud (~0.15-0.2 m) of the drum."""
    bm = bmesh.new()
    bm_lathe(bm, [(0.95, 0.0), (0.95, 0.07), (0.9, 0.11), (0.84, 0.13), (0.84, DRUM_H - 0.13), (0.9, DRUM_H - 0.11),
                  (0.93, DRUM_H - 0.07), (0.93, DRUM_H - 0.02), (R_LOW - 0.02, DRUM_H)], 72, 1)
    # mouldings stay marble: re-assign the top/bottom bands
    for f in bm.faces:
        zc = f.calc_center_median().z
        if zc < 0.12 or zc > DRUM_H - 0.12:
            f.material_index = 0
    rnd = random.Random(seed)
    n = 7
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-0.12, 0.12)) / n
        h = rnd.uniform(1.5, 1.62)
        loc = Vector((math.cos(a) * 0.86, math.sin(a) * 0.86, 0.13))
        M = Matrix.Translation(loc) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
        relief_fig(bm, M, h, rnd, depth=0.75)
    return new_obj(name, bm, list(mats))


def pedestal_obj(name, mats, mc, seed):
    """Square sculpted pedestal (BM 1200-series): three draped figures in relief on each face."""
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.12), (2.5, 2.5, 0.24))
    bm_box(bm, (0, 0, 0.27), (2.4, 2.4, 0.06))
    bm_box(bm, (0, 0, PED_H / 2), (2.26, 2.26, PED_H - 0.4), 1)
    bm_box(bm, (0, 0, PED_H - 0.17), (2.4, 2.4, 0.06))
    bm_box(bm, (0, 0, PED_H - 0.07), (2.5, 2.5, 0.14))
    rnd = random.Random(seed)
    for side in range(4):
        a = side * math.pi / 2
        out = Vector((math.cos(a), math.sin(a), 0))
        tang = Vector((-math.sin(a), math.cos(a), 0))
        for j in range(3):
            loc = out * 1.1 + tang * (-0.7 + 0.7 * j) + Vector((0, 0, 0.3))
            M = Matrix.Translation(loc) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
            relief_fig(bm, M, rnd.uniform(1.18, 1.26), rnd, depth=0.7)
    return new_obj(name, bm, list(mats))


# ----------------------------------------------------------------------------
# figures, animals
# ----------------------------------------------------------------------------

SKINS = ['#C99A78', '#B98563', '#D2A583', '#A87652', '#BF8E6A']
CLOTHS = ['#EDE6D6', '#D9A43A', '#A4373A', '#3E5A8C', '#B5823C', '#EDE6D6', '#E4DCCB']


def add_veil(root, color, mc, height=1.62):
    s = height / 1.7
    key = ('veil', color)
    if key not in mc:
        mc[key] = W.mat('veil_' + color, color, 0.9, translucent=0.1, var=0.08, var_scale=20)
    m = mc[key]
    bm = bmesh.new()
    rings = []
    prof = [(0.0, 1.735), (0.07, 1.725), (0.106, 1.67), (0.112, 1.6), (0.122, 1.52), (0.17, 1.44), (0.2, 1.32), (0.2, 1.12)]
    segs = 18
    for r, z in prof:
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            # open in front of the face (front = -Y)
            ring.append(bm.verts.new((math.cos(th) * r * s, (math.sin(th) * r * 1.05 + 0.02) * s, z * s)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for k in range(segs):
            th = 2 * math.pi * (k + 0.5) / segs
            if j >= 1 and math.sin(th) < -0.42:      # face opening
                continue
            if j >= 4 and math.sin(th) < -0.05:     # open in front of the chest
                continue
            bm.faces.new((rings[j][k], rings[j][(k + 1) % segs], rings[j + 1][(k + 1) % segs], rings[j + 1][k]))
    o = W.bm_to_obj(root.name + '_veil', bm, m, smooth=True)
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.01
    o.parent = root
    return o


def worshipper(name, mc, seed, coll=None, role='lay'):
    rnd = random.Random(seed)
    female = rnd.random() < 0.5
    h = rnd.uniform(1.55, 1.66) if female else rnd.uniform(1.64, 1.78)
    kw = dict(height=h, skin=rnd.choice(SKINS), mats_cache=mc, collection=coll, seed=seed, female=female,
              hair=rnd.choice(['#2A1E16', '#3A2A1C', '#1E1712', '#5A4030']))
    if role == 'priest':      # the Megabyzos
        p = W.make_person(name, height=1.74, skin='#C99A78', garment='robe', cloth='#6B1F3A', cloth2='#6B1F3A',
                          headgear='polos', headgear_color='#E8D9B0', mats_cache=mc, collection=coll, seed=seed)
        bm = bmesh.new(); W._tube(bm, [(0.26, -0.12, 0.0), (0.26, -0.14, 2.05)], [0.022, 0.018], 6)
        st = W.bm_to_obj(name + '_staff', bm, mc['gold']); st.parent = p
        return p
    if role == 'melissa':
        p = W.make_person(name, height=rnd.uniform(1.52, 1.62), skin=rnd.choice(SKINS[:3]), garment='chiton', cloth='#F3EEE2',
                          headgear='fillet', headgear_color='#D4AF37', female=True, mats_cache=mc, collection=coll, seed=seed,
                          belt_color='#D9A43A')
        return p
    if female:
        c1 = rnd.choice(CLOTHS); c2 = rnd.choice([c for c in CLOTHS if c != c1])
        p = W.make_person(name, garment='chiton', cloth=c1, cloth2=c2, **kw)
        if rnd.random() < 0.8:
            add_veil(p, c2, mc, h)
    else:
        c1 = rnd.choice(['#EDE6D6', '#E4DCCB', '#D9A43A', '#EDE6D6'])
        c2 = rnd.choice(['#A4373A', '#3E5A8C', '#B5823C', '#EDE6D6', '#6E6A5C'])
        p = W.make_person(name, garment=rnd.choice(['himation', 'chiton']), cloth=c1, cloth2=c2,
                          beard=rnd.random() < 0.65, **kw)
    return p


def walk_turning(root, path, speed=1.0, fps=24):
    """W.walk plus heading keys at every corner (W.walk only orients along the first segment)."""
    W.walk(root, path, speed=speed, fps=fps)
    pts = [Vector(p) for p in path]
    f = 1.0
    prev = None
    for i in range(len(pts) - 1):
        dv = pts[i + 1] - pts[i]
        L = dv.length
        h = math.atan2(-dv.x, dv.y) + math.pi
        if prev is not None:
            while h - prev > math.pi: h -= 2 * math.pi
            while h - prev < -math.pi: h += 2 * math.pi
        f1 = f + L / speed * fps
        tr = min(12, (f1 - f) / 3)
        root.rotation_euler = (0, 0, h)
        root.keyframe_insert('rotation_euler', index=2, frame=f + (tr if i else 0))
        root.keyframe_insert('rotation_euler', index=2, frame=f1 - tr)
        prev = h; f = f1
    return root


def deer(name, mats, stag=False, coll=None):
    """Fallow deer: skin-modifier body + separately pivoted neck/head (for the head-lift)."""
    m_coat, m_dark = mats
    J = [(-0.45, 0, 0.86), (0.0, 0, 0.9), (0.38, 0, 0.92),               # 0 rump 1 belly 2 chest
         (0.36, -0.1, 0.8), (0.38, -0.1, 0.45), (0.36, -0.1, 0.03),      # 3-5 front L
         (0.36, 0.1, 0.8), (0.34, 0.1, 0.45), (0.36, 0.1, 0.03),         # 6-8 front R
         (-0.45, -0.1, 0.8), (-0.55, -0.1, 0.45), (-0.47, -0.1, 0.03),   # 9-11 hind L
         (-0.45, 0.1, 0.8), (-0.52, 0.1, 0.45), (-0.47, 0.1, 0.03),      # 12-14 hind R
         (-0.6, 0, 0.9)]                                                  # 15 tail
    B = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (0, 12), (12, 13), (13, 14), (0, 15)]
    R = [(0.17, 0.2), (0.17, 0.2), (0.15, 0.2), (0.06, 0.06), (0.03, 0.03), (0.022, 0.022), (0.06, 0.06), (0.03, 0.03),
         (0.022, 0.022), (0.08, 0.08), (0.035, 0.035), (0.022, 0.022), (0.08, 0.08), (0.035, 0.035), (0.022, 0.022), (0.04, 0.03)]
    body = W.skeleton_statue(name + '_body', J, B, R, m_coat, subdiv=1)
    root = bpy.data.objects.new(name, None); W.link(root, coll)
    body.parent = root
    piv = bpy.data.objects.new(name + '_neckP', None); W.link(piv, coll)
    piv.parent = root; piv.location = (0.42, 0, 0.98)
    hj = [(0, 0, 0), (0.14, 0, 0.22), (0.21, 0, 0.3), (0.4, 0, 0.24)]
    hr = [(0.1, 0.09), (0.065, 0.06), (0.07, 0.06), (0.03, 0.035)]
    head = W.skeleton_statue(name + '_head', hj, [(0, 1), (1, 2), (2, 3)], hr, m_coat, subdiv=1)
    head.parent = piv
    bm = bmesh.new()
    for s in (-1, 1):
        W._tube(bm, [(0.18, s * 0.04, 0.35), (0.14, s * 0.13, 0.43)], [0.025, 0.01], 5)     # ears
        if stag:
            W._tube(bm, [(0.2, s * 0.03, 0.35), (0.16, s * 0.1, 0.58), (0.1, s * 0.2, 0.73), (0.02, s * 0.22, 0.8)], [0.018, 0.014, 0.03, 0.01], 5)
    ex = W.bm_to_obj(name + '_ears', bm, m_dark, smooth=True); ex.parent = piv
    root['neck'] = piv.name
    return root


def bull(name, mats, coll=None):
    m_hide, m_horn, m_garland = mats
    J = [(-0.75, 0, 1.15), (0.0, 0, 1.18), (0.62, 0, 1.3), (0.62, 0, 1.05),
         (0.55, -0.16, 0.9), (0.55, -0.16, 0.45), (0.55, -0.16, 0.03),
         (0.55, 0.16, 0.9), (0.55, 0.16, 0.45), (0.55, 0.16, 0.03),
         (-0.7, -0.16, 0.9), (-0.78, -0.16, 0.45), (-0.72, -0.16, 0.03),
         (-0.7, 0.16, 0.9), (-0.78, 0.16, 0.45), (-0.72, 0.16, 0.03),
         (0.95, 0, 1.3), (1.2, 0, 1.12), (-0.95, 0, 1.1), (-1.0, 0, 0.6)]
    B = [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (5, 6), (2, 7), (7, 8), (8, 9), (0, 10), (10, 11), (11, 12),
         (0, 13), (13, 14), (14, 15), (2, 16), (16, 17), (0, 18), (18, 19)]
    R = [(0.32, 0.36), (0.33, 0.38), (0.3, 0.4), (0.18, 0.2), (0.1, 0.1), (0.06, 0.06), (0.05, 0.05), (0.1, 0.1),
         (0.06, 0.06), (0.05, 0.05), (0.12, 0.12), (0.06, 0.06), (0.05, 0.05), (0.12, 0.12), (0.06, 0.06), (0.05, 0.05),
         (0.16, 0.16), (0.12, 0.12), (0.05, 0.05), (0.03, 0.03)]
    b = W.skeleton_statue(name + '_b', J, B, R, m_hide, subdiv=1)
    bm = bmesh.new()
    for s in (-1, 1):
        W._tube(bm, [(1.0, s * 0.12, 1.42), (1.0, s * 0.32, 1.52), (1.08, s * 0.38, 1.66)], [0.05, 0.035, 0.015], 6)
    hn = W.bm_to_obj(name + '_horns', bm, m_horn, smooth=True)
    bm = bmesh.new()
    pts = [(0.85 + 0.12 * math.cos(a), 0.3 * math.sin(a), 1.12 + 0.1 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 14)]
    W._tube(bm, pts, [0.07] * len(pts), 6)
    gl = W.bm_to_obj(name + '_garland', bm, m_garland, smooth=True)
    return W.join([b, hn, gl], name)


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------

def build(quality):
    W.reset(seed=4)
    S = {}
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.13, sun_strength=5.0, aerosol=1.8, air=1.0,
          ground_color='#8A8458', sun_kelvin=3700)
    W.set_fog(dist=6500, color='#F2D7A6', strength=0.9, maxf=0.72, start=300)

    # ---------------- materials ----------------
    marble = W.mat('Marble', '#E9E4DA', rough=0.35, spec=0.5, var=0.06, var_scale=0.9, var_color='#B8B4AC',
                   bump=0.03, bump_scale=6)
    shaft_m = W.mat('ShaftMarble', '#EAE5DB', rough=0.33, spec=0.5, var=0.05, var_scale=0.7, var_color='#BDB8AF',
                    courses=dict(h=1.92, w=0.012, depth=0.12), bump=0.02, bump_scale=8)
    wall_m = W.mat('WallMarble', '#E6E0D4', rough=0.42, var=0.06, var_scale=0.6, var_color='#C2BCB0',
                   courses=dict(h=0.62, w=0.012, depth=0.14, vjoint=1.55, block_var=0.04))
    step_m = W.mat('Steps', '#DDD6C8', rough=0.5, var=0.07, var_scale=0.5, var_color='#C7BFAF',
                   courses=dict(h=0.2, w=0.008, depth=0.18, vjoint=1.6, block_var=0.05), dirt=0.25, dirt_color='#B8AD98')
    floor_m = W.mat('Pavement', '#E2DCCF', rough=0.4, var=0.08, var_scale=0.4, var_color='#CFC8BA',
                    courses=dict(h=1e6, w=0, depth=0))
    blue = W.mat('EgyptianBlue', '#2F4F8A', rough=0.6, var=0.08, var_scale=4)
    red = W.mat('Cinnabar', '#8A2622', rough=0.6, var=0.08, var_scale=4)
    relief_ground = W.mat('ReliefGround', '#9FA8B2', rough=0.5, var=0.08, var_scale=3, var_color='#B8B2A6')
    gold = W.mat('Gold', '#D4AF37', rough=0.25, metal=1.0, spec=0.5)
    tiles = W.mat('RoofTiles', '#DDD6C8', rough=0.45, var=0.08, var_scale=0.15, var_color='#C9C0AE',
                  courses=dict(h=0.15, w=0.012, depth=0.3))
    cedar = W.mat('Cedar', '#7A4A2A', rough=0.5, var=0.18, var_scale=3, var_color='#5A341C', bump=0.1, bump_scale=30)
    bronze = W.mat('Bronze', '#6E5530', rough=0.35, metal=1.0)
    dark = W.mat('Opening', '#0E0B09', rough=0.95, spec=0.1)
    statue_wood = W.mat('StatueWood', '#2B1D14', rough=0.4, spec=0.5, var=0.15, var_scale=20)
    statue_gold = W.mat('StatueGold', '#C9A23A', rough=0.25, metal=1.0)
    ground = W.mat_ground('Marsh', ['#62703A', '#4E5E2E', '#86844C'], scale=0.008, detail_scale=0.15, rough=0.92,
                          bump=0.3, bump_scale=1.5, slope_rock='#8C8068', low=(WL + 0.3, WL + 1.0, '#4E5C2E', '#66683A'))
    temenos = W.mat('TemenosEarth', '#B4A27C', rough=0.9, var=0.15, var_scale=0.08, var_color='#9C8E68', bump=0.2, bump_scale=2)
    water = W.mat_water('Lagoon', color='#3E5E60', rough=0.05, wave_scale=0.25, wave_strength=0.18, anim_speed=0.01)
    reed_m = W.mat_leaf('Reed', '#8A8C4E', 0.35, var_color='#B6A66A')
    bark = W.mat('Bark', '#6A5A48', 0.9, bump=0.3, bump_scale=10)
    plane_leaf = W.mat_leaf('PlaneLeaf', '#566B30', 0.3, var_color='#6E7E38')
    poplar_leaf = W.mat_leaf('PoplarLeaf', '#6A7A3A', 0.35, var_color='#8C8C48')
    cypress_leaf = W.mat_leaf('CypressLeaf', '#34402A', 0.2, var_color='#46523A')
    olive_leaf = W.mat_leaf('OliveLeaf', '#7A8462', 0.3, var_color='#959C7A')
    tamarisk_leaf = W.mat_leaf('TamariskLeaf', '#7C866A', 0.3, var_color='#A59A8A')
    house_m = W.mat('House', '#CDBB9A', rough=0.85, var=0.12, var_scale=0.3, dirt=0.2)
    rooftile_m = W.mat('Terracotta', '#A0583A', rough=0.7, var=0.15, var_scale=0.5)
    mc = {'gold': gold}

    # ---------------- terrain & water ----------------
    W.terrain('Terrain', height_fn, half_extent=24000, n=780, center=(0, 0), mat=ground, core=0.06, power=2.8)
    W.water_plane('Water', 60000, WL, water, loc=(0, 0))
    # temenos ground (dry, trodden) & sacred way
    W.box('TemenosGround', (200, 100, 0.2), (-40, 0, 0.0),
          W.mat_ground('Temenos', ['#A39670', '#8A875A', '#B3A47C'], scale=0.04, detail_scale=0.6, rough=0.9, bump=0.2, bump_scale=3))

    # ---------------- crepidoma (13 steps) ----------------
    bm = bmesh.new()
    for i in range(STEP_N):
        t = i / (STEP_N - 1)
        sx = BASE_X - (BASE_X - TOP_X) * t
        sy = BASE_Y - (BASE_Y - TOP_Y) * t
        bm_box(bm, (0, 0, STEP_H * (i + 0.5) - 0.0), (sx, sy, STEP_H))
    new_obj('Crepidoma', bm, [step_m])
    W.box('Stylobate', (TOP_X - 0.02, TOP_Y - 0.02, 0.02), (0, 0, Z0 + 0.0), floor_m)
    # foundation course hiding below ground
    W.box('Euthynteria', (BASE_X + 0.6, BASE_Y + 0.6, 0.6), (0, 0, -0.25), step_m)

    # ---------------- column templates ----------------
    cap_ob = new_obj('CapitalT', capital_bm(), [marble, gold, red, blue])
    base_ob = new_obj('BaseT', base_bm(True), [marble])
    base_np = new_obj('BaseNP', base_bm(False), [marble])
    sh_full = shaft_obj('ShaftFull', SHAFT_H, R_LOW, R_UP, shaft_m)
    sh_drum = shaft_obj('ShaftDrum', SHAFT_H - DRUM_H, 0.9, R_UP, shaft_m)
    sh_ped = shaft_obj('ShaftPed', SHAFT_H - DRUM_H - (PED_H - 0.35), 0.895, R_UP, shaft_m)

    def assemble(name, parts):
        objs = []
        for ob, z in parts:
            c = ob.copy(); c.data = ob.data; W.link(c); c.location = (0, 0, z)
            objs.append(c)
        bpy.context.view_layer.update()
        return W.join(objs, name)

    rel_mats = (marble, relief_ground,
                W.mat('ReliefDrapery', '#E8E1D4', rough=0.4, var=0.05, var_scale=2, var_color='#D2CABA'),
                W.mat('ReliefSkin', '#D9B08A', rough=0.45, var=0.05, var_scale=3),
                W.mat('ReliefMantleA', '#C4A08C', rough=0.5, var=0.06, var_scale=3),
                W.mat('ReliefMantleB', '#AEB6BE', rough=0.5, var=0.06, var_scale=3))
    drums = [drum_obj('Drum%d' % i, rel_mats, mc, 100 + i) for i in range(2)]
    peds = [pedestal_obj('Pedestal%d' % i, rel_mats, mc, 200 + i) for i in range(2)]
    col_A = assemble('ColA', [(base_ob, 0), (sh_full, BASE_H), (cap_ob, BASE_H + SHAFT_H)])
    col_B = [assemble('ColB%d' % i, [(base_ob, 0), (drums[i], BASE_H), (sh_drum, BASE_H + DRUM_H), (cap_ob, BASE_H + SHAFT_H)]) for i in range(2)]
    pz = PED_H - 0.35       # pedestal replaces the plinth; spira+torus sit on it
    col_C = [assemble('ColC%d' % i, [(peds[i], 0), (base_np, PED_H), (drums[1 - i], PED_H + 1.0),
                                     (sh_ped, PED_H + 1.0 + DRUM_H), (cap_ob, BASE_H + SHAFT_H)]) for i in range(2)]
    for o in [cap_ob, base_ob, base_np, sh_full, sh_drum, sh_ped] + drums + peds:
        W.hide_template(o)
    for o in [col_A] + col_B + col_C:
        W.hide_template(o)
    S['colA'] = col_A

    # ---------------- column positions (127) ----------------
    pos = {}   # (x,y) -> orient ('F' faces W/E, 'S' faces N/S)
    def add(x, y, o):
        k = (round(x, 2), round(y, 2))
        if k not in pos:
            pos[k] = o
    for i, x in enumerate(XS):
        for y in (-Y_OUT, Y_OUT):
            add(x, y, 'F' if i in (0, 20) else 'S')
    for y in FRONT_Y:
        add(XS[0], y, 'F'); add(XS[1], y, 'F')
    for y in REAR_Y:
        add(XS[20], y, 'F'); add(XS[19], y, 'F')
    for i in range(2, 19):
        for y in (-Y_IN, Y_IN):
            add(XS[i], y, 'S')
    for i in range(2, 6):                      # pronaos 4 x 4
        for y in (-9.4, -3.2, 3.2, 9.4):
            add(XS[i], y, 'F')
    for i in (16, 17, 18):                     # opisthodomos 3 x 3
        for y in (-6.5, 0.0, 6.5):
            add(XS[i], y, 'F')
    keys = sorted(pos.keys(), key=lambda k: (k[0], abs(k[1])))
    print('COLUMNS', len(keys))
    caelatae = set(keys[:36])
    cols = W.coll('Columns')
    rnd = random.Random(7)
    for k in keys:
        x, y = k
        o = pos[k]
        rot = (math.pi / 2 if o == 'F' else 0.0) + rnd.choice([0, math.pi])
        if abs(x - XS[0]) < 0.01:
            src = col_C[rnd.randint(0, 1)]
        elif k in caelatae:
            src = col_B[rnd.randint(0, 1)]
        else:
            src = col_A
        W.instance(src, (x, y, Z0), (0, 0, rot), 1.0, cols)

    # ---------------- entablature ----------------
    ent = []
    def frame(x0, x1, y0, y1, z, h, w, mat, outer_only=False):
        """Rectangular ring of beams centred on the column axes."""
        bm = bmesh.new()
        bm_box(bm, ((x0 + x1) / 2, y0, z + h / 2), (x1 - x0 + w, w, h))
        bm_box(bm, ((x0 + x1) / 2, y1, z + h / 2), (x1 - x0 + w, w, h))
        bm_box(bm, (x0, (y0 + y1) / 2, z + h / 2), (w, y1 - y0 - w, h))
        bm_box(bm, (x1, (y0 + y1) / 2, z + h / 2), (w, y1 - y0 - w, h))
        return new_obj('Frame', bm, [mat])
    xa, xb = XS[0], XS[20]
    # architrave of three fasciae (each projecting a little more)
    fz = ARCH_Z
    for j, (h, w) in enumerate([(0.5, 1.58), (0.55, 1.66), (0.55, 1.74)]):
        ent.append(frame(xa, xb, -Y_OUT, Y_OUT, fz, h, w, marble)); fz += h
    # crowning moulding: painted egg-and-dart band (red/blue)
    ent.append(frame(xa, xb, -Y_OUT, Y_OUT, fz, 0.07, 1.86, blue)); fz += 0.07
    ent.append(frame(xa, xb, -Y_OUT, Y_OUT, fz, 0.08, 1.92, red)); fz += 0.08
    # inner architraves (inner ring, front/back second rows, pronaos & opisthodomos beams)
    for j, (h, w) in enumerate([(0.55, 1.5), (0.6, 1.58), (0.75, 1.66)]):
        zz = ARCH_Z + [0, 0.55, 1.15][j]
        ent.append(frame(XS[1], XS[19], -Y_IN, Y_IN, zz, h, w, marble))
        bm = bmesh.new()
        bm_box(bm, (XS[1], 0, zz + h / 2), (w, 2 * Y_OUT, h))
        bm_box(bm, (XS[19], 0, zz + h / 2), (w, 2 * Y_OUT, h))
        for i in range(2, 6):
            bm_box(bm, (XS[i], 0, zz + h / 2), (w, 2 * WALL_IN, h))
        for i in (16, 17, 18):
            bm_box(bm, (XS[i], 0, zz + h / 2), (w, 2 * WALL_IN, h))
        for y in (-9.4, -3.2, 3.2, 9.4):
            bm_box(bm, ((XS[1] + ANTA_W) / 2, y, zz + h / 2), (ANTA_W - XS[1] + 1, w * 0.8, h))
        ent.append(new_obj('InnerArch', bm, [marble]))
    TOP_ARCH = ARCH_Z + ARCH_H + 0.15
    # dentils on the outer face of all four sides
    bm = bmesh.new()
    ox, oy = xb + 0.96, Y_OUT + 0.96
    bm_box(bm, (0, oy - 0.25, TOP_ARCH + DENT_H / 2), (2 * ox, 0.5, DENT_H))
    bm_box(bm, (0, -oy + 0.25, TOP_ARCH + DENT_H / 2), (2 * ox, 0.5, DENT_H))
    bm_box(bm, (ox - 0.25, 0, TOP_ARCH + DENT_H / 2), (0.5, 2 * oy, DENT_H))
    bm_box(bm, (-ox + 0.25, 0, TOP_ARCH + DENT_H / 2), (0.5, 2 * oy, DENT_H))
    new_obj('DentilBand', bm, [marble])
    bm = bmesh.new()
    pitch = 0.52
    for side in (-1, 1):
        n = int(2 * ox / pitch)
        for i in range(n):
            x = -ox + (i + 0.5) * 2 * ox / n
            bm_box(bm, (x, side * (oy + 0.2), TOP_ARCH + DENT_H / 2 - 0.03), (0.3, 0.4, DENT_H - 0.06))
        n = int(2 * oy / pitch)
        for i in range(n):
            y = -oy + (i + 0.5) * 2 * oy / n
            bm_box(bm, (side * (ox + 0.2), y, TOP_ARCH + DENT_H / 2 - 0.03), (0.4, 0.3, DENT_H - 0.06))
    new_obj('Dentils', bm, [marble])
    # geison (corona) and sima with lion-head spouts on the flanks
    GZ = TOP_ARCH + DENT_H
    gx, gy = ox + 1.1, oy + 1.1
    bm = bmesh.new()
    bm_box(bm, (0, 0, GZ + 0.12), (2 * (ox + 0.5), 2 * (oy + 0.5), 0.24))
    bm_box(bm, (0, 0, GZ + 0.24 + 0.27), (2 * gx, 2 * gy, 0.54))
    new_obj('Geison', bm, [marble])
    bm = bmesh.new()
    bm_box(bm, (0, 0, GZ + 0.78 + 0.03), (2 * gx + 0.1, 2 * gy + 0.1, 0.06), 0)
    new_obj('GeisonFillet', bm, [blue])
    SZ = GZ + 0.84
    bm = bmesh.new()
    for side in (-1, 1):
        bm_box(bm, (0, side * (gy - 0.12), SZ + SIMA_H / 2), (2 * gx, 0.24, SIMA_H))
    bm_box(bm, (0, 0, SZ + 0.08), (2 * gx, 2 * gy, 0.16))
    new_obj('Sima', bm, [marble])
    bm = bmesh.new()
    for side in (-1, 1):
        bm_box(bm, (0, side * (gy + 0.005), SZ + 0.2), (2 * gx, 0.03, 0.08), 1)
        bm_box(bm, (0, side * (gy + 0.005), SZ + SIMA_H - 0.15), (2 * gx, 0.03, 0.1), 2)
    new_obj('SimaPaint', bm, [marble, red, blue])
    # lion head spout template
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.19, matrix=Matrix.Diagonal((1, 1.15, 1, 1)))
    bmesh.ops.create_cone(bm, segments=10, radius1=0.09, radius2=0.07, depth=0.25,
                          matrix=Matrix.Translation((0, 0.2, -0.04)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    r = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=0.27,
                                  matrix=Matrix.Translation((0, -0.07, 0.02)) @ Matrix.Diagonal((1, 0.45, 1, 1)))
    for v in r['verts']:
        for f in v.link_faces:
            f.material_index = 1
    lion = new_obj('LionT', bm, [marble, gold], smooth_all=True)
    W.hide_template(lion)
    lc = W.coll('Lions')
    n = int(2 * gx / 1.5)
    for i in range(n):
        x = -gx + (i + 0.5) * 2 * gx / n
        for side in (-1, 1):
            W.instance(lion, (x, side * (gy + 0.05), SZ + SIMA_H * 0.45), (0, 0, 0 if side > 0 else math.pi), 1.0, lc)
    EAVE = SZ + SIMA_H * 0.55
    S['eave'] = EAVE

    # ---------------- pediments, roof ----------------
    tanp = math.tan(PITCH)
    ridge_z = EAVE + gy * tanp
    for side in (-1, 1):            # -1 west front, +1 east rear
        xf = side * (ox - 0.15)
        # tympanum (recessed, blue ground)
        hw = oy - 0.4
        apex = GZ + 0.78 + hw * tanp
        v = [(xf, -hw, GZ + 0.78), (xf, hw, GZ + 0.78), (xf, 0, apex),
             (xf - side * 6, -hw, GZ + 0.78), (xf - side * 6, hw, GZ + 0.78), (xf - side * 6, 0, apex)]
        f = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        quad_mesh('Tympanum', v, f, blue)
        # three openings (central door + two smaller): dark recesses with bronze frames
        for (yc, ww, hh) in [(0.0, 3.4, 4.0), (-8.6, 2.0, 2.3), (8.6, 2.0, 2.3)]:
            z0 = GZ + 0.95
            W.box('PedOpening', (0.1, ww, hh), (xf + side * 0.04, yc, z0 + hh / 2), dark)
            bm = bmesh.new()
            bm_box(bm, (xf + side * 0.06, yc, z0 + hh + 0.09), (0.12, ww + 0.36, 0.18))
            bm_box(bm, (xf + side * 0.06, yc - ww / 2 - 0.09, z0 + hh / 2), (0.12, 0.18, hh))
            bm_box(bm, (xf + side * 0.06, yc + ww / 2 + 0.09, z0 + hh / 2), (0.12, 0.18, hh))
            new_obj('PedFrame', bm, [marble])
        # raking geison + sima following the 14 deg slope
        xo = side * (gx + 0.05); xi = side * (ox - 0.6)
        for s in (-1, 1):
            for (b0, b1, mt) in [(0.0, 0.72, marble), (0.72, 1.35, marble)]:
                p0 = (s * gy, EAVE - 0.55); p1 = (0.0, ridge_z - 0.55)
                vv = []
                for xx in (xo, xi):
                    vv += [(xx, p0[0], p0[1] + b0), (xx, p1[0], p1[1] + b0), (xx, p1[0], p1[1] + b1), (xx, p0[0], p0[1] + b1)]
                ff = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
                quad_mesh('Raking', vv, ff, mt)
            # painted stripe on the raking sima
            vv = []
            for xx in (xo + side * 0.01, xo + side * 0.02):
                vv += [(xx, s * gy, EAVE + 0.35), (xx, 0, ridge_z + 0.35), (xx, 0, ridge_z + 0.45), (xx, s * gy, EAVE + 0.45)]
            quad_mesh('RakingPaint', vv, [(0, 1, 2, 3), (4, 7, 6, 5)], red)
        # acroteria: gilded palmettes at apex and corners
        for (yy, zz, sc) in [(0.0, ridge_z + 0.8, 1.6), (-gy + 0.3, EAVE + 0.8, 1.0), (gy - 0.3, EAVE + 0.8, 1.0)]:
            bm = bmesh.new()
            for i in range(9):
                a = math.radians(-64 + i * 16)
                L = 1.3 if i % 2 == 0 else 1.0
                bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0,
                                          matrix=Matrix.Translation((0, math.sin(a) * L * 0.5, math.cos(a) * L * 0.5)) @
                                          Matrix.Rotation(-a, 4, 'X') @ Matrix.Diagonal((0.05, 0.12, L * 0.5, 1)))
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.22, matrix=Matrix.Diagonal((0.4, 1, 0.7, 1)))
            a_ob = new_obj('Acroterion', bm, [gold], smooth_all=True)
            a_ob.location = (side * (gx - 0.3), yy, zz - 0.4); a_ob.scale = (sc, sc, sc)
    # roof: corrugated marble tiles (pan + cover tiles); hypaethral opening over the sekos
    def roof_piece(name, x0, x1, ya, yb, s):
        """slope s=+1 (north) or -1 (south); ya<yb are |y| bounds."""
        tw = 0.78
        prof = [(0.0, 0.0), (0.55, 0.0), (0.6, 0.06), (0.68, 0.13), (0.76, 0.06), (0.8, 0.0)]
        n = max(1, int((x1 - x0) / tw))
        nrm = Vector((0, s * math.sin(PITCH), math.cos(PITCH)))
        verts, faces = [], []
        cols_ = []
        for i in range(n):
            for (u, hgt) in prof[:-1]:
                cols_.append((x0 + (i + u / 0.8) * (x1 - x0) / n, hgt))
        cols_.append((x1, 0.0))
        for (x, hgt) in cols_:
            for yy in (ya, yb):
                p = Vector((x, s * yy, EAVE + (gy - yy) * tanp)) + nrm * (hgt + 0.02)
                verts.append(p)
        for c in range(len(cols_) - 1):
            a = 2 * c
            faces.append((a, a + 2, a + 3, a + 1) if s > 0 else (a, a + 1, a + 3, a + 2))
        return quad_mesh(name, verts, faces, tiles)
    for s in (-1, 1):
        roof_piece('RoofW', -gx, SEKOS_X0, 0.0, gy, s)
        roof_piece('RoofE', SEKOS_X1, gx, 0.0, gy, s)
        roof_piece('RoofMid', SEKOS_X0, SEKOS_X1, WALL_IN, gy, s)
    # ridge tiles
    W.box('RidgeW', (SEKOS_X0 + gx, 0.5, 0.25), ((SEKOS_X0 - gx) / 2, 0, ridge_z + 0.12), tiles)
    W.box('RidgeE', (gx - SEKOS_X1, 0.5, 0.25), ((SEKOS_X1 + gx) / 2, 0, ridge_z + 0.12), tiles)
    # roof underside (so no gap is visible from the peristyle edges)
    for s in (-1, 1):
        v = [(-gx, s * gy, EAVE - 0.3), (gx, s * gy, EAVE - 0.3), (gx, s * (WALL_OUT), EAVE - 0.3 + (gy - WALL_OUT) * tanp),
             (-gx, s * WALL_OUT, EAVE - 0.3 + (gy - WALL_OUT) * tanp)]
        quad_mesh('RoofUnder', v, [(0, 1, 2, 3)], cedar)

    # ---------------- ceiling over the peristyle (cedar beams + coffers) ----------------
    CZ = ARCH_Z + ARCH_H + 0.15
    bm = bmesh.new()
    xs_beam = np.arange(-56.0, 56.5, 1.6)
    for x in xs_beam:
        if SEKOS_X0 - 0.5 < x < SEKOS_X1 + 0.5:
            for s in (-1, 1):
                bm_box(bm, (x, s * (WALL_OUT + Y_OUT) / 2, CZ - 0.28), (0.42, Y_OUT - WALL_OUT, 0.56))
        else:
            bm_box(bm, (x, 0, CZ - 0.28), (0.42, 2 * Y_OUT, 0.56))
    for y in (-23.0, 23.0, -16.5, 16.5):
        bm_box(bm, (0, y, CZ - 0.2), (2 * XS[20], 0.3, 0.4))
    new_obj('CeilingBeams', bm, [cedar])
    bm = bmesh.new()
    for s in (-1, 1):
        bm_box(bm, (0, s * (WALL_IN + Y_OUT + 1) / 2, CZ + 0.05), (2 * XS[20] + 1.8, Y_OUT + 1 - WALL_IN, 0.1), 0)
    bm_box(bm, ((-XS[20] - 0.9 + SEKOS_X0) / 2, 0, CZ + 0.05), (SEKOS_X0 + XS[20] + 0.9, 2 * WALL_IN, 0.1), 1)
    bm_box(bm, ((XS[20] + 0.9 + SEKOS_X1) / 2, 0, CZ + 0.05), (XS[20] + 0.9 - SEKOS_X1, 2 * WALL_IN, 0.1), 1)
    new_obj('Ceiling', bm, [blue, blue])

    # ---------------- sekos walls, pronaos, doors ----------------
    WALL_TOP_SIDE = EAVE + (gy - WALL_IN) * tanp
    bm = bmesh.new()
    for s in (-1, 1):
        # long walls from anta to anta; above the ceiling they continue as the hypaethral parapet
        bm_box(bm, ((ANTA_W + ANTA_E) / 2, s * (WALL_IN + WALL_OUT) / 2, (Z0 + CZ) / 2), (ANTA_E - ANTA_W, WALL_OUT - WALL_IN, CZ - Z0))
        bm_box(bm, ((SEKOS_X0 + SEKOS_X1) / 2, s * (WALL_IN + WALL_OUT) / 2, (CZ + WALL_TOP_SIDE) / 2),
               (SEKOS_X1 - SEKOS_X0 + 3, WALL_OUT - WALL_IN, WALL_TOP_SIDE - CZ))
    new_obj('SekosWalls', bm, [wall_m])
    # antae capitals / wall base moulding
    bm = bmesh.new()
    for s in (-1, 1):
        for xx in (ANTA_W, ANTA_E):
            bm_box(bm, (xx, s * (WALL_IN + WALL_OUT) / 2, CZ - 0.5), (1.9, 1.9, 0.6))
        bm_box(bm, ((ANTA_W + ANTA_E) / 2, s * (WALL_IN + WALL_OUT) / 2, Z0 + 0.25), (ANTA_E - ANTA_W + 0.3, WALL_OUT - WALL_IN + 0.3, 0.5))
    new_obj('WallMouldings', bm, [marble])
    # cross walls (door wall W, back wall E): pentagon up to the roof
    for (xw, door_w, door_h) in [(SEKOS_X0, 6.4, 13.0), (SEKOS_X1, 3.0, 7.0)]:
        th = 1.6
        verts = []
        prof = [(-WALL_OUT, Z0), (WALL_OUT, Z0), (WALL_OUT, EAVE + (gy - WALL_OUT) * tanp), (0, ridge_z), (-WALL_OUT, EAVE + (gy - WALL_OUT) * tanp)]
        # build as boxes around the door + gable
        bm = bmesh.new()
        dz1 = Z0 + door_h
        side_w = WALL_OUT - door_w / 2
        bm_box(bm, (xw, -(door_w / 2 + side_w / 2), (Z0 + dz1) / 2), (th, side_w, door_h))
        bm_box(bm, (xw, (door_w / 2 + side_w / 2), (Z0 + dz1) / 2), (th, side_w, door_h))
        top0 = EAVE + (gy - WALL_OUT) * tanp
        bm_box(bm, (xw, 0, (dz1 + top0) / 2), (th, 2 * WALL_OUT, top0 - dz1))
        ob = new_obj('CrossWall', bm, [wall_m])
        v = [(xw - th / 2, -WALL_OUT, top0), (xw - th / 2, WALL_OUT, top0), (xw - th / 2, 0, ridge_z),
             (xw + th / 2, -WALL_OUT, top0), (xw + th / 2, WALL_OUT, top0), (xw + th / 2, 0, ridge_z)]
        quad_mesh('Gable', v, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], wall_m)
        # door frame (marble) with lintel and gilded rosettes
        bm = bmesh.new()
        bm_box(bm, (xw - 0.85, -door_w / 2 - 0.35, (Z0 + dz1) / 2), (0.2, 0.7, door_h))
        bm_box(bm, (xw - 0.85, door_w / 2 + 0.35, (Z0 + dz1) / 2), (0.2, 0.7, door_h))
        bm_box(bm, (xw - 0.85, 0, dz1 + 0.45), (0.25, door_w + 2.2, 0.9))
        bm_box(bm, (xw - 0.95, 0, dz1 + 1.05), (0.5, door_w + 2.8, 0.3))
        new_obj('DoorFrame', bm, [marble])
    # great bronze doors swung open inward
    for s in (-1, 1):
        lw = 3.2
        d = W.box('DoorLeaf', (lw, 0.22, 13.0), (SEKOS_X0 + 0.8 + lw / 2 * 0.5, s * (3.2 - lw / 2 * 0.86), Z0 + 6.5), bronze)
        d.rotation_euler = (0, 0, s * math.radians(-30))
        d.location = (SEKOS_X0 + 0.8 + math.sin(math.radians(60)) * lw / 2, s * (3.2 - math.cos(math.radians(60)) * lw / 2), Z0 + 6.5)
    # sekos floor (darker, the open court)
    W.box('SekosFloor', (SEKOS_X1 - SEKOS_X0, 2 * WALL_IN, 0.04), ((SEKOS_X0 + SEKOS_X1) / 2, 0, Z0 + 0.02),
          W.mat('CourtFloor', '#CFC6B4', rough=0.55, var=0.12, var_scale=0.3, courses=dict(h=1e6, w=0, depth=0)))

    # ---------------- naiskos & cult statue ----------------
    NX = 21.0
    W.box('NaiskosPodium', (7.5, 9.0, 1.4), (NX, 0, Z0 + 0.7), wall_m)
    W.box('NaiskosPodiumCap', (7.9, 9.4, 0.15), (NX, 0, Z0 + 1.45), marble)
    for yy in (-3.2, -1.1, 1.1, 3.2):
        W.instance(col_A, (NX - 3.0, yy, Z0 + 1.5), (0, 0, math.pi / 2), 0.36)
    nz = Z0 + 1.5 + COL_H * 0.36
    W.box('NaiskosArch', (6.9, 8.4, 0.7), (NX + 0.2, 0, nz + 0.35), marble)
    v = [(NX - 3.3, -4.3, nz + 0.7), (NX - 3.3, 4.3, nz + 0.7), (NX - 3.3, 0, nz + 0.7 + 4.3 * tanp * 1.3),
         (NX + 3.6, -4.3, nz + 0.7), (NX + 3.6, 4.3, nz + 0.7), (NX + 3.6, 0, nz + 0.7 + 4.3 * tanp * 1.3)]
    quad_mesh('NaiskosRoof', v, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], marble)
    W.box('NaiskosBack', (0.5, 8.0, nz - Z0 - 1.5), (NX + 3.3, 0, (nz + Z0 + 1.5) / 2), red)
    for s in (-1, 1):
        W.box('NaiskosSide', (6.4, 0.4, nz - Z0 - 1.5), (NX + 0.2, s * 3.9, (nz + Z0 + 1.5) / 2), wall_m)
    # Artemis Ephesia: dark wood, columnar, polos + disc nimbus, extended forearms with fillets, gold jewellery
    sx0, sz0 = NX + 1.6, Z0 + 1.5
    W.box('StatueBase', (1.4, 1.4, 1.1), (sx0, 0, sz0 + 0.55), marble)
    sb = sz0 + 1.1
    bm = bmesh.new()
    bm_lathe(bm, [(0.19, 0.0), (0.2, 0.1), (0.21, 0.6), (0.23, 1.0), (0.26, 1.25), (0.24, 1.45), (0.17, 1.55),
                  (0.07, 1.58), (0.06, 1.66)], 24, 0)
    r = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=0.11, matrix=Matrix.Translation((0, 0, 1.76)))
    # mural crown: a tall polos ringed with crenellated towers
    rr = bm_lathe(bm, [(0.11, 1.82), (0.13, 1.84), (0.145, 2.06), (0.0, 2.06)], 24, 1)
    for k in range(8):
        a_ = 2 * math.pi * k / 8
        bm_box(bm, (math.cos(a_) * 0.15, math.sin(a_) * 0.15, 2.1), (0.07, 0.07, 0.1), 1)
        bm_box(bm, (math.cos(a_ + 0.39) * 0.15, math.sin(a_ + 0.39) * 0.15, 2.07), (0.05, 0.05, 0.05), 1)
    # nimbus disc behind the head
    bmesh.ops.create_cone(bm, segments=32, radius1=0.42, radius2=0.42, depth=0.03, cap_ends=True,
                          matrix=Matrix.Translation((0.14, 0, 1.86)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    stat = new_obj('Artemis', bm, [statue_wood, statue_gold], smooth_all=True)
    for p in stat.data.polygons:
        if p.center.x > 0.12 and p.center.z > 1.6:
            p.material_index = 1
    stat.location = (sx0, 0, sb)
    bm = bmesh.new()
    for s in (-1, 1):
        W._tube(bm, [(0.0, s * 0.24, 1.42), (0.0, s * 0.27, 1.12), (-0.4, s * 0.28, 1.08)], [0.055, 0.05, 0.042], 8)
    ob = new_obj('ArtemisArms', bm, [statue_wood], smooth_all=True); ob.location = (sx0, 0, sb)
    bm = bmesh.new()
    for s in (-1, 1):
        bm_box(bm, (-0.4, s * 0.28, 0.6), (0.03, 0.05, 0.92))        # wool fillets hanging from the hands
    ob = new_obj('Fillets', bm, [W.mat('Wool', '#EDE6D6', 0.95)]); ob.location = (sx0, 0, sb)
    bm = bmesh.new()
    # the multiple ovoid pendants ("breasts") on the chest: 4 rows
    for row in range(4):
        nn = 6 if row % 2 == 0 else 5
        for i in range(nn):
            a_ = math.radians(-55 + i * (110 / (nn - 1)))
            rr_ = 0.255 - row * 0.008
            r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.048,
                                          matrix=Matrix.Translation((-rr_ * math.cos(a_), rr_ * math.sin(a_), 1.36 - row * 0.085)) @ Matrix.Diagonal((0.9, 0.9, 1.35, 1)))
            for v in r['verts']:
                for f in v.link_faces:
                    f.material_index = 1
    # gold necklace / pectoral
    bmesh.ops.create_cone(bm, segments=24, radius1=0.21, radius2=0.12, depth=0.04, cap_ends=False, matrix=Matrix.Translation((0, 0, 1.5)))
    # sheath-like ependytes: framed panels, each with an animal protome (bull/lion/griffin/bee), gold on dark wood
    for row in range(6):
        zz = 0.18 + row * 0.17
        rad_ = 0.2 + 0.03 * (zz / 1.25)
        for i in range(3):
            a_ = math.radians(-34 + i * 34)
            c = Vector((-rad_ * math.cos(a_), rad_ * math.sin(a_), zz))
            rot = Matrix.Rotation(-a_, 4, 'Z')
            for (dy, dz, sy, sz) in [(0, 0.065, 0.12, 0.012), (0, -0.065, 0.12, 0.012), (0.055, 0, 0.012, 0.14), (-0.055, 0, 0.012, 0.14)]:
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ rot @ Matrix.Translation((0, dy, dz)) @ Matrix.Diagonal((0.02, sy, sz, 1)))
            kind = (row + i) % 3
            if kind == 0:     # bee
                bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.03,
                                          matrix=Matrix.Translation(c) @ rot @ Matrix.Diagonal((0.6, 0.8, 1.4, 1)))
            else:             # protome head with horns/ears
                bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.035, matrix=Matrix.Translation(c) @ rot)
                for s_ in (-1, 1):
                    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ rot @ Matrix.Translation((0, s_ * 0.035, 0.03)) @ Matrix.Diagonal((0.015, 0.02, 0.035, 1)))
    ob = new_obj('ArtemisGold', bm, [statue_gold, W.mat('StatueAmber', '#8A5A30', 0.4, spec=0.6)], smooth_all=True)
    ob.location = (sx0, 0, sb)
    # warm lamp directly before the statue to model it
    ld = bpy.data.lights.new('StatueKey', 'POINT'); ld.energy = 60; ld.color = W.blackbody_rgb(2200); ld.shadow_soft_size = 0.2
    lo = bpy.data.objects.new('StatueKey', ld); W.link(lo); lo.location = (sx0 - 1.6, -0.6, sb + 2.3)
    # deer flanking the goddess (small, gilded-bronze statuettes)
    for s in (-1, 1):
        dr = deer('StatueDeer%d' % s, (statue_gold, statue_gold), stag=False)
        dr.location = (sx0 - 0.1, s * 0.95, sz0 + 1.1); dr.rotation_euler = (0, 0, math.pi); dr.scale = (0.85, 0.85, 0.85)
        W.box('DeerBase', (1.0, 0.5, 1.1), (sx0 - 0.1, s * 0.95, sz0 + 0.55), marble)
    # lamps: bronze stands with flames + warm point lights
    flame = W.mat_emission('Flame', '#FFB46B', 5.0)
    for (lx, ly) in [(NX - 4.5, -2.6), (NX - 4.5, 2.6), (NX - 10, -6), (NX - 10, 6)]:
        bm = bmesh.new()
        W._tube(bm, [(0, 0, 0), (0, 0, 1.9)], [0.04, 0.03], 6)
        bmesh.ops.create_cone(bm, segments=12, radius1=0.08, radius2=0.25, depth=0.15, cap_ends=True, matrix=Matrix.Translation((0, 0, 1.95)))
        st = new_obj('LampStand', bm, [bronze]); st.location = (lx, ly, Z0)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, segments=10, radius1=0.12, radius2=0.0, depth=0.4, cap_ends=True, matrix=Matrix.Translation((0, 0, 2.22)))
        fo = new_obj('LampFlame', bm, [flame]); fo.location = (lx, ly, Z0)
        ld = bpy.data.lights.new('Lamp', 'POINT'); ld.energy = 200; ld.color = W.blackbody_rgb(2000); ld.shadow_soft_size = 0.3
        lo = bpy.data.objects.new('Lamp', ld); W.link(lo); lo.location = (lx, ly, Z0 + 2.6)
    # faint volumetric haze in the open court (light shafts) - only enabled for the sekos shot
    bm = bmesh.new()
    bm_box(bm, ((SEKOS_X0 + SEKOS_X1) / 2, 0, (Z0 + WALL_TOP_SIDE + 6) / 2), (SEKOS_X1 - SEKOS_X0 - 0.2, 2 * WALL_IN - 0.2, WALL_TOP_SIDE + 6 - Z0))
    vm = bpy.data.materials.new('Haze'); vm.use_nodes = True
    nt = vm.node_tree
    for nd in list(nt.nodes):
        if nd.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(nd)
    pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = 0.0025
    pv.inputs['Anisotropy'].default_value = 0.55
    pv.inputs['Color'].default_value = W.hexc('#F2D7A6')
    nt.links.new(pv.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    haze = new_obj('Haze', bm, [vm])
    haze.hide_render = True
    S['haze'] = haze
    # daylight through the hypaethral opening (sky + bounce off the sunlit upper walls); sekos shot only
    ld = bpy.data.lights.new('CourtFill', 'AREA'); ld.shape = 'RECTANGLE'
    ld.size = SEKOS_X1 - SEKOS_X0 - 2; ld.size_y = 2 * WALL_IN - 2
    ld.energy = 90000; ld.color = W.blackbody_rgb(5400)
    cf = bpy.data.objects.new('CourtFill', ld); W.link(cf)
    cf.location = ((SEKOS_X0 + SEKOS_X1) / 2, 0, WALL_TOP_SIDE - 1.0)
    cf.hide_render = True
    S['court_fill'] = cf
    # a warm sunlit band on the upper east wall: the low sun grazes over the west roof into the court
    ld = bpy.data.lights.new('WallSun', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 1.0; ld.size_y = 2 * WALL_IN - 1
    ld.energy = 9000; ld.color = W.blackbody_rgb(3300)
    ws = bpy.data.objects.new('WallSun', ld); W.link(ws)
    ws.location = (SEKOS_X1 - 14, 0, WALL_TOP_SIDE + 1.5)
    ws.rotation_euler = (0, math.radians(-75), 0)
    ws.hide_render = True
    S['wall_sun'] = ws

    # ---------------- altar court (~30 m west) ----------------
    ax0, ax1 = ALTAR_X - 12.5, ALTAR_X + 12.5
    bm = bmesh.new()
    bm_box(bm, (ALTAR_X, 18.5, 1.25), (25, 3.0, 2.5))
    bm_box(bm, (ALTAR_X, -18.5, 1.25), (25, 3.0, 2.5))
    bm_box(bm, (ax1 - 1.5, 0, 1.25), (3.0, 40, 2.5))
    new_obj('AltarCourtPodium', bm, [wall_m])
    bm = bmesh.new()
    bm_box(bm, (ALTAR_X, 18.5, 2.6), (25.4, 3.4, 0.2))
    bm_box(bm, (ALTAR_X, -18.5, 2.6), (25.4, 3.4, 0.2))
    bm_box(bm, (ax1 - 1.5, 0, 2.6), (3.4, 40.4, 0.2))
    new_obj('AltarCourtCap', bm, [marble])
    # colonnade on the podium (small Ionic columns = scaled instances of the temple column)
    acol = W.coll('AltarColumns')
    sc = 0.24
    for i in range(9):
        x = ax0 + 1.3 + i * 2.75
        for s in (-1, 1):
            W.instance(col_A, (x, s * 19.3, 2.7), (0, 0, 0), sc, acol)
    for j in range(13):
        y = -17.0 + j * 2.83
        W.instance(col_A, (ax1 - 0.7, y, 2.7), (0, 0, math.pi / 2), sc, acol)
    hc = 2.7 + COL_H * sc
    bm = bmesh.new()
    for s in (-1, 1):
        bm_box(bm, (ALTAR_X, s * 18.6, hc + 0.3), (25.4, 3.2, 0.6))
    bm_box(bm, (ax1 - 1.4, 0, hc + 0.3), (3.2, 40.4, 0.6))
    new_obj('AltarCourtEnt', bm, [marble])
    for s in (-1, 1):
        v = [(ax0 - 0.2, s * 20.2, hc + 0.6), (ax1 + 0.2, s * 20.2, hc + 0.6), (ax1 + 0.2, s * 17.0, hc + 0.6 + 3.2 * 0.35),
             (ax0 - 0.2, s * 17.0, hc + 0.6 + 3.2 * 0.35)]
        quad_mesh('AltarRoof', v, [(0, 1, 2, 3)], rooftile_m)
    v = [(ax1 + 0.2, -20.2, hc + 0.6), (ax1 + 0.2, 20.2, hc + 0.6), (ax1 - 3.0, 20.2, hc + 0.6 + 1.1), (ax1 - 3.0, -20.2, hc + 0.6 + 1.1)]
    quad_mesh('AltarRoofE', v, [(0, 1, 2, 3)], rooftile_m)
    # altar table on a 6-step base
    bm = bmesh.new()
    for i in range(6):
        bm_box(bm, (ALTAR_X + 1.0, 0, 0.25 * (i + 0.5)), (11 - i * 0.6, 8 - i * 0.6, 0.25))
    new_obj('AltarSteps', bm, [step_m])
    W.box('AltarTable', (6.4, 3.6, 1.1), (ALTAR_X + 2.2, 0, 1.5 + 0.55), marble)
    W.box('AltarTableCap', (6.8, 4.0, 0.2), (ALTAR_X + 2.2, 0, 2.7), marble)
    W.box('AltarFrieze', (6.42, 3.62, 0.25), (ALTAR_X + 2.2, 0, 2.35), red)
    W.box('AltarVolute', (0.4, 4.0, 0.5), (ALTAR_X + 2.2 - 3.2, 0, 2.95), marble)
    W.box('AltarVolute', (0.4, 4.0, 0.5), (ALTAR_X + 2.2 + 3.2, 0, 2.95), marble)
    fire = W.mat_emission('Fire', '#FF7A1E', 5.0)
    fire_core = W.mat_emission('FireCore', '#FFC060', 9.0)
    bm = bmesh.new()
    rf = random.Random(3)
    for i in range(9):
        bmesh.ops.create_cone(bm, segments=8, radius1=rf.uniform(0.3, 0.55), radius2=0.0, depth=rf.uniform(1.4, 2.6), cap_ends=True,
                              matrix=Matrix.Translation((rf.uniform(-1.2, 1.2), rf.uniform(-0.6, 0.6), 0.5)))
    fo = new_obj('AltarFire', bm, [fire]); fo.location = (ALTAR_X + 2.2, 0, 2.8)
    bm = bmesh.new()
    for i in range(5):
        bmesh.ops.create_cone(bm, segments=8, radius1=rf.uniform(0.2, 0.3), radius2=0.0, depth=rf.uniform(0.9, 1.5), cap_ends=True,
                              matrix=Matrix.Translation((rf.uniform(-0.9, 0.9), rf.uniform(-0.4, 0.4), 0.3)))
    fo = new_obj('AltarFireCore', bm, [fire_core]); fo.location = (ALTAR_X + 2.2, 0, 2.8)
    W.box('Embers', (3.0, 1.8, 0.15), (ALTAR_X + 2.2, 0, 2.85), W.mat_emission('Embers', '#FF5A1A', 6.0))
    ld = bpy.data.lights.new('AltarFireL', 'POINT'); ld.energy = 6000; ld.color = W.blackbody_rgb(1900); ld.shadow_soft_size = 1.0
    lo = bpy.data.objects.new('AltarFireL', ld); W.link(lo); lo.location = (ALTAR_X + 2.2, 0, 4.2)
    S['fire_light'] = ld

    # sacred way from the city (SW) to the altar court: packed earth with stone edging
    W.box('SacredWay', (260, 9, 0.12), (ALTAR_X - 12.5 - 130, 4.0, 0.12), W.mat('Road', '#BCA884', 0.85, var=0.12, var_scale=0.2))

    # ---------------- vegetation ----------------
    veg = W.coll('Vegetation')
    reeds = [W.make_reeds('Reeds%d' % i, n=110, radius=2.4, height=2.8, mat=reed_m, seed=50 + i) for i in range(3)]
    planes = [W.make_tree('Plane%d' % i, height=random.uniform(15, 19), crown_r=7.0, kind='broadleaf', seed=20 + i,
                          mats=(bark, plane_leaf), trunk_r=0.55, clumps=18) for i in range(2)]
    poplars = [W.make_tree('Poplar%d' % i, height=random.uniform(17, 22), crown_r=2.3, kind='poplar', seed=30 + i,
                           mats=(bark, poplar_leaf), trunk_r=0.3) for i in range(2)]
    cypr = [W.make_tree('Cypress%d' % i, height=random.uniform(12, 16), crown_r=2.2, kind='cypress', seed=40 + i,
                        mats=(bark, cypress_leaf), trunk_r=0.25) for i in range(2)]
    olives = [W.make_tree('Olive%d' % i, height=6, crown_r=3.2, kind='olive', seed=60 + i, mats=(bark, olive_leaf)) for i in range(2)]
    tamar = [W.make_tree('Tamarisk%d' % i, height=5, crown_r=2.8, kind='broadleaf', seed=70 + i, mats=(bark, tamarisk_leaf),
                         trunk_r=0.18, clumps=10, crown_flat=0.6) for i in range(2)]
    for o in reeds + planes + poplars + cypr + olives + tamar:
        W.hide_template(o)

    def wet_edge(rnd):
        for _ in range(60):
            x = rnd.uniform(-2600, 1800); y = rnd.uniform(-1500, 1600)
            if abs(x + 40) < 200 and abs(y) < 120:
                continue
            z = hz(x, y)
            if WL - 0.35 < z < WL + 0.45:
                return x, y
        return 40000, 40000
    W.scatter(reeds, 2600, wet_edge, height_fn, seed=4, scale=(0.8, 1.4), collection=veg)

    def dry_land(rnd):
        for _ in range(60):
            x = rnd.uniform(-1600, 2500); y = rnd.uniform(-1800, 1800)
            if abs(x + 40) < 230 and abs(y) < 140:
                continue
            z = hz(x, y)
            if WL + 0.5 < z < 30:
                return x, y
        return 40000, 40000
    W.scatter(poplars * 2 + planes + tamar, 900, dry_land, height_fn, seed=5, scale=(0.8, 1.2), collection=veg)

    def hills(rnd):
        for _ in range(60):
            x = rnd.uniform(-3500, 1200); y = rnd.uniform(-3600, 900)
            z = hz(x, y)
            if 8 < z < 260:
                return x, y
        return 40000, 40000
    W.scatter(cypr + olives * 2, 1600, hills, height_fn, seed=6, scale=(0.8, 1.3), collection=veg)
    # sacred grove of plane trees & poplars framing the temenos (N and S sides)
    rg = random.Random(12)
    for i in range(46):
        side = rg.choice((-1, 1))
        x = rg.uniform(-200, 150); y = side * rg.uniform(70, 125)
        W.instance(rg.choice(planes + poplars + cypr[:1]), (x, y, hz(x, y) - 0.1), (0, 0, rg.uniform(0, 6.3)), rg.uniform(0.85, 1.15), veg)
    # hero reed bed + pool for shot 2 (south-west of the altar)
    hero = (-262.0, -52.0)
    hc_ = Vector((hero[0] - 4.0, hero[1] + 1.0, 0))
    hv_ = (Vector((-30.0, 0.0, 0)) - hc_).normalized()
    hp_ = Vector((hv_.y, -hv_.x, 0))
    for i in range(120):
        along = rg.uniform(-6, 30); side = rg.uniform(-14, 14)
        if along > 5 and -3.5 < side < 9:
            continue
        if along > 0.5 and -1.0 < side < 1.0:
            continue
        pp = hc_ + hv_ * along + hp_ * side
        x, y = pp.x, pp.y
        W.instance(rg.choice(reeds), (x, y, max(WL, hz(x, y)) - 0.15), (0, 0, rg.uniform(0, 6.3)), rg.uniform(0.9, 1.4), veg)
    S['hero'] = hero

    # ---------------- settlements ----------------
    town = W.coll('Town')
    rt = random.Random(21)
    # houses on Ayasoluk hill (no castle, no basilica) and the Lysimachan city between Pion & Koressos
    for (cx, cy, rx, ry, n) in [(380, 420, 180, 150, 70), (-1350, -2050, 700, 420, 360), (-700, -1900, 300, 260, 120)]:
        for i in range(n):
            x = cx + rt.uniform(-rx, rx); y = cy + rt.uniform(-ry, ry)
            z = hz(x, y)
            if z < WL + 0.8:
                continue
            w, d, h = rt.uniform(7, 16), rt.uniform(7, 14), rt.uniform(3.5, 6.5)
            W.box('House', (w, d, h), (x, y, z + h / 2 - 1.0), house_m)
            W.box('HouseRoof', (w + 0.4, d + 0.4, 0.5), (x, y, z + h - 1.0 + 0.25), rooftile_m)
    # a few public buildings in the city (theatre slope suggestion, stoa)
    W.box('Stoa', (160, 14, 9), (-1250, -1720, hz(-1250, -1720) + 3.5), W.mat('StoaMarble', '#E2DCCF', 0.5, var=0.06))
    # Lysimachan city wall running up Koressos
    bm = bmesh.new()
    pts = [(-2200, -1500), (-2000, -2300), (-1500, -2700), (-700, -2650), (-200, -2200)]
    for (a, b) in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0, 1, 30)[:-1]:
            x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            L = math.hypot(b[0] - a[0], b[1] - a[1]) / 29
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            r = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, hz(x, y) + 3)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((L + 1, 3.0, 8.0, 1)))
    new_obj('CityWall', bm, [house_m])

    # ---------------- boats on the lagoon ----------------
    wood = W.mat('BoatWood', '#5E4430', 0.7, var=0.2, var_scale=6)
    sail = W.mat('Sail', '#E8DEC6', 0.85, translucent=0.25)
    for i, (x, y, r, k) in enumerate([(-2350, -300, 1.2, 'merchant'), (-2600, 250, 2.8, 'merchant'), (-2150, 650, 0.4, 'galley'),
                                      (-1950, -150, 4.0, 'skiff'), (-2050, 120, 2.0, 'skiff'), (-3200, -700, 1.6, 'merchant')]):
        b = W.make_boat('Boat%d' % i, k, {'merchant': 18, 'galley': 30, 'skiff': 6}[k], mats=dict(wood=wood, sail=sail),
                        sail=(k != 'skiff'), oars=(14 if k == 'galley' else 0))
        b.location = (x, y, WL); b.rotation_euler = (0, 0, r)

    # ---------------- people ----------------
    ppl = W.coll('People')
    # procession route: sacred way -> past the altar court (north side) -> up the 13 steps -> pronaos
    route = [(-190.0, 4.0, 0.12), (-124.0, 4.0, 0.12), (-120.0, 24.0, 0.05), (-90.0, 24.5, 0.05), (-72.0, 9.0, 0.05),
             (-63.9, 6.0, 0.0), (-59.2, 6.0, Z0), (-52.0, 6.0, Z0), (-42.0, 6.2, Z0)]
    route = [Vector(p) for p in route]
    seglen = [(route[i + 1] - route[i]).length for i in range(len(route) - 1)]
    total = sum(seglen)

    def route_from(s0):
        out = []; acc = 0.0
        for i, L in enumerate(seglen):
            if acc + L > s0:
                if not out:
                    t = (s0 - acc) / L
                    out.append(route[i].lerp(route[i + 1], t))
                out.append(route[i + 1])
            acc += L
        return [tuple(p) for p in out] if len(out) > 1 else None
    s_vals = []
    # dense group near the altar/steps (seen in shot 3), sparser along the way
    s = 60.0
    rp = random.Random(33)
    while s < total - 22:
        s_vals.append(s)
        s += rp.uniform(1.6, 3.4)
    roles = ['melissa', 'melissa', 'melissa', 'lay', 'lay']
    for i, s0 in enumerate(s_vals[:34]):
        pth = route_from(s0)
        if pth is None:
            continue
        lat = rp.uniform(-1.4, 1.4)
        pth = [(p[0], p[1] + lat, p[2]) for p in pth]
        role = roles[i] if i < len(roles) else 'lay'
        p = worshipper('Pilgrim%d' % i, mc, 500 + i, ppl, role)
        walk_turning(p, pth, speed=rp.uniform(0.85, 1.05))
    # garlanded bull led to the altar by two attendants
    hide = W.mat('BullHide', '#7A5236', 0.8, var=0.2, var_scale=3, var_color='#5A3A26')
    horn = W.mat('Horn', '#CFC2A0', 0.5)
    garl = W.mat('Garland', '#C8A13A', 0.8, var=0.3, var_scale=30, var_color='#6E8A3A')
    bl = bull('Bull', (hide, horn, garl))
    bl.location = (-160, 2.5, 0.1); bl.keyframe_insert('location', frame=1)
    bl.location = (-142, 2.5, 0.1); bl.keyframe_insert('location', frame=24 * 26)
    W._linear_fcurves(bl)
    for j, dy in enumerate((-1.1, 1.1)):
        p = worshipper('BullLeader%d' % j, mc, 700 + j, ppl)
        W.walk(p, [(-157.6, 2.5 + dy, 0.1), (-139.6, 2.5 + dy, 0.1)], speed=18 / 26.0)
    # aulos players at the head of the group in the altar court
    static_tpl = []
    for i in range(10):
        st = worshipper('StaticT%d' % i, mc, 800 + i, ppl)
        static_tpl.append(W.bake_person(st, 'StaticP%d' % i))
    for t in static_tpl:
        W.hide_template(t)
    rs = random.Random(44)
    # crowd around the altar facing it (east)
    for i in range(26):
        x = ALTAR_X - 9 + rs.uniform(-3.5, 3.0); y = rs.uniform(-10, 10)
        W.instance(rs.choice(static_tpl), (x, y, 0.1), (0, 0, -math.pi / 2 + rs.uniform(-0.4, 0.4)), 1.0, ppl)
    # the Megabyzos at the altar, priestesses with him
    mg = worshipper('Megabyzos', mc, 900, ppl, 'priest')
    mg.location = (ALTAR_X - 2.0, 0.4, 1.5); mg.rotation_euler = (0, 0, -math.pi / 2)
    for j, yy in enumerate((-2.0, 2.0)):
        m_ = worshipper('Melissa%d' % j, mc, 910 + j, ppl, 'melissa')
        m_.location = (ALTAR_X - 3.0, yy, 1.5); m_.rotation_euler = (0, 0, -math.pi / 2 + (0.3 if yy < 0 else -0.3))
    # people on the steps / stylobate and in the pronaos
    for i in range(30):
        if i < 18:
            x = -63.0 + rs.uniform(0, 3.5); y = rs.choice((-1, 1)) * rs.uniform(9, 33) if rs.random() < 0.7 else rs.uniform(9, 33)
            tr = (BASE_X - TOP_X) / 2 / (STEP_N - 1)
            k = min(12, max(0, int((x + BASE_X / 2) / tr)))
            z = (k + 1) * STEP_H
            x = -BASE_X / 2 + k * tr + tr / 2
            if k == 12:
                x = -TOP_X / 2 + 0.6
        else:
            x = rs.uniform(-58.5, -40); y = rs.uniform(-15, 15); z = Z0
        W.instance(rs.choice(static_tpl), (x, y, z), (0, 0, rs.uniform(0, 6.3)), 1.0, ppl)
    for j, yy in enumerate((-1.6, 1.8)):
        k_ = worshipper('Kosmeteira%d' % j, mc, 950 + j, ppl, 'melissa')
        k_.location = (NX - 5.6, yy, Z0); k_.rotation_euler = (0, 0, math.pi / 2)

    # ---------------- animals ----------------
    coat = W.mat('FallowCoat', '#5C3F2C', 0.85, var=0.3, var_scale=14, var_color='#86644A')
    coat_d = W.mat('FallowDark', '#5A3A24', 0.8)
    herd = []
    dcam = Vector((hero[0] - 4.0, hero[1] + 1.0, 0))
    dvec = (Vector((-30.0, 0.0, 0)) - dcam).normalized()
    dperp = Vector((dvec.y, -dvec.x, 0))
    for i, (dd, off, st, rz) in enumerate([(31, 3.2, True, 2.6), (34, 5.0, False, 3.4), (38, 2.2, False, 1.9), (36, 6.8, False, 3.0)]):
        d = deer('Deer%d' % i, (coat, coat_d), stag=st)
        pp = dcam + dvec * dd + dperp * off
        d.location = (pp.x, pp.y, hz(pp.x, pp.y) - 0.02)
        d.rotation_euler = (0, 0, rz)
        piv = bpy.data.objects[d['neck']]
        # grazing, then lifting the head (shot 2, ~2-4 s)
        piv.rotation_euler = (0, math.radians(65), 0); piv.keyframe_insert('rotation_euler', frame=1)
        piv.keyframe_insert('rotation_euler', frame=40 + i * 9)
        piv.rotation_euler = (0, math.radians(-8), 0); piv.keyframe_insert('rotation_euler', frame=70 + i * 9)
        herd.append(d)
    # herons / egrets over the marsh, storks
    for i in range(7):
        root, wings = W.make_bird('Egret%d' % i, span=1.5, color='#F0EEE8')
        x0 = -420 + i * 4; y0 = -140 + i * 3
        W.fly_line(root, wings, (x0, y0, 14 + i * 0.6), (x0 + 120, y0 + 170, 22), 24 * 20, flap_hz=1.6)
    for i in range(4):
        root, wings = W.make_bird('Stork%d' % i, span=2.0, color='#EDEAE2')
        W.fly_circle(root, wings, (rg.uniform(-400, 100), rg.uniform(-200, 200)), rg.uniform(60, 120), rg.uniform(70, 120),
                     period_s=rg.uniform(24, 34), phase=rg.uniform(0, 6.3), glide=True, flap_hz=0.4)
    # honeybees near the reeds (shot 2 foreground)
    bee_m = W.mat('Bee', '#C08A2A', 0.6)
    for i in range(6):
        root, wings = W.make_bird('Bee%d' % i, span=0.03, color='#2A2014', mat_=bee_m)
        c0 = Vector((hero[0] + 3.0 + i * 0.4, hero[1] - 1.5 + (i % 3) * 0.9, 1.0 + 0.2 * i))
        W.fly_line(root, wings, c0.to_tuple(), (c0 + Vector((random.uniform(-2, 2), random.uniform(-2, 2), 0.5))).to_tuple(),
                   24 * 9, flap_hz=12)

    # ---------------- lighting per shot ----------------
    def day():
        W.set_sun(SUN_ELEV, SUN_AZ, strength=5.0, kelvin=3700)
        W.S['sky_bg'].inputs['Strength'].default_value = 0.13
        W.set_fog(dist=6500, color='#F2D7A6', strength=0.9, maxf=0.72, start=300)
        S['haze'].hide_render = True
        S['court_fill'].hide_render = True
        S['wall_sun'].hide_render = True
        S['fire_light'].energy = 6000
        bpy.context.scene.view_settings.exposure = 0.0

    def sekos():
        day()
        S['court_fill'].hide_render = False
        S['wall_sun'].hide_render = False
        bpy.context.scene.view_settings.exposure = 0.8

    def shift_keys(cam_name, keys):
        cd = bpy.data.objects[cam_name].data
        for f, v in keys:
            cd.shift_y = v
            cd.keyframe_insert('shift_y', frame=f)

    def drums_setup():
        day()
        shift_keys('Cam_drums', [(1, 0.24), (192, 0.24)])

    def forest_setup():
        day()
        shift_keys('Cam_forest', [(1, 0.12), (70, 0.2), (240, 0.6)])

    def dusk():
        W.set_sun(2.2, 264.0, strength=2.6, kelvin=2500)
        W.S['sky_bg'].inputs['Strength'].default_value = 0.09
        W.set_fog(dist=4200, color='#C98E6A', strength=0.55, maxf=0.85, start=250)
        S['haze'].hide_render = True
        S['court_fill'].hide_render = True
        S['wall_sun'].hide_render = True
        S['fire_light'].energy = 9000
        bpy.context.scene.view_settings.exposure = 0.15

    # ---------------- shots (60 s) ----------------
    hcx, hcy = hero[0] - 4.0, hero[1] + 1.0
    hcz = max(WL, hz(hcx, hcy)) + 1.15
    tdir = (Vector((-30.0, 0.0, 15.0)) - Vector((hcx, hcy, hcz)))
    near = Vector((hcx, hcy, hcz)) + tdir.normalized() * 6.5
    shots = [
        # 1: aerial over the lagoon, descending east toward the distant temple; Koressos to the right
        W.Shot('lagoon', 0, 9, [(0, (-1950, -950, 210), (120, 160, 10), 35),
                                (9, (-720, -360, 80), (40, 90, 8), 40)], setup=day),
        # 2: reeds, deer lift heads; rack focus from reeds to the temple (85 mm f/2.8)
        W.Shot('reeds', 9, 8, [(0, (hcx, hcy, hcz), near.to_tuple(), 85),
                               (2.0, (hcx, hcy, hcz), near.to_tuple(), 85),
                               (7.0, (hcx + 0.3, hcy + 0.1, hcz + 0.05), (-30.0, 0.0, 15.0), 85)], fstop=2.8, setup=day),
        # 3: crane from the altar fire up over the procession to the facade
        W.Shot('altar', 17, 9, [(0, (ALTAR_X - 15, 5.5, 2.3), (ALTAR_X + 2.2, 0.0, 3.4), 28),
                                (4, (ALTAR_X - 17, 9, 12.5), (ALTAR_X + 6, 4.0, 5.0), 28),
                                (9, (ALTAR_X - 2, 33, 17), (-58, 2, 14), 28)], setup=day),
        # 4: lateral dolly along the sculpted drums and pedestals of the west front
        W.Shot('drums', 26, 8, [(0, (-62.6, -25, 2.5), (-55.5, -16, 2.5), 40),
                                (8, (-62.6, -3, 2.5), (-55.5, 6, 2.5), 40)], fstop=5.6, shake=0.005, setup=drums_setup),
        # 5: walking into the forest of columns (between the double front rows), looking up to a volute
        W.Shot('forest', 34, 10, [(0, (-58.6, -8.7, Z0 + 1.65), (-20, -8.4, Z0 + 1.65), 20),
                                  (10, (-53.4, -8.3, Z0 + 1.7), (-20, -9.4, Z0 + 1.7), 18)], shake=0.006, setup=forest_setup),
        # 6: through the great door: the dim cult statue at the end of the open sekos
        W.Shot('sekos', 44, 8, [(0, (-33.5, -0.6, Z0 + 1.7), (sx0, 0, Z0 + 5.5), 32),
                                (8, (7.5, -0.4, Z0 + 1.8), (sx0, 0, Z0 + 3.8), 50)], shake=0.004, setup=sekos),
        # 7: dusk pull-back, the facade glowing
        W.Shot('dusk', 52, 8, [(0, (-200, -40, 12), (-40, 0, 14), 24),
                               (8, (-430, -120, 60), (-20, 0, 12), 50)], setup=dusk),
    ]
    return shots
