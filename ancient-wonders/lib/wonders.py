"""Shared procedural toolkit for the Eight Wonders reconstructions (Blender 5.x, Cycles).

Everything is generated from code: no external meshes or textures.
Conventions: metres, +Y = true north, +X = east, +Z = up. Compass azimuths are
measured clockwise from north.
"""
import bpy, bmesh, math, random, os, tempfile
import numpy as np
from mathutils import Vector, Matrix, Euler

# ----------------------------------------------------------------------------
# colour helpers
# ----------------------------------------------------------------------------

def srgb_to_lin(c):
    c = c / 255.0 if c > 1.0 else c
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexc(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), a)


def blackbody_rgb(k):
    """Approximate linear RGB of a blackbody (normalised so max channel = 1)."""
    t = k / 100.0
    if t <= 66:
        r = 255
        g = 99.4708025861 * math.log(t) - 161.1195681661
        b = 0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * (t - 60) ** -0.1332047592
        g = 288.1221695283 * (t - 60) ** -0.0755148492
        b = 255
    c = [srgb_to_lin(max(0, min(255, v)) / 255.0) for v in (r, g, b)]
    m = max(c)
    return tuple(v / m for v in c)


# ----------------------------------------------------------------------------
# scene / render
# ----------------------------------------------------------------------------

S = {}  # global scene state (fog group etc.)


def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed)
    np.random.seed(seed)
    S.clear()
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    return sc


QUALITY = {
    # name: (res_x, res_y, samples, adaptive threshold)
    'thumb': (640, 268, 8, 0.1),
    'preview': (960, 402, 12, 0.06),
    'final': (1280, 536, 28, 0.03),
    'still': (1920, 804, 64, 0.01),
}


def render_setup(quality='preview', fps=24, exposure=0.0, look='AgX - Medium High Contrast'):
    sc = bpy.context.scene
    rx, ry, spp, thr = QUALITY[quality]
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = thr
    sc.cycles.adaptive_min_samples = max(4, spp // 4)
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    try:
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        sc.cycles.denoising_prefilter = 'ACCURATE'
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 32       # pass 6: was 8 (layered flame tongues, alpha plumes)
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '16'
    sc.render.image_settings.compression = 15
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = look
    except Exception:
        pass
    sc.view_settings.exposure = exposure
    sc.render.threads_mode = 'AUTO'
    return sc


# ----------------------------------------------------------------------------
# collections / objects
# ----------------------------------------------------------------------------

def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def link(obj, collection=None):
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj


def obj_from_mesh(name, verts, faces, mat=None, collection=None, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(clean_customdata=False)
    me.update()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat is not None:
        me.materials.append(mat)
    return link(ob, collection)


def bm_to_obj(name, bm, mat=None, collection=None, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat is not None:
        if isinstance(mat, (list, tuple)):
            for m in mat:
                me.materials.append(m)
        else:
            me.materials.append(mat)
    return link(ob, collection)


def instance(src, loc, rot=(0, 0, 0), scale=1.0, collection=None, name=None):
    """Linked duplicate (shares mesh data, so Cycles instances it)."""
    ob = src.copy()
    if name:
        ob.name = name
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = (scale, scale, scale) if not isinstance(scale, (tuple, list)) else scale
    ob.hide_render = False
    ob.hide_viewport = False
    return link(ob, collection)


def hide_template(ob):
    ob.hide_render = True
    ob.hide_viewport = True
    return ob


def apply_modifiers(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def join(objs, name):
    """Join meshes (applying modifiers) into one object."""
    bm = bmesh.new()
    mats = []
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in objs:
        ev = ob.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(ob.matrix_world)
        offset = len(mats)
        local_map = {}
        for i, m in enumerate(me.materials):
            if m not in mats:
                mats.append(m)
            local_map[i] = mats.index(m)
        for p in me.polygons:
            p.material_index = local_map.get(p.material_index, 0)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for ob in objs:
        bpy.data.objects.remove(ob, do_unlink=True)
    out = bm_to_obj(name, bm, mats)
    return out


# ----------------------------------------------------------------------------
# fog (aerial perspective) node group, shared by every material
# ----------------------------------------------------------------------------

def fog_group():
    """Aerial perspective applied inside every material.

    fog amount = maxf * (1 - exp(-max(d - start, 0) / dist)), d = view distance for camera rays,
    ray length for glossy rays (so reflections are fogged too).
    In-scatter colour = mix(fog_color * strength, sky_horizon(view azimuth) * sky_bg_strength * sky_gain,
    sky_mix). The sky term samples a copy of the world sky (kept in sync by fog_sync()) in the
    view direction with elevation clamped just above the horizon, so distant terrain fades into
    exactly the sky colour behind it at every time of day.
    """
    if 'Fog' in S:
        return S['Fog']
    g = bpy.data.node_groups.new('AerialFog', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    n = g.nodes
    L = g.links

    def val(name, v):
        x = n.new('ShaderNodeValue'); x.name = name; x.outputs[0].default_value = v
        return x.outputs[0]

    def op(o, a, b=None, c=None):
        m = n.new('ShaderNodeMath'); m.operation = o
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                L.new(v, m.inputs[i])
        return m.outputs[0]

    gi = n.new('NodeGroupInput')
    go = n.new('NodeGroupOutput')
    cam = n.new('ShaderNodeCameraData')
    lp = n.new('ShaderNodeLightPath')
    dist = val('fog_dist', 6000.0)
    maxf = val('fog_max', 0.85)
    start = val('fog_start', 0.0)
    stren = val('fog_strength', 1.0)
    skymix = val('fog_sky_mix', 0.0)
    skygain = val('fog_sky_gain', 1.0)
    bgstr = val('fog_bgstr', 0.12)
    col = n.new('ShaderNodeRGB'); col.name = 'fog_color'; col.outputs[0].default_value = (0.8, 0.75, 0.65, 1)
    tint = n.new('ShaderNodeRGB'); tint.name = 'fog_skytint'; tint.outputs[0].default_value = (1, 1, 1, 1)
    iscam = lp.outputs['Is Camera Ray']
    # distance: camera rays use view distance, other (glossy) rays their own length
    d = op('ADD', op('MULTIPLY', cam.outputs['View Distance'], iscam),
           op('MULTIPLY', lp.outputs['Ray Length'], op('SUBTRACT', 1.0, iscam)))
    amt = op('MULTIPLY', op('SUBTRACT', 1.0, op('EXPONENT', op('MULTIPLY', op('DIVIDE', op('MAXIMUM', op('SUBTRACT', d, start), 0.0), dist), -1.0))), maxf)
    # far ramp: beyond fog_far0 everything converges fully to the sky horizon colour by fog_far1
    far0 = val('fog_far0', 5000.0); far1 = val('fog_far1', 14000.0)
    ramp = op('MINIMUM', op('MAXIMUM', op('DIVIDE', op('SUBTRACT', d, far0), op('SUBTRACT', far1, far0)), 0.0), 1.0)
    # near-ground variant (fog_near_ground): for low cameras the ramp is pulled in to the horizon
    # distance, but only for rays at / below the horizon (ground band); rays a little above it
    # (distant hills, mountains) keep the scene's ramp, so ridges keep a base-to-top haze gradient.
    # With fog_far0n/1n equal to far0/1 (the default, all aerial shots) this is the old ramp.
    far0n = val('fog_far0n', 5000.0); far1n = val('fog_far1n', 14000.0)
    rampn = op('MINIMUM', op('MAXIMUM', op('DIVIDE', op('SUBTRACT', d, far0n), op('SUBTRACT', far1n, far0n)), 0.0), 1.0)
    geo0 = n.new('ShaderNodeNewGeometry')
    sep0 = n.new('ShaderNodeSeparateXYZ'); L.new(geo0.outputs['Incoming'], sep0.inputs[0])
    band = val('fog_near_band', 0.006)                      # rad above the horizon over which it fades out
    wn = op('MINIMUM', op('MAXIMUM', op('DIVIDE', op('ADD', sep0.outputs['Z'], band), band), 0.0), 1.0)
    ramp_m = op('ADD', ramp, op('MULTIPLY', op('SUBTRACT', rampn, ramp), wn))
    sq = op('MULTIPLY', ramp_m, ramp_m)
    # r5: low cameras (fog_near_on = 1, set by fog_near_ground) use a smoothstep of the near ramp on the
    # ground band instead of its square, so ground at the visible horizon really reaches the sky colour
    near_on = val('fog_near_on', 0.0)
    ss = op('MULTIPLY', op('MULTIPLY', rampn, rampn), op('SUBTRACT', 3.0, op('MULTIPLY', rampn, 2.0)))
    ssm = op('ADD', sq, op('MULTIPLY', op('SUBTRACT', ss, sq), op('MULTIPLY', wn, near_on)))
    amt = op('MAXIMUM', amt, op('MULTIPLY', ssm, 0.92))
    gate = op('MINIMUM', op('ADD', iscam, lp.outputs['Is Glossy Ray']), 1.0)
    amt = op('MULTIPLY', amt, gate)
    # horizon sky colour by compass azimuth of the view ray (ramp filled by fog_sync from a probe render)
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Incoming'], sep.inputs[0])
    # incoming points back toward the viewer: view dir = -incoming  -> azimuth = atan2(-x, -y)
    nx = op('MULTIPLY', sep.outputs['X'], -1.0); ny = op('MULTIPLY', sep.outputs['Y'], -1.0)
    az = op('DIVIDE', op('ARCTAN2', nx, ny), 2 * math.pi)
    az = op('FRACT', op('ADD', az, 1.0))
    rmp = n.new('ShaderNodeValToRGB'); rmp.name = 'fog_ramp'
    L.new(az, rmp.inputs[0])
    m1 = n.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'
    m1.inputs['Factor'].default_value = 1.0
    L.new(rmp.outputs['Color'], m1.inputs['A']); L.new(tint.outputs[0], m1.inputs['B'])
    skys = n.new('ShaderNodeVectorMath'); skys.operation = 'SCALE'
    L.new(m1.outputs['Result'], skys.inputs[0]); L.new(skygain, skys.inputs['Scale'])
    cols = n.new('ShaderNodeVectorMath'); cols.operation = 'SCALE'
    L.new(col.outputs[0], cols.inputs[0]); L.new(stren, cols.inputs['Scale'])
    mixc = n.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
    L.new(skymix, mixc.inputs['Factor']); L.new(cols.outputs[0], mixc.inputs['A']); L.new(skys.outputs[0], mixc.inputs['B'])
    em = n.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    L.new(mixc.outputs['Result'], em.inputs['Color'])
    mix = n.new('ShaderNodeMixShader')
    L.new(amt, mix.inputs[0]); L.new(gi.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], go.inputs[0])
    S['Fog'] = g
    if S.get('horizon_cols'):
        _fill_ramp(rmp, S['horizon_cols'])
    else:
        _fill_ramp(rmp, [(0.5, 0.5, 0.5)] * 4)
    return g


def set_fog(dist=6000.0, color='#D9CFB8', strength=1.0, maxf=0.85, start=0.0, sky_mix=None, sky_gain=None,
            far=(5000.0, 14000.0)):
    """sky_mix: 0 = flat fog colour (legacy), 1 = in-scatter from the sky horizon colour.
    Defaults to FOG_SKY_MIX (module level, 0.85) so all scenes get sky-matched fog."""
    g = fog_group()
    g.nodes['fog_dist'].outputs[0].default_value = dist
    g.nodes['fog_max'].outputs[0].default_value = maxf
    g.nodes['fog_start'].outputs[0].default_value = start
    g.nodes['fog_color'].outputs[0].default_value = hexc(color) if isinstance(color, str) else color
    g.nodes['fog_strength'].outputs[0].default_value = strength
    g.nodes['fog_sky_mix'].outputs[0].default_value = FOG_SKY_MIX if sky_mix is None else sky_mix
    g.nodes['fog_sky_gain'].outputs[0].default_value = 1.0 if sky_gain is None else sky_gain
    g.nodes['fog_far0'].outputs[0].default_value = far[0]
    g.nodes['fog_far1'].outputs[0].default_value = far[1]
    g.nodes['fog_far0n'].outputs[0].default_value = far[0]
    g.nodes['fog_far1n'].outputs[0].default_value = far[1]
    S['fog_far'] = (float(far[0]), float(far[1]))
    S.pop('fog_near_h', None)
    fog_sync()
    _fill_world_ramp()


FOG_SKY_MIX = 0.85
NEAR_GROUND_H = 50.0       # m: cameras lower than this get the near-ground far ramp
NEAR_GROUND_CLAMP = ((0.4, 1.0), (0.7, 1.6))   # (far0, far1) / D at camera heights NEAR_GROUND_CLAMP_H
NEAR_GROUND_CLAMP_H = (2.0, 50.0)


def ground_height(x, y):
    """Ground / water height under (x, y) from the terrains and water planes built with terrain(),
    water_plane() and ocean() (None if none covers the point)."""
    zs = []
    for fn, cx, cy, he in S.get('terrains', []):
        if abs(x - cx) <= he and abs(y - cy) <= he:
            zs.append(float(np.asarray(fn(np.array([x], dtype=float), np.array([y], dtype=float))).ravel()[0]))
    for z, cx, cy, he in S.get('waters', []):
        if abs(x - cx) <= he and abs(y - cy) <= he:
            zs.append(float(z))
    return max(zs) if zs else None


def _ground_heights(xs, ys):
    """Vectorised ground_height: max height of the terrains / waters covering each point (nan: none)."""
    xs = np.asarray(xs, dtype=float); ys = np.asarray(ys, dtype=float)
    out = np.full(xs.shape, np.nan)
    for fn, cx, cy, he in S.get('terrains', []):
        m = (np.abs(xs - cx) <= he) & (np.abs(ys - cy) <= he)
        if m.any():
            z = np.asarray(fn(xs[m], ys[m]), dtype=float).ravel()
            out[m] = np.fmax(out[m], z)
    for z, cx, cy, he in S.get('waters', []):
        m = (np.abs(xs - cx) <= he) & (np.abs(ys - cy) <= he)
        out[m] = np.fmax(out[m], float(z))
    return out


NEAR_GROUND_VIS = (0.3, 0.65)  # (far0, far1) / visible-horizon distance for low cameras
VIS_HORIZON_MIN = 400.0        # m: a nearer 'horizon' is a local rise, not where ground meets sky


def _visible_horizon(cam, dmax):
    """Distance of the visible ground horizon (dune crests, low ridges) for a low camera: along 9
    azimuths across the camera's horizontal field of view, the distance at which the terrain's elevation
    angle seen from the lens peaks (the farthest ground that still rises toward eye level). Median over
    the azimuths; None if there is no analytic terrain, if the terrain rises above the lens (an
    occluding bank or wall) or if the result is nearer than VIS_HORIZON_MIN."""
    if not S.get('terrains') and not S.get('waters'):
        return None
    p = cam.matrix_world.translation
    fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    a0 = math.atan2(fwd.y, fwd.x)
    try:
        hf = cam.data.angle_x
    except Exception:
        hf = 1.0
    d = np.geomspace(60.0, max(dmax, 200.0), 160)
    res = []
    for k in range(9):
        a = a0 + hf * (k / 8.0 - 0.5)
        xs = p.x + d * math.cos(a); ys = p.y + d * math.sin(a)
        gz = _ground_heights(xs, ys)
        ok = ~np.isnan(gz)
        if ok.sum() < 8:
            continue
        el = np.where(ok, (gz - p.z) / d, -np.inf)
        i = int(np.argmax(el + 1e-9 * d))
        # ground that rises to or above the lens is an occluder (a river bank, a wall, a quay seen
        # from water level), not a horizon: the sky meets distant ground beyond it
        if el[i] >= 0.0:
            continue
        res.append(float(d[i]))
    dv = float(np.median(res)) if res else None
    return dv if (dv is None or dv >= VIS_HORIZON_MIN) else None


def fog_near_ground(cam=None, frame=None):
    """Near-ground far-fog ramp. For a camera lower than NEAR_GROUND_H (50 m) above the ground under
    it (at `frame`, default current), the terrain horizon lies inside the scene's far ramp, so the
    ground meets the sky as a hard step. Clamp the ramp for rays at / just below the horizon to
    far0 = min(far0, a0*D), far1 = min(far1, a1*D) with D = 3570*sqrt(h) m (geometric horizon) and
    (a0, a1) = (0.4, 1.0) for cameras at or below 2 m, easing (smoothstep in h) to (0.7, 1.6) at 50 m.
    If the analytic terrain's visible horizon (_visible_horizon: dune crests, low ridges) is nearer than
    far1, the ramp is pulled in further to NEAR_GROUND_VIS (0.3, 0.65) x that distance, and on the ground
    band the near ramp is applied as a smoothstep instead of a square (fog_near_on).
    Higher cameras get the scene's ramp unchanged. render_shot() calls this per shot; returns h."""
    if 'Fog' not in S:
        return None
    sc = bpy.context.scene
    cam = cam or sc.camera
    nd = S['Fog'].nodes
    f0, f1 = S.get('fog_far', (nd['fog_far0'].outputs[0].default_value, nd['fog_far1'].outputs[0].default_value))
    n0, n1 = f0, f1
    h = None
    if cam is not None:
        if frame is not None and sc.frame_current != frame:
            sc.frame_set(frame)
        p = cam.matrix_world.translation
        gz = ground_height(p.x, p.y)
        h = p.z - (gz if gz is not None else 0.0)
        if h < NEAR_GROUND_H:
            D = 3570.0 * math.sqrt(max(h, 1.0))
            # r5: tighter for very low cameras, whose visible ground horizon (dunes, low relief) lies
            # well inside the geometric horizon: 0.4*D / 1.0*D at <= 2 m, easing to 0.7*D / 1.6*D at 50 m
            t = smoothstep(NEAR_GROUND_CLAMP_H[0], NEAR_GROUND_CLAMP_H[1], h)
            a0 = NEAR_GROUND_CLAMP[0][0] + (NEAR_GROUND_CLAMP[1][0] - NEAR_GROUND_CLAMP[0][0]) * t
            a1 = NEAR_GROUND_CLAMP[0][1] + (NEAR_GROUND_CLAMP[1][1] - NEAR_GROUND_CLAMP[0][1]) * t
            n0 = min(f0, a0 * D)
            n1 = min(f1, a1 * D)
            # the visible ground horizon of a low camera (dunes, low relief) can be far inside D: make the
            # ramp complete there, so that ground just under the horizon reaches the sky colour
            dv = _visible_horizon(cam, f1)
            if dv is not None and dv * NEAR_GROUND_VIS[1] < n1:
                n1 = max(dv * NEAR_GROUND_VIS[1], 200.0)
                n0 = min(n0, dv * NEAR_GROUND_VIS[0])
            S['fog_near_vis'] = dv
            n1 = max(n0 + 100.0, n1)
    nd['fog_far0n'].outputs[0].default_value = n0
    nd['fog_far1n'].outputs[0].default_value = n1
    if 'fog_near_on' in nd:
        nd['fog_near_on'].outputs[0].default_value = 1.0 if (n0, n1) != (f0, f1) else 0.0
    S['fog_near_h'] = h
    return h


FOG_NEAR_KEYS = ('fog_far0n', 'fog_far1n', 'fog_near_on')


def fog_near_ground_keyed(cam, f0, f1, step=4):
    """fog_near_ground() evaluated every `step` frames over [f0, f1] and keyed (linear) on the fog
    group, so a camera that cranes up or down gets the near-ground ramp for its own height on every
    frame (a single evaluation froze the low-camera clamp over the whole move and washed out the high
    frames). Clears earlier fog keys first; leaves the scene at f0. Returns h at f0."""
    if 'Fog' not in S or cam is None:
        return fog_near_ground(cam, f0)
    sc = bpy.context.scene
    g = S['Fog']
    if g.animation_data and g.animation_data.action:
        g.animation_data_clear()
    f0, f1 = int(f0), int(f1)
    frames = list(range(f0, f1 + 1, max(1, int(step))))
    if frames[-1] != f1:
        frames.append(f1)
    h0 = None
    for f in frames:
        h = fog_near_ground(cam, f)
        if h0 is None:
            h0 = h
        for nm in FOG_NEAR_KEYS:
            if nm in g.nodes:
                g.keyframe_insert('nodes["%s"].outputs[0].default_value' % nm, frame=f)
    for fc in fcurves_of(g):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    sc.frame_set(f0)
    return h0


def _horizon_probe(n_az=24, elev_deg=0.15, half_deg=0.1):
    """Render the current world (no objects) on a thin equirectangular band and return the
    linear horizon radiance for n_az compass azimuths (list of RGB)."""
    import numpy as np
    sc = bpy.context.scene
    pr = bpy.data.scenes.get('FogProbe') or bpy.data.scenes.new('FogProbe')
    pr.world = sc.world
    pr.render.engine = 'CYCLES'
    pr.cycles.device = 'CPU'
    pr.cycles.samples = 16
    pr.cycles.use_denoising = False
    pr.render.resolution_x = 144; pr.render.resolution_y = 4; pr.render.resolution_percentage = 100
    pr.view_settings.view_transform = 'Standard'; pr.view_settings.look = 'None'
    pr.view_settings.exposure = 0.0; pr.view_settings.gamma = 1.0
    pr.render.image_settings.file_format = 'OPEN_EXR'
    pr.render.image_settings.color_depth = '32'
    cam = bpy.data.objects.get('FogProbeCam')
    if cam is None:
        cd = bpy.data.cameras.new('FogProbeCam'); cd.type = 'PANO'
        try:
            cd.panorama_type = 'EQUIRECTANGULAR'
        except Exception:
            cd.cycles.panorama_type = 'EQUIRECTANGULAR'
        cam = bpy.data.objects.new('FogProbeCam', cd)
        pr.collection.objects.link(cam)
    cd = cam.data
    for o, v in (('latitude_min', math.radians(elev_deg - half_deg)), ('latitude_max', math.radians(elev_deg + half_deg)),
                 ('longitude_min', -math.pi), ('longitude_max', math.pi)):
        try:
            setattr(cd, o, v)
        except Exception:
            setattr(cd.cycles, o, v)
    cam.location = (0, 0, 0)
    cam.rotation_euler = (math.pi / 2, 0, 0)  # looks north (+Y)
    pr.camera = cam
    path = os.path.join(tempfile.gettempdir(), 'fogprobe_%d.exr' % os.getpid())
    pr.render.filepath = path
    skn = S.get('sky_node'); disc = skn.sun_disc if skn is not None else None
    if skn is not None:
        skn.sun_disc = False  # measure the sky glow, not the solar disc
    aur = S.get('aureole_str'); aur_v = None
    if aur is not None:
        aur_v = aur.outputs[0].default_value
        aur.outputs[0].default_value = 0.0      # nor the circumsolar aureole
    # measure the pure sky: switch off the below-horizon fill blend (it would feed the last ramp back in)
    wmr = S.get('world_mr'); fmax = None
    if wmr is not None:
        fmax = wmr.inputs['From Max'].default_value
        wmr.inputs['From Max'].default_value = 1e-7
    try:
        bpy.ops.render.render(write_still=True, scene=pr.name)
    finally:
        if skn is not None:
            skn.sun_disc = disc
        if aur is not None:
            aur.outputs[0].default_value = aur_v
        if wmr is not None:
            wmr.inputs['From Max'].default_value = fmax
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, :3].mean(axis=0)
    bpy.data.images.remove(img)
    # column x -> longitude lon = -pi + 2pi*(x+0.5)/w ; compass azimuth = -lon (calibrated, see FOG_PROBE_SIGN)
    out = []
    for k in range(n_az):
        azr = 2 * math.pi * k / n_az
        lon = FOG_PROBE_SIGN * azr
        lon = (lon + math.pi) % (2 * math.pi) - math.pi
        x = (lon + math.pi) / (2 * math.pi) * w - 0.5
        x0 = int(math.floor(x)) % w; x1 = (x0 + 1) % w; f = x - math.floor(x)
        out.append(tuple(float(v) for v in (px[x0] * (1 - f) + px[x1] * f)))
    return out


FOG_PROBE_SIGN = 1.0


def _fill_ramp(rmp, cols):
    els = rmp.color_ramp.elements
    while len(els) > 1:
        els.remove(els[-1])
    n = len(cols)
    els[0].position = 0.0; els[0].color = (*cols[0], 1)
    for k in range(1, n):
        e = els.new(k / n); e.color = (*cols[k], 1)
    e = els.new(1.0); e.color = (*cols[0], 1)
    rmp.color_ramp.interpolation = 'LINEAR'


def fog_sync():
    """Measure the world's horizon colour around the compass and load it into the fog's azimuth ramp
    and the world's below-horizon fill. Call after any sky/sun change (render.py calls it per shot)."""
    if 'sky_node' not in S:
        return
    _aureole_comp_update()
    key = tuple(round(getattr(S['sky_node'], a), 4) for a in ('sun_elevation', 'sun_rotation')) + \
        (round(S['sky_bg'].inputs['Strength'].default_value, 4), id(bpy.context.scene.world))
    if S.get('fog_key') == key:
        return
    cols = _horizon_probe()
    # tame the circumsolar lobe so haze toward a low sun glows but does not blow out
    lum = sorted(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in cols)
    cap = 4.0 * lum[len(lum) // 2]
    cols = [tuple(v * min(1.0, cap / max(1e-6, 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])) for v in c)
            for c in cols]
    S['fog_key'] = key
    S['horizon_cols'] = cols
    if 'Fog' in S:
        _fill_ramp(S['Fog'].nodes['fog_ramp'], cols)
        S['Fog'].nodes['fog_skytint'].outputs[0].default_value = (1, 1, 1, 1)
    _fill_world_ramp()


def _fill_world_ramp():
    """Below-horizon world fill = the fog's full in-scatter colour per azimuth (same mix of flat fog colour
    and sky horizon colour * gain as the AerialFog group), so the gap past the terrain edge matches
    fully-fogged distant ground and no band appears at the horizon in high aerial shots."""
    r = S.get('world_ramp'); cols = S.get('horizon_cols')
    if r is None or not cols:
        return
    bgs = max(S['sky_bg'].inputs['Strength'].default_value, 1e-6)
    mixf, gain, fc, fs = 0.0, 1.0, (0.8, 0.75, 0.65), 1.0
    if 'Fog' in S:
        nd = S['Fog'].nodes
        mixf = nd['fog_sky_mix'].outputs[0].default_value
        gain = nd['fog_sky_gain'].outputs[0].default_value
        fc = tuple(nd['fog_color'].outputs[0].default_value)[:3]
        fs = nd['fog_strength'].outputs[0].default_value
        if mixf < 0.5:
            mixf, gain = 1.0, 1.0   # legacy flat-colour fog: keep the measured sky horizon below
    out = [tuple(((1 - mixf) * fc[i] * fs + mixf * c[i] * gain) / bgs for i in range(3)) for c in cols]
    _fill_ramp(r, out)


def _has_own_emission(nt):
    for nd in nt.nodes:
        if nd.bl_idname == 'ShaderNodeEmission':
            st = nd.inputs['Strength']
            if st.is_linked or st.default_value > 0:
                return True
        elif nd.bl_idname == 'ShaderNodeBsdfPrincipled':
            st = nd.inputs.get('Emission Strength')
            if st is not None and (st.is_linked or st.default_value > 0):
                c = nd.inputs.get('Emission Color')
                if c is None or c.is_linked or max(c.default_value[:3]) > 0:
                    return True
    return False


def _finish_material(m, shader_out, fog=True):
    nt = m.node_tree
    out = nt.nodes.get('Material Output') or nt.nodes.new('ShaderNodeOutputMaterial')
    if fog:
        # The fog mixes an Emission shader into every material; left at AUTO, Cycles would treat every
        # fogged mesh as a light (huge light tree, wasted light samples). Only materials with a real
        # emitter of their own keep emission sampling.
        if not _has_own_emission(nt):
            try:
                m.cycles.emission_sampling = 'NONE'
            except Exception:
                pass
        gn = nt.nodes.new('ShaderNodeGroup')
        gn.node_tree = fog_group()
        nt.links.new(shader_out, gn.inputs[0])
        nt.links.new(gn.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(shader_out, out.inputs['Surface'])


# ----------------------------------------------------------------------------
# materials
# ----------------------------------------------------------------------------

def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(nd)
    return m


def mat(name, color, rough=0.6, metal=0.0, spec=0.5, var=0.0, var_scale=2.0, var_color=None,
        bump=0.0, bump_scale=8.0, courses=None, sss=0.0, sss_radius=(0.5, 0.3, 0.2), coat=0.0,
        emission=None, emission_strength=0.0, fog=True, translucent=0.0, alpha=None,
        coord='Object', dirt=0.0, dirt_color=None, cavity=0.0, cavity_dist=0.05):
    """Principled material with optional procedural variation, bump, block courses and dirt.
    cavity (pass 7): darken the base colour in creases by local AO (AO node, only_local, cavity_dist m):
    base x (1 - cavity) in a fully occluded fold .. x 1 on open surfaces (cloth: CLOTH_CAVITY 0.25).

    courses: dict(h=course height, w=joint width (m), depth=darkening, vjoint=block length or None)
    """
    m = _new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    base = hexc(color) if isinstance(color, str) else color
    p.inputs['Base Color'].default_value = base
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    if sss > 0:
        p.inputs['Subsurface Weight'].default_value = sss
        p.inputs['Subsurface Radius'].default_value = sss_radius
        p.inputs['Subsurface Scale'].default_value = 0.05
    if coat > 0:
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.08
    if emission is not None:
        p.inputs['Emission Color'].default_value = hexc(emission) if isinstance(emission, str) else emission
        p.inputs['Emission Strength'].default_value = emission_strength
    if alpha is not None:
        p.inputs['Alpha'].default_value = alpha

    tc = n.new('ShaderNodeTexCoord')
    co = tc.outputs[coord]
    col_socket = None
    if var > 0 or dirt > 0:
        nz = n.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = var_scale
        nz.inputs['Detail'].default_value = 6
        nz.inputs['Roughness'].default_value = 0.6
        L.new(co, nz.inputs['Vector'])
        ramp = n.new('ShaderNodeMix'); ramp.data_type = 'RGBA'; ramp.blend_type = 'MIX'
        c2 = var_color
        if c2 is None:
            c2 = tuple(min(1.0, x * (1 - var)) for x in base[:3]) + (1,)
        else:
            c2 = hexc(c2) if isinstance(c2, str) else c2
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
        L.new(nz.outputs['Fac'], mr.inputs['Value'])
        L.new(mr.outputs['Result'], ramp.inputs['Factor'])
        ramp.inputs['A'].default_value = base
        ramp.inputs['B'].default_value = c2
        col_socket = ramp.outputs['Result']
        if dirt > 0:
            # vertical grime: darker toward the ground (object Z small)
            sep = n.new('ShaderNodeSeparateXYZ')
            L.new(tc.outputs['Object'], sep.inputs[0])
            mr2 = n.new('ShaderNodeMapRange')
            mr2.inputs['From Min'].default_value = 0.0; mr2.inputs['From Max'].default_value = 3.0
            mr2.inputs['To Min'].default_value = dirt; mr2.inputs['To Max'].default_value = 0.0
            L.new(sep.outputs['Z'], mr2.inputs['Value'])
            dm = n.new('ShaderNodeMix'); dm.data_type = 'RGBA'
            L.new(mr2.outputs['Result'], dm.inputs['Factor'])
            L.new(col_socket, dm.inputs['A'])
            dm.inputs['B'].default_value = hexc(dirt_color or '#7A6A55')
            col_socket = dm.outputs['Result']
    if courses:
        # horizontal joint lines (and optional vertical joints offset per course)
        sep = n.new('ShaderNodeSeparateXYZ')
        L.new(tc.outputs['Object'], sep.inputs[0])
        h = courses.get('h', 1.0); w = courses.get('w', 0.02)
        zz = n.new('ShaderNodeMath'); zz.operation = 'DIVIDE'; zz.inputs[1].default_value = h
        L.new(sep.outputs['Z'], zz.inputs[0])
        fr = n.new('ShaderNodeMath'); fr.operation = 'FRACT'
        L.new(zz.outputs[0], fr.inputs[0])
        lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = w / h
        L.new(fr.outputs[0], lt.inputs[0])
        joint = lt.outputs[0]
        if courses.get('vjoint'):
            vl = courses['vjoint']
            fl = n.new('ShaderNodeMath'); fl.operation = 'FLOOR'
            L.new(zz.outputs[0], fl.inputs[0])
            off = n.new('ShaderNodeMath'); off.operation = 'MULTIPLY'; off.inputs[1].default_value = 0.5 * vl
            L.new(fl.outputs[0], off.inputs[0])
            ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'
            hor = n.new('ShaderNodeMath'); hor.operation = 'ADD'
            L.new(sep.outputs['X'], hor.inputs[0]); L.new(sep.outputs['Y'], hor.inputs[1])
            L.new(hor.outputs[0], ad.inputs[0]); L.new(off.outputs[0], ad.inputs[1])
            dv = n.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = vl
            L.new(ad.outputs[0], dv.inputs[0])
            fr2 = n.new('ShaderNodeMath'); fr2.operation = 'FRACT'
            L.new(dv.outputs[0], fr2.inputs[0])
            lt2 = n.new('ShaderNodeMath'); lt2.operation = 'LESS_THAN'; lt2.inputs[1].default_value = w / vl
            L.new(fr2.outputs[0], lt2.inputs[0])
            mxx = n.new('ShaderNodeMath'); mxx.operation = 'MAXIMUM'
            L.new(joint, mxx.inputs[0]); L.new(lt2.outputs[0], mxx.inputs[1])
            joint = mxx.outputs[0]
            bv = courses.get('block_var', 0.0)
            if bv > 0:
                # per-block tone: hash of (course index, block index)
                fl2 = n.new('ShaderNodeMath'); fl2.operation = 'FLOOR'
                L.new(dv.outputs[0], fl2.inputs[0])
                cmb = n.new('ShaderNodeCombineXYZ')
                L.new(fl.outputs[0], cmb.inputs[0]); L.new(fl2.outputs[0], cmb.inputs[1])
                wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'
                L.new(cmb.outputs[0], wn.inputs['Vector'])
                mrb = n.new('ShaderNodeMapRange')
                mrb.inputs['To Min'].default_value = 1 - bv; mrb.inputs['To Max'].default_value = 1 + bv * 0.5
                L.new(wn.outputs['Value'], mrb.inputs['Value'])
                tint = n.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
                tint.inputs['Factor'].default_value = 1.0
                if col_socket is not None:
                    L.new(col_socket, tint.inputs['A'])
                else:
                    tint.inputs['A'].default_value = base
                cmb2 = n.new('ShaderNodeCombineColor')
                for ci in range(3):
                    L.new(mrb.outputs['Result'], cmb2.inputs[ci])
                # warm/cool tilt per block
                L.new(cmb2.outputs[0], tint.inputs['B'])
                col_socket = tint.outputs['Result']
        jm = n.new('ShaderNodeMath'); jm.operation = 'MULTIPLY'; jm.inputs[1].default_value = courses.get('depth', 0.25)
        L.new(joint, jm.inputs[0])
        cm = n.new('ShaderNodeMix'); cm.data_type = 'RGBA'
        L.new(jm.outputs[0], cm.inputs['Factor'])
        if col_socket is not None:
            L.new(col_socket, cm.inputs['A'])
        else:
            cm.inputs['A'].default_value = base
        cm.inputs['B'].default_value = (base[0] * 0.35, base[1] * 0.33, base[2] * 0.3, 1)
        col_socket = cm.outputs['Result']
    if cavity > 0:
        ao = n.new('ShaderNodeAmbientOcclusion')
        ao.only_local = True
        ao.samples = 4
        ao.inputs['Distance'].default_value = cavity_dist
        mra = n.new('ShaderNodeMapRange')
        mra.inputs['From Min'].default_value = 0.0; mra.inputs['From Max'].default_value = 1.0
        mra.inputs['To Min'].default_value = 1.0 - cavity; mra.inputs['To Max'].default_value = 1.0
        L.new(ao.outputs['AO'], mra.inputs['Value'])
        cv = n.new('ShaderNodeMix'); cv.data_type = 'RGBA'; cv.blend_type = 'MULTIPLY'
        cv.inputs['Factor'].default_value = 1.0
        if col_socket is not None:
            L.new(col_socket, cv.inputs['A'])
        else:
            cv.inputs['A'].default_value = base
        cmb = n.new('ShaderNodeCombineColor')
        for ci in range(3):
            L.new(mra.outputs['Result'], cmb.inputs[ci])
        L.new(cmb.outputs[0], cv.inputs['B'])
        col_socket = cv.outputs['Result']
    if col_socket is not None:
        L.new(col_socket, p.inputs['Base Color'])
    if bump > 0:
        bn = n.new('ShaderNodeTexNoise')
        bn.inputs['Scale'].default_value = bump_scale
        bn.inputs['Detail'].default_value = 8
        L.new(co, bn.inputs['Vector'])
        bp = n.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.02
        L.new(bn.outputs['Fac'], bp.inputs['Height'])
        L.new(bp.outputs['Normal'], p.inputs['Normal'])
    shader = p.outputs[0]
    if translucent > 0:
        tr = n.new('ShaderNodeBsdfTranslucent')
        if col_socket is not None:
            L.new(col_socket, tr.inputs['Color'])
        else:
            tr.inputs['Color'].default_value = base
        ms = n.new('ShaderNodeMixShader')
        ms.inputs[0].default_value = translucent
        L.new(p.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2])
        shader = ms.outputs[0]
    _finish_material(m, shader, fog)
    return m


def mat_emission(name, color, strength, fog=False):
    m = _new_mat(name)
    nt = m.node_tree
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = hexc(color) if isinstance(color, str) else color
    e.inputs['Strength'].default_value = strength
    _finish_material(m, e.outputs[0], fog)
    return m


FLAME_RAMP = ((0.0, '#A0280A'), (0.3, '#FF8A30'), (0.55, '#FF9A3A'), (0.74, '#FFC870'), (0.88, '#FFF4DC'))
FLAME_CORE = 30.0          # emission of the hot core (AgX clips at ~10-16: the core blooms / clips white)


def flame_mat(name='tk_Flame', strength=1.2, core_strength=FLAME_CORE, tip_alpha=0.45, heat_noise=0.75,
              alpha_gain=1.0, edge_fade=True, ramp=None, flicker=(361, 30.0), noise_scale=2.6, core_from=0.75):
    """Pass 6 shared fire material (for flame tongue meshes whose Generated Z runs 0 at the base to 1 at
    the tip, e.g. lathes or flame_tongues()). A ragged heat field
        heat = 1 - 1.15*h + heat_noise*(noise - 0.5)      (h = Generated Z; 4D noise moving through W)
    [minus 0.35 x the facing edge] drives:
      colour   FLAME_RAMP: #A0280A -> #FF8A30 (tips) -> #FF9A3A -> #FFC870 -> #FFF4DC (hot white-yellow);
      energy   `strength` (1.2: keeps the body saturated orange under AgX) everywhere, plus a second emission of `core_strength` (default 30, i.e. ~2x the
               AgX clip level, so the core blooms) mixed in where heat > core_from (0.75), feathered;
      alpha    1 in the body; over the top of the flame (h 0.5 -> 1) it falls to tip_alpha (0.45) and then
               to 0 at the tip, so the orange tips fade out; noise valleys (heat < 0.2) are transparent;
      edges    with edge_fade a Layer Weight facing term fades the alpha and cools the colour toward the
               silhouette of each tongue, so flame blades have no hard dark edge.
    flicker=(frames, w): W of the noise is keyed 0 -> w over `frames` frames, cycled (None: static).
    The emission nodes are m['emit_node'] (body) and m['hot_node'] (core) for per-shot / per-frame
    strength setters (e.g. nt.nodes[m['hot_node']].inputs['Strength'].default_value = ...)."""
    m = _new_mat(name)
    nt = m.node_tree; n = nt.nodes; Ln = nt.links

    def mth(op, a, b=None, clamp=False):
        nd = n.new('ShaderNodeMath'); nd.operation = op; nd.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                Ln.new(v, nd.inputs[i])
        return nd.outputs[0]

    def ss(v, a, b):
        r = n.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'
        r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b
        Ln.new(v, r.inputs['Value'])
        return r.outputs['Result']
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = noise_scale; nz.inputs['Detail'].default_value = 6
    nz.inputs['Roughness'].default_value = 0.6
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 0.45)
    Ln.new(tc.outputs['Object'], mp.inputs['Vector']); Ln.new(mp.outputs[0], nz.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateXYZ'); Ln.new(tc.outputs['Generated'], sep.inputs[0])
    h = sep.outputs['Z']
    heat = mth('ADD', mth('SUBTRACT', 1.0, mth('MULTIPLY', h, 1.15)),
               mth('MULTIPLY', mth('SUBTRACT', nz.outputs['Fac'], 0.5), heat_noise))
    edge = None
    if edge_fade:
        lw = n.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
        edge = ss(lw.outputs['Facing'], 0.45, 0.95)
        heat = mth('SUBTRACT', heat, mth('MULTIPLY', edge, 0.35))
    heat = mth('MAXIMUM', mth('MINIMUM', heat, 1.0), 0.0)
    cr = n.new('ShaderNodeValToRGB')
    rp = ramp or FLAME_RAMP
    cr.color_ramp.elements[0].position = rp[0][0]; cr.color_ramp.elements[0].color = hexc(rp[0][1])
    cr.color_ramp.elements[1].position = rp[-1][0]; cr.color_ramp.elements[1].color = hexc(rp[-1][1])
    for pos, c in rp[1:-1]:
        e = cr.color_ramp.elements.new(pos); e.color = hexc(c)
    Ln.new(heat, cr.inputs['Fac'])
    em = n.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    Ln.new(cr.outputs['Color'], em.inputs['Color'])
    eh = n.new('ShaderNodeEmission'); eh.inputs['Strength'].default_value = core_strength
    Ln.new(cr.outputs['Color'], eh.inputs['Color'])
    m['emit_node'] = em.name; m['hot_node'] = eh.name
    mh = n.new('ShaderNodeMixShader')
    Ln.new(ss(heat, core_from - 0.06, core_from + 0.1), mh.inputs[0])
    Ln.new(em.outputs[0], mh.inputs[1]); Ln.new(eh.outputs[0], mh.inputs[2])
    # alpha: body 1; top of the flame 1 -> tip_alpha (h 0.5-0.62) -> 0 (h 0.62-1); noise valleys out
    top1 = ss(h, 0.5, 0.62); top2 = ss(h, 0.62, 1.0)
    a_h = mth('SUBTRACT', mth('SUBTRACT', 1.0, mth('MULTIPLY', top1, 1.0 - tip_alpha)), mth('MULTIPLY', top2, tip_alpha))
    a = mth('MULTIPLY', a_h, ss(heat, 0.04, 0.2))
    if edge is not None:
        a = mth('MULTIPLY', a, mth('SUBTRACT', 1.0, mth('MULTIPLY', edge, 0.85)))
    a = mth('MULTIPLY', a, alpha_gain, clamp=True)
    tr = n.new('ShaderNodeBsdfTransparent')
    ms = n.new('ShaderNodeMixShader')
    Ln.new(a, ms.inputs[0]); Ln.new(tr.outputs[0], ms.inputs[1]); Ln.new(mh.outputs[0], ms.inputs[2])
    _finish_material(m, ms.outputs[0], fog=False)
    if flicker:
        nf, wmax = flicker
        wv = nz.inputs['W']
        wv.default_value = 0.0; wv.keyframe_insert('default_value', frame=1)
        wv.default_value = float(wmax); wv.keyframe_insert('default_value', frame=1 + int(nf))
        try:
            _linear_fcurves(nt)
            for fc in fcurves_of(nt):
                fc.modifiers.new('CYCLES')
        except Exception:
            pass
    return m


def flame_tongues(name, center, n=7, h=(1.2, 2.0), r=(0.25, 0.4), mat=None, seed=0, spread=(1.0, 1.0),
                  collection=None, subsurf=2):
    """Pass 6: curved, tapering, irregular flame tongues (port of scene 04's add_flames): a bent spine that
    leans and curls in its upper third, an oval cross-section twisting up the tongue, vertex noise, 20 x 14
    rings, smooth + subsurf. The first tongue is the tallest, at the centre. mat defaults to flame_mat().
    h, r: (min, max) height and base radius (m). Returns the list of objects."""
    rnd = random.Random(seed)
    mat = mat or bpy.data.materials.get('tk_Flame') or flame_mat()
    out = []
    U, V = 20, 14
    for i in range(n):
        hh = rnd.uniform(*h) if i else h[1] * 1.08
        rr = rnd.uniform(*r) if i else r[1]
        lean = rnd.uniform(0.1, 0.35) * hh; la = rnd.uniform(0, 6.3)
        curl = rnd.uniform(-0.25, 0.25) * hh
        ell = rnd.uniform(0.55, 0.85); tw = rnd.uniform(-1.6, 1.6); ph = rnd.uniform(0, 6.3)
        g = 0.03 * rr / 0.3
        bm = bmesh.new()
        rings = []
        for j in range(V + 1):
            t = j / V
            off = Vector((math.cos(la), math.sin(la), 0)) * lean * t ** 1.6 + \
                Vector((-math.sin(la), math.cos(la), 0)) * curl * max(0.0, t - 0.55) ** 2 * 4.0
            rad = rr * (0.55 + 0.45 * math.sin(math.pi * min(1.0, t / 0.3) * 0.5)) * (1.0 - t) ** 0.85
            ring = []
            for k in range(U):
                th = 2 * math.pi * k / U
                wob = 1.0 + 0.18 * math.sin(3 * th + ph + 5 * t) + 0.1 * math.sin(5 * th - ph + 9 * t)
                lx = rad * wob * math.cos(th); ly = rad * wob * ell * math.sin(th)
                a0 = tw * t
                x_ = lx * math.cos(a0) - ly * math.sin(a0); y_ = lx * math.sin(a0) + ly * math.cos(a0)
                gg = g if 0 < j < V else 0.0
                ring.append(bm.verts.new((off.x + x_ + rnd.uniform(-gg, gg), off.y + y_ + rnd.uniform(-gg, gg),
                                          hh * t + rnd.uniform(-gg, gg) * 0.5)))
            rings.append(ring)
        for j in range(V):
            for k in range(U):
                bm.faces.new((rings[j][k], rings[j][(k + 1) % U], rings[j + 1][(k + 1) % U], rings[j + 1][k]))
        bm.faces.new(list(reversed(rings[0])))
        bmesh.ops.remove_doubles(bm, verts=rings[-1], dist=1e-4)
        fl = bm_to_obj('%s%d' % (name, i), bm, mat, collection, smooth=True)
        if subsurf:
            sd = fl.modifiers.new('subd', 'SUBSURF'); sd.levels = 1; sd.render_levels = subsurf
        a = rnd.uniform(0, 6.3); d = 0 if i == 0 else math.sqrt(rnd.random())
        fl.location = (center[0] + d * math.cos(a) * spread[0], center[1] + d * math.sin(a) * spread[1], center[2])
        fl.rotation_euler = (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), 0.0)
        out.append(fl)
    return out


def mat_water(name='Water', color='#2E5E5A', rough=0.04, wave_scale=0.6, wave_strength=0.35,
              anim_speed=0.02, depth_tint='#1C3A36', fog=True, silt=0.0):
    """Animated water surface: glossy dielectric with moving noise bump."""
    m = _new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = hexc(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['IOR'].default_value = 1.333
    p.inputs['Specular IOR Level'].default_value = 0.5
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1, 1.6, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = wave_scale
    nz.inputs['Detail'].default_value = 10
    nz.inputs['Roughness'].default_value = 0.55
    L.new(mp.outputs[0], nz.inputs['Vector'])
    nz.inputs['W'].default_value = 0
    nz.inputs['W'].keyframe_insert('default_value', frame=0)
    nz.inputs['W'].default_value = anim_speed * 1000
    nz.inputs['W'].keyframe_insert('default_value', frame=1000)
    _linear_fcurves(m.node_tree)
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = wave_strength
    bp.inputs['Distance'].default_value = 0.05
    L.new(nz.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], p.inputs['Normal'])
    _finish_material(m, p.outputs[0], fog)
    return m


def _linear_fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return
    for fc in fcurves_of(idblock):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
        fc.extrapolation = 'LINEAR'


def fcurves_of(idblock):
    ad = idblock.animation_data
    act = ad.action
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        if cb is not None:
            return cb.fcurves
    except Exception:
        pass
    return act.fcurves


def mat_leaf(name, color, translucency=0.35, rough=0.55, var_color=None, under_color=None):
    """Leaf material (translucent, mottled). Patched with leaf_ao() so tree crowns darken toward
    their interior; under_color gives two-tone cards (silvery undersides: white poplar, olive)."""
    m = mat(name, color, rough=rough, translucent=translucency, var=0.25, var_scale=3.0,
            var_color=var_color, spec=0.4)
    leaf_ao(m)
    if under_color:
        leaf_two_tone(m, under_color, copy=False)
    return m


# ----------------------------------------------------------------------------
# sky, sun, camera
# ----------------------------------------------------------------------------

def sun_vector(elev_deg, azim_deg):
    e = math.radians(elev_deg); a = math.radians(azim_deg)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def sky(elev=20.0, azim=250.0, sky_strength=0.35, sun_strength=4.5, air=1.0, aerosol=1.5,
        ozone=1.0, sun_kelvin=None, sun_angle=0.6, altitude=50.0, sky_tint=None, sky_kelvin_shift=None,
        ground_color='#7A6A55', sun_intensity=0.25, aureole=1.0):
    """Physical (multiple scattering) sky + matching sun lamp.

    The lamp gives crisp shadows; the sky supplies ambient light and the visible
    gradient. Sun colour is derived from elevation unless sun_kelvin is given.
    aureole: circumsolar glow around the sun disc (forward scattering by the aerosol) in the world
    shader: the sky radiance is brightened by a sun-tinted gain with two angular falloffs (~1.2
    and ~5 deg): x(1 + 2.0*aureole) at the limb, ~x1.3 at 5 deg, ~+9 % at 10 deg (at sun_strength
    4.5, aerosol 1.5; scales with both), faded out as the sun sets. 0 disables (the old hard disc).
    Camera rays only (the scene's lighting is unchanged); kept out of the fog horizon probe;
    set_sun() moves it with the sun.
    """
    sc = bpy.context.scene
    w = bpy.data.worlds.new('World')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    s = nt.nodes.new('ShaderNodeTexSky')
    try:
        s.sky_type = 'MULTIPLE_SCATTERING'
    except Exception:
        s.sky_type = 'NISHITA'
    s.sun_disc = True
    s.sun_size = math.radians(0.6)
    s.sun_intensity = sun_intensity
    s.sun_elevation = math.radians(elev)
    s.sun_rotation = math.radians(azim)  # calibrated: Blender sky rotation == compass azimuth
    s.altitude = altitude
    s.air_density = air
    s.aerosol_density = aerosol
    s.ozone_density = ozone
    out = s.outputs[0]
    out = _aureole_nodes(nt, out)
    if sky_tint is not None:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0
        nt.links.new(out, mx.inputs['A'])
        mx.inputs['B'].default_value = hexc(sky_tint)
        S['sky_tint_rgb'] = hexc(sky_tint)
        out = mx.outputs['Result']
    # below the horizon the physical sky is black; fill with the measured horizon colour by azimuth
    # (ramp filled by fog_sync), so gaps past the terrain edge match the fogged horizon.
    geo = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Generated'], sep.inputs[0])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'
    nt.links.new(sep.outputs['X'], at.inputs[0]); nt.links.new(sep.outputs['Y'], at.inputs[1])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 2 * math.pi
    nt.links.new(at.outputs[0], dv.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = 1.0
    nt.links.new(dv.outputs[0], ad.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    nt.links.new(ad.outputs[0], fr.inputs[0])
    wr = nt.nodes.new('ShaderNodeValToRGB'); wr.name = 'world_ramp'
    nt.links.new(fr.outputs[0], wr.inputs[0])
    S['world_ramp'] = wr
    S.pop('fog_key', None)
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.012
    S['world_mr'] = mr
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    nt.links.new(mr.outputs['Result'], mix.inputs['Factor'])
    nt.links.new(wr.outputs['Color'], mix.inputs['A'])
    nt.links.new(out, mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = sky_strength
    S['sky_node'] = s
    S['sky_bg'] = bg
    if sky_tint is None:
        S['sky_tint_rgb'] = (1, 1, 1, 1)
    fog_sync()

    ld = bpy.data.lights.new('Sun', 'SUN')
    ld.energy = sun_strength
    ld.angle = math.radians(sun_angle)
    if sun_kelvin is None:
        # warm at low elevations
        sun_kelvin = 2000 + 4200 * (1 - math.exp(-max(elev, 0.5) / 12.0))
    ld.color = blackbody_rgb(sun_kelvin)
    try:
        ld.use_shadow = True
    except Exception:
        pass
    sun = bpy.data.objects.new('Sun', ld)
    link(sun)
    d = sun_vector(elev, azim)
    sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    S['sun'] = sun
    S['aureole'] = dict(k=float(aureole), aerosol=float(aerosol))
    S['sky_bg_ref'] = float(sky_strength)
    _aureole_comp_update()
    _aureole_update(elev, azim, sun_strength, ld.color)
    return w, sun


AUREOLE_COMP_MAX = 5.0    # cap of the aureole compensation for a lowered sky_bg / raised sun_intensity


def _aureole_comp_update():
    """Aureole compensation for a scene that lowers sky_bg after sky() (dark-sky silhouettes) or raises
    the sun disc: comp = clamp(sky()-strength / sky_bg, 1, AUREOLE_COMP_MAX) * sqrt(max(1, sun_intensity
    / 0.25)), so the glow keeps its absolute brightness. Never below 1 (shots at or above the sky()
    strength are unchanged). Called by fog_sync() (render.py: per shot, after the shot's setup) and
    render_shot(); a node-tree driver would form a dependency cycle, so it is a per-shot value."""
    cp = S.get('aureole_comp')
    if cp is None or 'sky_bg' not in S:
        return
    bg = S['sky_bg'].inputs['Strength'].default_value
    si = getattr(S.get('sky_node'), 'sun_intensity', 0.25)
    ref = S.get('sky_bg_ref', bg)
    cp.outputs[0].default_value = min(AUREOLE_COMP_MAX, max(1.0, ref / max(bg, 1e-4)) *
                                      math.sqrt(max(1.0, si / 0.25)))


def set_sky_bg(v):
    """Set the sky background strength and update the aureole compensation at once."""
    S['sky_bg'].inputs['Strength'].default_value = v
    _aureole_comp_update()


AUREOLE_K = 2.0           # sky radiance gain at the solar limb per unit aureole (sun_strength 4.5, aerosol 1.5)


def _aureole_nodes(nt, out):
    """Add the circumsolar glow to the sky colour socket `out`; returns the new socket."""
    n = nt.nodes; L = nt.links
    tc = n.new('ShaderNodeTexCoord')
    nv = n.new('ShaderNodeVectorMath'); nv.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nv.inputs[0])
    sd = n.new('ShaderNodeCombineXYZ'); sd.name = 'aureole_dir'
    dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'
    L.new(nv.outputs[0], dt.inputs[0]); L.new(sd.outputs[0], dt.inputs[1])
    cl = n.new('ShaderNodeClamp'); cl.inputs['Min'].default_value = -1.0; cl.inputs['Max'].default_value = 1.0
    L.new(dt.outputs['Value'], cl.inputs['Value'])
    ac = n.new('ShaderNodeMath'); ac.operation = 'ARCCOSINE'; L.new(cl.outputs[0], ac.inputs[0])
    def lobe(width, weight):
        d_ = n.new('ShaderNodeMath'); d_.operation = 'DIVIDE'; L.new(ac.outputs[0], d_.inputs[0])
        d_.inputs[1].default_value = -width
        e_ = n.new('ShaderNodeMath'); e_.operation = 'EXPONENT'; L.new(d_.outputs[0], e_.inputs[0])
        m_ = n.new('ShaderNodeMath'); m_.operation = 'MULTIPLY'; L.new(e_.outputs[0], m_.inputs[0])
        m_.inputs[1].default_value = weight
        return m_.outputs[0]
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'
    L.new(lobe(math.radians(1.2), 0.65), ad.inputs[0]); L.new(lobe(math.radians(5.0), 0.35), ad.inputs[1])
    st = n.new('ShaderNodeValue'); st.name = 'aureole_str'; st.outputs[0].default_value = 0.0
    mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(ad.outputs[0], mm.inputs[0]); L.new(st.outputs[0], mm.inputs[1])
    # compensation for a sky background lowered after sky() (and a raised sun_intensity): _aureole_comp_update
    cp = n.new('ShaderNodeValue'); cp.name = 'aureole_comp'; cp.outputs[0].default_value = 1.0
    mq = n.new('ShaderNodeMath'); mq.operation = 'MULTIPLY'; L.new(mm.outputs[0], mq.inputs[0]); L.new(cp.outputs[0], mq.inputs[1])
    mm = mq
    S['aureole_comp'] = cp
    # camera rays only: the glow is seen, it does not relight the scene (lighting stays as before)
    lp = n.new('ShaderNodeLightPath')
    mc = n.new('ShaderNodeMath'); mc.operation = 'MULTIPLY'
    L.new(mm.outputs[0], mc.inputs[0]); L.new(lp.outputs['Is Camera Ray'], mc.inputs[1])
    mm = mc
    col = n.new('ShaderNodeRGB'); col.name = 'aureole_col'; col.outputs[0].default_value = (1, 0.9, 0.75, 1)
    sc_ = n.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'
    L.new(col.outputs[0], sc_.inputs[0]); L.new(mm.outputs[0], sc_.inputs['Scale'])
    one = n.new('ShaderNodeVectorMath'); one.operation = 'ADD'
    L.new(sc_.outputs[0], one.inputs[0]); one.inputs[1].default_value = (1.0, 1.0, 1.0)
    sm = n.new('ShaderNodeVectorMath'); sm.operation = 'MULTIPLY'      # gain on the sky's own radiance
    L.new(out, sm.inputs[0]); L.new(one.outputs[0], sm.inputs[1])
    S['aureole_dir'] = sd; S['aureole_str'] = st; S['aureole_col'] = col
    return sm.outputs[0]


def _aureole_update(elev, azim, strength=None, color=None, frame=None):
    """Point the aureole at the sun and set its strength / colour (called by sky() and set_sun())."""
    sd = S.get('aureole_dir'); st = S.get('aureole_str'); col = S.get('aureole_col')
    if sd is None:
        return
    a = S.get('aureole', {'k': 1.0, 'aerosol': 1.5})
    v = sun_vector(elev, azim)
    for i in range(3):
        sd.inputs[i].default_value = v[i]
    if strength is None:
        strength = S['sun'].data.energy if 'sun' in S else 4.5
    fade = smoothstep(-2.0, 1.5, elev)
    st.outputs[0].default_value = AUREOLE_K * a['k'] * strength / 4.5 * min(2.5, a['aerosol'] / 1.5) * fade
    if color is not None:
        c = tuple(color)[:3]
        mx = max(max(c), 1e-6)
        col.outputs[0].default_value = (c[0] / mx, c[1] / mx, c[2] / mx, 1.0)
    if frame is not None:
        for i in range(3):
            sd.inputs[i].keyframe_insert('default_value', frame=frame)
        st.outputs[0].keyframe_insert('default_value', frame=frame)
        col.outputs[0].keyframe_insert('default_value', frame=frame)


def set_sun(elev, azim, strength=None, kelvin=None, frame=None):
    sun = S['sun']; s = S['sky_node']
    d = sun_vector(elev, azim)
    sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    s.sun_elevation = math.radians(elev)
    s.sun_rotation = math.radians(azim)  # calibrated: Blender sky rotation == compass azimuth
    if strength is not None:
        sun.data.energy = strength
    if kelvin is not None:
        sun.data.color = blackbody_rgb(kelvin)
    _aureole_update(elev, azim, sun.data.energy, sun.data.color, frame)
    if frame is not None:
        sun.keyframe_insert('rotation_euler', frame=frame)
        s.keyframe_insert('sun_elevation', frame=frame)
        s.keyframe_insert('sun_rotation', frame=frame)
        sun.data.keyframe_insert('energy', frame=frame)
        sun.data.keyframe_insert('color', frame=frame)


def camera(name='Cam', lens=35.0, sensor=36.0, fstop=None, clip_end=60000.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.sensor_fit = 'HORIZONTAL'
    cd.clip_start = 0.1
    cd.clip_end = clip_end
    cam = bpy.data.objects.new(name, cd)
    link(cam)
    tgt = bpy.data.objects.new(name + '_tgt', None)
    link(tgt)
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    if fstop:
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = cam
    return cam, tgt


def ease_keys(idblock, path, keys, interp='BEZIER', index=-1):
    """keys: list of (frame, value). Bezier with auto-clamped handles (smooth ease)."""
    for f, v in keys:
        setattr_path(idblock, path, v)
        idblock.keyframe_insert(path, frame=f, index=index)
    for fc in fcurves_of(idblock):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'


def setattr_path(idblock, path, v):
    obj = idblock
    parts = path.split('.')
    for p_ in parts[:-1]:
        obj = getattr(obj, p_)
    setattr(obj, parts[-1], v)


class Shot:
    """A camera move. keys: list of (t_seconds_within_shot, cam_loc, target_loc, lens)."""

    def __init__(self, name, start, dur, keys, fstop=None, roll=0.0, setup=None, shake=0.0,
                 interp='BEZIER'):
        self.name, self.start, self.dur, self.keys = name, start, dur, keys
        self.fstop, self.roll, self.setup, self.shake, self.interp = fstop, roll, setup, shake, interp


def build_shot_cameras(shots, fps=24):
    """Create one camera per shot; returns list of (shot, cam, frame_start, frame_end).
    Each shot is rendered with its own frame range (shot-local time starts at frame 1)."""
    out = []
    for sh in shots:
        cam, tgt = camera('Cam_' + sh.name, lens=sh.keys[0][3], fstop=sh.fstop)
        f0 = 1
        f1 = int(round(sh.dur * fps))
        ck = [(f0 + k[0] * fps, Vector(k[1])) for k in sh.keys]
        tk = [(f0 + k[0] * fps, Vector(k[2])) for k in sh.keys]
        lk = [(f0 + k[0] * fps, k[3]) for k in sh.keys]
        ease_keys(cam, 'location', ck, sh.interp)
        ease_keys(tgt, 'location', tk, sh.interp)
        ease_keys(cam.data, 'lens', lk, sh.interp)
        if sh.shake > 0:
            for fc in fcurves_of(cam):
                if fc.data_path == 'location':
                    md = fc.modifiers.new('NOISE')
                    md.scale = 40.0
                    md.strength = sh.shake
                    md.phase = random.random() * 100
        if sh.roll:
            cam.constraints['Track To'].up_axis = 'UP_Y'
        out.append((sh, cam, f0, f1))
    return out


# ----------------------------------------------------------------------------
# terrain
# ----------------------------------------------------------------------------

def warped_grid(half_extent, n, core=0.12, power=2.4):
    """Grid coordinates in [-half, half] that are dense near the origin."""
    u = np.linspace(-1, 1, n)
    w = np.sign(u) * (core * np.abs(u) + (1 - core) * np.abs(u) ** power)
    return w * half_extent


def terrain(name, height_fn, half_extent=20000.0, n=400, center=(0, 0), mat=None, core=0.12,
            power=2.4, collection=None):
    xs = warped_grid(half_extent, n, core, power) + center[0]
    ys = warped_grid(half_extent, n, core, power) + center[1]
    X, Y = np.meshgrid(xs, ys)
    Z = height_fn(X, Y)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(n * n).reshape(n, n)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
    faces = np.stack([a, b, c, d], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
    me.loops.add(len(faces) * 4)
    me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * 4).astype(np.int32))
    me.update(calc_edges=True)
    me.validate()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    S.setdefault('terrains', []).append((height_fn, float(center[0]), float(center[1]), float(half_extent)))
    return link(ob, collection)


def fbm(X, Y, scale=0.01, octaves=5, seed=0, persistence=0.5):
    """Cheap value-noise fbm on numpy arrays (deterministic)."""
    rng = np.random.default_rng(seed)
    total = np.zeros_like(X, dtype=np.float64)
    amp = 1.0; freq = scale; norm = 0
    for o in range(octaves):
        phase = rng.uniform(0, 1000, 4)
        total += amp * (np.sin(X * freq * 1.0 + phase[0]) * np.cos(Y * freq * 1.13 + phase[1]) +
                        np.sin((X * 0.71 - Y * 0.69) * freq * 1.7 + phase[2]) * 0.5 +
                        np.cos((X * 0.31 + Y * 0.95) * freq * 2.3 + phase[3]) * 0.3)
        norm += amp * 1.8
        amp *= persistence; freq *= 2.03
    return total / norm


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def mat_ground(name, colors, scale=0.004, rough=0.9, bump=0.3, bump_scale=0.5, fog=True, slope_rock=None,
               detail_scale=0.08, low=None):
    """Large-scale ground: blend of up to 3 colours by multi-scale noise; optional rock on slopes."""
    m = _new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.3
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = detail_scale; nz2.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz2.inputs['Vector'])
    mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = 0.6
    L.new(nz.outputs['Fac'], mm.inputs[0])
    mm2 = n.new('ShaderNodeMath'); mm2.operation = 'MULTIPLY'; mm2.inputs[1].default_value = 0.4
    L.new(nz2.outputs['Fac'], mm2.inputs[0]); L.new(mm2.outputs[0], mm.inputs[2])
    cr = n.new('ShaderNodeValToRGB')
    L.new(mm.outputs[0], cr.inputs['Fac'])
    els = cr.color_ramp.elements
    els[0].position = 0.35; els[0].color = hexc(colors[0])
    els[1].position = 0.65; els[1].color = hexc(colors[1])
    if len(colors) > 2:
        e3 = els.new(0.5); e3.color = hexc(colors[2])
    col = cr.outputs['Color']
    if slope_rock:
        geo = n.new('ShaderNodeNewGeometry')
        sep = n.new('ShaderNodeSeparateXYZ')
        L.new(geo.outputs['Normal'], sep.inputs[0])
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.92; mr.inputs['From Max'].default_value = 0.8
        L.new(sep.outputs['Z'], mr.inputs['Value'])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        L.new(mr.outputs['Result'], mx.inputs['Factor'])
        L.new(col, mx.inputs['A'])
        mx.inputs['B'].default_value = hexc(slope_rock)
        col = mx.outputs['Result']
    if low:
        # low=(z_full, z_none, colorA, colorB): lowland colours below z_full, fading out by z_none
        z0, z1, ca, cb = low
        sepz = n.new('ShaderNodeSeparateXYZ')
        L.new(tc.outputs['Object'], sepz.inputs[0])
        mrz = n.new('ShaderNodeMapRange')
        mrz.inputs['From Min'].default_value = z0; mrz.inputs['From Max'].default_value = z1
        mrz.inputs['To Min'].default_value = 1.0; mrz.inputs['To Max'].default_value = 0.0
        L.new(sepz.outputs['Z'], mrz.inputs['Value'])
        lm = n.new('ShaderNodeMix'); lm.data_type = 'RGBA'
        L.new(nz2.outputs['Fac'], lm.inputs['Factor'])
        lm.inputs['A'].default_value = hexc(ca); lm.inputs['B'].default_value = hexc(cb)
        mx2 = n.new('ShaderNodeMix'); mx2.data_type = 'RGBA'
        L.new(mrz.outputs['Result'], mx2.inputs['Factor'])
        L.new(col, mx2.inputs['A']); L.new(lm.outputs['Result'], mx2.inputs['B'])
        col = mx2.outputs['Result']
    L.new(col, p.inputs['Base Color'])
    if bump > 0:
        bn = n.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = bump_scale; bn.inputs['Detail'].default_value = 10
        L.new(tc.outputs['Object'], bn.inputs['Vector'])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.3
        L.new(bn.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], p.inputs['Normal'])
    _finish_material(m, p.outputs[0], fog)
    return m


def water_plane(name, size, z, mat, loc=(0, 0), subdiv=0, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=max(1, subdiv), y_segments=max(1, subdiv), size=size / 2)
    ob = bm_to_obj(name, bm, mat, collection, loc=(loc[0], loc[1], z))
    S.setdefault('waters', []).append((float(z), float(loc[0]), float(loc[1]), size / 2))
    return ob


def ocean(name, z=0.0, size=400.0, repeat=6, resolution=12, wave_scale=1.2, choppiness=1.0,
          wind=8.0, mat=None, fps=24, duration_frames=1500, foam=False, loc=(0, 0), collection=None):
    """Ocean modifier sea with animated time."""
    S.setdefault('waters', []).append((float(z), float(loc[0]), float(loc[1]), size * repeat / 2))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1)
    ob = bm_to_obj(name, bm, mat, collection, loc=(loc[0], loc[1], z))
    md = ob.modifiers.new('Ocean', 'OCEAN')
    md.geometry_mode = 'GENERATE'
    md.resolution = resolution
    md.spatial_size = int(size)
    md.repeat_x = repeat; md.repeat_y = repeat
    md.wave_scale = wave_scale
    md.choppiness = choppiness
    md.wind_velocity = wind
    md.random_seed = 3
    if foam:
        md.use_foam = True
        md.foam_layer_name = 'foam'
    md.time = 0
    md.keyframe_insert('time', frame=0)
    md.time = duration_frames / fps
    md.keyframe_insert('time', frame=duration_frames)
    _linear_fcurves(ob)
    ob.location.x -= size * repeat / 2
    ob.location.y -= size * repeat / 2
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    return ob


# ----------------------------------------------------------------------------
# vegetation
# ----------------------------------------------------------------------------
# Trees, palms, reeds and ground cover. Every builder returns ONE mesh object at the origin
# (base at z=0), meant to be used as a hidden template and instanced with scatter()/instance().
# Leaf cards are instanced together with the template, so their cost is per template, not per
# instance: a 5000-card crown costs ~20k triangles once, whatever the number of copies.
#
# Crown shading: make_tree/leafify write a per-vertex float attribute 'leaf_ao' (0 = outer
# leaves, up to ~0.8 deep inside the crown). leaf_ao(mat) patches a leaf material to darken
# toward it (mat_leaf does this automatically); materials without the patch ignore it.

LEAF_AO_ATTR = 'leaf_ao'


def _color_inputs(m):
    out = []
    for nd in m.node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            out.append(nd.inputs['Base Color'])
        elif nd.type in ('BSDF_TRANSLUCENT', 'BSDF_DIFFUSE'):
            out.append(nd.inputs['Color'])
    return out


def _mix_into_colors(m, fac_socket, color, blend='MIX', fac_scale=1.0):
    """Insert a colour mix in front of every BSDF colour input of material m."""
    nt = m.node_tree; L = nt.links
    col = hexc(color) if isinstance(color, str) else tuple(color)
    if fac_scale != 1.0:
        mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.use_clamp = True
        mm.inputs[1].default_value = fac_scale
        L.new(fac_socket, mm.inputs[0]); fac_socket = mm.outputs[0]
    for inp in _color_inputs(m):
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend
        if inp.is_linked:
            src = inp.links[0].from_socket
            L.new(src, mx.inputs['A'])
        else:
            mx.inputs['A'].default_value = tuple(inp.default_value)
        mx.inputs['B'].default_value = col
        L.new(fac_socket, mx.inputs['Factor'])
        L.new(mx.outputs['Result'], inp)
    return m


def leaf_ao(m, tint=(0.30, 0.33, 0.22, 1.0)):
    """Make material m darken with the 'leaf_ao' vertex attribute (inner-crown occlusion).
    Idempotent; meshes without the attribute render unchanged."""
    if m is None or m.get('tk_ao'):
        return m
    nt = m.node_tree; L = nt.links
    at = nt.nodes.new('ShaderNodeAttribute')
    at.attribute_type = 'GEOMETRY'; at.attribute_name = LEAF_AO_ATTR
    _mix_into_colors(m, at.outputs['Factor'], tint, blend='MULTIPLY')
    # leafy relief on the crown core (zero where leaf_ao = 0, i.e. on outer cards / other meshes)
    for nd in list(nt.nodes):
        if nd.type == 'BSDF_PRINCIPLED' and not nd.inputs['Normal'].is_linked:
            tc = nt.nodes.new('ShaderNodeTexCoord')
            vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 7.0
            L.new(tc.outputs['Object'], vo.inputs['Vector'])
            st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.use_clamp = True
            st.inputs[1].default_value = 1.6
            L.new(at.outputs['Factor'], st.inputs[0])
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = 0.05
            L.new(st.outputs[0], bp.inputs['Strength'])
            L.new(vo.outputs['Distance'], bp.inputs['Height'])
            L.new(bp.outputs['Normal'], nd.inputs['Normal'])
            break
    m['tk_ao'] = 1
    return m


def leaf_two_tone(m, under='#C8CEC0', amount=0.85, copy=True):
    """Two-tone leaf: back faces of the cards show `under` (silver undersides of white poplar,
    olive). With copy=True a patched copy '<name>_2t' is returned and m is left untouched."""
    if m is None:
        return m
    if copy:
        nm = m.name + '_2t'
        m2 = bpy.data.materials.get(nm)
        if m2 is not None:
            return m2
        m2 = m.copy(); m2.name = nm
        m = m2
    if m.get('tk_2t'):
        return m
    geo = m.node_tree.nodes.new('ShaderNodeNewGeometry')
    _mix_into_colors(m, geo.outputs['Backfacing'], under, 'MIX', amount)
    m['tk_2t'] = 1
    return m


TREE_CORE_DARK = 0.45      # pass 6: split-crown core albedo = this x the leaf colour


def _core_mat(m, dark=None):
    """Pass 6: material for the visible core of a split crown: a copy of the leaf material whose colours
    are multiplied by TREE_CORE_DARK (0.45), fully rough with no specular sheen (the smooth core no
    longer shows contour-line highlights), translucency halved. Cached as '<leaf>_core'."""
    if m is None:
        return m
    dark = TREE_CORE_DARK if dark is None else dark
    nm = '%s_core%02d' % (m.name, int(round(dark * 100)))
    c = bpy.data.materials.get(nm)
    if c is not None:
        return c
    c = m.copy(); c.name = nm
    nt = c.node_tree
    vv = nt.nodes.new('ShaderNodeValue'); vv.outputs[0].default_value = 1.0
    _mix_into_colors(c, vv.outputs[0], (dark, dark, dark, 1.0), blend='MULTIPLY')
    for nd in nt.nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            nd.inputs['Roughness'].default_value = 1.0
            if 'Specular IOR Level' in nd.inputs:
                nd.inputs['Specular IOR Level'].default_value = 0.0
        if nd.type == 'MIX_SHADER' and not nd.inputs[0].is_linked:
            nd.inputs[0].default_value *= 0.5
        if nd.type == 'TEX_VORONOI':          # leaf_ao relief: fine leafy grain, not contour rings
            nd.inputs['Scale'].default_value = 30.0
        if nd.type == 'BUMP':
            nd.inputs['Distance'].default_value = 0.02
    return c


def _tk_leaf(name, color, translucency=0.3, rough=0.6, var_color=None):
    """Cached auxiliary leaf material (dead fronds, plumes, flowers)."""
    m = bpy.data.materials.get(name)
    return m if m is not None else mat_leaf(name, color, translucency, rough, var_color=var_color)


def _tk_mat(name, color, **kw):
    m = bpy.data.materials.get(name)
    return m if m is not None else mat(name, color, **kw)


def _set_ao(ob, centre, radius, strength=0.55, zfac=0.4, flat=1.0):
    """Write the 'leaf_ao' point attribute: darker toward the crown centre and its underside."""
    if strength <= 0:
        return
    me = ob.data
    n = len(me.vertices)
    if n == 0:
        return
    co = np.empty(n * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    c = np.array(centre, dtype=np.float32)
    d = (co - c) / np.array([1.0, 1.0, max(0.2, flat)], dtype=np.float32)
    r = np.linalg.norm(d, axis=1) / max(radius, 1e-3)
    v = strength * np.clip(1.0 - r, 0.0, 1.0) ** 0.8
    v += strength * zfac * np.clip((c[2] - co[:, 2]) / max(radius, 1e-3), 0.0, 1.0)
    at = me.attributes.get(LEAF_AO_ATTR)
    if at is not None and at.domain == 'POINT' and at.data_type == 'FLOAT':
        old = np.empty(n, dtype=np.float32); at.data.foreach_get('value', old)
        v = v + old                     # additive: keeps the crown-core base darkening
    else:
        at = me.attributes.new(LEAF_AO_ATTR, 'FLOAT', 'POINT')
    v = np.clip(v, 0.0, 0.85).astype(np.float32)
    at.data.foreach_set('value', v)


def _set_const_ao(ob, value):
    me = ob.data
    at = me.attributes.get(LEAF_AO_ATTR) or me.attributes.new(LEAF_AO_ATTR, 'FLOAT', 'POINT')
    at.data.foreach_set('value', np.full(len(me.vertices), value, dtype=np.float32))


class _MB:
    """Tiny mesh builder: python lists of verts/faces with per-face material index."""

    def __init__(self):
        self.v = []; self.f = []; self.mi = []

    def poly(self, pts, mi=0):
        b = len(self.v)
        self.v.extend(tuple(p) for p in pts)
        self.f.append(tuple(range(b, b + len(pts)))); self.mi.append(mi)

    def ribbon(self, left, right, mi=0):
        """Quads between two polylines of equal length."""
        b = len(self.v); n = len(left)
        self.v.extend(tuple(p) for p in left); self.v.extend(tuple(p) for p in right)
        for i in range(n - 1):
            self.f.append((b + i, b + i + 1, b + n + i + 1, b + n + i)); self.mi.append(mi)

    def obj(self, name, mats, collection=None, smooth=False):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        if self.mi:
            me.polygons.foreach_set('material_index', self.mi)
        me.validate(clean_customdata=False)
        me.update()
        if smooth:
            me.shade_smooth()
        for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
            if m is not None:
                me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        return link(ob, collection)


def _tube(bm, pts, radii, segs=8):
    """Tube along polyline pts with given radii; returns list of rings."""
    rings = []
    n = len(pts)
    for i, (p_, r) in enumerate(zip(pts, radii)):
        p_ = Vector(p_)
        if i < n - 1:
            t = (Vector(pts[i + 1]) - p_).normalized()
        else:
            t = (p_ - Vector(pts[i - 1])).normalized()
        a = t.orthogonal().normalized(); b = t.cross(a).normalized()
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            ring.append(bm.verts.new(p_ + r * (math.cos(th) * a + math.sin(th) * b)))
        rings.append(ring)
    for i in range(n - 1):
        for k in range(segs):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
    return rings


def _ptube(bm, pts, radii, segs=6, cap=False):
    """Tube with parallel-transport frames (no twisting on curved branches); optional tip cap."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    if n < 2:
        return []
    tans = []
    for i in range(n):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)])
        tans.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    a = tans[0].orthogonal().normalized()
    rings = []
    for i in range(n):
        t = tans[i]
        a = a - t * a.dot(t)
        if a.length < 1e-6:
            a = t.orthogonal()
        a.normalize(); b = t.cross(a)
        rings.append([bm.verts.new(pts[i] + radii[i] * (math.cos(2 * math.pi * k / segs) * a +
                                                          math.sin(2 * math.pi * k / segs) * b)) for k in range(segs)])
    for i in range(n - 1):
        for k in range(segs):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
    if cap:
        tip = bm.verts.new(pts[-1] + tans[-1] * radii[-1] * 0.6)
        for k in range(segs):
            bm.faces.new((rings[-1][k], rings[-1][(k + 1) % segs], tip))
    return rings


def _grow(bm, p0, d, L, r, depth, rnd, tips, kids=(2, 3), spread=0.6, decay=0.7, wob=0.15, rise=0.0,
          gravity=0.0, segs=6, nseg=4, taper=0.6, nodes=None, kid_r=0.85):
    """Recursive branch: a wobbly tapered tube, then `kids` children spreading by `spread` rad.
    Appends (end, direction, radius) of every terminal branch to tips; every branch point to nodes."""
    pts = [Vector(p0)]; rs = [r]
    cur = Vector(p0); dd = Vector(d).normalized()
    for i in range(1, nseg + 1):
        dd = (dd + Vector((rnd.uniform(-wob, wob), rnd.uniform(-wob, wob),
                           rnd.uniform(-wob, wob) + rise - gravity))).normalized()
        cur = cur + dd * (L / nseg)
        pts.append(cur.copy()); rs.append(r * (1 - (1 - taper) * i / nseg))
        if nodes is not None:
            nodes.append((cur.copy(), dd.copy(), depth))
    _ptube(bm, pts, rs, segs, cap=depth <= 0)
    if depth <= 0:
        tips.append((cur.copy(), dd.copy(), rs[-1]))
        return
    k = rnd.randint(*kids)
    a0 = rnd.uniform(0, 2 * math.pi)
    perp0 = dd.orthogonal().normalized()
    for j in range(k):
        perp = Matrix.Rotation(a0 + 2 * math.pi * j / k + rnd.uniform(-0.4, 0.4), 3, dd) @ perp0
        sp = spread * rnd.uniform(0.7, 1.25)
        cd = (dd * math.cos(sp) + perp * math.sin(sp)).normalized()
        _grow(bm, cur, cd, L * decay * rnd.uniform(0.8, 1.15), rs[-1] * kid_r, depth - 1, rnd, tips, kids, spread,
              decay, wob, rise, gravity, max(4, segs - 1), nseg, taper, nodes, kid_r)


# --- leaf cards ---------------------------------------------------------------

# card outlines as (u along leaf, v across) ; v is scaled by width (= L*elong), except 'lobed'
_CARD = {
    'leaf': [(0, 0), (0.4, 0.5), (1.0, 0.0), (0.4, -0.5)],                       # kite: 2 triangles
    'leaf6': [(0, 0), (0.3, 0.5), (0.72, 0.38), (1.0, 0.0), (0.72, -0.38), (0.3, -0.5)],
    'round': [(0, 0), (0.2, 0.5), (0.65, 0.5), (1.0, 0.0), (0.65, -0.5), (0.2, -0.5)],
}
# grape / plane / white-poplar style palmate leaf: (angle, radius) pairs, sinuses between lobes
_LOBED = [(-1.25, 0.55), (-0.95, 0.38), (-0.7, 0.85), (-0.35, 0.55), (0.0, 1.0), (0.35, 0.55), (0.7, 0.85),
          (0.95, 0.38), (1.25, 0.55)]


def leafify(obj, leaf_mat=None, n=None, size=0.15, seed=0, elong=0.55, out=0.04, only=False, lobed=False,
            shape=None, droop=0.35, density=1.0, max_cards=12000, card_mat=None, spread=0.5, name=None,
            outer=0.0, outer_dist=None, inner=0.0, inner_dist=None):
    """Cover the leaf-material faces of obj with individual leaf cards (reads up close).

    Compatible with the scene-02 helper: leafify(ob, leaf_mat, n, size, seed, elong, out, only, lobed).
    leaf_mat: faces carrying this material are sampled (default: the object's last material).
    n: number of cards; None -> density * leaf area / (0.45 size^2), capped at max_cards.
    shape: 'leaf' (default, kite), 'leaf6' (hexagon), 'lobed' (palmate, = lobed=True), 'round', 'needle' (6 needles
      per card, pines), 'spray' (long drooping feathery strip, tamarisk), 'blade' (narrow strap).
    Memory: Cycles costs roughly 0.5 KB per card vertex (kite 4, needle tuft 12, lobed 10 verts),
    i.e. ~2 MB per 1000 kite cards per template; budget hero templates accordingly.
    droop: downward bias of the card direction (spray: strength of the hanging curve).
    card_mat: material for the new cards (default leaf_mat), e.g. flowers or plumes.
    only: drop the source surface and return the cards alone.
    outer / inner: fractions of the cards pushed off the sampled surface: `outer` of them outward
      (along the face normal) by up to outer_dist (default 4*size), so the silhouette is ragged
      instead of a skin; `inner` of them inward by 0.2-1.0 * inner_dist (default 3*size), so holes
      and lobe gaps show leaves behind them instead of an empty core.
    Returns the joined object (same name)."""
    rnd = random.Random(seed)
    rng = np.random.default_rng(seed)
    shape = shape or ('lobed' if lobed else 'leaf')
    me = obj.data
    mats = list(me.materials)
    if leaf_mat is None and mats:
        leaf_mat = mats[-1]
    idx = [i for i, m in enumerate(mats) if m == leaf_mat] if mats else [0]
    np_ = len(me.polygons)
    if np_ == 0 or not idx:
        return obj
    cen = np.empty(np_ * 3, dtype=np.float64); me.polygons.foreach_get('center', cen); cen = cen.reshape(-1, 3)
    nor = np.empty(np_ * 3, dtype=np.float64); me.polygons.foreach_get('normal', nor); nor = nor.reshape(-1, 3)
    are = np.empty(np_, dtype=np.float64); me.polygons.foreach_get('area', are)
    mi = np.empty(np_, dtype=np.int32); me.polygons.foreach_get('material_index', mi)
    sel = np.isin(mi, idx) & (are > 0)
    if not sel.any():
        return obj
    cen, nor, are = cen[sel], nor[sel], are[sel]
    if n is None:
        n = int(density * are.sum() / (0.45 * size * size))
    n = int(max(0, min(n, max_cards)))
    if n == 0:
        return obj
    pick = rng.choice(len(are), size=n, p=are / are.sum())
    C = cen[pick]; N = nor[pick]
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    up = np.where(np.abs(N[:, 2:3]) > 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 0, 1.0]]))
    T0 = np.cross(N, up); T0 /= np.maximum(np.linalg.norm(T0, axis=1, keepdims=True), 1e-9)
    B0 = np.cross(N, T0)
    th = rng.uniform(0, 2 * math.pi, n)[:, None]
    T = np.cos(th) * T0 + np.sin(th) * B0
    T = T + N * rng.uniform(-spread, 0.7, n)[:, None] + np.array([[0, 0, -droop]])
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    B = np.cross(N, T); B /= np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-9)
    Lc = size * rng.uniform(0.7, 1.3, n)[:, None]
    O = C + N * size * rng.uniform(-0.3, 1.0, n)[:, None] + rng.uniform(-1, 1, (n, 3)) * size * 0.5
    if outer > 0 or inner > 0:
        u = rng.random(n)
        po = u < outer
        pi_ = (u >= outer) & (u < outer + inner)
        od = 4.0 * size if outer_dist is None else float(outer_dist)
        idd = 3.0 * size if inner_dist is None else float(inner_dist)
        # outliers: sqrt-biased toward the skin so the edge frays rather than floats
        O[po] += N[po] * (od * np.sqrt(rng.uniform(0.02, 1.0, int(po.sum()))))[:, None]
        O[pi_] -= N[pi_] * (idd * rng.uniform(0.2, 1.0, int(pi_.sum())))[:, None]
    polys = []      # list of (n, P, 3) arrays
    if shape in ('leaf', 'leaf6', 'round', 'blade'):
        outline = _CARD['leaf' if shape == 'blade' else shape]
        el = elong if shape != 'blade' else min(elong, 0.12)
        P = np.stack([O + T * Lc * u + B * Lc * el * v for u, v in outline], axis=1)
        polys.append(P)
    elif shape == 'lobed':
        pts = [O]
        for ang, rr in _LOBED:
            pts.append(O + (T * math.cos(ang) + B * math.sin(ang)) * Lc * rr)
        polys.append(np.stack(pts, axis=1))
    elif shape == 'needle':
        # tuft: 4 thin needles fanning around the card direction
        w = np.maximum(Lc * max(elong, 0.02) * 0.5, 0.004)
        for j in range(4):
            a = 2 * math.pi * j / 4 + rng.uniform(-0.4, 0.4, n)[:, None]
            Dj = T * 0.75 + (np.cos(a) * B + np.sin(a) * N) * 0.65
            Dj /= np.maximum(np.linalg.norm(Dj, axis=1, keepdims=True), 1e-9)
            Sj = np.cross(Dj, N); Sj /= np.maximum(np.linalg.norm(Sj, axis=1, keepdims=True), 1e-9)
            Lj = Lc * rng.uniform(0.7, 1.1, n)[:, None]
            polys.append(np.stack([O - Sj * w, O + Sj * w, O + Dj * Lj], axis=1))
    elif shape == 'spray':
        # feathery hanging strip: 4 sections curving down, narrow; reads as tamarisk whips
        segs = 4
        w = Lc * max(elong, 0.03)
        left = []; right = []
        for s in range(segs + 1):
            t = s / segs
            c = O + T * Lc * t + np.array([[0, 0, -1.0]]) * Lc * droop * t * t
            ww = w * (1 - 0.8 * t) * (0.5 + 0.5 * min(1.0, t * 4 + 0.25))
            left.append(c + B * ww); right.append(c - B * ww)
        polys.append(np.stack(left + right[::-1], axis=1))
    else:
        raise ValueError('leafify: unknown shape %r' % shape)
    V = []; F = []
    for P in polys:
        cnt, k, _ = P.shape
        base = len(V)
        V.extend(map(tuple, P.reshape(-1, 3).tolist()))
        F.extend(tuple(range(base + i * k, base + i * k + k)) for i in range(cnt))
    nm = name or obj.name
    me2 = bpy.data.meshes.new(nm + '_lv')
    me2.from_pydata(V, [], F)
    me2.validate(clean_customdata=False)
    me2.materials.append(card_mat or leaf_mat)
    lo = link(bpy.data.objects.new(nm + '_lv', me2), None)
    lo.matrix_world = obj.matrix_world.copy()
    if only:
        bpy.data.objects.remove(obj, do_unlink=True)
        lo.name = nm
        return lo
    return join([obj, lo], nm)


# --- trees ----------------------------------------------------------------------

TREE_KINDS = ('broadleaf', 'olive', 'cypress', 'acacia', 'poplar', 'pine', 'stone_pine', 'tamarisk',
              'multistem', 'sycomore_fig', 'white_poplar')


def _crown(name, blobs, ml, disp=0.45, noise=0.6, sub=3, cull=False):
    """Smooth crown core: union of (centre, (rx, ry, rz)) ellipsoids, subdivided, cloud-displaced.
    cull: drop the faces that lie inside another blob (overlapping lobes / tufts), so the core is
    a single ragged shell and leaf cards are not wasted inside the crown."""
    bm = bmesh.new()
    for c, r in blobs:
        m = Matrix.Translation(c) @ Matrix.Diagonal((r[0], r[1], r[2], 1))
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0, matrix=m)
    keep = None
    if cull and len(blobs) > 1:
        bm.faces.ensure_lookup_table()
        nf = len(bm.faces); per = nf // len(blobs)
        fc = np.array([f.calc_center_median() for f in bm.faces], dtype=np.float32)
        C = np.array([c for c, _ in blobs], dtype=np.float32)
        Rr = np.array([r for _, r in blobs], dtype=np.float32) * 0.93
        own = np.arange(nf) // per
        inside = np.zeros(nf, dtype=bool)
        for k in range(len(blobs)):
            q = ((fc - C[k]) / Rr[k]) ** 2
            ins = q.sum(axis=1) < 1.0
            ins &= own != k
            inside |= ins
        dead = [f for f, d_ in zip(bm.faces, inside) if d_]
        if dead and len(dead) < nf:
            bmesh.ops.delete(bm, geom=dead, context='FACES')
    cr = bm_to_obj(name + '_c', bm, ml, smooth=True)
    if disp > 0:
        d = cr.modifiers.new('d', 'DISPLACE')
        tex = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tex.noise_scale = noise
        d.texture = tex; d.strength = disp
        apply_modifiers(cr)
    return cr


def _blob_bounds(blobs):
    lo = np.array([[c[0] - r[0], c[1] - r[1], c[2] - r[2]] for c, r in blobs]).min(axis=0)
    hi = np.array([[c[0] + r[0], c[1] + r[1], c[2] + r[2]] for c, r in blobs]).max(axis=0)
    centre = (lo + hi) / 2
    rad = float(max(hi[0] - lo[0], hi[1] - lo[1])) / 2
    flat = float(hi[2] - lo[2]) / 2 / max(rad, 1e-3)
    return centre, rad, flat


LOBED_KINDS = ('broadleaf', 'acacia', 'olive', 'sycomore_fig', 'white_poplar', 'multistem')

# crown='lobed' profiles: (default lobe count range, lobe radius / R, lobe-centre height range as a
# fraction of the crown depth above base_h, vertical flattening (mean; jittered per lobe), limb radius /
# trunk radius, number of primary scaffold limbs)
_LOBE_PROFILE = {
    'broadleaf': ((10, 13), 0.31, (0.3, 0.72), 0.72, 0.55, (3, 5)),
    'acacia': ((9, 12), 0.3, (0.62, 0.88), 0.5, 0.5, (3, 4)),
    'olive': ((9, 12), 0.29, (0.38, 0.75), 0.78, 0.5, (3, 4)),
    'sycomore_fig': ((11, 14), 0.32, (0.3, 0.66), 0.66, 0.5, (4, 6)),
    'white_poplar': ((10, 13), 0.3, (0.28, 0.78), 0.8, 0.55, (3, 4)),
    'multistem': ((9, 12), 0.3, (0.42, 0.85), 0.8, 1.0, (3, 5)),
}
TREE_CORE_SCALE = 0.7      # pass 6: split crowns: visible core = blob union x this (card_density >= 1)
TREE_CORE_AO = 0.25        # ... its constant leaf_ao on top of the 0.45x core material
TREE_CORE_SUB = 1          # icosphere level of the core clumps (2: smoother, ~4x the core vertices)
SPLIT_CORE_KINDS = ('broadleaf', 'acacia', 'olive', 'sycomore_fig', 'white_poplar', 'multistem', 'stone_pine')
STONE_PINE_PADS = (6, 9)   # pass 7: umbrella pads round the crown pad (radius ~0.35 R, ~40 % overlap)
STONE_PINE_THICK = 0.42    # x R: vertical thickness of a stone-pine pad (crown_flat 0.7); the domed crown pad is 1.4x
LOBE_OUTER = 0.25          # crown='lobed': fraction of the leaf cards scattered just outside the lobe skin
LOBE_INNER = 0.10          # ... and inside the lobes (fills the gaps between them)


def _bez(p0, c, p1, n, rnd, jit):
    pts = []
    for k in range(n + 1):
        t = k / n
        q = p0 * (1 - t) ** 2 + c * 2 * t * (1 - t) + p1 * t * t
        q += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5))) * jit * math.sin(math.pi * t)
        pts.append(q)
    return pts


def _lobed_scaffold(bm, rnd, kind, top, H, R, base_h, trunk_r, crown_flat, n=None):
    """Lobed crown for make_tree(crown='lobed'): 9-14 overlapping foliage lobes (radius 0.25-0.35 R,
    centres 0.35-0.8 R off the axis in a lower ring, an upper ring and 1-2 crown lobes), each lobe a
    flattened mass (flattening jittered 0.55-0.9) with 2-4 sub-lobes (0.4x) on its surface. Wood: 3-6
    primary scaffold limbs from the trunk top (multistem: 3-5 stems from the ground), each lobe fed by a
    secondary limb that leaves its nearest primary limb inside the crown, plus twigs into the lobe.
    Adds the wood to bm; returns (blobs, lobes) with lobes = [(centre, radius, flat)] for _set_lobe_ao
    and the card scatter."""
    (n0, n1), lrf, (z0, z1), fl, limb_f, (k0, k1) = _LOBE_PROFILE[kind]
    if n:
        N = int(n)
        if N < 9:                 # r4 counts (5-8 separate lobes) -> the same crown in the overlapping scheme
            N = int(round(N * 1.5))
    else:
        N = rnd.randint(n0, n1)
    N = max(4, N)
    blobs = []; lobes = []
    if kind == 'multistem':
        sr = min(trunk_r, 0.025 * H + 0.02)
        ns = rnd.randint(3, 5)
        prim = []          # (pts, radii, azimuth)
        for s in range(ns):
            a = 2 * math.pi * s / ns + rnd.uniform(-0.4, 0.4)
            base = Vector((math.cos(a) * sr * 1.5, math.sin(a) * sr * 1.5, 0))
            tip = Vector((math.cos(a) * R * 0.42, math.sin(a) * R * 0.42, H * rnd.uniform(0.5, 0.62)))
            ctrl = Vector((math.cos(a) * R * 0.1, math.sin(a) * R * 0.1, H * 0.3))
            pts = _bez(base, ctrl, tip, 5, rnd, sr)
            rs = [sr * (1.1 - 0.55 * k / 5) for k in range(6)]
            _ptube(bm, pts, rs, 6)
            prim.append((pts, rs, a))
        limb_r = sr * 0.6
        crown_lo, crown_hi = H * 0.3, H
    else:
        tr_ = max(trunk_r, 0.055 * H) if kind == 'sycomore_fig' else trunk_r
        limb_r = tr_ * limb_f
        crown_lo, crown_hi = base_h, H
        depth_ = crown_hi - crown_lo
        _lr = R * lrf * (12.0 / max(N, 6)) ** 0.3
        _lz = _lr * 0.725 * fl / 0.72 * crown_flat / 0.7
        _zt = crown_hi - _lz * 0.95
        _zl = min(max(crown_lo + depth_ * z0, _zt - 2.6 * _lz), crown_lo + depth_ * z1)
        z_tip = max(crown_lo + 0.2 * depth_, _zl - 0.45 * _lz)
        nk = rnd.randint(k0, k1)
        prim = []
        a0p = rnd.uniform(0, 2 * math.pi)
        for k in range(nk):
            a = a0p + 2 * math.pi * k / nk + rnd.uniform(-0.3, 0.3)
            p0 = Vector(top) - Vector((0, 0, rnd.uniform(0.0, 0.15) * max(base_h, 0.5)))
            rr = R * rnd.uniform(0.38, 0.52) * (1.2 if kind == 'acacia' else 1.0)
            tip = Vector((p0.x + math.cos(a) * rr, p0.y + math.sin(a) * rr,
                          z_tip * rnd.uniform(0.95, 1.03)))
            ctrl = Vector((p0.x + (tip.x - p0.x) * 0.3, p0.y + (tip.y - p0.y) * 0.3, p0.z + (tip.z - p0.z) * 0.7))
            pts = _bez(p0, ctrl, tip, 5, rnd, 0.03 * R)
            rs = [limb_r * (1.0 - 0.55 * j / 5) for j in range(6)]
            _ptube(bm, pts, rs, 7)
            prim.append((pts, rs, a))
    depth = crown_hi - crown_lo
    lr0 = R * lrf * (12.0 / max(N, 6)) ** 0.3
    lz_m = lr0 * 0.725 * fl / 0.72 * crown_flat / 0.7
    # tier heights: lower ring at zl, crown lobes at zt, upper ring between; the band is limited so
    # that the tiers overlap vertically (no bare forks between stacked pads)
    zt = crown_hi - lz_m * 0.95
    zl = max(crown_lo + depth * z0, zt - 2.6 * lz_m)
    zl = min(zl, crown_lo + depth * z1)
    n_top = 1 if N < 12 else 2
    n_up = max(2, int(round((N - n_top) * 0.38)))
    n_low = N - n_top - n_up
    a_low = rnd.uniform(0, 2 * math.pi); a_up = a_low + math.pi / max(n_up, 1)
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(N):
        flat_i = rnd.uniform(0.55, 0.9) * fl / 0.72 * crown_flat / 0.7
        if i < n_low:
            tier = 0
            a = a_low + 2 * math.pi * i / n_low + rnd.uniform(-0.3, 0.3) * 2 * math.pi / n_low
            rr = R * rnd.uniform(0.58, 0.8)
            lr = lr0 * rnd.uniform(0.88, 1.12)
            u = rnd.uniform(0.0, 0.2)
        elif i < n_low + n_up:
            tier = 1
            j = i - n_low
            a = a_up + 2 * math.pi * j / n_up + rnd.uniform(-0.3, 0.3) * 2 * math.pi / n_up
            rr = R * rnd.uniform(0.35, 0.58)
            lr = lr0 * rnd.uniform(0.9, 1.1)
            u = rnd.uniform(0.42, 0.62)
        else:
            tier = 2
            a = rnd.uniform(0, 2 * math.pi) + golden * i
            rr = R * rnd.uniform(0.05, 0.3)
            lr = lr0 * rnd.uniform(0.85, 1.0)
            u = 1.0
        lz = lr * flat_i
        zc = zl + (zt - zl) * u + rnd.uniform(-0.15, 0.15) * lz_m
        if tier == 2:
            zc = crown_hi - lz * 0.95
        zc = min(zc, crown_hi - lz * 0.9)
        if kind == 'multistem':
            zc += rnd.uniform(-0.3, 0.3) * min(1.0, H / 4.0) * 0.5
            zc = max(H * 0.4, min(zc, crown_hi - lz * 0.9))
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, zc))
        if kind != 'multistem':
            c += Vector((Vector(top).x, Vector(top).y, 0))
        # secondary limb from the nearest primary (by azimuth), leaving it at 40-90 % of its length
        pp, prs, _ = min(prim, key=lambda t: abs(math.atan2(math.sin(t[2] - a), math.cos(t[2] - a))))
        ji = rnd.randint(2, len(pp) - 1)
        p0 = pp[ji]; r0 = prs[ji] * 0.75
        cxy = Vector((c.x, c.y, 0)); oxy = Vector((p0.x, p0.y, 0))
        outv = (cxy - oxy).normalized() if (cxy - oxy).length > 1e-4 else Vector((math.cos(a), math.sin(a), 0))
        end = c - Vector((0, 0, lz * 0.3)) - outv * lr * 0.2
        if (end - p0).length > lr * 0.2:
            ctrl = p0.lerp(end, 0.5) + Vector((0, 0, 0.15 * (end - p0).length))
            pts = _bez(p0, ctrl, end, 3, rnd, 0.02 * R)
            rs = [r0 * (1.0 - 0.5 * k / 3) for k in range(4)]
            _ptube(bm, pts, rs, 5)
            dd = (pts[-1] - pts[-2]).normalized()
            rend = rs[-1]
        else:
            end = p0; dd = (end - pp[ji - 1]).normalized(); rend = r0
        tips = []
        _grow(bm, end, (dd + Vector((0, 0, 0.3))).normalized(), lr * 0.55, rend * 0.8, 1, rnd, tips,
              kids=(2, 3), spread=0.8, decay=0.6, wob=0.25, segs=4, nseg=3)
        # the lobe: a flattened main mass, 2-4 sub-lobes (0.4x) on its surface, outward ones hanging lower
        blobs.append((c, (lr * 0.82, lr * 0.82 * rnd.uniform(0.85, 1.12), lz * 0.82)))
        out_ = cxy.normalized() if cxy.length > 1e-4 else Vector((1, 0, 0))
        ns_ = rnd.randint(2, 4)
        b0 = rnd.uniform(0, 2 * math.pi)
        for k in range(ns_):
            ang = b0 + 2 * math.pi * k / ns_ + rnd.uniform(-0.6, 0.6)
            el = rnd.uniform(-0.35, 0.75)
            dvec = Vector((math.cos(ang) * math.cos(el), math.sin(ang) * math.cos(el), math.sin(el) * flat_i))
            o = dvec * lr * rnd.uniform(0.62, 0.8)
            o.z -= 0.2 * lz * max(0.0, Vector((dvec.x, dvec.y, 0)).normalized().dot(out_))
            sr_ = lr * rnd.uniform(0.36, 0.46)
            blobs.append((c + o, (sr_, sr_ * rnd.uniform(0.85, 1.12), sr_ * rnd.uniform(0.6, 0.95))))
        lobes.append((c, lr * 1.2, flat_i))
    return blobs, lobes


def _set_lobe_ao(ob, lobes, strength, R):
    """leaf_ao for lobed crowns: each lobe darkens toward its own centre and underside, faces of a
    lobe that look into the crown interior are darker, and the lower crown is darker overall."""
    me = ob.data
    n = len(me.vertices)
    if n == 0 or not lobes:
        return
    co = np.empty(n * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    C = np.array([l[0] for l in lobes], dtype=np.float32)
    LR = np.array([l[1] for l in lobes], dtype=np.float32)
    FL = np.array([max(0.2, l[2]) for l in lobes], dtype=np.float32)
    d = co[:, None, :] - C[None, :, :]
    dn = np.sqrt(d[..., 0] ** 2 + d[..., 1] ** 2 + (d[..., 2] / FL[None, :]) ** 2) / LR[None, :]
    j = np.argmin(dn, axis=1)
    rows = np.arange(n)
    dj = dn[rows, j]; vj = d[rows, j]; cj = C[j]; lrj = LR[j]
    v = 0.7 * strength * np.clip(1.0 - dj, 0.0, 1.0) ** 0.8
    v += 0.6 * strength * np.clip(-vj[:, 2] / lrj, 0.0, 1.0)                    # lobe underside
    ax = np.stack([-cj[:, 0], -cj[:, 1]], axis=1)                              # toward the crown axis
    axn = np.linalg.norm(ax, axis=1) + 1e-6
    facing = (vj[:, 0] * ax[:, 0] + vj[:, 1] * ax[:, 1]) / axn / lrj
    v += 0.5 * strength * np.clip(facing, 0.0, 1.0)
    z_lo, z_hi = float((C[:, 2] - LR).min()), float((C[:, 2] + LR).max())
    v += 0.35 * strength * np.clip((z_hi - co[:, 2]) / max(z_hi - z_lo, 1e-3), 0.0, 1.0) ** 2
    at = me.attributes.get(LEAF_AO_ATTR)
    if at is not None and at.domain == 'POINT' and at.data_type == 'FLOAT':
        old = np.empty(n, dtype=np.float32); at.data.foreach_get('value', old)
        v = v + old
    else:
        at = me.attributes.new(LEAF_AO_ATTR, 'FLOAT', 'POINT')
    at.data.foreach_set('value', np.clip(v, 0.0, 0.85).astype(np.float32))


def lod_crown_scale(crown_r, distance, lens=35.0, res_x=960, sensor=36.0, min_px=3.0, base=1.3):
    """Crown scale for a far template so that a crown of radius crown_r seen at `distance` m with
    a lens (mm) / sensor width (mm) / image width (px) is at least min_px pixels wide:
    max(base, min_px / projected_width_px). Pass it as make_tree(..., far_lod=True, lod_scale=...)."""
    px = 2.0 * crown_r / max(distance, 1e-3) * lens / sensor * res_x
    return max(base, min_px / max(px, 1e-6))


# far_lod crown shape per kind: (crown bottom / H, crown top / H, radius / R, (rx/rz) style)
_FAR_SHAPE = {
    'broadleaf': (0.3, 1.0, 1.0, 'round'), 'olive': (0.25, 1.0, 1.0, 'round'),
    'sycomore_fig': (0.25, 1.0, 1.0, 'round'), 'white_poplar': (0.28, 1.0, 0.95, 'round'),
    'multistem': (0.12, 1.0, 1.0, 'round'), 'tamarisk': (0.12, 1.0, 1.0, 'round'),
    'acacia': (0.5, 1.0, 1.0, 'flat'), 'stone_pine': (0.58, 1.0, 1.0, 'flat'),
    'pine': (0.35, 1.0, 0.85, 'round'), 'cypress': (0.06, 1.0, 0.6, 'flame'), 'poplar': (0.1, 1.0, 1.0, 'column'),
}


def _far_tree(name, height, crown_r, kind, seed, mats, trunk_r, crown_flat, ao, lod_scale):
    """make_tree(far_lod=True): solid irregular crown mass (lod_scale x the near crown, leaf
    material, no cards) on a short bole whose radius is at least 6 % of the crown width."""
    if kind not in _FAR_SHAPE:
        raise ValueError('make_tree: unknown kind %r (choose from %s)' % (kind, ', '.join(TREE_KINDS)))
    rnd = random.Random(seed)
    mt, ml = mats[0], mats[1]
    if ml is not None:
        leaf_ao(ml)
    H, R, s = float(height), float(crown_r), float(lod_scale)
    zb, zt, rf, style = _FAR_SHAPE[kind]
    rw = R * rf * s
    if style == 'flame':
        rw = max(rw, 0.8)
    elif style == 'column':
        rw = max(rw, 0.9)
    z_top = H * (1.0 + 0.04 * (s - 1.0))
    z_bot = H * zb
    if style in ('round',):
        # scaling the crown 1.3x grows it downward as well (the bole shrinks, not the tree height)
        z_bot = max(H * 0.08, z_top - (z_top - z_bot) * s)
    hz = (z_top - z_bot) / 2
    zc = z_bot + hz
    bm = bmesh.new()
    if style in ('flame', 'column'):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts:
            z = v.co.z
            taper = (1 - (z + 1) / 2 * 0.8) if style == 'flame' else (1 - abs(z) ** 3 * 0.5)
            v.co.x *= rw * taper; v.co.y *= rw * taper
            v.co.z = zc + z * hz
    elif kind == 'stone_pine':
        # pass 7: the near stone pine's merged umbrella dome (crown pad + ring pads overlapping ~40 % + top
        # bumps, ~0.3 x the crown width thick) on 3-5 short candelabra limbs forking below it
        hz_ = STONE_PINE_THICK * rw * 0.5 * min(1.0, crown_flat / 0.7) * 1.6     # far: fuller, reads at 1-2 km
        zc_ = z_top - hz_ * 1.05
        npad = rnd.randint(*STONE_PINE_PADS)
        rr0 = rw / (1.0 + math.pi / (0.6 * npad))
        pads = [((0, 0, zc_ - hz_ * 0.35), (0.5 * rw, 0.5 * rw, hz_ * 1.4))]
        a0 = rnd.uniform(0, 2 * math.pi)
        for i in range(npad):
            a = a0 + 2 * math.pi * i / npad + rnd.uniform(-0.3, 0.3)
            rr = rr0 * rnd.uniform(0.94, 1.04)
            r_ = math.pi * rr0 / (0.6 * npad) * rnd.uniform(0.92, 1.08)
            pads.append(((math.cos(a) * rr, math.sin(a) * rr, zc_ - hz_ * (0.5 + 0.45 * (rr / rw) ** 2)),
                         (r_, r_, hz_ * rnd.uniform(0.8, 0.95))))
        for i in range(3):
            a = rnd.uniform(0, 2 * math.pi); rr = rw * rnd.uniform(0.2, 0.4)
            pads.append(((math.cos(a) * rr, math.sin(a) * rr, zc_ + hz_ * 0.25), (0.26 * rw, 0.26 * rw, hz_ * 0.6)))
        for c, (ax, ay, az) in pads:
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0,
                                       matrix=Matrix.Translation(c) @ Matrix.Diagonal((ax, ay, az, 1)))
        z_bot = zc_ - hz_ * 1.3
    else:
        hz_ = hz if style == 'round' else max(0.6, hz) * min(1.0, crown_flat / 0.7)
        zc_ = zc if style == 'round' else z_top - hz_
        nb = rnd.randint(4, 6)
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0,
                                   matrix=Matrix.Translation((0, 0, zc_)) @ Matrix.Diagonal((rw * 0.78, rw * 0.78, hz_ * 0.85, 1)))
        for i in range(nb):
            a = 2 * math.pi * i / nb + rnd.uniform(-0.4, 0.4)
            rr = rw * rnd.uniform(0.3, 0.45)
            r_ = rw * rnd.uniform(0.5, 0.62)
            c = (math.cos(a) * rr, math.sin(a) * rr, zc_ + hz_ * rnd.uniform(-0.25, 0.3))
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0,
                                       matrix=Matrix.Translation(c) @ Matrix.Diagonal((r_, r_, hz_ * rnd.uniform(0.55, 0.75), 1)))
        z_bot = zc_ - hz_
    cr = bm_to_obj(name + '_c', bm, ml, smooth=True)
    d = cr.modifiers.new('d', 'DISPLACE')
    tex = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tex.noise_scale = max(0.4, rw * 0.35)
    d.texture = tex; d.strength = rw * (0.1 if kind == 'stone_pine' else 0.16); d.mid_level = 0.5
    apply_modifiers(cr)
    bm2 = bmesh.new()
    rt = max(trunk_r * 1.2, 0.06 * 2 * rw)
    top_z = z_bot + (zc - z_bot) * 0.5 + 0.2
    if kind == 'stone_pine':
        rt = max(trunk_r * 1.2, 0.045 * 2 * rw)
        fork = z_bot - max(1.2, 0.3 * rw)
        _ptube(bm2, [(0, 0, -0.3), (0, 0, fork * 0.5), (0, 0, fork)], [rt * 1.15, rt, rt * 0.9], 6)
        nl = rnd.randint(3, 5); a0 = rnd.uniform(0, 2 * math.pi)
        for i in range(nl):
            a = a0 + 2 * math.pi * i / nl + rnd.uniform(-0.3, 0.3)
            rr = rw * rnd.uniform(0.3, 0.5)
            _ptube(bm2, [(0, 0, fork - 0.1), (math.cos(a) * rr * 0.45, math.sin(a) * rr * 0.45, fork + (z_bot - fork) * 0.55),
                         (math.cos(a) * rr, math.sin(a) * rr, z_bot + hz_ * 0.4)], [rt * 0.75, rt * 0.6, rt * 0.45], 5)
    else:
        _ptube(bm2, [(0, 0, -0.3), (0, 0, top_z * 0.5), (0, 0, top_z)], [rt * 1.15, rt, rt * 0.85], 6)
    tr = bm_to_obj(name + '_t', bm2, mt, smooth=True)
    ob = join([tr, cr], name)
    if ao:
        _set_ao(ob, (0, 0, zc), max(rw, hz), ao * 0.6, zfac=0.6, flat=hz / max(rw, 0.1))
    return ob


def make_tree(name, height=8.0, crown_r=3.5, kind='broadleaf', seed=0, mats=None, trunk_r=0.3,
              clumps=14, crown_flat=0.7, cards=None, card_density=1.0, leaf_size=None, ao=0.55,
              bloom=None, max_cards=None, disp=None, core_ao=None, tuft_scale=1.0, crown=None, lobes=None,
              leaf_shape=None, far_lod=False, lod_scale=1.3, core_scale=None):
    """Procedural tree template (base at origin). mats = (bark, leaf[, bloom]).

    kind:
      'broadleaf'    generic round crown (plane, oak, fig, willow)
      'olive'        gnarled twisted trunk, open crown, narrow silver-grey two-tone leaves
      'cypress'      tall narrow flame;  'poplar' columnar (Lombardy type: post-antique!)
      'acacia'       umbrella crown (Acacia nilotica)
      'pine'         Aleppo / brutia pine: leaning sinuous trunk, open irregular tiers of needle
                     tufts on visible branches, flattish top
      'stone_pine'   Pinus pinea: tall clear trunk, candelabra limbs, flat dense umbrella
      'tamarisk'     several slender leaning stems, feathery drooping sprays; bloom=True (or a
                     colour) adds pink plumes (spring)
      'multistem'    shrub / small tree with 3-6 stems from the ground: pomegranate, oleander,
                     maquis (kermes oak, lentisk); bloom='#D8432A' (pomegranate), '#E08AA8' (oleander)
      'sycomore_fig' Ficus sycomorus: short massive trunk, low thick limbs, dense smooth dome
      'white_poplar' Populus alba: broad irregular crown, silver-white leaf undersides
    cards: leaf cards on the crown (default True). They are part of the template, so scatter
      copies cost nothing extra; pass cards=False (or card_density<1) for far-only templates to
      save build time and memory. leaf_size overrides the card size (m).
    card_density: leaf-card density multiplier (default 1.0). Pass 2.5-3 for hero trees within ~15 m
      of a camera (with leaf_size ~0.16 for plane-size crowns); the default card budget grows with it.
    max_cards: card budget per template (default 8000 * max(1, card_density) [* tuft_scale]).
    ao: strength of the inner-crown darkening (0 disables); core_ao: extra constant darkening of
      the smooth crown core seen between the cards (default 1.25*ao; 0.8 for split cores, which
      makes the core ~0.45x the leaf colour). The leaf material is patched with leaf_ao() so the
      darkening shows.
    core_scale (pass 6): split the crown into a card shell and a separate, smaller dark core. The leaf
      cards are scattered on the full-size blob shell (which is then dropped), and the visible core is
      the same blob union shrunk to core_scale with a finer, stronger displacement that breaks its
      silhouette into a ragged mass, in a dark matte copy of the leaf material (_core_mat: 0.45x the
      leaf colour, no specular, fine-grain relief instead of the contour-ring bump). Default for the
      broadleaf kinds (SPLIT_CORE_KINDS: broadleaf, acacia, olive, sycomore_fig, white_poplar,
      multistem; solid and lobed crowns): 0.7 at card_density >= 1, easing to 0.86 (the old shell
      size) as card_density -> 0, so sparse far templates do not open up. 0 / False = the old single
      shell. Close up, the gaps between cards now show shadowed leaf mass deep inside the crown
      instead of a lit, contour-shaded 'mossy boulder' just under the cards.
    disp: crown displacement strength (default per kind).
    Crowns are smooth-shaded subdivision-3 cores; the old faceted low-poly crowns are gone.

    tuft_scale ('pine', 'stone_pine'): size of the needle tufts / umbrella pads relative to the
      default. r5 default pines already have overlapping 0.22-0.32 R tufts on short (<= 0.55 R)
      branches and stone pines a dense four-ring umbrella; tuft_scale now scales tufts by
      tuft_scale**0.25 (1.7 -> +14 %) and needle density by sqrt. The card budget grows with it
      (max_cards default 8000*tuft_scale).
    crown: None / 'solid' (default, unchanged) | 'lobed' -- natural crown for 'broadleaf', 'acacia',
      'olive', 'sycomore_fig', 'white_poplar' and 'multistem': `lobes` (default 9-14; r4 counts below
      9 are read as 1.5x) OVERLAPPING foliage lobes (radius 0.25-0.35 R, centres 0.35-0.8 R in a lower
      ring, an upper ring and 1-2 crown lobes, vertically overlapping), each with 2-4 sub-lobes and a
      flattening jittered 0.55-0.9, fed by secondary limbs off 3-6 primary scaffold limbs (multistem:
      3-5 stems from the ground); 25 % of the leaf cards scatter just outside the lobe skin, 10 %
      inside it; inner / underside darkening per lobe. Plane trees, pomegranates, sycomores, oaks and
      figs read as ragged merged masses with limbs visible beneath, not topiary balls on forks.
    leaf_shape: override the leaf-card shape ('leaf', 'leaf6', 'round', 'lobed', 'needle', 'spray',
      'blade'); e.g. leaf_shape='lobed' for plane / fig / vine leaves.
    far_lod: far-distance variant (see _far_tree): one solid, slightly irregular crown mass,
      lod_scale (1.3) times the near crown, no cards, a short bole no thinner than ~6 % of the
      crown width hidden mostly under the crown. Use it for hill / far scatters (>~400 m), where
      card trees and card-less skeleton crowns turn into bare poles and lollipops:
          far = [W.make_tree('OakFar%d' % i, 9, 4.5, 'broadleaf', seed=i, mats=(bark, leaf),
                             far_lod=True) for i in range(2)]
          W.scatter(far, 8000, hill_region, height_fn, mode='cluster', cluster_sigma=30)
      Leave the near / mid templates as they are and only swap the samples whose every instance is
      beyond ~400 m. For very far hills (crowns under ~3 px) raise lod_scale with
      lod_crown_scale(crown_r, distance, lens, res_x). Kinds 'cypress' / 'poplar' keep a flame /
      column (min 0.8 m radius), 'stone_pine' / 'acacia' an umbrella on a thickened bole."""
    if far_lod:
        return _far_tree(name, height, crown_r, kind, seed, mats, trunk_r, crown_flat, ao, lod_scale)
    lobed = crown == 'lobed'
    if crown not in (None, 'solid', 'lobed'):
        raise ValueError("make_tree: crown must be None, 'solid' or 'lobed', not %r" % (crown,))
    if lobed and kind not in LOBED_KINDS:
        raise ValueError("make_tree: crown='lobed' supports %s, not %r" % (', '.join(LOBED_KINDS), kind))
    rnd = random.Random(seed)
    mt, ml = mats[0], mats[1]
    bloom_m = mats[2] if len(mats) > 2 else None
    if cards is None:
        cards = True
    if ml is not None:
        leaf_ao(ml)
    H, R = float(height), float(crown_r)
    if max_cards is None:
        max_cards = int(8000 * max(1.0, tuft_scale) * max(1.0, card_density))
    if core_scale is None and cards and kind in SPLIT_CORE_KINDS:
        core_scale = TREE_CORE_SCALE if card_density >= 1.0 else TREE_CORE_SCALE + (0.86 - TREE_CORE_SCALE) * (
            1.0 - max(0.0, card_density))
        if kind == 'stone_pine':               # thin dome: keep the core close under the needle shell
            core_scale = max(core_scale, 0.8)
    split = bool(core_scale) and cards
    if core_ao is None:
        core_ao = TREE_CORE_AO if split else (0.0 if lobed else ao * 1.25)
    bm = bmesh.new()
    blobs = []
    extra = []            # extra objects to join (bloom, cones...)
    card = dict(shape='leaf', size=float(np.clip(0.085 * R, 0.15, 0.55)), elong=0.6, droop=0.35, spread=0.5,
                density=1.5)
    dsp = 0.45 if disp is None else disp
    noise = 0.6
    leaf_m = ml

    if kind in ('cypress', 'poplar'):
        th = H * 0.15
        _tube(bm, [(0, 0, 0), (0, 0, th)], [trunk_r, trunk_r * 0.8], 7)
        tr = bm_to_obj(name + '_t', bm, mt, smooth=True)
        bm2 = bmesh.new()
        bmesh.ops.create_icosphere(bm2, subdivisions=3, radius=1.0)
        rw = R if kind == 'poplar' else R * 0.6
        for v in bm2.verts:
            z = v.co.z
            taper = (1 - (z + 1) / 2 * 0.85) if kind == 'cypress' else (1 - abs(z) ** 3 * 0.6)
            v.co.x *= rw * taper; v.co.y *= rw * taper
            v.co.z = th + (z + 1) / 2 * (H - th)
        cr = bm_to_obj(name + '_c', bm2, ml, smooth=True)
        d = cr.modifiers.new('d', 'DISPLACE')
        tex = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tex.noise_scale = 0.35
        d.texture = tex; d.strength = 0.35 if disp is None else disp
        apply_modifiers(cr)
        _set_const_ao(cr, core_ao)
        if cards:
            sz = leaf_size or float(np.clip(0.03 * H, 0.1, 0.3))
            cr = leafify(cr, ml, None, sz, seed + 1, elong=0.7, shape='leaf', droop=0.1, density=card_density,
                         max_cards=max_cards, spread=0.3)
        ob = join([tr, cr], name)
        _set_ao(ob, (0, 0, th + (H - th) * 0.45), rw, ao, zfac=0.2, flat=(H - th) / 2 / max(rw, 0.1))
        return ob

    if kind in ('broadleaf', 'acacia'):
        # legacy layout (same trunk / limb / clump placement as before), new smooth crown
        tilt = rnd.uniform(-0.15, 0.15)
        base_h = H * (0.45 if kind != 'acacia' else 0.55)
        trunk_pts = [(0, 0, 0)]
        for i in range(1, 5):
            t = i / 4
            wob = 0.08
            trunk_pts.append((tilt * t * base_h + rnd.uniform(-wob, wob), rnd.uniform(-wob, wob), t * base_h))
        _tube(bm, trunk_pts, [trunk_r * (1.25 - 0.4 * i / 4) for i in range(5)], 8)
        top = Vector(trunk_pts[-1])
        for b in range(0 if lobed else 5):
            a = 2 * math.pi * b / 5 + rnd.uniform(-0.4, 0.4)
            spread = R * (0.75 if kind != 'acacia' else 1.0)
            rise = (H - base_h) * (0.55 if kind != 'acacia' else 0.25)
            end = top + Vector((math.cos(a) * spread * 0.7, math.sin(a) * spread * 0.7, rise))
            mid = top.lerp(end, 0.5) + Vector((0, 0, rise * 0.15))
            _ptube(bm, [top, mid, end], [trunk_r * 0.6, trunk_r * 0.4, trunk_r * 0.2], 6)
        for i in range(0 if lobed else clumps):
            a = rnd.uniform(0, 2 * math.pi); rr = R * math.sqrt(rnd.uniform(0.05, 1)) * 0.8
            zc = base_h + (H - base_h) * (0.55 + rnd.uniform(-0.25, 0.3)) * (0.75 if kind == 'acacia' else 1)
            c = Vector((math.cos(a) * rr + tilt * base_h, math.sin(a) * rr, zc))
            rad = R * rnd.uniform(0.35, 0.55)
            blobs.append((c, (rad, rad, rad * crown_flat * (0.55 if kind == 'acacia' else 1))))
        if kind == 'acacia':
            card.update(size=float(np.clip(0.05 * R, 0.12, 0.35)), elong=0.45, droop=0.15)
        dsp = 0.5 if disp is None else disp

    elif kind == 'olive':
        base_h = H * 0.32
        # gnarled trunk: 3 twisted strands around a wandering axis, flared base
        lean = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 0))
        ph = rnd.uniform(0, 2 * math.pi); twist = rnd.uniform(1.2, 2.2) * rnd.choice((-1, 1))
        for j in range(3):
            pts = []; rs = []
            for i in range(9):
                t = i / 8
                ax = lean * t * base_h * 0.6 + Vector((0.08 * math.sin(t * 5 + j), 0.08 * math.cos(t * 4 + j), t * base_h))
                a = ph + 2 * math.pi * j / 3 + twist * t
                off = trunk_r * (0.62 - 0.2 * t) * (1.25 if i == 0 else 1.0)
                pts.append(ax + Vector((math.cos(a) * off, math.sin(a) * off, 0)))
                rs.append(trunk_r * (0.6 - 0.15 * t) * (1.3 if i == 0 else 1.0) * rnd.uniform(0.9, 1.1))
            _ptube(bm, pts, rs, 7)
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0,
                                   matrix=Matrix.Diagonal((trunk_r * 1.5, trunk_r * 1.4, trunk_r * 0.5, 1)))
        top = Vector((lean.x * base_h * 0.6, lean.y * base_h * 0.6, base_h))
        tips = []
        nl = 0 if lobed else rnd.randint(3, 4)
        for b in range(nl):
            a = 2 * math.pi * b / nl + rnd.uniform(-0.5, 0.5)
            d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.7, 1.4)))
            _grow(bm, top, d, (H - base_h) * 0.42, trunk_r * 0.5, 2, rnd, tips, kids=(2, 2), spread=0.55,
                  decay=0.72, wob=0.35, rise=0.05, segs=6)
        for (p, dd, r) in tips:
            rad = R * rnd.uniform(0.26, 0.4)
            blobs.append((p + Vector((0, 0, rad * 0.25)), (rad, rad * rnd.uniform(0.8, 1.1), rad * crown_flat * 0.75)))
            # r5: a second, lower mass back along the twig toward its fork, so neighbouring pads merge into
            # a ragged crown instead of separate cushions on bare twigs
            hd = Vector((dd.x, dd.y, 0))
            hd = hd.normalized() if hd.length > 1e-4 else Vector((1, 0, 0))
            r2 = rad * rnd.uniform(0.7, 0.85)
            blobs.append((p - hd * rad * rnd.uniform(0.6, 0.85) + Vector((0, 0, -rad * 0.1)),
                          (r2, r2 * rnd.uniform(0.85, 1.1), r2 * crown_flat * rnd.uniform(0.75, 1.0))))
        card.update(size=float(np.clip(0.05 * R, 0.1, 0.28)), elong=0.24, droop=0.2, outer=0.22, inner=0.08,
                    outer_dist=0.08 * R, inner_dist=0.08 * R)
        leaf_m = leaf_two_tone(ml, '#A9AF9A', 0.3) if ml is not None else ml
        dsp = 0.35 if disp is None else disp

    elif kind == 'pine':
        # Aleppo / brutia pine
        lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * rnd.uniform(0.04, 0.14)
        tpts = []; trs = []
        nt_ = 8
        for i in range(nt_ + 1):
            t = i / nt_
            tpts.append(Vector((lean.x * t * H + 0.15 * math.sin(t * 6 + seed), lean.y * t * H + 0.15 * math.cos(t * 5 + seed),
                                t * H * 0.78)))
            trs.append(trunk_r * (1.15 - 0.85 * t))
        _ptube(bm, tpts, trs, 8)
        tips = []; nodes = []
        nb = rnd.randint(8, 11)
        ga = rnd.uniform(0, 6.28)
        for b in range(nb):
            hf = 0.4 + 0.52 * (b + rnd.uniform(-0.3, 0.3)) / nb
            p0 = tpts[min(nt_, max(1, int(hf / 0.78 * nt_)))]
            a = ga + b * 2.4 + rnd.uniform(-0.3, 0.3)
            elev = rnd.uniform(0.3, 0.8)
            d = Vector((math.cos(a), math.sin(a), elev))
            # short branches (<= 0.55 R overall): the tufts, not bare twigs, make the silhouette
            L = R * rnd.uniform(0.34, 0.44) * (1.1 - 0.4 * (hf - 0.4))
            _grow(bm, p0, d, L, trunk_r * (0.42 - 0.2 * hf), 1, rnd, tips, kids=(2, 3), spread=0.55, decay=0.55,
                  wob=0.22, rise=0.03, segs=5, nodes=nodes)
        # leader fork at the top
        for k in range(2):
            a = rnd.uniform(0, 6.28)
            _grow(bm, tpts[-1], Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, 1.0)), H * 0.1, trunk_r * 0.3, 1, rnd,
                  tips, kids=(1, 2), spread=0.5, decay=0.6, wob=0.2, segs=5, nodes=nodes)
        # needle tufts (0.22-0.32 R): one on each twig tip with 1-2 overlapping side tufts, so each
        # branch ends in a merged ragged pad rather than a ball on a stick
        ts_ = tuft_scale ** 0.25
        for (p, dd, _) in tips:
            rad = R * rnd.uniform(0.22, 0.32) * ts_
            hd = Vector((dd.x, dd.y, 0))
            hd = hd.normalized() if hd.length > 1e-4 else Vector((1, 0, 0))
            c0 = Vector((p.x, p.y, p.z + rad * 0.15)) + hd * rad * 0.2
            fz = 0.5 * crown_flat / 0.7
            blobs.append((c0, (rad, rad * rnd.uniform(0.8, 1.1), rad * fz * rnd.uniform(0.85, 1.15))))
            for k in range(rnd.randint(1, 2)):
                side = Vector((-hd.y, hd.x, 0)) * rnd.choice((-1, 1))
                o = (side * rnd.uniform(0.35, 0.6) - hd * rnd.uniform(0.2, 0.5)) * rad
                o.z = rnd.uniform(-0.25, 0.1) * rad
                r2 = rad * rnd.uniform(0.6, 0.8)
                blobs.append((c0 + o, (r2, r2 * rnd.uniform(0.8, 1.1), r2 * fz * rnd.uniform(0.85, 1.2))))
        card.update(shape='needle', size=float(np.clip(0.12 * R, 0.28, 0.65)) * tuft_scale ** 0.5, elong=0.09,
                    droop=0.05, spread=1.0, density=4.5 * tuft_scale ** 0.5, outer=0.2, inner=0.08,
                    outer_dist=0.09 * R, inner_dist=0.08 * R)
        dsp = max(0.25, 0.07 * R) if disp is None else disp
        noise = max(0.4, 0.1 * R)

    elif kind == 'stone_pine':
        # pass 7: ONE merged umbrella dome (STONE_PINE_PADS 6-9 pads of ~0.35 R overlapping ~40 % round a
        # 0.42 R crown pad, plus 3-4 low top bumps; total thickness ~0.3 R) over a split dark core, with
        # outlier needle cards; the candelabra limbs fork below the dome and end just inside its underside
        # (no flat pads on a bare pole).
        lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * rnd.uniform(0.03, 0.12)
        rz = STONE_PINE_THICK * R * 0.5 * crown_flat / 0.7          # vertical semi-axis of a pad
        zc = H - rz * 1.05                                           # crown-pad centre (its top at H)
        under = zc - rz * 1.3                                        # dome underside at the rim
        cb = max(H * 0.45, under - max(1.6, 0.45 * R))               # top of the clear bole: limbs fork here
        tpts = [Vector((lean.x * (i / 6) ** 1.5 * H, lean.y * (i / 6) ** 1.5 * H, cb * i / 6)) for i in range(7)]
        _ptube(bm, tpts, [trunk_r * (1.2 - 0.45 * i / 6) for i in range(7)], 8)
        top = tpts[-1]
        tips = []
        nl = rnd.randint(4, 6)
        span = under - top.z
        for b in range(nl):
            a = 2 * math.pi * b / nl + rnd.uniform(-0.3, 0.3)
            d = Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, 1.0))
            _grow(bm, top, d, span * 0.62, trunk_r * 0.5, 1, rnd, tips, kids=(2, 3), spread=0.5,
                  decay=0.75, wob=0.1, rise=0.02, segs=5)
        cx, cy = top.x, top.y
        tsf = 1.0 + 0.25 * (tuft_scale - 1.0)
        npad = rnd.randint(*STONE_PINE_PADS)
        a0r = rnd.uniform(0, 2 * math.pi)
        blobs.append((Vector((cx, cy, zc - rz * 0.35)), (0.5 * R * tsf, 0.5 * R * tsf, rz * 1.4)))
        for k in range(npad):
            a = a0r + 2 * math.pi * k / npad + rnd.uniform(-0.18, 0.18) * 2 * math.pi / npad
            # ring radius rr and pad radius rad: outer edge at ~R, neighbours overlap ~40 % of a diameter
            rr0 = R / (1.0 + math.pi / (0.6 * npad))
            rr = rr0 * rnd.uniform(0.94, 1.04)
            rad = math.pi * rr0 / (0.6 * npad) * rnd.uniform(0.92, 1.08) * tsf
            z = zc - rz * (0.5 + 0.45 * (rr / R) ** 2) + rnd.uniform(-0.12, 0.08) * rz
            blobs.append((Vector((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z)),
                          (rad, rad * rnd.uniform(0.88, 1.08), rz * rnd.uniform(0.8, 0.95))))
        for k in range(rnd.randint(3, 4)):
            a = rnd.uniform(0, 2 * math.pi); rr = R * rnd.uniform(0.2, 0.4)
            rad = R * rnd.uniform(0.22, 0.3)
            blobs.append((Vector((cx + math.cos(a) * rr, cy + math.sin(a) * rr, zc + rz * rnd.uniform(0.15, 0.35))),
                          (rad, rad, rz * 0.6)))
        card.update(shape='needle', size=float(np.clip(0.08 * R, 0.25, 0.55)) * tuft_scale ** 0.25, elong=0.08,
                    droop=0.0, spread=0.9, density=5.0 * tuft_scale ** 0.5, outer=0.25, inner=0.1,
                    outer_dist=0.06 * R, inner_dist=0.06 * R)
        dsp = max(0.25, 0.06 * R) if disp is None else disp
        noise = max(0.5, 0.15 * R)

    elif kind == 'tamarisk':
        sr = min(trunk_r, 0.03 * H + 0.03)
        tips = []
        ns = rnd.randint(2, 4)
        for s in range(ns):
            a = 2 * math.pi * s / ns + rnd.uniform(-0.5, 0.5)
            d = Vector((math.cos(a) * rnd.uniform(0.25, 0.55), math.sin(a) * rnd.uniform(0.25, 0.55), 1.0))
            base = Vector((math.cos(a) * sr, math.sin(a) * sr, 0))
            _grow(bm, base, d, H * 0.38, sr, 2, rnd, tips, kids=(2, 3), spread=0.5, decay=0.72, wob=0.25,
                  rise=0.0, gravity=0.03, segs=6)
        for (p, dd, r) in tips:
            rad = R * rnd.uniform(0.26, 0.4)
            blobs.append((p + Vector((dd.x, dd.y, 0)) * rad * 0.3 + Vector((0, 0, -rad * 0.1)),
                          (rad, rad, rad * crown_flat * 1.05)))
        card.update(shape='spray', size=float(np.clip(0.13 * R, 0.25, 0.7)), elong=0.06, droop=0.9, spread=0.2,
                    density=1.5)
        dsp = 0.3 if disp is None else disp
        if bloom:
            bloom_m = bloom_m or _tk_leaf('tk_TamariskBloom_' + (bloom if isinstance(bloom, str) else 'D9A2B5'),
                                          bloom if isinstance(bloom, str) else '#D9A2B5', 0.3, 0.7,
                                          var_color='#C7849C')

    elif kind == 'multistem':
        sr = min(trunk_r, 0.025 * H + 0.02)
        tips = []; nodes = []
        ns = 0 if lobed else rnd.randint(3, 6)
        for s in range(ns):
            a = 2 * math.pi * s / ns + rnd.uniform(-0.4, 0.4)
            tilt = rnd.uniform(0.2, 0.55)
            d = Vector((math.cos(a) * tilt, math.sin(a) * tilt, 1.0))
            base = Vector((math.cos(a) * sr * 1.5, math.sin(a) * sr * 1.5, 0))
            _grow(bm, base, d, H * rnd.uniform(0.45, 0.6), sr, 1, rnd, tips, kids=(2, 3), spread=0.45, decay=0.6,
                  wob=0.18, segs=5, nodes=nodes)
        pts = [p for p, _, _ in tips] + [p for p, _, dep in nodes if p.z > H * 0.18 and rnd.random() < 0.6]
        for p in pts:
            rad = R * rnd.uniform(0.24, 0.36)
            blobs.append((p + Vector((0, 0, rad * 0.15)), (rad, rad, rad * crown_flat * 1.1)))
        card.update(size=float(np.clip(0.06 * R, 0.08, 0.2)), elong=0.38, droop=0.25, density=2.0)
        dsp = 0.25 if disp is None else disp
        noise = 0.35
        if bloom:
            bc = bloom if isinstance(bloom, str) else '#E08AA8'
            bloom_m = bloom_m or _tk_leaf('tk_Bloom_' + bc.lstrip('#'), bc, 0.25, 0.6)

    elif kind == 'sycomore_fig':
        tr_ = max(trunk_r, 0.055 * H)
        base_h = H * 0.3
        tpts = [Vector((0, 0, base_h * t / 5)) for t in range(6)]
        _ptube(bm, tpts, [tr_ * f for f in (1.7, 1.15, 1.0, 0.95, 0.92, 0.85)], 10)
        # buttress roots
        for k in range(5):
            a = 2 * math.pi * k / 5 + rnd.uniform(-0.3, 0.3)
            _ptube(bm, [Vector((0, 0, base_h * 0.35)), Vector((math.cos(a) * tr_ * 1.3, math.sin(a) * tr_ * 1.3, 0.15)),
                        Vector((math.cos(a) * tr_ * 2.2, math.sin(a) * tr_ * 2.2, -0.1))], [tr_ * 0.45, tr_ * 0.35, tr_ * 0.15], 6)
        top = tpts[-1]
        tips = []
        nl = 0 if lobed else rnd.randint(5, 7)
        for b in range(nl):
            a = 2 * math.pi * b / nl + rnd.uniform(-0.3, 0.3)
            elev = rnd.uniform(0.3, 0.75)
            d = Vector((math.cos(a), math.sin(a), elev))
            _grow(bm, top - Vector((0, 0, rnd.uniform(0, base_h * 0.25))), d, R * 0.42, tr_ * 0.5, 2, rnd, tips,
                  kids=(2, 2), spread=0.45, decay=0.62, wob=0.12, rise=0.04, segs=7)
        for (p, dd, r) in tips:
            rad = R * rnd.uniform(0.3, 0.4)
            blobs.append((p + Vector((0, 0, rad * 0.35)), (rad, rad, rad * crown_flat * 0.8)))
        tz = max(p.z for p, _, _ in tips) if tips else top.z
        nc = 0 if lobed else max(clumps, 10)
        for i in range(nc):
            a = rnd.uniform(0, 2 * math.pi); rf = math.sqrt(rnd.uniform(0.0, 1.0))
            rr = rf * R * 0.6
            z = tz + (H - tz) * 0.25 * math.sqrt(max(0.0, 1 - rf * rf)) + rnd.uniform(-0.2, 0.2)
            rad = R * rnd.uniform(0.34, 0.46)
            blobs.append((Vector((math.cos(a) * rr, math.sin(a) * rr, z)), (rad, rad, rad * crown_flat * 0.8)))
        card.update(size=float(np.clip(0.06 * R, 0.14, 0.4)), elong=0.75, droop=0.25, shape='round', density=1.1)
        dsp = 0.3 if disp is None else disp
        noise = 0.9

    elif kind == 'white_poplar':
        base_h = H * 0.3
        lean = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 0))
        tpts = [Vector((lean.x * base_h * i / 5, lean.y * base_h * i / 5, base_h * i / 5)) for i in range(6)]
        _ptube(bm, tpts, [trunk_r * (1.25 - 0.3 * i / 5) for i in range(6)], 8)
        top = tpts[-1]
        tips = []; nodes = []
        nl = 0 if lobed else rnd.randint(3, 4)
        for b in range(nl):
            a = 2 * math.pi * b / nl + rnd.uniform(-0.6, 0.6)
            d = Vector((math.cos(a) * rnd.uniform(0.7, 1.1), math.sin(a) * rnd.uniform(0.7, 1.1), 1.0))
            _grow(bm, top, d, (H - base_h) * rnd.uniform(0.3, 0.42), trunk_r * 0.55, 2, rnd, tips, kids=(2, 3),
                  spread=0.55, decay=0.7, wob=0.22, rise=0.0, segs=6, nodes=nodes)
        for (p, dd, r) in tips:
            rad = R * rnd.uniform(0.3, 0.46)
            blobs.append((p + Vector((0, 0, rad * 0.1)), (rad, rad * rnd.uniform(0.8, 1.15), rad * crown_flat * 1.1)))
        for (p, dd, dep) in nodes:
            if (dep == 1 and rnd.random() < 0.8) or (dep == 2 and p.z > base_h + 1.0 and rnd.random() < 0.6):
                rad = R * rnd.uniform(0.3, 0.42)
                blobs.append((p + Vector((dd.x, dd.y, 0)) * rad * 0.6, (rad, rad, rad * crown_flat * 1.05)))
        card.update(shape='lobed', size=float(np.clip(0.075 * R, 0.15, 0.42)), elong=0.85, droop=0.3, density=1.7)
        leaf_m = leaf_two_tone(ml, '#DDE2D8', 0.9) if ml is not None else ml
        dsp = 0.4 if disp is None else disp
        noise = 0.8

    else:
        raise ValueError('make_tree: unknown kind %r (choose from %s)' % (kind, ', '.join(TREE_KINDS)))

    lobes_info = None
    if lobed:
        blobs, lobes_info = _lobed_scaffold(bm, rnd, kind, top if kind != 'multistem' else None, H, R,
                                            base_h if kind != 'multistem' else 0.0, trunk_r, crown_flat, lobes)
        lr_m = float(np.mean([l[1] for l in lobes_info])) / 1.2
        dsp = min(dsp, 0.22 * lr_m) if disp is None else disp
        noise = 0.45 * lr_m
        card['density'] *= 1.6             # same leaf budget on the culled (union) crown surface
    tr = bm_to_obj(name + '_t', bm, mt, smooth=True)
    shrink = ({'multistem': 0.8, 'olive': 0.8, 'tamarisk': 0.8, 'pine': 0.55,
               'stone_pine': 0.78}.get(kind, 0.88)) if cards else 1.0
    if cards and lobed:
        shrink = 0.86
    if cards and kind == 'pine' and tuft_scale > 1.0:
        shrink = 0.55 + 0.1 * min(1.0, (tuft_scale - 1.0) / 0.7)       # fuller tuft cores, kept under the needles
    if leaf_shape:
        card['shape'] = leaf_shape
    cull = lobed or kind in ('pine', 'stone_pine', 'olive')
    cr = _crown(name, [(c, (r[0] * shrink, r[1] * shrink, r[2] * shrink)) for c, r in blobs], leaf_m, dsp * shrink,
                noise, cull=cull)
    core = None
    if split:
        # pass 6: the visible core is a smaller, darker, ragged copy of the blob union; the full-size shell
        # above only carries the card scatter and is dropped by leafify(only=True) below
        if lobed:
            lr_c = float(np.mean([l[1] for l in lobes_info])) / 1.2
        else:
            lr_c = float(np.mean([max(r[0], r[1]) for _, r in blobs])) if blobs else R * 0.3
        cs = float(core_scale)
        # the core is an aggregate of leaf clumps, not one smooth shell: per blob a central mass (0.55 x)
        # and 4-7 clumps (0.28-0.42 x the blob radius) toward its surface, all within core_scale of it
        crn = random.Random(seed * 7 + 3)
        cb = []
        for c, r in blobs:
            rm = (r[0] + r[1] + r[2]) / 3.0
            cb.append((c, (r[0] * cs * 0.55, r[1] * cs * 0.55, r[2] * cs * 0.55)))
            for k in range(crn.randint(4, 7)):
                d = Vector((crn.gauss(0, 1), crn.gauss(0, 1), crn.gauss(0, 1)))
                d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
                rad = rm * cs * crn.uniform(0.28, 0.42)
                f = cs * crn.uniform(0.45, 0.85) - rad / max(rm, 1e-6) * 0.5
                p = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * max(0.1, f)
                cb.append((p, (rad, rad * crn.uniform(0.85, 1.15), rad * crn.uniform(0.7, 0.95))))
        core = _crown(name + '_core', cb, _core_mat(leaf_m), max(0.5 * dsp * cs, 0.12 * lr_c * cs),
                      max(0.1, 0.15 * lr_c), sub=TREE_CORE_SUB + (1 if kind == 'stone_pine' else 0), cull=True)
        _set_const_ao(core, core_ao)
    _set_const_ao(cr, core_ao)
    if cards:
        sz = leaf_size or card['size']
        scat = {}
        if lobed:
            lr_m = float(np.mean([l[1] for l in lobes_info])) / 1.2
            scat = dict(outer=LOBE_OUTER, outer_dist=0.3 * lr_m + (1 - shrink) * lr_m, inner=LOBE_INNER,
                        inner_dist=0.45 * lr_m)
        elif 'outer' in card:
            scat = dict(outer=card['outer'], outer_dist=card['outer_dist'], inner=card.get('inner', 0.0),
                        inner_dist=card.get('inner_dist'))
        cr = leafify(cr, leaf_m, None, sz, seed + 1, elong=card['elong'], shape=card['shape'], droop=card['droop'],
                     density=card_density * card['density'], max_cards=max_cards, spread=card['spread'],
                     only=split, **scat)
        if split:
            cr = join([core, cr], name + '_cr')
        if bloom_m is not None and bloom:
            if kind == 'tamarisk':
                cr = leafify(cr, leaf_m, int(max_cards * 0.22 * card_density), sz * 0.8, seed + 2, elong=0.12,
                             shape='spray', droop=-0.3, card_mat=bloom_m, spread=0.1)
            else:
                cr = leafify(cr, leaf_m, int(max_cards * 0.08 * card_density), sz * 0.7, seed + 2, elong=0.9,
                             shape='round', droop=0.0, card_mat=bloom_m, spread=0.8)
    ob = join([tr, cr], name)
    if lobes_info is not None:
        if ao:
            _set_lobe_ao(ob, lobes_info, ao, R)
    elif ao and blobs:
        c, rad, flat = _blob_bounds(blobs)
        _set_ao(ob, c, rad * 1.05, ao, flat=flat)
    return ob


# --- palms ----------------------------------------------------------------------

def _frond(bm, base, direction, length, width, droop, leaflets=18, lean_side=0.0, base_w=0.06, vfold=0.0):
    """Palm frond: a drooping rachis with paired narrow leaflets (as quads). base_w: leaflet width along
    the rachis (x length; small values give narrow strap leaflets); vfold: leaflets rise by vfold x their
    length (V-shaped frond section instead of a flat card)."""
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    pts = []
    for i in range(leaflets + 1):
        t = i / leaflets
        pts.append(Vector(base) + d * length * t + Vector((0, 0, -droop * t * t * length)))
    for i in range(1, leaflets + 1):
        t = i / leaflets
        p_ = pts[i]
        tang = (pts[i] - pts[i - 1]).normalized()
        w = width * math.sin(math.pi * min(1, t * 1.1)) * (1.0 - 0.4 * t)
        for s in (-1, 1):
            tip = p_ + side * s * w + tang * w * 0.6 + Vector((0, 0, -w * 0.5 + vfold * w))
            v1 = bm.verts.new(p_); v2 = bm.verts.new(p_ + tang * base_w * length)
            v3 = bm.verts.new(tip + tang * base_w / 3 * length); v4 = bm.verts.new(tip)
            bm.faces.new((v1, v2, v3, v4))


def _palm_trunk(bm, p0, lean_xy, h, r0, r1, rnd, boots=True, course=0.24, segs=14):
    """Palm trunk. boots=True: spiral lattice of leaf-base stubs (diamond pattern) by alternating
    inner/outer rings, each outer ring rotated half a segment; ragged boots near the crown."""
    p0 = Vector(p0)
    def centre(t):
        return p0 + Vector((lean_xy[0] * t * t * h, lean_xy[1] * t * t * h, t * h))
    specs = []
    if not boots:
        for i in range(11):
            t = i / 10
            specs.append((centre(t), r0 + (r1 - r0) * t + 0.03 * math.sin(i * 2.7), 0.0))
    else:
        n = max(6, int(h / course))
        for i in range(n + 1):
            t = i / n
            r = r0 + (r1 - r0) * t
            ragged = 1.0 + 0.12 * max(0.0, (t - 0.8) / 0.2)
            specs.append((centre(t), r * (0.95 + 0.03 * math.sin(i * 2.7)), 0.0 if i % 2 == 0 else 0.5))
            if i < n:
                t2 = (i + 0.62) / n
                specs.append((centre(t2), r * 1.16 * ragged, 0.5 if i % 2 == 0 else 0.0))
    lay = bm.verts.layers.float.get(LEAF_AO_ATTR) or bm.verts.layers.float.new(LEAF_AO_ATTR)
    rings = []
    for j, (c, r, off) in enumerate(specs):
        outer = boots and j % 2 == 1
        ring = []
        for k in range(segs):
            # outer rings: alternate stub tips (pushed out, lit) and gaps -> diamond lattice of leaf bases
            tipv = outer and (k + j // 2) % 2 == 0
            rr = r * (1.07 if tipv else 0.97) if outer else r
            v = bm.verts.new(c + Vector((math.cos(2 * math.pi * (k + off) / segs) * rr,
                                         math.sin(2 * math.pi * (k + off) / segs) * rr, 0)))
            if boots:
                v[lay] = 0.0 if tipv else (0.35 if outer else 0.7)
            ring.append(v)
        rings.append(ring)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    return specs[-1][0]


def _fan_leaf(mb, base, d, petiole, R, rnd, mi=0, spread=3.3, droop=0.25, segs=14):
    """Costapalmate fan leaf (doum): thin petiole + pleated blade with split segment tips."""
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    nrm = side.cross(d).normalized()
    sag = Vector((0, 0, -0.08 * petiole))
    pe = Vector(base) + d * petiole + sag
    w = 0.025
    mb.poly([Vector(base) - side * w, Vector(base) + side * w, pe + side * w * 0.6, pe - side * w * 0.6], mi)
    mb.poly([Vector(base) - nrm * w, Vector(base) + nrm * w, pe + nrm * w * 0.6, pe - nrm * w * 0.6], mi)
    rays = []
    for s in range(segs + 1):
        ang = -spread / 2 + spread * s / segs
        rd = (d * math.cos(ang) + side * math.sin(ang)).normalized()
        rays.append(rd)
    for s in range(segs):
        r1, r2 = rays[s], rays[s + 1]
        fold = 0.05 * R * (1 if s % 2 == 0 else -1)
        L1 = R * rnd.uniform(0.85, 1.05)
        mid1 = pe + r1 * R * 0.55 + nrm * fold * 0.55 + Vector((0, 0, -droop * R * 0.3))
        mid2 = pe + r2 * R * 0.55 - nrm * fold * 0.55 + Vector((0, 0, -droop * R * 0.3))
        mb.poly([pe, mid1, mid2], mi)
        rc = (r1 + r2).normalized()
        tip = pe + rc * L1 + Vector((0, 0, -droop * L1)) + nrm * fold * 0.3
        mb.poly([mid1, mid1.lerp(tip, 0.6) + (r1 - rc) * R * 0.05, tip, mid2.lerp(tip, 0.6) + (r2 - rc) * R * 0.05, mid2], mi)


def _far_palm(name, height, kind, lean, seed, mt, ml, forked, lod_scale):
    rnd = random.Random(seed)
    bm_t = bmesh.new(); bm_l = bmesh.new()
    ang = rnd.uniform(0, 2 * math.pi)
    lv = Vector((math.cos(ang) * lean, math.sin(ang) * lean, 0))
    heads = []
    if kind == 'dom' or forked:
        f = Vector((0, 0, height * 0.45)) + lv * height * 0.45
        _ptube(bm_t, [Vector((0, 0, 0)), f], [0.3, 0.24], 6)
        a = rnd.uniform(0, math.pi)
        for sg in (-1, 1):
            e = f + Vector((sg * math.cos(a) * height * 0.18, sg * math.sin(a) * height * 0.18, height * 0.38))
            _ptube(bm_t, [f, e], [0.22, 0.18], 6)
            heads.append(e)
    else:
        pts = [Vector((0, 0, 0)) + lv * height * (t / 4) ** 1.5 + Vector((0, 0, height * t / 4)) for t in range(5)]
        _ptube(bm_t, pts, [0.32, 0.29, 0.26, 0.24, 0.22], 6)
        heads.append(pts[-1])
    fan = kind == 'dom'
    for c in heads:
        nf = rnd.randint(12, 14) if not fan else rnd.randint(10, 12)
        for i in range(nf):
            a = 2 * math.pi * i / nf + rnd.uniform(-0.2, 0.2)
            up = rnd.uniform(-0.3, 0.7)
            L = rnd.uniform(3.2, 4.2) * (0.42 if fan else 1.0)
            w = (0.45 if not fan else 0.9) * lod_scale
            d = Vector((math.cos(a), math.sin(a), up)).normalized()
            sd = Vector((-math.sin(a), math.cos(a), 0))
            pts = [c + d * L * t / 3 + Vector((0, 0, -(0.35 + 0.25 * (0.7 - up)) * L * (t / 3) ** 2)) for t in range(4)]
            ww = [w * 0.15, w * 0.5, w * 0.45, 0.02]
            vs = []
            for p, x in zip(pts, ww):
                vs.append((bm_l.verts.new(p + sd * x), bm_l.verts.new(p - sd * x)))
            for (a0, b0), (a1, b1) in zip(vs, vs[1:]):
                bm_l.faces.new((a0, a1, b1, b0))
    tr = bm_to_obj(name + '_trunk', bm_t, mt, smooth=True)
    lf = bm_to_obj(name + '_leaves', bm_l, ml)
    return join([tr, lf], name)


def make_palm(name, height=12.0, kind='date', lean=0.08, fronds=22, seed=0, mats=None, forked=False,
              boots=True, skirt=False, offshoots=0, season=None, fork_depth=None, fans=None, dead_fans=None,
              far_lod=False, lod_scale=1.3):
    """Date palm (single trunk, feather crown) or doum palm (dichotomously forking trunk, fan leaves).

    mats = (trunk, leaf[, dead_leaf[, fruit_or_spathe]]); missing extras are created.
    Date palm options:
      boots      leaf-base (boot) diamond pattern on the trunk (default True)
      skirt      True: hanging skirt of dead brown fronds below the crown
      offshoots  number of basal offshoots (suckers) around the foot
      season     None | 'flower' (cream spathes among the frond bases: spring, e.g. April films)
                 | 'fruit' (hanging orange/red date bunches: late summer/autumn, e.g. October)
    Doum palm (kind='dom'):
      fork_depth recursive dichotomous forking depth (default random 2-3; forked date palms: 1)
      fans       fan leaves per head (default 18-25), on ~0.9 m petioles at pitch -0.3..1.0
      dead_fans  dead hanging fans per head (default 4-6)
    far_lod (pass 6): a cheap far variant for scatters beyond ~400 m: a 6-sided tapering trunk and a
      star crown of 12-14 solid drooping frond blades (no leaflets; width x lod_scale so they stay
      >= 2-3 px; ~150 vertices). Doum palms get 2 such heads on a fork."""
    rnd = random.Random(seed)
    mt, ml = mats[0], mats[1]
    if far_lod:
        return _far_palm(name, height, kind, lean, seed, mt, ml, forked, lod_scale)
    dead = mats[2] if len(mats) > 2 else _tk_leaf('tk_DeadFrond', '#7D6846', 0.15, 0.85, var_color='#5C4A33')
    bm_t = bmesh.new(); bm_l = bmesh.new(); bm_d = bmesh.new()
    extra = []
    ang = rnd.uniform(0, 2 * math.pi)
    lean_v = (math.cos(ang) * lean, math.sin(ang) * lean)
    if kind == 'dom' or forked:
        depth = fork_depth if fork_depth is not None else (rnd.choice((2, 3)) if kind == 'dom' else 1)
        heads = []
        def seg(p0, d, L, r0, r1):
            pts = []; rs = []
            for i in range(7):
                t = i / 6
                pts.append(Vector(p0) + d * L * t + Vector((0, 0, -0.04 * L * math.sin(math.pi * t))))
                rs.append(r0 + (r1 - r0) * t + 0.015 * math.sin(i * 2.1))
            _ptube(bm_t, pts, rs, 9)
            return pts[-1]
        def fork(p0, d, L, r, lvl, plane):
            end = seg(p0, d, L, r, r * 0.9)
            if lvl <= 0:
                heads.append(end); return
            axis = Matrix.Rotation(plane, 3, d) @ d.orthogonal().normalized()
            for s in (-1, 1):
                cd = Matrix.Rotation(s * rnd.uniform(0.3, 0.55), 3, axis) @ d
                cd.z = max(cd.z, 0.55); cd.normalize()
                sub = lvl - 1 if rnd.random() > 0.18 else max(0, lvl - 2)
                fork(end, cd, L * rnd.uniform(0.85, 1.05), r * 0.82, sub, plane + math.pi / 2 + rnd.uniform(-0.3, 0.3))
        d0 = Vector((lean_v[0], lean_v[1], 1.0)).normalized()
        base_L = height * (0.38 if depth > 1 else 0.45)
        segL = (height * 0.86 - base_L) / max(1, depth) / 0.9
        end0 = seg(Vector((0, 0, 0)), d0, base_L, 0.3, 0.24)
        if depth <= 0:
            heads.append(end0)
        else:
            plane = rnd.uniform(0, math.pi)
            axis = Matrix.Rotation(plane, 3, d0) @ d0.orthogonal().normalized()
            for s in (-1, 1):
                cd = Matrix.Rotation(s * rnd.uniform(0.3, 0.55), 3, axis) @ d0
                cd.z = max(cd.z, 0.55); cd.normalize()
                fork(end0, cd, segL * rnd.uniform(0.9, 1.1), 0.2, depth - 1, plane + math.pi / 2)
    else:
        top = _palm_trunk(bm_t, (0, 0, 0), lean_v, height, 0.32, 0.22, rnd, boots=boots)
        heads = [top]
        if boots and mt is not None:
            leaf_ao(mt)          # trunk crevices darken via the same attribute
    if kind == 'dom':
        mb = _MB()
        for c in heads:
            bmesh.ops.create_icosphere(bm_t, subdivisions=2, radius=0.24, matrix=Matrix.Translation(c))
            nf = fans if fans is not None else rnd.randint(18, 25)
            for i in range(nf):
                a = 2 * math.pi * i / nf + rnd.uniform(-0.2, 0.2)
                up = rnd.uniform(-0.3, 1.0)
                d = Vector((math.cos(a), math.sin(a), up))
                _fan_leaf(mb, c + Vector((0, 0, 0.05)), d, rnd.uniform(0.8, 1.0), rnd.uniform(0.9, 1.3), rnd, 0,
                          spread=rnd.uniform(2.8, 3.5), droop=0.12 + 0.1 * (1 - up))
            nd = dead_fans if dead_fans is not None else rnd.randint(4, 6)
            for i in range(nd):
                a = rnd.uniform(0, 2 * math.pi)
                d = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, -1.0))
                _fan_leaf(mb, c + Vector((0, 0, -0.15)), d, rnd.uniform(0.7, 0.9), rnd.uniform(0.8, 1.1), rnd, 1,
                          spread=rnd.uniform(1.2, 1.8), droop=0.0, segs=9)
        tr = bm_to_obj(name + '_trunk', bm_t, mt, smooth=True)
        bm_l.free(); bm_d.free()
        lf = mb.obj(name + '_leaves', [ml, dead])
        return join([tr, lf], name)
    # feather fronds (date palm, or forked date palm)
    for c in heads:
        for i in range(fronds):
            a = 2 * math.pi * i / fronds + rnd.uniform(-0.15, 0.15)
            up = rnd.uniform(-0.25, 0.75)
            d = Vector((math.cos(a), math.sin(a), up))
            _frond(bm_l, c, d, rnd.uniform(3.2, 4.4), rnd.uniform(0.45, 0.6), droop=0.35 + 0.25 * (0.75 - up),
                   leaflets=16)
        if boots:
            # cut frond bases (stubs) just below the living crown
            for i in range(10):
                a = rnd.uniform(0, 2 * math.pi)
                p = c - Vector((0, 0, rnd.uniform(0.1, 0.6)))
                d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.3, 1.0))).normalized()
                _ptube(bm_t, [p, p + d * rnd.uniform(0.25, 0.45)], [0.06, 0.035], 4)
        if skirt:
            nd = max(8, int(fronds * 0.6))
            for i in range(nd):
                a = 2 * math.pi * i / nd + rnd.uniform(-0.2, 0.2)
                p = c - Vector((0, 0, rnd.uniform(0.2, 0.9)))
                d = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, -1.0))
                _frond(bm_d, p, d, rnd.uniform(2.4, 3.4), rnd.uniform(0.25, 0.35), droop=0.05, leaflets=12)
        if season in ('flower', 'fruit'):
            col = '#E2CF98' if season == 'flower' else '#7A3416'
            fm = mats[3] if len(mats) > 3 else _tk_mat('tk_DateSpathe' if season == 'flower' else 'tk_DateFruit', col,
                                                       rough=0.55 if season == 'fruit' else 0.7, var=0.2, var_scale=40)
            stalk_m = _tk_mat('tk_DateStalk', '#C98A2E', rough=0.7)
            bmf = bmesh.new(); bms = bmesh.new()
            nb = rnd.randint(4, 7)
            for i in range(nb):
                a = 2 * math.pi * i / nb + rnd.uniform(-0.3, 0.3)
                out = Vector((math.cos(a), math.sin(a), 0))
                p = c - Vector((0, 0, 0.25))
                if season == 'flower':
                    d = (out + Vector((0, 0, rnd.uniform(-0.1, 0.4)))).normalized()
                    L = rnd.uniform(0.8, 1.1)
                    m = (Matrix.Translation(p + d * (L * 0.5 + 0.25)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
                         @ Matrix.Diagonal((0.11, 0.08, L * 0.5, 1)))
                    bmesh.ops.create_uvsphere(bmf, u_segments=8, v_segments=6, radius=1.0, matrix=m)
                else:
                    p1 = p + out * 0.7 + Vector((0, 0, 0.1))
                    p2 = p + out * 1.0 + Vector((0, 0, -0.6))
                    _ptube(bms, [p, p1, p2], [0.04, 0.03, 0.025], 5)
                    for k in range(22):
                        q = p2 + Vector((rnd.gauss(0, 0.11), rnd.gauss(0, 0.11), -rnd.uniform(0, 0.55)))
                        bmesh.ops.create_icosphere(bmf, subdivisions=1, radius=rnd.uniform(0.035, 0.05),
                                                   matrix=Matrix.Translation(q) @ Matrix.Diagonal((1, 1, 1.5, 1)))
                    m = Matrix.Translation(p2 + Vector((0, 0, -0.28))) @ Matrix.Diagonal((0.15, 0.15, 0.3, 1))
                    bmesh.ops.create_icosphere(bmf, subdivisions=2, radius=1.0, matrix=m)
            extra.append(bm_to_obj(name + '_fr', bmf, fm, smooth=True))
            if len(bms.verts):
                extra.append(bm_to_obj(name + '_st', bms, stalk_m, smooth=True))
            else:
                bms.free()
    for k in range(offshoots):
        a = 2 * math.pi * k / max(1, offshoots) + rnd.uniform(-0.5, 0.5)
        b = Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.0))
        _ptube(bm_t, [b, b + Vector((0, 0, 0.35))], [0.12, 0.09], 6)
        nf = rnd.randint(7, 10)
        for i in range(nf):
            aa = 2 * math.pi * i / nf + rnd.uniform(-0.3, 0.3)
            d = Vector((math.cos(aa) * 0.6 + math.cos(a) * 0.4, math.sin(aa) * 0.6 + math.sin(a) * 0.4, rnd.uniform(0.9, 2.2)))
            # pass 6: feathery offshoot fronds (36 pairs of narrow ~0.3 m strap leaflets, V-folded, drooping)
            # instead of 10 big flat triangles that read as a cycad / tree fern
            _frond(bm_l, b + Vector((0, 0, 0.3)), d, rnd.uniform(1.2, 2.3), 0.32, droop=0.5, leaflets=36,
                   base_w=0.012, vfold=0.35)
    tr = bm_to_obj(name + '_trunk', bm_t, mt, smooth=True)
    objs = [tr, bm_to_obj(name + '_leaves', bm_l, ml)]
    if len(bm_d.verts):
        objs.append(bm_to_obj(name + '_dead', bm_d, dead))
    else:
        bm_d.free()
    return join(objs + extra, name)


# --- reeds, papyrus, grass, herbs -------------------------------------------------

def _strip_pts(path, side, widths):
    return ([p + side * w for p, w in zip(path, widths)], [p - side * w for p, w in zip(path, widths)])


def make_reeds(name, n=60, radius=1.5, height=2.2, mat=None, seed=0, kind='reed', plume_mat=None, leaves=None,
               rays=None, plume=True, lean=None, plume_top=0.2, plume_style='frond'):
    """Clump of reeds (Phragmites) or papyrus (Cyperus papyrus). Base at z=0.

    reed: culms with 6-8 alternating strap leaves (leaves=) arching out and drooping, and a
      drooping panicle plume (brownish-purple, plume_mat; created if None; plume=False omits it).
    papyrus: triangular culms topped by an umbel of 60-100 (rays=) thin drooping rays with bracts.
    lean: common wind lean (m at the top), default random small.
    Pass 6: plume=False now always omits plumes (also when plume_mat is given). plume_style='frond'
      (default): each panicle is 10-14 thin drooping fronds 0.25-0.35*height/2.4 m long, hanging to the
      lee side from a short rachis, in a semi-transparent plume material (alpha 0.7) -- not the old
      kite cards ('cards' restores those). plume_top (0.2): only culms in the top 20 % of the height
      range carry plumes (1.0 = every culm)."""
    rnd = random.Random(seed)
    mb = _MB()
    hs = height / 2.4
    la = rnd.uniform(0, 2 * math.pi)
    lean = rnd.uniform(0.1, 0.3) * hs if lean is None else lean
    common = Vector((math.cos(la), math.sin(la), 0)) * lean
    Z = Vector((0, 0, 1))
    if kind == 'papyrus':
        for i in range(n):
            a = rnd.uniform(0, 2 * math.pi); r = radius * math.sqrt(rnd.random())
            base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
            h = height * rnd.uniform(0.6, 1.15)
            out = Vector((base.x, base.y, 0)) * (0.12 / max(radius, 0.1)) + common * 0.5
            lx = Vector((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0)) + out * h / 2
            path = [base + lx * (t / 5) ** 1.6 + Z * h * t / 5 for t in range(6)]
            # triangular culm: 3 ribbons
            for k in range(3):
                th = 2 * math.pi * k / 3
                o1 = Vector((math.cos(th), math.sin(th), 0)); o2 = Vector((math.cos(th + 2.094), math.sin(th + 2.094), 0))
                ws = [0.014 * (1 - 0.55 * t / 5) * hs ** 0.5 for t in range(6)]
                mb.ribbon([p + o1 * w for p, w in zip(path, ws)], [p + o2 * w for p, w in zip(path, ws)], 0)
            top = path[-1]
            nr = rays if rays is not None else rnd.randint(60, 100)
            for k in range(nr):
                az = rnd.uniform(0, 2 * math.pi)
                el = math.asin(rnd.uniform(-0.1, 0.97))
                d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
                L = rnd.uniform(0.28, 0.48) * hs ** 0.7
                side = d.cross(Z)
                side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
                pts = [top + d * L * s / 3 + Vector((0, 0, -0.6 * L * (s / 3) ** 2)) for s in range(4)]
                w = 0.009 * hs ** 0.5
                L_, R_ = _strip_pts(pts, side, [w, w, w * 0.9, w * 0.8])
                mb.ribbon(L_, R_, 0)
                tip = pts[-1]; tdir = (pts[-1] - pts[-2]).normalized()
                mb.poly([tip - side * 0.02, tip + side * 0.02, tip + tdir * 0.07], 0)
            # bracts at the umbel base
            for k in range(5):
                az = 2 * math.pi * k / 5
                d = Vector((math.cos(az), math.sin(az), -0.5)).normalized()
                side = d.cross(Z).normalized()
                mb.poly([top - side * 0.015, top + side * 0.015, top + d * 0.08], 0)
        return mb.obj(name, [mat])
    # Phragmites
    if not plume:
        pm = None
    elif plume_mat is not None:
        pm = plume_mat
    elif plume_style == 'frond':
        pm = _tk_mat('tk_ReedPlumeF', '#684846', rough=0.85, translucent=0.35, alpha=0.7, var=0.2, var_scale=8.0,
                     var_color='#9A7E64')
    else:
        pm = _tk_leaf('tk_ReedPlume', '#6E4E50', 0.35, 0.8, var_color='#8A6A55')
    h_cut = height * (1.15 - plume_top * 0.55)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = radius * math.sqrt(rnd.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        h = height * rnd.uniform(0.6, 1.15)
        lx = Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2), 0)) * hs + common
        path = [base + lx * (t / 6) ** 1.8 + Z * h * t / 6 for t in range(7)]
        w0 = 0.009 * hs ** 0.5
        ws = [w0 * (1 - 0.5 * t / 6) for t in range(7)]
        for side in (Vector((1, 0, 0)), Vector((0, 1, 0))):
            L_, R_ = _strip_pts(path, side, ws)
            mb.ribbon(L_, R_, 0)
        nl = leaves if leaves is not None else rnd.randint(6, 8)
        az0 = rnd.uniform(0, 2 * math.pi)
        for j in range(nl):
            t = 0.14 + 0.66 * j / max(1, nl - 1)
            node = base + lx * t ** 1.8 + Z * h * t
            az = az0 + j * math.pi + rnd.uniform(-0.5, 0.5)
            el = rnd.uniform(0.5, 1.0)
            d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            L = rnd.uniform(0.35, 0.55) * hs * (1.15 - 0.4 * t)
            side = d.cross(Z).normalized()
            pts = [node + d * L * s / 4 + Vector((0, 0, -0.75 * L * (s / 4) ** 2)) for s in range(5)]
            w = rnd.uniform(0.018, 0.028) * hs ** 0.5
            wl = [w * 0.4, w, w * 0.9, w * 0.6, 0.0005]
            L_, R_ = _strip_pts(pts, side, wl)
            mb.ribbon(L_, R_, 0)
        if pm is not None and plume_style == 'frond' and h >= h_cut:
            top = path[-1]
            lee = Vector((math.cos(la), math.sin(la), 0))
            pl = rnd.uniform(0.25, 0.35) * hs
            rach = [top + Z * pl * 0.35 * s / 3 + lee * 0.08 * pl * (s / 3) ** 2 for s in range(4)]
            nf = rnd.randint(10, 14)
            for k in range(nf):
                p = rach[min(3, int(k / nf * 4))]
                az = la + rnd.uniform(-1.3, 1.3)
                dd = Vector((math.cos(az), math.sin(az), 0))
                L = pl * rnd.uniform(0.8, 1.05)
                rise = rnd.uniform(0.15, 0.45)
                fp = [p + dd * L * (q / 4) * 0.7 + Z * L * (rise * (q / 4) - 0.75 * (q / 4) ** 2) for q in range(5)]
                sd = dd.cross(Z).normalized()
                w = rnd.uniform(0.008, 0.013) * hs ** 0.5
                L_, R_ = _strip_pts(fp, sd, [w * 0.5, w, w * 0.9, w * 0.6, w * 0.15])
                mb.ribbon(L_, R_, 1)
        elif pm is not None and h >= h_cut:
            top = path[-1]
            d = (Vector((math.cos(la), math.sin(la), 0)) * 0.5 + Z).normalized()
            pl = rnd.uniform(0.28, 0.4) * hs
            rach = [top + d * pl * s / 5 + Vector((math.cos(la), math.sin(la), 0)) * 0.35 * pl * (s / 5) ** 2
                    - Z * 0.3 * pl * (s / 5) ** 2 for s in range(6)]
            for s in range(1, 6):
                p = rach[s]
                for k in range(4):
                    az = rnd.uniform(0, 2 * math.pi)
                    dd = Vector((math.cos(az), math.sin(az), -0.8)).normalized()
                    sd = dd.cross(Z).normalized()
                    L = pl * rnd.uniform(0.3, 0.5) * (1.15 - 0.15 * s)
                    mb.poly([p - sd * 0.02 * hs ** 0.5, p + dd * L * 0.5 - sd * 0.04 * hs ** 0.5, p + dd * L,
                             p + dd * L * 0.5 + sd * 0.04 * hs ** 0.5, p + sd * 0.02 * hs ** 0.5], 1)
    return mb.obj(name, [mat, pm] if pm is not None else [mat])


def make_grass(name, n=40, radius=0.2, height=0.45, mat=None, seed=0, kind='tuft', dry=0.0, dry_mat=None,
               heads=None, head_mat=None):
    """Grass tuft template (base at z=0).
    kind: 'tuft' (soft arching blades), 'halfa' (Desmostachya: tall stiff narrow leaves with seed spikes),
    'sedge' (wider arching blades), 'dry' (all straw). dry: fraction of straw-coloured blades.
    heads: seed heads (default True for halfa)."""
    rnd = random.Random(seed)
    mb = _MB()
    Z = Vector((0, 0, 1))
    dmat = dry_mat or _tk_leaf('tk_DryGrass', '#B9A473', 0.25, 0.85, var_color='#9C8558')
    if kind == 'dry':
        dry = 1.0
    stiff = {'tuft': 0.55, 'halfa': 0.25, 'sedge': 0.7, 'dry': 0.5}.get(kind, 0.55)
    wid = {'tuft': 0.006, 'halfa': 0.005, 'sedge': 0.011, 'dry': 0.006}.get(kind, 0.006)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = radius * math.sqrt(rnd.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        el = rnd.uniform(0.95, 1.45) if kind == 'halfa' else rnd.uniform(0.7, 1.4)
        az = a + rnd.uniform(-0.6, 0.6)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        L = height * rnd.uniform(0.5, 1.1)
        side = d.cross(Z)
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        pts = [base + d * L * s / 4 + Vector((0, 0, -stiff * L * (s / 4) ** 2)) for s in range(5)]
        w = wid * rnd.uniform(0.8, 1.3) * max(0.6, height / 0.45) ** 0.5
        L_, R_ = _strip_pts(pts, side, [w, w, w * 0.8, w * 0.5, 0.0003])
        mb.ribbon(L_, R_, 1 if rnd.random() < dry else 0)
    if heads is None:
        heads = kind == 'halfa'
    if heads:
        hm = head_mat or dmat
        for k in range(max(2, n // 8)):
            a = rnd.uniform(0, 2 * math.pi); r = radius * 0.5 * math.sqrt(rnd.random())
            base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
            h = height * rnd.uniform(1.1, 1.6)
            tip = base + Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), h))
            side = Vector((1, 0, 0))
            mb.ribbon([base - side * 0.002, tip - side * 0.002], [base + side * 0.002, tip + side * 0.002], 2)
            sp = tip - (tip - base).normalized() * h * 0.3
            for s in (Vector((1, 0, 0)), Vector((0, 1, 0))):
                mb.poly([sp - s * 0.012, sp + s * 0.012, tip + s * 0.004, tip - s * 0.004], 2)
        return mb.obj(name, [mat, dmat, hm])
    return mb.obj(name, [mat, dmat])


def make_herb(name, mat=None, flower_mat=None, radius=0.35, height=0.3, seed=0, leaf_size=0.06, flowers=0.08,
              density=1.0):
    """Low herb / phrygana cushion (thyme, sage, spiny burnet, camel-thorn): smooth core plus leaf
    cards, optional flower cards (flower_mat, fraction `flowers` of the card count)."""
    rnd = random.Random(seed)
    blobs = []
    for k in range(rnd.randint(3, 6)):
        a = rnd.uniform(0, 2 * math.pi); rr = radius * 0.55 * math.sqrt(rnd.random())
        rad = radius * rnd.uniform(0.35, 0.6)
        blobs.append((Vector((math.cos(a) * rr, math.sin(a) * rr, height * 0.45)), (rad, rad, height * 0.55)))
    leaf_ao(mat)
    cr = _crown(name, blobs, mat, disp=0.06 * radius / 0.35, noise=0.15, sub=2)
    n = int(density * 1400 * (radius / 0.35) ** 2)
    cr = leafify(cr, mat, n, leaf_size, seed + 1, elong=0.45, droop=0.1, spread=0.6)
    if flower_mat is not None and flowers > 0:
        cr = leafify(cr, mat, int(n * flowers), leaf_size * 0.7, seed + 2, elong=0.95, shape='round', droop=-0.2,
                     card_mat=flower_mat, spread=0.9)
    cr.name = name
    _set_ao(cr, (0, 0, height * 0.4), radius, 0.5, flat=height / max(radius, 0.05))
    return cr


# --- scatter -------------------------------------------------------------------

def _exclude_boxes(exclude, margin):
    """XY boxes (x0, y0, x1, y1) from objects / collections / ((minx,miny[,z]), (maxx,maxy[,z])) pairs."""
    if not exclude:
        return None
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass
    out = []
    def from_corners(cs):
        xs = [c.x for c in cs]; ys = [c.y for c in cs]
        out.append((min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin))
    def add_obj(ob, mw=None):
        mw = mw if mw is not None else ob.matrix_world
        if ob.type == 'EMPTY':
            ic = ob.instance_collection if ob.instance_type == 'COLLECTION' else None
            if ic is not None:
                off = Matrix.Translation(-Vector(ic.instance_offset))
                for o2 in ic.all_objects:
                    if o2.type != 'EMPTY':
                        add_obj(o2, mw @ off @ o2.matrix_world)
            return
        if ob.type in ('CAMERA', 'LIGHT', 'SPEAKER', 'LIGHT_PROBE'):
            return
        from_corners([mw @ Vector(c) for c in ob.bound_box])
    for e in exclude:
        if isinstance(e, bpy.types.Collection):
            for ob in e.all_objects:
                if not ob.hide_render:
                    add_obj(ob)
        elif isinstance(e, bpy.types.Object):
            add_obj(e)
            for ch in e.children_recursive:
                if ch.type != 'EMPTY' and not ch.hide_render:
                    add_obj(ch)
        else:
            mn, mx = e
            out.append((min(mn[0], mx[0]) - margin, min(mn[1], mx[1]) - margin,
                        max(mn[0], mx[0]) + margin, max(mn[1], mx[1]) + margin))
    return np.array(out, dtype=np.float64) if out else None


def _in_boxes(B, x, y):
    return B is not None and bool(np.any((x >= B[:, 0]) & (x <= B[:, 2]) & (y >= B[:, 1]) & (y <= B[:, 3])))


def scatter(templates, n, region_fn, height_fn=None, seed=0, scale=(0.8, 1.2), collection=None,
            avoid_fn=None, max_tries=20, mode='uniform', cluster_n=None, cluster_sigma=6.0, inside_fn=None,
            row_spacing=7.0, row_pitch=None, row_dir=0.0, row_origin=(0.0, 0.0), row_jitter=0.1, row_gap=0.0,
            exclude_bboxes=None, exclude_margin=1.0):
    """Scatter linked duplicates of template objects. region_fn(rnd)->(x,y) samples the region.

    mode:
      'uniform'  independent samples of region_fn (the original behaviour, same random sequence)
      'cluster'  cluster_n parent points from region_fn (default n//6), offspring with a Gaussian
                 offset of cluster_sigma m: thickets, groves, reed beds, maquis patches.
                 Offspring may spill slightly out of the region; pass inside_fn(x, y)->bool to clip.
      'rows'     region samples snapped to a jittered grid: rows row_spacing m apart along
                 row_dir (degrees counter-clockwise from +X, or an (dx, dy) vector), trees row_pitch m
                 apart in a row (default 0.8*row_spacing), through row_origin; row_jitter is the
                 positional noise as a fraction of the spacing, row_gap the fraction of missing
                 trees. Olive groves, orchards, date gardens, vineyards. n is the max tree count.
    exclude_bboxes: objects, collections or ((x0, y0), (x1, y1)) boxes; nothing is placed inside
      their XY bounding boxes grown by exclude_margin m (keeps trees off roofs and out of temples).
    avoid_fn(x, y)->True rejects a point (as before). Returns the list of instances."""
    rnd = random.Random(seed)
    B = _exclude_boxes(exclude_bboxes, exclude_margin)
    def ok(x, y):
        if avoid_fn is not None and avoid_fn(x, y):
            return False
        if B is not None and _in_boxes(B, x, y):
            return False
        if inside_fn is not None and not inside_fn(x, y):
            return False
        return True
    out = []
    def place(x, y):
        z = float(height_fn(np.array([x]), np.array([y]))[0]) if height_fn else 0.0
        t = rnd.choice(templates)
        s = rnd.uniform(*scale)
        out.append(instance(t, (x, y, z - 0.1), (0, 0, rnd.uniform(0, 2 * math.pi)), s, collection))
    if mode == 'uniform':
        for i in range(n):
            for _ in range(max_tries):
                x, y = region_fn(rnd)
                if ok(x, y):
                    break
            else:
                continue
            place(x, y)
    elif mode == 'cluster':
        k = cluster_n or max(1, n // 6)
        parents = []
        for _ in range(k):
            for _ in range(max_tries):
                x, y = region_fn(rnd)
                if ok(x, y):
                    break
            parents.append((x, y, rnd.uniform(0.6, 1.4)))
        for i in range(n):
            for _ in range(max_tries):
                px, py, sg = rnd.choice(parents)
                x = px + rnd.gauss(0, cluster_sigma * sg); y = py + rnd.gauss(0, cluster_sigma * sg)
                if ok(x, y):
                    break
            else:
                continue
            place(x, y)
    elif mode == 'rows':
        if isinstance(row_dir, (tuple, list)):
            dv = Vector((row_dir[0], row_dir[1], 0)).normalized()
        else:
            dv = Vector((math.cos(math.radians(row_dir)), math.sin(math.radians(row_dir)), 0))
        pv = Vector((-dv.y, dv.x, 0))
        pitch = row_pitch or row_spacing * 0.8
        ox, oy = row_origin
        used = set()
        for i in range(n):
            for _ in range(max_tries * 3):
                x, y = region_fn(rnd)
                u = (x - ox) * dv.x + (y - oy) * dv.y; v = (x - ox) * pv.x + (y - oy) * pv.y
                key = (int(round(u / pitch)), int(round(v / row_spacing)))
                if key in used:
                    continue
                used.add(key)
                if row_gap > 0 and rnd.random() < row_gap:
                    continue
                u = key[0] * pitch + rnd.gauss(0, row_jitter * pitch)
                v = key[1] * row_spacing + rnd.gauss(0, row_jitter * row_spacing)
                x = ox + u * dv.x + v * pv.x; y = oy + u * dv.y + v * pv.y
                if ok(x, y):
                    break
            else:
                continue
            place(x, y)
    else:
        raise ValueError('scatter: unknown mode %r' % mode)
    return out


class _PGrid:
    """Spatial hash for Poisson-disc rejection (2D)."""
    def __init__(self, cell):
        self.c = max(cell, 1e-3); self.g = {}

    def ok(self, x, y, r):
        ci, cj = int(math.floor(x / self.c)), int(math.floor(y / self.c))
        k = int(math.ceil(r / self.c))
        for i in range(ci - k, ci + k + 1):
            for j in range(cj - k, cj + k + 1):
                for (px, py, pr) in self.g.get((i, j), ()):
                    if (px - x) ** 2 + (py - y) ** 2 < max(r, pr) ** 2:
                        return False
        return True

    def add(self, x, y, r):
        self.g.setdefault((int(math.floor(x / self.c)), int(math.floor(y / self.c))), []).append((x, y, r))


def scatter_clustered(templates, n, region_fn, height_fn=None, seed=0, min_dist=2.0, cluster_r=(5.0, 14.0),
                      n_clusters=None, cluster_gap=None, singles=0.12, scale=(0.6, 1.35), edge_shrink=0.3,
                      tilt=0.0, mask_fn=None, max_slope=None, avoid_fn=None, inside_fn=None, exclude_bboxes=None,
                      exclude_margin=1.0, collection=None, weights=None, sink=0.1, max_tries=30):
    """Pass 6: natural clustered scatter for trees, shrubs, vines (no lattice). Returns the instances.
    1. n_clusters (default n // 7) cluster centres by Poisson-disc dart throwing over region_fn(rnd)
       samples, at least cluster_gap m apart (default 2.2 x the mean cluster radius), so groves are
       separated by open gaps;
    2. each cluster is an ellipse (radius in cluster_r, axis ratio 0.5-1, random heading) filled by
       Poisson-disc samples at least min_dist m apart, denser in the middle (acceptance
       sqrt(1 - (d/R)^2));
    3. a `singles` fraction of n is sprinkled as loose individuals anywhere in the region;
    4. size: uniform(scale) times (1 - edge_shrink * d/R) (smaller trees at the grove edge, >= 40 %
       jitter with the default scale), random heading, optional random lean `tilt` (rad);
    5. mask_fn(x, y) -> acceptance probability 0..1 (soil, moisture, a density map); max_slope (deg)
       rejects steeper ground (needs height_fn(X, Y) -> Z arrays); avoid_fn / inside_fn /
       exclude_bboxes as in scatter(). weights: per-template probabilities.
    Instances are sunk `sink` m into the ground (as scatter())."""
    rnd = random.Random(seed)
    B = _exclude_boxes(exclude_bboxes, exclude_margin)
    rmean = 0.5 * (cluster_r[0] + cluster_r[1])
    gap = cluster_gap if cluster_gap is not None else 2.2 * rmean

    def hz(x, y):
        return float(height_fn(np.array([x]), np.array([y]))[0]) if height_fn else 0.0

    def ok(x, y):
        if avoid_fn is not None and avoid_fn(x, y):
            return False
        if B is not None and _in_boxes(B, x, y):
            return False
        if inside_fn is not None and not inside_fn(x, y):
            return False
        if mask_fn is not None and rnd.random() > mask_fn(x, y):
            return False
        if max_slope is not None and height_fn is not None:
            e = 0.5 * min_dist
            gx = (hz(x + e, y) - hz(x - e, y)) / (2 * e); gy = (hz(x, y + e) - hz(x, y - e)) / (2 * e)
            if math.degrees(math.atan(math.hypot(gx, gy))) > max_slope:
                return False
        return True
    nc = n_clusters if n_clusters is not None else max(1, n // 7)
    cg = _PGrid(gap)
    centres = []
    for _ in range(nc):
        for _ in range(max_tries):
            x, y = region_fn(rnd)
            if cg.ok(x, y, gap):
                cg.add(x, y, gap)
                centres.append((x, y, rnd.uniform(*cluster_r), rnd.uniform(0.5, 1.0), rnd.uniform(0, math.pi)))
                break
    pg = _PGrid(min_dist)
    pts = []                                  # (x, y, size factor)
    n_single = int(round(n * singles)) if centres else n
    n_cl = n - n_single
    if centres and n_cl > 0:
        # share members by cluster area, with jitter
        areas = [c[2] ** 2 * c[3] * rnd.uniform(0.6, 1.4) for c in centres]
        tot = sum(areas)
        for (cx, cy, R, ar, hd), A in zip(centres, areas):
            want = int(round(n_cl * A / tot))
            got = 0
            for _ in range(want * max_tries):
                if got >= want:
                    break
                rr = R * math.sqrt(rnd.random()); a = rnd.uniform(0, 2 * math.pi)
                u, v = rr * math.cos(a), rr * math.sin(a) * ar
                x = cx + u * math.cos(hd) - v * math.sin(hd); y = cy + u * math.sin(hd) + v * math.cos(hd)
                dn = rr / R
                if rnd.random() > math.sqrt(max(0.0, 1.0 - dn * dn)) + 0.05:
                    continue
                if not pg.ok(x, y, min_dist) or not ok(x, y):
                    continue
                pg.add(x, y, min_dist); pts.append((x, y, 1.0 - edge_shrink * dn)); got += 1
    for _ in range(n_single):
        for _ in range(max_tries):
            x, y = region_fn(rnd)
            if pg.ok(x, y, min_dist * 1.5) and ok(x, y):
                pg.add(x, y, min_dist); pts.append((x, y, rnd.uniform(0.75, 1.0)))
                break
    out = []
    cum = None
    if weights:
        tw = float(sum(weights)); cum = np.cumsum([w / tw for w in weights])
    for x, y, f in pts:
        t = templates[int(np.searchsorted(cum, rnd.random()))] if cum is not None else rnd.choice(templates)
        sc_ = rnd.uniform(*scale) * f
        rot = (rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt), rnd.uniform(0, 2 * math.pi))
        out.append(instance(t, (x, y, hz(x, y) - sink), rot, sc_, collection))
    return out


def make_vine(name, height=1.1, seed=0, mats=None, stake=True, leaf_size=0.11, density=1.0, collection=None):
    """Pass 6: one staked grapevine (Vitis on a stake, ancient Greek / Near-Eastern style): a gnarled
    trunk 0.03-0.05 m thick climbing a 1.5*height stake, 2-4 arms at the top carrying a ragged leafy
    head (lobed vine-leaf cards over a small dark core), a few hanging canes. mats = (wood, leaf[, stake]).
    Base at the origin; a template for vine_rows()."""
    rnd = random.Random(seed)
    wood, leaf = mats[0], mats[1]
    stake_m = mats[2] if len(mats) > 2 else wood
    leaf_ao(leaf)
    bm = bmesh.new()
    H = float(height)
    pts = [Vector((0.06 * math.sin(i * 1.7 + seed), 0.06 * math.cos(i * 1.3 + seed), H * 0.8 * i / 5)) for i in range(6)]
    pts[0] = Vector((0, 0, -0.05))
    _ptube(bm, pts, [0.045 - 0.004 * i for i in range(6)], 6)
    top = pts[-1]
    tips = []
    for k in range(rnd.randint(2, 4)):
        a = rnd.uniform(0, 2 * math.pi)
        _grow(bm, top, Vector((math.cos(a), math.sin(a), rnd.uniform(0.2, 0.8))), H * 0.35, 0.022, 1, rnd, tips,
              kids=(2, 2), spread=0.7, decay=0.6, wob=0.3, segs=4)
    blobs = []
    for (p, dd, r) in tips:
        rad = H * rnd.uniform(0.2, 0.3)
        blobs.append((p + Vector((0, 0, rad * 0.1)), (rad, rad * rnd.uniform(0.8, 1.1), rad * 0.75)))
    blobs.append((top + Vector((0, 0, H * 0.12)), (H * 0.3, H * 0.28, H * 0.22)))
    tr = bm_to_obj(name + '_t', bm, wood, collection, smooth=True)
    shell = _crown(name, blobs, leaf, 0.04, 0.25, sub=2, cull=True)
    cards = leafify(shell, leaf, None, leaf_size, seed + 1, elong=0.9, shape='lobed', droop=0.45, density=1.6 * density,
                    max_cards=int(900 * density), spread=0.7, only=True, outer=0.3, outer_dist=H * 0.12)
    core = _crown(name + '_core', [(c, (r[0] * 0.65, r[1] * 0.65, r[2] * 0.65)) for c, r in blobs], leaf, 0.05, 0.12,
                  sub=2, cull=True)
    _set_const_ao(core, TREE_CORE_AO)
    parts = [tr, core, cards]
    if stake:
        bs = bmesh.new()
        bmesh.ops.create_cube(bs, size=1, matrix=Matrix.Translation((0.07, 0.0, H * 0.7 - 0.1)) @
                              Matrix.Rotation(rnd.uniform(-0.06, 0.06), 4, 'X') @ Matrix.Diagonal((0.04, 0.04, H * 1.4 + 0.2, 1)))
        parts.append(bm_to_obj(name + '_stake', bs, stake_m, collection))
    ob = join(parts, name)
    _set_ao(ob, top + Vector((0, 0, H * 0.1)), H * 0.4, 0.5, flat=0.8)
    return ob


def vine_rows(templates, origin, size, row_dir=0.0, row_spacing=2.2, plant_spacing=1.2, height_fn=None, seed=0,
              jitter=0.25, gap=0.06, scale=(0.6, 1.3), collection=None, avoid_fn=None, inside_fn=None,
              tilled_mat=None, tilled_width=0.9, max_slope=None):
    """Pass 6: a vineyard block of staked vines in rows (not dots on a grid): rows row_spacing m apart
    (default 2.2) along row_dir (degrees from +X, or a vector), vines plant_spacing m apart in the row
    (1.2), jittered ONLY along the row (+-jitter m), a `gap` fraction missing, bush size mixed in
    `scale`. origin = block centre (x, y), size = (length along the rows, width across). tilled_mat:
    a strip of tilled earth (tilled_width m) is laid along each row (draped on height_fn, 2 cm up),
    so rows read as stripes; e.g. W.mat('Tilled', '#8E7A52', rough=0.95). templates: make_vine()
    objects. Returns (instances, strip object or None)."""
    rnd = random.Random(seed)
    if isinstance(row_dir, (tuple, list)):
        dv = Vector((row_dir[0], row_dir[1], 0)).normalized()
    else:
        dv = Vector((math.cos(math.radians(row_dir)), math.sin(math.radians(row_dir)), 0))
    pv = Vector((-dv.y, dv.x, 0))
    L, Wd = size
    nrow = max(1, int(Wd / row_spacing))
    npl = max(1, int(L / plant_spacing))
    ox, oy = origin

    def hz(x, y):
        return float(height_fn(np.array([x]), np.array([y]))[0]) if height_fn else 0.0
    out = []
    strips = bmesh.new() if tilled_mat is not None else None
    for r in range(nrow):
        v = (r - (nrow - 1) / 2) * row_spacing + rnd.gauss(0, 0.05)
        row_pts = []
        for k in range(npl):
            u = (k - (npl - 1) / 2) * plant_spacing + rnd.uniform(-jitter, jitter)
            x = ox + u * dv.x + v * pv.x; y = oy + u * dv.y + v * pv.y
            if (inside_fn is not None and not inside_fn(x, y)) or (avoid_fn is not None and avoid_fn(x, y)):
                continue
            row_pts.append((u, x, y))
            if rnd.random() < gap:
                continue
            if max_slope is not None and height_fn is not None:
                gx = (hz(x + 0.5, y) - hz(x - 0.5, y)); gy = (hz(x, y + 0.5) - hz(x, y - 0.5))
                if math.degrees(math.atan(math.hypot(gx, gy))) > max_slope:
                    continue
            t = rnd.choice(templates)
            out.append(instance(t, (x, y, hz(x, y) - 0.05), (0, 0, rnd.uniform(0, 2 * math.pi)), rnd.uniform(*scale),
                                collection))
        if strips is not None and len(row_pts) > 1:
            us = [p[0] for p in row_pts]
            u0, u1 = min(us) - plant_spacing * 0.5, max(us) + plant_spacing * 0.5
            ns = max(2, int((u1 - u0) / 3.0) + 1)
            prev = None
            for j in range(ns + 1):
                u = u0 + (u1 - u0) * j / ns
                pair = []
                for sgn in (-1, 1):
                    x = ox + u * dv.x + (v + sgn * tilled_width / 2) * pv.x
                    y = oy + u * dv.y + (v + sgn * tilled_width / 2) * pv.y
                    pair.append(strips.verts.new((x, y, hz(x, y) + 0.02)))
                if prev is not None:
                    strips.faces.new((prev[0], prev[1], pair[1], pair[0]))
                prev = pair
    so = bm_to_obj('VineTilled', strips, tilled_mat, collection) if strips is not None else None
    return out, so


def scatter_herbs(n, region_fn, height_fn=None, mats=None, seed=0, collection=None, mode='cluster',
                  cluster_sigma=4.0, exclude_bboxes=None, avoid_fn=None, scale=(0.7, 1.4), grass_height=0.45,
                  kinds=('tuft', 'tuft', 'halfa', 'herb', 'dry'), name='Herb'):
    """Ground cover: builds a few hidden grass / herb templates and scatters n of them
    (clustered by default). mats: dict with optional 'grass', 'dry', 'herb', 'flower' materials.
    kinds: list of 'tuft' | 'halfa' | 'sedge' | 'dry' | 'herb' (one template each).
    Returns the instances."""
    mats = mats or {}
    gm = mats.get('grass') or _tk_leaf('tk_Grass', '#6E7F3A', 0.35, 0.7, var_color='#8C8F48')
    dm = mats.get('dry') or _tk_leaf('tk_DryGrass', '#B9A473', 0.25, 0.85, var_color='#9C8558')
    hm = mats.get('herb') or _tk_leaf('tk_HerbLeaf', '#56663A', 0.3, 0.7, var_color='#7A7F4C')
    fm = mats.get('flower')
    tpl = []
    for i, k in enumerate(kinds):
        nm = '%s_%s%d' % (name, k, i)
        if k == 'herb':
            t = make_herb(nm, hm, fm, radius=0.3, height=0.22, seed=seed + 31 * i, density=0.6)
        else:
            t = make_grass(nm, n=36 if k != 'halfa' else 50, radius=0.18 if k != 'halfa' else 0.25,
                           height=grass_height * (1.6 if k == 'halfa' else 1.0), mat=gm, seed=seed + 31 * i, kind=k,
                           dry=0.2, dry_mat=dm)
        tpl.append(hide_template(t))
    return scatter(tpl, n, region_fn, height_fn, seed=seed, scale=scale, collection=collection, avoid_fn=avoid_fn,
                   mode=mode, cluster_sigma=cluster_sigma, exclude_bboxes=exclude_bboxes, exclude_margin=0.3)


# ----------------------------------------------------------------------------
# human figures (skin-modifier bodies, articulated limbs, simple walk cycle)
# ----------------------------------------------------------------------------

def _skin_obj(name, verts, edges, radii, mat, subdiv=1, collection=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    ob = bpy.data.objects.new(name, me)
    link(ob, collection)
    sk = ob.modifiers.new('skin', 'SKIN')
    sk.use_smooth_shade = True
    for i, r in enumerate(radii):
        me.skin_vertices[0].data[i].radius = (r[0], r[1]) if isinstance(r, tuple) else (r, r)
    me.skin_vertices[0].data[0].use_root = True
    if subdiv:
        ss = ob.modifiers.new('sub', 'SUBSURF'); ss.levels = subdiv; ss.render_levels = subdiv
    ob.data.materials.append(mat)
    return ob


GARMENTS = ('kilt', 'long_kilt', 'chiton', 'himation', 'robe', 'sheath', 'loincloth', 'tunic', 'exomis', 'babylonian')
HEADGEAR = ('cap', 'polos', 'petasos', 'pilos', 'kausia', 'tiara_persian', 'babylonian_king', 'wig', 'helmet', 'fillet')
HAIR_STYLES = ('shaved', 'cropped', 'long', 'curled_babylonian', 'greek_short')
POSES = ('arms_down', 'arm_forward', 'hand_on_hip', 'raised', 'greet')
HOLD_POSES = ('carry', 'front', 'shoulder', 'raised', 'pull')

# Limb naming: the toolkit's 'L' limbs sit at -X and 'R' limbs at +X. Figures face -Y, so 'L' is
# anatomically the figure's RIGHT side (kept for backward compatibility). Garments that are
# asymmetric (mantle, exomis, shawl) follow the anatomical convention: they go over the figure's
# left shoulder (+X, the 'R' pivot side) and leave its right arm (-X, 'L' pivot) free.


def _ell(bm, c, r, segs=10, rot=None):
    """Ellipsoid into bm: centre c, radii r (already scaled), optional 4x4 rotation."""
    m = Matrix.Translation(Vector(c))
    if rot is not None:
        m = m @ rot
    m = m @ Matrix.Diagonal((r[0], r[1], r[2], 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(4, segs // 2 + 1), radius=1.0, matrix=m)


def _body_r(z, fw=1.0, hipw=1.0):
    """Approximate torso/skirt half-widths (rx, ry) at unscaled height z, used to wrap garments."""
    tab = [(0.0, 0.22, 0.17), (0.3, 0.205, 0.165), (0.6, 0.185, 0.145), (0.93, 0.158 * hipw, 0.12),
           (1.08, 0.138, 0.105), (1.3, 0.16 * fw + 0.012, 0.118), (1.43, 0.2 * fw, 0.112), (1.5, 0.085, 0.08)]
    if z <= tab[0][0]:
        return tab[0][1], tab[0][2]
    for (z0, a0, b0), (z1, a1, b1) in zip(tab, tab[1:]):
        if z <= z1:
            t = (z - z0) / (z1 - z0)
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return tab[-1][1], tab[-1][2]


HAND_SHAPES = ('mitten', 'open', 'point')


def _hand_bm(shape, side, s, roll=0.0):
    """Hand mesh in elbow-pivot space (forearm hangs along -Z, slightly forward). side -1 = 'L' (-X).
    mitten: closed flattened ellipsoid + thumb nub (the original toolkit hand); open: flat palm, four
    fingers and a spread thumb; point: fist with the index finger extended. roll (rad) turns the hand
    about the forearm axis (palm direction), mirrored per side."""
    bm = bmesh.new()
    if shape in (True, None, 'mitten'):
        _ell(bm, (-side * 0.007 * s, -0.057 * s, -0.297 * s), (0.021 * s, 0.04 * s, 0.06 * s), 12,
             Matrix.Rotation(-0.12, 4, 'X'))
        _ell(bm, (-side * 0.012 * s, -0.093 * s, -0.272 * s), (0.014 * s, 0.014 * s, 0.03 * s), 8,
             Matrix.Rotation(-0.55, 4, 'X'))
    elif shape == 'open':
        tilt = Matrix.Rotation(-0.12, 4, 'X')
        _ell(bm, (-side * 0.006 * s, -0.06 * s, -0.305 * s), (0.012 * s, 0.04 * s, 0.045 * s), 10, tilt)
        for k, (dy, ln) in enumerate(((-0.088, 0.066), (-0.07, 0.076), (-0.052, 0.072), (-0.035, 0.058))):
            zc = -0.345 - ln / 2
            _ell(bm, (-side * 0.006 * s, (dy + 0.12 * (zc + 0.305)) * s, zc * s),
                 (0.0075 * s, 0.0085 * s, ln / 2 * s), 6, Matrix.Rotation(-0.12 + 0.05 * (k - 1.5), 4, 'X'))
        _ell(bm, (-side * 0.01 * s, -0.112 * s, -0.302 * s), (0.008 * s, 0.009 * s, 0.032 * s), 6,
             Matrix.Rotation(-0.75, 4, 'X'))
    elif shape == 'point':
        _ell(bm, (-side * 0.007 * s, -0.058 * s, -0.292 * s), (0.022 * s, 0.038 * s, 0.045 * s), 10,
             Matrix.Rotation(-0.12, 4, 'X'))
        _ell(bm, (-side * 0.006 * s, -0.085 * s, -0.37 * s), (0.0085 * s, 0.0085 * s, 0.045 * s), 6,
             Matrix.Rotation(-0.1, 4, 'X'))
        _ell(bm, (-side * 0.014 * s, -0.09 * s, -0.285 * s), (0.012 * s, 0.012 * s, 0.026 * s), 6,
             Matrix.Rotation(-0.55, 4, 'X'))
    else:
        raise ValueError('hand shape must be one of %s, not %r' % (', '.join(HAND_SHAPES), shape))
    if roll:
        ax = Vector((-side * 0.005, -0.05, -0.24)).normalized()
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-side * roll, 3, ax))
    return bm


def set_hand(root, side, shape='mitten', roll=0.0):
    """Swap the hand mesh of arm 'L' / 'R' of a make_person figure: 'mitten' | 'open' | 'point'; roll
    (rad) turns the palm about the forearm (positive turns the palm forward when the arm hangs).
    Figures built without hands (or by an old toolkit) are left alone."""
    if 'hand_objs' not in root:
        return None
    i = _side_idx(side)
    ob = bpy.data.objects.get(root['hand_objs'][i])
    if ob is None:
        return None
    side_ = -1 if i == 0 else 1
    bm = _hand_bm(shape, side_, root.get('s', 1.0), roll)
    me = bpy.data.meshes.new(ob.data.name)
    bm.to_mesh(me); bm.free()
    me.shade_smooth()
    for m in ob.data.materials:
        me.materials.append(m)
    old = ob.data
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    ob['hand_shape'] = shape
    return ob


def _jaw_and_neck(torso, s):
    """Post-shape the applied torso skin: widen the lower third of the head (jaw angle, x1.08 at
    z 1.53-1.57, fading out above and below) without touching the chin point."""
    me = torso.data
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float64); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    z = co[:, 2] / s
    y = co[:, 1] / s
    w = np.clip(1.0 - np.abs(z - 1.55) / 0.045, 0.0, 1.0) * np.clip((y + 0.04) / 0.03, 0.0, 1.0)
    co[:, 0] *= 1.0 + 0.08 * w
    me.vertices.foreach_set('co', co.ravel())
    me.update()


WAIST_Z = 1.0             # waist pivot height (x s): lean_deg / set_lean bend the figure here
_WAIST_BLEND = (0.94, 1.1)  # torso and garments blend from the legs (below) to the waist pivot (above)


def waist(root):
    """The waist pivot empty of a make_person figure (None for figures from an older toolkit).
    Its rotation_euler.x (+ = forward) bends torso, arms and head; the legs stay planted. Animate it
    (e.g. a rower's stroke) after calling set_lean(root, deg) once so the body is hooked to it."""
    nm = root.get('waist')
    return bpy.data.objects.get(nm) if nm else None


def _waist_hooks(root):
    """Hook every mesh that spans the waist (torso, garments, belts, shawls) to the waist pivot:
    vertex weights blend 0 -> 1 over _WAIST_BLEND (x s). Lazy and idempotent (figures that never lean
    carry no hooks)."""
    wst = waist(root)
    if wst is None or root.get('tk_waist_hooked'):
        return wst
    s = root.get('s', 1.0)
    z0, z1 = _WAIST_BLEND[0] * s, _WAIST_BLEND[1] * s
    w_rest = Matrix.Translation(wst.location)
    for ob in list(root.children):
        if ob.type != 'MESH' or ob.get('tk_waist_hooked'):
            continue
        me = ob.data
        n = len(me.vertices)
        if n == 0:
            continue
        co = np.empty(n * 3, dtype=np.float64); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        g_m = ob.matrix_basis.copy()
        if g_m != Matrix.Identity(4):
            co = (np.array(g_m) @ np.c_[co, np.ones(n)].T).T[:, :3]
        z = co[:, 2]
        if z.max() <= z0:
            continue
        t = np.clip((z - z0) / (z1 - z0), 0.0, 1.0)
        w = t * t * (3 - 2 * t)
        vg = ob.vertex_groups.new(name='waist')
        for wv in np.unique(np.round(w, 3)):
            if wv <= 0.001:
                continue
            idx = np.nonzero(np.round(w, 3) == wv)[0].tolist()
            vg.add(idx, float(wv), 'REPLACE')
        hm = ob.modifiers.new('waist', 'HOOK')
        hm.object = wst; hm.vertex_group = vg.name; hm.falloff_type = 'NONE'
        hm.matrix_inverse = w_rest.inverted() @ g_m
        try:
            ob.modifiers.move(len(ob.modifiers) - 1, 0)        # before solidify / hem hooks
        except Exception:
            pass
        ob['tk_waist_hooked'] = 1
    root['tk_waist_hooked'] = 1
    return wst


STANCES = ('square', 'brace', 'stride', 'rest')
REST_STANCE_FRAC = 0.5    # make_person(stance='auto'): share of idle standing figures given 'rest'
REST_KNEE = (0.22, 0.32)  # rad: free-knee bend of 'rest' (seeded per figure); pass 7 (was 0.15-0.25)
REST_HIP_DROP = 0.018     # x s: the free-leg hip sinks; pass 7 (was 0.008)
REST_SHOULDER = 0.06      # rad: waist roll for the shoulder counter-tilt (weight-leg shoulder lower); pass 7 (was 0.04)
REST_HEM_PUSH = 0.02      # x s: long garments bulge forward over the free knee (pass 7)
_REST_ORIG = {}           # garment mesh name -> original vertex coords (restored when 'rest' is cleared)


def _rest_free_thigh(knee, drop):
    """Thigh flexion (rad, negative = forward) of the free leg so that, with the hip pivot sunk `drop`
    (x s) and the knee bent `knee`, the lowest point of the foot (ball or heel) lands within ~3 mm of the
    weight foot's sole: the knee comes forward and the shin stands nearly plumb (contrapposto)."""
    def low(a):
        ca, sa = math.cos(a), math.sin(a)
        best = 9.0
        for py, pz in ((-0.105, -0.447), (0.032, -0.44)):
            ck, sk = math.cos(knee), math.sin(knee)
            y1, z1 = py * ck - pz * sk, py * sk + pz * ck          # in the knee frame
            y1 -= 0.005; z1 -= 0.43                                 # knee offset in the hip frame
            best = min(best, y1 * sa + z1 * ca)
        return best - drop
    target = low(0.0) + drop - 0.003           # straight leg, no drop: the weight foot's sole (+3 mm sink)
    lo, hi = -1.2 * knee, -0.3 * knee
    if low(lo) < target:
        return lo
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if low(mid) < target:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


LEG_CLEAR = 0.014          # x s: min gap kept between a long garment and the (posed) legs (pass 7)


def _leg_caps(root):
    """Root-local capsules of both legs from the current hip / knee pivots: [(a, b, ra, rb)] (thigh and
    shin per leg), for garment clearance."""
    s = root.get('s', 1.0)
    caps = []
    for hn, kn in zip(root['limbs'][:2], root.get('knees', [])):
        h = bpy.data.objects[hn]; k = bpy.data.objects[kn]
        Mh = h.matrix_basis; Mk = Mh @ k.matrix_basis
        a = Mh.translation; b = Mk.translation; c = Mk @ Vector((0, 0.015 * s, -0.4 * s))
        caps.append((np.array(a), np.array(b), 0.08 * s, 0.052 * s))
        caps.append((np.array(b), np.array(c), 0.056 * s, 0.034 * s))
    return caps


def _clear_legs(P, caps, gap):
    """Push points P (N x 3, root-local) that lie within a leg capsule radius + gap out of it,
    horizontally (the cloth hangs, so only x / y move). In place."""
    for a, b, ra, rb in caps:
        ab = b - a; L2 = float(ab @ ab)
        if L2 < 1e-12:
            continue
        t = np.clip(((P - a) @ ab) / L2, 0.0, 1.0)
        Q = a + t[:, None] * ab
        D = P - Q
        D[:, 2] = 0.0
        dist = np.linalg.norm(D, axis=1)
        need = ra + (rb - ra) * t + gap
        m = (dist < need) & (t > 0.0) & (t < 1.0)
        if not m.any():
            continue
        dd = np.where(dist[m] > 1e-6, dist[m], 1e-6)
        dirs = D[m] / dd[:, None]
        z0 = dist[m] <= 1e-6
        if z0.any():                  # degenerate: push outward from the figure axis
            rr = P[m][z0][:, :2]
            dirs[z0, :2] = rr / np.maximum(np.linalg.norm(rr, axis=1, keepdims=True), 1e-6)
        newp = Q[m] + dirs * need[m][:, None]
        newp[:, 2] = P[m][:, 2]
        P[m] = newp


def _garment_clear(root, names=None):
    """Keep the long garments of a figure clear of its legs as posed now (LEG_CLEAR*s)."""
    if 'limbs' not in root or 'knees' not in root:
        return
    caps = _leg_caps(root)
    gap = LEG_CLEAR * root.get('s', 1.0)
    for nm in (names if names is not None else list(root.get('skirts', []))):
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != 'MESH' or nm.endswith('_fringe') or ob.parent != root:
            continue
        me = ob.data; n = len(me.vertices)
        co = np.zeros(3 * n); me.vertices.foreach_get('co', co)
        P = co.reshape(-1, 3)
        _clear_legs(P, caps, gap)
        me.vertices.foreach_set('co', P.ravel()); me.update()


def _rest_hem(root, free, on):
    """Long garments: bulge the skirt forward over the free knee (REST_HEM_PUSH*s, from ~0.75*s down to
    the hem, gaussian ~0.5 rad round the knee's direction), or restore the original shape (on=False)."""
    names = list(root.get('skirts', []))
    s = root.get('s', 1.0)
    hipw = abs(bpy.data.objects[root['limbs'][1]].location.x) / (0.085 * s) if 'limbs' in root else 1.0
    xk = (-1.0 if free == 0 else 1.0) * 0.085 * hipw
    thk = math.atan2(-0.12, xk)
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != 'MESH' or nm.endswith('_fringe'):
            continue
        me = ob.data
        n = len(me.vertices)
        if not on:
            orig = _REST_ORIG.pop(me.name, None)
            if orig is not None and len(orig) == 3 * n:
                me.vertices.foreach_set('co', orig); me.update()
            continue
        co = np.zeros(3 * n); me.vertices.foreach_get('co', co)
        if me.name not in _REST_ORIG:
            _REST_ORIG[me.name] = co.copy()
        else:
            co = _REST_ORIG[me.name].copy()
        P = co.reshape(-1, 3)
        th = np.arctan2(P[:, 1], P[:, 0] - xk * s * 0.5)
        d = np.arctan2(np.sin(th - thk), np.cos(th - thk))
        z = P[:, 2] / s
        wz = np.clip((0.78 - z) / 0.26, 0.0, 1.0)
        wz = wz * wz * (3 - 2 * wz) * (1.0 - 0.25 * np.clip((0.4 - z) / 0.35, 0.0, 1.0))
        w = REST_HEM_PUSH * s * np.exp(-(d / 0.5) ** 2) * wz
        r = np.maximum(np.hypot(P[:, 0], P[:, 1]), 1e-6)
        P[:, 0] += w * (0.5 * P[:, 0] / r)
        P[:, 1] += w * (0.5 * P[:, 1] / r - 0.6)
        if ob.parent == root and ob.matrix_basis == Matrix.Identity(4):
            _clear_legs(P, _leg_caps(root), LEG_CLEAR * s)
        me.vertices.foreach_set('co', P.ravel()); me.update()


def _stance_clear(root):
    """Undo the extra (non-x) parts of a 'rest' stance: hip abduction, the free hip drop, waist roll."""
    if not root.get('tk_rest_on'):
        return
    s = root.get('s', 1.0)
    hips = [bpy.data.objects[n] for n in root['limbs'][:2]]
    for h in hips:
        h.rotation_euler.y = 0.0
        if 'tk_hip_z' in h:
            h.location.z = h['tk_hip_z']
    wst = waist(root)
    if wst is not None:
        wst.rotation_euler.y = 0.0
    _rest_hem(root, 0, False)
    root['tk_rest_on'] = 0


def set_stance(root, stance='brace', side='L', knee=None):
    """Static leg set-up. 'square' (both legs straight), 'brace' (front leg `side` forward with the knee
    bent 0.3 rad, rear leg 0.25 rad back: hauling, pounding, pushing), 'stride' (a mid-step),
    'rest' (pass 6, contrapposto for idle standing figures and statues): `side` is the WEIGHT leg,
    straight and drawn 0.035 rad toward the midline; the free leg's thigh comes 0.36*knee forward and
    0.05 rad out, its knee bends `knee` rad (default seeded in REST_KNEE = 0.22-0.32), its hip pivot
    sinks REST_HIP_DROP*s (0.018) and the thigh flexes forward just enough (_rest_free_thigh) that the
    foot still meets the ground: the knee comes forward over a near-plumb shin. Long garments bulge
    REST_HEM_PUSH*s forward over that knee (_rest_hem; undone when the stance is cleared). The
    waist pivot rolls REST_SHOULDER (0.06; shoulders counter-tilt: the weight-leg shoulder is lower; this
    hooks the torso and garments to the waist pivot, see set_lean). Walkers get their legs from walk(),
    which clears 'rest' and overrides this. An explicit call cancels make_person's automatic stance."""
    i = _side_idx(side)
    hips = [bpy.data.objects[n] for n in root['limbs'][:2]]
    kns = [bpy.data.objects[n] for n in root.get('knees', [])]
    front, rear = (i, 1 - i)
    val = {'square': ((0.0, 0.0), (0.0, 0.0)), 'brace': ((-0.3, 0.3), (0.25, 0.04)),
           'stride': ((-0.32, 0.12), (0.28, 0.1))}
    if stance not in val and stance != 'rest':
        raise ValueError('stance must be one of %s, not %r' % (', '.join(STANCES), stance))
    _stance_clear(root)
    root['stance'] = stance
    root['tk_stance_done'] = 1
    if stance == 'rest':
        import zlib
        s = root.get('s', 1.0)
        if knee is None:
            rr = random.Random(zlib.crc32(root.name.encode()) + 17)
            knee = rr.uniform(*REST_KNEE)
        w, f = i, 1 - i                       # weight leg, free leg
        sw = -1.0 if w == 0 else 1.0          # +1: weight leg on +X ('R')
        for h in hips:
            if 'tk_hip_z' not in h:
                h['tk_hip_z'] = h.location.z
        _clear_rot_anim(hips[w]); hips[w].rotation_euler = (0.0, sw * 0.035, 0.0)
        _clear_rot_anim(hips[f]); hips[f].rotation_euler = (_rest_free_thigh(knee, REST_HIP_DROP), sw * 0.05, 0.0)
        hips[f].location.z = hips[f]['tk_hip_z'] - REST_HIP_DROP * s
        if kns:
            _clear_rot_anim(kns[w]); kns[w].rotation_euler.x = 0.0
            _clear_rot_anim(kns[f]); kns[f].rotation_euler.x = knee
        if root.get('hem', 9.0) < 0.3:
            _rest_hem(root, f, True)
        wst = _waist_hooks(root)
        if wst is not None:
            wst.rotation_euler.y = sw * REST_SHOULDER
        root['tk_rest_on'] = 1
        return root
    (hf, kf), (hr, kr) = val[stance]
    for leg, (h_, k_) in ((front, (hf, kf)), (rear, (hr, kr))):
        _clear_rot_anim(hips[leg]); hips[leg].rotation_euler.x = h_
        if kns:
            _clear_rot_anim(kns[leg]); kns[leg].rotation_euler.x = k_
    return root


def _legs_free(root):
    """True if no hip / knee pivot of the figure is animated or posed (scene-posed legs are left alone)."""
    for nm in list(root['limbs'][:2]) + list(root.get('knees', [])):
        ob = bpy.data.objects.get(nm)
        if ob is None:
            return False
        if ob.animation_data and ob.animation_data.action and \
                any(fc.data_path in ('rotation_euler', 'location') for fc in fcurves_of(ob)):
            return False
        if any(abs(a) > 1e-4 for a in ob.rotation_euler):
            return False
    return True


def apply_auto_stance(root):
    """Apply make_person's pending automatic stance (stance='auto') if the figure is still an idle
    standing figure: never walked, no explicit set_stance / set_lean / hold(stance=...), and no
    animated or scene-posed hip or knee. Called by bake_person, person_instance and render_shot
    (so scenes need not call it); idempotent."""
    st = root.get('tk_stance_auto')
    if not st or root.get('tk_stance_done') or root.get('tk_walking') or root.get('waist_lean'):
        return False
    root['tk_stance_done'] = 1
    if st != 'rest' or 'limbs' not in root or not _legs_free(root):
        return False
    set_stance(root, 'rest', root.get('tk_stance_side', 'L'))
    root['stance_auto_applied'] = 1
    return True


def apply_auto_stances():
    """apply_auto_stance on every make_person root in the file (render_shot calls this)."""
    n = 0
    for o in list(bpy.data.objects):
        if o.type == 'EMPTY' and o.get('tk_stance_auto') and not o.get('tk_stance_done'):
            n += bool(apply_auto_stance(o))
    if n:
        print('auto stance: %d idle figures in contrapposto' % n)
    return n


def set_lean(root, deg, stance=None, side='L'):
    """Bend a make_person figure forward by deg at the waist pivot (WAIST_Z = 1.0*s): torso, arms,
    head and anything held follow; the legs stay planted. Negative leans back. stance: None (legs
    unchanged) | 'square' | 'brace' | 'stride' (see set_stance). Returns the waist empty."""
    wst = _waist_hooks(root)
    if wst is None:              # old figure: fall back to tipping the whole figure
        root['lean'] = math.radians(deg)
        root.rotation_euler.x = math.radians(deg)
        return None
    wst.rotation_euler.x = math.radians(deg)
    root['waist_lean'] = math.radians(deg)
    root['tk_stance_done'] = 1            # leaning workers keep their legs (no automatic 'rest')
    if stance:
        set_stance(root, stance, side)
    return wst


HAIRLINE_Z = 1.665   # x s: hair in front of the head below this is cut away so the face shows

DRAPE_RIDGES = (5, 7)              # pass 7 (was 4-6): vertical fold ridges per long garment
DRAPE_DEPTH = (0.016, 0.032)       # x s: ridge depth (full at the hem, ~30 % at the top); pass 7 (was 0.006-0.014)
DRAPE_WIDTH = (0.09, 0.14)         # rad: gaussian half-width of a ridge (pass 7, was 0.11-0.17: narrower casts shadow)
DRAPE_TROUGH = 0.6                 # trough coefficient beside each ridge (pass 7, was 0.35)
DRAPE_UNDUL = 0.45                 # all-round fine undulation, x the mean ridge depth (pass 7)
DRAPE_HEM_LIFT = 0.6               # the hem rises this x the ridge displacement under each ridge (scallops; was 0.9)
CLOTH_CAVITY = 0.25                # cloth materials: base colour x (1-CLOTH_CAVITY .. 1) by local AO (0 = off)
CLOTH_AO_DIST = 0.05               # m: AO distance of the cloth cavity darken
DRAPE_SEGS = 72                    # ring resolution of draped garments (pass 7: 72, was 40; resolves the narrower ridges)
DRAPE_RING_DZ = 0.1                # x s: max ring spacing of draped garments


def _drape_rings(bm, rings, s, rnd, front=-math.pi / 2, depth=DRAPE_DEPTH, n_ridges=DRAPE_RIDGES, diag=2,
                 knot=None, t0=0.0, hem_dip=0.03, swag=0.014, flare=0.0, roll_hem=0.006, roll_top=0.0,
                 closed=True, centre=(0.0, 0.0), zmap=None, width=DRAPE_WIDTH, trough=DRAPE_TROUGH, top_k=0.3,
                 hem_lift=DRAPE_HEM_LIFT, undul=DRAPE_UNDUL):
    """Pass 6 cloth: displace a ring-built garment (rings top -> bottom, lists of BMVerts) into folds.
    - n_ridges vertical ridges of random depth (depth, x s) and width, deepening toward the hem;
    - `diag` diagonal folds that run from the hem up toward `knot` (an angle; default the front at the
      belt), i.e. cloth pulled toward the belt / the shoulder of a mantle;
    - each ridge has shallow troughs beside it, so the surface undulates instead of carrying bumps;
    - a curved hem: dips hem_dip*s at the centre front, swags (+-swag*s) and drops a little more under
      each ridge (scalloped edge); flare widens the lower garment (x t^2);
    - roll_hem / roll_top: radius (x s) of a rolled edge tube along the bottom / top ring (0 = none).
    t (0 at the top ring, 1 at the hem) starts the folds at t0 (e.g. the belt). zmap(th) optional:
    extra hem height offset. Pass 7: width (rad, ridge half-width range), trough (depth of the troughs
    beside a ridge, x its depth), top_k (fold strength at the belt / above it: 0.3 long garments, 0.4
    tunic / exomis), hem_lift (scallop: hem rise x the ridge displacement), undul (amplitude, x the mean
    ridge depth, of an all-round 11-15 wave undulation with a wandering phase, so the cloth between the
    big ridges is not a smooth tube)."""
    nr = len(rings)
    if nr < 2:
        return
    cx, cy = centre
    ph = rnd.uniform(0, 2 * math.pi)
    ridges = []
    for _ in range(rnd.randint(*n_ridges)):
        ridges.append((rnd.uniform(-math.pi, math.pi), rnd.uniform(*width), rnd.uniform(*depth),
                       rnd.uniform(-0.18, 0.18), None))
    kn = front + 0.15 if knot is None else knot
    for k in range(diag):
        side = -1 if k % 2 == 0 else 1
        c_hem = front + side * rnd.uniform(0.55, 1.0)
        ridges.append((c_hem, rnd.uniform(width[0] + 0.02, width[1] + 0.03),
                       rnd.uniform(depth[0] + 0.3 * (depth[1] - depth[0]), depth[1]),
                       0.0, kn))

    nu = rnd.randint(11, 15); ph2 = rnd.uniform(0, 6.3); ph3 = rnd.uniform(0, 6.3)
    ua = undul * 0.5 * (depth[0] + depth[1])

    def field(th, t):
        f = ua * math.sin(nu * th + ph2 + 0.9 * math.sin(2 * th + ph3) + 0.6 * t) if ua else 0.0
        for c, w, a, sl, kt in ridges:
            if kt is None:
                cc = c + sl * (1.0 - t)
            else:
                cc = c + math.atan2(math.sin(kt - c), math.cos(kt - c)) * (1.0 - t) ** 1.5
            d = math.atan2(math.sin(th - cc), math.cos(th - cc))
            f += a * (math.exp(-(d / w) ** 2) - trough * math.exp(-(d / (2.6 * w)) ** 2))
        return f
    bottom = []; top = []
    for j, ring in enumerate(rings):
        tr = j / (nr - 1)
        t = max(0.0, (tr - t0) / max(1e-6, 1.0 - t0))
        k_ = top_k + (1.0 - top_k) * t ** 0.5 if tr >= t0 else top_k * (1.0 - (t0 - tr) / max(t0, 1e-6)) ** 0.5
        for v in ring:
            x, y = v.co.x - cx, v.co.y - cy
            r = math.hypot(x, y)
            if r < 1e-6:
                continue
            th = math.atan2(y, x)
            f = field(th, t) * k_ * s
            g = 1.0 + flare * t * t
            v.co.x = cx + x * g + x / r * f
            v.co.y = cy + y * g + y / r * f
            if tr > 0.72:
                u = (tr - 0.72) / 0.28
                df = math.atan2(math.sin(th - front), math.cos(th - front))
                dz = -hem_dip * s * math.exp(-(df / 0.85) ** 2)
                dz += swag * s * (math.sin(5 * th + ph) + 0.5 * math.sin(11 * th + 2 * ph))
                dz -= hem_lift * max(0.0, f)
                if zmap is not None:
                    dz += zmap(th) * s
                v.co.z += dz * u * u
        if j == nr - 1:
            bottom = [v.co.copy() for v in ring]
        if j == 0:
            top = [v.co.copy() for v in ring]
    for pts, rr in ((bottom, roll_hem), (top, roll_top)):
        if rr and len(pts) > 3:
            out = []
            for c in pts:
                x, y = c.x - cx, c.y - cy
                r = max(math.hypot(x, y), 1e-6)
                out.append((c.x + x / r * rr * s * 0.6, c.y + y / r * rr * s * 0.6, c.z + (rr * s * 0.3 if pts is bottom else -rr * s * 0.3)))
            if closed:
                out.append(out[0])
            _ptube(bm, out, [rr * s] * len(out), 4)


def _mantle_end_bm(s, rnd, fw=1.0, hipw=1.0, ease=0.034):
    """Pass 6 himation end thrown over the left shoulder (+X): an open shell laid OVER the wrapped mantle
    round the left arm and side (it follows the body radius + the wrap's ease and arm bulge + 1.2 cm),
    130 deg wide at the shoulder narrowing to 80 deg at the hem, curving in over the shoulder top,
    hanging to ~0.6*s with longer zigzag corners front and back, with 3-4 deep vertical folds
    (0.004 -> 0.03*s) that widen toward the hem (port of scene 07's _zeus_himation). Returns a bmesh."""
    bm = bmesh.new()
    nu, nv = 17, 15
    ph = rnd.uniform(0, 6.3)
    nf = rnd.choice((3, 3.5, 4))
    rows = []
    for j in range(nv):
        v = j / (nv - 1)
        span = math.radians(65) * (1.0 - 0.38 * v)
        row = []
        for i in range(nu):
            u = i / (nu - 1)
            a = (u - 0.5) * 2 * span
            top = 1.48 - 0.2 * abs(2 * u - 1) ** 1.5
            bot = 0.62 - 0.14 * abs(2 * u - 1) ** 2 + 0.025 * math.sin(7 * u + ph)
            z = top - (top - bot) * v
            rx, ry = _body_r(min(z, 1.43), fw, hipw)
            c = max(0.0, math.cos(a))
            k = smoothstep(0.95, 1.2, z) * (1.0 - smoothstep(1.4, 1.47, z))
            rx += ease + 0.085 * c * c * k + 0.012 + 0.07 * v * v * 0.3
            ry += ease + 0.02 * c * k + 0.012
            fold = abs(math.sin(math.pi * nf * u + 0.3 * math.sin(ph + 3 * u))) ** 0.7 * (0.004 + 0.03 * v ** 0.8)
            fold -= 0.008 * v
            row.append(bm.verts.new(((rx + fold) * math.cos(a) * s, (ry + fold) * math.sin(a) * s, z * s)))
        rows.append(row)
    # over the shoulder: pull the top row in and up onto the shoulder
    for vtx in rows[0]:
        vtx.co.x *= 0.86; vtx.co.z += 0.012 * s
    for j in range(nv - 1):
        for i in range(nu - 1):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _interp_profile(profile, dz):
    """Insert rings into a shell profile [(z, rx, ry[, yo])] so no gap exceeds dz (unscaled z)."""
    out = []
    for a, b in zip(profile, profile[1:]):
        a4 = tuple(a) + (0.0,) * (4 - len(a)); b4 = tuple(b) + (0.0,) * (4 - len(b))
        n = max(1, int(math.ceil(abs(a4[0] - b4[0]) / dz)))
        for i in range(n):
            t = i / n
            out.append(tuple(a4[k] * (1 - t) + b4[k] * t for k in range(4)))
    last = tuple(profile[-1]) + (0.0,) * (4 - len(profile[-1]))
    out.append(last)
    return out



def make_person(name, height=1.68, skin='#8D5A3B', garment='kilt', cloth='#EDE8DA', cloth2=None,
                hair='#1A1410', headgear=None, headgear_color=None, female=False, mats_cache=None,
                collection=None, beard=None, seed=0, cloak_color=None, collar_color=None, belt_color=None,
                hair_style=None, sandals=False, pose=None, hands=True, head_shawl=None,
                shawl_color=None, fringe_color=None, sandal_color='#3A2A1C', helmet_style=None,
                stance='auto', drape=True):
    """Articulated figure (front = -Y). Returns a root empty; children: body meshes and limb pivots.

    Hierarchy: root -> hip pivots (name_hipPL/R; thigh) -> knee pivots (name_kneeL/R; shin, foot, sandal)
               root -> shoulder pivots (name_shPL/R; upper arm) -> elbow pivots (name_elbowL/R; forearm,
               mitten hand name_handL/R, hand socket empty name_hand_socketL/R).
    root['limbs'] = [hipL, hipR, shL, shR] pivot names (unchanged order); root['knees'], root['elbows'],
    root['sockets'] hold the new pivot names. 'L' = -X (see the note above GARMENTS).

    garment: kilt | loincloth | long_kilt | sheath | chiton | tunic | himation | robe |
             exomis (Greek labourer's tunic pinned on the left shoulder; right shoulder and chest bare) |
             babylonian (long fringed robe with short sleeves, wrapped fringed shawl, belt;
                         shawl_color / fringe_color / belt_color customise it)
    cloth2 / cloak_color (or garment='himation'): a mantle wrapped diagonally over the left shoulder,
             under the right arm, round the hips to the calves.
    headgear: None | cap | petasos (low crown + wide brim) | pilos (felt cone) | kausia (Macedonian
              flat beret) | tiara_persian (tall soft cap with lappets) | babylonian_king (tall tapering
              cap, dome top, back ribbons) | fillet (headband) | wig | helmet |
              polos (tall cylindrical crown: for GODDESSES / cult images, not priests)
    helmet_style (headgear='helmet'): 'conical' (Assyrian / Neo-Babylonian pointed bronze helmet: base
              z 1.60*s, r 0.118*s, 0.21*s high, slightly ogival, 0.012*s brow rim; the hair is trimmed to
              its nape curls) | 'bowl' (round bowl, the old helmet; Greek). Default: 'conical' for
              curled_babylonian hair or the babylonian garment, else 'bowl'. Without headgear_color the
              helmet is bronze (#8C6A3A, metallic).
    head_shawl: colour -> open head-shawl over crown and back, falling to the shoulders, face open.
    hair_style: None (default dome; women get a back mass) | shaved | cropped | long |
                curled_babylonian (shoulder length, curled ends; men also get a long square beard
                unless beard=False) | greek_short (short curls; beard=True adds a curly beard)
    sandals: True -> dark 1 cm sole with ankle strap ring.
    hands: True / 'mitten' (default: closed mitten, palm to the thigh) | 'open' (flat hand, fingers
           and thumb) | 'point' (fist with the index extended) | False. Gesture poses switch the
           active hand by themselves (set_hand(root, side, shape) to do it by hand).
    Long garments (hem below 0.3*s: chiton, himation, robe, babylonian, long_kilt, sheath) record
    root['hem'] / root['skirts']; walk() then shortens the stride and hooks the lower skirt to the
    knees so legs do not poke through the cloth.
    Waist: root['waist'] (W.waist(root)) is an empty at WAIST_Z*s carrying the shoulder pivots and the
    head; set_lean(root, deg, stance) bends the figure there with the legs planted.
    pose: None/'arms_down' | 'arm_forward' | 'hand_on_hip' | 'raised' | 'greet' (static pose, set
          before bake_person, using the 'L' arm = anatomical right; set_pose(root, pose, side) for the
          other arm; walk() replaces these arm poses with its swing).
    stance (pass 6): 'auto' (default) = a seeded REST_STANCE_FRAC (50 %) of figures get the 'rest'
          contrapposto (set_stance), the rest stand 'square'. It is applied lazily (bake_person,
          person_instance, render_shot) and only if the figure is still idle: walk(), set_lean(),
          set_stance(), hold(stance=...) or scene-animated / scene-posed hips or knees cancel it.
          'rest' / 'square' / 'brace' / 'stride' apply that stance now; None = square, no automatic stance.
    drape (pass 6): True (default) gives long garments (chiton, himation, robe, babylonian, long_kilt,
          sheath, the cloth2 mantle) fold ridges, belt-pulled diagonal folds, a curved hem with a front
          dip and swags, and a rolled edge (see _drape_rings); the cloth2 mantle becomes a himation
          shell falling over the left shoulder and arm. False = the r5 garments.
    """
    rnd = random.Random(seed)
    s = height / 1.7
    mc = mats_cache if mats_cache is not None else {}
    def M(key, col, rough=0.8, **kw):
        k = (key, col)
        if k not in mc:
            mc[k] = mat('%s_%s' % (key, col), col, rough=rough, **kw)
        return mc[k]
    m_skin = M('skin', skin, 0.5, sss=0.2, sss_radius=(0.6, 0.25, 0.15), spec=0.35)
    m_cloth = M('cloth', cloth, 0.92, var=0.07, var_scale=25, translucent=0.08, cavity=CLOTH_CAVITY)
    m_hair = M('hair', hair, 0.55, bump=0.3, bump_scale=200)
    root = bpy.data.objects.new(name, None); link(root, collection)
    root['s'] = s
    parts = []
    fw = 0.86 if female else 1.0           # shoulder-width factor
    hipw = 1.08 if female else 1.0
    if hair_style is None and garment == 'babylonian':
        hair_style = 'curled_babylonian'
    def add(bm, mt, suffix, smooth=True, parent=None):
        o = bm_to_obj(name + suffix, bm, mt, collection, smooth=smooth)
        o.parent = parent or root; parts.append(o)
        return o
    # --- torso graph (skin modifier, branching) ---
    # r5 body: the neck base sits at 1.46, the trapezius slopes from it to the acromion (1.40) through
    # trap nodes, the neck is thicker (~0.048 visible), the chest a little wider at the lats (no gap to
    # the arm), and the jaw is widened below (jaw angle) after the skin is applied.
    J = {
        'pelvis': (0, 0, 0.93), 'waist': (0, 0.005, 1.08), 'chest': (0, 0.0, 1.27), 'neckb': (0, 0.014, 1.455),
        'neck': (0, 0.02, 1.51), 'head': (0, 0.0, 1.6), 'crown': (0, 0.01, 1.68), 'chin': (0, -0.05, 1.53),
        'trapL': (-0.095 * fw, 0.016, 1.445), 'trapR': (0.095 * fw, 0.016, 1.445),
        'shL': (-0.17 * fw, 0.012, 1.405), 'shR': (0.17 * fw, 0.012, 1.405),
        'hipL': (-0.085 * hipw, 0, 0.9), 'hipR': (0.085 * hipw, 0, 0.9),
    }
    R = {
        'pelvis': (0.13 * hipw, 0.095), 'waist': (0.115 * (1.0 if not female else 0.92), 0.085),
        'chest': (0.15 * fw, 0.105), 'neckb': (0.072, 0.066), 'neck': (0.056, 0.054), 'head': (0.085, 0.1),
        'crown': (0.075, 0.085), 'chin': (0.045, 0.04), 'trapL': (0.058, 0.052), 'trapR': (0.058, 0.052),
        'shL': (0.058, 0.058), 'shR': (0.058, 0.058), 'hipL': (0.08, 0.08), 'hipR': (0.08, 0.08),
    }
    keys = list(J.keys())
    E = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'neckb'), ('neckb', 'neck'), ('neck', 'head'),
         ('head', 'crown'), ('head', 'chin'), ('neckb', 'trapL'), ('neckb', 'trapR'), ('trapL', 'shL'),
         ('trapR', 'shR'), ('pelvis', 'hipL'), ('pelvis', 'hipR')]
    verts = [tuple(c * s for c in J[k]) for k in keys]
    edges = [(keys.index(a), keys.index(b)) for a, b in E]
    radii = [(R[k][0] * s, R[k][1] * s) for k in keys]
    torso = _skin_obj(name + '_torso', verts, edges, radii, m_skin, 1, collection)
    apply_modifiers(torso)
    _jaw_and_neck(torso, s)
    torso.parent = root; parts.append(torso)
    # ears: small flattened ellipsoids at the sides of the head, a little behind its centre
    bme = bmesh.new()
    for side in (-1, 1):
        _ell(bme, (side * 0.067 * s, 0.016 * s, 1.588 * s), (0.011 * s, 0.019 * s, 0.028 * s), 8,
             Matrix.Rotation(side * 0.35, 4, 'Z'))
    add(bme, m_skin, '_ears')
    # nose (tiny wedge) for facial readability in close shots
    bmn = bmesh.new()
    bmesh.ops.create_cone(bmn, segments=4, radius1=0.016 * s, radius2=0.004 * s, depth=0.04 * s,
                          matrix=Matrix.Translation((0, -0.098 * s, 1.595 * s)) @ Matrix.Rotation(math.radians(80), 4, 'X'))
    add(bmn, m_skin, '_nose')
    # --- hair ---
    hs = hair_style
    if headgear == 'helmet' and helmet_style is None:
        helmet_style = 'conical' if (hs == 'curled_babylonian' or garment == 'babylonian') else 'bowl'
    helm_conical = headgear == 'helmet' and helmet_style == 'conical'
    bmh = bmesh.new()
    def dome(scl=1.0, dz=0.0):   # trimmed in front of the face below HAIRLINE_Z (see below)
        bmesh.ops.create_uvsphere(bmh, u_segments=14, v_segments=8, radius=0.098 * s * scl,
                                  matrix=Matrix.Translation((0, 0.014 * s, (1.632 + dz) * s)) @ Matrix.Diagonal((0.98, 1.08, 0.9, 1)))
    if hs is None:
        dome()
        if female:
            bmesh.ops.create_uvsphere(bmh, u_segments=10, v_segments=6, radius=0.085 * s,
                                      matrix=Matrix.Translation((0, 0.06 * s, 1.5 * s)) @ Matrix.Diagonal((1.15, 0.7, 1.7, 1)))
    elif hs == 'cropped':
        dome(0.95, 0.01)
    elif hs == 'long':
        dome()
        _ell(bmh, (0, 0.062 * s, 1.47 * s), (0.1 * s, 0.062 * s, 0.2 * s), 12)
        for side in (-1, 1):   # locks falling in front of the shoulders
            _ell(bmh, (side * 0.085 * s, 0.03 * s, 1.47 * s), (0.03 * s, 0.04 * s, 0.13 * s), 8)
    elif hs == 'curled_babylonian' and helm_conical:
        # under the conical helmet only the curled ends show: a short back mass and the nape rows
        _ell(bmh, (0, 0.05 * s, 1.5 * s), (0.098 * s, 0.075 * s, 0.085 * s), 12)
        for row, (zz, n_, rr) in enumerate(((1.43, 9, 0.083), (1.47, 8, 0.088))):
            for k in range(n_):
                a = math.pi * (0.1 + 0.8 * (k + 0.5 * row) / (n_ - 1 + 0.5 * row))
                ca, sa = math.cos(a), math.sin(a)
                _ell(bmh, (rr * ca * s, (0.05 + 0.07 * sa) * s, zz * s), (0.034 * s, 0.02 * s, 0.03 * s), 8,
                     Matrix.Rotation(math.atan2(-ca, sa), 4, 'Z'))
    elif hs == 'curled_babylonian':
        dome()
        _ell(bmh, (0, 0.045 * s, 1.5 * s), (0.105 * s, 0.085 * s, 0.115 * s), 12)
        # curled ends along the nape: two staggered rows of flattened curls overlapping the hair mass
        # (not a detached bead collar), plus a ridge of small bumps across the back mass
        for row, (zz, n_, rr) in enumerate(((1.40, 9, 0.085), (1.44, 8, 0.088))):
            for k in range(n_):
                a = math.pi * (0.1 + 0.8 * (k + 0.5 * row) / (n_ - 1 + 0.5 * row))
                ca, sa = math.cos(a), math.sin(a)
                _ell(bmh, (rr * ca * s, (0.045 + 0.075 * sa) * s, zz * s), (0.035 * s, 0.02 * s, 0.03 * s), 8,
                     Matrix.Rotation(math.atan2(-ca, sa), 4, 'Z'))
        hr = random.Random(seed * 7 + 11)            # own stream: garment folds keep their random sequence
        for j in range(6):
            zz0 = 1.45 + 0.027 * j
            for k in range(12):
                zz = zz0 + hr.uniform(-0.008, 0.008)
                f_ = math.sqrt(max(0.0, 1.0 - ((zz - 1.5) / 0.115) ** 2))
                a = math.pi * (0.2 + 0.6 * (k + 0.5 * (j % 2) + hr.uniform(-0.25, 0.25)) / 12)
                rr_ = hr.uniform(0.008, 0.011)
                _ell(bmh, ((0.103 * f_ - 0.004) * math.cos(a) * s, (0.045 + (0.083 * f_ - 0.004) * math.sin(a)) * s, zz * s),
                     (rr_ * s, rr_ * 0.8 * s, rr_ * 1.2 * s), 6)
    elif hs == 'greek_short':
        dome(0.97, 0.005)
        for row, el in enumerate((0.15, 0.55, 0.95)[:1 if headgear in ('petasos', 'pilos', 'kausia', 'helmet', 'cap',
                                                                       'tiara_persian', 'babylonian_king', 'wig', 'polos') else 3]):
            n = (32, 26, 14)[row]
            hr = random.Random(seed * 7 + 3 + row)    # own stream: garment folds keep their random sequence
            for k in range(n):
                az = 2 * math.pi * (k + 0.5 * row + hr.uniform(-0.3, 0.3)) / n
                if row == 0 and math.cos(az) > 0.45:        # keep the forehead clear
                    continue
                # small tight curls sunk 0.01*s into the dome: textured hair, not a bowl of grapes
                e_ = el + hr.uniform(-0.12, 0.12)
                c = ((0.096 - 0.01) * math.cos(e_) * math.sin(az) * s,
                     (0.014 - (0.106 - 0.01) * math.cos(e_) * math.cos(az)) * s,
                     (1.632 + 0.005 + (0.088 - 0.01) * math.sin(e_)) * s)
                _ell(bmh, c, (0.015 * s * hr.uniform(0.85, 1.15),) * 3, 6)
    elif hs != 'shaved':
        raise ValueError('unknown hair_style %r' % hs)
    if len(bmh.verts):
        # the dome (r 0.098*s round the head) reaches down over the face: below the hairline
        # (HAIRLINE_Z) in front of the head, pull the hair inside the skull (to 0.07*s from the head
        # centre) so the forehead, eyes and cheeks show and the cap ends cleanly at the hairline
        hc = Vector((0.0, 0.02 * s, 1.615 * s))
        for v in bmh.verts:
            c = v.co
            if c.y >= 0.0 or abs(c.x) > 0.085 * s:
                continue
            ramp = min(1.0, max(0.0, (HAIRLINE_Z * s - c.z) / (0.025 * s)))      # 0 at the hairline
            ramp *= min(1.0, -c.y / (0.03 * s))                                # fade toward the temples
            if ramp <= 0.0:
                continue
            d = c - hc
            if d.length > 0.07 * s:
                v.co = c.lerp(hc + d.normalized() * 0.07 * s, ramp)
    if len(bmh.verts):
        add(bmh, m_hair, '_hair')
    else:
        bmh.free()
    want_beard = beard if beard is not None else False
    if hs == 'curled_babylonian' and not female and beard is not False:
        bmb = bmesh.new()                                   # long square beard with curled rows
        _ell(bmb, (0, -0.07 * s, 1.45 * s), (0.068 * s, 0.045 * s, 0.11 * s), 12)
        for r_, zz in ((0, 1.37), (1, 1.41)):
            for k in range(4 - r_):
                _ell(bmb, ((-0.054 + 0.036 * k + 0.018 * r_) * s, (-0.085 + 0.01 * r_) * s, zz * s), (0.021 * s,) * 3, 8)
        add(bmb, m_hair, '_beard')
    elif want_beard:
        bmb = bmesh.new()
        bmesh.ops.create_uvsphere(bmb, u_segments=10, v_segments=6, radius=0.06 * s,
                                  matrix=Matrix.Translation((0, -0.05 * s, 1.52 * s)) @ Matrix.Diagonal((1.05, 0.75, 1.25, 1)))
        if hs == 'greek_short':
            for k in range(7):
                a = math.pi * (0.1 + 0.8 * k / 6)
                _ell(bmb, (0.058 * math.cos(a) * s, (-0.045 - 0.03 * math.sin(a)) * s, (1.49 + 0.02 * abs(math.cos(a))) * s),
                     (0.02 * s,) * 3, 6)
        add(bmb, m_hair, '_beard')
    # --- headgear ---
    if headgear:
        if headgear == 'helmet' and headgear_color is None:
            hc = M('hg', '#8C6A3A', 0.35, metal=1.0)
        else:
            hc = M('hg', headgear_color or (hair if headgear == 'wig' else cloth), 0.75)
        bmg = bmesh.new()
        hz = 1.6 * s
        if headgear == 'cap':
            bmesh.ops.create_cone(bmg, segments=14, radius1=0.103 * s, radius2=0.09 * s, depth=0.08 * s,
                                  matrix=Matrix.Translation((0, 0.01 * s, hz + 0.07 * s)), cap_ends=True)
        elif headgear == 'polos':      # goddess's crown (Artemis Ephesia, Hera): not for priests or elites
            bmesh.ops.create_cone(bmg, segments=14, radius1=0.102 * s, radius2=0.11 * s, depth=0.15 * s,
                                  matrix=Matrix.Translation((0, 0.01 * s, hz + 0.1 * s)), cap_ends=True)
        elif headgear == 'fillet':
            bmesh.ops.create_cone(bmg, segments=16, radius1=0.104 * s, radius2=0.104 * s, depth=0.02 * s,
                                  matrix=Matrix.Translation((0, 0.012 * s, hz + 0.04 * s)), cap_ends=False)
        elif headgear == 'petasos':    # low rounded crown + wide flat, slightly drooping brim
            zb = hz + 0.078 * s
            _ell(bmg, (0, 0.012 * s, zb), (0.1 * s, 0.108 * s, 0.062 * s), 16)
            bmesh.ops.create_cone(bmg, segments=24, radius1=0.205 * s, radius2=0.095 * s, depth=0.018 * s,
                                  matrix=Matrix.Translation((0, 0.012 * s, zb - 0.004 * s)), cap_ends=True)
        elif headgear == 'pilos':      # Greek felt cone
            bmesh.ops.create_cone(bmg, segments=16, radius1=0.103 * s, radius2=0.03 * s, depth=0.2 * s,
                                  matrix=Matrix.Translation((0, 0.012 * s, hz + 0.165 * s)), cap_ends=True)
            _ell(bmg, (0, 0.012 * s, hz + 0.265 * s), (0.032 * s, 0.032 * s, 0.022 * s), 8)
        elif headgear == 'kausia':     # Macedonian flat beret: head band + broad flat top
            bmesh.ops.create_cone(bmg, segments=18, radius1=0.103 * s, radius2=0.106 * s, depth=0.045 * s,
                                  matrix=Matrix.Translation((0, 0.012 * s, hz + 0.075 * s)), cap_ends=True)
            _ell(bmg, (0, 0.016 * s, hz + 0.11 * s), (0.145 * s, 0.15 * s, 0.042 * s), 18)
        elif headgear == 'tiara_persian':   # tall soft cap, tip bent forward, cheek and neck lappets
            rings = []
            prof = [(0.06, 0.106, 0.0), (0.14, 0.104, 0.0), (0.22, 0.098, -0.008), (0.28, 0.086, -0.025),
                    (0.32, 0.066, -0.045), (0.345, 0.04, -0.062), (0.355, 0.012, -0.072)]
            for zz, rr, yy in prof:
                rings.append([bmg.verts.new((rr * math.cos(2 * math.pi * k / 16) * s,
                                             (0.012 + yy + rr * 1.05 * math.sin(2 * math.pi * k / 16)) * s, hz + zz * s))
                              for k in range(16)])
            for a, b in zip(rings, rings[1:]):
                for k in range(16):
                    bmg.faces.new((a[k], a[(k + 1) % 16], b[(k + 1) % 16], b[k]))
            bmg.faces.new(list(reversed(rings[-1])))
            for side in (-1, 1):
                bmesh.ops.create_cube(bmg, size=1, matrix=Matrix.Translation((side * 0.1 * s, -0.005 * s, hz - 0.03 * s)) @
                                      Matrix.Diagonal((0.014 * s, 0.06 * s, 0.2 * s, 1)))
            bmesh.ops.create_cube(bmg, size=1, matrix=Matrix.Translation((0, 0.105 * s, hz - 0.06 * s)) @
                                  Matrix.Rotation(-0.12, 4, 'X') @ Matrix.Diagonal((0.15 * s, 0.014 * s, 0.22 * s, 1)))
        elif headgear == 'babylonian_king':  # Nabonidus stelae: tall tapering cap, dome top, back ribbons
            bmesh.ops.create_cone(bmg, segments=18, radius1=0.106 * s, radius2=0.086 * s, depth=0.22 * s,
                                  matrix=Matrix.Translation((0, 0.012 * s, hz + 0.17 * s)), cap_ends=True)
            _ell(bmg, (0, 0.012 * s, hz + 0.28 * s), (0.086 * s, 0.086 * s, 0.05 * s), 16)
            bmesh.ops.create_cone(bmg, segments=18, radius1=0.11 * s, radius2=0.11 * s, depth=0.025 * s,
                                  matrix=Matrix.Translation((0, 0.012 * s, hz + 0.075 * s)), cap_ends=True)
            for side in (-1, 1):
                bmesh.ops.create_cube(bmg, size=1, matrix=Matrix.Translation((side * 0.022 * s, 0.128 * s, hz - 0.12 * s)) @
                                      Matrix.Rotation(-0.06, 4, 'X') @ Matrix.Diagonal((0.032 * s, 0.008 * s, 0.4 * s, 1)))
        elif headgear == 'wig':   # Egyptian short wig: slightly bouffant, covers ears
            bmesh.ops.create_uvsphere(bmg, u_segments=14, v_segments=8, radius=0.112 * s,
                                      matrix=Matrix.Translation((0, 0.025 * s, hz + 0.02 * s)) @ Matrix.Diagonal((1.08, 1.05, 1.0, 1)))
        elif headgear == 'helmet' and helmet_style == 'conical':
            # pointed bronze helmet sitting ON the hair: base 1.60*s, r 0.118*s, 0.21*s high, ogival
            prof = [(0.0, 0.118), (0.05, 0.113), (0.1, 0.098), (0.14, 0.076), (0.175, 0.048), (0.2, 0.018), (0.21, 0.0)]
            rings = []
            for zz, rr in prof:
                rings.append([bmg.verts.new((rr * math.cos(2 * math.pi * k / 18) * s,
                                             (0.012 + rr * 1.04 * math.sin(2 * math.pi * k / 18)) * s, (1.6 + zz) * s))
                              for k in range(18)])
            for a, b in zip(rings, rings[1:]):
                for k in range(18):
                    bmg.faces.new((a[k], a[(k + 1) % 18], b[(k + 1) % 18], b[k]))
            bmesh.ops.remove_doubles(bmg, verts=bmg.verts, dist=1e-6)
            bmg.faces.new(list(reversed(rings[0])))
            # brow rim band
            bmesh.ops.create_cone(bmg, segments=18, radius1=0.123 * s, radius2=0.121 * s, depth=0.012 * s,
                                  matrix=Matrix.Translation((0, 0.012 * s, 1.606 * s)) @ Matrix.Diagonal((1, 1.04, 1, 1)),
                                  cap_ends=False)
        elif headgear == 'helmet':
            bmesh.ops.create_uvsphere(bmg, u_segments=14, v_segments=8, radius=0.108 * s,
                                      matrix=Matrix.Translation((0, 0.01 * s, hz + 0.04 * s)) @ Matrix.Diagonal((1, 1.05, 1.15, 1)))
        else:
            raise ValueError('unknown headgear %r' % headgear)
        add(bmg, hc, '_hg')
    if collar_color:
        cc = M('collar', collar_color, 0.35, spec=0.6, var=0.2, var_scale=200)
        bmc = bmesh.new()
        bmesh.ops.create_cone(bmc, segments=20, radius1=0.17 * fw * s, radius2=0.06 * s, depth=0.07 * s,
                              matrix=Matrix.Translation((0, 0.0, 1.42 * s)), cap_ends=False)
        add(bmc, cc, '_collar')

    def shell(profile, mt, wob=0.03, rot=(0, 0, 0), dr=None):
        """profile: list of (z, rx, ry, y_offset) from top to bottom; open tube with slight folds.
        dr: pass-6 drape kwargs for _drape_rings (+ 'belt': unscaled z where the folds start)."""
        bmg = bmesh.new()
        segs = 20
        rings = []
        ph = rnd.random() * 6
        if dr is not None:
            profile = _interp_profile(profile, DRAPE_RING_DZ)
            segs = DRAPE_SEGS
            wob *= 0.4
        for j, pr in enumerate(profile):
            zz, rx, ry = pr[0] * s, pr[1] * s, pr[2] * s
            yo = (pr[3] if len(pr) > 3 else 0) * s
            t = j / max(1, len(profile) - 1)
            ring = []
            for k in range(segs):
                th = 2 * math.pi * k / segs
                fold = 1 + wob * t * math.sin(th * 7 + ph) + 0.5 * wob * t * math.sin(th * 13 + ph * 2)
                ring.append(bmg.verts.new((math.cos(th) * rx * fold, math.sin(th) * ry * fold + yo, zz)))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for k in range(segs):
                bmg.faces.new((rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k]))
        if dr is not None:
            dr = dict(dr)
            belt = dr.pop('belt', None)
            t0 = 0.0
            if belt is not None:
                zs = [pr[0] for pr in profile]
                j0 = next((j for j, z in enumerate(zs) if z <= belt), 0)
                t0 = j0 / max(1, len(zs) - 1)
            _drape_rings(bmg, rings, s, random.Random(seed * 31 + len(parts)), t0=t0,
                         centre=(0.0, (profile[-1][3] if len(profile[-1]) > 3 else 0.0) * s), **dr)
        o = bm_to_obj(name + '_g', bmg, mt, collection, smooth=True)
        if dr is not None:
            o['tk_drape'] = 1
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.008
        o.rotation_euler = rot
        o.parent = root; parts.append(o)
        return o

    def wrap(top, bot, nr, mt, ease=0.012, wob=0.03, extra=None, skip=None, segs=28, thick=0.008, suffix='_g',
             post=None):
        """Profile-ring garment whose ring heights vary with theta (cos(theta)=+1 at +X = figure's left).
        top/bot: theta -> unscaled z of the upper/lower edge; rings interpolate between them and hug
        the body radius at each vertex height. extra(theta, z) -> (drx, dry); skip(theta, z) -> drop face."""
        bmg = bmesh.new(); rings = []
        ph = rnd.random() * 6
        for j in range(nr):
            t = j / (nr - 1); ring = []
            for k in range(segs):
                th = 2 * math.pi * k / segs
                z = top(th) * (1 - t) + bot(th) * t
                rx, ry = _body_r(z, fw, hipw)
                rx += ease; ry += ease
                if extra:
                    dx, dy = extra(th, z); rx += dx; ry += dy
                fold = 1 + wob * t * math.sin(th * 7 + ph) + 0.5 * wob * t * math.sin(th * 13 + ph * 2)
                ring.append(bmg.verts.new((math.cos(th) * rx * fold * s, math.sin(th) * ry * fold * s, z * s)))
            rings.append(ring)
        for i in range(nr - 1):
            for k in range(segs):
                q = (rings[i][k], rings[i][(k + 1) % segs], rings[i + 1][(k + 1) % segs], rings[i + 1][k])
                if skip:
                    thm = 2 * math.pi * (k + 0.5) / segs
                    zm = sum(v.co.z for v in q) / 4 / s
                    if skip(thm, zm):
                        continue
                bmg.faces.new(q)
        if post is not None:
            post(bmg, rings)
        o = add(bmg, mt, suffix)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = thick * s
        return o

    def fringe_ring(bm, pts, length, w=0.012):
        for c, th in pts:
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(Vector(c) * s) @ Matrix.Rotation(th, 4, 'Z') @
                                  Matrix.Diagonal((w * s, 0.01 * s, length * s, 1)))

    skirts = []; hem = 9.0
    sw = 0.2 * fw
    full_top = [(1.47, 0.08, 0.075), (1.43, sw, 0.11), (1.3, 0.16 * fw + 0.01, 0.115), (1.08, 0.135, 0.1)]
    if garment == 'kilt':          # Egyptian shendyt: waist to knee, slight front flare
        shell([(1.06, 0.125, 0.095), (0.95, 0.15, 0.115, -0.005), (0.78, 0.17, 0.14, -0.02), (0.6, 0.18, 0.15, -0.03)], m_cloth)
    elif garment == 'loincloth':
        shell([(1.0, 0.13, 0.1), (0.9, 0.14, 0.105), (0.82, 0.13, 0.1)], m_cloth)
    elif garment == 'long_kilt':
        skirts.append(shell([(1.1, 0.125, 0.095), (0.95, 0.155, 0.12), (0.6, 0.175, 0.145, -0.02), (0.22, 0.19, 0.16, -0.03)],
                            m_cloth, dr=dict(belt=1.0, n_ridges=(5, 7), diag=1, hem_dip=0.015, swag=0.008,
                                             roll_hem=0.005) if drape else None).name)
        hem = 0.22
    elif garment == 'sheath':      # Egyptian women's sheath dress with straps
        skirts.append(shell([(1.36, 0.135, 0.105), (1.25, 0.14, 0.11), (1.08, 0.12, 0.095), (0.92, 0.15 * hipw, 0.11),
                             (0.5, 0.15, 0.12), (0.1, 0.15, 0.12)], m_cloth, wob=0.015,
                            dr=dict(belt=0.92, depth=(0.006, 0.013), n_ridges=(3, 5), diag=0, hem_dip=0.01, swag=0.006,
                                    roll_hem=0.004) if drape else None).name)
        hem = 0.1
    elif garment == 'exomis':
        # pinned on the left shoulder (+X); the top edge runs diagonally under the right arm (-X),
        # leaving the right shoulder and that side of the chest bare. Belted, knee length.
        def ex_extra(th, z):
            c = (1.0 - smoothstep(0.2, 0.75, math.cos(th))) * smoothstep(1.0, 1.2, z)   # hug the chest, not the +X shoulder
            return -0.035 * c, -0.014 * c
        if drape:          # pass 7: folds below the belt (x0.4 above it), curved hem
            def ex_post(bmg, rings):
                _drape_rings(bmg, rings, s, random.Random(seed * 43 + 11), t0=0.32, top_k=0.4,
                             depth=(0.8 * DRAPE_DEPTH[0], 0.8 * DRAPE_DEPTH[1]), diag=2, hem_dip=0.02,
                             swag=0.012, flare=0.04, roll_hem=0.005)
            ex = wrap(lambda th: 1.32 + 0.13 * math.cos(th), lambda th: 0.56, 16, m_cloth, ease=0.016, wob=0.015,
                      extra=ex_extra, segs=DRAPE_SEGS, post=ex_post)
            ex['tk_drape'] = 1
        else:
            wrap(lambda th: 1.32 + 0.13 * math.cos(th), lambda th: 0.56, 8, m_cloth, ease=0.014, wob=0.04, extra=ex_extra)
        bmp = bmesh.new()
        _ell(bmp, (0.12 * fw * s, -0.07 * s, 1.43 * s), (0.016 * s,) * 3, 8)
        add(bmp, M('pin', '#8A6A3A', 0.35, metal=0.8), '_pin')
        bc = M('belt', belt_color or '#6A4E34', 0.6)
        br = 0.012 if drape else 0.0          # pass 7: the belt sits over the folds
        shell([(1.1, 0.158 + br, 0.122 + br), (1.06, 0.158 + br, 0.122 + br)], bc, wob=0.0)
    elif garment in ('chiton', 'tunic', 'himation', 'robe', 'babylonian'):
        bot = {'chiton': 0.08, 'tunic': 0.55, 'himation': 0.08, 'robe': 0.06, 'babylonian': 0.05}[garment]
        prof = full_top + [(0.93, 0.155 * hipw, 0.115), (0.6, 0.18, 0.14)]
        if bot < 0.55:
            prof += [(0.3, 0.205, 0.165), (bot, 0.24, 0.19)]     # wider hem: room for the stride
        else:
            prof[-1] = (0.55, 0.18, 0.14)
        dr_ = None
        if drape:
            dr_ = dict(belt=1.08, diag=1 if garment == 'babylonian' else 2,
                       hem_dip=0.02 if garment == 'tunic' else 0.03,
                       depth=(0.8 * DRAPE_DEPTH[0], 0.8 * DRAPE_DEPTH[1]) if garment == 'tunic' else DRAPE_DEPTH,
                       flare=0.04, top_k=0.4 if garment == 'tunic' else 0.3)
        skirts.append(shell(prof, m_cloth, dr=dr_).name)
        hem = min(hem, bot)
        if garment == 'babylonian':
            shc = shawl_color or ('#8E2F25' if cloth.upper() == '#C79A3A' else '#C79A3A')
            frc = fringe_color or '#C79A3A'
            m_sh = M('shawl', shc, 0.88, var=0.08, var_scale=25)
            m_fr = M('fringe', frc, 0.6)
            # wide flat shawl wound diagonally from the left shoulder (+X) to the right hip (-X)
            wrap(lambda th: 1.33 + 0.15 * math.cos(th), lambda th: 1.13 + 0.15 * math.cos(th), 4, m_sh,
                 ease=0.03, wob=0.02, thick=0.012, suffix='_shawl')
            bmf = bmesh.new()
            pts = []
            for k in range(56):
                th = 2 * math.pi * k / 56
                z = 1.13 + 0.15 * math.cos(th) - 0.028
                rx, ry = _body_r(z + 0.035, fw, hipw)
                pts.append(((math.cos(th) * (rx + 0.04), math.sin(th) * (ry + 0.04), z), th))
            fringe_ring(bmf, pts, 0.05, 0.008)
            pts = []
            for k in range(64):
                th = 2 * math.pi * k / 64
                pts.append(((0.226 * math.cos(th), 0.175 * math.sin(th), 0.075), th))
            fringe_ring(bmf, pts, 0.055, 0.011)
            skirts.append(add(bmf, m_fr, '_fringe', smooth=False).name)
            bc = M('belt', belt_color or frc, 0.6)
            br = 0.01 if drape else 0.0        # pass 7: over the deeper folds
            shell([(1.11, 0.15 + br, 0.115 + br), (1.05, 0.15 + br, 0.115 + br)], bc, wob=0.0)
        elif belt_color:
            bc = M('belt', belt_color, 0.6)
            br = 0.01 if drape else 0.0
            shell([(1.1, 0.14 + br, 0.105 + br), (1.06, 0.14 + br, 0.105 + br)], bc, wob=0.0)
    if garment == 'himation' or cloth2 or cloak_color:
        c2 = M('cloth2', cloth2 or cloak_color or cloth, 0.92, var=0.08, var_scale=20, translucent=0.05,
               cavity=CLOTH_CAVITY)
        # mantle wrapped diagonally: upper edge over the left shoulder (+X) and under the right arm (-X),
        # round the hips, hem at the calves; the left upper arm is enveloped. No object rotation.
        def m_extra(th, z):
            c = max(0.0, math.cos(th))
            k = smoothstep(0.95, 1.2, z) * (1.0 - smoothstep(1.4, 1.47, z))
            return 0.085 * c * c * k, 0.02 * c * k
        if not drape:
            skirts.append(wrap(lambda th: 1.3 + 0.165 * math.cos(th) + 0.02 * math.sin(th),
                               lambda th: 0.4 + 0.06 * math.cos(th),
                               10, c2, ease=0.032, wob=0.05, extra=m_extra, thick=0.01, suffix='_mantle').name)
        else:
            # pass 6 himation: denser wrap with folds that fan from the left shoulder (+X) across the front
            # (catenary diagonals), vertical folds behind, a flared, curved and scalloped hem and a rolled
            # upper edge; plus the end of the mantle thrown over the left shoulder, hanging round the arm
            # front and back with zigzag corners (no flat trapezoid board).
            def m_post(bmg, rings):
                _drape_rings(bmg, rings, s, random.Random(seed * 37 + 5), front=-math.pi / 2,
                             depth=(0.018, 0.036), n_ridges=(5, 7), diag=3, knot=0.25, hem_dip=0.035, swag=0.016,
                             flare=0.07, roll_hem=0.0, roll_top=0.016)
            skirts.append(wrap(lambda th: 1.3 + 0.165 * math.cos(th) + 0.02 * math.sin(th),
                               lambda th: 0.4 + 0.06 * math.cos(th),
                               14, c2, ease=0.034, wob=0.02, extra=m_extra, thick=0.01, suffix='_mantle',
                               segs=DRAPE_SEGS + 4, post=m_post))
            skirts[-1]['tk_drape'] = 1
            skirts[-1] = skirts[-1].name
            o_end = add(_mantle_end_bm(s, random.Random(seed * 41 + 3), fw, hipw), c2, '_mantle_end')
            sol = o_end.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.012 * s; sol.use_rim = True
            skirts.append(o_end.name)
            root['mantle_arm'] = 'R'
        hem = min(hem, 0.34)
    if head_shawl:
        m_hs = M('veil', head_shawl, 0.88, var=0.06, var_scale=25, translucent=0.08)
        bmv = bmesh.new()
        U = 28
        rows = []
        for j in range(7):                       # dome over the crown, down to the ears
            psi = 1.7 * j / 6
            rows.append((0.12 * math.sin(psi), 0.13 * math.sin(psi), 1.622 + 0.118 * math.cos(psi)))
        rows += [(0.15, 0.145, 1.5), (0.205, 0.16, 1.43), (0.245, 0.17, 1.36)]
        grid = []
        for rx, ry, z in rows:
            grid.append([bmv.verts.new((rx * math.sin(2 * math.pi * k / U) * s,
                                        (0.016 - ry * math.cos(2 * math.pi * k / U)) * s, z * s)) for k in range(U)])
        for a, b in zip(grid, grid[1:]):
            for k in range(U):
                q = (a[k], a[(k + 1) % U], b[(k + 1) % U], b[k])
                phi = 2 * math.pi * (k + 0.5) / U
                zm = sum(v.co.z for v in q) / 4 / s
                if math.cos(phi) > 0.62 and zm < 1.665:   # face opening (front = -Y)
                    continue
                bmv.faces.new(q)
        bmesh.ops.remove_doubles(bmv, verts=bmv.verts, dist=1e-5 * s)
        o = add(bmv, m_hs, '_headshawl')
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.008 * s
    # --- limbs: hip -> knee and shoulder -> elbow pivots ---
    limbs = {}; knees = {}; elbows = {}; sockets = {}; hobj = {}
    m_sandal = M('sandal', sandal_color, 0.7) if sandals else None
    for side in (-1, 1):
        sd = 'L' if side < 0 else 'R'
        piv = bpy.data.objects.new(name + '_hipP' + sd, None); link(piv, collection)
        piv.parent = root; piv.location = (side * 0.085 * hipw * s, 0, 0.9 * s)
        th_ = _skin_obj(name + '_leg' + sd, [(0, 0, 0), (0, -0.005 * s, -0.43 * s), (0, -0.006 * s, -0.475 * s)],
                        [(0, 1), (1, 2)], [(0.075 * s, 0.08 * s), (0.049 * s, 0.051 * s), (0.045 * s, 0.047 * s)],
                        m_skin, 1, collection)
        th_.parent = piv
        kn = bpy.data.objects.new(name + '_knee' + sd, None); link(kn, collection)
        kn.parent = piv; kn.location = (0, -0.005 * s, -0.43 * s)
        # shin with a calf swell (0.05*s, biased to the back) and a slim ankle
        sv = [(0, 0, 0.045 * s), (0, 0.012 * s, -0.11 * s), (0, 0.008 * s, -0.24 * s), (0, 0.015 * s, -0.4 * s),
              (0, -0.04 * s, -0.442 * s), (0, -0.105 * s, -0.447 * s), (0, 0.032 * s, -0.44 * s)]
        sh_ = _skin_obj(name + '_shin' + sd, sv, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (3, 6)],
                        [(0.047 * s, 0.049 * s), (0.05 * s, 0.056 * s), (0.04 * s, 0.042 * s), (0.031 * s, 0.033 * s),
                         (0.036 * s, 0.022 * s), (0.036 * s, 0.016 * s), (0.026 * s, 0.024 * s)], m_skin, 1, collection)
        sh_.parent = kn
        if sandals:
            bms = bmesh.new()
            bmesh.ops.create_cube(bms, size=1, matrix=Matrix.Translation((0, -0.035 * s, -0.465 * s)) @
                                  Matrix.Diagonal((0.08 * s, 0.215 * s, 0.011 * s, 1)))
            bmesh.ops.create_cone(bms, segments=12, radius1=0.037 * s, radius2=0.035 * s, depth=0.014 * s,
                                  matrix=Matrix.Translation((0, 0.014 * s, -0.405 * s)), cap_ends=False)
            bmesh.ops.create_cone(bms, segments=12, radius1=0.042 * s, radius2=0.042 * s, depth=0.012 * s,
                                  matrix=Matrix.Translation((0, -0.07 * s, -0.447 * s)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @
                                  Matrix.Diagonal((1.0, 0.7, 1.0, 1)), cap_ends=False)
            add(bms, m_sandal, '_sandal' + sd, smooth=False, parent=kn)
        limbs['leg' + sd] = piv; knees[sd] = kn
        piv2 = bpy.data.objects.new(name + '_shP' + sd, None); link(piv2, collection)
        piv2.parent = root; piv2.location = (side * 0.185 * fw * s, 0.01 * s, 1.415 * s)
        sleeve = garment == 'robe'
        # upper arm tapers 0.045 -> 0.034 (biceps a little forward), hanging close to the torso
        # the deltoid is the top of the arm's skin chain (a 0.055 swell just below the pivot, tucked into
        # the torso's shoulder), so arm and trunk read as one mass without a ledge
        ua = _skin_obj(name + '_arm' + sd, [(0, 0, -0.005 * s), (side * 0.004 * s, 0.003 * s, -0.06 * s),
                                            (side * 0.012 * s, 0.002 * s, -0.14 * s),
                                            (side * 0.025 * s, 0.01 * s, -0.29 * s), (side * 0.028 * s, 0.011 * s, -0.33 * s)],
                       [(0, 1), (1, 2), (2, 3), (3, 4)],
                       [(0.046 * s, 0.046 * s), (0.048 * s, 0.047 * s), (0.043 * s, 0.045 * s), (0.034 * s, 0.035 * s),
                        (0.033 * s, 0.033 * s)],
                       m_cloth if sleeve else m_skin, 1, collection)
        ua.parent = piv2
        # deltoid: a long tapered ellipsoid capping the shoulder joint, tucked ~30 % into the torso's
        # shoulder and fading into the upper arm (cloth-coloured where the garment covers the shoulder)
        dlt_cloth = sleeve or garment in ('chiton', 'tunic', 'himation', 'babylonian') or \
            (garment == 'exomis' and side > 0)
        bmd = bmesh.new()
        _ell(bmd, (-side * 0.016 * s, 0.003 * s, -0.035 * s), (0.049 * s, 0.047 * s, 0.085 * s), 14,
             Matrix.Rotation(side * 0.3, 4, 'Y'))
        add(bmd, m_cloth if dlt_cloth else m_skin, '_delt' + sd, parent=piv2)
        el = bpy.data.objects.new(name + '_elbow' + sd, None); link(el, collection)
        el.parent = piv2; el.location = (side * 0.025 * s, 0.01 * s, -0.29 * s)
        # forearm: swell 0.04 just below the elbow, wrist 0.025
        fa = _skin_obj(name + '_farm' + sd, [(-side * 0.003 * s, -0.001 * s, 0.04 * s), (-side * 0.002 * s, -0.012 * s, -0.06 * s),
                                             (-side * 0.005 * s, -0.05 * s, -0.24 * s), (-side * 0.006 * s, -0.056 * s, -0.272 * s)],
                       [(0, 1), (1, 2), (2, 3)],
                       [(0.034 * s, 0.034 * s), (0.04 * s, 0.038 * s), (0.025 * s, 0.027 * s), (0.024 * s, 0.026 * s)],
                       m_cloth if sleeve else m_skin, 1, collection)
        fa.parent = el
        if garment == 'babylonian':      # short sleeves
            bsl = bmesh.new()
            bmesh.ops.create_cone(bsl, segments=12, radius1=0.056 * s, radius2=0.062 * s, depth=0.2 * s,
                                  matrix=Matrix.Translation((side * 0.012 * s, 0.006 * s, -0.11 * s)), cap_ends=False)
            o = add(bsl, m_cloth, '_sleeve' + sd, parent=piv2)
            o.modifiers.new('sol', 'SOLIDIFY').thickness = 0.006 * s
        if hands:
            hobj[sd] = add(_hand_bm('mitten' if hands is True else hands, side, s), m_skin, '_hand' + sd, parent=el)
        so = bpy.data.objects.new(name + '_hand_socket' + sd, None); link(so, collection)
        so.parent = el; so.location = (-side * 0.004 * s, -0.058 * s, -0.3 * s)
        so.empty_display_size = 0.05 * s
        limbs['arm' + sd] = piv2; elbows[sd] = el; sockets[sd] = so
    root['limbs'] = [limbs['legL'].name, limbs['legR'].name, limbs['armL'].name, limbs['armR'].name]
    root['knees'] = [knees['L'].name, knees['R'].name]
    root['elbows'] = [elbows['L'].name, elbows['R'].name]
    root['sockets'] = [sockets['L'].name, sockets['R'].name]
    if hobj:
        root['hand_objs'] = [hobj['L'].name, hobj['R'].name]
        root['hand_default'] = 'mitten' if hands is True else hands
    if hem < 0.3:
        root['hem'] = hem
        root['skirts'] = skirts
    # waist pivot: shoulders and everything at head height ride on it; meshes spanning the waist are
    # hooked to it only when the figure leans (set_lean), so upright figures carry no extra modifiers
    wst = bpy.data.objects.new(name + '_waist', None); link(wst, collection)
    wst.parent = root; wst.location = (0, 0, WAIST_Z * s); wst.empty_display_size = 0.1 * s
    root['waist'] = wst.name
    wz = Vector((0, 0, WAIST_Z * s))
    for ob in list(root.children):
        if ob is wst:
            continue
        if ob.type == 'EMPTY' and ob.name in (limbs['armL'].name, limbs['armR'].name):
            ob.parent = wst; ob.location = ob.location - wz
        elif ob.type == 'MESH' and ob.matrix_basis == Matrix.Identity(4) and len(ob.data.vertices):
            zmin = min(v.co.z for v in ob.data.vertices)
            if zmin >= 1.3 * s:
                ob.parent = wst; ob.location = -wz
    if drape:      # pass 7: deeper folds must not cut into the legs
        _garment_clear(root, [o.name for o in parts if o.get('tk_drape') and o.parent == root])
    # pass 7: free arms hang relaxed by default (01 walker_fix): rolled in IDLE_ARM_IN toward the body,
    # elbows soft (seeded in IDLE_ELBOW), mitten palm to the thigh. Poses / hold() / _arm_pose override.
    er = random.Random(seed * 53 + 1)
    root['tk_idle_elbow'] = [er.uniform(*IDLE_ELBOW), er.uniform(*IDLE_ELBOW)]
    _idle_arms(root)
    if pose and pose != 'arms_down':
        set_pose(root, pose)
    if stance == 'auto':
        sr = random.Random(seed * 131 + 7)
        root['tk_stance_auto'] = 'rest' if sr.random() < REST_STANCE_FRAC else 'square'
        root['tk_stance_side'] = sr.choice(('L', 'R'))
    elif stance:
        set_stance(root, stance, random.Random(seed * 131 + 7).choice(('L', 'R')) if stance == 'rest' else 'L')
    return root


IDLE_ARM_IN = 0.06          # rad: default roll of a free arm toward the body (pass 7)
IDLE_ELBOW = (-0.25, -0.15)   # rad: default (seeded) elbow bend of a free arm (pass 7)


def _idle_arms(root, sides=('L', 'R'), elbows=True):
    """Relaxed free arm (pass 7 default): shoulder pivot (0, +-IDLE_ARM_IN in, 0), elbow seeded in
    IDLE_ELBOW. Arms carrying a hold() pose are skipped."""
    eb = root.get('tk_idle_elbow', (-0.2, -0.2))
    for sd in sides:
        i = _side_idx(sd)
        arm, el = _arm_objs(root, sd)
        if 'hold_pose' in arm:
            continue
        arm.rotation_euler = (arm.rotation_euler.x, (-1.0 if i == 0 else 1.0) * IDLE_ARM_IN, 0.0)
        if elbows and el is not None:
            el.rotation_euler = (eb[i], 0.0, 0.0)


def _side_idx(side):
    if side in ('L', 'l', -1, 'left'):
        return 0
    if side in ('R', 'r', 1, 'right'):
        return 1
    raise ValueError('side must be L or R, got %r' % (side,))


def _arm_objs(root, side):
    i = _side_idx(side)
    arm = bpy.data.objects[root['limbs'][2 + i]]
    el = bpy.data.objects[root['elbows'][i]] if 'elbows' in root else None
    return arm, el


def _clear_rot_anim(ob):
    if ob.animation_data and ob.animation_data.action:
        fcs = fcurves_of(ob)
        for fc in [fc for fc in fcs if fc.data_path == 'rotation_euler']:
            fcs.remove(fc)


def _arm_pose(root, side, arm_rot, elbow_rot, hold_tag=None):
    """Static arm pose; sgn mirrors y/z so poses are symmetric. Removes any walk swing on that arm."""
    sgn = -1 if _side_idx(side) == 0 else 1
    arm, el = _arm_objs(root, side)
    _clear_rot_anim(arm)
    arm.rotation_euler = (arm_rot[0], arm_rot[1] * sgn, arm_rot[2] * sgn)
    if el is not None:
        _clear_rot_anim(el)
        el.rotation_euler = (elbow_rot[0], elbow_rot[1] * sgn, elbow_rot[2] * sgn)
    if hold_tag:
        arm['hold_pose'] = hold_tag


# arm pivot euler, elbow euler, for the +X ('R') arm; mirrored for 'L'.  Negative X = forward.
_POSE_ARMS = {
    'arm_forward': ((-1.05, -0.08, 0.0), (-0.4, 0.0, 0.0)),
    'hand_on_hip': ((0.25, -0.85, 0.0), (0.0, 1.75, 0.0)),
    # raised: open hand lifted forward-up, elbow soft, palm forward (was a straight-up fist)
    'raised': ((-2.25, -0.22, 0.0), (-0.3, 0.0, 0.0)),
    'greet': ((-0.8, -0.35, 0.0), (-1.7, 0.0, 0.25)),
    # orans (Greek prayer, Berlin 'Praying Boy'): both arms raised forward, forearms in a shallow V
    'orans': ((-1.55, -0.22, 0.0), (-0.5, 0.0, 0.0)),
    # point: straight arm forward and a little up, index extended
    'point': ((-1.75, -0.1, 0.0), (-0.1, 0.0, 0.0)),
    # adore_bab (Neo-Babylonian adoration, 'labān appi'): hand raised before the face, palm in
    'adore_bab': ((-1.1, 0.05, -0.7), (-1.9, 0.0, 0.0)),
}
# (hand shape, roll) for gesture poses; (other arm pose, other hand) for two-armed ones
_POSE_HANDS = {'raised': ('open', 1.4), 'greet': ('open', 0.9), 'orans': ('open', 1.2), 'point': ('point', 0.0),
               'adore_bab': ('open', -0.2)}
_HOLD_ARMS = {
    'carry': ((0.0, -0.06, 0.0), (-0.15, 0.0, 0.0)),
    'front': ((-0.3, -0.12, 0.0), (-1.3, 0.0, 0.0)),
    'shoulder': ((-0.65, -0.4, 0.0), (-2.25, 0.0, 0.0)),
    'raised': ((-2.75, -0.15, 0.0), (-0.15, 0.0, 0.0)),
    'pull': ((-0.95, 0.04, 0.0), (-0.3, 0.0, 0.0)),
    'mouth': ((-0.6, -0.15, 0.0), (-2.0, 0.0, -0.6)),   # hands at the lips (aulos, salpinx, drinking)
}


def set_pose(root, pose, side='L'):
    """Static pose for crowds (call before bake_person). pose: arms_down | arm_forward | hand_on_hip |
    raised (open hand lifted forward-up, palm out) | greet | orans (both arms raised forward, open
    palms: Greek prayer) | point (arm out, index extended) | adore_bab (Babylonian adoration: hand
    raised before the face, palm in, the other forearm across the waist). side picks the active arm
    for one-armed poses (default 'L' = -X pivot = the figure's anatomical RIGHT hand, which stays
    free of the mantle). Gesture poses switch that hand to an open / pointing hand (set_hand)."""
    dflt = root.get('hand_default', 'mitten')
    if pose in (None, 'arms_down'):
        eb = root.get('tk_idle_elbow', (-0.1, -0.1))
        for sd in ('L', 'R'):
            _arm_pose(root, sd, (0, IDLE_ARM_IN, 0), (eb[_side_idx(sd)], 0, 0))   # pass 7: relaxed (was (0,0,0), -0.1)
            set_hand(root, sd, dflt)
        return root
    if pose not in _POSE_ARMS:
        raise ValueError('unknown pose %r' % pose)
    a, e = _POSE_ARMS[pose]
    _arm_pose(root, side, a, e)
    other = 'L' if _side_idx(side) == 1 else 'R'
    if pose in _POSE_HANDS:
        set_hand(root, side, *_POSE_HANDS[pose])
    if pose == 'hand_on_hip':
        _arm_pose(root, other, (-0.05, 0.0, 0.0), (-0.2, 0, 0))
    elif pose == 'greet':
        _arm_pose(root, other, (-0.05, 0.03, 0.0), (-0.25, 0, 0))
    elif pose == 'orans':
        _arm_pose(root, other, a, e)
        set_hand(root, other, *_POSE_HANDS[pose])
    elif pose == 'adore_bab':
        _arm_pose(root, other, (-0.2, 0.0, -1.0), (-1.4, 0.0, 0.0))      # forearm across the waist
    return root


def hand_socket(person_root, side='L'):
    """Empty at the hand of arm 'L' (-X) or 'R' (+X), parented through the elbow to the arm pivot,
    so it follows walk() swing and poses. Parent carried props to it (or use hold())."""
    i = _side_idx(side)
    if 'sockets' in person_root:
        return bpy.data.objects[person_root['sockets'][i]]
    s = person_root.get('s', 1.0)        # legacy figure without sockets: add one at the old hand tip
    arm = bpy.data.objects[person_root['limbs'][2 + i]]
    so = bpy.data.objects.new(person_root.name + '_hand_socket' + 'LR'[i], None)
    for c in person_root.users_collection:
        c.objects.link(so)
    sgn = -1 if i == 0 else 1
    so.parent = arm; so.location = (sgn * 0.012 * s, -0.05 * s, -0.6 * s)
    return so


def hold(prop, person_root, side='L', pose='carry', offset=(0, 0, 0), rot=(0, 0, 0), lean_deg=12.0, stance=None):
    """Put prop in the hand: parent it to hand_socket(person_root, side) and set a static arm pose on
    that arm (overriding walk()'s swing there, whether walk() ran before or after). side: 'L' (default,
    -X pivot, the figure's anatomical right hand) or 'R'.
    pose: carry (arm down, e.g. jug by the handle) | front (forearm forward: spear, shield, tray) |
          shoulder (hand up by the shoulder: bundle, pole) | raised (arm overhead) |
          pull (BOTH arms forward-down and the body bends forward lean_deg at the waist pivot, legs
          planted -- set_lean(); r4 and older tipped the whole figure about the feet: rope haulers).
    stance: optional leg set-up ('brace', 'stride', 'square'; see set_stance).
    For 'shoulder' the hand is just in front of the shoulder at ~1.49*s; offset=(0, 0.15, 0.05) puts a
    bundle's centre on the shoulder. The prop's origin is the grip point; it keeps its own orientation relative to the figure's
    (un-leaned) frame at the time of the call, then follows the hand. offset (root frame, m) and
    rot (euler) adjust it. prop may be None (pose only). Returns the socket."""
    if pose not in _HOLD_ARMS:
        raise ValueError('unknown hold pose %r' % pose)
    a, e = _HOLD_ARMS[pose]
    sides = ('L', 'R') if pose == 'pull' else (side,)
    for sd in sides:
        _arm_pose(person_root, sd, a, e, hold_tag=pose)
    if pose == 'pull':
        if waist(person_root) is not None:
            set_lean(person_root, lean_deg, stance=stance)
        else:
            person_root['lean'] = math.radians(lean_deg)
            person_root.rotation_euler.x = math.radians(lean_deg)
    elif stance:
        set_stance(person_root, stance)
    sock = hand_socket(person_root, side)
    if prop is not None:
        bpy.context.view_layer.update()
        lean = person_root.get('lean', 0.0)
        rw = person_root.matrix_world.to_3x3().normalized() @ Matrix.Rotation(-lean, 3, 'X')
        sc = prop.matrix_world.to_scale()
        desired = (Matrix.Translation(sock.matrix_world.translation) @ rw.to_4x4() @ Matrix.Translation(offset) @
                   Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((sc[0], sc[1], sc[2], 1.0)))
        prop.parent = sock
        prop.matrix_parent_inverse = Matrix.Identity(4)
        prop.matrix_basis = sock.matrix_world.inverted() @ desired
    return sock


LONG_HEM_SWING = 0.2      # rad: max thigh swing for walkers in ankle-length garments
HEM_HOOK_WEIGHT = 0.6     # how far the hem follows the knees


def _hem_hooks(root):
    """Hook the lower part of each long garment in root['skirts'] to the knees: vertex groups
    hemL / hemR (weight ramps from 0 at 0.62*s to HEM_HOOK_WEIGHT at the hem, split across the
    centre line) driven by empties parented to the knee pivots. Bound at the rest pose; idempotent."""
    s = root.get('s', 1.0)
    if 'knees' not in root or not root.get('skirts'):
        return
    hip = [bpy.data.objects[n] for n in root['limbs'][:2]]
    kn = [bpy.data.objects[n] for n in root['knees']]
    for nm in root['skirts']:
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.get('tk_hem_hooked') or ob.type != 'MESH':
            continue
        me = ob.data
        n = len(me.vertices)
        co = np.empty(n * 3, dtype=np.float64); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        z = co[:, 2] / s
        zlo = float(z.min()); top = 0.62
        if zlo >= top - 0.05:
            continue
        t = np.clip((top - z) / (top - zlo), 0.0, 1.0)
        w = HEM_HOOK_WEIGHT * t ** 1.3
        fL = np.clip(0.5 - co[:, 0] / (0.16 * s), 0.0, 1.0)          # 'L' leg is on -X
        # garment space relative to root (objects are parented to root without inverse)
        g_m = ob.matrix_basis.copy() if ob.parent == root else ob.matrix_world.copy()
        for i, (sd, wf) in enumerate((('L', fL), ('R', 1.0 - fL))):
            vg = ob.vertex_groups.new(name='hem' + sd)
            ww = w * wf
            for wv in np.unique(np.round(ww, 3)):
                if wv <= 0.001:
                    continue
                idx = np.nonzero(np.round(ww, 3) == wv)[0].tolist()
                vg.add(idx, float(wv), 'REPLACE')
            e = bpy.data.objects.new(ob.name + '_hook' + sd, None)
            for c in root.users_collection:
                c.objects.link(e)
            e.parent = kn[i]; e.empty_display_size = 0.05 * s
            # rest transform of the knee in root space (hip and knee rotations at zero)
            k_rest = Matrix.Translation(hip[i].location) @ Matrix.Translation(kn[i].location)
            hm = ob.modifiers.new('hem' + sd, 'HOOK')
            hm.object = e; hm.vertex_group = vg.name; hm.falloff_type = 'NONE'
            hm.matrix_inverse = k_rest.inverted() @ g_m
            try:
                ob.modifiers.move(len(ob.modifiers) - 1, i)        # before the solidify
            except Exception:
                pass
        ob['tk_hem_hooked'] = 1


def walk(root, path_pts, speed=1.3, fps=24, start_frame=1, stride_deg=24, arm_deg=18, idle=False,
         seed=None, knee=True, turn=False):
    """Keyframe root along polyline at walking speed; limbs swing (sin modifiers).

    Knees flex (two FNGENERATORs at 1x and 2x the stride frequency, phase-locked to that leg's hip
    swing) so the swinging leg bends and the stance leg stays nearly straight; knee=False disables.
    The per-limb phase jitter is seeded (seed, default derived from the root name), so renders are
    reproducible. turn=True also keys the heading at every corner of the path (default: the figure
    faces along the first segment only). Arms posed by hold() keep their pose; free arms swing in
    counter-phase to the same-side leg (arm_deg, default 18 deg ~ 0.31 rad).

    Long garments (root['hem'] < 0.3, i.e. ankle-length chiton / himation / robe / babylonian /
    long_kilt / sheath): the thigh swing is capped at LONG_HEM_SWING (0.2 rad) with a slightly faster
    cadence, and the lower skirt rings are hooked to the knees (Hook modifiers on empties parented
    to the knee pivots, weight up to HEM_HOOK_WEIGHT at the hem) so the cloth follows the legs."""
    import zlib
    rng = random.Random(seed if seed is not None else zlib.crc32(root.name.encode()))
    root['tk_walking'] = 1
    if root.get('tk_rest_on'):                # walkers never keep a contrapposto
        _stance_clear(root)
    long_hem = root.get('hem', 9.0) < 0.3
    cadence = 1.0
    if long_hem and not idle:
        cap = math.degrees(LONG_HEM_SWING)
        if stride_deg > cap:
            cadence = (stride_deg / cap) ** 0.3          # shorter steps, slightly quicker
            stride_deg = cap
        _hem_hooks(root)
    pts = [Vector(p) for p in path_pts]
    lean = root.get('lean', 0.0)
    f = start_frame
    root.location = pts[0]
    root.keyframe_insert('location', frame=f)
    seg_f = [f]
    for i in range(1, len(pts)):
        d = (pts[i] - pts[i - 1]).length
        f += d / max(speed, 1e-3) * fps
        root.location = pts[i]
        root.keyframe_insert('location', frame=f)
        seg_f.append(f)
    if len(pts) > 1:
        dv = pts[1] - pts[0]
        root.rotation_euler = (lean, 0, math.atan2(-dv.x, dv.y) + math.pi)
    if turn and len(pts) > 2:
        prev = None
        for i in range(len(pts) - 1):
            dv = pts[i + 1] - pts[i]
            h = math.atan2(-dv.x, dv.y) + math.pi
            if prev is not None:
                while h - prev > math.pi: h -= 2 * math.pi
                while h - prev < -math.pi: h += 2 * math.pi
            fa, fb = seg_f[i], seg_f[i + 1]
            tr = min(12, (fb - fa) / 3)
            root.rotation_euler = (lean, 0, h)
            root.keyframe_insert('rotation_euler', index=2, frame=fa + (tr if i else 0))
            root.keyframe_insert('rotation_euler', index=2, frame=fb - tr)
            prev = h
    for fc in fcurves_of(root):
        if fc.data_path == 'location':
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    # limb swing
    if idle:
        stride_deg *= 0.0; arm_deg *= 0.15
    freq = speed / (0.75 * 1.0) / fps * 2 * math.pi * 0.5 * cadence  # radians per frame (step ~0.75 m)
    names = root['limbs']
    knees = list(root['knees']) if 'knees' in root else []
    for i, nm in enumerate(names):
        ob = bpy.data.objects[nm]
        off = (0 if i in (0, 3) else math.pi) + rng.random() * 0.2
        if i >= 2 and 'hold_pose' in ob:
            continue
        # pass 7: free arms keep the relaxed roll-in (IDLE_ARM_IN) under the swing (only x is keyed)
        ob.rotation_euler = (0, 0, 0) if i < 2 else (0, (-1.0 if i == 2 else 1.0) * IDLE_ARM_IN, 0)
        ob.keyframe_insert('rotation_euler', index=0, frame=1)
        for fc in fcurves_of(ob):
            if fc.data_path == 'rotation_euler' and fc.array_index == 0:
                md = fc.modifiers.new('FNGENERATOR')
                md.function_type = 'SIN'
                amp = math.radians(stride_deg if i < 2 else arm_deg)
                if i == 3 and root.get('mantle_arm') == 'R':
                    amp *= 0.35                  # the arm wrapped in the himation end swings little
                md.amplitude = amp
                md.phase_multiplier = freq
                md.phase_offset = off
                md.use_additive = True
        if i < 2 and knee and knees and stride_deg > 0:
            # hip = A sin(x), x = freq*frame + off; the leg swings forward while cos(x) < 0 (x ~ pi).
            # knee = c0 - B1 cos(x) + B2 cos(2x): ~38 deg mid-swing, ~5 deg mid-stance, ~0 at heel strike.
            k = stride_deg / 24.0
            kn = bpy.data.objects[knees[i]]
            kn.rotation_euler = (0, 0, 0)
            kn.keyframe_insert('rotation_euler', index=0, frame=1)
            for fc in fcurves_of(kn):
                if fc.data_path == 'rotation_euler' and fc.array_index == 0:
                    m1 = fc.modifiers.new('FNGENERATOR'); m1.function_type = 'SIN'
                    m1.amplitude = math.radians(15 * k); m1.phase_multiplier = freq
                    m1.phase_offset = off - math.pi / 2; m1.value_offset = math.radians(13 * k)
                    m1.use_additive = True
                    m2 = fc.modifiers.new('FNGENERATOR'); m2.function_type = 'SIN'
                    m2.amplitude = math.radians(10 * k); m2.phase_multiplier = 2 * freq
                    m2.phase_offset = 2 * off + math.pi / 2
                    m2.use_additive = True
    return root


def person_instance(template_root, loc, rot_z=0.0, collection=None):
    """Static copy of a person (linked data), e.g. for crowds standing still. The template's pending
    automatic stance is applied first (see make_person stance='auto')."""
    apply_auto_stance(template_root)
    root = bpy.data.objects.new(template_root.name + '_i', None); link(root, collection)
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    cmap = {}
    def copy_tree(src, parent):
        for ch in src.children:
            c = ch.copy(); link(c, collection); c.parent = parent
            c.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
            if c.animation_data:
                c.animation_data_clear()
            cmap[ch.name] = c
            copy_tree(ch, c)
    copy_tree(template_root, root)
    for c in cmap.values():          # hooks (waist lean, hem) must follow this copy's pivots
        for md in c.modifiers:
            if md.type == 'HOOK' and md.object is not None and md.object.name in cmap:
                mi = md.matrix_inverse.copy()            # assigning .object resets the inverse
                md.object = cmap[md.object.name]
                md.matrix_inverse = mi
    for k in ('waist', 'limbs', 'knees', 'elbows', 'sockets'):
        if k in template_root:
            v = template_root[k]
            root[k] = cmap[v].name if isinstance(v, str) and v in cmap else [cmap[n].name if n in cmap else n for n in v] \
                if not isinstance(v, str) else v
    root['s'] = template_root.get('s', 1.0)
    return root


def bake_person(root, name=None):
    """Freeze a figure (and any held props) into a single mesh object (fast to instance in crowds).
    A pending automatic stance (make_person stance='auto') is applied first."""
    apply_auto_stance(root)
    objs = []
    def walk_tree(o):
        for ch in o.children:
            if ch.type == 'MESH':
                objs.append(ch)
            walk_tree(ch)
    walk_tree(root)
    bpy.context.view_layer.update()
    j = join(objs, name or root.name + '_baked')
    for ch in list(root.children_recursive):
        bpy.data.objects.remove(ch, do_unlink=True)
    bpy.data.objects.remove(root, do_unlink=True)
    return j


# ----------------------------------------------------------------------------
# birds
# ----------------------------------------------------------------------------
# Local frame of a bird: +Y = forward (head), +X = right wing, +Z = up. fly_circle/fly_line
# orient the root so +Y follows the flight path. Wings are separate objects pivoting at the
# shoulder about local Y (the flap axis) and are returned as `wings`.
#
# Cruise speeds (use them for fly_line distances: distance = speed * frames / fps):
#   ibis 11-14 m/s, egret 10-12, white stork 11-13 (soars/glides on thermals), black kite ~10
#   (soaring, slow circles), gull 10-15, rock dove ~17, swallow ~10 (erratic, fast turns),
#   duck (mallard) ~18, goose ~17.  Waders and gulls: 10-15 m/s.

BIRD_SPECIES = {
    # proportions are fractions of the wingspan
    'ibis': dict(span=1.15, speed=12.0, flap_hz=3.0, amp=30, body=(0.15, 0.06, 0.065), neck=('ext', 0.22, 0.022),
                 head=0.034, bill=(0.16, 0.011, 0.6), tail=('short', 0.08), legs=0.17,
                 wing=dict(root=0.2, wrist=0.21, tip=0.11, wpos=0.45, sweep=0.04, fingers=4),
                 colors=dict(body='#F1EEE6', head='#17130F', neck='#17130F', tip='#17130F', bill='#17130F',
                             legs='#2A2420'), tip_frac=0.2, rear_dark=False),
    'egret': dict(span=1.5, speed=11.0, flap_hz=2.4, amp=32, body=(0.12, 0.05, 0.055), neck=('ret', 0.16, 0.02),
                  head=0.028, bill=(0.09, 0.009, 0.0), tail=('short', 0.07), legs=0.21,
                  wing=dict(root=0.19, wrist=0.2, tip=0.11, wpos=0.45, sweep=0.03, fingers=0),
                  colors=dict(body='#F6F5F0', bill='#D9B22C', legs='#1E1E1E'), tip_frac=0.0, rear_dark=False),
    'stork': dict(span=2.0, speed=12.0, flap_hz=2.0, amp=25, body=(0.13, 0.055, 0.06), neck=('ext', 0.17, 0.024),
                  head=0.03, bill=(0.1, 0.012, 0.0), tail=('fan', 0.09), legs=0.17,
                  wing=dict(root=0.2, wrist=0.2, tip=0.13, wpos=0.42, sweep=0.02, fingers=6),
                  colors=dict(body='#F3F1EA', tip='#151311', bill='#C8371E', legs='#C8371E'), tip_frac=0.33,
                  rear_dark=True),
    'kite': dict(span=1.5, speed=10.0, flap_hz=2.0, amp=20, body=(0.14, 0.06, 0.06), neck=('short', 0.04, 0.04),
                 head=0.04, bill=(0.035, 0.012, 0.8), tail=('fork', 0.22), legs=0.0,
                 wing=dict(root=0.22, wrist=0.22, tip=0.11, wpos=0.42, sweep=0.06, fingers=5),
                 colors=dict(body='#5B4632', wing='#4C3B2A', tip='#211912', head='#7A6A58', bill='#D8B030',
                             legs='#D8B030'), tip_frac=0.28, rear_dark=False),
    'gull': dict(span=1.4, speed=12.0, flap_hz=2.8, amp=28, body=(0.15, 0.06, 0.065), neck=('short', 0.05, 0.05),
                 head=0.045, bill=(0.055, 0.012, 0.2), tail=('short', 0.1), legs=0.0,
                 wing=dict(root=0.13, wrist=0.12, tip=0.03, wpos=0.45, sweep=0.18, fingers=0),
                 colors=dict(body='#F4F3EF', wing='#9EA4AA', under='#EEEEEA', tip='#151515', bill='#E3C33A',
                             legs='#E3C33A'),
                 tip_frac=0.2, rear_dark=False),
    'dove': dict(span=0.66, speed=17.0, flap_hz=5.5, amp=45, body=(0.2, 0.08, 0.085), neck=('short', 0.05, 0.07),
                 head=0.06, bill=(0.03, 0.01, 0.2), tail=('fan', 0.2), legs=0.0,
                 wing=dict(root=0.2, wrist=0.19, tip=0.07, wpos=0.42, sweep=0.1, fingers=0),
                 colors=dict(body='#8F939C', wing='#A3A7AE', tip='#3E4048', head='#6E6F7E', bill='#3A3436',
                             legs='#C05050'), tip_frac=0.25, rear_dark=False),
    'swallow': dict(span=0.33, speed=10.0, flap_hz=7.0, amp=40, body=(0.2, 0.07, 0.065), neck=('short', 0.03, 0.06),
                    head=0.07, bill=(0.02, 0.012, 0.0), tail=('deepfork', 0.38), legs=0.0,
                    wing=dict(root=0.18, wrist=0.14, tip=0.035, wpos=0.35, sweep=0.25, fingers=0),
                    colors=dict(body='#1B2440', bill='#151515', legs='#151515'), tip_frac=0.0,
                    rear_dark=False),
    'duck': dict(span=0.9, speed=18.0, flap_hz=5.0, amp=30, body=(0.25, 0.11, 0.1), neck=('ext', 0.1, 0.04),
                 head=0.055, bill=(0.065, 0.02, -0.1), tail=('short', 0.08), legs=0.04,
                 wing=dict(root=0.2, wrist=0.18, tip=0.06, wpos=0.42, sweep=0.12, fingers=0),
                 colors=dict(body='#8C7458', head='#1D5A3C', neck='#1D5A3C', tip='#5A4A3A', bill='#D7B53A',
                             legs='#D98A2A'), tip_frac=0.25, rear_dark=False),
    'goose': dict(span=1.45, speed=17.0, flap_hz=3.8, amp=30, body=(0.22, 0.1, 0.09), neck=('ext', 0.18, 0.03),
                  head=0.045, bill=(0.06, 0.016, -0.1), tail=('short', 0.08), legs=0.05,
                  wing=dict(root=0.22, wrist=0.2, tip=0.07, wpos=0.42, sweep=0.1, fingers=0),
                  colors=dict(body='#A98B6C', head='#D9CDB4', neck='#C9B79A', tip='#2A2420', bill='#D8A0A0',
                              legs='#D8A0A0'), tip_frac=0.3, rear_dark=False),
}


def _bird_mat(color):
    return _tk_mat('bird_' + color.lstrip('#'), color, rough=0.75, var=0.08, var_scale=30)


def _ellipsoid_bm(bm, c, r, segs=10, rot=None):
    m = Matrix.Translation(c)
    if rot is not None:
        m = m @ rot
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(5, segs // 2), radius=1.0,
                              matrix=m @ Matrix.Diagonal((r[0], r[1], r[2], 1)))


def make_bird(name, span=1.0, color='#2A2622', mat_=None, collection=None, species=None, pose='fly',
              colors=None):
    """Bird with flapping wings; returns (root, wings).

    species=None keeps the original generic dart (one material `color`/`mat_`).
    species in BIRD_SPECIES gives a species silhouette and materials for body / head / wing tips /
    bill and legs (colors={part: hex} overrides: body, wing, tip, head, neck, bill, legs):
      'ibis'    sacred ibis: neck extended, decurved bill, black head, neck and wing tips, legs trail
      'egret'   great egret: neck retracted (S-curve) in flight, white, legs trail
      'stork'   white stork: neck extended, red bill and trailing legs, black flight feathers
      'kite'    black kite: brown, fingered wing tips, forked tail
      'gull'    yellow-legged gull: grey mantle, black wing tips
      'dove'    rock dove: grey, dark tips;   'swallow': steel blue, deep-forked tail
      'duck'    mallard drake;   'goose': Egyptian goose
    pose: 'fly' | 'sit' (wings folded, root at the waterline: ducks and geese on water, or a bird
      on a roof) | 'stand' (wings folded, on legs; root at the feet). Wings are still returned.
    span: wingspan in m (species default if span is None or species given and span == 1.0).
    Cruise speeds: see BIRD_SPECIES[...]['speed'] and the note above this function."""
    if species is None:
        m_ = mat_ or mat('bird_' + color, color, rough=0.7)
        root = bpy.data.objects.new(name, None); link(root, collection)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.08 * span,
                                  matrix=Matrix.Diagonal((0.7, 2.6, 0.7, 1)))
        body = bm_to_obj(name + '_b', bm, m_, collection, smooth=True); body.parent = root
        wings = []
        for side in (-1, 1):
            bmw = bmesh.new()
            vs = [bmw.verts.new(p_) for p_ in [(0, 0.08 * span, 0), (side * 0.5 * span, -0.02 * span, 0),
                                                (side * 0.45 * span, -0.12 * span, 0), (0, -0.1 * span, 0)]]
            bmw.faces.new(vs if side > 0 else list(reversed(vs)))
            w_ = bm_to_obj(name + '_w%d' % side, bmw, m_, collection)
            w_.parent = root
            wings.append(w_)
        return root, wings
    P = BIRD_SPECIES[species]
    s = P['span'] if (span is None or span == 1.0) else span
    col = dict(P['colors'])
    if colors:
        col.update(colors)
    body_c = col['body']
    C = dict(body=body_c, wing=col.get('wing', body_c), tip=col.get('tip', col.get('wing', body_c)),
             head=col.get('head', body_c), neck=col.get('neck', body_c), bill=col.get('bill', '#2A2420'),
             legs=col.get('legs', col.get('bill', '#2A2420')))
    if mat_ is not None:
        M = {k: mat_ for k in C}
    else:
        M = {k: _bird_mat(v) for k, v in C.items()}
        if col.get('under'):          # pass 6: pale underwing (gull: #EEEEEA below, #9EA4AA above)
            # wing polygons face down (front face = underside), so the base is the under colour and
            # the back faces (seen from above) take the upper wing colour
            M['wing'] = leaf_two_tone(_bird_mat(col['under']), C['wing'], 1.0)
    order = ['body', 'head', 'neck', 'bill', 'legs', 'wing', 'tip']
    mats_list = [M[k] for k in order]
    MI = {k: i for i, k in enumerate(order)}
    root = bpy.data.objects.new(name, None); link(root, collection)
    bl, bw, bh = (v * s for v in P['body'])
    nk_mode, nk_len, nk_r = P['neck'][0], P['neck'][1] * s, P['neck'][2] * s
    hr = P['head'] * s
    bill_l, bill_r, bill_c = P['bill'][0] * s, P['bill'][1] * s, P['bill'][2]
    legs = P['legs'] * s
    fly = pose == 'fly'
    lift = 0.0
    if pose == 'sit':
        lift = bh * 0.35
    elif pose == 'stand':
        lift = bh + max(legs, 0.04 * s) * (0.9 if legs > 0.1 * s else 1.0)
    O = Vector((0, 0, lift))
    parts = {}
    def bmp(key):
        if key not in parts:
            parts[key] = bmesh.new()
        return parts[key]
    # torso (slightly pear-shaped: two overlapping ellipsoids)
    _ellipsoid_bm(bmp('body'), O, (bw, bl, bh), 12)
    _ellipsoid_bm(bmp('body'), O + Vector((0, bl * 0.35, bh * 0.1)), (bw * 0.95, bl * 0.6, bh * 0.9), 10)
    # neck + head
    front = O + Vector((0, bl * 0.75, bh * 0.15))
    if not fly:
        if species in ('egret',):
            npts = [front, front + Vector((0, 0.03 * s, 0.08 * s)), front + Vector((0, -0.01 * s, 0.16 * s)),
                    front + Vector((0, 0.04 * s, 0.24 * s))]
        else:
            up = nk_len * (0.85 if nk_mode != 'short' else 1.0)
            npts = [front, front + Vector((0, nk_len * 0.15, up * 0.55)), front + Vector((0, nk_len * 0.2, up))]
    elif nk_mode == 'ext':
        npts = [front, front + Vector((0, nk_len * 0.5, 0.01 * s)), front + Vector((0, nk_len, 0.02 * s))]
    elif nk_mode == 'ret':
        npts = [front, front + Vector((0, 0.04 * s, -0.05 * s)), front + Vector((0, 0.07 * s, -0.02 * s)),
                front + Vector((0, 0.06 * s, 0.03 * s))]
    else:
        npts = [front, front + Vector((0, nk_len, 0.01 * s))]
    nrs = [nk_r * (1.0 - 0.3 * i / max(1, len(npts) - 1)) for i in range(len(npts))]
    _ptube(bmp('neck'), npts, nrs, 8)
    hc = npts[-1] + (npts[-1] - npts[-2]).normalized() * hr * 0.5
    _ellipsoid_bm(bmp('head'), hc, (hr * 0.85, hr * 1.15, hr * 0.9), 10)
    hd = Vector((0, 1, 0)) if fly or species != 'egret' else Vector((0, 1, -0.1)).normalized()
    if bill_l > 0:
        b0 = hc + hd * hr * 0.9
        bpts = [b0 + hd * bill_l * t / 4 + Vector((0, 0, -bill_c * bill_l * (t / 4) ** 2)) for t in range(5)]
        rx = bill_r
        _ptube(bmp('bill'), bpts, [rx, rx * 0.8, rx * 0.6, rx * 0.4, rx * 0.15], 6)
    # eyes (dark) as part of the bill material set would be overkill: skip
    # tail
    tk, tl = P['tail'][0], P['tail'][1] * s
    t0 = O + Vector((0, -bl * 0.8, bh * 0.1))
    tw = {'short': 0.45, 'fan': 0.7, 'fork': 0.55, 'deepfork': 0.3}[tk] * tl
    if tk in ('short', 'fan'):
        outline = [(-bw * 0.5, 0), (-tw, -tl * 0.85), (-tw * 0.5, -tl), (tw * 0.5, -tl), (tw, -tl * 0.85), (bw * 0.5, 0)]
    elif tk == 'fork':
        outline = [(-bw * 0.5, 0), (-tw, -tl), (0, -tl * 0.8), (tw, -tl), (bw * 0.5, 0)]
    else:
        outline = [(-bw * 0.5, 0), (-tw * 0.7, -tl * 0.4), (-tw * 1.0, -tl), (-tw * 0.3, -tl * 0.45), (0, -tl * 0.35),
                   (tw * 0.3, -tl * 0.45), (tw * 1.0, -tl), (tw * 0.7, -tl * 0.4), (bw * 0.5, 0)]
    tb = bmp('body')
    tilt = 0.0 if fly else 0.15
    vs = [tb.verts.new(t0 + Vector((x, y, -y * tilt))) for x, y in outline]
    tb.faces.new(vs)
    # legs
    if legs > 0:
        for sx in (-1, 1):
            hip = O + Vector((sx * bw * 0.4, -bl * 0.3, -bh * 0.55))
            if fly:
                foot = hip + Vector((sx * 0.004 * s, -bl * 0.5 - legs, -0.01 * s))
                _ptube(bmp('legs'), [hip, hip.lerp(foot, 0.5), foot], [0.006 * s, 0.005 * s, 0.004 * s], 5)
            else:
                hip = O + Vector((sx * bw * 0.4, 0.0, -bh * 0.6))
                foot = Vector((sx * bw * 0.45, 0.0, 0.0))
                _ptube(bmp('legs'), [hip, hip.lerp(foot, 0.5) + Vector((0, -0.01 * s, 0)), foot],
                       [0.007 * s, 0.005 * s, 0.005 * s], 5)
                for a in (-0.5, 0.0, 0.5):
                    toe = foot + Vector((math.sin(a) * 0.05 * s, math.cos(a) * 0.05 * s, 0))
                    _ptube(bmp('legs'), [foot, toe], [0.003 * s, 0.002 * s], 4)
    objs = []
    for key, bmx in parts.items():
        objs.append(bm_to_obj(name + '_' + key, bmx, M[key], collection, smooth=True))
    # merge into one body mesh with several materials
    body = join(objs, name + '_b')
    if collection is not None and body.name not in collection.objects:
        for c in list(body.users_collection):
            c.objects.unlink(body)
        collection.objects.link(body)
    body.parent = root
    # wings
    W_ = P['wing']
    half = 0.5 * s
    x0 = bw * 0.55
    wings = []
    for side in (-1, 1):
        mb = _MB()
        if fly:
            fs = sorted(set([0.0, 0.2, W_['wpos'], 0.6, 0.75, 0.88, 1.0]))
            def chord(f):
                if f <= W_['wpos']:
                    return (W_['root'] + (W_['wrist'] - W_['root']) * f / W_['wpos']) * s
                u = (f - W_['wpos']) / (1 - W_['wpos'])
                return (W_['wrist'] + (W_['tip'] - W_['wrist']) * u ** 1.3) * s
            def le(f):
                u = max(0.0, (f - W_['wpos']) / (1 - W_['wpos']))
                return W_['root'] * s * 0.4 + 0.015 * s * math.sin(math.pi * min(1.0, f / W_['wpos'])) - W_['sweep'] * s * u ** 1.5
            def z(f):
                return 0.03 * s * math.sin(math.pi * f * 0.8) - (0.02 * s * f * f if species == 'gull' else 0.0)
            pts_le = [Vector((side * (x0 + f * (half - x0)), le(f), z(f))) for f in fs]
            pts_te = [Vector((side * (x0 + f * (half - x0)), le(f) - chord(f), z(f) - 0.005 * s)) for f in fs]
            pts_md = [a.lerp(b, 0.5) for a, b in zip(pts_le, pts_te)]
            for i in range(len(fs) - 1):
                fm = 0.5 * (fs[i] + fs[i + 1])
                is_tip = fm > 1 - P['tip_frac']
                front_m = MI['tip'] if is_tip else MI['wing']
                back_m = MI['tip'] if (is_tip or (P['rear_dark'] and fm > 0.12)) else MI['wing']
                q1 = [pts_le[i], pts_le[i + 1], pts_md[i + 1], pts_md[i]]
                q2 = [pts_md[i], pts_md[i + 1], pts_te[i + 1], pts_te[i]]
                if side < 0:
                    q1 = q1[::-1]; q2 = q2[::-1]
                mb.poly(q1, front_m); mb.poly(q2, back_m)
            nf = W_.get('fingers', 0)
            if nf:
                a_, b_ = pts_le[-1], pts_te[-1]
                for k in range(nf):
                    t = (k + 0.5) / nf
                    rootp = a_.lerp(b_, t)
                    ang = -0.15 - 0.9 * t
                    dirv = Vector((side * math.cos(ang), math.sin(ang), 0))
                    L = 0.1 * s * (1.0 - 0.3 * abs(t - 0.4))
                    perp = Vector((-dirv.y, dirv.x, 0)) * 0.012 * s
                    q = [rootp - perp, rootp + perp, rootp + dirv * L + perp * 0.4, rootp + dirv * L - perp * 0.4]
                    mb.poly(q if side > 0 else q[::-1], MI['tip'])
        else:
            # folded wing: a flat leaf-shaped panel along the flank, tips at the rear
            L = bl * 2.1
            c0 = O + Vector((side * bw * 0.85, bl * 0.45, bh * 0.35))
            pts = [c0, c0 + Vector((side * 0.012 * s, -L * 0.35, bh * 0.15)), c0 + Vector((side * 0.008 * s, -L, bh * 0.1)),
                   c0 + Vector((0, -L * 0.6, -bh * 0.35)), c0 + Vector((0, -L * 0.1, -bh * 0.4))]
            mb.poly(pts if side > 0 else pts[::-1], MI['wing'])
            tp = [pts[1], pts[2], pts[3]]
            mb.poly([p + Vector((side * 0.002 * s, 0, 0)) for p in (tp if side > 0 else tp[::-1])], MI['tip'])
        w_ = mb.obj(name + '_w%d' % side, mats_list, collection)
        w_.parent = root
        wings.append(w_)
    root['tk_species'] = species
    return root, wings


def _flap(wings, flap_hz, fps, amp_deg, phase=0.0):
    for i, w_ in enumerate(wings):
        w_.rotation_euler = (0, 0, 0)
        w_.keyframe_insert('rotation_euler', index=1, frame=1)
        for fc in fcurves_of(w_):
            md = fc.modifiers.new('FNGENERATOR'); md.function_type = 'SIN'
            md.amplitude = math.radians(amp_deg) * (1 if i else -1)
            md.phase_multiplier = 2 * math.pi * flap_hz / fps
            md.phase_offset = phase
            md.use_additive = True


def fly_circle(root, wings, center, radius, height, period_s=20.0, fps=24, phase=0.0, flap_hz=2.5,
               glide=False, total_frames=1500, amp_deg=None, flap_phase=0.0):
    """Bird circling (kites/gulls/storks on thermals). Uses keyframed angle via an empty pivot.
    Ground speed = 2*pi*radius/period_s; keep it near the species cruise speed."""
    piv = bpy.data.objects.new(root.name + '_piv', None); link(piv)
    piv.location = (center[0], center[1], height)
    root.parent = piv
    root.location = (radius, 0, 0)
    root.rotation_euler = (0, -0.25, 0)     # bank into the (counter-clockwise) turn
    piv.rotation_euler = (0, 0, phase)
    piv.keyframe_insert('rotation_euler', index=2, frame=0)
    piv.rotation_euler = (0, 0, phase + 2 * math.pi * total_frames / (period_s * fps))
    piv.keyframe_insert('rotation_euler', index=2, frame=total_frames)
    _linear_fcurves(piv)
    _flap(wings, flap_hz, fps, amp_deg if amp_deg is not None else (10 if glide else 35), flap_phase)
    return piv


def fly_line(root, wings, p0, p1, frames, flap_hz=3.0, fps=24, start=1, amp_deg=35, flap_phase=0.0):
    """Straight flight p0 -> p1 in `frames` frames, head (+Y) along the path.
    Speed = |p1 - p0| * fps / frames: keep it near the cruise speed (10-15 m/s waders and gulls)."""
    root.location = p0; root.keyframe_insert('location', frame=start)
    root.location = p1; root.keyframe_insert('location', frame=start + frames)
    d = Vector(p1) - Vector(p0)
    pitch = math.atan2(d.z, max(1e-6, math.hypot(d.x, d.y)))
    root.rotation_euler = (pitch * 0.5, 0, math.atan2(-d.x, d.y))
    _linear_fcurves(root)
    _flap(wings, flap_hz, fps, amp_deg, flap_phase)


def flock(species, n, center, heading=0.0, mode='v', frames=240, fps=24, start=1, speed=None, spacing=None,
          span=None, seed=0, collection=None, radius=None, period_s=None, spread=None, total_frames=1500,
          name=None):
    """Small group of birds of one species; returns [(root, wings), ...].

    center: (x, y, z). For flying modes the leader passes `center` at the middle of the shot.
    heading: flight direction, degrees counter-clockwise from +X (or an (dx, dy) vector).
    mode: 'v' (skein / V: geese, ibis, storks), 'line' (echelon file), 'loose' (doves, gulls),
          'circle' (soaring on a thermal around center, radius default 25-40 m),
          'raft' (pose='sit' on the water at center z: ducks, geese), 'stand' (on the ground: egrets).
    speed: m/s (default the species cruise speed); spacing: m between birds (default ~1.2 spans)."""
    rnd = random.Random(seed)
    P = BIRD_SPECIES[species]
    sp = span or P['span']
    v = speed or P['speed']
    nm = name or species.capitalize()
    spacing = spacing or sp * 1.3
    if isinstance(heading, (tuple, list)):
        dv = Vector((heading[0], heading[1], 0)).normalized()
    else:
        dv = Vector((math.cos(math.radians(heading)), math.sin(math.radians(heading)), 0))
    pv = Vector((-dv.y, dv.x, 0))
    c = Vector(center)
    out = []
    for i in range(n):
        if mode in ('raft', 'stand'):
            r_ = spread or max(2.0, math.sqrt(n) * sp * 1.2)
            a = rnd.uniform(0, 2 * math.pi); rr = r_ * math.sqrt(rnd.random())
            root, wings = make_bird('%s%d' % (nm, i), sp * rnd.uniform(0.92, 1.08), collection=collection,
                                    species=species, pose='sit' if mode == 'raft' else 'stand')
            p = c + Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
            yaw = rnd.uniform(0, 2 * math.pi)
            if mode == 'raft':
                # slow drift and bobbing
                drift = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * 0.12 * total_frames / fps
                root.location = p; root.rotation_euler = (0, 0, yaw)
                root.keyframe_insert('location', frame=start); root.keyframe_insert('rotation_euler', index=2, frame=start)
                root.location = p + drift; root.rotation_euler = (0, 0, yaw + rnd.uniform(-1.5, 1.5))
                root.keyframe_insert('location', frame=start + total_frames)
                root.keyframe_insert('rotation_euler', index=2, frame=start + total_frames)
                for fc in fcurves_of(root):
                    if fc.data_path == 'location' and fc.array_index == 2:
                        md = fc.modifiers.new('FNGENERATOR'); md.function_type = 'SIN'
                        md.amplitude = 0.02 * sp; md.phase_multiplier = 2 * math.pi * 0.4 / fps
                        md.phase_offset = rnd.uniform(0, 6.28); md.use_additive = True
            else:
                root.location = p; root.rotation_euler = (0, 0, yaw)
            out.append((root, wings))
            continue
        root, wings = make_bird('%s%d' % (nm, i), sp * rnd.uniform(0.94, 1.06), collection=collection, species=species)
        if mode == 'circle':
            rad = radius or rnd.uniform(25, 40)
            per = period_s or 2 * math.pi * rad / v
            fly_circle(root, wings, (c.x + rnd.gauss(0, rad * 0.15), c.y + rnd.gauss(0, rad * 0.15)),
                       rad * rnd.uniform(0.85, 1.15), c.z + rnd.uniform(-0.15, 0.15) * rad, per, fps,
                       phase=2 * math.pi * i / n + rnd.uniform(-0.3, 0.3), flap_hz=P['flap_hz'] * 0.6,
                       glide=species in ('kite', 'stork', 'gull'), total_frames=total_frames,
                       flap_phase=rnd.uniform(0, 6.28))
            out.append((root, wings))
            continue
        if mode == 'v':
            k = (i + 1) // 2; sd = 1 if i % 2 else -1
            off = -dv * k * spacing * 0.8 + pv * sd * k * spacing * 0.75
        elif mode == 'line':
            off = -dv * i * spacing * 0.75 + pv * i * spacing * 0.6
        else:
            off = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), 0)) * spacing * math.sqrt(n) * 0.7
        off += Vector((rnd.gauss(0, 0.08), rnd.gauss(0, 0.08), rnd.gauss(0, 0.1))) * spacing
        L = v * frames / fps
        vi = v * rnd.uniform(0.97, 1.03) if mode == 'loose' else v
        Li = vi * frames / fps
        p0 = c + off - dv * L / 2
        p1 = p0 + dv * Li
        fly_line(root, wings, tuple(p0), tuple(p1), frames, flap_hz=P['flap_hz'] * rnd.uniform(0.92, 1.08), fps=fps,
                 start=start, amp_deg=P['amp'], flap_phase=rnd.uniform(0, 6.28))
        out.append((root, wings))
    return out


# ----------------------------------------------------------------------------
# quadrupeds (donkey, Egyptian long-horned cattle, fallow deer)
# ----------------------------------------------------------------------------
# Local frame: front = -Y (as the human figures), up = +Z, the animal's left = +X.
# Each make_* returns a Quadruped rig: rig.root (empty to place / animate), rig.body, rig.neck,
# rig.head, rig.tail and rig.legs = {'LH','LF','RH','RF': (upper, lower)} pivot meshes.
# Animate with walk_quadruped(rig, path, ...) and graze(rig, f0, f1, ...); calls over different
# frame ranges merge, so walk 1-120 / graze 120-400 / walk 400-500 works.

class Quadruped:
    def __init__(self, root, body, neck, head, tail, legs, u, kind, walk_speed):
        self.root = root; self.body = body; self.neck = neck; self.head = head; self.tail = tail
        self.legs = legs; self.u = u; self.kind = kind; self.walk_speed = walk_speed
        self.parts = []


# lateral-sequence walk: footfalls LH, LF, RH, RF evenly spaced
WALK_PHASE = {'LH': 0.0, 'LF': math.pi / 2, 'RH': math.pi, 'RF': 3 * math.pi / 2}


def _skin_part(name, verts, edges, radii, mat_, collection=None, subdiv=1):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], edges, [])
    ob = bpy.data.objects.new(name, me)
    link(ob, collection)
    sk = ob.modifiers.new('skin', 'SKIN')
    sk.use_smooth_shade = True
    for i, r in enumerate(radii):
        me.skin_vertices[0].data[i].radius = (r[0], r[1]) if isinstance(r, (tuple, list)) else (r, r)
    me.skin_vertices[0].data[0].use_root = True
    if subdiv:
        ss = ob.modifiers.new('sub', 'SUBSURF'); ss.levels = subdiv; ss.render_levels = subdiv
    me.materials.append(mat_)
    return ob


def _chain(name, pts, radii, mat_, collection=None, subdiv=1):
    return _skin_part(name, pts, [(i, i + 1) for i in range(len(pts) - 1)], radii, mat_, collection, subdiv)


def _coat_mat(name, base, layers=(), rough=0.82, var=0.12, var_scale=6.0, sheen=0.0):
    """Coat material: base colour with layered object-space masks.
    layer: dict(color=hex, conds=[(axis, lo, hi, soft)], spots=None|(scale, radius), patches=None|(scale, thr),
                invert=False). axis: 'x','y','z','ax' (|x|),'r' (distance from origin); every cond is a
    smooth band lo..hi; all conds multiply. spots: Voronoi spots; patches: noise blotches (piebald)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = _new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.3
    if sheen > 0:
        try:
            p.inputs['Sheen Weight'].default_value = sheen
        except Exception:
            pass
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    ax = n.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; L.new(sep.outputs['X'], ax.inputs[0])
    sock = {'x': sep.outputs['X'], 'y': sep.outputs['Y'], 'z': sep.outputs['Z'], 'ax': ax.outputs[0],
            'r': ln.outputs['Value']}
    # base with variation
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = var_scale
    nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    bc = hexc(base)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mr = n.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'], mr.inputs['Value'])
    mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = var
    L.new(mr.outputs['Result'], mx.inputs['Factor'])
    mx.inputs['A'].default_value = bc
    mx.inputs['B'].default_value = (bc[0] * 0.7, bc[1] * 0.68, bc[2] * 0.66, 1)
    col = mx.outputs['Result']
    def band(s, lo, hi, soft):
        a = n.new('ShaderNodeMapRange'); a.interpolation_type = 'SMOOTHSTEP'
        a.inputs['From Min'].default_value = lo - soft; a.inputs['From Max'].default_value = lo + soft
        L.new(s, a.inputs['Value'])
        b = n.new('ShaderNodeMapRange'); b.interpolation_type = 'SMOOTHSTEP'
        b.inputs['From Min'].default_value = hi - soft; b.inputs['From Max'].default_value = hi + soft
        b.inputs['To Min'].default_value = 1.0; b.inputs['To Max'].default_value = 0.0
        L.new(s, b.inputs['Value'])
        mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
        L.new(a.outputs['Result'], mm.inputs[0]); L.new(b.outputs['Result'], mm.inputs[1])
        return mm.outputs[0]
    for ly in layers:
        fac = None
        for (axn, lo, hi, soft) in ly.get('conds', []):
            f = band(sock[axn], lo, hi, soft)
            if fac is None:
                fac = f
            else:
                mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
                L.new(fac, mm.inputs[0]); L.new(f, mm.inputs[1]); fac = mm.outputs[0]
        extra = None
        if ly.get('spots'):
            sc, rad = ly['spots']
            vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = sc
            vo.inputs['Randomness'].default_value = 0.8
            L.new(tc.outputs['Object'], vo.inputs['Vector'])
            a = n.new('ShaderNodeMapRange')
            a.inputs['From Min'].default_value = rad * 0.7; a.inputs['From Max'].default_value = rad
            a.inputs['To Min'].default_value = 1.0; a.inputs['To Max'].default_value = 0.0
            L.new(vo.outputs['Distance'], a.inputs['Value'])
            extra = a.outputs['Result']
        if ly.get('patches'):
            sc, thr = ly['patches']
            pn = n.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = sc
            pn.inputs['Detail'].default_value = 3; pn.inputs['Roughness'].default_value = 0.45
            try:
                pn.inputs['W'].default_value = ly.get('seed', 0.0)
                pn.noise_dimensions = '4D'
            except Exception:
                pass
            L.new(tc.outputs['Object'], pn.inputs['Vector'])
            a = n.new('ShaderNodeMapRange')
            a.inputs['From Min'].default_value = thr - 0.02; a.inputs['From Max'].default_value = thr + 0.02
            L.new(pn.outputs['Fac'], a.inputs['Value'])
            extra = a.outputs['Result']
        if extra is not None:
            if fac is None:
                fac = extra
            else:
                mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
                L.new(fac, mm.inputs[0]); L.new(extra, mm.inputs[1]); fac = mm.outputs[0]
        if fac is None:
            continue
        if ly.get('invert'):
            iv = n.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0
            L.new(fac, iv.inputs[1]); fac = iv.outputs[0]
        m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'
        L.new(fac, m2.inputs['Factor']); L.new(col, m2.inputs['A'])
        m2.inputs['B'].default_value = hexc(ly['color'])
        col = m2.outputs['Result']
    L.new(col, p.inputs['Base Color'])
    _finish_material(m, p.outputs[0], True)
    return m


def _hoof(name, r, h, mat_, parent, loc, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=10, radius1=r * 1.1, radius2=r * 0.85, depth=h, cap_ends=True,
                          matrix=Matrix.Translation((0, -r * 0.15, h / 2)))
    ob = bm_to_obj(name, bm, mat_, collection, smooth=True)
    ob.parent = parent; ob.location = loc
    return ob


def _quad_legs(name, u, body, spec, m_up, m_low, m_hoof, collection=None):
    """spec: dict(front_y, hind_y, half_w, hip_z, knee_z, fet_z, hoof_h, r_up, r_knee, r_low, r_fet, hock_back)."""
    legs = {}
    for key in ('LH', 'LF', 'RH', 'RF'):
        sx = 1 if key[0] == 'L' else -1
        hind = key[1] == 'H'
        y0 = spec['hind_y' if hind else 'front_y'] * u
        hip = Vector((sx * spec['half_w'] * u, y0, spec['hip_z'] * u))
        kz = spec['knee_z'] * u
        rk = spec['r_knee'] * u; ru = spec['r_up'] * u
        # chains overlap at the joints (skin + subsurf rounds and shrinks chain ends)
        if hind:
            knee = Vector((0, spec['hock_back'] * u, kz - hip.z))
            upts = [(0, 0.01 * u, ru * 0.8), (0, 0, 0), (0, -0.05 * u, (kz - hip.z) * 0.45), tuple(knee),
                    tuple(knee + Vector((0, 0.005 * u, -rk * 1.1)))]
            urad = [(ru * 1.2, ru * 1.3), (ru * 1.35, ru * 1.55), (ru * 0.95, ru * 1.05), (rk, rk * 1.1), (rk * 0.9,) * 2]
        else:
            knee = Vector((0, -0.01 * u, kz - hip.z))
            upts = [(0, 0, ru * 0.8), (0, 0, 0), (0, -0.01 * u, (kz - hip.z) * 0.5), tuple(knee),
                    tuple(knee + Vector((0, 0, -rk * 1.1)))]
            urad = [(ru, ru * 1.2), (ru * 1.1, ru * 1.35), (ru * 0.8, ru * 0.9), (rk, rk), (rk * 0.9,) * 2]
        up = _chain(name + '_' + key + 'u', upts, urad, m_up, collection)
        up.parent = body; up.location = hip
        fz = spec['fet_z'] * u
        hh = spec['hoof_h'] * u
        lpts = [(0, 0, rk * 1.1), (0, 0, 0), (0, 0.0, (fz - kz) * 0.5), (0, 0.0, fz - kz),
                (0, -0.025 * u, hh - kz + 0.01 * u), (0, -0.03 * u, hh * 0.5 - kz)]
        lrad = [rk * 0.9, rk * 0.95, spec['r_low'] * u, spec['r_fet'] * u, spec['r_low'] * u * 0.9, spec['r_low'] * u * 0.85]
        lo = _chain(name + '_' + key + 'l', lpts, lrad, m_low, collection)
        lo.parent = up; lo.location = knee
        _hoof(name + '_' + key + 'h', spec['r_low'] * u * 0.95, hh, m_hoof, lo, (0, -0.025 * u, -kz), collection)
        legs[key] = (up, lo)
    return legs


def _ear(name, base, d, length, width, mat_, parent, collection=None, inner=None):
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 1, 0)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    mb = _MB()
    pts = [Vector(base) + d * length * t + side * width * math.sin(math.pi * min(1.0, t * 1.05)) * (1 - 0.3 * t)
           for t in (0, 0.25, 0.5, 0.75, 1.0)]
    pts2 = [Vector(base) + d * length * t - side * width * math.sin(math.pi * min(1.0, t * 1.05)) * (1 - 0.3 * t)
            for t in (0, 0.25, 0.5, 0.75, 1.0)]
    cup = d.cross(side).normalized() * width * 0.35
    mid = [Vector(base) + d * length * t + cup * math.sin(math.pi * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    mb.ribbon(pts, mid, 0); mb.ribbon(mid, pts2, 0)
    ob = mb.obj(name, [mat_], collection, smooth=True)
    ob.parent = parent
    return ob


def _finish_rig(name, root, body, neck, head, tail, legs, u, kind, speed, extra):
    rig = Quadruped(root, body, neck, head, tail, legs, u, kind, speed)
    rig.parts = extra
    root['tk_quadruped'] = kind
    return rig


def make_donkey(name, height=1.1, coat='#7A7066', pale='#CFC6B6', stripe='#2E2620', load=None, load_mat=None,
                collection=None, seed=0):
    """Egyptian (Nubian-type) donkey, height = withers height (m). Grey-dun coat with a dark dorsal
    stripe and shoulder cross, pale muzzle, eye ring and belly, long dark-tipped ears, upright mane,
    tufted tail, fetlocks and small upright hooves. load: None | 'panniers' | 'sacks'.
    Walk at ~1.1 m/s (loaded) with walk_quadruped(); lateral four-beat (LH, LF, RH, RF)."""
    u = height
    rnd = random.Random(seed)
    tag = '%s_%s' % (coat.lstrip('#'), int(u * 100))
    m_body = _coat_mat('tk_DonkeyCoat_' + tag, coat, [
        dict(color=pale, conds=[('z', -9, 0.66 * u, 0.04 * u)]),
        dict(color=stripe, conds=[('ax', -1, 0.022 * u, 0.008 * u), ('z', 0.95 * u, 9, 0.02 * u)]),
        dict(color=stripe, conds=[('y', -0.33 * u, -0.27 * u, 0.008 * u), ('z', 0.86 * u, 9, 0.02 * u)]),
    ])
    m_leg = _coat_mat('tk_DonkeyLeg_' + tag, coat, [dict(color=pale, conds=[('z', -9, -0.22 * u, 0.08 * u)])])
    m_low = _coat_mat('tk_DonkeyLow_' + tag, pale, [dict(color='#5A4E44', conds=[('z', -9, -0.24 * u, 0.03 * u)])])
    m_head = _coat_mat('tk_DonkeyHead_' + tag, coat, [dict(color=pale, conds=[('r', 0.3 * u, 9, 0.03 * u)]),
                                                       dict(color='#2E2824', conds=[('r', 0.41 * u, 9, 0.01 * u),
                                                                                    ('z', -9, -0.27 * u, 0.01 * u)])])
    m_neck = _coat_mat('tk_DonkeyNeck_' + tag, coat, [dict(color=pale, conds=[('z', -9, 0.1 * u, 0.05 * u),
                                                                             ('y', -9, -0.08 * u, 0.04 * u)])])
    m_ear = _coat_mat('tk_DonkeyEar_' + tag, coat, [dict(color='#2A221C', conds=[('r', 0.2 * u, 9, 0.02 * u)])])
    m_dark = _tk_mat('tk_DonkeyMane', '#3A3029', rough=0.9, bump=0.3, bump_scale=200)
    m_hoof = _tk_mat('tk_Hoof', '#2B2520', rough=0.6)
    root = bpy.data.objects.new(name, None); link(root, collection)
    body = _skin_part(name + '_body',
                      [(0, 0.52 * u, 0.90 * u), (0, 0.40 * u, 0.83 * u), (0, 0.15 * u, 0.80 * u), (0, -0.08 * u, 0.79 * u),
                       (0, -0.29 * u, 0.82 * u), (0, -0.42 * u, 0.80 * u)],
                      [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)],
                      [(0.09 * u, 0.09 * u), (0.18 * u, 0.18 * u), (0.2 * u, 0.2 * u), (0.21 * u, 0.22 * u),
                       (0.17 * u, 0.2 * u), (0.12 * u, 0.15 * u)], m_body, collection)
    body.parent = root
    neck = _chain(name + '_neck', [(0, 0.06 * u, -0.02 * u), (0, 0, 0), (0, -0.1 * u, 0.2 * u), (0, -0.22 * u, 0.42 * u),
                                   (0, -0.27 * u, 0.5 * u)],
                  [(0.13 * u, 0.16 * u), (0.13 * u, 0.17 * u), (0.09 * u, 0.13 * u), (0.065 * u, 0.075 * u),
                   (0.058 * u, 0.062 * u)], m_neck, collection)
    neck.parent = body; neck.location = (0, -0.40 * u, 0.76 * u)
    # mane: short upright dark crest
    mb = _MB()
    crest = [Vector((0, 0.04 * u, 0.2 * u)), Vector((0, -0.08 * u, 0.36 * u)), Vector((0, -0.22 * u, 0.55 * u))]
    mb.ribbon(crest, [c + Vector((0, 0.02 * u, 0.035 * u)) for c in crest], 0)
    mane = mb.obj(name + '_mane', [m_dark], collection); mane.parent = neck
    head = _chain(name + '_head', [(0, 0, 0), (0, -0.1 * u, -0.06 * u), (0, -0.25 * u, -0.2 * u), (0, -0.33 * u, -0.28 * u)],
                  [(0.065 * u, 0.07 * u), (0.075 * u, 0.08 * u), (0.06 * u, 0.065 * u), (0.055 * u, 0.06 * u)],
                  m_head, collection)
    head.parent = neck; head.location = (0, -0.27 * u, 0.5 * u)
    ears = []
    for sx in (-1, 1):
        ears.append(_ear(name + '_ear%d' % sx, (sx * 0.035 * u, 0.02 * u, 0.04 * u),
                         (sx * 0.35, 0.45, 1.0), 0.27 * u, 0.045 * u, m_ear, head, collection))
    eyes = bmesh.new()
    for sx in (-1, 1):
        bmesh.ops.create_uvsphere(eyes, u_segments=8, v_segments=5, radius=0.014 * u,
                                  matrix=Matrix.Translation((sx * 0.06 * u, -0.1 * u, -0.03 * u)))
    eo = bm_to_obj(name + '_eyes', eyes, _tk_mat('tk_Eye', '#0E0B09', rough=0.2), collection, smooth=True)
    eo.parent = head
    tail = _chain(name + '_tail', [(0, 0, 0), (0, 0.06 * u, -0.15 * u), (0, 0.08 * u, -0.4 * u), (0, 0.08 * u, -0.5 * u)],
                  [0.022 * u, 0.016 * u, 0.012 * u, 0.03 * u], m_dark, collection)
    tail.parent = body; tail.location = (0, 0.53 * u, 0.9 * u)
    legs = _quad_legs(name, u, body, dict(front_y=-0.3, hind_y=0.38, half_w=0.085, hip_z=0.78, knee_z=0.40, fet_z=0.11,
                                          hoof_h=0.055, r_up=0.07, r_knee=0.042, r_low=0.033, r_fet=0.045,
                                          hock_back=0.1), m_leg, m_low, m_hoof, collection)
    extra = [mane, eo] + ears
    if load:
        lm = load_mat or _tk_mat('tk_Pannier', '#9A7A48', rough=0.9, bump=0.4, bump_scale=60)
        cm = _tk_mat('tk_SaddleCloth', '#7A3A28', rough=0.95)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0.05 * u, 1.0 * u)) @
                              Matrix.Diagonal((0.36 * u, 0.42 * u, 0.04 * u, 1)))
        cl = bm_to_obj(name + '_cloth', bm, cm, collection); cl.parent = body
        bm = bmesh.new()
        for sx in (-1, 1):
            if load == 'panniers':
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((sx * 0.27 * u, 0.05 * u, 0.82 * u)) @
                                      Matrix.Diagonal((0.16 * u, 0.4 * u, 0.32 * u, 1)))
            else:
                _ellipsoid_bm(bm, Vector((sx * 0.26 * u, 0.05 * u, 0.86 * u)), (0.1 * u, 0.22 * u, 0.17 * u), 10)
        if load != 'panniers':
            _ellipsoid_bm(bm, Vector((0, 0.05 * u, 1.08 * u)), (0.12 * u, 0.2 * u, 0.08 * u), 10)
        lo_ = bm_to_obj(name + '_load', bm, lm, collection, smooth=load != 'panniers'); lo_.parent = body
        extra += [cl, lo_]
    return _finish_rig(name, root, body, neck, head, tail, legs, u, 'donkey', 1.1, extra)


CATTLE_COATS = {
    'pied': ('#F0EBE0', [dict(color='#1C1916', patches=(1.4, 0.5))]),
    'redpied': ('#EEE6D8', [dict(color='#6E3320', patches=(1.4, 0.5))]),
    'red': ('#6A3520', []),
    'black': ('#221E1B', []),
    'white': ('#E8E2D4', []),
    'dun': ('#B89A70', []),
}


def make_cattle(name, height=1.3, coat='pied', horn_len=1.0, collection=None, seed=0):
    """Egyptian long-horned cattle (Old Kingdom type), height = withers height (m).
    Deep barrel, low dewlap, slight hump, long tufted tail, wide lyre-shaped horns (horn_len scales
    them; 1.0 ~ 0.8 m each). coat: 'pied' (black on white), 'redpied', 'red', 'black', 'white', 'dun'.
    Walks ~1.0 m/s (walk_quadruped), grazes (graze)."""
    u = height
    base, layers = CATTLE_COATS.get(coat, CATTLE_COATS['red'])
    layers = [dict(l, seed=float(seed % 17)) for l in layers]
    tag = '%s_%d_%d' % (coat, int(u * 100), seed % 17)
    m_body = _coat_mat('tk_CattleCoat_' + tag, base, layers, var=0.1)
    m_head = _coat_mat('tk_CattleHead_' + tag, base, layers + [dict(color='#3A2C26', conds=[('r', 0.36 * u, 9, 0.02 * u)])])
    m_hoof = _tk_mat('tk_Hoof', '#2B2520', rough=0.6)
    m_horn = _coat_mat('tk_Horn', '#D9CCB0', [dict(color='#5A4A3A', conds=[('ax', 0.4 * 1.3, 9, 0.04)])], rough=0.45)
    m_tuft = _tk_mat('tk_CattleTuft', '#2A221C', rough=0.9)
    root = bpy.data.objects.new(name, None); link(root, collection)
    body = _skin_part(name + '_body',
                      [(0, 0.55 * u, 0.85 * u), (0, 0.45 * u, 0.78 * u), (0, 0.2 * u, 0.74 * u), (0, -0.05 * u, 0.72 * u),
                       (0, -0.3 * u, 0.74 * u), (0, -0.44 * u, 0.68 * u), (0, -0.3 * u, 0.98 * u)],
                      [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (4, 6)],
                      [(0.1 * u, 0.1 * u), (0.21 * u, 0.2 * u), (0.24 * u, 0.25 * u), (0.26 * u, 0.28 * u),
                       (0.22 * u, 0.27 * u), (0.14 * u, 0.2 * u), (0.08 * u, 0.06 * u)], m_body, collection)
    body.parent = root
    neck = _chain(name + '_neck', [(0, 0.1 * u, 0.02 * u), (0, 0, 0), (0, -0.18 * u, 0.1 * u), (0, -0.33 * u, 0.18 * u),
                                   (0, -0.37 * u, 0.2 * u)],
                  [(0.18 * u, 0.21 * u), (0.17 * u, 0.2 * u), (0.13 * u, 0.15 * u), (0.1 * u, 0.11 * u), (0.09 * u, 0.1 * u)],
                  m_body, collection)
    neck.parent = body; neck.location = (0, -0.42 * u, 0.7 * u)
    dew = _chain(name + '_dewlap', [(0, 0.04 * u, -0.1 * u), (0, -0.1 * u, -0.1 * u), (0, -0.22 * u, -0.04 * u)],
                 [(0.035 * u, 0.06 * u), (0.03 * u, 0.06 * u), (0.025 * u, 0.03 * u)], m_body, collection)
    dew.parent = neck
    head = _chain(name + '_head', [(0, 0, 0), (0, -0.08 * u, -0.06 * u), (0, -0.24 * u, -0.22 * u), (0, -0.32 * u, -0.3 * u)],
                  [(0.1 * u, 0.09 * u), (0.095 * u, 0.09 * u), (0.075 * u, 0.07 * u), (0.075 * u, 0.065 * u)],
                  m_head, collection)
    head.parent = neck; head.location = (0, -0.36 * u, 0.2 * u)
    hl = horn_len * u / 1.3
    bmh = bmesh.new()
    for sx in (-1, 1):
        pts = [Vector((sx * 0.06 * u, 0.02 * u, 0.04 * u)), Vector((sx * 0.22 * hl, 0.05 * hl, 0.12 * hl)),
               Vector((sx * 0.36 * hl, 0.08 * hl, 0.32 * hl)), Vector((sx * 0.40 * hl, 0.06 * hl, 0.52 * hl)),
               Vector((sx * 0.47 * hl, 0.03 * hl, 0.66 * hl))]
        _ptube(bmh, pts, [0.045 * u, 0.035 * u, 0.027 * u, 0.017 * u, 0.006 * u], 8, cap=True)
    horns = bm_to_obj(name + '_horns', bmh, m_horn, collection, smooth=True); horns.parent = head
    ears = [_ear(name + '_ear%d' % sx, (sx * 0.08 * u, 0.0, -0.02 * u), (sx * 1.0, 0.2, -0.15), 0.13 * u, 0.04 * u,
                 m_body, head, collection) for sx in (-1, 1)]
    eyes = bmesh.new()
    for sx in (-1, 1):
        bmesh.ops.create_uvsphere(eyes, u_segments=8, v_segments=5, radius=0.016 * u,
                                  matrix=Matrix.Translation((sx * 0.085 * u, -0.08 * u, -0.04 * u)))
    eo = bm_to_obj(name + '_eyes', eyes, _tk_mat('tk_Eye', '#0E0B09', rough=0.2), collection, smooth=True)
    eo.parent = head
    tail = _chain(name + '_tail', [(0, 0, 0), (0, 0.04 * u, -0.2 * u), (0, 0.05 * u, -0.5 * u), (0, 0.05 * u, -0.62 * u)],
                  [0.025 * u, 0.016 * u, 0.012 * u, 0.035 * u], m_body, collection)
    tail.parent = body; tail.location = (0, 0.6 * u, 0.86 * u)
    tuft = bmesh.new()
    _ellipsoid_bm(tuft, Vector((0, 0.05 * u, -0.62 * u)), (0.035 * u, 0.035 * u, 0.08 * u), 8)
    to = bm_to_obj(name + '_tuft', tuft, m_tuft, collection, smooth=True); to.parent = tail
    legs = _quad_legs(name, u, body, dict(front_y=-0.32, hind_y=0.43, half_w=0.12, hip_z=0.7, knee_z=0.34, fet_z=0.1,
                                          hoof_h=0.06, r_up=0.09, r_knee=0.05, r_low=0.04, r_fet=0.05, hock_back=0.08),
                      m_body, m_body, m_hoof, collection)
    return _finish_rig(name, root, body, neck, head, tail, legs, u, 'cattle', 1.0, [dew, horns, eo, to] + ears)


def make_deer(name, height=0.9, sex='buck', coat='#84492A', collection=None, seed=0):
    """Fallow deer (Dama dama), height = shoulder height (buck ~0.9 m, doe ~0.8 m).
    Deep body and short neck; summer coat chestnut with white spots on the upper flanks, dark dorsal
    line, white belly, white rump patch edged in black, black-topped white tail; broad leaf-shaped
    ears. sex='buck' adds palmate antlers (clean, Aug-Mar) with brow and trez tines and a palm with
    spellers along its rear edge. Walks ~1.3 m/s; graze() for feeding."""
    u = height
    tag = '%s_%d' % (coat.lstrip('#'), int(u * 100))
    m_body = _coat_mat('tk_FallowCoat_' + tag, coat, [
        dict(color='#F2EADA', spots=(9.0 / u, 0.16), conds=[('z', 0.72 * u, 0.94 * u, 0.02 * u), ('ax', 0.03 * u, 9, 0.01 * u),
                                                            ('y', -0.36 * u, 0.42 * u, 0.02 * u)]),
        dict(color='#4A2814', conds=[('ax', -1, 0.025 * u, 0.008 * u), ('z', 0.95 * u, 9, 0.02 * u)]),
        dict(color='#EDE4D2', conds=[('z', -9, 0.66 * u, 0.03 * u)]),
        dict(color='#1A1410', conds=[('y', 0.4 * u, 9, 0.012 * u), ('ax', -1, 0.13 * u, 0.012 * u), ('z', 0.6 * u, 1.0 * u, 0.015 * u)]),
        dict(color='#F4EFE6', conds=[('y', 0.44 * u, 9, 0.012 * u), ('ax', -1, 0.1 * u, 0.012 * u), ('z', 0.62 * u, 0.94 * u, 0.015 * u)]),
    ], var=0.08)
    m_leg = _coat_mat('tk_FallowLeg_' + tag, coat, [dict(color='#5E3A20', conds=[('z', -9, -0.3 * u, 0.04 * u)])])
    m_neck = _coat_mat('tk_FallowNeck_' + tag, coat, [dict(color='#E4D8C2', conds=[('y', -9, -0.12 * u, 0.02 * u),
                                                                                  ('z', -9, 0.2 * u, 0.04 * u)])])
    m_head = _coat_mat('tk_FallowHead_' + tag, coat, [dict(color='#1C1410', conds=[('r', 0.27 * u, 9, 0.01 * u)]),
                                                       dict(color='#E8DFCC', conds=[('z', -9, -0.12 * u, 0.02 * u)])])
    m_hoof = _tk_mat('tk_DeerHoof', '#1E1A17', rough=0.5)
    m_ant = _tk_mat('tk_Antler', '#6A563E', rough=0.7, var=0.3, var_scale=14, var_color='#93805F', bump=0.2, bump_scale=40)
    m_tailw = _tk_mat('tk_DeerTailWhite', '#F4EFE6', rough=0.9)
    m_tailb = _tk_mat('tk_DeerTailBlack', '#16110E', rough=0.9)
    root = bpy.data.objects.new(name, None); link(root, collection)
    body = _skin_part(name + '_body',
                      [(0, 0.47 * u, 0.86 * u), (0, 0.40 * u, 0.82 * u), (0, 0.18 * u, 0.80 * u), (0, -0.05 * u, 0.79 * u),
                       (0, -0.27 * u, 0.81 * u), (0, -0.38 * u, 0.78 * u)],
                      [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)],
                      [(0.07 * u, 0.07 * u), (0.13 * u, 0.15 * u), (0.15 * u, 0.18 * u), (0.16 * u, 0.21 * u),
                       (0.14 * u, 0.2 * u), (0.1 * u, 0.14 * u)], m_body, collection)
    body.parent = root
    neck = _chain(name + '_neck', [(0, 0.05 * u, -0.02 * u), (0, 0, 0), (0, -0.1 * u, 0.15 * u), (0, -0.19 * u, 0.3 * u),
                                   (0, -0.21 * u, 0.36 * u)],
                  [(0.11 * u, 0.14 * u), (0.1 * u, 0.13 * u), (0.07 * u, 0.09 * u), (0.055 * u, 0.06 * u),
                   (0.05 * u, 0.05 * u)], m_neck, collection)
    neck.parent = body; neck.location = (0, -0.34 * u, 0.8 * u)
    head = _chain(name + '_head', [(0, 0, 0), (0, -0.07 * u, -0.04 * u), (0, -0.2 * u, -0.11 * u), (0, -0.27 * u, -0.14 * u)],
                  [(0.06 * u, 0.065 * u), (0.062 * u, 0.06 * u), (0.04 * u, 0.042 * u), (0.032 * u, 0.034 * u)],
                  m_head, collection)
    head.parent = neck; head.location = (0, -0.2 * u, 0.33 * u)
    ears = [_ear(name + '_ear%d' % sx, (sx * 0.04 * u, 0.02 * u, 0.03 * u), (sx * 0.9, 0.35, 0.45), 0.16 * u, 0.045 * u,
                 m_neck, head, collection) for sx in (-1, 1)]
    eyes = bmesh.new()
    for sx in (-1, 1):
        bmesh.ops.create_uvsphere(eyes, u_segments=8, v_segments=5, radius=0.016 * u,
                                  matrix=Matrix.Translation((sx * 0.05 * u, -0.07 * u, -0.01 * u)))
    eo = bm_to_obj(name + '_eyes', eyes, _tk_mat('tk_Eye', '#0E0B09', rough=0.2), collection, smooth=True)
    eo.parent = head
    extra = ears + [eo]
    if sex == 'buck':
        a = u / 0.9
        bma = bmesh.new()
        mb = _MB()
        for sx in (-1, 1):
            p0 = Vector((sx * 0.04 * a, 0.02 * a, 0.05 * a))
            beam = [p0, p0 + Vector((sx * 0.04, 0.03, 0.1)) * a, p0 + Vector((sx * 0.09, 0.07, 0.19)) * a,
                    p0 + Vector((sx * 0.12, 0.1, 0.24)) * a]
            _ptube(bma, beam, [0.024 * a, 0.02 * a, 0.018 * a, 0.016 * a], 7)
            bt = beam[0] + Vector((sx * 0.012, 0.0, 0.04)) * a                       # brow tine
            _ptube(bma, [bt, bt + Vector((sx * 0.02, -0.08, 0.04)) * a, bt + Vector((sx * 0.025, -0.13, 0.09)) * a],
                   [0.011 * a, 0.008 * a, 0.003 * a], 5, cap=True)
            tt = beam[1].lerp(beam[2], 0.6)                                           # trez tine
            _ptube(bma, [tt, tt + Vector((sx * 0.02, -0.07, 0.05)) * a], [0.009 * a, 0.003 * a], 5, cap=True)
            # palm: flat plate rising up/back/out from the beam top, spellers along the rear edge
            top = beam[-1]
            ad = (beam[-1] - beam[-2]).normalized()
            ad = (ad + Vector((sx * 0.25, 0.1, 0.6))).normalized()
            bd = Vector((sx * 0.45, 1.0, -0.15))
            bd = (bd - ad * bd.dot(ad)).normalized()
            outline = [(-0.03, -0.01), (0.06, -0.04), (0.2, -0.05), (0.32, -0.01), (0.3, 0.05), (0.35, 0.09),
                       (0.28, 0.11), (0.3, 0.17), (0.22, 0.17), (0.22, 0.24), (0.14, 0.2), (0.11, 0.26), (0.07, 0.17),
                       (0.0, 0.08)]
            pts = [top + (ad * u_ + bd * v_) * a for u_, v_ in outline]
            mb.poly(pts if sx > 0 else pts[::-1], 0)
        ant = bm_to_obj(name + '_antler', bma, m_ant, collection, smooth=True); ant.parent = head
        palm = mb.obj(name + '_palm', [m_ant], collection, smooth=True); palm.parent = head
        so = palm.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.018 * a; so.offset = 0.0
        extra += [ant, palm]
    # tail: black on top (the face looking back), white underneath
    tb = bmesh.new()
    _ellipsoid_bm(tb, Vector((0, 0.0, -0.09 * u)), (0.03 * u, 0.022 * u, 0.1 * u), 10)
    for f in tb.faces:
        f.material_index = 1 if f.normal.y > 0.35 else 0
    tail = bm_to_obj(name + '_tail', tb, [m_tailw, m_tailb], collection, smooth=True)
    tail.parent = body; tail.location = (0, 0.49 * u, 0.9 * u); tail.rotation_euler = (-0.15, 0, 0)
    legs = _quad_legs(name, u, body, dict(front_y=-0.27, hind_y=0.36, half_w=0.075, hip_z=0.8, knee_z=0.44, fet_z=0.12,
                                          hoof_h=0.05, r_up=0.067, r_knee=0.036, r_low=0.028, r_fet=0.034, hock_back=0.1),
                      m_leg, m_leg, m_hoof, collection)
    return _finish_rig(name, root, body, neck, head, tail, legs, u, 'deer', 1.3, extra)


SHEEP_FLEECE = {'cream': '#D9CDB4', 'white': '#E4DCCB', 'fawn': '#B89C74', 'brown': '#7A5A3E', 'dark': '#4A3A2E'}
GOAT_COATS = {'black': '#1E1A18', 'brown': '#5A3A26', 'red': '#7A4A2C', 'pied': '#1E1A18', 'grey': '#6A625A'}


def _wool(ob, u, strength=0.06, scale=0.07):
    """Lumpy fleece: cloud displacement after the skin/subsurf stack."""
    tex = bpy.data.textures.get('tk_WoolTex')
    if tex is None:
        tex = bpy.data.textures.new('tk_WoolTex', 'CLOUDS'); tex.noise_scale = scale; tex.noise_depth = 2
    d = ob.modifiers.new('wool', 'DISPLACE'); d.texture = tex; d.strength = strength * u; d.texture_coords = 'OBJECT'
    return ob


def make_sheep(name, height=0.7, fleece='cream', face=None, collection=None, seed=0, sheared=False):
    """Fat-tailed Near-Eastern sheep (Awassi type: Mesopotamia, Levant, Anatolia, Egypt), height =
    withers height (ewe ~0.65-0.7 m, ram ~0.75 m). Deep woolly barrel (lumpy fleece), slim dark
    legs, long Roman-nosed head, long droopy ears, and the broad fat tail hanging over the rump.
    fleece: 'cream' (default), 'white', 'fawn', 'brown', 'dark' or a hex colour; face: head / leg
    colour (default brown, cream sheep often have tan or dark heads). sheared=True: tight short
    fleece. Same rig as make_donkey / make_cattle / make_deer: walk_quadruped() (~0.9 m/s) and
    graze() work on it; kind 'sheep'."""
    u = height
    rnd = random.Random(seed)
    fc = SHEEP_FLEECE.get(fleece, fleece)
    face = face or rnd.choice(['#6A4630', '#7E5636', '#3A2A20', '#8A6A4A'])
    tag = '%s_%s_%d' % (fc.lstrip('#'), face.lstrip('#'), int(u * 100))
    m_wool = _coat_mat('tk_SheepWool_' + tag, fc, [dict(color='#8A7A62', conds=[('z', -9, 0.5 * u, 0.06 * u)])],
                       rough=0.95, var=0.28, var_scale=40.0 / max(u, 0.1), sheen=0.4)
    m_face = _coat_mat('tk_SheepFace_' + tag, face, [dict(color='#2A201A', conds=[('r', 0.25 * u, 9, 0.02 * u)])],
                       rough=0.75, var=0.1)
    m_leg = _coat_mat('tk_SheepLeg_' + tag, face, [], rough=0.8, var=0.12)
    m_hoof = _tk_mat('tk_DeerHoof', '#1E1A17', rough=0.5)
    root = bpy.data.objects.new(name, None); link(root, collection)
    w = 0.85 if sheared else 1.0
    body = _skin_part(name + '_body',
                      [(0, 0.46 * u, 0.72 * u), (0, 0.38 * u, 0.72 * u), (0, 0.15 * u, 0.7 * u), (0, -0.08 * u, 0.7 * u),
                       (0, -0.28 * u, 0.73 * u), (0, -0.4 * u, 0.76 * u)],
                      [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)],
                      [(0.16 * u * w, 0.16 * u * w), (0.29 * u * w, 0.28 * u * w), (0.33 * u * w, 0.32 * u * w),
                       (0.33 * u * w, 0.32 * u * w), (0.27 * u * w, 0.28 * u * w), (0.15 * u * w, 0.17 * u * w)],
                      m_wool, collection)
    body.parent = root
    if not sheared:
        _wool(body, u)
    neck = _chain(name + '_neck', [(0, 0.06 * u, -0.03 * u), (0, 0, 0), (0, -0.09 * u, 0.1 * u), (0, -0.15 * u, 0.2 * u),
                                   (0, -0.17 * u, 0.24 * u)],
                  [(0.13 * u * w, 0.15 * u * w), (0.12 * u * w, 0.14 * u * w), (0.085 * u, 0.1 * u), (0.06 * u, 0.065 * u),
                   (0.05 * u, 0.055 * u)], m_wool, collection)
    neck.parent = body; neck.location = (0, -0.38 * u, 0.76 * u)
    if not sheared:
        _wool(neck, u, 0.04)
    head = _chain(name + '_head', [(0, 0, 0), (0, -0.05 * u, -0.04 * u), (0, -0.13 * u, -0.11 * u), (0, -0.18 * u, -0.16 * u)],
                  [(0.06 * u, 0.068 * u), (0.058 * u, 0.07 * u), (0.046 * u, 0.058 * u), (0.038 * u, 0.045 * u)],
                  m_face, collection)
    head.parent = neck; head.location = (0, -0.16 * u, 0.22 * u)
    ears = [_ear(name + '_ear%d' % sx, (sx * 0.05 * u, 0.0, 0.02 * u), (sx * 0.6, 0.25, -1.0), 0.15 * u, 0.035 * u,
                 m_face, head, collection) for sx in (-1, 1)]
    eyes = bmesh.new()
    for sx in (-1, 1):
        bmesh.ops.create_uvsphere(eyes, u_segments=8, v_segments=5, radius=0.013 * u,
                                  matrix=Matrix.Translation((sx * 0.05 * u, -0.06 * u, -0.01 * u)))
    eo = bm_to_obj(name + '_eyes', eyes, _tk_mat('tk_Eye', '#0E0B09', rough=0.2), collection, smooth=True)
    eo.parent = head
    # fat tail: broad bilobed pad hanging over the rump, a short thin tip below
    tb = bmesh.new()
    for sx in (-1, 1):
        _ellipsoid_bm(tb, Vector((sx * 0.06 * u, 0.04 * u, -0.17 * u)), (0.1 * u, 0.075 * u, 0.17 * u), 10)
    _ellipsoid_bm(tb, Vector((0, 0.06 * u, -0.36 * u)), (0.025 * u, 0.025 * u, 0.06 * u), 8)
    tail = bm_to_obj(name + '_tail', tb, m_wool, collection, smooth=True)
    tail.parent = body; tail.location = (0, 0.47 * u, 0.82 * u)
    legs = _quad_legs(name, u, body, dict(front_y=-0.27, hind_y=0.33, half_w=0.1, hip_z=0.62, knee_z=0.33, fet_z=0.09,
                                          hoof_h=0.045, r_up=0.06, r_knee=0.028, r_low=0.022, r_fet=0.026, hock_back=0.07),
                      m_wool if not sheared else m_leg, m_leg, m_hoof, collection)
    return _finish_rig(name, root, body, neck, head, tail, legs, u, 'sheep', 0.9, ears + [eo])


def make_goat(name, height=0.7, coat='black', sex='female', horn_len=1.0, collection=None, seed=0):
    """Mediterranean / Levantine long-haired goat (black Bedouin / Mamber type), height = withers
    height (~0.65-0.75 m). Lean angular body with a skirt of long hair hanging from the flanks,
    long droopy ears, a beard, short upturned tail and scimitar horns sweeping up and back
    (sex='male': longer, heavier; horn_len scales them; 0 = polled). coat: 'black' (default),
    'brown', 'red', 'grey', 'pied' (black with white blotches) or a hex colour. Same rig as the other
    quadrupeds: walk_quadruped() (~1.0 m/s) and graze() work on it; kind 'goat'."""
    u = height
    rnd = random.Random(seed)
    cc = GOAT_COATS.get(coat, coat)
    layers = [dict(color='#E8E0D2', patches=(2.2, 0.56), seed=float(seed % 13))] if coat == 'pied' else []
    tag = '%s_%d_%d' % (coat.lstrip('#'), int(u * 100), seed % 13 if coat == 'pied' else 0)
    m_body = _coat_mat('tk_GoatCoat_' + tag, cc, layers, rough=0.88, var=0.2, var_scale=30.0, sheen=0.1)
    m_hair = _coat_mat('tk_GoatHair_' + tag, cc, layers, rough=0.8, var=0.3, var_scale=60.0, sheen=0.15)
    m_horn = _coat_mat('tk_GoatHorn', '#5E5244', [dict(color='#2E2822', conds=[('r', 0.2, 9, 0.05)])], rough=0.5)
    m_hoof = _tk_mat('tk_DeerHoof', '#1E1A17', rough=0.5)
    root = bpy.data.objects.new(name, None); link(root, collection)
    body = _skin_part(name + '_body',
                      [(0, 0.42 * u, 0.82 * u), (0, 0.36 * u, 0.8 * u), (0, 0.15 * u, 0.77 * u), (0, -0.08 * u, 0.77 * u),
                       (0, -0.28 * u, 0.8 * u), (0, -0.36 * u, 0.79 * u)],
                      [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)],
                      [(0.08 * u, 0.08 * u), (0.15 * u, 0.15 * u), (0.18 * u, 0.2 * u), (0.19 * u, 0.21 * u),
                       (0.16 * u, 0.19 * u), (0.1 * u, 0.13 * u)], m_body, collection)
    body.parent = root
    # long hair: a continuous ragged skirt hanging from the flanks and rump to below the belly line
    mb = _MB()
    top_l = []; mid_l = []; bot_l = []
    nring = 28
    for k in range(nring + 1):
        a = 2 * math.pi * k / nring
        ca, sa = math.cos(a), math.sin(a)
        y = (0.05 + 0.36 * sa) * u                       # ellipse around the barrel (front open under the neck)
        x = 0.19 * u * ca
        if sa < -0.75:
            y = (0.05 - 0.27) * u + (sa + 0.75) * 0.1 * u
        top_l.append((x * 0.8, y, 0.9 * u))
        mid_l.append((x * 1.12, y * 1.04, 0.7 * u))
        bot_l.append((x * 1.15, y * 1.06, (0.47 + (0.05 if k % 2 else -0.02) + rnd.uniform(-0.03, 0.03)) * u))
    mb.ribbon(top_l, mid_l, 0); mb.ribbon(mid_l, bot_l, 0)
    hair = mb.obj(name + '_hair', [m_hair], collection, smooth=True); hair.parent = body
    so = hair.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.015 * u
    neck = _chain(name + '_neck', [(0, 0.05 * u, -0.02 * u), (0, 0, 0), (0, -0.08 * u, 0.12 * u), (0, -0.14 * u, 0.24 * u),
                                   (0, -0.15 * u, 0.28 * u)],
                  [(0.1 * u, 0.13 * u), (0.09 * u, 0.12 * u), (0.065 * u, 0.08 * u), (0.05 * u, 0.055 * u),
                   (0.045 * u, 0.05 * u)], m_body, collection)
    neck.parent = body; neck.location = (0, -0.33 * u, 0.8 * u)
    head = _chain(name + '_head', [(0, 0, 0), (0, -0.06 * u, -0.03 * u), (0, -0.17 * u, -0.1 * u), (0, -0.23 * u, -0.15 * u)],
                  [(0.055 * u, 0.06 * u), (0.052 * u, 0.06 * u), (0.038 * u, 0.045 * u), (0.03 * u, 0.035 * u)],
                  m_body, collection)
    head.parent = neck; head.location = (0, -0.14 * u, 0.27 * u)
    ears = [_ear(name + '_ear%d' % sx, (sx * 0.045 * u, 0.01 * u, 0.02 * u), (sx * 0.45, 0.2, -1.0), 0.16 * u, 0.03 * u,
                 m_body, head, collection) for sx in (-1, 1)]
    eyes = bmesh.new()
    for sx in (-1, 1):
        bmesh.ops.create_uvsphere(eyes, u_segments=8, v_segments=5, radius=0.012 * u,
                                  matrix=Matrix.Translation((sx * 0.045 * u, -0.05 * u, 0.0)))
    eo = bm_to_obj(name + '_eyes', eyes, _tk_mat('tk_Eye', '#0E0B09', rough=0.2), collection, smooth=True)
    eo.parent = head
    # beard under the chin
    bb = bmesh.new()
    bmesh.ops.create_cone(bb, segments=8, radius1=0.006 * u, radius2=0.03 * u, depth=0.14 * u, cap_ends=True,
                          matrix=Matrix.Translation((0, -0.15 * u, -0.17 * u)) @ Matrix.Rotation(0.35, 4, 'X'))
    beard = bm_to_obj(name + '_beard', bb, m_hair, collection, smooth=True); beard.parent = head
    extra = ears + [eo, hair, beard]
    hl = horn_len * u / 0.7 * (0.9 if sex == 'male' else 0.45)
    if hl > 0:
        bmh = bmesh.new()
        r0 = (0.022 if sex == 'male' else 0.015) * u
        for sx in (-1, 1):
            pts = [Vector((sx * 0.03 * u, 0.0, 0.04 * u))]
            for k in range(1, 7):     # scimitar: up, then sweeping back in a flat arc, slightly outward
                t = k / 6
                a = t * 1.9
                pts.append(pts[0] + Vector((sx * 0.07 * t, 0.24 * (1 - math.cos(a)) + 0.1 * t, 0.14 * math.sin(a))) * hl)
            _ptube(bmh, pts, [r0 * (1 - 0.85 * k / 6) for k in range(7)], 7, cap=True)
        horns = bm_to_obj(name + '_horns', bmh, m_horn, collection, smooth=True); horns.parent = head
        extra.append(horns)
    tail = _chain(name + '_tail', [(0, 0, 0), (0, 0.03 * u, 0.05 * u), (0, 0.05 * u, 0.1 * u)],
                  [0.02 * u, 0.018 * u, 0.012 * u], m_hair, collection)
    tail.parent = body; tail.location = (0, 0.43 * u, 0.82 * u)
    legs = _quad_legs(name, u, body, dict(front_y=-0.26, hind_y=0.33, half_w=0.075, hip_z=0.76, knee_z=0.4, fet_z=0.1,
                                          hoof_h=0.045, r_up=0.06, r_knee=0.03, r_low=0.024, r_fet=0.028, hock_back=0.09),
                      m_body, m_body, m_hoof, collection)
    return _finish_rig(name, root, body, neck, head, tail, legs, u, 'goat', 1.0, extra)


def make_flock(name, center, n_sheep=12, n_goats=4, radius=8.0, height_fn=None, collection=None, seed=0,
               frames=(1, 240), herder=True, herder_kw=None, fleeces=('cream', 'cream', 'cream', 'fawn', 'brown'),
               goat_coats=('black', 'black', 'brown', 'pied'), graze_frac=0.75, heading=None):
    """Grazing flock of fat-tailed sheep and long-haired goats with a herder, around center (x, y)
    within radius m (loose Gaussian bunching, >= 0.9 m apart, mostly facing one way). graze_frac of
    the animals graze over frames, the rest stand heads-up. herder: a man in a belted tunic with a
    staff at the flock's edge (herder_kw overrides make_person arguments, e.g. garment / cloth /
    headgear for the period). Returns dict(sheep=[rigs], goats=[rigs], herder=root or None,
    staff=object or None). Animate any rig further with walk_quadruped() / graze() (e.g. a flock
    moving: walk each rig along offset copies of one path)."""
    rnd = random.Random(seed)
    cx, cy = center
    hd = rnd.uniform(0, 2 * math.pi) if heading is None else heading
    def z_at(x, y):
        return float(height_fn(np.array([x]), np.array([y]))[0]) if height_fn else 0.0
    placed = []
    def spot():
        for _ in range(60):
            x = cx + rnd.gauss(0, radius * 0.45); y = cy + rnd.gauss(0, radius * 0.45)
            if (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2 and all((x - a) ** 2 + (y - b) ** 2 > 0.81 for a, b in placed):
                placed.append((x, y)); return x, y
        x = cx + rnd.uniform(-radius, radius); y = cy + rnd.uniform(-radius, radius); placed.append((x, y))
        return x, y
    out = dict(sheep=[], goats=[], herder=None, staff=None)
    for i in range(n_sheep + n_goats):
        x, y = spot()
        if i < n_sheep:
            rig = make_sheep('%s_Sheep%d' % (name, i), height=rnd.uniform(0.64, 0.74), fleece=rnd.choice(fleeces),
                             collection=collection, seed=seed * 31 + i)
            out['sheep'].append(rig)
        else:
            rig = make_goat('%s_Goat%d' % (name, i), height=rnd.uniform(0.64, 0.74), coat=rnd.choice(goat_coats),
                            sex='male' if rnd.random() < 0.25 else 'female', collection=collection, seed=seed * 31 + i)
            out['goats'].append(rig)
        rig.root.location = (x, y, z_at(x, y))
        rig.root.rotation_euler = (0, 0, hd + rnd.gauss(0, 0.6))
        if rnd.random() < graze_frac:
            graze(rig, frames[0], frames[1], seed=seed * 7 + i)
    if herder:
        a = hd + math.pi + rnd.uniform(-0.6, 0.6)
        hx = cx + math.cos(a) * radius * 0.95; hy = cy + math.sin(a) * radius * 0.95
        kw = dict(height=1.68, skin='#9A6A44', garment='tunic', cloth='#B8A684', hair_style='long', beard=True,
                  headgear=None, collection=collection, seed=seed + 5)
        kw.update(herder_kw or {})
        h = make_person(name + '_Herder', **kw)
        h.location = (hx, hy, z_at(hx, hy))
        h.rotation_euler = (0, 0, math.atan2(cx - hx, -(cy - hy)))     # front = -Y faces the flock
        bm = bmesh.new()
        _ptube(bm, [(0, 0, -0.78), (0, 0, 0.5), (0.03, 0, 0.78), (0.1, 0, 0.83)], [0.016, 0.015, 0.014, 0.012], 6)
        staff = bm_to_obj(name + '_Staff', bm, _tk_mat('tk_Staff', '#6A5238', rough=0.7), collection, smooth=True)
        hold(staff, h, 'L', 'carry')
        out['herder'] = h; out['staff'] = staff
    return out


def _bake(ob, path, index, frames, values):
    """Write sampled keys on one channel, keeping keys outside [frames[0], frames[-1]]."""
    if not len(frames):
        return
    ob.keyframe_insert(path, index=index, frame=frames[0])
    fc = None
    for f_ in fcurves_of(ob):
        if f_.data_path == path and f_.array_index == index:
            fc = f_; break
    if fc is None:
        return
    f0, f1 = frames[0], frames[-1]
    keep = [(k.co[0], k.co[1]) for k in fc.keyframe_points if k.co[0] < f0 - 0.5 or k.co[0] > f1 + 0.5]
    data = sorted(keep + list(zip(frames, values)))
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(data))
    flat = [c for kv in data for c in kv]
    fc.keyframe_points.foreach_set('co', flat)
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
    fc.update()


def walk_quadruped(rig, path_pts, speed=None, fps=24, start_frame=1, end_frame=None, height_fn=None, step=2,
                   stride=None, swing_deg=None):
    """Walk the rig along a polyline at `speed` m/s (default per species: donkey 1.1, cattle 1.0,
    deer 1.3, sheep 0.9, goat 1.0) with a lateral four-beat walk: leg phases LH 0, LF pi/2, RH pi, RF 3pi/2 (WALK_PHASE),
    knee/hock flexion in swing, head nod (twice per stride) and tail sway. Stops at the end of the
    path (legs settle) and holds until end_frame. Points may be (x, y) or (x, y, z); height_fn(X, Y)
    (numpy) gives z if supplied. Returns the arrival frame."""
    u = rig.u
    v = speed or rig.walk_speed
    stride = stride or 1.45 * u * (1.0 if rig.kind != 'deer' else 1.15)
    A = math.radians(swing_deg or 22)
    pts = [Vector((p[0], p[1], p[2] if len(p) > 2 else 0.0)) for p in path_pts]
    if height_fn is not None:
        for p in pts:
            p.z = float(height_fn(np.array([p.x]), np.array([p.y]))[0])
    seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    total = sum(seg)
    arrive = start_frame + total / max(v, 1e-6) * fps
    f_end = int(math.ceil(end_frame if end_frame is not None else arrive))
    frames = list(range(int(start_frame), f_end + 1, step))
    if frames[-1] != f_end:
        frames.append(f_end)
    def at(sd):
        sd = max(0.0, min(total, sd))
        acc = 0.0
        for i, L in enumerate(seg):
            if acc + L >= sd or i == len(seg) - 1:
                t = (sd - acc) / max(L, 1e-9)
                return pts[i].lerp(pts[i + 1], max(0.0, min(1.0, t)))
            acc += L
        return pts[-1]
    X = []; Y = []; Zs = []; R = []
    yaw_prev = None
    leg_vals = {k: ([], []) for k in rig.legs}
    neck_v = []; tail_v = []; bob = []
    for f in frames:
        sd = v * (f - start_frame) / fps
        moving = sd < total
        p = at(sd)
        a_ = at(sd - 0.4); b_ = at(sd + 0.4)
        d = b_ - a_
        if d.length < 1e-6 and len(pts) > 1:
            d = pts[-1] - pts[-2]
        yaw = math.atan2(d.x, -d.y)
        if yaw_prev is not None:
            while yaw - yaw_prev > math.pi:
                yaw -= 2 * math.pi
            while yaw - yaw_prev < -math.pi:
                yaw += 2 * math.pi
        yaw_prev = yaw
        X.append(p.x); Y.append(p.y); Zs.append(p.z); R.append(yaw)
        ph = 2 * math.pi * min(sd, total) / stride
        amp = 1.0 if moving else 0.0
        for k, (up, lo) in rig.legs.items():
            psi = ph - WALK_PHASE[k]
            th = A * math.sin(psi) * amp
            flex = max(0.0, -math.cos(psi)) ** 1.5 * amp
            hind = k[1] == 'H'
            leg_vals[k][0].append(th)
            leg_vals[k][1].append((-0.7 if hind else 1.0) * math.radians(38) * flex)
        neck_v.append(0.05 * math.sin(2 * ph) * amp)
        tail_v.append(0.12 * math.sin(ph + 0.7) * amp)
        bob.append(0.008 * u * math.sin(2 * ph) * amp)
    root = rig.root
    _bake(root, 'location', 0, frames, X); _bake(root, 'location', 1, frames, Y); _bake(root, 'location', 2, frames, Zs)
    _bake(root, 'rotation_euler', 2, frames, R)
    for k, (up, lo) in rig.legs.items():
        _bake(up, 'rotation_euler', 0, frames, leg_vals[k][0])
        _bake(lo, 'rotation_euler', 0, frames, leg_vals[k][1])
    _bake(rig.neck, 'rotation_euler', 0, frames, neck_v)
    _bake(rig.tail, 'rotation_euler', 1, frames, tail_v)
    base_z = rig.body.location.z
    _bake(rig.body, 'location', 2, frames, [base_z + b for b in bob])
    return arrive


GRAZE_POSE = {'donkey': (1.75, -0.95), 'cattle': (1.3, -0.6), 'deer': (2.0, -1.05), 'sheep': (1.7, -0.7),
              'goat': (1.9, -0.9)}   # (neck, head) pitch, rad


def graze(rig, start_frame, end_frame, fps=24, seed=0, step=2, head_down=None, look_up_every=8.0):
    """Feeding loop over [start_frame, end_frame]: head lowered to the ground (neck pitched by
    head_down rad, default per species), lifted to look around every ~look_up_every s, nibbling
    nods, tail swish; legs stand square. The root is not moved (combine with walk_quadruped)."""
    rnd = random.Random(seed)
    hd, hp = GRAZE_POSE.get(rig.kind, (1.3, 0.3))
    if head_down is not None:
        hd = head_down
    frames = list(range(int(start_frame), int(end_frame) + 1, step))
    if frames[-1] != int(end_frame):
        frames.append(int(end_frame))
    # schedule of look-up windows
    ups = []
    t = rnd.uniform(1.0, look_up_every)
    dur_total = (end_frame - start_frame) / fps
    while t < dur_total:
        ups.append((t, t + rnd.uniform(1.5, 3.0)))
        t += rnd.uniform(0.6, 1.4) * look_up_every
    neck_v = []; head_v = []; tail_v = []
    for f in frames:
        ts = (f - start_frame) / fps
        up = 0.0
        for a, b in ups:
            if a - 0.6 <= ts <= b + 0.6:
                e = min(1.0, (ts - (a - 0.6)) / 0.6, ((b + 0.6) - ts) / 0.6)
                up = max(up, e * e * (3 - 2 * e))
        down = 1.0 - up
        neck_v.append(hd * down)
        head_v.append(hp * down + 0.06 * math.sin(ts * 2 * math.pi * 1.3) * down)
        tail_v.append(0.25 * math.sin(ts * 2 * math.pi * 0.35 + 1.0) * (0.5 + 0.5 * math.sin(ts * 0.7)))
    _bake(rig.neck, 'rotation_euler', 0, frames, neck_v)
    _bake(rig.head, 'rotation_euler', 0, frames, head_v)
    _bake(rig.tail, 'rotation_euler', 1, frames, tail_v)
    for k, (up_, lo) in rig.legs.items():
        _bake(up_, 'rotation_euler', 0, frames, [0.0] * len(frames))
        _bake(lo, 'rotation_euler', 0, frames, [0.0] * len(frames))


# ----------------------------------------------------------------------------
# architecture primitives
# ----------------------------------------------------------------------------

def box(name, size, loc, mat=None, collection=None, bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((size[0], size[1], size[2], 1)))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES')
    ob = bm_to_obj(name, bm, mat, collection, loc=loc)
    ob.rotation_euler = rot
    return ob


def battered_box(name, bx, by, h, batter_deg, loc, mat=None, collection=None):
    """Box whose walls lean inward (mastabas, pylons)."""
    inset = h / math.tan(math.radians(batter_deg)) if batter_deg < 89.9 else 0
    tx, ty = bx / 2 - inset, by / 2 - inset
    v = [(-bx / 2, -by / 2, 0), (bx / 2, -by / 2, 0), (bx / 2, by / 2, 0), (-bx / 2, by / 2, 0),
         (-tx, -ty, h), (tx, -ty, h), (tx, ty, h), (-tx, ty, h)]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return obj_from_mesh(name, v, f, mat, collection, loc=loc)


def pyramid(name, base, height, loc=(0, 0, 0), mat=None, collection=None, steps=0, apex_cut=0.0):
    """Square pyramid; steps>0 makes a stepped pyramid (e.g. Mausoleum roof).
    apex_cut: leave a flat top of that half-width (for a separate pyramidion)."""
    if steps <= 0:
        b = base / 2; t = apex_cut
        ht = height * (1 - t / b) if t > 0 else height
        if t > 0:
            v = [(-b, -b, 0), (b, -b, 0), (b, b, 0), (-b, b, 0), (-t, -t, ht), (t, -t, ht), (t, t, ht), (-t, t, ht)]
            f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (0, 3, 2, 1)]
        else:
            v = [(-b, -b, 0), (b, -b, 0), (b, b, 0), (-b, b, 0), (0, 0, height)]
            f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)]
        return obj_from_mesh(name, v, f, mat, collection, loc=loc)
    bm = bmesh.new()
    sh = height / steps
    for i in range(steps):
        w = base * (1 - i / steps)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, sh * (i + 0.5))) @ Matrix.Diagonal((w, w, sh, 1)))
    return bm_to_obj(name, bm, mat, collection, loc=loc)


def rect_pyramid(name, bx, by, height, steps, loc, mat=None, collection=None, top=(0.0, 0.0)):
    bm = bmesh.new()
    sh = height / steps
    for i in range(steps):
        t = i / steps
        w = bx - (bx - top[0]) * t; d = by - (by - top[1]) * t
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, sh * (i + 0.5))) @ Matrix.Diagonal((w, d, sh, 1)))
    return bm_to_obj(name, bm, mat, collection, loc=loc)


def column_mesh(name, height, r_bottom, r_top=None, flutes=20, flute_depth=0.06, segs_per_flute=4,
                rings=12, entasis=0.015, mat=None, collection=None, arris=False):
    """Fluted column shaft with entasis. Doric: arris=True (sharp edges); Ionic: fillets."""
    r_top = r_top or r_bottom * 0.8
    bm = bmesh.new()
    nseg = flutes * segs_per_flute
    rings_v = []
    for j in range(rings + 1):
        t = j / rings
        r = r_bottom + (r_top - r_bottom) * t + entasis * r_bottom * math.sin(math.pi * t) * 4
        z = height * t
        ring = []
        for k in range(nseg):
            th = 2 * math.pi * k / nseg
            ph = (k % segs_per_flute) / segs_per_flute
            if arris:
                dep = math.sin(math.pi * ph)
            else:
                dep = math.sin(math.pi * min(1, ph / 0.8)) if ph < 0.8 else 0.0
            rr = r * (1 - flute_depth * dep)
            ring.append(bm.verts.new((math.cos(th) * rr, math.sin(th) * rr, z)))
        rings_v.append(ring)
    for j in range(rings):
        for k in range(nseg):
            bm.faces.new((rings_v[j][k], rings_v[j][(k + 1) % nseg], rings_v[j + 1][(k + 1) % nseg], rings_v[j + 1][k]))
    bm.faces.new(rings_v[-1])
    bm.faces.new(list(reversed(rings_v[0])))
    ob = bm_to_obj(name, bm, mat, collection, smooth=True)
    ob.data.shade_smooth()
    return ob


def lathe(name, profile, segs=32, mat=None, collection=None, smooth=True):
    """Revolve a list of (r, z) points around Z."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            ring.append(bm.verts.new((math.cos(th) * r, math.sin(th) * r, z)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for k in range(segs):
            bm.faces.new((rings[j][k], rings[j][(k + 1) % segs], rings[j + 1][(k + 1) % segs], rings[j + 1][k]))
    if profile[-1][0] > 0:
        bm.faces.new(rings[-1])
    if profile[0][0] > 0:
        bm.faces.new(list(reversed(rings[0])))
    return bm_to_obj(name, bm, mat, collection, smooth=smooth)


def prism_x(name, length, width, height, loc, mat=None, collection=None):
    """Triangular prism (pediment/gable) running along X, apex up."""
    l, w = length / 2, width / 2
    v = [(-l, -w, 0), (l, -w, 0), (l, w, 0), (-l, w, 0), (-l, 0, height), (l, 0, height)]
    f = [(0, 1, 2, 3)[::-1], (0, 4, 5, 1), (2, 5, 4, 3), (0, 3, 4), (1, 5, 2)]
    return obj_from_mesh(name, v, f, mat, collection, loc=loc)


def merlons(name, length, axis, base_z, loc, mat, h=1.6, w=1.0, gap=1.0, depth=0.8, stepped=True,
            collection=None):
    """Row of stepped (Mesopotamian) or plain crenellations along X or Y."""
    bm = bmesh.new()
    n = int(length / (w + gap))
    for i in range(n):
        c = -length / 2 + (i + 0.5) * (w + gap)
        tiers = [(w, h * 0.5), (w * 0.66, h * 0.3), (w * 0.33, h * 0.2)] if stepped else [(w, h)]
        z = base_z
        for tw, th in tiers:
            sx, sy = (tw, depth) if axis == 'X' else (depth, tw)
            cx, cy = (c, 0) if axis == 'X' else (0, c)
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx, cy, z + th / 2)) @ Matrix.Diagonal((sx, sy, th, 1)))
            z += th
    return bm_to_obj(name, bm, mat, collection, loc=loc)


# --- Etemenanki ------------------------------------------------------------------

ETEMENANKI_STAGES = [(91.5, 33.0), (78.0, 18.0), (60.0, 6.0), (51.0, 6.0), (42.0, 6.0), (33.0, 6.0)]


def etemenanki(origin=(0.0, 0.0), z0=0.0, scale=1.0, rot_z=0.0, mats=None, collection=None, name='Etemenanki',
               buttresses='all', step=0.5, shrine=True, merlon_sides='NSEW'):
    """The Babylon ziggurat (Etemenanki, Nebuchadnezzar II; Wetzel-Weissbach / Schmid), shared by films
    02 and 08. Six square stages (91.5 m base, 33 + 18 + 4x6 m), the glazed temple on top (24 x 21 x 15 m
    with stepped merlons) and the SOUTH triple stair (the -Y side at rot_z=0):
      - the central flight, 9 m wide and perpendicular to the south face, projects 60 m and climbs
        straight to the top of stage 2 (z 51), its upper part passing over the stage-1 terrace;
      - two lateral flights, 9 m wide, run ALONG the south face (their north side against it): foot at
        x = +-45 m, climbing toward the centre to the top of stage 1 (z 33) at x = +-4.5 m, beside the
        central flight, where they step onto the stage-1 terrace. Their outer (south) side is a solid
        9 m-thick stair wall.
      Every flight is built of stacked `step`-high slabs, so each tread has a riser (no wedge ramps).
    origin: (x, y) of the centre of the base; z0: ground level; scale: uniform size factor (all the
    dimensions above are at scale 1); rot_z: rotation about the centre (rad).
    mats: dict with 'lower' (stages 0-1, pilasters), 'upper' (stages 2-5), 'stair', 'shrine' (glazed
    temple and merlons); missing keys fall back to 'lower' (shrine: a toolkit blue glaze) and missing
    'lower' to toolkit baked brick. buttresses: 'all' (pilasters on every stage, film 02), 'base' (deep
    buttresses on stage 0 only, film 08) or None. merlon_sides: which temple sides get merlons.
    Objects: name+'0'..name+'5' (the stages; 08's SUBJECTS uses 'Etemenanki0'), name+'_Buttress',
    name+'_Stairs', name+'_Shrine', name+'_Merlons'. Returns a dict of them ('stages' is a list)."""
    mats = dict(mats or {})
    lower = mats.get('lower') or _tk_mat('tk_ZigBrick', '#B8925E', rough=0.9, var=0.12, var_scale=0.05,
                                         var_color='#9C7A4B')
    upper = mats.get('upper') or lower
    stair_m = mats.get('stair') or lower
    shrine_m = mats.get('shrine') or _tk_mat('tk_GlazeBlue', '#1F4E96', rough=0.25, spec=0.6, var=0.12,
                                             var_scale=2.0, var_color='#2A5FA8')
    ox, oy = float(origin[0]), float(origin[1])
    k_ = float(scale)
    out = {'stages': []}

    def finish(bm, nm, m):
        ob = bm_to_obj(nm, bm, m, collection)
        return ob

    def cube(bm, x0, x1, y0, y1, z_0, z_1):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z_1 - z_0 < 1e-4:
            return
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z_0 + z_1) / 2)) @
                              Matrix.Diagonal((x1 - x0, y1 - y0, z_1 - z_0, 1)))

    # stages and pilasters (local frame: centre at 0, ground 0, south = -Y)
    zs = 0.0
    bmb = bmesh.new()
    face0 = ETEMENANKI_STAGES[0][0] / 2           # 45.75: the stage-0 south face is at y = -45.75
    face1 = ETEMENANKI_STAGES[1][0] / 2           # 39.0: stage-1 south face
    for i, (b, hh) in enumerate(ETEMENANKI_STAGES):
        bm = bmesh.new()
        cube(bm, -b / 2, b / 2, -b / 2, b / 2, zs, zs + hh)
        out['stages'].append(finish(bm, '%s%d' % (name, i), lower if i < 2 else upper))
        if buttresses == 'all':
            nb = int(b / 4.5)
            for kk in range(nb):
                u = -b / 2 + 2.25 + kk * 4.5
                for sgn in (-1, 1):
                    # no pilasters inside / through the stair flights on the south face
                    if not (sgn < 0 and ((i == 0 and abs(u) < 46.5) or (i == 1 and abs(u) < 5.5))):
                        cube(bmb, u - 0.8, u + 0.8, sgn * b / 2, sgn * (b / 2 + 0.6), zs, zs + hh - 0.3)
                    cube(bmb, sgn * b / 2, sgn * (b / 2 + 0.6), u - 0.8, u + 0.8, zs, zs + hh - 0.3)
        elif buttresses == 'base' and i == 0:
            for kk in range(15):
                c = -b / 2 + 3 + kk * (b - 6) / 14
                cube(bmb, b / 2, b / 2 + 0.6, c - 1.4, c + 1.4, 0, hh)
                cube(bmb, -b / 2, -b / 2 - 0.6, c - 1.4, c + 1.4, 0, hh)
                cube(bmb, c - 1.4, c + 1.4, b / 2, b / 2 + 0.6, 0, hh)
                if abs(c) > 46.5:
                    cube(bmb, c - 1.4, c + 1.4, -b / 2, -b / 2 - 0.6, 0, hh)
        zs += hh
    out['buttress'] = finish(bmb, name + '_Buttress', lower) if len(bmb.verts) else None
    if out['buttress'] is None:
        bmb.free()
    # stairs
    bms = bmesh.new()
    w2 = 4.5
    top2 = ETEMENANKI_STAGES[0][1] + ETEMENANKI_STAGES[1][1]       # 51
    top1 = ETEMENANKI_STAGES[0][1]                                 # 33
    y_foot = -face0 - 60.0
    n_ = int(round(top2 / step))
    run = (-face1 - y_foot) / n_
    for kk in range(n_):
        z_a, z_b = kk * step, (kk + 1) * step
        y_end = -face1 if z_b > top1 + 1e-6 else -face0 + 0.35
        cube(bms, -w2, w2, y_foot + kk * run, y_end, z_a, z_b)
    n1 = int(round(top1 / step))
    x_foot, x_top = 45.0, w2
    run1 = (x_foot - x_top) / n1
    for sgn in (-1, 1):
        for kk in range(n1):
            z_a, z_b = kk * step, (kk + 1) * step
            xa = sgn * (x_foot - kk * run1)
            cube(bms, xa, sgn * x_top, -face0 - 9.0, -face0 + 0.35, z_a, z_b)
    out['stairs'] = finish(bms, name + '_Stairs', stair_m)
    # temple on top
    if shrine:
        bmt = bmesh.new()
        cube(bmt, -12, 12, -10.5, 10.5, zs, zs + 15.0)
        out['shrine'] = finish(bmt, name + '_Shrine', shrine_m)
        mer = []
        for side in merlon_sides:
            if side in 'NS':
                mer.append(merlons(name + '_M' + side, 24, 'X', zs + 15, (0, (10.1 if side == 'N' else -10.1), 0),
                                   shrine_m, h=1.4, w=1.0, gap=0.8, depth=0.7, collection=collection))
            else:
                mer.append(merlons(name + '_M' + side, 19.6, 'Y', zs + 15, ((11.6 if side == 'E' else -11.6), 0, 0),
                                   shrine_m, h=1.4, w=1.0, gap=0.8, depth=0.7, collection=collection))
        if mer:
            bpy.context.view_layer.update()
            out['merlons'] = join(mer, name + '_Merlons') if len(mer) > 1 else mer[0]
            if collection is not None and out['merlons'].users_collection and \
                    collection not in out['merlons'].users_collection:
                for c in list(out['merlons'].users_collection):
                    c.objects.unlink(out['merlons'])
                collection.objects.link(out['merlons'])
    # place: scale about the base centre, rotate, move
    T = Matrix.Translation((ox, oy, z0)) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((k_, k_, k_, 1))
    objs = out['stages'] + [o for key in ('buttress', 'stairs', 'shrine', 'merlons') for o in [out.get(key)] if o]
    for o in objs:
        o.data.transform(T @ Matrix.Translation(o.location))
        o.location = (0, 0, 0)
    out['all'] = objs
    return out


# ----------------------------------------------------------------------------
# sculpture: skin-modifier figures (seated/standing colossal statues)
# ----------------------------------------------------------------------------

def skeleton_statue(name, joints, bones, radii, mat, subdiv=2, collection=None, smooth_iter=0):
    """Generic organic body from a joint graph via the Skin modifier.
    joints: list of xyz; bones: list of (i,j); radii: list of r or (rx, ry)."""
    ob = _skin_obj(name, joints, bones, radii, mat, subdiv, collection)
    if smooth_iter:
        sm = ob.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); sm.iterations = smooth_iter
    return ob


# ----------------------------------------------------------------------------
# rendering helpers
# ----------------------------------------------------------------------------

def _eval_world_verts(ob, dg):
    ev = ob.evaluated_get(dg)
    try:
        me = ev.to_mesh()
    except Exception:
        return np.zeros((0, 3))
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float64); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ev.to_mesh_clear()
    M = np.array(ob.matrix_world)
    return (M @ np.c_[co, np.ones(n)].T).T[:, :3]


def assert_contact(objs, ground, tol=0.02, frame=None, quiet=False, low_frac=0.02, max_check=64):
    """Pass 6 debug check: report objects floating above or sunk into the ground by more than tol (m).
    objs: an object, a list of objects, a collection, or a make_person root (its meshes are checked
    together); ground: a mesh object (ray-cast straight down), a height_fn(X, Y) -> Z (arrays), or a
    constant z. For each object the lowest `low_frac` of its evaluated world vertices (at `frame`) are
    compared with the ground below them: gap = the smallest clearance (> tol: FLOATING), depth = the
    deepest penetration (> tol: SUNK). Prints one line per offender; returns [(name, gap, depth)] for
    all checked objects (no exception: it is a debugging aid). E.g. after build:
        W.assert_contact(bpy.data.collections['Props'], terrain_hfn, tol=0.03)"""
    sc = bpy.context.scene
    keep = sc.frame_current
    if frame is not None:
        sc.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    if isinstance(objs, bpy.types.Collection):
        objs = list(objs.all_objects)
    elif isinstance(objs, bpy.types.Object):
        objs = [objs]
    groups = []
    for o in objs:
        if o.type == 'EMPTY' and o.children:
            ms = [c for c in o.children_recursive if c.type == 'MESH' and not c.hide_render]
            if ms:
                groups.append((o.name, ms))
        elif o.type == 'MESH' and not o.hide_render:
            groups.append((o.name, [o]))
    if callable(ground):
        def gz(P):
            return np.asarray(ground(P[:, 0], P[:, 1]), dtype=np.float64)
    elif isinstance(ground, (int, float)):
        def gz(P):
            return np.full(len(P), float(ground))
    else:
        gev = ground.evaluated_get(dg)
        Mi = ground.matrix_world.inverted()
        Mw = ground.matrix_world

        def gz(P):
            out = np.full(len(P), np.nan)
            for i, p in enumerate(P):
                o_ = Mi @ Vector((p[0], p[1], p[2] + 1000.0))
                d_ = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
                hit, loc, _, _ = gev.ray_cast(o_, d_)
                if hit:
                    out[i] = (Mw @ loc).z
            return out
    res = []
    for nm, ms in groups:
        V = np.concatenate([_eval_world_verts(m, dg) for m in ms]) if ms else np.zeros((0, 3))
        if len(V) == 0:
            continue
        k = max(1, min(max_check, int(len(V) * low_frac)))
        low = V[np.argsort(V[:, 2])[:k]]
        g = gz(low)
        ok_ = ~np.isnan(g)
        if not ok_.any():
            continue
        d = low[ok_, 2] - g[ok_]
        gap, depth = float(d.min()), float(max(0.0, -d.min()))
        res.append((nm, gap, depth))
        if not quiet:
            if gap > tol:
                print('CONTACT FLOATING %s: %.3f m above the ground' % (nm, gap))
            elif depth > tol:
                print('CONTACT SUNK %s: %.3f m into the ground' % (nm, depth))
    if frame is not None:
        sc.frame_set(keep)
    return res


def assert_near(tool, target, dist=0.15, frame=None, quiet=False, point='lowest'):
    """Debug check for working figures: is the tool (mallet head, hoe blade, rope end) within `dist` m
    of `target`? Pass 7: measured from the tool's LOWEST evaluated vertex (point='lowest'; 'all' = the
    nearest of all its vertices) to the closest point on the target's evaluated SURFACE
    (BVHTree.find_nearest), so box and slab targets no longer give false TOOL FAR reports. target: an
    object (mesh surface; non-mesh objects: their origin) or a point. Prints a TOOL FAR line if not;
    returns the distance."""
    from mathutils.bvhtree import BVHTree
    sc = bpy.context.scene
    keep = sc.frame_current
    if frame is not None:
        sc.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    A = _eval_world_verts(tool, dg)
    if len(A) == 0:
        if frame is not None:
            sc.frame_set(keep)
        return float('inf')
    if point == 'lowest':
        A = A[[int(np.argmin(A[:, 2]))]]
    elif len(A) > 4000:
        A = A[np.random.default_rng(0).choice(len(A), 4000, replace=False)]
    dmin = float('inf')
    if isinstance(target, bpy.types.Object) and target.type == 'MESH':
        ev = target.evaluated_get(dg)
        tree = BVHTree.FromObject(ev, dg)
        inv = target.matrix_world.inverted()
        mw = target.matrix_world
        for a in A:
            loc, _n, _i, _d = tree.find_nearest(inv @ Vector(a))
            if loc is not None:
                dmin = min(dmin, ((mw @ loc) - Vector(a)).length)
    else:
        pt = target.matrix_world.translation if isinstance(target, bpy.types.Object) else Vector(tuple(target))
        dmin = float(np.min(np.linalg.norm(A - np.array(tuple(pt)), axis=1)))
    if not quiet and dmin > dist:
        print('TOOL FAR %s: %.3f m from %s' % (tool.name, dmin, getattr(target, 'name', str(target))))
    if frame is not None:
        sc.frame_set(keep)
    return dmin


HEM_HOOK_MAX_DIST = 35.0   # m: beyond this the hem follow is sub-pixel, so the hook is switched off


def _cull_hem_hooks(cam, f0, f1):
    """Enable each hem Hook modifier only on garments that come within HEM_HOOK_MAX_DIST of the
    shot camera (checked at the first, middle and last frames). Deformed meshes are re-synced and
    re-built every frame, so far walkers keep their static (rest) skirts. Restores the frame."""
    sc = bpy.context.scene
    obs = [o for o in bpy.data.objects if o.get('tk_hem_hooked')]
    if not obs:
        return
    keep = sc.frame_current
    near = set()
    for fr in sorted({int(f0), int((f0 + f1) // 2), int(f1)}):
        sc.frame_set(fr)
        cp = cam.matrix_world.translation
        for o in obs:
            if (o.matrix_world.translation - cp).length < HEM_HOOK_MAX_DIST:
                near.add(o.name)
    sc.frame_set(keep)
    n = 0
    for o in obs:
        on = o.name in near
        n += on
        for m in o.modifiers:
            if m.type == 'HOOK' and m.name.startswith('hem'):
                m.show_render = on
                m.show_viewport = on
    print('hem hooks: %d of %d garments near the camera' % (n, len(obs)))


def render_shot(cam, f0, f1, outdir, step=1, frames=None):
    sc = bpy.context.scene
    sc.camera = cam
    fog_near_ground_keyed(cam, f0, f1)                     # near-ground far ramp keyed to the camera height
    _aureole_comp_update()                                 # aureole vs. this shot's sky_bg / sun disc
    apply_auto_stances()                                   # idle make_person figures: 'rest' / 'square'
    _cull_hem_hooks(cam, f0, f1)                           # knee hooks only where the hem can be seen
    sc.frame_start = f0
    sc.frame_end = f1
    sc.frame_step = step
    import os
    os.makedirs(outdir, exist_ok=True)
    if frames is not None:
        for fr in frames:
            sc.frame_set(fr)
            sc.render.filepath = os.path.join(outdir, '%04d.png' % fr)
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = os.path.join(outdir, '')
        bpy.ops.render.render(animation=True)


# ----------------------------------------------------------------------------
# boats
# ----------------------------------------------------------------------------

def hull(name, length, beam, depth, sheer=0.15, mat=None, ends='upswept', collection=None, nsec=24):
    """Lofted open hull along +X (bow at +X). ends: 'upswept' (Egyptian), 'ram' (galley), 'round'."""
    bm = bmesh.new()
    rings = []
    prof = [(-1.0, 1.0), (-0.95, 0.45), (-0.7, 0.05), (-0.3, -0.1), (0.0, -0.12), (0.3, -0.1), (0.7, 0.05), (0.95, 0.45), (1.0, 1.0)]
    for i in range(nsec + 1):
        t = i / nsec
        x = (t - 0.5) * length
        w = beam / 2 * (math.sin(math.pi * t) ** 0.55) + 0.02
        rise = 0.0
        if ends == 'upswept':
            rise = sheer * length * ((2 * t - 1) ** 6)
        elif ends == 'round':
            rise = sheer * length * 0.2 * ((2 * t - 1) ** 2)
        elif ends == 'ram':
            rise = sheer * length * 0.25 * (max(0, 1 - 2 * t) ** 3)
        d = depth * (0.3 + 0.7 * math.sin(math.pi * t) ** 0.4)
        ring = []
        for py, pz in prof:
            y = py * w
            z = rise + d * (pz + 0.12) / 1.12   # keel at 0, gunwale at d
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(nsec):
        for k in range(len(prof) - 1):
            bm.faces.new((rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]))
    ob = bm_to_obj(name, bm, mat, collection, smooth=True)
    sol = ob.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.08
    return ob


def make_boat(name, kind='egypt_barge', length=20.0, mats=None, sail=True, cargo=None, collection=None,
              oars=0, sail_color='#E9E1CC'):
    """Returns a joined boat object (bow +X, waterline z=0).
    mats: dict(wood=..., sail=..., rope=..., cargo=...)"""
    mats = mats or {}
    wood = mats.get('wood') or mat('boatwood', '#6B4A2E', 0.7, var=0.2, var_scale=6)
    sailm = mats.get('sail') or mat('sail_' + sail_color, sail_color, 0.85, translucent=0.25, var=0.08, var_scale=3)
    rope = mats.get('rope') or mat('rope', '#8A7550', 0.9)
    parts = []
    beam = length * (0.22 if kind != 'galley' else 0.14)
    depth = length * 0.07
    ends = {'egypt_barge': 'upswept', 'skiff': 'upswept', 'merchant': 'round', 'galley': 'ram'}[kind]
    sheer = {'egypt_barge': 0.07, 'skiff': 0.1, 'merchant': 0.08, 'galley': 0.06}[kind]
    h = hull(name + '_hull', length, beam, depth, sheer, wood, ends)
    h.location.z = -depth * 0.55
    parts.append(h)
    mast_h = length * (0.75 if kind == 'egypt_barge' else 0.6)
    if kind == 'egypt_barge' and sail:
        # Old Kingdom bipod mast with tall narrow sail
        bm = bmesh.new()
        for s in (-1, 1):
            _tube(bm, [(length * 0.08, s * beam * 0.38, 0), (length * 0.08, 0, mast_h)], [0.1, 0.07], 6)
        parts.append(bm_to_obj(name + '_mast', bm, wood, smooth=True))
        sw, sh = length * 0.32, mast_h * 0.72
        bm = bmesh.new()
        segs = 6
        vs = []
        for j in range(segs + 1):
            row = []
            for i in range(segs + 1):
                y = (i / segs - 0.5) * sw
                z = mast_h * 0.96 - j / segs * sh
                bil = 0.5 * math.sin(math.pi * i / segs) * math.sin(math.pi * j / segs)
                row.append(bm.verts.new((length * 0.08 + 0.25 + bil, y, z)))
            vs.append(row)
        for j in range(segs):
            for i in range(segs):
                bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
        parts.append(bm_to_obj(name + '_sail', bm, sailm, smooth=True))
        bm = bmesh.new()
        _tube(bm, [(length * 0.08 + 0.2, -sw / 2 - 0.3, mast_h * 0.96), (length * 0.08 + 0.2, sw / 2 + 0.3, mast_h * 0.96)], [0.06, 0.06], 5)
        _tube(bm, [(length * 0.08 + 0.2, -sw / 2 - 0.3, mast_h * 0.96 - sh), (length * 0.08 + 0.2, sw / 2 + 0.3, mast_h * 0.96 - sh)], [0.06, 0.06], 5)
        parts.append(bm_to_obj(name + '_yards', bm, wood, smooth=True))
    elif kind in ('merchant', 'galley') and sail:
        bm = bmesh.new()
        _tube(bm, [(0, 0, 0), (0, 0, mast_h)], [0.14, 0.1], 6)
        parts.append(bm_to_obj(name + '_mast', bm, wood, smooth=True))
        sw, sh = length * 0.55, mast_h * 0.55
        bm = bmesh.new()
        segs = 6; vs = []
        for j in range(segs + 1):
            row = []
            for i in range(segs + 1):
                y = (i / segs - 0.5) * sw
                z = mast_h * 0.95 - j / segs * sh
                bil = 0.9 * math.sin(math.pi * i / segs) * math.sin(math.pi * j / segs)
                row.append(bm.verts.new((0.3 + bil, y, z)))
            vs.append(row)
        for j in range(segs):
            for i in range(segs):
                bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
        parts.append(bm_to_obj(name + '_sail', bm, sailm, smooth=True))
        bm = bmesh.new()
        _tube(bm, [(0.2, -sw / 2 - 0.4, mast_h * 0.95), (0.2, sw / 2 + 0.4, mast_h * 0.95)], [0.08, 0.08], 5)
        parts.append(bm_to_obj(name + '_yard', bm, wood, smooth=True))
    # steering oars at stern
    bm = bmesh.new()
    for s in (-1, 1):
        _tube(bm, [(-length * 0.42, s * beam * 0.35, depth * 0.9), (-length * 0.55, s * beam * 0.45, -depth * 0.6)], [0.07, 0.05], 5)
    parts.append(bm_to_obj(name + '_steer', bm, wood, smooth=True))
    if oars:
        bm = bmesh.new()
        for i in range(oars):
            x = (i / max(1, oars - 1) - 0.5) * length * 0.6
            for s in (-1, 1):
                _tube(bm, [(x, s * beam * 0.45, depth * 0.35), (x - 0.6, s * (beam * 0.45 + length * 0.18), -0.15)], [0.04, 0.03], 4)
        parts.append(bm_to_obj(name + '_oars', bm, wood, smooth=True))
    if cargo:
        cm = mats.get('cargo') or mat('cargo', cargo, 0.6, var=0.1)
        bm = bmesh.new()
        for i in range(4):
            x = -length * 0.25 + i * length * 0.13
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x, 0, depth * 0.55 + 0.5)) @ Matrix.Diagonal((length * 0.1, beam * 0.45, 1.0, 1)))
        parts.append(bm_to_obj(name + '_cargo', bm, cm))
    return join(parts, name)
