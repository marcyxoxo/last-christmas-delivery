"""Painterly materials. One recipe for the whole film: brush dabs in colour and in the normal, cool shade colour in cavities,
warm light colour on worn edges, then a fine surface (wood grain, knit, weave, leather, brushed metal, hammered) on top."""
import bpy, math
import numpy as np
def rgb(h):
    if isinstance(h, str): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4 for x in c) + (1.,)
    return tuple(h) if len(h) == 4 else tuple(h) + (1.,)
class T:
    """Tiny node-graph writer. t.n('ShaderNodeX', prop=..., _Name=value or socket) ; names with spaces: use dict i={}"""
    def __init__(s, tree): s.t = tree; s.N = tree.nodes; s.L = tree.links
    def n(s, k, i=None, **p):
        x = s.N.new(k)
        for a, b in p.items(): setattr(x, a, b)
        for a, b in (i or {}).items(): s.set(x, a, b)
        return x
    def set(s, x, a, b):
        q = x.inputs[a] if isinstance(a, int) else next(z for z in x.inputs if z.name == a and z.enabled)
        if isinstance(b, bpy.types.NodeSocket): s.L.new(b, q)
        elif isinstance(b, bpy.types.Node): s.L.new(b.outputs[0], q)
        else: q.default_value = b
    def m(s, op, a, b=0., c=0., clamp=False): return s.n('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def v(s, op, a, b=(0, 0, 0)): x = s.n('ShaderNodeVectorMath', {0: a, 1: b}, operation=op); return x.outputs[1] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else x.outputs[0]
    def scale(s, a, k): x = s.n('ShaderNodeVectorMath', {0: a}, operation='SCALE'); s.set(x, 'Scale', k); return x.outputs[0]
    def mix(s, f, a, b, blend='MIX'): x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=blend, clamp_result=False); s.set(x, 0, f); s.set(x, 6, a); s.set(x, 7, b); return x.outputs[2]
    def fmix(s, f, a, b): x = s.n('ShaderNodeMix', data_type='FLOAT'); s.set(x, 0, f); s.set(x, 2, a); s.set(x, 3, b); return x.outputs[0]
    def rng(s, x, a, b, c=0., d=1., k='SMOOTHSTEP'): return s.n('ShaderNodeMapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, interpolation_type=k, clamp=True).outputs[0]
    def noise(s, v, sc, det=3., rough=.55, dist=0., col=False, dim='3D'): x = s.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': sc, 'Detail': det, 'Roughness': rough, 'Distortion': dist}, noise_dimensions=dim); return x.outputs[1 if col else 0]
    def attr(s, name, vec=False): return s.n('ShaderNodeAttribute', attribute_name=name).outputs[1 if vec else 2]
    def stretch(s, v, k, rot=(0, 0, 0)): return s.n('ShaderNodeMapping', {'Vector': v, 'Rotation': rot, 'Scale': k}).outputs[0]
def _coords(t, space):
    if space == 'rest': return t.attr('rest', True)
    if space == 'uv': return t.n('ShaderNodeUVMap').outputs[0]
    return t.n('ShaderNodeTexCoord').outputs['Object']
def dabs(t, p, sc, axis=(1, .3, .7), rot=(.3, .5, .6), dry=.5):
    """Brush-dab field: returns (value 0..1 per dab, colour per dab, distance inside the dab). Edges are broken up like dry bristles."""
    w = t.v('ADD', p, t.scale(t.v('SUBTRACT', t.noise(p, sc * .45, 2, col=True), (.5, .5, .5)), .55 / sc)); q = t.stretch(w, axis, rot)
    br = t.v('SUBTRACT', t.noise(t.v('MULTIPLY', q, (.7, 5., 5.)), sc * 1.6, 3, .65, col=True), (.5, .5, .5)); q = t.v('ADD', q, t.scale(br, dry / sc))
    x = t.n('ShaderNodeTexVoronoi', {'Vector': q, 'Scale': sc, 'Smoothness': .5}, feature='SMOOTH_F1'); return t.n('ShaderNodeSeparateColor', {0: x.outputs[1]}).outputs[0], x.outputs[1], x.outputs[0]
def paint(name, base, shade=None, light=None, stroke=9., var=.55, hue=.02, rough=.6, metal=0., bump=.35, edge=.6, cav=.8, kind=None, kscale=1., kbump=1., sheen=0., coat=0., sss=0., emit=0., spec=.5, space='object', grain_axis='z', patch=None, patch_amt=.0, trans=0., ior=1.45, tint_attr=None, alpha=None, back=False):
    """stroke = dabs per metre. kind: wood, planks, knit, weave, leather, brushed, hammered, felt, rock, frost, paper, skin or None. kscale scales that detail.
    patch/patch_amt: second paint colour showing through in worn patches. tint_attr: vertex colour attribute multiplied into the base."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); B = rgb(base); lum = .2126 * B[0] + .7152 * B[1] + .0722 * B[2]
    S = rgb(shade) if shade else (B[0] * .42 + lum * .02, B[1] * .42 + lum * .03, B[2] * .52 + lum * .07, 1); Hh = rgb(light) if light else (min(B[0] * 1.5 + .05, 1), min(B[1] * 1.42 + .04, 1), min(B[2] * 1.22 + .02, 1), 1)
    p = _coords(t, space)
    if kind in ('wood', 'planks'): ga = {'x': (.16, 1, 1), 'y': (1, .16, 1), 'z': (1, 1, .16)}[grain_axis]; d1, c1, r1 = dabs(t, p, stroke * 1.5, ga, (0, 0, 0), .7); d2, c2, r2 = dabs(t, p, stroke * 4, ga, (.05, .05, .05), .7)
    else: d1, c1, r1 = dabs(t, p, stroke); d2, c2, r2 = dabs(t, p, stroke * 2.7, (.35, 1, .8), (.9, .2, 1.1))
    big = t.noise(p, stroke * .16, 3)
    s = t.m('ADD', t.m('MULTIPLY', d1, .5), t.m('ADD', t.m('MULTIPLY', d2, .22), t.m('MULTIPLY', big, .56))); s = t.m('ADD', t.m('MULTIPLY', t.m('SUBTRACT', s, .64), var * 1.7), .5)
    ec = t.attr('ec'); brk = t.noise(p, stroke * 2.2, 4, .65); h = None; g = None; rv = 0.
    if tint_attr: tc = t.n('ShaderNodeAttribute', attribute_name=tint_attr).outputs[0]; bb = t.mix(1., B, tc, 'MULTIPLY'); S_, H_ = t.mix(1., S, tc, 'MULTIPLY'), t.mix(1., Hh, tc, 'MULTIPLY')
    else: bb, S_, H_ = B, S, Hh
    if patch and patch_amt: bb = t.mix(t.rng(t.m('ADD', t.noise(p, stroke * .9, 7, .7), t.m('MULTIPLY', t.m('SUBTRACT', ec, .5), .5)), .70 - patch_amt * .22, .73 - patch_amt * .22), bb, rgb(patch))
    if kind in ('wood', 'planks'):
        ax = {'x': (.06, 1, 1), 'y': (1, .06, 1), 'z': (1, 1, .06)}[grain_axis]; q = t.stretch(p, tuple(a * kscale for a in ax)); w = t.noise(q, 26, 5, .6, 1.2); f = t.noise(q, 110, 3, .6); h = t.m('ADD', t.m('MULTIPLY', w, .75), t.m('MULTIPLY', f, .25)); g = t.rng(h, .36, .62); bb = t.mix(t.m('MULTIPLY', t.m('SUBTRACT', 1., g), .62), bb, S_)
    elif kind in ('knit',):
        # stocking stitch: columns of V-shaped stitches, needs UV in stitches (1 uv unit = 1 stitch) or falls back to rest coords
        uv = t.n('ShaderNodeSeparateXYZ', {0: t.scale(t.n('ShaderNodeUVMap').outputs[0], kscale)}); u_, v_ = uv.outputs[0], uv.outputs[1]; fu = t.m('PINGPONG', u_, .5); vv = t.m('FRACT', t.m('ADD', v_, t.m('MULTIPLY', fu, 1.1))); a = t.m('SINE', t.m('MULTIPLY', vv, math.pi)); b_ = t.m('SINE', t.m('MULTIPLY', t.m('MULTIPLY', fu, 2.), math.pi)); h = t.m('POWER', t.m('MULTIPLY', a, t.m('POWER', b_, .6)), .7); g = h; bb = t.mix(t.m('MULTIPLY', t.m('SUBTRACT', 1., h), .72), bb, S_)
    elif kind == 'weave':
        q = t.n('ShaderNodeSeparateXYZ', {0: t.scale(p, 620 * kscale)}); a = t.m('SINE', t.m('ADD', q.outputs[0], q.outputs[1])); b_ = t.m('SINE', t.m('ADD', q.outputs[2], t.m('MULTIPLY', q.outputs[1], .5))); h = t.m('ADD', t.m('MULTIPLY', t.m('MULTIPLY', a, b_), .32), t.noise(p, 260 * kscale, 3, .7)); bb = t.mix(t.m('MULTIPLY', t.rng(h, .75, .2), .4), bb, S_)
    elif kind == 'felt': h = t.m('ADD', t.m('MULTIPLY', t.noise(p, 170 * kscale, 5, .72, 1.4), .7), t.m('MULTIPLY', t.noise(p, 38 * kscale, 3), .5)); bb = t.mix(t.m('MULTIPLY', t.rng(h, .72, .42), .35), bb, S_)
    elif kind == 'leather':
        x = t.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 210 * kscale}, feature='DISTANCE_TO_EDGE').outputs[0]; h = t.m('ADD', t.rng(x, 0, .22), t.m('MULTIPLY', t.noise(p, 22 * kscale, 5, .6), 1.1)); g = t.rng(t.noise(p, 9 * kscale, 5, .65), .38, .66); bb = t.mix(t.m('MULTIPLY', g, .45), bb, H_); rv = t.m('MULTIPLY', g, -.12)
    elif kind == 'brushed': h = t.noise(t.stretch(p, (1, 1, .05) if grain_axis == 'z' else (.05, 1, 1)), 240 * kscale, 3, .6); g = t.noise(p, stroke * .5, 5, .65); bb = t.mix(t.rng(g, .5, .72, 0, .75), bb, S_); rv = t.rng(g, .45, .75, -.08, .28)
    elif kind == 'hammered': x = t.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 46 * kscale}, feature='SMOOTH_F1').outputs[0]; h = t.m('MULTIPLY', x, 1.6); g = t.noise(p, stroke * .5, 5, .65); bb = t.mix(t.rng(g, .5, .74, 0, .8), bb, S_); rv = t.rng(g, .45, .75, -.06, .3)
    elif kind == 'rock': x = t.n('ShaderNodeTexVoronoi', {'Vector': t.v('ADD', p, t.scale(t.noise(p, 2.2 * kscale, 4, col=True), .5 / kscale)), 'Scale': 3.2 * kscale, 'Detail': 3.}, feature='F1').outputs[0]; h = t.m('ADD', t.m('MULTIPLY', x, 1.1), t.m('MULTIPLY', t.noise(p, 14 * kscale, 6, .68), .9)); bb = t.mix(t.rng(h, 1.0, .5, 0, .6), bb, S_)
    elif kind == 'frost': h = t.m('ADD', t.m('MULTIPLY', t.noise(p, 34 * kscale, 6, .7), .8), t.m('MULTIPLY', t.noise(p, 5 * kscale, 4), .9))
    elif kind == 'paper': h = t.m('ADD', t.m('MULTIPLY', t.noise(p, 60 * kscale, 5, .62), .5), t.m('MULTIPLY', t.noise(p, 9 * kscale, 3, .5), .8))
    elif kind == 'skin': h = t.m('ADD', t.m('MULTIPLY', t.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 900 * kscale}).outputs[0], .5), t.noise(p, 130 * kscale, 4, .6))
    f = t.m('ADD', s, t.m('MULTIPLY', t.m('MULTIPLY', t.m('MINIMUM', t.m('SUBTRACT', ec, .5), 0.), 1.), cav * 1.6)); col = t.mix(t.rng(f, .5, .02), bb, S_); col = t.mix(t.rng(f, .55, 1.05, 0, .55), col, H_)
    col = t.mix(t.m('MULTIPLY', t.rng(t.m('ADD', ec, t.m('MULTIPLY', t.m('SUBTRACT', brk, .5), .75)), .66, .84), edge), col, H_)
    if hue: hs = t.n('ShaderNodeHueSaturation', {'Hue': t.m('ADD', .5, t.m('MULTIPLY', t.m('SUBTRACT', d1, .5), hue * 2)), 'Saturation': t.m('ADD', .92, t.m('MULTIPLY', d2, .2)), 'Color': col}); col = hs.outputs[0]
    b = t.n('ShaderNodeBsdfPrincipled'); t.set(b, 'Base Color', col); t.set(b, 'Metallic', metal); r = t.m('ADD', rough, t.m('MULTIPLY', t.m('SUBTRACT', d2, .5), .16)); t.set(b, 'Roughness', t.m('ADD', r, rv, clamp=True) if rv != 0. else r)
    nb = t.n('ShaderNodeBump', {'Strength': bump, 'Distance': .16 / stroke, 'Height': t.m('ADD', t.m('MULTIPLY', t.m('SUBTRACT', 1., r1), .6), t.m('MULTIPLY', t.m('SUBTRACT', 1., r2), .25))}).outputs[0]
    if h is not None:
        dist = {'wood': .0018, 'planks': .0018, 'knit': .0035, 'weave': .0006, 'felt': .0022, 'leather': .0011, 'brushed': .0003, 'hammered': .003, 'rock': .06, 'frost': .008, 'paper': .0012, 'skin': .00025}[kind] / kscale; nb = t.n('ShaderNodeBump', {'Strength': min(1., .8 * kbump), 'Distance': dist * max(1., kbump), 'Height': h, 'Normal': nb}).outputs[0]
    t.set(b, 'Normal', nb); t.set(b, 'Specular IOR Level', spec)
    if sheen: t.set(b, 'Sheen Weight', sheen); t.set(b, 'Sheen Roughness', .45); t.set(b, 'Sheen Tint', H_)
    if coat: t.set(b, 'Coat Weight', coat); t.set(b, 'Coat Roughness', .18)
    if sss: t.set(b, 'Subsurface Weight', sss); t.set(b, 'Subsurface Scale', .02); t.set(b, 'Subsurface Radius', (1., .32, .16))
    if emit: t.set(b, 'Emission Color', col); t.set(b, 'Emission Strength', emit)
    if trans: t.set(b, 'Transmission Weight', trans); t.set(b, 'IOR', ior)
    if alpha is not None: t.set(b, 'Alpha', alpha)
    o = t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0], o.inputs[0]); m.diffuse_color = B[:3] + (1,); m.roughness = rough; m.metallic = metal; m.use_backface_culling = back; return m
def glow(name, col, power=8., core=None):
    """Practical light surface: bulbs, windows, flames. A paler core and a painterly flicker of tone keep it from being a flat disc."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); lw = t.n('ShaderNodeLayerWeight', {'Blend': .35}).outputs[1]; p = _coords(t, 'object'); d, _, _ = dabs(t, p, 14.)
    c = t.mix(lw, rgb(core) if core else tuple(min(1, x * 1.15 + .12) for x in rgb(col)[:3]) + (1,), rgb(col)); e = t.n('ShaderNodeEmission', {'Color': c, 'Strength': t.m('MULTIPLY', power, t.m('ADD', .8, t.m('MULTIPLY', d, .4)))}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(e.outputs[0], o.inputs[0]); m.diffuse_color = rgb(col); return m
def glass(name='glass', col='#dff2ee', rough=.03, ior=1.45, alpha_mix=.82):
    """Thin window glass: mostly clear with fresnel reflections, safe in both engines and cheap."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); fr = t.n('ShaderNodeFresnel', {'IOR': ior}).outputs[0]; p = _coords(t, 'object'); sm = t.rng(t.noise(p, 6, 5, .65), .5, .8, 0, .22)
    a = t.n('ShaderNodeBsdfTransparent', {'Color': rgb(col)}); g = t.n('ShaderNodeBsdfGlossy', {'Color': (1, 1, 1, 1), 'Roughness': rough}); d = t.n('ShaderNodeBsdfDiffuse', {'Color': (.8, .88, .92, 1)}); x = t.n('ShaderNodeMixShader', {0: t.m('MULTIPLY', sm, 1 - alpha_mix), 1: a.outputs[0], 2: d.outputs[0]}); y = t.n('ShaderNodeMixShader', {0: fr, 1: x.outputs[0], 2: g.outputs[0]})
    o = t.n('ShaderNodeOutputMaterial'); t.L.new(y.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; m.use_transparent_shadow = True; return m
# ---- the film's palette: use these names so departments match ----
PRESET = dict(
    brass=dict(base='#b8863a', shade='#4a2c14', light='#ffdf96', stroke=16, rough=.3, metal=1., kind='brushed', bump=.18, edge=.8), copper=dict(base='#b5623c', shade='#3f1c18', light='#ffb98a', stroke=16, rough=.34, metal=1., kind='hammered', bump=.18, edge=.8),
    iron=dict(base='#3c4048', shade='#14171f', light='#8f9aa8', stroke=14, rough=.46, metal=.9, kind='brushed', bump=.25, edge=.7), steel=dict(base='#8d98a3', shade='#39424f', light='#e6eef5', stroke=16, rough=.3, metal=1., kind='brushed', bump=.18, edge=.7),
    wood=dict(base='#8a5732', shade='#38201a', light='#d59a5c', stroke=8, rough=.62, kind='wood', edge=.75), wood_dark=dict(base='#553322', shade='#21151a', light='#9a6540', stroke=8, rough=.6, kind='wood', edge=.75), wood_pale=dict(base='#b98a5a', shade='#5d3a2c', light='#efc98f', stroke=8, rough=.65, kind='wood', edge=.6),
    paint_red=dict(base='#a8261f', shade='#470f1c', light='#ea5a3a', stroke=9, rough=.45, edge=.55, patch='#6d4326', patch_amt=.25), paint_green=dict(base='#2f5a41', shade='#122a2e', light='#6d9c62', stroke=9, rough=.5, edge=.55, patch='#6d4a2c', patch_amt=.25), paint_blue=dict(base='#2c4a6e', shade='#121c38', light='#6590b8', stroke=9, rough=.5, edge=.55, patch='#5b4636', patch_amt=.22), paint_cream=dict(base='#dcc79c', shade='#7d6350', light='#fff0cc', stroke=9, rough=.55, edge=.4, patch='#7a5433', patch_amt=.22),
    leather=dict(base='#6d3f22', shade='#2a1414', light='#bd7c45', stroke=22, rough=.5, kind='leather', edge=.7, space='rest'), leather_dark=dict(base='#38241e', shade='#140d12', light='#84604a', stroke=22, rough=.46, kind='leather', edge=.7, space='rest'),
    snow=dict(base='#dfe8f4', shade='#8fabd8', light='#ffffff', stroke=2.2, var=.3, rough=.72, kind='frost', bump=.3, edge=.1, cav=.7, sss=.25, spec=.3), rock=dict(base='#5d6474', shade='#262b3f', light='#a3a8b0', stroke=1.6, rough=.85, kind='rock', bump=.5, edge=.6), stone=dict(base='#8b8580', shade='#3c3a48', light='#cfc5b2', stroke=5, rough=.85, kind='rock', kscale=2.2, bump=.4, edge=.5))
def P(name, **k):
    """Preset material, e.g. P('brass'). Extra keywords override and make a variant: P('wood', suffix='floor', grain_axis='x')."""
    suf = k.pop('suffix', ''); return paint('LCD_' + name + ('_' + suf if suf else ''), **{**PRESET[name], **k})
