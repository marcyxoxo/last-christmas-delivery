"""Moving test with motion blur: S01 view and the S06 departure, keyed the way a shot script would do it."""
import bpy
from lcd import core as C, look as L
from rail import workshop as WS, loco
C.reset(); L.settings('CYCLES', samples=20, pct=50, mb=True); w = WS.load(); WS.clock(w, -24, 120, 6.); WS.shut(w, 1, 20); WS.depart(w, 1, 72, 13.); L.comp(); R = lambda n: C.path('11_preview_renders', 'rail', n + '.png')
L.cam('a', *WS.CAMS['s01_start']); L.shoot(R('m1_s01_mb'), 30.4); C.log('t', round(w['root']['t'], 3), 'dist', round(w['train']['train']['dist'], 3))
L.cam('b', (-5.2, -41.5, .62), (1.5, -38.5, 1.5), 32); L.shoot(R('m1_s06_mb'), 48.3); C.log('dist', round(w['train']['train']['dist'], 3))
L.cam('d', (-3.6, -66.5, .5), (1.8, -63., 1.4), 30); L.shoot(R('m1_s06_eng'), 60.3)
