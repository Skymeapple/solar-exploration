"""05 - The Mausoleum at Halicarnassus (Bodrum), c. 345 BCE, Jeppesen reconstruction.

Built from research/05_mausoleum.md. Origin = centre of the Mausoleum at precinct-pavement level,
+Y north, +X east. Long axis E-W (38.4 x 32.5 m footprint), ~45 m total:
  podium 20 m (crepis, 3 statue ledges: life-size hunt / heroic battle / colossal dynasts,
  Centauromachy low, Amazonomachy on Egyptian-blue ground at the podium crown),
  pteron of 36 Ionic columns (9 x 11, 10.7 m) around a solid cella with ~3 m portrait statues
  between the columns and the chariot frieze at the top of the cella wall,
  24-step pyramid (~7 m) with seated lions on its lower terrace, marble quadriga on a plinth.
Precinct (peribolos) 242 x 105 m, propylon + stair on the east.
City: theatre-shaped slope above a south-facing crescent harbour (Vitruvius 2.8.11), palace on
the Zephyrion promontory (SE), Salmakis spring on the western horn, Kos on the SW horizon.
Moment: early September, ~17:30 local solar time: sun 22 deg high at azimuth 260 (WSW), ~4500 K.
The final shot is an epilogue at sunset (time compression), set in its shot setup().
"""
import math, random
import numpy as np
import bpy, bmesh
import wonders as W
from wonders import Vector, Matrix

SUN_ELEV, SUN_AZ = 22.0, 260.0
RENDER = dict(exposure=0.0)
WATER_Z = -25.0

# ---- monument dimensions (m) ----
FW, FD = 38.4, 32.5          # foundation footprint (E-W, N-S)
AX_X, AX_Y = 30.0, 24.0      # column axes rectangle (11 x 9 columns, 3.0 m axial)
COL_H = 10.7
Z_STYLO = 20.0               # top of podium / stylobate
Z_ARCH = Z_STYLO + COL_H     # 30.7
Z_ROOF = 32.05               # top of entablature
PYR_STEPS, PYR_RISE = 24, 0.29
Z_PYR_TOP = Z_ROOF + PYR_STEPS * PYR_RISE   # ~39.0

# precinct
PRE_CX, PRE_CY, PRE_LX, PRE_LY = 21.0, 2.5, 242.0, 105.0
PRE_X0, PRE_X1 = PRE_CX - PRE_LX / 2, PRE_CX + PRE_LX / 2
PRE_Y0, PRE_Y1 = PRE_CY - PRE_LY / 2, PRE_CY + PRE_LY / 2
PROP_Y = -28.0               # propylon position on the east wall
AVE_Y = -60.0                # praecinctio avenue (E-W) just south of the precinct

# harbour geometry (crescent bay opening south)
HCX, HCY, HA, HB = -200.0, -650.0, 470.0, 400.0
EAST_BAY = (690.0, -820.0, 210.0, 250.0)        # "secret" military harbour east of Zephyrion

PALACE = (360.0, -760.0)
SALMAKIS = (-720.0, -700.0)


# ----------------------------------------------------------------------------
# terrain
# ----------------------------------------------------------------------------

def _inland(X, Y):
    """Signed inland distance (m): <0 water."""
    e = np.sqrt(((X - HCX) / HA) ** 2 + ((Y - HCY) / HB) ** 2)
    d1 = (e - 1.0) * 470.0
    hw = 270.0 + 0.55 * np.maximum(0.0, HCY - Y)
    d2 = np.abs(X - HCX) - hw + 6.0 * np.maximum(0.0, Y - HCY)
    d3 = Y + 1500.0 + 110.0 * W.fbm(X, Y, 0.002, 3, seed=21)
    ex, ey, ea, eb = EAST_BAY
    e4 = np.sqrt(((X - ex) / ea) ** 2 + ((Y - ey) / eb) ** 2)
    d4 = (e4 - 1.0) * 220.0 + 4.0 * np.maximum(0, Y - ey) * 0
    d4 = np.where(Y < ey + 120, d4, np.maximum(d4, 1.0 * (Y - ey - 120)))
    return np.minimum(np.minimum(d1, d2), np.minimum(d3, d4))


def _base_z(X, Y):
    D = _inland(X, Y)
    land = WATER_Z + 1.2 + 0.075 * D
    sea = WATER_Z + 1.2 + 0.25 * D
    z = np.where(D > 0, land, np.maximum(sea, WATER_Z - 30))
    # theatre-shaped hills rising behind the city (north) and ridges flanking the bay
    hills = W.smoothstep(-150, 1300, Y) * 230 * (0.75 + 0.25 * W.fbm(X, Y, 0.0015, 3, seed=3))
    flank = W.smoothstep(700, 1600, np.abs(X - HCX)) * 55 * (0.6 + 0.4 * W.fbm(X, Y, 0.002, 3, seed=4))
    z = z + (hills + flank) * W.smoothstep(0, 250, D)
    return z, D


def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    z, D = _base_z(X, Y)
    z = z + 4.0 * W.fbm(X, Y, 0.012, 4, seed=7) * W.smoothstep(20, 150, D) + 0.6 * W.fbm(X, Y, 0.06, 3, seed=8)
    # far hills of the Bodrum peninsula / mainland (east, west, north)
    far = np.sqrt(X ** 2 + Y ** 2)
    z = z + W.smoothstep(2500, 7000, far) * (D > 0) * 160 * (0.5 + 0.5 * W.fbm(X, Y, 0.0006, 3, seed=9))
    # Kos: long mountainous island ~15-25 km to the S-SW
    kos = 760 * np.exp(-(((X + 8000) / 13000.0) ** 2 + ((Y + 19500) / 2600.0) ** 2)) * (0.75 + 0.25 * W.fbm(X, Y, 0.0008, 4, seed=10))
    z = np.maximum(z, WATER_Z - 40 + kos)
    # avenue (praecinctio) along the slope south of the precinct: follows the smoothed contour
    zav, _ = _base_z(X, np.full_like(Y, AVE_Y))
    w_av = np.exp(-((Y - AVE_Y) / 9.0) ** 4) * W.smoothstep(-700, -400, X) * (1 - W.smoothstep(450, 700, X))
    z = z * (1 - w_av) + (zav - 0.3) * w_av
    # precinct terrace (flat, z just under the pavement)
    dx = np.maximum(np.abs(X - PRE_CX) - PRE_LX / 2 - 1.0, 0)
    dy = np.maximum(np.abs(Y - PRE_CY) - PRE_LY / 2 - 1.0, 0)
    dd = np.sqrt(dx ** 2 + dy ** 2)
    wt = 1 - W.smoothstep(0, 14, dd)
    z = z * (1 - wt) + (-0.3) * wt
    # forecourt at the foot of the east stair
    fx = np.maximum(np.abs(X - (PRE_X1 + 22)) - 14, 0); fy = np.maximum(np.abs(Y - (PROP_Y - 10)) - 22, 0)
    wf = 1 - W.smoothstep(0, 12, np.sqrt(fx ** 2 + fy ** 2))
    z = z * (1 - wf) + (-4.6) * wf
    return z


def hz(x, y):
    return float(height_fn(np.array([x]), np.array([y]))[0])


def inland(x, y):
    return float(_inland(np.array([x]), np.array([y]))[0])


# ----------------------------------------------------------------------------
# small mesh helpers
# ----------------------------------------------------------------------------

def add_box(bm, c, s, rot=(0, 0, 0)):
    m = Matrix.Translation(c) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ \
        Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((s[0], s[1], s[2], 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_ball(bm, c, r, sc=(1, 1, 1), sub=1):
    m = Matrix.Translation(c) @ Matrix.Diagonal((r * sc[0], r * sc[1], r * sc[2], 1))
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=m)


def add_cyl(bm, c, r, depth, axis='Z', segs=16):
    rot = Matrix.Identity(4)
    if axis == 'X':
        rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
    elif axis == 'Y':
        rot = Matrix.Rotation(math.pi / 2, 4, 'X')
    bmesh.ops.create_cone(bm, segments=segs, radius1=r, radius2=r, depth=depth, cap_ends=True,
                          matrix=Matrix.Translation(c) @ rot)


def ring_boxes(bm, cx, cy, lx, ly, w, z0, z1):
    """Rectangular frame of width w centred on the rectangle lx x ly."""
    h = z1 - z0; zc = (z0 + z1) / 2
    add_box(bm, (cx, cy - ly / 2, zc), (lx + w, w, h))
    add_box(bm, (cx, cy + ly / 2, zc), (lx + w, w, h))
    add_box(bm, (cx - lx / 2, cy, zc), (w, ly - w, h))
    add_box(bm, (cx + lx / 2, cy, zc), (w, ly - w, h))


def tier(name, lx, ly, z0, z1, mat, inset=0.06):
    """Podium course with a very slight taper."""
    h = z1 - z0
    bat = math.degrees(math.atan2(h, inset)) if inset > 0 else 90
    return W.battered_box(name, lx, ly, h, bat, (0, 0, z0), mat)


def moulding(name, lx, ly, z0, h, mat, proj=0.12):
    return W.box(name, (lx + 2 * proj, ly + 2 * proj, h), (0, 0, z0 + h / 2), mat)


def hip_roof(bm, cx, cy, sx, sy, z, h, ov=0.35):
    sx += 2 * ov; sy += 2 * ov
    r = abs(sx - sy) / 2
    if sx >= sy:
        v = [(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0),
             (-sx / 2 + sy / 2, 0, h), (sx / 2 - sy / 2, 0, h)]
        f = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)]
    else:
        v = [(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0),
             (0, -sy / 2 + sx / 2, h), (0, sy / 2 - sx / 2, h)]
        f = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)]
    vs = [bm.verts.new((cx + a, cy + b, z + c)) for a, b, c in v]
    for ff in f:
        bm.faces.new([vs[i] for i in ff])


# ----------------------------------------------------------------------------
# relief friezes (figures in low relief on a flat ground, facing -Y, along X)
# ----------------------------------------------------------------------------

RG_MARBLE, RG_GROUND, RG_RED, RG_HAIR, RG_BRONZE, RG_SKIN = 0, 1, 2, 3, 4, 5


def _ell(X, Z, cx, cz, ax, az, d, p=0.5):
    q = 1.0 - ((X - cx) / ax) ** 2 - ((Z - cz) / az) ** 2
    return d * np.clip(q, 0, None) ** p


def _rell(X, Z, cx, cz, ax, az, ang, d, p=0.5):
    c, s_ = math.cos(ang), math.sin(ang)
    x = (X - cx) * c + (Z - cz) * s_
    z = -(X - cx) * s_ + (Z - cz) * c
    return d * np.clip(1.0 - (x / ax) ** 2 - (z / az) ** 2, 0, None) ** p


def _cap(X, Z, p0, p1, r, d, p=0.5):
    vx, vz = p1[0] - p0[0], p1[1] - p0[1]
    L2 = vx * vx + vz * vz + 1e-12
    t = np.clip(((X - p0[0]) * vx + (Z - p0[1]) * vz) / L2, 0, 1)
    dx = X - (p0[0] + t * vx); dz = Z - (p0[1] + t * vz)
    return d * np.clip(1.0 - (dx * dx + dz * dz) / (r * r), 0, None) ** p


def _folds(phase, amp):
    """Rounded ridges separated by sharp V grooves (carved drapery)."""
    return amp * (np.abs(np.sin(np.pi * phase)) ** 0.5 - 0.62)


def _blur1(a, sig, axis):
    r = int(3 * sig) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    pad = [(0, 0)] * a.ndim; pad[axis] = (r, r)
    ap = np.pad(a, pad, mode='edge')
    out = np.zeros_like(a)
    n = a.shape[axis]
    for i, kv in enumerate(k):
        out += kv * np.take(ap, np.arange(i, i + n), axis=axis)
    return out


class _Fig:
    """Accumulates one figure's height field (max-combine) with region codes. Units: figure metres
    for a 1.7 m figure (scaled by s); x positive = the figure's facing direction (d).
    off lifts the whole figure (front figures of an overlapping group stand prouder);
    thick scales capsule radii; dreg is the default paint region (skin for people, marble for horses)."""
    def __init__(self, X, Z, x0, z0, s, d, off=0.0):
        self.X = (X - x0) / s * d; self.Z = (Z - z0) / s
        self.H = np.zeros(X.shape); self.R = np.full(X.shape, -1, np.int8)
        self.s, self.d, self.off = s, d, off
        self.thick = 1.3; self.dreg = RG_SKIN

    def put(self, h, reg=None):
        h = np.where(h > 0, h + self.off, 0.0)
        m = h > self.H
        self.H[m] = h[m]; self.R[m] = self.dreg if reg is None else reg
        return m

    def cap(self, p0, p1, r, dep, reg=None):
        return self.put(_cap(self.X, self.Z, p0, p1, r * self.thick, dep), reg)

    def ell(self, cx, cz, ax, az, dep, reg=None, ang=0.0):
        if ang:
            return self.put(_rell(self.X, self.Z, cx, cz, ax, az, ang, dep), reg)
        return self.put(_ell(self.X, self.Z, cx, cz, ax, az, dep), reg)

    def mask(self, h):
        return h > 0


def _f_head(F, hx, hz, helmet=False, cap=False, hair=True, tilt=0.0, dep=0.17):
    """Profile head facing +x (tilt rotates the face up/down), neck below it."""
    c, s_ = math.cos(tilt), math.sin(tilt)
    P = lambda dx, dz: (hx + dx * c - dz * s_, hz + dx * s_ + dz * c)
    F.cap(P(-0.03, -0.2), P(-0.01, -0.05), 0.06, dep * 0.9)                             # neck
    hd = F.ell(hx, hz, 0.1, 0.122, dep, ang=tilt)
    X, Z = F.X, F.Z
    for (dx, dz, ax, az, dd) in ((0.098, 0.0, 0.028, 0.032, 0.01), (0.075, -0.078, 0.034, 0.028, 0.0),
                                 (0.103, 0.045, 0.02, 0.012, 0.012)):              # nose, chin, brow
        F.put(_ell(X, Z, *P(dx, dz), ax, az, dep - 0.008 + dd))
    F.H -= _ell(X, Z, *P(0.058, 0.022), 0.018, 0.01, 0.014)                           # eye socket
    if helmet:   # Attic helmet: bowl, brow ridge, cheek-piece, high crest
        F.ell(*P(-0.01, 0.045), 0.112, 0.105, dep + 0.006, RG_MARBLE, ang=tilt)
        F.cap(P(0.1, 0.06), P(0.0, 0.07), 0.025, dep + 0.012, RG_MARBLE)
        F.cap(P(0.04, 0.0), P(0.06, -0.08), 0.03, dep + 0.006, RG_MARBLE)
        F.cap(P(0.06, 0.17), P(-0.12, 0.2), 0.04, dep + 0.004, RG_RED)
        F.cap(P(-0.12, 0.2), P(-0.3, 0.02), 0.035, dep - 0.01, RG_RED)
    elif cap:    # Amazon's soft Phrygian cap with lappets
        F.ell(*P(-0.01, 0.05), 0.11, 0.105, dep + 0.006, RG_RED, ang=tilt)
        F.cap(P(0.0, 0.13), P(0.09, 0.19), 0.045, dep, RG_RED)
        F.cap(P(-0.08, -0.02), P(-0.1, -0.17), 0.04, dep - 0.01, RG_RED)
    elif hair:
        hm = hd & ((Z - hz) * c - (X - hx) * s_ > 0.035) | (hd & ((X - hx) * c + (Z - hz) * s_ < -0.03))
        F.R[hm] = RG_HAIR
        F.H += np.where(hm, 0.008 * np.sin(X * 260 + Z * 90) * np.sin(Z * 230), 0)


def _ang(p0, p1):
    return math.atan2(p1[1] - p0[1], p1[0] - p0[0])


# poses (facing +x, figure units: a standing man is 1.7 tall, pelvis ~0.9)
POSES = {
    'lunge':   dict(pel=(0, 0.86), chest=(0.16, 1.33), head=(0.26, 1.6), shF=(0.22, 1.4), elF=(0.44, 1.3), haF=(0.62, 1.4),
                    shB=(0.08, 1.42), elB=(-0.14, 1.63), haB=(0.04, 1.88), knF=(0.4, 0.53), anF=(0.58, 0.07),
                    knB=(-0.3, 0.48), anB=(-0.62, 0.06)),
    'stride':  dict(pel=(0, 0.9), chest=(0.08, 1.38), head=(0.14, 1.64), shF=(0.14, 1.44), elF=(0.4, 1.38), haF=(0.62, 1.3),
                    shB=(0.02, 1.45), elB=(-0.2, 1.62), haB=(-0.08, 1.86), knF=(0.3, 0.52), anF=(0.42, 0.06),
                    knB=(-0.18, 0.5), anB=(-0.4, 0.06)),
    'recoil':  dict(pel=(0, 0.84), chest=(-0.12, 1.3), head=(-0.2, 1.55), shF=(-0.04, 1.37), elF=(0.18, 1.32), haF=(0.33, 1.45),
                    shB=(-0.16, 1.36), elB=(-0.38, 1.24), haB=(-0.45, 1.45), knF=(0.3, 0.5), anF=(0.47, 0.06),
                    knB=(-0.22, 0.46), anB=(-0.44, 0.05)),
    'falling': dict(pel=(0, 0.56), chest=(-0.26, 0.96), head=(-0.4, 1.17), shF=(-0.2, 1.04), elF=(0.02, 1.2), haF=(0.2, 1.34),
                    shB=(-0.3, 1.0), elB=(-0.5, 0.76), haB=(-0.56, 0.5), knF=(0.34, 0.62), anF=(0.52, 0.06),
                    knB=(0.24, 0.12), anB=(-0.2, 0.08)),
    'kneel':   dict(pel=(0, 0.5), chest=(0.06, 0.98), head=(0.12, 1.24), shF=(0.1, 1.05), elF=(0.24, 1.26), haF=(0.32, 1.48),
                    shB=(0.0, 1.06), elB=(-0.18, 0.86), haB=(0.02, 0.7), knF=(0.32, 0.52), anF=(0.36, 0.06),
                    knB=(-0.08, 0.08), anB=(-0.48, 0.1)),
    'fallen':  dict(pel=(-0.5, 0.2), chest=(0.0, 0.26), head=(0.28, 0.32), shF=(0.04, 0.32), elF=(0.2, 0.56), haF=(0.16, 0.8),
                    shB=(-0.04, 0.24), elB=(0.0, 0.08), haB=(0.3, 0.07), knF=(-0.9, 0.42), anF=(-1.2, 0.08),
                    knB=(-0.95, 0.16), anB=(-1.35, 0.08)),
}


def _body(F, P, kind, rnd, weapon=True, shield=True):
    """Full-bodied relief figure: broad trunk, thick limbs (far limbs carved lower), head, dress and
    arms by kind: 'greek' (nude, helmet, fluttering chlamys, round shield, sword/spear) or 'amazon'
    (short girt chiton with cut folds, Phrygian cap or loose hair, crescent pelta, axe)."""
    X, Z = F.X, F.Z
    t0 = F.thick; F.thick = 1.0; F.dreg = RG_SKIN
    hipF = (P['pel'][0] + 0.03, P['pel'][1] - 0.02); hipB = (P['pel'][0] - 0.03, P['pel'][1] - 0.02)
    # far limbs (lower relief)
    F.cap(hipB, P['knB'], 0.12, 0.12); F.cap(P['knB'], P['anB'], 0.085, 0.11)
    F.ell(P['anB'][0] + 0.07, P['anB'][1] - 0.02, 0.11, 0.045, 0.1)
    F.cap(P['shB'], P['elB'], 0.085, 0.115); F.cap(P['elB'], P['haB'], 0.07, 0.115)
    F.ell(P['haB'][0], P['haB'][1], 0.06, 0.06, 0.12)
    # trunk: broad chest, waist, buttocks; twisted toward the viewer (wide)
    a = _ang(P['pel'], P['chest'])
    mid = ((P['pel'][0] + P['chest'][0]) / 2, (P['pel'][1] + P['chest'][1]) / 2)
    F.cap(P['pel'], P['chest'], 0.165, 0.165)
    F.ell(P['chest'][0], P['chest'][1] - 0.02, 0.2, 0.16, 0.172, ang=a - math.pi / 2)
    F.ell(P['pel'][0], P['pel'][1], 0.17, 0.14, 0.162, ang=a - math.pi / 2)
    # near limbs (highest)
    F.cap(hipF, P['knF'], 0.13, 0.175); F.cap(P['knF'], P['anF'], 0.09, 0.165)
    F.ell(P['knF'][0], P['knF'][1], 0.08, 0.08, 0.182)                                         # knee cap
    F.ell(P['anF'][0] + 0.07, P['anF'][1] - 0.02, 0.115, 0.045, 0.15)
    # head
    _f_head(F, P['head'][0], P['head'][1], helmet=(kind == 'greek'),
            cap=(kind == 'amazon' and rnd.random() < 0.5), tilt=0.15 * (P['head'][0] - P['chest'][0]) / 0.1 * 0.3)
    if kind == 'greek':   # anatomy: pectorals, linea alba, iliac crest
        c_ = P['chest']
        F.H += _ell(X, Z, c_[0] + 0.05, c_[1] - 0.04, 0.09, 0.06, 0.012)
        F.H -= _cap(X, Z, P['pel'], c_, 0.012, 0.008)
        F.H -= _ell(X, Z, P['pel'][0] + 0.04, P['pel'][1] + 0.06, 0.13, 0.012, 0.008)
        # chlamys pinned at the shoulder, fluttering back in two folded tongues
        sh = P['shB']
        pts = [(sh[0] - 0.02, sh[1] + 0.02), (sh[0] - 0.3, sh[1] - 0.02), (sh[0] - 0.52, sh[1] - 0.18),
               (sh[0] - 0.68, sh[1] - 0.12)]
        mk = np.zeros(X.shape, bool)
        for i in range(3):
            mk |= F.cap(pts[i], pts[i + 1], 0.1 - 0.02 * i, 0.135 - 0.02 * i, RG_RED)
        mk |= F.cap(pts[1], (sh[0] - 0.42, sh[1] - 0.36), 0.06, 0.11, RG_RED)
        F.H += np.where(mk, _folds((X * 0.6 - Z) / 0.05, 0.014), 0)
    else:                 # Amazon: short chiton girt at the waist, folds cut in; hair streaming back
        sk_c = (P['pel'][0] * 0.6 + (P['knF'][0] + P['knB'][0]) * 0.2, P['pel'][1] - 0.12)
        sk = F.ell(sk_c[0], sk_c[1], 0.27, 0.2, 0.19, RG_MARBLE, ang=a - math.pi / 2)
        tor = F.cap(P['pel'], P['chest'], 0.175, 0.18, RG_MARBLE)
        F.ell(P['chest'][0] + 0.06, P['chest'][1] - 0.05, 0.07, 0.065, 0.19, RG_MARBLE)        # breast under cloth
        cs, sn = math.cos(a), math.sin(a)
        ph = ((X - sk_c[0]) * sn - (Z - sk_c[1]) * cs) / 0.045
        F.H += np.where(sk | tor, _folds(ph + 0.15 * np.sin(Z * 20), 0.016), 0)
        F.H -= _cap(X, Z, (P['pel'][0] - 0.12 * sn - 0.0, P['pel'][1] + 0.12), (P['pel'][0] + 0.18, P['pel'][1] + 0.13),
                    0.014, 0.01)                                                              # girdle line
        hd = P['head']
        F.cap((hd[0] - 0.06, hd[1] - 0.02), (hd[0] - 0.24, hd[1] - 0.16), 0.055, 0.15, RG_HAIR)
    # near arm (over the body), hand
    F.cap(P['shF'], P['elF'], 0.09, 0.18); F.cap(P['elF'], P['haF'], 0.072, 0.18)
    F.ell(P['haF'][0], P['haF'][1], 0.06, 0.06, 0.185)
    # shield on the near arm
    hx, hz = P['haF']
    if shield and kind == 'greek':        # hoplon, seen three-quarter: big dish with rim and boss
        ang = _ang(P['elF'], P['haF']) + math.pi / 2
        m = F.ell(hx - 0.02, hz - 0.02, 0.17, 0.42, 0.205, RG_MARBLE, ang=ang * 0.3)
        rim = m & (_rell(X, Z, hx - 0.02, hz - 0.02, 0.13, 0.36, ang * 0.3, 1.0) <= 0)
        F.R[rim] = RG_RED
        F.H += np.where(m & ~rim, 0.008, 0)
    elif shield:                          # pelta: crescent
        m = F.ell(hx + 0.03, hz, 0.15, 0.27, 0.2, RG_MARBLE)
        cut = (_ell(X, Z, hx + 0.12, hz + 0.0, 0.1, 0.12, 1.0) > 0) & m
        F.H[cut] = np.minimum(F.H[cut], 0.1)
        F.R[cut] = F.R[cut]
    if weapon:
        bx, bz = P['haB']
        if kind == 'greek':
            if rnd.random() < 0.5:   # sword raised
                F.cap((bx, bz), (bx - 0.32, bz + 0.12), 0.024, 0.13, RG_BRONZE)
            else:                    # spear thrust
                F.cap((bx - 0.35, bz + 0.12), (bx + 0.95, bz - 0.5), 0.018, 0.13, RG_BRONZE)
        else:                        # sagaris
            F.cap((bx, bz), (bx + 0.12, bz + 0.3), 0.02, 0.12, RG_BRONZE)
            F.ell(bx + 0.14, bz + 0.31, 0.07, 0.035, 0.12, RG_BRONZE, ang=0.7)
    F.thick = t0


