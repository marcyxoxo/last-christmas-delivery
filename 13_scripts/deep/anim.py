"""Keying helpers shared by the DEEP modules."""
import bpy, math
from mathutils import Vector
from lcd import core as C
def interp(o, path, mode='BEZIER'):
    from bpy_extras import anim_utils as U
    for ob in [o]:
        a = ob.animation_data and ob.animation_data.action
        if a:
            for fc in U.action_get_channelbag_for_slot(a, ob.animation_data.action_slot).fcurves:
                if fc.data_path == path:
                    for k in fc.keyframe_points: k.interpolation = mode
def key(o, prop, kf, mode='BEZIER'):
    """Key a custom property (removes its default driver). kf = [(frame, value), ...]; mode BEZIER, LINEAR, ..."""
    p = f'["{prop}"]'
    try: o.driver_remove(p)
    except Exception: pass
    for f, v in kf: o[prop] = v; o.keyframe_insert(p, frame=f)
    interp(o, p, mode); return o
def path(o, kf, mode='BEZIER'):
    """Key location and optionally heading: [(frame, (x, y, z)[, heading_deg[, pitch_deg[, roll_deg]]]), ...]. Vehicles face -Y at rest: heading 90 = travels +X (screen right)."""
    for f, p, *r in kf:
        o.location = p; o.keyframe_insert('location', frame=f)
        if r: r = list(r) + [0] * (3 - len(r)); o.rotation_mode = 'ZXY' if False else 'XYZ'; o.rotation_euler = [math.radians(q) for q in (r[1], r[2], r[0])]; o.keyframe_insert('rotation_euler', frame=f)
    interp(o, 'location', mode); interp(o, 'rotation_euler', mode); return o
def bring(rel, colls, parent=None):
    """Append collections and link them to the scene; objects come back as a dict by name."""
    colls = [colls] if isinstance(colls, str) else colls; cs = C.load(rel, list(colls), link_=False); [(parent or bpy.context.scene.collection).children.link(c) for c in cs]; return {c.name: c for c in cs}, {o.name: o for c in cs for o in c.all_objects}
def exclude(name, on=True, lc=None):
    lc = lc or bpy.context.view_layer.layer_collection
    if lc.name == name: lc.exclude = on; return True
    return any([exclude(name, on, c) for c in lc.children])
