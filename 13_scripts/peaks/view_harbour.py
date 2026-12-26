import bpy
from lcd import core as C, mat as M, look as L
from peaks import harbour as HB, kit as K
a = C.args(); out = a[0]; which = a[1].split(','); C.reset(); L.settings('CYCLES', samples=int(a[2]) if len(a) > 2 else 24, pct=int(a[3]) if len(a) > 3 else 50); h = HB.load(); HB.world(); L.comp(); HB.standin_sub(); cam = L.cam(lens=50); mb = K.MB(1); [mb.lathe([(0, 0), (.17, .02), (.2, .4), (.13, .62), (.05, .66), (.16, .72), (.18, .85), (.12, 1.), (0, 1.05)], M.P('paint_green', suffix='si'), n=16, c=tuple(h[k].location)) for k in ('MARK_pip_plank',)]; mb.out('STANDIN_pip'); HB.snowfall(cam); q = HB.CAM
SH = dict(S14a=(*q['a'], 50, 2., h['MARK_lantern'].location), S14b=(*q['a'], 50, 2., h['MARK_hatch'].location), S14c=(*q['b'], 50, 2., h['MARK_hatch'].location), wide=((9, -13, 6), (0, 9, 2), 28, 0, None), high=((22, -26, 22), (0, 14, 0), 30, 0, None))
for w in which:
    l, t, f, fs, fo = SH[w]; cam.data.lens = f; L.aim(cam, l, t); cam.data.dof.use_dof = bool(fs)
    if fs: cam.data.dof.aperture_fstop = fs; cam.data.dof.focus_distance = (fo - cam.location).length
    L.shoot(f'{out}/{w}.png')
