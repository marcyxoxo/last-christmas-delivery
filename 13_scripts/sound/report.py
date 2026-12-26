"""Pictures and numbers for a mix nobody can hear while it is built."""
from dsp import *
import cues as cu, score, subprocess, re, json
from PIL import Image, ImageDraw, ImageFont
REP = os.path.join(cu.AUDIO, "report")
CACHE = os.path.join(cu.AUDIO, "cache")
F_ = lambda s: ImageFont.load_default(size=s)
STOPS = np.array([(8, 10, 24), (32, 24, 84), (110, 30, 120), (204, 60, 90), (250, 140, 60), (255, 232, 150)], float)


def cmap(u):
    u = np.clip(u, 0, 1) * (len(STOPS) - 1)
    i = np.minimum(u.astype(int), len(STOPS) - 2)
    return (STOPS[i] + (STOPS[i + 1] - STOPS[i]) * (u - i)[..., None]).astype(np.uint8)


def spec_img(x, w, h, fmin=30, fmax=18000, lo=-100, hi=-20, nfft=4096):
    """log-frequency spectrogram as an image array"""
    x = np.atleast_2d(x).mean(0)
    f = np.exp(np.linspace(np.log(fmax), np.log(fmin), h))
    pos = np.linspace(0, len(x) - 1, w).astype(int)
    win = np.hanning(nfft)
    xp = np.pad(x, nfft // 2)
    out = np.zeros((h, w))
    fb = np.fft.rfftfreq(nfft, 1 / SR)
    for a in range(0, w, 200):
        P = np.abs(np.fft.rfft(np.stack([xp[p:p + nfft] * win for p in pos[a:a + 200]]), axis=1)) ** 2 / (win.sum() / 2) ** 2
        cs = np.concatenate([np.zeros((P.shape[0], 1)), np.cumsum(P, 1)], 1)
        r = (fmax / fmin) ** (.5 / h)
        i0 = np.clip((f / r / fb[1]), 0, len(fb) - 1)
        i1 = np.clip((f * r / fb[1]), 0, len(fb) - 1)
        i1 = np.maximum(i1, i0 + 1)
        g = lambda q: np.stack([np.interp(q + .5, np.arange(cs.shape[1]), row) for row in cs])
        out[:, a:a + 200] = (g(i1) - g(i0)).T
    return cmap((10 * np.log10(out + 1e-14) - lo) / (hi - lo))


def axes(d, x0, y0, w, h, fmin=30, fmax=18000):
    for f in (50, 100, 200, 500, 1000, 2000, 5000, 10000):
        y = y0 + h * np.log(fmax / f) / np.log(fmax / fmin)
        d.line([(x0 - 4, y), (x0, y)], fill=(150, 150, 160))
        d.text((x0 - 7, y), f"{f // 1000}k" if f >= 1000 else str(f), fill=(170, 170, 180), font=F_(11), anchor="rm")


def film_page(c, rows, path, w=1840, h=250, a=0.0, b=None):
    """stacked spectrograms with shot lines"""
    b = b or c.total
    im = Image.new("RGB", (w + 60, 26 + len(rows) * (h + 24)), (16, 17, 24))
    d = ImageDraw.Draw(im)
    for i, (nm, x) in enumerate(rows):
        y = 26 + i * (h + 24)
        im.paste(Image.fromarray(spec_img(x[:, N(a):N(b)], w, h)), (50, y))
        axes(d, 50, y, w, h)
        d.text((54, y + 3), nm, fill=(255, 255, 255), font=F_(14))
        for s in c.c["shots"]:
            if a <= s["start"] < b:
                q = 50 + w * (s["start"] - a) / (b - a)
                d.line([(q, y), (q, y + h)], fill=(120, 200, 220), width=1)
                d.text((q + 2, 8 if i == 0 else y - 14), s["id"][1:], fill=(120, 200, 220), font=F_(12))
    im.save(path)


def loud_page(c, S, y, path, w=1840, h=430):
    im = Image.new("RGB", (w + 60, h + 60), (16, 17, 24))
    d = ImageDraw.Draw(im)
    Y = lambda v: 30 + h * np.clip((-6 - v) / 44, 0, 1)
    X = lambda t: 50 + w * t / c.total
    for v in range(-50, -5, 6):
        d.line([(50, Y(v)), (50 + w, Y(v))], fill=(44, 46, 58))
        d.text((44, Y(v)), str(v), fill=(170, 170, 180), font=F_(11), anchor="rm")
    for s in c.c["shots"]:
        d.line([(X(s["start"]), 30), (X(s["start"]), 30 + h)], fill=(50, 80, 92))
        d.text((X(s["start"]) + 2, 14), s["id"][1:], fill=(120, 200, 220), font=F_(12))
    d.line([(50, Y(-14)), (50 + w, Y(-14))], fill=(120, 120, 60))
    for nm, x, col, wd in (("ambience", S["ambience"], (90, 150, 110), 1), ("effects", S["effects"], (240, 150, 70), 2), ("music", S["music"], (120, 150, 250), 2), ("mix", y, (245, 245, 245), 2)):
        l, t = lufs_blocks(x, .4, .05)
        d.line([(X(q + .2), Y(v)) for q, v in zip(t, l)], fill=col, width=wd)
        d.text((60 + 90 * ["mix", "music", "effects", "ambience"].index(nm), h + 38), nm, fill=col, font=F_(14))
    d.text((460, h + 38), "momentary loudness (LUFS), line at -14", fill=(170, 170, 180), font=F_(13))
    im.save(path)


def ltas(x, nfft=8192):
    x = np.atleast_2d(x).mean(0)
    f, p = signal.welch(x, SR, nperseg=nfft)
    c = 1000 * 2.0 ** (np.arange(-15, 13) / 3)
    v = [10 * np.log10(p[(f >= q / 2 ** (1 / 6)) & (f < q * 2 ** (1 / 6))].sum() * (f[1]) + 1e-14) for q in c]
    return c, np.array(v)


def ltas_page(rows, path, w=900, h=420):
    im = Image.new("RGB", (w + 60, h + 50), (16, 17, 24))
    d = ImageDraw.Draw(im)
    X = lambda f: 50 + w * np.log(f / 28) / np.log(18000 / 28)
    Y = lambda v: 10 + h * np.clip((5 - v) / 65, 0, 1)
    for v in range(-60, 6, 10):
        d.line([(50, Y(v)), (50 + w, Y(v))], fill=(44, 46, 58))
        d.text((44, Y(v)), str(v), fill=(170, 170, 180), font=F_(11), anchor="rm")
    for f in (50, 100, 200, 500, 1000, 2000, 5000, 10000):
        d.text((X(f), h + 14), str(f), fill=(170, 170, 180), font=F_(11), anchor="mt")
    # typical orchestral film score, third octaves relative to its loudest band
    R = [(30, -14), (50, -5), (80, -1), (125, 0), (250, 0), (500, -1), (1000, -5), (2000, -10), (4000, -17), (8000, -27), (12500, -36)]
    fr = np.array([r[0] for r in R], float)
    q = np.exp(np.linspace(np.log(30), np.log(12500), 60))
    rv = np.interp(np.log(q), np.log(fr), [r[1] for r in R])
    d.polygon([(X(a), Y(b + 5)) for a, b in zip(q, rv)] + [(X(a), Y(b - 7)) for a, b in zip(q[::-1], rv[::-1])], fill=(34, 40, 58))
    cols = [(245, 245, 245), (120, 150, 250), (240, 150, 70), (90, 170, 120), (230, 100, 160), (120, 220, 220)]
    for i, (nm, x) in enumerate(rows):
        c, v = ltas(x)
        v = v - np.sort(v)[-6:].mean()
        d.line([(X(a), Y(b)) for a, b in zip(c, v)], fill=cols[i % 6], width=2)
        d.text((60 + 120 * i, h + 32), nm, fill=cols[i % 6], font=F_(13))
    im.save(path)


def clicks(x, thr=30.0):
    """sample-level jumps that are not the start of a natural transient"""
    o = []
    for ch in np.atleast_2d(x):
        d2 = np.abs(np.diff(ch.astype(np.float64), 2))
        k = 97
        loc = uniform_filter1d(d2, k)
        n = np.nonzero((d2 > thr * loc * k / (k + thr)) & (d2 > 10 ** (-46 / 20)))[0]
        o += [round(i / SR, 4) for i in n]
    return sorted(set(o))


def tones(x, lo=2000, hold=1.0):
    """narrow steady lines above `lo` Hz that last longer than `hold` seconds"""
    m = np.atleast_2d(x).mean(0)
    nf, h = 8192, 2400
    win = np.hanning(nf)
    k = (len(m) - nf) // h
    P = np.array([10 * np.log10(np.abs(np.fft.rfft(m[i * h:i * h + nf] * win)) ** 2 / (win.sum() / 2) ** 2 + 1e-14) for i in range(k)], np.float32)
    f = np.fft.rfftfreq(nf, 1 / SR)
    from scipy.ndimage import median_filter
    q = P[:, f > lo] - median_filter(P[:, f > lo], (1, 41))
    hit = (q > 16) & (P[:, f > lo] > -66)
    o = {}
    L = int(hold * SR / h)
    for j in np.nonzero(hit.sum(0) >= L)[0]:
        c = np.convolve(hit[:, j], np.ones(L), "valid")
        if c.max() >= L:
            o[int(f[f > lo][j])] = round(int(np.argmax(c)) * h / SR, 1)
    return o


def ff(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true:framelog=quiet,astats=metadata=0", "-f", "null", "-"], capture_output=True, text=True).stderr
    g = lambda p: [float(z) for z in re.findall(p, e)]
    return dict(I=g(r"I:\s+(-?[\d.]+) LUFS")[-1], LRA=g(r"LRA:\s+(-?[\d.]+) LU")[-1], TP=g(r"Peak:\s+(-?[\d.]+) dBFS")[-1], dc=g(r"DC offset: (-?[\d.]+)"), crest=g(r"Crest factor: ([\d.]+)"), flat=g(r"Flat factor: ([\d.]+)"))


def build(c):
    os.makedirs(REP, exist_ok=True)
    S = {k: read_wav(os.path.join(cu.AUDIO, "stems", k + ".wav")) for k in ("music", "ambience", "effects")}
    y = read_wav(os.path.join(cu.AUDIO, "mix.wav"))
    film_page(c, [("mix", y), ("music", S["music"]), ("effects", S["effects"]), ("ambience", S["ambience"])], os.path.join(REP, "film_spectrogram.png"))
    loud_page(c, S, y, os.path.join(REP, "loudness.png"))
    ltas_page([("mix", y), ("music", S["music"]), ("effects", S["effects"]), ("ambience", S["ambience"])], os.path.join(REP, "balance.png"))
    m = {"mix": ff(os.path.join(cu.AUDIO, "mix.wav")), "stems": {k: round(lufs(v), 1) for k, v in S.items()}}
    a, b = y
    mono = lufs(np.stack([(a + b) / 2, (a + b) / 2]))
    m["mono_loss_LU"] = round(lufs(y) - mono, 2)
    m["correlation"] = round(float(np.corrcoef(a, b)[0, 1]), 3)
    lo = lp(y, 120)
    m["correlation_below_120Hz"] = round(float(np.corrcoef(lo[0], lo[1])[0, 1]), 3)
    m["possible_clicks_s"] = clicks(y)
    m["steady_tones_above_2k"] = tones(y)
    m["sum_of_stems_error_dB"] = round(float(todb(np.abs(S["music"] + S["ambience"] + S["effects"] - y).max())), 1)
    json.dump(m, open(os.path.join(REP, "numbers.json"), "w"), indent=1)
    print(json.dumps({k: (v if not isinstance(v, (list, dict)) or len(str(v)) < 260 else str(v)[:260] + "...") for k, v in m.items()}))
