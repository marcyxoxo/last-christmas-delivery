"""ACT IV, above the clouds: S20-S26."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
from film.core import *
from film.act1 import chestpos, carry, steam
from film.act3 import pkeys, breath, steam_puffs
from deep import sub as SB, icestation as IC
from sky import horses as H, sleigh as S_, sky as SK
from real import worlds as RW, kit as RK
V=Vector; T=Matrix.Translation; R=lambda a,ax='Z': Matrix.Rotation(D(a),4,ax)
def layer(name,on):
    def w(l):
        for k in l.children:
            if k.name.startswith(name): k.exclude=not on
            w(k)
    w(bpy.context.view_layer.layer_collection)
def rigup(s):
    sl=S_.load(); team=H.load_team(); rig=S_.hitch(sl,team); ropes=S_.trace_and_reins(sl,team); return sl,team,rig,ropes
def track(s,sl,pre=22):
    """World matrix of the sleigh body per frame (origin and heading of the sleigh itself), sampled with the heavy horses switched off."""
    sc=bpy.context.scene; layer('HORSE_',False); m=sl.get('marks',sl); q=m['MARK_courier_seat'] if 'MARK_courier_seat' in m else next(o for o in bpy.data.objects if o.name.startswith('MARK_courier_seat')); X={}
    for f in range(-pre,s.f1+4): sc.frame_set(f); X[f]=q.matrix_world@T(V((0,-.06,-.87)))
    layer('HORSE_',True); g=lambda t: X[min(max(int(math.floor(t)),-pre),s.f1+3)].lerp(X[min(max(int(math.floor(t))+1,-pre),s.f1+3)],t-math.floor(t)); return g
def seated(p,SM,seat,feet,lean=0,spread=.09):
    """Sits on a moving seat: hips on the seat, feet locked to the floor of the sleigh."""
    p.obj=SM; hz=p.b['hips'].head_local; p.key('hip_y',(1,seat[1]-hz.y)); p.key('hip_z',(1,seat[2]+.085*p.h/1.0*(1 if p.h<1.3 else .55)-hz.z)); p.key('hip_pitch',(1,-14)); p.key('spine_bend',(1,10+lean))
    for S,sg in(('L',1),('R',-1)): x=p.rest['foot.'+S]; p.foot[S]=lambda t,x=x,sg=sg: (T(V((sg*spread,feet[1],feet[2]+x.translation.z)))@R(-12,'X')@x.to_3x3().to_4x4(),0.)
    return p
def driver(s,SM,seed=3):
    q=s.who('COURIER',seed); seated(q,SM,(0,.06,.87),(0,-.50,.50),2)
    for S,sg in(('L',1),('R',-1)): q.hand[S]=lambda t,Mc,S=S,sg=sg: A.grip(q,S,(sg*.13,-.42,1.24+.012*math.sin(t*.5+sg)),(-sg*.55,.1,-.8),(-sg*.35,-.9,.15),deep=.62,off=.028); q.key('fist.'+S,(1,.9))
    return q
def nest(s,SM,seed=1,hug=True):
    """Pip in the blankets behind the bench, both arms round the present on his lap."""
    p=s.who('PIP',seed); seated(p,SM,(0,.92,.97),(0,.70,.92),0,.055); lap=lambda t: SM(t)@T(V((0,.665,1.085+.004*math.sin(t*.9))))@R(3*math.sin(t*.23))
    for S,sg in(('L',1),('R',-1)): p.hand[S]=p.onworld(S,lap,(sg*.137,-.02,.135),(-sg,0,-.15),(-sg*.12,-.95,.1)); p.key('fist.'+S,(1,.14)); p.key('spread.'+S,(1,.6))
    p.lap=lap; return p
def horsebreath(s,team,times,seed=0):
    if s.mode=='gray': return
    sc=bpy.context.scene
    for i,(k,t0) in enumerate(times):
        sc.frame_set(int(t0)); h=team['horses'][k]; ar=next(o for o in bpy.data.objects if o.type=='ARMATURE' and k in o.name.lower()); b=ar.pose.bones['Jaw']; q=ar.matrix_world@b.matrix; at=(ar.matrix_world@ar.pose.bones['Head'].head).lerp(ar.matrix_world@b.head,1.); f=(ar.matrix_world.to_3x3()@V((0,-1,0))).normalized(); at=at+f*.42+V((0,0,-.16)); steam_puffs(s,at,(f+V((0,0,-.35))).normalized()*1.5,t0,seed+i,n=8,size=.17,life=26,a0=.5)
# ---------------------------------------------------------------- S20
def S20(s):
    h=RW.icestation(s,view=52); b=SB.load(ice=True); IC.settled(h,b['root']); SK.cycles(); sl,team,rig,ropes=rigup(s); f=V((.62,-.785,0)); rig.location=V((-1.2,12.6,.05)); rig.rotation_euler=(0,0,math.atan2(f.x,-f.y)); H.idle(team,-30,s.n+10); sn=ev('S20','horse_snort'); H.formation(team,0.); H.shake_wings(team['horses']['bay'],int(sn)-8,int(sn)+22,.6); H.bake(team,-1,s.n+3); S_.slack(ropes,1,3.)
    tk,nd=ev('S20','courier_take'),ev('S20','nod'); o=s.who('SAILOR_A',4); c=s.who('COURIER',3); p=s.who('PIP',1); o.place((-2.62,3.62,.12),74); c.place((-1.62,3.32,.14),-106); p.place((-2.38,2.72,.04),128)
    pm=pkeys((1,(-2.30,3.53,1.02),74,4),(tk-6,(-2.22,3.50,1.06),74,2),(tk-1,(-2.14,3.475,1.09),74,-2),(tk+4,(-2.12,3.47,1.10),74,-1),(tk+13,(-1.99,3.42,1.16),82,-6),(tk+20,(-1.985,3.42,1.20),96,-14),(nd-2,(-1.98,3.42,1.17),74,-4),(s.n,(-1.98,3.42,1.13),74,0))
    for S,sg in(('L',1),('R',-1)):
        go=o.onworld(S,pm,(sg*.140,-.03,.045),(-sg,0,.35),(0,-.95,.1)); o.hands(S,(-9,go,1),(tk+5,None,13)); o.key('fist.'+S,(1,.2),(tk+4,.2),(tk+8,.05),(tk+18,.3)); gc=c.onworld(S,pm,(-sg*.140,.03,.095),(sg,0,.1),(0,.95,.15)); c.hands(S,(-9,lambda t,Mc,S=S,sg=sg: A.handm((sg*.22,-.30,1.00),(-sg*.9,0,.3),(0,-1,.25)),1),(tk-10,gc,9)); c.key('fist.'+S,(1,.15)); c.key('spread.'+S,(1,.6)); p.hand[S]=lambda t,Mc,S=S,sg=sg: Mc@p.rest['chest'].inverted()@A.handm((sg*.05,-.19,p.b['chest'].head_local.z-.05),(-sg,.3,.1),(-sg*.35,-.3,.9)); p.key('fist.'+S,(1,.45))
    hc=lambda t: c.obj(t)@V((0,-.12,1.56)); hp=lambda t: p.obj(t)@V((0,-.12,.86)); ho_=lambda t: o.obj(t)@V((0,-.12,1.36)); px=lambda t: pm(t)@V((0,0,.12)); o.gaze=lambda t: px(t) if t<tk+3 else hc(t); c.gaze=lambda t: ho_(t) if t<tk-9 else (px(t) if t<nd-8 else hp(t)); p.gaze=lambda t: px(t) if t<nd-10 else hc(t)
    o.key('spine_bend',(1,8),(tk,16),(tk+12,2)); o.key('head_pitch',(1,-2),(tk+6,-6)); o.face(smile=[(1,.5),(tk+8,.9)],squint=[(1,.4)],browUp=[(1,.3)]); o.blink(tk+9)
    c.key('spine_bend',(1,4),(tk-3,16),(tk+12,2),(nd-2,3),(s.n,3)); c.key('head_pitch',(1,0),(tk,8),(tk+14,14),(nd-6,12),(nd-3,2),(nd+2,17,'io'),(nd+7,4),(s.n,5)); c.key('head_yaw',(1,0),(tk+16,-10),(nd-6,-8),(nd,34,'out'),(s.n,34)); c.key('head_roll',(1,0),(tk+16,9),(nd,-4)); c.face(browUp=[(1,.2),(tk+14,.65),(nd,.4)],squint=[(1,.15),(tk+14,.4),(nd+4,.45)],smile=[(1,.15),(nd-4,.25),(nd+6,.95)],press=[(tk+6,0),(tk+14,.5),(nd,.1)]); c.blink(tk+18,nd+9)
    p.key('head_pitch',(1,-16),(tk+6,-22),(nd,-26),(s.n,-24)); p.key('head_yaw',(1,16),(nd,-10)); p.key('spine_bend',(1,-4)); p.fn('hip_z',lambda t: .012*math.sin(t*.42)*(t>8)); p.face(browIn=[(1,.7),(nd,.8),(nd+7,.1)],browUp=[(1,.5),(nd+6,.9)],smile=[(1,.15),(nd+2,.2),(nd+9,1.05)],jaw=[(nd+3,0),(nd+9,.25)],wide=[(1,.3),(nd+5,.6)]); p.key('ears',(1,-8),(nd,-6),(nd+7,14)); p.blink(12,nd-3); [q.fn('hip_x',lambda t,q=q: .008*q.h*math.sin(t*.07+q.h)) for q in(o,c,p)]; [setattr(q,'wind',lambda t,x: V((1.6,-.4,.1))) for q in(o,c,p)]; breath(s,o,(6,tk+10)); breath(s,c,(tk-4,nd-6)); breath(s,p,(3,tk+12,nd+8)); [q.bake() for q in(o,c,p)]; s.present(pm); horsebreath(s,team,[('arabian',sn),('bay',12),('arabian',14)])
    L.light('AREA','key',(-4.3,1.7,2.8),(-2.0,3.3,1.1),70,'#ffc07a',.8); L.light('AREA','rim',(.6,5.6,2.9),(-2.0,3.3,1.1),80,'#9fd8e8',1.); L.light('AREA','hrim',(6.,7.5,4.5),(2.,8.,1.6),300,'#8fe0c8',2.5)
    s.move([(1,(-5.05,-1.05,1.22),(-1.62,3.75,1.18),44),(s.n,(-4.72,-.72,1.24),(-1.70,3.65,1.17),46,0,'io')],shake=.35,fstop=3.2)
# ---------------------------------------------------------------- S21
def S21(s):
    h=RW.icestation(s,view=82); b=SB.load(ice=True); IC.settled(h,b['root']); SK.cycles(); sl,team,rig,ropes=rigup(s); rig.location=V((13,1,.06)); rig.rotation_euler=(0,0,math.pi/2); cut=39; pw,wo,np_=ev('S21','hoof_paw'),ev('S21','wings_open'),ev('S21','neck_pat'); H.formation(team,0.); H.idle(team,-30,s.n+10); H.paw(team['horses']['arabian'],int(pw)-3,int(pw)+26,'R',2); H.shake_wings(team['horses']['arabian'],int(wo)-6,int(wo)+22,1.); H.shake_wings(team['horses']['palomino'],int(wo)+2,int(wo)+28,.9); H.shake_wings(team['horses']['bay'],10,34,.7); H.bake(team,-1,s.n+3); S_.slack(ropes,1,3.2); S_.slack(ropes,30,1.6); S_.slack(ropes,48,1.1); SM=track(s,sl)
    q=s.who('COURIER',3); seat=lambda t: SM(t); c1=q; ar=next(o for o in bpy.data.objects if o.type=='ARMATURE' and 'arabian' in o.name.lower()); HD={}
    for f_ in range(-24,s.n+4): bpy.context.scene.frame_set(f_); HD[f_]=(ar.matrix_world@ar.pose.bones['Head'].head).copy(),(ar.matrix_world@ar.pose.bones['Head'].matrix).to_3x3().normalized()
    hd=lambda t: HD[min(max(int(t),-24),s.n+3)][0]; h0=hd(5); W0=T(V((h0.x+.80,h0.y-.34,.03)))@R(-112); C.log('horse head',h0)
    # setup A: at the lead horse's neck; setup B: she is on the bench, turned to Pip
    q.place((0,0,0)); q.obj=lambda t: W0 if t<cut else seat(t); hz=q.b['hips'].head_local; q.key('hip_y',(1,0),(cut-1,0),(cut,.06-hz.y,'hold')); q.key('hip_z',(1,0),(cut-1,0),(cut,.87+.09-hz.z,'hold')); q.key('hip_pitch',(cut-1,0),(cut,-14,'hold')); q.key('spine_bend',(1,-2),(cut-1,-2),(cut,10,'hold'),(s.n,14)); q.key('spine_twist',(cut-1,0),(cut,-40,'hold'),(56,-42),(68,-6)); q.key('head_yaw',(1,4),(cut-1,-4),(cut,-50,'hold'),(57,-52),(69,0)); q.key('head_pitch',(1,-20),(cut-1,-16),(cut,10,'hold'),(69,2))
    for S,sg in(('L',1),('R',-1)):
        x=q.rest['foot.'+S]; q.foot[S]=lambda t,x=x,sg=sg: (x.copy(),0.) if t<cut else (T(V((sg*.10,-.50,.50+x.translation.z)))@R(-12,'X')@x.to_3x3().to_4x4(),0.)
        q.hand[S]=lambda t,Mc,S=S,sg=sg: (W0.inverted()@A.handm(hd(t)+V((.17-.03*math.sin((t-4)*.30),-.15,-.02+.085*math.sin((t-4)*.30))),(-.35,1,0),(-.35,.1,1)) if S=='R' else W0.inverted()@A.handm(hd(t)+V((.33,.10,-.30)),(-.8,-.2,.35),(-.5,.2,.9))) if t<cut else A.grip(q,S,(sg*.13,-.42,1.24),(-sg*.55,.1,-.8),(-sg*.35,-.9,.15),deep=.62,off=.028); q.key('fist.'+S,(1,.08),(cut-1,.08),(cut,.9,'hold'))
    q.gaze=lambda t: hd(t)+V((.12,-.1,0)) if t<cut else (SM(t)@V((0,.75,1.46)) if t<60 else SM(t)@V((0,-9,1.8))); q.face(smile=[(1,.7),(cut-1,.8),(cut,.6,'hold'),(52,1.),(70,.5)],squint=[(1,.4)],jaw=[(1,.05),(8,.3),(12,.08),(18,.25),(22,.05),(cut-1,0),(cut,0,'hold'),(47,.32),(50,.1),(53,.28),(57,0)],browUp=[(1,.2),(cut-1,.2),(cut,.4,'hold'),(52,.8),(66,.2)]); q.blink(17,59)
    p=nest(s,SM); p.key('head_pitch',(1,-14),(cut,-16),(56,-12),(66,-6)); p.key('head_yaw',(1,-10),(cut,-6),(58,4)); p.gaze=lambda t: SM(t)@V((.0,.0,1.62)) if t<60 else SM(t)@V((0,-8,2.)); p.face(browIn=[(1,.4),(cut+4,.9),(62,.3)],browUp=[(1,.7),(cut+6,1.)],smile=[(1,.2),(cut+8,.3),(54,.9),(72,.5)],stretch=[(1,.2),(cut+6,.5),(56,.1)],wide=[(1,.4),(cut+4,.8)],jaw=[(1,.08),(64,.25)]); p.key('ears',(1,-8),(52,-4),(60,14)); p.fn('shrug',lambda t: -6); p.blink(cut+9,63); [setattr(z,'wind',lambda t,x: V((1.8,-.5,.1))) for z in(q,p)]; p.cuts=[cut]; q.bake(); p.bake(); s.present(p.lap); breath(s,p,(cut+3,cut+22)); breath(s,q,(9,cut+8)); horsebreath(s,team,[('arabian',3),('arabian',24),('palomino',15)]); s.cuts=[cut]
    L.light('AREA','key',(h0.x-1.6,-3.8,2.9),(h0.x,-.2,1.5),120,'#ffc07a',.9); L.light('AREA','rim',(h0.x+2.6,3.8,3.8),(h0.x,0,1.6),260,'#8fe6d0',1.8); k=SM(60); L.light('AREA','key2',k@V((-1.9,-.9,2.7)),k@V((0,.5,1.4)),85,'#ffdcb4',.8); L.light('AREA','rim2',k@V((1.6,1.9,2.6)),k@V((0,.5,1.3)),46,'#8fe6d0',.8)
    a=k@V((-2.15,.10,1.86)); tg=k@V((0.,.46,1.44)); hx=h0.x; s.move([(1,(hx+.6,-5.3,.62),(hx-.75,.2,1.16),33),(cut-1,(hx+.3,-4.9,.92),(hx-.65,.2,1.44),34,0,'io'),(cut,a,tg,40,0,'hold'),(s.n,k@V((-2.0,.06,1.82)),k@V((0.,.42,1.46)),42,0,'io')],shake=.4,fstop=4.)
# ---------------------------------------------------------------- S22
def S22(s):
    h=RW.icestation(s,view=58,auro=1.2,t0=8.); sl,team,rig,ropes=rigup(s); SK.hero_lights(rig,.75); un,lo=ev('S22','wings_unfold'),ev('S22','lift_off'); v0,v1,rp=6.5,12.,46; H.formation(team,0,8); H.formation(team,1,int(un)+4); H.gallop(team,-20,int(lo)+4,speed=v1,v0=v0,ramp=rp); H.unfold(team,int(un)-9,int(un)+13); H.fly(team,int(un)+12,s.n+20,beats=1.75,bl=14,amp=1.05,pitch=2); H.gallop(team,int(un)+12,int(lo)+2,speed=v1,v0=v1) if False else None; H.bake(team,-1,s.n+4); S_.ride(sl,-1,s.n+4,air=(lo,16)); S_.slack(ropes,1,1.05)
    H.travel(rig,1,s.n+4,v1,v0=v0,ramp=rp,start=(74,0,.10),direction=(1,0,0)); up=lambda f: 0 if f<lo-2 else 4.6*((f-lo+2)/26)**2*1.0; sc=bpy.context.scene; X={}
    for f in range(-24,s.n+5): sc.frame_set(f); X[f]=rig.location.copy()
    for f in range(-24,s.n+5): rig.location=X[f]+V((0,0,up(f))); rig.keyframe_insert('location',frame=f); pt=-A.ease('io',(f-lo+6)/14)*.20; rig.rotation_euler=(pt,0,math.pi/2); rig.keyframe_insert('rotation_euler',frame=f)
    SM=track(s,sl); c=driver(s,SM); p=nest(s,SM); w=lambda t,x: V((-7.5-2*math.sin(t*.4),.4*math.sin(t*.7),.4)); c.wind=p.wind=w; bob=lambda t: math.sin(t*.63)*(t<lo); c.fn('spine_bend',lambda t: 6+4*bob(t)); p.fn('spine_bend',lambda t: 4*bob(t+1)); c.key('head_pitch',(1,-6),(lo,-6),(lo+12,-16)); c.face(smile=[(1,.4),(lo,.6),(s.n,1.)],browMad=[(1,.5),(lo+8,.2)],jaw=[(8,0),(12,.6),(18,.1)]); p.key('head_pitch',(1,-4),(lo,2),(lo+8,-10)); p.face(wide=[(1,.7),(lo+4,1.1)],jaw=[(1,.3),(lo+4,.8)],stretch=[(1,.6)],browUp=[(1,.8)]); p.key('ears',(1,-22)); c.bake(); p.bake(); s.present(p.lap)
    if s.mode!='gray': icespray(s,rig,lo)
    r=lambda f: X[min(max(int(f),-24),s.n+4)]; q=[]
    for f in range(-1,s.n+3,2):
        k=A.ease('io',(f-lo+14)/34); a=r(f)+V((11.6-1.3*f/96,-5.0+.7*f/96,.60)); st=r(lo-6)+V((15.5,-3.9,.50)); ps=a.lerp(st,k); tg=r(f)+V((5.4-2.0*k,.2,1.75+up(f)*.85)); q.append((f,ps,tg,25-1.5*k,0,'lin'))
    s.move(q,shake=lambda t: .9+.6*(t<lo),rate=1.1)
def icespray(s,rig,lo):
    """Ice chips and powder thrown by hooves and runners until they leave the ground."""
    rg=np.random.default_rng(8); m=M.P('snow'); from chars.parts import ball; me=[C.mesh('chip%d'%i,*(lambda b:(b[0]*rg.uniform(.6,1.4,(len(b[0]),1)),b[1]))(ball((0,0,0),1.,7,5)[:2]),mat=m,smooth=60) for i in range(4)]; [setattr(o,'hide_render',True) for o in me]; sc=bpy.context.scene; X={}
    for f in range(-20,int(lo)+3): sc.frame_set(f); X[f]=rig.location.copy()
    for i in range(420):
        b=rg.uniform(-14,lo-1); q=X[int(b)]; hf=rg.random()<.72; at=q+V(((rg.uniform(3.4,8.8) if hf else rg.uniform(-1.6,-.2)),rg.choice([-1,1])*(rg.uniform(.3,1.5) if hf else .5),.03)); v=V((rg.uniform(1.,6.),rg.normal(0,1.5),rg.uniform(.8,3.6 if hf else 1.8))); o=bpy.data.objects.new('ch',me[i%4].data); C.link(o); r0=abs(rg.normal(0,.014))+.005; n=16
        for k in(0,3,6,9,12,16): u=k/24; p=at+v*u+V((0,0,-4.9*u*u)); p.z=max(p.z,.01); o.location=p; e=1-.7*(k/16)**2; o.scale=(r0*e,)*3; o.rotation_euler=(k*.5,k*.3,i); [o.keyframe_insert(z,frame=float(b+k)) for z in('location','scale','rotation_euler')]
        o.scale=(0,0,0); o.keyframe_insert('scale',frame=float(b-.5)); o.keyframe_insert('scale',frame=float(b+17))
# ---------------------------------------------------------------- flight
def flight(s,base,rot,v=15.,beats=1.45,dawn=(0,0),aurora=1.15,path=None,glide=0.,t0=12.,light=1.,phase=0.,**w):
    """Team and sleigh over the clouds. path(f) -> offset, pitch, roll added to steady forward flight."""
    RW.alpsnight(s,tuple(base),dawn=dawn[0],auro=aurora*.85,t0=t0,**w); sl,team,rig,ropes=rigup(s); SK.hero_lights(rig,light*.55); H.formation(team,1.); H.fly(team,-30,s.n+20,beats=beats,glide=glide,phase=phase); H.bake(team,-1,s.n+4); S_.ride(sl,-1,s.n+4,air=(-60,10)); S_.slack(ropes,1,1.04); path=path or (lambda f:(V((0,0,0)),0,0)); X={}
    for f in range(-24,s.n+5): o,pt,rl=path(f); X[f]=V(base)+V((0,-v*(f-1)/24,0))+o; rig.location=X[f]; rig.rotation_euler=(D(rot+pt),D(rl),0); rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f)
    return sl,team,rig,(lambda f: X[min(max(int(f),-24),s.n+4)])
def crew(s,sl,cface=None,pface=None,wind=(0,9.5,.7),lamp=True):
    SM=track(s,sl); c=driver(s,SM); p=nest(s,SM); w=lambda t,x: V(wind)*(1+.22*math.sin(t*.9)+.15*math.sin(t*1.7))+V((1.4*math.sin(t*.55),0,.8*math.sin(t*.8))); c.wind=p.wind=w; return SM,c,p
def S23(s):
    sl,team,rig,r=flight(s,(0,0,33),-2.5,v=16.,sea=False,path=lambda f:(V((0,0,1.4*math.sin(f*.05))),1.5*math.cos(f*.05),3*math.sin(f*.04))); SM,c,p=crew(s,sl); c.face(smile=[(1,.8)]); p.key('head_yaw',(1,-40),(60,-20)); p.face(wide=[(1,.8)],smile=[(1,.6)],browUp=[(1,.8)],jaw=[(1,.3)]); p.key('ears',(1,-24)); c.bake(); p.bake(); s.present(p.lap)
    b_=V((0,0,33)); RK.vdbclouds([(1,b_+V((30,-6,-8.5)),52,.4,.8),(3,b_+V((50,-46,-9)),74,1.9,.8),(5,b_+V((36,-82,-9)),62,2.7,.8),(7,b_+V((92,24,-9)),115,.9,.7),(2,b_+V((13,-34,-8.5)),24,.2,.8),(9,b_+V((120,-74,-8)),170,2.2,.7),(4,b_+V((16,8,-8.5)),30,1.1,.8),(6,b_+V((210,6,-9)),250,.3,.7),(8,b_+V((260,-180,-5)),310,1.4,.6),(10,b_+V((440,70,2)),430,2.9,.55),(3,b_+V((66,-64,-26)),170,4.4,.6),(7,b_+V((60,-10,-30)),170,5.2,.6),(1,b_+V((150,-140,-24)),240,3.3,.6)],dens=.55,glow=('#9db6e2',.022)); RK.aurora('AUR3',(12500,-2500,33),26000,5200,900,1.0,seed=6,t0=20.,rot=80,folds=2.0)
    s.move([(f,r(f)+V((-15.5+.045*f,-9.5+.075*f,2.3-.012*f)),r(f)+V((0,-7.6+.060*f,1.45)),52,0,'lin') for f in range(-1,s.n+3,2)],shake=.7,rate=.7)
def S24(s):
    sl,team,rig,r=flight(s,(0,0,36),-3.,v=16.,sea=False,path=lambda f:(V((0,0,.7*math.sin(f*.11))),2.2*math.cos(f*.11),5*math.sin(f*.06)),t0=16.); SM,c,p=crew(s,sl,wind=(0,11.,1.)); e=lambda a,b,t: A.ease('io',(t-a)/(b-a)); p.key('head_pitch',(1,16),(10,14),(20,-4,'io'),(34,-20),(48,-24)); p.key('head_yaw',(1,-6),(20,-22),(48,-30)); p.key('head_roll',(1,-6),(24,5),(48,-4)); p.key('spine_bend',(1,16),(24,4),(48,-6)); p.key('shrug',(1,-20),(22,-10),(40,0)); p.gaze=None; p.key('eye_pitch',(1,-14),(12,-10),(22,6),(48,12)); p.key('eye_yaw',(1,6),(22,-12),(48,-14))
    p.face(squint=[(1,.85),(10,.8),(20,0)],stretch=[(1,1.),(14,.8),(26,.2)],browIn=[(1,1.),(16,.9),(28,.2)],press=[(1,.2),(12,0)],jaw=[(1,.05),(14,.15),(24,.45),(36,.85),(48,.95)],smile=[(1,0),(16,.1),(28,.9),(48,1.2)],uplip=[(18,0),(32,.8)],wide=[(12,0),(22,1.),(48,.7)],browUp=[(14,.2),(26,1.),(48,1.)],lolip=[(1,.4),(30,.3)]); p.key('ears',(1,-26),(20,-18),(40,-10)); p.blink(18); c.bake(); p.bake(); s.present(p.lap)
    b_=V((0,0,-30)); RK.vdbclouds([(3,b_+V((-14,40,8)),46,1.9,.8),(5,b_+V((44,58,-4)),80,2.7,.85),(7,b_+V((4,96,-2)),130,.9,.8),(9,b_+V((90,150,2)),200,2.2,.8),(6,b_+V((-60,190,4)),240,.3,.75),(8,b_+V((60,330,10)),380,1.4,.7),(10,b_+V((240,360,14)),420,2.9,.7)],dens=.5,glow=('#9db6e2',.035)); RK.aurora('AUR3',(3000,12500,36),26000,6600,900,1.05,seed=6,t0=20.,rot=150,folds=2.0)
    m=lambda f,v: SM(f)@V(v); s.move([(f,m(f,(-1.42+.002*f,.30,1.66+.0008*f)),m(f,(.0,.86,1.50)),47+.10*f,0,'lin') for f in range(-3,s.n+5)],shake=.35,rate=.9,fstop=3.5); L.light('AREA','warm',(-.7,-.35,2.15),(0,.85,1.45),7,'#ffb866',.35,parent=rig); L.light('AREA','auro',(1.6,1.0,2.8),(0,.8,1.5),26,'#58f0b4',.9,parent=rig); L.light('AREA','moon',(-1.6,1.9,2.6),(0,.85,1.5),26,'#b8c8ff',.7,parent=rig)
def S25(s):
    b0=ev('S25','cloud_burst'); z=lambda f: 3.4-13.5*(1-A.ease('out',(f+10)/64)); sl,team,rig,r=flight(s,tuple(SK.FLY),-6.,v=13.,beats=1.45,aurora=1.35,t0=20.,near=-17.,path=lambda f:(V((0,0,z(f))),-9*(1-A.ease('io',(f-4)/46)),3*math.sin(f*.03))); SM,c,p=crew(s,sl,wind=(0,8.,.4)); p.key('head_pitch',(1,-10),(30,-26)); p.face(jaw=[(1,.3),(30,.8)],wide=[(1,.8)],smile=[(1,.6),(40,1.)],browUp=[(1,1.)]); c.key('head_pitch',(1,-4),(40,-16)); c.face(smile=[(1,.8)]); c.bake(); p.bake(); s.present(p.lap); base=V(SK.FLY); RK.vdbclouds([(1,base+V((40,-44,-9)),60,.4,.8),(3,base+V((70,14,-10)),95,1.9,.8),(5,base+V((26,-92,-9)),70,2.7,.8),(7,base+V((130,-70,-8)),190,.9,.7),(2,base+V((-4,-40,-9.5)),24,.2,.8),(9,base+V((190,80,-10)),240,2.2,.7),(4,base+V((9,20,-10)),44,1.1,.8),(6,base+V((260,-210,-6)),300,.3,.7),(8,base+V((420,60,0)),420,1.4,.6),(10,base+V((520,-330,4)),520,2.9,.55)],dens=.55,glow=('#9db6e2',.035)); RK.aurora('AUR3',(base.x+15500,base.y-10500,base.z),26000,8200,2600,1.0,seed=5,t0=31.,rot=62,folds=2.1); y=lambda f: V((0,-13.*(f-1)/24*.80,0))
    s.move([(f,base+y(f)+V((-13.2-1.6*A.ease('io',f/108),7.0+1.0*f/108,-4.4+2.0*A.ease('io',f/100))),base+y(f)+V((5.,-10.5,5.6+1.6*A.ease('io',f/100))),24-3*A.ease('io',f/108),0,'lin') for f in range(-1,s.n+3,2)],shake=.35,rate=.35)
def S26(s):
    """They tip over the last ridge and the village glows below in the first light."""
    td=ev('S26','tip_down'); RW.village(s,roof=False,expo=.55); sl,team,rig,ropes=rigup(s); SK.hero_lights(rig,.4); H.formation(team,1.); H.fly(team,-30,s.n+20,beats=1.0,glide=.45); H.bake(team,-1,s.n+4); S_.ride(sl,-1,s.n+4,air=(-60,10)); S_.slack(ropes,1,1.04); f0=V((.86,.51,0)).normalized(); hd=math.degrees(math.atan2(f0.x,-f0.y)); X={}
    for f in range(-24,s.n+5): e=A.ease('io',(f-td)/26); X[f]=V((-150,-106,84))+f0*(17.*(f-1)/24)+V((0,0,-11*max(0,(f-td)/60)**1.6)); rig.location=X[f]; rig.rotation_euler=(D(-1+17*e),D(-6*A.ease('io',(f-14)/30)),D(hd)); rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f)
    SM,c,p=crew(s,sl,wind=tuple(-f0*9.+V((0,0,1.6)))); c.key('head_pitch',(1,-4),(30,8)); p.key('head_pitch',(1,-8),(30,6)); p.key('head_yaw',(1,18),(30,24)); p.face(smile=[(1,.9)],wide=[(1,.7)]); c.bake(); p.bake(); s.present(p.lap); r=lambda f: X[min(max(int(f),-24),s.n+4)]; sd=V((f0.y,-f0.x,0))
    s.move([(f,r(f)-f0*(9.4-.6*A.ease('io',f/60))+sd*1.6+V((0,0,3.6+1.6*A.ease('io',(f-td)/36))),r(f)+f0*12.-sd*.5+V((0,0,-1.6-4.2*A.ease('io',(f-td)/36))),28,2*A.ease('io',(f-td)/30),'lin') for f in range(-1,s.n+3,2)],shake=.5,rate=.6)
