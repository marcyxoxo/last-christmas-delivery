"""Builds 05_vehicles/sub/sub_int.blend (SUB_INT). Same x, y as SUB_EXT; floor is z = 0 (submarine space minus hull.FLOOR)."""
import bpy, math, numpy as np, time
from lcd import core as C, mat as M, look as L
from deep import kit as K, hull as H
t0 = time.time(); C.reset(); D2R = K.D2R; rg = np.random.default_rng(8); sin, cos, pi = np.sin, np.cos, np.pi; xf, look = K.xf, K.look
INT = C.coll('SUB_INT'); CORE = C.coll('SUB_INT_CORE', INT); WL = C.coll('SUB_INT_WALL_L', INT); WR = C.coll('SUB_INT_WALL_R', INT); CE = C.coll('SUB_INT_CEIL', INT); BK = C.coll('SUB_INT_BACK', INT); DO = C.coll('SUB_INT_DOME', INT); GL = C.coll('SUB_INT_WINDOWS', INT); RK = C.coll('SUB_INT_RACK', INT); LP = C.coll('SUB_INT_LAMPS', INT); LI = C.coll('SUB_INT_LIGHT')
root = C.empty('SUB_INT_ROOT', (0, 0, 0), INT, size=1.)
for n, v, a, b, d in (('helm', 0., -20., 20., 'turns of the ship wheel'), ('valve', 0., -20., 20., 'turns of the big valve wheel'), ('valves', 0., -20., 20., 'turns of the small handwheels'), ('pressure', .5, 0., 1., 'gauge needles'), ('sway', 1., 0., 6., 'swing of lamps, mugs, coats'), ('strap', 0., 0., 1., 'leather straps closed round the present'), ('lights', 1., 0., 3., 'practicals'), ('levers', 0., -1., 1., 'floor levers'), ('t', 0., -1e5, 1e5, 'seconds; driven by the frame, override to retime')): K.prop(root, n, v, a, b, d)
K.drv(root, '["t"]', None, 'frame/24')
brass, brassd, copper, verd, iron, steel, teal = K.m_brass(), K.m_brassd(), K.m_copper(), K.m_verd(), K.m_iron(), K.m_steel(), K.m_teal(); fl, honey, oak, oaky, palez = K.m_teak('y'), K.P('wood', 'honey_y', grain_axis='y', base='#96602f', shade='#3b2119', light='#e0a765'), K.m_oak('z'), K.m_oak('y'), K.m_pale('z')
dado = M.paint('DEEP_dado', '#235055', shade='#0f2530', light='#6aa79a', stroke=8, rough=.5, patch='#7a5233', patch_amt=.35, tint_attr='tint', edge=.7); cream = K.P('paint_cream', 'int', base='#cdb68a', shade='#6d5648', light='#f6e2b4'); red = M.paint('DEEP_orange', '#c0562a', shade='#4e1a18', light='#f39a5a', stroke=14, rough=.45, tint_attr='tint', patch='#5b4636', patch_amt=.3); green = K.P('paint_green', 'int', stroke=14)
leather, leatherd = K.P('leather', 'int', space='object'), K.P('leather_dark', 'int', space='object'); ochre = M.paint('DEEP_ochre', '#b07a2c', shade='#4c2a1a', light='#e8b762', stroke=18, rough=.5, kind='leather', tint_attr='tint', edge=.6); rope = K.m_rope(); paper = M.paint('DEEP_chart', '#d9c294', shade='#8a6a46', light='#f6e7c0', stroke=14, rough=.85, kind='paper', tint_attr='tint'); black = M.paint('DEEP_void', '#0b1016', shade='#04060a', light='#1a2430', stroke=8, rough=.5, edge=.1)
wet = M.paint('DEEP_bilge', '#12262c', shade='#060d14', light='#3d6a70', stroke=4, rough=.06, bump=.15, edge=0, spec=.8); glass = K.glass(); bulb = M.glow('DEEP_lamp', '#ffa744', 26., core='#fff0c8'); ember = M.glow('DEEP_ember', '#ff6a1e', 9., core='#ffc060'); [K.drv_glow(m, root) for m in (bulb, ember)]
wool = lambda n, a, b, c: M.paint('DEEP_wool_' + n, a, shade=b, light=c, stroke=22, rough=.9, kind='felt', sheen=.4, tint_attr='tint'); wblue, wyel, wgrey, wgrn = wool('blue', '#2f4560', '#141c30', '#6d8cab'), wool('oil', '#b98a2e', '#57321c', '#ecc36a'), wool('grey', '#7d776c', '#37343c', '#b9b1a0'), wool('green', '#3d5c44', '#182a2c', '#82a077')
# ---- section of the room ----
SP = K.curve([(1.40, 0, 0), (1.545, 0, .5), (1.6, 0, 1.), (1.56, 0, 1.45), (1.33, 0, 1.88), (.85, 0, 2.18), (0, 0, 2.32)], 200)[:, [0, 2]]; SA = np.r_[0, np.cumsum(np.linalg.norm(np.diff(SP, axis=0), axis=1))]; SL = SA[-1]
def S(s, y, sd=1, off=0.):
    """Wall point at arc length s from the floor; off > 0 = into the room."""
    s = np.asarray(s, float); x, z = np.interp(s, SA, SP[:, 0]), np.interp(s, SA, SP[:, 1]); e = .01; tx, tz = np.interp(s + e, SA, SP[:, 0]) - np.interp(s - e, SA, SP[:, 0]), np.interp(s + e, SA, SP[:, 1]) - np.interp(s - e, SA, SP[:, 1]); l = np.hypot(tx, tz) + 1e-9; k_ = np.clip((np.asarray(y, float) + 4.6) / -.7, 0, 1); f = 1 - .15 * k_; return np.stack(np.broadcast_arrays(sd * (x * f - off * tz / l), y, z + off * tx / l), -1)
WY, WZ, WR0 = H.WIN_Y, H.WIN_Z - H.FLOOR, .70; Y0, Y1 = -5.2, 1.8; ribs = np.array([-5.12, -4.3, -3.45, -2.6, -1.62, .42, 1.2])
kits = {1: K.Kit(WL, root), -1: K.Kit(WR, root)}; kc = K.Kit(CE, root); ks = K.Kit(CORE, root); kb = K.Kit(BK, root)
def plank(kit, s0, s1, y0, y1, sd, m, t, th=.022):
    y = np.linspace(y0 + .002, y1 - .002, max(2, int((y1 - y0) / .35) + 1)); a, b = s0 + .002, s1 - .002; o = rg.uniform(-.002, .002); sec = [(a, 0), (a, th + o), ((a + b) / 2, th + o + .001), (b, th + o), (b, 0)]; v, f = K.grid(np.stack([S(np.full(len(y), s), y, sd, q) for s, q in sec], 1), cv=True, flip=sd == 1); n = len(sec); e = [np.arange(n)[None], (np.arange(n)[::-1] + (len(y) - 1) * n)[None]]; kit.add((v, f + ([q[:, ::-1] for q in e] if sd == 1 else e)), m, .005, tint=(t, t * rg.uniform(.95, 1.04), t * rg.uniform(.9, 1.06)), smooth=30)
for sd in (1, -1):
    kt = kits[sd]; s = 0.; edges = np.r_[0, .13, np.linspace(.13, .88, 7)[1:], np.linspace(.94, SL, 15)]
    for i, (a, b) in enumerate(zip(edges[:-1], edges[1:])):
        z = np.interp((a + b) / 2, SA, SP[:, 1]); top = a > 1.78; kit = kc if top else kt; m = oaky if i == 0 else dado if b < .9 else (cream if top else honey); segs = [(Y0, Y1)]; h = WR0**2 - (z - WZ)**2
        if h > 0: c = math.sqrt(h); segs = [(Y0, WY - c), (WY + c, Y1)]
        for y0, y1 in segs:
            cut = [y0] + [r for r in ribs + rg.choice([0, 0, .85, -.8], len(ribs)) * (rg.random() < .6) * 0 if y0 + .15 < r < y1 - .15 and rg.random() < .75] + [y1]
            for p, q in zip(cut[:-1], cut[1:]): plank(kit, a, b, p, q, sd, m, 1 + rg.uniform(-.26, .2))
    q = S(np.array([.885, .885, .935, .935]), 0, sd, np.array([0, .045, .045, 0])); 
    for y0, y1 in ((Y0, WY - .72), (WY + .72, Y1)): y = np.linspace(y0, y1, 8); kt.add(K.grid(np.stack([S(np.full(8, s_), y, sd, o) for s_, o in ((.885, .0), (.885, .05), (.935, .05), (.935, .0))], 1), cv=True, flip=sd == 1), brass, .006)
    # window flange and tunnel, inside
    mt = look((sd * 1.505, WY, WZ), (-sd, 0, 0)); kt.add(K.cring([(.565, -.47), (.60, -.47), (.60, -.06), (.80, -.10), (.80, .02), (.785, .04), (.745, .055), (.62, .06), (.585, .04), (.565, .0)], 80), brass, .006, mt, smooth=35); a_ = np.linspace(0, 2 * pi, 32, endpoint=False); kt.add(K.rivets(np.c_[.69 * cos(a_), .69 * sin(a_), 0 * a_ + .057], np.tile((0, 0, 1.), (32, 1)), .017), brassd, m=mt, smooth=60)
    for q in range(4): qa = q * pi / 2 + pi / 4; kt.add(K.lathe([(.035, 0), (.035, .035), (.016, .04), (.016, .06)], 8), brass, .003, mt @ xf((.69 * cos(qa), .69 * sin(qa), .055))); kt.add(K.box(.10, .022, .02), brassd, .005, mt @ xf((.69 * cos(qa), .69 * sin(qa), .115), (0, 0, qa)))
    kg = K.Kit(GL, root); kg.add(K.disc(.565, .075, .05, 56, 4), glass, m=look((sd * 1.93, WY, WZ), (sd, 0, 0)), smooth=180); kg.flush('winglass')
