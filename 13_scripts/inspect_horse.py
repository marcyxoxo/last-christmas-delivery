import bpy,sys
f=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f)
for o in bpy.data.objects:
    if o.type=='MESH': print('OBJ',o.name,len(o.data.vertices),len(o.data.polygons),[m.name for m in o.data.materials],[g.name for g in o.vertex_groups][:3],'uv',len(o.data.uv_layers),'col',[a.name for a in o.data.color_attributes],[round(x,2) for x in o.dimensions])
    else: print('OBJ',o.name,o.type,[round(x,2) for x in o.dimensions])
for a in bpy.data.armatures:
    for b in a.bones: print('BONE',b.name,b.parent.name if b.parent else None,[round(x,2) for x in b.head_local],[round(x,2) for x in b.tail_local])
for a in bpy.data.actions: print('ACT',a.name,tuple(a.frame_range))
print('FPS',bpy.context.scene.render.fps)
for i in bpy.data.images: print('IMG',i.name,tuple(i.size))
