"""Courier sleigh, 3.4 m, faces -Y, runners on z = 0. run.py cpu -- -P build_sleigh.py"""
import bpy, math
import numpy as np
from mathutils import Vector
from lcd import core as C, mat as M, look as L
from sky import kit as K, props as PR
from sky.kit import ss, nz, TAU
C.reset(); col = C.coll('SLEIGH'); r = K.rng(7)
root = C.empty('SLEIGH', c=col, size=.6); body = C.empty('SLEIGH_body', (0, 0, .30), c=col, parent=root, size=.3)
for n, lo, hi, d in (('pitch', -20, 20, 'degrees, nose up'), ('roll', -20, 20, 'degrees'), ('heave', -.2, .2, 'metres on the springs'), ('flex', -1, 1, 'runner flex'), ('lamp', 0, 3, 'lamp power'), ('flicker', 0, 1, 'lamp flicker')): K.prop(root, n, 1. if n == 'lamp' else .35 if n == 'flicker' else 0., lo, hi, d)
K.drive(body, 'rotation_euler', '-radians(p)', 0, p=(root, '["pitch"]')); K.drive(body, 'rotation_euler', 'radians(p)', 1, p=(root, '["roll"]')); K.drive(body, 'location', '.30+h', 2, h=(root, '["heave"]'))
mt = dict(blue=M.paint('SKY_sl_blue', '#1f2f60', shade='#0a0f2c', light='#6d8fd0', stroke=10, rough=.38, kind='wood', grain_axis='y', kbump=.5, edge=.75, patch='#5a3b2a', patch_amt=.22, coat=.25), blue2=M.paint('SKY_sl_blue2', '#2b4377', shade='#101a3e', light='#86a7da', stroke=9, rough=.45, kind='wood', grain_axis='y', kbump=.5, edge=.6, patch='#5a3b2a', patch_amt=.12), gold=M.paint('SKY_sl_gold', '#b98a3a', shade='#4a2a16', light='#ffe09a', stroke=18, rough=.34, metal=.85, kind='hammered', kscale=.6, edge=.85, bump=.2, patch='#3c2a24', patch_amt=.3), brass=M.P('brass', suffix='sl'), wood=M.P('wood_dark', suffix='sl_run', grain_axis='y', light='#b07a4c'), floor=M.P('wood', suffix='sl_fl', grain_axis='y'), leather=M.paint('SKY_sl_leather', '#6b3b26', shade='#28131a', light='#b9794c', stroke=16, rough=.42, kind='leather', edge=.75, patch='#a8693c', patch_amt=.3, space='rest'), steel=M.P('steel', suffix='sl'), snow=M.P('snow', suffix='sl', stroke=9), sack=M.paint('SKY_sack', '#a98a62', shade='#4d3a3a', light='#e2c79a', stroke=14, kind='weave', kscale=.45, rough=.9, sheen=.3), sack2=M.paint('SKY_sack2', '#7d8a92', shade='#333c52', light='#c3ccd0', stroke=14, kind='weave', kscale=.45, rough=.9, sheen=.3), rope=M.paint('SKY_rope', '#8d6a45', shade='#33201c', light='#d8b27c', stroke=40, kind='weave', kscale=.4, rough=.85), knit=M.paint('SKY_knit_teal', '#2f6a68', shade='#0f2a3a', light='#8cc4b4', stroke=16, kind='knit', rough=.9, sheen=.5, space='rest'), knit2=M.paint('SKY_knit_cream', '#d9c8a6', shade='#7a6468', light='#fff3d6', stroke=16, kind='knit', rough=.9, sheen=.5, space='rest'), fur=M.paint('SKY_fur', '#e2d3bd', shade='#8a7480', light='#fff8ea', stroke=22, rough=.95, kind='felt', kscale=.5, kbump=1.6, sheen=.7, sss=.1), glow=M.glow('SKY_lampflame', '#ff9a3c', 26., '#fff0c0'), glass=M.glass('SKY_lampglass', '#ffe6b8', .12))
# ---------------- body shell
ty = [-1.42, -1.30, -1.05, -.70, -.35, 0., .35, .70, 1.05, 1.40, 1.62]; zf = [1.02, .74, .55, .47, .455, .455, .455, .46, .49, .57, .72]; zt = [1.34, 1.28, 1.13, .90, .845, .93, 1.08, 1.02, .98, 1.08, 1.27]; wd = [.27, .34, .43, .49, .515, .53, .54, .54, .53, .49, .44]
fn = lambda t: (lambda y: np.interp(y, *_sm(ty, t)))
def _sm(x, t): s = K.spline(np.stack([x, t, np.zeros(len(x))], 1), 120); return s[:, 0], s[:, 1]
Zf, Zt, Wd = fn(zf), fn(zt), fn(wd)
def shell(y, v, off=0.):
    """v -1..1 round the section: left rim, floor, right rim. off pushes outwards."""
    a = abs(v); s = np.sign(v); w, z0, z1 = Wd(y), Zf(y), Zt(y); fl = .52
    q = np.clip(a / fl, 0, 1); h = np.clip((a - fl) / (1 - fl), 0, 1); x = w * (.80 * q + .10 * q**4) + w * (.10 * np.sin(h * 1.57)) + .075 * h**2; z = z0 + (z1 - z0) * (h**1.15) * .97 + .05 * q**5 * (1 - h); return np.array([s * x, y, z]) + off * nz(np.array([s * (.25 * q**3 + h * 1.2), 0, -1 * (1 - h) + .0]))
