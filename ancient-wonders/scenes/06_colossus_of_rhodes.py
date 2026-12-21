"""06 - The Colossus of Rhodes (Helios by Chares of Lindos), newly finished c. 280 BCE.

Built from research/06_colossus_of_rhodes.md.
Origin = centre of the statue's pedestal footprint, +Y north, +X east.
The statue stands on raised ground in the Helios sanctuary (upper town), ~450 m SW of the
Mandraki (naval) harbour, NOT on/astride a mole. Pose: upright, light contrapposto, feet close
together, himation over the left forearm falling to the base (third support), right hand raised
to shade the eyes, radiate crown of the Rhodian coin type (anastole hair, rays all round).
Fresh, polished warm bronze (no patina) on a 15 m white marble pedestal.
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
HEAD_R = Vector((0.086, 0.100, 0.1125))


EYE_N = (0.330, 0.070)            # normalised (|x|, z) of the eye centres (r5: 0.015 lower)
EYE_R = 0.112                     # eyeball radius, in units of HEAD_R.y (r6: 0.105 -> 0.112, larger eyes)
EYE_W = 1.30                      # r5: eye opening 1.3x wider (lids, orbit and the eyeball's width)
# r6 (history): the head is tilted back 6 deg and turned 8 deg toward the raised (right, -X) hand, about a
# pivot at the top of the neck; applied to the head, eyes, hair and crown after they are built
HEAD_PIV = Vector((0.0, 0.010, 1.575))
HEAD_M = (Matrix.Translation(HEAD_PIV) @ Matrix.Rotation(math.radians(-8.0), 4, 'Z') @
          Matrix.Rotation(math.radians(-6.0), 4, 'X') @ Matrix.Translation(-HEAD_PIV))


def _head_disp(x, y, z):
    """Sculpt displacement (radial, normalised units) of the Helios face at unit direction (x, y, z)."""
    wf = max(0.0, min(1.0, (-y - 0.20) / 0.40))
    disp = 0.0
    ax = abs(x)
    if wf > 0:
        g = _gauss
        disp += 0.048 * g(ax, z, 0.28, 0.235, 0.30, 0.060)          # brow ridge (r5b: softer)
        disp += 0.040 * g(ax, z, 0.06, 0.230, 0.10, 0.070)          # r5b: the brow flows into the nose bridge
        disp += 0.020 * g(ax, z, 0.12, 0.360, 0.20, 0.10)           # rounded frontal eminences
        disp += -0.140 * g(ax, z, EYE_N[0], EYE_N[1], 0.165 * 1.2, 0.085) # deep-set orbits (r5: deeper, wider)
        disp += -0.040 * g(ax, z, 0.20, 0.09, 0.05, 0.06)           # inner eye corner (r5b: deeper)
        disp += -0.040 * g(ax, z, 0.48, 0.07, 0.06, 0.05)           # outer eye corner (r6: deeper orbit, people)
        # upper lid: a fold over the top of the eyeball; lower lid: a softer rim
        disp += 0.040 * g(ax, z, EYE_N[0], EYE_N[1] + 0.058, 0.105 * EYE_W, 0.022)
        disp += 0.022 * g(ax, z, EYE_N[0] + 0.01, EYE_N[1] - 0.060, 0.10 * EYE_W, 0.020)
        # strong straight nose continuing the brow (no dip at the root)
        if -0.36 < z < 0.32:
            prof = (0.32 - z) / 0.60 if z > -0.28 else max(0.0, 1 - (-0.28 - z) / 0.08)
            wdt = 0.080 + 0.055 * max(0.0, -z)
            disp += 0.215 * prof * math.exp(-(x / wdt) ** 4)
        disp += 0.055 * g(ax, z, 0.115, -0.305, 0.06, 0.05)          # nostril wings
        disp += -0.030 * g(ax, z, 0.09, -0.335, 0.025, 0.02)         # nostrils
        disp += 0.040 * g(ax, z, 0.20, -0.36, 0.10, 0.08)            # nasolabial fullness
        disp += -0.022 * g(x, z, 0.0, -0.405, 0.04, 0.035)           # philtrum
        disp += 0.055 * g(x, z, 0.0, -0.475, 0.23, 0.044)            # full upper lip (bow; r6 +15 %)
        disp += -0.030 * g(ax, z, 0.07, -0.445, 0.04, 0.02)          # cupid's bow dip
        disp += -0.045 * g(x, z, 0.0, -0.522, 0.17, 0.014)           # lips slightly parted (~0.004 gap)
        disp += -0.032 * g(ax, z, 0.230, -0.512, 0.035, 0.028)       # mouth corners, r5: level (were drooping)
        disp += 0.018 * g(ax, z, 0.250, -0.585, 0.060, 0.045)        # fullness under the corners (no droop)
        disp += 0.076 * g(x, z, 0.0, -0.578, 0.20, 0.052)            # full lower lip (r6: +15 %)
        disp += -0.040 * g(x, z, 0.0, -0.665, 0.20, 0.030)           # labiomental groove
        disp += 0.060 * g(x, z, 0.0, -0.820, 0.38, 0.14)             # broad, soft rounded chin
        disp += 0.040 * g(x, z, 0.0, -0.770, 0.16, 0.07)             # r5b: chin pad
        disp += 0.012 * g(ax, z, 0.42, -0.62, 0.16, 0.14)            # jaw (r6: rounded corners, 0.035 -> 0.012)
        disp += 0.035 * g(ax, z, 0.40, -0.22, 0.20, 0.20)            # r6: round, fleshy cheeks
        disp += 0.060 * g(ax, z, 0.50, -0.24, 0.26, 0.22)            # full cheeks (youthful)
        # r5b: cheekbone and zygomatic planes: a ridge from under the outer eye back toward the ear,
        # a soft plane change below it, so the face is not one flat mask
        disp += 0.055 * g(ax, z, 0.56, -0.02, 0.16, 0.070)            # cheekbone (malar eminence)
        disp += 0.035 * g(ax, z, 0.78, 0.00, 0.14, 0.060)            # zygomatic arch toward the ear
        disp += -0.030 * g(ax, z, 0.62, -0.30, 0.10, 0.10)           # hollow under the cheekbone
        disp *= wf
    disp += 0.10 * g_ear(x, y, z)
    return disp


def g_ear(x, y, z):
    return _gauss(abs(x), y, 0.97, 0.05, 0.08, 0.14) * math.exp(-((z + 0.05) / 0.22) ** 2) * (1 if abs(x) > 0.8 else 0)


def _head_point(d):
    """Unit direction -> sculpted head surface point (figure units)."""
    x, y, z = d
    sx = 1.0; sy = 1.0
    if z < 0:                          # jaw: a full oval, back of the jaw pulled in
        t = -z
        sx *= 1 - 0.05 * t ** 2.2
        if y > 0:
            sy *= 1 - 0.45 * t ** 1.3
        else:
            sy *= 1 - 0.05 * t ** 2
    if y < 0:
        sy *= 1 - 0.08 * max(0.0, -y) ** 3
        # r4: mid-face ~12 % wider at the cheeks (full-cheeked youth of the Rhodian tetradrachms)
        sx *= 1 + 0.07 * math.exp(-((z + 0.15) / 0.30) ** 2) * min(1.0, -y * 2.0)   # r6: 0.12 -> 0.07
        # r6: the jaw tapers 10 % from the cheekbone to the chin (a fleshy oval, not a square mask)
        sx *= 1 - 0.10 * _smooth(-0.10, -0.85, z) * min(1.0, -y * 1.6)
        # r6: the face front turns back round the cheeks (no flat face plane with a 90 deg turn to the side)
        sy *= 1 - 0.10 * (1 - math.exp(-(x / 0.42) ** 2)) * _smooth(0.55, 0.20, z)
    p = Vector((x * sx, y * sy, z))
    p = p + p.normalized() * _head_disp(x, y, z)
    return Vector((HEAD_C.x + p.x * HEAD_R.x, HEAD_C.y + p.y * HEAD_R.y, HEAD_C.z + p.z * HEAD_R.z))


def _ndir(ax, z, s):
    x = s * ax
    return Vector((x, -math.sqrt(max(0.0, 1 - x * x - z * z)), z))


def make_head(bronze):
    """Hellenistic Helios head (Rhodes Helios head; Rhodian tetradrachms): full oval face, a strong
    straight nose continuing the brow, deep-set eyes under a heavy brow ridge, full slightly parted
    lips, rounded chin, soft cheeks. Dense sphere with sculpt displacement. Greek bronzes had INLAID
    eyes and copper lips: white-stone eyeballs with dark irises glancing slightly up (separate
    objects), lips on a copper-red material slot."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=240, v_segments=180, radius=1.0)    # r6: finer (lip edge)
    for v in bm.verts:
        d = v.co.normalized()
        v.co = _head_point(d)
    lip_m = mat_bronze('BronzeLips', base='#B06A48', hi='#BC7552', rough=0.32)
    ob = W.bm_to_obj('ColossusHead', bm, [bronze, lip_m], smooth=True)
    me = ob.data
    for poly in me.polygons:
        c = poly.center
        nx = (c.x - HEAD_C.x) / HEAD_R.x; nz = (c.z - HEAD_C.z) / HEAD_R.z; ny = (c.y - HEAD_C.y) / HEAD_R.y
        # r6: an elliptical lip area matching the fuller lips (r5's tapered box showed square corners)
        if ny < -0.5 and (nx / 0.245) ** 2 + ((nz + 0.527) / 0.083) ** 2 < 1.0:
            poly.material_index = 1
    # inlaid eyes
    sclera = W.mat('EyeStone', '#E6DFCF', rough=0.35, spec=0.4, var=0.04, var_scale=40)
    iris = W.mat('EyeIris', '#1E1610', rough=0.25, spec=0.5)
    bme = bmesh.new()
    bmi = bmesh.new()
    rr = Vector((HEAD_R.y * EYE_R,) * 3)
    for s in (-1, 1):
        surf = _head_point(_ndir(EYE_N[0], EYE_N[1], s).normalized())
        out = (surf - HEAD_C).normalized()
        c = surf - out * rr.x * 0.30                                  # r5b: further forward in the socket
        tg = Vector((-out.y, out.x, 0)).normalized()                 # horizontal tangent of the face
        Mb = Matrix.Translation(c) @ Matrix((tg, out.cross(tg).normalized(), out)).transposed().to_4x4() @ \
            Matrix.Diagonal((rr.x * EYE_W, rr.x, rr.x, 1))
        bmesh.ops.create_uvsphere(bme, u_segments=24, v_segments=14, radius=1.0, matrix=Mb)
        # r6: turned up a little more and toward the camera side of the salute (the figure's right, -X)
        gaze = Vector((-s * 0.06 - 0.09, -1.0, 0.27)).normalized()
        q = gaze.to_track_quat('Z', 'Y')
        M = Matrix.Translation(c + gaze * rr.x * 0.92) @ q.to_matrix().to_4x4() @ \
            Matrix.Diagonal((rr.x * 0.56, rr.x * 0.56, rr.x * 0.16, 1))
        bmesh.ops.create_uvsphere(bmi, u_segments=16, v_segments=10, radius=1.0, matrix=M)
    eyes = W.bm_to_obj('ColossusEyes', bme, sclera, smooth=True)
    irises = W.bm_to_obj('ColossusIris', bmi, iris, smooth=True)
    return [ob, eyes, irises]


def _scalp(d, lift=1.0):
    d = d.normalized()
    return HEAD_C + Vector((0, 0.008, 0.012)) + Vector((d.x * HEAD_R.x * 1.03 * lift, d.y * HEAD_R.y * 1.02 * lift,
                                                        d.z * HEAD_R.z * 0.98 * lift))


def _hdir(phi, th):
    """Head direction: phi = azimuth from the front (+ toward the figure's left, +X), th = elevation."""
    return Vector((math.sin(phi) * math.cos(th), -math.cos(phi) * math.cos(th), math.sin(th)))


def _hairline(phi):
    """Elevation (rad) of the hairline at head azimuth phi. r5: the mane comes down over the ears to the
    jaw line at the sides and to the nape behind (Rhodes Helios head; tetradrachm Helios)."""
    a = abs(math.degrees(phi)) % 360
    if a > 180:
        a = 360 - a
    # r7 (history): the mane hangs lower at the sides and behind the jaw (r6: -0.30 at 90 deg, -0.78 at 120:
    # the locks stopped at the jaw line), so the outer frame of locks reaches ~0.06 head-heights below the jaw
    xs = (0, 40, 70, 90, 105, 120, 150, 180)
    ys = (0.60, 0.48, 0.16, -0.40, -0.72, -0.95, -1.02, -1.05)
    for (x0, y0), (x1, y1) in zip(zip(xs[:-1], ys[:-1]), zip(xs[1:], ys[1:])):
        if a <= x1:
            t = (a - x0) / (x1 - x0)
            return y0 + (y1 - y0) * t
    return ys[-1]


_S_PART = _hdir(0.0, 0.60)                 # the parting point of the anastole (mid-hairline)
# r7 (history): the fillet rings the head lower, just above the hairline at the brow (r6: 1.779 at the front, on
# top of the crown, so the rays rose as a crest), dipping toward the occiput
_FILLET_Z = lambda ph: 1.749 + 0.019 * math.cos(ph)


def _smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def hair_lift(d, relief=True):
    """Radial scale of the hair surface over the scalp in head direction d (1 = scalp; <1 = inside).
    Locks flow away from the parting point _S_PART: ridges run along great circles from it (so the
    front locks spring UP off the forehead and part to both sides -- the anastole -- the temple locks
    sweep back over the ears and the crown locks fall to the nape, where the flow converges); a sawtooth
    along each ridge makes the locks overlap like shingles, each ending in a raised tip."""
    d = d.normalized()
    th = math.asin(max(-1.0, min(1.0, d.z)))
    ph = math.atan2(d.x, -d.y)
    m = _smooth(_hairline(ph) - 0.03, _hairline(ph) + 0.07, th)
    if m <= 0:
        # r6: well below the hairline the shell sinks deep inside the head (the rounder r6 face lies
        # behind 0.94 of the scalp at the eyes: the shell covered the inlaid eyes)
        return 0.94 - 0.24 * _smooth(-0.03, -0.20, th - _hairline(ph))
    S = _S_PART
    ca = max(-1.0, min(1.0, d.dot(S)))
    al = math.acos(ca)
    # azimuth psi around S
    e1 = Vector((1, 0, 0)); e2 = S.cross(e1).normalized()
    t = d - S * ca
    psi = math.atan2(t.dot(e2), t.dot(e1))
    front = max(0.0, -d.y) ** 0.7
    # r5: a rounder, closer mass (the r4 cap flared out at the sides like a beret): a low anastole
    # swell above the forehead (r5b: lowered; the two upswept anastole locks are ribbons, see make_hair), a mane that
    # thickens downward over the ears and the nape instead of standing off at the temples
    lobe = (1 - 0.30 * math.exp(-(d.x / 0.07) ** 2))
    crest = 0.26 * math.exp(-((al - 0.36) / 0.30) ** 2) * front * max(0.0, 1 - abs(d.x) * 1.35) ** 1.2 * lobe
    side = 0.17 * _smooth(0.5, -0.6, d.z) * min(1.0, abs(d.x) * 1.3)
    back = 0.10 * max(0.0, d.y) * _smooth(0.6, -0.4, d.z)
    # r6: the mane's outer silhouette rises at the temples, so the hair flares round the face like flames
    flare = 0.22 * math.exp(-((abs(ph) - 1.05) / 0.45) ** 2) * math.exp(-((th - 0.30) / 0.40) ** 2)
    base = 1.10 + crest + side + back + flare
    rel = 0.0
    if relief:
        fade = 1.0 - _smooth(2.3, 2.9, al)                 # ridges converge at the nape whorl
        wig = 0.55 * math.sin(3.0 * al + 1.3 * psi) + 0.25 * math.sin(7.0 * al)
        q = 14 * psi / math.pi + wig * 1.0                  # 28 broad wavy locks around the parting
        ridge = 0.5 + 0.5 * math.cos(2 * math.pi * q)
        ridge = ridge ** 0.6
        k = math.floor(q + 0.5)
        tous = 1.0 + 0.25 * math.sin(k * 2.39) * math.sin(al * 3.0 + k)
        rel = (0.060 * ridge - 0.026) * tous * fade * (0.6 + 0.4 * min(1.0, al / 0.4))   # r5b: deeper grooves
    return 0.94 + m * (base + rel - 0.94)


