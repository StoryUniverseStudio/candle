"""Builds the Candle node group: a tallow or wax candle, new or part burnt, with its wick. Imported by build.py."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


DRIPS = 9   # the most runs of tallow


def build():
    g, I, S = group('Candle')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .15, .01, 1, 'DISTANCE', 'Of the tallow, without the wick'); S(p, 'Width', 'Float', .021, .005, .1, 'DISTANCE', 'At the bottom'); S(p, 'Taper', 'Float', .12, 0, .8, 'FACTOR', 'Dipped candles are thinner at the top')
    p = I.new_panel('Burning'); S(p, 'Burnt', 'Float', .6, 0, 1, 'FACTOR', '0 is new. Above 0 the top is melted and the wick is black'); S(p, 'Drips', 'Float', .5, 0, 1, 'FACTOR', 'How many runs of tallow there are down the sides'); S(p, 'Drip length', 'Float', .045, .002, .5, 'DISTANCE', 'The longest one')
    p = I.new_panel('Wick'); S(p, 'Wick length', 'Float', .011, .001, .1, 'DISTANCE'); S(p, 'Wick width', 'Float', .0026, .0005, .02, 'DISTANCE'); S(p, 'Wick bend', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different candle for each number'); S(p, 'Unevenness', 'Float', .5, 0, 1, 'FACTOR', '0 comes from a mould, and 1 is dipped by hand'); S(p, 'Handling', 'Float', .3, 0, 1, 'FACTOR', 'Dents, and dirt')
    p = I.new_panel('Materials'); S(p, 'Tallow', 'Material'); S(p, 'Wick', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); zero = mul(lvl, 0.); H, R, B = gi['Length'], mul(gi['Width'], .5), gi['Burnt']; lit = q.gt(B, .001)
    def tube(around, up):
        cy = q.N('GeometryNodeMeshCylinder', fill_type='TRIANGLE_FAN'); q.L(around, cy.inputs['Vertices']); q.L(up, cy.inputs['Side Segments']); cy.inputs['Radius'].default_value = 1.; cy.inputs['Depth'].default_value = 2.; x, y, z = sep(q.here()); geo, C = q.keep(cy.outputs[0], dict(t=cl(mul(add(z, 1.), .5)), a=m('ARCTAN2', y, x), c=q.lt(add(mul(x, x), mul(y, y)), .25))); return geo, C['t'], C['a'], C['c']
    # the tallow: up the side for the first three quarters, then over the rim and into the hollow round the wick
    geo, t, a, c = tube(pick(lvl, 220., 40., 10.), pick(lvl, cl(m('ROUND', div(H, .00045)), 60., 900.), cl(m('ROUND', div(H, .004)), 24., 120.), 10.)); cs, sn = m('COSINE', a), m('SINE', a); s = cl(div(t, .8)); f = cl(div(sub(t, .8), .2)); f = q.sw(q.lt(t, .5), mx(f, c), 0.); foot = mul(q.lt(t, .5), c)
    ring = lambda k, sc, o: noise((mul(cs, k), mul(sn, k), 0.), sc, 2., o); melt = mul(B, noise((mul(cs, 1.), mul(sn, 1.), 0.), .8, 0., 3.), mul(R, .34), mid); h = mul(s, H); out = mul(R, sub(1., mul(gi['Taper'], q.pw(s, 1.4))))
    lumps = mul(gi['Unevenness'], add(mul(noise((0., 0., h), 26., 2., 5.), R, .055), mul(noise((mul(cs, R), mul(sn, R), h), 90., 2., 7.), .00035), mul(noise((mul(cs, R), mul(sn, R), h), 420., 2., 9.), .00005, hero)))
    drips = 0.
    for i in range(DRIPS):   # each run starts at the rim, thins out, and ends in a bead
        ang = q.rnd(20 + i, -3.14, 3.14); on = q.lt(q.rnd(40 + i), mul(gi['Drips'], lit)); far = mul(gi['Drip length'], q.rnd(60 + i, .15, 1.)); wide = q.rnd(80 + i, .0011, .0021); d = sub(H, h); wob = add(ang, mul(noise((0., 0., h), 60., 1., 30. + i), .10)); off = mul(m('ARCTAN2', m('SINE', sub(a, wob)), m('COSINE', sub(a, wob))), R); u = div(d, far)
        run = mul(q.gauss(div(off, wide)), mul(wide, .85), cl(mul(sub(1.04, u), 14.)), add(.55, mul(q.gauss(div(sub(u, .93), .09)), .75), mul(q.gauss(div(u, .2)), .3))); drips = mx(drips, mul(run, on, mid))
    rounded = q.pw(sub(1., q.pw(f, 2.6)), .5); new_r, new_z = mul(out, sub(1., f)), add(h, mul(R, .55, sub(1., m('SQRT', mx(sub(1., mul(sub(1., f), sub(1., f))), 0.))), -1.), mul(R, .55, f, 0.))   # a new candle has a rounded shoulder
    cup = mul(B, R, .50); lip = q.gauss(div(sub(f, .20), .17)); old_r = mul(out, sub(1., f)); old_z = add(h, mul(melt, q.pw(s, 14.)), mul(lip, R, .10), mul(ease(f, .10, .80), cup, -1.), mul(ease(f, .74, 1.), R, .20)); rad = mul(q.sw(lit, new_r, old_r), sub(1., foot)); z = q.sw(lit, new_z, old_z); side = mul(q.lt(f, .0001), sub(1., foot)); rad = add(rad, mul(add(lumps, drips), sub(1., f), sub(1., foot))); dent = mul(cl(mul(sub(noise((mul(cs, R), mul(sn, R), h), 60., 2., 11.), .62), 2.6)), gi['Handling'], -.0007, side, mid); rad = add(rad, dent)
    pos = xyz(mul(rad, cs), mul(rad, sn), z); geo, F = q.keep(geo, dict(u=add(s, mul(f, .1)), v=div(a, 6.2832), soot=mul(lit, ease(f, .70, 1.), .8), grime=cl(mul(gi['Handling'], add(.3, mul(noise((mul(cs, R), mul(sn, R), h), 40., 3., 13.), .6)))), thin=cl(add(mul(s, s, .5), mul(drips, 350.))))); geo = q.move(geo, pos); geo = q.store(geo, 'UVMap', xyz(mul(F['u'], H), mul(F['v'], R, 6.2832), 0.), 'FLOAT2', 'CORNER'); geo = q.store(q.store(q.store(geo, 'soot', F['soot']), 'grime', F['grime']), 'cavity', zero); geo = q.paint(geo, 'Tallow')
    # the wick: loosely twisted cotton
    wk, t, a, c = tube(pick(lvl, 48., 10., 5.), pick(lvl, 90., 10., 3.)); W, r = add(gi['Wick length'], mul(R, .6)), mul(gi['Wick width'], .5); base = sub(H, mul(lit, cup)); base = sub(base, mul(R, .5)); cs, sn = m('COSINE', a), m('SINE', a); bare = cl(div(sub(mul(t, W), mul(R, .6)), gi['Wick length'])); strand = mul(m('COSINE', add(mul(a, 3.), mul(t, W, 2600.))), .13, mid); fuzz = mul(noise((mul(cs, r), mul(sn, r), mul(t, W)), 2600., 2., 15.), .16, hero); knob = mul(q.gauss(div(sub(t, .93), .07)), B, .35); rr = mul(r, add(1., strand, fuzz, knob), sub(1., c), sub(1., mul(ease(t, .94, 1.), .5)))
    lean = mul(gi['Wick bend'], gi['Wick length'], .75, bare, bare); way = q.rnd(12, -3.14, 3.14); wob = mul(noise((0., 0., mul(t, W)), 230., 1., 17.), r, .7, bare); up = sub(add(base, mul(t, W)), mul(gi['Wick bend'], gi['Wick length'], .28, bare, bare)); wk, F = q.keep(wk, dict(t=t, v=div(a, 6.2832), soot=mul(lit, cl(add(.45, mul(bare, 1.4)))))); wk = q.move(wk, xyz(add(mul(rr, cs), mul(lean, m('COSINE', way)), wob), add(mul(rr, sn), mul(lean, m('SINE', way))), up)); wk = q.store(wk, 'UVMap', xyz(mul(F['t'], W), mul(F['v'], .008), 0.), 'FLOAT2', 'CORNER'); wk = q.store(q.store(q.store(wk, 'soot', F['soot']), 'grime', zero), 'cavity', zero); wk = q.paint(wk, 'Wick')
    q.finish(q.join(geo, wk) if hasattr(q, 'join') else join(q, geo, wk), q.gt(H, 0.), .75); menu.default_value = 'Hero'; return g
