import bpy,sys,math
from lcd import core as C,mat as M,look as L
a=C.args(); pct=int(a[0]); mode=a[1]; who=a[2].split(','); C.reset(); L.settings('CYCLES',res=(1920,1080) if mode=='line' else (350*len(who),470),pct=pct,samples=28,mb=False); x=0
W=dict(conductor=1.05,captain=.98,sailor_a=.98,sailor_b=.86,courier=.86,pip=.78,child=.66,elf_a=.8,elf_b=.8,elf_c=.8,elf_d=.8); N=dict(pip='PIP',conductor='CONDUCTOR',captain='CAPTAIN',sailor_a='SAILOR_A',sailor_b='SAILOR_B',courier='COURIER',child='CHILD',elf_a='ELF_A',elf_b='ELF_B',elf_c='ELF_C',elf_d='ELF_D'); tot=sum(W[w] for w in who); x=-tot/2; s=bpy.context.scene; bk=C.mesh('back',[(-12,2.2,0),(12,2.2,0),(12,2.2,8),(-12,2.2,8),(-12,-9,0),(12,-9,0)],[(0,1,2,3),(4,5,1,0)],mat=M.paint('bk','#5b6383','#343c5c','#9aa0b8',stroke=1.0,var=.5,rough=.95,bump=.1))
for i,w in enumerate(who):
    c=C.load('01_characters/%s.blend'%w,N[w],link_=False)[0]; r=[o for o in c.objects if o.type=='ARMATURE'][0]; o=bpy.data.objects.new(w,None); o.instance_type='COLLECTION'; o.instance_collection=c; C.link(o); pb=r.pose.bones; hd=(r.matrix_world@pb['head'].head); tp=max(v.co.z for q in c.objects if q.name.endswith('_skin') for v in q.data.vertices)
    if mode=='line': x+=W[w]/2; o.location=(x,0,0); o.rotation_euler=(0,0,math.radians(-14)); x+=W[w]/2
    else: k=.32/(tp-hd.z+.045); o.scale=(k,)*3; o.rotation_euler=(0,0,math.radians(-24)); X=(i-(len(who)-1)/2)*.40; o.location=(X,0,1.5-(hd.z+tp)/2*k); [r.__setitem__(q.split(':')[0],float(q.split(':')[1])) for q in a[3:]]; r.update_tag()
if mode=='line':
    L.cam(loc=(0,-8.6,1.35),target=(0,0,.96),lens=50) if tot>4.5 else L.cam(loc=(0,-4.6,.85),target=(0,0,.58),lens=44); L.light('AREA','key',(-3.6,-4.6,4.2),(0,0,1.1),900,'#ffd2a0',1.6); L.light('AREA','rim',(4.4,2.0,3.6),(0,0,1.1),800,'#7fa6ff',1.4); L.light('AREA','rim2',(-4.8,1.8,3.),(0,0,1.),450,'#9fb6ff',1.2); L.light('AREA','fill',(3.5,-5.5,1.6),(0,0,1.),160,'#b9c6ff',3.)
else:
    L.cam(loc=(0,-3.4,1.5),target=(0,0,1.5),lens=36*3.4/(.40*len(who))); L.light('AREA','key',(-1.6,-2.2,2.7),(0,0,1.5),95,'#ffd2a0',.8); L.light('AREA','rim',(2.2,1.2,2.4),(0,0,1.5),110,'#7fa6ff',.7); L.light('AREA','rim2',(-2.4,1.2,2.0),(0,0,1.5),50,'#9fb6ff',.6); L.light('AREA','fill',(1.8,-2.8,1.4),(0,0,1.5),18,'#b9c6ff',1.6)
L.world('#39476b','#55618a','#30343f',.5); L.comp(paint=.40,size=2.4); L.shoot(C.path('11_preview_renders','characters','%s_%s.png'%('lineup' if mode=='line' else 'heads',a[2].replace(',','-')[:30])))
