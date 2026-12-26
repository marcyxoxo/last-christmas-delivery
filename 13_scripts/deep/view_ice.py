"""run.py gpu -- -P view_ice.py -- prefix pct samples shot,shot   (s19 s19b s20 s21 s22 wide)"""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from deep import kit as K, icestation as I, sub as S, anim as A
a = C.args(); pre, pct, sm, shots = a[0], int(a[1]), int(a[2]), a[3].split(','); C.reset(); L.settings('CYCLES', pct=pct, samples=sm); s = S.load(); h = I.load(); L.comp(); C.log('tris', K.tris(bpy.context.scene.collection)); r = s['root']
CAM = dict(s19=((-22, -7.0, 1.5), (-11.6, 8, 2.0), 30, 26), s19b=((-21, -6.5, 1.5), (-11.4, 8, 1.7), 30, 56), s20=((-5.6, -3.6, 1.45), (-1.0, 5.4, 1.35), 40, 60), s21=((9.5, -6.5, 1.2), (15.5, 3.5, 1.3), 40, 60), s22=((96, -11, .8), (104, 2, 2.2), 28, 60), wide=((-32, -24, 9), (4, 12, 1), 28, 60))
if any(x.startswith('s19') for x in shots): I.surface(h, r, 1, 60)
else: I.settled(h, r)
if any(x in ('s20', 's21', 's22') for x in shots):
    st = M.paint('stand', '#b06a4a', stroke=12)
    for n, ht in (('MARK_sailor', 1.62), ('MARK_courier', 1.74), ('MARK_pip', 1.05), ('MARK_horse_1', 1.6), ('MARK_horse_2', 1.6)): o = K.raw('st', *K.lathe([(.16, 0), (.2, ht * .4), (.17, ht * .72), (.05, ht * .8), (.12, ht * .9), (0, ht)], 20), None, st); C.finish(o, 0, 2, 60); o.location = h['marks'][n].location
for q in shots: p, t, l, f = CAM[q]; L.cam('c' + q, p, t, l); L.shoot(f'{C.ROOT}/11_preview_renders/deep/{pre}_{q}.png', f)