def _pose(name, rnd, **over):
    P = {k: (v[0] + rnd.uniform(-0.03, 0.03), v[1] + rnd.uniform(-0.03, 0.03)) for k, v in POSES[name].items()}
    P.update(over)
    return P


def _f_fighter(F, kind, rnd):
    """Compatibility wrapper (centaur frieze Lapiths): a lunging Greek."""
    _body(F, _pose('lunge', rnd), 'greek', rnd)


def _f_fallen(F, rnd, kind='greek'):
    _body(F, _pose('fallen', rnd), kind, rnd, weapon=False, shield=False)
    if kind == 'greek':   # dropped shield beside him
        F.ell(-0.25, 0.36, 0.3, 0.12, 0.13, RG_MARBLE, ang=0.2)


def _f_horse(F, rnd, rear=0.0, rider=None, centaur=False, gallop=0.0):
    """Horse in profile (1.7-unit figure scale: withers ~1.35). rear lifts the forequarters."""
    X, Z = F.X, F.Z
    F.dreg = RG_MARBLE; t0 = F.thick; F.thick = 1.45
    lift = rear * 0.3
    b0 = (-0.55, 0.92); b1 = (0.45, 0.95 + lift)
    F.put(_cap(X, Z, b0, b1, 0.3, 0.14), RG_MARBLE)                                     # barrel
    F.ell(-0.55, 0.98, 0.25, 0.25, 0.135)                                                # rump
    F.ell(0.42, 1.0 + lift, 0.22, 0.26, 0.135)                                           # chest
    if not centaur:
        nk0 = (0.5, 1.15 + lift); nk1 = (0.78, 1.55 + lift)
        F.cap(nk0, nk1, 0.14, 0.13)
        F.cap((0.74, 1.62 + lift), (1.02, 1.32 + lift), 0.085, 0.125)                    # head
        F.cap((0.48, 1.28 + lift), (0.72, 1.64 + lift), 0.05, 0.14, RG_HAIR)             # mane
        F.cap((0.8, 1.55 + lift), (0.98, 1.36 + lift), 0.02, 0.14, RG_BRONZE)            # bridle
    else:          # human torso from the withers
        F.dreg = RG_SKIN
        F.ell(0.52, 1.45, 0.15, 0.25, 0.14, ang=-0.2)
        F.ell(0.56, 1.62, 0.17, 0.12, 0.135)
        _f_head(F, 0.64, 1.88, hair=True)
        F.cap((0.6, 1.7), (0.4, 1.9), 0.05, 0.12); F.cap((0.4, 1.9), (0.22, 1.98), 0.045, 0.12)
        F.ell(0.17, 1.98, 0.1, 0.09, 0.13, RG_MARBLE)                                     # rock overhead
        F.cap((0.62, 1.68), (0.9, 1.5), 0.045, 0.12)
        F.dreg = RG_MARBLE
    # legs
    if rear > 0.3:
        F.cap((0.42, 0.9 + lift), (0.72, 0.78 + lift), 0.06, 0.11); F.cap((0.72, 0.78 + lift), (0.78, 0.5 + lift), 0.045, 0.1)
        F.cap((0.36, 0.88 + lift), (0.58, 0.62 + lift), 0.06, 0.1); F.cap((0.58, 0.62 + lift), (0.5, 0.38 + lift), 0.045, 0.09)
    else:
        g = gallop
        F.cap((0.42, 0.85), (0.46 + 0.25 * g, 0.48), 0.06, 0.11); F.cap((0.46 + 0.25 * g, 0.48), (0.42 + 0.45 * g, 0.05), 0.045, 0.1)
        F.cap((0.32, 0.85), (0.3 - 0.1 * g, 0.48), 0.06, 0.1); F.cap((0.3 - 0.1 * g, 0.48), (0.34 - 0.2 * g, 0.05), 0.045, 0.09)
    F.cap((-0.55, 0.85), (-0.7 - 0.1 * rear, 0.5), 0.09, 0.11); F.cap((-0.7 - 0.1 * rear, 0.5), (-0.6 - 0.2 * rear, 0.05), 0.045, 0.1)
    F.cap((-0.45, 0.85), (-0.42 + 0.1 * rear, 0.48), 0.08, 0.1); F.cap((-0.42 + 0.1 * rear, 0.48), (-0.5 + 0.1 * rear, 0.05), 0.045, 0.09)
    F.cap((-0.78, 1.05), (-0.98, 0.7), 0.05, 0.11, RG_HAIR)                                 # tail
    if rider:
        rl = lift * 0.6
        F.dreg = RG_SKIN
        F.cap((-0.05, 1.15 + rl), (0.25, 0.72 + rl), 0.07, 0.15)                             # thigh / leg
        F.cap((0.25, 0.72 + rl), (0.18, 0.4 + rl), 0.05, 0.145)
        sk = F.ell(-0.02, 1.25 + rl, 0.2, 0.15, 0.18, RG_MARBLE)
        F.ell(0.0, 1.45 + rl, 0.16, 0.24, 0.175, RG_MARBLE, ang=-0.15)
        F.H += np.where(sk, _folds((X + 0.02) / 0.04, 0.014), 0)
        _f_head(F, 0.1, 1.78 + rl, cap=True)
        F.cap((0.02, 1.6 + rl), (-0.2, 1.72 + rl), 0.045, 0.17); F.cap((-0.2, 1.72 + rl), (-0.08, 1.86 + rl), 0.04, 0.17)
        F.cap((-0.3, 1.95 + rl), (0.75, 1.45 + rl), 0.016, 0.17, RG_BRONZE)                # spear thrust down
        F.cap((-0.08, 1.4 + rl), (-0.35, 1.2 + rl), 0.06, 0.12, RG_HAIR)                   # hair streaming
    F.thick = t0; F.dreg = RG_SKIN


def _f_chariot(F, rnd):
    X, Z = F.X, F.Z
    for off in (0.0, 0.42):     # two-horse team, overlapping
        G = _Fig.__new__(_Fig)
        G.X = F.X - off; G.Z = F.Z; G.H = F.H; G.R = F.R; G.s = F.s; G.d = F.d
        G.off = F.off; G.thick = F.thick; G.dreg = RG_MARBLE
        _f_horse(G, rnd, gallop=1.0)
    wc = (-1.25, 0.34)
    w = _ell(X, Z, wc[0], wc[1], 0.34, 0.34, 0.12)
    F.dreg = RG_MARBLE
    F.put(np.where(_ell(X, Z, wc[0], wc[1], 0.27, 0.27, 1.0) > 0, w * 0.4, w), RG_MARBLE)  # wheel rim
    F.cap((wc[0] - 0.3, wc[1]), (wc[0] + 0.3, wc[1]), 0.02, 0.1); F.cap((wc[0], wc[1] - 0.3), (wc[0], wc[1] + 0.3), 0.02, 0.1)
    F.cap((-1.5, 0.66), (-0.95, 0.66), 0.06, 0.12)                                         # car floor
    F.cap((-0.95, 0.66), (-0.62, 0.95), 0.03, 0.12, RG_BRONZE)                             # pole
    F.ell(-1.3, 0.85, 0.12, 0.2, 0.13, RG_RED)                                             # car front (painted)
    # charioteer leaning forward, long chiton
    sk = F.ell(-1.3, 1.15, 0.13, 0.45, 0.15)
    F.H += np.where(sk, _folds((X + 1.3) / 0.035, 0.012), 0)
    F.ell(-1.22, 1.55, 0.13, 0.17, 0.15, ang=-0.3)
    F.dreg = RG_SKIN
    _f_head(F, -1.1, 1.8, dep=0.15)
    F.cap((-1.18, 1.58), (-0.85, 1.4), 0.04, 0.15); F.cap((-0.85, 1.4), (0.3, 1.45), 0.012, 0.15, RG_BRONZE)   # reins


def frieze_panel(name, L, H, kind, seed, mats, cell=0.012, fig_h=0.72, depth=1.0):
    """Carved frieze panel L x H (m): ground plane at y=0, figures proud toward -Y, u along +X.
    kind: 'amazon' | 'centaur' | 'chariot'. Figures share one scale and overlap in groups."""
    rnd = random.Random(seed)
    NU = int(L / cell) + 1; NV = int(H / cell) + 1
    U = np.linspace(-L / 2, L / 2, NU); Zs = np.linspace(0, H, NV)
    UU, ZZ = np.meshgrid(U, Zs, indexing='ij')
    Ht = np.zeros(UU.shape); RG = np.full(UU.shape, -1, np.int8)
    s = fig_h / 1.7
    z0 = 0.03 if kind == 'amazon' else 0.05
    # composition: list of (x, d, type, extra)
    comp = []
    order = []
    u = -L / 2 + (0.05 if kind == 'amazon' else 0.55)
    gi = rnd.randrange(4)
    while u < L / 2 - (0.9 if kind == 'amazon' else 0.6):
        if kind == 'amazon':
            # Amazonomachy groups after the BM slabs: strong diagonals, overlapping shields and limbs.
            # entries: (x, facing, type, extra, layer)
            if not order:
                order[:] = rnd.sample(['duel', 'grab', 'rider', 'kneel', 'fallenA', 'duel2'], 6)
            g = order.pop()
            gap = rnd.uniform(0.04, 0.16)
            if g == 'duel':      # Greek lunges, Amazon recoils behind her pelta; shields clash
                comp += [(u + 0.3, 1, 'body', ('lunge', 'greek', None), 0.0),
                         (u + 0.95, -1, 'body', ('recoil', 'amazon', None), 0.025)]; u += 1.3 + gap
            elif g == 'duel2':   # Amazon attacks, Greek falls back
                comp += [(u + 0.3, 1, 'body', ('lunge', 'amazon', None), 0.025),
                         (u + 0.95, -1, 'body', ('recoil', 'greek', None), 0.0)]; u += 1.3 + gap
            elif g == 'grab':    # Greek seizes a falling Amazon by the hair, sword raised
                xg = u + 0.3; xa = xg + 0.62
                hw = xa - 0.4 * s                                    # her head (pose 'falling'), world u
                tx = (hw - xg) / s
                comp += [(xa, 1, 'body', ('falling', 'amazon', None), 0.0),
                         (xg, 1, 'body', ('stride', 'greek', dict(elF=(0.42, 1.3), haF=(tx - 0.06, 1.22))), 0.03)]
                u += 1.45 + gap
            elif g == 'rider':   # mounted Amazon rears over a fallen Greek
                comp += [(u + 0.55, -1, 'fallen', 'greek', 0.03),
                         (u + 0.6, 1, 'horse_rider', rnd.uniform(0.6, 1.0), 0.0)]; u += 1.25 + gap
            elif g == 'kneel':   # kneeling Amazon shields herself from an overhead blow
                comp += [(u + 0.3, 1, 'body', ('lunge', 'greek', None), 0.0),
                         (u + 0.92, -1, 'body', ('kneel', 'amazon', None), 0.03)]; u += 1.25 + gap
            else:                # Greek strides over a fallen Amazon
                comp += [(u + 0.55, 1, 'fallen', 'amazon', 0.0),
                         (u + 0.85, -1, 'body', ('stride', 'greek', None), 0.03)]; u += 1.3 + gap
        elif kind == 'centaur':
            g = gi % 3
            if g == 0:
                comp += [(u + 0.2, 1, 'centaur', rnd.uniform(0.5, 0.9), 0), (u + 0.85, -1, 'lapith', 0, 0.02)]; u += 1.45
            elif g == 1:
                comp += [(u, 1, 'lapith', 0, 0.02), (u + 0.7, -1, 'centaur', rnd.uniform(0.3, 0.8), 0)]; u += 1.5
            else:
                comp += [(u + 0.2, -1, 'fallen', 'greek', 0), (u + 0.6, 1, 'centaur', 0.9, 0.02)]; u += 1.25
        else:
            comp += [(u + 0.7, 1, 'chariot', 0, 0)]; u += 1.75
        gi += 1
    if kind == 'amazon' and comp:   # stretch the groups to fill the panel (no blank at the joins)
        f = (L - 0.1) / max(u - (-L / 2 + 0.05), 1e-3)
        comp = [(-L / 2 + 0.05 + (c[0] - (-L / 2 + 0.05)) * f,) + c[1:] for c in comp]
    for (x, d, t, ex, lay) in comp:
        if kind != 'amazon':
            x = min(x, L / 2 - 0.55)
        rows = np.where(np.abs(U - x) < (1.0 if t in ('chariot', 'horse_rider', 'fallen') else 0.8))[0]
        if len(rows) == 0:
            continue
        F = _Fig(UU[rows], ZZ[rows], x, z0, s, d, off=lay)
        r2 = random.Random(hash((seed, round(x, 3))) & 0xffffff)
        if t == 'body':
            pname, fk, over = ex
            _body(F, _pose(pname, r2, **(over or {})), fk, r2)
        elif t == 'lapith':
            _f_fighter(F, 'greek', r2)
        elif t == 'fallen':
            _f_fallen(F, r2, ex)
        elif t == 'horse_rider':
            _f_horse(F, r2, rear=ex, rider=True)
        elif t == 'centaur':
            _f_horse(F, r2, rear=ex, centaur=True)
        else:
            _f_chariot(F, r2)
        h = F.H * s * 1.8 * depth
        sub = Ht[rows]; rs = RG[rows]
        m = h > sub
        sub[m] = h[m]; rs[m] = F.R[m]
        Ht[rows] = sub; RG[rows] = rs
    figm = (RG >= 0) & (Ht > 0.003)
    sg = 0.8   # anti-alias the carved silhouettes (one cell)
    Ht = _blur1(_blur1(Ht, sg, 0), sg, 1)
    # fillet into the ground, fade at the top/bottom edges
    Hb = _blur1(_blur1(Ht, 0.022 / cell, 0), 0.022 / cell, 1)
    Ht = np.maximum(Ht, Hb * 0.85)
    Ht *= np.clip(np.minimum(ZZ, H - ZZ) / 0.02, 0, 1)
    RG[~figm] = RG_GROUND
    # chisel texture on the ground (tiny) so the blue does not read as a flat card
    # per-vertex paint (rgb + weight): smooth boundaries instead of stair-stepped face materials
    pal = np.array([[0, 0, 0, 0], list(W.hexc('#1F4682')[:3]) + [1.0], list(W.hexc('#9E3328')[:3]) + [0.95],
                    list(W.hexc('#7A3A22')[:3]) + [0.85], list(W.hexc('#9A7540')[:3]) + [0.9],
                    list(W.hexc('#D49E78')[:3]) + [0.55]], np.float32)
    col = pal[RG.astype(np.int64)]
    col[..., :3] *= (1.0 + 0.12 * np.sin(UU * 7.1 + ZZ * 3.3)[..., None] * np.sin(UU * 2.3)[..., None])
    col[..., :3] *= col[..., 3:4]
    col = _blur1(_blur1(col, sg, 0), sg, 1)
    col[..., :3] /= np.maximum(col[..., 3:4], 1e-3)               # un-premultiply: no dark/pale fringe
    col[..., 3] = np.clip(col[..., 3] / 0.5, 0, 1)                 # paint reaches right up to the carved edge
    P = np.stack([UU, -Ht, ZZ], -1)
    iu = np.arange(NU - 1); jv = np.arange(NV - 1)
    I, J = np.meshgrid(iu, jv, indexing='ij')
    a = I * NV + J; b = (I + 1) * NV + J
    faces = np.stack([a, a + 1, b + 1, b], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(NU * NV)
    me.vertices.foreach_set('co', P.reshape(-1).astype(np.float32))
    me.loops.add(len(faces) * 4)
    me.loops.foreach_set('vertex_index', faces.ravel().astype(np.int32))
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * 4).astype(np.int32))
    me.update(calc_edges=True)
    ca = me.color_attributes.new('paint', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', col.reshape(-1).astype(np.float32))
    me.materials.append(mats)
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me); W.link(ob)
    return ob


def frieze_on_rect(name, lx, ly, z0, H, kind, seed, mats, ground, panel=5.4, cell=0.012, variants=3, depth=1.0, fig_h=0.72):
    """Carved frieze on the four faces of a rectangle: a few panel variants instanced around."""
    W.box(name + '_core', (lx - 0.04, ly - 0.04, H), (0, 0, z0 + H / 2), ground)
    tpl = [frieze_panel('%s_P%d' % (name, k), panel, H, kind, seed + 7 * k, mats, cell=cell, depth=depth, fig_h=fig_h)
           for k in range(variants)]
    for t in tpl:
        W.hide_template(t)
    k = 0
    vr = random.Random(seed + 11); seq = []
    while len(seq) < 200:
        deck = list(range(len(tpl))); vr.shuffle(deck)
        if seq and len(deck) > 1 and deck[0] == seq[-1]:
            deck.append(deck.pop(0))
        seq += deck
    for (L, rz, nrm) in [(lx, 0.0, (0, -1)), (lx, math.pi, (0, 1)), (ly, math.pi / 2, (1, 0)), (ly, -math.pi / 2, (-1, 0))]:
        n = max(1, round(L / panel))
        sc = L / (n * panel)
        half_depth = (ly if nrm[0] == 0 else lx) / 2
        for i in range(n):
            u = -L / 2 + (i + 0.5) * L / n
            # u runs along the panel's +X, which after rotation rz is (cos rz, sin rz)
            x = math.cos(rz) * u + nrm[0] * half_depth
            y = math.sin(rz) * u + nrm[1] * half_depth
            # break the repeat: r6: a shuffled deck of the variants (never the same panel twice in a row; r5's
            # (7k + k//3) % n gave neighbours 2,2), mirrored at random
            v = seq[k]; mir = -1.0 if vr.random() < 0.5 else 1.0
            W.instance(tpl[v], (x, y, z0), (0, 0, rz), (sc * mir, 1.0, 1.0))
            k += 1


# ----------------------------------------------------------------------------
# sculpture in the round
# ----------------------------------------------------------------------------

