import bpy,sys
from lcd import core as C
for f in C.args():
    with bpy.data.libraries.load(C.path('downloads','ph',*f.split('/'))) as (a,b): b.objects=list(a.objects)
    for o in b.objects:
        if o.type=='MESH': C.log(f.split('/')[0],o.name,'poly',len(o.data.polygons),'dim',[round(x,2) for x in o.dimensions],'mats',[(m.name,m.surface_render_method,[i.image.name for i in m.node_tree.nodes if i.type=='TEX_IMAGE'][:6]) for m in o.data.materials],[x.type for x in o.modifiers],'par',o.parent.name if o.parent else None)
        else: C.log(f.split('/')[0],o.name,o.type)
