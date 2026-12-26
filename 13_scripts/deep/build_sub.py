"""Builds 05_vehicles/sub/sub.blend (SUB_EXT). run.py cpu -- -P build_sub.py"""
import bpy, math, numpy as np, time
from lcd import core as C, mat as M, look as L
from deep import kit as K, hull as H
t0 = time.time(); C.reset(); D2R = K.D2R; rg = np.random.default_rng(5); sin, cos, pi = np.sin, np.cos, np.pi
EXT = C.coll('SUB_EXT'); HULL = C.coll('SUB_EXT_HULL', EXT); DECKC = C.coll('SUB_EXT_DECK', EXT); GEAR = C.coll('SUB_EXT_GEAR', EXT); ICE = C.coll('SUB_EXT_ICE', EXT); GUTS = C.coll('SUB_EXT_GUTS', EXT); LT = C.coll('SUB_EXT_LAMPS', EXT)
root = C.empty('SUB_ROOT', (0, 0, 0), EXT, size=2.)
for n, v, a, b, d in (('prop', 0., -1e4, 1e4, 'propeller turns'), ('dive_plane', 0., -1., 1., 'bow planes and tail flaps, +1 = nose down'), ('rudder', 0., -1., 1., '+1 = to starboard (-X)'), ('hatch', 0., 0., 1., 'lid open'), ('lights', 1., 0., 3., 'all lamps and windows'), ('beam', 0., 0., 3., 'visible headlamp cones: 1 under water, 0 to .3 in air'), ('periscope', 1., 0., 1., 'raised'), ('scope_turn', 0., -10., 10., 'periscope turns')): K.prop(root, n, v, a, b, d)
teal, brass, brassd, copper, verd, iron, steel, teak = K.m_teal(), K.m_brass(), K.m_brassd(), K.m_copper(), K.m_verd(), K.m_iron(), K.m_steel(), K.m_teak('y')
dark = M.paint('DEEP_void', '#0b1016', shade='#04060a', light='#1a2430', stroke=8, rough=.7, edge=.1); leather = K.P('leather', 'ext', space='object'); rope = K.m_rope(); cream = K.P('paint_cream', 'ext'); red = M.paint('DEEP_orange', '#c0562a', shade='#4e1a18', light='#f39a5a', stroke=9, rough=.5, tint_attr='tint', patch='#5b4636', patch_amt=.3)
glass = K.glass(); warm = M.glow('DEEP_window', '#f0761c', 3.2, core='#ffb455'); lampg = M.glow('DEEP_headlamp', '#ffd08a', 26., core='#fff3d6'); bulbg = M.glow('DEEP_bulb', '#ffae50', 16., core='#ffe2b0')
for m in (warm, lampg, bulbg): K.drv_glow(m, root)
k = K.Kit(HULL, root)
# ---- under-hull with real window openings ----
def patch(y0, y1, a0, a1, off, ny=6, nt=6, m=teal, tint=None, lap=.016, bevel=.006, rv=True, kit=k):
    """One hull plate: lifted at its aft and lower edges like a lapped plate, with a skirt and a row of rivets."""
    y = np.linspace(y0, y1, ny); a = np.linspace(a0, a1, nt); Y, A = np.meshgrid(y, a, indexing='ij'); u = (Y - y0) / (y1 - y0); w = (A - a0) / (a1 - a0) if abs((a0 + a1) / 2) < 90 else 1 - (A - a0) / (a1 - a0)
    o = off + lap * u + lap * .7 * (1 - w) + .004 * C.fbm(np.c_[Y.ravel(), A.ravel() * .03], 1.7, 3, seed=rg.random() * 90).reshape(Y.shape); T, N = H.P(Y, A, o); B, _ = H.P(Y, A, o - .035); q, f = K.grid(T); idx = np.arange(ny * nt).reshape(ny, nt); edge = np.r_[idx[:, 0], idx[-1, 1:], idx[::-1, -1][1:], idx[0, ::-1][1:-1]]; e2 = len(q) + np.arange(len(edge)); fs = [f[0], np.c_[edge, np.roll(edge, -1), np.roll(e2, -1), e2]]
    n = np.cross(q[f[0][0, 1]] - q[f[0][0, 0]], q[f[0][0, 2]] - q[f[0][0, 0]]); fs = [x[:, ::-1] for x in fs] if n @ N[0, 0] < 0 else fs
    if tint is None: v = 1 + rg.uniform(-.2, .16); tint = np.array([v * (1 + rg.uniform(-.06, .06)), v, v * (1 + rg.uniform(-.06, .06))])
    V = np.vstack([q, B.reshape(-1, 3)[edge]]); wl = C.smoothstep(.25, -.35, V[:, 2] + .12 * C.fbm(V, 1.3, 3)); grime = 1 - wl[:, None] * np.array([.42, .24, .3]); kit.add((V, fs), m, bevel, tint=np.asarray(tint) * grime, smooth=30)
    if rv:
        La, Lt = y1 - y0, abs(a1 - a0) * D2R * float(H.r((y0 + y1) / 2)); my, mt = .045 / La, .045 / Lt; nn, nt_ = max(3, int(La / .13)), max(2, int(Lt / .13)); s = np.linspace(my, 1 - my, nn); c = np.linspace(mt, 1 - mt, nt_)
        pu = np.r_[s, s, np.full(nt_, 1 - my)]; pw = np.r_[np.full(nn, mt), np.full(nn, 1 - mt), c]; yy = y0 + pu * La; aa = a0 + pw * (a1 - a0); w2 = pw if abs((a0 + a1) / 2) < 90 else 1 - pw; p, n = H.P(yy, aa, off + lap * pu + lap * .7 * (1 - w2) + .001); kit.add(K.rivets(p, n, .0115), brassd if m is teal else m, tint=np.asarray(tint) * .5 + .5, smooth=60)
wa = float(H.th_at(H.WIN_Y, H.WIN_Z)); WA0, WA1, WY0, WY1 = wa - 21.5, wa + 21.5, H.WIN_Y - .82, H.WIN_Y + .82
def base():
    ys = np.unique(np.round(np.r_[np.linspace(H.Y0, WY0, 16), np.linspace(WY0, WY1, 8), np.linspace(WY1, H.YT, 26)], 4)); th = np.unique(np.round(np.r_[np.linspace(-90, WA0, 12), np.linspace(WA0, WA1, 8), np.linspace(WA1, 90, 12)], 4)); th = np.r_[th, 180 - th[::-1][1:-1]]; Y, A = np.meshgrid(ys, th, indexing='ij'); p, _ = H.P(Y, A, -.03); v, f = K.grid(p, cv=True); f = f[0]; c = p.reshape(-1, 3)[f].mean(1); ym, zt = c[:, 1], c[:, 2]; am = np.degrees(np.arctan2(c[:, 2] - H.zc(ym), np.abs(c[:, 0]) / H.wf(ym)))
    keep = ~((ym > WY0) & (ym < WY1) & (am > WA0) & (am < WA1)) & ~((np.hypot(c[:, 0], ym - H.HATCH_Y) < .62) & (zt > 0)); k.add((v, [f[keep]]), dark, smooth=60)
