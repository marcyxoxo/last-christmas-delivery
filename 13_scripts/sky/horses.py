"""Winged horse team. Calls add moves to each horse's list; bake(team, f0, f1) turns them into keys (once, at the end).
  team = load_team(); idle(team, -24, 30); gallop(team, 1, 60, speed=11); unfold(team, 40, 62); fly(team, 60, 120); bake(team, 1, 120)
Every move function takes one horse, a list or the whole team. Speeds in m/s, frames at 24 fps, horses run towards -Y."""
import bpy, math, json
import numpy as np
from mathutils import Vector
from lcd import core as C
from sky import kit as K, wing as WG
from sky.kit import Rx, Ry, Rz, ss, nz
FORM = dict(arabian=(-1, 0), bay=(1, 0), palomino=(-1, 1), friesian=(1, 1))      # x side, row (0 = leaders)
GROUND = dict(x=.80, y=(-7.9, -4.35)); AIR = dict(x=2.15, y=(-9.6, -5.2))        # formation, metres from the sleigh origin
KEYS = ('arabian', 'bay', 'palomino', 'friesian')
class Horse:
    def __init__(h, k, arm, root, Z):
        h.k, h.arm, h.root = k, arm, root; h.side, h.row = FORM[k]; h.S = json.loads(arm['sky']); h.seg = []; bs = arm.data.bones; h.names = [b.name for b in bs]; h.ix = {n: i for i, n in enumerate(h.names)}; h.par = np.array([h.ix[b.parent.name] if b.parent else -1 for b in bs]); h.M = np.array([[list(r)[:3] for r in b.matrix_local][:3] for b in bs]); h.head = np.array([b.head_local for b in bs]); h.tail = np.array([b.tail_local for b in bs]); h.dir = nz(h.tail - h.head)
        h.cl = {}; ob = [str(x) for x in Z[k + '/bones']]; h.oi = np.array([h.ix[n] for n in ob]); M0 = Z[k + '/M'][:, :3, :3]
        for c in ('Idle', 'Walk', 'Trot', 'Gallop', 'Graze', 'Rear'):
            q = Z[f'{k}/{c}/q']; L = K.m2q(M0[None] @ K.q2m(q) @ K.T(M0)[None]); h.cl[c] = (K.cont(L), Z[f'{k}/{c}/loc'] @ M0[0].T, float(Z[f'{k}/{c}/len']))     # parent-relative deltas in armature axes
        h.order = [i for i in range(len(bs))]; h.sc = h.S['wing']['sc']; h.stand = h.clip('Idle', np.zeros(1))[0][0]
        ph = np.linspace(0, 1, 49)[:-1]; q, l = h.clip('Gallop', ph); X, Dm = h.fk(q, l); v = []
        for leg in ('Front_Hoof_L', 'Front_Hoof_R', 'Hind_Hoof_L', 'Hind_Hoof_R'):
            i = h.ix[leg]; f = X[:, i] + (Dm[:, i] @ (np.array([h.head[i][0], h.head[i][1] - .04, h.head[h.ix['Root']][2]]) - h.head[i])); dy = (np.roll(f[:, 1], -1) - f[:, 1]) * 48; on = f[:, 2] < f[:, 2].min() + .045; v += list(dy[on & (dy > 0)])
        h.stride = float(np.median(v)) if v else 5.; h.stride_sd = float(np.std(v)) if v else 0
    def clip(h, c, ph):
        """Smooth periodic sample of a clip at phase ph (T,): quats (T, B, 4) for all bones, root offset (T, 3)."""
        q, l, _ = h.cl[c]; n = len(q) - 1; x = np.mod(ph, 1) * n; i = np.floor(x).astype(int) % n; u = (x - np.floor(x))
        def cr(a, w):
            p = [a[(i + d) % n] for d in (-1, 0, 1, 2)]; 
            if a.ndim == 3: p = [np.where((b * p[1]).sum(-1, keepdims=True) < 0, -b, b) for b in p]
            return .5 * (2 * p[1] + (p[2] - p[0]) * w + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * w**2 + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * w**3)
        Q = np.zeros((len(ph), len(h.names), 4)); Q[..., 0] = 1; Q[:, h.oi] = nz(cr(q, u[:, None, None])); return Q, cr(l, u[:, None])
    def fk(h, q, loc, D=None):
        n = len(q); D = D if D is not None else np.zeros((n, len(h.names), 3, 3)); X = np.zeros((n, len(h.names), 3)); L = K.q2m(q)
        for i in h.order:
            p = h.par[i]
            if p < 0: D[:, i] = L[:, i]; X[:, i] = h.head[i] + loc
            else: D[:, i] = D[:, p] @ L[:, i]; X[:, i] = X[:, p] + D[:, p] @ (h.head[i] - h.head[p])
        return X, D
