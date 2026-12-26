import bpy,sys,math
from mathutils import Vector,Matrix
from lcd import core as C,mat as M,look as L
from anim import perf as A
a=C.args(); C.reset(); L.settings('CYCLES',res=(420,360),pct=100,samples=10,mb=False)
c=C.load('01_characters/pip.blend','PIP',link_=False)[0]; bpy.context.scene.collection.children.link(c); rig=bpy.data.objects['PIP_RIG']; p=A.Perf(rig,1,40)
p.gaze=lambda t: Vector((0,-.6,.4)) if t<20 else Vector((.5,-2,.9)); p.face(smile=[(1,0),(10,0),(11,.5)]); p.bake()
L.light('AREA','k',(-1,-2,1.8),(0,0,.85),40,'#ffe0b8',.6); L.world('#5a6a90','#8a90a8','#50525a',.9); L.cam(loc=(.25,-1.1,.88),target=(0,-.05,.84),lens=85)
for f in (5,15,30): bpy.context.scene.frame_set(f); C.log(f,'eye',p.solve(f) and p.eye,{k:round(rig[k],2) for k in ('smile','blink.L','blink.R','squint','wide')},[round(x,2) for x in rig.pose.bones['eye.L'].rotation_quaternion]); L.shoot(C.path('11_preview_renders','motion','eye_%02d.png'%f))
