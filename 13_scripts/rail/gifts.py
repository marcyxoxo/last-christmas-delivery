"""Gift, parcel, sack, letter and toy library. Never plain crimson paper with a gold ribbon: that is the hero present."""
import bpy, math, numpy as np
from lcd import core as C, mat as M
from rail import kit as K
from rail.kit import TR, AL, pi, tau
def patterned(name, base, second, pat, sc=12., stroke=20, **o):
    """Wrapping paper: M.paint with a printed pattern (box-projected in object space)."""
    n = 'RAIL_paper_' + name
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = M.paint(n, base, stroke=stroke, rough=o.pop('rough', .42), kind='paper', kscale=1.6, bump=.12, edge=.45, var=.5, space='rest', tint_attr='tint', **o)
    if pat == 'plain': return m
    t = M.T(m.node_tree); b = next(x for x in t.N if x.type == 'BSDF_PRINCIPLED'); col = b.inputs['Base Color'].links[0].from_socket; tc = t.n('ShaderNodeTexCoord'); p = t.n('ShaderNodeSeparateXYZ', {0: t.v('ADD', tc.outputs['Object'], t.scale(t.v('SUBTRACT', t.noise(tc.outputs['Object'], 30, 2, col=True), (.5, .5, .5)), .008))}).outputs; q = t.n('ShaderNodeSeparateXYZ', {0: t.v('ABSOLUTE', tc.outputs['Normal'])}).outputs
    zf = t.m('GREATER_THAN', q[2], .7); xf = t.m('GREATER_THAN', q[0], .707); u = t.fmix(zf, t.fmix(xf, p[0], p[1]), p[0]); v = t.fmix(zf, p[2], p[1]); u, v = t.m('MULTIPLY', u, sc), t.m('MULTIPLY', v, sc)
    def soft(x, e, w=.05): return t.rng(x, e + w, e - w)
    if pat == 'stripe': k = soft(t.m('PINGPONG', t.m('ADD', u, v), .5), .22, .03)
    elif pat == 'band': k = t.m('MAXIMUM', soft(t.m('PINGPONG', u, .5), .10, .02), soft(t.m('ABSOLUTE', t.m('SUBTRACT', t.m('PINGPONG', u, .5), .25)), .025, .015))
    elif pat == 'check': a, c = soft(t.m('PINGPONG', u, .5), .17, .02), soft(t.m('PINGPONG', v, .5), .17, .02); l = t.m('MAXIMUM', soft(t.m('ABSOLUTE', t.m('SUBTRACT', t.m('PINGPONG', u, .5), .36)), .02, .012), soft(t.m('ABSOLUTE', t.m('SUBTRACT', t.m('PINGPONG', v, .5), .36)), .02, .012)); k = t.m('MAXIMUM', t.m('MULTIPLY', t.m('ADD', a, c), .5), l)
    elif pat == 'chevron': k = soft(t.m('PINGPONG', t.m('ADD', v, t.m('PINGPONG', u, .5)), .5), .2, .03)
    else:
        fu = t.m('SUBTRACT', t.m('FRACT', u), .5); fv = t.m('SUBTRACT', t.m('FRACT', t.m('ADD', v, t.m('MULTIPLY', t.m('FLOOR', u), .5))), .5); r = t.m('SQRT', t.m('ADD', t.m('MULTIPLY', fu, fu), t.m('MULTIPLY', fv, fv))); an = t.m('ARCTAN2', fv, fu)
        if pat == 'dot': k = soft(r, .23, .03)
        elif pat == 'star': k = t.rng(t.m('SUBTRACT', r, t.m('ADD', .1, t.m('MULTIPLY', .26, t.m('POWER', t.m('ABSOLUTE', t.m('COSINE', t.m('MULTIPLY', an, 2.5))), 2.2)))), .025, -.025)
        elif pat == 'flake': k = t.rng(t.m('SUBTRACT', r, t.m('ADD', .05, t.m('MULTIPLY', .36, t.m('POWER', t.m('ABSOLUTE', t.m('COSINE', t.m('MULTIPLY', an, 3.))), 9.)))), .025, -.025)
    B = M.rgb(base); lum = .2126 * B[0] + .7152 * B[1] + .0722 * B[2]; g = t.m('MULTIPLY', t.n('ShaderNodeRGBToBW', {0: col}).outputs[0], .85 / max(lum, .02)); g = t.m('MINIMUM', t.m('ADD', .25, t.m('MULTIPLY', g, .75)), 1.6); s2 = t.n('ShaderNodeVectorMath', {0: M.rgb(second)[:3]}, operation='SCALE'); t.set(s2, 'Scale', g); wear = t.rng(t.noise(p[0].node.inputs[0].links[0].from_socket, 45, 4, .65), .25, .42)
    t.set(b, 'Base Color', t.mix(t.m('MULTIPLY', k, wear), col, s2.outputs[0])); return m
