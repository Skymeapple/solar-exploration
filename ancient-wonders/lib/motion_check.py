"""Shot motion / framing check (no rendering).

Usage (bpy venv):
  python lib/motion_check.py --scene scenes/06_colossus_of_rhodes.py [--shots 1,3]

For every shot it reports, between the first and last frame:
  move   median on-screen displacement of the visible scene points, in % of frame width
         (the camera's parallax + pan + zoom as the viewer perceives it; moving objects included)
  pan    camera view-direction change in degrees;  zoom: end/start focal-length ratio
  tgt    on-screen travel of the shot's look-at target, % of frame width
  crop   for scenes that define SUBJECTS = {shot_name: [object names]}: the fraction of each
         subject's bounding box outside the frame at the first / middle / last frame
  subj   (with SUBJECTS) on-screen travel of the subjects' screen-bbox centre, % of frame width, and
  scale  end/start ratio of the subjects' screen-bbox diagonal
A shot is flagged STATIC when it will read as a still image at 24 fps: with declared subjects, when
subj < 5 % and scale within 10 % and the background gives little parallax (move < 8 %, pan < 3 deg),
so a tracking shot that keeps the subject centred over moving ground is not flagged; otherwise when
move < 5 % with pan < 3 deg and zoom within 10 %.
CROP when a declared subject is more than 10 % outside the frame at any checked frame, and
HEAD when (not cropped) a subject's top comes within 0.04 of the frame top (no headroom).
"""
import argparse, importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wonders as W  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--scene', required=True)
ap.add_argument('--shots', default='')
ap.add_argument('--fps', type=int, default=24)
ap.add_argument('--npts', type=int, default=600)
args, _ = ap.parse_known_args([a for a in sys.argv[1:] if a != '--'])

spec = importlib.util.spec_from_file_location('scene', args.scene)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
shots = mod.build('thumb')
W.render_setup('thumb', fps=args.fps, **getattr(mod, 'RENDER', {}))
rigs = W.build_shot_cameras(shots, fps=args.fps)
sc = bpy.context.scene
subjects = getattr(mod, 'SUBJECTS', {})
aspect = sc.render.resolution_y / sc.render.resolution_x


def world_points():
    """Origins + bbox corners of mesh objects and instancer points (evaluated)."""
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for inst in dg.object_instances:
        ob = inst.object
        if ob.type != 'MESH':
            continue
        mw = inst.matrix_world
        pts.append(mw.translation.copy())
        if not inst.is_instance and len(pts) < 20000:
            for c in ob.bound_box[::3]:
                pts.append(mw @ Vector(c))
    return pts


def proj(cam, pts):
    out = []
    for p in pts:
        v = world_to_camera_view(sc, cam, p)
        out.append((v.x, v.y, v.z))
    return np.array(out)


def subj_box(cam, names):
    """Screen-space bbox (x0, x1, y0, y1) of the subjects, or None."""
    co = []
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is None:
            continue
        mw = ob.matrix_world
        co += [mw @ Vector(c) for c in ob.bound_box]
    if not co:
        return None
    P = proj(cam, co)
    P = P[P[:, 2] > 0]
    if len(P) == 0:
        return None
    return P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()


def bbox_out_fraction(cam, names):
    """Fraction of the subjects' screen-space bbox lying outside the frame."""
    co = []
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is None:
            continue
        mw = ob.matrix_world
        co += [mw @ Vector(c) for c in ob.bound_box]
    if not co:
        return None
    P = proj(cam, co)
    P = P[P[:, 2] > 0]
    if len(P) == 0:
        return 1.0
    x0, x1 = P[:, 0].min(), P[:, 0].max(); y0, y1 = P[:, 1].min(), P[:, 1].max()
    area = max((x1 - x0) * (y1 - y0), 1e-9)
    ix = max(0.0, min(x1, 1) - max(x0, 0)); iy = max(0.0, min(y1, 1) - max(y0, 0))
    return 1.0 - ix * iy / area