def _hs(x): return list(x['horses'].values()) if isinstance(x, dict) else x if isinstance(x, (list, tuple)) else [x]
def load_team(rel='01_characters/horses/horses.blend', only=None, root=None):
    """Appends the horses. Returns dict(root=empty at the sleigh origin, horses={breed: Horse}); breeds arabian (near leader), bay, palomino (near wheeler), friesian."""
    ks = [k for k in KEYS if not only or k in only]; cs = C.load(rel, [f'HORSE_{k}' for k in ks], link_=False); Z = np.load(C.path('01_characters', 'horses', 'clips.npz' if '_test' not in rel else 'clips_test.npz')); top = C.coll('SKY_TEAM'); root = root or C.empty('SKY_team_root', c=top, size=1.); H = {}
    for k, c in zip(ks, cs): top.children.link(c); arm = next(o for o in c.objects if o.type == 'ARMATURE'); e = C.empty(f'SKY_{k}_root', c=top, parent=root, size=.5); arm.parent = e; H[k] = Horse(k, arm, e, Z)
    team = dict(root=root, horses=H, air=[]); [setattr(h, 'team', team) for h in H.values()]; formation(team, 0.); return team
def formation(team, a, f=None):
    """a = 0 close on the ground, 1 spread in the air. With f: schedule, e.g. formation(team, 0, 40); formation(team, 1, 70)."""
    if f is not None: team['air'].append((f, a))
    for h in team['horses'].values(): h.root.location = place(h, a)
def place(h, a): g, r = GROUND, AIR; return Vector((h.side * (g['x'] + (r['x'] - g['x']) * a), g['y'][h.row] + (r['y'][h.row] - g['y'][h.row]) * a, 0))
def dist(fr, f0, f1, speed, v0=None, ramp=None):
    """Metres covered since f0 when the speed eases from v0 to speed over ramp frames."""
    v0 = speed if v0 is None else v0; ramp = ramp or min(40, f1 - f0); u = np.linspace(f0, max(f1, fr.max()) + 1, 2000); v = v0 + (speed - v0) * ss(f0, f0 + ramp, u); d = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(u) / 24)]; return np.where(fr < f0, (fr - f0) / 24 * v0, np.interp(fr, u, d)), np.interp(fr, u, v)
def travel(ob, f0, f1, speed, v0=None, ramp=None, start=(0, 0, 0), direction=(0, -1, 0), pre=24):
    """Keys ob.location so that it moves exactly like gallop() with the same numbers: no foot sliding."""
    fr = np.arange(f0 - pre, f1 + 1.); d, _ = dist(fr, f0, f1, speed, v0, ramp); K.keys(ob, ob.name + '_travel', fr, {'location': np.asarray(start, float) + d[:, None] * nz(direction)}); return d[-1]
# ---- moves
def idle(x, f0, f1, phase=None, bl=12): [h.seg.append(('idle', f0, f1, bl, dict(phase=(hash_(h) * .27 if phase is None else phase)))) for h in _hs(x)]
def hash_(h): return KEYS.index(h.k) + 1
def gallop(x, f0, f1, speed=11., phase=0., v0=None, ramp=None, bl=10):
    for h in _hs(x): h.seg.append(('gallop', f0, f1, bl, dict(speed=speed, v0=v0, ramp=ramp, phase=phase + (.0, .13, .42, .61)[hash_(h) - 1])))
