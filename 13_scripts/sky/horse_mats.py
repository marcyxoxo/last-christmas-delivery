"""Materials for the winged horses: tinted painterly coat, big wet eyes, hair locks, feathers, tack."""
import bpy
from lcd import mat as M
from lcd.mat import T, rgb
BREED = dict(  # coat = tint multiplier; hair lock colours; feathers: inner, mid, tip, bar
    arabian=dict(coat=('#ffffff', '#8c97c4', '#ffffff'), hair=('#8d8f9e', '#2f3249', '#eef0f8'), wing=('#f2f3f8', '#b9c1d4', '#4f5a7a', '#8792ae'), under='#dfe6f2', tack='midnight'),
    friesian=dict(coat=('#ffffff', '#8c90d0', '#ffffff'), hair=('#1e2030', '#0a0b14', '#5d6a92'), wing=('#2c3148', '#20253a', '#11131f', '#4a5678'), under='#3b4560', tack='brass'),
    palomino=dict(coat=('#ffffff', '#b48a9a', '#ffffff'), hair=('#e8d3a4', '#8a6450', '#fff4d8'), wing=('#f6e7c6', '#dcb67c', '#9a6b42', '#c08c54'), under='#f3e2c4', tack='midnight'),
    bay=dict(coat=('#ffffff', '#8a5a78', '#ffffff'), hair=('#2a1c1a', '#0e0a10', '#7a5644'), wing=('#a8683a', '#7a4527', '#33211c', '#d9ac74'), under='#c79a6c', tack='brass'))
def coat(k):
    b = BREED[k]; dark = k == 'friesian'
    m = M.paint(f'SKY_coat_{k}', '#ffffff', shade='#7f86b8' if k == 'arabian' else '#8a86c0' if dark else '#a07486', light='#ffffff', stroke=11, var=.5, hue=.015, rough=.5 if not dark else .42, bump=.3, edge=.3, cav=.9, kind='felt', kscale=1.4, kbump=.35, sheen=.35, space='rest', tint_attr='tint', spec=.4); return m
def eye(k):
    n = f'SKY_eye_{k}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); p = t.n('ShaderNodeSeparateXYZ', {0: t.attr('eyeP', True)}); x, y, z = p.outputs
    r = t.m('SQRT', t.m('ADD', t.m('MULTIPLY', x, x), t.m('MULTIPLY', y, y))); pu = t.m('SQRT', t.m('ADD', t.m('MULTIPLY', t.m('MULTIPLY', x, x), .42), t.m('MULTIPLY', y, y))); fib = t.noise(t.n('ShaderNodeCombineXYZ', {0: t.m('MULTIPLY', t.m('ARCTAN2', y, x), 6.), 1: t.m('MULTIPLY', r, 2.)}).outputs[0], 3., 4, .7)
    iris = t.mix(t.rng(t.m('ADD', y, t.m('MULTIPLY', t.m('SUBTRACT', fib, .5), .5)), .35, -.6), rgb('#2c130c'), rgb({'arabian': '#8a5228', 'friesian': '#6e3c1e', 'palomino': '#a5682c', 'bay': '#7c431c'}[k])); iris = t.mix(t.rng(r, .62, .8), iris, rgb('#120807')); iris = t.mix(t.rng(pu, .34, .24), iris, rgb('#050308')); c = t.mix(t.rng(r, .84, .95), iris, rgb('#cdbcb0'))
    b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .08, 'Coat Weight': 1., 'Coat Roughness': .02}); hl = t.m('MULTIPLY', t.rng(t.m('SQRT', t.m('ADD', t.m('POWER', t.m('SUBTRACT', x, -.18), 2.), t.m('POWER', t.m('SUBTRACT', y, .34), 2.))), .13, .08), .9); hl2 = t.m('MULTIPLY', t.rng(t.m('SQRT', t.m('ADD', t.m('POWER', t.m('SUBTRACT', x, .25), 2.), t.m('POWER', t.m('ADD', y, .36), 2.))), .12, .02), .15)
    t.set(b, 'Emission Color', rgb('#dfe9ff')); t.set(b, 'Emission Strength', t.m('ADD', hl, hl2)); o = t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0], o.inputs[0]); return m
def hair(k, suf=''):
    """Painted locks: uv.x across the lock, uv.y root to tip; 'lk' random per lock."""
    n = f'SKY_hair_{k}{suf}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    base, sh, li = BREED[k]['hair']; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); uv = t.n('ShaderNodeSeparateXYZ', {0: t.n('ShaderNodeUVMap').outputs[0]}); u, v = uv.outputs[0], uv.outputs[1]; lk = t.attr('lk')
    q = t.n('ShaderNodeCombineXYZ', {0: t.m('MULTIPLY', u, 7.), 1: t.m('MULTIPLY', v, 1.1), 2: t.m('MULTIPLY', lk, 31.)}).outputs[0]; s1 = t.noise(q, 1.6, 4, .6, .4); q2 = t.v('MULTIPLY', q, (3.2, 1., 1.)); s2 = t.noise(q2, 2.2, 3, .6)
    s = t.m('ADD', t.m('MULTIPLY', s1, .6), t.m('MULTIPLY', s2, .4)); ec = t.attr('ec'); f = t.m('ADD', s, t.m('ADD', t.m('MULTIPLY', t.m('SUBTRACT', lk, .5), .34), t.m('MULTIPLY', t.m('SUBTRACT', ec, .5), .5))); c = t.mix(t.rng(f, .56, .36), rgb(base), rgb(sh)); c = t.mix(t.rng(f, .54, .78, 0, .85), c, rgb(li)); c = t.mix(t.m('MULTIPLY', t.rng(v, .6, 1.), .35), c, rgb(li)); c = t.mix(t.rng(v, .16, 0., 0., .55), c, rgb(sh))
    nb = t.n('ShaderNodeBump', {'Strength': .55, 'Distance': .006, 'Height': s}).outputs[0]; b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .42, 'Specular IOR Level': .45, 'Sheen Weight': .25, 'Normal': nb}); t.set(b, 'Sheen Tint', rgb(li)); t.set(b, 'Anisotropic', .5); o = t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0], o.inputs[0]); m.diffuse_color = rgb(base); return m
