"""Humpback: 04_environments/deep/whale.blend. WHALE (hero) and WHALE_LO (distance). Faces -Y, 15 m, origin in the middle of the body."""
import bpy, math, numpy as np, time
from lcd import core as C, mat as M, look as L
from deep import kit as K
from mathutils import Vector, Matrix
t0 = time.time(); C.reset(); sin, cos, pi = np.sin, np.cos, np.pi; D2R = K.D2R; LEN = 15.; pc = K.pchip
Y = lambda s: -7.5 + LEN * np.asarray(s, float)
sx = [0, .012, .035, .07, .12, .2, .3, .4, .5, .6, .7, .8, .88, .95, 1.]
Wd = lambda s: pc(s, sx, [.10, .42, .70, .93, 1.14, 1.42, 1.72, 1.80, 1.68, 1.38, .96, .56, .34, .25, .22]); Zt = lambda s: pc(s, sx, [-.02, .12, .24, .36, .50, .78, 1.22, 1.46, 1.44, 1.26, .98, .72, .56, .46, .42]); Zb = lambda s: pc(s, sx, [-.32, -.62, -.90, -1.18, -1.48, -1.84, -2.02, -1.94, -1.68, -1.26, -.72, -.22, .04, .16, .18])
SE, THE, RB = .212, -13., .19   # eye position and ball radius
def body(s, th):
    """Smooth body: s 0..1 nose to tail, th degrees (0 = +X side, 90 top, 180 = -X)."""
    s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float) * D2R); w, zt, zb = Wd(s), Zt(s), Zb(s); hd = 1 - C.smoothstep(.10, .34, s); zm = zb + (zt - zb) * (.40 + .12 * hd); c, q = cos(th), sin(th); p = 1 - .34 * hd * (q > 0) * C.smoothstep(0, .6, q) - .12; x = w * np.sign(c) * np.abs(c)**p; z = np.where(q > 0, zm + (zt - zm) * np.abs(q)**(1 + .15 * hd), zm - (zm - zb) * np.abs(q)); return np.stack([x, Y(s), z], -1)
def mouth(s): return pc(s, [0, .03, .08, .13, .17, .20, .225, .3], [-3, 0, 3, 3, -3, -15, -27, -34])      # th of the lip line
rg = np.random.default_rng(3); TUB = []
for i, s in enumerate(np.linspace(.012, .165, 9)): TUB.append((s, 90, .075, .05))
for r_, a in ((1, 62), (2, 36)):
    for s in np.linspace(.018, .175, 11 - r_): TUB += [(s + rg.normal(0, .002), 90 + g * (90 - a) + rg.normal(0, 1.5), rg.uniform(.065, .11), rg.uniform(.03, .06)) for g in (1, -1)]