def paw(x, f0, f1, leg='R', n=2): [h.seg.append(('paw', f0, f1, 8, dict(leg=leg, n=n))) for h in _hs(x)]
def shake_wings(x, f0, f1, amount=1.): [h.seg.append(('shake', f0 + 2 * hash_(h), f1 + 2 * hash_(h), 6, dict(a=amount))) for h in _hs(x)]
def unfold(x, f0, f1): [h.seg.append(('wing', f0, f1, f1 - f0, dict(open=1.))) for h in _hs(x)]
def fold(x, f0, f1): [h.seg.append(('wing', f0, f1, f1 - f0, dict(open=0.))) for h in _hs(x)]
def fly(x, f0, f1, beats=1.35, phase=0., amp=1., bl=16, glide=0., pitch=0.):
    """beats per second. glide 0..1 holds the wings out between beats. pitch in degrees, nose up positive."""
    for h in _hs(x): h.seg.append(('fly', f0, f1, bl, dict(beats=beats * (1 + .015 * (hash_(h) - 2.5)), phase=phase + h.row * .16 + .03 * (h.side > 0), amp=amp, glide=glide, pitch=pitch)))
TUCK = dict(Front_Upper=-34, Front_Lower=-22, Front_Cannon=104, Front_Hoof=42, Hind_Upper=20, Hind_Lower=-6, Hind_Cannon=26, Hind_Hoof=30)
def _legs(h, n, d, off=0.):
    q = np.zeros((n, len(h.names), 4)); q[..., 0] = 1; q[:] = h.stand
    for b, a in d.items():
        for s in 'LR': q[:, h.ix[f'{b}_{s}']] = K.m2q(Rx(np.full(n, math.radians(a * (1 + (.12 if s == 'L' else -.12))))))
    for b, a in (('Neck1', 9), ('Neck2', 5), ('Neck3', 3), ('Head', -12), ('Tail1', -22)): q[:, h.ix[b]] = K.m2q(Rx(np.full(n, math.radians(a))))
    return q
