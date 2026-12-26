"""PEAKS kit: fast numpy mesh builder, winter materials with painted aerial perspective, and generators (masonry, snow, pines, houses, props, baked particles).
MB.out() writes the same 'ec' / 'rest' data C.finish would, but part by part, so grain follows every board."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
from lcd.mat import T, rgb, dabs
PRE = 'PEAKS_'; Z = np.array([0, 0, 1.])
def nrm(a): a = np.asarray(a, float); return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def rotz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def eul(x=0, y=0, z=0): return np.array(Matrix.Rotation(z, 3, 'Z') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(x, 3, 'X'))
def ss(a, b, x): return C.smoothstep(a, b, x)
# ------------------------------------------------------------------ mesh builder
def _boxt():
    V = [(sx, sy, sz, a) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1) for a in range(3)]; ix = {v: i for i, v in enumerate(V)}; F = []; E = []
    pos = np.array([[v[k] * (1 if v[3] == k else .8) for k in range(3)] for v in V])
    def add(q, e):
        p = pos[list(q)]; n = np.cross(p[1] - p[0], p[2] - p[0]); q = list(q) if n @ p.mean(0) > 0 else list(q)[::-1]; F.append(q + [-1] * (4 - len(q))); E.append(e)
    def key(d, a): return ix[(d[0], d[1], d[2], a)]
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1): add([key({a: s, b: i, c: j}, a) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0)
        for i in (-1, 1):
            for j in (-1, 1): add([key({a: -1, b: i, c: j}, b), key({a: 1, b: i, c: j}, b), key({a: 1, b: i, c: j}, c), key({a: -1, b: i, c: j}, c)], 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): add([ix[(sx, sy, sz, a)] for a in range(3)], 1)
    S = np.array([v[:3] for v in V], float); A = np.array([v[3] for v in V]); return S, A, np.array(F), np.array(E)
_BS, _BA, _BF, _BE = _boxt()
class MB:
    LOD = 0      # 1 = plain boxes (12 triangles) for things seen from far away
    def __init__(s, seed=0): s.V, s.F, s.Mi, s.E, s.Rr, s.Tn, s.Sm = [], [], [], [], [], [], []; s.n = 0; s.mats = []; s.R = np.random.RandomState(seed); s.X = [(np.eye(3), np.zeros(3), 1.)]; s.marks = {}
    def push(s, R=np.eye(3), t=(0, 0, 0), k=1.): A, b, q = s.X[-1]; s.X.append((A @ np.asarray(R, float), A @ (np.asarray(t, float) * q) + b, q * k)); return s
    def pop(s): s.X.pop(); return s
    def mark(s, name, p): A, b, q = s.X[-1]; s.marks[name] = A @ (np.asarray(p, float) * q) + b
    def raw(s, v, f, mat, ec=.5, rest=None, tint=None, smooth=False):
        """v Nx3, f Mx3 or Mx4 (-1 pads a triangle). ec: number, per face, per vertex, or 'auto'. tint: rgb or per vertex."""
        v = np.asarray(v, float); f = np.asarray(f, int); f = np.c_[f, np.full(len(f), -1)] if f.shape[1] == 3 else f; A, b, q = s.X[-1]
        if mat not in s.mats: s.mats.append(mat)
        if isinstance(ec, str): ec = auto_ec(v, f); e = ec[np.maximum(f, 0)]
        elif np.ndim(ec) == 0: e = np.full(f.shape, float(ec))
        elif len(ec) == len(f) and len(ec) != len(v): e = np.repeat(np.asarray(ec, float)[:, None], 4, 1)
        else: e = np.asarray(ec, float)[np.maximum(f, 0)]
        s.V.append(v * q @ A.T + b); s.F.append(np.where(f >= 0, f + s.n, -1)); s.Mi.append(np.full(len(f), s.mats.index(mat))); s.E.append(e); s.Rr.append(v if rest is None else rest); s.Tn.append(np.broadcast_to(np.asarray((1, 1, 1) if tint is None else tint, float), (len(v), 3))); s.Sm.append(np.full(len(f), smooth)); s.n += len(v); return s
    def boxes(s, c, sz, mat, R=None, ch=.015, tint=None, tv=.0, jit=0.):
        """Many chamfered boxes. c Nx3, sz Nx3 (full size), R Nx3x3. Grain runs along each box's longest side. tv = random brightness per box."""
        c = np.atleast_2d(np.asarray(c, float)); n = len(c); sz = np.broadcast_to(np.asarray(sz, float), (n, 3)); h = sz / 2
        if MB.LOD:
            l = np.array([(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float)[None] * h[:, None]; w = l if R is None else np.einsum('nij,nkj->nki', np.broadcast_to(np.asarray(R, float), (n, 3, 3)), l); f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); ax = h.argmax(1); rst = l.copy(); q = ax == 0; rst[q] = rst[q][..., [2, 1, 0]]; q = ax == 1; rst[q] = rst[q][..., [0, 2, 1]]; rst += s.R.uniform(-40, 40, (n, 1, 3)); tn = np.ones((n, 8, 3)) * (1 if tint is None else np.asarray(tint, float) if np.ndim(tint) == 1 else np.asarray(tint, float)[:, None]) * s.R.uniform(1 - tv, 1 + tv * .6, (n, 1, 1)); return s.raw((w + c[:, None]).reshape(-1, 3), (f[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4), mat, .5, rst.reshape(-1, 3), tn.reshape(-1, 3))
        ch = np.minimum(ch, h.min(1) * .45)[:, None, None]
        l = _BS[None] * (h[:, None, :] - ch * (np.arange(3)[None, None, :] != _BA[None, :, None])); lo = l + (s.R.normal(0, jit, l.shape) if jit else 0); ax = h.argmax(1); rst = l.copy()
        for a in (0, 1): q = ax == a; rst[q] = rst[q][..., [2, 1, 0] if a == 0 else [0, 2, 1]]
        rst += s.R.uniform(-40, 40, (n, 1, 3)); w = lo if R is None else np.einsum('nij,nkj->nki', np.broadcast_to(np.asarray(R, float), (n, 3, 3)), lo); w = w + c[:, None]; f = (_BF[None] + (np.arange(n) * 24)[:, None, None] * 1); f = np.where(_BF[None] < 0, -1, f)
        tn = np.ones((n, 24, 3)) * (np.asarray(tint, float) if tint is None or np.ndim(tint) == 1 else np.asarray(tint, float)[:, None, :]) if tint is not None else np.ones((n, 24, 3)); tn = tn * s.R.uniform(1 - tv, 1 + tv * .6, (n, 1, 1)); return s.raw(w.reshape(-1, 3), f.reshape(-1, 4), mat, np.tile(np.where(_BE, .84, .5), n), rst.reshape(-1, 3), tn.reshape(-1, 3))
    def box(s, c, sz, mat, rot=(0, 0, 0), **k): return s.boxes([c], [sz], mat, R=eul(*rot)[None], **k)
    def beam(s, a, b, w, h, mat, up=Z, **k):
        """Box from a to b, w wide and h high."""
        a, b = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float)); d = b - a; ln = np.linalg.norm(d, axis=1); x = nrm(d); u = np.broadcast_to(np.asarray(up, float), x.shape); y = np.cross(u, x); bad = np.linalg.norm(y, axis=1) < 1e-3; y[bad] = np.cross([1., 0, 0], x[bad]); y = nrm(y); z = np.cross(x, y); return s.boxes((a + b) / 2, np.c_[ln, np.broadcast_to(w, len(a)), np.broadcast_to(h, len(a))], mat, R=np.stack([x, y, z], 2), **k)
    def stones(s, q, n, mat, c=.035, proud=.05, jit=.012, tv=.22, hue=.05, seed=None):
        """Masonry relief: q Nx4x3 block corners (counter-clockwise from outside), n Nx3 or 3 outward normals. Every block gets its own depth, wear and tone; shared corners keep the wall closed."""
        q = np.asarray(q, float); N = len(q); n = np.broadcast_to(np.asarray(n, float), (N, 3)); r = s.R; m = q.mean(1, keepdims=True); L_ = np.linalg.norm(q - m, axis=2, keepdims=True) + 1e-9; k = np.minimum(c * 1.4 / L_, .32); pr = proud * r.uniform(.35, 1.15, (N, 1, 1)); fr = q + (m - q) * k + n[:, None] * pr + r.normal(0, jit, (N, 4, 3)); v = np.concatenate([fr, q], 1).reshape(-1, 3)
        t = np.array([[0, 1, 2, 3]] + [[i + 4, (i + 1) % 4 + 4, (i + 1) % 4, i] for i in range(4)]); f = (t[None] + np.arange(N)[:, None, None] * 8).reshape(-1, 4); e = np.zeros((N, 8)) + .1; e[:, :4] = .60; tn = r.uniform(1 - tv, 1 + tv, (N, 1, 1)) * (1 + r.normal(0, hue, (N, 1, 1)) * np.array([1, 0, -1.])); s.raw(v, f, mat, e.ravel(), v + np.repeat(r.uniform(-9, 9, (N, 3)), 8, 0), np.repeat(tn, 8, 1).reshape(-1, 3)); return s
    def wall(s, o, u, v, W, H, mat, bw=.62, bh=.34, skip=None, n=None, **k):
        """Flat coursed stone wall: origin o, unit directions u (along) and v (up). skip(cx, cy) -> True leaves a hole."""
        o, u, v = (np.asarray(a, float) for a in (o, u, v)); rows = max(1, round(H / bh)); ys = np.r_[0, np.cumsum(s.R.uniform(.8, 1.2, rows))]; ys *= H / ys[-1]; Q = []
        for i in range(rows):
            xs = np.r_[0, np.cumsum(s.R.uniform(.6, 1.45, max(1, round(W / bw))))]; xs *= W / xs[-1]
            for a, b in zip(xs[:-1], xs[1:]):
                if skip is None or not skip((a + b) / 2, (ys[i] + ys[i + 1]) / 2): Q.append([(a, ys[i]), (b, ys[i]), (b, ys[i + 1]), (a, ys[i + 1])])
        if Q: Q = np.array(Q); s.stones(o + Q[..., :1] * u + Q[..., 1:] * v, np.cross(u, v) if n is None else n, mat, **k)
        return s
    def grid(s, P, mat, ec='auto', smooth=True, tint=None, rest=None, flip=False, closed=False):
        """P (a, b, 3) lattice of points."""
        a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b if closed else b - 1), indexing='ij'); j2 = (j + 1) % b; f = np.stack([i * b + j, (i + 1) * b + j, (i + 1) * b + j2, i * b + j2], -1).reshape(-1, 4); return s.raw(P.reshape(-1, 3), f[:, ::-1] if flip else f, mat, ec, rest, tint, smooth)
    def tube(s, P, r, mat, n=8, cap=True, ec=.5, tint=None, smooth=True, wob=0.):
        """Round bar, rope or trunk along points P with radius r (number or per point). Grain follows the length."""
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); t = nrm(np.gradient(P, axis=0)); ref = np.array([0, 0, 1.]) if abs(t[:, 2]).mean() < .8 else np.array([1., 0, 0]); x = nrm(np.cross(t, ref)); y = np.cross(t, x); a = np.arange(n) * 2 * np.pi / n; ring = np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * y[:, None]; rr = r[:, None, None] * (1 + (s.R.normal(0, wob, (len(P), n, 1)) if wob else 0)); Q = P[:, None] + ring * rr; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o = s.R.uniform(-30, 30, 3); rst = np.concatenate([np.cos(a)[None, :, None] * r[:, None, None], np.sin(a)[None, :, None] * r[:, None, None], np.broadcast_to(d[:, None, None], (len(P), n, 1))], 2) + o; s.grid(Q, mat, ec=ec, smooth=smooth, tint=tint, rest=rst.reshape(-1, 3), closed=True, flip=True)
        if cap:
            for e, fl in ((0, 0), (-1, 1)): v = np.r_[Q[e], P[e][None] + t[e] * (r[e] * .15 * (1 if fl else -1))]; f = np.array([[i, (i + 1) % n, n] for i in range(n)]); s.raw(v, f if not fl else f[:, ::-1], mat, .62, None, tint, smooth)
        return s
    def lathe(s, pr, mat, n=16, c=(0, 0, 0), tint=None, smooth=True, ec='auto', R=None):
        """Profile [(r, z)...] turned around z."""
        pr = np.array(pr, float); a = np.arange(n) * 2 * np.pi / n; Q = np.stack([np.outer(pr[:, 0], np.cos(a)), np.outer(pr[:, 0], np.sin(a)), np.repeat(pr[:, 1:2], n, 1)], -1); Q = Q if R is None else Q @ np.asarray(R).T; return s.grid(Q + np.asarray(c, float), mat, ec=ec, smooth=smooth, tint=tint, closed=True, flip=True)
    def out(s, name, c=None, loc=None, rot=None, parent=None, obj=True):
        V, F, E = np.concatenate(s.V), np.concatenate(s.F), np.concatenate(s.E); ok = F >= 0; cnt = ok.sum(1); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(int(cnt.sum())); me.loops.foreach_set('vertex_index', F[ok].astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(cnt)[:-1]].astype(np.int32)); me.polygons.foreach_set('material_index', np.concatenate(s.Mi).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.concatenate(s.Sm)); me.update(calc_edges=True)
        for m in s.mats: me.materials.append(m)
        a = me.attributes.new('ec', 'FLOAT', 'CORNER'); a.data.foreach_set('value', E[ok].astype(np.float32)); C.attr(me, 'rest', np.concatenate(s.Rr), 'FLOAT_VECTOR'); C.attr(me, 'tint', np.c_[np.concatenate(s.Tn), np.ones(len(V))], 'FLOAT_COLOR')
        o = bpy.data.objects.new(name, me); C.link(o, c)
        if loc is not None: o.location = loc
        if rot is not None: o.rotation_euler = rot
        if parent: o.parent = parent
        return o
    def tris(s): return int(sum((f >= 0).sum() - 2 * len(f) for f in s.F))
