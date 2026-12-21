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
from mathutils import Euler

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
_k = 26.0 / (4.3 + 7.2 + 6.4 + 5.3)   # brief ratios 8.6 / 7.2 / 6.4 / 5.3 scaled to the 52 m axis
FRONT_Y = [round(v * _k, 3) for v in (-23.2, -17.9, -11.5, -4.3, 4.3, 11.5, 17.9, 23.2)]   # bays 9.64 / 8.07 / 7.17 / 5.94
REAR_Y = [-26.0 + 6.5 * i for i in range(9)]                    # 9 equal bays on the E rear
Y_IN = FRONT_Y[6]                       # inner flank rows align with the 2nd front column
WALL_IN, WALL_OUT = 12.0, 13.5           # sekos side walls (inner / outer face)
SEKOS_X0, SEKOS_X1 = -25.0, 30.0         # door wall / back wall
ANTA_W, ANTA_E = -46.6, 47.2

ALTAR_X = -106.0                         # ~30 m west of the lowest step
# r5 shot 7 (dusk lateral dolly): camera start / end and aim points
# r6: the dolly rises 17 -> 23 m (r5: 14.5 -> 13): at 16 m the altar court's roof still crossed the west front's
# column bases at the end (r5 cinema asked for +3 m; r6_04/a 7/0199), at 21 m the north wing's roof still touched
# the pedestals (r6_04/b); targets kept, so the facade and the fire hold their place in frame while the court
# roof drops below the stylobate line
DUSK_C0, DUSK_T0 = (-184.0, 50.0, 17.0), (-121.8, 8.1, 15.5)
DUSK_C1, DUSK_T1 = (-170.0, 66.0, 23.0), (-110.1, 20.9, 15.8)   # r7: end 2 m further east (r6 cinema: the stoa
#                                                                 corner sat over the figures at the temple steps)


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


# objects the motion checker (lib/motion_check.py) must keep in frame
# r5: 'reeds' and 'altar' are reveals (they open on a reed clump / the fire and pan or crane onto the facade),
# so a whole-shot subject would flag CROP at the start; their end-frame headroom on the west pediment
# (WF proxies) is checked per frame with the round-5 check script (see the notes)
WF = ['WFApex', 'WFCornerN', 'WFCornerS']        # west front proxies (built in build(), render-hidden)
SUBJECTS = {'lagoon': WF, 'sekos': ['Artemis', 'StatueBase'], 'dusk': WF + ['AltarTable']}


def lower_fork(ob, H, f_from, f_to):
    """Shorten the trunk of a make_tree template below its branch point f_from*H so the crown forks at
    f_to*H: points under the fork are scaled down, everything above moves down by (f_from - f_to)*H."""
    bh = f_from * H; dz = (f_from - f_to) * H
    for v in ob.data.vertices:
        z = v.co.z
        v.co.z = z * f_to / f_from if z < bh else z - dz
    ob.data.update()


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


def add_veins(m, scale=0.3, color='#A8A49C', amount=0.4):
    """Thin, meandering grey veins (distorted wave bands) mixed into the marble's base colour."""
    nt = m.node_tree; n = nt.nodes; L = nt.links
    tc = n.new('ShaderNodeTexCoord')
    wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
    wv.inputs['Scale'].default_value = scale
    wv.inputs['Distortion'].default_value = 9.0
    wv.inputs['Detail'].default_value = 6.0
    wv.inputs['Detail Scale'].default_value = 1.5
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB')
    els = cr.color_ramp.elements
    els[0].position = 0.9; els[0].color = (0, 0, 0, 1)
    els[1].position = 0.985; els[1].color = (1, 1, 1, 1)
    L.new(wv.outputs['Fac'], cr.inputs['Fac'])
    W._mix_into_colors(m, cr.outputs['Color'], color, fac_scale=amount)
    return m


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
# relief sculpture (columnae caelatae, sculpted pedestals, west tympanum)
# One fused mesh per relief: a grid on the drum / plinth surface displaced along its normal by a
# height field of high-relief figures; a blurred skirt makes the fillet into the ground; folds are
# cut into the drapery; faces get brow / nose / chin planes. Material regions = muted paint.
# ----------------------------------------------------------------------------

# material slots of every relief object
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
    if kind == 'thanatos':                   # r3: big high-relief wings rising behind the shoulders, feathered
        for sd in (-1, 1):
            w_, zl = _rell(X, Z, sd * 0.33, 1.12, 0.21, 0.58, -sd * 0.4, 0.118)
            w_ = w_ + np.where(w_ > 0, _folds(zl / 0.06, 0.012), 0)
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
    """Combine figures on a U x Z grid. figs: (u0, z0, kind, f, s, mantle, seed[, dmul[, turn]]).
    dmul scales a figure's relief (a figure set behind its overlapping neighbour gets ~0.7); turn < 1 narrows
    the body as a three-quarter / profile turn (the head facing f already follows)."""
    UU, ZZ = np.meshgrid(U, Zs, indexing='ij')
    H = np.zeros(UU.shape); REG = np.full(UU.shape, -1, np.int8)
    for fg in figs:
        (u0, z0, kind, f, s, mantle, seed) = fg[:7]
        dmul = fg[7] if len(fg) > 7 else 1.0
        turn = fg[8] if len(fg) > 8 else 1.0
        X = UU - u0
        if wrap_L:
            X = (X + wrap_L / 2) % wrap_L - wrap_L / 2
        rows = np.where(np.abs(X[:, 0]) < 0.78 * s * turn)[0]
        if len(rows) == 0:
            continue
        h, r = relief_field(X[rows] / turn, ZZ[rows] - z0, kind, f, s, mantle, seed)
        h = h * dmul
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


def drum_obj(name, mats, seed, cell=0.0085):
    """Sculpted drum (~1.8 m): six near-life-size figures in high relief fused with the drum."""
    rnd = random.Random(seed)
    R = DRUM_R
    z0f, z1f = 0.065, 1.755
    L = 2 * math.pi * R
    NU = int(L / cell); NV = int((z1f - z0f) / cell) + 1
    U = np.arange(NU) * (L / NU); Zs = np.linspace(0, z1f - z0f, NV)
    comp = DRUM_SETS[seed % len(DRUM_SETS)]
    figs = []
    u = rnd.uniform(0, L)
    # r3: three overlapping pairs (BM 1206 groups): the second figure of each pair steps ~25 % behind the
    # first (lower relief), profile-facing figures get a narrowed three-quarter body
    pair_d = 0.46
    gap = L / 3 - pair_d
    for i, (kind, f) in enumerate(comp):
        behind = (i % 2 == 1)
        turn = 0.74 if abs(f) >= 0.9 else 1.0
        figs.append((u % L, 0.012, kind, f, rnd.uniform(0.97, 1.0), MANTLES[(i + seed) % 3], seed * 31 + i,
                     0.72 if behind else 1.0, turn))
        u += (pair_d if not behind else gap) * rnd.uniform(0.94, 1.06)
    H, REG = relief_heights(U, Zs, figs, wrap_L=L)
    TH, ZZ = np.meshgrid(U / R, Zs, indexing='ij')
    rr = R + H
    P = np.stack([rr * np.cos(TH), rr * np.sin(TH), ZZ + z0f], -1)
    rel = grid_object(name + '_rel', P, REG, mats, wrap_u=True)
    bm = bmesh.new()
    bm_lathe(bm, [(0.95, 0.0), (0.95, 0.035), (0.92, 0.058), (R - 0.004, z0f)], 72, 0)
    bm_lathe(bm, [(R - 0.004, z1f), (0.88, z1f + 0.006), (0.93, z1f + 0.03), (0.93, DRUM_H - 0.012),
                  (R_LOW - 0.02, DRUM_H)], 72, 0)
    mo = new_obj(name + '_mould', bm, list(mats))
    bpy.context.view_layer.update()
    return W.join([mo, rel], name)


