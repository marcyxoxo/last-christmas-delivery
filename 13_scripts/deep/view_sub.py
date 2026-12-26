"""Stills of the submarine. run.py gpu -- -P view_sub.py -- out_prefix pct samples cam,cam"""
import bpy, sys, numpy as np, math
from lcd import core as C, mat as M, look as L
from deep import kit as K, hull as H
a = C.args(); pre, pct, sm, cams = a[0], int(a[1]), int(a[2]), a[3].split(','); C.reset(); L.settings('CYCLES', pct=pct, samples=sm)
C.load('05_vehicles/sub/sub.blend', ['SUB_EXT'], link_=False); e = bpy.data.collections['SUB_EXT']; bpy.context.scene.collection.children.link(e); root = bpy.data.objects['SUB_ROOT']
mode = 'harbour'
v = np.array([(x, y) for x in np.linspace(-60, 60, 240) for y in np.linspace(-60, 60, 240)]); z = .05 * C.fbm(v, .35, 4) + .03 * C.fbm(v, 1.5, 3)
sea = M.paint('sea', '#0d2a38', shade='#050f1c', light='#2f6a78', stroke=1.2, rough=.08, bump=.3, edge=0, spec=.8); v2, f = K.grid(np.c_[v, z].reshape(240, 240, 3), flip=False); o = K.raw('sea', v2, f, mat=sea); C.finish(o, 0, 2, 180)
L.world('#0d1a3a', '#3a5078', '#101828', .55); L.light('AREA', 'moon', (-14, -10, 14), (0, 0, 0), 2600, '#9fc0ff', 5.); L.light('AREA', 'lan', (-7, 3.5, 4.5), (0, 0, .8), 900, '#ffb060', 1.2); L.light('AREA', 'rim', (12, 6, 8), (0, 0, 1), 1500, '#7a9cff', 4.); L.light('AREA', 'fr', (-4, -14, 3), (0, -4, 0), 500, '#ffc080', 1.5)
CAM = dict(side=((-15, -9.5, 2.6), (0, -.3, .35), 38), front=((-5.5, -13.5, 1.6), (0, -3.5, .2), 38), hatch=((-3.4, -2.2, 4.4), (0, .6, 2.45), 42), stern=((-8, 12, 2.6), (0, 3.2, .3), 38), close=((-4.6, -3.2, .9), (-1.8, -1.6, .1), 35), low=((-9, -11, -3.2), (0, -1, -.6), 32), window=((-6, -1.5, -.2), (-2, -.6, -.4), 45), under=((-11, -8, -3), (0, -.3, -.3), 30))
L.comp(); root['hatch'] = .0
for c in cams:
    p, t, l = CAM[c]; root['hatch'] = 1. if c == 'hatch' else 0.; o.hide_render = c in ('low', 'under', 'window'); root.update_tag(); L.cam('cam_' + c, p, t, l, fstop=4. if c in ('close', 'hatch') else None); L.shoot(f'{C.ROOT}/11_preview_renders/deep/{pre}_{c}.png', 1)