base()
for sd in (0, 1):
    fl = lambda a: a if sd == 0 else 180 - a
    # plate carrying the big window: rectangle to circle
    n = 72; t = np.linspace(0, 2 * pi, n, endpoint=False); c_, s_ = cos(t), sin(t); q = np.maximum(abs(c_), abs(s_)); ry, ra = c_ / q, s_ / q; R0 = .66 / .82; Ys, As, Os = [], [], []
    for w, o in ((0, .012), (.03, .03), (.5, .034), (1, .034)): e = (1 - w); Ys.append(H.WIN_Y + .82 * (ry * e + c_ * R0 * w)); As.append(wa + 21.5 * (ra * e + s_ * R0 * w * .82 / .82 * (.66 / (21.5 * D2R * 2.0) / R0) * 1.0) if w == 1 else wa + 21.5 * (ra * e + s_ * w * .66 / (21.5 * D2R * 2.0))); Os.append(np.full(n, o))
    p, N = H.P(np.array(Ys), fl(np.array(As)), np.array(Os)); k.add(K.grid(p, cv=True, flip=sd == 0), brass, .004, tint=(.95, .92, .9), smooth=30)
    a_ = np.linspace(0, 2 * pi, 44, endpoint=False) + .04; pr, nr = H.P(H.WIN_Y + .755 * cos(a_), fl(wa + .755 / 2.0 / D2R * sin(a_)), .036); k.add(K.rivets(pr, nr, .02, 8), brass, smooth=60)
    # bezel, like the lid of a whale's eye
    x = 1.0 if sd == 0 else -1.0; mt = K.look((x * 1.93, H.WIN_Y, H.WIN_Z), (x, 0, 0)); k.add(K.cring([(.555, -.36), (.70, -.36), (.70, .10), (.675, .155), (.62, .17), (.575, .15), (.555, .10)], 72), brass, .006, mt, smooth=35); k.add(K.cring([(.70, .02), (.77, .035), (.775, .06), (.70, .085)], 72), copper, .004, mt); k.add(K.rivets(np.c_[.648 * cos(a_), .648 * sin(a_), 0 * a_ + .163], np.tile((0, 0, 1.), (44, 1)), .012), brassd, m=mt, smooth=60)
    k.add(K.disc(.56, .075, .05, 56, 4), glass, m=mt, smooth=180)
    # eyebrow: a riveted copper hood over the window
    tt = np.radians(np.linspace(28, 152, 30)); hood = np.stack([np.stack([rr * cos(tt), rr * sin(tt), 0 * tt + zz], -1) for rr, zz in ((.79, -.02), (.80, .12), (.79, .22), (.76, .26), (.74, .22), (.755, .12), (.755, -.02))], 0); k.add(K.grid(hood, flip=True), verd, .003, mt)
    # plates
    up = [(WA1, 45), (45, 66), (66, 90)]; rows = [(-6.5 + 0, 0)]
    Yr = [-5.3, -4.35, -3.4, -2.4, WY0, WY1, 1.15, 2.05, 2.95, 3.8, 4.6, 5.35, 6.05]; Yb = [-5.3, -3.9, -2.4, -.7, .9, 2.4, 3.8, 5.0, 6.05]
    for i, (a0, a1) in enumerate(up):
        ys = Yr if i % 2 == 0 else [-5.3] + [(Yr[j] + Yr[j + 1]) / 2 for j in range(len(Yr) - 1)] + [6.05]
        for y0, y1 in zip(ys[:-1], ys[1:]):
            if i == 2 and y1 > .0 and y0 < 1.2: continue
            m = teal if rg.random() > .09 else verd; patch(y0 + .004, y1 + .03, *sorted((fl(a0), fl(a1))), .012 + .004 * i, m=m)
    for a0, a1 in ((WA0, wa), (wa, WA1)):
        for y0, y1 in zip(Yr[:-1], Yr[1:]):
            if y0 >= WY0 - 1e-6 and y1 <= WY1 + 1e-6: continue
            m = teal if a0 >= wa - .01 or rg.random() > .25 else verd; patch(y0 + .004, y1 + .03, *sorted((fl(a0), fl(a1))), .012, m=m)
    be = np.linspace(-90, WA0, 9)
    for i in range(8):
        ys = Yb if i % 2 else [-5.3] + [(Yb[j] + Yb[j + 1]) / 2 for j in range(len(Yb) - 1)] + [6.05]
        for y0, y1 in zip(ys[:-1], ys[1:]): patch(y0 + .004, y1 + .03, *sorted((fl(be[i] + .35), fl(be[i + 1] - .35))), .010 + (i % 2) * .008, 7, 4, m=copper if rg.random() > .22 else verd, rv=i % 2 == 0)
    # the "smile": brass rubbing strake from chin to under the window
    y = np.linspace(-5.35, 1.6, 60); a = K.pchip(y, [-5.35, -4.6, -3.4, -2, -.6, .7, 1.6], [-17, -21, -27, -29, -27.5, -20, -7]); p, N = H.P(y, fl(a), .045); k.add(K.tube(p, .042 * np.sqrt(np.clip(1.02 - ((y + 1.6) / 3.6)**4, .05, 1)), 10), brass, smooth=60)
    y = np.linspace(-5.2, 5.9, 70); p, N = H.P(y, fl(WA1 + .6), .05); k.add(K.tube(p, .022, 8), brass, smooth=60); p, N = H.P(np.linspace(-2.2, 5.9, 60), fl(WA0 - .8), .045); k.add(K.tube(p, .018, 8), brassd, smooth=60)
    # portholes
    for y, z, rr in ((-3.55, -.40, .2), (-2.42, -.40, .2), (1.35, -.36, .2), (2.35, -.28, .18), (3.3, -.2, .15), (4.2, -.12, .12)):
        aa = fl(float(H.th_at(y, z))); p, N = H.P(y, aa, .05); mt = K.look(p, N); k.add(K.cring([(rr, -.03), (rr * 1.38, -.03), (rr * 1.38, .035), (rr * 1.22, .06), (rr * 1.05, .055), (rr, .03)], 40), brass, .004, mt); k.add(K.disc(rr, .012, .008), warm, m=mt, smooth=180); k.add(K.disc(rr, .035, .018), glass, m=mt, smooth=180); t_ = np.linspace(0, 2 * pi, 12, endpoint=False); k.add(K.rivets(np.c_[rr * 1.28 * cos(t_), rr * 1.28 * sin(t_), 0 * t_ + .05], np.tile((0, 0, 1.), (12, 1)), .011), brassd, m=mt, smooth=60)
        k.add(K.box(rr * 2, .012, .012), brassd, m=mt @ K.xf((0, 0, .035))); k.add(K.box(.012, rr * 2, .012), brassd, m=mt @ K.xf((0, 0, .035)))
    # ballast vents: slatted grilles low on the side
    for y in (-3.1, -1.75, .95, 2.2):
        for j in range(5): p, N = H.P(y + np.linspace(-.3, .3, 7), fl(-37 - j * 2.9), .03); k.add(K.tube(p, .022, 6, flat=1.), dark if j % 2 else brassd, smooth=60)
        C.empty(f'MARK_vent_{"LR"[sd]}{int(y * 10 + 50)}', H.P(y, fl(-43), .08)[0], EXT, root)
    # keel bilge fins, cheek lamps
    y = np.linspace(-2.8, 2.6, 24); wd = .30 * np.sin(pi * (y + 2.8) / 5.4)**.6; p0, N = H.P(y, fl(-52), 0.); b = np.stack([p0 - N * .03, p0 + N * wd[:, None] + np.array((0, 0, .02)), p0 + N * wd[:, None] - np.array((0, 0, .02)), p0 - N * .03 - np.array((0, 0, .04))], 1); k.add(K.grid(b, cv=True, flip=sd == 1), copper, .004)
