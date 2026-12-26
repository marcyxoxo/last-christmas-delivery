"""Builds the four winged horses from the CC BY horses in downloads/. run.py cpu -- -P build_horses.py -- [breed ...]"""
import bpy, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
from lcd import core as C, mat as M
from sky import kit as K, horse_mats as HM
from sky.kit import nz, ss, TAU
NEAR = -1     # the side of the neck that carries the fuller mane (camera side when travelling left to right)
class Acc:
    """Collects many small pieces with attributes and weights into one mesh."""
    def __init__(s): s.v = []; s.f = []; s.a = {}; s.w = []; s.n = 0; s.mi = []
    def add(s, v, f, w, mat=0, **at):
        n = len(v); s.v.append(np.asarray(v, float)); s.f += [[i + s.n for i in q] for q in f]; s.mi += [mat] * len(f); s.w += [w] * n if isinstance(w, dict) else list(w)
        for k, x in at.items(): s.a.setdefault(k, []).append(np.broadcast_to(np.asarray(x, float), (n,) + np.asarray(x).shape[1:]) if np.ndim(x) else np.full(n, float(x)))
        s.n += n
    def build(s, name, mats, col, arm, smooth=70):
        uv = np.vstack(s.a.pop('uv')) if 'uv' in s.a else None; o = C.mesh(name, np.vstack(s.v), s.f, c=col, mat=mats, uv=uv, smooth=smooth); me = o.data; me.polygons.foreach_set('material_index', np.array(s.mi, np.int32))
        for k, x in s.a.items(): C.attr(me, k, np.concatenate(x))
        skin(o, s.w, arm); return o
def skin(o, weights, arm):
    by = {}
    for i, w in enumerate(weights):
        for b, x in w.items():
            if x > .004: by.setdefault(b, {}).setdefault(round(x, 3), []).append(i)
    for b, d in by.items():
        g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
        for x, ids in d.items(): g.add(ids, x, 'REPLACE')
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm; o.parent = arm
def mixw(a, b, t):
    r = {k: x * (1 - t) for k, x in a.items()}
    for k, x in b.items(): r[k] = r.get(k, 0) + x * t
    return r
def import_horse(k):
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    bpy.ops.import_scene.gltf(filepath=C.ROOT + f'/downloads/horse_{k}/{k}.glb')
    for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE' and not o.name.startswith('SKY')][0]; body = [o for o in bpy.data.objects if '_Horse_Body' in o.name and not o.name.startswith('SKY')][0]; return arm, body
def clips(arm, out, k):
    bones = [b.name for b in arm.data.bones]; out[k + '/bones'] = np.array(bones); out[k + '/parent'] = np.array([bones.index(b.parent.name) if b.parent else -1 for b in arm.data.bones]); out[k + '/M'] = np.array([[list(r) for r in b.matrix_local] for b in arm.data.bones])
    for a in list(bpy.data.actions):
        fc = {(f.data_path, f.array_index): f for f in a.layers[0].strips[0].channelbags[0].fcurves}; n = max(len(f.keyframe_points) for f in fc.values()); fr = np.linspace(a.frame_range[0], a.frame_range[1], n); Q = np.zeros((n, len(bones), 4)); Q[..., 0] = 1; L = np.zeros((n, 3))
        for (dp, i), f in fc.items():
            v = np.array([f.evaluate(x) for x in fr]); b = bones.index(dp.split('"')[1])
            if dp.endswith('quaternion'): Q[:, b, i] = v
            elif dp.endswith('location'): L[:, i] = v
        c = a.name.split('.')[0]; out[f'{k}/{c}/q'] = K.nz(Q); out[f'{k}/{c}/loc'] = L; out[f'{k}/{c}/len'] = a.frame_range[1]
