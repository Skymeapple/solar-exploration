"""08 - The Walls of Babylon and the Ishtar Gate (Nebuchadnezzar II), c. 575 BCE.

Built from research/08_walls_of_babylon.md.
Moment: Akitu New Year (Nisannu, early April), ~08:00 local; sun elevation 25 deg, azimuth 97 deg.

Layout is authored in a LOCAL frame: origin = Ishtar Gate passage axis on the Nemetti-Enlil line,
local +Y = the direction the gate faces (outward), Processional Way along local Y.
A root empty rotates the whole layout so the gate faces NNE (bearing ROT_DEG); see notes:
with a due-north facade and a sun at az 97 the facade would be in full shadow, so the plan
is skewed a little (within the uncertainty of the site grid) to let the morning sun rake it.

Local layout (metres):
  Nemetti-Enlil (outer inner wall)  centre y = 0      (3.7 m thick)
  military road                    y = -1.85 .. -9.05 (7.2 m)
  Imgur-Enlil (main wall)           y = -9.05 .. -15.55 (6.5 m thick)
  forward Ishtar Gate               x +-15, y -3 .. 6.5, ~14 m high
  main Ishtar Gate                  x +-22, y -32 .. -9, ~25 m high
  lion-lined Processional Way       street x +-10, walls to y = 210 (north of the gate)
  moat                              y 18 .. 68 (50 m), crossed by the walled street
  Euphrates                         centre x = -380
  Etemenanki                        (0, -960) ; Esagila (-150, -1180)
"""
import math, random
import bpy, bmesh
import numpy as np
import wonders as W
from wonders import Vector, Matrix

SUN_ELEV, SUN_AZ = 25.0, 97.0
ROT_DEG = 20.0                    # bearing of the gate's facing / street axis (local +Y)
RENDER = dict(exposure=0.0)

RIVER_X = -380.0
MOAT_Y0, MOAT_Y1 = 18.0, 68.0
CITY_E, CITY_S, CITY_W = 1350.0, -2500.0, -305.0
WATER_Z = -2.2
ZIG = (0.0, -960.0)
ESAG = (-150.0, -1180.0)

_r = math.radians(ROT_DEG)


def T(p):
    """local -> world (rotate clockwise by ROT_DEG about Z)."""
    x, y, z = p
    return (x * math.cos(_r) + y * math.sin(_r), -x * math.sin(_r) + y * math.cos(_r), z)


# ----------------------------------------------------------------------------
# terrain
# ----------------------------------------------------------------------------

def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    z = 0.12 * W.fbm(X, Y, 0.03, 3, seed=1) + 0.5 * W.fbm(X, Y, 0.002, 3, seed=2) * W.smoothstep(150, 900, np.abs(Y - 200) + 0 * X)
    # Euphrates channel
    dr = np.abs(X - RIVER_X - 25 * np.sin(Y / 700.0))
    z = z - 5.0 * W.smoothstep(68, 52, dr)
    # moats (north, east, south), not under the walled street causeway
    m = np.zeros_like(X)
    north = W.smoothstep(MOAT_Y0 - 1, MOAT_Y0 + 5, Y) * W.smoothstep(MOAT_Y1 + 1, MOAT_Y1 - 5, Y) * \
        W.smoothstep(CITY_W - 60, CITY_W - 20, X) * W.smoothstep(CITY_E + 75, CITY_E + 65, X)
    north = north * W.smoothstep(23, 29, np.abs(X))
    east = W.smoothstep(CITY_E + 17, CITY_E + 23, X) * W.smoothstep(CITY_E + 69, CITY_E + 63, X) * \
        W.smoothstep(CITY_S - 70, CITY_S - 60, Y) * W.smoothstep(MOAT_Y1 + 1, MOAT_Y1 - 5, Y)
    south = W.smoothstep(CITY_S - 17, CITY_S - 23, Y) * W.smoothstep(CITY_S - 69, CITY_S - 63, Y) * \
        W.smoothstep(CITY_W - 60, CITY_W - 20, X) * W.smoothstep(CITY_E + 75, CITY_E + 65, X)
    m = np.maximum(np.maximum(north, east), south)
    z = z - 5.0 * m
    return z


# ----------------------------------------------------------------------------
# materials
# ----------------------------------------------------------------------------

