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
    sc.cycles.transparent_max_bounces = 8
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
    amt = op('MAXIMUM', amt, op('MULTIPLY', ramp, ramp))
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
    fog_sync()


FOG_SKY_MIX = 0.85


def _horizon_probe(n_az=24, elev_deg=1.0):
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
    for o, v in (('latitude_min', math.radians(elev_deg - 0.5)), ('latitude_max', math.radians(elev_deg + 0.5)),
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
    try:
        bpy.ops.render.render(write_still=True, scene=pr.name)
    finally:
        if skn is not None:
            skn.sun_disc = disc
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
    r = S.get('world_ramp')
    if r is not None:
        _fill_ramp(r, [tuple(c / max(S['sky_bg'].inputs['Strength'].default_value, 1e-6) for c in col) for col in cols])


def _finish_material(m, shader_out, fog=True):
    nt = m.node_tree
    out = nt.nodes.get('Material Output') or nt.nodes.new('ShaderNodeOutputMaterial')
    if fog:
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
        coord='Object', dirt=0.0, dirt_color=None):
    """Principled material with optional procedural variation, bump, block courses and dirt.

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


def mat_leaf(name, color, translucency=0.35, rough=0.55, var_color=None):
    return mat(name, color, rough=rough, translucent=translucency, var=0.25, var_scale=3.0,
               var_color=var_color, spec=0.4)


# ----------------------------------------------------------------------------
# sky, sun, camera
# ----------------------------------------------------------------------------

def sun_vector(elev_deg, azim_deg):
    e = math.radians(elev_deg); a = math.radians(azim_deg)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def sky(elev=20.0, azim=250.0, sky_strength=0.35, sun_strength=4.5, air=1.0, aerosol=1.5,
        ozone=1.0, sun_kelvin=None, sun_angle=0.6, altitude=50.0, sky_tint=None, sky_kelvin_shift=None,
        ground_color='#7A6A55', sun_intensity=0.25):
    """Physical (multiple scattering) sky + matching sun lamp.

    The lamp gives crisp shadows; the sky supplies ambient light and the visible
    gradient. Sun colour is derived from elevation unless sun_kelvin is given.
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
    return w, sun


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
    return ob


def ocean(name, z=0.0, size=400.0, repeat=6, resolution=12, wave_scale=1.2, choppiness=1.0,
          wind=8.0, mat=None, fps=24, duration_frames=1500, foam=False, loc=(0, 0), collection=None):
    """Ocean modifier sea with animated time."""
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


def _frond(bm, base, direction, length, width, droop, leaflets=18, lean_side=0.0):
    """Palm frond: a drooping rachis with paired narrow leaflets (as quads)."""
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
            tip = p_ + side * s * w + tang * w * 0.6 + Vector((0, 0, -w * 0.5))
            v1 = bm.verts.new(p_); v2 = bm.verts.new(p_ + tang * 0.06 * length)
            v3 = bm.verts.new(tip + tang * 0.02 * length); v4 = bm.verts.new(tip)
            bm.faces.new((v1, v2, v3, v4))