for s in np.linspace(.01, .15, 12): TUB += [(s, (mouth(s) - 14 + rg.normal(0, 2)) if g > 0 else 180 - (mouth(s) - 14 + rg.normal(0, 2)), rg.uniform(.05, .08), rg.uniform(.035, .06)) for g in (1, -1)]
for i, s in enumerate(np.linspace(.70, .93, 9)): TUB.append((s, 90, .14 - .008 * i, .06 - .004 * i))
EYEP = {g: body(SE, THE if g > 0 else 180 - THE) for g in (1, -1)}
def side(th): t = (np.asarray(th, float) + 90) % 360 - 90; return np.where(t > 90, 180 - t, t), np.where(t > 90, -1, 1)
def detail(s, th, P):
    """Displacement along the normal, and masks (pleat groove, belly, lip) for colour."""
    a, g = side(th); d = np.zeros(s.shape); m = mouth(s); hd = 1 - C.smoothstep(.205, .235, s)
    up = C.smoothstep(-1, 5, a - m); d -= hd * up * .075 * C.smoothstep(0, .02, s); d -= hd * .07 * np.exp(-((a - m) / 1.7)**2); d += hd * .05 * np.exp(-((a - m + 6) / 5)**2)
    bl = pc(s, [0, .05, .12, .2, .27, .36, .46, .56, 1], [-16, -20, -24, -34, -34, -40, -52, -76, -90]); fz = C.smoothstep(.015, .05, s) * (1 - C.smoothstep(.50, .60, s)); inb = C.smoothstep(2, -5, a - bl) * fz; n = 15; u = (a + 90) / 90 * n; u = u + .10 * sin(s * 40 + a * .1); gr = np.abs(sin(u * pi)); rid = 1 - np.minimum(gr / .42, 1)**.8; d -= inb * .062 * rid; d += inb * .02
    for ts, ta, r, h in TUB:
        near = np.abs(s - ts) < r * 3 / LEN; q = P[near]; c = body(ts, ta); e = np.exp(-(((q - c)**2).sum(-1)) / (r * .75)**2); d[near] += h * e * 1.25
    for gg in (1, -1): c = body(.185, 90 + gg * 9); d += .10 * np.exp(-(((P - c) * (1, .45, 1))**2).sum(-1) / .16**2)
    c = body(.17, 90); d += .09 * np.exp(-(((P - c) * (1.1, 1.6, 1))**2).sum(-1) / .22**2)
    for gg in (1, -1): r = np.linalg.norm(P - EYEP[gg], axis=-1); az = np.arctan2(P[..., 2] - EYEP[gg][2], P[..., 1] - EYEP[gg][1]); wn = C.fbm(P.reshape(-1, 3), 2.6, 3, 12).reshape(s.shape); wr = np.exp(-(r / .52)**2) * C.smoothstep(.2, .34, r) * np.clip(.55 + 1.3 * wn + .35 * sin(az * 2 + .6), 0, 1.2); d += .11 * np.exp(-(r / .52)**2) + .011 * wr * sin(r * 58 * (1 + .12 * sin(az * 2)) + 5 * wn); fc = body(.335, -40 if gg > 0 else 220); d += .16 * np.exp(-(((P - fc) * (1, .7, 1))**2).sum(-1) / .62**2)
    d += .022 * C.fbm(P.reshape(-1, 3), .8, 4, 2).reshape(s.shape) + .006 * C.fbm(P.reshape(-1, 3), 5., 3, 5).reshape(s.shape); fold = C.smoothstep(.2, .3, s) * (1 - C.smoothstep(.6, .8, s)); d += .0028 * fold * sin(s * 420 + 5 * C.fbm(P.reshape(-1, 3), .7, 3).reshape(s.shape)) * C.smoothstep(-60, -10, a); return d, inb * rid, inb, hd * np.exp(-((a - m) / 2.2)**2)
def surf(s, th):
    s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float)); e = 1e-3; P = body(s, th); n = np.cross(body(s, th + .3) - body(s, th - .3), body(np.minimum(s + e, 1), th) - body(np.maximum(s - e, 0), th)); n /= np.linalg.norm(n, axis=-1)[..., None] + 1e-12; ctr = np.stack([0 * s, Y(s), (Zt(s) + Zb(s)) / 2], -1); n = np.where(((P - ctr) * n).sum(-1)[..., None] < 0, -n, n); d, g, b, lp = detail(s, th, P); return P + n * d[..., None], n, g, b, lp
def rgbf(h): return np.array(M.rgb(h)[:3])
SKIN = dict(back=rgbf('#36495c'), dark=rgbf('#1a2636'), flank=rgbf('#52687c'), pale=rgbf('#c9d3d4'), belly=rgbf('#a9b7bd'), lip=rgbf('#6d7f8c'))
def colour(P, up, groove=0., belly=0., lip=0., white=0.):
    n1, n2, n3 = C.fbm(P, .45, 4, 1), C.fbm(P, 1.6, 4, 7), C.fbm(P, 6., 3, 3); c = SKIN['flank'][None] * (1 - C.smoothstep(-.2, .7, up + .4 * n1))[:, None] + SKIN['back'][None] * C.smoothstep(-.2, .7, up + .4 * n1)[:, None]; w = np.clip(np.maximum(C.smoothstep(.1, .55, belly * .75 + .5 * n1 + .22 * n2), C.smoothstep(.3, .65, white + .5 * n2 + .2 * n3)), 0, 1)[:, None]; c = c * (1 - w) + (SKIN['belly'] * .5 + SKIN['pale'] * .5) * w * (1 + .12 * n3[:, None]); sp = C.smoothstep(.46, .6, n3 * .8 + n2 * .5)[:, None]; c = c * (1 - sp * .5) + SKIN['pale'] * sp * .5; c = c * (1 - .78 * np.asarray(groove)[..., None] * np.ones((len(P), 1))) + np.array((.10, .035, .05)) * (.35 * np.asarray(groove)[..., None]); return c * (1 - .5 * np.asarray(lip)[..., None])
