"""The score. One theme (8 bars): sol | do. re mi sol | la - sol mi | #fa. mi re do | re - - sol, | do. re mi sol | do' - ti la sol | la. fa mi re | do.
The raised fourth in bar 3 is the adventure, the natural fourth in bar 7 is home. Bars 1-4 open the film, bars 5-8 only finish on the last image.
Music is written in segments that hang between picture anchors (shot starts or events). The number of beats is fixed by the writing, the tempo follows from the
picture; if that tempo would leave 78-128 % of the written one, a segment repeats its `grow` bars or drops its `shrink` bars."""
import re
from dsp import rng, np
from instr import Note

NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(s):
    m = re.match(r"([A-G])([#b]?)(\d)", s)
    return NAMES[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * (int(m[3]) + 1)


SEGS = []


def seg(name, a, b, beats, bpm, rit=0.0, grow=None, shrink=None, meter=4):
    def d(fn):
        SEGS.append(dict(name=name, a=a, b=b, beats=beats, bpm=bpm, rit=rit, grow=grow, shrink=shrink, meter=meter, fn=fn))
        return fn
    return d


TOK = re.compile(r"(\[[^\]]+\]|[A-Gr][#b]?\d?)(?::(\d+(?:\.\d+)?|\.\d+))?([.>]*)")


class Part:
    """collects notes in segment beats"""

    def __init__(self):
        self.n = []

    def __call__(self, inst, beat, text, v=.5, art="sus", dyn=None, vow=None, oct=0, tag="", d=1.0, gl=None):
        prev, pend = None, -1
        for m in TOK.finditer(text.replace("|", " ")):
            head, ln, mod = m[1], float(m[2] or d), m[3] or ""
            if head[0] == "r":
                beat += ln
                prev = None
                continue
            ps = [midi(x) + 12 * oct for x in head.strip("[]").split()]
            a = art
            if "." in mod:
                a = "spic" if inst in ("vn1", "vn2", "va", "vc", "cb") else "stac"
            vv = v + (.13 if ">" in mod else 0)
            for i, p in enumerate(ps):
                pv = prev[i] if prev and len(prev) == len(ps) and a == "sus" and abs(pend - beat) < .01 and prev[i] != p else None
                self.n.append(dict(inst=inst, b=beat, d=ln, m=p, v=vv, art=a, dyn=dyn, prev=pv, vow=vow, tag=tag, gl=gl))
            prev, pend = ps, beat + ln
            beat += ln

    def hit(self, inst, beats, v=.5, m=60, d=.5, art="hit"):
        for i, b in enumerate(np.atleast_1d(beats)):
            self.n.append(dict(inst=inst, b=float(b), d=d, m=m, v=v if np.isscalar(v) else v[i % len(v)], art=art, dyn=None, prev=None, vow=None, tag="", gl=None))

    def roll(self, m, a, b, v0, v1, per=4.6):
        k = max(2, int((b - a) * per))
        for i in range(k):
            u = i / k
            self.hit("tim", a + (b - a) * u, v0 + (v1 - v0) * u ** 1.4, m)

    def gliss(self, inst, a, b, notes, v0=.3, v1=.5):
        ns = notes.split()
        for i, s in enumerate(ns):
            u = i / max(1, len(ns) - 1)
            self(inst, a + (b - a) * u ** .85, f"{s}:.5", v0 + (v1 - v0) * u, art="hit" if inst in ("hp", "ce", "gl", "pn") else "sus")


def rep(s, k):
    return " ".join([s] * k)


# ================================================================== I. WORKSHOP, D major
@seg("theme_1", "S01", "S03", 16, 148, grow=(0, 4), shrink=(12, 16))
def _(P):
    mel = "D5:1.5 E5:.5 F#5 A5 | B5:2 A5 F#5 | G#5:1.5 F#5:.5 E5 D5 | E5:3 A4"
    P("fl", 0, mel, .74, tag="mel")
    P("vn1", 0, mel.replace("E5:3", "E5:1"), .72, "pizz", tag="mel")
    P("gl", 0, "D6:1.5 E6:.5 F#6 A6 | B6:2 A6 F#6 | G#6:1.5 F#6:.5 E6 D6 | E6:3 A5", .46, tag="mel")
    P("ce", 0, "D5:1.5 E5:.5 F#5 A5 | B5:2 A5 F#5 | G#5:1.5 F#5:.5 E5 D5 | E5:3 A4", .4, tag="mel")
    P("cl", 0, "F#4:1.5 A4:.5 D5 F#5 | G5:2 F#5 D5 | E5:1.5 D5:.5 B4 G#4 | C#5:2.5", .5)
    P("hn", 4, "D4:2 B3:2 | E4:2 D4:2 | D4:2 C#4:2", .36, dyn=[(4, .8), (12, 1.1), (16, .7)])
    P("vn2", 0, "r:.5 " + " r:.5 ".join(["[F#4 A4]:.5."] * 4 + ["[G4 B4]:.5."] * 4 + ["[G#4 B4]:.5."] * 4 + ["[A4 D5]:.5."] * 2), .42)
    P("va", 0, "D4:.5 F#4:.5 A3:.5 F#4:.5 D4:.5 F#4:.5 A3:.5 F#4:.5 | D4:.5 G4:.5 B3:.5 G4:.5 D4:.5 G4:.5 B3:.5 D4:.5 | E4:.5 D4:.5 B3:.5 D4:.5 E4:.5 D4:.5 B3:.5 G#3:.5", .36, "spic")
    P("vc", 0, "D3:2 A2:2 | G2:2 D3:2 | G#2:2 E3:2 | A2:1 r:1 A2 C#3", .56, "pizz")
    P("cb", 0, "D2:2 A1:2 | G1:2 D2:2 | G#1:2 B1:2 | A1:2 A1:2", .5, "pizz")
    P("bn", 0, "D3:.5. r:1.5 A2:.5. r:1.5 | G2:.5. r:1.5 D3:.5. r:1.5 | G#2:.5. r:1.5 B2:.5. r:.5 G#2:.5. r:.5 | A2:.5. r:1.5", .42, "stac")
    P.gliss("hp", 0, .45, "D3 A3 D4 F#4 A4 D5 F#5", .35, .5)
    P("hp", 12, "A2:.25 E3:.25 A3:.25 D4:.25 E4:.25 A4:3", .4, "hit")
    P.hit("wbh", np.arange(0, 10), .34)
    P.hit("wbl", np.arange(0, 10) + .5, [.22, .28])
    P.hit("sb", np.arange(0, 12), [.42, .32, .48, .32])
    P.hit("tri", [0, 8, 12], .3)


@seg("present", "S03", "S04", 3, 120)
def _(P):
    P("ce", 0, "A4:.5 D5:.75 E5:.25 F5:1.5", .5, tag="mel")
    P("ce", 0, "A5:.5 D6:.75 E6:.25 F6:1.5", .3, tag="mel")
    dy = [(0, .3), (1.6, 1), (3, .7)]
    P("vn1", 0, "D6:3", .30, dyn=dy)
    P("vn2", 0, "A5:3", .30, dyn=dy)
    P("va", 0, "[F4 A4]:3", .30, dyn=dy)
    P("vc", 0, "[Bb2 F3]:3", .36, dyn=dy)
    P("hp", 0, "Bb2:.2 F3:.2 A3:.2 D4:2.4", .36, "hit")


@seg("decide", "S04", "S05", 4, 120)
def _(P):
    P("bn", 0, "A2:.5. Bb2:.5.", .52, "stac")
    P("vc", 0, "A2:.5 Bb2:.5", .5, "pizz")
    P("cl", .25, "E4:.25. G4:.25.", .42, "stac")
    dy = [(1, .35), (2.5, 1.0)]
    P("vn1", 1, "Bb5:1.5", .62, "trem", dy)
    P("vn2", 1, "[C#5 G5]:1.5", .60, "trem", dy)
    P("va", 1, "E4:1.5", .6, "trem", dy)
    P("vc", 1, "A2:1.5", .55, "trem", dy)
    P("hn", 1.5, "[C#4 G4]:1", .5, dyn=[(1.5, .4), (2.5, 1)])
    P.roll(45, 1.2, 2.5, .2, .5)
    run = "A4:.25. B4:.25. C#5:.25. D5:.25. E5:.25. F#5:.25."
    P("vn1", 2.5, run, .72)
    P("vn2", 2.5, "A4:.25. A4:.25. C#5:.25. C#5:.25. E5:.25. E5:.25.", .6)
    P("fl", 2.5, "A5:.25 B5:.25 C#6:.25 D6:.25 E6:.25 F#6:.25", .6)
    P("va", 2.5, rep("E4:.25.", 6), .55)
    P("vc", 2.5, "A2:.5.> A2:.5. C#3:.5.", .6)
    P("cb", 2.5, "A1:.5 r:.5 C#2:.5", .55, "pizz")
    P.hit("sb", [2.5, 3, 3.5], [.4, .4, .5])


@seg("chase_1", "S05", "S06", 8, 158, grow=(0, 4), shrink=(4, 8))
def _(P):
    P("vn1", 0, "D5:1.5 E5:.5 F#5 A5 | D6:2 C#6:.5 B5:.5 A5", .80, "marc", tag="mel")
    P("fl", 0, "D6:1.5 E6:.5 F#6 A6 | D7:2 C#7:.5 B6:.5 A6", .55, tag="mel")
    P("hn", 0, "D4:1.5 E4:.5 F#4 A4 | D5:2 C#5:.5 B4:.5 A4", .66, "marc", tag="mel")
    P("vn2", 0, rep("B4:.25.> B4:.25. B4:.25. B4:.25.", 2) + rep(" D5:.25.> D5:.25. D5:.25. D5:.25.", 2) + rep(" B4:.25.> B4:.25. B4:.25. B4:.25.", 2) + rep(" A4:.25.> A4:.25. A4:.25. A4:.25.", 2), .5)
    P("va", 0, rep("F#4:.5. F#4:.25. F#4:.25.", 4) + rep(" G4:.5. G4:.25. G4:.25.", 2) + rep(" F#4:.5. F#4:.25. F#4:.25.", 2), .5)
    P("vc", 0, "B2:.5.> B2:.5. F#3:.5. B2:.5. A2:.5.> A2:.5. F#3:.5. A2:.5. | G2:.5.> G2:.5. D3:.5. G2:.5. F#2:.5.> F#2:.5. D3:.5. F#2:.5.", .62)
    P("cb", 0, "B1 r B1 A1 | G1 r F#1 F#1", .58, "pizz")
    P("bn", 0, "B2:.5. B2:.5. F#3:.5. B2:.5. A2:.5. A2:.5. F#3:.5. A2:.5. | G2:.5. G2:.5. D3:.5. G2:.5. F#2:.5. F#2:.5. D3:.5. F#2:.5.", .42)
    P.hit("tim", [0, 2, 4, 6], .5, 38)
    P.hit("wbh", np.arange(0, 8), .36)
    P.hit("wbl", np.concatenate([np.arange(8) + .5, np.arange(8) + .75]), .26)
    P.hit("sb", np.arange(0, 8, .5), [.44, .28])


@seg("chase_2", "S06", "leap", 6, 153, grow=(0, 4), shrink=(2, 4))
def _(P):
    P("vn1", 0, "B5:1.5 G5:.5 F#5 E5 | F#5:.5 G5:.5 A5:.5 B5:.5", .84, "marc", tag="mel")
    P("fl", 4, "F#6:.5 G6:.5 A6:.5 B6:.5", .6)
    P("hn", 0, "B4:1.5 G4:.5 F#4 E4 | [D4 A4]:1 [E4 B4]:1", .70, "marc", tag="mel")
    P("vn2", 0, rep("G4:.25.> G4:.25. B4:.25. B4:.25.", 2) + rep(" G4:.25.> G4:.25. C#5:.25. C#5:.25.", 2) + " D5:.25.> D5:.25. D5:.25. D5:.25. E5:.25.> E5:.25. E5:.25. E5:.25.", .55)
    P("va", 0, rep("E4:.5. E4:.25. E4:.25.", 2) + rep(" E4:.5. E4:.25. E4:.25.", 2) + " B3:.5. B3:.25. B3:.25. C#4:.5. C#4:.25. C#4:.25.", .54)
    P("vc", 0, "E2:.5.> E2:.5. B2:.5. E2:.5. A2:.5.> A2:.5. E3:.5. A2:.5. G2:.5.> G2:.5. A2:.5.> A2:.5.", .66)
    P("cb", 0, "E2 E2 A1 A1 G1 A1", .6, "pizz")
    P("tb", 2, "[A2 E3]:2 [G2 D3]:1 [A2 E3]:1", .52, dyn=[(2, .6), (6, 1)])
    P.hit("tim", [0, 1], .5, 40)
    P.roll(45, 2, 6, .3, .62)
    P.hit("sb", np.arange(0, 6, .5), [.46, .3])
    P("cym", 3, "C4:3", .5, "swell")


@seg("in_the_air", "leap", "rail_grab", 2, 160)
def _(P):
    P("vn1", 0, "C#6:2", .5, "trem", [(0, .5), (2, .9)])
    P("vn2", 0, "[E5 G5]:2", .45, "trem", [(0, .5), (2, .9)])
    P.gliss("hp", 0, 1.8, "A3 C#4 E4 G4 A4 C#5 E5 G5 A5 C#6 E6", .3, .5)


@seg("aboard", "rail_grab", "tunnel_exit", 2, 110)
def _(P):
    P("vn1", 0, "[F#5 D6]:.6", .85, "marc")
    P("vn2", 0, "[A4 D5]:.6", .8, "marc")
    P("va", 0, "[F#4 A4]:.6", .8, "marc")
    P("vc", 0, "D3:.6", .85, "marc")
    P("cb", 0, "D2:.6", .8, "marc")
    P("hn", 0, "[F#4 A4 D5]:.5", .8, "marc")
    P("tb", 0, "[D3 A3]:.5", .7, "marc")
    P.hit("tim", [0], .75, 38)
    P("gl", 0, "D6:1", .5)
    dy = [(.8, .3), (2, 1.05)]
    P("vc", .8, "C3:1.2", .7, "trem", dy)
    P("cb", .8, "C2:1.2", .7, dyn=dy)
    P("va", .8, "[Bb3 E4]:1.2", .66, "trem", dy)
    P("vn2", .8, "[G4 C5]:1.2", .66, "trem", dy)
    P("hn", 1.0, "C4:.5> C4:.5>", .72, "marc")
    P.roll(48, .8, 2, .25, .65)
    P("cym", .4, "C4:1.6", .55, "swell")


# ================================================================== II. MOUNTAINS, F major
@seg("mountains", "tunnel_exit", "S10", 12, 132, grow=(4, 8), shrink=(8, 12))
def _(P):
    P("hn", 0, "F4:1.5 G4:.5 A4 C5 | D5:2 C5 A4 | B4:1.5 A4:.5 G4 F4", .92, "marc", tag="mel")
    P("vn1", 0, "F5:1.5 G5:.5 A5 C6 | D6:2 C6 A5 | B5:1.5 A5:.5 G5 F5", .86, tag="mel")
    P("vn2", 0, "A4:1.5 C5:.5 C5 F5 | F5:2 F5 D5 | D5:1.5 D5:.5 B4 B4", .74)
    P("fl", 0, "F6:1.5 G6:.5 A6 C7 | D7:2 C7 A6 | B6:1.5 A6:.5 G6 F6", .5)
    o = "{0}:.25.> {1}:.25. {1}:.25. {1}:.25."
    P("va", 0, rep(o.format("F4", "C4"), 4) + " " + rep(o.format("F4", "D4"), 4) + " " + rep(o.format("F4", "D4"), 4), .58)
    P("vc", 0, "F2:.5.> C3:.5. F3:.5. C3:.5. A2:.5.> C3:.5. F3:.5. C3:.5. | Bb2:.5.> F3:.5. Bb3:.5. F3:.5. Bb2:.5.> F3:.5. D3:.5. F3:.5. | B2:.5.> F3:.5. G3:.5. F3:.5. B2:.5.> D3:.5. G3:.5. D3:.5.", .66)
    P("cb", 0, "F1:4 | Bb1:4 | B1:4", .74)
    P("tb", 0, "[F3 A3 C4]:4 | [F3 Bb3 D4]:4 | [F3 G3 D4]:4", .58, dyn=[(0, 1), (8, .95), (12, .6)])
    P("tu", 0, "F2:4 | Bb1:4 | B1:4", .55, dyn=[(0, 1), (12, .6)])
    P.hit("tim", [0, 1.5, 2, 3.5], [.8, .4, .6, .4], 41)
    P.hit("tim", [4, 5.5, 6, 7, 7.5], [.66, .4, .5, .45, .5], 46)
    P.hit("tim", [8, 10], [.6, .45], 43)
    P("cym", 0, "C4:1", .72, "crash")
    P.hit("sb", np.arange(0, 12, .5), [.46, .26, .34, .26])
    P.hit("br", np.arange(0, 12, .25), [.40, .2, .28, .2])
    P.gliss("hp", 3, 4, "F4 G4 A4 C5 D5 F5 G5 A5 C6", .3, .5)
    P.hit("tri", [4, 8], .35)


@seg("tiptoe_cab", "S10", "snow_plop", 6, 134, grow=(0, 4), shrink=(0, 2))
def _(P):
    P("bn", 0, "C3:.5. r:.5 G2:.5. r:.5 Bb2:.5. A2:.5. G2:.5. r:.5", .60, "stac", tag="mel")
    P("cb", 0, "C2 r:1 C2 r:1", .5, "pizz")
    P("vc", 0, "C3 r:1 C3 r:1", .46, "pizz")
    P("va", 0, "r:.5 [E4 Bb4]:.5 r:.5 [E4 Bb4]:.5 r:.5 [E4 Bb4]:.5 r:.5 [E4 Bb4]:.5", .42, "pizz")
    P("cl", 4, "E4:.5 G4:.5 C5:.9", .48, tag="mel")
    P("va", 4, "[G3 Bb3]:2", .28, dyn=[(4, .5), (6, .9)])
    P("vn2", 4, "E4:2", .28, dyn=[(4, .5), (6, .9)])
    P.hit("wbh", [0, 2], .22)
    P.hit("wbl", [1, 3], .2)


@seg("moustache", "snow_plop", "S11", 3, 132)
def _(P):
    P("cb", 0, "C2:1", .5, "pizz")
    P("vc", 0, "[C3 G3]:1", .5, "pizz")
    P("xy", .5, "G4:.25 E4:.25", .3)
    dy = [(1, .35), (2.6, 1), (3, .8)]
    P("vn1", 1, "A4:.5 C5:.5 F5:1", .5, dyn=dy, tag="mel")
    P("vn2", 1, "[C4 A4]:2", .44, dyn=dy)
    P("va", 1, "[F3 C4]:2", .44, dyn=dy)
    P("vc", 1, "F2:2", .46, dyn=dy)
    P("hn", 1, "[A3 C4]:2", .36, dyn=dy)
    P("ce", 1, "A5:.5 C6:.5 F6:1", .34)


@seg("silence_before", "S11", "avalanche_crack", 1, 200)
def _(P):
    P("vn1", 0, "[A5 Bb5]:1", .4, "trem", [(0, .4), (1, .9)])
    P("vn2", 0, "E5:1", .4, "trem", [(0, .4), (1, .9)])


@seg("avalanche", "avalanche_crack", "S12", 6, 164, grow=(0, 3), shrink=(0, 3), meter=3)
def _(P):
    P("tb", 0, "D3:1.5 E3:.5 F3:1 | Db4:2 Bb3:1", .92, "marc", tag="mel")
    P("tb", 0, "D3:3 | Bb2:3", .8, "marc")
    P("tu", 0, "D2:3 | Bb1:3", .8, "marc")
    P("hn", 0, "[F4 A4]:1 r:.5 [F4 A4]:.5 [F4 A4]:1 | [F4 Bb4 Db5]:2 [F4 Bb4 D5]:1", .82, "marc")
    dy = [(0, .8), (6, 1.1)]
    P("vn1", 0, "A5 Bb5 B5 | C6 Db6 D6", .78, "trem", dy)
    P("vn2", 0, "[D5 F5]:3 | [Db5 F5]:2 [D5 F5]:1", .74, "trem", dy)
    P("va", 0, "[F4 A4]:3 | [F4 Bb4]:3", .72, "trem", dy)
    P("vc", 0, rep("D2:.5.> D2:.5. A2:.5.", 2) + " " + rep("Bb2:.5.> Bb2:.5. F2:.5.", 2), .74)
    P("cb", 0, "D2:3 Bb1:3", .8, "trem")
    P.hit("bd", [0, 3], [.85, .75])
    P.hit("tim", np.arange(0, 6, .5), [.7, .4, .45, .6, .4, .45], 38)
    P("cym", 0, "C4:1", .5, "crash")
    P("cym", 3.2, "C4:2.8", .6, "swell")


@seg("brake", "S12", "crash_hit", 4, 126)
def _(P):
    gl = [(0, 0), (.15, 0), (1.15, -3)]
    dy = [(0, 1.0), (2.2, .45), (4, 1.15)]
    P("vn1", 0, "[E5 Bb5]:3.9", .72, "trem", dy, gl=gl)
    P("vn2", 0, "[G4 C#5]:3.9", .7, "trem", dy, gl=gl)
    P("va", 0, "E4:3.9", .66, "trem", dy)
    P("tb", 0, "[E3 Bb3]:2 [F3 B3]:1.9", .74, "marc", dy)
    P("vc", 0, "E2:.5.> E2:.5. E2:.5. E2:.5. F2:.5. F2:.5. F2:.5. F2:.5.", .74)
    P("cb", 0, "E2:2 F2:1.9", .72, "trem", dy)
    P.roll(40, 0, 3.8, .3, .85, 7)
    P.hit("bd", [0], .7)
    P("cym", 1.6, "C4:2.3", .7, "swell")


@seg("crash", "crash_hit", "ice_hit_1", 18, 150, grow=(6, 12), shrink=(6, 12), meter=3)
def _(P):
    P("cym", 0, "C4:1", .85, "crash")
    P.hit("bd", [0, 3, 6, 9, 12, 15], [.95, .7, .85, .7, .9, .8])
    P.hit("tim", np.arange(0, 18, .5), [.8, .35, .4, .7, .35, .5], 38)
    P.hit("tim", [12, 13.5, 15, 16, 16.5, 17, 17.5], [.8, .6, .8, .7, .75, .8, .85], 43)
    P("tb", 0, "[D3 Ab3]:1.5 D3:.5 E3 | F3:2 Ab3 | [Bb2 F3]:1.5 Bb2:.5 C3 | Db3:2 E3 | [G2 D3]:1.5 G2:.5 A2 | Bb2 C#3 E3", .9, "marc", tag="mel")
    P("tu", 0, "D2:3 | D2:3 | Bb1:3 | Bb1:3 | G1:3 | A1:3", .82, "marc")
    P("hn", 0, "[D4 Ab4]:1 r:.5 [D4 Ab4]:.5 [D4 Ab4]:1 | F4:1.5 Ab4:.5 D5 | [Db4 F4 Bb4]:1 r:.5 [Db4 F4 Bb4]:.5 [Db4 F4 Bb4]:1 | Bb4:1.5 Db5:.5 E5 | [G4 Bb4 D5]:1 r:.5 [G4 Bb4 D5]:.5 [G4 Bb4 D5]:1 | [A4 C#5 E5]:3", .86, "marc")
    P("tp", 3, "F4:1.5 Ab4:.5 D5 | r:3 | Bb4:1.5 Db5:.5 E5 | r:3 | [A4 C#5 E5]:2.8", .8, "marc", dyn=[(3, .9), (18, 1.15)])
    run = "{0}:.25. {1}:.25. {2}:.25. {3}:.25. {4}:.25. {3}:.25. {2}:.25. {1}:.25. {0}:.25. {1}:.25. {2}:.25. {3}:.25."
    P("vn1", 0, run.format("D6", "C6", "Ab5", "F5", "D5") + " " + run.format("F6", "D6", "C6", "Ab5", "F5") + " " + run.format("Db6", "Bb5", "Ab5", "F5", "Db5") + " " + run.format("E6", "Db6", "Bb5", "G5", "E5") + " " + run.format("D6", "Bb5", "A5", "G5", "D5") + " " + run.format("C#5", "E5", "G5", "A5", "C#6"), .74)
    P("vn2", 0, "[D5 Ab5]:3 | [F5 Ab5]:3 | [Db5 F5]:3 | [E5 G5]:3 | [D5 G5]:3 | [C#5 E5 A5]:3", .72, "trem")
    P("va", 0, "[F4 Ab4]:3 | [F4 D5]:3 | [Db4 Bb4]:3 | [E4 Bb4]:3 | [D4 Bb4]:3 | [E4 A4]:3", .7, "trem")
    P("vc", 0, rep("D2:.5.> D2:.5. Ab2:.5. D2:.5.> D2:.5. F2:.5.", 2) + " " + rep("Bb2:.5.> Bb2:.5. F2:.5. Bb2:.5.> Bb2:.5. E2:.5.", 2) + " G2:.5.> G2:.5. D2:.5. G2:.5.> G2:.5. D2:.5. A2:.5.> A2:.5. A2:.5. A2:.5.> A2:.5. A2:.5.", .78)
    P("cb", 0, "D2:3 D2:3 Bb1:3 Bb1:3 G1:3 A1:3", .82, "trem")
    P("cym", 15, "C4:2.9", .8, "swell")


@seg("ice_one", "ice_hit_1", "ice_hit_2", 2, 131)
def _(P):
    P("cym", 0, "C4:1", .6, "crash")
    P.hit("bd", [0], .85)
    P.hit("tim", [0, .5, 1, 1.25, 1.5, 1.75], [.8, .4, .5, .55, .65, .75], 38)
    dy = [(0, .7), (.4, .4), (2, 1.2)]
    P("vn1", 0, "[A5 Bb5]:2", .7, "trem", dy)
    P("vn2", 0, "[E5 G5]:2", .7, "trem", dy)
    P("va", 0, "[C#5 E5]:2", .66, "trem", dy)
    P("vc", 0, "A2:2", .7, "trem", dy)
    P("cb", 0, "A1:2", .7, "trem", dy)
    P("tb", 0, "[A2 E3 G3]:1.9", .75, "marc", dy)
    P("hn", 0, "[C#4 G4 A4]:1.9", .75, "marc", dy)


@seg("plunge", "ice_hit_2", "C7", 5, 86)
def _(P):
    P("cym", 0, "C4:1", .95, "crash")
    P.hit("bd", [0, 1.6, 3.2], [1.0, .45, .4])
    P.hit("tim", [0, .12, .25], [.95, .8, .6], 38)
    P("tb", 0, "[D3 A3 D4]:1.2", 1.0, "marc")
    P("tu", 0, "D2:1.6", 1.0, "marc")
    P("hn", 0, "[D4 F4 A4]:1.2", 1.0, "marc")
    dn = [(0, 0), (.5, 0), (2.6, -12)]
    fall = [(0, 1.1), (1.2, .75), (3.6, .28), (5, .5)]
    P("vn1", 0, "[A5 D6]:4.6", .8, "trem", fall, gl=dn)
    P("vn2", 0, "[F5 A5]:4.6", .74, "trem", fall, gl=dn)
    P("va", 0, "[D5 F5]:4.6", .7, "trem", fall, gl=dn)
    P("vc", 0, "[D2 A2]:5", .7, dyn=fall)
    P("cb", 0, "D2:5", .8, dyn=fall)
    P("chm", 1.1, "[D3 A3]:3.9", .56, vow="oo", dyn=[(1.1, .3), (2.6, 1.05), (5, .7)])
    P("chw", 1.6, "[F4 A4 E5]:3.4", .5, vow="ah", dyn=[(1.6, .2), (3, 1.0), (5, .6)])
    P.gliss("hp", 1.3, 2.6, "A5 F5 E5 D5 A4 F4 E4 D4 A3 F3 D3", .5, .3)


@seg("flood", "C7", "lever_lock", 3, 144)
def _(P):
    dy = [(0, .6), (3, 1.2)]
    P("vc", 0, "D2:.25. D2:.25. Eb2:.25. D2:.25. D2:.25. F2:.25. D2:.25. Eb2:.25. D2:.25. Ab2:.25. G2:.25. A2:.25.", .7)
    P("va", 0, "D4:.25. D4:.25. Eb4:.25. D4:.25. D4:.25. F4:.25. D4:.25. Eb4:.25. D4:.25. Ab4:.25. G4:.25. A4:.25.", .66)
    P("vn2", 0, "[A4 Eb5]:1 [A4 E5]:1 [C#5 G5]:1", .66, "trem", dy)
    P("vn1", 0, "[D5 A5]:1 [E5 Bb5]:1 [G5 C#6]:1", .7, "trem", dy)
    P("cb", 0, "D2:2 A1:1", .72, "trem", dy)
    P("tb", 1, "[D3 Ab3]:1 [A2 G3]:1", .66, "marc", dy)
    P("hn", 1, "[F4 Ab4]:1 [G4 C#5]:.9", .7, "marc", dy)
    P.roll(45, 1.2, 2.95, .3, .8, 8)
    P("cym", .8, "C4:2.1", .65, "swell")


@seg("transform", "lever_lock", "C9", 12, 125, rit=.05)
def _(P):
    P("cym", 0, "C4:1", .6, "crash")
    P.hit("bd", [0, 4, 8], [.95, .6, 1.0])
    P.hit("tim", [0, 2, 3, 3.5, 4, 5.5, 6, 6.5, 7, 7.25, 7.5, 7.75, 8, 9.5, 10, 11], [.9, .4, .4, .5, .6, .45, .5, .55, .6, .65, .75, .85, .95, .5, .6, .45], 38)
    # the theme, in brass, with the raised fourth: something new out of something broken
    P("hn", 0, "r:.5 A3:.5 D4:1 E4:.5 F#4:.5 A4:1 | B4:2 A4 C#5 | D5:1.5 C#5:.5 B4 G#4", .92, "marc", tag="mel", dyn=[(0, .7), (4, .95), (8, 1.15), (12, .75)])
    P("tp", 4, "B4:2 A4 C#5 | [F#4 A4 D5]:1.5 C#5:.5 B4 G#4", .84, "marc", dyn=[(4, .55), (8, 1.15), (12, .7)])
    P("vn1", 0, "r:1 D5:1 E5:.5 F#5:.5 A5:1 | B5:2 A5 C#6 | D6:1.5 C#6:.5 B5 G#5", .82, tag="mel", dyn=[(0, .55), (4, .85), (8, 1.15), (12, .7)])
    P("vn2", 0, "[F#4 A4]:4 | [G4 D5]:2 [A4 E5]:2 | [A4 F#5]:2 [B4 E5]:2", .7, "trem", [(0, .45), (4, .7), (8, 1.1), (12, .6)])
    o = "{0}:.25. {1}:.25. {2}:.25. {1}:.25."
    P("va", 0, rep(o.format("D4", "A3", "F#4"), 4) + " " + rep(o.format("D4", "B3", "G4"), 2) + " " + rep(o.format("E4", "C#4", "A4"), 2) + " " + rep(o.format("F#4", "D4", "A4"), 2) + " " + rep(o.format("E4", "B3", "G#4"), 2), .62)
    P("vc", 0, "D2:.5.> A2:.5. D3:.5. A2:.5. D2:.5.> A2:.5. F#3:.5. A2:.5. | G2:.5.> D3:.5. G3:.5. D3:.5. A2:.5.> E3:.5. A3:.5. E3:.5. | D2:.5.> A2:.5. F#3:.5. A2:.5. E2:.5.> B2:.5. G#3:.5. B2:.5.", .74)
    P("cb", 0, "D2:4 | G1:2 A1:2 | D2:2 E2:2", .8)
    P("tb", 0, "[D3 A3]:4 | [G3 B3 D4]:2 [A3 C#4 E4]:2 | [D3 A3 D4 F#4]:2 [E3 B3 E4]:2", .66, dyn=[(0, .5), (4, .75), (8, 1.15), (12, .6)])
    P("tu", 4, "G2:2 A2:2 | D2:2 E2:2", .72, dyn=[(4, .6), (8, 1.1), (12, .6)])
    P("chw", 4, "[D4 G4 B4]:2 [E4 A4 C#5]:2 | [F#4 A4 D5]:2 [E4 G#4 B4]:2", .62, vow="ah", dyn=[(4, .4), (8, 1.15), (12, .6)])
    P("chm", 4, "[G3 D4]:2 [A3 E4]:2 | [D3 A3]:2 [E3 B3]:2", .56, vow="ah", dyn=[(4, .4), (8, 1.1), (12, .6)])
    # small gears: xylophone and celesta run with the plates
    g = "D5:.25 A5:.25 F#5:.25 A5:.25 E5:.25 A5:.25 F#5:.25 D6:.25"
    P("xy", .5, g + " " + g, .36)
    P("ce", 2, g + " " + g + " " + g, .40)
    P("gl", 8, "[D6 A6]:2 [E6 B6]:2", .5)
    P("cym", 5.4, "C4:2.6", .8, "swell")
    P("cym", 8, "C4:1", .9, "crash")
    P.gliss("hp", 6.8, 8, "D4 E4 F#4 G#4 A4 B4 C#5 D5 E5 F#5 G#5 A5 B5 C#6 D6", .4, .7)
    P.hit("tri", [8, 9, 10, 11], .4)
    P.hit("sb", np.arange(8, 12, .5), [.5, .28, .36, .28])


# ================================================================== III. HARBOUR AND THE DEEP
@seg("harbour", "C9", "S16", 12, 100, grow=(6, 9), shrink=(6, 9), meter=3)
def _(P):
    P("cl", 0, "D4 E4:.5 F4:.5 A4 | B4:2 A4 | G4 F4:.5 E4:.5 D4 | E4:2 C#4", .66, dyn=[(0, .8), (4, 1.05), (9, .9), (12, .7)], tag="mel")
    P("bn", 6, "G3 F3:.5 E3:.5 D3 | E3:2 C#3", .42)
    P("hp", 0, "D3:.5 A3:.5 D4:.5 F4:.5 A4:.5 F4:.5 | G2:.5 D3:.5 B3:.5 D4:.5 G4:.5 D4:.5 | C3:.5 G3:.5 C4:.5 E4:.5 G4:.5 E4:.5 | A2:.5 E3:.5 A3:.5 C#4:.5 E4:.5 A4:.5", .46, "hit")
    P("cb", 0, "D2:3 | G1:3 | C2:3 | A1:3", .46, "pizz")
    P("vc", 0, "D3:3 | G2:3 | C3:3 | A2:3", .40, dyn=[(0, .8), (12, 1)])
    P("va", 0, "A3:3 | B3:3 | G3:3 | A3:3", .34)
    P("vn2", 0, "D4:3 | D4:3 | E4:3 | E4:3", .30)
    P("vn1", 3, "r:1 D5:2 | E5:2 C5:1 | C#5:3", .32, dyn=[(3, .6), (7, 1), (12, .7)])
    P("chm", 6, "[C3 G3]:3 | [A2 E3]:3", .32, vow="oo", dyn=[(6, .4), (12, 1)])


@seg("under_ice", "S16", "S18", 8, 84, grow=(0, 4), shrink=(4, 8))
def _(P):
    mel = "Bb5:1.5 C6:.5 D6 F6 | G6:2 F6 D6"
    P("ce", 0, mel, .56, tag="mel")
    P("ce", .75, mel, .34, tag="mel")
    P("ce", 1.5, mel, .2, tag="mel")
    P("hp", 0, "Bb2:.25 F3:.25 C4:.25 D4:.25 F4:.25 C5:.25 D5:.25 F5:1 r:1.25 | C3:.25 G3:.25 C4:.25 E4:.25 G4:.25 C5:.25 E5:.25 G5:1", .44, "hit")
    dy = [(0, .5), (2.5, 1), (4, .8), (6, 1.05), (8, .75)]
    P("chw", 0, "[D4 F4 C5]:4 | [E4 G4 C5]:4", .50, vow="oo", dyn=dy)
    P("chm", 0, "[Bb2 F3]:4 | [Bb2 G3]:4", .44, vow="oo", dyn=dy)
    P("vn2", 0, "[C5 F5]:4 | [C5 G5]:4", .28, dyn=dy)
    P("va", 0, "F3:4 | G3:4", .32, dyn=dy)
    P("vc", 0, "Bb2:8", .36, dyn=dy)
    P("cb", 0, "Bb1:8", .40, dyn=dy)
    P("cl", 2, "r:.5 F3:1.5 | E3:1.5 D3:.5 E3:1.5", .5, dyn=[(2, .6), (6, 1), (8, .6)])


@seg("whale", "S18", "S19", 6, 78, grow=(0, 4))
def _(P):
    dy = [(0, .4), (2.6, 1.05), (3.9, .30), (4.4, .3), (5.2, .8), (6, .7)]
    P("vc", .4, "G2:3.2", .60, dyn=[(.4, .3), (1.8, 1.1), (3.6, .25)], gl=[(0, 0), (.5, 0), (1.3, 7), (1.9, 10), (2.7, 3)])
    P("vc", 2.2, "D3:1.9", .42, dyn=[(2.2, .3), (3, 1), (4.1, .2)], gl=[(0, 0), (.4, 5), (.9, 12), (1.5, 7)])
    P("chw", 0, "[D4 F4 Bb4]:2.1 [D4 Bb4 F5]:1.9 | [D4 G4 Bb4]:2", .56, vow="ah", dyn=dy)
    P("chm", 0, "[G2 D3]:4 | [Eb3 Bb3]:2", .46, vow="oo", dyn=dy)
    P("vn1", 0, "Bb4:1.5 C5:.5 D5 F5:.9 r:.1 | Bb5:2", .50, dyn=[(0, .7), (3.2, 1.05), (4, .5), (5, .9), (6, .6)], tag="mel")
    P("ce", 4, "Bb5:.5 r:.5 D6:.5 G6:1", .36)
    P("va", 0, "[Bb3 D4]:4 | [Bb3 D4]:2", .34, dyn=dy)
    P("cb", 0, "G1:4 | Eb2:2", .46, dyn=[(0, .9), (3.8, .6), (6, .7)])
    P("hp", 0, "G2:.3 D3:.3 Bb3:.3 D4:.3 F4:2", .38, "hit")
    P("hp", 4, "Eb2:.25 Bb2:.25 G3:.25 D4:.25 G4:1", .36, "hit")


# ================================================================== IV. ICE STATION, FLIGHT
@seg("rising", "S19", "ice_break", 1, 160)
def _(P):
    dy = [(0, .3), (1, 1.05)]
    P("vc", 0, "Eb2:1", .7, "trem", dy)
    P("cb", 0, "Eb2:1", .7, "trem", dy)
    P("va", 0, "[Bb3 Eb4]:1", .66, "trem", dy)
    P.roll(39, 0, 1, .3, .7, 9)
    P("cym", 0, "C4:1", .55, "swell")


@seg("ice_breaks", "ice_break", "S20", 4, 112, rit=.1)
def _(P):
    dy = [(0, 1), (2, .95), (4, .45)]
    P("hn", 0, "[C4 Eb4 Ab4]:1.5 [C4 Eb4 C5]:.5 | [D4 F4 Bb4]:1 [D4 F4 D5]:1", .90, "marc", dy, tag="mel")
    P("tp", 0, "Ab4:1.5 C5:.5 D5:1 F5:1", .70, "marc", dy, tag="mel")
    P("tb", 0, "[Ab2 Eb3]:2 [Bb2 F3]:2", .8, "marc", dy)
    P("tu", 0, "Ab1:2 Bb1:2", .74, "marc", dy)
    P("vn1", 0, "[Ab5 C6]:2 [Bb5 D6]:2", .82, "trem", dy)
    P("vn2", 0, "[C5 Eb5]:2 [D5 F5]:2", .78, "trem", dy)
    P("va", 0, "[Eb4 Ab4]:2 [F4 Bb4]:2", .76, "trem", dy)
    P("vc", 0, "Ab2:2 Bb2:2", .8, dyn=dy)
    P("cb", 0, "Ab1:2 Bb1:2", .8, dyn=dy)
    P("chw", 0, "[Eb4 Ab4 C5]:2 [F4 Bb4 D5]:2", .7, vow="ah", dyn=dy)
    P.hit("tim", [0, .5], [.85, .5], 44)
    P.roll(46, 2, 3.6, .55, .25)
    P.hit("bd", [0], .85)
    P("cym", 0, "C4:1", .74, "crash")
    P.gliss("hp", .1, 1, "Ab3 C4 Eb4 Ab4 C5 Eb5 Ab5 C6 Eb6", .4, .5)


@seg("make_ready", "S20", "S22", 12, 128, grow=(0, 4), shrink=(0, 4))
def _(P):
    P("cl", 0, "E4:1.67 G4:.33 C5:2", .46, tag="mel")
    P("vn2", 0, "[G4 C5]:2 [G4 C5]:2", .30)
    P("va", 0, "[C4 E4]:2 [A3 E4]:2", .32)
    P("vc", 0, "C3:2 A2:2", .36)
    P("hp", 0, "C3:.34 G3:.33 E4:.33 G4:1 A2:.34 E3:.33 C4:.33 E4:1", .4, "hit")
    dy = [(4, .6), (12, 1.05)]
    P("hn", 4, "F#4:1.67 E4:.33 D4 C4 | D4:3 G3:1", .58, dyn=dy, tag="mel")
    P("vn1", 4, "F#5:1.67 E5:.33 D5 C5 | D5:3 G4:1", .5, dyn=dy, tag="mel")
    P("vn2", 4, "[A4 D5]:4 | [G4 C5]:2 [G4 B4]:2", .42, dyn=dy)
    g = "{0}:.34.> {1}:.33. {1}:.33."
    P("va", 4, rep(g.format("D4", "A3"), 4) + " " + rep(g.format("D4", "B3"), 4), .48)
    P("vc", 4, rep("F#2:.67.> F#2:.33.", 4) + " " + rep("G2:.34.> G2:.33. G2:.33.", 4), .56)
    P("cb", 4, "F#1 r F#1 r | G1 G1 G1 G1", .5, "pizz")
    P("fl", 8.5, "D5:.33 E5:.33 F5:.34 G5:.5", .42)
    P.gliss("hp", 8, 9.6, "G3 A3 B3 D4 F4 G4 A4 B4 D5 F5 G5 B5", .3, .5)
    P.hit("sb", np.arange(4, 12), [.36, .28])
    P.roll(43, 9, 12, .2, .62)
    P("cym", 9.4, "C4:2.6", .55, "swell")


@seg("gallop", "S22", "lift_off", 7, 142, grow=(0, 4), shrink=(4, 6))
def _(P):
    P("hn", 0, "C4:1.67 D4:.33 E4 G4 | A4:2 G4:1", .88, "marc", tag="mel")
    P("tp", 0, "C5:1.67 D5:.33 E5 G5 | A5:2 G5:1", .5, "marc", tag="mel")
    P("vn1", 0, "C5:1.67 D5:.33 E5 G5 | A5:2 G5:1", .76, "marc", tag="mel")
    g = "{0}:.34.> {1}:.33. {1}:.33."
    P("vn2", 0, rep(g.format("G4", "E4"), 4) + " " + rep(g.format("C5", "A4"), 3), .56)
    P("va", 0, rep(g.format("E4", "C4"), 4) + " " + rep(g.format("F4", "C4"), 3), .56)
    P("vc", 0, rep("C3:.67.> G2:.33.", 4) + " " + rep("F2:.67.> C3:.33.", 3), .7)
    P("cb", 0, "C2 C2 C2 G1 | F1 F1 C2", .66, "pizz")
    P("tb", 0, "[C3 G3]:4 | [F3 A3]:3", .5)
    P.hit("tim", [0, .67, 1, 2, 2.67, 3], [.7, .4, .55], 48)
    P.hit("tim", [4, 4.67, 5, 6], [.65, .4, .5, .6], 41)
    P.hit("sb", np.concatenate([np.arange(7), np.arange(7) + .67]), .42)
    P.hit("br", np.concatenate([np.arange(7), np.arange(7) + .34, np.arange(7) + .67]), .26)


@seg("lift", "lift_off", "S23", 2, 116)
def _(P):
    dy = [(0, .7), (2, 1.05)]
    run = "G4:.17 A4:.17 B4:.16 C5:.17 D5:.17 E5:.16 F5:.17 G5:.17 A5:.16 B5:.17 C6:.17 D6:.16"
    P("vn1", 0, run, .74, dyn=dy)
    P("fl", 0, run, .56, oct=1, dyn=dy)
    P("vn2", 0, "[D5 F5]:2", .7, "trem", dy)
    P("va", 0, "[G4 B4]:2", .7, "trem", dy)
    P("vc", 0, "G2:2", .74, dyn=dy)
    P("cb", 0, "G1:2", .76, dyn=dy)
    P("hn", 0, "[D4 F4 B4]:2", .74, dyn=dy)
    P("tb", 0, "[G2 D3]:2", .66, dyn=dy)
    P.gliss("hp", 0, 1.9, "G3 B3 D4 F4 G4 B4 D5 F5 G5 B5 D6 F6 G6", .36, .55)
    P.roll(43, 0, 2, .35, .72)
    P("cym", 0, "C4:2", .62, "swell")


@seg("flying", "S23", "cloud_burst", 10, 132, rit=.04, grow=(0, 4), shrink=(0, 4))
def _(P):
    dy = [(0, .92), (4, 1), (8, .9), (10, 1.08)]
    P("vn1", 0, "C6:1.67 D6:.33 E6 G6 | C7:2 B6:.5 A6:.5 G6 | A6:1 D#6:1", .78, dyn=dy, tag="mel")
    P("vn2", 0, "C5:1.67 D5:.33 E5 G5 | C6:2 B5:.5 A5:.5 G5 | A5:1 D#5:1", .84, dyn=dy, tag="mel")
    P("hn", 0, "E4:3 D4:1 | C4:1 F4:1 E4:2 | F#4:2", .74, dyn=dy)
    P("tb", 0, "[C3 E3 G3]:4 | [C3 F3 A3]:2 [C3 G3]:2 | [B2 F#3 A3]:2", .56, dyn=dy)
    P("tu", 0, "A1:4 | F1:2 E1:2 | B1:2", .5, dyn=dy)
    t = "{}:.34 {}:.33 {}:.33 {}:.34 {}:.33 {}:.33"
    P("va", 0, rep(t.format("E4", "A4", "C5", "E5", "C5", "A4"), 2) + " " + t.format("F4", "A4", "C5", "F5", "C5", "A4") + " " + t.format("E4", "G4", "C5", "E5", "C5", "G4") + " " + t.format("F#4", "A4", "B4", "D#5", "B4", "A4"), .56, dyn=dy)
    P("vc", 0, rep(t.format("A2", "E3", "A3", "C4", "A3", "E3"), 2) + " " + t.format("F2", "C3", "F3", "A3", "F3", "C3") + " " + t.format("E2", "C3", "G3", "C4", "G3", "C3") + " " + t.format("B2", "F#3", "B3", "D#4", "B3", "F#3"), .68, dyn=dy)
    P("cb", 0, "A1:4 | F1:2 E1:2 | B1:2", .76, dyn=dy)
    P("chw", 0, "[E4 A4 C5]:4 | [F4 A4 C5]:2 [G4 C5 E5]:2 | [F#4 B4 D#5]:2", .60, vow="ah", dyn=dy)
    P("chm", 0, "[A2 E3]:4 | [A2 F3]:2 [G2 E3]:2 | [B2 F#3]:2", .56, vow="ah", dyn=dy)
    P("hp", 0, t.format("A3", "C4", "E4", "A4", "C5", "E5") + " A5:2 | " + t.format("F3", "A3", "C4", "F4", "A4", "C5") + " " + t.format("E3", "G3", "C4", "E4", "G4", "C5"), .5, "hit")
    P.hit("tim", [0, 4], [.66, .55], 45)
    P.roll(47, 8, 10, .35, .78)
    P("cym", 0, "C4:1", .55, "crash")
    P("cym", 7.6, "C4:2.4", .66, "swell")
    P.hit("sb", np.arange(0, 8), [.36, .26])


@seg("aurora", "cloud_burst", "S27", 12, 104, rit=.10, grow=(4, 8))
def _(P):
    dy = [(0, 1.08), (4, 1.12), (6.5, 1.0), (8, .84), (12, .42)]
    P("vn1", 0, "E6:1.5 F#6:.5 G#6 B6 | C#7:2 B6 G#6 | A#6:1.5 G#6:.5 F#6 E6", .86, dyn=dy, tag="mel")
    P("vn2", 0, "E5:1.5 F#5:.5 G#5 B5 | C#6:2 B5 G#5 | A#5:1.5 G#5:.5 F#5 E5", .96, dyn=dy, tag="mel")
    P("tp", 0, "E5:1.5 F#5:.5 G#5 B5 | C#5:2 B4 G#4", .62, dyn=dy, tag="mel")
    P("hn", 0, "B3:1 E4:1 G#4:2 | r:.5 E4:.5> A4:.5> B4:.5> C#5:2 | C#5:2 A#4:1 F#4:1", .9, dyn=dy)
    P("tb", 0, "[E3 G#3 B3]:4 | [E3 A3 C#4]:2 [E3 G#3 B3]:2 | [C#3 F#3 A#3]:4", .76, dyn=dy)
    P("tu", 0, "E2:4 | A1:2 G#1:2 | A#1:4", .68, dyn=dy)
    t = "{0}:.25 {1}:.25 {2}:.25 {3}:.25 {4}:.25 {3}:.25 {2}:.25 {1}:.25"
    P("va", 0, " ".join([rep(t.format("G#3", "B3", "E4", "G#4", "B4"), 2), t.format("A3", "C#4", "E4", "A4", "C#5"), t.format("G#3", "B3", "E4", "G#4", "B4"), rep(t.format("A#3", "C#4", "F#4", "A#4", "C#5"), 2)]), .62, dyn=dy)
    P("vc", 0, " ".join([rep(t.format("E2", "B2", "E3", "G#3", "B3"), 2), t.format("A2", "E3", "A3", "C#4", "E4"), t.format("G#2", "E3", "G#3", "B3", "E4"), rep(t.format("A#2", "C#3", "F#3", "A#3", "C#4"), 2)]), .70, dyn=dy)
    P("cb", 0, "E1:4 | A1:2 G#1:2 | A#1:4", .86, dyn=dy)
    P("chw", 0, "[G#4 B4 E5]:4 | [A4 C#5 E5]:2 [G#4 B4 E5]:2 | [F#4 A#4 E5]:4", .86, vow="ah", dyn=dy)
    P("chm", 0, "[E3 B3]:4 | [E3 A3]:2 [E3 G#3]:2 | [C#3 A#3]:4", .78, vow="ah", dyn=dy)
    P.gliss("hp", 0, 1.6, "E3 B3 E4 G#4 B4 E5 G#5 B5 E6 G#6", .5, .6)
    P.gliss("hp", 3.9, 5, "A3 C#4 E4 A4 C#5 E5 A5 C#6 E6", .45, .55)
    P("hp", 8, "A#2:.5 F#3:.5 C#4:.5 F#4:.5 A#4:.5 C#5:1.5", .42, "hit")
    P("gl", 0, "E6:1.5 F#6:.5 G#6 B6 | C#7:2 B6 G#6", .5, tag="mel")
    P.hit("tri", [0, 4], .45)
    P.hit("tim", [0, 2, 3, 3.5], [.9, .5, .55, .6], 40)
    P.hit("tim", [4, 6], [.8, .5], 45)
    P.hit("bd", [0, 4], [.85, .55])
    P("cym", 0, "C4:1", .86, "crash")
    P("cym", 2.6, "C4:1.4", .5, "swell")
    P.hit("sb", np.arange(8, 12), [.26, .2])


# ================================================================== V. HOME, D major
@seg("on_the_roof", "S27", "S29", 8, 94, grow=(0, 4), shrink=(4, 6))
def _(P):
    P("ce", 0, "G#5:1.5 F#5:.5 E5 D5 | E5:2.5 r:.5 A4", .5, tag="mel")
    P("cl", 0, "G#4:1.5 F#4:.5 E4 D4 | E4:2.4", .46, tag="mel")
    dy = [(0, .6), (3, .85), (5.5, .7), (8, .5)]
    P("vn1", 0, "B4:4 | D5:2 C#5:2", .32, dyn=dy)
    P("vn2", 0, "E4:4 | A4:4", .30, dyn=dy)
    P("va", 0, "D4:4 | E4:4", .32, dyn=dy)
    P("vc", 0, "G#2:1 r B2:1 r | A2:1 r E3 r", .42, "pizz")
    P("cb", 0, "G#1 r:3 | A1", .4, "pizz")
    P("hp", 0, "E3:.5 B3:.5 D4:.5 G#4:.5", .34, "hit")
    P.gliss("hp", 5.45, 6.4, "E6 C#6 B5 A5 G5 E5 C#5 A4", .34, .26)
    P("bn", 6.5, "A2:.33. C#3:.33. A2:.34.", .34, "stac")


@seg("home", "S29", "S31", 8, 72, rit=.06, grow=(0, 4), shrink=(0, 4))
def _(P):
    P("pn", 0, "D5:1.5 E5:.5 F#5 A5 | D6:2 C#6:.5 B5:.5 A5", .62, "hit", tag="mel")
    P("pn", 0, "B2:.5 F#3:.5 A3:.5 D4:.5 F#3:.5 A3:.5 D4 | G2:.5 D3:.5 G3:.5 B3:.5 F#2:.5 D3:.5 A3:1", .44, "hit")
    dy = [(1, .3), (4, .85), (6, .9), (8, .55)]
    P("va", 1, "[F#3 A3]:3 | [G3 B3]:2 [F#3 A3]:2", .34, dyn=dy)
    P("vn2", 1, "D4:3 | D4:4", .32, dyn=dy)
    P("vc", 1, "B2:3 | G2:2 F#2:2", .36, dyn=dy)
    P("vn1", 4, "r:1 F#4:1 E4:.5 D4:.5 D4:1", .30, dyn=dy)
    P("ce", 4, "r:.5 D6:.5 A6:1", .22)


@seg("last_phrase", "S31", "ribbon", 8, 70, rit=.10)
def _(P):
    P("pn", 0, "B5:1.5 G5:.5 F#5 E5 | r:.5 F#5:.5 G5 A5 C#6", .60, "hit", tag="mel")
    P("pn", 0, "G2:.5 D3:.5 G3:.5 B3:.5 E2:.5 B2:.5 G3:.5 B3:.5 E2:.5 B2:.5 G3:.5 D4:.5 A2:.5 E3:.5 G3:.5 C#4:.5", .44, "hit")
    dy = [(0, .45), (3, .8), (5, .6), (7.4, 1.15), (8, .7)]
    P("vn1", 0, "D5:2 B4:2 | D5:2 E5:1 G5:1", .34, dyn=dy)
    P("vn2", 0, "G4:4 | G4:4", .32, dyn=dy)
    P("va", 0, "B3:4 | B3:2 [E4 A3]:2", .34, dyn=dy)
    P("vc", 0, "G2:2 E3:2 | E2:2 A2:2", .40, dyn=dy)
    P("cb", 0, "G1:2 E2:2 | E2:2 A1:2", .34, dyn=dy)
    P("ce", 5, "E6:.5 G6:.5 A6:.5 C#7:.5", .24)
    P.gliss("hp", 6.4, 7.8, "A3 C#4 E4 G4 A4 C#5 E5 G5 A5 C#6", .26, .42)


@seg("resolved", "ribbon", "END", 5, 72)
def _(P):
    P("pn", 0, "D5:4", .58, "hit", tag="mel")
    P("pn", 0, "D2:.12 A2:.12 F#3:.12 A3:.12 D4:3", .46, "hit")
    dy = [(0, .55), (1.4, 1), (3, .8), (5, .25)]
    P("vn1", .1, "[D5 F#5]:4.6", .38, dyn=dy)
    P("vn2", .1, "[F#4 A4]:4.6", .36, dyn=dy)
    P("va", .1, "[A3 D4]:4.6", .36, dyn=dy)
    P("vc", .1, "[D2 A2]:4.6", .42, dyn=dy)
    P("cb", .1, "D2:4.6", .36, dyn=dy)
    P("hn", .3, "[D3 A3]:3.6", .28, dyn=dy)
    P("ce", 1, "A5:.5 D6:.75 E6:.25 F#6:.6 A6:2", .34, "hit", tag="mel")
    P("hp", 1.2, "D3:.3 A3:.3 D4:.3 F#4:.3 A4:.3 D5:2", .32, "hit")
    P("gl", 3.4, "D7:1", .22)


# ================================================================== tempo map and notes
def fit(s, T):
    """choose repeats / cuts so the tempo stays near the written one -> list of (kind, a, b)"""
    B, ops = s["beats"], []
    for _ in range(12):
        q = B / T * 60 / s["bpm"]
        if q < .78 and s["grow"] and abs(np.log((B + s["grow"][1] - s["grow"][0]) / T * 60 / s["bpm"])) < abs(np.log(q)):
            ops.append(("grow",) + s["grow"])
            B += s["grow"][1] - s["grow"][0]
        elif q > 1.28 and s["shrink"] and not ops:
            ops.append(("shrink",) + s["shrink"])
            B -= s["shrink"][1] - s["shrink"][0]
        else:
            break
    return B, ops


def tempo(cues):
    o = []
    for s in SEGS:
        t0 = cues(s["a"])
        t1 = cues.total if s["b"] == "END" else cues(s["b"])
        B, ops = fit(s, t1 - t0)
        o.append(dict(name=s["name"], t0=t0, t1=t1, beats=B, rit=s["rit"], ops=ops, meter=s["meter"], fn=s["fn"], bpm=round(B / (t1 - t0) * 60, 1), ref=s["bpm"]))
    return o


def b2t(s, b):
    x = b / s["beats"]
    y = np.where((np.asarray(x) >= 0) & (np.asarray(x) <= 1), x + s["rit"] * (np.asarray(x) ** 2 - x), x)
    return s["t0"] + (s["t1"] - s["t0"]) * y


def beats(cues):
    return [float(round(float(b2t(s, i)), 4)) for s in tempo(cues) for i in range(int(np.ceil(s["beats"] - .01)))]


HUM = {"pn": .010, "hp": .008, "ce": .007, "tim": .005, "hn": .010, "wbh": .004, "wbl": .004, "sb": .007, "br": .005}


def notes(cues):
    """-> {instrument: [Note]} in seconds, humanised"""
    out = {}
    for s in tempo(cues):
        P = Part()
        s["fn"](P)
        ev = P.n
        for kind, a, b in s["ops"]:
            L = b - a
            new = []
            for e in ev:
                if kind == "grow":
                    if e["b"] >= b - 1e-6:
                        new.append({**e, "b": e["b"] + L, "dyn": e["dyn"] and [(p[0] + (L if p[0] >= b else 0), p[1]) for p in e["dyn"]]})
                    else:
                        new.append(e)
                        if e["b"] >= a - 1e-6:
                            if e["tag"] != "mel":
                                new.append({**e, "b": e["b"] + L})
                elif e["b"] < a - 1e-6:
                    new.append({**e, "d": min(e["d"], a - e["b"])})
                elif e["b"] >= b - 1e-6:
                    new.append({**e, "b": e["b"] - L})
            ev = new
        r = rng("hum" + s["name"])
        for e in ev:
            t = float(b2t(s, e["b"]))
            t2 = float(b2t(s, e["b"] + e["d"]))
            h = HUM.get(e["inst"], .007)
            t += float(np.clip(r.normal(0, h), -2 * h, 2 * h)) if e["b"] > .01 else 0.0
            dy = None
            if e["dyn"]:
                bs = [p[0] for p in e["dyn"]]
                vs = [p[1] for p in e["dyn"]]
                g = np.linspace(e["b"], e["b"] + e["d"], 9)
                dy = [(float(b2t(s, x)) - t, float(np.interp(x, bs, vs))) for x in g]
            v = float(np.clip(e["v"] * (1 + r.normal(0, .035)), .05, 1.1))
            if e["art"] == "sus" and e["d"] > .3 and not e["dyn"] and e["inst"] not in ("fl", "cl"):  # a slight arch on held notes
                D = t2 - t
                dy = [(0, .93), (D * .45, 1.04), (D, .9)]
            out.setdefault(e["inst"], []).append(Note(inst=e["inst"], t=t, d=max(.05, t2 - t), m=e["m"], v=v, art=e["art"], dyn=dy, prev=e["prev"], gl=e["gl"], tag=e["tag"], vow=e["vow"]))
    for k in out:
        out[k].sort(key=lambda n: (n.t, n.m))
    return out
