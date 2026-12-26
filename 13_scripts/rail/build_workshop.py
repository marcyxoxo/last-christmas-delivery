"""Builds 04_environments/workshop/workshop.blend: WORKSHOP (hall), STATION (platform, track, snow outside), WORKSHOP_LIGHT (moon, haze, shafts).
World: floor z = 0, Pip's bench at the origin, Pip faces -Y. Hall x -22..24, y -30..80. Platform y -30..-82, track centre x = 2.8, rail top z = -.75. The train leaves towards -Y."""
import bpy, math, sys, time, numpy as np
from lcd import core as C, mat as M, look as L
from rail import kit as K, gifts as G, trim as T, flow as F, ws_parts as W
from rail.kit import TR, AL, RX, RY, RZ, pi, tau, drv, box, lathe, tube, sweep, prism, ring, torus, sph, cyl, arc, spline
D = W.D; LIB = W.LIB; SHAFT_CARDS = True; YS = [-25 + 10 * i for i in range(11)]; LEV = (4.2, 8.0, 11.8, 15.6); TX = 2.8; SUN = np.array([math.cos(math.radians(40)), -.22, -math.sin(math.radians(40))])
def materials():
    p = K.paint; D.update(T.mats()); D.update(timber=p('timber', '#6e4527', shade='#2b1a18', light='#c08850', stroke=3.2, rough=.7, kind='wood', kscale=.5, edge=.7), timberd=p('timber_d', '#452a1e', shade='#1a1216', light='#8a5a38', stroke=3.2, rough=.7, kind='wood', kscale=.5, edge=.7), plaster=p('plaster', '#2f4f4e', shade='#142430', light='#6f9484', stroke=1.6, rough=.85, bump=.4, patch='#6b5a42', patch_amt=.3, edge=.3), plasterw=p('plaster_w', '#8a6238', shade='#3e2820', light='#d0a062', stroke=2.2, rough=.8, bump=.35, edge=.3, patch='#4f3a2c', patch_amt=.3), stone=K.mt('stone'), lampwhite=p('lampwhite', '#f3e0b4', stroke=20, rough=.4, emit=.8), plush=p('plush', '#a8703c', shade='#50301e', light='#dba868', stroke=30, kind='felt', rough=.95, sheen=.5), toyy=p('toyy', '#d9a03a', stroke=20, rough=.35, coat=.4), toyt=p('toyt', '#2f8c8c', stroke=20, rough=.35, coat=.4), belt=p('belt', '#3a2a26', shade='#171214', light='#7a5a48', stroke=12, rough=.6, kind='leather', kscale=.5), brick=p('brick', '#6d3524', shade='#241214', light='#c06a3a', stroke=14, rough=.9, kind='rock', kscale=4., bump=.3), paper=p('letter', '#e6d8b4', shade='#8a7250', light='#fff3d6', stroke=24, rough=.75, kind='paper', kscale=2., bump=.1), dial=p('dial', '#e9dcb8', shade='#8a6c48', light='#fff6dc', stroke=30, rough=.5, emit=.22), floor=p('floor', '#7a4c2b', shade='#2c1b19', light='#c68c52', stroke=5, rough=.5, kind='wood', kscale=.7, edge=.6, coat=.12), floor2=p('floor2', '#6a4026', shade='#261818', light='#b57e48', stroke=5, rough=.5, kind='wood', kscale=.7, edge=.6, coat=.12), floor3=p('floor3', '#87592f', shade='#33201b', light='#d09a5c', stroke=5, rough=.5, kind='wood', kscale=.7, edge=.6, coat=.12), moonpane=W.frostpane(), winglow=T.winglow(), ink=p('ink', '#23366e', stroke=40, rough=.5, kind='felt'), knit=p('cosy', '#3f8f86', stroke=40, rough=.9, kind='felt', sheen=.4))
def coll_mesh(o):
    """Take a source object out of the scene but keep its mesh for copies."""
    for c in list(o.users_collection): c.objects.unlink(o)
    return o
def boards(k, x0, x1, y0, y1, w=.42, L0=4.5, z=0., mats=None, seed=0, bevel=.008):
    g = np.random.default_rng(seed); n = int(round((x1 - x0) / w)); w = (x1 - x0) / n; mats = mats or [D['floor'], D['floor2'], D['floor'], D['floor3'], D['floor2']]
    for i in range(n):
        y = y0 - g.uniform(0, L0 * .8)
        while y < y1: a, b = max(y, y0), min(y + L0, y1); y += L0; (k.add(mats[int(g.integers(len(mats)))], box(w - .008, b - a - .008, .06, (x0 + (i + .5) * w, (a + b) / 2, z - .03 - g.uniform(0, .004))), bevel=bevel, seg=1, tv=.22) if b - a > .1 else None)
def belt(name, c, root, P, gifts, w=.66, speed=.55, spacing=.6, legs='floor', col='greend', seed=0, scale=(.85, 1.2), slat=None, leg_step=2.2, z0=0., items=True):
    """Conveyor along P (belt surface heights), with rails, rollers, legs, travelling slats and gifts."""
    k = K.Kit('belt_' + name, c, seed=seed); P = np.asarray(P, float); L0 = K.arclen(P)[-1]; e = P - (0, 0, .03)
    k.add(D['belt'], sweep(e, [(-w / 2, -.02), (w / 2, -.02), (w / 2, .025), (-w / 2, .025)]), smooth=30); k.add(D['woodd'], sweep(e, [(-w / 2 + .06, -.13), (w / 2 - .06, -.13), (w / 2 - .06, -.03), (-w / 2 + .06, -.03)]), smooth=30); t, s, u = K.frames(P, up=(0, 0, 1))
    for q in (-1, 1):
        R = e + s * q * (w / 2 + .03); k.add(D[col], sweep(R, [(-.022, -.10), (.022, -.10), (.022, .075), (-.022, .075)]), bevel=.006, tint=1.); k.add(D['brass'], tube(R + (0, 0, .085), .016, 7), smooth=60); n = int(L0 / .55); A = K.arclen(P); d = (np.arange(n) + .5) * L0 / n; X = np.stack([np.interp(d, A, R[:, i]) for i in range(3)], -1); S = np.stack([np.interp(d, A, s[:, i]) for i in range(3)], -1) * q; K.rivets(k, D['brass'], X + S * .024 - (0, 0, .02), S, .03, n=8)
    if legs:
        n = max(2, int(L0 / leg_step)); A = K.arclen(P)
        for i in range(n):
            d = (i + .5) * L0 / n; p, q = [np.array([np.interp(d, A, V[:, j]) for j in range(3)]) for V in (e, s)]; q[2] = 0; q /= np.linalg.norm(q)
            if legs == 'floor':
                for a in (-1, 1): f = p + q * a * (w / 2 - .02); k.add(D['soot'] if p[2] > 3 else D['woodd'], tube([f - (0, 0, .08), (f[0] + q[0] * a * .08, f[1] + q[1] * a * .08, z0)], .05 if p[2] > 3 else .035, 8)); k.add(D['brass'], lathe([(.09, 0), (.09, .03), (.05, .06)], 10), TR((f[0] + q[0] * a * .08, f[1] + q[1] * a * .08, z0)), smooth=30)
                k.add(D['woodd'], tube([p - q * w * .5 - (0, 0, p[2] * .55), p + q * w * .5 - (0, 0, p[2] * .55)], .022, 6))
            else: [k.add(D['soot'], tube([p + q * a * (w / 2 + .02), p + q * a * (w / 2 + .02) + (0, 0, legs)], .02, 6)) for a in (-1, 1)]
    k.done(); F.flow(name + '_slat', c, root, P + (0, 0, -.004), slat, speed, .30, seed, yaw=0, jitter=0, fade=.05)
    if items: F.flow(name, c, root, P + (0, 0, .004), gifts, speed, spacing, seed + 1, lat=w * .12, scale=scale)
def chute(k, P, w=.5, h=.16, mat='brass', closed=True):
    q = [(-w / 2, h), (-w / 2 * .92, .05), (-w * .34, 0), (w * .34, 0), (w / 2 * .92, .05), (w / 2, h)]; o = [(a * 1.05, b - .02) for a, b in q[::-1]]; k.add(D[mat], sweep(P, q + o), smooth=50); t, s, u = K.frames(np.asarray(P, float), up=(0, 0, 1)); [k.add(D['varnish'], tube(np.asarray(P) + s * a * w / 2 + u * h, .022, 7), smooth=60) for a in (-1, 1)]
