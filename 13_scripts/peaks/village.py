"""PEAKS final village module for S26 / S27.  from peaks import village as VG;  h = VG.load(roof=True);  VG.world();  VG.footprints(h['snow'], pts, frames)"""
import bpy, math, numpy as np
from lcd import core as C, mat as M, look as L
from . import kit as K
FILE = '04_environments/village/village.blend'; GA = math.radians(48)
CAMS = dict(S26=dict(a=((-165, -120, 88), (80, 78, 24)), b=((-128, -92, 66), (70, 68, 6)), lens=30), S27=dict(a=((-1.9, -5.6, 12.35), (.35, .3, 10.5)), b=((.3, -5.4, 12.1), (1.7, .2, 10.7)), lens=35))
def load(roof=True, light=True):
    """Village set, linked. roof=True makes the hero roof snow local so footprints() can press into it (h['snow'])."""
    n = ['VILLAGE'] + (['VILLAGE_LIGHT'] if light else []); cs = C.load(FILE, n); h = dict(zip(n, cs)); [bpy.context.scene.collection.children.link(c) for c in cs]; h.update({o.name: o for o in cs[0].all_objects if o.name.startswith('MARK_')})
    if roof:
        src = next(o for o in cs[0].all_objects if o.name == 'VILLAGE_hero_snow'); o = bpy.data.objects.new('VILLAGE_hero_snow_local', src.data.copy()); bpy.context.scene.collection.objects.link(o); h['snow'] = o; hero = next(c for c in cs[0].children_recursive if c.name == 'VILLAGE_HERO'); src_name = src.name
        h['linked_snow'] = src; src.hide_render = True; src.hide_viewport = True
    return h
def world(power=.95): return K.sky('VILLAGE_sky', top='#2b2f66', mid='#6d6ba8', low='#a08bb4', glow='#ffb27a', core='#ffd9a0', ground='#3a3a62', dir=(math.cos(GA), math.sin(GA)), width=1.5, power=power, cloud=.8, cloud_lit='#ffb58c', cloud_dark='#666699', stars=.25, height=.36, seed=8.)
def snowfall(cam, n=1500, **k): return K.flakes('VILLAGE_snowfall', cam, n=n, **{'box': (12, 14, 8), 'vel': (.35, .1, -.6), 'size': .010, **k})
def footprints(points, frames=None, snow=None, depth=.11, length=.19, width=.095, drag=.10):
    """Press boot prints into the roof snow. points: [(x, y, heading)] in world metres; heading in radians, pi/2 = walking to +X (a character that faces -Y at rest); default pi/2.
    frames: one frame per print (the print sinks in over 2 frames), or None for prints that are simply there. A soft rim and a small drag mark come with every print."""
    o = snow or bpy.data.objects['VILLAGE_hero_snow_local']; me = o.data; v = C.co(me); nz = np.clip(C.normals(me)[:, 2], .2, 1)
    if frames is not None and not me.shape_keys: o.shape_key_add(name='Basis')
    for i, p in enumerate(points):
        a = (p[2] if len(p) > 2 else math.pi / 2) - math.pi / 2; c, s = math.cos(a), math.sin(a); dx, dy = v[:, 0] - p[0], v[:, 1] - p[1]; f, l = c * dx + s * dy, -s * dx + c * dy; w = width / 2 * (1 + .16 * np.sin(f / length * 5.5)); e = np.hypot(f / (length / 2), l / w); k = -depth * (1 - C.smoothstep(.78, 1.22, e)) * (1 + .12 * np.sin(f / length * 40) * (e < .8)); k += .030 * np.exp(-((e - 1.5) / .33)**2); g = np.hypot((f + length * .5 + drag * .5) / (drag * .75), l / (width * .38)); k -= depth * .38 * np.exp(-g**2.) * (e > .9); d = np.zeros_like(v); d[:, 2] = k * nz**.3
        if frames is None: v = v + d; C.set_co(me, v)
        else:
            kb = o.shape_key_add(name=f'step_{i:02d}'); kb.data.foreach_set('co', (v + d).astype(np.float32).ravel()); kb.value = 0; kb.keyframe_insert('value', frame=frames[i] - .5); kb.value = 1; kb.keyframe_insert('value', frame=frames[i] + 2)
    return o
def steps(h): return [(h[f'MARK_roof_step_{i:02d}'].location.x, h[f'MARK_roof_step_{i:02d}'].location.y) for i in range(1, 7)]