Ys = np.linspace(-1.42, 1.62, 60); Vs = np.linspace(-1, 1, 41); O = np.array([[shell(y, v) for v in Vs] for y in Ys]); BG = PR.Bag('SKY_sl', col, body); up = -np.array(body.location)
B = lambda k, vf, **kw: BG.add(k, vf, loc=np.asarray(kw.pop('loc', (0, 0, 0)), float) + up, **kw)
s = PR.slab(O, .035); B('blue', s)
for i, y in ((0, -1.42), (-1, 1.62)):   # end panels
    hh = np.linspace(.0, 1, 14)[1:]; qq = np.linspace(-1, 1, 21); P = np.array([[shell(y, -h) * (1 - q) / 2 + shell(y, h) * (1 + q) / 2 + np.array([0, (.03 if i else -.03) * (1 - q * q), .14 * max(0, h - .52) / .48 * math.cos(q * 1.57)]) for q in qq] for h in hh]); B('blue2', PR.slab(P[:, ::-1] if i == 0 else P, .03)); B('gold', K.tube(P[-1] + [0, 0, .008], .019, 8))
for sd in (1, -1):   # mouldings
    e = np.array([shell(y, sd, .0) for y in Ys]); B('gold', K.tube(e + [0, 0, .006], .021, 8)); B('gold', K.tube(np.array([shell(y, sd * .90, .008) for y in Ys]), .007, 6)); B('gold', K.tube(np.array([shell(y, sd * .60, .008) for y in Ys]), .009, 6))
    # carved scrolls on the flank, drawn in (y, v)
    def on(pts, off=.012): return np.array([shell(float(np.clip(p[0], -1.40, 1.60)), sd * float(np.clip(p[1], .5, .97)), off) for p in pts])
    def scroll(c, r0, turns, a0, cw, tail, w=.013):
        sp = PR.spiral((0, c[0], c[1]), r0 * .22, r0, turns, a0, 26, cw=cw)[:, 1:]; sp = np.c_[c[0] + (sp[:, 0] - c[0]), c[1] + (sp[:, 1] - c[1]) * .95]; p = np.vstack([sp, tail]); p = K.spline(np.c_[p, np.zeros(len(p))], 60)[:, :2]; rr = np.linspace(.5, 1, 30).tolist() + np.linspace(1, .25, 30).tolist(); B('gold', K.tube(on(p), np.array(rr) * w, 7)); B('gold', K.xf(K.sphere(w * 1.5, 10, 6), on([sp[0]])[0]))
        for j in range(4): a = on([p[34 + j * 6]])[0]; b = on([p[36 + j * 6]])[0]; d = nz(b - a + [0, 0, .035 * (-1)**j]); B('gold', PR.leaf(.11 - .012 * j, .045, .013, .25 * (-1)**j), loc=a, R_=K.look_R(d, (sd, 0, .1)))
    scroll((-.78, .76), .11, 1.6, 2.6, 1, [(-.55, .70), (-.30, .72), (-.02, .80), (.22, .83)]); scroll((.55, .75), .115, 1.7, .4, -1, [(.36, .68), (.12, .66), (-.12, .68), (-.36, .64)]); scroll((1.24, .75), .105, 1.6, 2.8, 1, [(1.42, .66), (1.52, .72), (1.55, .84), (1.50, .92)]); scroll((-1.20, .76), .085, 1.5, .2, -1, [(-1.32, .70), (-1.36, .80), (-1.33, .90), (-1.25, .94)])
    for y, v, q in ((.95, .76, .05), (-.02, .73, .038), (.95, .92, .02), (-.5, .86, .02)):   # small star rosettes
        c = on([(y, v)], .014)[0]
        for j in range(8): a = j * TAU / 8; d = np.array([0, math.cos(a), math.sin(a)]); B('gold', PR.leaf(q * (1. if j % 2 == 0 else .62), q * .34, .008, 0), loc=c, R_=K.look_R(d, (sd, 0, 0)))