# ==================== hall
def hall(c, root):
    g = np.random.default_rng(3); k = K.Kit('floor', c, seed=2); boards(k, -22, 1.35, -30, -3.2, seed=1); boards(k, 1.35, 4.5, -23.4, -3.2, seed=2); boards(k, 4.5, 24, -30, -3.2, seed=3); boards(k, -22, 24, -3.2, 26, seed=4, bevel=0); boards(k, -22, 24, 26, 80, .6, 6., seed=5, bevel=0)
    for a, b, y0, y1 in ((-3.9, -3.3, -29, 60), (6.6, 7.2, -29, 40)): [k.add(D['brass'], box(.05, y1 - y0, .02, (x, (y0 + y1) / 2, .006)), bevel=.004) for x in (a, b)]
    k.add(D['timberd'], box(.3, 6.7, .3, (1.3, -26.7, -.1)), bevel=.03); k.add(D['timberd'], box(.3, 6.7, .3, (4.55, -26.7, -.1)), bevel=.03); k.add(D['timberd'], box(3.5, .3, .3, (2.95, -23.3, -.1)), bevel=.03); k.add(D['stone'], box(3.2, 6.6, .1, (2.9, -26.7, -1.0))); [k.add(D['timberd'], box(.1, 6.6, .9, (x, -26.7, -.5))) for x in (1.36, 4.48)]; k.done()
    tr = coll_mesh(W.truss()); rf = coll_mesh(W.roofbay()); co = coll_mesh(W.column()); wb = coll_mesh(W.wallbay()); gb = [coll_mesh(W.gallerybay(v)) for v in range(3)]; gg_ = [coll_mesh(W.gallerybay(v, 4.0, True)) for v in range(3)]; pg = [coll_mesh(W.pigeon(f'pigeon{i}', 3.0, 4.5, 10, 15, i)) for i in range(3)]
    for i, y in enumerate(YS): C.inst(rf, (1, y, 0), c=c); C.inst(wb, (-22, y, 0), c=c); [C.inst(pg[(i + j) % 3], (-21.4, y + q, 0), (0, 0, pi / 2), c=c) for j, q in enumerate((-3.2, .1, 3.3))]
    for y in range(-30, 81, 10): C.inst(tr, (1, y, 0), c=c)
    for y in range(-20, 81, 10): C.inst(co, (16.3, y, 0), c=c)
    for i, y in enumerate(YS): C.inst(gg_[(i + 1) % 3], (16, y, 0), c=c, sc=(1, 1 if i % 2 else -1, 1))
    for x, y, r in ((21.9, -29.4, pi), (18.6, -29.4, pi), (15.2, -29.4, pi), (-19.4, -29.4, pi), (-16.1, -29.4, pi), (-12.8, -29.4, pi)): C.inst(pg[int(abs(x)) % 3], (x, y, 0), (0, 0, r), c=c)
    for l, z in enumerate(LEV):
        for i, y in enumerate(YS[(0 if l > 0 else 1):]): C.inst(gb[(i * 2 + l) % 3], (16, y, z), c=c, sc=(1, 1 if (i + l) % 2 else -1, 1))
    k = K.Kit('hall_wall', c, seed=9); k.add(D['plasterw'], box(.2, 110, 5, (24.1, 25, 2.1))); k.add(D['timberd'], box(.3, 110, 1.6, (24, 25, 19.8))); k.add(D['plasterw'], box(.2, 110, 20, (24.4, 25, 10)))
    # end wall with the station arch; back wall with three tall windows
    ol = [(-23, 0), (23, 0), (23, 20.2), (0, 28.2), (-23, 20.2)]; E = TR((1, -30, 0)) @ np.array([[-1, 0, 0, 0], [0, 0, 1., 0], [0, 1, 0, 0], [0, 0, 0, 1]]); hole = T.arch(19, 13.5, 28) + (1.5, .001); K.holed(k, D['plaster'], ol, hole, .5, E, .03); T.frame_path(k, D['timberd'], T.arch(19, 13.5, 28) + (1.5, 0), E @ TR((0, 0, .3)), .7, .5, bevel=.05); T.frame_path(k, D['brass'], T.arch(18.2, 13.1, 28) + (1.5, 0), E @ TR((0, 0, .5)), .1, .14, bevel=.02)
    for x in np.linspace(-21, 21, 15): z1 = 20.2 + 8 * (1 - abs(x) / 23) - .3; a = max(0, (9.5**2 - (x - 1.5)**2))**.5; z0 = 4. + a if a > 0 else 0; k.add(D['timber'], box(.35, z1 - z0 - .5, .25, (x, (z1 + z0 + .5) / 2, .33)), E, bevel=.03)
    for z in (15.6, 20.2): k.add(D['timber'], box(44, .4, .3, (0, z, .36)), E, bevel=.04)
    q = E @ TR((1.5, 0, .1)); [k.add(D['timberd'], box(.12, 9.2, .12, (0, 4.6, 0)), q @ TR((0, 4.0, 0)) @ RZ(a), bevel=.015) for a in np.linspace(-pi / 2 + .15, pi / 2 - .15, 11)]; [k.add(D['timberd'], tube(np.c_[arc(r, 0.05, pi - .05, 30, (0, 4.)), np.zeros(30)], .07, 6), q) for r in (6.2, 7.8)]; k.add(D['timberd'], box(18.6, .3, .3, (0, 9.0, 0)), q, bevel=.03); T.wreath(k, E @ TR((1.5, 9.2, .5)), 1.7, D['pine'], D['berry'], 160, .55, 3, .26, tint=None)
    B = TR((1, 80, 0)) @ XZB; 
    for i, x in enumerate((-15.33, 0, 15.33)): h = 15.5 if i != 1 else 17.; K.holed(k, D['plaster'], [(x - 7.67, 0), (x + 7.67, 0), (x + 7.67, 20.2), (x - 7.67, 20.2)], T.arch(6.4, h, 18) + (x, 3.4), .4, B, .03); W.tallwindow(k, B @ TR((x, 3.4, .1)), 6.4, h, 4, 10)
    k.add(D['plaster'], prism([(-23, 20.2), (23, 20.2), (0, 28.2)], .4, -.2), B); [k.add(D['timber'], box(.6, 20, .4, (x, 10, .3)), B, bevel=.04) for x in (-7.67, 7.67)]; k.add(D['timber'], box(46, .5, .4, (0, 20.2, .3)), B, bevel=.04); k.done(); clock(c, root, E @ TR((1.5, 17.9, .7)), 2.3, 'hall'); clock(c, root, B @ TR((0, 22.6, .5)), 2., 'back')
    # hanging lamps down the nave, garlands between columns
    lp = []
    for v, (dr, col) in enumerate(((7.4, 'greend'), (9.6, 'blue'), (11.4, 'greend'))): k = K.Kit(f'navelamp{v}', c, seed=v); W.lamp(k, np.eye(4), dr, .52, col); lp.append(coll_mesh(k.one()))
    for i, y in enumerate(range(-25, 80, 5)):
        for j, x in enumerate((-15.5, -8.5, -2.5, 5.5, 11.)): (C.inst(lp[(i + j) % 3], (x + g.uniform(-.8, .8), y + (j % 2) * 2.5, 20.6), c=c) if (i + j) % 2 == 0 else None)
    k = K.Kit('navegar', c); T.garland(k, D, np.vstack([T.swag((0, -5 + i * 5, 0), (0, i * 5, 0), 1.1, 10)[(0 if i == 0 else 1):] for i in range(2)]), .22, 150, 3, 1.6, 2., bulb_r=.05); G.bow(k, D['velvet'], TR((-.1, 0, -.05)) @ RY(-pi / 2), .8, .3, 2, 2, 1); gr = coll_mesh(k.one())
    for y in YS: C.inst(gr, (15.7, y, 19.2), c=c); C.inst(gr, (-19.4, y, 5.1), c=c)
XZB = np.array([[1, 0, 0, 0], [0, 0, -1., 0], [0, 1, 0, 0], [0, 0, 0, 1]])
def clock(c, root, m, r, name):
    """Big dial without numbers; hands driven by t."""
    from mathutils import Matrix
    k = K.Kit('clock_' + name, c); k.add(D['dial'], cyl(r, .06, 48), m, tint=1.); k.add(D['brass'], lathe([(r * .98, -.1), (r * 1.10, -.06), (r * 1.13, .06), (r * 1.06, .14), (r * .98, .09)], 48, cap=False), m, smooth=50); k.add(D['brass'], torus(r * .62, r * .012, 40, 6), m @ TR((0, 0, .065)), smooth=180)
    for i in range(12): k.add(D['grease'], prism([(r * .70, 0), (r * .80, r * .035), (r * .93, 0), (r * .80, -r * .035)], .02) if i % 3 else prism([(r * .66, 0), (r * .78, r * .07), (r * .95, 0), (r * .78, -r * .07)], .03), m @ TR((0, 0, .06)) @ RZ(i / 12 * tau))
    T.wreath(k, m @ TR((0, 0, .1)), r * 1.2, D['pine'], D['berry'], 130, r * .2, 3, r * .09); k.done()
    for n, l, w, a, z in (('hour', .5, .075, .35, .10), ('minute', .82, .05, .0017 * 6, .13)):
        e = C.empty(f'RAIL_clock_{name}_{n}', (0, 0, 0), c, size=.2); e.matrix_world = Matrix((m @ TR((0, 0, z))).tolist()); k = K.Kit(f'hand_{name}_{n}', c, e); k.add(D['grease'], prism([(-w * r, -.12 * r), (w * r, -.12 * r), (w * r * .6, l * r * .7), (w * r * 1.3, l * r * .78), (0, l * r), (-w * r * 1.3, l * r * .78), (-w * r * .6, l * r * .7)], .03), bevel=.006); o = k.one(); drv(o, 'rotation_euler', ('-.06*d-1.1' if n == 'minute' else '-.005*d-.35'), root, 't', idx=2)
