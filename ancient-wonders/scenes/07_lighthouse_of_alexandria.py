"""07 - The Pharos (Lighthouse) of Alexandria, c. 270-250 BCE.

Built from research/07_lighthouse_of_alexandria.md. Origin = centre of the tower footprint at the
foot of the podium; +Y north, sea level z = 0, island rock at z = G (2 m).
Moment: mid-June evening, 31.2 N. Sunset azimuth ~298 deg. The film runs golden hour (sun 5 deg)
-> sunset -> blue hour -> early night; the wood fire in the lantern is lit at ~38-46 s.
Three tiers: square (battered) / octagon / columned cylindrical lantern, conical cap, bronze Zeus
Soter, four bronze Tritons. NO rotating beam, lens or mirror. Pharos island tip, Heptastadion
mole 600 m west, Great Harbour to the SE, Royal Quarter on Cape Lochias ~1.5 km SE.
Lighting changes per shot via the Shot.setup callbacks (sun, sky, twilight gradient, fog, fire).
"""
import math, random, os
import numpy as np
import bpy, bmesh
import wonders as W
from wonders import Vector, Matrix
from mathutils import Euler

RENDER = dict(exposure=0.0)

G = 2.0                       # rock level at the tower foot (m above sea)
SUN_AZ = 296.0                # mid-June sunset azimuth at Alexandria (~298 at sunset, slightly less before)
# tower levels (relative to G)
POD_H = 7.0
T1_Z0, T1_Z1 = 7.0, 64.0      # tier 1 (square, battered 30 -> 26.5)
T1_B0, T1_B1 = 30.0, 26.5
COR_Z1 = 66.0                 # cornice / terrace
T2_Z0, T2_Z1 = 66.0, 94.0     # tier 2 (octagon, 18 -> 16.5 across flats)
T3_Z0, T3_Z1 = 94.0, 104.0    # lantern (9 m)
CAP_Z1 = 109.0
STATUE_H = 7.0
RAMP_X0, RAMP_X1, RAMP_TOP = -118.0, -14.0, 12.0   # ramp from the west up to the entrance at +12 m
FIRE_Z = G + T3_Z0 + 1.0      # hearth top
RNG = random.Random(7)


# =============================================================================
# terrain
# =============================================================================
REEFS = []
_rr = np.random.default_rng(5)
for _i in range(70):
    a = _rr.uniform(-1.4, 1.9)            # mostly N/NE/E of the tip (seaward)
    r = _rr.uniform(120, 360)
    REEFS.append((r * math.sin(a), r * math.cos(a), _rr.uniform(5, 16), _rr.uniform(5.2, 7.6)))


def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    n1 = W.fbm(X, Y, 0.035, 3, seed=1)
    n2 = W.fbm(X, Y, 0.006, 3, seed=2)
    p = 5.0
    tip = ((np.abs(X) / 108.0) ** p + (np.abs(Y + 4) / 104.0) ** p) ** (1 / p)
    d_tip = (tip - 1) * 104 + 9 * n2 + 3 * n1
    # main body of Pharos island running west
    ax, ay, bx, by = -110.0, 0.0, -3400.0, 170.0
    vx, vy = bx - ax, by - ay
    t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy), 0, 1)
    dist = np.hypot(X - (ax + t * vx), Y - (ay + t * vy))
    hw = 72 + 210 * W.smoothstep(-160, -1300, X)
    d_isl = dist - hw + 22 * n2
    # Heptastadion mole: x -700..-500, from the island (y ~ -60) to the city shore
    d_hep = np.maximum(np.abs(X + 600) - 100, np.abs(Y + 760) - 720)
    for yc in (-470, -1030):  # two arched channels
        cut = 15 - np.abs(Y - yc)
        d_hep = np.where(np.abs(X + 600) < 104, np.maximum(d_hep, cut), d_hep)
    shore = -1430 + 45 * W.fbm(X, X * 0.5, 0.006, 4, seed=3)
    d_main = Y - shore
    d_loch = np.hypot(np.maximum(np.abs(X - 1050) - 110, 0), np.maximum(np.abs(Y + 1180) - 230, 0)) - 90 + 30 * n2
    d_anti = np.hypot(X - 620, Y + 1180) - 62 + 9 * n2
    d = np.minimum.reduce([d_tip, d_isl, d_hep, d_main, d_loch, d_anti])
    H = (2.4 + 0.9 * n2 + 0.25 * n1
         + 0.004 * np.clip(-1430 - Y, 0, 2500)
         + 16 * np.exp(-((X + 1900) ** 2 + (Y + 2450) ** 2) / 380.0 ** 2)
         + 4 * np.exp(-((X + 1300) ** 2 + (Y - 160) ** 2) / 300.0 ** 2))
    H = np.where(d_hep < 0, 2.6 + 0.05 * n1, H)
    s = W.smoothstep(-16, 7, d)
    z = H * (1 - s) + (-7.0 + 2 * n2) * s
    # rugged rocky edge round the island tip
    z += 1.3 * n1 * np.exp(-((d_tip - 2) / 12.0) ** 2) * (d_tip < d_isl)
    # reefs and shoals (why a lighthouse was needed)
    for (rx, ry, rr, top) in REEFS:
        bump = -7.0 + top * np.exp(-((X - rx) ** 2 + (Y - ry) ** 2) / rr ** 2) * (1 + 0.25 * n1)
        z = np.maximum(z, bump)
    # flat paved courtyard round the tower
    cf = W.smoothstep(96, 80, np.maximum(np.abs(X), np.abs(Y)))
    z = z * (1 - cf) + G * cf
    return z


# =============================================================================
# helpers
# =============================================================================

def boxes_mesh(name, centers, sizes, rotz=None, mats=None, mat_idx=None, collection=None, bottom=True):
    """Many boxes in one mesh (numpy). centers: (N,3) with z = BOTTOM of box."""
    c = np.asarray(centers, float); s = np.asarray(sizes, float)
    N = len(c)
    if N == 0:
        return None
    rz = np.zeros(N) if rotz is None else np.asarray(rotz, float)
    unit = np.array([[-.5, -.5, 0], [.5, -.5, 0], [.5, .5, 0], [-.5, .5, 0],
                     [-.5, -.5, 1], [.5, -.5, 1], [.5, .5, 1], [-.5, .5, 1]])
    v = unit[None, :, :] * s[:, None, :]
    cr, sr = np.cos(rz)[:, None], np.sin(rz)[:, None]
    vx = v[:, :, 0] * cr - v[:, :, 1] * sr
    vy = v[:, :, 0] * sr + v[:, :, 1] * cr
    v = np.stack([vx + c[:, 0:1], vy + c[:, 1:2], v[:, :, 2] + c[:, 2:3]], 2).reshape(-1, 3)
    fl = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if bottom:
        fl = [(0, 3, 2, 1)] + fl
    f = (np.array(fl)[None, :, :] + (np.arange(N) * 8)[:, None, None]).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel())
    me.loops.add(len(f) * 4); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', (np.arange(len(f)) * 4).astype(np.int32))
    me.update(calc_edges=True)
    if mats:
        for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
            me.materials.append(m)
        if mat_idx is not None:
            mi = np.repeat(np.asarray(mat_idx, np.int32), len(fl))
            me.polygons.foreach_set('material_index', mi)
    ob = bpy.data.objects.new(name, me)
    return W.link(ob, collection)


def extrude_profile(name, pts, width, origin, ang, mat, collection=None):
    """Prism from a 2D (s, z) polygon, s along heading ang (rad from +X), extruded +/- width/2."""
    bm = bmesh.new()
    d = Vector((math.cos(ang), math.sin(ang), 0)); pv = Vector((-d.y, d.x, 0))
    o = Vector(origin)
    fr = [bm.verts.new(o + d * s + pv * (width / 2) + Vector((0, 0, z))) for s, z in pts]
    bk = [bm.verts.new(o + d * s - pv * (width / 2) + Vector((0, 0, z))) for s, z in pts]
    n = len(pts)
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((fr[j], fr[i], bk[i], bk[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return W.bm_to_obj(name, bm, mat, collection)


def ngon_prism(name, apothem0, apothem1, z0, z1, mat, sides=8, collection=None):
    r0 = apothem0 / math.cos(math.pi / sides); r1 = apothem1 / math.cos(math.pi / sides)
    ob = W.lathe(name, [(r0, z0), (r1, z1)], segs=sides, mat=mat, collection=collection, smooth=False)
    ob.rotation_euler = (0, 0, math.pi / sides)
    return ob


def heading_rot(az_deg):
    """rotation for a boat (bow +X) heading compass azimuth az."""
    return (0, 0, math.radians(90 - az_deg))


def face_rot(dx, dy):
    """rotation for a figure (front -Y) to face direction (dx, dy)."""
    return (0, 0, math.atan2(dx, -dy))


# =============================================================================
# sculpture & animals
# =============================================================================

def make_zeus(mat, scale, name='ZeusSoter'):
    """Standing bearded Zeus Soter, right arm raised holding a long sceptre/spear; himation over
    the left shoulder and arm (bronze). Front = -Y. Height ~1.78*scale."""
    J = [(0, 0, 0.95), (0, 0.0, 1.12), (0, 0, 1.3), (0, 0.01, 1.47), (0, 0, 1.6), (0, 0.01, 1.71),   # 0-5 spine/head
         (0, -0.06, 1.53),                                                                       # 6 beard
         (0.19, 0.01, 1.44), (0.33, 0.0, 1.66), (0.38, -0.02, 1.9),                              # 7-9 R arm raised
         (-0.19, 0.01, 1.44), (-0.27, -0.04, 1.17), (-0.25, -0.16, 1.02),                        # 10-12 L arm forward
         (0.1, 0, 0.914), (0.11, -0.01, 0.5), (0.12, 0.02, 0.08), (0.12, -0.14, 0.03),           # 13-16 R leg (weight)
         # 17-20 L leg free: hip 4 deg lower, knee forward (bent ~0.25 rad), foot 0.1 m back on the toes
         # r5: free foot a further 0.06 m out to the side so the leg separation reads in silhouette
         (-0.1, 0, 0.886), (-0.16, -0.08, 0.49), (-0.21, 0.1, 0.12), (-0.22, -0.02, 0.02),
         (-0.17, 0.03, 1.42), (-0.22, 0.0, 1.15), (-0.24, -0.02, 1.0)]                           # 21-23 arm under the cloak
    B = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (4, 6), (3, 7), (7, 8), (8, 9), (3, 10), (10, 11), (11, 12),
         (0, 13), (13, 14), (14, 15), (15, 16), (0, 17), (17, 18), (18, 19), (19, 20), (10, 21), (21, 22), (22, 23)]
    R = [(0.15, 0.11), (0.13, 0.095), (0.17, 0.12), (0.07, 0.065), (0.09, 0.1), (0.08, 0.085), (0.06, 0.045),
         (0.065, 0.065), (0.05, 0.05), (0.045, 0.045), (0.07, 0.07), (0.055, 0.055), (0.05, 0.05),
         (0.085, 0.085), (0.055, 0.055), (0.04, 0.04), (0.045, 0.03),
         (0.085, 0.085), (0.055, 0.055), (0.04, 0.04), (0.045, 0.03),
         (0.09, 0.08), (0.08, 0.07), (0.07, 0.06)]
    R[0] = (0.19, 0.14)     # himation wrapped round the hips
    J = [tuple(c * scale for c in j) for j in J]
    R = [(a * scale, b * scale) for a, b in R]
    body = W.skeleton_statue(name, J, B, R, mat, subdiv=2)
    bm = bmesh.new()
    W._tube(bm, [(0.38 * scale, -0.02 * scale, 0.0), (0.38 * scale, -0.02 * scale, 2.3 * scale)], [0.022 * scale] * 2, 8)
    bmesh.ops.create_cone(bm, segments=8, radius1=0.05 * scale, radius2=0.0, depth=0.14 * scale,
                          matrix=Matrix.Translation((0.38 * scale, -0.02 * scale, 2.37 * scale)))
    sp = W.bm_to_obj(name + '_sceptre', bm, mat, smooth=True)
    return W.join([body, sp, _zeus_himation(mat, scale, name)], name)


def _zeus_himation(mat, scale, name):
    """r5: the himation as a draped shell instead of a skin-modifier slab. It falls from the left shoulder
    round the left arm and side, narrows to 50 % of its width at the hem (the hanging end), carries three
    vertical fold ridges whose depth grows toward the hem, a hem that dips 0.04 at the centre, 2 cm
    thickness, and a rolled upper edge running from the left shoulder diagonally across the chest to the
    right hip. Unit figure (height 1.78), front = -Y."""
    bm = bmesh.new()
    nu, nv = 25, 22
    rows = []
    for j in range(nv):
        v = j / (nv - 1)
        cx = -0.05
        span = math.radians(100) * (1.0 - 0.5 * v)            # half-span round the side, 50 % at the hem
        rx = 0.25 - 0.02 * v; ry = 0.165 + 0.02 * v           # wraps the left arm and the left half of the body
        row = []
        for i in range(nu):
            u = i / (nu - 1)
            ph = math.pi + (u - 0.5) * 2 * span                  # pi = the -X (left) side
            fold = abs(math.sin(math.pi * 3 * u)) ** 0.7 * (0.015 + 0.055 * v)
            top = 1.47 - 0.2 * abs(2 * u - 1) ** 1.5             # high on the shoulder, lower front and back
            sm = min(1.0, max(0.0, (u - 0.45) / 0.55)); sm = sm * sm * (3 - 2 * sm)
            sb = min(1.0, max(0.0, (0.4 - u) / 0.4)); sb = sb * sb * (3 - 2 * sb)
            bot = 0.44 + 0.5 * sm + 0.32 * sb                    # front caught up over the forearm, back shorter:
            #                                                      the hanging end points down at the side
            z = top - (top - bot) * v - 0.04 * math.sin(math.pi * u) * v ** 4
            row.append(bm.verts.new((cx + (rx + fold) * math.cos(ph), (ry + fold) * math.sin(ph), z)))
        rows.append(row)
    for j in range(nv - 1):
        for i in range(nu - 1):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # rolled upper edge across the chest to the right hip
    W._tube(bm, [(-0.17, -0.07, 1.47), (-0.06, -0.125, 1.31), (0.05, -0.14, 1.14), (0.14, -0.13, 0.98),
                 (0.19, -0.06, 0.9)], [0.026, 0.028, 0.03, 0.028, 0.024], 8)
    bmesh.ops.scale(bm, vec=(scale, scale, scale), verts=bm.verts)
    ob = W.bm_to_obj(name + '_himation', bm, mat, smooth=True)
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.02 * scale; so.offset = 0.0
    sd = ob.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    return ob


def make_triton(mat, scale, name='Triton'):
    """Bronze Triton, ~3.7*scale m: a man's torso (broad shoulders with deltoids, a pectoral plate, the
    waist tapering to 0.6x the chest) on a scaly fish tail that coils down onto the plinth and rises
    outward to a forked fluke; the head (hair, beard, nose and brow) is turned three-quarters toward
    the conch, which both hands raise to the lips, blown up and outward. Front = -Y.
    r6 (people: "a stack of round lumps with a blob head, reads as a frog or seahorse"): shoulder girdle,
    pectorals, 0.6x waist, a smaller sculpted head turned 39 deg with a face profile, the conch at the
    lips, and the waist fin frill laid down along the tail instead of sticking out as spikes."""
    d = Vector((0.5, -0.62, 0.6)).normalized()           # conch blown up and outward, to the figure's left-front
    yaw = math.atan2(d.x, -d.y)                          # head turned toward the conch (3/4 view)
    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0.0))
    hc = Vector((0.0, -0.02, 3.17))                      # head centre
    mouth = hc + fwd * 0.15 + Vector((0, 0, -0.07))
    hand_r = mouth + d * 0.8                             # both hands out along the conch, clear of the face
    hand_l = mouth + d * 0.45 + Vector((0, 0, -0.04))
    el_r = Vector((0.6, -0.1, 2.85)); el_l = Vector((-0.5, -0.32, 2.62))
    wr_r = el_r.lerp(hand_r, 0.8); wr_l = el_l.lerp(hand_l, 0.8)
    J = [(0, 0.02, 1.62), (0, 0.03, 2.02), (0, 0.04, 2.45), (0, 0.03, 2.8), (0, 0.0, 2.98),          # 0-4 spine, neck
         tuple(el_r), tuple(wr_r),                                                                   # 5-6 R elbow, wrist
         tuple(el_l), tuple(wr_l),                                                                   # 7-8 L elbow, wrist
         (0, 0.06, 1.3), (0.05, 0.12, 0.92), (0.28, 0.06, 0.45), (0.72, -0.14, 0.24), (1.04, 0.04, 0.4),   # 9-13 tail
         (1.24, 0.22, 0.82), (1.3, 0.3, 1.26), (1.2, 0.32, 1.62),                                    # 14-16 tail rising
         (1.62, 0.36, 2.02), (0.82, 0.36, 2.12),                                                     # 17-18 flukes
         (0.36, 0.04, 2.8), (-0.36, 0.04, 2.8),                                                      # 19-20 shoulders
         tuple(hand_r), tuple(hand_l)]                                                               # 21-22 hands
    B = [(0, 1), (1, 2), (2, 3), (3, 4),
         (3, 19), (19, 5), (5, 6), (6, 21), (3, 20), (20, 7), (7, 8), (8, 22),
         (0, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 15), (15, 16), (16, 17), (16, 18)]
    R = [(0.33, 0.27), (0.27, 0.2), (0.46, 0.29), (0.4, 0.24), (0.1, 0.1),
         (0.1, 0.1), (0.085, 0.085), (0.1, 0.1), (0.085, 0.085),
         (0.38, 0.32), (0.35, 0.3), (0.31, 0.28), (0.27, 0.25), (0.23, 0.21), (0.19, 0.17), (0.15, 0.13), (0.1, 0.09),
         (0.12, 0.03), (0.12, 0.03),
         (0.135, 0.12), (0.135, 0.12), (0.08, 0.08), (0.08, 0.08)]
    # r4: bulk for a 3.8 m bronze seen from 40 m: torso and arms x1.3, tail root x1.2
    for k in (0, 1, 2, 3, 5, 6, 7, 8, 19, 20, 21, 22):
        R[k] = (R[k][0] * 1.3, R[k][1] * 1.3)
    for k in (9, 10):
        R[k] = (R[k][0] * 1.2, R[k][1] * 1.2)
    J = [tuple(c * scale for c in j) for j in J]
    R = [(a * scale, b * scale) for a, b in R]
    body = W.skeleton_statue(name, J, B, R, mat, subdiv=2)
    bm = bmesh.new()
    Rz = Matrix.Rotation(yaw, 4, 'Z')

    def ell(c, r, rot=None):
        M = Matrix.Translation(Vector(c) * scale) @ (rot if rot is not None else Matrix.Identity(4)) @ \
            Matrix.Diagonal((r[0] * scale, r[1] * scale, r[2] * scale, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=M)
    # pectoral plate and the swell of the deltoids
    for sx in (-1, 1):
        ell((0.15 * sx, -0.22, 2.6), (0.19, 0.08, 0.11))
        ell((0.42 * sx, 0.02, 2.79), (0.17, 0.16, 0.15))
    # head (local frame turned by yaw): skull, face, nose, brow, beard, hair cap with curls
    def hl(v):
        return tuple(hc + (Rz @ Vector(v)))
    ell(hl((0, 0, 0)), (0.13, 0.15, 0.17), Rz)                        # skull / face
    ell(hl((0, -0.13, 0.04)), (0.1, 0.05, 0.06), Rz)                  # brow & cheeks forward
    ell(hl((0, -0.17, -0.01)), (0.028, 0.05, 0.045), Rz)              # nose
    ell(hl((0, -0.08, -0.15)), (0.11, 0.09, 0.12), Rz)                # beard
    ell(hl((0, 0.04, 0.07)), (0.15, 0.15, 0.13), Rz)                  # hair mass
    for k in range(7):
        a = -1.2 + k * 0.4
        ell(hl((0.15 * math.sin(a), 0.02 + 0.1 * math.cos(a), 0.06 + 0.04 * (k % 2))), (0.06, 0.06, 0.06), Rz)
    # fin frill where man becomes fish: leaf fins laid down along the tail (not spikes)
    for k in range(14):
        a = 2 * math.pi * k / 14
        c = Vector((0.4 * math.cos(a), 0.02 + 0.34 * math.sin(a), 1.6))
        rot = (Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(-20), 4, 'Y'))
        ell(tuple(c), (0.06, 0.11, 0.21), rot)
    hair = W.bm_to_obj(name + '_hair', bm, mat, smooth=True)
    # conch: spiral-ribbed cone, mouthpiece at the lips, bell ~1.1 m out
    conch = W.lathe(name + '_conch', [(0.03, 0), (0.06, 0.2), (0.1, 0.45), (0.14, 0.7), (0.2, 0.92), (0.27, 1.08),
                                      (0.29, 1.14), (0.18, 1.15), (0.0, 1.1)], segs=14, mat=mat)
    for v in conch.data.vertices:
        ang = math.atan2(v.co.y, v.co.x)
        v.co.x *= 1 + 0.12 * math.sin(3 * ang + v.co.z * 9)
        v.co.y *= 1 + 0.12 * math.sin(3 * ang + v.co.z * 9)
    conch.scale = (scale,) * 3
    conch.location = mouth * scale
    conch.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return W.join([body, hair, conch], name)


