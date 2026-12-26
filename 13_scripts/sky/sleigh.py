"""Courier sleigh. sl = load(); ropes = trace_and_reins(sl, team); rig = hitch(sl, team) puts both under one root to key."""
import bpy, math
import numpy as np
from lcd import core as C, mat as M
from sky import kit as K
def load(rel='05_vehicles/sleigh/sleigh.blend'):
    """Returns dict(root, body, col, lamps, marks..). Properties on root: pitch, roll (degrees), heave (m), flex -1..1, lamp, flicker."""
    c = C.load(rel, 'SLEIGH', link_=False)[0]; bpy.context.scene.collection.children.link(c); o = {x.name.split('.')[0]: x for x in c.objects}; return dict(root=o['SLEIGH'], body=o['SLEIGH_body'], col=c, o=o, lamps=[x for x in c.objects if x.type == 'LIGHT'], marks={k: v for k, v in o.items() if k.startswith('MARK_')})
def hitch(sl, team, name='SKY_RIG', loc=(0, 0, 0)):
    """One empty that carries sleigh and team: key its location (see horses.travel) and rotation."""
    r = C.empty(name, loc, size=2.); sl['root'].parent = r; team['root'].parent = r; return r
def trace_and_reins(sl, team, hands=None):
    """Leather traces and reins that follow every (sub)frame. hands = [left, right] objects (default the MARK_reins_* empties). Key slack on each rope: 1 taut, 3-5 hanging. Returns list of ropes; use slack(ropes, f, v)."""
    o = sl['o']; c = C.coll('SKY_ROPES'); lea = M.P('leather', suffix='sky_trace', stroke=26, space='object'); dk = M.P('leather_dark', suffix='sky_rein', stroke=26, space='object'); H = team['horses']; an = {x.name: x for h in H.values() for x in h.arm.children if x.type == 'EMPTY'}; hl = hands or [o['MARK_reins_L'], o['MARK_reins_R']]; R = []; A = lambda n, k, s: an[f'{n}_{k}_{s}']
    lead = [k for k, h in H.items() if h.row == 0]; whl = [k for k, h in H.items() if h.row == 1]; bar = o['SKY_spreader']
    if len(lead) == 2:
        far, near = sorted(lead, key=lambda k: -H[k].side); [bar.constraints.remove(x) for x in list(bar.constraints)]
        for t, i in ((A('TR', near, 'L'), 1.), (A('TR', far, 'R'), .5), (o['HOOK_C'], .26)): q = bar.constraints.new('COPY_LOCATION'); q.target = t; q.influence = i
        for k, h in H.items():
            if h.row: continue
            e = o['BAR_L' if h.side > 0 else 'BAR_R']
            for s in 'LR': R.append(K.rope(f'SKY_tr_{k}_{s}', [A('TR', k, s), e if (s == 'L') == (h.side > 0) else o['BAR_L' if h.side > 0 else 'BAR_R']], .035, .012, lea, c, strap=True, flat=.35))
        R.append(K.rope('SKY_tug', [o['BAR_C'], o['HOOK_C']], .05, .015, lea, c, res=16))
    for k in whl:
        s0 = H[k].side
        for s in 'LR': outer = (s == 'L') == (s0 > 0); R.append(K.rope(f'SKY_tr_{k}_{s}', [A('TR', k, s), o[{(1, True): 'HOOK_4', (1, False): 'HOOK_3', (-1, True): 'HOOK_1', (-1, False): 'HOOK_2'}[s0, outer]]], .04, .012, lea, c, strap=True, flat=.35))
    for k, h in H.items():
        for i, s in enumerate('LR'):
            p = [A('RN', k, s), A('RT', k, s)] + ([A('RT', next(w for w in whl if H[w].side == h.side), s)] if h.row == 0 and whl else []) + [hl[i]]; R.append(K.rope(f'SKY_rein_{k}_{s}', p, [.035] + [.11] * (len(p) - 2), .0062, dk, c))
    return R
def slack(ropes, f, v, only=''):
    for r in ropes:
        if only in r.name: r['slack'] = float(v); r.keyframe_insert('["slack"]', frame=f)
def ride(sl, f0, f1, speed=11., air=None, seed=0):
    """Small body life on the springs: rattle on the ice, slow float once in the air. air = (frame leaving the ice, blend frames)."""
    fr = np.arange(f0 - 12, f1 + 3.); t = fr / 24; a = np.zeros(len(fr)) if air is None else K.ss(air[0], air[0] + air[1], fr); g = min(1.2, speed / 11.) * (1 - a); n = lambda k, w: C.fbm(np.stack([t * w, 0 * t + k + seed], 1), 1., 3); r = sl['root']
    ch = {'["pitch"]': 1.5 * n(1, 3.4) * g + 1.3 * np.sin(t * 2.1) * a, '["roll"]': 1.6 * n(2, 2.9) * g + 1.8 * np.sin(t * 1.5 + 1) * a, '["heave"]': .022 * n(3, 6.) * g + .02 * np.sin(t * 2.4) * a, '["flex"]': .8 * n(4, 5.) * g}; K.keys(r, 'SKY_sleigh_ride', fr, ch)
