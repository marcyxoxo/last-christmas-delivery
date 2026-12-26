"""Sculpts the sea of clouds in numpy, bakes moon, sky and aurora light into it and writes two OpenVDB levels.
Rendering then only marches emission and absorption: no scattering noise. run.py cpu -- -P build_clouds.py"""
import bpy, math, time
import numpy as np
from lcd import core as C
f4 = np.float32
MOON = np.array([.80, -.60, .40]); MOON /= np.linalg.norm(MOON)
AUR = np.array([.62, -.18, .80]); AUR /= np.linalg.norm(AUR)
DAWN = np.array([-.40, -.90, .10]); DAWN /= np.linalg.norm(DAWN)
def worley(n=96, cells=6, seed=1):
    """Periodic inverted Worley tile: round puffs with creases between them, 0..1."""
    r = np.random.default_rng(seed); P = (np.stack(np.meshgrid(*[np.arange(cells)] * 3, indexing='ij'), -1) + r.random((cells,) * 3 + (3,))) / cells; g = (np.arange(n, dtype=f4) + .5) / n; D = np.full((n, n, n), 9., f4); w = 1.05 / cells
    for p in P.reshape(-1, 3):
        ix = [np.arange(int((c - w) * n), int((c + w) * n) + 1) for c in p]; d = [((i + .5) / n - c)**2 for i, c in zip(ix, p)]; d2 = (d[0][:, None, None] + d[1][None, :, None] + d[2][None, None]).astype(f4); s = np.ix_(*[i % n for i in ix]); D[s] = np.minimum(D[s], d2)
    v = 1 - np.sqrt(D) * cells; return ((v - v.mean()) / v.std()).astype(f4)
def samp(t, xs, ys, zs):
    """Periodic trilinear sample of a tile on a tensor grid (coords in tile units), axis by axis."""
    n = t.shape[0]
    for ax, c in ((2, zs), (1, ys), (0, xs)):
        q = np.asarray(c) * n; i = np.floor(q).astype(int); u = (q - i).astype(f4); a = np.take(t, i % n, ax); b = np.take(t, (i + 1) % n, ax); sh = [1, 1, 1]; sh[ax] = -1; a += (b - a) * u.reshape(sh); t = a
    return t
def n2(X, Y, sc, seed, o=3): return C.fbm(np.stack([X.ravel(), Y.ravel()], 1), 1 / sc, o, seed=seed).reshape(X.shape).astype(f4)
# towers: x, y, radius, height above the deck
TOW = [(300, -260, 60, 85), (420, -150, 80, 130), (760, -520, 130, 230), (1150, -330, 170, 300), (1500, -950, 220, 330), (900, -1050, 140, 200), (330, -760, 90, 120), (2300, -700, 300, 420), (2100, -1900, 300, 400), (1100, -2200, 260, 340), (3200, -1500, 380, 480), (560, 180, 110, 170), (980, 420, 190, 260), (-420, -900, 140, 190), (-300, -1900, 220, 260), (350, -1500, 130, 150), (3000, 300, 350, 420), (-900, -2600, 300, 330), (200, -3300, 320, 380), (120, -430, 34, 42), (150, -95, 30, 34), (-70, -300, 36, 40)]
HOLE = (60, -3150, 980, 1200)       # opening in the deck above the valley: centre x, y, half sizes
WT = None
def field(xs, ys, zs, res):
    """Depth in metres inside the cloud (positive = inside)."""
    global WT
    if WT is None: WT = [worley(96, 5, 1), worley(96, 6, 2), worley(96, 7, 3)]
    X, Y = np.meshgrid(xs, ys, indexing='ij'); h = 46 * n2(X, Y, 760, 1.) + 24 * n2(X, Y, 250, 2.) + 8 * n2(X, Y, 90, 3., 2); dome = np.zeros_like(h); q = 26 * n2(X, Y, 140, 5., 2)
    for x, y, r, H in TOW: d = np.sqrt((X - x)**2 + (Y - y)**2) + q * (r / 130)**.6; dome = np.maximum(dome, H * np.clip(1 - (d / (r * 1.35))**2, 0, 1)**.62)
    hx = np.clip(1 - np.abs(X - HOLE[0]) / HOLE[2] + .35 * n2(X, Y, 420, 8., 3), 0, 1); hy = np.clip(1 - np.abs(Y - HOLE[1]) / HOLE[3] + .3 * n2(X, Y, 420, 9., 3), 0, 1); ho = np.clip(np.minimum(hx, hy) * 3.2, 0, 1); ho = ho * ho * (3 - 2 * ho)
    h = h + dome - 10 - 420 * ho; amp = np.clip(1 + dome / 60, 1, 2.6)[..., None]; lift = np.clip((zs[None, None] - h[..., None] + 60) / 60, .15, 1.1).astype(f4) if False else 1.; F = (h[..., None] - zs[None, None]).astype(f4)
    for i, (L, A) in enumerate(((330, 26), (150, 13), (68, 6.6), (30, 3.1), (13.5, 1.5), (6.2, .75))):
        cell = L / 1.; per = cell * (5, 6, 7)[i % 3]
        if cell < res * 2.6: break
        a = .3 + .11 * i; ca, sa = 1., 0.; F += (A * amp**(.35 if i < 2 else .8)) * samp(WT[i % 3], xs / per + .37 * i, ys / per + .11 * i, zs / per * 1.15 + .2 * i)
    return np.minimum(F, ((h[..., None] + 24 * amp**.35 - zs[None, None]) * 1.6).astype(f4))
