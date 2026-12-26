"""All sound effects and ambiences, built from decaying modes, drawn-spectrum noise and grains. Every time comes from cues.json.
Levels are peaks (dBFS before the master) for single sounds and rms for beds."""
import os
from dsp import *
import cues as cu

ROOMS = {  # name: (RT60 by frequency, length, onset, tone)
    "hall": ({80: 1.3, 500: 1.5, 2000: 1.2, 6000: .7}, 1.8, .016, None),
    "peaks": ({80: 1.6, 500: 2.4, 2000: 1.4, 6000: .5}, 2.6, .11, lambda f: tilt(f, 500, -3)),
    "cab": ({80: .22, 500: .26, 2000: .22, 6000: .15}, .4, .003, None),
    "quay": ({80: .5, 500: .9, 2000: .7, 6000: .35}, 1.2, .05, None),
    "sub": ({80: .5, 300: .8, 1000: .75, 3000: .5, 8000: .25}, 1.1, .005, lambda f: 1 + 1.5 * bump(f, 420, .3) + bump(f, 960, .2)),
    "deep": ({60: 3.2, 300: 3.6, 1000: 2.6, 3000: 1.1, 8000: .3}, 4.0, .02, lambda f: 1 / (1 + (f / 1500) ** 2)),
    "ice": ({80: .9, 500: 1.4, 2000: 1.2, 6000: .6}, 1.8, .06, None),
    "room": ({80: .4, 500: .42, 2000: .34, 6000: .22}, .6, .004, lambda f: tilt(f, 500, -2)),
}


# ------------------------------------------------------------------ rhythm shared with animation
def derived(c):
    d = {}
    w = c.cycles("wheel_rps", c("S06"), c("crash_hit"), 4)
    d["chuffs"] = [round(x, 3) for x in w]
    import score
    b = score.beats(c)
    st = [x for x in b if c("gallop_start") - .01 <= x < c("lift_off") - .05]
    d["hoof_strides"] = [round(x, 3) for x in st]
    d["hoof_pattern"] = {"_": "footfalls of the lead horse in fractions of a stride: hind, hind, fore, fore, then the flight", "at": [0.0, .15, .33, .50]}
    d["wing_beats"] = [round(x, 3) for x in c.cycles("wing_hz", c("wings_unfold"), c("S28") - .1, 1)]
    n, t, o = 0, c("S05") + .05, []
    end = c("leap")
    while t < end - .05:
        o.append(round(t, 3))
        u = (t - c("S05")) / (end - c("S05"))
        t += 1 / (4.6 + 1.3 * u) * (1.0 if n % 2 else 1.04)
        n += 1
    d["run_steps"] = o
    return d


class Bus:
    def __init__(s, c, name):
        s.c, s.n = c, N(c.total)
        s.d = np.zeros((2, s.n), np.float32)
        s.w = {}
        s.r = rng("fx" + name)

    def add(s, x, t, level=-20, p=0.0, room=None, wet=-12, p2=None, norm=True):
        """one sound: peak level in dB, pan p (moving to p2), a share into a room"""
        x = fade(np.asarray(x, np.float32), .0007, .003)
        if norm:
            x = x / (np.abs(x).max() + 1e-9)
        x = x * db(level)
        if x.ndim == 1:
            if p2 is None:
                st = pan(x, p)
            else:
                q = np.linspace(p, p2, len(x))
                a = (np.clip(q, -1, 1) * .92 + 1) * np.pi / 4
                st = np.stack([np.cos(a) * x, np.sin(a) * x])
        else:
            st = x
        place(s.d, st, t)
        if room:
            if room not in s.w:
                s.w[room] = np.zeros((2, s.n), np.float32)
            place(s.w[room], st, t, db(wet))

    def out(s):
        o = s.d
        for k, w in s.w.items():
            rt, L, on, tone = ROOMS[k]
            h = late_ir("fx" + k, rt, L, on, .012, tone)
            for ch in range(2):
                o[ch] += conv(w[ch], h[ch])[:s.n]
        return o


# ------------------------------------------------------------------ sources
def nz(r, dur, mag, nfft=1024):
    return noise_tf(N(dur), mag, r, nfft)


def shape(x, pts, kind="cos"):
    return x * bp(pts, len(x), shape=kind)


def swish(r, dur, f0, f1, w=.9, pk=.5, low=0.0):
    """moving band of air: f0 -> f1 Hz, loudest at pk"""
    def mag(t, f):
        u = np.clip(t / dur, 0, 1)
        c = f0 * (f1 / f0) ** u
        e = np.where(u < pk, (u / pk) ** 1.7, ((1 - u) / (1 - pk)) ** 1.5)
        return e * (bump(f, c, w) + .25 * bump(f, c * 2.4, w) + low * bump(f, 110, .8))
    return nz(r, dur, mag)


def knock(r, f, T=.09, v=.6, bright=1500, body_=(1, 1.58, 2.24, 2.92, 4.1)):
    """wood: a few short modes and a dull contact"""
    q = np.array(body_) * f * np.exp(r.normal(0, .03, len(body_)))
    a = [1, .6, .42, .28 * v, .15 * v]
    x = modal(q, a[:len(q)], T * np.array([1, .75, .6, .45, .3])[:len(q)], T * 1.6 + .02, r, .001)
    n = min(len(x), N(.03))
    x[:n] += (.35 + .5 * v) * lp(r.standard_normal(n), bright) * np.exp(-np.arange(n) / SR / .005)
    return x


def clank(r, f, T=.5, v=.6, k=9, spread=.12, damp=1.1):
    k = min(k, 9)
    """metal: stretched inharmonic modes, highs die first"""
    q = f * np.array([1, 1.41, 2.09, 2.56, 3.39, 4.18, 5.43, 6.71, 8.2])[:k] * np.exp(r.normal(0, spread, k))
    a = np.array([.8, 1, .7, .75, .5, .4, .25, .16, .1])[:k] * (.4 + .6 * v) ** np.arange(k)
    x = modal(q, a, T / (1 + (q / 1600) ** damp), T, r, .0009)
    n = N(.02)
    x[:n] += .4 * bpf(r.standard_normal(n), 400, 3000) * np.exp(-np.arange(n) / SR / .004)
    return x


def grains(r, dur, rate, flo, fhi, g=(.002, .008), env=None, tail=.03):
    """crackle: `rate` tiny filtered clicks a second"""
    n = N(dur + tail)
    x = np.zeros(n)
    k = r.poisson(rate * dur)
    for t in np.sort(r.uniform(0, dur, k)):
        L = r.uniform(*g)
        m = N(L * 5)
        f = np.exp(r.uniform(np.log(flo), np.log(fhi)))
        tt = np.arange(m) / SR
        y = np.sin(TAU * f * tt + r.uniform(0, TAU)) * np.exp(-tt / L) * (1 - np.exp(-tt / .0004))
        a = r.pareto(2.6) * .5 + .15
        place(x, y, t, min(a, 1.6) * (env(t / dur) if env else 1))
    return x


def paper(r, dur=.3):
    x = grains(r, dur, 210, 900, 5200, (.0008, .004), lambda u: np.sin(np.pi * u) ** .6)
    y = shape(nz(r, dur + .03, lambda t, f: band(f, 1400, 6000, .7) * tilt(f, 2000, -5)), [(0, 0), (dur * .3, .16), (dur * .7, .10), (dur, 0)])
    n = min(len(x), len(y))
    return lp(x[:n] * .6 + y[:n], 6500, 1)


def cloth(r, dur=.25):
    return shape(nz(r, dur, lambda t, f: bump(f, 900, 1.0) * tilt(f, 900, -2)), [(0, 0), (dur * .35, 1), (dur * .6, .5), (dur, 0)])


def step_wood(r, v=.5, light=1.0):
    """elf-size shoe on boards: soft heel, toe a moment later"""
    x = np.zeros(N(.2))
    f = r.uniform(150, 235) * light
    place(x, knock(r, f, .06, v * .7, 1100), 0, 1)
    place(x, knock(r, f * 1.9, .035, v * .5, 1800), r.uniform(.022, .034), .45)
    return x


def step_snow(r, v=.6, dur=.26):
    e = lambda u: np.exp(-((u - .22) / .16) ** 2) + .75 * np.exp(-((u - .62) / .2) ** 2)
    x = grains(r, dur, 900, 260, 3000, (.001, .005), e)
    y = nz(r, dur + .03, lambda t, f: e(np.clip(t / dur, 0, 1)) * (bump(f, 480, .8) + .4 * bump(f, 1900, .7)))
    n = min(len(x), len(y))
    return x[:n] * .4 + y[:n] * .8


def chuff(r, v=.7, dur=.2, wet=.5):
    """one exhaust beat: a round low puff with breath on top"""
    n = N(dur + .14)
    t = np.arange(n) / SR

    def mag(tt, f):
        e = (1 - np.exp(-tt / .010)) * np.exp(-tt / (dur * .30))
        h = (1 - np.exp(-tt / .02)) * np.exp(-tt / (dur * .55))
        return e * (.8 * bump(f, 210, .6) + 1.1 * bump(f, 520, .8)) + wet * h * .32 * bump(f, 1800, .9)
    x = noise_tf(n, mag, r, 512)
    f = r.uniform(66, 104) * (1 + .4 * np.exp(-t / .02))
    return x + .20 * v * np.sin(TAU * np.cumsum(f) / SR) * (1 - np.exp(-t / .006)) * np.exp(-t / .035)


def steam(r, dur, pts, c=2600, w=1.1):
    return shape(nz(r, dur, lambda t, f: bump(f, c, w) * tilt(f, c, -2) + .25 * bump(f, 500, .8)), pts)


