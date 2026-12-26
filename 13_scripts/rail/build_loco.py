"""Builds 05_vehicles/loco/loco.blend: LOCO, TENDER, CARRIAGE_A, CARRIAGE_END, CAB (+ RAIL_GIFTS source objects)."""
import bpy, math, sys, numpy as np
from lcd import core as C, mat as M, look as L
from rail import kit as K, gifts as G, trim as T
from rail.kit import TR, AL, RX, RY, RZ, pi, tau, drv, box, lathe, tube, sweep, prism, ring, torus, sph, cyl, arc, spline
D = {}
ZB, RB, RS, RW, YC = 2.02, .70, .77, .66, (-1.35, .15, 1.65)     # boiler axis, boiler / smokebox / driver radius, driver axles
def vehicle(cn, name, y):
    c = C.coll(cn); root = C.empty('RAIL_' + name, (0, y, 0), c, size=1.); root['dist'] = 0.; root['sway'] = 1.; b = C.empty('RAIL_' + name + '_BODY', (0, 0, 0), c, root, .5); ph = y % 3
    drv(b, 'rotation_euler', f'w*(.0045*sin(d*1.31+{ph:.2f})+.0025*sin(d*3.7))', root, idx=1, extra=[('w', root, 'sway')]); drv(b, 'location', f'w*(.004*sin(d*2.3+{ph:.2f})+.002*sin(d*7.1))', root, idx=2, extra=[('w', root, 'sway')]); return c, root, b
def mark(n, loc, c, parent): return C.empty('MARK_' + n, loc, c, parent, .15)
def wheelset(name, c, root, parent, y, R, ns, x=.62, throw=0., spoke=.03, paint='wheel', weight=True, z=None):
    """Axle with two spoked wheels, turning with root['dist']. Left (+X) crank up at rest, right (-X) a quarter turn ahead."""
    k = K.Kit(name, c, parent, (0, y, R if z is None else z)); k.add(D['grease'], cyl(.06, 2 * x, 14, z0=-x), RY(pi / 2))
    for s in (-1, 1):
        m = TR((s * x, 0, 0)) @ RY(s * pi / 2); w = .065
        k.add(D['steel'], lathe([(R + .028, -w - .01), (R + .028, -w + .018), (R + .002, -w + .034), (R - .004, w), (R - .05, w), (R - .055, -w - .01), (R + .028, -w - .01)], 48, cap=False), m, smooth=30)
        k.add(D[paint], lathe([(R - .053, -w * .7), (R - .053, w * .72), (R - .10, w * .72), (R - .115, w * .4), (R - .115, -w * .4), (R - .10, -w * .7), (R - .053, -w * .7)], 48, cap=False), m, bevel=.006)
        hb = R * .17 + .045; k.add(D[paint], lathe([(hb, -w), (hb, w * .8), (hb * .8, w * 1.15), (hb * .55, w * 1.25), (0, w * 1.25)], 24), m, bevel=.006); k.add(D['brass'], lathe([(hb * .42, w * 1.24), (hb * .36, w * 1.6), (0, w * 1.75)], 16), m, smooth=50)
        for i in range(ns):
            a = (i + .5) / ns * tau; k.add(D[paint], box(spoke, spoke * 1.5, R - .1 - hb * .8, (0, 0, (R - .1 + hb * .8) / 2), top=(.72, .8)), m @ RZ(a) @ RY(pi / 2) @ RZ(0), bevel=.006, seg=2, tv=.06)
        if throw:
            th = CR[s]
            k.add(D[paint], lathe([(.1, -w * .5), (.1, w * 1.1), (.08, w * 1.3)], 20), m @ RZ(th) @ TR((throw, 0, 0)), bevel=.005); k.add(D['steel'], cyl(.045, .10, 16, z0=w), m @ RZ(th) @ TR((throw, 0, 0)), bevel=.004)
            if weight: k.add(D[paint], prism(np.vstack([arc(R - .1, -.62, .62, 14), arc(R * .52, .5, -.5, 8)]), w * 1.5, -w * .75), m @ RZ(th + pi), bevel=.008)
    o = k.one(); drv(o, 'rotation_euler', f'd/{R}', root, idx=0); return o
CR = {}
def _crank_dirs():
    """Local angle in each wheel frame that points to: +Z for the left wheel, -Y (a quarter ahead) for the right one."""
    for s, w in ((1, (0, 0, 1)), (-1, (0, -1, 0))): v = np.linalg.inv(RY(s * pi / 2)[:3, :3]) @ np.array(w, float); CR[s] = math.atan2(v[1], v[0])
PH = {1: 0., -1: pi / 2}
def rod_shape(pts, w=.05, boss=.085, n=12):
    """Outline of a rod with round eyes at the given y positions (in y, z)."""
    a, b = pts[0], pts[-1]; top = []; bot = []
    for i, y in enumerate(pts):
        e = math.asin(min(1, w / boss)); s0 = pi if i == 0 else pi - e; s1 = 0 if i == len(pts) - 1 else e
        q = arc(boss, s0, s1, n, (y, 0)); top.append(q); q = arc(boss, -s1, -s0, n, (y, 0)); bot.insert(0, q)
    return np.vstack(top + bot)
