"""Dispatch workshop + station platform. From shot scripts:
    from rail import workshop
    w = workshop.load()                       # appends WORKSHOP, STATION, WORKSHOP_LIGHT and the train standing at the platform; sets the night world
    workshop.clock(w, -24, 200)               # everything in the hall moves: w['root']['t'] = seconds
    workshop.depart(w, 1, 72, 13.)            # S06: the train starts from rest and is 13 m down the line at frame 72
    w['marks']['MARK_pip_bench'], w['elves']  # positions; elves = [dict(name, loc, rot, job)]"""
import bpy, math
from lcd import core as C, look as L
from rail import loco
LIB = '04_environments/workshop/workshop.blend'
def load(parts=('WORKSHOP', 'STATION', 'WORKSHOP_LIGHT'), train=True, haze=1., shafts=True, world=True):
    """haze scales the fog density (0 removes both boxes of air)."""
    cs = C.load(LIB, list(parts), link_=False); s = bpy.context.scene.collection; [s.children.link(c) for c in cs]; h = dict(zip(parts, cs)); al = [o for c in cs for o in c.all_objects]; f = lambda n: next((o for o in al if o.name.split('.')[0] == n), None); h['root'] = f('RAIL_WS'); h['marks'] = {o.name.split('.')[0]: o for o in al if o.name.startswith('MARK_')}; h['obj'] = f
    h['elves'] = [dict(name=o.name, loc=tuple(o.location), rot=o.rotation_euler[2], job=o['job']) for n, o in sorted(h['marks'].items()) if n.startswith('MARK_elf')]; h['stamp'], h['tag'] = f('RAIL_STAMP'), f('RAIL_TAG')
    for n in ('RAIL_haze', 'RAIL_haze_station'):
        o = f(n)
        if o and haze <= 0: bpy.data.objects.remove(o)
        elif o: o.data.materials[0].node_tree.nodes['DENSITY'].outputs[0].default_value *= haze
    if not shafts: [setattr(o, 'hide_render', True) for o in al if o.name.startswith('RAIL_shafts')]
    if train and 'STATION' in parts: h['train'] = loco.load(loc=h['marks']['MARK_train_root'].location if 'MARK_train_root' in h['marks'] else (2.8, -52.6, -.75))
    if world: L.world('#0a1536', '#2f4a86', '#101a30', 1., stars=1.4, glow_='#7f9fe0', glow_dir=(-1, .1, .55), glow_pow=.8)
    return h
def clock(h, f0=-24, f1=240, t0=None): loco.clock(h, f0, f1) if t0 is None else (loco.key(h['root'], 't', [(f0, t0), (f1, t0 + (f1 - f0) / 24.)]), loco.linear(h['root']))
def depart(h, f0, f1, dist, doors=None):
    """Standing start from f0; `dist` metres gone at f1. doors=(a, b): the rear door shuts between those frames."""
    loco.straight(h['train'], [(f0, 0.), (f1, dist)], accel=True)
    if doors: shut(h, *doors)
def shut(h, a, b, prop='door_rear'):
    """S03: the last mail wagon is being shut."""
    loco.key(h['train']['train'], prop, [(a, 1.), (b, 0.)])
CAMS = dict(s01_start=((-6.5, -25., 17.4), (1.5, 26, 6.2), 28), s01_end=((.55, -2.9, 1.65), (-.02, .5, .82), 28), s01_back=((-9, 44, 15), (1, -12, 3), 28), s02=((-.35, -2.3, 1.18), (0, .55, .86), 50), s03=((-.02, .30, .99), (.36, -2.98, .74), 85), s04=((-.5, -1.55, .98), (0, .55, .98), 65), s05=((-5.4, -11.2, 1.05), (0, -12.4, .85), 32), s05_back=((-.6, -3.5, 1.25), (.4, -26, 1.3), 32), s06=((-4.6, -42.5, .62), (1.2, -37.4, 1.35), 35), s06_b=((-3.4, -29., .8), (1.8, -45, 1.7), 35), plat=((-6., -78., 2.2), (1.5, -40, 1.6), 28), side=((-19.5, -8, 2.2), (6, 14, 4.5), 26))