# ribs all round
for y in ribs:
    for sd in (1, -1):
        for a, b, kit in ((0, 1.78, kits[sd]), (1.78, SL, kc)):
            if abs(y - WY) < .7: continue
            s = np.linspace(a, b, 24); sec = [(-.045, 0), (-.045, .05), (-.02, .085), (.02, .085), (.045, .05), (.045, 0)]; kit.add(K.grid(np.stack([S(s, y + dy, sd, o) for dy, o in sec], 1), cv=True, flip=sd == -1), brassd if y > -5 else brass, .006, smooth=35); sr = np.arange(a + .06, b, .11); p = S(sr, y, sd, .086); n = S(sr, y, sd, .2) - p; kit.add(K.rivets(p, n, .010), brass, smooth=60)
for z in (0,): kc.add(K.bar((0, Y0, 2.30), (0, Y1, 2.30), .14, .05), brassd, .008)
kits[1].flush('wallL'); kits[-1].flush('wallR')
# ---- floor: planks, wet grating, threshold into the glass nose ----
for i in range(20):
    x = -1.425 + i * .15
    if abs(x) < .36: continue
    c = [Y0 if abs(x) < 1.1 else -4.72] + sorted(rg.uniform(-4, 1, 2)) + [Y1]
    for a, b in zip(c[:-1], c[1:]): t = 1 + rg.uniform(-.3, .15); ks.add(K.box(.146, b - a - .004, .04), fl, .005, xf((x, (a + b) / 2, -.02 + rg.uniform(-.0015, .0015))), tint=(t, t * .98, t))
ks.add(K.box(.76, 6.6, .02), wet, 0, xf((0, -1.6, -.11))); [ks.add(K.box(.05, 6.7, .06), brass, .006, xf((sx * .375, -1.6, -.026))) for sx in (1, -1)]
for i in range(15): ks.add(K.box(.013, 6.6, .032), brassd, .002, xf((-.33 + i * .0472, -1.6, -.018)))
for y in np.arange(-4.85, 1.65, .16): ks.add(K.box(.70, .012, .026), iron, .002, xf((0, y, -.022)))
a = np.linspace(pi, 2 * pi, 40); half = np.c_[1.12 * cos(a), -5.2 + 1.0 * sin(a)]; ks.add(K.prism(half, .04, -.04), fl, .006, tint=(.9, .9, .9)); ks.add(K.tube(np.c_[half * [1.01, 1] + [0, 0], 0 * a + .0], .03, 8), brass, smooth=60); ks.add(K.prism(np.r_[half, half[:1]] * [1.0, 1] + [0, .05], 1.2, -1.25), oaky, .0)
rl = np.c_[1.0 * cos(a[3:-3]), -5.2 + .88 * sin(a[3:-3]), 0 * a[3:-3] + .92]; ks.add(K.tube(rl, .022, 9), brass, smooth=60); ks.add(K.tube(rl - (0, 0, .4), .012, 7), brassd, smooth=60)
for p in rl[::6]: ks.add(K.lathe([(.04, 0), (.018, .03), (.014, .9), (.026, .92)], 12), brass, .002, xf((p[0], p[1], 0)), smooth=45)
# collar between room and nose
q = np.linspace(0, 2 * pi, 80, endpoint=False); cc = lambda r_, y, d=0.: np.c_[r_ * cos(q), 0 * q + y, .98 + r_ * sin(q)]
sq = np.array([np.interp(0, [0], [0])]); sect = []
for s, sd in [(x, 1) for x in np.linspace(.0, SL, 30)] + [(x, -1) for x in np.linspace(SL, .0, 30)][1:]: sect.append(S(s, -5.14, sd, -.02))
sect = np.array(sect); ang = np.arctan2(sect[:, 2] - .98, sect[:, 0]); outc = np.c_[1.52 * cos(ang), 0 * ang - 5.27, .98 + 1.52 * sin(ang)]; ks.add(K.grid(np.stack([sect * [.985, 1, .985] + (0, .03, .01), sect * [.955, 1, .955] + (0, .01, .04), outc * [.985, 1, 1] , outc + (0, -.05, 0)], 0)), brass, .0, smooth=50); p = (sect * .5 + outc * .5)[2:-2:2]; ks.add(K.rivets(p + (0, .012, 0), np.tile((0, 1., 0), (len(p), 1)), .016), brassd, smooth=60)
# ---- helm ----
hm = C.empty('SUB_INT_HELM', (0, -4.12, 1.16), CORE, root, .2); hm.rotation_euler = (-.12, 0, 0); hr = C.empty('SUB_INT_HELM_R', (0, 0, 0), CORE, hm, .1); K.drv(hr, 'rotation_euler', 1, 'h*6.283185', h=(root, 'helm')); kh = K.Kit(CORE, hr); mt = look((0, 0, 0), (0, 1, 0), (0, 0, 1))
kh.add(K.cring([(.335, -.022), (.405, -.022), (.41, 0), (.405, .022), (.335, .022), (.33, 0)], 64), oak, .006, mt, smooth=35); kh.add(K.cring([(.355, .0225), (.385, .0225), (.385, .028), (.355, .028)], 64), brass, .002, mt); kh.add(K.lathe([(.085, -.05), (.09, .0), (.085, .05), (.05, .07), (.03, .085), (0, .088)], 28), brass, .004, mt, smooth=40)
for i in range(8):
    b = i * pi / 4; mm = mt @ xf(rot=(0, 0, b)) @ xf(rot=(0, pi / 2, 0)); kh.add(K.lathe([(.022, .07), (.026, .11), (.018, .16), (.024, .22), (.017, .30), (.022, .335), (.022, .405), (.014, .42), (.018, .45), (.025, .50), (.023, .55), (.014, .575), (0, .58)], 12), oak, .0, mm, smooth=60, tint=1 + .15 * rg.uniform(-1, 1)); kh.add(K.lathe([(.024, .407), (.021, .415)], 12), brass, .001, mm); kh.add(K.rivets([(.37 * cos(b + pi / 8), .37 * sin(b + pi / 8), .028)], [(0, 0, 1.)], .012), brassd, m=mt, smooth=60)
kh.flush('helm'); C.empty('MARK_helm_hand_L', (.27, .035, .22), CORE, hr); C.empty('MARK_helm_hand_R', (-.27, .035, .22), CORE, hr)
ks.add(K.lathe([(.26, 0), (.265, .03), (.21, .07), (.13, .14), (.105, .3), (.10, .78), (.13, .86), (.15, .9), (.15, .95)], 32), brass, .005, xf((0, -4.42, 0)), smooth=40); ks.add(K.box(.2, .3, .36, .8, .8), oak, .02, xf((0, -4.34, 1.08))); ks.add(K.lathe([(.17, .95), (.19, .98), (.19, 1.28), (.17, 1.33)], 32), brass, .005, xf((0, -4.60, 0)), smooth=40); ks.add(K.ball(.165, 24, 12), glass, m=xf((0, -4.60, 1.34)), smooth=180); ks.add(K.lathe([(.15, 0), (.15, .01), (0, .012)], 28), paper, m=xf((0, -4.6, 1.33))); ks.add(K.bar((0, -4.7, 1.35), (0, -4.5, 1.35), .02, .005), red); [ks.add(K.ring(.17, .012, 28, 7), brass, m=xf((0, -4.60, 1.35), (pi / 2, 0, b)), smooth=60) for b in (0, pi / 2)]
for sx in (1, -1): ks.add(K.ball(.06, 16, 10), (green, red)[sx > 0], m=xf((sx * .24, -4.6, 1.2)), smooth=180); ks.add(K.bar((sx * .17, -4.6, 1.2), (sx * .22, -4.6, 1.2), .04, .02), brass, .004)
# floor levers in quadrants, engine telegraph
for i, (x, y) in enumerate(((.62, -4.05), (.72, -4.05), (.82, -4.05), (-.66, -4.05), (-.78, -4.05))):
    pv = C.empty(f'SUB_INT_LEVER{i}', (x, y, .10), CORE, root, .1); K.drv(pv, 'rotation_euler', 0, f'{(-.35, .2, .4, -.2, .35)[i]}+l*{(.6, -.5, .4, .5, -.6)[i]}', l=(root, 'levers')); kv = K.Kit(CORE, pv); kv.add(K.bar((0, 0, 0), (0, 0, .78), .028, .012, (0, 1, 0)), steel, .003); kv.add(K.lathe([(.012, .76), (.022, .80), (.026, .86), (.02, .92), (0, .94)], 12), (red, brass, green, brass, oak)[i], smooth=60); kv.add(K.bar((0, .02, .6), (0, .035, .84), .008, .008), brass); kv.flush('lever')
    ks.add(K.prism(np.r_[[(-.26, 0), (.26, 0)], np.c_[.26 * cos(np.linspace(.0, pi, 14)), .02 + .2 * sin(np.linspace(0, pi, 14))]], .016), brassd, .004, xf((x + .03, y, .0), (pi / 2, 0, pi / 2))); ks.add(K.box(.09, .56, .03), iron, .006, xf((x + .01, y, .015)))