def auto_ec(v, f, gain=1.6):
    q = f[:, 3] >= 0; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], np.where(q[:, None], f[:, [2, 3]], f[:, [2, 0]]), f[q][:, [3, 0]]]); p = v[np.maximum(f, 0)]; fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n = np.zeros_like(v)
    for k in range(4): m = f[:, k] >= 0; np.add.at(n, f[m, k], fn[m])
    n = nrm(n); d = nrm(v[e[:, 1]] - v[e[:, 0]]); k = np.zeros(len(v)); c = np.zeros(len(v)); np.add.at(k, e[:, 0], -(d * n[e[:, 0]]).sum(1)); np.add.at(k, e[:, 1], (d * n[e[:, 1]]).sum(1)); np.add.at(c, e.ravel(), 1); k /= np.maximum(c, 1); return np.clip(.5 + C.smooth_field(k, e, 1) * gain, 0, 1)
# ------------------------------------------------------------------ materials
HAZE = dict(cool='#4a5f97', warm='#e08e86', d0=60., dist=1500., top=.86, mist='#7f93c4', mz=-46., mh=22., md=420., mamt=.55, dir=(.31, .95, .02))
def haze(m, **k):
    """Painted aerial perspective, camera rays only: distance haze that warms towards the glow, plus low valley mist. No volume, no noise."""
    h = {**HAZE, **k}; t = T(m.node_tree); o = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; cd = t.n('ShaderNodeCameraData').outputs[2]; g = t.n('ShaderNodeNewGeometry'); pz = t.n('ShaderNodeSeparateXYZ', {0: g.outputs[0]}).outputs[2]; pos = g.outputs[0]
    d = t.m('MAXIMUM', t.m('SUBTRACT', cd, h['d0']), 0.); f = t.m('MULTIPLY', t.m('SUBTRACT', 1., t.m('EXPONENT', t.m('DIVIDE', d, -h['dist']))), h['top']); q = t.v('DOT_PRODUCT', t.v('SCALE', g.outputs[4]) if 0 else g.outputs[4], tuple(-Vector(h['dir']).normalized())); wm = t.rng(q, .55, 1., 0, 1); col = t.mix(wm, rgb(h['cool']), rgb(h['warm']))
    if h['mamt']:
        br = t.rng(t.noise(t.stretch(pos, (.006, .006, .02)), 1., 3), .3, .7, .45, 1.25); low = t.m('EXPONENT', t.m('DIVIDE', t.m('MAXIMUM', t.m('SUBTRACT', pz, h['mz']), 0.), -h['mh'])); mi = t.m('MULTIPLY', t.m('MULTIPLY', t.m('MULTIPLY', low, br), t.m('SUBTRACT', 1., t.m('EXPONENT', t.m('DIVIDE', d, -h['md'])))), h['mamt'], clamp=True); col = t.mix(t.m('DIVIDE', mi, t.m('ADD', t.m('ADD', f, mi), .001)), col, t.mix(t.m('MULTIPLY', wm, .6), rgb(h['mist']), rgb(h['warm']))); f = t.m('SUBTRACT', 1., t.m('MULTIPLY', t.m('SUBTRACT', 1., f), t.m('SUBTRACT', 1., mi)))
    f = t.m('MULTIPLY', f, t.n('ShaderNodeLightPath').outputs[0]); e = t.n('ShaderNodeEmission', {'Color': col, 'Strength': h.get('power', .52)}); x = t.n('ShaderNodeMixShader', {0: f, 1: src, 2: e.outputs[0]}); t.L.new(x.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def dust(m, amt=.6, scale=3., col='#dfe8f6'):
    """Powder snow on every surface that faces up: mixes into the base colour of a painted material."""
    t = T(m.node_tree); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color'].links[0].from_socket; g = t.n('ShaderNodeNewGeometry'); z = t.n('ShaderNodeSeparateXYZ', {0: g.outputs[1]}).outputs[2]; f = t.rng(t.m('ADD', z, t.m('MULTIPLY', t.m('SUBTRACT', t.noise(g.outputs[0], scale, 5, .65), .5), 1.1)), 1.02 - amt * .8, 1.16 - amt * .8); t.L.new(t.mix(f, s, rgb(col)), b.inputs['Base Color'])
    if m.metallic > .5: t.L.new(t.m('MULTIPLY', t.m('SUBTRACT', 1., f), m.metallic), b.inputs['Metallic'])
    return m
def _get(name, make, hz=None, ds=0.):
    n = PRE + name
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = make(n)
    if ds: dust(m, ds)
    if hz is not None: haze(m, **hz)
    m.use_fake_user = False; return m
CTX = dict(haze=None)            # set CTX['haze'] = {} (or overrides) before building a big landscape
def pm(preset, suffix='', ds=0., hz='ctx', **k):
    """Film preset with department name, snow dust and haze."""
    h = CTX['haze'] if hz == 'ctx' else hz; sf = (suffix and '_' + suffix) + ('_h' if h is not None else ''); return _get(preset + sf, lambda n: M.paint(n, **{**M.PRESET[preset], 'tint_attr': 'tint', 'space': 'rest', **k}), h, ds)
def paint(name, ds=0., hz='ctx', **k): h = CTX['haze'] if hz == 'ctx' else hz; return _get(name + ('_h' if h is not None else ''), lambda n: M.paint(n, **{'tint_attr': 'tint', 'space': 'rest', **k}), h, ds)
def snowm(suffix='', stroke=3., sss=0., **k): return pm('snow', suffix or 'soft', stroke=stroke, sss=sss, **{'space': 'object', **k})
def window_glow(name='win', col='#ff9a3c', power=9., sample=False, hz='ctx'):
    """Lit window: warm pane, brighter towards the lower middle, uneven like old glass and curtains."""
    def mk(n):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); p = t.attr('rest', True); a = t.noise(p, 1.7, 3); b = t.noise(p, 7., 3); f = t.m('ADD', t.m('MULTIPLY', a, .9), t.m('MULTIPLY', b, .35)); c = t.mix(t.rng(f, .35, .85), rgb('#e2571a'), t.mix(t.rng(f, .6, .95), rgb(col), rgb('#ffd890'))); tc = t.n('ShaderNodeAttribute', attribute_name='tint').outputs[0]; e = t.n('ShaderNodeEmission', {'Color': t.mix(1., c, tc, 'MULTIPLY'), 'Strength': t.m('MULTIPLY', power, t.rng(f, .3, .9, .45, 1.25))}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(e.outputs[0], o.inputs[0]); m.diffuse_color = rgb(col); return m
    h = CTX['haze'] if hz == 'ctx' else hz; m = _get(name + ('_h' if h is not None else ''), mk, h); m.cycles.emission_sampling = 'AUTO' if sample else 'NONE'; return m
def dark_glass(name='winoff'): return paint(name, base='#1b2740', shade='#0c1326', light='#5a78a8', stroke=6, rough=.12, bump=.05, coat=.6)
def terrain_mat(name, stroke=.5, rock_scale=.12, hz='ctx', sharp=1., near_=False, wind=(.94, .34)):
    """Snow over rock. Vertex attributes: 'snow' (0..1 cover) and 'ec'. Dabs follow metres; rock has tilted strata, cracks and snow caught in ledges."""
    def mk(n):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); g = t.n('ShaderNodeNewGeometry'); p = g.outputs[0]; nz = t.n('ShaderNodeSeparateXYZ', {0: g.outputs[1]}).outputs[2]; ec = t.attr('ec'); sn = t.attr('snow')
        d1, _, r1 = dabs(t, p, stroke, (1, .45, .6), (.2, .1, .5)); d2, _, r2 = dabs(t, p, stroke * 2.9, (.4, 1, .8), (.4, .2, 1.1)); big = t.noise(p, stroke * .14, 4)
        s = t.m('ADD', t.m('MULTIPLY', d1, .42), t.m('ADD', t.m('MULTIPLY', d2, .2), t.m('MULTIPLY', big, .75))); s = t.m('ADD', s, t.m('MULTIPLY', t.m('SUBTRACT', ec, .5), 1.1))
        sc = t.mix(t.rng(s, .30, .80), rgb('#a9bde2'), rgb('#dfe7f4')); sc = t.mix(t.rng(s, .7, 1.05), sc, rgb('#fffdf8')); sc = t.mix(t.m('MULTIPLY', t.rng(d2, .55, .95), .16), sc, rgb('#c9b8dc'))
        q = t.stretch(p, (rock_scale * .55, rock_scale * .55, rock_scale * 3.4), (.22, -.16, 0)); q = t.v('ADD', q, t.scale(t.noise(p, rock_scale * .9, 3, col=True), .9)); st = t.noise(q, 1.6, 5, .62); ck = t.n('ShaderNodeTexVoronoi', {'Vector': t.v('ADD', t.stretch(p, (rock_scale * 2.2, rock_scale * 2.2, rock_scale * .8), (0, .2, .4)), t.scale(t.noise(p, rock_scale * 3, 4, col=True), .8)), 'Scale': 1., 'Detail': 2.}, feature='F1').outputs[0]; rk = t.m('ADD', t.m('MULTIPLY', st, .8), t.m('ADD', t.m('MULTIPLY', ck, .35), t.m('ADD', t.m('MULTIPLY', d1, .18), t.m('MULTIPLY', t.m('SUBTRACT', ec, .5), .9))))
        rc = t.mix(t.rng(rk, .42, .70), rgb('#1d2136'), rgb('#4d5165')); rc = t.mix(t.rng(rk, .66, .95), rc, rgb('#9a94a0')); rc = t.mix(t.m('MULTIPLY', t.rng(t.noise(p, rock_scale * .5, 3), .5, .7), .45), rc, rgb('#5a4550'))
        led = t.m('MULTIPLY', t.m('SUBTRACT', t.noise(q, 2.7, 5, .7), .5), .95 * sharp); f = t.m('ADD', t.m('ADD', sn, led), t.m('MULTIPLY', t.m('SUBTRACT', nz, .72), .55)); f = t.rng(f, .44, .58)
        b = t.n('ShaderNodeBsdfPrincipled'); t.set(b, 'Base Color', t.mix(f, rc, sc)); t.set(b, 'Roughness', t.fmix(f, .82, .7)); t.set(b, 'Specular IOR Level', .3)
        nb = t.n('ShaderNodeBump', {'Strength': .32, 'Distance': .2 / stroke, 'Height': t.m('ADD', t.m('MULTIPLY', t.m('SUBTRACT', 1., r1), .6), t.m('MULTIPLY', t.m('SUBTRACT', 1., r2), .3))}).outputs[0]
        nr = t.n('ShaderNodeBump', {'Strength': 1., 'Distance': .14 / rock_scale, 'Height': t.m('ADD', t.m('MULTIPLY', st, 1.), t.m('MULTIPLY', ck, .5))}).outputs[0]
        if near_: w = t.noise(t.stretch(p, (1.3, .24, .6), (0, 0, math.atan2(wind[1], wind[0]) + 1.57)), 2.2, 4, .6, .6); fr = t.noise(p, 26, 5, .7); nb = t.n('ShaderNodeBump', {'Strength': .55, 'Distance': .09, 'Height': t.m('ADD', w, t.m('MULTIPLY', fr, .09)), 'Normal': nb}).outputs[0]
        t.set(b, 'Normal', t.n('ShaderNodeMix', {0: f} , data_type='VECTOR').outputs[1] if 0 else _nmix(t, f, nr, nb)); o = t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0], o.inputs[0]); m.diffuse_color = rgb('#c8d6ee'); return m
    h = CTX['haze'] if hz == 'ctx' else hz; return _get(name + ('_h' if h is not None else ''), mk, h)
