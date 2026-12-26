import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
s=bpy.context.scene
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
act=bpy.data.actions[a[2]]; arm.animation_data_create()
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
arm.animation_data.action=act
if getattr(act,'slots',None): arm.animation_data.action_slot=act.slots[0]
s.frame_set(int(a[3]))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.45,.6,1)
l=bpy.data.lights.new('s','SUN'); l.energy=4; l.angle=.1; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.9,.2,-.6); s.collection.objects.link(lo)
c=bpy.data.cameras.new('c'); c.lens=55; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
co.location=Vector((4.2,-4.0,1.7)); co.rotation_euler=(Vector((0,-.1,1.15))-co.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=12; s.cycles.use_denoising=True; s.render.threads_mode='FIXED'; s.render.threads=10
s.render.resolution_x=640; s.render.resolution_y=480; s.render.filepath=a[1]; s.view_settings.view_transform='AgX'
bpy.ops.render.render(write_still=True); print('DONE')
