"""blender -P prof.py -- shot frame pct spp 'expr;;expr' ... : renders one frame once per setting and times it"""
import bpy,sys,time,importlib
from lcd import core as C
a=C.args(); C.reset(); from film import core as K
for m in('act1','act2','crash','act3','act4','act5'):
    q=importlib.import_module('film.'+m)
    if hasattr(q,a[0]): fn=getattr(q,a[0])
K.setup('test',int(a[2]),int(a[3])); s=K.Shot(a[0]); s.mode='test'; s.pct=int(a[2]); fn(s); sc=bpy.context.scene; sc.camera=s.cam; K.blur_only_movers(s); from real import kit as RK; RK.grade(getattr(s,'expo',0.),gain=getattr(s,'gain',(1,1,1)),sat=getattr(s,'sat',1.)); c=sc.cycles
C.log([p for p in dir(c) if 'vol' in p],{p:getattr(c,p) for p in dir(c) if 'vol' in p}, 'bounces',c.max_bounces,c.diffuse_bounces,c.volume_bounces)
for i,x in enumerate(['pass','pass']+a[4:]):
    try: exec(x.replace(';;','\n'))
    except Exception as e: C.log('ERR',x,e); continue
    sc.frame_set(int(a[1])+(i==0)); sc.render.filepath=C.path('11_preview_renders','shots','prof_%s_%d.png'%(a[0],i)); t=time.time(); bpy.ops.render.render(write_still=True); C.log('PROF',i,round(time.time()-t,1),'s',x[:80])
