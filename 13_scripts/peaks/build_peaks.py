"""Builds 04_environments/peaks/peaks.blend: terrain, river, sea, far ranges, viaduct, tunnel, track, trees, villages, lamps."""
import bpy, math, numpy as np, time
from lcd import core as C, mat as M, look as L
from peaks import kit as K, props as Q, track as TR, ground as G
from peaks.kit import MB, ss, nrm, rotz, Z
t0 = time.time(); C.reset(); K.CTX['haze'] = {}; R = np.random.RandomState(5); TOP = C.coll('PEAKS'); sub = lambda n: C.coll('PEAKS_' + n, TOP); TE, VI, TK, TREE, VIL, PR = (sub(n) for n in ('TERRAIN', 'VIADUCT', 'TRACK', 'TREES', 'VILLAGES', 'PROPS')); lib = lambda n: bpy.data.collections.new('PEAKS_lib_' + n); m = Q.mats(); tri = {}
def note(n, k): tri[n] = tri.get(n, 0) + int(k)
def surf(name, x, y, mat, c=TE, keep=None, sink=None, detail=1.):
    """Terrain sheet on lattice x, y (same shape)."""
    a, b = x.shape; z, sn, _ = G.height(x.ravel(), y.ravel(), detail); z = z - (sink.ravel() if sink is not None else 0); v = np.c_[x.ravel(), y.ravel(), z]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); f = np.stack([i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1], -1).reshape(-1, 4)
    if (v[f[len(f) // 2, 1]] - v[f[len(f) // 2, 0]])[0] * (v[f[len(f) // 2, 3]] - v[f[len(f) // 2, 0]])[1] - (v[f[len(f) // 2, 1]] - v[f[len(f) // 2, 0]])[1] * (v[f[len(f) // 2, 3]] - v[f[len(f) // 2, 0]])[0] < 0: f = f[:, ::-1]
    if keep is not None: f = f[keep.ravel()[f].any(1)]; u, q = np.unique(f, return_inverse=True); v, sn, f = v[u], sn[u], q.reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True); me.materials.append(mat); o = bpy.data.objects.new(name, me); C.link(o, c); C.attr(me, 'snow', sn); C.attr(me, 'ec', K.auto_ec(v, f, 2.4)); note('terrain', 2 * len(f)); return o
def axis(a, b, core, d0, d1, grow=1.035):
    out = [core[0]]; d = d0
    while out[-1] < core[1]: out.append(out[-1] + d0)
    d = d0
    while out[-1] < b: d = min(d * grow, d1); out.append(out[-1] + d)
    d = d0; lo = [core[0]]
    while lo[-1] > a: d = min(d * grow, d1); lo.append(lo[-1] - d)
    return np.array(lo[:0:-1] + out)
matM, matN, matF = K.terrain_mat('terrain_mid', .22, .055), K.terrain_mat('terrain_near', 1.0, .22, near_=True), K.terrain_mat('terrain_far', .02, .006)
# ---- strips along the line, fine near the rails
S1 = (152., 604.); D1 = (-44., 60.); half = lambda hi: np.r_[np.arange(0, 3.6, .4), 3.6 + np.cumsum(np.minimum(.45 * 1.09**np.arange(80), 1.7))]; hv = half(60); dl = np.r_[-hv[(hv <= 44)][:0:-1], hv[hv <= 60]]
def strip(name, s, d, branch=False, keep=None): P, T, Lf, U = TR.frame(s, branch); x = P[:, None, 0] + Lf[:, None, 0] * d[None]; y = P[:, None, 1] + Lf[:, None, 1] * d[None]; return surf(name, x, y, matN, keep=keep(x, y) if keep else None)
strip('PEAKS_near_ledge', np.arange(S1[0], S1[1], .8), dl); strip('PEAKS_near_portal', np.r_[np.arange(-34, -.9, 1.1), -.32, -.02, np.arange(.6, 8, .8)], dl[np.abs(dl) < 34])
def inmain(x, y): n = TR.nearest(np.c_[x.ravel(), y.ravel()], 'main', lim=(140, 640)); return ((n[:, 0] > S1[0] + 2) & (n[:, 0] < S1[1] - 2) & (n[:, 1] > D1[0] + 1.5) & (n[:, 1] < D1[1])).reshape(x.shape)
strip('PEAKS_near_branch', TR.JUNCTION + np.arange(20, 330, .9), dl[(dl > -36) & (dl < 42)], True, keep=lambda x, y: ~inmain(x, y))
gx, gy = np.meshgrid(np.arange(12, 146, 1.15), np.arange(-95, 140, 1.15), indexing='ij'); surf('PEAKS_near_gorge', gx, gy, matN)
# ---- mid terrain
ax, ay = axis(-755, 1290, (-50, 570), 2.6, 6.5), axis(-755, 1790, (-130, 280), 2.6, 8.); X, Y = np.meshgrid(ax, ay, indexing='ij'); xy = np.c_[X.ravel(), Y.ravel()]; n = TR.nearest(xy, 'main', lim=(140, 640)); b = TR.nearest(xy, 'branch', lim=(15, 340)); p = TR.nearest(xy, 'main', lim=(-60, 20)); ins = np.maximum.reduce([np.minimum.reduce([n[:, 1] - D1[0], D1[1] - n[:, 1], n[:, 0] - S1[0], S1[1] - n[:, 0]]), np.minimum.reduce([b[:, 1] + 35, 41 - b[:, 1], b[:, 0] - 21, 328 - b[:, 0]]), np.minimum.reduce([33 - np.abs(p[:, 1]), p[:, 0] + 33, 7. - p[:, 0]]), np.minimum.reduce([xy[:, 0] - 13, 144 - xy[:, 0], xy[:, 1] + 94, 138 - xy[:, 1]])]); surf('PEAKS_mid', X, Y, matM, sink=(3.2 * ss(1.5, 8, ins)).reshape(X.shape)); C.log('terrain', round(time.time() - t0, 1), tri)
# ---- far ranges: polar sheet with layered crests, open towards the glow
na, nr = 900, 64; az = np.linspace(-np.pi, np.pi, na); rr = 1150 * (9.5)**(np.linspace(0, 1, nr)); A, RR = np.meshgrid(az, rr, indexing='ij'); fx, fy = 300 + RR * np.cos(A), 300 + RR * np.sin(A); xyf = np.c_[fx.ravel(), fy.ravel()]; wv = 260 * C.fbm(xyf, 1 / 1500, 3, 4); rn = C.fbm(xyf + np.c_[wv, -wv], 1 / 1700, 7, 9, .48, True); big = C.fbm(xyf, 1 / 4200, 2, 12) * .5 + .5; hf = (-60 + (250 + 1500 * ss(1200, 4200, RR.ravel())) * (rn - .22) * (.45 + .75 * big)); gap = np.degrees(A.ravel()); vg = np.exp(-((gap - 80) / 15.)**2); hf = hf * (1 - .55 * vg); seaw = ss(-52, -34, gap) * ss(47, 33, gap); hf = np.where(RR.ravel() < 8200, hf * (1 - seaw) - 160 * seaw, hf * (1 - .62 * seaw)); edge = np.maximum.reduce([-755 - fx, fx - 1290, -755 - fy, fy - 1790]).ravel(); hf = np.where(edge < 90, np.minimum(hf, -30 - 200 * ss(60, -200, edge)), hf); v = np.c_[xyf, hf]; i, j = np.meshgrid(np.arange(na - 1), np.arange(nr - 1), indexing='ij'); f = np.stack([i * nr + j, i * nr + j + 1, (i + 1) * nr + j + 1, (i + 1) * nr + j], -1).reshape(-1, 4)
mb = MB(1); mb.raw(v, f, matF, 'auto', None, None, True); far = mb.out('PEAKS_far', TE); gr = np.gradient(hf.reshape(na, nr), axis=1) / np.gradient(RR, axis=1); C.attr(far.data, 'snow', ss(.95, .45, np.abs(gr).ravel() + .25 * C.fbm(xyf, 1 / 300, 3))); note('terrain', 2 * len(f))
# ---- river ice and sea
V = G.data()['river']; V = V[(V[:, 0] < 760)]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, :2], axis=0), axis=1))]; q = np.arange(0, d[-1], 3.); V = np.stack([np.interp(q, d, V[:, i]) for i in range(4)], 1); t = nrm(np.gradient(V[:, :2], axis=0)); hw = np.clip(V[:, 3] * .36, 7.5, 16) + 4; u = np.linspace(-1, 1, 15); P = np.stack([V[:, None, 0] - t[:, None, 1] * u * hw[:, None], V[:, None, 1] + t[:, None, 0] * u * hw[:, None], np.repeat(V[:, None, 2] - .55, 15, 1)], -1); mb = MB(2); mb.grid(P, K.ice_mat('river_ice', snow=.35, sc=.13), ec=.5); o = mb.out('PEAKS_river', TE); C.attr(o.data, 'snow', np.tile(np.abs(u)**3 * .9, len(V)))
def water(n):
    x = bpy.data.materials.new(n); x.use_nodes = True; x.node_tree.nodes.clear(); t = M.T(x.node_tree); p = t.n('ShaderNodeNewGeometry').outputs[0]; nz = t.noise(t.stretch(p, (1, .35, 1), (0, 0, .5)), .09, 6, .6); fl = t.n('ShaderNodeTexVoronoi', {'Vector': t.v('ADD', p, t.scale(t.noise(p, .03, 4, col=True), 26.)), 'Scale': .035}, feature='DISTANCE_TO_EDGE').outputs[0]; zone = t.rng(t.m('ADD', t.n('ShaderNodeSeparateXYZ', {0: p}).outputs[0], t.m('MULTIPLY', t.noise(p, .006, 4), 420.)), 1330., 1180.); f = t.m('MULTIPLY', t.rng(fl, .06, .10), zone); b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(f, M.rgb('#0e2444'), t.mix(t.noise(p, .05, 4), M.rgb('#8ea9d2'), M.rgb('#e3ebf6'))), 'Roughness': t.fmix(f, .16, .7)}); t.set(b, 'Normal', t.n('ShaderNodeBump', {'Strength': .5, 'Distance': .6, 'Height': t.m('ADD', nz, t.m('MULTIPLY', f, 1.5))}).outputs[0]); o = t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0], o.inputs[0]); return x
