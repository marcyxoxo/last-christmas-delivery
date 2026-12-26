"""Workshop stills: args = prefix, samples, pct, [haze=..], view names (workshop.CAMS). Elf capsules stand in for characters here only."""
import bpy, math, sys, numpy as np, time
from lcd import core as C, mat as M, look as L
from rail import workshop as WS, kit as K
a = C.args(); pre, smp, pct = a[0], int(a[1]), int(a[2]); o = dict(q.split('=') for q in a[3:] if '=' in q); views = [q for q in a[3:] if '=' not in q]; C.reset(); L.settings('CYCLES', samples=smp, pct=pct, mb=False); t = time.time(); w = WS.load(haze=float(o.get('haze', 1))); w['root']['t'] = float(o.get('t', 7.3)); C.log('loaded', round(time.time() - t, 1)); w['train']['train']['door_rear'] = .6
if 'exp' in o: bpy.context.scene.view_settings.exposure = float(o['exp'])
if 'moon' in o: w['obj']('RAIL_L_moon').data.energy = float(o['moon'])
k = K.Kit('standin'); g = [K.paint(f'standin{i}', c, stroke=14) for i, c in enumerate(('#7d8f5a', '#a0523c', '#4f7f8c', '#b0894a'))]; sk = K.paint('standin_skin', '#e0a27e', stroke=20)
def cap(m, h, mt): r = h * .17; k.add(mt, K.lathe([(0, 0), (r * .6, .01), (r * .9, h * .2), (r * .8, h * .5), (r * .5, h * .62)], 16), m, smooth=180); k.add(sk, K.sph(r * 1.05, 14, 10), m @ K.TR((0, 0, h * .78)), smooth=180); k.add(mt, K.lathe([(r * 1.1, h * .82), (r * .8, h * 1.0), (r * .1, h * 1.2), (0, h * 1.2)], 14), m, smooth=60)
pb = w['marks']['MARK_pip_bench'].location; cap(K.TR(tuple(pb)), 1.05, g[0])
for i, e in enumerate(w['elves']): cap(K.TR(e['loc'], (0, 0, e['rot'])), .9 + .3 * ((i * 7) % 10) / 10, g[i % 4])
if 's06' in ' '.join(views): cap(K.TR((.6, -37.4, 0), (.2, 0, 0)), 1.05, g[0])
k.done(); q = K.Kit('hero'); rd = K.paint('hero_red', '#b01f22', stroke=20); gd = K.paint('hero_gold', '#c8963a', stroke=20, rough=.35); from rail import gifts as G; m = K.TR(tuple(w['marks']['MARK_chute_present'].location), (0, 0, .2)); q.add(rd, K.box(.27, .27, .21, (0, 0, .105)), m, bevel=.006, tint=1.); G.cross(q, gd, .27, .27, .21, .05, m); G.bow(q, gd, m @ K.TR((0, 0, .21)), .11, .05, 2, 2, 1); q.done()
L.comp(); t = time.time()
for v in views:
    p, tg, f = WS.CAMS[v]; L.cam('c_' + v, p, tg, f, fstop=2.8 if v in ('s03', 's04') else (4. if v == 's02' else None)); L.shoot(C.path('11_preview_renders', 'rail', f'{pre}_{v}.png'))
for v in [q for q in o.get('hd', '').split(',') if q]: L.settings('CYCLES', samples=48, pct=100, mb=False); L.comp(); bpy.context.scene.camera = bpy.data.objects.get('c_' + v) or L.cam('c_' + v, *WS.CAMS[v]); L.shoot(C.path('11_preview_renders', 'rail', f'{pre}_{v}_hd.png'))
