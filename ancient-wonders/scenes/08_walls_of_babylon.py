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
import math, random, time
import bpy, bmesh
import numpy as np
import wonders as W
from wonders import Vector, Matrix

SUN_ELEV, SUN_AZ = 30.0, 105.0   # ~08:30 local, early April (Nisannu)
GATE_DEG = 8.0                    # the gate / lion street axis is skewed 8 deg (clockwise) from the city grid
RENDER = dict(exposure=0.0)
ROAD_FILL_W = 500.0              # r6: shot-2 bounce panel (see build)
SUBJECTS = {'gate_reveal': ['ForwardGate'], 'glaze_macro': ['MushhushshuHead'], 'through_arch': ['Etemenanki0'],
            'closing_crane': ['ForwardGate', 'Etemenanki0']}

RIVER_X = -380.0
MOAT_Y0, MOAT_Y1 = 18.0, 68.0
CITY_E, CITY_S, CITY_W = 1350.0, -2500.0, -305.0
CITY_W2 = -1050.0                 # west wall of the west-bank quarter
QUAY_W2 = -455.0                  # west-bank river quay
WATER_Z = -2.2
ZIG = (-25.0, -960.0)        # off the street axis to the west (further would hide it behind the palace wall in shot 6)
ESAG = (-25.0, -1235.0)

_g = math.radians(GATE_DEG)


def TG(p):
    """gate-local -> world (the city grid is world; the gate frame is rotated clockwise by GATE_DEG)."""
    x, y, z = p
    return (x * math.cos(_g) + y * math.sin(_g), -x * math.sin(_g) + y * math.cos(_g), z)


def gate_x(X, Y):
    """world -> gate-local x (numpy or float)."""
    return X * math.cos(_g) - Y * math.sin(_g)


def river_c(Y):
    """x of the Euphrates centre line at y=Y (float)."""
    return RIVER_X + 25 * math.sin(Y / 700.0) * float(W.smoothstep(1300, 1700, abs(Y + 1250)))


def river_dx(X, Y):
    """distance from the Euphrates centre line; straight (embanked) through the city, meandering outside."""
    if isinstance(Y, np.ndarray):
        mean = 25 * np.sin(Y / 700.0) * W.smoothstep(1300, 1700, np.abs(Y + 1250))
        return np.abs(X - RIVER_X - mean)
    mean = 25 * math.sin(Y / 700.0) * float(W.smoothstep(1300, 1700, abs(Y + 1250)))
    return abs(X - RIVER_X - mean)


# ----------------------------------------------------------------------------
# irrigated hinterland (r4): barley / fallow strips and canals painted into the ground shader
# ----------------------------------------------------------------------------
CANAL_X0, CANAL_DX = -2250.0, 600.0          # N-S canals every 600 m
CANAL_Y0, CANAL_DY = 900.0, 800.0            # E-W canals every 800 m
FIELD_R = 3000.0                             # cultivated belt reaches ~3 km beyond the walls


def _city_dist(X, Y):
    dx = np.maximum(np.maximum(CITY_W2 - 70 - X, X - CITY_E - 70), 0.0)
    dy = np.maximum(np.maximum(CITY_S - 70 - Y, Y - MOAT_Y1 - 10), 0.0)
    return np.hypot(dx, dy)


def canal_ok(X, Y):
    """True where a canal may run (outside the city and its moats, off the river, inside the belt,
    clear of the gate approach seen close up)."""
    d = float(_city_dist(np.array(X), np.array(Y)))
    return 40 < d < FIELD_R and river_dx(X, Y) > 85 and not (-60 < Y < 500)


def add_irrigation(m):
    """Insert a field-strip and canal mask in front of the ground material's base colour.
    Strips 40 m x 300 m (grid N-S): ~50 % green barley (#7E8A4A), ~30 % fallow (#A89A72), the rest
    bare alluvium; 9 m canals (dark water) every 600 m N-S and 800 m E-W. Only within FIELD_R of
    the walls, never inside the city or on the river."""
    nt = m.node_tree; n = nt.nodes; L = nt.links
    bsdf = next(nd for nd in n if nd.type == 'BSDF_PRINCIPLED')
    lk = bsdf.inputs['Base Color'].links[0]
    base = lk.from_socket
    nt.links.remove(lk)

    def M_(op, a, b=None):
        nd = n.new('ShaderNodeMath'); nd.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                nd.inputs[i].default_value = v
            else:
                L.new(v, nd.inputs[i])
        return nd.outputs[0]
    geo = n.new('ShaderNodeNewGeometry')
    sp = n.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0])
    X, Y = sp.outputs['X'], sp.outputs['Y']
    # belt mask: distance to the city box, soft edges
    dx = M_('MAXIMUM', M_('MAXIMUM', M_('SUBTRACT', CITY_W2 - 70, X), M_('SUBTRACT', X, CITY_E + 70)), 0.0)
    dy = M_('MAXIMUM', M_('MAXIMUM', M_('SUBTRACT', CITY_S - 70, Y), M_('SUBTRACT', Y, MOAT_Y1 + 10)), 0.0)
    d = M_('SQRT', M_('ADD', M_('MULTIPLY', dx, dx), M_('MULTIPLY', dy, dy)))
    belt = M_('MULTIPLY', M_('SUBTRACT', 1.0, M_('GREATER_THAN', d, FIELD_R)), M_('GREATER_THAN', d, 40.0))
    riv = M_('GREATER_THAN', M_('ABSOLUTE', M_('SUBTRACT', X, RIVER_X)), 95.0)
    belt = M_('MULTIPLY', belt, riv)
    # strips: 40 m wide (X), 300 m long (Y), staggered per column
    cx = M_('FLOOR', M_('DIVIDE', X, 40.0))
    wn1 = n.new('ShaderNodeTexWhiteNoise'); wn1.noise_dimensions = '1D'; L.new(cx, wn1.inputs['W'])
    cy = M_('FLOOR', M_('ADD', M_('DIVIDE', Y, 300.0), wn1.outputs['Value']))
    cmb = n.new('ShaderNodeCombineXYZ'); L.new(cx, cmb.inputs[0]); L.new(cy, cmb.inputs[1])
    wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(cmb.outputs[0], wn.inputs['Vector'])
    v = wn.outputs['Value']
    rgb = n.new('ShaderNodeSeparateColor'); L.new(wn.outputs['Color'], rgb.inputs[0])
    barley = M_('LESS_THAN', v, 0.5)
    fallow = M_('MULTIPLY', M_('GREATER_THAN', v, 0.5), M_('LESS_THAN', v, 0.8))
    # within-strip variation (soil moisture, thin patches) so strips are not flat paint
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 3.0
    L.new(geo.outputs['Position'], nz.inputs['Vector'])
    cb = n.new('ShaderNodeMix'); cb.data_type = 'RGBA'
    L.new(M_('ADD', M_('MULTIPLY', nz.outputs['Fac'], 0.8), M_('MULTIPLY', rgb.outputs['Red'], 0.4)), cb.inputs['Factor'])
    cb.inputs['A'].default_value = W.hexc('#6E7A3E'); cb.inputs['B'].default_value = W.hexc('#8E9852')
    cf = n.new('ShaderNodeMix'); cf.data_type = 'RGBA'
    L.new(M_('MULTIPLY', nz.outputs['Fac'], 1.0), cf.inputs['Factor'])
    cf.inputs['A'].default_value = W.hexc('#9C8E68'); cf.inputs['B'].default_value = W.hexc('#B0A27A')
    m1 = n.new('ShaderNodeMix'); m1.data_type = 'RGBA'
    L.new(M_('MULTIPLY', fallow, belt), m1.inputs['Factor']); L.new(base, m1.inputs['A']); L.new(cf.outputs['Result'], m1.inputs['B'])
    m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'
    L.new(M_('MULTIPLY', barley, belt), m2.inputs['Factor']); L.new(m1.outputs['Result'], m2.inputs['A']); L.new(cb.outputs['Result'], m2.inputs['B'])
    # canals: 9 m wide water lines (dark, glossy)
    u = M_('DIVIDE', M_('SUBTRACT', X, CANAL_X0), CANAL_DX)
    dxc = M_('MULTIPLY', M_('ABSOLUTE', M_('SUBTRACT', u, M_('ROUND', u))), CANAL_DX)
    w_ = M_('DIVIDE', M_('SUBTRACT', Y, CANAL_Y0), CANAL_DY)
    dyc = M_('MULTIPLY', M_('ABSOLUTE', M_('SUBTRACT', w_, M_('ROUND', w_))), CANAL_DY)
    near_gate = M_('MULTIPLY', M_('GREATER_THAN', Y, -60.0), M_('LESS_THAN', Y, 500.0))
    can = M_('MAXIMUM', M_('LESS_THAN', dxc, 4.5), M_('LESS_THAN', dyc, 4.5))
    can = M_('MULTIPLY', M_('MULTIPLY', can, belt), M_('SUBTRACT', 1.0, near_gate))
    m3 = n.new('ShaderNodeMix'); m3.data_type = 'RGBA'
    L.new(can, m3.inputs['Factor']); L.new(m2.outputs['Result'], m3.inputs['A']); m3.inputs['B'].default_value = W.hexc('#3C5048')
    L.new(m3.outputs['Result'], bsdf.inputs['Base Color'])
    if not bsdf.inputs['Roughness'].links:
        L.new(M_('SUBTRACT', bsdf.inputs['Roughness'].default_value, M_('MULTIPLY', can, 0.8)), bsdf.inputs['Roughness'])
    return m


def far_palm(name, mats, floor_mat, h=13.0, r=4.3, seed=0):
    """Far-distance date palm (local stand-in for the toolkit's far_lod, which date palms lack):
    a thin trunk, a flattened, lumpy crown mass and its dark grove-floor disc. For groves seen
    from more than ~400 m, where frond cards would only alias."""
    rnd = random.Random(seed)
    parts = [cyl(name + '_tr', 0.24, h, (0, 0, 0), mats[0], 5, r2=0.2)]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        k = 1.0 + 0.18 * math.sin(5 * v.co.x + seed) * math.cos(4 * v.co.y)
        v.co = Vector((v.co.x * r * k, v.co.y * r * k, (v.co.z * 1.7 - 0.4 * (v.co.x ** 2 + v.co.y ** 2)) * k + h))
    parts.append(W.bm_to_obj(name + '_cr', bm, mats[1]))
    parts.append(cyl(name + '_fl', 5.6, 0.04, (0, 0, 0.09), floor_mat, 10))
    return W.join(parts, name)


# ----------------------------------------------------------------------------
# terrain
# ----------------------------------------------------------------------------