def mat_paving(name='Paving'):
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = 0.6
    tc = n.new('ShaderNodeTexCoord')
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.inputs['Color1'].default_value = W.hexc('#D9CFB8')
    br.inputs['Color2'].default_value = W.hexc('#C8BB9F')
    br.inputs['Mortar'].default_value = W.hexc('#3A3026')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.018
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = 1.05
    br.inputs['Row Height'].default_value = 1.05
    L.new(tc.outputs['Object'], br.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.85; mr.inputs['To Max'].default_value = 1.08
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    mx.inputs['Factor'].default_value = 1.0
    L.new(br.outputs['Color'], mx.inputs['A'])
    cc = n.new('ShaderNodeCombineColor')
    for i in range(3):
        L.new(mr.outputs['Result'], cc.inputs[i])
    L.new(cc.outputs[0], mx.inputs['B'])
    L.new(mx.outputs['Result'], p.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; bp.inputs['Distance'].default_value = 0.01
    L.new(br.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], p.inputs['Normal'])
    W._finish_material(m, p.outputs[0])
    return m


def mat_glaze(name, color, color2=None, rough=0.16, coat=0.35, tilt=0.5, scales=0.0, joint='#0E1626',
              ch=0.088, cw=0.34, jw=0.011, jitter=0.12):
    """Glazed baked brick: per-brick colour jitter and per-brick facet tilt (breaks up mirror-like
    reflections the way hand-laid glazed bricks do), dark joints, optional moulded scale pattern."""
    m = W._new_mat(name)
    nt = m.node_tree; n = nt.nodes; L = nt.links

    def math_(op, a, b=None):
        nd = n.new('ShaderNodeMath'); nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]
    p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.5
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = 0.1
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    v = math_('DIVIDE', sep.outputs['Z'], ch)
    row = math_('FLOOR', v); fv = math_('FRACT', v)
    hor = math_('ADD', sep.outputs['X'], sep.outputs['Y'])
    u = math_('ADD', math_('DIVIDE', hor, cw), math_('MULTIPLY', row, 0.5))
    col = math_('FLOOR', u); fu = math_('FRACT', u)
    cmb = n.new('ShaderNodeCombineXYZ'); L.new(col, cmb.inputs[0]); L.new(row, cmb.inputs[1])
    wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(cmb.outputs[0], wn.inputs['Vector'])
    rgb = n.new('ShaderNodeSeparateColor'); L.new(wn.outputs['Color'], rgb.inputs[0])
    # colour: mix toward color2 per brick, slight brightness jitter
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    L.new(math_('MULTIPLY', wn.outputs['Value'], 0.9 if color2 else 0.0), mx.inputs['Factor'])
    mx.inputs['A'].default_value = W.hexc(color); mx.inputs['B'].default_value = W.hexc(color2 or color)
    br = n.new('ShaderNodeMix'); br.data_type = 'RGBA'; br.blend_type = 'MULTIPLY'; br.inputs['Factor'].default_value = 1.0
    L.new(mx.outputs['Result'], br.inputs['A'])
    bv = math_('ADD', math_('MULTIPLY', rgb.outputs['Blue'], 2 * jitter), 1 - jitter)
    cc = n.new('ShaderNodeCombineColor')
    for i in range(3):
        L.new(bv, cc.inputs[i])
    L.new(cc.outputs[0], br.inputs['B'])
    # joints
    jh = math_('LESS_THAN', fv, jw / ch); jv = math_('LESS_THAN', fu, jw / cw)
    jm = math_('MAXIMUM', jh, jv)
    jc = n.new('ShaderNodeMix'); jc.data_type = 'RGBA'
    L.new(jm, jc.inputs['Factor']); L.new(br.outputs['Result'], jc.inputs['A']); jc.inputs['B'].default_value = W.hexc(joint)
    colout = jc.outputs['Result']
    # facet tilt + joint groove
    tu = math_('MULTIPLY', math_('SUBTRACT', fu, 0.5), math_('SUBTRACT', rgb.outputs['Red'], 0.5))
    tv = math_('MULTIPLY', math_('SUBTRACT', fv, 0.5), math_('MULTIPLY', math_('SUBTRACT', rgb.outputs['Green'], 0.5), 0.3))
    hgt = math_('SUBTRACT', math_('MULTIPLY', math_('ADD', tu, tv), tilt), math_('MULTIPLY', jm, 0.25))
    if scales > 0:
        vo = n.new('ShaderNodeTexVoronoi'); vo.feature = 'F1'
        vo.inputs['Scale'].default_value = 52.0
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 1.6)
        L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], vo.inputs['Vector'])
        sc_ = math_('MULTIPLY', math_('POWER', vo.outputs['Distance'], 0.6), scales)
        hgt = math_('ADD', hgt, sc_)
        # scale rims slightly darker (glaze pools in the hollows)
        dk = n.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'
        L.new(math_('MULTIPLY', math_('SUBTRACT', 1.0, math_('POWER', vo.outputs['Distance'], 0.5)), 0.12), dk.inputs['Factor'])
        L.new(colout, dk.inputs['A']); dk.inputs['B'].default_value = (0.55, 0.45, 0.3, 1)
        colout = dk.outputs['Result']
    L.new(colout, p.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.05
    L.new(hgt, bp.inputs['Height']); L.new(bp.outputs['Normal'], p.inputs['Normal'])
    W._finish_material(m, p.outputs[0])
    return m


def build_mats():
    M = {}
    M['glaze_old'] = W.mat('GlazeBlue', '#1F4FA0', rough=0.15, spec=0.5, coat=0.4, var=0.35, var_scale=0.35,
                       var_color='#2F6FB0', courses=dict(h=0.088, w=0.011, depth=0.55, vjoint=0.34, block_var=0.16),
                       bump=0.04, bump_scale=30)
    M['glaze'] = mat_glaze('GlazeBrickBlue', '#1F4FA0', '#2A63AE', rough=0.17, coat=0.35, tilt=0.55)
    # long street walls are seen at grazing angles: weathered satin glaze, stronger per-brick facets
    M['glaze_wall'] = mat_glaze('GlazeBrickBlueWall', '#1F4FA0', '#2A63AE', rough=0.32, coat=0.12, tilt=1.4)
    RC = dict(h=0.088, w=0.01, depth=0.3, vjoint=0.34, block_var=0.06)
    M['yellow'] = W.mat('GlazeYellow', '#D8A43E', rough=0.18, spec=0.5, coat=0.3, var=0.15, var_scale=3, courses=RC)
    M['white'] = W.mat('GlazeWhite', '#EDE6D2', rough=0.15, spec=0.5, coat=0.3, var=0.08, var_scale=3, courses=RC)
    M['mane_y'] = W.mat('ManeYellow', '#E2B23A', rough=0.18, spec=0.5, coat=0.3, bump=0.3, bump_scale=25, courses=RC)
    M['mane_r'] = W.mat('ManeRed', '#C2502A', rough=0.18, spec=0.5, coat=0.3, bump=0.3, bump_scale=25, courses=RC)
    M['petal'] = W.mat('RosettePetal', '#F1EBDC', rough=0.15, coat=0.3)
    M['centre'] = W.mat('RosetteCentre', '#E2B23A', rough=0.15, coat=0.3)
    M['black'] = W.mat('GlazeBlack', '#1C1A1E', rough=0.2, coat=0.3)
    M['baked'] = W.mat('BakedBrick', '#B68A5C', rough=0.85, var=0.12, var_scale=0.4,
                       courses=dict(h=0.088, w=0.012, depth=0.35, vjoint=0.34, block_var=0.1), dirt=0.2, dirt_color='#8A6A4A')
    M['mud'] = W.mat('MudBrick', '#B79D78', rough=0.95, var=0.3, var_scale=0.12, var_color='#9C8260',
                     courses=dict(h=0.10, w=0.014, depth=0.35, vjoint=0.34, block_var=0.18), dirt=0.3, dirt_color='#7E6A4E',
                     bump=0.35, bump_scale=6)
    M['mud_far'] = W.mat('MudBrickFar', '#B39874', rough=0.95, var=0.1, var_scale=0.05)
    M['house'] = W.mat('HousePlaster', '#C2A983', rough=0.95, var=0.18, var_scale=0.08, dirt=0.2, dirt_color='#94805F')
    M['house2'] = W.mat('HousePlaster2', '#CFB894', rough=0.95, var=0.18, var_scale=0.08, dirt=0.2, dirt_color='#94805F')
    M['house3'] = W.mat('HousePlaster3', '#A98F6C', rough=0.95, var=0.18, var_scale=0.08, dirt=0.2, dirt_color='#86704F')
    M['dragon'] = mat_glaze('GlazeDragon', '#EBDDB0', '#E2CB8A', rough=0.17, coat=0.3, tilt=0.3, scales=0.3,
                            joint='#6A5A3A', jitter=0.06)
    M['bullglaze'] = mat_glaze('GlazeBull', '#C8913C', '#BC8432', rough=0.18, coat=0.3, tilt=0.3, joint='#5A4020', jitter=0.06)
    M['bluegreen'] = mat_glaze('GlazeBlueGreen', '#2C8A86', '#3A9C90', rough=0.17, coat=0.3, tilt=0.3, joint='#163A3A', jitter=0.05)
    M['lionwhite'] = mat_glaze('GlazeLionWhite', '#EDE6D2', '#E6DCC2', rough=0.16, coat=0.3, tilt=0.3, joint='#6A6050', jitter=0.05)
    M['lionyellow'] = mat_glaze('GlazeLionYellow', '#D8A43E', '#CF9A36', rough=0.18, coat=0.3, tilt=0.3, joint='#5A4020', jitter=0.05)
    M['outline'] = W.mat('GlazeOutline', '#1C1A1E', rough=0.25, coat=0.3)
    M['bitbrick'] = W.mat('BitumenBrick', '#5C4636', rough=0.7, var=0.25, var_scale=0.6, var_color='#2E241C',
                          courses=dict(h=0.088, w=0.012, depth=0.5, vjoint=0.34, block_var=0.2))
    M['reedmat'] = W.mat('ReedMatLayer', '#6E5A3C', rough=0.9, bump=0.4, bump_scale=60)
    M['earth'] = W.mat('PackedEarth', '#9C8664', rough=0.95, var=0.2, var_scale=0.3)
    M['dragon_old'] = W.mat('GlazeWhiteScaled', '#EDE6D2', rough=0.15, spec=0.5, coat=0.3, var=0.08, var_scale=3, bump=0.15, bump_scale=45,
                        courses=dict(h=0.088, w=0.01, depth=0.3, vjoint=0.34, block_var=0.06))
    M['bitumen'] = W.mat('Bitumen', '#1A1612', rough=0.4)
    M['cedar'] = W.mat('Cedar', '#8A5532', rough=0.6, var=0.25, var_scale=8, var_color='#5E3820', bump=0.2, bump_scale=30)
    M['bronze'] = W.mat('Bronze', '#A07A42', rough=0.3, metal=1.0)
    M['gold'] = W.mat('Gold', '#D9AE52', rough=0.22, metal=1.0)
    M['paving'] = mat_paving()
    M['breccia'] = W.mat('Breccia', '#9A5A48', rough=0.45, var=0.5, var_scale=6, var_color='#D8C2B0')
    M['ground'] = W.mat_ground('Alluvium', ['#B8A07A', '#A88F6B', '#9E8E68'], scale=0.004, detail_scale=0.1,
                               bump=0.2, bump_scale=0.8, low=(-3.0, -1.0, '#6B6440', '#7A6A4A'))
    M['field'] = W.mat('Barley', '#7C8A3E', rough=0.9, var=0.4, var_scale=0.05, var_color='#A39A52', bump=0.3, bump_scale=6)
    M['water'] = W.mat_water('Euphrates', color='#4F5E48', rough=0.06, wave_scale=0.5, wave_strength=0.3, anim_speed=0.01)
    M['palm_trunk'] = W.mat('PalmTrunk', '#6E5A44', 0.9, bump=0.4, bump_scale=20)
    M['palm_leaf'] = W.mat_leaf('PalmLeaf', '#56693A', 0.35, var_color='#7A8240')
    M['reed'] = W.mat_leaf('Reed', '#8A9150', 0.4, var_color='#B0A866')
    M['tamarisk'] = W.mat_leaf('Tamarisk', '#6F7E5A', 0.3, var_color='#8C8F6A')
    M['bark'] = W.mat('Bark', '#5A4A3A', 0.9)
    M['wood'] = W.mat('Wood', '#6B4A2E', 0.7, var=0.2, var_scale=6)
    M['wicker'] = W.mat('Wicker', '#A88A55', 0.8, bump=0.5, bump_scale=60)
    M['linen_red'] = W.mat('CanopyRed', '#9A3B2E', 0.85, translucent=0.15)
    M['horse'] = W.mat('Horse', '#6A4A32', 0.6, var=0.1, var_scale=3)
    return M


# ----------------------------------------------------------------------------
# relief animals (skin modifier quadrupeds flattened into low relief)
# ----------------------------------------------------------------------------

def _skel(name, J, E, R, mat, subdiv=1):
    keys = list(J.keys())
    verts = [J[k] for k in keys]
    edges = [(keys.index(a), keys.index(b)) for a, b in E]
    radii = [R.get(k, 0.06) for k in keys]
    ob = W.skeleton_statue(name, verts, edges, radii, mat, subdiv=subdiv)
    W.apply_modifiers(ob)
    return ob


def _legs(J, E, R, root, spec):
    """spec: list of (prefix, [(x,y,z),...], [radii])"""
    for pre, pts, rads in spec:
        prev = root
        for i, (p, r) in enumerate(zip(pts, rads)):
            k = '%s%d' % (pre, i)
            J[k] = p; R[k] = r
            E.append((prev, k)); prev = k


def animal_body(kind, name, mats, flatten=0.42, relief=True, outline=None):
    """Returns a mesh object, body along +X, standing on z=0, thin along Y (relief)."""
    J, E, R = {}, [], {}
    parts = []
    if kind == 'lion':
        J.update({'hip': (-0.72, 0, 0.66), 'back': (-0.2, 0, 0.68), 'sh': (0.42, 0, 0.70), 'chest': (0.55, 0, 0.52),
                  'neck': (0.74, 0, 0.84), 'head': (0.94, 0, 0.88), 'snout': (1.14, 0, 0.84), 'jaw': (1.1, 0, 0.72),
                  'ear': (0.9, 0, 1.03)})
        R.update({'hip': 0.19, 'back': 0.16, 'sh': 0.22, 'chest': 0.19, 'neck': 0.16, 'head': 0.15, 'snout': 0.085,
                  'jaw': 0.06, 'ear': 0.04})
        E += [('hip', 'back'), ('back', 'sh'), ('sh', 'chest'), ('sh', 'neck'), ('neck', 'head'), ('head', 'snout'),
              ('head', 'jaw'), ('head', 'ear')]
        _legs(J, E, R, 'hip', [('t', [(-0.92, 0, 0.66), (-1.12, 0, 0.5), (-1.2, 0, 0.36), (-1.1, 0, 0.3)], [0.045, 0.035, 0.03, 0.065]),
                               ('ra', [(-0.82, -0.08, 0.5), (-0.98, -0.08, 0.3), (-1.0, -0.08, 0.06), (-0.88, -0.08, 0.03)], [0.13, 0.07, 0.055, 0.05]),
                               ('rb', [(-0.6, 0.08, 0.5), (-0.55, 0.08, 0.3), (-0.5, 0.08, 0.06), (-0.37, 0.08, 0.03)], [0.13, 0.07, 0.055, 0.05])])
        _legs(J, E, R, 'sh', [('fa', [(0.55, -0.08, 0.45), (0.64, -0.08, 0.24), (0.76, -0.08, 0.06), (0.88, -0.08, 0.03)], [0.1, 0.07, 0.055, 0.05]),
                              ('fb', [(0.36, 0.08, 0.45), (0.33, 0.08, 0.24), (0.3, 0.08, 0.06), (0.42, 0.08, 0.03)], [0.1, 0.07, 0.055, 0.05])])
        body = _skel(name + '_b', J, E, R, mats[0])
        mJ = {'m0': (0.34, 0, 0.74), 'm1': (0.6, 0, 0.86), 'm2': (0.8, 0, 0.96), 'm3': (0.56, 0, 0.5), 'm4': (0.82, 0, 0.74)}
        mE = [('m0', 'm1'), ('m1', 'm2'), ('m1', 'm3'), ('m1', 'm4')]
        mR = {'m0': 0.2, 'm1': 0.27, 'm2': 0.2, 'm3': 0.17, 'm4': 0.17}
        mane = _skel(name + '_m', mJ, mE, mR, mats[1])
        parts = [body, mane]
    elif kind == 'bull':
        J.update({'hip': (-0.7, 0, 0.78), 'back': (-0.15, 0, 0.8), 'sh': (0.4, 0, 0.84), 'hump': (0.3, 0, 0.98),
                  'chest': (0.5, 0, 0.6), 'neck': (0.75, 0, 0.82), 'head': (0.96, 0, 0.78), 'snout': (1.1, 0, 0.56),
                  'h0': (0.98, 0, 0.92), 'h1': (1.1, 0, 1.06), 'h2': (1.25, 0, 1.08), 'ear': (0.86, 0, 0.92)})
        R.update({'hip': 0.25, 'back': 0.26, 'sh': 0.29, 'hump': 0.18, 'chest': 0.25, 'neck': 0.19, 'head': 0.14,
                  'snout': 0.1, 'h0': 0.05, 'h1': 0.04, 'h2': 0.018, 'ear': 0.04})
        E += [('hip', 'back'), ('back', 'sh'), ('sh', 'hump'), ('sh', 'chest'), ('sh', 'neck'), ('neck', 'head'),
              ('head', 'snout'), ('head', 'h0'), ('h0', 'h1'), ('h1', 'h2'), ('head', 'ear')]
        _legs(J, E, R, 'hip', [('t', [(-0.88, 0, 0.78), (-0.95, 0, 0.5), (-0.95, 0, 0.26)], [0.04, 0.03, 0.06]),
                               ('ra', [(-0.8, -0.08, 0.5), (-0.92, -0.08, 0.3), (-0.95, -0.08, 0.03)], [0.12, 0.06, 0.06]),
                               ('rb', [(-0.55, 0.08, 0.5), (-0.5, 0.08, 0.3), (-0.45, 0.08, 0.03)], [0.12, 0.06, 0.06])])
        _legs(J, E, R, 'sh', [('fa', [(0.55, -0.08, 0.45), (0.66, -0.08, 0.22), (0.72, -0.08, 0.03)], [0.09, 0.06, 0.06]),
                              ('fb', [(0.36, 0.08, 0.45), (0.3, 0.08, 0.22), (0.3, 0.08, 0.03)], [0.09, 0.06, 0.06])])
        parts = [_skel(name + '_b', J, E, R, mats[0])]
        # blue-green details: horns, hooves, tail tuft, dewlap line
        dm = mats[1] if len(mats) > 1 else mats[0]
        parts.append(_skel(name + '_hn', {'a': (0.97, 0.02, 0.9), 'b': (1.1, 0.02, 1.06), 'c': (1.26, 0.02, 1.09)}, [('a', 'b'), ('b', 'c')],
                           {'a': 0.055, 'b': 0.042, 'c': 0.016}, dm))
        for (fx, fy) in ((-0.95, -0.08), (-0.45, 0.08), (0.72, -0.08), (0.3, 0.08)):
            parts.append(_skel(name + '_hf', {'a': (fx, fy, 0.13), 'b': (fx + 0.03, fy, 0.025)}, [('a', 'b')], {'a': 0.062, 'b': 0.07}, dm))
        parts.append(_skel(name + '_tt', {'a': (-0.95, 0.02, 0.34), 'b': (-0.95, 0.02, 0.18)}, [('a', 'b')], {'a': 0.05, 'b': 0.07}, dm))
        parts.append(_skel(name + '_dw', {'a': (0.62, 0.06, 0.6), 'b': (0.85, 0.06, 0.68)}, [('a', 'b')], {'a': 0.05, 'b': 0.04}, dm))
    elif kind == 'dragon':   # mushhushshu: slender scaly body, long neck, horned snake head, forked tongue,
        #                          lion forelegs, eagle-talon hind legs, upright scorpion-sting tail
        J.update({'hip': (-0.48, 0, 0.66), 'back': (-0.08, 0, 0.62), 'sh': (0.3, 0, 0.66), 'n1': (0.45, 0, 0.84),
                  'n2': (0.53, 0, 1.03), 'n3': (0.6, 0, 1.18), 'head': (0.69, 0, 1.27), 'h2': (0.8, 0, 1.27),
                  'snout': (0.92, 0, 1.24), 'nose': (0.99, 0, 1.22), 'tg0': (1.07, 0, 1.215), 'tg1': (1.14, 0, 1.25),
                  'tg2': (1.14, 0, 1.18), 'jaw': (0.86, 0, 1.2),
                  'hn0': (0.68, 0, 1.36), 'hn1': (0.64, 0, 1.47), 'hn2': (0.6, 0, 1.55), 'hn3': (0.66, 0, 1.58),
                  'cr0': (0.6, 0, 1.31), 'cr1': (0.53, 0, 1.36), 'eye': (0.77, 0.05, 1.29)})
        R.update({'hip': 0.15, 'back': 0.125, 'sh': 0.14, 'n1': 0.1, 'n2': 0.085, 'n3': 0.075, 'head': 0.07, 'h2': 0.06,
                  'snout': 0.045, 'nose': 0.032, 'tg0': 0.008, 'tg1': 0.006, 'tg2': 0.006, 'jaw': 0.03,
                  'hn0': 0.026, 'hn1': 0.02, 'hn2': 0.016, 'hn3': 0.012, 'cr0': 0.03, 'cr1': 0.016, 'eye': 0.022})
        E += [('hip', 'back'), ('back', 'sh'), ('sh', 'n1'), ('n1', 'n2'), ('n2', 'n3'), ('n3', 'head'), ('head', 'h2'),
              ('h2', 'snout'), ('snout', 'nose'), ('nose', 'tg0'), ('tg0', 'tg1'), ('tg0', 'tg2'), ('h2', 'jaw'),
              ('head', 'hn0'), ('hn0', 'hn1'), ('hn1', 'hn2'), ('hn2', 'hn3'), ('head', 'cr0'), ('cr0', 'cr1'), ('h2', 'eye')]
        # upright scorpion tail: rises vertically, segmented, curling forward to the sting
        _legs(J, E, R, 'hip', [('t', [(-0.66, 0, 0.72), (-0.8, 0, 0.84), (-0.86, 0, 1.0), (-0.86, 0, 1.15), (-0.82, 0, 1.28),
                                      (-0.74, 0, 1.34), (-0.67, 0, 1.3), (-0.64, 0, 1.24)],
                                [0.09, 0.075, 0.062, 0.055, 0.05, 0.045, 0.03, 0.008]),
                               # eagle hind legs: feathered thigh, scaly shank, talons
                               ('ra', [(-0.56, -0.08, 0.46), (-0.46, -0.08, 0.3), (-0.56, -0.08, 0.08)], [0.11, 0.05, 0.035]),
                               ('rb', [(-0.34, 0.08, 0.46), (-0.22, 0.08, 0.3), (-0.3, 0.08, 0.08)], [0.11, 0.05, 0.035])])
        for pre, fx, fy in (('ta', -0.56, -0.08), ('tb', -0.3, 0.08)):
            for k, (dx, dz) in enumerate(((0.13, -0.07), (0.07, -0.075), (-0.1, -0.06))):
                kk = '%s%d' % (pre, k)
                J[kk] = (fx + dx, fy, 0.08 + dz); R[kk] = 0.016
                E.append(('r%s2' % pre[1], kk))
        # lion forelegs with paws
        _legs(J, E, R, 'sh', [('fa', [(0.42, -0.08, 0.44), (0.5, -0.08, 0.22), (0.58, -0.08, 0.05), (0.68, -0.08, 0.035)], [0.075, 0.05, 0.042, 0.04]),
                              ('fb', [(0.24, 0.08, 0.44), (0.2, 0.08, 0.22), (0.18, 0.08, 0.05), (0.28, 0.08, 0.035)], [0.075, 0.05, 0.042, 0.04])])
        parts = [_skel(name + '_b', J, E, R, mats[0])]
    elif kind == 'horse':
        J.update({'hip': (-0.75, 0, 1.15), 'back': (-0.15, 0, 1.12), 'sh': (0.45, 0, 1.18), 'chest': (0.6, 0, 0.98),
                  'neck': (0.8, 0, 1.45), 'poll': (0.95, 0, 1.68), 'head': (1.12, 0, 1.55), 'muzzle': (1.25, 0, 1.36),
                  'ear': (0.95, 0, 1.8)})
        R.update({'hip': 0.3, 'back': 0.29, 'sh': 0.3, 'chest': 0.26, 'neck': 0.17, 'poll': 0.1, 'head': 0.1,
                  'muzzle': 0.08, 'ear': 0.03})
        E += [('hip', 'back'), ('back', 'sh'), ('sh', 'chest'), ('sh', 'neck'), ('neck', 'poll'), ('poll', 'head'),
              ('head', 'muzzle'), ('poll', 'ear')]
        _legs(J, E, R, 'hip', [('t', [(-0.95, 0, 1.1), (-1.05, 0, 0.75)], [0.08, 0.06]),
                               ('ra', [(-0.8, -0.18, 0.75), (-0.88, -0.18, 0.4), (-0.86, -0.18, 0.04)], [0.13, 0.05, 0.06]),
                               ('rb', [(-0.7, 0.18, 0.75), (-0.75, 0.18, 0.4), (-0.72, 0.18, 0.04)], [0.13, 0.05, 0.06])])
        _legs(J, E, R, 'sh', [('fa', [(0.55, -0.18, 0.75), (0.55, -0.18, 0.4), (0.57, -0.18, 0.04)], [0.1, 0.05, 0.06]),
                              ('fb', [(0.45, 0.18, 0.75), (0.45, 0.18, 0.4), (0.47, 0.18, 0.04)], [0.1, 0.05, 0.06])])
        parts = [_skel(name + '_b', J, E, R, mats[0])]
    ob = W.join(parts, name) if len(parts) > 1 else parts[0]
    ob.name = name
    ol = None
    if relief and outline is not None:
        # dark contour: an inflated, very thin copy behind the relief shows as an outline on the wall
        ol = ob.copy(); ol.data = ob.data.copy(); W.link(ol)
        for v in ol.data.vertices:
            n_ = Vector((v.normal.x, 0.0, v.normal.z))
            if n_.length > 1e-6:
                v.co += n_.normalized() * 0.028
        ol.data.materials.clear(); ol.data.materials.append(outline)
        for pl in ol.data.polygons:
            pl.material_index = 0
        ol.data.transform(Matrix.Diagonal((1, 0.11, 1, 1)))
    if relief:
        ob.data.transform(Matrix.Diagonal((1, flatten, 1, 1)))
        # moulded-brick relief: flatten the crown of the relief into a near-flat face
        cap = 0.075
        for v in ob.data.vertices:
            if v.co.y > cap:
                v.co.y = cap + (v.co.y - cap) * 0.25
        if ol is not None:
            ob = W.join([ob, ol], name)
    ob.data.shade_smooth()
    return ob


def rosette_strip(name, length, mats, spacing=0.62, r=0.2, depth=0.05, border=True):
    """Row of 8-petal rosettes along X (front faces +Y), with thin glazed border lines above/below."""
    bm = bmesh.new()
    n = max(1, int(length / spacing))

    def prism(poly, y0, y1, mi):
        fv = [bm.verts.new((p[0], y1, p[1])) for p in poly]
        bv = [bm.verts.new((p[0], y0, p[1])) for p in poly]
        f = bm.faces.new(fv[::-1]); f.material_index = mi
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            ff = bm.faces.new((fv[i], fv[j], bv[j], bv[i])); ff.material_index = mi
    for i in range(n):
        cx = -length / 2 + (i + 0.5) * (length / n)
        star = []
        for k in range(16):
            a = 2 * math.pi * k / 16
            rr = r if k % 2 == 0 else r * 0.62
            star.append((cx + rr * math.cos(a), rr * math.sin(a)))
        prism(star, -0.02, depth, 0)
        circ = [(cx + 0.38 * r * math.cos(2 * math.pi * k / 10), 0.38 * r * math.sin(2 * math.pi * k / 10)) for k in range(10)]
        prism(circ, -0.02, depth + 0.025, 1)
    if border:
        for zz in (-(r + 0.1), r + 0.1):
            prism([(-length / 2, zz - 0.04), (length / 2, zz - 0.04), (length / 2, zz + 0.04), (-length / 2, zz + 0.04)][::-1],
                  -0.02, 0.025, 0)
    return W.bm_to_obj(name, bm, [mats['petal'], mats['centre']])


# ----------------------------------------------------------------------------
# architecture helpers
# ----------------------------------------------------------------------------

def bbox(name, x0, x1, y0, y1, z0, z1, mat, coll=None):
    return W.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat, coll)


