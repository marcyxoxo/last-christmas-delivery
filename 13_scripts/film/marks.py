import bpy,json,math
from lcd import core as C
res={}
def dump(tag,blend):
    C.reset(); p=C.path(*blend.split('/'))
    with bpy.data.libraries.load(p,link=False) as (a,b): b.objects=[n for n in a.objects if 'MARK' in n]
    for e in bpy.data.objects:
        if e.name not in bpy.context.scene.objects: bpy.context.scene.collection.objects.link(e)
    bpy.context.view_layer.update(); o={}
    for e in bpy.data.objects:
        if 'MARK' in e.name: m=e.matrix_world; o[e.name]=[*[round(x,2) for x in m.translation],round(math.degrees(m.to_euler().z)),e.get('job','')]
    res[tag]=o; C.log(tag,json.dumps({k:v if v[4] else v[:4] for k,v in o.items()}))
L_=C.args() or ['ws','loco','harb','vill','sleigh']
import os
if os.path.exists(C.path('09_cameras','marks.json')): res.update(json.load(open(C.path('09_cameras','marks.json'))))
for t,b in (('sub','05_vehicles/sub/sub.blend'),('subint','05_vehicles/sub/sub_int.blend'),('ice','04_environments/icestation/icestation.blend'),('home','04_environments/home/home.blend'),('ws','04_environments/workshop/workshop.blend'),('loco','05_vehicles/loco/loco.blend'),('harb','04_environments/harbour/harbour.blend'),('vill','04_environments/village/village.blend'),('sleigh','05_vehicles/sleigh/sleigh.blend')):
    if t in L_ and os.path.exists(C.path(*b.split('/'))): dump(t,b)
json.dump(res,open(C.path('09_cameras','marks.json'),'w'))