def _nmix(t, f, a, b): x = t.n('ShaderNodeVectorMath', {0: a}, operation='SCALE'); t.set(x, 'Scale', t.m('SUBTRACT', 1., f)); y = t.n('ShaderNodeVectorMath', {0: b}, operation='SCALE'); t.set(y, 'Scale', f); return t.v('NORMALIZE', t.v('ADD', x.outputs[0], y.outputs[0]))
def ice_mat(name='ice', deep='#123a58', mid='#2f7399', pale='#a9d3e6', sc=.16, snow=.5, hz='ctx', crack=1.):
    """River and harbour ice: dark clear plates, white fracture lines at three sizes, wind-blown snow lying in patches."""
    def mk(n):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); p = t.n('ShaderNodeNewGeometry').outputs[0]; w = t.v('ADD', p, t.scale(t.noise(p, sc * 2.2, 4, col=True), .55 / sc)); fl = t.stretch(w, (1, 1, 0)); cr = 0.
        for k, wd, a in ((1., .012, 1.), (2.6, .016, .7), (7., .022, .35)): x = t.n('ShaderNodeTexVoronoi', {'Vector': fl, 'Scale': sc * k}, feature='DISTANCE_TO_EDGE').outputs[0]; cr = t.m('ADD', cr, t.m('MULTIPLY', t.rng(x, wd * 1.8, 0.), a * crack))
        pl = t.n('ShaderNodeSeparateColor', {0: t.n('ShaderNodeTexVoronoi', {'Vector': fl, 'Scale': sc}).outputs[1]}).outputs[0]; d1, _, r1 = dabs(t, p, sc * 9); c = t.mix(t.rng(t.m('ADD', t.m('MULTIPLY', pl, .6), t.m('MULTIPLY', t.noise(p, sc * 3, 5, .6), .7)), .3, .95), rgb(deep), rgb(mid)); c = t.mix(t.m('MULTIPLY', d1, .22), c, rgb(pale)); c = t.mix(t.m('MINIMUM', cr, .85), c, rgb('#e4f2f8'))
        sn = t.rng(t.m('ADD', t.noise(t.stretch(p, (1, .5, 1), (0, 0, .5)), sc * 1.3, 6, .62), t.m('MULTIPLY', t.attr('snow'), .55)), .66 - snow * .2, .74 - snow * .2); c = t.mix(sn, c, t.mix(d1, rgb('#b9cbe8'), rgb('#eef3fb'))); b = t.n('ShaderNodeBsdfPrincipled'); t.set(b, 'Base Color', c); t.set(b, 'Roughness', t.fmix(sn, t.m('ADD', .1, t.m('MULTIPLY', t.noise(p, sc * 20, 4), .22)), .75)); t.set(b, 'Specular IOR Level', .55)
        t.set(b, 'Normal', t.n('ShaderNodeBump', {'Strength': .5, 'Distance': .05, 'Height': t.m('ADD', t.m('MULTIPLY', cr, -.5), t.m('ADD', t.m('MULTIPLY', sn, 1.2), t.m('MULTIPLY', t.noise(p, 1.1, 4), .35)))}).outputs[0]); o = t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0], o.inputs[0]); return m
    h = CTX['haze'] if hz == 'ctx' else hz; return _get(name + ('_h' if h is not None else ''), mk, h)