def papers():
    P = patterned
    return [P('teal_star', '#1f6b72', '#e9d9a8', 'star', 14), P('cream_dot', '#e6d3a6', '#b5442f', 'dot', 22), P('forest_flake', '#2c5a3a', '#dfe7d2', 'flake', 11), P('kraft', '#a97a4b', '#000', 'plain'), P('navy_star', '#223a68', '#f0d79a', 'star', 18), P('mint_stripe', '#8fc0a4', '#f3ead2', 'stripe', 16), P('rose_dot', '#cf7f7c', '#fbe9d0', 'dot', 26), P('plum_check', '#5b2f52', '#c98f9a', 'check', 9), P('tartan', '#2c4c39', '#c9b06a', 'check', 8), P('candy', '#efe0c4', '#c23a35', 'stripe', 18), P('sky_flake', '#7fa9c4', '#f7fbff', 'flake', 13), P('orange_chev', '#cf7a35', '#f6dfae', 'chevron', 14), P('kraft_dot', '#b0824f', '#f2e5c6', 'dot', 20), P('ivory_band', '#eadfc6', '#3f6b57', 'band', 9), P('gold_plain', '#c99a45', '#000', 'plain', rough=.3), P('indigo_band', '#3a3f78', '#a9b7de', 'band', 10), P('pine_chev', '#3f7a58', '#1f4433', 'chevron', 12), P('lilac_star', '#9c8bb8', '#fff2dc', 'star', 15)]
RIB = dict(cream='#f0e2bf', green='#2f7350', navy='#2a4680', teal='#2b8f92', plum='#7c3560', copper='#c4672f', white='#eef1ee', gold='#d3a03c', pink='#e39a96', sky='#8fc1dd', red='#c0322b', silver='#b9c3cc')
def ribbon(c): return M.paint('RAIL_rib_' + c, RIB[c], stroke=26, rough=.34, kind='brushed', kbump=.6, sheen=.35, coat=.15, var=.45, bump=.15, edge=.5, space='rest', tint_attr='tint')
# ---------- shapes ----------
def strip(P, w, th=.0012, n=None): return K.sweep(P, [(-w / 2, 0), (-w * .3, th * 1.8), (w * .3, th * 1.8), (w / 2, 0), (w * .3, -th * .4), (-w * .3, -th * .4)], up=n if n is not None else (0, 0, 1))
def bow(k, mat, m, s=.08, w=.03, loops=2, tails=2, seed=0, puff=1.):
    """Ribbon bow at the origin of m, sitting on z=0. s = loop length."""
    r = np.random.default_rng(seed); th = np.linspace(-pi, pi, 15)
    for i in range(loops):
        a = i / loops * tau + r.uniform(-.12, .12); el = (.42 if loops <= 2 else .3 + .55 * (i % 2)) * puff + r.uniform(-.06, .06); x = s * (1 + np.cos(th)) / 2; y = .32 * s * np.sin(th) * np.sin((th + pi) / 2); L = np.c_[x, np.zeros(15), y]; q = TR((0, 0, .012), (0, 0, a)) @ K.RY(-el)
        k.add(mat, ribbon_loop(L, w), m @ q, smooth=180, rest=0)
    for i in range(tails):
        a = i / max(tails, 1) * tau + .7 + r.uniform(-.3, .3); u = np.linspace(0, 1, 9); L = np.c_[s * 1.15 * u, s * .12 * np.sin(u * 5 + seed), .012 * (1 - u) + s * .10 * np.sin(u * 3.4) + .003]; k.add(mat, ribbon_loop(L, w * .85, 0), m @ K.RZ(a), smooth=180, rest=0)
    k.add(mat, K.sph(w * .55, 10, 6, (1, .85, .7)), m @ TR((0, 0, w * .42)), smooth=180)
def ribbon_loop(L, w, pinch=1):
    """Two-sided strip whose width runs along local y."""
    n = len(L); u = np.linspace(0, 1, n); k = (.45 + .65 * np.sin(u * pi)**.7) if pinch else np.ones(n); q = np.array([-.5, -.17, .17, .5]); V = np.stack([np.stack([L[:, 0], L[:, 1] + a * w * k, L[:, 2] + (.0025 if abs(a) < .3 else 0)], -1) for a in q], 1).reshape(-1, 3); return V, [K.quads(n, 4)]
