"""Workshop building blocks: structure bays, conveyors, wheel, stations, shelves, toys. Everything is a source object that build_workshop.py instances."""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from rail import kit as K, gifts as G, trim as T
from rail.kit import TR, AL, RX, RY, RZ, pi, tau, drv, box, lathe, tube, sweep, prism, ring, torus, sph, cyl, arc, spline
D = {}; LIB = []        # materials ; gift library [(object, size)]
YZ = np.array([[0, 0, 1., 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]); XZ = np.array([[1, 0, 0, 0], [0, 0, -1., 0], [0, 1, 0, 0], [0, 0, 0, 1]])      # local xy -> world yz / xz (thickness towards -y)
def put(k, i, m, sc=1.):
    """Copy library gift i into a Kit (keeps its materials)."""
    o = LIB[i % len(LIB)][0]; me = o.data; v = C.co(me); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
    for q in np.unique(mi):
        F = []; used = np.zeros(len(v), bool)
        for n in np.unique(lt[mi == q]): s = ls[(mi == q) & (lt == n)]; f = lv[s[:, None] + np.arange(n)]; F.append(f); used[f.ravel()] = True
        rm = np.cumsum(used) - 1; k.add(me.materials[q], (v[used] * sc, [rm[f] for f in F]), m, smooth=32, tint=1., rest=2)
def heap(k, r, n, m=None, seed=0, sc=1., keep=lambda x, y: True):
    """Natural pile of gifts: drops them on a coarse height map."""
    g = np.random.default_rng(seed); hm = np.zeros((60, 60)); u = lambda a: int(np.clip((a / r + 1) * 30, 0, 59)); m = np.eye(4) if m is None else m; cnt = 0
    for t in range(n * 3):
        if cnt >= n: break
        i = int(g.integers(len(LIB))); x, y, z = [q * sc for q in LIB[i][1]]; a, b = g.normal(0, .42, 2) * r
        if abs(a) > r or abs(b) > r or not keep(a, b): continue
        w = max(x, y) * .5; s = np.s_[u(a - w):u(a + w) + 1, u(b - w):u(b + w) + 1]; h = float(np.percentile(hm[s], 70)); lim = r * .75 * (1 - math.hypot(a, b) / r / 1.15)
        if h > max(lim, .02): continue
        put(k, i, m @ TR((a, b, h), (g.uniform(-.10, .10) * (h > 0), g.uniform(-.10, .10) * (h > 0), g.uniform(0, 6.28))), sc); hm[s] = h + z * .92; cnt += 1
def letters(k, m, w, h, d, g, fill=.8):
    """Letters standing in a slot w by h (x, z), open towards -y."""
    x = -w / 2 + .01
    while x < w / 2 * (2 * fill - 1): t = g.uniform(.004, .014); hh = h * g.uniform(.55, .92); k.add(D['paper'], box(t, d * g.uniform(.6, .95), hh, (x, 0, hh / 2)), m @ TR(rot=(0, g.uniform(-.12, .12), 0)), tv=.3, tint=(1., .92, .78)[g.integers(3)] * g.uniform(.75, 1.15)); x += t + g.uniform(.001, .012)
def pigeon(name, w=3.2, h=4.6, nx=11, nz=15, seed=0):
    """Pigeonhole wall, front at y=0 facing -y, full of letters, rolls and parcels; rolling ladder."""
    k = K.Kit(name, seed=seed); g = np.random.default_rng(seed); wd = D['wood'] if seed % 2 else D['varnish']; d = .32; cw, ch = w / nx, h / nz
    for i in range(nx + 1): k.add(wd, box(.022, d, h, (-w / 2 + i * cw, d / 2, h / 2)), bevel=.004)
    for j in range(nz + 1): k.add(wd, box(w, d, .022, (0, d / 2, j * ch)), bevel=.004)
    k.add(D['woodd'], box(w, .02, h, (0, d, h / 2)))
    for i in range(nx):
        for j in range(nz):
            m = TR((-w / 2 + (i + .5) * cw, d * .55, j * ch + .012)); q = g.random()
            if q < .55: letters(k, m, cw - .03, ch - .03, d * .8, g, g.uniform(.45, 1.))
            elif q < .72: [k.add(D['paper'], cyl(.022, d * .9, 8, z0=-d * .45), m @ TR((g.uniform(-.08, .08), 0, .024 + .04 * a)) @ RX(pi / 2), tint=g.uniform(.7, 1.1)) for a in range(3)]
            elif q < .88:
                i_ = int(g.integers(len(LIB))); s = LIB[i_][1]; f = min((cw - .05) / max(s[0], s[1]), (ch - .04) / (s[2] * 1.25), .9); put(k, i_, m, f)
    for s in (-1, 1): k.add(wd, box(.09, d + .06, h + .1, (s * (w / 2 + .03), d / 2 - .01, h / 2)), bevel=.012)
    k.add(wd, box(w + .28, d + .14, .12, (0, d / 2 - .03, h + .08)), bevel=.02); k.add(wd, box(w + .2, d + .1, .1, (0, d / 2 - .02, .0)), bevel=.012); k.add(D['brass'], tube([(-w / 2, -.05, h * .8), (w / 2, -.05, h * .8)], .016, 8)); return k.one()
def ladder(k, m, h, w=.36):
    for s in (-1, 1): k.add(D['varnish'], box(.035, .06, h, (s * w / 2, 0, h / 2)), m, bevel=.006)
    for i in range(int(h / .22)): k.add(D['varnish'], cyl(.013, w, 8, z0=-w / 2), m @ TR((0, 0, .15 + i * .22)) @ RY(pi / 2))
def rail(k, m, L, h=.66, step=.14, mat='varnish', bal='brass'):
    """Elf-height balustrade along local x, centred."""
    n = max(2, int(L / step)); k.add(D[mat], box(L, .07, .05, (0, 0, h)), m, bevel=.014); k.add(D[mat], box(L, .05, .04, (0, 0, .06)), m, bevel=.01)
    for i in range(n): x = -L / 2 + (i + .5) * L / n; k.add(D[bal], lathe([(.016, .08), (.02, .10), (.009, .14), (.015, .3), (.019, .36), (.009, .44), (.013, .54), (.018, .62), (.012, h - .02)], 7, cap=False), m @ TR((x, 0, 0)), smooth=60)
    for i in range(int(L / 2.5) + 1): x = -L / 2 + .04 + i * (L - .08) / int(L / 2.5); k.add(D[mat], box(.09, .09, h + .12, (x, 0, (h + .12) / 2)), m, bevel=.012); k.add(D['brass'], sph(.045, 10, 7), m @ TR((x, 0, h + .16)), smooth=180)
def lamp(k, m, drop=1.5, r=.26, col='greend'):
    """Enamel factory lamp on a chain, bulb at z = -drop."""
    k.add(D['soot'], tube([(0, 0, 0), (0, 0, -drop + .28)], .008, 5), m); q = m @ TR((0, 0, -drop)); k.add(D['brass'], lathe([(.03, .3), (.05, .27), (.05, .2), (.07, .18)], 12), q, smooth=50); k.add(D[col], lathe([(r, -.02), (r * .96, .02), (r * .72, .10), (r * .34, .17), (.06, .19)], 24, cap=False), q, smooth=60); k.add(D['lampwhite'], lathe([(.05, .17), (r * .33, .155), (r * .70, .09), (r * .94, .01)], 24, cap=False), q, smooth=60); k.add(D['lampglow'], sph(.062, 12, 8, (1, 1, 1.2)), q @ TR((0, 0, .03)), smooth=180)
# ---------- structure ----------
def truss():
    """Hammer-beam truss, centre x=0, half span 23, eaves 20, ridge 28; carved braces, pendants with lanterns."""
    k = K.Kit('truss', seed=5); w, wd, br, ir = D['timber'], D['timberd'], D['brass'], D['soot']
    def beam(a, b, tx, ty, mt=w, bv=.04): a, b = np.array(a, float), np.array(b, float); k.add(mt, box(ty, tx, np.linalg.norm(b - a), (0, 0, np.linalg.norm(b - a) / 2)), AL((a[0], 0, a[1]), (b[0], 0, b[1]), (0, 1, 0)), bevel=bv)
    def curve(c, r, a0, a1, tw, th, mt=wd): P = arc(r, a0, a1, 22, c); k.add(mt, sweep(np.c_[P[:, 0], 0 * P[:, 0], P[:, 1]], [(-tw / 2, -th / 2), (tw / 2, -th / 2), (tw / 2, -th * .2), (tw * .36, 0), (tw / 2, th * .2), (tw / 2, th / 2), (-tw / 2, th / 2), (-tw / 2, th * .2), (-tw * .36, 0), (-tw / 2, -th * .2)], up=(0, 1, .0001)) if False else sweep(np.c_[P[:, 0], 0 * P[:, 0], P[:, 1]], [(-th / 2, -tw / 2), (th / 2, -tw / 2), (th / 2, tw / 2), (-th / 2, tw / 2)], up=(0, 1, .0001)), bevel=.035)
    for s in (1, -1):
        beam((s * 23.3, 19.9), (0, 28.05), .7, .55); beam((s * 23, 17.2), (s * 14.6, 17.2), .55, .5); beam((s * 22.6, 11.5), (s * 22.6, 20.2), .5, .5); beam((s * 15.2, 16.4), (s * 15.2, 22.8), .46, .46)
        curve((s * 15.4, 11.6), 6.9, pi if s < 0 else 0., pi / 2 + .12 if s < 0 else pi / 2 - .12, .42, .42); curve((s * 3.2, 17.0), 11.4, pi if s < 0 else 0, pi / 2 + .25 if s < 0 else pi / 2 - .25, .40, .5) if False else None
        P = spline([(s * 14.95, 0, 17.6), (s * 13.6, 0, 20.4), (s * 10.4, 0, 22.9), (s * 5.6, 0, 24.0), (s * .3, 0, 24.3)], 26); k.add(wd, sweep(P, [(-.24, -.2), (.24, -.2), (.24, .2), (-.24, .2)], up=(0, 1, .0001)), bevel=.035)
        k.add(wd, lathe([(0, 15.35), (.12, 15.42), (.16, 15.55), (.09, 15.66), (.24, 15.85), (.28, 16.05), (.2, 16.2), (.3, 16.3), (.3, 16.42)], 16), TR((s * 15.2, 0, 0)), smooth=50); k.add(br, lathe([(.29, 16.1), (.31, 16.14), (.29, 16.18)], 16, cap=False), TR((s * 15.2, 0, 0)), smooth=60); T.lantern(k, D, TR((s * 15.2, 0, 15.36)), .55)
        for i in range(6): x = s * (3.0 + i * 1.9); z1 = 28.0 - 8.1 * abs(x) / 23.3 - .4; T.turned(k, wd, TR((x, 0, 24.5)), max(.3, z1 - 24.5), .11, 10) if z1 > 24.9 else None
        for (a, b) in ((14.9, 17.2), (22.6, 17.2), (15.2, 22.4), (10.0, 24.4)): k.add(ir, box(.5, .60, .72, (s * a, 0, b)), bevel=.02); K.rivets(k, br, [(s * a + q, -.31, b + v) for q in (-.17, .17) for v in (-.24, 0, .24)], (0, -1, 0), .045); K.rivets(k, br, [(s * a + q, .31, b + v) for q in (-.17, .17) for v in (-.24, 0, .24)], (0, 1, 0), .045)
        k.add(wd, prism(np.vstack([[(0, 0), (1.5, 0), (1.5, -.12)], arc(1.3, pi / 2, pi, 10, (1.45, -1.5))[1:], [(0, -1.6)]]), .3, -.15), TR((s * 22.4, 0, 11.6)) @ np.diag([-1. * s, 1, 1, 1]) @ XZ, bevel=.02)
    beam((-10.4, 24.4), (10.4, 24.4), .5, .5); beam((0, 24.4), (0, 28), .5, .5); k.add(br, lathe([(.0, -.3), (.2, -.2), (.3, 0), (.2, .2), (0, .3)], 12), TR((0, 0, 24.0)), smooth=50); T.wreath(k, TR((0, -.35, 24.4)) @ RX(pi / 2), 1.0, D['pine'], D['berry'], 110, .5, 2, .24); return k.one()
def roofbay(L0=10.):
    k = K.Kit('roof', seed=6); g = np.random.default_rng(1); ln = math.hypot(23.6, 8.2); n = 46; an = math.atan2(8.2, 23.6)
    for s in (1, -1):
        for i in range(n): u = (i + .5) / n; k.add(D['timberd'] if i % 4 else D['timber'], box(ln / n - .02, L0, .05), TR((s * 23.6 * (1 - u), 0, 20.15 + 8.2 * u), (0, s * an, 0)), tv=.28)
        for u in (.12, .32, .52, .72, .9): k.add(D['timber'], box(.32, L0, .3), TR((s * 23.6 * (1 - u), 0, 20.15 + 8.2 * u - .22), (0, s * an, 0)), bevel=.03)
        k.add(D['snow'], box(ln, L0, .3), TR((s * 11.8, 0, 24.5), (0, s * an, 0))) if False else None
    k.add(D['timber'], box(.4, L0, .5, (0, 0, 28.0)), bevel=.03); return k.one()
def column():
    """Nave column 20 m: chamfered timber on an iron shoe, brass bands, carved brackets."""
    k = K.Kit('column', seed=7); a = .36; p = np.array([(a, a * .6), (a * .6, a), (-a * .6, a), (-a, a * .6), (-a, -a * .6), (-a * .6, -a), (a * .6, -a), (a, -a * .6)])
    for z0, z1 in ((0, 5.), (5., 10.), (10., 15.), (15., 20.)): k.add(D['timber'], prism(p, z1 - z0, z0), bevel=.02, rest=2)
    k.add(D['soot'], lathe([(.62, 0), (.62, .12), (.52, .2), (.5, .7), (.44, .76)], 8), RZ(pi / 8), bevel=.02); k.add(D['brass'], lathe([(.47, .76), (.49, .8), (.47, .86)], 8, cap=False), RZ(pi / 8))
    for z in (2.6, 5., 10., 15.): k.add(D['brass'], lathe([(.405, z - .09), (.42, z - .05), (.42, z + .05), (.405, z + .09)], 8, cap=False), RZ(pi / 8) @ TR(), smooth=20)
    return k.one()
def frostpane():
    """Tall window glass: leaded, half frozen, lit by moon."""
    n = 'RAIL_moonpane'
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = M.T(nt); p = t.n('ShaderNodeTexCoord').outputs['Object']; f = t.rng(t.noise(p, .55, 6, .68), .42, .66); a = t.n('ShaderNodeBsdfTransparent', {'Color': (.82, .92, 1, 1)}); b = t.n('ShaderNodeEmission', {'Color': t.mix(t.noise(p, 1.4, 4), M.rgb('#2f5fc0'), M.rgb('#9cc4ff')), 'Strength': 2.0}); x = t.n('ShaderNodeMixShader', {0: t.m('ADD', .15, t.m('MULTIPLY', f, .6)), 1: a.outputs[0], 2: b.outputs[0]}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(x.outputs[0], o.inputs[0]); m.use_transparent_shadow = True; return m
def tallwindow(k, W, w, h, n=3, rows=8):
    """Leaded arched window in a W frame (x along, y up, z into the hall)."""
    P = T.arch(w, h, 18); T.frame_path(k, D['timberd'], P, W @ TR((0, 0, .05)), .28, .34, bevel=.03); T.frame_path(k, D['brass'], T.arch(w - .3, h - .15, 18), W @ TR((0, 0, .16)), .05, .06, bevel=.01)
    for i in range(1, n + 1): x = -w / 2 + i * w / (n + 1); zt = h - w / 2 + math.sqrt(max(0, (w / 2)**2 - x * x)); k.add(D['timberd'], box(.13, zt, .16, (x, zt / 2, 0)), W, bevel=.02)
    for j in range(1, rows): y = j * (h - w * .35) / rows; k.add(D['timberd'], box(w, .09 if j % 2 else .15, .12, (0, y, 0)), W, bevel=.015)
    for r in (.25, .44): k.add(D['timberd'], torus(w * r, .05, 40, 6), W @ TR((0, h - w / 2, 0)), smooth=60)
    k.add(D['moonpane'], prism(P, .01, -.06), W, tint=1.); K.snow_ledge(k, D['snow'], w, .3, .16, W @ TR((0, .16, .10)) @ RX(-pi / 2), seed=int(w * 10), cover=.7, res=.12)
def wallbay():
    """-X side bay, 10 m long, wall plane x=0, hall towards +x: moonlit window over a mail gallery."""
    k = K.Kit('wallbay', seed=8); W = np.array([[0, 0, 1., 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]); w, h, z0 = 4.6, 12.4, 6.6; K.holed(k, D['plaster'], [(-5, 0), (5, 0), (5, 20.3), (-5, 20.3)], T.arch(w, h, 18) + (0, z0), .3, W @ TR((0, 0, -.15)), .02); tallwindow(k, W @ TR((0, z0, 0)), w, h)
    for y in (-4.9, 4.9, -2.9, 2.9): k.add(D['timber'], box(.28, 14, .2, (y, 12.6, .06)), W, bevel=.025)
    for y in (5.9, 12.5, 19.6): [k.add(D['timber'], box(2.4 if y < 19 else 10, .28, .22, (q, y, .06)), W, bevel=.025) for q in ((-3.75, 3.75) if y < 19 else (0,))]
    for i in range(24): k.add(D['timberd'] if i % 3 else D['timber'], box(.40, 5.2, .06, (-4.8 + i * .417, 2.6, .02)), W, bevel=.01, tv=.2)
    # gallery walk
    for i in range(7): k.add(D['wood'], box(.33, 10, .06, (.2 + i * .34, 0, 5.4)), bevel=.01, tv=.2)
    k.add(D['timber'], box(.22, 10, .34, (2.42, 0, 5.28)), bevel=.03); k.add(D['brass'], box(.02, 10, .04, (2.545, 0, 5.36)), bevel=.006); rail(k, TR((2.38, 0, 5.43)) @ RZ(pi / 2), 10., .7, .2)
    for y in (-3.3, 0, 3.3): k.add(D['timberd'], prism(np.vstack([[(0, 0), (2.3, 0), (2.3, -.14)], arc(1.9, pi / 2, pi, 9, (2.1, -2.1))[1:], [(0, -2.3)]]), .2, -.1), TR((.05, y, 5.35)) @ XZ, bevel=.02)
    for y in (-3.8, 3.8): lamp(k, TR((1.6, y, 5.34)), .9, .22); T.lantern(k, D, TR((.45, y * .92, 8.4)), .34); k.add(D['brass'], tube([(.1, y * .92, 8.2), (.3, y * .92, 8.5), (.45, y * .92, 8.4)], .02, 6))
    k.add(D['copper'], tube([(.28, -5, 6.05), (.28, 5, 6.05)], .10, 12), smooth=60); k.add(D['copper'], tube([(.34, -5, 5.78), (.34, 5, 5.78)], .05, 10), smooth=60); [k.add(D['brass'], lathe([(.12, -.05), (.12, .05)], 14), TR((.28, y, 6.05)) @ RX(pi / 2), bevel=.01) for y in (-2.5, 2.5)]; return k.one()
def gallerybay(v=0, H=3.8, ground=False):
    """+X side gallery bay, 10 m long, front edge x=0, depth 8 (+x), floor at z=0 for elves. v picks what stands on it."""
    k = K.Kit(f'gallery{v}' + 'g' * ground, seed=20 + v); g = np.random.default_rng(v); wd = D['wood']
    if not ground: [k.add((wd, D['woodd'], D['varnish'])[i % 3], box(.40, 10, .07, (.2 + i * .41, 0, -.035)), tv=.2) for i in range(20)]
    if not ground: k.add(D['timber'], box(.34, 10, .5, (.05, 0, -.28)), bevel=.035); k.add(D['timberd'], box(.08, 10, .16, (-.15, 0, -.2)), bevel=.02); k.add(D['brass'], box(.03, 10, .05, (-.20, 0, -.08)), bevel=.008); [k.add(D['timberd'], box(8, .2, .26, (4.1, y, -.2)), bevel=.02) for y in np.linspace(-4.2, 4.2, 6)]
    if not ground: rail(k, TR((.02, 0, 0)) @ RZ(pi / 2), 10., .7, .17)
    k.add(D['plasterw'], box(.1, 10, H, (8.0, 0, H / 2))); [k.add(D['timber'], box(.2, .22, H, (7.9, y, H / 2)), bevel=.02) for y in np.linspace(-5, 5, 5)]
    for s in (() if ground else (1, -1)): k.add(D['timberd'], prism(np.vstack([[(0, 0), (1.9, 0), (1.9, -.12)], arc(1.5, pi / 2, pi, 9, (1.7, -1.7))[1:], [(0, -1.9)]]), .2, -.1), TR((.05, s * 4.9, -.5)) @ np.diag([1, -1. * s, 1, 1]) @ YZ, bevel=.02)
    for y in (-3.3, 0, 3.3): lamp(k, TR((1.7, y, H - .5)), .75, .24, ('greend', 'wheel', 'blue')[(v + int(y)) % 3])
    for y in (-2.5, 2.5): lamp(k, TR((5., y, H - .5)), .6, .24)
    P = np.vstack([T.swag((-.22, -5 + i * 2.5, -.1), (-.22, -2.5 + i * 2.5, -.1), .42, 9)[(0 if i == 0 else 1):] for i in range(4)]); T.garland(k, D, P + ((0, 0, H) if ground else (0, 0, 0)), .10, 200, v, 3.2, 3., bulb_r=.026) if not ground else None
    if v == 0:      # toy shelves and a work table
        for y in (-3.4, 0, 3.4): toyshelf(k, TR((7.75, y, 0)) @ RZ(-pi / 2), 3.0, 2.6, seed=int(y * 3) + 11)
        table(k, TR((3.4, -2.2, 0), (0, 0, 1.6)), 1, seed=2); table(k, TR((3.6, 2.4, 0), (0, 0, 1.5)), 0, seed=5); heap(k, .8, 14, TR((1.1, 3.9, 0)), 3)
    elif v == 1:      # stacked parcels and sorting desks
        for y in (-3.6, -1.2, 1.2, 3.6): heap(k, 1.1, 26, TR((6.6, y, 0)), int(y * 5) + 30)
        [heap(k, .6, 8, TR((1.0, y, 0)), int(y * 7) + 50) for y in (-4., .4, 2.6)]; table(k, TR((3.6, 0, 0), (0, 0, 1.57)), 2, seed=8)
        for i in range(3): G.sack(k, TR((2. + i * .5, -4.2, 0)), .7, i)
    else:      # lit round windows, machine, spools
        for y in (-3., 0, 3.): W = np.array([[0, 0, -1., 7.9], [1, 0, 0, y], [0, 1, 0, 1.7], [0, 0, 0, 1]]); k.add(D['winglow'], prism(arc(.62, 0, tau, 25)[:-1], .02), W); T.frame_path(k, D['brass'], arc(.62, 0, tau, 25)[:-1], W @ TR((0, 0, .05)), .09, .1, bevel=.015); [k.add(D['timberd'], box(1.24, .05, .05, (0, 0, .04)), W @ RZ(q), bevel=.01) for q in (0, pi / 2)]
        spools(k, TR((6.6, -4.2, 0)), 6); spools(k, TR((6.6, 1.6, 0)), 5, 3); table(k, TR((4.2, 1.6, 0), (0, 0, 1.5)), 1, seed=9); heap(k, .7, 10, TR((1.1, -1.6, 0)), 77)
        k.add(D['copper'], lathe([(.7, 0), (.72, .1), (.72, 1.3), (.5, 1.7), (.2, 1.85), (.16, 3.2)], 30, cap=False), TR((5.6, -1.6, 0)), smooth=50); [k.add(D['brass'], lathe([(.735, z - .03), (.75, z), (.735, z + .03)], 30, cap=False), TR((5.6, -1.6, 0)), smooth=60) for z in (.15, .7, 1.25)]
    return k.one()
# ---------- furniture ----------
def roll(k, m, L, r, mat):
    """Paper roll along local x."""
    q = m @ RY(pi / 2); k.add(mat, lathe([(r, -L / 2), (r, L / 2)], 18, cap=False), q, smooth=40, tint=1.); k.add(D['paper'], ring(r * .995, r * .25, L * .998, 18, -L / 2 * .998), q, smooth=30); k.add(D['wood'], cyl(r * .24, L + .14, 8, z0=-L / 2 - .07), q)
def table(k, m, v=0, seed=0):
    """Elf wrapping table 1.5 x .75, .6 high, with rolls, ribbons, tools, half-wrapped gifts."""
    g = np.random.default_rng(seed); wd = (D['wood'], D['varnish'], D['woodp'])[v % 3]; pp = G.papers(); rb = [G.ribbon(q) for q in ('green', 'teal', 'cream', 'plum', 'copper', 'navy', 'silver', 'pink')]
    for i in range(5): k.add(wd, box(1.5, .146, .045, (0, -.30 + i * .15, .585)), m, bevel=.007, tv=.18)
    for a in (-.66, .66): [k.add(D['woodd'], box(.075, .075, .56, (a, b, .28)), m, bevel=.01) for b in (-.3, .3)]; k.add(D['woodd'], box(.05, .6, .06, (a, 0, .14)), m, bevel=.008)
    k.add(D['woodd'], box(1.4, .6, .03, (0, 0, .17)), m, bevel=.006); k.add(D['woodd'], box(1.36, .03, .10, (0, -.31, .52)), m, bevel=.006)
    for i in range(3): roll(k, m @ TR((g.uniform(-.08, .08), -.18 + i * .17, .25)), 1.0, .06 + .012 * (i % 2), pp[int(g.integers(18))])
    for s in (-1, 1): k.add(D['brass'], tube([(s * .70, .33, .6), (s * .70, .33, 1.32)], .014, 7), m)
    for j in range(2): roll(k, m @ TR((0, .33, .82 + j * .24)), 1.24, .065, pp[int(g.integers(18))])
    n = 9; k.add(D['brass'], tube([(-.70, .33, 1.26), (.70, .33, 1.26)], .009, 6), m)
    for i in range(n): c = rb[int(g.integers(8))]; q = m @ TR((-.58 + i * .145, .33, 1.26)) @ RY(pi / 2); k.add(c, lathe([(.055, -.02), (.055, .02)], 16, cap=False), q, smooth=30); k.add(D['woodp'], ring(.068, .02, .006, 16, .022), q); k.add(D['woodp'], ring(.068, .02, .006, 16, -.028), q); k.add(c, G.ribbon_loop(np.c_[np.linspace(0, .22, 8), 0 * np.arange(8), .012 * np.sin(np.arange(8))], .03, 0), m @ TR((-.58 + i * .145, .275, 1.24)) @ RY(pi / 2) @ RX(0))
    pi_ = pp[int(g.integers(18))]; k.add(pi_, K.surf(lambda u, w: np.c_[(u - .5) * .7, (w - .5) * .5, .610 + .02 * np.sin(u * 7 + 1) * np.sin(w * 5) + .09 * np.clip(u - .82, 0, 1) * 5 * (u > .8)], 16, 10), m @ TR((.02, -.05, 0), (0, 0, .15)), smooth=180, tint=1.)
    i_ = int(g.integers(len(LIB))); put(k, i_, m @ TR((-.02, -.02, .625), (0, 0, .3)), .9); put(k, i_ + 5, m @ TR((-.55, -.05, .61), (0, 0, 1.)), .8); put(k, i_ + 9, m @ TR((.52, .08, .61), (0, 0, 2.)), .75)
    k.add(D['steel'], prism([(0, -.006), (.12, -.012), (.13, 0), (.12, .012), (0, .006)], .004), m @ TR((.30, -.26, .612), (0, 0, .4)), bevel=.001); k.add(D['steel'], prism([(0, -.006), (.12, -.012), (.13, 0), (.12, .012), (0, .006)], .004), m @ TR((.30, -.26, .616), (0, 0, .75)), bevel=.001); [k.add(D['red'], torus(.022, .005, 14, 5), m @ TR((.28 - .02 * a, -.285 + .02 * a, .616)), smooth=180) for a in (0, 1)]
    k.add(D['brass'], tube(spline([(.66, .30, .6), (.68, .28, .95), (.62, .16, 1.10), (.52, .06, 1.02)], 14), .010, 7), m, smooth=180); q = m @ TR((.50, .04, .99), (.5, -.4, 0)); k.add(D['greend'], lathe([(.10, -.03), (.09, .01), (.05, .05), (.02, .07)], 18, cap=False), q, smooth=60); k.add(D['lampglow'], sph(.035, 10, 7), q @ TR((0, 0, -.005)), smooth=180); k.add(D['wood'], lathe([(.15, .0), (.13, .02)], 3), m @ TR((-.3, -.62, .33))) if False else stool(k, m @ TR((g.uniform(-.3, .3), -.66, 0)))
def stool(k, m, h=.34):
    k.add(D['varnish'], lathe([(.13, h - .03), (.15, h - .015), (.15, h), (.13, h + .012), (0, h + .008)], 20), m, bevel=.004)
    for i in range(3): a = i / 3 * tau + .4; k.add(D['woodd'], tube([(.09 * math.cos(a), .09 * math.sin(a), h - .03), (.14 * math.cos(a), .14 * math.sin(a), 0)], [.016, .012], 7), m)
def spools(k, m, n=6, seed=0):
    """Rack of standing paper rolls and big ribbon drums."""
    g = np.random.default_rng(seed); pp = G.papers(); k.add(D['woodd'], box(n * .26 + .2, .7, .12, (0, 0, .06)), m, bevel=.015)
    for i in range(n): h = g.uniform(1.1, 1.7); k.add(pp[int(g.integers(18))], lathe([(.10, .12), (.10, h)], 18, cap=False), m @ TR(((i - n / 2 + .5) * .26, .12, 0), (g.uniform(-.03, .03), g.uniform(-.04, .04), 0)), smooth=40, tint=1.); k.add(D['paper'], ring(.10, .03, .004, 18, h), m @ TR(((i - n / 2 + .5) * .26, .12, 0)))
    for i in range(3): c = G.ribbon(('teal', 'green', 'copper', 'plum', 'navy', 'cream')[(i + seed) % 6]); q = m @ TR(((i - 1) * .5, -.22, .34)) @ RX(pi / 2); k.add(c, lathe([(.18, -.10), (.18, .10)], 24, cap=False), q, smooth=30); [k.add(D['varnish'], ring(.22, .03, .02, 24, z), q, bevel=.004) for z in (-.12, .10)]
TOYS = ('teddy', 'ball', 'drum', 'top', 'train', 'house', 'boat', 'blocks', 'nut', 'horse')
def toy(k, kind, m, s=.3, seed=0):
    g = np.random.default_rng(seed); q = lambda *a: m @ TR(*a); col = [D[c] for c in ('red', 'blue', 'green', 'cream', 'toyy', 'toyt')]; c0, c1, c2 = [col[i] for i in g.permutation(6)[:3]]
    if kind == 'teddy':
        f = D['plush']; k.add(f, sph(.26 * s, 14, 10, (1, .85, 1.15)), q((0, 0, .32 * s)), smooth=180); k.add(f, sph(.21 * s, 14, 10), q((0, -.02 * s, .74 * s)), smooth=180); k.add(D['cream'], sph(.09 * s, 10, 7), q((0, -.19 * s, .69 * s)), smooth=180); k.add(D['grease'], sph(.03 * s, 8, 6), q((0, -.275 * s, .71 * s)), smooth=180)
        for a in (-1, 1): k.add(f, sph(.08 * s, 10, 7, (1, .6, 1)), q((a * .17 * s, 0, .91 * s)), smooth=180); k.add(D['grease'], sph(.022 * s, 8, 6), q((a * .08 * s, -.195 * s, .79 * s)), smooth=180); k.add(f, sph(.09 * s, 10, 7, (1, 1, 2)), q((a * .27 * s, -.06 * s, .42 * s), (0, a * -.6, 0)), smooth=180); k.add(f, sph(.10 * s, 10, 7, (1, 2., 1)), q((a * .16 * s, -.2 * s, .10 * s)), smooth=180)
        G.bow(k, G.ribbon(('teal', 'green', 'plum')[seed % 3]), q((0, -.16 * s, .52 * s)) @ RX(pi / 2), .14 * s, .06 * s, 2, 2, seed)
    elif kind == 'ball': [k.add((c0, c1)[i % 2], lathe([(.36 * s * math.sin(t), .36 * s - .36 * s * math.cos(t)) for t in np.linspace(.001, pi - .001, 9)], 3, cap=False, a0=i / 6 * tau, a1=(i + 1) / 6 * tau), m, smooth=180, tint=1.) for i in range(6)]
    elif kind == 'drum': k.add(c0, cyl(.34 * s, .42 * s, 24), q((0, 0, .04 * s)), tint=1.); [k.add(D['gold'], lathe([(.36 * s, z * s), (.36 * s, (z + .07) * s)], 24), m, bevel=.004) for z in (0, .42)]; k.add(D['cream'], cyl(.33 * s, .015 * s, 24), q((0, 0, .49 * s))); [k.add(D['rope'], tube([(.35 * s * math.cos(i * tau / 8), .35 * s * math.sin(i * tau / 8), .06 * s), (.35 * s * math.cos((i + .5) * tau / 8), .35 * s * math.sin((i + .5) * tau / 8), .43 * s)], .008 * s, 4), m) for i in range(8)]; k.add(D['woodp'], tube([(-.3 * s, 0, .53 * s), (.3 * s, .1 * s, .55 * s)], .016 * s, 6), m)
    elif kind == 'top': k.add(c0, lathe([(0, 0), (.03 * s, .05 * s), (.36 * s, .32 * s)], 24), q((0, 0, 0), (.25, .1, 0)), smooth=30); k.add(c1, lathe([(.36 * s, .32 * s), (.2 * s, .46 * s), (.05 * s, .5 * s), (.03 * s, .78 * s), (0, .8 * s)], 24), q((0, 0, 0), (.25, .1, 0)), smooth=40)
    elif kind == 'train': k.add(c0, box(.7 * s, .26 * s, .12 * s, (0, 0, .16 * s)), m, bevel=.006); k.add(c1, cyl(.12 * s, .4 * s, 16), q((-.3 * s, 0, .34 * s)) @ RY(pi / 2), bevel=.004); k.add(c2, box(.24 * s, .26 * s, .38 * s, (.22 * s, 0, .40 * s)), m, bevel=.006); k.add(D['gold'], cyl(.05 * s, .2 * s, 12, .075 * s), q((-.2 * s, 0, .44 * s))); [k.add(D['toyy'], cyl(.1 * s, .05 * s, 14, z0=-.025 * s), q((a * s, b * s, .1 * s)) @ RX(pi / 2), bevel=.003) for a in (-.22, .02, .26) for b in (-.15, .15)]
    elif kind == 'house': k.add(c0, box(.5 * s, .4 * s, .45 * s, (0, 0, .225 * s)), m, bevel=.005); k.add(c1, prism([(-.32 * s, 0), (.32 * s, 0), (0, .32 * s)], .48 * s, -.24 * s), q((0, 0, .45 * s)) @ RX(pi / 2), bevel=.005); [k.add(D['winglow'], box(.11 * s, .01 * s, .12 * s, (a * s, -.2 * s, b * s)), m) for a in (-.13, .13) for b in (.12, .32)]; k.add(D['brick'], box(.07 * s, .07 * s, .2 * s, (.15 * s, 0, .66 * s)), m, bevel=.004)
    elif kind == 'boat': k.add(c0, prism(np.vstack([arc(.4 * s, 0, 0, 1), [(.1 * s, .15 * s), (-.35 * s, .13 * s), (-.35 * s, -.13 * s), (.1 * s, -.15 * s)]]), .16 * s), m, bevel=.01); k.add(D['woodp'], tube([(0, 0, .1 * s), (0, 0, .9 * s)], .014 * s, 6), m); k.add(D['cream'], prism([(.02 * s, .22 * s), (.33 * s, .24 * s), (.02 * s, .86 * s)], .006 * s), m @ RX(pi / 2)); k.add(c1, prism([(-.02 * s, .22 * s), (-.28 * s, .24 * s), (-.02 * s, .74 * s)], .006 * s), m @ RX(pi / 2))
    elif kind == 'blocks': [k.add(col[i % 6], box(.24 * s, .24 * s, .24 * s, (0, 0, .12 * s)), q((x * s, y * s, z * s), (0, 0, g.uniform(-.3, .3))), bevel=.006, tint=1.) for i, (x, y, z) in enumerate(((-.2, 0, 0), (.08, .02, 0), (.34, -.04, 0), (-.06, 0, .24), (.2, 0, .24), (.06, 0, .48)))]
    elif kind == 'nut':
        k.add(D['grease'], cyl(.16 * s, .05 * s, 14), m); [k.add(c0, cyl(.055 * s, .32 * s, 10), q((a * .075 * s, 0, .05 * s))) for a in (-1, 1)]; k.add(c1, lathe([(.14 * s, .36 * s), (.16 * s, .5 * s), (.13 * s, .68 * s)], 16), m, bevel=.004); [k.add(c1, cyl(.04 * s, .3 * s, 8), q((a * .18 * s, 0, .38 * s), (0, a * .12, 0))) for a in (-1, 1)]; k.add(D['woodp'], cyl(.09 * s, .16 * s, 14), q((0, 0, .69 * s)), bevel=.004); k.add(D['grease'], lathe([(.10 * s, .84 * s), (.115 * s, 1.02 * s), (.05 * s, 1.07 * s), (0, 1.07 * s)], 14), m, smooth=50); k.add(D['cream'], box(.07 * s, .02 * s, .09 * s, (0, -.09 * s, .72 * s)), m, bevel=.003); K.rivets(k, D['gold'], [(0, -.155 * s, z * s) for z in (.44, .52, .6)], (0, -1, 0), .014 * s, m)
    else:
        k.add(c0, sph(.17 * s, 12, 8, (1.9, .85, 1)), q((0, 0, .52 * s)), smooth=180); k.add(c0, tube([(-.2 * s, 0, .56 * s), (-.34 * s, 0, .82 * s), (-.44 * s, 0, .84 * s), (-.52 * s, 0, .74 * s)], [.11 * s, .085 * s, .075 * s, .05 * s], 10), m, smooth=180); [k.add(c0, tube([(a * s, b * s, .5 * s), (a * 1.3 * s, b * 1.3 * s, .14 * s)], .035 * s, 7), m) for a in (-.22, .22) for b in (-.08, .08)]
        for b in (-1, 1): a = np.linspace(-1.0, 1.0, 12); k.add(c1, tube(np.c_[.62 * s * np.sin(a), np.full(12, b * .13 * s), .68 * s - .62 * s * np.cos(a)], .026 * s, 6), m, smooth=180)
        k.add(D['toyy'], sph(.1 * s, 10, 6, (1., 1.2, .4)), q((.03 * s, 0, .70 * s)), smooth=180); k.add(c1, tube([(.3 * s, 0, .58 * s), (.42 * s, 0, .5 * s), (.44 * s, 0, .3 * s)], [.03 * s, .045 * s, .01 * s], 7), m, smooth=180)
def toyshelf(k, m, w=3., h=2.6, rows=5, seed=0):
    """Shelf of toys, back at y=0, front towards -y."""
    g = np.random.default_rng(abs(seed)); d = .42; wd = (D['varnish'], D['greend'], D['wood'])[abs(seed) % 3]; k.add(D['woodd'], box(w, .03, h, (0, -.015, h / 2)), m)
    for s in (-1, 1): k.add(wd, box(.06, d, h, (s * w / 2, -d / 2, h / 2)), m, bevel=.01)
    k.add(wd, box(w + .2, d + .08, .1, (0, -d / 2, h + .03)), m, bevel=.02)
    for j in range(rows):
        z = .06 + j * (h - .1) / rows; k.add(wd, box(w, d, .035, (0, -d / 2, z)), m, bevel=.006); x = -w / 2 + .2; hh = (h - .1) / rows - .06
        while x < w / 2 - .16: s = min(hh, g.uniform(.30, .46)); toy(k, TOYS[int(g.integers(10))], m @ TR((x, -d / 2 - .02, z + .018), (0, 0, g.uniform(-.5, .5))), s, int(g.integers(999))); x += s * g.uniform(.85, 1.15)
def cart(k, m, seed=0, load=1):
    """Four-wheeled mail cart, 1.3 x .75."""
    g = np.random.default_rng(seed); k.add(D['woodd'], box(1.3, .74, .06, (0, 0, .34)), m, bevel=.01); [k.add(D[('blue', 'red', 'greend')[seed % 3]] if i % 2 else D['varnish'], box(1.3, .03, .085, (0, s * .36, .44 + i * .11)), m, bevel=.006, tv=.15) for i in range(3) for s in (-1, 1)]; [k.add(D['varnish'], box(.05, .05, .44, (a, b, .52)), m, bevel=.008) for a in (-.62, 0, .62) for b in (-.36, .36)]; k.add(D['varnish'], box(.03, .72, .32, (.64, 0, .54)), m, bevel=.006)
    for a in (-.42, .42):
        for b in (-.42, .42): q = m @ TR((a, b, .19)) @ RX(pi / 2); k.add(D['soot'], ring(.19, .165, .04, 22, -.02), q, bevel=.004); [k.add(D['wheel'], box(.16, .022, .02, (.085, 0, 0)), q @ RZ(i / 8 * tau), bevel=.003) for i in range(8)]; k.add(D['brass'], cyl(.035, .06, 12, z0=-.03), q, bevel=.003)
        k.add(D['soot'], cyl(.018, .84, 8, z0=-.42), m @ TR((a, 0, .19)) @ RX(pi / 2))
    k.add(D['brass'], tube([(-.66, -.2, .4), (-1.05, -.2, .72), (-1.05, .2, .72), (-.66, .2, .4)], .014, 7), m, smooth=60)
    if load == 1: heap(k, .62, 16, m @ TR((0, 0, .37)), seed + 5, .95, lambda x, y: abs(y) < .26 and abs(x) < .5)
    else: [G.sack(k, m @ TR((x, y, .37), (0, 0, x * 9)), .52, i + seed) for i, (x, y) in enumerate(((-.38, .02), (.05, -.12), (.42, .08), (.02, .18)))]