def body_mesh(k, src, arm, col, S):
    """Welded coat, bigger eyes, painted materials. Returns object plus helpers for skinning other parts."""
    me = src.data; v = C.co(me); npl = len(me.polygons); mi = np.empty(npl, int); me.polygons.foreach_get('material_index', mi); lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); cl = np.empty(len(me.loops) * 4, np.float32); me.color_attributes['Color'].data.foreach_get('color', cl); cl = cl.reshape(-1, 4); nm = [m.name.split('.')[0] for m in me.materials]
    tint = np.zeros((len(v), 4)); cnt = np.zeros(len(v)); np.add.at(tint, lv, cl); np.add.at(cnt, lv, 1); tint /= np.maximum(cnt, 1)[:, None]; gn = [g.name for g in src.vertex_groups]; W = [{gn[g.group]: g.weight for g in x.groups} for x in me.vertices]
    keep = np.array([n != 'Hair' for n in nm])[mi]; f = np.array([list(p.vertices) for p in me.polygons], object); f = [list(q) for q, kk in zip(f, keep) if kk]; fm = [nm[i] for i, kk in zip(mi, keep) if kk]; key = {}; mp = np.arange(len(v)); isc = np.zeros(len(v), bool)
    for q, n in zip(f, fm):
        if n == 'Coat': isc[q] = True
    for i in np.where(isc)[0]:
        kk = tuple(np.round(v[i], 5)); j = key.setdefault(kk, i); mp[i] = j
    grp = {}; 
    for i in np.where(isc)[0]: grp.setdefault(mp[i], []).append(i)
    for j, ids in grp.items(): tint[j] = tint[ids].mean(0)
    F = []; FM = []; seen = set()
    for q, n in zip(f, fm):
        q = [int(mp[i]) for i in q]
        if len(set(q)) < 3: continue
        s = tuple(sorted(q))
        if s in seen: continue
        seen.add(s); F.append(q); FM.append(n)
    used = np.unique(np.concatenate([np.array(q) for q in F])); re = -np.ones(len(v), int); re[used] = np.arange(len(used)); F = [[int(re[i]) for i in q] for q in F]; V = v[used]; tint = tint[used]; W = [W[i] for i in used]
    ev = np.zeros(len(V), bool); hv = np.zeros(len(V), bool)
    for q, n in zip(F, FM):
        if n == 'Eye_Brown': ev[q] = True
        if n in ('Hoof', 'Hoof_Light', 'Sole', 'Shoe'): hv[q] = True
    eyeP = np.zeros((len(V), 3)); V0 = V.copy()
    for sd in (1, -1):
        e = ev & (V0[:, 0] * sd > 0); c = V0[e].mean(0); r = (V0[e].max(0) - V0[e].min(0)).max() / 2; g = nz([sd * .9, -.4, .12]); x = nz(np.cross((0, 0, 1), g)) * -sd; y = np.cross(g, x) * (-sd); y = y if y[2] > 0 else -y; eyeP[e] = (V0[e] - c) @ np.stack([x, y, g], 1) / r; d = np.linalg.norm(V0 - c, axis=1); w = 1 - ss(r * 1.05, r * 2.7, d); V = V + (V0 - c) * (w * .30)[:, None]; S['eye'] = S.get('eye', []) + [c.tolist()]
        V[e] += g * r * .02
    if k == 'friesian': tint[:, :3] = tint[:, :3] * .45 + np.array([.040, .046, .078]); 
    if k == 'bay': tint[:, :3] = tint[:, :3] * 1.45 + np.array([.012, .008, .014])
    if k == 'arabian': tint[:, :3] = np.clip(tint[:, :3], 0, 1)**.92 * 1.12 + np.array([.01, .012, .02])
    if k == 'palomino': tint[:, :3] = tint[:, :3] * [1.12, 1.08, 1.05] + .01
    wl = ss(.34, .10, V[:, 2] - V[:, 2].min()) * (k != 'friesian') * .55; tint[:, :3] = tint[:, :3] * (1 - wl[:, None]) + np.array({'arabian': [.62, .63, .68], 'friesian': [.05, .05, .08], 'palomino': [.8, .72, .6], 'bay': [.34, .27, .24]}[k]) * wl[:, None]   # frosted lower legs
    o = C.mesh(f'SKY_{k}_body', V, F, c=col, smooth=180); m2 = o.data; mats = [HM.coat(k), M.paint(f'SKY_hoof_{k}', {'arabian': '#4b4650', 'friesian': '#2a2a35', 'palomino': '#a98f72', 'bay': '#4a3b38'}[k], stroke=20, rough=.4, kind='brushed', kscale=.4, bump=.25), M.P('iron', suffix='sky_shoe'), M.paint('SKY_lash', '#140d10', stroke=30, rough=.6), HM.eye(k)]
    for m in mats: m2.materials.append(m)
    ix = dict(Coat=0, Hoof=1, Hoof_Light=1, Sole=1, Shoe=2, Lash=3, Eye_Brown=4); m2.polygons.foreach_set('material_index', np.array([ix[n] for n in FM], np.int32)); tint[:, 3] = 1; C.attr(m2, 'tint', np.clip(tint, 0, 1), 'FLOAT_COLOR'); C.attr(m2, 'eyeP', eyeP, 'FLOAT_VECTOR'); skin(o, W, arm)
    co = [q for q, n in zip(F, FM) if n == 'Coat']; tree = K.bvh(o, co); kd = KDTree(len(V)); ci = np.unique(np.concatenate([np.array(q) for q in co]))
    for i in ci: kd.insert(Vector(V[i]), int(i))
    kd.balance()
    def near(p, n=3):
        r = kd.find_n(Vector(p), n); s = sum(1 / (d + 1e-4) for _, _, d in r); w = {}
        for _, i, d in r:
            for b, x in W[i].items(): w[b] = w.get(b, 0) + x / (d + 1e-4) / s
        t = sum(w.values()); return {b: x / t for b, x in w.items()}
    return o, tree, near