def cross(k, rb, x, y, z, w, m, both=True, off=0.):
    e = .005; k.add(rb, K.box(w, y + e, z + e, (off * x, 0, z / 2)), m, bevel=.004, tint=1.)
    if both: k.add(rb, K.box(x + e, w, z + e * 1.2, (0, 0, z / 2)), m, bevel=.004, tint=1.05)
def flaps(k, pp, x, y, z, m):
    """Folded paper ends on the two short sides."""
    for s in (-1, 1):
        q = m @ TR((s * (x / 2 + .0004), 0, 0)) @ TR(rot=(pi / 2, 0, s * pi / 2)); d = min(z * .52, y * .5)
        for (p0, p1, p2), tt in ((((-y / 2 + .006, .004), (y / 2 - .006, .004), (0, d)), 1.06), (((-y / 2 + .006, z - .004), (y / 2 - .006, z - .004), (0, z - d)), .94)): k.add(pp, K.prism([p0, p1, p2], .0022), q, tint=tt)
def tag(k, m, s=.035): k.add(M.paint('RAIL_tag', '#ead9b4', stroke=30, rough=.7, kind='paper', space='rest', tint_attr='tint'), K.prism([(-s * .5, 0), (s * .5, 0), (s * .5, s * 1.3), (s * .2, s * 1.7), (-s * .2, s * 1.7), (-s * .5, s * 1.3)], .0025), m, bevel=.0008)
def gift(k, kind, pp, rb, rb2, x, y, z, seed=0, m=None):
    """Adds one gift standing on z=0 at the origin of m."""
    m = np.eye(4) if m is None else m; r = np.random.default_rng(seed); w = float(np.clip(.13 * min(x, y) + .008, .014, .05)); sb = float(np.clip(.36 * min(x, y), .05, .13))
    if kind == 'box':
        k.add(pp, K.box(x, y, z, (0, 0, z / 2)), m, bevel=.007, tint=1.); flaps(k, pp, x, y, z, m); st = seed % 4
        if st == 0: cross(k, rb, x, y, z, w, m); bow(k, rb, m @ TR((0, 0, z)), sb, w * 1.05, 2, 2, seed)
        elif st == 1: cross(k, rb, x, y, z, w, m); bow(k, rb, m @ TR((0, 0, z)), sb * .85, w, 6, 2, seed)
        elif st == 2: cross(k, rb, x, y, z, w * 1.5, m, off=-.24, both=False); cross(k, rb2, x + .002, y + .002, z + .002, w * .5, m, off=-.24, both=False); bow(k, rb, m @ TR((-.24 * x, 0, z)), sb, w * 1.2, 4, 2, seed)
        else: cross(k, rb, x, y, z, .008, m); bow(k, rb, m @ TR((0, 0, z)), sb * .8, .010, 2, 2, seed); tag(k, m @ TR((x * .12, -y * .1, z + .004), (0, .05, r.uniform(0, 6))), .04)
    elif kind == 'hat':
        R = min(x, y) / 2; k.add(pp, K.lathe([(R * .96, 0), (R * .96, z * .74)], 32), m, bevel=.004, tint=.96); k.add(pp, K.lathe([(R * 1.02, z * .7), (R * 1.02, z), ], 32), m, bevel=.007, tint=1.05); k.add(rb, K.lathe([(R * 1.032, z * .72), (R * 1.032, z * .8)], 32), m, tint=1.); cross(k, rb, 2 * R * 1.02, 2 * R * 1.02, z, w, m, both=False); bow(k, rb, m @ TR((0, 0, z)), sb, w * 1.1, 5, 2, seed)
    elif kind == 'hex':
        R = min(x, y) / 2; p = K.arc(R, 0, tau, 7)[:6]; k.add(pp, K.prism(p, z), m, bevel=.006, tint=1.); k.add(rb, K.prism(p * 1.03, z * .12, z * .44), m, bevel=.003, tint=1.); bow(k, rb, m @ TR((0, 0, z)), sb * 1.1, w, 6, 0, seed)
    elif kind == 'tube':
        R = min(x, y) / 2; k.add(pp, K.lathe([(0, 0), (R, 0), (R, z * .72), (R * .8, z * .77), (R * .22, z * .81), (R * .2, z * .84), (R * .75, z * .98), (R * .9, z)], 20, cap=False), m, bevel=0, smooth=45, tint=1.); k.add(rb, K.torus(R * .26, .007, 14, 6), m @ TR((0, 0, z * .825)), tint=1.); bow(k, rb, m @ TR((0, -R * .25, z * .825)) @ K.RX(pi / 2), sb * .8, .016, 2, 2, seed)
    elif kind == 'candy':
        R = min(y, z) / 2; L = x; pr = [(R * .85, -L * .5), (R * .7, -L * .44), (R * .18, -L * .33), (R * .3, -L * .3), (R, -L * .26), (R, L * .26), (R * .3, L * .3), (R * .18, L * .33), (R * .7, L * .44), (R * .85, L * .5)]; q = m @ TR((0, 0, R)) @ K.RY(pi / 2); v, f = K.lathe(pr, 24, cap=False); a = np.arctan2(v[:, 1], v[:, 0]); e = np.abs(v[:, 2]) > L * .4; v[e, :2] *= (1 + .22 * np.cos(a[e] * 8))[:, None]; k.add(pp, (v, f), q, smooth=50, tint=1.)
        for s in (-1, 1): k.add(rb, K.torus(R * .24, .007, 14, 6), q @ TR((0, 0, s * L * .325)), tint=1.)
        k.add(rb, K.lathe([(R * 1.02, -w / 2), (R * 1.02, w / 2)], 24, cap=False), q, smooth=30, tint=1.); bow(k, rb, m @ TR((0, 0, 2 * R)), sb * .9, w, 4, 2, seed)
    elif kind == 'ball':
        R = min(x, y) / 2; v, f = K.lathe([(0, 0), (R * .5, .004), (R * .92, R * .45), (R, R), (R * .86, R * 1.5), (R * .45, R * 1.86), (R * .16, R * 1.98), (R * .14, R * 2.04), (R * .4, R * 2.3), (R * .62, R * 2.5)], 28, cap=False); a = np.arctan2(v[:, 1], v[:, 0]); g = np.clip(v[:, 2] / (R * 2), 0, 1)**4; v[:, :2] *= (1 + (.05 + .22 * (v[:, 2] > R * 2.2)) * g * np.cos(a * 9 + seed))[:, None]; k.add(pp, (v, f), m, smooth=50, tint=1.); k.add(rb, K.torus(R * .17, .008, 14, 6), m @ TR((0, 0, R * 2.01)), tint=1.); bow(k, rb, m @ TR((0, -R * .18, R * 2.01)) @ K.RX(pi / 2), sb, .02, 2, 2, seed)
    elif kind == 'star':
        R = min(x, y) / 2; p = np.array([((R if i % 2 == 0 else R * .52) * math.cos(i * pi / 5), (R if i % 2 == 0 else R * .52) * math.sin(i * pi / 5)) for i in range(10)]); k.add(pp, K.prism(p, z), m, bevel=.006, tint=1.); cross(k, rb, w, 1.1 * R, z, w, m, both=False); bow(k, rb, m @ TR((0, 0, z)), sb, w, 5, 2, seed)
    elif kind == 'house':
        p = [(-y / 2, 0), (y / 2, 0), (y / 2, z * .6), (0, z), (-y / 2, z * .6)]; k.add(pp, K.prism(p, x, -x / 2), m @ TR(rot=(pi / 2, 0, pi / 2)), bevel=.006, tint=1.); p2 = [(a * 1.02, b * 1.01) for a, b in p]; k.add(rb, K.prism(p2, w, -w / 2), m @ TR(rot=(pi / 2, 0, pi / 2)), bevel=.003, tint=1.); bow(k, rb, m @ TR((0, 0, z)), sb, w, 2, 2, seed)
    elif kind == 'stack':
        h = 0
        for i, q in enumerate((1., .78, .55)): zz = z * (.42, .33, .25)[i]; k.add((pp, rb2, pp)[i], K.box(x * q, y * q, zz, (0, 0, zz / 2)), m @ TR((r.uniform(-.01, .01), 0, h), (0, 0, r.uniform(-.2, .2))), bevel=.006, tint=(1., 1.1, .9)[i]); h += zz
        cross(k, rb, x * .3, y + .004, z, w * .8, m, both=False); bow(k, rb, m @ TR((0, 0, z)), sb, w, 4, 2, seed)
