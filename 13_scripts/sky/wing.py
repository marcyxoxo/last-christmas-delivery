"""Feathered wing: anatomy tables, geometry (build) and pose maths (deltas). Left wing frame: x out, y back, z up, shoulder at the origin; the right wing is its mirror."""
import math
import numpy as np
from sky import kit as K
from sky.kit import Rx, Ry, Rz, ss, nz
D = math.radians
HUM, FORE, HAND = .66, .80, .46
AZ = dict(hum=(22, 84), fore=(-14, -77), hand=(6, 92))                      # degrees in the wing plane: (open, folded)
FOLD = 63.                                                                   # wing plane rolls down this far when folded
def pol(l, a): return np.array([l * math.cos(D(a)), l * math.sin(D(a)), 0.])
E0 = pol(HUM, 22); W0 = E0 + pol(FORE, -14); T0 = W0 + pol(HAND, 6)
def table():
    """28 flight feathers from the body outwards: seg, base, open azimuth, folded azimuth, length, width."""
    F = []
    for i in range(5): u = (i + .4) / 5; F.append(('T', E0 * u + [.0, .045, 0], 113 - 14 * u, 98 - 2 * u, .56 + .30 * u, .15))
    for i in range(13): u = (i + .5) / 13; F.append(('S', E0 + (W0 - E0) * u + [0, .035, 0], 98 - 12 * u, 96 - 9 * u, .87 + .09 * math.sin(u * 2.2), .150))
    ao = [81, 74, 67, 59, 51, 42, 32.5, 22.5, 12.5, 3]; le = [.98, 1.02, 1.07, 1.13, 1.19, 1.245, 1.28, 1.27, 1.2, 1.04]
    for i in range(10): u = (i + .5) / 10; F.append(('P', W0 + (T0 - W0) * u + [0, .02, 0], ao[i], 87 + 6.5 * u, le[i], .172 - .030 * u))
    return F
FT = table(); NF = len(FT); BASE = np.array([f[1] for f in FT]); AO = np.array([f[2] for f in FT]); AF = np.array([f[3] for f in FT]); LEN = np.array([f[4] for f in FT]); WID = np.array([f[5] for f in FT])
def at(fi, arr): return np.array([np.interp(fi, np.arange(NF), a) for a in np.asarray(arr, float).T]) if np.ndim(arr[0]) else float(np.interp(fi, np.arange(NF), arr))
# ---------------- geometry
LEx = [(-.14, -.17), (.3, -.17), (.8, -.19), (1.25, -.115), (1.42, -.06), (1.88, .055)]; TEx = [(-.14, .20), (.3, .19), (.62, .30), (1.0, .20), (1.39, .10), (1.88, .125)]; THx = [(-.14, .15), (.3, .125), (.62, .10), (1.39, .062), (1.88, .016)]
def sec(x): f = lambda t: np.interp(x, [p[0] for p in t], [p[1] for p in t]); return f(LEx), f(TEx), f(THx)
def surf(x, y):
    a, b, th = sec(x); q = np.clip((y - (a + b) / 2) / ((b - a) / 2), -1, 1); return th / 2 * math.sqrt(max(0, 1 - q * q)) * (1.12 - .25 * q)
