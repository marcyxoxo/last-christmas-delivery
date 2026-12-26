"""Timing data. cues.json is the only place where picture timing lives.
Edit a shot's "dur" (seconds) and run make.py: starts, event times and the tempo map are all recomputed.
Event "at" values are seconds from the start of their shot at its "base" length; they scale with dur/base unless "fixed" is true.
"snap":"beat" moves an event to the nearest musical beat of its shot."""
import json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AUDIO = os.environ.get("LCD_AUDIO") or os.path.join(ROOT, "10_audio")  # set by make.py --out
CUES = os.path.join(AUDIO, "cues.json")
SHOTS_MD = os.path.join(ROOT, "15_docs", "SHOTS.md")

EVENTS = {
    # name: (shot, [seconds in shot], options)
    "stamp_hits": ("S02", [0.06, 0.47, 0.88, 1.28], {"snap": "beat", "note": "stamp lands on the beat"}),
    "glance_up": ("S02", [1.70], {}), "double_take": ("S02", [2.12], {}),
    "wagon_shut": ("S03", [1.05], {}),
    "gasp": ("S04", [0.52], {}), "stamp_drop": ("S04", [0.90], {}), "grab_present": ("S04", [1.38], {}),
    "duck_plank": ("S05", [0.94], {}), "squeeze_stack": ("S05", [2.06], {}),
    "whistle": ("S06", [0.22], {}), "leap": ("S06", [2.35], {}),
    "rail_grab": ("S07", [0.12], {}), "balcony_land": ("S07", [0.48], {}),
    "tunnel_exit": ("S08", [0.22], {}),
    "plough_burst": ("S09", [0.70], {}),
    "watch_open": ("S10", [0.20], {}), "present_lift": ("S10", [1.69], {}), "snow_plop": ("S10", [2.67], {}), "moustache_smile": ("S10", [3.24], {}),
    "avalanche_crack": ("S11", [0.29], {}), "avalanche_hits_line": ("S11", [1.50], {}),
    "brake": ("S12", [0.14], {}), "lantern_point": ("S12", [1.20], {}),
    "switch": ("S13", [0.44], {}),
    "handover": ("S14", [1.24], {}), "hatch_clang": ("S14", [3.51], {}),
    "valve_turn": ("S15", [0.39, 1.03, 1.67], {"note": "each one is a pull on the wheel"}), "strap": ("S15", [2.19], {}), "ballast": ("S15", [2.36], {}),
    "fish_part": ("S16", [1.71], {}),
    "jelly_glow": ("S17", [0.29, 0.96, 1.46, 2.04], {}),
    "whale_call": ("S18", [0.59], {}), "eye_meet": ("S18", [2.25], {}), "breath_out": ("S18", [3.56], {}),
    "ice_break": ("S19", [0.35], {}), "water_pour": ("S19", [0.95], {}),
    "courier_take": ("S20", [0.71], {}), "horse_snort": ("S20", [1.46], {}), "nod": ("S20", [1.79], {}),
    "hoof_paw": ("S21", [0.21, 0.69], {}), "wings_open": ("S21", [1.24], {}), "neck_pat": ("S21", [2.01, 2.27], {}),
    "gallop_start": ("S22", [0.00], {}), "wings_unfold": ("S22", [1.51], {}), "lift_off": ("S22", [2.93], {}),
    "cloud_burst": ("S25", [0.16], {}),
    "tip_down": ("S26", [0.25], {}),
    "roof_steps": ("S27", [0.92, 1.42, 1.93, 2.36, 2.76, 3.13], {}),
    "soot_puff": ("S28", [0.42], {}), "tumble": ("S28", [0.72, 0.90, 1.08], {}),
    "tiptoe": ("S29", [0.19, 0.63, 1.03, 1.45], {}), "present_down": ("S29", [2.10], {}), "bow_straighten": ("S29", [2.67], {}),
    "sit": ("S30", [0.34], {}), "sigh": ("S30", [1.07], {}), "asleep": ("S30", [2.31], {}),
    "sunrise": ("S31", [0.30], {}), "child_appears": ("S31", [1.60], {}), "ribbon": ("S31", [3.35], {"note": "the last chord of the film lands here"}),
}

# driving-wheel speed of the engine in revolutions per second: (shot, seconds in shot, rps). 4 chuffs per turn
WHEEL = [("S06", 0.00, 0.35), ("S06", 3.00, 1.15), ("S07", 1.00, 1.35), ("S08", 0.00, 1.9), ("S08", 3.50, 2.05), ("S09", 2.00, 2.05),
         ("S10", 4.00, 2.0), ("S11", 2.50, 2.15), ("S12", 0.14, 2.1), ("S12", 2.00, 0.75), ("S13", 0.48, 0.85), ("S13", 2.00, 1.0)]