def whistle(r, dur, notes):
    """soft three-chime steam whistle: warm partials, breath, slow attack with a scoop"""
    n = N(dur + .25)
    t = np.arange(n) / SR
    e = bp([(0, 0), (.09, .8), (.2, 1), (dur - .1, .9), (dur + .16, 0)], n)
    cents = -70 * np.exp(-t / .05) - 60 * np.clip((t - dur + .05) / .2, 0, 1) + 5 * slow_noise(n, 4, r)
    x = np.zeros(n)
    for i, m in enumerate(notes):
        ph = TAU * np.cumsum(mtof(m) * 2 ** ((cents + r.normal(0, 4)) / 1200)) / SR
        x += np.sin(ph) + .30 * np.sin(2 * ph + 1) + .20 * np.sin(3 * ph + 2) * e + .06 * np.sin(4 * ph)
    b = nz(r, dur + .25, lambda tt, f: bump(f, 1100, .9))
    return (x / len(notes) + .16 * b) * e


def bubble(r, f, T=.09, rise=.35):
    n = N(T * 3)
    t = np.arange(n) / SR
    return np.sin(TAU * np.cumsum(f * (1 + rise * t / T)) / SR) * np.exp(-t / (T * .5)) * (1 - np.exp(-t / .003))


def bubbles(r, dur, rate, flo=250, fhi=1500, env=None):
    n = N(dur + .3)
    x = np.zeros((2, n))
    for t in np.sort(r.uniform(0, dur, r.poisson(rate * dur))):
        f = np.exp(r.uniform(np.log(flo), np.log(fhi)))
        b = bubble(r, f, .02 + 18 / f, r.uniform(.1, .5))
        place(x, pan(b, r.uniform(-.8, .8)), t, r.uniform(.15, 1) * (300 / f) ** .4 * (env(t / dur) if env else 1))
    return x


def water(r, dur, pts, c=700, w=1.3, splash=0.0):
    x = nz(r, dur, lambda t, f: bump(f, c, w) * tilt(f, c, -2.5))
    m = 1 + .5 * slow_noise(len(x), 7, r)
    b = bubbles(r, dur - .05, 60, 350, 2600).mean(0)
    k = min(len(b), len(x))
    x = x * np.clip(m, .1, 3)
    x[:k] += .35 * b[:k]
    return shape(x, pts)


def jingle(r, v=.5, k=9):
    """harness bells: fewer, bigger and rounder than hand sleigh bells"""
    n = N(.7)
    x = np.zeros(n)
    for i in range(k):
        f = r.choice([1480, 1660, 1870, 2100, 2350, 2630]) * r.uniform(.985, 1.015)
        g = modal([f, f * 1.51, f * 2.27, f * 3.1], [1, .4, .22, .08], [r.uniform(.2, .45), .16, .09, .05], .5, r, .0008)
        place(x, g, abs(r.normal(0, .035)), r.uniform(.25, 1))
    return lp(x, 7000, 1)


def hoof(r, v=.8, low=.5):
    """hoof on thick ice: a blunt knock, a short hollow ring, a chip of frost"""
    n = N(.24)
    t = np.arange(n) / SR
    f = r.uniform(300, 380)
    x = modal([f, f * 1.62, f * 2.7, f * 3.9], [1, .75, .4 * v, .2 * v], [.042, .034, .024, .016], .24, r, .0006)
    x += low * np.sin(TAU * np.cumsum(82 + 90 * np.exp(-t / .010)) / SR) * np.exp(-t / .022)
    ph = TAU * np.cumsum(620 + 1500 * np.exp(-t / .012)) / SR
    x += .16 * np.sin(ph) * np.exp(-t / .035)
    return x + .30 * lp(grains(r, .06, 420, 900, 4200, (.0006, .003), tail=.18)[:n], 5000, 1)


def wing(r, dur=.6, size=1.0, feathers=.25):
    """a very large, soft wing: the downstroke pushes air, the upstroke rustles"""
    def mag(t, f):
        u = t / dur
        dn = np.exp(-((u - .30) / .15) ** 2)
        up_ = .30 * np.exp(-((u - .74) / .13) ** 2)
        c = 170 / size * (1 + .9 * dn)
        return dn * (1.2 * bump(f, c, .75) + .35 * bump(f, 620, .7)) + up_ * (.6 * bump(f, 420, .8)) + feathers * (dn * .10 + up_ * .32) * bump(f, 2300, .8)
    return nz(r, dur * 1.1, mag)