# hoops
for y, w, m in ((-5.24, .17, brass), (-2.42 + .82 + .9 - .02, .0, brass), (1.72, .10, brassd), (4.05, .09, brass), (5.98, .14, brass)):
    if not w: continue
    t = np.linspace(-180, 180, 97)[:-1]; pr = [(-w / 2, .02), (-w / 2, .062), (-w * .3, .075), (w * .3, .075), (w / 2, .062), (w / 2, .02)]; k.add(K.grid(np.stack([H.P(np.full(96, y + a), t, b)[0] for a, b in pr], 0), cv=True, flip=False), m, .005, smooth=35); tr = np.linspace(-180, 180, 65)[:-1]; p, N = H.P(np.full(64, y), tr, .076); k.add(K.rivets(p, N, .015), brassd if m is brass else brass, smooth=60)
# ---- glass nose, ribs, chin ----
lip = lambda az: -16 + 5 * cos(az)            # elevation of the chin's lip
H.nose(k, brass, glass)
# chin: copper pleats sweeping back from the lip
az = np.radians(np.linspace(-90, 90, 61)); ne = 9
for i in range(ne):
    lo = -90 + (lip(az) + 90) * (i / ne)**.85; hi = -90 + (lip(az) + 90) * ((i + 1) / ne)**.85; el = np.stack([lo + (hi - lo) * f for f in (.0, .06, .2, .5, .8, .94, 1.)], 0) * D2R; bulge = np.array([-.03, .012, .034, .046, .034, .012, -.03])[:, None]; rad = 1.045; S = np.array((1.60, 1.70, 1.60)) * rad
    pp = H.DC + np.stack([(S[0] + bulge) * cos(el) * sin(az), -(S[1] + bulge) * cos(el) * cos(az), (S[2] + bulge) * sin(el)], -1); v = 1 + rg.uniform(-.14, .14); k.add(K.grid(pp, flip=True), copper if i % 3 else verd, tint=(v, v * .97, v * .95), smooth=50)
el = lip(az) * D2R; S = np.array((1.60, 1.70, 1.60)) * 1.05; p = H.DC + np.stack([S[0] * cos(el) * sin(az), -S[1] * cos(el) * cos(az), S[2] * sin(el)], -1); k.add(K.tube(p, .062, 12), brass, smooth=60); q = p[::2] - H.DC; k.add(K.rivets(p[::2] + np.array((0, 0, .055)) + q * .004, q * .4 + np.array((0, 0, 1.)), .014), brassd, smooth=60)
inner = np.stack([H.DC + np.stack([(S[0] - d) * cos(el + e) * sin(az), -(S[1] - d) * cos(el + e) * cos(az), (S[2] - d) * sin(el + e)], -1) for d, e in ((.02, 0), (.16, 0), (.2, -.1), (.2, -.7))], 0); k.add(K.grid(inner), brassd, smooth=40)
# tail cone, nozzle ring, rudder, shaft
zt = float(H.zc(6.05)); ax = K.look((0, 6.05, zt), (0, 1, 0)); k.add(K.lathe([(.40, -.02), (.37, .06), (.25, .14), (.17, .2), (.16, .3)], 36), brass, .006, ax)
k.add(K.cring([(.90, .02), (.985, .0), (1.03, .06), (1.045, .25), (1.02, .47), (.985, .55), (.93, .54), (.905, .3)], 80), teal, .006, ax, tint=(.95, 1, 1)); k.add(K.ring(1.0, .03, 80, 8), brass, m=ax @ K.xf((0, 0, .0)), smooth=60); k.add(K.ring(.96, .026, 80, 8), brass, m=ax @ K.xf((0, 0, .55)), smooth=60); t = np.linspace(0, 2 * pi, 36, endpoint=False); k.add(K.rivets(np.c_[1.043 * cos(t), 1.043 * sin(t), 0 * t + .13], np.c_[cos(t), sin(t), 0 * t], .013), brassd, m=ax, smooth=60)
for a in (45, 135, 225, 315): c, s = cos(a * D2R), sin(a * D2R); k.add(K.bar((.3 * c, .3 * s, -.35), (1.0 * c, 1.0 * s, .1), .04, .2, up=(c * .3, s * .3, 1)), brassd, .012, ax)
# whale flukes and dorsal fin (fixed), with ribs
def foil(outline_le, outline_te, th, n=26, m=9):
    """Lens-section fin between two edge curves given as functions of s 0..1 -> (x, y)."""
    s = np.linspace(0, 1, n); a, b = outline_le(s), outline_te(s); u = (1 - np.cos(np.linspace(0, pi, m))) / 2; tk = th * (1 - s)**.55 + .008; up = np.stack([np.c_[a * (1 - w) + b * w, tk * 1.9 * np.sqrt(w) * (1 - w) + .002] for w in u], 1); dn = up[:, ::-1][:, 1:-1] * np.array((1, 1, -1)); return K.grid(np.concatenate([up, dn], 1), cv=True)
fle = lambda s: np.c_[.18 + 1.55 * s, -.62 + .95 * s**1.7 + .02 * sin(s * 40) * s]; fte = lambda s: np.c_[.18 + 1.55 * s, .28 + .28 * s - .16 * sin(s * pi) + .05 * s]
for sd in (1, -1):
    mt = K.xf((0, 5.15, -.2), (0, 0 if sd == 1 else 0, 0)) @ np.diag((sd, 1, 1, 1.)); v, f = foil(fle, fte, .11); k.add((v, f if sd == 1 else [q[:, ::-1] for q in f]), teal, m=mt, smooth=50, tint=(.95, 1, 1)); s = np.linspace(0, .97, 20); k.add(K.tube(np.c_[fle(s), 0 * s], .034 * (1.1 - s * .7), 8), brass, m=mt, smooth=60)
    for q in (.15, .35, .55, .75): a, b = fle(np.array([q]))[0], fte(np.array([q]))[0]; w = np.linspace(.03, .95, 9); tk = (.11 * (1 - q)**.55 + .008) * 1.9 * np.sqrt(w) * (1 - w) + .006; k.add(K.tube(np.c_[a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, tk], .012, 6), brassd, m=mt, smooth=60)
dle = lambda s: np.c_[.25 + .95 * s, -.55 + .8 * s**1.3]; dte = lambda s: np.c_[.25 + .95 * s, .38 - .1 * sin(s * pi) + .1 * s]; mt = K.xf((0, 4.15, .4), (0, -pi / 2, 0)); v, f = foil(dle, dte, .10); k.add((v, f), teal, m=mt, smooth=50); s = np.linspace(0, .97, 16); k.add(K.tube(np.c_[dle(s), 0 * s], .03 * (1.1 - s * .7), 8), brass, m=mt, smooth=60)
k.flush('hull')
# ---- moving parts ----
def pivot(name, loc, rot=(0, 0, 0)): o = C.empty(name, loc, GEAR, root, .3); o.rotation_euler = rot; return o
pv = pivot('SUB_PROP', (0, 6.34, zt)); K.drv(pv, 'rotation_euler', 1, 'p*6.283185', p=(root, 'prop')); kp = K.Kit(GEAR, pv)
kp.add(K.lathe([(.17, -.14), (.175, .0), (.165, .12), (.12, .22), (.05, .29), (0, .30)], 28), brass, .004, K.look((0, 0, 0), (0, 1, 0)))
for i in range(5):
    s = np.linspace(0, 1, 14); u = np.linspace(-1, 1, 9); S, U = np.meshgrid(s, u, indexing='ij'); rr = .13 + .74 * S; ch = .17 * (sin(pi * (S * .82 + .16))**.8) + .03; tw = (62 - 34 * S) * D2R; ang = U * ch * cos(tw) / rr * 1.25 + .35 * S**2; yy = -U * ch * sin(tw) + .02 * S; tk = .016 * (1 - S * .6) * (1 - U**2) + .003
    f = lambda sg: np.stack([rr * cos(ang), yy + sg * tk, rr * sin(ang)], -1); P2 = np.concatenate([f(1), f(-1)[:, ::-1][:, 1:-1]], 1); kp.add(K.grid(P2, cv=True), brass, m=K.xf(rot=(0, i * 2 * pi / 5, 0)), smooth=60)
