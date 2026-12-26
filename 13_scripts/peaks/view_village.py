import bpy
from lcd import core as C, mat as M, look as L
from peaks import village as VG, kit as K
a = C.args(); out = a[0]; which = a[1].split(','); C.reset(); L.settings('CYCLES', samples=int(a[2]) if len(a) > 2 else 24, pct=int(a[3]) if len(a) > 3 else 50); h = VG.load(); VG.world(); L.comp(); cam = L.cam(lens=30); VG.footprints(VG.steps(h)[:4]); mb = K.MB(1); mb.lathe([(0, 0), (.17, .02), (.2, .4), (.13, .62), (.05, .66), (.16, .72), (.18, .85), (.12, 1.), (0, 1.05)], M.P('paint_green', suffix='si'), n=16, c=tuple(h['MARK_roof_step_04'].location)); mb.out('STANDIN_pip'); VG.snowfall(cam); q = VG.CAMS
SH = dict(S26a=(*q['S26']['a'], 30), S26b=(*q['S26']['b'], 30), S27a=(*q['S27']['a'], 35), S27b=(*q['S27']['b'], 35), steps=((1.6, -1.3, 11.9), (-1.2, .1, 10.35), 40), hero=((-9, -17, 5.5), (0, 0, 6), 30))
for w in which: l, t, f = SH[w]; cam.data.lens = f; L.aim(cam, l, t); L.shoot(f'{out}/{w}.png')
