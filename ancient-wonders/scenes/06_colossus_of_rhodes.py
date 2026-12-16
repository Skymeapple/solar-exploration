"""06 - The Colossus of Rhodes (Helios by Chares of Lindos), newly finished c. 280 BCE.

Built from research/06_colossus_of_rhodes.md.
Origin = centre of the statue's pedestal footprint, +Y north, +X east.
The statue stands on raised ground in the Helios sanctuary (upper town), ~450 m SW of the
Mandraki (naval) harbour, NOT on/astride a mole. Pose: upright, light contrapposto, feet close
together, himation over the left forearm falling to the base (third support), right hand raised
to shade the eyes, radiate crown of 9 rays. Fresh polished bronze on a 12 m white marble pedestal.
June sunrise: sun azimuth ~60 deg, elevation 0-8 deg.
"""
import math, random
import bmesh
import bpy
import numpy as np
import wonders as W
from wonders import Vector, Matrix, Euler

RENDER = dict(exposure=0.0)

SUN_AZ = 60.0
FACE_AZ = 25.0                 # statue looks NNE over the sea toward Caria
ROT = math.radians(180.0 - FACE_AZ)   # figure front (-Y local) -> compass FACE_AZ
FIG_TOP = 1.80                 # figure-unit height of the top of the head
SCALE = 30.4 / FIG_TOP         # 30.4 m to the top of the head, crown tips ~33 m
ZS = 32.0                      # ground level of the sanctuary terrace
PED_H = 15.0
ZTOP = ZS + PED_H              # top of the pedestal = statue sole level
OFF = Vector((-0.115, 0.045, 0.0))   # centres the footprint (feet + cloak) on the pedestal


# ---------------------------------------------------------------------------
# small geometry helpers
# ---------------------------------------------------------------------------

def ell(bm, c, r, rot=(0, 0, 0), u=18, v=12):
    """Add an ellipsoid (centre c, radii r, euler rot in degrees) to bm."""
    M = (Matrix.Translation(Vector(c)) @
         Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @
         Matrix.Diagonal((r[0], r[1], r[2], 1)))
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=M)


def to_world(p):
    """Statue-local figure units (front -Y) -> world metres."""
    v = (Vector(p) + OFF) * SCALE
    v.rotate(Matrix.Rotation(ROT, 3, 'Z'))
    return Vector((v.x, v.y, v.z + ZTOP))


def local_dir(az_offset_deg, dist, z, elev=0.0):
    """World point at distance dist from the statue axis, at compass angle FACE_AZ+offset."""
    a = math.radians(FACE_AZ + az_offset_deg)
    return (math.sin(a) * dist, math.cos(a) * dist, z)


# ---------------------------------------------------------------------------
# the Colossus
# ---------------------------------------------------------------------------

def _remesh_smooth(ob, voxel, iters, factor=0.8, simple=False):
    rm = ob.modifiers.new('remesh', 'REMESH')
    rm.mode = 'VOXEL'; rm.voxel_size = voxel; rm.adaptivity = 0.0
    try:
        rm.use_smooth_shade = True
    except Exception:
        pass
    if simple:
        sm = ob.modifiers.new('smooth', 'SMOOTH')
        sm.iterations = iters; sm.factor = factor
    else:
        sm = ob.modifiers.new('smooth', 'LAPLACIANSMOOTH')
        sm.iterations = iters; sm.lambda_factor = factor; sm.use_volume_preserve = True
        sm.use_normalized = True
    W.apply_modifiers(ob)
    ob.data.shade_smooth()
    return ob


def _gauss(x, z, cx, cz, sx, sz):
    return math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)


HEAD_C = Vector((0, -0.002, 1.690))
HEAD_R = Vector((0.081, 0.100, 0.1125))


