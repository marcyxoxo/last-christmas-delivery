"""S16, S17, S18 undersea. from deep import deep as D; h = D.load(parts='open'|'cave'|'all')"""
import bpy, math
from lcd import core as C, mat as M, look as L
from . import anim as A, gn as G
from .anim import key, path
T = M.T
def haze(density=.032, col='#1c7f86', bright=.55, name='DEEP_haze', size=(420, 420, 60), loc=(60, 20, -29.5)):
    """Clean depth haze: homogeneous absorption + emission, no noise, cheap. Colour at infinity = col * bright; red dies first."""
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    o = L.fog(name, size, loc, 0.); m = o.data.materials[0]; nt = m.node_tree; nt.nodes.clear(); t = T(nt); c = M.rgb(col); t_ = t.n('ShaderNodeVolumeAbsorption', {'Color': (0, .18, .22, 1), 'Density': density}); e = t.n('ShaderNodeEmission', {'Color': (c[0], c[1] * .82, c[2] * .78, 1), 'Strength': density * bright}); s = t.n('ShaderNodeAddShader', {0: t_.outputs[0], 1: e.outputs[0]}); u = t.n('ShaderNodeOutputMaterial'); nt.links.new(s.outputs[0], u.inputs['Volume']); return o
def load(parts='open', whale=True, far=2, haze_=.032):
    """Brings the sea in. parts: 'open' (S16, S18), 'cave' (S17), 'all'. Returns {'root', 'marks', 'objs', 'whale', 'far', 'avoid'}."""
    cs, ob = A.bring('04_environments/deep/deep.blend', ['DEEP_WORLD', 'DEEP_LIGHT']); A.exclude('DEEP_LIB')
    if parts == 'open': A.exclude('DEEP_CAVE')
    if parts == 'cave': [A.exclude('DEEP_' + n) for n in ('CEILING', 'SHAFTS', 'SEABED', 'FISH', 'MOTES', 'JELLY', 'BUBBLES')]
    h = dict(root=ob['DEEP_ROOT'], objs=ob, marks={k: o for k, o in ob.items() if k.startswith('MARK_')}, avoid=ob['DEEP_AVOID_A'], avoid2=ob['DEEP_AVOID_B'], whale=None, far=[]); L.world('#1c7f86', '#125a66', '#062028', .55); bpy.context.scene.cycles.transparent_max_bounces = 24
    if haze_: h['haze'] = haze(haze_, **({} if parts != 'cave' else dict(col='#1d6f92', bright=.42)))
    if whale and parts != 'cave':
        names = ['WHALE'] + (['WHALE_LO'] if far else []); wc, wo = A.bring('04_environments/deep/whale.blend', names); h['whale'] = wo['WHALE_ROOT']; h['whale_objs'] = wo; place(h['whale'], h['marks']['MARK_whale'])
        if far:
            place(wo['WHALE_LO_ROOT'], h['marks']['MARK_whale_far1']); h['far'].append(wo['WHALE_LO_ROOT'])
            if far > 1: c2 = dup(wc['WHALE_LO']); place(c2, h['marks']['MARK_whale_far2']); c2.scale = (.8,) * 3; h['far'].append(c2)
    return h
def dup(coll):
    """Second independent whale (own rig, shared meshes)."""
    mp = {}; c = bpy.data.collections.new(coll.name + '_2'); bpy.context.scene.collection.children.link(c)
    for o in coll.objects: q = o.copy(); mp[o] = q; c.objects.link(q)
    for o, q in mp.items():
        q.parent = mp.get(o.parent, o.parent)
        for m in q.modifiers:
            if m.type == 'ARMATURE': m.object = mp.get(m.object, m.object)
        if q.animation_data:
            for f in q.animation_data.drivers:
                for v in f.driver.variables:
                    for tg in v.targets: tg.id = mp.get(tg.id, tg.id)
    r = mp[next(o for o in coll.objects if o.name.endswith('_ROOT'))]; f = r.animation_data.drivers[0]; f.driver.expression = 'frame/24*0.13+0.4'; return r
def place(o, mark): o.location = mark.matrix_world.translation if mark.parent is None else mark.location; o.rotation_euler = mark.rotation_euler
def part_fish(h, sub_root=None, whale_root=None):
    """Make the school part round the submarine (and the whale)."""
    for e, r in ((h['avoid'], sub_root), (h['avoid2'], whale_root)):
        if r: [e.constraints.new(k).__setattr__('target', r) for k in ('COPY_LOCATION', 'COPY_ROTATION')]