def horse_statue(name, mat, pose=0, scale=1.0, subdiv=2, head_up=0.0, step=0.0):
    """Life-size horse (1.0 = ~1.55 m withers, ~2.4 m nose-to-tail), front +X.
    head_up raises/lowers poll and muzzle; step advances the near foreleg a little (standing at rest).
    r5: the neck runs forward at ~45 deg and the head is carried at ~45 deg (not hanging plumb); shoulder /
    upper-arm and hindquarter masses join the legs to the barrel; forearm and second thigh are thicker."""
    # spine: tail root, rump, barrel, chest, neck base, neck mid, poll, cheek, nose, muzzle
    # r6: level barrel (belly and chest underside at z ~0.93), a thinner neck angled forward (mid joint at
    # x 0.88, z 1.74) and a longer head (poll -> muzzle 0.65 m, cheek r 0.15)
    J = [(-0.86, 0, 1.36), (-0.62, 0, 1.30), (-0.15, 0, 1.30), (0.36, 0, 1.29), (0.62, 0, 1.5),
         (0.88, 0, 1.74), (1.0, 0, 1.98), (1.12, 0, 1.88), (1.3, 0, 1.68), (1.46, 0, 1.52)]
    R = [0.12, 0.33, 0.37, 0.35, 0.26, 0.16, 0.11, 0.15, 0.1, 0.085]
    for i, f in ((5, 0.5), (6, 1.0), (7, 1.0), (8, 1.0), (9, 1.0)):
        J[i] = (J[i][0] - 0.25 * head_up * f, 0, J[i][2] + head_up * f)
    B = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9)]
    def chain(pts, rr, parent):
        idx = parent
        for p, r in zip(pts, rr):
            J.append(p); R.append(r); B.append((idx, len(J) - 1)); idx = len(J) - 1
    hooves, knobs = [], []
    for side in (-1, 1):
        y = side * 0.17
        lift = (pose == 1 and side == 1) or (pose == 2)
        if lift:   # raised foreleg (pawing): forearm forward, carpus flexed, cannon folds back under it
            pts = [(0.44, y, 1.0), (0.56, y, 0.86), (0.66, y, 0.72), (0.61, y, 0.56), (0.56, y, 0.44), (0.59, y, 0.37)]
            chain(pts, [0.14, 0.09, 0.07, 0.045, 0.06, 0.04], 3)
            hooves.append(((0.62, y, 0.33), -2.2))
        else:      # forearm (thick root tapering to the knee), carpal knee bulge, slim cannon, fetlock, pastern
            st = step if side == 1 else 0.0
            pts = [(0.43, y, 1.0), (0.44 + st * 0.3, y, 0.78), (0.45 + st * 0.6, y, 0.53), (0.455 + st * 0.8, y, 0.34),
                   (0.46 + st, y, 0.16), (0.5 + st, y, 0.085)]
            chain(pts, [0.14, 0.1, 0.07, 0.042, 0.06, 0.04], 3)       # r6: carpal 0.07 / cannon 0.045 / fetlock 0.06
            hooves.append(((0.53 + st, y, 0.045), 0.0))
            knobs.append(((pts[2][0] + 0.01, y, pts[2][2]), (0.07, 0.075, 0.075)))    # carpus (flat-fronted knee)
            knobs.append(((pts[4][0] + 0.01, y, pts[4][2]), (0.065, 0.06, 0.06)))     # fetlock joint
        back = 0.08 if pose == 2 else 0.0
        # hind: thigh, stifle (forward), gaskin, hock (backward angle), cannon raked forward, fetlock, pastern
        pts = [(-0.6, y, 1.1), (-0.5, y, 0.86), (-0.68 - back, y, 0.68), (-0.86 - back, y, 0.5), (-0.82 - back, y, 0.3),
               (-0.79 - back, y, 0.16), (-0.75 - back, y, 0.085)]
        chain(pts, [0.2, 0.17, 0.11, 0.07, 0.042, 0.06, 0.04], 1)
        knobs.append(((pts[5][0] - 0.01, y, pts[5][2]), (0.065, 0.06, 0.06)))         # hind fetlock
        hock = len(J) - 4
        chain([(-0.93 - back, y, 0.55)], [0.04], hock)                                   # point of hock
        hooves.append(((-0.72 - back, y, 0.045), 0.0))
    # r6 tail: from the dock (-0.95, 1.38) arching out and falling to the hocks, r 0.08 -> 0.03
    chain([(-0.94, 0, 1.34), (-1.03, 0, 1.18), (-1.08, 0, 0.95), (-1.09, 0, 0.72)], [0.09, 0.085, 0.07, 0.035], 0)
    for side in (-1, 1):
        chain([(0.99 - 0.25 * head_up, side * 0.06, 2.05 + head_up),
               (0.95 - 0.25 * head_up, side * 0.08, 2.17 + head_up)], [0.04, 0.012], 6)                 # ears (r6: cones)
    chain([(0.66, 0, 1.74), (0.9, 0, 1.94)], [0.1, 0.07], 4)                             # mane crest
    J2 = [tuple(c * scale for c in p) for p in J]
    R2 = [r * scale for r in R]
    body = W.skeleton_statue(name + '_b', J2, B, R2, mat, subdiv=subdiv)
    # hooves: truncated cones (wall sloping to a flat sole), tilted with the pastern when the leg is raised
    bm = bmesh.new()
    for (c, tilt) in hooves:
        m = Matrix.Translation(tuple(v * scale for v in c)) @ Matrix.Rotation(tilt * 0.5, 4, 'Y')
        bmesh.ops.create_cone(bm, segments=12, radius1=0.085 * scale, radius2=0.07 * scale, depth=0.09 * scale,
                              cap_ends=True, matrix=m)
    # masses the skin chain can't give: a round jowl (cheek/jaw) under the poll, the withers bump where the
    # neck meets the back, a shoulder / upper-arm mass over each forearm root (tilted -25 deg about Y, so the
    # leg grows out of the chest instead of plugging into the barrel) and a hindquarter mass over each thigh
    hu = head_up
    for (c, r) in knobs:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(tuple(v * scale for v in c)) @
                                   Matrix.Diagonal((r[0] * scale, r[1] * scale, r[2] * scale, 1)))
    for (c, r, ry) in (((1.08 - 0.25 * hu, 0.0, 1.86 + hu), (0.17, 0.1, 0.13), -40.0),
                       ((0.28, 0.0, 1.5), (0.3, 0.15, 0.2), 0.0),
                       ((0.42, 0.19, 1.10), (0.30, 0.13, 0.17), -25.0), ((0.42, -0.19, 1.10), (0.30, 0.13, 0.17), -25.0),
                       ((0.38, 0.17, 1.33), (0.13, 0.12, 0.30), -29.0), ((0.38, -0.17, 1.33), (0.13, 0.12, 0.30), -29.0),
                       ((-0.55, 0.12, 1.05), (0.34, 0.16, 0.30), 0.0), ((-0.55, -0.12, 1.05), (0.34, 0.16, 0.30), 0.0)):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0,
                                   matrix=Matrix.Translation(tuple(v * scale for v in c)) @
                                   Matrix.Rotation(math.radians(ry), 4, 'Y') @
                                   Matrix.Diagonal((r[0] * scale, r[1] * scale, r[2] * scale, 1)))
    hv = W.bm_to_obj(name + '_hooves', bm, mat, smooth=True)
    ob = W.join([body, hv], name)
    # one voxel remesh + smoothing fuses the separate masses (shoulder, hindquarter, jowl, withers, hooves)
    # into one carved surface, so they read as muscle under one skin rather than lumps stuck on a tube
    rm = ob.modifiers.new('fuse', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.022 * scale
    sm = ob.modifiers.new('soften', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 6
    ob = W.join([ob], name)
    for pg in ob.data.polygons:
        pg.use_smooth = True
    return ob


def boar_statue(name, mat):
    J = [(-0.5, 0, 0.55), (0, 0, 0.6), (0.45, 0, 0.58), (0.72, 0, 0.45)]
    R = [0.2, 0.27, 0.24, 0.1]
    B = [(0, 1), (1, 2), (2, 3)]
    for x in (0.35, -0.4):
        for y in (-0.12, 0.12):
            J.append((x, y, 0.05)); R.append(0.06); B.append((2 if x > 0 else 0, len(J) - 1))
    return W.skeleton_statue(name, J, B, R, mat, subdiv=2)


def lion_statue(name, mat, mane_mat):
    """Crouching lion (~1.7 m long, ~0.95 m high), front +X, head turned slightly to -Y (outward)."""
    J = [(-0.62, 0, 0.42), (-0.1, 0, 0.46), (0.3, 0, 0.5), (0.52, -0.06, 0.7), (0.7, -0.12, 0.76), (0.86, -0.16, 0.7)]
    R = [0.25, 0.27, 0.29, 0.2, 0.16, 0.09]
    B = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
    def chain(pts, rr, parent):
        idx = parent
        for p_, r in zip(pts, rr):
            J.append(p_); R.append(r); B.append((idx, len(J) - 1)); idx = len(J) - 1
    for side in (-1, 1):
        chain([(0.38, side * 0.15, 0.28), (0.62, side * 0.15, 0.1), (0.82, side * 0.15, 0.06)], [0.11, 0.08, 0.08], 2)   # forelegs
        chain([(-0.52, side * 0.2, 0.3), (-0.3, side * 0.22, 0.12), (-0.08, side * 0.2, 0.06)], [0.2, 0.1, 0.08], 0)     # haunches
    chain([(-0.85, 0, 0.3), (-1.0, 0.1, 0.1), (-0.8, 0.25, 0.05)], [0.06, 0.05, 0.05], 0)                                 # tail
    for side in (-1, 1):
        chain([(0.7, -0.12 + side * 0.1, 0.9)], [0.04], 4)                                                               # ears
    body = W.skeleton_statue(name + '_b', J, B, R, mat, subdiv=2)
    bm = bmesh.new()
    add_ball(bm, (0.58, -0.08, 0.72), 0.24, (0.9, 1.1, 1.05), 2)
    mane = W.bm_to_obj(name + '_mane', bm, mane_mat, smooth=True)
    return W.join([body, mane], name)


CP_HIP_W, CP_HIP_F, CP_KNEE_F = -0.03, 0.12, 0.3   # contrapposto (tuned against debug stills)

DRAPE = ['#B8935C', '#A2513F', '#55719A', '#71805A', '#EAE3D6', '#C9A77A']


def contrapposto(ob, height, sway=1.0):
    """Late-Classical weight shift on a baked standing figure (front -Y, weight leg = -X side):
    pelvis pushed over the weight leg and its hip raised, shoulders swung back the other way and tilted
    against the hips, head turned ~10 deg toward the free side."""
    n = len(ob.data.vertices)
    co = np.empty(n * 3, np.float32); ob.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    h = co[:, 2] / height
    sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    x = co[:, 0].copy()
    co[:, 0] += sway * height * (-0.022 * sm(0.08, 0.5, h) + 0.03 * sm(0.55, 0.85, h))
    hip = sm(0.4, 0.5, h) * (1 - sm(0.6, 0.72, h))
    sho = sm(0.72, 0.8, h) * (1 - sm(0.86, 0.9, h))
    co[:, 2] += sway * (-0.05 * hip + 0.04 * sho) * x                         # hips and shoulders tilt opposite
    a = sway * math.radians(10) * sm(0.85, 0.9, h)                              # head turn toward the free side
    cx, cy = co[:, 0].copy(), co[:, 1].copy()
    co[:, 0] = cx * np.cos(a) - cy * np.sin(a); co[:, 1] = cx * np.sin(a) + cy * np.cos(a)
    ob.data.vertices.foreach_set('co', co.ravel())
    ob.data.update()


def faded_marble(mats, col, f=0.2):
    """Statue marble with only a faint (f = 15-25 %) wash of the drapery colour (cached)."""
    key = ('faded', col, f)
    if key not in mats['mc']:
        a = W.hexc('#E8E0D2'); b = W.hexc(col)
        c = tuple(a[i] * (1 - f) + b[i] * f for i in range(3)) + (1.0,)
        mats['mc'][key] = add_veins(W.mat('Faded_%s_%d' % (col, int(f * 100)), c, rough=0.32, spec=0.5, var=0.06,
                                          var_scale=3, bump=0.02, bump_scale=14), scale=0.6, color='#B0ABA2', amount=0.18)
    return mats['mc'][key]


def _fold_tube(bm, p0, p1, r0, r1, s, rnd, inward, side, groove=True, n=7):
    """r5 carved fold: a ridge from p0 to p1 whose radius swells and thins (0.6-1.4x) along its length, with
    a 0.02*s sideways S-wobble, sunk half its radius into the cloth (inward = unit vector into the body), and
    a thinner companion ridge beside it so a shadow groove runs along the fold."""
    ph, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    P, Rr, P2, R2 = [], [], [], []
    for i in range(n):
        t = i / (n - 1)
        r = (r0 + (r1 - r0) * t) * (1.0 + 0.4 * math.sin(2.6 * math.pi * t + ph))
        w = 0.02 * s * math.sin(2.0 * math.pi * t + ph2) * (0.3 + 0.7 * math.sin(math.pi * t))
        c = [p0[j] + (p1[j] - p0[j]) * t + side[j] * w + inward[j] * 0.5 * r for j in range(3)]
        P.append(tuple(c)); Rr.append(r)
        if groove:
            P2.append(tuple(c[j] + side[j] * 2.3 * r + inward[j] * 0.25 * r for j in range(3))); R2.append(0.45 * r)
    W._tube(bm, P, Rr, 8)
    if groove:
        W._tube(bm, P2[1:-1], R2[1:-1], 6)


def _carve_face(p, name, s):
    """The toolkit hair dome (r 0.098*s round the whole head) hides the face of a marble figure: cut the
    hair away in front of the face below the hairline (z 1.665*s), keeping the sideburns and the crown."""
    o = bpy.data.objects.get(name + '_hair')
    if o is None:
        return
    bm = bmesh.new(); bm.from_mesh(o.data)
    # r6: the cut is wider (every x) and higher (z 1.70): the r5 window left the dome's front walls standing 2 cm
    # proud of the cheeks, so the face sat in a hood; a hair roll (_hair_roll) now closes the top edge
    # and the long locks are stopped at the nape (z 1.48) so they no longer lie on the shoulders like a scarf
    dead = [f for f in bm.faces if (lambda c: (c.y < -0.005 * s and c.z < 1.70 * s) or c.z < 1.48 * s)(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bm.to_mesh(o.data); bm.free(); o.data.update()


class _Face:
    """r6: ray-casts the toolkit head (name_torso) so portrait add-ons sit ON the face, never in front of it
    (the r5 cheek/chin masses stood 2-6 cm proud of the face and hid nose and mouth: the 'blindfold')."""
    def __init__(self, name):
        from mathutils.bvhtree import BVHTree
        o = bpy.data.objects[name + '_torso']
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        self.o, self.mw = o, o.matrix_world.copy()
        self.inv = self.mw.inverted()
        self.t = BVHTree.FromObject(o, dg)

    def y(self, x, z, s):
        """face surface y (world, metres) at (x, z) given in s units; None if the ray misses."""
        org = self.inv @ Vector((x * s, -1.0, z * s))
        d = (self.inv.to_3x3() @ Vector((0, 1, 0))).normalized()
        hit = self.t.ray_cast(org, d)
        return (self.mw @ hit[0]).y if hit[0] is not None else None


def _beard_shell(p, name, s, mats, full=True):
    """Jaw-line beard carved on the face: the toolkit beard (a ball in front of the mouth) is removed, and the
    head surface itself is copied where a Mausolus-type beard grows (chin and jaw below z 1.535, cheeks up to
    1.575 only outside |x| 0.042) and pushed out 6-13 mm with a curly ripple. Lips, nose and upper cheeks stay
    marble. A thin moustache follows the upper lip."""
    ob = bpy.data.objects.get(name + '_beard')
    if ob is not None:
        bpy.data.objects.remove(ob, do_unlink=True)
    o = bpy.data.objects[name + '_torso']
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); o.evaluated_get(dg).to_mesh_clear()
    bm.transform(o.matrix_world)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if all(v.co.z > 1.4 * s and v.co.y < 0.03 * s for v in e.verts)],
                              cuts=1, use_grid_fill=True)
    bm.normal_update()
    def grows(c):
        x, y, z = abs(c.x) / s, c.y / s, c.z / s
        if y > 0.012 or z < 1.468 or z > 1.6 or x > 0.07:     # head only: not the neck or trapezius
            return False
        if z < 1.532:
            return True
        lim = 1.535 + 0.045 * min(1.0, max(0.0, (x - 0.03) / 0.025))     # cheek line rises toward the ears
        return z < lim and (full or x > 0.045)
    dead = [f for f in bm.faces if not grows(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    rnd = random.Random(hash(name) & 0xffff)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for v in bm.verts:
        x, z = v.co.x / s, v.co.z / s
        t = (0.007 + 0.006 * max(0.0, min(1.0, (1.53 - z) / 0.06))) * s           # thicker at the chin
        t *= 1.0 + 0.35 * math.sin(90 * x + ph[0]) * math.sin(70 * z + ph[1])      # curls
        v.co += v.normal * t
    for _ in range(2):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if len(bm.faces):
        bo = W.bm_to_obj(name + '_jawbeard', bm, mats['hair_tint'], smooth=True)
        md = bo.modifiers.new('sol', 'SOLIDIFY'); md.thickness = 0.008 * s; md.offset = 1.0; md.use_rim = True
        bo.parent = p; bo.matrix_parent_inverse = p.matrix_world.inverted()
    else:
        bm.free()
    if full:   # moustache: a thin roll along the upper lip, drooping into the beard at the mouth corners
        F = _Face(name)
        pts, rr = [], []
        for k in range(9):
            u = -1 + 2 * k / 8.0
            x = 0.03 * u; z = 1.558 - 0.005 * u * u
            y = F.y(x, z, s)
            if y is None:
                continue
            pts.append((x * s, y - 0.002 * s, z * s)); rr.append((0.006 - 0.002 * u * u) * s)
        if len(pts) > 3:
            bm = bmesh.new(); W._tube(bm, pts, rr, 6)
            W.bm_to_obj(name + '_moust', bm, mats['hair_tint'], smooth=True).parent = p
        y = F.y(0.0, 1.542, s)      # lower lip: a small marble swell under the moustache, so a mouth line shadows
        if y is not None:
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, y + 0.001 * s, 1.542 * s))
                                       @ Matrix.Diagonal((0.017 * s, 0.006 * s, 0.0055 * s, 1)))
            W.bm_to_obj(name + '_lip', bm, mats['statue_skin'], smooth=True).parent = p


def _eyes_brow(p, name, s, mats, w=0.034, heavy=1.0):
    """r6: a brow ridge carved in the face's own marble (flush, sunk ~60 % into the forehead) at z 1.645 and
    two eyes below it: a lidded marble eyeball with a painted dark iris, so the faces read at 85 mm."""
    F = _Face(name)
    if 'eye' not in mats['mc']:
        mats['mc']['eye'] = W.mat('EyePaint', '#3A281C', rough=0.4)
    marble = mats['statue_skin']     # r7: the brow and eyeballs take the face's flesh glaze
    bm = bmesh.new(); be = bmesh.new()
    for sd in (-1, 1):
        # brow: an arc of three overlapping flattened ellipsoids following the forehead
        for (dx, dz, rx) in ((0.012, 0.0, 0.018), (0.03, -0.002, 0.016), (0.046, -0.008, 0.012)):
            x, z = sd * dx, 1.638 + dz
            y = F.y(x, z, s)
            if y is None:
                continue
            ry = 0.009 * heavy
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(
                (x * s, y + 0.4 * ry * s, z * s)) @ Matrix.Diagonal((rx * s, ry * s, 0.007 * s, 1)))
        # eye: lidded eyeball sunk in the socket, with a painted iris
        x, z = sd * w, 1.615
        y = F.y(x, z, s)
        if y is None:
            continue
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(
            (x * s, y + 0.002 * s, z * s)) @ Matrix.Diagonal((0.014 * s, 0.006 * s, 0.0065 * s, 1)))
        bmesh.ops.create_icosphere(be, subdivisions=2, radius=1.0, matrix=Matrix.Translation(
            (x * s, y - 0.0035 * s, z * s)) @ Matrix.Diagonal((0.0054 * s, 0.002 * s, 0.0054 * s, 1)))
    W.bm_to_obj(name + '_brow', bm, marble, smooth=True).parent = p
    W.bm_to_obj(name + '_iris', be, mats['mc']['eye'], smooth=True).parent = p


def _mausolus_head(p, name, s, mats):
    """'Mausolus' portrait type (BM 1000): a short jaw-line beard with a moustache carved on the face (r6),
    a brow ridge and eyes, and long hair swept back from the forehead to the nape."""
    _beard_shell(p, name, s, mats, full=True)
    _hair_roll(p, name, s, mats, back=True)
    _eyes_brow(p, name, s, mats, heavy=1.2)


def _hair_roll(p, name, s, mats, back=False):
    """Hair swept back: a roll arched over the forehead from temple to temple (it closes the r6 carve of the
    toolkit dome), and for the Mausolus type a fuller mass falling to the nape (r6: smaller, off the shoulders)."""
    F = _Face(name)
    bm = bmesh.new()
    pts, rr = [], []
    for k in range(11):
        u = -1 + 2 * k / 10.0
        a = u * 1.25
        x = 0.075 * math.sin(a); z = 1.668 + 0.012 * math.cos(a) - 0.035 * u * u
        y0 = F.y(x * 0.9, min(z, 1.655), s)
        y = (y0 / s if y0 is not None else -0.06 * math.cos(a)) - 0.004
        pts.append((x * s, y * s, z * s)); rr.append((0.022 - 0.006 * u * u) * s)
    W._tube(bm, pts, rr, 8)
    if back:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation((0, 0.06 * s, 1.585 * s)) @
                                   Matrix.Rotation(0.25, 4, 'X') @ Matrix.Diagonal((0.088 * s, 0.05 * s, 0.1 * s, 1)))
    W.bm_to_obj(name + '_portrait_hair', bm, mats['hair_tint'], smooth=True).parent = p


def _curve_mantle_hem(name, s, seed):
    """r5: the mantle hem curves (dips ~0.04*s at the front centre, +-0.03*s swags) instead of a level line,
    and the mantle is solidified to 0.025*s so its edge reads as a thick rounded rim."""
    o = bpy.data.objects.get(name + '_mantle')
    if o is None:
        return
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6.28)
    zs = [v.co.z for v in o.data.vertices]
    z0 = min(zs)
    for v in o.data.vertices:
        f = max(0.0, 1.0 - (v.co.z - z0) / (0.16 * s))
        if f <= 0:
            continue
        th = math.atan2(v.co.x, -v.co.y)
        v.co.z += f * (-0.045 * s * max(0.0, math.cos(th)) ** 2 + 0.03 * s * math.sin(2.5 * th + ph))
    o.data.update()
    for m in o.modifiers:
        if m.type == 'SOLIDIFY':
            m.thickness = max(m.thickness, 0.025 * s); m.offset = 0.0; m.use_rim = True