def make_palm(name, height=12.0, kind='date', lean=0.08, fronds=22, seed=0, mats=None, forked=False):
    """Date palm (single trunk, feather crown) or dom palm (forked branching trunk, fan leaves)."""
    rnd = random.Random(seed)
    bm_t = bmesh.new(); bm_l = bmesh.new()
    crowns = []
    def trunk(p0, direction, h, r0, r1):
        pts = []; rs = []
        n = 10
        for i in range(n + 1):
            t = i / n
            off = Vector((direction[0] * t * t * h, direction[1] * t * t * h, 0))
            pts.append(Vector(p0) + Vector((0, 0, t * h)) + off)
            rs.append(r0 + (r1 - r0) * t + 0.03 * math.sin(i * 2.7))
        _tube(bm_t, pts, rs, 9)
        return pts[-1]
    ang = rnd.uniform(0, 2 * math.pi)
    lean_v = (math.cos(ang) * lean, math.sin(ang) * lean)
    if kind == 'dom' or forked:
        top = trunk((0, 0, 0), lean_v, height * 0.45, 0.28, 0.2)
        for k in range(2):
            a = ang + (k - 0.5) * 1.6 + rnd.uniform(-0.3, 0.3)
            dv = (math.cos(a) * 0.35, math.sin(a) * 0.35)
            t2 = trunk(top, dv, height * 0.5, 0.18, 0.15)
            crowns.append(t2)
    else:
        crowns.append(trunk((0, 0, 0), lean_v, height, 0.32, 0.22))
    for c in crowns:
        nf = fronds if kind != 'dom' else int(fronds * 0.6)
        for i in range(nf):
            a = 2 * math.pi * i / nf + rnd.uniform(-0.15, 0.15)
            up = rnd.uniform(-0.25, 0.75)
            d = Vector((math.cos(a), math.sin(a), up))
            if kind == 'dom':
                # fan leaf: a disc-like flat fan of radiating segments
                L = rnd.uniform(1.4, 2.0)
                stem = c + d.normalized() * L * 0.6
                axis = d.normalized()
                side = axis.cross(Vector((0, 0, 1))).normalized()
                for s in range(9):
                    ta = (s / 8 - 0.5) * 2.2
                    dirv = (axis * math.cos(ta) + side * math.sin(ta)).normalized()
                    v1 = bm_l.verts.new(stem)
                    v2 = bm_l.verts.new(stem + dirv * L + Vector((0, 0, -0.25)))
                    v3 = bm_l.verts.new(stem + (axis * math.cos(ta + 0.13) + side * math.sin(ta + 0.13)).normalized() * L + Vector((0, 0, -0.25)))
                    bm_l.faces.new((v1, v2, v3))
                v1 = bm_l.verts.new(c); v2 = bm_l.verts.new(stem); v3 = bm_l.verts.new(stem + Vector((0, 0, 0.04)))
                bm_l.faces.new((v1, v2, v3))
            else:
                _frond(bm_l, c, d, rnd.uniform(3.2, 4.4), rnd.uniform(0.45, 0.6), droop=0.35 + 0.25 * (0.75 - up),
                       leaflets=16)
    mt, ml = mats
    tr = bm_to_obj(name + '_trunk', bm_t, mt, smooth=True)
    lf = bm_to_obj(name + '_leaves', bm_l, ml)
    return join([tr, lf], name)


def make_tree(name, height=8.0, crown_r=3.5, kind='broadleaf', seed=0, mats=None, trunk_r=0.3,
              clumps=14, crown_flat=0.7):
    """Generic tree: skin-modifier trunk/branches + displaced leaf clumps.
    kind: 'broadleaf' (sycamore fig, plane, oak), 'olive' (gnarled, silvery, open),
    'cypress' (tall narrow), 'acacia' (umbrella), 'poplar' (columnar)."""
    rnd = random.Random(seed)
    mt, ml = mats
    bm = bmesh.new()
    if kind == 'cypress' or kind == 'poplar':
        th = height * 0.15
        _tube(bm, [(0, 0, 0), (0, 0, th)], [trunk_r, trunk_r * 0.8], 7)
        tr = bm_to_obj(name + '_t', bm, mt, smooth=True)
        bm2 = bmesh.new()
        bmesh.ops.create_icosphere(bm2, subdivisions=3, radius=1.0)
        rw = crown_r if kind == 'poplar' else crown_r * 0.6
        for v in bm2.verts:
            z = v.co.z
            taper = (1 - (z + 1) / 2 * 0.85) if kind == 'cypress' else (1 - abs(z) ** 3 * 0.6)
            v.co.x *= rw * taper; v.co.y *= rw * taper
            v.co.z = th + (z + 1) / 2 * (height - th)
        cr = bm_to_obj(name + '_c', bm2, ml, smooth=True)
        d = cr.modifiers.new('d', 'DISPLACE')
        tex = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tex.noise_scale = 0.35
        d.texture = tex; d.strength = 0.35
        return join([tr, cr], name)
    # branching structure
    pts = []
    tilt = rnd.uniform(-0.15, 0.15)
    base_h = height * (0.45 if kind != 'acacia' else 0.55)
    if kind == 'olive':
        base_h = height * 0.35
    trunk_pts = [(0, 0, 0)]
    for i in range(1, 5):
        t = i / 4
        wob = 0.25 if kind == 'olive' else 0.08
        trunk_pts.append((tilt * t * base_h + rnd.uniform(-wob, wob), rnd.uniform(-wob, wob), t * base_h))
    _tube(bm, trunk_pts, [trunk_r * (1.25 - 0.4 * i / 4) for i in range(5)], 8)
    top = Vector(trunk_pts[-1])
    leaf_centres = []
    nb = 5 if kind != 'olive' else 4
    for b in range(nb):
        a = 2 * math.pi * b / nb + rnd.uniform(-0.4, 0.4)
        spread = crown_r * (0.75 if kind != 'acacia' else 1.0)
        rise = (height - base_h) * (0.55 if kind != 'acacia' else 0.25)
        end = top + Vector((math.cos(a) * spread * 0.7, math.sin(a) * spread * 0.7, rise))
        mid = top.lerp(end, 0.5) + Vector((0, 0, rise * 0.15))
        _tube(bm, [top, mid, end], [trunk_r * 0.6, trunk_r * 0.4, trunk_r * 0.2], 6)
        leaf_centres.append(end)
    tr = bm_to_obj(name + '_t', bm, mt, smooth=True)
    bm2 = bmesh.new()
    for i in range(clumps):
        a = rnd.uniform(0, 2 * math.pi); rr = crown_r * math.sqrt(rnd.uniform(0.05, 1)) * 0.8
        zc = base_h + (height - base_h) * (0.55 + rnd.uniform(-0.25, 0.3)) * (0.75 if kind == 'acacia' else 1)
        c = Vector((math.cos(a) * rr + tilt * base_h, math.sin(a) * rr, zc))
        rad = crown_r * rnd.uniform(0.35, 0.55) * (0.8 if kind == 'olive' else 1.0)
        m = Matrix.Translation(c) @ Matrix.Diagonal((rad, rad, rad * crown_flat * (0.55 if kind == 'acacia' else 1), 1))
        bmesh.ops.create_icosphere(bm2, subdivisions=2, radius=1.0, matrix=m)
    cr = bm_to_obj(name + '_c', bm2, ml, smooth=False)
    d = cr.modifiers.new('d', 'DISPLACE')
    tex = bpy.data.textures.new(name + '_tx', 'CLOUDS'); tex.noise_scale = 0.6 if kind != 'olive' else 0.4
    d.texture = tex; d.strength = 0.6 if kind != 'olive' else 0.8
    return join([tr, cr], name)


