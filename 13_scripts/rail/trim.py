"""Shared RAIL trim: post-horn emblem, pine garland, lanterns, arched windows, snow, wreaths, turned posts."""
import bpy, math, numpy as np
from lcd import core as C, mat as M
from rail import kit as K
from rail.kit import TR, AL, RX, RY, RZ, pi, tau
def mats():
    """All RAIL materials in one dict (cached by name)."""
    p, m = K.paint, K.mt; d = dict(brass=m('brass'), copper=m('copper'), iron=m('iron'), steel=m('steel'), wood=m('wood'), woodd=m('wood_dark'), woodp=m('wood_pale'), red=m('paint_red', coat=.25), cream=m('paint_cream'), blue=m('paint_blue', coat=.2), leather=m('leather'), leatherd=m('leather_dark'), snow=K.paint('snow', '#dfe8f4', shade='#8fabd8', light='#ffffff', stroke=5., var=.35, rough=.72, kind='frost', bump=.3, edge=.1, cav=.7, sss=.2, spec=.3))
    d.update(green=p('green', '#27523d', shade='#0d2226', light='#6fa06a', stroke=8, rough=.36, edge=.6, patch='#4a3626', patch_amt=.12, coat=.35), greend=p('green_dark', '#1c3b31', shade='#0a1a1f', light='#557f5a', stroke=8, rough=.42, edge=.6, patch='#4a3626', patch_amt=.15, coat=.2), soot=p('soot', '#2b2c33', shade='#0f1016', light='#6d707c', stroke=9, rough=.55, metal=.55, kind='brushed', edge=.6, bump=.3), wheel=p('wheel', '#a3211d', shade='#3f0c18', light='#e8583a', stroke=16, rough=.42, edge=.6, patch='#3a2a26', patch_amt=.2, coat=.2), grease=p('grease', '#1b1a1d', shade='#0a0a0d', light='#5a5048', stroke=16, rough=.3, edge=.5), gold=p('goldpaint', '#d9ab4e', shade='#7a4a1e', light='#ffe6a0', stroke=16, rough=.35, metal=.7, edge=.5), coal=p('coal', '#17181d', shade='#07080b', light='#59606e', stroke=18, rough=.32, edge=.8, spec=.7), pine=p('pine', '#2f5e3c', shade='#10291f', light='#7fae62', stroke=22, rough=.7, var=.9, hue=.03), berry=p('berry', '#c22a22', shade='#5a0c14', light='#ff7a55', stroke=60, rough=.2, coat=.6), rope=p('ropeb', '#9a7646', shade='#4a3020', light='#d8b67c', stroke=30, kind='felt', rough=.9), varnish=m('wood', suffix='varn', base='#9a5a2c', shade='#3a1c12', light='#e8a862', coat=.45, rough=.4), canvas=p('canvasb', '#8f8a78', shade='#3f4048', light='#d6cfb4', stroke=9, kind='weave', kscale=.3, kbump=2., rough=.9))
    d['bulb'] = M.glow('RAIL_bulb', '#ff8a2a', 11., '#ffc468'); d['lampglow'] = M.glow('RAIL_lamp', '#ffae52', 30., '#fff0c4'); d['flame'] = M.glow('RAIL_flame', '#ff8a2a', 26., '#ffe08a'); d['glass'] = glass(); return d