def statue_person(name, kind, seed, mats, height=1.8, pose=None, drape=None, mantle=None):
    """Baked statue from an articulated figure: marble flesh, painted (muted) drapery.
    kind: dynast_m / dynast_f / greek / persian / hunter / rider / charioteer."""
    rnd = random.Random(seed)
    marble, paints = mats['statue'], mats['paints']
    drape = drape or '#EAE3D6'
    kw = dict(skin='#EEE8DC', hair='#6E5236', seed=seed, mats_cache=mats['mc'])
    long_dress = kind in ('dynast_m', 'dynast_f', 'charioteer')
    if kind == 'dynast_m':   # 'Mausolus' type: long hair swept back, full beard, chiton + himation
        p = W.make_person(name, height, garment='chiton', cloth=drape, cloth2=mantle, beard=True, hair_style='long',
                          sandals=True, **kw)
    elif kind == 'dynast_f':   # 'Artemisia' type: veiled matron, or with fillet
        veil = '#EAE3D6' if pose == 'veiled' else None
        p = W.make_person(name, height, garment='chiton', female=True, cloth=drape, cloth2=mantle, head_shawl=veil,
                          headgear=None, sandals=True, **kw)
        if not veil:   # 'Artemisia' head type: the hair gathered into a sakkos (cloth bag) at the back of the head
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Translation((0, 0.045 * height / 1.7,
                                       1.665 * height / 1.7)) @ Matrix.Rotation(-0.35, 4, 'X') @
                                       Matrix.Diagonal((0.098 * height / 1.7, 0.1 * height / 1.7, 0.085 * height / 1.7, 1)))
            sk = W.bm_to_obj(name + '_sakkos', bm, faded_marble(mats, '#8A7A62', 0.22), smooth=True); sk.parent = p
    elif kind == 'greek':
        p = W.make_person(name, height, garment='tunic', cloth=drape, headgear='helmet', headgear_color='#E6DFD2',
                          beard=rnd.random() < 0.5, hair_style='greek_short', **kw)
    elif kind == 'persian':
        p = W.make_person(name, height, garment='robe', cloth=drape, headgear='cap', headgear_color='#55719A',
                          beard=True, belt_color='#A2513F', **kw)
    elif kind == 'rider':
        p = W.make_person(name, height, garment='tunic', cloth=drape, cloth2=mantle,
                          headgear='petasos' if rnd.random() < 0.4 else None, headgear_color='#E6DFD2', **kw)
    elif kind == 'charioteer':   # long belted chiton (xystis)
        p = W.make_person(name, height, garment='chiton', cloth=drape, belt_color='#A2513F', female=(pose == 'artemisia'),
                          cloth2=mantle, beard=(pose != 'artemisia'), hair_style='long', headgear='fillet',
                          headgear_color='#D4AF37', **kw)
    else:  # hunter
        p = W.make_person(name, height, garment='tunic', cloth=drape, beard=rnd.random() < 0.5, **kw)
    s = height / 1.7
    legL, legR, armL, armR = [bpy.data.objects[n] for n in p['limbs']]
    pose = pose or kind
    AP = W._arm_pose     # (root, side, shoulder euler, elbow euler); 'L' = anatomical right (free of the mantle)
    j = lambda: rnd.uniform(-0.12, 0.12)
    if pose in ('greek', 'persian', 'hunter'):
        legL.rotation_euler = (-0.55, 0.06, 0); legR.rotation_euler = (0.45, -0.05, 0)
        AP(p, 'L', (-2.35 + j(), -0.2, 0), (-0.55, 0, 0))          # weapon arm raised, elbow bent
        AP(p, 'R', (-0.95, 0.15, 0), (-0.95, 0, 0))                # shield arm forward
        if pose != 'hunter':
            bm = bmesh.new()
            add_cyl(bm, (0, 0, 0), 0.3 * s, 0.05 * s, axis='Z', segs=18)
            sh = W.bm_to_obj(name + '_shield', bm, paints['#A8322A'] if pose == 'greek' else paints['#2E5A9A'])
            sh.parent = W.hand_socket(p, 'R'); sh.location = (0.06 * s, 0, -0.05 * s)
        # spear held upright (vertical within a few degrees) through the raised hand, so neighbours don't cross
        bpy.context.view_layer.update()
        hp = W.hand_socket(p, 'L').matrix_world.translation
        lean = rnd.uniform(-0.05, 0.05)
        bm = bmesh.new()
        W._tube(bm, [(hp.x - lean * 1.3 * s, hp.y, hp.z - 1.3 * s), (hp.x + lean * 0.7 * s, hp.y, hp.z + 0.7 * s)],
                [0.018 * s, 0.014 * s], 5)
        sp = W.bm_to_obj(name + '_spear', bm, mats['bronze'])
        sp.parent = p
    elif pose == 'rider':
        legL.rotation_euler = (-0.9, 0.55, 0); legR.rotation_euler = (-0.9, -0.55, 0)
        AP(p, 'L', (-1.6, -0.2, 0), (-0.6, 0, 0)); AP(p, 'R', (-0.55, 0.1, 0), (-1.2, 0, 0))
    elif pose == 'orator':
        AP(p, 'L', (-1.25 + j(), -0.3, 0), (-0.35, 0, 0.2)); AP(p, 'R', (-0.08, 0.06, 0), (-0.3, 0, 0))
        legR.rotation_euler = (0.15, 0, 0)
    elif pose == 'greet':
        AP(p, 'L', (-1.9, -0.35, 0), (-0.6, 0, 0.2)); AP(p, 'R', (-0.05, 0.03, 0), (-0.7, 0, 0))
        legL.rotation_euler = (-0.18, 0, 0)
    elif pose == 'contra':
        AP(p, 'L', (-0.08, 0.06, 0), (-0.15, 0, 0)); AP(p, 'R', (-0.15, 0.04, 0), (-0.55, 0, 0))
        legL.rotation_euler = (-0.22, 0.04, 0); legR.rotation_euler = (0.1, 0, 0)
    if pose == 'veiled':      # hand gathers the veil/mantle edge at the breast
        AP(p, 'L', (-0.45, 0.3, 0), (-1.45, 0, 0)); AP(p, 'R', (-0.05, 0.05, 0), (-0.25, 0, 0))
    elif pose == 'chest':       # portrait type: right hand holding the mantle edge at the chest
        AP(p, 'L', (-0.6, 0.3, 0), (-1.3, 0, 0)); AP(p, 'R', (-0.06, 0.05, 0), (-0.2, 0, 0))
    elif pose == 'down':        # both arms lowered, weight on one leg
        AP(p, 'L', (-0.06, 0.05, 0), (-0.2, 0, 0)); AP(p, 'R', (-0.05, 0.05, 0), (-0.35, 0, 0))
    elif pose == 'scepter':
        AP(p, 'L', (-0.55, -0.3, 0), (-0.85, 0, 0)); AP(p, 'R', (-0.12, 0.08, 0), (-0.4, 0, 0))
        bm = bmesh.new()
        W._tube(bm, [(0, 0, 0.75 * s), (0, 0, -1.2 * s)], [0.022 * s, 0.02 * s], 6)
        st = W.bm_to_obj(name + '_staff', bm, mats['gold']); st.parent = W.hand_socket(p, 'L')
        st.rotation_euler = (1.4, 0, 0)
    elif pose in ('charioteer', 'artemisia'):
        AP(p, 'L', (-1.0, -0.05, 0), (-0.55, 0, 0)); AP(p, 'R', (-1.0, 0.05, 0), (-0.55, 0, 0))
    if pose in ('veiled', 'chest', 'down', 'scepter'):
        # contrapposto: weight leg (L) straight and plumb, free leg (R) relaxed - slightly back and out, knee flexed
        kn = [bpy.data.objects[n] for n in p['knees']] if 'knees' in p else [None, None]
        legL.rotation_euler = (CP_HIP_W, 0.0, 0.0)
        legR.rotation_euler = (CP_HIP_F, -0.06, 0.0)
        if kn[1] is not None:
            kn[1].rotation_euler = (CP_KNEE_F, 0.0, 0.0)
    # carved drapery folds on long garments (vertical ridges down the front and sides)
    if long_dress:
        bm = bmesh.new()
        fr = random.Random(seed * 13 + 5)
        for k in range(9):
            a_ = -1.1 + k * 0.275 + fr.uniform(-0.06, 0.06)
            x0, y0 = math.sin(a_) * 0.15 * s, -math.cos(a_) * 0.12 * s
            x1, y1 = math.sin(a_) * 0.215 * s, -math.cos(a_) * 0.17 * s
            _fold_tube(bm, (x0, y0, (0.98 - fr.uniform(0, 0.12)) * s), (x1, y1, 0.12 * s), 0.012 * s, 0.022 * s, s, fr,
                       (-math.sin(a_), math.cos(a_), 0.0), (math.cos(a_), math.sin(a_), 0.0), groove=(k % 2 == 0))
        fo = W.bm_to_obj(name + '_folds', bm, mats['mc'][('cloth', drape)] if ('cloth', drape) in mats['mc'] else marble,
                         smooth=True)
        fo.parent = p
        if kind in ('dynast_m', 'dynast_f') and drape != '#EAE3D6':   # thin painted border at the hem
            bm = bmesh.new()
            # r7: radii +0.03*s (0.225/0.18 -> 0.255/0.21): the PASS 7 toolkit hems are wider, and the old band sank
            # into them and showed as a row of dots
            pts = [(math.sin(t_) * 0.255 * s, -math.cos(t_) * 0.21 * s, 0.1 * s) for t_ in np.linspace(0, 2 * math.pi, 33)]
            W._tube(bm, pts, [0.011 * s] * len(pts), 5)
            hb = W.bm_to_obj(name + '_hem', bm, faded_marble(mats, drape, 0.75), smooth=True); hb.parent = p
    if kind in ('dynast_m', 'dynast_f'):
        # marble forearms: the toolkit's life-size forearm (r 0.024-0.036) reads as a stick on a colossus
        for sd in ('L', 'R'):
            fa = bpy.data.objects.get(name + '_farm' + sd)
            if fa is not None:
                fa.scale = (1.6, 1.6, 1.0)
        if mantle and pose != 'veiled':
            # himation: a rolled sling from the left (+X) shoulder across the front to the right hip, over the
            # forearm at the breast (BM 1000), and 5 deep folds falling from it down the front
            mm = faded_marble(mats, mantle)
            bm = bmesh.new()
            RP = [(0.19 * s, -0.06 * s, 1.43 * s), (0.1 * s, -0.15 * s, 1.27 * s), (-0.03 * s, -0.19 * s, 1.13 * s),
                  (-0.15 * s, -0.17 * s, 0.98 * s), (-0.2 * s, -0.1 * s, 0.9 * s)]
            RR = [0.03 * s, 0.038 * s, 0.042 * s, 0.038 * s, 0.03 * s]
            # r5: the roll swells (1.5x) round the forearm and half buries the hand where it crosses the body
            bpy.context.view_layer.update()
            hp = p.matrix_world.inverted() @ W.hand_socket(p, 'L').matrix_world.translation
            if pose in ('chest', 'scepter') and hp.z > 0.95 * s:
                k_ = min(range(1, 4), key=lambda i: (Vector(RP[i]) - hp).length)
                RP[k_] = (hp.x, min(hp.y, RP[k_][1]) + 0.01 * s, hp.z); RR[k_] *= 1.5
            # break the constant radius: subdivide with a gentle +-25 % swell
            fr = random.Random(seed * 17 + 3)
            P2, R2 = [], []
            for i in range(len(RP) - 1):
                for j in range(3):
                    t = j / 3.0
                    P2.append(tuple(RP[i][c] + (RP[i + 1][c] - RP[i][c]) * t for c in range(3)))
                    R2.append((RR[i] + (RR[i + 1] - RR[i]) * t) * (1.0 + (0.25 * math.sin(fr.uniform(0, 6.28)) if j else 0.0)))
            P2.append(RP[-1]); R2.append(RR[-1])
            W._tube(bm, P2, R2, 10)
            for k in range(5):   # soft, half-buried catenary folds of uneven length, fanning from the roll
                t_ = 0.12 + 0.19 * k
                x0 = 0.15 * s - t_ * 0.32 * s; z0 = 1.3 * s - t_ * 0.38 * s - 0.03 * s
                x1 = x0 + (0.035 - 0.02 * k) * s
                ze = (0.62, 0.78, 0.58, 0.72, 0.66)[k] * s
                _fold_tube(bm, (x0, -0.15 * s, z0), (x1 + 0.008 * s, -0.158 * s, ze), 0.018 * s, 0.012 * s, s, fr,
                           (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), groove=True)
            sl = W.bm_to_obj(name + '_sling', bm, mm, smooth=True); sl.parent = p
    if kind in ('dynast_m', 'dynast_f', 'charioteer'):
        _carve_face(p, name, s)                       # r5: the faces were hidden inside the hair dome
        if kind == 'charioteer':   # r6: the toolkit fillet (z 1.64, r 0.104) floated across the brow; lift it
            hg = bpy.data.objects.get(name + '_hg')       # onto the hair above the forehead
            if hg is not None:
                for v in hg.data.vertices:
                    v.co.x *= 0.95; v.co.y = 0.012 * s + (v.co.y - 0.012 * s) * 0.93; v.co.z += 0.036 * s
                hg.data.update()
        if kind == 'dynast_m':
            _mausolus_head(p, name, s, mats)
        elif kind == 'charioteer' and pose != 'artemisia':
            _beard_shell(p, name, s, mats, full=True)
            _hair_roll(p, name, s, mats)
            _eyes_brow(p, name, s, mats)
        else:
            if pose != 'veiled':
                _hair_roll(p, name, s, mats)
            _eyes_brow(p, name, s, mats, heavy=0.8)
        _curve_mantle_hem(name, s, seed)
    ob = W.bake_person(p, name + '_baked')
    if pose in ('veiled', 'chest', 'down', 'scepter'):
        contrapposto(ob, height)
    # stand the baked figure exactly on z = 0 (sole of the lowest foot), so it never floats on its pedestal
    zs = [v.co.z for v in ob.data.vertices]
    if zs and kind != 'rider':
        ob.data.transform(Matrix.Translation((0, 0, -min(zs))))
    # remap: flesh and undyed drapery -> marble; painted drapery keeps its (muted) colour
    for i, m in enumerate(ob.data.materials):
        nm = m.name
        if nm.startswith('skin_') and kind in ('dynast_m', 'dynast_f', 'charioteer'):
            ob.data.materials[i] = mats['statue_skin']     # r7: warm flesh glaze on the portrait faces and hands
        elif nm.startswith(('skin_', 'cloth_#EAE3D6', 'cloth2_#EAE3D6', 'hg_#E6', 'veil_#EAE3D6', 'sandal')):
            ob.data.materials[i] = marble
        elif kind in ('dynast_m', 'dynast_f', 'charioteer') and nm.startswith(('cloth_', 'cloth2_', 'veil_')):
            ob.data.materials[i] = faded_marble(mats, '#' + nm.split('#')[1][:6])
        elif nm.startswith('hair_'):
            ob.data.materials[i] = mats['hair_tint']     # painted hair on marble
    # Greek helmets: Attic crest ridge (painted red), front-to-back over the crown
    if kind == 'greek':
        bm = bmesh.new()
        W._tube(bm, [(0, -0.08 * s, 1.72 * s), (0, 0.0, 1.8 * s), (0, 0.12 * s, 1.74 * s), (0, 0.17 * s, 1.58 * s)],
                [0.02 * s, 0.03 * s, 0.03 * s, 0.015 * s], 6)
        cr = W.bm_to_obj(name + '_crest', bm, paints['#A8322A'], smooth=True)
        ob = W.join([ob, cr], ob.name)
    return W.hide_template(ob)


# ----------------------------------------------------------------------------
# architecture
# ----------------------------------------------------------------------------

def ionic_column(name, marble, gold):
    parts = []
    parts.append(W.box(name + '_plinth', (1.42, 1.42, 0.2), (0, 0, 0.1), marble))
    parts.append(W.lathe(name + '_base', [(0.70, 0.2), (0.70, 0.25), (0.62, 0.3), (0.66, 0.36), (0.66, 0.39),
                                          (0.60, 0.43), (0.68, 0.48), (0.70, 0.54), (0.63, 0.61), (0.57, 0.64), (0, 0.64)],
                         segs=32, mat=marble))
    sh = W.column_mesh(name + '_shaft', 9.4, 0.55, 0.47, flutes=24, flute_depth=0.05, segs_per_flute=4, rings=10,
                       entasis=0.012, mat=marble)
    sh.location.z = 0.64
    parts.append(sh)
    zc = 10.04
    parts.append(W.lathe(name + '_echinus', [(0.48, zc), (0.58, zc + 0.12), (0.62, zc + 0.22), (0, zc + 0.22)], segs=32, mat=marble))
    # bolster / canalis + volutes (volutes face -Y/+Y)
    bm = bmesh.new()
    add_box(bm, (0, 0, zc + 0.36), (1.30, 0.86, 0.22))
    for sx in (-1, 1):
        add_cyl(bm, (sx * 0.62, 0, zc + 0.24), 0.3, 0.9, axis='Y', segs=20)
    bo = W.bm_to_obj(name + '_bolster', bm, marble, smooth=False)
    parts.append(bo)
    # spiral grooves on both faces
    bm = bmesh.new()
    for sx in (-1, 1):
        for fy in (-0.46, 0.46):
            pts = []; rs = []
            for k in range(40):
                t = k / 39
                ang = t * 2.4 * 2 * math.pi
                rr = 0.27 * (1 - t) + 0.05
                pts.append((sx * 0.62 + sx * math.cos(ang) * rr, fy, zc + 0.24 + math.sin(ang) * rr))
                rs.append(0.022)
            W._tube(bm, pts, rs, 5)
    parts.append(W.bm_to_obj(name + '_spiral', bm, marble, smooth=True))
    bm = bmesh.new()
    for sx in (-1, 1):
        for fy in (-0.47, 0.47):
            add_ball(bm, (sx * 0.62, fy, zc + 0.24), 0.05, sub=1)
    parts.append(W.bm_to_obj(name + '_eyes', bm, gold))
    parts.append(W.box(name + '_abacus', (1.2, 1.2, 0.17), (0, 0, COL_H - 0.085), marble))
    return W.join(parts, name)


def column_positions():
    pos = []
    nx, ny = 11, 9
    for i in range(nx):
        x = -AX_X / 2 + i * AX_X / (nx - 1)
        pos.append((x, -AX_Y / 2, 0.0)); pos.append((x, AX_Y / 2, math.pi))
    for j in range(1, ny - 1):
        y = -AX_Y / 2 + j * AX_Y / (ny - 1)
        pos.append((AX_X / 2, y, math.pi / 2)); pos.append((-AX_X / 2, y, -math.pi / 2))
    return pos


def intercolumn_positions():
    pos = []
    nx, ny = 11, 9
    for i in range(nx - 1):
        x = -AX_X / 2 + (i + 0.5) * AX_X / (nx - 1)
        pos.append((x, -AX_Y / 2, 0.0)); pos.append((x, AX_Y / 2, math.pi))
    for j in range(ny - 1):
        y = -AX_Y / 2 + (j + 0.5) * AX_Y / (ny - 1)
        pos.append((AX_X / 2, y, math.pi / 2)); pos.append((-AX_X / 2, y, -math.pi / 2))
    return pos


def perimeter_slots(hx, hy, spacing, margin=1.2):
    """Points along a rectangle (half-sizes hx, hy), with outward rotation (front -Y convention)
    and along-wall heading. Returns list of (x, y, rot_out, rot_along)."""
    out = []
    for side, (L, fn, rot) in enumerate([
            (2 * hx, lambda u: (u, -hy), 0.0), (2 * hx, lambda u: (-u, hy), math.pi),
            (2 * hy, lambda u: (hx, u), math.pi / 2), (2 * hy, lambda u: (-hx, -u), -math.pi / 2)]):
        n = max(1, int((L - 2 * margin) / spacing))
        for k in range(n + 1):
            u = -L / 2 + margin + k * (L - 2 * margin) / max(1, n)
            x, y = fn(u)
            out.append((x, y, rot, rot + math.pi / 2, side))
    return out


