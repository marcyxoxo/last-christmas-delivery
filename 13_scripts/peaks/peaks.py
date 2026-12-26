"""PEAKS module for S08, S09, S11, S13. See 15_docs/status_PEAKS.md.
    from peaks import peaks as PK;  h = PK.load();  PK.world()
    P, T = PK.track_points(s [, branch=True]);  PK.follow(empty, keys=[(f, s), ...])"""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from lcd import core as C, mat as M, look as L
from . import kit as K, track as TR
track_points, frame, at, JUNCTION, AVAL, VIA = TR.track_points, TR.frame, TR.at, TR.JUNCTION, TR.AVAL, TR.VIA
FILE = '04_environments/peaks/peaks.blend'
def load(link=True, light=True, skip=()):
    """Bring the mountain world in (linked). skip: sub-collections to hide, e.g. ('PEAKS_SMOKE',). Returns collections and MARK_ empties by name."""
    n = ['PEAKS'] + (['PEAKS_LIGHT'] if light else []); cs = C.load(FILE, n, link_=link); h = dict(zip(n, cs))
    for c in cs: bpy.context.scene.collection.children.link(c)
    def lay(l):
        for k in l.children:
            if k.name in skip: k.exclude = True
            lay(k)
    lay(bpy.context.view_layer.layer_collection)
    for o in cs[0].all_objects:
        if o.name.startswith('MARK_'): h[o.name] = o
    return h
def world(power=.95): return K.sky('PEAKS_sky', power=power)
def matrix(s, branch=False):
    """World matrix for a vehicle standing at distance s that faces -Y at rest (rail top at z 0)."""
    P, T, Lf, U = (v[0] for v in TR.frame(np.atleast_1d(float(s)), branch)); return Matrix(((-Lf[0], -T[0], U[0], P[0]), (-Lf[1], -T[1], U[1], P[1]), (-Lf[2], -T[2], U[2], P[2]), (0, 0, 0, 1)))
def follow(o, keys, branch=False, offset=0., step=1, ease='LINEAR'):
    """Key object o along the line. keys = [(frame, distance), ...]; offset shifts it back along the train (carriage at -9.5 m...). A key on every step frames, linear in between."""
    f = np.array([k[0] for k in keys], float); s = np.array([k[1] for k in keys], float); fs = np.arange(f[0], f[-1] + step, step); o.rotation_mode = 'QUATERNION'
    if len(f) > 2: m = np.gradient(s, f); i = np.clip(np.searchsorted(f, fs, 'right') - 1, 0, len(f) - 2); h = f[i + 1] - f[i]; t = np.clip((fs - f[i]) / h, 0, 1); d = (2 * t**3 - 3 * t**2 + 1) * s[i] + (t**3 - 2 * t**2 + t) * h * m[i] + (3 * t**2 - 2 * t**3) * s[i + 1] + (t**3 - t**2) * h * m[i + 1]
    else: d = np.interp(fs, f, s)
    q0 = None
    for a, b in zip(fs, d):
        l, q, _ = matrix(b + offset, branch).decompose(); q = q if q0 is None or q.dot(q0) >= 0 else -q; q0 = q; o.location = l; o.rotation_quaternion = q; o.keyframe_insert('location', frame=a); o.keyframe_insert('rotation_quaternion', frame=a)
    return dict(frames=fs, dist=d)