def tau_dir(d, res, L, fill=None):
    """Optical depth towards light direction L on the grid (absorption per voxel d*res already in metres)."""
    ax = int(np.argmax(np.abs(L))); D = np.moveaxis(d, ax, 0); rest = [i for i in range(3) if i != ax]; sgn = 1 if L[ax] > 0 else -1; n = D.shape[0]; T = np.zeros_like(D); k = [L[i] / abs(L[ax]) for i in rest]; ln = res / abs(L[ax]); order = range(n - 1, -1, -1) if sgn > 0 else range(n); prev = np.zeros(D.shape[1:], f4); dp = prev
    def sh(a, s, axis):
        i = int(math.floor(s)); u = s - i; m = a.shape[axis]; ix = np.arange(m); p = np.take(a, np.clip(ix + i, 0, m - 1), axis); q = np.take(a, np.clip(ix + i + 1, 0, m - 1), axis); return p * (1 - u) + q * u
    for i in order: a = prev + dp * ln * .5; a = sh(sh(a, k[0], 0), k[1], 1); T[i] = a + D[i] * ln * .5; prev = T[i]; dp = D[i]
    return np.moveaxis(T, 0, ax)
def level(name, x0, x1, y0, y1, z0, z1, res, sig, soft, hole=None):
    import openvdb as V
    t0 = time.time(); xs, ys, zs = [np.arange(a, b, res, dtype=f4) + res / 2 for a, b in ((x0, x1), (y0, y1), (z0, z1))]; F = field(xs, ys, zs, res); d = np.clip(F / soft, 0, 1); d = d * d * (3 - 2 * d); fr = lambda c, a, b: np.clip(np.minimum((c - a), (b - c)) / 60, 0, 1)
    tm = tau_dir(d * sig, res, MOON); ta = tau_dir(d * sig, res, AUR); tz = tau_dir(d * sig, res, np.array([.05, .05, 1.])); moon = .62 * np.exp(-tm * .75) + .30 * np.exp(-tm * .20) + .08 * np.exp(-tm * .05); aur = .65 * np.exp(-ta * .5) + .35 * np.exp(-ta * .1); dw = tau_dir(d * sig, res, DAWN); dw = .7 * np.exp(-dw * .7) + .3 * np.exp(-dw * .15); amb = .6 * np.exp(-tz * .35) + .4 * np.exp(-tz * .06)
    if hole is not None: a, b, c, e = hole; mx = np.clip(np.minimum(xs - a, b - xs) / 24, 0, 1); my = np.clip(np.minimum(ys - c, e - ys) / 24, 0, 1); d = d * (1 - (mx[:, None] * my[None])[..., None])
    else: d = d * (np.clip(np.minimum(xs - x0, x1 - xs) / 24, 0, 1)[:, None] * np.clip(np.minimum(ys - y0, y1 - ys) / 24, 0, 1)[None])[..., None]
    deep = F > (45 + 6 * res); d[deep] = 0; use = d > .002; C.log(name, d.shape, 'active', round(float(use.mean()), 3), 'field+light', round(time.time() - t0, 1), 's'); G = []
    for n, a in (('density', d), ('moon', moon), ('amb', amb), ('aur', aur), ('dawn', dw)):
        g = V.FloatGrid(); g.name = n; a = np.where(use, np.round(a * 255) / 255, 0).astype(f4); g.copyFromArray(a, tolerance=.0005); g.transform = V.createLinearTransform([[res, 0, 0, 0], [0, res, 0, 0], [0, 0, res, 0], [x0 + res / 2, y0 + res / 2, z0 + res / 2, 1]]); g.saveFloatAsHalf = True; g.gridClass = V.GridClass.FOG_VOLUME; G.append(g)
    p = C.path('04_environments', 'sky', name + '.vdb'); V.write(p, grids=G); import os; C.log(name, round(os.path.getsize(p) / 2**20, 1), 'MB', round(time.time() - t0, 1), 's')
NEAR = (-150, 350, -480, 130)
if __name__ == '__main__':
    a = C.args()
    if not a or 'near' in a: level('clouds_near', *NEAR, -105, 112, 2.0, .22, 6.)
    if not a or 'far' in a: level('clouds_far', -1500, 4300, -4600, 1300, -230, 600, 11.5, .06, 30., hole=NEAR)
