"""S19-S22 ice station. from deep import icestation as I; h = I.load(); I.surface(h, sub_root, 1, 60)
Properties on h['root']: break (0..1), splash (seconds, follows break), pour, lights, wind."""
import bpy, math
from lcd import core as C, mat as M, look as L
from . import anim as A, gn as G, deep as D
from .anim import key, path
def load(sky=True, light=True, mist=.0035):
    """sky=False leaves the world to the SKY department. mist = depth haze density (0 = none)."""
    cs, ob = A.bring('04_environments/icestation/icestation.blend', ['ICESTATION'] + (['ICESTATION_LIGHT'] if light else [])); A.exclude('ICE_LIB'); bpy.context.scene.cycles.transparent_max_bounces = 20
    if sky: L.world('#0b1238', '#2c4a7c', '#1a2648', .42, stars=2.2)
    h = dict(root=ob['ICE_ROOT'], objs=ob, marks={k: o for k, o in ob.items() if k.startswith('MARK_')}, pour=ob['ICE_POUR_ROOT'])
    if mist: h['mist'] = D.haze(mist, '#4a6ea8', .42, 'ICE_haze', (900, 700, 60), (130, 180, 29.6))
    return h
def hull_lights(root, cool=1., warm=1.):
    """Shape the camera side of the submarine: silver key from the front, lantern-warm kick low at the windows. Parented to it."""
    c = C.coll('ICE_SUB_LIGHTS'); o = [L.light('AREA', 'ICE_hull_key', (-15, -13, 7), (0, -2, 0), 2300 * cool, '#a9c6ff', 5., c=c, parent=root, spec=.7), L.light('AREA', 'ICE_hull_warm', (-7, 1.5, 1.4), (-1, .2, .4), 330 * warm, '#ffad5a', 1.4, c=c, parent=root)]
    for l in o: l.visible_camera = False
    return o
def surface(h, sub_root=None, f0=1, f1=60, rise=7.5):
    """S19: the submarine comes up through the ice between f0 and f1; slabs, splash and pouring water follow."""
    r = h['root']; m = h['marks']['MARK_sub_surface'].location; n = f1 - f0; k = lambda q: f0 + n * q
    if sub_root:
        hull_lights(sub_root); path(sub_root, [(f0 - 10, (m.x, m.y, -rise), 90, -4), (k(.12), (m.x, m.y, -4.0), 90, -10), (k(.42), (m.x, m.y, 1.5), 90, -9), (k(.72), (m.x, m.y, -.35), 90, 3), (k(1.), (m.x, m.y, .05), 90, 0)]); h['pour'].parent = sub_root; h['pour'].location = (0, 0, 0); h['pour'].rotation_euler = (0, 0, 0)
    key(r, 'break', [(k(.10), 0.), (k(.95), 1.)], 'LINEAR'); key(r, 'splash', [(k(.12), 0.), (k(.12) + 96, 4.)], 'LINEAR'); key(r, 'pour', [(k(.2), 0.), (k(.38), 1.), (k(1.), .8), (k(1.) + 60, .1)]); return h
def settled(h, sub_root=None):
    """S20, S21: the submarine already floats in the broken ice."""
    m = h['marks']['MARK_sub_surface'].location; r = h['root']; [r.driver_remove(p) for p in ('["splash"]',)]; r['break'] = 1.; r['splash'] = 30.; r['pour'] = .12
    if sub_root: hull_lights(sub_root); sub_root.location = m; sub_root.rotation_euler = (0, 0, math.pi / 2); h['pour'].parent = sub_root; h['pour'].location = (0, 0, 0); h['pour'].rotation_euler = (0, 0, 0)
    return h
set_time = G.set_time