want = set(int(s) for s in args.shots.split(',') if s)
rng = np.random.default_rng(0)
print('%-3s %-16s %5s %7s %6s %6s %6s %6s %6s  %s' % ('#', 'shot', 'dur', 'move%', 'pan', 'zoom', 'tgt%',
                                                   'subj%', 'scale', 'flags'))
for i, (sh, cam, f0, f1) in enumerate(rigs, 1):
    if want and i not in want:
        continue
    sc.camera = cam
    if sh.setup:
        sh.setup()
    fm = (f0 + f1) // 2
    sc.frame_set(fm)
    pts = world_points()
    Pm = proj(cam, pts)
    vis = np.where((Pm[:, 2] > 0.5) & (Pm[:, 0] > 0) & (Pm[:, 0] < 1) & (Pm[:, 1] > 0) & (Pm[:, 1] < 1))[0]
    if len(vis) > args.npts:
        vis = rng.choice(vis, args.npts, replace=False)
    sel = [pts[k] for k in vis]
    # evaluate the same (static) points + any moving instancers at start and end
    res = {}
    for f in (f0, f1):
        sc.frame_set(f)
        dirv = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        tg = cam.constraints['Track To'].target.matrix_world.translation.copy() \
            if cam.constraints.get('Track To') and cam.constraints['Track To'].target else None
        res[f] = (proj(cam, sel) if sel else np.zeros((0, 3)), dirv, cam.data.lens,
                  proj(cam, [tg])[0] if tg is not None else None)
    A, B = res[f0][0], res[f1][0]
    ok = (A[:, 2] > 0) & (B[:, 2] > 0) if len(A) else np.zeros(0, bool)
    if ok.any():
        d = np.hypot(B[ok, 0] - A[ok, 0], (B[ok, 1] - A[ok, 1]) * aspect)
        move = 100 * float(np.median(d))
    else:
        move = 0.0
    pan = np.degrees(res[f0][1].angle(res[f1][1])) if res[f0][1].length and res[f1][1].length else 0.0
    zoom = res[f1][2] / res[f0][2]
    tgt = 100 * float(np.hypot(*(res[f1][3][:2] - res[f0][3][:2]))) if res[f0][3] is not None else 0.0
    flags = []
    names = subjects.get(sh.name)
    subj = scale = None
    if names:
        sc.frame_set(f0); b0 = subj_box(cam, names)
        sc.frame_set(f1); b1 = subj_box(cam, names)
        if b0 and b1:
            c0 = np.array([(b0[0] + b0[1]) / 2, (b0[2] + b0[3]) / 2 * aspect])
            c1 = np.array([(b1[0] + b1[1]) / 2, (b1[2] + b1[3]) / 2 * aspect])
            subj = 100 * float(np.hypot(*(c1 - c0)))
            g0 = np.hypot(b0[1] - b0[0], (b0[3] - b0[2]) * aspect)
            g1 = np.hypot(b1[1] - b1[0], (b1[3] - b1[2]) * aspect)
            scale = float(g1 / max(g0, 1e-9))
    if subj is not None:
        # subject holds still on screen and the background gives little parallax or pan
        if subj < 5.0 and abs(scale - 1) < 0.1 and move < 8.0 and pan < 3.0:
            flags.append('STATIC')
    elif move < 5.0 and pan < 3.0 and abs(zoom - 1) < 0.1:
        flags.append('STATIC')
    crops = ''
    if names:
        fr = []
        head = False
        for f in (f0, fm, f1):
            sc.frame_set(f)
            o = bbox_out_fraction(cam, names)
            fr.append(o)
            b = subj_box(cam, names)
            if b and 0.96 < b[3]:
                head = True
        crops = ' crop=' + '/'.join('-' if o is None else '%d%%' % round(100 * o) for o in fr)
        if any(o is not None and o > 0.10 for o in fr):
            flags.append('CROP')
        elif head:
            flags.append('HEAD')
    print('%-3d %-16s %5.1f %7.1f %6.1f %6.2f %6.1f %6s %6s  %s%s' % (
        i, sh.name, sh.dur, move, pan, zoom, tgt,
        '-' if subj is None else '%.1f' % subj, '-' if scale is None else '%.2f' % scale,
        ' '.join(flags), crops), flush=True)
