"""Christmas mail train and its cab. Import from shot scripts:
    from rail import loco
    h = loco.load()                                  # appends LOCO, TENDER, CARRIAGE_A, CARRIAGE_END, coupled on straight track, facing -Y
    loco.straight(h, [(1, 0.), (72, 14.)])           # leaves along -Y: dist and position keyed
    loco.run(h, pts, [(1, 60.), (84, 120.)])         # along a curve: s = metres along pts of the engine's root
    cab = loco.cab()                                 # cab['root']['regulator'|'brake'|'door'|'t'|'fire'|'pressure'] all keyable"""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from lcd import core as C
LIB = '05_vehicles/loco/loco.blend'
GAP = dict(LOCO=0., TENDER=5.50, CARRIAGE_A=11.90, CARRIAGE_END=20.60); ROOT = dict(LOCO='RAIL_LOCO', TENDER='RAIL_TENDER', CARRIAGE_A='RAIL_CARR_A', CARRIAGE_END='RAIL_CARR_END')
PIV = dict(LOCO=(-1.35, 1.65), TENDER=(-.95, .95), CARRIAGE_A=(-2.65, 2.65), CARRIAGE_END=(-2.65, 2.65))      # local y of the two pivots on the track
LENGTH = 29.4      # plough tip to rear balcony; front is 4.7 ahead of the engine root, rear 24.7 behind it
def _get(c, base): return next(o for o in c.all_objects if o.name == base or o.name.startswith(base + '.'))
def load(parts=('LOCO', 'TENDER', 'CARRIAGE_A', 'CARRIAGE_END'), c=None, loc=(0, 0, 0), rz=0.):
    """Append the train. Returns dict: train (master empty: props dist, sway, bell, door_side, door_rear), roots, bogies, marks, colls."""
    cs = C.load(LIB, list(parts), link_=False); tr = C.empty('RAIL_TRAIN', loc, c, size=2.); tr.rotation_euler[2] = rz
    for k, v in dict(dist=0., sway=1., bell=.15, door_side=0., door_rear=0.).items(): tr[k] = v
    h = dict(train=tr, roots={}, bogies={}, marks={}, colls={})
    for p, q in zip(parts, cs):
        (c or bpy.context.scene.collection).children.link(q); r = _get(q, ROOT[p]); r.parent = tr; r.location = (0, GAP[p], 0); h['roots'][p] = r; h['colls'][p] = q; h['bogies'][p] = [o for o in q.all_objects if '_BOGIE_' in o.name and o.type == 'EMPTY']; h['marks'].update({o.name.split('.')[0]: o for o in q.all_objects if o.name.startswith('MARK_')})
        for k in ('dist', 'sway') + (('bell',) if p == 'LOCO' else ()) + (('door_side', 'door_rear') if p == 'CARRIAGE_END' else ()): f = r.driver_add(f'["{k}"]').driver; f.type = 'SUM'; v = f.variables.new(); v.type = 'SINGLE_PROP'; v.targets[0].id = tr; v.targets[0].data_path = f'["{k}"]'
    return h
def key(o, prop, keys):
    """Key a custom property: keys = [(frame, value), ...]."""
    for f, v in keys: o[prop] = float(v); o.keyframe_insert(f'["{prop}"]', frame=f)
def ease(keys):
    """[(frame, metres)] -> function(frame), smooth through the points, constant speed outside."""
    f, s = np.array(keys, float).T; n = len(f)
    if n == 1: return lambda x: s[0]
    d = np.diff(s) / np.diff(f); m = np.r_[d[0], [(a + b) / 2 for a, b in zip(d[:-1], d[1:])], d[-1]]
    def g(x):
        if x <= f[0]: return s[0] + m[0] * (x - f[0])
        if x >= f[-1]: return s[-1] + m[-1] * (x - f[-1])
        i = min(np.searchsorted(f, x, 'right') - 1, n - 2); h = f[i + 1] - f[i]; t = (x - f[i]) / h; return (2 * t**3 - 3 * t * t + 1) * s[i] + (t**3 - 2 * t * t + t) * h * m[i] + (-2 * t**3 + 3 * t * t) * s[i + 1] + (t**3 - t * t) * h * m[i + 1]
    return g
def straight(h, keys, pre=24, post=6, accel=False):
    """Drive along the train's own -Y. keys = [(frame, metres)]. accel=True: standing start that keeps speeding up (2 keys: start, end)."""
    tr = h['train']; f0, f1 = keys[0][0], keys[-1][0]; g = ease(keys)
    if accel: s0, s1 = keys[0][1], keys[-1][1]; g = lambda x: s0 + (s1 - s0) * max(0., (x - f0) / (f1 - f0))**2
    base = tr.location.copy(); d = Matrix.Rotation(tr.rotation_euler[2], 3, 'Z') @ Vector((0, -1, 0))
    for f in range(int(f0 - pre), int(f1 + post) + 1): s = float(g(f)); tr['dist'] = s; tr.location = base + d * s; tr.keyframe_insert('["dist"]', frame=f); tr.keyframe_insert('location', frame=f)