# wing beats per second of the lead horse
WINGS = [("S22", 1.51, 1.2), ("S22", 2.93, 2.1), ("S22", 4.00, 1.8), ("S23", 0.00, 1.6), ("S24", 2.00, 1.45), ("S25", 0.00, 1.7), ("S25", 4.50, 1.0), ("S26", 0.00, 0.9), ("S26", 2.50, 0.8),
         ("S27", 0.00, 1.35), ("S27", 3.50, 1.25)]


def parse_shots():
    t = open(SHOTS_MD, encoding="utf8").read()
    return [dict(id=m[1], set=m[3].strip(), dur=float(m[2]), base=float(m[2])) for m in re.finditer(r"^\| (S\d\d) \| ([\d.]+) \| (.*?) \|", t, re.M)]


def new():
    c = {"_how": "Edit a shot's dur, then run: python 13_scripts/sound/make.py . start / t / music / derived are rewritten by it. at = seconds in the shot at its base length.",
         "fps": 24, "tail": 2.5, "shots": parse_shots(), "events": {}, "wheel_rps": [list(w) for w in WHEEL], "wing_hz": [list(w) for w in WINGS]}
    for k, (s, at, o) in EVENTS.items():
        c["events"][k] = {"shot": s, "at": at, **o}
    return c


class Cues:
    def __init__(self, path=CUES):
        self.path = path
        self.c = json.load(open(path, encoding="utf8"))
        self.resolve()

    def resolve(self):
        t = 0.0
        self.S = {}
        for s in self.c["shots"]:
            s.setdefault("base", s["dur"])
            s["start"] = round(t, 4)
            s["start_frame"] = int(round(t * self.c["fps"])) + 1
            self.S[s["id"]] = s
            t += s["dur"]
        self.end = t
        self.tail = self.c.get("tail", 2.5)
        self.total = t + self.tail
        for k, e in self.c["events"].items():
            s = self.S[e["shot"]]
            q = 1.0 if e.get("fixed") else s["dur"] / s["base"]
            e["t"] = [round(s["start"] + min(a * q, s["dur"] - .01), 4) for a in e["at"]]

    def snap(self, beats):
        for k, e in self.c["events"].items():
            if e.get("snap") == "beat":
                s = self.S[e["shot"]]
                bs = [b for b in beats if s["start"] - .01 <= b < s["start"] + s["dur"] - .1]
                used, o = set(), []
                for x in e["t"]:
                    c = [b for b in bs if b not in used]
                    if c:
                        b = min(c, key=lambda z: abs(z - x))
                        used.add(b)
                        o.append(round(b, 4))
                e["t"] = sorted(o)

    def __call__(self, name, i=0):
        """time of an event, a shot start 'S08', or a shot end 'S08+'"""
        if name in self.c["events"]:
            return self.c["events"][name]["t"][i]
        if name.endswith("+"):
            s = self.S[name[:-1]]
            return s["start"] + s["dur"]
        return self.S[name]["start"]

    def all(self, name):
        return self.c["events"][name]["t"]

    def dur(self, shot):
        return self.S[shot]["dur"]

    def curve(self, key):
        """keyframes (shot, sec, value) -> times, values"""
        t, v = [], []
        for sh, a, x in self.c[key]:
            s = self.S[sh]
            t.append(s["start"] + a * s["dur"] / s["base"])
            v.append(x)
        return t, v

    def cycles(self, key, t0, t1, per=1, phase=0.0):
        """times at which a rate curve completes 1/per of a cycle between t0 and t1"""
        import numpy as np
        t, v = self.curve(key)
        g = np.arange(t0, t1, .002)
        p = np.cumsum(np.interp(g, t, v)) * .002 * per + phase
        k = np.floor(p)
        i = np.nonzero(np.diff(k) > 0)[0] + 1
        o = [float(g[j]) for j in i]
        return ([t0] if phase == 0 else []) + o

    def save(self):
        def comp(o):
            return json.dumps(o, ensure_ascii=False)
        c = self.c
        L = ["{"]
        for k in ("_how", "fps", "tail"):
            L.append(f' "{k}": {comp(c[k])},')
        L.append(' "shots": [\n' + ",\n".join("  " + comp({q: s[q] for q in ("id", "set", "dur", "base", "start", "start_frame") if q in s}) for s in c["shots"]) + "\n ],")
        L.append(' "events": {\n' + ",\n".join(f'  "{k}": {comp(e)}' for k, e in c["events"].items()) + "\n },")
        for k in ("wheel_rps", "wing_hz"):
            L.append(f' "{k}": {comp(c[k])},')
        L.append(' "music": ' + json.dumps(c.get("music", {}), indent=1).replace("\n", "\n ") + ",")
        L.append(' "derived": {\n' + ",\n".join(f'  "{k}": {comp(v)}' for k, v in c.get("derived", {}).items()) + "\n }")
        L.append("}")
        open(self.path, "w", encoding="utf8").write("\n".join(L) + "\n")