for y in np.linspace(-.95, 1.35, 9)[::1]: pass
for i in range(7): x = -.42 + i * .14; B('floor', K.box((.132, 1.9, .022), (1, 6, 1), .004, i), loc=(x, .05, .475))
B('floor', K.box((.72, .30, .024), (3, 1, 1), .004), loc=(0, -.98, .66), rot=(-.75, 0, 0)); B('brass', K.tube([(-.33, -1.0, .72), (.33, -1.0, .72)], .012, 8))
# ---------------- bench, tufted leather
B('blue2', K.box((.98, .44, .30), (4, 2, 2), .006), loc=(0, .10, .63)); (tv, B1) = PR.tufted(.98, .46, .09, 5, 2, 8, .055); B('leather', tv, loc=(0, .09, .785)); [B('brass', K.xf(K.sphere(.011, 8, 5, (1, 1, .6)), b), loc=(0, .09, .785)) for b in B1]
Rb = np.array([[1, 0, 0], [0, .17, -.985], [0, .985, .17]]) @ np.diag([1, 1, 1.]); (tv, B1) = PR.tufted(.98, .56, .08, 5, 3, 7, .05); Rb = np.stack([(1, 0, 0), nz((0, .20, 1)), nz(np.cross((1, 0, 0), (0, .20, 1)))], 1); B('leather', tv, loc=(0, .30, 1.10), R_=Rb); [B('brass', K.xf(K.sphere(.011, 8, 5, (1, 1, .6)), b), loc=(0, .30, 1.10), R_=Rb) for b in B1]
B('blue', K.box((1.0, .04, .66), (6, 1, 4), .006), loc=(0, .36, 1.08), rot=(-.2, 0, 0)); crest = K.spline([(-.51, .41, 1.30), (-.40, .43, 1.42), (-.18, .43, 1.40), (0, .435, 1.47), (.18, .43, 1.40), (.40, .43, 1.42), (.51, .41, 1.30)], 50); B('gold', K.tube(crest, .023, 8)); 
for sd in (1, -1): B('gold', K.tube(PR.spiral((sd * .50, .42, 1.30), .006, .045, 1.5, 0, 24, 'xz', sd), .010, 7)); B('leather', K.xf(K.tube(K.spline([(sd * .47, .32, 1.0), (sd * .47, .05, 1.02), (sd * .47, -.12, .98), (sd * .47, -.14, .84)], 20), .034, 10), (0, 0, 0)))
# ---------------- nest behind: sacks, fleece, blankets
for (x, y, z, q, h, ln, k), sdn in zip(((-.27, .62, .48, .25, .52, .05, 'sack'), (.28, .60, .48, .24, .48, -.04, 'sack2'), (-.24, 1.30, .56, .24, .56, .06, 'sack2'), (.26, 1.28, .56, .25, .60, -.06, 'sack'), (.0, 1.40, .62, .20, .52, .02, 'sack')), range(5)):
    for vf, kk in PR.sack(q, h, sdn * 1.7, lean=ln): B(k if kk == 'cloth' else 'rope', vf, loc=(x, y, z), rot=(.0, 0, sdn))