kp.flush('prop')
rd = pivot('SUB_RUDDER', (0, 6.80, zt)); K.drv(rd, 'rotation_euler', 2, 'r*0.5', r=(root, 'rudder')); kr = K.Kit(GEAR, rd)
rle = lambda s: np.c_[-1.12 + 2.24 * s, -.10 - .06 * sin(s * pi)]; rte = lambda s: np.c_[-1.12 + 2.24 * s, .10 + .36 * sin(pi * np.clip(s * .94 + .03, 0, 1))**.55 + .03 * sin(s * 28)]
s = np.linspace(0, 1, 24); u = np.linspace(0, 1, 8); a, b = rle(s), rte(s); tk = .035; up = np.stack([np.c_[a * (1 - w) + b * w, np.full(24, tk * 2 * math.sqrt(w + .02) * (1 - w) + .004)] for w in u], 1); dn = up[:, ::-1][:, 1:-1] * np.array((1, 1, -1)); kr.add(K.grid(np.concatenate([up, dn], 1), cv=True), teal, m=K.xf(rot=(0, -pi / 2, 0)), smooth=45); kr.add(K.tube([(0, -.05, -1.16), (0, -.05, 1.16)], .035, 10), brass, smooth=60)
for z in (-.7, 0, .7): kr.add(K.box(.09, .34, .05), brassd, .01, K.xf((0, .08, z)))
kr.flush('rudder'); k2 = K.Kit(GEAR, root)
for z in (-1., 1.): k2.add(K.bar((0, 6.5, zt + z * .98), (0, 6.8, zt + z * 1.1), .05, .05), brass, .01)
# bow planes shaped like flippers with knobs on the leading edge
for sd in (1, -1):
    y, a = -3.35, -12; p, N = H.P(y, a if sd == 1 else 180 - a, .02); pv = pivot(f'SUB_PLANE_{"L" if sd == 1 else "R"}', p); K.drv(pv, 'rotation_euler', 0, 'd*0.5', d=(root, 'dive_plane')); kd = K.Kit(GEAR, pv)
    le = lambda s: np.c_[2.05 * s, -.40 + .72 * s**1.8 - .035 * np.maximum(sin(s * 31), 0) * (s > .08)]; te = lambda s: np.c_[2.05 * s, .36 - .10 * sin(s * 2.6) + .58 * s**1.6]; mt = K.xf((0, 0, 0), (0, sd * 16 * D2R, 0)) @ np.diag((sd, 1, 1, 1.)); v, f = foil(le, te, .13, 44, 11); kd.add((v, f if sd == 1 else [q[:, ::-1] for q in f]), teal, m=mt, smooth=50); s = np.linspace(.02, .98, 50); kd.add(K.tube(np.c_[le(s), 0 * s], (.045 + .012 * np.maximum(sin(s * 31), 0)) * (1.1 - s * .6), 9), copper, m=mt, smooth=60)
    for q in (.12, .28, .44, .6, .76, .9):
        a_, b_ = le(np.array([q]))[0], te(np.array([q]))[0]; w = np.linspace(.03, .97, 9); tk = (.13 * (1 - q)**.55 + .008) * 1.9 * np.sqrt(w) * (1 - w) + .005
        for sg in (1, -1): kd.add(K.tube(np.c_[a_[0] + (b_[0] - a_[0]) * w, a_[1] + (b_[1] - a_[1]) * w, sg * tk], .012, 6), brass, m=mt, smooth=60)
        kd.add(K.rivets(np.c_[a_[0] + (b_[0] - a_[0]) * w[1:-1] + .035, a_[1] + (b_[1] - a_[1]) * w[1:-1], tk[1:-1] - .004], np.tile((0, 0, 1.), (7, 1)), .009), brassd, m=mt, smooth=60)
    kd.add(K.lathe([(.34, -.06), (.35, .02), (.28, .07), (.16, .12), (.14, .2)], 30), brass, .006, K.look((-.02 * sd, 0, 0), (sd, 0, -.2))); kd.flush('plane')
# ---- deck ----
kd = K.Kit(DECKC, root); wid = .125
for i in range(-7, 8):
    x = i * (wid + .008); ys = np.linspace(-4.6, 4.0, 200); ok = np.abs(x) + wid / 2 < H.deck_w(ys)
    if not ok.any(): continue
    y0, y1 = ys[ok][0], ys[ok][-1]; cuts = np.r_[y0, np.sort(rg.uniform(y0 + .8, y1 - .8, 3)), y1]
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a < .25: continue
        for a, b in ([(a, b)] if not (abs(x) < .6 and a < 1.05 and b > .15) else [(a, .1), (1.12, b)]):
            if b - a < .1: continue
            yy = np.linspace(a + .003, b - .003, max(3, int((b - a) / .4))); z = H.deck_z(yy) + rg.normal(0, .003); q = np.stack([np.c_[0 * yy + x + dx, yy, z + dz] for dx, dz in ((-wid / 2, -.035), (wid / 2, -.035), (wid / 2, 0), (-wid / 2, 0))], 1); v, f = K.grid(q, cv=True); f += [np.array([[3, 2, 1, 0]]), np.array([[0, 1, 2, 3]]) + (len(yy) - 1) * 4]; t = 1 + rg.uniform(-.28, .2); kd.add((v, [g[:, ::-1] for g in f]), teak, .006, tint=(t, t * rg.uniform(.94, 1.03), t * rg.uniform(.9, 1.05)))
            for e in (a + .04, b - .04): kd.add(K.rivets([(x - .035, e, H.deck_z(e) + .001), (x + .035, e, H.deck_z(e) + .001)], [(0, 0, 1.)] * 2, .008, 6), brassd, smooth=60)
