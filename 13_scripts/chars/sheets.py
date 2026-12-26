"""Design sheets from the finished characters: sheets.py <character> -> turnaround, expressions, material close-ups."""
import bpy,sys,math
from mathutils import Vector
from lcd import core as C,mat as M,look as L
who=C.args()[0]; N=dict(pip='PIP',conductor='CONDUCTOR',captain='CAPTAIN',sailor_a='SAILOR_A',sailor_b='SAILOR_B',courier='COURIER',child='CHILD')[who]; C.reset(); L.settings('CYCLES',res=(1920,820),pct=100,samples=20,mb=False); s=bpy.context.scene; out=lambda n: C.path('01_characters','design_sheets','%s_%s.png'%(who,n))
c=C.load('01_characters/%s.blend'%who,N,link_=False)[0]; r=next(o for o in c.objects if o.type=='ARMATURE'); [setattr(r.data.bones[b],'use_deform',True) for b in('eye.L','eye.R')]; tp=max(v.co.z for q in c.objects if q.name.endswith('_skin') for v in q.data.vertices); h=tp; hd=r.data.bones['head'].head_local.z
C.mesh('bk',[(-14,h*1.3,0),(14,h*1.3,0),(14,h*1.3,9),(-14,h*1.3,9),(-14,-9,0),(14,-9,0)],[(0,1,2,3),(4,5,1,0)],mat=M.paint('bk','#6a7290','#3e4768','#a6acc2',stroke=1.1,var=.45,rough=.95,bump=.1))
def lights(t,k): L.light('AREA','key',(-1.9*k,-2.6*k,t+1.6*k),(0,0,t),240*k*k,'#ffd2a0',.9*k); L.light('AREA','rim',(2.6*k,1.0*k,t+1.4*k),(0,0,t),230*k*k,'#7fa6ff',.8*k); L.light('AREA','rim2',(-2.8*k,.9*k,t+.9*k),(0,0,t),120*k*k,'#9fb6ff',.6*k); L.light('AREA','fill',(2.2*k,-3.*k,t+.3*k),(0,0,t),48*k*k,'#c4ceff',2.*k)
L.world('#4a587c','#69749a','#3a3e4a',.55); lights(h*.6,h); L.comp(paint=0); I=[]
for i,a in enumerate((0,-40,-90,180)): o=bpy.data.objects.new('i%d'%i,None); o.instance_type='COLLECTION'; o.instance_collection=c; o.location=((i-1.5)*h*.86,0,0); o.rotation_euler=(0,0,math.radians(a)); C.link(o); I.append(o)
L.cam(loc=(0,-h*4.7,h*.72),target=(0,0,h*.535),lens=52); L.shoot(out('turnaround'))
[bpy.data.objects.remove(o) for o in I]; s.collection.children.link(c); s.render.resolution_x,s.render.resolution_y=420,460; s.cycles.samples=16; k=(tp-hd)/.32; m=(0,-.02,hd+.17*k); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type=='LIGHT' and not o.users_collection[0].name.startswith(N)]; lights(m[2],k*.62); L.cam(loc=(.62*k,-1.55*k,m[2]+.05),target=m,lens=88); L.comp(paint=0)
E=dict(neutral={},joy=dict(smile=1.,jaw=.4,uplip=.7,browUp=.5,squint=.3),worry=dict(browIn=1.,frown=.6,wide=.4,browUp=.4),shock=dict(wide=1.1,browUp=1.,jaw=.8,stretch=.3),anger=dict(browMad=1.,press=.9,squint=.6,frown=.4,sneer=.5),mischief={'smile':.8,'browMad':.3,'browUp':.2,'blink.L':.95,'squint':.3},sleepy={'blink.L':.72,'blink.R':.72,'browUp':.4,'jaw':.12,'smile':.3},awe=dict(wide=.8,browUp=1.,jaw=.35,browIn=.4,smile=.2)); fs=[]
for n,e in E.items():
    for f in ('jaw','smile','frown','stretch','pucker','uplip','lolip','press','puff','browUp','browDown','browIn','browMad','sneer','squint','wide','blink.L','blink.R'): r[f]=float(e.get(f,0.))
    r.update_tag(); s.frame_set(s.frame_current); L.shoot(out('_e_'+n)); fs.append(out('_e_'+n))
for f in list(r.keys()):
    if f in E['joy'] or f.startswith('blink') or f in('wide','browIn','browUp','jaw'): r[f]=0.
r.update_tag(); s.frame_set(2); s.render.resolution_x,s.render.resolution_y=640,480; q=r.data.bones; wr=q['hand.L'].head_local; ft=q['foot.L'].head_local
for n,p,t,l in (('_m_chest',(.25*h,-.95*h,q['chest'].head_local.z+.10*h),(0,-.05*h,q['chest'].head_local.z+.02*h),70),('_m_hand',(wr.x+.30*h,-.62*h,wr.z+.05*h),(wr.x-.02*h,wr.y,wr.z-.02*h),75),('_m_boots',(.42*h,-.95*h,.22*h),(0,-.03*h,.10*h),72)): L.cam('c'+n,p,t,l); L.comp(paint=0); L.shoot(out(n)); fs.append(out(n))
