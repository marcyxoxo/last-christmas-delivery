import bpy
from lcd import core as C
C.reset(); from deep import sub as SB, deep as DP
b=SB.load(ice=False)
for o in b['objs'].values():
    if o.type=='MESH': C.log(o.name,len(o.data.polygons),[round(x,1) for x in o.dimensions],[round(x,1) for x in o.matrix_world.translation],o.users_collection[0].name,o.parent.name if o.parent else None)
DP.load('open',haze_=0); o=bpy.data.objects['DEEP_opening']; C.log('opening',[round(sum(v.co[i] for v in o.data.vertices)/len(o.data.vertices),1) for i in range(3)],[round(x,1) for x in o.matrix_world.translation])