def icicle_mat(hz='ctx'): return paint('icicle', hz=hz, base='#a9cbe6', shade='#5f8ac0', light='#f4fbff', stroke=12, rough=.08, bump=.12, coat=.7, spec=.7)
def puff_mat(name='puff', base='#eef3ff', shade='#6f86c4', soft=.55, dens=1., power=1., hz=None, emit=0.):
    """Powder and smoke billows as soft-edged surfaces: alpha falls at the silhouette and breaks up with noise. Point/instance attribute 'fade' (0..1) thins a puff."""
    def mk(n):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); tc = t.n('ShaderNodeTexCoord').outputs['Object']; oi = t.n('ShaderNodeObjectInfo').outputs[5]; p = t.v('ADD', tc, t.scale(t.n('ShaderNodeCombineXYZ', {0: oi, 1: oi, 2: 0.}).outputs[0], 37.)); d1, _, r1 = dabs(t, p, 2.6); f = t.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs[1]; ns = t.noise(p, 2.4, 5, .65); ec = t.attr('ec')
        a = t.rng(t.m('ADD', t.m('POWER', t.m('SUBTRACT', 1., f), power), t.m('MULTIPLY', t.m('SUBTRACT', ns, .5), .75)), .08, .08 + soft); fd = t.n('ShaderNodeAttribute', attribute_name='fade', attribute_type='INSTANCER').outputs[2]; a = t.m('MULTIPLY', t.m('MULTIPLY', a, fd), dens, clamp=True)
        c = t.mix(t.rng(t.m('ADD', t.m('MULTIPLY', d1, .4), t.m('MULTIPLY', ec, .8)), .35, .85), rgb(shade), rgb(base)); df = t.n('ShaderNodeBsdfDiffuse', {'Color': c, 'Normal': t.n('ShaderNodeBump', {'Strength': .5, 'Distance': .25, 'Height': ns}).outputs[0]}); tl = t.n('ShaderNodeBsdfTranslucent', {'Color': c}); x = t.n('ShaderNodeMixShader', {0: .42, 1: df.outputs[0], 2: tl.outputs[0]}).outputs[0]
        if emit: x = t.n('ShaderNodeAddShader', {0: x, 1: t.n('ShaderNodeEmission', {'Color': c, 'Strength': emit}).outputs[0]}).outputs[0]
        y = t.n('ShaderNodeMixShader', {0: a, 1: t.n('ShaderNodeBsdfTransparent').outputs[0], 2: x}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(y.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; return m
    return _get(name, mk, hz)
# ------------------------------------------------------------------ snow shapes
def rnd_edge(e, r): q = np.clip(e / r, 0, 1); return np.sqrt(np.maximum(1 - (1 - q)**2, 0))
def snow_pad(mb, o, u, v, W, D, th, mat, nu=8, nv=6, r=None, lump=.25, sag=0., seed=0, up=None):
    """Thick soft slab of snow on a rectangle: corner o, unit directions u, v, size W x D. Rounded lips hang slightly over the edge."""
    o, u, v = (np.asarray(a, float) for a in (o, u, v)); n = np.cross(u, v) if up is None else np.asarray(up, float); n = n * (1 if n[2] >= 0 else -1); r = r or min(W, D, th * 3) * .45; a = np.r_[0, np.linspace(.02, .98, nu - 1), 1] * W; b = np.r_[0, np.linspace(.04, .96, nv - 1), 1] * D; A, B = np.meshgrid(a, b, indexing='ij'); e = np.minimum(np.minimum(A, W - A), np.minimum(B, D - B)); P = o + A[..., None] * u + B[..., None] * v; k = C.fbm(P.reshape(-1, 3) + seed * 7.7, 1.4 / max(th * 4, .2), 3).reshape(A.shape); h = th * rnd_edge(e + .02 * r, r) * (1 + lump * k); return mb.grid(P + h[..., None] * n - (sag * (1 - rnd_edge(e, r)))[..., None] * Z, mat, flip=np.cross(u, v)[2] < 0)
def snow_ridge(mb, P, w, h, mat, up=Z, side=None, n=7, var=.35, seed=0):
    """Snow lying along a line of points (walls, rails, copings): rounded cross-section with lumps."""
    P = np.asarray(P, float); t = nrm(np.gradient(P, axis=0)); sd = nrm(np.cross(t, Z)) if side is None else np.broadcast_to(np.asarray(side, float), P.shape); a = np.linspace(0, np.pi, n); k = 1 + var * C.fbm(P + seed * 3.1, 1.1, 3); e = np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]); k = k * np.where(e == 0, .02, 1); return mb.grid(P[:, None] + (np.cos(a)[None] * (w / 2 * (.8 + .2 * k))[:, None])[..., None] * sd[:, None] + (np.sin(a)[None]**.8 * (np.broadcast_to(h, len(P)) * k)[:, None])[..., None] * np.asarray(up, float), mat, flip=True)
