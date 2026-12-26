import bpy,sys,time
from lcd import core as C,look as L
a=C.args(); C.reset(); from film import core as K, act2
from real import kit as R
from peaks import peaks as PK
K.setup('test',int(a[1]),int(a[2])); PK_load=PK.load; PK.load=lambda **k: PK_load(link=False,light=False); s=K.Shot(a[0]); s.mode='gray'; s.pct=50; getattr(act2,a[0])(s); sc=bpy.context.scene
for n in('PEAKS_near','PEAKS_mid','PEAKS_far','PEAKS_sea'):
    for o in bpy.data.objects:
        if o.name.startswith(n) and o.type=='MESH': b=[o.matrix_world@__import__('mathutils').Vector(q) for q in o.bound_box]; C.log(o.name,'x',round(min(q.x for q in b)),round(max(q.x for q in b)),'y',round(min(q.y for q in b)),round(max(q.y for q in b)),'z',round(min(q.z for q in b)),round(max(q.z for q in b)))
t=time.time(); hz=('#8d86a8',5200.,.80)
for o in bpy.data.objects:
    if o.name.startswith(('PEAKS_far','PEAKS_mid')): o.hide_render=o.name.startswith('PEAKS_far')
R.swaptrees(); R.swap([(('PEAKS_snow_soft','PEAKS_snow_roof'),lambda m:R.snow(m,1.2)),(('PEAKS_terrain_near',),lambda m:R.alp(m,True,cover=.62,haze=hz)),(('PEAKS_terrain_mid',),lambda m:R.alp(m,False,cover=.60,haze=hz,mscale=.35)),(('PEAKS_stone_h','PEAKS_stone_dk'),lambda m:R.wallstone(m))])
mt=R.alp(bpy.data.materials.new('REAL_alp'),False,cover=.62,haze=hz); D=R.dem('lauterbrunnen',(120,1750),.42,0,clear=[(90,40,330,760)],zoff=-370,mat=mt,crop=(.10,.05,.95,.95)); mid=bpy.data.objects['PEAKS_mid']; R.forest('dem',D,16000,-200,430,.60,box=(-1900,250,2100,3600)); R.forest('mid',mid,5200,-80,330,.58,clear=[(75,0,60)],hmin=8,hmax=20,seed=5); C.log('real world',round(time.time()-t,1),'s')
R.sky('belfast_sunset_puresky',.55,float(a[4]) if len(a)>4 else 0,cam=1.,sat=1.1,tint='#cfd8ff'); import math; L.light('SUN','sun',(0,0,50),None,7.5,'#ff9c62',.8,rot=(math.radians(83.5),0,math.radians(float(a[5]) if len(a)>5 else 112))); s.cam.data.clip_end=60000; R.grade(); sc.camera=s.cam
for f in a[3].split(','): L.shoot(C.path('11_preview_renders','real','%s_%s.png'%(a[0],f)),int(f))