def feather(L, W, nu=9, nv=22, r=None, prim=False, camber=.22, droop=.05, tip=1., rag=1.):
    """One vane: +Y along the shaft, X across (+X = leading side), Z up. Returns v, f, uv."""
    t_ = np.linspace(0, 1, nv); s = 1 - (1 - t_)**1.55; u = np.linspace(-1, 1, nu); s0 = .66 if prim else max(.5, 1 - .62 * W / L); q_ = np.clip((s - s0) / (1.004 - s0), 0, 1); w = ss(.0, .16, s) * np.sqrt(np.maximum(1 - q_**(1.7 if prim else 2.3), 0)); w = np.maximum(w, .04 * (s < .5)); lead = .72 if prim else .92; trail = 1.0
    if prim: em = 1 - .26 * ss(.36, .60, s); lead_w = w * lead * em; trail_w = w * trail * (1 - .16 * ss(.45, .72, s))
    else: lead_w = w * lead; trail_w = w * trail
    hw = W / 2 * np.where(u[None] > 0, lead_w[:, None], trail_w[:, None]); X = u[None] * hw; swp = np.abs(u[None])**1.4 * W * .34 * (1 - s[:, None] * .4); Y = s[:, None] * L - swp * ss(0, .3, s)[:, None] * .6 + 0 * X
    if r is not None and rag:
        for _ in range(int(3 * rag)):   # splits in the vane
            v0 = r.uniform(.35, .93); sd = r.choice([-1, 1]); k = int(np.argmin(abs(s - v0))); m = (np.sign(u) == sd) & (abs(u) > .3); X[k, m] *= 1 - r.uniform(.25, .6) * abs(u[m]); Y[k, m] -= .02 * L * abs(u[m])
        X[:, [0, -1]] *= 1 + rag * .10 * (r.random((nv, 2)) - .5); Y[2:, [0, -1]] += rag * .012 * L * (r.random((nv - 2, 2)) - .5)
    Z = -camber * np.abs(u[None])**1.8 * hw * 1.1 + .006 * L * np.exp(-(u[None] / .1)**2) * (1 - s[:, None]) - droop * L * s[:, None]**2.2 + (.0 if r is None else .012 * W * np.sin(s[:, None] * 9 + r.uniform(0, 6)) * u[None])
    f = K.grid(nv, nu); return np.stack([X, Y, Z], -1).reshape(-1, 3), f, np.stack([np.tile(u, nv), np.repeat(s, nu)], 1)
def dirR(az, under=False, pitch=0., roll=0.):
    e = np.array([math.cos(D(az)), math.sin(D(az)), 0]); n = np.array([0, 0, -1. if under else 1.]); R = np.stack([np.cross(e, n), e, n], 1); return R @ Rx(D(pitch)) @ Ry(D(roll))
