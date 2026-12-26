"""Do the hits land where cues.json says? Looks for the steepest rise in the effects (or music) stem near each event.
  python check_sync.py [--out FOLDER]"""
import sys, os
if "--out" in sys.argv: os.environ["LCD_AUDIO"] = os.path.abspath(sys.argv[sys.argv.index("--out") + 1])
import cues as cu
from dsp import *
import make; c = make.load_cues(cu.CUES); S = {k: read_wav(os.path.join(cu.AUDIO, "stems", k + ".wav")).mean(0) for k in ("effects", "music")}
print(f"picture {c.end:.2f} s, file {len(S['music']) / SR:.2f} s")
def onset(x, t, w=.07):
    k = N(.002); a = max(0, N(t - w)); y = x[a:N(t + w) + k * 4]; m = len(y) // k
    e = 10 * np.log10(np.mean(y[:m * k].reshape(m, k) ** 2, 1) + 1e-9); d = e[3:] - e[:-3]
    i = int(np.argmax(d)); return (a / SR + (i + 2) * .002 - t) * 1000, d[i]
for st, ev in (("effects", "stamp_hits rail_grab snow_plop avalanche_crack brake crash_hit cab_hit ice_hit_1 ice_hit_2 lever_lock lights_on ice_break hoof_paw tumble".split()), ("music", "rail_grab tunnel_exit avalanche_crack crash_hit ice_hit_2 ice_break ribbon".split())):
    print(st, "  ".join(f"{e} " + ",".join("%+.0fms(%.0fdB)" % onset(S[st], t) for t in c.all(e)) for e in ev))
