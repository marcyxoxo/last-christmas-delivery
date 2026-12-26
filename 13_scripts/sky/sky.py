"""Night sky world. sk = load(); play(sk, f0, f1, t0=12); cycles(); light rig for other sets: night_rig(azimuth=..)."""
import bpy, os
from lcd import core as C
from sky import kit as K
FILE = '04_environments/sky/sky.blend'; ALL = ('SKY_CLOUDS', 'SKY_AURORA', 'SKY_PEAKS', 'SKY_LAND', 'SKY_LIGHT')
CUBIC = False
FLY = (0., 0., 38.)          # good flight height over the deck: start here and travel towards -Y
VALLEY = (60., -2330., 34.)  # start point for the tip-over (S26): the opening and the village lie ahead at -Y
def load(parts=ALL, world=True):
    """Appends the chosen collections, sets the world. Returns dict(ctrl=empty with t, dawn, aurora, moon, amb, azimuth; cols; o)."""
    with bpy.data.libraries.load(C.path(*FILE.split('/')), link=False) as (a, b): b.collections = [p for p in parts]; b.worlds = ['SKY_world'] if world else []
    top = C.coll('SKY_SET'); [top.children.link(c) for c in b.collections]; ctl = bpy.data.objects['SKY_ctrl']; ctl.name = 'SKY_ctrl'
    if not ctl.users_collection: top.objects.link(ctl)
    if world: bpy.context.scene.world = b.worlds[0]
    o = {x.name: x for c in b.collections for x in c.all_objects}
    for m in bpy.data.materials:
        if m.name.startswith('SKY_m_clouds'): m.cycles.volume_interpolation = 'CUBIC' if CUBIC else 'LINEAR'
    for x in o.values():
        if x.type == 'VOLUME': x.data.filepath = C.path('04_environments', 'sky', os.path.basename(x.data.filepath))
    return dict(ctrl=ctl, cols={c.name: c for c in b.collections}, o=o, top=top)
def cycles(step=1.):
    """Call after look.settings: enough transparent layers for the aurora and noise-free marching for the baked clouds."""
    c = bpy.context.scene.cycles; c.transparent_max_bounces = 28; c.volume_biased = True; c.volume_step_rate = step; c.volume_max_steps = 512; c.volume_bounces = 0
def play(sk, f0, f1, t0=10., speed=1., dawn=None, **const):
    """Runs the aurora clock over the shot; dawn = (from, to); constants such as aurora=1.4, azimuth=30."""
    o = sk['ctrl']; ch = {'["t"]': [t0 - 2 * speed, t0 + (f1 - f0 + 48) / 24 * speed]}
    if dawn: ch['["dawn"]'] = list(dawn)
    K.keys(o, 'SKY_ctrl_act', [f0 - 48, f1 + 48 - 48], ch) if False else K.keys(o, 'SKY_ctrl_act', [f0 - 48, f1], {k: ([v[0], t0 + (f1 - f0) / 24 * speed] if k == '["t"]' else v) for k, v in ch.items()})
    for k, v in const.items(): o[k] = float(v)
    o.update_tag()
def night_rig(azimuth=0., aurora=1., moon=1., amb=1., curtains=True):
    """Moon, stars, aurora curtains and their lights without clouds, for the ice station (S19-S22). azimuth turns everything: the moon stands at azimuth -37 degrees from +X (towards -Y) when 0."""
    sk = load(('SKY_AURORA', 'SKY_LIGHT') if curtains else ('SKY_LIGHT',)); [sk['ctrl'].__setitem__(k, float(v)) for k, v in (('azimuth', azimuth), ('aurora', aurora), ('moon', moon), ('amb', amb))]; return sk
def hero_lights(rig, power=1., side=-1):
    """Soft lights that travel with the sleigh and team (parent them to the rig root): cool key from the camera side, emerald from above, lilac from behind."""
    from lcd import look as L
    c = C.coll('SKY_HERO'); out = []
    for n, p, t, e, col, sz in (('key', (13 * side, -4, 6), (0, -5, 1.2), 3000, '#c4d6ff', 5.), ('green', (3 * side, 5, 12), (0, -5, 1.), 850, '#43eba4', 6.), ('violet', (-9 * side, 5, 5), (0, -4, 1.4), 900, '#7f9cff', 4.)): o = L.light('AREA', 'SKY_hero_' + n, p, t, e * power, col, sz, c=c); o.parent = rig; out.append(o)
    return out
