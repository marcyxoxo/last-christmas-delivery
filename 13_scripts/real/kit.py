"""Real-world look: scanned surfaces, scanned firs, real elevation, photographed skies. Characters keep their own materials."""
import bpy, math, numpy as np, os
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
T=M.T; PH=lambda *a: C.path('downloads','ph',*a)
def img(asset,kind,data=False):
    d=PH(asset,'x')[:-1]; f=next(x for x in os.listdir(d) if x.startswith(asset+'_'+kind)); i=bpy.data.images.load(d+f,check_existing=True); i.colorspace_settings.name='Non-Color' if data else 'sRGB'; return i
class S(T):
    """Box-projected scans in world metres, so any mesh takes them without UVs."""
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def box(s,asset,kind,p,m,data=False,rot=(0,0,0)): x=s.n('ShaderNodeTexImage',projection='BOX',projection_blend=.35,interpolation='Cubic'); x.image=img(asset,kind,data); s.L.new(s.n('ShaderNodeMapping',{'Vector':p,'Scale':(1/m,)*3,'Rotation':rot}).outputs[0],x.inputs[0]); return x.outputs[0]
    def bw(s,c): return s.n('ShaderNodeRGBToBW',{0:c}).outputs[0]
    def two(s,asset,kind,p,m,data=False,mask=None):
        """Same scan at two scales and angles, mixed by noise: hides the tiling."""
        a,b=s.box(asset,kind,p,m,data),s.box(asset,kind,p,m*2.7,data,(.4,.7,1.1)); return s.mix(mask if mask is not None else s.rng(s.noise(p,.35/m,3),.40,.60),a,b)
def begin(m): m.use_nodes=True; m.node_tree.nodes.clear(); return S(m.node_tree)
def snowlayer(t,p,m=1.6):
    """Colour, roughness, height of real snow: wind texture, grains, cold cast in the hollows."""
    c=t.two('snow_02','diff',p,m); g=t.bw(c); h=t.m('ADD',t.bw(t.two('snow_02','disp',p,m,True)),t.m('MULTIPLY',t.bw(t.box('snow_field_aerial','disp',p,m*9,True)),1.4)); col=t.mix(t.rng(g,.35,.85),(.70,.76,.86,1),(.90,.915,.94,1)); return col,h
def snow(m,scale=1.6,bump=1.,sss=.18):
    t=begin(m); p=t.pos(); col,h=snowlayer(t,p,scale); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.62,'Subsurface Weight':sss,'Subsurface Scale':.04,'Subsurface Radius':(.5,.75,1.),'Specular IOR Level':.35}); sp=t.n('ShaderNodeTexVoronoi',{'Vector':p,'Scale':520.}); gl=t.m('GREATER_THAN',t.n('ShaderNodeSeparateColor',{0:sp.outputs[1]}).outputs[0],.985); t.set(b,'Coat Weight',t.m('MULTIPLY',gl,.8)); t.set(b,'Coat Roughness',.12)
    t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':min(1.,.55*bump),'Distance':.05*scale,'Height':h}).outputs[0]); t.L.new(b.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); return m
