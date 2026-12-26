import bpy
from mathutils import Vector
from lcd import core as C
C.reset(); from film import core as K, act2
K.setup('test',50,8); s=K.Shot('S13'); s.mode='gray'; s.pct=50; act2.S13(s); sc=bpy.context.scene; sc.frame_set(4); dg=bpy.context.evaluated_depsgraph_get(); c=s.cam; f=c.data.view_frame(scene=sc); m=c.matrix_world
for u,v in ((.45,.33),(.47,.35),(.52,.36),(.60,.36)):
    p=f[2].lerp(f[1],u) if 0 else None; tl,tr,br,bl=f[3],f[0],f[1],f[2]; q=tl.lerp(tr,u).lerp(bl.lerp(br,u),v); d=(m.to_3x3()@q).normalized(); h=sc.ray_cast(dg,m.translation,d); C.log((u,v),h[0],h[4].name if h[0] else None,[round(x) for x in h[1]] if h[0] else None)
