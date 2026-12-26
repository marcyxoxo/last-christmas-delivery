"""Living room. hm = load(); light(hm, f, dawn); play(hm, f0, f1). Properties on hm['ctrl']: dawn 0..1, fire, tree, t (seconds)."""
import bpy
from lcd import core as C, look as L
from sky import kit as K
def load(light=True):
    with bpy.data.libraries.load(C.path('04_environments', 'home', 'home.blend'), link=False) as (a, b): b.collections = ['HOME'] + (['HOME_LIGHT'] if light else [])
    [bpy.context.scene.collection.children.link(c) for c in b.collections]; o = {x.name: x for c in b.collections for x in c.all_objects}
    if light: L.world('#1a2348', '#2a3866', '#161a30', .25)
    return dict(ctrl=o['HOME_ctrl'], o=o, marks={k: v for k, v in o.items() if k.startswith('MARK_')}, cols=b.collections)
def cycles(): c = bpy.context.scene.cycles; c.transparent_max_bounces = 40
def play(hm, f0, f1, dawn=None, t0=4., fire=None, tree=None):
    """Runs flames and dust over the shot. dawn, fire, tree: number or (from, to)."""
    o = hm['ctrl']; ch = {'["t"]': [t0, t0 + (f1 - f0 + 26) / 24]}; pr = lambda v: v if isinstance(v, (tuple, list)) else (v, v)
    for k, v in (('dawn', dawn), ('fire', fire), ('tree', tree)):
        if v is not None: o[k] = float(pr(v)[0]); ch[f'["{k}"]'] = list(map(float, pr(v)))
    K.keys(o, 'HOME_act', [f0 - 24, f1 + 2], ch)
