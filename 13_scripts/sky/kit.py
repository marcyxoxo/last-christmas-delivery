"""SKY department modelling and animation kit: numpy geometry builders, quaternion arrays, fast key writing, live ropes."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from lcd import core as C, mat as M
TAU = 2 * math.pi
rng = np.random.default_rng
# ---------- vectors, rotations (arrays of 3x3, quaternions w x y z) ----------
def nz(a, ax=-1): a = np.asarray(a, float); return a / np.maximum(np.linalg.norm(a, axis=ax, keepdims=True), 1e-12)
def Rx(a): a = np.asarray(a, float); c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a); return np.stack([np.stack([o, z, z], -1), np.stack([z, c, -s], -1), np.stack([z, s, c], -1)], -2)
def Ry(a): a = np.asarray(a, float); c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a); return np.stack([np.stack([c, z, s], -1), np.stack([z, o, z], -1), np.stack([-s, z, c], -1)], -2)
def Rz(a): a = np.asarray(a, float); c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a); return np.stack([np.stack([c, -s, z], -1), np.stack([s, c, z], -1), np.stack([z, z, o], -1)], -2)
def T(m): return np.swapaxes(m, -1, -2)
def q2m(q):
    q = nz(q); w, x, y, z = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def m2q(m):
    m = np.asarray(m, float); t = np.stack([1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1); k = t.argmax(-1); s = np.sqrt(np.maximum(t, 1e-12)) * 2
    a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]; d, e, f = m[..., 0, 1] + m[..., 1, 0], m[..., 0, 2] + m[..., 2, 0], m[..., 1, 2] + m[..., 2, 1]
    Q = np.stack([np.stack([s[..., 0] / 4, a / s[..., 0], b / s[..., 0], c / s[..., 0]], -1), np.stack([a / s[..., 1], s[..., 1] / 4, d / s[..., 1], e / s[..., 1]], -1), np.stack([b / s[..., 2], d / s[..., 2], s[..., 2] / 4, f / s[..., 2]], -1), np.stack([c / s[..., 3], e / s[..., 3], f / s[..., 3], s[..., 3] / 4], -1)], -2)
    return nz(np.take_along_axis(Q, k[..., None, None], -2)[..., 0, :])
def cont(q):
    """Keep neighbouring quaternions on the same side along axis 0, so interpolated keys never spin the long way."""
    q = np.array(q, float); d = (q[1:] * q[:-1]).sum(-1); s = np.cumprod(np.where(d < 0, -1., 1.), 0); q[1:] *= s[..., None]; return q
def slerp(a, b, t):
    a, b = nz(a), nz(b); t = np.asarray(t, float); t = t[..., None] if t.ndim < a.ndim else t; d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); th = np.arccos(d); s = np.sin(th); k = s > 1e-4
    s = np.where(k, s, 1); return nz(np.where(k, np.sin((1 - t) * th) / s, 1 - t) * a + np.where(k, np.sin(t * th) / s, t) * b)
def mslerp(a, b, t): return q2m(slerp(m2q(a), m2q(b), t))
ss = C.smoothstep
def lerp(a, b, t): return a + (b - a) * t
def cyc(x, pts):
    """Smooth periodic curve through (phase, value) points; phase 0..1."""
    p = np.array(pts, float); n = len(p); x = np.mod(x, 1); X = np.r_[p[-1, 0] - 1, p[:, 0], p[0, 0] + 1, p[(1 % n), 0] + 1]; Y = np.r_[p[-1, 1], p[:, 1], p[0, 1], p[(1 % n), 1]]; X0 = np.r_[p[-2, 0] - 1, X]; Y0 = np.r_[p[-2, 1], Y]
    m = np.gradient(Y0, X0); i = np.clip(np.searchsorted(X0, x, side='right') - 1, 0, len(X0) - 2); h = X0[i + 1] - X0[i]; u = (x - X0[i]) / h; return (2 * u**3 - 3 * u**2 + 1) * Y0[i] + (u**3 - 2 * u**2 + u) * h * m[i] + (-2 * u**3 + 3 * u**2) * Y0[i + 1] + (u**3 - u**2) * h * m[i + 1]
# ---------- geometry: every builder returns (verts Nx3, faces list) ----------
def grid(nu, nv, cu=False, cv=False, off=0):
    i, j = np.meshgrid(np.arange(nu if cu else nu - 1), np.arange(nv if cv else nv - 1), indexing='ij'); a = i * nv + j; b = ((i + 1) % nu) * nv + j; c = ((i + 1) % nu) * nv + (j + 1) % nv; d = i * nv + (j + 1) % nv
    return (np.stack([a, b, c, d], -1).reshape(-1, 4) + off).tolist()
def frames(p, up=(0, 0, 1)):
    """Parallel-transported frames along a path: returns tangent, side, up."""
    p = np.asarray(p, float); t = nz(np.gradient(p, axis=0)); u = np.zeros_like(p); a = np.asarray(up, float); a = a - t[0] * (a @ t[0]); u[0] = nz(a) if np.linalg.norm(a) > 1e-6 else nz(np.cross(t[0], (1, 0, .1)))
    for i in range(1, len(p)): a = u[i - 1] - t[i] * (u[i - 1] @ t[i]); u[i] = nz(a)
    return t, np.cross(t, u), u
def spline(pts, n=24, closed=False):
    """Catmull-Rom through points, evenly resampled."""
    p = np.asarray(pts, float); q = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; u = np.linspace(0, 1, 24, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3))
    s = np.vstack(out + ([] if closed else [q[-2][None]])); 
    if closed: s = np.vstack([s, s[:1]])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]; x = np.linspace(0, L[-1], n, endpoint=not closed); return np.stack([np.interp(x, L, s[:, k]) for k in range(s.shape[1])], 1)
def tube(p, r=.02, n=10, up=(0, 0, 1), closed=False, caps=True, flat=1., prof=None, twist=0.):
    """Sweep a round (or flattened, or custom-profile) section along a path. r may vary along it."""
    p = np.asarray(p, float); k = len(p); t, s, u = frames(p, up); r = np.broadcast_to(np.asarray(r, float), (k,)); a = np.linspace(0, TAU, n, endpoint=False)
    if closed: t = nz(np.roll(p, -1, 0) - np.roll(p, 1, 0)); s = nz(np.cross(t, u)); u = np.cross(s, t)
    pr = np.stack([np.cos(a), np.sin(a) * flat], 1) if prof is None else np.asarray(prof, float); n = len(pr); tw = np.linspace(0, twist, k); ct, st = np.cos(tw)[:, None], np.sin(tw)[:, None]; px = pr[None, :, 0] * ct - pr[None, :, 1] * st; py = pr[None, :, 0] * st + pr[None, :, 1] * ct
    v = p[:, None] + (s[:, None] * px[..., None] + u[:, None] * py[..., None]) * r[:, None, None]; f = grid(k, n, closed, True)
    if caps and not closed: f += [list(range(n))[::-1] if False else list(range(n)), [(k - 1) * n + i for i in range(n)][::-1]]
    return v.reshape(-1, 3), f
def lathe(pr, n=24, ax='z', ang=TAU):
    pr = np.asarray(pr, float); a = np.linspace(0, ang, n, endpoint=False) if ang == TAU else np.linspace(0, ang, n); v = np.stack([pr[:, None, 0] * np.cos(a), pr[:, None, 0] * np.sin(a), np.broadcast_to(pr[:, None, 1], (len(pr), n))], -1).reshape(-1, 3); f = [q[::-1] for q in grid(len(pr), n, False, ang == TAU)]
    if ax == 'y': v = v[:, [0, 2, 1]] * [1, 1, -1]
    if ax == 'x': v = v[:, [2, 1, 0]] * [1, 1, -1]
    return v, f
def loft(rings, closed=True, caps=False):
    R_ = np.asarray(rings, float); k, n = R_.shape[:2]; f = grid(k, n, False, closed)
    if caps: f += [list(range(n)), [(k - 1) * n + i for i in range(n)][::-1]]
    return R_.reshape(-1, 3), f
def box(sz, seg=(1, 1, 1), warp=0., seed=0):
    """Box centred on the origin; warp gives hand-made, slightly crooked faces when it has segments."""
    nx, ny, nz_ = seg; idx = {}; V = []; F = []
    def vid(i, j, k):
        if (i, j, k) not in idx: idx[i, j, k] = len(V); V.append(((i / nx - .5) * sz[0], (j / ny - .5) * sz[1], (k / nz_ - .5) * sz[2]))
        return idx[i, j, k]
    for i in range(nx):
        for j in range(ny): F += [(vid(i, j, 0), vid(i, j + 1, 0), vid(i + 1, j + 1, 0), vid(i + 1, j, 0)), (vid(i, j, nz_), vid(i + 1, j, nz_), vid(i + 1, j + 1, nz_), vid(i, j + 1, nz_))]
        for k in range(nz_): F += [(vid(i, 0, k), vid(i + 1, 0, k), vid(i + 1, 0, k + 1), vid(i, 0, k + 1)), (vid(i, ny, k), vid(i, ny, k + 1), vid(i + 1, ny, k + 1), vid(i + 1, ny, k))]
    for j in range(ny):
        for k in range(nz_): F += [(vid(0, j, k), vid(0, j, k + 1), vid(0, j + 1, k + 1), vid(0, j + 1, k)), (vid(nx, j, k), vid(nx, j + 1, k), vid(nx, j + 1, k + 1), vid(nx, j, k + 1))]
    V = np.array(V)
    if warp: V = V + warp * np.stack([C.fbm(V + 7.1 * q + seed * 3.7, 1.3 / max(sz), 2) for q in range(3)], 1)
    return V, [list(f) for f in F]
def sphere(r=1., n=16, m=10, sc=(1, 1, 1)):
    a = np.linspace(0, math.pi, m + 1)[1:-1]; b = np.linspace(0, TAU, n, endpoint=False); v = np.stack([np.sin(a)[:, None] * np.cos(b), np.sin(a)[:, None] * np.sin(b), np.broadcast_to(np.cos(a)[:, None], (m - 1, n))], -1).reshape(-1, 3); k = len(v); v = np.vstack([v, [0, 0, 1], [0, 0, -1]]); f = [q for q in grid(m - 1, n, False, True)] + [[k, i, (i + 1) % n] for i in range(n)] + [[k + 1, (m - 2) * n + (i + 1) % n, (m - 2) * n + i] for i in range(n)]; return v * r * np.asarray(sc, float), f
def xf(vf, loc=(0, 0, 0), rot=(0, 0, 0), sc=1., R_=None): v, f = vf; R_ = Rz(rot[2]) @ Ry(rot[1]) @ Rx(rot[0]) if R_ is None else np.asarray(R_, float); return (np.asarray(v) * sc) @ R_.T + np.asarray(loc, float), f
def cat(parts):
    V = []; F = []; o = 0
    for v, f in parts: V.append(np.asarray(v, float)); F += [[i + o for i in q] for q in f]; o += len(v)
    return np.vstack(V), F
def flip(vf): return vf[0], [list(f)[::-1] for f in vf[1]]
def mirror(vf): return np.asarray(vf[0]) * [-1, 1, 1], [list(f)[::-1] for f in vf[1]]
def look_R(d, up=(0, 0, 1)):
    """Rotation whose Y axis points along d (feathers, leaves, locks grow along +Y) and Z leans to up."""
    y = nz(d); x = np.cross(y, up); x = nz(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0]); return np.stack([x, y, np.cross(x, y)], 1)
def obj(name, vf, mat=None, **k): return C.mesh(name, vf[0], vf[1], mat=mat, **k)
# ---------- mesh access ----------
def bvh(o, faces=None):
    me = o.data; v = C.co(me); f = [tuple(p.vertices) for p in me.polygons] if faces is None else faces; return BVHTree.FromPolygons([tuple(x) for x in v], f)
def ring(tree, c, nrm, up, n=64, off=.01, smooth_=2, far=1.2):
    """Outline of a body around centre c in the plane with normal nrm, offset outwards; for straps, collars, girths."""
    nrm = nz(nrm); u = np.asarray(up, float); u = nz(u - nrm * (u @ nrm)); s = np.cross(u, nrm); a = np.linspace(0, TAU, n, endpoint=False); d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * s; r = np.full(n, np.nan)
    for i in range(n):
        o = Vector(np.asarray(c) + d[i] * far); h = tree.ray_cast(o, Vector(-d[i]), far)
        if h[0] is not None: r[i] = far - h[3]
    ok = ~np.isnan(r); r = np.interp(np.arange(n), np.arange(n)[ok], r[ok], period=n)
    for _ in range(smooth_): r = np.maximum(r, .25 * np.roll(r, 1) + .5 * r + .25 * np.roll(r, -1)) if _ < 2 else .25 * np.roll(r, 1) + .5 * r + .25 * np.roll(r, -1)
    return np.asarray(c) + d * (r + off)[:, None], d
# ---------- keys ----------
def keys(ob, name, frames_, chans, interp='LINEAR'):
    """Fast key writer. chans: {data_path: array (T, dim) or (T,)}. Replaces the action on ob."""
    act = bpy.data.actions.new(name); ad = ob.animation_data or ob.animation_data_create(); sl = act.slots.new(ob.id_type, ob.name); st = act.layers.new('l').strips.new(type='KEYFRAME'); cb = st.channelbag(sl, ensure=True); ad.action = act; ad.action_slot = sl; fr = np.asarray(frames_, np.float32); n = len(fr); ip = {'LINEAR': 1, 'BEZIER': 2, 'CONSTANT': 0}[interp]
    for dp, a in chans.items():
        a = np.asarray(a, np.float32); a = a[:, None] if a.ndim == 1 else a; sc = chans and (np.asarray(chans[dp]).ndim == 1)
        for i in range(a.shape[1]):
            fc = cb.fcurves.new(dp) if sc else cb.fcurves.new(dp, index=i); y = a[:, i]
            if n > 2 and np.ptp(y) < 1e-6: fr_, y = fr[:1], y[:1]
            else: fr_ = fr
            fc.keyframe_points.add(len(fr_)); c = np.empty(len(fr_) * 2, np.float32); c[0::2] = fr_; c[1::2] = y; fc.keyframe_points.foreach_set('co', c); fc.keyframe_points.foreach_set('interpolation', np.full(len(fr_), ip, np.int32)); fc.update()
    return act
def prop(o, name, v=0., lo=0., hi=1., desc=''):
    o[name] = float(v); ui = o.id_properties_ui(name); ui.update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=desc); return o
def drive(target, path, expr, idx=-1, **vars_):
    """Driver on target.path; vars_: name=(object, '["prop"]')."""
    fc = target.driver_add(path, idx) if idx >= 0 else target.driver_add(path); d = fc.driver; d.type = 'SCRIPTED'
    for k, (o, dp) in vars_.items():
        v = d.variables.new(); v.name = k; v.targets[0].id_type = 'OBJECT' if isinstance(o, bpy.types.Object) else 'SCENE'; v.targets[0].id = o; v.targets[0].data_path = dp
    d.expression = expr; return fc
# ---------- live ropes ----------
def rope(name, pts, sag=.0, radius=.012, mat=None, c=None, res=10, sides=6, flat=1., strap=False):
    """Rope or strap that follows its anchor objects on every (sub)frame. pts = list of objects; sag = number or list per span (metres). Property 'slack' multiplies the sag."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); C.link(o, c); n = len(pts) - 1; sag = [sag] * n if np.isscalar(sag) else sag; prop(o, 'slack', 1., 0., 6.)
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = M.T(g); sv = t.n('ShaderNodeValue'); sv.outputs[0].default_value = 1.; P = []
    for a in pts: q = t.n('GeometryNodeObjectInfo', transform_space='RELATIVE'); q.inputs[0].default_value = a; P.append(q.outputs['Location'])
    j = t.n('GeometryNodeJoinGeometry')
    for i in range(n):
        ln = t.n('GeometryNodeCurvePrimitiveLine'); t.set(ln, 'Start', P[i]); t.set(ln, 'End', P[i + 1]); rs = t.n('GeometryNodeResampleCurve', {'Curve': ln.outputs[0], 'Count': res + 1}); u = t.n('GeometryNodeSplineParameter').outputs[0]; b = t.m('MULTIPLY', t.m('MULTIPLY', u, t.m('SUBTRACT', 1., u)), 4.); d = t.m('MULTIPLY', t.m('MULTIPLY', b, sv.outputs[0]), -sag[i])
        off = t.n('ShaderNodeCombineXYZ', {2: d}).outputs[0]; sp = t.n('GeometryNodeSetPosition', {'Geometry': rs.outputs[0], 'Offset': off}); t.L.new(sp.outputs[0], j.inputs[0])
    if strap: pr = t.n('GeometryNodeCurvePrimitiveQuadrilateral'); t.set(pr, 'Width', radius * 2); t.set(pr, 'Height', radius * 2 * flat); prc = pr.outputs[0]
    else: pr = t.n('GeometryNodeCurvePrimitiveCircle'); t.set(pr, 'Resolution', sides); t.set(pr, 'Radius', radius); prc = pr.outputs[0]
    cm = t.n('GeometryNodeCurveToMesh', {'Curve': j.outputs[0], 'Profile Curve': prc}); sa = t.n('GeometryNodeSetShadeSmooth', {0: cm.outputs[0]}); sm = t.n('GeometryNodeSetMaterial', {'Geometry': sa.outputs[0]}); sm.inputs['Material'].default_value = mat; out = t.n('NodeGroupOutput'); t.L.new(sm.outputs[0], out.inputs[0])
    md = o.modifiers.new('rope', 'NODES'); md.node_group = g; me.materials.append(mat) if mat else None; drive(sv.outputs[0], 'default_value', 's', s=(o, '["slack"]')); return o
