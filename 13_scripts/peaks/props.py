"""PEAKS props: pines, houses, church, lamps, poles, fences, smoke. Everything returns objects or fills an MB (see kit)."""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from . import kit as K
from .kit import MB, pm, paint, snowm, nrm, rotz, eul, ss, Z
def mats():
    """Shared material set, honours kit.CTX['haze']."""
    return dict(snow=snowm(), rsnow=snowm('roof', stroke=5), stone=pm('stone', ds=.45), stone_d=pm('stone', 'dk', ds=.45, base='#6d6a72', shade='#2b2a3c', light='#a9a5a4'), wood=pm('wood_dark', ds=.25), wood2=pm('wood', 'grey', ds=.25, base='#6e5140', shade='#2a1d22', light='#a98a6c'), wood3=pm('wood', 'red', ds=.25, base='#6b3626', shade='#28141a', light='#a8623e'), trim=pm('wood_pale', ds=.2), plaster=paint('plaster', ds=.15, base='#b9a88c', shade='#5f5560', light='#e8d8b4', stroke=4, kind='paper', kscale=.4, bump=.4), shingle=pm('wood_dark', 'shg', ds=.5, base='#3d3338', shade='#191722', light='#7b6c68'), green=pm('paint_green', ds=.1), blue=pm('paint_blue', ds=.1), ochre=paint('ochre', ds=.1, base='#b07a34', shade='#4b2c22', light='#e2b566', stroke=9), win=K.window_glow(), off=K.dark_glass(), iron=pm('iron', ds=.35), ice=K.icicle_mat(hz='ctx'), bark=paint('bark', ds=.35, base='#4a3630', shade='#1c1520', light='#83685a', stroke=7, kind='wood', kscale=.5, bump=.6), needle=paint('needle', base='#24463f', shade='#0b1a26', light='#5d8a6a', stroke=9, rough=.75, bump=.6, var=.8), rope=pm('leather', 'rope', base='#9a7a50', shade='#3f2c22', light='#d8b987', kind='weave', kscale=.12), brass=pm('brass'), red=pm('paint_red', 'boat', ds=.1, base='#8c3a2a'), cream=pm('paint_cream', ds=.1))
# ------------------------------------------------------------------ pines
def _frond(mb, o, d, side, L_, W, droop, m, n=6, z=.0, tint=1., R=None, snow=None, th=.1, lift=.1):
    """One needle spray: ribbed, saw-edged, hanging at the sides, tip bent by the load. snow: material for the pad on top."""
    t = np.linspace(0, 1, n * 2 + 1); w = W * np.sin(np.pi * np.clip(t * .86 + .12, 0, 1))**.8 * np.where(np.arange(len(t)) % 2 == 0, .58, 1.12) * R.uniform(.85, 1.15, len(t)); w[-1] = .01; zz = L_ * (lift * t - droop * t**1.8); q = o + d * (L_ * t)[:, None] + Z * zz[:, None]; fwd = np.where(np.arange(len(t)) % 2 == 1, .30, 0.) * W; s = np.array([-1., -.5, 0, .5, 1.]); h = np.array([-.62, -.16, .10, -.16, -.62])
    P = q[:, None] + side * (s[None] * w[:, None])[..., None] + Z * (h[None] * w[:, None])[..., None] + d * (np.abs(s)[None]**2 * fwd[:, None])[..., None]; e = np.broadcast_to(np.array([.75, .5, .42, .5, .75]), P.shape[:2]).ravel(); tn = np.ones((P.shape[0] * 5, 3)) * tint * np.linspace(.65, 1.15, len(t)).repeat(5)[:, None]; mb.grid(P, m, ec=e, tint=tn, smooth=False)
    if snow is not None:
        k = np.linspace(.08, .93, n); ws = np.interp(k, t[1::2], w[1::2]) * .78 * R.uniform(.75, 1.1, n); qs = o + d * (L_ * k)[:, None] + Z * (L_ * (lift * k - droop * k**1.8))[:, None]; s = np.array([-1, -.72, -.25, .25, .72, 1.]); hh = np.array([-.10, .55, 1., 1., .55, -.10]); lump = th * R.uniform(.6, 1.35, n) * np.where((np.arange(n) == 0) | (np.arange(n) == n - 1), .25, 1); base = -.50 * np.abs(s)**1.4; mb.grid(qs[:, None] + side * (s[None] * ws[:, None])[..., None] + Z * (base[None] * ws[:, None] + hh[None] * lump[:, None] + .03)[..., None], snow, ec='auto')
