import bpy
from lcd import core as C
from film import core as K, act1 as A1
C.reset(); K.setup('test',50,8); s=K.Shot('S01'); s.mode='test'
from rail import workshop as WS
w=WS.load(train=False); C.log('elf marks',len(w['elves']),w['elves'][:2]); A1.elfcrew(s,w); sc=bpy.context.scene; sc.frame_set(60); dg=bpy.context.evaluated_depsgraph_get()
em=[o for o in bpy.data.objects if o.name.startswith(('crew','walker'))]; C.log('empties',len(em),[(o.name,[round(x,1) for x in o.matrix_world.translation],o.instance_collection.name,len(o.instance_collection.all_objects),o.hide_render,o.visible_get()) for o in em[:4]])
n={}; pos=[]
for i in dg.object_instances:
    if i.is_instance and i.parent and i.parent.name.startswith(('crew','walker')): n[i.object.name]=n.get(i.object.name,0)+1; pos.append([round(x,1) for x in i.matrix_world.translation])
C.log('instances',n,pos[:6])
for c in {o.instance_collection for o in em}: C.log(c.name,[(o.name,o.type,o.hide_render,len(o.data.polygons) if o.type=='MESH' else '',[round(v,2) for v in o.matrix_world.translation]) for o in c.all_objects][:4])
from lcd import look as L
import mathutils
for c in {o.instance_collection for o in em}:
    for o in c.all_objects:
        if o.type=='MESH' and 'LO' in o.name:
            ev=o.evaluated_get(dg); m=ev.to_mesh(); v=C.co(m); C.log(o.name,'bbox',v.min(0).round(2),v.max(0).round(2),'mats',len(o.data.materials),'mods',[(q.type,q.object.name if q.object else None,q.show_render) for q in o.modifiers],'groups',len(o.vertex_groups)); break
C.log('haze',[o.name for o in bpy.data.objects if 'haze' in o.name.lower()]); L.comp()
for i,(p,t) in enumerate((((1.2,7.2,1.3),(1.5,10.6,.7)),((-.3,-3.,1.5),(0,6,.7)))): L.cam('t%d'%i,p,t,30); L.shoot(C.path('11_preview_renders','bench','crew%d.png'%i),60+i)
