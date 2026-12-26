"""Full-size timing: one hero frame per set at 1080p, 48 samples. args: outdir set"""
import bpy
from lcd import core as C, look as L
a = C.args(); out, w = a[:2]; C.reset(); L.settings('CYCLES', samples=48, pct=100); L.comp(); cam = L.cam(lens=28)
if w == 'peaks':
    from peaks import peaks as PK; h = PK.load(); PK.world(); at = lambda s, d, z: tuple(PK.at([s], [d], [z])[0]); PK.snowfall(cam); PK.standin(80); L.aim(cam, (84, -84, 27), (118, 120, -24)); L.shoot(out + '/HERO_S08.png', 40); r = PK.avalanche(1, .6, 8.); [bpy.data.objects.remove(o) for o in list(C.coll('STANDIN').objects)]; PK.standin(410); cam.data.lens = 35; L.aim(cam, at(391, 1.6, 6.9), at(486, 9, 7)); L.shoot(out + '/HERO_S11.png', 53)
elif w == 'harbour':
    from peaks import harbour as HB; h = HB.load(); HB.world(); HB.standin_sub(); HB.snowfall(cam); cam.data.lens = 50; L.aim(cam, *HB.CAM['a']); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2; cam.data.dof.focus_distance = (h['MARK_lantern'].location - cam.location).length + .1; L.shoot(out + '/HERO_S14.png', 10)
else:
    from peaks import village as VG; h = VG.load(); VG.world(); VG.snowfall(cam); cam.data.lens = 30; L.aim(cam, *VG.CAMS['S26']['b']); L.shoot(out + '/HERO_S26.png', 30); VG.footprints(VG.steps(h)); cam.data.lens = 35; L.aim(cam, *VG.CAMS['S27']['b']); L.shoot(out + '/HERO_S27.png', 30)