def _pose(h, fr):
    n = len(fr); q, loc = h.clip('Idle', (fr / 96.) + hash_(h) * .27); W = {k: np.full(n, float(v)) for k, v in WG.REST.items()}; wind = np.full(n, .10); lift = np.zeros(n); W['open'][:] = 0
    r_ = math.radians; wo = np.zeros(n); flyw = np.zeros(n); h.run = np.zeros(n); h.td = np.zeros(n)
    for kind, f0, f1, bl, p in h.seg:
        w = ss(f0 - bl / 2, f0 + bl / 2, fr) if kind not in ('wing',) else None
        if kind == 'idle': a, l = h.clip('Idle', fr / 96. + p['phase']); q = K.slerp(q, a, np.repeat(w[:, None], q.shape[1], 1)); loc = loc * (1 - w[:, None]) + l * w[:, None]; wind = K.lerp(wind, .10, w); flyw *= 1 - w; h.run = h.run * (1 - w)
        elif kind == 'gallop':
            d, v = dist(fr, f0, f1, p['speed'], p['v0'], p['ramp']); hz = np.clip(1.15 + v * .085, 1.2, 2.15); am = np.clip(v / (hz * h.stride), .0, 1.12); 
            u = np.linspace(fr.min(), fr.max(), 3000); du, vu = dist(u, f0, f1, p['speed'], p['v0'], p['ramp']); hu = np.clip(1.15 + vu * .085, 1.2, 2.15); fu = np.maximum(hu * np.clip(vu / (hu * h.stride) / np.clip(vu / (hu * h.stride), .05, 1.12), 0, 9), .0); ph = np.interp(fr, u, np.r_[0, np.cumsum(fu[1:] * np.diff(u) / 24)]); ph += p['phase'] - np.interp(f0, fr, ph)
            a, l = h.clip('Gallop', ph); am_ = np.repeat(am[:, None], q.shape[1], 1); a = K.slerp(np.broadcast_to(h.stand, a.shape), a, np.minimum(am_, 1.)); l = l * am[:, None]; q = K.slerp(q, a, np.repeat(w[:, None], q.shape[1], 1)); loc = loc * (1 - w[:, None]) + l * w[:, None]; wind = K.lerp(wind, np.clip(v / 11., .1, 1.1) * .85, w); flyw *= 1 - w; h.run = K.lerp(h.run, 1., w); h.td = d
        elif kind == 'paw':
            w = w * (1 - ss(f1 - 8, f1, fr)); t = np.clip((fr - f0) / (f1 - f0), 0, 1) * p['n']; c = t % 1; s = p['leg']; up = K.cyc(c, [(0, 0), (.25, 1), (.45, 1), (.62, .55), (.8, .1)]); fw = K.cyc(c, [(0, 0), (.25, .35), (.45, 1), (.62, .2), (.85, -.7)])
            for b, a in ((f'Front_Upper_{s}', -24 * up - 12 * fw), (f'Front_Lower_{s}', -16 * up - 8 * fw), (f'Front_Cannon_{s}', 74 * up - 26 * fw), (f'Front_Hoof_{s}', 40 * up), ('Neck1', 7 * up), ('Neck2', 6 * up), ('Head', 8 * up)): i = h.ix[b]; q[:, i] = K.slerp(q[:, i], K.m2q(Rx(np.radians(a)) @ K.q2m(q[:, i])), w)
        elif kind == 'wing': u = ss(f0, f1, fr); wo = K.lerp(wo, p['open'], u); W['dih'] = K.lerp(W['dih'], 24. * p['open'], u) + 26 * np.sin(np.pi * np.clip((fr - f0) / (f1 - f0), 0, 1))**2 * p['open']; W['hdih'] = W['hdih'] * (1 - u) + 6 * u; W['bend'] = W['bend'] + 10 * np.sin(np.pi * np.clip((fr - f0) / (f1 - f0 + 6), 0, 1))
        elif kind == 'shake':
            e = ss(f0, f0 + 8, fr) * (1 - ss(f1 - 9, f1, fr)) * p['a']; o_ = np.sin((fr - f0) * 1.35); wo = np.maximum(wo, .42 * e + .07 * e * o_); W['dih'] += e * (34 + 9 * o_); W['fdih'] += e * 6 * np.sin((fr - f0) * 1.35 - .8); W['hdih'] += e * 14 * np.sin((fr - f0) * 1.35 - 1.6); W['bend'] += e * 12 * np.sin((fr - f0) * 1.35 - 2.2); W['puff'] += e * (.7 + .3 * o_)
            for b, a in (('Neck2', 5), ('Head', 7)): i = h.ix[b]; q[:, i] = K.m2q(Rz(np.radians(e * a * np.sin((fr - f0) * 1.1))) @ K.q2m(q[:, i]))
        elif kind == 'fly':
            t = (fr - f0) / 24 * p['beats'] + p['phase']; t = t + .035 * np.sin(t * 2.1 + hash_(h)); a = p['amp']; g = p['glide'] * ss(.3, .7, .5 + .5 * np.sin(t * .9 + hash_(h)))
            c = lambda pts: K.cyc(t, pts); m = lambda k, v, gl: (1 - g) * v + g * gl
            V = dict(open=m('o', c([(0, 1.), (.25, 1.02), (.5, 1.), (.64, .78), (.80, .64), (.93, .90)]), 1.), dih=m('d', c([(0, 44), (.14, 34), (.32, 4), (.50, -25), (.60, -30), (.74, -4), (.88, 32)]) * a + 4, 9), fdih=m('f', c([(0, 4), (.2, 9), (.45, 5), (.6, -7), (.76, -26), (.9, -12)]) * a, 3), hdih=m('h', c([(0, -4), (.18, 20), (.42, 17), (.58, -4), (.74, -38), (.88, -26)]) * a, 8), twist=m('t', c([(0, 2), (.25, 13), (.5, 9), (.7, -14), (.88, -12)]) * a, 2), sweep=c([(0, 6), (.3, -4), (.55, -12), (.8, 4)]) * a * (1 - g), spread=m('s', c([(0, 1.), (.25, 1.1), (.5, 1.06), (.75, .72), (.9, .85)]), 1.08), bend=m('b', c([(0, 2), (.18, 24), (.42, 22), (.58, 2), (.74, -16), (.9, -8)]) * a, 11), puff=0 * t)
            for k in V: W[k] = K.lerp(W[k], V[k], w) if k != 'open' else W[k]
            wo = K.lerp(wo, V['open'], w); gl, l = h.clip('Gallop', t * .5 + .37 * hash_(h)); tk = _legs(h, n, TUCK); mix = np.full(q.shape[:2], .34); body = [h.ix[b] for b in ('Hips', 'Spine', 'Chest')]; mix[:, body] = .25; a_ = K.slerp(tk, gl, mix); pitch = p['pitch'] + 3.5 * c([(0, 0), (.3, 1), (.6, .2), (.8, -.6)]) * a; i = h.ix['Root']; a_[:, i] = K.m2q(Rx(np.radians(-pitch)))
            q = K.slerp(q, a_, np.repeat(w[:, None], q.shape[1], 1)); hv = c([(0, -.05), (.15, -.075), (.38, .02), (.6, .10), (.8, .05)]) * a * (1 - .7 * g); loc = loc * (1 - w[:, None]); loc[:, 2] += w * hv; wind = K.lerp(wind, 1.05, w); flyw = K.lerp(flyw, 1., w); h.run = h.run * (1 - w)
    W['open'] = wo; h.flyw = flyw; return q, loc, W, wind