ks.add(K.lathe([(.14, 0), (.09, .06), (.06, .2), (.055, .85), (.10, .92)], 24), brass, .004, xf((-.98, -4.45, 0)), smooth=40); mt = look((-.98, -4.45, 1.08), (.35, 1, .25)); ks.add(K.lathe([(.17, -.07), (.19, -.05), (.19, .05), (.17, .07), (.155, .07), (.155, .055), (0, .055)], 36), brass, .004, mt, smooth=40)
for i in range(6): b = i * pi / 5; ks.add(K.prism([(.05 * cos(b), .05 * sin(b)), (.145 * cos(b - .28), .145 * sin(b - .28)), (.148 * cos(b), .148 * sin(b)), (.145 * cos(b + .28), .145 * sin(b + .28))], .003, .056), (cream, dado)[i % 2], 0, mt)
ks.add(K.bar((0, 0, .075), (.09, .20, .075), .02, .012, (0, 0, 1)), brass, .004, mt); ks.add(K.ball(.028, 12, 8), red, m=mt @ xf((.095, .215, .075)), smooth=180)
# speaking tubes
for x, h, r_ in ((.98, 1.34, .075), (1.10, 1.22, .055)): p = K.curve([(x + .25, -4.4, 2.0), (x + .22, -4.4, 1.6), (x + .02, -4.36, h + .02), (x - .02, -4.22, h), (x - .02, -4.14, h + .01)], 30); ks.add(K.tube(p, .022, 9), brass, smooth=60); ks.add(K.lathe([(.022, -.01), (.026, .02), (.04, .06), (r_, .10), (r_ * 1.08, .105), (r_ * .98, .10), (.02, .03)], 28, False), brass, .0, look(p[-1], (0, 1, .15)), smooth=60); ks.add(K.tube(K.curve([p[-1] + (0, .08, -.04), p[-1] + (.02, .1, -.22), p[-1] + (.05, .02, -.3)], 12), .004, 5), brassd, smooth=60)
ks.flush('core')
# ---- valve wall (+X) ----
kv = K.Kit(WL, root)
def flange(mt, r, m=brass): kv.add(K.lathe([(r * 1.75, -.018), (r * 1.75, .018)], 18), m, .004, mt); a = np.linspace(0, 2 * pi, 6, endpoint=False); kv.add(K.rivets(np.c_[r * 1.42 * cos(a), r * 1.42 * sin(a), 0 * a + .018], np.tile((0, 0, 1.), (6, 1)), .009, 6), brassd, m=mt, smooth=60)
def pipe(pts, r, m, fl_=(), n=44):
    p = K.curve(pts, n) if len(pts) > 2 else np.array(pts, float); kv.add(K.tube(p, r, 12), m, smooth=60, tint=1 + rg.uniform(-.15, .12))
    for u in fl_: i = int(u * (len(p) - 2)); a, b = (p[i], p[i + 1]) if len(p) > 2 else (p[0] + (p[1] - p[0]) * u, p[1]); flange(look(a, b - a), r)
def elbow(pts, r, c=.12):
    """Polyline with rounded corners."""
    P_ = [np.asarray(q, float) for q in pts]; o = [P_[0]]
    for a, b, d in zip(P_[:-2], P_[1:-1], P_[2:]):
        u, w = (a - b) / np.linalg.norm(a - b), (d - b) / np.linalg.norm(d - b); s = b + u * c; e = b + w * c; o += [(1 - t)**2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, 8)]
    return np.array(o + [P_[-1]])
