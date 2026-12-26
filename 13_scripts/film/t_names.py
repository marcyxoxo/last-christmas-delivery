import bpy
from lcd import core as C
C.reset(); from deep import deep as DP, sub as SB
b=SB.load(interior=True,ice=False); h=DP.load('open')
def tree(c,d=0):
    m=[o for o in c.objects]; print('LCD','  '*d+c.name,len(m),[(o.name,o.type,[round(x,1) for x in o.dimensions],[y.type for y in o.modifiers]) for o in m][:7] if any(k in c.name for k in('CEIL','JELLY')) else '')
    [tree(k,d+1) for k in c.children]
[tree(c) for c in bpy.context.scene.collection.children if 'DEEP' in c.name]
for m in bpy.data.materials:
    if 'glass' in m.name.lower() or 'jelly' in m.name.lower(): print('LCD MAT',m.name,[(n.type,[round(x,2) for x in n.inputs[0].default_value[:3]]) for n in m.node_tree.nodes if n.type in('BSDF_TRANSPARENT','EMISSION','BSDF_GLASS') and hasattr(n.inputs[0],'default_value')][:5],[o.name for o in bpy.data.objects if o.type=='MESH' and m.name in [x.name for x in o.data.materials if x]][:5])