def alp(m,near=True,line=0.,rock=('rock_face_03','cliff_side'),cover=.60,haze=None,mscale=1.):
    """Mountain surface: snow lies where the slope allows it, scanned rock breaks through on steep faces, with dusted ledges."""
    t=begin(m); g=t.n('ShaderNodeNewGeometry'); p=g.outputs['Position']; k=(3.2 if near else 46.)*mscale; nz=t.n('ShaderNodeSeparateXYZ',{0:g.outputs['Normal']}).outputs[2]
    r=t.two(rock[0],'diff',p,k); r2=t.two(rock[1],'diff',p,k*5.5); rc=t.mix(.5,r,r2); rc=t.n('ShaderNodeHueSaturation',{'Saturation':.18,'Value':.58,'Color':rc}).outputs[0]; rh=t.m('ADD',t.bw(t.two(rock[0],'disp',p,k,True)),t.m('MULTIPLY',t.bw(t.box(rock[1],'disp',p,k*5.5,True)),2.2)); sc,sh=snowlayer(t,p,1.8 if near else 34.*mscale)
    n1=t.noise(p,.9/k,6,.68); n2=t.noise(t.stretch(p,(1,1,.35)),4.5/k,4,.6); cov=t.m('ADD',nz,t.m('ADD',t.m('MULTIPLY',t.m('SUBTRACT',n1,.5),.62),t.m('ADD',t.m('MULTIPLY',t.m('SUBTRACT',n2,.5),.30),t.m('MULTIPLY',t.m('SUBTRACT',.5,t.bw(t.two(rock[0],'disp',p,k,True))),.34 if near else .13)))); f=t.rng(cov,cover-.05,cover+.06)
    col=t.mix(f,rc,sc); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':t.fmix(f,.88,.60),'Specular IOR Level':.3}); 
    if near: t.set(b,'Subsurface Weight',t.m('MULTIPLY',f,.15)); t.set(b,'Subsurface Scale',.04); t.set(b,'Subsurface Radius',(.5,.75,1.))
    nb=t.n('ShaderNodeBump',{'Strength':.9,'Distance':k*.10,'Height':t.fmix(f,t.m('MULTIPLY',rh,.55),t.m('ADD',t.m('MULTIPLY',sh,.16),.32))}).outputs[0]; t.set(b,'Normal',nb); out=b.outputs[0]
    if haze: # aerial perspective by true distance, camera rays only
        col_,d0,mx=haze; cd=t.n('ShaderNodeCameraData').outputs[2]; f2=t.m('MULTIPLY',t.m('SUBTRACT',1.,t.m('EXPONENT',t.m('DIVIDE',cd,-d0))),mx); lp=t.n('ShaderNodeLightPath').outputs[0]; e=t.n('ShaderNodeEmission',{'Color':M.rgb(col_),'Strength':1.}); out=t.n('ShaderNodeMixShader',{0:t.m('MULTIPLY',f2,lp),1:out,2:e.outputs[0]}).outputs[0]
    t.L.new(out,t.n('ShaderNodeOutputMaterial').inputs[0]); return m
def snowtop(m,amount=.5,lo=.25,world=True):
    """Lay snow on the upward faces of an existing scanned material (branches, rocks, roofs)."""
    if m.get('snowed'): return m
    m['snowed']=1; t=S(m.node_tree); o=next(x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output); b=o.inputs[0].links[0].from_socket; g=t.n('ShaderNodeNewGeometry'); nz=t.m('ABSOLUTE',t.n('ShaderNodeSeparateXYZ',{0:g.outputs['Normal']}).outputs[2]); up=t.m('SUBTRACT',1.,g.outputs['Backfacing']); p=g.outputs['Position']; f=t.rng(t.m('ADD',nz,t.m('MULTIPLY',t.m('SUBTRACT',t.noise(p,3.2,4,.65),.5),.9)),1.05-amount,1.22-amount,0,.97)
    pr=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None); al=pr.inputs['Alpha'] if pr else None; s=t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.86,.89,.94,1),'Roughness':.6,'Subsurface Weight':.2,'Subsurface Scale':.02,'Subsurface Radius':(.5,.75,1.)}); 
    if al is not None and al.is_linked: t.L.new(al.links[0].from_socket,s.inputs['Alpha'])
    t.L.new(t.n('ShaderNodeMixShader',{0:f,1:b,2:s.outputs[0]}).outputs[0],o.inputs[0]); return m
FIR=[('fir_tree_01','fir_tree_01_1k.blend','fir_tree_01_%s_LOD%d',('a','b','c')),('fir_sapling_medium','fir_sapling_medium_1k.blend','fir_sapling_medium_%s_LOD%d',('a','b','c'))]
def firs(lod=1,snowy=.52,kinds=(0,1)):
    """Scanned firs with snow on their branches, standing on the origin."""
    o=[]
    for k in kinds:
        d,f,pat,v=FIR[k]; nm=[pat%(q,lod) for q in v]
        with bpy.data.libraries.load(PH(d,f),link=False) as (a,b): b.objects=[n for n in nm if n in a.objects]
        for q in b.objects: [snowtop(m,snowy if 'twig' in m.name else snowy*.6) for m in q.data.materials if m]; q.modifiers.clear(); o.append(q)
    return o
