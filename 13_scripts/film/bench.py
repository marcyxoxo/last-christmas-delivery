"""bench.py <shot> <frame> : where does a Cycles frame spend its time?"""
import bpy,sys,time,importlib
from lcd import core as C, look as L
sid,f=C.args()[0],int(C.args()[1]); C.reset(); from film import core as K
fn=None
for m in('act1','act2','act3','act4','act5'):
    q=importlib.import_module('film.'+m); fn=getattr(q,sid,fn)
K.setup('final',100,48); s=K.Shot(sid); s.mode='test'; s.pct=100; fn(s); sc=bpy.context.scene; sc.camera=s.cam; L.comp(); sc.render.filepath=C.path('11_preview_renders','bench',sid+'.png')
def go(tag,fr): sc.frame_set(fr); t=time.time(); bpy.ops.render.render(write_still=True); C.log(sid,tag,round(time.time()-t,1),'s')
cy=sc.cycles; K.blur_only_movers(s); cy.samples=24; go('warm-up',f)
def shot(tag,fr,**k):
    old={a:getattr(cy,a) for a in k}; [setattr(cy,a,b) for a,b in k.items()]; sc.render.filepath=C.path('11_preview_renders','bench','%s_%s.png'%(sid,tag)); go(tag,fr); [setattr(cy,a,b) for a,b in old.items()]
shot('base24',f+1); shot('spp12',f+1,samples=12); shot('bounce3',f+1,max_bounces=3,diffuse_bounces=2,glossy_bounces=2,transmission_bounces=3); shot('adapt10',f+1,adaptive_threshold=.12,adaptive_min_samples=8); shot('nolighttree',f+1,use_light_tree=False)
h=[o for o in bpy.data.objects if 'haze' in o.name.lower()]; [setattr(o,'hide_render',True) for o in h]; shot('nohaze%d'%len(h),f+1); [setattr(o,'hide_render',False) for o in h]; sc.render.use_compositing=False; shot('nocomp',f+1)