def glass(name='RAIL_pane', col=(1., .95, .85, 1), rough=.05):
    """Window glass for closed panes: reflection from the facing angle only (a Fresnel node goes fully mirror on the inner side of a solid pane)."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = M.T(nt); f = t.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs[1]; k = t.m('ADD', .03, t.m('MULTIPLY', t.m('POWER', f, 4.), .45)); p = t.n('ShaderNodeTexCoord').outputs['Object']; sm = t.rng(t.noise(p, 6, 5, .65), .5, .8, 0, .05)
    a = t.n('ShaderNodeBsdfTransparent', {'Color': col}); d = t.n('ShaderNodeBsdfDiffuse', {'Color': (.8, .88, .92, 1)}); g = t.n('ShaderNodeBsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': rough}); x = t.n('ShaderNodeMixShader', {0: sm, 1: a.outputs[0], 2: d.outputs[0]}); y = t.n('ShaderNodeMixShader', {0: k, 1: x.outputs[0], 2: g.outputs[0]}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(y.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; m.use_transparent_shadow = True; return m
def winglow(name='RAIL_winglow', power=5.):
    """Lit room seen through a window: warm, brighter at lamp height, painterly."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = M.T(nt); p = t.n('ShaderNodeTexCoord').outputs['Object']; d, _, _ = M.dabs(t, p, 5.); b = t.noise(p, 1.3, 3); z = t.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]
    f = t.m('ADD', t.m('MULTIPLY', d, .35), t.m('MULTIPLY', b, .75)); c = t.mix(t.rng(f, .3, .8), M.rgb('#d2621c'), M.rgb('#ffc56e')); e = t.n('ShaderNodeEmission', {'Color': c, 'Strength': t.m('MULTIPLY', power, t.m('ADD', .25, t.m('MULTIPLY', f, 1.1)))}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(e.outputs[0], o.inputs[0]); m.diffuse_color = M.rgb('#ffb050'); return m
def posthorn(k, mat, m, s=.3):
    """Curled brass post horn in the local XY plane, facing +z. The mail emblem of the film's railway."""
    a = np.linspace(-.35 * pi, 2.25 * pi, 46); r = np.linspace(.40, .31, 46) * s; P = np.c_[r * np.cos(a), r * np.sin(a), np.linspace(0, .05 * s, 46)]; e = P[-1]; tn = P[-1] - P[-2]; tn /= np.linalg.norm(tn); s0 = P[0] - P[1]; s0 /= np.linalg.norm(s0)
    k.add(mat, K.tube(P, np.linspace(.055, .026, 46) * s, 8, caps=False), m, smooth=180, tint=1.05); L = .62 * s; b = K.lathe([(.05 * s, -.02 * s), (.062 * s, .2 * L), (.095 * s, .6 * L), (.17 * s, .9 * L), (.25 * s, L), (.235 * s, L), (.15 * s, .88 * L), (.0, .5 * L)], 20); k.add(mat, b, m @ AL(P[0], P[0] + s0), smooth=60, tint=1.12)
    k.add(mat, K.tube(np.vstack([e, e + tn * .3 * s, e + tn * .5 * s]), .024 * s, 8), m, smooth=180); k.add(mat, K.lathe([(.02 * s, 0), (.05 * s, .1 * s), (.055 * s, .12 * s), (0, .1 * s)], 10), m @ AL(e + tn * .5 * s, e + tn * s), smooth=60)
    for q in (-.1, .1): k.add(mat, K.tube([(-.42 * s, q * s, .02 * s), (-.62 * s, (q * 2.4 - .28) * s, .02 * s), (-.55 * s, (q * 4 - .62) * s, .02 * s)], [.02 * s, .028 * s, .012 * s], 6), m, smooth=180)
def leaf(l=.06, w=.03, bend=.25):
    v = np.array([(0, 0, 0), (l * .35, w * .5, 0), (l * .7, w * .38, 0), (l, 0, 0), (l * .7, -w * .38, 0), (l * .35, -w * .5, 0), (l * .35, 0, w * .22), (l * .7, 0, w * .2)]); v[:, 2] -= bend * v[:, 0]**2 / l; return v, [np.array([(0, 6, 1), (0, 5, 6), (7, 3, 2), (7, 4, 3)]), np.array([(6, 7, 2, 1), (5, 4, 7, 6)])[:, ::1]]
def wreath(k, m, R, mat, berry=None, n=90, l=.09, seed=0, thick=.05, layers=3, tint=None):
    """Ring of leaves in the local XY plane facing +z."""
    r = np.random.default_rng(seed); k.add(mat, K.torus(R, thick * .55, 48, 8), m, smooth=180, tint=.7)
    for i in range(n):
        a = i / n * tau; q = i % layers; rr = R + (q - (layers - 1) / 2) * thick * .9; t = TR((rr * math.cos(a), rr * math.sin(a), thick * .45), (r.uniform(-.5, .5), 0, a + pi / 2 + (q - 1) * .55 + r.uniform(-.2, .2))) @ RY(-.35 + r.uniform(-.2, .2)); k.add(mat, leaf(l * r.uniform(.8, 1.2), l * .55), m @ t, smooth=60, tint=tint)
    if berry:
        for i in range(n // 9):
            a = i / (n // 9) * tau + .2
            for j in range(3): k.add(berry, K.sph(thick * .24, 8, 6), m @ TR((R * math.cos(a) + thick * .32 * math.cos(j * 2.1), R * math.sin(a) + thick * .32 * math.sin(j * 2.1), thick * .85)), smooth=180)
def needles(k, mat, P, r=.07, dens=420, seed=0, m=None, w=.006):
    """Pine needles round a path."""
    P = np.asarray(P, float); L = K.arclen(P); n = max(8, int(L[-1] * dens)); g = np.random.default_rng(seed); s = np.sort(g.uniform(0, L[-1], n)); q = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], -1); t, a, b = K.frames(P); tt = np.stack([np.interp(s, L, t[:, i]) for i in range(3)], -1); aa = np.stack([np.interp(s, L, a[:, i]) for i in range(3)], -1); bb = np.cross(tt, aa)
    th = g.uniform(0, tau, n); d = np.cos(th)[:, None] * aa + np.sin(th)[:, None] * bb; f = g.uniform(.5, 1.1, n)[:, None]; dr = d * f + tt * g.uniform(.2, 1., n)[:, None]; dr /= np.linalg.norm(dr, axis=1)[:, None]; e = q + dr * r * g.uniform(.6, 1.15, n)[:, None]; sd = np.cross(dr, d + .3 * tt); sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9; V = np.stack([q + sd * w, q - sd * w, e - sd * w * .25, e + sd * w * .25], 1).reshape(-1, 3); T = np.repeat(g.uniform(.6, 1.35, n), 4)[:, None] * np.array([[1, 1, 1.]]) * np.tile(np.array([.65, .65, 1.25, 1.25]), n)[:, None]
    k.add(mat, (V, [np.arange(4 * n).reshape(-1, 4)]), m, smooth=0.001, tint=T); k.add(mat, K.tube(K.resample(P, max(4, int(L[-1] * 6))), r * .38, 6), m, smooth=180, tint=.45)
def garland(k, D, P, r=.07, dens=420, seed=0, bulbs=3., berries=5., m=None, bulb_r=.014):
    """Pine garland with warm bulbs and berries (per metre)."""
    P = np.asarray(P, float); L = K.arclen(P); needles(k, D['pine'], P, r, dens, seed, m); g = np.random.default_rng(seed + 1)
    for cnt, mt_, rr, off in ((int(L[-1] * bulbs), D['bulb'], bulb_r, .8), (int(L[-1] * berries), D['berry'], bulb_r * .75, .7)):
        for i in range(cnt):
            s = (i + g.uniform(.2, .8)) / max(cnt, 1) * L[-1]; p = np.array([np.interp(s, L, P[:, j]) for j in range(3)]); d = g.normal(size=3); d /= np.linalg.norm(d); k.add(mt_, K.sph(rr, 8, 6, (1, 1, 1.25)), TR(p + d * r * off) if m is None else m @ TR(p + d * r * off), smooth=180)
def swag(a, b, drop, n=14): u = np.linspace(0, 1, n)[:, None]; P = np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u; P[:, 2] -= (4 * u * (1 - u) * drop)[:, 0]; return P
def lantern(k, D, m, s=.2, glow='lampglow', hang=True, sides=6):
    """Brass and glass lantern, top hook at the origin of m, hanging down -z. s = overall width."""
    b, h = D['brass'], s * 1.25; z = -s * .55; p = K.arc(s * .36, 0, tau, sides + 1)[:sides]
    if hang: k.add(b, K.torus(s * .13, s * .025, 14, 6), m @ TR((0, 0, -s * .12)) @ RX(pi / 2), smooth=180)
    k.add(b, K.lathe([(s * .5, z), (s * .47, z + s * .05), (s * .2, z + s * .24), (s * .16, z + s * .36), (s * .2, z + s * .38), (0, z + s * .46)], sides * 2), m, bevel=.0); k.add(b, K.lathe([(s * .3, z - h), (s * .42, z - h + s * .02), (s * .42, z - h + s * .1), (s * .36, z - h + s * .13)], sides * 2), m); k.add(b, K.lathe([(0, z - h - s * .07), (s * .1, z - h - s * .05), (s * .12, z - h + .001)], 12), m)
    for x, y in p: k.add(b, K.tube([(x, y, z - h + s * .1), (x * 1.12, y * 1.12, z + .002)], s * .026, 6), m)
    k.add(D['glass'], K.lathe([(s * .33, z - h + s * .1), (s * .37, z)], sides * 2, cap=False), m, smooth=20); k.add(D[glow], K.lathe([(0, z - h + s * .16), (s * .1, z - h + s * .24), (s * .13, z - h + s * .42), (s * .07, z - h + s * .7), (0, z - h + s * .92)], 12), m, smooth=180)
def arch(w, h, n=14, k_=1.):
    """Outline of an arched opening, width w, total height h, starting bottom left, clockwise over the top (2D)."""
    r = w / 2; a = np.linspace(pi, 0, n); return np.vstack([[(-r, 0)], np.c_[r * np.cos(a), h - r * k_ + r * k_ * np.sin(a)], [(r, 0)]])
def arch_fill(w, h, top, n=14, k_=1.):
    """Wall piece above an arched opening: from the springing line up to `top`."""
    r = w / 2; a = np.linspace(pi, 0, n); return np.vstack([np.c_[r * np.cos(a), h - r * k_ + r * k_ * np.sin(a)], [(r, top), (-r, top)]])
def frame_path(k, mat, pts2, m, w=.05, d=.05, closed=True, bevel=.006, tint=None):
    """Rectangular moulding along a 2D outline in the local XY plane (z = out of the wall)."""
    P = np.c_[pts2, np.zeros(len(pts2))]; k.add(mat, K.sweep(P, [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], up=(0, 0, 1), closed=closed), m, bevel=bevel, tint=tint)
def turned(k, mat, m, h, r=.03, n=12, style=0):
    """Turned baluster or post."""
    p = [(1., 0), (1., .08), (.7, .1), (.55, .16), (.9, .3), (.95, .36), (.55, .52), (.45, .6), (.7, .7), (.75, .74), (.5, .78), (.5, .86), (1., .9), (1., 1.)] if style == 0 else [(1.2, 0), (1.2, .05), (.8, .07), (.62, .12), (.62, .85), (.8, .9), (1.2, .94), (1.2, 1.)]; k.add(mat, K.lathe([(a * r, b * h) for a, b in p], n), m, smooth=50)