# ==================== machines
def wheel(c, root, pos=(1., 52., 10.2), R=8.4, w=.14):
    x0, y0, z0 = pos; e = C.empty('RAIL_wheel', pos, c, size=2.); drv(e, 'rotation_euler', f'{w}*d', root, 't', idx=1); k = K.Kit('sortwheel', c, e, seed=4); br, F_ = D['brass'], RX(pi / 2)
    for y in (-1.0, 1.0):
        q = TR((0, y, 0)) @ F_; k.add(br, ring(R + .1, R - .42, .16, 96, -.08), q, bevel=.02); k.add(D['copper'], ring(R - .1, R - .3, .2, 96, -.1), q, bevel=.01); k.add(br, ring(5.0, 4.7, .14, 72, -.07), q, bevel=.02); k.add(D['wheel'], ring(1.35, .5, .22, 40, -.11), q, bevel=.03)
        for i in range(16): a = i / 16 * tau; k.add(br if i % 2 else D['copper'], lathe([(.17, 1.2), (.12, 1.4), (.09, 1.7), (.15, 2.6), (.10, 3.2), (.10, 4.4), (.17, 4.65), (.17, 5.05), (.09, 5.3), (.13, 6.4), (.08, 7.4), (.16, 7.9), (.16, 8.05)], 10), q @ RZ(a) @ RY(pi / 2), smooth=50)
        a = np.arange(64) / 64 * tau; K.rivets(k, br, np.c_[(R - .16) * np.cos(a), (R - .16) * np.sin(a), np.full(64, .08 if y < 0 else -.08)], (0, 0, 1 if y < 0 else -1), .07, q)
        for i in range(48): a = (i + .5) / 48 * tau; k.add(D['copper'], torus(.17, .02, 12, 5), q @ RZ(a) @ TR((4.45, 0, 0)), smooth=180)
        s = np.array([((3.6 if i % 2 == 0 else 1.5) * math.cos(i * pi / 8), (3.6 if i % 2 == 0 else 1.5) * math.sin(i * pi / 8)) for i in range(16)]); k.add(D['gold'], prism(s, .08, -.04), q @ TR((0, 0, .12 if y < 0 else -.12)), bevel=.015)
    for i in range(140): k.add(br, box(.16, .5, .2, (R + .17, 0, 0), top=(1, 1)), TR((0, 1.0, 0)) @ RY(i / 140 * tau), bevel=.015)
    k.add(D['steel'], cyl(.3, 5., 24, z0=-2.5), F_, bevel=.02); [k.add(br, tube([(R * .985 * math.sin(i / 16 * tau), -1.05, R * .985 * math.cos(i / 16 * tau)), (R * .985 * math.sin(i / 16 * tau), 1.05, R * .985 * math.cos(i / 16 * tau))], .06, 8)) for i in range(16)]; k.done(); bk = []
    for v in range(3):
        k = K.Kit(f'bucket{v}', c, seed=v); p = np.vstack([arc(.95, pi, tau, 14, (0, -1.0)), [(.95, -.72), (-.95, -.72)]]); k.add(D[('greend', 'blue', 'wheel')[v]], prism(p, 1.5, -.75), F_, bevel=.02, tint=1.); [k.add(br, sweep(np.c_[p[:14, 0] * 1.02, np.full(14, y), (p[:14, 1] + 1.) * 1.02 - 1.], [(-.05, -.02), (.05, -.02), (.05, .02), (-.05, .02)], up=(0, 1, 0)), smooth=40) for y in (-.72, 0, .72)]; k.add(br, box(2., 1.6, .06, (0, 0, -.72)), bevel=.01); [k.add(br, tube([(a * .93, y, -.72), (0, y, 0)], .035, 7)) for a in (-1, 1) for y in (-.72, .72)]; k.add(br, sph(.1, 10, 7), smooth=180); W.heap(k, .9, 26, TR((0, 0, -.76)), v + 3, 1.25, lambda x, y: abs(y) < .62); T.lantern(k, D, TR((0, -.80, -.74)), .3); bk.append(coll_mesh(k.one()))
    for i in range(16): a = i / 16 * tau; o = C.inst(bk[i % 3], (x0, y0, z0), c=c, name=f'RAIL_bucket_{i}'); drv(o, 'location', f'{x0}+{R * .985:.3f}*sin({w}*d+{a:.4f})', root, 't', idx=0); drv(o, 'location', f'{z0}+{R * .985:.3f}*cos({w}*d+{a:.4f})', root, 't', idx=2); drv(o, 'rotation_euler', f'.05*sin(1.4*d+{i * 1.7:.1f})', root, 't', idx=1)
    k = K.Kit('wheelframe', c, seed=5)
    for y in (-2.0, 2.0):
        for s in (-1, 1): k.add(D['timber'], box(.7, .5, 12.2, (0, 0, 6.1), top=(.7, 1)), AL((x0 + s * 6.4, y0 + y, 0), (x0 + s * .3, y0 + y, z0 + .4), (0, 1, 0)), bevel=.04); k.add(D['soot'], box(1.2, .8, .5, (x0 + s * 6.4, y0 + y, .25)), bevel=.04)
        k.add(D['timberd'], box(7.0, .4, .5, (x0, y0 + y, 4.3)), bevel=.04); k.add(br, lathe([(.95, -.12), (1.0, 0), (.9, .16), (.5, .3), (.35, .5), (0, .55)], 28), TR((x0, y0 + y * 1.08, z0)) @ RX(pi / 2 if y < 0 else -pi / 2), smooth=50); T.wreath(k, TR((x0, y0 + y * 1.2, 4.3)) @ RX(pi / 2 if y < 0 else -pi / 2), .9, D['pine'], D['berry'], 90, .4, 2, .2)
    k.done(); r2 = 1.5; ang = math.radians(38); gear(c, root, 'big', (x0 + (R + r2 + .2) * math.sin(ang), y0 + 1.0, z0 - (R + r2 + .2) * math.cos(ang)), r2, 25, -w * (R + .2) / r2, .5); gear(c, root, 'mid', (x0 + (R + r2 + .2) * math.sin(ang) + 2.55, y0 + 1.0, 2.5), .95, 16, w * (R + .2) / .95, .4, 'copper')
def gear(c, root, name, pos, r, n, w, th=.3, mat='brass'):
    k = K.Kit('gear_' + name, c, None, pos); q = RX(pi / 2); k.add(D[mat], prism(K.gear(n, r - .02, r + r * .13 + .05), th, -th / 2), q, bevel=.012); k.add(D['wheel'], ring(r * .78, r * .25, th * 1.15, 32, -th * .575), q, bevel=.02); k.add(D['steel'], cyl(r * .2, th * 2.4, 16, z0=-th * 1.2), q, bevel=.01); [k.add(D[mat], cyl(r * .11, th * 1.4, 12, z0=-th * .7), q @ RZ(i / 6 * tau) @ TR((r * .52, 0, 0)), bevel=.01) for i in range(6)]; o = k.one(); drv(o, 'rotation_euler', f'{w:.4f}*d', root, 't', idx=1); return o
def machines(c, root, gifts, slat):
    b = lambda n, P, **k: belt(n, c, root, P, gifts, slat=slat, **k); hx, hy, hr = 10.4, 21., 3.0; a = np.linspace(-.3, 3.35 * tau, 150)
    helix = np.vstack([[(16.2, hy - .9, 12.35), (14.6, hy - .92, 12.3)], np.c_[hx + hr * np.cos(a), hy + hr * np.sin(a), 12.2 - 11.35 * (a + .3) / (a[-1] + .3)], [(hx - 4.4, hy + 5.4 - .0, .82), (hx - 7.5, hy + 5.6, .8)]]); 
    helix = helix[:-2]; en = helix[-1]; d = helix[-1] - helix[-2]; d /= np.linalg.norm(d); helix = np.vstack([helix, spline([en, en + d * 1.5, en + d * 3 + (-.6, 0, -.02), en + d * 5 + (-2.4, 0, -.03)], 14)[1:]]); b('helix', helix, speed=.9, spacing=.75, legs=None, col='blue', seed=1)
    k = K.Kit('helixcore', c); k.add(D['copper'], lathe([(1.1, 0), (1.1, .4), (.55, .7), (.5, 12.6), (.8, 13.0), (.8, 13.3), (.3, 14.), (0, 14.1)], 32), TR((hx, hy, 0)), smooth=50); [k.add(D['brass'], lathe([(.52, z - .08), (.60, z), (.52, z + .08)], 32, cap=False), TR((hx, hy, 0)), smooth=60) for z in np.arange(1.2, 12.6, 1.2)]
    for i in range(6): t_ = i / 6 * tau; k.add(D['soot'], tube([(hx + 3.45 * math.cos(t_), hy + 3.45 * math.sin(t_), 0), (hx + 3.45 * math.cos(t_), hy + 3.45 * math.sin(t_), 13.)], .07, 8)); T.lantern(k, D, TR((hx + 3.45 * math.cos(t_), hy + 3.45 * math.sin(t_), 13.3)), .5, hang=False)
    for i, u in enumerate(range(6, 146, 6)): p = helix[u]; k.add(D['brass'], tube([(hx, hy, p[2] - .12), (p[0], p[1], p[2] - .12)], .03, 6))
    k.add(D['brass'], torus(3.45, .07, 40, 8), TR((hx, hy, 13.)), smooth=180); T.garland(k, D, np.c_[hx + 3.5 * np.cos(np.linspace(0, tau, 40)), hy + 3.5 * np.sin(np.linspace(0, tau, 40)), 12.9 - .3 * np.abs(np.sin(np.linspace(0, tau, 40) * 3))], .2, 150, 5, 1.6, 2., bulb_r=.05); k.done()
    b('main', spline([(-4., 46, .8), (-10, 40, .8), (-12.5, 31, .8), (-8, 22, .78), (-9.5, 12, .72), (-5.2, 4.8, .68), (-2.3, 1.5, .64), (-2.0, -.6, .64), (-4.4, -2.6, .66), (-8.5, -3., .7), (-13, -5, .75)], 130), speed=.6, spacing=.55, seed=2, col='greend'); b('high', spline([(16, 6, 12.6), (12, 1, 12.9), (6, -8, 13.2), (-3, -14.5, 13.5), (-11, -16.5, 13.5), (-19, -15.5, 13.2)], 90), speed=.8, spacing=.62, legs=5.5, seed=3, col='greend', w=.8, scale=(1.05, 1.5), leg_step=6.5)
    b('mid', spline([(16, 44, 8.5), (11, 40, 8.2), (3, 35, 7.4), (-6, 28, 6.8), (-14, 20, 6.2), (-19.4, 14, 6.0)], 90), speed=.75, spacing=.6, seed=4, col='blue', leg_step=7., w=.75, scale=(1., 1.4)); b('right', spline([(9, 44, .8), (12.6, 36, .8), (13.5, 28, .8), (14, 14, .8), (11, 6, .8), (8.2, -1, .8), (9.5, -10, .8), (13, -16, .8)], 110), speed=.5, spacing=.58, seed=5, col='wheel'); b('left', spline([(-13, 74, .9), (-16, 62, .9), (-15.5, 48, .9), (-17, 36, .9), (-16.4, 18, .9)], 80), speed=.55, spacing=.6, seed=6, col='blue')
    # slides from the galleries
    k = K.Kit('slides', c)
    for i, (y, z, y2) in enumerate(((-8, 8.1, -2), (33, 11.9, 26), (58, 8.1, 50), (3, 4.3, 8))):
        P = spline([(15.9, y, z + .05), (14.6, y, z - .2), (12.4 - i % 2, (y + y2) / 2, z * .55), (10.6, y2, 1.3), (9.6, y2 + (.6 if y2 > y else -.6), 1.0)], 50); chute(k, P, .7, .2, ('brass', 'copper')[i % 2]); F.flow(f'slide{i}', c, root, P + (0, 0, .03), gifts, 2.4, 2.6, 20 + i, fade=.5); [k.add(D['soot'], tube([(P[j][0], P[j][1], P[j][2] - .03), (P[j][0], P[j][1], 0)], .05, 7)) for j in (14, 28, 42)]; k.add(D['woodd'], box(1.6, 1.4, .5, (9.0, P[-1][1], .25)), bevel=.02); W.heap(k, .8, 20, TR((9.0, P[-1][1], .5)), i + 60, 1.1)
    k.done()
    # lift shafts at the gallery front with travelling platforms, plus two cages
    pc = C.coll('RAIL_LIFTS')
    for v in range(3): k = K.Kit(f'liftplat{v}', pc, seed=v); k.add(D['varnish'], box(1.3, 1.1, .07, (0, 0, 0)), bevel=.012); [k.add(D['brass'], tube([(a * .6, b_ * .5, 0), (a * .6, b_ * .5, .5)], .02, 6)) for a in (-1, 1) for b_ in (-1, 1)]; k.add(D['brass'], torus(.62, .02, 4, 6), TR((0, 0, .5))); W.heap(k, .5, 9 + v, TR((0, 0, .035)), v + 90); k.one()
    k = K.Kit('liftshaft', c)
    for y in (-13.5, 12.5, 41.):
        P = np.vstack([[(14.6, y, z) for z in np.linspace(.3, 17.6, 20)], [(14.1, y, 18.2), (13.5, y, 18.2)], [(13., y, z) for z in np.linspace(17.6, .3, 20)], [(13.5, y, -.3), (14.1, y, -.3)]]); F.flow(f'lift{y:.0f}', c, root, K.resample(np.vstack([P, P[:1]]), 160)[:-1], pc, .8, 2.3, 7, closed=True, yaw=0, tilt=0, jitter=0, scale=(1, 1)); 
        for x in (12.2, 13.8, 15.4): [k.add(D['soot'], box(.12, .12, 19, (x, y + q, 9.5)), bevel=.015) for q in (-.7, .7)]
        for z in np.arange(1.9, 19, 1.9): [k.add(D['brass'], box(3.3, .04, .08, (13.8, y + q, z)), bevel=.008) for q in (-.7, .7)]
        [k.add(D['brass'], ring(.55, .4, .12, 24, -.06), TR((13.8, y + q, 18.4)) @ RX(pi / 2), bevel=.01) for q in (-.62, .62)]; T.lantern(k, D, TR((12.2, y - .8, 3.2)), .34)
    k.done(); bpy.context.scene.collection.children.unlink(pc)
