import bpy
from lcd import core as C, mat as M, look as L
from peaks import peaks as PK, kit as K
a = C.args(); out = a[0]; which = a[1].split(','); C.reset(); L.settings('CYCLES', samples=int(a[2]) if len(a) > 2 else 24, pct=int(a[3]) if len(a) > 3 else 50); h = PK.load(); PK.world(); L.comp(); cam = L.cam(lens=35); at = lambda s, d, z, b=False: tuple(PK.at([s], [d], [z], b)[0]); r = PK.avalanche(1, 0., 8.); last = None
def train(s, b=False):
    global last
    if last: bpy.data.batch_remove([o for o in C.coll('STANDIN').objects])
    last = PK.standin(s, branch=b); e = C.empty('veh', c=C.coll('STANDIN')); e.matrix_world = PK.matrix(s, b); return e
for w in which:
    if w.startswith('av'): t = float(w[2:]) / 10; s = 388 + 13 * t; train(s); L.aim(cam, at(s - 19, 1.6, 6.9), at(486, 9, 7)); cam.data.lens = 35; L.shoot(f'{out}/{w}.png', 1 + t * 24)
    if w == 'S09': e = train(262); PK.plough_spray(e, at=(0, -.6, .1)); PK.wheel_spray(e, [1 + 1.3 * i for i in range(8)]); PK.snowfall(cam); L.aim(cam, at(266.5, -4.4, .75), at(256.5, .4, 1.5)); cam.data.lens = 24; L.shoot(f'{out}/S09.png', 30)
    if w == 'S13b': train(446, True); L.aim(cam, (386, -12.7, 11), (560, -118, -26)); cam.data.lens = 32; L.shoot(f'{out}/S13b.png', 190)
    if w == 'S13c': train(452, True); L.aim(cam, (366, 9, 25), (560, -100, -26)); cam.data.lens = 32; L.shoot(f'{out}/S13c.png', 190)
    if w == 'S13a': train(436, True); L.aim(cam, at(462, -40, -2, True), at(434, 14, 2)); cam.data.lens = 32; L.shoot(f'{out}/S13a.png', 190)
    if w == 'side': L.aim(cam, at(420, -70, 25), at(490, 20, 12)); cam.data.lens = 28; L.shoot(f'{out}/side.png', 1 + 2.4 * 24)
