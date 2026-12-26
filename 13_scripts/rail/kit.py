"""RAIL geometry kit: numpy primitives plus Kit, which gathers hundreds of parts into a few meshes.
Every part keeps its own grain direction, texture offset and tint, so one material gives endless variation."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Euler
from lcd import core as C, mat as M
pi, tau = math.pi, math.tau
# ---------- transforms ----------
def TR(loc=(0, 0, 0), rot=(0, 0, 0), sc=1.):
    return np.array(Matrix.LocRotScale(Vector(loc), Euler(rot), Vector((sc,) * 3 if isinstance(sc, (int, float)) else sc)))
def AL(a, b, up=(0, 0, 1)):
    """Frame at a with z towards b."""
    a, b = np.asarray(a, float), np.asarray(b, float); z = b - a; z /= np.linalg.norm(z) + 1e-12; u = np.asarray(up, float)
    if abs(z @ u) > .98: u = np.array([0, 1., 0]) if abs(z[1]) < .9 else np.array([1., 0, 0])
    x = np.cross(u, z); x /= np.linalg.norm(x); y = np.cross(z, x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, a; return m
def xf(m, v): return np.asarray(v, float) @ m[:3, :3].T + m[:3, 3]
RX = lambda a: TR(rot=(a, 0, 0)); RY = lambda a: TR(rot=(0, a, 0)); RZ = lambda a: TR(rot=(0, 0, a))
MIRX = np.diag([-1., 1, 1, 1])
# ---------- primitives: return (verts, [faces]) ; faces = int arrays (N,k) or tuples ----------
def quads(nu, nv, cu=False, cv=False):
    a = np.arange(nu * nv).reshape(nu, nv); a = np.vstack([a, a[:1]]) if cu else a; a = np.hstack([a, a[:, :1]]) if cv else a
    return np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
def box(x, y, z, c=(0, 0, 0), top=(1, 1), sh=(0, 0)):
    v = np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)]); t = v[:, 2] > 0; v = v * (x, y, z); v[t, 0] = v[t, 0] * top[0] + sh[0]; v[t, 1] = v[t, 1] * top[1] + sh[1]
    return v + np.asarray(c, float), [np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])]
def lathe(prof, n=32, cap=True, a0=0., a1=tau):
    """Surface of revolution round z; prof = [(r, z), ...] going up on the outside (normals out)."""
    pr = [(float(r), float(z)) for r, z in prof]; full = abs(a1 - a0 - tau) < 1e-6; m = n if full else n + 1; th = a0 + (a1 - a0) * np.arange(m) / n; v = []; f = []; idx = []; k = 0
    for r, z in pr:
        if r < 1e-6 and full: v.append([[0, 0, z]]); idx.append(np.full(m, k)); k += 1
        else: v.append(np.c_[r * np.cos(th), r * np.sin(th), np.full(m, z)]); idx.append(np.arange(k, k + m)); k += m
    for a, b, (ra, _), (rb, _) in zip(idx[:-1], idx[1:], pr[:-1], pr[1:]):
        if full: a, b = np.r_[a, a[:1]], np.r_[b, b[:1]]
        if ra < 1e-6 and rb < 1e-6: continue
        if ra < 1e-6 and full: f.append(np.stack([a[:-1], b[1:], b[:-1]], -1))
        elif rb < 1e-6 and full: f.append(np.stack([a[:-1], a[1:], b[:-1]], -1))
        else: f.append(np.stack([a[:-1], a[1:], b[1:], b[:-1]], -1))
    if cap and full:
        if pr[0][0] > 1e-6: f.append(tuple(idx[0][::-1]))
        if pr[-1][0] > 1e-6: f.append(tuple(idx[-1]))
    return np.vstack(v), f
def cyl(r, h, n=24, r2=None, z0=0.): return lathe([(r, z0), (r if r2 is None else r2, z0 + h)], n)
def sph(r=1., nu=16, nv=10, sc=(1, 1, 1), v0=0., v1=pi):
    a = np.linspace(v1, v0, nv); p = [(r * math.sin(t) if 1e-4 < t < pi - 1e-4 else 0., r * math.cos(t)) for t in a]; v, f = lathe(p, nu, cap=False); return v * sc, f
def frames(P, closed=False, up=None):
    P = np.asarray(P, float); n = len(P); t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    if not closed: t[0] = P[1] - P[0]; t[-1] = P[-1] - P[-2]
    t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12
    if up is not None: s = np.cross(t, np.asarray(up, float)); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-12; return t, s, np.cross(s, t)
    a = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0]); s = np.cross(t[0], a); s /= np.linalg.norm(s); S = [s]
    for i in range(1, n): s = S[-1] - t[i] * (S[-1] @ t[i]); s /= np.linalg.norm(s) + 1e-12; S.append(s)
    S = np.array(S)
    if closed:
        s = S[-1] - t[0] * (S[-1] @ t[0]); s /= np.linalg.norm(s); an = math.atan2(np.cross(s, S[0]) @ t[0], s @ S[0]); w = np.arange(n) / n * an; B = np.cross(t, S); S = S * np.cos(w)[:, None] + B * np.sin(w)[:, None]
    return t, S, np.cross(S, t)
def tube(P, r=.02, n=8, closed=False, caps=True, up=None):
    P = np.asarray(P, float); t, s, u = frames(P, closed, up); r = np.broadcast_to(np.asarray(r, float), (len(P),)); th = np.arange(n) / n * tau
    v = P[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * s[:, None] + np.sin(th)[None, :, None] * -u[:, None]); m = len(P); f = [quads(m, n, closed, True)[:, ::-1]]
    if caps and not closed: f += [tuple(range(n)), tuple(range(m * n - 1, m * n - n - 1, -1))]
    return v.reshape(-1, 3), f
def sweep(P, prof, up=(0, 0, 1), closed=False, caps=True, pclosed=True, sc=None):
    """prof = [(side, up), ...] counter-clockwise seen against the direction of travel (looking back along the path)."""
    P = np.asarray(P, float); t, s, u = frames(P, closed, up); q = np.asarray(prof, float); q = q[::-1] if pclosed and (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() > 0 else q; k = np.ones(len(P)) if sc is None else np.asarray(sc, float)
    v = P[:, None] + k[:, None, None] * (q[None, :, 0, None] * s[:, None] + q[None, :, 1, None] * u[:, None]); m, n = len(P), len(q); f = [quads(m, n, closed, pclosed)[:, ::-1]]
    if caps and not closed and pclosed: f += [tuple(range(n))[::1], tuple(range(m * n - 1, m * n - n - 1, -1))]
    return v.reshape(-1, 3), f
def prism(poly, h, z0=0.):
    p = np.asarray(poly, float); n = len(p); ar = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
    if ar < 0: p = p[::-1]
    v = np.vstack([np.c_[p, np.full(n, z0)], np.c_[p, np.full(n, z0 + h)]]); i = np.arange(n); j = (i + 1) % n; return v, [np.stack([i, j, j + n, i + n], -1), tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
def ring(R, r, h, n=48, z0=0.):
    """Flat ring / hollow cylinder."""
    v, f = lathe([(R, z0), (R, z0 + h), (r, z0 + h), (r, z0)], n, cap=False); k = np.arange(n); f.append(np.stack([k + 3 * n, (k + 1) % n + 3 * n, (k + 1) % n, k], -1)); return v, f
def torus(R, r, n=48, m=10, sc=(1, 1, 1)): a = np.arange(n) / n * tau; return tube(np.c_[R * np.cos(a) * sc[0], R * np.sin(a) * sc[1], np.zeros(n)], r, m, closed=True, up=(0, 0, 1))
def surf(fn, nu, nv, cu=False, cv=False, flip=False):
    """fn(u, v) with flat arrays in 0..1 -> Nx3."""
    u = np.arange(nu) / (nu if cu else nu - 1); w = np.arange(nv) / (nv if cv else nv - 1); U, V = np.meshgrid(u, w, indexing='ij'); q = quads(nu, nv, cu, cv); return fn(U.ravel(), V.ravel()), [q[:, ::-1] if flip else q]
def arc(r, a0, a1, n=12, c=(0, 0)): a = np.linspace(a0, a1, n); return np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]
def rrect(x, y, r, n=4): return np.vstack([arc(r, i * pi / 2, (i + 1) * pi / 2, n, (sx * (x / 2 - r), sy * (y / 2 - r))) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))])
def gear(n, r0, r1, duty=.5):
    p = []
    for i in range(n):
        a = i / n * tau; w = tau / n
        for k, r in ((0, r0), (.18, r1), (duty, r1), (duty + .18, r0)): p.append((r * math.cos(a + k * w), r * math.sin(a + k * w)))
    return np.array(p)
def spline(P, n=60, closed=False):
    """Catmull-Rom through points, resampled to equal steps."""
    P = np.asarray(P, float); m = len(P); Q = P if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []; seg = m if closed else m - 1
    for i in range(seg):
        a, b, c, d = (P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]) if closed else (Q[i], Q[i + 1], Q[i + 2], Q[i + 3]); t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    out = np.vstack(out + [P[:1] if closed else P[-1:]]); return resample(out, n + (1 if closed else 0))[:n]
def arclen(P): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
def resample(P, n): s = arclen(P); q = np.linspace(0, s[-1], n); return np.stack([np.interp(q, s, P[:, k]) for k in range(P.shape[1])], -1)
# ---------- the collector ----------
class Kit:
    def __init__(s, name, c=None, parent=None, loc=None, rot=None, seed=1): s.name, s.c, s.parent, s.loc, s.rot = name, c, parent, loc, rot; s.g = {}; s.r = np.random.default_rng(seed); s.base = np.eye(4)
    def add(s, mat, vf, m=None, bevel=0., smooth=None, tint=None, seg=2, tv=.12, rest=None):
        """tint: scalar, rgb or Nx3 multiplier (None = small random change)."""
        v, F = vf; v = np.asarray(v, float); m = s.base if m is None else s.base @ m; w = xf(m, v); flip = np.linalg.det(m[:3, :3]) < 0; g = s.g.setdefault((bevel, smooth, seg), dict(v=[], l=[], z=[], mi=[], pid=[], t=[], A=[], mats=[], n=0, k=0))
        if mat not in g['mats']: g['mats'].append(mat)
        mi = g['mats'].index(mat); L, Z = [], []
        for f in F:
            if isinstance(f, np.ndarray): f = f[:, ::-1] if flip else f; L.append(f.ravel()); Z.append(np.full(len(f), f.shape[1]))
            else: f = f[::-1] if flip else f; L.append(np.array(f)); Z.append(np.array([len(f)]))
        L, Z = np.concatenate(L), np.concatenate(Z); ax = int(np.argmax(np.ptp(v, axis=0))) if rest is None else rest; pm = np.eye(3)[[(ax + 1) % 3, (ax + 2) % 3, ax]]
        iv = np.linalg.inv(m); A = np.zeros((3, 4)); sc = np.linalg.norm(m[:3, :3], axis=0); A[:, :3] = pm @ (iv[:3, :3] * sc[:, None]); A[:, 3] = pm @ (iv[:3, 3] * sc) + s.r.uniform(-9, 9, 3)
        if tint is None: tint = (1 + s.r.uniform(-tv, tv)) * (1 + s.r.uniform(-.04, .04, 3))
        T = np.broadcast_to(np.asarray(tint, float) if np.ndim(tint) else np.full(3, float(tint)), (len(v), 3))
        g['v'].append(w); g['l'].append(L + g['n']); g['z'].append(Z); g['mi'].append(np.full(len(Z), mi)); g['pid'].append(np.full(len(v), g['k'])); g['t'].append(T); g['A'].append(A); g['n'] += len(v); g['k'] += 1; return s
    def done(s):
        out = []
        for i, ((bevel, smooth, seg), g) in enumerate(s.g.items()):
            me = bpy.data.meshes.new('RAIL_' + s.name); v = np.vstack(g['v']); L = np.concatenate(g['l']); Z = np.concatenate(g['z']); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L.astype(np.int32)); me.polygons.add(len(Z)); me.polygons.foreach_set('loop_start', (np.cumsum(Z) - Z).astype(np.int32)); me.polygons.foreach_set('material_index', np.concatenate(g['mi']).astype(np.int32))
            me.update(calc_edges=True); me.validate(); [me.materials.append(q) for q in g['mats']]; a = me.attributes.new('pid', 'INT', 'POINT'); a.data.foreach_set('value', np.concatenate(g['pid']).astype(np.int32)); C.attr(me, 'tint', np.c_[np.vstack(g['t']), np.ones(len(v))], 'FLOAT_COLOR')
            o = bpy.data.objects.new('RAIL_' + s.name + (f'_{i}' if len(s.g) > 1 else ''), me); C.link(o, s.c); C.finish(o, bevel, seg, smooth); me = o.data; p = np.empty(len(me.vertices), np.int32); me.attributes['pid'].data.foreach_get('value', p); A = np.array(g['A'])[p]; q = C.co(me); C.attr(me, 'rest', np.einsum('nij,nj->ni', A[:, :, :3], q) + A[:, :, 3], 'FLOAT_VECTOR'); me.attributes.remove(me.attributes['pid'])
            if len(s.g) > 1 and me.attributes['ec'].domain == 'POINT':      # same domain everywhere, so parts can be joined
                e = np.empty(len(me.vertices), np.float32); me.attributes['ec'].data.foreach_get('value', e); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); me.attributes.remove(me.attributes['ec']); me.attributes.new('ec', 'FLOAT', 'CORNER').data.foreach_set('value', e[lv])
            if s.parent: o.parent = s.parent
            if s.loc is not None: o.location = s.loc
            if s.rot is not None: o.rotation_euler = s.rot
            out.append(o)
        return out
    def one(s): o = s.done(); return o[0] if len(o) == 1 else C.join(o, 'RAIL_' + s.name)
def holed(k, mat, outer, inner, th, m=None, bevel=0., tint=1., n=96):
    """Plate in the local XY plane (thickness th along z) with outline `outer` and one hole `inner`, both 2D loops star-shaped round the hole's centre."""
    c = np.asarray(inner, float).mean(0)
    def ray(P, a):
        P = np.asarray(P, float) - c; Q = np.roll(P, -1, 0); d = np.array([math.cos(a), math.sin(a)]); e = Q - P; den = d[0] * e[:, 1] - d[1] * e[:, 0]; den = np.where(np.abs(den) < 1e-12, 1e-12, den); t = (P[:, 0] * e[:, 1] - P[:, 1] * e[:, 0]) / den; u = (P[:, 0] * d[1] - P[:, 1] * d[0]) / den; ok = (t > 1e-9) & (u > -1e-9) & (u < 1 + 1e-9); return c + d * (t[ok].max() if ok.any() else 0)
    an = np.unique(np.round(np.r_[np.arange(n) / n * tau, np.arctan2(*(np.asarray(outer, float) - c).T[::-1]) % tau, np.arctan2(*(np.asarray(inner, float) - c).T[::-1]) % tau], 5)); I = np.array([ray(inner, a) for a in an]); O = np.array([ray(outer, a) for a in an]); n = len(an); i = np.arange(n); j = (i + 1) % n
    V = np.vstack([np.c_[I, np.full(n, th / 2)], np.c_[O, np.full(n, th / 2)], np.c_[I, np.full(n, -th / 2)], np.c_[O, np.full(n, -th / 2)]]); k.add(mat, (V, [np.stack([i, i + n, j + n, j], -1), np.stack([i + 2 * n, j + 2 * n, j + 3 * n, i + 3 * n], -1), np.stack([i, j, j + 2 * n, i + 2 * n], -1), np.stack([i + n, i + 3 * n, j + 3 * n, j + n], -1)]), m, bevel=bevel, smooth=25, tint=tint)
