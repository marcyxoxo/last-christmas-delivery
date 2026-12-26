"""PEAKS heightfield. Run with the system Python (numpy + scipy): python terrain.py  ->  04_environments/peaks/terrain.npz + a hillshade PNG.
Macro ridges and valleys, domain-warped ridged noise, slope-following gullies, hydraulic and thermal erosion, then snow settling."""
import numpy as np, os, sys, time
from scipy import ndimage as nd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from peaks import track as K
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); OUT = os.path.join(ROOT, '04_environments', 'peaks')
CELL = 2.5; X0, Y0 = -760., -760.; NX, NY = 824, 1024; SEA = -95.
x = X0 + np.arange(NX) * CELL; y = Y0 + np.arange(NY) * CELL; X, Y = np.meshgrid(x, y); R = np.random.RandomState(7)
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def vn(X, Y, sc, seed):
    """gradient-free value noise by spline upsampling of a random lattice: quick on big grids"""
    r = np.random.RandomState(seed); u, v = X * sc + 1000.37, Y * sc + 1000.71; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); a0, b0 = iu.min(), iv.min(); g = r.uniform(-1, 1, (iv.max() - b0 + 3, iu.max() - a0 + 3)); fu, fv = u - iu, v - iv; fu, fv = fu**3 * (fu * (fu * 6 - 15) + 10), fv**3 * (fv * (fv * 6 - 15) + 10); i, j = iv - b0, iu - a0
    return (g[i, j] * (1 - fu) + g[i, j + 1] * fu) * (1 - fv) + (g[i + 1, j] * (1 - fu) + g[i + 1, j + 1] * fu) * fv
def fb(X, Y, sc, o, seed, rough=.5, ridged=False):
    s = 0; a = 1.; t = 0
    for k in range(o):
        c, n = np.cos(k * 1.1), np.sin(k * 1.1); q = vn(X * c - Y * n, X * n + Y * c, sc * 2.**k, seed + k); s = s + a * ((1 - np.abs(q))**2 if ridged else q); t += a; a *= rough
    return s / t
def poly(P, n=500):
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]; from scipy.interpolate import PchipInterpolator as pc; q = np.linspace(0, d[-1], n); return pc(d, P)(q)
def near(P, X, Y):
    from scipy.spatial import cKDTree; d, i = cKDTree(P[:, :2]).query(np.c_[X.ravel(), Y.ravel()], workers=4); return d.reshape(X.shape), P[i.reshape(X.shape)]
t0 = time.time()
# valley floor: x, y, z, half width
V = poly([(230, 2400, 10, 30), (40, 1650, -10, 30), (150, 1250, -18, 34), (60, 930, -27, 46), (190, 620, -34, 62), (128, 330, -40, 60), (96, 130, -44, 30), (76, 0, -47, 20), (84, -120, -50, 30), (210, -270, -58, 70), (430, -345, -76, 90), (600, -350, -91, 90), (690, -350, -98, 95), (1000, -330, -106, 170), (1400, -300, -120, 300)], 900)
wx, wy = 45 * fb(X, Y, 1 / 330, 3, 21), 45 * fb(X, Y, 1 / 330, 3, 31); wn = ss(60, 400, np.abs(X - 80) + np.abs(Y))            # warp fades out at the viaduct
dv, pv = near(V, X + wx * wn, Y + wy * wn); fl = pv[..., 2]; t = np.maximum(dv - pv[..., 3], 0); rise = fl + .62 * t + .22 * np.maximum(t - 60, 0) + 2.2 * np.sqrt(t)
ridges = [  # x, y, crest height ; flank slope
    ([(210, 700, 150), (270, 610, 270), (350, 520, 430), (450, 470, 500), (535, 450, 370), (610, 470, 190), (690, 540, 20)], 0.95),
    ([(-60, 60, 60), (-130, 75, 170), (-240, 60, 330), (-330, -40, 360), (-420, -220, 300), (-600, -420, 420), (-900, -500, 400)], .9), ([(-240, 60, 330), (-300, 240, 420), (-330, 480, 540), (-420, 760, 620), (-560, 1000, 700)], .9),
    ([(-420, 760, 620), (-230, 1010, 420), (-170, 1100, 300)], .95), ([(-560, 1000, 700), (-380, 1420, 760), (-240, 1800, 840), (-300, 2300, 900)], .92),
    ([(520, 830, 330), (560, 1010, 560), (500, 1240, 700), (640, 1500, 780), (520, 1900, 900), (600, 2300, 900)], .95), ([(500, 1240, 700), (330, 1330, 420), (260, 1370, 260)], 1.1), ([(560, 1010, 560), (800, 980, 430), (1050, 1080, 330), (1350, 1300, 420)], 1.0),
    ([(-500, -900, 330), (-120, -760, 210), (140, -760, 260), (420, -860, 330), (700, -840, 230), (960, -880, 120)], .8)]
