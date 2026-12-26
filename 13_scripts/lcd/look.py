"""Render settings, compositor (the painted finish), light and camera helpers."""
import bpy, math
from mathutils import Vector
from .mat import T, rgb
def settings(engine='EEVEE', res=(1920, 1080), pct=100, samples=None, mb=True, cpu=False, threads=10):
    s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y = res; r.resolution_percentage = pct; r.fps = 24; r.film_transparent = False; r.use_persistent_data = True; r.use_motion_blur = mb; r.motion_blur_shutter = .45; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.image_settings.compression = 40
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = 0.; r.threads_mode = 'FIXED'; r.threads = threads
    if engine == 'CYCLES':
        r.engine = 'CYCLES'; c = s.cycles; c.samples = samples or 64; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 8; c.volume_bounces = 0; c.sample_clamp_indirect = 5.; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True
        if cpu: c.device = 'CPU'; c.denoiser = 'OPENIMAGEDENOISE'
        else:
            p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
            for d in p.devices: d.use = d.type == 'OPTIX'
            c.device = 'GPU'; c.denoiser = 'OPTIX'
    else:
        r.engine = 'BLENDER_EEVEE'; e = s.eevee; e.taa_render_samples = samples or 48; e.use_shadows = True; e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'; e.ray_tracing_options.resolution_scale = '2'; e.ray_tracing_options.trace_max_roughness = .5; e.use_fast_gi = True; e.fast_gi_method = 'GLOBAL_ILLUMINATION'; e.fast_gi_resolution = '2'; e.shadow_step_count = 6; e.shadow_ray_count = 1; e.volumetric_tile_size = '8'; e.volumetric_samples = 64; e.use_volumetric_shadows = True; e.volumetric_shadow_samples = 8; e.clamp_surface_indirect = 6.; s.render.hair_type = 'STRIP'
    return s
def comp(paint=.55, size=3.2, bloom=.14, lift=(1.0, 1.0, 1.03), gamma=(1., 1., 1.), gain=(1.03, 1.0, .97), sat=1.06, vig=.32, disp=.004, thr=1.1):
    """The painted finish: anisotropic Kuwahara brushwork mixed over the render, soft bloom, grade, vignette. size is in pixels at 1080p and follows the resolution."""
    s = bpy.context.scene; old = bpy.data.node_groups.get('LCD_comp')
    if old: bpy.data.node_groups.remove(old)
    g = bpy.data.node_groups.new('LCD_comp', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); t = T(g); k = s.render.resolution_y * s.render.resolution_percentage / 108000.; a = t.n('CompositorNodeRLayers').outputs[0]; x = a
    if paint: q = t.n('CompositorNodeKuwahara', {'Image': a, 'Size': max(1.5, size * k), 'Type': 'Anisotropic', 'Uniformity': 3, 'Sharpness': .8, 'Eccentricity': 1.2, 'High Precision': True}).outputs[0]; x = t.mix(paint, a, q)
    if bloom: x = t.n('CompositorNodeGlare', {'Image': x, 'Type': 'Bloom', 'Quality': 'High', 'Threshold': thr, 'Smoothness': .5, 'Strength': bloom, 'Size': .55, 'Maximum': 12., 'Clamp': True}).outputs[0]
    b = t.n('CompositorNodeColorBalance'); t.set(b, 'Image', x)
    for n, v in (('Lift', lift), ('Gamma', gamma), ('Gain', gain)): [i for i in b.inputs if i.name == n and i.type == 'RGBA'][0].default_value = tuple(v) + (1,)
    x = t.n('CompositorNodeHueSat', {'Image': b.outputs[0], 'Saturation': sat}).outputs[0]
    if vig:
        e = t.n('CompositorNodeEllipseMask', {'Position': (.5, .5), 'Size': (.92, .86)}).outputs[0]; e = t.n('CompositorNodeBlur', {'Image': e, 'Size': (330 * k, 330 * k)}).outputs[0]; x = t.mix(1., x, t.mix(e, (1 - vig, 1 - vig * .96, 1 - vig * .85, 1), (1, 1, 1, 1)), 'MULTIPLY')
    if disp: x = t.n('CompositorNodeLensdist', {'Image': x, 'Dispersion': disp, 'Fit': True}).outputs[0]
    o = t.n('NodeGroupOutput'); t.L.new(x, o.inputs[0]); s.compositing_node_group = g; s.render.use_compositing = True; return g