yy = np.linspace(-4.62, 4.02, 90); w = np.maximum(H.deck_w(yy), .02)
for sd in (1, -1):
    z = H.deck_z(yy); zh = H.ztop(yy, w) - .05; q = np.stack([np.c_[sd * (w + o), yy, a] for o, a in ((.0, z - .01), (.035, z - .01), (.05, zh * .5 + z * .5), (.10, zh))], 1); kd.add(K.grid(q, flip=sd == -1), teal, .004, tint=(.85, .9, .95)); kd.add(K.tube(np.c_[sd * (w + .025), yy, z + .005], .026, 8), brass, smooth=60)
    for y in np.arange(-3.7, 3.4, .42):
        ww = float(H.deck_w(y)) + .055; a = float(H.deck_z(y)); b = float(H.ztop(y, ww)); 
        if a - b > .09: kd.add(K.ball(1, 12, 7, (.02, .11, min(.055, (a - b) * .3))), dark, m=K.xf((sd * (ww + .006), y, (a + b) / 2 + .02)), smooth=180); kd.add(K.tube(np.c_[np.full(20, sd * (ww + .018)), y + .125 * cos(np.linspace(0, 2 * pi, 20, endpoint=False)), (a + b) / 2 + .02 + min(.068, (a - b) * .35) * sin(np.linspace(0, 2 * pi, 20, endpoint=False))], .010, 6, True), brassd, smooth=60)
    # rails
    ps = [-3.9, -3.0, -2.1, -1.2, -.35, 1.55, 2.35, 3.05]; tops = []
    for y in ps: x = sd * (float(H.deck_w(y)) - .03); z = float(H.deck_z(y)); kd.add(K.lathe([(.05, 0), (.052, .015), (.026, .04), (.018, .07), (.015, .4), (.024, .42), (.024, .45), (.014, .47), (.013, .84), (.03, .86), (.034, .895), (.022, .925), (0, .935)], 12), brass, .002, K.xf((x, y, z), (0, sd * .06, 0)), smooth=45); tops.append((x + sd * .054, y, z + .87))
    for a, b in zip(tops[:-1], tops[1:]):
        for dz, sg in ((0, .05), (-.43, .06)):
            if a[1] < -.3 and b[1] > 1: continue
            o = np.array((-sd * .026 * (dz < 0), 0, dz)); kd.add(K.rope(K.sagline(np.array(a) + o, np.array(b) + o, sg, 12), .013), rope, smooth=60, tint=.9 + .1 * rg.random())
    # gangway lamp posts at bow and stern of the rail
    for y in (ps[0], ps[-1]):
        x = sd * (float(H.deck_w(y)) - .03); z = float(H.deck_z(y)) + .93; mt = K.xf((x + sd * .05, y, z)); kd.add(K.lathe([(.05, 0), (.055, .02), (.03, .03)], 12), brass, .003, mt); kd.add(K.lathe([(.03, .03), (.05, .07), (.05, .14), (.03, .18)], 14, False), bulbg, m=mt, smooth=180); kd.add(K.lathe([(.062, .165), (.05, .2), (.02, .225), (.012, .25), (0, .252)], 14), copper, .003, mt)
        for a in range(4): c, s = cos(a * pi / 2 + .78) * .058, sin(a * pi / 2 + .78) * .058; kd.add(K.tube([(c, s, .02), (c, s, .175)], .005, 5), brass, m=mt)
# deck gear: coil, bollards, cleats, life ring, skylight, anchor
def coil(cx, cy, z, r0, turns, r, tint=1., lay=1):
    t = np.linspace(0, turns * 2 * pi, turns * 30); q = r0 + (t / (2 * pi)) * r * 1.95 / 1; kd.add(K.tube(np.c_[cx + q * cos(t), cy + q * sin(t), z + r + .003 * sin(t * 3.3)], r, 9, tw=.55 / r), rope, smooth=60, tint=tint)
coil(.18, -2.55, float(H.deck_z(-2.5)), .09, 7, .02); coil(-.3, 2.35, float(H.deck_z(2.35)), .08, 5, .018, .8); coil(-.3, 2.35, float(H.deck_z(2.35)) + .036, .10, 4, .018, .85)
for y in (-3.5, 2.75):
    for x in (-.12, .12): kd.add(K.lathe([(.085, 0), (.085, .025), (.055, .04), (.052, .17), (.075, .19), (.078, .215), (.05, .235), (0, .24)], 20), iron, .004, K.xf((x, y, float(H.deck_z(y)))))
for sd in (1, -1):
    for y in (-1.7, 1.95): x = sd * (float(H.deck_w(y)) - .16); z = float(H.deck_z(y)); kd.add(K.tube(K.curve([(x, y - .15, z + .085), (x, y - .07, z + .07), (x, y + .07, z + .07), (x, y + .15, z + .085)], 12), .017, 8), brass, smooth=60); [kd.add(K.lathe([(.028, 0), (.018, .03), (.018, .07)], 10), brass, .002, K.xf((x, y + d, z))) for d in (-.05, .05)]
mt = K.look((-.80, -1.62 + .0, 2.0), (-1, 0, .06)); mt[:3, 3] = (-.80, -1.65, 1.93)
for i in range(8): a0 = i * pi / 4; t = np.linspace(a0, a0 + pi / 4 - .0, 9); kd.add(K.tube(np.c_[.27 * cos(t), .27 * sin(t), 0 * t], .062, 12, flat=.8, caps=False), (cream, red)[i % 2], m=mt, smooth=60)
t = np.linspace(0, 2 * pi, 60, endpoint=False); kd.add(K.tube(np.c_[(.345 + .018 * abs(sin(t * 4))) * cos(t), (.345 + .018 * abs(sin(t * 4))) * sin(t), 0 * t], .010, 7, True), rope, m=mt, smooth=60)
z = float(H.deck_z(-1.75)); kd.add(K.box(.62, .72, .16, .93, .93), teal, .012, K.xf((0, -1.3, z + .08))); kd.add(K.box(.5, .6, .05, .9, .9), brass, .01, K.xf((0, -1.3, z + .185)))
for x in (-.115, .115):
    for y in (-.14, .14): kd.add(K.box(.19, .24, .012), warm, m=K.xf((x, -1.3 + y, z + .207)))
kd.flush('deck')
# ---- conning tower ----
kt = K.Kit(DECKC, root); n = 72; t = np.linspace(0, 2 * pi, n, endpoint=False)
def oval(s=1., dy=0., z=0.): c, q = cos(t), sin(t); y = np.sign(q) * abs(q)**.95 * np.where(q > 0, 1.28, .92) * s; x = np.sign(c) * abs(c)**.9 * .64 * s * (1 - .28 * np.clip(q, 0, 1)**2); return np.c_[x, y + H.HATCH_Y + .1 + dy, 0 * t + z]
secs = [(1.16, 1.18), (1.07, 1.42), (1.03, 1.56), (1., 1.7), (.965, 2.0), (.955, 2.3), (.985, 2.42), (1.03, 2.50), (1.05, 2.54), (1.05, 2.565), (.99, 2.575), (.70, 2.58)]
v, f = K.grid(np.stack([oval(s, 0, z) for s, z in secs], 0), cv=True, flip=True); kt.add((v, f), teal, .006, smooth=35)
q = oval(.70, 0, 2.58); c = np.c_[.44 * cos(t), H.HATCH_Y + .44 * sin(t), 0 * t + 2.585]; kt.add(K.grid(np.stack([q, c], 0), cv=True, flip=True), teak, .0, smooth=30, tint=(1.05, 1.05, 1.05))
for s, z, rr, m in ((1.05, 2.555, .03, brass), (1.035, 1.58, .026, brass), (.958, 2.16, .02, brassd), (1.17, 1.44, .0, brass)):
    if rr: kt.add(K.tube(oval(s, 0, z), rr, 8, True), m, smooth=60)