def swaptrees(prefix='PEAKS_pine_',lod=1,snowy=.52):
    """Give every scattered stand-in pine the mesh of a scanned fir of the same height."""
    F=firs(lod,snowy); n=0; F.sort(key=lambda q:-q.dimensions.z)
    src={}
    for o in list(bpy.data.objects):
        if o.name.startswith(prefix) and o.type=='MESH': src.setdefault(o.data,[]).append(o)
    for i,(me,obs) in enumerate(sorted(src.items(),key=lambda q:q[0].name)):
        h=max(v.co.z for v in me.vertices); f=F[(i*2+(i//3))%len(F)] if h>7 else F[3+i%3]; m2=f.data.copy(); k=h/max(v.co.z for v in m2.vertices)*1.08; m2.transform(Matrix.Rotation(i*1.3,4,'Z')@Matrix.Scale(k,4))
        for o in obs: o.data=m2; n+=1
    C.log('real firs on',n,'sources'); return F
def sky(hdr,power=1.,rot=0.,tint=None,sat=1.,ground=None,blur=0.,cam=1.):
    """Photographed sky. power lights the scene, cam scales what the lens sees."""
    w=bpy.data.worlds.new('realsky'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); t=S(nt); d=t.n('ShaderNodeTexCoord').outputs['Generated']; e=t.n('ShaderNodeTexEnvironment'); f=[x for x in os.listdir(PH(hdr,'x')[:-1])][0]; e.image=bpy.data.images.load(PH(hdr,f),check_existing=True); t.L.new(t.n('ShaderNodeMapping',{'Vector':d,'Rotation':(0,0,math.radians(rot))}).outputs[0],e.inputs[0]); c=e.outputs[0]
    if sat!=1.: c=t.n('ShaderNodeHueSaturation',{'Saturation':sat,'Color':c}).outputs[0]
    if tint: c=t.mix(1.,c,M.rgb(tint),'MULTIPLY')
    if ground: c=t.mix(t.rng(t.n('ShaderNodeSeparateXYZ',{0:d}).outputs[2],.0,-.10),c,M.rgb(ground))
    lp=t.n('ShaderNodeLightPath').outputs[0]; b=t.n('ShaderNodeBackground',{'Color':c,'Strength':t.fmix(lp,power,power*cam)}); t.L.new(b.outputs[0],t.n('ShaderNodeOutputWorld').inputs[0]); w.cycles.sampling_method='AUTOMATIC'; return w
def dem(name,place,scale=1.,rot=0.,size=None,res=640,clear=None,zoff=0.,detail=18.,sink=140.,mat=None,crop=None):
    """Real mountains. crop=(u0,v0,u1,v1) of the tile set; place = where the crop's centre goes; clear=[(x,y,r0,r1),...] keeps the film's own near terrain free."""
    q=np.load(C.path('downloads','dem',name+'.npz')); H=q['h'].astype(float); px=float(q['px']); n=len(H); u0,v0,u1,v1=crop or (0,0,1,1); X=np.linspace(u0*(n-1),u1*(n-1),res); Y=np.linspace(v0*(n-1),v1*(n-1),res); xi,yi=np.floor(X).astype(int).clip(0,n-2),np.floor(Y).astype(int).clip(0,n-2); fx,fy=X-xi,Y-yi; G=lambda a,b: H[np.ix_(yi+b,xi+a)]; h=(G(0,0)*(1-fx)+G(1,0)*fx)*(1-fy)[:,None]+(G(0,1)*(1-fx)+G(1,1)*fx)*fy[:,None]
    xx,yy=np.meshgrid((X-X.mean())*px,-(Y-Y.mean())*px); a=math.radians(rot); wx=(xx*math.cos(a)-yy*math.sin(a))*scale+place[0]; wy=(xx*math.sin(a)+yy*math.cos(a))*scale+place[1]; gy,gx=np.gradient(h,px*(X[1]-X[0])); sl=np.clip(np.hypot(gx,gy),0,1.6); P=np.c_[wx.ravel(),wy.ravel()]; w=C.fbm(P,1/(260*scale),6,3,.56,True)*detail*2.2-detail+C.fbm(P,1/(70*scale),4,5,.55)*detail*.55; z=(h.ravel()+w*(.25+sl.ravel()))*scale+zoff
    for (cx,cy,r0,r1) in clear or []: d=np.hypot(P[:,0]-cx,P[:,1]-cy); z=np.where(d<r1,z-(1-C.smoothstep(r0,r1,d))*(np.maximum(z,-50)+sink),z)
    i,j=np.meshgrid(np.arange(res-1),np.arange(res-1),indexing='ij'); b=(i*res+j).ravel(); F=np.c_[b,b+res,b+res+1,b+1]; o=C.mesh('REAL_'+name,np.c_[P,z],F,mat=mat,smooth=180,finish_=False); o.data.shade_smooth(); return o
def swap(rules):
    """rules: list of (name prefixes, function(material)). Applied to every material in the file."""
    n=0
    for m in list(bpy.data.materials):
        for pre,fn in rules:
            if m.name.startswith(pre): fn(m); n+=1; break
    return n
def grade(exposure=0.,contrast='AgX - Medium High Contrast',bloom=.10,vig=.18,grain=.0,gain=(1.,1.,1.),sat=1.0,lift=(1,1,1),gamma=(1,1,1)): L.comp(paint=0,bloom=bloom,lift=lift,gamma=gamma,gain=gain,sat=sat,vig=vig,disp=.0025,thr=1.4); s=bpy.context.scene; s.view_settings.look=contrast; s.view_settings.exposure=exposure
def wallstone(m,asset='rustic_stone_wall',metres=2.6,value=.75,snowy=.35):
    """Scanned masonry by box projection, a little snow on the ledges."""
    t=begin(m); p=t.pos(); c=t.n('ShaderNodeHueSaturation',{'Saturation':.75,'Value':value,'Color':t.box(asset,'diff',p,metres)}).outputs[0]; st=t.noise(t.stretch(p,(1,1,.25)),.9,5,.65); c=t.mix(t.rng(st,.48,.72,0,.55),c,(.05,.052,.06,1)); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.9}); t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':1.,'Distance':.09,'Height':t.bw(t.box(asset,'disp',p,metres,True))}).outputs[0]); t.L.new(b.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); return snowtop(m,snowy)
def forest(name,ground,n,zlo,zhi,slope=.62,src=None,box=None,clear=(),lod=2,seed=3,hmin=9.,hmax=24.,clump=1/160.):
    """Scanned firs scattered over real slopes: below the tree line, not on cliffs, in natural stands."""
    me=ground.data; rg=np.random.default_rng(seed); v=C.co(me); F=np.empty(len(me.polygons)*4,np.int32); me.polygons.foreach_get('vertices',F); F=F.reshape(-1,4); a,b,c=v[F[:,0]],v[F[:,1]],v[F[:,2]]; ctr=(a+c)/2; nn=np.cross(b-a,c-a); ar=np.linalg.norm(nn,axis=1); nz=np.abs(nn[:,2])/np.maximum(ar,1e-9); ok=(nz>slope)&(ctr[:,2]>zlo)&(ctr[:,2]<zhi)
    if box: ok&=(ctr[:,0]>box[0])&(ctr[:,0]<box[2])&(ctr[:,1]>box[1])&(ctr[:,1]<box[3])
    for (x,y,r) in clear: ok&=np.hypot(ctr[:,0]-x,ctr[:,1]-y)>r
    d=C.fbm(ctr[:,:2],clump,4,7); w=ar*np.clip(.5+1.7*d,0,1)*C.smoothstep(zhi,zhi-(zhi-zlo)*.35,ctr[:,2]+d*40)*ok
    if w.sum()==0: return None
    i=rg.choice(len(w),n,p=w/w.sum()); q=rg.random((n,2)); f=(q.sum(1)>1); q[f]=1-q[f]; pts=a[i]+(b[i]-a[i])*q[:,:1]+(c[i]-a[i])*q[:,1:]; pts[:,2]-=.35; col=bpy.data.collections.get('REAL_FIRS_%d'%lod)
    if not col:
        col=bpy.data.collections.new('REAL_FIRS_%d'%lod); 
        for k,o in enumerate(firs(lod,.55)): z=max(p.co.z for p in o.data.vertices); m2=o.data.copy(); m2.transform(Matrix.Scale(1/z,4)); q_=bpy.data.objects.new('rf%d_%d'%(lod,k),m2); col.objects.link(q_)
    return C.scatter('forest_'+name,col,pts,np.c_[rg.normal(0,.03,(n,2)),rg.uniform(0,6.28,n)],rg.uniform(hmin,hmax,n)*(.75+.5*rg.random(n)))
def lakeice(m,depth=(.05,.13,.17),snowy=.42,crack=1.,scale=1.):
    """Lake ice: dark water below, white pressure cracks at several scales, trapped bubbles, wind-blown snow lying on it."""
    t=begin(m); p=t.pos(); w=t.v('ADD',p,t.scale(t.v('SUBTRACT',t.noise(p,.25*scale,4,col=True),(.5,.5,.5)),2.2/scale)); c1=t.n('ShaderNodeTexVoronoi',{'Vector':w,'Scale':.16*scale},feature='DISTANCE_TO_EDGE').outputs[0]; c2=t.n('ShaderNodeTexVoronoi',{'Vector':w,'Scale':.62*scale},feature='DISTANCE_TO_EDGE').outputs[0]; k=t.m('MAXIMUM',t.rng(c1,.035,.0),t.m('MULTIPLY',t.rng(c2,.016,.0),.65)); mist=t.rng(t.noise(p,.5*scale,6,.7),.45,.75,0,.5); bub=t.m('MULTIPLY',t.rng(t.n('ShaderNodeTexVoronoi',{'Vector':p,'Scale':9.*scale}).outputs[0],.16,.05),t.rng(t.noise(p,.7*scale,3),.52,.66)); col=t.mix(t.m('MULTIPLY',mist,.6),depth+(1,),(.30,.46,.54,1)); col=t.mix(t.m('MULTIPLY',t.m('MAXIMUM',k,bub),crack),col,(.74,.84,.90,1)); sn=t.rng(t.m('ADD',t.noise(t.stretch(p,(1,.35,1)),.10*scale,6,.62),t.m('MULTIPLY',t.noise(p,1.4*scale,4,.6),.22)),.62-snowy*.25,.70-snowy*.25); sc,sh=snowlayer(t,p,1.4)
    b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':t.mix(sn,col,sc),'Roughness':t.fmix(sn,.09,.6),'IOR':1.31,'Specular IOR Level':.5}); hh=t.m('ADD',t.m('MULTIPLY',k,.12),t.m('ADD',t.m('MULTIPLY',t.noise(p,1.1*scale,4),.12),t.m('MULTIPLY',sn,t.m('ADD',.5,t.m('MULTIPLY',sh,.3))))); t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':.7,'Distance':.05,'Height':hh}).outputs[0]); t.L.new(b.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); return m
