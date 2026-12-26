import bpy
from mathutils import Vector
from lcd import core as C
C.reset(); cs=C.load('04_environments/workshop/workshop.blend',['WORKSHOP'],link_=False); bpy.context.scene.collection.children.link(cs[0]); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for x in (-.5,-.25,-.1,.1,.22,.5): C.log(x,[(round(y,2),round(h[1].z,2),h[4].name) for y in (-.4,-.3,-.2,-.1,0,.1,.2,.3,.4,.5) for h in [sc.ray_cast(dg,Vector((x,y,1.6)),Vector((0,0,-1)))] if h[0] and h[1].z>.1])
C.log([(o.name,[round(v,2) for v in o.matrix_world.translation],[round(v,2) for v in o.dimensions]) for o in bpy.data.objects if o.name.startswith(('RAIL_STAMP','RAIL_TAG','RAIL_bench','RAIL_pip'))][:12])
for y in (-1,-2,-2.6,-2.98,-3.4): C.log('chute y',y,[(x,round(h[1].z,2),h[4].name) for x in (-.6,-.2,.1,.34,.6,.9) for h in [sc.ray_cast(dg,Vector((x,y,1.6)),Vector((0,0,-1)))] if h[0]])