def crane(c, root):
    """Gantry on rails at z=17: rolls along y, trolley along x, net of parcels swinging."""
    k = K.Kit('cranerail', c); [k.add(D['soot'], box(.3, 108, .4, (x, 25, 16.75)), bevel=.03) for x in (-17.6, 15.2)]; k.done(); e = C.empty('RAIL_crane', (0, 14, 17.3), c, size=1.); drv(e, 'location', '14+7*sin(.16*d+2.6)', root, 't', idx=1); k = K.Kit('crane', c, e)
    for y in (-.7, .7): k.add(D['blue'], box(33., .22, .5, (-1.2, y, .1)), bevel=.03, tint=1.); [k.add(D['soot'], box(.10, .24, .62, (-1.2 + x, y, .1)), bevel=.01) for x in np.linspace(-16, 16, 23)]; k.add(D['brass'], tube([(-17.6, y, .42), (15.2, y, .42)], .05, 8))
    for x in (-17.6, 15.2): k.add(D['soot'], box(.7, 2.4, .5, (x, 0, -.1)), bevel=.03); [k.add(D['brass'], cyl(.24, .16, 20, z0=-.08), TR((x, y, -.22)) @ RY(pi / 2), bevel=.01) for y in (-.9, .9)]
    k.add(D['varnish'], box(1.5, 1.5, 1.6, (12.6, 1.6, -.6)), bevel=.03); k.add(D['winglow'], box(1.1, 1.52, .6, (12.6, 1.6, -.4))); k.done(); t = C.empty('RAIL_trolley', (-3, 0, .3), c, e, .5); drv(t, 'location', '-3+3.5*sin(.21*d+.4)', root, 't', idx=0); k = K.Kit('trolley', c, t); k.add(D['brass'], box(1.6, 1.9, .35, (0, 0, .2)), bevel=.03); k.add(D['copper'], cyl(.35, 1.1, 24, z0=-.55), TR((0, 0, .55)) @ RX(pi / 2), bevel=.02); k.done()
    s = C.empty('RAIL_net', (0, 0, 0), c, t, .5); drv(s, 'rotation_euler', '.045*sin(1.05*d)', root, 't', idx=1); drv(s, 'rotation_euler', '.03*sin(.9*d+1)', root, 't', idx=0); k = K.Kit('net', c, s, seed=3); H = 6.2; [k.add(D['rope'], tube([(a, b, 0), (0, 0, -H + 1.6)], .025, 6)) for a in (-.3, .3) for b in (-.3, .3)]; k.add(D['brass'], lathe([(.05, -.2), (.16, -.1), (.16, .1), (.05, .2)], 14), TR((0, 0, -H + 1.6)), smooth=50); W.heap(k, 1.25, 70, TR((0, 0, -H - 1.5)), 5, 1.25)
    prof = np.array([(.05, 1.5), (.35, 1.2), (.9, .55), (1.3, -.2), (1.4, -.8), (1.2, -1.35), (.75, -1.65), (0.02, -1.72)]); pr = spline(np.c_[prof, 0 * prof[:, 0]], 26)[:, :2]
    for q in (1, -1):
        for i in range(14): a = i / 14 * tau + q * np.linspace(0, 1.6, 26); k.add(D['rope'], tube(np.c_[pr[:, 0] * np.cos(a), pr[:, 0] * np.sin(a), pr[:, 1] - H], .020, 5), smooth=180)
    k.done()
def dressing(c, root):
    """Wrapping stations, shelves, carts, piles, scraps across the hall floor."""
    tb = []
    for v in range(4): k = K.Kit(f'wrapstation{v}', c, seed=v); W.table(k, np.eye(4), v, v * 7 + 1); tb.append(coll_mesh(k.one()))
    for i, (x, y, r) in enumerate([(-15.5, -10, 1.6), (-15.5, -14.5, 1.6), (-12.5, -12.3, 1.5), (-15.6, 2.5, 1.7), (-15.5, 7, 1.5), (-5.6, 9.5, .3), (-3., 12.5, .1), (1.6, 11., -.2), (4.6, 14.3, .2), (-1.5, 19, 0), (3.2, 22, .3), (-5., 27.5, .2), (.2, 30, -.2), (5.4, 33, .1), (6.4, -6.5, 1.6), (6.3, -12., 1.5), (6.4, -17.5, 1.7), (11.4, -7, 1.5), (-15., -19.5, 1.6), (-11, 48, .2), (-7, 57, .4), (10, 50, -.2), (12.4, 60, 1.4), (-16.5, 25, 1.5), (-1., 40, 0), (6, 66, .3), (-6, 68, .1), (5.2, 6.4, .4)]): C.inst(tb[i % 4], (x, y, 0), (0, 0, r), c=c, name=f'RAIL_station_{i:02d}')
    hp = []
    for v in range(5): k = K.Kit(f'heap{v}', c, seed=v); W.heap(k, (1.3, .8, 1.7, 1.0, .6)[v], (44, 20, 80, 28, 12)[v], None, v * 3 + 2, (1.2, 1., 1.35, 1.1, .9)[v]); hp.append(coll_mesh(k.one()))
    for i, (x, y, v) in enumerate([(3.4, 3.4, 1), (4.8, .2, 0), (-3.7, 3.8, 4), (7.2, 9., 0), (-7.4, 7.5, 1), (-18, -7, 0), (-18.2, 11.5, 2), (-18, 21, 0), (-18.3, 33, 2), (-18, 45, 0), (-17.6, 57, 2), (14., -4, 0), (14.4, 9.5, 1), (14.2, 32, 0), (14.4, 50, 2), (14, 63, 0), (3., 16.5, 1), (-9.5, 16, 0), (-3, 24, 1), (8., 30, 0), (-7, 34, 3), (4, 44, 3), (-6.5, 45, 2), (8.5, 46, 3), (-2, 62, 2), (9.5, 70, 2), (-11, 65, 0), (2.5, 72, 0), (14.2, -20, 2), (-18.5, -24, 2), (-9.5, -8.5, 1), (10.5, -22, 0), (7.6, -27, 3), (-12.5, -27, 0), (12.2, 2.2, 3), (-12, 2, 3), (0, 26, 4), (-13, 14, 3)]): C.inst(hp[v], (x, y, 0), (0, 0, i * 1.3), c=c, name=f'RAIL_heap_{i:02d}')
    gg = np.random.default_rng(77); n_ = 0; taken = []
    for _ in range(4000):
        x, y = gg.uniform(-20, 15), gg.uniform(-28, 77)
        if (-6.2 < x < 2.6 and y < 1.5) or (-3 < x < 3 and y < 4.5) or (1 < x < 5 and y < -21) or math.hypot(x - 10.4, y - 21) < 4.6 or (abs(x - 1) < 8.6 and abs(y - 52) < 2.6): continue
        if any((x - a)**2 + (y - b)**2 < 2.5**2 for a, b in taken): continue
        taken.append((x, y)); v = int(gg.integers(7)); n_ += 1
        if v < 5: C.inst(hp[v], (x, y, 0), (0, 0, gg.uniform(0, 6)), float(gg.uniform(.8, 1.15)), c, f'RAIL_heapx_{n_:03d}')
        else: C.inst(tb[int(gg.integers(4))], (x, y, 0), (0, 0, gg.uniform(-.3, .3) + pi * (v == 6)), c=c, name=f'RAIL_stationx_{n_:03d}')
        if n_ > 150: break
    for i, y in enumerate(np.arange(-20.5, -4.5, 2.1)): C.inst(tb[i % 4], (4.4 + .5 * (i % 3), y, 0), (0, 0, pi / 2 + gg.uniform(-.2, .2)), c=c, name=f'RAIL_stationr_{i}'); C.inst(hp[(4, 1, 3)[i % 3]], (3.2 + .25 * (i % 2), y + 1.05, 0), (0, 0, i * 2.), .8, c, f'RAIL_heapr_{i}'); C.inst(hp[(0, 1)[i % 2]], (9.6 + (i % 2), y + .6, 0), (0, 0, i * 1.1), c=c, name=f'RAIL_heaps_{i}')
    cr = []
    for v in range(3): k = K.Kit(f'cart{v}', c, seed=v); W.cart(k, np.eye(4), v, 1 if v != 1 else 0); cr.append(coll_mesh(k.one()))
    for i, (x, y, r) in enumerate([(-7., -14.5, 1.3), (-6.4, -21, 1.7), (3.4, -10.5, 1.5), (5.4, -21.6, .4), (-5.8, 16, .7), (6.6, 18, 1.2), (.6, 34.5, .2), (-10.5, 23.5, 1.), (7., 38, 1.4), (-13.4, 52, .3), (3, 58, 1.8), (-8.5, -25.5, .2), (12.5, -12.5, 1.6)]): C.inst(cr[i % 3], (x, y, 0), (0, 0, r), c=c, name=f'RAIL_cart_{i:02d}')
    k = K.Kit('dress', c, seed=12); g = np.random.default_rng(12); W.spools(k, TR((-10.6, -16.8, 0), (0, 0, .3)), 7, 1); W.spools(k, TR((8.6, 12.4, 0), (0, 0, 2.6)), 6, 2); W.spools(k, TR((-12, 8.6, 0), (0, 0, 1.2)), 6, 3); W.toyshelf(k, TR((8.2, -4.4, 0), (0, 0, 1.5 * pi)), 3., 2.4, seed=4); W.toyshelf(k, TR((8.2, -14.6, 0), (0, 0, -pi / 2)), 3., 2.4, seed=7); W.toyshelf(k, TR((-8.8, 9.6, 0), (0, 0, 2.4)), 2.6, 2.4, seed=9)
    for i in range(5): W.ladder(k, TR((-20.9 if i < 3 else 15.6, (-13, 8.5, 28, 5, 24)[i], 0), (0, (.22 if i < 3 else -.22) * -1, pi / 2)), 4.2)
    for i in range(9): x, y = [(-8.6, -18.), (-9.2, -18.5), (-8.9, -17.4), (4.3, -14.8), (4.8, -15.3), (-6.9, 1.8), (-7.5, 1.4), (6.9, 1.6), (11., 13.)][i]; G.sack(k, TR((x, y, 0), (0, 0, i)), .75, i)
    pp = G.papers(); rb = [G.ribbon(q) for q in ('green', 'teal', 'cream', 'plum', 'copper', 'navy', 'pink')]      # scraps underfoot
    for i in range(240): x, y = g.uniform(-15, 13), g.uniform(-22, 34); s = g.uniform(.05, .16); k.add(pp[int(g.integers(18))] if i % 3 else rb[int(g.integers(7))], K.surf(lambda u, v: np.c_[(u - .5) * s * (1 if i % 3 else 3), (v - .5) * s * (1 if i % 3 else .25), .004 + .03 * s / .1 * np.abs(u - .5)**1.5 + .012 * np.sin(v * 4 + i) * (u > .5)], 5, 4), TR((x, y, .004), (0, 0, g.uniform(0, 6.3))), smooth=180, tint=1.) if not (-1.5 < x < 1.6 and y < -.5) else None
    k.done()