def pine(name, seed, m, H=12., Rm=2.3, c=None, snow=1., lean=0., gap=.0, twin=False, dead=False, dens=1.):
    """Snow-laden spruce or pine built from whorls of boughs; every bough is a main spray and two side sprays with its own snow load."""
    mb = MB(seed); R = mb.R; n = 9; zt = np.linspace(-.4, H, n); bend = np.c_[np.cumsum(R.normal(0, .05, n)) + lean * (zt / H)**2 * H * .1, np.cumsum(R.normal(0, .05, n)), zt]; r0 = .055 + H * .013; mb.tube(bend, r0 * (1 - .93 * np.clip(zt / H, 0, 1)) , m['bark'], n=7); ax = lambda z: np.array([np.interp(z, zt, bend[:, i]) for i in range(3)])
    z = H * (.09 + .05 * R.rand()); g = R.uniform(0, 6.28); first = z
    while z < H * .985:
        f = z / H; rad = Rm * (1 - f)**.82 * R.uniform(.82, 1.12); k = max(3, int(round((6.6 - 3 * f) * dens))); g += .7 + R.uniform(-.2, .2)
        for i in range(k):
            if R.rand() < gap + .05: continue
            a = g + i * 6.2832 / k + R.normal(0, .12); d = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-d[1], d[0], 0]); l = max(.22, rad * R.uniform(.78, 1.15)); o = ax(z + R.uniform(-.12, .12)); dr = (.30 + .42 * (1 - f)) * R.uniform(.8, 1.25) * (.7 + .3 * snow); W = .23 * l + .16; tn = R.uniform(.75, 1.25)
            if dead: e = o + d * l * .8 - Z * l * .3; mb.tube([o, (o + e) / 2 + Z * .08 * l, e], [.03, .02, .006], m['bark'], n=4, cap=False); continue
            sn = m['snow'] if R.rand() < .35 + .6 * snow else None; th = (.07 + .055 * l) * snow; _frond(mb, o, d, sd, l, W, dr, m['needle'], n=6 if l > .9 else 4, tint=tn, R=R, snow=sn, th=th, lift=.16 + .3 * f)
            if l > .75:
                for q in (-1, 1): b = q * R.uniform(.5, .8); d2 = d * math.cos(b) + sd * math.sin(b); t = R.uniform(.28, .42); _frond(mb, o + d * l * t + Z * l * ((.16 + .3 * f) * t - dr * t**1.8), d2, np.array([-d2[1], d2[0], 0]), l * R.uniform(.42, .56), W * .62, dr * .9, m['needle'], n=4, tint=tn * .9, R=R, snow=sn if R.rand() < .7 else None, th=th * .8)
        z += (.62 - .34 * f) * (H / 12)**.5 / max(dens, .7)
    if not dead: tp = ax(H); mb.lathe([(.01, -.5), (.10, -.42), (.13, -.25), (.07, -.05), (.03, .12), (.005, .2)], m['snow'], n=7, c=tp)
    if twin: mb.push(rotz(2.1) * 1., (Rm * .55, .2, 0), .62); _sub = pine(None, seed + 90, m, H, Rm, snow=snow, gap=gap); return mb
    # snow well and mound at the foot
    a = np.linspace(0, 6.2832, 13)[:-1]; rr = np.array([.02, .5, 1.1, 1.9]) * (.6 + Rm * .16); P = np.stack([np.stack([r_ * np.cos(a), r_ * np.sin(a), np.full(12, h)], -1) for r_, h in zip(rr, (.16, .24, .10, -.25))]); mb.grid(P, m['snow'], closed=True, flip=True)
    return mb if name is None else mb.out(name, c)
def pine_set(m, c, seed=11):
    """Eight different trees in their own collection, for scattering."""
    S = [(13.5, 2.3, dict()), (10.5, 2.5, dict(snow=1.25)), (15.5, 2.2, dict(gap=.10)), (7.5, 1.9, dict(snow=1.2)), (12., 1.75, dict(lean=.6, gap=.06)), (5., 1.35, dict(snow=1.35, dens=1.1)), (9., 1.9, dict(gap=.22, snow=.7)), (11.5, 2.9, dict(dens=.9, snow=1.1))]
    return [pine(f'PEAKS_pine_{i}', seed + i * 7, m, H, r, c, **k) for i, (H, r, k) in enumerate(S)]