def swim(whale, f0, f1, cycles, start=0., mode='LINEAR'): return key(whale, 'swim', [(f0, start), (f1, start + cycles)], mode)
def bubbles_at(parent, n=160, life=3.2, rise=1.5, spread=.22, wind=(0, 0, 0), name='DEEP_stream'):
    """Bubble stream from an empty or mark. wind = minus the vehicle's velocity in m/s. The stream stays world-upright."""
    e = C.empty(name + '_src', (0, 0, 0)); c = e.constraints.new('COPY_LOCATION'); c.target = parent; return G.bubbles(name, bpy.data.objects['DEEP_bub'], n, bpy.context.scene.collection, e, life, rise, spread, wind)
def shafts(v): bpy.data.materials['DEEP_shaft_light'].node_tree.nodes['shaft'].outputs[0].default_value = v
def sub_lights(root, key_=1., fill=1., warm=1., cave=False):
    """Film lights that travel with the submarine: cool back rim from above, soft teal fill from the camera side, a warm kick under the windows."""
    root['beam'] = 1.; c = C.coll('DEEP_SUB_LIGHTS'); o = []
    for n, p, tg, w, col, sz in (('rim', (6.5, -1, 8.5), (0, 0, 0), 3400 * key_, '#b8fff0' if not cave else '#9ad8ff', 5.), ('fill', (-13, -5, 1.5), (0, -.5, -.5), 900 * fill, '#3fb8b8' if not cave else '#4a9ad8', 6.), ('warm', (-4.2, -1.8, -3.4), (-1.2, -1., -1.4), 150 * warm, '#ffa04a', 1.6), ('nose', (-5, -10, 2.5), (0, -5, 0), 420 * fill, '#ffd9a0', 1.6)) + ((('mag', (-3, 9, -4), (0, 3, -.5), 900 * fill, '#c56aff', 3.),) if cave else ()): o.append(L.light('AREA', 'DEEP_sub_' + n, p, tg, w, col, sz, c=c, parent=root))
    for l in o: l.visible_camera = False
    return o
set_time = G.set_time
def shot(n, sub, h):
    """Rehearsal of S16, S17 or S18: keys the submarine and whale, returns (loc0, target0, lens, loc1, target1, frames)."""
    if n == 16: path(sub, [(1, (-6, 6, -8.0), 90, 3), (72, (3.5, 6, -11.2), 90, 5)]); part_fish(h, sub, h['whale']); set_time(4.); return (-1.5, -20, -14.6), (.5, 6, -9.0), 28, (1.5, -19, -15.4), (3.0, 6, -10.2), 72
    if n == 18:
        w = h['whale']; sub.location = (0, 0, -12); sub.rotation_euler = (0, 0, math.pi / 2); ex, ey, ez = (.6, -3.75, -12.42); part_fish(h, sub, w)      # the eye passes the starboard window at frame 62
        path(w, [(1, (ex - 4.37 - 7.5, ey - 1.9, ez + .7), 90, 0, 0), (62, (ex - 4.37, ey - 1.54, ez + .91), 90, 0, 0), (84, (ex - 4.37 + .55, ey - 1.54, ez + .91), 90, 0, 0), (120, (ex - 4.37 + 4.2, ey - 1.7, ez + .8), 92, 0, 0)]); swim(w, 1, 120, .7, .35); w['blink_auto'] = 0.; key(w, 'blink', [(66, 0.), (70, 1.), (77, 0.)]); key(w, 'flipper', [(1, -.75), (120, -.9)]); w['sweep'] = .6; w['drift'] = .4; key(w, 'look_h', [(40, -.25), (62, 0.), (84, .1)]); return (-.6, -6.6, -12.3), (.62, -1.9, -12.45), 40, (.10, .35, -12.22), (.61, -2.4, -12.47), 108
    if n == 17: path(sub, [(1, (140, 0, -12.4), 90, 0, 0), (60, (149, 0, -12.8), 90, 1, 2)], 'LINEAR'); return (143.5, -20.5, -14.6), (143.5, 0, -12.2), 30, (152, -20, -13.8), (152, 0, -12.4), 60