# ==================== Pip's corner
def bench(c, root, gifts):
    k = K.Kit('pipbench', c, seed=31); g = np.random.default_rng(31); wd = D['wood']; m = np.eye(4)
    for i in range(5): k.add((wd, D['woodp'], wd, D['varnish'], wd)[i], box(1.72, .148, .05, (0, -.32 + i * .15, .595)), bevel=.010, tv=.2, seg=3)
    for a in (-.76, .76): [k.add(D['woodd'], box(.09, .09, .57, (a, b, .285)), bevel=.014) for b in (-.32, .27)]; k.add(D['woodd'], box(.06, .56, .07, (a, -.02, .16)), bevel=.01)
    k.add(D['woodd'], box(1.6, .04, .13, (0, -.35, .51)), bevel=.01); k.add(D['woodd'], box(1.5, .4, .035, (0, -.08, .19)), bevel=.008)
    for i in range(3): x = .52; z = .50 - i * .125; k.add(D['varnish'], box(.40, .04, .11, (x, .30, z)), bevel=.008); k.add(D['brass'], sph(.018, 10, 7), TR((x, .335, z)), smooth=180); 
    k.add(D['woodd'], box(.44, .56, .40, (.52, -.01, .375)), bevel=.008)
    for i in range(3): W.roll(k, TR((-.35, -.18 + i * .13, .27)), .7, .055, G.papers()[(3, 9, 13)[i]])
    # low back shelf at the sides only: the middle stays open for the look towards the chute
    for s in (-1, 1): k.add(wd, box(.46, .16, .03, (s * .60, -.31, .80)), bevel=.007); [k.add(D['woodd'], box(.03, .15, .17, (s * .60 + a, -.31, .71)), bevel=.006) for a in (-.2, .2)]
    # ink pad, tags, mug, tins, biscuit, twine, plant, picture, lamp
    k.add(D['soot'], K.box(.15, .10, .022, (.20, .10, .631)), bevel=.004); k.add(D['ink'], box(.128, .08, .008, (.20, .10, .642)), bevel=.003); k.add(D['brass'], box(.15, .10, .006, (.20, .035, .665)), TR(), bevel=.003)
    for i in range(26): G.tag(k, TR((-.30 + g.uniform(-.004, .004), .02 + g.uniform(-.004, .004), .621 + i * .0028), (0, 0, g.uniform(-.1, .1))), .055)
    for i in range(11): G.tag(k, TR((g.uniform(-.62, .10), g.uniform(-.24, .20), .6215 + i * .0006), (0, 0, g.uniform(0, 6))), .055)
    mug(k, TR((.40, -.12, .62))); k.add(D['toyt'], cyl(.036, .10, 16), TR((-.52, -.30, .815)), bevel=.004); [k.add((D['toyy'], D['red'], D['green'], D['wood'])[i % 4], cyl(.006, .17, 6), TR((-.52 + g.uniform(-.018, .018), -.30 + g.uniform(-.018, .018), .83), (g.uniform(-.2, .2), g.uniform(-.2, .2), 0))) for i in range(7)]
    k.add(D['rope'], lathe([(.02, 0), (.045, .012), (.05, .04), (.045, .07), (.02, .08)], 18), TR((-.68, -.30, .815)), smooth=60); k.add(D['wood'], lathe([(.05, 0), (.052, .006), (.05, .014), (0, .016)], 20), TR((.53, -.14, .62)), smooth=50); k.add(D['copper'], lathe([(.03, 0), (.045, .07), (.048, .075), (.04, .07), (0, .06)], 16), TR((.70, -.30, .815)), smooth=50); T.needles(k, D['pine'], spline([(.70, -.30, .86), (.705, -.30, .95), (.69, -.31, 1.04)], 8), .05, 900, 3, w=.003)
    k.add(D['gold'], box(.13, .014, .16, (0, 0, .08)), TR((.52, -.33, .815), (-.18, 0, .15)), bevel=.004); k.add(D['snowpic'], box(.10, .016, .13, (0, .001, .08)), TR((.52, -.33, .815), (-.18, 0, .15)), bevel=.002)
    L0 = TR((-.72, .06, .62)); k.add(D['brass'], lathe([(.07, 0), (.07, .012), (.02, .03), (.012, .05), (.012, .30)], 20), L0, smooth=50); k.add(D['brass'], tube(spline([(0, 0, .28), (.01, -.02, .36), (.08, -.05, .42), (.16, -.06, .40)], 16), .009, 8), L0, smooth=180); q = L0 @ TR((.17, -.06, .375), (0, .25, 0)); k.add(D['green'], lathe([(.085, -.03), (.078, .005), (.045, .04), (.02, .055)], 22, cap=False), q, smooth=60); k.add(D['lampwhite'], lathe([(.02, .05), (.043, .036), (.074, .003), (.08, -.026)], 22, cap=False), q, smooth=60); k.add(D['lampglow'], sph(.022, 10, 8), q @ TR((0, 0, -.004)), smooth=180)
    # peg line of finished tags, hook with satchel, crate to stand on, basket of tagged parcels
    for s in (-1, 1): k.add(D['varnish'], box(.035, .035, .62, (s * .83, -.38, .92)), bevel=.006)
    P = T.swag((-.83, -.38, 1.22), (.83, -.38, 1.22), .09, 24); k.add(D['rope'], tube(P, .004, 5), smooth=180)
    for i in range(3, 21): (G.tag(k, TR((*(P[i] - (0, 0, .001)),)) @ TR(rot=(pi / 2, pi, g.uniform(-.1, .1))), .05) if i not in (8, 9, 10, 11, 12, 13, 14, 15) else None)
    k.add(D['leather'], box(.26, .10, .22, (0, 0, .11)), TR((.93, .02, .18), (0, .05, 0)), bevel=.03, seg=3); k.add(D['leatherd'], tube(spline([(.93, -.10, .36), (.90, -.06, .58), (.90, .10, .58), (.93, .14, .36)], 14), .010, 6), smooth=180); k.add(D['brass'], tube([(.86, .02, .56), (.93, .02, .56), (.94, .02, .60)], .008, 6))
    for i in range(5): k.add(D['woodp'], box(.11, .46, .025, (-.26 + i * .125, .62, .065)), bevel=.006, tv=.2)
    [k.add(D['woodd'], box(.60, .05, .05, (0, .62 + q, .028)), bevel=.006) for q in (-.17, .17)]; k.done()
    k = K.Kit('pipnear', c, seed=32); W.heap(k, .42, 9, TR((-1.25, .15, 0)), 71, .95); k.add(D['wicker'], lathe([(.24, 0), (.31, .30), (.33, .34), (.29, .34), (.22, .02), (0, .02)], 26, cap=False), TR((1.25, .38, 0)), smooth=50); W.heap(k, .30, 7, TR((1.25, .38, .14)), 74, .8); [k.add(D['wicker'], torus(.245 + .08 * j / 5 + .008, .012, 28, 6), TR((1.25, .38, .03 + j * .062)), smooth=180) for j in range(6)]; W.stool(k, TR((.62, .98, 0)), .36); k.add(D['knit'], sph(1., 16, 8, (.13, .13, .025)), TR((.62, .98, .37)), smooth=180); k.done()
    s = K.Kit('stamp', c, None, (.22, .10, .647)); s.add(D['wood'], lathe([(.012, .025), (.018, .045), (.013, .065), (.026, .09), (.03, .11), (.022, .13), (0, .136)], 18), smooth=60); s.add(D['brass'], box(.055, .055, .022, (0, 0, .015)), bevel=.004); s.add(D['ink'], box(.05, .05, .006, (0, 0, .002)), bevel=.001); o = s.one(); o.name = 'RAIL_STAMP'; t = K.Kit('tag', c, None, (-.05, .10, .624)); G.tag(t, TR((0, -.04, 0)), .06); o = t.one(); o.name = 'RAIL_TAG'
    # stopped side chute with its hopper
    k = K.Kit('sidechute', c, seed=33); P = spline([(3.9, -1.5, 2.30), (3.1, -2.15, 1.80), (2.0, -2.72, 1.12), (1.25, -2.95, .75), (.80, -2.98, .625)], 44); chute(k, P, .46, .15, 'brass'); k.add(D['brass'], box(.78, .52, .02, (.42, -2.98, .592)), bevel=.006); [k.add(D['varnish'], tube(spline([(.80, -2.98 + q * .235, .775), (.68, -2.98 + q * .25, .66), (.50, -2.98 + q * .255, .618), (.06, -2.98 + q * .255, .612)], 18), .014, 7), smooth=60) for q in (-1, 1)]; k.add(D['brass'], box(.022, .52, .045, (.04, -2.98, .612)), bevel=.006); [k.add(D['varnish'], cyl(.014, .48, 8, z0=-.24), TR((x, -2.98, .603)) @ RX(pi / 2)) for x in (.70, .62)]; [k.add(D['soot'], tube([(x, y, z), (x, y + .02, 0)], .028, 8)) for x, y, z in ((.30, -3.17, .58), (.30, -2.79, .58), (2.0, -2.95, 1.05), (2.05, -2.48, 1.10))]; k.add(D['soot'], tube([(.30, -3.17, .25), (.30, -2.79, .25)], .018, 6)); k.add(D['wheel'], torus(.13, .016, 24, 7), TR((1.0, -3.26, .70)) @ RX(pi / 2), smooth=180); [k.add(D['wheel'], tube([(1.0, -3.26, .70), (1.0 + .13 * math.cos(a), -3.26, .70 + .13 * math.sin(a))], .010, 6)) for a in np.arange(5) / 5 * tau]; k.add(D['brass'], cyl(.02, .1, 10), TR((1.0, -3.18, .70)) @ RX(pi / 2)); k.add(D['copper'], lathe([(.5, 1.95), (.62, 2.2), (.62, 3.0), (.35, 3.4), (.2, 3.5), (.2, 5.2)], 30, cap=False), TR((4.3, -1.15, 0)), smooth=50); [k.add(D['brass'], lathe([(.625, z - .04), (.65, z), (.625, z + .04)], 30, cap=False), TR((4.3, -1.15, 0)), smooth=60) for z in (2.25, 2.6, 2.95)]; [k.add(D['soot'], tube([(4.3 + .5 * math.cos(a), -1.15 + .5 * math.sin(a), 2.1), (4.3 + .62 * math.cos(a), -1.15 + .62 * math.sin(a), 0)], .04, 8)) for a in np.arange(4) / 4 * tau + .4]; k.add(D['copper'], tube(spline([(4.3, -1.15, 5.1), (4.3, -.8, 6.2), (6.5, -.4, 6.6), (12, 0, 6.6), (15.8, 0, 6.8)], 40), .20, 14), smooth=180); k.done(); L.light('POINT', 'RAIL_benchlamp', (-.55, 0, .96), power=11, col='#ffc98a', size=.04, c=c)