# ------------------------------------------------------------------ houses
def roof(mb, m, x0, x1, half, zr, pitch, over=.55, th=.26, seed=0, y=0., res=.42, ice=True, shingle=True, slip=0., rake=.45):
    """Gable roof with its ridge along local X from x0 to x1 at height zr, centre line y. Deck, shingle courses at the eaves, barge boards, rafter tails, thick snow with soft lips, icicles."""
    cp, sp = math.cos(pitch), math.sin(pitch); S = (half + over) / cp; a, b = x0 - rake, x1 + rake; R = mb.R
    for s in (-1, 1):
        d = np.array([0, s * cp, -sp]); n = np.array([0, s * sp, cp]); o = np.array([(a + b) / 2, y, zr]); rt = np.stack([np.array([1., 0, 0]), d, np.cross([1., 0, 0], d)], 1); mb.boxes([o + d * S / 2 - n * .06], [(b - a, S, .1)], m['shingle'], R=rt[None], ch=.02)
        if shingle:
            nx = max(4, int((b - a) / .26))
            for r_ in range(3): xs = np.linspace(a + .13, b - .13, nx) + (r_ % 2) * .06; q = o + d * (S - .06 - r_ * .24); cs = np.c_[xs, np.full(nx, q[1]), np.full(nx, q[2])] + n * (.015 + .012 * r_); mb.boxes(cs, np.c_[R.uniform(.2, .27, nx), np.full(nx, .3) * R.uniform(.9, 1.1, nx), np.full(nx, .03)], m['shingle'], R=rt[None], ch=.008, tv=.3)
        nr = max(3, int((b - a) / .8)); xs = np.linspace(a + .15, b - .15, nr); q = o + d * (S - .28) - n * .17; mb.boxes(np.c_[xs, np.full(nr, q[1]), np.full(nr, q[2])], (.1, .55, .13), m['wood'], R=rt[None], ch=.015, tv=.15)
        for x_ in (a, b): mb.boxes([[x_, *(o + d * S / 2 - n * .1)[1:]]], [(.07, S + .06, .24)], m['trim'], R=rt[None], ch=.018, tv=.1)
        if ice: e = o + d * (S + .06) - n * .05; K.icicles(mb, (a + .1, e[1], e[2]), (b - .1, e[1], e[2]), m['ice'], n=int((b - a) * 5), l=(.08, .62))
    nu = max(8, int((b - a + .3) / res)); nw = 2 * max(6, int(S / res)) + 1; u = np.linspace(a - .10, b + .10, nu); u = np.r_[u[0], u[0] + .08, u[1:-1], u[-1] - .08, u[-1]]; w = np.linspace(-1, 1, nw); w = np.sign(w) * np.abs(w)**.9 * (S + .16); w = np.r_[w[0], w[0] + .07, w[1:-1], w[-1] - .07, w[-1]]; U, W = np.meshgrid(u, w, indexing='ij'); f = C.fbm(np.c_[U.ravel(), W.ravel()] + seed * 13.7, .55, 4).reshape(U.shape); f2 = C.fbm(np.c_[U.ravel(), W.ravel()] + seed * 3.1, 2.1, 2).reshape(U.shape)
    rr = .22; aw = np.sqrt(W * W + rr * rr) - rr * .55; e = np.minimum(np.minimum(U - u[0], u[-1] - U), np.minimum(W - w[0], w[-1] - W)); hh = th * K.rnd_edge(e + .004, .20) * (1 + .38 * f + .10 * f2) * (1 + .35 * ss(S * .35, S, np.abs(W))); ln = np.sqrt(1 + (cp / sp)**2 * 0 + 0); sgn = np.clip(W / rr, -1, 1); nx_ = np.stack([np.zeros_like(W), sgn * sp, np.sqrt(np.maximum(1 - (sgn * sp)**2, 0))], -1)
    if slip: hh = hh * (1 - slip * ss(.25, .5, C.fbm(np.c_[U.ravel(), W.ravel()] + seed * 5, .35, 3).reshape(U.shape)))
    hz = .14 * ss(S * .7, S + .16, np.abs(W)) * (1 + f); P = np.stack([U, y + np.sign(W) * aw * cp, zr - aw * sp - hz * .6], -1) + nx_ * hh[..., None]; mb.grid(P, m['rsnow'], flip=False)
def window(mb, m, c, u, n, w=.62, h=.85, lit=True, shutters=None, bars=(1, 1), snow=True, tone=1.):
    """Framed window on a wall: c centre, u along the wall, n outward."""
    c, u, n = (np.asarray(a, float) for a in (c, u, n)); R_ = np.stack([u, n, Z], 1)[None]; B = lambda p, s, k, **q: mb.boxes([c + u * p[0] + n * p[1] + Z * p[2]], [s], m[k], R=R_, **q)
    g = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]); v = c + g[:, :1] * u + g[:, 1:] * Z + n * .015; f = [[0, 1, 2, 3]] if np.cross(u, Z) @ n > 0 else [[3, 2, 1, 0]]; mb.raw(v, f, m['win' if lit else 'off'], .5, np.c_[g, np.zeros(4)] + mb.R.uniform(-20, 20, 3), np.full(3, tone)); fw = .09
    for p, s in (((-w / 2 - fw / 2, .04, 0), (fw, .10, h + 2 * fw)), ((w / 2 + fw / 2, .04, 0), (fw, .10, h + 2 * fw)), ((0, .04, h / 2 + fw / 2), (w + .3, .13, fw)), ((0, .07, -h / 2 - fw / 2), (w + .34, .20, fw * .8))): B(p, s, 'trim', ch=.015, tv=.12)
    for i in range(bars[0]): B((w * ((i + 1) / (bars[0] + 1) - .5), .03, 0), (.035, .04, h), 'trim', ch=.006)
    for i in range(bars[1]): B((0, .03, h * ((i + 1) / (bars[1] + 1) - .5)), (w, .04, .035), 'trim', ch=.006)
    if shutters:
        for s in (-1, 1): B((s * (w / 2 + fw + .2), .03, 0), (.36, .05, h + .1), shutters, ch=.012, tv=.15); [B((s * (w / 2 + fw + .2), .065, q * h * .3), (.34, .03, .07), shutters, ch=.008) for q in (-1, 1)]
    if snow: K.snow_pad(mb, c - u * (w / 2 + .16) + n * .0 - Z * (h / 2 + .02), u, n, w + .32, .19, .09, m['snow'], nu=6, nv=4)
def chimney(mb, m, c, w, h, mat='stone', bw=.34, bh=.2, cap=True, pots=0, sn=.16, stones=True):
    """Stone stack: c = centre of its foot, w wide, h high."""
    c = np.asarray(c, float); h2 = w / 2
    for a in range(4): r = rotz(a * math.pi / 2); mb.wall(c + r @ [-h2, -h2, 0], r @ [1., 0, 0], Z, w, h, m[mat], bw=bw, bh=bh, c=.02, proud=.035, jit=.006)
    if cap:
        n = max(2, int(w / .3)); t = c + Z * h
        for a in range(4): r = rotz(a * math.pi / 2); x = np.linspace(-h2 - .02, h2 - .06, n) ; mb.boxes(t + np.stack([r @ [q, -h2 + .02, .05] for q in x]), (w / n * 1.12, .24, .12), m[mat], R=r[None], ch=.02, tv=.2)
        mb.box(t + Z * .0, (w - .3, w - .3, .06), m['iron'])
        for a in range(4): r = rotz(a * math.pi / 2); K.snow_pad(mb, t + r @ [-h2 - .06, -h2 - .1, .10], r @ [1., 0, 0], r @ [0, 1., 0], w + .12, .27, sn, m['snow'], nu=7, nv=5, seed=a)