def aurora(name='AURORA',centre=(0,-9000,0),span=16000,height=2600,base=2300,power=1.,seed=1,layers=9,folds=1.,t0=0.,speed=1.,rot=0.,col=('#9dffb0','#37e07c','#3f8f9a','#7d4fa8')):
    """Northern lights the way they are built in the sky: thin sheets of glowing gas seen edge-on, folded, each made of many faint offset layers. Fine rays, soft ragged feet, long fade upwards. Adds light only."""
    rg=np.random.default_rng(seed); n=420; u=np.linspace(0,1,n); par=C.empty(name,(0,0,0)); par['t']=0.; tr=par.driver_add('["t"]').driver; tr.type='SCRIPTED'; tr.expression='%g+frame/24*%g'%(t0,speed)
    m=bpy.data.materials.new(name); t=begin(m); uv=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeUVMap').outputs[0]}); U,V=uv.outputs[0],uv.outputs[1]; oi=t.n('ShaderNodeObjectInfo').outputs['Random']; tm=t.n('ShaderNodeValue'); d=tm.outputs[0].driver_add('default_value').driver; d.type='SCRIPTED'; v=d.variables.new(); v.name='t'; v.targets[0].id=par; v.targets[0].data_path='["t"]'; d.expression='t'; tv=tm.outputs[0]
    vec=lambda a,b,c: t.n('ShaderNodeCombineXYZ',{0:a,1:b,2:c}).outputs[0]; W=t.m('MULTIPLY',oi,37.)
    ray=t.noise(vec(t.m('ADD',t.m('MULTIPLY',U,95.),t.m('MULTIPLY',tv,.35)),t.m('MULTIPLY',V,.35),t.m('ADD',W,t.m('MULTIPLY',tv,.12))),1.,5,.62); band=t.noise(vec(t.m('ADD',t.m('MULTIPLY',U,9.),t.m('MULTIPLY',tv,-.05)),0.,t.m('ADD',t.m('MULTIPLY',W,.3),t.m('MULTIPLY',tv,.03))),1.,4,.6); patch=t.rng(band,.30,.74); hgt=t.m('ADD',.16,t.m('MULTIPLY',t.m('MULTIPLY',ray,ray),1.05)); foot=t.m('MULTIPLY',t.noise(vec(t.m('MULTIPLY',U,40.),W,t.m('MULTIPLY',tv,.1)),1.,5,.62),.26); q=t.m('SUBTRACT',V,foot); up=t.m('MULTIPLY',t.m('POWER',t.rng(q,0.,.13),1.5),t.m('EXPONENT',t.m('DIVIDE',t.m('MULTIPLY',t.m('MAXIMUM',q,0.),-1.),t.m('MULTIPLY',hgt,.42)))); end=t.m('MULTIPLY',t.rng(U,0.,.24),t.rng(U,1.,.76)); top=t.rng(V,1.,.72)
    I=t.m('MULTIPLY',t.m('MULTIPLY',up,patch),t.m('MULTIPLY',t.m('MULTIPLY',end,top),t.fmix(t.rng(oi,.25,.75),.72,t.m('ADD',.34,t.m('MULTIPLY',t.rng(ray,.32,.74),1.0))))); c=t.mix(t.rng(q,.02,.12),M.rgb(col[0]),M.rgb(col[1])); c=t.mix(t.rng(q,.16,.46),c,M.rgb(col[2])); c=t.mix(t.rng(q,.36,.80),c,M.rgb(col[3])); e=t.n('ShaderNodeEmission',{'Color':c,'Strength':t.m('MULTIPLY',I,power*.62*9/layers)}); a=t.n('ShaderNodeAddShader',{0:e.outputs[0],1:t.n('ShaderNodeBsdfTransparent').outputs[0]}); t.L.new(a.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); m.use_transparent_shadow=True
    px=(u-.5)*span; py=sum(rg.uniform(.5,1.)*span*.055*folds/k**.9*np.sin(u*2*np.pi*k*rg.uniform(.7,1.2)+rg.uniform(0,6.28)) for k in(1,2,3,5,8,13)); dx,dy=np.gradient(px),np.gradient(py); L_=np.hypot(dx,dy); nx,ny=-dy/L_,dx/L_; ca,sa=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    for k in range(layers):
        o_=rg.normal(0,span*.0032)+span*.0014*np.sin(u*40+k); X=px+nx*o_; Y=py+ny*o_; lx,ly=X*ca-Y*sa+centre[0],X*sa+Y*ca+centre[1]; vs=np.linspace(0,1,14); P=np.array([[lx[i]+vv*height*.05,ly[i],base+centre[2]+vv*height] for i in range(n) for vv in vs]); UV=np.array([[u[i],vv] for i in range(n) for vv in vs]); F=[(i*14+j,(i+1)*14+j,(i+1)*14+j+1,i*14+j+1) for i in range(n-1) for j in range(13)]; o=C.mesh('%s_%d'%(name,k),P,F,mat=m,uv=UV,finish_=False); o.parent=par; o.visible_shadow=False; o.visible_volume_scatter=False
    c_=bpy.context.scene.cycles; c_.transparent_max_bounces=max(c_.transparent_max_bounces,48); return par
