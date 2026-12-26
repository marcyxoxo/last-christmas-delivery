"""blender -P film/make.py -- <mode anim|test|prev|final> <shot> [frames a,b,c | a-b/step | all] [pct] [spp] [save] : builds one shot and renders missing frames (resumable)."""
import bpy, sys, os, time, importlib, traceback
from lcd import core as C, look as L
a=C.args(); mode,sid=a[0],a[1]; fr=a[2] if len(a)>2 else 'all'; pct=int(a[3]) if len(a)>3 else {'anim':34,'test':50,'prev':50,'final':100}[mode]; spp=int(a[4]) if len(a)>4 else {'anim':6,'test':12,'prev':12,'final':14}[mode]
C.reset(); from film import core as K; t=time.time(); fn=None
for m in('act1','act2','crash','act3','act4','act5','act6'):
    try: q=importlib.import_module('film.'+m)
    except ModuleNotFoundError as e:
        if 'film.'+m in str(e): continue
        raise
    if hasattr(q,sid): fn=getattr(q,sid)
K.setup(mode,pct,spp); s=K.Shot(sid); s.mode=mode; s.pct=pct; fn(s); K.hardcuts(getattr(s,'cuts',[])) if getattr(s,'cuts',None) else None; sc=bpy.context.scene; sc.camera=s.cam; sc.render.motion_blur_shutter=getattr(s,'shutter',.28 if sid[0]=='C' else .24); cy=sc.cycles; cy.volume_biased=True; cy.volume_step_rate=6.; cy.volume_max_steps=64; K.blur_only_movers(s); sc.view_settings.exposure=getattr(s,'expo',0.); C.log(sid,'built',round(time.time()-t,1),'s frames',s.n)
from real import kit as RK
if 'RAIL_coal' in bpy.data.materials: importlib.import_module('film.act2').coalblack()
A1=sid in('S01','S02','S03','S04','S05','S06')
if A1: s.gain=getattr(s,'gain',(.985,1.,1.045)); s.expo=getattr(s,'expo',None) or .30; sc.render.motion_blur_shutter=.06 if sid=='S05' else .14
RK.grade(getattr(s,'expo',0.),contrast='AgX - High Contrast' if A1 else 'AgX - Medium High Contrast',gain=getattr(s,'gain',(1,1,1)),sat=getattr(s,'sat',1.))
if 'save' in a: C.save('09_cameras/shots/%s.blend'%sid)
F=[] if fr=='none' else range(1,s.n+1,2) if fr=='twos' else range(1,s.n+1,2) if fr=='all' and mode=='anim' else range(1,s.n+1) if fr=='all' else ([int(x) for x in fr.split(',')] if '-' not in fr else range(int(fr.split('-')[0]),int(fr.split('-')[1].split('/')[0])+1,int(fr.split('/')[1]) if '/' in fr else 1)); ext='.jpg' if mode in('anim','final') else '.png'; d=K.out(mode,sid); n=0; t=time.time()
for f in F:
    p='%s%04d%s'%(d,f,ext)
    if mode in('anim','prev','final') and os.path.exists(p) and os.path.getsize(p)>2000: continue
    sc.frame_set(f); sc.render.filepath=p+'.tmp'+ext; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp'+ext,p); n+=1
C.log(sid,'rendered',n,'frames',round((time.time()-t)/max(n,1),2),'s/frame')