def build(k, col, arm, tree, near, B0, NB, S, Acc, r):
    from sky import build_horses as BH, horse_mats as HM
    ch = B0['Chest']; sc = ch[2] / 1.29; ys = ch[1] + .10 * sc; zt = BH.crest(tree, ys); zs = zt - .155 * sc; xs = BH.half_width(tree, 1, ys, zs) - .055; sh = np.array([xs, ys, zs]); S['wing'] = dict(sh=sh.tolist(), sc=sc)
    for sd in (1, -1):
        tag = 'L' if sd > 0 else 'R'; mx = np.array([sd, 1, 1.]); w2a = lambda p: (np.asarray(p, float) * sc) * mx + sh * mx; A = Acc()
        NB.append((f'WHum_{tag}', 'Chest', w2a((0, 0, 0)), w2a(E0), (0, 0, 1))); NB.append((f'WFore_{tag}', f'WHum_{tag}', w2a(E0), w2a(W0), (0, 0, 1))); NB.append((f'WHand_{tag}', f'WFore_{tag}', w2a(W0), w2a(T0), (0, 0, 1)))
        for i, (sg, b, ao, af, L, W) in enumerate(FT):
            par = {'T': 'WHum_', 'S': 'WFore_', 'P': 'WHand_'}[sg] + tag; e = pol(1, ao); NB.append((f'WF{i:02d}_{tag}', par, w2a(b), w2a(b + e * L * .5), (0, 0, 1))); NB.append((f'WT{i:02d}_{tag}', f'WF{i:02d}_{tag}', w2a(b + e * L * .5), w2a(b + e * L), (0, 0, 1)))
        def put(vfu, R, p, w, **at_):
            v, f, uv = vfu; v = v @ R.T + p; v = w2a(v); f = f if sd > 0 else [q[::-1] for q in f]; A.add(v, f, w, uv=uv, **at_)
        def fw(fi, armw=0.):
            i = int(min(fi, NF - 1.001)); g = float(np.clip(fi - i, 0, 1)); w = {f'WF{i:02d}_{tag}': (1 - g) * (1 - armw), f'WF{min(i + 1, NF - 1):02d}_{tag}': g * (1 - armw)}
            if armw: sg = FT[int(round(min(fi, NF - 1)))][0]; b = {'T': 'WHum_', 'S': 'WFore_', 'P': 'WHand_'}[sg] + tag; w[b] = armw
            return w
        # arm: muscle and skin under the coverts
        X = np.linspace(-.14, 1.88, 26); rings = []; ws = []; na = 14
        for x in X:
            a, b, th = sec(x); q = np.linspace(0, K.TAU, na, endpoint=False); cy, cz = -np.cos(q), np.sin(q); y = (a + b) / 2 + cy * (b - a) / 2; z = cz * th / 2 * np.where(cz > 0, 1.12 - .25 * cy, .8); rings.append(np.stack([np.full(na, x), y, z], 1)); h = float(ss(.50, .76, x)); g = float(ss(1.30, 1.48, x)); wb = float(ss(.10, -.10, x)); w = {f'WHum_{tag}': (1 - h) * (1 - wb * .6), 'Chest': wb * .6, f'WFore_{tag}': h * (1 - g), f'WHand_{tag}': g}; ws += [w] * na
        v, f = K.loft(rings, True, True); A.add(w2a(v), f if sd < 0 else [q[::-1] for q in f], ws, uv=np.stack([np.zeros(len(v)), np.full(len(v), .2)], 1), fk=.5, fd=0., fs=1., fl=.3)
        # flight feathers
        for i, (sg, b, ao, af, L, W) in enumerate(FT):
            pr = sg == 'P'; nv = 26; vfu = feather(L, W * 1.12, 9, nv, r, prim=pr and i > NF - 8, camber=.16, droop=.035, rag=1.3); s = vfu[2][:, 1]; g = ss(.34, .66, s); w = [{f'WF{i:02d}_{tag}': 1 - x, f'WT{i:02d}_{tag}': x} for x in g]; put(vfu, dirR(ao, roll=-2.5), b + [0, 0, -.0034 * (i - NF / 2)], w, fk=r.random(), fd=1., fs=1., fl=L)
        # coverts, upper then under side: count, length factor, width, distance towards the leading edge, arm weight
        rows = [(NF, .44, .135, .030, 0., 1), (46, .275, .092, .075, .05, 1), (56, .175, .068, .125, .25, 1), (60, .135, .058, .165, .45, 1), (60, .115, .052, .205, .65, 1), (56, .10, .048, .25, .85, 1), (46, .09, .044, .30, 1., 1), (NF, .36, .125, .025, 0., 0), (44, .22, .085, .075, .1, 0), (50, .14, .062, .13, .4, 0), (50, .11, .052, .185, .7, 0), (44, .10, .048, .24, .9, 0)]
        for ri, (n, lf, W, off, aw, up) in enumerate(rows):
            for j in range(n):
                fi = np.clip((j + (.5 if ri % 2 else .15) + r.uniform(-.18, .18)) / n * (NF - .3), 0, NF - 1.02); b = at(fi, BASE); ao = at(fi, AO); L = lf * (at(fi, LEN) if ri in (0, 7) else 1.) * r.uniform(.9, 1.12); taper = float(np.interp(fi, [0, 18, NF], [1., 1., .62])); a, bb, th = sec(b[0]); p = b + [0, -off * float(np.interp(fi, [0, 6, 17, NF], [1.25, 1.35, 1., .34])), 0]; p[1] = max(p[1], a + .012); lead = ss(NF - 9, NF - 1, fi)
                az = ao + (-12 * lead if ri > 1 else 0); az = az + r.uniform(-3, 3); z = surf(p[0], p[1]) * (1 if up else -.75) + (.004 if up else -.004); z = z if off > .04 else (.012 if up else -.012) - .0022 * (fi - NF / 2) * (1 if up else .4); nu, nv = (7, 13) if ri in (0, 7) else (5, 8) if L > .16 else (5, 6)
                vfu = feather(L * taper, W * r.uniform(.92, 1.1) * taper, nu, nv, r, camber=.32, droop=.05 if ri in (0, 7) else .10, rag=.8 if ri in (0, 7) else 0); put(vfu, dirR(az, not up, pitch=4.5 if ri not in (0, 7) else 1.5, roll=r.uniform(-4, 4)), np.array([p[0], p[1], z]), fw(fi, aw), fk=r.random(), fd=.35 if ri in (0, 7) else .12, fs=float(up), fl=L)
        for j in range(150):   # skin coverts: lie under the rows when open, dress the bare forearm when the wing is closed
            x = r.uniform(.12, 1.38); a, b, th = sec(x); y = r.uniform(a + .02, b - .015); h = float(ss(.50, .76, x)); g = float(ss(1.30, 1.48, x)); az = 28 + (153 - 28) * float(ss(.52, .70, x)) + r.uniform(-8, 8); az = az + (6 - az) * g; vfu = feather(.135 * r.uniform(.85, 1.15), .066, 5, 6, r, camber=.3, droop=.08, rag=0); put(vfu, dirR(az, pitch=3), np.array([x, y, surf(x, y) - .003]), {f'WHum_{tag}': 1 - h, f'WFore_{tag}': h * (1 - g), f'WHand_{tag}': h * g}, fk=r.random(), fd=.12, fs=1., fl=.13)
        for j in range(4): vfu = feather(.30 - .045 * j, .065, 5, 10, r, prim=True, rag=0); put(vfu, dirR(8 - 5 * j, pitch=3), W0 + [.02 + .02 * j, -.075, .034 + .004 * j], {f'WHand_{tag}': 1.}, fk=r.random(), fd=.6, fs=1., fl=.3)
        # scapulars: small feathers that grow out of the coat round the wing root
        nn = 150
        for j in range(nn):
            a = r.uniform(0, K.TAU); q = math.sqrt(r.random()); y = sh[1] + (.02 + .30 * q * math.cos(a)) * sc; z = sh[2] + (.015 + .185 * q * math.sin(a)) * sc; h = tree.ray_cast(K.Vector((sd * 1.2, y, z)), K.Vector((-sd, 0, 0)), 1.2)
            if h[0] is None: continue
            p = np.array(h[0]); n = np.array(h[1]); n = n if n @ [sd, 0, .2] > 0 else -n; dr = nz(np.array([0, 1., -.28 - .3 * math.sin(a) * q])); dr = nz(dr - n * (dr @ n)); R = np.stack([np.cross(dr, n), dr, n], 1) @ Rx(D(7 + 6 * (1 - q))); L = (.10 + .10 * (1 - q)) * sc * r.uniform(.85, 1.15); v, f, uv = feather(L, .062 * sc * (1.1 - .3 * q), 5, 7, r, camber=.3, droop=.08, rag=0); w = BH.mixw(near(p), {f'WHum_{tag}': 1.}, .42 * (1 - q)**.7); A.add(v @ R.T + p + n * (.004 + .012 * (1 - q)), f, w, uv=uv, fk=r.random(), fd=.08, fs=1., fl=L)
        if sd > 0: S['wing']['fold'] = fit_fold(tree, sh, sc)
        A.build(f'SKY_{k}_wing_{tag}', [HM.feather(k)], col, arm, smooth=180)