def build_mausoleum(M):
    rnd = random.Random(7)
    marble, mblock, mstat = M['marble'], M['marble_block'], M['statue']
    blue, red, gold = M['blue'], M['red'], M['gold']
    mon = W.coll('Mausoleum')
    # ---- crepis (3 steps) on tuff foundations ----
    W.box('Euthynteria', (FW + 0.4, FD + 0.4, 0.6), (0, 0, -0.3), M['tuff'])
    for k in range(3):
        W.box('Crepis%d' % k, (FW - 0.2 * k, FD - 0.2 * k, 0.25), (0, 0, 0.125 + 0.25 * k), mblock)
    # course A (base) with the Centauromachy
    ax, ay = FW - 0.6, FD - 0.6                       # 37.8 x 31.9
    tier('PodiumA', ax, ay, 0.75, 3.2, mblock, inset=0.02)
    moulding('A_foot', ax, ay, 0.75, 0.3, mblock, 0.1)
    frieze_on_rect('Centauromachy', ax + 0.04, ay + 0.04, 1.35, 0.9, 'centaur', 100, M['relief_mats'], M['blue'], cell=0.016, variants=2)
    moulding('A_fr_top', ax, ay, 2.25, 0.12, red, 0.06)
    moulding('A_crown', ax, ay, 2.95, 0.25, mblock, 0.12)
    moulding('A_crown_r', ax, ay, 2.85, 0.1, red, 0.08)
    # B, C, D courses with statue ledges
    led = 0.95
    bx, by = ax - 2 * led, ay - 2 * led                 # 35.9 x 30.0
    cx, cy = bx - 2 * led, by - 2 * led                 # 34.0 x 28.1
    dx, dy = cx - 2 * led, cy - 2 * led                 # 32.1 x 26.2
    tier('PodiumB', bx, by, 3.2, 9.0, mblock)
    moulding('B_foot', bx, by, 3.2, 0.22, mblock, 0.06)
    moulding('B_crown', bx - 0.12, by - 0.12, 8.72, 0.28, mblock, 0.14)
    moulding('B_crown_r', bx - 0.12, by - 0.12, 8.62, 0.1, red, 0.08)
    tier('PodiumC', cx, cy, 9.0, 14.8, mblock)
    moulding('C_foot', cx, cy, 9.0, 0.22, mblock, 0.06)
    moulding('C_crown', cx - 0.12, cy - 0.12, 14.52, 0.28, mblock, 0.14)
    moulding('C_crown_r', cx - 0.12, cy - 0.12, 14.42, 0.1, red, 0.08)
    tier('PodiumD', dx, dy, 14.8, 19.15, mblock, inset=0.03)
    moulding('D_foot', dx, dy, 14.8, 0.22, mblock, 0.06)
    # Amazonomachy at the crown of the podium, directly below the pteron
    frieze_on_rect('Amazonomachy', dx - 0.02, dy - 0.02, 18.2, 0.9, 'amazon', 200, M['relief_mats'], M['blue'], cell=0.01, variants=7,
                   fig_h=0.8, panel=3.6)     # r6: 7 shorter variants in a shuffled deck (r5: 4 x 5.4 m visibly tiled)
    moulding('Amaz_bot', dx, dy, 18.08, 0.12, red, 0.07)
    moulding('Crown_egg', dx, dy, 19.1, 0.14, blue, 0.1)
    moulding('Crown_cornice', dx, dy, 19.24, 0.36, marble, 0.3)
    W.box('Stylobate', (AX_X + 2.0, AX_Y + 2.0, 0.4), (0, 0, Z_STYLO - 0.2), marble)

    # ---- pteron ----
    col = ionic_column('IonicColumn', marble, gold)
    W.hide_template(col)
    for (x, y, r) in column_positions():
        W.instance(col, (x, y, Z_STYLO), (0, 0, r), 1.0, mon)
    # cella (solid), chariot frieze at the top of its wall
    clx, cly = AX_X - 5.6, AX_Y - 5.6
    W.box('Cella', (clx, cly, Z_ARCH + 0.65 - Z_STYLO), (0, 0, (Z_STYLO + Z_ARCH + 0.65) / 2), mblock)
    moulding('Cella_toichobate', clx, cly, Z_STYLO, 0.5, marble, 0.08)
    frieze_on_rect('ChariotFrieze', clx + 0.02, cly + 0.02, Z_ARCH - 1.15, 0.9, 'chariot', 300, M['relief_mats'], M['blue'], cell=0.016, variants=2)
    moulding('Cella_fr_top', clx, cly, Z_ARCH - 0.25, 0.14, red, 0.06)
    # entablature: architrave (3 fasciae), ceiling, dentils, cornice, lion-head sima (red)
    bm = bmesh.new()
    for k, (w, z0, z1) in enumerate([(1.0, Z_ARCH, Z_ARCH + 0.2), (1.06, Z_ARCH + 0.2, Z_ARCH + 0.42),
                                     (1.12, Z_ARCH + 0.42, Z_ARCH + 0.65)]):
        ring_boxes(bm, 0, 0, AX_X, AX_Y, w, z0, z1)
    W.bm_to_obj('Architrave', bm, marble)
    W.box('Ceiling', (AX_X + 1.1, AX_Y + 1.1, 0.25), (0, 0, Z_ARCH + 0.775), marble)
    W.box('CeilingPaint', (AX_X - 1.0, AX_Y - 1.0, 0.04), (0, 0, Z_ARCH + 0.63), blue)
    # dentils
    bm = bmesh.new()
    hx, hy = AX_X / 2 + 0.62, AX_Y / 2 + 0.62
    zd = Z_ARCH + 0.9 + 0.11
    n = int(2 * hx / 0.32)
    for k in range(n):
        u = -hx + (k + 0.5) * 2 * hx / n
        add_box(bm, (u, -hy, zd), (0.18, 0.2, 0.22)); add_box(bm, (u, hy, zd), (0.18, 0.2, 0.22))
    n = int(2 * hy / 0.32)
    for k in range(n):
        u = -hy + (k + 0.5) * 2 * hy / n
        add_box(bm, (hx, u, zd), (0.2, 0.18, 0.22)); add_box(bm, (-hx, u, zd), (0.2, 0.18, 0.22))
    W.bm_to_obj('Dentils', bm, marble)
    W.box('DentilBack', (AX_X + 1.1, AX_Y + 1.1, 0.24), (0, 0, zd), marble)
    W.box('Cornice', (AX_X + 1.9, AX_Y + 1.9, 0.3), (0, 0, Z_ARCH + 1.27), marble)
    W.box('Sima', (AX_X + 1.7, AX_Y + 1.7, 0.24), (0, 0, Z_ROOF - 0.12 + 0.0), red)
    # lion-head spouts along the sima
    bm = bmesh.new()
    hx, hy = AX_X / 2 + 0.85, AX_Y / 2 + 0.85
    for k in range(int(2 * hx / 1.5)):
        u = -hx + 0.75 + k * 1.5
        add_ball(bm, (u, -hy - 0.05, Z_ROOF - 0.12), 0.1, (1, 0.8, 1)); add_ball(bm, (u, hy + 0.05, Z_ROOF - 0.12), 0.1, (1, 0.8, 1))
    for k in range(int(2 * hy / 1.5)):
        u = -hy + 0.75 + k * 1.5
        add_ball(bm, (hx + 0.05, u, Z_ROOF - 0.12), 0.1, (0.8, 1, 1)); add_ball(bm, (-hx - 0.05, u, Z_ROOF - 0.12), 0.1, (0.8, 1, 1))
    W.bm_to_obj('SimaLions', bm, marble)

    # ---- 24-step pyramid with a lion terrace ----
    pbx, pby = AX_X - 1.1, AX_Y - 1.1
    W.rect_pyramid('PyramidRoof', pbx, pby, PYR_STEPS * PYR_RISE, PYR_STEPS, (0, 0, Z_ROOF), mblock, top=(9.0, 8.2))
    lion = lion_statue('LionT', mstat, M['lion_mane']); W.hide_template(lion)
    for k, (x, y, ro, ra, side) in enumerate(perimeter_slots(AX_X / 2 + 0.2, AX_Y / 2 + 0.2, 3.0, margin=1.0)):
        flip = (k % 2) * math.pi
        # flip the head side when the lion faces the other way so it still looks outward
        sc_ = (1.0, 1.0 if not flip else -1.0, 1.0)
        W.instance(lion, (x, y, Z_ROOF), (0, 0, ro + flip), tuple(v * 0.95 for v in sc_), mon)

    # ---- quadriga on its plinth ----
    zt = Z_PYR_TOP
    W.box('QuadrigaPlinth', (8.2, 8.0, 1.5), (0, 0, zt + 0.75), marble)
    moulding('QPl_crown', 8.2, 8.0, zt + 1.18, 0.14, red, 0.08)
    moulding('QPl_cap', 8.2, 8.0, zt + 1.32, 0.18, marble, 0.14)
    moulding('QPl_foot', 8.2, 8.0, zt, 0.2, marble, 0.08)
    zq = zt + 1.5
    before = set(bpy.data.objects)
    # director's decision: four horses STANDING abreast (no rearing), harness in bronze, no gilded collars
    QY = (-2.5, -0.85, 0.85, 2.5)
    for k, y in enumerate(QY):
        h = horse_statue('QHorse%d' % k, mstat, pose=(1 if k == 3 else 0), scale=1.5, subdiv=2,
                         head_up=(0.06, -0.05, 0.02, 0.1)[k], step=(0.0, 0.12, 0.0, 0.1)[k])
        h.location = (0.6, y, zq)                     # r5: truly abreast (equal x, ~0.55 m between barrels)
        h.rotation_euler = (0, 0, 0.015 * (k - 1.5))
        # bronze bridle: noseband and browband/cheek ring along the head axis (horse's own frame)
        hu = (0.06, -0.05, 0.02, 0.1)[k] * 1.5
        bm = bmesh.new()
        for (cx, cz, r) in ((2.08, 2.4, 0.165), (1.6, 2.9, 0.2)):      # r6: noseband moved onto the longer head
            bmesh.ops.create_cone(bm, segments=14, radius1=r, radius2=r, depth=0.05, cap_ends=False,
                                  matrix=Matrix.Translation((cx - 0.25 * hu, 0, cz + hu)) @ Matrix.Rotation(2.44, 4, 'Y'))
        hn = W.bm_to_obj('QBridle%d' % k, bm, M['bronze'])
        hn.parent = h
    # yoke and pole
    bm = bmesh.new()
    W._tube(bm, [(-1.45, 0, zq + 1.25), (1.5, 0, zq + 2.3)], [0.06, 0.05], 6)
    W._tube(bm, [(1.5, -1.0, zq + 2.38), (1.5, 1.0, zq + 2.38)], [0.06, 0.06], 6)
    W.bm_to_obj('QPole', bm, M['bronze'])
    # chariot: box with gilded rim, two wheels
    bm = bmesh.new()
    add_box(bm, (-2.05, 0, zq + 1.25), (1.1, 1.6, 0.1))
    add_box(bm, (-1.6, 0, zq + 1.7), (0.12, 1.6, 0.9))
    for s_ in (-1, 1):
        add_box(bm, (-2.05, s_ * 0.8, zq + 1.6), (1.0, 0.1, 0.7))
    W.bm_to_obj('QChariot', bm, mstat)
    bm = bmesh.new()
    for s_ in (-1, 1):
        bmesh.ops.create_cone(bm, segments=24, radius1=1.12, radius2=1.12, depth=0.1, cap_ends=False,
                              matrix=Matrix.Translation((-2.15, s_ * 0.98, zq + 1.12)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        for k in range(6):
            a = k * math.pi / 6
            W._tube(bm, [(-2.15 - 1.1 * math.cos(a), s_ * 0.98, zq + 1.12 - 1.1 * math.sin(a)),
                         (-2.15 + 1.1 * math.cos(a), s_ * 0.98, zq + 1.12 + 1.1 * math.sin(a))], [0.04, 0.04], 5)
    W.bm_to_obj('QWheels', bm, M['bronze'])
    add_rim = bmesh.new()
    add_box(add_rim, (-1.6, 0, zq + 2.17), (0.16, 1.68, 0.08))
    W.bm_to_obj('QRim', add_rim, gold)
    # two figures in the chariot (by tradition 'Mausolus and Artemisia'; the identification is disputed)
    drv = statue_person('Charioteer', 'charioteer', 77, M, height=1.8, pose='charioteer', drape='#EAE3D6', mantle='#A2513F')
    W.instance(drv, (-1.85, -0.38, zq + 1.45), (0, 0, -math.pi / 2), 1.55, mon)   # faces +X
    art = statue_person('ChariotQueen', 'charioteer', 78, M, height=1.72, pose='artemisia', drape='#55719A', mantle='#EAE3D6')
    W.instance(art, (-2.05, 0.42, zq + 1.3), (0, 0, -math.pi / 2 + 0.25), 1.55, mon)
    # charioteer reins (bronze), sagging slightly to each bit
    bm = bmesh.new()
    for y in QY:
        p0 = (-1.45, -0.38 + y * 0.08, zq + 2.55); p1 = (0.6 + 2.08, y, zq + 2.4)
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 - 0.12)
        W._tube(bm, [p0, mid, p1], [0.018, 0.018, 0.018], 4)
    W.bm_to_obj('QReins', bm, M['bronze'])
    # the group faces south, toward the harbour and the city's 'theatre'
    qroot = bpy.data.objects.new('QuadrigaRoot', None); W.link(qroot)
    qroot.rotation_euler = (0, 0, -1.0)           # faces SE toward the harbour; r5: turned 22 deg more so the shot-6
                                                  # camera (on the sun line, az ~98) gets a three-quarter read
    qroot.location = (0.25, 0.15, 0)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not qroot:
            o.parent = qroot

    # ---- statues: portraits between the columns (~3 m) and colossal dynasts on ledge 3 ----
    poses_m = ['chest', 'down', 'chest', 'scepter', 'down']   # dignified portrait types, no raised arms
    poses_f = ['veiled', 'down', 'chest']
    dyn = []
    for i in range(6):
        dyn.append(statue_person('DynM%d' % i, 'dynast_m', 500 + i, M, pose=poses_m[i % 5], drape=DRAPE[i % 6],
                                 mantle=DRAPE[(i + 2) % 6]))
    for i in range(4):
        dyn.append(statue_person('DynF%d' % i, 'dynast_f', 510 + i, M, pose=poses_f[i % 3], drape=DRAPE[(i + 3) % 6],
                                 mantle=None if poses_f[i % 3] == 'veiled' else DRAPE[(i + 1) % 6]))
    ped = W.box('PortraitPed', (0.95, 0.95, 0.45), (0, 0, 0.225), marble); W.hide_template(ped)
    for k, (x, y, r) in enumerate(intercolumn_positions()):
        W.instance(ped, (x, y, Z_STYLO + 0.225), (0, 0, r), 1.0, mon)
        W.instance(dyn[(k * 3) % len(dyn)], (x, y, Z_STYLO + 0.45), (0, 0, r + rnd.uniform(-0.25, 0.25)),
                   rnd.uniform(2.8, 3.15) / 1.8, mon)
    # ledge 3 (top of C, z 14.8): colossal standing dynasts (~3 m), varied heights and stances
    for k, (x, y, ro, ra, side) in enumerate(perimeter_slots(cx / 2 - 0.45, cy / 2 - 0.45, 2.6, margin=1.0)):
        W.instance(dyn[(k * 7 + side) % len(dyn)], (x, y, 14.8), (0, 0, ro + rnd.uniform(-0.35, 0.35)),
                   rnd.uniform(2.6, 2.95) / 1.8, mon)
    # ledge 2 (top of B, z 9.0): heroic battle, Greeks v. Persians (2.4 m)
    gr = [statue_person('Greek%d' % i, 'greek', 600 + i, M, drape=['#A2513F', '#EAE3D6', '#B8935C'][i]) for i in range(3)]
    pe = [statue_person('Persian%d' % i, 'persian', 620 + i, M, drape=['#71805A', '#55719A', '#B8935C'][i]) for i in range(3)]
    for k, (x, y, ro, ra, side) in enumerate(perimeter_slots(bx / 2 - 0.45, by / 2 - 0.45, 1.45, margin=0.9)):
        g = gr if k % 2 == 0 else pe
        face = ra + (0 if k % 2 == 0 else math.pi) + (0.6 if k % 2 == 0 else -0.6) * 0.8
        W.instance(g[(k // 2) % 3], (x, y, 9.0), (0, 0, face), 2.4 / 1.8, mon)
    # ledge 1 (top of A, z 3.2): life-size hunt (riders, hunters, boar)
    horses = [horse_statue('HuntHorse%d' % i, mstat, pose=i, scale=1.0, subdiv=1) for i in range(3)]
    for h_ in horses:
        W.hide_template(h_)
    riders = [statue_person('Rider%d' % i, 'rider', 700 + i, M, drape=['#EAE3D6', '#B8935C'][i], mantle='#A2513F') for i in range(2)]
    hunters = [statue_person('Hunter%d' % i, 'hunter', 720 + i, M, drape=DRAPE[(i * 2) % 6]) for i in range(3)]
    boar = boar_statue('Boar', mstat); W.hide_template(boar)
    for k, (x, y, ro, ra, side) in enumerate(perimeter_slots(ax / 2 - 0.45, ay / 2 - 0.45, 3.3, margin=1.5)):
        kind = k % 3
        along = ro - math.pi / 2 if (k // 3) % 2 == 0 else ro + math.pi / 2   # horse heading along the wall
        if kind == 0:
            W.instance(horses[k % 3], (x, y, 3.2), (0, 0, along), 1.0, mon)
            hx_ = math.cos(along) * (-0.1); hy_ = math.sin(along) * (-0.1)
            W.instance(riders[k % 2], (x + hx_, y + hy_, 3.2 + 0.62), (0, 0, along - math.pi / 2 + math.pi), 1.0, mon)
        elif kind == 1:
            W.instance(hunters[k % 3], (x, y, 3.2), (0, 0, ro + rnd.uniform(-0.8, 0.8)), 1.0, mon)
            W.instance(boar, (x + math.cos(along) * 1.1, y + math.sin(along) * 1.1, 3.2), (0, 0, along + math.pi), 1.0, mon)
        else:
            W.instance(hunters[(k + 1) % 3], (x, y, 3.2), (0, 0, ro + rnd.uniform(-0.6, 0.6)), 1.0, mon)


# ----------------------------------------------------------------------------
# precinct
# ----------------------------------------------------------------------------

def build_precinct(M):
    tuff, pave = M['tuff'], M['pave']
    W.box('PrecinctPaving', (PRE_LX, PRE_LY, 0.3), (PRE_CX, PRE_CY, -0.15), pave)
    # perimeter wall in segments that follow the terrain (retaining on the downhill side)
    bm = bmesh.new()
    th = 1.6
    def seg_wall(x0, y0, x1, y1, gaps=()):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / 8))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            skip = False
            for g0, g1 in gaps:
                if not (t1 * L <= g0 or t0 * L >= g1):
                    skip = True
            if skip:
                continue
            xa, ya = x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0
            xb, yb = x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1
            xm, ym = (xa + xb) / 2, (ya + yb) / 2
            # outside sample
            nx_, ny_ = (yb - ya) / max(L / n, 1e-6), -(xb - xa) / max(L / n, 1e-6)
            zo = min(hz(xm + nx_ * 3, ym + ny_ * 3), hz(xa + nx_ * 3, ya + ny_ * 3), hz(xb + nx_ * 3, yb + ny_ * 3))
            zt = max(0.0, max(hz(xm + nx_ * 3, ym + ny_ * 3), hz(xa + nx_ * 3, ya + ny_ * 3))) + 3.2
            zb = min(zo, -0.3) - 1.5
            first, last = k == 0, k == n - 1
            ext = th * (0.5 * first + 0.5 * last)
            sh_ = th * 0.5 * (last - first)
            if abs(xb - xa) > 0.1:
                sx, sy = abs(xb - xa) + ext, th
                xm += math.copysign(sh_, xb - xa) * 1.0
            else:
                sx, sy = th, abs(yb - ya) + ext
                ym += math.copysign(sh_, yb - ya) * 1.0
            add_box(bm, (xm, ym, (zb + zt) / 2), (sx, sy, zt - zb))
            add_box(bm, (xm, ym, zt + 0.12), (sx + (0.2 if sx == th else 0), sy + (0.2 if sy == th else 0), 0.24))
    seg_wall(PRE_X0, PRE_Y0, PRE_X1, PRE_Y0)            # south (counter-clockwise: outside to the right)
    seg_wall(PRE_X1, PRE_Y0, PRE_X1, PRE_Y1, gaps=[((PROP_Y - PRE_Y0) - 8.5, (PROP_Y - PRE_Y0) + 8.5)])
    seg_wall(PRE_X1, PRE_Y1, PRE_X0, PRE_Y1)
    seg_wall(PRE_X0, PRE_Y1, PRE_X0, PRE_Y0)
    W.bm_to_obj('PrecinctWall', bm, tuff)
    # east propylon: tetrastyle porches E and W, cross wall with door, gabled roof
    px = PRE_X1
    W.box('Prop_floor', (14, 17, 0.5), (px, PROP_Y, 0.05), M['marble'])
    pc = ionic_column('PropColumn', M['marble'], M['gold']); W.hide_template(pc)
    for sx in (-1, 1):
        for k in range(4):
            W.instance(pc, (px + sx * 5.6, PROP_Y - 5.25 + k * 3.5, 0.3), (0, 0, -sx * math.pi / 2), 0.6)
    bm = bmesh.new()
    add_box(bm, (px, PROP_Y - 5.6, 3.3), (1.0, 4.6, 6.6))
    add_box(bm, (px, PROP_Y + 5.6, 3.3), (1.0, 4.6, 6.6))
    add_box(bm, (px, PROP_Y, 5.9), (1.0, 6.6, 1.4))
    for sy in (-1, 1):
        add_box(bm, (px, PROP_Y + sy * 8.0, 3.3), (12.4, 0.8, 6.6))
    W.bm_to_obj('Prop_walls', bm, M['marble_block'])
    zr = 0.3 + 0.6 * COL_H
    W.box('Prop_entab', (12.6, 17.0, 0.8), (px, PROP_Y, zr + 0.4), M['marble'])
    W.box('Prop_frieze', (12.7, 17.1, 0.2), (px, PROP_Y, zr + 0.55), M['blue'])
    g = W.prism_x('Prop_pediment', 13.2, 17.4, 1.9, (px, PROP_Y, zr + 0.8), M['marble'])
    g.rotation_euler = (0, 0, 0)
    W.box('Prop_sima', (13.3, 17.5, 0.12), (px, PROP_Y, zr + 0.82), M['red'])
    # stair down to the forecourt (east)
    bm = bmesh.new()
    for k in range(13):
        add_box(bm, (px + 7.0 + k * 0.5 + 0.25, PROP_Y, -0.35 * k - 1.2), (0.5 + 0.02, 13.0, 0.35 + 2.0))
    W.bm_to_obj('Prop_stair', bm, M['marble_block'])
    # altar / offering table west of the tomb (sacrificial deposit was found near the west stair)
    W.box('Altar', (4.0, 2.2, 1.2), (-32, 0, 0.6), M['marble'])
    W.box('AltarTop', (4.3, 2.5, 0.2), (-32, 0, 1.3), M['red'])


# ----------------------------------------------------------------------------
# city, palace, Salmakis, harbour
# ----------------------------------------------------------------------------

def openings(name, spec, M):
    bm = bmesh.new()
    for x, y, z, k in spec:
        if k == 'd':
            add_box(bm, (x, y, z), (1.1, 0.1, 2.0))
        elif k == 'wx':
            add_box(bm, (x, y, z), (0.1, 0.6, 0.65))
        else:
            add_box(bm, (x, y, z), (0.6, 0.1, 0.65))
    return W.bm_to_obj(name, bm, M['dark'])


def house_templates(M):
    tpl = []
    wall_cols = [M['white'], M['ochre'], M['stone']]
    for wi, wm in enumerate(wall_cols):
        # A: courtyard house with tiled hip roofs on two wings
        bm = bmesh.new(); bmr = bmesh.new()
        add_box(bm, (0, 2.5, 0.25), (12, 5, 8.5))      # north wing, eaves at +4.5
        add_box(bm, (-4.5, -2.5, 0.25), (3, 5, 8.5))
        add_box(bm, (1.5, -5.2, -1.5), (9, 0.5, 7))      # courtyard wall (2 m)
        add_box(bm, (5.8, -2.5, -1.5), (0.5, 5.0, 7))
        ob = W.bm_to_obj('HouseA%d' % wi, bm, wm)
        hip_roof(bmr, 0, 2.5, 12, 5, 4.5, 1.6)
        hip_roof(bmr, -4.5, -2.5, 3, 5, 4.5, 1.0)
        rf = W.bm_to_obj('HouseA%d_r' % wi, bmr, M['tile'])
        op = openings('HouseA%d_o' % wi, [(2, -0.03, 1.0, 'd'), (-1, -0.03, 3.3, 'w'), (4, -0.03, 3.3, 'w'), (-3, 5.03, 3.3, 'w'),
                                           (3, 5.03, 3.3, 'w'), (1.5, -5.48, 0.9, 'd')], M)
        tpl.append(W.join([ob, rf, op], 'HouseA%d' % wi))
        # B: flat-roofed block with parapet
        bm = bmesh.new()
        add_box(bm, (0, 0, 0.0), (9, 7, 8))
        add_box(bm, (0, 0, 4.1), (9.2, 7.2, 0.3))
        ob = W.bm_to_obj('HouseB%d' % wi, bm, wm)
        bm = bmesh.new(); add_box(bm, (0, 0, 4.05), (8.4, 6.4, 0.2))
        rf = W.bm_to_obj('HouseB%d_r' % wi, bm, M['roofclay'])
        op = openings('HouseB%d_o' % wi, [(1.5, -3.53, 1.0, 'd'), (-2, -3.53, 2.8, 'w'), (2.5, 3.53, 2.8, 'w'), (4.53, 0, 2.8, 'wx')], M)
        tpl.append(W.join([ob, rf, op], 'HouseB%d' % wi))
        # C: two-storey house with tiled hip roof
        bm = bmesh.new(); bmr = bmesh.new()
        add_box(bm, (0, 0, 0.0), (10, 8, 11))         # z -5.5..5.5
        ob = W.bm_to_obj('HouseC%d' % wi, bm, wm)
        hip_roof(bmr, 0, 0, 10, 8, 5.5, 2.0)
        rf = W.bm_to_obj('HouseC%d_r' % wi, bmr, M['tile'])
        op = openings('HouseC%d_o' % wi, [(0, -4.03, 1.0, 'd'), (-3, -4.03, 2.6, 'w'), (-3, -4.03, 4.3, 'w'), (0, -4.03, 4.3, 'w'),
                                           (3, -4.03, 4.3, 'w'), (-2, 4.03, 4.3, 'w'), (2, 4.03, 4.3, 'w'), (5.03, 0, 4.3, 'wx')], M)
        tpl.append(W.join([ob, rf, op], 'HouseC%d' % wi))
    for t in tpl:
        W.hide_template(t)
    return tpl


def in_reserved(x, y):
    if PRE_X0 - 10 < x < PRE_X1 + 40 and PRE_Y0 - 8 < y < PRE_Y1 + 8:
        return True
    if abs(y - AVE_Y) < 9 and -700 < x < 700:
        return True
    if math.hypot(x - AGORA[0], y - AGORA[1]) < 55:
        return True
    if math.hypot(x - PALACE[0], y - PALACE[1]) < 90:
        return True
    if math.hypot(x - SALMAKIS[0], y - SALMAKIS[1]) < 45:
        return True
    if math.hypot(x - ARES[0], y - ARES[1]) < 45:
        return True
    # N-S street up from the agora to the avenue
    if abs(x - (-120)) < 5 and -300 < y < 400:
        return True
    return False


AGORA = (-150.0, -215.0)
ARES = (-60.0, 520.0)


HOUSE_CELLS = {}     # (i, j) grid cell -> house centre; flora is kept off the roofs


def on_roof(X, Y, r=10.5, cell=19.0):
    """Vectorised: True where a point lies within r m of a house centre."""
    out = np.zeros(np.shape(X), bool)
    I = np.round(np.asarray(X) / cell).astype(int); J = np.round(np.asarray(Y) / cell).astype(int)
    for k, (i, j) in enumerate(zip(I.ravel(), J.ravel())):
        h = HOUSE_CELLS.get((i, j))
        if h is not None and abs(X.flat[k] - h[0]) < r and abs(Y.flat[k] - h[1]) < r:
            out.flat[k] = True
    return out


def build_city(M, tpl):
    city = W.coll('City')
    rnd = random.Random(31)
    cell = 19.0
    gx, gy = np.meshgrid(np.arange(-75, 76), np.arange(-75, 60))
    gx = gx.ravel(); gy = gy.ravel()
    rs = np.random.default_rng(31)
    X = gx * cell + rs.uniform(-2.5, 2.5, gx.size)
    Y = gy * cell + rs.uniform(-2.5, 2.5, gx.size)
    R = np.hypot(X - HCX, (Y - HCY) * 1.1)
    keep = (R < 1450) & (gx % 6 != 0) & (gy % 4 != 0)
    X, Y, R = X[keep], Y[keep], R[keep]
    D = _inland(X, Y)
    P = np.where(R < 900, 0.95, 0.95 * (1 - (R - 900) / 550))
    keep = (D > 12) & (D < 900) & (rs.random(X.size) < P)
    X, Y = X[keep], Y[keep]
    Z = height_fn(X, Y)
    n = 0
    for x, y, z in zip(X, Y, Z):
        if z < WATER_Z + 1.0 or in_reserved(x, y):
            continue
        HOUSE_CELLS[(int(round(x / cell)), int(round(y / cell)))] = (float(x), float(y))
        t = rnd.choices(tpl, weights=[3, 1, 2] * 3)[0]
        sc = (rnd.uniform(0.95, 1.3), rnd.uniform(0.95, 1.3), rnd.uniform(0.9, 1.15))
        W.instance(t, (float(x), float(y), float(z)), (0, 0, rnd.choice((0, math.pi / 2, math.pi, -math.pi / 2))), sc, city)
        n += 1
    print('houses', n)
    # agora: paved square with stoas, by the harbour
    za = hz(*AGORA)
    W.box('Agora', (110, 70, 2.0), (AGORA[0], AGORA[1], za - 0.9), M['pave'])
    stoa_col = W.lathe('StoaCol', [(0.32, 0), (0.28, 5.2), (0.42, 5.4), (0.0, 5.45)], segs=12, mat=M['marble'])
    W.hide_template(stoa_col)
    for k in range(16):
        W.instance(stoa_col, (AGORA[0] - 45 + k * 6, AGORA[1] + 28, za + 0.1), (0, 0, 0), 1.0, city)
    W.box('StoaBack', (96, 1.0, 6.0), (AGORA[0], AGORA[1] + 33, za + 3.0), M['white'])
    bm = bmesh.new(); hip_roof(bm, AGORA[0], AGORA[1] + 30.5, 96, 6, za + 5.45, 1.6, ov=0.4)
    W.bm_to_obj('StoaRoof', bm, M['tile'])
    W.box('StoaEnt', (97, 6.5, 0.6), (AGORA[0], AGORA[1] + 30.5, za + 5.4), M['marble'])
    # quays along the harbour front
    bm = bmesh.new()
    for k in range(60):
        a = math.pi * (0.08 + 0.84 * k / 59)
        x = HCX + math.cos(a) * (HA + 2) * -1
        y = HCY + math.sin(a) * (HB + 2)
        add_box(bm, (x, y, WATER_Z + 0.4), (18, 18, 3.0), (0, 0, -a))
    W.bm_to_obj('Quays', bm, M['stone'])
    # moles at the harbour mouth
    W.box('MoleW', (130, 12, 4), (-600, -1000, WATER_Z), M['stone'])
    W.box('MoleE', (110, 12, 4), (210, -1010, WATER_Z), M['stone'])
    # temple of Ares on the hill (Ionic, small)
    zt = hz(*ARES)
    W.box('AresPodium', (20, 34, 3), (ARES[0], ARES[1], zt), M['marble_block'])
    sc_ = W.lathe('AresCol', [(0.45, 0), (0.38, 7.0), (0.55, 7.3), (0.0, 7.35)], segs=12, mat=M['marble'])
    W.hide_template(sc_)
    for i in range(6):
        for j in range(11):
            if i in (0, 5) or j in (0, 10):
                W.instance(sc_, (ARES[0] - 7.5 + i * 3, ARES[1] - 15 + j * 3, zt + 1.5), (0, 0, 0), 1.0, city)
    W.box('AresCella', (11, 22, 7.3), (ARES[0], ARES[1], zt + 1.5 + 3.65), M['white'])
    W.box('AresEnt', (17, 32, 1.2), (ARES[0], ARES[1], zt + 1.5 + 7.35 + 0.6), M['marble'])
    g = W.prism_x('AresRoof', 32.5, 17.5, 2.6, (ARES[0], ARES[1], zt + 1.5 + 7.95), M['tile'])
    g.rotation_euler = (0, 0, math.pi / 2)


def build_walls(M):
    """Mausolus's city wall (c. 360s BCE): ashlar curtain with square towers following the ridge crest
    in a great arc behind the theatre-shaped town (the Myndos gate lies to the WNW)."""
    bm = bmesh.new()
    prev = None
    nseg = 140
    for k in range(nseg + 1):
        a = math.radians(-12 + 204 * k / nseg)
        x = HCX + math.cos(a) * 1520; y = HCY + math.sin(a) * 1520 / 1.1 + 120
        z = float(hz(x, y))
        if inland(x, y) < 15:
            prev = None
            continue
        if prev is not None:
            px, py, pz = prev
            mx, my = (x + px) / 2, (y + py) / 2
            L = math.hypot(x - px, y - py)
            zb = min(z, pz) - 2.0
            add_box(bm, (mx, my, zb + (max(z, pz) - zb + 8.0) / 2), (L + 0.5, 3.2, max(z, pz) - zb + 8.0),
                    (0, 0, math.atan2(y - py, x - px)))
            if k % 3 == 0:
                add_box(bm, (x, y, z + 3.0), (8.5, 8.5, 16.0), (0, 0, math.atan2(y - py, x - px)))
        prev = (x, y, z)
    W.bm_to_obj('CityWall', bm, M['stone'])


def build_palace(M):
    x0, y0 = PALACE
    z0 = hz(x0, y0)
    W.box('PalaceTerrace', (150, 120, 10), (x0, y0, z0 - 3.5), M['tuff'])
    zt = z0 + 1.5
    bm = bmesh.new(); bmr = bmesh.new()
    for (dx, dy, sx, sy, h) in [(-30, 20, 60, 14, 9), (-30, -20, 60, 14, 9), (-55, 0, 12, 26, 9), (20, 0, 30, 50, 12),
                                (45, 35, 20, 16, 7), (45, -38, 22, 14, 7)]:
        add_box(bm, (x0 + dx, y0 + dy, zt + h / 2 - 2), (sx, sy, h + 4))
        hip_roof(bmr, x0 + dx, y0 + dy, sx, sy, zt + h - 0.0, min(sx, sy) * 0.22)
    W.bm_to_obj('PalaceWalls', bm, M['white'])
    W.bm_to_obj('PalaceRoofs', bmr, M['tile'])
    sc_ = W.lathe('PalCol', [(0.35, 0), (0.3, 5.5), (0.45, 5.75), (0, 5.8)], segs=12, mat=M['marble'])
    W.hide_template(sc_)
    for k in range(12):
        W.instance(sc_, (x0 - 58 + k * 5, y0 + 10.0, zt), (0, 0, 0), 1.0)
        W.instance(sc_, (x0 - 58 + k * 5, y0 - 10.0, zt), (0, 0, 0), 1.0)
    # sea wall of the palace
    W.box('PalaceSeaWall', (160, 3, 12), (x0, y0 - 62, z0 - 4), M['tuff'])


def build_salmakis(M):
    x0, y0 = SALMAKIS
    z0 = hz(x0, y0)
    W.box('SalmakisTerrace', (34, 24, 6), (x0, y0, z0 - 2.6), M['stone'])
    W.box('AphroditeTemple', (9, 15, 5.5), (x0 - 6, y0 + 3, z0 + 3.1), M['white'])
    g = W.prism_x('AphroditeRoof', 16, 10, 1.6, (x0 - 6, y0 + 3, z0 + 5.85), M['tile'])
    g.rotation_euler = (0, 0, math.pi / 2)
    W.box('SpringBasin', (8, 4, 0.8), (x0 + 8, y0 - 6, z0 + 0.6), M['marble'])
    W.box('SpringWater', (7.4, 3.4, 0.1), (x0 + 8, y0 - 6, z0 + 0.95), M['water'])


def build_boats(M):
    boats = W.coll('Boats')
    rnd = random.Random(41)
    mats = dict(wood=M['wood'], sail=M['sail'], rope=M['rope'])
    hull_dark = dict(wood=M['wood_dark'], sail=M['sail'], rope=M['rope'])
    out = []
    # galleys (triremes) drawn up / rowing in the harbour
    for i, (x, y, r, moving) in enumerate([(-260, -700, 0.6, True), (-60, -560, 3.3, False), (-330, -560, 2.7, False),
                                           (40, -880, 1.7, True), (-420, -1150, 1.2, True)]):
        b = W.make_boat('Galley%d' % i, 'galley', rnd.uniform(32, 37), mats=hull_dark, sail=(i % 2 == 1), oars=22)
        b.location = (x, y, WATER_Z); b.rotation_euler = (0, 0, r)
        if moving:
            b.keyframe_insert('location', frame=1)
            b.location = (x + math.cos(r) * 2.2 * 60, y + math.sin(r) * 2.2 * 60, WATER_Z)
            b.keyframe_insert('location', frame=1441)
            W._linear_fcurves(b)
        out.append(b)
    # round-hulled merchantmen
    for i, (x, y, r, moving) in enumerate([(-180, -330, 0.1, False), (-280, -340, -0.2, False), (-20, -400, 3.0, False),
                                           (-430, -470, 0.9, False), (-150, -900, 1.4, True), (260, -1300, 2.2, True),
                                           (-700, -1350, 0.3, True), (-30, -1700, 1.9, True), (-900, -2200, 0.6, True)]):
        b = W.make_boat('Merchant%d' % i, 'merchant', rnd.uniform(14, 20), mats=mats, sail=moving or i % 3 == 0,
                        cargo='#B07040' if not moving else None)
        b.location = (x, y, WATER_Z); b.rotation_euler = (0, 0, r)
        if moving:
            b.keyframe_insert('location', frame=1)
            b.location = (x + math.cos(r) * 1.5 * 60, y + math.sin(r) * 1.5 * 60, WATER_Z)
            b.keyframe_insert('location', frame=1441)
            W._linear_fcurves(b)
        out.append(b)
    # small fishing boats
    for i in range(14):
        b = W.make_boat('Skiff%d' % i, 'merchant', rnd.uniform(5, 7), mats=mats, sail=False)
        a = rnd.uniform(0.3, 2.8)
        b.location = (HCX - math.cos(a) * rnd.uniform(200, 400), HCY + math.sin(a) * rnd.uniform(150, 360), WATER_Z)
        b.rotation_euler = (0, 0, rnd.uniform(0, 6.3))
    return out


# ----------------------------------------------------------------------------
# vegetation & people
# ----------------------------------------------------------------------------

def flora_templates(M):
    bark, olive_l, pine_l, cyp_l, fig_l, olea_l, maq_l = (M['bark'], M['olive_leaf'], M['pine_leaf'], M['cyp_leaf'],
                                                          M['fig_leaf'], M['olea_leaf'], M['maquis_leaf'])
    olive = [W.make_tree('Olive%d' % i, height=random.uniform(4.5, 6), crown_r=3.0, kind='olive', seed=60 + i, mats=(bark, olive_l),
                         card_density=0.6) for i in range(3)]
    cypress = [W.make_tree('Cypress%d' % i, height=random.uniform(13, 17), crown_r=1.6, kind='cypress', seed=70 + i, mats=(bark, cyp_l))
               for i in range(2)]
    spine = [W.make_tree('StonePine%d' % i, height=random.uniform(12, 15), crown_r=6.0, kind='stone_pine', seed=80 + i, mats=(bark, pine_l),
                         trunk_r=0.35) for i in range(2)]
    tpine = [W.make_tree('BrutiaPine%d' % i, height=random.uniform(11, 14), crown_r=3.6, kind='pine', seed=85 + i, mats=(bark, pine_l),
                         card_density=0.5) for i in range(2)]
    fig = [W.make_tree('Fig%d' % i, height=4.5, crown_r=3.0, kind='broadleaf', seed=90 + i, mats=(bark, fig_l), clumps=10,
                       crown='lobed', leaf_shape='lobed') for i in range(2)]
    olea = [W.make_tree('Oleander%d' % i, height=2.6, crown_r=1.6, kind='multistem', seed=95 + i, mats=(bark, olea_l, M['olea_bloom']),
                        bloom='#E08AA8', trunk_r=0.06) for i in range(2)]
    # maquis: patch templates, each a thicket of 7-10 low shrubs (kermes oak, lentisk), no leaf cards (far only)
    shrubs = [W.make_tree('MaqShrub%d' % i, height=random.uniform(1.1, 1.8), crown_r=random.uniform(0.9, 1.4), kind='multistem',
                          seed=98 + i, mats=(bark, maq_l), trunk_r=0.05, cards=False) for i in range(3)]
    maq = []
    rp = random.Random(7)
    for k in range(4):
        parts = []
        for i in range(rp.randint(7, 10)):
            a = rp.uniform(0, 6.283); r = rp.uniform(0, 6.0)
            o = W.instance(shrubs[i % 3], (math.cos(a) * r, math.sin(a) * r, -0.1), (0, 0, rp.uniform(0, 6.3)), rp.uniform(0.7, 1.5))
            parts.append(o)
        maq.append(W.join(parts, 'MaquisPatch%d' % k))
    # r5: near patches (inside NEAR_R) with leaf cards, so the shrubs by the avenue are not smooth boulders
    shrubs_c = [W.make_tree('MaqShrubC%d' % i, height=random.uniform(1.1, 1.8), crown_r=random.uniform(0.9, 1.4),
                            kind='multistem', seed=298 + i, mats=(bark, maq_l), trunk_r=0.05, card_density=0.7)
                for i in range(2)]
    maq_near = []
    for k in range(2):
        parts = []
        for i in range(rp.randint(6, 9)):
            a = rp.uniform(0, 6.283); r = rp.uniform(0, 5.0)
            parts.append(W.instance(shrubs_c[i % 2], (math.cos(a) * r, math.sin(a) * r, -0.1), (0, 0, rp.uniform(0, 6.3)),
                                    rp.uniform(0.7, 1.4)))
        maq_near.append(W.join(parts, 'MaquisNear%d' % k))
    maq_near += shrubs_c
    # far templates (city / hill samples, mostly 300 m - 2 km away): toolkit far_lod crowns (one solid irregular
    # leaf mass on a short bole), scaled so a crown stays >= 3 px wide at 1 km with a 35 mm lens. Far cypresses
    # are dark flames >= 0.8 m in radius with no visible trunk.
    ls = lambda R: W.lod_crown_scale(R, 1000.0, 35.0)
    olive_far = [W.make_tree('OliveFar%d' % i, height=random.uniform(4.5, 6), crown_r=3.0, kind='olive', seed=160 + i,
                             mats=(bark, olive_l), far_lod=True, lod_scale=ls(3.0)) for i in range(2)]
    tpine_far = [W.make_tree('BrutiaPineFar%d' % i, height=random.uniform(11, 14), crown_r=3.6, kind='pine', seed=185 + i,
                             mats=(bark, pine_l), far_lod=True, lod_scale=ls(3.6)) for i in range(2)]
    spine_far = [W.make_tree('StonePineFar', height=13, crown_r=6.0, kind='stone_pine', seed=180, mats=(bark, pine_l),
                             trunk_r=0.35, far_lod=True, lod_scale=ls(6.0))]
    cyp_far = [W.make_tree('CypressFar%d' % i, height=random.uniform(13, 17), crown_r=1.6, kind='cypress', seed=170 + i,
                           mats=(bark, M['cyp_far']), far_lod=True, lod_scale=max(1.3, ls(1.6))) for i in range(2)]
    # r5: mid-distance olives (city gardens and groves within NEAR_R of the tomb, seen at 100-450 m in shots
    # 2-7): full card trees with the lobed crown instead of far_lod eggs
    olive_mid = [W.make_tree('OliveMid%d' % i, height=random.uniform(4.5, 6), crown_r=3.0, kind='olive', seed=260 + i,
                             mats=(bark, olive_l), crown='lobed', card_density=1.0) for i in range(3)]
    # hero stone pines just outside the precinct (shots 2, 3): fuller needle pads
    spine_hero = [W.make_tree('StonePineHero', height=13.5, crown_r=6.0, kind='stone_pine', seed=81, mats=(bark, pine_l),
                              trunk_r=0.35, tuft_scale=1.7, max_cards=12000)]
    # garden trees: pomegranate (red fruit in September) and tamarisk for the shore
    pomeg = [W.make_tree('Pomegranate%d' % i, height=3.2, crown_r=1.8, kind='multistem', seed=190 + i,
                         mats=(bark, fig_l, M['pomeg_fruit']), bloom='#B8321E', trunk_r=0.07, card_density=1.0,
                         crown='lobed') for i in range(2)]
    tamar = [W.make_tree('Tamarisk%d' % i, height=random.uniform(4, 5.5), crown_r=2.4, kind='tamarisk', seed=195 + i,
                         mats=(bark, M['tamarisk_leaf']), far_lod=True, lod_scale=1.3) for i in range(2)]
    # r5: never a clean ellipsoid - a 0.3 R noise displacement of every far crown (above the bole)
    for o in olive_far + tpine_far + spine_far + tamar:
        _rough_far_crown(o)
    for o in (olive + cypress + spine + tpine + fig + olea + maq + shrubs + olive_far + tpine_far + spine_far + pomeg + tamar
              + cyp_far + spine_hero + olive_mid + maq_near):
        W.hide_template(o)
    return (olive, cypress, spine, tpine, fig, olea, maq, olive_far, tpine_far, spine_far, pomeg, tamar, cyp_far, spine_hero,
            olive_mid, maq_near[:2])


NEAR_R = 450.0      # m from the tomb: inside it the city / hill / grove trees are full card templates, never far_lod


def _rough_far_crown(ob, amp=0.3, seed=0):
    """Displace the crown vertices of a far_lod tree template along their normals by up to amp x the
    crown radius (two-octave noise), so the solid crown is never a clean ellipsoid."""
    from mathutils import noise
    me = ob.data
    zs = [v.co.z for v in me.vertices]
    if not zs:
        return
    z0, z1 = min(zs), max(zs)
    xs = [abs(v.co.x) for v in me.vertices]
    R = max(0.3, max(xs))
    zc = z0 + 0.3 * (z1 - z0)
    off = Vector((seed * 7.1 + 3.3, 1.7, 0.4))
    for v in me.vertices:
        if v.co.z < zc:
            continue
        p = v.co / R * 1.6 + off
        n = noise.noise(p) + 0.5 * noise.noise(p * 2.3)
        v.co += v.normal * amp * R * n
    me.update()


def build_flora(M, T):
    (olive, cypress, spine, tpine, fig, olea, maq, olive_far, tpine_far, spine_far, pomeg, tamar, cyp_far, spine_hero,
     olive_mid, maq_near) = T
    veg = W.coll('Vegetation')

    rs = np.random.default_rng(12)
    def sample(n, x0, x1, y0, y1, ok):
        X = rs.uniform(x0, x1, n * 4); Y = rs.uniform(y0, y1, n * 4)
        D = _inland(X, Y)
        m = ok(X, Y, D)
        X, Y = X[m], Y[m]
        m = ~on_roof(X, Y)
        X, Y = X[m][:n], Y[m][:n]
        res = []
        for x, y in zip(X, Y):
            if not in_reserved(x, y):
                res.append((x, y))
        if not res:
            return res
        A = np.array(res)
        Z = height_fn(A[:, 0], A[:, 1])
        return [(float(a), float(b), float(c)) for (a, b), c in zip(res, Z)]
    near_sub = {}
    def place(templates, pts, scale, seed, near=None):
        """near: templates used instead inside NEAR_R of the tomb (r5: no far_lod crowns at 100-450 m)."""
        rnd = random.Random(seed)
        for (x, y, z) in pts:
            tl = near if (near and x * x + y * y < NEAR_R ** 2) else templates
            W.instance(rnd.choice(tl), (x, y, z - 0.15), (0, 0, rnd.uniform(0, 6.283)), rnd.uniform(*scale), veg)
    city_ok = lambda X, Y, D: (D > 10) & (D < 900)
    hill_ok = lambda X, Y, D: (D > 40) & (np.hypot(X - HCX, (Y - HCY) * 1.1) > 850)
    place(olive_far * 3 + fig + cyp_far + pomeg, sample(2200, -1300, 1000, -1100, 900, city_ok), (0.8, 1.2), 3,
          near=olive_mid * 3 + fig + cypress + pomeg)
    # olive groves on the slopes outside the town, planted in rows along the contours
    groves = sample(60, -1800, 1600, -1300, 1500, hill_ok)
    rnd = random.Random(41)
    pts = []
    for (gx_, gy_, _) in groves:
        e = 2.0
        dzx = (hz(gx_ + e, gy_) - hz(gx_ - e, gy_)) / (2 * e); dzy = (hz(gx_, gy_ + e) - hz(gx_, gy_ - e)) / (2 * e)
        g = math.hypot(dzx, dzy) + 1e-6
        nx_, ny_ = dzx / g, dzy / g                 # uphill
        tx, ty = -ny_, nx_                          # along the contour
        rows, per = rnd.randint(4, 8), rnd.randint(7, 14)
        for r_ in range(rows):
            for c_ in range(per):
                if rnd.random() < 0.08:
                    continue
                u = (c_ - per / 2) * 8.0 + rnd.uniform(-0.8, 0.8); v = (r_ - rows / 2) * 9.0 + rnd.uniform(-0.8, 0.8)
                pts.append((gx_ + tx * u + nx_ * v, gy_ + ty * u + ny_ * v))
    if pts:
        A = np.array(pts)
        D = _inland(A[:, 0], A[:, 1])
        keep = (D > 30) & ~on_roof(A[:, 0], A[:, 1])
        A = A[keep]
        Z = height_fn(A[:, 0], A[:, 1])
        place(olive_far, [(float(a), float(b), float(c)) for (a, b), c in zip(A, Z) if not in_reserved(a, b)], (0.9, 1.2), 4,
              near=olive_mid)
    # hill trees: r5 - clustered (30 % of the samples become clumps of 2-4 trees within ~6 m, the samples
    # themselves bunched by a 25 m Gaussian around fewer centres) instead of an even one-per-40 m scatter
    hp = sample(2400, -2600, 2400, -1500, 2600, hill_ok)
    rc = random.Random(55)
    hpts = []
    for (x, y, z) in hp:
        cx_, cy_ = x + rc.gauss(0, 25.0), y + rc.gauss(0, 25.0)
        hpts.append((cx_, cy_))
        if rc.random() < 0.3:
            for _ in range(rc.randint(1, 3)):
                hpts.append((cx_ + rc.gauss(0, 3.5), cy_ + rc.gauss(0, 3.5)))
    A = np.array(hpts)
    D = _inland(A[:, 0], A[:, 1])
    keep = hill_ok(A[:, 0], A[:, 1], D) & ~on_roof(A[:, 0], A[:, 1])
    A = A[keep]; Z = height_fn(A[:, 0], A[:, 1])
    place(spine_far + tpine_far * 3 + cyp_far, [(float(a), float(b), float(c)) for (a, b), c in zip(A, Z)
                                                if not in_reserved(a, b)], (0.9, 1.3), 5, near=spine + tpine * 3 + cypress)
    # maquis thickets (each instance is a patch of 7-10 shrubs): clustered on the hillsides
    C = sample(900, -2600, 2400, -1500, 2600, lambda X, Y, D: D > 25)
    mp = []
    for (cx, cy, _) in C:
        for i in range(rnd.randint(4, 12)):
            mp.append((cx + rnd.gauss(0, 22), cy + rnd.gauss(0, 22)))
    A = np.array(mp)
    keep = (_inland(A[:, 0], A[:, 1]) > 20) & ~on_roof(A[:, 0], A[:, 1])
    A = A[keep]
    Z = height_fn(A[:, 0], A[:, 1])
    place(maq, [(float(a), float(b), float(c)) for (a, b), c in zip(A, Z) if not in_reserved(a, b)], (0.9, 1.5), 6,
          near=maq_near)
    # precinct: cypress rows inside the north and west walls, a few stone pines outside
    for k in range(12):
        x = PRE_X0 + 12 + k * 19
        if abs(x - 80) < 8:         # leave a gap where the shot-5 orbit ends (camera at (80, 52, 17))
            continue
        W.instance(cypress[k % 2], (x, PRE_Y1 - 4, 0), (0, 0, k), 1.0, veg)
    for k in range(4):
        W.instance(cypress[k % 2], (PRE_X0 + 4, PRE_Y0 + 15 + k * 22, 0), (0, 0, k), 1.0, veg)
    for (x, y) in [(PRE_X1 + 30, PROP_Y + 30), (PRE_X1 + 62, PROP_Y + 26), (PRE_X1 + 60, PROP_Y + 4), (-60, -78), (190, 70)]:
        W.instance(spine_hero[0], (x, y, hz(x, y) - 0.2), (0, 0, x), 1.0, veg)
    # Salmakis: oleanders and figs by the spring
    sx, sy = SALMAKIS
    for k in range(14):
        a = k * 0.45; r = 12 + (k % 4) * 4
        x, y = sx + 8 + math.cos(a) * r, sy - 6 + math.sin(a) * r * 0.6
        W.instance(olea[k % 2] if k % 3 else fig[0], (x, y, hz(x, y) - 0.1), (0, 0, k), 1.0, veg)
    # house gardens: clusters of fig, pomegranate and olive in courtyard-sized gaps between houses
    G = sample(260, -900, 700, -800, 600, lambda X, Y, D: (D > 12) & (D < 700))
    gp = []
    for (cx, cy, _) in G:
        for i in range(rnd.randint(3, 6)):
            gp.append((cx + rnd.gauss(0, 5), cy + rnd.gauss(0, 5)))
    A = np.array(gp)
    keep = ~on_roof(A[:, 0], A[:, 1]) & (_inland(A[:, 0], A[:, 1]) > 8)
    A = A[keep]; Z = height_fn(A[:, 0], A[:, 1])
    place(pomeg * 2 + fig + olive, [(float(a), float(b), float(c)) for (a, b), c in zip(A, Z) if not in_reserved(a, b)], (0.8, 1.15), 8)
    # harbour edge: a fringe of tamarisk and oleander along the shore, 3-15 m inland
    X = rs.uniform(-1500, 1300, 30000); Y = rs.uniform(-1500, 300, 30000)
    D = _inland(X, Y)
    m = (D > 3) & (D < 15)
    X, Y = X[m], Y[m]
    m = ~on_roof(X, Y); X, Y = X[m][:700], Y[m][:700]
    pts = [(x, y) for x, y in zip(X, Y) if not in_reserved(x, y)]
    if pts:
        A = np.array(pts); Z = height_fn(A[:, 0], A[:, 1])
        place(tamar * 2 + olea, [(float(a), float(b), float(c)) for (a, b), c in zip(A, Z)], (0.8, 1.2), 9)
    # ground cover: dry September grass, thyme and halfa tufts on the avenue verges and the open ground
    # below the shot-7 hill camera (not on roofs, not on the precinct pavement)
    def verge(r):
        for _ in range(30):
            x = r.uniform(-250, 320)
            y = AVE_Y + (r.uniform(-14, -5) if r.random() < 0.65 else r.uniform(5, 9.5))
            if y > PRE_Y0 - 0.8 and PRE_X0 - 2 < x < PRE_X1 + 2:
                continue
            return x, y
        return 40000, 40000
    def hill7(r):
        return r.uniform(-230, -60), r.uniform(-190, -75)
    roof_avoid = lambda x, y: bool(on_roof(np.array([x]), np.array([y]))[0]) or (PRE_X0 - 1 < x < PRE_X1 + 1 and PRE_Y0 - 0.5 < y < PRE_Y1 + 1)
    W.scatter_herbs(1400, verge, height_fn, seed=31, collection=veg, mode='cluster', cluster_sigma=4.0,
                    avoid_fn=roof_avoid, kinds=('tuft', 'dry', 'dry', 'halfa', 'herb'), name='VergeHerb')
    W.scatter_herbs(900, hill7, height_fn, seed=32, collection=veg, mode='cluster', cluster_sigma=6.0,
                    avoid_fn=roof_avoid, kinds=('dry', 'dry', 'herb', 'tuft'), name='HillHerb')
    # tamarisk/oleander along the avenue
    for k in range(30):
        x = -380 + k * 26 + random.uniform(-3, 3)
        if PRE_X0 - 5 < x < PRE_X1 + 40 or 165 < x < 215:    # (165-215: clear of the shot-2 camera path)
            continue
        W.instance(olive[k % 3], (x, AVE_Y - 7, hz(x, AVE_Y - 7)), (0, 0, k), 0.9, veg)


def kyrbasia(p, s, col, mc):
    """Soft felt Persian cap (kyrbasia/bashlyk): a low rounded crown about 0.14 s above the head band whose
    top flops forward ~30 deg, with cheek flaps down to the jaw and a neck flap. Parented to the figure root."""
    hz = 1.6 * s
    bm = bmesh.new()
    rings = []
    prof = [(0.03, 0.108), (0.08, 0.11), (0.12, 0.1), (0.155, 0.08), (0.18, 0.052), (0.195, 0.022)]
    for zz, rr in prof:
        f = max(0.0, (zz - 0.08) / 0.115)                 # bend the upper crown forward (-Y) by up to 30 deg
        dy = -math.sin(math.radians(30)) * f * 0.09; dz = -(1 - math.cos(math.radians(30))) * f * 0.09
        rings.append([bm.verts.new((rr * math.cos(2 * math.pi * k / 16) * s,
                                    (0.012 + dy + rr * 1.05 * math.sin(2 * math.pi * k / 16)) * s, hz + (zz + dz) * s))
                      for k in range(16)])
    for a, b in zip(rings, rings[1:]):
        for k in range(16):
            bm.faces.new((a[k], a[(k + 1) % 16], b[(k + 1) % 16], b[k]))
    bm.faces.new(list(reversed(rings[-1])))
    for side in (-1, 1):       # cheek flaps to the jaw
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((side * 0.1 * s, -0.01 * s, hz - 0.05 * s)) @
                              Matrix.Rotation(side * 0.08, 4, 'Y') @ Matrix.Diagonal((0.016 * s, 0.07 * s, 0.16 * s, 1)))
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0.1 * s, hz - 0.04 * s)) @
                          Matrix.Rotation(-0.15, 4, 'X') @ Matrix.Diagonal((0.17 * s, 0.016 * s, 0.17 * s, 1)))
    key = ('kyrbasia', col)
    if key not in mc:
        mc[key] = W.mat('Kyrbasia_' + col, col, 0.9, var=0.08, var_scale=20)
    ob = W.bm_to_obj(p.name + '_kyrbasia', bm, mc[key], smooth=True)
    ob.parent = p
    return ob