def library(c, n=54, seed=3, prefix='gift'):
    """n different gifts as separate objects in collection c, for instancing. Returns [(object, (x, y, z))]."""
    pp = papers(); r = np.random.default_rng(seed); kinds = ['box'] * 11 + ['hat', 'hat', 'hex', 'tube', 'candy', 'ball', 'star', 'house', 'stack', 'box']; ok = {'cream_dot': ('green', 'teal', 'copper'), 'candy': ('green', 'navy', 'white'), 'gold_plain': ('navy', 'plum', 'green', 'teal'), 'kraft': ('red', 'green', 'white', 'navy'), 'kraft_dot': ('plum', 'teal', 'red')}; allr = [q for q in RIB if q not in ('red',)]; out = []
    for i in range(n):
        kd = kinds[i % len(kinds)]; p = pp[(i * 7 + i // 18) % 18]; nm = p.name.replace('RAIL_paper_', ''); rn = ok.get(nm, allr); a = rn[r.integers(len(rn))]; b = allr[r.integers(len(allr))]; s = float(r.choice([.8, 1., 1., 1.25, 1.6])) * .24
        x, y, z = {'box': (s * r.uniform(.8, 1.5), s * r.uniform(.7, 1.05), s * r.uniform(.3, 1.2)), 'hat': (s * 1.3, s * 1.3, s * r.uniform(.6, 1.)), 'hex': (s * 1.1, s * 1.1, s * r.uniform(.6, 1.2)), 'tube': (s * .5, s * .5, s * r.uniform(1.6, 2.2)), 'candy': (s * 2, s * .6, s * .6), 'ball': (s, s, s * 1.25), 'star': (s * 1.5, s * 1.5, s * .35), 'house': (s * 1.1, s * .9, s * 1.05), 'stack': (s * 1.1, s, s * 1.25)}[kd]
        k = K.Kit(f'{prefix}{i:02d}', c, seed=i); gift(k, kd, p, ribbon(a), ribbon(b), x, y, z, seed=i); out.append((k.one(), (float(x), float(y), float(z))))
    return out
def sack(k, m, s=.5, seed=0, mat=None, rope=None, full=1.):
    """Mail sack slumped on z=0 with a tied neck."""
    mat = mat or M.paint('RAIL_canvas', '#b79a6a', shade='#5b4030', light='#ead3a0', stroke=14, kind='weave', kscale=.35, kbump=2., rough=.9, sheen=.2, space='rest', tint_attr='tint'); rope = rope or M.paint('RAIL_rope', '#8d6a3e', stroke=30, kind='felt', rough=.9, space='rest', tint_attr='tint')
    pr = [(0, 0), (.34, .005), (.47, .08), (.5, .25), (.45, .5), (.33, .74), (.16, .9), (.085, .96), (.09, 1.0), (.17, 1.1), (.21, 1.16)]; v, f = K.lathe([(a * s * (.92 if b < .9 else 1), b * s * full) for a, b in pr], 26, cap=False); a = np.arctan2(v[:, 1], v[:, 0]); h = v[:, 2] / s; n = C.fbm(v / s + seed * 3.1, 1.7, 3, seed); v[:, :2] *= (1 + .16 * n * (h < .9) + np.clip(h - .45, 0, 1) * .12 * np.cos(a * 11 + seed) + (h > 1.03) * .2 * np.cos(a * 7 + seed))[:, None]; v[:, 2] *= 1 + .06 * n; v[:, 0] += .1 * s * np.sin(seed * 2.3) * h**2; v[:, 1] += .08 * s * np.cos(seed * 1.7) * h**2; k.add(mat, (v, f), m, smooth=180, tv=.2); nk = (.1 * s * np.sin(seed * 2.3) * .94, .08 * s * np.cos(seed * 1.7) * .94, .97 * s * full); k.add(rope, K.torus(.092 * s, .014 * s + .003, 16, 6), m @ TR(nk)); k.add(rope, K.torus(.09 * s, .013 * s + .003, 16, 6), m @ TR((nk[0], nk[1], nk[2] - .025 * s), (.1, .1, 0)))
def suitcase(k, m, x=.6, y=.22, z=.4, col=None):
    lt = col or K.mt('leather'); k.add(lt, K.box(x, y, z, (0, 0, z / 2)), m, bevel=.02); br = K.mt('brass')
    for s in (-1, 1): k.add(K.mt('leather_dark'), K.box(.04, y + .012, z + .012, (s * x * .3, 0, z / 2)), m, bevel=.012); k.add(br, K.box(.045, .012, .05, (s * x * .3, -y / 2 - .006, z * .7)), m, bevel=.004)
    for a in (-1, 1):
        for b in (0, 1): k.add(br, K.box(.05, y + .014, .05, (a * (x / 2 - .02), 0, .024 + b * (z - .048))), m, bevel=.016)
    k.add(K.mt('leather_dark'), K.tube(np.c_[K.arc(.07, 0, pi, 9), np.zeros(9)] @ np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]), .012, 6), m @ TR((0, 0, z)), smooth=180)