def snowfall(cam, n=2600, **k): return K.flakes('PEAKS_snowfall', cam, n=n, **k)
def standin(s, cars=3, branch=False, lit=True):
    """Test train of plain boxes: loco, tender, carriages."""
    mb = K.MB(3); g, r = M.P('paint_green', suffix='si'), M.P('wood', suffix='si'); ir = M.P('iron', suffix='si'); w = K.window_glow('siwin', hz=None, power=8); c = C.coll('STANDIN')
    def car(L_, h, y0, kind):
        mb.X = [(np.eye(3), np.zeros(3), 1.)]; mt = matrix(s - y0 - L_ / 2, branch); mb.push(np.array(mt.to_3x3()), mt.translation); 
        if kind == 'loco': t = np.linspace(-L_ / 2, L_ / 2 - 2.4, 8); mb.tube(np.c_[0 * t, t, 0 * t + 1.75], .72, g, n=18); mb.box((0, L_ / 2 - 1.2, 1.9), (2.2, 2.3, 2.6), g, ch=.06); mb.box((0, 0, .75), (1.7, L_, .5), ir, ch=.05); mb.tube([(0, -L_ / 2 + .9, 2.3), (0, -L_ / 2 + .9, 3.4)], .22, ir, n=12); mb.box((0, -L_ / 2 - .35, .45), (2.2, .5, .8), r, rot=(.4, 0, 0)); [mb.box((q * 1.12, L_ / 2 - 1.2, 2.4), (.03, 1.1, .8), w) for q in (-1, 1)]; mb.raw(K.ico(2)[0] * .16 + [0, -L_ / 2 - .05, 2.1], K.ico(2)[1], w, tint=(8, 7, 5))
        else: mb.box((0, 0, 1.7), (2.2, L_, 2.1), r if kind == 'car' else g, ch=.08); mb.box((0, 0, 2.85), (2.4, L_ + .2, .25), M.P('snow'), ch=.1); mb.box((0, 0, .55), (1.5, L_, .35), ir); [mb.box((q * 1.11, y, 1.95), (.03, .62, .75), w) for q in (-1, 1) for y in np.arange(-L_ / 2 + .9, L_ / 2 - .5, 1.05)] if kind == 'car' else None
        [mb.tube([(q * .6, y, .42), (q * .74, y, .42)], .42, ir, n=16) for q in (-1, 1) for y in np.arange(-L_ / 2 + .8, L_ / 2 - .4, 1.3)]
    car(7.2, 3, 0, 'loco'); y = 7.6; car(3.6, 2, y, 'tender'); y += 4.1
    for i in range(cars): car(8.6, 3, y, 'car'); y += 9.2
    o = mb.out('STANDIN_train', c); m = matrix(s, branch)
    if lit: L.light('SPOT', 'STANDIN_head', m @ Vector((0, -.4, 2.1)), m @ Vector((0, -30, -.5)), 9000, '#ffc98a', .12, angle=38, c=c); L.light('POINT', 'STANDIN_fire', m @ Vector((0, 6.9, 1.6)), power=160, col='#ff7a30', size=.3, c=c)
    return o
CAMS = dict(     # suggested cameras: start (loc, look-at), end, lens, train front distance start / end
    S08=dict(a=((66, -44, 13), (4, 2, 1)), b=((92, -78, 25), (92, 40, -14)), lens=28, train=(4, 64)),
    S09=dict(a=((262, -5.0, .9), (255, 1, 1.0)), b=None, lens=24, train=(262, 292)),
    S11=dict(a=None, b=None, lens=35, train=(385, 420)),
    S13=dict(a=((452, -76, 3), (470, 40, 2)), b=((468, -78, 1), (520, -20, -6)), lens=32, train=(405, 438)))
# ------------------------------------------------------------------ effects
def avalanche(f0=None, t0=0., t1=8., speed=1.):
    """Append the avalanche (above the main line at AVAL). Returns its root; key root['t'] (seconds, 0 = first crack, 2.3 = front reaches the rails, 4.2 = settled; for S11 start at t0=0.4). With f0 given it is keyed from t0 to t1 at 'speed'."""
    c = C.load('04_environments/peaks/avalanche.blend', 'PEAKS_AVALANCHE', link_=False)[0]; s = bpy.context.scene; s.collection.children.link(c); s.cycles.transparent_max_bounces = max(s.cycles.transparent_max_bounces, 24); r = next(o for o in c.all_objects if o.name.startswith('PEAKS_avalanche_root'))
    if f0 is not None:
        for f, t in ((f0, t0), (f0 + (t1 - t0) / speed * s.render.fps, t1)): r['t'] = float(t); r.keyframe_insert('["t"]', frame=f)
        from bpy_extras.anim_utils import action_get_channelbag_for_slot as cb
        for fc in cb(r.animation_data.action, r.animation_data.action_slot).fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    return r