def build_people(M):
    people = W.coll('People')
    mc = {}
    skins = ['#B07D5A', '#C08A64', '#9A6A48', '#A87650', '#B8855F']
    # about 2/3 undyed or earth-toned wool and linen, 1/3 muted dyes (madder, weld, woad)
    dyes = ['#8E3E32', '#BE9A56', '#3E5878', '#D9CFBF', '#D9CFBF', '#E6DECC', '#CFC4AE', '#8A7A62', '#B5A88E']
    rnd = random.Random(55)
    def person(name, seed, kind=None):
        r = random.Random(seed)
        kind = kind or r.choice(['man', 'man', 'woman', 'woman', 'persian', 'mourner'])
        common = dict(skin=r.choice(skins), mats_cache=mc, collection=people, seed=seed, sandals=r.random() < 0.7)
        if kind == 'woman':
            return W.make_person(name, r.uniform(1.52, 1.62), garment='chiton', cloth=r.choice(dyes), female=True,
                                 head_shawl=None, hair='#2A1E16', **common)   # r7: no toolkit head_shawl bell
        if kind == 'persian':
            h = r.uniform(1.66, 1.76)
            pp = W.make_person(name, h, garment='robe', cloth=r.choice(['#5B2A4E', '#3B5B8C', '#7E3A30']),
                               headgear=None, beard=True, belt_color='#B08A48', hair='#1E1610', **common)
            kyrbasia(pp, h / 1.7, r.choice(['#8A7458', '#6A5446']), mc)
            return pp
        if kind == 'mourner':   # dark himation drawn round the body; only some draw a shawl over the head
            fem = r.random() < 0.6
            return W.make_person(name, r.uniform(1.55, 1.7), garment='chiton', cloth=r.choice(['#6A5E50', '#5A5046', '#7A6C5A']),
                                 cloth2=(r.choice(['#3A332C', '#2F2A25', '#453B32']) if r.random() < 0.25 else
                                         r.choice(['#8E3E32', '#BE9A56', '#3E5878', '#D9CFBF', '#E6DECC'])),
                                 head_shawl=None, female=fem, beard=not fem,   # r7: <= 25 % dark mantles, no bell
                                 hair='#2A1E16', hair_style=None if fem else 'greek_short', **common)
        g = r.choice(['chiton', 'tunic', 'exomis', 'himation'])
        return W.make_person(name, r.uniform(1.62, 1.75), garment=g, cloth=r.choice(dyes),
                             cloth2=r.choice(dyes) if g == 'chiton' and r.random() < 0.3 else None,
                             beard=r.random() < 0.8, hair='#241A12', hair_style=r.choice(['greek_short', 'cropped', None]),
                             headgear=r.choice([None, None, None, 'petasos', 'pilos']), headgear_color='#8A7458', **common)
    # walkers in the precinct (shot 3) heading from the propylon toward the tomb
    for i in range(14):
        x0 = PRE_X1 - 6 - rnd.uniform(0, 30); y0 = PROP_Y + rnd.uniform(-6, 8)
        x1 = 22 + rnd.uniform(0, 8); y1 = rnd.uniform(-22, -14)
        p = person('Visitor%d' % i, 900 + i)
        W.walk(p, [(x0, y0, 0.0), (x1, y1, 0.0)], speed=rnd.uniform(0.9, 1.25), knee=True, arm_deg=17)
    # walkers along the avenue (shot 2)
    for i in range(16):
        d = 1 if i % 2 else -1
        x0 = rnd.uniform(-120, 300); y0 = AVE_Y + rnd.uniform(-4, 4)
        p = person('AveWalker%d' % i, 950 + i)
        z0 = hz(x0, y0); z1 = hz(x0 + d * 30, y0)
        W.walk(p, [(x0, y0, z0), (x0 + d * 30, y0, z1)], speed=rnd.uniform(1.0, 1.3), knee=True, arm_deg=17)
    # shot 2 (avenue, shot-local frames 1-216): foreground walkers ahead of the camera, most heading west
    # toward the propylon with it, a few coming the other way; shot-local timing (walk starts at frame 1)
    for i in range(10):
        west = i % 4 != 3 or i < 6     # r6: no near walker comes toward (and through) the lens
        x0 = rnd.uniform(184, 195) if i < 6 else rnd.uniform(140, 175)   # r6: six within 14-25 m of the moved camera
        y0 = AVE_Y + (rnd.uniform(1.5, 4.0) if i < 6 else rnd.uniform(-4.0, 3.0))   # r6: north of the camera line
        x1 = x0 + (-22 if west else 22)
        p = person('AveFront%d' % i, 1300 + i)
        W.walk(p, [(x0, y0, float(hz(x0, y0))), (x1, y0, float(hz(x1, y0)))], speed=rnd.uniform(1.0, 1.3), knee=True,
               arm_deg=17)
    # a herd of black goats with a few fat-tailed sheep and a herder on the verge below the avenue (shot 2)
    # r5: moved onto the verge just ahead of the shot-2 camera, so the nearest animals are 3-6 m from the lens
    # r6: moved back to 12-18 m from the lens (at 3-6 m the toolkit goats read as toys)
    W.make_flock('AveFlock', (186.0, -57.0), n_sheep=3, n_goats=8, radius=4.0, height_fn=height_fn, collection=people,
                 seed=22, frames=(1, 9 * 24), goat_coats=('black', 'black', 'black', 'brown', 'pied'), heading=3.0)
    W.make_flock('AveFlock2', (138.0, -67.0), n_sheep=2, n_goats=6, radius=4.0, height_fn=height_fn, collection=people,
                 seed=21, frames=(1, 9 * 24), goat_coats=('black', 'black', 'brown', 'pied'), heading=3.0, herder=False)
    # two walkers (a man and a veiled woman) on the verge 4-6 m ahead of the shot-2 camera, walking WSW (az 250)
    # a little faster than it moves, so they drift from 70 % of the frame width out of its left edge at ~6.5 s
    for i, (x0, y0, cl) in enumerate(((204.3, -57.3, '#7A5A3A'), (204.8, -56.5, '#9A8462'))):
        # r6: he wears a himation (cloth2) over the chiton; she a sleeved long dress (forearms covered to the
        # wrist) with a mantle. The toolkit head_shawl is a bell with a hard cut at the shoulders (tested: it
        # still read as a hooded tube at 5 m), so she goes bareheaded with her hair gathered at the back
        p = W.make_person('AveCross%d' % i, 1.72 - 0.08 * i, garment=('robe' if i else 'chiton'),
                          cloth=('#8C7A5E' if i else '#D8CCB0'), cloth2=('#6E6250' if i else cl), female=(i == 1),
                          skin='#9A6A48', head_shawl=None, beard=(i == 0), hair='#241A12',
                          sandals=True, seed=4100 + i)
        x1, y1 = x0 - 12.3, y0 - 4.5
        W.walk(p, [(x0, y0, hz(x0, y0)), (x1, y1, hz(x1, y1))], speed=1.45, knee=True, arm_deg=19)
    # static crowds: precinct court, propylon stair, agora, quays
    stat = []
    for i in range(14):
        p = person('StatP%d' % i, 1000 + i)
        W.set_pose(p, ['arms_down', 'arm_forward', 'hand_on_hip', 'greet', 'arms_down', 'arm_forward', 'raised'][i % 7], 'L')
        stat.append(W.bake_person(p, 'StatBaked%d' % i))
    for b in stat:
        W.hide_template(b)
    def put(x, y, z=None):
        W.instance(rnd.choice(stat), (x, y, hz(x, y) if z is None else z), (0, 0, rnd.uniform(0, 6.3)), 1.0, people)
    for i in range(40):
        put(rnd.uniform(-40, 120), rnd.uniform(-45, 50), 0.0)
    for i in range(30):   # mourners gathered near the west altar
        put(-32 + rnd.uniform(-12, -3), rnd.uniform(-8, 8), 0.0)
    for i in range(80):
        put(AGORA[0] + rnd.uniform(-50, 50), AGORA[1] + rnd.uniform(-30, 25))
    for i in range(60):
        put(rnd.uniform(-650, 300), AVE_Y + rnd.uniform(-4, 4))
    for i in range(14):
        put(PRE_X1 + rnd.uniform(14, 35), PROP_Y + rnd.uniform(-20, 12))
    # birds (shot-local timing): gulls crossing in front of the harbour camera (shot 1), swallows
    # circling the tomb through the orbit (shot 5), a few gulls high over the quays for the wides
    W.flock('gull', 7, (-300, -1040, 100), heading=10, mode='loose', frames=8 * 24, seed=3, collection=people)
    W.flock('gull', 5, (-120, -700, 60), heading=170, mode='loose', frames=8 * 24, seed=4, collection=people)
    W.flock('swallow', 9, (6, -8, 34), mode='circle', radius=24, frames=7 * 24, seed=5, collection=people)
    W.flock('swallow', 6, (20, -30, 26), heading=60, mode='loose', frames=7 * 24, seed=6, collection=people)


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------

