import bpy,sys,math,importlib
from mathutils import Vector
from lcd import core as C,mat as M,look as L
from chars.parts import *
a=C.args(); who=a[0]; pct=int(a[1]); mode=a[2] if len(a)>2 else 'turn'
C.reset(); L.settings('CYCLES',res=(1920,1080) if mode=='turn' else (1500,1500),pct=pct,samples=24,mb=False)
from chars import pip,adults as AA; ch={'pip':pip.build,'conductor':AA.conductor,'captain':AA.captain,'sailor_a':lambda:AA.sailor('stout'),'sailor_b':lambda:AA.sailor('lanky'),'courier':AA.courier,'child':AA.child,**{k.lower():(lambda k=k:pip.elf(k)) for k in pip.ELVES}}[who](); h=ch['h']; C.log('objects',len(ch['objs']),'faces',sum(len(o.data.polygons) for o,_ in ch['objs']))
if '--save' in a or 'save' in a: C.save('01_characters/%s.blend'%who)
back=C.mesh('back',[(-9,1.6,-.0),(9,1.6,0),(9,1.6,6),(-9,1.6,6),(-9,-6,0),(9,-6,0)],[(0,1,2,3),(4,5,1,0)],mat=M.paint('bk','#4a5470','#28304c','#8a90a8',stroke=1.2,var=.5,rough=.95,bump=.1)); back.data.shade_smooth()
if mode=='turn':
    s=bpy.context.scene; s.collection.children.unlink(ch['coll'])
    for i,r in enumerate((0,-38,-90,180)): o=bpy.data.objects.new('i%d'%i,None); o.instance_type='COLLECTION'; o.instance_collection=ch['coll']; o.location=((i-1.5)*h*.80,0,0); o.rotation_euler=(0,0,math.radians(r)); C.link(o)
    L.cam(loc=(0,-h*4.4,h*.78),target=(0,0,h*.50),lens=50)
elif mode=='feet': an_=math.radians(float(a[3])) if len(a)>3 else .4; L.cam(loc=(math.sin(an_)*1.2,-math.cos(an_)*1.2,.34),target=(.0,-.0,.13),lens=85)
else:
    f=ch['N']['head'][0]; t=(0,f[1]-.05,f[2]+.13*(h-f[2])/.30); d=(h-f[2])/.30; ang=math.radians(float(a[3]) if len(a)>3 and a[3].lstrip('-').isdigit() else 25); L.cam(loc=(math.sin(ang)*1.5*d,t[1]-math.cos(ang)*1.5*d,t[2]+.03),target=t,lens=95,fstop=5.6)
    for k in a[4:]:
        if '=' in k: q,v=k.split('='); ch['rig'][q]=float(v)
    ch['rig'].update_tag()
L.light('AREA','key',(-1.9*h,-2.6*h,2.5*h),(0,0,h*.7),95*h*h,'#ffd2a0',.9*h); L.light('AREA','rim',(2.6*h,1.3*h,2.2*h),(0,0,h*.6),130*h*h,'#7fa6ff',.8*h); L.light('AREA','rim2',(-2.8*h,1.2*h,1.7*h),(0,0,h*.6),60*h*h,'#9fb6ff',.6*h); L.light('AREA','fill',(2.2*h,-3.*h,1.1*h),(0,0,h*.6),16*h*h,'#b9c6ff',2.*h); L.world('#39476b','#55618a','#30343f',.42)
if "build" in a: raise SystemExit(0)
L.comp(paint=.42,size=2.6); L.shoot(C.path('11_preview_renders','characters','%s_%s.png'%(who,mode)))
