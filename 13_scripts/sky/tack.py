"""Harness fitted on the rest body by ray casting, skinned with the coat's own weights so it never floats."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
from lcd import core as C
from sky import kit as K, horse_mats as HM
from sky.kit import nz
def strap(p, nrm, w=.03, th=.007, closed=False, puff=0.):
    """Flat band along points p with outward normals nrm; puff rounds it into padding. Profile has 8 points."""
    p = np.asarray(p, float); n = nz(nrm); t = nz(np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else nz(np.gradient(p, axis=0)); s = nz(np.cross(t, n)); a = w / 2; h = th + puff
    pr = np.array([(-a, 0), (-a, th * .7), (-a * .8, h * .92), (0, h), (a * .8, h * .92), (a, th * .7), (a, 0), (0, -.002)]); v = p[:, None] + s[:, None] * pr[None, :, :1] + n[:, None] * pr[None, :, 1:]; return v.reshape(-1, 3), K.grid(len(p), 8, closed, True) + ([] if closed else [list(range(8))[::-1], [(len(p) - 1) * 8 + i for i in range(8)]]), 8
def torus(c, R_, r, nrm, n=20, m=8):
    q = np.linspace(0, K.TAU, n, endpoint=False); f = K.look_R(nrm, (0, .1, 1)); p = np.asarray(c) + (np.cos(q)[:, None] * f[:, 0] + np.sin(q)[:, None] * f[:, 2]) * R_; return K.tube(p, r, m, up=nrm, closed=True)
def bell(c, r=.022):
    pr = [(0, r * 1.75), (r * .22, r * 1.7), (r * .26, r * 1.25), (r * .75, r * .95), (r, r * .35), (r * 1.06, .02 * r), (r * 1.06, -.12 * r), (r * .98, -.2 * r), (r * .8, -.72 * r), (r * .35, -r * 1.02), (0, -r * 1.05)]; return K.xf(K.lathe(pr, 14), np.asarray(c) - [0, 0, r * 1.7])
def anchor(name, arm, bone, p, col):
    o = bpy.data.objects.new(name, None); o.empty_display_size = .04; col.objects.link(o); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone; b = arm.data.bones[bone]; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); o.location = p; return o
def build(k, col, arm, tree, near, B0, S, Acc, r):
    t = HM.tack(); A = Acc(); PAD, BR, LE, DK = 0, 1, 2, 3; N1, H, ch = B0['Neck1'], B0['Head'], B0['Chest']; sc = ch[2] / 1.29
    def put(vf, w, mat): A.add(vf[0], vf[1], w, mat=mat)
    def band(p, n, w, mat, th=.007, closed=False, puff=0.): v, f, m = strap(p, n, w, th, closed, puff); ws = [near(q) for q in p]; put((v, f), [x for x in ws for _ in range(m)], mat)
    # collar
    top = np.array([0, ch[1] - .20 * sc, 0]); top[2] = [h for h in [tree.ray_cast(Vector((0, top[1], 3)), Vector((0, 0, -1)), 3)]][0][0].z; bot = np.array([0, N1[1] - .20 * sc, N1[2] - .20 * sc]); c = (top + bot) / 2; d = nz(top - bot); nr = np.array([0, -d[2], d[1]]); p, o = K.ring(tree, c, nr, (0, d[1], d[2]), 56, .0, 6, .62); rr = .044 * sc * (1 + .25 * np.cos(np.linspace(0, K.TAU, 56, endpoint=False) - math.pi)**2)
    ws = [near(q) for q in p]; v, f = K.tube(p + o * rr[:, None] * .72, rr, 12, up=nr, closed=True, flat=1.); put((v, f), [x for x in ws for _ in range(12)], PAD); q = p + o * rr[:, None] * 1.55 + nr * .012; v, f = K.tube(q, .0135 * sc, 8, up=nr, closed=True); put((v, f), [x for x in ws for _ in range(8)], BR)
    for off in (-.028, .034): v, f = K.tube(p + o * (rr[:, None] * 1.42) + nr * off * sc, .0055, 6, up=nr, closed=True); put((v, f), [x for x in ws for _ in range(6)], LE)
    for sd in (3, 53): x = q[sd]; e = nz(o[sd] + [0, 0, .5]); pp = [x - e * .02, x + e * .05, x + e * .10]; put(K.tube(pp, [.012, .010, .006], 8), ws[sd], BR); put(K.xf(K.sphere(.017, 12, 8), x + e * .115), ws[sd], BR)
    ringI = [int(i) for i in (9, 47)]; pts = {}
    for sd, i in ((1, 9), (-1, 47)):
        if q[i][0] * sd < 0: i = 56 - i
        x = q[i] + o[i] * .024; put(torus(x, .02, .0045, (0, 1, .2)), ws[i], BR); pts['RT', sd] = x
    for i in range(20, 37, 2): put(bell(q[i] + o[i] * .006, .019 * sc if i % 4 else .024 * sc), ws[i], BR)
    # girth and breast strap
    gy = ch[1] + .36 * sc; gp, gn = K.ring(tree, (0, gy, ch[2] - .02), (0, 1, .06), (0, 0, 1), 60, .002, 4, .6); band(gp, gn, .07 * sc, LE, .008, True, .003); band(gp + gn * .009, gn, .026 * sc, DK, .006, True)
    sid = {}
    for sd in (1, -1):
        cz = ch[2] - .12 * sc; gi = int(np.argmin(np.where(gp[:, 0] * sd > 0, abs(gp[:, 2] - cz), 9))); ci = int(np.argmin(np.where(q[:, 0] * sd > .05, abs(q[:, 2] - cz - .02), 9))); a, b = q[ci] + o[ci] * .004, gp[gi] + gn[gi] * .014; P = []; N = []
        for u in np.linspace(0, 1, 14):
            x = a + (b - a) * u; h = tree.ray_cast(Vector((sd * 1., x[1], x[2])), Vector((-sd, 0, 0)), 1.); hx = abs(h[0].x) if h[0] is not None else 0; x = np.array([sd * max(hx + .008, abs(x[0]) * (1 if u in (0, 1) else .0)), x[1], x[2] - .02 * math.sin(u * 3.14)]); P.append(x); N.append((sd, 0, .1))
        P = np.array(P); P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; band(P, N, .042 * sc, LE, .008, puff=.003); w = near(gp[gi]); x = gp[gi] + gn[gi] * .022; put(torus(x, .03 * sc, .0065, (sd, 0, 0)), w, BR); pts['TR', sd] = x + [0, .02, 0]; put(torus(q[ci] + o[ci] * .012, .022 * sc, .0055, (sd, 0, 0)), ws[ci], BR)
        for j in (3, 5, 7, 9, 11): put(bell(P[j] + [sd * .012, 0, -.012], .0165 * sc), near(P[j]), BR)
    gi = 0; put(torus(gp[0] + [0, 0, .022], .022, .005, (1, 0, 0)), near(gp[0]), BR)
    # bridle
    mz = np.array([0, 0, 0.]); V = np.array(S['eye']); ey = V.mean(0); ax = nz(np.array([0, ey[1] - H[1] - .02, ey[2] - H[2]]) + [0, -.05, -.10]); L = 0; 
    for q_ in np.linspace(.2, .8, 60):
        x = H + ax * q_; h = tree.ray_cast(Vector((.6, x[1], x[2])), Vector((-1, 0, 0)), .6)
        if h[0] is not None: L = q_
    hd = lambda u: H + ax * L * u; up = np.array([0, -ax[2], ax[1]]); up = up if up[1] < 0 else -up; Hd = {'Head': 1.}
    def hband(u, w, mat, tilt=0., **k_):
        n = nz(ax + up * tilt); p, o_ = K.ring(tree, hd(u), n, up, 40, .001, 5, .34); v, f, m = strap(p, o_, w, .006, True, .002); put((v, f), Hd, mat); return p, o_
    np_, no = hband(.72, .024 * sc, LE); cp, co_ = hband(.10, .022 * sc, LE, tilt=.12); bp, bo = hband(.24, .016 * sc, DK, tilt=-.30)
    for sd in (1, -1):
        P = []
        for u, bk in ((.12, .035), (.30, .055), (.48, .045), (.66, .03), (.84, .015)):
            x = hd(u) - up * bk * sc; h = tree.ray_cast(Vector((sd * .5, x[1], x[2])), Vector((-sd, 0, 0)), .5); P.append(np.array(h[0]) + [sd * .004, 0, 0] if h[0] is not None else np.array([sd * .05, x[1], x[2]]))
        p = K.spline(P, 16); v, f, m = strap(p, [(sd, -.1, 0)] * 16, .018 * sc, .006, puff=.002); put((v, f), Hd, LE); x = p[-1] + [sd * .010, 0, 0]; put(torus(x, .028 * sc, .0055, (sd, 0, 0)), Hd, BR); pts['RN', sd] = x + [0, .02, -.005]; i = int(np.argmax(bp[:, 0] * sd)); put(K.xf(K.sphere(.018, 12, 8, (.55, 1, 1)), bp[i] + bo[i] * .008), Hd, BR)
    ob = A.build(f'SKY_{k}_tack', [t['pad'], t['brass'], t['leather'], t['dark']], col, arm, smooth=45)
    for (n, sd), x in pts.items(): anchor(f'{n}_{k}_{"L" if sd > 0 else "R"}', arm, {'RT': 'Neck1', 'TR': 'Spine', 'RN': 'Head'}[n], Vector(x), col)
