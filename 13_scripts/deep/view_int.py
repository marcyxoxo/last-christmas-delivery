"""run.py gpu -- -P view_int.py -- prefix pct samples cam,cam"""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from deep import kit as K, sub as S, anim as A, deep as D
a = C.args(); pre, pct, sm, shots = a[0], int(a[1]), int(a[2]), a[3].split(','); C.reset(); L.settings('CYCLES', pct=pct, samples=sm); s = S.load(exterior=False, interior=True, light=True); h = s['int']; L.world('#5fd0c5', '#1c7f86', '#0a3440', .5); L.comp(); h['strap'] = .0; h['pressure'] = .6
CAM = dict(s15=((.35, 1.25, 1.62), (-.10, -3.2, 1.02), 24), s15b=((-.25, -.2, 1.5), (.9, -2.9, 1.15), 26), rack=((.75, -1.6, 1.45), (-1.3, -2.45, 1.05), 32), win=((.95, -.1, 1.45), (-1.5, -.75, .98), 30), rear=((.0, -3.3, 1.5), (-.05, 1.6, 1.05), 24), helm=((.55, -2.4, 1.6), (-.05, -4.4, 1.1), 32), chart=((-.35, .1, 1.7), (1.25, -.7, .85), 32))
st = M.paint('stand', '#7a5a4a', stroke=12)
if 'stand' in a:
    for n, ht in (('MARK_captain', 1.92), ('MARK_lanky', 1.82), ('MARK_stout', 1.62), ('MARK_pip', 1.05)): o = K.raw('st', *K.lathe([(.15, 0), (.19, ht * .4), (.17, ht * .72), (.05, ht * .8), (.12, ht * .9), (0, ht)], 20), None, st); C.finish(o, 0, 2, 60); o.location = s['marks'][n].location
for q in shots: p, t, l = CAM[q]; L.cam('c' + q, p, t, l); L.shoot(f'{C.ROOT}/11_preview_renders/deep/{pre}_{q}.png', 30)
