import bpy,numpy as np
from lcd import core as C, look as L
from real import kit as R
C.reset(); L.settings('CYCLES',pct=40,samples=24)
v=bpy.data.volumes.new('t'); v.filepath=C.path('downloads','jangafx_clouds','x','CloudPack','CloudPackVDB','cloud_01_variant_0000.vdb'); v.grids.load(); C.log('loaded',v.grids.is_loaded,v.grids.error_message,[(g.name,g.data_type) for g in v.grids]); o=bpy.data.objects.new('t',v); C.link(o); bpy.context.view_layer.update(); C.log('bb',np.array(o.bound_box).min(0).round(2),np.array(o.bound_box).max(0).round(2)); bpy.data.objects.remove(o)
for i,d in enumerate((.02,.08,.3)): R.vdbclouds([(1+i,(i*70-70,0,0),60,.3,.7)],dens=d,name='c%d'%i)
[C.log(o.name,[round(x,3) for x in o.scale],[round(x) for x in o.location]) for o in bpy.data.objects if o.type=='VOLUME']
R.sky('qwantani_night_puresky',.042,150); R.moon(28,-50,1.6); L.cam(loc=(0,-190,20),target=(0,0,0),lens=35); R.grade(1.1); L.shoot(C.path('11_preview_renders','real','vdb.png'))
