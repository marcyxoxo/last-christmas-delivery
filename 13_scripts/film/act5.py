"""ACT V, the last delivery: S27-S31."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
from film.core import *
from film.act1 import chestpos, carry, steam
from film.act3 import pkeys, breath, steam_puffs
from film.act4 import rigup, track, driver, H, S_
from sky import home as HO
from peaks import village as VG
from real import worlds as RW, kit as RK
V=Vector; T=Matrix.Translation; R=lambda a,ax='Z': Matrix.Rotation(D(a),4,ax)
def S27(s):
    h=RW.village(s); fs=[ev('S27','roof_steps',k) for k in range(6)]; pts=VG.steps(h); mk=lambda n: V(h['MARK_'+n].location); Ld=mk('roof_land'); land=12; VG.footprints([(Ld.x,-.10,math.pi/2),(Ld.x-.04,.10,math.pi/2)]+[(x,y,math.pi/2) for x,y in pts],frames=[land,land+1]+fs)
    if s.mode!='gray': VG.snowfall(s.cam)
    sl,team,rig,ropes=rigup(s); hv=mk('sleigh_hover'); H.formation(team,1.); H.fly(team,-30,s.n+20,beats=1.5,glide=.0,amp=1.); H.bake(team,-1,s.n+4); S_.slack(ropes,1,1.15)
    for f in range(-24,s.n+5): u=max(0,f-3)/24; rig.location=hv+V((.05*min(0,f)*1.+2.0*u+3.4*u*u,1.9+.5*u,.55+.35*u+1.15*u*u+.06*math.sin(f*.17))); rig.rotation_euler=(D(-10*A.ease('io',(f-4)/24)),D(2.5*math.sin(f*.11)+5*A.ease('io',(f-6)/30)),math.pi/2+.10*A.ease('io',(f-10)/40)); rig.keyframe_insert('location',frame=f); rig.keyframe_insert('rotation_euler',frame=f)
    SM=track(s,sl); c=driver(s,SM); c.key('spine_twist',(1,-34),(30,-40),(58,-44)); c.key('head_yaw',(1,-44),(30,-50),(60,-50)); c.key('head_pitch',(1,10),(60,0)); hr=c.hand['R']; c.hands('R',(-9,hr,1),(16,lambda t,Mc: A.handm(V((-.42+.10*math.sin(t*.55),-.10,1.86)),(0,-1,.1),(.10*math.sin(t*.55),0,1)),8),(44,hr,9)); c.key('fist.R',(1,.9),(15,.9),(22,.0),(44,.0),(52,.9)); c.face(smile=[(1,.8),(60,.7)],browUp=[(1,.5)]); c.bake()
    p=s.who('PIP',1); zf=lambda x: Ld.z+0.; st=SM(1).inverted(); s0=SM(-1)@V((-.62,.35,.86)); gz=pts and mk('roof_step_01').z; ends=[(land,(Ld.x,.0,gz+.0))]+[(f+1,(x+.02,0,gz)) for f,(x,y) in zip(fs,pts)]
    def obj(t):
        if t<land: u=max(0,(t-1)/(land-1)); e=A.ease('lin',u); q=s0.lerp(V((Ld.x,0,gz)),e); q.z+=.62*math.sin(math.pi*min(1,u))*(1-.2*u); return T(q)@R(180-(180-90)*A.ease('io',u))
        for (a,pa),(b,pb) in zip(ends[:-1],ends[1:]):
            if t<=b: u=(t-a)/(b-a); return T(V(pa).lerp(V(pb),A.ease('io',u)*.75+u*.25))@R(90)
        return T(V(ends[-1][1]))@R(90)
    p.obj=obj; seq={'L':[(land,(Ld.x,.075,gz),90,0)],'R':[(land,(Ld.x-.03,-.075,gz),90,0)]}
    for i,(f,(x,y)) in enumerate(zip(fs,pts)): seq['R' if y<0 else 'L'].append((f,(x,math.copysign(.075,y),gz),90,.17))
    p.stepf=10
    for S in 'LR':
        p.steps(S,*seq[S]); g=p.foot[S]; r=p.rest['foot.'+S]; p.foot[S]=lambda t,g=g,r=r,S=S: g(t) if t>=land else ((T(V((r.translation.x,-.05 if S=='L' else .10,r.translation.z+.10*math.sin(math.pi*max(0,(t-1)/(land-1))))))@R(14,'X')@r.to_3x3().to_4x4()).lerp(p.obj(t).inverted()@(lambda m: m)(p.obj(land)@g(land)[0]),A.ease('in',(t-1)/(land-1))),0.)
    cr=lambda t: math.exp(-((t-land-2.5)/2.6)**2); p.fn('hip_z',lambda t: -.10*cr(t)-.030*(t>land)); sway=lambda t: math.sin((np.interp(t,[land]+fs,range(7))+.5)*math.pi) if t>land else 0; p.fn('hip_x',lambda t: .022*sway(t)); p.fn('spine_side',lambda t: -5*sway(t)); p.fn('spine_bend',lambda t: 26*cr(t)+11); p.fn('hip_z',lambda t: .016*abs(sway(t+4)))
    hold=lambda t,Mc: Mc@chestpos(p,.02,-.222,-.055)@R(6+5*sway(t))@R(5,'X'); wp=carry(p,hold); rr=p.hand['R']; wv=lambda t,Mc: Mc@p.rest['chest'].inverted()@A.handm((-.20+.05*math.sin(t*.8),-.03,p.b['head'].head_local.z+.10),(.25,-1,0),(-.15+.35*math.sin(t*.8),0,1)); p.hands('R',(-9,rr,1),(20,wv,6),(40,rr,8)); p.key('fist.R',(19,.12),(25,.0),(40,.0),(46,.12)); p.key('head_yaw',(1,10),(16,12),(23,56,'out'),(38,54),(46,0),(84,-4)); p.key('spine_twist',(16,0),(23,20,'out'),(40,18),(48,0)); p.key('head_pitch',(1,10),(20,-10),(40,-8),(50,6),(78,14),(84,26)); p.gaze=lambda t: SM(t)@V((0,0,1.5)) if 18<t<42 else None
    p.face(smile=[(1,.3),(18,.4),(26,1.1),(42,.9),(60,.35)],jaw=[(1,.35),(20,.1),(26,.35),(42,.1),(56,.2)],browUp=[(1,.7),(26,.9),(60,.4)],wide=[(1,.7),(16,.3)],stretch=[(1,.5),(14,.1)]); p.key('ears',(1,-12),(26,10),(60,0)); p.blink(16,47); p.wind=lambda t,x: V((-1.2*math.sin(t*.3)-1.6,1.8*(t<60),0)); p.bake(); s.present(wp); breath(s,p,(14,34,58,74))
    q=mk('roof_step_02'); L.light('AREA','key',q+V((-1.2,-2.6,2.2)),q+V((.4,0,.6)),120,'#ffc48a',1.); L.light('AREA','dawn',q+V((5.,3.4,2.6)),q+V((0,0,.7)),220,'#ffb48c',2.); L.light('AREA','fill',q+V((-3,-2.,1.4)),q+V((0,0,.6)),24,'#8f9cf0',2.)
    s.move([(1,(-1.9,-5.7,12.0),(-1.35,.3,10.98),38),(16,(-1.75,-5.6,11.9),(-1.45,.3,10.92),43,0,'io'),(s.n,(.55,-5.2,11.75),(1.45,.2,11.00),46,0,'io')],shake=.35)
def room(s,dawn=0.,fire=.7,t0=4.,tree=1.):
    hm=HO.load(); HO.cycles(); RW.realtree(hm); HO.play(hm,1,s.n,dawn=dawn,fire=fire,t0=t0,tree=tree); return hm,(lambda n: V(hm['marks']['MARK_'+n].location))
def thinbeam(k):
    """Thinner air in the sunbeam, so faces and the red paper keep their colour."""
    for m in bpy.data.objects['SKY_h_shafts'].data.materials:
        nt=m.node_tree
        for n in [q for q in nt.nodes if q.type=='EMISSION']:
            i=n.inputs['Strength']; x=nt.nodes.new('ShaderNodeMath'); x.operation='MULTIPLY'; x.inputs[1].default_value=k
            if i.is_linked: nt.links.new(i.links[0].from_socket,x.inputs[0])
            else: x.inputs[0].default_value=i.default_value
            nt.links.new(x.outputs[0],i)
def S28(s):
    s.expo=.55; hm,mk=room(s,0.,.10,2.); ld,tb=ev('S28','soot_puff'),[ev('S28','tumble',k) for k in range(3)]; p=s.who('PIP',1); p.floor=.02; p.drape=.62; F,E=mk('fireplace_land'),mk('fireplace_tumble'); E=E+V((.10,-.25,0)); K=[(ld,F+V((0,0,.02))),(tb[0],F.lerp(E,.55)),(tb[1],F.lerp(E,.95)),(tb[2],E+V((.02,-.06,0)))]
    def obj(t):
        if t<ld: u=max(0.,(t+3)/(ld+3)); return T(F+V((.03*math.sin(t),0,1.55*(1-u**1.7)+.02)))@R(6*math.sin(t*.9))
        for (a,x),(b,y) in zip(K[:-1],K[1:]):
            if t<=b: q=x.lerp(y,A.ease('io',(t-a)/(b-a))); return T(q)@R(10*math.sin((t-ld)*.4))
        return T(K[-1][1])@R(-8)
    p.obj=obj; air=lambda t: t<ld; p.steps('L',(ld,F+V((.075,0,.02)),0,0),(tb[1],E+V((.09,-.02,0)),4,.09)); p.steps('R',(ld,F+V((-.075,0,.02)),0,0),(tb[0]+1,F.lerp(E,.8)+V((-.09,0,0)),-4,.10),(tb[2],E+V((-.10,.07,0)),-10,.04)); p.stepf=6
    for S in 'LR': g=p.foot[S]; r=p.rest['foot.'+S]; p.foot[S]=lambda t,g=g,r=r,S=S: g(t) if t>=ld else (T(V((0,-.05 if S=='L' else .03,.05+.03*math.sin(t*1.3+(S=='L')))))@r,0.)
    sq=lambda t: math.exp(-max(0,t-ld-2)/3.2)*A.ease('out',(t-ld+.5)/2.5)*(t>=ld-.5); en=lambda t: A.ease('io',(t-tb[1])/7); p.fn('hip_z',lambda t: -.145*sq(t)-.165*en(t)); p.fn('spine_bend',lambda t: 40*sq(t)+24*math.exp(-((t-tb[0])/3.5)**2)+2*en(t)); p.fn('head_pitch',lambda t: -24*sq(t)-14*math.exp(-((t-tb[0])/4)**2)); p.fn('spine_side',lambda t: 14*math.sin((t-ld)*.45)*(ld+2<t<tb[2]+3)*math.exp(-((t-tb[1])/6)**2)); p.fn('hip_y',lambda t: .10*en(t)); p.fn('shrug',lambda t: -14*(t<ld))
    hold=lambda t,Mc: Mc@chestpos(p,0,-.222,-.055+.13*A.ease('io',(t-ld+1)/4)*(1-en(t))+.03*(t<ld))@R(8*math.sin(t*.5))@R(6,'X'); wp=carry(p,hold); p.face(squint=[(1,.9),(ld+3,1.),(tb[2],.5),(36,.1)],stretch=[(1,.9),(tb[1],.8),(36,.1)],browUp=[(1,.6),(tb[2],.5),(36,.9)],jaw=[(1,.2),(ld,.5),(tb[2],.2)],puff=[(tb[2],0),(tb[2]+5,1.),(36,.8)],pucker=[(tb[2]+2,0),(tb[2]+6,.7),(36,.6)]); p.key('ears',(1,16),(ld,18),(ld+4,-22),(36,-4)); p.blink(tb[2]+2); p.wind=lambda t,x: V((0,0,9.)) if t<ld else V((0,0,0)); p.bake(); s.present(wp); soot(s,F,ld)
    L.light('AREA','key',(-.4,.1,1.5),F+V((0,-.3,.5)),26,'#ffb468',.6); L.light('AREA','embers',F+V((0,.15,.12)),F+V((0,-.6,.7)),14,'#ff7a30',.5); L.light('AREA','rim',(-2.6,1.2,1.7),E+V((0,0,.5)),9,'#8fa6ff',.5); s.move([(1,(-1.02,-.72,.40),(-1.70,2.1,.62),34),(ld+2,(-1.02,-.66,.40),(-1.69,2.0,.48),34,0,'io'),(36,(-1.00,-.50,.42),(-1.58,1.6,.44),36,0,'io')],shake=lambda t: .25+1.6*math.exp(-max(0,t-ld)/3)*(t>=ld))
def soot(s,at,f0):
    if s.mode=='gray': return
    from film.act1 import vapour; m=vapour('LCD_soot','#4d3f3a',.85,.0); from chars.parts import ball; me=C.mesh('sootp',*ball((0,0,0),1.,14,9)[:2],mat=m,smooth=180); me.hide_render=True; rg=np.random.default_rng(1)
    for i in range(24):
        a=rg.uniform(0,6.28); d=V((math.cos(a)*.9,-abs(math.sin(a))*1.3-.15,rg.uniform(.1,.7))); o=bpy.data.objects.new('so',me.data); C.link(o); b=f0-3+rg.uniform(0,5); r0=rg.uniform(.10,.20); o.rotation_euler=rg.uniform(0,6,3)
        for k in(0,.12,.35,.7,1.): f=b+k*30; o.location=V(at)+V((0,-.05,.05))+d*.62*(1-(1-k)**2.6)+V((0,0,.10*k)); o.scale=(r0*(.3+1.9*k**.6),)*3; q=.8*min(1,k*9)*(1-k)**1.5; o.color=(q,q,q,1); [o.keyframe_insert(z,frame=float(f)) for z in('location','scale','color')]
def kneelfoot(p,k0,k1):
    """Both feet go from standing to kneeling (toes tucked behind)."""
    return lambda t: A.ease('io',(t-k0)/(k1-k0))
PH=18.
def S29(s):
    hm,mk=room(s,(0.,.06),.65,5.); st=[ev('S29','tiptoe',k) for k in range(4)]; dn,bw=ev('S29','present_down'),ev('S29','bow_straighten'); P0=mk('present'); p=s.who('PIP',1); p.floor=.02; p.drape=.62; xs=[-.62,-.36,-.10,.16,.40]; Y0=1.0; K=[(1,-.62)]+[(f,x) for f,x in zip(st,xs[1:])]
    ox=lambda t: np.interp(t,[1]+[q for f in st for q in(f-7,f)],[xs[0]]+[z for a,b in zip(xs[:-1],xs[1:]) for z in(a+.03,b-.02)]); kn=lambda t: A.ease('io',(t-st[3]-1)/8); p.obj=lambda t: T(V((ox(t)+.02*kn(t),Y0,0)))@R(90)
    p.stepf=8; tp=-24; sL=[(0,(-.62,Y0+.055,0),90,0,30)]; sR=[(0,(-.66,Y0-.055,0),90,0,30)]
    for i,(f,x) in enumerate(zip(st,xs[1:])): (sR if i%2==0 else sL).append((f,(x+(0 if i<3 else 0),Y0+(-.055 if i%2==0 else .055),0),90,.13,30))
    p.steps('L',*sL); p.steps('R',*sR)
    for S,sg in(('L',1),('R',-1)): g=p.foot[S]; x=p.rest['foot.'+S]; p.foot[S]=lambda t,g=g,x=x,sg=sg: (g(t)[0].lerp(T(V((sg*.055,.155,.055)))@R(76,'X')@x.to_3x3().to_4x4(),kn(t)),0.)
    ph=lambda t: np.interp(t,[1]+st,[0,1,2,3,4])*math.pi; p.fn('hip_z',lambda t: (.022+.020*abs(math.sin(ph(t))))*(1-kn(t))-.165*kn(t)); p.fn('hip_x',lambda t: .020*math.cos(ph(t))*(1-kn(t))); p.fn('spine_side',lambda t: 4*math.cos(ph(t))*(1-kn(t))); p.key('spine_bend',(1,12),(st[3],14),(dn-2,44),(dn+5,40),(dn+11,28),(bw-3,32),(bw+6,30),(84,2)); p.key('head_pitch',(1,-4),(st[3],-2),(dn-2,-6),(dn+8,-2),(bw,2),(84,-6)); p.key('head_yaw',(1,-40),(10,-36),(18,14),(26,4),(st[3],-16),(bw+4,-16),(84,-30)); p.key('head_roll',(1,0),(bw-6,8),(bw+4,-9),(84,7)); p.key('shrug',(1,-15),(st[3],-13),(dn+4,0))
    ch=lambda t: (lambda q: q[3]@q[0]['chest'])(p.solve(t)); Tg=T(P0)@R(PH); pre=lambda t: p.obj(t)@T(V((0,-.235,.455+.008*math.sin(ph(t)*2))))@R(3*math.cos(ph(t))); pm=lambda t: pre(t).lerp(Tg,A.ease('io',(t-st[3]-3)/(dn-st[3]-3))) if t<dn else Tg
    lift=lambda t: V((0,0,.10*math.sin(math.pi*min(1,max(0,(t-st[3]-3)/(dn-st[3]-3)))))); pm0=pm; pm=lambda t: T(lift(t)*.6)@pm0(t); bow=P0+V((0,0,.262))
    for S,sg in(('L',1),('R',-1)): p.hands(S,(-9,p.onworld(S,pm,(-sg*0+(.0),sg*.137,.085),(0,-sg,.1),(.95,0,.2)) if False else (lambda t,Mc,S=S,sg=sg: (lambda m: p.obj(t).inverted()@A.grip(p,S,m@V((-.03*1,0,.085))+p.obj(t).to_3x3()@V((sg*.139,0,0)),p.obj(t).to_3x3()@V((-sg,0,.1)),p.obj(t).to_3x3()@V((0,-.93,.25))))(pm(t))),1),(dn+3,lambda t,Mc,S=S,sg=sg: p.obj(t).inverted()@A.handm(bow+V((-.10-.02*sg,-sg*(-.075-.012*math.sin((t-bw)*.55)*(abs(t-bw)<9)),.030+.012*math.sin((t-bw)*.7)*(abs(t-bw)<9))),(.35,-sg*(-.8) if False else (.8*sg*-1),-.4),(1,-.35*sg*-1,-.35)),7),(bw+9,lambda t,Mc,S=S,sg=sg: Mc@p.rest['chest'].inverted()@A.handm((sg*.055,-.165,p.b['chest'].head_local.z-.10),(-sg,.2,.1),(-sg*.4,-.5,.7)),9)); p.key('fist.'+S,(1,.12),(dn+2,.12),(dn+8,.35),(bw-3,.62),(bw+7,.55),(84,.4)); p.key('spread.'+S,(1,.6),(dn+8,.2))
    p.gaze=lambda t: (V((3,0,1.)) if 9<t<24 else P0+V((-.2,0,.2)) if t<dn+4 else bow); p.face(press=[(1,.7),(st[3],.6),(dn+3,.2)],browUp=[(1,.7),(20,.9),(dn,.4),(bw+10,.7)],wide=[(1,.5),(24,.6),(dn,.1)],squint=[(dn,0),(bw-4,.5),(bw+7,.3)],smile=[(1,.1),(dn+4,.3),(bw+8,.7),(84,1.)],pucker=[(bw-8,0),(bw-2,.5),(bw+6,0)]); p.key('ears',(1,14),(20,20),(dn,4),(84,-4)); p.blink(13,dn+7,bw+12); p.bake(); s.present(pm)
    L.light('AREA','key',(-.7,-.2,1.5),(.3,1.,.5),15,'#ffb468',.6); L.light('AREA','rim',(1.2,2.3,1.6),(.3,1.,.5),14,'#ffc98a',.5); L.light('AREA','moon',(-.4,2.3,1.7),(0,1.,.4),10,'#90a8ff',.6); s.move([(1,(-.95,-1.75,.62),(-.40,1.0,.50),38),(st[3],(-.42,-1.55,.58),(.22,1.0,.44),40,0,'io'),(84,(-.06,-1.02,.50),(.50,1.0,.36),44,0,'io')],shake=.22,rate=.25,fstop=4.)
def sleeper(p,mk,f=None):
    """Pip sitting beside the present and sinking onto it. f(t) 0 awake .. 1 asleep."""
    p.floor=.02; p.drape=.45; S0=mk('pip_sit')+V((.03,.10,0)); p.obj=lambda t: T(S0)@R(8); hz=p.b['hips'].head_local; p.key('hip_z',(1,.085-hz.z)); p.key('hip_pitch',(1,-6)); 
    for S,sg in(('L',1),('R',-1)): x=p.rest['foot.'+S]; p.foot[S]=lambda t,x=x,sg=sg: (T(V((sg*(.085+.02*f(t)),-.300-.012*sg,x.translation.z+.002)))@R(-10-14*f(t),'X')@R(sg*(8+14*f(t)),'Z')@x.to_3x3().to_4x4(),0.)
    p.fn('spine_side',lambda t: -36*f(t)); p.fn('hip_roll',lambda t: -7*f(t)); p.fn('spine_twist',lambda t: 10*f(t)); p.fn('head_roll',lambda t: -26*f(t)); p.fn('head_pitch',lambda t: 12*f(t)); return p
def S30(s):
    hm,mk=room(s,(.06,.12),(.65,.5),8.); si,sg_,sl_=ev('S30','sit'),ev('S30','sigh'),ev('S30','asleep'); p=s.who('PIP',1); PM=T(mk('present'))@R(PH); f=lambda t: A.ease('io',(t-34)/(sl_-34))*.92+.08*A.ease('io',(t-sl_)/14)-.05*math.exp(-((t-46)/2.2)**2); sleeper(p,mk,f); hz=p['hip_z'].k; dr=lambda t: .16*(1-A.ease('in',(t+2)/(si+2))); p.fn('hip_z',lambda t: dr(t)-.012*math.exp(-((t-si-2)/2.)**2)); ph=.0; br=lambda t: math.sin(t/24*2*math.pi*.34)
    p.key('spine_bend',(1,26),(si,20),(si+7,6),(sg_-7,-4),(sg_-1,-9),(sg_+9,14),(sl_,16),(72,17)); p.key('head_pitch',(1,10),(si+8,0),(sg_-2,-16),(sg_+8,8),(44,14),(47,-2,'out'),(sl_,14)); p.key('head_yaw',(1,20),(si+9,30),(sg_,16),(40,26),(sl_,10)); p.key('shrug',(sg_-9,0),(sg_-2,-16),(sg_+8,4),(sl_,2))
    for S,g in(('L',1),('R',-1)):
        rest=lambda t,Mc,S=S,g=g: A.handm((g*.075,-.155,.105),(-g*.2,.2,-1),(-g*.35,-1,-.1)); p.hands(S,(-9,rest,1),*(((si+10,lambda t,Mc: p.obj(t).inverted()@A.handm(PM@V((-.09,-.10,.232)),(0,0,-1),(1,.15,-.1)),12),) if S=='L' else ((sl_-12,lambda t,Mc: A.handm((.045,-.17,.10),(-.1,.2,-1),(.35,-1,-.05)),14),))); p.key('fist.'+S,(1,.25))
    p.gaze=lambda t: PM@V((0,0,.2)) if t<sg_-6 else V((mk('present').x,-1.5,.6)) if t<40 else None; lid=[(1,.12),(si+8,.10),(sg_-2,.15),(sg_+6,.45),(38,.62),(43,.92),(46.5,.35,'out'),(50,.55),(sl_-2,.93),(sl_+3,1.)]; p.key('fx_blink.L',*lid); p.key('fx_blink.R',*[(a[0]+.6,)+tuple(a[1:]) for a in lid]); p.face(smile=[(1,.8),(si+8,.9),(sg_,.4),(sg_+10,.7),(sl_,.75),(72,.8)],jaw=[(1,0),(sg_-7,.1),(sg_-1,.30),(sg_+3,.18),(sg_+10,.03),(64,.07)],pucker=[(sg_-1,0),(sg_+3,.4),(sg_+9,0)],browUp=[(1,.3),(sg_-2,.8),(sg_+9,.2),(46,.7),(sl_,.15)],browIn=[(sg_,.2),(sg_+8,.4),(sl_,.25)],puff=[(sg_+1,0),(sg_+4,.5),(sg_+9,0)]); p.key('ears',(1,2),(sg_,-4),(sl_,-20),(72,-22)); p.bake(); s.present(lambda t: PM)
    q=mk('pip_sit'); L.light('AREA','soft',(.55,-.9,1.05),q+V((.1,0,.5)),11,'#ffe0bc',.8); L.light('AREA','key',(-.7,-.35,1.25),q+V((.1,0,.4)),13,'#ffb468',.6); L.light('AREA','rim',(1.5,1.9,1.4),q+V((.1,0,.4)),12,'#ffcf90',.5); L.light('AREA','moon',(-.6,2.1,1.6),q+V((0,0,.4)),9,'#90a8ff',.6); s.move([(1,(.12,-1.02,.52),(.52,.95,.44),48),(si+4,(.14,-.98,.50),(.54,.93,.40),50,0,'io'),(72,(.26,-.78,.42),(.62,.90,.29),58,0,'io')],shake=.18,rate=.22,fstop=3.6)
def S31(s):
    su,ca,rb=ev('S31','sunrise'),ev('S31','child_appears'),1+3.35*24; hm,mk=room(s,(.12,1.),(.5,.25),11.); o=hm['ctrl']; thinbeam(.20)
    for a in [o.animation_data]:
        if a and a.action: pass
    from rail import loco as LO
    if o.animation_data and o.animation_data.action:
        for ly in o.animation_data.action.layers:
            for st in ly.strips:
                for bg in st.channelbags:
                    for fc in [x for x in bg.fcurves if 'dawn' in x.data_path]: bg.fcurves.remove(fc)
    for f_ in range(-2,s.n+3,3): o['dawn']=float(.12+.88*A.ease('io',(f_-su)/(rb-su))); o.keyframe_insert('["dawn"]',frame=f_)
    p=s.who('PIP',1); PM=T(mk('present'))@R(PH); sleeper(p,mk,lambda t: 1.); br=lambda t: math.sin(t/24*2*math.pi*.30); p.key('spine_bend',(1,17)); p.fn('spine_bend',lambda t: -2.2*br(t)); p.key('head_pitch',(1,14)); p.fn('head_pitch',lambda t: 1.6*br(t-3)); p.key('head_yaw',(1,10)); p.key('shrug',(1,2)); p.fn('shrug',lambda t: -2.5*br(t))
    p.hand['L']=lambda t,Mc: p.obj(t).inverted()@A.handm(PM@V((-.09,-.10,.232)),(0,0,-1),(1,.15,-.1)); p.hand['R']=lambda t,Mc: A.handm((.045,-.17,.10),(-.1,.2,-1),(.35,-1,-.05)); p.key('fist.L|fist.R',(1,.25)); p.key('fx_blink.L|fx_blink.R',(1,1.)); p.face(smile=[(1,.8),(rb-8,.8),(rb+8,1.05)],jaw=[(1,.07)],browIn=[(1,.25)],browUp=[(1,.15)]); p.key('ears',(1,-22),(rb,-22),(rb+3,-6,'snap'),(rb+9,-20)); p.life=0; p.bake(); s.present(lambda t: PM)
    c=s.who('CHILD',5); a,b=mk('child_hall'),mk('child'); hd=-112; ks=[(1,a,hd+20),(ca-10,a,hd+20),(ca+4,a.lerp(b,.5),hd+8),(ca+18,b+V((-.30,.10,0)),hd)]; c.obj=A.pathobj([(k,tuple(q),h) for k,q,h in ks]); c.stepf=9; d=lambda q,sg,h: tuple(q+R(h).to_3x3()@V((sg*.05,0,0)))
    c.steps('L',(0,d(a,1,hd+20),hd+20,0),(ca-1,d(a.lerp(b,.35),1,hd+12),hd+12,.05),(ca+17,d(b+V((-.28,.10,0)),1,hd),hd,.05)); c.steps('R',(0,d(a,-1,hd+20),hd+20,0),(ca+8,d(a.lerp(b,.85),-1,hd+4),hd+4,.05),(ca+25,d(b+V((-.30,.11,0)),-1,hd),hd,.02)); fr=b+V((-.02,-.42,0))
    for S,g in(('L',1),('R',-1)): c.hands(S,(-9,None,1),*(((ca+16,lambda t,Mc: Mc@c.rest['chest'].inverted()@A.handm((.03,-.13,c.b['chest'].head_local.z+.045),(-.4,.9,0),(-.6,-.1,.75)),12),) if S=='L' else ())); c.key('fist.'+S,(1,.3))
    c.gaze=lambda t: PM@V((-.1,-.1,.25)); c.key('head_pitch',(1,6),(ca+6,2),(ca+20,10),(120,12)); c.key('head_yaw',(1,-20),(ca+4,-16),(ca+20,-4)); c.key('head_roll',(ca+14,0),(ca+30,-9)); c.key('spine_bend',(1,4),(ca+22,9)); c.face(jaw=[(ca,.05),(ca+10,.40,'out'),(ca+26,.10)],wide=[(ca-4,0),(ca+8,.8),(ca+30,.2)],browUp=[(ca-4,.1),(ca+8,1.),(ca+30,.6)],smile=[(ca+12,0),(120,.12)]); c.blink(ca+3,ca+30,ca+62); c.bake()
    L.light('AREA','kid',(1.9,-1.1,1.5),b+V((0,0,.7)),12,'#ffcf98',.6); dk=L.light('AREA','key',(-.7,-.35,1.25),mk('pip_sit')+V((.1,0,.4)),13,'#ffb468',.6)
    for f_,e in((1,13),(rb,7)): dk.data.energy=e; dk.data.keyframe_insert('energy',frame=f_)
    s.move([(1,(.24,-.82,.43),(.61,.92,.30),54),(20,(.16,-1.10,.50),(.62,.95,.33),50,0,'spline'),(62,(-.36,-2.45,.94),(.92,1.0,.58),35,0,'spline'),(120,(-.92,-3.45,1.24),(1.18,1.0,.80),28.5,0,'spline')],shake=.18,rate=.2)