def pipe2(pts, r, m, fl_=(), c=.12):
    p = elbow(pts, r, c); kv.add(K.tube(p, r, 12), m, smooth=60, tint=1 + rg.uniform(-.15, .12)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for u in fl_: x = np.array([np.interp(u * s[-1], s, p[:, k]) for k in range(3)]); y = np.array([np.interp(u * s[-1] + .01, s, p[:, k]) for k in range(3)]); flange(look(x, y - x), r)
for i, y in enumerate((-3.75, -3.55, -3.2, -3.02)): pipe2([(1.36, y, 0), (1.36, y, .55 + .1 * i), (1.38, y + .0, 1.5 + .06 * i), (1.02, y, 2.02), (.6 - .08 * i, y, 2.16), (.6 - .08 * i, 1.7, 2.16)], .034 + .01 * (i % 2), (copper, teal, brass, copper)[i], (.05, .3, .42, .7))
pipe2([(1.30, -4.1, .30), (1.30, -1.5, .30)], .06, teal, (.08, .36, .64, .92)); pipe2([(1.40, -4.1, .62), (1.40, -1.42, .62), (1.40, -1.42, 0)], .038, copper, (.1, .33, .55, .8)); pipe2([(1.42, -4.0, 1.78), (1.42, -1.55, 1.78), (1.42, -1.55, .7)], .03, brass, (.1, .4, .7)); pipe2([(1.36, -2.75, .3), (1.36, -2.75, 1.25), (1.36, -1.9, 1.25), (1.36, -1.9, .3)], .05, copper, (.1, .9), .16)
SM = []
def wheel(p, n, R_, m, stem=.1, mat_idx=0):
    """Small handwheel on a stem; turns with 'valves'."""
    p, n = np.asarray(p, float), np.asarray(n, float); mt = look(p, n); kv.add(K.lathe([(.034, -.03), (.04, .0), (.04, .02), (.022, .035), (.014, .05), (.014, stem)], 14), brass, .003, mt); q = C.empty('SUB_INT_VALVE', p + n / np.linalg.norm(n) * stem, WL, root, .08); q.rotation_mode = 'QUATERNION'; from mathutils import Matrix; q.rotation_quaternion = Matrix(mt[:3, :3].tolist()).to_quaternion(); w = C.empty('SUB_INT_VALVE_R', (0, 0, 0), WL, q, .05); K.drv(w, 'rotation_euler', 2, f'v*{(1, -.7, .5, -1.2)[len(SM) % 4] * 6.283:.3f}+{rg.uniform(0, 6):.2f}', v=(root, 'valves')); kk = K.Kit(WL, w); kk.add(K.handwheel(R_, max(.008, R_ * .075), 5, R_ * .2, R_ * .18), m, smooth=60); kk.flush('hw'); SM.append(w)
for i, (y, z, R_, m) in enumerate(((-3.75, 1.02, .095, red), (-3.55, 1.22, .08, brass), (-3.38, .62, .10, green), (-3.2, 1.10, .085, red), (-3.02, 1.42, .075, brass), (-3.02, .92, .09, green), (-2.95, .30, .12, red), (-2.35, .30, .12, brass), (-1.72, .62, .09, red), (-1.55, 1.38, .08, green), (-2.62, 1.78, .08, brass), (-1.68, .95, .065, brass), (-3.9, .30, .11, brassd))): wheel((1.33 if z > .35 else 1.23, y, z), (-1, rg.uniform(-.06, .06), rg.uniform(-.03, .12)), R_, m, .07 + .05 * rg.random())
# the big valve
bp = np.array((1.33, -2.33, 1.25)); mt = look(bp, (-1, 0, .08)); kv.add(K.lathe([(.15, -.06), (.16, .0), (.15, .05), (.09, .07), (.07, .10), (.045, .12), (.035, .30)], 28), verd, .004, mt, smooth=40); a = np.linspace(0, 2 * pi, 10, endpoint=False); kv.add(K.rivets(np.c_[.125 * cos(a), .125 * sin(a), 0 * a + .055], np.tile((0, 0, 1.), (10, 1)), .014), brass, m=mt, smooth=60); [kv.add(K.tube([(.11 * cos(b), .11 * sin(b), .03), (.05 * cos(b), .05 * sin(b), .26)], .014, 7), brass, m=mt, smooth=60) for b in (.6, 2.7, 4.8)]
from mathutils import Matrix
bv = C.empty('SUB_INT_BIGVALVE', (mt @ np.array((0, 0, .30, 1)))[:3], WL, root, .2); bv.rotation_mode = 'QUATERNION'; bv.rotation_quaternion = Matrix(mt[:3, :3].tolist()).to_quaternion(); br_ = C.empty('SUB_INT_BIGVALVE_R', (0, 0, 0), WL, bv, .1); K.drv(br_, 'rotation_euler', 2, 'v*6.283185', v=(root, 'valve')); kk = K.Kit(WL, br_); kk.add(K.handwheel(.36, .021, 6, .06, .05, 64), red, smooth=60, tint=1.05); a = np.linspace(0, 2 * pi, 24, endpoint=False); kk.add(K.many(K.ball(.024, 8, 6, (1, 1, .9)), [xf((.363 * cos(b), .363 * sin(b), 0)) for b in a]), red, smooth=60); kk.add(K.lathe([(.05, .05), (.05, .075), (.025, .09), (0, .095)], 8), brass, .003); kk.flush('bigvalve')
for n, b in (('L', 25), ('R', 155)): C.empty(f'MARK_valve_hand_{n}', (.36 * cos(b * D2R) * (1), .36 * sin(b * D2R), .0), WL, br_, .08)
# gauges
def gauge(p, n, r, seed):
    mt = look(p, n); kv.add(K.lathe([(r * .9, -.05), (r * 1.08, -.045), (r * 1.16, -.01), (r * 1.18, .01), (r * 1.10, .03), (r * 1.0, .028), (r * .98, .012)], 36, False), brass, .003, mt, smooth=40); kv.add(K.disc(r, .0, .0, 36, 1), paper, m=mt, tint=(1.05, 1.02, .95)); kv.add(K.disc(r * 1.0, .024, .014, 30, 3), glass, m=mt, smooth=180); a = np.linspace(-2.3, 2.3, 23) + pi / 2
    for i, b in enumerate(a): l = .16 if i % 4 == 0 else .09; kv.add(K.bar((r * (.9 - l) * cos(b), r * (.9 - l) * sin(b), .002), (r * .9 * cos(b), r * .9 * sin(b), .002), r * (.045 if i % 4 == 0 else .022), .001, (0, 0, 1)), black, m=mt)
    b = np.linspace(-2.3, -1.45, 8) + pi / 2; kv.add(K.grid(np.stack([np.c_[r * q * cos(b), r * q * sin(b), 0 * b + .0015] for q in (.62, .70)], 0)), red, m=mt); q = C.empty('SUB_INT_GAUGE', p, WL, root, .05); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = Matrix(mt[:3, :3].tolist()).to_quaternion(); w = C.empty('SUB_INT_NEEDLE', (0, 0, .006), WL, q, .03); f1, f2 = rg.uniform(1.5, 4), rg.uniform(7, 13); K.drv(w, 'rotation_euler', 2, f'{2.2 - seed * .8:.2f}-p*{3.4 - seed:.2f}+0.09*sin(t*{f1:.2f}+{seed * 5:.2f})+0.03*sin(t*{f2:.2f})', p=(root, 'pressure'), t=(root, 't')); kk = K.Kit(WL, w); kk.add(K.prism([(-r * .05, -r * .22), (r * .05, -r * .22), (r * .02, r * .5), (0, r * .78), (-r * .02, r * .5)], .002), black); kk.add(K.lathe([(r * .1, 0), (r * .08, .004), (0, .005)], 12), brass); kk.flush('needle')
kv.add(K.box(1.02, .62, .03), oak, .012, look((1.44, -3.35, 1.52), (-1, 0, .16)) @ xf(rot=(0, 0, 0)))
for i, (y, z, r_) in enumerate(((-3.68, 1.60, .105), (-3.40, 1.64, .13), (-3.10, 1.58, .10), (-3.66, 1.36, .07), (-3.48, 1.38, .06), (-3.30, 1.36, .075), (-3.10, 1.33, .06), (-2.72, 1.52, .09), (-1.94, 1.55, .115), (-1.74, 1.72, .07), (-2.45, .72, .08))): gauge((1.40 if i < 7 else 1.36, y, z), (-1, 0, -.12 if i < 7 else .05), r_, i / 11)
kv.flush('valves')
# ---- chart table under the port window ----
tb = K.Kit(WL, root); tx, ty, tz = 1.20, -.62, .80; tb.add(K.box(.66, 1.36, .045), oaky, .008, xf((tx, ty, tz))); tb.add(K.tube([(tx - .34, ty - .68, tz + .02), (tx - .34, ty + .68, tz + .02)], .016, 8), brass, smooth=60)
for y in (-.6, .6): tb.add(K.lathe([(.05, 0), (.055, .03), (.03, .08), (.034, .4), (.026, .7), (.045, .78)], 16), oak, .003, xf((tx - .26, ty + y, 0)), smooth=45)
tb.add(K.box(.58, 1.2, .10), oaky, .008, xf((tx + .02, ty, tz - .08))); [tb.add(K.box(.014, .36, .075), honey, .006, xf((tx - .275, ty + y, tz - .08))) for y in (-.4, 0, .4)]; [tb.add(K.ball(.016, 10, 7), brass, m=xf((tx - .295, ty + y, tz - .08)), smooth=180) for y in (-.4, 0, .4)]
def sheet(cx, cy, sx, sy, rz, curl, m=paper, h=.0, t=1.):
    u, v_ = np.linspace(-1, 1, 24), np.linspace(-1, 1, 10); U, V_ = np.meshgrid(u, v_, indexing='ij'); z = curl * np.maximum(np.abs(U) - .72, 0)**2 * 12 + .002 * sin(U * 4 + V_ * 3); X = U * sx / 2 * (1 - .06 * (np.abs(U) > .8)); tb.add(K.grid(np.stack([X, V_ * sy / 2, z], -1)), m, m=xf((cx, cy, tz + .026 + h), (0, 0, rz)), smooth=180, tint=t)
sheet(tx - .02, ty - .1, .92, .52, 1.5, .05); sheet(tx - .08, ty + .38, .5, .4, 1.2, .03, h=.004, t=.92); ink = M.paint('DEEP_ink', '#4a6a72', shade='#2a3a48', light='#7fa0a0', stroke=20, rough=.9)
for s in range(5): # painted coast lines and a course, no lettering
    b = np.linspace(0, 1, 40); q = np.c_[-.20 + .40 * b, -.45 + .16 * s + .07 * C.fbm(np.c_[b, 0 * b + s], 3., 4, s), 0 * b]; tb.add(K.tube(q[:, [1, 0, 2]] * (.85, 1, 1), .0014 if s else .0022, 4, caps=False), ink if s != 2 else red, m=xf((tx - .02, ty - .1, tz + .030), (0, 0, 1.5)))
mt = xf((tx - .10, ty - .34, tz + .028)); tb.add(K.lathe([(.075, 0), (.08, .01), (.08, .045), (.07, .05), (.066, .03), (0, .03)], 30), brass, .003, mt, smooth=40); tb.add(K.disc(.066, .034, .033, 24, 1), paper, m=mt); tb.add(K.prism([(-.006, 0), (0, -.05), (.006, 0), (0, .05)], .002, .036), red, m=mt @ xf(rot=(0, 0, .7))); tb.add(K.disc(.068, .052, .046, 24, 2), glass, m=mt, smooth=180); tb.add(K.lathe([(.08, 0), (.08, .012), (.02, .02), (0, .02)], 30), brass, .003, mt @ xf((-.09, .06, .05), (0, -1.9, .6)), smooth=40)
for sg in (1, -1): tb.add(K.tube([(tx - .05 + sg * .035, ty + .16, tz + .035), (tx - .05, ty + .02, tz + .05)], [.002, .005], 6), brass, smooth=60)
for i, (dy, l, r_) in enumerate(((.60, .52, .028), (.545, .56, .024), (.575, .5, .022))): tb.add(K.tube(np.c_[np.linspace(-l / 2, l / 2, 6), np.zeros(6), np.zeros(6)], r_, 16), paper, m=xf((tx + .0, ty + dy, tz + .05 + (i == 2) * .042), (0, 0, .05 * i)), smooth=50, tint=1 - .08 * i); tb.add(K.ring(r_ * 1.05, .004, 16, 6), (red, leather, brass)[i], m=xf((tx + .0, ty + dy, tz + .05 + (i == 2) * .042), (0, pi / 2, .05 * i)), smooth=60)
def mug(k_, mt, m, h=.09, r_=.04): k_.add(K.lathe([(r_ * .92, 0), (r_, .006), (r_ * .97, h * .5), (r_, h), (r_ * .93, h + .002), (r_ * .9, h * .8), (r_ * .88, .012), (0, .01)], 24), m, .0015, mt, smooth=45); k_.add(K.tube(K.curve([(r_ * .95, 0, h * .8), (r_ * 1.6, 0, h * .75), (r_ * 1.65, 0, h * .35), (r_ * .95, 0, h * .22)], 14), .006, 7), m, m=mt, smooth=60)
mug(tb, xf((tx - .24, ty + .30, tz + .024), (0, 0, 2.6)), cream); tb.add(K.disc(.036, .06, .06, 16, 1), leatherd, m=xf((tx - .24, ty + .30, tz + .024)))
for i, (h, w, m) in enumerate(((.20, .035, wgrn), (.17, .04, leather), (.22, .03, wblue), (.18, .045, ochre), (.19, .03, leatherd))): tb.add(K.box(.14, w, h), m, .005, xf((tx + .20, ty - .62 + .05 * i, tz + .024 + h / 2), (0, 0, 0))); tb.add(K.box(.13, w * .8, h * .96), paper, .001, xf((tx + .197, ty - .62 + .05 * i, tz + .026 + h / 2)))
la = np.array((tx + .16, ty + .55, tz + .024)); tb.add(K.lathe([(.07, 0), (.07, .015), (.02, .03)], 24), brass, .003, xf(la)); pt = K.curve([la + (0, 0, .02), la + (.02, .05, .25), la + (-.05, .0, .42), la + (-.18, -.10, .44)], 24); tb.add(K.tube(pt, .009, 8), brass, smooth=60); mt = look(pt[-1], (-.25, -.15, -1)); tb.add(K.lathe([(.018, -.03), (.03, .0), (.085, .07), (.088, .075), (.08, .07), (.02, .005)], 26, False), green, .002, mt, smooth=50); tb.add(K.ball(.024, 12, 8), bulb, m=mt @ xf((0, 0, .04)), smooth=180); li = L.light('SPOT', 'SUB_INT_tablelamp', pt[-1] + (-.01, -.005, -.05), pt[-1] + (-.2, -.15, -1), 26, '#ffc070', .04, angle=130, blend=.9, c=LP, parent=root); K.drv(li.data, 'energy', None, '26*l', l=(root, 'lights'))
tb.flush('chart')
# stool
ko = K.Kit(CORE, root); ko.add(K.lathe([(.16, .44), (.17, .46), (.165, .49), (.1, .505), (0, .507)], 24), ochre, .004, xf((.62, -.35, 0)), smooth=60); [ko.add(K.tube([(.62 + .1 * cos(b), -.35 + .1 * sin(b), .45), (.62 + .19 * cos(b), -.35 + .19 * sin(b), 0)], [.017, .021], 9), oak, smooth=60) for b in (.4, 2.5, 4.6)]; ko.add(K.ring(.15, .010, 28, 7), brass, m=xf((.62, -.35, .2)), smooth=60)
# ---- window bench on the starboard side: Pip kneels here ----
kw = K.Kit(WR, root); by, bz, bd = WY, .40, .56; bx = -1.27
kw.add(K.box(bd, 1.62, .05), oaky, .01, xf((bx, by, bz - .10))); kw.add(K.box(.03, 1.56, .28), oaky, .006, xf((bx + bd / 2 - .03, by, .15)))
for y in (-.52, 0, .52): kw.add(K.box(.02, .44, .20), honey, .008, xf((bx + bd / 2 - .012, by + y, .15))); kw.add(K.ring(.03, .007, 20, 7), brass, m=look((bx + bd / 2 + .008, by + y, .17), (1, 0, 0)), smooth=60)
def cushion(cx, cy, cz, sx, sy, h, m, nx=3, ny=8, tint=1., mt=None, kit=None):
    """Buttoned pad."""
    u, v_ = np.linspace(-1, 1, 44), np.linspace(-1, 1, 110); U, V_ = np.meshgrid(u, v_, indexing='ij'); e = ((1 - abs(U)**8) * (1 - abs(V_)**14))**.42; tu = abs(sin((U + 1) * nx * pi / 2)) ** .45; tv = abs(sin((V_ + 1) * ny * pi / 2))**.45; z = h * e * (.62 + .38 * tu * tv) + .003 * C.fbm(np.c_[U.ravel() * 4, V_.ravel() * 12], 1., 3).reshape(U.shape); top = np.stack([U * sx / 2, V_ * sy / 2, z], -1); bot = np.stack([U * sx / 2, V_ * sy / 2, -h * .35 * e], -1); q = xf((cx, cy, cz)) if mt is None else mt; kk = kit or kw; kk.add(K.grid(top), m, m=q, smooth=180, tint=tint); kk.add(K.grid(bot, flip=True), m, m=q, smooth=180, tint=tint)
    U2 = np.linspace(-1, 1, nx + 1)[1:-1]; V2 = np.linspace(-1, 1, ny + 1)[1:-1]; pts = [(x * sx / 2, y * sy / 2, h * .62 + .004) for x in U2 for y in V2]; kk.add(K.rivets(pts, np.tile((0, 0, 1.), (len(pts), 1)), .012), brassd, m=q, smooth=60)
cushion(bx, by, bz - .055, bd, 1.58, .09, ochre)
def pillow(mt, sx, sy, h, m, tint=1.): u = np.linspace(-1, 1, 26); U, V_ = np.meshgrid(u, u, indexing='ij'); e = ((1 - U**4) * (1 - V_**4)); e = np.maximum(e, 0)**.5; n = 1 - .07 * (1 - np.maximum(abs(U), abs(V_))**.5); X, Y_ = U * sx / 2 * (1 - .10 * V_**2 * 0 - .08 * (1 - V_**2) * U**2), V_ * sy / 2 * (1 - .08 * (1 - U**2) * V_**2); w = .012 * C.fbm(np.c_[U.ravel(), V_.ravel()], 2.5, 3, sx * 9).reshape(U.shape); kw.add(K.grid(np.stack([X, Y_, h * e + w * e], -1)), m, m=mt, smooth=180, tint=tint); kw.add(K.grid(np.stack([X, Y_, -h * e + w * e], -1), flip=True), m, m=mt, smooth=180, tint=tint); s = np.linspace(-1, 1, 20); q = np.r_[np.c_[s, 0 * s - 1], np.c_[0 * s + 1, s], np.c_[-s, 0 * s + 1], np.c_[0 * s - 1, -s]]; kw.add(K.tube(np.c_[q[:, 0] * sx / 2 * (1 - .08 * (1 - q[:, 1]**2) * q[:, 0]**2), q[:, 1] * sy / 2 * (1 - .08 * (1 - q[:, 0]**2) * q[:, 1]**2), 0 * q[:, 0]], .006, 6, True), rope, m=mt, smooth=60)
pillow(xf((-1.36, .06, .55), (0, -.95, .25)), .34, .36, .07, wblue); pillow(xf((-1.30, -1.26, .54), (0, -.75, -.3)), .32, .32, .065, wgrn)
# folded blanket at the end of the bench
for i in range(3): kw.add(K.box(.36 - .015 * i, .26, .03), wgrey, .013, xf((-1.18, -1.22 + .0, .425 + .031 * i), (0, 0, .06 * i)), seg=3, tint=(1, .97, .9) if i % 2 else (1.1, .85, .7))
# paper star and pine sprigs round the window
gm = M.paint('DEEP_pine', '#4c7a4a', shade='#1b3a34', light='#a9c884', stroke=30, rough=.7, tint_attr='tint'); b = np.linspace(-.35, pi + .35, 150)
for q in b:
    for j in range(11):
        p = np.array((-1.47 + rg.uniform(-.02, .03), WY + .86 * cos(q), WZ + .86 * sin(q))); d = np.array((rg.uniform(.1, .7), -sin(q) * rg.choice([-1, 1]) + rg.normal(0, .5), cos(q) * rg.choice([-1, 1]) * .8 + rg.normal(0, .5))); d /= np.linalg.norm(d); l = rg.uniform(.04, .085); kw.add(K.tube([p, p + d * l * .6, p + d * l + (0, 0, -.006)], [.0046, .004, .001], 4, caps=False), gm, smooth=60, tint=rg.uniform(.7, 1.3))
kw.add(K.rope(np.c_[0 * b - 1.49, WY + .86 * cos(b), WZ + .86 * sin(b)], .012), gm, smooth=60); berry = M.paint('DEEP_berry', '#d8a23c', shade='#7a4418', light='#ffe29a', stroke=30, rough=.25, metal=.6)
for q in np.linspace(-.2, pi + .2, 13): kw.add(K.ball(.016, 12, 8), berry, m=xf((-1.42, WY + .86 * cos(q) + rg.normal(0, .012), WZ + .86 * sin(q) - .012)), smooth=180)
kw.flush('window')
# ---- parcel rack ----
kr = K.Kit(RK, root); ry0, ry1, rd = -3.60, -1.62, .40; rx = -1.33; cy_, SHZ = -2.52, 1.0
for z in (.46, SHZ, 1.56): xx = rx + (.0 if z < 1.5 else .06); kr.add(K.box(rd, ry1 - ry0, .035), oaky, .006, xf((xx, (ry0 + ry1) / 2, z - .0175))); kr.add(K.tube([(xx + rd / 2 + .01, ry0, z + .075), (xx + rd / 2 + .01, ry1, z + .075)], .011, 8), brass, smooth=60); [kr.add(K.tube([(xx + rd / 2 + .01, y, z - .01), (xx + rd / 2 + .01, y, z + .075)], .008, 7), brass, smooth=60) for y in np.linspace(ry0 + .05, ry1 - .05, 6) if not (abs(y - cy_) < .24 and z == SHZ)]
for y in (ry0, cy_ - .33, cy_ + .33, ry1): kr.add(K.box(rd - .02, .032, 1.72), oak, .006, xf((rx, y, .92)))
def bow(kit, mt, m, s=.05):
    for sg in (1, -1): b = np.linspace(0, 1, 16); q = np.c_[sg * s * 1.5 * sin(b * pi)**.8 * (1.0), 0 * b, s * .9 * sin(b * 2 * pi) * .7 + s * .35 * sin(b * pi)]; w = s * .38 * (.35 + .65 * sin(b * pi)); kit.add(K.grid(np.stack([q + np.c_[0 * b, w, 0 * b], q - np.c_[0 * b, w, 0 * b]], 1)), m, m=mt, smooth=180); t_ = np.linspace(0, 1, 8); q = np.c_[sg * s * 1.6 * t_, sg * .2 * s * t_ + s * .3 * t_, s * .12 * sin(t_ * 5) + .002]; kit.add(K.grid(np.stack([q + (0, s * .22, 0), q - (0, s * .22, 0)], 1)), m, m=mt, smooth=180)
    kit.add(K.ball(s * .28, 10, 7, (1, 1.2, .8)), m, m=mt @ xf((0, 0, s * .15)), smooth=180)
pap = {n: M.paint('DEEP_wrap_' + n, a, shade=b, light=c, stroke=15, rough=.62, kind='paper', tint_attr='tint') for n, a, b, c in (('kraft', '#a77c4c', '#4e3324', '#dcb380'), ('green', '#3c6a4e', '#17302f', '#86b184'), ('blue', '#36547a', '#182340', '#7ba0c6'), ('cream', '#d8c6a0', '#83705c', '#fff1d0'), ('plum', '#6a3a52', '#2c1428', '#b07c90'), ('teal', '#2c7074', '#113038', '#7cc0b4'))}; rib = {n: M.paint('DEEP_rib_' + n, a, shade=b, light=c, stroke=26, rough=.35, sheen=.3, tint_attr='tint') for n, a, b, c in (('cream', '#e6d6b0', '#8c765c', '#fff6dc'), ('silver', '#aab6c4', '#4c5870', '#f0f6ff'), ('green', '#35664a', '#122c2c', '#88b88a'), ('rust', '#b5602e', '#5a2418', '#f0a868'))}
def parcel(kit, mt, sx, sy, sz, p, r_, string=False):
    kit.add(K.box(sx, sy, sz), pap[p], .007, mt @ xf((0, 0, sz / 2)), seg=3, tint=1 + rg.uniform(-.12, .12)); m = rib[r_] if not string else rope; w = .028 if not string else .005; e = .0025
    if string: [kit.add(K.box(*d), m, .001, mt @ xf((0, 0, sz / 2))) for d in ((w, sy + .008, sz + .008), (sx + .008, w, sz + .008))]
    else: [kit.add(K.box(*d), m, .0015, mt @ xf((0, 0, sz / 2))) for d in ((w, sy + e * 2, sz + e * 2), (sx + e * 2, w, sz + e * 2))]
    bow(kit, mt @ xf((0, 0, sz + .004), (0, 0, rg.uniform(0, 3))), m, .05 if not string else .035)
KS = ['kraft', 'cream', 'green', 'blue', 'kraft', 'plum', 'teal', 'cream']; RS = list(rib)
for z in (.46, SHZ, 1.56):
    y = ry0 + .10
    while y < ry1 - .2:
        sx, sy, sz = rg.uniform(.2, .32), rg.uniform(.16, .30), rg.uniform(.12, .34 if z < 1.5 else .22); c = y + sy / 2
        if z == SHZ and c + sy / 2 > cy_ - .34 and y < cy_ + .34: y = cy_ + .36; continue
        if c + sy / 2 > ry1 - .03: break
        if abs(c - (cy_ - .33)) < sy / 2 + .02: y = cy_ - .31; continue
        if abs(c - (cy_ + .33)) < sy / 2 + .02: y = cy_ + .35; continue
        parcel(kr, xf((rx + rg.uniform(-.02, .03), c, z), (0, 0, rg.uniform(-.1, .1))), sx, sy, sz, KS[rg.integers(8)], RS[rg.integers(4)], rg.random() < .35); 
        if rg.random() < .5 and sz < .2: parcel(kr, xf((rx, c, z + sz), (0, 0, rg.uniform(-.4, .4))), sx * .6, sy * .65, .08 + .05 * rg.random(), KS[rg.integers(8)], RS[rg.integers(4)], True)
        y += sy + .02
kr.add(K.box(rd - .06, .56, .03), wgrey, .013, xf((rx, cy_, SHZ + .012)), seg=3)   # felt pad for the present
kr.flush('rack')
# leather straps with a morph: 0 hanging open, 1 snug round the present (0.27 x 0.27 x 0.21)
for i, dy in enumerate((-.085, .085)):
    n = 46; z0 = SHZ + .03; h, w = .215, .143; closed = K.curve([(rx - w - .02, 0, z0), (rx - w, 0, z0 + h * .7), (rx - w + .02, 0, z0 + h + .004), (rx, 0, z0 + h + .008), (rx + w - .02, 0, z0 + h + .004), (rx + w + .004, 0, z0 + h * .7), (rx + w + .008, 0, z0 + .05), (rx + w + .03, 0, z0 - .03), (rx + w + .035, 0, z0 - .12)], n); opened = K.curve([(rx - w - .02, 0, z0), (rx - w - .01, 0, z0 + .10), (rx - w + .05, 0, z0 + .035), (rx - .02, 0, z0 + .012), (rx + w - .02, 0, z0 + .014), (rx + w + .06, 0, z0 + .0), (rx + w + .085, 0, z0 - .12), (rx + w + .075, 0, z0 - .28), (rx + w + .08, 0, z0 - .40)], n)
    def ribbon(p, wd=.019, th=.0035): T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.cross(T, (0, 1., 0)); return np.stack([p + N * a_ * th + (0, b_ * wd + cy_ + dy, 0) for a_, b_ in ((-.5, -1), (-.5, 1), (.5, 1), (.5, -1))], 1)
    v, f = K.grid(ribbon(opened), cv=True); o = K.raw(f'DEEP_strap{i}', v, f, RK, leather, root); C.attr(o.data, 'tint', np.ones((len(v), 4)), 'FLOAT_COLOR'); C.finish(o, 0, 2, 40); o.shape_key_add(name='Basis'); sk = o.shape_key_add(name='close'); sk.data.foreach_set('co', K.grid(ribbon(closed), cv=True)[0].astype(np.float32).ravel()); K.drv(sk, 'value', None, 's', s=(root, 'strap'))
    kr.add(K.cring([(.014, -.003), (.019, -.003), (.019, .003), (.014, .003)], 4), brass, .001, xf((rx + rd / 2 + .013, cy_ + dy, SHZ - .02), (0, pi / 2, 0)) @ xf(rot=(0, 0, pi / 4), sc=(1.6, 1.6, 1)))
kr.flush('buckles')
# ---- ceiling: pipes, cable runs, hatch well, ladder, nets ----
kv = kc
pipe2([(-.45, -5.0, 2.20), (-.45, 1.7, 2.20)], .045, teal, (.12, .3, .5, .72, .9)); pipe2([(-.60, -5.0, 2.16), (-.60, -1.5, 2.16), (-1.1, -1.35, 1.98), (-1.1, 1.7, 1.98)], .022, copper, (.2, .6)); pipe2([(.30, -5.0, 2.22), (.30, 1.7, 2.22)], .016, brass, (.25, .5, .75)); pipe2([(-.70, -5.0, 2.12), (-.70, 1.7, 2.12)], .013, iron, ())
hy = H.HATCH_Y; t = np.linspace(0, 2 * pi, 48, endpoint=False); kc.add(K.cring([(.43, -.06), (.55, -.06), (.55, .0), (.50, .03), (.43, .03)], 56), brass, .006, xf((0, hy, 2.27)), smooth=35); shaft = M.paint('DEEP_shaft', '#8a6a48', shade='#3a2320', light='#d8ad74', stroke=9, rough=.6, tint_attr='tint', kind='brushed'); a = np.linspace(0, 2 * pi, 24, endpoint=False); kc.add(K.rivets(np.c_[.52 * cos(a), hy + .52 * sin(a), 0 * a + 2.208], np.tile((0, 0, -1.), (24, 1)), .014), brassd, smooth=60)
kc.add(K.grid(np.stack([np.c_[.43 * cos(t), hy + .43 * sin(t), 0 * t + z] for z in (2.2, 2.5, 3.2, 4.15)], 0), cv=True), shaft, smooth=180); kc.flush('ceil')
kl = K.Kit(CORE, root)
for x in (-.18, .18): kl.add(K.tube([(x, hy + .40, 0), (x, hy + .36, 2.3), (x, hy + .36, 4.1)], .017, 9), brass, smooth=60); kl.add(K.lathe([(.04, 0), (.04, .015), (.02, .03)], 12), brassd, .002, xf((x, hy + .40, 0)))
for z in np.arange(.26, 4., .26): kl.add(K.tube([(-.18, hy + .395 - .017 * min(z, 2.3), z), (.18, hy + .395 - .017 * min(z, 2.3), z)], .014, 8), brass, smooth=60); kl.add(K.tube([(-.13, hy + .395 - .017 * min(z, 2.3), z), (.13, hy + .395 - .017 * min(z, 2.3), z)], .0155, 8), rope, smooth=60) if rg.random() < .5 else None
kl.flush('ladder')
# ---- hanging lamps ----
def swing(name, loc, amp, w, ph, c=LP, ax=0): e = C.empty(name, loc, c, root, .1); K.drv(e, 'rotation_euler', 0, f's*{amp}*sin(t*{w}+{ph})', s=(root, 'sway'), t=(root, 't')); K.drv(e, 'rotation_euler', 1, f's*{amp * .7:.3f}*sin(t*{w * .87:.3f}+{ph + 1.3})', s=(root, 'sway'), t=(root, 't')); return e
for i, (x, y, z) in enumerate(((.10, -3.55, 2.27), (-.12, -1.75, 2.27), (.42, .15, 2.20))):
    e = swing(f'SUB_INT_LAMP{i}', (x, y, z), .055, 2.3 + .17 * i, i * 1.7); kk = K.Kit(LP, e); d = -.20
    for j in range(6): kk.add(K.tube(np.c_[.010 * cos(np.linspace(0, 2 * pi, 10, endpoint=False)), 0 * np.zeros(10), .017 * sin(np.linspace(0, 2 * pi, 10, endpoint=False))], .003, 5, True), brassd, m=xf((0, 0, -.02 - j * .028), (0, 0, j * pi / 2)), smooth=60)
    kk.add(K.ring(.03, .006, 20, 7), brass, m=xf((0, 0, d - .01), (pi / 2, 0, 0)), smooth=60); kk.add(K.lathe([(.012, -.03), (.03, -.05), (.05, -.06), (.105, -.095), (.11, -.105), (.10, -.10), (.045, -.07), (.0, -.06)][::-1], 32, False), copper, .002, xf((0, 0, d)), smooth=50); kk.add(K.lathe([(.05, -.30), (.075, -.29), (.08, -.275), (.06, -.265), (.045, -.26)], 28), brass, .003, xf((0, 0, d)), smooth=40)
    kk.add(K.lathe([(.05, -.262), (.068, -.22), (.07, -.17), (.055, -.12), (.042, -.105)], 26, False), glass, m=xf((0, 0, d)), smooth=180); kk.add(K.lathe([(1e-4, -.255), (.022, -.235), (.032, -.20), (.022, -.15), (.006, -.12), (1e-4, -.115)], 14, False), bulb, m=xf((0, 0, d)), smooth=180)
    for a in range(4): b = a * pi / 2 + .4; kk.add(K.tube(K.curve([(.05 * cos(b), .05 * sin(b), d - .28), (.085 * cos(b), .085 * sin(b), d - .2), (.06 * cos(b), .06 * sin(b), d - .09)], 10), .0045, 6), brass, smooth=60)
    kk.flush('lamp'); li = L.light('POINT', f'SUB_INT_lamp{i}', (0, 0, d - .19), None, 38, '#ffb05a', .035, c=LP, parent=e); K.drv(li.data, 'energy', None, f'{(74, 78, 66)[i]}*l*(1+0.03*sin(t*{9 + i})+0.02*sin(t*{23 + 3 * i}))', l=(root, 'lights'), t=(root, 't'))
# net of oranges and onions
e = swing('SUB_INT_NET', (.72, -1.55, 2.13), .06, 2.0, .4, CE); kk = K.Kit(CE, e); org = M.paint('DEEP_fruit', '#d9822b', shade='#7a3014', light='#ffc070', stroke=30, rough=.45, bump=.4, tint_attr='tint')
for i in range(13): q = rg.normal(0, 1, 3); q /= np.linalg.norm(q); q *= .075 * rg.random()**.3; kk.add(K.ball(.040, 14, 9), org, m=xf((q[0], q[1], -.31 + q[2] * 1.25)), smooth=180, tint=(1, rg.uniform(.75, 1.05), .9))
for i in range(12):
    b0 = i * pi / 6
    for sg in (1, -1): z = np.linspace(0, 1, 18); rr = .125 * sin(np.clip(z, .0, 1)**1.35 * pi)**.75 + .004; b = b0 + sg * z * 1.4; kk.add(K.tube(np.c_[rr * cos(b), rr * sin(b), -.05 - z * .39], .003, 5), rope, smooth=60)
kk.add(K.tube([(0, 0, 0), (0, 0, -.06)], .006, 6), rope); kk.flush('net')
# ---- rear bulkhead ----
bz_ = Y1; ring_ = np.array([S(s, bz_ - .02, sd, -.03) for s, sd in [(x, 1) for x in np.linspace(0, SL, 24)] + [(x, -1) for x in np.linspace(SL, 0, 24)][1:]]); dc = np.array((0., 1.04)); 
b = np.arctan2(ring_[:, 2] - dc[1], ring_[:, 0] - dc[0]); hole = np.c_[.62 * cos(b), 0 * b + bz_ - .02, dc[1] + .80 * sin(b)]; kb.add(K.grid(np.stack([ring_, ring_ * .5 + hole * .5, hole], 0)), dado, .0, smooth=30, tint=(.9, .95, .95)); q = np.linspace(0, 2 * pi, 64, endpoint=False); dr = lambda s, y: np.c_[.62 * s * cos(q), 0 * q + y, dc[1] + .80 * s * sin(q)]
kb.add(K.grid(np.stack([dr(.97, bz_ + .1), dr(.97, bz_ - .07), dr(1.02, bz_ - .09), dr(1.13, bz_ - .07), dr(1.14, bz_ - .01)], 0), cv=True, flip=True), brass, .004, smooth=35); kb.add(K.rivets(dr(1.075, bz_ - .083)[::2], np.tile((0, -1., 0), (32, 1)), .015), brassd, smooth=60); kb.add(K.grid(np.stack([ring_ + (0, -.02, 0), ring_ * (.95, 1, .95) + (0, -.03, .05)], 0)), brassd, .0, smooth=30)
for x in (-1.05, -.8, .8, 1.05): zt_ = np.interp(abs(x), SP[::-1, 0], SP[::-1, 1]); kb.add(K.bar((x, bz_ - .05, .02), (x, bz_ - .05, min(2.1, zt_ - .05)), .05, .05, (0, 1, 0)), brassd, .008); kb.add(K.rivets([(x, bz_ - .078, z) for z in np.arange(.1, min(2, zt_ - .1), .13)], np.tile((0, -1., 0), (len(np.arange(.1, min(2, zt_ - .1), .13)), 1)), .010), brass, smooth=60)
# engine room glimpse behind the open door
kb.add(K.box(1.9, .06, 2.1), black, 0, xf((0, 3.3, 1.05))); kb.add(K.box(1.9, 1.5, .05), iron, 0, xf((0, 2.55, .12))); kb.add(K.grid(np.stack([dr(1.35, y) for y in (bz_ + .02, 2.4, 3.3)], 0), cv=True, flip=False), copper, .0, smooth=60, tint=.8); kb.add(K.lathe([(.36, -.5), (.38, -.4), (.38, .4), (.36, .5), (.1, .56)], 32), verd, .006, xf((-.22, 2.75, .72), (0, pi / 2, 0)), smooth=35); [kb.add(K.ring(.385, .02, 36, 7), brass, m=xf((-.22 + x, 2.75, .72), (0, pi / 2, 0)), smooth=60) for x in (-.35, 0, .35)]; kb.add(K.disc(.13, .0, .0, 20, 1), ember, m=look((-.02, 2.36, .72), (0, -1, 0))); kb.add(K.cring([(.12, -.02), (.17, -.02), (.17, .03), (.12, .03)], 28), brass, .004, look((-.02, 2.36, .72), (0, -1, 0)))
for x, r_ in ((.35, .05), (.48, .035), (-.5, .045)): kb.add(K.tube([(x, 2.7, .1), (x, 2.7, 1.9)], r_, 12), (copper, brass, teal)[int(r_ * 100) % 3], smooth=60)
li = L.light('POINT', 'SUB_INT_engine', (.1, 2.15, .95), None, 30, '#ff7a30', .1, c=LP, parent=root); K.drv(li.data, 'energy', None, '30*l*(1+0.12*sin(t*11)+0.08*sin(t*17))', l=(root, 'lights'), t=(root, 't'))
# round door swung into the room
dv = C.empty('SUB_INT_DOOR', (-.66, bz_ - .10, 0), BK, root, .1); dv.rotation_euler = (0, 0, -1.95); kd = K.Kit(BK, dv); ee = lambda s, y: np.c_[.66 + .62 * s * cos(q), 0 * q + y, dc[1] + .80 * s * sin(q)]
kd.add(K.grid(np.stack([ee(.02, -.07), ee(.6, -.065), ee(.93, -.05), ee(1.0, -.03), ee(1.0, .02), ee(.9, .03), ee(.02, .03)], 0), cv=True, flip=False), teal, .004, smooth=35); kd.add(K.rivets(ee(.90, -.055)[::2], np.tile((0, -1., 0), (32, 1)), .013), brass, smooth=60); kd.add(K.rivets(ee(.90, .032)[::2], np.tile((0, 1., 0), (32, 1)), .013), brass, smooth=60)
for sg in (-1, 1): kd.add(K.handwheel(.17, .013, 5), brass, m=look((.66, sg * .13 if sg > 0 else -.17, dc[1]), (0, sg, 0)), smooth=60)
kd.add(K.tube([(.66, -.17, dc[1]), (.66, .13, dc[1])], .02, 9), steel, smooth=60); [kd.add(K.bar((.0, -.02, z), (.25, -.055, z), .07, .02, (0, 1, 0)), brass, .005) for z in (.65, 1.43)]; kd.flush('door')
# coats, hats, boots
def coat(x, m, l, seed, w=.17):
    e = C.empty('SUB_INT_COAT', (x, bz_ - .10, 1.62), BK, root, .05); K.drv(e, 'rotation_euler', 1, f's*0.03*sin(t*2.1+{seed})', s=(root, 'sway'), t=(root, 't')); K.drv(e, 'rotation_euler', 0, f'-0.04+s*0.02*sin(t*1.9+{seed + 1})', s=(root, 'sway'), t=(root, 't')); kk = K.Kit(BK, e); z = np.linspace(0, 1, 40); b = np.linspace(0, 2 * pi, 56, endpoint=False); Z, B = np.meshgrid(z, b, indexing='ij'); wd = np.interp(z, [0, .06, .14, .5, 1], [.03, .09, w, w * 1.0, w * 1.28])[:, None]; fold = 1 + .20 * np.clip(z * 1.6, 0, 1)[:, None] * sin(B * 7 + seed * 3 + Z * 2) + .10 * sin(B * 13 + seed) * z[:, None]; P_ = np.stack([wd * cos(B) * (.85 + .15 * fold), (.035 + .055 * Z) * sin(B) * fold - .03, -Z * l + .012 * sin(B * 7 + seed * 3) * Z], -1); kk.add(K.grid(P_, cv=True, flip=True), m, smooth=70)
    for sg in (1, -1): p = K.curve([(sg * w * .8, -.02, -.13 * l), (sg * (w + .05), -.035, -.3 * l), (sg * (w + .055), -.04, -.55 * l), (sg * (w + .04), -.05, -.68 * l)], 22); rr = np.linspace(.055, .062, 22) * (1 + .09 * sin(np.arange(22) * 1.7 + seed)); kk.add(K.tube(p, rr, 14, flat=.8), m, smooth=70); kk.add(K.lathe([(.05, 0), (.066, .0), (.066, .05), (.055, .055)], 16, False), m, .003, look(p[-1] - (0, 0, .005), p[-3] - p[-1]), smooth=60, tint=.8)
    a = np.linspace(.25, pi * 2 - .25, 20); kk.add(K.tube(np.c_[.07 * sin(a), -.045 + .03 * cos(a), -.03 - .02 * cos(a)], .022, 9, flat=1.5), m, smooth=70, tint=.85); [kk.add(K.lathe([(.013, 0), (.012, .005), (0, .006)], 10), brass, m=look((.03, -.088 - .02 * z_, -l * (.2 + z_ * .5)), (0, -1, 0))) for z_ in (0, .33, .66)]; kk.flush('coat')
coat(1.02, wyel, .98, .3); coat(-.98, wblue, 1.05, 1.9); coat(.80, wgrey, .82, 4.1, .14)
for x, m in ((1.02, wyel), (-.98, wblue)): kb.add(K.tube([(x, bz_ - .04, 1.66), (x, bz_ - .15, 1.68), (x, bz_ - .16, 1.72)], .010, 7), brass, smooth=60); mt = xf((x, bz_ - .16, 1.70), (.35, 0, .2)); a = np.linspace(0, 2 * pi, 36, endpoint=False); secs = [(.001, .13), (.06, .125), (.095, .085), (.10, .03), (.105, .0), (.17, -.025), (.175, -.032), (.10, -.01)]; kb.add(K.grid(np.stack([np.c_[r_ * cos(a), r_ * sin(a) * (1.15 if r_ > .11 else 1), z + (-.03 * (sin(a) > 0) * sin(a) if r_ > .11 else 0 * a)] for r_, z in secs], 0), cv=True, flip=False), m, m=mt, smooth=70)
for x, dx in ((.72, 0), (.86, .02)): mt = xf((x, bz_ - .22 - dx, 0), (0, 0, .2 + dx * 9)); kb.add(K.tube(K.curve([(0, 0, .36), (0, 0, .15), (0, -.02, .06), (0, -.13, .045)], 22), np.r_[np.full(9, .06), np.linspace(.058, .05, 7), np.linspace(.055, .035, 6)], 16), leatherd, m=mt, smooth=70); kb.add(K.box(.10, .25, .02), black, .008, mt @ xf((0, -.06, .01))); kb.add(K.ring(.062, .008, 20, 6), leather, m=mt @ xf((0, 0, .355)), smooth=60)
kb.flush('back')
# ---- bunks (port, aft) ----
ku = K.Kit(WL, root); bx0, by0, by1 = 1.16, .30, 1.70
for z, bl in ((.42, wblue), (1.22, wgrn)):
    xx = bx0 + (.0 if z < 1 else .04); ku.add(K.box(.66, by1 - by0, .05), oaky, .008, xf((xx, (by0 + by1) / 2, z))); ku.add(K.box(.035, by1 - by0, .16), oaky, .012, xf((xx - .32, (by0 + by1) / 2, z + .04)))
    u, v_ = np.linspace(-1, 1, 30), np.linspace(-1, 1, 60); U, V_ = np.meshgrid(u, v_, indexing='ij'); e_ = ((1 - U**6) * (1 - V_**10))**.4; ku.add(K.grid(np.stack([xx + U * .30, (by0 + by1) / 2 + V_ * .68, z + .03 + .11 * e_], -1)), cream, smooth=180, tint=(.95, .92, .85)); w = .018 * C.fbm(np.c_[U.ravel() * 1.5, V_.ravel() * 4], 1.6, 4, z).reshape(U.shape); bl_y = .0 + V_ * .52; ov = np.clip((-U - .55) / .45, 0, 1); ku.add(K.grid(np.stack([xx + U * .335 - .02 * ov, by0 + .55 + bl_y * 1.02, z + .07 + .115 * e_ ** .5 + w - .13 * ov**1.5 + .02 * sin(V_ * 9) * ov], -1)), bl, smooth=180); mt = xf((xx, by1 - .20, z + .19), (.25, 0, .1)); s_ = 26; u = np.linspace(-1, 1, s_); U, V_ = np.meshgrid(u, u, indexing='ij'); e_ = np.maximum((1 - U**4) * (1 - V_**4), 0)**.5; [ku.add(K.grid(np.stack([U * .24, V_ * .15, sg * .06 * e_], -1), flip=sg < 0), cream, m=mt, smooth=180) for sg in (1, -1)]
for y in (by0, by1): ku.add(K.box(.05, .05, 1.95), oak, .01, xf((bx0 - .30, y, .98))); ku.add(K.lathe([(.03, 0), (.04, .02), (.03, .05), (0, .065)], 14), brass, m=xf((bx0 - .30, y, 1.95)), smooth=60)
ku.add(K.box(.05, .05, 1.95), oak, .01, xf((bx0 + .18, by0, .98))); ku.add(K.tube([(bx0 - .30, by0, 1.90), (bx0 - .30, by1, 1.90)], .012, 8), brass, smooth=60)
z = np.linspace(0, 1, 24); a = np.linspace(0, 1, 70); Z, A = np.meshgrid(z, a, indexing='ij'); cur = np.stack([bx0 - .30 + .032 * sin(A * 44) * (.6 + .4 * Z), by0 + .03 + A * .34 * (1 + .12 * Z), 1.88 - Z * .62 - .008 * sin(A * 44)], -1); ku.add(K.grid(cur), wool('curtain', '#8a5a34', '#3a201c', '#cf9a62'), smooth=180)
ku.flush('bunk')
# ---- stove and galley (starboard, aft) ----
kq = K.Kit(WR, root); sx, sy = -1.12, .82; kq.add(K.lathe([(.17, .10), (.19, .12), (.20, .2), (.215, .35), (.20, .5), (.175, .56), (.20, .58), (.205, .6), (.19, .615), (0, .62)], 36), iron, .005, xf((sx, sy, 0)), smooth=40); [kq.add(K.tube(K.curve([(sx + .15 * cos(b), sy + .15 * sin(b), .14), (sx + .2 * cos(b), sy + .2 * sin(b), .08), (sx + .21 * cos(b), sy + .21 * sin(b), 0)], 10), .018, 8), iron, smooth=60) for b in (.5, 2., 3.6, 5.2)]; mt = look((sx + .205, sy - .03, .32), (1, -.1, 0)); kq.add(K.cring([(.07, -.03), (.10, -.03), (.10, .02), (.07, .025)], 28), brass, .004, mt); kq.add(K.disc(.072, .006, .0, 20, 1), ember, m=mt); [kq.add(K.box(.14, .008, .01), iron, .002, mt @ xf((0, y_, .018))) for y_ in (-.03, 0, .03)]
kq.add(K.tube(elbow([(sx - .05, sy, .6), (sx - .05, sy, 1.75), (sx + .28, sy, 2.0), (sx + .28, sy, 2.4)], .05), .05, 14), iron, smooth=60); [kq.add(K.ring(.053, .010, 24, 7), brass, m=xf((sx - .05, sy, z_)), smooth=60) for z_ in (.72, 1.1, 1.5)]
mt = xf((sx + .06, sy + .02, .62)); kq.add(K.lathe([(.085, 0), (.095, .01), (.09, .08), (.06, .15), (.055, .165), (.035, .18), (.012, .19), (.014, .205), (0, .21)], 28), copper, .002, mt, smooth=50); kq.add(K.tube(K.curve([(.0, -.08, .05), (0, -.14, .09), (0, -.155, .15)], 12), np.linspace(.02, .009, 12), 9), copper, m=mt, smooth=60); kq.add(K.tube(K.curve([(0, .06, .15), (0, .05, .24), (0, -.05, .24), (0, -.06, .15)], 14), .007, 7), brass, m=mt, smooth=60)
kq.add(K.box(.20, .62, .025), oaky, .006, xf((-1.42, 1.38, 1.36))); [kq.add(K.bar((-1.52, y_, 1.18), (-1.36, y_, 1.35), .02, .03), brass, .004) for y_ in (1.14, 1.62)]
for i, y_ in enumerate((1.16, 1.28, 1.40, 1.54)): (mug(kq, xf((-1.42, y_, 1.373), (0, 0, i)), (cream, dado, cream, red)[i], .085 + .01 * (i % 2)) if i != 2 else kq.add(K.lathe([(.05, 0), (.055, .01), (.055, .12), (.04, .15), (.045, .17), (0, .175)], 20), green, .002, xf((-1.42, y_, 1.373)), smooth=45))
for i, y_ in enumerate((1.18, 1.31, 1.44, 1.57)):
    e = C.empty('SUB_INT_MUG', (-1.34, y_, 1.335), WR, root, .04); K.drv(e, 'rotation_euler', 0, f's*0.12*sin(t*{4.3 + .3 * i}+{i})', s=(root, 'sway'), t=(root, 't')); kk = K.Kit(WR, e); kk.add(K.tube(K.curve([(0, 0, .015), (0, 0, -.01), (0, .014, -.022), (0, .02, -.008)], 10), .0032, 6), brass, smooth=60); mug(kk, xf((0, -.045, -.052), (pi / 2 * 0 + 1.35, 0, pi / 2)) @ xf((-.0, 0, -.045)), (cream, dado, red, cream)[i], .085, .038); kk.flush('mug')
kq.flush('galley')
# ---- loose things on the floor ----
q = np.linspace(0, 6 * 2 * pi, 180); rr = .08 + q / (2 * pi) * .034; ko.add(K.tube(np.c_[-.86 + rr * cos(q), .32 + rr * sin(q), .018 + .003 * sin(q * 3)], .017, 9, tw=.55 / .017), rope, smooth=60); q = q[:120]; rr = .10 + q / (2 * pi) * .034; ko.add(K.tube(np.c_[-.86 + rr * cos(q), .32 + rr * sin(q), .05 + .003 * sin(q * 3)], .017, 9, tw=.55 / .017), rope, smooth=60, tint=.9)
mt = xf((.93, -1.42, 0), (0, 0, .3)); ko.add(K.box(.24, .42, .17), red, .01, mt @ xf((0, 0, .09))); ko.add(K.box(.245, .425, .03), red, .008, mt @ xf((0, 0, .19)), tint=.8); [ko.add(K.box(.03, .05, .05), brass, .004, mt @ xf((-.125, y_, .17))) for y_ in (-.12, .12)]; ko.add(K.tube(K.curve([(0, -.1, .2), (0, -.08, .26), (0, .08, .26), (0, .1, .2)], 14), .011, 8), leatherd, m=mt, smooth=60)
mt = xf((-.80, -3.75, 0)); ko.add(K.lathe([(.11, 0), (.115, .01), (.145, .25), (.15, .255), (.142, .25), (.108, .02), (0, .02)], 28), steel, .002, mt, smooth=45); [ko.add(K.ring(.117 + .03 * z_ / .25 * .97, .005, 28, 6), brass, m=mt @ xf((0, 0, z_)), smooth=60) for z_ in (.05, .2)]; ko.add(K.disc(.135, .19, .19, 24, 1), wet, m=mt); ko.add(K.tube(K.curve([(.15, 0, .24), (.12, .10, .16), (0, .14, .12), (-.12, .1, .16), (-.15, 0, .24)], 20), .005, 6), iron, m=mt, smooth=60)
def wrench(mt, s=1.): ko.add(K.bar((0, -.11 * s, 0), (0, .10 * s, 0), .022 * s, .010 * s, (0, 0, 1)), steel, .003, mt); a = np.linspace(.6, 2 * pi - .6, 16) + pi / 2; ko.add(K.tube(np.c_[.026 * s * cos(a), .13 * s + .026 * s * sin(a), 0 * a], .010 * s, 7), steel, m=mt, smooth=60); ko.add(K.ring(.02 * s, .009 * s, 16, 7), steel, m=mt @ xf((0, -.125 * s, 0)), smooth=60)
wrench(xf((.88, -1.95, .012), (0, 0, 1.1)), 1.3); wrench(xf((.95, -2.08, .012), (0, 0, .4))); ko.flush('props')
# puddles
pud = K.Kit(CORE, root)
for x, y, r_, s_ in ((.62, -2.75, .14, 1), (-.55, -1.7, .12, 5), (.55, .9, .16, 9), (-.62, -3.2, .10, 12), (.5, -.9, .12, 15)): a = np.linspace(0, 2 * pi, 40, endpoint=False); q = r_ * (1 + .45 * C.fbm(np.c_[cos(a), sin(a)], 1.4, 4, s_)); pud.add((np.r_[np.c_[x + q * cos(a), y + q * 1.3 * sin(a), 0 * a + .0025], [(x, y, .004)]], [np.c_[np.arange(40), (np.arange(40) + 1) % 40, np.full(40, 40)]]), wet, smooth=180, tint=.5)
pud.flush('puddle')
kd = K.Kit(DO, root); H.nose(kd, brass, glass, xf((0, 0, -H.FLOOR))); kd.flush('dome')
# ---- cool light from the sea ----
L.light('AREA', 'SUB_INT_bounce', (0, -1.6, 2.1), (0, -1.6, 0), 34, '#ffbe7a', 2.4, size_y=6., c=LI, spec=.2); L.light('AREA', 'SUB_INT_sea_front', (0, -7.6, 1.7), (0, -4, 1.0), 260, '#58d0c8', 3., c=LI); L.light('AREA', 'SUB_INT_sea_R', (-2.5, WY, 1.7), (0, WY, .9), 130, '#58d0c8', 1.2, c=LI); L.light('AREA', 'SUB_INT_sea_L', (2.5, WY, 1.7), (0, WY, .9), 80, '#58c0d0', 1.2, c=LI)
for n, p, r_ in (('MARK_captain', (0, -3.62, 0), 0), ('MARK_lanky', (.66, -2.33, 0), 90), ('MARK_stout', (-.72, cy_, 0), -90), ('MARK_pip', (.05, -1.35, 0), 0), ('MARK_pip_window', (-1.24, WY, .44), -90), ('MARK_pip_nose', (-1.86, WY, WZ - .02), -90), ('MARK_parcel_rack', (rx, cy_, SHZ + .03), -90), ('MARK_window', (-1.98, WY, WZ), -90), ('MARK_window_L', (1.98, WY, WZ), 90), ('MARK_hatch_foot', (0, hy + .1, 0), 180), ('MARK_chart_table', (tx, ty, tz + .03), 0)): e = C.empty(n, p, INT, root, .15); e.rotation_euler = (0, 0, r_ * D2R)
C.log('tris', {c.name: K.tris(c) for c in INT.children}, 'objs', len(INT.all_objects), round(time.time() - t0, 1), 's'); K.nolight()
for o in LI.objects: o.visible_glossy = o.visible_transmission = False
C.save('05_vehicles/sub/sub_int.blend')