def icicles(mb, A, B, mat, n=20, l=(.12, .6), r=.022, seed=None, seg=5):
    """Row of icicles hanging along the line A-B, in clumps."""
    R = mb.R; A, B = np.asarray(A, float), np.asarray(B, float); t = np.sort(R.uniform(0, 1, n)); cl = np.clip(C.fbm(np.c_[t * np.linalg.norm(B - A) * .9 + R.uniform(0, 99), np.zeros(n)], 1., 2) * 1.6 + .55, .12, 1.3); ln = (l[0] + (l[1] - l[0]) * R.uniform(0, 1, n)**1.7) * cl; a = np.arange(seg) * 2 * np.pi / seg; pr = np.array([(1.35, .02), (1., -.06), (.72, -.35), (.42, -.7), (.03, -1.)]); rr = r * (.6 + .7 * ln / l[1]) * R.uniform(.7, 1.2, n); V = np.stack([pr[None, :, None, 0] * rr[:, None, None] * np.cos(a), pr[None, :, None, 0] * rr[:, None, None] * np.sin(a), np.broadcast_to(pr[None, :, None, 1] * ln[:, None, None], (n, 5, seg))], -1); V = V + (A + (B - A) * t[:, None])[:, None, None]; f = np.array([[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(4) for j in range(seg)]); f = (f[None, :, ::-1] + (np.arange(n) * 5 * seg)[:, None, None]).reshape(-1, 4); return mb.raw(V.reshape(-1, 3), f, mat, .6, None, None, True)
# ------------------------------------------------------------------ rocks, puffs
def ico(sub=3):
    me = bpy.data.meshes.new('_i'); import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1.); b.to_mesh(me); b.free(); v = C.co(me); f = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', f); bpy.data.meshes.remove(me); return v, f.reshape(-1, 3)