def mug(k, m): k.add(D['toyt'], lathe([(.036, 0), (.04, .01), (.042, .085), (.044, .09), (.038, .09), (.036, .02), (0, .02)], 22, cap=False), m, smooth=45); k.add(D['belt'], cyl(.037, .002, 18), m @ TR((0, 0, .068))); k.add(D['toyt'], tube(np.c_[.040 + .028 * np.sin(np.linspace(0, pi, 10)), 0 * np.arange(10), .045 - .028 * np.cos(np.linspace(0, pi, 10))], .007, 7), m, smooth=180)
# ==================== station and outside
def station(c, root):
    k = K.Kit('platform', c, seed=40); g = np.random.default_rng(40)
    for i in range(12):
        for j in range(44): k.add(D['stone'], box(.90, 1.17, .12, (-9.5 + i * .92 + (.0), -30.6 - j * 1.19 - (i % 2) * .5, -.06 - g.uniform(0, .008))), bevel=.014, tv=.16)
    for j in range(44): k.add(D['stonel'], box(.34, 1.17, .22, (1.19, -30.6 - j * 1.19, -.10)), bevel=.02, tv=.1)
    k.add(D['brick'], box(.2, 53, .8, (1.22, -56.5, -.6))); k.add(D['brass'], box(.05, 52.4, .012, (.92, -56.6, .003)), bevel=.003); k.add(D['stone'], box(11.5, .5, 1.2, (-4.4, -83.2, -.6)), bevel=.03)
    # iron arches, columns, roof, back wall
    kr = K.Kit('stationbay', c, seed=41); X0, X1, zs, za = -10., 7.6, 4.4, 9.2; a = np.linspace(0, pi, 36); cx, rx = (X0 + X1) / 2, (X1 - X0) / 2; A = np.c_[cx - rx * np.cos(a), 0 * a, zs + (za - zs) * np.sin(a)]; B_ = np.c_[cx - (rx - .45) * np.cos(a), 0 * a, zs - .1 + (za - zs - .5) * np.sin(a)]; kr.add(D['greend'], tube(A, .09, 8), smooth=60, tint=1.); kr.add(D['greend'], tube(B_, .06, 8), smooth=60, tint=1.)
    for i in range(35): kr.add(D['greend'], tube([A[i], B_[i + 1]] if i % 2 else [B_[i], A[i + 1]], .03, 5))
    for i in range(3, 35, 4): m_ = (A[i] + B_[i]) / 2; kr.add(D['brass'], torus(.17, .022, 18, 6), AL(m_, m_ + (0, 1., 0)), smooth=180)
    for x, z0 in ((X0 + .2, 0), (X1, -1.)): kr.add(D['greend'], lathe([(.24, z0), (.24, z0 + .5), (.15, z0 + .6), (.12, z0 + 1.), (.11, 3.6), (.16, 3.8), (.13, 3.9), (.24, 4.3), (.24, 4.5)], 14), TR((x, 0, 0)), smooth=45); kr.add(D['brass'], lathe([(.125, 1.9), (.15, 1.95), (.125, 2.)], 14, cap=False), TR((x, 0, 0)), smooth=60)
    th = np.linspace(.03, pi - .03, 40)
    for i in range(39): p, q = [np.array([cx - (rx + .12) * math.cos(t), zs + .1 + (za - zs) * math.sin(t)]) for t in (th[i], th[i + 1])]; kr.add(D['moonpane'] if 16 <= i <= 22 else (D['timberd'], D['timber'])[i % 2], box(np.linalg.norm(q - p) - (.03 if 16 <= i <= 22 else .012), 8., .05), TR(((p[0] + q[0]) / 2, -4, (p[1] + q[1]) / 2), (0, -math.atan2(q[1] - p[1], q[0] - p[0]), 0)), tv=.2)
    for x in (-6.2, -1.6): W.lamp(kr, TR((x, 0, zs + (za - zs) * math.sqrt(max(0, 1 - ((x - cx) / rx)**2)) - .1)), 4.0 if x > -3 else 3.4, .34)
    P = np.vstack([T.swag((X0 + .3, 0, 4.1), (X0 + .3, -4, 4.1), .6, 10), T.swag((X0 + .3, -4, 4.1), (X0 + .3, -8, 4.1), .6, 10)[1:]]); T.garland(kr, D, P, .15, 190, 4, 2.2, 2.5, bulb_r=.035); T.garland(kr, D, P + (X1 - X0 - .3, 0, 0), .15, 190, 5, 2.2, 2.5, bulb_r=.035)
    kr.add(D['timberd'], box(.2, 8, 4.4, (X0 - .15, -4, 2.2))); [kr.add(D['timber'], box(.12, .3, 4.2, (X0, -.2 - i * 1.0, 2.1)), bevel=.015) for i in range(1, 8)]; [kr.add(D['timber'], box(.14, 8, .2, (X0, -4, z)), bevel=.02) for z in (.15, 1.0, 4.2)]
    for y in (-2.4, -5.6): Wd = np.array([[0, 0, 1., X0 + .05], [1, 0, 0, y], [0, 1, 0, 1.3], [0, 0, 0, 1]]); kr.add(D['winglow'], prism(T.arch(1.5, 2.1), .02, -.01), Wd); T.frame_path(kr, D['varnish'], T.arch(1.5, 2.1), Wd @ TR((0, 0, .05)), .14, .14, bevel=.02); [kr.add(D['varnish'], box(.05, 2.1, .06, (x, 1.04, .04)), Wd, bevel=.008) for x in (-.37, 0, .37)]; kr.add(D['varnish'], box(1.5, .05, .06, (0, 1.2, .04)), Wd, bevel=.008)
    kr.add(D['stone'], box(.5, 8, .9, (X1 + .1, -4, -.75)), bevel=.03); K.snow_ledge(kr, D['snow'], .6, 8., .2, TR((X1 + .1, -4, -.3)), seed=5, cover=.9, res=.14); bay = coll_mesh(kr.one())
    for i in range(7): C.inst(bay, (0, -30.4 - i * 8, 0), c=c)
    # benches, luggage, sacks, carts, clock post, buffer stop, drifts
    for y in (-36, -44, -52, -61, -69):
        for i in range(4): k.add(D['varnish'], box(.10, 1.7, .03, (-8.6 + i * .12, y, .36)), bevel=.006, tv=.1); k.add(D['varnish'], box(.03, 1.7, .09, (-8.72 - i * .01, y, .46 + i * .12)), bevel=.006, tv=.1) if i < 3 else None
        [k.add(D['greend'], tube(spline([(-8.75, y + q, .8), (-8.7, y + q, .38), (-8.2, y + q, .36), (-8.2, y + q, 0)], 12), .022, 6), smooth=180) for q in (-.75, .75)]
    for i, (x, y, r) in enumerate([(-5.6, -33.5, .3), (-6.8, -47, 1.4), (-5.4, -58, 1.7), (-7, -65, .5)]): W.cart(k, TR((x, y, 0), (0, 0, r)), i + 1, (i % 2))
    for i, (x, y) in enumerate([(-7.6, -40), (-7.1, -40.6), (-7.8, -40.8), (-7.4, -55), (-7.9, -55.6), (-6.7, -72), (-7.2, -72.4), (-3.9, -31.6), (-3.3, -31.9), (-4.6, -45), (-4.2, -45.5)]): G.sack(k, TR((x, y, 0), (0, 0, i)), .8, i + 3)
    [G.suitcase(k, TR((-7.3 + i * .4, -50.5 + .2 * i, 0), (0, 0, .3 * i)), .6, .24, .42, (D['leather'], D['green'], D['blue'])[i]) for i in range(3)]; [W.heap(k, .9, 24, TR((x, y, 0)), i + 80, 1.1) for i, (x, y) in enumerate(((-7.5, -36.8), (-7.2, -62.), (-6.2, -40.)))]
    for s in (-1, 1): k.add(D['soot'], box(.2, .3, 1.5, (TX + s * .6, -24.3, -.4)), bevel=.02); k.add(D['steel'], lathe([(.05, 0), (.05, .35), (.18, .37), (.18, .42), (0, .44)], 18), TR((TX + s * .8, -24.7, .18)) @ RX(pi / 2), smooth=40)
    k.add(D['red'], box(2.4, .3, .4, (TX, -24.5, .18)), bevel=.03); k.add(D['lampglow'], sph(.09, 12, 8), TR((TX, -24.5, .52)), smooth=180)
    for i, (x, y, sx, sy, h) in enumerate([(-.6, -80, 3.6, 5, .28), (-6, -81, 6, 3.5, .35), (.9, -70, .8, 12, .10), (1.05, -52, .5, 14, .07), (-9.3, -74, 1.2, 10, .22), (1.0, -36, .5, 9, .05)]): K.snow_ledge(k, D['snow'], sx, sy, h, TR((x, y, 0)), seed=i, cover=.72, res=.16)
    # track
    for i in range(210): k.add(D['woodd'], box(2.2, .24, .16, (TX, -24.8 - i * .72, -.98)), bevel=.018, seg=1, tv=.2)
    for s in (1, -1): k.add(D['steel'], sweep([(TX + s * .62, -24.6, -.75), (TX + s * .62, -100, -.75), (TX + s * .62, -176, -.75)], [(-.035, 0), (.035, 0), (.035, -.03), (.012, -.05), (.012, -.12), (.06, -.15), (-.06, -.15), (-.012, -.12), (-.012, -.05), (-.035, -.03)]))
    k.done(); outside(c, root, g)
