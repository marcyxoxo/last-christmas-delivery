import bpy,sys,math
from mathutils import Vector,Matrix
from lcd import core as C,mat as M,look as L
from anim import perf as A, props as PR
a=C.args(); mode=a[0]; frames=[int(x) for x in a[1].split(',')]; C.reset(); L.settings('CYCLES',res=(480,400),pct=100,samples=10,mb=False)
c=C.load('01_characters/pip.blend','PIP',link_=False)[0]; bpy.context.scene.collection.children.link(c); rig=bpy.data.objects['PIP_RIG']; pr=PR.present(); p=A.Perf(rig,1,49)
if mode=='run':
    p.loco([(0,3,0),(0,-9,0)],2.9,1.42,duty=.36,width=.045,lift=.085,lean=17,bob=.030); w=2*math.pi
    hold=lambda t,Mc: Mc@p.rest['chest'].inverted()@Matrix.Translation(Vector((.0,-.225,p.b['chest'].head_local.z-.055+.010*math.sin(2*w*(p.phase(t)-.22)))))@Matrix.Rotation(A.D(5*math.cos(w*(p.phase(t)-.1))),4,'Z')@Matrix.Rotation(A.D(6),4,'X')
else:
    hold=lambda t,Mc: Mc@p.rest['chest'].inverted()@Matrix.Translation(Vector((0,-.225,p.b['chest'].head_local.z-.055)))
for S,sg in(('L',1),('R',-1)): p.hand[S]=lambda t,Mc,S=S,sg=sg: hold(t,Mc)@A.grip(p,S,(sg*.137,-.02,.085),(-sg,0,.12),(0,-.9,.25)); p.key('fist.'+S,(1,.12)); p.key('spread.'+S,(1,.6))
p.face(jaw=[(1,.25)],browUp=[(1,.5)],smile=[(1,.3)]); p.bake()
def pm(t): M_,T,F,O=p.solve(t); return O@hold(t,M_['chest'])
PR.follow(pr,pm,1,49)
g=C.mesh('g',[(-8,-14,0),(8,-14,0),(8,8,0),(-8,8,0)],[(0,1,2,3)],mat=M.paint('gr','#8a7358','#4a3a3a','#c0a684',stroke=2.4,rough=.9)); L.light('AREA','k',(4,-3,5),(0,-2,.5),700,'#ffe0b8',2.); L.light('AREA','r',(-4,2,4),(0,-2,.5),500,'#9fbcff',2.); L.world('#5a6a90','#8a90a8','#50525a',.9); cam=L.cam(lens=60)
for f in frames:
    bpy.context.scene.frame_set(f); o=rig.matrix_world.translation; L.aim(cam,(o.x+2.9,o.y-(.9 if mode!='front' else 2.6),.75),(o.x,o.y-.05,.55)); L.shoot(C.path('11_preview_renders','motion','%s_%03d.png'%(mode,f)))
# foot slip check: world speed of planted feet
s=bpy.context.scene; mx={}
for f in range(2,48):
    for S in 'LR':
        s.frame_set(f); q=(rig.matrix_world@rig.pose.bones['toe.'+S].head).copy(); s.frame_set(f+1); r=(rig.matrix_world@rig.pose.bones['toe.'+S].head).copy()
        if q.z<.028 and r.z<.028: mx.setdefault(S,[]).append((r-q).xy.length)
C.log('slip mm/frame', {k:(round(max(v)*1000,1),round(sum(v)/len(v)*1000,1),len(v)) for k,v in mx.items()})
