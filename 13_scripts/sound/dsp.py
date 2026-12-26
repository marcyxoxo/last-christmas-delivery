"""Signal toolbox: seeded noise, envelopes, filters, spectral noise, room acoustics, loudness, limiter, wav."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "2")
import zlib, wave
import numpy as np
from scipy import signal
from scipy.ndimage import minimum_filter1d, maximum_filter1d, uniform_filter1d

SR = 48000
SEED = 2512
TAU = 2 * np.pi


def rng(name):
    return np.random.default_rng((zlib.crc32(str(name).encode()) ^ (SEED * 2654435761)) & 0xFFFFFFFF)


def db(x):
    return 10.0 ** (np.asarray(x) / 20.0)


def todb(x, floor=1e-9):
    return 20 * np.log10(np.maximum(np.abs(x), floor))


def mtof(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


def N(sec):
    return int(round(sec * SR))


# ------------------------------------------------------------------ envelopes
def bp(points, n, sr=SR, shape="cos"):
    """breakpoints [(sec, value)...] -> n samples; 'cos' eases, 'lin' is straight, 'exp' is linear in dB."""
    t = np.arange(n) / sr
    x = np.array([p[0] for p in points], float)
    y = np.array([p[1] for p in points], float)
    if len(x) == 1:
        return np.full(n, y[0])
    if shape == "exp":
        return np.exp(np.interp(t, x, np.log(np.maximum(y, 1e-5))))
    if shape == "lin":
        return np.interp(t, x, y)
    i = np.clip(np.searchsorted(x, t, side="right") - 1, 0, len(x) - 2)
    d = np.maximum(x[i + 1] - x[i], 1e-9)
    u = np.clip((t - x[i]) / d, 0, 1)
    u = u * u * (3 - 2 * u)
    return y[i] + (y[i + 1] - y[i]) * u


def fade(x, a=0.004, b=0.01):
    x = np.array(x, copy=True)
    na, nb = min(N(a), x.shape[-1] // 2), min(N(b), x.shape[-1] // 2)
    if na > 0:
        x[..., :na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    if nb > 0:
        x[..., -nb:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, nb + 1) / nb)
    return x


def slow_noise(n, rate, r, sr=SR):
    """smooth random curve, unit deviation, about `rate` Hz wide"""
    k = max(4, int(n / sr * rate * 2) + 4)
    p = r.standard_normal(k)
    x = np.linspace(0, k - 3, n)
    i = x.astype(int)
    u = x - i
    a, b, c, d = p[i], p[i + 1], p[np.minimum(i + 2, k - 1)], p[np.minimum(i + 3, k - 1)]
    return ((-u**3 + 3*u**2 - 3*u + 1) * a + (3*u**3 - 6*u**2 + 4) * b + (-3*u**3 + 3*u**2 + 3*u + 1) * c + u**3 * d) / 6 * 1.45


# ------------------------------------------------------------------ filters
_SOS = {}


def _sos(kind, fc, order):
    key = (kind, tuple(np.atleast_1d(np.round(fc, 2))), order)
    if key not in _SOS:
        _SOS[key] = signal.butter(order, np.atleast_1d(fc) if kind in ("bandpass", "bandstop") else fc, kind, fs=SR, output="sos")
    return _SOS[key]


def lp(x, fc, order=2):
    return signal.sosfilt(_sos("lowpass", min(fc, SR * .49), order), x, axis=-1)


def hp(x, fc, order=2):
    return signal.sosfilt(_sos("highpass", fc, order), x, axis=-1)


def bpf(x, lo, hi, order=2):
    return signal.sosfilt(_sos("bandpass", (lo, hi), order), x, axis=-1)


def peak(x, f, q, gain_db):
    A = 10 ** (gain_db / 40)
    w = TAU * f / SR
    al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]
    a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def shelf(x, f, gain_db, high=True, s=0.7):
    A = 10 ** (gain_db / 40)
    w = TAU * f / SR
    al = np.sin(w) / 2 * np.sqrt((A + 1 / A) * (1 / s - 1) + 2)
    c = np.cos(w)
    k = 1 if high else -1
    b = [A * ((A + 1) + k * (A - 1) * c + 2 * np.sqrt(A) * al), -2 * k * A * ((A - 1) + k * (A + 1) * c), A * ((A + 1) + k * (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) - k * (A - 1) * c + 2 * np.sqrt(A) * al, 2 * k * ((A - 1) - k * (A + 1) * c), (A + 1) - k * (A - 1) * c - 2 * np.sqrt(A) * al]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=-1)


def reson(x, f, q, gain=1.0):
    """two-pole resonator with unit peak gain"""
    b, a = signal.iirpeak(min(f, SR * .45), q, fs=SR)
    return gain * signal.lfilter(b, a, x, axis=-1)


def minphase(freqs, mags, taps=1024, nf=8192):
    """minimum-phase FIR that follows a magnitude curve (freqs Hz -> linear gain)"""
    f = np.fft.rfftfreq(nf, 1 / SR)
    m = np.exp(np.interp(f, freqs, np.log(np.maximum(mags, 1e-5))))
    c = np.fft.irfft(np.log(m))
    c[1:nf // 2] *= 2
    c[nf // 2 + 1:] = 0
    h = np.fft.irfft(np.exp(np.fft.rfft(c)))[:taps]
    h[taps // 2:] *= np.cos(np.linspace(0, np.pi / 2, taps - taps // 2)) ** 2
    return h


def conv(x, h):
    return signal.oaconvolve(np.asarray(x, np.float32), np.asarray(h, np.float32), axes=-1)


# ------------------------------------------------------------------ noise with a drawn spectrum
def noise_tf(n, mag, r, nfft=2048):
    """noise whose magnitude spectrum follows mag(t[:,None], f[None,:]) (linear); mag=1 gives rms 1"""
    hop = nfft // 4
    nfr = n // hop + 6
    f = np.fft.rfftfreq(nfft, 1 / SR)
    win = np.hanning(nfft + 1)[:-1]
    out = np.zeros((nfr + 4) * hop)
    k = 1.0 / np.sqrt(np.sum(win ** 2) / hop) * np.sqrt(nfft / 2) * np.sqrt(1.0)
    for a in range(0, nfr, 256):
        fr = np.arange(a, min(nfr, a + 256))
        t = np.maximum(((fr - 1) * hop) / SR, 0)
        M = np.broadcast_to(mag(t[:, None], f[None, :]), (len(fr), len(f)))
        X = M * (r.standard_normal((len(fr), len(f))) + 1j * r.standard_normal((len(fr), len(f))))
        X[:, 0] = 0
        X[:, -1] = 0
        x = np.fft.irfft(X, axis=1) * win * k
        for i, q in enumerate(fr):
            out[q * hop:q * hop + nfft] += x[i][:len(out) - q * hop]
    return out[3 * hop:3 * hop + n].astype(np.float32)


def band(f, lo, hi, s=0.35):
    """soft log-frequency band window, s = edge softness in octaves"""
    f = np.maximum(f, 1.0)
    return 1 / (1 + (lo / f) ** (2 / s)) / (1 + (f / hi) ** (2 / s))


def bump(f, c, w):
    """gaussian bump in octaves"""
    return np.exp(-0.5 * (np.log2(np.maximum(f, 1.0) / c) / w) ** 2)


def tilt(f, ref, slope_db):
    return (np.maximum(f, 20.0) / ref) ** (slope_db / 6.0206)


# ------------------------------------------------------------------ modal bank
def modal(freqs, amps, t60s, dur, r=None, attack=0.0008, phase=None):
    n = N(dur)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for i, (f, a, d) in enumerate(zip(freqs, amps, t60s)):
        if f > 18000 or a == 0:
            continue
        m = min(n, N(d * 1.15) + 1)
        ph = (r.uniform(0, TAU) if r is not None else 0.0) if phase is None else phase
        out[:m] += a * np.sin(TAU * f * t[:m] + ph) * np.exp(-6.908 * t[:m] / d)
    na = max(2, N(attack))
    out[:na] *= np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    return fade(out, 0, min(0.02, dur * .2))


# ------------------------------------------------------------------ placing
def place(bus, x, t, g=1.0):
    """add x at time t (sec) into bus (1-D or (2,n)); fractional position is rounded to a sample"""
    i = N(t)
    x = np.asarray(x)
    j = 0
    if i < 0:
        j, i = -i, 0
    n = min(x.shape[-1] - j, bus.shape[-1] - i)
    if n > 0:
        bus[..., i:i + n] += g * x[..., j:j + n]


def pan(x, p, width_itd=0.00022):
    """mono -> stereo, constant power plus a small time difference; p in -1..1"""
    a = (np.clip(p, -1, 1) * 0.92 + 1) * np.pi / 4
    d = int(round(abs(p) * width_itd * SR))
    L, R = np.cos(a) * x, np.sin(a) * x
    if d:
        if p > 0:
            L = np.concatenate([np.zeros(d), L[:-d]])
        else:
            R = np.concatenate([np.zeros(d), R[:-d]])
    return np.stack([L, R])


# ------------------------------------------------------------------ rooms
def early_ir(x, y, room=(23.0, 34.0, 13.0), refl=0.74, damp=6500.0, order=2, mic_h=3.0, src_h=1.3, back=22.0, direct=1.0, er=1.0, maxt=0.14):
    """shoebox image sources: source at (x, y) metres in front of a near-coincident pair at the origin. -> (2, n)"""
    W, D, H = room
    n = N(maxt)
    cls = [np.zeros((2, n)) for _ in range(5)]
    r0 = np.sqrt(x * x + y * y + (mic_h - src_h) ** 2)
    for nx in range(-order, order + 1):
        xs = nx * W + (x if nx % 2 == 0 else -x)
        for ny in range(-order, order + 1):
            yy = y + back
            ys = (ny * D + (yy if ny % 2 == 0 else D - yy)) - back
            for nz in (-1, 0, 1):
                zs = src_h if nz == 0 else (-src_h if nz < 0 else 2 * H - src_h)
                k = abs(nx) + abs(ny) + abs(nz)
                if k > order + 1:
                    continue
                rr = np.sqrt(xs * xs + ys * ys + (zs - mic_h) ** 2)
                dt = (rr - r0) / 343.0
                if dt < 0 or dt > maxt - .003:
                    continue
                g = (direct if k == 0 else er * refl ** k * (.4 if nz < 0 else 1)) * r0 / rr  # people and chairs soak up the floor bounce
                s = xs / max(rr, .1)
                a = (np.clip(s * 1.25, -1, 1) * .9 + 1) * np.pi / 4
                # irregular walls: small spread keeps flutter echoes away
                jit = 0 if k == 0 else ((hash((nx, ny, nz)) % 97) / 97 - .5) * .0016
                i = N(dt + max(jit, -dt))
                itd = int(round(abs(s) * .00024 * SR))
                cls[min(k, 4)][0, i + (itd if s > 0 else 0)] += g * np.cos(a)
                cls[min(k, 4)][1, i + (itd if s < 0 else 0)] += g * np.sin(a)
    out = cls[0].copy()
    for k in range(1, 5):
        b, a = signal.butter(1, max(damp / k ** .8, 900), fs=SR)
        out += signal.lfilter(b, a, cls[k], axis=-1)
    return out


def late_ir(name, rt, length=2.6, onset=0.018, build=0.03, tone=None, cohere=250.0):
    """diffuse tail. rt: {freq: RT60}. Two channels, coherent in the bass, independent above. unit energy per channel"""
    r = rng("late" + name)
    fr = np.array(sorted(rt))
    rv = np.array([rt[k] for k in fr], float)
    n = N(length)

    def mag(t, f):
        T = np.interp(np.log(np.maximum(f, 20)), np.log(fr), rv)
        m = np.exp(-6.908 * t / T) * (1 - np.exp(-t / build))
        m = m / np.sqrt(np.maximum(T, .05))
        m = m * band(f, 45, 13000, .6)
        if tone is not None:
            m = m * tone(f)
        return m
    c, a, b = (noise_tf(n, mag, r, 1024) for _ in range(3))
    lo = lambda z: signal.sosfiltfilt(_sos("lowpass", cohere, 1), z)
    cl = lo(c)
    L = a - lo(a) + cl
    R = b - lo(b) + cl
    h = np.stack([L, R])
    h /= np.sqrt(np.sum(h ** 2) / 2)
    pre = np.zeros((2, N(onset)))
    return fade(np.concatenate([pre, h], axis=1), 0, .1).astype(np.float32)


# ------------------------------------------------------------------ loudness
_KB = [([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]),
       ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])]


def kweight(x):
    for b, a in _KB:
        x = signal.lfilter(b, a, x, axis=-1)
    return x


def lufs_blocks(x, win=0.4, hop=0.1):
    """momentary-style loudness series of a (2, n) or (n,) signal"""
    x = np.atleast_2d(x)
    e = np.zeros(x.shape[1])
    for c in x:
        e += kweight(c.astype(np.float64)) ** 2
    cs = np.concatenate([[0], np.cumsum(e)])
    w, h = N(win), N(hop)
    k = max(1, (len(e) - w) // h + 1)
    i = np.arange(k) * h
    p = (cs[np.minimum(i + w, len(e))] - cs[i]) / w
    return -0.691 + 10 * np.log10(np.maximum(p, 1e-12)), i / SR


def lufs(x):
    l, _ = lufs_blocks(x)
    p = 10 ** ((l + .691) / 10)
    g = l > -70
    if not g.any():
        return -99.0
    th = -0.691 + 10 * np.log10(p[g].mean()) - 10
    g &= l > th
    return float(-0.691 + 10 * np.log10(p[g].mean()))


def rms_db(x):
    return float(10 * np.log10(np.mean(np.asarray(x, np.float64) ** 2) + 1e-15))


def truepeak(x):
    m = 0.0
    x = np.atleast_2d(x)
    for c in x:
        for a in range(0, len(c), 480000):
            y = signal.resample_poly(c[max(0, a - 64):a + 480064].astype(np.float64), 4, 1)
            m = max(m, float(np.abs(y).max()))
    return float(20 * np.log10(m + 1e-12))


def limiter_gain(x, ceil_db=-1.2, look=0.006, rel=0.12):
    """true-peak safe look-ahead gain curve for a (2, n) signal"""
    c = db(ceil_db)
    n = x.shape[1]
    pk = np.zeros(n)
    for ch in x:
        for a in range(0, n, 480000):
            s = max(0, a - 64)
            y = np.abs(signal.resample_poly(ch[s:a + 480064].astype(np.float64), 4, 1))
            y = maximum_filter1d(y, 9)[::4][a - s:a - s + min(480000, n - a)]
            pk[a:a + len(y)] = np.maximum(pk[a:a + len(y)], y)
    g = np.minimum(1.0, c / np.maximum(pk, 1e-9))
    w = N(look)
    g = minimum_filter1d(g, 2 * w + 1)
    # slow release: one-pole on the way up, done on a decimated curve
    d = 48
    gd = np.minimum.reduceat(g, np.arange(0, n, d))
    al = np.exp(-d / (rel * SR))
    o = np.empty_like(gd)
    s = 1.0
    for i, v in enumerate(gd):
        s = v if v < s else al * s + (1 - al) * v
        o[i] = s
    gs = np.interp(np.arange(n), np.arange(len(o)) * d + d / 2, o)
    g = np.minimum(g, gs)
    g = minimum_filter1d(g, w + 1)
    return uniform_filter1d(uniform_filter1d(g, w // 2 * 2 + 1), w // 2 * 2 + 1 - 2 * (w // 4))


# ------------------------------------------------------------------ files
def write_wav(path, x, bits=24):
    x = np.atleast_2d(x)
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[0])
        w.setsampwidth(bits // 8)
        w.setframerate(SR)
        full = 2 ** (bits - 1) - 1
        r = rng("dither" + os.path.basename(path))
        for a in range(0, x.shape[1], SR * 10):
            y = x[:, a:a + SR * 10].T.astype(np.float64)
            y = y * full + (r.random(y.shape) - r.random(y.shape))
            y = np.clip(np.round(y), -full - 1, full).astype("<i4")
            if bits == 24:
                b = y.reshape(-1, 1).view("u1").reshape(-1, 4)[:, :3]
                w.writeframes(b.tobytes())
            else:
                w.writeframes(y.astype("<i2").tobytes())


def read_wav(path):
    with wave.open(path, "rb") as w:
        c, s, n = w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = np.frombuffer(w.readframes(n), "u1")
    if s == 3:
        y = np.zeros((n * c, 4), "u1")
        y[:, 1:] = raw.reshape(-1, 3)
        y = y.view("<i4").reshape(-1).astype(np.float32) / 2 ** 31
    else:
        y = raw.view("<i2").astype(np.float32) / 2 ** 15
    return y.reshape(-1, c).T