def make_reeds(name, n=60, radius=1.5, height=2.2, mat=None, seed=0, kind='reed'):
    """Clump of reeds / papyrus (papyrus gets an umbel head)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = radius * math.sqrt(rnd.random())
        x, y = math.cos(a) * r, math.sin(a) * r
        h = height * rnd.uniform(0.6, 1.15)
        lx, ly = rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)
        tip = Vector((x + lx, y + ly, h))
        w = 0.02
        v1 = bm.verts.new((x - w, y, 0)); v2 = bm.verts.new((x + w, y, 0)); v3 = bm.verts.new(tip)
        bm.faces.new((v1, v2, v3))
        v1 = bm.verts.new((x, y - w, 0)); v2 = bm.verts.new((x, y + w, 0)); v3 = bm.verts.new(tip)
        bm.faces.new((v1, v2, v3))
        if kind == 'papyrus':
            for k in range(12):
                aa = 2 * math.pi * k / 12
                v1 = bm.verts.new(tip)
                v2 = bm.verts.new(tip + Vector((math.cos(aa) * 0.35, math.sin(aa) * 0.35, 0.12)))
                v3 = bm.verts.new(tip + Vector((math.cos(aa + 0.2) * 0.35, math.sin(aa + 0.2) * 0.35, 0.1)))
                bm.faces.new((v1, v2, v3))
    return bm_to_obj(name, bm, mat)


def scatter(templates, n, region_fn, height_fn=None, seed=0, scale=(0.8, 1.2), collection=None,
            avoid_fn=None, max_tries=20):
    """Scatter linked duplicates of template objects. region_fn(rnd)->(x,y)."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        for _ in range(max_tries):
            x, y = region_fn(rnd)
            if avoid_fn is None or not avoid_fn(x, y):
                break
        else:
            continue
        z = float(height_fn(np.array([x]), np.array([y]))[0]) if height_fn else 0.0
        t = rnd.choice(templates)
        s = rnd.uniform(*scale)
        out.append(instance(t, (x, y, z - 0.1), (0, 0, rnd.uniform(0, 2 * math.pi)), s, collection))
    return out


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