# ---------- shared bits ----------
_R = {}
def rivets(k, mat, pts, nrm, r=.016, m=None, n=7, tint=None):
    """Small domed heads. pts Nx3, nrm one normal or Nx3."""
    pts = np.atleast_2d(np.asarray(pts, float)); nrm = np.broadcast_to(np.asarray(nrm, float), pts.shape); th = np.arange(n) / n * tau; V, F = [], []
    for i, (p, q) in enumerate(zip(pts, nrm)):
        fr = AL(p, p + q)[:3]; loc = np.vstack([np.c_[r * np.cos(th), r * np.sin(th), np.full(n, -.004)], np.c_[.72 * r * np.cos(th), .72 * r * np.sin(th), np.full(n, r * .5)], [[0, 0, r * .72]]]); V.append(loc @ fr[:, :3].T + fr[:, 3]); b = i * (2 * n + 1); a = np.arange(n); j = (a + 1) % n; F += [np.stack([a, j, j + n, a + n], -1) + b, np.stack([a + n, j + n, np.full(n, 2 * n)], -1) + b]
    k.add(mat, (np.vstack(V), F), m, smooth=60, tint=tint, rest=2)
def snow_patch(k, mat, fn, nu, nv, h=.06, cover=.5, seed=0, scale=3., m=None, edge=.18, cu=False):
    """Snow caked on a surface. fn(u, v) -> (points, normals). Thickness is broken by noise; thin parts sink into the surface."""
    U, V = np.meshgrid(np.arange(nu) / (nu if cu else nu - 1), np.linspace(0, 1, nv), indexing='ij'); u, w = U.ravel(), V.ravel(); p, n = fn(u, w); e = C.smoothstep(0, edge, w) * C.smoothstep(0, edge, 1 - w) * (1 if cu else C.smoothstep(0, edge, u) * C.smoothstep(0, edge, 1 - u))
    q = C.fbm(p + seed * 7.7, scale, 3, seed) * .8 + (cover - .5) * 2 + .35; t = np.clip(q, -1, 1) * e + (e - 1) * .35; t = np.where(t > 0, np.sqrt(np.clip(t, 0, 1)), t * .6) * h * (1 + .35 * C.fbm(p, scale * 3, 2, seed + 3)); k.add(mat, (p + n * t[:, None], [quads(nu, nv, cu)]), m, smooth=180, tint=1., rest=2)
