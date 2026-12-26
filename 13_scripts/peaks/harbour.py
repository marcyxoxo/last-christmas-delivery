"""PEAKS harbour module for S14.  from peaks import harbour as HB;  h = HB.load();  HB.world()"""
import bpy, math
from lcd import core as C, mat as M, look as L
from . import kit as K
FILE = '04_environments/harbour/harbour.blend'
CAM = dict(a=((1.05, -5.7, 4.25), (1.15, 2.1, 2.78)), b=((2.75, -5.3, 4.0), (1.75, 2.1, 2.7)), lens=50, fstop=2., focus=('MARK_lantern', 'MARK_hatch'))
def load(link=True, light=True):
    """Harbour set. Returns collections and MARK_ empties. The hero lantern swings by itself (driven by the frame)."""
    n = ['HARBOUR'] + (['HARBOUR_LIGHT'] if light else []); cs = C.load(FILE, n, link_=link); h = dict(zip(n, cs)); [bpy.context.scene.collection.children.link(c) for c in cs]; h.update({o.name: o for o in cs[0].all_objects if o.name.startswith('MARK_')}); return h
def world(power=.8): return K.sky('HARBOUR_sky', top='#050d1c', mid='#0f2c40', low='#2a5564', glow='#3f7078', core='#7fa3a0', ground='#08141c', dir=(.55, .83), power=power, cloud=.7, cloud_lit='#6f95a0', cloud_dark='#12283a', stars=.9, height=.42, seed=4., moon=(.42, .80, .30), moon_pow=7.)
def snowfall(cam, n=2400, **k): return K.flakes('HARBOUR_snowfall', cam, n=n, **{'box': (12, 14, 8), 'vel': (-.5, .1, -.75), 'size': .010, **k})
def standin_sub(at=(2.35, 1.5, 0)):
    import numpy as np; mb = K.MB(1); g = M.P('copper', suffix='si'); y = np.linspace(-5.3, 6.05, 24); r = np.interp(y, [-5.3, -4.5, -3., -1., .5, 2., 3.5, 4.8, 5.6, 6.05], [1.6, 1.84, 1.985, 2., 1.93, 1.7, 1.28, .84, .56, .4]); mb.lathe([(0, -6.9)] + [(1.6 * math.sin(a), -5.3 - 1.6 * math.cos(a)) for a in (.4, .8, 1.2, 1.57)] + list(zip(r, y)) + [(0, 6.1)], g, n=32, R=K.eul(math.pi / 2, 0, 0) @ np.diag([1, 1, -1]), c=(0, 0, -.6)); mb.lathe([(.8, 1.2), (.75, 2.3), (.5, 2.5), (.43, 2.62), (.36, 2.6), (.36, 1.4)], g, n=28, c=(0, .6, 0)); mb.box((0, 0, 1.42), (1.4, 8, .16), M.P('wood', suffix='si')); return mb.out('STANDIN_sub', None, at)