def feather(k):
    """uv.x -1..1 across the vane, uv.y 0 base to 1 tip; 'fk' random per feather, 'fd' depth in the wing (0 covert, 1 flight), 'fs' upper (1) or under (0) side."""
    n = f'SKY_feather_{k}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    inn, mid, tip, bar = BREED[k]['wing']; und = BREED[k]['under']; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); uv = t.n('ShaderNodeSeparateXYZ', {0: t.n('ShaderNodeUVMap').outputs[0]}); u, v = uv.outputs[0], uv.outputs[1]; au = t.m('ABSOLUTE', u); fk = t.attr('fk'); fd = t.attr('fd'); up = t.attr('fs')
    L = t.attr('fl'); vm = t.m('MULTIPLY', v, L); brb = t.m('SUBTRACT', vm, t.m('MULTIPLY', au, .11)); q = t.n('ShaderNodeCombineXYZ', {0: t.m('MULTIPLY', brb, 26.), 1: t.m('MULTIPLY', u, .5), 2: t.m('MULTIPLY', fk, 57.)}).outputs[0]; barb = t.noise(q, 2.4, 3, .62); big = t.noise(q, .22, 3, .6)
    c = t.mix(t.rng(t.m('ADD', v, t.m('MULTIPLY', t.m('SUBTRACT', big, .5), .5)), .05, .62), rgb(inn), rgb(mid)); c = t.mix(t.m('MULTIPLY', t.rng(t.m('ADD', v, t.m('MULTIPLY', t.m('SUBTRACT', barb, .5), .35)), .6, .98), t.m('ADD', .45, t.m('MULTIPLY', fd, .55))), c, rgb(tip))
    bars = t.m('SINE', t.m('ADD', t.m('MULTIPLY', brb, 34.), t.m('MULTIPLY', fk, 4.))); c = t.mix(t.m('MULTIPLY', t.m('MULTIPLY', t.rng(bars, .1, .9), t.rng(v, .15, .4)), {'arabian': .3, 'friesian': .25, 'palomino': .4, 'bay': .55}[k]), c, rgb(bar)); c = t.mix(t.m('MULTIPLY', t.m('SUBTRACT', 1., up), .5), c, rgb(und))
    c = t.mix(t.rng(barb, .42, .2, 0, .5), c, t.mix(1., c, rgb('#6f76a8'), 'MULTIPLY')); c = t.mix(t.rng(barb, .55, .8, 0, .45), c, t.mix(.5, c, (1, 1, 1, 1))); c = t.mix(t.rng(au, .8, 1.0, 0, .35), c, rgb(inn)); c = t.mix(t.rng(au, .1, .045), c, t.mix(.55, rgb(inn), rgb('#d8c3a0'))); hs = t.n('ShaderNodeHueSaturation', {'Hue': t.m('ADD', .485, t.m('MULTIPLY', fk, .03)), 'Value': t.m('ADD', .82, t.m('MULTIPLY', fk, .34)), 'Color': c}); c = hs.outputs[0]
    ec = t.attr('ec'); nb = t.n('ShaderNodeBump', {'Strength': .5, 'Distance': .004, 'Height': barb}).outputs[0]; b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .5, 'Specular IOR Level': .35, 'Sheen Weight': .3, 'Normal': nb}); tr = t.n('ShaderNodeBsdfTranslucent', {'Color': c, 'Normal': nb}); x = t.n('ShaderNodeMixShader', {0: .26 if k != 'friesian' else .12, 1: b.outputs[0], 2: tr.outputs[0]}); o = t.n('ShaderNodeOutputMaterial'); t.L.new(x.outputs[0], o.inputs[0]); m.diffuse_color = rgb(mid); return m
def tack():
    return dict(leather=M.P('leather', suffix='sky_tack', stroke=26), dark=M.P('leather_dark', suffix='sky_tack', stroke=26), pad=M.paint('SKY_pad', '#26365f', shade='#0f1430', light='#6f86bd', stroke=22, kind='weave', rough=.8, sheen=.4, space='rest'), brass=M.P('brass', suffix='sky', space='rest'), rope=M.paint('SKY_rope', '#8d6a45', shade='#33201c', light='#d8b27c', stroke=40, kind='weave', kscale=.4, rough=.85, space='object'))