def snow_ledge(k, mat, x, y, h=.05, m=None, seed=0, cover=.75, res=.05):
    """Snow lying on a flat rectangle x by y (centred, z=0 is the ledge), slumping over its edges."""
    nu, nv = max(6, int(x / res)), max(6, int(y / res))
    def fn(u, w): return np.c_[(u - .5) * x * 1.02, (w - .5) * y * 1.02, np.zeros(len(u))], np.array([[0, 0, 1.]])
    snow_patch(k, mat, fn, nu, nv, h, cover, seed, 2.2, m, edge=min(.45, .05 / min(x, y) + .1))
def mt(name, **o):
    """Palette material in per-part (rest) space with per-part tint."""
    s = o.pop('suffix', ''); return M.P(name, suffix='rail' + s, space='rest', tint_attr='tint', **o)
def paint(name, base, **o): o.setdefault('space', 'rest'); o.setdefault('tint_attr', 'tint'); return M.paint('RAIL_' + name, base, **o)
def drv(o, path, expr, src, prop='dist', idx=-1, extra=()):
    """Driver with a simple expression; variable d = src[prop]. extra = [(var, object, prop)]"""
    f = o.driver_add(path, idx) if idx >= 0 else o.driver_add(path); d = f.driver; d.type = 'SCRIPTED'
    for n, so, pr in (('d', src, prop),) + tuple(extra): v = d.variables.new(); v.name = n; v.type = 'SINGLE_PROP'; v.targets[0].id = so; v.targets[0].data_path = f'["{pr}"]'
    d.expression = expr; return f
