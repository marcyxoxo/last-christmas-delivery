"""Instruments. A sustained instrument is an ensemble of players, each a band-limited oscillator with its own tuning,
drift, vibrato, timing and seat; brightness follows loudness; each seat group runs through its own body and stage position.
Plucked, struck and metal instruments are sums of decaying modes."""
from dsp import *
from functools import lru_cache

CR = 64
RANGE = 20.0  # dB between v = 0 and v = 1
TN = 4096


class Note:
    __slots__ = "inst t d m v art dyn prev gl tag vow".split()

    def __init__(s, **k):
        for a in s.__slots__:
            setattr(s, a, k.get(a))


# ------------------------------------------------------------------ spectra (harmonic amplitudes for brightness 0..1)
K = 5
B5 = np.linspace(0, 1, K)[:, None]


def harm(f0, top=15000, mx=150):
    return np.arange(1, max(2, min(mx, int(top / f0))) + 1)


def sp_string(scale):
    def f(f0, r):
        n = harm(f0)
        F = n * f0
        beta = r.uniform(.075, .15)
        fc = scale * 2200 * (3.4 ** B5)
        a = (1 / n) * (0.35 + 0.65 * np.abs(np.sin(np.pi * n * beta))) / np.sqrt(1 + (F / fc) ** 2.8)
        return a * np.exp(.12 * r.standard_normal(len(n)))
    return f


def sp_brass(lo, hi, k0, k1, f_lo, pk=None):
    def f(f0, r):
        n = harm(f0)
        F = n * f0
        fc = lo * (hi / lo) ** B5
        k = k0 + (k1 - k0) * B5
        a = (1 + (F / fc) ** 2) ** (-k) * np.minimum(1, (F / f_lo)) ** .7
        if pk:
            a = a * (1 + .7 * bump(F, pk, .45))
        return a * np.exp(.07 * r.standard_normal(len(n)))
    return f


def sp_clar(f0, r):
    n = harm(f0)
    F = n * f0
    ev = .035 + .5 * (1 / (1 + (1900 / F) ** 3))
    a = np.where(n % 2 == 1, 1.0, ev) * (1 + (F / (680 * 3.0 ** B5)) ** 2) ** -1.6
    return a * np.exp(.1 * r.standard_normal(len(n)))


def sp_flute(f0, r):
    n = harm(f0)
    reg = np.clip(np.log2(f0 / 350), 0, 2)
    base = np.array([1, .55, .30, .13, .07, .035, .018, .01])
    a = np.where(n <= 8, base[np.minimum(n, 8) - 1], .01 * (8 / n) ** 3)
    return a * np.where(n > 1, (.35 + .85 * B5) * .82 ** (reg * np.minimum(n - 1, 3)), 1)


def sp_bsn(f0, r):
    n = harm(f0)
    F = n * f0
    a = (.22 + 1.25 * bump(F, 480, .42) + .38 * bump(F, 1150, .3)) / (1 + (F / (1400 * 1.9 ** B5)) ** 2.6)
    return a * np.exp(.1 * r.standard_normal(len(n)))


def sp_voice(f0, r):
    n = harm(f0)
    F = n * f0
    return n ** (-1.25 + .35 * B5) / np.sqrt(1 + (F / 5000) ** 4) * np.exp(.08 * r.standard_normal(len(n)))