for z, s in ((1.66, 1.012), (2.22, .962), (2.10, .964), (2.40, .985)): p = oval(s, 0, z)[::2]; g = p - np.array((0, H.HATCH_Y + .1, 0)); g[:, 2] = 0; kt.add(K.rivets(p, g, .011), brassd, smooth=60)
for sd in (1, -1):
    for y, z in ((.25, 1.90), (.72, 1.90), (1.2, 1.90)):
        i = np.argmin(abs(oval(.965)[:, 1] - y) + 9 * (np.sign(oval()[:, 0]) != sd)); p = oval(.972, 0, z)[i]; mt = K.look(p + np.array((sd * .012, 0, 0)), (sd, .06 * (y > 1), -.04)); rr = .115; kt.add(K.cring([(rr, -.03), (rr * 1.4, -.03), (rr * 1.4, .03), (rr * 1.2, .05), (rr, .03)], 32), brass, .003, mt); kt.add(K.disc(rr, .012, .008), warm, m=mt, smooth=180); kt.add(K.disc(rr, .03, .014), glass, m=mt, smooth=180); a = np.linspace(0, 2 * pi, 8, endpoint=False); kt.add(K.rivets(np.c_[rr * 1.29 * cos(a), rr * 1.29 * sin(a), 0 * a + .042], np.tile((0, 0, 1.), (8, 1)), .009), brassd, m=mt, smooth=60)
    # boarding steps and grab rail on both sides, footplate at deck level
    for z in (1.78, 2.02, 2.27): p = np.array((sd * .665, .36 - .75 * 0, z)); kt.add(K.tube(K.curve([p + (-.05 * sd, -.0, 0), p + (.10 * sd, 0, -.01), p + (.10 * sd, .3, -.01), p + (-.05 * sd, .3, 0)], 16), .014, 8), brass, smooth=60)
    kt.add(K.tube(K.curve([(sd * .60, .16, 1.75), (sd * .72, .16, 1.85), (sd * .72, .16, 2.55), (sd * .6, .16, 2.62)], 20), .014, 8), brass, smooth=60)
# bridge rail aft of the hatch
a = np.linspace(-.35, pi + .35, 9); rp = np.c_[.62 * cos(a), H.HATCH_Y + .1 + 1.18 * sin(a) * (sin(a) > 0) + .5 * sin(a) * (sin(a) <= 0), 0 * a + 2.57]
for p in rp: kt.add(K.lathe([(.032, 0), (.016, .03), (.013, .6), (.02, .62), (.0, .64)], 10), brass, .002, K.xf(p), smooth=45)
kt.add(K.tube(K.curve(rp + (0, 0, .62), 60), .02, 8), brass, smooth=60); kt.add(K.tube(K.curve(rp + (0, 0, .32), 60), .012, 7), brassd, smooth=60)
# hatch coaming, shaft with ladder, lid
kt.add(K.cring([(.43, -.10), (.52, -.10), (.52, .02), (.505, .045), (.45, .05), (.43, .03)], 64), brass, .005, K.xf((0, H.HATCH_Y, 2.585)), smooth=35); shaft = M.paint('DEEP_shaft', '#8a6a48', shade='#3a2320', light='#d8ad74', stroke=9, rough=.6, tint_attr='tint', kind='brushed'); zz = np.linspace(2.5, .1, 12); kt.add(K.grid(np.stack([np.c_[.435 * cos(t), H.HATCH_Y + .435 * sin(t), 0 * t + z] for z in zz], 0), cv=True), shaft, smooth=180, tint=(.9, .9, .9))
for z in (.4, .9, 1.4, 1.9, 2.35): kt.add(K.ring(.43, .014, 48, 6), brassd, m=K.xf((0, H.HATCH_Y, z)), smooth=60)
for x in (-.17, .17): kt.add(K.tube([(x, H.HATCH_Y + .36, .1), (x, H.HATCH_Y + .36, 2.62)], .016, 8), brass, smooth=60)
for z in np.arange(.25, 2.55, .24): kt.add(K.tube([(-.17, H.HATCH_Y + .36, z), (.17, H.HATCH_Y + .36, z)], .014, 8), brass, smooth=60)
# foghorns, tower lamp, box of signal flags
for x, s in ((-.34, 1.), (.30, .78)): mt = K.look((x, H.HATCH_Y - .60, 2.70), (0, -1, .12)) @ K.xf(sc=s); kt.add(K.lathe([(.02, -.32), (.024, -.1), (.03, .0), (.045, .1), (.075, .2), (.125, .27), (.135, .275), (.128, .285), (.10, .24), (.05, .15), (.02, .05)], 28, False), brass, .002, mt, smooth=60); kt.add(K.tube([(x, H.HATCH_Y - .55, 2.57), (x, H.HATCH_Y - .55, 2.70)], .015, 8), brassd)
kt.flush('tower')
lid = C.empty('SUB_HATCH', (0, H.HATCH_Y + .53, 2.66), GEAR, root, .2); K.drv(lid, 'rotation_euler', 0, '-h*1.95', h=(root, 'hatch')); kl = K.Kit(GEAR, lid); mt = K.xf((0, -.53, -.02))
kl.add(K.lathe([(.44, -.03), (.51, -.03), (.52, .0), (.50, .04), (.40, .085), (.22, .12), (0, .13)], 56), brass, .005, mt, smooth=35); kl.add(K.lathe([(.40, -.035), (.3, .02), (0, .05)], 40, False), brassd, m=mt, smooth=60); a = np.linspace(0, 2 * pi, 24, endpoint=False); kl.add(K.rivets(np.c_[.46 * cos(a), .46 * sin(a), 0 * a + .058], np.tile((0, 0, 1.), (24, 1)), .014), brassd, m=mt, smooth=60); kl.add(K.handwheel(.2, .014, 5), red, m=mt @ K.xf((0, 0, .17)), smooth=60); kl.add(K.handwheel(.15, .012, 4), brass, m=mt @ K.xf((0, 0, -.08), (pi, 0, 0)), smooth=60); kl.add(K.lathe([(.03, -.1), (.03, .2)], 10), steel, .002, mt)
for x in (-.12, .12): kl.add(K.box(.07, .2, .045), brass, .008, K.xf((x, -.08, .01)))
kl.add(K.tube([(-.2, 0, 0), (.2, 0, 0)], .025, 10), steel, smooth=60); kl.flush('hatchlid')
# periscope
pe = C.empty('SUB_SCOPE', (.0, 1.52, 2.58), GEAR, root, .2); K.drv(pe, 'location', 2, '1.45+1.13*p', p=(root, 'periscope')); K.drv(pe, 'rotation_euler', 2, 't*6.283185', t=(root, 'scope_turn')); kp = K.Kit(GEAR, pe)
kp.add(K.lathe([(.062, -.9), (.062, .75), (.055, .76), (.048, .78), (.048, 1.28), (.07, 1.30), (.075, 1.34), (.075, 1.55), (.06, 1.60), (.03, 1.63), (0, 1.635)], 24), brass, .003, smooth=40); mt = K.look((0, -.05, 1.45), (0, -1, 0)); kp.add(K.lathe([(.055, 0), (.06, .05), (.066, .07), (.052, .075), (.05, .05)], 24, False), brassd, .002, mt); kp.add(K.disc(.05, .06, .05), glass, m=mt, smooth=180); kp.add(K.disc(.05, .03, .03), dark, m=mt); [kp.add(K.ring(.066, .01, 24, 6), brassd, m=K.xf((0, 0, z)), smooth=60) for z in (.1, .7, 1.2)]
kp.flush('scope'); k2.add(K.lathe([(.14, 0), (.145, .03), (.09, .06), (.085, .2), (.1, .22), (.07, .24)], 24), brass, .004, K.xf((0, 1.52, 2.57)))
# jumping wires with a string of small warm bulbs (the crew's Christmas lights)
W = []
for a, b in (((0, -4.15, 1.62), (0, 1.40, 3.55)), ((0, 1.66, 3.55), (0, 4.6, 1.42))):
    if a[1] < 0: k2.add(K.lathe([(.04, -.35), (.02, .02), (.0, .03)], 8), brass, .002, K.xf((0, -4.15, 1.62)))
    p = K.sagline(a, b, .16, 60); k2.add(K.tube(p, .007, 5), iron, smooth=60); n = int(np.linalg.norm(np.array(a) - b) / .33)
    for i in range(1, n): u = i / n; q = np.array([np.interp(u, np.linspace(0, 1, 60), p[:, c]) for c in range(3)]); W.append(q)