_RBASE = {}


def light(kind='day', exposure=0.0, fog=None, sky_bg=None, sun_intensity=0.25, frieze=False, shift=None, fill=0.0):
    """Per-shot light: kind day|dusk, view exposure, fog=(dist, maxf) override, sky background strength,
    and the sky node's sun-disc intensity (raised only for the quadriga silhouette)."""
    def f():
        (day_light if kind == 'day' else dusk_light)(fog)
        if sky_bg is not None:
            W.S['sky_bg'].inputs['Strength'].default_value = sky_bg
        sn = W.S['sky_node']
        if hasattr(sn, 'sun_intensity'):
            sn.sun_intensity = sun_intensity
        bpy.context.scene.view_settings.exposure = exposure
        if shift:                      # (shot name, shift_y): rising-front lens instead of tilting up
            cam = bpy.data.objects.get('Cam_' + shift[0])
            if cam is not None:
                cam.data.shift_y = shift[1]
        fl = bpy.data.objects.get('QuadFill')
        if fl is not None:             # soft fill from the camera side for the backlit quadriga (shot 6 only)
            fl.data.energy = fill
        cy = bpy.context.scene.cycles
        if 'base' not in _RBASE:     # quality defaults, captured once (before any shot changes them)
            _RBASE['base'] = (cy.diffuse_bounces, cy.glossy_bounces, cy.adaptive_threshold, cy.samples)
        base = _RBASE['base']
        # shot 4 looks up into the dark pteron: one diffuse bounce, a looser noise threshold and 80 % of the samples
        if frieze:
            cy.diffuse_bounces, cy.glossy_bounces, cy.adaptive_threshold = 1, 1, base[2] * 1.35
            cy.samples = max(8, int(round(base[3] * 0.8)))
        else:
            cy.diffuse_bounces, cy.glossy_bounces, cy.adaptive_threshold, cy.samples = base
    return f


