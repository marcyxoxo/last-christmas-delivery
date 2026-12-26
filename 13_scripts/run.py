"""Machine queue. EVERY Blender job goes through this.
  python run.py gpu [--max 300] [--need 2.0] -- <blender args>     one at a time, takes the shared GPU lock
  python run.py cpu [--max 120] [--need 1.2] -- <blender args>     two at a time, no GPU use
Prints only lines that start with a tag in --show, plus errors, and the wall time."""
import sys, os, time, subprocess, re, argparse, ctypes
B = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
LD = os.path.join(ROOT, '13_scripts', '.locks'); os.makedirs(LD, exist_ok=True)
SHARED = os.path.join(LD, "shared_gpu")   # point this at a common file if several projects share one GPU
class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('tp', 'ap', 'tpf', 'apf', 'tv', 'av', 'ev')]
def mem():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap / 2**30, m.apf / 2**30
def alive(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h: return False
    c = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(c)); ctypes.windll.kernel32.CloseHandle(h); return c.value == 259
def take(p):
    try:
        f = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f, f'lastchristmas {os.getpid()} {time.strftime("%F %T")}'.encode()); os.close(f); return True
    except FileExistsError:
        try:
            t = open(p).read().split()
            if t and t[0] == 'lastchristmas' and not alive(int(t[1])): os.remove(p)
        except Exception: pass
        return False
def drop(p):
    try:
        if open(p).read().startswith(f'lastchristmas {os.getpid()} '): os.remove(p)
    except Exception: pass
def main():
    i = sys.argv.index('--'); a = argparse.ArgumentParser()
    a.add_argument('kind', choices=['gpu', 'cpu']); a.add_argument('--max', type=int, default=300); a.add_argument('--need', type=float); a.add_argument('--show', default='')
    o = a.parse_args(sys.argv[1:i]); need = o.need or (2.0 if o.kind == 'gpu' else 1.2)
    slots = [os.path.join(LD, 'gpu')] if o.kind == 'gpu' else [os.path.join(LD, 'cpu0'), os.path.join(LD, 'cpu1')]
    held = []; t0 = time.time(); said = 0; lead = o.kind == 'gpu' and any('film/make.py' in q.replace('\\', '/') for q in sys.argv); fast = lead and 'test' in sys.argv; pf = os.path.join(LD, ('now_%d' if fast else 'prio_%d') % os.getpid())   # film shots go first, short test frames between two shots
    def ahead(kinds=('prio_', 'now_')):
        for f in os.listdir(LD):
            if f.startswith(kinds) and int(f.split('_')[1]) != os.getpid():
                if alive(int(f.split('_')[1])): return True
                try: os.remove(os.path.join(LD, f))
                except OSError: pass
        return False
    if lead: open(pf, 'w').close()
    try:
        while not held:
            if o.kind == 'gpu' and not lead and ahead(): time.sleep(2); continue
            if lead and not fast and ahead(('now_',)): time.sleep(2); continue
            for s in slots:
                if take(s): held.append(s); break
            else: time.sleep(1)
        if o.kind == 'gpu':
            while not take(SHARED):
                if time.time() - said > 60: print('WAIT shared GPU lock:', open(SHARED).read().strip() if os.path.exists(SHARED) else '-', flush=True); said = time.time()
                time.sleep(3)
            held.append(SHARED)
        while mem()[0] < need:
            if time.time() - said > 60: print('WAIT free RAM %.1f GB < %.1f' % (mem()[0], need), flush=True); said = time.time()
            time.sleep(3)
        w = time.time() - t0; t1 = time.time()
        env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, '13_scripts'), PYTHONIOENCODING='utf-8')
        p = subprocess.Popen([B, '-b', '--factory-startup', '-Y', '--python-use-system-env', '--python-exit-code', '3'] + sys.argv[i + 1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True, encoding='utf-8', errors='replace')
        import threading; dead = []
        tm = threading.Timer(o.max, lambda: (dead.append(1), p.kill())); tm.start()
        rx = re.compile(r'^(LCD|\s*File ".*13_scripts|Traceback|\w*Error|\s*raise|.*(out of memory|Out of memory|CUDA error|OPTIX_ERROR|failed to))' + (('|^(' + o.show + ')') if o.show else ''))
        for l in p.stdout:
            if rx.search(l): print(l.rstrip()[:600], flush=True)
        p.wait(); tm.cancel()
        print('RUN %s exit=%s %.1fs wait=%.0fs%s' % (o.kind, p.returncode, time.time() - t1, w, ' KILLED at --max' if dead else ''), flush=True)
        sys.exit(p.returncode if not dead else 9)
    finally:
        for h in reversed(held): drop(h)
        if lead and os.path.exists(pf): os.remove(pf)
main()