def pine(k, m, h=6., seed=0):
    """Storybook conifer: tiers of drooping boughs, each with its own pillow of snow."""
    g = np.random.default_rng(seed); k.add(D['timberd'], cyl(h * .026, h * .95, 8, h * .004), m); n = 11; a7 = np.linspace(-1, 1, 5)
    def bough(l, w, dr, lift=0., s=1.):      # grid along u (out), v (across); drooping, with a fringe
        U, V = np.meshgrid(np.linspace(0, 1, 6), a7, indexing='ij'); u, v = U.ravel(), V.ravel(); wd = w * s * np.sin(np.clip(u * .94 + .10, 0, 1) * pi)**.75; return np.c_[u * l * s, v * wd, -dr * u**1.6 * l - .30 * np.abs(v)**1.7 * wd + lift * (1 - v * v) * np.sin(np.clip(u + .08, 0, 1) * pi)**.6], [K.quads(6, 5)]
    for i in range(n):
        u = i / (n - 1); z = h * (.13 + .80 * u); r = h * .25 * (1 - u)**.8 + h * .035; N = int(12 - 6 * u); of = g.uniform(0, 6)
        for j in range(N):
            a = of + (j + g.uniform(-.25, .25)) / N * tau; l = r * g.uniform(.82, 1.15); w = l * .34 + h * .012; q = m @ TR((0, 0, z + g.uniform(-.015, .015) * h), (0, 0, a)) @ RY(-.12 + .25 * (1 - u)); k.add(D['pinet'], bough(l, w, .34), q, smooth=60, tint=g.uniform(.65, 1.15))
            if g.random() < .86: k.add(D['snow'], bough(l, w, .34, h * .017, .90), q @ TR((0, 0, h * .003)), smooth=180, tint=1.)
    k.add(D['snow'], lathe([(h * .02, 0), (h * .012, h * .05), (0, h * .085)], 8, cap=False), m @ TR((0, 0, h * .93)), smooth=180)
def outside(c, root, g):
    nx, ny = 110, 150; X, Y = np.meshgrid(np.r_[np.linspace(-120, -12, 30), np.linspace(-11, 20, 50), np.linspace(22, 140, 30)], np.linspace(-26, -330, ny), indexing='ij'); p = np.c_[X.ravel(), Y.ravel()]; d = np.abs(p[:, 0] - TX); far = C.smoothstep(4, 60, d); z = -1.0 + .10 * C.fbm(p, .5, 3) + far * (4.5 * (C.fbm(p, .025, 4) + .35) + .8 * C.fbm(p, .12, 3)) + .9 * C.smoothstep(2.2, 7., d) * (.6 + .5 * C.fbm(p, .2, 3)); inside = (p[:, 0] < 2) & (p[:, 0] > -12) & (p[:, 1] > -84); z = np.where(inside, -1.4, z); z = np.where((p[:, 1] > -31) , -1.6, z); z = np.where((p[:, 0] < -9.) & (p[:, 1] > -84) & ~inside, np.maximum(z, .2), z)
    k = K.Kit('ground', c); k.add(D['snowt'], (np.c_[p, z], [K.quads(nx, ny)]), smooth=180, tint=1., rest=2); k.done(); src = []
    for v in range(4): k = K.Kit(f'pine{v}', c, seed=v); pine(k, np.eye(4), 1. * (6.5, 8.5, 5., 11.)[v], v); src.append(coll_mesh(k.one()))
    zz = lambda x, y: z[np.argmin((p[:, 0] - x)**2 + (p[:, 1] - y)**2)]
    for i in range(170):
        s = 1 if i % 3 else -1; x = TX + s * (7.5 + 60 * g.random()**1.7) if s > 0 else -13 - 50 * g.random()**1.5; y = -34 - 220 * g.random()**1.25
        if s < 0 and y > -84 and x > -14: continue
        C.inst(src[int(g.integers(4))], (x, y, zz(x, y) - .2), (0, 0, g.uniform(0, 6)), float(g.uniform(.75, 1.35)), c, 'RAIL_pine_i')
    for q in range(3):      # far ranges
        u = np.linspace(-1, 1, 160); D0 = 420 + q * 260; h = (60 + q * 75) * (.45 + .9 * C.fbm(np.c_[u * (4 + q), np.full(160, q * 5.)], 1., 5, q, ridged=True)); xx = u * D0 * 1.5; V = np.vstack([np.c_[xx, np.full(160, -D0), np.full(160, -20.)], np.c_[xx, np.full(160, -D0 - 40), h * .55 - 4 + 6 * np.sin(u * 60)], np.c_[xx, np.full(160, -D0 - 90), h]]); k = K.Kit(f'range{q}', c); k.add(D['snowt'], (V, [K.quads(3, 160)[:, ::-1]]), smooth=30, tint=(.75 - .1 * q, .82 - .08 * q, 1.)); k.done()
    k = K.Kit('lampposts', c)
    for i in range(7): x, y = (TX - 3.4 if i % 2 else TX + 3.6), -92 - i * 12; k.add(D['greend'], lathe([(.16, -1.2), (.16, -.4), (.07, -.2), (.06, 2.6), (.1, 2.7), (0, 2.75)], 12), TR((x, y, 0)), smooth=45); T.lantern(k, D, TR((x, y, 3.7)), .5, hang=False)
    k.add(D['soot'], tube([(TX + 3.0, -88, -1), (TX + 3.0, -88, 5.4)], .09, 10)); k.add(D['red'], box(.05, 1.5, .28, (0, .7, 0)), TR((TX + 2.9, -88, 5.0), (.5, 0, 0)), bevel=.01); k.add(D['lampglow'], sph(.1, 12, 8), TR((TX + 2.8, -88, 4.6)), smooth=180); k.done()
    fc = C.coll('RAIL_FLAKES'); k = K.Kit('flake', fc); k.add(D['flake'], sph(.022, 6, 4), smooth=180); k.one(); bpy.context.scene.collection.children.unlink(fc)
    for j in range(60):      # falling snow: vertical paths outside the canopy, all driven by t
        x0, y0 = (g.uniform(8.5, 24), g.uniform(-100, -32)) if j % 3 else (g.uniform(-9, 14), g.uniform(-125, -86)); pts = np.array([(x0 + g.uniform(-.8, .8) * 1.4 - u * 2.2, y0 + g.uniform(-1, 1) + u * 1., 10.5 - 11.5 * u) for u in np.linspace(0, 1, 9)]); F.flow(f'snow{j}', c, root, spline(pts, 30), fc, float(g.uniform(.9, 1.5)), .16, j, lat=2.6, yaw=0, tilt=0, fade=.05, scale=(.5, 1.3), jitter=.5)
# ==================== light
def soft(n, p, tg, w, size, sy, col, c):
    o = L.light('AREA', 'RAIL_L_' + n, p, tg, w, col, size, size_y=sy, c=c, vol=.35); o.visible_camera = False; o.visible_glossy = False; return o
def lights(c, cl):
    for i, y in enumerate((-14, 12, 38, 64)): soft(f'field{i}', (-1, y, 13.5), (-1, y, 0), 2900, 24, 20, '#ffdcae', c); soft(f'roof{i}', (-1, y, 12), (-1, y, 30), 1900, 20, 18, '#ffb878', c); soft(f'galw{i}', (6, y, 9.), (16, y, 9.), 1500, 18, 11, '#ffcf98', c)
    P = lambda n, p, w, col='#ffc98a', s=.5, cc=c: L.light('POINT', 'RAIL_L_' + n, p, power=w, col=col, size=s, c=cc)
    for i, (x, y, z, w) in enumerate([(-9, -14, 7.5, 620), (5, -16, 7, 560), (-8, 1, 7., 620), (6, 4, 7.5, 620), (-10, 17, 8, 760), (3, 18, 8, 760), (-9, 33, 8, 820), (6, 38, 8, 820), (-8, 52, 9, 900), (12, 55, 8, 820), (1, 68, 9, 950)]): P(f'nave{i}', (x, y, z), w * 1.5)
    for i, (y, z) in enumerate([(-12, 7.), (8, 10.8), (28, 7.), (48, 10.8), (66, 7.), (18, 14.6), (42, 14.8), (-4, 14.6)]): P(f'gal{i}', (18.5, y, z), 420, '#ffbe78', .4)
    for i, (y, x) in enumerate([(-24, -20.4), (-5, -20.4), (15, -20.4), (35, -20.4), (55, -20.4)]): P(f'mail{i}', (x + .9, y, 4.2), 260, '#ffbe7a', .3)
    L.light('SPOT', 'RAIL_L_pipkey', (-3.4, -2.6, 5.4), (0, .3, .8), 900, '#ffd7a0', .35, angle=34, blend=.8, c=c); L.light('SPOT', 'RAIL_L_present', (-1.4, -4.2, 4.6), (.36, -2.95, .7), 520, '#ffe0b0', .18, angle=16, blend=.7, c=c)
    L.light('SPOT', 'RAIL_L_foregifts', (-7.5, -21.5, 19.5), (-2., -14.6, 13.6), 1500, '#ffdca8', .5, angle=62, blend=.9, c=c)