YZ = np.array([[0, 0, 1., 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])      # local x, y, z -> world y, z, x
def rods(c, root, parent):
    r, Lc, yd = .27, 1.78, YC[1]
    for s in (1, -1):
        n = 'L' if s > 0 else 'R'; ph = PH[s]; a = f'(d/{RW}+{ph:.6f})'
        k = K.Kit('coupling_' + n, c, parent, (s * .80, yd, RW)); k.add(D['steel'], prism(rod_shape([-1.5, 0, 1.5]), .045, -.0225), YZ, bevel=.006); [k.add(D['red'], box(.05, 1.02, .042, (0, y, 0)), bevel=.004) for y in (-.75, .75)]
        for y in (-1.5, 0, 1.5): k.add(D['brass'], cyl(.052, .066, 18, z0=-.033), YZ @ TR((y, 0, 0)), bevel=.004); k.add(D['brass'], lathe([(.022, 0), (.026, .02), (.02, .045), (0, .055)], 10), TR((0, y, .078)), smooth=50)
        o = k.one(); drv(o, 'location', f'{yd}-{r}*sin{a}', root, idx=1); drv(o, 'location', f'{RW}+{r}*cos{a}', root, idx=2)
        k = K.Kit('conrod_' + n, c, parent, (s * .93, yd, RW)); k.add(D['steel'], prism(rod_shape([-Lc, 0], .058, .10), .055, -.0275), YZ, bevel=.007); k.add(D['red'], box(.062, Lc - .34, .046, (0, -Lc / 2, 0)), bevel=.004); [k.add(D['brass'], cyl(q, .08, 18, z0=-.04), YZ @ TR((y, 0, 0)), bevel=.004) for y, q in ((-Lc, .05), (0, .066))]; k.add(D['brass'], lathe([(.024, 0), (.03, .025), (.02, .055), (0, .065)], 10), TR((0, 0, .095)), smooth=50)
        o = k.one(); drv(o, 'location', f'{yd}-{r}*sin{a}', root, idx=1); drv(o, 'location', f'{RW}+{r}*cos{a}', root, idx=2); drv(o, 'rotation_euler', f'asin({r}*cos{a}/{Lc})', root, idx=0)
        k = K.Kit('crosshead_' + n, c, parent, (s * .93, 0, RW)); k.add(D['steel'], box(.13, .24, .20), bevel=.012); k.add(D['brass'], box(.10, .30, .03, (0, 0, .105)), bevel=.005); k.add(D['brass'], box(.10, .30, .03, (0, 0, -.105)), bevel=.005); k.add(D['steel'], cyl(.04, .10, 14, z0=.03 if s > 0 else -.13), RY(pi / 2), bevel=.004); k.add(D['steel'], cyl(.032, .95, 14), TR((0, -.1, 0)) @ RX(pi / 2), smooth=40)
        o = k.one(); drv(o, 'location', f'{yd}-{r}*sin{a}-sqrt({Lc * Lc:.5f}-({r}*cos{a})**2)', root, idx=1)
        # valve gear: return crank, eccentric rod, expansion link, valve spindle
        re, yl, zl, zp, q = .13, -.72, .80, 1.14, ph + pi / 2; e = f'(d/{RW}+{q:.6f})'; Le = math.hypot(yd - yl, zl - RW)
        k = K.Kit('retcrank_' + n, c, parent, (s * .99, yd, RW)); p0, p1 = np.array([-r * math.sin(ph), r * math.cos(ph)]), np.array([-re * math.sin(q), re * math.cos(q)]); f = AL((0, *p0), (0, *p1), (1, 0, 0)); d_ = np.linalg.norm(p1 - p0); k.add(D['steel'], prism(rod_shape([0, d_], .034, .055), .035, -.0175), f @ YZF, bevel=.005); o = k.one(); drv(o, 'rotation_euler', f'd/{RW}', root, idx=0)
        k = K.Kit('eccrod_' + n, c, parent, (s * 1.03, yd, RW)); k.add(D['steel'], prism(rod_shape([-Le, 0], .022, .042), .03, -.015), YZ, bevel=.004); [k.add(D['brass'], cyl(.024, .045, 12, z0=-.0225), YZ @ TR((y, 0, 0)), bevel=.003) for y in (-Le, 0)]
        o = k.one(); drv(o, 'location', f'{yd}-{re}*sin{e}', root, idx=1); drv(o, 'location', f'{RW}+{re}*cos{e}', root, idx=2); drv(o, 'rotation_euler', f'asin(({RW}-{zl}+{re}*cos{e})/{Le:.4f})', root, idx=0)
        k = K.Kit('explink_' + n, c, parent, (s * .99, yl, zp)); u = np.linspace(-.85, .85, 12); P = np.c_[np.zeros(12), -.30 * (np.cos(u) - 1) * .6 - .02, .30 * np.sin(u) / math.sin(.85)]; k.add(D['steel'], sweep(P, [(-.022, -.04), (.022, -.04), (.022, .04), (-.022, .04)], up=(0, 1, .0001)), bevel=.005); k.add(D['brass'], cyl(.04, .08, 14, z0=-.04), RY(pi / 2), bevel=.004); k.add(D['steel'], box(.03, .05, .1, (0, 0, -.31)), bevel=.006)
        o = k.one(); drv(o, 'rotation_euler', f'asin(-{re}*sin{e}/{zp - zl:.3f})', root, idx=0)
        k = K.Kit('valverod_' + n, c, parent, (s * .99, yl, zp)); k.add(D['steel'], tube([(0, 0, 0), (0, -.75, 0), (0, -1.25, .02)], [.018, .02, .024], 10), smooth=60); k.add(D['brass'], box(.05, .07, .06, (0, -.72, .0)), bevel=.008); k.add(D['steel'], box(.026, .05, .36, (0, -.72, -.16)), bevel=.006); o = k.one(); drv(o, 'location', f'{yl}+.35*{re}*sin{e}', root, idx=1)
YZF = np.array([[0, 0, 1., 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]])
def lined(k, m, w, h, r=.08, mat='gold', t=.012, d=.006):
    """Painted coach lining: a thin rounded rectangle lying on a panel (local XY, z out)."""
    T.frame_path(k, D[mat], K.rrect(w, h, r, 5), m, t, d, bevel=0, tint=1.)
def plough(k, y0, m=None):
    """V snow plough: two concave curling blades meeting at a prow."""
    for s in (1, -1):
        def fn(u, v, off=0.):
            x = s * (.02 + 1.28 * u); z = .07 + v * (1.02 - .12 * u); d = .62 * (1 - u)**1.05 + .34 * (1 - v)**1.7 - .22 * np.clip(v - .72, 0, 1)**1.4 * 2.2; return np.c_[x, y0 - d - off, z]
        nu, nv = 22, 16; A, q = surf2(fn, nu, nv, .0); B, _ = surf2(fn, nu, nv, -.03); f = q if s < 0 else q[:, ::-1]; n = nu * nv; V = np.vstack([A, B]); a = np.arange(n).reshape(nu, nv); rim = np.r_[a[0], a[1:, -1], a[-1, -2::-1], a[-2:0:-1, 0]]; j = np.roll(rim, -1); R = np.stack([rim, rim + n, j + n, j], -1); R = R if s < 0 else R[:, ::-1]
        t = np.interp(V[:, 2], [.05, .22, .3, .95, 1.1], [1.5, 1.35, .9, 1., .85])[:, None] * np.ones(3); k.add(D['iron'], (V, [f, f[:, ::-1] + n, R]), m, smooth=50, tint=t, rest=2)
        P = fn(np.linspace(0, 1, 26), np.full(26, 1.)); k.add(D['wheel'], tube(P, .028, 8), m, smooth=60); P = fn(np.linspace(0, 1, 26), np.zeros(26)); k.add(D['steel'], sweep(P + (0, -.01, .03), [(-.02, -.05), (.02, -.05), (.02, .05), (-.02, .05)]), m, bevel=.006)
        for u in (.25, .5, .75, .97): P = fn(np.full(14, u), np.linspace(.05, .98, 14), .012); k.add(D['soot'], sweep(P, [(-.03, -.008), (.03, -.008), (.03, .012), (-.03, .012)], up=(0, -1, .001)), m, bevel=.004); K.rivets(k, D['steel'], P[1::3] + (0, -.012, 0), (0, -1, .2), .014, m)
    k.add(D['steel'], tube([(0, y0 - .98, .06), (0, y0 - .8, .3), (0, y0 - .66, .6), (0, y0 - .55, .85), (0, y0 - .34, 1.12)], [.045, .04, .036, .034, .03], 8), m, smooth=60)
def surf2(fn, nu, nv, off): v, f = K.surf(lambda u, w: fn(u, w, off), nu, nv); return v, f[0]
def loco():
    c, root, body = vehicle('LOCO', 'LOCO', 0.); _crank_dirs(); BM = TR((0, 0, ZB)) @ RX(-pi / 2); br, st, ir, so, gr, gd = D['brass'], D['steel'], D['iron'], D['soot'], D['green'], D['greend']
    for i, y in enumerate(YC): wheelset(f'driver{i}', c, root, root, y, RW, 14, throw=.27)
    wheelset('pony', c, root, root, -2.72, .37, 10, spoke=.026); rods(c, root, root)
    # ---- frames, beams, springs, brakes
    k = K.Kit('loco_chassis', c, root)
    for s in (1, -1):
        k.add(so, prism([(-3.5, .62), (-3.5, 1.02), (3.45, 1.02), (3.45, .55), (2.45, .5), (2.35, .72), (1.0, .72), (.9, .5), (-.6, .5), (-.7, .72), (-2.0, .72), (-2.2, .62)], .05, s * .44 - .025), YZ, bevel=.006)
        for y in YC:
            for i in range(5): k.add(ir, box(.075, .82 - i * .14, .016, (s * .44, y, 1.12 + i * .017)), bevel=.003)
            k.add(ir, box(.16, .2, .26, (s * .44, y, .68)), bevel=.012); k.add(so, box(.09, .07, .42, (s * .62, y + RW + .055, .72)), TR(), bevel=.02)
        for y in (.82, 2.32): k.add(st, tube([(s * .62, y, .5), (s * .62, y, 1.0)], .016, 6))
        k.add(st, tube([(s * .52, -2.2, .34), (s * .52, 3.0, .34)], .018, 6)); k.add(so, box(.5, .5, .06, (s * .62, 2.75, .52)), bevel=.008)
    k.add(so, box(1.0, .5, .3, (0, -2.75, .72)), bevel=.02); k.add(D['red'], box(2.56, .11, .40, (0, -3.60, .92)), bevel=.012); k.add(D['red'], box(2.5, .1, .3, (0, 3.42, .82)), bevel=.012); K.rivets(k, br, [(x, -3.66, z) for x in np.linspace(-1.2, 1.2, 13) for z in (.76, 1.08)], (0, -1, 0), .016)
    lined(k, TR((0, -3.656, .92), (pi / 2, 0, 0)), 2.36, .26, .05, 'cream')
    for s in (1, -1):
        k.add(D['soot'], lathe([(.12, 0), (.12, .03), (.075, .05), (.07, .22)], 20), TR((s * .88, -3.65, .94)) @ RX(pi / 2), bevel=.005); k.add(st, lathe([(.045, .2), (.045, .36), (.17, .37), (.185, .39), (.17, .41), (0, .425)], 26), TR((s * .88, -3.65, .94)) @ RX(pi / 2), bevel=.005)
    k.add(st, tube(spline([(0, -3.65, .9), (0, -3.85, .92), (0, -3.9, .84), (0, -3.82, .78)], 14), .026, 8), smooth=180); plough(k, -3.72)
    # brackets that carry the plough, cylinders
    for s in (1, -1): k.add(so, box(.06, .5, .07, (s * .5, -3.86, .62)), bevel=.01); k.add(so, box(.06, .55, .07, (s * 1., -3.72, .5)), TR(), bevel=.01)
    k.done(); k = K.Kit('loco_cylinders', c, root)
    for s in (1, -1):
        q = TR((s * .98, -2.62, RW + .04)) @ RX(-pi / 2); k.add(gr, lathe([(.30, -.42), (.30, .42)], 40), q, bevel=.01, tint=1.); k.add(so, lathe([(.32, -.47), (.32, -.42)], 40), q, bevel=.006); k.add(so, lathe([(.32, .42), (.32, .47)], 40), q, bevel=.006)
        for z in (-.36, 0, .36): k.add(br, lathe([(.306, z - .016), (.306, z + .016)], 40, cap=False), q, smooth=30)
        k.add(br, lathe([(0, -.60), (.05, -.59), (.09, -.55), (.24, -.53), (.29, -.50), (.29, -.47)], 36), q, smooth=40); a = np.arange(12) / 12 * tau; K.rivets(k, st, np.c_[.26 * np.cos(a), .26 * np.sin(a), np.full(12, -.518)], (0, 0, -1), .018, q); k.add(st, cyl(.06, .12, 14, z0=.47), q, bevel=.006)
        k.add(gr, prism(np.vstack([arc(.15, 0, pi, 12, (0, .26)), [(-.22, 0), (.22, 0)]]), .84, -.42), TR((s * .96, -2.62, .98)) @ RX(pi / 2), bevel=.01); k.add(br, lathe([(.12, -.02), (.10, .04), (.05, .06), (0, .065)], 20), TR((s * .96, -3.04, 1.24)) @ RX(pi / 2), smooth=40); k.add(br, cyl(.05, .1, 14), TR((s * .96, -2.2, 1.24)) @ RX(-pi / 2), bevel=.005)
        for z in (.135, -.135): k.add(st, box(.09, 1.02, .032, (s * .93, -1.63, RW + z)), bevel=.004)
        k.add(so, box(.14, .06, .44, (s * .93, -1.12, RW + .12)), bevel=.01); k.add(so, box(.5, .07, .12, (s * .7, -1.12, .98)), bevel=.01)
        for y in (-3.02, -2.22): k.add(br, tube([(s * .98, y, RW - .27), (s * .98, y, RW - .37), (s * 1.02, y - .1, RW - .42)], [.02, .018, .024], 8), smooth=60)
        k.add(D['copper'], tube(spline([(s * .5, -2.7, 2.5), (s * .82, -2.7, 2.15), (s * .9, -2.66, 1.7), (s * .92, -2.62, 1.3)], 18), .075, 14), smooth=180); k.add(br, torus(.085, .016, 20, 8), TR((s * .92, -2.63, 1.42)), smooth=180)
        k.add(so, box(.06, .14, .5, (s * .99, -.72, 1.12)), TR((s * .055, 0, 0)), bevel=.01); mark('cyl_cock_' + ('L' if s > 0 else 'R'), (s * 1.02, -3.1, RW - .42), c, root)
    k.done()
    # ---- running boards with ramps, valance, handrails, steps, little lamps
    k = K.Kit('loco_boards', c, body); path = [(0, -3.58, 1.10), (0, -3.2, 1.10), (0, -3.02, 1.14), (0, -2.35, 1.50 - .06), (0, -2.15, 1.47), (0, 1.8, 1.47)]
    for s in (1, -1):
        P = np.array(path) + (s * 1.02, 0, 0); w = .27; k.add(ir, sweep(P, [(-w, -.02), (w, -.02), (w, .02), (-w, .02)]), bevel=.006, tint=1.05); P2 = P + (s * .262, 0, -.05); k.add(D['wheel'], sweep(P2, [(-.012, -.06), (.012, -.06), (.012, .055), (-.012, .055)]), bevel=.004); k.add(br, sweep(P2 + (s * .014, 0, .068), [(-.02, -.01), (.02, -.01), (.02, .012), (-.02, .012)]), bevel=.004)
        for y in (-1.75, -.6, .9): k.add(so, prism([(0, 0), (.5, 0), (.5, -.05), (.08, -.42), (0, -.42)], .03, -.015), TR((s * .62, y, 1.45)) @ np.diag([s, 1, 1, 1.]) @ RX(pi / 2), bevel=.005)
        for y in np.arange(-1.9, 1.7, .52): K.rivets(k, br, [(s * 1.30, y, 1.42)], (s, 0, 0), .014)
        y = np.linspace(-3.15, 1.75, 7); P = np.c_[np.full(20, s * .80), np.linspace(-3.25, 1.8, 20), np.full(20, 2.36)]; k.add(br, tube(P, .018, 10), smooth=60)
        for q in y: k.add(br, sph(.034, 12, 8), TR((s * .80, q, 2.36)), smooth=180); k.add(br, tube([(s * .60, q, 2.32), (s * .80, q, 2.36)], .012, 6))
        for j, z in enumerate((.38, .70)): k.add(D['woodd'], box(.3, .26, .035, (s * 1.12, -3.28, z)), bevel=.006); k.add(so, box(.02, .03, .75, (s * 1.26, -3.28 + (j - .5) * .22, .72)), bevel=.004)
        for y in (-1.95, -1.05, -.15, .75, 1.6): m = TR((s * 1.315, y, 1.37)); k.add(br, lathe([(.035, -.02), (.04, .02), (.03, .04), (.01, .055), (0, .057)], 12), m, smooth=50); k.add(D['lampglow'], sph(.024, 10, 8), m @ TR((0, 0, -.03)), smooth=180)
    k.add(ir, box(2.5, .42, .03, (0, -3.38, 1.10)), bevel=.006)
    k.done()
    # ---- boiler
    k = K.Kit('loco_boiler', c, body); ys = [-1.95, -1.12, -.30, .52, 1.28]
    for i in range(4): a, b = ys[i], ys[i + 1]; r = RB + .004 * (i % 2); k.add(gr, lathe([(r, a), (r, b)], 72, cap=False), BM, smooth=30, tint=(1.0, .94, 1.04, .97)[i])
    k.add(gr, lathe([(RB, 1.26), (RB + .015, 1.32), (.80, 1.42), (.81, 1.86)], 72, cap=False), BM, smooth=30, tint=1.)
    for y in ys[1:4] + [1.40]: R = (RB if y < 1.3 else .795) + .012; k.add(br, lathe([(R - .01, y - .034), (R, y - .03), (R + .004, y), (R, y + .03), (R - .01, y + .034)], 72, cap=False), BM, smooth=60)
    a = np.linspace(0, tau, 49)[:-1]
    for y, R in ((-1.89, RB), (1.34, .73), (1.80, .812)): K.rivets(k, br, np.c_[R * np.cos(a), R * np.sin(a), np.full(48, y)] , np.c_[np.cos(a), np.sin(a), 0 * a], .013, BM)
    k.add(so, lathe([(.715, -2.0), (RS, -1.99), (RS, -3.26), (RS - .02, -3.30)][::-1], 72, cap=False), BM, smooth=30); k.add(br, lathe([(RS + .012, -2.03), (RS + .016, -2.0), (RS + .012, -1.96), (.70, -1.95)], 72, cap=False), BM, smooth=60)
    a = np.linspace(0, tau, 41)[:-1]
    for y in (-2.12, -2.55, -3.20): K.rivets(k, so, np.c_[RS * np.cos(a), RS * np.sin(a), np.full(40, y)], np.c_[np.cos(a), np.sin(a), 0 * a], .017, BM, tint=1.5)
    k.add(so, prism(np.vstack([[(-.62, .92), (.62, .92), (.5, 1.2)], arc(RS - .01, -.72, -pi + .72, 14, (0, ZB)), [(-.5, 1.2)]]), 1.1, -.55), TR((0, -2.62, 0)) @ RX(pi / 2), bevel=.012)
    # smokebox door, clamps, hinges
    F = TR((0, -3.30, ZB)) @ RX(pi / 2); k.add(so, lathe([(RS - .015, -.02), (RS - .02, .02), (RS - .09, .03), (RS - .10, .0)], 64, cap=False), F, smooth=30); k.add(gd, lathe([(.66, .0), (.655, .035), (.6, .055), (.4, .10), (.2, .13), (0, .14)], 64), F, smooth=50, tint=.8); k.add(br, torus(.655, .016, 64, 8), F @ TR((0, 0, .03)), smooth=180)
    for i in range(12): an = (i + .5) / 12 * tau; m = F @ RZ(an) @ TR((.69, 0, .035)); k.add(ir, box(.12, .05, .035), m, bevel=.008); k.add(st, lathe([(.02, .015), (.02, .04), (.012, .05), (0, .05)], 6), m)
    T.wreath(k, F @ TR((0, 0, .075)), .47, br, D['berry'], 96, .10, 2, .055); K.rivets(k, br, np.c_[.6 * np.cos(a), .6 * np.sin(a), np.full(40, .058)], (0, 0, 1), .012, F)
    # ---- headlamp
    H = F @ TR((0, 0, .10)); k.add(br, lathe([(.20, -.02), (.225, .03), (.225, .26), (.25, .28), (.262, .31), (.262, .35), (.245, .37), (.225, .36), (.215, .34)], 48, cap=False), H, smooth=35); k.add(st, lathe([(.21, .30), (.17, .16), (.09, .08), (0, .06)], 32, cap=False), H, smooth=180, tint=1.4); k.add(D['headlamp'], lathe([(0, .10), (.055, .13), (.07, .19), (.045, .25), (0, .27)], 16), H, smooth=180); k.add(D['glass'], lathe([(.222, .335), (.20, .352), (.17, .345), (.15, .362), (.11, .356), (.09, .37), (0, .378)], 40, cap=False), H, smooth=60)
    k.add(br, lathe([(.07, 0), (.07, .05), (.10, .06), (.05, .12), (.05, .15), (.08, .17), (0, .2)], 16), TR((0, -3.52, ZB + .225)), smooth=45); [k.add(br, tube([(s * .2, -3.38, ZB - .16), (s * .16, -3.36, ZB - .1)], .016, 6)) for s in (1, -1)]
    k.done(); mark('headlamp', (0, -3.80, ZB), c, body)
    # ---- on top of the boiler
    k = K.Kit('loco_mounts', c, body); fy = -2.68; k.add(so, lathe([(.40, 2.60), (.36, 2.76), (.29, 2.86), (.215, 2.98), (.18, 3.15), (.172, 3.35), (.19, 3.6), (.245, 3.86), (.34, 4.10), (.42, 4.24)], 48, cap=False), TR((0, fy, 0)), smooth=50, tint=1.1)
    k.add(br, lathe([(.415, 4.215), (.45, 4.225), (.465, 4.26), (.45, 4.30), (.43, 4.325), (.40, 4.31), (.385, 4.27)], 48, cap=False), TR((0, fy, 0)), smooth=60); k.add(so, lathe([(.39, 4.29), (.30, 4.05), (.17, 3.7), (.15, 3.4), (0, 3.4)], 40, cap=False), TR((0, fy, 0)), smooth=60, tint=.3); [k.add(br, lathe([(r - .01, z - .03), (r + .008, z - .022), (r + .012, z), (r + .008, z + .022), (r - .01, z + .03)], 40, cap=False), TR((0, fy, 0)), smooth=60) for r, z in ((.182, 3.12), (.196, 3.62))]
    for i in range(16): an = i / 16 * tau; k.add(br, T.leaf(.13, .075, -.15), TR((.44 * math.cos(an), fy + .44 * math.sin(an), 4.29), (0, 0, an)) @ RY(-1.25), smooth=60); k.add(br, sph(.014, 8, 6), TR((.475 * math.cos(an + .196), fy + .475 * math.sin(an + .196), 4.30)), smooth=180)
    a = np.arange(16) / 16 * tau; K.rivets(k, so, np.c_[.355 * np.cos(a), .355 * np.sin(a) + fy, np.sqrt(np.maximum(RS**2 - (.355 * np.cos(a))**2, 0)) + ZB + .03], (0, 0, 1), .016, tint=1.6)
    def dome(y, mt_, r, h, lid=None): k.add(mt_, lathe([(r * 1.5, ZB + RB * .80), (r * 1.22, ZB + RB + .02), (r * 1.02, ZB + RB + .10), (r, ZB + RB + .18), (r, ZB + RB + h * .62), (r * .93, ZB + RB + h * .8), (r * .7, ZB + RB + h * .93), (r * .3, ZB + RB + h), (0, ZB + RB + h * 1.01)], 44, cap=False), TR((0, y, 0)), smooth=60, tint=1.05); k.add(br, torus(r * 1.01, .014, 40, 8), TR((0, y, ZB + RB + h * .62)), smooth=180)
    dome(-.72, br, .29, .58); k.add(br, lathe([(.05, 0), (.03, .03), (.05, .07), (.03, .12), (.0, .17)], 14), TR((0, -.72, ZB + RB + .575)), smooth=60); dome(.12, gr, .24, .46); k.add(br, lathe([(.12, 0), (.125, .03), (.04, .05), (.045, .09), (0, .11)], 20), TR((0, .12, ZB + RB + .44)), smooth=40)
    for s in (1, -1):
        k.add(D['copper'], tube(spline([(s * .2, .12, ZB + RB + .12), (s * .5, .02, ZB + .58), (s * .73, -.3, ZB + .12), (s * .74, -.42, 1.55), (s * .66, -.5, 1.2), (s * .62, -.55, .2)], 34), .02, 8), smooth=180); k.add(D['copper'], tube(spline([(s * .25, -.72, ZB + RB + .1), (s * .6, -.8, ZB + .5), (s * .80, -1.2, ZB + .1), (s * .82, -2.0, ZB - .1), (s * .84, -2.45, 1.75)], 34), .034, 10), smooth=180)
        k.add(D['copper'], tube(spline([(s * .74, 1.8, 1.95), (s * .78, .9, 1.9), (s * .76, .2, 1.86), (s * .73, -.9, 1.94), (s * .70, -1.05, 2.0)], 30), .024, 8), smooth=180); k.add(br, lathe([(.05, -.05), (.06, -.03), (.06, .03), (.05, .05)], 14), TR((s * .71, -1.05, 2.0)) @ RY(s * pi / 2), bevel=.005)
    # safety valves, whistle, air pump, reach rod
    k.add(br, box(.36, .24, .1, (0, 1.05, ZB + RB + .03)), bevel=.02)
    for x in (-.1, .1): k.add(br, lathe([(.055, 0), (.05, .12), (.035, .16), (.05, .2), (.065, .25), (.03, .26), (.015, .34), (0, .35)], 16), TR((x, 1.05, ZB + RB + .07)), smooth=45)
    k.add(br, lathe([(.03, 0), (.025, .16), (.05, .18), (.05, .2), (.02, .21), (.02, .23), (.052, .24), (.052, .44), (.03, .48), (.012, .5), (0, .53)], 16), TR((.16, 1.45, ZB + .78)), smooth=45); k.add(br, tube([(.16, 1.45, ZB + .95), (.26, 1.6, ZB + .98), (.3, 1.85, ZB + .9)], .012, 6), smooth=60); mark('whistle', (.16, 1.45, ZB + 1.3), c, body); mark('safety_valve', (0, 1.05, ZB + RB + .45), c, body)
    for z, r, h in ((1.62, .13, .26), (1.95, .15, .28)): k.add(gr if z < 1.8 else so, lathe([(r, 0), (r, h)], 24), TR((1.0, .55, z)), bevel=.012); [k.add(br, lathe([(r + .012, q - .012), (r + .012, q + .012)], 24, cap=False), TR((1.0, .55, z)), smooth=30) for q in (.05, h - .05)]
    k.add(st, cyl(.03, .1, 10), TR((1.0, .55, 1.87))); k.add(br, lathe([(.06, 0), (.05, .05), (.02, .06), (.02, .1), (0, .1)], 14), TR((1.0, .55, 2.23)), smooth=45); k.add(D['copper'], tube(spline([(1.0, .55, 2.3), (1.0, .8, 2.42), (.86, 1.2, 2.44), (.8, 1.85, 2.4)], 20), .018, 8), smooth=180)
    k.add(st, tube([(-1.02, 1.85, 1.95), (-1.02, -.60, 1.40)], .02, 8)); k.add(so, box(.04, .1, .3, (-1.02, -.62, 1.32)), bevel=.008)
    # bell
    by = -1.62
    for s in (1, -1): k.add(br, tube(spline([(s * .15, by, ZB + RB - .04), (s * .24, by, ZB + RB + .12), (s * .23, by, ZB + RB + .32), (s * .19, by, ZB + RB + .42)], 14), [.03] * 7 + [.02] * 7, 8), smooth=180)
    k.add(br, tube([(-.24, by, ZB + RB + .40), (.24, by, ZB + RB + .40)], .017, 8)); k.done()
    k = K.Kit('bell', c, body, (0, by, ZB + RB + .40)); k.add(br, lathe([(0, -.24), (.03, -.24), (.03, -.2), (.13, -.27), (.165, -.29), (.17, -.275), (.135, -.22), (.10, -.12), (.085, -.05), (.05, -.02), (0, -.015)], 28), smooth=60, tint=1.15); k.add(br, box(.05, .04, .05, (0, 0, 0)), bevel=.008); o = k.one(); root['bell'] = .15; drv(o, 'rotation_euler', 'b*sin(d*2.1)', root, idx=0, extra=[('b', root, 'bell')])
    mark('funnel_top', (0, fy, 4.36), c, body); mark('plough', (0, -4.6, .1), c, root)
    cab_shell(c, root, body)
    # ---- snow, garland
    k = K.Kit('loco_snow', c, body); sn = D['snow']
    for s in (1, -1):
        K.snow_ledge(k, sn, .26, 3.7, .05, TR((s * 1.14, -.15, 1.49)), seed=s + 2, cover=.62, res=.045); K.snow_ledge(k, sn, .34, .40, .06, TR((s * 1.05, -3.38, 1.12)), seed=s + 5, cover=.8); K.snow_ledge(k, sn, .26, .2, .035, TR((s * 1.12, -3.28, .72)), seed=s + 7); K.snow_ledge(k, sn, .26, .2, .035, TR((s * 1.12, -3.28, .40)), seed=s + 9)
    K.snow_ledge(k, sn, 2.4, .13, .05, TR((0, -3.60, 1.125)), seed=3, cover=.7); K.snow_ledge(k, sn, .3, .3, .04, TR((0, .12, ZB + RB + .43)), seed=4, cover=.35)
    for s in (1, -1):
        def fn(u, v, s=s): x = s * (.06 + 1.2 * u); z = .95 - .10 * u + .08 * v; d = .62 * (1 - u)**1.05 + .34 * (1 - (z - .07) / (1.02 - .12 * u)).clip(0, 1)**1.7 - .1; return np.c_[x, -3.72 - d - .02 - .06 * (1 - v), z - .12 * (1 - v)], np.array([[0, -.6, .8]])
        K.snow_patch(k, sn, fn, 30, 8, .07, .62, s + 11, 3., edge=.12)
    k.done(); k = K.Kit('loco_garland', c, body)
    for s in (1, -1):
        for i in range(5): y0 = -1.9 + i * .74; T.garland(k, D, T.swag((s * .815, y0, 2.35), (s * .815, y0 + .74, 2.35), .16), .062, 380, i + (s > 0) * 9, 5., 4.)
    k.done(); L.light('SPOT', 'RAIL_headlamp', (0, -3.74, ZB), (0, -40, .6), 2600, '#ffd08a', .1, angle=34, blend=.7, c=c, parent=body, vol=.6); L.light('POINT', 'RAIL_headglow', (0, -3.95, ZB), power=14, col='#ffc070', size=.12, c=c, parent=body)
def cab_shell(c, root, body):
    """Outer cab: the CAB collection carries its own inner lining, so both can be shown together."""
    k = K.Kit('loco_cab', c, body); br, gr, wd, so = D['brass'], D['green'], D['varnish'], D['soot']; X, y0, y1, zf = 1.27, 1.80, 3.42, 1.15
    k.add(so, box(2.56, 1.72, .07, (0, 2.62, zf - .045)), bevel=.008)
    for s in (1, -1):
        W = TR((s * X, 0, 0)) @ YZ if s > 0 else TR((s * X, 0, 0)) @ np.diag([-1., 1, 1, 1]) @ YZ       # local x=y world, y=z world, z=outward
        k.add(gr, box(1.12, 1.02, .035, (y0 + .56, .92 + .51, 0)), W, bevel=.006, tint=1.); k.add(br, box(1.16, .045, .06, (y0 + .56, 1.955, .012)), W, bevel=.012); k.add(br, box(1.14, .03, .05, (y0 + .56, .94, .01)), W, bevel=.008); lined(k, W @ TR((y0 + .56, 1.43, .02)), .96, .84, .09); T.posthorn(k, br, W @ TR((y0 + .60, 1.40, .03)), .46)
        w, h = .80, .92; cx = y0 + .56; k.add(wd, prism([(p[0] + cx, p[1] + 1.98) for p in T.arch_fill(w, h, 1.18, k_=.6)], .035, -.0175), W, bevel=.004); [k.add(wd, box(.16, 1.18, .035, (cx + q * (w / 2 + .08), 1.98 + .59, 0)), W, bevel=.004) for q in (-1, 1)]
        P = [(p[0] + cx, p[1] + 1.98) for p in T.arch(w, h, k_=.6)]; T.frame_path(k, br, P, W @ TR((0, 0, .012)), .035, .05, bevel=.006); k.add(wd, box(.03, h - .02, .03, (cx, 1.98 + h / 2 - .01, 0)), W, bevel=.005); k.add(D['glass'], prism(P, .004, -.006), W); k.add(D['leatherd'], box(.7, .05, .10, (cx, 1.985, -.03)), W, bevel=.02)
        k.add(wd, box(.07, 2.1, .05, (y1 - .03, 1.12 + 1.05, -.0)), W, bevel=.01); k.add(wd, box(1.68, .12, .05, (y0 + .82, 3.17, 0)), W, bevel=.01); [k.add(wd, prism(np.vstack([[(0, 0), (.02, 0)], arc(.22, pi / 2, pi, 8, (.24, -.24))[::1], [(0, -.26)]]), .03, -.015), W @ TR((y1 - .06, 3.12, 0)) @ np.diag([-1., 1, 1, 1]), bevel=.004)]
        for yy in (2.98, y1 + .02): k.add(br, tube([(s * (X + .06), yy, 1.25), (s * (X + .06), yy, 2.45)], .017, 10), smooth=60); [k.add(br, tube([(s * (X - .01), yy, z), (s * (X + .06), yy, z)], .015, 6)) for z in (1.3, 2.4)]
        for j, z in enumerate((.36, .66, .94)): k.add(D['woodd'], box(.28, .42, .035, (s * (1.16), 3.2, z)), bevel=.006); 
        for q in (-.2, .2): k.add(so, box(.03, .035, .85, (s * 1.22, 3.2 + q, .74)), bevel=.005)
        k.add(gr, box(.03, .5, .2, (s * 1.262, 3.2, 1.05)), bevel=.004)
    # front wall with round spectacles
    for s in (1, -1):
        half(k, gr, s, y0); T.frame_path(k, br, arc(.215, 0, tau, 33)[:-1], TR((s * .93, y0 - .02, 2.62)) @ RX(pi / 2), .04, .06, bevel=.008); k.add(D['glass'], prism(arc(.21, 0, tau, 33)[:-1], .005), TR((s * .93, y0, 2.62)) @ RX(pi / 2))
    k.add(br, lathe([(.815, -.03), (.85, -.02), (.85, .02), (.815, .03)], 60, cap=False), TR((0, y0 - .04, ZB)) @ RX(pi / 2), smooth=40)
    # roof
    n = 25; a = np.linspace(-1, 1, n); Rf = np.c_[a * 1.44, 3.20 + .42 * np.sqrt(np.clip(1 - (a * .985)**2, 0, 1))]; q = np.vstack([Rf, Rf[::-1] - np.c_[a[::-1] * .02, np.full(n, .045)]]); k.add(so, prism(q, 2.12, -1.06), TR((0, 2.66, 0)) @ RX(pi / 2), smooth=40, bevel=0, tint=.95)
    for y in (1.64, 2.3, 3.0, 3.68): k.add(br if y in (1.64, 3.68) else so, sweep(np.c_[Rf[:, 0], np.full(n, y), Rf[:, 1] + .008], [(-.025, -.012), (.025, -.012), (.025, .014), (-.025, .014)], up=(0, .001, 1)), bevel=.004)
    k.add(so, box(.7, .55, .07, (0, 2.6, 3.665)), bevel=.015); k.add(br, lathe([(.05, 0), (.05, .12), (.1, .14), (.02, .2), (0, .2)], 14), TR((0, 3.1, 3.62)), smooth=40); [T.lantern(k, D, TR((s * 1.33, 1.72, 3.17)), .15) for s in (1, -1)]; k.done()
    k = K.Kit('loco_cab_inside', c, body); k.add(so, lathe([(.80, 0), (.80, .05), (.6, .07), (0, .08)], 40), TR((0, y0 + .02, ZB)) @ RX(-pi / 2), smooth=40); k.add(D['coalglow'], prism(K.rrect(.36, .26, .1), .02), TR((0, y0 + .13, 1.62)) @ RX(-pi / 2)); k.done()
    k = K.Kit('loco_cab_snow', c, body)
    def fn(u, v): x = (u - .5) * 2.8; h = np.sqrt(np.clip(1 - (x / 1.462)**2, 0, 1)); nx = x / 1.44**2 * .42 / np.maximum(h, .12); nn = np.c_[nx, 0 * x, np.ones(len(x))]; return np.c_[x, 1.64 + v * 2.06, 3.205 + .42 * h], nn / np.linalg.norm(nn, axis=1)[:, None]
    K.snow_patch(k, D['snow'], fn, 48, 36, .13, .80, 5, 1.5, edge=.07); k.done(); L.light('POINT', 'RAIL_cabfill', (0, 2.6, 2.0), power=26, col='#ff9a48', size=.2, c=c, parent=body); mark('cab_door_R', (-1.3, 3.2, 1.15), c, body); mark('cab_door_L', (1.3, 3.2, 1.15), c, body)
def half(k, mat, s, y):
    """Half of the cab front: boiler cut-out and a round window hole (built as strips round the hole so there is no overlap)."""
    n = 32; a = np.linspace(0, tau, n + 1)[:-1]; cx, cz, r = .93, 2.62, .215; ring_ = np.c_[cx + r * np.cos(a), cz + r * np.sin(a)]; O = []
    for t in a:                                                   # ray to the outer outline of the half wall
        d = np.array([math.cos(t), math.sin(t)]); lim = [((1.26 - cx) / d[0]) if d[0] > 1e-6 else 9, ((cx * -1) / d[0]) if d[0] < -1e-6 else 9, ((1.5 - cz) / d[1]) if d[1] < -1e-6 else 9]
        for u in np.linspace(.22, 1.6, 140):
            x, z = cx + d[0] * u, cz + d[1] * u
            if x**2 + (z - ZB)**2 < .80**2 or z > 3.17 + .42 * math.sqrt(max(0, 1 - (x / 1.46)**2)): lim.append(u); break
        O.append((cx + d[0] * min(lim), cz + d[1] * min(lim)))
    O = np.array(O); V = np.vstack([np.c_[ring_[:, 0], np.full(n, y - .018), ring_[:, 1]], np.c_[O[:, 0], np.full(n, y - .018), O[:, 1]], np.c_[ring_[:, 0], np.full(n, y + .018), ring_[:, 1]], np.c_[O[:, 0], np.full(n, y + .018), O[:, 1]]]); i = np.arange(n); j = (i + 1) % n; k.add(mat, (V, [np.stack([i, i + n, j + n, j], -1), np.stack([i + 2 * n, j + 2 * n, j + 3 * n, i + 3 * n], -1), np.stack([i, j, j + 2 * n, i + 2 * n], -1), np.stack([i + n, i + 3 * n, j + 3 * n, j + n], -1)]), np.diag([-1. if s < 0 else 1., 1, 1, 1]), smooth=20, tint=1.)

# ==================== tender and carriages
def bogie(c, root, name, y, R=.40, wb=1.5):
    e = C.empty('RAIL_' + name, (0, y, 0), c, root, .4); k = K.Kit(name + '_frame', c, e); so, ir, br = D['soot'], D['iron'], D['brass']
    for i in (-1, 1): wheelset(f'{name}_w{i}', c, root, e, i * wb / 2, R, 8, spoke=.03, z=R)
    for s in (1, -1):
        p = [(-wb / 2 - .2, R + .10), (-wb / 2 - .1, R + .17), (-.42, R + .17), (-.28, R + .02), (.28, R + .02), (.42, R + .17), (wb / 2 + .1, R + .17), (wb / 2 + .2, R + .10), (wb / 2 + .16, R - .02), (.42, R - .02), (.24, R - .16), (-.24, R - .16), (-.42, R - .02), (-wb / 2 - .16, R - .02)]
        k.add(so, prism(p, .06, s * .84 - .03), YZ, bevel=.012, tint=1.3)
        for i in (-1, 1): k.add(ir, box(.17, .22, .24, (s * .86, i * wb / 2, R)), bevel=.02); k.add(br, lathe([(.07, 0), (.06, .02), (0, .035)], 12), TR((s * .945, i * wb / 2, R)) @ RY(s * pi / 2), smooth=50)
        for i in range(5): k.add(ir, box(.09, .74 - i * .12, .018, (s * .84, 0, R + .06 + i * .02)), bevel=.004)
        for i in (-.13, .13): k.add(D['steel'], tube(np.c_[.05 * np.cos(np.linspace(0, 9 * tau, 90)) + s * .84, .05 * np.sin(np.linspace(0, 9 * tau, 90)) + i, np.linspace(R - .12, R + .05, 90)], .009, 5), smooth=180)
    k.add(so, box(1.7, .34, .13, (0, 0, R + .12)), bevel=.015); k.done(); return e
def beam_end(k, y, s, m=None):
    """Buffer beam at an end (s = -1 front, +1 rear) with buffers, hook and hose."""
    k.add(D['woodd'], box(2.4, .12, .30, (0, y, .92)), m, bevel=.012)
    for x in (.88, -.88): k.add(D['soot'], lathe([(.10, 0), (.10, .03), (.06, .05), (.055, .15)], 16), TR((x, y + s * .06, .94)) @ RX(-s * pi / 2), smooth=40); k.add(D['steel'], lathe([(.035, .14), (.035, .19), (.14, .2), (.15, .215), (0, .23)], 20), TR((x, y + s * .06, .94)) @ RX(-s * pi / 2), smooth=40)
    k.add(D['steel'], tube(spline([(0, y, .92), (0, y + s * .2, .93), (0, y + s * .24, .85), (0, y + s * .17, .80)], 12), .022, 7), smooth=180); k.add(D['soot'], tube(spline([(.35, y, .95), (.36, y + s * .14, .9), (.30, y + s * .2, .7), (.2, y + s * .24, .62)], 14), .024, 7), smooth=180)
GL = []
def drop(c, parent, pts, seed=0, sc=1.):
    """Put library gifts at points [(x, y, z)] as linked copies."""
    r = np.random.default_rng(seed)
    for p in pts: o, _ = GL[r.integers(len(GL))]; q = C.inst(o, p, (0, 0, r.uniform(0, 6.28)), sc * r.uniform(.85, 1.15), c, 'RAIL_parcel', parent)
def rocks(k, mat, pts, rs, seed=0, tint=None):
    """Angular lumps (coal)."""
    r = np.random.default_rng(seed); V0, F = sph(1., 7, 5)
    for p, q in zip(pts, rs): v = V0 * (1 + r.uniform(-.28, .28, (len(V0), 1))); k.add(mat, (v, F), TR(p, r.uniform(0, 6, 3), tuple(q * r.uniform(.75, 1.25, 3))), smooth=20, tint=tint)
def tender(y):
    c, root, body = vehicle('TENDER', 'TENDER', y); br, gr, so = D['brass'], D['green'], D['soot']; bogie(c, root, 'TENDER_BOGIE_F', -.95, .36, 1.15); bogie(c, root, 'TENDER_BOGIE_R', .95, .36, 1.15); k = K.Kit('tender', c, body)
    k.add(so, box(2.3, 3.6, .14, (0, 0, .95)), bevel=.01); beam_end(k, 1.80, 1); k.add(D['woodd'], box(2.4, .1, .24, (0, -1.80, .92)), bevel=.01); L0, zt = 3.5, 2.08
    for s in (1, -1):
        W = TR((s * 1.18, 0, 0)) @ (YZ if s > 0 else np.diag([-1., 1, 1, 1]) @ YZ); k.add(gr, box(L0, zt - 1.02, .04, (0, (zt + 1.02) / 2, 0)), W, bevel=.008, tint=1.); [lined(k, W @ TR((q * .85, 1.55, .023)), 1.5, .82, .1) for q in (-1, 1)]; T.posthorn(k, br, W @ TR((-.85, 1.53, .03)), .44); T.wreath(k, W @ TR((.85, 1.55, .03)), .22, br, D['berry'], 44, .07, 5, .035)
        P = np.array([(s * 1.18, q, zt) for q in np.linspace(-L0 / 2, L0 / 2, 12)]); k.add(gr, sweep(P, [(0, 0), (.03, 0), (.06, .10), (.13, .17), (.11, .19), (.03, .12)] if s < 0 else [(0, 0), (-.03, 0), (-.06, .10), (-.13, .17), (-.11, .19), (-.03, .12)]), smooth=40, tint=1.06); k.add(br, tube(P + (s * .12, 0, .185), .018, 8), smooth=60)
        for q in np.linspace(-1.68, 1.68, 24): K.rivets(k, gr, [(q, z, .02) for z in (1.07, 2.03)], (0, 0, 1), .012, W, tint=1.35)
        k.add(br, box(L0, .035, .05, (0, 1.03, .01)), W, bevel=.008); [k.add(D['woodd'], box(.26, .3, .03, (s * 1.12, -1.55, z)), bevel=.006) for z in (.42, .70)]; [k.add(br, tube([(s * 1.24, q, 1.2), (s * 1.24, q, 2.1)], .016, 8)) for q in (-1.72, 1.72)]; T.lantern(k, D, TR((s * 1.0, 1.72, 2.62)), .17); k.add(br, tube(spline([(s * 1.0, 1.72, 2.05), (s * 1.0, 1.82, 2.4), (s * 1.0, 1.78, 2.62), (s * 1.0, 1.72, 2.60)], 14), .014, 7), smooth=180)
    k.add(gr, box(2.36, .04, 1.06, (0, L0 / 2, 1.55)), bevel=.008); k.add(gr, box(2.36, .04, 1.25, (0, -L0 / 2, 1.62)), bevel=.008, tint=.9); k.add(D['woodd'], box(2.3, .05, .75, (0, .35, 2.1)), bevel=.008); k.add(so, box(2.3, 1.4, .05, (0, 1.05, 1.98)), bevel=.004)
    for i in range(5): k.add(br, tube([(-.25, 1.79, 1.1 + i * .2), (.25, 1.79, 1.1 + i * .2)], .012, 6))
    g = np.random.default_rng(4); n = 420; x, yy = g.uniform(-1.1, 1.1, n), g.uniform(-1.68, .3, n); rocks(k, D['coal'], np.c_[x, yy, 1.95 + .42 * (1 - (x / 1.25)**2) * (1 - ((yy + .7) / 1.25)**2) + g.uniform(-.05, .05, n)], g.uniform(.05, .13, n), 2); k.add(D['coal'], K.surf(lambda u, v: np.c_[(u - .5) * 2.3, -1.72 + v * 2.05, 1.88 + .42 * (1 - ((u - .5) * 1.84)**2) * (1 - ((v * 2.05 - 1.02) / 1.25)**2)], 16, 16), smooth=30, tint=.6)
    for i, (a, b, z, s) in enumerate([(-.8, .75, 2., .62), (-.15, .72, 2., .7), (.5, .78, 2., .6), (.9, .8, 2., .5), (-.75, 1.35, 2., .55), (.75, 1.38, 2., .6), (-.1, 1.0, 2.45, .5)]): G.sack(k, TR((a, b, z), (g.uniform(-.12, .12), g.uniform(-.12, .12), i)), s, i)
    k.add(D['steel'], sweep([(1.0, -1.70, 2.0), (1.02, -1.6, 2.25), (1.04, -1.5, 2.5)], [(-.12, 0), (.12, 0), (.12, .012), (-.12, .012)], up=(0, 1, 0)), bevel=.003); k.done(); k = K.Kit('tender_snow', c, body); [K.snow_ledge(k, D['snow'], .13, 3.4, .06, TR((s * 1.27, 0, 2.27)), seed=s + 3, cover=.8, res=.04) for s in (1, -1)]
    K.snow_ledge(k, D['snow'], 2.2, .8, .07, TR((0, 1.15, 2.02)), seed=8, cover=.55); K.snow_ledge(k, D['snow'], 1.8, 1.4, .09, TR((0, -.7, 2.34)), seed=9, cover=.28); k.done(); drop(c, body, [(-.3, 1.45, 2.01), (.2, 1.42, 2.01), (.45, 1.5, 2.01), (-.4, .95, 2.42), (.35, .62, 2.6), (.25, 1.5, 2.25), (-1.0, 1.05, 2.0), (1., 1.1, 2.0)], 5); return root
def coach_wall(k, D_, W, x0, x1, bays, low, up, door=None):
    """Side or end wall in a W frame (local x along the wall, y up, z out). bays = [(centre, width)]; door = index left open."""
    zs, zw, zt = 1.02, 1.95, 3.0; wd = D['varnish']; r = np.random.default_rng(int(abs(x0) * 10)); wh = .84; op = [(a - w / 2 - .06, a + w / 2 + .06) for i, (a, w) in enumerate(bays) if i == door]
    x = x0
    while x < x1 - .02:
        w = min(.118, x1 - x); cx = x + w / 2
        if not any(a < cx < b for a, b in op): k.add(low, box(w - .003, zw - zs, .03, (cx, (zw + zs) / 2, 0)), W, bevel=.005, tv=.1)
        x += .118
    ed = [x0] + [q for i, (a, w) in enumerate(bays) for q in ((a - w / 2, a + w / 2))] + [x1]
    for a, b in zip(ed[::2], ed[1::2]):
        if b - a > .02: k.add(up, box(b - a, zt - zw, .032, ((a + b) / 2, (zt + zw) / 2, 0)), W, bevel=.004, tint=1.)
        if b - a > .1: lined(k, W @ TR(((a + b) / 2, 2.42, .018)), b - a - .05, .74, .03, 'gold', .008, .004)
    for i, (a, w) in enumerate(bays):
        k.add(up, prism([(p[0] + a, p[1] + zw) for p in T.arch_fill(w, wh, zt - zw, k_=.45)], .032, -.016), W, bevel=.003, tint=1.)
        if i == door: continue
        window(k, W @ TR((a, zw, 0)), w, wh)
    for z, h, d, mt_ in ((zw, .06, .07, wd), (zs + .03, .07, .06, wd), (zt - .10, .025, .05, D['gold']), (zt - .02, .09, .10, wd)):
        for a, b in ([(x0, x1)] if not op or z > 2.8 else [(x0, op[0][0]), (op[0][1], x1)]): k.add(mt_, box(b - a, h, d, ((a + b) / 2, z, .012)), W, bevel=.012)
def window(k, W, w, h, k_=.45, bars=True):
    P = T.arch(w, h, k_=k_); T.frame_path(k, D['varnish'], P, W @ TR((0, 0, .016)), .045, .05, bevel=.008); k.add(D['glass'], prism(P, .004, -.004), W); k.add(D['varnish'], box(w + .1, .04, .09, (0, -.01, .03)), W, bevel=.01)
    if bars: k.add(D['varnish'], box(.022, h - .02, .024, (0, h / 2, 0)), W, bevel=.004); k.add(D['varnish'], box(w, .022, .024, (0, h * .62, 0)), W, bevel=.004)
def carriage(cn, name, y, low, up, end=False, seed=1):
    c, root, body = vehicle(cn, name, y); root['door_side'] = 0.; root['door_rear'] = 0.; br, so, wd = D['brass'], D['soot'], D['varnish']; Y0, Y1 = (-4.05, 4.05) if not end else (-4.05, 2.85); H = 1.24; g = np.random.default_rng(seed); Lb, cy = Y1 - Y0, (Y0 + Y1) / 2; bogie(c, root, name + '_BOGIE_F', -2.65); bogie(c, root, name + '_BOGIE_R', 2.65)
    k = K.Kit(name + '_under', c, body); k.add(so, box(2.3, 8.1, .1, (0, 0, .97)), bevel=.01); beam_end(k, -4.05, -1); beam_end(k, 4.07, 1)
    for s in (1, -1):
        k.add(so, box(.08, 8.0, .2, (s * 1.02, 0, .90)), bevel=.01, tint=1.3); k.add(D['steel'], tube([(s * 1.0, -1.8, .82), (s * 1.0, -.8, .52), (s * 1.0, .8, .52), (s * 1.0, 1.8, .82)], .018, 7)); [k.add(so, box(.05, .05, .32, (s * 1.0, q, .68)), bevel=.006) for q in (-.8, .8)]; k.add(D['woodd'], box(.5, .9, .3, (s * .72, 0, .66)), bevel=.02); [k.add(br, box(.02, .06, .08, (s * .98, q, .70)), bevel=.004) for q in (-.25, .25)]
    k.done(); k = K.Kit(name + '_body', c, body); nb = 6 if not end else 5; w = .70; sp = Lb / nb; bays = [(Y0 + (i + .5) * sp, w) for i in range(nb)]; di = nb // 2; bays[di] = (bays[di][0], .92)
    for s in (1, -1): W = TR((s * H, 0, 0)) @ (YZ if s > 0 else np.diag([-1., 1, 1, 1]) @ YZ); coach_wall(k, D, W, Y0, Y1, bays, low, up, door=di); [k.add(wd, box(.07, 2.0, .07, (q, 2.01, .01)), W, bevel=.012) for q in (Y0 + .03, Y1 - .03)]; T.posthorn(k, br, W @ TR((bays[1][0], 1.50, .03)), .42) if not end else T.posthorn(k, br, W @ TR((bays[3][0], 1.50, .03)), .42); [T.lantern(k, D, TR((s * 1.42, q, 2.86)), .15) for q in (Y0 + .12, bays[di][0] - .62)]
    XZ = np.array([[1, 0, 0, 0], [0, 0, 1., 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    for q, s in ((Y0, -1), (Y1, 1)): W = TR((0, q, 0)) @ np.diag([1, float(s), 1, 1]) @ XZ; coach_wall(k, D, W, -H, H, [(-.84, .42), (0, .82), (.84, .42)], low, up, door=1 if (end and s > 0) else None); k.add(up, prism([(-H, 3.0), (H, 3.0), (.66, 3.42), (.66, 3.66), (-.66, 3.66), (-.66, 3.42)], .03, -.015), W, bevel=.004)
    # roof: lower curves, clerestory with little lit panes, upper curve
    ye = Y1 + (1.30 if end else .12); L1 = ye - Y0 + .12; cm = TR((0, (ye + Y0 - .12) / 2, 0)) @ RX(pi / 2); a = np.linspace(0, 1, 12); lw = np.c_[1.40 - .76 * a, 2.98 + .46 * np.sin(a * pi / 2)]; tp = np.c_[np.linspace(-.78, .78, 17), 3.70 + .16 * (1 - (np.linspace(-1, 1, 17))**2)]
    for s in (1, -1): q = lw * (s, 1); k.add(so, prism(np.vstack([q, (q - (0, .045))[::-1]]), L1, -L1 / 2), cm, smooth=40, tint=1.15)
    k.add(so, prism(np.vstack([tp, (tp - (0, .045))[::-1]]), L1, -L1 / 2), cm, smooth=40, tint=1.15)
    for s in (1, -1):
        W = TR((s * .65, 0, 0)) @ (YZ if s > 0 else np.diag([-1., 1, 1, 1]) @ YZ); n = int(L1 / .55); k.add(wd, box(L1, .05, .05, (cy + (.6 if end else 0), 3.45, 0)), W, bevel=.008); k.add(wd, box(L1, .05, .05, (cy + (.6 if end else 0), 3.67, 0)), W, bevel=.008); [k.add(wd, box(.05, .24, .045, (Y0 - .06 + i * L1 / n, 3.56, 0)), W, bevel=.006) for i in range(n + 1)]; k.add(D['winglow'], box(L1 - .1, .2, .01, (cy + (.6 if end else 0), 3.56, -.02)), W)
        k.add(br, tube([(s * 1.41, Y0 - .1, 2.985), (s * 1.41, ye, 2.985)], .02, 8), smooth=60); T.garland(k, D, np.vstack([T.swag((s * 1.42, Y0 + i * Lb / 6, 2.95), (s * 1.42, Y0 + (i + 1) * Lb / 6, 2.95), .17, 9)[(0 if i == 0 else 1):] for i in range(6)]), .055, 260, seed + (s > 0), 3.2, 3.)
    for i in range(4): k.add(so, lathe([(.05, 0), (.05, .10), (.10, .12), (.02, .19), (0, .19)], 12), TR((0, Y0 + 1 + i * (Lb - 2) / 3, 3.85)), smooth=40)
    if end: k.add(up, prism([(-.66, 3.40), (.66, 3.40), (.78, 3.69), (0, 3.86), (-.78, 3.69)], .03, -.015), TR((0, ye - .06, 0)) @ RX(pi / 2), bevel=.004); [k.add(wd, prism(np.vstack([lw * (s, 1), [(s * .64, 3.0)]]), .03, -.015), TR((0, ye - .06, 0)) @ RX(pi / 2), bevel=.004) for s in (1, -1)]
    # inside: warm lit partition with shelves, sacks and parcels in silhouette
    k.add(D['winglow'], box(.02, Lb - .2, 1.9, (0, cy, 2.05))); k.add(D['woodd'], box(2.4, Lb - .1, .04, (0, cy, 1.04)))
    for s in (1, -1):
        for q0, q1 in ((Y0 + .05, bays[di][0] - .5), (bays[di][0] + .5, Y1 - .05)): k.add(D['winglow'], box(.01, q1 - q0, 1.0, (s * (H - .30), (q0 + q1) / 2, 2.44)), tint=1.); k.add(D['woodd'], box(.01, q1 - q0, .9, (s * (H - .03), (q0 + q1) / 2, 1.49)))
        for i, (b_, w_) in enumerate(bays):
            if i != di: k.add(D['woodd'], box(.12, w_ * g.uniform(.3, .6), g.uniform(.12, .3), (s * (H - .2), b_ + g.uniform(-.12, .12), 2.05)), tint=.5)
        for z in (1.62, 2.2): k.add(D['woodd'], box(.34, Lb - 1.4, .03, (s * .2, cy, z)))
        for i in range(9): k.add(D['woodd'], box(g.uniform(.15, .3), g.uniform(.15, .45), g.uniform(.12, .4), (s * .24, Y0 + .6 + i * (Lb - 1.2) / 8, g.choice([1.8, 2.36]))), TR(), tint=.7)
    [G.sack(k, TR((q[0], q[1], 1.06)), .6, i) for i, q in enumerate([(.7, Y0 + .8), (-.7, Y0 + 1.), (.75, Y1 - .7), (-.75, Y1 - 1.2)])]; k.done()
    for s in (1, -1):      # sliding mail doors, one property
        k = K.Kit(f'{name}_door_{"L" if s > 0 else "R"}', c, body, (s * (H + .045), bays[di][0], 0)); W = YZ if s > 0 else np.diag([-1., 1, 1, 1]) @ YZ; dw = 1.06
        k.add(D['woodd'], box(dw - .06, .9, .01, (0, 1.5, -.018)), W); k.add(D['winglow'], box(.01, .01, .01, (0, 2.4, -.03)), W)
        for i in range(9): k.add(low, box(dw / 9 - .003, .9, .03, (-dw / 2 + (i + .5) * dw / 9, 1.50, 0)), W, bevel=.005, tv=.1)
        [k.add(wd, box(a_, b_, .05, (q, z, .005)), W, bevel=.01) for a_, b_, q, z in ((dw, .08, 0, 1.08), (dw, .08, 0, 1.96), (.08, 1.86, -dw / 2 + .04, 1.98), (.08, 1.86, dw / 2 - .04, 1.98))]; k.add(wd, prism([(p[0], p[1] + 2.0) for p in T.arch_fill(dw - .16, .78, .92, k_=.4)], .034, -.017), W, bevel=.004); window(k, W @ TR((0, 2.02, 0)), dw - .2, .76, .4); k.add(br, tube([(-.42, 1.55, .05), (-.42, 1.85, .05)], .014, 7), W); k.add(wd, sweep([(-dw / 2 + .06, 1.14, .02), (dw / 2 - .06, 1.9, .02)], [(-.035, -.012), (.035, -.012), (.035, .012), (-.035, .012)], up=(0, 0, 1)), W, bevel=.005)
        o = k.one(); drv(o, 'location', f'{bays[di][0]:.4f}-1.02*d', root, 'door_side', idx=1); q = K.Kit(name + '_track', c, body); q.add(so, box(.05, 2.3, .05, (s * (H + .05), bays[di][0] - .5, 2.965)), bevel=.008); q.done()
    # roof load and snow
    k = K.Kit(name + '_roof', c, body); lug = [(.0, Y0 + 1.6), (.05, cy), (0, Y1 - 1.5)]
    for i, (a_, b_) in enumerate(lug):
        k.add(D['woodd'], box(1.0, 1.3, .05, (0, b_, 3.90)), bevel=.008); [k.add(br, tube([(-.5, b_ + q, 3.92), (-.5, b_ + q, 4.08), (.5, b_ + q, 4.08), (.5, b_ + q, 3.92)], .014, 6)) for q in (-.62, .62)]
        if (i + seed) % 3: G.suitcase(k, TR((-.12, b_ - .25, 3.93), (0, 0, g.uniform(-.2, .2))), .62, .26, .4, (D['leather'], D['green'], D['woodd'])[i]); G.suitcase(k, TR((.05, b_ + .22, 3.93), (0, 0, 1.4)), .5, .22, .32); G.sack(k, TR((.3, b_ + .1, 3.92), (0, .1, i)), .5, i + seed)
        else: [G.sack(k, TR((q, b_ + v, 3.92), (0, .05, i + q)), .52, i + int(q * 9)) for q, v in ((-.25, -.3), (.25, .2), (-.2, .35))]
        [k.add(D['rope'], tube(spline([(-.52, b_ + q, 3.95), (-.3, b_ + q * .9, 4.36), (.25, b_ + q * .9, 4.34), (.52, b_ + q, 3.95)], 14), .010, 6), smooth=180) for q in (-.3, .25)]
    k.done(); drop(c, body, [(g.uniform(-.35, .35), b_ + g.uniform(-.5, .5), z) for _, b_ in lug for z in (3.93, 3.93, 4.2, 4.3)], seed + 2); k = K.Kit(name + '_snow', c, body)
    def top(u, v): x = (u - .5) * 1.6; return np.c_[x, Y0 - .13 + v * (L1 + .02), 3.70 + .16 * (1 - (x / .78)**2).clip(0, 1)], np.c_[x * .4, 0 * x, np.ones(len(x))]
    K.snow_patch(k, D['snow'], top, 20, 90, .11, .82, seed, 1.6, edge=.10)
    for s in (1, -1):
        def side(u, v, s=s): t = u * .98; x = 1.43 - .78 * t; return np.c_[s * x, Y0 - .13 + v * (L1 + .02), 2.985 + .46 * np.sin(t * pi / 2)], np.c_[np.full(len(u), s * .4), 0 * u, np.ones(len(u))]
        K.snow_patch(k, D['snow'], side, 16, 90, .09, .72, seed + 5 + s, 1.6, edge=.09)
    k.done(); L.light('POINT', f'RAIL_{name}_in', (-.7, bays[di][0], 2.5), power=30, col='#ffa850', size=.15, c=c, parent=body)
    if end: balcony(c, root, body, Y1, name)
    return root
def balcony(c, root, body, y1, name):
    br, wd, so = D['brass'], D['varnish'], D['soot']; k = K.Kit(name + '_balcony', c, body); zf = 1.06; E = y1 + 1.12
    for i in range(20): x = -1.19 + (i + .5) * 2.38 / 20; d = 1.12 - .16 * (abs(x) / 1.19)**3; k.add(D['woodp'] if i % 3 else D['wood'], box(.115, d, .045, (x, y1 + d / 2, zf - .022)), bevel=.006, tv=.16)
    a = np.linspace(-1, 1, 41); P = np.array([(x, y) for x, y in K.resample(np.vstack([[(-1.19, y1 + .56)], [(-1.19, y1 + .84)], np.c_[-1.19 * np.cos(np.linspace(.35, pi - .35, 15)) / math.cos(.35) , y1 + .84 + .27 * np.sin(np.linspace(0, pi, 15))**.8][1:-1], [(1.19, y1 + .84)], [(1.19, y1 + .56)]]), 60)])
    R3 = lambda z: np.c_[P, np.full(len(P), z)]; k.add(br, tube(R3(1.86), .030, 14), smooth=60, tint=1.1); k.add(br, tube(R3(1.70), .013, 8), smooth=60); k.add(br, tube(R3(1.14), .016, 8), smooth=60); Lp = K.arclen(P)
    for i in range(26): s_ = (i + .5) / 26 * Lp[-1]; q = [np.interp(s_, Lp, P[:, j]) for j in (0, 1)]; T.turned(k, br, TR((*q, 1.14)), .56, .021, 10)
    for i in range(25): s_ = (i + 1) / 26 * Lp[-1]; q = np.array([np.interp(s_, Lp, P[:, j]) for j in (0, 1)]); k.add(br, torus(.052, .006, 16, 6), AL((*q, 1.78), (*(q + (0, 1.)), 1.78)), smooth=180)
    for s in (1, -1):
        for y in (y1 + .56,): k.add(br, lathe([(.045, 0), (.045, .05), (.028, .08), (.028, .72), (.045, .76), (.045, .81), (.03, .84), (.052, .88), (.04, .93), (0, .95)], 16), TR((s * 1.19, y, 1.06)), smooth=45)
        k.add(br, tube([(s * 1.16, y1 + 1.02, 1.0), (s * 1.16, y1 + 1.02, 2.98)], .026, 12), smooth=60); k.add(br, tube(spline([(s * 1.28, y1 + .04, 1.15), (s * 1.33, y1 + .07, 1.4), (s * 1.33, y1 + .07, 2.1), (s * 1.28, y1 + .04, 2.35)], 20), .018, 10), smooth=180)
        br_ = np.vstack([[(0, 0), (.42, 0), (.42, -.04)], arc(.38, pi / 2, pi, 10, (.42, -.42))[1:], [(0, -.46)]]); k.add(wd, prism(br_, .04, -.02), TR((s * 1.13, y1 + 1.02, 2.98)) @ np.diag([-1. * s, 1, 1, 1]) @ RX(pi / 2), bevel=.006)
        for j, (z, x) in enumerate(((.42, 1.30), (.74, 1.22))): k.add(D['wood'], box(.26, .46, .04, (s * x, y1 + .29, z)), bevel=.008); k.add(br, box(.03, .47, .045, (s * (x + .125), y1 + .29, z)), bevel=.006)
        [k.add(so, box(.03, .035, .72, (s * 1.18, y1 + .29 + q, .70)), bevel=.005) for q in (-.215, .215)]
    k.add(wd, box(2.4, .08, .12, (0, y1 + 1.02, 2.98)), bevel=.012); k.add(so, box(2.34, .08, .16, (0, E - .1, .98)), bevel=.012); T.lantern(k, D, TR((0, y1 + .92, 2.92)), .22); T.wreath(k, TR((0, y1 + 1.15, 1.45)) @ RX(-pi / 2), .19, D['pine'], D['berry'], 80, .075, 3, .045); T.garland(k, D, np.vstack([T.swag((x0, y1 + 1.06, 2.90), (x0 + .77, y1 + 1.06, 2.90), .13, 8)[(0 if i == 0 else 1):] for i, x0 in enumerate((-1.155, -.385, .385))]), .055, 380, 4, 6., 5.)
    for s in (1, -1): T.lantern(k, D, TR((s * 1.0, y1 + .12, 2.86)), .16)
    k.done(); k = K.Kit(name + '_door_rear', c, body, (-.44, y1 + .02, 0)); dw = .86
    for i in range(7): k.add(D['greend'], box(dw / 7 - .003, .035, .86, ((i + .5) * dw / 7, 0, 1.52)), bevel=.005)
    [k.add(wd, box(a_, .05, b_, (q, 0, z)), bevel=.01) for a_, b_, q, z in ((dw, .09, dw / 2, 1.12), (dw, .08, dw / 2, 1.97), (.08, 1.76, .04, 1.95), (.08, 1.76, dw - .04, 1.95), (dw, .06, dw / 2, 2.80))]; W = np.array([[1, 0, 0, dw / 2], [0, 0, 1., 0], [0, 1, 0, 2.0], [0, 0, 0, 1]]); window(k, W, dw - .18, .76); k.add(br, sph(.03, 10, 8), TR((dw - .08, .06, 1.9)), smooth=180); T.wreath(k, W @ TR((0, -.42, .04)), .13, D['pine'], D['berry'], 60, .06, 6, .035); o = k.one(); drv(o, 'rotation_euler', '1.75*d', root, 'door_rear', idx=2)
    k = K.Kit(name + '_balcony_snow', c, body); K.snow_ledge(k, D['snow'], 2.2, .5, .035, TR((0, y1 + .86, zf)), seed=3, cover=.45); [K.snow_ledge(k, D['snow'], .24, .42, .035, TR((s * x, y1 + .29, z + .02)), seed=s + 4, cover=.6) for s in (1, -1) for z, x in ((.42, 1.30), (.74, 1.22))]
    def rl(u, v): i = np.clip(u, 0, 1) * (len(P) - 1); return np.c_[np.interp(i, np.arange(len(P)), P[:, 0]), np.interp(i, np.arange(len(P)), P[:, 1]) + (v - .5) * .05, np.full(len(u), 1.882)], np.array([[0, 0, 1.]])
    K.snow_patch(k, D['snow'], rl, 90, 5, .035, .42, 5, 3., edge=.06); k.done(); L.light('POINT', f'RAIL_{name}_balcony', (0, y1 + .85, 2.55), power=34, col='#ffb060', size=.09, c=c, parent=body)
    for n, p in dict(rail_grip=(-1.19, y1 + .62, 1.89), rail_grip_L=(1.19, y1 + .62, 1.89), balcony_floor=(0, y1 + .55, zf), balcony_step=(-1.30, y1 + .29, .44), balcony_grab=(-1.33, y1 + .07, 1.8), balcony_lantern=(0, y1 + .92, 2.7)).items(): mark(n, p, c, body)
GAP = dict(TENDER=5.50, CARRIAGE_A=11.90, CARRIAGE_END=20.60)       # y of each root behind the engine when standing coupled on straight track
def materials():
    D.update(T.mats()); D['winglow'] = T.winglow(); D['headlamp'] = M.glow('RAIL_headlamp', '#ffc268', 60., '#fff4d6'); D['coalglow'] = M.glow('RAIL_coalglow', '#ff5a18', 14., '#ffc060'); D['waterglow'] = M.glow('RAIL_water', '#7fd0c8', 1.2); D['brick'] = K.paint('brick', '#6d3524', shade='#241214', light='#c06a3a', stroke=14, rough=.9, kind='rock', kscale=4., bump=.3); D['dial'] = K.paint('dial', '#e9dcb8', shade='#8a6c48', light='#fff6dc', stroke=30, rough=.5, emit=.22); D['paper'] = K.paint('letter', '#e6d8b4', shade='#8a7250', light='#fff3d6', stroke=24, rough=.75, kind='paper', kscale=2., bump=.1)
def main():
    import time; t0 = time.time(); C.reset(); materials(); src = C.coll('RAIL_SRC'); GL.extend(G.library(src, 22, 11, 'lparcel'))
    loco(); C.log('loco', round(time.time() - t0, 1)); tender(GAP['TENDER']); carriage('CARRIAGE_A', 'CARR_A', GAP['CARRIAGE_A'], D['blue'], D['cream'], seed=1); carriage('CARRIAGE_END', 'CARR_END', GAP['CARRIAGE_END'], D['greend'], D['varnish'], end=True, seed=2); C.log('carriages', round(time.time() - t0, 1))
    try: from rail import cab_build
    except ImportError: cab_build = None
    if cab_build: cab_build.build(D); C.log('cab', round(time.time() - t0, 1))
    for o, _ in GL: bpy.data.objects.remove(o)
    bpy.data.collections.remove(src)
    for c in bpy.context.scene.collection.children: C.log(c.name, len(c.objects), 'objects', sum(len(o.data.loops) - 2 * len(o.data.polygons) for o in c.objects if o.type == 'MESH'), 'tris')
    C.save('05_vehicles/loco/loco.blend')
if __name__ == '__main__': main()
