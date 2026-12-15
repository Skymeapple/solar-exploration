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
PED_H = 12.0
ZTOP = ZS + PED_H              # top of the pedestal = statue sole level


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
    v = Vector(p) * SCALE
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
HEAD_R = Vector((0.079, 0.099, 0.1125))


def make_head(bronze):
    """Sculpted head: a dense ellipsoid displaced into brow, eye sockets, nose, lips, chin, jaw."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=72, radius=1.0)
    for v in bm.verts:
        d = v.co.normalized()
        x, y, z = d
        # jaw taper: lower half narrows toward the chin, back of jaw pulled in
        sx = 1.0; sy = 1.0
        if z < 0:
            t = -z
            sx *= 1 - 0.30 * t ** 1.6
            if y > 0:
                sy *= 1 - 0.45 * t ** 1.3
            else:
                sy *= 1 - 0.10 * t ** 2
        if z > 0.2:                       # slightly fuller crown
            sx *= 1.0 + 0.03 * (z - 0.2)
        # flatten the face a little
        if y < 0:
            sy *= 1 - 0.10 * max(0.0, -y) ** 3
        p = Vector((x * sx, y * sy, z))
        wf = max(0.0, min(1.0, (-y - 0.25) / 0.45))      # weight: front of the head
        disp = 0.0
        if wf > 0:
            ax = abs(x)
            disp += -0.09 * _gauss(ax, z, 0.36, 0.10, 0.16, 0.09)          # eye sockets
            disp += 0.035 * _gauss(ax, z, 0.36, 0.09, 0.10, 0.045)           # eyeball / lids
            disp += 0.05 * _gauss(ax, z, 0.30, 0.23, 0.30, 0.07)           # brow ridge
            # nose: bridge -> tip
            if -0.40 < z < 0.22:
                prof = (0.22 - z) / 0.48 if z > -0.26 else max(0.0, 1 - (-0.26 - z) / 0.12)
                disp += 0.30 * prof ** 1.3 * math.exp(-(x / (0.07 + 0.06 * max(0, -z))) ** 2)
            disp += 0.06 * _gauss(ax, z, 0.13, -0.31, 0.07, 0.06)          # nostril wings
            disp += 0.06 * _gauss(x, z, 0.0, -0.48, 0.22, 0.05)            # upper lip
            disp += -0.04 * _gauss(x, z, 0.0, -0.535, 0.24, 0.018)         # mouth line
            disp += 0.055 * _gauss(x, z, 0.0, -0.60, 0.17, 0.05)           # lower lip
            disp += -0.03 * _gauss(x, z, 0.0, -0.68, 0.18, 0.04)           # labiomental groove
            disp += 0.09 * _gauss(x, z, 0.0, -0.82, 0.22, 0.10)            # chin
            disp += 0.04 * _gauss(ax, z, 0.55, -0.08, 0.15, 0.12)          # cheekbones
            disp *= wf
        # ears
        disp += 0.10 * _gauss(abs(x), y, 0.97, 0.05, 0.08, 0.14) * math.exp(-((z + 0.05) / 0.22) ** 2) * (1 if abs(x) > 0.8 else 0)
        n = p.normalized()
        p = p + n * disp
        v.co = Vector((HEAD_C.x + p.x * HEAD_R.x, HEAD_C.y + p.y * HEAD_R.y, HEAD_C.z + p.z * HEAD_R.z))
    ob = W.bm_to_obj('ColossusHead', bm, bronze, smooth=True)
    return ob


def make_hair(bronze):
    """Wind-swept anastole: a cap over the scalp with tangent locks, fused and smoothed."""
    bm = bmesh.new()
    rnd = random.Random(6)
    ell(bm, HEAD_C + Vector((0, 0.010, 0.022)), (HEAD_R.x * 1.04, HEAD_R.y * 1.02, HEAD_R.z * 0.93), u=32, v=20)
    for k in range(170):
        th = rnd.uniform(0, 2 * math.pi)
        ph = rnd.uniform(-0.35, 1.25)
        d = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph)))
        if d.y < -0.35 and d.z < 0.45:          # keep the face & forehead clear
            continue
        if d.z < -0.25 and d.y < 0.3:
            continue
        p = HEAD_C + Vector((0, 0.010, 0.022)) + Vector((d.x * HEAD_R.x * 1.06, d.y * HEAD_R.y * 1.03, d.z * HEAD_R.z * 0.95))
        nrm = Vector((d.x / HEAD_R.x, d.y / HEAD_R.y, d.z / HEAD_R.z)).normalized()
        # lock direction: swept up and back from the forehead (anastole), down at the back
        flow = Vector((0, 0.6, 1.0)) if d.y < 0 else Vector((d.x * 0.5, 0.4, -1.0))
        flow += Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3), 0))
        t = (flow - nrm * flow.dot(nrm)).normalized()
        b = nrm.cross(t)
        M = Matrix((t, b, nrm)).transposed().to_4x4()
        M.translation = p
        L = rnd.uniform(0.020, 0.032)
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0,
                                  matrix=M @ Matrix.Diagonal((L, L * 0.55, 0.011, 1)))
    # central forelocks lifting off the forehead
    for s in (-1.0, -0.35, 0.35, 1.0):
        ell(bm, HEAD_C + Vector((s * 0.026, -0.088, 0.088)), (0.020, 0.014, 0.030), rot=(-35, s * 20, 0), u=12, v=8)
    ob = W.bm_to_obj('ColossusHair', bm, bronze, smooth=True)
    return _remesh_smooth(ob, 0.0028, 4, 0.5)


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
    j('pelvis', (0, 0.008, 0.950), (0.142, 0.106))
    j('abd_lo', (0, 0.000, 1.035), (0.136, 0.098))
    j('waist', (0, 0.002, 1.115), (0.134, 0.094))
    j('ribs_lo', (0, 0.002, 1.205), (0.146, 0.102))
    j('chest', (0, 0.006, 1.315), (0.165, 0.110))
    j('chest_up', (0, 0.014, 1.415), (0.158, 0.098))
    j('neck_b', (0, 0.024, 1.505), (0.066, 0.064))
    j('neck', (0, 0.014, 1.570), (0.058, 0.058))
    j('neck_t', (0, 0.010, 1.630), (0.052, 0.056))
    chain('pelvis', 'abd_lo', 'waist', 'ribs_lo', 'chest', 'chest_up', 'neck_b', 'neck', 'neck_t')
    for s, nm in ((-1, 'R'), (1, 'L')):
        j('clav' + nm, (s * 0.100, 0.010, 1.462), (0.058, 0.056))
        j('sh' + nm, (s * 0.190, 0.014, 1.448), (0.060, 0.058))
        E.append((idx['chest_up'], idx['clav' + nm])); chain('clav' + nm, 'sh' + nm)
    # --- right arm raised, hand shading the eyes (figure's right = -X)
    j('uarmR', (-0.250, -0.100, 1.522), (0.050, 0.048))
    j('elbR', (-0.298, -0.212, 1.598), (0.037, 0.037))
    j('farmR', (-0.240, -0.222, 1.655), (0.042, 0.038))
    j('wrR', (-0.122, -0.224, 1.726), (0.028, 0.021))
    j('handR', (-0.050, -0.214, 1.748), (0.038, 0.014))
    j('fingR', (0.028, -0.198, 1.746), (0.031, 0.010))
    chain('shR', 'uarmR', 'elbR', 'farmR', 'wrR', 'handR', 'fingR')
    j('thR', (-0.066, -0.236, 1.722), (0.012, 0.012))
    E.append((idx['handR'], idx['thR']))
    # --- left arm lowered, forearm forward carrying the himation
    j('uarmL', (0.220, 0.024, 1.310), (0.050, 0.050))
    j('elbL', (0.248, 0.032, 1.168), (0.038, 0.038))
    j('farmL', (0.260, -0.048, 1.120), (0.042, 0.039))
    j('wrL', (0.276, -0.165, 1.062), (0.029, 0.021))
    j('handL', (0.284, -0.226, 1.042), (0.035, 0.016))
    j('fingL', (0.288, -0.270, 1.012), (0.027, 0.012))
    chain('shL', 'uarmL', 'elbL', 'farmL', 'wrL', 'handL', 'fingL')
    # --- legs: weight on the right, left knee relaxed and slightly forward
    legs = {
        'R': [(-0.086, 0.006, 0.925, 0.083), (-0.091, -0.006, 0.760, 0.076), (-0.088, -0.010, 0.600, 0.058),
              (-0.085, -0.014, 0.500, 0.049), (-0.082, 0.004, 0.380, 0.053), (-0.078, 0.016, 0.230, 0.038),
              (-0.075, 0.024, 0.090, 0.029)],
        'L': [(0.086, 0.006, 0.912, 0.083), (0.097, -0.018, 0.745, 0.076), (0.101, -0.032, 0.585, 0.058),
              (0.104, -0.040, 0.488, 0.049), (0.110, -0.020, 0.370, 0.053), (0.116, 0.000, 0.225, 0.038),
              (0.122, 0.012, 0.090, 0.029)],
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
        out = -0.01 if nm == 'R' else 0.03
        j('heel' + nm, (ax, ay + 0.035, 0.032), (0.030, 0.030))
        j('ball' + nm, (ax + out * 0.8, ay - 0.120, 0.024), (0.044, 0.022))
        j('toe' + nm, (ax + out, ay - 0.178, 0.016), (0.036, 0.014))
        E.append((idx[names[-1]], idx['heel' + nm]))
        E.append((idx[names[-1]], idx['ball' + nm]))
        chain('ball' + nm, 'toe' + nm)
    body = W.skeleton_statue('ColossusBody', J, E, R, bronze, subdiv=2)

    # --- anatomy: muscle masses, shallow and mostly embedded; fused with the body by voxel
    # remesh + smoothing (a low-pass that keeps broad planes and softens all junctions)
    bm = bmesh.new()
    for s in (-1, 1):
        ell(bm, (s * 0.078, -0.066, 1.365), (0.092, 0.034, 0.050), rot=(0, s * 16, s * 10))   # pectorals
        ell(bm, (s * 0.196, 0.010, 1.425), (0.052, 0.056, 0.070), rot=(0, s * -18, 0))       # deltoids
        ell(bm, (s * 0.108, 0.030, 1.255), (0.050, 0.074, 0.100), rot=(0, s * 8, 0))         # lats
        ell(bm, (s * 0.108, -0.004, 1.030), (0.036, 0.068, 0.058), rot=(0, s * -15, 0))      # iliac crest
        ell(bm, (s * 0.062, 0.050, 0.900), (0.068, 0.058, 0.080))                             # glutes
        ell(bm, (s * 0.072, 0.030, 1.500), (0.080, 0.048, 0.046), rot=(0, s * 22, 0))        # trapezius
    for row, z in enumerate((1.232, 1.166, 1.100)):
        for s in (-1, 1):
            ell(bm, (s * 0.034, -0.070 + 0.003 * row, z), (0.032, 0.026, 0.030))               # rectus abdominis
    ell(bm, (0, -0.068, 1.030), (0.054, 0.032, 0.044))
    for s, kx, ky in ((-1, -0.085, -0.014), (1, 0.104, -0.040)):
        hx = s * 0.092
        ell(bm, ((hx + kx) / 2, ky - 0.024, 0.705), (0.062, 0.056, 0.168), rot=(-3, s * 2, 0))  # quadriceps
        ell(bm, (kx - s * 0.024, ky - 0.016, 0.585), (0.038, 0.038, 0.056))                     # vastus medialis
        ell(bm, (kx + s * 0.004, ky + 0.028, 0.705), (0.056, 0.050, 0.150))                     # hamstrings
        ell(bm, (kx + s * 0.012, ky + 0.030, 0.380), (0.040, 0.042, 0.086))                     # calf lateral
        ell(bm, (kx - s * 0.012, ky + 0.028, 0.368), (0.040, 0.042, 0.080))                     # calf medial
    ell(bm, (-0.250, -0.108, 1.526), (0.042, 0.040, 0.086), rot=(52, 0, -32))   # right upper arm
    ell(bm, (-0.255, -0.222, 1.640), (0.038, 0.032, 0.076), rot=(0, 52, 0))      # right forearm
    ell(bm, (0.224, 0.018, 1.318), (0.046, 0.048, 0.092), rot=(0, -10, 0))       # left upper arm
    muscles = W.bm_to_obj('ColossusMuscles', bm, bronze, smooth=True)
    torso = W.join([body, muscles], 'ColossusTorso')
    _remesh_smooth(torso, 0.0045, 30, 0.5, simple=True)
    return [torso, make_head(bronze), make_hair(bronze)]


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
    L = 0.80 * 0.225                   # 0.8 x head height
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
        (1.100, 0.270, -0.102, 0.060, 0.120, 0.10, 0.9),
        (1.000, 0.280, -0.092, 0.066, 0.122, 0.16, 0.5),
        (0.840, 0.290, -0.070, 0.072, 0.120, 0.20, 0.2),
        (0.640, 0.298, -0.048, 0.078, 0.118, 0.22, 0.0),
        (0.440, 0.304, -0.028, 0.086, 0.116, 0.23, 0.0),
        (0.240, 0.310, -0.012, 0.094, 0.116, 0.23, 0.0),
        (0.080, 0.314, -0.002, 0.104, 0.118, 0.22, 0.0),
        (0.000, 0.316, 0.000, 0.110, 0.122, 0.20, 0.0),
    ]
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for zc, cx, cy, rx, ry, fa, tilt in prof:
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            f = 1 + fa * (0.55 * math.sin(th * 5 + ph[0] + zc * 1.5) + 0.30 * math.sin(th * 9 + ph[1] - zc * 2.5)
                          + 0.15 * math.sin(th * 14 + ph[2]))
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

def statue_materials():
    bronze = W.mat('Bronze', '#C08A4E', rough=0.25, metal=1.0, var=0.18, var_scale=6.0, var_color='#E2B27A',
                   courses=dict(h=1.5 / SCALE, w=0.10 / SCALE, depth=0.10, vjoint=1.5 / SCALE), coord='Object')
    marble = W.mat('Marble', '#E9E4D8', rough=0.38, spec=0.5, var=0.04, var_scale=0.3, sss=0.15,
                   sss_radius=(0.5, 0.45, 0.4), courses=dict(h=0.9, w=0.012, depth=0.08, vjoint=1.8, block_var=0.03))
    marble_dark = W.mat('MarbleStep', '#DDD6C6', rough=0.45, var=0.06, var_scale=0.4,
                        courses=dict(h=0.45, w=0.012, depth=0.08, vjoint=1.6, block_var=0.04), dirt=0.2)
    return bronze, marble, marble_dark