for i, q in enumerate(W): k2.add(K.lathe([(.012, 0), (.012, -.025), (.008, -.03)], 7), brassd, m=K.xf(q)); k2.add(K.lathe([(1e-3, -.075), (.013, -.065), (.019, -.05), (.014, -.03), (.008, -.025)], 9, False), bulbg, m=K.xf(q), smooth=180)
# headlamps on brackets like cheeks
for sd in (1, -1):
    p = np.array((sd * 1.52, -5.55, -.12)); d = np.array((sd * .10, -1, -.10)); mt = K.look(p, d); k2.add(K.lathe([(.05, -.30), (.13, -.27), (.20, -.16), (.235, .0), (.24, .10), (.27, .115), (.275, .16), (.255, .19), (.225, .18), (.215, .12), (.12, -.08)], 40, False), brass, .004, mt, smooth=40); k2.add(K.disc(.215, .06, .08, 32), lampg, m=mt, smooth=180); k2.add(K.disc(.225, .2, .15, 32), glass, m=mt, smooth=180); k2.add(K.ring(.25, .012, 40, 6), brassd, m=mt @ K.xf((0, 0, .02)), smooth=60)
    for a in range(3): c, s = cos(a * pi / 3), sin(a * pi / 3); k2.add(K.tube([(-.24 * c, -.24 * s, .2), (0, 0, .225), (.24 * c, .24 * s, .2)], .008, 6), brass, m=mt, smooth=60)
    k2.add(K.bar(p + (-sd * .05, .2, -.08), H.P(-5.1, 12 if sd == 1 else 168, 0)[0], .07, .11), brass, .012); k2.add(K.tube(K.curve([p + (0, .3, 0), p + (0, .6, .12), H.P(-4.7, 25 if sd == 1 else 155, .03)[0]], 14), .018, 7), iron, smooth=60)
    li = L.light('SPOT', f'SUB_headlamp_{sd}', p + d * .24, p + d * 5, 900, '#ffd9a0', .12, angle=46, blend=.7, c=LT, vol=1.5, parent=root); K.drv(li.data, 'energy', None, '900*l', l=(root, 'lights')); C.empty(f'MARK_headlamp_{"L" if sd == 1 else "R"}', p + d * .2, EXT, root).rotation_euler = li.rotation_euler