def cloudsea(name,top,size,centre=(0,0),depth=260,dens=.010,col='#e6ebf5',aniso=.35,scale=1/900.,amp=95.,drift=(1.5,.4),glow=None,seed=0.):
    """Inversion layer: fog lying in the valleys with a rolling, softly torn surface. Flat and huge like the real thing, not balls of cotton."""
    z=top-depth/2; o=C.mesh(name,[(i*size/2+centre[0],j*size/2+centre[1],z+k*(depth/2+amp*1.3)) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],finish_=False); m=bpy.data.materials.new(name); t=begin(m); p=t.pos(); mv=t.n('ShaderNodeCombineXYZ'); 
    for i in(0,1): d=mv.inputs[i].driver_add('default_value').driver; d.type='SCRIPTED'; d.expression='frame/24*%g'%drift[i]
    p2=t.v('ADD',t.v('ADD',p,mv.outputs[0]),(seed*777,seed*333,0)); flat=t.stretch(p2,(1,1,.55)); w=t.v('ADD',flat,t.scale(t.v('SUBTRACT',t.noise(flat,scale*1.6,3,col=True),(.5,.5,.5)),.42/scale)); big=t.noise(t.stretch(w,(1,1.5,.3)),scale,3,.5); mid=t.noise(w,scale*4.2,5,.58); fin=t.noise(w,scale*26,4,.62); surf=t.m('ADD',t.m('MULTIPLY',t.m('SUBTRACT',big,.5),amp*2.6),t.m('ADD',t.m('MULTIPLY',t.m('SUBTRACT',mid,.5),amp*1.25),t.m('MULTIPLY',t.m('SUBTRACT',fin,.5),amp*.62))); zz=t.n('ShaderNodeSeparateXYZ',{0:p}).outputs[2]; q=t.m('SUBTRACT',t.m('ADD',top,surf),zz); de=t.m('MULTIPLY',t.rng(q,0.,amp*.30),dens); v=t.n('ShaderNodeVolumePrincipled',{'Color':M.rgb(col),'Density':de,'Anisotropy':aniso}); 
    if glow: t.set(v,'Emission Color',M.rgb(glow[0])); t.set(v,'Emission Strength',t.m('MULTIPLY',de,glow[1]))
    t.L.new(v.outputs[0],t.n('ShaderNodeOutputMaterial').inputs['Volume']); o.data.materials.append(m); return o