def setup_twilight_world():
    w = bpy.context.scene.world
    nt = w.node_tree; n = nt.nodes; L = nt.links
    bg = W.S['sky_bg']
    src = bg.inputs['Color'].links[0].from_socket
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.55
    mr.name = 'tw_map'
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB'); ramp.name = 'tw_ramp'
    ramp.color_ramp.interpolation = 'B_SPLINE'   # r5: no kink at the mid stop (a mauve band at long lenses)
    L.new(mr.outputs['Result'], ramp.inputs['Fac'])
    # directional afterglow toward the sunset azimuth
    dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L.new(tc.outputs['Generated'], dot.inputs[0])
    a = math.radians(SUN_AZ)
    dot.inputs[1].default_value = (math.sin(a), math.cos(a), 0.0)
    mr2 = n.new('ShaderNodeMapRange'); mr2.inputs['From Min'].default_value = 0.2; mr2.inputs['From Max'].default_value = 1.0
    L.new(dot.outputs['Value'], mr2.inputs['Value'])
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    L.new(mr2.outputs['Result'], pw.inputs[0])
    low = n.new('ShaderNodeMapRange'); low.inputs['From Min'].default_value = 0.0; low.inputs['From Max'].default_value = 0.22
    low.inputs['To Min'].default_value = 1.0; low.inputs['To Max'].default_value = 0.0
    low.interpolation_type = 'SMOOTHSTEP'     # r5: no slope break where the glow starts (shot 6 at 150 mm)
    L.new(sep.outputs['Z'], low.inputs['Value'])
    gm = n.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'
    L.new(pw.outputs[0], gm.inputs[0]); L.new(low.outputs['Result'], gm.inputs[1])
    gs = n.new('ShaderNodeMath'); gs.operation = 'MULTIPLY'; gs.name = 'tw_glow'; gs.inputs[1].default_value = 1.0
    L.new(gm.outputs[0], gs.inputs[0])
    add = n.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.name = 'tw_add'
    L.new(gs.outputs[0], add.inputs['Factor'])
    L.new(ramp.outputs['Color'], add.inputs['A'])
    add.inputs['B'].default_value = W.hexc('#C8582A')
    # below horizon: dark
    mrb = n.new('ShaderNodeMapRange'); mrb.inputs['From Min'].default_value = -0.02; mrb.inputs['From Max'].default_value = 0.0
    L.new(sep.outputs['Z'], mrb.inputs['Value'])
    hz = n.new('ShaderNodeMix'); hz.data_type = 'RGBA'
    L.new(mrb.outputs['Result'], hz.inputs['Factor'])
    hz.inputs['A'].default_value = (0.002, 0.003, 0.006, 1)
    L.new(add.outputs['Result'], hz.inputs['B'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.name = 'tw_mix'
    L.new(src, mix.inputs['A']); L.new(hz.outputs['Result'], mix.inputs['B'])
    L.new(mix.outputs['Result'], bg.inputs['Color'])


def set_twilight(fac, horizon, mid, zenith, glow, span=0.55):
    nt = bpy.context.scene.world.node_tree
    nt.nodes['tw_map'].inputs['From Max'].default_value = span
    nt.nodes['tw_mix'].inputs['Factor'].default_value = fac
    els = nt.nodes['tw_ramp'].color_ramp.elements
    if len(els) < 3:
        els.new(0.5)
    els[0].position = 0.0; els[0].color = W.hexc(horizon)
    els[1].position = 0.3; els[1].color = W.hexc(mid)
    els[2].position = 1.0; els[2].color = W.hexc(zenith)
    nt.nodes['tw_glow'].inputs[1].default_value = glow


def setup_compositor():
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree')
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = ng.nodes.new('CompositorNodeRLayers')
        gl = ng.nodes.new('CompositorNodeGlare'); gl.name = 'glare'
        gl.inputs['Type'].default_value = 'Fog Glow'
        gl.inputs['Quality'].default_value = 'Medium'
        gl.inputs['Threshold'].default_value = 4.0
        gl.inputs['Strength'].default_value = 0.0
        gl.inputs['Size'].default_value = 0.5
        out = ng.nodes.new('NodeGroupOutput')
        ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
        ng.links.new(gl.outputs['Image'], out.inputs[0])
        sc.compositing_node_group = ng
        W.S['glare'] = gl
    except Exception as e:  # pragma: no cover
        print('COMPOSITOR setup failed:', e)


# =============================================================================
# build
# =============================================================================

def _aerial_key(cam, tgt, near, dpitch=3.5, tower=(0.0, 0.0, 60.0)):
    """r5 shot 2: move the camera `near` of the way from the tower (1 = unchanged) and pitch the
    view down by dpitch degrees along the same heading."""
    c = Vector(tower) + (Vector(cam) - Vector(tower)) * near
    d = Vector((tgt[0] - cam[0], tgt[1] - cam[1], 0.0))
    D = d.length; d.normalize()
    p = math.atan2(cam[2] - tgt[2], D) + math.radians(dpitch)
    D2 = (c.z - tgt[2]) / math.tan(p)
    t = Vector((c.x, c.y, tgt[2])) + d * D2
    return (tuple(round(v, 1) for v in c), tuple(round(v, 1) for v in t))


# subjects for lib/motion_check.py crop checks
SUBJECTS = {'shore': ['Tier1', 'LanternCap', 'ZeusSoter'] + ['Smoke%d' % j for j in range(6)],
            'aerial': ['Tier1', 'LanternCap'], 'beacon': ['Tier1', 'LanternCap'],
            'night_arc': ['LanternCap', 'ZeusSoter'], 'ignite': []}


ROCK_ARRIS = 0.032          # r6: fracture-plane bevel width (r5 0.08: soft "pillow" arrises)


def make_rock_templates(rock_m, n=6, seed=41):
    """r6: fractured coastal-limestone blocks (r5 read as doughy pillows). Per template: a boxy, slightly
    anisotropic base with weak low-frequency noise (0.1, was 0.3), 5-7 fracture planes (a flat-ish, tilted
    top bed plus steep side joints) clamped with a narrow arris (ROCK_ARRIS), 1-2 planar undercut planes
    facing down and out at the waterline (notch), shallow Voronoi crack grooves and fine pitting. Edges
    sharper than 35 deg are marked sharp so the facets shade as planes. Icosphere level 5 (shared mesh,
    the instances stay instanced)."""
    from mathutils import noise as _nz
    rk = random.Random(seed)
    w = ROCK_ARRIS
    out = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        off = Vector((i * 7.1, i * 3.3, 0))
        cuts = []
        # top bed: a near-horizontal plane, tilted up to ~20 deg
        tz = Vector((rk.uniform(-0.35, 0.35), rk.uniform(-0.35, 0.35), 1.0)).normalized()
        cuts.append((tz, rk.uniform(0.42, 0.6)))
        a0 = rk.uniform(0, 6.3)
        for c in range(rk.choice((4, 5, 5, 6))):          # steep joint faces round the block
            a = a0 + c * 2 * math.pi / 5.0 + rk.uniform(-0.35, 0.35)
            nrm = Vector((math.cos(a), math.sin(a), rk.uniform(-0.15, 0.55))).normalized()
            cuts.append((nrm, rk.uniform(0.55, 0.8)))
        for c in range(rk.choice((1, 2))):                # waterline undercut: faces down and out
            a = rk.uniform(0, 6.3)
            nrm = Vector((0.55 * math.cos(a), 0.55 * math.sin(a), -0.83)).normalized()
            cuts.append((nrm, rk.uniform(0.3, 0.42)))
        sx, sy = rk.uniform(1.0, 1.3), rk.uniform(0.8, 1.0)
        for v in bm.verts:
            p0 = v.co.copy()
            v.co.x *= sx; v.co.y *= sy
            v.co *= 1 + 0.1 * _nz.noise(p0 * 1.1 + off)
            for nrm, d in cuts:                 # narrow-arris fracture planes
                k = v.co.dot(nrm) - d
                if k > -w:
                    kk = (k + w)
                    v.co -= nrm * (kk - w * math.tanh(kk / w))
            v.co *= 1 + 0.035 * _nz.noise(v.co * 2.3 + off * 1.7)     # faces not machine-flat
            dist, _pts = _nz.voronoi(v.co / 0.45 + off, distance_metric='DISTANCE', exponent=2.5)
            crack = max(0.0, 1.0 - (dist[1] - dist[0]) / 0.05)
            v.co *= 1 - 0.03 * crack ** 2 - 0.008 * _nz.noise(v.co * 16 + off)
            v.co.z *= 0.8
            if v.co.z < -0.35:
                v.co.z = -0.35 + (v.co.z + 0.35) * 0.3
        r = W.bm_to_obj('RockT%d' % i, bm, rock_m, smooth=True)
        try:
            r.data.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
        W.hide_template(r); out.append(r)
    return out


def rock_scale(rng, s):
    """r6: non-uniform boulder scale (x 0.7-1.4, y 0.7-1.4, z 0.5-0.9 of s) so no two read as the same loaf."""
    return (s * rng.uniform(0.7, 1.4), s * rng.uniform(0.7, 1.4), s * rng.uniform(0.5, 0.9) / 0.85)


def build(quality):
    W.reset(seed=7)
    random.seed(7)
    W.sky(elev=5.0, azim=SUN_AZ, sky_strength=0.12, sun_strength=4.0, aerosol=2.2, air=1.0,
          ground_color='#5A6A70', sun_kelvin=3500)
    setup_twilight_world()
    W.set_fog(dist=9000, color='#E2B98E', strength=1.0, maxf=0.85, start=300)
    setup_compositor()

    # ---------------- materials ----------------
    # stone: block-to-block tone variation, pitting bump and salt/soot dirt so it never reads as plastic
    lime = W.mat('Limestone', '#E9E1CF', rough=0.72, var=0.09, var_scale=0.35, var_color='#CFC2A4', bump=0.18, bump_scale=6,
                 courses=dict(h=0.9, w=0.035, depth=0.3, vjoint=1.8, block_var=0.12), dirt=0.35, dirt_color='#BFB295')
    lime_plain = W.mat('LimestonePlain', '#E6DECB', rough=0.7, var=0.09, var_scale=0.5, var_color='#CEC2A6',
                       bump=0.15, bump_scale=7, dirt=0.25, dirt_color='#BEB194')
    lime_weath = W.mat('LimestoneWeathered', '#C9BEA6', rough=0.8, var=0.08, var_scale=0.2,
                       courses=dict(h=0.8, w=0.03, depth=0.15, vjoint=1.6, block_var=0.06), dirt=0.3, dirt_color='#9A927F')
    granite = W.mat('AswanGranite', '#8E5A4C', rough=0.45, spec=0.55, var=0.3, var_scale=60, var_color='#3A2E2A')
    bronze = W.mat('Bronze', '#B5813F', rough=0.3, metal=1.0, var=0.12, var_scale=3, var_color='#8A5E2A')
    paint_red = W.mat('PaintRed', '#8C2F23', rough=0.7)
    paint_blue = W.mat('PaintBlue', '#2F4E7A', rough=0.7)
    window_m = W.mat('WindowDark', '#1C1814', rough=0.9)
    letters = W.mat('Inscription', '#7A2418', rough=0.8)
    pave = W.mat('Paving', '#D8CFBA', rough=0.75, var=0.08, var_scale=0.4,
                 courses=dict(h=1e6, w=0, depth=0), bump=0.05)
    wall_m = W.mat('CourtWall', '#DDD3BD', rough=0.75, var=0.06, var_scale=0.2,
                   courses=dict(h=0.7, w=0.03, depth=0.12, vjoint=1.4, block_var=0.05), dirt=0.3, dirt_color='#B5A98E')
    ground = W.mat_ground('IslandGround', ['#CDBB97', '#A8916A', '#8E8466'], scale=0.02, detail_scale=0.6,
                          slope_rock='#9E8F74', bump=0.6, bump_scale=2.5, low=(0.4, 1.6, '#6E6454', '#7E725C'))
    water = W.mat_water('HarbourWater', color='#1F4A5C', rough=0.05, wave_scale=0.25, wave_strength=0.32, anim_speed=0.01)
    seawater = W.mat_water('SeaWater', color='#1D4656', rough=0.06, wave_scale=0.6, wave_strength=0.12, anim_speed=0.02)
    rock_m = W.mat('ShoreRock', '#A89A80', rough=0.85, var=0.25, var_scale=1.2, var_color='#6E6656', bump=0.6, bump_scale=3)
    wood = W.mat('ShipWood', '#4E3826', 0.7, var=0.2, var_scale=6, var_color='#2E2219')
    sail = W.mat('Sail', '#EADCBC', 0.8, translucent=0.35, var=0.1, var_scale=1.5, var_color='#D2BE96',
                 courses=dict(h=0.75, w=0.035, depth=0.18))
    rope = W.mat('Rope', '#8A7550', 0.9)
    firewood = W.mat('Firewood', '#9A7650', 0.85, var=0.35, var_scale=8, var_color='#5E4430', bump=0.4, bump_scale=30)
    house_m = [W.mat('HouseWhite', '#DCD3C0', 0.8, var=0.06, var_scale=0.05),
               W.mat('HouseOchre', '#CDB894', 0.85, var=0.08, var_scale=0.05),
               W.mat('HouseGrey', '#C3B9A6', 0.85, var=0.06, var_scale=0.05),
               W.mat('HouseTan', '#B49C7C', 0.9, var=0.08, var_scale=0.05),
               W.mat('HouseLime', '#E8E0CE', 0.8, var=0.05, var_scale=0.05)]
    roof_tile = W.mat('RoofTile', '#A0583A', 0.75, var=0.15, var_scale=2)
    palm_trunk = W.mat('PalmTrunk', '#5E5648', 0.9, bump=0.4, bump_scale=20)   # r6: greyer (read orange in low sun)
    palm_leaf = W.mat_leaf('PalmLeaf', '#5B6B34', 0.35, var_color='#7A7F3E')
    tam_leaf = W.mat_leaf('TamariskLeaf', '#8A9886', 0.3, var_color='#9EA894')     # feathery grey-green
    bark = W.mat('Bark', '#5A4A3A', 0.9)

    # ---------------- people, animals (built before the large instancing: hold()/join stay fast) ----------------
    build_people(firewood, rope)

    # ---------------- terrain & sea ----------------
    W.terrain('Terrain', height_fn, half_extent=16000, n=620, center=(0, -250), mat=ground, core=0.06, power=2.8)
    W.water_plane('Sea', 400000, -0.25, water)
    # r4: hinterland past the terrain's south edge (y -16250). Without it the aerial saw the sea plane
    # beyond the terrain (19-100 km), which the fog flattened into a uniform lighter band. A flat land
    # plane just under the terrain (12 m plateau there) carries the haze gradient out to the horizon.
    hme = bpy.data.meshes.new('Hinterland')
    hme.from_pydata([(-400000, -4500, 10.8), (400000, -4500, 10.8), (400000, -400000, 10.8),
                     (-400000, -400000, 10.8)], [], [(0, 1, 2, 3)])
    hme.materials.append(ground)
    hob = bpy.data.objects.new('Hinterland', hme)
    bpy.context.scene.collection.objects.link(hob)
    # open-sea swell (NW Etesian) round the island tip and at the two far camera positions
    # one Ocean-modifier sea (NW Etesian swell); moved per shot by the setup callback (memory)
    oc = W.ocean('Ocean', z=0.0, size=180, repeat=6, resolution=10, wave_scale=0.9, choppiness=1.1, wind=9,
                 mat=seawater, loc=(0, 0))
    W.S['ocean'] = oc
    W.S['water_rough'] = {'HarbourWater': 0.05, 'SeaWater': 0.06}

    # surf / foam band on reefs and the rocky shore (vertex attribute from the seabed depth)
    build_foam()

    # shore boulders round the tip
    rocks = []
    rocks = make_rock_templates(rock_m)
    rc = W.coll('Rocks')
    rr = random.Random(3)
    rs = random.Random(5)       # r6: separate stream for the non-uniform scale (positions unchanged)
    k = 0
    while k < 520:
        a = rr.uniform(0, 2 * math.pi); r = rr.uniform(70, 200)
        x, y = r * math.cos(a), r * math.sin(a)
        if x < -140 and abs(y) < 60:
            continue
        if -135 < x < -88 and -26 < y < 4:     # keep the shot-4 foreground (ramp foot) clear
            continue
        h = float(height_fn(np.array([x]), np.array([y]))[0])
        if -1.2 < h < 1.3 and max(abs(x), abs(y)) > 82:
            W.instance(rr.choice(rocks), (x, y, h - 0.4), (rr.uniform(-.3, .3) * 0.5, rr.uniform(-.3, .3) * 0.5, rr.uniform(0, 6.3)),
                       rock_scale(rs, rr.uniform(0.8, 3.2)), rc)
            k += 1
    for (rx, ry, rr_, top) in REEFS[:40]:
        if top > 6.6:
            for j in range(3):
                W.instance(rocks[j % 5], (rx + rr.uniform(-4, 4), ry + rr.uniform(-4, 4), -0.6),
                           (0, 0, rr.uniform(0, 6.3)), rock_scale(rs, rr.uniform(1.0, 2.2)), rc)

    # boulders along the island's north shore (shot 1 foreground surf)
    k = 0
    while k < 260:
        x = rr.uniform(-340, -130); y = rr.uniform(50, 110)
        h = float(height_fn(np.array([x]), np.array([y]))[0])
        if -2.8 < h < 1.6 and not (-272 < x < -264 and 74 < y < 82):
            W.instance(rr.choice(rocks), (x, y, h - 0.3), (rr.uniform(-.3, .3) * 0.5, rr.uniform(-.3, .3) * 0.5, rr.uniform(0, 6.3)),
                       rock_scale(rs, rr.uniform(0.6, 2.6)), rc)
            k += 1

    # ---------------- the Pharos ----------------
    build_tower(lime, lime_plain, lime_weath, granite, bronze, paint_red, paint_blue, window_m, letters, pave, wall_m)
    build_ramp(lime_weath, lime_plain)

    # fire, lights, embers, smoke
    build_fire(bronze, granite)
    build_smoke()

    # ground dressing round the ramp foot: saltbush / sea-lavender clumps, limestone rubble, a cart track
    shrub_m = W.mat_leaf('Saltbush', '#7E8A6A', 0.25, var_color='#93A070')
    lav_m = W.mat_leaf('SeaLavender', '#8A7AA6', 0.25, var_color='#9A8CB4')
    # halfa grass: green blades with some straw (make_grass adds 20 % dry blades), ~0.9 m
    halfa_m = W.mat_leaf('HalfaGreen', '#7A8050', 0.3, var_color='#8E8A58')
    pebbles = []
    for i in range(3):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.25)
        for v in bm.verts:
            v.co *= 1 + 0.3 * random.uniform(-1, 1)
            v.co.z *= 0.5
        o = W.bm_to_obj('PebbleT%d' % i, bm, rock_m); W.hide_template(o); pebbles.append(o)
    gd = W.coll('GroundDressing')
    rg = random.Random(17)

    def ok_ground(x, y):
        if abs(y) < 4.5 or (x > -74 and abs(y) < 74):
            return False
        return float(height_fn(np.array([x]), np.array([y]))[0]) > 1.2
    for i in range(500):     # limestone rubble and pebbles
        x = rg.uniform(-170, -72); y = rg.uniform(-60, 60)
        if ok_ground(x, y):
            h = float(height_fn(np.array([x]), np.array([y]))[0])
            W.instance(rg.choice(pebbles), (x, y, h - 0.05), (0, 0, rg.uniform(0, 6.3)), rg.uniform(0.3, 1.3), gd)
    # coastal ground cover in June: saltbush and sea-lavender cushions, dry halfa and straw tufts
    W.scatter_herbs(900, lambda r: (r.uniform(-200, -72), r.uniform(-70, 70)), height_fn=height_fn,
                    mats=dict(herb=shrub_m, flower=lav_m, grass=halfa_m), seed=5, collection=gd, cluster_sigma=5.0,
                    avoid_fn=lambda x, y: not ok_ground(x, y), kinds=('herb', 'herb', 'tuft', 'halfa', 'herb'),
                    scale=(0.8, 1.15), grass_height=0.55, name='Saltbush')
    # the north-shore strip seen at ground level in shot 1
    W.scatter_herbs(700, lambda r: (r.uniform(-330, -200), r.uniform(20, 82)), height_fn=height_fn,
                    mats=dict(herb=shrub_m, flower=lav_m, grass=halfa_m), seed=9, collection=gd, cluster_sigma=4.0,
                    avoid_fn=lambda x, y: float(height_fn(np.array([x]), np.array([y]))[0]) < 1.4,
                    kinds=('herb', 'herb', 'tuft', 'halfa', 'herb'), scale=(0.8, 1.15), grass_height=0.55,
                    name='ShoreHerb')
    for i in range(260):
        x = rg.uniform(-330, -200); y = rg.uniform(20, 84)
        h = float(height_fn(np.array([x]), np.array([y]))[0])
        if h > 1.2:
            W.instance(rg.choice(pebbles), (x, y, h - 0.05), (0, 0, rg.uniform(0, 6.3)), rg.uniform(0.4, 2.0), gd)
    track = W.mat('CartTrack', '#9C8A6A', 0.95, var=0.25, var_scale=0.8, var_color='#7E6E52', bump=0.4, bump_scale=3)
    for k in range(9):
        x = -122 - k * 6
        h = float(height_fn(np.array([x]), np.array([0.0]))[0])
        W.box('Track', (6.2, 4.2, 0.3), (x, 0, h - 0.1), track, gd)

    # ---------------- harbour, mole, city ----------------
    build_heptastadion(wall_m, lime_plain)
    lamp_m = W.mat_emission('LampGlow', '#FFB25A', 0.0)
    W.S['lamp_mat'] = lamp_m
    build_city(house_m, roof_tile, lime_plain, granite, lamp_m)

    # vegetation: date palms and tamarisks on the island & in the Royal Quarter gardens
    palms = [W.make_palm('DatePalm%d' % i, height=random.uniform(10, 14), kind='date', seed=i,
                         offshoots=2 if i == 1 else 0, mats=(palm_trunk, palm_leaf)) for i in range(3)]
    # shrubby tamarisk (Tamarix nilotica): low, wider than tall, drooping sprays; planted as 2-3 stem thickets
    # r6 (nature: "smooth domed cushions"): split crown (PASS 6 core_scale: cards on the full shell over a
    # smaller dark core of leaf clumps), denser sprays, 3.2 m
    tams = [W.make_tree('Tamarisk%d' % i, height=3.2, crown_r=3.2, kind='tamarisk', seed=20 + i, crown_flat=0.95,
                        trunk_r=0.12, mats=(bark, tam_leaf), core_scale=0.7, card_density=1.6) for i in range(2)]
    # sycomore fig / broadleaf shade trees for the parks and groves
    sycT = W.make_tree('SycomoreT', height=11, crown_r=6.0, kind='broadleaf', seed=31,
                       mats=(bark, W.mat_leaf('SycLeaf', '#4E6230', 0.3, var_color='#647A3A')))
    for o in palms + tams + [sycT]:
        W.hide_template(o)
    veg = W.coll('Vegetation')
    rv = random.Random(11)
    # r5: island palms in irregular clumps (was 120 evenly scattered, which read as a regular row on the
    # village roofline in shot 4): 40 % fewer, grouped 1-6 per clump, jittered +-15 m, scale 0.7-1.2
    placed = 0; tries = 0
    while placed < 72 and tries < 4000:
        tries += 1
        cx_ = rv.uniform(-1500, -130); cy_ = rv.uniform(-150, 300)
        for j in range(rv.choice((1, 2, 3, 3, 4, 6))):
            x = cx_ + rv.uniform(-15, 15); y = cy_ + rv.uniform(-15, 15)
            h = float(height_fn(np.array([x]), np.array([y]))[0])
            if h > 2.4 and not (-720 < x < -480) and placed < 72:
                W.instance(rv.choice(palms + palms + tams), (x, y, h - 0.1), (rv.uniform(-0.05, 0.05), 0, rv.uniform(0, 6.3)),
                           rv.uniform(0.7, 1.2), veg)
                placed += 1
    # palm and tamarisk clumps on the island near the ramp foot (wind-shaped, in the lee of the courtyard wall)
    for (cx_, cy_, n_) in ((-150, 34, 4), (-162, -30, 3), (-138, -46, 3), (-185, 12, 3), (-128, 52, 2)):
        for j in range(n_):
            x = cx_ + rv.uniform(-7, 7); y = cy_ + rv.uniform(-7, 7)
            h = float(height_fn(np.array([x]), np.array([y]))[0])
            if h > 1.0:
                if j % 3 != 2:
                    W.instance(palms[j % 3], (x, y, h - 0.1), (0, 0, rv.uniform(0, 6.3)), rv.uniform(0.7, 1.0), veg)
                else:      # tamarisk thicket: 3 interlocking shrubs
                    for q in range(3):
                        W.instance(tams[q % 2], (x + rv.uniform(-2.2, 2.2), y + rv.uniform(-2.2, 2.2), h - 0.1),
                                   (rv.uniform(-0.1, 0.1), rv.uniform(-0.1, 0.1), rv.uniform(0, 6.3)), rv.uniform(0.7, 1.0), veg)
    for (gx, gy, gh, gs) in W.S['gardens']:
        for j in range(min(260, int(gs * gs / 100))):
            W.instance(rv.choice(palms + palms + [sycT]), (gx + rv.uniform(-gs / 2.3, gs / 2.3), gy + rv.uniform(-gs / 3, gs / 3), gh + 1.2),
                       (0, 0, rv.uniform(0, 6.3)), rv.uniform(0.8, 1.25), veg)
    # r5: the big parks (Brucheion parks, Paneion grove) read by HEIGHT in the grazing aerial: 16 tall date
    # palms (17-23 m, above the 2-3-storey houses) and 4 big sycomores (crown ~12 m) per park
    for (gx, gy, gh, gs) in W.S['gardens']:
        if gs < 150:
            continue
        for j in range(16):
            W.instance(rv.choice(palms), (gx + rv.uniform(-gs / 2.4, gs / 2.4), gy + rv.uniform(-gs / 3.2, gs / 3.2), gh + 1.2),
                       (rv.uniform(-0.06, 0.06), 0, rv.uniform(0, 6.3)), rv.uniform(1.45, 1.75), veg)
        for j in range(8):      # r6: 8 sycomores per park (was 4), crowns ~14-16 m
            W.instance(sycT, (gx + rv.uniform(-gs / 3, gs / 3), gy + rv.uniform(-gs / 4, gs / 4), gh + 1.2),
                       (0, 0, rv.uniform(0, 6.3)), rv.uniform(1.15, 1.35), veg)
    # r5: a row of date palms down the middle of the Canopic Way every 12 m
    for (x, y, h) in W.S.get('canopic_palms', []):
        W.instance(rv.choice(palms), (x, y, h - 0.3), (0, 0, rv.uniform(0, 6.3)), rv.uniform(1.0, 1.3), veg)
    for i in range(300):   # gardens and courtyards in the city
        x = rv.uniform(-2500, 2500); y = rv.uniform(-3200, -1480)
        h = float(height_fn(np.array([x]), np.array([y]))[0])
        if h > 2.5:
            W.instance(rv.choice(palms), (x, y, h - 0.1), (0, 0, rv.uniform(0, 6.3)), rv.uniform(0.8, 1.1), veg)
    for i in range(160):
        x = rv.uniform(820, 1700); y = rv.uniform(-1750, -1000)
        h = float(height_fn(np.array([x]), np.array([y]))[0])
        if h > 2.5:
            W.instance(rv.choice(palms), (x, y, h - 0.1), (0, 0, rv.uniform(0, 6.3)), rv.uniform(0.8, 1.1), veg)
    # palace parks of the Royal Quarter on Lochias (the open ground between the palaces, seen in the aerial):
    # irrigated beds under groves of date palms and sycomore figs
    pal_boxes = [(cx - w / 2 - 6, cy - d / 2 - 6, cx + w / 2 + 6, cy + d / 2 + 9) for (cx, cy, w, d) in W.S['palaces']]
    bed_c, bed_s = [], []
    placed = 0; tries = 0
    while placed < 520 and tries < 20000:
        tries += 1
        x = rv.uniform(840, 1260); y = rv.uniform(-1480, -880)
        if any(a <= x <= c and b <= y <= d_ for (a, b, c, d_) in pal_boxes):
            continue
        h = float(height_fn(np.array([x]), np.array([y]))[0])
        if h < 1.8:
            continue
        W.instance(rv.choice(palms + palms + [sycT]), (x, y, h - 0.1), (0, 0, rv.uniform(0, 6.3)), rv.uniform(0.85, 1.25), veg)
        if placed % 4 == 0:
            bed_c.append((x, y, h + 0.02)); bed_s.append((rv.uniform(10, 18), rv.uniform(8, 14), 0.3))
        placed += 1
    if bed_c:
        boxes_mesh('LochiasBeds', bed_c, bed_s, [math.radians(23)] * len(bed_c),
                   W.mat('ParkBeds', '#56602E', 0.95, var=0.5, var_scale=0.1, var_color='#6E5A3A'), collection=veg, bottom=False)

    # ---------------- ships ----------------
    build_ships(wood, sail, rope, lamp_m)

    build_sailors()

    # ---------------- gulls ----------------
    gc_ = W.coll('Gulls')
    # gulls circle at their cruise speed (~9-11 m/s): period = 2 pi r / v
    for tag, n, cx, cy, rr_, hh, sx in (('Gull', 14, (-40, 60), (-30, 70), (35, 95), (G + 25, G + 85), 0),
                                        ('GullSea', 7, (-270, -200), (95, 140), (10, 22), (7, 20), 0),
                                        ('GullRamp', 5, (-90, -50), (-20, 20), (12, 25), (G + 14, G + 30), 0)):
        for i in range(n):
            root, wings = W.make_bird('%s%d' % (tag, i), species='gull', collection=gc_)
            r = random.uniform(*rr_)
            W.fly_circle(root, wings, (random.uniform(*cx), random.uniform(*cy)), r, random.uniform(*hh),
                         period_s=2 * math.pi * r / random.uniform(8.5, 11.0), phase=random.uniform(0, 6.3),
                         glide=True, flap_hz=2.2)

    # ---------------- shots (60 s) ----------------
    LZ = G + 99.0  # lantern centre
    def rd(x):  # ramp deck height
        return G + RAMP_TOP * (x - RAMP_X0) / (RAMP_X1 - RAMP_X0)
    shots = [
        # 1 golden hour at ground level on the island's north shore: surf on the boulders, a fisherman, the
        # merchantman running east, the tower a white shaft 300 m off with the sun behind camera
        # r5: 24 mm (was 28) and a 9 deg pitch so the lantern and the (flatter) smoke plume have headroom;
        # the aim pans ~10 deg left during the truck/crane so the tower travels from near centre to the
        # right third (motion_check flagged the r4 move STATIC: subject travel 2.9 %)
        W.Shot('shore', 0, 9, [(0, (-306.0, 97.0, 2.6), (-54.2, 32.3, 43.8), 24),
                               (9, (-292.0, 70.0, 8.5), (-32.0, 72.3, 49.7), 24)],
               shake=0.015, setup=mk_setup('shore', elev=5.0, sun=4.4, kelvin=3500, sky=0.13, fog=(8000, 0.6, 400),
                                          exp=0.0, ocean=(-200, 300))),
        # 2 aerial reveal arc 400 m up, 1.5 km out to sea: island, Heptastadion, Great Harbour, city
        # r5: pitched 3.5 deg further down (the far city meets the top edge, no flat haze band) and the
        # arc closes in on the tower (end 15 % nearer) so the Pharos grows to ~20 % of the frame height
        W.Shot('aerial', 9, 10, [(0,) + _aerial_key((720, 1180, 400), (260, -1050, 0), 1.0) + (35,),
                                 (5,) + _aerial_key((330, 1330, 395), (200, -1080, 0), 0.925) + (35,),
                                 (10,) + _aerial_key((-120, 1350, 390), (130, -1100, 0), 0.85) + (35,)],
               # r6 (light): the land behind the city read darker (96) than the city's far edge (140): the fog
               # now starts at 2.9 km (just past the near city) with a 2 km scale and 1.9x the horizon-sky
               # colour, so distance brightens and desaturates (haze 145 behind the city -> ~155 at the top)
               setup=mk_setup('aerial', elev=3.5, sun=4.4, kelvin=3300, sky=0.13, fog=(2000, 0.95, 2900), exp=0.0,
                              ocean=(9000, 9000), far=(8000.0, 60000.0), sky_gain=1.9)),
        # 3 crane up the seaward (north) face: square -> octagon -> lantern; Tritons, inscription
        W.Shot('tiers', 19, 9, [(0, (17, 40, G + 1.8), (0, 14, G + 26), 24),
                                (4.5, (27, 33, G + 66), (8, 9, G + 72), 24),
                                (9, (23, 50, G + 98), (0, 0, G + 106), 24)],
               setup=mk_setup('tiers', elev=1.5, sun=5.5, kelvin=2700, sky=0.15, fog=(8000, 0.5, 400), exp=0.15)),
        # 4 keepers leading loaded donkeys up the ramp with firewood; sunset afterglow behind the tower
        W.Shot('ramp', 28, 9, [(0, (-88.0, -2.2, G + 4.9), (-104, 0.0, G + 3.0), 50),
                               (9, (-83.5, -0.6, G + 5.8), (-99.5, -0.2, G + 3.5), 50)],
               fstop=5.6, shake=0.02,
               setup=mk_setup('ramp', elev=-1.2, sun=0.0, kelvin=2400, sky=0.6, tw=(0.3, '#E09060', '#7080B0', '#2A3B6E', 1.0),
                              fog=(6000, 0.6, 300), exp=0.85, door_lamp=True, fog_col='#8A7E96')),
        # 5 lantern orbit: the fire is lit, embers rise, bronze Zeus lit from below
        W.Shot('ignite', 37, 7, [(0, (9.0, 12.0, G + 97.6), (0, 0, G + 96.6), 35),
                                 # r5: ends a little further out and wider (28 mm) so the sceptre tip has headroom
                                 (7, (52.0, 29.4, G + 102.0), (0, 0, G + 107.6), 28)],
               setup=mk_setup('ignite', elev=-4.0, sun=0.0, sky=0.45, tw=(0.8, '#C08060', '#4A5C92', '#1C2B4F', 0.7),
                              fog=(5000, 0.6, 300), fog_col='#4A5070', exp=0.0, fire=[(1, 0.0), (14, 0.0), (40, 0.3), (95, 1.0)],
                              lamps=0.4, glare=0.5, gulls=False, smoke=0.35, exp_lift=(1.0, 40, 95), fill=1100.0)),
        # 6 HERO: from a ship far out at blue hour, the beacon over the dark sea; a 25 m truck slides the
        # near merchantman's mast past the tower
        # r6 (cinema): a 1.0 deg pan west with the truck (target x -95 -> -164) so the tower drifts from
        # x 0.38 toward the left third instead of holding static (target x -95 -> -148)
        W.Shot('beacon', 44, 7, [(0, (343.4, 3048.3, 3.6), (-95, 0, 52), 125),
                                 (7, (318.6, 3051.7, 3.5), (-148, 0, 56), 150)],
               shake=0.08,
               setup=mk_setup('beacon', elev=-5.5, sun=0.0, sky=0.4, tw=(0.95, '#9A7E98', '#3A4C86', '#141E40', 0.4, 0.16),
                              fog=(7000, 0.6, 500), fog_col='#2A3358', exp=1.0, fire=[(1, 1.0)], fire_gain=3.7, lamps=1.2,
                              glare=1.0, ocean=(300, 2550), gulls=False, glow=1.0, glint=3.0e7, sea_rough=0.12)),
        # 7 closing: a slow arc round the burning tower at 420 m, the harbour lamps and the sleeping city
        # behind it, night sky in the upper third
        W.Shot('night_arc', 51, 9, [(0, (297, 297, 152), (0, -120, 108), 28),
                                    (4.5, (373, 194, 151), (0, -120, 109), 28),
                                    (9, (414, 73, 150), (0, -120, 110), 28)],
               setup=mk_setup('night_arc', elev=-8.0, sun=0.0, sky=0.55, tw=(1.0, '#2A2C5A', '#18234A', '#080D20', 0.2),
                              fog=(6000, 0.6, 400), fog_col='#141A34', exp=2.0, fire=[(1, 1.0)], fire_gain=2.0, lamps=1.6, glare=0.45,
                              gulls=False, glow=0.4, glint=2.0e6, ocean=(420, 300))),
    ]
    return shots


# =============================================================================
# per-shot lighting
# =============================================================================

def mk_setup(name, elev, sun, kelvin=3000, sky=0.12, tw=None, fog=(6000, 0.7, 300), exp=0.0,
             fire=None, lamps=0.0, glare=0.0, door_lamp=False, ocean=(250, 620), fire_gain=1.0,
             gulls=True, glow=0.0, glint=0.0, sea_rough=None, smoke=0.5, far=(5000.0, 14000.0), sky_mix=None,
             sky_gain=None, fog_col='#C8B8A0', exp_lift=None, fill=0.0):
    """Per-shot lighting. fog = (dist, maxf, start): sky-matched aerial perspective (set_fog's
    default sky_mix), so only the far distance hazes into the horizon colour behind it."""
    def _setup():
        sc = bpy.context.scene
        # r5: the smoke cards line up along the view in shot 1 (camera and Etesian drift both ESE) and the
        # fire is ~26 transparent layers deep: the toolkit's 8 transparent bounces rendered black cards
        sc.cycles.transparent_max_bounces = 32
        W.S['ocean'].location = (ocean[0] - 540, ocean[1] - 540, 0.0)
        W.set_sun(max(elev, -10), SUN_AZ, strength=sun, kelvin=kelvin)
        W.S['sky_bg'].inputs['Strength'].default_value = sky
        if tw:
            set_twilight(*tw)
        else:
            set_twilight(0.0, '#000000', '#000000', '#000000', 0.0)
        W.set_fog(dist=fog[0], color=fog_col, strength=1.0, maxf=fog[1], start=fog[2], far=far, sky_mix=sky_mix,
                  sky_gain=sky_gain)
        sc.view_settings.exposure = exp
        for f in EXP_KEY_FRAMES:      # clear any exposure ramp left by a previous shot
            try:
                sc.view_settings.keyframe_delete('exposure', frame=f)
            except (RuntimeError, TypeError):
                pass
        sc.view_settings.exposure = exp
        if exp_lift:                  # (lift EV, hold until frame, back to 0 by frame)
            ev, f_hold, f_end = exp_lift
            for f, v in ((1, exp + ev), (f_hold, exp + ev), (f_end, exp)):
                sc.view_settings.exposure = v
                sc.view_settings.keyframe_insert('exposure', frame=f)
        W.S['blue_fill'].data.energy = fill
        set_fire(fire or [(1, 0.0)], gain=fire_gain)
        W.S['lamp_mat'].node_tree.nodes['Emission'].inputs['Strength'].default_value = 60.0 * lamps
        for l in W.S['lamp_lights']:
            l.data.energy = l['base'] * lamps
        W.S['door_light'].data.energy = 300.0 if door_lamp or lamps > 0 else 0.0
        if 'glare' in W.S:
            W.S['glare'].inputs['Strength'].default_value = glare
            W.S['glare'].mute = glare <= 0
        W.coll('Gulls').hide_render = not gulls
        # billboards (smoke, beacon glow) face this shot's camera
        cam = bpy.data.objects.get('Cam_' + name)
        for ob in W.S.get('billboards', []):
            for c in ob.constraints:
                c.target = cam
        W.S['smoke_mat'].node_tree.nodes['card_alpha'].inputs[1].default_value = smoke
        gc = W.S['glow_card']
        gc.hide_render = glow <= 0
        W.S['glow_mat'].node_tree.nodes['card_emit'].inputs['Strength'].default_value = glow
        if cam is not None:
            sc.frame_set(1)
            cp = cam.matrix_world.translation
            d = Vector((cp.x, cp.y, 0)).normalized()
            gc.location = (d.x * 16.0, d.y * 16.0, FIRE_Z + 2.5)
        W.S['glint'].data.energy = glint
        for mname, r0 in W.S['water_rough'].items():
            m = bpy.data.materials[mname]
            for nd in m.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    nd.inputs['Roughness'].default_value = r0 if sea_rough is None else sea_rough
    return _setup


EXP_KEY_FRAMES = (1, 30, 40, 95)


def set_fire(env, nframes=300, gain=1.0):
    """Keyframe the fire level (0..1) with a 2-8 Hz flicker over the shot's frames."""
    rnd = random.Random(99)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    fr = [2.3, 3.7, 5.9, 7.6]

    def level(f):
        if f <= env[0][0]:
            return env[0][1]
        for (f0, a), (f1, b) in zip(env, env[1:]):
            if f0 <= f <= f1:
                t = (f - f0) / (f1 - f0)
                t = t * t * (3 - 2 * t)
                return a + (b - a) * t
        return env[-1][1]

    def flick(f, k=0):
        t = f / 24.0
        return 1.0 + sum(0.09 * math.sin(2 * math.pi * fr[i] * t + ph[i] + k) for i in range(4))

    # r6: toolkit flame_mat materials: per material (mat, body base, core base); the body ('emit_node') and
    # hot-core ('hot_node') emissions are keyed together, and the 4D noise W is re-keyed (the clear below
    # also removes flame_mat's own cycled flicker key)
    fmats = []
    for (fm, b_body, b_hot) in W.S['fire_mats']:
        fnt = fm.node_tree
        fnt.animation_data_clear()
        fmats.append((fnt, fnt.nodes[fm['emit_node']], fnt.nodes[fm['hot_node']], b_body, b_hot,
                      [nd for nd in fnt.nodes if nd.type == 'TEX_NOISE']))
    em_e = W.S['ember_emit']; nte = W.S['ember_mat'].node_tree
    nte.animation_data_clear()
    lights = W.S['fire_lights']
    for l in lights:
        l.data.animation_data_clear()
    for o in W.S['flames']:
        o.animation_data_clear()
    for f in range(0, nframes + 1, 2):
        lv0 = level(f)
        for j, o in enumerate(W.S['flames']):
            q = max(0.001, lv0) * flick(f, j * 0.9)
            o.scale = (0.4 + 0.6 * min(1, q), 0.4 + 0.6 * min(1, q), max(0.001, q))
            o.keyframe_insert('scale', frame=f)

        lv = level(f)
        fl = flick(f)
        for (fnt, e_body, e_hot, b_body, b_hot, _nz) in fmats:
            e_body.inputs['Strength'].default_value = b_body * gain * lv * fl
            e_body.inputs['Strength'].keyframe_insert('default_value', frame=f)
            e_hot.inputs['Strength'].default_value = b_hot * gain * lv * fl
            e_hot.inputs['Strength'].keyframe_insert('default_value', frame=f)
        em_e.inputs['Strength'].default_value = 18.0 * lv
        em_e.inputs['Strength'].keyframe_insert('default_value', frame=f)
        for i, l in enumerate(lights):
            l.data.energy = l['base'] * lv * flick(f, i * 1.7)
            l.data.keyframe_insert('energy', frame=f)
    for (fnt, e_body, e_hot, b_body, b_hot, nzs) in fmats:
        for k, noise in enumerate(nzs):
            noise.inputs['W'].default_value = 0.37 * k
            noise.inputs['W'].keyframe_insert('default_value', frame=0)
            noise.inputs['W'].default_value = 0.37 * k + nframes * 0.06
            noise.inputs['W'].keyframe_insert('default_value', frame=nframes)
        W._linear_fcurves(fnt)
    # hide fire meshes entirely when unlit (day shots)
    on = max(e[1] for e in env) > 0
    for o in W.S['fire_objs']:
        o.hide_render = not on


# =============================================================================
# components
# =============================================================================

def build_foam():
    xs = np.arange(-420, 520, 2.5); ys = np.arange(-330, 560, 2.5)
    X, Y = np.meshgrid(xs, ys)
    H = height_fn(X, Y)
    expo = np.clip((Y + 0.35 * X + 120) / 220.0, 0.12, 1.0)   # seaward (N/E) side gets the surf
    foam = np.clip(1 - np.abs(H + 0.6) / 1.9, 0, 1) ** 1.3 * expo
    ny, nx = X.shape
    idx = np.arange(nx * ny).reshape(ny, nx)
    keep = (np.maximum.reduce([foam[:-1, :-1], foam[:-1, 1:], foam[1:, 1:], foam[1:, :-1]]) > 0.02)
    a = idx[:-1, :-1][keep]; b = idx[:-1, 1:][keep]; c = idx[1:, 1:][keep]; d = idx[1:, :-1][keep]
    faces = np.stack([a, b, c, d], 1)
    used = np.unique(faces)
    remap = -np.ones(nx * ny, np.int64); remap[used] = np.arange(len(used))
    faces = remap[faces]
    verts = np.stack([X.ravel()[used], Y.ravel()[used], np.full(len(used), 0.32)], 1)
    me = bpy.data.meshes.new('Foam')
    me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
    me.loops.add(len(faces) * 4); me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * 4).astype(np.int32))
    me.update(calc_edges=True)
    at = me.attributes.new('foam', 'FLOAT', 'POINT')
    at.data.foreach_set('value', foam.ravel()[used].astype(np.float32))
    # material: white foam, alpha from depth attribute x animated noise
    m = W._new_mat('Foam')
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = W.hexc('#EEF0EC'); p.inputs['Roughness'].default_value = 0.9
    attr = n.new('ShaderNodeAttribute'); attr.attribute_name = 'foam'
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 0.12; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.65
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz.inputs['W'].default_value = 0; nz.inputs['W'].keyframe_insert('default_value', frame=0)
    nz.inputs['W'].default_value = 30; nz.inputs['W'].keyframe_insert('default_value', frame=1500)
    W._linear_fcurves(nt)
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(attr.outputs['Fac'], mul.inputs[0]); L.new(nz.outputs['Fac'], mul.inputs[1])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.22; mr.inputs['From Max'].default_value = 0.5
    L.new(mul.outputs[0], mr.inputs['Value'])
    tr = n.new('ShaderNodeBsdfTransparent')
    ms = n.new('ShaderNodeMixShader')
    L.new(mr.outputs['Result'], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(p.outputs[0], ms.inputs[2])
    W._finish_material(m, ms.outputs[0], True)
    me.materials.append(m)
    ob = bpy.data.objects.new('Foam', me)
    W.link(ob)


def _arc(cx, cy, rx, ry, a0, a1, n=18):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


# Hellenistic lapidary capitals as mono-line strokes in a 1-high box: (advance, [polylines]).
# Round letters (O, Theta, Omega) are small and float at mid-height; Sigma and Mu splay; Omega has feet;
# Pi has a short right leg; Alpha a straight bar.
GLYPHS = {
    'Α': (0.72, [[(0, 0), (0.36, 1), (0.72, 0)], [(0.17, 0.4), (0.55, 0.4)]]),
    'Δ': (0.72, [[(0, 0), (0.36, 1), (0.72, 0), (0, 0)]]),
    'Ε': (0.56, [[(0.56, 1), (0, 1), (0, 0), (0.56, 0)], [(0, 0.5), (0.42, 0.5)]]),
    'Ζ': (0.62, [[(0, 1), (0.62, 1)], [(0.31, 1), (0.31, 0)], [(0, 0), (0.62, 0)]]),
    'Θ': (0.7, [_arc(0.35, 0.55, 0.33, 0.42, 0, 360, 28), [(0.28, 0.55), (0.42, 0.55)]]),
    'Η': (0.62, [[(0, 0), (0, 1)], [(0.62, 0), (0.62, 1)], [(0, 0.5), (0.62, 0.5)]]),
    'Ι': (0.08, [[(0.04, 0), (0.04, 1)]]),
    'Κ': (0.6, [[(0, 0), (0, 1)], [(0.58, 1), (0.02, 0.5), (0.6, 0)]]),
    'Λ': (0.72, [[(0, 0), (0.36, 1), (0.72, 0)]]),
    'Μ': (0.86, [[(0, 0), (0.12, 1), (0.43, 0.35), (0.74, 1), (0.86, 0)]]),
    'Ν': (0.66, [[(0, 0), (0, 1), (0.66, 0), (0.66, 1)]]),
    'Ξ': (0.62, [[(0, 1), (0.62, 1)], [(0.12, 0.5), (0.5, 0.5)], [(0, 0), (0.62, 0)]]),
    'Ο': (0.62, [_arc(0.31, 0.55, 0.3, 0.38, 0, 360, 26)]),
    'Π': (0.66, [[(0, 0), (0, 1), (0.66, 1), (0.66, 0.3)]]),
    'Ρ': (0.56, [[(0, 0), (0, 1), (0.36, 1)] + _arc(0.36, 0.76, 0.2, 0.24, 90, -90, 10) + [(0, 0.52)]]),
    'Σ': (0.64, [[(0.64, 0.92), (0.02, 1), (0.38, 0.5), (0.02, 0), (0.64, 0.08)]]),
    'Τ': (0.66, [[(0, 1), (0.66, 1)], [(0.33, 1), (0.33, 0)]]),
    'Υ': (0.66, [[(0, 1), (0.33, 0.5), (0.66, 1)], [(0.33, 0.5), (0.33, 0)]]),
    'Φ': (0.76, [[(0.38, -0.02), (0.38, 1.02)], _arc(0.38, 0.55, 0.36, 0.26, 0, 360, 24)]),
    'Ω': (0.8, [[(0.02, 0.06), (0.24, 0.06)] + _arc(0.4, 0.52, 0.3, 0.42, 238, -58, 24) + [(0.56, 0.06), (0.78, 0.06)]]),
    ' ': (0.42, []),
}


def _seg_dist(PX, PY, a, b):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy + 1e-12
    t = np.clip(((PX - ax) * dx + (PY - ay) * dy) / L2, 0, 1)
    return np.hypot(PX - (ax + t * dx), PY - (ay + t * dy))


def build_inscription(tw):
    """Plaster skin flush with the north face carrying the two-line dedication as a texture: R = V-groove
    depth (bump), G = red paint (groove bottoms and the painted border lines)."""
    lines = ['ΣΩΣΤΡΑΤΟΣ ΔΕΞΙΦΑΝΟΥΣ ΚΝΙΔΙΟΣ', 'ΘΕΟΙΣ ΣΩΤΗΡΣΙΝ ΥΠΕΡ ΤΩΝ ΠΛΩΙΖΟΜΕΝΩΝ']
    BW, BH = 21.5, 3.4
    zb = T1_Z0 + 9.7
    px = 0.006
    nx, ny = int(BW / px), int(BH / px)
    depth = np.zeros((ny, nx), np.float32)
    paint = np.zeros((ny, nx), np.float32)
    cap = 0.62; sw = 0.075; track = 0.2
    for li, txt in enumerate(lines):
        adv = [GLYPHS.get(ch, GLYPHS[' '])[0] * cap for ch in txt]
        width = sum(adv) + track * (len(txt) - 1)
        x0 = (BW - width) / 2
        ybase = BH - 1.05 - li * 1.15
        for ch, w in zip(txt, adv):
            for pl in GLYPHS.get(ch, GLYPHS[' '])[1]:
                P = [(x0 + u * cap, ybase + v * cap) for (u, v) in pl]
                for a, b in zip(P, P[1:]):
                    i0 = max(0, int((min(a[0], b[0]) - sw) / px)); i1 = min(nx, int((max(a[0], b[0]) + sw) / px) + 1)
                    j0 = max(0, int((min(a[1], b[1]) - sw) / px)); j1 = min(ny, int((max(a[1], b[1]) + sw) / px) + 1)
                    if i1 <= i0 or j1 <= j0:
                        continue
                    PX, PY = np.meshgrid((np.arange(i0, i1) + 0.5) * px, (np.arange(j0, j1) + 0.5) * px)
                    d = np.clip(1.0 - _seg_dist(PX, PY, a, b) / (sw / 2), 0, 1)
                    depth[j0:j1, i0:i1] = np.maximum(depth[j0:j1, i0:i1], d)
            x0 += w + track
    paint = np.clip((depth - 0.25) / 0.3, 0, 1)
    for yb in (0.12, BH - 0.12):        # painted border lines
        j = int(yb / px)
        paint[j - 9:j + 9, int(0.1 / px):nx - int(0.1 / px)] = 1.0
    img = bpy.data.images.new('InscriptionMap', nx, ny, alpha=False, float_buffer=False)
    pix = np.zeros((ny, nx, 4), np.float32)
    pix[..., 0] = depth; pix[..., 1] = paint; pix[..., 3] = 1
    img.pixels.foreach_set(pix.ravel())
    img.pack()
    img.colorspace_settings.name = 'Non-Color'
    # material: weathered plaster, red paint in the grooves, V-groove bump
    m = W._new_mat('InscriptionPlaster')
    nt = m.node_tree; n = nt.nodes; L = nt.links
    tc = n.new('ShaderNodeTexCoord')
    it = n.new('ShaderNodeTexImage'); it.image = img; it.interpolation = 'Cubic'
    L.new(tc.outputs['UV'], it.inputs['Vector'])
    sp = n.new('ShaderNodeSeparateColor'); L.new(it.outputs['Color'], sp.inputs[0])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.2; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    pl = n.new('ShaderNodeValToRGB')
    pl.color_ramp.elements[0].color = W.hexc('#CFC3A6'); pl.color_ramp.elements[1].color = W.hexc('#E8E0CC')
    L.new(nz.outputs['Fac'], pl.inputs['Fac'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(sp.outputs['Green'], mx.inputs['Factor']); L.new(pl.outputs['Color'], mx.inputs['A'])
    mx.inputs['B'].default_value = W.hexc('#8A2A1C')
    inv = n.new('ShaderNodeMath'); inv.operation = 'MULTIPLY'; inv.inputs[1].default_value = -1.0
    L.new(sp.outputs['Red'], inv.inputs[0])
    bp = n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = 0.035; bp.inputs['Strength'].default_value = 1.0
    L.new(inv.outputs[0], bp.inputs['Height'])
    ao = n.new('ShaderNodeMath'); ao.operation = 'MULTIPLY_ADD'; ao.inputs[1].default_value = -0.35; ao.inputs[2].default_value = 1.0
    L.new(sp.outputs['Red'], ao.inputs[0])
    dk = n.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    L.new(mx.outputs['Result'], dk.inputs['A'])
    cmb = n.new('ShaderNodeCombineColor'); L.new(ao.outputs[0], cmb.inputs[0]); L.new(ao.outputs[0], cmb.inputs[1]); L.new(ao.outputs[0], cmb.inputs[2])
    L.new(cmb.outputs[0], dk.inputs['B'])
    bs = n.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = 0.8
    L.new(dk.outputs['Result'], bs.inputs['Base Color']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    W._finish_material(m, bs.outputs[0], fog=True)
    # flush quad on the battered face (follows t1_half at its top and bottom edges)
    bm = bmesh.new()
    za, zt = zb, zb + BH
    vs = [bm.verts.new(v) for v in ((BW / 2, t1_half(za) + 0.006, G + za), (-BW / 2, t1_half(za) + 0.006, G + za),
                                    (-BW / 2, t1_half(zt) + 0.006, G + zt), (BW / 2, t1_half(zt) + 0.006, G + zt))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = c
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    W.bm_to_obj('Inscription', bm, m, tw)


TRITON_TURN = 0.44


def t1_half(zrel):
    return T1_B0 / 2 - (T1_B0 - T1_B1) / 2 * (zrel - T1_Z0) / (T1_Z1 - T1_Z0)


def build_tower(lime, lime_plain, lime_weath, granite, bronze, paint_red, paint_blue, window_m, letters, pave, wall_m):
    tw = W.coll('Tower')
    # courtyard paving and enclosure wall (140 m square) with corner towers and plain merlons
    W.box('CourtPaving', (152, 152, 0.4), (0, 0, G - 0.15), pave, tw)
    hw = 70.0; th = 2.6; wh = 6.5
    segs = []
    segs.append(((0, hw), (2 * hw, th)))
    segs.append(((0, -hw), (2 * hw, th)))
    segs.append(((hw, 0), (th, 2 * hw)))
    gap = 6.5   # ramp passes through the west gate
    segs.append(((-hw, (hw + gap) / 2), (th, hw - gap)))
    segs.append(((-hw, -(hw + gap) / 2), (th, hw - gap)))
    for (cx, cy), (sx, sy) in segs:
        W.box('CourtWall', (sx, sy, wh), (cx, cy, G + wh / 2 - 0.2), wall_m, tw)
        L = max(sx, sy)
        W.merlons('Merlons', L - 2, 'X' if sx > sy else 'Y', 0, (cx, cy, G + wh - 0.2), wall_m, h=1.1, w=1.0, gap=1.0,
                  depth=th * 0.45, stepped=False, collection=tw)
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.box('CornerTower', (9, 9, 10), (sx * hw, sy * hw, G + 4.8), wall_m, tw)
            W.box('CornerTowerCap', (9.8, 9.8, 0.6), (sx * hw, sy * hw, G + 10.0), lime_plain, tw)
    # gate piers framing the ramp
    for sy in (-1, 1):
        W.box('GatePier', (4, 2.5, 9), (-hw, sy * (gap / 2 + 1.25), G + 4.3), wall_m, tw)

    # podium 60 x 60 x 7 with granite base course and moulded top
    W.box('PodiumBase', (61.2, 61.2, 1.0), (0, 0, G + 0.5), granite, tw)
    W.battered_box('Podium', 60, 60, POD_H - 1.6, 88.5, (0, 0, G + 1.0), lime_weath, tw)
    W.box('PodiumCornice', (61.0, 61.0, 0.7), (0, 0, G + POD_H - 0.35), lime_plain, tw)
    W.box('PodiumParapet', (60.4, 0.7, 1.0), (0, 29.85, G + POD_H + 0.5), lime_plain, tw)
    W.box('PodiumParapet', (60.4, 0.7, 1.0), (0, -29.85, G + POD_H + 0.5), lime_plain, tw)
    W.box('PodiumParapet', (0.7, 60.4, 1.0), (29.85, 0, G + POD_H + 0.5), lime_plain, tw)
    W.box('PodiumParapet', (0.7, 26.0, 1.0), (-29.85, 17.2, G + POD_H + 0.5), lime_plain, tw)
    W.box('PodiumParapet', (0.7, 26.0, 1.0), (-29.85, -17.2, G + POD_H + 0.5), lime_plain, tw)
    # stair up the podium on the south side (people's access)
    for i in range(14):
        W.box('PodiumStair', (8, 1.0, 0.5 * (i + 1)), (0, -30.5 - 13.5 + i * 1.0, G + 0.25 * (i + 1)), lime_plain, tw)

    # tier 1: square, battered 30 -> 26.5, 57 m
    batter = math.degrees(math.atan((T1_Z1 - T1_Z0) / ((T1_B0 - T1_B1) / 2)))
    W.battered_box('Tier1', T1_B0, T1_B0, T1_Z1 - T1_Z0, batter, (0, 0, G + T1_Z0), lime, tw)
    W.box('Tier1Plinth', (T1_B0 + 0.8, T1_B0 + 0.8, 1.2), (0, 0, G + T1_Z0 + 0.6), granite, tw)
    # slit windows (0.6 x 1.4) with granite lintels, ~9 levels, sparse (faces mostly blank)
    wc, ws, wr, lc, ls, lr = [], [], [], [], [], []
    levels = np.arange(T1_Z0 + 7.5, T1_Z1 - 3.5, 5.6)
    for li, z in enumerate(levels):
        hlf = t1_half(z + 0.7)
        offs = [-6.0] if li % 2 == 0 else [5.0]
        if li % 3 == 2:
            offs = [-9.0, 9.0]
        for face, (nx, ny) in enumerate([(0, 1), (1, 0), (0, -1), (-1, 0)]):
            for o in offs:
                if face == 3 and li == 0 and abs(o) < 5:
                    continue
                # r5: no slit through the dedication panel (north face, T1_Z0 + 9.7 .. + 13.1): keep the
                # window box (+-0.7 m) and its lintel 0.6 m clear of the band
                if face == 0 and (T1_Z0 + 9.7 - 0.6 - 0.9) < z < (T1_Z0 + 13.1 + 0.6 + 0.7) and abs(o) < 11.5:
                    continue
                tx, ty = -ny, nx
                cx = nx * (hlf - 0.02) + tx * o; cy = ny * (hlf - 0.02) + ty * o
                rot = math.atan2(ty, tx)
                wc.append((cx, cy, G + z)); ws.append((0.5, 0.16, 1.4)); wr.append(rot)
                lc.append((cx + nx * 0.01, cy + ny * 0.01, G + z + 1.4)); ls.append((0.8, 0.14, 0.25)); lr.append(rot)
    boxes_mesh('Tier1Windows', wc, ws, wr, window_m, collection=tw, bottom=False)
    boxes_mesh('Tier1Lintels', lc, ls, lr, granite, collection=tw, bottom=False)
    # entrance on the west face at the ramp head (granite frame)
    hlf = t1_half(RAMP_TOP + 2)
    W.box('DoorDark', (0.3, 2.4, 4.2), (-hlf - 0.05, 0, G + RAMP_TOP + 2.1), window_m, tw)
    W.box('DoorJambN', (0.6, 0.55, 4.8), (-hlf - 0.2, 1.48, G + RAMP_TOP + 2.4), granite, tw)
    W.box('DoorJambS', (0.6, 0.55, 4.8), (-hlf - 0.2, -1.48, G + RAMP_TOP + 2.4), granite, tw)
    W.box('DoorLintel', (0.7, 4.2, 0.8), (-hlf - 0.25, 0, G + RAMP_TOP + 5.2), granite, tw)
    # cornice of tier 1 (painted red band), terrace parapet, corner acroteria with Tritons
    W.box('T1Architrave', (T1_B1 + 0.3, T1_B1 + 0.3, 0.9), (0, 0, G + T1_Z1 + 0.45), lime_plain, tw)
    W.box('T1Frieze', (T1_B1 + 0.45, T1_B1 + 0.45, 0.35), (0, 0, G + T1_Z1 + 0.6), paint_red, tw)
    W.box('T1Cornice', (28.0, 28.0, 0.7), (0, 0, G + T1_Z1 + 1.25), lime_plain, tw)
    W.box('T1CorniceBlue', (28.06, 28.06, 0.12), (0, 0, G + T1_Z1 + 1.0), paint_blue, tw)
    for s in (-1, 1):
        W.box('T1Parapet', (27.6, 0.6, 1.2), (0, s * 13.5, G + COR_Z1 + 0.6), lime_plain, tw)
        W.box('T1Parapet', (0.6, 27.6, 1.2), (s * 13.5, 0, G + COR_Z1 + 0.6), lime_plain, tw)
    triton = make_triton(bronze, 1.05, 'TritonT')
    W.hide_template(triton)
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.box('Acroterion', (2.3, 2.3, 1.65), (sx * 12.5, sy * 12.5, G + COR_Z1 + 0.825), lime_plain, tw)
            # r5: the NE (north-seaward) corner instance was read in pure profile from the shot-3 crane;
            # an extra 25 deg toward the camera side gives the torso and raised arms a three-quarter read
            rz = face_rot(sx, sy)
            if sy > 0:
                rz = (0, 0, rz[2] + TRITON_TURN * sx)
            W.instance(triton, (sx * 12.5, sy * 12.5, G + COR_Z1 + 1.65), rz, 1.0, tw)
    # inscription on the seaward (north) face: V-cut mono-line Hellenistic capitals with red paint in the
    # grooves, in a plaster skin flush with the battered wall (Lucian: cut in the stone, plastered over)
    try:
        build_inscription(tw)
    except Exception as e:
        print('inscription failed', e)

    # tier 2: octagon, 18 -> 16.5 across flats
    ngon_prism('Tier2', 9.0, 8.25, G + T2_Z0, G + T2_Z1 - 1.0, lime, collection=tw)
    ngon_prism('Tier2Base', 9.5, 9.5, G + T2_Z0, G + T2_Z0 + 0.8, lime_plain, collection=tw)
    ngon_prism('Tier2Cornice', 9.2, 9.2, G + T2_Z1 - 1.0, G + T2_Z1 - 0.5, paint_red, collection=tw)
    ngon_prism('Tier2Cornice2', 9.6, 9.6, G + T2_Z1 - 0.5, G + T2_Z1, lime_plain, collection=tw)
    wc, ws, wr, lc, ls, lr = [], [], [], [], [], []
    for li, z in enumerate(np.arange(T2_Z0 + 4.5, T2_Z1 - 4, 5.5)):
        ap = 9.0 - 0.75 * (z + 0.7 - T2_Z0) / (T2_Z1 - T2_Z0)
        for k in range(8):
            if (k + li) % 2:
                continue
            ang = k * math.pi / 4
            nx, ny = math.cos(ang), math.sin(ang)
            cx, cy = nx * (ap - 0.02), ny * (ap - 0.02)
            rot = ang + math.pi / 2
            wc.append((cx, cy, G + z)); ws.append((0.55, 0.16, 1.3)); wr.append(rot)
            lc.append((cx + nx * 0.03, cy + ny * 0.03, G + z + 1.3)); ls.append((1.0, 0.16, 0.3)); lr.append(rot)
    boxes_mesh('Tier2Windows', wc, ws, wr, window_m, collection=tw, bottom=False)
    boxes_mesh('Tier2Lintels', lc, ls, lr, granite, collection=tw, bottom=False)

    # tier 3: columned cylindrical lantern, 9 m dia, 10 m
    W.lathe('LanternStylobate', [(4.75, G + T3_Z0), (4.75, G + T3_Z0 + 0.6), (0.0, G + T3_Z0 + 0.6)], segs=40, mat=granite, collection=tw)
    col = W.column_mesh('LanternColT', 7.3, 0.42, 0.36, flutes=16, flute_depth=0.05, rings=8, mat=granite)
    cap = W.lathe('LanternCapT', [(0.36, 0), (0.5, 0.25), (0.6, 0.4), (0.6, 0.6), (0.0, 0.6)], segs=16, mat=lime_plain)
    base = W.lathe('LanternBaseT', [(0.6, 0), (0.6, 0.2), (0.48, 0.32), (0.0, 0.32)], segs=16, mat=lime_plain)
    for o in (col, cap, base):
        W.hide_template(o)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        x, y = 4.0 * math.cos(a), 4.0 * math.sin(a)
        W.instance(base, (x, y, G + T3_Z0 + 0.6), collection=tw)
        W.instance(col, (x, y, G + T3_Z0 + 0.92), collection=tw)
        W.instance(cap, (x, y, G + T3_Z0 + 8.22), collection=tw)
    W.lathe('LanternEntab', [(3.4, G + T3_Z0 + 8.82), (4.7, G + T3_Z0 + 8.82), (4.7, G + T3_Z0 + 9.4),
                             (4.95, G + T3_Z0 + 9.6), (4.95, G + T3_Z1), (0.0, G + T3_Z1)], segs=40, mat=lime_plain, collection=tw)
    # conical cap 9 -> 3 m, statue plinth
    W.lathe('LanternCap', [(4.6, G + T3_Z1), (4.4, G + T3_Z1 + 0.6), (2.6, G + CAP_Z1 - 1.2), (1.5, G + CAP_Z1),
                           (0.0, G + CAP_Z1)], segs=40, mat=lime, collection=tw)
    W.lathe('StatuePlinth', [(1.55, G + CAP_Z1), (1.55, G + CAP_Z1 + 0.25), (1.3, G + CAP_Z1 + 0.4), (1.3, G + CAP_Z1 + 1.0),
                             (1.45, G + CAP_Z1 + 1.15), (1.45, G + CAP_Z1 + 1.3), (0.0, G + CAP_Z1 + 1.3)], segs=24, mat=granite, collection=tw)
    zeus = make_zeus(bronze, STATUE_H / 1.78)
    zeus.location = (0, 0, G + CAP_Z1 + 1.3)
    zeus.rotation_euler = face_rot(0.7, 0.7)   # facing NE, out to sea


def build_ramp(mat_arc, mat_top):
    """Inclined ramp on arches from the west, through the courtyard gate, to the raised entrance."""
    rc = W.coll('Ramp')
    L = RAMP_X1 - RAMP_X0
    width = 5.2
    def deck(s):
        return G + RAMP_TOP * s / L
    span = 7.0; pier = 1.8
    s = 0.0
    while s < L - 0.1:
        s1 = min(L, s + pier + span)
        z0, z1 = deck(s), deck(s1)
        bottom = G - 0.5
        over_podium = RAMP_X0 + s1 > -31.0
        r = span / 2
        spring = min(z0, z1) - 1.3 - r
        full = s1 - s > pier + span - 0.1 and s1 < L - 0.1
        if spring > G + 1.2 and not over_podium and full:
            arc = [(pier + r + r * math.cos(math.pi - math.pi * k / 12), spring + r * math.sin(math.pi - math.pi * k / 12))
                   for k in range(1, 12)]
            pts = [(0.0, bottom), (pier, bottom), (pier, spring)] + arc + [(s1 - s, spring), (s1 - s, z1), (0.0, z0)]
        else:
            pts = [(0.0, bottom), (s1 - s, bottom), (s1 - s, z1), (0.0, z0)]
        extrude_profile('RampSeg', pts, width, (RAMP_X0 + s, 0, 0), 0.0, mat_arc, rc)
        s = s1
    # parapets
    for sy in (-1, 1):
        s0 = 0.0 if sy > 0 else 24.0     # the low first stretch is open on the south side
        pts = [(s0, deck(s0)), (L, G + RAMP_TOP), (L, G + RAMP_TOP + 1.0), (s0, deck(s0) + 1.0)]
        extrude_profile('RampParapet', pts, 0.45, (RAMP_X0, sy * (width / 2 - 0.22), 0), 0.0, mat_arc, rc)
    for k in range(int(L / 3)):    # paving joints across the deck (darker setts every 3 m)
        x = RAMP_X0 + 1.5 + k * 3.0
        W.box('RampJoint', (0.12, width - 1.0, 0.05), (x, 0, deck(x - RAMP_X0) + 0.12), mat_arc, rc)
    # deck paving surface
    pts = [(0, G + 0.02), (L, G + RAMP_TOP + 0.02), (L, G + RAMP_TOP + 0.12), (0, G + 0.12)]
    deck_m = W.mat('RampPaving', '#CFC3A8', 0.85, var=0.18, var_scale=0.7, var_color='#A8987A', bump=0.35, bump_scale=4,
                   dirt=0.0)
    extrude_profile('RampDeck', pts, width - 0.9, (RAMP_X0, 0, 0), 0.0, deck_m, rc)
    # landing at the door
    W.box('RampLanding', (2.4, width, 0.6), (RAMP_X1 + 0.2, 0, G + RAMP_TOP - 0.3), mat_top, rc)


def build_fire(bronze, granite):
    fc = W.coll('Fire')
    # hearth (stone basin with bronze rim) and wood pile
    W.lathe('Hearth', [(2.1, G + T3_Z0 + 0.6), (2.2, G + T3_Z0 + 1.0), (2.0, G + T3_Z0 + 1.05), (1.8, G + T3_Z0 + 0.95),
                       (0.0, G + T3_Z0 + 0.95)], segs=24, mat=granite, collection=fc)
    W.lathe('HearthRim', [(2.22, G + T3_Z0 + 0.98), (2.26, G + T3_Z0 + 1.08), (2.0, G + T3_Z0 + 1.08)], segs=24, mat=bronze, collection=fc)
    logm = W.mat('Charred', '#2A1E16', 0.9, var=0.3, var_scale=10, var_color='#5A3A22')
    bm = bmesh.new()
    for i in range(14):
        a = random.uniform(0, math.pi)
        r = random.uniform(0.2, 1.5)
        c = Vector((random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), FIRE_Z + 0.15 + 0.12 * (i % 4)))
        d = Vector((math.cos(a), math.sin(a), random.uniform(-0.1, 0.1))) * r
        W._tube(bm, [c - d, c + d], [0.1, 0.09], 6)
    W.bm_to_obj('Logs', bm, logm, fc)
    # r6: toolkit flame material (PASS 6 W.flame_mat): a ragged heat field from Generated Z + 4D noise drives the
    # FLAME_RAMP colour (#A0280A -> #FF8A30 orange tips -> #FFF4DC), a body emission (~1.2, keeps the tongues
    # saturated orange under AgX) and a hot-core emission (~30, ~2x the AgX clip, so the core clips and blooms)
    # where heat > 0.75; tips fade in alpha, noise valleys are transparent, silhouettes fade by facing.
    m = W.flame_mat('Fire', strength=1.2, core_strength=30.0, core_from=0.82)   # 0.82: core 13 % of the fire (0.75: 17 %)
    W.S['fire_mats'] = [(m, 1.2, 30.0)]
    # r6: curved, twisting toolkit flame tongues (W.flame_tongues, port of 04's add_flames) instead of the r5
    # straight lathe cones: 9 body tongues round the hearth plus 3 tall thin licking tongues
    objs = W.flame_tongues('Flame', (0, 0, FIRE_Z + 0.1), n=9, h=(2.0, 3.8), r=(0.45, 1.0), mat=m, seed=71,
                           spread=(1.35, 1.35), collection=fc)
    objs += W.flame_tongues('Tongue', (0, 0, FIRE_Z + 0.4), n=3, h=(4.2, 5.4), r=(0.22, 0.32), mat=m, seed=72,
                            spread=(0.6, 0.6), collection=fc)
    for _ in range(66):         # keep the global random stream as in r5 (the lathes drew 66 numbers)
        random.random()
    # hot inner tongue: a second, hotter flame_mat (body 2.0, core 40) so the centre of the fire clips white
    cm = W.flame_mat('FireCore', strength=2.0, core_strength=40.0)
    W.S['fire_mats'].append((cm, 2.0, 40.0))
    core = W.lathe('FireCoreTongue', [(0.001, 0), (0.42, 0.25), (0.36, 1.0), (0.18, 2.0), (0.0, 2.9)], segs=12, mat=cm,
                   collection=fc)
    core.location = (0, 0, FIRE_Z + 0.2)
    objs.append(core)
    W.S['flames'] = list(objs)
    # embers rising out between the columns
    me = W._new_mat('Ember')
    ee = me.node_tree.nodes.new('ShaderNodeEmission')
    ee.inputs['Color'].default_value = W.hexc('#FF9A3A'); ee.inputs['Strength'].default_value = 0.0
    W._finish_material(me, ee.outputs[0], fog=False)
    W.S['ember_mat'] = me; W.S['ember_emit'] = ee
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.02)
    et = W.bm_to_obj('EmberT', bm, me, fc); W.hide_template(et)
    for i in range(12):
        e = W.instance(et, (0, 0, 0), collection=fc)
        a = random.uniform(0, 6.3); a2 = a + random.uniform(-0.5, 0.5)
        period = random.uniform(40, 90)
        p0 = (0.6 * math.cos(a), 0.6 * math.sin(a), FIRE_Z + 1.5)
        p1 = (5.5 * math.cos(a2), 5.5 * math.sin(a2), G + T3_Z0 + 7.5)
        p2 = (6.8 * math.cos(a2 + 0.3), 6.8 * math.sin(a2 + 0.3), G + CAP_Z1 + random.uniform(2, 8))
        off = random.uniform(0, period)
        for f, p in ((1 - off, p0), (1 - off + period * 0.4, p1), (1 - off + period, p2)):
            e.location = p; e.keyframe_insert('location', frame=f)
        for fcv in W.fcurves_of(e):
            fcv.modifiers.new('CYCLES')
            for kp in fcv.keyframe_points:
                kp.interpolation = 'LINEAR'
        objs.append(e)
    W.S['fire_objs'] = objs
    # point lights: core (fire), spill lights just outside the colonnade that light the cap & statue from below
    lights = []
    ld = bpy.data.lights.new('FireCore', 'POINT'); ld.color = W.blackbody_rgb(1900); ld.shadow_soft_size = 1.2
    lo = bpy.data.objects.new('FireCore', ld); lo.location = (0, 0, FIRE_Z + 1.4); W.link(lo, fc)
    lo['base'] = 3000.0; lights.append(lo)      # r4: -40 % so the flame reads brighter than the stone it lights
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ld = bpy.data.lights.new('FireSpill', 'POINT'); ld.color = W.blackbody_rgb(1850); ld.shadow_soft_size = 1.0
        lo = bpy.data.objects.new('FireSpill', ld); lo.location = (6.6 * math.cos(a), 6.6 * math.sin(a), G + T3_Z0 + 7.6)
        W.link(lo, fc); lo['base'] = 300.0; lights.append(lo)
    # glow escaping above the entablature round the cap: lights the bronze Zeus from below
    for k in range(4):
        a = k * math.pi / 2
        ld = bpy.data.lights.new('StatueUplight', 'SPOT'); ld.color = W.blackbody_rgb(1900); ld.shadow_soft_size = 0.3
        ld.spot_size = math.radians(16); ld.spot_blend = 0.6
        lo = bpy.data.objects.new('StatueUplight', ld); lo.location = (9.0 * math.cos(a), 9.0 * math.sin(a), G + CAP_Z1 - 1.0)
        dv = Vector((0, 0, G + CAP_Z1 + 4.6)) - lo.location
        lo.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
        W.link(lo, fc); lo['base'] = 2500.0; lights.append(lo)
    W.S['fire_lights'] = lights
    # an oil lamp at the entrance door
    ld = bpy.data.lights.new('DoorLamp', 'POINT'); ld.color = W.blackbody_rgb(1900); ld.shadow_soft_size = 0.2
    lo = bpy.data.objects.new('DoorLamp', ld); lo.location = (RAMP_X1 - 2.0, 1.9, G + RAMP_TOP + 2.6); W.link(lo, fc)
    ld.energy = 0.0
    W.S['door_light'] = lo
    # camera-invisible, glossy-only sphere light at the lantern: draws the beacon's glitter path on the
    # night sea without lighting the masonry or appearing as a disc
    ld = bpy.data.lights.new('BeaconGlint', 'POINT'); ld.color = W.blackbody_rgb(1900); ld.shadow_soft_size = 3.0
    lo = bpy.data.objects.new('BeaconGlint', ld); lo.location = (0, 0, FIRE_Z + 1.5); W.link(lo, fc)
    for v in ('visible_camera', 'visible_diffuse', 'visible_transmission', 'visible_volume_scatter'):
        if hasattr(lo, v):
            setattr(lo, v, False)
    ld.energy = 0.0
    W.S['glint'] = lo
    # cool 8000 K blue-hour sky fill (camera-invisible) above the entablature on the seaward side: keeps the
    # colonnade out of pure black before the fire catches in shot 5
    ld = bpy.data.lights.new('BlueFill', 'AREA'); ld.color = W.blackbody_rgb(8000); ld.size = 6.0; ld.energy = 0.0
    lo = bpy.data.objects.new('BlueFill', ld); lo.location = (11.0, 15.0, G + CAP_Z1 + 4.0); W.link(lo, fc)
    lo.rotation_euler = (Vector((0, 0, G + T3_Z0 + 4.0)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
    if hasattr(lo, 'visible_camera'):
        lo.visible_camera = False
    W.S['blue_fill'] = lo


def _card_mat(name, color, alpha, emit=0.0, scale=1.6):
    """Transparent card: noisy, radially and vertically faded diffuse (smoke) or additive emission (glow)."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    # radial falloff from card centre (generated X, Z: the card lies in its local XZ plane)
    cx = n.new('ShaderNodeMath'); cx.operation = 'SUBTRACT'; cx.inputs[1].default_value = 0.5; L.new(sep.outputs['X'], cx.inputs[0])
    cy = n.new('ShaderNodeMath'); cy.operation = 'SUBTRACT'; cy.inputs[1].default_value = 0.5; L.new(sep.outputs['Z'], cy.inputs[0])
    cm = n.new('ShaderNodeCombineXYZ'); L.new(cx.outputs[0], cm.inputs[0]); L.new(cy.outputs[0], cm.inputs[1])
    ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cm.outputs[0], ln.inputs[0])
    rad = n.new('ShaderNodeMapRange'); rad.inputs['From Min'].default_value = 0.0; rad.inputs['From Max'].default_value = 0.5
    rad.inputs['To Min'].default_value = 1.0; rad.inputs['To Max'].default_value = 0.0
    L.new(ln.outputs['Value'], rad.inputs['Value'])
    rp = n.new('ShaderNodeMath'); rp.operation = 'POWER'; rp.inputs[1].default_value = 1.6
    L.new(rad.outputs['Result'], rp.inputs[0])
    a = rp.outputs[0]
    if emit <= 0:
        nz = n.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
        nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 5
        sv = n.new('ShaderNodeMapping'); sv.inputs['Scale'].default_value = (1.0, 1.0, 0.8)
        L.new(tc.outputs['Generated'], sv.inputs['Vector']); L.new(sv.outputs[0], nz.inputs['Vector'])
        nz.inputs['W'].default_value = 0; nz.inputs['W'].keyframe_insert('default_value', frame=0)
        nz.inputs['W'].default_value = 6; nz.inputs['W'].keyframe_insert('default_value', frame=1500)
        W._linear_fcurves(nt)
        mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.4; mr.inputs['From Max'].default_value = 0.72
        L.new(nz.outputs['Fac'], mr.inputs['Value'])
        mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mu.inputs[0]); L.new(a, mu.inputs[1])
        a = mu.outputs[0]
    k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = alpha; k.name = 'card_alpha'
    L.new(a, k.inputs[0])
    tr = n.new('ShaderNodeBsdfTransparent')
    if emit > 0:
        # additive glow: transparent + emission weighted by the falloff (squared for a soft core)
        sq = n.new('ShaderNodeMath'); sq.operation = 'POWER'; sq.inputs[1].default_value = 2.2
        L.new(k.outputs[0], sq.inputs[0])
        em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = W.hexc(color); em.name = 'card_emit'
        em.inputs['Strength'].default_value = emit
        ad = n.new('ShaderNodeAddShader')
        L.new(tr.outputs[0], ad.inputs[0])
        mz = n.new('ShaderNodeMixShader'); L.new(sq.outputs[0], mz.inputs[0])
        blk = n.new('ShaderNodeEmission'); blk.inputs['Strength'].default_value = 0.0
        L.new(blk.outputs[0], mz.inputs[1]); L.new(em.outputs[0], mz.inputs[2])
        L.new(mz.outputs[0], ad.inputs[1])
        W._finish_material(m, ad.outputs[0], fog=False)
    else:
        df = n.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = W.hexc(color)
        ms = n.new('ShaderNodeMixShader')
        L.new(k.outputs[0], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(df.outputs[0], ms.inputs[2])
        W._finish_material(m, ms.outputs[0], fog=False)   # the fog mix is opaque: it would square the card
    return m


def _billboard(name, size, loc, mat, coll):
    """Vertical card (XZ plane) that turns about Z to face the shot camera (target set per shot)."""
    bm = bmesh.new()
    w, h = size
    vs = [bm.verts.new(v) for v in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = c
    ob = W.bm_to_obj(name, bm, mat, coll)
    ob.location = loc
    c = ob.constraints.new('LOCKED_TRACK'); c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'
    for v in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
        if hasattr(ob, v):
            setattr(ob, v, False)
    W.S.setdefault('billboards', []).append(ob)
    return ob


def build_smoke():
    """Thin wood-smoke plume drifting ESE on the Etesian wind, as camera-facing transparent cards
    (no volume), plus an additive glow card round the lantern for the far night shots."""
    fc = W.coll('Fire')
    sm = _card_mat('SmokeCard', '#8E8882', 0.5, scale=1.4)
    W.S['smoke_mat'] = sm
    rr = random.Random(21)
    z0 = G + T3_Z0 + 8.0
    cards = []
    for j in range(11):
        t = j / 10.0
        # r5: the plume bends further over in the Etesian wind (rise 62 -> 48 m, drift 60 -> 80 m), so with
        # the 24 mm shot-1 framing it keeps ~8 % headroom (a 34 m rise was tried: seen end-on from the
        # shot-1 camera, which also looks ESE, the plume collapsed into one puff)
        off = Vector((0.95, -0.3, 0)) * (80.0 * t ** 1.3)
        sz = 9.0 + 24.0 * t
        loc = off + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), z0 + 6.0 + 48.0 * t ** 0.85))
        cards.append(_billboard('Smoke%d' % j, (sz * 1.3, sz), loc, sm, fc))
    W.S['smoke_cards'] = cards
    gm = _card_mat('BeaconGlow', '#FF9A40', 1.0, emit=1.0)
    W.S['glow_mat'] = gm
    W.S['glow_card'] = _billboard('BeaconGlowCard', (48.0, 48.0), (0, 0, FIRE_Z + 2.5), gm, fc)


def build_heptastadion(wall_m, lime_plain):
    hc = W.coll('Heptastadion')
    # quay walls along both sides of the mole, bridges over the two channels
    for sx in (-1, 1):
        for (y0, y1) in [(-60, -455), (-485, -1015), (-1045, -1440)]:
            W.box('MoleQuay', (2.0, y0 - y1, 3.4), (-600 + sx * 100, (y0 + y1) / 2, 1.2), wall_m, hc)
    for yc in (-470, -1030):
        W.box('BridgeDeck', (196, 34, 1.4), (-600, yc, 3.4), lime_plain, hc)
        for i in range(-6, 7):
            W.box('BridgePier', (4.0, 34, 3.5), (-600 + i * 16, yc, 1.0), wall_m, hc)
    # road and a few roadside buildings on the mole
    W.box('MoleRoad', (14, 1380, 0.2), (-600, -750, 2.65), W.mat('Road', '#B9AA8A', 0.9, var=0.1, var_scale=0.1), hc)


def build_city(house_m, roof_tile, lime_plain, granite, lamp_m):
    cc = W.coll('City')
    rnd = np.random.default_rng(21)
    # Hippodamian grid (main axis ~ENE-WSW)
    th = math.radians(23.0)
    U, V = np.meshgrid(np.arange(-3600, 3600, 23.0), np.arange(-3000, 3000, 23.0))
    U = U.ravel(); V = V.ravel()
    street_u = (np.mod(U, 23.0 * 9) < 23.0); street_v = (np.mod(V, 23.0 * 7) < 23.0)
    CW_V = 276.0   # Canopic Way (main E-W avenue) and the cross street (Street of the Soma)
    keep = ~(street_u | street_v) & (np.abs(V - CW_V) > 20) & (np.abs(U) > 14)
    X = U * math.cos(th) - V * math.sin(th) + 0.0
    Y = U * math.sin(th) + V * math.cos(th) - 2300.0
    X, Y = X[keep], Y[keep]
    X = X + rnd.uniform(-3, 3, len(X)); Y = Y + rnd.uniform(-3, 3, len(Y))
    H = height_fn(X, Y)
    shore = -1430 + 45 * W.fbm(X, X * 0.5, 0.006, 4, seed=3)
    ok = (Y < shore - 35) & (H > 2.0) & (Y > -4200) & (np.abs(X) < 3800)
    ok &= ~((X > 750) & (X < 1800) & (Y > -1800))        # royal quarter placed separately
    ok &= ~(np.hypot(X + 1900, Y + 2450) < 140)          # Serapeum precinct
    ok &= ~((X > -720) & (X < -480) & (Y > -1520))       # mole
    far = np.hypot(X, Y + 1500)
    ok &= rnd.uniform(0, 1, len(X)) < np.clip(1.3 - far / 3500, 0.35, 1.0)
    X, Y, H = X[ok], Y[ok], H[ok]
    # gardens, groves and sanctuaries: clear the houses where they sit
    rg_ = np.random.default_rng(77)
    gx = rg_.uniform(-2600, 2600, 700); gy = rg_.uniform(-3300, -1550, 700)
    gh = height_fn(gx, gy)
    okg = gh > 2.2
    gx, gy, gh = gx[okg][:200], gy[okg][:200], gh[okg][:200]
    gs = rg_.uniform(35, 80, len(gx))
    # Brucheion palace parks and the Paneion grove (Strabo 17.1.9-10): a few large planted parks
    parks = np.array([(1150, -1800, 170), (1450, -1800, 160), (700, -1710, 180), (420, -1700, 160),
                      (120, -1710, 180), (-250, -1710, 160), (-160, -2200, 220)], float)
    gx = np.concatenate([gx, parks[:, 0]]); gy = np.concatenate([gy, parks[:, 1]])
    gh = np.concatenate([gh, height_fn(parks[:, 0], parks[:, 1])]); gs = np.concatenate([gs, parks[:, 2]])
    from scipy.spatial import cKDTree as _T  # noqa
    tr = _T(np.stack([gx, gy], 1))
    dd, ii = tr.query(np.stack([X, Y], 1))
    clear = dd > gs[ii] * 0.5
    X, Y, H = X[clear], Y[clear], H[clear]
    N = len(X)
    sx = rnd.uniform(9, 19, N); sy = rnd.uniform(9, 19, N); sz = rnd.uniform(6, 12, N)
    centers = np.stack([X, Y, H - 2.0], 1)
    sizes = np.stack([sx, sy, sz + 2.0], 1)
    rot = np.full(N, th) + rnd.choice([0, 0, math.pi / 2], N) * 0
    # neighbourhood-coherent tones (whitewashed quarters vs. ochre / mud-plaster quarters) + per-house jitter
    hood = W.fbm(X, Y, 0.0025, 2, seed=9)
    midx = np.where(hood > 0.12, rnd.choice([1, 3, 3, 2], N), np.where(hood < -0.12, rnd.choice([0, 4, 4, 0], N), rnd.choice([0, 1, 2, 4], N)))
    boxes_mesh('CityHouses', centers, sizes, rot, house_m, midx, cc, bottom=False)
    print('CITY houses', N)
    # colonnaded Canopic Way (~30 m wide) and the Street of the Soma: porticoes = roof slab on posts
    def avenue(points_u, points_v):
        AX = points_u * math.cos(th) - points_v * math.sin(th); AY = points_u * math.sin(th) + points_v * math.cos(th) - 2300.0
        AH = height_fn(AX, AY)
        sh_ = -1430 + 45 * W.fbm(AX, AX * 0.5, 0.006, 4, seed=3)
        okA = (AY < sh_ - 40) & (AH > 2.0) & ~((AX > 750) & (AX < 1800) & (AY > -1800))
        return AX[okA], AY[okA], AH[okA]
    posts_c, posts_s, roof_c, roof_s, roof_r = [], [], [], [], []
    uu = np.arange(-3500, 3500, 5.0)
    for off in (-16.5, 16.5):
        AX, AY, AH = avenue(uu, np.full(len(uu), CW_V + off))
        posts_c += list(zip(AX, AY, AH - 0.5)); posts_s += [(0.8, 0.8, 7.0)] * len(AX)
        roof_c += list(zip(AX + 3.0 * math.sin(th) * np.sign(off), AY - 3.0 * math.cos(th) * np.sign(off), AH + 6.4))
        roof_s += [(5.2, 7.0, 1.4)] * len(AX); roof_r += [th] * len(AX)
    vv = np.arange(-2200, 2200, 5.0)
    for off in (-11.0, 11.0):
        AX, AY, AH = avenue(np.full(len(vv), off), vv)
        posts_c += list(zip(AX, AY, AH - 0.5)); posts_s += [(0.8, 0.8, 7.0)] * len(AX)
        roof_c += list(zip(AX + 3.0 * math.cos(th) * np.sign(off), AY + 3.0 * math.sin(th) * np.sign(off), AH + 6.4))
        roof_s += [(5.2, 7.0, 0.9)] * len(AX); roof_r += [th] * len(AX)
    boxes_mesh('ColonnadePosts', posts_c, posts_s, [th] * len(posts_c), lime_plain, collection=cc, bottom=False)
    boxes_mesh('ColonnadeRoofs', roof_c, roof_s, roof_r, roof_tile, collection=cc)
    # paved avenue surfaces
    AX, AY, AH = avenue(np.arange(-3500, 3500, 20.0), np.full(350, CW_V))
    boxes_mesh('CanopicPaving', list(zip(AX, AY, AH - 0.3)), [(20.5, 27, 0.9)] * len(AX), [th] * len(AX),
               W.mat('AvenuePaving', '#E2D6BA', 0.7, var=0.08, var_scale=0.05), collection=cc, bottom=False)
    AX, AY, AH = avenue(np.arange(-3500, 3500, 12.0), np.full(len(np.arange(-3500, 3500, 12.0)), CW_V))
    W.S['canopic_palms'] = list(zip(AX, AY, AH))
    # gardens / sacred groves inside the blocks (green patches, palms placed on them later)
    boxes_mesh('Gardens', np.stack([gx, gy, gh + 0.2], 1), np.stack([gs, gs * rnd.uniform(0.6, 1.0, len(gx)), np.full(len(gx), 1.2)], 1),
               np.full(len(gx), th), W.mat('GardenBedsCity', '#5E6A34', 0.95, var=0.25, var_scale=0.06, var_color='#6E6A3A', bump=0.3, bump_scale=2), collection=cc, bottom=False)
    W.S['gardens'] = list(zip(gx, gy, gh, gs))
    # night: a few lit windows / lamps on the houses (emissive), only shown at blue hour & night
    li = rnd.uniform(0, 1, N) < 0.08
    lc = np.stack([X[li] + sx[li] * 0.5 * np.cos(th), Y[li] + sx[li] * 0.5 * np.sin(th), H[li] + rnd.uniform(1.5, 5, li.sum())], 1)
    boxes_mesh('CityLamps', lc, np.tile([1.4, 1.4, 1.6], (li.sum(), 1)), np.full(li.sum(), th), lamp_m, collection=cc)

    # village on Pharos island (fishermen, sailors, the Isis Pharia sanctuary)
    IX = rnd.uniform(-1700, -190, 2500); IY = rnd.uniform(-250, 420, 2500)
    IH = height_fn(IX, IY)
    okI = (IH > 2.6) & ~((IX > -720) & (IX < -480)) & (rnd.uniform(0, 1, 2500) < 0.75)
    IX, IY, IH = IX[okI], IY[okI], IH[okI]
    n_ = len(IX)
    boxes_mesh('IslandHouses', np.stack([IX, IY, IH - 1.5], 1),
               np.stack([rnd.uniform(6, 12, n_), rnd.uniform(6, 12, n_), rnd.uniform(5, 8, n_)], 1),
               np.full(n_, th) + rnd.uniform(-0.15, 0.15, n_), house_m, rnd.choice([0, 1, 3, 4], n_), cc, bottom=False)
    temple(cc, -1050, 120, 16, 28, 8.0, lime_plain, roof_tile, math.radians(10))
    # public buildings of the Brucheion (Mouseion, gymnasium porticoes, Sema precinct)
    for (bx, by, bw, bd, bh) in [(-150, -1850, 110, 70, 16), (350, -1950, 160, 40, 13), (-650, -2050, 90, 90, 15),
                                 (700, -2150, 120, 60, 14), (100, -2350, 140, 90, 18)]:
        bz = float(height_fn(np.array([bx]), np.array([by]))[0])
        o = W.box('PublicBldg', (bw, bd, bh + 2), (bx, by, bz + bh / 2 - 1), house_m[4], cc)
        o.rotation_euler = (0, 0, th)
        o2 = W.box('PublicRoof', (bw - 6, bd - 6, 2.5), (bx, by, bz + bh + 1.2), roof_tile, cc)
        o2.rotation_euler = (0, 0, th)
    # Royal Quarter on Cape Lochias and along the shore: peristyle palaces (2-storey), gardens
    colT = W.column_mesh('PalaceColT', 5.0, 0.32, 0.27, flutes=12, rings=4, mat=lime_plain)
    W.hide_template(colT)
    # palace gardens: irrigated soil beds with vines and herbs (no lawns in Ptolemaic Egypt)
    W.S['lawn'] = W.mat('GardenBeds', '#6A5638', 0.95, var=0.45, var_scale=0.15, var_color='#4C5C2C', bump=0.35, bump_scale=3)
    pal = [(1050, -960, 50, 36), (1080, -1090, 60, 40), (1000, -1250, 46, 34), (1130, -1300, 40, 34),
           (980, -1400, 60, 40), (1150, -1430, 40, 50), (1300, -1520, 70, 44), (1480, -1560, 60, 40),
           (1650, -1600, 66, 46), (850, -1530, 50, 40), (1050, -1600, 44, 36), (1250, -1680, 50, 40)]
    lamp_pts = []
    W.S['palaces'] = pal
    for i, (cx, cy, w, d) in enumerate(pal):
        z = float(height_fn(np.array([cx]), np.array([cy]))[0])
        h = 12.0 if i % 3 else 15.0
        t = 9.0
        for (bx, by, sw, sd) in [(0, d / 2 - t / 2, w, t), (0, -d / 2 + t / 2, w, t), (w / 2 - t / 2, 0, t, d - 2 * t), (-w / 2 + t / 2, 0, t, d - 2 * t)]:
            W.box('Palace', (sw, sd, h + 2), (cx + bx, cy + by, z + h / 2 - 1), house_m[i % 2], cc)
            W.box('PalaceCornice', (sw + 0.6, sd + 0.6, 0.6), (cx + bx, cy + by, z + h), lime_plain, cc)
            W.box('PalaceRoof', (sw - 1.0, sd - 1.0, 1.6), (cx + bx, cy + by, z + h + 1.0), roof_tile, cc)
        W.box('PalaceGarden', (w - 2 * t - 1, d - 2 * t - 1, 0.4), (cx, cy, z + 0.15), W.S['lawn'], cc)
        # inner peristyle colonnade
        nx_ = int((w - 2 * t) / 4)
        for k in range(nx_):
            x = cx - w / 2 + t + 2 + k * 4
            for yy in (cy - d / 2 + t + 1.5, cy + d / 2 - t - 1.5):
                W.instance(colT, (x, yy, z), collection=cc)
        # seaward portico (north side)
        for k in range(int(w / 4)):
            W.instance(colT, (cx - w / 2 + 2 + k * 4, cy + d / 2 + 2.5, z), collection=cc)
        W.box('PorticoRoof', (w, 5, 0.8), (cx, cy + d / 2 + 2.5, z + 5.4), lime_plain, cc)
        lamp_pts.append((cx, cy + d / 2 + 2.6, z + 3.5))
    # Antirhodos islet with a small palace
    z = float(height_fn(np.array([620.0]), np.array([-1180.0]))[0])
    W.box('AntirhodosPalace', (36, 24, 10), (620, -1180, z + 4), house_m[0], cc)
    W.box('AntirhodosRoof', (37, 25, 0.6), (620, -1180, z + 9.2), lime_plain, cc)
    # temples: Serapeum (SW, on its hill) and a harbour temple (Poseidon) near the Great Harbour
    temple(cc, -1900, -2450, 26, 60, 12.0, lime_plain, roof_tile, math.radians(23))
    temple(cc, 300, -1500, 20, 38, 10.0, lime_plain, roof_tile, math.radians(23))
    # quays of the Great Harbour (south shore)
    for x0 in range(-460, 760, 60):
        y = -1430 + 45 * float(W.fbm(np.array([x0 + 30.0]), np.array([(x0 + 30.0) * 0.5]), 0.006, 4, seed=3)[0]) + 6
        W.box('Quay', (60, 12, 3.4), (x0 + 30, y, 1.2), lime_plain, cc)
        if (x0 // 60) % 2 == 0:
            W.box('Warehouse', (52, 14, 7), (x0 + 30, y - 18, 3.6), house_m[1], cc)
            W.box('WarehouseRoof', (53, 15, 1.2), (x0 + 30, y - 18, 7.4), roof_tile, cc)
        lamp_pts.append((x0 + 30, y - 2, 4.0))
    for y in range(-120, -1400, -80):
        lamp_pts.append((-497, y, 4.5))
    boxes_mesh('QuayLamps', [(p[0], p[1], p[2]) for p in lamp_pts], np.tile([0.6, 0.6, 0.9], (len(lamp_pts), 1)),
               None, lamp_m, collection=cc)
    # a few real point lights for harbour glow on the water
    W.S['lamp_lights'] = []
    for p in lamp_pts[::3]:
        ld = bpy.data.lights.new('HarbourLamp', 'POINT'); ld.color = W.blackbody_rgb(1900); ld.shadow_soft_size = 0.5
        lo = bpy.data.objects.new('HarbourLamp', ld); lo.location = p; W.link(lo, cc)
        lo['base'] = 1500.0; ld.energy = 0.0
        W.S['lamp_lights'].append(lo)


def temple(cc, cx, cy, w, l, colh, lime_plain, roof_tile, rot):
    z = float(height_fn(np.array([cx]), np.array([cy]))[0])
    root = bpy.data.objects.new('Temple', None); W.link(root, cc)
    root.location = (cx, cy, z); root.rotation_euler = (0, 0, rot)
    parts = [W.box('TStylobate', (w + 4, l + 4, 3.0), (0, 0, 0.5), lime_plain, cc),
             W.box('TCella', (w - 7, l - 10, colh), (0, 0, 2.0 + colh / 2), lime_plain, cc),
             W.box('TEntab', (w + 1, l + 1, 2.2), (0, 0, 2.0 + colh + 1.1), lime_plain, cc)]
    pr = W.prism_x('TRoof', l + 1.5, w + 1.5, w * 0.16, (0, 0, 2.0 + colh + 2.2), roof_tile, cc)
    pr.rotation_euler = (0, 0, math.pi / 2)
    parts.append(pr)
    colT = W.column_mesh('TColT', colh, 0.75, 0.62, flutes=16, rings=4, mat=lime_plain)
    W.hide_template(colT)
    nw, nl = 6, 11
    for i in range(nw):
        for j in range(nl):
            if 0 < i < nw - 1 and 0 < j < nl - 1:
                continue
            x = -w / 2 + 1 + i * (w - 2) / (nw - 1); y = -l / 2 + 1 + j * (l - 2) / (nl - 1)
            parts.append(W.instance(colT, (x, y, 2.0), collection=cc))
    for p in parts:
        p.parent = root


def dress_merchant(tpl, L, sailed, wood, rope):
    """Add Hellenistic merchantman details to the toolkit hull: goose-neck (chenoskiskos) stern post,
    wales, after-deckhouse, forestay and brails on the square sail (bow +X, as make_boat)."""
    beam, depth, sheer = L * 0.22, L * 0.07, 0.08
    hz = -depth * 0.55
    parts = []
    def gun(t, side):
        w = beam / 2 * (math.sin(math.pi * t) ** 0.55) + 0.02
        rise = sheer * L * 0.2 * ((2 * t - 1) ** 2)
        d = depth * (0.3 + 0.7 * math.sin(math.pi * t) ** 0.4)
        return Vector(((t - 0.5) * L, side * (w + 0.04), hz + rise + d))
    bm = bmesh.new()
    for side in (-1, 1):
        for dz in (0.0, -0.45):
            pts = [gun(t, side) + Vector((0, 0, dz)) for t in np.linspace(0.03, 0.97, 16)]
            W._tube(bm, pts, [0.09] * len(pts), 5)
    # goose-neck stern ornament curling forward over the stern
    st = gun(0.0, 0) + Vector((0.2, 0, -0.1))
    neck = [st + Vector(v) for v in [(0, 0, 0), (-0.5, 0, 0.9), (-0.55, 0, 1.9), (-0.2, 0, 2.6), (0.35, 0, 2.75), (0.6, 0, 2.5)]]
    W._tube(bm, neck, [0.22, 0.2, 0.17, 0.15, 0.13, 0.1], 8)
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.2,
                              matrix=Matrix.Translation(neck[-1] + Vector((0.12, 0, -0.05))) @ Matrix.Diagonal((1.6, 0.8, 0.8, 1)))
    # stem post at the bow
    bw = gun(1.0, 0)
    W._tube(bm, [bw + Vector((-0.2, 0, -0.2)), bw + Vector((0.35, 0, 0.9)), bw + Vector((0.3, 0, 1.4))], [0.16, 0.13, 0.1], 6)
    parts.append(W.bm_to_obj(tpl.name + '_orn', bm, wood, smooth=True))
    parts.append(W.box(tpl.name + '_cabin', (L * 0.14, beam * 0.5, 1.3), (-L * 0.33, 0, hz + depth * 0.9), wood))
    if sailed:
        mast_h = L * 0.6; sw, sh = L * 0.55, mast_h * 0.55; top = mast_h * 0.95
        bm = bmesh.new()
        for k in range(1, 8):
            yy = (k / 8 - 0.5) * sw
            i = k / 8
            pts = []
            for j in np.linspace(0, 1, 7):
                bil = 0.9 * math.sin(math.pi * i) * math.sin(math.pi * j)
                pts.append((0.3 + bil + 0.06, yy, top - j * sh))
            W._tube(bm, pts, [0.03] * 7, 4)
        W._tube(bm, [(0.1, 0, mast_h), (L * 0.5, 0, hz + depth + 0.6)], [0.03, 0.03], 4)       # forestay
        for side in (-1, 1):
            W._tube(bm, [(0.0, 0, mast_h), (-L * 0.1, side * beam * 0.48, hz + depth)], [0.025, 0.025], 4)  # shrouds
        parts.append(W.bm_to_obj(tpl.name + '_rig', bm, rope, smooth=True))
    return W.join([tpl] + parts, tpl.name)


def build_ships(wood, sail, rope, lamp_m):
    sc = W.coll('Ships')
    mats = dict(wood=wood, sail=sail, rope=rope)
    lampT = W.box('ShipLampT', (0.4, 0.4, 0.5), (0, 0, 0), lamp_m, sc)
    W.hide_template(lampT)
    merchT = [W.make_boat('MerchT%d' % i, 'merchant', L, mats=mats, sail=s, collection=sc)
              for i, (L, s) in enumerate([(24, True), (20, False), (28, False)])]
    galT = [W.make_boat('GalleyT%d' % i, 'galley', L, mats=mats, sail=False, oars=n, collection=sc)
            for i, (L, n) in enumerate([(36, 22), (42, 26)])]
    merchT = [dress_merchant(t, L, sl, wood, rope) for t, (L, sl) in zip(merchT, [(24, True), (20, False), (28, False)])]
    for o in merchT + galT:
        W.hide_template(o)

    def put(tpl, x, y, az, lamp=True, scale=1.0):
        o = W.instance(tpl, (x, y, 0.3), heading_rot(az), scale, sc)
        if lamp:
            a = math.radians(90 - az)
            L = tpl.dimensions.x * 0.45
            W.instance(lampT, (x - L * math.cos(a), y - L * math.sin(a), 2.2), collection=sc)
        return o
    rnd = random.Random(31)
    # Great Harbour anchorage and quays
    for i in range(26):
        x = rnd.uniform(-450, 850); y = rnd.uniform(-1360, -300)
        h = float(height_fn(np.array([x]), np.array([y]))[0])
        if h > -3:
            continue
        put(rnd.choice(merchT[1:] + merchT[1:] + galT), x, y, rnd.choice([30, 40, 210, 220]) + rnd.uniform(-8, 8))
    for y in range(-200, -1350, -95):   # moored along the Heptastadion east quay
        put(rnd.choice(merchT[1:]), -478, y + rnd.uniform(-10, 10), 180 + rnd.uniform(-3, 3))
    # royal fleet galleys near Lochias
    for i in range(5):
        put(galT[i % 2], 760 + i * 24, -820 - i * 18, 200)
    # ships under sail entering / leaving
    s1 = put(merchT[0], 420, 520, 210)
    s2 = put(merchT[0], -900, 900, 120, scale=0.9)
    # r6 (cinema, shot 2): two merchantmen under sail in the lower-left third of the aerial as scale and
    # depth markers on the otherwise unbroken harbour water, running SSW for the harbour mouth at ~2.5 m/s
    # (sails square to the drone, so they read as sails, not edge-on slivers); big grain-ship size (x1.6)
    for (x, y, az) in ((520, 150, 205), (330, 340, 215)):
        o = put(merchT[0], x, y, az, lamp=False, scale=1.6)
        o.keyframe_insert('location', frame=1)
        o.location = (x + 25 * math.sin(math.radians(az)), y + 25 * math.cos(math.radians(az)), 0.3)
        o.keyframe_insert('location', frame=241)
        W._linear_fcurves(o)
    # shot 1 foreground merchantman crossing the frame, gulls following
    # hero merchantman running east along the island's north shore (shot 1 background)
    hero = W.instance(merchT[0], (-95, 152, 0.55), heading_rot(100), 1.0, sc)
    hero.keyframe_insert('location', frame=1)
    hero.location = (-95 + 1.2 * 9 * math.sin(math.radians(100)), 152 + 1.2 * 9 * math.cos(math.radians(100)), 0.55)
    hero.keyframe_insert('location', frame=217)
    W._linear_fcurves(hero)
    for fcv in W.fcurves_of(hero):
        if fcv.data_path == 'location' and fcv.array_index == 2:
            md = fcv.modifiers.new('NOISE'); md.scale = 50; md.strength = 0.35
    # shot 6 silhouettes: ships at anchor / under oars between the far camera and the tower
    for (x, y, az, t) in [(305, 2630, 265, merchT[0]), (160, 2160, 80, galT[1]), (205, 1560, 235, merchT[0]),
                          (60, 1250, 100, merchT[1]), (95, 1900, 300, merchT[2])]:
        put(t, x, y, az)
    # sailors on the hero ship
    W.S['hero_ship'] = hero


def build_sailors():
    pc = W.coll('People')
    sailorsT = W.S['sailorsT']
    rnd = random.Random(6)
    # sailors on the hero merchantman (parented so they sail with it)
    hero = W.S['hero_ship']
    for i, (sx, sy) in enumerate([(-8.5, 0.6), (-6.5, -1.2), (5.0, 1.0)]):
        s = W.instance(sailorsT[i % 2], (sx, sy, -0.25), (0, 0, rnd.uniform(0, 6.3)), 1.0, pc)
        s.parent = hero


def make_basket(name, mat, collection=None, r=0.24, h=0.3):
    b = W.lathe(name, [(r * 0.7, 0), (r, h * 0.6), (r * 1.05, h), (r * 0.98, h), (r * 0.92, h * 0.62), (r * 0.62, 0.03),
                       (0.0, 0.03)], segs=14, mat=mat, collection=collection)
    return b


def build_ground_groups(pc, mc, firewood, wood_bundle, greek_skin, egy_skin):
    """Figures off the ramp doing something, in small groups (shot 4 background, shot 1 foreground)."""
    def gz(x, y):
        return float(height_fn(np.array([x]), np.array([y]))[0])
    wick = W.mat('Wicker', '#A08452', 0.9, var=0.3, var_scale=40, var_color='#7A6238', bump=0.5, bump_scale=60)
    W.S['wicker'] = wick
    # two men talking at the ramp foot (one greets), a third listening
    for i, (x, y, fx, fy, pose, gar) in enumerate([(-128.0, -9.0, 1, 0.25, 'greet', 'himation'),
                                                   (-126.6, -8.6, -1, -0.25, 'hand_on_hip', 'exomis'),
                                                   (-127.2, -10.1, 0.3, 1, None, 'kilt')]):
        p = W.make_person('Talker%d' % i, height=RNG.uniform(1.62, 1.74), skin=RNG.choice(greek_skin if i < 2 else egy_skin),
                          garment=gar, cloth=['#9E3B2E', '#C9BBA0', '#F1ECDF'][i], beard=i == 0,
                          hair_style=['greek_short', 'cropped', 'shaved'][i], pose=pose, sandals=i < 2,
                          mats_cache=mc, collection=pc, seed=70 + i)
        p.location = (x, y, gz(x, y)); p.rotation_euler = face_rot(fx, fy)
    # a woodpile at the ramp foot: a keeper lifts a bundle from it, another stands by with a rope
    for j in range(7):
        b = wood_bundle('Woodpile%d' % j)
        b.location = (-129.5 + 0.0 * j, 6.0 + 0.24 * (j % 4) - 0.36, gz(-129.5, 6.0) + 0.09 + 0.2 * (j // 4))
        b.rotation_euler = (0, 0, 0.05 * (j % 3))
    p = W.make_person('Loader0', 1.7, skin=RNG.choice(egy_skin), garment='exomis', cloth='#C9BBA0', hair_style='shaved',
                      sandals=True, mats_cache=mc, collection=pc, seed=80)
    p.location = (-128.2, 4.6, gz(-128.2, 4.6)); p.rotation_euler = face_rot(-0.6, 1)
    W.hold(wood_bundle('LoaderLoad0'), p, side='L', pose='front', offset=(0.0, -0.1, 0.0), rot=(0, 0, 0))
    # a fisherman with a basket on his back-hand walking home from the shore
    p = W.make_person('FisherWalk', 1.66, skin=RNG.choice(egy_skin), garment='loincloth', cloth='#D8CDB4',
                      hair_style='cropped', mats_cache=mc, collection=pc, seed=82)
    W.hold(make_basket('FisherBasket', wick, pc), p, side='L', pose='carry', offset=(0, 0, -0.32))
    bm = bmesh.new(); W._tube(bm, [(0, 0, -0.2), (0, 0, 3.2)], [0.018, 0.008], 5)
    rodo = W.bm_to_obj('FisherRod', bm, W.mat('RodWood', '#6A5236', 0.8), pc)
    W.hold(rodo, p, side='R', pose='shoulder', offset=(0, 0.05, 0.05), rot=(math.radians(-70), 0, 0))
    W.walk(p, [(-140.0, -16.0, gz(-140.0, -16.0)), (-131.0, -13.0, gz(-131.0, -13.0))], speed=0.9, seed=82)
    # shot 1: a fisherman on the north shore with his rod out over the surf, basket at his feet
    fx, fy = -268.0, 78.5
    p = W.make_person('Fisherman', 1.68, skin='#7A4E33', garment='loincloth', cloth='#D8CDB4', hair_style='cropped',
                      mats_cache=mc, collection=pc, seed=84)
    p.location = (fx, fy, gz(fx, fy)); p.rotation_euler = face_rot(0.25, 1)
    bm = bmesh.new(); W._tube(bm, [(0, 0, -0.3), (0, 0, 4.2)], [0.02, 0.008], 5)
    rod = W.bm_to_obj('FisherRod1', bm, W.mat('RodWood', '#6A5236', 0.8), pc)
    W.hold(rod, p, side='R', pose='front', offset=(0, 0, 0), rot=(math.radians(-55), 0, 0))
    bk = make_basket('FisherBasket1', wick, pc); bk.location = (fx + 0.55, fy - 0.3, gz(fx + 0.55, fy - 0.3))
    W.S['fisherman'] = p


def build_people(firewood, rope_m):
    pc = W.coll('People')
    mc = {}
    greek_skin = ['#B98B66', '#A87A58', '#C29A74']
    egy_skin = ['#8D5A3B', '#7A4E33', '#9A6644']
    cols = ['#E6DCC6', '#9E3B2E', '#D9A441', '#3E5C8A', '#E6DCC6', '#C9BBA0']

    def deck(x):
        if x < RAMP_X0:
            return float(height_fn(np.array([x]), np.array([0.0]))[0]) + 0.05
        return G + RAMP_TOP * (x - RAMP_X0) / (RAMP_X1 - RAMP_X0) + 0.12

    def path(x0, x1, y, n=6):
        return [(x0 + (x1 - x0) * k / n, y, deck(x0 + (x1 - x0) * k / n)) for k in range(n + 1)]

    def wood_bundle(name, n=5, L=1.15, r=0.05):
        bm = bmesh.new()
        rr = random.Random(hash(name) & 0xffff)
        for j in range(n):
            a = 2 * math.pi * j / n
            o = Vector((0, r * 1.25 * math.cos(a), r * 1.25 * math.sin(a))) if j else Vector((0, 0, 0))
            d = rr.uniform(-0.08, 0.08)
            W._tube(bm, [o + Vector((-L / 2 + d, 0, 0)), o + Vector((L / 2 + d, 0, 0))], [r * rr.uniform(0.8, 1.1)] * 2, 6)
        for sx in (-0.3, 0.3):    # two cord ties
            W._tube(bm, [Vector((sx, 0, -r * 2.6)), Vector((sx, 0, r * 2.6))], [0.012, 0.012], 4)
        return W.bm_to_obj(name, bm, firewood, pc)

    # rope template: unit length along +Y, stretched hand -> donkey muzzle by a Stretch To constraint
    bm = bmesh.new()
    W._tube(bm, [(0, 0, 0), (0, 0.5, -0.06), (0, 1.0, 0)], [0.012, 0.012, 0.012], 5)
    rope_me = W.bm_to_obj('LeadRopeT', bm, rope_m, pc).data
    bpy.data.objects.remove(bpy.data.objects['LeadRopeT'])

    # keepers in exomis tunics, each leading a donkey loaded with firewood up the ramp (director's
    # decision); keepers carry a bundle on the shoulder in the far hand and the lead rope in the near hand
    walkers = []
    v = 0.85
    for i, x0 in enumerate([-124.0, -116.5, -109.0, -101.5]):
        y = 0.55 if i % 2 else 0.15
        p = W.make_person('Keeper%d' % i, height=RNG.uniform(1.62, 1.74), skin=RNG.choice(egy_skin + greek_skin),
                          garment='exomis', cloth=RNG.choice(['#E6DCC6', '#C9BBA0', '#B8A688']), beard=i % 2 == 0,
                          headgear=[None, 'pilos', None, None][i], headgear_color='#8A7A5E', sandals=True,
                          hair_style=['cropped', 'greek_short', 'shaved', 'cropped'][i],
                          mats_cache=mc, collection=pc, seed=10 + i)
        W.hold(wood_bundle('KeeperLoad%d' % i), p, side='R', pose='shoulder', offset=(0.0, 0.05, -0.06),
               rot=(0, 0, math.pi / 2))
        W.hold(None, p, side='L', pose='carry')
        W.walk(p, path(x0, x0 + 11.0, y), speed=v, seed=i)
        # r5 (people): the rope hand is no longer a dead-straight arm: forearm a little forward with a
        # bent elbow, and a damped swing (+-0.12 rad, ~1.5 s gait cycle) so the arm moves with the walk
        arm, el = W._arm_objs(p, 'L')
        ph = 9 * i
        for k, f in enumerate((1 - ph, 1 - ph + 18, 1 - ph + 36)):
            arm.rotation_euler = (-0.26 + (0.3, -0.3, 0.3)[k], 0.06, 0.0)   # r6: +-0.3 rad (was 0.12)
            arm.keyframe_insert('rotation_euler', frame=f)
        for fcv in W.fcurves_of(arm):
            fcv.modifiers.new('CYCLES')
        if el is not None:
            el.rotation_euler = (-0.35, 0.0, 0.0)     # r6: -0.35 (was -0.55)
        d = W.make_donkey('Donkey%d' % i, height=RNG.uniform(1.02, 1.12),
                          coat=['#7A7066', '#8A7E70', '#6E655C', '#958877'][i], load=('sacks', 'panniers')[i % 2],
                          load_mat=firewood if i % 2 else None, collection=pc, seed=i)
        W.walk_quadruped(d, path(x0 - 1.7, x0 + 9.3, y - 1.15), speed=v)
        # lead rope from the keeper's donkey-side hand (L socket = anatomical right) back to the muzzle
        sock = W.hand_socket(p, 'L')
        tgt = bpy.data.objects.new('Muzzle%d' % i, None); W.link(tgt, pc)
        tgt.parent = d.head; tgt.location = (0, -0.3 * d.u, -0.27 * d.u)   # noseband of the halter
        ro = bpy.data.objects.new('LeadRope%d' % i, rope_me); W.link(ro, pc)
        ro.parent = sock
        c = ro.constraints.new('STRETCH_TO'); c.target = tgt; c.volume = 'NO_VOLUME'; c.rest_length = 1.0
        walkers.append(p)
    # two more keepers coming down empty-handed, one with a bundle following
    for i, (x0, y) in enumerate([(-66.0, 1.3), (-58.0, 1.4)]):
        p = W.make_person('KeeperDown%d' % i, height=RNG.uniform(1.62, 1.72), skin=RNG.choice(egy_skin),
                          garment='exomis', cloth='#D8CDB4', sandals=True, hair_style=['shaved', 'greek_short'][i],
                          mats_cache=mc, collection=pc, seed=30 + i)
        W.walk(p, path(x0, x0 - 9.0, y), speed=1.0, seed=30 + i)
    # two keepers at the door, with an amphora of oil
    for i in range(2):
        p = W.make_person('DoorKeeper%d' % i, 1.68, skin=RNG.choice(egy_skin), garment='tunic', cloth='#E6DCC6',
                          mats_cache=mc, collection=pc, seed=40 + i)
        p.location = (RAMP_X1 - 2.0 - i * 1.4, 1.2 - 2.4 * i, G + RAMP_TOP + 0.0)
        p.rotation_euler = face_rot(-1, 0.3 - 0.6 * i)
    # Alexandrians in the courtyard and on the podium terrace (Greek and Egyptian dress), baked & instanced
    stat = []
    for i in range(10):
        if i < 6:
            fem = i % 3 == 2
            stat.append(W.make_person('Greek%d' % i, RNG.uniform(1.6, 1.75), skin=RNG.choice(greek_skin),
                                      garment='himation' if not fem else 'chiton', cloth=RNG.choice(cols),
                                      cloth2=RNG.choice(cols) if fem else None, female=fem, beard=not fem and i % 2 == 0,
                                      headgear=RNG.choice([None, 'petasos']) if not fem else None,
                                      headgear_color='#9A8460', mats_cache=mc, collection=pc, seed=60 + i))
        else:
            fem = i == 8
            stat.append(W.make_person('Egy%d' % i, RNG.uniform(1.58, 1.7), skin=RNG.choice(egy_skin),
                                      garment='sheath' if fem else 'kilt', cloth='#F1ECDF', female=fem,
                                      headgear='wig' if fem else None, headgear_color='#14100C',
                                      mats_cache=mc, collection=pc, seed=60 + i))
    baked = [W.bake_person(s, 'Citizen%d' % i) for i, s in enumerate(stat)]
    sailorsT = [W.bake_person(W.make_person('SailorT%d' % i, 1.68, skin=RNG.choice(egy_skin + greek_skin),
                                            garment='loincloth', cloth='#D8CDB4', mats_cache=mc, collection=pc, seed=90 + i),
                              'Sailor%d' % i) for i in range(2)]
    for b in baked + sailorsT:
        W.hide_template(b)
    rnd = random.Random(5)
    for i in range(36):    # courtyard
        while True:
            x, y = rnd.uniform(-66, 66), rnd.uniform(-66, 66)
            if max(abs(x), abs(y)) > 33 and not (x < -30 and abs(y) < 5):
                break
        W.instance(rnd.choice(baked), (x, y, G + 0.05), (0, 0, rnd.uniform(0, 6.3)), 1.0, pc)
    build_ground_groups(pc, mc, firewood, wood_bundle, greek_skin, egy_skin)
    for i in range(14):    # on the podium terrace looking out to sea
        x, y = rnd.uniform(-27, 27), rnd.uniform(17, 28)
        W.instance(rnd.choice(baked), (x, y, G + POD_H), face_rot(rnd.uniform(-0.4, 0.4), 1), 1.0, pc)
    for i in range(80):    # Heptastadion and quays
        x, y = -600 + rnd.uniform(-8, 8), rnd.uniform(-1400, -80)
        W.instance(rnd.choice(baked), (x, y, 2.75), (0, 0, rnd.uniform(0, 6.3)), 1.0, pc)
    W.S['sailorsT'] = sailorsT