def height_fn(X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    z = 0.12 * W.fbm(X, Y, 0.03, 3, seed=1) + 0.5 * W.fbm(X, Y, 0.002, 3, seed=2) * W.smoothstep(150, 900, np.abs(Y - 200) + 0 * X)
    # Euphrates channel
    dr = river_dx(X, Y)
    z = z - 5.0 * W.smoothstep(68, 52, dr)
    # moats (north, east, south), not under the walled street causeway
    m = np.zeros_like(X)
    north = W.smoothstep(MOAT_Y0 - 1, MOAT_Y0 + 5, Y) * W.smoothstep(MOAT_Y1 + 1, MOAT_Y1 - 5, Y) * \
        W.smoothstep(CITY_W2 - 75, CITY_W2 - 65, X) * W.smoothstep(CITY_E + 75, CITY_E + 65, X)
    north = north * W.smoothstep(23, 29, np.abs(gate_x(X, Y)))
    east = W.smoothstep(CITY_E + 17, CITY_E + 23, X) * W.smoothstep(CITY_E + 69, CITY_E + 63, X) * \
        W.smoothstep(CITY_S - 70, CITY_S - 60, Y) * W.smoothstep(MOAT_Y1 + 1, MOAT_Y1 - 5, Y)
    south = W.smoothstep(CITY_S - 17, CITY_S - 23, Y) * W.smoothstep(CITY_S - 69, CITY_S - 63, Y) * \
        W.smoothstep(CITY_W2 - 75, CITY_W2 - 65, X) * W.smoothstep(CITY_E + 75, CITY_E + 65, X)
    west = W.smoothstep(CITY_W2 - 17, CITY_W2 - 23, X) * W.smoothstep(CITY_W2 - 69, CITY_W2 - 63, X) * \
        W.smoothstep(CITY_S - 70, CITY_S - 60, Y) * W.smoothstep(MOAT_Y1 + 1, MOAT_Y1 - 5, Y)
    m = np.maximum(np.maximum(np.maximum(north, east), south), west)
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
    br.inputs['Color1'].default_value = W.hexc('#CFC4B0')
    br.inputs['Color2'].default_value = W.hexc('#BFB299')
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
    mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.78; mr.inputs['To Max'].default_value = 1.04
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


def mat_glaze(name, color, color2=None, rough=0.16, coat=0.35, tilt=0.5, scales=0.0, joint='#6E6A62',
              ch=0.088, cw=0.34, jw=0.011, jitter=0.12, ref=None, rjit=0.06, runs=None, line=None, scale_col=None, jdepth=0.25, detail_col=None, coat_rough=0.08):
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
    p.inputs['Coat Roughness'].default_value = coat_rough
    tc = n.new('ShaderNodeTexCoord')
    if ref is not None:      # brick grid in a shared frame: wall and relief courses line up exactly
        tc.object = ref
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    v = math_('DIVIDE', sep.outputs['Z'], ch)
    row = math_('FLOOR', v); fv = math_('FRACT', v)
    # running coordinate along the face: x on faces whose normal is ~gate +-Y, y on +-X faces; the
    # across-face coordinate is snapped to 0.5 m so moulded reliefs standing proud of a wall keep
    # exactly the wall's bond (their joints continue the wall courses)
    geo = n.new('ShaderNodeNewGeometry')
    sn = n.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['True Normal'], sn.inputs[0])
    cg, sg = math.cos(_g), math.sin(_g)
    nxg = math_('ABSOLUTE', math_('SUBTRACT', math_('MULTIPLY', sn.outputs['X'], cg), math_('MULTIPLY', sn.outputs['Y'], sg)))
    nyg = math_('ABSOLUTE', math_('ADD', math_('MULTIPLY', sn.outputs['X'], sg), math_('MULTIPLY', sn.outputs['Y'], cg)))
    sel = math_('GREATER_THAN', nyg, nxg)
    snapy = math_('MULTIPLY', math_('ROUND', math_('MULTIPLY', sep.outputs['Y'], 2.0)), 0.5)
    snapx = math_('MULTIPLY', math_('ROUND', math_('MULTIPLY', sep.outputs['X'], 2.0)), 0.5)
    hy = math_('ADD', sep.outputs['X'], snapy); hx = math_('ADD', snapx, sep.outputs['Y'])
    hor = math_('ADD', math_('MULTIPLY', sel, hy), math_('MULTIPLY', math_('SUBTRACT', 1.0, sel), hx))
    u = math_('ADD', math_('DIVIDE', hor, cw), math_('MULTIPLY', row, 0.5))
    col = math_('FLOOR', u); fu = math_('FRACT', u)
    cmb = n.new('ShaderNodeCombineXYZ'); L.new(col, cmb.inputs[0]); L.new(row, cmb.inputs[1])
    wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(cmb.outputs[0], wn.inputs['Vector'])
    rgb = n.new('ShaderNodeSeparateColor'); L.new(wn.outputs['Color'], rgb.inputs[0])
    if rjit > 0:             # per-brick roughness jitter (kiln-to-kiln glaze variation)
        L.new(math_('ADD', math_('MULTIPLY', math_('SUBTRACT', rgb.outputs['Red'], 0.5), 2 * rjit), rough), p.inputs['Roughness'])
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
    hgt = math_('SUBTRACT', math_('MULTIPLY', math_('ADD', tu, tv), tilt), math_('MULTIPLY', jm, jdepth))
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
    if runs is not None:     # glaze runs: short vertical streaks where the glaze pooled at relief edges
        at = n.new('ShaderNodeAttribute'); at.attribute_name = 'edge'
        nz_ = n.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 1.0; nz_.inputs['Detail'].default_value = 2.0
        mp2 = n.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (70.0, 70.0, 7.0)
        L.new(tc.outputs['Object'], mp2.inputs['Vector']); L.new(mp2.outputs[0], nz_.inputs['Vector'])
        st = math_('GREATER_THAN', nz_.outputs['Fac'], 0.58)
        mk = math_('MULTIPLY', math_('MULTIPLY', st, at.outputs['Fac']), 0.7)
        rm = n.new('ShaderNodeMix'); rm.data_type = 'RGBA'
        L.new(mk, rm.inputs['Factor']); L.new(colout, rm.inputs['A']); rm.inputs['B'].default_value = W.hexc(runs)
        colout = rm.outputs['Result']
    if scale_col is not None:   # scale rims glazed ochre (attribute 'scl' from the moulded scale rows)
        sa = n.new('ShaderNodeAttribute'); sa.attribute_name = 'scl'
        mr_ = n.new('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = 0.45; mr_.inputs['From Max'].default_value = 0.9
        mr_.interpolation_type = 'SMOOTHSTEP'
        L.new(sa.outputs['Fac'], mr_.inputs['Value'])
        smx = n.new('ShaderNodeMix'); smx.data_type = 'RGBA'
        L.new(math_('MULTIPLY', mr_.outputs['Result'], 0.7), smx.inputs['Factor'])
        L.new(colout, smx.inputs['A']); smx.inputs['B'].default_value = W.hexc(scale_col)
        colout = smx.outputs['Result']
    if detail_col is not None:  # second glaze colour from the interpolated 'det' attribute: smooth boundary
        da = n.new('ShaderNodeAttribute'); da.attribute_name = 'det'
        dr_ = n.new('ShaderNodeMapRange'); dr_.inputs['From Min'].default_value = 0.42; dr_.inputs['From Max'].default_value = 0.58
        dr_.interpolation_type = 'SMOOTHSTEP'
        L.new(da.outputs['Fac'], dr_.inputs['Value'])
        dmx = n.new('ShaderNodeMix'); dmx.data_type = 'RGBA'
        L.new(dr_.outputs['Result'], dmx.inputs['Factor'])
        dcol = n.new('ShaderNodeMix'); dcol.data_type = 'RGBA'     # per-brick jitter on the detail glaze too
        L.new(math_('MULTIPLY', wn.outputs['Value'], 0.5), dcol.inputs['Factor'])
        dcol.inputs['A'].default_value = W.hexc(detail_col[0]); dcol.inputs['B'].default_value = W.hexc(detail_col[1])
        L.new(colout, dmx.inputs['A']); L.new(dcol.outputs['Result'], dmx.inputs['B'])
        colout = dmx.outputs['Result']
    if line is not None:     # dark glaze contour from the relief's interpolated 'line' attribute
        la = n.new('ShaderNodeAttribute'); la.attribute_name = 'line'
        lm = math_('LESS_THAN', la.outputs['Fac'], 0.0)
        lmix = n.new('ShaderNodeMix'); lmix.data_type = 'RGBA'
        L.new(lm, lmix.inputs['Factor']); L.new(colout, lmix.inputs['A']); lmix.inputs['B'].default_value = W.hexc(line)
        colout = lmix.outputs['Result']
    L.new(colout, p.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.05
    L.new(hgt, bp.inputs['Height']); L.new(bp.outputs['Normal'], p.inputs['Normal'])
    # glossy fired-glaze clearcoat that follows each brick's facet tilt, so sunlit walls break into
    # many small highlights instead of reading as matte paint
    L.new(bp.outputs['Normal'], p.inputs['Coat Normal'])
    W._finish_material(m, p.outputs[0])
    return m


def build_mats(ref=None):
    M = {}
    M['glaze_old'] = W.mat('GlazeBlue', '#1F4FA0', rough=0.15, spec=0.5, coat=0.4, var=0.35, var_scale=0.35,
                       var_color='#2F6FB0', courses=dict(h=0.088, w=0.011, depth=0.55, vjoint=0.34, block_var=0.16),
                       bump=0.04, bump_scale=30)
    M['glaze'] = mat_glaze('GlazeBrickBlue', '#1F4FA0', '#2A63AE', rough=0.13, coat=0.5, tilt=0.6, ref=ref)
    # passages: worn by traffic and seen in reflected light only -> satin, broken reflections
    M['glaze_pass'] = mat_glaze('GlazeBrickBluePassage', '#1F4FA0', '#2A63AE', rough=0.36, coat=0.1, tilt=1.2, ref=ref, rjit=0.08)
    # long street walls are seen at grazing angles: weathered satin glaze, stronger per-brick facets
    M['glaze_wall'] = mat_glaze('GlazeBrickBlueWall', '#1F4FA0', '#2A63AE', rough=0.4, coat=0.25, tilt=1.4, ref=ref)
    RC = dict(h=0.088, w=0.01, depth=0.3, vjoint=0.34, block_var=0.06)
    M['yellow'] = W.mat('GlazeYellow', '#D8A43E', rough=0.18, spec=0.5, coat=0.5, var=0.15, var_scale=3, courses=RC)
    M['white'] = W.mat('GlazeWhite', '#EDE6D2', rough=0.15, spec=0.5, coat=0.5, var=0.08, var_scale=3, courses=RC)
    M['mane_y'] = mat_glaze('ManeYellow', '#E2B23A', '#D8A836', rough=0.18, coat=0.5, tilt=0.3, scales=0.25, joint='#5A4020', jitter=0.05, ref=ref)
    M['mane_r'] = mat_glaze('ManeRed', '#C2502A', '#B84A26', rough=0.18, coat=0.5, tilt=0.3, scales=0.25, joint='#4A2010', jitter=0.05, ref=ref)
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
    M['dragon'] = mat_glaze('GlazeDragon', '#EBDDB0', '#E2CB8A', rough=0.17, coat=0.5, tilt=0.3, scales=0.3,
                            joint='#6A5A3A', jitter=0.06, ref=ref)
    M['bullglaze'] = mat_glaze('GlazeBull', '#C8913C', '#BC8432', rough=0.18, coat=0.5, tilt=0.3, joint='#5A4020', jitter=0.06, ref=ref)
    M['bluegreen'] = mat_glaze('GlazeBlueGreen', '#2C8A86', '#3A9C90', rough=0.17, coat=0.5, tilt=0.3, joint='#163A3A', jitter=0.05, ref=ref)
    M['lionwhite'] = mat_glaze('GlazeLionWhite', '#EDE6D2', '#E6DCC2', rough=0.16, coat=0.5, tilt=0.3, joint='#6A6050', jitter=0.05, ref=ref)
    M['lionyellow'] = mat_glaze('GlazeLionYellow', '#D8A43E', '#CF9A36', rough=0.18, coat=0.5, tilt=0.3, joint='#5A4020', jitter=0.05, ref=ref)
    M['outline'] = W.mat('GlazeOutline', '#1C1A1E', rough=0.25, coat=0.3)
    # moulded-relief glazes (r3): cream body with yellow-ochre details, warm runs at the edges
    MORTAR = '#6E6A62'      # lime-bitumen mortar, mid-tone: same on the plain wall and the reliefs
    M['r_cream'] = mat_glaze('GlazeReliefCream', '#EFE3C0', '#E8D6A6', rough=0.16, coat=0.6, coat_rough=0.03, tilt=0.35, scales=0.0, scale_col='#C8922E', detail_col=('#D49A30', '#C98C2A'),
                             joint=MORTAR, jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E', runs='#C9A456')
    M['r_ochre'] = mat_glaze('GlazeReliefOchre', '#D49A30', '#C98C2A', rough=0.17, coat=0.6, coat_rough=0.03, tilt=0.3, joint=MORTAR,
                             jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E', runs='#9A6A1E')
    M['r_bull'] = mat_glaze('GlazeReliefBull', '#C9A35A', '#BB954E', detail_col=('#3FA08A', '#46A893'), rough=0.18, coat=0.6, coat_rough=0.03, tilt=0.3, joint=MORTAR,
                            jitter=0.06, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E', runs='#8E5E22')
    M['r_bg'] = mat_glaze('GlazeReliefBlueGreen', '#2C8A86', '#3A9C90', rough=0.17, coat=0.6, coat_rough=0.03, tilt=0.3, joint=MORTAR,
                          jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E')
    M['r_lionwhite'] = mat_glaze('GlazeReliefLionWhite', '#EDE6D2', '#E6DCC2', detail_col=('#E2B23A', '#D8A836'), rough=0.16, coat=0.6, coat_rough=0.03, tilt=0.3, joint=MORTAR,
                                 jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E', runs='#C9A456')
    M['r_lionyellow'] = mat_glaze('GlazeReliefLionYellow', '#D8A43E', '#CF9A36', detail_col=('#C2502A', '#B84A26'), rough=0.18, coat=0.6, coat_rough=0.03, tilt=0.3, joint=MORTAR,
                                  jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E', runs='#9A6A1E')
    M['r_mane_y'] = mat_glaze('GlazeReliefManeYellow', '#E2B23A', '#D8A836', rough=0.18, coat=0.6, coat_rough=0.03, tilt=0.3, joint=MORTAR,
                              jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E')
    M['r_mane_r'] = mat_glaze('GlazeReliefManeRed', '#C2502A', '#B84A26', rough=0.18, coat=0.6, coat_rough=0.03, tilt=0.3, joint=MORTAR,
                              jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E')
    M['r_line'] = mat_glaze('GlazeReliefLine', '#1E1B1A', '#2A2420', rough=0.22, coat=0.6, coat_rough=0.03, tilt=0.2, joint=MORTAR,
                            jitter=0.05, ref=ref, jw=0.003, jdepth=0.06, line='#3A2C1E')
    M['bitbrick'] = W.mat('BitumenBrick', '#5C4636', rough=0.7, var=0.25, var_scale=0.6, var_color='#2E241C',
                          courses=dict(h=0.088, w=0.012, depth=0.5, vjoint=0.34, block_var=0.2))
    M['reedmat'] = W.mat('ReedMatLayer', '#6E5A3C', rough=0.9, bump=0.4, bump_scale=60)
    M['earth'] = W.mat('PackedEarth', '#9C8664', rough=0.95, var=0.2, var_scale=0.3)
    M['dragon_old'] = W.mat('GlazeWhiteScaled', '#EDE6D2', rough=0.15, spec=0.5, coat=0.3, var=0.08, var_scale=3, bump=0.15, bump_scale=45,
                        courses=dict(h=0.088, w=0.01, depth=0.3, vjoint=0.34, block_var=0.06))
    M['bitumen'] = W.mat('Bitumen', '#1A1612', rough=0.4)
    M['cedar'] = W.mat('Cedar', '#8A5532', rough=0.6, var=0.25, var_scale=8, var_color='#5E3820', bump=0.2, bump_scale=30)
    M['bronze'] = W.mat('Bronze', '#A07A42', rough=0.3, metal=1.0)
    M['leather'] = W.mat('QuiverLeather', '#6A4A2E', rough=0.6, var=0.2, var_scale=12, var_color='#58391F', bump=0.3, bump_scale=40)
    M['leather_d'] = W.mat('LeatherDark', '#4A3220', rough=0.6)
    M['fletch'] = W.mat('Fletching', '#D8CDB4', rough=0.8)
    M['gold'] = W.mat('Gold', '#D9AE52', rough=0.22, metal=1.0)
    M['paving'] = mat_paving()
    M['breccia'] = W.mat('Breccia', '#9A5A48', rough=0.45, var=0.5, var_scale=6, var_color='#D8C2B0')
    M['ground'] = W.mat_ground('Alluvium', ['#B39C74', '#A08A64', '#8E8A5C'], scale=0.004, detail_scale=0.1,
                               bump=0.2, bump_scale=0.8, low=(-3.4, -0.35, '#5C7436', '#6E8440'))
    M['field'] = W.mat('Barley', '#7E9A3E', rough=0.9, var=0.45, var_scale=0.03, var_color='#B5AA58', bump=0.4, bump_scale=9)
    M['field2'] = W.mat('BarleyRipening', '#A6A24E', rough=0.9, var=0.4, var_scale=0.03, var_color='#C8B868', bump=0.4, bump_scale=9)
    M['garden'] = W.mat('GardenBeds', '#5E7038', rough=0.92, var=0.5, var_scale=0.15, var_color='#7A6A44', bump=0.4, bump_scale=4)
    M['pom_leaf'] = W.mat_leaf('PomegranateLeaf', '#3F5A26', 0.3, var_color='#56702E')
    M['pom_bloom'] = W.mat('PomegranateBloom', '#C8361E', rough=0.6)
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
    elif kind == 'dragon':   # mushhushshu (Ishtar Gate panels): slender scaly body, long neck, closed snake head
        #                          with forked tongue and ONE straight horn swept back, lion forelegs,
        #                          eagle hind legs with three-toed talons, upright tail ending in a sting
        J.update({'hip': (-0.48, 0, 0.66), 'back': (-0.08, 0, 0.62), 'sh': (0.3, 0, 0.66), 'n1': (0.45, 0, 0.84),
                  'n2': (0.53, 0, 1.03), 'n3': (0.6, 0, 1.18), 'head': (0.69, 0, 1.27), 'h2': (0.8, 0, 1.265),
                  'snout': (0.91, 0, 1.245), 'nose': (0.98, 0, 1.23), 'tg0': (1.05, 0, 1.225), 'tg1': (1.12, 0, 1.25),
                  'tg2': (1.12, 0, 1.2),
                  'hn0': (0.68, 0, 1.33), 'hn1': (0.63, 0, 1.425), 'hn2': (0.575, 0, 1.52),
                  'eye': (0.77, 0.04, 1.285)})
        R.update({'hip': 0.15, 'back': 0.125, 'sh': 0.14, 'n1': 0.1, 'n2': 0.085, 'n3': 0.075, 'head': 0.068, 'h2': 0.056,
                  'snout': 0.043, 'nose': 0.03, 'tg0': 0.007, 'tg1': 0.005, 'tg2': 0.005,
                  'hn0': 0.03, 'hn1': 0.018, 'hn2': 0.005, 'eye': 0.02})
        E += [('hip', 'back'), ('back', 'sh'), ('sh', 'n1'), ('n1', 'n2'), ('n2', 'n3'), ('n3', 'head'), ('head', 'h2'),
              ('h2', 'snout'), ('snout', 'nose'), ('nose', 'tg0'), ('tg0', 'tg1'), ('tg0', 'tg2'),
              ('head', 'hn0'), ('hn0', 'hn1'), ('hn1', 'hn2'), ('h2', 'eye')]
        # upright tail: rises straight up, small forward hook, barbed sting
        _legs(J, E, R, 'hip', [('t', [(-0.62, 0, 0.74), (-0.72, 0, 0.86), (-0.76, 0, 1.02), (-0.77, 0, 1.18), (-0.76, 0, 1.32),
                                      (-0.72, 0, 1.4), (-0.665, 0, 1.415), (-0.635, 0, 1.38)],
                                [0.085, 0.07, 0.058, 0.05, 0.044, 0.036, 0.026, 0.012]),
                               ('ra', [(-0.56, -0.08, 0.46), (-0.46, -0.08, 0.3), (-0.55, -0.08, 0.09)], [0.11, 0.05, 0.035]),
                               ('rb', [(-0.34, 0.08, 0.46), (-0.22, 0.08, 0.3), (-0.29, 0.08, 0.09)], [0.11, 0.05, 0.035])])
        J['barb'] = (-0.6, 0, 1.4); R['barb'] = 0.006; E.append(('t7', 'barb'))
        _legs(J, E, R, 'sh', [('fa', [(0.42, -0.08, 0.44), (0.5, -0.08, 0.22), (0.58, -0.08, 0.055), (0.69, -0.08, 0.04)], [0.075, 0.05, 0.045, 0.046]),
                              ('fb', [(0.24, 0.08, 0.44), (0.2, 0.08, 0.22), (0.18, 0.08, 0.055), (0.29, 0.08, 0.04)], [0.075, 0.05, 0.045, 0.046])])
        parts = [_skel(name + '_b', J, E, R, mats[0])]
        # eagle talons in yellow glaze: three forward toes and a hind toe on each hind foot
        tm = mats[1] if len(mats) > 1 else mats[0]
        for k, (fx, fy) in enumerate(((-0.55, -0.08), (-0.29, 0.08))):
            TJ = {'f': (fx, fy, 0.09)}; TE = []; TR = {'f': 0.04}
            for t_, (dx, dz) in enumerate(((0.15, -0.075), (0.11, -0.08), (0.06, -0.075), (-0.1, -0.07))):
                TJ['k%d' % t_] = (fx + dx * 0.6, fy, 0.09 + dz * 0.6); TR['k%d' % t_] = 0.02
                TJ['c%d' % t_] = (fx + dx, fy, 0.09 + dz); TR['c%d' % t_] = 0.006
                TE += [('f', 'k%d' % t_), ('k%d' % t_, 'c%d' % t_)]
            parts.append(_skel(name + '_talon%d' % k, TJ, TE, TR, tm))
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
                v.co += n_.normalized() * 0.014
        ol.data.materials.clear(); ol.data.materials.append(outline)
        for pl in ol.data.polygons:
            pl.material_index = 0
        ol.data.transform(Matrix.Diagonal((1, 0.09, 1, 1)))
    if relief:
        ob.data.transform(Matrix.Diagonal((1, flatten, 1, 1)))
        # moulded-brick relief: flatten the crown of the relief into a near-flat face
        cap = 0.042           # ~5-6 cm of relief, as on the moulded gate bricks
        for v in ob.data.vertices:
            if v.co.y > cap:
                v.co.y = cap + (v.co.y - cap) * 0.25
        if ol is not None:
            ob = W.join([ob, ol], name)
    ob.data.shade_smooth()
    return ob


# ----------------------------------------------------------------------------
# moulded-brick reliefs (r3): height-field relief cut into the wall's own brick courses
# ----------------------------------------------------------------------------
CH, CW, JW = 0.088, 0.34, 0.011      # brick course, brick length, joint (same as mat_glaze)


def _lines_x(lo, hi, step=0.012, e=0.004):
    """x grid lines: every half brick (CW/2) a joint band [-JW/2, JW/2] plus a 4 mm bevel line."""
    P = CW / 2
    base = [-JW / 2, JW / 2] + list(np.linspace(JW / 2 + e, P - JW / 2 - e, max(2, int(round((P - JW - 2 * e) / step)) + 1)))
    out = set()
    for k in range(int(math.floor(lo / P)) - 1, int(math.ceil(hi / P)) + 2):
        for b in base:
            v = round(k * P + b, 6)
            if lo <= v <= hi:
                out.add(v)
    return np.array(sorted(out))


def _lines_z(lo, hi, step=0.0095, e=0.004):
    base = [0.0, JW] + list(np.linspace(JW + e, CH - e, max(2, int(round((CH - JW - 2 * e) / step)) + 1)))
    out = set()
    for k in range(max(0, int(math.floor(lo / CH)) - 1), int(math.ceil(hi / CH)) + 2):
        for b in base:
            v = round(k * CH + b, 6)
            if lo <= v <= hi:
                out.add(v)
    return np.array(sorted(out))


def _smax(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.maximum(a, b) + h * h * k / 4


def _smin(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * k / 4


def _seg(PX, PZ, a, b):
    ax, az, ra = a; bx, bz, rb = b
    dx, dz = bx - ax, bz - az
    t = np.clip(((PX - ax) * dx + (PZ - az) * dz) / (dx * dx + dz * dz + 1e-12), 0, 1)
    r = ra + t * (rb - ra)
    return np.hypot(PX - (ax + t * dx), PZ - (az + t * dz)) - r, r


def _pillow(d, r, H, flat=0.72, w=0.005):
    """Rounded moulded profile: steep bevelled edge (spread over w so the silhouette is smooth on
    the grid), domed crown -- not a flat extrusion."""
    s = -d
    u = np.clip((s + w) / (flat * r + w), 0, 1)
    hm = np.minimum(H, 0.015 + 1.2 * r)      # thin parts (horn, toes, tongue) stay low
    # parabolic shoulder: finite slope at the contour, so the silhouette is a rounded bevel that the
    # grid can follow smoothly (no cliff), domed crown
    return np.where(s > -w, hm * u * (2 - u) + 1e-5, -1.0)


def _tex_scales(PX, PZ, w, h, amp, ox=0.0, rim=False):
    """Moulded scale rows (or mane locks): overlapping rounded tiles like roof tiles -- each row's
    rounded lower edge laps over the row below, alternate rows offset half a tile. Height in metres."""
    v = PZ / h
    row = np.floor(v)
    ts = []
    for k in (0, 1):                 # own row and the row above (whose lower edge overlaps this one)
        rk = row + k
        u = (PX - ox) / w + 0.5 * rk
        fu = u - np.floor(u) - 0.5
        fv = v - rk
        d = np.sqrt((fu / 0.56) ** 2 + ((fv - 0.62) / 0.85) ** 2)
        ts.append(np.clip(1 - d, 0, 1) ** 0.6)
    # the upper row's scale lies on top wherever it reaches: its rounded lower edge is a small step
    tw = np.where(ts[1] > 0, ts[1], ts[0])
    if rim:                          # 1 along each scale's exposed rim (for the ochre edge glaze)
        return amp * tw, 1 - tw
    return amp * tw


def moulded_relief(name, spec, sc, mats, H=0.11, coll=None, step_x=0.012, step_z=0.0095, ew=0.005):
    """spec: dict(groups=[dict(chains=[[(x,z,r),...]], mat=0|1, layer=1.0, ride=False, body=False)],
                  bumps=[(x,z,sigma,amp)], creases=[((x0,z0),(x1,z1),depth,width)], eyes=[(x,z,r)])
    Local frame: body along +X, base on z=0, relief rises toward +Y. sc is baked in, so the brick
    joints cut into the relief keep the real brick size: place the instance with x snapped to a
    vertical joint (+JW/2) and z on an even course and the joints continue the wall courses.
    Materials: mats = (main glaze, detail glaze, spare); every face uses mats[0], whose shader takes the
    detail colour from the interpolated 'det' attribute (smooth boundaries) and scale rims from 'scl'."""
    G = []
    for g in spec['groups']:
        G.append(dict(g, chains=[[(x * sc, z * sc, r * sc) for (x, z, r) in ch] for ch in g['chains']]))
    pts = [p for g in G for ch in g['chains'] for p in ch]
    x0 = min(p[0] - p[2] for p in pts) - 0.03; x1 = max(p[0] + p[2] for p in pts) + 0.03
    z1 = max(p[1] + p[2] for p in pts) + 0.03
    xs = _lines_x(x0, x1, step=step_x); zs = _lines_z(0.0, z1, step=step_z)
    PX, PZ = np.meshgrid(xs, zs)
    hs, ss, mats_g, rs, ds, tvs = [], [], [], [], [], []
    hbody = None
    for g in G:
        hg = np.full(PX.shape, -1.0); dg = np.full(PX.shape, 9.0); rg = np.full(PX.shape, 0.05)
        for ch in g['chains']:
            for a, b in zip(ch[:-1], ch[1:]):
                d, r = _seg(PX, PZ, a, b)
                hg = _smax(hg, _pillow(d, r, H, w=np.minimum(ew, 0.9 * r)), 0.02 * sc)   # thin parts keep their width
                rg = np.where(d < dg, r, rg)
                dg = _smin(dg, d, 0.02 * sc)
        for (bx, bz, sg, amp) in g.get('bumps', []):           # per-group: paw pads, toes, mane locks
            hg = np.where(hg > 0, hg + amp * np.exp(-((PX - bx * sc) ** 2 + (PZ - bz * sc) ** 2) / (2 * (sg * sc) ** 2)), hg)
        for ((ax, az), (bx, bz), dep, wd) in g.get('creases', []):
            d, _ = _seg(PX, PZ, (ax * sc, az * sc, 0), (bx * sc, bz * sc, 0))
            hg = np.where(hg > 0, hg - dep * np.exp(-(d / (wd * sc)) ** 2), hg)
        tv = np.zeros(PX.shape)
        if g.get('texture'):     # moulded scales / locks, faded out toward the contour
            tw, th, ta = g['texture']
            fade = np.clip(-dg / 0.02, 0, 1)
            ts, rim = _tex_scales(PX, PZ, tw, th, ta, rim=True)
            hg = np.where(hg > 0, hg + fade * ts, hg)
            tv = fade * rim                    # 1 at scale rims, 0 at scale centres
        if g.get('body'):
            for (bx, bz, sg, amp) in spec.get('bumps', []):    # shoulder, haunch: anatomical modelling
                hg = np.where(hg > 0, hg + amp * np.exp(-((PX - bx * sc) ** 2 + (PZ - bz * sc) ** 2) / (2 * (sg * sc) ** 2)), hg)
            for ((ax, az), (bx, bz), dep, wd) in spec.get('creases', []):   # belly line, mouth
                d, _ = _seg(PX, PZ, (ax * sc, az * sc, 0), (bx * sc, bz * sc, 0))
                hg = np.where(hg > 0, hg - dep * np.exp(-(d / (wd * sc)) ** 2), hg)
            hbody = np.clip(hg, 0, None)
        sg_ = -dg
        if g.get('leg'):     # a leg's contour stops where it enters the body (no 'bubble' at the shoulder)
            c0 = g['chains'][0][0]
            sg_ = np.where(PZ > c0[1] - 1.3 * c0[2], np.maximum(sg_, 0.02), sg_)
            # ...and its own swell fades out toward the top, so the limb grows out of the shoulder /
            # haunch mass instead of sitting on it like a ball
            f = np.clip((c0[1] - PZ) / (1.7 * c0[2]), 0.0, 1.0)
            hg = np.where(hg > 0, hg * (0.22 + 0.78 * f * f * (3 - 2 * f)), hg)
        hs.append(hg); ss.append(sg_); mats_g.append(g.get('mat', 0)); rs.append(rg); ds.append(-dg); tvs.append(tv)
    for i, g in enumerate(G):
        if g.get('ride') and hbody is not None:      # near legs, horn, crest lie ON the body
            hs[i] = np.where(hs[i] > 0, hs[i] + 0.85 * hbody, hs[i])
        hs[i] = np.where(hs[i] > 0, hs[i] * g.get('layer', 1.0) + g.get('lift', 0.0), hs[i])
    Hs = np.stack(hs); win = np.argmax(Hs, axis=0); h = np.max(Hs, axis=0)
    s_w = np.take_along_axis(np.stack(ss), win[None], 0)[0]
    r_w = np.take_along_axis(np.stack(rs), win[None], 0)[0]
    t_w = np.take_along_axis(np.stack(tvs), win[None], 0)[0]
    inside = h > 0
    # outside the footprint take the label of the nearest group, so the detail colour does not fade
    # into a cream halo around horns, toes and tongue
    near_g = np.argmax(np.stack(ds), axis=0)
    label = np.array(mats_g)[np.where(h > 0, win, near_g)]
    # no dark contour line: the silhouette is the modelled rounded edge. The 'line' attribute
    # (< 0 = dark) only marks each eye's pupil.
    line = np.ones(PX.shape)
    for (ex, ez, er) in spec.get('eyes', []):
        de = np.hypot(PX - ex * sc, PZ - ez * sc)
        h = np.where(inside & (de < er * sc * 1.6), h + 0.006 * np.exp(-(de / (er * sc)) ** 2), h)
        line = np.minimum(line, de - 0.55 * er * sc)
    for (la, lb, lw) in spec.get('lines', []):          # r5: dark incised lines (the mušḫuššu's mouth)
        dl, _ = _seg(PX, PZ, (la[0] * sc, la[1] * sc, 0), (lb[0] * sc, lb[1] * sc, 0))
        line = np.where(inside, np.minimum(line, dl - lw * sc), line)
    # joints of the wall's brick bond cut into the relief (moulded bricks)
    row = np.floor((PZ + 1e-6) / CH)
    hj = (np.mod(PZ + 1e-6, CH) <= JW + 2e-6)
    u = PX / CW + 0.5 * row
    vj = np.abs(u - np.round(u)) * CW <= JW / 2 + 2e-6
    joint = (hj | vj) & inside
    # outside the footprint the surface keeps sloping into the wall, so the visible wall/relief
    # boundary is an interpolated iso-line (smooth), not the stair-step of grid cells
    s_all = np.max(np.stack(ds), 0)
    y = np.where(inside, h, np.clip(s_all + ew, -0.03, 0.0) - 0.001)
    # brick joints on the relief: thin (3 mm) mid-tone mortar in the glaze shader, no geometric groove
    edge = np.where(inside, np.clip(1 - s_w / 0.035, 0, 1), 1.0)
    lab = label
    nz, nx = PX.shape
    idx = -np.ones((nz, nx), dtype=np.int64)
    keep = np.zeros((nz, nx), bool)
    near_ = s_all > -0.045
    fin = near_[:-1, :-1] | near_[1:, :-1] | near_[:-1, 1:] | near_[1:, 1:]
    keep[:-1, :-1] |= fin; keep[1:, :-1] |= fin; keep[:-1, 1:] |= fin; keep[1:, 1:] |= fin
    idx[keep] = np.arange(keep.sum())
    verts = np.stack([PX[keep], y[keep], PZ[keep]], 1)
    fi = np.argwhere(fin)
    a = idx[fi[:, 0], fi[:, 1]]; b = idx[fi[:, 0], fi[:, 1] + 1]
    c = idx[fi[:, 0] + 1, fi[:, 1] + 1]; d = idx[fi[:, 0] + 1, fi[:, 1]]
    faces = np.stack([a, d, c, b], 1)       # normals toward +Y
    L4 = np.stack([lab[fi[:, 0], fi[:, 1]], lab[fi[:, 0], fi[:, 1] + 1], lab[fi[:, 0] + 1, fi[:, 1] + 1], lab[fi[:, 0] + 1, fi[:, 1]]], 1)
    Y4 = np.stack([y[fi[:, 0], fi[:, 1]], y[fi[:, 0], fi[:, 1] + 1], y[fi[:, 0] + 1, fi[:, 1] + 1], y[fi[:, 0] + 1, fi[:, 1]]], 1)
    n2 = (L4 == 2).sum(1)
    top = np.take_along_axis(L4, np.argmax(Y4, 1)[:, None], 1)[:, 0]
    fmat = np.zeros_like(top)     # one glaze per relief; the detail colour comes from the 'det' attribute
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
    me.loops.add(len(faces) * 4); me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * 4).astype(np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(faces), 4, np.int32))
    me.update(calc_edges=True); me.validate(clean_customdata=False)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', fmat.astype(np.int32))
    at = me.attributes.new('edge', 'FLOAT', 'POINT'); at.data.foreach_set('value', edge[keep].astype(np.float32))
    at = me.attributes.new('line', 'FLOAT', 'POINT'); at.data.foreach_set('value', line[keep].astype(np.float32))
    at = me.attributes.new('det', 'FLOAT', 'POINT'); at.data.foreach_set('value', (label[keep] == 1).astype(np.float32))
    at = me.attributes.new('scl', 'FLOAT', 'POINT'); at.data.foreach_set('value', t_w[keep].astype(np.float32))
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(42))
    except Exception:
        pass
    ob = bpy.data.objects.new(name, me)
    W.link(ob, coll)
    return ob


def _talons(fx, fz, s=1.0):
    """Raptor foot gripping the ground line (Ishtar Gate type): three long forward toes and a raised hind
    toe in the cream scale glaze, each ending in a long hooked claw that curls down over the ground line.
    Returns (toe chains, claw chains); only the claws take the ochre detail glaze. fz = ankle height,
    ground at 0. s scales the spread (far foot slightly shorter)."""
    toes, claws = [], []
    for (L, zk, r0) in ((0.19, 0.022, 0.016), (0.13, 0.02, 0.014), (0.07, 0.018, 0.013)):
        tx = fx + L * s
        toes.append([(fx, fz, 0.03), (fx + 0.35 * L * s, 0.045, 0.019), (fx + 0.7 * L * s, zk + 0.004, r0),
                     (tx, zk, 0.75 * r0)])
        claws.append([(tx - 0.004, zk + 0.002, 0.0085), (tx + 0.028 * s, zk + 0.004, 0.0072),
                      (tx + 0.05 * s, zk - 0.006, 0.0055), (tx + 0.058 * s, zk - 0.022, 0.004),
                      (tx + 0.052 * s, zk - 0.034, 0.0026)])
    hx = fx - 0.085 * s                              # hind toe, raised ~2.5 cm off the ground
    toes.append([(fx, fz, 0.026), (fx - 0.045 * s, fz - 0.02, 0.015), (hx, fz - 0.03, 0.011)])
    claws.append([(hx + 0.004, fz - 0.03, 0.008), (hx - 0.022 * s, fz - 0.04, 0.006), (hx - 0.032 * s, fz - 0.058, 0.0042),
                  (hx - 0.026 * s, fz - 0.072, 0.0028)])
    return toes, claws


def _forepaw(wx, wz, gx):
    """Broad lion forepaw seen in profile (r6): a flat-bottomed pad about 1.8x the wrist width set forward
    of the wrist, three toe lobes along its front resting flat on the ground line and three ochre claw
    tips. Returns (paw chains, toe bumps, toe creases, claw chains)."""
    paw = [[(wx, wz, 0.036), (wx + 0.02, 0.085, 0.052), (gx, 0.064, 0.065), (gx + 0.075, 0.058, 0.06)],
           # toe lobes: three short pads fanning forward, bottoms on the ground line
           [(gx + 0.06, 0.05, 0.045), (gx + 0.125, 0.034, 0.033)],
           [(gx + 0.07, 0.07, 0.04), (gx + 0.14, 0.05, 0.028)],
           [(gx + 0.08, 0.088, 0.032), (gx + 0.15, 0.07, 0.022)]]
    toes = [(gx + 0.12, 0.04, 0.026, 0.012), (gx + 0.135, 0.056, 0.022, 0.01), (gx + 0.145, 0.072, 0.018, 0.008)]
    creases = [((gx + 0.11, 0.0), (gx + 0.09, 0.07), 0.012, 0.005), ((gx + 0.125, 0.03), (gx + 0.105, 0.095), 0.01, 0.005)]
    claws = [[(gx + 0.15, 0.03, 0.009), (gx + 0.168, 0.015, 0.0065), (gx + 0.172, 0.002, 0.0032)],
             [(gx + 0.162, 0.05, 0.0075), (gx + 0.18, 0.035, 0.0055), (gx + 0.185, 0.022, 0.003)],
             [(gx + 0.166, 0.07, 0.0065), (gx + 0.183, 0.057, 0.0048), (gx + 0.188, 0.045, 0.0026)]]
    return paw, toes, creases, claws


def _spiral(cx, cz, r0, turns, t0, t1, a0=0.0, sgn=1, n=12):
    """Moulded spiral lock (crest curl): radius r0 shrinking inward over `turns`, thickness t0 -> t1."""
    out = []
    for i in range(n):
        f = i / (n - 1)
        a = a0 + sgn * 2 * math.pi * turns * f
        rr = r0 * (1 - 0.72 * f)
        out.append((cx + rr * math.cos(a), cz + rr * math.sin(a), t0 + (t1 - t0) * f))
    return out


# striding gait (r5): near and far legs form an inverted V on each side -- near foreleg advanced, far
# foreleg back and partly hidden behind it at the shoulder; far hind leg set back ~0.1 body-length
# r6: forelegs with a 24 deg upper arm and a protruding elbow point, forearm 12 deg forward
_FP_N = _forepaw(0.35, 0.12, 0.38)      # near forepaw (advanced)
_FP_F = _forepaw(0.09, 0.12, 0.115)     # far forepaw (set back: the forelegs form an inverted V)
_TN = _talons(-0.355, 0.095)             # near hind foot
_TF = _talons(-0.59, 0.09, 0.92)         # far hind foot (set back)
# r6: shorter serpent neck pitched ~20 deg forward (head 0.3 body-lengths above the withers, not 0.45),
# 1.15-1.3x thicker toward the chest
_NECK = [(0.46, 0.80, 0.15), (0.52, 0.875, 0.128), (0.575, 0.94, 0.112), (0.625, 0.995, 0.10), (0.675, 1.045, 0.092),
         (0.725, 1.085, 0.086), (0.775, 1.115, 0.082)]
_HD = (0.06, -0.17)       # r6: the head (and horn, tongue, eye, mouth) moved forward and down from r5


def _hd(pts):
    return [(x + _HD[0], z + _HD[1]) + tuple(r) for (x, z, *r) in pts]


def _crest():
    """Spiral locks down the back of the neck, sitting on its back contour (ochre glaze in r6)."""
    out = []
    for i, (k, r0) in enumerate(((5, 0.046), (4, 0.043), (3, 0.04), (2, 0.034))):
        (ax, az, ar), (bx, bz, _) = _NECK[k], _NECK[k + 1]
        tx, tz = bx - ax, bz - az; n = math.hypot(tx, tz); tx, tz = tx / n, tz / n
        nx, nz = -tz, tx                               # back normal (up-and-back side of the neck)
        cx, cz = ax + nx * (ar + 0.4 * r0), az + nz * (ar + 0.4 * r0)
        out.append(_spiral(cx, cz, r0, 1.25, 0.013, 0.0065, a0=math.atan2(-nz, -nx), sgn=-1, n=14))
    return out


DRAGON_SPEC = dict(   # mushhushshu after the Ishtar Gate panels (Pergamon Museum, Berlin), r5 rebuild, r6 anatomy:
    groups=[          # scaled body with a deep chest narrowing to the loins, short forward-leaning serpent
                      # neck, flat serpent head held level, one long horn swept back, striding legs
        dict(body=True, mat=0, texture=(0.04, 0.032, 0.008), chains=[
            # r6 scorpion tail: rises from the rump, curls forward at the top into a sting bulb (the
            # ochre barb is its own group below); carried lower than r5 (top ~ head height)
            [(-0.68, 1.10, 0.026), (-0.70, 1.125, 0.031), (-0.725, 1.14, 0.027), (-0.765, 1.155, 0.026),
             (-0.805, 1.135, 0.028), (-0.825, 1.08, 0.031), (-0.825, 1.01, 0.035), (-0.805, 0.93, 0.042),
             (-0.77, 0.86, 0.052), (-0.71, 0.80, 0.066), (-0.63, 0.755, 0.085),
             # body: haunch, tucked loins (back sags behind the shoulder), barrel, chest 1.3x deeper than r5
             # (keel lowered, back line kept), shoulder
             (-0.47, 0.70, 0.125), (-0.30, 0.71, 0.095), (-0.10, 0.68, 0.13), (0.12, 0.63, 0.18),
             (0.28, 0.62, 0.25), (0.40, 0.67, 0.20)] + _NECK +
            # long flat serpent head held level; blunt rounded snout (no taper to a point)
            _hd([(0.78, 1.30, 0.08), (0.88, 1.30, 0.072), (0.98, 1.29, 0.061), (1.07, 1.28, 0.052), (1.12, 1.275, 0.049)])]),
        # r6 sting: a hooked ochre barb curling down from the bulb at the tail tip
        dict(mat=1, lift=0.004, chains=[[(-0.676, 1.095, 0.017), (-0.662, 1.07, 0.013), (-0.658, 1.042, 0.0095),
                                          (-0.668, 1.02, 0.0065), (-0.686, 1.012, 0.004)]]),
        # crest: spiral locks down the back of the neck (r6: ochre, as on the Pergamon panels)
        dict(mat=1, ride=True, lift=0.004, chains=_crest()),
        # one long horn from the back of the skull, swept back ~60 deg from vertical, tip curling up
        # (r6: ochre and ~1.8x wider, so it reads at gate scale)
        dict(mat=1, ride=True, lift=0.008, chains=[_hd([(0.80, 1.35, 0.04), (0.75, 1.379, 0.036), (0.69, 1.414, 0.031),
                                                        (0.63, 1.449, 0.026), (0.575, 1.481, 0.022), (0.54, 1.505, 0.018),
                                                        (0.525, 1.527, 0.015), (0.532, 1.547, 0.0125), (0.55, 1.551, 0.01)])]),
        # thin forked tongue (ochre), ~0.25 of the head length
        dict(mat=1, chains=[_hd([(1.155, 1.272, 0.007), (1.195, 1.272, 0.006), (1.228, 1.286, 0.0048)]),
                            _hd([(1.195, 1.272, 0.006), (1.228, 1.258, 0.0048)])]),
        # far foreleg (feline): set back, lower in relief; elbow point behind
        dict(mat=0, layer=0.68, chains=[[(0.30, 0.62, 0.11), (0.23, 0.48, 0.085), (0.165, 0.38, 0.062),
                                         (0.14, 0.30, 0.054), (0.115, 0.20, 0.043), (0.09, 0.12, 0.032)],
                                        [(0.17, 0.39, 0.05), (0.11, 0.375, 0.028)]] + _FP_F[0],
             bumps=[(0.14, 0.29, 0.04, 0.012)] + _FP_F[1], creases=_FP_F[2]),
        dict(mat=1, layer=0.68, lift=0.01, chains=_FP_F[3]),
        # far hind leg (raptor), set back ~0.1 body-length
        dict(mat=0, layer=0.68, texture=(0.02, 0.016, 0.003), chains=[[(-0.50, 0.62, 0.11), (-0.47, 0.47, 0.075),
                                                                       (-0.52, 0.35, 0.052), (-0.57, 0.21, 0.038), (-0.59, 0.09, 0.032)]]),
        dict(mat=0, layer=0.68, texture=(0.02, 0.016, 0.003), chains=_TF[0]),
        dict(mat=1, layer=0.68, lift=0.006, chains=_TF[1]),
        # near foreleg: heavy upper arm angled back 24 deg to a protruding elbow point, muscled forearm
        # 12 deg forward to a slim wrist, broad paw (1.8x the wrist) advanced ahead of the far one
        dict(mat=0, ride=True, leg=True, chains=[[(0.42, 0.66, 0.125), (0.34, 0.50, 0.10), (0.265, 0.37, 0.068),
                                                  (0.285, 0.30, 0.058), (0.315, 0.21, 0.045), (0.35, 0.12, 0.033)],
                                                 [(0.27, 0.39, 0.062), (0.195, 0.365, 0.036)]] + _FP_N[0],  # elbow point
             bumps=[(0.29, 0.29, 0.035, 0.018), (0.235, 0.375, 0.03, 0.02)] + _FP_N[1],     # forearm muscle, elbow
             creases=_FP_N[2] + [((0.33, 0.13), (0.40, 0.115), 0.006, 0.01),                # wrist
                                 ((0.20, 0.40), (0.33, 0.43), 0.006, 0.012)]),              # elbow fold under the chest
        dict(mat=1, lift=0.015, chains=_FP_N[3]),                                           # claw tips
        # near hind leg: muscled thigh forward to the knee, shank back to the hock, scaled tarsus
        dict(mat=0, ride=True, leg=True, texture=(0.02, 0.016, 0.003), chains=[[(-0.40, 0.63, 0.135), (-0.32, 0.48, 0.09),
                                                  (-0.33, 0.37, 0.062), (-0.35, 0.23, 0.044), (-0.355, 0.095, 0.036)]],
             bumps=[(-0.37, 0.56, 0.06, 0.02), (-0.315, 0.47, 0.03, 0.008)]),
        dict(mat=0, ride=True, texture=(0.02, 0.016, 0.003), chains=_TN[0]),
        dict(mat=1, lift=0.008, chains=_TN[1]),
    ],
    bumps=[(0.38, 0.70, 0.10, 0.03), (-0.47, 0.70, 0.10, 0.03), (0.26, 0.50, 0.11, 0.02), (0.48, 0.84, 0.07, 0.012),
           (-0.20, 0.69, 0.12, -0.008)] + [(x, z, sg, a) for (x, z, sg, a) in
                                            _hd([(0.84, 1.30, 0.04, 0.01), (0.80, 1.335, 0.035, 0.008)])],
    creases=[((0.18, 0.44), (-0.26, 0.625), 0.005, 0.012),       # belly line (deep chest -> tucked loins)
             (tuple(_hd([(0.85, 1.25)])[0]), tuple(_hd([(1.15, 1.268)])[0]), 0.014, 0.012),   # jaw groove
             ((0.38, 0.80), (0.31, 0.50), 0.004, 0.012)],         # shoulder
    lines=[(tuple(_hd([(0.88, 1.247)])[0]), tuple(_hd([(1.16, 1.268)])[0]), 0.0032),
           (tuple(_hd([(0.845, 1.262)])[0]), tuple(_hd([(0.88, 1.247)])[0]), 0.0028)],   # closed mouth
    eyes=[_hd([(0.87, 1.315, 0.015)])[0]])


LION_SPEC = dict(    # striding lion of the Processional Way, mouth open, mane in moulded locks
    # r7 (nature minor): S-tail raised over the hindquarters ending in a forward-curled tuft (was hanging),
    # mane locks 0.03 proud (was 0.009), open roaring jaw (dark mouth wedge between the lip chains)
    groups=[
        dict(body=True, mat=0, chains=[
            [(-0.95, 1.04, 0.026), (-1.05, 0.95, 0.03), (-1.0, 0.8, 0.035), (-0.88, 0.7, 0.045), (-0.72, 0.66, 0.19), (-0.2, 0.68, 0.16), (0.42, 0.70, 0.22)],
            [(0.42, 0.70, 0.22), (0.55, 0.52, 0.19)]]),
        dict(mat=1, ride=True, texture=(0.055, 0.05, 0.03), chains=[
            [(0.30, 0.76, 0.18), (0.58, 0.86, 0.25), (0.76, 0.94, 0.19)], [(0.58, 0.84, 0.22), (0.58, 0.52, 0.15)],
            [(0.6, 0.86, 0.2), (0.8, 0.72, 0.15)]]),
        dict(mat=0, ride=True, lift=0.02, chains=[[(0.86, 0.88, 0.13), (0.98, 0.88, 0.12), (1.14, 0.84, 0.08)],
                                                  [(0.98, 0.80, 0.07), (1.12, 0.72, 0.05)], [(0.88, 0.98, 0.05), (0.86, 1.05, 0.035)]],
             creases=[((1.0, 0.79), (1.16, 0.79), 0.03, 0.022)]),
        dict(mat=1, chains=[[(-0.95, 1.04, 0.04), (-0.86, 1.07, 0.055)]]),
        dict(mat=0, layer=0.7, chains=[[(-0.72, 0.6, 0.13), (-0.82, 0.5, 0.12), (-0.98, 0.3, 0.07), (-1.0, 0.07, 0.055), (-0.88, 0.04, 0.05)]]),
        dict(mat=0, layer=0.7, chains=[[(0.5, 0.55, 0.1), (0.55, 0.45, 0.1), (0.64, 0.24, 0.07), (0.76, 0.07, 0.055), (0.88, 0.04, 0.05)]]),
        dict(mat=0, ride=True, leg=True, chains=[[(-0.62, 0.62, 0.13), (-0.6, 0.5, 0.13), (-0.55, 0.3, 0.07), (-0.5, 0.07, 0.055), (-0.37, 0.04, 0.05)]]),
        dict(mat=0, ride=True, leg=True, chains=[[(0.38, 0.6, 0.1), (0.36, 0.45, 0.1), (0.33, 0.24, 0.07), (0.3, 0.07, 0.055), (0.42, 0.04, 0.05)]]),
    ],
    bumps=[(0.42, 0.7, 0.14, 0.012), (-0.65, 0.68, 0.15, 0.014)],
    creases=[((0.35, 0.55), (-0.55, 0.53), 0.006, 0.015)],
    lines=[((1.0, 0.79), (1.16, 0.805), 0.009), ((1.0, 0.788), (1.13, 0.755), 0.009), ((1.04, 0.786), (1.14, 0.78), 0.014)],
    eyes=[(0.97, 0.92, 0.014)])

_BULL_LEG_Z = 0.6       # r6: legs 15 % shorter below this height, everything above lowered to match


def _bz(z):
    return z * 0.85 if z < _BULL_LEG_Z else z - 0.15 * _BULL_LEG_Z


def _bull_xf(spec, leg_groups):
    """r6 BULL_SPEC proportions: legs 15 % shorter (z below _BULL_LEG_Z x0.85, the body lowered by the
    same 0.09) and leg radii x1.2 for the groups in leg_groups."""
    out = dict(spec)
    gs = []
    for i, g in enumerate(spec['groups']):
        rk = 1.2 if i in leg_groups else 1.0
        g2 = dict(g, chains=[[(x, _bz(z), r * (rk if z < _BULL_LEG_Z else 1.0)) for (x, z, r) in ch] for ch in g['chains']])
        if 'bumps' in g:
            g2['bumps'] = [(x, _bz(z), sg, a) for (x, z, sg, a) in g['bumps']]
        gs.append(g2)
    out['groups'] = gs
    out['bumps'] = [(x, _bz(z), sg, a) for (x, z, sg, a) in spec['bumps']]
    out['creases'] = [((ax, _bz(az)), (bx, _bz(bz)), d, w) for ((ax, az), (bx, bz), d, w) in spec['creases']]
    out['eyes'] = [(x, _bz(z), r) for (x, z, r) in spec['eyes']]
    return out


BULL_SPEC = _bull_xf(dict(    # striding aurochs (rimu): yellow-brown body, blue-green horn, hair tufts and hooves
    # r6: head carried level (poll at the back line, face sloping ~35 deg), neck and shoulder 1.3x deeper,
    # horn 1.6x longer and thicker, legs 15 % shorter and 20 % thicker (via _bull_xf)
    groups=[
        dict(body=True, mat=0, chains=[
            [(-0.66, 0.80, 0.22), (-0.30, 0.82, 0.215), (0.05, 0.80, 0.25), (0.38, 0.82, 0.31), (0.60, 0.90, 0.26),
             (0.76, 0.93, 0.18), (0.88, 0.95, 0.125), (0.97, 0.91, 0.105), (1.06, 0.85, 0.09), (1.14, 0.78, 0.078),
             (1.17, 0.75, 0.074)],
            [(0.38, 0.86, 0.28), (0.28, 1.02, 0.17)],                    # shoulder hump
            [(0.38, 0.78, 0.30), (0.52, 0.60, 0.22)],                    # brisket
            [(0.56, 0.64, 0.09), (0.72, 0.68, 0.07), (0.84, 0.74, 0.045)],  # dewlap
            [(-0.82, 0.92, 0.03), (-0.92, 0.80, 0.028), (-0.97, 0.55, 0.026), (-0.98, 0.36, 0.025)]]),   # tail
        dict(mat=0, ride=True, chains=[[(0.86, 1.02, 0.035), (0.78, 1.06, 0.03), (0.74, 1.07, 0.02)]]),     # ear
        # horn: one horn in profile, rising from the poll and curving forward (1.6x r5)
        dict(mat=1, ride=True, lift=0.006, chains=[[(0.90, 1.0, 0.05), (0.948, 1.16, 0.052), (1.044, 1.288, 0.042),
                                                    (1.172, 1.352, 0.029), (1.30, 1.336, 0.018), (1.364, 1.288, 0.01)]]),
        dict(mat=1, texture=(0.03, 0.03, 0.007), chains=[[(-0.98, 0.37, 0.04), (-0.99, 0.25, 0.06), (-0.98, 0.18, 0.04)]]),  # tail tuft
        dict(mat=1, ride=True, chains=[                                   # blue-green hair: wavy locks hanging
            # from the dewlap and the belly (as on the glazed aurochs of the gate)
            [(0.56, 0.62, 0.022), (0.548, 0.56, 0.0176), (0.564, 0.51, 0.0077)],
            [(0.62, 0.63, 0.022), (0.608, 0.57, 0.0176), (0.624, 0.52, 0.0077)],
            [(0.68, 0.645, 0.022), (0.668, 0.585, 0.0176), (0.684, 0.535, 0.0077)],
            [(0.74, 0.66, 0.022), (0.728, 0.60, 0.0176), (0.744, 0.55, 0.0077)],
            [(0.8, 0.68, 0.022), (0.788, 0.62, 0.0176), (0.804, 0.57, 0.0077)],
            [(0.86, 0.70, 0.022), (0.848, 0.64, 0.0176), (0.864, 0.59, 0.0077)],
            [(-0.16, 0.61, 0.02), (-0.172, 0.563, 0.016), (-0.156, 0.525, 0.007)],
            [(-0.09, 0.607, 0.02), (-0.102, 0.56, 0.016), (-0.086, 0.522, 0.007)],
            [(-0.02, 0.603, 0.02), (-0.032, 0.557, 0.016), (-0.016, 0.518, 0.007)],
            [(0.05, 0.598, 0.02), (0.038, 0.551, 0.016), (0.054, 0.513, 0.007)],
            [(0.12, 0.58, 0.02), (0.108, 0.533, 0.016), (0.124, 0.495, 0.007)],
            [(0.19, 0.555, 0.02), (0.178, 0.508, 0.016), (0.194, 0.47, 0.007)],
            [(0.26, 0.53, 0.02), (0.248, 0.483, 0.016), (0.264, 0.445, 0.007)],
        ]),
        dict(mat=1, ride=True, chains=[                                   # curled locks along the nape and hump
            [(0.30, 1.09, 0.03), (0.27, 1.14, 0.024), (0.29, 1.18, 0.012)],
            [(0.40, 1.09, 0.03), (0.37, 1.14, 0.024), (0.39, 1.18, 0.012)],
            [(0.50, 1.08, 0.028), (0.47, 1.13, 0.022), (0.49, 1.165, 0.011)],
            [(0.60, 1.07, 0.026), (0.575, 1.115, 0.02), (0.595, 1.15, 0.01)],
            [(0.70, 1.05, 0.024), (0.68, 1.09, 0.018), (0.70, 1.12, 0.009)]]),
        dict(mat=0, layer=0.7, chains=[[(0.30, 0.58, 0.10), (0.27, 0.40, 0.07), (0.22, 0.26, 0.05), (0.19, 0.14, 0.043),
                                        (0.18, 0.10, 0.04)]], bumps=[(0.28, 0.44, 0.04, 0.008)]),          # far foreleg (back)
        dict(mat=0, layer=0.7, chains=[[(-0.70, 0.62, 0.13), (-0.74, 0.45, 0.085), (-0.83, 0.30, 0.055), (-0.80, 0.15, 0.044),
                                        (-0.78, 0.10, 0.04)]]),                                             # far hind leg
        dict(mat=1, layer=0.7, chains=[[(0.18, 0.09, 0.047), (0.17, 0.03, 0.055)], [(-0.78, 0.09, 0.047), (-0.77, 0.03, 0.055)]]),
        dict(mat=0, ride=True, leg=True, chains=[[(0.40, 0.60, 0.12), (0.44, 0.42, 0.08), (0.46, 0.27, 0.055), (0.47, 0.14, 0.045),
                                                  (0.48, 0.10, 0.04)]], bumps=[(0.43, 0.46, 0.045, 0.012)]),  # near foreleg
        dict(mat=0, ride=True, leg=True, chains=[[(-0.55, 0.66, 0.16), (-0.48, 0.45, 0.10), (-0.55, 0.30, 0.06), (-0.53, 0.15, 0.045),
                                                  (-0.52, 0.10, 0.04)]], bumps=[(-0.52, 0.56, 0.07, 0.012)]),  # near hind leg
        dict(mat=1, chains=[[(0.48, 0.09, 0.05), (0.50, 0.03, 0.058)], [(-0.52, 0.09, 0.05), (-0.51, 0.03, 0.058)]]),   # hooves
    ],
    bumps=[(0.40, 0.86, 0.15, 0.034), (-0.60, 0.82, 0.13, 0.032), (0.62, 0.94, 0.11, 0.02), (1.15, 0.78, 0.03, 0.008),
           (0.95, 0.96, 0.05, 0.01), (-0.15, 0.80, 0.14, -0.01), (0.47, 0.64, 0.08, 0.014)],
    creases=[((0.36, 0.56), (-0.50, 0.62), 0.005, 0.014), ((1.08, 0.77), (1.18, 0.74), 0.008, 0.006),   # mouth
             ((0.22, 0.97), (0.30, 0.68), 0.004, 0.014), ((0.90, 0.86), (1.08, 0.80), 0.007, 0.01)],   # jaw line
    eyes=[(0.95, 0.955, 0.018)]), leg_groups=(6, 7, 8, 9, 10, 11))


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


def arched_block(name, x0, x1, y0, y1, h, arch_w, crown, mat, coll=None, pass_mat=None):
    """Solid block with an arched passage cut along Y (centred at x=0); pass_mat for the passage faces."""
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
    if pass_mat is not None:
        ob.data.materials.append(pass_mat)
        for pl in ob.data.polygons:
            c = pl.center + ob.location
            if abs(c.x) < arch_w / 2 + 0.05 and c.z < crown + 0.05 and abs(pl.normal.y) < 0.5 and y0 + 0.01 < c.y < y1 - 0.01:
                pl.material_index = 1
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

SKINS = ['#A8774F', '#946543', '#B6875E', '#8C6142']     # r4: +~0.1 value, faces no longer black masses
DYES = ['#E8DCC0', '#9A3B2E', '#3A4E7A', '#B98A3E', '#E8DCC0']


def cyl(name, r, h, loc, mat, segs=10, rot=(0, 0, 0), r2=None, coll=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h, cap_ends=True,
                          matrix=Matrix.Translation((0, 0, h / 2)))
    ob = W.bm_to_obj(name, bm, mat, coll, smooth=True)
    ob.location = loc; ob.rotation_euler = rot
    return ob


def _move_to(o, coll):
    if coll is None or coll in o.users_collection:
        return
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)


def shaft(name, r, z0, z1, mat, segs=8, r_top=None):
    """Vertical rod whose origin is the grip point (z0 < 0 < z1)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=segs, radius1=r, radius2=r if r_top is None else r_top, depth=z1 - z0, cap_ends=True,
                          matrix=Matrix.Translation((0, 0, (z0 + z1) / 2)))
    return W.bm_to_obj(name, bm, mat, smooth=True)


def dish_shield(name, r, mat, rim_mat=None, depth=0.09):
    """Shallow convex round shield (boss facing -Y = forward); origin at the grip."""
    prof = [(0.0, depth), (r * 0.3, depth * 0.9), (r * 0.7, depth * 0.45), (r, 0.0), (r * 1.02, -0.012), (0.0, -0.01)]
    o = W.lathe(name, prof, segs=28, mat=mat)
    o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
    o.data.transform(Matrix.Translation((0, -0.05, 0)))
    if rim_mat is not None:
        o.data.materials.append(rim_mat)
    return o


def ring_torus(name, R, r, mat, segs=20):
    prof = [(R + r * math.cos(2 * math.pi * k / 10), r * math.sin(2 * math.pi * k / 10)) for k in range(11)]
    return W.lathe(name, prof, segs=segs, mat=mat)


def quiver(name, p, s, mats, coll):
    """r5: leather quiver slung diagonally across the back (r6: top over the right shoulder, -X), six fletched
    arrow ends standing out of its mouth, and a carrying strap from the right shoulder across the chest to
    the left hip. Parented to the waist pivot so it follows a lean."""
    wa = W.waist(p) or p
    q = bpy.data.objects.new(name + '_qvR', None); W.link(q, coll)
    q.parent = wa
    w0 = wa.location if wa is not p else Vector((0, 0, 0))      # waist pivot: root-local, unrotated
    # r6: the toolkit figure's RIGHT side is -X (front = -Y; the 'L' limbs sit at x < 0 and are the
    # figure's right, so the spear in 'L' is in the right hand). r5 put the quiver top at +X, over the
    # LEFT shoulder; a right-handed archer draws over the right shoulder, so it is mirrored to -X.
    q.location = Vector((-0.035 * s, 0.155 * s, 1.08 * s)) - w0
    q.rotation_euler = (math.radians(-10), math.radians(-20), 0)
    parts = [cyl(name + '_qv', 0.052 * s, 0.6 * s, (0, 0, -0.30 * s), mats['leather'], 10, r2=0.046 * s, coll=coll),
             cyl(name + '_qvb', 0.056 * s, 0.03 * s, (0, 0, 0.27 * s), mats['leather_d'], 10, coll=coll),
             cyl(name + '_qvc', 0.05 * s, 0.025 * s, (0, 0, -0.31 * s), mats['leather_d'], 10, coll=coll)]
    for k in range(6):          # arrow ends: shaft + two fletching vanes
        a = 2 * math.pi * k / 6 + 0.3
        ox, oy = 0.026 * s * math.cos(a), 0.026 * s * math.sin(a)
        parts.append(cyl(name + '_ar%d' % k, 0.005, 0.16 * s, (ox, oy, 0.25 * s), mats['wood'], 5, coll=coll))
        for v in (0, 1):
            fb = W.box(name + '_fl%d%d' % (k, v), (0.01, 0.002, 0.06), (ox, oy, 0.37 * s), mats['fletch'],
                       rot=(0, 0, a + v * math.pi / 2))
            _move_to(fb, coll); parts.append(fb)
    for o in parts:
        o.parent = q
    # strap: right shoulder (-X) over the chest to the left hip (+X) (front = -Y): it ties the quiver's top
    # at the right shoulder and its foot at the left hip round the torso
    st = W.box(name + '_qvs', (0.034 * s, 0.007 * s, 0.50 * s), (0.005 * s, -0.112 * s, 1.18 * s), mats['leather_d'],
               rot=(0, math.radians(-30), 0))
    _move_to(st, coll)
    st.parent = wa
    st.location = st.location - w0
    return q


def _open_nape(name, s):
    """r6 (people minor): under the conical helmet the toolkit's two rows of nape curls (9 + 8 overlapping
    ellipsoids) read as a solid black ring round the neck. Drop the lower row (skin shows below the
    curls) and shrink the upper-row curls to 0.62x about their own centres, so they separate into single
    curls with small gaps. The hair mesh's islands: the back mass plus the curls (equal vertex counts)."""
    hob = bpy.data.objects.get(name + '_hair')
    if hob is None or hob.type != 'MESH':
        return
    bm = bmesh.new(); bm.from_mesh(hob.data)
    bm.verts.ensure_lookup_table()
    seen, isl = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack, grp = [v], []
        seen.add(v.index)
        while stack:
            u = stack.pop(); grp.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen:
                    seen.add(w.index); stack.append(w)
        isl.append(grp)
    if len(isl) < 17:
        bm.free(); return
    big = max(isl, key=len)
    curls = [g for g in isl if g is not big]
    cz = lambda g: sum(u.co.z for u in g) / len(g)
    curls.sort(key=cz)
    # r7 (people minor, 6/0018): the shrunken upper row still merged into one dark collar at guard
    # distance -> both rows go; skin shows between the helmet rim and the robe
    bmesh.ops.delete(bm, geom=[u for g in curls[:17] for u in g], context='VERTS')
    # ...and the dark collar was really the trimmed back mass, which hangs wholly below the helmet rim
    # (z 1.38-1.54 against a rim at 1.56 for a 1.7 m man). Squash it into a short fringe just under the
    # rim, 0.015*s deep, with its top tucked into the helmet: skin shows from there down to the robe.
    hg = bpy.data.objects.get(name + '_hg')
    if hg is not None and hg.type == 'MESH':
        rim = min((hg.matrix_world @ v.co).z for v in hg.data.vertices)
        mw, mi = hob.matrix_world, hob.matrix_world.inverted()
        bm.verts.ensure_lookup_table()
        W_ = [mw @ v.co for v in bm.verts]
        if W_:
            z0, z1 = min(w.z for w in W_), max(w.z for w in W_)
            t0, t1 = rim - 0.015 * s, rim + 0.01 * s
            for v, w in zip(bm.verts, W_):
                f = (w.z - z0) / max(z1 - z0, 1e-6)
                v.co = mi @ Vector((w.x, w.y, t0 + f * (t1 - t0)))
    bm.to_mesh(hob.data); bm.free()
    hob.data.update()


def figure(name, role, mats, mc, coll, seed=0, height=None, pose=None):
    """Neo-Babylonian figures from the toolkit: fringed 'babylonian' robe + shawl, curled hair and square
    beard; soldiers with pointed helmet, spear in the right hand and a shallow dish shield on the left arm."""
    rnd = random.Random(seed)
    h = height or rnd.uniform(1.63, 1.76)
    s = h / 1.7
    skin = rnd.choice(SKINS)
    held = []    # (prop, side, pose, offset)
    common = dict(mats_cache=mc, collection=coll, seed=seed, sandals=True, hair='#2E2018')
    if role == 'soldier':
        # r5: the toolkit's conical bronze helmet (Assyrian / Neo-Babylonian type) sits ON the hair, which
        # is trimmed to its nape curls (the scene's own cone was swallowed by the curled hair mass)
        p = W.make_person(name, h, skin=skin, garment='tunic', cloth=rnd.choice(['#9A3B2E', '#B98A3E', '#E8DCC0']),
                          headgear='helmet', helmet_style='conical', beard=True, hair_style='curled_babylonian',
                          belt_color='#3A2A1A', **common)
        # r6 (people minor): the toolkit helmet (r 0.118*s) read as a large bell on the marching column;
        # narrow it to r 0.108*s about its own axis (it still covers the trimmed hair mass, r <= 0.105*s)
        hg = bpy.data.objects.get(name + '_hg')
        if hg is not None and hg.type == 'MESH':
            vs = hg.data.vertices
            cx = 0.5 * (min(v.co.x for v in vs) + max(v.co.x for v in vs))
            cy = 0.5 * (min(v.co.y for v in vs) + max(v.co.y for v in vs))
            for v in vs:
                v.co.x = cx + (v.co.x - cx) * (0.108 / 0.118)
                v.co.y = cy + (v.co.y - cy) * (0.108 / 0.118)
        _open_nape(name, s)
        quiver(name, p, s, mats, coll)
        sp = shaft(name + '_sp', 0.016, -1.15, 1.25, mats['wood'])
        tip = cyl(name + '_spt', 0.03, 0.22, (0, 0, 1.25), mats['bronze'], 6, r2=0.002, coll=coll); tip.parent = sp
        held.append((sp, 'L', 'front', (0, 0, 0)))
        # round shield (shallow dish) on the left forearm, held forward ('front' pose) with the grip in the
        # hand and the boss turned outward ~30 deg from the side toward the front. r5: it was hung at the
        # side of a hanging arm, 7 cm out, and read as a disc floating beside the man
        sh = dish_shield(name + '_sh', 0.38, mats['wicker'] if seed % 3 else mats['bronze'], depth=0.07)
        sh.data.transform(Matrix.Rotation(math.radians(60), 4, 'Z'))
        held.append((sh, 'R', 'front', (0.0, 0.0, 0.0)))
    elif role == 'priest':
        p = W.make_person(name, h, skin=skin, garment='robe', cloth='#F2EDE0', hair_style='shaved', beard=False,
                          belt_color='#E8DCC0', **common)
    elif role in ('drummer', 'lyre', 'piper', 'bearer'):
        p = W.make_person(name, h, skin=skin, garment='babylonian', cloth=rnd.choice(['#E8DCC0', '#9A3B2E', '#3A4E7A']),
                          shawl_color=rnd.choice(['#B98A3E', '#E8DCC0', '#9A3B2E']), fringe_color='#C79A3A',
                          headgear='fillet', headgear_color='#9A3B2E', belt_color='#3A2A1A', **common)
        if role == 'drummer':       # frame drum (adapu)
            dr = cyl(name + '_dr', 0.24, 0.07, (0, 0, -0.035), mats['wood'], 18, rot=(math.radians(90), 0, 0))
            held.append((dr, 'R', 'front', (0.12, -0.12, 0.05)))
        elif role == 'lyre':        # lyre: sound box with two arms and a yoke
            lb = W.box(name + '_lyb', (0.3, 0.08, 0.22), (0, 0, 0), mats['wood'])
            for xx in (-0.12, 0.12):
                a_ = W.box(name + '_lya', (0.03, 0.03, 0.5), (xx * 1.1, 0, 0.32), mats['wood'], rot=(0, -xx * 1.2, 0)); a_.parent = lb
            y_ = W.box(name + '_lyy', (0.42, 0.03, 0.03), (0, 0, 0.56), mats['wood']); y_.parent = lb
            held.append((lb, 'R', 'front', (0.1, -0.1, 0.0)))
        elif role == 'piper':       # double pipes: one pipe in each hand, splayed in a V up to the mouth
            for sd, sy in (('L', 1), ('R', -1)):
                pp = shaft(name + '_pp' + sd, 0.012, -0.03, 0.40, mats['wood'], r_top=0.008)
                pp.rotation_euler = (math.radians(-38), math.radians(16 * sy), 0)
                held.append((pp, sd, 'front', (0.04 * sy, 0.0, 0.0)))
        elif role == 'bearer':      # standard on a pole
            # r7 (cinema minor, shot 3 end): pole 0.6 m shorter (disc 1.55 m above the hand, was 2.15), so
            # the gold disc no longer touches the top edge of the shot-3 frame
            st = shaft(name + '_st', 0.024, -1.1, 1.5, mats['wood'])
            sd = cyl(name + '_sd', 0.2, 0.04, (0, 0, 1.55), mats['gold'], 16, rot=(math.radians(90), 0, 0)); sd.parent = st
            held.append((st, 'L', 'front', (0, 0, 0)))
    elif role in ('commoner', 'commoner_w'):
        # most townspeople: plain undyed wool or linen robe / tunic, no fringed shawl
        undyed = ['#E6DCC6', '#D8CCB0', '#C9B898', '#B39C7A', '#9A8366', '#EFE8D8', '#8A7258']
        if role == 'commoner_w':
            p = W.make_person(name, h * 0.95, skin=skin, garment='robe', cloth=rnd.choice(undyed), female=True,
                              head_shawl=rnd.choice(undyed), belt_color=rnd.choice(['#6A5640', '#8A7258']), pose=pose, **common)
        else:
            p = W.make_person(name, h, skin=skin, garment=rnd.choice(['robe', 'tunic', 'robe']), cloth=rnd.choice(undyed),
                              hair_style='curled_babylonian', beard=True, belt_color=rnd.choice(['#5A4630', '#7A6448']),
                              pose=pose, **common)
    elif role == 'elite':
        p = W.make_person(name, h, skin=skin, garment='babylonian', cloth=rnd.choice(['#9A3B2E', '#3A4E7A', '#E8DCC0']),
                          shawl_color=rnd.choice(['#B98A3E', '#9A3B2E', '#E8DCC0']), fringe_color='#C79A3A',
                          headgear='fillet', headgear_color='#C79A3A', belt_color='#B98A3E', pose=pose, **common)
    elif role == 'king':
        p = W.make_person(name, 1.78, skin='#9A6A48', garment='babylonian', cloth='#EDE4CC', shawl_color='#9A3B2E',
                          fringe_color='#D9AE52', belt_color='#D9AE52', headgear='babylonian_king', headgear_color='#EDE4CC',
                          **common)
        sc_ = shaft(name + '_staff', 0.02, -1.0, 0.75, mats['gold'])
        held.append((sc_, 'L', 'front', (0, 0, 0)))
    elif role == 'woman':
        p = W.make_person(name, h * 0.95, skin=skin, garment='babylonian', cloth=rnd.choice(DYES),
                          shawl_color=rnd.choice(DYES), fringe_color='#C79A3A', female=True,
                          head_shawl=rnd.choice(['#E8DCC0', '#9A3B2E', '#3A4E7A', '#B98A3E']), pose=pose, **common)
    else:   # citizen
        p = W.make_person(name, h, skin=skin, garment='babylonian', cloth=rnd.choice(DYES), shawl_color=rnd.choice(DYES),
                          fringe_color=rnd.choice(['#C79A3A', '#D8CCAE']), belt_color='#3A2A1A', pose=pose, **common)
    for (pr, side, ps, off) in held:
        for c in [pr] + list(pr.children_recursive):
            _move_to(c, coll)
        W.hold(pr, p, side=side, pose=ps, offset=off)
    return p


def marduk_statue(name, M, mc, coll):
    """Cult statue of Marduk: gilded body, deep-blue robe studded with gold rosettes, horned tiara
    (stacked horn rings), rod-and-ring in the hand."""
    st = W.make_person(name, 1.65, skin='#D9AE52', garment='babylonian', cloth='#22357A', shawl_color='#22357A',
                       fringe_color='#D9AE52', belt_color='#D9AE52', beard=True, hair='#1A1A40', mats_cache=mc,
                       collection=coll, seed=77, pose='arm_forward')
    for ch in st.children_recursive:
        if ch.type == 'MESH':
            for i, m in enumerate(ch.data.materials):
                if m is not None and m.name.startswith('skin_'):
                    ch.data.materials[i] = M['gold']
    s = 1.65 / 1.7
    parts = []
    for k in range(3):     # horned tiara: three stacked pairs of horns as rings, feather-crowned top
        r_ = ring_torus(name + '_horn%d' % k, 0.1 - k * 0.006, 0.014, M['gold']); r_.location = (0, 0.01, (1.67 + k * 0.065) * s)
        parts.append(r_)
    cap = cyl(name + '_tiara', 0.1, 0.24, (0, 0.01, 1.64 * s), M['glaze'], 16, r2=0.092); parts.append(cap)
    top = cyl(name + '_tt', 0.1, 0.03, (0, 0.01, 1.88 * s), M['gold'], 16); parts.append(top)
    rnd = random.Random(7)
    for k in range(30):    # gold rosettes sewn on the robe (Neo-Babylonian ritual garments)
        zz = rnd.uniform(0.35, 1.3) * s; a = rnd.uniform(0, 2 * math.pi)
        rr = (0.215 if zz < 0.95 * s else 0.19) * s
        d = cyl(name + '_ros', 0.022, 0.01, (rr * math.cos(a), rr * math.sin(a), zz), M['gold'], 8,
                rot=(0, math.radians(90), a))
        parts.append(d)
    for o in parts:
        _move_to(o, coll)
        o.parent = st
    rod = shaft(name + '_rod', 0.012, -0.05, 0.35, M['gold']); _move_to(rod, coll)
    ring = ring_torus(name + '_ring', 0.07, 0.01, M['gold']); ring.rotation_euler = (math.radians(90), 0, 0)
    ring.location = (0, 0, 0.4); ring.parent = rod; _move_to(ring, coll)
    W.hold(rod, st, side='L', pose='front')
    return st


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------

def build(quality):
    _T0 = time.time()
    W.reset(seed=8)
    W.sky(elev=SUN_ELEV, azim=SUN_AZ, sky_strength=0.12, sun_strength=4.6, aerosol=2.2, air=1.1,
          ground_color='#B8A07A', sun_kelvin=4700)
    W.set_fog(dist=4200, color='#D9CDB4', strength=1.0, maxf=0.6, start=150)
    # Two frames: the city grid is true N-S (world); the gate complex and the walled Processional
    # Way are built in gate-local coordinates and parented to GateRoot, turned GATE_DEG clockwise.
    gate_root = bpy.data.objects.new('GateRoot', None); W.link(gate_root)
    gate_root.rotation_euler = (0, 0, -_g)
    M = build_mats(ref=gate_root)
    GATE = []

    def mark():
        return set(bpy.data.objects)

    def to_gate(before):
        GATE.extend(o for o in bpy.data.objects if o not in before)
    arch = W.coll('Architecture'); rel = W.coll('Reliefs'); veg = W.coll('Vegetation'); ppl = W.coll('People')
    rnd = random.Random(8)

    print('BUILD08 %6.1fs  terrain & water' % (time.time() - _T0), flush=True)
    # ---------------- terrain & water ----------------
    add_irrigation(M['ground'])
    W.terrain('Terrain', height_fn, half_extent=14000, n=620, center=(400, -600), mat=M['ground'], core=0.11, power=2.6)
    W.water_plane('Water', 30000, WATER_Z, M['water'], loc=(400, -600))

    print('BUILD08 %6.1fs  relief templates' % (time.time() - _T0), flush=True)
    # ---------------- relief templates ----------------
    # Processional Way lions: moulded glazed-brick reliefs like the gate animals (white / yellow mane,
    # yellow / red mane), with moulded mane locks and an open mouth
    lionA = W.hide_template(moulded_relief('LionReliefA', LION_SPEC, 1.0, (M['r_lionwhite'], M['r_mane_y'], M['r_line']), H=0.1, ew=0.012))
    lionB = W.hide_template(moulded_relief('LionReliefB', LION_SPEC, 1.0, (M['r_lionyellow'], M['r_mane_r'], M['r_line']), H=0.1, ew=0.012))
    # gate animals: moulded-brick reliefs (scale baked in so the cut joints are true brick size)
    bull = W.hide_template(moulded_relief('AurochsRelief', BULL_SPEC, 0.95, (M['r_bull'], M['r_bg'], M['r_line']),
                                          H=0.11, step_x=0.006, step_z=0.0055, ew=0.012))
    dragon = W.hide_template(moulded_relief('MushhushshuRelief', DRAGON_SPEC, 0.9, (M['r_cream'], M['r_ochre'], M['r_line']),
                                            H=0.11, step_x=0.0045, step_z=0.0042, ew=0.01))
    ros10 = W.hide_template(rosette_strip('Rosettes10', 10.0, M))
    ros4 = W.hide_template(rosette_strip('Rosettes4', 4.5, M))

    def relief(tpl, x, y, z, face, facing, sc=1.0, snap=False):
        """face: outward normal ('+Y','+X','-X'); facing: +1/-1 along the wall's tangent.
        snap (moulded +Y reliefs): base on an even course and x on a vertical joint of the wall bond."""
        a = {'+Y': 0.0, '+X': -math.pi / 2, '-X': math.pi / 2, '-Y': math.pi}[face]
        if snap and face in ('+Y', '-Y'):
            z = round(z / (2 * CH)) * 2 * CH
            sy = round(y * 2) / 2
            x = round((x + sy) / CW) * CW + JW / 2 - sy
        elif snap:     # +-X faces: the bond runs along y
            z = round(z / (2 * CH)) * 2 * CH
            sx = round(x * 2) / 2
            y = round((y + sx) / CW) * CW + JW / 2 - sx
        else:
            z = round(z / 0.088) * 0.088     # sit on a brick course
        n_ = {'+Y': (0, 1), '+X': (1, 0), '-X': (-1, 0), '-Y': (0, -1)}[face]
        x -= n_[0] * 0.016; y -= n_[1] * 0.016     # sink the relief so it stands ~5 cm proud
        return W.instance(tpl, (x, y, z), (0, 0, a), (sc * facing, sc, sc), rel)

    print('BUILD08 %6.1fs  forward Ishtar Gate (on the Nemetti-Enli' % (time.time() - _T0), flush=True)
    # ---------------- forward Ishtar Gate (on the Nemetti-Enlil line) ----------------
    m_gate = mark()
    FG_H, FG_TH = 12.8, 14.6
    fg = arched_block('ForwardGate', -7.2, 7.2, -3.0, 4.0, FG_H, 4.5, 10.0, M['glaze'], arch, pass_mat=M['glaze_pass'])
    for s in (-1, 1):
        bbox('FG_Tower', min(s * 7.0, s * 15.0), max(s * 7.0, s * 15.0), -3.0, 6.5, 0, FG_TH, M['glaze'], arch)
        W.merlons('FG_TM', 8.0, 'X', FG_TH, (s * 11.0, 6.2, 0), M['glaze'], h=1.3, w=0.62, gap=0.32, depth=0.6, collection=arch)
        W.merlons('FG_TMs', 9.5, 'Y', FG_TH, (s * 14.7, 1.75, 0), M['glaze'], h=1.3, w=0.62, gap=0.32, depth=0.6, collection=arch)
    W.merlons('FG_M', 14.0, 'X', FG_H, (0, 3.7, 0), M['glaze'], h=1.2, w=0.62, gap=0.32, depth=0.6, collection=arch)
    # registers of aurochs and dragons walking toward the passage
    gate_dragons = []
    regs = [1.25 + 1.45 * k for k in range(8)]
    for k, zb in enumerate(regs):
        tpl = bull if k % 2 == 0 else dragon
        for s in (-1, 1):
            facing = -s       # west side faces east (+X), east side faces west
            # central block between tower and arch
            if zb + 1.2 < 7.3:
                relief(tpl, s * 4.7, 4.0, zb, '+Y', facing, 1.0, snap=True)
            for xc in (9.0, 12.9):
                # r5: on the wall face itself (was 2 cm proud, which exposed the relief's sloping skirt:
                # the ochre halo round the thin tongue read as a 'duck bill')
                o = relief(tpl, s * xc, 6.5, zb, '+Y', facing, 1.0, snap=True)
                if tpl is dragon:
                    gate_dragons.append((o.location.x, o.location.y, o.location.z, facing, 1.0))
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

    print('BUILD08 %6.1fs  main (rear) Ishtar Gate on the Imgur-Enl' % (time.time() - _T0), flush=True)
    # ---------------- main (rear) Ishtar Gate on the Imgur-Enlil line ----------------
    MG_H, MG_TH = 22.8, 24.0
    arched_block('MainGate', -12.0, 12.0, -32.0, -9.0, MG_H, 5.0, 12.5, M['glaze'], arch, pass_mat=M['glaze_pass'])
    for s in (-1, 1):
        bbox('MG_Tower', min(s * 12.0, s * 22.0), max(s * 12.0, s * 22.0), -32.0, -7.5, 0, MG_TH, M['glaze'], arch)
        W.merlons('MG_TM', 10.0, 'X', MG_TH, (s * 17.0, -7.8, 0), M['glaze'], h=1.6, w=0.8, gap=0.4, depth=0.7, collection=arch)
        W.merlons('MG_TMs', 24.5, 'Y', MG_TH, (s * 21.65, -19.75, 0), M['glaze'], h=1.6, w=0.8, gap=0.4, depth=0.7, collection=arch)
    W.merlons('MG_M', 24.0, 'X', MG_H, (0, -9.3, 0), M['glaze'], h=1.5, w=0.8, gap=0.4, depth=0.7, collection=arch)
    W.merlons('MG_Ms', 24.0, 'X', MG_H, (0, -31.7, 0), M['glaze'], h=1.5, w=0.8, gap=0.4, depth=0.7, collection=arch)
    # eight registers up to ~16 m, a rosette band, then two top registers clear of the forward
    # gate's silhouette (seen from the approach it hides the main gate up to ~18.6 m)
    # 13 registers of alternating aurochs and dragons (as on the gate); the 1.45 m pitch leaves a
    # gap at ~18.5 m where the forward gate's silhouette crosses the main gate from the approach
    for k, zb in enumerate([1.25 + 1.45 * k for k in range(13)]):
        tpl, sc = (bull, 1.0) if k % 2 == 0 else (dragon, 1.0)
        for s in (-1, 1):
            xs = [14.0, 17.0, 20.0] + ([4.5, 7.5, 10.5] if zb + 1.3 < 9.5 or zb > 13.5 else [6.5, 10.0])
            if zb > 13.5:
                xs = [14.0, 17.0, 20.0, 1.5, 4.5, 7.5, 10.5]
            for xc in xs:
                yf = -7.5 if xc > 12 else -9.0
                relief(tpl, s * xc, yf, zb, '+Y', -s, sc, snap=True)
    for s in (-1, 1):
        for zz in (0.55, 20.6):
            W.instance(ros10, (s * 17.0, -7.48, zz), (0, 0, 0), (1, 1, 1), rel)
            W.instance(ros10, (s * 8.0, -8.98, zz), (0, 0, 0), (0.75, 1, 1), rel)
    W.instance(ros10, (0, -8.98, 20.6), (0, 0, 0), (0.42, 1, 1), rel)
    # inner (south) face of main gate: plain glaze with rosette band
    for s in (-1, 1):
        W.instance(ros10, (s * 8.5, -32.02, 0.55), (0, 0, math.pi), (0.75, 1, 1), rel)

    # cedar doors with bronze bands, standing open: each leaf swung back to about 8 deg off the
    # passage wall (hinged at its gate-side end), not pressed flat against the glaze
    for (yc, w, hgt, depth) in ((0.6, 2.2, 7.6, 2.2), (-20.0, 2.45, 9.8, 2.45)):
        for s in (-1, 1):
            dx = s * (w + 0.05 - 0.15)
            m_d = mark()
            bbox('Door', dx - 0.12, dx + 0.12, yc - depth / 2, yc + depth / 2, 0.12, hgt, M['cedar'], arch)
            fx = dx - 0.12 * s          # face of the leaf toward the passage
            for zz in np.linspace(0.7, hgt - 0.5, 7):
                bbox('DoorBand', fx - 0.035, fx + 0.035, yc - depth / 2, yc + depth / 2, zz - 0.14, zz + 0.14, M['bronze'], arch)
                for yy in np.linspace(yc - depth / 2 + 0.15, yc + depth / 2 - 0.15, 6):
                    W.box('DoorStud', (0.1, 0.07, 0.07), (fx - 0.06 * s, yy, zz), M['bronze'], arch, bevel=0.02)
            cyl('Pivot', 0.15, hgt + 0.2, (dx, yc + depth / 2 + 0.05 if s else 0, 0.0), M['bronze'], 10, coll=arch)
            piv = Vector((dx + 0.12 * s, yc + depth / 2 + 0.05, 0.0))
            R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-8.0 * s), 4, 'Z') @ Matrix.Translation(-piv)
            for o in set(bpy.data.objects) - m_d:
                o.matrix_basis = R @ o.matrix_basis

    to_gate(m_gate)
    print('BUILD08 %6.1fs  double wall circuit (city grid, world fr' % (time.time() - _T0), flush=True)
    # ---------------- double wall circuit (city grid, world frame) ----------------
    nem = make_bay('NemettiBay', 3.7, 11.0, 15.0, 8.0, 1.5, M['mud'], plinth=M['bitbrick'], reed=M['reedmat'])
    img = make_bay('ImgurBay', 6.5, 14.0, 18.0, 9.0, 1.2, M['mud'], plinth=M['bitbrick'], reed=M['reedmat'])
    quay = make_bay('RiverBay', 6.5, 12.0, 15.0, 8.0, 1.2, M['baked'], length=25.0)
    IMG_Y = -12.3
    # north side (skip the gate)
    # the circuit meets the (rotated) gate towers: Nemetti at x=+-15 and Imgur at +19/-22 both
    # start inside the tower footprints
    wall_run(nem, (15.0, 0), (CITY_E, 0), 0.0, arch)
    wall_run(nem, (-15.0, 0), (CITY_W, 0), 0.0, arch)
    wall_run(img, (19.0, IMG_Y), (CITY_E - 12.3, IMG_Y), 0.0, arch)
    wall_run(img, (-22.0, IMG_Y), (CITY_W, IMG_Y), 0.0, arch)
    # east side
    wall_run(nem, (CITY_E, 0), (CITY_E, CITY_S), -math.pi / 2, arch)
    wall_run(img, (CITY_E - 12.3, IMG_Y), (CITY_E - 12.3, CITY_S + 12.3), -math.pi / 2, arch)
    # south side, across the river to the west-bank corner
    wall_run(nem, (CITY_E, CITY_S), (CITY_W2, CITY_S), math.pi, arch, spacing=20.0,
             skip=lambda x, y: QUAY_W2 + 6 < x < CITY_W - 6)
    wall_run(img, (CITY_E - 12.3, CITY_S + 12.3), (CITY_W2 + 12.3, CITY_S + 12.3), math.pi, arch,
             skip=lambda x, y: QUAY_W2 + 6 < x < CITY_W - 6)
    # river front (baked brick in bitumen), both banks
    wall_run(quay, (CITY_W, IMG_Y), (CITY_W, CITY_S), math.pi / 2, arch, spacing=25.0)
    wall_run(quay, (QUAY_W2, IMG_Y), (QUAY_W2, CITY_S), -math.pi / 2, arch, spacing=25.0)
    # the west-bank quarter (the 'new city'): north and west sides of the double wall
    wall_run(nem, (QUAY_W2, 0), (CITY_W2, 0), 0.0, arch)
    wall_run(img, (QUAY_W2, IMG_Y), (CITY_W2 + 12.3, IMG_Y), 0.0, arch)
    wall_run(nem, (CITY_W2, 0), (CITY_W2, CITY_S), math.pi / 2, arch)
    wall_run(img, (CITY_W2 + 12.3, IMG_Y), (CITY_W2 + 12.3, CITY_S + 12.3), math.pi / 2, arch)
    # moat quay walls (baked brick in bitumen, 3.3 m)
    bbox('MoatQuay', 25.3, CITY_E + 20, MOAT_Y0 - 1.6, MOAT_Y0 + 1.7, -3.5, 0.4, M['baked'], arch)
    bbox('MoatQuay', CITY_W - 25, -20.3, MOAT_Y0 - 1.6, MOAT_Y0 + 1.7, -3.5, 0.4, M['baked'], arch)
    bbox('MoatQuay', CITY_W2 - 20, QUAY_W2 + 25, MOAT_Y0 - 1.6, MOAT_Y0 + 1.7, -3.5, 0.4, M['baked'], arch)
    bbox('MoatQuayE', CITY_E + 18.4, CITY_E + 21.7, CITY_S - 20, MOAT_Y0, -3.5, 0.4, M['baked'], arch)
    bbox('MoatQuayW', CITY_W2 - 21.7, CITY_W2 - 18.4, CITY_S - 20, MOAT_Y0, -3.5, 0.4, M['baked'], arch)

    print('BUILD08 %6.1fs  walled Processional Way north of the gat' % (time.time() - _T0), flush=True)
    # ---------------- walled Processional Way north of the gate (lions) ----------------
    PW_Y0, PW_Y1 = 24.0, 210.0
    m_pw = mark()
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
            if i == 0:     # r6 (cinema minor): the lion nearest the gate sat out of focus in the bottom-right
                continue   # corner of the shot-4 end frame (x 0.97, y 0.9); the row now starts 3.1 m further north
            yc = PW_Y0 + 4.0 + i * (PW_Y1 - PW_Y0 - 6.0) / 60.0
            tpl = lionA if i % 2 == 0 else lionB
            # local +X of the template must point to -Y (south)
            facing = 1 if s < 0 else -1
            relief(tpl, s * 10.0, yc, 1.25, face, facing, 1.0, snap=True)     # r5: flush with the wall face (was 2 cm proud)
        for k in range(19):
            yc = PW_Y0 + 5 + k * 10.0
            W.instance(ros10, (s * 10.0 - s * 0.02, yc, 0.6), (0, 0, {'+X': -math.pi / 2, '-X': math.pi / 2}[face]), (1, 1, 1), rel)
            W.instance(ros10, (s * 10.0 - s * 0.02, yc, 3.0), (0, 0, {'+X': -math.pi / 2, '-X': math.pi / 2}[face]), (1, 1, 1), rel)

    # paving: limestone slabs with breccia kerbs; through the gate (gate frame) ...
    bbox('Pave_N', -10.0, 10.0, -36.0, 420.0, -0.3, 0.12, M['paving'], arch)
    for s in (-1, 1):
        bbox('Kerb', min(s * 9.4, s * 10.0), max(s * 9.4, s * 10.0), -32.0, 420.0, -0.3, 0.16, M['breccia'], arch)
    to_gate(m_pw)
    # ... and on into the city, where the street follows the grid (world frame)
    bbox('Pave_S', -10.0, 10.0, -770.0, -30.0, -0.3, 0.115, M['paving'], arch)
    for s in (-1, 1):
        bbox('Kerb', min(s * 9.4, s * 10.0), max(s * 9.4, s * 10.0), -770.0, -36.0, -0.3, 0.155, M['breccia'], arch)

    print('BUILD08 %6.1fs  inside the city' % (time.time() - _T0), flush=True)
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
        if not (CITY_S + 30 < y < -35):
            return False
        if not (CITY_W + 25 < x < CITY_E - 30 or CITY_W2 + 30 < x < QUAY_W2 - 22):
            return False
        if abs(x) < 26 and y > -800:
            return False
        if -300 < x < 0 and y > -330:
            return False
        if 20 < x < 90 and y > -105:
            return False
        if -300 < x < 160 and -1200 < y < -730:
            return False
        if -160 < x < 20 and -1300 < y < -1180:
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
    for gx in np.arange(CITY_W2 + 32, CITY_E - 30, 24.0):
        for gy in np.arange(-45, CITY_S + 30, -22.0):
            x = gx + rnd.uniform(-3, 3); y = gy + rnd.uniform(-2, 2)
            if not in_city_free(x, y) or rnd.random() < 0.12:
                continue
            W.instance(rnd.choice(house_t), (x, y, 0), (0, 0, rnd.choice([0, math.pi / 2, math.pi])),
                       (rnd.uniform(0.85, 1.1), rnd.uniform(0.85, 1.1), rnd.uniform(0.85, 1.25)), hc)

    print('BUILD08 %6.1fs  Etemenanki & Esagila' % (time.time() - _T0), flush=True)
    # ---------------- Etemenanki & Esagila ----------------
    # r5: the shared toolkit ziggurat (same model as film 02): six stages 91.5 m base, the glazed temple
    # on top, deep buttresses on stage 0 and the southern triple stair built of 0.5 m step slabs, the
    # lateral flights running ALONG the south face. Stages are named Etemenanki0..5 (SUBJECTS).
    zx, zy = ZIG
    W.etemenanki(origin=(zx, zy), mats={'lower': M['baked'], 'upper': M['mud'], 'stair': M['baked'], 'shrine': M['glaze']},
                 buttresses='base', merlon_sides='N', collection=arch)
    # temenos wall
    TX = ZIG[0]
    for (a0, a1, b0, b1) in ((TX - 205, TX + 205, -755, -749), (TX - 205, TX + 205, -1171, -1165),
                             (TX - 205, TX - 199, -1171, -749), (TX + 199, TX + 205, -1171, -749)):
        if b0 == -755:
            for (c0, c1) in ((a0, -12), (12, a1)):
                bbox('Temenos', c0, c1, b0, b1, 0, 8.0, M['mud'], arch)
        else:
            bbox('Temenos', a0, a1, b0, b1, 0, 8.0, M['mud'], arch)
    for k in range(-9, 10):
        if abs(TX + k * 21.5) < 16:     # keep the street gate open
            continue
        bbox('TemenosTower', TX + k * 21.5 - 3, TX + k * 21.5 + 3, -749, -747.5, 0, 9.5, M['mud'], arch)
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

    print('BUILD08 %6.1fs  people' % (time.time() - _T0), flush=True)
    # r6 (build time): the people are built BEFORE the vegetation (bake_person / join remove objects, which
    # scans every object in the file; with ~30k plants present the 22 crowd bakes alone took ~2.5 min).
    # They draw from their own random stream, so the vegetation keeps its r5 placement.
    _rnd_veg = rnd
    rnd = random.Random(808)
    # r6 (build time): make_person / hold / bake_person evaluate the whole depsgraph (view_layer.update,
    # evaluated_depsgraph_get) once or more per figure; with ~10k vegetation and house objects in the view
    # layer that made this section ~12 of the ~15 build minutes. Exclude those collections from the view
    # layer while the figures are built and bring them back afterwards (no effect on the result).
    _lcs = [lc for lc in bpy.context.view_layer.layer_collection.children if lc.name in ('Vegetation', 'Houses')]
    for lc in _lcs:
        lc.exclude = True
    # ---------------- people ----------------
    mc = {}
    # baked crowd templates: Babylonian dress (fringed robe + shawl), curled hair, women in head-shawls
    # ~60 % commoners in undyed wool / linen; fringed, dyed garments for the better-off and the elite
    roles = [('commoner', None), ('commoner', None), ('commoner', 'adore_bab'), ('commoner', 'greet'),
             ('commoner_w', None), ('commoner_w', None), ('commoner_w', 'adore_bab'), ('commoner', 'arm_forward'),
             ('commoner', None), ('commoner_w', 'greet'), ('citizen', None), ('citizen', 'greet'), ('elite', None),
             ('elite', 'greet'), ('woman', None), ('woman', 'adore_bab'),
             # r6 (people: crowd variety): 6 more templates -- raised and pointing arms, a second plain
             # man and woman in undyed wool, an elite in adoration (16 -> 22 templates)
             ('commoner', 'raised'), ('commoner_w', 'point'), ('citizen', 'arm_forward'), ('commoner', None),
             ('commoner_w', None), ('elite', 'adore_bab')]
    tpl_people = []
    for i, (role, pose) in enumerate(roles):
        p = figure('Crowd%d' % i, role, M, mc, ppl, seed=500 + i, pose=pose)
        tpl_people.append(W.hide_template(W.bake_person(p, 'CrowdT%d' % i)))
    kid_t = [tpl_people[i] for i in (0, 1, 4, 5)]
    sold_t = [W.hide_template(W.bake_person(figure('GuardT%d' % i, 'soldier', M, mc, ppl, seed=600 + i), 'GuardB%d' % i)) for i in range(3)]

    def crowd_band(s, x0, x1, y0, y1, seed, z=0.12, face_bias=0.0, gap_p=0.1, thin_from=None):
        """Irregular crowd 2-4 deep between |x| x0..x1 on side s (s=-1 west/left), y0 < y1.
        Clumps and gaps come from a 1D noise along the street; +-40 deg yaw; ~12% children."""
        r_ = random.Random(seed)
        base = math.pi / 2 if s < 0 else -math.pi / 2
        y = y0
        while y < y1:
            dens = 0.5 + 0.5 * math.sin(y * 0.11 + seed) * math.sin(y * 0.037 + 2 * seed)
            gp = gap_p
            if thin_from is not None:     # thinner, gappier crowd with distance from the gate
                dist = abs(y - thin_from)
                gp = min(0.75, gap_p + 0.004 * dist)
                dens = max(0.0, dens - r_.uniform(0, min(0.8, dist / 250.0)))
                if s < 0 and dist > 60:       # r4: left bank thins faster, only 1-2 deep
                    gp = min(0.85, 2 * gp)
            if r_.random() < gp * (1.5 - dens):
                y += r_.uniform(1.5, 4.0)        # a gap
                continue
            n = 2 + int(round(2 * dens + r_.uniform(-0.5, 0.5)))
            if thin_from is not None and s < 0 and abs(y - thin_from) > 60:
                n = min(n, r_.choice([1, 2]))
            for k in range(max(1, min(4, n))):
                x = x0 + (x1 - x0) * (k + 0.5) / 4.0 + r_.uniform(-0.4, 0.4)
                x = min(max(x, x0), x1)
                yy = y + r_.uniform(-0.4, 0.4)
                yaw = base + face_bias * s + math.radians(r_.uniform(-40, 40))
                if r_.random() < 0.12 and k < 2:
                    W.instance(r_.choice(kid_t), (s * x, yy, z), (0, 0, yaw), r_.uniform(0.55, 0.65), ppl)
                else:
                    W.instance(r_.choice(tpl_people), (s * x, yy, z), (0, 0, yaw), r_.uniform(0.96, 1.04), ppl)
            y += r_.uniform(0.55, 0.85)

    # gate frame: crowds lining the walled street and the forecourt, guards on the gate and corridor
    m_ppl = mark()
    for s in (-1, 1):
        crowd_band(s, 6.4, 9.2, PW_Y0 + 6, PW_Y1 - 4, seed=31 + s)
        crowd_band(s, 9.0, 14.4, 7.5, PW_Y0 - 1.5, seed=41 + s, face_bias=-0.4)
    for s in (-1, 1):
        for k in range(4):
            W.instance(rnd.choice(sold_t), (s * (8.5 + k * 1.7), 5.2, FG_TH), (0, 0, math.pi), 1.0, ppl)
        for k in range(11):
            W.instance(rnd.choice(sold_t), (s * 11.6, PW_Y0 + 10 + k * 16, 13.0), (0, 0, math.pi / 2 * -s), 1.0, ppl)
        for k in range(3):   # spearmen flanking the forward gate's mouth
            # r7 (people minor, shot 6): 1.2 m off the facade (was 0.6 m, facing it); turned to face the
            # gate axis (side-on to the facade), angled ~17 deg outward toward the approach
            W.instance(rnd.choice(sold_t), (s * (3.5 + 0.9 * k), 5.2, 0.12), (0, 0, -s * (math.pi / 2 + 0.3)), 1.0, ppl)

    # the Akitu procession, leaving the city north through the gate (walking +Y, gate frame)
    SPEED = 0.7
    HEAD_Y = 95.0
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
            st = marduk_statue('Marduk', M, mc, ppl)
            st.location = (0, 0, 1.55)
            st_b = W.bake_person(st, 'MardukStatue')
            parts.append(st_b)
            for o in parts:
                o.parent = pal
            pal.location = (0, y - 1.6, 0.0); pal.keyframe_insert('location', frame=1)
            pal.location = (0, y - 1.6 + path_len, 0.0); pal.keyframe_insert('location', frame=1 + 15 * 24)
            W._linear_fcurves(pal)
            for s in (-1, 1):
                for t in (-2.6, -0.9, 0.9, 2.6):
                    p = figure('PalBearer%d' % k, 'priest', M, mc, ppl, seed=900 + k, height=1.72)
                    yy = y - 1.6 + t
                    W.walk(p, [(s * 0.95, yy, 0.12), (s * 0.95, yy + path_len, 0.12)], speed=SPEED, stride_deg=18, arm_deg=16)
                    W.hold(None, p, side='L' if s > 0 else 'R', pose='shoulder')
                    k += 1
            y -= 5.2
            continue
        for j, role in enumerate(row):
            x = (j - 1) * 2.4 + rnd.uniform(-0.15, 0.15)
            yy = y + rnd.uniform(-0.2, 0.2)
            p = figure('Proc%d' % k, role, M, mc, ppl, seed=700 + k)
            W.walk(p, [(x, yy, 0.12), (x, yy + path_len, 0.12)], speed=SPEED, stride_deg=20,
                   arm_deg=17)
            k += 1
        y -= 2.1

    # bounce fill inside the two gate passages (sunlit paving and court reflect into the vaults);
    # invisible to camera and to glossy rays, so the glazed passage walls do not mirror a light panel
    for (yc, ln, zz) in ((0.5, 7.5, 7.0), (-6.0, 6.0, 9.0), (-20.5, 23.0, 9.5)):
        ld = bpy.data.lights.new('PassageBounce', 'AREA'); ld.shape = 'RECTANGLE'
        ld.size = 3.6; ld.size_y = ln; ld.energy = 120.0 * ln; ld.color = W.blackbody_rgb(4300)
        lo = bpy.data.objects.new('PassageBounce', ld); W.link(lo, arch)
        lo.location = (0, yc, zz)
        lo.visible_camera = False; lo.visible_glossy = False

    # warm bounce from the sunlit paving in front of the gate: the north facade gets no direct sun,
    # but the cream limestone forecourt floor throws warm light up onto it. A large, low, warm area
    # light at ground level stands in for that bounce (hidden from camera and from glossy rays,
    # since the paving itself is already seen in the glaze reflections).
    bd = bpy.data.lights.new('PavingBounce', 'AREA'); bd.shape = 'RECTANGLE'
    bd.size = 26.0; bd.size_y = 9.0; bd.energy = 2600.0; bd.color = W.blackbody_rgb(3900)
    bounce = bpy.data.objects.new('PavingBounce', bd); W.link(bounce, arch)
    bounce.location = (0.0, 12.0, 0.35)
    bounce.rotation_euler = (Vector((0.0, 6.5, 7.0)) - bounce.location).to_track_quat('-Z', 'Y').to_euler()
    bounce.visible_camera = False; bounce.visible_glossy = False; bounce.visible_transmission = False

    # macro subject: a dragon on the west tower of the forward gate (2nd register)
    dg = gate_dragons[0]
    x0d, yfd, z0d = dg[0], dg[1], dg[2]
    # r6 anatomy: head centre at x 1.0 / z 1.12 of the spec (x 0.9 / z 1.01 at sc 0.9), horn tip at z 1.24
    head = (x0d + 0.90 * dg[3], yfd + 0.08, z0d + 1.01)
    mid = (x0d + 0.05 * dg[3], yfd, z0d + 0.64)
    # hidden proxy around the head and horn: the shot-5 SUBJECT for motion_check (not rendered)
    hp = W.box('MushhushshuHead', (0.62, 0.04, 0.30), (x0d + 0.855 * dg[3], yfd + 0.05, z0d + 1.10), None, arch)
    hp.hide_render = True; hp.visible_camera = False; hp.display_type = 'BOUNDS'
    to_gate(m_ppl)

    # onlookers along the street inside the city (world frame)
    for s in (-1, 1):
        crowd_band(s, 6.4, 9.2, -330.0, -40.0, seed=51 + s, gap_p=0.18, thin_from=-40.0)
    for kk in range(60):    # sentries along the outer wall walk
        x = rnd.choice([-1, 1]) * rnd.uniform(30, 1200)
        if not (CITY_W < x < CITY_E):
            continue
        W.instance(rnd.choice(sold_t), (x, rnd.uniform(-0.8, 0.8), 11.0), (0, 0, math.pi + rnd.uniform(-0.6, 0.6)), 1.0, ppl)

    # r6 (light minor, shot 2): the sunlit south face of the outer wall (y -1.85) bounces warm light across
    # the 7 m military road onto the shaded north face of the main wall (y -9.05), and the road and that
    # wall bounce some back into the tower shadows on the sunlit side. Two diffuse bounces leave the tower
    # shadows and the dark bitumen foot crushed (3.9 % < 8 at preview frame 18), so two camera- and
    # glossy-invisible 100 x 9 m warm panels stand in for those bounces. World frame (built after the
    # gate-local objects are collected). Shot 2 only (setup_for(fill_road=True)).
    road_fills = []
    for (yy, ang, e_) in ((-2.4, -90.0, ROAD_FILL_W), (-8.5, 90.0, 0.6 * ROAD_FILL_W)):
        rd = bpy.data.lights.new('RoadBounce', 'AREA'); rd.shape = 'RECTANGLE'
        rd.size = 100.0; rd.size_y = 9.0; rd.energy = e_; rd.color = W.blackbody_rgb(3600)
        rf = bpy.data.objects.new('RoadBounce', rd); W.link(rf, arch)
        rf.location = (110.0, yy, 5.0)
        rf.rotation_euler = (math.radians(ang), 0.0, 0.0)      # -90: emits along -Y; +90: along +Y
        rf.visible_camera = False; rf.visible_glossy = False; rf.visible_transmission = False
        rf.hide_render = True
        road_fills.append(rf)
    # military road between the walls: patrol, donkeys, guards. The chariot stands on the "road for
    # chariots" ON TOP of the wall (Herodotus 1.179): the outer (Nemetti-Enlil) wall top carries a
    # beaten-earth road deck inside its battlements between the towers, and the chariot stands in the
    # gap west of the 104.6 m tower, where the end of the shot-2 crane looks down past the tower
    horse = animal_body('horse', 'HorseT', (M['horse'],), relief=False)
    W.hide_template(horse)
    cx, cy, cz = 96.6, -0.9, 11.0
    for k in range(8):      # road deck in the tower gaps along the wall top
        x0 = 15.0 + 19.925 * (k + 1) - 6.0
        bbox('WallTopRoad', x0, x0 + 12.0, -1.85, 1.2, cz - 0.05, cz + 0.06, M['earth'], arch)
    for s in (-1, 1):
        W.instance(horse, (cx - 2.2, cy + s * 0.55, cz + 0.06), (0, 0, math.pi), 1.0, ppl)
    bbox('ChariotBox', cx + 0.2, cx + 1.3, cy - 0.65, cy + 0.65, cz + 0.75, cz + 1.75, M['wicker'], ppl)
    bbox('ChariotPole', cx - 3.6, cx + 0.3, cy - 0.05, cy + 0.05, cz + 1.0, cz + 1.1, M['wood'], ppl)
    bbox('Yoke', cx - 3.2, cx - 3.1, cy - 1.0, cy + 1.0, cz + 1.55, cz + 1.65, M['wood'], ppl)
    for s in (-1, 1):
        wb = bmesh.new()
        bmesh.ops.create_cone(wb, segments=24, radius1=0.5, radius2=0.5, depth=0.08, cap_ends=False,
                              matrix=Matrix.Translation((cx + 0.9, cy + s * 0.78, cz + 0.62)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
        for kk in range(6):
            a = kk * math.pi / 3
            bmesh.ops.create_cube(wb, size=1, matrix=Matrix.Translation((cx + 0.9, cy + s * 0.78, cz + 0.62)) @
                                  Matrix.Rotation(a, 4, 'Y') @ Matrix.Diagonal((1.0, 0.04, 0.04, 1)))
        W.bm_to_obj('Wheel', wb, M['wood'], ppl)
    for i in range(2):
        p = figure('Charioteer%d' % i, 'soldier', M, mc, ppl, seed=880 + i)
        p.location = (cx + 0.75, cy + (i - 0.5) * 0.6, cz + 0.8); p.rotation_euler = (0, 0, -math.pi / 2)
    bbox('MilRoad', 17.0, CITY_E - 12, -9.0, -1.9, -0.2, 0.06, M['earth'], arch)
    bbox('MilRoadW', CITY_W, -17.0, -9.0, -1.9, -0.2, 0.06, M['earth'], arch)
    for i in range(5):   # a patrol marching west, ahead of the dolly
        p = figure('Patrol%d' % i, 'soldier', M, mc, ppl, seed=840 + i)
        x0 = 132 - (i // 2) * 1.6; yy = -5.45 + (0.8 if i % 2 else -0.8)
        W.walk(p, [(x0, yy, 0.06), (x0 - 30, yy, 0.06)], speed=1.25, stride_deg=24, arm_deg=17)
    for i in range(3):   # townsfolk leading pack donkeys the other way, close to the camera
        p = figure('RoadWalker%d' % i, 'citizen' if i != 1 else 'woman', M, mc, ppl, seed=850 + i)
        x0 = 104 - i * 2.6; yy = -3.4 - (i % 2) * 0.7
        if i == 0:
            W.hold(None, p, side='R', pose='pull')
        W.walk(p, [(x0, yy, 0.06), (x0 + 30, yy, 0.06)], speed=1.0)
    for i in range(2):
        dk = W.make_donkey('Donkey%d' % i, height=1.05 + 0.05 * i, load='panniers' if i == 0 else 'sacks', collection=ppl, seed=60 + i)
        x0 = 102.2 - i * 2.6
        W.walk_quadruped(dk, [(x0, -3.6, 0.06), (x0 + 30, -3.6, 0.06)], speed=1.0, end_frame=24 * 10)
    for i in range(4):   # resting guards in the tower shade
        W.instance(rnd.choice(sold_t), (112 - i * 9.0, -8.2 + (i % 2) * 0.3, 0.06), (0, 0, math.pi + rnd.uniform(-1, 1)), 1.0, ppl)
    for i in range(6):
        p = figure('RoadGuard%d' % i, 'soldier', M, mc, ppl, seed=860 + i)
        x0 = 40 + i * 6.0
        W.walk(p, [(x0, -5.45 + (i % 2 - 0.5) * 2.2, 0.0), (x0 - 12, -5.45 + (i % 2 - 0.5) * 2.2, 0.0)], speed=0.9)

    # birds: an egret skein crossing the military-road crane, doves over the gate, egrets on the river
    # r4: the skein passes ~20 m ahead of the rising crane at frames 150-199, crossing the sky gap
    # above the outer wall, right of the gate
    W.flock('egret', 7, (109.0, -1.0, 19.8), heading=-115.0, mode='v', frames=350, speed=8.0, seed=3)
    # r5: the egrets get their own plain white plumage glaze (no shared noise-textured bird material)
    # r6 (nature minor): the far wing, seen from below in shadow, read brown and blotchy: a little
    # translucency and a weak white emission (0.3) keep both faces of the thin wing white
    eg_m = W.mat('EgretPlumage', '#F2F0EA', rough=0.7, translucent=0.25, emission='#F2F0EA', emission_strength=0.3)
    em = bpy.data.materials.get('bird_F6F5F0')
    if em is not None:
        for ob in bpy.data.objects:
            if ob.type == 'MESH':
                for sl in ob.material_slots:
                    if sl.material is em:
                        sl.material = eg_m
    W.flock('dove', 9, TG((0.0, 14.0, 26.0)), mode='circle', radius=22.0, frames=240, seed=4)
    W.flock('egret', 6, (RIVER_X + 10, -380.0, 22.0), heading=-80.0, mode='line', frames=240, seed=5)
    W.flock('ibis', 5, (-700.0, 260.0, 45.0), heading=-30.0, mode='v', frames=168, seed=6)

    for lc in _lcs:
        lc.exclude = False
    rnd = _rnd_veg

    print('BUILD08 %6.1fs  vegetation' % (time.time() - _T0), flush=True)
    # r6 (build time): template building below evaluates the depsgraph per template (apply_modifiers);
    # keep the ~thousands of city houses and figure parts out of the view layer meanwhile (r6 builds the
    # people first, while the scene is still small; see there)
    _lch = [lc for lc in bpy.context.view_layer.layer_collection.children if lc.name in ('Houses', 'People')]
    for lc in _lch:
        lc.exclude = True
    # ---------------- vegetation ----------------
    # each date-palm template carries its own irrigated, shaded grove floor (dark green-brown disc),
    # so from the air the gardens read as continuous cover instead of bright bare soil between rows
    grove_floor = W.mat('GroveFloor', '#4E5634', rough=0.95, var=0.35, var_scale=0.6, var_color='#5E5236', bump=0.3, bump_scale=3)
    palms = []
    for i in range(4):
        pm = W.make_palm('DatePalm%d' % i, height=rnd.uniform(11, 17), kind='date', seed=i, fronds=26,
                         mats=(M['palm_trunk'], M['palm_leaf']), season='flower', offshoots=[0, 2, 1, 3][i], skirt=(i == 2))
        fl = cyl('GroveFloor%d' % i, 3.7, 0.04, (0, 0, 0.09), grove_floor, 12)
        palms.append(W.hide_template(W.join([pm, fl], 'DatePalm%d' % i)))
    reeds = [W.hide_template(W.make_reeds('Reeds%d' % i, n=110, radius=2.6, height=3.2, mat=M['reed'], seed=20 + i)) for i in range(3)]
    tam = [W.hide_template(W.make_tree('Tamarisk%d' % i, height=5.0, crown_r=2.8, kind='tamarisk', seed=30 + i, bloom=True,
                                       mats=(M['bark'], M['tamarisk']), card_density=0.5, max_cards=3000)) for i in range(2)]
    pom = [W.hide_template(W.make_tree('Pomegranate%d' % i, height=3.2, crown_r=1.8, kind='multistem', seed=40 + i,
                                       bloom='#D8432A', mats=(M['bark'], M['pom_leaf'], M['pom_bloom']),
                                       card_density=0.5, max_cards=2500)) for i in range(2)]

    def outside(x, y):
        inside = (CITY_W2 - 80 < x < CITY_E + 80 and CITY_S - 80 < y < MOAT_Y1 + 12)
        river = river_dx(x, y) < 72
        street = abs(gate_x(x, y)) < 30 and y < 440
        return (not inside) and (not river) and (not street)

    # green barley plots between the moat and the groves (April: barley in ear, still green)
    fields = []
    for i in range(70):
        x = rnd.uniform(-1300, 1700); y = rnd.uniform(MOAT_Y1 + 18, 420)
        lx, ly = rnd.uniform(50, 130), rnd.uniform(30, 70)
        if not all(outside(x + dx, y + dy) for dx in (-lx / 2, lx / 2) for dy in (-ly / 2, ly / 2)):
            continue
        if abs(gate_x(x, y)) < 45 + lx / 2:
            continue
        if any(abs(x - fx) < (lx + flx) / 2 + 6 and abs(y - fy) < (ly + fly) / 2 + 6 for (fx, fy, flx, fly) in fields):
            continue
        fields.append((x, y, lx, ly))
        bbox('Field', x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2, -0.4, float(height_fn(x, y)) + 0.3,
             M['field'] if i % 3 else M['field2'], veg)
    for i in range(40):   # further fields north of the groves
        x = rnd.uniform(-1500, 2500); y = rnd.uniform(900, 3000)
        if not outside(x, y):
            continue
        lx, ly = rnd.uniform(60, 180), rnd.uniform(40, 120)
        fields.append((x, y, lx, ly))
        bbox('Field', x - lx / 2, x + lx / 2, y - ly / 2, y + ly / 2, -0.1, 0.35, M['field'] if i % 2 else M['field2'], veg)
    fbox = [((x - lx / 2, y - ly / 2), (x + lx / 2, y + ly / 2)) for (x, y, lx, ly) in fields]

    def grove(r_):
        for _ in range(40):
            if r_.random() < 0.55:
                x = r_.uniform(-1800, 2600); y = r_.uniform(90, 2400)
            else:
                x = RIVER_X + r_.choice([-1, 1]) * r_.uniform(75, 500); y = r_.uniform(-3500, 2400)
            if outside(x, y) and W.fbm(np.array([x]), np.array([y]), 0.004, 2, seed=9)[0] > -0.15:
                return x, y
        return 50000, 50000
    # date gardens planted in rows ~7 m apart, the grove rows following the canals (grid N-S)
    W.scatter(palms, 5000, grove, height_fn, seed=3, scale=(0.85, 1.15), collection=veg, mode='rows',
              row_spacing=7.5, row_dir=90.0, row_gap=0.12, exclude_bboxes=fbox)

    def near_grove(r_):
        for _ in range(40):
            x = r_.uniform(-1100, 1500); y = r_.uniform(MOAT_Y1 + 10, 700)
            if outside(x, y) and W.fbm(np.array([x]), np.array([y]), 0.006, 2, seed=11)[0] > -0.25:
                return x, y
        return 50000, 50000
    W.scatter(palms, 9000, near_grove, height_fn, seed=13, scale=(0.85, 1.2), collection=veg, mode='rows',
              row_spacing=7.0, row_dir=90.0 - GATE_DEG, row_gap=0.1, exclude_bboxes=fbox)
    # understorey of the date gardens: pomegranate and flowering tamarisk
    W.scatter(pom + tam, 1400, near_grove, height_fn, seed=14, scale=(0.8, 1.2), collection=veg, mode='cluster',
              cluster_sigma=9.0, exclude_bboxes=fbox)
    # date-palm blocks along the irrigation canals across the belt (far stand-ins, > ~700 m away)
    fpalms = [far_palm('FarPalm%d' % i, (M['palm_trunk'], M['palm_leaf']), grove_floor,
                       h=rnd.uniform(11, 15), r=rnd.uniform(3.8, 4.6), seed=i) for i in range(3)]
    rg = random.Random(77)
    pts = [[], [], []]
    segs = [('x', CANAL_X0 + CANAL_DX * k) for k in range(12)] + [('y', CANAL_Y0 + CANAL_DY * k) for k in range(-6, 4)]
    for ax, c in segs:
        for t0 in np.arange(-4200.0, 4600.0, 200.0):
            if rg.random() > 0.3:
                continue
            for side in (-1, 1):
                for row in range(3):
                    off = side * (9.0 + 7.5 * row)
                    for t in np.arange(t0, t0 + 150.0, 7.5):
                        tt = t + rg.uniform(-1.5, 1.5)
                        x, y = (c + off + rg.uniform(-1, 1), tt) if ax == 'x' else (tt, c + off + rg.uniform(-1, 1))
                        if not canal_ok(x, y) or math.hypot(x, y - 40) < 800:
                            continue
                        pts[rg.randrange(3)].append((x, y, float(height_fn(x, y)) - 0.1))
    # vertex instancing (one point cloud per template): thousands of far palms at almost no build cost
    n_far = 0
    for i, P in enumerate(pts):
        me = bpy.data.meshes.new('FarGrove%d' % i)
        me.from_pydata(P, [], [])
        holder = bpy.data.objects.new('FarGrove%d' % i, me); W.link(holder, veg)
        holder.instance_type = 'VERTS'
        tpl = fpalms[i]
        for c_ in list(tpl.users_collection):
            c_.objects.unlink(tpl)
        W.link(tpl, veg)
        tpl.parent = holder
        tpl.hide_render = False; tpl.hide_viewport = False
        n_far += len(P)
    print('far canal palms:', n_far)
    # a flock of sheep and goats with its herder grazing the berm outside the outer wall, east of the gate
    fx_, fy_, _ = TG((38.0, 9.0, 0.0))
    W.make_flock('Flock', (fx_, fy_), n_sheep=14, n_goats=5, radius=7.0, height_fn=height_fn, collection=veg, seed=8,
                 frames=(1, 240), heading=math.radians(170),
                 herder_kw=dict(garment='tunic', cloth='#B39C7A', hair='#2E2018', beard=True, hair_style='curled_babylonian'))

    # hero palms along the approach outside the street walls (gate frame)
    m_hp = mark()
    for i in range(60):
        x = rnd.choice([-1, 1]) * rnd.uniform(24, 70); y = rnd.uniform(MOAT_Y1 + 14, 330)
        X, Y, _ = TG((x, y, 0))
        W.instance(rnd.choice(palms), (x, y, float(height_fn(X, Y)) - 0.1), (0, 0, rnd.uniform(0, 6.3)), rnd.uniform(0.85, 1.15), veg)
    for i in range(24):
        x = rnd.choice([-1, 1]) * rnd.uniform(22, 60); y = rnd.uniform(MOAT_Y1 + 14, 250)
        X, Y, _ = TG((x, y, 0))
        W.instance(rnd.choice(pom + tam), (x, y, float(height_fn(X, Y)) - 0.05), (0, 0, rnd.uniform(0, 6.3)), rnd.uniform(0.8, 1.1), veg)
    to_gate(m_hp)

    # gardens inside the city (both banks)
    def garden(r_):
        for _ in range(30):
            x = r_.uniform(CITY_W2 + 30, CITY_E - 40); y = r_.uniform(CITY_S + 40, -60)
            if in_city_free(x, y) and r_.random() < 0.5:
                return x, y
        return 50000, 50000
    W.scatter(palms, 420, garden, height_fn, seed=5, scale=(0.8, 1.1), collection=veg)

    def bank(r_):
        y = r_.uniform(-3000, 2200)
        xr = river_c(y)
        return xr + r_.choice([-1, 1]) * r_.uniform(55, 66), y
    W.scatter(reeds, 900, bank, height_fn, seed=6, scale=(0.8, 1.3), collection=veg)
    W.scatter(tam, 200, lambda r_: (RIVER_X + r_.choice([-1, 1]) * r_.uniform(68, 90), r_.uniform(-3000, 2000)), height_fn,
              seed=7, scale=(0.8, 1.2), collection=veg, avoid_fn=lambda x, y: not outside(x, y) and y > CITY_S - 60)

    def moat_edge(r_):
        x = r_.choice([r_.uniform(CITY_W2 - 40, QUAY_W2 + 10), r_.uniform(CITY_W - 30, -26), r_.uniform(26, CITY_E + 60)])
        # r5: a silted margin in front of the quay (south) and the shallow outer bank (north), where the
        # terrain meets the water; the r4 clumps stood in ~1 m of water and showed only their tips
        y = r_.choice([MOAT_Y0 + r_.uniform(2.0, 4.2), MOAT_Y1 - r_.uniform(1.6, 3.6)])
        return x, y
    # r4: a continuous strip of green reed at the moat's waterline (was sparse, read as grey twigs)
    moat_reed = W.mat_leaf('MoatReed', '#6C7A3A', 0.4, var_color='#86924A')
    mreeds = [W.hide_template(W.make_reeds('MoatReeds%d' % i, n=120, radius=2.4, height=2.8, mat=moat_reed, seed=60 + i))
              for i in range(3)]
    W.scatter(mreeds, 1800, moat_edge, lambda X, Y: np.full(np.shape(X), WATER_Z - 0.3), seed=8, scale=(0.8, 1.2),
              collection=veg, avoid_fn=lambda x, y: abs(gate_x(x, y)) < 24)
    # r6 (nature minor, shot 7): within ~150 m of the gate (the bank the closing crane sees) a continuous
    # reed bed: 1.2 m clumps of 2-2.5 m culms every 1.5 m along both moat margins, with ~25 % gaps
    mreeds2 = [W.hide_template(W.make_reeds('MoatBed%d' % i, n=140, radius=1.2, height=2.25, mat=moat_reed, seed=70 + i))
               for i in range(3)]
    rr6 = random.Random(68)
    for yb in (MOAT_Y0 + 2.6, MOAT_Y1 - 2.4):
        for side in (-1, 1):
            x = 26.0
            while x < 150.0:
                if rr6.random() < 0.25:
                    x += rr6.uniform(2.0, 5.0)          # a gap in the bed
                    continue
                X = side * x; Y = yb + rr6.uniform(-0.9, 0.9)
                if abs(gate_x(X, Y)) >= 24:
                    W.instance(rr6.choice(mreeds2), (X, Y, WATER_Z - 0.3), (0, 0, rr6.uniform(0, 6.3)),
                               rr6.uniform(0.85, 1.15), veg)
                x += rr6.uniform(1.2, 1.8)

    # weeds and grass tufts along the foot of the walls on the military road (seen by the low camera)
    def wall_foot(r_):
        return r_.uniform(22, 230), r_.choice([r_.uniform(-8.95, -8.4), r_.uniform(-2.5, -1.95)])
    W.scatter_herbs(900, wall_foot, lambda X, Y: np.full(np.shape(X), 0.06), seed=12, collection=veg,
                    mode='cluster', cluster_sigma=2.5, scale=(0.6, 1.2))

    for lc in _lch:
        lc.exclude = False
    print('BUILD08 %6.1fs  gate frame: parent everything built in g' % (time.time() - _T0), flush=True)
    # ---------------- gate frame: parent everything built in gate-local coordinates ----------------
    for ob in GATE:
        if ob.parent is None and ob is not gate_root:
            ob.parent = gate_root

    print('BUILD08 %6.1fs  shots (world coordinates; TG() maps gate' % (time.time() - _T0), flush=True)
    # ---------------- shots (world coordinates; TG() maps gate-local points) ----------------
    gw = M['glaze_wall'].node_tree.nodes.get('Principled BSDF')
    gp = M['glaze'].node_tree.nodes.get('Principled BSDF')
    gmx = [nd for nd in M['glaze_wall'].node_tree.nodes if nd.bl_idname == 'ShaderNodeMix' and nd.data_type == 'RGBA'
           and abs(nd.inputs['A'].default_value[2] - W.hexc('#1F4FA0')[2]) < 1e-4]
    WALL0 = ('#1F4FA0', '#2A63AE')

    def setup_for(spp_mul=1.0, expo=0.0, fog=(4200, 0.6, 150), ramp=None, ekeys=None, wall=(0.5, 0.25), wall_col=WALL0,
                  final_spp=None, fill_road=False, wall_keys=None, gate_keys=None):
        """ekeys: [(shot frame, EV offset)] exposure keys; wall: (specular, coat) and wall_col the two brick
        tones of the street-wall glaze (shot 3 sees them sunlit at grazing angles).
        r6: final_spp = this shot's sample count at final quality (replaces base x spp_mul there; preview and
        thumb keep spp_mul); fill_road = the shot-2 road bounce panel on.
        r7: wall_keys = [(shot frame, (specular, coat))] keys the street-wall glaze over the shot (held flat
        before the first and after the last key); other shots drop those keys and use the static wall.
        gate_keys: the same for the gate's own glaze (M['glaze'], r6 static spec 0.5 / coat 0.5)."""
        def f():
            for rf in road_fills:
                rf.hide_render = not fill_road
            for mk in ('glaze_wall', 'glaze'):
                if M[mk].node_tree.animation_data is not None:
                    M[mk].node_tree.animation_data_clear()
            if gp is not None:
                gp.inputs['Specular IOR Level'].default_value = 0.5
                gp.inputs['Coat Weight'].default_value = 0.5
                for (fr, (sp_, co_)) in (gate_keys or []):
                    gp.inputs['Specular IOR Level'].default_value = sp_
                    gp.inputs['Coat Weight'].default_value = co_
                    gp.inputs['Specular IOR Level'].keyframe_insert('default_value', frame=fr)
                    gp.inputs['Coat Weight'].keyframe_insert('default_value', frame=fr)
            if gw is not None:     # r5: shot 3 sees the street walls at grazing angles -> less sheen there
                gw.inputs['Specular IOR Level'].default_value = wall[0]
                gw.inputs['Coat Weight'].default_value = wall[1]
                for (fr, (sp_, co_)) in (wall_keys or []):
                    gw.inputs['Specular IOR Level'].default_value = sp_
                    gw.inputs['Coat Weight'].default_value = co_
                    gw.inputs['Specular IOR Level'].keyframe_insert('default_value', frame=fr)
                    gw.inputs['Coat Weight'].keyframe_insert('default_value', frame=fr)
            for nd in gmx:
                nd.inputs['A'].default_value = W.hexc(wall_col[0]); nd.inputs['B'].default_value = W.hexc(wall_col[1])
            sc = bpy.context.scene
            base = W.S.setdefault('base_spp', sc.cycles.samples)
            sc.cycles.samples = int(round(base * spp_mul))
            if quality == 'final' and final_spp:
                sc.cycles.samples = int(final_spp)
            sc.cycles.adaptive_min_samples = max(4, sc.cycles.samples // 4)
            sc.view_settings.exposure = RENDER.get('exposure', 0.0) + expo
            W.set_fog(dist=fog[0], color='#D9CDB4', strength=1.0, maxf=fog[1], start=fog[2])
            if sc.animation_data is not None:    # drop an exposure ramp left by another shot's setup
                sc.animation_data_clear()
            if ramp:
                ex0 = RENDER.get('exposure', 0.0) + expo
                sc.view_settings.exposure = ex0 + ramp[0]; sc.view_settings.keyframe_insert('exposure', frame=1)
                sc.view_settings.exposure = ex0 + ramp[1]; sc.view_settings.keyframe_insert('exposure', frame=ramp[2])
            if ekeys:
                ex0 = RENDER.get('exposure', 0.0) + expo
                for (fr, ev) in ekeys:
                    sc.view_settings.exposure = ex0 + ev; sc.view_settings.keyframe_insert('exposure', frame=fr)
        return f
    AIR = (6000, 0.65, 200)
    # r6 (final-frame time): final_spp per shot. r5 used base 28 x spp_mul at final (42-84 spp: 200-234 s per
    # frame for shots 3-6 at load 6-8); the OIDN-denoised frames at the counts below are compared in the notes
    SETUP = {'aerial': setup_for(1.0, 0.0, AIR), 'closing_crane': setup_for(1.5, 0.0, AIR, final_spp=28),
             'military_road': setup_for(1.0, 0.0, ramp=(0.9, 0.1, 150), fill_road=True),
             'lions': setup_for(2.5, wall=(0.3, 0.1), wall_col=('#143A8A', '#1A4594'), final_spp=28),
             # r7 (light minor, 4/0020): over the opening under the east tower the grazing glaze of the
             # west tower's flank (M['glaze']) and of the forecourt wall (glaze_wall) mirrored the sky and
             # read silver-white; low sheen (gate spec 0.15 / coat 0.03, wall 0.25 / 0.05) to frame 60
             # (0.3 / 0.1 still left 5 % of the tower flank clipped), easing back to the r6 values
             # (gate 0.5 / 0.5, wall 0.5 / 0.25) by frame 100 as the camera swings onto the axis
             'gate_reveal': setup_for(2.5, final_spp=24, wall_keys=[(60, (0.25, 0.05)), (100, (0.5, 0.25))],
                                      gate_keys=[(60, (0.15, 0.03)), (100, (0.5, 0.5))]),
             # r5: -0.2 EV over the last 60 frames of shot 6 (high-key paving after the blue gate)
             'through_arch': setup_for(3.0, 0.3, ekeys=[(1, 0.0), (156, 0.0), (216, -0.2)], final_spp=28),
             'glaze_macro': setup_for(2.0, 0.15, final_spp=24)}
    # r6: per-shot off-camera culling (see cull()); shots 1, 2 and 7 see the whole city and keep everything
    _cc = ('Vegetation', 'Houses', 'People', 'Architecture')
    CULL = {'lions': dict(margin=12.0, keep=80.0, colls=_cc), 'gate_reveal': dict(margin=12.0, keep=80.0, colls=_cc),
            'glaze_macro': dict(margin=15.0, keep=60.0, colls=_cc), 'through_arch': dict(margin=10.0, keep=80.0, colls=_cc)}

    SHOT_KEYS = {}
    cull_state = {'hidden': []}

    def cull(name):
        """r6 (final-frame time): hide static scenery (vegetation, houses, baked crowd instances, wall
        segments) that stays outside this shot's view frustum, widened by CULL[name]['margin'] deg, for the
        whole move and lies more than CULL[name]['keep'] m from the camera path (nearer objects stay for
        their shadows and glossy reflections). Everything hidden by the previous shot is shown again first."""
        for o in cull_state['hidden']:
            o.hide_render = False
        cull_state['hidden'] = []
        spec = CULL.get(name)
        if not spec:
            return
        bpy.context.view_layer.update()
        keys = SHOT_KEYS[name]
        aspect = W.QUALITY['final'][1] / W.QUALITY['final'][0]
        samp = []
        for i in range(len(keys) - 1):
            (ta, ca, ga, la), (tb, cb, gb, lb) = keys[i], keys[i + 1]
            for u in np.linspace(0.0, 1.0, 6):
                c = Vector(ca).lerp(Vector(cb), u); g = Vector(ga).lerp(Vector(gb), u)
                lens = la + (lb - la) * u
                fw = (g - c).normalized()
                rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw)
                hx = math.atan(18.0 / lens) + math.radians(spec['margin'])
                hy = math.atan(18.0 * aspect / lens) + math.radians(spec['margin'])
                samp.append((c, fw, rt, up, math.tan(min(hx, 1.5)), math.tan(min(hy, 1.5))))
        if 'cand' not in cull_state:
            # once: sort the static candidates into 80 m grid-cell child collections of their collection.
            # Toggling Object.hide_render costs ~1 ms per object in a scene this size (25k toggles took
            # minutes), while a collection's hide_render is one call per cell.
            cells = {}
            for cn in ('Vegetation', 'Houses', 'People', 'Architecture'):
                col = bpy.data.collections.get(cn)
                if col is None:
                    continue
                for o in list(col.objects):
                    if o.hide_render or o.type != 'MESH' or o.animation_data is not None:
                        continue
                    if o.instance_type == 'VERTS' or (o.parent is not None and o.parent.name != 'GateRoot'):
                        continue
                    mw = o.matrix_world
                    bb = [mw @ Vector(v) for v in o.bound_box]
                    ctr = sum(bb, Vector()) / 8.0
                    rad = max((v - ctr).length for v in bb)
                    key = (cn, int(math.floor(ctr.x / 80.0)), int(math.floor(ctr.y / 80.0)))
                    if key not in cells:
                        cc = bpy.data.collections.new('%s_cell_%d_%d' % key)
                        col.children.link(cc)
                        cells[key] = [cc, []]
                    cells[key][0].objects.link(o); col.objects.unlink(o)
                    cells[key][1].append((ctr, rad))
            objs, C, R = [], [], []
            for key, (cc, sph) in cells.items():
                ctr = sum((c for c, r in sph), Vector()) / len(sph)
                objs.append((cc, key[0])); C.append(tuple(ctr)); R.append(max((c - ctr).length + r for c, r in sph))
            cull_state['cand'] = (objs, np.array(C), np.array(R))
            print('cull: %d objects in %d cells' % (sum(len(v[1]) for v in cells.values()), len(cells)), flush=True)
        objs, C, R = cull_state['cand']
        seen = np.zeros(len(objs), bool)
        for (c, fw, rt, up, tx, ty) in samp:
            d = C - np.array(c)
            z = d @ np.array(fw)
            zz = np.maximum(z, 1e-3)
            inside = (z >= -R) & (np.abs(d @ np.array(rt)) - R <= tx * zz + R) & (np.abs(d @ np.array(up)) - R <= ty * zz + R)
            seen |= inside | (np.sqrt((d * d).sum(1)) - R < spec['keep'])
        hid = []
        for (cc, cn), sn in zip(objs, seen):
            if not sn and cn in spec['colls']:
                cc.hide_render = True; hid.append(cc)
        cull_state['hidden'] = hid
        print('cull %s: %d of %d cells hidden' % (name, len(hid), len(cull_state['cand'][0])), flush=True)

    def SH(name, start, dur, keys, **kw):
        SHOT_KEYS[name] = keys

        def setup():
            SETUP[name]()
            cull(name)
        return W.Shot(name, start, dur, keys, setup=setup, **kw)

    def G(p):
        return TG(p)
    head_w = G(head)
    shots = [
        # 1. high over the groves north of the moat, descending 100 m: the double circuit, the moat,
        #    Etemenanki, the Euphrates and the walled west-bank quarter beyond it
        #    r4: a 20 deg lateral arc around the city while descending, so the move reads at 400 m
        #    r5: the target is held fixed, so the 20 deg arc reads as the city turning under the camera
        SH('aerial', 0, 7, [(0, (61, 680, 430), (-85, -312, 92), 20),
                            (3.5, (211, 587, 380), (-85, -312, 92), 20),
                            (7, (335, 473, 330), (-85, -312, 92), 20)]),
        # 2. crane up between the two walls on the military road
        SH('military_road', 7, 9, [(0, (150, -5.3, 3.0), (10, -6.0, 8.0), 35),
                                   (9, (128, -5.6, 17.5), (0, -8.0, 14.0), 35)]),
        # 3. along the lion frieze of the walled Processional Way (gate off-frame)
        #    r4: longer dolly (22 m) further off the frieze; eye level 2.4 m, aimed slightly down at the
        #    lions so the crowd does not hide them and the blank wall above is cut down
        #    r5: 50 mm from 1.5 m further off, aimed 1.1-1.6 m lower (tilted 2.3-3.4 deg down) and panned ~7 deg
        #    toward the wall (less grazing sheen on the glaze, rosette band nearer the top edge)
        SH('lions', 16, 9, [(0, G((6.5, 130, 2.4)), G((-9.6, 108, 1.1)), 50),
                            (9, G((5.1, 108, 2.5)), G((-9.6, 86, 0.6)), 50)]),
        # 4. frontal reveal of the Ishtar Gate, tilting up from the paving to the full facade
        #    r4: opens under the east tower looking up at the sunlit east flank of the west tower,
        #    where the sun's mirror direction (30 deg down, due east) reaches the lens: the per-brick
        #    facet tilt makes the glazed bricks flash as the camera pulls back and swings onto the axis
        SH('gate_reveal', 25, 10, [(0, G((7.0, 7.6, 1.6)), G((-7.2, 5.4, 9.8)), 28),
                                   (3.0, G((5.2, 14.0, 1.7)), G((-4.5, 4.5, 9.5)), 28),
                                   # r5: ends 5 m further back and ~8 % wider, so the crowd shows to the
                                   # shoulders and the crenellations get headroom
                                   # r7 (cinema minor): end target 0.3 m lower (11.3 -> 11.0) so more of the
                                   # crowd shows along the bottom edge
                                   (10, G((-0.8, 43, 2.3)), G((0.0, 0.0, 11.0)), 26)]),
        # 5. glazed-brick macro: whole mushhushshu -> head and horn on the right third
        # starts mid-range on the whole animal (the aurochs register above just entering the top
        # edge), then slides along the body and pushes in to the head and horn on the right third
        SH('glaze_macro', 35, 7, [(0, G((mid[0] + 0.6, mid[1] + 5.5, mid[2] - 0.25)), G(mid), 50),
                                  (7, G((head[0] + 0.75, head[1] + 3.3, head[2] - 0.12)), G((head[0] + 0.3, head[1], head[2] - 0.05)), 70)],
           fstop=4.0),
        # 6. through both arches toward Etemenanki
        #    r4: widens 35 -> 28 mm as it leaves the passage, opening the street and the tower
        SH('through_arch', 42, 9, [(0, G((0, 13, 1.7)), (0, -960, 48), 35),
                                   (9, G((0, -30, 1.9)), (0, -960, 52), 28)]),
        # 7. closing: crane up from the procession, over the forward gate, revealing the city to the river
        #    r4: ends high north-east of the gate (the reviewer's G(40,140,55), moved 8 m east so the
        #    two subjects sit a third apart): the whole north face on the right third, Etemenanki on
        #    the left third, pitched 10.5 deg down so the gate's base clears the bottom edge
        #    final-render fix: the straight path met the Processional Way's east wall (x 10..17, top
        #    14.2 m with merlons) at 8-14 m height: ~0.8 s of black. It now rises inside the street
        #    to 18 m by t = 3 s, then swings out over the wall.
        SH('closing_crane', 51, 9, [(0, G((7.5, 104, 5.5)), G((0, 40, 4.0)), 28),
                                    (3.0, G((8.0, 110.0, 18.0)), G((2.0, -24.7, 2.8)), 28),
                                    (9, G((48.0, 138.0, 55.0)), G((6.0, -154.0, 0.3)), 28)]),
    ]
    return shots