def light(kind, name, loc, target=None, power=100., col='#ffffff', size=.5, rot=None, spread=None, shape=None, size_y=None, blend=.6, angle=None, c=None, shadow=True, vol=1., spec=1., parent=None):
    d = bpy.data.lights.new(name, kind); d.energy = power; d.color = rgb(col)[:3]; d.use_shadow = shadow; d.volume_factor = vol; d.specular_factor = spec
    if kind == 'AREA':
        d.size = size
        if size_y: d.shape = 'RECTANGLE'; d.size_y = size_y
        if spread: d.spread = math.radians(spread)
    elif kind == 'SUN': d.angle = math.radians(size)
    else: d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = math.radians(angle or 45); d.spot_blend = blend
    o = bpy.data.objects.new(name, d); o.location = loc; (c or bpy.context.scene.collection).objects.link(o)
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    elif rot: o.rotation_euler = rot
    if parent: o.parent = parent
    return o
def cam(name='CAM', loc=(0, -5, 1.5), target=(0, 0, 1), lens=35, fstop=None, focus=None, roll=0., sensor=36.):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_width = sensor; d.clip_start = .02; d.clip_end = 6000; o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); aim(o, loc, target, roll)
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    bpy.context.scene.camera = o; return o
def aim(o, loc, target, roll=0.):
    from mathutils import Quaternion
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll)); o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; return o
def world(top='#0b1734', horizon='#33507e', ground='#141b2c', power=1., glow_=None, glow_dir=(0, -1, .1), glow_pow=0., stars=0.):
    """Painted gradient sky with an optional warm glow and stars. It lights the scene too."""
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); t = T(nt); d = t.n('ShaderNodeTexCoord').outputs['Generated']; z = t.n('ShaderNodeSeparateXYZ', {0: d}).outputs[2]
    n = t.m('MULTIPLY', t.m('SUBTRACT', t.noise(t.stretch(d, (1, 1, 3.)), 2.4, 5, .6), .5), .22); zz = t.m('ADD', z, n); c = t.mix(t.rng(zz, -.02, .62), rgb(horizon), rgb(top)); c = t.mix(t.rng(z, .0, -.12), c, rgb(ground))
    if glow_: q = t.v('DOT_PRODUCT', t.v('NORMALIZE', d), tuple(Vector(glow_dir).normalized())); c = t.mix(t.m('MULTIPLY', t.m('POWER', t.m('MAXIMUM', q, 0.), 7.), min(1., glow_pow)), c, rgb(glow_))
    if stars: x = t.n('ShaderNodeTexVoronoi', {'Vector': d, 'Scale': 190.}); br = t.m('MULTIPLY', t.rng(x.outputs[0], .11, .02), t.m('POWER', t.n('ShaderNodeSeparateColor', {0: x.outputs[1]}).outputs[0], 5.)); c = t.mix(t.m('MULTIPLY', t.m('MULTIPLY', br, t.rng(z, .02, .3)), 1.), c, (stars, stars, stars * 1.12, 1))
    b = t.n('ShaderNodeBackground', {'Color': c, 'Strength': power}); o = t.n('ShaderNodeOutputWorld'); t.L.new(b.outputs[0], o.inputs[0]); return w
def fog(name, size, loc, density=.02, col='#c9d6ea', aniso=.45, noise_=.0, nscale=.3, falloff=0., c=None):
    """Box of air. noise_ breaks it into drifting banks, falloff thins it with height."""
    me = bpy.data.meshes.new(name); x, y, z = [a / 2 for a in size]; me.from_pydata([(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = bpy.data.objects.new(name, me); o.location = loc; (c or bpy.context.scene.collection).objects.link(o)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); p = t.n('ShaderNodeTexCoord').outputs['Object']; d = density
    if noise_: mp = t.n('ShaderNodeMapping', {'Vector': p}); mp.name = 'drift'; d = t.m('MULTIPLY', d, t.fmix(noise_, 1., t.rng(t.noise(mp.outputs[0], nscale, 4, .6), .38, .68, 0., 2.)))
    if falloff: d = t.m('MULTIPLY', d, t.m('EXPONENT', t.m('MULTIPLY', t.m('ADD', t.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2], z), -falloff)))
    v = t.n('ShaderNodeVolumeScatter', {'Color': rgb(col), 'Density': d, 'Anisotropy': aniso}); u = t.n('ShaderNodeOutputMaterial'); t.L.new(v.outputs[0], u.inputs['Volume']); me.materials.append(m); o.display_type = 'WIRE'; return o
def shoot(file, frame=None):
    import time; s = bpy.context.scene
    if frame is not None: s.frame_set(int(frame), subframe=frame % 1)
    s.render.filepath = file; t = time.time(); bpy.ops.render.render(write_still=True); print('LCD shot', file.split('/')[-1], 'f', frame, round(time.time() - t, 1), 's', flush=True)