def fit_fold(tree, sh, sc):
    """Finds roll, yaw, pitch and outward shift that lay the closed wing on this horse's flank."""
    Y, Z = np.linspace(-.7, 1.6, 47), np.linspace(.7, 1.9, 25); hw = np.zeros((47, 25))
    for i, y in enumerate(Y):
        for j, z in enumerate(Z): h = tree.ray_cast(K.Vector((1.2, y, z)), K.Vector((-1, 0, 0)), 1.2); hw[i, j] = max(h[0].x, 0) if h[0] is not None else 0
    P0 = {k: np.array([v]) for k, v in REST.items()}; best = None
    for roll in range(48, 82, 6):
        for yaw in range(-9, 16, 4):
            for pitch in (-2, 2, 6, 10):
                M_ = {k[:-2]: v[0] for k, v in deltas(P0, 1, (roll, yaw, pitch)).items()}; e = M_['WHum'] @ E0; w = e + M_['WFore'] @ (W0 - E0); pts = [np.zeros(3) + (e * u) for u in (.3, .6, 1)] + [e + (w - e) * u for u in (.3, .6, 1)]
                for i, (sg, b, ao, af, L, W) in enumerate(FT):
                    o0, s_ = {'T': (np.zeros(3), 'WHum'), 'S': (e, 'WFore'), 'P': (w, 'WHand')}[sg]; b0 = {'T': np.zeros(3), 'S': E0, 'P': W0}[sg]; bp = o0 + M_[s_] @ (b - b0); d = M_[f'WF{i:02d}'] @ pol(1, ao); pts += [bp + d * L * u for u in (.15, .4, .65, .9)]
                p = np.array(pts) * sc + sh; a = np.clip((p[:, 1] + .7) / 2.3 * 46, 0, 45.99); c = np.clip((p[:, 2] - .7) / 1.2 * 24, 0, 23.99); H_ = hw[a.astype(int), c.astype(int)]; k = H_ > .02; need = H_[k] + .035 - p[k, 0]
                for dx in np.arange(0, .22, .02): g = need - dx; cost = (np.maximum(g, 0)**1.0).mean() * 9 + np.maximum(-g, 0).mean() + abs(pitch - 4) * .001; best = min(best or (9,), (cost, roll, yaw, pitch, float(dx)))
    C_ = best; from_ = [float(x) for x in C_]; from lcd import core; core.log('fold fit', [round(x, 3) for x in from_]); return from_[1:]
