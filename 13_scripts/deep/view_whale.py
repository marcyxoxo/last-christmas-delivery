import bpy, sys, numpy as np, math
from lcd import core as C, mat as M, look as L
a = C.args(); pre, pct, sm, cams = a[0], int(a[1]), int(a[2]), a[3].split(','); C.reset(); L.settings('CYCLES', pct=pct, samples=sm)
C.load('04_environments/deep/whale.blend', ['WHALE'], link_=False); bpy.context.scene.collection.children.link(bpy.data.collections['WHALE']); r = bpy.data.objects['WHALE_ROOT']
L.world('#5fd0c5', '#0e4a55', '#06202c', .7); L.light('AREA', 'k', (-6, -8, 14), (0, 0, 0), 2600, '#bff5ec', 7.); L.light('AREA', 'f', (-14, -2, -4), (0, 0, 0), 600, '#2f8f98', 6.); L.light('AREA', 'warm', (-8.5, -7.6, -.8), (-1.5, -4.3, -.6), 60, '#ffb060', .9)
e = bpy.data.objects['MARK_WHALE_eye_R']; bpy.context.view_layer.update(); q = np.array(e.matrix_world.translation); C.log('eye', q.round(2))
CAM = dict(side=((-19, -4, 1.5), (0, .3, -.4), 38, 1), front=((-9, -15, -1.5), (-.5, -2.5, -.6), 38, 40), eye=(tuple(q + (-2.4, -.6, .15)), tuple(q), 60, 1), eyew=(tuple(q + (-4.6, -1.2, .2)), tuple(q + (0, .1, -.1)), 40, 1), below=((-10, -9, -8), (0, 0, -.5), 35, 90), blink=(tuple(q + (-2.4, -.6, .15)), tuple(q), 60, 1), lid=(tuple(q + (-1.1, -.5, .1)), tuple(q), 60, 1))
L.comp()
for c in cams: p, t, l, f = CAM[c]; r['blink'] = 1. if c == 'blink' else 0.; r['blink_auto'] = 0.; r.update_tag(); L.cam('cam_' + c, p, t, l, fstop=4 if c in ('eye',) else None); L.shoot(f'{C.ROOT}/11_preview_renders/deep/{pre}_{c}.png', f)
