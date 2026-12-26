"""Things that travel along a path for ever: gifts on belts, belt slats, lift platforms, snow. One geometry-nodes group, driven by a `t` property in seconds."""
import bpy, math, numpy as np
from lcd import core as C
from rail import kit as K
def group():
    n = 'RAIL_flow'
    if n in bpy.data.node_groups: return bpy.data.node_groups[n]
    g = bpy.data.node_groups.new(n, 'GeometryNodeTree'); I = lambda a, k, d=None: setattr(g.interface.new_socket(a, in_out='INPUT', socket_type=k), 'default_value', d) if d is not None else g.interface.new_socket(a, in_out='INPUT', socket_type=k)
    I('Geometry', 'NodeSocketGeometry'); I('T', 'NodeSocketFloat', 0.); I('Speed', 'NodeSocketFloat', .5); I('Length', 'NodeSocketFloat', 10.); I('Curve', 'NodeSocketObject'); I('Items', 'NodeSocketCollection'); I('Fade', 'NodeSocketFloat', .35); I('Tilt', 'NodeSocketFloat', 1.); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, Lk = g.nodes, g.links; i = N.new('NodeGroupInput'); o = N.new('NodeGroupOutput'); G = {s.name: s for s in i.outputs if s.name}
    def nd(t, ins=(), **p):
        x = N.new(t); [setattr(x, a, b) for a, b in p.items()]
        for a, b in dict(ins).items(): q = x.inputs[a]; (Lk.new(b, q) if isinstance(b, bpy.types.NodeSocket) else setattr(q, 'default_value', b))
        return x
    m = lambda op, a, b=0., c=0.: nd('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op).outputs[0]; v = lambda op, a, b=(0, 0, 0): nd('ShaderNodeVectorMath', {0: a, 1: b}, operation=op).outputs[0]
    def at(nm, k='FLOAT'): return nd('GeometryNodeInputNamedAttribute', {0: nm}, data_type=k).outputs[0]
    s = m('FLOORED_MODULO', m('ADD', at('s0'), m('MULTIPLY', G['T'], G['Speed'])), G['Length']); cv = nd('GeometryNodeObjectInfo', {'Object': G['Curve']}); sc = nd('GeometryNodeSampleCurve', mode='LENGTH', use_all_curves=False); Lk.new(cv.outputs['Geometry'], sc.inputs['Curves']); Lk.new(s, next(q for q in sc.inputs if q.name == 'Length' and q.enabled)); P, tg = sc.outputs['Position'], sc.outputs['Tangent']
    side = v('NORMALIZE', v('CROSS_PRODUCT', tg, (0, 0, 1))); sd = nd('ShaderNodeVectorMath', {0: side}, operation='SCALE'); Lk.new(at('lat'), sd.inputs['Scale']); pos = v('ADD', P, sd.outputs[0])
    m2p = nd('GeometryNodeMeshToPoints', {'Mesh': G['Geometry']}); sp = nd('GeometryNodeSetPosition', {'Geometry': m2p.outputs[0], 'Position': pos}); al = lambda r, piv, vec: nd('FunctionNodeAlignRotationToVector', ({'Rotation': r} if r else {}) | {'Vector': vec}, axis='X', pivot_axis=piv).outputs[0]
    flat = nd('ShaderNodeCombineXYZ', {}); sx = nd('ShaderNodeSeparateXYZ', {0: tg}); Lk.new(sx.outputs[0], flat.inputs[0]); Lk.new(sx.outputs[1], flat.inputs[1]); tl = nd('ShaderNodeCombineXYZ', {}); Lk.new(sx.outputs[0], tl.inputs[0]); Lk.new(sx.outputs[1], tl.inputs[1]); Lk.new(m('MULTIPLY', sx.outputs[2], G['Tilt']), tl.inputs[2])
    r1 = al(None, 'Z', flat.outputs[0]); r2 = al(r1, 'Y', tl.outputs[0]); e = nd('FunctionNodeEulerToRotation', {0: at('rot', 'FLOAT_VECTOR')}); rr = nd('FunctionNodeRotateRotation', {'Rotation': r2, 'Rotate By': e.outputs[0]}, rotation_space='LOCAL')
    fd = nd('ShaderNodeClamp', {0: m('DIVIDE', m('MINIMUM', s, m('SUBTRACT', G['Length'], s)), m('MAXIMUM', G['Fade'], .0001))}).outputs[0]; k = m('MULTIPLY', at('scl'), fd); ci = nd('GeometryNodeCollectionInfo', {'Collection': G['Items'], 'Separate Children': True, 'Reset Children': True}); iop = nd('GeometryNodeInstanceOnPoints', {'Points': sp.outputs[0], 'Instance': ci.outputs[0], 'Pick Instance': True, 'Instance Index': at('idx', 'INT'), 'Rotation': rr.outputs[0], 'Scale': k}); Lk.new(iop.outputs[0], o.inputs[0]); return g
def path_object(name, P, c, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; s = cu.splines.new('POLY'); s.points.add(len(P) - 1); s.points.foreach_set('co', np.c_[P, np.ones(len(P))].astype(np.float32).ravel()); s.use_cyclic_u = closed; o = bpy.data.objects.new(name, cu); C.link(o, c); o.hide_render = True; return o
def flow(name, c, root, P, items, speed, spacing, seed=0, closed=False, lat=0., yaw=.35, scale=(1., 1.), fade=.35, tilt=1., n_items=None, jitter=.3, prop='t', order=None):
    """items = collection. spacing in metres. Drives itself from root[prop]."""
    P = np.asarray(P, float); L = K.arclen(np.vstack([P, P[:1]]) if closed else P)[-1]; n = max(1, int(L / spacing)); g = np.random.default_rng(seed); cv = path_object('RAIL_path_' + name, P, c, closed); me = bpy.data.meshes.new('RAIL_flow_' + name); me.vertices.add(n); o = bpy.data.objects.new('RAIL_flow_' + name, me); C.link(o, c)
    C.attr(me, 's0', (np.arange(n) + .5 + g.uniform(-jitter, jitter, n)) * L / n); C.attr(me, 'lat', g.uniform(-lat, lat, n)); C.attr(me, 'scl', g.uniform(*scale, n)); C.attr(me, 'rot', np.c_[0 * np.arange(n), 0 * np.arange(n), g.uniform(-yaw, yaw, n) + (g.integers(0, 4, n) * math.pi / 2 if yaw else 0)], 'FLOAT_VECTOR'); m_ = n_items or len(items.objects); a = me.attributes.new('idx', 'INT', 'POINT'); a.data.foreach_set('value', (g.permutation(np.arange(n) * 7 + g.integers(0, 3, n)) % m_ if order is None else np.arange(n) % m_).astype(np.int32))
    m = o.modifiers.new('flow', 'NODES'); m.node_group = group(); ids = {q.name: q.identifier for q in m.node_group.interface.items_tree if q.item_type == 'SOCKET' and q.in_out == 'INPUT'}; I = m.properties.inputs
    for k_, v_ in dict(Speed=speed, Length=float(L), Curve=cv, Items=items, Fade=0. if closed else fade, Tilt=tilt).items(): getattr(I, ids[k_]).value = v_
    d = o.driver_add(f'modifiers["flow"].properties.inputs.{ids["T"]}.value').driver; d.type = 'SUM'; x = d.variables.new(); x.type = 'SINGLE_PROP'; x.targets[0].id = root; x.targets[0].data_path = f'["{prop}"]'; return o
