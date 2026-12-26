"""Balance, hall, ducking, loudness. The master gain curve is applied to every stem, so music + ambience + effects = mix."""
from dsp import *
import cues as cu, score
CACHE = os.path.join(cu.AUDIO, "cache")
STEMS = os.path.join(cu.AUDIO, "stems")
TARGET, CEIL = -14.0, -1.3

# (level dB, hall send dB) for each instrument
BAL = {"vn1": (-15.5, -8), "vn2": (-20, -8), "va": (-20, -8), "vc": (-19.5, -9), "cb": (-21, -12), "hn": (-17.5, -5), "tp": (-18, -6), "tb": (-21, -6), "tu": (-19, -9), "fl": (-13, -7), "cl": (-13.5, -8), "bn": (-13, -8),
       "chw": (-19, -3), "chm": (-16, -3), "pn": (-6, -11), "hp": (-14, -8), "ce": (-8, -7), "gl": (-14, -7), "xy": (-10, -8), "tim": (-11, -7), "bd": (-8, -9), "wbh": (0, -9), "wbl": (0, -9), "tri": (-6, -7), "sb": (3, -9),
       "cym": (-6, -7), "br": (-2, -10)}
_S = ("vn1", "vn2", "va", "vc", "cb")
# trims by segment and instrument (dB)
TRIM = {"home": dict.fromkeys(_S, -5), "last_phrase": dict.fromkeys(_S, -3), "resolved": {**dict.fromkeys(_S, -1), "ce": 3, "gl": 5}, "under_ice": {"chw": -5, "chm": -2, "hp": -2, "vn2": -5, "ce": 4}, "present": {"vc": -3, "ce": 3}, "harbour": {"hp": -2, "vn2": -2, "vc": -2},
        "aurora": {"vn2": 4, "hn": 1, "chw": 1}, "flying": {"vn2": 3}, "on_the_roof": {**dict.fromkeys(_S, -3), "ce": 2}, "theme_1": {"vc": -1, "cb": -1}, "whale": {"ce": 3}, "tiptoe_cab": {"cl": 3, "bn": 2}}
# hall amount by segment (dB), and music level by segment (dB)
SEND = {"theme_1": -4, "decide": -4, "chase_1": -4, "chase_2": -4, "tiptoe_cab": -5, "moustache": -3, "under_ice": 4, "whale": 5, "harbour": 0, "plunge": 3, "transform": 1, "home": -4, "last_phrase": -3, "resolved": 0, "aurora": 1}
RIDE = {"theme_1": 1, "present": 0, "aboard": -2, "mountains": -1.5, "avalanche": -2, "brake": -2, "crash": -1.5, "ice_one": -1.5, "plunge": -1, "flood": -2, "transform": 1.5, "ice_breaks": -2, "gallop": -1.5, "flying": -1.5, "harbour": -1, "under_ice": -4.5, "whale": -3.5, "make_ready": -2,
        "aurora": 1, "on_the_roof": -2, "home": -4, "last_phrase": -4, "resolved": -4.5}
FX = {"music": -17.0, "fx": 4.0, "amb": 1.0}  # music: loudness it is brought to before the effects join; fx, amb: dB


def seg_curve(c, table, n, default=0.0, ramp=.25):
    t, v = [], []
    for s in score.tempo(c):
        x = table.get(s["name"], default)
        t += [s["t0"] + ramp / 2, s["t1"] - ramp / 2]
        v += [x, x]
    g = np.interp(np.arange(0, n, 480) / SR, t, v)
    return np.interp(np.arange(n), np.arange(len(g)) * 480, db(g)).astype(np.float32)


def hall():
    return late_ir("hall", {60: 1.9, 125: 2.05, 500: 2.1, 1000: 1.95, 2000: 1.65, 4000: 1.15, 8000: .7}, 2.8, .022, .035, lambda f: tilt(f, 800, -1.2))


def music(c):
    n = N(c.total)
    dry, send = np.zeros((2, n), np.float32), np.zeros((2, n), np.float32)
    for k, (g, s) in BAL.items():
        p = os.path.join(CACHE, k + ".npy")
        if os.path.exists(p):
            x = np.load(p, mmap_mode="r")
            tr = {q: v[k] for q, v in TRIM.items() if k in v}
            x = x[:, :n] * seg_curve(c, tr, n) if tr else x[:, :n]
            dry += db(g) * x
            send += db(g + s) * x
    ride = seg_curve(c, RIDE, n)
    dry *= ride
    send *= ride * seg_curve(c, SEND, n)
    h1, h2 = hall()
    m = send.mean(0)
    sd = .5 * (send[0] - send[1])
    dry[0] += conv(m + .5 * sd, h1)[:n] * 1.2
    dry[1] += conv(m - .5 * sd, h2)[:n] * 1.2
    dry = shelf(peak(hp(dry, 32, 2), 2500, .7, -3.0), 6500, 5.0).astype(np.float32)
    return dry