def moon(el,az,power=.9,col='#cfdcff',disc=True,dist=60000,size=.55):
    """Moonlight plus a real-size disc with its maria."""
    d=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); l=bpy.data.lights.new('moonsun','SUN'); l.energy=power; l.color=M.rgb(col)[:3]; l.angle=math.radians(.6); o=bpy.data.objects.new('moonsun',l); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); C.link(o)
    if disc:
        r=dist*math.tan(math.radians(size)); a=np.linspace(0,2*np.pi,64,endpoint=False); x=d.cross(Vector((0,0,1))).normalized(); y=x.cross(d); q=C.mesh('moondisc',[tuple(d*dist+x*float(r*math.cos(k))+y*float(r*math.sin(k))) for k in a],[tuple(range(64))],finish_=False); m=bpy.data.materials.new('moondisc'); t=begin(m); p=t.scale(t.n('ShaderNodeTexCoord').outputs['Object'],1/r); n=t.noise(p,1.15,5,.6); e=t.n('ShaderNodeEmission',{'Color':t.mix(t.rng(n,.42,.62),(1,.98,.93,1),(.62,.64,.68,1)),'Strength':5.5}); t.L.new(e.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); q.data.materials.append(m); q.visible_shadow=False; q.visible_diffuse=False
    return o
