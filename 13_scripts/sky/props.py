"""Soft and carved prop builders shared by the sleigh and the home. All return (verts, faces) or (verts, faces, uv)."""
import math
import numpy as np
from lcd import core as C, mat as M
from sky import kit as K
from sky.kit import ss, nz, TAU
def surf(P, close=False):
    """Mesh from a (nu, nv, 3) position grid plus uv."""
    P = np.asarray(P, float); nu, nv = P.shape[:2]; return P.reshape(-1, 3), K.grid(nu, nv), np.stack([np.repeat(np.linspace(0, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu)], 1)
def slab(P, th):
    """Closed sheet of thickness th from a position grid (grid normal side is the outside)."""
    P = np.asarray(P, float); nu, nv = P.shape[:2]; n = nz(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); a = P.reshape(-1, 3); b = (P - n * th).reshape(-1, 3); k = nu * nv; f = K.grid(nu, nv); g = [[i + k for i in q[::-1]] for q in f]; rim = [i * nv for i in range(nu)][::-1] + list(range(nv)) [1:] + [i * nv + nv - 1 for i in range(1, nu)] + [(nu - 1) * nv + j for j in range(nv - 2, 0, -1)]
    m = len(rim); f2 = [[rim[i], rim[(i + 1) % m], rim[(i + 1) % m] + k, rim[i] + k][::-1] for i in range(m)]; uv = np.stack([np.repeat(np.linspace(0, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu)], 1); return np.vstack([a, b]), f + g + f2, np.vstack([uv, uv])
def tufted(w, h, th=.07, nx=5, ny=3, res=8, puff=.05):
    """Button-tufted cushion in the XZ-free plane: X width, Y height, Z out. Returns mesh and button positions."""
    nu, nv = nx * res * 2 + 1, ny * res * 2 + 1; x = np.linspace(-1, 1, nu)[:, None]; y = np.linspace(-1, 1, nv)[None]; a = x * nx * math.pi / 2; b = y * ny * math.pi / 2; d = np.abs(np.cos(a) * np.cos(b)) if False else None
    u, v = (x + 1) / 2 * nx, (y + 1) / 2 * ny; p, q = u + v, u - v; cp = np.abs((p % 1) - .5) * 2; cq = np.abs((q % 1) - .5) * 2; pil = (1 - cp**3) * (1 - cq**3); edge = np.minimum(1, (1 - x**2) * 6)**.5 * np.minimum(1, (1 - y**2) * 5)**.5; z = th * .4 * edge + puff * pil**.55 * edge; P = np.stack([np.broadcast_to(x * w / 2, z.shape), np.broadcast_to(y * h / 2, z.shape), z], -1); B = []
    for i in range(2 * nx + 1):
        for j in range(2 * ny + 1):
            uu, vv = i / 2, j / 2
            if abs((uu + vv) % 1) < .01 and abs((uu - vv) % 1) < .01 and 0 < uu < nx and 0 < vv < ny: B.append(((uu / nx * 2 - 1) * w / 2, (vv / ny * 2 - 1) * h / 2, th * .4 + .004))
    v_, f, uv = surf(P); return (v_, f, uv), B
def sack(r=.28, h=.5, seed=0, tie=True, n=36, lean=.0):
    """Lumpy cloth sack with a gathered neck. Returns [(mesh, 'cloth'), (mesh, 'rope')]."""
    t = np.linspace(0, 1, 24); pr = np.interp(t, [0, .04, .16, .45, .70, .82, .88, .94, 1], [.55, .84, 1.0, .98, .72, .30, .20, .30, .42]) * r; z = np.interp(t, [0, .04, .16, .45, .70, .82, .88, .94, 1], [0, .0, .10, .45, .74, .84, .88, .95, 1.02]) * h; a = np.linspace(0, TAU, n, endpoint=False); fold = np.interp(t, [0, .5, .8, .9, 1], [0, .02, .16, .22, .26]); R_ = pr[:, None] * (1 + fold[:, None] * np.sin(a * 9 + seed) + .5 * fold[:, None] * np.sin(a * 5 + 2 * seed)); P = np.stack([R_ * np.cos(a), R_ * np.sin(a), np.broadcast_to(z[:, None], R_.shape)], -1).reshape(-1, 3); q = C.fbm(P + seed * 9.1, 5.5 * .28 / r, 3); w = ss(1.0, .7, P[:, 2] / h) * ss(-.02, .08, P[:, 2]); d = nz(P - [0, 0, h * .4]); P = P + d * (q * .16 * r * w)[:, None]; P[:, 0] += lean * (P[:, 2] / h)**2 * h
    f = K.grid(24, n, False, True) ; f = [x[::-1] for x in f] + [list(range(n))]; out = [((P, f), 'cloth')]; k = lean * .77 * h
    if tie: q_ = np.linspace(0, TAU * 2.1, 40); out.append((K.tube(np.stack([k + .215 * r * np.cos(q_), .215 * r * np.sin(q_), .875 * h + .006 * q_], 1), .007, 6), 'rope'))
    return out
def drape(rail, prof, folds=5, amp=.03, th=.012, seed=0, nu=70, hem=.03):
    """Blanket that hangs over something: rail = (K,3) line it lies along, prof = list of (outwards, up) steps in the plane across the rail."""
    r_ = K.spline(rail, nu); t, s, u = K.frames(r_); pf = K.spline(np.c_[np.array(prof, float), np.zeros(len(prof))], 34)[:, :2]; L = np.linspace(0, 1, 34); x = np.linspace(0, TAU * folds, nu); hang = ss(.35, 1., L); P = r_[:, None] + s[:, None] * pf[None, :, :1] + np.array([0, 0, 1.]) * pf[None, :, 1:]; w = np.sin(x[:, None] + seed + 1.2 * L[None]) + .4 * np.sin(x[:, None] * 2.3 + seed * 2); P = P + s[:, None] * (amp * w * hang)[..., None] + t[:, None] * (amp * .5 * np.cos(x[:, None] + seed) * hang)[..., None]; P[..., 2] += hem * hang * np.sin(x[:, None] * .37 + seed)
    return slab(P, th)
def snow_line(p, w=.05, h=.03, seed=0, n=8):
    """A soft ridge of snow lying along a path."""
    p = np.asarray(p, float); k = len(p); t = nz(np.gradient(p, axis=0)); s = nz(np.cross(t, (0, 0, 1))); a = np.linspace(0, math.pi, n); q = C.fbm(p + seed, 7., 3); m = np.clip(.75 + .9 * q, .12, 1.6) * np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1]) / 3 + .08); v = p[:, None] + s[:, None] * (np.cos(a)[None] * w / 2 * m[:, None] * (1 + .3 * np.sin(np.arange(k)[:, None] * 1.7 + seed)))[..., None] + np.array([0, 0, 1.]) * (np.sin(a)[None]**.7 * h * m[:, None])[..., None]; f = K.grid(k, n); return v.reshape(-1, 3), [x[::-1] for x in f] + [list(range(n)), [(k - 1) * n + i for i in range(n)][::-1]]
