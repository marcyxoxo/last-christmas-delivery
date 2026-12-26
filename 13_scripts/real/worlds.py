"""One call per world: turns the film's sets into real-looking places."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, look as L
from real import kit as R
D=math.radians
def sun(el,az,power,col,size=.8): return L.light('SUN','sun',(0,0,50),None,power,col,size,rot=(D(90-el),0,D(az)))   # az: the direction the light travels, 0 = +Y, -90 = +X
def peaks(s,trees=1,far=True,sunp=9.,expo=.55):
    from peaks import peaks as PK
    h=PK.load(link=False,light=False); hz=('#7f86b4',6000.,.72); g=lambda n: [o for o in bpy.data.objects if o.name.startswith(n) and o.type=='MESH']
    [setattr(o,'hide_render',True) for o in g('PEAKS_far')]; R.swaptrees(lod=trees)
    R.swap([(('PEAKS_snow_soft','PEAKS_snow_roof'),lambda m:R.snow(m,1.2)),(('PEAKS_terrain_near',),lambda m:R.alp(m,True,cover=.62,haze=hz)),(('PEAKS_terrain_mid',),lambda m:R.alp(m,False,cover=.60,haze=hz,mscale=.35)),(('PEAKS_stone_h','PEAKS_stone_dk'),lambda m:R.wallstone(m)),(('PEAKS_river_ice',),lambda m:R.lakeice(m,scale=.7)),(('PEAKS_rock_near',),lambda m:R.alp(m,True,cover=.80))])
    if far:
        mt=R.alp(bpy.data.materials.new('REAL_alp'),False,cover=.62,haze=hz); d=R.dem('lauterbrunnen',(120,1750),.42,0,clear=[(90,40,330,760)],zoff=-370,mat=mt,crop=(.10,.05,.95,.95)); mid=g('PEAKS_mid')[0]; R.forest('dem',d,16000,-200,430,.60,box=(-1900,250,2100,3600)); R.forest('mid',mid,5200,-80,330,.58,clear=[(75,0,60)],hmin=8,hmax=20,seed=5)
    R.sky('belfast_sunset_puresky',.62,20,cam=1.05,sat=1.15,tint='#cdd8ff'); sun(5.5,-52,sunp,'#ff8f58'); s.cam.data.clip_end=60000; s.real=True; s.expo=expo; return h
def massif(at,spot=(6000,-4000),rot=0.,mat=None,half=10500.,ahead=6500.,ref=2950.,res=900,detail=44.,scale=1.):
    """The Jungfrau massif at true size, moved so that the chosen real spot lies under the team and +X looks along it."""
    n=1536*26.3; a=D(rot); f=(math.cos(-a),math.sin(-a)); c=(spot[0]+ahead*f[0],spot[1]+ahead*f[1]); u,v=.5+c[0]/n,.5-c[1]/n; h=half/n; return R.dem('jungfrau',(at[0]+ahead*scale,at[1]),scale,rot,zoff=at[2]-ref*scale,mat=mat,crop=(max(0,u-h),max(0,v-h),min(1,u+h),min(1,v+h)),res=res,detail=detail)
def alpsnight(s,at,dawn=0.,sea=True,auro=1.,expo=1.15,trees=True,t0=0.,moon_=(21,-74),spot=(6000,-4000),rot=0.,seatop=-150.,skyp=.042,dens=.012,near=0.):
    """Flight world: real peaks under moonlight, valleys full of cloud, aurora over the open side. at = where the team flies, camera looks towards +X."""
    ng=dawn<.3; hz=('#33476f',24000.,.78) if ng else ('#a99bb8',20000.,.85); mt=R.alp(bpy.data.materials.new('REAL_night_alp'),False,cover=.56,haze=hz,mscale=.95); d=massif(at,spot,rot,mt)
    if trees: R.forest('night',d,8000,at[2]-1500,at[2]-900,.6,hmin=18,hmax=34)
    if sea: R.cloudsea('SEA',at[2]+seatop,22000,(at[0]+7000,at[1]),depth=420,dens=dens,amp=120.,scale=1/1500.,glow=('#5f86b8',.010) if ng else ('#c9a7b8',.10))
    R.sky('qwantani_night_puresky' if ng else 'qwantani_sunrise_puresky',skyp if ng else .5,150,cam=2.4 if ng else 1.25,tint='#a9c0ff' if ng else '#ffffff'); R.moon(moon_[0],moon_[1],2.3 if ng else .25)
    if near: R.cloudsea('SKIM',at[2]+near,1500,(at[0]+250,at[1]-120),depth=90,dens=.030,amp=34.,scale=1/150.,glow=('#5f86b8',.006) if ng else ('#d9b0b8',.10),drift=(0,14.),seed=3.)
    if auro: R.aurora('AUR1',(at[0]+10500,at[1]+5200,at[2]),24000,7600,3300,1.15*auro,seed=4,t0=t0,rot=58,folds=1.9); R.aurora('AUR2',(at[0]+17000,at[1]-3000,at[2]),30000,8800,4600,.75*auro,seed=9,layers=8,t0=t0+7,rot=96,folds=2.3); L.light('SUN','aurlight',(0,0,0),None,.22*auro,'#58f0a0',35,rot=(D(58),0,D(115)))
    s.cam.data.clip_end=90000; s.expo=expo; s.real=True; c=bpy.context.scene.cycles; c.volume_bounces=1; c.max_bounces=8; return d

def icestation(s,expo=.55,auro=1.,t0=0.,view=0.,skyp=.05,lamps=True):
    """Sea ice at night: real lake ice and drifted snow, the massif across the bay, aurora, moon. view = compass angle the cameras look along (0 = +X, 90 = +Y)."""
    from deep import icestation as IC
    h=IC.load(sky=False,light=False,mist=0.); R.swap([(('LCD_snow_deep',),lambda m:R.snow(m,1.5)),(('DEEP_blue_ice','DEEP_ice_edge'),lambda m:R.lakeice(m,snowy=.10,scale=1.4)),(('DEEP_berg',),lambda m:R.lakeice(m,depth=(.12,.26,.32),snowy=.75,crack=.5,scale=.5))])
    a=D(view); c,q=math.cos(a),math.sin(a); mt=R.alp(bpy.data.materials.new('REAL_shore_alp'),False,cover=.52,haze=('#1d2c50',5200.,.80),mscale=.85); w=a-D(84); lx,ly=120*math.cos(w)-2050*math.sin(w),120*math.sin(w)+2050*math.cos(w); o=R.dem('lauterbrunnen',(lx,ly),.42,view-84,clear=[(0,0,640,1000)],zoff=-330,mat=mt,crop=(.10,.05,.95,.95)); R.forest('shore',o,12000,4,420,.58,hmin=10,hmax=22)
    R.sky('qwantani_night_puresky',skyp,150,cam=2.6,tint='#a9c0ff'); rot=lambda x,y: (x*c-y*q,x*q+y*c); m=R.moon(24,math.degrees(math.atan2(*[rot(.55,-.84)[0],-rot(.55,-.84)[1]])),1.7)
    if auro:
        p1,p2=rot(10500,4200),rot(17000,-4000); R.aurora('AUR1',(*p1,0),24000,7600,2500,1.15*auro,seed=4,t0=t0,rot=58+view,folds=1.9); R.aurora('AUR2',(*p2,0),30000,8800,3600,.75*auro,seed=9,layers=8,t0=t0+7,rot=96+view,folds=2.3); L.light('SUN','aurlight',(0,0,0),None,.20*auro,'#58f0a0',35,rot=(D(58),0,D(115+view)))
    R.cloudsea('ICEFOG',5.,2600,(600*c,600*q),depth=14,dens=.0006,amp=7.,scale=1/160.,col='#cfdcf0'); s.cam.data.clip_end=90000; s.expo=expo; s.real=True; bpy.context.scene.cycles.volume_bounces=1; return h

def village(s,roof=True,expo=.45,dawn=.5,sunaz=None,far=True):
    """The last village just before sunrise: real snow, scanned firs, real ridges, photographed dawn sky."""
    from peaks import village as VG
    h=VG.load(roof=roof,light=False) if 'light' in VG.load.__code__.co_varnames else VG.load(roof=roof); hz=('#a48fb0',5200.,.75); loc=[]
    for o in list(bpy.data.objects):   # linked set: make what we change local
        if o.library and (o.name.startswith('PEAKS_pine_')): loc.append(o)
    if any(m.library for m in bpy.data.materials if m.name.startswith('PEAKS_')): bpy.ops.object.make_local(type='ALL')
    R.swaptrees(lod=1); R.swap([(('PEAKS_snow_soft','PEAKS_snow_roof','PEAKS_snow_hero'),lambda m:R.snow(m,1.1)),(('PEAKS_vl_near',),lambda m:R.alp(m,True,cover=.60,haze=hz)),(('PEAKS_vl_mid','PEAKS_vl_far'),lambda m:R.alp(m,False,cover=.58,haze=hz,mscale=.35)),(('PEAKS_stone_h','PEAKS_stone_dk'),lambda m:R.wallstone(m,'old_stone_wall_02',1.7))])
    if far: mt=R.alp(bpy.data.materials.new('REAL_dawn_alp'),False,cover=.60,haze=hz); d=R.dem('lauterbrunnen',(700,2300),.42,-25,clear=[(0,0,620,1150)],zoff=-420,mat=mt,crop=(.10,.05,.95,.95)); R.forest('dawn',d,9000,-250,380,.6,hmin=9,hmax=22)
    R.sky('qwantani_sunrise_puresky',.34,-35,cam=1.1,sat=1.05,tint='#dfe0ff'); sun(4.5,115,3.2,'#ffa06a'); s.cam.data.clip_end=60000; s.expo=expo; s.real=True; return h
def under(parts='open',haze=.040,col='#0f4a63',bright=.42,fish=True,**k):
    """Below the frozen sea: natural ice light, deeper and bluer water, no drawn cracks."""
    from deep import deep as DP
    h=DP.load(parts,haze_=0,**k); R.swap([(('DEEP_ice_ceiling',),lambda m:R.underice(m,glow=.95)),(('DEEP_ice_cave',),lambda m:R.underice(m,glow=.55,scale=1.6,bright=.52)),(('DEEP_ice_pillar',),lambda m:R.underice(m,glow=.5,scale=1.8,bright=.50))]); h['haze']=DP.haze(haze,col,bright); m=bpy.data.materials.get('DEEP_shaft_light')
    if m: # wide soft light instead of a fan of thin streaks
        DP.shafts(.17); [n.inputs['Scale'].__setattr__('default_value',.85) for n in m.node_tree.nodes if n.type=='TEX_NOISE']
    m=bpy.data.materials.get('REAL_opening') or bpy.data.materials.new('REAL_opening'); t=R.begin(m); p=t.pos(); w=t.v('ADD',p,t.scale(t.v('SUBTRACT',t.noise(p,.5,3,col=True),(.5,.5,.5)),2.6)); f=t.rng(t.noise(t.stretch(w,(1,.45,1)),.35,4,.55),.32,.70); t.L.new(t.n('ShaderNodeEmission',{'Color':t.mix(f,(.16,.46,.58,1),(.62,.86,.93,1)),'Strength':1.25}).outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0])
    for o in bpy.data.objects:
        if o.name.startswith('DEEP_opening') and o.type=='MESH' and not o.hide_render:
            o.hide_render=True; rg=np.random.default_rng(6); a=np.linspace(0,2*np.pi,220,endpoint=False); rr=9.6*(1+.13*np.sin(2*a+.6)+.09*np.sin(5*a+2)+.05*np.sin(11*a+1)+.03*np.sin(23*a)+.018*rg.normal(0,1,220)); C.mesh('REAL_hole',np.c_[9+rr*np.cos(a),7+rr*np.sin(a),np.full(220,-.95)],[tuple(range(220))],mat=m,finish_=False)
        if o.name.startswith('DEEP_hang_ice') and not o.modifiers.get('pit'): tx=bpy.data.textures.get('icepit') or bpy.data.textures.new('icepit','CLOUDS'); tx.noise_scale=.9; tx.noise_depth=3; q=o.modifiers.new('sub','SUBSURF'); q.levels=q.render_levels=2; q=o.modifiers.new('pit','DISPLACE'); q.texture=tx; q.strength=.34; q.mid_level=.5; q.texture_coords='GLOBAL'; o.data.shade_smooth()
        if parts=='open' and o.type=='MESH' and (o.name.startswith('DEEP_hang_ice') or (o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('DEEP_ice_pillar'))): o.hide_render=True   # faceted stand-in icicles: the relief of the sheet itself reads as real ice
        if not fish and any(k_ in o.name.lower() for k_ in('fish','school')): o.hide_render=True
    L.world('#0f5a70','#0a3a4e','#03141c',.45); return h
def realtree(hm):
    """The Christmas tree becomes a scanned fir in the same place; lights, garlands and ornaments stay."""
    o=bpy.data.objects.get('SKY_home_tree'); at=Vector((1.72,1.62,0)); 
    if o: o.hide_render=True
    F=R.firs(0 if False else 1,0.,(1,)); f=max(F,key=lambda q:q.dimensions.z); m2=f.data.copy(); z=max(v.co.z for v in m2.vertices); lo=.10*z; H=2.42; k=H/(z-lo); m2.transform(Matrix.Translation((0,0,-lo))); 
    v=C.co(m2)*k; v=v[:]; v[:,:2]*=1.02; v[:,2]=np.maximum(v[:,2],.02); C.set_co(m2,v); q=bpy.data.objects.new('REAL_xmastree',m2); q.location=at; C.link(q)
    for i,r in enumerate((1.9,4.1)): w=bpy.data.objects.new('REAL_xmastree%d'%i,m2); w.location=at; w.rotation_euler=(0,0,r); w.scale=(.96,.96,.97-.02*i); C.link(w)
    return q