def _ribbon(bm, pts, widths, thicks, segs=10):
    """A sculpted lock: a ribbon along pts with a lens-shaped section (width across the head surface,
    thin edges, a rounded back), lying on the head (its flat side faces away from HEAD_C), capped."""
    pts = [Vector(p_) for p_ in pts]
    # resample (Catmull-Rom, 3 per span) so the S-curves are smooth without a remesh
    P, Wd, Th = [], [], []
    m_ = len(pts)
    for i in range(m_ - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(m_ - 1, i + 2)]
        for j in range(3):
            t = j / 3.0
            P.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                            + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
            Wd.append(widths[i] + (widths[i + 1] - widths[i]) * t)
            Th.append(thicks[i] + (thicks[i + 1] - thicks[i]) * t)
    P.append(pts[-1]); Wd.append(widths[-1]); Th.append(thicks[-1])
    pts, widths, thicks = P, Wd, Th
    n = len(pts)
    rings = []
    for i in range(n):
        T = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        N = pts[i] - HEAD_C
        N = (N - T * N.dot(T)).normalized()
        B = T.cross(N).normalized()
        ring = []
        for k_ in range(segs):
            a_ = 2 * math.pi * k_ / segs
            c_, s_ = math.cos(a_), math.sin(a_)
            ring.append(bm.verts.new(pts[i] + B * (c_ * widths[i] / 2) + N * (s_ * thicks[i] / 2 * (0.6 + 0.4 * abs(s_)))))
        rings.append(ring)
    for i in range(n - 1):
        for k_ in range(segs):
            bm.faces.new((rings[i][k_], rings[i][(k_ + 1) % segs], rings[i + 1][(k_ + 1) % segs], rings[i + 1][k_]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def _hair_mask(d):
    th = math.asin(max(-1.0, min(1.0, d.z)))
    ph = math.atan2(d.x, -d.y)
    return _smooth(_hairline(ph) - 0.03, _hairline(ph) + 0.07, th)


def _lock_strokes(rnd):
    """r6: the locks as STROKES on the unit head sphere, laid in staggered rows flowing away from the
    parting point _S_PART: at the front they spring up off the forehead and part to both sides (the
    anastole), over the temples they sweep up and back, on the crown back, and behind they fall to the
    nape. Each stroke is a long, tapered, flattened S-curve (a flame-shaped lock, ~4x as long as wide)
    whose pointed tip overlaps the root of the next row (shingled, ~40 % overlap with its neighbours).
    The waves of one row share a phase, so neighbouring locks flow together like combed hair.
    Returns a list of (points[K,3] unit vectors, params t[K], half-width (rad), height (lift units),
    base offset)."""
    S = _S_PART
    e1 = Vector((1, 0, 0)); e2 = S.cross(e1).normalized()
    def dirp(al, psi):
        return (S * math.cos(al) + (e1 * math.cos(psi) + e2 * math.sin(psi)) * math.sin(al)).normalized()
    strokes = []
    # (1) the frame round the face: locks rooted on the hairline stream outward from the face like
    # flames (the Rhodian coin Helios) -- up and back off the forehead (the anastole), back and up over
    # the temples, back over the cheeks to the jaw; two staggered rows
    F = Vector((0, -1, -0.08)).normalized()
    g1 = Vector((1, 0, 0)); g2 = F.cross(g1).normalized()          # g2 ~ up
    if g2.z < 0:
        g2 = -g2
    def fdir(be, ga):
        return (F * math.cos(be) + (g1 * math.cos(ga) + g2 * math.sin(ga)) * math.sin(be)).normalized()
    def be_h(ga):
        be = 0.2
        while be < 2.2 and _hair_mask(fdir(be, ga)) < 0.5:
            be += 0.01
        return be
    frame_be = {}
    nga = 64
    for i in range(nga):
        ga_ = 2 * math.pi * i / nga
        frame_be[i] = be_h(ga_)
    def frame_at(ga_):
        k = (ga_ % (2 * math.pi)) / (2 * math.pi) * nga
        i0 = int(k) % nga; f = k - int(k)
        return frame_be[i0] * (1 - f) + frame_be[(i0 + 1) % nga] * f
    for row, (db, Lr) in enumerate(((-0.08, 0.85), (0.22, 0.85), (0.50, 0.80))):
        b0 = 0.55 + db
        n = int(2 * math.pi * math.sin(b0 + 0.6) / (0.17 if row == 0 else 0.19))
        for i in range(n):
            ga0 = 2 * math.pi * (i + 0.5 * row + rnd.uniform(-0.15, 0.15)) / n
            bh = frame_at(ga0)
            if bh > 1.75:                      # under the chin: no hair
                continue
            up = math.sin(ga0)                 # 1 = over the forehead, 0 = at the temples / cheeks
            # flick: the lock curves upward (toward the crown) as it streams back -- flame tips
            side = 1.0 if math.cos(ga0) >= 0 else -1.0
            flick = side * (0.10 + 0.12 * (1 - abs(up))) * (1 if up > -0.6 else 0.3) + rnd.uniform(-0.10, 0.10)
            L = Lr * rnd.uniform(0.70, 1.20) * (1.15 if up > 0.7 else 1.0)
            if -0.9 < up < 0.25:
                # r7 (history): the cheek-row locks stream 1.4x longer past the jaw and flick outward
                L *= 1.4
                flick *= 1.6
            # staggered, uneven starts so the locks do not form rings round the face
            b0_ = bh + db + (rnd.uniform(-0.03, 0.03) if row == 0 else rnd.uniform(-0.12, 0.12))
            lat = rnd.uniform(0.06, 0.10); ph = rnd.uniform(0, 6.28)
            K = 13; pts = []; ts = []
            for k in range(K):
                t = k / (K - 1)
                be = b0_ + L * t
                sb = max(0.3, math.sin(be))
                dga = (lat * math.sin(2 * math.pi * 0.8 * t + ph) * (0.5 + 0.5 * t) + flick * t * t) / sb
                pts.append(fdir(be, ga0 + dga)); ts.append(t)
            hw = rnd.uniform(0.11, 0.14) * (1.1 if up > 0.7 else 1.0)
            h = rnd.uniform(0.16, 0.22) * (1.25 if up > 0.7 else 1.0)
            # row 0 springs from the skin at full strength (no smooth roll round the face)
            strokes.append((pts, ts, hw, h, rnd.uniform(0.0, 0.035), 0.35 if row == 0 else 0.15))
    def in_frame(d):
        be = math.acos(max(-1.0, min(1.0, d.dot(F))))
        t_ = d - F * d.dot(F)
        ga_ = math.atan2(t_.dot(g2), t_.dot(g1))
        return be < frame_at(ga_) + 0.95
    # (2) behind the frame: rows flowing away from the parting over the crown and down to the nape
    al_rows = [0.05 + 0.32 * r for r in range(9)]
    for r, al0 in enumerate(al_rows):
        circ = 2 * math.pi * math.sin(min(al0 + 0.35, math.pi / 2 + 0.6))
        n = max(6, int(circ / 0.125))
        ph_row = rnd.uniform(0, 6.28)
        for i in range(n):
            psi0 = 2 * math.pi * (i + 0.5 * (r % 2) + rnd.uniform(-0.15, 0.15)) / n
            a0 = al0 + rnd.uniform(-0.05, 0.05)
            L = rnd.uniform(0.70, 0.92)
            front = max(0.0, math.sin(psi0))                 # psi 90 deg = up over the crown
            ana = a0 < 0.45
            lat = rnd.uniform(0.06, 0.08)                     # S-curve amplitude (rad, lateral)
            ph = ph_row + rnd.uniform(-0.4, 0.4)
            bend = rnd.choice((-1, 1)) * rnd.uniform(0.02, 0.05)   # flick of the tip to one side
            if ana:
                # the parted front locks rise off the brow, then fall away from the centre line to each side
                side = 1.0 if math.cos(psi0) >= 0 else -1.0
                bend = side * 0.22 * (1 - front * 0.4)
                L *= 1.1
            K = 13
            pts = []; ts = []
            for k in range(K):
                t = k / (K - 1)
                al = a0 + L * t
                sa = max(0.30, math.sin(al))
                dpsi = (lat * math.sin(2 * math.pi * 0.85 * t + ph) * (0.5 + 0.5 * t) + bend * t * t) / sa
                pts.append(dirp(al, psi0 + dpsi)); ts.append(t)
            if max(_hair_mask(pts[K // 3]), _hair_mask(pts[2 * K // 3])) < 0.3:
                continue
            if in_frame(pts[0]):
                continue
            hw = rnd.uniform(0.085, 0.105) * (1.15 if ana else 1.0)
            h = rnd.uniform(0.14, 0.20) * (1.3 if ana else 1.0)
            strokes.append((pts, ts, hw, h, rnd.uniform(0.0, 0.03), 0.15))
    return strokes


def _lock_relief(D, rnd):
    """Relief height (lift units) of the lock strokes at unit directions D (N x 3, numpy): the max over
    the locks of (base + lens profile), so later / higher locks lie ON their neighbours; between locks
    a groove (-0.045) holds the shadow."""
    H = np.full(len(D), -0.060)
    for pts, ts, hw, h, base, root in _lock_strokes(rnd):
        P = np.array([tuple(p) for p in pts]); T = np.array(ts)
        c = P.mean(axis=0); c /= np.linalg.norm(c)
        rad = max(np.arccos(np.clip(P @ c, -1, 1))) + hw * 1.3
        sel = np.nonzero(D @ c > math.cos(rad))[0]
        if len(sel) == 0:
            continue
        X = D[sel]
        A = P[:-1]; B = P[1:]; AB = B - A
        L2 = (AB * AB).sum(1) + 1e-12
        u = np.clip(((X[:, None, :] - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)      # n x S
        Cp = A[None] + u[..., None] * AB[None]
        dist = np.linalg.norm(X[:, None, :] - Cp, axis=2)
        j = dist.argmin(1)
        dmin = dist[np.arange(len(sel)), j]
        t = T[j] + u[np.arange(len(sel)), j] * (T[1] - T[0])
        # flame-shaped lock: a narrow root, broadest at ~0.3, tapering to a point at the tip
        wt = hw * np.minimum(1.0, 0.55 + 1.5 * t) * np.clip(1.0 - t, 0, 1) ** 0.65
        # the root emerges from under the previous row; the tip stays proud (it casts a small shadow)
        ht = h * (root + (1 - root) * np.clip(t / 0.30, 0, 1)) * (1.0 - 0.35 * np.clip((t - 0.7) / 0.3, 0, 1))
        cc = 1.0 - (dmin / np.maximum(wt, 1e-6)) ** 2
        ok = cc > 0
        prof = np.where(ok, base + ht * np.sqrt(np.clip(cc, 0, 1)), -1.0)
        # a fine incised strand line along each lock (Hellenistic bronze locks)
        prof = prof - np.where(ok, 0.010 * np.exp(-((dmin - 0.40 * wt) / (0.10 * wt + 1e-6)) ** 2), 0.0)
        H[sel] = np.maximum(H[sel], prof)
    return H


def make_hair(bronze):
    """r6: hair of the Rhodian coin type as ONE sculpted mass: a dense icosphere mapped onto the hair
    surface (hair_lift) and displaced by the lock relief (_lock_relief): tapered, flattened, S-curved
    flame locks swept up and back from the forehead (the anastole) and back and down over the temples to
    the jaw and nape, overlapping in shingled rows and sunk into the mass. No free-hanging tubes and no
    end curls (r5's separate ribbon locks read as snakes, a Medusa). Under the fillet the hair is pressed
    flat (a shallow groove the fillet band lies in)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1.0)
    vs = list(bm.verts)
    D = np.array([tuple(v.co.normalized()) for v in vs])
    H = _lock_relief(D, random.Random(17))
    for v, hgt in zip(vs, H):
        d = v.co.normalized()
        m = _hair_mask(d)
        base = hair_lift(d, relief=False)
        q = _scalp(d, base)
        # the fillet presses the hair: flatten the relief in a band under it
        ph = math.atan2(d.x, -d.y)
        zb = _FILLET_Z(ph)
        band = math.exp(-((q.z - zb) / 0.011) ** 2)
        hh = hgt * (1.0 - 0.85 * band) - 0.02 * band
        # the locks run right to the hairline and end on the skin (no smooth rolled edge)
        v.co = _scalp(d, base + hh * _smooth(0.0, 0.35, m))
    hair = W.bm_to_obj('ColossusHair', bm, bronze, smooth=True)
    return hair


def seg_ell(bm, a, b, t, off, rw, rl, rd=None, u=16, v=10):
    """Ellipsoid aligned with segment a->b (a muscle belly): centre at a+(b-a)*t+off,
    length radius rl along the segment, rw across (rd in depth if given)."""
    a = Vector(a); b = Vector(b)
    ax = (b - a).normalized()
    q = ax.to_track_quat('Z', 'Y')
    M = Matrix.Translation(a + (b - a) * t + Vector(off)) @ q.to_matrix().to_4x4() @ \
        Matrix.Diagonal((rw, rd or rw, rl, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=M)


# right hand: held a little in front of and above the brow, palm DOWN, shading the eyes
WR_HAND = Vector((-0.130, -0.262, 1.762))
KNUCK_HAND = Vector((-0.048, -0.262, 1.754))


def make_hand_R(bronze):
    """Right hand shading the eyes: flat palm held level (palm down) in front of the brow, four slightly
    curled fingers drooping a little at the tips, thumb (kept crisp, not remeshed)."""
    bm = bmesh.new()
    wr = WR_HAND
    knuck = KNUCK_HAND
    seg_ell(bm, wr, knuck, 0.55, (0, 0, -0.002), 0.036, 0.052, 0.014, u=20, v=12)
    across = Vector((0.12, 0.98, 0.0)).normalized()       # across the knuckles (index -> little)
    fdir = (knuck - wr).normalized()
    # r5 (people): four SEPARATE fingers (gaps ~0.15-0.25 of a finger's width, slightly fanned), not a paddle
    for i, (off, L, fan) in enumerate(((-0.026, 0.072, -0.10), (-0.0088, 0.080, -0.03), (0.0088, 0.076, 0.03),
                                       (0.0255, 0.062, 0.10))):
        p0 = knuck + across * off
        fd = (fdir + across * fan).normalized()
        pts = [p0, p0 + fd * L * 0.45 + Vector((0, 0, -0.005)), p0 + fd * L * 0.8 + Vector((0, 0, -0.014)),
               p0 + fd * L + Vector((0, 0, -0.025))]
        W._tube(bm, pts, [0.0074, 0.0070, 0.0064, 0.0050], 8)
        ell(bm, pts[0], (0.0080, 0.0080, 0.0080), u=8, v=6)
        ell(bm, pts[-1], (0.0050, 0.0050, 0.0050), u=8, v=6)
    tp = [wr + Vector((0.020, -0.018, -0.010)), wr + Vector((0.050, -0.030, -0.016)), wr + Vector((0.080, -0.034, -0.014))]
    W._tube(bm, tp, [0.013, 0.011, 0.008], 8)
    ell(bm, tp[0], (0.013, 0.013, 0.013), u=10, v=8)
    ell(bm, tp[-1], (0.008, 0.008, 0.008), u=10, v=8)             # thumb tip (closes the tube)
    ob = W.bm_to_obj('ColossusHandR', bm, bronze, smooth=True)
    sd = ob.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    return ob


def _chest_relief(ob):
    """r5 (people major): sculpt the chest and abdomen by displacing the fused torso along its normals.
    Pectorals: ONE broad flat plate each side of a shallow sternal furrow, ~7 mm proud with a crisp lower
    border that rises toward the armpit and a soft upper edge into the clavicles. Rectus abdominis: a
    shallow 3 x 2 grid of rounded-rectangular blocks (~0.006 of the figure height) in a continuous linea
    alba groove from the sternum to the navel, the tendinous lines as soft transverse grooves."""
    me = ob.data
    me.update()
    sst = lambda e0, e1, x: _smooth(e0, e1, x)
    # r7: read the normals once (setting v.co dirties them, and the next v.normal recomputed the normals of
    # the whole 170k-vertex mesh: O(n^2), ~4 min of the build)
    nv = len(me.vertices)
    nbuf = [0.0] * (3 * nv)
    me.vertices.foreach_get('normal', nbuf)
    for v in me.vertices:
        x, y, z = v.co
        n = Vector(nbuf[3 * v.index:3 * v.index + 3])
        if y > -0.02 or n.y > -0.25 or z < 0.98 or z > 1.50 or abs(x) > 0.19:
            continue
        ax = abs(x)
        d = 0.0
        # pectoral plate: lower border z_lo rises laterally (0.020 per 0.1 of x), upper edge fades out
        z_lo = 1.318 + 0.20 * max(0.0, ax - 0.03) ** 1.0
        plate = sst(z_lo - 0.006, z_lo + 0.022, z) * (1 - sst(1.385, 1.470, z))
        plate *= sst(0.002, 0.030, ax) * (1 - sst(0.120, 0.185, ax))
        d += 0.0100 * plate
        # rectus: blocks x 0.010..0.068, rows separated by soft tendinous grooves
        if z < 1.30:
            col = sst(0.003, 0.020, ax) * (1 - sst(0.048, 0.082, ax))
            rows = 0.0
            # r6 (people): 3 rows only, the top row running up under the pectoral plate, half the groove
            # depth (r5 read as 4 rows of square tiles, a cuirass)
            for zc, h in ((1.262, 0.036), (1.180, 0.032), (1.110, 0.030)):
                rows = max(rows, sst(zc - h - 0.018, zc - h + 0.012, z) * (1 - sst(zc + h - 0.012, zc + h + 0.018, z)))
            d += 0.0040 * col * rows + 0.0022 * col * sst(1.08, 1.14, z) * (1 - sst(1.27, 1.31, z))
            d -= 0.004 * math.exp(-(x / 0.006) ** 2) * sst(1.00, 1.06, z)      # linea alba below the navel
        d -= 0.003 * math.exp(-(x / 0.008) ** 2) * sst(1.26, 1.30, z) * (1 - sst(1.43, 1.47, z))   # sternal furrow
        if d:
            v.co = v.co + Vector((x * 1.2, -1.0, 0.0)).normalized() * d    # (the voxel normals are noisy)
    me.update()
    sm = ob.modifiers.new('smooth', 'SMOOTH'); sm.iterations = 4; sm.factor = 0.5
    W.apply_modifiers(ob)


def _neck_blend(ob, iters=24, factor=0.6):
    """r7 (structure major): smooth the neck region of the fused torso (a vertex group fading in above the
    clavicles and out under the face): the neck flows into the trapezius slope and the upper chest without
    a ledge, and the throat meets the jaw proxy with a soft fillet (the submandibular hollow)."""
    me = ob.data
    vg = ob.vertex_groups.new(name='neckblend')
    co = [0.0] * (3 * len(me.vertices))
    me.vertices.foreach_get('co', co)
    for i in range(len(me.vertices)):
        x, y, z = co[3 * i:3 * i + 3]
        w = _smooth(1.40, 1.47, z) * (1 - _smooth(1.66, 1.70, z)) * (1 - _smooth(0.13, 0.17, abs(x)))
        if w > 0.001:
            vg.add([i], w, 'REPLACE')
    sm = ob.modifiers.new('neckblend', 'SMOOTH')
    sm.iterations = iters; sm.factor = factor; sm.vertex_group = 'neckblend'
    W.apply_modifiers(ob)
    if 'neckblend' in ob.vertex_groups:
        ob.vertex_groups.remove(ob.vertex_groups['neckblend'])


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
    # r7 (structure major): a slimmer neck set back under the skull (r6: 0.078 at the top, wider than the
    # jaw, so the neck's rim read as the jaw underside); the throat now enters the head behind the chin
    j('neck_b', (0, 0.022, 1.498), (0.088, 0.078))
    j('neck', (0, 0.022, 1.558), (0.065, 0.062))
    j('neck_t', (0, 0.026, 1.616), (0.058, 0.056))
    chain('pelvis', 'abd_lo', 'waist', 'ribs_lo', 'chest', 'chest_up', 'neck_b', 'neck', 'neck_t')
    for s, nm in ((-1, 'R'), (1, 'L')):
        j('clav' + nm, (s * 0.105, 0.012, 1.474), (0.058, 0.056))
        j('sh' + nm, (s * 0.206, 0.014, 1.458), (0.064, 0.062))
        E.append((idx['chest_up'], idx['clav' + nm])); chain('clav' + nm, 'sh' + nm)
    # --- right arm raised, hand shading the eyes (figure's right = -X); fingers are a separate mesh
    SH_R = (-0.206, 0.014, 1.458); EL_R = (-0.306, -0.240, 1.612); WR_R = tuple(WR_HAND)
    j('uarmR', (-0.256, -0.104, 1.527), (0.049, 0.047))
    j('elbR', EL_R, (0.038, 0.038))
    j('farmR', (-0.247, -0.256, 1.684), (0.046, 0.041))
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
        'R': [(-0.086, 0.006, 0.932, 0.092), (-0.086, -0.006, 0.760, 0.084), (-0.079, -0.010, 0.600, 0.064),
              (-0.073, -0.014, 0.500, 0.052), (-0.068, 0.004, 0.380, 0.058), (-0.063, 0.016, 0.230, 0.038),
              (-0.060, 0.024, 0.090, 0.029)],
        'L': [(0.086, 0.006, 0.885, 0.092), (0.089, -0.032, 0.740, 0.084), (0.086, -0.062, 0.585, 0.064),
              (0.082, -0.075, 0.495, 0.052), (0.078, -0.042, 0.370, 0.058), (0.074, -0.010, 0.225, 0.038),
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
        # r5 (people major): the pectorals and the rectus are now a DISPLACEMENT of the fused torso surface
        # (_chest_relief below), not ellipsoids: r4's pec ellipsoids were yawed forward and stood ~3 cm
        # proud as two round mounds. Deltoid: a flatter cap set into the shoulder, its top merging into
        # the trapezius slope (r4: a ball standing 2 cm proud of the arm)
        if s > 0:                                                                            # deltoid (lowered arm)
            ell(bm, (0.198, 0.012, 1.446), (0.056, 0.058, 0.084), rot=(0, -28, 0))
        else:                                                                                # raised arm: along the arm
            seg_ell(bm, (-0.206, 0.014, 1.458), (-0.306, -0.240, 1.612), 0.06, (0, 0.006, 0.0), 0.054, 0.080, 0.052)
        ell(bm, (s * 0.165, 0.024, 1.482), (0.066, 0.046, 0.030), rot=(0, s * 20, 0))        # trapezius -> acromion
        ell(bm, (s * 0.110, 0.030, 1.255), (0.050, 0.074, 0.100), rot=(0, s * 8, 0))         # lats
        ell(bm, (s * 0.106, 0.018, 1.045 - s * 0.012), (0.040, 0.048, 0.056), rot=(0, s * -15, s * 7))  # iliac crest (r5: set back, ~1 cm proud)
        ell(bm, (s * 0.062, 0.050, 0.895 - s * 0.012), (0.068, 0.058, 0.080))                 # glutes
        ell(bm, (s * 0.080, 0.034, 1.512), (0.100, 0.052, 0.050), rot=(0, s * 24, 0))        # trapezius (r5: wider)
        # r7: the trapezius climbs the back of the neck as a flat sloping strap (r6: a ball on the neck)
        seg_ell(bm, (s * 0.030, 0.052, 1.600), (s * 0.150, 0.036, 1.488), 0.5, (0, 0, 0), 0.020, 0.090, 0.034)
        # r4: serratus and external oblique as ONE smooth flank mass (no stacked bulges)
        ell(bm, (s * 0.120, -0.012, 1.190), (0.026, 0.022, 0.115), rot=(0, s * -10, 0))      # flank: serratus + oblique (r5: set back)
        # inguinal ridge ('Greek girdle') from the iliac crest to the pubis
        seg_ell(bm, (s * 0.120, -0.040, 1.045), (s * 0.030, -0.082, 0.935), 0.5, (0, 0, 0), 0.016, 0.075)
        # sternocleidomastoids: behind the ear to the sternum
        # r7: narrower straps standing ~0.01 proud of the slimmer neck, from the mastoid to the sternal notch
        seg_ell(bm, (s * 0.056, 0.030, 1.640), (s * 0.014, -0.044, 1.478), 0.5, (0, 0, 0), 0.015, 0.088, 0.013)
    ell(bm, (0, -0.066, 1.045), (0.068, 0.022, 0.062))                                     # soft lower belly (r5: ~4 mm proud)
    # r7 (structure): fill the pocket under the left clavicle (r6: a dark cavity below the left pectoral; the
    # skin-modifier branch at chest_up -> clavL leaves a concave pocket ~6 cm deep that the remesh closes over)
    ell(bm, (0.130, 0.005, 1.430), (0.050, 0.060, 0.050))
    for s, kx, ky in ((-1, -0.073, -0.014), (1, 0.082, -0.075)):
        hx = s * 0.086
        ell(bm, ((hx + kx) / 2, ky - 0.024, 0.705), (0.062, 0.056, 0.168), rot=(-3, s * 2, 0))  # quadriceps
        ell(bm, (kx - s * 0.024, ky - 0.016, 0.585), (0.038, 0.038, 0.056))                     # vastus medialis
        ell(bm, (kx + s * 0.012, ky - 0.010, 0.640), (0.036, 0.040, 0.110))                     # vastus lateralis
        ell(bm, (kx + s * 0.004, ky + 0.028, 0.705), (0.056, 0.050, 0.150))                     # hamstrings
        ell(bm, (kx + s * 0.012, ky + 0.030, 0.380), (0.040, 0.042, 0.086))                     # calf lateral
        ell(bm, (kx - s * 0.012, ky + 0.028, 0.368), (0.040, 0.042, 0.080))                     # calf medial
    # raised right arm: biceps, triceps, brachioradialis / forearm extensors
    seg_ell(bm, SH_R, EL_R, 0.52, (0.010, -0.004, 0.018), 0.036, 0.090, 0.034)     # biceps (upper face)
    seg_ell(bm, SH_R, EL_R, 0.45, (-0.014, 0.012, -0.017), 0.035, 0.105, 0.033)    # triceps (under side)
    _ib = ((Vector(SH_R) - Vector(EL_R)).normalized() + (Vector(WR_R) - Vector(EL_R)).normalized()).normalized()
    ell(bm, Vector(EL_R) - _ib * 0.020, (0.014, 0.014, 0.014))                     # olecranon (point of the elbow)
    seg_ell(bm, EL_R, WR_R, 0.28, (0.0, -0.010, 0.016), 0.044, 0.085, 0.036)       # brachioradialis
    seg_ell(bm, EL_R, WR_R, 0.40, (0.0, 0.012, -0.008), 0.036, 0.090, 0.030)       # flexors
    # lowered left arm
    seg_ell(bm, SH_L, EL_L, 0.50, (0.0, -0.014, 0.0), 0.038, 0.092, 0.035)
    seg_ell(bm, SH_L, EL_L, 0.45, (0.008, 0.018, 0.0), 0.035, 0.100, 0.033)
    ell(bm, (0.250, 0.055, 1.162), (0.014, 0.014, 0.014))                             # left olecranon
    # heroic-nude convention: small stylised genitals and a pubic-hair mass
    ell(bm, (0, -0.086, 0.958), (0.044, 0.016, 0.026), rot=(-10, 0, 0))               # pubic hair
    ell(bm, (0, -0.090, 0.890), (0.024, 0.022, 0.026))                                # scrotum
    seg_ell(bm, (0, -0.100, 0.925), (0, -0.108, 0.872), 0.5, (0, 0, 0), 0.012, 0.030)  # penis
    seg_ell(bm, EL_L, WR_L, 0.30, (0.008, 0.0, 0.010), 0.042, 0.080, 0.036)
    muscles = W.bm_to_obj('ColossusMuscles', bm, bronze, smooth=True)
    # r7 (structure major): a jaw proxy (an ellipsoid kept inside the sculpted head, in the head's tilted
    # frame) fused into the torso, so the voxel remesh and the neck smoothing below grow one mass from the
    # trapezius and pectorals up the neck into the underside of the jaw (no neck cylinder butting the head)
    bmj = bmesh.new()
    ell(bmj, (0, -0.004, 1.664), (0.070, 0.074, 0.078), u=32, v=20)
    bmj.transform(HEAD_M)
    jaw = W.bm_to_obj('ColossusJawProxy', bmj, bronze, smooth=True)
    torso = W.join([body, muscles, jaw], 'ColossusTorso')
    _remesh_smooth(torso, 0.0036, 10, 0.5, simple=True)
    _chest_relief(torso)
    _neck_blend(torso)
    hd = make_head(bronze) + [make_hair(bronze)]
    for o_ in hd:
        o_.data.transform(HEAD_M)
    return [torso] + hd + [make_hand_R(bronze)]


def _fillet_point(phi, z, lift):
    """Point on the hair surface at head azimuth phi and height z (bisection in elevation)."""
    lo, hi = -0.6, 1.5
    for _ in range(30):
        mid = (lo + hi) / 2
        if _scalp(_hdir(phi, mid), 1.0).z < z:
            lo = mid
        else:
            hi = mid
    return _scalp(_hdir(phi, (lo + hi) / 2), lift)


def crown_parts(bronze):
    """Radiate crown of the Rhodian coin type: a visible fillet over the locks with 10 long, pointed,
    ridged rays socketed in it over the front 220 deg, radiating on a cone tilted back."""
    bm = bmesh.new()
    zf = _FILLET_Z                                        # fillet tilts: higher at the front
    def fp(ph, dl):
        p = _fillet_point(ph, zf(ph), 1.0)
        d = (p - HEAD_C - Vector((0, 0.008, 0.012)))
        d = Vector((d.x / (HEAD_R.x * 1.03), d.y / (HEAD_R.y * 1.02), d.z / (HEAD_R.z * 0.98))).normalized()
        return _scalp(d, hair_lift(d, relief=False) + dl)
    # r5b: a VISIBLE fillet band lying over the locks (lens section 0.018 high, 0.007 thick), in which
    # the rays are socketed (cf. the Rhodes Museum Helios head, with sockets for metal rays)
    FL = 0.0                           # r6: the band lies in a pressed groove of the hair (no float)
    ring = [fp(2 * math.pi * k / 48, FL) for k in range(48)]
    _ribbon(bm, ring + ring[:2], [0.018] * 50, [0.007] * 50, segs=8)
    # r5b (coordinator): the rays are slender, POINTED tapering spikes with a central ridge (diamond
    # section: root 0.06 wide, 0.008 at the ridge, a point), radiating in 3D on a shallow cone whose
    # axis leans 25 deg back from vertical (half-angle 60 deg): the front rays rise ~55 deg, the side
    # rays ~25 deg and lean back -- a halo round the head, not a flat fan of boards. 10 rays over the
    # front 220 deg; an even count leaves the anastole clear at the centre.
    # r7 (history): 13 rays evenly round the full 360 deg of the fillet ring (the ray sockets of the Rhodes
    # marble Helios; the coins show rays all round the head), a pair either side of the anastole; the front
    # rays 0.7x the side ones so they do not sit on the brow; each ray radiates outward from the head axis and
    # rises 56 deg at the front, 34 deg at the sides and 30 deg at the back,
    # its broad faces turned to the front as on the coins (a halo, not a crest on the crown)
    n_rays = 13
    L = 0.72 * 2 * HEAD_R.z           # side-ray length beyond the fillet (r7: 0.162; front 0.113)
    w0 = 0.045                         # root width (r6: 0.060 -> 0.045)
    rid = 0.0040                       # half-thickness at the ridge (the edges are sharp)
    # r6 (history): the cone axis leans 45 deg back (r5b: 25), so the front rays lean forward and out and
    # the rays radiate round the head like a halo, not a crest
    Mi = HEAD_M.inverted()
    hand_pts = [Mi @ p_ for p_ in (WR_HAND, KNUCK_HAND, KNUCK_HAND + (KNUCK_HAND - WR_HAND).normalized() * 0.08)]
    up_ = Vector((0, 0, 1))
    for i in range(n_rays):
        ph = 2 * math.pi * (i + 0.5) / n_rays
        if ph > math.pi:
            ph -= 2 * math.pi
        surf = fp(ph, FL)
        hor = Vector((math.sin(ph), -math.cos(ph), 0))
        cf = math.cos(ph)
        Li = L * (1.0 - 0.30 * max(0.0, cf) ** 2 - 0.12 * max(0.0, -cf) ** 2)
        el = math.radians(34.0 + 22.0 * max(0.0, cf) ** 2 - 4.0 * max(0.0, -cf))
        d = (hor * math.cos(el) + up_ * math.sin(el)).normalized()
        if min(min((surf + d * Li * t - h).length for t in (0.3, 0.6, 1.0)) for h in hand_pts) < 0.03:
            el = math.radians(62.0)              # the saluting hand is in the way: this ray stands steeper
            d = (hor * math.cos(el) + up_ * math.sin(el)).normalized()
        fwd = Vector((0, -1, 0)) - d * (-d.y)                 # r7: the blade faces the front (coin view)
        if fwd.length < 1e-3:
            fwd = Vector((0, 0, 1)) - d * d.z
        w = d.cross(fwd.normalized()).normalized()
        nr = w.cross(d).normalized()
        if nr.dot(surf - HEAD_C) < 0:
            nr = -nr
        rb = surf - d * 0.014                                     # root sunk into the fillet socket
        tip = surf + d * Li
        mid = rb + d * (Li * 0.18)                                 # slight shoulder: the blade swells then tapers
        vs = [bm.verts.new(p_) for p_ in (rb + w * w0 / 2, rb + nr * rid, rb - w * w0 / 2, rb - nr * rid,
                                           mid + w * w0 * 0.47, mid + nr * rid * 0.95, mid - w * w0 * 0.47, mid - nr * rid * 0.95,
                                           tip)]
        for k_ in range(4):
            bm.faces.new((vs[k_], vs[(k_ + 1) % 4], vs[4 + (k_ + 1) % 4], vs[4 + k_]))
            bm.faces.new((vs[4 + k_], vs[4 + (k_ + 1) % 4], vs[8]))
        bm.faces.new((vs[3], vs[2], vs[1], vs[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.transform(HEAD_M)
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
            # r3: fold depth varies round the fall (deep pipe folds on the outside, shallow on the
            # side toward the leg), and the hem flares and breaks: ridges kick out and lift off the
            # plinth in an uneven scalloped edge instead of a level ring
            depth = 0.55 + 0.9 * (0.5 + 0.5 * math.sin(th + ph[2] + 0.6))
            ridge = 2 * abs(math.sin(th * 3.5 + ph[0] + zc * 0.8)) - 1.2
            f = 1 + 1.3 * fa * depth * (0.60 * ridge
                                        + 0.30 * (2 * abs(math.sin(th * 6.5 + ph[1] - zc * 1.6)) - 1.2)
                                        + 0.10 * math.sin(th * 13 + ph[2]))
            hem = max(0.0, 0.10 - zc) / 0.10                     # 0 above the hem zone, 1 at the plinth
            f += hem * 0.22 * max(0.0, ridge + 0.4)
            x = cx + math.cos(th) * rx * f
            y = cy + math.sin(th) * ry * f
            z = zc + tilt * slope * (y - cy)
            z += hem * 0.045 * max(0.0, math.sin(th * 3.5 + ph[0] + 1.9) + 0.15 * math.sin(th * 9 + ph[1]))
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
    # looped folds of the cloth thrown over the forearm (front and back of the arm)
    el = Vector((0.248, 0.032, 1.168)); wr = Vector((0.276, -0.165, 1.062))
    for (t, r) in ((0.30, 0.024), (0.55, 0.028), (0.80, 0.022)):
        c = el + (wr - el) * t
        pts = [c + Vector(o) for o in ((-0.050, 0, -0.085), (-0.044, 0, -0.025), (-0.030, 0, 0.030), (0.0, 0, 0.050),
                                       (0.030, 0, 0.032), (0.046, 0, -0.020), (0.054, 0, -0.090))]
        W._tube(bm2, pts, [r * 0.7, r, r * 1.05, r * 1.1, r * 1.05, r, r * 0.7], 12)
    band = W.bm_to_obj('HimationBand', bm2, bronze, smooth=True)
    sd = band.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    return [fall, band]


def make_colossus(bronze, name='Colossus'):
    crown_m = mat_bronze('BronzeCrown', rough=0.30)     # a little rougher: no clipped ray edges
    parts = statue_parts(bronze) + [crown_parts(crown_m)] + himation(bronze)
    ob = W.join(parts, name)
    ob.data.transform(Matrix.Translation(OFF))
    ob.scale = (SCALE, SCALE, SCALE)
    ob.rotation_euler = (0, 0, ROT)
    ob.location = (0, 0, ZTOP)
    return ob


def make_pedestal(marble, marble_dark):
    """15 m white marble pedestal (PED_H): 20.8 m krepis, 18 x 18 m plinth, 10 x 10 m die, moulded cornice."""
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

def mat_bronze(name='Bronze', base='#D0A26C', hi='#E2BA88', recess='#7A5232', green='#4F7A5E',
               green_amt=0.0, patina=0.0, patina_min=0.0, rough=0.25, seam_h=1.5 / SCALE, seam_w=0.08 / SCALE, ao_dist=0.9):
    """Polished warm bronze with: tonal variation, darkened recesses (ambient-occlusion driven, as oil
    and polishing residue collect in the folds), faint plate seams on a ~1.5 m grid and very slight
    verdigris streaks confined to recesses (green_amt: 0 for the newly finished statue -- director's
    decision r2 -- and only used on the weathered ruin of the coda)."""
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
    gf = gm2.outputs[0]
    if patina > 0:
        # broad verdigris crust (weathered ruin only): blotchy, heaviest on upward-facing surfaces
        # where rain and dew sit; the crust is a dull mineral, not metal
        nz3 = n.new('ShaderNodeTexNoise'); nz3.inputs['Scale'].default_value = 3.0; nz3.inputs['Detail'].default_value = 5
        L.new(co, nz3.inputs['Vector'])
        bl = n.new('ShaderNodeMapRange'); bl.inputs['From Min'].default_value = 0.26; bl.inputs['From Max'].default_value = 0.52
        L.new(nz3.outputs['Fac'], bl.inputs['Value'])
        geo = n.new('ShaderNodeNewGeometry'); sn = n.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sn.inputs[0])
        up = n.new('ShaderNodeMapRange'); up.inputs['From Min'].default_value = -0.4; up.inputs['From Max'].default_value = 1.0
        up.inputs['To Min'].default_value = 0.55; L.new(sn.outputs['Z'], up.inputs['Value'])   # r4: sides crusted too
        pm = n.new('ShaderNodeMath'); pm.operation = 'MULTIPLY'
        L.new(bl.outputs['Result'], pm.inputs[0]); L.new(up.outputs['Result'], pm.inputs[1])
        pm2 = n.new('ShaderNodeMath'); pm2.operation = 'MULTIPLY'; pm2.inputs[1].default_value = patina
        L.new(pm.outputs[0], pm2.inputs[0])
        if patina_min > 0:          # r5: a floor, so no low-noise patch (the fallen head) stays bright gold
            pfl = n.new('ShaderNodeMath'); pfl.operation = 'MAXIMUM'; pfl.inputs[1].default_value = patina_min
            L.new(pm2.outputs[0], pfl.inputs[0]); pm2 = pfl
        gmx = n.new('ShaderNodeMath'); gmx.operation = 'MAXIMUM'; gmx.use_clamp = True
        L.new(gm2.outputs[0], gmx.inputs[0]); L.new(pm2.outputs[0], gmx.inputs[1])
        gf = gmx.outputs[0]
        met = n.new('ShaderNodeMath'); met.operation = 'MULTIPLY_ADD'
        met.inputs[1].default_value = -0.85; met.inputs[2].default_value = 1.0
        L.new(gf, met.inputs[0]); L.new(met.outputs[0], p.inputs['Metallic'])
    c2 = n.new('ShaderNodeMix'); c2.data_type = 'RGBA'
    L.new(gf, c2.inputs['Factor'])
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
    sm = n.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 0.05
    L.new(mx.outputs[0], sm.inputs[0])
    # the seams are mainly a BUMP: shallow grooves between the cast plates
    bmp = n.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.35
    bmp.inputs['Distance'].default_value = 0.002
    inv_s = n.new('ShaderNodeMath'); inv_s.operation = 'SUBTRACT'; inv_s.inputs[0].default_value = 1.0
    L.new(mx.outputs[0], inv_s.inputs[1]); L.new(inv_s.outputs[0], bmp.inputs['Height'])
    L.new(bmp.outputs['Normal'], p.inputs['Normal'])
    c3 = n.new('ShaderNodeMix'); c3.data_type = 'RGBA'
    L.new(sm.outputs[0], c3.inputs['Factor'])
    L.new(c2.outputs['Result'], c3.inputs['A']); c3.inputs['B'].default_value = W.hexc('#7A5230')
    L.new(c3.outputs['Result'], p.inputs['Base Color'])
    # roughness: polished on the broad planes, duller in recesses and streaks
    # broad roughness variation (rough-0.09 .. rough+0.14: 0.16-0.39 for the statue)
    nzr = n.new('ShaderNodeTexNoise'); nzr.inputs['Scale'].default_value = 1.4; nzr.inputs['Detail'].default_value = 2
    L.new(co, nzr.inputs['Vector'])
    rr_ = n.new('ShaderNodeMapRange'); rr_.inputs['From Min'].default_value = 0.3; rr_.inputs['From Max'].default_value = 0.7
    rr_.inputs['To Min'].default_value = rough - 0.09; rr_.inputs['To Max'].default_value = rough + 0.14
    L.new(nzr.outputs['Fac'], rr_.inputs['Value'])
    r1 = n.new('ShaderNodeMath'); r1.operation = 'MULTIPLY_ADD'; r1.inputs[1].default_value = 0.22
    L.new(rr_.outputs['Result'], r1.inputs[2])
    L.new(cav.outputs['Result'], r1.inputs[0])
    r2 = n.new('ShaderNodeMath'); r2.operation = 'MULTIPLY_ADD'; r2.inputs[1].default_value = 1.2
    L.new(gf, r2.inputs[0]); L.new(r1.outputs[0], r2.inputs[2])
    L.new(r2.outputs[0], p.inputs['Roughness'])
    W._finish_material(m, p.outputs[0], True)
    return m


def _maquis_patches(m, color='#6A6A3E', cover=0.30, z0=38.0, z1=50.0):
    """r6 (nature): dark maquis / phrygana patches (~30 % cover) on the hills above z0..z1 m (not in the
    lower town), so the ground between the pine clumps is not bare tan. Inserted before the BSDF's base
    colour of a W.mat_ground material."""
    nt = m.node_tree; n = nt.nodes; L = nt.links
    bsdf = next(nd for nd in n if nd.type == 'BSDF_PRINCIPLED')
    lk = next(l for l in nt.links if l.to_socket == bsdf.inputs['Base Color'])
    src = lk.from_socket
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.010; nz.inputs['Detail'].default_value = 6
    nz.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.5 + 0.5 * (0.5 - cover) - 0.03
    cr.inputs['From Max'].default_value = 0.5 + 0.5 * (0.5 - cover) + 0.03
    L.new(nz.outputs['Fac'], cr.inputs['Value'])
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
    hz_ = n.new('ShaderNodeMapRange'); hz_.inputs['From Min'].default_value = z0; hz_.inputs['From Max'].default_value = z1
    L.new(sep.outputs['Z'], hz_.inputs['Value'])
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(cr.outputs['Result'], mul.inputs[0]); L.new(hz_.outputs['Result'], mul.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(mul.outputs[0], mx.inputs['Factor'])
    L.new(src, mx.inputs[6])
    mx.inputs[7].default_value = W.hexc(color) if hasattr(W, 'hexc') else (0.14, 0.14, 0.05, 1)
    nt.links.remove(lk)
    L.new(mx.outputs[2], bsdf.inputs['Base Color'])


def mat_paving(name='Paving'):
    """Temenos paving: warm mid-tone local limestone flags (~1.4 x 0.9 m, running bond) with dark joints,
    per-flag tone variation, broad dirt and wear, and a joint bump (r3 follow-up: the old #D9CFBC
    flat paving rendered as a near-white void)."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    co = n.new('ShaderNodeTexCoord').outputs['Object']
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 1.4; br.inputs['Row Height'].default_value = 0.9
    br.inputs['Mortar Size'].default_value = 0.018; br.inputs['Mortar Smooth'].default_value = 0.3
    br.inputs['Bias'].default_value = 0.0
    br.offset = 0.5; br.squash = 1.0
    br.inputs['Color1'].default_value = W.hexc('#BCAC90'); br.inputs['Color2'].default_value = W.hexc('#A8977A')
    br.inputs['Mortar'].default_value = W.hexc('#5E5242')
    L.new(co, br.inputs['Vector'])
    # broad dirt / wear: darker, browner patches, and a finer grime noise
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 5
    L.new(co, nz.inputs['Vector'])
    dm = n.new('ShaderNodeMapRange'); dm.inputs['From Min'].default_value = 0.45; dm.inputs['From Max'].default_value = 0.70
    dm.inputs['To Max'].default_value = 0.55
    L.new(nz.outputs['Fac'], dm.inputs['Value'])
    c1 = n.new('ShaderNodeMix'); c1.data_type = 'RGBA'
    L.new(dm.outputs['Result'], c1.inputs['Factor'])
    L.new(br.outputs['Color'], c1.inputs['A']); c1.inputs['B'].default_value = W.hexc('#7E6E58')
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 2.5; nz2.inputs['Detail'].default_value = 8
    L.new(co, nz2.inputs['Vector'])
    gm = n.new('ShaderNodeMapRange'); gm.inputs['From Min'].default_value = 0.3; gm.inputs['From Max'].default_value = 0.7
    gm.inputs['To Min'].default_value = 0.0; gm.inputs['To Max'].default_value = 0.22
    L.new(nz2.outputs['Fac'], gm.inputs['Value'])
    c2 = n.new('ShaderNodeMix'); c2.data_type = 'RGBA'
    L.new(gm.outputs['Result'], c2.inputs['Factor'])
    L.new(c1.outputs['Result'], c2.inputs['A']); c2.inputs['B'].default_value = W.hexc('#6A5C4A')
    L.new(c2.outputs['Result'], p.inputs['Base Color'])
    # worn flags are a little smoother; joints rough
    rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.55; rr.inputs['To Max'].default_value = 0.9
    L.new(br.outputs['Fac'], rr.inputs['Value'])
    L.new(rr.outputs['Result'], p.inputs['Roughness'])
    bmp = n.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.6; bmp.inputs['Distance'].default_value = 0.01
    inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    L.new(br.outputs['Fac'], inv.inputs[1]); L.new(inv.outputs[0], bmp.inputs['Height'])
    L.new(bmp.outputs['Normal'], p.inputs['Normal'])
    W._finish_material(m, p.outputs[0], True)
    return m


def statue_materials():
    bronze = mat_bronze()
    marble = W.mat('Marble', '#E6DCCB', rough=0.38, spec=0.5, var=0.04, var_scale=0.3, sss=0.15,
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
    # ridge tiles
    if axis == 'X':
        _cube(bm, (cx, cy, z + h + 0.08), (lx + 2 * over, 0.42, 0.30), mi)
    else:
        _cube(bm, (cx, cy, z + h + 0.08), (0.42, ly + 2 * over, 0.30), mi)


def _openings(bm, lx, ly, h, rnd, faces=('x-', 'x+', 'y-', 'y+'), mi=3, hfloor=None):
    """Dark doors and small window slits on the outer walls (sunk 4 m walls: ground at z=0)."""
    for f in faces:
        L = ly if f[0] == 'x' else lx
        sgn = 1 if f[1] == '+' else -1
        def put(u, z, w, hh):
            if f[0] == 'x':
                _cube(bm, (sgn * (lx / 2 + 0.04), u, z), (0.12, w, hh), mi)
            else:
                _cube(bm, (u, sgn * (ly / 2 + 0.04), z), (w, 0.12, hh), mi)
        if rnd.random() < 0.6:
            put(rnd.uniform(-L * 0.3, L * 0.3), 1.1, 1.3, 2.2)                     # door
        nwin = int(L / 4.5)
        zw = h - 1.5 if h > 5.5 else h - 1.3
        for k in range(nwin):
            if rnd.random() < 0.65:
                put(-L / 2 + (k + 0.5) * L / nwin, zw, 0.45, 0.9)                 # window slit
        if h > 7.0:
            for k in range(nwin):
                if rnd.random() < 0.4:
                    put(-L / 2 + (k + 0.5) * L / nwin, 2.6, 0.35, 0.7)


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
        court_xy = (wd / 2, 0.0)
        _openings(bm, lx, ly, min(hh), rnd, faces=('x-', 'y-', 'y+'))
    elif kind == 'flat':
        _cube(bm, (0, 0, (h - 4) / 2), (lx, ly, h + 4), 0)
        _cube(bm, (0, 0, h + 0.35), (lx - 1.0, ly - 1.0, 0.7), 2)
        _cube(bm, (lx * 0.25, ly * 0.2, h + 1.5), (lx * 0.4, ly * 0.45, 3.0), 0)
        _openings(bm, lx, ly, h, rnd)
    else:  # 'hip'
        _cube(bm, (0, 0, (h - 4) / 2), (lx, ly, h + 4), 0)
        _hip(bm, (0, 0, h), lx, ly, min(lx, ly) / 2 * pitch)
        _openings(bm, lx, ly, h, rnd)
    ob = W.bm_to_obj(name, bm, mats)
    if kind == 'court':
        ob['court'] = court_xy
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


def _tear(bm, cx, cz, rx, rz, ymin, seed, side=1):
    """Rip a ragged hole in the shell (faces on the y*side > ymin side within a noisy ellipse around
    (cx, cz)): Pliny's 'vast cavities' where the bronze burst open on impact."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if c.y * side < ymin:
            continue
        a = math.atan2(c.z - cz, c.x - cx)
        k = 1 + 0.25 * math.sin(3 * a + ph[0]) + 0.15 * math.sin(7 * a + ph[1]) + 0.08 * math.sin(13 * a + ph[2])
        if ((c.x - cx) / (rx * k)) ** 2 + ((c.z - cz) / (rz * k)) ** 2 < 1:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    return bm


def _ruin_damage(bm, M, o, sink, seed):
    """r7 (structure minor): the fallen torso is not an inflatable. (1) The piece sinks `sink` m and every
    vertex below the paving is pressed onto it, so the contact side is flattened (a ~15 % crush of the
    section); (2) 4 crumple dents (r 0.4-0.8 m, 0.15 m deep) in the shoulders and back; (3) of the 13
    crown rays, 3 are bent 20-40 deg at the socket and 2 snapped off and returned as bmeshes laid flat on
    the paving (world coordinates). M: the piece's matrix (statue units -> world), o: the OFF shift."""
    rnd = random.Random(seed)
    Mi = M.inverted()
    bm.normal_update()
    # dents (statue units; the back is +Y, facing up on the fallen body)
    for cx, cy, cz, r, dep in ((0.165, 0.050, 1.420, 0.040, 0.009), (-0.150, 0.060, 1.445, 0.030, 0.009),
                               (0.095, 0.090, 1.200, 0.047, 0.009), (-0.120, 0.075, 1.330, 0.026, 0.008)):
        c = Vector((cx + o.x, cy + o.y, cz))
        for v in bm.verts:
            d2 = (v.co - c).length_squared
            if d2 < (2.5 * r) ** 2 and v.normal.y > 0.1:
                v.co -= v.normal * dep * math.exp(-d2 / r ** 2)
    # rays: 9-vertex components in the crown zone
    comps = []
    seen = set()
    bm.verts.index_update()
    hc = HEAD_M @ HEAD_C + o
    for v in bm.verts:
        if v.index in seen or (v.co - hc).length > 0.40:
            continue
        stack = [v]; comp = []
        seen.add(v.index)
        while stack:
            u = stack.pop(); comp.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen:
                    seen.add(w.index); stack.append(w)
        if len(comp) == 9 and max((u.co - hc).length for u in comp) > 0.16 and \
                all(w in comp for u in comp for f in u.link_faces for w in f.verts):
            comps.append(comp)
    rnd.shuffle(comps)
    loose = []
    for k, comp in enumerate(comps[:5]):
        tip = max(comp, key=lambda u: (u.co - hc).length)
        roots = sorted(comp, key=lambda u: (u.co - hc).length)[:4]
        rc = sum((u.co for u in roots), Vector()) / 4
        if k < 3:                                  # bent at the socket
            ax = (tip.co - rc).cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
            R = Matrix.Rotation(math.radians(rnd.uniform(20, 40)), 3, ax)
            for u in comp:
                if u not in roots:
                    u.co = rc + R @ (u.co - rc)
        else:                                      # snapped off: lay it on the paving
            pts = [M @ u.co for u in comp]
            faces = [[comp.index(u) for u in f.verts] for f in {f for u in comp for f in u.link_faces}]
            loose.append((pts, faces))
            bmesh.ops.delete(bm, geom=comp, context='VERTS')
    # the contact side: sink and press onto the paving
    for v in bm.verts:
        w = M @ v.co
        w.z -= sink
        if ZS - 0.6 < w.z < ZS + 0.01:              # (deeper parts stay buried: no flat 'puddle' of the
            w.z = ZS + 0.01                         #  buried hand spread on the paving)
        v.co = Mi @ w
    out = []
    for k, (pts, faces) in enumerate(loose):
        c = sum(pts, Vector()) / len(pts)
        tip = max(pts, key=lambda p_: (p_ - c).length)
        d = (tip - c).normalized()
        yaw = rnd.uniform(0, 2 * math.pi)
        R1 = d.rotation_difference(Vector((math.cos(yaw), math.sin(yaw), 0))).to_matrix()
        P = [R1 @ (p_ - c) for p_ in pts]
        # roll about the ray axis so the broad blade lies flat (smallest vertical extent)
        ax = Vector((math.cos(yaw), math.sin(yaw), 0))
        best = None
        for a in range(0, 180, 10):
            Rr = Matrix.Rotation(math.radians(a), 3, ax)
            zs = [(Rr @ p_).z for p_ in P]
            if best is None or max(zs) - min(zs) < best[0]:
                best = (max(zs) - min(zs), Rr)
        P = [best[1] @ p_ for p_ in P]
        zmin = min(p_.z for p_ in P)
        out.append((P, faces, -zmin))
    return out


def _cavity_fill(bms, box, n, seed, rings=()):
    """Great stones wedged in the hollow (ballast, Pliny NH 34.41) and an iron grid of bars and rings,
    in figure-local coordinates inside box ((x0,x1),(y0,y1),(z0,z1))."""
    rnd = random.Random(seed)
    (x0, x1), (y0, y1), (z0, z1) = box
    for i in range(n):
        sz = rnd.uniform(0.016, 0.034)
        c = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1)))
        M = Matrix.Translation(c) @ Euler((rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))).to_matrix().to_4x4() @ \
            Matrix.Diagonal((sz, sz * rnd.uniform(0.6, 1.0), sz * rnd.uniform(0.5, 0.9), 1))
        bmesh.ops.create_cube(bms['stone'], size=1.0, matrix=M)
    # vertical iron bars and horizontal hoops
    cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    for i in range(5):
        x = x0 + (x1 - x0) * (i + 0.5) / 5
        W._tube(bms['iron'], [(x, cy, z0 - 0.02), (x + rnd.uniform(-0.01, 0.01), cy, z1 + 0.02)], [0.004, 0.004], 5)
    for z in rings:
        pts = [(cx + math.cos(t) * (x1 - x0) * 0.62, cy + math.sin(t) * (y1 - y0) * 0.62, z)
               for t in [2 * math.pi * k / 16 for k in range(17)]]
        W._tube(bms['iron'], pts, [0.004] * 17, 5)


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
        for f in bm.faces:                 # r4: one weathering state for every fallen piece (the head,
            f.material_index = 0           # lips, crown and eyes included -- no polished head on a green body)
        o = W.bm_to_obj(nm, bm, ruin_mat, smooth=True)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.0045; sol.offset = -1.0
        o.matrix_world = M
        pieces.append(o)
        return o

    def core(axes, nm, M, seed):
        bms = {'stone': bmesh.new(), 'iron': bmesh.new()}
        _armature(bms, axes, 0.020, seed, rod_out=0.02 if 'Legs' in nm else 0.05)
        a = W.bm_to_obj(nm + 'Stone', bms['stone'], stone_m); a.matrix_world = M
        b = W.bm_to_obj(nm + 'Iron', bms['iron'], iron_m, smooth=True); b.matrix_world = M
        pieces.extend([a, b])

    KN = 0.50
    nrm_k = (0.15, -0.1, 1.0)
    # lower legs standing on the pedestal
    shell(_cut(me, KN, nrm_k, True, 0.035, 1), 'RuinLegs', MW)
    o = Vector((OFF.x, OFF.y, 0))
    V = lambda *t: Vector(t) + o
    core([(V(-0.063, 0.016, 0.06), V(-0.073, -0.014, KN - 0.03), V(-0.073, -0.014, KN - 0.02)),
          (V(0.074, 0.000, 0.06), V(0.082, -0.075, KN - 0.05), V(0.082, -0.075, KN - 0.04)),
          (V(0.260, -0.014, 0.02), V(0.268, -0.040, KN - 0.03), V(0.268, -0.040, KN - 0.02))],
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
    fx, fy, _ = local_dir(0, 13.0, 0)          # clear of the krepis (half-width 10.4 m)
    MB = (Matrix.Translation((fx, fy, ZS + 1.5)) @ Matrix.Rotation(ROT + 0.25, 4, 'Z') @
          Matrix.Diagonal((SCALE, SCALE, SCALE, 1)) @ Matrix.Rotation(math.radians(8), 4, 'Y') @
          Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation(-k))
    # (the statue mesh is already shifted by OFF: thigh centres at x ~ 0.08 + OFF.x / -0.07 + OFF.x)
    _tear(bm_th, 0.080 + o.x, 0.72, 0.045, 0.11, 0.02 + o.y, 31)     # burst open on the back of the left thigh
    _tear(bm_th, -0.070 + o.x, 0.64, 0.035, 0.07, 0.02 + o.y, 33)    # and a smaller split in the right thigh
    shell(bm_th, 'RuinThighs', MB)
    core([(V(-0.073, -0.014, KN + 0.02), V(-0.086, 0.006, WB), V(-0.073, -0.014, KN + 0.02)),
          (V(0.082, -0.075, KN + 0.02), V(0.086, 0.006, WB), V(0.082, -0.075, KN + 0.02)),
          (V(0, 0.01, 0.93), V(0, 0.0, WB), V(0, 0.0, WB))], 'RuinThighCore', MB, 5)
    # torso: shifted on along the fall line by ~2 m and twisted a little, as if it rolled on impact
    piv = Vector((OFF.x, OFF.y, WB))
    MT = MB @ Matrix.Translation(piv + Vector((0.02, 0.0, 0.13))) @ Matrix.Rotation(math.radians(-14), 4, 'Z') @ \
        Matrix.Rotation(math.radians(6), 4, 'Y') @ Matrix.Translation(-piv)
    _tear(bm_to, -0.02 + o.x, 1.27, 0.10, 0.13, 0.02 + o.y, 32)          # the back split open: the hollow interior
    MT = Matrix.Translation((0, 0, -0.45)) @ MT          # r7: settled 0.45 m into its crushed contact side
    loose = _ruin_damage(bm_to, MT, o, 0.0, 12)
    shell(bm_to, 'RuinTorso', MT)
    # the two snapped rays on the paving beside the head
    hw_ = MT @ (HEAD_M @ HEAD_C + o)
    for k, (P, faces, lift) in enumerate(loose):
        a_ = math.radians(FACE_AZ) + (0.9 if k == 0 else -0.7)
        base = Vector((hw_.x + math.sin(a_) * (3.5 + 1.5 * k), hw_.y + math.cos(a_) * (3.5 + 1.5 * k), ZS + 0.01 + lift))
        bmr = bmesh.new()
        vs_ = [bmr.verts.new(base + p_) for p_ in P]
        for f in faces:
            try:
                bmr.faces.new([vs_[i] for i in f])
            except ValueError:
                pass
        bmesh.ops.recalc_face_normals(bmr, faces=bmr.faces[:])
        ro = W.bm_to_obj('RuinRay%d' % k, bmr, ruin_mat, smooth=False)
        pieces.append(ro)
    core([(V(0, 0.01, WB), V(0, 0.012, 1.48), V(0, 0.0, WB)),
          (V(0, 0.012, 1.42), V(-0.2, 0.014, 1.456), V(0, 0.0, WB)),
          (V(0, 0.012, 1.42), V(0.2, 0.014, 1.456), V(0, 0.0, WB))], 'RuinTorsoCore', MT, 6)
    # the cavities: great ballast stones and the iron grid, seen through the tears
    for nm, M, box, n, rings, sd in (
            ('RuinTorsoFill', MT, ((-0.09 + o.x, 0.05 + o.x), (-0.04 + o.y, 0.05 + o.y), (1.15, 1.40)), 40, (1.20, 1.30, 1.38), 41),
            ('RuinThighFill', MB, ((0.050 + o.x, 0.115 + o.x), (-0.050 + o.y, 0.030 + o.y), (0.62, 0.84)), 16, (0.66, 0.78), 42)):
        bms = {'stone': bmesh.new(), 'iron': bmesh.new()}
        _cavity_fill(bms, box, n, sd, rings)
        a_ = W.bm_to_obj(nm + 'Stone', bms['stone'], stone_m); a_.matrix_world = M
        b_ = W.bm_to_obj(nm + 'Iron', bms['iron'], iron_m, smooth=True); b_.matrix_world = M
        pieces.extend([a_, b_])
    # spilled stone blocks of the core and broken crown rays on the paving
    rnd = random.Random(9)
    rs = W.mat('RuinStone', '#A89C84', 0.85, var=0.15)
    for i in range(16):
        a = rnd.uniform(-0.7, 0.7) + math.radians(FACE_AZ)
        rr = rnd.uniform(11.5, 36)
        pieces.append(W.box('RuinBlock%d' % i, (rnd.uniform(0.8, 1.8), rnd.uniform(0.7, 1.5), rnd.uniform(0.5, 1.0)),
                            (math.sin(a) * rr, math.cos(a) * rr, ZS + 0.3), rs,
                            rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3))))
    for o_ in pieces:
        o_.name = 'Ruin' + o_.name if not o_.name.startswith('Ruin') else o_.name
        o_.hide_render = True
    return pieces


def make_ship(name, kind, length, mats, sail=True, oars=0, cargo=None, brace_deg=25.0, collection=None,
              oars_out=True):
    """Hellenistic ship (bow +X, waterline z=0) built on W.make_boat's hull: adds a bronze ram and a
    curving aphlaston (galley) or a swan-neck sternpost (merchantman), mast and yard with forestay and
    backstay, and either a billowing square linen sail with vertical brailing lines (set at an angle
    to the keel, braced to the wind) or the sail furled along the yard. No lateen rig."""
    wood, linen, rope, bronze_ram, paint = mats['wood'], mats['sail'], mats['rope'], mats['ram'], mats['paint']
    hull = W.make_boat(name + '_h', kind, length, mats=dict(wood=wood, sail=linen, rope=rope), sail=False,
                       oars=0 if kind == 'galley' else oars, cargo=cargo)
    parts = [hull]
    beam = length * (0.22 if kind != 'galley' else 0.14)
    depth = length * 0.07
    top = depth * 0.70                          # gunwale height above the waterline (approx.)
    bm = bmesh.new()
    # r5 (structure major): the hull surface of W.hull, so the posts, strakes and outriggers are rooted
    # in it (r4: the aphlaston started 2.5 m above the stern gunwale and floated over the water)
    sheer = 0.06 if kind == 'galley' else 0.08

    def hull_w(t):
        return beam / 2 * (math.sin(math.pi * t) ** 0.55) + 0.02

    def hull_gw(t):                              # gunwale height above the waterline at station t
        if kind == 'galley':
            # r6 (structure): a bow sheer too (r5's strake top ran level to the bow)
            rise = sheer * length * 0.25 * (max(0.0, 1 - 2 * t) ** 3) + 0.03 * length * (max(0.0, 2 * t - 1) ** 3)
        else:
            rise = sheer * length * 0.2 * ((2 * t - 1) ** 2)
        return rise + depth * (0.3 + 0.7 * math.sin(math.pi * t) ** 0.4) - depth * 0.55
    if kind == 'galley':
        # stern ornament (aphlaston): the sternpost grows out of the hull's run, rises past the stern
        # and curls forward over the steersman (its root is buried in the hull)
        root = [(-length * 0.40, 0, hull_gw(0.10) - 0.9), (-length * 0.455, 0, hull_gw(0.045) - 0.35),
                (-length * 0.495, 0, hull_gw(0.0) + 0.45)]
        cx0, cz0 = -length * 0.505, hull_gw(0.0) + 1.0
        # the aphlaston is a FAN of three curved timbers that spread a little as they rise and curl
        # forward (~3.5 m above the stern), the curl clearly open against the sky
        for fy in (-1, 0, 1):
            pts = [Vector(p_) for p_ in root]
            for i in range(12):
                t = i / 11
                a = t * 2.55
                pts.append(Vector((cx0 - 1.05 * math.sin(a) * (1 - 0.35 * t), fy * (0.10 + 0.45 * t),
                                   cz0 + 1.9 * (1 - math.cos(a)))))
            W._ptube(bm, pts, [0.42, 0.40, 0.34] + [0.24 - 0.16 * i / 11 for i in range(12)], 8, cap=True)
        # bow: stem post rising over the ram, proembolion
        W._tube(bm, [(length * 0.44, 0, hull_gw(0.94) - 0.8), (length * 0.50, 0, hull_gw(1.0) + 0.6),
                     (length * 0.52, 0, top + 0.6), (length * 0.50, 0, top + 1.6)], [0.30, 0.27, 0.22, 0.14], 8)
        # raised bulwark strakes following the hull's planform and sheer (r5: r4's straight boxes stood
        # clear of the tapering hull at both ends), with the painted wale band along them
        bmo = bmesh.new()
        bmp = bmesh.new()
        port_m = bpy.data.materials.get('OarPort') or W.mat('OarPort', '#0C0907', 0.9)
        ts = [0.05 + 0.90 * k / 24 for k in range(25)]
        for s_ in (-1, 1):
            rings = []
            for t in ts:
                x = (t - 0.5) * length
                w = hull_w(t); g = hull_gw(t)
                hi = g + 0.62 * math.sin(math.pi * t) ** 0.35
                rings.append([bmo.verts.new(c) for c in ((x, s_ * (w + 0.07), g - 0.30), (x, s_ * (w + 0.07), hi),
                                                          (x, s_ * (w - 0.08), hi), (x, s_ * (w - 0.08), g - 0.30))])
            for r0, r1 in zip(rings[:-1], rings[1:]):
                for k in range(4):
                    bmo.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
            bmo.faces.new(rings[0][::-1]); bmo.faces.new(rings[-1])
            W._tube(bm, [((t - 0.5) * length, s_ * (hull_w(t) + 0.10), hull_gw(t) + 0.20) for t in ts[::3]],
                    [0.12] * len(ts[::3]), 6)
            # outrigger (parexeiresia) box carrying the upper oars, on the strake amidships
            bmesh.ops.create_cube(bmo, size=1.0, matrix=Matrix.Translation((length * 0.02, s_ * (beam * 0.47 + 0.2), top + 0.05)) @
                                  Matrix.Diagonal((length * 0.62, 0.45, 0.7, 1)))
            for xs_ in (-0.28, 0.32):          # its end brackets down onto the strake
                bmesh.ops.create_cube(bmo, size=1.0, matrix=Matrix.Translation((length * xs_, s_ * (beam * 0.47 - 0.15), top - 0.15)) @
                                      Matrix.Diagonal((0.5, 0.9, 0.7, 1)))
            # r6 (structure): a row of dark oar ports (0.12 m at 0.95 m pitch) in the outrigger's face
            y_o = s_ * (beam * 0.47 + 0.2 + 0.225 + 0.004)
            n_p = int(length * 0.60 / 0.95)
            for k_ in range(n_p):
                xp = length * 0.02 - length * 0.30 + 0.95 * (k_ + 0.5)
                bmesh.ops.create_cube(bmp, size=1.0, matrix=Matrix.Translation((xp, y_o, top + 0.05)) @
                                      Matrix.Diagonal((0.12, 0.012, 0.12, 1)))
        # r6 (structure): a raised central catwalk (0.6 m wide, 0.3 m high) and a stern deck
        g_mid = hull_gw(0.5)
        bmesh.ops.create_cube(bmo, size=1.0, matrix=Matrix.Translation((0.0, 0, g_mid + 0.15)) @
                              Matrix.Diagonal((length * 0.66, 0.6, 0.3, 1)))
        bmesh.ops.create_cube(bmo, size=1.0, matrix=Matrix.Translation((-length * 0.39, 0, hull_gw(0.11) + 0.25)) @
                              Matrix.Diagonal((length * 0.10, hull_w(0.11) * 1.5, 0.25, 1)))
        parts.append(W.bm_to_obj(name + '_ports', bmp, port_m))
        hp = W.bm_to_obj(name + '_post', bm, paint, smooth=True)
        parts.append(hp)
        # oars run out from the outrigger, each with a little individual stagger
        rr_ = random.Random(len(name) * 7 + int(length))
        n_o = max(6, oars)
        for s in (-1, 1):
            for i in range(n_o if oars_out else 0):      # moored at the quay: oars shipped (r5)
                x = -length * 0.28 + length * 0.58 * i / (n_o - 1)
                p0 = Vector((x, s * (beam * 0.47 + 0.4), top + 0.05))
                sw = math.radians(rr_.uniform(-8, 8) - 6)
                dip = math.radians(24 + rr_.uniform(-4, 4))
                Lo = 5.2
                p1 = p0 + Vector((math.sin(sw) * math.cos(dip), s * math.cos(sw) * math.cos(dip), -math.sin(dip))) * Lo
                W._tube(bmo, [p0 - (p1 - p0).normalized() * 0.8, p1], [0.05, 0.05], 5)
                bmesh.ops.create_cube(bmo, size=1.0, matrix=Matrix.Translation(p1) @
                                      (p1 - p0).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4() @
                                      Matrix.Diagonal((0.04, 0.22, 0.9, 1)))
        parts.append(W.bm_to_obj(name + '_outrig', bmo, wood))
        bmr = bmesh.new()
        bmesh.ops.create_cone(bmr, segments=8, radius1=0.42, radius2=0.08, depth=2.6, cap_ends=True,
                              matrix=Matrix.Translation((length * 0.53 + 1.0, 0, -0.15)) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
        parts.append(W.bm_to_obj(name + '_ram', bmr, bronze_ram, smooth=True))
    else:
        # swan-neck sternpost (cheniskos) growing out of the stern (r5: rooted in the hull) and a rounded stem
        root = [(-length * 0.40, 0, hull_gw(0.10) - 0.8), (-length * 0.46, 0, hull_gw(0.04) - 0.2),
                (-length * 0.50, 0, hull_gw(0.0) + 0.35)]
        cx0, cz0 = -length * 0.505, hull_gw(0.0) + 0.7
        pts = list(root)
        for i in range(10):
            t = i / 9
            a = t * 2.8
            pts.append((cx0 - 0.9 * math.sin(a), 0, cz0 + 2.2 * (1 - math.cos(a)) * 0.55))
        W._ptube(bm, pts, [0.36, 0.34, 0.32] + [0.30 - 0.2 * i / 9 for i in range(10)], 8, cap=True)
        W._tube(bm, [(length * 0.42, 0, hull_gw(0.92) - 0.6), (length * 0.50, 0, hull_gw(1.0) + 0.3),
                     (length * 0.53, 0, top + 0.5), (length * 0.55, 0, top + 1.4)], [0.28, 0.25, 0.2, 0.14], 8)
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
          elev_end=None, frames=240, show_ruin=False, shift=None, quay_fill=False):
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
        cfo = bpy.data.objects.get('CodaSkyFill')
        if cfo:
            cfo.hide_render = not show_ruin
        qf = bpy.data.objects.get('QuayFill')
        if qf:
            qf.hide_render = not quay_fill
        if shift:                     # (shot name, shift_y): a rising front instead of tilting the camera up
            cam = bpy.data.objects.get('Cam_' + shift[0])
            if cam is not None:
                cam.data.shift_y = shift[1]
    return setup


FOG_DAY = dict(dist=6500, color='#CDBBA6', strength=1.0, maxf=0.6, start=400, far=(6000.0, 20000.0))


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------

def build(quality):
    import time as _time
    _t0 = [_time.time()]

    def _t(label):
        print('  build %-14s %6.1fs' % (label, _time.time() - _t0[0]))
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
    paving = mat_paving()
    temple_m = W.mat('TempleStone', '#E2D8C4', rough=0.55, var=0.05, var_scale=0.2, sss=0.05)
    ground = W.mat_ground('Ground', ['#B49E78', '#9E8A60', '#8A7D55'], scale=0.004, detail_scale=0.08,
                          slope_rock='#BDAE90', bump=0.25, bump_scale=0.6, low=(1.2, 3.0, '#CDBB94', '#C1AE88'))
    _maquis_patches(ground)
    caria_m = W.mat_ground('Caria', ['#6E7A5A', '#5B6648', '#7A7560'], scale=0.0006, detail_scale=0.004,
                           slope_rock='#8C8470', bump=0.2)
    sea = W.mat_water('Sea', color='#1B5F6A', rough=0.15, wave_scale=0.5, wave_strength=1.4, anim_speed=0.03)
    wood = W.mat('Wood', '#5E412A', 0.7, var=0.2, var_scale=6)
    hullpaint = W.mat('HullPitch', '#3A2A1E', 0.5, var=0.2, var_scale=3, var_color='#5A4030')
    linen = W.mat('Linen', '#E6DCC4', 0.85, translucent=0.25, var=0.08, var_scale=3)
    bark = W.mat('Bark', '#5A4A3A', 0.9)
    cyp_leaf = W.mat_leaf('CypressLeaf', '#2C3F25', 0.25, var_color='#3B5230')
    olive_leaf = W.mat_leaf('OliveLeaf', '#717A64', 0.10, var_color='#88927E')   # r4: less back-lit glow (read yellow at dusk)
    pine_leaf = W.mat_leaf('PineLeaf', '#3E5530', 0.25, var_color='#566B3A')
    shrub_leaf = W.mat_leaf('Phrygana', '#7D7A4E', 0.2, var_color='#6A7044')

    _t('terrain & sea')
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

    _t('the Colossus o')
    # ---------------- the Colossus on its pedestal ----------------
    statue = make_colossus(bronze)
    # r6: a vertex-only (unrendered) box round the head and hair: the declared subject of the close-up
    # (shot 5) for lib/motion_check.py
    bmh = bmesh.new()
    for cx_ in (-0.12, 0.12):
        for cy_ in (-0.13, 0.14):
            for cz_ in (1.565, 1.835):
                bmh.verts.new(to_world((cx_, cy_, cz_)))
    hp_ = W.bm_to_obj('HeliosHeadProxy', bmh)
    hp_.hide_render = True
    make_pedestal(marble, marble_dark)
    ruin_m = mat_bronze('BronzeWeathered', base='#6E5A44', hi='#86704F', recess='#2E241A', green='#3F7A70',
                        green_amt=1.0, patina=0.85, patina_min=0.80, rough=0.45)   # r6 (history): crust #3F7A70, floor 0.8 (r5: #4F8C80, 0.70)
    make_ruin(statue, ruin_m)
    # low warm rim light on the fallen body (coda only; toggled in light())
    # light-linked to the bronze pieces only, so it leaves no footprint on the paving or the people
    ld = bpy.data.lights.new('RuinRim', 'AREA'); ld.size = 16.0; ld.energy = 2600.0   # r5: 5000 -> 2600
    ld.spread = math.radians(60)        # r5: narrower, aimed at the torso, not the fallen head
    ld.color = (1.0, 0.80, 0.62)                        # r5: less orange (lit verdigris read mustard-yellow)
    rim = bpy.data.objects.new('RuinRimLight', ld); W.link(rim)
    rim.location = local_dir(34, 40, ZS + 3.5)
    tgt = Vector(local_dir(-2, 19, ZS + 1.5))
    rim.rotation_euler = (tgt - rim.location).to_track_quat('-Z', 'Y').to_euler()
    rim.hide_render = True
    # r5 (light): cool skylight in the coda's shade (target #8FA2C8 on the paving), a large camera-invisible card
    # high over the temenos; on in the coda only (light())
    cf = bpy.data.lights.new('CodaSkyFill', 'AREA'); cf.size = 70.0; cf.energy = 7000.0
    cf.color = tuple(W.hexc('#7890C8')[:3])     # bluer than the #8FA2C8 target: the paving albedo is warm
    cfo = bpy.data.objects.new('CodaSkyFill', cf); W.link(cfo)
    cfo.location = local_dir(-10, 30, ZS + 40)
    cfo.rotation_euler = (0, 0, 0)
    for attr in ('visible_camera', 'visible_glossy'):
        try:
            setattr(cfo, attr, False)
        except Exception:
            pass
    cfo.hide_render = True
    recv = bpy.data.collections.new('RuinRimReceivers')
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.startswith('Ruin') and 'Block' not in o.name and 'Fill' not in o.name:
            recv.objects.link(o)
    rim.light_linking.receiver_collection = recv
    print('rim light receivers', len(recv.objects))

    # (ships, people and birds are built before the town and the vegetation: their joins and bakes
    #  re-evaluate the depsgraph, which is slow once ~15k instances exist)
    _t('ships')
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

    def ship(name, kind, length, pos, heading_deg, speed=0.0, sail=True, oars=0, cargo=None, brace=25.0,
             oars_out=True):
        b = make_ship(name, kind, length, shipm[kind], sail=sail, oars=oars, cargo=cargo, brace_deg=brace,
                      collection=ships, oars_out=oars_out)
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
    ship('Trihemiolia1', 'galley', 30, (515, 528), 72, speed=3.0, sail=False, oars=26)   # rows out at dawn
    ship('DawnMerchant', 'merchant', 22, (1980, 3260), 280, speed=2.5, sail=True, brace=-30)
    ship('DawnMerchant2', 'merchant', 18, (1500, 3400), 250, speed=2.5, sail=True, brace=-25)
    ship('Trihemiolia2', 'galley', 28, (2200, 3600), 285, speed=4.0, sail=False, oars=24)
    for k, (x, y, hd) in enumerate([(380, 470, 270), (400, 510, 265), (430, 300, 200), (470, 420, 20),
                                    (360, 250, 275), (365, 290, 272), (372, 602, 300), (340, 560, 268),
                                    (410, 445, 250)]):
        ship('Galley%d' % k, 'galley', rnd.uniform(26, 32), (x, y), hd, speed=0.8 if k == 3 else 0.0,
             sail=k in (3, 8), oars=22)
    # r5: the opening is on the west quay of Mandraki among galleys moored stern-to (oars shipped, sails
    #     furled), their aphlasta against the dawn; the camera trucks along the quay (shot 1)
    for k, (y, L, hd) in enumerate(((452.0, 28.0, 91.0), (462.5, 27.0, 88.5), (473.0, 29.0, 90.5), (483.5, 26.5, 89.0))):
        ship('GalleyQ%d' % k, 'galley', L, (308.6 + 0.9 + L / 2, y), hd, sail=False, oars=22, oars_out=False)
    # r6 (light): skylight off the water onto the near hull sides, so the planking holds ~12-20 instead
    # of crushing to black (r5: 10 % of the end frame < 8): a camera- and reflection-invisible 2 x 12 m
    # 4500 K card low over the water, facing the moored hulls; shot 1 only
    qd = bpy.data.lights.new('QuayFill', 'AREA'); qd.shape = 'RECTANGLE'; qd.size = 12.0; qd.size_y = 2.0
    qd.energy = 80.0; qd.color = tuple(W.blackbody_rgb(4500))
    qfo = bpy.data.objects.new('QuayFill', qd); W.link(qfo)
    qfo.location = (322.0, 443.5, 0.6)
    qfo.rotation_euler = (Vector((322.0, 452.0, 1.4)) - Vector(qfo.location)).to_track_quat('-Z', 'Y').to_euler()
    for attr in ('visible_camera', 'visible_glossy'):
        try:
            setattr(qfo, attr, False)
        except Exception:
            pass
    qfo.hide_render = True
    # merchantmen with square sails (no lateen!) arriving in the Great Harbour and at sea
    for k, (x, y, hd, spd) in enumerate([(820, 120, 215, 2.0), (1100, 700, 230, 2.5), (1500, -300, 260, 2.0),
                                         (2400, 1500, 240, 2.5), (950, -600, 300, 1.5), (3200, 600, 250, 2.5),
                                         (600, -330, 210, 0.0), (430, -420, 120, 0.0), (640, 800, 250, 1.2),
                                         (760, 760, 205, 2.0), (500, 470, 180, 0.0)]):
        ship('Merchant%d' % k, 'merchant', rnd.uniform(16, 24), (x, y), hd, speed=spd, sail=spd > 0,
             cargo='#9A6A42' if k % 2 else None)

    _t('people')
    # ---------------- people ----------------
    people = W.coll('People')
    mc = {}
    skins = ['#B07A55', '#9A6644', '#C08A66', '#8C5A3C']
    # mostly undyed wool and linen (white, cream, brown); a few muted dyed mantles
    cloths = ['#D9CDB3', '#E6DCC4', '#CFC2A4', '#B9A98A', '#E8E2D2', '#8C7A5E', '#9A5E4C', '#5F6D7C', '#C2A672']
    hairs = ['#2A1E16', '#3A2A1C', '#1A1410', '#4A3424']
    # Rhodians at the sanctuary: citizens in chiton and himation (short Greek curls, some bearded),
    # women in chiton and mantle with an open head-shawl, travellers in petasos, labourers in the
    # exomis with a felt pilos; all with sandals and hands
    specs = [  # garment, cloth2 (mantle), headgear, female, hair_style, beard, pose
        ('chiton', True, None, False, 'greek_short', True, 'arm_forward'),
        ('chiton', True, None, False, 'greek_short', False, None),
        ('chiton', False, 'petasos', False, 'greek_short', False, None),
        ('exomis', False, 'pilos', False, 'cropped', False, None),
        ('chiton', True, None, True, None, None, None),
        ('chiton', True, None, False, 'greek_short', True, 'greet'),
        ('chiton', False, 'petasos', False, 'greek_short', True, 'hand_on_hip'),
        ('chiton', True, None, True, None, None, 'arm_forward'),
        ('exomis', False, None, False, 'cropped', False, None),
        ('chiton', True, 'kausia', False, 'greek_short', False, None),
    ]
    figs = []
    for i, (g, mantle, hg, female, hs, beard, pose) in enumerate(specs):
        p = W.make_person('Rhodian%d' % i, rnd.uniform(1.66, 1.8) if not female else rnd.uniform(1.56, 1.64),
                          skin=rnd.choice(skins), garment=g, cloth=rnd.choice(cloths[:6]),
                          cloth2=rnd.choice(cloths) if mantle else None, hair=rnd.choice(hairs), headgear=hg,
                          headgear_color='#8C7350' if hg != 'pilos' else '#6E5A40', female=female, mats_cache=mc,
                          collection=people, seed=40 + i, hair_style=hs, beard=beard, sandals=True, pose=pose,
                          head_shawl=rnd.choice(['#C9B48C', '#9E3B2E', '#E6DCC4']) if female else None)
        figs.append(W.bake_person(p, 'RhodianB%d' % i))
    for f in figs:
        W.hide_template(f)
    looking = [figs[0], figs[5], figs[7]]          # pointing, or an open raised palm (adoratio) toward the statue
    face_statue = lambda x, y: math.atan2(x, -y) + math.pi     # rotation so the -Y front faces the axis
    # pilgrims round the foot of the pedestal and at the altar, in loose groups facing the statue
    for g_ in range(8):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(14, 40)
        gx, gy = math.cos(a) * rr, math.sin(a) * rr
        for k in range(rnd.randint(2, 5)):
            x, y = gx + rnd.gauss(0, 1.4), gy + rnd.gauss(0, 1.4)
            if abs(x) < 11.5 and abs(y) < 11.5:
                continue
            W.instance(rnd.choice(figs), (x, y, ZS), (0, 0, face_statue(x, y) + rnd.uniform(-0.6, 0.6)), 1.0, people)
    # the group by the pedestal front, the scale reference of shot 4
    for k in range(8):
        x, y, _ = local_dir(-30 + k * 5.5, 13.2 + (k % 3) * 1.2, 0)
        t = looking[k % 3] if k % 2 == 0 else figs[(k * 3) % len(figs)]
        W.instance(t, (x, y, ZS), (0, 0, face_statue(x, y) + rnd.uniform(-0.4, 0.4)), 1.0, people)
    # foreground pilgrims for the scale shot (shot 4), r4: their own varied templates (dress, height,
    # pose), three natural groups with yaw jitter, two pairs talking face to face, two walking past
    def fg_person(nm, seed, h, pose=None, side='L', **kw):
        kw.setdefault('skin', rnd.choice(skins)); kw.setdefault('hair', rnd.choice(hairs))
        p = W.make_person(nm, h, mats_cache=mc, collection=people, seed=seed, sandals=True, **kw)
        if pose == 'staff':          # old man leaning on a staff
            bm_ = bmesh.new()
            bmesh.ops.create_cone(bm_, cap_ends=True, segments=8, radius1=0.016, radius2=0.012, depth=1.62)
            st = W.bm_to_obj('Staff' + nm, bm_, W.mat('StaffWood', '#5A4630', 0.8), people)
            W.hold(st, p, 'L', pose='carry', offset=(0, -0.02, -0.02))
        elif pose == 'point_up':     # r6 (cinema): pointing UP at the statue, the arm raised ~50 deg
            W.set_pose(p, 'point', side)
            W._arm_pose(p, side, (-2.45, -0.12, 0.0), (-0.06, 0.0, 0.0))
        elif pose:
            W.set_pose(p, pose, side)      # toolkit pass 2: 'point', open-hand 'greet' / 'raised'
        return p
    fg = [  # (template, scale)
        (fg_person('Pil0', 140, 1.76, 'greet', garment='chiton', cloth='#E6DCC4', cloth2='#8C7A5E',
                   hair_style='greek_short', beard=True), 1.0),
        (fg_person('Pil1', 141, 1.70, 'point', garment='exomis', cloth='#B9A98A', headgear='pilos',
                   headgear_color='#6E5A40', hair_style='cropped'), 1.0),
        (fg_person('Pil2', 142, 1.60, None, garment='chiton', cloth='#D9CDB3', cloth2='#9A5E4C', female=True,
                   head_shawl='#C9B48C'), 1.0),
        (fg_person('Pil3', 143, 1.68, 'arm_forward', garment='chiton', cloth='#E8E2D2', hair_style='greek_short'),
         0.65),                                                                        # a child
        (fg_person('Pil4', 144, 1.66, 'staff', garment='chiton', cloth='#CFC2A4', cloth2='#5F6D7C',
                   hair='#8A8580', hair_style='greek_short', beard=True), 1.0),        # old man with a staff
        (fg_person('Pil5', 145, 1.74, 'hand_on_hip', garment='chiton', cloth='#C2A672', headgear='petasos',
                   headgear_color='#8C7350', hair_style='greek_short'), 1.0),
        (fg_person('Pil6', 146, 1.58, 'point', side='L', garment='chiton', cloth='#E6DCC4', cloth2='#B9A98A',
                   female=True, head_shawl='#E6DCC4'), 1.0),
        (fg_person('Pil7', 147, 1.79, 'raised', garment='chiton', cloth='#D9CDB3', cloth2='#8C7A5E',
                   headgear='kausia', headgear_color='#6E5A40', hair_style='greek_short'), 1.0),
        (fg_person('Pil8', 148, 1.74, 'point_up', garment='chiton', cloth='#C9B99A', cloth2='#7A5E46',
                   hair_style='greek_short', beard=True), 1.0),                 # r6: points up at the statue
    ]
    fgb = [(W.bake_person(t, t.name + 'B'), sc) for t, sc in fg]
    for t, sc in fgb:
        W.hide_template(t)
    T = lambda k: fgb[k]
    # (template index, az offset, distance, yaw: None = face the statue, or 'face:<j>' = face member j)
    # r5 (cinema): the shot-4 camera is 12 m nearer (41-44 m from the axis, 20 mm), so the groups moved
    # in by ~11 m and a group stands 5-7 m from the lens at the start of the arc (the size ratio reads)
    groups = [
        [(1, -27.0, 33.0, None), (3, -26.2, 32.2, None), (2, -27.8, 32.6, None), (4, -28.6, 34.0, None),
         (0, -25.6, 34.4, None)],
        [(5, -16.6, 23.0, 'face:1'), (7, -14.6, 23.8, 'face:0'), (6, -18.2, 24.6, None), (0, -12.8, 22.4, None),
         (3, -17.2, 24.0, None)],
        [(2, -45.0, 29.0, 'face:1'), (4, -44.0, 29.8, 'face:0'), (1, -46.2, 30.0, None)],
    ]
    # the near group: 5.5-7 m in front of the shot-4 start camera (local_dir(-38, 41)), left of its line of sight
    _c4 = Vector(local_dir(-38, 43, 0)); _f4 = -_c4.normalized(); _l4 = Vector((-_f4.y, _f4.x, 0))
    near4 = []
    # r6 (cinema): a pilgrim pointing up at the statue stands at ~x 0.25 of the frame, so the eye travels
    # from the figure to the statue
    # r6: the group stands 4.2-5.3 m from the lens (r5: 5.8-7 m): with the crown in frame (15 mm, 2.39:1)
    # the bottom edge is ~8 deg above the 0.6 m eye, so only figures this near show to the waist
    for ti, d_, l_, yaw in ((8, 6.2, 5.9, 'statue'), (2, 6.4, 1.8, 'face:0'), (4, 7.3, 4.6, None), (6, 6.3, 3.3, 'statue'),
                            (7, 7.6, 1.2, None)):
        d_, l_ = d_ * 0.70, l_ * 0.70
        q = _c4 + _f4 * d_ + _l4 * l_
        near4.append((ti, math.degrees(math.atan2(q.x, q.y)) - FACE_AZ, q.length, yaw))
    groups.append(near4)
    # r7 (cinema): the arc carries the near group out of frame to the right by mid-shot, so a second group
    # stands where the arc ends, entering from the left edge at ~mid-shot: a man pointing at the statue ends
    # at x ~0.2 of the frame (the scale cue holds to the cut). Positions relative to the end camera
    # (local_dir(-26, 45)): (template, metres ahead, metres left, yaw)
    _c4e = Vector(local_dir(-26, 45, 0)); _f4e = -_c4e.normalized(); _l4e = Vector((-_f4e.y, _f4e.x, 0))
    end4 = []
    for ti, d_, l_, yaw in ((1, 4.8, 5.4, 'statue'), (0, 5.4, 3.6, 'face:0'), (3, 5.6, 4.6, 'statue'),
                            (5, 6.2, 2.6, None)):
        q = _c4e + _f4e * d_ + _l4e * l_
        end4.append((ti, math.degrees(math.atan2(q.x, q.y)) - FACE_AZ, q.length, yaw))
    groups.append(end4)
    for gi, grp in enumerate(groups):
        # (the r5 near group draws from its own generator, so the scene's main random sequence -- and
        #  with it the town layout that keeps the shot-3 sightline open -- is unchanged)
        rg = rnd if gi < 3 else random.Random(77)
        pos = [local_dir(az_, rr_, 0) for _, az_, rr_, _ in grp]
        for m_, ((ti, az_, rr_, yaw), (x, y, _)) in enumerate(zip(grp, pos)):
            if yaw == 'statue':
                rz = face_statue(x, y) + 0.25          # turned a little toward the lens: the arm reads in profile
            elif yaw is None:
                rz = face_statue(x, y) + rg.uniform(-0.6, 0.6)
            else:
                ox, oy, _ = pos[int(yaw.split(':')[1])]
                rz = math.atan2(ox - x, -(oy - y)) + math.pi + rg.uniform(-0.15, 0.15)
            t, sc = fgb[ti]
            W.instance(t, (x, y, ZS), (0, 0, rz), sc * rg.uniform(0.96, 1.04), people)
    # two pilgrims walking across the foreground of shot 4 toward the statue
    for k in range(2):
        p = W.make_person('PilW%d' % k, 1.70 + 0.06 * k, skin=rnd.choice(skins), garment='chiton',
                          cloth=['#D9CDB3', '#B9A98A'][k], cloth2=['#9A5E4C', None][k], hair=rnd.choice(hairs),
                          hair_style='greek_short', headgear=[None, 'petasos'][k], headgear_color='#8C7350',
                          sandals=True, mats_cache=mc, collection=people, seed=150 + k)
        a_, b_ = (local_dir(-44, 31 - 2 * k, ZS), local_dir(-14, 27 - 2 * k, ZS))      # r5: in front of the nearer camera
        W.walk(p, [a_, b_], speed=1.05 + 0.1 * k, knee=True, turn=True, start_frame=1 - 40 * k)
        for fc in W.fcurves_of(p):
            if fc.data_path == 'location' and fc.array_index == 2:
                for kp in fc.keyframe_points:
                    kp.co.y = ZS
    # walkers crossing the temenos (knees flex, they turn at the path corners)
    for k in range(6):
        p = W.make_person('Walker%d' % k, rnd.uniform(1.66, 1.78), skin=rnd.choice(skins),
                          garment=['chiton', 'chiton', 'exomis', 'chiton', 'chiton', 'exomis'][k],
                          cloth=cloths[k], cloth2=cloths[(k + 3) % 8] if k in (0, 3) else None,
                          headgear=[None, 'petasos', 'pilos', None, 'kausia', None][k], headgear_color='#8C7350',
                          hair_style=['greek_short', 'greek_short', 'cropped', 'greek_short', 'greek_short', 'cropped'][k],
                          beard=k == 3, sandals=True, mats_cache=mc, collection=people, seed=80 + k)
        a0 = math.radians(FACE_AZ - 75 + k * 11)
        r0 = 34 + k * 1.5
        p0 = (math.sin(a0) * r0, math.cos(a0) * r0, ZS)
        pm = (math.sin(a0 + 0.5) * (r0 - 10), math.cos(a0 + 0.5) * (r0 - 10), ZS)
        p1 = (math.sin(a0 + 1.0) * (r0 - 13), math.cos(a0 + 1.0) * (r0 - 13), ZS)
        W.walk(p, [p0, pm, p1], speed=rnd.uniform(1.0, 1.25), knee=True, turn=True, start_frame=1 - k * 20)
        for fc in W.fcurves_of(p):
            if fc.data_path == 'location' and fc.array_index == 2:
                for kp in fc.keyframe_points:
                    kp.co.y = ZS
    # dockworkers and sailors on the Mandraki quay (exomis, pilos) among a few citizens
    quay = [figs[3], figs[8], figs[3], figs[8], figs[1], figs[2]]
    for k in range(70):
        x = rnd.uniform(300.5, 307.5); y = rnd.uniform(200, 600)        # r5: on the quay (it ends at x 308)
        t_, rz_ = rnd.choice(quay), rnd.uniform(0, 6.3)
        if 418 < y < 446:                                                # r5: clear of the shot-1 camera path
            continue
        W.instance(t_, (x, y, 1.9), (0, 0, rz_), 1.0, people)
    # r5: two sailors at the stern of the nearest moored galley, silhouettes in the shot-1 opening
    W.instance(figs[3], (307.3, 441.5, 1.9), (0, 0, math.radians(95)), 1.0, people)     # faces the moored ship
    W.instance(figs[8], (306.2, 445.0, 1.9), (0, 0, math.radians(143)), 1.0, people)    # looks out to the mouth
    for k in range(30):
        x = rnd.uniform(-60, 60); y = rnd.uniform(-60, 60)
        if abs(x) < 12 and abs(y) < 12:
            continue
        W.instance(rnd.choice(figs), (x, y, ZS), (0, 0, face_statue(x, y) + rnd.uniform(-1.0, 1.0)), 1.0, people)

    _t('yellow-legged ')
    # ---------------- yellow-legged gulls ----------------
    W.flock('gull', 7, (0, 0, ZTOP + 26), mode='circle', radius=34, frames=264, total_frames=360, seed=1,
            collection=people, name='GullStatue')
    W.flock('gull', 6, (470, 520, 14), mode='circle', radius=45, frames=264, total_frames=360, seed=2,
            collection=people, name='GullHarbour')
    # dawn gulls cross the shot-1 frame ~27 m from the camera mid-shot (right to left), against the dawn sky
    W.flock('gull', 6, (322, 452, 8.5), heading=138, mode='loose', frames=192, speed=6.0, seed=3,
            collection=people, name='GullDawn')      # r5: re-placed ~25 m from the quay camera

    _t('Helios sanctua')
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
    ax_, ay_, _ = local_dir(28, 40, 0)       # off the line along which the statue later fell
    W.box('Altar', (8, 4, 1.6), (ax_, ay_, ZS + 0.8), marble, sanct, rot=(0, 0, ROT))
    W.box('AltarTop', (8.6, 4.6, 0.3), (ax_, ay_, ZS + 1.75), marble, sanct, rot=(0, 0, ROT))
    # propylon (gateway) on the east side, with steps down into the town
    W.box('Propylon', (6, 16, 8), (73, 30, ZS + 4), limestone, sanct)
    W.box('PropylonRoof', (8, 18, 1.2), (73, 30, ZS + 8.6), roof, sanct)

    _t('the town: Hipp')
    # ---------------- the town: Hippodamian grid (NNE-SSW) ----------------
    town = W.coll('Town')
    # wall finishes: coursed limestone, ochre wash, whitewash, unpainted rubble stone, pale plaster
    ochre = W.mat('OchreWash', '#C9A574', rough=0.85, var=0.14, var_scale=0.25, var_color='#B88F5C', dirt=0.25)
    stone_h = W.mat('HouseStone', '#B9A888', rough=0.85, var=0.15, var_scale=0.6, var_color='#A39272', dirt=0.25,
                    courses=dict(h=0.45, w=0.02, depth=0.18, vjoint=0.9, block_var=0.10))
    lime_c = W.mat('LimestoneCoursed', '#D6C6A2', rough=0.75, var=0.08, var_scale=0.3, var_color='#C8B48E', dirt=0.2,
                   courses=dict(h=0.55, w=0.015, depth=0.12, vjoint=1.2, block_var=0.06))
    plaster = W.mat('PlasterPink', '#DCC2A8', rough=0.85, var=0.08, var_scale=0.3, dirt=0.2)
    opening = W.mat('Opening', '#1E1812', rough=0.9)
    roof2 = W.mat('RoofTiles2', '#9A4E34', rough=0.7, var=0.25, var_scale=0.3, var_color='#B36646',
                  courses=dict(h=0.40, w=0.06, depth=0.25))
    walls = [lime_c, ochre, whitewash, stone_h, lime_c, plaster, stone_h, ochre]
    templates = []
    for i in range(24):
        kind = ['court', 'court', 'court', 'hip', 'flat', 'court'][i % 6]
        lx = rnd.uniform(11, 19); ly = rnd.uniform(11, 17)
        h = rnd.choice([4.0, 4.6, 5.2, 6.5, 7.4, 8.6])           # one- and two-storey houses
        t = make_house('HouseT%d' % i, [walls[i % len(walls)], roof if i % 3 else roof2, court, opening],
                       kind, lx, ly, h, i)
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
    court_trees = []
    # r4: keep the shot-3 sightline open (a boat in Mandraki at ~(464, 564, 2.4) looking at the statue's
    # knees, z ~ ZTOP + 8): houses whose roofs would rise into it within 14 m of the line are left out
    cam3 = np.array((464.0, 564.0)); L3 = np.linalg.norm(cam3); u3 = cam3 / L3
    def blocks_shot3(x, y, z):
        t = x * u3[0] + y * u3[1]                       # distance from the statue along the line
        if t < 60 or t > L3:
            return False
        lat = abs(-x * u3[1] + y * u3[0])
        sight = (ZTOP + 8.0) + (2.4 - (ZTOP + 8.0)) * t / L3
        return lat < 14 and z + 9.0 > sight
    for (x, y), z, d in zip(cand, zz, dd):
        if z < 1.4 or d < 14:
            continue
        if blocks_shot3(x, y, z):
            continue
        t = rnd.choice(templates)
        rz = ga + rnd.choice([0, math.pi]); sc = rnd.uniform(0.9, 1.1)
        W.instance(t, (float(x), float(y), float(z)), (0, 0, rz), sc, town)
        if 'court' in t and rnd.random() < 0.22:
            court_trees.append((t, (float(x), float(y), float(z)), rz, sc))
        nh += 1
    print('houses', nh)

    _t('walls, moles, ')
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
        for (ox, oy, axn) in ((0, -s / 2 + 0.4, 'X'), (0, s / 2 - 0.4, 'X'), (-s / 2 + 0.4, 0, 'Y'), (s / 2 - 0.4, 0, 'Y')):
            W.merlons('MoleMerlons', s + 1.0, axn, h + 0.8, (x + ox, y + oy, 0), ashlar, h=1.3, w=1.0, gap=0.9,
                      depth=0.7, stepped=False, collection=fort)
        W.box('MoleTowerString', (s + 0.6, s + 0.6, 0.5), (x, y, h * 0.62), ashlar, fort)       # string course
        for k in range(2):                                                                     # arrow slits
            for (ox, oy, sx_, sy_) in ((0, -s / 2 - 0.05, 0.5, 0.2), (0, s / 2 + 0.05, 0.5, 0.2),
                                       (-s / 2 - 0.05, 0, 0.2, 0.5), (s / 2 + 0.05, 0, 0.2, 0.5)):
                W.box('MoleTowerSlit', (sx_, sy_, 1.6), (x + ox + (k - 0.5) * 3 * (sx_ > 0.3), y + oy + (k - 0.5) * 3 * (sy_ > 0.3),
                      h * (0.40 + 0.38 * k)), opening, fort)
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

    _t('acropolis on M')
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

    _t('vegetation')
    # ---------------- vegetation ----------------
    veg = W.coll('Vegetation')
    fig_leaf = W.mat_leaf('FigLeaf', '#4E6236', 0.2, var_color='#62743F')
    cyp = [W.make_tree('Cypress%d' % i, height=rnd.uniform(12, 17), crown_r=1.6, kind='cypress', seed=i,
                       mats=(bark, cyp_leaf), card_density=0.5) for i in range(3)]
    oli = [W.make_tree('Olive%d' % i, height=rnd.uniform(5, 7), crown_r=3.4, kind='olive', seed=10 + i,
                       mats=(bark, olive_leaf), card_density=0.6, crown='lobed') for i in range(3)]   # r5: lobed crowns
    # r5 (nature): the temenos grove seen close in the coda: lobed olive crowns with leaf cards and one
    # crown leaf (#4F5E34) shared with the hero pines, so no tree in the coda glows yellow-olive
    grove_leaf = W.mat_leaf('GroveLeaf', '#4F5E34', 0.10, var_color='#5E6B40')
    oli_grove = [W.make_tree('OliveGrove%d' % i, height=6.0 + i * 0.6, crown_r=3.6, kind='olive', seed=60 + i,
                             mats=(bark, grove_leaf), card_density=0.9, crown='lobed') for i in range(3)]
    # Pinus brutia (Rhodes' ship-timber forest): far templates without leaf cards, two hero pines with cards
    pin = [W.make_tree('Pine%d' % i, height=rnd.uniform(11, 16), crown_r=4.5, kind='pine', seed=20 + i,
                       mats=(bark, pine_leaf), far_lod=True, lod_scale=1.3, crown_flat=0.5) for i in range(4)]   # r4: solid far LOD; r5: flatter
    # hero pines (seen close in shots 6-7): wider crown, more needle tufts and cards (r3: they read thin)
    pin_hero = [W.make_tree('PineHero%d' % i, height=rnd.uniform(14, 17), crown_r=6.0, kind='pine', seed=26 + i,
                            mats=(bark, grove_leaf), clumps=26, card_density=1.8, max_cards=12000,
                            crown_flat=0.6, tuft_scale=1.7) for i in range(2)]      # r4: toolkit tuft_scale
    figt = [W.make_tree('Fig%d' % i, height=rnd.uniform(4.5, 6), crown_r=3.2, kind='broadleaf', seed=40 + i,
                        mats=(bark, fig_leaf), crown='lobed', leaf_shape='lobed', card_density=0.7)
            for i in range(2)]                                    # r5: lobed crowns with fig-leaf cards
    shr = [W.make_tree('Shrub%d' % i, height=1.4, crown_r=1.2, kind='multistem', seed=30 + i, mats=(bark, shrub_leaf),
                       cards=False) for i in range(2)]
    for o in cyp + oli + oli_grove + pin + pin_hero + figt + shr:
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

    def clustered(n_par, n_kid, sigma, x0, x1, y0, y1, seed):
        g = np.random.default_rng(seed)
        px_ = g.uniform(x0, x1, n_par); py_ = g.uniform(y0, y1, n_par)
        k = g.integers(n_kid // 2, n_kid * 3 // 2, n_par)
        xs_ = np.concatenate([px_[i] + g.normal(0, sigma, k[i]) for i in range(n_par)])
        ys_ = np.concatenate([py_[i] + g.normal(0, sigma, k[i]) for i in range(n_par)])
        return xs_, ys_
    nr = np.random.default_rng(3)
    outside = lambda x, y: not in_poly(x, y, CITY_POLY)
    # hinterland, r6 (nature major: the hill band behind the statue in shot 2 read as an even lattice of
    # round grey-green balls -- an olive nursery): (a) a low-frequency gap field leaves ~40 % of the hills
    # open (rock and phrygana), (b) pine clumps of uneven size and spread (sigma 8-35 m, 1-40 trees),
    # crowns x0.6-1.6, pines only on the hills (the grey-green lobed olives were the 'balls'), (c) dense
    # maquis patches between the clumps, (d) olives only lower down, in a few groves.
    gr_ = np.random.default_rng(31)
    waves = [(gr_.uniform(0, 6.283), gr_.uniform(260, 760), gr_.uniform(0, 6.283)) for _ in range(5)]
    def gap_field(X, Y):
        X = np.asarray(X, float); Y = np.asarray(Y, float)
        return sum(np.sin((X * math.cos(a) + Y * math.sin(a)) * 2 * math.pi / wl + ph) for a, wl, ph in waves)
    def clumps(n_par, mean_kids, x0, x1, y0, y1, seed, s_lo, s_hi):
        g = np.random.default_rng(seed)
        px_ = g.uniform(x0, x1, n_par); py_ = g.uniform(y0, y1, n_par)
        k = np.minimum(40, g.geometric(1.0 / mean_kids, n_par))
        sg = g.uniform(s_lo, s_hi, n_par)
        xs_ = np.concatenate([px_[i] + g.normal(0, sg[i], k[i]) for i in range(n_par)])
        ys_ = np.concatenate([py_[i] + g.normal(0, sg[i], k[i]) for i in range(n_par)])
        return xs_, ys_
    _gq = np.quantile(gap_field(nr.uniform(-5500, 700, 4000), nr.uniform(-7000, 1500, 4000)), 0.40)
    if hasattr(W, 'scatter_clustered'):
        # toolkit pass 6: Poisson-disc groves of uneven size separated by open gaps, smaller trees at the
        # grove edges, a few singles; the low-frequency gap field thins whole hillsides
        def _hill_ok(x, y):
            if not outside(x, y):
                return False
            X_ = np.array([x]); Y_ = np.array([y])
            return float(height_fn(X_, Y_)[0]) > 12 and float(land_dist(X_, Y_)[0]) >= 20
        npine = len(W.scatter_clustered(
            pin * 5 + cyp, 7000, lambda r_: (r_.uniform(-5500, 700), r_.uniform(-7000, 1500)), height_fn, seed=11,
            min_dist=6.0, cluster_r=(15.0, 70.0), singles=0.10, scale=(0.6, 1.6), collection=veg,
            inside_fn=_hill_ok, mask_fn=lambda x, y: 1.0 if gap_field([x], [y])[0] > _gq else 0.06))
    else:
        xs, ys = clumps(1500, 11, -5500, 700, -7000, 1500, 11, 8, 35)
        zz_ = height_fn(xs, ys)
        hill = (zz_ > 12) & (gap_field(xs, ys) > _gq)
        npine = fast_scatter(pin * 5 + cyp, xs[hill], ys[hill], 3, (0.6, 1.6), veg, outside)
    xo, yo = clumps(260, 24, -4500, 650, -6000, 1500, 14, 18, 45)         # olive groves lower down
    lo_ = (height_fn(xo, yo) <= 30) & (gap_field(xo, yo) > _gq - 0.5)
    nlow = fast_scatter(oli + cyp, xo[lo_], yo[lo_], 13, (0.7, 1.3), veg, outside)
    # maquis: dense patches of phrygana / lentisk between the pine clumps and in the gaps
    xs3, ys3 = clumps(420, 22, -5000, 650, -6500, 1500, 12, 10, 40)
    fast_scatter(shr, xs3, ys3, 5, (0.8, 2.2), veg, outside)
    xs2 = nr.uniform(-4500, 600, 1200); ys2 = nr.uniform(-6000, 1500, 1200)
    fast_scatter(shr, xs2, ys2, 4, (0.7, 1.6), veg, outside)
    print('trees: pines/hill', npine, 'low', nlow, 'maquis', len(xs3) + 1200)
    # trees in the open plots of the town (gardens, small shrines)
    px = []; py = []
    for (cx_, cy_) in plots:
        for k in range(6):
            px.append(cx_ + nr.uniform(-22, 22)); py.append(cy_ + nr.uniform(-45, 45))
    fast_scatter(cyp + oli + oli + figt, px, py, 7, (0.8, 1.1), veg)
    # courtyard gardens: a fig, olive or cypress in about a fifth of the courtyard houses
    for (t, loc, rz, sc) in court_trees:
        cxl, cyl = t['court']
        c_, s_ = math.cos(rz), math.sin(rz)
        x = loc[0] + (cxl * c_ - cyl * s_) * sc; y = loc[1] + (cxl * s_ + cyl * c_) * sc
        W.instance(rnd.choice(figt + oli + cyp), (x, y, loc[2] - 0.5), (0, 0, rnd.uniform(0, 6.3)),
                   rnd.uniform(0.55, 0.75), veg)

    # Monte Smith: pine woods round the sanctuaries (clustered), kept off the temple terraces
    acro_boxes = [((MONTE[0] - 45, MONTE[1] - 120), (MONTE[0] + 45, MONTE[1])),
                  ((MONTE[0] + 15, MONTE[1] + 285), (MONTE[0] + 105, MONTE[1] + 375)),
                  ((MONTE[0] + 340, MONTE[1] - 200), (MONTE[0] + 420, MONTE[1] + 40)),
                  ((MONTE[0] + 300, MONTE[1] + 120), (MONTE[0] + 360, MONTE[1] + 180))]

    def monte(r_):
        a = r_.uniform(0, 6.283); rr = math.sqrt(r_.random()) * 650
        return MONTE[0] + math.cos(a) * rr * 0.8, MONTE[1] + math.sin(a) * rr
    # r5 (nature): +-40 % size jitter and tighter clusters, so the acropolis wood is not an even lattice
    W.scatter(pin * 4 + cyp, 1500, monte, height_fn, seed=5, scale=(0.6, 1.6), collection=veg,   # r6: no olive balls
              mode='cluster', cluster_n=120, cluster_sigma=15.0, exclude_bboxes=acro_boxes, exclude_margin=6.0)
    # sacred grove in the temenos: cypresses along the stoas, olives near the altar, two big pines
    for k in range(9):
        W.instance(cyp[k % 3], (-56, -50 + k * 12.5, ZS), (0, 0, k), rnd.uniform(0.85, 1.05), veg)
        W.instance(cyp[(k + 1) % 3], (-50 + k * 12.5, -56, ZS), (0, 0, k), rnd.uniform(0.85, 1.05), veg)
    for k in range(6):
        a = math.radians(FACE_AZ + 50 + k * 16)
        W.instance(oli_grove[k % 3], (math.sin(a) * 52, math.cos(a) * 52, ZS), (0, 0, k), rnd.uniform(0.9, 1.1), veg)
    for k, off in enumerate((-125, -145)):
        x, y, _ = local_dir(off, 50, 0)
        W.instance(pin_hero[k], (x, y, ZS), (0, 0, k * 2.0), 1.0, veg)
    # ground cover: herbs and grass in the grove beds and along the temenos walls
    grove_beds = lambda r_: (lambda a, rr: (math.sin(a) * rr, math.cos(a) * rr))(
        math.radians(FACE_AZ + r_.uniform(40, 145)), r_.uniform(44, 62))
    W.scatter_herbs(260, grove_beds, lambda X, Y: np.full_like(np.asarray(X, float), ZS + 0.05), seed=21,
                    collection=veg, cluster_sigma=3.0)
    wall_strip = lambda r_: (r_.uniform(-60, 70), 71) if r_.random() < 0.5 else (71, r_.uniform(-60, 70))
    W.scatter_herbs(160, wall_strip, lambda X, Y: np.full_like(np.asarray(X, float), ZS + 0.05), seed=22,
                    collection=veg, cluster_sigma=2.5, kinds=('dry', 'tuft', 'herb'))

    _t('end')
    return make_shots()


SUBJECTS = {'predawn': ['Trihemiolia1'], 'sunrise': ['Colossus'], 'harbour': ['Colossus'], 'scale': ['Colossus'],
            'crown': ['HeliosHeadProxy'], 'reveal': ['Colossus'], 'coda': ['RuinThighs']}


def make_shots():
    """Shot lengths vary with content (8/7/8/11/8/10/8 s = 60 s); every shot has a motivated camera move
    (r4: truck, crane + zoom drift, boat drift past a mast, arc, orbit, pull-back, crane down). Every
    shot renders local frames 1..dur*24, so all animation is keyed against the shot's own length."""
    head = to_world((0, 0, 1.70))
    mid = to_world((0, 0, 0.95))
    ruin_c = Vector(local_dir(2, 29, ZS + 1.5))      # centre of the fallen body (thighs to head)
    # sunrise: statue on the right third of the long-lens frame: aim left of it (camera-left of the axis)
    c2 = Vector((345, 372, 42.0)); f2 = (Vector((0, 0, 0)) - c2); f2.z = 0; f2.normalize()
    left2 = Vector((-f2.y, f2.x, 0))
    # deck-level 200-228 mm from a boat drifting in Mandraki: the statue above a band of rooftops on the left
    # third; the 14 m drift (c3b -> c3) uncovers it from behind a moored galley's mast and rigging
    c3 = Vector((470, 560, 2.4)); f3 = (Vector((0, 0, 0)) - c3); f3.z = 0; f3.normalize()
    right3 = Vector((f3.y, -f3.x, 0))
    t3 = right3 * 21 + Vector((0, 0, 70))
    c3b = c3 + Vector((-12, 8, 0.4)); f3b = (Vector((0, 0, 0)) - c3b); f3b.z = 0; f3b.normalize()
    t3b = Vector((f3b.y, -f3b.x, 0)) * 21 + Vector((0, 0, 70.5))
    # scale shot: low and back (53-56 m), a 20 deg arc; statue right of centre, pilgrims in the foreground
    # r5 (cinema): 20 mm, 12 m nearer and 0.5 m lower (r4: 15 mm at 53-56 m left the statue ~40 % of the frame)
    # r7 (cinema): a 12 deg arc (r6: 20 deg carried the pilgrims out of frame by mid-shot)
    # and a 0.1 m lift (r6: 1.6 m, which dropped the near figures out of the bottom of the frame)
    c4a = local_dir(-38, 43, ZS + 0.6); c4b = local_dir(-26, 45, ZS + 0.7)

    def aim4(c, z):
        f = Vector((-c[0], -c[1], 0)).normalized()
        return Vector((0, 0, z)) + Vector((-f.y, f.x, 0)) * 9.0
    shots = [
        # 1: pre-dawn on the west quay of Mandraki (r5: no longer a ship on open water): a 7 m truck along
        #    the quay among galleys moored stern-to, their aphlasta curling against the dawn glow over
        #    Caria; beyond, the harbour mouth towers and the trihemiolia rowing out; gulls cross
        W.Shot('predawn', 0, 8, [(0, (304.2, 423.0, 2.8), (476, 672, 26), 28),
                                 (8, (305.6, 437.0, 3.2), (500, 660, 26.5), 28)],
               setup=light(-1.2, strength=0.0, sky=0.55, exposure=0.35, quay_fill=True,
                           fog=dict(dist=6000, color='#5F6A7C', strength=1.0, maxf=0.6, start=400))),
        # 2: sunrise across Mandraki: a slow crane up (+10 m) with a zoom drift 135 -> 180 mm onto the
        #    statue (right third) as the first ray catches it; the town below stays in shadow
        W.Shot('sunrise', 8, 7, [(0, tuple(c2), tuple(Vector((0, 0, 60)) + left2 * 22), 135),
                                 (7, tuple(c2 + Vector((-5, -5, 10.0))), tuple(Vector((0, 0, 64)) + left2 * 16), 180)],
               setup=light(1.0, strength=7.0, kelvin=3000, sky=0.17, exposure=0.6, occluder=True,
                           elev_end=1.29, frames=7 * 24,
                           fog=dict(dist=6000, color='#6E6E88', strength=0.35, maxf=0.6, start=300, sky_mix=0.3))),
        # 3: deck level in Mandraki, 200 -> 228 mm: a 14 m boat drift and a slow zoom drift; the statue emerges from behind a moored
        #    galley's mast, yard and rigging, which slide away to the right
        W.Shot('harbour', 15, 8, [(0, tuple(c3b), tuple(t3b), 200),
                                  (8, tuple(c3), tuple(t3), 228)],
               setup=light(3.5, strength=5.5, kelvin=3300, sky=0.2, exposure=0.4, fog=FOG_DAY)),
        # 4: scale (r5): 43-45 m from the axis (r4: 53-56), 15 mm tilted up only 8 deg plus a rising front
        #    (shift_y 0.14), so the verticals barely converge; a 12 deg arc (r7) at a low (0.6-0.7 m) eye;
        #    a pilgrim group 4-5 m from the lens at the start slides out right as a second group, led by a
        #    man pointing at the statue, slides in from the left (r7)
        W.Shot('scale', 23, 11, [(0, c4a, tuple(aim4(c4a, c4a[2] + 8.2)), 15),
                                 (11, c4b, tuple(aim4(c4b, c4b[2] + 8.2)), 15)],
               setup=light(4.5, strength=5.5, kelvin=3400, sky=0.2, exposure=0.0, fog=FOG_DAY,
                           shift=('scale', 0.14))),
        # 5: 85 mm three-quarter orbit (statue's right side, slightly below), 30 deg with a push-in
        #    from 60 to 45 m and a small rise:
        #    face profile, the anastole and the rays, hand clear above the eyes
        W.Shot('crown', 34, 8, [(0, local_dir(-56, 60, head.z - 3.6), tuple(head + Vector((0, 0, 0.1))), 85),
                                (8, local_dir(-26, 45, head.z - 1.4), tuple(head + Vector((0, 0, 0.5))), 85)],
               setup=light(5.0, strength=5.5, kelvin=3500, sky=0.2, exposure=0.2, fog=FOG_DAY)),
        # 6: pull-back & rise: statue, town and the acropolis on Monte Smith
        W.Shot('reveal', 42, 10, [(0, local_dir(8, 95, ZS + 28), tuple(mid), 35),
                                  (10, local_dir(6, 185, ZS + 58), (-170, -100, 46), 35)],
               setup=light(6.0, strength=5.5, kelvin=3600, sky=0.2, exposure=0.2, fog=FOG_DAY)),
        # 7: coda -- after the earthquake of c. 226 BCE: broken at the knees, lying where it fell. Dusk;
        #    a crane down from ZS+17 to ZS+3.2 (r5: 6 m lower than r4) onto the fallen body (rim-lit), ending
        #    low so the fallen head rises against the town; the pedestal and stumps at the right edge
        W.Shot('coda', 52, 8, [(0, local_dir(-56, 60, ZS + 17), tuple(ruin_c + Vector((0, 0, 1.0))), 32),
                               (8, local_dir(-49, 49, ZS + 3.2), tuple(ruin_c + Vector((0, 0, 2.4))), 30)],
               setup=light(2.5, az=295, strength=4.0, kelvin=2600, sky=0.07, exposure=0.6, show_ruin=True,
                           fog=dict(dist=5000, color='#8C7A78', strength=1.0, maxf=0.6, start=300))),
    ]
    return shots