def rock(name, seed, mat, snow=None, sub=4, sc=(1, .8, .7), cuts=9, c=None):
    """Angular boulder: sphere cut by random planes, then worn; optional snow cap."""
    R = np.random.RandomState(seed); v, f = ico(sub); v = v * (1 + .22 * C.fbm(v + seed * 5.3, 1.1, 3))[:, None]
    for k in range(cuts): n = nrm(R.normal(size=3)); h = R.uniform(.45, .82); d = v @ n - h; v = v - np.maximum(d, 0)[:, None] * n * .93
    v = v * np.asarray(sc) ; nn = nrm(v); v = v + nn * (.05 * C.fbm(v + seed, 3.2, 4) + .02 * C.fbm(v + seed, 9., 3))[:, None]; mb = MB(seed); mb.raw(v, f, mat, 'auto', None, None, True)
    if snow is not None:
        top = v[:, 2]; k = nn[:, 2] + .25 * C.fbm(v + seed * 2, 2., 3); m = ss(.28, .62, k); w = v + Z * (m * .16)[:, None] + nn * (.03 * m - .06 * (1 - m))[:, None]; keep = m[f].max(1) > .02; g = f[keep]; u, i = np.unique(g, return_inverse=True); mb.raw(w[u], i.reshape(-1, 3), snow, 'auto', None, None, True)
    return mb.out(name, c)
def puff(name, seed, mat, sub=4, c=None, flat=.85):
    """Cauliflower billow: rounded lobes from smooth voronoi-like bumps."""
    R = np.random.RandomState(seed); v, f = ico(sub); K = nrm(R.normal(size=(22, 3))); a = R.uniform(.28, .62, 22); h = np.zeros(len(v))
    for k in range(22): d = np.linalg.norm(v - K[k], axis=1); h = np.maximum(h, a[k] * np.sqrt(np.maximum(1 - (d / (a[k] * 1.5))**2, 0)))
    r = .72 + .55 * h + .10 * C.fbm(v + seed * 3, 2.4, 4); v = v * r[:, None] * np.array([1, 1, flat]); mb = MB(seed); mb.raw(v, f, mat, 'auto', None, None, True); return mb.out(name, c)
# ------------------------------------------------------------------ baked particles and falling snow
def _gn(name, socks):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ids = {}
    for n, k, d in socks: s = g.interface.new_socket(n, in_out='INPUT', socket_type=k); ids[n] = s.identifier; s.default_value = d if d is not None else s.default_value
    g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = T(g); i, o = t.n('NodeGroupInput'), t.n('NodeGroupOutput'); return g, t, i, o, ids
def drive(o, path_, expr, var, target, prop):
    d = o.driver_add(path_).driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = var; v.type = 'SINGLE_PROP'; v.targets[0].id = target; v.targets[0].data_path = prop; d.expression = expr; return d