def narrow(x, f=140, w=.88):
    """mono-safe stereo: bass in the middle, sides a touch closer"""
    m, s = x.mean(0), hp(.5 * (x[0] - x[1]), f, 1) * w
    return np.stack([m + s, m - s]).astype(np.float32)


def follower(x, att=.01, rel=.25, lo=180, hi=4500):
    """smoothed level (dB) of the audible middle band, one value per 10 ms"""
    y = bpf(np.asarray(x).mean(0), lo, hi, 1)
    k = N(.01)
    m = len(y) // k
    e = np.sqrt(np.mean(y[:m * k].reshape(m, k) ** 2, axis=1))
    o = np.empty(m)
    s = 0.0
    a, b = np.exp(-.01 / att), np.exp(-.01 / rel)
    for i, v in enumerate(e):
        s = (a if v > s else b) * s + (1 - (a if v > s else b)) * v
        o[i] = s
    return 20 * np.log10(o + 1e-6)


def curve(g, n):
    g = uniform_filter1d(g, 5)
    return np.interp(np.arange(n), (np.arange(len(g)) + .5) * N(.01), db(g)).astype(np.float32)


def build(c, quiet=False):
    n = N(c.total)
    M = music(c)
    M *= db(FX["music"] - lufs(M))
    F, A = np.zeros((2, n), np.float32), np.zeros((2, n), np.float32)
    for k in ("fx_I", "fx_II", "fx_X", "fx_III", "fx_IV", "fx_V"):
        F += np.load(os.path.join(CACHE, k + ".npy"), mmap_mode="r")[:, :n] * db(-6.5 if k == "fx_X" else 0)
    for k in ("amb_1", "amb_2"):
        A += np.load(os.path.join(CACHE, k + ".npy"), mmap_mode="r")[:, :n]
    F *= db(FX["fx"])
    A *= db(FX["amb"])
    F, A = hp(F, 30, 2).astype(np.float32), shelf(hp(A, 34, 2), 3200, -4.0).astype(np.float32)
    M, F, A = narrow(M), narrow(F), narrow(A)
    # ducking: effects open a small space in the score, the score presses the beds down a little
    fm, ff = follower(M), follower(F)
    d = np.clip((ff - fm + 6) * .45, 0, 5)
    M *= curve(-d, n)
    A *= curve(-np.clip((fm + 34) * .25, 0, 4), n)
    S = {"music": M, "ambience": A, "effects": F}
    tot = M + A + F
    # slow ride: loud and quiet acts move towards each other, balance inside a moment stays untouched
    l, t = lufs_blocks(tot, 1.6, .1)
    ref = lufs(tot)
    g = np.clip(-.30 * (l - ref), -3, 4.5)
    g = uniform_filter1d(g, 9)
    ride = np.interp(np.arange(n) / SR, t + .8, db(g)).astype(np.float32)
    end = np.clip((n - np.arange(n)) / N(1.2), 0, 1).astype(np.float32)
    ride *= np.sin(end * np.pi / 2) ** 2
    k = db(TARGET - lufs(tot * ride))
    for _ in range(4):
        y = tot * ride * k
        lim = limiter_gain(y, CEIL)
        L = lufs(y * lim)
        if abs(L - TARGET) < .05:
            break
        k *= db(TARGET - L)
    lim = lim.astype(np.float32)
    for name, x in S.items():
        x *= ride * k * lim
        write_wav(os.path.join(STEMS, name + ".wav"), x)
    y = S["music"] + S["ambience"] + S["effects"]
    write_wav(os.path.join(cu.AUDIO, "mix.wav"), y)
    pk = truepeak(y)
    print(f"mix {n / SR:.2f} s  {lufs(y):.2f} LUFS  true peak {pk:.2f} dBTP  limiter max {-todb(lim.min()):.1f} dB, active {100 * np.mean(lim < .98):.1f} %")
    for name, x in S.items():
        print(f"  {name:9s} {lufs(x):6.1f} LUFS")
    return S


def table(c, by="seg"):
    """loudness of every instrument in every segment after balance: the mixing desk's meter bridge"""
    T = score.tempo(c)
    n = N(c.total)
    ks = [k for k in BAL if os.path.exists(os.path.join(CACHE, k + ".npy"))]
    print("segment".ljust(15) + "".join(k.rjust(5) for k in ks))
    R = []
    for k in ks:
        e = kweight(np.load(os.path.join(CACHE, k + ".npy"), mmap_mode="r").mean(0) * 1.41 * db(BAL[k][0]) * seg_curve(c, {q: v[k] for q, v in TRIM.items() if k in v}, n)).astype(np.float32)
        R.append([rms_db(e[N(s["t0"]):min(n, N(s["t1"]))]) - .7 for s in T])
    for i, s in enumerate(T):
        print(s["name"].ljust(15) + "".join(f"{r[i]:5.0f}" if r[i] > -55 else "    ." for r in R))
