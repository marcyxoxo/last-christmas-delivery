import bpy, sys, numpy as np
from lcd import core as C, mat as M, look as L
from peaks import peaks as PK, kit as K
a = C.args(); out = a[0]; which = a[1].split(','); C.reset(); L.settings('CYCLES', samples=int(a[2]) if len(a) > 2 else 24, pct=int(a[3]) if len(a) > 3 else 50); h = PK.load(); PK.world(); L.comp(); cam = L.cam(lens=28); tr = None; at = lambda s, d, z, b=False: tuple(PK.at([s], [d], [z], b)[0])
SH = dict(S08a=(20, 0, at(62, -40, 9), at(6, 0, 1), 28), S08b=(80, 0, (84, -84, 27), (118, 120, -24), 28), S09=(262, 0, at(264.5, -3.9, .55), at(256, .5, 1.35), 24), S11=(392, 0, at(372, 1.5, 6.6), at(480, 7, 5), 35), S13a=(418, 1, at(448, -46, 2, True), at(452, 30, 2), 32), S13b=(446, 1, at(392, -24, 10), at(560, -34, -18), 32), S11b=(400, 0, at(382, 2.5, 7.5), at(486, 6, 4), 35), top=(60, 0, (330, -560, 420), (330, 160, 0), 30), up=(60, 0, (70, -20, -38), (100, 330, 10), 28))
for w in which:
    s, b, l, t, f = SH[w]
    if tr: bpy.data.batch_remove([o for o in C.coll('STANDIN').objects])
    tr = PK.standin(s, branch=bool(b)); cam.data.lens = f; L.aim(cam, l, t); L.shoot(f'{out}/{w}.png')
