"""Extra shots: K1 into the chimney, K2 down the flue, K3 the child's face."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
from film.core import *
from film.act1 import chestpos, carry, vapour
from film.act5 import room, thinbeam, sleeper, PH
from real import worlds as RW, kit as RK, fx as FX
V=Vector; T=Matrix.Translation; R=lambda a,ax='Z': Matrix.Rotation(D(a),4,ax)
def sootmat():
    m=bpy.data.materials.get('fx_soot') or bpy.data.materials.new('fx_soot'); t=RK.begin(m); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':(.016,.014,.014,1),'Roughness':.95}); t.L.new(b.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); return m
def K1(s):
    """On the rim: a deep breath, eyes shut, and down he goes."""
    from peaks import village as VG
    h=RW.village(s); VG.snowfall(s.cam); hop,ent=19,27; rim=V((2.80,.30,11.38)); H0=8; hole=V((3.1,.0,11.38)); p=s.who('PIP',1); p.floor=11.0
    def obj(t):
        if t<hop: return T(rim)@R(H0)
        u=(t-hop)/24; k=min(1,(t-hop)/(ent-hop)); q=rim.lerp(hole,A.ease('io',k)); q.z=rim.z+2.05*u-4.9*u*u*1.35; return T(q)@R(H0-H0*A.ease('io',k))
    p.obj=obj; air=lambda t: A.ease('out',(t-hop)/3)
    for S,sg in(('L',1),('R',-1)):
        r=p.rest['foot.'+S].copy(); x=r.translation; p.foot[S]=lambda t,S=S,sg=sg,r=r,x=x: (T(V((x.x*(1-.45*air(t)),x.y-.02*air(t),x.z+(.06 if S=='L' else .02)*air(t))))@R(30*air(t),'X')@r.to_3x3().to_4x4(),0.)
    p.key('hip_z',(1,-.05),(9,-.03),(hop-4,-.15),(hop-.5,-.16),(hop+3,0,'out')); p.key('spine_bend',(1,26),(9,22),(hop-4,30),(hop,20),(hop+3,-6,'out')); p.key('head_pitch',(1,14),(8,17),(hop-5,-12),(hop,-4),(hop+4,-10)); p.key('head_yaw',(1,14),(10,18),(hop-4,0)); p.key('shrug',(1,0),(hop-5,-16),(hop+3,-24)); hold=lambda t,Mc: Mc@chestpos(p,0,-.222,-.050+.05*air(t))@R(7,'X')@R(3*math.sin(t*.4)); wp=carry(p,hold)
    p.gaze=lambda t: V((3.1,0,10.6)) if t<hop-7 else None; p.face(wide=[(1,.7),(hop-8,.9),(hop-5,0,'snap')],browUp=[(1,.7),(hop-6,.9),(hop-4,.2)],browIn=[(1,.6),(hop-4,.9)],puff=[(hop-8,0),(hop-4,1.1,'out'),(60,1.)],press=[(hop-6,0),(hop-4,.6)],squint=[(hop-6,0),(hop-4,.7)],jaw=[(1,.15),(hop-9,.32),(hop-5,0)]); p.key('fx_blink.L|fx_blink.R',(1,0),(hop-5,0),(hop-3,1.,'snap'),(60,1.)); p.key('ears',(1,-14),(hop,-20),(hop+3,24,'snap')); p.wind=lambda t,x: V((-1.6,.6,(7. if t>hop+3 else 0.))); p.bake(); s.present(wp)
    c=V((3.1,0,11.42)); sm=RK.snow(bpy.data.materials.new('fx_snowk'),.8); rg=np.random.default_rng(3); n=1500; a=rg.uniform(0,6.28,n); FX.ballistic('rimsnow',FX.chunks('rs',sm,6,2,.5),np.c_[c.x+np.cos(a)*rg.uniform(.28,.46,n),c.y+np.sin(a)*rg.uniform(.28,.46,n),np.full(n,c.z)],np.c_[np.cos(a)*rg.normal(.3,.5,n),np.sin(a)*rg.normal(.3,.5,n),rg.gamma(2.,.55,n)],ent+rg.gamma(1.5,1.6,n)-1,rg.uniform(.5,1.1,n),FX.pieces(rg,n,.004,.032,1.6),spin=5); n=1300; FX.ballistic('soot',FX.chunks('st',sootmat(),4,3),np.c_[c.x+rg.normal(0,.13,n),c.y+rg.normal(0,.13,n),np.full(n,c.z-.1)],np.c_[rg.normal(0,.5,n),rg.normal(0,.5,n),rg.gamma(3.,.75,n)],ent+3+rg.gamma(1.6,2.4,n),rg.uniform(.6,1.4,n),FX.pieces(rg,n,.002,.012,1.6),spin=4,drag=.6)
    FX.rolling([(2,0.,1.4),(6,1.7,1.5),(8,3.1,1.3)],lambda i:[(ent+1+i,(c.x,c.y,c.z-.5),.05,0),(ent+5+i*1.5,(c.x+.05*i,c.y,c.z+.15+.12*i),.55,.3),(ent+13+i*2,(c.x-.12+.1*i,c.y+.05,c.z+.62+.22*i),1.05,.7),(s.n+12,(c.x-.5+.16*i,c.y+.1,c.z+1.15+.25*i),1.7,1.2)],.55,col='#b3a89c',glow=('#8a8490',.05),name='SOOTP'); g=L.light('POINT','hearth',(3.1,0,9.6),power=60,col='#ff8a3a',size=.2)
    L.light('AREA','key',(1.3,-2.3,13.0),(2.95,.1,11.9),105,'#ffc99a',.8); L.light('AREA','dawn',(6.2,3.2,13.2),(3.,0,11.9),240,'#ffb48c',1.8); L.light('AREA','fill',(4.6,-2.6,12.0),(3.,0,11.9),30,'#93a2f4',1.6)
    s.move([(1,(2.35,-2.75,12.22),(2.92,.18,11.92),34),(hop,(2.42,-2.55,12.42),(2.97,.12,12.00),33,0,'io'),(ent+5,(2.62,-1.75,13.05),(3.08,.02,11.52),32,0,'io'),(s.n,(2.70,-1.62,13.14),(3.10,.03,11.54),32,0,'io')],shake=lambda t: .3+1.3*math.exp(-max(0,t-ent)/5)*(t>=ent-1),rate=.9); s.expo=.45
def K2(s):
    """Inside the flue: boots and elbows against sooty brick, slip, catch, slip, gone."""
    rg=np.random.default_rng(7); bw,bh=.21,.078; P,Z,Rz,Sz=[],[],[],[]
    m=RK.wallstone(bpy.data.materials.new('FLUE'),'old_stone_wall_02',.9) or bpy.data.materials['FLUE']; nt=m.node_tree; pr=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); i=pr.inputs['Base Color']; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.; mx.inputs[7].default_value=(.36,.31,.29,1); (nt.links.new(i.links[0].from_socket,mx.inputs[6]) if i.is_linked else None); nt.links.new(mx.outputs[2],i)
    vs=[(a*.5*bw*.95,b*.5*.11,c*.5*bh*.90) for a in(-1,1) for b in(-1,1) for c in(-1,1)]; t=RK.begin(m); p_=t.pos(); n_=t.noise(p_,9.,6,.7); n2=t.noise(p_,46.,5,.65); ri=t.n('ShaderNodeObjectInfo').outputs['Random']; cb=t.mix(ri,(.115,.040,.026,1),(.21,.082,.050,1)); cb=t.mix(t.rng(n_,.36,.66),cb,(.014,.012,.012,1)); b_=t.n('ShaderNodeBsdfPrincipled',{'Base Color':cb,'Roughness':t.fmix(n2,.62,.95)}); t.set(b_,'Normal',t.n('ShaderNodeBump',{'Strength':.9,'Distance':.012,'Height':t.m('ADD',t.m('MULTIPLY',n_,.6),t.m('MULTIPLY',n2,.55))}).outputs[0]); t.L.new(b_.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0]); br=C.mesh('fluebrick',vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat=m,finish_=False); bv=br.modifiers.new('b','BEVEL'); bv.width=.007; bv.segments=2; br.hide_render=True; W=.36
    for side in range(3):
        L_=.80 if side==0 else 2.3
        for k in range(int(9.6/bh)):
            for j in range(int(L_/bw)+2):
                u=-L_/2+(j-.5*(k%2))*bw+.02; z=-7.6+k*bh; o=.05+rg.normal(0,.007)
                if side==0: q=(u,W+o,z); rz=0.
                else: sg=1 if side==1 else -1; q=(sg*(W+o),-(u+L_/2)+W+.1,z); rz=math.pi/2
                P.append(q); Rz.append((rg.normal(0,.012),rg.normal(0,.012),rz+rg.normal(0,.02))); Sz.append(rg.uniform(.96,1.03))
    C.scatter('FLUE',br,np.array(P),np.array(Rz),np.array(Sz)) if True else None; bk=RK.begin(bpy.data.materials.new('MORTAR')); bb=bk.n('ShaderNodeBsdfPrincipled',{'Base Color':(.03,.026,.024,1),'Roughness':.95}); bk.L.new(bb.outputs[0],bk.n('ShaderNodeOutputMaterial').inputs[0]); C.mesh('MORT',[(-W-.012,W+.012,-9),(W+.012,W+.012,-9),(W+.012,W+.012,4),(-W-.012,W+.012,4),(-W-.012,-2.6,-9),(-W-.012,-2.6,4),(W+.012,-2.6,-9),(W+.012,-2.6,4)],[(0,1,2,3),(4,0,3,5),(1,6,7,2)],mat=bpy.data.materials['MORTAR'],finish_=False)
    KZ=[(-6,.55),(6,-.55),(10,-.62),(15,-.66),(24,-1.75),(27,-1.84),(31,-1.88),(s.n+3,-5.6)]; zz=lambda t: float(np.interp(t,[a for a,_ in KZ],[b for _,b in KZ])) if t<31 else -1.88-4.9*((t-31)/24)**2*1.7-.4*(t-31)/24; grip=lambda t: max(math.exp(-((t-9)/3.)**2),math.exp(-((t-27.5)/3.)**2)); p=s.who('PIP',1); p.obj=lambda t: T(V((.012*math.sin(t*.9),.02,zz(t))))@R(4*math.sin(t*.45))@R(3.5*math.sin(t*.6),'Y'); fall=lambda t: A.ease('io',(t-30)/5)
    for S,sg in(('L',1),('R',-1)):
        r=p.rest['foot.'+S].copy(); p.foot[S]=lambda t,S=S,sg=sg,r=r: (T(V((sg*(.255-.12*fall(t)),-.17+.05*fall(t),.30+.05*sg*math.sin(t*.55)-.12*fall(t)+.035*grip(t))))@R(-sg*(58-40*fall(t)),'Y')@R(-18,'X')@r.to_3x3().to_4x4(),0.)
    hold=lambda t,Mc: Mc@chestpos(p,0,-.224,.00+.03*math.sin(t*.7))@R(8,'X')@R(4*math.sin(t*.5)); wp=carry(p,hold); p.fn('hip_z',lambda t: -.10-.05*grip(t)); p.fn('spine_bend',lambda t: 13+12*grip(t)); p.fn('head_pitch',lambda t: 4-10*grip(t)); p.fn('head_roll',lambda t: 6*math.sin(t*.35)); p.key('shrug',(1,-20),(30,-16),(34,-28)); p.gaze=lambda t: V((.05,-.9,zz(t)+.10)) if 11<t<31 else None
    p.face(wide=[(1,.2),(11,.2),(13,1.,'snap'),(30,1.1)],squint=[(1,.9),(10,.8),(13,0,'snap')],puff=[(1,1.1),(10,.9),(13,.1)],press=[(1,.6),(12,0)],stretch=[(5,.2),(9,.9),(14,.5),(24,.3),(27,1.),(33,.6)],jaw=[(12,0),(16,.18),(29,.2),(33,1.,'snap')],browUp=[(1,.2),(13,1.,'snap'),(42,1.)],browIn=[(1,.5),(28,1.)]); p.key('ears',(1,24),(8,4),(14,16),(26,2),(33,26)); p.wind=lambda t,x: V((0,0,9.*(1-grip(t)))); p.bake(); s.present(wp)
    n=2600; t0=rg.uniform(-10,s.n,n); FX.ballistic('fsoot',FX.chunks('fs',sootmat(),4,3),np.c_[rg.uniform(-W,W,n),rg.uniform(-.3,W,n),[zz(q)+rg.uniform(-.1,1.1) for q in t0]],np.c_[rg.normal(0,.25,n),rg.normal(-.05,.2,n),rg.uniform(-1.6,.2,n)],t0,rg.uniform(.6,1.2,n),FX.pieces(rg,n,.0015,.011,1.6),spin=5); n=500; em=M.glow('LCD_ember','#ff7a28',30,'#ffd08a'); from film.crash import part_; FX.ballistic('emb',part_(em),np.c_[rg.uniform(-W,W,n),rg.uniform(-.2,W,n),[zz(q)-rg.uniform(1.,2.2) for q in np.linspace(-10,s.n,n)]],np.c_[rg.normal(0,.2,n),rg.normal(0,.2,n),rg.uniform(.6,2.2,n)],np.linspace(-10,s.n,n),1.3,rg.uniform(.0012,.0035,n),g=.4,spin=0)
    e=bpy.data.objects.new('RIDE',None); C.link(e)
    for f in range(-3,s.n+5): e.location=(0,0,zz(min(f-1.2,33)) if f<34 else zz(32)); e.keyframe_insert('location',frame=f)
    for ly in e.animation_data.action.layers: [setattr(kp,'interpolation','LINEAR') for st in ly.strips for bg in st.channelbags for fc in bg.fcurves for kp in fc.keyframe_points]
    L.light('AREA','moon',(0,-.1,3.0),(0,0,0),60,'#a9bfff',.5,parent=e); L.light('AREA','fire',(0,-.25,-1.5),(0,0,.4),85,'#ff8636',.5,parent=e); L.light('AREA','key',(.22,-1.15,.95),(0,0,.62),13,'#ffc793',.35,parent=e); L.world('#0a0d18','#0a0d18','#120a06',.3)
    s.move([(f,V((.10-.002*f,-1.42,e_(f,zz)+.50)),V((0,.0,e_(f,zz)+.62)),27,4*math.sin(f*.21),'lin') for f in range(-3,s.n+5)],shake=lambda t: .8+1.6*grip(t),rate=1.4); s.expo=.75; s.real=True
def e_(f,zz): return zz(f) if f<31 else zz(31)-.25*(f-31)/12
def mouth(c):
    """Centre of the lips in rig space, read off the pucker shape."""
    r=c.r if hasattr(c,'r') else None; o=next(q for q in bpy.data.objects if q.type=='MESH' and q.name.split('.')[0].endswith('_skin') and q.data.shape_keys and 'pucker' in q.data.shape_keys.key_blocks and any(m.type=='ARMATURE' and m.object==bpy.data.objects.get('CHILD_RIG') for m in q.modifiers)); kb=o.data.shape_keys.key_blocks; a=np.array([v.co for v in kb[0].data]); b=np.array([v.co for v in kb['pucker'].data]); w=np.linalg.norm(b-a,axis=1); w=np.where(w>w.max()*.5,w,0); return (a*w[:,None]).sum(0)/w.sum()
def K3(s):
    """Slow push into her face: she sees it, the breath catches, both hands come up over her mouth, and the eyes smile."""
    hm,mk=room(s,(1.,1.),(.25,.22),16.); thinbeam(.12); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('SKY_h_dust')]; PM=T(mk('present'))@R(PH); p=s.who('PIP',1); sleeper(p,mk,lambda t: 1.); p.key('spine_bend',(1,17)); p.key('head_pitch',(1,14)); p.key('head_yaw',(1,10)); p.key('fx_blink.L|fx_blink.R',(1,1.)); p.life=0; p.bake(); s.present(lambda t: PM)
    c=s.who('CHILD',5); at=mk('child')+V((-.30,.10,0)); hd=-112; c.obj=lambda t: T(at)@R(hd); mo=V(tuple(mouth(c))); C.log('mouth',tuple(round(x,3) for x in mo)); se,ga,ha=8,17,30; up=lambda t,d: A.ease('io',(t-ha-d)/15); Mr=c.rest['chest'].inverted()
    HC={}
    def headm(t):
        if t not in HC: k_=dict(c.hand); c.hand['L']=c.hand['R']=None; HC[t]=c.solve(t)[0]['head']@c.rest['head'].inverted(); c.hand.update(k_)
        return HC[t]
    for S,sg,d in(('R',-1,0),('L',1,4)):
        lo=lambda t,sg=sg: V((sg*.105,-.13,mo.z-.30)); dv=V((sg*.010,-.024-(.017 if S=='L' else 0),-.006+(.012 if S=='L' else -.004)))
        def hf(t,Mc,S=S,sg=sg,d=d,lo=lo,dv=dv): u=up(t,d); hm_=headm(t); q=(Mc@Mr@lo(t)).lerp(hm_@(mo+dv),u); q=q+V((sg*.055*math.sin(math.pi*u),-.05*math.sin(math.pi*u),0)); pal=V((-sg*.45,.55,.25)).lerp(V((-sg*.20,1.,.05)),u); fin=V((-sg*.35,-.25,.9)).lerp(V((-sg*.90,.06,.42)),u); return A.handm(q-fin.normalized()*.050,tuple(pal),tuple(fin))
        c.hand[S]=hf; c.key('fist.'+S,(1,.55),(ha,.45),(ha+13+d,.10)); c.key('spread.'+S,(1,.2),(ha+13+d,.35))
    inh=lambda t: A.ease('out',(t-ga)/9)*(1-A.ease('io',(t-62)/16)); c.fn('shrug',lambda t: -13*inh(t)); c.fn('spine_bend',lambda t: 5-7*inh(t)); c.key('head_pitch',(1,8),(se,5),(ga+6,-3,'out'),(58,1),(96,5)); c.key('head_yaw',(1,-5),(ga,-2),(96,0)); c.key('head_roll',(1,-5),(ga,-2),(66,0),(90,-6)); cam0,cam1=at+R(hd).to_3x3()@V((.10,-1.62,.84)),at+R(hd).to_3x3()@V((.07,-.93,.80)); c.gaze=lambda t: PM@V((-.05,-.05,.25))
    c.face(wide=[(1,.0),(se-2,.05),(se+5,.75,'out'),(ga+6,1.15,'out'),(60,.95),(80,.60)],browUp=[(1,.45),(se+5,.95,'out'),(ga+6,1.1),(96,1.1)],jaw=[(1,.03),(se+4,.12),(ga+7,.80,'out'),(ha+16,.55),(64,.18)],browIn=[(1,.35),(ga,.55),(58,.6),(96,.7)],smile=[(1,.1),(ga,0),(56,.05),(74,.22),(96,.28)],squint=[(60,0),(80,.30)],uplip=[(ga,.0),(ga+6,.2),(60,0)]); c.blink(4,52,81); c.bake(); F=R(hd).to_3x3(); f0=at+V((0,0,.785))
    L.light('AREA','sunkey',f0+F@V((.75,-.85,.48)),f0,19,'#fff0dc',.55,spec=0.); L.light('AREA','catch',f0+F@V((.42,-1.25,.55)),f0,1.6,'#fff6e8',.16); L.light('AREA','treefill',f0+F@V((-.80,-.75,-.10)),f0,6.5,'#ffb877',.7,spec=0.); L.light('AREA','hall',f0+F@V((-.55,.95,.55)),f0,20,'#ffe3bd',.5); L.light('AREA','hair',f0+F@V((.65,.85,.6)),f0,13,'#a9c0ff',.4)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name not in('catch','hall'): o.data.specular_factor=0.
    s.move([(1,cam0,at+V((0,0,.735)),48),(20,cam0.lerp(cam1,.12),at+V((0,0,.745)),50,0,'spline'),(66,cam0.lerp(cam1,.80),f0+V((0,0,-.012)),60,0,'spline'),(96,cam1,f0+V((0,0,-.004)),64,0,'spline')],shake=.10,rate=.18,fstop=5.6); s.expo=.20; s.shutter=.16; s.gain=(.965,1.,1.085); s.sat=.90