def _plant(h, q, loc, it=3):
    """Locks each hoof to the ground while it carries weight: small swings of the upper leg cancel the slide left in the clip."""
    if h.run.max() < .01: return q
    for _ in range(it):
        X, D = h.fk(q, loc)
        for leg in ('Front', 'Hind'):
            for s in 'LR':
                i, u = h.ix[f'{leg}_Hoof_{s}'], h.ix[f'{leg}_Upper_{s}']; ft = X[:, i] + D[:, i] @ (np.array([h.head[i][0], h.head[i][1] - .04, h.head[h.ix['Root']][2]]) - h.head[i]); c = (1 - ss(.03, .10, ft[:, 2])) * h.run; y = ft[:, 1] - h.td; on = c > .35; e = np.zeros(len(c)); k = 0
                while k < len(c):
                    if not on[k]: k += 1; continue
                    j = k
                    while j < len(c) and on[j]: j += 1
                    e[k:j] = (np.average(y[k:j], weights=c[k:j]) - y[k:j]) * np.minimum(1, c[k:j] * 1.4); k = j
                e = np.clip(e, -.28, .28); a = e / np.maximum(X[:, u, 2] - ft[:, 2], .5); P = D[:, h.par[u]]; q[:, u] = K.m2q(K.T(P) @ Rx(a) @ P @ K.q2m(q[:, u]))
    return q
def _hair(h, X, D, wind, fr):
    """Direction springs along every hair chain: stiffness, weight, wind and inertia."""
    B = [i for i, n in enumerate(h.names) if n[:4] in ('Mane', 'Fore', 'Tail') and n[-1].isdigit() and not n.startswith('Tail') or n.startswith('TailH')]; B = [i for i in B if not h.names[i].startswith('Front')]
    dep = {}; 
    for i in B: p = h.par[i]; dep[i] = dep.get(p, -1) + 1
    n = len(fr); sub = 2
    for lv in range(max(dep.values()) + 1):
        I = np.array([i for i in B if dep[i] == lv]); P = h.par[I]; nm = [h.names[i] for i in I]; tl = np.array([x.startswith('T') for x in nm]); fo = np.array([x.startswith('Fore') for x in nm]); sd = np.array([1. if 'L' in x[4:] else -1. if 'R' in x[4:] else 0. for x in nm]); ph = np.array([sum(map(ord, x)) * .77 for x in nm]); rd = h.dir[I]; Dp = D[:, P]; base = np.einsum('tbij,bj->tbi', Dp, rd); X[:, I] = X[:, P] + np.einsum('tbij,bj->tbi', Dp, h.head[I] - h.head[P]); xp = X[:, I]; acc = np.zeros_like(xp); acc[1:-1] = (xp[2:] - 2 * xp[1:-1] + xp[:-2]) * 576 / 9.8; acc = np.clip(K.C.smooth_field(acc.reshape(n, -1), np.stack([np.arange(n - 1), np.arange(1, n)], 1), 2).reshape(acc.shape), -2.4, 2.4)
        st = np.where(tl, 1.15 - .16 * lv, np.where(fo, 1.9, 1.25 - .2 * lv)); tt = fr[:, None] / 24; w = wind[:, None]; tb = w * (.5 + .22 * lv); wav = np.stack([(.34 + .1 * lv) * np.sin(tt * 9.4 + ph - lv * 1.1) * tb, .16 * np.sin(tt * 12.1 + ph * 1.7 - lv) * tb, (.42 + .1 * lv) * np.sin(tt * 10.7 + ph * .6 - lv * 1.25) * tb], -1)
        F = base * st[None, :, None] + wav - .22 * acc; F[..., 1] += w * np.where(tl, 1.25, np.where(fo, .55, 1.0 + .15 * lv)); F[..., 2] += w * np.where(tl, .42, np.where(fo, .35, .40)) - .28; F[..., 0] += sd * w * np.where(tl, .10, .20)
        tg = nz(F); cb = (tg * base).sum(-1, keepdims=True); tg = nz(np.where(cb < -.1, tg - base * (cb + .1), tg)); d = tg[0].copy(); v = np.zeros_like(d); out = np.zeros_like(tg)
        for i in range(n):
            for _ in range(sub): v = v * .62 + (tg[i] - d) * .16; d = nz(d + v)
            out[i] = d
        ax = np.cross(base, out); s = np.linalg.norm(ax, axis=-1); c_ = (base * out).sum(-1); an = np.arctan2(s, c_); ax = ax / np.maximum(s, 1e-9)[..., None]; q = np.concatenate([np.cos(an / 2)[..., None], ax * np.sin(an / 2)[..., None]], -1); D[:, I] = K.q2m(q) @ Dp
