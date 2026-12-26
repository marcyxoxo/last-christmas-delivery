"""PEAKS railway alignment. Pure numpy. Main line and branch as smooth curves by distance in metres (z = rail top)."""
import numpy as np
JUNCTION = 400.          # main-line distance where the branch leaves
VIA = (6., 152.)         # viaduct from / to
PORTAL = 0.              # tunnel mouth
AVAL = 490.              # centre of the avalanche on the main line
GAUGE = 1.2
_MH = [(-200, -10), (0, -10), (160, 14), (250, -8), (330, -6), (400, 6), (440, 8), (520, -12), (600, 14), (720, 70), (1000, 92)]
_MZ = [(-200, 0), (150, 0), (400, 1.6), (600, 3.), (1000, 5.)]
_BH = [(0, 6), (10, 5.3), (120, -60), (210, -44), (330, 6), (470, -6), (600, 4)]
_BZ = [(0, 0), (14, -.05), (60, -2.), (200, -12.), (600, -40.)]
def _interp(tab, s):
    a = np.array(tab, float); s = np.asarray(s, float); i = np.clip(np.searchsorted(a[:, 0], s, 'right') - 1, 0, len(a) - 2)
    t = np.clip((s - a[i, 0]) / (a[i + 1, 0] - a[i, 0]), 0, 1); t = t * t * (3 - 2 * t); return a[i, 1] + (a[i + 1, 1] - a[i, 1]) * t
def _build(tab, zt, s0, s1, start, ds=.25):
    s = np.arange(s0, s1 + ds, ds); h = np.radians(_interp(tab, s)); c, n = np.cos(h), np.sin(h); x = np.r_[0, np.cumsum((c[1:] + c[:-1]) * .5 * ds)]; y = np.r_[0, np.cumsum((n[1:] + n[:-1]) * .5 * ds)]
    k = int(round((start[0] - s0) / ds)); x += start[1] - x[k]; y += start[2] - y[k]; k_ = np.ones(33) / 33; z = _interp(zt, s); z = np.convolve(np.pad(z, 16, 'edge'), k_, 'valid'); return dict(s=s, p=np.c_[x, y, z], ds=ds)
_M = _build(_MH, _MZ, -200, 1000, (0, 0, 0)); _j = int(round((JUNCTION + 200) / .25)); _B = _build(_BH, _BZ, 0, 600, (0, _M['p'][_j, 0], _M['p'][_j, 1])); _B['p'][:, 2] += _M['p'][_j, 2] - _B['p'][0, 2]
def track_points(s, branch=False):
    """Positions Nx3 (rail top, track centre) and unit tangents Nx3 at distances s (metres). branch=True: past JUNCTION the points follow the branch."""
    s = np.atleast_1d(np.asarray(s, float)); P = np.stack([np.interp(s, _M['s'], _M['p'][:, i]) for i in range(3)], 1)
    if branch: b = s > JUNCTION; P[b] = np.stack([np.interp(s[b] - JUNCTION, _B['s'], _B['p'][:, i]) for i in range(3)], 1)
    def at(q):
        R = np.stack([np.interp(q, _M['s'], _M['p'][:, i]) for i in range(3)], 1)
        if branch: b = q > JUNCTION; R[b] = np.stack([np.interp(q[b] - JUNCTION, _B['s'], _B['p'][:, i]) for i in range(3)], 1)
        return R
    T = at(s + .3) - at(s - .3); T /= np.linalg.norm(T, axis=1)[:, None]; return P, T
def frame(s, branch=False):
    """Position, tangent, left (uphill) and up vectors."""
    P, T = track_points(s, branch); Lf = np.c_[-T[:, 1], T[:, 0], np.zeros(len(T))]; Lf /= np.linalg.norm(Lf, axis=1)[:, None]; return P, T, Lf, np.cross(T, Lf)
def at(s, d=0., h=0., branch=False):
    """World point at distance s, d metres left of the track centre and h above the rail top."""
    P, T, Lf, U = frame(np.atleast_1d(s), branch); return P + Lf * np.atleast_1d(d)[:, None] + np.array([0, 0, 1.]) * np.atleast_1d(h)[:, None]
def nearest(xy, which='main', chunk=20000, lim=(-60, 760)):
    """For points Nx2: distance along, signed offset (left +), rail z of the nearest point on that line."""
    K = _M if which == 'main' else _B; q = (K['s'] >= lim[0]) & (K['s'] <= lim[1]); q[::1] &= True; S, Q = K['s'][q][::2], K['p'][q][::2]; xy = np.asarray(xy, np.float32); out = np.empty((len(xy), 3))
    T = np.gradient(Q[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Qf = Q[:, :2].astype(np.float32)
    for a in range(0, len(xy), chunk):
        d = xy[a:a + chunk]; D = (d[:, None, 0] - Qf[None, :, 0])**2 + (d[:, None, 1] - Qf[None, :, 1])**2; i = D.argmin(1); e = d - Q[i, :2]; al = (e * T[i]).sum(1); off = e[:, 1] * T[i, 0] - e[:, 0] * T[i, 1]
        out[a:a + chunk, 0] = S[i] + np.clip(al, -.5, .5); out[a:a + chunk, 1] = np.where((i == 0) | (i == len(S) - 1), np.sign(off + 1e-9) * np.sqrt(D[np.arange(len(d)), i]), off); out[a:a + chunk, 2] = Q[i, 2]
    return out
