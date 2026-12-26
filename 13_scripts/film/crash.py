"""The crash: avalanche, derailment, fall, plunge, flood, transformation into the submarine, handover down the hatch. C1-C9."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
from film.core import *
from film.act1 import chestpos, carry, vapour
from film.act2 import cabset, rattle
from film.act3 import pkeys, clearglass
from film import crashset as CS
from real import kit as RK, worlds as RW, fx as FX
from rail import loco as LO
from deep import sub as SB, deep as DP
V=Vector; T=Matrix.Translation; R=lambda a,ax='Z': Matrix.Rotation(D(a),4,ax); ICE=CS.ICE
def mats(): return RK.snow(bpy.data.materials.new('fx_snow'),.8), iceblock(bpy.data.materials.new('fx_ice'))
def iceblock(m):
    """A slab torn out of the sheet: wind-packed snow on top, clear blue-green ice with bubbles and white fracture faces on the sides."""
    t=RK.begin(m); g=t.n('ShaderNodeNewGeometry'); p=t.n('ShaderNodeTexCoord').outputs['Object']; nz=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeTexCoord').outputs['Normal']}).outputs[2]; sc,sh=RK.snowlayer(t,p,1.4); fr=t.rng(t.noise(t.stretch(p,(1,1,.4)),1.1,7,.72),.40,.70); ic=t.mix(fr,(.16,.31,.37,1),(.70,.80,.85,1)); top=t.m('MULTIPLY',t.rng(nz,.75,.93),t.rng(t.noise(p,.55,5,.62),.36,.50)); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':t.mix(top,ic,sc),'Roughness':t.fmix(top,t.fmix(fr,.10,.45),.62),'IOR':1.31,'Subsurface Weight':t.fmix(top,.55,.18),'Subsurface Scale':.16,'Subsurface Radius':(.25,.75,1.)}); t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':.8,'Distance':.07,'Height':t.m('ADD',t.noise(p,3.4,6,.62),t.m('MULTIPLY',sh,.25))}).outputs[0]); t.L.new(b.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); return m
def spark(): return M.glow('LCD_spark','#ff9a3a',60,'#fff0c0')
def train(s,f0sim,parts=('LOCO','TENDER','CARRIAGE_A','CARRIAGE_END'),wheel=13.):
    h=LO.load(parts=parts); hit,P=CS.poses(CS.sim()); CS.ride(s,h,P,f0sim,wheel); fh=hit-f0sim+1; at=lambda k,f,q=(0,0,0): P[k][min(max(int(round(f0sim+f-1)),0),len(P[k])-1)]@V(q)
    if 'CARRIAGE_A' in h['colls'] :   # the avalanche swallows the middle carriage
        for o in h['colls']['CARRIAGE_A'].all_objects: o.hide_render=False; o.keyframe_insert('hide_render',frame=-4); o.hide_render=True; o.keyframe_insert('hide_render',frame=max(-3,int(fh+17)))
    return h,P,fh,at
def avalanche(s,fh,x0=0.,power=1.,seed=1,n=11,reach=9.,N=5200):
    """Powder front made of simulated clouds rolling down on the line, with a storm of snow blocks in and ahead of it."""
    sm,_=mats(); rg=np.random.default_rng(seed); G=lambda x,y: float(CS.ground(np.array([x]),np.array([y]))[0]); it=[(1+(i*3)%10,rg.uniform(0,6.28),rg.uniform(.75,1.)) for i in range(n)]
    def keys(i):
        x=x0-46+i*92/(n-1)+rg.normal(0,4); late=rg.uniform(0,9)+abs(x-x0)*.16; o=[]; v=rg.uniform(24,29)
        for k in(-44,-28,-14,-4,6,18,34,56,84): f=fh+k+late; y=5-v*(k)/24 if k<0 else 5-(1-math.exp(-k/16))*reach; sz=np.interp(k,[-44,-14,0,18,84],[10,20,27,38,54])*rg.uniform(.9,1.1); o.append((f,(x+k*.05,y,G(x,min(y,70))+sz*.26),sz,(k+44)*.020*(1 if i%2 else -1)))
        return o
    FX.rolling(it,keys,.62*power); c=FX.chunks('snowblock',sm,7,2,.55); t0=fh+rg.uniform(-36,14,N); y0=1.+np.maximum(0,-(t0-fh))*1.0+rg.uniform(0,9,N); x=x0+rg.uniform(-42,42,N); z0=CS.ground(x,np.minimum(y0,90))+rg.uniform(.3,4.5,N); FX.ballistic('blocks',c,np.c_[x,y0,z0],np.c_[rg.normal(0,3,N),-rg.uniform(17,30,N),rg.uniform(-3,7.5,N)],t0,rg.uniform(1.4,3.,N),FX.pieces(rg,N,.03,.62),floor=CS.ground(x,np.maximum(y0-32,-26))+.1,spin=5,seed=seed); return c
def burst(name,at,n,t0,dirv,spread,size,life=1.6,src=None,seed=0,g=-9.8,floor=None,jitter=.4,span=3): rg=np.random.default_rng(seed); v=np.array(dirv,float)+rg.normal(0,1,(n,3))*np.array(spread); return FX.ballistic(name,src,np.array(at,float)+rg.normal(0,jitter,(n,3)),v,t0+rg.uniform(0,span,n),rg.uniform(.6,1.2,n)*life,FX.pieces(rg,n,size*.3,size*3.2),floor=floor,seed=seed,g=g)
# ---------------------------------------------------------------- C1 the hit
def C1(s):
    q=int(CS.sim()['hit']); fh=17; h,P,fh,at=train(s,q-fh+1); CS.build(s); c=avalanche(s,fh,2.,1.15); lo=at('LOCO',fh,(0,-1,2)); 
    burst('hitburst',lo+V((0,2.2,0)),2600,fh-1,(5,-13,7),(6,5,4.5),.17,1.8,c,3,floor=-6.,jitter=1.6,span=7); burst('sparks',at('LOCO',fh,(1.,-1,.1)),160,fh,(8,-7,3.5),(3,3,2.4),.022,.8,part_(spark()),4,jitter=.8,span=16); 
    FX.rolling([(2,.3,1.),(6,2.,1.),(9,4.,1.)],lambda i:[(fh-2,tuple(lo+V((-6+6*i,4,-1.5))),.03,0),(fh,tuple(lo+V((-6+6*i,3,-.3))),3.5,.05),(fh+5,tuple(lo+V((-6+6.5*i,0,1.2))),10,.2),(fh+24,tuple(lo+V((-3+8*i,-6,1.5))),19,.5)],.8,name='HB'); L.light('AREA','k',(16,-22,9),(2,-2,2),2600,'#ffb58a',5.)
    s.move([(f,V((19.5-.05*f,-16.-.03*f,1.3)),at('LOCO',max(1,f-2),(0,-1.5,2.1))*.86+V((4,3.,3.4))*.14,28,3*A.ease('io',(f-fh)/8),'lin') for f in range(-1,s.n+3)],shake=lambda t: .5+3.6*math.exp(-max(0,t-fh-2)/9)*A.ease('io',(t-fh+1)/3)+min(1.2,max(0,(t-3)/12)),rate=1.5)
def part_(m,r=1.):
    o=bpy.data.objects.get('fxball_'+m.name)
    if not o: from chars.parts import ball; o=C.mesh('fxball_'+m.name,*ball((0,0,0),r,8,6)[:2],mat=m,smooth=180); o.hide_render=True
    return o
# ---------------------------------------------------------------- C2 inside: everything flies
def C2(s):
    s.shutter=.13
    h=cabset(s,40,hide=('CAB_REAR',),lan=True); L.world('#b4bede','#bcc4e0','#aab4d6',1.2); hit=9; roll=lambda t: 0 if t<hit else -78*A.ease('io',(t-hit)/30)+7*math.sin((t-hit)*.9)*math.exp(-(t-hit)/14); g=lambda t: R(roll(t),'Y').inverted().to_3x3()@V((0,0,-1)); c=s.who('CONDUCTOR',3); p=s.who('PIP',1); fl=lambda t,a: A.ease('io',(t-hit-a)/12)
    c0,p0=T(V((.44,.10,0)))@R(-160),T(V((-.34,.34,0)))@R(170); arc=lambda t,k: math.sin(min(1,max(0,(t-hit)/26))*math.pi)*k
    c.obj=lambda t: T(V((-.42*fl(t,2),.12*fl(t,3),.16*arc(t,1)+.10*fl(t,8))))@c0@R(-46*fl(t,2),'Y')@R(10*math.sin(t*.4)*fl(t,0),'X'); p.obj=lambda t: T(V((-.30*fl(t,1),.10*fl(t,0),.62*arc(t,1)+.20*fl(t,10))))@p0@R(-62*fl(t,1)+16*math.sin(t*.33)*fl(t,4),'Y')@R(-24*arc(t,1),'X')
    for q,k in((c,1.),(p,1.6)):
        for S,sg in(('L',1),('R',-1)): x=q.rest['foot.'+S]; q.foot[S]=lambda t,x=x,sg=sg,k=k,q=q: (T(V((x.translation.x*(1+.8*fl(t,2)*k*.6),(-.16 if S=='L' else .12)*q.h*.6*fl(t,3)*math.sin(t*.21+sg),x.translation.z+(.10+.06*math.sin(t*.3+sg*2))*q.h*.6*fl(t,2))))@R(28*fl(t,2),'X')@x.to_3x3().to_4x4(),0.)
    grab=26; pres0=p0@T(V((0,-.225,.50))); free=lambda t: T(V((-.34+.10*(t-hit)/18,.30,1.02+.55*math.sin(min(1,max(0,(t-hit)/28))*math.pi)-.0*t)))@R(170+11*(t-hit))@R(9*(t-hit),'X'); hc=lambda t,Mc: Mc@chestpos(p,0,-.235,-.02)@R(8*math.sin(t*.5))
    chest=lambda t: (lambda z: z[3]@z[0]['chest'])(p.solve(t)); pw=lambda t: chest(t)@chestpos(p,0,-.225,-.055) if t<hit else (free(t) if t<grab-5 else free(t).lerp(chest(t)@chestpos(p,0,-.235,-.02),A.ease('io',(t-grab+5)/7)) if t<grab+2 else chest(t)@chestpos(p,0,-.235,-.02))
    for S,sg in(('L',1),('R',-1)):
        gp=lambda t,Mc,S=S,sg=sg: Mc@chestpos(p,0,-.225,-.055)@A.grip(p,S,(sg*.137,-.02,.085),(-sg,0,.12),(0,-.9,.25)); g2=lambda t,Mc,S=S,sg=sg: Mc@chestpos(p,0,-.235,-.02)@A.grip(p,S,(sg*.137,-.02,.10),(-sg,0,.1),(0,-.9,.2)); reach=lambda t,Mc,S=S,sg=sg: Mc@p.rest['chest'].inverted()@A.handm((sg*(.20+.05*math.sin(t*.5+sg)),-.30,p.b['chest'].head_local.z+.10),(-sg*.6,-.2,-.6),(sg*.1,-1,.35)); p.hands(S,(-9,gp,1),(hit,reach,6),(grab-3,g2,5)); p.key('fist.'+S,(1,.12),(hit+2,.0),(grab-3,0),(grab+1,.16)); p.key('spread.'+S,(1,.6),(hit+3,1.3),(grab+2,.6))
        c.hands(S,(-9,lambda t,Mc,S=S,sg=sg: Mc@c.rest['chest'].inverted()@A.handm((sg*.26,-.42,1.18),(-sg*.5,-.4,-.7),(0,-1,.2)),1),(hit+1,lambda t,Mc,S=S,sg=sg: Mc@c.rest['chest'].inverted()@A.handm((sg*(.52+.06*math.sin(t*.4+sg*2)),-.26+.12*math.sin(t*.35+sg),1.44+.16*math.sin(t*.31+sg)),(-sg*.2,-.8,-.4),(sg*.7,-.3,.6)),7)); c.key('fist.'+S,(1,.4),(hit+3,.02))
    for q in(c,p): q.fn('spine_bend',lambda t: -16*fl(t,1)+20*math.exp(-((t-hit-1)/2.5)**2)); q.fn('spine_side',lambda t: 14*math.sin(t*.27)*fl(t,1)); q.face(jaw=[(1,.1),(hit,.1),(hit+3,1.,'snap'),(42,.8)],wide=[(1,.3),(hit+2,1.15,'snap')],browUp=[(1,.3),(hit+2,1.,'snap')],stretch=[(hit,0),(hit+3,.8)]); q.wind=lambda t,x: V((-6*fl(t,0),3,2.)); 
    c.key('head_pitch',(1,4),(hit,6),(hit+8,-14)); p.key('head_pitch',(1,-6),(hit+6,-16),(grab,2)); p.gaze=lambda t: free(t)@V((0,0,.1)) if hit+3<t<grab-1 else None; p.key('ears',(1,-6),(hit+4,22,'snap'),(grab+3,-18)); p.key('hip_z',(1,0)); c.bake(); p.bake(); s.present(pw)
    gl=RK.lakeice(bpy.data.materials.new('fx_glass'),depth=(.5,.6,.62),snowy=-1.2,crack=0.); sm,_=mats(); sh=FX.chunks('shard',M.glass('fx_shard',rough=.02),5,8,.1,.12); w0=V((1.22,-.1,1.35)); FX.ballistic('glass',sh,np.array(w0)+np.random.default_rng(1).normal(0,.22,(240,3))*[.1,1,1],np.c_[-np.random.default_rng(2).uniform(2,7.5,240),np.random.default_rng(3).normal(0,1.6,240),np.random.default_rng(4).normal(1.2,1.5,240)],hit+np.random.default_rng(5).uniform(0,4,240),1.8,np.random.default_rng(6).uniform(.008,.034,240),g=-3.2,spin=9); FX.ballistic('snowin',FX.chunks('sn',sm,4,3),np.array(w0)+np.random.default_rng(7).normal(0,.25,(900,3))*[.1,1,1],np.c_[-np.random.default_rng(8).uniform(2,9,900),np.random.default_rng(9).normal(0,2.,900),np.random.default_rng(10).normal(.6,1.6,900)],hit+np.random.default_rng(11).uniform(0,26,900),1.2,np.abs(np.random.default_rng(12).normal(0,.018,900))+.006,g=-3.5)
    coal=FX.chunks('coal',M.P('iron',suffix='coal',rough=.6),4,5); FX.ballistic('coals',coal,np.c_[np.random.default_rng(1).uniform(-.6,.6,70),np.random.default_rng(2).uniform(.5,.9,70),np.random.default_rng(3).uniform(.1,.6,70)],np.c_[np.random.default_rng(4).normal(-1,1.2,70),-np.random.default_rng(5).uniform(.3,2.,70),np.random.default_rng(6).uniform(1,3.4,70)],hit+2,2.,np.random.default_rng(7).uniform(.02,.055,70),g=-3.,spin=5)
    FX.ballistic('embers',part_(spark()),np.tile([0,-.55,.55],(160,1))+np.random.default_rng(1).normal(0,.08,(160,3)),np.c_[np.random.default_rng(2).normal(0,1.2,160),np.random.default_rng(3).uniform(.5,3.,160),np.random.default_rng(4).uniform(0,2.4,160)],hit+np.random.default_rng(5).uniform(0,20,160),1.1,np.random.default_rng(6).uniform(.003,.008,160),g=-1.)
    L.light('AREA','fire',(0,-.55,.75),(0,.5,1.1),34,'#ff7a2a',.45); k=L.light('AREA','key',(-1.0,1.9,2.0),(.1,.2,1.3),26,'#cfd8ff',.6); L.light('AREA','snowlight',(1.5,-.1,1.4),(0,.1,1.2),60,'#dfe8ff',.7)
    s.move([(f,V((.04+.10*A.ease('io',(f-hit)/22),2.72,1.30)),V((.02+.14*A.ease('io',(f-hit)/22),.10,1.10+.10*A.ease('io',(f-hit)/22))),25,-roll(f)*.52,'lin') for f in range(-1,s.n+3)],shake=lambda t: .5+5*math.exp(-max(0,t-hit)/10)*(t>=hit),rate=1.6); s.expo=.35; s.real=True
# ---------------------------------------------------------------- C3 over the edge
def trail(s,P,f0sim,k,c,n,a,b,off=(0,0,0),up=5.,seed=0,size=.16):
    """Snow and rock thrown up where a vehicle ploughs down the slope."""
    rg=np.random.default_rng(seed); t0=rg.uniform(a,b,n); p,v=[],[]
    for t in t0: i=int(min(max(f0sim+t-1,2),len(P[k])-2)); m=P[k][i]; q=m@V((rg.uniform(-1.2,1.2),{'LOCO':rg.uniform(-4.5,3.5),'TENDER':rg.uniform(4.5,7.5),'CARRIAGE_END':rg.uniform(17,24),'CARRIAGE_A':12}[k],rg.uniform(.0,1.))); z=float(CS.ground(np.array([q.x]),np.array([q.y]))[0]); q.z=max(min(q.z,z+.8),ICE); d=(P[k][i+1]@V((0,0,1))-P[k][i-1]@V((0,0,1)))*12; p.append(tuple(q)); v.append(tuple(d*rg.uniform(.35,.95)+V((rg.normal(0,2.4),rg.normal(-1,2.4),rg.uniform(1,up*1.6)))))
    p,v=np.array(p),np.array(v); return FX.ballistic('trail_%s%d'%(k,seed),c,p,v,t0,rg.uniform(.9,2.2,n),FX.pieces(rg,n,size*.25,size*3.4),floor=np.maximum(CS.ground(p[:,0]+v[:,0]*.5,p[:,1]+v[:,1]*.6),ICE)+.05,seed=seed,spin=5)
def dust(s,P,f0sim,a,b,n=7,size=(5,17),dens=.5,ks=('LOCO','CARRIAGE_END','TENDER')):
    rg=np.random.default_rng(7); it=[(1+(i*7)%10,rg.uniform(0,6),1.) for i in range(n)]
    def keys(i): k=ks[i%len(ks)]; t=a+(b-a)*(i+.3)/n; m=P[k][int(min(max(f0sim+t-1,0),len(P[k])-1))]; c=m@V((0,{'LOCO':1,'TENDER':6,'CARRIAGE_END':21}[k],1)); return [(t-1,tuple(c),.4,0),(t+4,tuple(c+V((-.6,2.2,1.2))),size[0],.15),(t+16,tuple(c+V((-1.2,5.,2.4))),size[1]*.75,.4),(t+48,tuple(c+V((-1.6,7.,3.4))),size[1],.8)]
    return FX.rolling(it,keys,dens,name='DU')
def C3(s):
    q=int(CS.sim()['hit']); h,P,fh,at=train(s,q-5); CS.build(s); c=avalanche(s,fh,4.,1.,2); n=s.n; fs=q-5
    for i,(k,a,b,m) in enumerate((('LOCO',fh+6,n,2600),('TENDER',fh+8,n,1100),('CARRIAGE_END',fh+16,n,1800))): trail(s,P,fs,k,c,m,a,b,seed=i)
    burst('sp3',at('LOCO',fh+20,(0,0,.2)),220,fh+10,(5,-6,4),(4,4,3),.03,1.,part_(spark()),4,jitter=2.5,span=40); dust(s,P,fs,fh+8,n-6,9)
    s.move([(f,V((34-.10*f,-66+.16*f,-15.5-.02*f)),(at('LOCO',f,(0,1.5,1.5))*.86+at('CARRIAGE_END',f,(0,20,1.5))*.10+V((6,-7,-7))*.04),46-.02*f,-2,'lin') for f in range(-1,n+3)],shake=lambda t: .6+.7*A.ease('io',(t-fh+2)/4),rate=1.); L.light('AREA','k',(50,-60,6),(10,-12,-8),16000,'#ffb58a',14.)
# ---------------------------------------------------------------- C4 it comes at us
def C4(s):
    q=int(CS.sim()['hit']); fs=q+38; h,P,fh,at=train(s,fs); CS.build(s); sm,_=mats(); c=FX.chunks('snowblock',sm,7,2,.55); n=s.n
    for i,(k,m) in enumerate((('LOCO',3000),('TENDER',1400),('CARRIAGE_END',800))): trail(s,P,fs,k,c,m,-18,n,up=7,seed=20+i,size=.13)
    burst('sp4',at('LOCO',8,(0,-3,.3)),260,-4,(6,-9,6),(5,4,4),.03,1.1,part_(spark()),6,jitter=2.,span=34); dust(s,P,fs,-14,n-4,6,(4,12),.5); e=at('LOCO',n,(0,-4,1.6)); cp=e+V((5.2,-6.8,1.3)); cp.z=max(cp.z,ICE+1.1); C.log('C4 cam',cp)
    s.move([(f,cp+V((0,0,.012*f)),at('LOCO',f,(0,-2.6,1.8)),25,5*math.sin(f*.2),'lin') for f in range(-1,n+3)],shake=lambda t: 1.2+3.2*(t/n)**2,rate=1.5); L.light('AREA','k',cp+V((8,-10,9)),e,1300,'#ffb58a',6.)
# ---------------------------------------------------------------- the ice
def icefield(s,centre,r=15.,th=.42,hits=None,seed=3,n=120):
    """Sheet with a real broken hole: plates in place until tb, then thrown up, tilted and left bobbing on dark water."""
    _,im=mats(); fl=RK.lakeice(bpy.data.materials.new('fjord_ice'),snowy=.62,scale=.9); rg=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,72,endpoint=False); rr=r*(1+.10*np.sin(a*3+1)+.07*np.sin(a*7)+.05*rg.normal(0,1,72)); ring=np.c_[centre[0]+np.cos(a)*rr,centre[1]+np.sin(a)*rr]; out=[ring]+[np.c_[centre[0]+np.cos(a)*q,centre[1]+np.sin(a)*q] for q in(r*1.6,r*3,r*7,r*18,r*60,r*260)]; Vv=np.vstack([np.c_[k,np.full(72,ICE)] for k in out]+[np.c_[ring,np.full(72,ICE-th)]]); F=[(i*72+j,(i+1)*72+j,(i+1)*72+(j+1)%72,i*72+(j+1)%72) for i in range(6) for j in range(72)]+[(j,(j+1)%72,7*72+(j+1)%72,7*72+j) for j in range(72)]; C.mesh('FJ_ice',Vv,F,mat=fl,smooth=60,finish_=False)
    pts=[]; 
    while len(pts)<n:
        q=rg.uniform(-r,r,2)
        if np.hypot(*q)<r*.98 and all(np.hypot(*(q-k))>r*.115*(.6+np.hypot(*q)/r) for k in pts): pts.append(q)
        elif rg.random()<.0006: break
    pts=np.array(pts); 
    def clip(poly,p,nn): # keep the side of the half plane nearer to the cell
        o=[]; 
        for i in range(len(poly)): u,v=poly[i],poly[(i+1)%len(poly)]; du,dv=(u-p)@nn,(v-p)@nn; (o.append(u) if du<=0 else None); (o.append(u+(v-u)*du/(du-dv)) if du*dv<0 else None)
        return np.array(o)
    pl=[]
    for i,c in enumerate(pts):
        poly=(ring-centre[:2])*.995
        for j in np.argsort(np.hypot(*(pts-c).T))[1:14]:
            d=pts[j]-c; poly=clip(poly,(c+pts[j])/2-d/np.linalg.norm(d)*.03,d/np.linalg.norm(d))
            if len(poly)<3: break
        if len(poly)<3: continue
        ce=poly.mean(0); q=poly-ce; m=len(q); o=C.mesh('plate%d'%i,np.vstack([np.c_[q,np.zeros(m)],np.c_[q*.97,np.full(m,-th*rg.uniform(.8,1.2))]]),[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(k,m+k,m+(k+1)%m,(k+1)%m) for k in range(m)],mat=[im],bevel=.05,smooth=35); o.location=(centre[0]+ce[0],centre[1]+ce[1],ICE); pl.append((o,ce,np.sqrt(abs(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))/2)))
    if hits:
        for o,ce,sz in pl:
            tb,hp,hw=min(hits,key=lambda q:q[0]+np.hypot(centre[0]+ce[0]-q[1].x,centre[1]+ce[1]-q[1].y)**1.5*.55); e0=np.array([centre[0]+ce[0]-hp.x,centre[1]+ce[1]-hp.y]); d=np.hypot(*e0); t1=tb+d*.45; dr=e0/max(d,.3); up=max(0,1-d/(r*.8)); vz=rg.uniform(2.,7.)*up*hw+.5; vr=rg.uniform(1.,4.5)*up; w=rg.normal(0,1,3)*(.5+2.2*up); tl=D(rg.uniform(4,26)); ax=V((-dr[1],dr[0],0)); fz=rg.uniform(-.25,.05)
            for f in range(-2,s.n+4):
                t=(f-t1)/24; 
                if t<=0: z,rad,e=0,0,Quaternion()
                else:
                    zb=vz*t-4.9*t*t; tw=2*vz/9.8; st=min(1,max(0,(t-tw)*1.6)); z=zb if t<tw else fz+.35*math.exp(-(t-tw)*1.3)*math.sin((t-tw)*5.); rad=vr*min(t,tw+.5); e=Quaternion(V(tuple(w)).normalized(),min(t,tw)*V(tuple(w)).length*1.1).slerp(Quaternion(ax,tl*math.cos((t-tw)*2.2)*math.exp(-(t-tw)*.35)),st)
                o.rotation_mode='QUATERNION'; o.location=(centre[0]+ce[0]+dr[0]*rad,centre[1]+ce[1]+dr[1]*rad,ICE+z); o.rotation_quaternion=e; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    return pl
def water(s,centre,z,r=18.,tb=None,amp=.35,name='WATER'):
    """Dark sea water with real refraction and rings running out from the impact."""
    n=150; g=np.linspace(-r,r,n); xx,yy=np.meshgrid(g,g,indexing='ij'); o=C.mesh(name,np.c_[xx.ravel()+0,yy.ravel(),0*xx.ravel()],[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)],finish_=False); o.data.shade_smooth(); o.location=(centre[0],centre[1],z); m=bpy.data.materials.new(name); t=RK.begin(m); p=t.pos(); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.004,.018,.028,1),'Roughness':.06,'IOR':1.333}); fo=t.rng(t.m('ADD',t.noise(p,.9,6,.7),t.m('MULTIPLY',t.noise(p,5.,4,.7),.3)),.70,.86,0,.8); mx=t.n('ShaderNodeMixShader',{0:fo,1:b.outputs[0],2:t.n('ShaderNodeBsdfDiffuse',{'Color':(.85,.9,.93,1)}).outputs[0]}); t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':.5,'Distance':.12,'Height':t.noise(p,2.4,5,.6)}).outputs[0]); t.L.new(mx.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); o.data.materials.append(m)
    if tb is not None: w=o.modifiers.new('w','WAVE'); w.time_offset=tb; w.height=amp*2.2; w.width=2.4; w.narrowness=.8; w.speed=.32; w.lifetime=0; w.falloff_radius=r*1.1; w.damping_time=60
    w=o.modifiers.new('o','WAVE'); w.use_y=False; w.height=amp*.35; w.width=3.; w.speed=.10; w.time_offset=-200; return o
# ---------------------------------------------------------------- C5 through the ice
def C5(s):
    """Tender first, then the engine: both go through the sheet in front of a camera standing at the edge of the break."""
    sim=CS.sim(); hit,P=CS.poses(sim); wl,wt=P['LOCO_wet'],P['TENDER_wet']; ta=10; fs=wt-ta+1; tb=wl-fs+1; h,P,fh,at=train(s,fs); CS.build(s); pt=P['TENDER'][wt]@V((0,6,1.)); pl=P['LOCO'][wl]@V((0,-1.5,1.)); C.log('impacts',ta,pt,tb,pl); mid=pt.lerp(pl,.6); cen=(mid.x+1.,min(mid.y-3.,-37.)); icefield(s,cen,15.5,hits=[(ta-1,pt,.8),(tb-1,pl,1.2)]); water(s,cen,ICE-.26,18,ta+3,amp=.10)
    sm,im=mats(); ch=FX.chunks('icechunk',im,8,4,.10,.55,.40); wm=dropmat(); dr=part_(wm); rg=np.random.default_rng(5)
    for w,(q,tt,pw) in enumerate(((pt,ta,.7),(pl,tb,1.15))):
        N=int(9000*pw); an=rg.uniform(0,6.28,N); el=rg.beta(3,1.6,N)*1.45; sp=rg.gamma(4.,3.2,N)*pw**.5; v=np.c_[np.cos(an)*np.cos(el)*sp*.9+2.,np.sin(an)*np.cos(el)*sp*.9-3.5,np.sin(el)*sp*1.25]; FX.ballistic('crown%d'%w,dr,np.c_[q.x+np.cos(an)*rg.uniform(.5,3.6,N),q.y+np.sin(an)*rg.uniform(.5,3.,N),np.full(N,ICE)],v,tt+rg.gamma(1.6,3.,N),rg.uniform(.9,2.4,N),FX.pieces(rg,N,.012,.15,1.6),floor=ICE-.5,drag=.35,spin=0,seed=w); FX.ballistic('icefly%d'%w,ch,np.c_[q.x+rg.normal(0,2.5,700),q.y+rg.normal(0,2.5,700),np.full(700,ICE+.1)],np.c_[rg.normal(2,4,700),rg.normal(-3,4,700),rg.uniform(3,13,700)*pw],tt+rg.uniform(0,3,700),2.6,FX.pieces(rg,700,.05,.75,1.5),floor=ICE-.1,spin=6,seed=9+w)
        FX.rolling([(3,.5,1.5),(8,2.6,1.7),(5,4.,1.4),(1,1.2,1.6)],lambda i,tt=tt,q=q,pw=pw:[(tt-1,(q.x+(i-1.5)*1.6,q.y+1.5,ICE-.6),.6,0),(tt+4,(q.x+(i-1.5)*2.,q.y+2.,ICE+3.*pw),7*pw,.1),(tt+12,(q.x+(i-1.5)*2.8-.6,q.y+3.,ICE+7.2*pw),15*pw,.3),(tt+38,(q.x+(i-1.5)*4.-1.6,q.y+4.,ICE+5.6*pw),21*pw,.6)],.75,name='SPR%d'%w)
    trail(s,P,fs,'LOCO',FX.chunks('snowblock',sm,5,2,.55),1500,-10,tb,seed=31); dust(s,P,fs,-8,tb-4,4,(4,10),.4); cx=V((pl.x+13.5,pl.y-13.5,ICE+1.35)); L.light('AREA','k',(cen[0]+34,cen[1]-26,9),(pl.x,pl.y,ICE+2),13000,'#ffc9a4',12.); hb=lambda t,k,a: a*math.exp(-max(0,t-k-2)/9)*A.ease('io',(t-k+1)/3)
    s.move([(f,cx+V((-.03*f,.012*f,.006*f)),(at('LOCO',f,(0,-1,2))*.5+pl*.5) if f<tb else (at('LOCO',tb,(0,-1,2))*.5+pl*.5).lerp(pl+V((-1,1,2.6)),A.ease('io',(f-tb)/20)),28,0,'lin') for f in range(-1,s.n+3)],shake=lambda t: .5+hb(t,ta,1.7)+hb(t,tb,3.4),rate=1.3)
def dropmat():
    m=bpy.data.materials.new('fx_drop'); t=RK.begin(m); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.95,.985,1.,1),'Roughness':.02,'IOR':1.33,'Transmission Weight':.88}); t.L.new(b.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); return m
# ---------------------------------------------------------------- under the ice
def bubm(): return bpy.data.materials.get('DEEP_bubble') or dropmat()
def plume(s,name,path,a,b,n,size=.05,seed=0,spread=1.2,rise=1.6,life=2.6,jet=(0,0,0)):
    """Air torn off a moving body: bubbles leave along its path, brake at once and climb."""
    rg=np.random.default_rng(seed); t0=rg.uniform(a,b,n); p=np.array([tuple(path(t)) for t in t0])+rg.normal(0,spread,(n,3)); v=np.array([tuple((path(t+.5)-path(t-.5))*24*.55) for t in t0])+rg.normal(0,1.5,(n,3))+np.array(jet); return FX.ballistic(name,part_(bubm()),p,v,t0,rg.uniform(.5,1.2,n)*life,FX.pieces(rg,n,size*.16,size*1.9,1.7),g=rise*2.4,drag=2.4,spin=0,grow=.5,seed=seed)
def foam(name,keyf,n,dens=.5,col=('#8fe0ee',.10)): return FX.rolling([(1+(i*3)%10,i*1.7,1.1) for i in range(n)],keyf,dens,col='#eafcff',glow=col,name=name)
def C6(s):
    """Seen from below: the ice bursts, the engine comes down through its own light and air."""
    h=RW.under('open',haze=.030,col='#11506a',whale=False,fish=False) ; hl=LO.load(parts=('LOCO','TENDER')); hl['train'].matrix_world=Matrix(); hit=7
    ce=bpy.data.objects['DEEP_ceiling']; ce.data=ce.data.copy(); vv=C.co(ce.data); ww=np.array([ce.matrix_world@V(q) for q in vv]); k_=1-C.smoothstep(17,27,np.hypot(ww[:,0]-9,ww[:,1]-5)); z_=ww[:,2]; dz=(np.where(z_<-1.3,-1.3+(z_+1.3)*.20,z_)-z_)*k_; vv[:,2]+=dz/ce.matrix_world.to_scale().z; C.set_co(ce.data,vv); C.log('keels eased',int((dz>.3).sum())); 
    op=bpy.data.objects.get('DEEP_opening'); 
    pz=lambda t: V((np.interp(t,[-9,60],[3.6,11.6])+0.,7.2-.014*t, 3.2-10.*A.ease('out',max(0,(t-hit+6))/72)*1.55 if t>hit-6 else 3.2+(hit-6-t)*.42)); pit=lambda t: 62-20*A.ease('io',(t-14)/48); rol=lambda t: -28+34*A.ease('io',(t-6)/50)
    MM=lambda t: T(pz(t))@R(90)@R(pit(t),'X')@R(rol(t),'Y')@T(V((0,.4,-1.9))); tr=lambda t: MM(t-2.2)@T(V((0,3.6,.9)))@R(-9*math.sin(t*.09)-6,'X')@R(7*math.sin(t*.07),'Z')@T(V((0,-3.6,-.9)))
    for k,F in(('LOCO',MM),('TENDER',tr)):
        r=hl['roots'][k]; r.rotation_mode='QUATERNION'; pv=None
        for f in range(-6,s.n+5): m=F(f)@T(V((0,LO.GAP[k],0))); q=m.to_quaternion(); q=-q if pv is not None and q.dot(pv)<0 else q; pv=q.copy(); r.location=m.translation; r.rotation_quaternion=q; [r.keyframe_insert(z,frame=f) for z in('location','rotation_quaternion')]
    for f in(-6,s.n+4): hl['train']['dist']=f*.10; hl['train'].keyframe_insert('["dist"]',frame=f)
    c=lambda y,z: (lambda t: MM(t)@V((0,y,z))); plume(s,'b1',c(-3.2,3.4),hit-2,s.n,5200,.055,1,.55); plume(s,'b2',c(1.,2.),hit-2,s.n,7000,.045,2,1.1); plume(s,'b3',lambda t: tr(t)@V((0,6.6,1.4)),hit,s.n,5200,.05,3,.9)
    rg=np.random.default_rng(4); n=6000; e=pz(hit); FX.ballistic('slam',part_(bubm()),np.c_[e.x+rg.normal(0,2.,n),e.y+rg.normal(0,2.,n),np.full(n,-.7)],np.c_[rg.normal(0,5,n),rg.normal(0,5,n),-rg.gamma(3.,3.2,n)],hit+rg.uniform(-1,7,n),rg.uniform(1.2,3.,n),FX.pieces(rg,n,.010,.13,1.7),g=4.,drag=2.6,spin=0,grow=.4)
    foam('FO',lambda i:[(hit-2+i*2,(e.x-2+i*1.3,e.y,-.6),.6,0),(hit+5+i*2,(e.x-2.5+i*1.5,e.y,-2.2-.3*i),4.5+i*.3,.2),(hit+20+i*2,(e.x-3+i*1.9,e.y+.6,-2.4-.5*i),8.,.5),(hit+66,(e.x-3.4+i*2.2,e.y+1,-1.7),10.5,.9)],4,.42)
    im=iceblock(bpy.data.materials.new('fx_ice2')); ch=FX.chunks('icesink',im,8,4,.10,.55,.40); n=260; FX.ballistic('sink',ch,np.c_[e.x+rg.normal(0,3.2,n),e.y+rg.normal(0,3.2,n),np.full(n,-.6)],np.c_[rg.normal(0,3,n),rg.normal(0,3,n),-rg.gamma(3.,1.6,n)],hit+rg.uniform(-2,6,n),4.,FX.pieces(rg,n,.06,.8,1.3),g=1.1,drag=1.3,spin=1.6)
    # broken plates still floating overhead, dark against the open sky
    for i in range(26): a=rg.uniform(0,6.28); d=3.2+8*rg.uniform(0,1)**.7; k=7; an=np.sort(rg.uniform(0,6.28,k)); r_=rg.uniform(.7,2.1); vs=[(math.cos(q)*r_,math.sin(q)*r_,zz) for zz in(-.2,.2) for q in an]; o=C.mesh('fl%d'%i,vs,[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)],mat=im,bevel=.04,smooth=35); o.location=(e.x+math.cos(a)*d,e.y+math.sin(a)*d,-1.05); [(setattr(o,'rotation_euler',(D(9*math.sin(f*.11+i)*math.exp(-f/90)*2),D(8*math.cos(f*.09+i*2)*2*math.exp(-f/90)),i)),setattr(o,'location',(e.x+math.cos(a)*(d+.02*f),e.y+math.sin(a)*(d+.02*f),-1.05+.22*math.sin(f*.12+i*3))),o.keyframe_insert('rotation_euler',frame=f),o.keyframe_insert('location',frame=f)) for f in range(0,s.n+6,4)]
    sp=L.light('SPOT','hole',(e.x-1,e.y+1.5,9),(e.x+3,e.y-1,-14),26000,'#d8f4ff',2.); sp.data.spot_size=D(62); sp.data.spot_blend=.7; L.light('AREA','fillc',(19,-10,-8),(9,6,-6),3600,'#7fd0dc',6.); fk=L.light('AREA','keyc',(3.4,-6.,5.),(0,-1,1.8),700,'#d8f4ff',3.); fk.parent=hl['roots']['LOCO']; wl=L.light('POINT','lamp',(0,0,0),power=900,col='#ffcf8a',size=.4); wl.parent=hl['roots']['LOCO']; wl.location=(0,-6.4,2.2)
    s.move([(f,V((17.4-.035*f,-6.6+.02*f,-11.4+.012*f)),pz(f+2)*.62+V((9.5,6.5,-3.6))*.38+V((0,0,-.4)),25,-4,'lin') for f in range(-1,s.n+3)],shake=lambda t: .5+2.*math.exp(-max(0,t-hit-1)/10)*A.ease('io',(t-hit+2)/3),rate=.9); s.expo=.55; s.real=True
# ---------------------------------------------------------------- C8 plate by plate
def C8(s):
    from film import morph as MO
    b=SB.load(ice=False); r=b['root']; h=RW.under('open',haze=.026,col='#125069',whale=False,fish=False); DP.set_time(4.); wv=MO.wave(13.,58.); Rf=MO.hull(b['objs'],wv,dur=21.); hl=LO.load(parts=('LOCO','TENDER')); hl['train'].matrix_world=Matrix(); bpy.context.view_layer.update(); MO.engine(hl,r,V((0,-1.6,-2.1)),wv,Rf)
    for q,o in b['objs'].items():
        if q in('SUB_PLANE_L','SUB_PLANE_R'): MO.pose(o,[(-4,.001),(54,.001),(62,1.12),(66,.97),(70,1.)])
        if q in('SUB_PROP','SUB_RUDDER'): MO.pose(o,[(-4,.001),(66,.001),(75,1.1),(79,.98),(83,1.)])
        if q=='SUB_SCOPE': MO.pose(o,[(-4,.001),(66,.001),(82,1.04),(86,1.)])
        if q in('SUB_HATCH',): MO.pose(o,[(-4,.001),(55,.001),(63,1.05),(68,1.)])
    X=lambda t: V((-4.6+.030*t+14.*(max(0,t-80)/40)**2.2,6.,-9.0-1.8*A.ease('io',(t+6)/80)+.35*A.ease('io',(t-84)/36))); pit=lambda t: 17*(1-A.ease('io',(t-20)/58))-3*A.ease('io',(t-84)/20); rol=lambda t: 15*(1-A.ease('io',(t-14)/54))*math.cos(t*.045)+1.2*math.exp(-max(0,t-66)/8)*math.sin(t*1.3)*(t>66); r.rotation_mode='XYZ'
    for f in range(-3,s.n+4): r.location=X(f); r.rotation_euler=(R(90)@R(pit(f),'X')@R(rol(f),'Y')).to_euler('XYZ'); r.keyframe_insert('location',frame=f); r.keyframe_insert('rotation_euler',frame=f)
    SB.key(r,'prop',[(74,0.),(90,.8),(s.n+4,5.2)],'LINEAR'); SB.key(r,'lights',[(1,0.),(68,0.),(70,.8),(72,.15),(75,1.),(77,.6),(80,1.)],'LINEAR'); SB.key(r,'beam',[(1,0.),(82,0.),(84,.8),(85,.2),(88,1.)],'LINEAR'); ls=DP.sub_lights(r); SB.key(r,'beam',[(1,0.),(82,0.),(84,.8),(85,.2),(88,1.)],'LINEAR')
    # air squeezed from every seam as the plates lock
    M_=lambda t: T(X(t))@R(90)@R(pit(t),'X')@R(rol(t),'Y'); rg=np.random.default_rng(8); n=9000; y=rg.uniform(-6.8,6.2,n); an=rg.uniform(0,6.28,n); t0=wv(y)+17+rg.normal(0,2.2,n); rr=Rf(y)*1.02; P0,V0=[],[]
    for i in range(n): m=M_(t0[i]); d=V((math.sin(an[i]),0,math.cos(an[i]))); P0.append(tuple(m@(d*rr[i]+V((0,y[i],0))))); V0.append(tuple(m.to_3x3()@d*rg.uniform(.6,3.2)))
    FX.ballistic('seams',part_(bubm()),np.array(P0),np.array(V0)+rg.normal(0,.5,(n,3)),t0,rg.uniform(1.,2.6,n),FX.pieces(rg,n,.008,.085,1.7),g=4.2,drag=2.4,spin=0,grow=.5); plume(s,'trail',lambda t: M_(t)@V((0,1.5,1.6)),-30,46,5200,.05,3,1.2); plume(s,'fun',lambda t: M_(t)@V((0,-4.3,2.)),-30,30,2600,.05,5,.25); plume(s,'wash',lambda t: M_(t)@V((0,7.2,0)),78,s.n,3000,.04,6,.5,jet=(-5,0,0))
    N=700; FX.ballistic('glint',part_(spark()),np.array(P0[:N]),np.array(V0[:N])*1.6,t0[:N]-1.,rg.uniform(.15,.4,N),rg.uniform(.006,.016,N),g=0,drag=4.)
    fl=L.light('POINT','furnace',(0,-.4,.2),power=1500,col='#ff9a45',size=.7); fl.parent=r
    for f in range(1,s.n+2,2): fl.data.energy=float(np.interp(f,[1,16,60,78],[500,2600,1500,0]))*(1+.35*math.sin(f*1.9)); fl.data.keyframe_insert('energy',frame=f); fl.location=(0,float(np.interp(f,[1,16,66],[-3,-6.4,5])),.1); fl.keyframe_insert('location',frame=f)
    cp=A.Ch(); cp.k=[(1,np.array((6.4,-5.2,-1.9)),'io'),(40,np.array((3.2,-10.6,-1.6)),'spline'),(80,np.array((-1.5,-14.8,-1.5)),'spline'),(120,np.array((1.5,-17.5,-2.6)),'spline')]; 
    s.move([(1,X(1)+V((9.4,-7.6,-2.4)),X(1)+V((3.6,0,-.2)),26,-3),(34,X(34)+V((6.8,-11.2,-2.)),X(34)+V((1.6,0,.1)),26,-2,'spline'),(74,X(74)+V((-1.5,-14.6,-1.2)),X(74)+V((-.2,0,.2)),27,0,'spline'),(120,X(74)+V((2.6,-17.6,-2.9)),X(120)*.62+X(74)*.38+V((0,0,.3)),28,0,'spline')],shake=lambda t: .4+.7*math.exp(-abs(t-66)/5),rate=.6); s.expo=.45; s.real=True
# ---------------------------------------------------------------- C7 the cab floods, the big lever
def lever(at,l=1.12):
    """A floor lever with a quadrant, a latch rod and a worn wooden grip. Object angle: rotation_euler.y."""
    from chars.parts import ball
    br=M.P('brass',suffix='lv'); st=M.P('steel',suffix='lv'); wd=M.P('wood_dark',suffix='lv'); e=bpy.data.objects.new('LEVER',None); C.link(e); e.location=at
    def cyl(n,r0,r1,z0,z1,m,x=0,y=0,k=20): a=np.linspace(0,2*np.pi,k,endpoint=False); v=[(x+math.cos(q)*r,y+math.sin(q)*r,z) for r,z in((r0,z0),(r1,z1)) for q in a]; o=C.mesh(n,v,[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))],mat=m,smooth=40,bevel=.004); o.parent=e; return o
    cyl('lv_rod',.021,.016,-.02,l-.18,br); cyl('lv_grip',.024,.027,l-.18,l,wd); cyl('lv_col',.034,.034,l-.215,l-.175,br); cyl('lv_latch',.006,.006,.18,l-.24,st,.040); cyl('lv_boss',.05,.05,-.05,.07,st)
    v,f,_=ball((0,0,l+.022),.036,20,12); o=C.mesh('lv_ball',v,f,mat=br,smooth=180); o.parent=e
    a=np.linspace(D(35),D(145),26); q=C.mesh('lv_quad',[(math.cos(t)*r,y,math.sin(t)*r) for y in(-.052,-.034) for r in(.30,.37) for t in a],[(i,i+1,27+i,26+i) for i in range(25)]+[(78+i,79+i,53+i,52+i) for i in range(25)]+[(26+i,27+i,79+i,78+i) for i in range(25)]+[(52+i,53+i,1+i,i) for i in range(25)],mat=br,smooth=30); q.location=at; b=C.mesh('lv_base',[(a_*.13,b_*.09,c_) for a_ in(-1,1) for b_ in(-1,1) for c_ in(-.06,.03)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat=M.P('iron',suffix='lv'),bevel=.012); b.location=at; return e
def jets(s,wl):
    """Water under pressure: bundles of ragged strands that shoot through the windows and arch into the flood, torn into sheets and foam as they fly."""
    bpy.context.scene.cycles.transparent_max_bounces=96; bpy.context.scene.cycles.max_bounces=12; bpy.context.scene.cycles.transmission_bounces=10
    m=bpy.data.materials.new('fx_jet'); t=RK.begin(m); at=lambda k: t.n('ShaderNodeAttribute',attribute_name=k).outputs[2]; L_,sd=at('jl'),at('js'); tm=t.n('ShaderNodeValue'); d=tm.outputs[0].driver_add('default_value').driver; d.expression='frame/24'; ph=t.m('SUBTRACT',L_,t.m('MULTIPLY',tm.outputs[0],4.4)); vc=t.n('ShaderNodeCombineXYZ',{0:t.m('MULTIPLY',ph,3.2),1:t.m('MULTIPLY',sd,31.),2:at('ja')}).outputs[0]; n1=t.noise(vc,1.6,5,.68); op=t.rng(t.m('SUBTRACT',n1,t.m('MULTIPLY',t.m('MULTIPLY',L_,L_),.27)),.27,.47)
    b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.93,.98,1.,1),'Roughness':.04,'IOR':1.333,'Transmission Weight':.80}); t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':.9,'Distance':.012,'Height':n1}).outputs[0]); fm=t.n('ShaderNodeBsdfDiffuse',{'Color':(.88,.95,.97,1)}); bd=t.n('ShaderNodeMixShader',{0:t.rng(t.m('ADD',n1,t.m('MULTIPLY',L_,.10)),.50,.86,0,.75),1:b.outputs[0],2:fm.outputs[0]}); t.L.new(t.n('ShaderNodeMixShader',{0:op,1:t.n('ShaderNodeBsdfTransparent').outputs[0],2:bd.outputs[0]}).outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); rg=np.random.default_rng(12); A_,F_,jl,js,ja=[],[],[],[],[]; K,Q=26,7
    for o,dv,n in (((1.24,-.10,1.35),(-4.6,.6,.5),54),((-1.24,-.10,1.30),(4.2,.9,.4),50),((.35,-.45,2.07),(-.2,1.6,-1.),16)):
        for i in range(n):
            u=rg.normal(0,1,3); p0=np.array(o)+u*[.01,.12,.15]*(1. if abs(o[0])>1 else .35); v=np.array(dv)*rg.uniform(.72,1.12)+rg.normal(0,.28,3); T_=np.linspace(0,min(.50,1.25/np.linalg.norm(v)),K); P=p0+v*T_[:,None]+np.c_[0*T_,0*T_,-4.9*T_**2]; P+=np.cumsum(rg.normal(0,.0035,(K,3)),0); dl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; r0=rg.uniform(.010,.034); d_=v/np.linalg.norm(v); a1=np.cross(d_,[0,0,1.]); a1/=np.linalg.norm(a1)+1e-9; a2=np.cross(d_,a1); b0=len(A_)
            for k in range(K):
                rr=r0*(1+1.3*T_[k]/.62)*(1+.35*math.sin(k*.9+i*2.1)); sq=rg.uniform(.45,1.)
                for h in range(Q): c=2*math.pi*h/Q; A_.append(P[k]+a1*math.cos(c)*rr*1.4+a2*math.sin(c)*rr*sq); jl.append(dl[k]); js.append(i/n+o[0]); ja.append(math.sin(c))
            F_+=[(b0+k*Q+h,b0+k*Q+(h+1)%Q,b0+(k+1)*Q+(h+1)%Q,b0+(k+1)*Q+h) for k in range(K-1) for h in range(Q)]
    ob=C.mesh('JETS',np.array(A_),F_,mat=m,finish_=False); ob.data.shade_smooth(); C.attr(ob.data,'jl',np.array(jl)); C.attr(ob.data,'js',np.array(js)); C.attr(ob.data,'ja',np.array(ja)); return ob
def C7(s):
    s.shutter=.20
    h=cabset(s,40,hide=('CAB_REAR',),lan=True); L.world('#3f9fb4','#2d8597','#1f6a7c',.9); thr=24; lk=thr+7; wl=lambda t: .22+.52*A.ease('io',t/46)+.012*math.sin(t*.7); roll=lambda t: -17*(1-A.ease('io',(t-lk)/12))+2.2*math.sin(t*.23)+2.6*math.exp(-max(0,t-lk)/5)*math.sin((t-lk)*1.4)*(t>lk)
    c=s.who('CONDUCTOR',3); p=s.who('PIP',1); P0=V((.16,.24,.06)); e=lever(P0); La=1.02; ang=lambda t: 20-5*math.sin(t*.6)*A.ease('io',(t-8)/6)*(t<thr)-41*A.ease('in',(t-thr)/7) if t<lk else -21+5*math.exp(-(t-lk)/3)*math.cos((t-lk)*1.6); tip=lambda t: P0+R(ang(t),'Y').to_3x3()@V((0,0,La))
    for f in range(-2,s.n+4): e.rotation_euler=(0,D(ang(f)),0); e.keyframe_insert('rotation_euler',frame=f)
    pull=lambda t: A.ease('io',(t-thr+4)/5)-.0; c0=T(V((.84,.14,0)))@R(-122); c.obj=lambda t: T(V((-.26*A.ease('in',(t-thr)/7),.02*A.ease('in',(t-thr)/7),.0)))@c0@R(5*math.sin(t*.27),'Y'); p0=T(V((-.86,.52,.44)))@R(152); p.obj=lambda t: T(V((.02*math.sin(t*.31),.02*math.sin(t*.24+1),.008*math.sin(t*.4))))@p0@R(6*math.sin(t*.21),'Y')
    for S,sg in(('L',1),('R',-1)): c.hands(S,(-9,lambda t,Mc,S=S,sg=sg: c.obj(t).inverted()@(T(tip(t))@R(ang(t),'Y')@A.handm(V((0,.035*(1 if S=='L' else 1),-.02-.11*(S=='R'))),(-.9,-.25,.0),(-.2,.3,1.))),1)); c.key('fist.'+S,(1,.92))
    c.fn('spine_bend',lambda t: 20-10*A.ease('io',(t-thr+8)/6)+26*A.ease('in',(t-thr)/7)-14*A.ease('io',(t-lk-4)/9)); c.fn('spine_side',lambda t: 8*math.sin(t*.2)-14*A.ease('in',(t-thr)/7)*(1-A.ease('io',(t-lk-6)/9))); c.fn('spine_twist',lambda t: -10+22*A.ease('in',(t-thr)/7)); c.fn('hip_z',lambda t: -.05-.05*A.ease('in',(t-thr)/7)); c.gaze=lambda t: tip(t)+V((0,0,.05)) if t<lk+6 else p.obj(t)@V((0,-.1,.9))
    c.face(jaw=[(1,.35),(thr-6,.25),(thr,.05),(thr+3,.9,'snap'),(lk+6,.7),(s.n,.35)],teeth=[(1,0)],browIn=[(1,.6),(thr,1.),(lk+4,.2)],browUp=[(1,.2),(lk,.2),(lk+6,1.)],squint=[(1,.4),(thr,1.),(lk+4,.0)],wide=[(1,.3),(thr,0),(lk+7,1.)],smile=[(1,0),(lk+6,.1),(lk+13,.8)])
    hd_=lambda t,Mc: Mc@chestpos(p,0,-.232,-.035+.012*math.sin(t*.5))@R(5*math.sin(t*.26),'Y')@R(6+4*math.sin(t*.33),'X'); pm=carry(p,hd_)
    p.fn('shrug',lambda t: 9+3*math.sin(t*1.7))
    p.key('head_pitch',(1,-8),(lk,-14),(s.n,-10)); p.gaze=lambda t: tip(t) if t<lk+3 else c.obj(t)@V((0,-.1,1.5)); p.face(jaw=[(1,.5),(thr-4,.3),(lk,.8,'snap'),(lk+12,.35)],wide=[(1,.7),(lk,1.1,'snap'),(s.n,.6)],browUp=[(1,.6),(lk,1.),(s.n,.7)],browIn=[(1,.8),(lk+6,.3)],stretch=[(1,.4),(lk+4,.1)],smile=[(lk+4,0),(s.n,.6)]); p.key('ears',(1,-18),(lk,16,'snap'),(s.n,6)); c.bake(); p.bake(); s.present(pm)
    # water: a heaving surface that climbs, jets through both windows and the broken door
    n=110; g=np.linspace(-1.2,1.2,n); xx,yy=np.meshgrid(g,np.linspace(-.72,2.75,n),indexing='ij'); w=C.mesh('FLOOD',np.c_[xx.ravel(),yy.ravel(),0*xx.ravel()],[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(n-1) for j in range(n-1)],finish_=False); w.data.shade_smooth(); m=bpy.data.materials.new('fx_flood'); t=RK.begin(m); q=t.pos(); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.36,.78,.84,1),'Roughness':.015,'IOR':1.333,'Transmission Weight':.97}); fo=t.rng(t.m('ADD',t.noise(q,5.,6,.72),t.m('MULTIPLY',t.noise(q,24.,3,.6),.25)),.74,.92,0,.7); mx=t.n('ShaderNodeMixShader',{0:fo,1:b.outputs[0],2:t.n('ShaderNodeBsdfDiffuse',{'Color':(.86,.94,.95,1)}).outputs[0]}); t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':.45,'Distance':.05,'Height':t.noise(q,4.5,3,.5)}).outputs[0]); t.L.new(mx.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); w.data.materials.append(m)
    for i,(wd,hh,sp,xd,yd) in enumerate(((.55,.085,.045,1,1),(.32,.05,-.034,1,0),(.8,.07,.03,0,1))): k=w.modifiers.new('w%d'%i,'WAVE'); k.width=wd; k.height=hh; k.speed=sp; k.use_x,k.use_y=bool(xd),bool(yd); k.time_offset=-300; k.narrowness=1.6/wd; k.start_position_object=None
    for f in range(-2,s.n+4): w.location=(0,0,wl(f)); w.rotation_euler=(0,D(-roll(f)*.55),0); [w.keyframe_insert(z,frame=f) for z in('location','rotation_euler')]; 
    w['fxdeform']=1; dr=part_(dropmat()); rg=np.random.default_rng(3); jets(s,wl)
    for i,(o,d,N) in enumerate((((1.22,-.10,1.35),(-4.6,.6,.5),17000),((-1.22,-.10,1.30),(4.2,.9,.4),15000),((.35,-.45,2.05),(-.2,1.6,-1.),6000))): t0=rg.uniform(-26,s.n,N); r_=rg.normal(0,1,(N,3)); FX.ballistic('jet%d'%i,dr,np.array(o)+r_*[.02,.13,.16],np.array(d)*rg.uniform(.55,1.15,(N,1))+rg.normal(0,.42,(N,3)),t0,rg.uniform(.45,.95,N),FX.pieces(rg,N,.0022,.0125,1.7),floor=np.array([wl(q_+12) for q_ in t0]),spin=0,seed=i)
    N=6000; t0=np.r_[rg.uniform(0,s.n,N//2),lk+rg.gamma(1.5,2.,N//2)]; FX.ballistic('spl',dr,np.c_[rg.uniform(-1.1,1.1,N),rg.uniform(-.4,1.2,N),[wl(q_) for q_ in t0]],np.c_[rg.normal(0,.9,N),rg.normal(0,.9,N),rg.gamma(3.,.75,N)],t0,rg.uniform(.3,.8,N),FX.pieces(rg,N,.0016,.009,1.7),spin=0); N=900; sd=rg.choice([-1,1],N); FX.ballistic('outside',dr,np.c_[sd*rg.uniform(1.5,3.4,N),rg.uniform(-2.5,1.2,N),rg.uniform(-.6,1.6,N)],np.c_[rg.normal(0,.15,N),rg.normal(0,.15,N),rg.uniform(.5,1.3,N)],rg.uniform(-40,s.n,N),2.2,FX.pieces(rg,N,.004,.03,1.6),g=.3,spin=0)
    L.light('AREA','fire',(0,-.55,.75),(0,.5,1.1),20,'#ff7a2a',.45); g_=L.light('AREA','goldlamp',(0,.1,2.25),(0,.4,1.),6,'#ffc36a',.7); [(setattr(g_.data,'energy',v),g_.data.keyframe_insert('energy',frame=f)) for f,v in((1,8),(lk-1,6),(lk+1,120),(lk+4,40),(lk+7,95),(s.n,85))]; L.light('AREA','seaR',(1.5,-.1,1.4),(0,.2,1.2),70,'#9fe6f0',.7); L.light('AREA','seaL',(-1.5,-.1,1.4),(0,.2,1.2),60,'#8fdcea',.7); L.light('AREA','key',(-.7,2.0,2.05),(.1,.2,1.2),26,'#d8f2f6',.7)
    s.move([(f,V((.02,2.62,1.46)),V((.00,.12,1.08)),25,-roll(f),'lin') for f in range(-1,s.n+3)],shake=lambda t: 1.1+3.6*math.exp(-abs(t-lk-1)/5),rate=1.2); s.expo=.35; s.real=True
# ---------------------------------------------------------------- C9 below: safe hands
def C9(s):
    from film.act3 import subint, breath
    b=subint(s,()); ho=25; Yc=.80; q0,p0=V((.50,Yc,0)),V((-.42,Yc,0)); p=s.who('PIP'); q=s.who('SAILOR_A',4); p.obj=A.pathobj([(1,tuple(p0+V((-.12,0,0))),90),(ho-12,tuple(p0+V((-.10,0,0))),90),(ho-3,tuple(p0),90),(s.n,tuple(p0+V((-.02,0,0))),90)]); q.obj=lambda t: T(q0)@R(-90)
    pm=pkeys((1,(-.31,Yc,.46),90,4),(ho-13,(-.29,Yc,.47),90,4),(ho-2,(-.075,Yc,.57),90,-4),(ho+4,(-.06,Yc,.58),90,-3),(ho+14,(.10,Yc,.74),90,3),(s.n,(.135,Yc,.90),90,2))
    for S,sg in(('L',1),('R',-1)):
        gp=p.onworld(S,pm,(sg*.137,-.02,.10),(-sg,0,.1),(0,-.95,.2)); p.hands(S,(-9,gp,1),(ho+6,lambda t,Mc,S=S,sg=sg: Mc@p.rest['chest'].inverted()@A.handm((sg*.10,-.25,p.b['chest'].head_local.z-.03),(-sg*.6,.2,-.5),(-sg*.4,-.5,.7)),9)); gq=q.onworld(S,pm,(-sg*.140,.03,.045),(sg,0,.35),(0,.95,.1)); q.hands(S,(-9,lambda t,Mc,S=S,sg=sg: Mc@q.rest['chest'].inverted()@A.handm((sg*.24,-.40,q.b['chest'].head_local.z-.10+.02*math.sin(t*.2)),(-sg*.6,.1,.75),(sg*.1,-1,.1)),1),(ho-9,gq,10)); p.key('fist.'+S,(1,.12),(ho+5,.12),(ho+10,.35)); q.key('fist.'+S,(1,.05),(ho-3,.05),(ho,.2)); p.key('spread.'+S,(1,.6)); q.key('spread.'+S,(1,.7))
    p.key('spine_bend',(1,8),(ho-12,4),(ho-2,16),(ho+6,18),(ho+18,2),(s.n,4)); p.key('head_pitch',(1,6),(ho-13,-16),(ho,-6),(ho+8,-8),(ho+18,-20),(s.n,-18)); q.key('spine_bend',(1,22),(ho-8,30),(ho,40),(ho+14,18),(s.n,12)); q.key('head_pitch',(1,8),(ho,4),(ho+16,10),(s.n,14)); q.key('hip_z',(1,-.07),(ho,-.15),(ho+15,-.04),(s.n,-.02)); p.fn('shrug',lambda t: 6+3*math.sin(t*2.2)); p.fn('spine_side',lambda t: 1.6*math.sin(t*1.9)); Hq=lambda t: q.obj(t)@V((0,-.30,1.25)); Hp=lambda t: p.obj(t)@V((0,-.12,.86)); p.gaze=lambda t: pm(t)@V((0,0,.1)) if ho-6<t<ho+8 else Hq(t); q.gaze=lambda t: Hp(t) if t<ho-7 or ho+20<t else pm(t)@V((0,0,.1))
    p.face(browIn=[(1,.6),(ho-4,.8),(ho+10,.8),(ho+20,.3)],browUp=[(1,.5),(ho,.6),(s.n,.6)],smile=[(1,.0),(ho+10,.1),(ho+22,.65)],jaw=[(1,.25),(8,.08),(14,.22),(20,.05)],wide=[(1,.5),(ho+20,.3)]); p.key('ears',(1,-20),(ho+8,-14),(ho+20,4)); p.blink(7,ho+14); q.face(wide=[(1,.9),(ho-8,.4),(ho+8,.1)],browUp=[(1,1.),(ho-4,.5),(ho+10,.6)],jaw=[(1,.05)],smile=[(1,0),(ho+4,.5),(ho+16,1.)],squint=[(ho+8,0),(ho+18,.7)]); q.blink(ho-9,ho+17); p.bake(); lips(q,'C9','SAILOR_A',1.1); q.bake(); s.present(pm)
    # soaked: the hatch still pours, the boy drips on the boards
    dr=part_(dropmat()); rg=np.random.default_rng(3); N=4200; t0=rg.uniform(-20,s.n,N); fade=rg.uniform(0,1,N)<np.interp(t0,[0,s.n],[1.,.35]); FX.ballistic('hatchfall',dr,np.c_[rg.normal(0,.13,N),.62+rg.normal(0,.13,N)+.45,np.full(N,2.55)],np.c_[rg.normal(0,.16,N),rg.normal(0,.16,N),-rg.uniform(.3,1.6,N)],t0,rg.uniform(.5,.75,N),FX.pieces(rg,N,.003,.022,1.5)*fade,floor=.01,spin=0); N=900; t0=rg.uniform(-10,s.n,N); FX.ballistic('drip',dr,np.c_[-.42+rg.normal(0,.13,N),Yc+rg.normal(0,.10,N),rg.uniform(.35,.85,N)],np.c_[rg.normal(0,.10,N),rg.normal(0,.10,N),-rg.uniform(0,.2,N)],t0,rg.uniform(.25,.42,N),FX.pieces(rg,N,.002,.008,1.5),floor=.006,spin=0); N=1500; t0=rg.uniform(-10,s.n,N); FX.ballistic('floorspl',dr,np.c_[rg.normal(0,.2,N),1.07+rg.normal(0,.2,N),np.full(N,.01)],np.c_[rg.normal(0,.6,N),rg.normal(0,.6,N),rg.uniform(.5,1.7,N)],t0,.3,FX.pieces(rg,N,.002,.009,1.5),spin=0)
    pd=RK.begin(bpy.data.materials.new('fx_puddle')); pb=pd.n('ShaderNodeBsdfPrincipled',{'Base Color':(.03,.05,.05,1),'Roughness':.04,'IOR':1.33}); pd.set(pb,'Normal',pd.n('ShaderNodeBump',{'Strength':.3,'Distance':.01,'Height':pd.noise(pd.pos(),14.,3)}).outputs[0]); a=np.linspace(0,2*np.pi,60,endpoint=False); pd.L.new(pd.n('ShaderNodeMixShader',{0:.55,1:pd.n('ShaderNodeBsdfTransparent').outputs[0],2:pb.outputs[0]}).outputs[0],pd.n('ShaderNodeOutputMaterial').inputs[0]); C.mesh('PUDDLE',np.c_[-.1+np.cos(a)*.75*(1+.16*np.sin(3*a)),.98+np.sin(a)*.42*(1+.2*np.sin(4*a+1)),np.full(60,.004)],[tuple(range(60))],mat=bpy.data.materials['fx_puddle'],finish_=False)
    L.light('AREA','key',(-.2,-.9,2.0),(0,Yc,.9),34,'#ffcf96',.7); L.light('AREA','hatch',(0,1.05,2.6),(0,1.0,0),70,'#a8e6f0',.45); L.light('AREA','rim',(-1.3,1.9,1.9),(0,Yc,.9),26,'#8fdcea',.5)
    s.move([(1,(-.15,-1.72,1.22),(.02,Yc,.80),30),(s.n,(-.05,-1.42,1.20),(.05,Yc,.86),31,0,'io')],shake=.35,fstop=4.); s.expo=.1; s.real=True