g = np.linspace(-1, 1, 44); X, Y = np.meshgrid(g * .47, .93 + g * .44, indexing='ij'); q = np.stack([X.ravel(), Y.ravel()], 1); Z = .74 + .13 * (np.abs(X / .47)**2.4 + np.abs((Y - .93) / .44)**2.6) + (.05 * C.fbm(q, 5, 3) + .016 * C.fbm(q, 38, 3, seed=3)).reshape(X.shape); B('fur', PR.slab(np.stack([X, Y, Z], -1), .03))
for i in range(260):   # wool curls on the fleece
    a, b = r.uniform(-.44, .44), .93 + r.uniform(-.42, .42); z = .74 + .13 * (abs(a / .47)**2.4 + abs((b - .93) / .44)**2.6) + .05 * float(C.fbm(np.array([[a, b]]), 5, 3)[0]) + .012; B('fur', K.tube(np.array([a, b, z]) + PR.spiral((0, 0, 0), .006, r.uniform(.016, .028), 1.3, r.uniform(0, 6), 9, 'xy') + np.linspace(0, .012, 9)[:, None] * [0, 0, 1], np.linspace(.0075, .003, 9), 5))
rl = np.array([shell(y, 1, 0) for y in np.linspace(.62, 1.28, 8)]) + [0, 0, .02]; pf = [(-.34, -.18), (-.22, -.10), (-.07, .0), (0., .028), (.052, -.02), (.072, -.13), (.066, -.27), (.05, -.42)]
f1 = PR.drape(rl, pf, 5, .036, .014, 1.); B('knit', f1); f2 = PR.drape(np.array([shell(y, -1, 0) for y in np.linspace(1.05, .50, 8)]) + [0, 0, .02], pf, 4, .034, .014, 2.); B('knit2', f2)
for sd, k, rr in ((1, 'knit', f1), (-1, 'knit2', f2)): 
    e = rr[0][:34 * 70].reshape(70, 34, 3)[:, -1]
    for j in range(0, 70, 2): B(k + '#fr', K.tube(np.array([e[j] + np.array([.004 * math.sin(j), .004 * math.cos(j * 2), -u * .055]) for u in np.linspace(0, 1, 4)]), [.005, .006, .005, .002], 5))
# ---------------- lamps
def lamp(p, sc=1.):
    h = 6; ring = lambda rr, z: [(rr * math.cos(a), rr * math.sin(a), z) for a in np.arange(h) * TAU / h]; q = lambda vf: B('brass', vf, loc=p, sc=sc)
    q(K.lathe([(.0, -.13), (.012, -.125), (.018, -.11), (.010, -.10), (.045, -.085), (.062, -.078), (.064, -.066), (.05, -.06)], 18)); q(K.lathe([(.066, .078), (.074, .084), (.066, .094), (.05, .112), (.03, .126), (.026, .142), (.036, .148), (.03, .158), (.014, .165), (.013, .175), (.0, .180)], 18)); q(K.xf(K.tube(np.array([(.022 * math.cos(a), 0, .022 * math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)]), .0045, 6, (0, 1, 0), True), (0, 0, .20)))
    for i in range(h): a = (i + .5) * TAU / h; q(K.tube([(.055 * math.cos(a), .055 * math.sin(a), -.07), (.066 * math.cos(a), .066 * math.sin(a), .085)], .0048, 6))
    B('glass', K.loft([ring(.049, -.066), ring(.060, .08)], True), loc=p, sc=sc); fl = [(.0, -.05), (.010, -.046), (.017, -.03), (.0155, -.008), (.009, .018), (.003, .038), (0, .045)]; B('glow', K.lathe(fl, 12), loc=p, sc=sc)
LP = [(.60, -.98, 1.40), (-.60, -.98, 1.40), (0., 1.86, 1.34)]
for i, p in enumerate(LP):
    lamp(p, 1.35 if i < 2 else 1.0)
    if i < 2: sd = 1 if i == 0 else -1; B('brass', K.tube(K.spline([shell(-1.0, sd * .86, .004), (sd * .56, -1.0, .98), (sd * .62, -1.0, 1.04), (sd * .67, -1.02, 1.16), (sd * .61, -.98, 1.23)], 24), [.013] * 24, 8)); B('brass', K.tube(PR.spiral((sd * .60, -1.0, 1.08), .005, .035, 1.4, 1.5, 22, 'xz', sd), .006, 6))
    else: B('brass', K.tube(K.spline([(0, 1.62, 1.20), (0, 1.74, 1.16), (0, 1.86, 1.12), (0, 1.86, 1.21)], 20), .011, 8))
    lo = L.light('POINT', f'SKY_sl_lamp{i}', Vector(p) + Vector(up) + Vector((0, 0, .0)), power=46 if i < 2 else 16, col='#ffa24a', size=.035, c=col, parent=body); K.drive(lo.data, 'energy', f'{46 if i < 2 else 16}*l*(1+f*.22*sin(frame*{.83 + .19 * i:.2f})*sin(frame*.37+{i}))', l=(root, '["lamp"]'), f=(root, '["flicker"]'))