E_ = None
for P, k in ridges:
    d, p = near(poly(P), X + wx, Y + wy); h = p[..., 2] - k * d + .00032 * d * d * (d < 700) ; E_ = h if E_ is None else np.where(np.abs(E_ - h) < 30, np.maximum(E_, h) + (30 - np.abs(E_ - h))**2 / 120, np.maximum(E_, h))
H = np.maximum(E_, fl - 5); a = 26.; m = np.minimum(H, rise); H = np.where(np.abs(H - rise) < a, m - (a - np.abs(H - rise))**2 / (4 * a), m); H = np.maximum(H, fl)
# coast
cx = 905 + 60 * fb(X, Y, 1 / 260, 4, 51) + 60 * ss(300, 900, Y) + 90 * ss(-300, -700, Y) - 70 * np.exp(-((Y - 10) / 80)**2); sh = ss(cx + 60, cx - 330, X); H = np.where(X > cx - 330, (SEA - 9) + (H - SEA + 9) * np.maximum(sh, np.where(H > 60, .55 * ss(60, 260, H), 0)), H)
# make the ground pass through the railway level
def trackfit(H):
    from scipy.spatial import cKDTree
    A = []; B = []
    for w, lim in (('main', (150, 760)), ('branch', (28, 380))):
        T = K._M if w == 'main' else K._B; q = (T['s'] > lim[0]) & (T['s'] < lim[1]); p = T['p'][q][::4]; A.append(p); B.append(np.full(len(p), 48.) if w == 'branch' else np.interp(T['s'][q][::4], [540, 600], [150., 70.]))
    A = np.concatenate(A); B = np.concatenate(B); hz = nd.map_coordinates(H, [(A[:, 1] - Y0) / CELL, (A[:, 0] - X0) / CELL], order=1); d, i = cKDTree(A[:, :2]).query(np.c_[X.ravel(), Y.ravel()], workers=4); D = (A[:, 2] - .4 - hz)[i].reshape(X.shape); D = nd.gaussian_filter(D, 3); Bm = B[i].reshape(X.shape); Bm = np.where((dc_ < 0) & (sc_ > 380), np.minimum(Bm, 48.), Bm); return H + D * ss(1., .04, d.reshape(X.shape) / nd.gaussian_filter(Bm, 5)), d.reshape(X.shape)
