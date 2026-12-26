"""Submarine. from deep import sub as S; s = S.load(interior=True)  ->  dict(root, ext, int, marks, objs)
Exterior properties on s['root']: prop, dive_plane, rudder, hatch, lights, beam, periscope, scope_turn. Interior on s['int']: helm, valve, valves, pressure, sway, strap, lights, levers, t."""
import bpy, math
from lcd import core as C, mat as M, look as L
from . import anim as A, hull as H
from .anim import key, path
FLOOR = H.FLOOR
def load(exterior=True, interior=False, light=False, ice=True):
    h = dict(root=None, int=None, marks={}, objs={})
    if exterior:
        _, ob = A.bring('05_vehicles/sub/sub.blend', 'SUB_EXT'); h['root'] = ob['SUB_ROOT']; h['objs'].update(ob); h['marks'].update({k: o for k, o in ob.items() if k.startswith('MARK_')})
        if not ice: A.exclude('SUB_EXT_ICE')
    if interior:
        cs, ob = A.bring('05_vehicles/sub/sub_int.blend', ['SUB_INT'] + (['SUB_INT_LIGHT'] if light else [])); h['int'] = ob['SUB_INT_ROOT']; h['objs'].update(ob); h['marks'].update({k + ('_int' if k in h['marks'] else ''): o for k, o in ob.items() if k.startswith('MARK_')})
        if exterior: h['int'].parent = h['root']; h['int'].location = (0, 0, FLOOR); [A.exclude(n) for n in ('SUB_EXT_GUTS', 'SUB_INT_DOME', 'SUB_INT_WINDOWS')]
    return h
def wall(name, show=False):
    """Hide or show a camera wall: 'L' (+X, valves, chart table), 'R' (-X, window, rack), 'CEIL', 'BACK'."""
    A.exclude({'L': 'SUB_INT_WALL_L', 'R': 'SUB_INT_WALL_R', 'CEIL': 'SUB_INT_CEIL', 'BACK': 'SUB_INT_BACK'}[name], not show)
def open_hatch(s, f0, f1, to=1.): return key(s['root'], 'hatch', [(f0, s['root']['hatch']), (f1, to)])
def run_prop(s, f0, f1, turns): return key(s['root'], 'prop', [(f0, 0.), (f1, float(turns))], 'LINEAR')
def turn_valve(s, f0, f1, turns=.6): return key(s['int'], 'valve', [(f0, s['int']['valve']), (f1, s['int']['valve'] + turns)])
def strap(s, f0, f1): return key(s['int'], 'strap', [(f0, 0.), (f1, 1.)])