def make_person(name, height=1.68, skin='#8D5A3B', garment='kilt', cloth='#EDE8DA', cloth2=None,
                hair='#1A1410', headgear=None, headgear_color=None, female=False, mats_cache=None,
                collection=None, beard=None, seed=0, cloak_color=None, collar_color=None, belt_color=None,
                hair_style=None, sandals=False, pose=None, hands=True, head_shawl=None,
                shawl_color=None, fringe_color=None, sandal_color='#3A2A1C'):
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
    head_shawl: colour -> open head-shawl over crown and back, falling to the shoulders, face open.
    hair_style: None (default dome; women get a back mass) | shaved | cropped | long |
                curled_babylonian (shoulder length, curled ends; men also get a long square beard
                unless beard=False) | greek_short (short curls; beard=True adds a curly beard)
    sandals: True -> dark 1 cm sole with ankle strap ring. hands: mitten hands (default True).
    pose: None/'arms_down' | 'arm_forward' | 'hand_on_hip' | 'raised' | 'greet' (static pose, set
          before bake_person, using the 'L' arm = anatomical right; set_pose(root, pose, side) for the
          other arm; walk() replaces these arm poses with its swing).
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
    m_cloth = M('cloth', cloth, 0.92, var=0.07, var_scale=25, translucent=0.08)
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
    J = {
        'pelvis': (0, 0, 0.93), 'waist': (0, 0.005, 1.08), 'chest': (0, 0.0, 1.27), 'neckb': (0, 0.01, 1.44),
        'neck': (0, 0.012, 1.5), 'head': (0, 0.0, 1.6), 'crown': (0, 0.01, 1.68), 'chin': (0, -0.05, 1.53),
        'shL': (-0.175 * fw, 0.01, 1.42), 'shR': (0.175 * fw, 0.01, 1.42),
        'hipL': (-0.085 * hipw, 0, 0.9), 'hipR': (0.085 * hipw, 0, 0.9),
    }
    R = {
        'pelvis': (0.13 * hipw, 0.095), 'waist': (0.115 * (1.0 if not female else 0.92), 0.085), 'chest': (0.14 * fw, 0.1),
        'neckb': (0.07, 0.065), 'neck': (0.05, 0.05), 'head': (0.085, 0.1), 'crown': (0.075, 0.085), 'chin': (0.045, 0.04),
        'shL': (0.06, 0.06), 'shR': (0.06, 0.06), 'hipL': (0.08, 0.08), 'hipR': (0.08, 0.08),
    }
    keys = list(J.keys())
    E = [('pelvis', 'waist'), ('waist', 'chest'), ('chest', 'neckb'), ('neckb', 'neck'), ('neck', 'head'),
         ('head', 'crown'), ('head', 'chin'), ('neckb', 'shL'), ('neckb', 'shR'), ('pelvis', 'hipL'), ('pelvis', 'hipR')]
    verts = [tuple(c * s for c in J[k]) for k in keys]
    edges = [(keys.index(a), keys.index(b)) for a, b in E]
    radii = [(R[k][0] * s, R[k][1] * s) for k in keys]
    torso = _skin_obj(name + '_torso', verts, edges, radii, m_skin, 1, collection)
    torso.parent = root; parts.append(torso)
    # nose (tiny wedge) for facial readability in close shots
    bmn = bmesh.new()
    bmesh.ops.create_cone(bmn, segments=4, radius1=0.016 * s, radius2=0.004 * s, depth=0.04 * s,
                          matrix=Matrix.Translation((0, -0.098 * s, 1.595 * s)) @ Matrix.Rotation(math.radians(80), 4, 'X'))
    add(bmn, m_skin, '_nose')
    # --- hair ---
    hs = hair_style
    bmh = bmesh.new()
    def dome(scl=1.0, dz=0.0):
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
    elif hs == 'curled_babylonian':
        dome()
        _ell(bmh, (0, 0.045 * s, 1.5 * s), (0.105 * s, 0.085 * s, 0.115 * s), 12)
        for k in range(7):                                   # curled ends along the nape
            a = math.pi * (0.15 + 0.7 * k / 6)
            _ell(bmh, (0.1 * math.cos(a) * s, (0.05 + 0.05 * math.sin(a)) * s, 1.39 * s), (0.03 * s,) * 3, 8)
    elif hs == 'greek_short':
        dome(0.97, 0.005)
        for row, el in enumerate((0.15, 0.55, 0.95)[:1 if headgear in ('petasos', 'pilos', 'kausia', 'helmet', 'cap',
                                                                       'tiara_persian', 'babylonian_king', 'wig', 'polos') else 3]):
            n = (16, 13, 7)[row]
            for k in range(n):
                az = 2 * math.pi * (k + 0.5 * row) / n
                if row == 0 and math.cos(az) > 0.45:        # keep the forehead clear
                    continue
                c = (0.096 * math.cos(el) * math.sin(az) * s, (0.014 - 0.106 * math.cos(el) * math.cos(az)) * s,
                     (1.632 + 0.005 + 0.088 * math.sin(el)) * s)
                _ell(bmh, c, (0.024 * s,) * 3, 6)
    elif hs != 'shaved':
        raise ValueError('unknown hair_style %r' % hs)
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

    def shell(profile, mt, wob=0.03, rot=(0, 0, 0)):
        """profile: list of (z, rx, ry, y_offset) from top to bottom; open tube with slight folds."""
        bmg = bmesh.new()
        segs = 20
        rings = []
        ph = rnd.random() * 6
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
        o = bm_to_obj(name + '_g', bmg, mt, collection, smooth=True)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.008
        o.rotation_euler = rot
        o.parent = root; parts.append(o)
        return o

    def wrap(top, bot, nr, mt, ease=0.012, wob=0.03, extra=None, skip=None, segs=28, thick=0.008, suffix='_g'):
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
        o = add(bmg, mt, suffix)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = thick * s
        return o

    def fringe_ring(bm, pts, length, w=0.012):
        for c, th in pts:
            bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(Vector(c) * s) @ Matrix.Rotation(th, 4, 'Z') @
                                  Matrix.Diagonal((w * s, 0.01 * s, length * s, 1)))

    sw = 0.2 * fw
    full_top = [(1.47, 0.08, 0.075), (1.43, sw, 0.11), (1.3, 0.16 * fw + 0.01, 0.115), (1.08, 0.135, 0.1)]
    if garment == 'kilt':          # Egyptian shendyt: waist to knee, slight front flare
        shell([(1.06, 0.125, 0.095), (0.95, 0.15, 0.115, -0.005), (0.78, 0.17, 0.14, -0.02), (0.6, 0.18, 0.15, -0.03)], m_cloth)
    elif garment == 'loincloth':
        shell([(1.0, 0.13, 0.1), (0.9, 0.14, 0.105), (0.82, 0.13, 0.1)], m_cloth)
    elif garment == 'long_kilt':
        shell([(1.1, 0.125, 0.095), (0.95, 0.155, 0.12), (0.6, 0.175, 0.145, -0.02), (0.22, 0.19, 0.16, -0.03)], m_cloth)
    elif garment == 'sheath':      # Egyptian women's sheath dress with straps
        shell([(1.36, 0.135, 0.105), (1.25, 0.14, 0.11), (1.08, 0.12, 0.095), (0.92, 0.15 * hipw, 0.11), (0.5, 0.15, 0.12), (0.1, 0.15, 0.12)], m_cloth, wob=0.015)
    elif garment == 'exomis':
        # pinned on the left shoulder (+X); the top edge runs diagonally under the right arm (-X),
        # leaving the right shoulder and that side of the chest bare. Belted, knee length.
        def ex_extra(th, z):
            c = (1.0 - smoothstep(0.2, 0.75, math.cos(th))) * smoothstep(1.0, 1.2, z)   # hug the chest, not the +X shoulder
            return -0.035 * c, -0.014 * c
        wrap(lambda th: 1.32 + 0.13 * math.cos(th), lambda th: 0.56, 8, m_cloth, ease=0.014, wob=0.04, extra=ex_extra)
        bmp = bmesh.new()
        _ell(bmp, (0.12 * fw * s, -0.07 * s, 1.43 * s), (0.016 * s,) * 3, 8)
        add(bmp, M('pin', '#8A6A3A', 0.35, metal=0.8), '_pin')
        bc = M('belt', belt_color or '#6A4E34', 0.6)
        shell([(1.1, 0.158, 0.122), (1.06, 0.158, 0.122)], bc, wob=0.0)
    elif garment in ('chiton', 'tunic', 'himation', 'robe', 'babylonian'):
        bot = {'chiton': 0.08, 'tunic': 0.55, 'himation': 0.08, 'robe': 0.06, 'babylonian': 0.05}[garment]
        prof = full_top + [(0.93, 0.155 * hipw, 0.115), (0.6, 0.18, 0.14)]
        if bot < 0.55:
            prof += [(0.3, 0.2, 0.16), (bot, 0.22, 0.17)]
        else:
            prof[-1] = (0.55, 0.18, 0.14)
        shell(prof, m_cloth)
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
            add(bmf, m_fr, '_fringe', smooth=False)
            bc = M('belt', belt_color or frc, 0.6)
            shell([(1.11, 0.15, 0.115), (1.05, 0.15, 0.115)], bc, wob=0.0)
        elif belt_color:
            bc = M('belt', belt_color, 0.6)
            shell([(1.1, 0.14, 0.105), (1.06, 0.14, 0.105)], bc, wob=0.0)
    if garment == 'himation' or cloth2 or cloak_color:
        c2 = M('cloth2', cloth2 or cloak_color or cloth, 0.92, var=0.08, var_scale=20, translucent=0.05)
        # mantle wrapped diagonally: upper edge over the left shoulder (+X) and under the right arm (-X),
        # round the hips, hem at the calves; the left upper arm is enveloped. No object rotation.
        def m_extra(th, z):
            c = max(0.0, math.cos(th))
            k = smoothstep(0.95, 1.2, z) * (1.0 - smoothstep(1.4, 1.47, z))
            return 0.085 * c * c * k, 0.02 * c * k
        wrap(lambda th: 1.3 + 0.165 * math.cos(th) + 0.02 * math.sin(th), lambda th: 0.4 + 0.06 * math.cos(th), 10, c2,
             ease=0.032, wob=0.05, extra=m_extra, thick=0.01, suffix='_mantle')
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
    limbs = {}; knees = {}; elbows = {}; sockets = {}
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
        sv = [(0, 0, 0.045 * s), (0, 0.006 * s, -0.2 * s), (0, 0.015 * s, -0.4 * s), (0, -0.04 * s, -0.442 * s),
              (0, -0.105 * s, -0.447 * s), (0, 0.032 * s, -0.44 * s)]
        sh_ = _skin_obj(name + '_shin' + sd, sv, [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5)],
                        [(0.048 * s, 0.05 * s), (0.044 * s, 0.047 * s), (0.032 * s, 0.034 * s), (0.036 * s, 0.022 * s),
                         (0.036 * s, 0.016 * s), (0.026 * s, 0.024 * s)], m_skin, 1, collection)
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
        ua = _skin_obj(name + '_arm' + sd, [(0, 0, 0), (side * 0.025 * s, 0.01 * s, -0.29 * s), (side * 0.028 * s, 0.011 * s, -0.33 * s)],
                       [(0, 1), (1, 2)], [(0.05 * s, 0.05 * s), (0.037 * s, 0.037 * s), (0.034 * s, 0.034 * s)],
                       m_cloth if sleeve else m_skin, 1, collection)
        ua.parent = piv2
        el = bpy.data.objects.new(name + '_elbow' + sd, None); link(el, collection)
        el.parent = piv2; el.location = (side * 0.025 * s, 0.01 * s, -0.29 * s)
        fa = _skin_obj(name + '_farm' + sd, [(-side * 0.003 * s, -0.001 * s, 0.04 * s), (-side * 0.005 * s, -0.05 * s, -0.24 * s),
                                             (-side * 0.006 * s, -0.056 * s, -0.272 * s)],
                       [(0, 1), (1, 2)], [(0.036 * s, 0.036 * s), (0.026 * s, 0.028 * s), (0.024 * s, 0.026 * s)],
                       m_cloth if sleeve else m_skin, 1, collection)
        fa.parent = el
        if garment == 'babylonian':      # short sleeves
            bsl = bmesh.new()
            bmesh.ops.create_cone(bsl, segments=12, radius1=0.056 * s, radius2=0.062 * s, depth=0.2 * s,
                                  matrix=Matrix.Translation((side * 0.012 * s, 0.006 * s, -0.11 * s)), cap_ends=False)
            o = add(bsl, m_cloth, '_sleeve' + sd, parent=piv2)
            o.modifiers.new('sol', 'SOLIDIFY').thickness = 0.006 * s
        if hands:
            bmk = bmesh.new()      # mitten: flattened ellipsoid, palm facing the thigh, thumb nub in front
            _ell(bmk, (-side * 0.007 * s, -0.057 * s, -0.297 * s), (0.021 * s, 0.04 * s, 0.06 * s), 12,
                 Matrix.Rotation(-0.12, 4, 'X'))
            _ell(bmk, (-side * 0.012 * s, -0.093 * s, -0.272 * s), (0.014 * s, 0.014 * s, 0.03 * s), 8,
                 Matrix.Rotation(-0.55, 4, 'X'))
            add(bmk, m_skin, '_hand' + sd, parent=el)
        so = bpy.data.objects.new(name + '_hand_socket' + sd, None); link(so, collection)
        so.parent = el; so.location = (-side * 0.004 * s, -0.058 * s, -0.3 * s)
        so.empty_display_size = 0.05 * s
        limbs['arm' + sd] = piv2; elbows[sd] = el; sockets[sd] = so
    root['limbs'] = [limbs['legL'].name, limbs['legR'].name, limbs['armL'].name, limbs['armR'].name]
    root['knees'] = [knees['L'].name, knees['R'].name]
    root['elbows'] = [elbows['L'].name, elbows['R'].name]
    root['sockets'] = [sockets['L'].name, sockets['R'].name]
    if pose and pose != 'arms_down':
        set_pose(root, pose)
    return root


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
    'raised': ((-2.75, -0.18, 0.0), (-0.15, 0.0, 0.0)),
    'greet': ((-0.8, -0.35, 0.0), (-1.7, 0.0, 0.25)),
}
_HOLD_ARMS = {
    'carry': ((0.0, -0.06, 0.0), (-0.15, 0.0, 0.0)),
    'front': ((-0.3, -0.12, 0.0), (-1.3, 0.0, 0.0)),
    'shoulder': ((-0.65, -0.4, 0.0), (-2.25, 0.0, 0.0)),
    'raised': ((-2.75, -0.15, 0.0), (-0.15, 0.0, 0.0)),
    'pull': ((-0.95, 0.04, 0.0), (-0.3, 0.0, 0.0)),
}