mb = MB(3); s_ = G.data()['sea']; mb.raw([(560, -9000, s_), (12000, -9000, s_), (12000, 9000, s_), (560, 9000, s_)], [[0, 1, 2, 3]], K._get('sea', water, {**K.HAZE, 'mamt': 0., 'cool': '#8c86b4', 'warm': '#f0a088', 'top': .97, 'dist': 1900., 'power': .8})); mb.out('PEAKS_sea', TE)
# ---- viaduct
A0, A1 = TR.VIA; NB = 10; bay = (A1 - A0) / NB; pw = 2.7; ra = (bay - pw) / 2; ro = ra + .8; zs = -8.1; HW = 2.45; W3 = lambda s, d, z: TR.at(s, d, z) * 1.; fr = lambda s: TR.frame(np.atleast_1d(s)); mb = MB(4); st, sd = m['stone'], m['stone_d']
def quads(sdz, nfun, mat, **k): q = np.asarray(sdz, float); w = W3(q[..., 0].ravel(), q[..., 1].ravel(), q[..., 2].ravel()).reshape(q.shape); mb.stones(w, nfun, mat, **k)
def rows(a, b, h): n = max(1, round((b - a) / h)); y = np.r_[0, np.cumsum(R.uniform(.85, 1.15, n))]; return a + y / y[-1] * (b - a)
for sg in (-1, 1):
    out = []; zz = rows(zs, -.75, .5)
    for i in range(len(zz) - 1):
        x = np.r_[A0 - 7, np.cumsum(R.uniform(.75, 1.5, 260)) + A0 - 7]; x = np.r_[x[x < A1 + 7], A1 + 7]
        for a, b in zip(x[:-1], x[1:]): out.append([(a, zz[i]), (b, zz[i]), (b, zz[i + 1]), (a, zz[i + 1])])
    q = np.array(out); c = A0 + (np.floor((q[..., 0].mean(1) - A0) / bay).clip(0, NB - 1) + .5) * bay; e = q - np.stack([c, np.full(len(c), zs)], -1)[:, None]; r = np.linalg.norm(e, axis=2); keep = ~(r < ro - .02).all(1); e, r, q, c = e[keep], r[keep], q[keep], c[keep]; inn = r < ro; q = np.where(inn[..., None], np.stack([c, np.full(len(c), zs)], -1)[:, None] + e / np.maximum(r, .01)[..., None] * ro, q); s3 = np.stack([q[..., 0], np.full(q.shape[:2], sg * HW), q[..., 1]], -1); s3 = s3 if sg < 0 else s3[:, ::-1]; quads(s3, fr(q[..., 0].mean(1))[2] * sg, st, c=.04, proud=.07)
    for e0, e1 in ((A0 - 7, A0 + pw / 2), (A1 - pw / 2, A1 + 7)):       # abutments
        out = []; zz = rows(-17, zs, .55)
        for i in range(len(zz) - 1): x = rows(e0, e1, 1.15); out += [[(a, sg * HW, zz[i]), (b, sg * HW, zz[i]), (b, sg * HW, zz[i + 1]), (a, sg * HW, zz[i + 1])] for a, b in zip(x[:-1], x[1:])]
        q = np.array(out); quads(q if sg < 0 else q[:, ::-1], fr(q[..., 0].mean(1))[2] * sg, st, c=.04, proud=.08)
    nv = 25; th = np.linspace(0, np.pi, nv + 1); k_, i_ = np.meshgrid(np.arange(NB), np.arange(nv), indexing='ij'); c = A0 + (k_.ravel() + .5) * bay; a, b = th[i_.ravel()], th[i_.ravel() + 1]; key = np.where(i_.ravel() == nv // 2, .28, 0.); f = lambda an, r_: np.stack([c - np.cos(an) * r_, np.full(len(c), sg * HW), zs + np.sin(an) * r_], -1); q = np.stack([f(a, ra), f(b, ra), f(b, ro + key), f(a, ro + key)], 1); quads(q if sg > 0 else q[:, ::-1], fr(c)[2] * sg, sd, c=.05, proud=.22, tv=.16)
    x = np.arange(A0 - 7, A1 + 7, 1.2); P0, P1 = W3(x, np.full(len(x), sg * (HW + .1)), np.full(len(x), -.57)), W3(x + 1.18, np.full(len(x), sg * (HW + .1)), np.full(len(x), -.57)); mb.beam(P0, P1, .5, .34, sd, ch=.05, tv=.2)
    for inner in (0, 1):
        dd = sg * (HW - .02 - .42 * inner); q = np.stack([np.c_[x, np.full(len(x), dd), np.full(len(x), -.42)], np.c_[x + 1.2, np.full(len(x), dd), np.full(len(x), -.42)], np.c_[x + 1.2, np.full(len(x), dd), np.full(len(x), .32)], np.c_[x, np.full(len(x), dd), np.full(len(x), .32)]], 1); nn = fr(x + .6)[2] * sg * (-1 if inner else 1); quads(q if (sg < 0) != bool(inner) else q[:, ::-1], nn, st, c=.04, proud=.05)
    x2 = np.arange(A0 - 7, A1 + 7, 1.45); mb.beam(W3(x2, np.full(len(x2), sg * (HW - .22)), np.full(len(x2), .40)), W3(x2 + 1.42, np.full(len(x2), sg * (HW - .22)), np.full(len(x2), .40)), .62, .17, sd, ch=.04, tv=.2)
    xs = np.arange(A0 - 7, A1 + 7, .45); K.snow_ridge(mb, W3(xs, np.full(len(xs), sg * (HW - .22)), np.full(len(xs), .47)), .72, .24, m['snow'], var=.6, seed=sg); K.snow_ridge(mb, W3(xs, np.full(len(xs), sg * (HW + .2)), np.full(len(xs), -.42)), .42, .15, m['snow'], var=.9, seed=sg + 9)
    for k in range(NB): a, b = A0 + k * bay + .4, A0 + (k + 1) * bay - .4; K.icicles(mb, W3([a], [sg * (HW + .33)], [-.72])[0], W3([b], [sg * (HW + .33)], [-.72])[0], m['ice'], n=30, l=(.15, 1.3), r=.04); [K.icicles(mb, W3([A0 + (k + .5) * bay - math.cos(q) * ra], [sg * HW], [zs + math.sin(q) * ra])[0], W3([A0 + (k + .5) * bay - math.cos(q + .3) * ra], [sg * HW], [zs + math.sin(q + .3) * ra])[0], m['ice'], n=8, l=(.2, 1.1), r=.04) for q in (.7, 1.1, 1.5, 1.9)]
th = np.linspace(0, np.pi, 24); k_, i_, j_ = [q.ravel() for q in np.meshgrid(np.arange(NB), np.arange(23), np.arange(4), indexing='ij')]; c = A0 + (k_ + .5) * bay; g = lambda i, j: np.stack([c - np.cos(th[i]) * ra, -HW + j * HW / 2, zs + np.sin(th[i]) * ra], -1); q = np.stack([g(i_, j_), g(i_, j_ + 1), g(i_ + 1, j_ + 1), g(i_ + 1, j_)], 1); mid = th[i_] + .068; F = fr(c); quads(q, F[1] * np.cos(mid)[:, None] - Z * np.sin(mid)[:, None], sd, c=.04, proud=.05)
for k in range(1, NB):
    s0 = A0 + k * bay; P0, T, Lf, U = [v[0] for v in fr(s0)]; gz = min(G.height(P0[0:1] + a * T[0] + b * Lf[0], P0[1:2] + a * T[1] + b * Lf[1])[0][0] for a in (-2, 2) for b in (-3, 3)) - 1.2; zz = rows(gz, zs, .6); wd = lambda z: pw / 2 + (zs - z) * .020; dd = lambda z: HW + (zs - z) * .028; mb.push(np.stack([T, Lf, Z], 1), P0)
    for a in range(4):
        out = []; fw, fd = (wd, dd) if a % 2 == 0 else (dd, wd); r = rotz(a * np.pi / 2)
        for i in range(len(zz) - 1): z0, z1 = zz[i], zz[i + 1]; x = rows(-1, 1, 1.15 / fw(z0)); qn = (.36 if (i + a) % 2 else .68) / fw(z0); x = np.r_[-1, -1 + qn, x[(x > -1 + qn * 1.3) & (x < 1 - qn * 1.3)], 1 - qn, 1]; out += [[(p * fw(z0), -fd(z0), z0), (q_ * fw(z0), -fd(z0), z0), (q_ * fw(z1), -fd(z1), z1), (p * fw(z1), -fd(z1), z1)] for p, q_ in zip(x[:-1], x[1:])]
        mb.stones(np.array(out) @ r.T, r @ [0, -1, .02], st, c=.045, proud=.09)
        w_, d_ = fw(zs) + .16, fd(zs) + .16; mb.box(r @ [0, -d_ + .2, zs - .02], (2 * w_, .44, .42) if a % 2 == 0 else (.44, 2 * w_, .42), sd, ch=.05); K.snow_ridge(mb, (np.c_[np.linspace(-w_, w_, 9), np.full(9, -d_ + .16), np.full(9, zs + .18)]) @ r.T, .34, .2, m['snow'], seed=k + a)
        w_, d_ = fw(gz) + .5, fd(gz) + .5; mb.box(r @ [0, -d_ + .5, gz + .9], (2 * w_, 1.1, 2.4) if a % 2 == 0 else (1.1, 2 * w_, 2.4), sd, ch=.12); K.snow_ridge(mb, (np.c_[np.linspace(-w_, w_, 11), np.full(11, -d_ + .35), np.full(11, gz + 2.05)]) @ r.T, 1., .5, m['snow'], seed=k * 3 + a)
    mb.pop()
note('viaduct', mb.tris()); mb.out('PEAKS_viaduct', VI)
# ---- tunnel mouth
mb = MB(6); P0, T, Lf, U = [v[0] for v in fr(0.)]; mb.push(np.stack([T, Lf, Z], 1), P0); wo, sp_, H_ = 2.25, 2.3, 7.6; ri = lambda y, z: np.where(z < sp_, np.abs(y) < wo, np.hypot(y, z - sp_) < wo); ro_ = wo + .75; YB = 12.
yy = rows(-1.6, H_, .5); out = []
for i in range(len(yy) - 1):
    x = rows(-YB / 2, YB / 2, 1.05); q = np.array([[(a, yy[i]), (b, yy[i]), (b, yy[i + 1]), (a, yy[i + 1])] for a, b in zip(x[:-1], x[1:])]); out.append(q)
q = np.concatenate(out); e = q - np.array([0, sp_]); up = q[..., 1] > sp_; r_ = np.hypot(e[..., 0], e[..., 1]); inn = np.where(up, r_ < ro_, np.abs(q[..., 0]) < ro_); keep = ~inn.all(1); q, e, r_, up, inn = q[keep], e[keep], r_[keep], up[keep], inn[keep]; q = np.where(inn[..., None], np.where(up[..., None], np.array([0, sp_]) + e / np.maximum(r_, .01)[..., None] * ro_, np.stack([np.sign(q[..., 0]) * ro_, q[..., 1]], -1)), q); mb.stones(np.stack([np.full(q.shape[:2], .35), q[..., 0], q[..., 1]], -1), (1, 0, 0), st, c=.045, proud=.09)
nv = 19; th = np.linspace(0, np.pi, nv + 1); pr = np.r_[[(wo, z) for z in np.linspace(-1.6, sp_, 8)][:-1], [(np.cos(a) * wo, sp_ + np.sin(a) * wo) for a in th], [(-wo, z) for z in np.linspace(sp_, -1.6, 8)][1:]]; po = np.r_[[(ro_, z) for z in np.linspace(-1.6, sp_, 8)][:-1], [(np.cos(a) * (ro_ + (.25 if abs(a - np.pi / 2) < .1 else 0)), sp_ + np.sin(a) * (ro_ + (.25 if abs(a - np.pi / 2) < .1 else 0))) for a in th], [(-ro_, z) for z in np.linspace(sp_, -1.6, 8)][1:]]; X_ = lambda p, x: np.c_[np.full(len(p), x), p]
mb.stones(np.stack([X_(pr[:-1], .35), X_(po[:-1], .35), X_(po[1:], .35), X_(pr[1:], .35)], 1), (1, 0, 0), sd, c=.05, proud=.26, tv=.15)
for k in range(9): x0, x1 = .4 - k * .9, .4 - (k + 1) * .9; cn = (pr[:-1] + pr[1:]) / 2 - [0, 1.5]; mb.stones(np.stack([X_(pr[:-1], x1), X_(pr[:-1], x0), X_(pr[1:], x0), X_(pr[1:], x1)], 1), X_(-nrm(cn), 0), sd, c=.04, proud=.05)
xx = np.linspace(-7.6, -70, 9); mb.grid(np.stack([X_(pr, x) for x in xx]), K.paint('soot', base='#1a1a24', shade='#08080e', light='#33323c', stroke=1.2, rough=.95), flip=True, ec=.5); mb.boxes(np.c_[np.full(11, .45), np.linspace(-YB / 2, YB / 2, 11), np.full(11, H_ + .15)], (.9, 1.22, .42), sd, ch=.06, tv=.15); mb.boxes(np.c_[np.full(11, .45), np.linspace(-YB / 2, YB / 2, 11), np.full(11, H_ - .55)], (.6, 1.22, .2), sd, ch=.04, tv=.15); K.snow_pad(mb, (-1.2, -YB / 2 - .3, H_ + .3), (1, 0, 0), (0, 1, 0), 2.2, YB + .6, .55, m['snow'], nu=9, nv=26, r=.5); K.icicles(mb, (.86, -YB / 2, H_ - .02), (.86, YB / 2, H_ - .02), m['ice'], n=46, l=(.2, 1.3), r=.04); K.icicles(mb, (.62, -1.5, sp_ + 1.7), (.62, 1.5, sp_ + 1.7), m['ice'], n=12, l=(.1, .5), r=.03)
for sg in (-1, 1):       # wing walls stepping down the slope, buttresses
    mb.boxes([(.55, sg * 4.2, 2.6)], [(.7, 1.1, 8.8)], sd, ch=.08); mb.box((.6, sg * 4.2, 7.15), (.95, 1.35, .3), sd, ch=.05)
    q = []; 
    for i in range(12):
        z0, z1 = -1.6 + i * .5, -1.1 + i * .5; Lw = 7.6 - i * .55; x = rows(0, Lw, 1.05); q += [[(.3, sg * (6 + a), z0), (.3, sg * (6 + b), z0), (.3, sg * (6 + b), z1), (.3, sg * (6 + a), z1)] for a, b in zip(x[:-1], x[1:])]
    q = np.array(q); mb.stones(q if sg > 0 else q[:, ::-1], (1, 0, 0), st, c=.045, proud=.09); pp = np.linspace((.25, sg * 6., 4.5), (.25, sg * 13.4, -1.2), 14); K.snow_ridge(mb, pp + Z * .1, .9, .4, m['snow'], seed=sg + 4, side=(1, 0, 0))
mb.pop(); note('tunnel', mb.tris()); mb.out('PEAKS_tunnel', VI); C.log('masonry', round(time.time() - t0, 1), tri)
# ---- permanent way
def way(name, s0, s1, branch=False, fine=(), via=False):
    s = np.unique(np.r_[np.arange(s0, s1, .45), *[np.arange(a, b, .16) for a, b in fine]]); d = np.array([-3., -2.7, -2.4, -2.15, -1.9, -1.65, -1.4, -1.15, -.95, -.80, -.70, -.58, -.44, -.3, -.15, 0, .15, .3, .44, .58, .70, .80, .95, 1.15, 1.4, 1.65, 1.9, 2.15, 2.4, 2.7, 3.]); lim = 2.05
    P, T, Lf, U = TR.frame(s, branch); A, B = np.meshgrid(s, d, indexing='ij'); h = G.bank(A.ravel(), B.ravel()).reshape(A.shape); sw = np.cos((A / .62) * 2 * np.pi) * .5 + .5; a = np.abs(B); ins = ss(1.25, .85, a); low = -.165 - .05 * (1 - sw) + .035 * C.fbm(np.c_[A.ravel() * 1.1, B.ravel() * 2.2], 1.2, 4).reshape(A.shape); h = h * (1 - ins) + low * ins; h = h - .06 * np.exp(-((a - .52) / .05)**2); isv = ((A > TR.VIA[0] - 6.5) & (A < TR.VIA[1] + 6.)) if not branch else np.zeros_like(A, bool); h = np.where(isv, np.minimum(h, -.12 + .10 * ss(1.2, 2., a)), h) ; B2 = np.where(isv, np.clip(B, -lim, lim), B); h = h - .18 * (a > 2.95) + .035 * (a < 2.9)
    if branch: x_ = P[:, None, :2] + Lf[:, None, :2] * B2[..., None]; n = TR.nearest(x_.reshape(-1, 2), 'main', lim=(350, 480)); cov = (np.abs(n[:, 1]) < np.abs(B2.ravel())).reshape(A.shape); h = np.where(cov, np.minimum(h, -.30), h)
    mb = MB(9); pt = P[:, None] + Lf[:, None] * B2[..., None] + Z * h[..., None]; mb.grid(pt, matN, flip=True); o = mb.out(name + '_bed', TK); C.attr(o.data, 'snow', np.where(np.abs(B.ravel()) < 1.05, .74 + .3 * C.fbm(np.c_[A.ravel(), B.ravel()], 1.4, 3), 1.)); note('track', mb.tris())
    mb = MB(10); s = np.arange(s0 + .3, s1, .62); P, T, Lf, U = TR.frame(s, branch); n = len(s); w = R.normal(0, .02, n); fin = np.zeros(n, bool)
    for a, b in fine: fin |= (s > a) & (s < b)
    for sel in (fin, ~fin):
        if sel.any(): MB.LOD = int(sel is not fin and not sel[0] == fin[0]) if 0 else (0 if sel is fin else 1); mb.boxes(P[sel] - Z * (.205 + np.abs(w[sel]))[:, None] + Lf[sel] * w[sel][:, None], (.24, 2.05, .15), m['bark'], R=np.stack([T, Lf, U], 2)[sel], ch=.02, tv=.3, tint=(.8, .75, .75))
    MB.LOD = 0; prf = np.array([(-.055, -.14), (-.055, -.125), (-.012, -.108), (-.012, -.045), (-.032, -.035), (-.034, -.006), (-.026, 0), (.026, 0), (.034, -.006), (.032, -.035), (.012, -.045), (.012, -.108), (.055, -.125), (.055, -.14)]); s = np.arange(s0, s1, 1.); P, T, Lf, U = TR.frame(s, branch); rail = K.pm('steel', 'rail', base='#8a7f80', shade='#3a2c2e', light='#f3efe8')
    for sg in (-1, 1): mb.grid(P[:, None] + Lf[:, None] * (sg * .635 + prf[None, :, 0:1]) + Z * prf[None, :, 1:], rail, ec=np.tile([.3, .3, .1, .3, .6, .9, 1, 1, .9, .6, .3, .1, .3, .3], len(s)), smooth=False, flip=True)
    note('track', mb.tris()); mb.out(name + '_rails', TK)
way('PEAKS_main', -60, 700, fine=((205, 300),)); way('PEAKS_branch', TR.JUNCTION + .5, TR.JUNCTION + 420, True)
mb = MB(12); p = TR.at([398.], [-2.6], [-.3])[0]; mb.push(t=p); mb.box((0, 0, .1), (.5, .3, .25), m['iron']); mb.tube([(0, 0, .1), (0, 0, 1.5)], .03, m['iron']); mb.beam((0, 0, .2), (.5, 0, .95), .04, .05, m['iron']); Q.lantern(mb, m, (0, 0, 1.48), 1.); K.snow_pad(mb, (-.12, -.12, 1.84), (1, 0, 0), (0, 1, 0), .24, .24, .1, m['snow'], nu=5, nv=5); mb.pop(); mb.out('PEAKS_switch_stand', TK); C.log('track', round(time.time() - t0, 1), tri)
# ---- villages (24 different houses + church)
CTRA, CTRB = np.array([128., 318.]), np.array([330., -262.]); MB.LOD = 1; smk = []; HS = []
def flat(x, y): z, sn, _ = G.height(np.array([x, x + 4, x - 4, x, x]), np.array([y, y, y, y + 4, y - 4]), 0.); return z[0], z.max() - z.min(), z.min()
def place(ctr, n, spread, seeds, rmin=12.5):
    pts = []; k = 0
    while len(pts) < n and k < 6000:
        k += 1; p = ctr + R.normal(0, 1, 2) * spread; r = G.river(p[None])[0]
        if r[0] < r[2] + 9 or any(np.linalg.norm(p - q[0]) < rmin for q in pts): continue
        z, dz, zm = flat(*p)
        if dz > 4.2 or TR.nearest(p[None], 'main')[0, 1].__abs__() < 14 or TR.nearest(p[None], 'branch')[0, 1].__abs__() < 14: continue
        rv = G.data()['river']; i = ((rv[:, :2] - p)**2).sum(1).argmin(); t = rv[min(i + 3, len(rv) - 1), :2] - rv[max(i - 3, 0), :2]; a = math.atan2(t[1], t[0]) + R.choice([0, math.pi / 2, math.pi, -math.pi / 2]) + R.normal(0, .18); pts.append((p, zm, a))
    for (p, z, a), sd in zip(pts, seeds): o = Q.house(f'PEAKS_house_{sd}', sd, m, VIL, (p[0], p[1], z + .5), a, res=.75, lit=.8, h=None); note('houses', len(o.data.polygons) * 2); HS.append(o); c, s = math.cos(a), math.sin(a); q = o['smoke']; smk.append((p[0] + c * q[0] - s * q[1], p[1] + s * q[0] + c * q[1], z + .5 + q[2]))
    return pts
va = place(CTRA, 15, np.array([34., 62.]), range(1, 16)); vb = place(CTRB, 10, np.array([48., 26.]), range(16, 26))
ch = Q.church('PEAKS_church', 3, m, VIL); z, dz, zm = flat(168, 300); ch.location = (170, 296, zm + .4); ch.rotation_euler[2] = 1.9; note('houses', len(ch.data.polygons) * 2); MB.LOD = 0
hx = lib('coasthouses'); hr = np.random.RandomState(8); hp = [(hr.uniform(585, 860), hr.uniform(-330, -170)) for _ in range(1500)]; hp = [(x, y) for x, y in hp if -93.5 < G.height(np.array([x]), np.array([y]), 0)[0][0] < -72]
for k in range(len(hp) - 1, 0, -1):
    if min(math.hypot(hp[k][0] - q[0], hp[k][1] - q[1]) for q in hp[:k]) < 13: hp.pop(k)
hp = hp[:34]; hz_ = np.array([G.height(np.array([x]), np.array([y]), 0)[0][0] for x, y in hp])
for i, (x, y) in enumerate(hp): C.inst(HS[i % len(HS)], (x, y, hz_[i] + .4), (0, 0, hr.uniform(0, 6.28)), 1., VIL, f'PEAKS_coast_{i}')
def shore(x): q = np.arange(-150, -345, -2.); h_ = G.height(np.full(len(q), float(x)), q, 0)[0]; return float(q[np.argmax(h_ < -94.5)]) if (h_ < -94.5).any() else -330.
mb = MB(14); sy_ = shore(742); beads = np.array([(640 + i * 8., shore(640 + i * 8) + 1.5, -91.) for i in range(28)] + [(742., sy_ - 8 * i, -91.5) for i in range(8)]); v, f = K.ico(1)
for b in beads: mb.raw(b + v * .42, f, m['win'], tint=(4, 3.4, 2.4)); mb.beam(b - Z * 4, b, .15, .15, m['wood'])
lh = np.array([742., sy_ - 68, -97.]); mb.lathe([(4.5, 0), (4.2, 2), (2.2, 3), (1.7, 13), (2.3, 13.3), (2.3, 13.9), (1.2, 14)], m['cream'], n=16, c=lh); mb.lathe([(1., 14), (1.1, 15.8), (.9, 16)], m['win'], n=12, c=lh, tint=(6, 5, 3.4)); mb.lathe([(1.7, 15.9), (1.2, 17), (.05, 18.2)], m['iron'], n=12, c=lh); mb.beam((742, sy_ + 8, -93.5), (742, sy_ - 66, -93.8), 3.2, 1.2, m['stone_d'], ch=.1); mb.out('PEAKS_coast_lights', VIL)
fx = sub('SMOKE'); Q.smoke('PEAKS_chimneys', np.array(smk), Q.plume_mat('chimney', '#c9b9cf', '#5f6aa4'), fx, rise=10., drift=(.8, .3)); C.log('villages', len(va), len(vb), 'coast', len(hp), round(time.time() - t0, 1), tri)
# ---- trees, rocks
ps = lib('pines'); T_ = Q.pine_set(m, ps); note('pines', sum(len(o.data.polygons) for o in T_) * 2); N = 90000; q = np.c_[R.uniform(-520, 980, N), R.uniform(-650, 1350, N)]; keepd = R.uniform(0, 1, N) < np.where(np.hypot(q[:, 0] - 150, q[:, 1] - 60) < 420, 1., .55); q = q[keepd]; z, sn, bd = G.height(q[:, 0], q[:, 1], 0.); zx = G.height(q[:, 0] + 2.5, q[:, 1], 0.)[0]; zy = G.height(q[:, 0], q[:, 1] + 2.5, 0.)[0]; sl = np.hypot(zx - z, zy - z) / 2.5; rv = G.river(q); hh = z - rv[:, 1]; cl = C.fbm(q, 1 / 75., 3, 17) + .35 * C.fbm(q, 1 / 18., 2, 19); dens = ss(-.22, .28, cl) * ss(1.25, .8, sl) * ss(260, 120, hh + 40 * C.fbm(q, 1 / 120., 2, 23)) * ss(1., 6., hh + 8 * cl); ok = (R.uniform(0, 1, len(q)) < dens * .9) & (np.abs(bd) > 7.5) & (z > -88) & (rv[:, 0] > rv[:, 2] + 5)
ma = TR.nearest(q, 'main', lim=(150, 700)); ok &= ~((np.abs(ma[:, 0] - TR.AVAL) < 38) & (ma[:, 1] > 0) & (ma[:, 1] < 150)); ok &= ~((np.abs(ma[:, 1]) < 60) & (R.uniform(0, 1, len(q)) < .35)); pn = TR.nearest(q, 'main', lim=(-40, 5)); ok &= ~((np.abs(pn[:, 1]) < 11) & (pn[:, 0] > -8))
for o in HS + [ch]: ok &= np.hypot(q[:, 0] - o.location.x, q[:, 1] - o.location.y) > 8.5
q, z, hh = q[ok], z[ok], hh[ok]; n = len(q); C.scatter('PEAKS_forest', ps, np.c_[q, z - .1], np.c_[R.normal(0, .03, (n, 2)), R.uniform(0, 6.28, n)], R.uniform(.62, 1.18, n) * (1 - .35 * ss(110, 230, hh)), TREE)
rk = lib('rocks'); [K.rock(f'PEAKS_rock_{i}', 50 + i, K.pm('rock', 'near', ds=.35, stroke=2.2, tint_attr=None), m['snow'], sub=4, sc=(R.uniform(.9, 1.3), R.uniform(.7, 1.), R.uniform(.6, 1.)), c=rk) for i in range(6)]
s = R.uniform(153, 700, 900); d = np.where(R.rand(900) < .65, R.gamma(2., 5., 900) + 5.2, -R.gamma(2., 6., 900) - 6.); P = TR.at(s, d); z, sn, bd = G.height(P[:, 0], P[:, 1]); e = np.abs(G.height(P[:, 0] + 1.2, P[:, 1])[0] - z) + np.abs(G.height(P[:, 0], P[:, 1] + 1.2)[0] - z); ok = (np.abs(bd) > 5.) & ~((np.abs(s - TR.AVAL) < 34) & (d > 0)) & (R.uniform(0, 1, 900) < .25 + .8 * ss(.8, 2., e)); P, z = P[ok], z[ok]; n = len(P); C.scatter('PEAKS_rocks', rk, np.c_[P[:, :2], z + .05], np.c_[R.normal(0, .2, (n, 2)), R.uniform(0, 6.28, n)], np.minimum(R.gamma(2.2, .26, n) + .2, 1.15), TREE); C.log('trees', int((ok).sum()), 'pines', len(q), round(time.time() - t0, 1))
# ---- trackside: lamps, poles with wires, snow fences
lp = Q.lamp_post('PEAKS_lamp', m, None); bpy.context.scene.collection.objects.unlink(lp); po = Q.pole('PEAKS_pole', m, None); bpy.context.scene.collection.objects.unlink(po)
def ground(s, d, br=False): p = TR.at([s], [d], [0.], br)[0]; p[2] = G.height(p[:1], p[1:2])[0][0]; return p
def yaw(s, br=False): t = TR.track_points([s], br)[1][0]; return math.atan2(t[1], t[0])
for i, (s, d, br) in enumerate([(12, -3.1, 0), (160, 4.2, 0), (215, 4.3, 0), (262, 4.2, 0), (318, 4.4, 0), (372, 4.3, 0), (396, 4.6, 0), (440, 4.3, 0), (560, 4.3, 0), (455, -4.6, 1), (510, -4.4, 1), (570, -4.4, 1), (640, -4.4, 1)]):
    p = ground(s, d, bool(br)); a = yaw(s, bool(br)) + (-math.pi / 2 if d > 0 else math.pi / 2); C.inst(lp, p, (0, 0, a), 1., PR, f'PEAKS_lamp_{i}'); L.light('POINT', f'PEAKS_lamplight_{i}', p + rotz(a) @ [.55, 0, 2.55], power=55, col='#ffab55', size=.09, c=PR)
for k in range(5): s = TR.VIA[0] + bay * (1 + 2 * k); p = TR.at([s], [HW - .22], [.5])[0]; C.inst(lp, p - Z * .4, (0, 0, yaw(s) - math.pi / 2), .8, PR, f'PEAKS_vlamp_{k}'); L.light('POINT', f'PEAKS_vlamplight_{k}', p + rotz(yaw(s) - math.pi / 2) @ [.44, 0, 1.65], power=40, col='#ffab55', size=.08, c=PR)
pp = [ground(s, 7.4) for s in np.arange(158, 640, 31.)]; mb = MB(15)
for i, p in enumerate(pp): C.inst(po, p, (R.normal(0, .02), R.normal(0, .02), yaw(158 + i * 31.)), 1., PR, f'PEAKS_pole_{i}')
for i in range(len(pp) - 1):
    for z_, y in ((7.27, -.7), (7.27, .7), (6.67, -.35), (6.67, .35)): a, b = [pp[i + k] + rotz(yaw(158 + (i + k) * 31.)) @ [0, y, z_] for k in (0, 1)]; t = np.linspace(0, 1, 14)[:, None]; w = a + (b - a) * t - Z * (4 * .75 * t * (1 - t)); mb.tube(w, .014, m['iron'], n=4, cap=False); mb.tube(w + Z * .022, .017 * (1 + .5 * np.sin(np.arange(14) * 2.1)), m['snow'], n=4, cap=False)
for a, b, d in ((165, 250, -5.4), (268, 330, -5.6), (408, 452, 5.6)): Q.fence_run(mb, m, [ground(s, d) for s in np.arange(a, b, 2.4)])
for v_ in (va, vb): Q.fence_run(mb, m, [(p[0] + 9 * math.cos(a), p[1] + 9 * math.sin(a), G.height(np.array([p[0] + 9 * math.cos(a)]), np.array([p[1] + 9 * math.sin(a)]))[0][0]) for p, z, a_ in v_[:1] for a in np.linspace(0, 4, 14)], step=2.4)
note('props', mb.tris()); mb.out('PEAKS_wires_fences', PR)
# village glow lights: a few soft pools instead of one lamp per window
for i, o in enumerate(HS[::2]): L.light('POINT', f'PEAKS_villglow_{i}', o.location + __import__('mathutils').Vector((0, 0, 3.2)) + __import__('mathutils').Matrix.Rotation(o.rotation_euler[2], 3, 'Z') @ __import__('mathutils').Vector((0, -o['size'][1] / 2 - 2.6, 0)), power=230, col='#ff9a45', size=.6, c=VIL)
for n_, s, br in (('portal', 0, 0), ('viaduct_mid', 79, 0), ('ledge', 250, 0), ('junction', TR.JUNCTION, 0), ('avalanche', TR.AVAL, 0), ('branch_curve', 470, 1), ('branch_end', 700, 1)): e = C.empty('MARK_' + n_, TR.at([s], branch=bool(br))[0], PR, size=1.); e.rotation_euler[2] = yaw(s, bool(br)) + math.pi / 2
C.empty('MARK_villageA', (*CTRA, -40), PR, size=2); C.empty('MARK_villageB', (*CTRB, -56), PR, size=2); C.empty('MARK_coast_harbour', (742, sy_, -92), PR, size=2)
LI = C.coll('PEAKS_LIGHT'); L.light('SUN', 'PEAKS_rose', (0, 0, 50), rot=(math.radians(83.5), 0, math.radians(90 + 50)), power=3.4, col='#ff8f68', size=2.5, c=LI); L.light('SUN', 'PEAKS_skyfill', (0, 0, 50), rot=(math.radians(48), 0, math.radians(-28)), power=1.05, col='#a3b4f8', size=35, c=LI)
C.log('TOTAL', sum(tri.values()), tri); C.save('04_environments/peaks/peaks.blend'); C.log('done', round(time.time() - t0, 1))