def vdbclouds(items,dens=.05,col='#eef2fa',aniso=.4,glow=None,name='VC'):
    """Simulated clouds (JangaFX pack, CC0). items: (variant 1..10, centre, size in metres, z-rotation[, vertical squash])."""
    d=C.path('downloads','jangafx_clouds','x','CloudPack','CloudPackVDB','x')[:-1]; m=bpy.data.materials.new(name); t=begin(m); a=t.n('ShaderNodeAttribute',attribute_name='density').outputs[2]; p=t.pos(); de=t.m('MULTIPLY',t.m('MULTIPLY',a,t.rng(t.noise(p,.09,4,.6),.25,.55,.35,1.)),dens); v=t.n('ShaderNodeVolumePrincipled',{'Color':M.rgb(col),'Density':de,'Anisotropy':aniso}); v.inputs['Density Attribute'].default_value=''
    if glow: t.set(v,'Emission Color',M.rgb(glow[0])); t.set(v,'Emission Strength',t.m('MULTIPLY',de,glow[1]))
    t.L.new(v.outputs[0],t.n('ShaderNodeOutputMaterial').inputs['Volume']); o=[]
    for it in items:
        k,c,s,r=it[:4]; q=it[4] if len(it)>4 else .6; vol=bpy.data.volumes.get('cl%02d'%k)
        if not vol: vol=bpy.data.volumes.new('cl%02d'%k); vol.filepath=d+'cloud_%02d_variant_0000.vdb'%k; vol.materials.append(m)
        ob=bpy.data.objects.new('%s_%d'%(name,len(o)),vol); C.link(ob); bpy.context.view_layer.update(); b=np.array(ob.bound_box); e=b.max(0)-b.min(0); f=s/max(e.max(),1e-6); ob.scale=(f,f,f*q); ob.rotation_euler=(0,0,r); ce=Matrix.Rotation(r,3,'Z')@Vector(tuple((b.max(0)+b.min(0))/2*np.array([f,f,f*q]))); ob.location=Vector(c)-ce; o.append(ob)
    return o
