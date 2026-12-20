"""Render driver.

Usage (from the bpy venv):
  python lib/render.py --scene scenes/01_great_pyramid.py --quality preview \
         --out out/01 [--shots 1,3] [--step 6] [--frames 1,48] [--stills]

--stills renders the middle frame of each shot only (fast review stills).
"""
import argparse, importlib.util, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wonders as W  # noqa: E402
import bpy  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--scene', required=True)
ap.add_argument('--quality', default='preview')
ap.add_argument('--out', required=True)
ap.add_argument('--shots', default='')
ap.add_argument('--step', type=int, default=1)
ap.add_argument('--frames', default='')
ap.add_argument('--stills', action='store_true')
ap.add_argument('--stillpos', default='0.5', help='comma list of relative positions for --stills')
ap.add_argument('--fps', type=int, default=24)
ap.add_argument('--save-blend', default='')
ap.add_argument('--resume', action='store_true', help='skip frames whose PNG already exists')
args, _extra = ap.parse_known_args([a for a in sys.argv[1:] if a != '--'])

spec = importlib.util.spec_from_file_location('scene', args.scene)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

t0 = time.time()
shots = mod.build(args.quality)
if '--dump-shots' in _extra:
    import json
    json.dump([dict(name=s.name, start=s.start, dur=s.dur) for s in shots],
              open(_extra[_extra.index('--dump-shots') + 1], 'w'), indent=1)
    sys.exit(0)
W.render_setup(args.quality, fps=args.fps, **getattr(mod, 'RENDER', {}))
rigs = W.build_shot_cameras(shots, fps=args.fps)
if args.resume:
    bpy.context.scene.render.use_overwrite = False
    bpy.context.scene.render.use_placeholder = False
print('BUILD %.1fs' % (time.time() - t0), flush=True)
if args.save_blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save_blend))

want = set(int(s) for s in args.shots.split(',') if s)
for i, (sh, cam, f0, f1) in enumerate(rigs, 1):
    if want and i not in want:
        continue
    bpy.context.scene.view_settings.exposure = getattr(mod, 'RENDER', {}).get('exposure', 0.0)
    if sh.setup:
        sh.setup()
    W.fog_sync()
    od = os.path.join(args.out, 'shot%02d' % i)
    t1 = time.time()
    if args.stills:
        frs = [max(f0, min(f1, int(round(f0 + float(p) * (f1 - f0))))) for p in args.stillpos.split(',')]
        W.render_shot(cam, f0, f1, od, frames=frs)
    elif args.frames:
        a, b = (int(x) for x in args.frames.split(','))
        W.render_shot(cam, a, b, od, step=args.step)
    else:
        W.render_shot(cam, f0, f1, od, step=args.step)
    print('SHOT %d %s done in %.1fs' % (i, sh.name, time.time() - t1), flush=True)
print('TOTAL %.1fs' % (time.time() - t0), flush=True)