def lock(path, w, th=.35, nu=8, lobes=3, up=(1, 0, 0), sharp=1.6, twist=.6, seed=0.):
    """One painted hair lock: flattened, grooved tube that swells and tapers to a point. Returns verts, faces, uv."""
    k = len(path); t = np.linspace(0, 1, k); pr = np.power(np.clip(np.sin(np.pi * np.clip(t * .80 + .2, 0, 1)), 0, 1), 1 / sharp); pr = pr * (.55 + .45 * ss(0, .25, t)); pr[-1] = .02; a = np.linspace(0, TAU, nu, endpoint=False); g = 1 + .16 * np.cos(a * lobes + seed); sec = np.stack([np.cos(a) * g, np.sin(a) * th * g], 1); v, f = K.tube(path, w * pr + 1e-5, up=up, caps=True, prof=sec, twist=twist)
    return v, f, np.stack([np.tile(np.arange(nu) / nu, k), np.repeat(t, nu)], 1)
def half_width(tree, sd, y, z):
    h = tree.ray_cast(Vector((sd * 1.2, y, z)), Vector((-sd, 0, 0)), 1.2); return abs(h[0].x) if h[0] is not None else .0
def crest(tree, y):
    h = tree.ray_cast(Vector((0, y, 3)), Vector((0, 0, -1)), 3); return h[0].z if h[0] is not None else np.nan
