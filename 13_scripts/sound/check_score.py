"""Reads the notes (no audio): lists semitone / minor-ninth clashes that last, register problems and parallel gaps in the melody."""
import sys; sys.argv = sys.argv[:1]
import cues as cu, score, numpy as np
c = cu.Cues(); ns = score.notes(c); T = score.tempo(c)
NM = "C C# D Eb E F F# G Ab A Bb B".split()
nm = lambda m: NM[m % 12] + str(m // 12 - 1)
A = [n for k in ns for n in ns[k] if k not in ("tim", "bd", "wbh", "wbl", "tri", "sb", "cym", "br", "xy") and not n.gl]
LOUD = dict(pizz=.35, spic=.18, hit=.6, trem=9, sus=9, marc=9, stac=.15)
end = lambda n: n.t + min(n.d, LOUD.get(n.art, 9))
seen = {}
A.sort(key=lambda n: n.t)
for i, a in enumerate(A):
    for b in A[i + 1:]:
        if b.t >= end(a): break
        ov = min(end(a), end(b)) - b.t
        iv = abs(a.m - b.m)
        if iv % 12 in (1, 11) and iv < 26 and ov > .28 and min(a.v, b.v) > .2:
            hard = iv in (1, 13)
            s = [q["name"] for q in T if q["t0"] - .02 <= b.t < q["t1"]][-1]
            lo, hi = sorted((a, b), key=lambda n: n.m)
            seen.setdefault((s, "HARD" if hard else "maj7", nm(lo.m), nm(hi.m)), []).append(f"{lo.inst}/{hi.inst}@{b.t:.1f}+{ov:.1f}")
for k, v in seen.items():
    if k[1] == "HARD": print(*k, " ".join(v[:4]), len(v))
R = dict(vn1=(55, 100), vn2=(55, 98), va=(48, 84), vc=(36, 76), cb=(28, 60), hn=(41, 77), tp=(54, 82), tb=(40, 72), tu=(26, 60), fl=(60, 96), cl=(50, 91), bn=(34, 74), chw=(57, 81), chm=(40, 67), hp=(24, 103), ce=(60, 108), gl=(79, 108))
for k, (a, b) in R.items():
    bad = {nm(n.m) for n in ns.get(k, []) if not a <= n.m <= b}
    if bad: print("range", k, bad)