nc = K.nearest(np.c_[X.ravel(), Y.ravel()], 'main', lim=(330, 760)); sc_, dc_ = nc[:, 0].reshape(X.shape), nc[:, 1].reshape(X.shape);
H, dt = trackfit(H); cap = np.maximum(-2 + .44 * np.minimum(dc_ + 8, 0), -84); H = np.where(dc_ < 0, H + (np.minimum(H, cap) - H) * ss(385, 440, sc_ - .25 * np.minimum(dc_ + 40, 0)), H)
C_ = poly([(470, -22, -10, 6), (590, -30, -46, 12), (740, -12, -76, 24), (880, 6, -90, 45), (1010, 10, -97, 70)], 300); dc, pc_ = near(C_, X + .3 * wx, Y + .3 * wy); cove = pc_[..., 2] + .55 * np.maximum(dc - pc_[..., 3], 0) + 1.2 * np.sqrt(np.maximum(dc - pc_[..., 3], 0)); H = np.where((X > 455) & (dc_ < -4), np.minimum(H, cove), H)
H, dt = trackfit(H)
# west portal hillside: ground climbs hard behind the tunnel mouth
n = K.nearest(np.c_[X.ravel(), Y.ravel()], 'main', lim=(-199, 160)); S_, D_ = n[:, 0].reshape(X.shape), n[:, 1].reshape(X.shape)
wm = ss(-3, -60, S_) * ss(95, 20, np.abs(D_)) * (np.abs(D_) < 100); H = H * (1 - wm) + np.maximum(H, 9 + .95 * np.maximum(-S_, 0)) * wm
# avalanche bowl above the main line: gully with a rock band and an overhanging snow shelf
sA = K.nearest(np.c_[X.ravel(), Y.ravel()], 'main', lim=(400, 640)); sa, da = sA[:, 0].reshape(X.shape), sA[:, 1].reshape(X.shape); g = np.exp(-((sa - K.AVAL) / 34)**2) * ss(4, 20, da) * ss(190, 110, da); step = 3 + .80 * np.minimum(da, 62) + 17 * ss(60, 68, da) + .45 * np.maximum(da - 68, 0); H = H * (1 - g) + step * g
print('macro', round(time.time() - t0, 1), 's', H.min().round(), H.max().round())
hv = np.maximum(H - fl - 6, 0); keep = ss(6, 60, dt) * (1 - .85 * g) * (1 - .8 * wm * ss(-90, -20, S_)); amp = np.clip(hv * .30, 0, 120) * keep
rn = fb(X + 1.6 * wx, Y + 1.6 * wy, 1 / 360, 6, 61, .40, True) - .46; H = H + amp * rn * 1.6 + np.clip(hv * .08, 0, 10) * keep * fb(X, Y, 1 / 38, 4, 71)
# gullies that follow the slope (sum of oriented cosine kernels, each octave steered by the previous one)
def gullies(H, amp, wl0, octv):
    gy, gx = np.gradient(nd.gaussian_filter(H, 3), CELL); L = np.hypot(gx, gy) + 1e-6; dx, dy = gy / L, -gx / L; slope = np.clip(L * 1.25, 0, 1); tot = np.zeros_like(H); a = 1.; w = wl0; exg = np.zeros_like(H); eyg = np.zeros_like(H)
    for o in range(octv):
        gx2, gy2 = gx + exg * 1.1, gy + eyg * 1.1; L2 = np.hypot(gx2, gy2) + 1e-6; ux, uy = -gy2 / L2, gx2 / L2      # across the slope
        px, py = X / w, Y / w; ix, iy = np.floor(px), np.floor(py); fx, fy = px - ix, py - iy; cs = 0; wt = 0; dvx = 0
        for i in range(-1, 3):
            for j in range(-1, 3):
                r = (np.sin((ix + i) * 127.1 + (iy + j) * 311.7 + o * 17.7) * 43758.5453) % 1; r2 = (np.sin((ix + i) * 269.5 + (iy + j) * 183.3 + o * 7.3) * 43758.5453) % 1; qx, qy = fx - i - r * .5, fy - j - r2 * .5; ww = np.exp(-2. * (qx * qx + qy * qy)); ph = (qx * ux + qy * uy) * 6.2832; cs = cs + np.cos(ph) * ww; dvx = dvx - np.sin(ph) * ww; wt = wt + ww
        e = cs / wt; de = dvx / wt * 6.2832 / w; f = a * amp * slope; tot += f * (e - .35); exg += de * ux * f; eyg += de * uy * f; a *= .43; w *= .5
    return H + tot
H = gullies(H, np.clip(hv * .30, 0, 52) * keep, 260., 5); print('gullies', round(time.time() - t0, 1))
# hydraulic erosion, virtual pipes on half and full grids, then thermal slumping
def hydro(H, cell, it, rain=.012, Kc=.5, Ks=.35, Kd=.3, seed=1):
    b = H.copy(); h0 = H.copy(); d = np.zeros_like(b); s = np.zeros_like(b); F = [np.zeros_like(b) for _ in range(4)]; dt_ = .16; A = 20 * dt_ / cell * 9.8 * .05; r = np.random.RandomState(seed); tot = np.zeros_like(b)
    for k in range(it):
        if k % 3 == 0: d += rain * 3 * (.6 + .8 * nd.gaussian_filter(r.rand(*b.shape), 1))
        z = b + d; fs = []
        for n_, (ax, sg) in enumerate(((1, -1), (1, 1), (0, -1), (0, 1))): q = np.roll(z, sg, ax); f = np.maximum(0, F[n_] * .98 + A * (z - q)); (f.__setitem__((slice(None), 0 if sg == 1 else -1), 0) if ax == 1 else f.__setitem__((0 if sg == 1 else -1,), 0)); fs.append(f)
        o = sum(fs); k_ = np.minimum(1, d * cell * .05 / (o * dt_ + 1e-9)); F = [f * k_ for f in fs]; inn = np.roll(F[1], -1, 1) + np.roll(F[0], 1, 1) + np.roll(F[3], -1, 0) + np.roll(F[2], 1, 0); d2 = np.maximum(d + dt_ * (inn - sum(F)) / (cell * .05), 0); u = (np.roll(F[0], 1, 1) - F[1] + F[0] - np.roll(F[1], -1, 1)) * .5; v = (np.roll(F[2], 1, 0) - F[3] + F[2] - np.roll(F[3], -1, 0)) * .5; dm = (d + d2) * .5 + .02; u, v = np.clip(u / dm, -8, 8), np.clip(v / dm, -8, 8); d = d2
        gy, gx = np.gradient(b, cell); sn = np.clip(np.hypot(gx, gy), .05, 1.4); C = Kc * sn * np.hypot(u, v) * np.minimum(d * 6, 1); er = np.where(C > s, Ks * (C - s), Kd * (C - s)) * dt_; er = np.clip(er, -.25, .25); b -= er; s += er; yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]]; s = nd.map_coordinates(s, [yy - v * dt_ / cell * 3, xx - u * dt_ / cell * 3], order=1, mode='nearest'); d *= .985; tot += np.hypot(u, v) * d
    return b, tot