def underice(m,deep=(.006,.050,.085),mid=(.022,.165,.235),hot=(.24,.56,.66),glow=1.,scale=1.,bright=.5):
    """Sea ice from below: daylight and moonlight soaking through metres of cloudy ice, brighter where the snow above is thin, dark keels, no drawn lines."""
    t=begin(m); g=t.n('ShaderNodeNewGeometry'); p=g.outputs['Position']; w=t.v('ADD',p,t.scale(t.v('SUBTRACT',t.noise(p,.12*scale,3,col=True),(.5,.5,.5)),5./scale)); a=t.noise(w,.055*scale,6,.58); b=t.noise(w,.42*scale,6,.66); c=t.noise(p,3.2*scale,5,.7); th=t.m('ADD',t.m('MULTIPLY',a,.62),t.m('ADD',t.m('MULTIPLY',b,.30),t.m('MULTIPLY',c,.10))); f=t.rng(th,bright-.24,bright+.30); col=t.mix(t.rng(f,0.,.62),deep+(1,),mid+(1,)); col=t.mix(t.m('POWER',t.rng(f,.50,1.),1.8),col,hot+(1,)); nz=t.m('ABSOLUTE',t.n('ShaderNodeSeparateXYZ',{0:g.outputs['Normal']}).outputs[2]); st=t.m('MULTIPLY',t.fmix(nz,.38,1.),glow)
    hh=t.m('ADD',t.m('MULTIPLY',b,.7),t.m('MULTIPLY',c,.35)); nb=t.n('ShaderNodeBump',{'Strength':.7,'Distance':.22/scale,'Height':hh}).outputs[0]; bs=t.n('ShaderNodeBsdfPrincipled',{'Base Color':t.mix(.5,col,(.35,.55,.62,1)),'Roughness':.22,'IOR':1.31,'Normal':nb}); t.set(bs,'Emission Color',col); t.set(bs,'Emission Strength',st); t.L.new(bs.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); return m