def house(name, seed, m, c=None, loc=None, rz=0., w=None, l=None, h=None, pitch=None, kind=None, wing=None, base=None, dormers=None, balcony=None, lit=.72, res=.42, sh=None, detail=1.):
    """One alpine house, ridge along local X, front gable at +X end, long front facing -Y. All choices come from the seed unless given. Marks: 'smoke' (chimney top)."""
    mb = MB(seed); R = mb.R; pick = lambda v, o: o[R.randint(len(o))] if v is None else v; w = w or R.uniform(5., 7.6); l = l or R.uniform(6.5, 11.); st = pick(None, [1, 1, 2, 2]); h = h or (2.5 * st + R.uniform(-.1, .35)); base = R.choice([.8, 1.3, 2.3, .6]) if base is None else base; pitch = pitch or math.radians(R.uniform(44, 57)); kind = pick(kind, ['plank', 'log', 'timber', 'plank', 'stone']); sh = pick(sh, ['green', 'blue', 'ochre', None]); wm = m[pick(None, ['wood', 'wood2', 'wood3'])]; wing = (R.rand() < .45) if wing is None else wing; dormers = R.randint(0, 3) if dormers is None else dormers; balcony = (st == 2 and R.rand() < .6) if balcony is None else balcony
    if rz or loc is not None: pass
    zr = h + w / 2 * math.tan(pitch); X, Y = l / 2, w / 2; F = [(np.array([-X, -Y, 0]), np.array([1., 0, 0]), l), (np.array([X, -Y, 0]), np.array([0, 1., 0]), w), (np.array([X, Y, 0]), np.array([-1., 0, 0]), l), (np.array([-X, Y, 0]), np.array([0, -1., 0]), w)]
    for i, (o, u, W) in enumerate(F):
        n = np.cross(u, Z); gab = i % 2 == 1; sb = h if kind == 'stone' else base; mb.wall(o - Z * 1.6 + n * .06, u, Z, W, sb + 1.6, m['stone' if seed % 3 else 'stone_d'], bw=.55, bh=.32, c=.03)
        if kind in ('plank', 'log'):
            bh = .24 if kind == 'log' else .19; zs = np.arange(sb + bh / 2, zr - .25 if gab else h, bh); hw = np.where(zs > h, (zr - zs) / math.tan(pitch), W / 2); mb.boxes(o + u * W / 2 + Z * zs[:, None] + n * (.02 if kind == 'plank' else .0), np.c_[2 * hw + (.24 if kind == 'log' else 0) * (zs < h), np.full(len(zs), .10 if kind == 'plank' else .2), np.full(len(zs), bh * .97)], wm, R=np.stack([u, n, Z], 1)[None], ch=.018 if kind == 'plank' else .07, tv=.22)
        else:
            top = zr - .1 if gab else h; q = np.array([o + Z * sb, o + u * W + Z * sb, o + u * W + Z * h, o + Z * h]); mb.raw(q, [[0, 1, 2, 3]], m['plaster'], .5)
            if gab: mb.raw(np.array([o + Z * h, o + u * W + Z * h, o + u * W / 2 + Z * zr]), [[0, 1, 2]], m['plaster'], .5)
            zs = [sb + .1, h - .1] + ([ (sb + h) / 2] if h - sb > 3 else []); mb.beam([o + Z * z + n * .05 for z in zs], [o + u * W + Z * z + n * .05 for z in zs], .14, .2, wm, tv=.2); k = max(3, int(W / 1.5) + 1); xs = np.linspace(.1, W - .1, k); mb.beam([o + u * x + Z * sb + n * .05 for x in xs], [o + u * x + Z * (h if not gab else min(zr - .2, h + max(0, (W / 2 - abs(x - W / 2)) * math.tan(pitch) - .1))) + n * .05 for x in xs], .14, .18, wm, up=n, tv=.2); mb.beam([o + u * xs[0] + Z * (sb + .1) + n * .05, o + u * xs[-1] + Z * (sb + .1) + n * .05], [o + u * xs[1] + Z * (h - .1) + n * .05, o + u * xs[-2] + Z * (h - .1) + n * .05], .13, .16, wm, up=n)
        mb.box(o + Z * (sb + (h - sb) / 2), (.26, .26, max(h - sb, .1)), m['trim'] if kind == 'plank' else wm, tv=.1)
        # windows, door
        for s in range(st):
            z = max(sb if kind != 'stone' else 0, 0 if s else 0) * (s == 0) + 1.35 + s * 2.5; z = max(z, base + .75 if s == 0 else z)
            if z + .5 > h: continue
            k = max(1, int((W - 1.) / 1.9)); xs = (np.arange(k) + .5) * W / k
            for j, x in enumerate(xs):
                if i == 0 and s == 0 and j == k // 2:
                    d = o + u * x + n * .03; zb = min(base, .8) if base < 1.5 else .05; mb.boxes([d + u * q + Z * (zb + 1.) for q in (-.33, -.11, .11, .33)], (.21, .08, 1.95), m[sh or 'wood3'], R=np.stack([u, n, Z], 1)[None], ch=.012, tv=.15); mb.boxes([d + u * -.52 + Z * (zb + 1.02), d + u * .52 + Z * (zb + 1.02), d + Z * (zb + 2.08)], [(.12, .16, 2.1), (.12, .16, 2.1), (1.2, .18, .14)], m['trim'], R=np.stack([u, n, Z], 1)[None], ch=.015); mb.boxes([d + n * (.35 + .3 * q) + Z * (zb - .12 - .2 * q) for q in range(3)], (1.4, .36, .2), m['stone'], R=np.stack([u, n, Z], 1)[None], ch=.03, tv=.15)
                    p = d + Z * (zb + 2.5); mb.boxes([p + n * .55 + Z * .0], [(1.7, 1.25, .08)], m['shingle'], R=(np.stack([u, n, Z], 1) @ eul(-.42))[None], ch=.02); K.snow_pad(mb, p - u * .92 + n * -.06 + Z * .30, u, nrm(n - Z * .45), 1.84, 1.36, .2, m['rsnow'], nu=8, nv=6); mb.beam([p + u * q + n * .06 - Z * .7 for q in (-.7, .7)], [p + u * q + n * .95 - Z * .3 for q in (-.7, .7)], .09, .09, wm); mb.raw((d + u * .85 + n * .2 + Z * (zb + 1.7)) + K.ico(1)[0] * .09, K.ico(1)[1], m['win'], .5, None, (1.6, 1.4, 1.)); continue
                window(mb, m, o + u * x + Z * z + n * .10, u, n, w=R.choice([.55, .7]), h=R.choice([.8, .95]), lit=R.rand() < lit, shutters=sh if R.rand() < .8 else None, tone=R.uniform(.5, 1.25))
        if gab and zr - h > 2.: window(mb, m, o + u * W / 2 + Z * (h + (zr - h) * .36) + n * .10, u, n, w=.6, h=.75, lit=R.rand() < lit, shutters=None, tone=R.uniform(.6, 1.2))
        if gab: mb.beam([o + u * q + Z * (h + (W / 2 - abs(q - W / 2)) * math.tan(pitch) - .2) - n * .2 for q in (.2, W / 2, W - .2)], [o + u * q + Z * (h + (W / 2 - abs(q - W / 2)) * math.tan(pitch) - .2) + n * .42 for q in (.2, W / 2, W - .2)], .2, .22, wm, tv=.1)
    if balcony:
        o, u, W = F[1]; n = np.cross(u, Z); z = 2.55; mb.boxes([o + u * W / 2 + n * .55 + Z * z], [(W * .9, 1.1, .12)], wm, R=np.stack([u, n, Z], 1)[None]); k = int(W * .9 / .24); mb.boxes([o + u * (W * .05 + .12 + q * .24) + n * 1.04 + Z * (z + .5) for q in range(k)], (.17, .045, .8), m[sh or 'trim'], R=np.stack([u, n, Z], 1)[None], ch=.012, tv=.15); a, b = o + u * W * .05 + n * 1.05 + Z * (z + .95), o + u * W * .95 + n * 1.05 + Z * (z + .95); mb.beam(a, b, .12, .09, m['trim']); K.snow_ridge(mb, np.linspace(a, b, 12) + Z * .03, .2, .12, m['snow']); K.snow_pad(mb, o + u * W * .06 + n * .1 + Z * (z + .06), u, n, W * .88, .85, .18, m['snow'])
    roof(mb, m, -X, X, Y, zr, pitch, seed=seed, res=res, th=R.uniform(.24, .36), slip=.0)
    if wing:
        s = R.choice([-1, 1]); ww = w * R.uniform(.55, .7); wl = R.uniform(1.6, 3.); wh = h * R.uniform(.75, .95); wx = s * (X - ww / 2 - .35); wz = wh + ww / 2 * math.tan(pitch); mb.push(rotz(-math.pi / 2), (wx, 0, 0)); a = Y - .2; b = Y + wl
        for o, u, W in ((np.array([a, -ww / 2, 0]), np.array([1., 0, 0]), b - a), (np.array([b, -ww / 2, 0]), np.array([0, 1., 0]), ww), (np.array([b, ww / 2, 0]), np.array([-1., 0, 0]), b - a)):
            n = np.cross(u, Z); mb.wall(o - Z * 1.6 + n * .05, u, Z, W, base + 1.6, m['stone'], bw=.55, bh=.32); g = W == ww; zs = np.arange(base + .1, wz - .2 if g else wh, .2); hw = np.where(zs > wh, (wz - zs) / math.tan(pitch), W / 2); mb.boxes(o + u * W / 2 + Z * zs[:, None], np.c_[2 * hw, np.full(len(zs), .1), np.full(len(zs), .195)], wm, R=np.stack([u, n, Z], 1)[None], tv=.22)
            if g: window(mb, m, o + u * W / 2 + Z * (base + 1.) + n * .08, u, n, w=.9, h=.9, bars=(2, 1), lit=True, shutters=sh, tone=1.2); wh > 4 and window(mb, m, o + u * W / 2 + Z * (wh - .6) + n * .08, u, n, lit=R.rand() < lit)
        roof(mb, m, 0., b, ww / 2, wz, pitch, seed=seed + 40, res=res, rake=.4); mb.pop()
    for i in range(int(dormers)):
        s = R.choice([-1, 1]) if i else -1; dx = (i - (dormers - 1) / 2) * l * .36 + .3; dw = 1.5; zc = h + (zr - h) * .30; yf = Y - (zc - h) / math.tan(pitch) + .25; mb.push(rotz(-math.pi / 2 if s < 0 else math.pi / 2), (dx, 0, 0)); dh = zc + 1.15; o = np.array([yf, -dw / 2, 0]); zs = np.arange(zc - .1, dh + dw / 2 * .9, .19); hw = np.where(zs > dh, np.maximum(dw / 2 - (zs - dh) / 1.05, .05), dw / 2); mb.boxes(np.c_[np.full(len(zs), yf), np.zeros(len(zs)), zs], np.c_[np.full(len(zs), .1), 2 * hw, np.full(len(zs), .185)], wm, tv=.2); [mb.boxes([[(yf + yf - 1.6) / 2, q * dw / 2, (zc + dh) / 2 + .1]], [(1.7, .1, dh - zc + .3)], wm) for q in (-1, 1)]; window(mb, m, (yf + .06, 0, zc + .62), (0, 1., 0), (1., 0, 0), w=.7, h=.8, lit=R.rand() < .85, tone=1.1); roof(mb, m, yf - 1.9, yf, dw / 2, dh + dw / 2 * 1.05, math.atan(1.05), over=.22, seed=seed + 60 + i, res=.3, th=.2, rake=.25); mb.pop()
    cx = R.uniform(-.3, .3) * l; cy = R.choice([-1, 1]) * w * .12; ch = 2.3; z0 = zr - abs(cy) * math.tan(pitch) - .4; chimney(mb, m, (cx, cy, z0), .8, ch, 'stone_d'); mb.mark('smoke', (cx, cy, z0 + ch + .2))
    # drifts against the walls, firewood
    for i, (o, u, W) in enumerate(F):
        n = np.cross(u, Z); xs = np.linspace(-.9, W + .9, 16); r_ = np.array([0, .25, .7, 1.3, 2.1]); hh = np.array([.75, .62, .34, .1, -.5]); k = .55 + .6 * np.clip(C.fbm(np.c_[xs + seed * 9 + i * 31, np.zeros(16)], .5, 3) + .5, 0, 1.4); k = k * ss(0, .16, np.linspace(0, 1, 16)) * ss(1, .84, np.linspace(0, 1, 16)); gapd = np.where((i == 0) & (np.abs(xs - W * .5) < 1.1), .15, 1.); mb.grid(o + (u[None] * xs[:, None])[:, None] + (n[None] * r_[:, None])[None] + Z * ((hh[None] * (k * gapd)[:, None]) - .06 - .5 * (1 - ss(0, .12, np.minimum(np.linspace(0, 1, 16), np.linspace(1, 0, 16))))[:, None])[..., None], m['snow'])
    o, u, W = F[2]; k = 26; q = R.uniform(0, 1, (k, 2)); n = np.cross(u, Z)
    for i in range(k): r_ = R.uniform(.07, .11); a = o + u * (W * .2 + (i % 9) * .23) + n * .12 + Z * (.15 + (i // 9) * .2 + base * 0); mb.tube([a, a + n * .5], r_, m['bark'], n=6, ec=.55)
    ob = mb.out(name, c, loc, (0, 0, rz)); ob['smoke'] = [float(v) for v in mb.marks['smoke']]; ob['size'] = [l, w, zr]; return ob
def church(name, seed, m, c=None):
    """Village church: stone nave, tall tower with a shingled needle spire, warm lancet windows."""
    mb = MB(seed); w, l, h = 7., 12., 5.2; p = math.radians(56); zr = h + w / 2 * math.tan(p); X, Y = l / 2, w / 2
    for i, (o, u, W) in enumerate([(np.array([-X, -Y, 0]), np.array([1., 0, 0]), l), (np.array([X, -Y, 0]), np.array([0, 1., 0]), w), (np.array([X, Y, 0]), np.array([-1., 0, 0]), l), (np.array([-X, Y, 0]), np.array([0, -1., 0]), w)]):
        n = np.cross(u, Z); mb.wall(o - Z * 1.5, u, Z, W, h + 1.5, m['stone'], bw=.7, bh=.42)
        if i % 2: mb.wall(o + Z * h, u, Z, W, zr - h, m['stone'], bw=.7, bh=.42, skip=lambda x, y: abs(x - W / 2) > W / 2 - y / math.tan(p) + .1)
        else: [window(mb, m, o + u * W * (q + .5) / 4 + Z * 2.9 + n * .1, u, n, w=.62, h=2., bars=(1, 3), tone=1.2) or mb.boxes([o + u * (W * q / 4 + .1) + Z * 2. + n * .3], [(.5, .7, 5.)], m['stone_d'], R=np.stack([u, n, Z], 1)[None], ch=.05) for q in range(4)]
    roof(mb, m, -X, X, Y, zr, p, seed=seed, th=.32); t = 4.2; T = np.array([-X - t / 2 + .5, 0, 0]); H = 13.
    for a in range(4):
        r = rotz(a * math.pi / 2); o = T + r @ [-t / 2, -t / 2, -1.5]; u = r @ [1., 0, 0]; n = np.cross(u, Z); mb.wall(o, u, Z, t, H + 1.5, m['stone'], bw=.72, bh=.42); mb.beam(T + r @ [-t / 2 - .1, -t / 2 - .08, H], T + r @ [t / 2 + .1, -t / 2 - .08, H], .35, .3, m['stone_d']); mb.beam(T + r @ [-t / 2 - .05, -t / 2 - .05, 8.6], T + r @ [t / 2 + .05, -t / 2 - .05, 8.6], .2, .2, m['stone_d']); [window(mb, m, T + r @ [q, -t / 2 - .07, 10.6], u, n, w=.75, h=2.2, bars=(0, 5), tone=1.5) for q in (-.8, .8)]; window(mb, m, T + r @ [0, -t / 2 - .07, 5.6], u, n, w=.5, h=1.4, bars=(1, 2)); K.snow_ridge(mb, np.linspace(T + r @ [-t / 2, -t / 2 - .1, H + .14], T + r @ [t / 2, -t / 2 - .1, H + .14], 9), .42, .2, m['snow'])
    n8 = 8; a = (np.arange(n8) + .5) * math.pi / 4; zz = np.array([0, .8, 2.2, 5., 8., 10.8]); rr = np.array([t * .66, t * .47, t * .36, t * .23, t * .10, .05]); P = np.stack([np.stack([r_ * np.cos(a), r_ * np.sin(a), np.full(n8, z_ + H + .1)], -1) for r_, z_ in zip(rr, zz)]) + T; mb.grid(P, m['shingle'], closed=True, flip=True, smooth=False, ec=.6); a2 = np.linspace(0, 6.2832, 33)[:-1]; P = []
    for z_ in np.linspace(0, 1, 26): zq = z_ * 10.6; r_ = np.interp(zq, zz, rr); lump = C.fbm(np.c_[a2 * 2.2, np.full(32, zq * .9)] + seed, 1., 3); P.append(np.stack([(r_ * np.cos(np.pi / 8) + .02 + .22 * np.clip(lump + .22 + .45 * np.cos(a2 - 1.2), -.3, 1) * (1 - .6 * z_)) * np.cos(a2), (r_ * np.cos(np.pi / 8) + .02 + .22 * np.clip(lump + .22 + .45 * np.cos(a2 - 1.2), -.3, 1) * (1 - .6 * z_)) * np.sin(a2), np.full(32, zq + H + .15)], -1))
    mb.grid(np.array(P) + T, m['rsnow'], closed=True, flip=True); tp = T + Z * (H + 10.9); mb.tube([tp, tp + Z * 1.5], .035, m['iron'], n=6); mb.tube([tp + Z * 1. - np.array([.35, 0, 0]), tp + Z * 1. + np.array([.35, 0, 0])], .03, m['iron'], n=6); mb.lathe([(.01, -.16), (.14, -.1), (.17, 0), (.14, .1), (.01, .16)], m['brass'], n=10, c=tp + Z * .25); ob = mb.out(name, c); ob['smoke'] = [0, 0, -99.]; return ob
# ------------------------------------------------------------------ small things
def lamp_post(name, m, c=None, h=3.1, arm=.55, power=60., light=True):
    """Iron lamp on a timber post with snow cap; returns the lamp object (light parented)."""
    mb = MB(5); mb.beam((0, 0, -.6), (0, 0, h), .16, .16, m['wood'], up=(0, 1., 0)); mb.beam((0, 0, h - .1), (arm + .15, 0, h - .1), .09, .1, m['wood']); mb.beam((0, 0, h - .75), (arm * .8, 0, h - .15), .07, .07, m['wood']); K.snow_pad(mb, (-.12, -.1, h), (1., 0, 0), (0, 1., 0), .26, .2, .15, m['snow'], nu=5, nv=5); K.snow_ridge(mb, np.linspace((.1, 0, h - .05), (arm + .15, 0, h - .05), 7), .12, .08, m['snow']); mb.tube([(arm, 0, h - .15), (arm, 0, h - .3)], .012, m['iron'], n=5); lantern(mb, m, (arm, 0, h - .68), .9); o = mb.out(name, c); return o
def lantern(mb, m, p, s=1., bars=6):
    """Railwayman's hurricane lantern, about 0.36 s high, base at p."""
    mb.push(t=p, k=s); mb.lathe([(.0, 0), (.095, 0), (.105, .02), (.10, .05), (.075, .065), (.06, .075)], m['iron'], n=16); mb.lathe([(.055, .075), (.078, .10), (.085, .15), (.075, .205), (.055, .23)], m['win'], n=16, tint=(2.2, 2.0, 1.6)); mb.lathe([(.06, .23), (.10, .235), (.105, .255), (.075, .29), (.045, .305), (.045, .33), (.055, .335), (.02, .355), (.0, .36)], m['iron'], n=16)
    for i in range(bars): a = i * 2 * math.pi / bars; d = np.array([math.cos(a), math.sin(a), 0]); mb.tube([d * .095 + Z * .04, d * .103 + Z * .15, d * .095 + Z * .245], .005, m['iron'], n=5)
    for z in (.11, .19): t = np.linspace(0, 2 * math.pi, 17); mb.tube(np.c_[np.cos(t) * .102, np.sin(t) * .102, np.full(17, z)], .004, m['iron'], n=4, cap=False)
    t = np.linspace(0, math.pi, 13); mb.tube(np.c_[np.cos(t) * .11, np.zeros(13), .25 + np.sin(t) * .19], .006, m['iron'], n=5); mb.pop()
def pole(name, m, c=None, h=7.5):
    """Telegraph pole with two cross arms and insulators."""
    mb = MB(8); mb.tube([(0, 0, -1), (.03, 0, h * .5), (0, .03, h)], [.13, .11, .085], m['bark'], n=8)
    for z in (h - .35, h - .95): mb.beam((0, -.8, z), (0, .8, z), .09, .11, m['wood2'], up=Z); [mb.lathe([(.0, 0), (.035, .01), (.045, .05), (.03, .09), (.045, .12), (.0, .15)], m['cream'], n=8, c=(0, y, z + .06)) for y in (-.7, -.35, .35, .7)]; K.snow_ridge(mb, np.linspace((0, -.78, z + .05), (0, .78, z + .05), 9), .12, .09, m['snow'])
    K.snow_pad(mb, (-.1, -.1, h), (1., 0, 0), (0, 1., 0), .2, .2, .14, m['snow'], nu=5, nv=5); return mb.out(name, c)
def fence_run(mb, m, P, h=1.05, step=2.2, rails=2):
    """Split-rail fence along ground points P with snow on every rail."""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.arange(0, d[-1], step); Q = np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1); R = mb.R; tilt = R.normal(0, .06, (len(Q), 3)); tp = Q + Z * h * R.uniform(.92, 1.1, (len(Q), 1)) + tilt; mb.beam(Q - Z * .5, tp, .11, .11, m['wood2'], up=(0, 1., .01), tv=.25)
    for k in range(rails): z = h * (.42 + .42 * k); a = Q[:-1] + Z * z + R.normal(0, .04, (len(Q) - 1, 3)); b = Q[1:] + Z * z + R.normal(0, .04, (len(Q) - 1, 3)); mb.beam(a, b, .05, .11, m['wood2'], tv=.25); [K.snow_ridge(mb, np.linspace(p, q, 6) + Z * .05, .12, .09, m['snow'], seed=i) for i, (p, q) in enumerate(zip(a, b))]
    for q in tp: K.snow_pad(mb, q - np.array([.09, .09, .01]), (1., 0, 0), (0, 1., 0), .18, .18, .12, m['snow'], nu=5, nv=5)
def plume_mat(name, base='#c3bcd6', shade='#6a6796', dens=.5, emit=.12, speed=.55):
    """Chimney smoke on a tapered tube: soft at the silhouette, torn by noise that climbs with the scene time. Only a few transparent layers, so it stays cheap and never goes black."""
    def mk(n):
        x = bpy.data.materials.new(n); x.use_nodes = True; x.node_tree.nodes.clear(); t = M.T(x.node_tree); r = t.attr('rest', True); s = t.n('ShaderNodeSeparateXYZ', {0: r}); h = s.outputs[2]; tm = t.n('ShaderNodeValue'); tm.name = 'time'; d = tm.outputs[0].driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = f'frame/24*{speed}'
        p = t.v('ADD', t.n('ShaderNodeNewGeometry').outputs[0], t.n('ShaderNodeCombineXYZ', {0: 0., 1: 0., 2: t.m('MULTIPLY', tm.outputs[0], -1.6)}).outputs[0]); n1 = t.noise(p, 1.1, 5, .62, .7); f = t.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs[1]; a = t.m('MULTIPLY', t.m('POWER', t.m('SUBTRACT', 1., f), 1.7), t.rng(n1, t.fmix(h, .12, .44), t.fmix(h, .45, .78))); a = t.m('MULTIPLY', a, t.m('MULTIPLY', t.rng(h, 0., .05), t.m('POWER', t.m('SUBTRACT', 1., h), 1.1))); a = t.m('MULTIPLY', a, dens, clamp=True); c = t.mix(t.rng(n1, .35, .7), M.rgb(shade), M.rgb(base)); q = t.n('ShaderNodeAddShader', {0: t.n('ShaderNodeBsdfDiffuse', {'Color': c}).outputs[0], 1: t.n('ShaderNodeEmission', {'Color': c, 'Strength': emit}).outputs[0]}).outputs[0]; y = t.n('ShaderNodeMixShader', {0: a, 1: t.n('ShaderNodeBsdfTransparent').outputs[0], 2: q}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(y.outputs[0], o.inputs[0]); x.surface_render_method = 'BLENDED'; x.cycles.emission_sampling = 'NONE'; return x
    return K._get(name, mk, None)
def smoke(name, pts, mat, c, rise=8., r0=.16, r1=1.1, drift=(1.2, .5), seed=4):
    """Threads of smoke from every point, all in one mesh."""
    mb = MB(seed); R = mb.R; h = np.linspace(0, 1, 18); a = np.arange(12) * math.pi / 6
    for p in np.atleast_2d(pts): k = R.uniform(.7, 1.25); w = R.uniform(0, 6, 2); ax = np.stack([drift[0] * rise * .5 * h**1.6 + .30 * h * np.sin(h * 7 + w[0]), drift[1] * rise * .5 * h**1.5 + .30 * h * np.cos(h * 6 + w[1]), rise * k * h**.92], 1) + p; r = r0 + (r1 - r0) * h**.9; P_ = ax[:, None] + np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), 0 * r[:, None] * a], -1); rs = np.stack([np.broadcast_to(np.cos(a), P_.shape[:2]), np.broadcast_to(np.sin(a), P_.shape[:2]), np.repeat(h[:, None], 12, 1)], -1); mb.grid(P_, mat, ec=.5, rest=rs.reshape(-1, 3), closed=True, flip=True)
    return mb.out(name, c)
