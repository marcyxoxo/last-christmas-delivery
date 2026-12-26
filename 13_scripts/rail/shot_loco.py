"""Test stills of the train: args = out prefix, samples, pct, view names."""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from rail import loco, kit as K
a = C.args(); pre, smp, pct, views = a[0], int(a[1]), int(a[2]), a[3:]; C.reset(); L.settings('CYCLES', samples=smp, pct=pct, mb=False); h = loco.load(); h['train']['dist'] = 1.3
k = K.Kit('track'); sn = M.P('snow'); wd = K.mt('wood_dark'); st = K.mt('steel')
for i in range(-14, 48): k.add(wd, K.box(2.3, .24, .16, (0, i * .7, -.23)), bevel=.02)
for s in (1, -1): k.add(st, K.sweep([(s * .62, -40, 0), (s * .62, 40, 0)], [(-.035, 0), (.035, 0), (.035, -.03), (.012, -.05), (.012, -.12), (.06, -.15), (-.06, -.15), (-.012, -.12), (-.012, -.05), (-.035, -.03)]))
k.done(); g = np.array([(x, y) for x in np.linspace(-12, 12, 90) for y in np.linspace(-40, 45, 220)]); z = -.16 - .05 + .10 * C.fbm(g, .9, 4) + .25 * C.smoothstep(1.6, 6, np.abs(g[:, 0])); C.mesh('snow', np.c_[g, z], [(i * 220 + j, (i + 1) * 220 + j, (i + 1) * 220 + j + 1, i * 220 + j + 1) for i in range(89) for j in range(219)], mat=sn, smooth=180)
L.world('#1c2e5a', '#8a7fa0', '#1a2440', .9, glow_='#f0997a', glow_dir=(-1, -.4, .06), glow_pow=.9); L.light('SUN', 'sun', (0, 0, 9), power=1.6, col='#ffb08a', size=4, rot=(math.radians(78), 0, math.radians(-62))); L.light('AREA', 'fill', (-9, -9, 7), (0, 0, 1.5), 500, '#7fa0e0', 6)
V = dict(es1=((-4.5, 19.6, 2.6), (0, 19.0, 2.3), 35), es2=((-4.5, 24.5, 2.6), (0, 20.0, 2.3), 35), front=((-6.2, -10.5, 1.9), (0, -1.6, 2.0), 35), side=((-6.8, -1.4, 1.2), (0, -1.0, 1.45), 32), gear=((-3.6, -1.9, .8), (-.6, -.7, .95), 35), face=((-1.6, -8.4, 2.1), (0, -3.4, 2.0), 50), tender=((-6., 6., 2.7), (0, 5.2, 1.8), 40), carr=((-8.5, 13., 2.6), (0, 11.9, 2.2), 32), end=((-4.6, 29.4, 2.2), (0, 23.8, 2.0), 40), grip=((-2.6, 26.6, 2.1), (-1.0, 24.2, 1.8), 50), all=((-19, -12, 6.5), (0, 8, 1.6), 30), top=((-9, -5, 8.), (0, -1, 2), 35))
L.comp()
for v in views: p, t, f = V[v]; L.cam('c_' + v, p, t, f); L.shoot(C.path('11_preview_renders', 'rail', f'{pre}_{v}.png'))
