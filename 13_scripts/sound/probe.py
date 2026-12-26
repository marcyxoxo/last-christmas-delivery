"""Instrument check sheet: single notes with stage reflections: spectrogram, partial levels, attack and decay.
  python probe.py [instrument ...] -> 10_audio/report/instruments_N.png and numbers"""
import sys
from dsp import *
import instr, report
from instr import Note
from PIL import Image, ImageDraw
T = {  # (seconds, midi, length, v, articulation, extras)
    "vn1": [(0, 74, 1.6, .75, "sus"), (2.0, 81, 1.4, .4, "sus"), (3.8, 69, .2, .6, "spic"), (4.2, 74, .2, .6, "spic"), (4.7, 76, .5, .6, "pizz"), (5.4, 82, 1.3, .7, "trem")],
    "va": [(0, 60, 1.6, .7, "sus"), (2.0, 53, 1.4, .4, "sus"), (3.8, 60, .2, .6, "spic"), (4.7, 57, .5, .6, "pizz"), (5.4, 64, 1.3, .7, "trem")],
    "vc": [(0, 50, 1.6, .7, "sus"), (2.0, 43, 1.4, .4, "sus"), (3.8, 45, .2, .6, "spic"), (4.7, 38, .8, .6, "pizz"), (5.8, 38, 1.2, .7, "marc")],
    "cb": [(0, 38, 1.6, .7, "sus"), (2.0, 29, 1.4, .5, "sus"), (4.0, 33, .8, .6, "pizz")],
    "hn": [(0, 53, 1.4, .9, "marc"), (1.8, 60, 1.4, .4, "sus"), (3.6, 65, 1.4, .75, "marc")], "tp": [(0, 69, 1.2, .8, "marc"), (1.6, 76, 1.2, .5, "marc")],
    "tb": [(0, 50, 1.4, .9, "marc"), (1.8, 57, 1.4, .5, "sus")], "tu": [(0, 38, 1.4, .8, "marc")],
    "fl": [(0, 74, 1.4, .7, "sus"), (1.8, 86, 1.2, .5, "sus")], "cl": [(0, 62, 1.5, .6, "sus"), (1.9, 69, 1.2, .6, "sus"), (3.4, 52, .2, .5, "stac")], "bn": [(0, 48, .3, .6, "stac"), (.6, 43, .3, .6, "stac"), (1.2, 55, 1.4, .5, "sus")],
    "chw": [(0, 69, 2, .8, "sus", "ah"), (2.6, 65, 2, .5, "sus", "oo")], "chm": [(0, 52, 2, .8, "sus", "ah"), (2.6, 46, 2, .5, "sus", "oo")],
    "pn": [(0, 74, 1, .6, "hit"), (3, 50, 1, .45, "hit"), (5.5, 38, 1, .45, "hit")], "hp": [(0, 62, 1, .5, "hit"), (2, 81, 1, .5, "hit"), (3.4, 38, 1, .5, "hit")], "ce": [(0, 74, 1, .5, "hit"), (2, 89, 1, .5, "hit")],
    "gl": [(0, 86, 1, .5, "hit"), (2, 93, 1, .5, "hit")], "tim": [(0, 45, 1, .8, "hit"), (2.5, 41, 1, .4, "hit")], "cym": [(0, 60, 2, .7, "swell"), (4, 60, 1, .8, "crash")], "sb": [(0, 60, 1, .5, "hit"), (.5, 60, 1, .5, "hit")],
    "wbh": [(0, 60, 1, .5, "hit")], "tri": [(0, 60, 1, .5, "hit")], "bd": [(0, 60, 1, .8, "hit")], "xy": [(0, 67, 1, .5, "hit")],
}


def main(ks):
    W, H = 900, 190
    im = Image.new("RGB", (2 * (W + 70), ((len(ks) + 1) // 2) * (H + 26)), (16, 17, 24))
    d = ImageDraw.Draw(im)
    for i, k in enumerate(ks):
        ns = [Note(inst=k, t=.15 + q[0], m=q[1], d=q[2], v=q[3], art=q[4], vow=q[5] if len(q) > 5 else None) for q in T[k]]
        L = max(n.t + n.d for n in ns) + 2
        x = instr.render(k, ns, L)
        x = x / np.abs(x).max()
        X, Y = 50 + (i % 2) * (W + 70), 18 + (i // 2) * (H + 26)
        im.paste(Image.fromarray(report.spec_img(x, W, H, 30, 16000, -95, -12)), (X, Y))
        report.axes(d, X, Y, W, H, 30, 16000)
        d.text((X + 4, Y + 2), f"{k}  {L:.1f} s", fill=(255, 255, 255), font=report.F_(14))
        m = x.mean(0)
        o = []
        for q in ns:
            a = m[N(q.t):N(q.t) + N(max(q.d, .5))]
            e = np.sqrt(uniform_filter1d(a ** 2, N(.008)))
            at = np.argmax(e > .7 * e[:N(.6)].max()) / SR * 1000
            f0 = instr.mtof(q.m)
            z = m[N(q.t + min(.25, q.d * .3)):][:8192]
            sp = np.abs(np.fft.rfft(z * np.hanning(len(z)), 65536))
            fr = np.fft.rfftfreq(65536, 1 / SR)
            lv = [20 * np.log10(sp[(fr > f0 * h * .97) & (fr < f0 * h * 1.03)].max() + 1e-9) for h in range(1, 13) if f0 * h * 1.03 < 20000]
            lv = np.array(lv) - max(lv)
            pw = np.cumsum(sp ** 2)
            cen = (sp ** 2 * fr).sum() / (sp ** 2).sum()
            t60 = ""
            if q.art in ("hit", "pizz", "spic"):
                en = 20 * np.log10(np.sqrt(uniform_filter1d(m[N(q.t):N(q.t) + N(1.2)] ** 2, N(.03))) + 1e-9)
                p0 = int(np.argmax(en))
                dr = np.nonzero(en[p0:] < en[p0] - 20)[0]
                t60 = f" -20dB in {dr[0] / SR * 1000:.0f}ms" if len(dr) else " long"
            o.append(f"{q.art}{q.m} v{q.v} att{at:.0f}ms cen{cen:.0f}{t60} [{' '.join(f'{v:.0f}' for v in lv)}]")
        print(k, "\n   ".join([""] + o))
    im.save(os.path.join(report.REP, f"instruments_{ks[0]}.png"))


if __name__ == "__main__":
    main(sys.argv[1:] or list(T))