def baked(name, src, P, R=None, S=None, F=None, idx=None, c=None, mat=None):
    """Instances that follow stored paths. P (N, K, 3) positions at K even times, R euler, S scale, F fade. Input 'Time' runs 0..K-1 and may be fractional.
    src: object or collection (children picked by idx). Self-contained: no cache files. Returns (object, modifier path of Time)."""
    N, K_ = P.shape[:2]; me = bpy.data.meshes.new(name); me.vertices.add(N * K_); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); o = bpy.data.objects.new(name, me); C.link(o, c)
    C.attr(me, 'pr', (np.zeros((N, K_, 3)) if R is None else R), 'FLOAT_VECTOR'); C.attr(me, 'ps', np.ones((N, K_)) if S is None else S); C.attr(me, 'pf', np.ones((N, K_)) if F is None else F); C.attr(me, 'pi', np.repeat(np.arange(N) if idx is None else idx, K_))
    g, t, i, u, ids = _gn(name, [('Time', 'NodeSocketFloat', 0.)]); tm = t.m('MINIMUM', t.m('MAXIMUM', i.outputs['Time'], 0.), K_ - 1.001); fl = t.m('FLOOR', tm); fr = t.m('SUBTRACT', tm, fl); pts = t.n('GeometryNodePoints', {'Count': N}); ix = t.n('GeometryNodeInputIndex').outputs[0]; a = t.m('ADD', t.m('MULTIPLY', ix, float(K_)), fl)
    def samp(nm, k, off):
        x = t.n('GeometryNodeSampleIndex', data_type=k, domain='POINT'); t.L.new(i.outputs[0], x.inputs[0])
        if nm == 'co': t.L.new(t.n('GeometryNodeInputPosition').outputs[0], x.inputs[1])
        else: na = t.n('GeometryNodeInputNamedAttribute', data_type=k); na.inputs[0].default_value = nm; t.L.new(na.outputs[0], x.inputs[1])
        t.L.new(t.m('ADD', a, off), x.inputs['Index']); return x.outputs[0]
    def lerp(nm, k):
        A, B = samp(nm, k, 0.), samp(nm, k, 1.)
        if k == 'FLOAT': return t.fmix(fr, A, B)
        x = t.n('ShaderNodeMix', data_type='VECTOR'); t.set(x, 'Factor', fr); t.set(x, 'A', A); t.set(x, 'B', B); return x.outputs[1]
    sp = t.n('GeometryNodeSetPosition'); t.L.new(pts.outputs[0], sp.inputs[0]); t.L.new(lerp('co', 'FLOAT_VECTOR'), sp.inputs['Position']); sf = t.n('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT'); t.L.new(sp.outputs[0], sf.inputs[0]); sf.inputs['Name'].default_value = 'fade'; t.L.new(lerp('pf', 'FLOAT'), sf.inputs['Value']); iop = t.n('GeometryNodeInstanceOnPoints'); t.L.new(sf.outputs[0], iop.inputs['Points']); sc = lerp('ps', 'FLOAT'); t.L.new(t.n('FunctionNodeCompare', {0: sc, 1: .001}, data_type='FLOAT', operation='GREATER_THAN').outputs[0], iop.inputs['Selection']); e2r = t.n('FunctionNodeEulerToRotation'); t.L.new(lerp('pr', 'FLOAT_VECTOR'), e2r.inputs[0]); t.L.new(e2r.outputs[0], iop.inputs['Rotation']); t.L.new(sc, iop.inputs['Scale'])
    if isinstance(src, bpy.types.Collection): q = t.n('GeometryNodeCollectionInfo'); q.inputs[0].default_value = src; q.inputs['Separate Children'].default_value = True; q.inputs['Reset Children'].default_value = True; iop.inputs['Pick Instance'].default_value = True; t.L.new(q.outputs[0], iop.inputs['Instance']); t.L.new(samp('pi', 'FLOAT', 0.), iop.inputs['Instance Index'])
    else: q = t.n('GeometryNodeObjectInfo'); q.inputs[0].default_value = src; q.inputs['As Instance'].default_value = True; t.L.new(q.outputs['Geometry'], iop.inputs['Instance'])
    t.L.new(iop.outputs[0], u.inputs[0]); m = o.modifiers.new('path', 'NODES'); m.node_group = g; return o, f'modifiers["path"].properties.inputs.{ids["Time"]}.value'
def gn_set(o, mod, **k):
    """Set geometry-nodes inputs by their label: gn_set(snow, 'snow', Follow=cam, Amount=.6)."""
    m = o.modifiers[mod]; ids = {i.name: i.identifier for i in m.node_group.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}
    for a, b in k.items(): getattr(m.properties.inputs, ids[a]).value = b
def flakes(name='PEAKS_snowfall', cam=None, n=2600, box=(16, 16, 10), vel=(-1.1, .25, -1.0), size=.011, swirl=.25, c=None, seed=3, ahead=5., mat=None):
    """Falling snow that wraps around the camera (or any object): positions follow scene time, so it is valid at any fraction of a frame. vel = wind + fall in m/s."""
    R = np.random.RandomState(seed); m = mat or paint('flake', hz=None, base='#f4f8ff', shade='#b9caee', light='#ffffff', stroke=30, rough=.8, bump=0, emit=.10); mb = MB(1); v, f = ico(1); mb.raw(v * (1, .85, .6), f, m, .6, None, None, True); fl = mb.out(name + '_flake', c); fl.hide_render = True; fl.hide_viewport = True
    B = np.array(box, float); me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co', (R.uniform(0, 1, (n, 3)) * B).astype(np.float32).ravel()); o = bpy.data.objects.new(name, me); C.link(o, c); C.attr(me, 'sd', R.uniform(0, 1, (n, 3)), 'FLOAT_VECTOR')
    g, t, i, u, ids = _gn(name, [('Follow', 'NodeSocketObject', None), ('Wind', 'NodeSocketVector', vel), ('Size', 'NodeSocketFloat', size), ('Amount', 'NodeSocketFloat', 1.)]); tm = t.n('GeometryNodeInputSceneTime').outputs[0]; oi = t.n('GeometryNodeObjectInfo', transform_space='ORIGINAL'); t.L.new(i.outputs['Follow'], oi.inputs[0]); p0 = t.n('GeometryNodeInputPosition').outputs[0]; na = t.n('GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR'); na.inputs[0].default_value = 'sd'; sd = na.outputs[0]; sx = t.n('ShaderNodeSeparateXYZ', {0: sd}); sp = t.m('ADD', .7, t.m('MULTIPLY', sx.outputs[0], .7)); mv = t.scale(i.outputs['Wind'], t.m('MULTIPLY', tm, sp))
    ph = t.m('ADD', t.m('MULTIPLY', tm, t.m('ADD', 1.1, sx.outputs[1])), t.m('MULTIPLY', sx.outputs[2], 40.)); sw = t.scale(t.n('ShaderNodeCombineXYZ', {0: t.m('SINE', ph), 1: t.m('COSINE', t.m('MULTIPLY', ph, .83)), 2: t.m('MULTIPLY', t.m('SINE', t.m('MULTIPLY', ph, 1.7)), .3)}).outputs[0], swirl); fw = t.n('FunctionNodeRotateVector'); t.L.new(oi.outputs['Rotation'], fw.inputs[1]); fw.inputs[0].default_value = (0, 0, -ahead); ctr = t.v('ADD', oi.outputs['Location'], fw.outputs[0]); half = tuple(B / 2); rel = t.v('ADD', t.v('SUBTRACT', t.v('ADD', t.v('ADD', p0, mv), sw), ctr), half); w = t.n('ShaderNodeVectorMath', {0: rel, 1: tuple(B), 2: (0, 0, 0)}, operation='WRAP').outputs[0]
    e = t.n('ShaderNodeSeparateXYZ', {0: t.v('DIVIDE', t.v('SUBTRACT', half, t.v('ABSOLUTE', t.v('SUBTRACT', w, half))), tuple(B))}); ed = t.rng(t.m('MINIMUM', t.m('MINIMUM', e.outputs[0], e.outputs[1]), e.outputs[2]), 0., .12); se = t.n('GeometryNodeSetPosition'); t.L.new(i.outputs[0], se.inputs[0]); t.L.new(t.v('ADD', t.v('SUBTRACT', w, half), ctr), se.inputs['Position']); m2 = t.n('GeometryNodeMeshToPoints'); t.L.new(se.outputs[0], m2.inputs['Mesh']); t.L.new(t.n('FunctionNodeCompare', {0: sx.outputs[2], 1: i.outputs['Amount']}, data_type='FLOAT', operation='LESS_THAN').outputs[0], m2.inputs['Selection']); q = t.n('GeometryNodeObjectInfo'); q.inputs[0].default_value = fl; q.inputs['As Instance'].default_value = True; iop = t.n('GeometryNodeInstanceOnPoints'); t.L.new(m2.outputs[0], iop.inputs['Points']); t.L.new(q.outputs['Geometry'], iop.inputs['Instance']); t.L.new(t.m('MULTIPLY', t.m('MULTIPLY', ed, i.outputs['Size']), t.m('ADD', .55, t.m('MULTIPLY', sx.outputs[1], 1.1))), iop.inputs['Scale']); t.L.new(iop.outputs[0], u.inputs[0]); md = o.modifiers.new('snow', 'NODES'); md.node_group = g
    if cam: getattr(md.properties.inputs, ids['Follow']).value = cam
    o['ids'] = {k: v for k, v in ids.items()}; return o