def pedestal_obj(name, mats, seed, cell=0.0085):
    """Square sculpted pedestal (BM 1200-series): three draped figures in lower relief on each face."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    bm_box(bm, (0, 0, 0.12), (2.5, 2.5, 0.24))
    bm_box(bm, (0, 0, 0.27), (2.4, 2.4, 0.06))
    bm_box(bm, (0, 0, PED_H / 2), (2.24, 2.24, PED_H - 0.4), R_GROUND)
    bm_box(bm, (0, 0, PED_H - 0.17), (2.4, 2.4, 0.06))
    bm_box(bm, (0, 0, PED_H - 0.07), (2.5, 2.5, 0.14))
    parts = [new_obj(name + '_core', bm, list(mats))]
    # r3: each face is a composed group, not a row of identical frontal types: a nude Hermes or winged
    # Thanatos in front at the centre, two draped figures turned three-quarter toward him, overlapping
    # him from behind (lower relief)
    flank = ['draped', 'female', 'veiled']
    for side in range(4):
        a = side * math.pi / 2
        nrm = (math.cos(a), math.sin(a), 0.0)
        sf = 1.18 / 1.65
        centre = ('hermes', 'thanatos')[(side + seed) % 2]
        figs = [(rnd.uniform(-0.04, 0.04), 0.02, centre, rnd.choice((-0.5, 0.5)), sf, MANTLES[(side + seed) % 3],
                 seed * 53 + side * 7, 1.0, 1.0)]
        for j, sx in enumerate((-1, 1)):
            figs.append((sx * rnd.uniform(0.5, 0.58), 0.02, flank[(side + j + seed) % 3], -sx * 1.0, sf,
                         MANTLES[(side + j + 1 + seed) % 3], seed * 53 + side * 7 + 1 + j, 0.8, 0.76))
        org = (nrm[0] * 1.122, nrm[1] * 1.122, 0.3)
        parts.append(plane_relief('%s_f%d' % (name, side), org, nrm, 2.24, PED_H - 0.6, figs, mats, cell=cell, depth=0.65))
    bpy.context.view_layer.update()
    return W.join(parts, name)


# ----------------------------------------------------------------------------
# people, animals, birds (built BEFORE the large instancing: hold()/join slow down with many objects)
# ----------------------------------------------------------------------------

SKINS = ['#C99A78', '#B98563', '#D2A583', '#A87652', '#BF8E6A']
# undyed wool/linen (~65 %) and muted vegetable dyes (madder, woad, weld, walnut) - no saturated primaries
UNDYED = ['#E6DFCF', '#DCD3BF', '#CFC5AE', '#E9E3D5', '#D6CCB6']
DYED = ['#9A5A48', '#6E7488', '#B09A5E', '#8A6A4E', '#7E6A72']
CLOTHS = UNDYED + DYED


def cloth_pick(rnd, avoid=None):
    for _ in range(8):
        c = rnd.choice(UNDYED) if rnd.random() < 0.65 else rnd.choice(DYED)
        if c != avoid:
            return c
    return c
HAIRS = ['#2A1E16', '#3A2A1C', '#1E1712', '#5A4030']
NX = 21.0                                # naiskos centre (x)
SX0, SZ0 = NX + 1.6, Z0 + 1.5            # cult statue position / naiskos floor
STAT_S = 1.4                             # cult image scale (2.1 m model -> ~2.9 m)
HERO = (-262.0, -52.0)                   # shot-2 reed bed by the hero pool (SW of the altar)
HERO_SIDE = 1.2                          # shot-2 camera offset across the reed lane (m)


def _worshipper(name, mc, seed, coll=None, role='lay', pose=None):
    rnd = random.Random(seed)
    female = rnd.random() < 0.5
    h = rnd.uniform(1.55, 1.66) if female else rnd.uniform(1.64, 1.78)
    com = dict(mats_cache=mc, collection=coll, seed=seed, sandals=True, pose=pose)
    if role == 'priest':      # the Megabyzos: eunuch priest with a Persian title -> tall soft tiara
        p = W.make_person(name, height=1.74, skin='#C99A78', garment='robe', cloth='#6B1F3A', cloth2='#E8D9B0',
                          headgear='tiara_persian', headgear_color='#E8D9B0', beard=False, hair='#2A1E16',
                          hair_style='greek_short', belt_color='#D4AF37', **com)
        p['female'] = False
        return p
    if role == 'melissa':     # priestesses ("bees"): white chiton, gold fillet
        p = W.make_person(name, height=rnd.uniform(1.52, 1.62), skin=rnd.choice(SKINS[:3]), garment='chiton',
                          cloth='#F3EEE2', cloth2='#E9DFC6', headgear='fillet', headgear_color='#D4AF37', female=True,
                          belt_color='#D9A43A', hair=rnd.choice(HAIRS), **com)
        p['female'] = True
        return p
    if role == 'piper':       # aulos player: short chiton, wreath-like fillet
        p = W.make_person(name, height=rnd.uniform(1.66, 1.74), skin=rnd.choice(SKINS), garment='chiton',
                          cloth=rnd.choice(['#9A5A48', '#E6DFCF']), headgear='fillet', headgear_color='#6E8A3A',
                          hair_style='greek_short', beard=False, hair=rnd.choice(HAIRS), **com)
        p['female'] = False
        return p
    if role == 'attendant':   # sacrificial attendant: short work tunic, wreathed (r6: the green wreath, worn by
        # attendants and victim alike at a sacrifice, also breaks the 'bowl' outline of the short hair, r5 people)
        p = W.make_person(name, height=rnd.uniform(1.66, 1.76), skin=rnd.choice(SKINS), garment='exomis',
                          cloth=rnd.choice(UNDYED), beard=rnd.random() < 0.5, hair_style='greek_short',
                          headgear='fillet', headgear_color='#5E7A34', hair=rnd.choice(HAIRS), **com)
        p['female'] = False
        return p
    if female:
        c1 = cloth_pick(rnd); c2 = cloth_pick(rnd, c1)
        p = W.make_person(name, height=h, skin=rnd.choice(SKINS), garment='chiton', cloth=c1, cloth2=c2, female=True,
                          head_shawl=(c2 if rnd.random() < 0.75 else None), hair=rnd.choice(HAIRS), **com)
    else:
        c1 = cloth_pick(rnd); c2 = cloth_pick(rnd, c1)
        g = rnd.choice(['himation', 'chiton', 'chiton', 'himation'])     # festival dress: no work exomis
        hg = rnd.choice([None, None, None, 'petasos', 'pilos']) if g != 'himation' else None
        p = W.make_person(name, height=h, skin=rnd.choice(SKINS), garment=g, cloth=c1,
                          cloth2=c2, headgear=hg, headgear_color='#8A7350',
                          beard=rnd.random() < 0.65, hair_style='greek_short', hair=rnd.choice(HAIRS), **com)
    p['female'] = female
    return p


def worshipper(name, mc, seed, coll=None, role='lay', pose=None):
    """_worshipper + the r5 scene-side drape of the himation and the opened head-shawl."""
    p = _worshipper(name, mc, seed, coll, role, pose)
    drape_mantle(p, seed)
    open_shawl(p)
    shape_beard(p)
    return p


def shape_beard(p):
    """r6 scene-side: the toolkit beard is a 0.06*s ball centred on the chin, which reads as a dark muzzle at
    the altar (r5 people review). Reshape it in place (same vertices): halve its depth in front of the chin
    (~0.02*s proud), cut the top down into a V so the mouth and cheeks stay clear at the centre while the
    sides rise along the jaw toward the ears (sideburns, moved back 0.02*s), and draw the lower edge to a
    point (narrower, +0.015*s at the centre)."""
    o = bpy.data.objects.get(p.name + '_beard')
    if o is None or o.type != 'MESH':
        return
    s_ = p.get('s', 1.0)
    cy, cz = -0.05 * s_, 1.52 * s_
    for v in o.data.vertices:
        x, y, z = v.co
        ax = min(1.0, abs(x) / (0.063 * s_))
        if y < cy:
            y = cy + (y - cy) * 0.5                               # thinner in front of the chin
        ztop = cz + 0.004 * s_ + 0.06 * s_ * ax ** 1.5           # V: low at the centre, up the jaw at the sides
        if z > ztop:
            z = ztop + (z - ztop) * 0.15
        if z > cz + 0.02 * s_ and ax > 0.5:
            y += 0.02 * s_ * (ax - 0.5) / 0.5                    # sideburns sit back toward the ears
        if z < cz - 0.03 * s_:
            u = min(1.0, (cz - 0.03 * s_ - z) / (0.045 * s_))
            x *= 1.0 - 0.45 * u
            z -= 0.015 * s_ * u * (1.0 - ax)
        v.co = (x, y, z)
    o.data.update()


def drape_mantle(p, seed):
    """r6: the toolkit (pass 6, make_person drape=True) now builds the himation with diagonal catenary folds,
    a flared scalloped hem, a rolled upper edge and the end thrown over the left shoulder (<name>_mantle_end),
    and tags it ['tk_drape']. The r5 scene drape (x9 subdivision, 0.2-0.34 relative ridges, rolled-edge tube,
    wavy hem) is skipped for those mantles: stacked on the denser toolkit mesh it raised peak RAM to 4.75 GB
    and doubled the hem and edge work. What is left is a light pass on the toolkit mesh, with no subdivision
    and no new vertices: from behind (3/0020) the toolkit folds (0.01-0.022*s) still read as a flat board at
    10-15 m, so 6 broad vertical ridges with troughs, 0.13-0.19 of the radius (2.5-3.5 cm), are added. They deepen from the
    shoulder to the hem and slant toward the left shoulder.
    r7: kept on the pass-7 toolkit mantles (deeper 1.8-3.6 cm folds, 72 segs). Compared at 3/0020 with and
    without (r7_04/drape_zoom.png): toolkit-only folds are finer and the mantles read paler and softer at
    10-15 m; with this pass the broad back troughs still give each mantle 3-4 clear shadow lines, no artefacts."""
    o = bpy.data.objects.get(p.name + '_mantle')
    if o is None or o.type != 'MESH' or not o.get('tk_drape') or o.get('r6_folds'):
        return
    s_ = p.get('s', 1.0)
    rnd = random.Random(seed * 7 + 1)
    ridges = [(math.pi / 2 + (k - 2.5) * 0.52 + rnd.uniform(-0.15, 0.15), rnd.uniform(0.16, 0.22),
               rnd.uniform(0.13, 0.19), rnd.uniform(-0.35, 0.35)) for k in range(6)]     # back half (+Y)
    ridges.append((-math.pi / 2 + rnd.uniform(-0.4, 0.4), 0.2, 0.08, 0.3))                  # one at the front
    for v in o.data.vertices:
        th = math.atan2(v.co.y, v.co.x)
        zt = 1.3 + 0.165 * math.cos(th); zb = 0.4 + 0.06 * math.cos(th)
        t = min(1.0, max(0.0, (zt - v.co.z / s_) / (zt - zb)))
        f = 0.0
        for (c, w, a_, sl) in ridges:
            cc = c + sl * (1.0 - t)
            d = math.atan2(math.sin(th - cc), math.cos(th - cc))
            f += a_ * math.exp(-(d / w) ** 2) - 0.3 * a_ * math.exp(-(d / (2.2 * w)) ** 2)
        k = 0.2 + 0.8 * t ** 0.8
        v.co.x *= 1.0 + f * k; v.co.y *= 1.0 + f * k
    o.data.update()
    o['r6_folds'] = 1


def open_shawl(p):
    """r5 scene-side: the toolkit head-shawl's front edge sat in the plane of the face, so at the altar the
    veiled women's faces were a black slot under a hood (r4 people review). Widen the face opening by
    ~0.02*s each side and 0.02*s higher, pull the front edge back 0.03*s, and add a 0.01*s rolled hem round
    the opening so the edge catches light."""
    o = bpy.data.objects.get(p.name + '_headshawl')
    if o is None or o.type != 'MESH':
        return
    s_ = p.get('s', 1.0)
    bm = bmesh.new(); bm.from_mesh(o.data)

    def front(c):
        r = math.hypot(c.x, c.y - 0.016 * s_)
        return -(c.y - 0.016 * s_) / max(r, 1e-6)          # cos(phi), phi = 0 at the face (-Y)
    kill = [f for f in bm.faces if front(f.calc_center_median()) > 0.5 and f.calc_center_median().z < 1.685 * s_]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bnd = [e for e in bm.edges if e.is_boundary and all(front(v.co) > 0.2 for v in e.verts)]
    moved = set()
    for e in bnd:
        for v in e.verts:
            if v.index not in moved and v.co.z > 1.38 * s_:
                moved.add(v.index)
                v.co.y += 0.03 * s_ * max(0.0, front(v.co))
    rim = []
    for e in bnd:
        a, b = e.verts[0].co.copy(), e.verts[1].co.copy()
        if min(a.z, b.z) > 1.38 * s_:
            rim.append((a, b))
    for a, b in rim:
        W._tube(bm, [a, b], [0.01 * s_, 0.01 * s_], 6)
    bm.to_mesh(o.data); bm.free()
    for poly in o.data.polygons:
        poly.use_smooth = True


# aulos-playing arm: hand raised to the mouth (toolkit _HOLD_ARMS has no such pose; found by a small search
# so the hand socket lands ~6 cm off the centre line just below the chin; applied with the toolkit's _arm_pose)
MOUTH_ARM = ((-0.6, -0.15, 0.0), (-2.0, 0.0, -0.6))   # elbow z brings the hand in under the chin


def hold_mouth(prop, root, side):
    """Parent an aulos pipe to the hand socket with the arm raised to the mouth: the pipe's upper end sits at
    the lips, the bell end points forward-down through the hand."""
    W.hold(None, root, side, pose='front')
    W._arm_pose(root, side, MOUTH_ARM[0], MOUTH_ARM[1], hold_tag='front')
    sock = W.hand_socket(root, side)
    bpy.context.view_layer.update()
    s_ = root.get('s', 1.0)
    mouth = root.matrix_world @ Vector((0.0, -0.1 * s_, 1.56 * s_))
    hand = sock.matrix_world.translation.copy()
    # pipe runs from the lips through the fingering hand (so the two pipes splay into the aulos 'V')
    axis = (mouth - hand).normalized()
    rot = axis.to_track_quat('Z', 'Y').to_matrix()
    ctr = mouth - axis * 0.23
    desired = Matrix.Translation(ctr) @ rot.to_4x4()
    prop.parent = sock
    prop.matrix_parent_inverse = Matrix.Identity(4)
    prop.matrix_basis = sock.matrix_world.inverted() @ desired
    return sock


def build_life(S, M):
    """People, held props, bull, deer and birds."""
    mc = M['mc']
    ppl = W.coll('People')
    jar_m = W.mat('HydriaClay', '#B5653A', 0.45, var=0.08, var_scale=10, spec=0.5)
    basket_m = W.mat('Wicker', '#B08A52', 0.85, var=0.25, var_scale=60, var_color='#8A6A3A')
    pipe_m = W.mat('AulosReed', '#C9B27A', 0.45, var=0.1, var_scale=30)
    wood = W.mat('StaffWood', '#5E4430', 0.6)

    def hydria(nm):
        o = W.lathe(nm, [(0.0, 0.0), (0.07, 0.01), (0.13, 0.12), (0.15, 0.22), (0.11, 0.32), (0.05, 0.36),
                         (0.045, 0.42), (0.07, 0.44)], 14, jar_m, collection=ppl)
        return o

    def kanoun(nm):
        o = W.lathe(nm, [(0.0, 0.0), (0.16, 0.0), (0.24, 0.07), (0.26, 0.1), (0.0, 0.1)], 16, basket_m, collection=ppl)
        return o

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
                    out.append(route[i].lerp(route[i + 1], (s0 - acc) / L))
                out.append(route[i + 1])
            acc += L
        return [tuple(p) for p in out] if len(out) > 1 else None
    rp = random.Random(33)
    s_vals = []
    s = 60.0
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
        k = i % 4
        if role == 'lay' and k == 1 and p['female']:
            W.hold(hydria('Hydria%d' % i), p, 'L', pose='shoulder', offset=(0, 0.12, 0.1))
        elif role == 'lay' and k == 2:
            W.hold(kanoun('Kanoun%d' % i), p, 'L', pose='front', offset=(0, -0.05, 0.0))
        W.walk(p, pth, speed=rp.uniform(0.85, 1.05), knee=True, turn=True, seed=i, arm_deg=17)

    # the sacrificial bull: white, gilded horns, garland; led into the altar court by two attendants,
    # the two aulos players walk ahead of it and step aside south of the altar steps
    BY = -2.2
    bull = W.make_cattle('Bull', height=1.42, coat='white', horn_len=0.5, collection=ppl, seed=7)
    hn = bpy.data.objects.get('Bull_horns')
    if hn is not None:
        for sl in hn.material_slots:
            sl.material = M['gold']
    u = 1.42
    bm = bmesh.new()
    pts = [(0.2 * u * math.cos(a), -0.1 * u + 0.04 * u * math.sin(a), 0.06 * u + 0.21 * u * math.sin(a))
           for a in np.linspace(0, 2 * math.pi, 17)]
    W._tube(bm, pts, [0.045 * u] * len(pts), 6)
    gl = W.bm_to_obj('BullGarland', bm, W.mat('Garland', '#7E8E3A', 0.8, var=0.45, var_scale=40, var_color='#D9B040'), ppl, smooth=True)
    gl.parent = bull.neck
    bull.root.location = (-118.0, BY, 0.1)
    W.walk_quadruped(bull, [(-118.0, BY, 0.1), (-111.6, BY, 0.1)], speed=0.68, end_frame=1440)
    # halter + lead ropes (film 07 method): unit rope along +Y parented to the attendant's hand socket,
    # Stretch-To an empty on the bull's halter ring (head, below the horn base), so it stays taut as both walk
    rope_m = W.mat('LeadRope', '#8A6E48', 0.85, var=0.2, var_scale=80)
    bm = bmesh.new()
    W._tube(bm, [(0, 0, 0), (0, 0.5, -0.05), (0, 1.0, 0)], [0.011, 0.011, 0.011], 5)
    rope_me = W.bm_to_obj('LeadRopeT', bm, rope_m, ppl).data
    bpy.data.objects.remove(bpy.data.objects['LeadRopeT'])
    bm = bmesh.new()      # halter: noseband + cheek straps
    pts = [(0.085 * u * math.cos(a), -0.2 * u + 0.05 * u * math.sin(a), -0.16 * u + 0.03 * u * math.sin(a))
           for a in np.linspace(0, 2 * math.pi, 13)]
    W._tube(bm, pts, [0.012] * len(pts), 5)
    hal = W.bm_to_obj('BullHalter', bm, rope_m, ppl); hal.parent = bull.head
    for j, (dy, sd) in enumerate(((1.0, 'L'), (-1.0, 'R'))):
        p = worshipper('BullLeader%d' % j, mc, 702 + j * 3, ppl, 'attendant')
        W.hold(None, p, sd, pose='front')
        W.walk(p, [(-116.6, BY + 0.85 * dy, 0.1), (-110.2, BY + 0.85 * dy, 0.1)], speed=0.68, knee=True, turn=True,
               seed=70 + j)
        sock = W.hand_socket(p, sd)
        tgt = bpy.data.objects.new('HalterRing%d' % j, None); W.link(tgt, ppl)
        tgt.parent = bull.head; tgt.location = (0.085 * u * dy, -0.2 * u, -0.16 * u)
        ro = bpy.data.objects.new('LeadRope%d' % j, rope_me); W.link(ro, ppl)
        ro.parent = sock
        c = ro.constraints.new('STRETCH_TO'); c.target = tgt; c.volume = 'NO_VOLUME'; c.rest_length = 1.0
    # r4: piper 1 walks on the camera side, ~11 m from the shot-3 camera, so the aulos at the lips reads
    for j, (x0, y0, y1, sp) in enumerate(((-115.2, BY - 0.7, -7.4, 0.68), (-114.6, BY + 2.0, -8.6, 0.75))):
        p = worshipper('Piper%d' % j, mc, 720 + j, ppl, 'piper')
        for sd in ('L', 'R'):
            pp = W.box('Aulos%d%s' % (j, sd), (0.022, 0.022, 0.46), (0, 0, 0), pipe_m)
            W.link(pp, ppl)
            hold_mouth(pp, p, sd)
        W.walk(p, [(x0, y0, 0.1), (x0 + 2.2, y0, 0.1), (-111.4 + 0.6 * j, y1, 0.1)], speed=sp, knee=True,
               turn=True, seed=80 + j)

    # static crowd templates with varied poses (baked)
    # r4: no one-armed 'raised' fist; worshippers pray in the Greek orans gesture (both arms up, open hands)
    poses = ['arms_down', 'greet', 'orans', 'arms_down', 'hand_on_hip', 'arm_forward', 'arms_down', 'greet',
             'orans', 'arms_down', 'arm_forward', 'arms_down']
    static_tpl = []
    for i, ps in enumerate(poses):
        st = worshipper('StaticT%d' % i, mc, 800 + i, ppl, pose=ps)
        static_tpl.append(W.bake_person(st, 'StaticP%d' % i))
    for t in static_tpl:
        W.hide_template(t)
    S['static_tpl'] = static_tpl

    # the Megabyzos on the altar steps with two Melissai, facing the arriving victim (west)
    mg = worshipper('Megabyzos', mc, 900, ppl, 'priest')
    staff = W.box('MegabyzosStaff', (0.03, 0.03, 1.9), (0, 0, 0), M['gold']); W.link(staff, ppl)
    W.hold(staff, mg, 'L', pose='front', offset=(0, 0, 0.35))
    mg.location = (ALTAR_X - 2.0, 0.4, 1.5); mg.rotation_euler = (0, 0, -math.pi / 2)
    for j, yy in enumerate((-2.0, 2.0)):
        m_ = worshipper('Melissa%d' % j, mc, 910 + j, ppl, 'melissa', pose=('arm_forward' if j else 'greet'))
        m_.location = (ALTAR_X - 3.0, yy, 1.5); m_.rotation_euler = (0, 0, -math.pi / 2 + (0.3 if yy < 0 else -0.3))
    # kosmeteirai (dressers of the goddess) before the naiskos
    for j, yy in enumerate((-1.6, 1.8)):
        k_ = worshipper('Kosmeteira%d' % j, mc, 950 + j, ppl, 'melissa', pose=('orans' if j else 'greet'))
        k_.location = (NX - 5.6, yy, Z0); k_.rotation_euler = (0, 0, math.pi / 2)

    # ---- animals ----
    ani = W.coll('Animals')
    # the goddess's deer: gilded statuettes flanking the cult image
    for s in (-1, 1):
        dr = W.make_deer('StatueDeer%d' % s, height=0.72, sex='doe', collection=ani, seed=40 + s)
        for o in [dr.root] + list(dr.root.children_recursive):
            if o.type == 'MESH':
                for sl in o.material_slots:
                    sl.material = M['statue_gold']
        dr.root.location = (SX0 - 0.1, s * 0.95, SZ0 + 1.1); dr.root.rotation_euler = (0, 0, -math.pi / 2)
    # tame sacred fallow deer grazing in the meadow ~125 m SW of the altar (shot 2)
    dcam = Vector((HERO[0] - 4.0, HERO[1] + 1.0, 0))
    dvec = (Vector((-30.0, 0.0, 0)) - dcam).normalized()
    dperp = Vector((dvec.y, -dvec.x, 0))
    for i, (dd, off, sex, rz) in enumerate([(52, 3.4, 'buck', 2.6), (55, 5.6, 'doe', 3.4), (60, 2.6, 'doe', 1.9),
                                            (57, 7.4, 'doe', 3.0), (63, 5.0, 'doe', 2.3)]):
        # r4: summer fallow is rufous-fawn (not orange): #A8683A desaturated 20 %; the toolkit adds the spots
        d = W.make_deer('Deer%d' % i, height=(0.92 if sex == 'buck' else 0.8), sex=sex, coat='#9A6436',
                        collection=ani, seed=60 + i)
        pp = dcam + dvec * dd + dperp * off
        d.root.location = (pp.x, pp.y, hz(pp.x, pp.y) - 0.02)
        d.root.rotation_euler = (0, 0, rz + math.pi / 2)
        # r7 (r6 nature: four of five heads up, flat orange coat): coat #A8754F -> #9A6436 (fallow brown; the
        # toolkit coat keeps the white spots and pale belly); four graze, only the buck stands heads-up
        if i in (1, 2, 3, 4):
            W.graze(d, 1, 1440, seed=i)
    # r4: a flock of fat-tailed sheep and goats with a Greek herder on the meadow, right of the temple in shot 2
    fc_ = dcam + dvec * 118 + dperp * 22
    W.make_flock('Flock', (fc_.x, fc_.y), n_sheep=14, n_goats=5, radius=8.0, height_fn=height_fn, collection=ani,
                 seed=11, frames=(1, 1440), heading=math.atan2(-dvec.y, -dvec.x),
                 herder_kw=dict(garment='exomis', cloth='#B8A684', hair_style='greek_short', headgear='petasos',
                                headgear_color='#8A7350', sandals=True))

    # ---- birds ----
    birds = W.coll('Birds')
    W.flock('duck', 9, (-1592, -480, WL), mode='raft', seed=3, collection=birds, total_frames=1500)
    W.flock('egret', 7, (-1470, -445, 24), heading=70, mode='v', frames=192, start=1, seed=4, collection=birds)
    W.flock('egret', 3, (-253.3, -51.6, WL - 0.08), mode='stand', spread=1.6, seed=5, collection=birds)
    # a late pair of storks thermalling high (most have left Ionia by mid-September; no heron species in the kit)
    W.flock('stork', 2, (-220, -70, 120), mode='circle', radius=50, seed=6, collection=birds, total_frames=1500)
    W.flock('egret', 5, (-60, 40, 60), mode='circle', radius=55, seed=9, collection=birds, total_frames=1500, name='EgretHigh')
    W.flock('duck', 6, (-92, 14, 36), heading=100, mode='v', frames=216, start=1, seed=7, collection=birds, name='DuckDusk')
    # honeybees by the reeds (shot 2 foreground)
    bee_m = W.mat('Bee', '#C08A2A', 0.6)
    rb = random.Random(8)
    for i in range(6):
        root, wings = W.make_bird('Bee%d' % i, span=0.03, color='#2A2014', mat_=bee_m, collection=birds)
        c0 = Vector((HERO[0] + 3.0 + i * 0.4, HERO[1] - 1.5 + (i % 3) * 0.9, 1.0 + 0.2 * i))
        W.fly_line(root, wings, c0.to_tuple(), (c0 + Vector((rb.uniform(-2, 2), rb.uniform(-2, 2), 0.5))).to_tuple(),
                   24 * 9, flap_hz=12)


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
    # Ephesian marble: warm white, faint grey veining, a little translucency (no flat white plastic)
    marble = add_veins(W.mat('Marble', '#E6DFD2', rough=0.33, spec=0.5, var=0.08, var_scale=0.9, var_color='#CFC6B6',
                             bump=0.03, bump_scale=6, sss=0.08, sss_radius=(0.9, 0.55, 0.35), dirt=0.08, dirt_color='#C9BCA4'),
                       scale=0.35, color='#ABA79F', amount=0.32)
    shaft_m = add_veins(W.mat('ShaftMarble', '#E8E1D4', rough=0.32, spec=0.5, var=0.07, var_scale=0.7, var_color='#D2C8B6',
                              courses=dict(h=1.92, w=0.012, depth=0.12), bump=0.02, bump_scale=8, sss=0.08,
                              sss_radius=(0.9, 0.55, 0.35), dirt=0.12, dirt_color='#C4B69C'),
                        scale=0.25, color='#ACA8A0', amount=0.28)
    wall_m = add_veins(W.mat('WallMarble', '#E3DCCF', rough=0.42, var=0.07, var_scale=0.6, var_color='#C8BFAF',
                             courses=dict(h=0.62, w=0.012, depth=0.14, vjoint=1.55, block_var=0.05)),
                       scale=0.2, color='#B2AEA6', amount=0.14)
    step_m = W.mat('Steps', '#DDD6C8', rough=0.5, var=0.07, var_scale=0.5, var_color='#C7BFAF',
                   courses=dict(h=0.2, w=0.008, depth=0.18, vjoint=1.6, block_var=0.05), dirt=0.25, dirt_color='#B8AD98')
    floor_m = W.mat('Pavement', '#E2DCCF', rough=0.4, var=0.08, var_scale=0.4, var_color='#CFC8BA',
                    courses=dict(h=1e6, w=0, depth=0))
    blue = W.mat('EgyptianBlue', '#2F4F8A', rough=0.6, var=0.08, var_scale=4)
    red = W.mat('Cinnabar', '#8A2622', rough=0.6, var=0.08, var_scale=4)
    gold = W.mat('Gold', '#D4AF37', rough=0.25, metal=1.0, spec=0.5)
    tiles = W.mat('RoofTiles', '#DDD6C8', rough=0.45, var=0.08, var_scale=0.15, var_color='#C9C0AE',
                  courses=dict(h=0.15, w=0.012, depth=0.3))
    cedar = W.mat('Cedar', '#7A4A2A', rough=0.5, var=0.18, var_scale=3, var_color='#5A341C', bump=0.1, bump_scale=30)
    bronze = W.mat('Bronze', '#6E5530', rough=0.35, metal=1.0)
    dark = W.mat('Opening', '#0E0B09', rough=0.95, spec=0.1)
    statue_wood = W.mat('StatueWood', '#2B1D14', rough=0.4, spec=0.5, var=0.15, var_scale=20)
    statue_gold = W.mat('StatueGold', '#C9A23A', rough=0.25, metal=1.0)
    # September plain: sun-cured buff and olive grass; the wet margins stay green
    ground = W.mat_ground('Marsh', ['#8C8650', '#6A6C3C', '#A4966A'], scale=0.008, detail_scale=0.15, rough=0.92,
                          bump=0.3, bump_scale=1.5, slope_rock='#8C8068', low=(WL + 0.3, WL + 1.0, '#4E5C2E', '#66683A'))
    # dark maquis mask on the hills (Pion / Koressos / Ayasoluk): patchy evergreen scrub above ~8 m
    nt_ = ground.node_tree; n_ = nt_.nodes; L_ = nt_.links
    tc_ = n_.new('ShaderNodeTexCoord'); sz_ = n_.new('ShaderNodeSeparateXYZ'); L_.new(tc_.outputs['Object'], sz_.inputs[0])
    hm_ = n_.new('ShaderNodeMapRange'); hm_.inputs['From Min'].default_value = 8.0; hm_.inputs['From Max'].default_value = 30.0
    L_.new(sz_.outputs['Z'], hm_.inputs['Value'])
    pn_ = n_.new('ShaderNodeTexNoise'); pn_.inputs['Scale'].default_value = 0.015; pn_.inputs['Detail'].default_value = 5
    L_.new(tc_.outputs['Object'], pn_.inputs['Vector'])
    pm_ = n_.new('ShaderNodeMapRange'); pm_.inputs['From Min'].default_value = 0.36; pm_.inputs['From Max'].default_value = 0.5
    L_.new(pn_.outputs['Fac'], pm_.inputs['Value'])
    mk_ = n_.new('ShaderNodeMath'); mk_.operation = 'MULTIPLY'
    L_.new(hm_.outputs['Result'], mk_.inputs[0]); L_.new(pm_.outputs['Result'], mk_.inputs[1])
    W._mix_into_colors(ground, mk_.outputs[0], '#3A4226', fac_scale=0.9)
    temenos = W.mat('TemenosEarth', '#B4A27C', rough=0.9, var=0.15, var_scale=0.08, var_color='#9C8E68', bump=0.2, bump_scale=2)
    water = W.mat_water('Lagoon', color='#3E5E60', rough=0.05, wave_scale=0.25, wave_strength=0.18, anim_speed=0.01)
    reed_m = W.mat_leaf('Reed', '#6C7A3A', 0.35, var_color='#8A8A4A')     # Phragmites is still green in September
    bark = W.mat('Bark', '#6A5A48', 0.9, bump=0.3, bump_scale=10)
    plane_leaf = W.mat_leaf('PlaneLeaf', '#566B30', 0.3, var_color='#6E7E38')
    poplar_leaf = W.mat_leaf('PoplarLeaf', '#5E7238', 0.35, var_color='#7C8A48', under_color='#C9CDBE')
    cypress_leaf = W.mat_leaf('CypressLeaf', '#34402A', 0.2, var_color='#46523A')
    olive_leaf = W.mat_leaf('OliveLeaf', '#7A8462', 0.3, var_color='#959C7A')
    tamarisk_leaf = W.mat_leaf('TamariskLeaf', '#8A9886', 0.3, var_color='#9EA894')     # film-07 grey-green
    house_m = W.mat('House', '#CDBB9A', rough=0.85, var=0.12, var_scale=0.3, dirt=0.2)
    rooftile_m = W.mat('Terracotta', '#A0583A', rough=0.7, var=0.15, var_scale=0.5)
    mc = {'gold': gold}

    # ---------------- terrain & water ----------------
    W.terrain('Terrain', height_fn, half_extent=24000, n=780, center=(0, 0), mat=ground, core=0.06, power=2.8)
    W.water_plane('Water', 60000, WL, water, loc=(0, 0))
    # temenos ground (dry, trodden) & sacred way
    W.box('TemenosGround', (200, 100, 0.2), (-40, 0, 0.0),
          W.mat_ground('Temenos', ['#A39670', '#8A875A', '#B3A47C'], scale=0.04, detail_scale=0.6, rough=0.9, bump=0.2, bump_scale=3))

    # ---------------- people, props, animals, birds (before the large instancing) ----------------
    build_life(S, dict(mc=mc, gold=gold, statue_gold=statue_gold))
    # r6: the toolkit fire (pass 6 W.flame_mat, a port of the r5 scene shader with #FF8A30 tips that fade to
    # alpha 0.45 -> 0 over the top of each tongue, Layer-Weight edge fade, and a core of strength 30-40 that
    # blooms past the AgX clip) on W.flame_tongues (r5 structure / light: opaque, hard-edged dark-red blades)
    flame = W.flame_mat('Flame', 1.2)
    S['flame_emit'] = flame.node_tree.nodes[flame['emit_node']]
    S['flame_hot_emit'] = flame.node_tree.nodes[flame['hot_node']]
    flame_core = W.flame_mat('FlameCore', 2.0, core_strength=40)
    S['flame_core_emit'] = flame_core.node_tree.nodes[flame_core['emit_node']]
    S['flame_core_hot'] = flame_core.node_tree.nodes[flame_core['hot_node']]
    # r7: the colour-ramp 'tips' stop (pos 0.3, #FF8A30) of both fire materials, re-tinted per shot (dusk: #FF7A20)
    S['flame_tips'] = [e for m_ in (flame, flame_core) for nd in m_.node_tree.nodes if nd.type == 'VALTORGB'
                       for e in nd.color_ramp.elements if abs(e.position - 0.3) < 1e-3]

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
        for pt in parts:
            ob, z = pt[0], pt[1]
            c = ob.copy(); c.data = ob.data; W.link(c); c.location = (0, 0, z)
            if len(pt) > 2:
                c.rotation_euler = (0, 0, pt[2])
            objs.append(c)
        bpy.context.view_layer.update()
        return W.join(objs, name)

    def tint(nm, col, var_col):
        return add_veins(W.mat(nm, col, rough=0.36, spec=0.5, var=0.1, var_scale=1.2, var_color=var_col, bump=0.03,
                               bump_scale=6, sss=0.08, sss_radius=(0.9, 0.55, 0.35), dirt=0.1, dirt_color='#C9BCA4'),
                         scale=0.35, color='#ABA79F', amount=0.25)
    # same marble as the drum; muted, worn paint as tints (not flat fills)
    rel_mats = (marble,
                tint('ReliefGround', '#BCC2C4', '#D2CEC4'),
                tint('PaintRed', '#D9BBAA', '#E2D6C8'),
                tint('PaintBlue', '#BEC6CA', '#DAD6CC'),
                tint('PaintOchre', '#DCCCA4', '#E4DCC8'),
                tint('PaintBorder', '#BC8C78', '#CDAA98'),
                tint('PaintHair', '#7E5A48', '#8E6A58'))
    S['rel_mats'] = rel_mats
    drums = [drum_obj('Drum%d' % i, rel_mats, 100 + i) for i in range(3)]
    peds = [pedestal_obj('Pedestal%d' % i, rel_mats, 200 + i) for i in range(2)]
    # corner capital: volutes on both outer faces (the two-faced capital crossed with its 90 deg copy)
    c2 = cap_ob.copy(); c2.data = cap_ob.data; W.link(c2); c2.rotation_euler = (0, 0, math.pi / 2)
    c1 = cap_ob.copy(); c1.data = cap_ob.data; W.link(c1)
    bpy.context.view_layer.update()
    cap_corner = W.join([c1, c2], 'CapitalCorner')
    col_A = assemble('ColA', [(base_ob, 0), (sh_full, BASE_H), (cap_ob, BASE_H + SHAFT_H)])
    col_Ak = assemble('ColAcorner', [(base_ob, 0), (sh_full, BASE_H), (cap_corner, BASE_H + SHAFT_H)])
    col_B = [assemble('ColB%d' % i, [(base_ob, 0), (drums[i], BASE_H), (sh_drum, BASE_H + DRUM_H), (cap_ob, BASE_H + SHAFT_H)]) for i in range(3)]
    col_C = [assemble('ColC%d' % i, [(peds[i], 0), (base_np, PED_H), (drums[(i + 1) % 3], PED_H + 1.0),
                                     (sh_ped, PED_H + 1.0 + DRUM_H), (cap_ob, BASE_H + SHAFT_H)]) for i in range(2)]
    # r5 (history review, BM 1206): the hero ground-level drum of the shot-4 dolly (second front row, the
    # column right of centre at mid-dolly, ~15 m from the camera) carries the composition that opens with
    # Hermes (petasos, kerykeion) followed by Alcestis and Thanatos, turned on its own axis so that Hermes
    # faces the camera at mid-dolly (the pedestal drums of the outer row are cut by the top edge there)
    hx, hy = XS[1], FRONT_Y[3]
    face = math.atan2(-14.5 - hy, -62.1 - hx)
    hermes_a = random.Random(102).uniform(0, 2 * math.pi * DRUM_R) / DRUM_R      # Drum2 = DRUM_SETS[102 % 3 = 0]
    col_Ch = assemble('ColBhermes', [(base_ob, 0), (drums[2], BASE_H, face - math.pi / 2 - hermes_a),
                                     (sh_drum, BASE_H + DRUM_H), (cap_ob, BASE_H + SHAFT_H)])
    col_Ck = assemble('ColCcorner', [(peds[0], 0), (base_np, PED_H), (drums[2], PED_H + 1.0),
                                     (sh_ped, PED_H + 1.0 + DRUM_H), (cap_corner, BASE_H + SHAFT_H)])
    for o in [cap_ob, cap_corner, base_ob, base_np, sh_full, sh_drum, sh_ped] + drums + peds:
        W.hide_template(o)
    for o in [col_A, col_Ak, col_Ck, col_Ch] + col_B + col_C:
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
        corner = abs(abs(y) - Y_OUT) < 0.01 and (abs(x - XS[0]) < 0.01 or abs(x - XS[20]) < 0.01)
        if abs(x - XS[0]) < 0.01:
            src = col_Ck if corner else col_C[rnd.randint(0, 1)]
        elif k in caelatae:
            src = col_B[rnd.randint(0, 2)]
            if abs(x - hx) < 0.01 and abs(y - hy) < 0.01:
                src = col_Ch; rot = math.pi / 2
        else:
            src = col_Ak if corner else col_A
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
    def slab(bm_, cz, hx, hy, h, mi=0):
        """Horizontal slab over the whole temple, open above the hypaethral sekos court."""
        hx0, hx1, hw = SEKOS_X0, SEKOS_X1, WALL_IN
        bm_box(bm_, ((-hx + hx0) / 2, 0, cz), (hx0 + hx, 2 * hy, h), mi)
        bm_box(bm_, ((hx + hx1) / 2, 0, cz), (hx - hx1, 2 * hy, h), mi)
        for sd in (-1, 1):
            bm_box(bm_, ((hx0 + hx1) / 2, sd * (hw + hy) / 2, cz), (hx1 - hx0, hy - hw, h), mi)
    bm = bmesh.new()
    slab(bm, GZ + 0.12, ox + 0.5, oy + 0.5, 0.24)
    slab(bm, GZ + 0.24 + 0.27, gx, gy, 0.54)
    new_obj('Geison', bm, [marble])
    bm = bmesh.new()
    slab(bm, GZ + 0.78 + 0.03, gx + 0.05, gy + 0.05, 0.06)
    new_obj('GeisonFillet', bm, [blue])
    SZ = GZ + 0.84
    bm = bmesh.new()
    for side in (-1, 1):
        bm_box(bm, (0, side * (gy - 0.12), SZ + SIMA_H / 2), (2 * gx, 0.24, SIMA_H))
    slab(bm, SZ + 0.08, gx, gy, 0.16)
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
        # moulded frame of the tympanum (horizontal + raking), painted egg-and-dart strip
        zb = GZ + 0.78
        W.box('TympFrame', (0.4, 2 * hw, 0.22), (xf + side * 0.12, 0, zb + 0.11), marble)
        W.box('TympFrameP', (0.42, 2 * hw, 0.06), (xf + side * 0.13, 0, zb + 0.25), red)
        for s_ in (-1, 1):
            Lr = hw / math.cos(PITCH)
            W.box('TympRake', (0.4, Lr, 0.24), (xf + side * 0.12, s_ * hw / 2, zb + hw * tanp / 2 - 0.2), marble,
                  rot=(-s_ * PITCH, 0, 0))
            W.box('TympRakeP', (0.42, Lr, 0.06), (xf + side * 0.13, s_ * hw / 2, zb + hw * tanp / 2 - 0.36), red,
                  rot=(-s_ * PITCH, 0, 0))
        if side < 0 and 'rel_mats' in S:
            # aedicula round the central opening: pilasters, entablature, small pediment
            z0 = GZ + 0.95; hh = 4.0
            for s_ in (-1, 1):
                W.box('AedPilaster', (0.34, 0.42, hh + 0.2), (xf + side * 0.2, s_ * 2.35, z0 + hh / 2), marble)
                W.box('AedCapital', (0.42, 0.58, 0.22), (xf + side * 0.22, s_ * 2.35, z0 + hh + 0.3), gold)
            W.box('AedEnt', (0.44, 5.4, 0.42), (xf + side * 0.22, 0, z0 + hh + 0.62), marble)
            W.box('AedEntP', (0.46, 5.4, 0.08), (xf + side * 0.23, 0, z0 + hh + 0.5), blue)
            za = z0 + hh + 0.83
            xa_ = xf + side * 0.44
            v = [(xf, -2.9, za), (xf, 2.9, za), (xf, 0, za + 0.75), (xa_, -2.9, za), (xa_, 2.9, za), (xa_, 0, za + 0.75)]
            quad_mesh('AedPediment', v, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], marble)
            # sculpted figures between the openings (draped deities / attendants in high relief)
            nrm = (float(side), 0.0, 0.0)
            for (yc, wdt, figs) in [(-5.0, 4.4, [(-1.0, 'female', 0.6), (1.0, 'draped', -0.8)]),
                                    (5.0, 4.4, [(-1.0, 'draped', 0.8), (1.0, 'veiled', -0.5)]),
                                    (-12.0, 3.4, [(0.0, 'female', 0.9)]), (12.0, 3.4, [(0.0, 'draped', -0.9)])]:
                zt = zb + (hw - abs(yc) - wdt / 2) * tanp - 0.45
                fh = min(2.7, zt - (z0 - 0.05) - 0.1)
                ff = [(du, 0.0, k, fc, fh / 1.65, MANTLES[i % 3], 900 + i + int(yc))
                      for i, (du, k, fc) in enumerate(figs)]
                plane_relief('TympRelief', (xf + side * 0.03, yc, z0 - 0.05), nrm, wdt, fh + 0.1, ff, S['rel_mats'],
                             cell=0.022, depth=1.4, fillet=0.06)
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
    # r5: render-hidden proxies of the west front for motion_check (bounding boxes of the real pediment
    # meshes are 6 m-deep prisms whose corners over-state the apex height in oblique views)
    for nm, (cx_, cy_, cz0, cz1) in (('WFApex', (-gx, 0.0, ridge_z - 0.5, ridge_z + 2.5)),      # apex acroterion top
                                     ('WFCornerN', (-gx, gy, 0.0, EAVE + 0.9)),
                                     ('WFCornerS', (-gx, -gy, 0.0, EAVE + 0.9))):
        pr = W.box(nm, (0.3, 0.6, cz1 - cz0), (cx_, cy_, (cz0 + cz1) / 2), marble)
        pr.hide_render = True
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
    # r3: 0.6 m marble fascia (sima strip) round the hypaethral opening, so its edges read as thick roof, not
    # knife-edged tile sheets; long sides over the sekos walls, short sides following the 14 deg slope
    def zr(yy):
        return EAVE + (gy - abs(yy)) * tanp
    for s in (-1, 1):
        yy = s * (WALL_IN - 0.12)
        W.box('OpeningFascia', (SEKOS_X1 - SEKOS_X0 + 0.5, 0.25, 0.8), ((SEKOS_X0 + SEKOS_X1) / 2, yy, zr(WALL_IN) - 0.2), marble)
    for xx in (SEKOS_X0 + 0.12, SEKOS_X1 - 0.12):
        vv = []
        for dx in (-0.125, 0.125):
            vv += [(xx + dx, -WALL_IN, zr(WALL_IN) - 0.6), (xx + dx, 0.0, zr(0.0) - 0.6),
                   (xx + dx, WALL_IN, zr(WALL_IN) - 0.6), (xx + dx, WALL_IN, zr(WALL_IN) + 0.2),
                   (xx + dx, 0.0, zr(0.0) + 0.2), (xx + dx, -WALL_IN, zr(WALL_IN) + 0.2)]
        ff = [(0, 1, 4, 5), (1, 2, 3, 4), (6, 11, 10, 7), (7, 10, 9, 8),
              (0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 10, 4), (4, 10, 11, 5), (5, 11, 6, 0)]
        quad_mesh('OpeningFascia', vv, ff, marble)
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

    # r5: bounce under the west pteron ceiling for the end of shot 5 (the coffers at the top edge sat at 0-10):
    # a camera-invisible 3500 K area light, 20 x 6 m, facing up between the double front rows (r4 light review)
    ld = bpy.data.lights.new('PteronBounce', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 20.0; ld.size_y = 6.0
    ld.energy = 1500.0; ld.color = W.blackbody_rgb(3500)
    pb = bpy.data.objects.new('PteronBounce', ld); W.link(pb)
    pb.location = (-46.0, -6.5, Z0 + 9.0); pb.rotation_euler = (math.pi, 0, 0)
    pb.visible_camera = False; pb.visible_glossy = False
    pb.hide_render = True
    S['pteron_bounce'] = pb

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
        d.rotation_euler = (0, 0, s * math.radians(-5))            # opened ~85 deg: broad sun shaft
        d.location = (SEKOS_X0 + 0.8 + math.sin(math.radians(85)) * lw / 2, s * (3.2 - math.cos(math.radians(85)) * lw / 2), Z0 + 6.5)
    # sekos floor (darker, the open court)
    W.box('SekosFloor', (SEKOS_X1 - SEKOS_X0, 2 * WALL_IN, 0.04), ((SEKOS_X0 + SEKOS_X1) / 2, 0, Z0 + 0.02),
          W.mat('CourtFloor', '#CFC6B4', rough=0.55, var=0.12, var_scale=0.3, courses=dict(h=1e6, w=0, depth=0)))

    # ---------------- naiskos & cult statue ----------------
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
    sx0, sz0 = SX0, SZ0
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
    # scale the image to ~2.9 m (the size of the Roman marble copies, e.g. the 'Great Artemis' in Selcuk) so it
    # holds its own inside the 6.4 m naiskos instead of reading as a doll in the 18 m-high court
    srig = bpy.data.objects.new('StatueRig', None); W.link(srig); srig.location = (sx0, 0, sb)
    srig.scale = (STAT_S,) * 3
    for nm in ('Artemis', 'ArtemisArms', 'Fillets', 'ArtemisGold'):
        o = bpy.data.objects[nm]; o.parent = srig; o.location = (0, 0, 0)
    # warm lamp directly before the statue to model it
    ld = bpy.data.lights.new('StatueKey', 'POINT'); ld.energy = 320; ld.color = W.blackbody_rgb(2200); ld.shadow_soft_size = 0.25
    lo = bpy.data.objects.new('StatueKey', ld); W.link(lo); lo.location = (sx0 - 2.4, -0.4, sb + 3.6)   # frontal-high
    # warm reflector card before the statue: invisible to camera/diffuse, seen only in glossy (gold highlights)
    card = W.box('GoldReflector', (0.05, 3.0, 3.5), (sx0 - 3.2, 0.8, sb + 2.0), W.mat_emission('ReflectorCard', '#FFE6C0', 10.0))
    card.visible_camera = False; card.visible_diffuse = False; card.visible_shadow = False
    card.visible_transmission = False; card.visible_volume_scatter = False
    # deer flanking the goddess (small, gilded-bronze statuettes)
    for s in (-1, 1):
        W.box('DeerBase', (1.0, 0.5, 1.1), (sx0 - 0.1, s * 0.95, sz0 + 0.55), marble)
    # lampstands: bronze, UNLIT (daylight cult; burning torches in the open court were anachronistic dressing)
    for (lx, ly) in [(NX - 4.5, -2.6), (NX - 4.5, 2.6), (NX - 10, -6), (NX - 10, 6)]:
        bm = bmesh.new()
        W._tube(bm, [(0, 0, 0), (0, 0, 1.9)], [0.04, 0.03], 6)
        bmesh.ops.create_cone(bm, segments=12, radius1=0.08, radius2=0.25, depth=0.15, cap_ends=True, matrix=Matrix.Translation((0, 0, 1.95)))
        st = new_obj('LampStand', bm, [bronze]); st.location = (lx, ly, Z0)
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
    ld.energy = 60000; ld.color = W.blackbody_rgb(7000)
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
    scv = (0.36, 0.36, sc)      # r3: x/y thickened 1.5x -> ~1:9 stoa proportions instead of ~1:14
    for i in range(9):
        x = ax0 + 1.3 + i * 2.75
        for s in (-1, 1):
            W.instance(col_A, (x, s * 19.3, 2.7), (0, 0, 0), scv, acol)
    for j in range(13):
        y = -17.0 + j * 2.83
        W.instance(col_A, (ax1 - 0.7, y, 2.7), (0, 0, math.pi / 2), scv, acol)
    hc = 2.7 + COL_H * sc
    # r4: a 0.12 m abacus slab under the architrave and a 0.1 m plinth under each post
    bm = bmesh.new()
    posts = [(ax0 + 1.3 + i * 2.75, s * 19.3) for i in range(9) for s in (-1, 1)]
    posts += [(ax1 - 0.7, -17.0 + j * 2.83) for j in range(13)]
    for (px, py) in posts:
        bm_box(bm, (px, py, hc - 0.06), (0.86, 0.86, 0.12))
        bm_box(bm, (px, py, 2.7 + 0.05), (0.86, 0.86, 0.1))
    new_obj('AltarPostSlabs', bm, [marble])
    bm = bmesh.new()
    for s in (-1, 1):
        bm_box(bm, (ALTAR_X, s * 18.6, hc + 0.3), (25.4, 3.2, 0.6))
    bm_box(bm, (ax1 - 1.4, 0, hc + 0.3), (3.2, 40.4, 0.6))
    new_obj('AltarCourtEnt', bm, [marble])
    # solid lean-to roof wedges (closed gable ends; the wings interpenetrate at the corners: no voids)
    def wedge(name, tri, x0, x1, axis):
        bm_ = bmesh.new()
        vs = []
        for xx in (x0, x1):
            for (a_, z_) in tri:
                vs.append(bm_.verts.new((xx, a_, z_) if axis == 'x' else (a_, xx, z_)))
        bm_.faces.new((vs[0], vs[1], vs[2])); bm_.faces.new((vs[3], vs[5], vs[4]))
        for i_ in range(3):
            j_ = (i_ + 1) % 3
            bm_.faces.new((vs[i_], vs[3 + i_], vs[3 + j_], vs[j_]))
        bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
        return new_obj(name, bm_, [rooftile_m])
    z0r, z1r = hc + 0.6, hc + 0.6 + 3.2 * 0.35
    for s in (-1, 1):
        wedge('AltarRoof', [(s * 20.2, z0r), (s * 17.0, z1r), (s * 17.0, z0r)], ax0 - 0.4, ax1 + 0.2, 'x')
    wedge('AltarRoofE', [(ax1 + 0.2, z0r), (ax1 - 3.0, z0r + 1.1), (ax1 - 3.0, z0r)], -20.2, 20.2, 'y')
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
    W.box('Embers', (3.0, 1.8, 0.15), (ALTAR_X + 2.2, 0, 2.85), W.mat_emission('Embers', '#C8400E', 2.0))
    W.flame_tongues('AltarFire', (ALTAR_X + 2.2, 0, 2.86), 9, h=(1.0, 2.0), r=(0.3, 0.55), mat=flame, seed=3,
                    spread=(1.25, 0.65))
    W.flame_tongues('AltarFireCore', (ALTAR_X + 2.2, 0, 2.86), 3, h=(1.5, 2.3), r=(0.22, 0.34), mat=flame_core, seed=5,
                    spread=(0.5, 0.25))
    ld = bpy.data.lights.new('AltarFireL', 'POINT'); ld.energy = 6000; ld.color = W.blackbody_rgb(1900); ld.shadow_soft_size = 1.0
    lo = bpy.data.objects.new('AltarFireL', ld); W.link(lo); lo.location = (ALTAR_X + 2.2, 0, 4.2)
    S['fire_light'] = ld
    # r5: a 2000 K point at the base of the flames (inside the tongues, just above the embers) so the altar
    # table, the priests and the robes facing the fire pick up a warm lift (r4 light review); point lights
    # are not seen by the camera
    ld = bpy.data.lights.new('AltarFireBase', 'POINT'); ld.energy = 150; ld.color = W.blackbody_rgb(2000)
    ld.shadow_soft_size = 0.6
    lo = bpy.data.objects.new('AltarFireBase', ld); W.link(lo); lo.location = (ALTAR_X + 2.2, 0, 3.3)
    S['fire_base'] = ld

    # sacred way from the city (SW) to the altar court: packed earth with stone edging
    W.box('SacredWay', (260, 9, 0.12), (ALTAR_X - 12.5 - 130, 4.0, 0.12), W.mat('Road', '#BCA884', 0.85, var=0.12, var_scale=0.2))

    # ---------------- vegetation ----------------
    veg = W.coll('Vegetation')
    # r6: toolkit pass-6 reed panicles: 10-14 thin drooping alpha fronds per panicle (tk_ReedPlumeF), only on
    # culms in the top 20 % of the height range (r5 nature: single translucent cards floating through the whole
    # bed like moths). The r5 scene plume material and the plume_mat=None workaround are gone; plume=False now
    # works. One of the four bed templates is in flower, so the beds still read mostly as green leaf.
    reed_beds = [W.make_reeds('ReedBed%d' % i, n=380, radius=7.5, height=2.9, mat=reed_m, seed=50 + i,
                              plume=(i == 0)) for i in range(4)]
    reeds = [W.make_reeds('Reeds%d' % i, n=120, radius=2.4, height=2.8, mat=reed_m, seed=55 + i)
             for i in range(3)]
    # r6: white-poplar bark darkened #A8A294 -> #8C8A80 (r5 nature: pale bare trunks under the crowns, 'savanna')
    pale_bark = W.mat('PaleBark', '#8C8A80', 0.85, bump=0.25, bump_scale=10, var=0.15, var_scale=3, var_color='#6E685C')
    pine_leaf = W.mat_leaf('PineNeedle', '#3E4E2A', 0.25, var_color='#56623A')
    maquis_leaf = W.mat_leaf('Maquis', '#4A5A30', 0.25, var_color='#66703E')
    # r4: open lobed crowns (scaffold limbs, sky gaps) instead of one round lollipop per tree
    # r5: built 1/0.85 tall, then the trunk below the toolkit's branch point (0.45 H) is shortened so the
    # scaffold limbs fork at 0.3 H and the crown starts lower (r4 nature: 'balls on long pale poles')
    planes = []
    for i in range(2):
        h_ = random.uniform(15, 19) / 0.85
        t_ = W.make_tree('Plane%d' % i, height=h_, crown_r=7.0, kind='broadleaf', seed=20 + i,
                         mats=(bark, plane_leaf), trunk_r=0.55, clumps=18, crown='lobed', leaf_shape='lobed')
        lower_fork(t_, h_, 0.45, 0.3)
        planes.append(t_)
    wpop = []
    for i in range(2):          # r5: fork lowered from 0.3 H to 0.2 H as for the planes
        h_ = random.uniform(16, 20) / 0.9
        t_ = W.make_tree('WhitePoplar%d' % i, height=h_, crown_r=5.5, kind='white_poplar', seed=30 + i,
                         mats=(pale_bark, poplar_leaf), trunk_r=0.4, crown='lobed')
        lower_fork(t_, h_, 0.3, 0.2)
        wpop.append(t_)
    # r5: multistem willows (Salix) in clumps along the water margins break up the even tree spacing
    willow_leaf = W.mat_leaf('WillowLeaf', '#7E8A5A', 0.35, var_color='#94A06A', under_color='#B4BCA4')
    willows = [W.make_tree('Willow%d' % i, height=6.5 + 1.2 * i, crown_r=3.6, kind='multistem', seed=110 + i,
                           mats=(bark, willow_leaf), trunk_r=0.22, crown='lobed') for i in range(2)]
    cypr = [W.make_tree('Cypress%d' % i, height=random.uniform(12, 16), crown_r=2.2, kind='cypress', seed=40 + i,
                        mats=(bark, cypress_leaf), trunk_r=0.25) for i in range(2)]
    olives = [W.make_tree('Olive%d' % i, height=6, crown_r=3.2, kind='olive', seed=60 + i, mats=(bark, olive_leaf),
                          card_density=0.5) for i in range(2)]
    # r4: shrubby tamarisk as in film 07: low multistem, wider than tall (3.6 m x 4 m), feathery grey-green
    tamar = [W.make_tree('Tamarisk%d' % i, height=3.6, crown_r=2.0 + 0.3 * i, kind='tamarisk', seed=70 + i,
                         crown_flat=0.95, mats=(bark, tamarisk_leaf), trunk_r=0.12) for i in range(3)]
    pines = [W.make_tree('Pine%d' % i, height=random.uniform(11, 15), crown_r=5.0, kind='pine', seed=80 + i,
                         mats=(bark, pine_leaf), card_density=0.4) for i in range(2)]
    spine = [W.make_tree('StonePine', height=14, crown_r=6.5, kind='stone_pine', seed=85, mats=(bark, pine_leaf), card_density=0.4)]
    maquis = [W.make_tree('Maquis%d' % i, height=3.0, crown_r=2.2, kind='multistem', seed=90 + i, mats=(bark, maquis_leaf),
                          card_density=0.3) for i in range(2)]
    for o in reed_beds + reeds + planes + wpop + willows + cypr + olives + tamar + pines + spine + maquis:
        W.hide_template(o)
    sanct = [((-175.0, -60.0), (95.0, 60.0))]          # temple, temenos, altar court: never planted

    def wet_edge(rnd):
        for _ in range(60):
            x = rnd.uniform(-2600, 1800); y = rnd.uniform(-1500, 1600)
            if abs(x + 40) < 200 and abs(y) < 120:
                continue
            z = hz(x, y)
            if WL - 0.35 < z < WL + 0.45:
                return x, y
        return 40000, 40000
    # reed beds: clustered thickets along the water's edge (Phragmites belts)
    W.scatter(reed_beds, 2500, wet_edge, height_fn, seed=4, scale=(0.8, 1.3), collection=veg, mode='cluster',
              cluster_n=160, cluster_sigma=18.0, exclude_bboxes=sanct)

    def damp(rnd):
        for _ in range(60):
            x = rnd.uniform(-2400, 1800); y = rnd.uniform(-1500, 1600)
            if abs(x + 40) < 230 and abs(y) < 140:
                continue
            z = hz(x, y)
            if WL + 0.35 < z < WL + 1.3:
                return x, y
        return 40000, 40000
    def delta(rnd):     # r4: the whole low delta floor (the damp band alone was too narrow to show)
        for _ in range(60):
            x = rnd.uniform(-2400, 1800); y = rnd.uniform(-1500, 1600)
            if abs(x + 40) < 230 and abs(y) < 140:
                continue
            z = hz(x, y)
            if WL + 0.35 < z < 2.5:
                return x, y
        return 40000, 40000
    # tamarisk thickets (~65 % of the delta trees, tight clusters) and riparian belts of white poplar / plane,
    # heights varied +-35 %
    W.scatter(tamar, 3000, delta, height_fn, seed=5, scale=(0.8, 1.25), collection=veg, mode='cluster', cluster_sigma=12.0,
              exclude_bboxes=sanct)
    # r6: toolkit clustered scatter: tight clumps of 2-5 trees (within ~4 m) with open gaps between them, 12 %
    # loose singles, smaller trees at the clump edge (r5 nature: single trees ~25 m apart on open grass read
    # as an East African savanna in 1/0177)
    W.scatter_clustered(wpop * 2 + planes, 1600, delta, height_fn, seed=7, min_dist=3.2, cluster_r=(3.5, 6.0),
                        n_clusters=420, cluster_gap=14.0, singles=0.12, scale=(0.65, 1.35), edge_shrink=0.25,
                        collection=veg, exclude_bboxes=sanct)
    W.scatter(willows, 400, wet_edge, height_fn, seed=17, scale=(0.75, 1.3), collection=veg, mode='cluster',
              cluster_sigma=10.0, exclude_bboxes=sanct)

    # r6: pool margins in the shot-1 end view (r5 nature: 'clean pale ellipses with no margin vegetation'):
    # a 1.5-3 m ring of leaf-only reeds and rush tufts round every pool in the frustum, broken over ~30 % of
    # the perimeter by a low-frequency noise, plus willow clumps on the outer margin (3-9 m from the water)
    margin_reeds = [W.make_reeds('MarginReed%d' % i, n=60, radius=1.3, height=2.5, mat=reed_m, seed=150 + i,
                                 plume=False) for i in range(2)]
    for o in margin_reeds:
        W.hide_template(o)
    C1 = (-1209.0, -361.0); az1 = math.atan2(71.7 - C1[1], -62.1 - C1[0])
    gx, gy = np.meshgrid(np.arange(-1300.0, 0.0, 1.0), np.arange(-700.0, 400.0, 1.0))
    gz = height_fn(gx, gy)
    da = np.arctan2(gy - C1[1], gx - C1[0]) - az1
    gr = np.hypot(gx - C1[0], gy - C1[1])
    infr = (np.abs(da) < math.radians(14.0)) & (gr > 150) & (gr < 1200)
    # never in shot 2: the hero pool (HERO) is inside this frustum, and the shot-2 pan (from 23 deg left of the
    # facade onto it) looks east over the meadow; keep 90 m round the hero bed and that whole view cone clear
    hb = math.atan2(0.0 - HERO[1], -30.0 - HERO[0])
    dh = np.arctan2(gy - HERO[1], gx - HERO[0]) - hb
    dh = np.arctan2(np.sin(dh), np.cos(dh))
    infr &= (np.hypot(gx - HERO[0], gy - HERO[1]) > 90.0) & ~((dh > math.radians(-20)) & (dh < math.radians(45)))
    wat = gz < WL

    def dil(m, k):
        o_ = m.copy()
        for _ in range(k):
            o_ = o_ | np.roll(o_, 1, 0) | np.roll(o_, -1, 0) | np.roll(o_, 1, 1) | np.roll(o_, -1, 1)
        return o_
    brk = W.fbm(gx, gy, 0.07, 2, seed=11) > np.quantile(W.fbm(gx[::7, ::7], gy[::7, ::7], 0.07, 2, seed=11), 0.3)
    ring = dil(wat, 3) & ~dil(wat, 0) & infr & brk
    outer = dil(wat, 9) & ~dil(wat, 3) & infr
    rr_ = np.random.default_rng(14)
    iy, ix = np.nonzero(ring)
    pick = rr_.random(len(ix)) < 0.22
    for x_, y_ in zip(gx[iy[pick], ix[pick]], gy[iy[pick], ix[pick]]):
        x_ += rr_.uniform(-0.5, 0.5); y_ += rr_.uniform(-0.5, 0.5)
        W.instance(margin_reeds[int(rr_.integers(2))], (x_, y_, max(WL, hz(x_, y_)) - 0.1),
                   (0, 0, rr_.uniform(0, 6.3)), rr_.uniform(0.7, 1.15), veg)
    rcells = list(zip(gx[iy, ix], gy[iy, ix]))
    if rcells:
        W.scatter_herbs(min(900, 3 * len(rcells) // 4 + 50), lambda rnd: rcells[rnd.randrange(len(rcells))],
                        height_fn, seed=15, collection=veg, mode='cluster', cluster_sigma=1.5,
                        kinds=('sedge', 'sedge', 'tuft'), name='RushTuft')
    oy, ox = np.nonzero(outer)
    n_cl = 0
    if len(ox):
        for k in rr_.choice(len(ox), size=min(len(ox), 18), replace=False):
            cx_, cy_ = gx[oy[k], ox[k]], gy[oy[k], ox[k]]
            for j in range(int(rr_.integers(2, 5))):
                a_ = rr_.uniform(0, 6.3); d_ = rr_.uniform(0, 3.5)
                x_, y_ = cx_ + d_ * math.cos(a_), cy_ + d_ * math.sin(a_)
                W.instance(willows[int(rr_.integers(2))], (x_, y_, hz(x_, y_) - 0.1), (0, 0, rr_.uniform(0, 6.3)),
                           rr_.uniform(0.75, 1.2), veg)
            n_cl += 1
    print('POOL MARGINS reeds %d, rush cells %d, willow clumps %d' % (int(pick.sum()), len(rcells), n_cl))

    def hills(rnd):
        for _ in range(60):
            x = rnd.uniform(-3500, 1200); y = rnd.uniform(-3600, 900)
            z = hz(x, y)
            if 10 < z < 300:
                return x, y
        return 40000, 40000
    # maquis and pine on Pion / Koressos / Ayasoluk; olive groves on the lower slopes
    # far hill cover: card-less crowns (every hill is >1 km from every camera), 16k instances
    # (card-less 'pine' is an open skeleton at distance; card-less stone pine and maquis read as dense crowns)
    far = [W.make_tree('MaquisFar%d' % i, height=3.2, crown_r=2.8, kind='multistem', seed=95 + i,
                       mats=(bark, maquis_leaf), far_lod=True, lod_scale=1.3) for i in range(2)]
    far += [W.make_tree('PineFar%d' % i, height=random.uniform(10, 13), crown_r=4.5, kind='stone_pine', seed=97 + i,
                        mats=(bark, pine_leaf), far_lod=True, lod_scale=1.3) for i in range(2)]
    for o in far:
        W.hide_template(o)
    # r7 (r6 nature: the stone pines were scattered evenly over the hills): the far maquis + cypress keep the
    # old cluster scatter (same counts: 8.7k maquis, 1.45k cypress); the stone pines (was 4/11 of 16k = 5.8k
    # in that mix) go into W.scatter_clustered groves (~7 per grove, Poisson-disc, open gaps, 12 % singles)
    W.scatter(far[:2] * 3 + cypr[:1], 10180, hills, height_fn, seed=6, scale=(0.8, 1.4), collection=veg,
              mode='cluster', cluster_sigma=35.0)

    def in_hills(x, y):
        return -3500 < x < 1200 and -3600 < y < 900 and 10 < hz(x, y) < 300
    W.scatter_clustered(far[2:], 5820, hills, height_fn, seed=26, min_dist=7.0, cluster_r=(10.0, 22.0),
                        scale=(0.85, 1.45), edge_shrink=0.2, inside_fn=in_hills, collection=veg)

    def pion(rnd):      # r4: Pion was left bare by the area-weighted hill scatter: give it its own cover
        for _ in range(60):
            x = -950 + rnd.uniform(-700, 700); y = -1250 + rnd.uniform(-520, 520)
            if hz(x, y) > 8:
                return x, y
        return 40000, 40000
    W.scatter(far[:2] * 3, 3750, pion, height_fn, seed=16, scale=(0.8, 1.4), collection=veg,
              mode='cluster', cluster_sigma=25.0)
    W.scatter_clustered(far[2:], 1250, pion, height_fn, seed=36, min_dist=7.0, cluster_r=(10.0, 22.0),
                        scale=(0.85, 1.45), edge_shrink=0.2, collection=veg,
                        inside_fn=lambda x, y: abs(x + 950) < 700 and abs(y + 1250) < 520 and hz(x, y) > 8)

    def low_slopes(rnd):
        for _ in range(60):
            x = rnd.uniform(-2000, 1000); y = rnd.uniform(-2600, 900)
            z = hz(x, y)
            if 2.5 < z < 40:
                return x, y
        return 40000, 40000
    W.scatter(olives, 700, low_slopes, height_fn, seed=8, scale=(0.85, 1.15), collection=veg, mode='rows',
              row_spacing=10.0, row_dir=20.0, row_gap=0.15)
    # sacred grove of planes, white poplars and a few cypresses framing the temenos (N and S sides);
    # nothing within 45 m of the dusk crane path (shot 7)
    rg = random.Random(12)
    dz0, dz1 = Vector((DUSK_C0[0], DUSK_C0[1], 0)), Vector((DUSK_C1[0], DUSK_C1[1], 0))

    def near_dusk(x, y):
        p = Vector((x, y, 0)); d = dz1 - dz0
        t = max(0.0, min(1.0, (p - dz0).dot(d) / d.length_squared))
        return (dz0 + d * t - p).length < 45
    for i in range(52):
        side = rg.choice((-1, 1))
        x = rg.uniform(-200, 150); y = side * rg.uniform(70, 125)
        if near_dusk(x, y):
            continue
        W.instance(rg.choice(planes + wpop + cypr[:1]), (x, y, hz(x, y) - 0.1), (0, 0, rg.uniform(0, 6.3)), rg.uniform(0.85, 1.15), veg)
    # hero reed bed + pool for shot 2 (south-west of the altar); a clear lane toward the temple
    hero = HERO
    hc_ = Vector((hero[0] - 4.0, hero[1] + 1.0, 0))
    hv_ = (Vector((-30.0, 0.0, 0)) - hc_).normalized()
    hp_ = Vector((hv_.y, -hv_.x, 0))
    cone_t = math.tan(math.radians(8.0))     # facade half-width seen from the shot-2 camera is ~6.5 deg
    for i in range(120):
        along = rg.uniform(-6, 30); side = rg.uniform(-14, 14)
        if along > 5 and -3.5 < side < 9:
            continue
        if along > 0.3 and -2.6 < side < 2.2:
            continue
        sc_r = rg.uniform(0.9, 1.4); rz_ = rg.uniform(0, 6.3); tpl = rg.choice(reeds)
        # r3: no clump whose 2.4 m footprint reaches into the facade's view cone from the shot-2 camera
        # (defocused stems crossed the centre columns after the rack focus)
        lat = side - HERO_SIDE
        if along > -0.5 and abs(lat) - 2.4 * sc_r < max(0.0, along) * cone_t + 0.4:
            continue
        pp = hc_ + hv_ * along + hp_ * side
        x, y = pp.x, pp.y
        W.instance(tpl, (x, y, max(WL, hz(x, y)) - 0.15), (0, 0, rz_), sc_r, veg)
    # the clump shot 2 opens on, sharp at ~6.5 m, 23 deg left of the facade axis (outside its view cone):
    # the camera pans right off it onto the temple while racking focus
    cam2 = hc_ + hp_ * HERO_SIDE
    for k, (al, la, sc_r) in enumerate(((6.0, -2.6, 0.55), (9.5, -5.2, 0.7))):
        pp = cam2 + hv_ * al + hp_ * la
        W.instance(reeds[k], (pp.x, pp.y, max(WL, hz(pp.x, pp.y)) - 0.15), (0, 0, 1.3 * k), sc_r, veg)
        if k == 0:
            S['hero_clump'] = Vector((pp.x, pp.y, 0.0))
    S['hero'] = hero

    # ground cover (grass tufts, herbs) where the cameras are close to the ground
    def hero_meadow(rnd):
        for _ in range(40):
            pp = hc_ + hv_ * rnd.uniform(4, 60) + hp_ * rnd.uniform(-35, 35)
            if hz(pp.x, pp.y) > WL + 0.15:
                return pp.x, pp.y
        return 40000, 40000

    def court_edges(rnd):
        for _ in range(40):
            x = rnd.uniform(-215, -60); y = rnd.uniform(-48, 48)
            if -122 < x < -90 and abs(y) < 22:
                continue
            if abs(y - 4.0) < 6 or (x > -72 and abs(y) < 40):
                continue
            return x, y
        return 40000, 40000
    W.scatter_herbs(500, hero_meadow, height_fn, seed=12, collection=veg, mode='cluster', cluster_sigma=4.0,
                    avoid_fn=lambda x, y: (Vector((x, y, 0)) - hc_).length < 4.0)
    W.scatter_herbs(500, court_edges, height_fn, seed=13, collection=veg, mode='cluster', cluster_sigma=5.0,
                    kinds=('tuft', 'dry', 'dry', 'herb'), name='CourtHerb')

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

    # ---------------- static crowd (baked templates from build_life) ----------------
    ppl = W.coll('Crowd')
    static_tpl = S['static_tpl']
    rs = random.Random(44)
    # crowd round the altar facing it (east), leaving the bull's lane and the pipers' place free
    n_ = 0
    while n_ < 26:
        x = ALTAR_X - 9 + rs.uniform(-3.5, 3.0); y = rs.uniform(-12, 12)
        if -9.8 < y < 0.4:
            continue
        W.instance(rs.choice(static_tpl), (x, y, 0.1), (0, 0, -math.pi / 2 + rs.uniform(-0.4, 0.4)), 1.0, ppl)
        n_ += 1
    # people on the steps / stylobate and in the pronaos
    for i in range(30):
        if i < 18:
            x = -63.0 + rs.uniform(0, 3.5); y = rs.uniform(12, 33)        # north half only: shots 4/5 look south
            tr = (BASE_X - TOP_X) / 2 / (STEP_N - 1)
            k = min(12, max(0, int((x + BASE_X / 2) / tr)))
            z = (k + 1) * STEP_H
            x = -BASE_X / 2 + k * tr + tr / 2
            if k == 12:
                x = -TOP_X / 2 + 0.6
        else:
            x = rs.uniform(-50, -40); y = rs.uniform(-6, 15); z = Z0
        W.instance(rs.choice(static_tpl), (x, y, z), (0, 0, rs.uniform(0, 6.3)), 1.0, ppl)

    # ---------------- render cost ----------------
    # The fog node group mixes an Emission shader into every material, so Cycles would treat every fogged
    # mesh as a mesh light: millions of triangles in the light tree (rebuilt per frame) and light-sampled at
    # every shading point. The fog emission is gated to camera/glossy rays anyway, so exclude it from light
    # sampling; only the real emitters (flames, embers, reflector card) keep it.
    for mt in bpy.data.materials:
        if not mt.name.startswith(('Flame', 'Embers', 'ReflectorCard')):
            mt.cycles.emission_sampling = 'NONE'
        # marble translucency: Burley SSS is far cheaper than random walk and looks the same at sss 0.08
        if mt.node_tree:
            for nd in mt.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED' and nd.inputs['Subsurface Weight'].default_value > 0:
                    nd.subsurface_method = 'BURLEY'

    # ---------------- lighting per shot ----------------
    def cost():
        # one glossy bounce is enough here (no mirror-on-mirror); fewer transparent hops through reed leaves
        sc_ = bpy.context.scene
        S.setdefault('spp', sc_.cycles.samples)              # the quality preset's cap (render_setup)
        for nm in S.pop('hidden_s2', []):                    # shown again after shot 2 (reeds_setup)
            bpy.data.objects[nm].hide_render = False
        sc_.cycles.samples = S['spp']
        sc_.cycles.adaptive_min_samples = max(4, S['spp'] // 4)
        sc_.cycles.glossy_bounces = 1
        sc_.cycles.transparent_max_bounces = 6
        exposure_anim()

    def exposure_anim(keys=None):
        """Drop any exposure keys left by an earlier shot; optionally key exposure over local frames."""
        sc_ = bpy.context.scene
        if sc_.animation_data:
            sc_.animation_data_clear()
        for f, v in (keys or []):
            sc_.view_settings.exposure = v
            sc_.view_settings.keyframe_insert('exposure', frame=f)

    def day(dist=7000, maxf=0.6, start=400):
        cost()
        W.set_sun(SUN_ELEV, SUN_AZ, strength=5.0, kelvin=3700)
        W.S['sky_bg'].inputs['Strength'].default_value = 0.13
        W.set_fog(dist=dist, color='#F2D7A6', strength=0.9, maxf=maxf, start=start)
        S['haze'].hide_render = True
        S['court_fill'].hide_render = True
        S['wall_sun'].hide_render = True
        S['pteron_bounce'].hide_render = True
        S['fire_light'].energy = 5000
        S['flame_emit'].inputs['Strength'].default_value = 1.2
        S['flame_hot_emit'].inputs['Strength'].default_value = 30.0
        S['flame_core_emit'].inputs['Strength'].default_value = 2.0
        S['flame_core_hot'].inputs['Strength'].default_value = 40.0
        S['fire_base'].energy = 150
        for e in S['flame_tips']:
            e.color = W.hexc('#FF8A30')
        bpy.context.scene.view_settings.exposure = 0.0

    def lagoon_setup():
        day(dist=8000, maxf=0.62, start=700)

    def sekos():
        day()
        # the court is open to the sky (hypaethral): real sky + sun light it; the fill lights stay off
        S['haze'].hide_render = True    # true volume: +75 CPU-s/frame for an invisible gain; off
        bpy.context.scene.view_settings.exposure = 0.3

    def shift_keys(cam_name, keys):
        cd = bpy.data.objects[cam_name].data
        for f, v in keys:
            cd.shift_y = v
            cd.keyframe_insert('shift_y', frame=f)

    def drums_setup():
        day()
        shift_keys('Cam_drums', [(1, 0.24), (144, 0.24)])

    def forest_setup():
        day()
        # r4: tilted up from the start (no lens shift); +0.25 EV over the last 80 frames under the pteron ceiling
        # r6: both ramps start at local frame 100 (r5 light: 5.5 % of the top third crushed at 0132 with the
        # fill still off); the bounce reaches ~600 W by frame 140 and 1500 W at 264
        exposure_anim([(100, 0.0), (264, 0.25)])
        pb = S['pteron_bounce']; pb.hide_render = False
        if pb.data.animation_data:
            pb.data.animation_data_clear()
        for f, v in ((1, 0.0), (100, 0.0), (140, 600.0), (264, 1500.0)):
            pb.data.energy = v; pb.data.keyframe_insert('energy', frame=f)

    def reeds_setup():
        day()
        # r6 render cost: the frame is mostly defocused reed stems at f/2.8, which never converge under the
        # adaptive threshold and run to the sample cap. 0.5x samples (final 28 -> 14): after denoising 12 and 18
        # spp differ by MAD 1.8/255 and 12 vs 28 shows no visible difference in the reeds (r6_04/perf1, perf3);
        # ~12.9 CPU-s per sample at final size. cost() restores the cap for the other shots.
        sc_ = bpy.context.scene
        sc_.cycles.samples = max(8, int(round(S['spp'] * 0.5)))
        sc_.cycles.adaptive_min_samples = max(4, sc_.cycles.samples // 4)
        # and hide the vegetation and houses behind and beside the camera: more than 75 deg off the middle of
        # the pan and more than 250 m away (the low west sun is behind this camera, so nearer trees stay for
        # their long shadows across the meadow); cost() shows them again
        mid = 0.5 * (a0 + a1); hid = []
        for cn in ('Vegetation', 'Town'):
            for o in bpy.data.collections[cn].all_objects:
                if o.hide_render:
                    continue
                dx, dy = o.location.x - c0.x, o.location.y - c0.y
                if dx * dx + dy * dy > 250.0 ** 2:
                    da_ = math.atan2(math.sin(math.atan2(dy, dx) - mid), math.cos(math.atan2(dy, dx) - mid))
                    if abs(da_) > math.radians(75):
                        o.hide_render = True; hid.append(o.name)
        S['hidden_s2'] = hid
        print('reeds_setup: %d objects hidden behind the camera, %d spp' % (len(hid), sc_.cycles.samples))
        # r4: +0.4 EV on the backlit reed wall at the opening, easing back to 0 as the pan reaches the facade
        exposure_anim([(1, 0.4), (40, 0.4), (80, 0.0)])

    def dusk():
        cost()
        W.set_sun(2.2, 264.0, strength=2.6, kelvin=2500)
        W.S['sky_bg'].inputs['Strength'].default_value = 0.108      # r4: +20 % sky light lifts the shadowed plain
        W.set_fog(dist=5000, color='#C98E6A', strength=0.6, maxf=0.75, start=300)
        S['haze'].hide_render = True
        S['court_fill'].hide_render = True
        S['wall_sun'].hide_render = True
        S['pteron_bounce'].hide_render = True
        S['fire_light'].energy = 4000
        # r6: tested 0.9 / 1.6 / 2.4 against sunlit marble at dusk (r6_04/ftd_*): higher body strength only
        # washes the tongues toward white under AgX; 0.9 keeps them the most saturated orange
        # r7 (r6 light: the dusk core 20-26 clipped to a flat white bar, the 0.9 body was near-invisible): hot
        # cores down to 5 / 7, bodies 1.2 / 1.8, tips #FF7A20, 2000 K base point 150 -> 800 W. Tested at 7/0108
        # (r7_04/fire_variants.png) against the review's 8 / 2.2 / 600 W and 6 / 1.5: this set has the fewest
        # clipped pixels (27 vs 47), shaped orange tongues over a white-yellow base and the warmest altar top
        S['flame_emit'].inputs['Strength'].default_value = 1.2
        S['flame_hot_emit'].inputs['Strength'].default_value = 5.0
        S['flame_core_emit'].inputs['Strength'].default_value = 1.8
        S['flame_core_hot'].inputs['Strength'].default_value = 7.0
        S['fire_base'].energy = 800
        for e in S['flame_tips']:
            e.color = W.hexc('#FF7A20')
        bpy.context.scene.view_settings.exposure = 0.6       # r3 +0.3 EV, r4 +0.15 EV more: the plain stayed ~55

    # ---------------- shots (60 s: 8 / 7 / 10 / 6 / 11 / 9 / 9) ----------------
    REED_LENS = 80      # r5: 85 -> 80 mm so the apex acroterion clears the top edge at the end of shot 2
    hcx, hcy = hero[0] - 4.0, hero[1] + 1.0
    hcz = max(WL, hz(hcx, hcy)) + 1.15
    tdir = (Vector((-30.0, 0.0, 15.0)) - Vector((hcx, hcy, hcz)))
    side_ = Vector((tdir.y, -tdir.x, 0)).normalized() * HERO_SIDE   # stems frame the edges, not the facade
    hcx, hcy = hcx + side_.x, hcy + side_.y
    hcl = S['hero_clump']
    near = Vector((hcl.x, hcl.y, hcz + 0.1))          # open sharp on the left-hand reed clump, then pan + rack
    # pan + rack keys: the view angle eases from the clump to the facade while the focus distance grows
    # geometrically (a straight-line target lerp would whip-pan in the first few frames)
    far_t = Vector((-30.0, 0.0, 17.4))      # r5: 14.5 -> 17.4 (with 80 mm) for headroom over the apex acroterion
    c0 = Vector((hcx, hcy, hcz))
    d0 = near - c0; d1 = far_t - c0
    a0 = math.atan2(d0.y, d0.x); a1 = math.atan2(d1.y, d1.x)
    e0 = math.atan2(d0.z, d0.xy.length); e1 = math.atan2(d1.z, d1.xy.length)
    reed_keys = [(0, c0.to_tuple(), near.to_tuple(), REED_LENS)]
    for tk in (1.8, 2.5, 3.2, 3.9, 4.6, 5.3, 6.0):
        u = (tk - 1.8) / 4.2; u = u * u * (3 - 2 * u)
        aa = a0 + (a1 - a0) * u; ee = e0 + (e1 - e0) * u
        dd = math.exp(math.log(d0.length) + (math.log(d1.length) - math.log(d0.length)) * u)
        cc = c0 + Vector((0.3, 0.1, 0.05)) * (tk / 6.0)
        tg = cc + Vector((math.cos(aa) * math.cos(ee), math.sin(aa) * math.cos(ee), math.sin(ee))) * dd
        reed_keys.append((tk, cc.to_tuple(), tg.to_tuple(), REED_LENS))
    reed_keys.append((7.0, (hcx + 0.35, hcy + 0.12, hcz + 0.05), far_t.to_tuple(), REED_LENS))
    shots = [
        # 1: low over the lagoon past a raft of ducks, egrets crossing; rising toward the distant temple
        # r5: ends at 85 mm with the aim 75 m left of the temple, so it sits on the right third with the hill
        #     (Ayasoluk) as the counterweight left of centre (r4 cinema review)
        W.Shot('lagoon', 0, 8, [(0, (-1640, -500, 4.0), (-40, 0, 14), 40),
                                (8, (-1209, -361, 52), (-62.1, 71.7, 10), 85)], setup=lagoon_setup),
        # 2: reeds, tame deer graze, egrets wade; pan off a sharp reed clump onto the temple, racking focus (80 mm f/2.8; 85 mm before r5)
        W.Shot('reeds', 8, 7, reed_keys, fstop=2.8, setup=reeds_setup),
        # 3: the bull led in to the altar fire; crane up, the swing to the facade completes by t=6.5
        #    r5: ends 15 m further back and 2 m higher, aim pitched to put the apex acroterion at ~0.92 of the
        #    frame height (lowering the target, as suggested, tilts down and pushes the apex further out)
        W.Shot('altar', 15, 10, [(0, (ALTAR_X - 20, 4.0, 2.2), (ALTAR_X, -5.5, 2.6), 28),
                                 (3, (ALTAR_X - 16, 10, 16), (ALTAR_X + 3, 0, 4), 28),
                                 (6.5, (ALTAR_X - 13, 23, 19.5), (-58, 2, 11), 28),
                                 (10, (ALTAR_X - 15, 38, 20), (-60, 0, 16.7), 28)], setup=day),
        # 4: lateral dolly along the sculpted drums and pedestals of the west front
        W.Shot('drums', 25, 6, [(0, (-62.8, -20, 2.4), (-55.5, -14, 2.4), 40),
                                (6, (-61.4, -9, 2.7), (-55.5, 1.5, 2.7), 40)], fstop=5.6, shake=0.005, setup=drums_setup),
        # 5: walking into the forest of columns (between the double front rows), looking UP from the start (16 mm),
        #    tilting up to ~46 deg so it ends on the capital of pronaos column (XS[2], -9.4) in the right third
        W.Shot('forest', 31, 11, [(0, (-58.6, -8.7, Z0 + 1.65), (-20, -8.4, Z0 + 14.0), 16),
                                  (11, (-53.4, -8.3, Z0 + 1.7), (-33.1, -3.8, Z0 + 23.3), 16)], shake=0.006, setup=forest_setup),
        # 6: through the great door into the daylit open sekos, the cult statue in its naiskos
        #    r6: 1.5 m lateral drift to the south (r5 cinema: the film's only centred push): the naiskos settles
        #    at x ~0.45 with the near south lampstand right of it and the far one near the right third
        W.Shot('sekos', 42, 9, [(0, (-33.5, -0.6, Z0 + 1.7), (sx0, 0, Z0 + 5.5), 40),
                                (9, (-9.0, -1.9, Z0 + 2.0), (sx0, -1.42, Z0 + 5.6), 40)], shake=0.004, setup=sekos),
        # 7: r5 lateral dolly (~20 m, 35 mm) NW of the altar court at dusk: the fire, seen through the open west
        #    side of the court, slides out from before the facade to the right third while the sunlit west front
        #    settles on the left third (r4 cinema: 04 and 05 both closed on a crane-down onto a centred facade)
        W.Shot('dusk', 51, 9, [(0, DUSK_C0, DUSK_T0, 35),
                               (9, DUSK_C1, DUSK_T1, 35)], setup=dusk),
    ]
    return shots
