"""THE LAST CHRISTMAS DELIVERY: one command renders the whole sound track.
  python make.py                      re-time from cues.json and render whatever changed, then mix and measure
  python make.py --set S25=6 S10=3.5  change shot lengths (seconds) in cues.json first
  python make.py --from-shots         take the lengths from 15_docs/SHOTS.md
  python make.py --init               write a fresh cues.json
  options: --out FOLDER (try a cut without touching 10_audio)  --cues FILE  --only vn1 fx_III ...  --mix-only  --stems (skip the mix)  --jobs 2  --force  --no-report"""
import sys, os, time, subprocess, hashlib, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if "--out" in sys.argv:
    os.environ["LCD_AUDIO"] = os.path.abspath(sys.argv[sys.argv.index("--out") + 1])
import cues as cu
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(cu.AUDIO, "cache")
INST = "vn1 vn2 va vc cb hn tp tb tu fl cl bn chw chm pn hp ce gl xy tim bd wbh wbl tri sb cym br".split()
JOBS = [["vn1"], ["vn2"], ["va"], ["vc", "cb"], ["hn", "tp"], ["tb", "tu", "fl", "cl", "bn"], ["chw"], ["chm"], ["pn", "hp", "ce", "gl", "xy"], ["tim", "bd", "wbh", "wbl", "tri", "sb", "cym", "br"],
        ["fx_I"], ["fx_II"], ["fx_X"], ["fx_III"], ["fx_IV"], ["fx_V"], ["amb_1"], ["amb_2"]]


def src(*f):
    return "".join(open(os.path.join(HERE, x + ".py"), encoding="utf8").read() for x in f)


def load_cues(path):
    import score
    c = cu.Cues(path)
    c.snap(score.beats(c))
    T = score.tempo(c)
    c.c["music"] = {"key": "D major > F > D dorian > Bb lydian > C > E > D", "segments": [{"name": s["name"], "t0": round(s["t0"], 3), "t1": round(s["t1"], 3), "beats": s["beats"], "bpm": s["bpm"], "written_bpm": s["ref"], "rebarred": [o[0] for o in s["ops"]]} for s in T],
                    "beats": [round(b, 3) for b in score.beats(c)]}
    try:
        import fx
        c.c["derived"] = fx.derived(c)
    except ImportError:
        pass
    return c


def signature(name, c, ns):
    if name in INST:
        q = [(n.t, n.d, n.m, n.v, n.art, n.dyn, n.prev, n.gl, n.vow) for n in ns.get(name, [])]
        return hashlib.md5((src("dsp", "instr") + repr(q) + str(c.total)).encode()).hexdigest()
    q = [c.c["shots"], c.c["events"], c.c["wheel_rps"], c.c["wing_hz"], c.c.get("derived"), c.total]
    return hashlib.md5((src("dsp", "fx") + repr(q)).encode()).hexdigest()


def render(names, c):
    import numpy as np, score
    ns = score.notes(c)
    for k in names:
        t = time.time()
        sg = signature(k, c, ns)
        if k in INST:
            import instr
            x = instr.render(k, ns.get(k, []), c.total)
        else:
            import fx
            x = fx.render(k, c)
        np.save(os.path.join(CACHE, k + ".npy"), x.astype(np.float32))
        open(os.path.join(CACHE, k + ".md5"), "w").write(sg)
        print(f"{k}: {time.time() - t:.1f}s peak {20 * np.log10(abs(x).max() + 1e-9):.1f} dB", flush=True)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--cues", default=cu.CUES)
    a.add_argument("--set", nargs="*", default=[])
    a.add_argument("--out")
    a.add_argument("--only", nargs="*")
    a.add_argument("--jobs", type=int, default=2)
    for f in ("init", "from-shots", "mix-only", "stems", "force", "worker", "no-report", "status"):
        a.add_argument("--" + f, action="store_true")
    a = a.parse_args()
    for d in ("cache", "stems", "report"):
        os.makedirs(os.path.join(cu.AUDIO, d), exist_ok=True)
    if a.init or not os.path.exists(a.cues):
        c = cu.Cues.__new__(cu.Cues)
        c.path, c.c = a.cues, cu.new()
        c.save()
    if a.worker:
        return render(a.only, load_cues(a.cues))
    if not a.status:  # one render at a time per output folder; released by the system when this process ends
        import msvcrt
        main.lock = open(os.path.join(CACHE, "make.lock"), "w")
        try:
            msvcrt.locking(main.lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            sys.exit("another make.py is already writing to this folder: wait for it, or use --out")
    c = cu.Cues(a.cues)
    if a.from_shots:
        for s, n in zip(c.c["shots"], cu.parse_shots()):
            assert s["id"] == n["id"], "shot ids differ from SHOTS.md, use --init"
            s["dur"] = n["dur"]
        c.save()
    for x in a.set:
        k, v = x.split("=")
        c.S[k]["dur"] = float(v)
    if a.set:
        c.save()
    c = load_cues(a.cues)
    c.save()
    import score
    ns = score.notes(c)

    def stale(k):
        p = os.path.join(CACHE, k + ".md5")
        return a.force or not os.path.exists(p) or open(p).read() != signature(k, c, ns)
    if a.status or not a.mix_only:
        want = a.only or [k for j in JOBS for k in j]
        jobs = [[k for k in j if k in want and stale(k)] for j in JOBS]
        jobs = [j for j in jobs if j]
        if a.status:
            return print("stale:", jobs)
        print(f"{c.end:.2f} s of picture, {len(jobs)} jobs to render", flush=True)
        run, t0 = [], time.time()
        while jobs or run:
            while jobs and len(run) < a.jobs:
                run.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), "--worker", "--cues", a.cues, "--only", *jobs.pop(0)]))
            for p in run[:]:
                if p.poll() is not None:
                    run.remove(p)
                    if p.returncode:
                        sys.exit(f"a stem failed (code {p.returncode})")
            time.sleep(.2)
        print(f"stems ready after {time.time() - t0:.0f} s", flush=True)
    if a.stems or a.only and not a.mix_only:
        return
    import mix
    mix.build(c)
    if not a.no_report:
        import report
        report.build(c)


if __name__ == "__main__":
    main()