def make_head(bronze):
    """Idealised heroic head (Lysippan/Rhodian coin type): a dense ellipsoid displaced into a straight
    'Greek' nose continuing the line of the forehead, deep-set eyes under a firm brow, full closed lips
    with a level mouth line (calm, serious), broad cheek planes, square jaw and strong chin."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=112, v_segments=84, radius=1.0)
    for v in bm.verts:
        d = v.co.normalized()
        x, y, z = d
        sx = 1.0; sy = 1.0
        if z < 0:                          # jaw: broad and square, back of the jaw pulled in
            t = -z
            sx *= 1 - 0.16 * t ** 2.2
            if y > 0:
                sy *= 1 - 0.45 * t ** 1.3
            else:
                sy *= 1 - 0.06 * t ** 2
        if y < 0:                          # flatter facial plane
            sy *= 1 - 0.14 * max(0.0, -y) ** 3
        p = Vector((x * sx, y * sy, z))
        wf = max(0.0, min(1.0, (-y - 0.22) / 0.40))
        disp = 0.0
        if wf > 0:
            ax = abs(x)
            disp += 0.035 * _gauss(ax, z, 0.30, 0.21, 0.30, 0.06)          # brow ridge (firm, level)
            disp += -0.105 * _gauss(ax, z, 0.33, 0.085, 0.15, 0.065)       # deep eye sockets
            disp += 0.050 * _gauss(ax, z, 0.33, 0.075, 0.085, 0.040)       # eyeballs
            disp += 0.016 * _gauss(ax, z, 0.33, 0.112, 0.10, 0.018)        # upper lids
            # straight nose: the bridge continues the plane of the forehead (no dip)
            if -0.36 < z < 0.30:
                prof = (0.30 - z) / 0.58 if z > -0.28 else max(0.0, 1 - (-0.28 - z) / 0.08)
                wdt = 0.075 + 0.05 * max(0.0, -z)
                disp += 0.27 * prof * math.exp(-(x / wdt) ** 4)
            disp += 0.05 * _gauss(ax, z, 0.12, -0.31, 0.06, 0.05)          # nostril wings
            disp += -0.02 * _gauss(x, z, 0.0, -0.40, 0.05, 0.04)           # philtrum
            disp += 0.055 * _gauss(x, z, 0.0, -0.475, 0.22, 0.045)         # upper lip
            disp += -0.045 * _gauss(x, z, 0.0, -0.530, 0.25, 0.016)        # level mouth line
            disp += -0.025 * _gauss(ax, z, 0.25, -0.545, 0.04, 0.04)       # mouth corners, not upturned
            disp += 0.065 * _gauss(x, z, 0.0, -0.590, 0.19, 0.045)         # full lower lip
            disp += -0.035 * _gauss(x, z, 0.0, -0.675, 0.20, 0.035)        # labiomental groove
            disp += 0.115 * _gauss(x, z, 0.0, -0.830, 0.27, 0.11)          # strong chin
            disp += 0.025 * _gauss(ax, z, 0.56, 0.00, 0.14, 0.10)          # cheekbones
            disp *= wf
        disp += 0.10 * _gauss(abs(x), y, 0.97, 0.05, 0.08, 0.14) * math.exp(-((z + 0.05) / 0.22) ** 2) * (1 if abs(x) > 0.8 else 0)
        p = p + p.normalized() * disp
        v.co = Vector((HEAD_C.x + p.x * HEAD_R.x, HEAD_C.y + p.y * HEAD_R.y, HEAD_C.z + p.z * HEAD_R.z))
    return W.bm_to_obj('ColossusHead', bm, bronze, smooth=True)


def _scalp(d, lift=1.0):
    d = d.normalized()
    return HEAD_C + Vector((0, 0.008, 0.012)) + Vector((d.x * HEAD_R.x * 1.03 * lift, d.y * HEAD_R.y * 1.02 * lift,
                                                        d.z * HEAD_R.z * 0.98 * lift))


def make_hair(bronze):
    """Hair parted at the centre, falling in thick wavy locks to the temples, over the ears and to the
    nape (strands lofted over a scalp cap, fused and lightly smoothed)."""
    bm = bmesh.new()
    rnd = random.Random(6)
    # scalp cap (top and back), leaving the forehead below the hairline free
    ell(bm, HEAD_C + Vector((0, 0.012, 0.018)), (HEAD_R.x * 1.0, HEAD_R.y * 0.99, HEAD_R.z * 0.94), u=36, v=24)
    # side locks: from the parting line (x=0 on top) sweeping down and back over the temples/ears
    for s in (-1, 1):
        for k in range(18):
            yk = -0.80 + k * 0.09                    # position along the parting (front -> back)
            pts = []; rad = []
            n = 14
            for i in range(n + 1):
                u = i / n
                a = 0.10 + u * (1.45 if yk > -0.55 else 1.25)
                wave = 0.07 * math.sin(u * math.pi * 3.0 + k * 0.9)
                yy = yk + 0.25 * u * (1 if yk > -0.6 else 0.6) + wave
                d = Vector((s * math.sin(a), yy, math.cos(a)))
                if d.normalized().z < -0.15 and yy < 0.25:
                    break
                pts.append(_scalp(d, 0.99 + 0.02 * math.sin(u * math.pi)))
                rad.append(0.017 * (1.0 - 0.40 * u) + 0.003 * rnd.random())
            if len(pts) > 2:
                W._tube(bm, pts, rad, 7)
    # locks at the back, falling to the nape
    for k in range(9):
        xk = -0.6 + k * 0.15
        pts = []; rad = []
        for i in range(11):
            u = i / 10
            a = 0.35 + u * 1.6
            d = Vector((xk * (1 - 0.3 * u) + 0.05 * math.sin(u * 9 + k), math.sin(a), math.cos(a)))
            pts.append(_scalp(d, 1.0))
            rad.append(0.018 * (1 - 0.4 * u))
        W._tube(bm, pts, rad, 7)
    # the parting itself: a shallow groove is implied by the two lock fans meeting
    ob = W.bm_to_obj('ColossusHair', bm, bronze, smooth=True)
    return _remesh_smooth(ob, 0.0024, 10, 0.5, simple=True)


def seg_ell(bm, a, b, t, off, rw, rl, rd=None, u=16, v=10):
    """Ellipsoid aligned with segment a->b (a muscle belly): centre at a+(b-a)*t+off,
    length radius rl along the segment, rw across (rd in depth if given)."""
    a = Vector(a); b = Vector(b)
    ax = (b - a).normalized()
    q = ax.to_track_quat('Z', 'Y')
    M = Matrix.Translation(a + (b - a) * t + Vector(off)) @ q.to_matrix().to_4x4() @ \
        Matrix.Diagonal((rw, rd or rw, rl, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=M)


def make_hand_R(bronze):
    """Right hand shading the eyes: flat palm, four slightly curled fingers, thumb (kept crisp,
    not remeshed)."""
    bm = bmesh.new()
    wr = Vector((-0.122, -0.224, 1.726))
    knuck = Vector((-0.040, -0.214, 1.750))
    # palm
    seg_ell(bm, wr, knuck, 0.55, (0, 0, -0.002), 0.036, 0.052, 0.014, u=20, v=12)
    across = Vector((0.12, 0.98, 0.10)).normalized()       # across the knuckles (index -> little)
    fdir = (knuck - wr).normalized()
    for i, (off, L) in enumerate(((-0.024, 0.072), (-0.008, 0.080), (0.008, 0.076), (0.023, 0.062))):
        p0 = knuck + across * off
        pts = [p0, p0 + fdir * L * 0.45 + Vector((0, 0, -0.004)), p0 + fdir * L * 0.8 + Vector((0, 0, -0.012)),
               p0 + fdir * L + Vector((0, 0, -0.022))]
        W._tube(bm, pts, [0.0105, 0.0095, 0.0085, 0.006], 8)
        ell(bm, pts[-1], (0.006, 0.006, 0.006), u=8, v=6)
    tp = [wr + Vector((0.020, -0.018, -0.010)), wr + Vector((0.050, -0.030, -0.016)), wr + Vector((0.080, -0.034, -0.012))]
    W._tube(bm, tp, [0.013, 0.011, 0.008], 8)
    ob = W.bm_to_obj('ColossusHandR', bm, bronze, smooth=True)
    sd = ob.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    return ob


def statue_parts(bronze):
    """Return list of objects (figure units, front -Y, sole at z=0, figure's right = -X)."""
    J = []; R = []; E = []
    idx = {}

    def j(name, p, r):
        idx[name] = len(J); J.append(p); R.append(r)

    def chain(*names):
        for a, b in zip(names[:-1], names[1:]):
            E.append((idx[a], idx[b]))

    # --- torso & neck (spine chain); radii (x=width, y=depth)
    j('pelvis', (0, 0.008, 0.950), (0.140, 0.106))
    j('abd_lo', (0, 0.000, 1.035), (0.134, 0.098))
    j('waist', (0, 0.002, 1.115), (0.134, 0.094))
    j('ribs_lo', (0, 0.002, 1.205), (0.148, 0.102))
    j('chest', (0, 0.010, 1.315), (0.168, 0.102))
    j('chest_up', (0, 0.014, 1.420), (0.176, 0.098))
    j('neck_b', (0, 0.024, 1.505), (0.084, 0.074))
    j('neck', (0, 0.016, 1.565), (0.070, 0.066))
    j('neck_t', (0, 0.012, 1.625), (0.062, 0.062))
    chain('pelvis', 'abd_lo', 'waist', 'ribs_lo', 'chest', 'chest_up', 'neck_b', 'neck', 'neck_t')
    for s, nm in ((-1, 'R'), (1, 'L')):
        j('clav' + nm, (s * 0.105, 0.012, 1.474), (0.058, 0.056))
        j('sh' + nm, (s * 0.206, 0.014, 1.458), (0.064, 0.062))
        E.append((idx['chest_up'], idx['clav' + nm])); chain('clav' + nm, 'sh' + nm)
    # --- right arm raised, hand shading the eyes (figure's right = -X); fingers are a separate mesh
    SH_R = (-0.206, 0.014, 1.458); EL_R = (-0.298, -0.212, 1.598); WR_R = (-0.122, -0.224, 1.726)
    j('uarmR', (-0.256, -0.100, 1.526), (0.056, 0.054))
    j('elbR', EL_R, (0.038, 0.038))
    j('farmR', (-0.240, -0.222, 1.655), (0.048, 0.042))
    j('wrR', WR_R, (0.029, 0.021))
    chain('shR', 'uarmR', 'elbR', 'farmR', 'wrR')
    # --- left arm lowered, forearm forward carrying the himation
    SH_L = (0.206, 0.014, 1.458); EL_L = (0.248, 0.032, 1.168); WR_L = (0.276, -0.165, 1.062)
    j('uarmL', (0.228, 0.024, 1.310), (0.056, 0.056))
    j('elbL', EL_L, (0.039, 0.039))
    j('farmL', (0.260, -0.048, 1.120), (0.048, 0.044))
    j('wrL', WR_L, (0.029, 0.021))
    j('handL', (0.284, -0.226, 1.042), (0.035, 0.016))
    j('fingL', (0.288, -0.270, 1.012), (0.027, 0.012))
    chain('shL', 'uarmL', 'elbL', 'farmL', 'wrL', 'handL', 'fingL')
    # --- legs close together: weight on the right, left knee relaxed a little forward
    legs = {
        'R': [(-0.086, 0.006, 0.925, 0.092), (-0.086, -0.006, 0.760, 0.084), (-0.079, -0.010, 0.600, 0.064),
              (-0.073, -0.014, 0.500, 0.052), (-0.068, 0.004, 0.380, 0.058), (-0.063, 0.016, 0.230, 0.038),
              (-0.060, 0.024, 0.090, 0.029)],
        'L': [(0.086, 0.006, 0.912, 0.092), (0.089, -0.018, 0.745, 0.084), (0.086, -0.032, 0.585, 0.064),
              (0.082, -0.040, 0.488, 0.052), (0.078, -0.020, 0.370, 0.058), (0.074, 0.000, 0.225, 0.038),
              (0.071, 0.012, 0.090, 0.029)],
    }
    for nm, pts in legs.items():
        names = []
        for k, (x, y, z, r) in enumerate(pts):
            n_ = 'leg%s%d' % (nm, k)
            j(n_, (x, y, z), (r, r * 0.98))
            names.append(n_)
        E.append((idx['pelvis'], idx[names[0]]))
        chain(*names)
        ax, ay, _ = pts[-1][:3]
        out = -0.012 if nm == 'R' else 0.022
        j('heel' + nm, (ax, ay + 0.035, 0.032), (0.030, 0.030))
        j('ball' + nm, (ax + out * 0.8, ay - 0.120, 0.024), (0.044, 0.022))
        j('toe' + nm, (ax + out, ay - 0.178, 0.016), (0.036, 0.014))
        E.append((idx[names[-1]], idx['heel' + nm]))
        E.append((idx[names[-1]], idx['ball' + nm]))
        chain('ball' + nm, 'toe' + nm)
    body = W.skeleton_statue('ColossusBody', J, E, R, bronze, subdiv=2)

    # --- anatomy: muscle masses fused to the body by voxel remesh + light smoothing
    bm = bmesh.new()
    for s in (-1, 1):
        ell(bm, (s * 0.080, -0.066, 1.366), (0.100, 0.030, 0.060), rot=(-12, s * 10, s * 12))  # pectorals
        ell(bm, (s * 0.214, 0.010, 1.432), (0.060, 0.064, 0.080), rot=(0, s * -18, 0))       # deltoids
        ell(bm, (s * 0.110, 0.030, 1.255), (0.050, 0.074, 0.100), rot=(0, s * 8, 0))         # lats
        ell(bm, (s * 0.108, -0.004, 1.030), (0.036, 0.068, 0.058), rot=(0, s * -15, 0))      # iliac crest
        ell(bm, (s * 0.062, 0.050, 0.900), (0.068, 0.058, 0.080))                             # glutes
        ell(bm, (s * 0.068, 0.034, 1.518), (0.090, 0.050, 0.052), rot=(0, s * 26, 0))        # trapezius
        for k in range(3):                                                                     # serratus
            ell(bm, (s * 0.135, -0.050, 1.285 - k * 0.040), (0.020, 0.022, 0.014), rot=(0, s * -30, 0))
        ell(bm, (s * 0.118, -0.045, 1.120), (0.030, 0.034, 0.070), rot=(0, s * -8, 0))       # external obliques
        # inguinal ridge ('Greek girdle') from the iliac crest to the pubis
        seg_ell(bm, (s * 0.120, -0.040, 1.045), (s * 0.030, -0.082, 0.935), 0.5, (0, 0, 0), 0.016, 0.075)
        # sternocleidomastoids: behind the ear to the sternum
        seg_ell(bm, (s * 0.055, 0.020, 1.640), (s * 0.016, -0.050, 1.500), 0.5, (0, 0, 0), 0.018, 0.075)
    for row, z in enumerate((1.236, 1.172, 1.108)):
        for s in (-1, 1):
            ell(bm, (s * 0.036, -0.078 + 0.003 * row, z), (0.042, 0.013, 0.042))               # rectus abdominis
    ell(bm, (0, -0.070, 1.035), (0.056, 0.020, 0.048))
    for s, kx, ky in ((-1, -0.073, -0.014), (1, 0.082, -0.040)):
        hx = s * 0.086
        ell(bm, ((hx + kx) / 2, ky - 0.024, 0.705), (0.062, 0.056, 0.168), rot=(-3, s * 2, 0))  # quadriceps
        ell(bm, (kx - s * 0.024, ky - 0.016, 0.585), (0.038, 0.038, 0.056))                     # vastus medialis
        ell(bm, (kx + s * 0.012, ky - 0.010, 0.640), (0.036, 0.040, 0.110))                     # vastus lateralis
        ell(bm, (kx + s * 0.004, ky + 0.028, 0.705), (0.056, 0.050, 0.150))                     # hamstrings
        ell(bm, (kx + s * 0.012, ky + 0.030, 0.380), (0.040, 0.042, 0.086))                     # calf lateral
        ell(bm, (kx - s * 0.012, ky + 0.028, 0.368), (0.040, 0.042, 0.080))                     # calf medial
    # raised right arm: biceps, triceps, brachioradialis / forearm extensors
    seg_ell(bm, SH_R, EL_R, 0.52, (0.012, -0.004, 0.022), 0.042, 0.095, 0.040)     # biceps (upper face)
    seg_ell(bm, SH_R, EL_R, 0.45, (-0.016, 0.014, -0.020), 0.040, 0.110, 0.038)    # triceps (under side)
    seg_ell(bm, EL_R, WR_R, 0.28, (0.0, -0.010, 0.016), 0.044, 0.085, 0.036)       # brachioradialis
    seg_ell(bm, EL_R, WR_R, 0.40, (0.0, 0.012, -0.008), 0.036, 0.090, 0.030)       # flexors
    # lowered left arm
    seg_ell(bm, SH_L, EL_L, 0.50, (0.0, -0.016, 0.0), 0.044, 0.095, 0.040)
    seg_ell(bm, SH_L, EL_L, 0.45, (0.008, 0.020, 0.0), 0.040, 0.105, 0.038)
    seg_ell(bm, EL_L, WR_L, 0.30, (0.008, 0.0, 0.010), 0.042, 0.080, 0.036)
    muscles = W.bm_to_obj('ColossusMuscles', bm, bronze, smooth=True)
    torso = W.join([body, muscles], 'ColossusTorso')
    _remesh_smooth(torso, 0.0036, 10, 0.5, simple=True)
    return [torso, make_head(bronze), make_hair(bronze), make_hand_R(bronze)]


def crown_parts(bronze):
    """Fillet + 9 tapering triangular rays fanned over a 150 deg arc (front view)."""
    bm = bmesh.new()
    c = Vector((0, 0.006, 1.700))
    # fillet (band) around the head at hair line
    ring = []
    for k in range(32):
        a = 2 * math.pi * k / 32
        ring.append((math.cos(a) * 0.086, 0.008 + math.sin(a) * 0.104, 1.742 - 0.022 * math.sin(a)))
    W._tube(bm, ring + [ring[0]], [0.0075] * 33, 6)
    n_rays = 9
    L = 0.52 * 0.225                   # modest radiate crown (coins show short rays)
    w0 = 0.5 / SCALE
    for i in range(n_rays):
        a = math.radians(-75 + 150 * i / (n_rays - 1))
        d = Vector((math.sin(a), 0.10, math.cos(a))).normalized()
        root = c + Vector((d.x * 0.088, 0.0, d.z * 0.098)) + Vector((0, -0.020, 0.0))
        tip = root + d * L
        side = d.cross(Vector((0, 1, 0))).normalized() * (w0 / 2)
        th = Vector((0, 0.012, 0))
        v = [bm.verts.new(p) for p in (root + side - th, root - side - th, root - side + th, root + side + th,
                                        tip - th * 0.3, tip + th * 0.3)]
        bm.faces.new((v[0], v[1], v[4])); bm.faces.new((v[2], v[3], v[5]))
        bm.faces.new((v[1], v[2], v[5], v[4])); bm.faces.new((v[3], v[0], v[4], v[5]))
        bm.faces.new((v[0], v[3], v[2], v[1]))
    return W.bm_to_obj('ColossusCrown', bm, bronze)


def himation(bronze):
    """Himation thrown over the left forearm, falling in deep vertical folds to the plinth
    (the statue's third support), and a band of the same cloak over the left shoulder."""
    bm = bmesh.new()
    rnd = random.Random(3)
    segs = 48
    rings = []
    slope = 0.51                       # the forearm descends toward the wrist (dz/dy)
    prof = [  # (z at forearm centre, cx, cy, rx, ry, fold_amp, tilt)
        (1.168, 0.262, -0.100, 0.020, 0.070, 0.00, 1.0),
        (1.150, 0.264, -0.100, 0.046, 0.108, 0.04, 1.0),
        (1.100, 0.270, -0.102, 0.058, 0.110, 0.10, 0.9),
        (1.000, 0.276, -0.088, 0.058, 0.090, 0.18, 0.5),
        (0.840, 0.274, -0.066, 0.058, 0.076, 0.24, 0.2),
        (0.640, 0.270, -0.046, 0.060, 0.070, 0.27, 0.0),
        (0.440, 0.266, -0.032, 0.064, 0.068, 0.28, 0.0),
        (0.240, 0.262, -0.022, 0.068, 0.070, 0.28, 0.0),
        (0.080, 0.260, -0.016, 0.074, 0.074, 0.26, 0.0),
        (0.030, 0.260, -0.014, 0.084, 0.082, 0.26, 0.0),
        (0.000, 0.260, -0.014, 0.094, 0.092, 0.26, 0.0),
    ]
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for zc, cx, cy, rx, ry, fa, tilt in prof:
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            # cloth folds: rounded ridges with deep, narrow troughs (|sin| profile), a few large
            # pipe folds plus finer secondary folds, gently twisting down the fall
            f = 1 + 1.3 * fa * (0.60 * (2 * abs(math.sin(th * 3.5 + ph[0] + zc * 0.8)) - 1.2)
                                + 0.30 * (2 * abs(math.sin(th * 6.5 + ph[1] - zc * 1.6)) - 1.2)
                                + 0.10 * math.sin(th * 13 + ph[2]))
            x = cx + math.cos(th) * rx * f
            y = cy + math.sin(th) * ry * f
            z = zc + tilt * slope * (y - cy)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][(k + 1) % segs], rings[i][(k + 1) % segs]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    fall = W.bm_to_obj('HimationFall', bm, bronze, smooth=True)
    sd = fall.modifiers.new('sub', 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
    # band over the left shoulder and down the back of the upper arm into the fall
    bm2 = bmesh.new()
    pts = [(0.120, 0.030, 1.470), (0.190, 0.040, 1.512), (0.246, 0.058, 1.430), (0.266, 0.068, 1.300),
           (0.274, 0.040, 1.190), (0.270, -0.040, 1.150)]
    W._tube(bm2, pts, [0.030, 0.050, 0.056, 0.058, 0.060, 0.050], 16)
    band = W.bm_to_obj('HimationBand', bm2, bronze, smooth=True)
    sd = band.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    return [fall, band]


def make_colossus(bronze, name='Colossus'):
    parts = statue_parts(bronze) + [crown_parts(bronze)] + himation(bronze)
    ob = W.join(parts, name)
    ob.data.transform(Matrix.Translation(OFF))
    ob.scale = (SCALE, SCALE, SCALE)
    ob.rotation_euler = (0, 0, ROT)
    ob.location = (0, 0, ZTOP)
    return ob


def make_pedestal(marble, marble_dark):
    """12 m white marble pedestal: 18 x 18 m stepped plinth, 10 x 10 m die, moulded cornice."""
    objs = []
    z = ZS
    tiers = [  # (half-width, height, mat)
        (10.4, 0.45, marble_dark), (9.8, 0.45, marble), (9.2, 0.45, marble),   # krepis steps
        (9.0, 1.1, marble),                                                      # plinth
        (8.6, 0.35, marble), (8.2, 0.35, marble),                               # base moulding
        (5.6, 0.55, marble), (5.3, 0.35, marble),                               # die base moulding
        (5.0, 6.10, marble),                                                     # die
        (5.25, 0.35, marble), (5.6, 0.45, marble), (5.9, 0.45, marble),         # cornice
        (5.5, 0.45, marble),                                                     # crowning slab
    ]
    tot = sum(t[1] for t in tiers)
    k = PED_H / tot
    for i, (hw, h, m) in enumerate(tiers):
        h *= k
        objs.append(W.box('Pedestal%d' % i, (2 * hw, 2 * hw, h), (0, 0, z + h / 2), m))
        z += h
    return objs


# ---------------------------------------------------------------------------
# scene build (filled in below)
# ---------------------------------------------------------------------------

def mat_bronze(name='Bronze', base='#C08A4E', hi='#E2B27A', recess='#4A2E1A', green='#4F7A5E',
               green_amt=0.22, rough=0.25, seam_h=1.5 / SCALE, seam_w=0.08 / SCALE, ao_dist=0.9):
    """Polished warm bronze with: tonal variation, darkened recesses (ambient-occlusion driven, as oil
    and polishing residue collect in the folds), faint plate seams on a ~1.5 m grid and very slight
    verdigris streaks confined to recesses (green_amt)."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Metallic'].default_value = 1.0
    tc = n.new('ShaderNodeTexCoord'); co = tc.outputs['Object']
    # tonal variation
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 6
    L.new(co, nz.inputs['Vector'])
    c0 = n.new('ShaderNodeMix'); c0.data_type = 'RGBA'
    L.new(nz.outputs['Fac'], c0.inputs['Factor'])
    c0.inputs['A'].default_value = W.hexc(base); c0.inputs['B'].default_value = W.hexc(hi)
    # recesses
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = ao_dist; ao.samples = 8
    inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(ao.outputs['AO'], inv.inputs[1])
    cav = n.new('ShaderNodeMapRange'); cav.inputs['From Min'].default_value = 0.05; cav.inputs['From Max'].default_value = 0.6
    L.new(inv.outputs[0], cav.inputs['Value'])
    c1 = n.new('ShaderNodeMix'); c1.data_type = 'RGBA'
    L.new(cav.outputs['Result'], c1.inputs['Factor'])
    L.new(c0.outputs['Result'], c1.inputs['A']); c1.inputs['B'].default_value = W.hexc(recess)
    # verdigris streaks (vertically stretched noise), only where water collects
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (60, 60, 4)
    L.new(co, mp.inputs['Vector'])
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 1.0; nz2.inputs['Detail'].default_value = 4
    L.new(mp.outputs[0], nz2.inputs['Vector'])
    st = n.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.55; st.inputs['From Max'].default_value = 0.72
    L.new(nz2.outputs['Fac'], st.inputs['Value'])
    gm = n.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'
    L.new(st.outputs['Result'], gm.inputs[0]); L.new(cav.outputs['Result'], gm.inputs[1])
    gm2 = n.new('ShaderNodeMath'); gm2.operation = 'MULTIPLY'; gm2.inputs[1].default_value = green_amt
    L.new(gm.outputs[0], gm2.inputs[0])
    c2 = n.new('ShaderNodeMix'); c2.data_type = 'RGBA'
    L.new(gm2.outputs[0], c2.inputs['Factor'])
    L.new(c1.outputs['Result'], c2.inputs['A']); c2.inputs['B'].default_value = W.hexc(green)
    # plate seams
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(co, sep.inputs[0])
    def lines(sock):
        dv = n.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = seam_h
        L.new(sock, dv.inputs[0])
        fr = n.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(dv.outputs[0], fr.inputs[0])
        lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = seam_w / seam_h
        L.new(fr.outputs[0], lt.inputs[0])
        return lt.outputs[0]
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'
    L.new(sep.outputs['X'], ad.inputs[0]); L.new(sep.outputs['Y'], ad.inputs[1])
    mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    L.new(lines(sep.outputs['Z']), mx.inputs[0]); L.new(lines(ad.outputs[0]), mx.inputs[1])
    sm = n.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 0.16
    L.new(mx.outputs[0], sm.inputs[0])
    c3 = n.new('ShaderNodeMix'); c3.data_type = 'RGBA'
    L.new(sm.outputs[0], c3.inputs['Factor'])
    L.new(c2.outputs['Result'], c3.inputs['A']); c3.inputs['B'].default_value = W.hexc('#7A5230')
    L.new(c3.outputs['Result'], p.inputs['Base Color'])
    # roughness: polished on the broad planes, duller in recesses and streaks
    r1 = n.new('ShaderNodeMath'); r1.operation = 'MULTIPLY_ADD'; r1.inputs[1].default_value = 0.25
    r1.inputs[2].default_value = rough
    L.new(cav.outputs['Result'], r1.inputs[0])
    r2 = n.new('ShaderNodeMath'); r2.operation = 'MULTIPLY_ADD'; r2.inputs[1].default_value = 1.2
    L.new(gm2.outputs[0], r2.inputs[0]); L.new(r1.outputs[0], r2.inputs[2])
    L.new(r2.outputs[0], p.inputs['Roughness'])
    W._finish_material(m, p.outputs[0], True)
    return m


def statue_materials():
    bronze = mat_bronze()
    marble = W.mat('Marble', '#E9E4D8', rough=0.38, spec=0.5, var=0.04, var_scale=0.3, sss=0.15,
                   sss_radius=(0.5, 0.45, 0.4), courses=dict(h=0.9, w=0.012, depth=0.08, vjoint=1.8, block_var=0.03))
    marble_dark = W.mat('MarbleStep', '#DDD6C6', rough=0.45, var=0.06, var_scale=0.4,
                        courses=dict(h=0.45, w=0.012, depth=0.08, vjoint=1.6, block_var=0.04), dirt=0.2)
    return bronze, marble, marble_dark


# ---------------------------------------------------------------------------
# landscape: northern tip of Rhodes, the Carian coast 18-25 km north
# ---------------------------------------------------------------------------
# east coast x(y): Mandraki shore (x~300), promontory between the harbours, Great Harbour shore
_CY = [-9000, -2600, -700, -170, -70, 170, 260, 1100, 9000]
_CX = [-2600, -300, 330, 340, 540, 540, 300, 300, 300]
WALL = [(-1080, 830), (-1600, 420), (-2250, -300), (-2330, -1050), (-1650, -1650), (-700, -1700),
        (60, -1350), (380, -880)]        # landward city wall, from the north shore round to the Great Harbour
MONTE = (-1800.0, -700.0)               # acropolis (Monte Smith) summit
MANDRAKI = (420.0, 380.0)


def coast_x(Y):
    return np.interp(Y, _CY, _CX)


def land_dist(X, Y):
    """~ signed distance to the shoreline in metres (positive on land)."""
    de = coast_x(Y) + 25 * W.fbm(X, Y, 0.01, 3, seed=11) - X
    dn = 1300 + 0.48 * X - Y + 40 * W.fbm(X, Y, 0.004, 3, seed=12)
    dw = X - (-2900 + 0.35 * Y)
    k = 60.0
    m = np.minimum(np.minimum(de, dn), dw)
    return m


def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    d = land_dist(X, Y)
    shore = W.smoothstep(-160, 25, d)
    z = -14 + 15.5 * shore
    inland = np.clip(d, 0, None)
    # amphitheatre of the town rising west from the harbours to the upper town
    z = z + 30.5 * W.smoothstep(0, 300, inland) * shore
    z = z + np.clip(-X - 150, 0, 2000) * 0.005 * shore
    # Monte Smith (~110 m), flat-topped acropolis with the Apollo terrace
    r2 = ((X - MONTE[0]) / 520.0) ** 2 + ((Y - MONTE[1]) / 700.0) ** 2
    ms = 98 * np.exp(-r2 * 1.6)
    ms = np.minimum(ms, 70 + 4 * W.smoothstep(0.0, 0.3, -r2 + 0.3))
    z = z + ms * shore
    # inland hills of the island to the south
    z = z + W.smoothstep(-1800, -5000, Y) * (90 + 120 * W.fbm(X, Y, 0.0006, 4, seed=13)) * shore
    # rolling ground
    z = z + (2.5 * W.fbm(X, Y, 0.006, 4, seed=14) + 6 * W.fbm(X, Y, 0.0012, 3, seed=15) * W.smoothstep(200, 900, np.hypot(X, Y))) * W.smoothstep(0, 60, inland)
    # the Helios sanctuary terrace, exactly level
    r = np.hypot(X, Y)
    w = W.smoothstep(110, 75, r)
    z = z * (1 - w) + ZS * w
    return z


def caria_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    cy = 18500 - 0.30 * np.clip(X, 0, None) + 0.12 * np.clip(-X, 0, None) + 900 * W.fbm(X, X, 0.0004, 3, seed=21)
    d = Y - cy
    z = -40 + 42 * W.smoothstep(-300, 100, d)
    z = z + W.smoothstep(0, 5000, d) * (520 + 380 * W.fbm(X, Y, 0.00025, 5, seed=22))
    z = z + 60 * W.fbm(X, Y, 0.002, 3, seed=23) * W.smoothstep(0, 600, d)
    return z


def in_poly(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                inside = not inside
    return inside


CITY_POLY = WALL + [(900, -880), (900, 1500), (-1080, 1500)]


def hz(x, y):
    return float(height_fn(np.array([x]), np.array([y]))[0])


# ---------------------------------------------------------------------------
# architecture helpers
# ---------------------------------------------------------------------------

def _cube(bm, c, s, mi=0, rotz=0.0):
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(rotz, 4, 'Z') @ Matrix.Diagonal((s[0], s[1], s[2], 1))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    for f in {f for v in r['verts'] for f in v.link_faces}:
        f.material_index = mi


def _gable(bm, c, lx, ly, h, axis='X', mi=1, over=0.4):
    """Gabled tiled roof over a wing; ridge along axis."""
    cx, cy, z = c
    if axis == 'X':
        a, b = lx / 2 + over, ly / 2 + over
        v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)]
    else:
        a, b = lx / 2 + over, ly / 2 + over
        v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (0, -b, h), (0, b, h)]
    vs = [bm.verts.new((cx + p[0], cy + p[1], z + p[2])) for p in v]
    if axis == 'X':
        fs = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    else:
        fs = [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5), (0, 3, 2, 1)]
    for f in fs:
        bm.faces.new([vs[i] for i in f]).material_index = mi


def _hip(bm, c, lx, ly, h, mi=1, over=0.4):
    cx, cy, z = c
    a, b = lx / 2 + over, ly / 2 + over
    r = min(a, b) * 0.95
    v = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a + r, 0, h), (a - r, 0, h)] if a >= b else \
        [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (0, -b + r, h), (0, b - r, h)]
    vs = [bm.verts.new((cx + p[0], cy + p[1], z + p[2])) for p in v]
    fs = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)] if a >= b else \
         [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5), (0, 3, 2, 1)]
    for f in fs:
        bm.faces.new([vs[i] for i in f]).material_index = mi


def make_house(name, mats, kind, lx, ly, h, seed):
    """Greek courtyard house / plain block, walls sunk 4 m to sit on sloping ground.
    mats = [wall, roof, court/shadow]"""
    rnd = random.Random(seed)
    bm = bmesh.new()
    pitch = 0.36
    if kind == 'court':
        wd = min(lx, ly) * 0.32
        hh = [h, h * rnd.choice([0.7, 1.0]), h * rnd.choice([0.7, 1.0])]
        # north & south wings along X, west wing along Y, east side a low wall
        _cube(bm, (0, ly / 2 - wd / 2, (hh[0] - 4) / 2), (lx, wd, hh[0] + 4), 0)
        _gable(bm, (0, ly / 2 - wd / 2, hh[0]), lx, wd, wd * pitch, 'X')
        _cube(bm, (0, -ly / 2 + wd / 2, (hh[1] - 4) / 2), (lx, wd, hh[1] + 4), 0)
        _gable(bm, (0, -ly / 2 + wd / 2, hh[1]), lx, wd, wd * pitch, 'X')
        _cube(bm, (-lx / 2 + wd / 2, 0, (hh[2] - 4) / 2), (wd, ly - 2 * wd, hh[2] + 4), 0)
        _gable(bm, (-lx / 2 + wd / 2, 0, hh[2]), wd, ly - 2 * wd - 0.8, wd * pitch, 'Y')
        _cube(bm, (lx / 2 - 0.3, 0, -1.0), (0.6, ly - 2 * wd, 6.0), 0)
        _cube(bm, (wd / 2, 0, -1.9), (lx - wd, ly - 2 * wd, 4.0), 2)      # courtyard floor
    elif kind == 'flat':
        _cube(bm, (0, 0, (h - 4) / 2), (lx, ly, h + 4), 0)
        _cube(bm, (0, 0, h + 0.35), (lx - 1.0, ly - 1.0, 0.7), 2)
        _cube(bm, (lx * 0.25, ly * 0.2, h + 1.5), (lx * 0.4, ly * 0.45, 3.0), 0)
    else:  # 'hip'
        _cube(bm, (0, 0, (h - 4) / 2), (lx, ly, h + 4), 0)
        _hip(bm, (0, 0, h), lx, ly, min(lx, ly) / 2 * pitch)
    ob = W.bm_to_obj(name, bm, mats)
    return ob


def wall_run(bm, pts, width, height, tower_every, tower_size, tower_h, step=18.0, zfn=hz):
    """City wall following the ground along a polyline, square towers at intervals."""
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.atan2(y1 - y0, x1 - x0)
        n = max(1, int(L / step))
        for i in range(n):
            t = (i + 0.5) / n
            x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
            z = zfn(x, y)
            if z < 0.5:
                continue
            _cube(bm, (x, y, z + height / 2 - 3), (L / n + 0.6, width, height + 6), 0, ang)
            # crenellation strip
            _cube(bm, (x, y + 0, z + height + 0.6), (L / n + 0.6, width * 0.3, 1.2), 0, ang)
            acc += L / n
            if acc >= tower_every:
                acc = 0.0
                _cube(bm, (x, y, z + tower_h / 2 - 3), (tower_size, tower_size, tower_h + 6), 0, ang)
                _hip(bm, (x, y, z + tower_h), tower_size, tower_size, 2.2, mi=1, over=0.3)


def column(name, h, r, mat):
    shaft = W.column_mesh(name + '_s', h * 0.92, r, r * 0.8, flutes=20, flute_depth=0.05, segs_per_flute=2,
                          rings=6, mat=mat, arris=True)
    cap = W.lathe(name + '_c', [(r * 0.82, h * 0.92), (r * 1.2, h * 0.955), (r * 1.25, h * 0.96),
                                (r * 1.25, h), (0, h)], segs=20, mat=mat)
    return W.join([shaft, cap], name)


def doric_temple(name, cx, cy, z, nx, ny, colh, rot, mat, roof_mat, coll=None):
    """Peripteral Doric temple: stylobate on 3 steps, nx x ny columns, entablature, gabled roof."""
    objs = []
    r = colh / 11.0
    sp = colh * 0.42
    lx = (nx - 1) * sp; ly = (ny - 1) * sp
    tmpl = column(name + '_col', colh, r, mat)
    W.hide_template(tmpl)
    c, s_ = math.cos(rot), math.sin(rot)

    def P(px, py, pz):
        return (cx + px * c - py * s_, cy + px * s_ + py * c, z + pz)
    bm = bmesh.new()
    for k in range(3):
        _cube(bm, (0, 0, 0.4 * k - 2.0 + 0.4), (lx + 4 * r + 3.0 - k * 0.9, ly + 4 * r + 3.0 - k * 0.9, 4.0 if k == 0 else 0.8), 0)
    ez = 1.2 + colh
    _cube(bm, (0, 0, ez + colh * 0.13), (lx + 2.6 * r, ly + 2.6 * r, colh * 0.26), 0)
    _cube(bm, (0, 0, 1.2 + colh * 0.5), (lx - 2 * sp, ly - 1.4 * sp, colh), 0)   # cella
    _gable(bm, (0, 0, ez + colh * 0.26), lx + 2.6 * r, ly + 2.6 * r, (lx + 2.6 * r) * 0.13, 'Y', mi=1, over=0.3)
    ob = W.bm_to_obj(name, bm, [mat, roof_mat], coll)
    ob.location = (cx, cy, z); ob.rotation_euler = (0, 0, rot)
    for i in range(nx):
        for j in range(ny):
            if 0 < i < nx - 1 and 0 < j < ny - 1:
                continue
            W.instance(tmpl, P(-lx / 2 + i * sp, -ly / 2 + j * sp, 1.2), (0, 0, rot), 1.0, coll)
    return ob


def stoa(name, x0, y0, x1, y1, z, depth, colh, mat, roof_mat, coll=None, ncols=None):
    L = math.hypot(x1 - x0, y1 - y0); ang = math.atan2(y1 - y0, x1 - x0)
    r = colh / 10.0
    n = ncols or int(L / (colh * 0.5))
    tmpl = column(name + '_col', colh, r, mat); W.hide_template(tmpl)
    bm = bmesh.new()
    _cube(bm, (0, 0, -1.0 + 0.6), (L + 2, depth + 2, 2.0), 0)
    _cube(bm, (0, depth / 2 - 0.4, colh / 2 + 0.6), (L, 0.8, colh + 1.2), 0)            # back wall
    _cube(bm, (0, 0, colh + 0.6 + colh * 0.1), (L + 1, depth + 1, colh * 0.2), 0)
    # lean-to roof sloping to the front
    hs = depth * 0.25
    vz = colh + 0.6 + colh * 0.2
    a, b = (L + 1.6) / 2, (depth + 1.6) / 2
    vs = [bm.verts.new(p) for p in [(-a, -b, vz), (a, -b, vz), (a, b, vz + hs), (-a, b, vz + hs)]]
    bm.faces.new(vs).material_index = 1
    ob = W.bm_to_obj(name, bm, [mat, roof_mat], coll)
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, z); ob.rotation_euler = (0, 0, ang)
    c, s_ = math.cos(ang), math.sin(ang)
    for i in range(n):
        px = -L / 2 + (i + 0.5) * L / n; py = -depth / 2 + 0.8
        W.instance(tmpl, ((x0 + x1) / 2 + px * c - py * s_, (y0 + y1) / 2 + px * s_ + py * c, z + 0.6), (0, 0, 0), 1.0, coll)
    return ob



def _cut(me, z, nrm, keep_below, jag, seed, thick=0.0045):
    """Bisect a copy of mesh `me` along a plane; jag the broken rim; return bmesh."""
    import bmesh as _b
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    bm = _b.new(); bm.from_mesh(me)
    nrm = Vector(nrm).normalized()
    _b.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=nrm,
                        clear_outer=keep_below, clear_inner=not keep_below)
    # jagged, torn rim: push the boundary (and the ring just inside it) along the plane normal
    for v in bm.verts:
        if v.is_boundary:
            a = math.atan2(v.co.y, v.co.x) * 3 + v.co.x * 40
            j = jag * (0.5 * math.sin(a * 2.3 + ph[0]) + 0.35 * math.sin(a * 5.1 + ph[1]) + 0.25 * math.sin(a * 11 + ph[2]))
            j = abs(j) * (-1 if keep_below else 1)
            v.co += nrm * j
    return bm


def _armature(bm, axes, r_col, seed, rod_out=0.05):
    """Interior seen through the breaks: stone-block columns (drums) along each axis, tied to the
    shell by radiating iron bars; some bars stick out, bent, past the break."""
    rnd = random.Random(seed)
    stone = []; iron = []
    for (a, b, rim) in axes:
        a = Vector(a); b = Vector(b); d = (b - a)
        L = d.length; dn = d.normalized()
        n_ = max(2, int(L / (r_col * 2.2)))
        q = dn.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for i in range(n_):
            c = a + d * ((i + 0.5) / n_)
            M = Matrix.Translation(c) @ q @ Matrix.Rotation(rnd.uniform(-0.08, 0.08), 4, 'X') @ \
                Matrix.Diagonal((r_col, r_col * rnd.uniform(0.85, 1.0), L / n_ * 0.46, 1))
            stone.append(M)
        # iron bars: rings of radial ties + a few long bars running past the break, bent outward
        side = dn.orthogonal().normalized(); side2 = dn.cross(side)
        for i in (n_ - 1, n_):                     # radial ties just inside the break
            c = a + d * (i / n_) - dn * 0.01
            for k in range(4):
                ang = k * math.pi / 2 + i * 0.4
                rr = side * math.cos(ang) + side2 * math.sin(ang)
                iron.append([c + rr * r_col * 0.6, c + rr * r_col * 1.5])
        for k in range(5):
            ang = rnd.uniform(0, 6.28)
            rr = side * math.cos(ang) + side2 * math.sin(ang)
            p0 = Vector(rim) - dn * 0.06 + rr * r_col * 1.1
            p1 = Vector(rim) + dn * rnd.uniform(0.01, rod_out) + rr * r_col * 1.5
            p2 = p1 + (dn * 0.3 + rr).normalized() * rnd.uniform(0.01, 0.035)
            iron.append([p0, p1, p2])
    for M in stone:
        r = bmesh.ops.create_cube(bm['stone'], size=2.0, matrix=M)
    for pts in iron:
        W._tube(bm['iron'], pts, [0.0035] * len(pts), 5)


def make_ruin(statue, ruin_mat):
    """Coda (c. 226 BCE onward): the earthquake snapped the statue at the knees. The lower legs stay on
    the pedestal with torn rims; the hollow body lies face-down where it fell forward, broken again at
    the waist. Through the breaks the interior is visible (Pliny NH 34.41; Philo): the thin bronze
    shell, the stone-block columns inside, and the iron bars tying shell to core."""
    me = statue.data
    stone_m = W.mat('CoreStone', '#9E927C', 0.9, var=0.2, var_scale=3, courses=dict(h=0.05, w=0.003, depth=0.3))
    iron_m = W.mat('Iron', '#3A2A22', 0.7, metal=0.6, var=0.4, var_scale=20, var_color='#6A3A22')
    MW = Matrix.Translation((0, 0, ZTOP)) @ Matrix.Rotation(ROT, 4, 'Z') @ Matrix.Diagonal((SCALE, SCALE, SCALE, 1))
    pieces = []

    def shell(bm, nm, M):
        o = W.bm_to_obj(nm, bm, ruin_mat, smooth=True)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.0045; sol.offset = -1.0
        o.matrix_world = M
        pieces.append(o)
        return o

    def core(axes, nm, M, seed):
        bms = {'stone': bmesh.new(), 'iron': bmesh.new()}
        _armature(bms, axes, 0.020, seed)
        a = W.bm_to_obj(nm + 'Stone', bms['stone'], stone_m); a.matrix_world = M
        b = W.bm_to_obj(nm + 'Iron', bms['iron'], iron_m, smooth=True); b.matrix_world = M
        pieces.extend([a, b])

    KN = 0.50
    nrm_k = (0.15, -0.1, 1.0)
    # lower legs standing on the pedestal
    shell(_cut(me, KN, nrm_k, True, 0.035, 1), 'RuinLegs', MW)
    o = Vector((OFF.x, OFF.y, 0))
    V = lambda *t: Vector(t) + o
    core([(V(-0.063, 0.016, 0.06), V(-0.073, -0.014, KN), V(-0.073, -0.014, KN + 0.01)),
          (V(0.074, 0.000, 0.06), V(0.082, -0.040, KN - 0.02), V(0.082, -0.040, KN - 0.01)),
          (V(0.260, -0.014, 0.02), V(0.268, -0.040, KN + 0.04), V(0.268, -0.040, KN + 0.06))],
         'RuinLegsCore', MW, 2)
    # fallen body: thighs + pelvis piece, and the torso piece, lying face down beyond the pedestal
    WB = 1.06
    bm_th = _cut(me, KN + 0.03, (0.1, 0.1, 1), False, 0.03, 3)
    import bmesh as _b
    _b.ops.bisect_plane(bm_th, geom=bm_th.verts[:] + bm_th.edges[:] + bm_th.faces[:], plane_co=(0, 0, WB),
                        plane_no=(0, 0, 1), clear_outer=True)
    for v in bm_th.verts:
        if v.is_boundary and v.co.z > WB - 0.01:
            v.co.z -= abs(0.03 * math.sin(math.atan2(v.co.y, v.co.x) * 7 + v.co.x * 50))
    bm_to = _cut(me, WB + 0.01, (0, 0.05, 1), False, 0.03, 4)
    k = Vector((OFF.x, OFF.y, KN + 0.03))
    fx, fy, _ = local_dir(0, 9.0, 0)
    MB = (Matrix.Translation((fx, fy, ZS + 1.6)) @ Matrix.Rotation(ROT + 0.25, 4, 'Z') @
          Matrix.Diagonal((SCALE, SCALE, SCALE, 1)) @ Matrix.Rotation(math.radians(8), 4, 'Y') @
          Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation(-k))
    shell(bm_th, 'RuinThighs', MB)
    core([(V(-0.073, -0.014, KN + 0.02), V(-0.086, 0.006, WB), V(-0.073, -0.014, KN + 0.02)),
          (V(0.082, -0.040, KN + 0.02), V(0.086, 0.006, WB), V(0.082, -0.040, KN + 0.02)),
          (V(0, 0.01, 0.93), V(0, 0.0, WB), V(0, 0.0, WB))], 'RuinThighCore', MB, 5)
    # torso: shifted on along the fall line by ~2 m and twisted a little, as if it rolled on impact
    piv = Vector((OFF.x, OFF.y, WB))
    MT = MB @ Matrix.Translation(piv + Vector((0.02, 0.0, 0.13))) @ Matrix.Rotation(math.radians(-14), 4, 'Z') @ \
        Matrix.Rotation(math.radians(6), 4, 'Y') @ Matrix.Translation(-piv)
    shell(bm_to, 'RuinTorso', MT)
    core([(V(0, 0.01, WB), V(0, 0.012, 1.48), V(0, 0.0, WB)),
          (V(0, 0.012, 1.42), V(-0.2, 0.014, 1.456), V(0, 0.0, WB)),
          (V(0, 0.012, 1.42), V(0.2, 0.014, 1.456), V(0, 0.0, WB))], 'RuinTorsoCore', MT, 6)
    # spilled stone blocks of the core and broken crown rays on the paving
    rnd = random.Random(9)
    rs = W.mat('RuinStone', '#A89C84', 0.85, var=0.15)
    for i in range(16):
        a = rnd.uniform(-0.7, 0.7) + math.radians(FACE_AZ)
        rr = rnd.uniform(8, 32)
        pieces.append(W.box('RuinBlock%d' % i, (rnd.uniform(0.8, 1.8), rnd.uniform(0.7, 1.5), rnd.uniform(0.5, 1.0)),
                            (math.sin(a) * rr, math.cos(a) * rr, ZS + 0.3), rs,
                            rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3))))
    for o_ in pieces:
        o_.name = 'Ruin' + o_.name if not o_.name.startswith('Ruin') else o_.name
        o_.hide_render = True
    return pieces


def make_ship(name, kind, length, mats, sail=True, oars=0, cargo=None, brace_deg=25.0, collection=None):
    """Hellenistic ship (bow +X, waterline z=0) built on W.make_boat's hull: adds a bronze ram and a
    curving aphlaston (galley) or a swan-neck sternpost (merchantman), mast and yard with forestay and
    backstay, and either a billowing square linen sail with vertical brailing lines (set at an angle
    to the keel, braced to the wind) or the sail furled along the yard. No lateen rig."""
    wood, linen, rope, bronze_ram, paint = mats['wood'], mats['sail'], mats['rope'], mats['ram'], mats['paint']
    hull = W.make_boat(name + '_h', kind, length, mats=dict(wood=wood, sail=linen, rope=rope), sail=False,
                       oars=oars, cargo=cargo)
    parts = [hull]
    beam = length * (0.22 if kind != 'galley' else 0.14)
    depth = length * 0.07
    top = depth * 0.45                          # gunwale height above the waterline (approx.)
    bm = bmesh.new()
    if kind == 'galley':
        # stern ornament (aphlaston): rises from the stern and curls forward
        pts = []
        for i in range(10):
            t = i / 9
            a = t * 2.4
            pts.append((-length * 0.50 - 0.6 * math.sin(a) * (1 - 0.3 * t), 0, top + 1.0 + 2.6 * (1 - math.cos(a)) * 0.6))
        W._tube(bm, pts, [0.32 - 0.24 * i / 9 for i in range(10)], 8)
        # bow: stem post rising over the ram, proembolion
        W._tube(bm, [(length * 0.47, 0, -0.2), (length * 0.52, 0, top + 0.6), (length * 0.50, 0, top + 1.6)], [0.25, 0.22, 0.14], 8)
        # painted wale band along the side
        for s in (-1, 1):
            W._tube(bm, [(-length * 0.42, s * beam * 0.47, top - 0.15), (0, s * beam * 0.50, top - 0.1),
                         (length * 0.42, s * beam * 0.40, top - 0.05)], [0.12, 0.12, 0.12], 6)
        hp = W.bm_to_obj(name + '_post', bm, paint, smooth=True)
        parts.append(hp)
        bmr = bmesh.new()
        bmesh.ops.create_cone(bmr, segments=8, radius1=0.42, radius2=0.08, depth=2.6, cap_ends=True,
                              matrix=Matrix.Translation((length * 0.53 + 1.0, 0, -0.15)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
        parts.append(W.bm_to_obj(name + '_ram', bmr, bronze_ram, smooth=True))
    else:
        # swan-neck sternpost (cheniskos) and a rounded stem
        pts = []
        for i in range(10):
            t = i / 9
            a = t * 2.8
            pts.append((-length * 0.50 - 0.9 * math.sin(a), 0, top + 0.6 + 2.2 * (1 - math.cos(a)) * 0.55))
        W._tube(bm, pts, [0.30 - 0.2 * i / 9 for i in range(10)], 8)
        W._tube(bm, [(length * 0.47, 0, -0.1), (length * 0.53, 0, top + 0.5), (length * 0.55, 0, top + 1.4)], [0.25, 0.2, 0.14], 8)
        parts.append(W.bm_to_obj(name + '_post', bm, wood, smooth=True))
    # mast, yard, stays
    mast_h = length * 0.55
    mx = 0.0 if kind != 'galley' else length * 0.05
    bm = bmesh.new()
    W._tube(bm, [(mx, 0, 0), (mx, 0, mast_h)], [0.16, 0.10], 8)
    br = math.radians(brace_deg)
    yw = length * 0.52
    ydir = Vector((math.sin(br), math.cos(br), 0))
    yc = Vector((mx + 0.25, 0, mast_h * 0.93))
    W._tube(bm, [yc - ydir * (yw / 2 + 0.4) + Vector((0, 0, -0.3)), yc, yc + ydir * (yw / 2 + 0.4) + Vector((0, 0, -0.3))],
            [0.07, 0.11, 0.07], 6)
    parts.append(W.bm_to_obj(name + '_spars', bm, wood, smooth=True))
    bm = bmesh.new()
    W._tube(bm, [(mx, 0, mast_h * 0.97), (length * 0.48, 0, top + 0.8)], [0.035, 0.035], 4)      # forestay
    W._tube(bm, [(mx, 0, mast_h * 0.97), (-length * 0.40, 0, top + 0.6)], [0.035, 0.035], 4)    # backstay
    for s in (-1, 1):                                                                        # braces
        W._tube(bm, [tuple(yc + ydir * s * yw / 2), (-length * 0.35, s * beam * 0.45, top)], [0.025, 0.025], 4)
    if sail:
        sh = mast_h * 0.62
        segs = 8
        nrm = Vector((math.cos(br), -math.sin(br), 0))       # forward-facing normal of the sail
        bms = bmesh.new()
        vs = []
        for jj in range(segs + 1):
            row = []
            for ii in range(segs + 1):
                u = ii / segs - 0.5; w = jj / segs
                bil = 1.3 * math.sin(math.pi * (u + 0.5)) * math.sin(math.pi * min(1.0, w * 0.9 + 0.1))
                p = yc + ydir * u * yw + Vector((0, 0, -w * sh - 0.2)) + nrm * (0.35 + bil)
                row.append(bms.verts.new(p))
            vs.append(row)
        for jj in range(segs):
            for ii in range(segs):
                bms.faces.new((vs[jj][ii], vs[jj][ii + 1], vs[jj + 1][ii + 1], vs[jj + 1][ii]))
        parts.append(W.bm_to_obj(name + '_sail', bms, linen, smooth=True))
        # brailing lines: run down the face of the sail and back up to the yard (the Greek brailed rig)
        for ii in range(1, 7):
            u = ii / 7 - 0.5
            line = []
            for jj in range(0, segs + 1, 2):
                w = jj / segs
                bil = 1.3 * math.sin(math.pi * (u + 0.5)) * math.sin(math.pi * min(1.0, w * 0.9 + 0.1))
                line.append(tuple(yc + ydir * u * yw + Vector((0, 0, -w * sh - 0.2)) + nrm * (0.42 + bil)))
            W._tube(bm, line, [0.03] * len(line), 4)
    else:
        # sail brailed up / furled along the yard
        W._tube(bm, [tuple(yc - ydir * yw * 0.45 + Vector((0, 0, -0.45))), tuple(yc + Vector((0, 0, -0.6))),
                     tuple(yc + ydir * yw * 0.45 + Vector((0, 0, -0.45)))], [0.22, 0.34, 0.22], 8)
    parts.append(W.bm_to_obj(name + '_rig', bm, rope if sail else linen, smooth=True))
    ob = W.join(parts, name)
    if collection is not None:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# lighting per shot
# ---------------------------------------------------------------------------

def light(elev, az=SUN_AZ, strength=5.0, kelvin=3400, sky=0.14, exposure=0.0, fog=None, occluder=False,
          elev_end=None, frames=240, show_ruin=False):
    def setup():
        sun = W.S['sun']
        sc = bpy.context.scene
        for idb in (sun, sun.data, sc.world.node_tree):
            if idb.animation_data:
                idb.animation_data_clear()
        W.set_sun(elev, az, strength, kelvin)
        if elev_end is not None:
            W.set_sun(elev, az, strength, kelvin, frame=1)
            W.set_sun(elev_end, az, strength, kelvin, frame=frames)
        W.S['sky_bg'].inputs['Strength'].default_value = sky
        sc.view_settings.exposure = exposure
        if fog:
            W.set_fog(**fog)
        occ = bpy.data.objects.get('SunOccluder')
        if occ:
            occ.hide_render = not occluder
        for nm in ('Colossus',):
            o = bpy.data.objects.get(nm)
            if o:
                o.hide_render = show_ruin
        for o in bpy.data.objects:
            if o.name.startswith('Ruin'):
                o.hide_render = not show_ruin
    return setup


FOG_DAY = dict(dist=10000, color='#CDBBA6', strength=1.0, maxf=0.75, start=500)


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------

def build(quality):
    W.reset(seed=6)
    W.sky(elev=4.0, azim=SUN_AZ, sky_strength=0.14, sun_strength=5.0, sun_kelvin=3400, aerosol=2.2, air=1.1,
          ground_color='#8A7A60')
    W.set_fog(**FOG_DAY)
    rnd = random.Random(6)

    # ---------------- materials ----------------
    bronze, marble, marble_dark = statue_materials()
    limestone = W.mat('Limestone', '#D8C7A4', rough=0.75, var=0.10, var_scale=0.15, var_color='#CBB58D', dirt=0.15)
    whitewash = W.mat('Whitewash', '#E4DCCB', rough=0.8, var=0.06, var_scale=0.2, dirt=0.15)
    roof = W.mat('RoofTiles', '#A8573A', rough=0.7, var=0.2, var_scale=0.3, var_color='#8E4A32',
                 courses=dict(h=0.45, w=0.06, depth=0.2))
    court = W.mat('Court', '#9C8C70', rough=0.9, var=0.2, var_scale=0.5)
    ashlar = W.mat('Ashlar', '#CDBB98', rough=0.8, var=0.08, var_scale=0.08,
                   courses=dict(h=0.6, w=0.02, depth=0.15, vjoint=1.3, block_var=0.05), dirt=0.2)
    paving = W.mat('Paving', '#D9CFBC', rough=0.55, var=0.05, var_scale=0.2,
                   courses=dict(h=1e6, w=0, depth=0))
    temple_m = W.mat('TempleStone', '#E2D8C4', rough=0.55, var=0.05, var_scale=0.2, sss=0.05)
    ground = W.mat_ground('Ground', ['#B49E78', '#9E8A60', '#8A7D55'], scale=0.004, detail_scale=0.08,
                          slope_rock='#BDAE90', bump=0.25, bump_scale=0.6, low=(1.2, 3.0, '#CDBB94', '#C1AE88'))
    caria_m = W.mat_ground('Caria', ['#6E7A5A', '#5B6648', '#7A7560'], scale=0.0006, detail_scale=0.004,
                           slope_rock='#8C8470', bump=0.2)
    sea = W.mat_water('Sea', color='#1B5F6A', rough=0.15, wave_scale=0.5, wave_strength=1.4, anim_speed=0.03)
    wood = W.mat('Wood', '#5E412A', 0.7, var=0.2, var_scale=6)
    hullpaint = W.mat('HullPitch', '#3A2A1E', 0.5, var=0.2, var_scale=3, var_color='#5A4030')
    linen = W.mat('Linen', '#E6DCC4', 0.85, translucent=0.25, var=0.08, var_scale=3)
    bark = W.mat('Bark', '#5A4A3A', 0.9)
    cyp_leaf = W.mat_leaf('CypressLeaf', '#2C3F25', 0.25, var_color='#3B5230')
    olive_leaf = W.mat_leaf('OliveLeaf', '#7A8660', 0.3, var_color='#95A07A')
    pine_leaf = W.mat_leaf('PineLeaf', '#3E5530', 0.25, var_color='#566B3A')
    shrub_leaf = W.mat_leaf('Phrygana', '#7D7A4E', 0.2, var_color='#6A7044')

    # ---------------- terrain & sea ----------------
    W.terrain('Rhodes', height_fn, half_extent=9000, n=660, center=(-800, -1500), mat=ground, core=0.08, power=2.6)
    W.terrain('Caria', caria_fn, half_extent=40000, n=260, center=(0, 40000), mat=caria_m, core=0.5, power=1.5)
    W.water_plane('Sea', 140000, 0.0, sea)
    # the sheltered harbour basins: finer chop, a little more blue-green, less mirror-like
    harb = W.mat_water('Harbour', color='#1E6A70', rough=0.2, wave_scale=1.6, wave_strength=1.6, anim_speed=0.04)
    W.water_plane('Mandraki', 420, 0.04, harb, loc=(440, 420))
    W.water_plane('GreatHarbour', 520, 0.04, harb, loc=(560, -400))

    # far-ridge sun occluder (shot 2 only): casts the Carian mountains' shadow over the town
    import bmesh as _b
    bmo = _b.new()
    sd = W.sun_vector(0, SUN_AZ)
    ctr = sd * 6000
    side = Vector((sd.y, -sd.x, 0))
    H = 70 + 6000 * math.tan(math.radians(1.0))
    for p in (ctr - side * 5000 + Vector((0, 0, -100)), ctr + side * 5000 + Vector((0, 0, -100)),
              ctr + side * 5000 + Vector((0, 0, H)), ctr - side * 5000 + Vector((0, 0, H))):
        bmo.verts.new(p)
    bmo.faces.new(bmo.verts[:])
    occ = W.bm_to_obj('SunOccluder', bmo, W.mat('occ', '#000000', 1.0))
    for attr in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
        setattr(occ, attr, False)
    occ.hide_render = True

    # ---------------- the Colossus on its pedestal ----------------
    statue = make_colossus(bronze)
    make_pedestal(marble, marble_dark)
    ruin_m = mat_bronze('BronzeWeathered', base='#6E5236', hi='#8A6440', recess='#2A1C12', green='#4F8A6E',
                        green_amt=0.75, rough=0.45)
    make_ruin(statue, ruin_m)

    # ---------------- Helios sanctuary (temenos) ----------------
    sanct = W.coll('Sanctuary')
    W.box('TemenosPaving', (150, 150, 2.0), (0, 0, ZS - 0.95), paving, sanct)
    # retaining wall of the terrace (downhill sides)
    for (cx, cy, sx, sy) in [(0, -76, 154, 3), (0, 76, 154, 3), (76, 0, 3, 154), (-76, 0, 3, 154)]:
        W.box('TemenosWall', (sx, sy, 22), (cx, cy, ZS - 10.4), ashlar, sanct)
    # stoas along the west and south sides (behind the statue)
    stoa('StoaW', -66, -60, -66, 60, ZS, 10, 7.0, limestone, roof, sanct)
    stoa('StoaS', 60, -66, -60, -66, ZS, 10, 7.0, limestone, roof, sanct)
    # altar of Helios in front of the statue
    ax_, ay_, _ = local_dir(0, 34, 0)
    W.box('Altar', (8, 4, 1.6), (ax_, ay_, ZS + 0.8), marble, sanct, rot=(0, 0, ROT))
    W.box('AltarTop', (8.6, 4.6, 0.3), (ax_, ay_, ZS + 1.75), marble, sanct, rot=(0, 0, ROT))
    # propylon (gateway) on the east side, with steps down into the town
    W.box('Propylon', (6, 16, 8), (73, 30, ZS + 4), limestone, sanct)
    W.box('PropylonRoof', (8, 18, 1.2), (73, 30, ZS + 8.6), roof, sanct)

    # ---------------- the town: Hippodamian grid (NNE-SSW) ----------------
    town = W.coll('Town')
    ochre = W.mat('LimestoneWarm', '#CBB58D', rough=0.8, var=0.12, var_scale=0.2, dirt=0.2)
    tmats = [[limestone, roof, court], [whitewash, roof, court], [ochre, roof, court]]
    templates = []
    for i in range(14):
        kind = ['court', 'court', 'court', 'hip', 'flat'][i % 5]
        lx = rnd.uniform(12, 18); ly = rnd.uniform(12, 17)
        h = rnd.choice([4.2, 4.6, 6.5, 7.2])
        t = make_house('HouseT%d' % i, tmats[i % 3], kind, lx, ly, h, i)
        W.hide_template(t)
        templates.append(t)
    ga = math.radians(-18)                # grid axis: NNE
    ca, sa = math.cos(ga), math.sin(ga)
    bx, by = 52.0, 102.0                  # blocks ~ 50 x 100 m incl. streets
    cand = []; plots = []
    for i in range(-60, 30):
        for jj in range(-22, 18):
            u = i * bx; v = jj * by
            cx_ = u * ca - v * sa; cy_ = u * sa + v * ca
            if not in_poly(cx_, cy_, CITY_POLY):
                continue
            if rnd.random() < 0.12:            # open plots: gardens, small shrines
                plots.append((cx_, cy_))
                continue
            for hx in ((12.5,) if i % 6 == 0 else (-12.5, 12.5)):   # wide avenues every 6th block
                for hy in (-37.5, -12.5, 12.5, 37.5):
                    if rnd.random() < 0.08:
                        continue
                    lu, lv = u + hx + rnd.uniform(-1.5, 1.5), v + hy + rnd.uniform(-1.5, 1.5)
                    x = lu * ca - lv * sa; y = lu * sa + lv * ca
                    if x * x + y * y < 95 ** 2:
                        continue
                    if (x - MONTE[0]) ** 2 / 500 ** 2 + (y - MONTE[1]) ** 2 / 620 ** 2 < 1:
                        continue
                    cand.append((x, y))
    cand = np.array(cand)
    zz = height_fn(cand[:, 0], cand[:, 1]); dd = land_dist(cand[:, 0], cand[:, 1])
    nh = 0
    for (x, y), z, d in zip(cand, zz, dd):
        if z < 1.4 or d < 14:
            continue
        t = rnd.choice(templates)
        W.instance(t, (float(x), float(y), float(z)), (0, 0, ga + rnd.choice([0, math.pi])), rnd.uniform(0.9, 1.1), town)
        nh += 1
    print('houses', nh)

    # ---------------- walls, moles, towers, ship sheds ----------------
    fort = W.coll('Fortifications')
    bm = bmesh.new()
    wall_run(bm, WALL, 4.2, 10.0, 55, 8.5, 16.0)
    W.bm_to_obj('CityWall', bm, [ashlar, roof], fort)

    def mole(name, pts, width=12, h=2.6):
        bm = bmesh.new()
        wall_run(bm, pts, width, h, 1e9, 1, 1, step=20, zfn=lambda x, y: 0.6)
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); ang = math.atan2(y1 - y0, x1 - x0)
            # breakwater rubble on the seaward side + parapet wall
            _cube(bm, ((x0 + x1) / 2, (y0 + y1) / 2, -2.0), (L, width + 8, 4.4), 0, ang)
        o = W.bm_to_obj(name, bm, [ashlar, roof], fort)
        return o

    # Mandraki: long eastern mole (St Nicholas) and northern mole, towers at the heads
    mole('MandrakiE', [(520, 140), (560, 330), (600, 540)])
    mole('MandrakiN', [(290, 610), (420, 640), (515, 630)])
    mole('GreatHarbourN', [(530, -80), (640, -200), (740, -330)])
    mole('GreatHarbourS', [(330, -760), (520, -640), (700, -480)])
    for (x, y, s, h) in [(600, 548, 13, 22), (522, 632, 11, 18), (744, -336, 12, 20), (706, -474, 12, 20),
                         (560, 330, 9, 13), (420, 640, 9, 12)]:
        W.box('MoleTower', (s, s, h + 2), (x, y, h / 2 - 1), ashlar, fort)
        W.box('MoleTowerTop', (s + 1.2, s + 1.2, 1.0), (x, y, h + 0.3), ashlar, fort)
        W.merlons('MoleMerlons', s, 'X', h + 0.8, (x, y - s / 2 + 0.4, 0), ashlar, h=1.2, w=1.0, gap=0.9, depth=0.7,
                  stepped=False, collection=fort)
    # quays along the harbour fronts
    for (x0, y0, x1, y1) in [(300, 180, 300, 610), (330, -700, 340, -160), (340, -160, 540, -70)]:
        L = math.hypot(x1 - x0, y1 - y0); ang = math.atan2(y1 - y0, x1 - x0)
        W.box('Quay', (L, 16, 3.0), ((x0 + x1) / 2, (y0 + y1) / 2, 0.4), ashlar, fort, rot=(0, 0, ang))
    # ship sheds (neosoikoi) on the Mandraki shore: long gabled slipways running into the water
    shed = bmesh.new()
    _cube(shed, (0, 0, 2.0), (40, 0.8, 8.0), 0)
    _gable(shed, (0, 3.4, 6.0), 40, 7.6, 2.2, 'X', mi=1, over=0.3)
    _cube(shed, (0, 3.4, -0.8), (40, 6.0, 1.2), 2)
    shed_t = W.bm_to_obj('ShipShed', shed, [limestone, roof, court]); W.hide_template(shed_t)
    for k in range(18):
        y = 220 + k * 7.6
        if 380 < y < 400:
            continue
        W.instance(shed_t, (300 - 6, y, 0.0), (0, 0, 0), 1.0, fort)

    # ---------------- acropolis on Monte Smith ----------------
    acro = W.coll('Acropolis')
    tz = hz(MONTE[0], MONTE[1] - 60)
    W.box('ApolloTerrace', (60, 90, 14), (MONTE[0], MONTE[1] - 60, tz - 6), ashlar, acro)
    doric_temple('ApolloPythios', MONTE[0], MONTE[1] - 60, tz + 1.0, 6, 11, 8.5, math.radians(-8), temple_m, roof, acro)
    az_ = hz(MONTE[0] + 60, MONTE[1] + 330)
    W.box('AthenaTerrace', (70, 60, 12), (MONTE[0] + 60, MONTE[1] + 330, az_ - 5), ashlar, acro)
    doric_temple('AthenaPolias', MONTE[0] + 60, MONTE[1] + 330, az_ + 1.0, 6, 12, 9.5, math.radians(10), temple_m, roof, acro)
    # stadium (~200 m) and small theatre on the east foot of the hill
    sx_, sy_ = MONTE[0] + 380, MONTE[1] - 80
    sz_ = hz(sx_, sy_)
    W.box('StadiumTrack', (36, 210, 3), (sx_, sy_, sz_ - 1.2), W.mat('Track', '#C9B48C', 0.95), acro)
    for s in (-1, 1):
        o = W.battered_box('StadiumSeats', 14, 214, 7, 30, (sx_ + s * 25, sy_, sz_ - 1.0), limestone, acro)
    th_x, th_y = MONTE[0] + 330, MONTE[1] + 150
    thz = hz(th_x, th_y)
    W.lathe('Odeion', [(8, thz + 0.3), (8, thz + 0.5), (26, thz + 9), (27, thz + 9), (27, thz - 3), (8, thz - 3)],
            segs=24, mat=limestone, collection=acro).location = (th_x, th_y, 0)

    # ---------------- vegetation ----------------
    veg = W.coll('Vegetation')
    cyp = [W.make_tree('Cypress%d' % i, height=rnd.uniform(12, 17), crown_r=1.6, kind='cypress', seed=i,
                       mats=(bark, cyp_leaf)) for i in range(3)]
    oli = [W.make_tree('Olive%d' % i, height=rnd.uniform(5, 7), crown_r=3.4, kind='olive', seed=10 + i,
                       mats=(bark, olive_leaf)) for i in range(3)]
    pin = [W.make_tree('Pine%d' % i, height=rnd.uniform(12, 16), crown_r=4.5, kind='broadleaf', seed=20 + i,
                       mats=(bark, pine_leaf), crown_flat=0.55) for i in range(3)]
    shr = [W.make_tree('Shrub%d' % i, height=1.2, crown_r=1.0, kind='olive', seed=30 + i, mats=(bark, shrub_leaf),
                       clumps=5) for i in range(2)]
    for o in cyp + oli + pin + shr:
        W.hide_template(o)

    def fast_scatter(tmpls, xs, ys, seed, scale, coll, keep=None):
        r_ = random.Random(seed)
        xs = np.asarray(xs); ys = np.asarray(ys)
        z = height_fn(xs, ys); d = land_dist(xs, ys)
        n = 0
        for x, y, zz_, dd_ in zip(xs, ys, z, d):
            if dd_ < 20 or (keep is not None and not keep(x, y)):
                continue
            W.instance(r_.choice(tmpls), (float(x), float(y), float(zz_) - 0.1), (0, 0, r_.uniform(0, 6.28)),
                       r_.uniform(*scale), coll)
            n += 1
        return n
    nr = np.random.default_rng(3)
    xs = nr.uniform(-4500, 600, 6000); ys = nr.uniform(-6000, 1500, 6000)
    cityk = lambda x, y: (not in_poly(x, y, CITY_POLY)) or nr.random() < 0.05
    fast_scatter(oli * 3 + pin * 2 + cyp, xs[:3000], ys[:3000], 3, (0.8, 1.25), veg, cityk)
    fast_scatter(shr, xs[3000:4600], ys[3000:4600], 4, (0.7, 1.6), veg, cityk)
    # trees in the open plots of the town
    px = []; py = []
    for (cx_, cy_) in plots:
        for k in range(5):
            px.append(cx_ + nr.uniform(-22, 22)); py.append(cy_ + nr.uniform(-45, 45))
    fast_scatter(cyp + oli + oli, px, py, 7, (0.8, 1.1), veg)

    def monte(r_):
        a = r_.uniform(0, 6.283); rr = math.sqrt(r_.random()) * 600
        return MONTE[0] + math.cos(a) * rr * 0.8, MONTE[1] + math.sin(a) * rr
    W.scatter(pin + cyp + oli, 260, monte, height_fn, seed=5, scale=(0.8, 1.2), collection=veg,
              avoid_fn=lambda x, y: (abs(x - MONTE[0]) < 45 and abs(y - MONTE[1] + 60) < 60) or
              (abs(x - MONTE[0] - 60) < 45 and abs(y - MONTE[1] - 330) < 45))
    # sacred grove in the temenos: cypresses along the stoas, olives near the altar
    for k in range(9):
        W.instance(cyp[k % 3], (-56, -50 + k * 12.5, ZS), (0, 0, k), rnd.uniform(0.85, 1.05), veg)
        W.instance(cyp[(k + 1) % 3], (-50 + k * 12.5, -56, ZS), (0, 0, k), rnd.uniform(0.85, 1.05), veg)
    for k in range(6):
        a = math.radians(FACE_AZ + 50 + k * 16)
        W.instance(oli[k % 3], (math.sin(a) * 52, math.cos(a) * 52, ZS), (0, 0, k), rnd.uniform(0.9, 1.1), veg)

    # ---------------- ships ----------------
    ships = W.coll('Ships')
    smats = dict(wood=hullpaint, sail=linen)
    mmats = dict(wood=wood, sail=linen)

    rope = W.mat('Rope', '#6E5E44', 0.9)
    ram_m = W.mat('RamBronze', '#8A6A3E', 0.35, metal=1.0)
    paint_m = W.mat('ShipPaint', '#8C3A2A', 0.6, var=0.1, var_scale=2)       # red-ochre wale and posts
    wood_g = W.mat('GalleyWood', '#4E3826', 0.6, var=0.25, var_scale=2, var_color='#6E5034')
    shipm = dict(galley=dict(wood=wood_g, sail=linen, rope=rope, ram=ram_m, paint=paint_m),
                 merchant=dict(wood=wood, sail=linen, rope=rope, ram=ram_m, paint=paint_m))

    def ship(name, kind, length, pos, heading_deg, speed=0.0, sail=True, oars=0, cargo=None, brace=25.0):
        b = make_ship(name, kind, length, shipm[kind], sail=sail, oars=oars, cargo=cargo, brace_deg=brace,
                      collection=ships)
        hd = math.radians(heading_deg)          # compass heading
        b.rotation_euler = (0, 0, math.pi / 2 - hd)
        x, y = pos
        b.location = (x, y, 0.0)
        if speed > 0:
            b.keyframe_insert('location', frame=1)
            b.location = (x + math.sin(hd) * speed * 15, y + math.cos(hd) * speed * 15, 0.0)
            b.keyframe_insert('location', frame=361)
            W._linear_fcurves(b)
        return b
    # trihemiolia rowing past the harbour mouth at dawn (shot 1) and a squadron in Mandraki
    ship('Trihemiolia1', 'galley', 30, (1668, 2842), 300, speed=4.0, sail=True, oars=26, brace=-35)
    ship('DawnMerchant', 'merchant', 22, (1980, 3260), 280, speed=2.5, sail=True, brace=-30)
    ship('DawnMerchant2', 'merchant', 18, (1500, 3400), 250, speed=2.5, sail=True, brace=-25)
    ship('Trihemiolia2', 'galley', 28, (2200, 3600), 285, speed=4.0, sail=False, oars=24)
    for k, (x, y, hd) in enumerate([(380, 470, 270), (400, 510, 265), (430, 300, 200), (470, 420, 20),
                                    (360, 250, 275), (365, 290, 272), (455, 560, 300), (340, 560, 268),
                                    (410, 445, 250)]):
        ship('Galley%d' % k, 'galley', rnd.uniform(26, 32), (x, y), hd, speed=0.8 if k == 3 else 0.0,
             sail=k in (3, 8), oars=22)
    # merchantmen with square sails (no lateen!) arriving in the Great Harbour and at sea
    for k, (x, y, hd, spd) in enumerate([(820, 120, 215, 2.0), (1100, 700, 230, 2.5), (1500, -300, 260, 2.0),
                                         (2400, 1500, 240, 2.5), (950, -600, 300, 1.5), (3200, 600, 250, 2.5),
                                         (600, -330, 210, 0.0), (430, -420, 120, 0.0), (585, 610, 222, 1.2),
                                         (760, 760, 205, 2.0), (500, 470, 180, 0.0)]):
        ship('Merchant%d' % k, 'merchant', rnd.uniform(16, 24), (x, y), hd, speed=spd, sail=spd > 0,
             cargo='#9A6A42' if k % 2 else None)

    # ---------------- people ----------------
    people = W.coll('People')
    mc = {}
    skins = ['#B07A55', '#9A6644', '#C08A66', '#8C5A3C']
    cloths = ['#D9CDB3', '#9E3B2E', '#3F5A7A', '#D9A441', '#D9CDB3', '#E6DCC4']
    figs = []
    specs = [('himation', None), ('chiton', 'petasos'), ('tunic', 'cap'), ('himation', None), ('chiton', None),
             ('tunic', 'cap'), ('himation', 'petasos'), ('chiton', None)]
    for i, (g, hg) in enumerate(specs):
        female = i in (4, 7)
        p = W.make_person('Rhodian%d' % i, rnd.uniform(1.66, 1.8) if not female else rnd.uniform(1.58, 1.66),
                          skin=rnd.choice(skins), garment=g, cloth=rnd.choice(cloths), cloth2=rnd.choice(cloths) if g == 'himation' else None,
                          hair='#2A1E16', headgear=hg, headgear_color='#8C7350', female=female, mats_cache=mc,
                          collection=people, seed=40 + i)
        figs.append(W.bake_person(p, 'RhodianB%d' % i))
    for f in figs:
        W.hide_template(f)
    # pilgrims at the foot of the pedestal and around the altar
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(13, 40)
        x, y = math.cos(a) * rr, math.sin(a) * rr
        if abs(x) < 11.5 and abs(y) < 11.5:
            continue
        W.instance(rnd.choice(figs), (x, y, ZS), (0, 0, rnd.uniform(0, 6.3)), 1.0, people)
    # a group by the pedestal front (scale for the worm's-eye shot)
    for k in range(7):
        x, y, _ = local_dir(-25 + k * 7, 12.6 + (k % 2) * 1.5, 0)
        W.instance(figs[k % len(figs)], (x, y, ZS), (0, 0, math.radians(180 - FACE_AZ + 180 + rnd.uniform(-40, 40))), 1.0, people)
    walkers = []
    for k in range(4):
        p = W.make_person('Walker%d' % k, rnd.uniform(1.68, 1.78), skin=rnd.choice(skins), garment=['chiton', 'himation', 'tunic', 'chiton'][k],
                          cloth=cloths[k], headgear=[None, 'petasos', 'cap', None][k], headgear_color='#8C7350',
                          mats_cache=mc, collection=people, seed=80 + k)
        a0 = math.radians(FACE_AZ - 60 + k * 9)
        p0 = (math.sin(a0) * (30 + k * 2), math.cos(a0) * (30 + k * 2), ZS)
        p1 = (math.sin(a0 + 0.9) * (16 + k), math.cos(a0 + 0.9) * (16 + k), ZS)
        W.walk(p, [p0, p1], speed=1.1)
        for fc in W.fcurves_of(p):
            if fc.data_path == 'location' and fc.array_index == 2:
                for kp in fc.keyframe_points:
                    kp.co.y = ZS
    # dockworkers and sailors on the Mandraki quay
    for k in range(60):
        x = rnd.uniform(303, 312); y = rnd.uniform(200, 600)
        W.instance(rnd.choice(figs), (x, y, 1.9), (0, 0, rnd.uniform(0, 6.3)), 1.0, people)
    for k in range(40):
        x = rnd.uniform(-60, 60); y = rnd.uniform(-60, 60)
        if abs(x) < 12 and abs(y) < 12:
            continue
        W.instance(rnd.choice(figs), (x, y, ZS), (0, 0, rnd.uniform(0, 6.3)), 1.0, people)

    # ---------------- gulls ----------------
    for i in range(10):
        root, wings = W.make_bird('Gull%d' % i, span=1.35, color='#E9E7E1')
        if i < 5:
            W.fly_circle(root, wings, (rnd.uniform(-20, 20), rnd.uniform(-20, 20)), rnd.uniform(28, 55),
                         ZTOP + rnd.uniform(18, 34), period_s=rnd.uniform(14, 22), phase=rnd.uniform(0, 6.3),
                         glide=True, flap_hz=0.6)
        else:
            W.fly_circle(root, wings, (rnd.uniform(380, 520), rnd.uniform(300, 560)), rnd.uniform(25, 60),
                         rnd.uniform(10, 30), period_s=rnd.uniform(14, 22), phase=rnd.uniform(0, 6.3),
                         glide=True, flap_hz=0.6)

    return make_shots()


def make_shots():
    head = to_world((0, 0, 1.70))
    chest = to_world((0, 0, 1.30))
    mid = to_world((0, 0, 0.95))
    hand = to_world((-0.05, -0.21, 1.74))
    toes = to_world((0.0, -0.20, 0.02))
    shots = [
        # 1: pre-dawn, low over the waves NE of the town; a trihemiolia rows across the dawn glow
        W.Shot('predawn', 0, 8, [(0, (1580, 2700, 3.2), (2300, 3900, 30), 24),
                                 (8, (1610, 2790, 2.6), (2330, 3950, 34), 24)],
               setup=light(-1.2, strength=0.0, sky=0.55, exposure=1.2,
                           fog=dict(dist=9000, color='#5F6A7C', strength=1.0, maxf=0.7, start=400))),
        # 2: sunrise, 85 mm across Mandraki: the crown and body catch the first ray, the town in shadow
        W.Shot('sunrise', 8, 9, [(0, (345, 372, 42.0), tuple(chest + Vector((0, 0, 3))), 85),
                                 (9, (338, 364, 43.0), tuple(chest - Vector((0, 0, 4))), 85)],
               setup=light(1.0, strength=7.0, kelvin=3000, sky=0.17, exposure=0.6, occluder=True,
                           elev_end=1.29, frames=216,
                           fog=dict(dist=7000, color='#9B9AA6', strength=1.0, maxf=0.8, start=300))),
        # 3: crane up over the Mandraki mole: sails, towers, roofs, the statue above the town
        W.Shot('harbour', 17, 10, [(0, (560, 760, 10), (60, 60, 36), 60),
                                   (10, (545, 725, 44), (0, 0, 54), 60)],
               setup=light(3.5, strength=5.5, kelvin=3300, sky=0.2, exposure=0.4, fog=FOG_DAY)),
        # 4: worm's-eye: people at the plinth, tilt up past toes and drapery to the shading hand
        W.Shot('scale', 27, 10, [(0, local_dir(-18, 17, ZS + 1.4), (toes.x, toes.y, ZS + 3.0), 18),
                                 (4, local_dir(-16, 16.5, ZS + 1.5), tuple(toes + Vector((0, 0, 8))), 18),
                                 (10, local_dir(-12, 16, ZS + 1.7), tuple(hand), 18)],
               setup=light(4.5, strength=5.5, kelvin=3400, sky=0.2, exposure=0.3, fog=FOG_DAY)),
        # 5: 135 mm orbit around the crowned head
        W.Shot('crown', 37, 9, [(0, local_dir(-25, 95, head.z - 3), tuple(head + Vector((0, 0, 1.5))), 135),
                                (9, local_dir(15, 95, head.z - 4), tuple(head + Vector((0, 0, 1.5))), 135)],
               setup=light(5.0, strength=5.5, kelvin=3500, sky=0.2, exposure=0.2, fog=FOG_DAY)),
        # 6: pull-back & rise: statue, town and the acropolis on Monte Smith
        W.Shot('reveal', 46, 9, [(0, local_dir(8, 95, ZS + 28), tuple(mid), 35),
                                 (9, local_dir(6, 185, ZS + 58), (-170, -100, 46), 35)],
               setup=light(6.0, strength=5.5, kelvin=3600, sky=0.2, exposure=0.2, fog=FOG_DAY)),
        # 7: coda -- after the earthquake of c. 226 BCE: broken at the knees, lying where it fell (dusk)
        W.Shot('coda', 55, 5, [(0, local_dir(-38, 58, ZS + 14), local_dir(10, 12, ZS + 11), 22),
                               (5, local_dir(-48, 64, ZS + 17), local_dir(10, 12, ZS + 12), 22)],
               setup=light(2.5, az=295, strength=4.0, kelvin=2600, sky=0.12, exposure=0.6, show_ruin=True,
                           fog=dict(dist=6000, color='#8C7A78', strength=1.0, maxf=0.8, start=300))),
    ]
    return shots