skin = M.paint('DEEP_whale', '#ffffff', shade='#5b6f9c', light='#ffffff', stroke=2.6, var=.65, hue=.012, rough=.36, kind='skin', kscale=.12, kbump=1.4, coat=.25, bump=.35, edge=.45, cav=1.1, tint_attr='tint', space='rest', spec=.55)
def scars():
    """Long pale scratches and healed rings painted over the skin colour."""
    nt = skin.node_tree; t = M.T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color'].links[0].from_socket; p = t.attr('rest', True); o = None
    for sc, rot, th in ((.55, (.4, .2, .9), .010), (.8, (1.2, .5, -.6), .012), (1.5, (.2, 1.1, .3), .018)): q = t.stretch(p, (1, .18, 1), rot); v = t.n('ShaderNodeTexVoronoi', {'Vector': t.v('ADD', q, t.scale(t.noise(p, .7, 3, col=True), .5)), 'Scale': sc}, feature='DISTANCE_TO_EDGE').outputs[0]; m = t.m('MULTIPLY', t.rng(v, th, 0.), t.rng(t.noise(p, 1.1 + sc, 3), .54, .66)); o = m if o is None else t.m('MAXIMUM', o, m)
    t.set(b, 'Base Color', t.mix(t.m('MULTIPLY', o, .55), s, (.50, .60, .64, 1)))
