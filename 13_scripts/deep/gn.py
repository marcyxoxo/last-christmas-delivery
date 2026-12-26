"""Small Geometry Nodes systems for the sea: fish school, jellyfish pulse, sway, bubbles, drifting motes, splashes. Time = scene seconds + 'toff' value node."""
import bpy, numpy as np
from lcd import core as C, mat as M
T = M.T; TAU = 6.283185
def tree(name, extra=()):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = T(g); i, o = t.n('NodeGroupInput'), t.n('NodeGroupOutput'); return g, t, i, o
def clock(t): s = t.n('GeometryNodeInputSceneTime').outputs['Seconds']; v = t.n('ShaderNodeValue'); v.name = v.label = 'toff'; r = t.n('ShaderNodeValue'); r.name = r.label = 'trate'; r.outputs[0].default_value = 1.; return t.m('ADD', t.m('MULTIPLY', s, r.outputs[0]), v.outputs[0])
def at(t, name, kind='FLOAT'): n = t.n('GeometryNodeInputNamedAttribute', data_type=kind); n.inputs[0].default_value = name; return n.outputs[0]
def xyz(t, v): return t.n('ShaderNodeSeparateXYZ', {0: v}).outputs
def vec(t, x, y, z): return t.n('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0]
def sine(t, *terms): a = terms[0]; [a := t.m('ADD', a, b) for b in terms[1:]]; return t.m('SINE', a)
def attach(o, g, name='gn'): m = o.modifiers.new(name, 'NODES'); m.node_group = g; return m
def setpos(t, geo, off=None, pos=None):
    n = t.n('GeometryNodeSetPosition', {'Geometry': geo})
    if off is not None: t.set(n, 'Offset', off)
    if pos is not None: t.set(n, 'Position', pos)
    return n.outputs[0]
def store(t, geo, name, val, kind='FLOAT', dom='POINT'): return t.n('GeometryNodeStoreNamedAttribute', {'Geometry': geo, 'Name': name, 'Value': val}, data_type=kind, domain=dom).outputs[0]
def points(name, n, attrs, c, parent=None, co=None):
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co', np.asarray(co if co is not None else np.zeros((n, 3)), np.float32).ravel())
    for k, v in attrs.items(): C.attr(me, k, v, 'FLOAT_VECTOR' if np.ndim(v) == 2 else 'FLOAT')
    o = bpy.data.objects.new(name, me); C.link(o, c); o.parent = parent; return o
def pts(t, geo): return t.n('GeometryNodeMeshToPoints', {'Mesh': geo}).outputs[0]
def avoid(t, p, obj, R, half):
    """Push point p out of a capsule (half length along the object's Y axis, radius R)."""
    q = t.n('GeometryNodeObjectInfo', transform_space='ORIGINAL'); q.inputs[0].default_value = obj; loc = q.outputs['Location']; ax = t.n('FunctionNodeRotateVector', {0: (0, 1, 0), 1: q.outputs['Rotation']}).outputs[0]; d = t.v('SUBTRACT', p, loc); h = t.n('ShaderNodeClamp', {0: t.v('DOT_PRODUCT', d, ax), 1: -half, 2: half}).outputs[0]; r = t.v('SUBTRACT', d, t.scale(ax, h)); l = t.m('MAXIMUM', t.v('LENGTH', r), .01); nl = t.m('POWER', t.m('ADD', t.m('POWER', l, 3.), R**3), .33333); return t.v('ADD', p, t.scale(r, t.m('SUBTRACT', t.m('DIVIDE', nl, l), 1.)))
def fish_school(name, fish, n, c, parent, A, B, L=84., V=-1.7, spread=(4.6, 3.0), z=0., rg=None):
    """Stream of fish along X that wraps every L metres, bends round objects A and B, tails waving."""
    rg = rg or np.random.default_rng(1); cl = rg.choice(4, n, p=[.4, .3, .2, .1]); cx = np.array([0, 13, -15, 30.])[cl]; x = cx + rg.normal(0, 5.0, n); r = np.abs(rg.normal(0, .62, n)) + .1; a = rg.uniform(0, TAU, n); off = np.c_[x, r * np.cos(a) * spread[0], r * np.sin(a) * spread[1] + z]; o = points(name, n, dict(off=off, ph=rg.uniform(0, TAU, n), sz=rg.uniform(.75, 1.3, n)), c, parent)
    g, t, i, u = tree(name); tm = clock(t); of, ph, sz = at(t, 'off', 'FLOAT_VECTOR'), at(t, 'ph'), at(t, 'sz'); ox, oy, oz = xyz(t, of)
    def pos(tt):
        X = t.m('SUBTRACT', t.m('FLOORED_MODULO', t.m('ADD', t.m('ADD', ox, t.m('MULTIPLY', tt, V)), L / 2), L), L / 2); y = t.m('ADD', oy, t.m('MULTIPLY', sine(t, t.m('MULTIPLY', tt, .38), t.m('MULTIPLY', X, .13)), 1.5)); y = t.m('ADD', y, t.m('MULTIPLY', sine(t, t.m('MULTIPLY', tt, 1.15), ph), .16)); zz = t.m('ADD', oz, t.m('MULTIPLY', sine(t, t.m('MULTIPLY', tt, .33), t.m('MULTIPLY', X, .10), 2.), 1.0)); zz = t.m('ADD', zz, t.m('MULTIPLY', sine(t, t.m('MULTIPLY', tt, .9), t.m('MULTIPLY', ph, 2.)), .12)); p = vec(t, X, y, zz); p = avoid(t, p, A, 3.6, 6.6); return avoid(t, p, B, 3.4, 6.5) if B else p
    p0, p1 = pos(t.m('SUBTRACT', tm, .02)), pos(t.m('ADD', tm, .02)); p = t.scale(t.v('ADD', p0, p1), .5); d = t.v('NORMALIZE', t.v('ADD', t.v('SUBTRACT', p1, p0), (0, 0, 0))); rot = t.n('FunctionNodeAlignRotationToVector', {'Vector': d}, axis='Y', pivot_axis='Z').outputs[0]
    rot = t.n('FunctionNodeAlignRotationToVector', {'Vector': d}, axis='Y').outputs[0]; rot = t.n('FunctionNodeAxesToRotation', {0: t.scale(d, -1.), 1: (0, 0, 1)}, primary_axis='Y', secondary_axis='Z').outputs[0]
    geo = setpos(t, pts(t, i.outputs[0]), pos=p); geo = store(t, geo, 'sd', t.v('CROSS_PRODUCT', d, (0, 0, 1)), 'FLOAT_VECTOR'); X = xyz(t, p)[0]; ed = t.rng(t.m('ABSOLUTE', X), L / 2 - .5, L / 2 - 6.); ob = t.n('GeometryNodeObjectInfo'); ob.inputs[0].default_value = fish; ob.inputs['As Instance'].default_value = True
    ins = t.n('GeometryNodeInstanceOnPoints', {'Points': geo, 'Instance': ob.outputs['Geometry'], 'Rotation': rot, 'Scale': t.m('MULTIPLY', sz, ed)}).outputs[0]; re = t.n('GeometryNodeRealizeInstances', {0: ins}).outputs[0]; lx = at(t, 'lx'); w = t.m('MULTIPLY', t.m('MULTIPLY', t.m('POWER', lx, 1.6), .055), sine(t, t.m('MULTIPLY', tm, 15.), at(t, 'ph'), t.m('MULTIPLY', lx, -3.6))); re = setpos(t, re, off=t.scale(at(t, 'sd', 'FLOAT_VECTOR'), w)); t.L.new(re, u.inputs[0]); attach(o, g); o.data.materials.append(fish.data.materials[0]); return o
def sway(name, amp=.25, freq=.5, k=.5, attr_='h'):
    """Bend a mesh by the point attribute h (0 = root, metres up); used by kelp and hanging things."""
    g, t, i, u = tree(name); tm = clock(t); h = at(t, attr_); p = t.n('GeometryNodeInputPosition').outputs[0]; pt = xyz(t, p); a = t.m('MULTIPLY', t.m('POWER', h, 1.25), amp); x = t.m('MULTIPLY', a, sine(t, t.m('MULTIPLY', tm, freq * TAU), t.m('MULTIPLY', h, -k), t.m('MULTIPLY', pt[1], .7))); y = t.m('MULTIPLY', a, t.m('MULTIPLY', sine(t, t.m('MULTIPLY', tm, freq * TAU * .77), t.m('MULTIPLY', h, -k * 1.2), 1.7), .6)); t.L.new(setpos(t, i.outputs[0], off=vec(t, x, y, 0.)), u.inputs[0]); return g
def jelly(name, freq=.45, ph=0., amp=.2, tent=.16):
    """Bell pulse and trailing tentacles. u = 0 apex .. 1 rim, d = metres down a tentacle, a = angle."""
    g, t, i, o = tree(name); tm = clock(t); u, d, a = at(t, 'u'), at(t, 'd'), at(t, 'a'); p = t.n('GeometryNodeInputPosition').outputs[0]; x, y, z = xyz(t, p); w = t.m('ADD', t.m('MULTIPLY', tm, freq * TAU), ph); pl = sine(t, w, t.m('MULTIPLY', u, -1.3), t.m('MULTIPLY', d, -1.1)); pl = t.m('MULTIPLY', pl, t.m('EXPONENT', t.m('MULTIPLY', d, -.5))); s = t.m('ADD', 1., t.m('MULTIPLY', t.m('MULTIPLY', pl, t.m('POWER', u, 1.4)), amp)); lz = t.m('MULTIPLY', t.m('MULTIPLY', pl, u), amp * .42); q = t.m('MULTIPLY', t.m('POWER', d, 1.2), tent); dx = t.m('MULTIPLY', q, sine(t, t.m('MULTIPLY', tm, 1.3), t.m('MULTIPLY', d, -2.4), t.m('MULTIPLY', a, 2.), ph)); dy = t.m('MULTIPLY', q, sine(t, t.m('MULTIPLY', tm, 1.07), t.m('MULTIPLY', d, -2.1), t.m('MULTIPLY', a, 3.), ph + 2.)); t.L.new(setpos(t, i.outputs[0], pos=vec(t, t.m('ADD', t.m('MULTIPLY', x, s), dx), t.m('ADD', t.m('MULTIPLY', y, s), dy), t.m('ADD', z, lz))), o.inputs[0]); return g
def motes(name, src, n, lo, hi, c, parent, drift=(.05, .02, .03), size=(.6, 1.6), rg=None, keep_out=None):
    """Slowly drifting instances inside a box, wrapping at its sides."""
    rg = rg or np.random.default_rng(2); lo, hi = np.array(lo, float), np.array(hi, float); o = points(name, n, dict(ph=rg.uniform(0, TAU, n), sz=rg.uniform(*size, n)), c, parent, rg.uniform(0, 1, (n, 3)) * (hi - lo)); g, t, i, u = tree(name); tm = clock(t); p = t.n('GeometryNodeInputPosition').outputs[0]; ph = at(t, 'ph'); q = t.v('ADD', p, t.scale(tuple(drift), tm)); q = t.v('ADD', q, t.scale(vec(t, sine(t, t.m('MULTIPLY', tm, .6), ph), sine(t, t.m('MULTIPLY', tm, .47), t.m('MULTIPLY', ph, 3.)), sine(t, t.m('MULTIPLY', tm, .53), t.m('MULTIPLY', ph, 5.))), .12)); X = xyz(t, q); D = hi - lo; q = vec(t, *[t.m('ADD', t.m('FLOORED_MODULO', X[k], float(D[k])), float(lo[k])) for k in range(3)]); sc_ = at(t, 'sz')
    if keep_out: dq = t.v('LENGTH', t.v('SUBTRACT', avoid(t, q, keep_out, 1.9, 6.4), q)); sc_ = t.m('MULTIPLY', sc_, t.m('LESS_THAN', dq, .55))
    geo = setpos(t, pts(t, i.outputs[0]), pos=q); ob = t.n('GeometryNodeObjectInfo'); ob.inputs[0].default_value = src; ob.inputs['As Instance'].default_value = True; ins = t.n('GeometryNodeInstanceOnPoints', {'Points': geo, 'Instance': ob.outputs['Geometry'], 'Scale': sc_}).outputs[0]; t.L.new(ins, u.inputs[0]); attach(o, g); return o
def bubbles(name, src, n, c, parent, life=3.2, rise=1.5, spread=.22, wind=(0, 0, 0), size=(.35, 1.4), rg=None):
    """Stream from the parent empty: each bubble has a birth phase, rises, wobbles, grows. wind = water moving past (minus the vehicle's velocity). Keep the parent unrotated."""
    rg = rg or np.random.default_rng(4); r = np.abs(rg.normal(0, .6, n)); a = rg.uniform(0, TAU, n); o = points(name, n, dict(off=np.c_[r * np.cos(a), r * np.sin(a), rg.normal(0, .3, n)], ph=rg.uniform(0, 1, n), sz=rg.uniform(*size, n)**1.6), c, parent); g, t, i, u = tree(name); tm = clock(t); ph = at(t, 'ph'); k = t.m('FRACT', t.m('ADD', t.m('DIVIDE', tm, life), ph)); ag = t.m('MULTIPLY', k, life); wn = t.n('ShaderNodeCombineXYZ', {0: wind[0], 1: wind[1], 2: wind[2]}); wn.name = 'wind'; p = t.v('ADD', t.scale(at(t, 'off', 'FLOAT_VECTOR'), t.m('ADD', spread * .4, t.m('MULTIPLY', t.m('POWER', k, .7), spread * 2.4))), t.scale(wn.outputs[0], ag)); p = t.v('ADD', p, vec(t, t.m('MULTIPLY', sine(t, t.m('MULTIPLY', ag, 5.), t.m('MULTIPLY', ph, 40.)), .05), t.m('MULTIPLY', sine(t, t.m('MULTIPLY', ag, 4.3), t.m('MULTIPLY', ph, 70.)), .05), t.m('MULTIPLY', ag, t.m('ADD', rise * .7, t.m('MULTIPLY', at(t, 'sz'), rise * .35))))); geo = setpos(t, pts(t, i.outputs[0]), pos=p); ob = t.n('GeometryNodeObjectInfo'); ob.inputs[0].default_value = src; ob.inputs['As Instance'].default_value = True; fade = t.m('MULTIPLY', t.rng(k, 0., .06), t.rng(k, 1., .85)); on = t.n('ShaderNodeValue'); on.name = 'on'; on.outputs[0].default_value = 1.; ins = t.n('GeometryNodeInstanceOnPoints', {'Points': geo, 'Instance': ob.outputs['Geometry'], 'Scale': vec(t, t.m('MULTIPLY', t.m('MULTIPLY', at(t, 'sz'), fade), on.outputs[0]), t.m('MULTIPLY', t.m('MULTIPLY', at(t, 'sz'), fade), on.outputs[0]), t.m('MULTIPLY', t.m('MULTIPLY', at(t, 'sz'), t.m('MULTIPLY', fade, .78)), on.outputs[0]))}).outputs[0]; t.L.new(ins, u.inputs[0]); attach(o, g); return o
def set_time(offset=0., rate=1.):
    """Shift or slow every sea system (fish, jellies, kelp, bubbles, motes)."""
    for g in bpy.data.node_groups:
        for n in g.nodes:
            if n.name == 'toff': n.outputs[0].default_value = offset
            elif n.name == 'trate': n.outputs[0].default_value = rate