def tables(amps, r):
    """(K, H) amplitudes -> (K, TN) single-cycle waves of unit rms"""
    H = min(amps.shape[1], TN // 2 - 1)
    X = np.zeros((K, TN // 2 + 1), complex)
    X[:, 1:H + 1] = amps[:, :H] * np.exp(-1j * (np.pi / 2 + .25 * r.standard_normal(H)))
    w = np.fft.irfft(X, axis=1)
    return (w / np.sqrt(np.mean(w ** 2, axis=1, keepdims=True))).astype(np.float32)


# ------------------------------------------------------------------ bodies
def body(name, env, modes, qlo=12, qhi=34, mix=.5, dens=(200, 6500, 70), taps=3600):
    """instrument body: a smooth radiation curve with individual wood and air resonances standing on it (peaks, never holes)"""
    r = rng("body" + name)
    f = np.exp(np.linspace(np.log(20), np.log(20000), 3000))
    g = db(np.interp(np.log(f), np.log([e[0] for e in env]), [e[1] for e in env]))
    m = np.full(len(f), .62)
    fm = list(modes) + list(np.exp(np.sort(r.uniform(np.log(dens[0]), np.log(dens[1]), dens[2] // 2))))
    for i, q in enumerate(fm):
        q *= r.uniform(.96, 1.04)
        Q = r.uniform(qlo, qhi) * (1 if q < 2000 else .6)
        m += mix * (1.9 if i < len(modes) else r.uniform(.2, 1.3)) / np.sqrt(1 + ((f - q) * 2 * Q / q) ** 2)
    return minphase(f, g * m, taps, 32768)


ENV_VN = [(20, -60), (150, -34), (210, -14), (280, -1), (350, -3), (470, 0), (560, 0), (750, 0), (1000, 1), (1500, 1), (2100, 1), (2700, 2), (3400, -1), (4500, -6), (6500, -13), (10000, -25), (20000, -60)]
ENV_VA = [(20, -60), (100, -30), (140, -10), (220, 1), (300, -3), (380, 1), (480, 1), (700, 1), (950, 0), (1400, -2), (2000, -3), (2700, -7), (3600, -12), (6000, -23), (20000, -60)]
ENV_VC = [(20, -60), (50, -24), (75, -6), (100, 1), (150, -1), (190, 3), (250, 2), (400, 0), (600, -1), (900, -1), (1400, -3), (2000, -7), (3000, -14), (5000, -27), (20000, -60)]
ENV_CB = [(20, -50), (36, -14), (55, -1), (75, 1), (110, 2), (160, 0), (300, -1), (500, -3), (800, -6), (1300, -11), (2200, -19), (4000, -32), (20000, -60)]
FLAT = None


def bodies(kind, nb):
    o = []
    for b in range(nb):
        n = f"{kind}{b}"
        if kind == "vn":
            h = body(n, ENV_VN, (278, 405, 462, 545))
        elif kind == "va":
            h = body(n, ENV_VA, (222, 330, 380, 450), dens=(170, 5000, 60))
        elif kind == "vc":
            h = body(n, ENV_VC, (98, 172, 196, 290), dens=(110, 3600, 60))
        elif kind == "cb":
            h = body(n, ENV_CB, (62, 98, 118, 170), dens=(70, 2200, 44), qhi=26)
        elif kind == "hp":
            h = body(n, [(20, -40), (60, -12), (120, 0), (200, 2), (350, 1), (700, 0), (1500, -2), (3000, -6), (6000, -14), (20000, -45)], (118, 205, 330), mix=.4, qhi=22, dens=(90, 4000, 50))
        elif kind == "pn":
            h = body(n, [(20, -40), (45, -12), (90, 0), (180, 2), (400, 1), (900, -1), (2000, -5), (4000, -13), (8000, -26), (20000, -55)], (62, 88, 131, 190), mix=.45, qlo=10, qhi=26, dens=(80, 3500, 70))
        else:
            h = np.array([1.0])
        o.append(h)
    return o


VOW = {"oo": [(320, 1, 70), (780, .28, 90), (2350, .045, 150), (3200, .03, 200)], "oh": [(480, 1, 80), (880, .5, 100), (2500, .08, 150), (3250, .05, 200)],
       "ah": [(720, 1, 100), (1180, .62, 120), (2750, .36, 170), (3500, .22, 230), (4600, .04, 400)]}


def vowel_fir(v, scale):
    f = np.concatenate([np.linspace(20, 7000, 700), [9000, 20000]])
    m = np.zeros(len(f)) + .004
    for c, a, bw in VOW[v]:
        c *= scale
        m += a / np.sqrt(1 + ((f - c) / (bw * .9)) ** 2) * np.where(f < c, (f / c) ** .35, 1)
    return minphase(f, m / m.max(), 1024)


# ------------------------------------------------------------------ ensemble set-up. pos = seat groups (x, y) metres
E = {
    "vn1": dict(P=14, spec=sp_string(1.0), body="vn", pos=[(-7.2, 4.2), (-5.4, 3.4), (-6.2, 6.4), (-3.9, 5.2)], vib=(17, 5.7), att=.085, rel=.16, nz=.055, nb=(900, 5200)),
    "vn2": dict(P=12, spec=sp_string(.93), body="vn", pos=[(-3.4, 4.0), (-2.2, 5.6), (-4.4, 7.4), (-1.0, 6.6)], vib=(16, 5.5), att=.09, rel=.17, nz=.055, nb=(900, 5000)),
    "va": dict(P=10, spec=sp_string(.8), body="va", pos=[(1.2, 4.8), (2.6, 5.6), (1.6, 7.2), (3.6, 7.4)], vib=(15, 5.3), att=.095, rel=.18, nz=.055, nb=(600, 3800)),
    "vc": dict(P=8, spec=sp_string(.62), body="vc", pos=[(4.2, 3.8), (5.6, 4.8), (5.2, 6.6), (6.8, 6.2)], vib=(15, 5.1), att=.10, rel=.2, nz=.05, nb=(400, 2600)),
    "cb": dict(P=6, spec=sp_string(.45), body="cb", pos=[(7.4, 6.8), (8.6, 7.8), (8.2, 9.2)], vib=(8, 4.7), att=.12, rel=.22, nz=.045, nb=(250, 1500)),
    "hn": dict(P=6, spec=sp_brass(430, 1500, 1.6, 1.3, 330), pos=[(-4.6, 9.6), (-3.2, 10.0), (-1.8, 9.8)], vib=(3, 5.0), att=.06, rel=.13, nz=.016, nb=(500, 3000), blip=14, damp=4200, dirg=.62),
    "tp": dict(P=3, spec=sp_brass(900, 2900, 1.6, 1.25, 600, 1250), pos=[(1.4, 10.6), (2.6, 10.8), (3.8, 10.8)], vib=(6, 5.4), att=.035, rel=.1, nz=.012, nb=(900, 5000), blip=10, damp=6500, dirg=.75),
    "tb": dict(P=4, spec=sp_brass(480, 1800, 1.6, 1.28, 230, 520), pos=[(4.6, 10.6), (6.0, 10.6)], vib=(4, 4.8), att=.05, rel=.13, nz=.014, nb=(400, 3000), blip=12, damp=5000, dirg=.75),
    "tu": dict(P=2, spec=sp_brass(200, 640, 1.4, 1.1, 90), pos=[(7.2, 10.8)], vib=(3, 4.6), att=.07, rel=.16, nz=.014, nb=(200, 1400), blip=10, damp=3500),
    "fl": dict(P=2, spec=sp_flute, pos=[(-1.4, 7.4)], vib=(16, 5.2), att=.045, rel=.09, nz=.05, nb=(1200, 6000), ns=.35),
    "cl": dict(P=1, spec=sp_clar, pos=[(1.0, 7.8)], vib=(4, 4.6), att=.045, rel=.10, nz=.013, nb=(900, 5000), ns=.3, warm=5200),
    "bn": dict(P=1, spec=sp_bsn, pos=[(2.4, 8.2)], vib=(7, 4.9), att=.04, rel=.09, nz=.014, nb=(400, 3000), ns=.3, warm=4600),
    "chw": dict(P=20, spec=sp_voice, vow=1.10, pos=[(-6.0, 13), (-2.8, 13.6), (.6, 13.2), (3.6, 13.6)], vib=(34, 5.4), att=.22, rel=.34, nz=.05, nb=(500, 7000), ns=1.4, jit=7),
    "chm": dict(P=16, spec=sp_voice, vow=.96, pos=[(-4.0, 14.4), (-.8, 14.6), (2.4, 14.4), (5.8, 14.2)], vib=(28, 5.1), att=.22, rel=.34, nz=.04, nb=(300, 6000), ns=1.3, jit=7),
}


@lru_cache(None)
def noise_buf(lo, hi):
    return noise_tf(SR * 11, lambda t, f: band(f, lo, hi, .8) * tilt(f, 1000, -3), rng(f"nz{lo}{hi}"), 1024) * 2.2


def ens(c, m, d, v, art="sus", dyn=None, prev=None, gl=None, r=None, P=None, dyn_pre=0.0):
    """one note by a whole section -> (seat groups, n) starting `PRE` seconds before the note"""
    f0 = float(mtof(m))
    P = P or c["P"]
    nb = len(c["pos"])
    PRE = .03
    solo = P <= 2
    ns = c.get("ns", 1.0)
    short = art in ("spic", "stac", "marc")
    trem = art == "trem"
    # envelope (seconds)
    if art == "spic":
        ln = min(d, .42)
        att, tau = .007 + .004 * (c["P"] < 11), .055 + .035 * np.clip((72 - m) / 36, 0, 1)
        n = N(PRE + ln * .4 + .42)
    elif art == "stac":
        hold, att, rel = max(.05, min(d * .5, .2)), c["att"] * .55, .07
        n = N(PRE + hold + .5)
    elif art == "marc":
        att, rel = c["att"] * (.75 if c.get("blip") else .45), c["rel"]
        n = N(PRE + d + rel * 2.2 + .05)
    else:
        att = c["att"] * (1.25 - .55 * min(1, v * (dyn[0][1] if dyn else 1))) * (.55 if prev else 1)
        rel = c["rel"]
        if d < .3:
            att, rel = min(att, d * .4), min(rel, .12)
        n = N(PRE + d + rel * 2.2 + .05)
    nc = n // CR + 2
    tc = np.arange(nc) * CR / SR - PRE
    # loudness curve
    lev = np.full(nc, float(v))
    if dyn:
        lev = lev * np.interp(tc, [p[0] for p in dyn], [p[1] for p in dyn])
    tabs = [tables(c["spec"](f0, r), r) for _ in range(1 if solo else 3)]
    out = np.zeros((nb, n), np.float32)
    nzb = noise_buf(*c["nb"])
    vd, vr = c["vib"]
    tg = np.arange(n) / CR
    ti = tg.astype(np.int32)
    tf = (tg - ti).astype(np.float32)

    def up(x):
        return (x[ti] + (x[np.minimum(ti + 1, nc - 1)] - x[ti]) * tf)
    for p in range(P):
        off = r.normal(0, .004 if solo else (.007 if short else .012))
        off = float(np.clip(off, -.022, .03))
        tp_ = tc - off
        # pitch in cents
        ce = r.normal(0, 1.5 if solo else c.get("det", 5.5)) + 3.0 * ns * slow_noise(nc, 2.2, r, SR / CR)
        if c.get("jit"):
            ce = ce + c["jit"] * .5 * slow_noise(nc, 9, r, SR / CR)
        if not short:
            on = np.clip((tp_ - r.uniform(.10, .28)) / .35, 0, 1) if not prev else np.clip((tp_ + .1) / .3, .35, 1)
            rate = vr * r.uniform(.93, 1.08) * (1 + .05 * slow_noise(nc, 1.5, r, SR / CR))
            depth = vd * r.uniform(.75, 1.25) * (.55 + .6 * np.clip(lev, 0, 1)) * (.4 if trem else 1)
            ce = ce + depth * on * np.sin(r.uniform(0, TAU) + TAU * np.cumsum(rate) * CR / SR)
        else:
            ce = ce + 9 * np.exp(-np.maximum(tp_, 0) / .02)
        if c.get("blip") and not prev:
            ce = ce - c["blip"] * r.uniform(.5, 1.8) * np.exp(-np.maximum(tp_, 0) / .025)
        if prev and abs(prev - m) <= 9 and (solo or r.random() < .7) and not c.get("blip"):
            tl = r.uniform(.035, .07) * (1.3 if c["P"] > 6 else .55)
            u = np.clip((tp_ + tl * .4) / tl, 0, 1)
            ce = ce + 100 * (prev - m) * (1 - u * u * (3 - 2 * u))
        if gl:
            ce = ce + 100 * np.interp(tp_, [g[0] for g in gl], [g[1] for g in gl])
            k = max(3, int(.12 * SR / CR) | 1)
            ce = np.convolve(np.pad(ce, k // 2, mode="edge"), np.hanning(k + 2)[1:-1] / np.hanning(k + 2).sum(), "valid")
        # amplitude and brightness
        if art == "spic":
            a = np.clip(tp_ / att, 0, 1)
            a = np.sin(a * np.pi / 2) ** 2 * np.exp(-np.maximum(tp_ - att, 0) / tau)
            a[tp_ > .36] *= np.exp(-(tp_[tp_ > .36] - .36) / .015)
            br = .25 + .75 * a
        else:
            e = hold if art == "stac" else d
            a = np.sin(np.clip(tp_ / att, 0, 1) * np.pi / 2) ** 2
            if art in ("marc", "stac"):
                a = a * (.72 + .5 * np.exp(-np.maximum(tp_ - att, 0) / .09))
            q = np.clip((tp_ - e) / (rel * r.uniform(.85, 1.2) * 1.8), 0, 1)
            a = a * (np.cos(q * np.pi / 2) ** 2) * (1 - q) ** .5
            br = .35 + .65 * a
        a = a * (1 + (.05 if not solo else .045) * slow_noise(nc, 5, r, SR / CR))
        if trem:
            rt = r.uniform(11.5, 14.5)
            ph = r.uniform(0, 1) + np.cumsum(rt * (1 + .08 * slow_noise(nc, 3, r, SR / CR))) * CR / SR
            w = np.abs(2 * (ph % 1) - 1)
            a = a * (.38 + .62 * np.clip(1.7 * (1 - w), 0, 1) ** .7)
        L = np.clip(lev, 0, 1.15)
        g = 10 ** (RANGE * (L - 1) / 20) * np.minimum(1, L / .12) * a
        b = np.clip(L * br * r.uniform(.92, 1.08), 0, .999) * (K - 1)
        fi = f0 * 2 ** (ce / 1200)
        ph = np.cumsum(up(fi)) * (TN / SR) + r.uniform(0, TN if not solo else 1)
        i0 = ph.astype(np.int64)
        fr = (ph - i0).astype(np.float32)
        i0 &= TN - 1
        i1 = (i0 + 1) & (TN - 1)
        T = tabs[p % len(tabs)]
        bu = up(b)
        k0 = np.minimum(bu.astype(np.int32), K - 2)
        kf = (bu - k0).astype(np.float32)
        T_ = T.ravel()
        s0 = T_[k0 * TN + i0] * (1 - fr) + T_[k0 * TN + i1] * fr
        s1 = T_[(k0 + 1) * TN + i0] * (1 - fr) + T_[(k0 + 1) * TN + i1] * fr
        s = s0 + (s1 - s0) * kf
        # bow / breath noise, partly in step with the cycle
        nl = c["nz"] * (1 if not short else 1.5)
        j = r.integers(0, len(nzb) - n)
        nzs = nzb[j:j + n] * (.45 + .8 * (i0 < TN // 3)) * nl
        if art == "spic" or (not prev and not solo):
            nzs = nzs * (1 + (2.2 if short else 1.0) * up(np.exp(-np.maximum(tp_, 0) / .018)))
        out[p % nb] += ((s + nzs) * up(g) * (1.9 if art == "spic" else 1.0)).astype(np.float32)
    out *= 1 / np.sqrt(P)
    if c.get("warm"):
        out = lp(out, c["warm"], 1).astype(np.float32)
    return fade(out, .002, .012), PRE


# ------------------------------------------------------------------ plucked
def pluck(c, m, v, r, kind):
    f0 = float(mtof(m))
    nb = len(c["pos"]) if kind == "pizz" else 1
    if kind == "pizz":
        base = {"vn": .52, "va": .7, "vc": 1.15, "cb": 1.7}[c["body"]]
        T0 = base * (c_ref[c["body"]] / f0) ** .55
        P, fcut, spread = max(6, c["P"] - 3), 1500 + 3300 * v, .0085
        fd, pw, pp, top = 1500, 1.15, (.12, .22), 7000
    else:
        T0 = float(np.clip(5.2 * (131 / f0) ** .62, .9, 8))
        P, fcut, spread = 1, 1100 + 3600 * v, 0
        fd, pw, pp, top = 2300, 1.2, (.27, .36), 9000
    n = N(min(T0 * 1.1 + .1, 6))
    t = np.arange(n) / SR
    out = np.zeros((nb, n + N(.05)))
    for p in range(P):
        f = f0 * 2 ** (r.normal(0, 5 if P > 1 else .8) / 1200)
        k = np.arange(1, max(2, min(40, int(top / f))) + 1)
        q = r.uniform(*pp)
        B = 2.5e-5 if kind == "pizz" else 6e-5
        F = k * f * np.sqrt(1 + B * k * k)
        a = np.abs(np.sin(np.pi * k * q)) / k ** pw * np.exp(-(F / fcut) ** 1.1)
        T = T0 / (1 + (F / fd) ** 1.25) * np.exp(.1 * r.standard_normal(len(k)))
        x = np.zeros(n)
        glide = TAU * f0 * .0045 * .03 * (1 - np.exp(-t / .03))
        for i in range(len(k)):
            nn = min(n, N(T[i] * 1.1) + 1)
            x[:nn] += a[i] * np.sin(TAU * F[i] * t[:nn] + glide[:nn] * k[i] + (0 if i % 2 else np.pi) * 0) * np.exp(-6.908 * t[:nn] / T[i])
        x *= 1 - np.exp(-t / .0011)
        # finger: a soft low knock and skin noise
        nn = N(.05)
        x[:nn] += (.10 * v + .02) * lp(r.standard_normal(nn), 1900 if kind == "pizz" else 1400) * np.exp(-t[:nn] / .006)
        x = fade(x, 0, .03) * r.uniform(.8, 1.15)
        o = N(max(0, r.normal(spread * 1.6, spread))) if P > 1 else 0
        o = min(o, N(.045))
        out[p % nb, o:o + n] += x
    return (out / np.sqrt(P) * (5.0 if kind == "pizz" else 1.7)).astype(np.float32)


c_ref = {"vn": 440, "va": 294, "vc": 131, "cb": 65}


# ------------------------------------------------------------------ keys and metal
def piano(m, d, v, r, pedal=True):
    """felt piano: three slightly detuned strings a note, two-stage decay, soft hammer"""
    f0 = float(mtof(m))
    B = 1.9e-4 * 2 ** ((m - 60) / 9.0) if m > 45 else 1.1e-4 * 2 ** ((45 - m) / 14)
    T0 = float(np.clip(9.5 * (262 / f0) ** .55, 1.6, 15))
    n = N(min(T0 * .9, 8) if pedal else d + .35)
    t = np.arange(n) / SR
    k = np.arange(1, max(2, min(34, int(6500 / f0))) + 1)
    F = k * f0 * np.sqrt(1 + B * k * k)
    fc = 520 + 1500 * v + .85 * f0
    a = np.abs(np.sin(np.pi * k / 7.6)) * k ** -.55 * np.exp(-(F / fc) ** .95)
    a /= np.sqrt((a ** 2).sum())
    out = np.zeros(n)
    for i in range(len(k)):
        T = T0 / (1 + (F[i] / 1500) ** 1.1)
        ds = np.array([-1, .15, 1]) * r.uniform(.25, .6) + r.normal(0, .08, 3)
        env = .75 * np.exp(-6.908 * t / (T * .6)) + .25 * np.exp(-6.908 * t / T)
        s = sum(np.sin(TAU * F[i] * 2 ** (x / 1200) * t + r.normal(0, .15)) for x in ds) / 3
        out += a[i] * s * env
    out *= 1 - np.exp(-t / (.0032 - .0014 * v))
    nn = N(.16)
    th = modal([68, 97, 143, 212, 330, 515], [1, .8, .7, .4, .2, .09], [.12, .10, .08, .06, .04, .03], .16, r, .002)
    out[:nn] += .055 * (.5 + v) * th
    nn = N(.03)
    out[:nn] += .03 * lp(r.standard_normal(nn), 1500) * np.exp(-t[:nn] / .008)
    return fade(out, .0003, .25).astype(np.float32) * 1.5


def celesta(m, v, r):
    f = float(mtof(m))
    T = float(np.clip(2.6 * (523 / f) ** .5, .8, 3.2))
    x = modal([f, f * 2.003, f * 2.76, f * 4.02, f * 5.4], [1, .10, .10 * v + .03, .05 * v, .05 * v], [T, T * .5, T * .28, T * .2, T * .10], T, r, .0016)
    y = modal([f * .5], [.05], [T * .4], T, r, .003)
    n = N(.05)
    x[:n] += (.05 + .05 * v) * bpf(r.standard_normal(n), 250, 1700) * np.exp(-np.arange(n) / SR / .007)
    return (x + y).astype(np.float32)


def glock(m, v, r):
    f = float(mtof(m))
    T = float(np.clip(3.4 * (1047 / f) ** .6, .9, 4))
    return modal([f, f * 2.756, f * 5.404, f * 1.003], [1, .20 * v + .05, .06 * v, .25], [T, T * .22, T * .08, T * .8], T, r, .0009).astype(np.float32) * .8


def xylo(m, v, r):
    f = float(mtof(m))
    return modal([f, f * 3.0, f * 6.1], [1, .32, .08 * v], [.22, .09, .04], .3, r, .0008).astype(np.float32)


def timp(m, v, r):
    f = float(mtof(m))
    T = 3.2 * (110 / f) ** .4
    q = [1, 1.504, 1.742, 2.0, 2.245, 2.494, 2.80, 3.0, 3.46, .55]
    a = [1, .62, .16, .32, .10, .18, .06, .09, .05, .22]
    fc = 260 + 700 * v
    a = [y * np.exp(-(x * f / fc) ** 1.4 * .5) for x, y in zip(q, a)]
    d = [T, T * .85, T * .25, T * .6, T * .25, T * .42, T * .2, T * .3, T * .2, .16]
    x = modal([z * f for z in q], a, d, T, r, .002)
    n = N(.09)
    x[:n] += (.22 * v + .05) * lp(r.standard_normal(n), 500 + 900 * v) * np.exp(-np.arange(n) / SR / .014)
    return x.astype(np.float32)


def bassdrum(v, r):
    n = N(1.8)
    t = np.arange(n) / SR
    f = 46 + 16 * np.exp(-t / .05)
    x = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / .38) + .35 * np.sin(TAU * np.cumsum(f * 1.6) / SR) * np.exp(-t / .16)
    x += .5 * lp(r.standard_normal(n), 240) * np.exp(-t / .07)
    x += .12 * v * lp(r.standard_normal(n), 1400) * np.exp(-t / .012)
    return fade(x, .003, .1).astype(np.float32)


def block(f, v, r):
    x = modal([f, f * 1.47, f * 2.32, f * 3.1], [1, .35, .2 * v, .08 * v], [.075, .045, .03, .02], .12, r, .0005)
    n = N(.012)
    x[:n] += .25 * bpf(r.standard_normal(n), 700, 3200) * np.exp(-np.arange(n) / SR / .003)
    return lp(x, 4200, 1).astype(np.float32)


def triangle(v, r):
    f = [1560, 2210, 3120, 4390, 5230, 6720, 8100]
    return (modal(f, [.4, .35, .6, .5, .4, .25, .14], [2.4, 2.0, 1.9, 1.5, 1.2, .8, .6], 2.4, r, .0009) * .35).astype(np.float32)


def sleigh(v, r, dur=.22):
    """a strap of about thirty small bells shaken once: many tiny collisions, no two alike"""
    n = N(dur + .3)
    x = np.zeros(n)
    for i in range(int(26 + 26 * v)):
        t0 = abs(r.normal(0, .016)) if r.random() < .6 else r.uniform(.02, dur)
        f = r.uniform(2300, 5600) * r.choice([1, 1, 1.28])
        g = modal([f, f * r.uniform(1.42, 1.6), f * r.uniform(2.0, 2.3)], [1, .45, .2], [r.uniform(.05, .16), .06, .035], .18, r, .0006)
        place(x, g, t0, r.uniform(.2, 1) * np.exp(-t0 / .12))
    return (lp(x, 7500, 1) * .11).astype(np.float32)


def cymbal(rise, fall, v, r, soft=1.0):
    """suspended cymbal: swell of `rise` s then a natural decay"""
    n = N(rise + fall)

    def mag(t, f):
        up_ = np.clip(t / max(rise, .004), 0, 1) ** 2.2 if rise > .02 else np.clip(t / .003, 0, 1)
        T = np.interp(np.log(np.maximum(f, 50)), np.log([200, 600, 2000, 5000, 12000]), [2.4, 2.6, 1.9, 1.1, .55])
        dn = np.exp(-6.908 * np.maximum(t - rise, 0) / (T * 1.5))
        br = np.where(t < rise, up_, 1)
        cut = 900 + 6500 * v * br ** 1.2 * np.exp(-np.maximum(t - rise, 0) / .7) * soft
        return up_ * dn * bump(f, 1800, 2.1) / np.sqrt(1 + (f / cut) ** 4)
    x = noise_tf(n, mag, r, 1024)
    # a few hundred plate modes give the shimmer
    fr = np.exp(r.uniform(np.log(420), np.log(8000), 110))
    m = np.zeros(n)
    t = np.arange(n) / SR
    e = bp([(0, 0), (rise, 1)] if rise > .02 else [(0, 1), (.01, 1)], n) ** 2 * np.exp(-np.maximum(t - rise, 0) / .6)
    for f in fr:
        m += np.sin(TAU * f * t + r.uniform(0, TAU)) * (900 / f) ** .25 * min(1, (f / 1000) ** 1.5)
    return fade(x + .035 * m * e, .003, .25).astype(np.float32) * .8


def brush(v, r, d=.07):
    n = N(d + .06)
    t = np.arange(n) / SR
    return (bpf(r.standard_normal(n), 900, 5200) * (1 - np.exp(-t / .004)) * np.exp(-t / (d * .45)) * .5).astype(np.float32)


KEYS = {  # one-shot instruments: positions and how far back they sit
    "pn": dict(pos=[(-1.0, 4.4)], body="pn"), "hp": dict(pos=[(-6.6, 7.6)], body="hp"), "ce": dict(pos=[(-3.4, 8.6)]), "gl": dict(pos=[(-2.2, 11.2)]), "xy": dict(pos=[(.6, 11.4)]),
    "tim": dict(pos=[(.2, 12.4)], damp=4200), "bd": dict(pos=[(-1.4, 12.8)], damp=4200), "wbh": dict(pos=[(-3.4, 11.8)]), "wbl": dict(pos=[(-2.6, 11.8)]), "tri": dict(pos=[(1.6, 12.0)]),
    "sb": dict(pos=[(3.0, 11.4)]), "cym": dict(pos=[(2.2, 12.2)]), "br": dict(pos=[(-.4, 11.0)]),
}


@lru_cache(4000)
def shot(inst, art, m, vq, rr, d=0.0):
    """cached one-shot samples with round-robin variants"""
    r = rng(f"{inst}{art}{m}{vq}{rr}{d}")
    v = vq / 8
    if art == "pizz":
        return pluck(E[inst], m, v, r, "pizz")
    if art == "spic":
        return ens(E[inst], m, .3, v, "spic", r=r)[0]
    return {"hp": lambda: pluck(KEYS["hp"], m, v, r, "harp"), "pn": lambda: piano(m, d, v, r), "ce": lambda: celesta(m, v, r), "gl": lambda: glock(m, v, r), "xy": lambda: xylo(m, v, r),
            "tim": lambda: timp(m, v, r), "bd": lambda: bassdrum(v, r), "wbh": lambda: block(980 * r.uniform(.99, 1.01), v, r), "wbl": lambda: block(735 * r.uniform(.99, 1.01), v, r),
            "tri": lambda: triangle(v, r), "sb": lambda: sleigh(v, r), "br": lambda: brush(v, r)}[inst]()


def amp(v):
    return 10 ** (RANGE * (v - 1) / 20) * min(1, v / .1)


def render(inst, notes, total):
    """all notes of one instrument -> (2, n) with body and early reflections of its seats"""
    c = E.get(inst) or KEYS[inst]
    nb = len(c["pos"])
    n = N(total)
    bus = np.zeros((nb, n), np.float32)
    bus2 = np.zeros((nb, n), np.float32) if c.get("vow") else None
    rr = {}
    for i, q in enumerate(notes):
        r = rng(f"{inst}{i}{q.m}")
        if q.art in ("pizz", "spic") or inst in KEYS and inst != "cym":
            vq = int(np.clip(round(q.v * 8), 1, 8))
            k = (q.m, vq)
            rr[k] = rr.get(k, -1) + 1
            x = shot(inst, q.art if q.art in ("pizz", "spic") else "hit", q.m, vq, rr[k] % (5 if q.art == "spic" or inst in ("sb", "wbh", "wbl", "br") else 3))
            place(bus, x, q.t - (.03 if q.art == "spic" else 0), amp(q.v) if q.art != "spic" else amp(q.v) / amp(vq / 8))
        elif inst == "cym":
            place(bus, cymbal(q.d if q.art == "swell" else 0, 2.6, q.v, r)[None], q.t, amp(q.v))
        else:
            x, pre = ens(c, q.m, q.d, q.v, q.art, q.dyn, q.prev, q.gl, r)
            place(bus2 if q.vow == "ah" and bus2 is not None else bus, x, q.t - pre)
    out = np.zeros((2, n), np.float32)
    bd = bodies(c.get("body"), nb)
    for b in range(nb):
        x, y = c["pos"][b]
        ir = early_ir(x, y, damp=c.get("damp", 6500), direct=c.get("dirg", 1.0))
        src = [bus[b]]
        hh = [bd[b]]
        if bus2 is not None:
            s = c["vow"] * (1 + .035 * (b - (nb - 1) / 2))
            src, hh = [bus[b], bus2[b]], [vowel_fir("oo", s) * 2.0, vowel_fir("ah", s) * 1.3]
        for s_, h in zip(src, hh):
            if not np.any(s_):
                continue
            full = np.stack([np.convolve(h, ir[0]), np.convolve(h, ir[1])]) if len(h) > 1 else ir
            for ch in range(2):
                out[ch] += conv(s_, full[ch])[:n]
    if inst == "pn":  # open strings answering: pedal down
        rs = rng("symp")
        L = N(2.6)
        t = np.arange(L) / SR
        h = np.zeros((2, L))
        for mm in range(33, 90):
            for k in (1, 2, 3):
                f = float(mtof(mm)) * k * 2 ** (rs.normal(0, 1.5) / 1200)
                if f < 3500:
                    e = np.sin(TAU * f * t + rs.uniform(0, TAU)) * np.exp(-t / (.75 / k ** .5 * (300 / f) ** .25)) / k ** 1.3
                    h[0] += e * rs.uniform(.4, 1)
                    h[1] += e * rs.uniform(.4, 1)
        h *= (1 - np.exp(-t / .03)) / np.sqrt((h ** 2).sum() / 2)
        for ch in range(2):
            out[ch] += .05 * conv(out[ch], h[ch])[:n]
    return out
