"""DEEP modelling kit: numpy primitives, a merging builder, drivers, dept materials. Parts are (verts Nx3, [face arrays])."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Euler
from lcd import core as C, mat as M
D2R = math.pi / 180
R = np.random.default_rng(11)
# ---------- transforms ----------
def xf(loc=(0, 0, 0), rot=(0, 0, 0), sc=1.):
    m = np.array(Euler(rot).to_matrix().to_4x4()); m[:3, :3] = m[:3, :3] * (np.array(sc) if np.ndim(sc) else sc); m[:3, 3] = loc; return m
def look(loc, z, up=(0, 0, 1)):
    """Matrix that puts local Z along z (and local Y near 'up')."""
    z = np.asarray(z, float); z = z / np.linalg.norm(z); u = np.asarray(up, float); x = np.cross(u, z)
    if np.linalg.norm(x) < 1e-3: x = np.cross((0, 1., 0), z)
    x /= np.linalg.norm(x); y = np.cross(z, x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, loc; return m
def ap(m, v): return np.asarray(v, float) @ m[:3, :3].T + m[:3, 3]
def pchip(x, xp, yp):
    """Smooth monotone interpolation (no overshoot)."""
    x, xp, yp = np.asarray(x, float), np.asarray(xp, float), np.asarray(yp, float); h = np.diff(xp); d = np.diff(yp) / h; m = np.zeros(len(xp)); s = d[:-1] * d[1:] > 0
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(divide='ignore', invalid='ignore'): mm = (w1 + w2) / (w1 / d[:-1] + w2 / d[1:])
    m[1:-1] = np.where(s, mm, 0); m[0], m[-1] = d[0], d[-1]; i = np.clip(np.searchsorted(xp, x) - 1, 0, len(h) - 1); t = np.clip((x - xp[i]) / h[i], 0, 1); t2, t3 = t * t, t**3
    return (2 * t3 - 3 * t2 + 1) * yp[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * yp[i + 1] + (t3 - t2) * h[i] * m[i + 1]
def curve(pts, n=40):
    """Catmull-Rom through points, n samples in total, even in arc length."""
    p = np.asarray(pts, float)
    if len(p) == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    o = np.vstack(o + [p[-1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, s[-1], n); return np.c_[[np.interp(u, s, o[:, k]) for k in range(3)]].T
def sagline(a, b, sag=.1, n=16):
    t = np.linspace(0, 1, n)[:, None]; p = np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t; p[:, 2] -= sag * 4 * (t * (1 - t))[:, 0]; return p
# ---------- primitives ----------
def grid(P, cu=False, cv=False, flip=False):
    """Quad grid from an array [nu][nv][3]; cu / cv close it."""
    P = np.asarray(P, float); a, b = P.shape[:2]; i = np.arange(a if cu else a - 1)[:, None]; j = np.arange(b if cv else b - 1)[None]; i1, j1 = (i + 1) % a, (j + 1) % b
    f = np.stack([i * b + j, i1 * b + j, i1 * b + j1, i * b + j1], -1).reshape(-1, 4); return P.reshape(-1, 3), [f[:, ::-1] if flip else f]
def box(sx, sy, sz, tx=1., ty=1., n=1):
    x, y, z = sx / 2, sy / 2, sz / 2; v = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * tx, -y * ty, z), (x * tx, -y * ty, z), (x * tx, y * ty, z), (-x * tx, y * ty, z)]); return v, [np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])]
def bar(a, b, w, h, up=(0, 0, 1)):
    """Rectangular bar from a to b (w across, h along up)."""
    a, b = np.asarray(a, float), np.asarray(b, float); return (ap(look((a + b) / 2, b - a, up), box(w, h, np.linalg.norm(b - a))[0]), box(1, 1, 1)[1])
def lathe(pr, n=32, caps=True, arc=None):
    """Profile [(r, z)...] turned round Z."""
    pr = np.asarray(pr, float); t = np.linspace(0, 2 * np.pi, n, endpoint=False) if arc is None else np.linspace(arc[0], arc[1], n); P = np.stack([pr[:, 0][:, None] * np.cos(t), pr[:, 0][:, None] * np.sin(t), np.repeat(pr[:, 1][:, None], n, 1)], -1)
    v, f = grid(P, cv=arc is None, flip=True); k = len(pr)
    if caps and arc is None:
        if pr[0, 0] > 1e-5: f.append(np.arange(n)[::-1][None])
        if pr[-1, 0] > 1e-5: f.append(((k - 1) * n + np.arange(n))[None])
    return v, f
def tube(p, r=.02, n=8, closed=False, caps=True, tw=0., flat=1.):
    """Tube along a polyline. r may be an array; tw = strand twist per metre (rope look); flat squashes the section."""
    p = np.asarray(p, float); k = len(p); T = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; a = np.array((0, 0, 1.)) if abs(T[0, 2]) < .9 else np.array((1., 0, 0)); N = np.zeros_like(p); x = np.cross(a, T[0]); N[0] = x / np.linalg.norm(x)
    for i in range(1, k): x = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = x / (np.linalg.norm(x) + 1e-12)
    if closed:
        x = N[-1] - T[0] * (N[-1] @ T[0]); x /= np.linalg.norm(x); g = math.atan2(np.cross(x, N[0]) @ T[0], x @ N[0]); q = g * np.arange(k) / k; Bn = np.cross(T, N); N = N * np.cos(q)[:, None] + Bn * np.sin(q)[:, None]
    Bn = np.cross(T, N); t = np.linspace(0, 2 * np.pi, n, endpoint=False); r = np.broadcast_to(np.asarray(r, float), (k,)); rr = np.repeat(r[:, None], n, 1)
    if tw: s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; rr = rr * (.86 + .16 * np.abs(np.cos(1.5 * (t[None] + s[:, None] * tw))))
    P = p[:, None] + (N[:, None] * np.cos(t)[None, :, None] + Bn[:, None] * (flat * np.sin(t))[None, :, None]) * rr[..., None]; v, f = grid(P, cu=closed, cv=True)
    if caps and not closed: f += [np.arange(n)[::-1][None], ((k - 1) * n + np.arange(n))[None]]
    return v, f
def rope(p, r=.015, closed=False, n=9): s = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); return tube(curve(p, max(8, int(s / (r * 1.6)))) if not closed else p, r, n, closed, tw=.55 / r)
def ring(Rr, r, nu=48, nv=10, flat=1.): t = np.linspace(0, 2 * np.pi, nu, endpoint=False); q = np.linspace(0, 2 * np.pi, nv, endpoint=False); return grid(np.stack([(Rr + r * np.cos(q)[None]) * np.cos(t)[:, None], (Rr + r * np.cos(q)[None]) * np.sin(t)[:, None], np.repeat((r * flat * np.sin(q))[None], nu, 0)], -1), True, True)
def cring(prof, nu=48): t = np.linspace(0, 2 * np.pi, nu, endpoint=False); pr = np.asarray(prof, float); return grid(np.stack([pr[None, :, 0] * np.cos(t)[:, None], pr[None, :, 0] * np.sin(t)[:, None], np.repeat(pr[None, :, 1], nu, 0)], -1), True, True)
def prism(poly, h, z0=0.):
    """Extruded polygon (counter-clockwise, XY), from z0 up by h."""
    p = np.asarray(poly, float); n = len(p); v = np.vstack([np.c_[p, np.full(n, z0)], np.c_[p, np.full(n, z0 + h)]]); i = np.arange(n); j = (i + 1) % n; return v, [i[::-1][None], (i + n)[None], np.c_[i, j, j + n, i + n]]
def ball(r=1., n=12, m=8, sc=(1, 1, 1)): a = np.linspace(-np.pi / 2, np.pi / 2, m); return (lathe(np.c_[np.maximum(r * np.cos(a), 1e-4 * r), r * np.sin(a)], n, caps=False)[0] * np.array(sc), lathe(np.c_[np.cos(a), np.sin(a)], n, caps=False)[1])
def disc(r, z0, z1, n=28, k=3):
    """Shallow lens facing +Z: height z0 in the middle, z1 at the rim."""
    u = np.linspace(1, 0, k + 1); return lathe(np.c_[np.maximum(r * u, 1e-4), z1 + (z0 - z1) * (1 - u**2)], n, False)
def merge(parts):
    V, F, o = [], [], 0
    for v, f in parts: V.append(v); F += [np.asarray(q) + o for q in f]; o += len(v)
    return np.vstack(V), F
def move(part, m): return ap(m, part[0]), part[1]
def many(part, ms): return merge([(ap(m, part[0]), part[1]) for m in ms])
def rivets(p, n, r=.012, seg=7):
    """Domed rivet heads at points p with normals n."""
    p, n = np.asarray(p, float), np.asarray(n, float); n = n / np.linalg.norm(n, axis=1)[:, None]; a = np.where(np.abs(n[:, 2:3]) < .9, np.array([[0, 0, 1.]]), np.array([[1., 0, 0]])); x = np.cross(a, n); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(n, x); t = np.linspace(0, 2 * np.pi, seg, endpoint=False); L = [(1.12, -.1), (.96, .28), (.55, .56)]
    V = np.stack([p[:, None] + r * (k * (x[:, None] * np.cos(t)[None, :, None] + y[:, None] * np.sin(t)[None, :, None]) + h * n[:, None]) for k, h in L] , 1).reshape(len(p), -1, 3); V = np.concatenate([V, p[:, None] + r * .66 * n[:, None]], 1); k = V.shape[1]; i = np.arange(seg); j = (i + 1) % seg
    q = np.vstack([np.c_[a_ * seg + i, a_ * seg + j, (a_ + 1) * seg + j, (a_ + 1) * seg + i] for a_ in range(2)]); tr = np.c_[2 * seg + i, 2 * seg + j, np.full(seg, 3 * seg)]; o = (np.arange(len(p)) * k)[:, None, None]; return V.reshape(-1, 3), [(q[None] + o).reshape(-1, 4), (tr[None] + o).reshape(-1, 3)]
def icicles(p, L, r=.018, seg=7, rg=R):
    """Hanging icicles at points p with lengths L."""
    out = []
    for q, l in zip(np.asarray(p, float), L):
        z = np.linspace(0, 1, 7); w = r * (.6 + l * 1.6) * (1 - z)**.75 * (1 + .22 * np.sin(z * 19 + rg.random() * 6)) + .0012; b = rg.normal(0, .03, 2) * l; c = np.c_[q[0] + b[0] * z**2, q[1] + b[1] * z**2, q[2] + .01 - l * z]; out.append(tube(c, w, seg))
    return merge(out)
def handwheel(Rw=.16, r=.011, spokes=5, hub=.03, dish=.03, n=40):
    """Valve wheel in the XY plane, axle along +Z."""
    P = [ring(Rw, r, n, 8), lathe([(hub, -.02), (hub * 1.05, .0), (hub, dish + .012), (hub * .55, dish + .02), (hub * .5, dish + .03), (0, dish + .032)], 14)]
    for i in range(spokes): a = i * 2 * np.pi / spokes; c, s = math.cos(a), math.sin(a); P.append(tube(curve([(hub * .8 * c, hub * .8 * s, dish), (Rw * .55 * c, Rw * .55 * s, dish * .7), (Rw * c, Rw * s, 0)], 7), [r * .95, r * .8, r * .7, r * .65, r * .65, r * .7, r * .8], 6))
    k = max(8, int(Rw * 60)); P += [ring(r * 1.02, r * .5, 6, 6)] * 0; return merge(P)
# ---------- mesh output ----------
def raw(name, v, F, c=None, mat=None, parent=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); F = [np.asarray(q, np.int32) for q in F if len(q)]; lt = np.concatenate([np.full(len(q), q.shape[1], np.int32) for q in F]); lv = np.concatenate([q.ravel() for q in F])
    me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(lt)[:-1]].astype(np.int32)); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); C.link(o, c)
    for m in ([mat] if mat and not isinstance(mat, (list, tuple)) else (mat or [])): me.materials.append(m)
    if parent: o.parent = parent
    return o
class Kit:
    """Collects parts and writes one object per (material, bevel, smooth) when flushed. tint = tone of the part (scalar, rgb or per-vertex)."""
    def __init__(s, c, parent=None, pre='DEEP_'): s.c, s.p, s.pre, s.b = c, parent, pre, {}
    def add(s, part, mat, bevel=0., m=None, tint=None, smooth=40, seg=2, sm=None):
        v, F = part; v = np.asarray(v, float); v = ap(m, v) if m is not None else v; t = 1. if tint is None else tint; t = np.broadcast_to(np.asarray(t, float), (len(v), 3)) if np.ndim(t) != 1 or len(np.atleast_1d(t)) == 3 else np.repeat(np.asarray(t, float)[:, None], 3, 1); s.b.setdefault((mat.name, bevel, smooth, seg), []).append((v, F, t)); return s
    def var(s, k=.12): return float(1 + R.uniform(-k, k))
    def flush(s, name, gain=1.):
        out = []
        for (mn, bv, sm, seg), L in s.b.items():
            v, F = merge([(a, b) for a, b, _ in L]); t = np.vstack([q for *_, q in L]); o = raw(f'{s.pre}{name}_{mn.replace("LCD_", "").replace("DEEP_", "")}{"" if not bv else "_b%d" % round(bv * 1000)}', v, F, s.c, bpy.data.materials[mn], s.p); C.attr(o.data, 'tint', np.c_[t, np.ones(len(t))], 'FLOAT_COLOR'); C.finish(o, bv, seg, sm, gain); out.append(o)
        s.b = {}; return out
def bbox(o): v = C.co(o.data); return v.min(0), v.max(0)
def tris(c): return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in c.all_objects if o.type == 'MESH')
# ---------- properties and drivers (simple expressions only: autoexec stays off) ----------
def prop(o, name, v=0., lo=None, hi=None, desc=''):
    o[name] = v; u = o.id_properties_ui(name); k = {}
    if lo is not None: k = dict(min=lo, max=hi, soft_min=lo, soft_max=hi)
    if isinstance(v, float): u.update(description=desc, **k)
def drv(tgt, path, idx, expr, **vs):
    """tgt.path[idx] = expr, with variables name=(object, 'prop') or (object, 'raw.path')."""
    f = tgt.driver_add(path, idx) if idx is not None and idx >= 0 else tgt.driver_add(path); d = f.driver; d.type = 'SCRIPTED'
    for n, (o, p) in vs.items():
        x = d.variables.new(); x.name = n; x.type = 'SINGLE_PROP'
        if not isinstance(o, bpy.types.Object): x.targets[0].id_type = {'Material': 'MATERIAL', 'Scene': 'SCENE', 'World': 'WORLD'}.get(type(o).__name__, 'OBJECT')
        x.targets[0].id = o; x.targets[0].data_path = p if ('.' in p or '[' in p) else f'["{p}"]'
    d.expression = expr; return f
def drv_glow(mat, root, p='lights'):
    """The power of a M.glow material follows a root property."""
    for n in mat.node_tree.nodes:
        if n.type == 'EMISSION' and n.inputs[1].is_linked: q = n.inputs[1].links[0].from_node.inputs[0]; v = q.default_value; drv(q, 'default_value', None, f'{v:.4f}*l', l=(root, p)); return
def nolight(*keep):
    """Emissive surfaces are seen but not sampled as lamps (big speed-up, no noise)."""
    for m in bpy.data.materials:
        if m.name.startswith('DEEP_') and m.name not in keep: m.cycles.emission_sampling = 'NONE'
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.visible_camera = False
        elif o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].use_nodes and not any(n.type.startswith('BSDF') for n in o.data.materials[0].node_tree.nodes): o.visible_shadow = False   # a bulb must not block the lamp inside it
# ---------- dept materials ----------
def glass(name='DEEP_glass', col='#cfeae4', rough=.02):
    """M.glass with the Fresnel fixed for the inner side (seen from inside, the stock one turns into a mirror past 43 degrees)."""
    m = M.glass(name, col, rough=rough); nt = m.node_tree; f = next(n for n in nt.nodes if n.type == 'FRESNEL')
    if not f.inputs[0].is_linked: t = M.T(nt); t.set(f, 0, t.fmix(t.n('ShaderNodeNewGeometry').outputs['Backfacing'], 1.45, 1 / 1.45))
    return m
def P(name, suffix, **k): return M.P(name, suffix='deep_' + suffix, **{**dict(tint_attr='tint'), **k})
def m_brass(): return P('brass', 'br', stroke=11)
def m_brassd(): return P('brass', 'brd', base='#8a6430', shade='#33211a', light='#d9ac62', stroke=11, rough=.42)
def m_copper(): return P('copper', 'co', stroke=9)
def m_verd(): return M.paint('DEEP_verdigris', '#76503a', shade='#24262a', light='#c79670', stroke=9, rough=.45, metal=.85, kind='hammered', patch='#4a8f80', patch_amt=1.1, tint_attr='tint', bump=.2, edge=.7)
def m_teal(): return M.paint('DEEP_enamel', '#1d6468', shade='#0b2838', light='#79bdb0', stroke=5.5, var=.7, rough=.34, coat=.35, bump=.28, edge=.75, patch='#8b5836', patch_amt=.32, tint_attr='tint')
def m_iron(): return P('iron', 'ir')
def m_steel(): return P('steel', 'st')
def m_teak(ax='y'): return P('wood', 'teak_' + ax, base='#8b6242', shade='#33242a', light='#d7a873', grain_axis=ax, stroke=9)
def m_oak(ax='z'): return P('wood_dark', 'oak_' + ax, base='#6a4028', shade='#2a1a1c', light='#b87a48', grain_axis=ax)
def m_pale(ax='z'): return P('wood_pale', 'pale_' + ax, grain_axis=ax)
def m_rope(): return M.paint('DEEP_rope', '#b59a6c', shade='#58452f', light='#ecd6a6', stroke=40, rough=.85, kind='felt', tint_attr='tint', bump=.4)
def m_ice(): return M.paint('DEEP_icicle', '#bfe0ec', shade='#6fa6c9', light='#ffffff', stroke=12, rough=.12, var=.35, bump=.25, edge=.35, trans=.55, ior=1.31, coat=.4, spec=.6)
def m_snow(): return M.P('snow', suffix='deep_cap', stroke=5)
bpy.context.preferences.filepaths.save_version = 0
def warp(lo, hi, n, dens):
    """n samples from lo to hi, denser where dens(x) is larger."""
    x = np.linspace(lo, hi, 4000); w = np.cumsum(dens(x)); w = (w - w[0]) / (w[-1] - w[0]); return np.interp(np.linspace(0, 1, n), w, x)