def set_pose(root, pose, side='L'):
    """Static pose for crowds (call before bake_person). pose: arms_down | arm_forward | hand_on_hip |
    raised | greet. side picks the active arm for one-armed poses (default 'L' = -X pivot = the
    figure's anatomical RIGHT hand, which stays free of the mantle)."""
    if pose in (None, 'arms_down'):
        for sd in ('L', 'R'):
            _arm_pose(root, sd, (0, 0, 0), (-0.1, 0, 0))
        return root
    if pose not in _POSE_ARMS:
        raise ValueError('unknown pose %r' % pose)
    a, e = _POSE_ARMS[pose]
    _arm_pose(root, side, a, e)
    other = 'L' if _side_idx(side) == 1 else 'R'
    if pose == 'hand_on_hip':
        _arm_pose(root, other, (-0.05, 0.0, 0.0), (-0.2, 0, 0))
    elif pose == 'greet':
        _arm_pose(root, other, (-0.05, 0.03, 0.0), (-0.25, 0, 0))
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


def hold(prop, person_root, side='L', pose='carry', offset=(0, 0, 0), rot=(0, 0, 0), lean_deg=12.0):
    """Put prop in the hand: parent it to hand_socket(person_root, side) and set a static arm pose on
    that arm (overriding walk()'s swing there, whether walk() ran before or after). side: 'L' (default,
    -X pivot, the figure's anatomical right hand) or 'R'.
    pose: carry (arm down, e.g. jug by the handle) | front (forearm forward: spear, shield, tray) |
          shoulder (hand up by the shoulder: bundle, pole) | raised (arm overhead) |
          pull (BOTH arms forward-down and the root leans forward lean_deg: rope haulers).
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
        person_root['lean'] = math.radians(lean_deg)
        person_root.rotation_euler.x = math.radians(lean_deg)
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


def walk(root, path_pts, speed=1.3, fps=24, start_frame=1, stride_deg=24, arm_deg=18, idle=False,
         seed=None, knee=True, turn=False):
    """Keyframe root along polyline at walking speed; limbs swing (sin modifiers).

    Knees flex (two FNGENERATORs at 1x and 2x the stride frequency, phase-locked to that leg's hip
    swing) so the swinging leg bends and the stance leg stays nearly straight; knee=False disables.
    The per-limb phase jitter is seeded (seed, default derived from the root name), so renders are
    reproducible. turn=True also keys the heading at every corner of the path (default: the figure
    faces along the first segment only). Arms posed by hold() keep their pose."""
    import zlib
    rng = random.Random(seed if seed is not None else zlib.crc32(root.name.encode()))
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
    freq = speed / (0.75 * 1.0) / fps * 2 * math.pi * 0.5  # radians per frame (step ~0.75 m)
    names = root['limbs']
    knees = list(root['knees']) if 'knees' in root else []
    for i, nm in enumerate(names):
        ob = bpy.data.objects[nm]
        off = (0 if i in (0, 3) else math.pi) + rng.random() * 0.2
        if i >= 2 and 'hold_pose' in ob:
            continue
        ob.rotation_euler = (0, 0, 0)
        ob.keyframe_insert('rotation_euler', index=0, frame=1)
        for fc in fcurves_of(ob):
            if fc.data_path == 'rotation_euler' and fc.array_index == 0:
                md = fc.modifiers.new('FNGENERATOR')
                md.function_type = 'SIN'
                amp = math.radians(stride_deg if i < 2 else arm_deg)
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
    """Static copy of a person (linked data), e.g. for crowds standing still."""
    root = bpy.data.objects.new(template_root.name + '_i', None); link(root, collection)
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    def copy_tree(src, parent):
        for ch in src.children:
            c = ch.copy(); link(c, collection); c.parent = parent
            c.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
            if c.animation_data:
                c.animation_data_clear()
            copy_tree(ch, c)
    copy_tree(template_root, root)
    return root


def bake_person(root, name=None):
    """Freeze a figure (and any held props) into a single mesh object (fast to instance in crowds)."""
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

def make_bird(name, span=1.0, color='#2A2622', mat_=None, collection=None):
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


def fly_circle(root, wings, center, radius, height, period_s=20.0, fps=24, phase=0.0, flap_hz=2.5,
               glide=False, total_frames=1500):
    """Bird circling (kites/gulls). Uses keyframed angle via an empty pivot."""
    piv = bpy.data.objects.new(root.name + '_piv', None); link(piv)
    piv.location = (center[0], center[1], height)
    root.parent = piv
    root.location = (radius, 0, 0)
    root.rotation_euler = (0, 0.25, 0)
    piv.rotation_euler = (0, 0, phase)
    piv.keyframe_insert('rotation_euler', index=2, frame=0)
    piv.rotation_euler = (0, 0, phase + 2 * math.pi * total_frames / (period_s * fps))
    piv.keyframe_insert('rotation_euler', index=2, frame=total_frames)
    _linear_fcurves(piv)
    for i, w_ in enumerate(wings):
        w_.rotation_euler = (0, 0, 0)
        w_.keyframe_insert('rotation_euler', index=1, frame=1)
        for fc in fcurves_of(w_):
            md = fc.modifiers.new('FNGENERATOR'); md.function_type = 'SIN'
            md.amplitude = math.radians(10 if glide else 35) * (1 if i else -1)
            md.phase_multiplier = 2 * math.pi * flap_hz / fps
            md.use_additive = True


def fly_line(root, wings, p0, p1, frames, flap_hz=3.0, fps=24, start=1):
    root.location = p0; root.keyframe_insert('location', frame=start)
    root.location = p1; root.keyframe_insert('location', frame=start + frames)
    d = Vector(p1) - Vector(p0)
    root.rotation_euler = (0, 0, math.atan2(-d.x, d.y) + math.pi)
    _linear_fcurves(root)
    for i, w_ in enumerate(wings):
        w_.keyframe_insert('rotation_euler', index=1, frame=1)
        for fc in fcurves_of(w_):
            md = fc.modifiers.new('FNGENERATOR'); md.function_type = 'SIN'
            md.amplitude = math.radians(35) * (1 if i else -1)
            md.phase_multiplier = 2 * math.pi * flap_hz / fps
            md.use_additive = True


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

def render_shot(cam, f0, f1, outdir, step=1, frames=None):
    sc = bpy.context.scene
    sc.camera = cam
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
