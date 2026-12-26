"""run.py gpu -- -P view_deep.py -- prefix pct samples shot,shot   (s16 s16b s17 s18out s18in eye)"""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from deep import kit as K, deep as D, sub as S, anim as A
a = C.args(); pre, pct, sm, shots = a[0], int(a[1]), int(a[2]), a[3].split(','); C.reset(); L.settings('CYCLES', pct=pct, samples=sm); cave = 's17' in shots[0]
s = S.load(interior=any(x in ('s18in', 's18out') for x in shots), ice=False); h = D.load('cave' if cave else 'open', whale=not cave, far=0 if cave else 2); L.comp(); r = s['root']; D.sub_lights(r, cave=cave); A.key(r, 'prop', [(1, 0.), (100, 6.)], 'LINEAR'); w = h['whale']; C.log('tris', K.tris(bpy.context.scene.collection))
for q in shots:
    if q == 's16': c0, t0, l, c1, t1, n = D.shot(16, r, h); f = 40; k = f / n; w.location = (30, 34, -12); w.rotation_euler = (0, 0, 1.5); D.bubbles_at(s['marks']['MARK_vent_R19'] if 'MARK_vent_R19' in s['marks'] else s['marks']['MARK_window_R'], 150, wind=(-3.2, 0, 0), name='b1'); D.bubbles_at(s['marks']['MARK_prop'], 220, 3., .7, .5, (-3.2, 0, 0), 'b2'); L.cam('c16', [a_ + (b - a_) * k for a_, b in zip(c0, c1)], [a_ + (b - a_) * k for a_, b in zip(t0, t1)], l)
    if q == 's17': c0, t0, l, c1, t1, n = D.shot(17, r, h); f = 30; k = f / n; D.bubbles_at(s['marks']['MARK_prop'], 220, 3., .7, .5, (-3.6, 0, 0), 'b2'); L.cam('c17', [a_ + (b - a_) * k for a_, b in zip(c0, c1)], [a_ + (b - a_) * k for a_, b in zip(t0, t1)], l)
    if q in ('s18out', 's18in', 'whale'):
        D.part_fish(h, r); [r.driver_remove(p) for p in ()]; r.animation_data_clear(); r.location = (0, 0, -12); r.rotation_euler = (0, 0, math.pi / 2); f = 40; w.location = (5.6, -7.2, -11.6); w.rotation_euler = (0, 0, math.pi / 2); bpy.context.view_layer.update()
        if q == 's18out': L.cam('c18', (-.6, -6.6, -12.3), (.62, -1.9, -12.45), 40)
        if q == 's18in': D.shot(18, r, h); f = 62; L.cam('c18i', (.10, .35, -12.22), (.61, -2.4, -12.47), 30)
        if q == 'whale': w.location = (4, 10, -12); L.cam('cw', (-6, -14, -15), (3, 9, -11.5), 30)
    L.shoot(f'{C.ROOT}/11_preview_renders/deep/{pre}_{q}.png', f)