def arched_block(name, x0, x1, y0, y1, h, arch_w, crown, mat, coll=None):
    """Solid block with an arched passage cut along Y (centred at x=0)."""
    ob = bbox(name, x0, x1, y0, y1, 0, h, mat, coll)
    spring = crown - arch_w / 2
    c1 = bbox(name + '_cut1', -arch_w / 2, arch_w / 2, y0 - 2, y1 + 2, -1, spring, mat)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=32, radius1=arch_w / 2, radius2=arch_w / 2, depth=(y1 - y0) + 4, cap_ends=True,
                          matrix=Matrix.Translation((0, (y0 + y1) / 2, spring)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    c2 = W.bm_to_obj(name + '_cut2', bm, mat)
    for c in (c1, c2):
        md = ob.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'EXACT'
    W.apply_modifiers(ob)
    for c in (c1, c2):
        bpy.data.objects.remove(c, do_unlink=True)
    return ob


def make_bay(name, thick, h, tower_h, tower_w, proj, mat, length=20.0, merlon_h=1.2, inner_merlons=False,
             plinth=None, reed=None):
    """One 20 m wall bay along X with a central tower projecting toward +Y (outside). Origin at wall centre, z=0.
    plinth: baked brick laid in bitumen for the lowest ~1.8 m; reed: reed-mat layers every few courses."""
    parts = []
    if plinth is not None:
        parts.append(bbox(name + 'pl', -length / 2, length / 2, -thick / 2 - 0.12, thick / 2 + 0.12, 0, 1.8, plinth))
        parts.append(bbox(name + 'plt', -tower_w / 2 - 0.12, tower_w / 2 + 0.12, -thick / 2 - 0.12, thick / 2 + proj + 0.12, 0, 1.8, plinth))
    if reed is not None:
        for zz in np.arange(3.4, h - 1.0, 2.6):
            parts.append(bbox(name + 'rd', -length / 2, length / 2, -thick / 2 - 0.03, thick / 2 + 0.03, zz, zz + 0.07, reed))
        for zz in np.arange(3.4, tower_h - 1.0, 2.6):
            parts.append(bbox(name + 'rdt', -tower_w / 2 - 0.03, tower_w / 2 + 0.03, -thick / 2 - 0.03, thick / 2 + proj + 0.03, zz, zz + 0.07, reed))
    parts.append(bbox(name + 'c', -length / 2, length / 2, -thick / 2, thick / 2, 0, h, mat))
    parts.append(bbox(name + 't', -tower_w / 2, tower_w / 2, -thick / 2, thick / 2 + proj, 0, tower_h, mat))
    seg = (length - tower_w) / 2
    for s in (-1, 1):
        cx = s * (tower_w / 2 + seg / 2)
        parts.append(W.merlons(name + 'm', seg, 'X', h, (cx, thick / 2 - 0.3, 0), mat, h=merlon_h, w=0.6, gap=0.32, depth=0.6))
        if inner_merlons:
            parts.append(W.merlons(name + 'mi', seg, 'X', h, (cx, -thick / 2 + 0.3, 0), mat, h=merlon_h * 0.8, w=0.6, gap=0.32, depth=0.5))
    parts.append(W.merlons(name + 'mt', tower_w, 'X', tower_h, (0, thick / 2 + proj - 0.3, 0), mat, h=merlon_h, w=0.6, gap=0.32, depth=0.6))
    for s in (-1, 1):
        parts.append(W.merlons(name + 'ms', thick + proj, 'Y', tower_h, (s * (tower_w / 2 - 0.3), proj / 2, 0), mat,
                               h=merlon_h, w=0.6, gap=0.32, depth=0.6))
    ob = W.join(parts, name)
    W.hide_template(ob)
    return ob


def wall_run(template, p0, p1, rot, coll, spacing=20.0, skip=None):
    """Place bays centred along segment p0->p1 (2D)."""
    p0 = Vector((p0[0], p0[1], 0)); p1 = Vector((p1[0], p1[1], 0))
    L = (p1 - p0).length
    n = max(1, int(round(L / spacing)))
    out = []
    for i in range(n):
        c = p0 + (p1 - p0) * ((i + 0.5) / n)
        if skip and skip(c.x, c.y):
            continue
        out.append(W.instance(template, (c.x, c.y, 0), (0, 0, rot), (L / n / spacing, 1, 1), coll))
    return out


# ----------------------------------------------------------------------------
# figures
# ----------------------------------------------------------------------------

SKINS = ['#9A6A48', '#86593B', '#A87A55', '#7E5438']
DYES = ['#E8DCC0', '#9A3B2E', '#3A4E7A', '#B98A3E', '#E8DCC0']


def cyl(name, r, h, loc, mat, segs=10, rot=(0, 0, 0), r2=None, coll=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h, cap_ends=True,
                          matrix=Matrix.Translation((0, 0, h / 2)))
    ob = W.bm_to_obj(name, bm, mat, coll, smooth=True)
    ob.location = loc; ob.rotation_euler = rot
    return ob


def figure(name, role, mats, mc, coll, seed=0, height=None):
    rnd = random.Random(seed)
    h = height or rnd.uniform(1.63, 1.76)
    s = h / 1.7
    skin = rnd.choice(SKINS)
    props = []
    if role == 'soldier':
        p = W.make_person(name, h, skin=skin, garment='tunic', cloth=rnd.choice(['#9A3B2E', '#B98A3E', '#E8DCC0']),
                          headgear='helmet', headgear_color='#8C6A3A', beard=True, belt_color='#3A2A1A',
                          mats_cache=mc, collection=coll, seed=seed)
        props.append(cyl(name + '_hp', 0.07 * s, 0.16 * s, (0, 0.01 * s, 1.72 * s), mats['bronze'], 10, r2=0.005))
        props.append(cyl(name + '_sp', 0.017, 2.5, (0.3 * s, -0.04, 0.05), mats['wood'], 6))
        props.append(cyl(name + '_spt', 0.03, 0.22, (0.3 * s, -0.04, 2.55), mats['bronze'], 6, r2=0.002))
        props.append(cyl(name + '_sh', 0.36, 0.05, (-0.3 * s, -0.1, 1.05 * s), mats['wicker'] if seed % 2 else mats['bronze'],
                         16, rot=(0, math.radians(90), 0)))
        props.append(cyl(name + '_qv', 0.06, 0.65, (0.08, 0.16, 0.95 * s), mats['wood'], 8, rot=(math.radians(-15), 0, 0)))
    elif role == 'priest':
        p = W.make_person(name, h, skin=skin, hair=skin, garment='robe', cloth='#F2EDE0', mats_cache=mc,
                          collection=coll, seed=seed)
    elif role in ('drummer', 'lyre', 'piper', 'bearer'):
        p = W.make_person(name, h, skin=skin, garment='robe', cloth=rnd.choice(['#E8DCC0', '#9A3B2E', '#3A4E7A']),
                          cloth2=rnd.choice(['#B98A3E', '#E8DCC0', '#9A3B2E']), beard=True, headgear='fillet',
                          headgear_color='#9A3B2E', belt_color='#3A2A1A', mats_cache=mc, collection=coll, seed=seed)
        if role == 'drummer':
            props.append(cyl(name + '_dr', 0.24, 0.07, (0, -0.32 * s, 1.18 * s), mats['wood'], 16, rot=(math.radians(80), 0, 0)))
        elif role == 'lyre':
            for xx in (-0.12, 0.12):
                props.append(cyl(name + '_ly', 0.018, 0.55, (xx, -0.3 * s, 0.95 * s), mats['wood'], 6, rot=(math.radians(15), math.radians(-xx * 80), 0)))
            props.append(cyl(name + '_lyb', 0.12, 0.1, (0, -0.28 * s, 0.98 * s), mats['wood'], 10, rot=(math.radians(90), 0, 0)))
        elif role == 'piper':
            for xx in (-0.04, 0.04):
                props.append(cyl(name + '_pp', 0.012, 0.42, (xx, -0.1 * s, 1.52 * s), mats['wood'], 6,
                                 rot=(math.radians(-140), math.radians(xx * 300), 0)))
        elif role == 'bearer':
            props.append(cyl(name + '_st', 0.025, 3.2, (0.28 * s, -0.08, 0.05), mats['wood'], 6))
            props.append(cyl(name + '_sd', 0.2, 0.04, (0.28 * s, -0.08, 3.25), mats['gold'], 16, rot=(math.radians(90), 0, 0)))
    elif role == 'elite':
        p = W.make_person(name, h, skin=skin, garment='robe', cloth=rnd.choice(['#9A3B2E', '#3A4E7A', '#E8DCC0']),
                          cloth2=rnd.choice(['#B98A3E', '#9A3B2E', '#E8DCC0']), beard=True, headgear='polos',
                          headgear_color='#E8DCC0', belt_color='#B98A3E', mats_cache=mc, collection=coll, seed=seed)
    elif role == 'king':
        p = W.make_person(name, 1.78, skin='#9A6A48', garment='robe', cloth='#EDE4CC', cloth2='#9A3B2E', beard=True,
                          belt_color='#D9AE52', mats_cache=mc, collection=coll, seed=seed)
        props.append(cyl(name + '_tiara', 0.1, 0.34, (0, 0.01, 1.64 * 1.78 / 1.7), mats['petal'], 16, r2=0.095))
        props.append(cyl(name + '_tb', 0.103, 0.05, (0, 0.01, 1.72 * 1.78 / 1.7), mats['gold'], 16))
    elif role == 'woman':
        p = W.make_person(name, h * 0.96, skin=skin, garment='robe', cloth=rnd.choice(DYES), cloth2=rnd.choice(DYES),
                          female=True, headgear='fillet', headgear_color=rnd.choice(['#9A3B2E', '#3A4E7A']),
                          mats_cache=mc, collection=coll, seed=seed)
    else:   # citizen
        p = W.make_person(name, h, skin=skin, garment='robe', cloth=rnd.choice(DYES), cloth2=rnd.choice(DYES),
                          beard=True, belt_color='#3A2A1A', mats_cache=mc, collection=coll, seed=seed)
    for pr in props:
        pr.parent = p
    return p


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------

def build(quality):
    W.reset(seed=8)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.12, sun_strength=4.6, aerosol=2.2, air=1.1,
          ground_color='#B8A07A', sun_kelvin=4700)
    W.set_fog(dist=2600, color='#D9CDB4', strength=1.0, maxf=0.82, start=150)
    M = build_mats()
    arch = W.coll('Architecture'); rel = W.coll('Reliefs'); veg = W.coll('Vegetation'); ppl = W.coll('People')
    rnd = random.Random(8)

    # ---------------- terrain & water ----------------
    W.terrain('Terrain', height_fn, half_extent=14000, n=620, center=(400, -600), mat=M['ground'], core=0.11, power=2.6)
    W.water_plane('Water', 30000, WATER_Z, M['water'], loc=(400, -600))

    # ---------------- relief templates ----------------
    lionA = W.hide_template(animal_body('lion', 'LionA', (M['lionwhite'], M['mane_y']), outline=M['outline']))
    lionB = W.hide_template(animal_body('lion', 'LionB', (M['lionyellow'], M['mane_r']), outline=M['outline']))
    bull = W.hide_template(animal_body('bull', 'Aurochs', (M['bullglaze'], M['bluegreen']), outline=M['outline']))
    dragon = W.hide_template(animal_body('dragon', 'Mushhushshu', (M['dragon'],), outline=M['outline'], flatten=0.36))
    ros10 = W.hide_template(rosette_strip('Rosettes10', 10.0, M))
    ros4 = W.hide_template(rosette_strip('Rosettes4', 4.5, M))

    def relief(tpl, x, y, z, face, facing, sc=1.0):
        """face: outward normal ('+Y','+X','-X'); facing: +1/-1 along the wall's tangent."""
        a = {'+Y': 0.0, '+X': -math.pi / 2, '-X': math.pi / 2, '-Y': math.pi}[face]
        z = round(z / 0.088) * 0.088     # sit on a brick course
        return W.instance(tpl, (x, y, z), (0, 0, a), (sc * facing, sc, sc), rel)

    # ---------------- forward Ishtar Gate (on the Nemetti-Enlil line) ----------------
    FG_H, FG_TH = 12.8, 14.6
    fg = arched_block('ForwardGate', -7.2, 7.2, -3.0, 4.0, FG_H, 4.5, 10.0, M['glaze'], arch)
    for s in (-1, 1):
        bbox('FG_Tower', min(s * 7.0, s * 15.0), max(s * 7.0, s * 15.0), -3.0, 6.5, 0, FG_TH, M['glaze'], arch)
        W.merlons('FG_TM', 8.0, 'X', FG_TH, (s * 11.0, 6.2, 0), M['glaze'], h=1.3, w=0.62, gap=0.32, depth=0.6, collection=arch)
        W.merlons('FG_TMs', 9.5, 'Y', FG_TH, (s * 14.7, 1.75, 0), M['glaze'], h=1.3, w=0.62, gap=0.32, depth=0.6, collection=arch)
    W.merlons('FG_M', 14.0, 'X', FG_H, (0, 3.7, 0), M['glaze'], h=1.2, w=0.62, gap=0.32, depth=0.6, collection=arch)
    # registers of aurochs and dragons walking toward the passage
    gate_dragons = []
    regs = [1.25 + 1.85 * k for k in range(7)]
    for k, zb in enumerate(regs):
        tpl, sc = (bull, 0.95) if k % 2 == 0 else (dragon, 0.85)
        for s in (-1, 1):
            facing = -s       # west side faces east (+X), east side faces west
            # central block between tower and arch
            if zb + 1.2 < 7.3:
                relief(tpl, s * 4.7, 4.02, zb, '+Y', facing, sc)
            for xc in (9.0, 12.9):
                o = relief(tpl, s * xc, 6.52, zb, '+Y', facing, sc)
                if tpl is dragon:
                    gate_dragons.append((s * xc, 6.52, zb, facing, sc))
        # rosette bands
    for s in (-1, 1):
        for zz in (0.55, 13.9 - 0.0):
            W.instance(ros4, (s * 11.0 - 2.25 + 2.25, 6.52, zz if zz < 1 else FG_TH - 0.55), (0, 0, 0), (1.75, 1, 1), rel)
        W.instance(ros4, (s * 4.7, 4.02, 0.55), (0, 0, 0), (1.0, 1, 1), rel)
    W.instance(ros10, (0, 4.02, FG_H - 0.55), (0, 0, 0), (1.4, 1, 1), rel)
    # archivolt: white band around the arch
    bm = bmesh.new()
    for k in range(24):
        a0 = math.pi * k / 24; a1 = math.pi * (k + 1) / 24
        pts = []
        for (a, r) in ((a0, 2.25), (a1, 2.25), (a1, 2.65), (a0, 2.65)):
            pts.append(bm.verts.new((r * math.cos(a), 4.02 + 0.06, 7.75 + r * math.sin(a))))
        bm.faces.new(pts[::-1])
    arc = W.bm_to_obj('Archivolt', bm, M['petal'], arch)
    arc.modifiers.new('s', 'SOLIDIFY').thickness = 0.1

    # court between the gates and side walls
    for s in (-1, 1):
        bbox('GateCourtWall', min(s * 12.0, s * 15.0), max(s * 12.0, s * 15.0), -9.0, -3.0, 0, 11.5, M['glaze'], arch)

    # ---------------- main (rear) Ishtar Gate on the Imgur-Enlil line ----------------
    MG_H, MG_TH = 22.8, 24.0
    arched_block('MainGate', -12.0, 12.0, -32.0, -9.0, MG_H, 5.0, 12.5, M['glaze'], arch)
    for s in (-1, 1):
        bbox('MG_Tower', min(s * 12.0, s * 22.0), max(s * 12.0, s * 22.0), -32.0, -7.5, 0, MG_TH, M['glaze'], arch)
        W.merlons('MG_TM', 10.0, 'X', MG_TH, (s * 17.0, -7.8, 0), M['glaze'], h=1.6, w=0.8, gap=0.4, depth=0.7, collection=arch)
        W.merlons('MG_TMs', 24.5, 'Y', MG_TH, (s * 21.65, -19.75, 0), M['glaze'], h=1.6, w=0.8, gap=0.4, depth=0.7, collection=arch)
    W.merlons('MG_M', 24.0, 'X', MG_H, (0, -9.3, 0), M['glaze'], h=1.5, w=0.8, gap=0.4, depth=0.7, collection=arch)
    W.merlons('MG_Ms', 24.0, 'X', MG_H, (0, -31.7, 0), M['glaze'], h=1.5, w=0.8, gap=0.4, depth=0.7, collection=arch)
    for k in range(11):
        zb = 1.25 + 1.95 * k
        tpl, sc = (bull, 1.0) if k % 2 == 0 else (dragon, 0.9)
        for s in (-1, 1):
            xs = [14.0, 17.0, 20.0] + ([4.5, 7.5, 10.5] if zb + 1.3 < 9.5 or zb > 13.5 else [6.5, 10.0])
            if zb > 13.5:
                xs = [14.0, 17.0, 20.0, 1.5, 4.5, 7.5, 10.5]
            for xc in xs:
                yf = -7.48 if xc > 12 else -8.98
                relief(tpl, s * xc, yf, zb, '+Y', -s, sc)
    for s in (-1, 1):
        W.instance(ros10, (s * 17.0, -7.48, 0.55), (0, 0, 0), (1, 1, 1), rel)
        W.instance(ros10, (s * 7.5, -8.98, 0.55), (0, 0, 0), (0.9, 1, 1), rel)
    # inner (south) face of main gate: plain glaze with rosette band
    for s in (-1, 1):
        W.instance(ros10, (s * 8.5, -32.02, 0.55), (0, 0, math.pi), (0.75, 1, 1), rel)

    # cedar doors with bronze bands, standing open against the passage walls
    for (yc, w, hgt, depth) in ((0.6, 2.2, 7.6, 2.2), (-20.0, 2.45, 9.8, 2.45)):
        for s in (-1, 1):
            dx = s * (w + 0.05 - 0.15)
            bbox('Door', dx - 0.12, dx + 0.12, yc - depth / 2, yc + depth / 2, 0.12, hgt, M['cedar'], arch)
            fx = dx - 0.12 * s          # face of the leaf toward the passage
            for zz in np.linspace(0.7, hgt - 0.5, 7):
                bbox('DoorBand', fx - 0.035, fx + 0.035, yc - depth / 2, yc + depth / 2, zz - 0.14, zz + 0.14, M['bronze'], arch)
                for yy in np.linspace(yc - depth / 2 + 0.15, yc + depth / 2 - 0.15, 6):
                    W.box('DoorStud', (0.1, 0.07, 0.07), (fx - 0.06 * s, yy, zz), M['bronze'], arch, bevel=0.02)
            cyl('Pivot', 0.15, hgt + 0.2, (dx, yc + depth / 2 + 0.05 if s else 0, 0.0), M['bronze'], 10, coll=arch)

    # ---------------- double wall circuit ----------------
    nem = make_bay('NemettiBay', 3.7, 11.0, 15.0, 8.0, 1.5, M['mud'], plinth=M['bitbrick'], reed=M['reedmat'])
    img = make_bay('ImgurBay', 6.5, 14.0, 18.0, 9.0, 1.2, M['mud'], plinth=M['bitbrick'], reed=M['reedmat'])
    quay = make_bay('RiverBay', 6.5, 12.0, 15.0, 8.0, 1.2, M['baked'], length=25.0)
    IMG_Y = -12.3
    # north side (skip the gate)
    for s in (-1, 1):
        x_end = CITY_E if s > 0 else CITY_W
        wall_run(nem, (s * 15.0, 0), (x_end, 0), 0.0, arch)
        wall_run(img, (s * 22.0, IMG_Y), (x_end - s * 12.3 if s > 0 else x_end, IMG_Y), 0.0, arch)
    # east side
    wall_run(nem, (CITY_E, 0), (CITY_E, CITY_S), -math.pi / 2, arch)
    wall_run(img, (CITY_E - 12.3, IMG_Y), (CITY_E - 12.3, CITY_S + 12.3), -math.pi / 2, arch)
    # south side
    wall_run(nem, (CITY_E, CITY_S), (CITY_W, CITY_S), math.pi, arch)
    wall_run(img, (CITY_E - 12.3, CITY_S + 12.3), (CITY_W, CITY_S + 12.3), math.pi, arch)
    # river front (baked brick in bitumen)
    wall_run(quay, (CITY_W, IMG_Y), (CITY_W, CITY_S), math.pi / 2, arch, spacing=25.0)
    # moat quay walls (baked brick in bitumen, 3.3 m)
    for s in (-1, 1):
        x0, x1 = (21.0, CITY_E + 20) if s > 0 else (CITY_W - 25, -21.0)
        bbox('MoatQuay', x0, x1, MOAT_Y0 - 1.6, MOAT_Y0 + 1.7, -3.5, 0.4, M['baked'], arch)
    bbox('MoatQuayE', CITY_E + 18.4, CITY_E + 21.7, CITY_S - 20, MOAT_Y0, -3.5, 0.4, M['baked'], arch)

    # ---------------- walled Processional Way north of the gate (lions) ----------------
    PW_Y0, PW_Y1 = 24.0, 210.0
    for s in (-1, 1):
        # forecourt in front of the forward gate, so its full 30 m facade stands free
        bbox('FC_Wall', min(s * 15.3, s * 21.0), max(s * 15.3, s * 21.0), 1.85, PW_Y0 + 2.0, 0, 13.0, M['baked'], arch)
        bbox('FC_Glaze', min(s * 15.0, s * 15.3), max(s * 15.0, s * 15.3), 1.85, PW_Y0, 0, 13.0, M['glaze_wall'], arch)
        bbox('FC_End', min(s * 10.0, s * 15.3), max(s * 10.0, s * 15.3), PW_Y0, PW_Y0 + 0.3, 0, 13.0, M['glaze'], arch)
        W.merlons('FC_M', PW_Y0 - 1.85, 'Y', 13.0, (s * 15.6, (PW_Y0 + 1.85) / 2, 0), M['baked'], h=1.2, w=0.6, gap=0.32, depth=0.6, collection=arch)
        W.merlons('FC_Me', 5.0, 'X', 13.0, (s * 12.5, PW_Y0 + 0.3, 0), M['baked'], h=1.2, w=0.6, gap=0.32, depth=0.6, collection=arch)
        fa = -math.pi / 2 if s < 0 else math.pi / 2
        for zz in (0.6, 3.0):
            W.instance(ros10, (s * 14.98, 7.0 + 5.0, zz), (0, 0, fa), (1.0, 1, 1), rel)
            W.instance(ros10, (s * 14.98, 7.0 + 12.0, zz), (0, 0, fa), (0.8, 1, 1), rel)
            W.instance(ros4, (s * 12.65, PW_Y0 - 0.02, zz), (0, 0, math.pi), (1.0, 1, 1), rel)

        bbox('PW_Wall', min(s * 10.3, s * 17.0), max(s * 10.3, s * 17.0), PW_Y0, PW_Y1, 0, 13.0, M['baked'], arch)
        bbox('PW_Glaze', min(s * 10.0, s * 10.3), max(s * 10.0, s * 10.3), PW_Y0, PW_Y1, 0, 13.0, M['glaze_wall'], arch)
        W.merlons('PW_M', PW_Y1 - PW_Y0, 'Y', 13.0, (s * 10.6, (PW_Y0 + PW_Y1) / 2, 0), M['baked'], h=1.2, w=0.6, gap=0.32, depth=0.6, collection=arch)
        for k in range(9):   # outer towers
            yc = PW_Y0 + 15 + k * 20
            bbox('PW_Tower', min(s * 16.0, s * 19.0), max(s * 16.0, s * 19.0), yc - 4, yc + 4, 0, 15.0, M['baked'], arch)
        # lions: 60 per side, alternating colourways, striding toward the gate (south)
        face = '+X' if s < 0 else '-X'
        xw = s * 10.02 * -1 * -1
        for i in range(60):
            yc = PW_Y0 + 4.0 + i * (PW_Y1 - PW_Y0 - 6.0) / 60.0
            tpl = lionA if i % 2 == 0 else lionB
            # local +X of the template must point to -Y (south)
            facing = 1 if s < 0 else -1
            relief(tpl, s * 10.0 - s * 0.02, yc, 1.25, face, facing, 1.0)
        for k in range(19):
            yc = PW_Y0 + 5 + k * 10.0
            W.instance(ros10, (s * 10.0 - s * 0.02, yc, 0.6), (0, 0, {'+X': -math.pi / 2, '-X': math.pi / 2}[face]), (1, 1, 1), rel)
            W.instance(ros10, (s * 10.0 - s * 0.02, yc, 3.0), (0, 0, {'+X': -math.pi / 2, '-X': math.pi / 2}[face]), (1, 1, 1), rel)

    # paving: limestone slabs with breccia kerbs; through the gate and on into the city
    bbox('Pave_N', -10.0, 10.0, -32.0, 420.0, -0.3, 0.12, M['paving'], arch)
    bbox('Pave_S', -10.0, 10.0, -770.0, -32.0, -0.3, 0.12, M['paving'], arch)
    for s in (-1, 1):
        bbox('Kerb', min(s * 9.4, s * 10.0), max(s * 9.4, s * 10.0), -770.0, 420.0, -0.3, 0.16, M['breccia'], arch)

    # ---------------- inside the city ----------------
    # Southern Palace (SW of the gate), plain brick
    for (x0, x1, y0, y1, h) in ((-290, -14, -320, -24, 13.0),):
        for (a0, a1, b0, b1) in ((x0, x1, y1 - 6, y1), (x0, x1, y0, y0 + 6), (x0, x0 + 6, y0, y1), (x1 - 6, x1, y0, y1),
                                 (x0, x1, -130, -124), (-150, -144, y0, y1), (-80, -74, y0, y1)):
            bbox('Palace', a0, a1, b0, b1, 0, h, M['baked'], arch)
        for k in range(14):
            yc = y1 - 10 - k * 21
            bbox('PalaceTower', x1, x1 + 1.6, yc - 3, yc + 3, 0, h + 2.5, M['baked'], arch)
        W.merlons('PalaceM', y1 - y0, 'Y', h, (x1 - 0.3, (y0 + y1) / 2, 0), M['baked'], h=1.1, w=0.6, gap=0.32, depth=0.6, collection=arch)
    # palace rooms (filler blocks)
    PAL_ROOMS = True
    # temple of Ninmah east of the street, near the gate
    bbox('Ninmah', 30, 82, -95, -40, 0, 9.0, M['house'], arch)
    W.merlons('NinmahM', 52, 'X', 9.0, (56, -40.3, 0), M['house'], h=0.9, w=0.5, gap=0.3, depth=0.5, collection=arch)
    # street walls inside the city
    for s in (-1, 1):
        bbox('StreetWallIn', min(s * 12.0, s * 13.5), max(s * 12.0, s * 13.5), -760, -330 if s < 0 else -100, 0, 7.0, M['house'], arch)

    # houses: courtyard house templates
    house_t = []
    hm = [M['house'], M['house2'], M['house3']]
    for k, (lx, ly, hh, kind) in enumerate([(16, 14, 6.5, 'court'), (20, 12, 5.5, 'L'), (12, 12, 7.0, 'block'),
                                            (22, 18, 6.0, 'court'), (14, 9, 4.5, 'block'), (18, 16, 5.0, 'court2'),
                                            (10, 16, 6.0, 'L'), (24, 14, 7.5, 'court')]):
        parts = []
        mt = hm[k % 3]
        t = rnd.uniform(3.0, 4.5)
        if kind == 'block':
            parts.append(bbox('h', -lx / 2, lx / 2, -ly / 2, ly / 2, 0, hh, mt))
        else:
            parts.append(bbox('h', -lx / 2, lx / 2, ly / 2 - t, ly / 2, 0, hh, mt))
            parts.append(bbox('h', -lx / 2, -lx / 2 + t, -ly / 2, ly / 2, 0, hh * 0.85, mt))
            if kind != 'L':
                parts.append(bbox('h', -lx / 2, lx / 2, -ly / 2, -ly / 2 + t * 0.8, 0, hh * 0.7, mt))
                parts.append(bbox('h', lx / 2 - t * 0.8, lx / 2, -ly / 2, ly / 2, 0, hh * (0.95 if kind == 'court' else 0.6), mt))
            parts.append(bbox('h', -lx / 2, lx / 2, -ly / 2, ly / 2, 0, 0.2, M['earth']))
        # roof parapet and a small roof room on some houses
        parts.append(bbox('p', -lx / 2, lx / 2, ly / 2 - 0.4, ly / 2, hh, hh + 0.8, mt))
        if k % 2 == 0:
            parts.append(bbox('r', -lx / 2, -lx / 2 + 4, ly / 2 - 4, ly / 2, hh, hh + 2.6, mt))
        house_t.append(W.hide_template(W.join(parts, 'House%d' % k)))

    def in_city_free(x, y):
        if not (CITY_W + 25 < x < CITY_E - 30 and CITY_S + 30 < y < -35):
            return False
        if abs(x) < 26 and y > -800:
            return False
        if -300 < x < 0 and y > -330:
            return False
        if 20 < x < 90 and y > -105:
            return False
        if -230 < x < 230 and -1200 < y < -730:
            return False
        if -270 < x < -20 and -1300 < y < -1060:
            return False
        return True
    hc = W.coll('Houses')
    # palace room suites around five open courts
    courts = [(-112, -77), (-47, -77), (-215, -77), (-112, -225), (-47, -225), (-215, -225)]
    for gx in np.arange(-280, -24, 15.0):
        for gy in np.arange(-36, -314, -14.0):
            if any(abs(gx - cx_) < 20 and abs(gy - cy_) < 22 for cx_, cy_ in courts):
                continue
            if abs(gy + 127) < 8 or abs(gx + 147) < 8 or abs(gx + 77) < 8:
                continue
            W.instance(rnd.choice(house_t), (gx, gy, 0), (0, 0, rnd.choice([0, math.pi / 2])),
                       (0.85, 0.85, rnd.uniform(1.2, 1.5)), hc)
    for gx in np.arange(CITY_W + 30, CITY_E - 30, 24.0):
        for gy in np.arange(-45, CITY_S + 30, -22.0):
            x = gx + rnd.uniform(-3, 3); y = gy + rnd.uniform(-2, 2)
            if not in_city_free(x, y) or rnd.random() < 0.12:
                continue
            W.instance(rnd.choice(house_t), (x, y, 0), (0, 0, rnd.choice([0, math.pi / 2, math.pi])),
                       (rnd.uniform(0.85, 1.1), rnd.uniform(0.85, 1.1), rnd.uniform(0.85, 1.25)), hc)

    # ---------------- Etemenanki & Esagila ----------------
    zx, zy = ZIG
    stages = [(91.5, 33.0), (78.0, 18.0), (60.0, 6.0), (51.0, 6.0), (42.0, 6.0), (33.0, 6.0)]
    z = 0.0
    for i, (b, hh) in enumerate(stages):
        bbox('Etemenanki%d' % i, zx - b / 2, zx + b / 2, zy - b / 2, zy + b / 2, z, z + hh, M['baked'] if i < 2 else M['mud'], arch)
        if i == 0:   # buttresses
            for k in range(15):
                c = -b / 2 + 3 + k * (b - 6) / 14
                for (sx, sy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if sx:
                        bbox('Buttress', zx + sx * b / 2 - 0.6, zx + sx * b / 2 + 0.6, zy + c - 1.4, zy + c + 1.4, 0, hh, M['baked'], arch)
                    else:
                        bbox('Buttress', zx + c - 1.4, zx + c + 1.4, zy + sy * b / 2 - 0.6, zy + sy * b / 2 + 0.6, 0, hh, M['baked'], arch)
        z += hh
    bbox('Shrine', zx - 12, zx + 12, zy - 10.5, zy + 10.5, z, z + 15.0, M['glaze'], arch)
    W.merlons('ShrineM', 24, 'X', z + 15, (zx, zy + 10.2, 0), M['glaze'], h=1.4, w=0.8, gap=0.4, depth=0.6, collection=arch)
    # southern triple stair
    for k in range(3):
        xo = [-0.0, -30, 30][k]
        w_ = 9.0
        L = 60 if k == 0 else 40
        top = 33.0 if k else 51.0
        v = [(zx + xo - w_ / 2, zy - 45.75 - L, 0), (zx + xo + w_ / 2, zy - 45.75 - L, 0),
             (zx + xo + w_ / 2, zy - 45.75, 0), (zx + xo - w_ / 2, zy - 45.75, 0),
             (zx + xo + w_ / 2, zy - 45.75, top), (zx + xo - w_ / 2, zy - 45.75, top)]
        if k == 0:
            v = [(zx - w_ / 2, zy - 45.75 - L, 0), (zx + w_ / 2, zy - 45.75 - L, 0), (zx + w_ / 2, zy - 39, 0),
                 (zx - w_ / 2, zy - 39, 0), (zx + w_ / 2, zy - 39, top), (zx - w_ / 2, zy - 39, top)]
        W.obj_from_mesh('Stair', v, [(0, 1, 2, 3)[::-1], (0, 5, 4, 1), (1, 4, 2), (0, 3, 5), (3, 2, 4, 5)], M['baked'], arch)
    # temenos wall
    for (a0, a1, b0, b1) in ((-205, 205, -755, -749), (-205, 205, -1171, -1165), (-205, -199, -1171, -749), (199, 205, -1171, -749)):
        if b0 == -755:
            for (c0, c1) in ((a0, -12), (12, a1)):
                bbox('Temenos', c0, c1, b0, b1, 0, 8.0, M['mud'], arch)
        else:
            bbox('Temenos', a0, a1, b0, b1, 0, 8.0, M['mud'], arch)
    for k in range(-9, 10):
        bbox('TemenosTower', k * 21.5 - 3, k * 21.5 + 3, -749, -747.5, 0, 9.5, M['mud'], arch)
    ex, ey = ESAG
    for (a0, a1, b0, b1) in ((-43, 43, 34, 39.5), (-43, 43, -39.5, -34), (-43, -37, -39.5, 39.5), (37, 43, -39.5, 39.5)):
        bbox('Esagila', ex + a0, ex + a1, ey + b0, ey + b1, 0, 14.0, M['baked'], arch)
    bbox('EsagilaCella', ex - 20, ex + 20, ey - 15, ey + 15, 0, 16.0, M['baked'], arch)
    # bridge over the Euphrates on stone piers
    for k in range(9):
        xc = RIVER_X - 60 + k * 15
        bbox('BridgePier', xc - 2.5, xc + 2.5, -1012, -1000, -5.0, 1.3, M['baked'], arch)
    bbox('BridgeDeck', RIVER_X - 64, RIVER_X + 64, -1009, -1003, 1.3, 1.9, M['wood'], arch)

    # outer wall (east-bank triangle), distant silhouette
    outer = make_bay('OuterBay', 27.0, 13.0, 17.0, 10.0, 2.0, M['mud_far'], length=50.0)
    pts = [(RIVER_X + 60, 1650), (2700, 1100), (3300, -2600), (RIVER_X + 60, -3600)]
    for a, b in zip(pts[:-1], pts[1:]):
        d = Vector((b[0] - a[0], b[1] - a[1], 0))
        rot = math.atan2(d.y, d.x)
        wall_run(outer, a, b, rot, arch, spacing=50.0)

    # ---------------- vegetation ----------------
    palms = [W.hide_template(W.make_palm('DatePalm%d' % i, height=rnd.uniform(12, 17), kind='date', seed=i, fronds=26,
                                         mats=(M['palm_trunk'], M['palm_leaf']))) for i in range(4)]
    reeds = [W.hide_template(W.make_reeds('Reeds%d' % i, n=110, radius=2.6, height=3.2, mat=M['reed'], seed=20 + i)) for i in range(3)]
    tam = [W.hide_template(W.make_tree('Tamarisk%d' % i, height=5.5, crown_r=3.0, kind='olive', seed=30 + i,
                                       mats=(M['bark'], M['tamarisk']))) for i in range(2)]

    def outside(x, y):
        inside = (CITY_W - 15 < x < CITY_E + 80 and CITY_S - 80 < y < MOAT_Y1 + 12)
        river = abs(x - RIVER_X - 25 * math.sin(y / 700.0)) < 72
        street = abs(x) < 30 and y < 440
        return (not inside) and (not river) and (not street)

    def grove(r_):
        for _ in range(40):
            if r_.random() < 0.55:
                x = r_.uniform(-1800, 2600); y = r_.uniform(90, 2400)
            else:
                x = RIVER_X + r_.choice([-1, 1]) * r_.uniform(75, 500); y = r_.uniform(-3500, 2400)
            if outside(x, y) and W.fbm(np.array([x]), np.array([y]), 0.004, 2, seed=9)[0] > -0.15:
                return x, y
        return 50000, 50000
    W.scatter(palms, 2600, grove, height_fn, seed=3, scale=(0.85, 1.15), collection=veg)

    def near_grove(r_):
        for _ in range(40):
            x = r_.uniform(-700, 1500); y = r_.uniform(MOAT_Y1 + 10, 700)
            if outside(x, y) and W.fbm(np.array([x]), np.array([y]), 0.006, 2, seed=11)[0] > -0.25:
                return x, y
        return 50000, 50000
    W.scatter(palms, 3200, near_grove, height_fn, seed=13, scale=(0.85, 1.2), collection=veg)
    # hero palms along the approach outside the street walls
    for i in range(60):
        x = rnd.choice([-1, 1]) * rnd.uniform(24, 70); y = rnd.uniform(MOAT_Y1 + 12, 330)
        W.instance(rnd.choice(palms), (x, y, float(height_fn(x, y)) - 0.1), (0, 0, rnd.uniform(0, 6.3)), rnd.uniform(0.85, 1.15), veg)
    # gardens inside the city
    def garden(r_):
        for _ in range(30):
            x = r_.uniform(CITY_W + 30, CITY_E - 40); y = r_.uniform(CITY_S + 40, -60)
            if in_city_free(x, y) and r_.random() < 0.5:
                return x, y
        return 50000, 50000
    W.scatter(palms, 300, garden, height_fn, seed=5, scale=(0.8, 1.1), collection=veg)

    def bank(r_):
        for _ in range(60):
            y = r_.uniform(-3000, 2200)
            xr = RIVER_X + 25 * math.sin(y / 700.0)
            x = xr + r_.choice([-1, 1]) * r_.uniform(55, 66)
            return x, y
        return 50000, 50000
    W.scatter(reeds, 900, bank, height_fn, seed=6, scale=(0.8, 1.3), collection=veg)
    W.scatter(tam, 200, lambda r_: (RIVER_X + r_.choice([-1, 1]) * r_.uniform(68, 90), r_.uniform(-3000, 2000)), height_fn,
              seed=7, scale=(0.8, 1.2), collection=veg)

    def moat_edge(r_):
        x = r_.choice([r_.uniform(CITY_W - 40, -24), r_.uniform(24, CITY_E + 60)])
        y = r_.choice([MOAT_Y0 + r_.uniform(2.5, 4.5), MOAT_Y1 - r_.uniform(2.5, 4.5)])
        return x, y
    W.scatter(reeds, 500, moat_edge, height_fn, seed=8, scale=(0.7, 1.1), collection=veg)
    # barley plots north of the groves
    for i in range(40):
        x = rnd.uniform(-1500, 2500); y = rnd.uniform(500, 3000)
        if not outside(x, y):
            continue
        lx, ly = rnd.uniform(60, 180), rnd.uniform(40, 120)
        bbox('Field', x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2, -0.1, 0.35, M['field'], veg)

    # ---------------- people ----------------
    mc = {}
    # baked templates for crowds and wall guards
    tpl_people = []
    for i, role in enumerate(['citizen', 'citizen', 'woman', 'woman', 'citizen', 'elite', 'woman', 'citizen']):
        p = figure('Crowd%d' % i, role, M, mc, ppl, seed=500 + i)
        tpl_people.append(W.hide_template(W.bake_person(p, 'CrowdT%d' % i)))
    sold_t = [W.hide_template(W.bake_person(figure('GuardT%d' % i, 'soldier', M, mc, ppl, seed=600 + i), 'GuardB%d' % i)) for i in range(3)]

    # onlookers lining the walled street and the street inside the city
    for s in (-1, 1):
        rz = math.pi / 2 if s < 0 else -math.pi / 2
        for row, xo in enumerate((8.3, 9.2)):
            y = PW_Y0 + 6
            while y < PW_Y1 - 4:
                if rnd.random() < 0.85:
                    W.instance(rnd.choice(tpl_people), (s * (xo + rnd.uniform(-0.2, 0.2)), y, 0.12), (0, 0, rz + rnd.uniform(-0.5, 0.5)), 1.0, ppl)
                y += rnd.uniform(0.7, 1.3)
            y = -36
            while y > -330:
                if rnd.random() < 0.8:
                    W.instance(rnd.choice(tpl_people), (s * (xo + rnd.uniform(-0.2, 0.2)), y, 0.12), (0, 0, rz + rnd.uniform(-0.5, 0.5)), 1.0, ppl)
                y -= rnd.uniform(0.8, 1.6)
    for s in (-1, 1):
        y = 8.0
        while y < PW_Y0 - 1:
            W.instance(rnd.choice(tpl_people), (s * rnd.uniform(13.4, 14.2), y, 0.12), (0, 0, (math.pi / 2 if s < 0 else -math.pi / 2) + rnd.uniform(-0.5, 0.5)), 1.0, ppl)
            y += rnd.uniform(0.7, 1.2)
    # guards on the battlements
    for s in (-1, 1):
        for k in range(4):
            W.instance(rnd.choice(sold_t), (s * (8.5 + k * 1.7), 5.2, FG_TH), (0, 0, math.pi), 1.0, ppl)
        for k in range(11):
            W.instance(rnd.choice(sold_t), (s * 11.6, PW_Y0 + 10 + k * 16, 13.0), (0, 0, math.pi / 2 * -s), 1.0, ppl)
    for k in range(60):
        x = rnd.choice([-1, 1]) * rnd.uniform(30, 1200)
        W.instance(rnd.choice(sold_t), (x, rnd.uniform(-0.8, 0.8), 11.0), (0, 0, math.pi + rnd.uniform(-0.6, 0.6)), 1.0, ppl)

    # the Akitu procession, leaving the city north through the gate (walking +Y)
    SPEED = 0.7
    HEAD_Y = 64.0
    rows = [['soldier'] * 3, ['soldier'] * 3, ['bearer', 'elite', 'bearer'], ['drummer'] * 3, ['lyre', 'lyre', 'drummer'],
            ['piper'] * 3, ['priest'] * 3, ['priest'] * 3, 'PALANQUIN', ['elite', 'king', 'elite'], ['elite'] * 3,
            ['soldier'] * 3, ['soldier'] * 3, ['soldier'] * 3]
    y = HEAD_Y
    k = 0
    path_len = SPEED * 15.0
    for row in rows:
        if row == 'PALANQUIN':
            y -= 1.2
            pal = bpy.data.objects.new('Palanquin', None); W.link(pal, ppl)
            parts = [bbox('PalBase', -0.9, 0.9, -1.4, 1.4, 1.25, 1.55, M['cedar'], ppl)]
            for s in (-1, 1):
                parts.append(bbox('PalPole', s * 0.95 - 0.05, s * 0.95 + 0.05, -3.2, 3.2, 1.40, 1.5, M['wood'], ppl))
                for t in (-1, 1):
                    parts.append(cyl('PalPost', 0.04, 2.3, (s * 0.8, t * 1.25, 1.55), M['gold'], 8, coll=ppl))
            parts.append(bbox('PalCanopy', -1.0, 1.0, -1.45, 1.45, 3.85, 3.97, M['linen_red'], ppl))
            # statue of Marduk: gilded, horned crown (tall cylinder)
            st = W.make_person('Marduk', 1.6, skin='#D9AE52', garment='robe', cloth='#D9AE52', beard=True, hair='#2A2A6A',
                               mats_cache=mc, collection=ppl, seed=77)
            st.location = (0, 0, 1.55)
            for ch in st.children_recursive:
                if ch.type == 'MESH':
                    ch.data.materials.clear(); ch.data.materials.append(M['gold'])
            cr = cyl('MardukCrown', 0.1, 0.32, (0, 0.01, 1.55 + 1.6 * 0.95), M['glaze'], 14, r2=0.11, coll=ppl)
            st_b = W.bake_person(st, 'MardukStatue')
            parts += [st_b, cr]
            for o in parts:
                o.parent = pal
            pal.rotation_euler = (0, 0, 0)
            pal.location = (0, y - 1.6, 0.0); pal.keyframe_insert('location', frame=1)
            pal.location = (0, y - 1.6 + path_len, 0.0); pal.keyframe_insert('location', frame=1 + 15 * 24)
            W._linear_fcurves(pal)
            for s in (-1, 1):
                for t in (-2.6, -0.9, 0.9, 2.6):
                    p = figure('PalBearer%d' % k, 'priest', M, mc, ppl, seed=900 + k, height=1.72)
                    yy = y - 1.6 + t
                    W.walk(p, [(s * 0.95, yy, 0.12), (s * 0.95, yy + path_len, 0.12)], speed=SPEED, stride_deg=18, arm_deg=3)
                    k += 1
            y -= 5.2
            continue
        for j, role in enumerate(row):
            x = (j - 1) * 2.4 + rnd.uniform(-0.15, 0.15)
            yy = y + rnd.uniform(-0.2, 0.2)
            p = figure('Proc%d' % k, role, M, mc, ppl, seed=700 + k)
            W.walk(p, [(x, yy, 0.12), (x, yy + path_len, 0.12)], speed=SPEED, stride_deg=20, arm_deg=10 if role in ('soldier', 'priest', 'elite', 'king') else 2)
            k += 1
        y -= 2.1

    # military road: chariot with two horses, guards
    horse = animal_body('horse', 'HorseT', (M['horse'],), relief=False)
    W.hide_template(horse)
    cx, cy = 70.0, -5.45
    for s in (-1, 1):
        W.instance(horse, (cx - 2.2, cy + s * 0.55, 0.12), (0, 0, math.pi), 1.0, ppl)
    bbox('ChariotBox', cx + 0.2, cx + 1.3, cy - 0.65, cy + 0.65, 0.75, 1.75, M['wicker'], ppl)
    bbox('ChariotPole', cx - 3.6, cx + 0.3, cy - 0.05, cy + 0.05, 1.0, 1.1, M['wood'], ppl)
    bbox('Yoke', cx - 3.2, cx - 3.1, cy - 1.0, cy + 1.0, 1.55, 1.65, M['wood'], ppl)
    for s in (-1, 1):
        wb = bmesh.new()
        bmesh.ops.create_cone(wb, segments=24, radius1=0.5, radius2=0.5, depth=0.08, cap_ends=False,
                              matrix=Matrix.Translation((cx + 0.9, cy + s * 0.78, 0.62)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
        for kk in range(6):
            a = kk * math.pi / 3
            bmesh.ops.create_cube(wb, size=1, matrix=Matrix.Translation((cx + 0.9, cy + s * 0.78, 0.62)) @
                                  Matrix.Rotation(a, 4, 'Y') @ Matrix.Diagonal((1.0, 0.04, 0.04, 1)))
        W.bm_to_obj('Wheel', wb, M['wood'], ppl)
    for i in range(2):
        p = figure('Charioteer%d' % i, 'soldier', M, mc, ppl, seed=880 + i)
        p.location = (cx + 0.75, cy + (i - 0.5) * 0.6, 0.8); p.rotation_euler = (0, 0, -math.pi / 2)
    bbox('MilRoad', 15.0, CITY_E - 12, -9.0, -1.9, -0.2, 0.06, M['earth'], arch)
    bbox('MilRoadW', CITY_W, -15.0, -9.0, -1.9, -0.2, 0.06, M['earth'], arch)
    for i in range(5):   # a patrol marching west, ahead of the dolly
        p = figure('Patrol%d' % i, 'soldier', M, mc, ppl, seed=840 + i)
        x0 = 132 - (i // 2) * 1.6; yy = -5.45 + (0.8 if i % 2 else -0.8)
        W.walk(p, [(x0, yy, 0.06), (x0 - 30, yy, 0.06)], speed=1.25, stride_deg=24, arm_deg=10)
    donkey = W.hide_template(animal_body('horse', 'DonkeyT', (W.mat('Donkey', '#8A8078', 0.8, var=0.15, var_scale=4),), relief=False))
    for i in range(3):   # townsfolk with a pack donkey coming the other way, close to the camera
        p = figure('RoadWalker%d' % i, 'citizen' if i != 1 else 'woman', M, mc, ppl, seed=850 + i)
        x0 = 104 - i * 1.4; yy = -3.4 - (i % 2) * 0.7
        W.walk(p, [(x0, yy, 0.06), (x0 + 30, yy, 0.06)], speed=1.0)
    dk = W.instance(donkey, (101.5, -3.9, 0.06), (0, 0, 0), 0.68, ppl)
    dk.keyframe_insert('location', frame=1); dk.location = (131.5, -3.9, 0.06); dk.keyframe_insert('location', frame=721)
    W._linear_fcurves(dk)
    bbox('DonkeyLoad', -0.45, 0.45, -0.35, 0.35, 0, 0.4, W.mat('Sacks', '#C9B48E', 0.9), ppl).parent = dk
    dk.children[0].location = (0, 0, 1.18 / 0.68 * 0.68)
    for i in range(4):   # resting guards in the tower shade
        st = W.instance(rnd.choice(sold_t), (112 - i * 9.0, -8.2 + (i % 2) * 0.3, 0.06), (0, 0, math.pi + rnd.uniform(-1, 1)), 1.0, ppl)
    for i in range(6):
        p = figure('RoadGuard%d' % i, 'soldier', M, mc, ppl, seed=860 + i)
        x0 = 40 + i * 6.0
        W.walk(p, [(x0, -5.45 + (i % 2 - 0.5) * 2.2, 0.0), (x0 - 12, -5.45 + (i % 2 - 0.5) * 2.2, 0.0)], speed=0.9)

    # birds: pigeons and egrets
    for i in range(10):
        root, wings = W.make_bird('Pigeon%d' % i, span=0.6, color='#6E6A66')
        W.fly_circle(root, wings, (rnd.uniform(-30, 30), rnd.uniform(-10, 60)), rnd.uniform(15, 40), rnd.uniform(22, 40),
                     period_s=rnd.uniform(10, 18), phase=rnd.uniform(0, 6.3), flap_hz=3.5)
    for i in range(8):
        root, wings = W.make_bird('Egret%d' % i, span=1.3, color='#F0EEE8')
        x0 = RIVER_X + 20 + i * 4; y0 = 300 + i * 3
        W.fly_line(root, wings, (x0, y0, 12 + i * 0.4), (x0 + 40, y0 - 300, 18), 360, flap_hz=2.0)

    # bounce fill inside the two gate passages (sunlit paving and court reflect into the vaults)
    for (yc, ln, zz) in ((0.5, 7.5, 7.0), (-6.0, 6.0, 9.0), (-20.5, 23.0, 9.5)):
        ld = bpy.data.lights.new('PassageBounce', 'AREA'); ld.shape = 'RECTANGLE'
        ld.size = 3.6; ld.size_y = ln; ld.energy = 120.0 * ln; ld.color = W.blackbody_rgb(4300)
        lo = bpy.data.objects.new('PassageBounce', ld); W.link(lo, arch)
        lo.location = (0, yc, zz)
        try:
            lo.visible_camera = False; lo.visible_glossy = False
        except Exception:
            pass

    # ---------------- rotate the layout so the gate faces NNE ----------------
    root = bpy.data.objects.new('SiteRoot', None); W.link(root)
    root.rotation_euler = (0, 0, -_r)
    for ob in list(bpy.data.objects):
        if ob is root or ob.parent is not None or ob.type == 'CAMERA' or ob.name == 'Sun':
            continue
        ob.parent = root

    # ---------------- shots (local coordinates -> world) ----------------
    def setup_for(spp_mul=1.0, expo=0.0):
        def f():
            sc = bpy.context.scene
            base = W.S.setdefault('base_spp', sc.cycles.samples)
            sc.cycles.samples = int(round(base * spp_mul))
            sc.cycles.adaptive_min_samples = max(4, sc.cycles.samples // 4)
            sc.view_settings.exposure = RENDER.get('exposure', 0.0) + expo
        return f
    SETUP = {'lions': setup_for(2.5), 'gate_reveal': setup_for(2.5), 'through_arch': setup_for(3.0, 0.35),
             'glaze_macro': setup_for(2.0)}

    def SH(name, start, dur, keys, **kw):
        return W.Shot(name, start, dur, [(t, T(c), T(g), l) for (t, c, g, l) in keys],
                      setup=SETUP.get(name, setup_for()), **kw)

    dg = gate_dragons[0]   # a dragon on the west tower, 3rd register
    hx = dg[0] + dg[3] * 0.8 * dg[4]; hz = round(dg[2] / 0.088) * 0.088 + 1.27 * dg[4]
    head = (hx, dg[1] + 0.08, hz)
    shots = [
        SH('aerial', 0, 8, [(0, (230, 640, 330), (-20, -260, 0), 24),
                            (8, (190, 520, 290), (-20, -330, 0), 24)]),
        SH('military_road', 8, 10, [(0, (150, -5.3, 3.0), (10, -6.0, 8.0), 35),
                                    (10, (128, -5.6, 17.5), (0, -8.0, 14.0), 35)]),
        SH('lions', 18, 10, [(0, (-2.6, 122, 1.9), (0, 0, 6.5), 50),
                             (10, (-2.2, 108, 2.0), (0, 0, 6.8), 50)], shake=0.004),
        SH('gate_reveal', 28, 10, [(0, (-6.0, 44, 1.5), (-1.0, 22, 0.6), 28),
                                   (10, (-5.2, 38, 1.9), (0, 0, 15.5), 28)]),
        SH('glaze_macro', 38, 8, [(0, (head[0] + 2.4, head[1] + 5.6, head[2] - 0.6), (head[0] - 0.45, head[1], head[2] - 0.5), 55),
                                  (8, (head[0] + 1.7, head[1] + 4.2, head[2] - 0.3), (head[0] - 0.12, head[1], head[2] + 0.02), 85)], fstop=2.8),
        SH('through_arch', 46, 8, [(0, (0, 16, 1.7), (0, -960, 48), 35),
                                   (8, (0, -27, 1.9), (0, -960, 52), 35)]),
        SH('pullback', 54, 6, [(0, (-50, 75, 30), (0, -30, 10), 24),
                               (6, (-230, 360, 250), (40, -560, 0), 24)]),
    ]
    return shots