# ---------------- pose
SCAL = ('open', 'dih', 'sweep', 'twist', 'fdih', 'hdih', 'spread', 'bend', 'puff')
REST = dict(open=0., dih=0., sweep=0., twist=0., fdih=0., hdih=0., spread=1., bend=0., puff=0.)
def deltas(P, side, fold=(FOLD, 0., 5.)):
    """P: dict of (T,) arrays. Returns {bone: (T,3,3)} rotation deltas relative to the chest, in armature axes. dih and bends in degrees; open 0..1."""
    g = {k: np.asarray(P[k], float) for k in SCAL}; o = np.clip(g['open'], -.05, 1.1); n = len(o); r_ = np.pi / 180
    oh, of, oa = ss(0, .8, o) if False else o, np.clip(o * 1.02, 0, 1.1), np.clip(o, 0, 1.1); ff = 1 - ss(0, .72, o); W = Rz(ff * fold[1] * r_) @ Rx(ff * fold[2] * r_) @ Ry(ff * fold[0] * r_ - g['dih'] * r_ * ss(0, .6, o)) @ Rx(g['twist'] * r_ * ss(.2, .8, o)) @ Rz(g['sweep'] * r_)
    az = lambda k, x: (AZ[k][1] + (AZ[k][0] - AZ[k][1]) * x) * r_; Wf = W @ Ry(-g['fdih'] * r_ * ss(.2, .8, o)); Wh = Wf @ Ry(-g['hdih'] * r_ * ss(.3, .9, o)); D_ = {}
    D_['WHum'] = W @ Rz(az('hum', oh) - AZ['hum'][0] * r_); D_['WFore'] = Wf @ Rz(az('fore', of) - AZ['fore'][0] * r_); D_['WHand'] = Wh @ Rz(az('hand', oa) - AZ['hand'][0] * r_); q = [K.m2q(np.broadcast_to(x, (n, 3, 3))) for x in (W, Wf, Wh)]
    for i in range(NF):
        sg = FT[i][0]; u = i / (NF - 1); wx = i - 4.5; a1 = float(ss(-2.5, 2.5, wx)); wy = i - 17.5; a2 = float(ss(-3, 3, wy)); qq = K.slerp(K.slerp(q[0], q[1], np.full(n, a1)), q[2], np.full(n, a2)); Ws = K.q2m(qq); sp = g['spread']; oo = np.clip(o, 0, 1.1)**(1. + .5 * max(0, u - .6)); a_open = AO[i] + (AO[i] - AO[17]) * (sp - 1) * .55 * (i > 17); a = (AF[i] + (a_open - AF[i]) * oo) * r_
        amp = .28 + .72 * ss(.45, 1, u); b = g['bend'] * amp; splay = (1 - oo) * 0 + g['puff'] * math.sin(i * 2.4) * 5; D_[f'WF{i:02d}'] = Ws @ Rz(a) @ Ry(-(b * .30 + splay) * r_) @ Rx((g['bend'] * -.25 * amp) * r_) @ Rz(-AO[i] * r_); D_[f'WT{i:02d}'] = Ws @ Rz(a) @ Ry(-(b * 1.05 + splay) * r_) @ Rx((g['bend'] * -.45 * amp) * r_) @ Rz(-AO[i] * r_)
    if side < 0: X = np.diag([-1., 1, 1]); D_ = {k: X @ np.broadcast_to(v, (n, 3, 3)) @ X for k, v in D_.items()}
    return {k + ('_L' if side > 0 else '_R'): np.broadcast_to(v, (n, 3, 3)) for k, v in D_.items()}
