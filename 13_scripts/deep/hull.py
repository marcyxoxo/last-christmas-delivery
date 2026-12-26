"""Shared shape of the submarine: exterior and interior both use this. Origin = waterline amidships, nose to -Y."""
import numpy as np, math
from . import kit as K
Y0, YT = -5.3, 6.05          # dome collar, tail cone end
FLOOR = -1.6                 # interior floor height in submarine space
WIN_Y, WIN_Z, WIN_R = -.6, -.48, .55   # observation window centre and glass radius
HATCH_Y, HATCH_R, DECK, RIM = .6, .43, 1.52, 2.62
Yp = [-5.3, -4.5, -3., -1., .5, 2., 3.5, 4.8, 5.6, 6.05]; Rp = [1.6, 1.84, 1.985, 2.0, 1.93, 1.70, 1.28, .84, .56, .40]
def r(y): return K.pchip(np.asarray(y, float), Yp, Rp)
def zc(y): return K.pchip(np.asarray(y, float), [-7, -5.3, -2, 1.5, 4, 6.05, 7.5], [-.72, -.62, -.6, -.57, -.36, -.12, -.05])
def wf(y): return K.pchip(np.asarray(y, float), [-7, -5, 0, 3, 6, 7], [1, 1, 1, .95, .84, .84])
def P(y, th, off=0.):
    """Hull surface point(s). th: degrees, 0 = +X side, 90 = top, 180 = -X side, -90 = keel. Returns (points, normals)."""
    y, th = np.broadcast_arrays(np.asarray(y, float), np.asarray(th, float) * K.D2R); s = y.shape; y, th = y.ravel(), th.ravel(); e = 1e-3
    def f(y, t): q = r(y); return np.c_[q * wf(y) * np.cos(t), y, zc(y) + q * np.sin(t)]
    p = f(y, th); n = np.cross(f(y, th + e) - f(y, th - e), f(y + e, th) - f(y - e, th)); n /= np.linalg.norm(n, axis=1)[:, None]; n = np.where(((p - np.c_[0 * y, y, zc(y)]) * n).sum(1)[:, None] < 0, -n, n)
    off = np.broadcast_to(np.asarray(off, float), s).ravel(); return (p + n * off[:, None]).reshape(s + (3,)), n.reshape(s + (3,))
def th_at(y, z): return np.degrees(np.arcsin(np.clip((z - zc(y)) / r(y), -1, 1)))
def ztop(y, x): q = r(y); return zc(y) + np.sqrt(np.maximum(q**2 - (np.asarray(x) / wf(y))**2, 0))
# glass nose: ellipsoid, pole to the front
DX, DY, DZ = 1.52, 1.62, 1.52; DC = np.array((0, Y0, -.62))
def dome(a, b, k=1.):
    """a = angle from the front pole, b = angle round it (0 = +X, 90 = up), degrees."""
    a, b = np.broadcast_arrays(np.asarray(a, float) * K.D2R, np.asarray(b, float) * K.D2R); return DC + k * np.stack([DX * np.sin(a) * np.cos(b), -DY * np.cos(a), DZ * np.sin(a) * np.sin(b)], -1)
RINGS_A, NSEG = [0, 20, 44, 68, 90], 12
def deck_z(y): return DECK - .014 * (np.asarray(y, float) + .3)**2
def deck_w(y): y = np.asarray(y, float); return .86 * np.sqrt(np.clip(1 - (np.abs(y + .3) / 4.35)**3.2, 0, 1))

def nose(k, brass, glass, m=None):
    """Faceted glass dome with brass ribs (upper part; the chin hides the rest)."""
    NB = NSEG; bs = np.arange(NB) * 360 / NB + 15; P0 = lambda a, b, s=1.: dome(a, b, s)
    for ia, (a0, a1) in enumerate(zip(RINGS_A[:-1], RINGS_A[1:])):
        for b in bs:
            if ia == 0: continue
            q = np.array([P0(a0, b), P0(a1, b), P0(a1, b + 360 / NB), P0(a0, b + 360 / NB)])
            if q.mean(0)[2] > -1.15: k.add((q, [np.array([[0, 1, 2, 3]])]), glass, smooth=0, m=m)
    k.add((np.array([P0(20, b) for b in bs]), [np.arange(NB)[None]]), glass, smooth=0, m=m)
    def rib(p, q, r=.034): k.add(K.bar(p, q, r * 1.5, r * 2.1, up=(np.asarray(p) + np.asarray(q)) / 2 - DC), brass, .008, m=m)
    for b in bs:
        for a0, a1 in ((20, 44), (44, 68), (68, 90)):
            if P0(a1, b)[2] > -1.35: rib(P0(a0, b, 1.006), P0(a1, b, 1.006), .036 if a0 > 30 else .03)
        for a in (20, 44, 68):
            if min(P0(a, b)[2], P0(a, b + 30)[2]) > -1.3: rib(P0(a, b, 1.006), P0(a, b + 360 / NB, 1.006), .03)
            if P0(a, b)[2] > -1.2:
                mt = K.look(P0(a, b, 1.01), P0(a, b) - DC); mt = mt if m is None else m @ mt; k.add(K.lathe([(.075, -.03), (.078, .02), (.055, .045), (.02, .052), (0, .053)], 14), brass, .004, mt); k.add(K.lathe([(0, -.075), (.03, -.07), (.05, -.05), (.05, -.03)], 12, False), brass, .0, mt)
