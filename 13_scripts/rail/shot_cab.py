"""Cab stills: args = prefix, samples, pct, views."""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from rail import loco, kit as K
a = C.args(); pre, smp, pct, views = a[0], int(a[1]), int(a[2]), a[3:]; C.reset(); L.settings('CYCLES', samples=smp, pct=pct, mb=False); h = loco.cab(); h['root']['t'] = 1.3
k = K.Kit('standin'); g = K.paint('standin', '#7a7f8a', stroke=14)
def cap(x, y, ht, r): k.add(g, K.lathe([(0, 0), (r * .7, .02), (r, r * .5), (r, ht - r), (r * .8, ht - r * .4), (r * .45, ht - r * .08), (0, ht)], 24), K.TR((x, y, 0)), smooth=180)
cap(.42, .10, 1.78, .27); cap(-.40, .42, 1.05, .17); k.done()
L.world('#22386e', '#6f7fb8', '#1a2440', 1.1); L.light('AREA', 'moonL', (3.2, -.6, 2.2), (0, -.2, 1.), 120, '#8fb0ff', 1.6); L.light('AREA', 'moonR', (-3.2, -.6, 2.2), (0, -.2, 1.), 90, '#8fb0ff', 1.6)
V = dict(rear=((.05, 2.55, 1.50), (0, -.5, 1.02), 27, ('CAB_REAR',)), side=((-3.3, .75, 1.25), (.05, .02, 1.0), 36, ('CAB_WALL_R',)), pip=((-.75, 1.35, 1.15), (.25, -.2, 1.25), 34, ('CAB_REAR',)), back=((.25, -.55, 1.45), (-.1, 1.2, .85), 24, ()), dials=((.1, .75, 1.35), (0, -.7, 1.1), 40, ()))
L.comp()
for v in views:
    p, t, f, hid = V[v]
    for n in ('CAB_REAR', 'CAB_WALL_L', 'CAB_WALL_R', 'CAB_ROOF'): bpy.data.objects[n].hide_render = n in hid
    L.cam('c_' + v, p, t, f); L.shoot(C.path('11_preview_renders', 'rail', f'{pre}_{v}.png'))
