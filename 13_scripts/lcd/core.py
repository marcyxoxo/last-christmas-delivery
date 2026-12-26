"""Scene, mesh and attribute helpers shared by every department. Metres, Z up, 24 fps, characters face -Y."""
import bpy, os, sys, math, time
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion, noise
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
FPS = 24
def path(*a): p = '/'.join((ROOT,) + a); os.makedirs(os.path.dirname(p), exist_ok=True); return p
def args(): return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def log(*a): print('LCD', *a, flush=True)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = FPS; s.unit_settings.system = 'METRIC'; return s
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
def link(o, c=None):
    (c or bpy.context.scene.collection).objects.link(o); return o
def empty(name, loc=(0, 0, 0), c=None, parent=None, size=.1):
    o = bpy.data.objects.new(name, None); o.location = loc; o.empty_display_size = size; link(o, c)
    if parent: o.parent = parent
    return o
def mesh(name, v, f, c=None, mat=None, smooth=None, bevel=0, seg=2, parent=None, loc=None, rot=None, uv=None, finish_=True):
    """New object from vertices and faces. smooth = auto-smooth angle in degrees, bevel = bevel width in metres."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.update()
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, float)[idx].ravel())
    o = bpy.data.objects.new(name, me); link(o, c)
    if mat: [me.materials.append(m) for m in (mat if isinstance(mat, (list, tuple)) else [mat])]
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    if parent: o.parent = parent
    if finish_: finish(o, bevel, seg, smooth)
    return o
def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); old = o.data; n = old.name
    o.modifiers.clear(); o.data = me
    if old.users == 0: bpy.data.meshes.remove(old)
    me.name = n; return o
def co(me):
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def set_co(me, v): me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.update()
def normals(me):
    n = np.empty(len(me.vertices) * 3, np.float32); me.vertex_normals.foreach_get('vector', n); return n.reshape(-1, 3).astype(float)
def edges(me):
    e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); return e.reshape(-1, 2)
def smooth_field(x, e, it=1, n=None):
    x = np.asarray(x, float).copy(); n = n or len(x); d = np.bincount(e.ravel(), minlength=n).astype(float); d[d == 0] = 1
    for _ in range(it):
        s = np.zeros_like(x); np.add.at(s, e[:, 0], x[e[:, 1]]); np.add.at(s, e[:, 1], x[e[:, 0]])
        x = .5 * x + .5 * s / (d if x.ndim == 1 else d[:, None])
    return x
def attr(me, name, val, kind='FLOAT'):
    a = me.attributes.get(name)
    if a: me.attributes.remove(a)
    a = me.attributes.new(name, kind, 'POINT'); a.data.foreach_set({'FLOAT': 'value', 'FLOAT_VECTOR': 'vector', 'FLOAT_COLOR': 'color'}[kind], np.asarray(val, np.float32).ravel()); return a
def bake_ec(o, gain=1.0, it=2, bevel=0):
    """'ec' = edge/cavity map (0 cavity, .5 flat, 1 exposed edge); 'rest' = undeformed position in metres. Works in both engines.
    With bevel > 0 the wear stays on the bevel strips, so big flat faces are not painted as edges."""
    me = o.data; v = co(me); n = normals(me); e = edges(me)
    if not len(e): return
    d = v[e[:, 1]] - v[e[:, 0]]; L = np.linalg.norm(d, axis=1) + 1e-9; d /= L[:, None]; k = np.zeros(len(v)); c = np.zeros(len(v))
    np.add.at(k, e[:, 0], -(d * n[e[:, 0]]).sum(1)); np.add.at(k, e[:, 1], (d * n[e[:, 1]]).sum(1)); np.add.at(c, e.ravel(), 1)
    k = k / np.maximum(c, 1)
    if bevel:
        nl = len(me.loops); lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv); np_ = len(me.polygons); A = np.empty(np_); me.polygons.foreach_get('area', A); lt = np.empty(np_, np.int32); me.polygons.foreach_get('loop_total', lt)
        fi = np.repeat(np.arange(np_), lt); le = np.empty(nl, np.int32); me.loops.foreach_get('edge_index', le); per = np.bincount(fi, L[le], np_); strip = (2 * A / np.maximum(per, 1e-9)) < bevel * 1.02
        val = np.where(strip[fi], np.clip(.5 + k[lv] * 1.6 * gain, 0, 1), .5); old = me.attributes.get('ec')
        if old: me.attributes.remove(old)
        t = me.attributes.new('ec', 'FLOAT', 'CORNER'); t.data.foreach_set('value', val.astype(np.float32))
    else: attr(me, 'ec', np.clip(.5 + smooth_field(k, e, it) * 1.6 * gain, 0, 1))
    attr(me, 'rest', v, 'FLOAT_VECTOR')
def finish(o, bevel=0, seg=2, smooth=None, gain=1.0):
    """Every hard-surface part goes through this: bevel, auto smooth, painted edge/cavity map."""
    me = o.data; a = 40 if smooth is None else smooth
    if a: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(a if not bevel else 30))
    if bevel:
        m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(32); m.harden_normals = True; apply_mods(o)
    bake_ec(o, gain, bevel=bevel); return o
def join(obs, name=None):
    obs = [o for o in obs if o]; bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
    if name: o.name = name; o.data.name = name
    return o
def inst(src, loc=(0, 0, 0), rot=(0, 0, 0), sc=1, c=None, name=None, parent=None):
    """Cheap linked copy of an object (shares its mesh) or instance of a collection."""
    if isinstance(src, bpy.types.Collection): o = bpy.data.objects.new(name or src.name + '_i', None); o.instance_type = 'COLLECTION'; o.instance_collection = src
    else: o = bpy.data.objects.new(name or src.name + '_i', src.data)
    o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc
    if parent: o.parent = parent
    return link(o, c)
def scatter(name, src, pts, rots=None, scales=None, c=None):
    """Instance many copies of an object or of random children of a collection on points with Geometry Nodes. pts Nx3, rots Nx3 (euler), scales N."""
    n = len(pts); me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co', np.asarray(pts, np.float32).ravel()); o = bpy.data.objects.new(name, me); link(o, c)
    attr(me, 'rot', rots if rots is not None else np.zeros((n, 3)), 'FLOAT_VECTOR'); attr(me, 'scl', scales if scales is not None else np.ones(n))
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = g.nodes, g.links; i, u = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); iop = N.new('GeometryNodeInstanceOnPoints'); m2p = N.new('GeometryNodeMeshToPoints')
    r, s = N.new('GeometryNodeInputNamedAttribute'), N.new('GeometryNodeInputNamedAttribute'); r.data_type = 'FLOAT_VECTOR'; r.inputs[0].default_value = 'rot'; s.inputs[0].default_value = 'scl'
    e2r = N.new('FunctionNodeEulerToRotation'); L.new(r.outputs[0], e2r.inputs[0])
    if isinstance(src, bpy.types.Collection): q = N.new('GeometryNodeCollectionInfo'); q.inputs[0].default_value = src; q.inputs['Separate Children'].default_value = True; q.inputs['Reset Children'].default_value = True; iop.inputs['Pick Instance'].default_value = True; L.new(q.outputs[0], iop.inputs['Instance'])
    else: q = N.new('GeometryNodeObjectInfo'); q.inputs[0].default_value = src; q.inputs['As Instance'].default_value = True; L.new(q.outputs['Geometry'], iop.inputs['Instance'])
    L.new(i.outputs[0], m2p.inputs['Mesh']); L.new(m2p.outputs[0], iop.inputs['Points']); L.new(e2r.outputs[0], iop.inputs['Rotation']); L.new(s.outputs[0], iop.inputs['Scale']); L.new(iop.outputs[0], u.inputs[0])
    m = o.modifiers.new('scatter', 'NODES'); m.node_group = g; return o
def smoothstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fbm(p, scale=1., oct=5, seed=0., rough=.5, ridged=False):
    """Vectorised value-gradient noise on Nx2 or Nx3 points, about -1..1 (0..1 when ridged)."""
    p = np.asarray(p, float) * scale; p = np.c_[p, np.zeros(len(p))] if p.shape[1] == 2 else p; out = np.zeros(len(p)); amp = 1.; tot = 0.
    def h(i): q = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + int(seed * 1013)) & 0xffffffff; q = ((q ^ (q >> 13)) * 1274126177) & 0xffffffff; q = ((q ^ (q >> 16)) * 2246822519) & 0xffffffff; return q ^ (q >> 15)
    G = np.array([[1, 1, 0], [-1, 1, 0], [1, -1, 0], [-1, -1, 0], [1, 0, 1], [-1, 0, 1], [1, 0, -1], [-1, 0, -1], [0, 1, 1], [0, -1, 1], [0, 1, -1], [0, -1, -1], [1, 1, 0], [-1, 1, 0], [0, -1, 1], [0, -1, -1]], float)
    for k in range(oct):
        q = p * 2**k + k * 17.31; i = np.floor(q).astype(np.int64); f = q - i; u = f * f * f * (f * (f * 6 - 15) + 10); r = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    d = np.array([dx, dy, dz]); g = (G[h(i + d) & 15] * (f - d)).sum(1); w = np.where(d, u, 1 - u).prod(1); r = r + g * w
        r = (1 - np.abs(r) * 1.6)**2 if ridged else r; out += amp * r; tot += amp; amp *= rough
    return out / tot if ridged else out / tot * 1.5
def save(rel, compress=True):
    p = path(*rel.split('/')); bpy.ops.wm.save_as_mainfile(filepath=p, compress=compress, relative_remap=True); log('saved', rel, round(os.path.getsize(p) / 2**20, 1), 'MB'); return p
def load(rel, names, kind='collections', link_=True):
    """Bring collections (or objects, actions...) in from a department file."""
    with bpy.data.libraries.load(path(*rel.split('/')), link=link_, relative=False) as (a, b):
        names = [names] if isinstance(names, str) else names; miss = [n for n in names if n not in getattr(a, kind)]
        if miss: raise KeyError(f'{rel}: missing {miss}; has {list(getattr(a, kind))[:40]}')
        setattr(b, kind, names)
    return getattr(b, kind)