scars()
eye_m = bpy.data.materials.new('DEEP_whale_eye'); eye_m.use_nodes = True; nt = eye_m.node_tree; nt.nodes.clear(); t = M.T(nt); p = t.n('ShaderNodeTexCoord').outputs['Object']; q = t.n('ShaderNodeSeparateXYZ', {0: p}); xx, yy, zz = q.outputs; ang = t.m('ARCTAN2', yy, xx); r = t.v('LENGTH', t.n('ShaderNodeCombineXYZ', {0: xx, 1: yy, 2: 0.}).outputs[0]); rp = t.v('LENGTH', t.n('ShaderNodeCombineXYZ', {0: t.m('MULTIPLY', xx, .74), 1: t.m('MULTIPLY', yy, 1.12), 2: 0.}).outputs[0])   # local Z looks out, X along the body
fib = t.noise(t.n('ShaderNodeCombineXYZ', {0: t.m('MULTIPLY', ang, 5.), 1: t.m('MULTIPLY', r, 7.), 2: 0.}).outputs[0], 4.5, 4, .65, .4); iris = t.mix(t.rng(fib, .34, .68), M.rgb('#1d0f0c'), M.rgb('#7c4a22')); iris = t.mix(t.rng(r, .068, .118), M.rgb('#b07a34'), iris); iris = t.mix(t.rng(r, .110, .134), iris, M.rgb('#0c1218')); scl = t.mix(t.rng(t.noise(p, 26, 4), .4, .7), M.rgb('#6d5a50'), M.rgb('#38262a')); c = t.mix(t.rng(r, .130, .142), iris, scl); c = t.mix(t.rng(rp, .064, .056), c, (.002, .003, .005, 1))
b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .22, 'Coat Weight': 1., 'Coat Roughness': .015, 'Coat IOR': 1.5, 'Specular IOR Level': .6, 'Emission Color': iris, 'Emission Strength': t.m('MULTIPLY', t.rng(r, .134, .112), t.m('MULTIPLY', t.rng(rp, .058, .075), .05))}); o = t.n('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], o.inputs[0])
barn = M.paint('DEEP_barnacle', '#8f9a98', shade='#3c4a5a', light='#cfd3c4', stroke=22, rough=.9, kind='rock', kscale=9, bump=.5, tint_attr='tint', space='rest'); wetm = M.paint('DEEP_lidrim', '#5a3436', shade='#1c1218', light='#b07a72', stroke=20, rough=.12, coat=1., space='rest')
def foil(le, te, th, n, m, dz=None):
    s = K.warp(0, 1, n, lambda x: 1 + 1.5 * (x > .9)); a, b = le(s), te(s); u = (1 - np.cos(np.linspace(0, pi, m))) / 2; tk = th(s); up = np.stack([np.concatenate([a * (1 - w) + b * w, (tk * 2.2 * np.sqrt(w + 1e-6) * (1 - w)**.9 + .004)[:, None]], 1) for w in u], 1); dn = up[:, ::-1][:, 1:-1] * np.array((1, 1, -.8)); return np.concatenate([up, dn], 1), s
def build(name, res, col_):
    c = C.coll(name); root = C.empty(name + '_ROOT', (0, 0, 0), c, size=2.); hi = res >= 1
    for n, v, a, b_, ds in (('swim', 0., -1e5, 1e5, 'swim cycles; driven by the frame until you key it'), ('amp', 1., 0., 3., 'strength of the tail beat'), ('flipper', 0., -1., 1., 'raise / lower the flippers'), ('sweep', 0., -1., 1., 'flippers forward / back'), ('drift', 1., 0., 3., 'idle flipper drift'), ('blink', 0., 0., 1., 'both eyelids'), ('blink_auto', 1., 0., 1., 'blinks by itself now and then'), ('wide', 0., 0., 1., 'eye opens wider'), ('look_h', 0., -1., 1., '+ looks forward'), ('look_v', 0., -1., 1., '+ looks up'), ('turn', 0., -1., 1., 'body bends sideways'), ('arch', 0., -1., 1., 'body bends up / down')): K.prop(root, n, v, a, b_, ds)
    K.drv(root, '["swim"]', None, 'frame/24*0.15')
    # --- meshes ---
    ns, nt_ = int(470 * res), int(210 * res) * 2; s = K.warp(0, 1, ns, lambda x: 1 + 2.2 * (x < .2) + 6 * np.exp(-((x - SE) / .035)**2) + 3 * np.exp(-(x / .012)**2)); half = K.warp(-90, 90, nt_ // 2 + 1, lambda a: 1 + .9 * (a < -18) + 3.2 * np.exp(-((a - THE) / 13)**2)); th = np.r_[half, 180 - half[::-1][1:-1]]; S_, T_ = np.meshgrid(s, th, indexing='ij'); P, N, g, b, lp = surf(S_, T_); v, f = K.grid(P, cv=True); nrm = N.reshape(-1, 3); q = f[0]; ctr = v[q].mean(1)
    if hi: keep = np.ones(len(q), bool); [np.logical_and(keep, np.linalg.norm(ctr - eyep(gg)[0], axis=1) > .315, out=keep) for gg in (1, -1)]; f = [q[keep]]
    f += [np.arange(len(th))[::-1][None], (np.arange(len(th)) + (len(s) - 1) * len(th))[None]]; cl = colour(v, nrm[:, 2], g.ravel(), b.ravel(), lp.ravel()); obs = []
    def out(n, v, f, cl, wt, sm=180, mat=skin):
        o = K.raw(f'{name}_{n}', v, f, c, mat, None); C.attr(o.data, 'tint', np.c_[np.clip(cl, 0, 2), np.ones(len(v))], 'FLOAT_COLOR'); C.finish(o, 0, 2, sm, gain=2.2); obs.append((o, wt)); return o
    J = [0., .36, .50, .62, .73, .83, .92, 1.0]; BN = ['head', 'b0', 'b1', 'b2', 'b3', 'b4', 'fluke']
    def wspine(y):
        s = (np.asarray(y) + 7.5) / LEN; w = {}; 
        for i, n in enumerate(BN): a = C.smoothstep(J[i] - .05, J[i] + .05, s) if i else np.ones(len(s)); b_ = C.smoothstep(J[i + 1] - .05, J[i + 1] + .05, s) if i < len(BN) - 1 else np.zeros(len(s)); w[n] = a - b_
        return w
    out('body', v, f, cl, wspine(v[:, 1]))
    # flippers: a third of the body long, knobs along the leading edge
    FL = 5.0; kn = lambda s: .075 * np.maximum(sin((s - .02) * 10.5 * pi), 0)**.7 * C.smoothstep(.1, .2, s) * (1 - .5 * s)
    le = lambda s: np.c_[s * FL, -pc(s, [0, .06, .2, .5, .8, .94, 1], [.80, .70, .50, .42, .24, .08, -.10]) + .62 * s**1.6 * 1.0 - kn(s)]; te = lambda s: np.c_[s * FL, pc(s, [0, .06, .2, .5, .8, .94, 1], [.80, .68, .50, .48, .40, .26, .02]) + .62 * s**1.6]; P_, sf = foil(le, te, lambda s: .21 * (1 - s)**.7 + .22 * np.exp(-s * 11) + .015, int(150 * res), int(26 * res)); FM = {}
    for gg in (1, -1):
        rt = surf(np.array([.335]), np.array([-38. if gg > 0 else 218.]))[0][0]; d = np.array((gg * .74, .52, -.46)); d /= np.linalg.norm(d); zf = np.array((gg * .25, .12, 1.)); xa = d; ya = np.cross(zf, xa) * gg; ya /= np.linalg.norm(ya); za = np.cross(xa, ya); ya = ya if ya[1] > 0 else -ya; za = za if za[2] > 0 else -za; Mx = np.eye(4); Mx[:3, 0], Mx[:3, 1], Mx[:3, 2], Mx[:3, 3] = xa, ya, za, rt - xa * .62; FM[gg] = Mx; bend = P_.copy(); bend[..., 2] -= .22 * (P_[..., 0] / FL)**2 * 1.; v, f = K.grid(K.ap(Mx, bend.reshape(-1, 3)).reshape(P_.shape), cv=True, flip=gg < 0); n = len(f[0]); lx = bend.reshape(-1, 3); f += [np.arange(P_.shape[1])[None][:, ::(1 if gg < 0 else -1)], (np.arange(P_.shape[1]) + (P_.shape[0] - 1) * P_.shape[1])[None][:, ::(-1 if gg < 0 else 1)]]; under = np.repeat((np.arange(P_.shape[1]) > P_.shape[1] // 2)[None], P_.shape[0], 0).ravel(); v = v + .02 * C.fbm(v, 2.2, 3)[:, None] * za; cl = colour(v, np.where(under, -.4, .5), white=.30 + .42 * under + .25 * (lx[:, 1] < -.25)); u = lx[:, 0] / FL; sn = 'LR'[gg < 0]; w = {f'flip1_{sn}': 1 - C.smoothstep(.22, .45, u), f'flip2_{sn}': C.smoothstep(.22, .45, u) - C.smoothstep(.55, .8, u), f'flip3_{sn}': C.smoothstep(.55, .8, u)}; e = 1 - C.smoothstep(.02, .12, u); w = {k_: x * (1 - e) for k_, x in w.items()}; w['head'] = e; out('flipper' + sn, v, f, cl, w)
    # flukes with a notch and ragged trailing edge
    WF = 2.45; le = lambda s: np.c_[s * WF, -.72 + 1.28 * s**1.35 + .02 * sin(s * 22) * s]; te = lambda s: np.c_[s * WF, .42 + .26 * np.exp(-(s / .05)**2) * -1 + .50 * s - .42 * sin(s * pi)**1.3 * .7 + .035 * sin(s * 47) * (1 - s) * s * 3 + .018 * sin(s * 83) * s]; P_, sf = foil(le, te, lambda s: .15 * (1 - s)**.8 + .10 * np.exp(-s * 9) + .012, int(110 * res), int(26 * res))
    for gg in (1, -1): Q = P_ * np.array((gg, 1, 1)); Q = Q + np.array((0, Y(1.) + .02, .30)); Q[..., 2] += .10 * (P_[..., 0] / WF)**2; v, f = K.grid(Q, cv=True, flip=gg < 0); f += [(np.arange(P_.shape[1]) + (P_.shape[0] - 1) * P_.shape[1])[None]]; under = np.repeat((np.arange(P_.shape[1]) > P_.shape[1] // 2)[None], P_.shape[0], 0).ravel(); v = v + .012 * C.fbm(v, 2.5, 3)[:, None] * (0, 0, 1); cl = colour(v, np.where(under, -.4, .8), white=.55 * under); u = np.abs(v[:, 0]) / WF; e = C.smoothstep(.35, .8, u); w = {'fluke': 1 - e, f'ftip_{"LR"[gg < 0]}': e}; out('fluke' + 'LR'[gg < 0], v, f, cl, w)
    # small hooked dorsal fin on its hump
    le = lambda s: np.c_[s * .52, -.62 + .78 * s**.8]; te = lambda s: np.c_[s * .52, .62 - .55 * s**.5 + .22 * s**2]; P_, _ = foil(le, te, lambda s: .10 * (1 - s) + .10 * np.exp(-s * 7) + .01, int(50 * res), int(20 * res)); Q = np.stack([P_[..., 2], P_[..., 1] + Y(.655), P_[..., 0] + Zt(np.array([.655]))[0] - .12], -1); v, f = K.grid(Q, cv=True); f += [(np.arange(P_.shape[1]) + (P_.shape[0] - 1) * P_.shape[1])[None]]; out('dorsal', v, f, colour(v, np.ones(len(v))), wspine(v[:, 1]))
    # barnacles: chin, tubercles, flipper knobs, fluke tips
    if hi:
        V_, N_, W_ = [], [], []; ps, pt = [], []
        for ts, ta, r_, h in TUB[:-9]:
            for _ in range(rg.integers(0, 7)): ps.append(np.clip(ts + rg.normal(0, .0032), .003, 1)); pt.append(ta + rg.normal(0, 2.4))
        for cs, ca, n, ss, sa in ((.02, -40, 34, .008, 9), (.02, 220, 34, .008, 9), (.33, -58, 12, .012, 5), (.12, -30, 18, .012, 5), (.27, 195, 16, .02, 6), (.45, 20, 12, .02, 5), (.6, 140, 10, .02, 6)): ps += list(np.clip(rg.normal(cs, ss, n), .003, .97)); pt += list(rg.normal(ca, sa, n))
        P1, N1, *_ = surf(np.array(ps), np.array(pt)); far_ = np.min([np.linalg.norm(P1 - EYEP[q_], axis=1) for q_ in (1, -1)], 0) > .62; P1, N1 = P1[far_], N1[far_]; 
        for gg in (1, -1):
            fo = next(o for o, _ in obs if o.name.endswith('flipper' + 'LR'[gg < 0])); fv, fn = C.co(fo.data), C.normals(fo.data); lx = (fv - FM[gg][:3, 3]) @ FM[gg][:3, :3]; i = np.where((lx[:, 1] < -.05) & (kn(np.clip(lx[:, 0] / FL, 0, 1)) > .03))[0]; i = rg.choice(i, 60); P1 = np.vstack([P1, fv[i]]); N1 = np.vstack([N1, fn[i]])
        flip_n = 60; parts = []; prof = [(1.15, -.15), (1.02, .1), (.78, .5), (.50, .85), (.40, .86), (.30, .74), (0, .70)]; owner = []
        for i, (p_, n_) in enumerate(zip(P1, N1)): r_ = rg.uniform(.010, .030); v, f = K.lathe(np.array(prof) * (r_, r_ * rg.uniform(.7, 1.1)), 12, False); a = np.arctan2(v[:, 1], v[:, 0]); v[:, :2] *= (1 + .12 * sin(a * 6))[:, None]; parts.append((K.ap(K.look(p_ - n_ * .004, n_ + rg.normal(0, .15, 3)), v), f)); owner += [i] * len(v)
        v, f = K.merge(parts); owner = np.array(owner); nb = len(P1) - 2 * flip_n; w = wspine(v[:, 1]); isb = owner < nb; w = {k_: x * isb for k_, x in w.items()}
        for gg, a, b_ in ((1, nb, nb + flip_n), (-1, nb + flip_n, nb + 2 * flip_n)): sn = 'LR'[gg < 0]; u = ((v - FM[gg][:3, 3]) @ FM[gg][:3, :3])[:, 0] / FL; k_ = (owner >= a) & (owner < b_); w[f'flip1_{sn}'] = (1 - C.smoothstep(.22, .45, u)) * k_; w[f'flip2_{sn}'] = (C.smoothstep(.22, .45, u) - C.smoothstep(.55, .8, u)) * k_; w[f'flip3_{sn}'] = C.smoothstep(.55, .8, u) * k_
        out('barnacles', v, f, np.ones((len(v), 3)) * rg.uniform(.75, 1.15, (len(P1), 1))[owner], w, 60, barn)
    # --- rig ---
    ad = bpy.data.armatures.new(name + '_RIG'); rig = bpy.data.objects.new(name + '_RIG', ad); C.link(rig, c); rig.parent = root; bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = ad.edit_bones; Zc = lambda s: float((Zt(np.array([s])) + Zb(np.array([s])))[0] / 2)
    def bone(n, a, b_, par, zup=(0, 0, 1)): x = eb.new(n); x.head = a; x.tail = b_; x.align_roll(Vector(zup)); x.parent = eb.get(par) if par else None; return x
    bone('core', (0, Y(.40), 0), (0, Y(.40) + 1, 0), None); bone('head', (0, Y(J[1]), Zc(.36)), (0, Y(.0), Zc(.1)), 'core')
    for i in range(1, 7): bone(BN[i], (0, float(Y(J[i])), Zc(J[i])), (0, float(Y(J[i + 1])), Zc(J[i + 1])), BN[i - 1] if i > 1 else 'core')
    for gg in (1, -1):
        sn = 'LR'[gg < 0]; p_ = lambda u: tuple(K.ap(FM[gg], np.array([[u * FL, 0.12, -.22 * u**2]]))[0]); zf = tuple(FM[gg][:3, 2]); bone('flip1_' + sn, p_(.03), p_(.33), 'head', zf); bone('flip2_' + sn, p_(.33), p_(.66), 'flip1_' + sn, zf); bone('flip3_' + sn, p_(.66), p_(1), 'flip2_' + sn, zf); bone('ftip_' + sn, (gg * WF * .5, float(Y(1.)), .32), (gg * WF, float(Y(1.)) + .4, .40), 'fluke')
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones: pb.rotation_mode = 'XYZ'
    R_ = dict(w=(root, 'swim'), a=(root, 'amp')); TP = 6.283185
    def rot(b_, ax, e, **k_): K.drv(rig, f'pose.bones["{b_}"].rotation_euler', ax, e, **{**k_})
    rot('head', 0, f'0.035*a*sin(w*{TP}+0.6)+h*0.25', **R_, h=(root, 'arch')); K.drv(rig, 'pose.bones["core"].location', 2, f'-0.16*a*sin(w*{TP}+0.2)', **R_)
    for i, (n, am, lg) in enumerate((('b0', .03, .3), ('b1', .055, .75), ('b2', .085, 1.25), ('b3', .12, 1.8), ('b4', .16, 2.4), ('fluke', .34, 3.3))): rot(n, 0, f'{am}*a*sin(w*{TP}-{lg})+h*0.10', **R_, h=(root, 'arch')); rot(n, 2, 'u*0.11', u=(root, 'turn'))
    rot('head', 2, 'u*0.16', u=(root, 'turn'))
    for gg, sn in ((1, 'L'), (-1, 'R')):
        for n, k1, k2, lg in (('flip1_', .10, .55, 0), ('flip2_', .07, .22, .7), ('flip3_', .07, .20, 1.4)): rot(n + sn, 0, f'{-gg}*(d*{k1}*sin(w*{TP * .5:.4f}-{lg}{"" if gg > 0 else "+0.5"})+f*{k2})', w=(root, 'swim'), d=(root, 'drift'), f=(root, 'flipper'))
        rot('flip1_' + sn, 2, f'{gg}*(0.45*p+0.05*d*sin(w*{TP * .5:.4f}+1.1))', w=(root, 'swim'), d=(root, 'drift'), p=(root, 'sweep')); rot('ftip_' + sn, 0, f'0.22*a*sin(w*{TP}-4.3)' if gg > 0 else f'0.22*a*sin(w*{TP}-4.3)', **R_)
    for o, w in obs:
        o.parent = rig; md = o.modifiers.new('rig', 'ARMATURE'); md.object = rig; tot = np.sum(list(w.values()), 0)
        for n, x in w.items():
            if x.max() < 1e-3: continue
            vg = o.vertex_groups.new(name=n); q = np.round(x / np.maximum(tot, 1e-6), 2); 
            for val in np.unique(q[q > 0]): vg.add(np.where(q == val)[0].tolist(), float(val), 'REPLACE')
    # --- eyes: ball, lids with blink, wet rim ---
    if hi:
        for gg in (1, -1):
            c0, fr = eyep(gg); sn = 'LR'[gg < 0]; hb = rig.data.bones['head']; BM = np.array(hb.matrix_local) @ np.array(Matrix.Translation((0, hb.length, 0))); iB = np.linalg.inv(BM)
            e = C.empty(f'{name}_EYE_{sn}', (0, 0, 0), c, None, .2); e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = 'head'; Mx = np.eye(4); Mx[:3, 0], Mx[:3, 1], Mx[:3, 2] = fr; Mx[:3, 3] = c0 - fr[2] * (RB * .62); e.matrix_basis = Matrix((iB @ Mx).tolist()); bl = C.empty(f'{name}_BALL_{sn}', (0, 0, 0), c, e, .1); K.drv(bl, 'rotation_euler', 1, f'{-gg}*h*0.38', h=(root, 'look_h')); K.drv(bl, 'rotation_euler', 0, '-v*0.32', v=(root, 'look_v')); o = K.raw(f'{name}_eyeball_{sn}', *K.lathe(np.c_[np.maximum(RB * sin(np.linspace(pi, 0, 44)), 1e-4), RB * cos(np.linspace(pi, 0, 44))], 64, False), c, eye_m, bl); C.finish(o, 0, 2, 180)
            na, nr = 120, 34; al = np.linspace(0, 2 * pi, na, endpoint=False); ca, sa = cos(al), sin(al)
            def lids(op_u, op_l):
                """Rings from the lid margin out to the skin, in eye space (X forward, Y up, Z out)."""
                ex = .178 * np.sign(ca) * np.abs(ca)**.92; ey = np.where(sa > 0, op_u, -op_l) * np.abs(sa)**(1.15) * (1 + .10 * gg * ca) - .012 * gg * ca; Rl = RB * 1.05; rr = np.hypot(ex, ey); ez = np.sqrt(np.maximum(Rl**2 - rr**2, (.05 * Rl)**2)); L_ = []
                in_ = np.stack([ex * .97, ey * .97, ez - .035], -1); edge0 = np.stack([ex, ey, ez - .004], -1); edge1 = np.stack([ex * 1.02, ey * 1.04 + .003 * np.sign(sa), ez + .014], -1); L_ += [in_, edge0, edge1]; ox, oy = .40 * ca, .40 * sa; w0 = K.ap(Mx, np.c_[ox, oy, 0 * ox]); tgt = skinpt(w0, gg); oz = ((tgt - Mx[:3, 3]) @ Mx[:3, :3])
                for i in range(nr - 3):
                    k_ = (i + 1) / (nr - 3); e_ = k_**1.15; X = (1 - e_) * edge1[:, 0] + e_ * oz[:, 0]; Y_ = (1 - e_) * edge1[:, 1] + e_ * oz[:, 1]; rr = np.hypot(X, Y_); sp = np.sqrt(np.maximum((Rl + .03)**2 - np.minimum(rr, Rl)**2, 0.)); b_ = C.smoothstep(0., .9, k_); w1 = skinpt(K.ap(Mx, np.c_[X, Y_, 0 * X]), gg); zs = ((w1 - Mx[:3, 3]) @ Mx[:3, :3])[:, 2]; Z_ = np.maximum(sp, zs - .03) * (1 - b_) + zs * b_; fold = -.020 * np.exp(-((k_ - .22) / .045)**2) * (sa > -.2) - .012 * np.exp(-((k_ - .42) / .05)**2) - .010 * np.exp(-((k_ - .20) / .05)**2) * (sa <= -.2) + .007 * sin(al * 9 + k_ * 14) * np.exp(-((k_ - .5) / .25)**2); L_.append(np.stack([X, Y_, Z_ + fold * (1 - b_**6)], -1))
                A_ = np.stack(L_, 0); k3 = np.linspace(0, 1, nr)[:, None]; A_[..., 2] += .006 * C.smoothstep(.6, .85, k3) - .03 * C.smoothstep(.93, 1., k3); return A_
            base = lids(.088, .070); v, f = K.grid(base, cv=True); wv = K.ap(Mx, v); o = K.raw(f'{name}_lids_{sn}', v, f, c, [skin, wetm], e); mi = np.zeros(len(f[0]), np.int32); mi[:na * 2] = 1 
            nn = np.cross(v[f[0][na * 20, 1]] - v[f[0][na * 20, 0]], v[f[0][na * 20, 2]] - v[f[0][na * 20, 0]]); 
            if nn[2] < 0: o.data.flip_normals()
            o.data.polygons.foreach_set('material_index', mi); cl = colour(wv, np.full(len(v), .1)) * np.interp(np.repeat(np.arange(nr), na), [0, 3, 8, 16, nr], [.35, .45, .8, 1.0, 1.0])[:, None]; C.attr(o.data, 'tint', np.c_[cl, np.ones(len(v))], 'FLOAT_COLOR'); C.finish(o, 0, 2, 180, gain=2.2); C.attr(o.data, 'rest', wv, 'FLOAT_VECTOR'); o.shape_key_add(name='Basis')
            for kn_, (a, b_) in (('blink', (-.028, .032)), ('wide', (.112, .086))): sk = o.shape_key_add(name=kn_); sk.data.foreach_set('co', K.grid(lids(a, b_), cv=True)[0].astype(np.float32).ravel()); K.drv(sk, 'value', None, 'min(1,b+u*max(0,1-abs(fmod(w*3.1+0.4,3)-1.5)*28))' if kn_ == 'blink' else 'u', **(dict(b=(root, 'blink'), u=(root, 'blink_auto'), w=(root, 'swim')) if kn_ == 'blink' else dict(u=(root, 'wide'))))
            C.empty(f'MARK_{name}_eye_{sn}', (0, 0, RB), c, e, .3)
    C.log(name, 'tris', K.tris(c)); return root
def skinpt(p, gg):
    """Drop points on the detailed skin next to the eye (search in s, th)."""
    s = (p[:, 1] + 7.5) / LEN; th = np.full(len(p), float(THE)); 
    for _ in range(12): z = body(s, th)[:, 2]; z2 = body(s, th + .5)[:, 2]; th = np.clip(th + (p[:, 2] - z) / np.maximum((z2 - z) / .5, 1e-3), -80, 60)
    return surf(s, th if gg > 0 else 180 - th)[0]
def eyep(gg):
    p, n, *_ = surf(np.array([SE]), np.array([THE if gg > 0 else 180. - THE])); n = n[0] + np.array((0, -.12, .06)); n /= np.linalg.norm(n); y = np.array((0, 0, 1.)) - n * n[2]; y /= np.linalg.norm(y); x = np.cross(y, n); return p[0], (x, y, n)
build('WHALE', 1., None); build('WHALE_LO', .34, None); K.nolight(); C.log(round(time.time() - t0, 1), 's'); C.save('04_environments/deep/whale.blend')