def station_lights(c):
    for i in range(6): L.light('POINT', f'RAIL_L_plat{i}', (-1.6, -34.4 - i * 8.6, 4.4), power=420, col='#ffc686', size=.3, c=c)
    for i, y in enumerate((-40, -62)): L.light('POINT', f'RAIL_L_wall{i}', (-8.6, y, 2.6), power=200, col='#ffb670', size=.4, c=c)
def mood(cl):
    r = (0, 0, 0); s = L.light('SUN', 'RAIL_L_moon', (-40, 10, 40), power=38., col='#86a8ff', size=1.6, c=cl, vol=0.); from mathutils import Vector; s.rotation_euler = Vector(SUN).to_track_quat('-Z', 'Y').to_euler()
    air('RAIL_haze', (45.6, 109, 27.6), (1, 25, 13.9), .0040, (.46, .255, .105), cl); air('RAIL_haze_station', (60, 140, 16), (-1, -100.5, 7), .0055, (.07, .12, .25), cl)
    if not SHAFT_CARDS: return
    k = K.Kit('shafts', cl); m = shaftmat()
    for y in YS[1::2]:
        for q in (0.,):
            v0 = np.array([(-21.8, y + q, z) for z in np.linspace(7.2, 18.4, 8)]); ln = np.linspace(0, 1, 14)[:, None, None] * np.minimum(24., (v0[:, 2] / -SUN[2]))[None, :, None]; V = v0[None] + ln * SUN; a = np.repeat(np.linspace(0, 1, 14), 8); b = np.tile(np.sin(np.linspace(0, pi, 8)), 14); k.add(m, (V.reshape(-1, 3), [K.quads(14, 8)]), smooth=180, tint=np.c_[b * (1 - a)**1.2 * C.smoothstep(0, .06, a), a, b])
    [setattr(o, 'visible_shadow', False) or setattr(o, 'visible_diffuse', False) or setattr(o, 'visible_glossy', False) for o in k.done()]
def air(name, size, loc, density, col, c):
    """Honey haze that only absorbs and glows: distance fades to `col` without any light sampling, so it is cheap and free of noise."""
    o = L.fog(name, size, loc, density, c=c); m = o.data.materials[0]; nt = m.node_tree; nt.nodes.clear(); t = M.T(nt); v = nt.nodes.new('ShaderNodeValue'); v.name = 'DENSITY'; v.outputs[0].default_value = density; a = t.n('ShaderNodeVolumeAbsorption', {'Color': (0, 0, 0, 1), 'Density': v.outputs[0]}); e = t.n('ShaderNodeEmission', {'Color': (*col, 1), 'Strength': v.outputs[0]}); x = t.n('ShaderNodeAddShader', {0: a.outputs[0], 1: e.outputs[0]}); u = t.n('ShaderNodeOutputMaterial'); t.L.new(x.outputs[0], u.inputs['Volume']); return o
def shaftmat():
    m = bpy.data.materials.new('RAIL_shaft'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = M.T(nt); p = t.n('ShaderNodeTexCoord').outputs['Object']; a = t.n('ShaderNodeSeparateColor', {0: t.n('ShaderNodeAttribute', attribute_name='tint').outputs[0]}).outputs[0]; n = t.rng(t.noise(p, .35, 3, .6), .25, .75, .45, 1.2); e = t.n('ShaderNodeEmission', {'Color': M.rgb('#8fb2ff'), 'Strength': t.m('MULTIPLY', t.m('MULTIPLY', a, n), .26)}); x = t.n('ShaderNodeAddShader', {0: e.outputs[0], 1: t.n('ShaderNodeBsdfTransparent').outputs[0]}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(x.outputs[0], o.inputs[0]); return m
MARKS = dict(pip_bench=(0, .62, .078), stamp=(.22, .10, .647), tag=(-.05, .10, .624), chute_present=(.34, -2.98, .605), grab=(-.28, -2.62, 0), run_01=(-1.12, .30, 0), run_02=(-.95, -1.4, 0), run_03=(-.45, -4.6, 0), run_04=(-.1, -9., 0), run_05=(.0, -14., 0), run_06=(.0, -20., 0), run_07=(.1, -27., 0), run_08=(.35, -33., 0), leap=(.75, -38.5, 0), train_root=(TX, -52.6, -.75), foreground_gifts=(-3, -14.5, 13.5), plank_elf=(-.1, -11.5, 0), stack_elf=(.55, -17.5, 0))
ELVES = [(-5.6, 8.75, 0, 3.44, 'wrap'), (-3., 11.75, 0, 3.24, 'wrap'), (1.5, 10.25, 0, 2.94, 'wrap'), (4.8, 13.6, 0, 3.34, 'wrap'), (-1.5, 18.2, 0, 3.14, 'wrap'), (3.5, 21.3, 0, 3.4, 'wrap'), (7.2, -6.5, 0, 4.75, 'wrap'), (7.1, -12, 0, 4.65, 'wrap'), (7.2, -17.5, 0, 4.8, 'wrap'), (-14.7, -10, 0, 4.75, 'wrap'), (-14.7, -14.5, 0, 4.75, 'wrap'), (-14.8, 2.5, 0, 4.8, 'wrap'), (-3.4, -1.6, 0, 3.9, 'conveyor'), (-3.2, 2.9, 0, -.9, 'conveyor'), (-7.8, 5.6, 0, 1.0, 'conveyor'), (-10.6, 13., 0, 1.4, 'conveyor'), (-9.2, 21, 0, 1.8, 'conveyor'), (-11.3, 31, 0, -1.6, 'conveyor'), (12.8, 14, 0, 1.6, 'conveyor'), (9.6, 5.4, 0, 2.4, 'conveyor'), (7.0, -.8, 0, 1.6, 'conveyor'), (12.4, 28, 0, 1.6, 'conveyor'), (-6.6, -12.4, 0, 0., 'carry'), (3.0, -7.4, 0, 3.1, 'carry'), (-4.2, 6.4, 0, .4, 'carry'), (.4, 14.6, 0, .2, 'carry'), (5.6, 27, 0, -.6, 'carry'), (-6.4, 38, 0, .5, 'carry'), (-7.8, -22, 0, .8, 'carry'), (-5.4, -36, 0, 0., 'carry'), (-4.2, -48, 0, .3, 'carry'), (12.4, 11.6, 0, 3.1, 'lift'), (12.4, -14.6, 0, 3.1, 'lift'), (17.4, 1., 8., 1.57, 'lift'), (17.2, -8, 4.2, 1.57, 'sort'), (17.2, 12, 4.2, 1.57, 'sort'), (17.3, 22, 11.8, 1.57, 'sort'), (-20.2, -3.2, 0, -1.57, 'sort'), (-20.2, 10.5, 0, -1.57, 'sort'), (-19.9, 21, 5.43, 1.57, 'sort')]      # x, y, z, turn about z (0 = faces -Y), job
def main():
    t0 = time.time(); C.reset(); materials(); p = K.paint; D.update(velvet=p('velvet', '#7a2438', shade='#2c0a1c', light='#d05a5a', stroke=16, rough=.7, sheen=.6), stonel=p('coping', '#a9a296', shade='#4a4754', light='#e2d9c4', stroke=5, rough=.8, kind='rock', kscale=2.2, bump=.3), wicker=p('wicker', '#a5793f', shade='#4a2f1e', light='#e0b46c', stroke=40, rough=.8, kind='weave', kscale=.18, kbump=3.), snowt=p('snow_ground', '#d5e0f0', shade='#7f9bd0', light='#ffffff', stroke=1.4, var=.3, rough=.75, kind='frost', kscale=.6, bump=.35, edge=.1, spec=.3), pinet=p('pinetree', '#234a3c', shade='#0c1f28', light='#5c8a62', stroke=5, rough=.85, var=.8), snowpic=p('snowpic', '#8fb0d8', shade='#3c5a8c', light='#fff4d8', stroke=60, var=1.4, hue=.12), flake=M.glow('RAIL_flake', '#cfe0ff', .8))
    root = C.empty('RAIL_WS', (0, 0, 0), size=2.); root['t'] = 0.; bpy.context.scene.collection.objects.unlink(root); w = C.coll('WORKSHOP'); s = C.coll('STATION'); cl = C.coll('WORKSHOP_LIGHT'); w.objects.link(root)
    gc = C.coll('RAIL_GIFTS'); LIB.extend(G.library(gc, 54)); sc = C.coll('RAIL_SLAT'); k = K.Kit('slat', sc); k.add(D['varnish'], box(.05, .60, .016, (0, 0, .004)), bevel=.004); [k.add(D['brass'], box(.052, .03, .02, (0, q, .004)), bevel=.003) for q in (-.285, .285)]; k.one(); [bpy.context.scene.collection.children.unlink(q) for q in (gc, sc)]; C.log('library', round(time.time() - t0, 1))
    hall(w, root); C.log('hall', round(time.time() - t0, 1)); wheel(w, root); machines(w, root, gc, sc); crane(w, root); C.log('machines', round(time.time() - t0, 1)); dressing(w, root); bench(w, root, gc); C.log('dressing', round(time.time() - t0, 1)); station(s, root); lights(w, cl); station_lights(s); mood(cl)
    for n, q in MARKS.items(): C.empty('MARK_' + n, q, s if n in ('train_root', 'leap', 'run_08') else w, size=.2)
    for i, (x, y, z, r, j) in enumerate(ELVES): e = C.empty(f'MARK_elf_{i + 1:02d}', (x, y, z), w, size=.3); e.rotation_euler[2] = r; e['job'] = j
    me = {o.data for q in (w, s, gc, sc) for o in q.all_objects if o.type == 'MESH'}; C.log('unique tris', sum(len(m.loops) - 2 * len(m.polygons) for m in me), 'objects', len(w.all_objects), len(s.all_objects), 'drawn', sum(len(o.data.loops) - 2 * len(o.data.polygons) for q in (w, s) for o in q.all_objects if o.type == 'MESH')); C.save('04_environments/workshop/workshop.blend'); C.log('total', round(time.time() - t0, 1), 's')
if __name__ == '__main__': main()