# reins rail over the dashboard
B('brass', K.tube(K.spline([(-.36, -1.22, 1.24), (-.35, -1.18, 1.40), (-.24, -1.16, 1.455), (0, -1.155, 1.47), (.24, -1.16, 1.455), (.35, -1.18, 1.40), (.36, -1.22, 1.24)], 40), .013, 8))
for x in (-.12, .12): B('brass', K.tube([(x, -1.155, 1.468), (x, -1.19, 1.31)], .008, 6)); B('brass', K.xf(K.sphere(.019, 10, 6), (x, -1.155, 1.47)))
# snow resting on the body
for i, (a, b, v) in enumerate(((-1.40, -1.1, 1), (-1.38, -1.0, -1), (1.30, 1.60, 1), (1.12, 1.60, -1), (-.62, -.30, 1), (-.75, -.38, -1), (.38, .55, -1))): B('snow', PR.snow_line(np.array([shell(y, v, 0) for y in np.linspace(a, b, 26)]) + [0, 0, .016], .062, .034, i))
B('snow', PR.snow_line(crest[4:18] + [0, 0, .016], .055, .03, 9)); B('snow', PR.snow_line(crest[30:47] + [0, 0, .016], .055, .035, 10)); B('snow', PR.snow_line([(x, -.86, .60) for x in np.linspace(-.4, .4, 20)], .20, .05, 4))
BG.build(mt, bevel=dict(blue2=.008, floor=.003), smooth=dict(blue=38, leather=70, sack=180, sack2=180, fur=180, knit=80, knit2=80, snow=180), uvscale=dict(knit=(95, 62), knit2=(80, 58)))
# ---------------- runners (flex shape key)
RG = PR.Bag('SKY_slr', col, root); RP = K.spline([(1.80, .155), (1.66, .070), (1.40, .036), (.7, .035), (0, .035), (-.7, .035), (-1.25, .045), (-1.60, .13), (-1.86, .36), (-1.97, .66), (-1.93, .96), (-1.76, 1.13), (-1.56, 1.12), (-1.47, .97), (-1.54, .86), (-1.64, .89), (-1.63, .96)], 120)
RP = np.c_[np.zeros(120), RP] if RP.shape[1] == 2 else RP
for sd in (1, -1):
    x = sd * .52; p = np.c_[np.full(120, x), RP[:, 1:]]; tp = np.interp(np.linspace(0, 1, 120), [0, .06, .75, 1], [.6, 1, 1, .42]); pr = np.array([(-.024, -.034), (.024, -.034), (.027, .0), (.019, .034), (-.019, .034), (-.027, .0)]) / .034; RG.add('wood', K.tube(p + [0, 0, .034], tp * .034, up=(0, 0, 1), prof=pr * [1, 1])); n = 84; RG.add('steel', K.tube(p[:n] + [0, 0, .0], np.full(n, .006), up=(0, 0, 1), prof=np.array([(-4.6, -1), (4.6, -1), (4.6, 1), (-4.6, 1)]))); t, s_, u_ = K.frames(p); RG.add('gold', K.tube(p + [sd * .028, 0, .034], tp * .0065, 6)); RG.add('gold', K.xf(K.sphere(.024, 12, 8), p[-1] + [0, 0, .034]))
    for y in (-.95, .02, 1.05):   # carved knees
        zz = Zf(y) - .01; a = K.spline([(x, y, .09), (x * 1.04, y - .03, .20), (x * .90, y + .02, .33), (x * .62, y, zz)], 24); RG.add('wood', K.tube(a, np.interp(np.linspace(0, 1, 24), [0, .15, .5, 1], [.040, .026, .024, .036]), 8, up=(0, 1, 0), flat=1.3)); RG.add('gold', K.lathe([(.034, 0), (.040, .008), (.034, .016)], 14), loc=(x, y, .115)); RG.add('gold', K.tube(K.spline([(x * .99, y - .16, .10), (x * .96, y - .07, .20), (x * .80, y - .02, .34)], 14), np.linspace(.012, .006, 14), 6)); RG.add('gold', K.tube(K.spline([(x * .99, y + .16, .10), (x * .96, y + .07, .20), (x * .80, y + .02, .34)], 14), np.linspace(.012, .006, 14), 6))
    RG.add('snow', PR.snow_line(np.array([(x, y, .10) for y in np.linspace(-1.1, 1.5, 60)]), .055, .03, sd + 5)); RG.add('snow', PR.snow_line(p[100:112] + [0, 0, .064], .05, .03, sd + 8))
