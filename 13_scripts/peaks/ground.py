"""PEAKS ground: one height function used by every mesh and every prop in the mountain world."""
import numpy as np
from lcd import core as C
from . import track as K
ss = C.smoothstep; D = {}
def data():
    if not D: q = np.load(C.path('04_environments', 'peaks', 'terrain.npz')); D.update({k: q[k] for k in q.files}); D['x0'], D['y0'], D['cell'], D['sea'] = [float(v) for v in D['meta']]
    return D
def samp(F, x, y, cubic=True):
    d = data(); u = np.clip((x - d['x0']) / d['cell'], 1, F.shape[1] - 3.001); v = np.clip((y - d['y0']) / d['cell'], 1, F.shape[0] - 3.001); i, j = np.floor(v).astype(int), np.floor(u).astype(int); fu, fv = u - j, v - i
    if not cubic: return (F[i, j] * (1 - fu) + F[i, j + 1] * fu) * (1 - fv) + (F[i + 1, j] * (1 - fu) + F[i + 1, j + 1] * fu) * fv
    w = lambda t: ((1 - t)**3 / 6, (3 * t**3 - 6 * t**2 + 4) / 6, (-3 * t**3 + 3 * t**2 + 3 * t + 1) / 6, t**3 / 6); a, b = w(fu), w(fv); r = 0
    for p in range(4):
        for q in range(4): r = r + b[p] * a[q] * F[i + p - 1, j + q - 1]
    return r
def river(xy):
    """Distance to the river centre, valley floor height, channel half width."""
    V = data()['river'][::2]; o = np.empty((len(xy), 3)); X = np.asarray(xy, np.float32)
    for a in range(0, len(X), 20000): d = (X[a:a + 20000, None, 0] - V[None, :, 0])**2 + (X[a:a + 20000, None, 1] - V[None, :, 1])**2; i = d.argmin(1); o[a:a + 20000] = np.c_[np.sqrt(d[np.arange(len(i)), i]), V[i, 2], np.clip(V[i, 3] * .36, 7.5, 16)]
    return o
def bank(s, d, side=1.):
    """Snow banks the plough has thrown up beside the rails, relative to rail top."""
    a = np.abs(d); n = C.fbm(np.c_[s * .16 + np.where(d > 0, 40, 0), d * .5], 1., 4); n2 = C.fbm(np.c_[s, d], .9, 3); h = np.where(d > 0, .62, .34) * (1 + .7 * n); return -.27 + h * np.exp(-((a - 2.75) / .62)**2) + .07 * n2 * ss(1.1, 2.2, a) - .02 * ss(.3, 0, a)
def height(x, y, detail=1.):
    """Ground z and snow cover at points. Includes drifts, rock relief, the river channel and both track benches."""
    x, y = np.asarray(x, float), np.asarray(y, float); xy = np.c_[x, y]; d = data(); z = samp(d['H'], x, y); m = samp(d['mask'], x, y, False); r = river(xy)
    if detail: z = z + detail * (m * (.34 * C.fbm(xy, 1 / 13., 3, 3) + .09 * C.fbm(np.c_[x * .5 + y * .2, y * 1.4 - x * .4], 1 / 2.6, 3, 5)) + (1 - m) * (1.5 * (C.fbm(xy, 1 / 9., 4, 7, .55, True) - .45)))
    nm = K.nearest(xy, 'main', lim=(-60, 60)); sm, dm = nm[:, 0], np.abs(nm[:, 1]); hill = (sm < -.15) & (sm > -59) & (dm < 26); z = np.where(hill, np.maximum(z, 7.3 - .85 * sm - .55 * np.maximum(dm - 6, 0) + .5 * C.fbm(xy, .2, 3)), z)
    c = ss(r[:, 2] + 3.5, r[:, 2] - 1., r[:, 0]) * ss(700, 560, x); z = z * (1 - c) + np.minimum(z, r[:, 1] - 1.5) * c; best = np.full(len(x), 1e9); zb = np.zeros(len(x)); w = np.zeros(len(x)); sB = np.zeros(len(x)); dB = np.zeros(len(x))
    for which, lim in (('main', (151., 760)), ('main', (-.0, 7.)), ('branch', (0, 560))):
        n = K.nearest(xy, which, lim=lim); a = np.abs(n[:, 1]); q = a < np.abs(best); best = np.where(q, a, best); zb = np.where(q, n[:, 2] + bank(n[:, 0], n[:, 1]), zb); up = n[:, 1] > 0; ww = 1 - ss(3.1, np.where(up, 8.5, 11.), a); ww = ww * (sm > -.15) if lim[1] < 10 else ww; w = np.where(q, ww, w)
    return z * (1 - w) + zb * w, np.maximum(m, w * .9), best