def _loop(name, src, fn, n, life, parent, seed, K_=20, idx=None, scale=1.):
    """Looping spray in a vehicle's own space. fn(a, rnd) -> position, size, fade over age a (0..1)."""
    R = np.random.RandomState(seed); tt = np.arange(2 * K_ + 1) / K_; P = np.zeros((n, len(tt), 3)); S = np.zeros((n, len(tt))); F = np.zeros_like(S); Ro = np.zeros_like(P)
    for i in range(n): a = (tt + R.rand()) % 1.; p, s, f = fn(a, R); P[i], S[i], F[i] = p, s * scale * (f > .01), f; Ro[i] = R.uniform(0, 6, 3) + a[:, None] * R.uniform(-9, 9, 3)
    o, dp = K.baked(name, src, P, Ro, S, F, idx=R.randint(0, 9, n), c=C.coll('PEAKS_FX')); o.parent = parent; d = o.driver_add(dp).driver; d.type = 'SCRIPTED'; d.expression = f'((frame/{bpy.context.scene.render.fps}+77)/{life} % 1.0)*{K_}'; return o
def _spraylib():
    c = bpy.data.collections.get('PEAKS_lib_spray')
    if not c:
        c = bpy.data.collections.new('PEAKS_lib_spray'); m = K.paint('clod', hz=None, base='#dbe5f5', shade='#8ba3d6', light='#ffffff', stroke=9, kind='frost', kbump=1.5, tint_attr=None); [K.rock(f'PEAKS_clod_{i}', 120 + i, m, None, sub=2, cuts=7, c=c) for i in range(4)]; p = bpy.data.collections.new('PEAKS_lib_spraypuff'); [K.puff(f'PEAKS_spraypuff_{i}', 130 + i, K.puff_mat('spray', base='#f4f7ff', shade='#93a8df', soft=.8, dens=.55, power=1.4, emit=.03), sub=3, c=p) for i in range(3)]
    return c, bpy.data.collections['PEAKS_lib_spraypuff']
def plough_spray(parent, at=(0, -4.2, .15), speed=14., width=1.1, amount=1., throw=1.):
    """Snow curling off the plough: clods and powder, in the space of the vehicle 'parent' (which faces -Y). speed = train speed in m/s. Runs by itself."""
    cl, pf = _spraylib(); a0 = np.asarray(at, float)
    def clod(a, R): s = R.choice([-1, 1]); t = a * .95; vx, vz = R.uniform(1.6, 5.) * throw, R.uniform(1.6, 4.4) * throw; h = np.maximum(vz * t - 4.9 * t * t, -.25); p = a0 + np.stack([s * (R.uniform(.35, width) + vx * t), R.uniform(-.2, .3) - 1.4 * t + speed * t * R.uniform(.72, .95), h], 1); return p, np.full(len(a), R.gamma(1.6, .028) + .014), C.smoothstep(0, .04, a) * C.smoothstep(1, .93, a)
    def powder(a, R): s = R.choice([-1, 1]); t = a * 1.5; p = a0 + np.stack([s * (R.uniform(.5, width) + R.uniform(1.2, 3.2) * throw * (1 - np.exp(-2 * t))), -.3 + speed * t * .86, .1 + R.uniform(.5, 1.5) * throw * (1 - np.exp(-2.6 * t)) - .12 * t * t], 1); return p, .18 + R.uniform(.7, 1.5) * a**.7 * throw, C.smoothstep(0, .06, a) * (1 - a)**1.2
    return [_loop('PEAKS_plough_clods', cl, clod, int(420 * amount), .95, parent, 3), _loop('PEAKS_plough_powder', pf, powder, int(110 * amount), 1.5, parent, 4)]
def wheel_spray(parent, ys, x=.66, speed=14., amount=1.):
    """Fine snow lifted by every wheel. ys: wheel contact positions along the vehicle."""
    cl, pf = _spraylib(); ys = list(ys)
    def g(a, R): s = R.choice([-1, 1]); y = ys[R.randint(len(ys))]; t = a * .8; p = np.stack([s * (x + .1 + R.uniform(.1, 1.1) * t), y + speed * t * .8, np.maximum(.03 + R.uniform(.3, 1.6) * t - 1.6 * t * t, .02)], 1); return p, .07 + R.uniform(.2, .55) * a**.8, C.smoothstep(0, .08, a) * (1 - a)**1.3
    return _loop('PEAKS_wheel_powder', pf, g, int(26 * len(ys) * amount), .8, parent, 6)