for y in (-.95, .02, 1.05): RG.add('wood', K.tube([(-.49, y, .22), (.49, y, .22)], .020, 8))
RG.add('wood', K.tube(np.stack([np.linspace(-.56, .56, 16), np.full(16, -1.935), np.full(16, .60)], 1), .5 * np.interp(np.linspace(-1, 1, 16), [-1, 0, 1], [.05, .072, .05]), 10)); 
for x in (-.50, -.24, 0, .24, .50): RG.add('brass', K.lathe([(.034, -.02), (.041, -.01), (.041, .01), (.034, .02)], 14, 'x'), loc=(x, -1.935, .60)); RG.add('brass', K.tube(np.array([(x, -1.985 + .024 * math.cos(a), .60 + .024 * math.sin(a)) for a in np.linspace(0, TAU, 16, endpoint=False)]), .0055, 6, (1, 0, 0), True))
ro = RG.build(mt, smooth=dict(wood=45, snow=180))
for o in ro.values():
    o.shape_key_add(name='rest'); k = o.shape_key_add(name='flex'); v = C.co(o.data); v[:, 2] += .045 * (v[:, 1] / 1.7)**2 * np.sign(1.) - .012; k.data.foreach_set('co', v.astype(np.float32).ravel()); k.slider_min = -1; K.drive(k, 'value', 'f', f=(root, '["flex"]'))
# ---------------- marks
MK = dict(MARK_courier_seat=(0, .06, .87), MARK_pip_seat=(0, .92, .77), MARK_reins=(0, -.42, 1.24), MARK_reins_L=(.13, -.42, 1.24), MARK_reins_R=(-.13, -.42, 1.24), MARK_present_lap=(0, .66, .98), MARK_feet=(0, -.62, .50), MARK_step=(-.72, -.45, .0), MARK_look_pip=(0, .88, 1.46))
for n, p in MK.items(): C.empty(n, np.array(p) + up, c=col, parent=body, size=.08)
for n, x in (('HOOK_1', -.50), ('HOOK_2', -.24), ('HOOK_C', 0), ('HOOK_3', .24), ('HOOK_4', .50)): C.empty(n, (x, -2.01, .60), c=col, parent=root, size=.05)
bar = C.empty('SKY_spreader', (0, -6.2, 1.05), c=col, size=.2); BB = PR.Bag('SKY_bar', col, bar); BB.add('wood', K.tube(np.stack([np.linspace(-.62, .62, 18), np.zeros(18), .03 * np.cos(np.linspace(-1.5, 1.5, 18))], 1), np.interp(np.linspace(-1, 1, 18), [-1, 0, 1], [.022, .036, .022]), 10))
for x in (-.60, 0, .60): BB.add('brass', K.lathe([(.024, -.022), (.042, -.012), (.042, .012), (.024, .022)], 14, 'x'), loc=(x, 0, .0 if x else .03)); BB.add('brass', K.tube(np.array([(x, .045 * (1 if x == 0 else -1) + .02 * math.cos(a), (.03 if x == 0 else 0) + .02 * math.sin(a)) for a in np.linspace(0, TAU, 14, endpoint=False)]), .005, 6, (1, 0, 0), True))
BB.build(mt); [C.empty(n, p, c=col, parent=bar, size=.05) for n, p in (('BAR_L', (.60, -.06, 0)), ('BAR_R', (-.60, -.06, 0)), ('BAR_C', (0, .06, .03)))]
C.log('verts', {o.name: len(o.data.vertices) for o in col.objects if o.type == 'MESH'}); C.save('05_vehicles/sleigh/sleigh.blend')