def spiral(c, r0, r1, turns, a0=0., n=30, plane='yz', cw=1):
    q = np.linspace(0, 1, n); a = a0 + cw * q * turns * TAU; r = r0 * (r1 / r0)**q; x, y = r * np.cos(a), r * np.sin(a); o = np.zeros(n); return np.asarray(c, float) + (np.stack([o, x, y], 1) if plane == 'yz' else np.stack([x, o, y], 1) if plane == 'xz' else np.stack([x, y, o], 1))
def leaf(L=.12, w=.04, th=.012, bend=.3, n=9):
    """Carved acanthus-like leaf, +Y along, Z out."""
    t = np.linspace(0, 1, n); wd = w / 2 * np.sin(np.pi * t**.75)**.8 * (1 - .25 * np.abs(np.sin(t * 12))) + .0008; u = np.linspace(-1, 1, 7); X = u[None] * wd[:, None]; Z = th * (1 - np.abs(u[None])**1.6) * np.sin(np.pi * np.clip(t[:, None] * .9 + .08, 0, 1)) + th * .5 * np.exp(-(u[None] / .16)**2) * (1 - t[:, None]); Y = t[:, None] * L + 0 * X; X = X + bend * L * t[:, None]**2; return np.stack([X, Y, Z], -1).reshape(-1, 3), K.grid(n, 7)
class Bag:
    """Collects parts per material and turns each group into one finished object."""
    def __init__(s, pre, c, parent=None): s.pre, s.c, s.parent, s.d = pre, c, parent, {}
    def add(s, key, vf, loc=(0, 0, 0), rot=(0, 0, 0), sc=1., R_=None):
        v, f = K.xf(vf[:2], loc, rot, sc, R_); s.d.setdefault(key, []).append((v, f, vf[2] if len(vf) > 2 else np.zeros((len(v), 2)))); return v
    def build(s, mats, bevel={}, smooth={}, uvscale={}):
        out = {}
        for k, L in s.d.items():
            v, f = K.cat([(a, b) for a, b, _ in L]); m = k.split('#')[0]; out[k] = C.mesh(f'{s.pre}_{k.replace("#", "_")}', v, f, c=s.c, mat=mats[m], uv=np.vstack([u for *_, u in L]) * uvscale.get(k, 1.), bevel=bevel.get(k, bevel.get(m, 0)), smooth=smooth.get(k, smooth.get(m, 48)), parent=s.parent)
        s.d = {}; return out