def bake(team, f0, f1, pre=36):
    """Writes the keys for frames f0..f1 (with a hidden pre-roll so hair and feathers are settled)."""
    for h in _hs(team):
        fr = np.arange(f0 - pre, f1 + 3.); q, loc, W, wind = _pose(h, fr); q = _plant(h, q, loc); X, D = h.fk(q, loc); ci = h.ix['Chest']
        for i, s in enumerate(fr[:0]): pass
        e = .5 + .5 * np.sin(fr / 24 * 1.7 + hash_(h)); er = 10 + 26 * np.clip(wind, 0, 1)
        for s in 'LR': i = h.ix[f'Ear_{s}']; D[:, i] = D[:, h.par[i]] @ Rx(np.radians(-er * .9 + 7 * e))
        hl = {}
        for sd in (1, -1):
            P = {k: v.copy() for k, v in W.items()}
            if sd != h.side: a = np.clip(h.flyw + (P['open'] > .5) * .0, 0, 1) if len(team['horses']) > 1 else 0; P['dih'] = P['dih'] * (1 - .28 * a) + 15 * a; P['sweep'] = P['sweep'] + 17 * a; P['open'] = P['open'] * (1 - .20 * a)
            fo = h.S['wing']['fold']; hl[sd] = (1 - ss(0, .7, P['open']))[:, None] * np.array([sd * fo[3], 0, 0])
            for b, m in WG.deltas(P, sd, fo).items(): D[:, h.ix[b]] = D[:, ci] @ m
        _hair(h, X, D, wind, fr); I = np.arange(len(h.names)); p = h.par; Dp = D[:, np.maximum(p, 0)].copy(); Dp[:, p < 0] = np.eye(3); Bq = K.m2q(K.T(h.M)[None] @ K.T(Dp) @ D @ h.M[None]); Bq = K.cont(Bq); k0 = 36 - 8; use = slice(max(0, pre - 8), len(fr)); ch = {f'pose.bones["{n}"].rotation_quaternion': Bq[use, i] for i, n in enumerate(h.names)}; 
        for sd in (1, -1): b = f'WHum_{"L" if sd > 0 else "R"}'; ch[f'pose.bones["{b}"].location'] = hl[sd][use] @ h.M[h.ix[b]]
        ch['pose.bones["Root"].location'] = loc[use] @ h.M[h.ix['Root']]
        K.keys(h.arm, f'SKY_{h.k}_act', fr[use], ch); air = sorted(team['air'])
        if air: a = np.interp(fr, [x[0] for x in air], [x[1] for x in air]) if len(air) < 2 else sum_ease(fr, air); K.keys(h.root, f'SKY_{h.k}_form', fr[use], {'location': np.array([place(h, x) for x in a[use]])})
def sum_ease(fr, air):
    a = np.full(len(fr), float(air[0][1]))
    for (fa, va), (fb, vb) in zip(air[:-1], air[1:]): a = np.where(fr >= fa, va + (vb - va) * ss(fa, fb, fr), a)
    return a
