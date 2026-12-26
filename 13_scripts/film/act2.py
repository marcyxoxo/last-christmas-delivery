"""ACT II, across the mountains: S08-S13."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
from film.core import *
from film.act1 import chestpos, carry, steam
from rail import loco as LO
from peaks import peaks as PK, track as TR
from real import worlds as RW, kit as RK
_at=TR.at; PK.at=lambda *a,**k: tuple(float(x) for x in np.ravel(_at(*a,**k)))   # one plain point
V=Vector; T=Matrix.Translation; R=lambda a,ax='Z': Matrix.Rotation(D(a),4,ax)
def line(s0,s1,branch=None):
    """Track points in travel order; through the junction onto the branch when branch is the end distance there."""
    if branch is None: return PK.track_points(np.arange(s0,s1,.5))[0]
    return np.vstack([PK.track_points(np.arange(s0,PK.JUNCTION,.5))[0],PK.track_points(np.arange(.5,branch,.5),True)[0]])
def train(s,s0,v,span=60,branch=None,back=70,ease=None,parts=('LOCO','TENDER','CARRIAGE_A','CARRIAGE_END'),plume=26,fx=True):
    """The engine front runs from s0 (frame 1) at v m/s. Returns handles and a function frame -> front distance."""
    h=LO.load(parts=parts); a=s0-back; pts=line(a,s0+span+30,branch); g=ease or (lambda f: s0+v*(f-1)/24); fr=lambda f: g(f)-a-4.6; LO.run(h,pts,[(-6,0),(s.n+3,0)],pre=2,post=2,fn=fr); lo=h['roots']['LOCO']
    if s.mode!='gray' and fx:
        PK.plough_spray(lo,speed=v,amount=1.,throw=1.1); PK.wheel_spray(lo,(-1.5,-.2,1.1),speed=v)
        world=lambda f: (lambda q,t: V(q)+V(t)*0)(*[x[0] for x in PK.track_points(np.array([g(f)]))]) if branch is None else V(np.array([np.interp(fr(f)+4.6,np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))],pts[:,i]) for i in range(3)]))
        at0=V((0,0,0)); steam(s,at0,plume,lambda t: world(t-6.*24/24/v*1.9)+V((0,0,4.5)),size=1.15,life=52,up=1.0,spread=1.2,dens=.8,col='#f2dfd6')
    LO.key(h['train'],'bell',[(1,.4)]); return h,g
def snow(s,**k):
    if s.mode!='gray': PK.snowfall(s.cam,**k)
def S08(s):
    RW.peaks(s); h,g=train(s,12,23.,span=110); at=lambda *a: V(PK.at(*a)) ; a,b=V(PK.at(62,-40,9)),V(PK.at(6,0,1)); mid=V(PK.at(g(48),0,1.5)); snow(s,n=1800)
    s.move([(1,a,b,30),(28,a.lerp(V((84,-84,27)),.40)+V((0,0,2)),V(PK.at(g(28)-2,2,2)),29,0,'spline'),(84,V((84,-82,19)),V((103,60,9)),24,0,'spline')],shake=.35)
def buryedge(o,dz=.45):
    """Push the open rim of a ground sheet into the terrain, so its edge neither shows nor throws a shadow line."""
    import bmesh
    b=bmesh.new(); b.from_mesh(o.data); r={v for e in b.edges if len(e.link_faces)<2 for v in e.verts}; C.log('rim',o.name,len(r),'of',len(b.verts)); up=o.matrix_world.inverted().to_3x3()@V((0,0,-dz))
    for v in r: v.co+=up
    b.to_mesh(o.data); b.free(); o.data.update()
def S09(s):
    RW.peaks(s); bd=bpy.data.objects['PEAKS_main_bed']; bd.data=bd.data.copy(); bd.data.materials.clear(); bd.data.materials.append(RK.snow(bpy.data.materials.new('BED_snow'),1.4)); lg=bpy.data.objects['PEAKS_near_ledge']; lg.data=lg.data.copy(); lg.data.materials.clear(); lg.data.materials.append(bpy.data.materials['BED_snow']); buryedge(lg,.30); h,g=train(s,262,14.,span=60,plume=18); snow(s,n=2200,vel=(-6,.2,-1.)); r=lambda f,x,d,z: V(PK.at(g(f)+x,d,z))
    s.move([(f,r(f,4.2-.030*f,-3.3-.006*f,.62+.004*f),r(f,-6.5+.03*f,.2,1.45),24,-2,'lin') for f in range(-1,s.n+3,2)],shake=.9,rate=1.1)
def S11(s):
    """The whole mountainside lets go above the running train."""
    from film import crashset as CS, crash as CR
    from real import fx as FX
    CS.build(s,wide=True); h=LO.load(); x=lambda f: -44.+13.0*(f-1)/24; P={k:[T(V((x(i-10),0,0)))@R(90) for i in range(s.n+30)] for k in('LOCO','TENDER','CARRIAGE_A','CARRIAGE_END')}; CS.ride(s,h,P,11,12.5); cr=ev('S11','avalanche_crack'); G=lambda a,b: float(CS.ground(np.array([a]),np.array([b]))[0]); rg=np.random.default_rng(4); sm,_=CR.mats(); N=19; it=[(1+(i*3)%10,rg.uniform(0,6.28),rg.uniform(.7,.95)) for i in range(N)]
    front=lambda t: 178-66*max(0,(t-cr))/24-10*(max(0,t-cr)/24)**2*.2
    def keys(i):
        row=i%2; x0=-105+i*200/(N-1)+rg.normal(0,5); lag=rg.uniform(0,5)+row*7; o=[]
        for f in(-6,cr,cr+8,cr+18,cr+30,cr+44,s.n+6): y=max(30,front(f-lag)); u=max(0,(f-cr-lag)/50); sz=(2 if f<=cr else 24+54*min(1,u)**.6)*rg.uniform(.92,1.08); o.append((f,(x0+u*6,y+row*9,G(x0,y)+sz*.24),sz,u*1.5*(1 if i%2 else -1)))
        return o
    FX.rolling(it,keys,.42); M_=5200; t0=rg.uniform(cr,s.n,M_); y0=np.array([front(q) for q in t0])-rg.uniform(-8,9,M_); xs=rg.uniform(-105,100,M_); z0=CS.ground(xs,y0)+rg.uniform(.2,3.,M_); FX.ballistic('slab',FX.chunks('snowblock',sm,7,2,.55),np.c_[xs,y0,z0],np.c_[rg.normal(0,5,M_),-rg.uniform(45,72,M_),-rg.uniform(20,46,M_)],t0,rg.uniform(.5,1.1,M_),FX.pieces(rg,M_,.12,1.9,1.7),floor=CS.ground(xs,y0-40)+.1,spin=4)
    st=[LO_ for LO_ in ()]; L.light('AREA','k',(44,-40,16),(-6,0,2),9000,'#ffb58a',10.)
    s.move([(f,V((34.+.05*f,-92.+.10*f,-9.)),V((x(f)*.55-1.,42.-16*A.ease('io',f/60),36.-13*A.ease('io',f/60))),27,0,'lin') for f in range(-1,s.n+3)],shake=lambda t: .4+1.9*A.ease('io',(t-cr)/40),rate=1.2)
def sinkedge():
    """The rim of the mid terrain tile catches the sun as a flat pink slab in this view: lower it into the sea."""
    o=bpy.data.objects['PEAKS_mid']; me=o.data.copy(); v=C.co(me); w=np.array([o.matrix_world@Vector(x) for x in v]); d=np.hypot(w[:,0]-870,w[:,1]+165); v[:,2]-=140*(1-C.smoothstep(70,190,d)); C.set_co(me,v); q=bpy.data.objects.new('mid_local',me); q.matrix_world=o.matrix_world.copy(); C.link(q)
    def ex(l):
        for k in l.children: ex(k)
    o.hide_render=True
# ------------------------------------------------ the cab
def cabset(s,t0,hide=(),fire=.8,lan=True):
    h=LO.cab(); LO.clock(h,-24,s.n+4); LO.key(h['root'],'fire',[(1,fire)]); LO.key(h['root'],'door',[(1,.85)]); LO.key(h['root'],'pressure',[(1,.7)]); g=lambda n: h.get(n) or bpy.data.objects.get(n) or next(o for o in bpy.data.objects if o.name.startswith(n)); [LO.show(g(n),False) for n in hide]
    if not lan: LO.show(g('CAB_LANTERN'),False)
    L.world('#22386e','#8f7fae','#1a2440',.9,glow_='#f0997a',glow_dir=(1,-.6,.05),glow_pow=.8); L.light('AREA','moonL',(3.2,-.6,2.2),(0,-.2,1.),90,'#8fb0ff',1.6); L.light('AREA','moonR',(-3.2,-.6,2.2),(0,-.2,1.),70,'#8fb0ff',1.6)
    return h
def rushing(s,v=14.,n=26,seed=2):
    """The real ledge going by outside: scanned firs on the snow slope, the drop on the other side, photographed dusk sky."""
    from film import crashset as CS
    from real import kit as RK
    rg=np.random.default_rng(seed); X=np.concatenate([np.arange(-70,-12,2.),np.arange(-12,40,.6),np.arange(40,150,3.)]); Y=np.arange(-130,70,.8); xx,yy=np.meshgrid(X,Y,indexing='ij'); z=np.maximum(CS.ground(yy+seed*31.,xx,True),-27)-1.02; n_=len(Y); i,j=np.meshgrid(np.arange(len(X)-1),np.arange(n_-1),indexing='ij'); b=(i*n_+j).ravel(); g=C.mesh('RUSH_ground',np.c_[xx.ravel(),yy.ravel(),z.ravel()],np.c_[b,b+n_,b+n_+1,b+1],mat=RK.alp(bpy.data.materials.new('RUSH_alp'),True,cover=.50,haze=('#7f86b4',6000.,.72)),finish_=False); g.data.shade_smooth(); old=set(bpy.data.objects); RK.forest('RUSHf',g,430,-.8,110.,.42,box=(5.6,-130,150,70),lod=1,hmin=4.5,hmax=14,seed=seed+4,clump=1/26.); RK.forest('RUSHd',g,60,-24.,-3.,.30,box=(-40,-130,-7,70),lod=1,hmin=5,hmax=10,seed=seed+6,clump=1/18.)
    RK.forest('RUSHn',g,150,-1.,9.,.35,box=(5.4,-70,17,60),lod=1,hmin=3.5,hmax=10,seed=seed+9,clump=1/9.)
    e=bpy.data.objects.new('RUSH',None); C.link(e); [setattr(o,'parent',e) for o in [g]+[o for o in bpy.data.objects if o not in old and o.parent is None and o is not e and 'RUSH' in o.name]]
    for f in(-2,s.n+3): e.location=(0,v*f/24,0); e.keyframe_insert('location',frame=f)
    for ly in e.animation_data.action.layers: [setattr(kp,'interpolation','LINEAR') for st in ly.strips for bg in st.channelbags for fc in bg.fcurves for kp in fc.keyframe_points]
    from real import worlds as RW
    RW.sun(9.,-150,3.2,'#ffab7c'); RK.sky('belfast_sunset_puresky',.62,-70,cam=1.05,sat=1.15,tint='#cdd8ff'); s.cam.data.clip_end=60000; s.expo=getattr(s,'expo',None) or .08; s.real=True; return g
def rattle(p,a=1.): p.fn('hip_z',lambda t: .004*a*math.sin(t*1.9)+.003*a*math.sin(t*3.1+1)); p.fn('hip_x',lambda t: .010*a*math.sin(t*.42)); p.fn('spine_side',lambda t: 1.3*a*math.sin(t*.42+.6)); p.fn('head_roll',lambda t: -1.2*a*math.sin(t*.42+1.)); return p
def S10(s):
    h=cabset(s,20,hide=('CAB_REAR',)); rushing(s); w0,lift,plop,sm=[ev('S10',k) for k in('watch_open','present_lift','snow_plop','moustache_smile')]; cut=52; m=h['marks']; cp=V(m['MARK_conductor_feet'].location)+V((-.02,.02,0)); pp=V(m['MARK_pip_feet'].location)+V((.02,.05,0))
    c=rattle(s.who('CONDUCTOR',3)); p=rattle(s.who('PIP',1),.8); c.place(cp,-140); p.place(pp,128); ci,pi_=c.obj(0).inverted(),p.obj(0).inverted(); eyeP=p.obj(0)@V((0,-.12,.86)); eyeC=c.obj(0)@V((0,-.15,1.58))
    # conductor: watch in the right hand
    see=22; look=lambda t: A.ease('io',(t-see)/7); lean=lambda t: A.ease('io',(t-cut+6)/12)
    c.key('head_pitch',(1,26),(see-1,26),(see+5,10,'out'),(cut,12),(cut+8,20),(plop-1,20),(plop+3,30,'snap'),(sm-3,30),(sm+4,12),(96,10)); c.key('head_yaw',(1,-6),(see,-6),(see+5,24,'out'),(cut-2,26),(cut+8,18),(plop+3,6,'snap'),(sm-2,6),(sm+6,22),(96,20)); c.key('head_roll',(1,0),(see+6,-6),(cut,-4),(sm,0),(sm+8,-7)); c.key('spine_bend',(1,4),(see,4),(see+6,-3,'out'),(cut-8,-2),(cut+8,20),(sm+10,16)); c.key('spine_twist',(1,0),(see+8,12),(96,14)); c.key('hip_y',(cut-8,0),(cut+8,-.05))
    Wt=lambda t: (V((-.10,-.30,1.12)).lerp(V((-.14,-.36,1.16)),look(t))).lerp(ci@V((-.045,.335,1.075)),lean(t)); wup=lambda t: V((.05,.55,.85)).lerp(V((0,.3,1)),lean(t))
    def wm(t):
        z=wup(t).normalized(); y=V((.25,-.2,1)).lerp(V((.5,-.6,.2)),lean(t)); y=(y-z*y.dot(z)).normalized(); x=y.cross(z); q=Matrix((x,y,z)).transposed().to_4x4(); q.translation=Wt(t); return q
    def cR(t,Mc): q=wm(t); z=q.col[2].to_3d(); return A.grip(c,'R',q.translation-z*.012,tuple(z),(.75,-.65,.18),deep=.80,off=.018)
    c.hand['R']=cR; c.key('fist.R',(1,.16)); c.key('fist_thumb.R',(1,-.05)); c.key('elbow_out.R',(1,.25)); wa=PR.watch(); PR.follow(wa,lambda t: c.obj(t)@wm(t)@T(V((.004,.012,.034)))@R(-24,'X'),-1,s.n+2); wa.scale=(1.9,)*3
    c.gaze=lambda t: (c.obj(t)@wm(t)).translation if t<see or plop-1<t<sm-1 else eyeP
    c.face(browMad=[(1,.15),(see,.15),(see+5,.95,'out'),(cut+6,.8),(plop+1,.2,'snap'),(sm,0)],browDown=[(1,.2),(see+5,.7),(plop,.5),(plop+3,0,'out')],browUp=[(plop-1,0),(plop+3,1.,'snap'),(sm,.7),(sm+7,.45)],squint=[(1,.35),(see+4,.55),(plop,.4),(plop+2,0),(sm,.1),(sm+7,.6)],wide=[(plop-1,0),(plop+2,.7,'snap'),(sm,.3),(sm+4,0)],press=[(1,.3),(see+5,.9),(plop+3,.5),(sm,.2),(sm+5,0)],frown=[(see,.1),(see+6,.8),(plop+2,.4),(sm-2,.3),(sm+3,0)],smile=[(sm-5,0),(sm-3,.30,'snap'),(sm-1,.08),(sm+5,1.0,'out'),(96,1.05)],puff=[(sm-4,0),(sm-2,.8,'snap'),(sm+3,.3)],jaw=[(plop,0),(plop+3,.14),(sm,0)]); c.blink(see+1,plop+5,sm+9)
    # Pip
    hold=lambda t,Mc: Mc@chestpos(p,0,-.215-.03*A.ease('back',(t-lift+9)/12),-.12+.13*A.ease('back',(t-lift+9)/12))@R(4*math.sin(t*.4))@R(-8*A.ease('io',(t-lift+9)/12),'X'); wp=carry(p,hold); gu=lambda t: A.ease('io',(t-see)/6)
    p.gaze=lambda t: eyeC+V((-.10,.42,-.18)) if t<plop-3 or t>plop+7 else (c.obj(t)@wm(t)).translation; p.key('head_pitch',(1,-16),(see,-18),(see+4,-10,'out'),(lift-8,-6),(lift,-22),(cut,-20),(plop-8,-12),(plop-3,4),(plop+4,8),(sm,-14),(96,-20)); p.key('head_roll',(1,-3),(see+5,6),(lift,10),(plop-7,12),(plop-3,24,'io'),(plop+3,16),(sm+4,-6)); p.key('head_yaw',(1,0),(96,4)); p.key('shrug',(1,0),(see+3,-14,'out'),(lift-8,-10),(lift,-16),(sm,-12),(96,-3)); p.key('hip_z',(1,0),(see+4,-.018,'out'),(lift-3,-.010),(lift,.004),(96,0)); p.key('spine_bend',(1,-4),(see+5,4),(lift,-8),(plop,4),(96,-6))
    p.face(browIn=[(1,.2),(see+3,.9,'out'),(plop,.9),(plop+3,1.),(sm+6,.2)],browUp=[(1,.4),(see+3,.7),(plop+2,1.,'snap'),(96,.7)],smile=[(1,.1),(see,.1),(lift-6,.2),(lift+2,1.,'out'),(plop-3,.9),(plop+2,.2,'snap'),(sm+3,.4),(sm+9,1.1)],stretch=[(lift-6,0),(lift+2,.6,'out'),(plop,.5),(plop+2,1.,'snap'),(sm+4,.1)],uplip=[(lift-4,0),(lift+3,.75,'out'),(plop+2,.6),(96,.5)],lolip=[(lift-4,0),(lift+3,.35,'out'),(plop+2,.7,'snap'),(96,.2)],jaw=[(1,.08),(lift+2,.12),(plop+2,.18),(sm+8,.30)],wide=[(1,.3),(see+3,.8),(lift+4,.3),(plop+1,1.,'snap'),(sm+4,.2)]); p.key('ears',(1,4),(see+4,-22,'out'),(lift,-12),(plop+1,18,'snap'),(sm,-4),(sm+8,12)); p.blink(15,cut+3,sm+2); c.cuts=p.cuts=[]; lips(c,'S10','CONDUCTOR',1.15); c.bake(); lips(p,'S10','PIP',.8); p.bake(); s.present(wp)
    # the snow on his hair, one lump lets go
    sn=M.P('snow'); hb=lambda t: (lambda q: q[3]@q[0]['head']@p.rest['head'].inverted())(p.solve(t)); from chars.parts import ball; rg=np.random.default_rng(4)
    for i,(q,r) in enumerate((((-.050,-.015,1.040),(.052,.050,.022)),((.045,.045,1.050),(.050,.055,.022)),((.015,-.055,1.045),(.034,.030,.015)),((-.095,.030,.995),(.026,.034,.017)),((.085,.000,1.015),(.036,.036,.021)))):
        v,f,_=ball((0,0,0),1.,22,14); v=v*np.array(r); v=v*(1+.16*C.fbm(v,38,3,i)[:,None]); v[:,2]=np.where(v[:,2]<-r[2]*.35,-r[2]*.35,v[:,2]); o=C.mesh('cap%d'%i,v,f,mat=sn,smooth=180); hq=V(q); let=plop-9
        def pos(t,i=i,hq=hq):
            m0=hb(min(t,let) if i==4 else t)@T(hq)
            if i!=4 or t<=let: return m0
            tgt=(c.obj(t)@wm(t))@V((0,0,.014)); u=(t-let)/(plop-let)
            if u<1: a_=m0.translation; k=u; q_=a_.lerp((c.obj(plop)@wm(plop))@V((0,0,.014)),k**1.3); q_.z+=.05*math.sin(min(1,k*1.4)*math.pi)*(1-k*.4); return T(q_)@R(80*k,'X')
            return (c.obj(t)@wm(t))@T(V((0,0,.012)))@Matrix.Diagonal((1.12,1.12,.72,1))
        PR.follow(o,pos,-1,s.n+2)
        if i==4: 
            for t,z in((plop-1,1.),(plop+.5,.55),(plop+3,.75)): o.scale=(1/z**.4,1/z**.4,z); o.keyframe_insert('scale',frame=t)
    for i in range(26):
        o=C.mesh('sp%d'%i,*[x for x in ball((0,0,0),rg.uniform(.002,.005),7,5)[:2]],mat=sn,smooth=180); v=V(rg.normal(0,1,3)); v.z=abs(v.z)*1.2; v*=.35
        for t in range(int(plop)-1,s.n+2): u=(t-plop)/24; q=(c.obj(plop)@wm(plop)).translation+ (v*u+V((0,0,-4.9*u*u)) if u>0 else V((0,0,-3))); o.location=q if q.z>.02 else V((q.x,q.y,.01)); o.keyframe_insert('location',frame=t)
    L.light('AREA','fire',(0,-.55,.75),(0,.5,1.1),20,'#ff8a3a',.45); L.light('AREA','key',(-1.1,1.9,2.1),(.1,.2,1.35),24,'#ffc990',.5); L.light('AREA','k2',(1.3,1.6,1.5),(-.3,.4,.9),9,'#ffb070',.5); L.light('AREA','eyes',(-.25,1.75,.95),(.2,.2,1.5),7,'#ffd9b0',.35); s.cuts=[cut]
    s.move([(1,(.04,2.66,1.26),(-.02,.10,1.04),33),(cut-1,(-.02,2.46,1.25),(-.02,.10,1.06),34,0,'io'),(cut,(-.22,1.80,1.17),(.03,.24,1.09),28,0,'hold'),(96,(-.17,1.66,1.17),(.05,.24,1.10),28.5,0,'io')],shake=.55,rate=.9,fstop=5.6)
def coalblack():
    """Real coal: black, glassy on fresh breaks, dusty in the hollows, with snow blown on top."""
    from real import kit as RK
    for m in bpy.data.materials:
        if 'coal' in m.name.lower() and 'glow' not in m.name.lower():
            t=RK.begin(m); p=t.pos(); n=t.noise(p,16.,6,.7); d=t.rng(n,.42,.70); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':t.mix(d,(.008,.008,.010,1),(.045,.043,.045,1)),'Roughness':t.fmix(d,.22,.72),'IOR':1.6}); nz=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; f=t.rng(t.m('ADD',nz,t.m('MULTIPLY',t.m('SUBTRACT',t.noise(p,5.,4,.65),.5),1.3)),.86,1.06,0,.9)
            t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':.8,'Distance':.03,'Height':t.m('ADD',n,t.m('MULTIPLY',t.noise(p,55.,4,.6),.35))}).outputs[0]); sn=t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.86,.89,.94,1),'Roughness':.6}); t.L.new(t.n('ShaderNodeMixShader',{0:f,1:b.outputs[0],2:sn.outputs[0]}).outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0])
def S12(s):
    s.shutter=.10
    h=cabset(s,27,hide=('CAB_WALL_L',),lan=False); coalblack(); rushing(s,v=9.,seed=5); br=ev('S12','brake'); pt=cut=99; see=13; m=h['marks']; LO.key(h['root'],'brake',[(1,0.),(br-1,0.),(br+7,1.)]); c=s.who('CONDUCTOR',3); p=s.who('PIP',1); jolt=lambda t: math.exp(-max(0,t-br-2)/6)*(t>br+1)
    a0=T(V((.47,.02,0)))@R(28); a1=T(V((-.55,.10,0)))@R(-78); c.obj=lambda t: T(V((0,-.27*(1-A.ease('io',(t-br+1)/8)),0)))@a0 if t<cut else a1; b0=T(V((.34,.70,0)))@R(58); b1=T(V((-.72,.52,0)))@R(-70); p.obj=lambda t: b0 if t<cut else b1
    la_=lambda t: math.radians(-23.9+54.5*A.ease('io',(t-br+1)/8)); lev=lambda t: V((.80,-.18+.86*math.sin(la_(t)),.06+.86*math.cos(la_(t))))+V((.025,.055,-.02))*A.ease('io',(t-br-4)/6); inv0=a0.inverted()
    def cR(t,Mc): 
        if t<cut: k=A.ease('io',(t+3)/(br+1)); iv=c.obj(t).inverted(); I3=iv.to_3x3(); ag=la_(t); g=A.grip(c,'L',iv@lev(t),tuple(I3@V((1,-.15*math.cos(ag),.15*math.sin(ag)))),tuple(I3@V((.12,-math.cos(ag),math.sin(ag)))),deep=.62,off=-.022); return g
        u=A.ease('back',(t-pt+7)/8); q=V((-.10,-.52,1.36)).lerp(V((-.30,-.64,1.30)),u); return A.handm(q,(-.3,-.2,-1),(-.45,-1,-.38))
    Lt=lambda t: a1.inverted()@V((-1.06,-.16,1.86+.05*A.ease('back',(t-cut)/9)))
    def cL(t,Mc): return cR(t,Mc) if t<cut else A.grip(c,'R',Lt(t),(0,-.25,-1),(-.55,-.8,.05),deep=.60,off=.016)
    # left hand hauls the lever, right hand braces; after the cut the right hand lifts the lantern, the left points
    c.hand['L']=lambda t,Mc: cR(t,Mc) if t<cut else A.handm((lambda u: V((.20,-.44,1.38)).lerp(V((.26,-.66,1.26)),u))(A.ease('back',(t-pt+7)/8)),(-.2,-.3,-1),(.10,-1,-.42)); c.hand['R']=lambda t,Mc: A.handm((-.30,-.34,1.12),(0,-1,.1),(.2,-.2,1)) if t<cut else cL(t,Mc)
    c.key('fist_thumb.L',(1,.75)); c.key('fist.L',(1,.92),(cut-1,.92),(cut,.55,'hold'),(148,.55)); c.key('fist_index.L',(1,0),(cut-1,0),(cut,-.6,'hold')); c.key('fist.R',(1,.1),(cut-1,.1),(cut,.85,'hold')); c.key('elbow_out.R',(cut-1,0),(cut,.6,'hold'))
    c.key('spine_bend',(1,27),(br,30),(br+7,-14,'io'),(cut-1,-10),(cut,8,'hold'),(pt,14),(148,12)); c.key('spine_twist',(1,20),(br+7,34,'io'),(cut,0,'hold'),(pt,8),(148,8)); c.key('hip_y',(1,-.06),(br+7,.08),(cut,-.02,'hold')); c.key('hip_z',(1,-.03),(br+6,-.07),(cut,0,'hold')); c.key('head_pitch',(1,-6),(br+7,10),(cut,2,'hold'),(pt,10)); c.key('head_yaw',(1,-14),(br+7,-24),(see+2,-22),(see+9,40),(cut,-4,'hold'),(pt-4,14),(pt+4,-2)); c.face(browMad=[(1,.7),(cut-1,1.),(cut,.3,'hold')],jaw=[(1,.1),(br+5,.45,'out'),(see+4,.3),(see+9,.9),(cut-1,.9),(cut,.10,'hold'),(pt-2,.32),(pt+4,.12),(pt+9,.30),(148,.10)],stretch=[(1,.2),(br+5,.9),(cut,0,'hold')],press=[(1,.4),(br,.6),(br+4,0)],squint=[(1,.3),(cut,.25,'hold')],browUp=[(cut-1,0),(cut,.35,'hold'),(pt,.6)],smile=[(cut-1,0),(cut,.25,'hold'),(148,.6)]); c.blink(cut+4)
    hold=lambda t,Mc: Mc@chestpos(p,0,-.215,-.05)@R(6,'X'); wp=carry(p,hold); p.fn('spine_bend',lambda t: 26*jolt(t)*(t<cut)); p.fn('hip_y',lambda t: -.07*jolt(t)*(t<cut)); p.fn('hip_z',lambda t: -.03*jolt(t)*(t<cut)); p.fn('head_pitch',lambda t: -20*jolt(t-2)*(t<cut)); p.key('head_pitch',(1,-4),(cut-1,-4),(cut,-10,'hold'),(148,-2)); p.key('head_yaw',(1,-20),(see-3,-20),(see+4,40),(cut-1,42),(cut,8,'hold'),(pt+3,-6),(148,-8)); p.key('hip_z',(1,0),(cut-1,0),(cut,0,'hold'),(cut+7,.012)); p.face(jaw=[(1,.2),(br+4,.55,'snap'),(see,.3),(see+6,1.,'snap'),(cut-1,1.),(cut,.2,'hold'),(pt+5,.42),(148,.35)],wide=[(1,.5),(br+3,1.1,'snap'),(cut,.4,'hold'),(pt+4,.9)],browUp=[(1,.6),(br+3,1.),(cut,.6,'hold'),(148,1.)],stretch=[(br,0),(br+4,.8),(cut,0,'hold')],smile=[(cut-1,0),(cut,.1,'hold'),(148,.7)]); p.key('ears',(1,-10),(br+4,-24),(cut,2,'hold'),(pt+5,16)); p.blink(pt-2); hb=lambda t: V((-6,-9,-1)); 
    p.gaze=lambda t: a0@V((0,0,1.4)) if t<see else V((4,-.2,1.9)); c.gaze=lambda t: lev(t)+V((0,-1,0)) if t<see+4 else V((4,-.3,2.)); c.bake(); p.bake(); s.present(wp)
    la=PR.lantern(power=34.); grip=lambda t: a1@Lt(max(t,cut)) if t>=cut-1 else V((.35,.28,2.24)); PR.hang(la,grip,-1,s.n+2,sw=.16)
    # sparks and driven snow past the open side
    if s.mode!='gray':
        rg=np.random.default_rng(3); sp=M.glow('LCD_spark','#ff9a3a',60,'#fff0c0'); from chars.parts import ball
        for i in range(70):
            o=C.mesh('sk%d'%i,*ball((0,0,0),rg.uniform(.003,.007),6,4)[:2],mat=sp,smooth=180); b=rg.uniform(br,s.n); x0=V((rg.choice([-1.45,1.45]),rg.uniform(-1.2,-.6),-.7)); v=V((rg.normal(0,.5),rg.uniform(2.5,6),rg.uniform(1.,3.6)))
            for k in range(0,15): t=b+k; u=k/24; o.location=x0+v*u+V((0,0,-4.5*u*u)); sc=max(0,1-k/14); o.scale=(sc,)*3; o.keyframe_insert('location',frame=t); o.keyframe_insert('scale',frame=t)
            o.scale=(0,0,0); o.keyframe_insert('scale',frame=b-1)
    L.light('AREA','fire',(0,-.55,.75),(0,.5,1.1),16,'#ff8a3a',.45); L.light('AREA','key',(-1.7,1.2,2.1),(.1,.1,1.4),30,'#ffc990',.6); L.light('AREA','rim',(1.2,1.5,2.2),(-.3,.1,1.4),20,'#8fb0ff',.5); s.cuts=[]
    from real import fx as FX
    FX.rolling([(3,.4,1.),(8,2.,1.),(5,4.,1.)],lambda i:[(-3,(46,-14+13*i,14),18,0),(see,(24,-11+10*i,8),18,.2),(s.n,(6.8+2*(i!=1),-6.+5.5*i,2.6),13,.5)],.6,name='WHITE'); sl=L.light('AREA','snowlight',(1.9,.55,1.9),(0,.15,1.25),4,'#e6ecff',.9); [(setattr(sl.data,'energy',e_),sl.data.keyframe_insert('energy',frame=f)) for f,e_ in((1,3),(see,8),(s.n,120))]
    j=lambda t: 1.+3.2*jolt(t)*(t<cut); s.move([(1,(2.75,-.42,1.40),(-.02,.36,1.06),31),(s.n,(2.42,-.30,1.38),(-.02,.36,1.10),32,0,'io')],shake=j,rate=1.1,fstop=4.)