class Path:
    def __init__(s, pts, up=(0, 0, 1)): s.p = np.asarray(pts, float); s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.p, axis=0), axis=1))]
    def at(s, x):
        if x < 0: return s.p[0] + (s.p[0] - s.p[1]) / s.L[1] * -x
        if x > s.L[-1]: return s.p[-1] + (s.p[-1] - s.p[-2]) / (s.L[-1] - s.L[-2]) * (x - s.L[-1])
        return np.array([np.interp(x, s.L, s.p[:, i]) for i in range(3)])
def _frame(a, b):
    """Vehicle axes from its front pivot a and rear pivot b: -Y points from b to a."""
    y = Vector(b - a).normalized(); x = y.cross(Vector((0, 0, 1))).normalized(); z = x.cross(y); return Matrix((x, y, z)).transposed()
def place(h, path, s, frame=None):
    """Put every vehicle on the track with the engine's root s metres along path (Path or Nx3 points at rail-top height, running in the direction of travel). Bogies follow. frame: also key it."""
    P = path if isinstance(path, Path) else Path(path); tr = h['train']; tr.matrix_world = Matrix(); tr['dist'] = float(s); h.setdefault('_q', {})
    if frame is not None: tr.keyframe_insert('["dist"]', frame=frame)
    for p, r in h['roots'].items():
        c = s - GAP[p]; f, b = PIV[p]; A, B = P.at(c - f), P.at(c - b); R = _frame(A, B); q = R.to_quaternion(); o = h['_q'].get(p)
        if o and o.dot(q) < 0: q.negate()
        h['_q'][p] = q; r.rotation_mode = 'QUATERNION'; r.rotation_quaternion = q; r.location = Vector((A + B) / 2) - R @ Vector((0, (f + b) / 2, 0))
        for g in h['bogies'][p]:
            t = R.inverted() @ Vector(P.at(c - g.location.y + .5) - P.at(c - g.location.y - .5)); g.rotation_euler[2] = math.atan2(t.x, -t.y)
            if frame is not None: g.keyframe_insert('rotation_euler', frame=frame)
        if frame is not None: r.keyframe_insert('location', frame=frame); r.keyframe_insert('rotation_quaternion', frame=frame)
def run(h, path, keys, pre=24, post=6, fn=None):
    """Keyed drive along a path: keys = [(frame, s metres)], or fn(frame) -> s with keys giving only the frame range."""
    P = Path(path); g = fn or ease(keys)
    for f in range(int(keys[0][0] - pre), int(keys[-1][0] + post) + 1): place(h, P, float(g(f)), f)
def cab(parts=None, loc=(0, 0, 0), c=None):
    """Append the cab interior. Returns dict: root (props regulator, brake, door, fire 0..1, pressure 0..1, t seconds, sway), marks, and the objects CAB_WALL_L, CAB_WALL_R, CAB_ROOF, CAB_FRONT, CAB_REAR, CAB_FLOOR, CAB_BACKHEAD, CAB_LANTERN."""
    q = C.load(LIB, ['CAB'], link_=False)[0]; (c or bpy.context.scene.collection).children.link(q); r = _get(q, 'RAIL_CAB'); r.location = loc; h = dict(root=r, coll=q, marks={o.name.split('.')[0]: o for o in q.all_objects if o.name.startswith('MARK_')})
    for o in q.all_objects:
        if o.name.startswith('CAB_') and o.type == 'EMPTY': h[o.name.split('.')[0]] = o
    return h
def show(o, on=True):
    """Hide or show a cab part with everything under it."""
    for x in [o] + list(o.children_recursive): x.hide_render = not on; x.hide_viewport = not on
def clock(h, f0=-24, f1=240, prop='t'):
    """Key the seconds property of a set root linearly: t = frame / 24."""
    r = h['root']; r[prop] = f0 / 24.; r.keyframe_insert(f'["{prop}"]', frame=f0); r[prop] = f1 / 24.; r.keyframe_insert(f'["{prop}"]', frame=f1); linear(r)
def linear(o):
    from bpy_extras import anim_utils
    a = o.animation_data; b = anim_utils.action_get_channelbag_for_slot(a.action, a.action_slot)
    for f in b.fcurves:
        for k in f.keyframe_points: k.interpolation = 'LINEAR'