# visible beams (additive cones, 'beam' property)
BM = C.coll('SUB_EXT_BEAMS', EXT); bm = bpy.data.materials.new('DEEP_beam'); bm.use_nodes = True; nt = bm.node_tree; nt.nodes.clear(); t_ = M.T(nt); fc = t_.m('SUBTRACT', 1., t_.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs[1]); l_ = t_.attr('len'); st = t_.n('ShaderNodeTexNoise', {'Vector': t_.stretch(t_.attr('rest', True), (1.2, .25, 1.2)), 'Scale': 1.1, 'Detail': 3.}).outputs[0]; pw = t_.n('ShaderNodeValue'); pw.name = 'beam'; e_ = t_.m('MULTIPLY', t_.m('MULTIPLY', t_.m('POWER', fc, 2.4), t_.m('EXPONENT', t_.m('MULTIPLY', l_, -3.4))), t_.m('MULTIPLY', t_.rng(l_, 1., .55), t_.m('ADD', .55, st))); em = t_.n('ShaderNodeEmission', {'Color': M.rgb('#ffdf9e'), 'Strength': t_.m('MULTIPLY', e_, t_.m('MULTIPLY', pw.outputs[0], .5))}); o_ = t_.n('ShaderNodeOutputMaterial'); nt.links.new(t_.n('ShaderNodeAddShader', {0: em.outputs[0], 1: t_.n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0], o_.inputs[0]); K.drv(pw.outputs[0], 'default_value', None, 'b*l', b=(root, 'beam'), l=(root, 'lights')); bm.use_transparent_shadow = True
for sd in (1, -1):
    p = np.array((sd * 1.52, -5.55, -.12)); d = np.array((sd * .10, -1, -.10)); s_ = np.linspace(0, 1, 14); v, f = K.lathe(np.c_[.21 + 2.3 * s_, .2 + 12 * s_], 40, False); o = K.raw(f'SUB_beam_{sd}', K.ap(K.look(p, d), v), f, BM, bm, root); C.finish(o, 0, 2, 180); C.attr(o.data, 'len', np.repeat(s_, 40)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
# anchor stowed on the starboard bow
def anchor(mt):
    k2.add(K.tube([(0, 0, 0), (0, 0, .62)], .028, 10), iron, m=mt, smooth=60); k2.add(K.ring(.055, .014, 20, 7), iron, m=mt @ K.xf((0, 0, .67), (pi / 2, 0, 0)), smooth=60); k2.add(K.tube([(-.2, 0, .54), (.2, 0, .54)], .018, 8), iron, m=mt, smooth=60); a = np.linspace(-2.4, -.74, 18); k2.add(K.tube(np.c_[.33 * cos(a), 0 * a, .33 + .33 * sin(a) + .0], .026 * (1.1 - .3 * abs(np.linspace(-1, 1, 18))), 9), iron, m=mt, smooth=60)
    for s in (1, -1): k2.add(K.prism([(-.07, 0), (.07, 0), (0, .15)], .025), iron, .006, mt @ K.look((s * .25, 0, .10), (s * .5, 0, .6)) @ K.xf((0, -.02, 0), (0, 0, 0)))
p, N = H.P(-4.55, 180 - 38, .12); anchor(K.look(p, (.0, .35, -1), N) @ K.xf((0, 0, -.1)))
ch = K.curve([p + (.0, -.05, .1), p + (.25, .1, .42), (-.30, -3.75, float(H.deck_z(-3.75)) + .05)], 26)
for i, q in enumerate(ch[:-1]): k2.add(K.tube(np.c_[.022 * cos(np.linspace(0, 2 * pi, 12, endpoint=False)), 0 * np.zeros(12), .036 * sin(np.linspace(0, 2 * pi, 12, endpoint=False))], .007, 6, True), iron, m=K.look(q, ch[i + 1] - q) @ K.xf(rot=(0, 0, i * pi / 2)), smooth=60)
# stern mast with a lantern
k2.add(K.tube([(0, 3.72, 1.2), (0, 3.95, 2.35)], [.022, .014], 9), brass, smooth=60); mt = K.xf((0, 3.96, 2.36)); k2.add(K.lathe([(.03, .0), (.055, .05), (.055, .13), (.03, .17)], 14, False), bulbg, m=mt, smooth=180); k2.add(K.lathe([(.07, .155), (.05, .2), (.015, .23), (0, .25)], 14), brass, .003, mt); k2.add(K.lathe([(.06, -.02), (.06, .01), (.03, .02)], 14), brass, .003, mt)
k2.flush('gear')
# ---- light inside for when the real interior is not attached ----
kg = K.Kit(GUTS, root); wall = M.paint('DEEP_guts', '#9a6236', shade='#3a1e1c', light='#f0b070', stroke=5, rough=.6, kind='wood', tint_attr='tint', grain_axis='y', emit=.35)
ys = np.linspace(-5.2, 1.7, 14); prof = [(1.42, 0), (1.55, .5), (1.6, 1.), (1.55, 1.45), (1.3, 1.9), (.8, 2.22), (0, 2.32), (-.8, 2.22), (-1.3, 1.9), (-1.55, 1.45), (-1.6, 1.), (-1.55, .5), (-1.42, 0)]; v, f = K.grid(np.stack([[(x * (1 - .16 * max(0, -4.6 - y) / .6), y, H.FLOOR + z) for x, z in prof] for y in ys], 0)); c = v[f[0]].mean(1); kg.add((v, [f[0][~((abs(c[:, 1] - H.WIN_Y) < .75) & (abs(c[:, 2] - H.WIN_Z) < .7) & (abs(c[:, 0]) > 1.2))]]), wall, smooth=60); kg.add(K.box(2.7, 6.2, .06), wall, .0, K.xf((0, -1.4, H.FLOOR - .03))); kg.add(K.box(3.1, .05, 2.3), wall, m=K.xf((0, 1.72, H.FLOOR + 1.15)))
for y in ys[::2]: kg.add(K.tube(K.curve([(x * .98 * (1 - .16 * max(0, -4.6 - y) / .6), y, H.FLOOR + z) for x, z in prof], 40), .045, 6), brassd, smooth=60)
kg.add(K.handwheel(.5, .03, 8, .08), wall, m=K.look((0, -4.35, H.FLOOR + 1.05), (0, 1, .1)), smooth=60); kg.add(K.lathe([(.16, 0), (.10, .1), (.08, .9), (.14, 1.0)], 16), brass, m=K.xf((0, -4.5, H.FLOOR)))
for y in (-3.8, -.6): kg.add(K.lathe([(.05, 0), (.09, .06), (.09, .16), (.04, .22)], 14, False), bulbg, m=K.xf((0, y, H.FLOOR + 1.75)), smooth=180); li = L.light('POINT', 'SUB_guts', (0, y, H.FLOOR + 1.7), None, 70, '#ffb060', .12, c=GUTS, parent=root); K.drv(li.data, 'energy', None, '70*l', l=(root, 'lights'))
kg.flush('guts')
li = L.light('POINT', 'SUB_shaftlight', (0, H.HATCH_Y - .1, .5), None, 26, '#ffb460', .1, c=LT, parent=root); K.drv(li.data, 'energy', None, '26*l', l=(root, 'lights'))
# ---- ice and snow above the waterline ----
ki = K.Kit(ICE, root); ice, snow = K.m_ice(), K.m_snow(); p, l = [], []
for sd in (1, -1):
    for y in np.sort(rg.uniform(-4.2, 3.7, 105)): p.append((sd * (float(H.deck_w(y)) + .04), y, float(H.deck_z(y)) - .005)); l.append(.05 + .22 * rg.random()**2.4 * (1.2 + sin(y * 2.3)))
    for a, b in ((-3.9, -3.0), (-3., -2.1), (-2.1, -1.2), (1.55, 2.35), (2.35, 3.05)):
        for y in rg.uniform(a, b, 7): u = (y - a) / (b - a); x = sd * (float(H.deck_w(y)) + .024); p.append((x, y, float(H.deck_z(y)) + .87 - .05 * 4 * u * (1 - u) - .01)); l.append(.03 + .09 * rg.random()**2)
for i in range(0, 72, 1):
    if rg.random() < .75: q = oval(1.05, 0, 2.53)[i]; p.append(q); l.append(.04 + .2 * rg.random()**2.6)
for a in rg.uniform(10, 170, 26): p.append((1.0 * cos(a * D2R) * -1, 6.05 + .28, zt + 1.0 * sin(a * D2R) - .04)) if 0 else None
ki.add(K.icicles(p, l, .012), ice, smooth=60)
def snowcap(outline_xy, zf, h, name=None):
    """Soft snow pad over an outline (N x 2), thickest in the middle."""
    o = np.asarray(outline_xy, float); c = o.mean(0); L_ = []
    for s, k_ in ((1.03, -.02), (1.04, .25), (.97, .7), (.8, .95), (.5, 1.), (.2, 1.)): q = c + (o - c) * s; L_.append(np.c_[q, zf(q) + h * k_ * (1 + .5 * C.fbm(np.c_[q, 0 * q[:, 0] + h * 50], 3.1, 3))])
    ki.add(K.grid(np.stack(L_, 0), cv=True, flip=True), snow, smooth=180)
def blob(cx, cy, rx, ry, seed): a = np.linspace(0, 2 * pi, 40, endpoint=False); q = 1 + .3 * C.fbm(np.c_[cos(a), sin(a)], 1.6, 3, seed); return np.c_[cx + rx * q * cos(a), cy + ry * q * sin(a)]
for i, (x, y, rx, ry, h) in enumerate(((.52, -3.2, .16, .5, .05), (-.55, -2.9, .15, .75, .06), (.66, -1.0, .10, .6, .05), (-.2, -3.75, .22, .2, .05), (-.62, 1.75, .12, .5, .05), (.5, 2.1, .2, .55, .06), (.1, 3.2, .3, .3, .06), (-.68, -.8, .08, .45, .045), (.62, 3.0, .08, .3, .04))): snowcap(blob(x, y, rx, ry, i * 3.1), lambda q: H.deck_z(q[:, 1]), h)
snowcap(blob(0, -1.3, .29, .34, 77), lambda q: np.full(len(q), float(H.deck_z(-1.75)) + .206), .05); snowcap(blob(-.38, 1.35, .14, .24, 9), lambda q: np.full(len(q), 2.58), .05); snowcap(blob(.36, 1.25, .16, .22, 19), lambda q: np.full(len(q), 2.58), .05)
for y0 in np.linspace(-4.5, -3.9, 1): pass
ki.flush('ice')
for n, p in (('MARK_hatch_rim', (0, H.HATCH_Y, 2.64)), ('MARK_window_L', (2.0, H.WIN_Y, H.WIN_Z)), ('MARK_window_R', (-2.0, H.WIN_Y, H.WIN_Z)), ('MARK_window', (-2.0, H.WIN_Y, H.WIN_Z)), ('MARK_pip_hatch', (-.02, H.HATCH_Y - .72, 2.58)), ('MARK_sailor_hatch', (0, H.HATCH_Y - .02, 1.15)), ('MARK_deck_fwd', (0, -2.2, float(H.deck_z(-2.2)))), ('MARK_deck_aft', (0, 2.2, float(H.deck_z(2.2)))), ('MARK_nose', (0, -6.95, -.62)), ('MARK_prop', (0, 6.6, zt)), ('MARK_interior', (0, 0, H.FLOOR)), ('MARK_waterline', (0, 0, 0))): C.empty(n, p, EXT, root, .15)
C.log('tris', {c.name: K.tris(c) for c in (HULL, DECKC, GEAR, ICE, GUTS)}, 'objs', len(EXT.all_objects), round(time.time() - t0, 1), 's'); K.nolight(); C.save('05_vehicles/sub/sub.blend')