def day_light(fog=None):
    W.set_sun(SUN_ELEV, SUN_AZ, strength=4.6, kelvin=4500)
    W.S['sky_bg'].inputs['Strength'].default_value = 0.13
    d, mx = fog or (6000, 0.7)
    W.set_fog(dist=d, color='#C9D2DA', strength=0.9, maxf=mx, start=250)


def dusk_light(fog=None):
    W.set_sun(5.0, 263.0, strength=3.6, kelvin=3000)
    W.S['sky_bg'].inputs['Strength'].default_value = 0.11
    d, mx = fog or (5000, 0.6)
    W.set_fog(dist=d, color='#D9B48E', strength=0.8, maxf=mx, start=300)


_TOMB = ['Euthynteria', 'PyramidRoof', 'QuadrigaPlinth', 'QHorse0', 'QHorse1', 'QHorse2', 'QHorse3']
SUBJECTS = {'avenue': _TOMB, 'propylon': _TOMB, 'orbit': _TOMB,
            'sunset': ['PyramidRoof', 'QuadrigaPlinth', 'QHorse0', 'QHorse1', 'QHorse2', 'QHorse3', 'QChariot'],
            'quadriga': ['QHorse0', 'QHorse1', 'QHorse2', 'QHorse3', 'QChariot']}
OR_R, OR_Z, OR_T = 95.0, 15.0, 20.0     # shot-5 orbit radius, camera height, target height (24 mm)
OR_OFF = 19.0                           # r6: shot-5 target offset to the camera's right (tomb on the left third)
QFILL = 2500.0                          # shot-6 fill light power (W)


def _orb(ang, r, z):
    a = math.radians(ang)
    return (r * math.cos(a), r * math.sin(a), z)


def _orb_t(ang, off=None):
    """shot-5 orbit target: OR_OFF m to the right of the tomb axis as seen from the camera at angle ang."""
    a = math.radians(ang); off = OR_OFF if off is None else off
    return (-math.sin(a) * off, math.cos(a) * off, OR_T)


def _aim(cam, az, pitch, dist=3000.0):
    a, p = math.radians(az), math.radians(pitch)
    return (cam[0] + dist * math.sin(a) * math.cos(p), cam[1] + dist * math.cos(a) * math.cos(p), cam[2] + dist * math.sin(p))


def add_veins(m, scale=0.3, color='#A8A49C', amount=0.4):
    """Thin meandering grey veins (distorted wave bands) mixed into the marble's base colour (after scene 04)."""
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


def relief_material():
    """Statue marble whose colour is over-painted by the per-vertex 'paint' attribute (rgb, a = weight):
    Egyptian-blue ground, red cloaks/crests, brown hair, bronze-painted weapons."""
    m = add_veins(W.mat('ReliefMarble', '#E6DED0', rough=0.36, spec=0.5, var=0.07, var_scale=4, var_color='#D2C8B5',
                        bump=0.025, bump_scale=22, dirt=0.0), scale=0.7, color='#B0ABA2', amount=0.2)
    nt = m.node_tree; L = nt.links
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'GEOMETRY'; at.attribute_name = 'paint'
    for inp in W._color_inputs(m):
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        if inp.is_linked:
            L.new(inp.links[0].from_socket, mx.inputs['A'])
        else:
            mx.inputs['A'].default_value = tuple(inp.default_value)
        L.new(at.outputs['Color'], mx.inputs['B'])
        L.new(at.outputs['Alpha'], mx.inputs['Factor'])
        L.new(mx.outputs['Result'], inp)
    return m


def maquis_ground_mask(m, color='#4A4F32', z0=15.0, z1=35.0):
    """Dark maquis cover on the hillsides: a two-scale noise mask (~50% coverage) faded in above
    z0..z1 m, mixed over the ground ramp output (after the ValToRGB, before slope rock)."""
    nt = m.node_tree; n = nt.nodes; L = nt.links
    cr = next(x for x in n if x.type == 'VALTORGB')
    outs = [(l.to_node, l.to_socket) for l in list(cr.outputs['Color'].links)]
    tc = next(x for x in n if x.type == 'TEX_COORD')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.012; nz.inputs['Detail'].default_value = 6
    nz.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.55; mr.inputs['From Max'].default_value = 0.49
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    sz = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sz.inputs[0])
    mz = n.new('ShaderNodeMapRange'); mz.inputs['From Min'].default_value = z0; mz.inputs['From Max'].default_value = z1
    L.new(sz.outputs['Z'], mz.inputs['Value'])
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(mr.outputs['Result'], mul.inputs[0]); L.new(mz.outputs['Result'], mul.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(mul.outputs[0], mx.inputs['Factor']); L.new(cr.outputs['Color'], mx.inputs['A'])
    mx.inputs['B'].default_value = W.hexc(color)
    col = mx.outputs['Result']
    # inside the town (below z0, above the shore): trampled earth #A08A68 instead of clean sand, with a
    # sparse (~25 %) mask of dry herbs in small patches
    ml = n.new('ShaderNodeMapRange'); ml.inputs['From Min'].default_value = WATER_Z + 1.5
    ml.inputs['From Max'].default_value = WATER_Z + 3.5
    L.new(sz.outputs['Z'], ml.inputs['Value'])
    # r5: the town is the city polygon (houses within R 1450 of the harbour centre, y scaled 1.1), not a z band,
    # so the open ground between the upper-town houses is trampled earth too
    dxy = n.new('ShaderNodeVectorMath'); dxy.operation = 'MULTIPLY_ADD'
    L.new(tc.outputs['Object'], dxy.inputs[0])
    dxy.inputs[1].default_value = (1.0, 1.1, 0.0); dxy.inputs[2].default_value = (-HCX, -HCY * 1.1, 0.0)
    rl = n.new('ShaderNodeVectorMath'); rl.operation = 'LENGTH'; L.new(dxy.outputs[0], rl.inputs[0])
    cr_ = n.new('ShaderNodeMapRange'); cr_.inputs['From Min'].default_value = 1300.0; cr_.inputs['From Max'].default_value = 1450.0
    cr_.inputs['To Min'].default_value = 1.0; cr_.inputs['To Max'].default_value = 0.0
    L.new(rl.outputs['Value'], cr_.inputs['Value'])
    town = n.new('ShaderNodeMath'); town.operation = 'MULTIPLY'; town.use_clamp = True
    L.new(ml.outputs['Result'], town.inputs[0]); L.new(cr_.outputs['Result'], town.inputs[1])
    tmul = n.new('ShaderNodeMath'); tmul.operation = 'MULTIPLY'; tmul.inputs[1].default_value = 0.9   # r6: 0.75 -> 0.9
    L.new(town.outputs[0], tmul.inputs[0])
    mt = n.new('ShaderNodeMix'); mt.data_type = 'RGBA'
    L.new(tmul.outputs[0], mt.inputs['Factor']); L.new(col, mt.inputs['A'])
    mt.inputs['B'].default_value = W.hexc('#97825F')     # r6: a shade darker trampled earth (verge read as dune sand)
    nh = n.new('ShaderNodeTexNoise'); nh.inputs['Scale'].default_value = 0.15; nh.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nh.inputs['Vector'])
    mh = n.new('ShaderNodeMapRange'); mh.inputs['From Min'].default_value = 0.52; mh.inputs['From Max'].default_value = 0.6
    L.new(nh.outputs['Fac'], mh.inputs['Value'])
    hm = n.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'
    L.new(mh.outputs['Result'], hm.inputs[0]); L.new(town.outputs[0], hm.inputs[1])
    mh2 = n.new('ShaderNodeMix'); mh2.data_type = 'RGBA'
    L.new(hm.outputs[0], mh2.inputs['Factor']); L.new(mt.outputs['Result'], mh2.inputs['A'])
    mh2.inputs['B'].default_value = W.hexc('#8E8650')     # r6: dry-grass patches (~25 %), not only dark herbs
    for (tn, ts) in outs:
        L.new(mh2.outputs['Result'], ts)


def build(quality):
    W.reset(seed=5)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.13, sun_strength=5.0, aerosol=1.6, air=1.0,
          ground_color='#8A7A60', sun_kelvin=4500)
    W.set_fog(dist=6000, color='#C9D2DA', strength=0.9, maxf=0.7, start=250)

    M = {}
    # Proconnesian/Pentelic marble: warm, slightly grey, veined, fine bump, weathered courses (no white plastic)
    M['marble'] = add_veins(W.mat('Marble', '#E4DCCD', rough=0.34, spec=0.5, var=0.08, var_scale=0.9, var_color='#CFC5B3',
                                  bump=0.03, bump_scale=6, dirt=0.1, dirt_color='#BFB197'),
                            scale=0.35, color='#A9A59C', amount=0.3)
    M['marble_block'] = add_veins(W.mat('MarbleAshlar', '#E1D9CA', rough=0.4, spec=0.5, var=0.08, var_scale=0.6,
                                        var_color='#CBC1AE', courses=dict(h=0.58, w=0.012, depth=0.14, vjoint=1.55,
                                        block_var=0.06), bump=0.02, bump_scale=8, dirt=0.14, dirt_color='#B9AA8E'),
                                  scale=0.22, color='#ACA79E', amount=0.2)
    M['statue'] = add_veins(W.mat('MarbleStatue', '#E8E0D2', rough=0.3, spec=0.5, var=0.06, var_scale=3,
                                  var_color='#D6CCBA', bump=0.02, bump_scale=14), scale=0.6, color='#B0ABA2', amount=0.2)
    M['blue'] = W.mat('EgyptianBlue', '#1F4682', rough=0.65, var=0.12, var_scale=9, var_color='#2E5A9A')
    M['red'] = W.mat('RedOchre', '#A8322A', rough=0.6, var=0.06, var_scale=6)
    M['gold'] = W.mat('Gilding', '#D4AF37', rough=0.25, metal=1.0)
    M['bronze'] = W.mat('Bronze', '#8C6A3C', rough=0.35, metal=1.0)
    M['lion_mane'] = W.mat('LionMane', '#D8B9A2', rough=0.45, var=0.1, var_scale=8)
    # r7: a warm flesh glaze on the portrait faces and hands, so the face no longer reads as a stark white mask
    # inside the painted hair and beard. #E6D2B8 at 35 % over the marble (#E7DBC9) was tested and was invisible
    # at 85 mm (r7_05/crop_face_r6_vs_r7a.png), so the glaze is the full #E6D2B8 with a slightly deeper
    # mottle and a less glossy finish (the specular sheen also whitened the face)
    M['statue_skin'] = add_veins(W.mat('MarbleFlesh', '#E6D2B8', rough=0.42, spec=0.4, var=0.08, var_scale=3,
                                       var_color='#D9BFA0', bump=0.02, bump_scale=14), scale=0.6, color='#B8A894', amount=0.1)
    # r7: hair and beard paint lightened to #7A5238 with saturation x0.8 (-> #7A5A45); iris stays #3A281C
    M['hair_tint'] = W.mat('HairTint', '#7A5A45', rough=0.45, var=0.1, var_scale=12, var_color='#86664F')
    M['relief_mats'] = relief_material()
    M['paints'] = {'#A8322A': W.mat('PaintRed', '#A8322A', 0.6), '#2E5A9A': W.mat('PaintBlue', '#2E5A9A', 0.6),
                   '#E6DFD2': M['statue'], '#EAE3D6': M['statue']}
    M['mc'] = {}
    M['paints']['#A2513F'] = M['paints']['#A8322A']
    M['tuff'] = W.mat('GreenTuff', '#7A8068', rough=0.85, var=0.12, var_scale=2,
                      courses=dict(h=0.55, w=0.02, depth=0.25, vjoint=1.2, block_var=0.08))
    M['pave'] = W.mat('Pavement', '#A99F88', rough=0.7, var=0.06, var_scale=0.5,
                      courses=dict(h=1e6, w=0, depth=0), bump=0.05)
    M['white'] = W.mat('Whitewash', '#E6DCC8', rough=0.85, var=0.08, var_scale=0.6, dirt=0.25, dirt_color='#A89878')
    M['ochre'] = W.mat('OchreWall', '#C9A26C', rough=0.9, var=0.1, var_scale=0.6, dirt=0.2)
    M['stone'] = W.mat('RubbleStone', '#B3A68C', rough=0.9, var=0.15, var_scale=1.5,
                       courses=dict(h=0.4, w=0.02, depth=0.2, vjoint=0.7))
    M['tile'] = W.mat('RoofTile', '#A5583A', rough=0.75, var=0.15, var_scale=0.4,
                      courses=dict(h=0.32, w=0.03, depth=0.3))
    M['dark'] = W.mat('Opening', '#2A2119', 0.9)
    M['roofclay'] = W.mat('RoofClay', '#B59A78', rough=0.95, var=0.1, var_scale=0.5)
    M['water'] = W.mat_water('Sea', color='#0E2A33', rough=0.03, wave_scale=1.6, wave_strength=0.6, anim_speed=0.02)
    M['wood'] = W.mat('Wood', '#6B4A2E', 0.7, var=0.2, var_scale=6)
    M['wood_dark'] = W.mat('PitchedWood', '#2E2620', 0.55, var=0.15, var_scale=6)
    M['sail'] = W.mat('Sail', '#E4D9C0', 0.85, translucent=0.25, var=0.08, var_scale=3)
    M['rope'] = W.mat('Rope', '#8A7550', 0.9)
    M['bark'] = W.mat('Bark', '#5A4C3E', 0.9)
    M['olive_leaf'] = W.mat_leaf('OliveLeaf', '#6E7A55', 0.3, var_color='#8E9877')
    M['pine_leaf'] = W.mat_leaf('PineLeaf', '#2F4A26', 0.25, var_color='#435E2E')
    M['cyp_leaf'] = W.mat_leaf('CypressLeaf', '#24371E', 0.2, var_color='#33472A')
    M['fig_leaf'] = W.mat_leaf('FigLeaf', '#4E6E2A', 0.35, var_color='#6A8A38')
    M['olea_leaf'] = W.mat_leaf('OleanderLeaf', '#3F5E30', 0.3, var_color='#4E6E3A')
    M['olea_bloom'] = W.mat_leaf('OleanderBloom', '#E08AA8', 0.3, var_color='#D06A90')
    M['maquis_leaf'] = W.mat_leaf('MaquisLeaf', '#46502E', 0.25, var_color='#5E6436')
    M['pomeg_fruit'] = W.mat_leaf('PomegranateFruit', '#B8321E', 0.4, var_color='#9A2A1A')
    M['cyp_far'] = W.mat_leaf('CypressFar', '#2F3A24', 0.25, var_color='#3A4630')
    M['tamarisk_leaf'] = W.mat_leaf('TamariskLeaf', '#6A7A5A', 0.3, var_color='#7E8A68')
    ground = W.mat_ground('Ground', ['#8E7E55', '#4A5030', '#A08A60'], scale=0.011, detail_scale=0.05,
                          slope_rock='#9C9484', bump=0.25, bump_scale=0.6, low=(WATER_Z - 3, WATER_Z + 1.5, '#8C8068', '#7A6E58'))
    maquis_ground_mask(ground)

    import time; t0 = time.time()
    W.terrain('Terrain', height_fn, half_extent=24000, n=640, center=(0, -3000), mat=ground, core=0.05, power=3.0)
    W.water_plane('Sea', 80000, WATER_Z, M['water'], loc=(0, -20000))

    build_mausoleum(M)
    print('T mausoleum', round(time.time() - t0, 1), flush=True)
    build_precinct(M)
    build_people(M)
    print('T people', round(time.time() - t0, 1), flush=True)
    build_boats(M)
    tpl = house_templates(M)
    FT = flora_templates(M)
    print('T templates', round(time.time() - t0, 1), flush=True)
    build_palace(M)
    build_walls(M)
    build_salmakis(M)
    build_city(M, tpl)
    build_flora(M, FT)
    print('T all', round(time.time() - t0, 1), flush=True)
    # shot-6 fill: a large soft area light on the camera side of the backlit quadriga (energy set per shot; 0 elsewhere)
    ld = bpy.data.lights.new('QuadFill', 'AREA'); ld.size = 6.0; ld.energy = 0.0; ld.color = (1.0, 0.93, 0.85)
    lo = bpy.data.objects.new('QuadFill', ld); W.link(lo)
    lo.location = (24.0, -2.0, 40.0)
    lo.rotation_euler = (Vector((0.0, 0.0, 46.0)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False; lo.visible_glossy = False

    # ---------------- shots (60 s) ----------------
    # durations 8/9/8/11/7/9/8 = 60 s
    c2a = (209, -61, float(hz(209, -61)) + 1.7); c2b = (199, -64, float(hz(199, -64)) + 1.7)
    c7a = (-128.0, -76.0, float(hz(-128, -76)) + 9.0); c7b = (-50.0, -31.0, 18.0)
    shots = [
        # target starts high (z 140) so the ridge and a sky band show from the first frame
        W.Shot('harbour', 0, 8, [(0, (-420, -1450, 150), (-40, -120, 140), 50),
                                 (8, (-175, -580, 72), (0, 0, 80), 50)], setup=light('day', -0.3, fog=(12000, 0.5))),
        # r5: street level on the south verge of the avenue, looking NW at the tomb: a 12 m truck west, about
        # 60 deg off the line of sight, so the tomb slides from the left third toward the centre while the goat
        # herd and two walkers crossing the verge 4-6 m from the lens give foreground parallax
        # r6: the path moves 30 m east onto the avenue itself, so the precinct's south wall is a receding diagonal
        # (not a facing slab) and the propylon porch stands right of the tomb; 38 mm, the tomb dominates
        W.Shot('avenue', 8, 9, [(0, c2a, _aim(c2a, 278, 3.0, 400), 38),   # r7: 281 -> 278 (white house out)
                                (9, c2b, _aim(c2b, 288, 3.3, 400), 38)], setup=light('day', -0.35, fog=(9000, 0.5))),
        # propylon -> court; rising-front lens (shift_y 0.15) with the camera kept nearly level, so the end frame
        # holds the whole tomb, crepis to quadriga, without keystoning
        W.Shot('propylon', 17, 8, [(0, (PRE_X1 + 9, PROP_Y, 2.0), (60, -11, -12), 24),
                                   (4, (PRE_X1 - 6, PROP_Y, 1.7), (20, 30, -12), 24),
                                   (8, (62, -47.5, 1.7), (0, 0, 1.0), 20)],
               setup=light('day', -1.0, fog=(7000, 0.6), shift=('propylon', 0.18)), shake=0.01),
        W.Shot('frieze', 25, 11, [(0, (-20, -40, 17.6), (-9, -13.1, 19.8), 85),
                                  (5.0, (-8, -41, 18.4), (1, -13.1, 20.75), 74),     # r6: wider + higher: no head cut
                                  (11, (2, -43, 20.0), (9, -12.0, 21.4), 60)], fstop=5.6,
               setup=light('day', 0.0, fog=(8000, 0.5), frieze=True)),
        # orbit at 95 m radius, 24 mm (whole tomb in frame). r5: reversed, SSE -> SW (-55 -> -125 deg), so the
        # camera turns away from the sun: the sunlit west face opens up against a blue sky instead of the
        # tomb going grey against a washed sky (r4 ended ENE with both faces in shade)
        # r6: the target sits OR_OFF m to the camera's right of the tomb axis, so the tomb rides the left third
        # and the city opens on the right (it was dead centre)
        W.Shot('orbit', 36, 7, [(0, _orb(-55.0, OR_R, OR_Z), _orb_t(-55.0), 24),
                                (3.5, _orb(-90.0, OR_R, OR_Z + 1), _orb_t(-90.0), 24),
                                (7, _orb(-125.0, OR_R, OR_Z + 2), _orb_t(-125.0), 24)],
               setup=light('day', -0.3, fog=(6000, 0.7))),
        # camera 2 m higher than r3 so the plinth edge no longer hides the hooves; soft fill from the camera side
        W.Shot('quadriga', 43, 9, [(0, (41, 7.2, 32.0), (0, 0, 43.2), 50),
                                   (9, (27.1, -3.8, 37.5), (0, 0, 43.0), 70)],
               setup=light('day', -2.3, fog=(7000, 0.6), sky_bg=0.06, sun_intensity=1.0, fill=QFILL)),
        # r5: a lateral truck (not a crane-down: 04 keeps that close) 41 m SE across the WSW slope at 11-14 m,
        # the aim held fixed, so the sunlit tomb slides from 56 % to the left third with the quadriga
        # against the dusk sky
        # r6: a different close from 04's lateral truck: a slow rising push-in from the WSW slope, the camera
        # climbing from z 1 to 18 while closing from ~150 m to ~59 m (28 -> 42 mm) and tilting up, so the frame
        # ends on the pteron, the pyramid and the sunlit quadriga against the eastern dusk sky
        W.Shot('sunset', 52, 8, [(0, c7a, (0, 0, 21.0), 28),
                                 (8, c7b, (0, 0, 44.0), 55)], setup=light('dusk', 0.0)),   # r7: 42 -> 55 mm, aim z 41 -> 44
    ]
    return shots
