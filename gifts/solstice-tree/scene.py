"""Build the Solstice Tree in Blender (bpy) and render frames.

  python scene.py OUTDIR [--frames 0,60,120 | --range A B [STEP]] [--scale 100] [--spp 48] [--glb parts.glb]
"""
import argparse, math, os, random, sys, time
import bpy
from mathutils import Matrix, Vector
from design import *

R = random.Random(25)
TAU = 2 * math.pi

# ---------------------------------------------------------------- materials
def mat(name, base, metal=0.0, rough=0.4, coat=0.0, emit=None, strength=0.0, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    for k, v in kw.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m


def ramp(m, tex, stops, coord="Object", mapping=(1, 1, 1), **params):
    """Drive a material's base colour from a procedural texture."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    c, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = mapping
    tx, r = nt.nodes.new(tex), nt.nodes.new("ShaderNodeValToRGB")
    for k, v in params.items():
        if k in tx.inputs: tx.inputs[k].default_value = v
        else: setattr(tx, k, v)
    e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, col) in zip(e, stops):
        el.position, el.color = p, (*col, 1)
    nt.links.new(c.outputs[coord], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs[0], r.inputs["Fac"])
    nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- mesh helpers
def mesh(name, v, f, mats, idx=None, smooth=True, parent=None, link=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for m in mats: me.materials.append(m)
    if idx: me.polygons.foreach_set("material_index", idx)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.update()
    return obj(name, me, parent) if link else me


def obj(name, data, parent=None):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


class Geo:
    """Accumulates tubes, spheres and lathes into one mesh with several materials."""
    def __init__(s): s.v, s.f, s.i = [], [], []
    def add(s, v, f, m=0):
        n = len(s.v); s.v += v; s.f += [tuple(a + n for a in q) for q in f]; s.i += [m] * len(f)
    def tube(s, pts, r, m=0, closed=False, n=8):
        pts = [Vector(p) for p in pts]; N = len(pts); v, f = [], []
        up = None
        for j, p in enumerate(pts):
            a = pts[(j - 1) % N] if closed or j else p
            b = pts[(j + 1) % N] if closed or j < N - 1 else p
            t = (b - a).normalized()
            if up is None: up = t.orthogonal()
            up = (up - t * up.dot(t)).normalized()
            w = t.cross(up)
            for k in range(n):
                q = TAU * k / n
                v.append(tuple(p + r * (math.cos(q) * up + math.sin(q) * w)))
        for j in range(N if closed else N - 1):
            for k in range(n):
                f.append((j*n+k, j*n+(k+1) % n, ((j+1) % N)*n+(k+1) % n, ((j+1) % N)*n+k))
        if not closed: f += [tuple(range(n))[::-1], tuple((N-1)*n+k for k in range(n))]
        s.add(v, f, m)
    def ball(s, c, r, m=0, nu=16, nv=10):
        v, f = [], []
        for j in range(nv + 1):
            for k in range(nu):
                a, b = math.pi * j / nv, TAU * k / nu
                v.append((c[0]+r*math.sin(a)*math.cos(b), c[1]+r*math.sin(a)*math.sin(b), c[2]+r*math.cos(a)))
        for j in range(nv):
            for k in range(nu): f.append((j*nu+k, (j+1)*nu+k, (j+1)*nu+(k+1) % nu, j*nu+(k+1) % nu))
        s.add(v, f, m)
    def lathe(s, prof, m=0, n=96):
        v = [(r*math.cos(TAU*k/n), r*math.sin(TAU*k/n), z) for r, z in prof for k in range(n)]
        f = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(len(prof)-1) for k in range(n)]
        s.add(v, f, m)
    def out(s, name, mats, parent=None, **kw): return mesh(name, s.v, s.f, mats, s.i, parent=parent, **kw)


def sph(r, az, lat): return (r*math.cos(lat)*math.cos(az), r*math.cos(lat)*math.sin(az), r*math.sin(lat))


def star_on(g, r, az0, lat0, size, n, m, inner=0.38, lift=0.006):
    """Raised faceted star inlaid on the sphere; lift<0 puts it on the inside wall."""
    v = [sph(r + lift * 1.8, az0, lat0)]
    for k in range(2 * n):
        s = size if k % 2 == 0 else size * inner
        a = math.pi * k / n
        v.append(sph(r + lift * 0.3, az0 + s * math.sin(a) / math.cos(lat0), lat0 + s * math.cos(a)))
    g.add(v, [(0, 1 + k, 1 + (k + 1) % (2 * n)) for k in range(2 * n)], m)


# ---------------------------------------------------------------- the object
class Gift:
    def __init__(self):
        gold = mat("gold", (1.0, 0.62, 0.24), 1, 0.17)
        satin = mat("satin gold", (1.0, 0.63, 0.26), 1, 0.30, emit=(1.0, .50, .16), strength=.02)
        red = mat("crimson enamel", (0.36, 0.006, 0.014), 0.25, 0.28, 1.0)
        blue = mat("midnight enamel", (0.004, 0.016, 0.075), 0.2, 0.25, 1.0)
        green = mat("emerald enamel", (0.006, 0.15, 0.05), 0.35, 0.26, 0.9)
        nt = green.node_tree; oi = nt.nodes.new("ShaderNodeObjectInfo"); rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = (0.004, 0.085, 0.034, 1); rp.color_ramp.elements[1].color = (0.03, 0.30, 0.07, 1)
        nt.links.new(oi.outputs["Random"], rp.inputs[0]); nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
        self.root = obj("gift", None)
        self.inner_star = mat("star inlay", (1.0, 0.72, 0.35), 1, 0.2, emit=(1.0, 0.65, 0.3), strength=0.35)

        # petals: hinge at the equator, constellation inside, star and filigree outside
        self.petals = []
        names = ["Orion", "Taurus", "Cassiopeia", "Gemini", "Auriga", "Perseus", "Ursa Major", "Canis Major"]
        for i in range(8):
            az0 = TAU * i / 8
            hinge = obj(f"petal_{i}", None, self.root)
            hinge.location = (math.cos(az0), math.sin(az0), 0); hinge.rotation_euler = (0, 0, az0)
            g = Geo(); half, th, nu, nv = TAU / 16 - 0.007, 0.028, 16, 28
            top = math.radians(88.6)
            for rr, m, flip in ((1, 0, False), (1 - th, 1, True)):
                v = [sph(rr, half * (2 * a / nu - 1), top * b / nv) for b in range(nv + 1) for a in range(nu + 1)]
                f = []
                for b in range(nv):
                    for a in range(nu):
                        q = (b*(nu+1)+a, b*(nu+1)+a+1, (b+1)*(nu+1)+a+1, (b+1)*(nu+1)+a)
                        f.append(q[::-1] if flip else q)
                g.add(v, f, m)
            mid = 1 - th / 2
            edge = ([sph(mid, half*(2*a/nu-1), 0) for a in range(nu+1)] + [sph(mid, half, top*b/nv) for b in range(1, nv+1)]
                    + [sph(mid, -half, top*b/nv) for b in range(nv, 0, -1)])
            g.tube(edge, 0.0165, 2, True)
            star_on(g, 1, 0, 0.44, 0.20, 8, 2, 0.42)
            for s in (-1, 1):
                g.tube([sph(1.001, s*(half-0.055-0.10*(b/20)**2*0), top*0.88*b/20+0.05) for b in range(21)
                        if (half-0.055)*math.cos(0) > 0], 0.004, 2, n=6)
            for la, sz in ((0.80, 0.060), (1.02, 0.040), (0.13, 0.055)): star_on(g, 1, 0, la, sz, 4, 2, 0.3)
            for la, a in ((0.62, 0.17), (0.62, -0.17), (0.25, 0.20), (0.25, -0.20)): g.ball(sph(1.0, a, la), 0.011, 2, 10, 6)
            pts, lines = constellation(names[i], 0.27)
            ri = 1 - th
            # rotated so that the figure reads upright once the petal lies open
            P = [(-x / math.cos(0.50 + y), 0.50 + y)   # minus: seen from inside, azimuth runs the other way
                  for x, y in ((px * 0.88, py * 0.95) for px, py in pts)]
            for a, b in lines:
                g.tube([sph(ri - 0.001, P[a][0] + (P[b][0]-P[a][0])*u/6, P[a][1] + (P[b][1]-P[a][1])*u/6) for u in range(7)], 0.0032, 2, n=6)
            for j, (a, la) in enumerate(P): star_on(g, ri, a, la, 0.052 if j < 3 else 0.040, 4, 3, 0.36, -0.007)
            for _ in range(26):
                la = R.uniform(0.06, 1.35); a = R.uniform(-1, 1) * half * 0.86
                g.ball(sph(ri, a, la), R.choice([0.0035, 0.005, 0.0065]), 3, 6, 4)
            o = g.out(f"petal_mesh_{i}", [red, blue, satin, self.inner_star], hinge)
            o.location = (-1, 0, 0)
            self.petals.append(hinge)
            if i == 2:                                   # hanging cap stays with the rear petal
                c = Geo(); c.lathe([(0.0, .985), (.125, .982), (.135, .99), (.13, 1.0), (.10, 1.008), (.098, 1.075), (.09, 1.088), (0, 1.092)], 0, 48)
                c.tube([(0.062*math.cos(a), 0, 1.145+0.062*math.sin(a)) for a in (TAU*k/32 for k in range(32))], 0.010, 0, True)
                for k in range(16): c.ball((.104*math.cos(TAU*k/16), .104*math.sin(TAU*k/16), 1.02), .012, 0, 8, 6)
                co = c.out("cap", [gold], hinge); co.location = (-1, 0, 0); co.rotation_euler = (0, 0, 0)

        # bowl, deck, foot
        g = Geo()
        la = [math.radians(a) for a in range(-88, 1, 4)]
        g.lathe([(math.cos(a), math.sin(a) - 0.012) for a in la], 0)
        g.lathe([(0.972*math.cos(a), 0.972*math.sin(a) - 0.012) for a in reversed(la)], 1)
        g.tube([(0.988*math.cos(TAU*k/128), 0.988*math.sin(TAU*k/128), -0.018) for k in range(128)], 0.020, 2, True)
        for i in range(8):
            a = TAU * (i + .5) / 8
            g.tube([sph(1.0, a, -x * 1.42 / 20 - 0.02) for x in range(21)], 0.011, 2)
            star_on(g, 1, a + TAU/16, -0.40, 0.13, 8, 2, 0.42)
        g.lathe([(0, -.30), (.93, -.30)], 1); g.lathe([(.60, -.296), (.612, -.293), (.624, -.296)], 2); g.lathe([(.86, -.296), (.875, -.291), (.89, -.296)], 2)
        g.lathe([(0.10, -.30), (0.115, -.27), (0.16, -.27), (0.17, -.30)], 2, 48)
        for k in range(48):
            a = TAU * k / 48
            g.tube([(r*math.cos(a), r*math.sin(a), -.296) for r in ((.70, .85) if k % 4 == 0 else (.79, .85))], .005, 2, n=6)
        g.lathe([(0, -.955), (.17, -.965), (.20, -.99), (.13, -1.02), (.10, -1.05), (.12, -1.08), (.27, -1.115), (.40, -1.14), (.42, -1.16), (.42, -1.20), (0, -1.20)], 2)
        for k in range(24): g.ball((.335*math.cos(TAU*k/24), .335*math.sin(TAU*k/24), -1.125), .017, 2, 10, 6)
        g.out("bowl", [red, blue, satin], self.root)

        # leaf: a folded blade, base at the origin, pointing along +x
        L = Geo(); w = [0, .10, .165, .185, .16, .105, 0]; n = len(w); v = []
        for j, a in enumerate(w):
            x = j / (n - 1)
            v += [(x, a, .05*a*4 - .10*x*x), (x, 0, -.02 - .10*x*x), (x, -a, .05*a*4 - .10*x*x)]
        L.add(v, [q for j in range(n-1) for q in ((3*j, 3*j+3, 3*j+4, 3*j+1), (3*j+1, 3*j+4, 3*j+5, 3*j+2))])
        leaf = L.out("leaf", [green], link=False)
        bulbm = lambda k: mat(f"bulb_{k}", (.55, .26, .08), 0, .2, 1, emit=(1.0, 0.52, 0.17), strength=0)

        # rings with their branch arms and sleeves
        self.rings, self.hi, self.lo, self.bulbs, self.planets = [], [], [], [], []
        for k in range(8):
            r = RING_R[k]; e = obj(f"ring_{k}", None, self.root); g = Geo()
            g.tube([(r*math.cos(TAU*j/128), r*math.sin(TAU*j/128), 0) for j in range(128)], 0.0085, 0, True)
            hub, rs = -0.075 - 0.015 * k, 0.022 + 0.0085 * k
            for a in (TAU*j/(3 if k < 3 else 4 if k < 6 else 6) for j in range(3 if k < 3 else 4 if k < 6 else 6)):
                p = []
                for u in range(13):
                    x = u / 12; q = rs + (r - rs) * x
                    rise = ss(1 - 0.075 / r if r > .15 else .5, 1.0, x)
                    p.append((q*math.cos(a), q*math.sin(a), hub * (1 - rise)))
                g.tube(p, 0.0052, 0, n=6)
            g.lathe([(rs - .003, hub - SLEEVE_LEN), (rs, hub - SLEEVE_LEN), (rs, hub - .012), (rs + .007, hub - .012), (rs + .007, hub + .006), (rs - .003, hub + .006)], 1, 32)
            g.out(f"ring_mesh_{k}", [gold, satin], e)
            self.rings.append(e)
            cnt = round(TAU * r / 0.043); size = 0.135 + 0.0105 * k
            for row, off in ((self.hi, 0), (self.lo, .5)):
                lst = []
                for j in range(cnt):
                    o = obj(f"leaf_{k}_{len(lst)}", leaf, e)
                    a = TAU * (j + off) / cnt
                    lst.append((o, a, size * R.uniform(.88, 1.1), R.uniform(-4, 4), R.uniform(-9, 9)))
                row.append(lst)
            bm = bulbm(k); g = Geo(); nb = round(TAU * r / 0.15)
            for j in range(nb):
                a = TAU * (j + .25) / nb
                g.ball(((r+.030)*math.cos(a), (r+.030)*math.sin(a), .017), .0135, 0, 10, 8)
            g.out(f"bulbs_{k}", [bm], e); self.bulbs.append(bm)
        self._planets(gold)

        # sun that becomes a Moravian star
        self.sunm = mat("sun", (1, .75, .35), 0, .35, emit=(1.0, .50, .13), strength=1)
        self.raym = mat("star glass", (1, .78, .45), 0, .22, .6, emit=(1.0, .50, .15), strength=1)
        self.sun = obj("sun", None, self.root)
        g = Geo(); g.ball((0, 0, 0), SUN_R, 0, 40, 24); g.lathe([(.013, -.09), (.013, -.80)], 1, 24)
        g.lathe([(.03, -.115), (.055, -.105), (.05, -.085)], 1, 32)
        g.out("sun_mesh", [self.sunm, gold], self.sun)
        g = Geo()
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    n = abs(x) + abs(y) + abs(z)
                    if not n or (x, y, z) == (0, 0, -1): continue
                    d = Vector((x, y, z)).normalized(); ln = {1: .36, 2: .25, 3: .20}[n]
                    s = d.orthogonal().normalized() * .046; q = d.cross(s)
                    b = d * .082; v = [tuple(b + s), tuple(b + q), tuple(b - s), tuple(b - q), tuple(d * ln)]
                    g.add(v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
        self.rays = g.out("rays", [self.raym], self.sun, smooth=False)

    def _planets(self, gold):
        c = {}
        c[0] = ramp(mat("mercury", (.4, .37, .34), .3, .4, .5), "ShaderNodeTexNoise", [(.3, (.16, .14, .13)), (.7, (.55, .50, .45))], Scale=60.0)
        c[1] = ramp(mat("venus", (.8, .6, .3), 0, .3, 1), "ShaderNodeTexNoise", [(.35, (.75, .42, .14)), (.65, (.95, .78, .48))], mapping=(1, 1, 3), Scale=22.0)
        c[2] = ramp(mat("earth", (.05, .2, .6), 0, .25, 1), "ShaderNodeTexNoise", [(.40, (.01, .10, .48)), (.52, (.015, .16, .55)), (.55, (.06, .30, .08)), (.64, (.25, .28, .10)), (.72, (.9, .93, .95))], Scale=26.0, Detail=5.0)
        c[3] = ramp(mat("mars", (.6, .15, .05), 0, .35, .8), "ShaderNodeTexNoise", [(.35, (.28, .05, .02)), (.65, (.80, .24, .08))], Scale=34.0)
        c[4] = ramp(mat("jupiter", (.7, .5, .35), 0, .3, 1), "ShaderNodeTexWave", [(.0, (.42, .17, .07)), (.35, (.85, .62, .40)), (.65, (.95, .85, .70)), (1, (.60, .28, .12))], bands_direction="Z", Scale=11.0, Distortion=1.6, Detail=3.0)
        c[5] = ramp(mat("saturn", (.8, .65, .4), 0, .3, 1), "ShaderNodeTexWave", [(0, (.70, .47, .22)), (1, (.95, .80, .52))], bands_direction="Z", Scale=9.0, Distortion=.4)
        c[6] = mat("uranus", (.22, .66, .68), 0, .22, 1)
        c[7] = ramp(mat("neptune", (.03, .12, .7), 0, .22, 1), "ShaderNodeTexNoise", [(.35, (.015, .06, .50)), (.7, (.08, .28, .85))], mapping=(1, 1, 4), Scale=14.0)
        for k in range(8):
            r, p = RING_R[k], PLANET_R[k]; g = Geo(); h = p + .024
            e = obj(f"planet_{k}", None, self.rings[k]); e.location = (r, 0, 0); self.planets.append(e)
            g.ball((0, 0, 0), p, 0, 36, 22); g.tube([(0, 0, -h), (0, 0, -p * .9)], .006, 1); g.lathe([(p*.42, -p*.93), (p*.5, -p*.86), (p*.42, -p*.80)], 1, 24)
            if k == 5:
                t = math.radians(24)
                for a, b in ((1.30, 1.62), (1.70, 2.05)):
                    ringv = [(q*p*math.cos(TAU*j/64), q*p*math.sin(TAU*j/64)*math.cos(t), q*p*math.sin(TAU*j/64)*math.sin(t) + z) for q, z in ((a, 0), (b, 0), (b, .003), (a, .003)) for j in range(64)]
                    g.add(ringv, [(m*64+j, m*64+(j+1) % 64, ((m+1) % 4)*64+(j+1) % 64, ((m+1) % 4)*64+j) for m in range(4) for j in range(64)], 1)
            o = g.out(f"planet_mesh_{k}", [c[k], gold], e); o.location = (0, 0, h)

    def set(self, t):
        P = pose(t)
        self.root.rotation_euler = (math.radians(P["shake"] * .5), math.radians(P["shake"]), 0)
        for h, a in zip(self.petals, P["petal"]):
            h.rotation_euler = (0, math.radians(a), h.rotation_euler[2])
        for k, e in enumerate(self.rings):
            e.location = (0, 0, P["ring_z"][k]); e.rotation_euler = (0, 0, P["ring_a"][k])
            self.planets[k].location = (P["planet_r"][k], 0, 0)
            grow = 1 + .28 * P["rise"][k]
            for row, tilt, rr in ((self.hi[k], P["leaf_hi"][k], .004), (self.lo[k], P["leaf_lo"][k], .002)):
                for o, a, s, jt, jy in row:
                    R_ = RING_R[k] + rr
                    o.matrix_basis = (Matrix.Translation((R_*math.cos(a), R_*math.sin(a), 0)) @ Matrix.Rotation(a + math.radians(jy), 4, "Z")
                                      @ Matrix.Rotation(-math.radians(tilt + jt), 4, "Y") @ Matrix.Diagonal((s*grow, s*grow, s*grow, 1)))
            tw = 1 + .22 * math.sin(t * 5 + k * 1.9)
            self.bulbs[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 26 * P["bulb"][k] * tw
        self.sun.location = (0, 0, P["sun_z"])
        s = max(1e-3, P["star"]); self.rays.scale = (s, s, s); self.rays.hide_render = P["star"] <= 0
        self.sunm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6 * P["sun_e"]
        self.raym.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.15 * P["sun_e"]


# ---------------------------------------------------------------- the stage
class Stage:
    def __init__(self):
        sc = bpy.context.scene
        w = bpy.data.worlds.new("dusk"); sc.world = w; w.use_nodes = True
        nt = w.node_tree; bg = nt.nodes["Background"]
        tc, sep, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0])
        e = rp.color_ramp.elements
        e[0].position, e[0].color = 0.0, (.010, .024, .040, 1); e[1].position, e[1].color = .55, (.002, .006, .018, 1)
        bg.inputs[1].default_value = 1.0
        # snow
        N, S = 150, 16.0; v = []
        for j in range(N + 1):
            for i in range(N + 1):
                a, b = 2*i/N - 1, 2*j/N - 1; x, y = S*a*abs(a)**.8, S*b*abs(b)**.8; d = math.hypot(x, y)
                z = -1.185 + .035*math.sin(x*.9 + .4)*math.sin(y*.7 + 1)*ss(.6, 3, d) + .02*math.sin(x*4 + y*3)*ss(.5, 1.5, d) + .035*math.exp(-((d-.47)/.12)**2)
                v.append((x, y, z))
        f = [(j*(N+1)+i, j*(N+1)+i+1, (j+1)*(N+1)+i+1, (j+1)*(N+1)+i) for j in range(N) for i in range(N)]
        sm = mat("snow", (.80, .86, .93), 0, .55); nt = sm.node_tree
        n1, bp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump"); n1.inputs["Scale"].default_value = 14; n1.inputs["Detail"].default_value = 8
        bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .06
        co = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(co.outputs["Object"], n1.inputs["Vector"])
        nt.links.new(n1.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
        mesh("snow", v, f, [sm])
        # out-of-focus lights in the distance
        cols = [(1, .50, .16)] * 5 + [(1, .75, .45)] * 2 + [(1, .10, .06), (.12, .8, .35)]
        ms = [mat(f"bokeh{i}", (0, 0, 0), emit=c, strength=2.6) for i, c in enumerate(cols)]
        for i in range(95):
            a = R.uniform(.05, .95) * math.pi; d = R.uniform(11, 21); g = Geo()
            if 1.24 < a < 1.62: a += .42       # keep the sky clear behind the finished tree
            g.ball((d*math.cos(a), d*math.sin(a), -.6 + 6.5 * R.random()**1.6), R.uniform(.05, .13), 0, 10, 6)
            o = g.out(f"bokeh_{i}", [R.choice(ms)]); o.visible_diffuse = o.visible_glossy = False
        # falling snow
        fm = mat("flake", (.95, .97, 1), 0, .6, emit=(.8, .9, 1), strength=.12); g = Geo(); g.ball((0, 0, 0), 1, 0, 8, 6); fl = g.out("flake", [fm], link=False)
        self.flakes = []
        for i in range(260):
            o = obj(f"flake_{i}", fl); s = R.uniform(.006, .014); o.scale = (s, s, s)
            self.flakes.append((o, R.uniform(-5, 5), R.uniform(-3.2, 6), R.uniform(0, 6), R.uniform(.32, .62), R.uniform(0, TAU)))
        # lamps
        def area(name, loc, size, power, col, spread, tgt=(0, 0, .3)):
            l = bpy.data.lights.new(name, "AREA"); l.shape = "DISK"; l.spread = math.radians(spread); l.size = size; l.energy = power; l.color = col
            o = obj(name, l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
        area("key", (-4.2, -4.2, 4.6), 2.0, 62, (1, .74, .48), 52); area("rim", (4.4, 3.8, 3.6), 1.6, 95, (.42, .66, 1), 60)
        area("fill", (4.5, -5.0, 1.8), 2.6, 9, (.62, .78, 1), 90).visible_glossy = False; area("top", (0, .6, 7), 2.2, 17, (1, .86, .70), 50).visible_glossy = False
        cam = bpy.data.cameras.new("cam"); cam.lens = 50; cam.dof.use_dof = True; cam.dof.aperture_fstop = .5
        self.cam = obj("cam", cam); sc.camera = self.cam

    def set(self, t):
        for o, x, y, z, v, ph in self.flakes:
            zz = (z - v * t) % 6 - 1.2
            o.location = (x + .14*math.sin(t*.9 + ph), y + .12*math.cos(t*.7 + ph*2), zz)
            o.hide_render = math.hypot(o.location.x, o.location.y) < 1.15 and zz < 1.0
        az, el, d, tg = camera(t); a, e = math.radians(az), math.radians(el); tg = Vector(tg)
        # composition offset runs along the camera's own right vector
        tgt = Vector((-math.sin(a) * tg.x, math.cos(a) * tg.x, tg.z))
        loc = tgt + d * Vector((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)))
        self.cam.location = loc; self.cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.dof.focus_distance = d - .55


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--range", nargs="+", type=int)
    ap.add_argument("--scale", type=float, default=100); ap.add_argument("--spp", type=int, default=48); ap.add_argument("--glb"); ap.add_argument("--noise", type=float, default=.05)
    A = ap.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; gift = Gift()
    if A.glb:
        for row in gift.hi + gift.lo:
            for o, *_ in row: bpy.data.objects.remove(o)
        me = bpy.data.meshes["leaf"]; obj("leaf", me)
        gift.hi = gift.lo = [[]] * 8; gift.set(0); gift.rays.scale = (1, 1, 1)
        bpy.ops.export_scene.gltf(filepath=A.glb, export_format="GLB", export_yup=False, export_animations=False, export_texcoords=False)
        return
    stage = Stage()
    for m in bpy.data.materials:              # tiny emitters glow but are not sampled as lamps (much faster)
        if m.name.startswith(("bulb", "bokeh", "flake", "satin", "star inlay")): m.cycles.emission_sampling = "NONE"
    sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = A.noise; c.adaptive_min_samples = 8
    c.use_light_tree = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transmission_bounces = 2
    c.sample_clamp_indirect = 4; c.sample_clamp_direct = 12; c.caustics_reflective = False; c.blur_glossy = .6
    r = sc.render; r.use_persistent_data = True; r.resolution_x, r.resolution_y, r.resolution_percentage = round(19.2 * A.scale), round(10.8 * A.scale), 100
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35
    r.image_settings.file_format = "PNG"
    n = int(DUR * FPS); todo = [int(x) for x in A.frames.split(",")] if A.frames else range(*A.range) if A.range else range(n)
    os.makedirs(A.out, exist_ok=True)
    for i in todo:
        p = os.path.abspath(f"{A.out}/{i:04d}.png")
        if os.path.exists(p): continue
        t = i / FPS; gift.set(t); stage.set(t); r.filepath = p; t0 = time.time()
        bpy.ops.render.render(write_still=True); print("frame", i, round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); main()
