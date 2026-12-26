import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def show(n):
    print('NODE',n.bl_idname,'IN',[(i.name,i.type,(getattr(i,'default_value',None) if i.type in('VALUE','INT','MENU','BOOLEAN') else '')) for i in n.inputs],'OUT',[o.name for o in n.outputs],'P',[p.identifier for p in n.bl_rna.properties if not p.is_readonly and p.identifier not in bpy.types.Node.bl_rna.properties])
t=bpy.data.node_groups.new('c','CompositorNodeTree')
for i in ('CompositorNodeRLayers','NodeGroupOutput','CompositorNodeKuwahara','CompositorNodeGlare','CompositorNodeLensdist','CompositorNodeHueSat','ShaderNodeMix','CompositorNodeColorBalance','CompositorNodeEllipseMask','CompositorNodeBlur','CompositorNodeDefocus','CompositorNodeVecBlur','CompositorNodeCurveRGB','CompositorNodeExposure','CompositorNodeDenoise','CompositorNodeConvertColorSpace','CompositorNodeRelativeToPixel','ShaderNodeTexNoise'):
    try: show(t.nodes.new(i))
    except Exception as e: print('NODE FAIL',i,str(e)[:90])
print('SC',[p.identifier for p in s.bl_rna.properties if 'compos' in p.identifier])
m=bpy.data.materials.new('m')
nt=m.node_tree
for i in ('ShaderNodeBsdfPrincipled','ShaderNodeTexVoronoi','ShaderNodeTexNoise','ShaderNodeBump','ShaderNodeBevel','ShaderNodeAmbientOcclusion','ShaderNodeBsdfHairPrincipled','ShaderNodeVolumePrincipled','ShaderNodeVolumeScatter','ShaderNodeTexGabor','ShaderNodeBsdfSheen','ShaderNodeRadialTiling','ShaderNodeRaycast'):
    try: show(nt.nodes.new(i))
    except Exception as e: print('NODE FAIL',i,str(e)[:90])
s.render.engine='BLENDER_EEVEE'
print('EEVEE',[(p.identifier,getattr(s.eevee,p.identifier)) for p in s.eevee.bl_rna.properties if p.type in('BOOLEAN','INT','FLOAT','ENUM')])
print('CYC',[p.identifier for p in s.cycles.bl_rna.properties if any(k in p.identifier for k in('volume','denois','adaptive','guiding','light_tree','blur','bounces','clamp'))])
print('VT',[e.name for e in s.view_settings.bl_rna.properties['view_transform'].enum_items] or 'dyn'); 
for v in ('AgX','Filmic','ACES 2.0','ACES 1.3','Khronos PBR Neutral','Standard'):
    try: s.view_settings.view_transform=v; print('VTOK',v)
    except Exception as e: print('VTNO',v)