def thermal(H, cell, it, tan):
    b = H.copy()
    for k in range(it):
        for ax, sg in ((1, 1), (1, -1), (0, 1), (0, -1)): q = np.roll(b, sg, ax); e = np.maximum(b - q - tan * cell, 0) * .22; e[[0, -1]] = 0; e[:, [0, -1]] = 0; b -= e; b += np.roll(e, -sg, ax)
    return b
kp = keep
Hs = nd.zoom(H, .5, order=1); Hh, _ = hydro(Hs, CELL * 2, 170); dH = nd.zoom(Hh - Hs, (H.shape[0] / Hs.shape[0], H.shape[1] / Hs.shape[1]), order=1); H = H + 3.2 * np.clip(dH, -14, 10) * kp; Hh, flow = hydro(H, CELL, 90, seed=3); H = H + 2.4 * np.clip(Hh - H, -8, 6) * kp; print('hydro', round(time.time() - t0, 1))
tan = 1.0 + .85 * ss(.1, .6, fb(X, Y, 1 / 120, 3, 81)) ; H = H * (1 - kp) + thermal(H, CELL, 40, tan) * kp
# snow settles: fills hollows and softens gentle ground, leaves faces and aretes sharp
rock = H.copy(); gy, gx = np.gradient(nd.gaussian_filter(rock, .8), CELL); sl = np.hypot(gx, gy); hold = ss(1.42, .85, sl); bl = nd.gaussian_filter(rock, 2.2); dep = hold * (1.1 + np.clip(bl - rock, -1.2, 3.5)); snow = nd.gaussian_filter(rock + dep, .7) * hold + rock * (1 - hold); H = np.where(hold > .02, np.maximum(snow, rock * 1.), rock)
gy, gx = np.gradient(H, CELL); sl = np.hypot(gx, gy); cv = nd.gaussian_filter(H, 3) - H; mask = ss(1.50, 1.12, sl + .20 * fb(X, Y, 1 / 26, 4, 91) - .055 * np.clip(cv, -3, 3) - .1 * ss(200, 600, H)); mask = np.maximum(mask, ss(22, 9, dt) * (sl < 1.4))
np.savez_compressed(os.path.join(OUT, 'terrain.npz'), H=H.astype(np.float32), mask=mask.astype(np.float32), flow=nd.gaussian_filter(flow, 1).astype(np.float32), meta=np.array([X0, Y0, CELL, SEA]), river=V.astype(np.float32)); print('saved', round(time.time() - t0, 1), 's  size', round(os.path.getsize(os.path.join(OUT, 'terrain.npz')) / 2**20, 1), 'MB  H', H.min().round(1), H.max().round(1))
from PIL import Image
def shade(H, mask, az, el): gy, gx = np.gradient(H, CELL); n = np.stack([-gx, -gy, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; l = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)]); return np.clip((n * l).sum(-1), 0, 1)
s1, s2 = shade(H, mask, np.radians(60), np.radians(22)), shade(H, mask, np.radians(150), np.radians(50)); c = np.where(mask[..., None] > .5, [.85, .9, 1.], [.42, .42, .5]) * (s1[..., None] * np.array([1., .7, .55]) + s2[..., None] * np.array([.35, .45, .7])); c = np.where((H < SEA + 1)[..., None], [.05, .1, .2], c)
for w in ('main', 'branch'):
    T = (K._M if w == 'main' else K._B)['p'][::2]; i, j = ((T[:, 1] - Y0) / CELL).astype(int), ((T[:, 0] - X0) / CELL).astype(int); ok = (i > 0) & (i < NY) & (j > 0) & (j < NX); c[i[ok], j[ok]] = [1, .2, .1]
Image.fromarray((np.clip(c, 0, 1)[::-1]**.6 * 255).astype(np.uint8)).save(os.path.join(ROOT, '11_preview_renders', 'peaks', '_map.png'))
