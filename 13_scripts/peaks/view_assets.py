import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from peaks import kit as K, props as Q
a = C.args(); s = C.reset(); L.settings('CYCLES', samples=24, pct=50); m = Q.mats(); c = C.coll('t'); 
for i, o in enumerate(Q.pine_set(m, c)): o.location = (-14 + i * 4.6, 14 + 3 * (i % 2), 0); C.log(o.name, len(o.data.polygons))
for i, sd in enumerate((1, 2, 5, 8)): o = Q.house('h%d' % sd, sd, m, c); o.location = (-18 + i * 12.5, 0, 0); o.rotation_euler[2] = .35; C.log(o.name, len(o.data.polygons), list(o['size']))
ch = Q.church('ch', 3, m, c); ch.location = (30, 20, 0); C.log('church', len(ch.data.polygons)); rk = K.rock('r', 4, M.P('rock'), m['snow'], c=c); rk.location = (-4, -8, .4); lp = Q.lamp_post('lp', m, c); lp.location = (2, -8, 0)
mb = K.MB(1); g = np.linspace(-60, 60, 60); X, Y = np.meshgrid(g, g, indexing='ij'); mb.grid(np.stack([X, Y, .25 * C.fbm(np.c_[X.ravel(), Y.ravel()], .12, 3).reshape(X.shape) - .1], -1), m['snow'], flip=False); mb.out('gr', c)
L.world('#1b2c5c', '#c98a8e', '#1a2238', .7); L.light('SUN', 'k', (0, 0, 9), (6, 9, 0), 1.2, '#9db4ff', 20); L.light('SUN', 'r', (30, 20, 9), (0, 0, 0), 2., '#ff9a70', 3)
L.comp(); L.cam(loc=(2, -26, 6), target=(2, 4, 5), lens=26); L.shoot(a[0] + '/_assets_a.png'); L.cam(loc=(-10, -11, 3.2), target=(-16, 6, 5), lens=35); L.shoot(a[0] + '/_assets_b.png')