def build(k, scene_c):
    arm, src = import_horse(k); C.log(k, 'import'); S = {}; clips(arm, CL, k)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    arm.animation_data_clear(); arm.name = f'SKY_{k}_rig'; arm.data.name = arm.name
    col = C.coll(f'HORSE_{k}'); [c.objects.unlink(arm) for c in list(arm.users_collection)]; col.objects.link(arm)
    for pb in arm.pose.bones: pb.custom_shape = None; pb.matrix_basis = Matrix()
    o, tree, near = body_mesh(k, src, arm, col, S); bpy.data.objects.remove(src); B0 = {b.name: np.array(b.head_local) for b in arm.data.bones}; NB = []   # new bones: name, parent, head, tail, up
    r = K.rng(abs(hash(k)) % 1000 if False else {'arabian': 1, 'friesian': 2, 'palomino': 3, 'bay': 4}[k])
    # ------------------------------------------------ mane
    hy, ny = B0['Head'][1] - .02, B0['Chest'][1] - .10; ys = np.linspace(hy, ny, 40); zs = np.array([crest(tree, y) for y in ys]); poll = int(np.argmax(np.where(ys < hy + .18, zs, 0))); ys, zs = ys[poll:], zs[poll:]; cr = np.stack([np.zeros(len(ys)), ys, zs], 1); Lc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cr, axis=0), axis=1))]; Lc /= Lc[-1]
    def cpt(s): return np.array([np.interp(s, Lc, cr[:, i]) for i in range(3)])
    lenf = {'arabian': 1., 'friesian': 1.28, 'palomino': 1.1, 'bay': .95}[k]; NS = 7; st = np.linspace(.04, .97, NS)
    def mpath(s, sd, L, n=14, out=.03, back=.2, wob=0., ph=0., lift=.05):
        """Falls over the crest, then down and back along the neck."""
        p0 = cpt(s) + [-sd * .014, 0, -.012]; P = [p0]; y, z = p0[1], p0[2]; t = np.linspace(0, 1, n)[1:]; px = abs(p0[0])
        for q in t:
            dz = L * (q - .10 * (1 - q)) * .93 if q > .12 else -lift * math.sin(q / .12 * 1.57) * .4; yy = y + back * L * q**1.3 + wob * math.sin(q * 5.5 + ph) * q; zz = z - max(dz, -lift) ; hw = half_width(tree, sd, yy, zz) if q > .1 else .02; px = max(px * .55 + (hw + out * (.6 + .9 * q)) * .45, hw + out * (.5 + .8 * q)); P.append(np.array([sd * px, yy, zz]))
        return K.spline(P, n)
    chains = {}; NBm = 3
    for sd in (1, -1):
        for i, s in enumerate(st):
            L = (.36 + .20 * math.sin(math.pi * min(1, s * .9 + .1))) * lenf; p = K.spline(mpath(s, sd, L), NBm + 1); nmz = [f'Mane{i}{"L" if sd > 0 else "R"}{j}' for j in range(NBm)]; chains[sd, i] = nmz; par = max(near(p[0]).items(), key=lambda q: q[1])[0]
            for j in range(NBm): NB.append((nmz[j], par if j == 0 else nmz[j - 1], p[j], p[j + 1], (sd, 0, 0)))
    H = Acc()
    def mane_w(s, sd, tt, root):
        x = np.interp(s, st, np.arange(NS)); i = int(min(x, NS - 2)); fr = x - i; out = []
        for q in tt:
            z = q * NBm - .5; w = {}
            for ii, a in ((i, 1 - fr), (i + 1, fr)):
                c = chains[sd, ii]
                if z < 0: ww = {c[0]: 1.}
                else: j = int(min(z, NBm - 1)); g = ss(0, 1, z - j); ww = {c[j]: 1 - g}; ww[c[min(j + 1, NBm - 1)]] = ww.get(c[min(j + 1, NBm - 1)], 0) + g
                w = {**w, **{b: w.get(b, 0) + y * a for b, y in ww.items()}}
            out.append(mixw(root, w, ss(.0, .22, q)))
        return out
    def add_lock(acc, p, w, wfun, n=None, **kw):
        v, f, uv = lock(p, w, **kw); nu = kw.get('nu', 8); ww = wfun(np.linspace(0, 1, len(p))); acc.add(v, f, [x for x in ww for _ in range(nu)], uv=uv, lk=r.random())
    for sd, cnt in ((NEAR, 74), (-NEAR, 50)):
        for i in range(cnt):
            s = np.clip((i + r.random()) / cnt, 0, 1); lay = r.random(); L = (.34 + .24 * math.sin(math.pi * min(1, s * .9 + .1))) * lenf * r.uniform(.72, 1.18); p = mpath(s, sd, L, out=.016 + .035 * lay, back=r.uniform(.08, .38), wob=r.uniform(.012, .035), ph=r.uniform(0, 6)); w = r.uniform(.017, .034); root = near(p[0]); add_lock(H, p, w, lambda tt, s=s, sd=sd, root=root: mane_w(s, sd, tt, root), seed=r.uniform(0, 6), twist=r.uniform(-.8, .8), th=.42)
        for i in range(cnt // 2):   # loose strands
            s = r.random(); L = (.40 + .22 * math.sin(math.pi * s)) * lenf * r.uniform(.8, 1.25); p = mpath(s, sd, L, out=.05 + .03 * r.random(), back=r.uniform(.05, .5), wob=.04, ph=r.uniform(0, 6)); root = near(p[0]); add_lock(H, p, r.uniform(.004, .008), lambda tt, s=s, sd=sd, root=root: mane_w(s, sd, tt, root), nu=5, lobes=2)
    # roach: short tufts standing along the crest so the parting is never a bare line
    for i in range(90):
        s = r.random(); p0 = cpt(s) + [r.uniform(-.016, .016), 0, -.012]; sd = r.choice([1, -1]); L = r.uniform(.07, .13); p = K.spline([p0, p0 + [sd * .015, .02, L * .5], p0 + [sd * .05, .05 + .03 * r.random(), L * .55], p0 + [sd * .085, .09, L * .2]], 7); w = near(p0); add_lock(H, p, r.uniform(.012, .02), lambda tt, w=w: [w] * len(tt), nu=6)
    # ------------------------------------------------ forelock
    ph = cpt(0); face = [ph]; 
    for q in np.linspace(.2, 1, 5):
        z = ph[2] - .30 * q; h = tree.ray_cast(Vector((0, -3, z)), Vector((0, 1, 0)), 3); face.append(np.array([0, h[0].y - .022, z]))
    fp = K.spline(face, 4); fl = ['Fore0', 'Fore1', 'Fore2']
    for j in range(3): NB.append((fl[j], 'Head' if j == 0 else fl[j - 1], fp[j], fp[j + 1], (0, -1, 0)))
    for i in range(20):
        sx = r.uniform(-1, 1); L = r.uniform(.6, 1.1) * min(1., lenf); p = np.array([np.array([sx * .015 + sx * .055 * q**.8 + .012 * math.sin(q * 6 + i), np.interp(q * L, np.linspace(0, 1, 6), [f[1] for f in face]) - .004 - .012 * r.random(), np.interp(q * L, np.linspace(0, 1, 6), [f[2] for f in face])]) for q in np.linspace(0, 1, 10)]); p[0] += [0, .03, 0]
        def fw(tt):
            o_ = []
            for q in tt: z = q * 3 - .5; j = int(np.clip(z, 0, 2)); g = float(np.clip(z - j, 0, 1)); o_.append(mixw({'Head': 1.}, mixw({fl[j]: 1.}, {fl[min(j + 1, 2)]: 1.}, g), ss(0, .3, q)))
            return o_
        add_lock(H, p, r.uniform(.011, .021), fw, up=(0, -1, 0), nu=7)
    # ------------------------------------------------ tail
    d0, d1 = B0['Tail1'], B0['Tail2']; tl = 1.12 * {'arabian': 1.05, 'friesian': 1.12, 'palomino': 1.1, 'bay': 1.0}[k]; t0 = d1 + [0, -.02, .0]; TP = [t0, t0 + [0, .13, .035], t0 + [0, .25, -.08], t0 + [0, .32, -.32], t0 + [0, .33, -.62], t0 + [0, .40, -tl]]; NT = 6; tch = {}
    for c, x in ((0, 0.), (1, .055), (-1, -.055)):
        p = K.spline(np.array(TP) + np.linspace(0, 1, 6)[:, None]**1.2 * [[x * 2.2, abs(x) * -.6, 0]] + [[x * .2, 0, 0]], NT + 1); nm = [f'TailH{"CLR"[c]}{j}' for j in range(NT)]; tch[c] = nm
        for j in range(NT): NB.append((nm[j], 'Tail2' if j == 0 else nm[j - 1], p[j], p[j + 1], (1, 0, 0)))
    for i in range(120):
        a = r.uniform(0, TAU); rad = math.sqrt(r.random()); thin = i >= 84; L = r.uniform(.78, 1.12); st0 = r.uniform(0, .16); base = np.array(TP); p = K.spline(base, 26); qq = np.linspace(st0, min(1., st0 + L), 18); pp = np.stack([np.interp(qq, np.linspace(0, 1, 26), p[:, j]) for j in range(3)], 1); t = np.linspace(0, 1, 18)
        spread = (.018 + .10 * np.sin(np.pi * np.clip(t * .75 + .05, 0, 1)) + .02 * t) * rad; pp[:, 0] += np.cos(a) * spread + .014 * np.sin(t * 7 + i) * t; pp[:, 1] += np.sin(a) * spread * .8 + .014 * np.cos(t * 6 + i * 2) * t; pp[:, 2] += -.02 * np.sin(a) * (1 - t); pp[-1] += [0, .01, -r.uniform(0, .06)]
        def tw(tt, a=a, rad=rad, st0=st0, L=L):
            o_ = []; cx = math.cos(a) * rad
            for q in tt:
                z = np.clip((st0 + q * L), 0, 1) * NT - .5; j = int(np.clip(z, 0, NT - 1)); g = float(ss(0, 1, np.clip(z - j, 0, 1))); w = {}; cc = [(0, 1 - abs(cx)), (1 if cx > 0 else -1, abs(cx))]
                for c, x in cc:
                    for b, y in ((tch[c][j], 1 - g), (tch[c][min(j + 1, NT - 1)], g)): w[b] = w.get(b, 0) + x * y
                o_.append(mixw({'Tail2': 1.}, w, ss(-.02, .14, st0 + q * L)))
            return o_
        add_lock(H, pp, r.uniform(.004, .008) if thin else r.uniform(.018, .036), tw, nu=5 if thin else 8, up=(1, 0, 0), sharp=2.1, twist=r.uniform(-1, 1), th=.5)
    # ------------------------------------------------ fetlock feathering (winter fluff)
    big = {'arabian': .75, 'friesian': 1.35, 'palomino': 1., 'bay': .95}[k]
    for leg in ('Front_Hoof_L', 'Front_Hoof_R', 'Hind_Hoof_L', 'Hind_Hoof_R'):
        c = B0[leg].copy(); hoofz = {'friesian': .15}.get(k, .085)
        for i in range(int(44 * min(1.15, big))):
            a = r.uniform(0, TAU); bk = .5 + .5 * math.sin(a); d = np.array([math.cos(a), math.sin(a), 0]); z0 = c[2] + r.uniform(-.05, .035 + .09 * bk); h = tree.ray_cast(Vector(np.array([c[0], c[1], z0]) + d * .3), Vector(-d), .3)
            if h[0] is None: continue
            p0 = np.array(h[0]) - d * .006; L = (.07 + .10 * bk * r.uniform(.6, 1.2)) * big; e = np.array([p0[0] + d[0] * L * .42, p0[1] + d[1] * L * .42 + .02 * bk, max(p0[2] - L * .95, .03 + r.random() * .03)]); p = K.spline([p0, p0 * .55 + e * .45 + d * L * .22 + [0, 0, .008], e], 8); w = near(p0); add_lock(H, p, r.uniform(.009, .018) * (.8 + .3 * big), lambda tt, w=w: [w] * len(tt), nu=6, up=d, th=.5)
    H.build(f'SKY_{k}_hair', [HM.hair(k)], col, arm); C.log(k, 'hair', H.n)
    # ------------------------------------------------ wings, tack
    from sky import wing as WG, tack as TK
    WG.build(k, col, arm, tree, near, B0, NB, S, Acc, r); C.log(k, 'wings')
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
    for n, par, h, t, up in NB:
        b = eb.new(n); b.head = Vector(np.asarray(h, float)); b.tail = Vector(np.asarray(t, float)); b.parent = eb[par]; b.use_connect = False; b.align_roll(Vector(up))
    bpy.ops.object.mode_set(mode='OBJECT')
    TK.build(k, col, arm, tree, near, B0, S, Acc, r)
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    arm['sky'] = json.dumps(S, default=float); arm.show_in_front = False; hz = crest(tree, B0['Chest'][1] + .02); C.log(k, 'withers', round(hz, 2), 'bones', len(arm.data.bones), {o.name: len(o.data.vertices) for o in col.objects if o.type == 'MESH'})
CL = {}
if __name__ == '__main__':
    ks = [a for a in C.args() if a in HM.BREED] or list(HM.BREED); C.reset()
    for k in ks: build(k, None)
    np.savez_compressed(C.path('01_characters', 'horses', 'clips.npz' if len(ks) == 4 else 'clips_test.npz'), **CL)
    C.save('01_characters/horses/horses.blend' if len(ks) == 4 else '01_characters/horses/_test.blend')