def scatter_idx(name, col, pts, rots, scales, idx=None, c=None): o = C.scatter(name, col, pts, rots, scales, c); return o

def sky(name='PEAKS_sky', top='#131f4a', mid='#3f5394', low='#8c86b4', glow='#f0997a', core='#ffc08a', ground='#1a2444', dir=(.31, .95), width=1.6, power=.55, cloud=.8, cloud_lit='#f3a58c', cloud_dark='#4a5488', stars=.5, height=.34, seed=0., moon=None, moon_pow=9., cscale=1.):
    """Painted dusk, night or dawn sky: gradient, glow low at 'dir', brushed cloud banks lit from below, stars, optional moon disc (direction)."""
    w = bpy.data.worlds.get(name) or bpy.data.worlds.new(name); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); t = T(nt); d = t.v('NORMALIZE', t.n('ShaderNodeTexCoord').outputs['Generated']); x = t.n('ShaderNodeSeparateXYZ', {0: d}); z = x.outputs[2]; dn = Vector((dir[0], dir[1], 0)).normalized(); az = t.m('ADD', t.m('MULTIPLY', t.v('DOT_PRODUCT', t.v('NORMALIZE', t.v('MULTIPLY', d, (1, 1, 0))), tuple(dn)), .5), .5); az = t.m('POWER', az, 2.2 / width)
    p = t.v('ADD', t.stretch(d, (1.1 * cscale, 1.1 * cscale, 5.5 * cscale)), (seed, seed * .7, 0)); n = t.noise(p, 1.5, 6, .6, .5); n2 = t.noise(t.stretch(d, (2.2, 2.2, 14)), 1.7, 5, .62, .8); zz = t.m('ADD', z, t.m('MULTIPLY', t.m('SUBTRACT', n, .5), .16)); c = t.mix(t.rng(zz, height * .55, .95), rgb(mid), rgb(top)); hz = t.mix(az, rgb(low), rgb(glow)); c = t.mix(t.m('MULTIPLY', t.rng(zz, height, -.02), t.fmix(az, .6, 1.)), c, hz); c = t.mix(t.m('MULTIPLY', t.m('MULTIPLY', t.rng(zz, height * .45, -.03), t.m('POWER', az, 3.)), .9), c, rgb(core))
    cl = t.m('MULTIPLY', t.rng(t.m('ADD', t.m('MULTIPLY', n, .6), t.m('MULTIPLY', n2, .5)), .54, .70), t.m('MULTIPLY', t.rng(z, .0, .05), cloud)); lit = t.m('MULTIPLY', t.rng(z, .55, .02), t.fmix(az, .25, 1.)); lt = t.m('MULTIPLY', lit, t.rng(n2, .72, .45)); c = t.mix(cl, c, t.mix(lt, rgb(cloud_dark), rgb(cloud_lit)))
    if stars: v = t.n('ShaderNodeTexVoronoi', {'Vector': d, 'Scale': 150.}); br = t.m('MULTIPLY', t.rng(v.outputs[0], .10, .02), t.m('POWER', t.n('ShaderNodeSeparateColor', {0: v.outputs[1]}).outputs[0], 6.)); c = t.mix(t.m('MULTIPLY', t.m('MULTIPLY', br, t.rng(z, .22, .6)), t.m('SUBTRACT', 1., cl)), c, (2 * stars, 2 * stars, 2.4 * stars, 1))
    if moon is not None: q = t.v('DOT_PRODUCT', d, tuple(Vector(moon).normalized())); c = t.mix(t.m('MULTIPLY', t.m('POWER', t.m('MAXIMUM', q, 0.), 60.), .35), c, rgb('#9fb8e8')); c = t.mix(t.m('MULTIPLY', t.m('MULTIPLY', t.rng(q, .99962, .99975), t.n('ShaderNodeLightPath').outputs[0]), t.m('SUBTRACT', 1., t.m('MULTIPLY', cl, .6))), c, t.mix(t.noise(d, 160., 3), (moon_pow * .72, moon_pow * .78, moon_pow * .9, 1), (moon_pow, moon_pow * .99, moon_pow * .95, 1)))
    c = t.mix(t.rng(z, .0, -.10), c, rgb(ground)); b = t.n('ShaderNodeBackground', {'Color': c, 'Strength': power}); o = t.n('ShaderNodeOutputWorld'); t.L.new(b.outputs[0], o.inputs[0]); bpy.context.scene.world = w; return w