def crack_ice(r, v=.8, dur=.9, deep=True):
    """ice letting go: a sharp split, plate waves that chirp downwards, crumbs"""
    n = N(dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i in range(int(3 + 5 * v)):
        t0 = 0 if i == 0 else r.exponential(.11)
        m = N(.22)
        tt = np.arange(m) / SR
        f = r.uniform(280, 520) + r.uniform(1800, 3400) * np.exp(-tt / r.uniform(.006, .016))
        place(x, np.sin(TAU * np.cumsum(f) / SR) * np.exp(-tt / r.uniform(.03, .07)) * (1 - np.exp(-tt / .0006)), t0, r.uniform(.3, 1) * (1 if i else 1.3))
        place(x, lp(r.standard_normal(N(.05)), 3500) * np.exp(-np.arange(N(.05)) / SR / .008), t0, .5)
    g = grains(r, dur * .8, 240, 500, 3800, (.001, .005), lambda u: np.exp(-u * 3), tail=.05)
    x[:len(g)] += .5 * g[:n]
    if deep:
        x += 1.1 * v * lp(r.standard_normal(n), 130) * (1 - np.exp(-t / .008)) * np.exp(-t / .16) * 3
    return fade(x, .0005, .05)


def whale(r, dur, pts, vib=.6):
    """whale song: a gliding voice with a hollow throat, second voice an octave below at the turns"""
    n = N(dur)
    t = np.arange(n) / SR
    m = bp(pts, n) + .12 * np.sin(TAU * 4.2 * t) * vib + .10 * slow_noise(n, 3, r)
    ph = TAU * np.cumsum(mtof(m)) / SR
    e = bp([(0, 0), (dur * .22, .8), (dur * .5, 1), (dur * .8, .6), (dur, 0)], n)
    x = np.sin(ph) + .42 * np.sin(2 * ph + .4) + .22 * np.sin(3 * ph) * e + .10 * np.sin(4 * ph) * e + .28 * np.sin(ph * .5) * bp([(0, 0), (dur * .55, .2), (dur * .8, 1), (dur, 0)], n)
    y = peak(peak(x, 420, 1.6, 7), 1050, 2, 4)
    y = y + .05 * nz(r, dur, lambda tt, f: bump(f, 700, .8))
    return lp(y * e * (1 + .10 * slow_noise(n, 6, r)), 2200)


def tick(r, f=2300, v=.5):
    x = modal([f, f * 1.37, f * .52, f * .27], [.5, .25 * v, .5, .35], [.012, .008, .018, .03], .05, r, .0004)
    return lp(x, 4500, 1)


def breath(r, dur, inhale=True, small=1.2):
    """air through a small mouth, vowel-coloured, no voice"""
    def mag(t, f):
        u = np.clip(t / dur, 0, 1)
        k = (.9 + .25 * u) if inhale else (1.15 - .35 * u)
        return (bump(f, 620 * small * k, .35) + .8 * bump(f, 1500 * small * k, .3) + .35 * bump(f, 2900 * small, .4)) * tilt(f, 900, -1)
    return shape(nz(r, dur, mag, 512), [(0, 0), (dur * (.55 if inhale else .22), 1), (dur * .85, .35), (dur, 0)])


def bird(r, f, kind=0):
    """small dawn phrases, rounded"""
    L = {0: [(0, .09, 1, 1.25), (.13, .07, 1.3, 1.1), (.24, .12, 1.12, 1.4)], 1: [(0, .05, 1.2, 1.0), (.08, .05, 1.2, 1.0), (.16, .05, 1.2, 1.0), (.24, .05, 1.2, 1.0)], 2: [(0, .22, 1.0, 1.12), (.28, .16, .9, .84)]}[kind]
    x = np.zeros(N(.6))
    for t0, d, a, b in L:
        n = N(d)
        u = np.arange(n) / n
        q = f * (a + (b - a) * u + .03 * np.sin(TAU * 28 * u * d))
        y = np.sin(TAU * np.cumsum(q) / SR)
        place(x, (y + .08 * np.sin(2 * TAU * np.cumsum(q) / SR)) * np.sin(np.pi * u) ** 1.2, t0, r.uniform(.7, 1))
    return x


# ================================================================== effects, act by act
def act_I(B, c, D):
    r = B.r
    H = dict(room="hall", wet=-9)
    s1, s2, s3 = c("S01"), c("S02"), c("S03")
    import score
    beats = [b for b in score.beats(c) if b < s3 - .02]
    # gifts slide past the lens
    for i, (t, a, b) in enumerate([(.15, -.9, .5), (1.35, .8, -.6), (2.5, -.7, .8), (3.35, .6, -.4)]):
        t *= c.dur("S01") / 4
        x = swish(r, .75, 900, 520, .9, .45, .5) + .25 * np.pad(grains(r, .6, 160, 500, 2600, (.001, .005), lambda u: np.sin(np.pi * u)), (0, N(.12)))[:N(.75)]
        B.add(x, t, -19, a, p2=b, **H)
    # brass sorting wheel: a ratchet of eight teeth per bar step, a gate falls on the bar
    for i, b in enumerate(beats):
        if b < s2:
            for k in range(3):
                B.add(clank(r, 1150 + 60 * k, .07, .3, 5), b + .10 + k * .055 + r.normal(0, .003), -33 + k, .38, **H)
            if i % 4 == 2:
                B.add(knock(r, 170, .12, .7), b + .28, -22, .42, **H)
                B.add(clank(r, 720, .3, .4), b + .285, -31, .42, **H)
            if i % 4 == 0:
                B.add(modal([1975, 3950 * 1.01, 5300], [1, .2, .1], [.7, .3, .12], .8, r, .001), b + .19, -34, -.35, **H)
    # crane chain and lift
    for i in range(16):
        B.add(clank(r, r.uniform(1300, 1900), .09, .3, 5), .3 + i * .19 + r.normal(0, .02), -38 + 3 * np.sin(i), -.55 + i * .03, **H)
    B.add(knock(r, 92, .22, .6, 700), c.dur("S01") * .62, -20, -.6, **H)
    # hammers of the toy benches far away
    for i in range(11):
        B.add(knock(r, r.uniform(320, 620), .05, .5), r.uniform(.2, s3 - .4), r.uniform(-37, -31), r.uniform(-.9, .9), "hall", -3)
    # stamps on the beat, each with paper
    for i, t in enumerate(c.all("stamp_hits")):
        x = np.zeros(N(.3))
        place(x, knock(r, 128, .10, .8, 1300), 0, 1)
        place(x, knock(r, 300, .05, .6, 2200), .001, .5)
        place(x, clank(r, 880, .12, .3, 4), .004, .10)
        B.add(x, t, -7.5 - (i % 2), .06, "hall", -14)
        B.add(paper(r, .16), t + .15, -24, .15, "hall", -16)
        B.add(cloth(r, .12), t - .14, -34, .05)
    B.add(cloth(r, .3), c("glance_up") - .05, -31, 0, "hall", -14)
    B.add(cloth(r, .22), c("double_take") - .04, -27, 0, "hall", -14)
    # the forgotten present: the room holds its breath; the last wagon is shut far behind
    t = c("wagon_shut")
    B.add(swish(r, .55, 260, 180, .7, .7), t - .55, -29, .3, "hall", -2)
    B.add(knock(r, 105, .2, .7, 800), t, -20, .32, "hall", -1)
    B.add(clank(r, 540, .5, .4), t + .07, -29, .34, "hall", 0)
    # gasp, stamp falls, present is taken
    B.add(breath(r, .26, True, 1.35), c("gasp"), -24, 0, "hall", -16)
    t = c("stamp_drop")
    for k, (a, l) in enumerate([(0, -17), (.13, -23), (.215, -28), (.265, -32)]):
        B.add(knock(r, 210 + 25 * k, .06, .7, 2200), t + a, l, .12 + .05 * k, "hall", -12)
    t = c("grab_present")
    B.add(paper(r, .28), t - .05, -20, 0, "hall", -16)
    B.add(cloth(r, .3), t - .1, -24, 0, "hall", -16)
    B.add(knock(r, 160, .07, .4, 900), t + .05, -23, 0, "hall", -14)
    # the run
    st = D["run_steps"]
    for i, t in enumerate(st):
        u = (t - st[0]) / (st[-1] - st[0])
        stn = t > c("S06")
        p = -.45 + .8 * ((t - c("S05")) / c.dur("S05") if not stn else (t - c("S06")) / c.dur("S06"))
        h0, h1 = c.all("beam_hop")
        if h0 + .04 < t < h1 - .04:  # in the air over the beam
            continue
        B.add(step_wood(r, .6, 1.12 if not stn else .9), t, -16.5 + r.uniform(-1.5, 1) + (1.5 if i % 2 else 0), p, "hall", -10 if not stn else -14)
        if i % 3 == 1:
            B.add(paper(r, .09), t + .03, -34, p)
            B.add(cloth(r, .14), t + .02, -33, p)
        if i % 4 == 2:
            B.add(breath(r, .13, i % 8 == 2, 1.4), t + .06, -35, p)
    h0, h1 = c.all("beam_hop")
    B.add(swish(r, .5, 300, 700, .7, .5), h0, -25, .1, "hall", -14)
    B.add(step_wood(r, .9, .8), h1, -12, .2, "hall", -12)
    B.add(paper(r, .16), h1 + .02, -24, .2)
    B.add(breath(r, .18, False, 1.4), h1 + .03, -26, .2)
    t = c("duck_plank")
    B.add(swish(r, .45, 420, 260, .7, .5), t - .2, -19, .5, p2=-.6, **H)
    B.add(knock(r, 240, .16, .5, 1200), t + .33, -27, -.5, **H)
    t = c("squeeze_stack")
    for i in range(7):
        B.add(knock(r, r.uniform(200, 420), .05, .4, 1200), t - .12 + .062 * i + r.normal(0, .008), -27 + 3 * np.sin(i * 1.3), .25 - .06 * i, **H)
    B.add(paper(r, .3), t, -29, .1, **H)
    # the engine pulls out
    t0 = c("S06")
    B.add(whistle(r, .78, [64, 69, 73]), c("whistle"), -17, .35, "hall", -3)
    B.add(steam(r, 2.6, [(0, 0), (.25, 1), (1.1, .5), (2.6, 0)]), t0 - .1, -21, .5, p2=.1, room="hall", wet=-8)
    B.add(clank(r, 210, .5, .6), t0 + .12, -20, .5, "hall", -8)
    for i in range(6):  # couplings take up the slack down the train
        B.add(clank(r, 260 + 20 * i, .3, .5), t0 + .35 + .09 * i, -26 + i, .5 - .16 * i, "hall", -8)
    for t in [x for x in D["chuffs"] if x < c("S08") + c("tunnel_exit") - c("S08")]:
        u = (t - t0) / (c("S08") - t0)
        B.add(chuff(r, .8, .30 - .14 * np.clip(u, 0, 1)), t, -13 - 2 * u, .45 - .1 * u, "hall", -7)
    # leap: a held breath of air, mitten on brass, boots on the balcony
    t = c("leap")
    B.add(swish(r, max(.4, c("rail_grab") - t), 300, 900, .9, .6), t + .02, -19, -.1, p2=.35)
    B.add(cloth(r, .5), t + .05, -25, 0, p2=.3)
    t = c("rail_grab")
    B.add(knock(r, 150, .08, .5, 700), t, -13, .15)
    B.add(clank(r, 460, .55, .35, 6), t + .003, -23, .15)
    B.add(cloth(r, .28), t - .02, -21, .1)
    t = c("balcony_land")
    B.add(knock(r, 118, .12, .7, 900), t, -15, .05)
    B.add(knock(r, 140, .1, .6, 900), t + .075, -18, .12)
    B.add(paper(r, .14), t + .05, -28, 0)
    B.add(breath(r, .3, False, 1.35), t + .13, -29, .05)
    rails(B, c, D, c("S07") - .1, c("S08"), -21)


def rails(B, c, D, a, b, lev, room=None, muff=None):
    """rail joints: two axles of a bogie, twice per rail length, spaced by wheel speed"""
    r = B.r
    t, v = c.curve("wheel_rps")
    x = a
    while x < b:
        w = float(np.interp(x, t, v))
        sp = 3.6 * w  # metres per second
        for off in (0, 1.5):
            for f, l in ((160, 0), (420, -5)):
                y = knock(r, f * r.uniform(.96, 1.04), .07, .6, 1100)
                y = lp(y, muff) if muff else y
                B.add(y, x + off / max(sp, 1.5), lev + l + r.uniform(-1.5, .5) - (1.5 if off else 0), r.uniform(-.25, .25), room, -12)
        x += 5.2 / max(sp, 1.5)


def act_II(B, c, D):
    r = B.r
    P = dict(room="peaks", wet=-7)
    s8, s9, s10, s11, s12 = (c(f"S{i:02d}") for i in range(8, 13)); c1, hit = c("C1"), c("crash_hit")
    tx = c("tunnel_exit")
    B.add(swish(r, 1.1, 500, 1500, 1.2, .28, .8), tx - .16, -14, -.3, p2=.5, **P)
    B.add(whistle(r, .5, [65, 69, 72]), tx + .55, -24, .3, "peaks", 0)
    sh = {"S08": (-20, .1, None), "S09": (-13.5, .15, None), "S10": (-25, 0, 700), "S11": (-20, 0, None), "S12": (-23, 0, 900), "C1": (-16, 0, None)}
    for t in D["chuffs"]:
        if t < tx:
            continue
        for k, (l, p, m) in sh.items():
            if c(k) <= t < c(k + "+"):
                a = r.uniform(-1, .6) + (1.6 if D["chuffs"].index(t) % 4 == 0 else 0)
                if k == "S08":
                    p, l = -.35 + .7 * (t - s8) / c.dur("S08"), l + 1.5 * np.sin(np.pi * (t - s8) / c.dur("S08"))
                x = chuff(r, .7, .13 if k != "S12" else .2, .5)
                B.add(lp(x, m) if m else x, t, l + a, p, None if m else "peaks", -8)
    rails(B, c, D, tx, s9, -28, "peaks")
    rails(B, c, D, s9, s10, -17)
    rails(B, c, D, s10, s11, -27, None, 600)
    rails(B, c, D, s12, c1, -26, None, 700)
    rails(B, c, D, c1, hit, -18, "peaks")
    # S09 rods, valve gear, plough
    t, v = c.curve("wheel_rps")
    for i, x in enumerate(c.cycles("wheel_rps", s9, s10, 2)):
        B.add(clank(r, 330 if i % 2 else 390, .16, .5, 6), x + .03, -22, -.1 + .2 * (i % 2))
        B.add(clank(r, 1250, .05, .3, 4), x + .11, -32, .2)
    d = c.dur("S09")
    B.add(shape(nz(r, d, lambda t, f: bump(f, 1300, 1.2) * tilt(f, 1000, -3) + .5 * bump(f, 260, .8)) * (1 + .3 * slow_noise(N(d), 8, r)), [(0, .5), (.7 * d / 2, 1), (d - .05, .6), (d, 0)]), s9, -20, -.2, p2=.4)
    B.add(swish(r, .9, 900, 400, 1.1, .3, .6), c("plough_burst") - .2, -15, -.5, p2=.7, **P)
    B.add(steam(r, 1.2, [(0, 0), (.3, 1), (1.2, 0)], 1900), s9 + .9 * d / 2, -23, .6, p2=-.5)
    # S10 the cab
    C = dict(room="cab", wet=-10)
    t = c("watch_open")
    B.add(clank(r, 1500, .12, .35, 5), t, -25, -.12, **C)
    B.add(tick(r, 1700), t + .02, -24, -.12, **C)
    x, plop = t + .12, c("snow_plop")
    i = 0
    while x < s11 - .05:
        k = tick(r, 2150 if i % 2 else 1900)
        B.add(k if x < plop else lp(k, 700), x, -25 if x < plop else -33, -.12, **C)
        x += .2
        i += 1
    B.add(paper(r, .22), c("present_lift"), -25, .2, **C)
    B.add(cloth(r, .35), c("present_lift") - .1, -28, .2, **C)
    B.add(swish(r, .3, 700, 350, .7, .7), plop - .3, -31, .1, p2=-.1)
    x = nz(r, .22, lambda t, f: (1 - np.exp(-t / .004)) * np.exp(-t / .035) * (bump(f, 330, .8) + .4 * bump(f, 1200, .7)), 512)
    x[:N(.12)] += .7 * modal([150, 235], [1, .5], [.09, .06], .12, r, .003)
    B.add(x, plop, -13, -.1, **C)
    B.add(lp(grains(r, .25, 160, 700, 2600, (.001, .004), lambda u: 1 - u), 3000), plop + .06, -30, -.1)
    for i in range(12):  # firebox
        B.add(lp(knock(r, r.uniform(280, 700), .02, .8, 2500), 2600), r.uniform(s10, s11 - .1), r.uniform(-38, -29), .55, **C)
    # S11 avalanche
    t = c("avalanche_crack")
    B.add(crack_ice(r, .9, 1.1), t, -11, .25, "peaks", -3)
    B.add(crack_ice(r, .6, .8), t + .21, -17, .5, "peaks", 0)
    L = hit + .5 - t
    u1 = (c("avalanche_hits_line") - t) / L

    def av(tt, f):
        u = tt / L
        g = np.interp(u, [0, .06, u1, (s12 - t) / L, (s12 - t) / L + .02, .8, 1], [0, .10, 1, 1, .5, .9, .6])
        c_ = np.interp(u, [0, u1, 1], [90, 210, 120])
        return g * (1.5 * bump(f, c_ * .5, .7) + 1.1 * bump(f, c_ * 1.6, .9) + .34 * g * bump(f, 1300, 1.1))
    x = np.stack([nz(rng("avL"), L, av, 2048), nz(rng("avR"), L, av, 2048)])
    m = np.clip(1 + .30 * slow_noise(x.shape[1], 5, r), .2, 2)
    lo = lp(x, 160)
    x = (x - lo + .5 * (lo + lo[::-1])) * m
    B.add(x, t, -8.5, room="peaks", wet=-14)
    for i in range(26):
        a = r.uniform(.5, (s12 - t) / L * L)
        B.add(knock(r, r.uniform(55, 130), .16, .7, 500), t + a, -20 + 5 * a / L, r.uniform(-.7, .9), "peaks", -9)
    # S12 the brake, sparks, lantern
    t = c("brake")
    for i in range(5):
        B.add(clank(r, 620 + 30 * i, .08, .5, 5), t - .10 + i * .032, -21 + i, -.2, **C)
    B.add(clank(r, 240, .35, .7), t + .06, -15, -.2, **C)
    L = c("S12+") - t - .15
    n = N(L)
    tt = np.arange(n) / SR
    sq = np.zeros(n)
    for f, a in ((742, 1), (1108, .5), (1490, .22)):
        q = f * (1 - .10 * (tt / L) ** 2) * 2 ** (18 * slow_noise(n, 9, r) / 1200)
        sq += a * np.sin(TAU * np.cumsum(q) / SR + r.uniform(0, 6)) * np.clip(1 + .55 * slow_noise(n, 22, r), 0, 2)
    sq = sq + 1.6 * nz(r, L, lambda t, f: bump(f, 950, .35) + .6 * bump(f, 420, .6))
    B.add(lp(shape(sq, [(0, 0), (.16, 1), (L * .55, .6), (L, 0)]), 2200), t + .08, -22, 0, room="cab", wet=-8)
    B.add(shape(nz(r, L, lambda t, f: 1.3 * bump(f, 120, .7) + .7 * bump(f, 480, .8)), [(0, 0), (.1, 1), (L * .6, .7), (L, .2)]), t + .05, -17, 0)
    B.add(lp(grains(r, .9, 260, 1500, 5200, (.0006, .003), lambda u: (1 - u) ** .8), 5200), t + .15, -27, .55, p2=-.4)


def act_III(B, c, D):
    r = B.r
    s15, s16, s17, s18, s19 = (c(f"S{i}") for i in range(15, 20))
    Q = dict(room="quay", wet=-10)
    U = dict(room="sub", wet=-7)
    W = dict(room="deep", wet=-3)
    # S15 inside
    for i, t in enumerate(c.all("valve_turn")):
        n = N(.55)
        q = 210 * (1 + .22 * np.sin(np.linspace(0, np.pi, n))) * 2 ** (30 * slow_noise(n, 12, r) / 1200)
        x = np.tanh(1.8 * np.sin(TAU * np.cumsum(q) / SR)) * np.clip(.4 + .8 * slow_noise(n, 24, r), 0, 2)
        x = lp(reson(x, 640, 5) + .5 * reson(x, 1240, 6), 2000)
        B.add(shape(x, [(0, 0), (.12, 1), (.4, .7), (.55, 0)]), t, -27, -.15, **U)
        for k in range(5):
            B.add(clank(r, 520, .06, .3, 4), t + .06 + k * .085, -31, -.15, **U)
        B.add(cloth(r, .3), t + .02, -33, -.15, **U)
    t = c("strap")
    B.add(cloth(r, .22), t - .15, -27, .4, **U)
    for k in range(4):
        B.add(clank(r, 1350, .05, .4, 4), t + .035 * k, -29, .4, **U)
    B.add(clank(r, 760, .18, .5, 6), t + .19, -23, .42, **U)
    t = c("ballast")
    L = s16 + 1.6 - t
    B.add(shape(nz(r, L, lambda tt, f: bump(f, 260, 1.0) + .35 * bump(f, 900, .7)), [(0, 0), (.25, .6), (s16 - t, 1), (s16 - t + .5, .5), (L, 0)]), t, -22, 0, "sub", -10)
    ping(B, r, s15 + .5, -30, U)
    # S16 under the ice
    x = bubbles(r, 2.2, 75, 200, 1300, lambda u: np.exp(-1.6 * u))
    B.add(x, s16 - .05, -20, **W)
    B.add(swish(r, 1.6, 420, 120, 1.0, .12, 1.0), s16 - .1, -20, 0, **W)
    for a, p, l in ((.35, -.5, -30), (1.45, .6, -32), (2.3, -.2, -34)):
        B.add(lp(crack_ice(r, .4, .7, False), 1500), s16 + a * c.dur("S16") / 3, l, p, "deep", 2)
    t = c("fish_part")
    x = nz(r, 1.3, lambda tt, f: np.exp(-((tt - .45) / .24) ** 2) * bump(f, 1500, .7), 512) * np.clip(1 + .9 * slow_noise(N(1.3), 32, r), 0, 3)
    B.add(x, t - .4, -26, -.7, p2=.7, **W)
    B.add(lp(grains(r, .9, 110, 700, 2200, (.003, .010), lambda u: np.sin(np.pi * u)), 2600), t - .3, -31, .5, p2=-.5, **W)
    ping(B, r, s16 + .95, -31, W)
    # S17 jellyfish: small glowing tones that belong to the harmony
    for i, t in enumerate(c.all("jelly_glow")):
        m = [82, 86, 89, 84][i % 4]
        f = float(mtof(m))
        n = N(1.5)
        x = modal([f, f * 2.01, f * .5], [1, .14, .2], [1.2, .5, .9], 1.5, r, .05)
        B.add(x, t, -31, -.6 + .4 * i, **W)
        B.add(swish(r, .9, 150, 260, .7, .4), t - .1, -29, -.6 + .4 * i, **W)
    for i in range(7):
        t = s17 + r.uniform(.1, c.dur("S17") - .1)
        B.add(bubble(r, r.uniform(420, 900), .06, .9), t, -30, r.uniform(-.7, .7), "deep", 2)
    # S18 the whale
    t = c("whale_call")
    e = c("eye_meet")
    B.add(whale(r, 2.1, [(0, 50), (.5, 53), (1.1, 58), (1.6, 57), (2.1, 46)]), t, -21.5, -.5, p2=.2, room="deep", wet=-3)
    B.add(whale(rng("w2"), 1.5, [(0, 62), (.4, 65), (.9, 70), (1.5, 65)], .3), min(e + .15, s19 - 1.7), -27, .4, p2=.7, room="deep", wet=1)
    B.add(whale(rng("w3"), 1.3, [(0, 46), (.7, 50), (1.3, 44)], .2), s18 + .05, -31, -.7, p2=-.4, room="deep", wet=0)
    B.add(swish(r, c.dur("S18") * .9, 80, 130, .9, .5), s18 + .1, -22, -.6, p2=.6, **W)
    B.add(breath(r, .45, True, 1.3), e - .1, -30, .05, "sub", -14)
    B.add(breath(r, .6, False, 1.3), c("breath_out") - .1, -28, .05, "sub", -14)


def ping(B, r, t, lev, kw):
    """soft warm sonar, tuned to the harmony"""
    f = float(mtof(77))
    n = N(1.0)
    tt = np.arange(n) / SR
    B.add(np.sin(TAU * f * tt) * (1 - np.exp(-tt / .012)) * np.exp(-tt / .22), t, lev, .3, **kw)


def act_IV(B, c, D):
    r = B.r
    I = dict(room="ice", wet=-8)
    s19, s20, s21, s22, s23, s24, s25, s26, s27 = (c(f"S{i}") for i in range(19, 28))
    # S19
    t = c("ice_break")
    B.add(shape(nz(r, t - s19 + .1, lambda tt, f: bump(f, 90, .8) + .3 * bump(f, 300, .7)), [(0, .1), (t - s19, 1), (t - s19 + .1, 0)]), s19, -16, 0)
    B.add(crack_ice(r, 1, 1.4), t, -8, 0, "ice", -5)
    for a, p, l in ((.12, -.5, -14), (.27, .5, -15), (.52, -.2, -18), (.9, .6, -22), (1.3, -.6, -25)):
        B.add(crack_ice(r, .7, .9), t + a, l, p, **I)
    L = c("S19+") - t + 1.0
    B.add(np.stack([water(rng("wl"), L, [(0, 0), (.12, 1), (.7, .6), (1.5, .35), (L, 0)], 620), water(rng("wr"), L, [(0, 0), (.15, 1), (.75, .65), (1.5, .3), (L, 0)], 680)]), t, -13, **I)
    tw = c("water_pour")
    B.add(water(r, 1.8, [(0, 0), (.3, 1), (1.0, .5), (1.8, 0)], 1100, 1.0), tw - .1, -20, .3, **I)
    for i in range(6):
        B.add(clank(r, r.uniform(420, 900), .35, .25, 4), t + .5 + i * .26, -30, r.uniform(-.7, .7), **I)
    B.add(shape(nz(r, 1.2, lambda tt, f: bump(f, 65, .6)), [(0, 0), (.05, 1), (1.2, 0)]), t, -12, 0)
    # S20
    t = c("courier_take")
    B.add(paper(r, .28), t, -23, .05)
    B.add(cloth(r, .35), t - .12, -25, .0)
    B.add(paper(r, .18), t + .62, -29, .08)
    for i, a in enumerate((.15, .5, 1.95)):
        B.add(step_snow(r, .5), s20 + a * c.dur("S20") / 2.5, -25, -.3 + .3 * i)
    snort(B, r, c("horse_snort"), -18, .4)
    snort(B, r, s20 + .3, -29, .7)
    B.add(jingle(r, .4, 5), c("nod") + .05, -27, .5, **I)
    B.add(jingle(r, .3, 4), s20 + .2, -31, .6, **I)
    # S21
    for i, t in enumerate(c.all("hoof_paw")):
        B.add(hoof(r, .6), t, -17, -.25, **I)
        B.add(shape(grains(r, .24, 620, 700, 3600, (.0008, .004)), [(0, .2), (.1, 1), (.27, 0)]), t + .06, -23, -.25, p2=-.05, **I)
        B.add(jingle(r, .4, 5), t + .03, -29, -.1, **I)
    t = c("wings_open")
    B.add(wing(r, .95, .9, .8), t - .22, -13, -.4, p2=.4)
    for i in range(4):
        B.add(shape(nz(r, .16, lambda tt, f: bump(f, 700, .9) + .5 * bump(f, 2200, .7), 512), [(0, 0), (.05, 1), (.16, 0)]), t + .42 + i * .105, -23 - i, -.2 + .15 * i)
    B.add(jingle(r, .6, 8), t + .12, -26, .1, **I)
    snort(B, r, s21 + .62 * c.dur("S21"), -25, .35)
    for t in c.all("neck_pat"):
        B.add(lp(knock(r, 150, .05, .3, 700), 900), t, -24, .15)
    for i in range(4):  # leather and traces
        x = bpf(np.tanh(3 * np.sin(TAU * np.cumsum(170 + 40 * slow_noise(N(.28), 10, r)) / SR)) * np.clip(slow_noise(N(.28), 40, r), 0, 2), 250, 1400)
        B.add(shape(x, [(0, 0), (.1, 1), (.28, 0)]), s21 + c.dur("S21") * (.5 + .13 * i), -31, -.4 + .25 * i)
    B.add(paper(r, .16), s21 + c.dur("S21") * .86, -30, .3)
    # S22 gallop: four beats and a flight, a pair of horses slightly apart
    st = D["hoof_strides"]
    lo = c("lift_off")
    pat = D["hoof_pattern"]["at"]
    for i, t in enumerate(st):
        T = (st[i + 1] if i + 1 < len(st) else lo) - t
        for h, (dt, l, p) in enumerate(((0, 0, -.18), (.055, -3.5, .22))):
            for k, a in enumerate(pat):
                B.add(hoof(r, .8, (.55, .15, .15, .7)[k] if h == 0 else .08), t + a * T + dt + r.normal(0, .004), -14.5 + l + (0, -3, -1, 2.5)[k] + r.uniform(-.8, .8), p + .06 * k, "ice", -15)
        B.add(jingle(r, .7, 8), t + .52 * T, -22, .1, **I)
        B.add(jingle(r, .4, 5), t + .06 * T, -28, .15, **I)
        B.add(breath(r, .2, False, .62), t + .56 * T, -24, -.1)
    L = lo - s22 + .1
    x = nz(r, L, lambda tt, f: bump(f, 1500, .9) * tilt(f, 1200, -2) + .5 * bump(f, 330, .7)) * np.clip(1 + .25 * slow_noise(N(L), 9, r), .2, 2)
    B.add(shape(x, [(0, 0), (.3, .7), (L - .15, 1), (L, 0)]), s22, -21, .3)
    # wing beats: S22 to S27
    lev = {"S22": -15, "S23": -12, "S24": -18, "S25": -19, "S26": -20, "S27": -19}
    wb = D["wing_beats"]
    for i, t in enumerate(wb):
        T = (wb[i + 1] - t) if i + 1 < len(wb) else .8
        for k, l in lev.items():
            if c(k) <= t < c(k + "+"):
                B.add(wing(r, min(T, 1.1), 1.0, .3), t, l + r.uniform(-1, 1), -.25, p2=.05)
                B.add(wing(r, min(T, 1.1), 1.12, .3), t + .09, l - 4, .35, p2=.15)
                if k in ("S22", "S23", "S24"):
                    B.add(jingle(r, .3, 4), t + .3 * T, -31, .2)
    B.add(swish(r, 1.3, 180, 700, 1.1, .5, .8), lo - .25, -13, -.4, p2=.5)
    # S24 scarf and hair
    x = shape(nz(r, c.dur("S24"), lambda tt, f: bump(f, 520, .9) + .3 * bump(f, 1700, .6)) * np.clip(slow_noise(N(c.dur("S24")), 13, r), 0, 2.5), [(0, .7), (c.dur("S24") - .1, 1), (c.dur("S24"), 0)])
    B.add(x, s24, -20, .3)
    B.add(breath(r, .5, True, 1.3), s24 + .55 * c.dur("S24"), -29, 0)
    # S25 through the cloud
    t = c("cloud_burst")
    B.add(swish(r, 1.0, 160, 420, 1.0, .75, .7), t - .75, -15, 0)
    B.add(swish(r, 2.2, 1100, 420, 1.2, .10, .5), t - .1, -14, -.3, p2=.3, room="peaks", wet=-8)
    # S26
    t = c("tip_down")
    B.add(swish(r, 2.2, 260, 620, .9, .55, .4), t - .1, -19, .4, p2=-.2)
    B.add(jingle(r, .4, 6), t + .1, -29, .1, "peaks", -4)


def snort(B, r, t, lev, p):
    """horse: air through big nostrils with a loose-lipped flutter"""
    n = N(.62)
    x = noise_tf(n, lambda tt, f: bump(f, 520, .7) + .6 * bump(f, 1350, .6) + .22 * bump(f, 2700, .6), r, 512)
    tt = np.arange(n) / SR
    fl = .5 + .5 * np.sin(TAU * np.cumsum(27 - 14 * tt / .62) / SR)
    x = x * (1 - .8 * np.clip((tt - .1) / .15, 0, 1) * fl)
    B.add(shape(x, [(0, 0), (.06, 1), (.22, .7), (.62, 0)]), t, lev, p, "ice", -12)


def act_V(B, c, D):
    r = B.r
    R = dict(room="room", wet=-9)
    s27, s28, s29, s30, s31 = (c(f"S{i}") for i in range(27, 32))
    # S27 roof
    for i, t in enumerate(c.all("roof_steps")):
        B.add(step_snow(r, .7, .30), t, -17 + r.uniform(-1.5, 1), -.3 + .13 * i)
        if i % 2:
            B.add(cloth(r, .2), t + .05, -31, -.3 + .13 * i)
    B.add(lp(grains(r, .7, 170, 500, 2600, (.001, .005), lambda u: 1 - u), 3200), c("roof_steps") + .1, -29, -.4)
    B.add(jingle(r, .3, 5), s27 + .5, -30, -.3)
    snort(B, r, s27 + .55 * c.dur("S27"), -31, -.5)
    # K1, K2, K3: over the rim, down the flue, and the breath that catches
    F = dict(room="cab", wet=-6)
    t = c("chimney_hop")
    B.add(breath(r, .5, True, 1.2), t - .55, -21, .1, **F)
    B.add(step_snow(r, .6, .25), t - .02, -20, .1)
    B.add(cloth(r, .3), t, -20, .1)
    t = c("chimney_in")
    B.add(swish(r, .55, 900, 220, .9, .6), t - .06, -15, .1, **F)
    B.add(shape(nz(r, .9, lambda tt, f: (1 - np.exp(-tt / .01)) * np.exp(-tt / .22) * (1.1 * bump(f, 240, .9) + .5 * bump(f, 1100, 1)), 512), [(0, 1), (.9, 0)]), t + .08, -15, .1, **F)
    B.add(lp(grains(r, .9, 150, 500, 2600, (.001, .005), lambda u: 1 - u), 3200), t + .1, -24, .1)
    k2, L2 = c("K2"), c.dur("K2")
    B.add(shape(grains(r, L2, 420, 300, 2300, (.001, .006)), [(0, 1), (.30, .8), (.42, .15), (.62, .15), (.80, .9), (1.0, .8), (1.12, .1), (1.22, .1), (1.32, 1), (L2, .7)]), k2, -17, 0, **F)
    for i, t in enumerate(c.all("flue_grip")):
        for j in range(3):
            B.add(lp(knock(r, 150 - 20 * i + 40 * j, .10, .7, 1500), 1900), t + .035 * j, -14 - 2 * j, (-1) ** j * .4, **F)
        B.add(cloth(r, .25), t, -21, 0, **F)
        B.add(lp(grains(r, .5, 90, 700, 3000, (.001, .005), lambda u: 1 - u), 3400), t + .08, -24, .2, **F)
        B.add(breath(r, .22, i == 1, 1.3), t + .12, -23, 0, **F)
    B.add(swish(r, .5, 700, 180, .9, .7), c("flue_fall"), -14, 0, **F)
    t = c("child_gasp")
    B.add(breath(r, .62, True, 1.45), t, -16, 0, **R)
    B.add(cloth(r, .5), t + .55, -26, -.1, **R)
    B.add(cloth(r, .4), t + .78, -28, .1, **R)
    B.add(breath(r, .8, False, 1.35), t + 1.75, -27, 0, **R)
    # S28 chimney
    t = c("soot_puff")
    e = c.all("tumble")
    B.add(shape(grains(r, .5, 380, 350, 2400, (.001, .006)), [(0, .2), (.3, 1), (.53, 0)]), s28 + .02, -23, .05, **R)
    B.add(swish(r, .5, 420, 180, .8, .8), t - .38, -23, 0, **R)
    x = nz(r, .8, lambda tt, f: (1 - np.exp(-tt / .02)) * np.exp(-tt / .16) * (1.2 * bump(f, 190, .8) + .5 * bump(f, 900, .8)), 512)
    B.add(x, t, -18, 0, **R)
    B.add(lp(grains(r, .9, 70, 700, 2600, (.001, .004), lambda u: 1 - u), 3000), t + .1, -30, .1, **R)
    for i, t in enumerate(e):
        B.add(lp(knock(r, 95 - 8 * i, .12, .5, 600), 1100), t, -19 - 2 * i, .05 + .08 * i, **R)
        B.add(cloth(r, .22), t - .02, -23 - i, .05 + .08 * i, **R)
    B.add(paper(r, .12), e[-1] + .03, -31, .1, **R)
    # S29 tiptoe, present down, bow
    for i, t in enumerate(c.all("tiptoe")):
        B.add(lp(step_wood(r, .3, .8), 900), t, -24, -.2 + .12 * i, **R)
        B.add(cloth(r, .16), t + .02, -34, -.2 + .12 * i, **R)
    t = c.all("tiptoe")[2]
    n = N(.42)
    x = np.tanh(2 * np.sin(TAU * np.cumsum(290 + 70 * np.linspace(0, 1, n) + 14 * slow_noise(n, 16, r)) / SR)) * np.clip(slow_noise(n, 34, r), 0, 2)
    B.add(shape(bpf(x, 260, 1500), [(0, 0), (.15, 1), (.42, 0)]), t + .03, -33, .05, **R)
    t = c("present_down")
    B.add(lp(knock(r, 170, .06, .3, 800), 1200), t, -21, .15, **R)
    B.add(paper(r, .22), t - .06, -25, .15, **R)
    B.add(lp(grains(r, .3, 60, 1200, 3200, (.002, .007), lambda u: np.sin(np.pi * u)), 3500), t + .12, -32, .3, **R)
    t = c("bow_straighten")
    B.add(shape(nz(r, .3, lambda tt, f: bump(f, 2400, .8) * tilt(f, 2000, -3), 512), [(0, 0), (.08, 1), (.16, .3), (.22, .8), (.3, 0)]), t - .1, -30, .15, **R)
    # S30 sits, sighs, sleeps
    t = c("sit")
    B.add(cloth(r, .4), t - .2, -23, .1, **R)
    B.add(lp(knock(r, 105, .10, .3, 500), 800), t, -22, .1, **R)
    B.add(breath(r, .5, True, 1.3), c("sigh") - .5, -29, .1, **R)
    B.add(breath(r, .95, False, 1.25), c("sigh"), -23, .1, **R)
    T, t, k = 1.55, c("asleep") - .5, 0
    while t < c.end - 1.2:
        q = -30 if t < s31 else -34 - 1.5 * k
        B.add(breath(r, .6, True, 1.2), t, q - 3, .1, **R)
        B.add(breath(r, .8, False, 1.15), t + .66, q, .1, **R)
        t += T
        k += t > s31
    # S31 a door, bare feet, morning birds outside
    t = c("child_appears")
    n = N(.6)
    x = np.tanh(1.6 * np.sin(TAU * np.cumsum(330 + 90 * np.sin(np.linspace(0, 2.4, n)) + 10 * slow_noise(n, 14, r)) / SR)) * np.clip(slow_noise(n, 30, r), 0, 2)
    B.add(shape(bpf(x, 300, 1500), [(0, 0), (.3, 1), (.6, 0)]), t - .75, -36, .6, **R)
    for i in range(3):
        B.add(lp(knock(r, 125, .06, .2, 500), 800), t - .55 + .27 * i, -28 + i * .5, .7 - .08 * i, **R)
    for i, (a, f, k, p, l) in enumerate(((.35, 2500, 2, -.6, -36), (1.25, 3100, 0, .5, -38), (2.2, 2650, 1, -.3, -39), (3.75, 2500, 2, -.6, -36), (4.6, 3000, 0, .55, -38), (5.4, 2650, 1, -.2, -40))):
        t = c("sunrise") + a
        if t < c.total - 1:
            B.add(lp(bird(r, f, k), 4200, 1), t, l, p, "ice", -2)


# ================================================================== ambiences
def beds(B, c, which):
    """a bed per world, joined with short overlaps at the cuts"""
    def bed(a, b, mag, lev, x0=.06, x1=.06, mod=(.10, .7), nfft=2048, wide=1.0):
        t0, t1 = c(a) - x0, c(b) + x1
        t0, t1 = max(0, t0), min(c.total, t1)
        L = t1 - t0
        n = N(L)
        r1, r2 = rng(f"{a}{b}{lev}l"), rng(f"{a}{b}{lev}r")
        x = np.stack([noise_tf(n, mag, r1, nfft), noise_tf(n, mag, r2, nfft)])
        m = x.mean(0)
        lo = lp(m, 220)
        x = np.stack([x[0] * wide + m * (1 - wide), x[1] * wide + m * (1 - wide)])
        x = x - lp(x, 220) + 1.3 * lo
        x *= db(np.clip(16 * mod[0] * slow_noise(n, mod[1], B.r), -6, 5))
        x /= np.sqrt(np.mean(x ** 2)) + 1e-9
        q0 = 0 if t0 == 0 else 2 * x0
        g = np.minimum(1, np.arange(n) / max(1, N(q0))) if q0 else 1
        g = g * np.minimum(1, (n - np.arange(n)) / N(2 * x1))
        place(B.d, x * np.sin(np.pi / 2 * np.clip(g, 0, 1)), t0, db(lev))
    S = lambda i: f"S{i:02d}"
    air = lambda c0, w=1.6, s=-4: (lambda t, f: bump(f, c0, w) * tilt(f, c0, s))
    if which == 1:
        hall = lambda t, f: 1.1 * bump(f, 130, .8) + .7 * bump(f, 420, 1.0) + .16 * bump(f, 1500, 1.1)
        bed("S01", "S03", hall, -31, mod=(.12, 1.2))
        bed("S03", "S04", lambda t, f: hall(t, f) / (1 + (f / 500) ** 2), -40)
        bed("S04", "S06", hall, -32, mod=(.12, 1.2))
        r = B.r
        a, b = 0, c("S06")
        t = 0.0
        while t < b:  # conveyor rollers, a soft uneven patter
            q = 1 if not c("S03") - .05 < t < c("S04") else .25
            B.add(knock(r, r.uniform(380, 520), .025, .4, 1500), t, -39 + 20 * np.log10(q) + r.uniform(-3, 2), r.uniform(-.8, .8), "hall", -5)
            t += .092 + r.normal(0, .012)
        bed("S06", "S08", lambda t, f: 1.2 * bump(f, 120, .8) + .6 * bump(f, 500, 1.1) + .2 * bump(f, 2200, 1), -31, mod=(.2, 2))
        te = c("tunnel_exit") - c("S08")
        bed("S08", "S09", lambda t, f: np.where(t < te + .06, 1.6 * bump(f, 110, .8) + .8 * bump(f, 330, .7), .5 * bump(f, 110, .8) + .7 * bump(f, 420, 1.2) + .2 * bump(f, 1500, .9)), -29, mod=(.2, 1.5))
        bed("S09", "S10", lambda t, f: .6 * bump(f, 105, .8) + .9 * bump(f, 350, 1.0) + .3 * bump(f, 1600, 1), -26, mod=(.15, 3))
        bed("S10", "S11", lambda t, f: .8 * bump(f, 100, .7) + .6 * bump(f, 260, .7) + .08 * bump(f, 900, 1), -31, mod=(.2, 4))
        bed("S11", "S12", air(420), -28, mod=(.3, 1.5))
        bed("S12", "C1", lambda t, f: .8 * bump(f, 100, .7) + .7 * bump(f, 300, .8) + .12 * bump(f, 1200, 1), -29, mod=(.2, 4))
        roar = lambda t, f: 1.4 * bump(f, 80, .8) + 1.0 * bump(f, 260, 1.0) + .34 * bump(f, 1100, 1.2)
        bed("C1", "C2", roar, -21, mod=(.3, 3))
        bed("C2", "C3", lambda t, f: 1.5 * bump(f, 80, .8) + .8 * bump(f, 240, .8) + .1 * bump(f, 900, 1), -24, mod=(.3, 4))
        bed("C3", "C5", roar, -23, mod=(.3, 3))
        bed("C5", "C6", air(300), -27, mod=(.3, 2))
        # wind that whistles a little round the engine
        for sh, l in (("S08", -36),):
            L = c.dur(sh)
            k = 520 * 2 ** (.35 * slow_noise(N(L), .8, r))
            kk = k[::N(.01)]
            B.add(shape(nz(r, L, lambda t, f: bump(f, np.interp(t, np.arange(len(kk)) * .01, kk), .16)), [(0, 0), (.5, 1), (L - .3, .8), (L, 0)]), c(sh), l + 12, -.3, p2=.4)
    if which == 2:
        r = B.r
        hull = lambda t, f: 1.4 * bump(f, 74, .5) + .7 * bump(f, 150, .5) + .2 * bump(f, 420, .8)
        dp_ = lambda t, f: 1.3 * bump(f, 62, .7) + .9 * bump(f, 160, .8) + .10 * bump(f, 520, .8)
        bed("C6", "C7", dp_, -26, .03, .06, mod=(.25, 1.5))
        bed("C7", "C8", lambda t, f: .9 * bump(f, 95, .7) + 1.0 * bump(f, 420, 1.0) + .5 * bump(f, 1700, 1.1), -24, mod=(.25, 3))
        bed("C8", "C9", dp_, -29, .06, .06, mod=(.2, .8))
        bed("C9", "S16", hull, -29, mod=(.10, 2))
        bed("S16", "S18", lambda t, f: 1.2 * bump(f, 70, .7) + .8 * bump(f, 180, .8) + .12 * bump(f, 600, .8), -29, .15, .1, mod=(.2, .6))
        bed("S18", "S19", lambda t, f: 1.3 * bump(f, 66, .7) + .6 * bump(f, 150, .7) + .06 * bump(f, 500, .8), -31, .1, .06, mod=(.2, .5))
        # propeller: a slow soft pulse in the hull
        for a, b, l in (("S15", "S16", 0), ("S16", "S18", -1), ("S18", "S19", -5)):
            t = c(a) + .1
            while t < c(b) - .15:
                B.add(shape(nz(r, .34, lambda tt, f: bump(f, 105, .5), 1024), [(0, 0), (.12, 1), (.34, 0)]), t, -25 + l, 0)
                t += .40
        for a, b in (("S16", "S19"),):  # stray bubbles and small far clicks
            t = c(a) + .4
            while t < c(b) - .4:
                B.add(bubble(r, r.uniform(300, 900), .05, .5), t, r.uniform(-38, -31), r.uniform(-.9, .9), "deep", -2)
                t += r.exponential(.22)
        bed("S19", "S22", air(330, 1.5), -32, mod=(.2, .8))
        bed("S22", "S23", air(380, 1.4), -31, mod=(.25, 2))
        fly = lambda a: (lambda t, f: .7 * bump(f, 150, .9) + bump(f, 480, 1.0) + a * bump(f, 1500, .9))
        bed("S23", "S24", fly(.25), -25, mod=(.25, 1.6))
        bed("S24", "S25", fly(.3), -26, mod=(.3, 2.2))
        L = c("cloud_burst") - c("S25")
        bed("S25", "S26", lambda t, f: np.where(t < L + .06, 1.2 * bump(f, 170, .8), .4 * bump(f, 140, .9) + .6 * bump(f, 520, 1.2) + .16 * bump(f, 2000, .9)), -30, mod=(.2, .8))
        bed("S26", "S27", fly(.12), -29, mod=(.25, 1))
        bed("S27", "S28", air(360, 1.5), -32, mod=(.2, .7))
        room = lambda t, f: 1.0 * bump(f, 110, .9) + .35 * bump(f, 350, 1.0) + .06 * bump(f, 1200, 1.1)
        c.S["END"] = {"start": c.total}
        bed("S28", "END", room, -39, .05, .05, mod=(.1, .5))
        t0 = c("S28")
        # embers, clock on the mantel
        t = t0 + .1
        while t < c.total - .8:
            f = r.uniform(500, 1700)
            B.add(lp(grains(r, .012, 220, f, f * 2.2, (.0008, .003)) + 0, 3800, 1) if r.random() < .6 else lp(knock(r, r.uniform(300, 560), .02, .8, 2400), 3000), t, r.uniform(-43, -31), -.5 + r.normal(0, .1), "room", -10)
            t += r.exponential(.13)
        B.add(shape(nz(r, c.total - t0, lambda tt, f: bump(f, 260, .8) + .15 * bump(f, 1100, .9)) * np.clip(1 + .7 * slow_noise(N(c.total - t0), 7, r), 0, 3), [(0, 0), (.1, 1), (c.total - t0 - 1.5, .8), (c.total - t0, 0)]), t0, -31, -.5)
        i, t = 0, t0 + .35
        while t < c.total - .6:
            B.add(tick(r, 1500 if i % 2 else 1250, .3), t, -32 - (3 if t > c("S31") else 0), .55, "room", -6)
            t += .5
            i += 1


# ------------------------------------------------------------------ the crash and what comes of it
def groan(r, dur, f0, f1, rough=1.0):
    """bending iron: a slipping tone through a few plate modes"""
    n = N(dur)
    q = np.linspace(f0, f1, n) * 2 ** ((70 * slow_noise(n, 7, r) + 25 * slow_noise(n, 31, r)) * rough / 1200)
    x = np.tanh(2.4 * np.sin(TAU * np.cumsum(q) / SR)) * np.clip(.5 + .8 * slow_noise(n, 19, r), 0, 2)
    x = reson(x, f0 * 2.6, 6) + .7 * reson(x, f0 * 4.3, 7) + .5 * reson(x, f0 * 7.1, 8)
    return shape(x, [(0, 0), (.12 * dur, 1), (.7 * dur, .8), (dur, 0)])


def smash(B, r, t, lev, p=0.0, metal=1.0, size=1.0, kw=None, muff=None):
    """weight, snow and iron arriving together"""
    kw = kw or dict(room="peaks", wet=-7)
    f = (lambda x: lp(x, muff)) if muff else (lambda x: x)
    B.add(f(knock(r, 46 / size ** .3, .42 * size ** .5, .9, 340)), t, lev, p * .3, **kw)
    B.add(f(nz(r, 1.3 * size ** .5, lambda tt, ff: (1 - np.exp(-tt / .003)) * np.exp(-tt / (.19 * size)) * (1.3 * bump(ff, 105, .9) + .7 * bump(ff, 420, 1.1) + .28 * bump(ff, 2400, 1.1)), 1024)), t, lev - 2, p, **kw)
    for i in range(int(7 * metal)):
        B.add(f(clank(r, r.uniform(85, 260) if i < 3 else r.uniform(300, 1150), r.uniform(.25, 1.1), .8, 9)), t + abs(r.normal(0, .035)) + (.02 * i if i > 3 else 0), lev - r.uniform(4, 11), float(np.clip(p + r.normal(0, .35), -.9, .9)), **kw)


def glass(B, r, t, lev, p=0.0, kw=None):
    B.add(nz(r, .35, lambda tt, f: (1 - np.exp(-tt / .001)) * np.exp(-tt / .05) * (bump(f, 3600, .9) + .5 * bump(f, 7000, .8)), 256), t, lev, p, **(kw or {}))
    B.add(lp(grains(r, .9, 150, 2200, 7800, (.002, .012), lambda u: (1 - u) ** 1.6, .06), 9000), t + .01, lev - 6, p, p2=p * .4, **(kw or {}))


def knocks(which, f0, f1, k=1.0):
    """when the simulated carriages really hit the slope: sudden changes of velocity -> (sim frame, strength 0..1, x)"""
    q = np.load(os.path.join(cu.ROOT, "09_cameras", "crash.npz"))[which]
    p = np.asarray(q)[:, :3, 3]
    a = np.linalg.norm(np.diff(p, 2, axis=0), axis=1)
    o, last = [], -9
    for i in np.argsort(-a[max(0, f0 - 1):f1]) + max(0, f0 - 1):
        if all(abs(i - x[0]) > 5 for x in o) and len(o) < 7:
            o.append((int(i) + 1, float(a[i]), float(p[i, 0])))
    m = max([x[1] for x in o] + [1e-6])
    return [(i, (s / m) ** .6 * k, x) for i, s, x in o]


def act_X(B, c, D):
    r = B.r
    P = dict(room="peaks", wet=-7)
    C = dict(room="cab", wet=-10)
    U = dict(room="sub", wet=-7)
    W = dict(room="deep", wet=-3)
    fr = lambda sh, f: c(sh) + (f - 1) / 24
    hit_sim = int(np.load(os.path.join(cu.ROOT, "09_cameras", "crash.npz"))["hit"])
    # C1 the slope arrives
    t = c("crash_hit")
    B.add(swish(r, .9, 90, 420, 1.3, .8, 1.0), t - .75, -13, .1, **P)
    smash(B, r, t, -4.5, 0, 1.4, 1.5)
    x = whistle(r, .7, [65, 69, 72])
    B.add(x * np.linspace(1, .3, len(x)), t - .35, -17, .0, "peaks", -2)
    B.add(groan(r, 1.1, 118, 84), t + .12, -13, -.2, p2=.3, **P)
    B.add(lp(grains(r, .9, 260, 1600, 5600, (.0006, .003), lambda u: (1 - u) ** .8), 6000), t + .05, -20, .2, p2=-.3)
    # C2 inside
    t = c("cab_hit")
    smash(B, r, t, -7, .1, 1.0, 1.0, C, 2600)
    glass(B, r, t + .02, -10, .4, C)
    B.add(breath(r, .3, True), t + .06, -20, -.2, **C)
    B.add(swish(r, 1.3, 500, 1100, 1.2, .2, .9), t, -14, .6, p2=-.4, **C)
    for i in range(26):
        B.add(knock(r, r.uniform(260, 760), .05, .7, 2300), t + .12 + r.gamma(2, .22), r.uniform(-27, -17), r.uniform(-.7, .7), **C)
    B.add(groan(r, 1.3, 150, 96), t + .1, -16, 0, **C)
    for i in range(5):
        B.add(clank(r, r.uniform(500, 1400), .25, .5), t + .25 + .2 * i, -23, r.uniform(-.6, .6), **C)
    t = c("present_catch")
    B.add(swish(r, .5, 500, 900, .6, .8), t - .5, -25, .3, p2=-.2, **C)
    B.add(paper(r, .25), t, -16, -.2, **C)
    B.add(cloth(r, .3), t + .02, -20, -.2, **C)
    # C3, C4 every blow where the simulated carriages really touch the slope
    for sh, f0, lev in (("C3", hit_sim - 5, -8), ("C4", hit_sim + 38, -6)):
        n = int(c.dur(sh) * 24)
        for k, q, e in (("LOCO", 1.0, 0), ("CARRIAGE_END", .8, 2), ("TENDER", .7, 1)):
            for i, s, x in knocks(k, f0, f0 + n):
                tt = c(sh) + (i - f0) / 24
                if tt < c(sh + "+") - .03:
                    smash(B, r, tt, lev - 14 * (1 - s) - 3 * (1 - q), float(np.clip(x / 40 - .2, -.7, .7)), .7 * q + .2, .9)
        B.add(groan(r, min(1.5, c.dur(sh) * .8), 104, 70), c(sh) + .15, -15, .2, p2=-.2, **P)
        B.add(lp(grains(r, c.dur(sh), 220, 1400, 5200, (.0006, .003), lambda u: .4 + .6 * np.sin(np.pi * u)), 5600), c(sh), -23, -.2, p2=.3)
        x = nz(r, c.dur(sh), lambda tt, f: (.6 + .4 * np.sin(np.pi * tt / c.dur(sh))) * (1.2 * bump(f, 140, .9) + .8 * bump(f, 620, 1.1) + .3 * bump(f, 2200, 1.1)), 2048)
        B.add(x * np.clip(1 + .5 * slow_noise(len(x), 9, r), 0, 2.2), c(sh), -12, 0, **P)
    B.add(whistle(r, 1.0, [65, 68, 71]), c("C4") + .1, -20, .0, "peaks", -4)
    # C5 the sheet gives way twice
    for t, l, s in ((c("ice_hit_1"), -6.5, 1.0), (c("ice_hit_2"), -3.0, 1.8)):
        smash(B, r, t, l - 1, 0, 1.0, s)
        B.add(crack_ice(r, 1.0, 1.4), t - .02, l - 1, -.2, "peaks", -3)
        B.add(crack_ice(r, .8, 1.0), t + .08, l - 5, .5, "peaks", -1)
        B.add(water(r, 1.6 + .5 * s, [(0, 0), (.05, 1), (.5, .7), (1.6 + .5 * s, 0)], 520, 1.6, .9), t + .02, l - 2, 0, **P)
        B.add(swish(r, 1.2, 300, 1500, 1.3, .25, 1.0), t, l - 7, -.3, p2=.4, **P)
        for i in range(9):  # cracks racing outward, shards falling back
            B.add(crack_ice(r, .5, .35, False), t + .05 + .055 * i, l - 10 - i, (-1) ** i * min(.9, .15 * i), **P)
        for i in range(16):
            B.add(knock(r, r.uniform(300, 1100), .05, .6, 2600), t + .5 + r.uniform(0, .8), r.uniform(-28, -19), r.uniform(-.8, .8), **P)
    # C6 the world goes under
    t = c("C6")
    B.add(lp(nz(r, 2.2, lambda tt, f: (1 - np.exp(-tt / .004)) * np.exp(-tt / .5) * (1.5 * bump(f, 58, .7) + bump(f, 170, .9)), 2048), 420), t, -5, 0, "deep", -5)
    x = np.sin(TAU * np.cumsum(np.geomspace(74, 34, N(1.8))) / SR)
    B.add(shape(x, [(0, 0), (.03, 1), (.6, .6), (1.8, 0)]), t + .22, -9, 0)
    B.add(bubbles(r, 2.5, 190, 160, 1300, lambda u: np.exp(-1.1 * u)), t, -12, 0, **W)
    B.add(bubbles(r, 2.4, 90, 420, 2200, lambda u: .3 + .7 * np.exp(-1.5 * u)), t + .05, -18, -.5, p2=.4, **W)
    B.add(swish(r, 2.3, 520, 110, 1.1, .1, 1.0), t, -13, 0, **W)
    for i, (a, f0, f1, l) in enumerate(((.35, 92, 60, -15), (1.15, 70, 82, -17), (1.75, 120, 74, -19))):
        B.add(lp(groan(r, .9, f0, f1), 1300), t + a, l, (-.4, .3, 0)[i], "deep", 0)
    # C7 water in the cab, the big lever
    t, L = c("C7"), c.dur("C7")
    B.add(shape(nz(r, L, lambda tt, f: .5 * bump(f, 420, .9) + bump(f, 1500, 1.1) + .5 * bump(f, 4200, .9)), [(0, 1), (L * .5, .9), (L, .6)]), t, -15, .4, **C)
    B.add(shape(nz(r, L, lambda tt, f: .5 * bump(f, 360, .9) + bump(f, 1200, 1.1) + .4 * bump(f, 3600, .9)), [(0, .8), (L * .6, 1), (L, .6)]), t, -16, -.5, **C)
    B.add(bubbles(r, L, 60, 220, 900), t, -21, 0, **C)
    B.add(steam(r, 1.0, [(0, 0), (.1, 1), (1.0, 0)], 2600), t + .1, -19, 0, **C)
    k = c("lever_lock")
    B.add(groan(r, .75, 170, 250, .6), k - .95, -20, .1, **C)
    B.add(swish(r, .35, 240, 700, .8, .85), k - .33, -18, .2, p2=-.2, **C)
    B.add(clank(r, 142, 1.2, .9, 10), k, -5.5, -.05, "sub", -5)
    B.add(knock(r, 62, .3, .9, 420), k, -5, 0, **C)
    B.add(clank(r, 720, .3, .6), k + .015, -14, -.1, **C)
    for i in range(8):  # wheels under the floor take over
        B.add(clank(r, 300 + 26 * i, .12, .6, 6), k + .12 + .075 * i, -20 + .8 * i, -.3 + .08 * i, **C)
    # C8 plate by plate, nose to tail: the same wave the picture uses
    t = c("C8")
    wv = lambda u: 13 + 45 * u
    for i in range(96):
        u = (i + r.uniform(0, 1)) / 96
        f = wv(u) + 18 + r.normal(0, 2.0)
        big = i % 8 == 0
        x = clank(r, r.uniform(120, 190) if big else r.uniform(260, 900), .7 if big else r.uniform(.10, .3), .8, 9 if big else 6)
        B.add(lp(x, 5200), fr("C8", f), (-11 if big else r.uniform(-24, -17)) + 2 * u, .75 - 1.4 * u, "deep", -7)
    for i in range(130):  # ratchets
        u = i / 130
        B.add(tick(r, 1500 + 500 * (i % 3), .4), fr("C8", wv(u) + 6), -31, .75 - 1.4 * u, "deep", -6)
    for j in range(5):
        B.add(lp(groan(r, .7, 80 + 22 * j, 110 + 30 * j, .5), 1500), fr("C8", wv(j / 4.5) + 2), -21, .6 - .28 * j, "deep", -2)
    B.add(bubbles(r, 3.4, 110, 260, 1900, lambda u: np.sin(np.pi * np.clip(u * 1.1, 0, 1)) ** .7), t + .5, -17, .5, p2=-.5, **W)
    n = N(2.2)
    w = np.sin(TAU * np.cumsum(np.geomspace(58, 172, n)) / SR) + .5 * np.sin(TAU * np.cumsum(np.geomspace(116, 344, n)) / SR)
    B.add(shape(w, [(0, 0), (1.9, 1), (2.2, 0)]), c("lights_on") - 2.0, -20, 0, "deep", -6)
    for f in (70, 72, 75, 77, 80):
        B.add(clank(r, 1100, .06, .5, 5), fr("C8", f), -20, .1, "deep", -4)
    k = c("lights_on")
    B.add(clank(r, 98, 1.6, .9, 11), k - .02, -6.5, 0, "deep", -3)
    B.add(modal([293.7, 587.3, 880, 1174.7, 1760], [1, .7, .5, .35, .2], [2.4, 1.9, 1.5, 1.2, .8], 2.6, r, .01), k, -19, 0, "deep", 0)
    B.add(clank(r, 210, .5, .7), fr("C8", 84), -13, .5, "deep", -4)
    B.add(clank(r, 230, .5, .7), fr("C8", 88), -12, .5, "deep", -4)
    tt, g = fr("C8", 78), .30
    while tt < c("C8+") - .05:  # the screw finds its rhythm
        B.add(shape(nz(r, .30, lambda q, f: bump(f, 105, .5) + .15 * bump(f, 600, .8), 1024), [(0, 0), (.09, 1), (.30, 0)]), tt, -15, -.5, "deep", -8)
        tt += g
        g = max(.13, g * .90)
    B.add(swish(r, 1.6, 140, 480, 1.0, .75, .6), c("C8+") - 1.55, -19, -.3, p2=.5, **W)
    # C9 dry boards at last
    t, L = c("C9"), c.dur("C9")
    B.add(shape(nz(r, L, lambda q, f: bump(f, 1700, 1.0) + .5 * bump(f, 600, .9)), [(0, 1), (L * .4, .45), (L, .15)]), t, -25, .05, **U)
    q = t + .1
    while q < t + L + .8:
        B.add(bubble(r, r.uniform(700, 1700), .03, .8), q, r.uniform(-32, -24), r.uniform(-.3, .3), "sub", -5)
        q += r.exponential(.10 + .1 * (q - t))
    B.add(breath(r, .45, False), t + .25, -26, -.3, **U)
    B.add(breath(r, .35, True), t + .72, -28, -.3, **U)
    k = c("handover")
    B.add(paper(r, .3), k, -19, .05, **U)
    B.add(cloth(r, .4), k - .1, -25, .05, **U)
    B.add(cloth(r, .5), k + .45, -26, .2, **U)
    B.add(step_wood(r, .5, .8), t + .1, -24, -.3, **U)
    B.add(step_wood(r, .6, 1.0), k + .75, -23, .3, **U)
    ping(B, r, t + 1.7, -30, U)


def render(name, c):
    B = Bus(c, name)
    D = c.c["derived"]
    if name.startswith("amb"):
        beds(B, c, int(name[-1]))
    else:
        {"I": act_I, "II": act_II, "III": act_III, "X": act_X, "IV": act_IV, "V": act_V}[name[3:]](B, c, D)
    return B.out()
