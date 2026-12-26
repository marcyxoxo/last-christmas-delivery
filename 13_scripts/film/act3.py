"""ACT III, beneath the ice: S14-S19."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
from film.core import *
from film.act1 import chestpos, carry, steam
from deep import sub as SB, deep as DP, icestation as IC
from peaks import harbour as HB
from real import worlds as RW, kit as RK
V=Vector; T=Matrix.Translation; R=lambda a,ax='Z': Matrix.Rotation(D(a),4,ax)
def clearglass():
    """Clear the sea-green tint of the submarine's panes for close-ups through the window."""
    for m in bpy.data.materials:
        if m.name.startswith('DEEP_glass'):
            for n in m.node_tree.nodes:
                if n.type=='BSDF_TRANSPARENT' and not n.inputs[0].is_linked: n.inputs[0].default_value=(.95,.985,.975,1)
def softice(): pass   # now part of worlds.under
def pkeys(*k):
    """World matrix path for the present: (frame, (x,y,z), heading, tilt[, ease])."""
    c,h,q=A.Ch(),A.Ch(),A.Ch(); c.k=[(a[0],np.array(a[1],float),a[4] if len(a)>4 else 'io') for a in k]; h.k=[(a[0],a[2],a[4] if len(a)>4 else 'io') for a in k]; q.k=[(a[0],a[3],a[4] if len(a)>4 else 'io') for a in k]; return lambda t: T(V(c(t)))@R(h(t))@R(q(t),'X')
def breath(s,p,times,c=None):
    """Small clouds of breath in cold air."""
    if s.mode=='gray': return
    for i,t0 in enumerate(times): m=p.solve(t0); q=m[3]@m[0]['head']@p.rest['head'].inverted(); at=q@V((0,-.17*p.h,p.b['head'].head_local.z+.045*p.h)); d=(q.to_3x3()@V((0,-1,.1))).normalized(); steam_puffs(s,at,d,t0,i)
def steam_puffs(s,at,d,t0,seed,n=5,size=.085,life=22,a0=.35):
    m=bpy.data.materials.get('LCD_steam')
    if not m: steam(s,(0,0,-90),1); m=bpy.data.materials['LCD_steam']
    from chars.parts import ball
    me=bpy.data.meshes.get('puff'); rg=np.random.default_rng(seed)
    for j in range(n):
        o=bpy.data.objects.new('br',me); C.link(o); b=t0+j*1.2; v=d*rg.uniform(.25,.45)+V(rg.normal(0,.05,3)); r0=size*rg.uniform(.7,1.2); o.rotation_euler=rg.uniform(0,6,3)
        for k in(0,.15,.4,.7,1.): t=b+k*life; o.location=at+v*(1-(1-k)**2)*life/24+V((0,0,.10*k)); o.scale=(r0*(.35+1.7*k),)*3; a=a0*min(1,k*7)*(1-k)**1.3; o.color=(a,a,a,1); [o.keyframe_insert(q,frame=float(t)) for q in('location','scale','color')]
# ---------------------------------------------------------------- S14
def S14(s):
    h=HB.load(); HB.world(); sb=SB.load(ice=True); sb['root'].location=h['MARK_sub_origin'].location; ho,hc=ev('S14','handover'),ev('S14','hatch_clang'); r=sb['root']; r['hatch']=1.; [SB.key(r,'hatch',[(1,1.),(hc-13,1.),(hc,0.)])]
    if s.mode!='gray': HB.snowfall(s.cam)
    c0=V((2.35,2.1,0)); p=s.who('PIP'); q=s.who('SAILOR_A',4); base=V((1.76,2.1,2.57)); p.obj=A.pathobj([(1,(1.70,2.1,2.57),90),(ho-12,(1.70,2.1,2.57),90),(ho-3,(1.78,2.1,2.57),90),(ho+16,(1.74,2.1,2.57),90),(ho+27,(1.98,2.1,2.66),78),(ho+38,(2.28,2.12,2.38),60),(ho+50,(2.35,2.12,1.45),50),(97,(2.35,2.12,1.2),50)]); q.obj=A.pathobj([(1,(2.40,2.1,1.62),-90),(ho+9,(2.40,2.1,1.66),-90),(ho+26,(2.44,2.1,.70),-90,'in')])
    pm=pkeys((1,(1.955,2.1,3.03),90,4),(ho-13,(1.955,2.1,3.04),90,4),(ho-2,(2.075,2.1,3.03),90,-3),(ho+4,(2.085,2.1,3.02),90,-2),(ho+13,(2.16,2.1,2.92),90,5),(ho+26,(2.20,2.1,1.95),90,8,'in'),(97,(2.2,2.1,1.6),90,8))
    for S,sg in(('L',1),('R',-1)):
        gp=p.onworld(S,pm,(sg*.137,-.02,.10),(-sg,0,.1),(0,-.95,.2)); p.hands(S,(-9,gp,1),(ho+5,lambda t,Mc,S=S,sg=sg: A.handm((sg*.12,-.27,.60),(-sg*.6,0,-.7),(0,-1,.15)),6),(ho+13,None,9),(ho+20,lambda t,Mc,S=S,sg=sg: p.obj(t).inverted()@A.handm(V((2.35-.38*(sg>0),2.1+.26*(-sg if sg<0 else -1),2.70)),(0,0,-1),(.5,.3 if sg>0 else -.3,0)),7))
        gq=q.onworld(S,pm,(-sg*.140,.03,.045),(sg,0,.35),(0,.95,.1)); q.hands(S,(-9,lambda t,Mc,S=S,sg=sg: A.handm((sg*.20,-.42,1.12),(-sg*.7,0,.7),(0,-1,.12)),1),(ho-9,gq,9)); p.key('fist.'+S,(1,.12),(ho+4,.12),(ho+8,.0),(ho+18,.25)); q.key('fist.'+S,(1,.05),(ho-3,.05),(ho,.2)); p.key('spread.'+S,(1,.6)); q.key('spread.'+S,(1,.7))
    p.stepf=9; p.steps('L',(0,(1.70,2.15,2.57),90,0),(ho-3,(1.80,2.16,2.57),90,.03),(ho+23,(1.99,2.17,2.66),90,.10),(ho+36,(2.24,2.18,2.30),60,.06),(ho+52,(2.33,2.17,1.45),50,0)); p.steps('R',(0,(1.68,2.04,2.57),92,0),(ho+31,(2.10,2.03,2.66),80,.12),(ho+45,(2.35,2.05,1.75),50,.02),(ho+58,(2.36,2.06,1.4),50,0))
    q.steps('L',(0,(2.42,2.0,1.60),-90,0)); q.steps('R',(0,(2.42,2.22,1.60),-90,0)); [q.foot.__setitem__(S,(lambda S: lambda t: (q.rest['foot.'+S].copy(),0.))(S)) for S in 'LR']
    p.key('spine_bend',(1,2),(ho-12,0),(ho-2,17),(ho+6,20),(ho+15,4),(ho+30,26),(97,10)); p.key('head_pitch',(1,8),(ho-13,-2),(ho-3,4),(ho+8,16),(ho+20,20),(97,10)); p.key('head_yaw',(1,-14),(ho-13,-6),(ho,0),(ho+22,-10)); p.key('hip_z',(1,0),(ho-2,-.02),(ho+14,0),(ho+24,-.05),(ho+40,-.03)); Hq=lambda t: q.obj(t)@V((0,-.12,1.36)); Hp=lambda t: p.obj(t)@V((0,-.12,.86)); p.gaze=lambda t: pm(t)@V((0,0,.1)) if t<ho-13 or ho+3<t<ho+30 else Hq(t); q.gaze=lambda t: Hp(t) if t<ho-5 or ho+5<t<ho+13 else pm(t)@V((0,0,.1))
    p.face(browIn=[(1,.35),(ho-4,.8),(ho+10,1.),(ho+24,.4)],browUp=[(1,.3),(ho,.6)],smile=[(1,.2),(ho-8,.3),(ho+6,.1),(ho+16,.4)],press=[(1,.1),(ho,.5),(ho+14,.1)],wide=[(1,.2),(ho+6,.6),(ho+20,.2)]); p.key('ears',(1,0),(ho+6,-14),(ho+18,6)); p.blink(9,ho+17)
    q.key('spine_bend',(1,8),(ho-9,10),(ho-1,24),(ho+13,0),(97,12)); q.key('head_pitch',(1,-14),(ho-1,-12),(ho+6,-2),(ho+12,-14),(ho+22,10)); q.face(smile=[(1,.5),(ho+3,.7),(ho+10,1.1)],browUp=[(1,.3),(ho-6,.7),(ho+8,.4)],jaw=[(1,.05),(ho-12,.05),(ho-9,.35),(ho-6,.10),(ho-2,.30),(ho+2,.05)],squint=[(1,.2),(ho+9,.8)]); q.blink(6,ho+8); p.wind=q.wind=lambda t,x: V((-1.4,.3,0)); breath(s,p,(5,ho-8,ho+20)); breath(s,q,(12,ho+2)); p.bake(); q.bake(); s.present(pm)
    L.light('AREA','key',(.9,.3,4.6),(2.0,2.1,3.0),46,'#ffc07a',.7); L.light('AREA','rim',(3.6,4.4,4.6),(2.0,2.1,3.0),70,'#7fb0e8',1.); L.light('POINT','hatchglow',(2.35,2.1,2.3),power=12,col='#ffb05a',size=.2); ln=V(h['MARK_lantern'].location)+V((0,0,-.15))
    s.move([(1,(1.05,-5.7,4.22),(1.02,-3.0,3.62),50,0,'io',ln),(12,(1.10,-5.5,4.12),(1.30,0,3.2),50,0,'io',ln),(24,(1.18,-5.0,3.98),(1.90,2.1,3.04),52,0,'io',(2.0,2.1,3.1)),(96,(1.42,-3.3,3.62),(2.06,2.1,2.96),54,0,'io',(2.05,2.1,3.0))],shake=.3,fstop=2.2)
# ---------------------------------------------------------------- S15
def subint(s,walls=(),light=True):
    b=SB.load(exterior=False,interior=True,light=light); [SB.wall(w,False) for w in walls]; SB.key(b['int'],'t',[(-24,0.),(s.n+6,(s.n+30)/24)],'LINEAR') if 't' in b['int'] else None; return b
def S15(s):
    b=subint(s,('BACK',)); L.world('#3fb0c4','#1b7188','#06303f',.55); it=b['int']; hits=[ev('S15','valve_turn',k) for k in range(3)]; st=ev('S15','strap'); ang=lambda t: sum(.17*A.ease('io',(t-h+4)/8) for h in hits); [ (it.__setitem__('valve',float(ang(f))),it.keyframe_insert('["valve"]',frame=f)) for f in range(-2,s.n+4)]
    mk=lambda n: b['marks']['MARK_'+n].matrix_world.translation.copy(); bpy.context.scene.frame_set(-2); a0=mk('valve_hand_L'); it['valve']=.05; 
    for f_ in(0,): bpy.context.scene.frame_set(int(hits[0]+4)); a1=mk('valve_hand_L')
    ce=V((1.04,-2.33,1.28)); an=lambda q: math.atan2(q.z-ce.z,q.y-ce.y); sgn=1 if ((an(a1)-an(a0)+math.pi)%(2*math.pi)-math.pi)>0 else -1; rad=.36; C.log('valve sign',sgn,'moved',round(math.degrees(an(a1)-an(a0))))
    c=s.who('CAPTAIN',2); l=s.who('SAILOR_B',3); o=s.who('SAILOR_A',4); p=s.who('PIP',1); sway=lambda t: 2.2*math.sin(t*.105+.4)
    for q in(c,l,o,p): q.fn('spine_side',lambda t: -.8*sway(t)); q.fn('hip_x',lambda t,q=q: .010*q.h*math.sin(t*.105+.4))
    # captain at the wheel
    c.place((0,-3.60,0),0); wh=V((0,-4.06,1.18)); wa=lambda t: D(-14+30*A.ease('io',(t-20)/26)); it['helm']=0.; [(it.__setitem__('helm',float(wa(f)/(2*math.pi))),it.keyframe_insert('["helm"]',frame=f)) for f in range(-2,s.n+4,2)]
    for S,sg in(('L',1),('R',-1)): c.hand[S]=lambda t,Mc,S=S,sg=sg: c.obj(t).inverted()@A.grip(c,S,wh+V((sg*.34*math.cos(D(32)-0*sg)+0,0,0)).lerp(wh+V((.34*math.cos((D(32) if sg>0 else D(148))+wa(t)),0,.34*math.sin((D(32) if sg>0 else D(148))+wa(t)))),1.),(0,-1,-.15),(-sg*.25,-.25,1),deep=.62,off=.03); c.key('fist.'+S,(1,.8))
    c.key('spine_bend',(1,5)); c.key('head_yaw',(1,-20),(24,-24),(38,52),(60,58),(72,20)); c.key('head_pitch',(1,-4),(40,2)); c.key('spine_twist',(1,-6),(46,10)); c.face(squint=[(1,.35)],browMad=[(1,.25),(44,.5)],smile=[(1,.1),(50,.35)],jaw=[(38,0),(42,.35),(46,.08),(50,.30),(55,0)]); c.blink(16,52)
    # lanky sailor hauls the valve
    l.place((.60,-2.33,0),90)
    for S,b0 in(('L',D(25)),('R',D(155))):
        base=math.pi-b0 if True else b0
        def f(t,Mc,S=S,base=base):
            k=0.; 
            for h in hits:
                if t>=h-4: k=A.ease('io',(t-h+4)/8) if t<h+5 else 1-A.ease('io',(t-h-5)/6)
            q=base+sgn*D(61)*(k-.5); y=ce.y+rad*math.cos(q); z=ce.z+rad*math.sin(q); lift=.05*math.sin(math.pi*min(1,max(0,min((t-h-5)/6 for h in hits if t>=h-4) if any(t>=h-4 for h in hits) else 0))); return l.obj(t).inverted()@A.grip(l,S,(ce.x-.02-lift,y,z),(1,0,-.1),(.30,-math.sin(q)*(1 if S=='L' else 1)*0+.0,1.),deep=.62,off=.03)
        l.hand[S]=f; l.key('fist.'+S,(1,.85))
    pull=lambda t: sum(math.exp(-((t-h)/3.2)**2) for h in hits); l.fn('spine_twist',lambda t: 20*sgn*(pull(t)-.4)); l.fn('spine_bend',lambda t: 10+10*pull(t)); l.fn('hip_z',lambda t: -.05-.05*pull(t)); l.fn('hip_x',lambda t: .05*sgn*(pull(t)-.5)); l.fn('head_pitch',lambda t: 4-8*pull(t)); l.key('head_yaw',(1,0),(hits[2]+6,0),(hits[2]+13,-58,'out'),(72,-60)); l.face(press=[(1,.4)],smile=[(hits[2]+6,0),(hits[2]+14,1.)],browUp=[(hits[2]+5,.1),(hits[2]+12,.8)]); [l.face(squint=[(h-4,.2),(h,.9),(h+5,.2)],stretch=[(h-4,0),(h,.6),(h+5,0)]) for h in hits]; l.blink(hits[2]+9)
    # stout sailor straps the present in
    o.place((-.66,-2.50,0),-90); rk=V((-1.33,-2.52,1.03)); pm=lambda t: T(V((-1.10,-2.52,1.09)).lerp(rk+V((0,0,.005)),A.ease('out',(t-2)/12)))@R(-90); SB.key(it,'strap',[(1,0.),(st-12,.0),(st,1.)])
    for S,sg in(('L',1),('R',-1)):
        o.hands(S,(-9,o.onworld(S,pm,(sg*.140,-.02 if sg else 0,.06),(-sg,0,.2),(0,-.9,.1)),1),(16,lambda t,Mc,S=S,sg=sg: o.obj(t).inverted()@A.handm(rk+V((.17,-sg*(.17+.02*math.sin(t*.5)),.30)),(-.5,sg*.6,-.4),(-1,0,-.25)),7),(st-10,lambda t,Mc,S=S,sg=sg: o.obj(t).inverted()@A.handm(rk+V((.20-.05*A.ease('io',(t-st+8)/8),-sg*.09,.27-.12*A.ease('io',(t-st+8)/8))),(-.6,sg*.4,-.6),(-1,sg*.3,-.2)),6),(st+4,lambda t,Mc,S=S,sg=sg: o.obj(t).inverted()@A.handm(rk+V((.19,-sg*.12 if sg<0 else -.30,.235+(.05*abs(math.sin((t-st)*.55)) if sg<0 else .1))),(0,0,-1),(-1,0,-.05)),5)); o.key('fist.'+S,(1,.15),(20,.5),(st+4,.5),(st+8,.1))
    o.key('spine_bend',(1,18),(16,12),(st-3,22),(st+6,12)); o.key('head_pitch',(1,14),(st,16),(st+8,2)); o.key('head_yaw',(1,0),(st+5,0),(st+12,48,'out')); o.face(press=[(1,.3),(st-4,.8),(st+3,0)],smile=[(st+2,.1),(st+9,1.1)],squint=[(1,.2),(st-3,.6),(st+10,.6)]); o.blink(12,st+7); s.present(pm)
    # Pip gapes
    p.place((-.02,-1.42,0),152); p.gaze=None; p.key('head_yaw',(1,-46),(18,-40),(34,28,'io'),(54,40),(72,8)); p.key('head_pitch',(1,-20),(20,-16),(36,-24),(56,-8),(72,-14)); p.key('spine_twist',(1,-16),(34,14),(72,4)); p.key('spine_bend',(1,-6)); p.fn('hip_z',lambda t: -.006+.006*math.sin(t*.21)); p.face(jaw=[(1,.35),(30,.45),(60,.25)],wide=[(1,.8)],browUp=[(1,1.)],smile=[(1,.3),(50,.5),(72,.9)]); p.key('ears',(1,10),(34,14)); p.blink(25,58)
    for S,sg in(('L',1),('R',-1)): p.hand[S]=lambda t,Mc,S=S,sg=sg: Mc@p.rest['chest'].inverted()@A.handm((sg*.085,-.20,p.b['chest'].head_local.z-.05),(-sg*.6,.8,.1),(-sg*.7,-.2,.75)); p.key('fist.'+S,(1,.55))
    [q.bake(springs=q is p) for q in(c,l,o,p)]; L.light('AREA','k',(-.9,-.6,2.1),(0,-2.6,1.1),26,'#ffc483',.6); L.light('AREA','k2',(.9,-1.0,1.9),(-.6,-2.4,1.2),12,'#ffb468',.5)
    s.move([(1,(.42,.62,1.40),(.42,-2.6,1.22),25),(26,(.34,.50,1.36),(.30,-2.6,1.20),26,0,'io'),(50,(.20,.28,1.32),(-.42,-2.45,1.10),29,0,'spline'),(72,(.12,.14,1.30),(-.58,-2.40,1.08),31,0,'out')],shake=.35,fstop=5.)
# ---------------------------------------------------------------- S16 S17
def S16(s):
    b=SB.load(ice=False); h=RW.under('open'); l0,t0,ln,l1,t1,_=DP.shot(16,b['root'],h); softice(); SB.run_prop(b,-10,s.n+10,5.); DP.sub_lights(b['root']); [DP.bubbles_at(b['marks']['MARK_'+m],120,wind=(-2.6,0,0),name='bb'+m) for m in('vent_L32','vent_R32','vent_R59')]
    s.expo=.55; s.move([(1,l0,t0,ln+9),(72,l1,t1,ln+11,0,'lin')],shake=.35,rate=.2)
def S17(s):
    b=SB.load(ice=False); h=RW.under('cave',whale=False,haze=.026,col='#12506e'); l0,t0,ln,l1,t1,_=DP.shot(17,b['root'],h); SB.run_prop(b,-10,s.n+10,4.); DP.sub_lights(b['root'],cave=True); s.move([(1,l0,t0,ln),(60,l1,t1,ln+2,0,'lin')],shake=.3,rate=.2)
# ---------------------------------------------------------------- S18
def S18(s):
    b=SB.load(interior=True,ice=False); r=b['root']; h=RW.under('open',haze=.018,fish=False); clearglass(); DP.shot(18,r,h); c1,c2=46,84; SB.key(b['int'],'t',[(-24,0.),(130,6.4)],'LINEAR') if 't' in b['int'] else None; X=T(V((0,0,-12)))@R(90)@T(V((0,0,-1.6))); hw=h['whale']; hw['wide']=.25
    p=s.who('PIP',1); p.obj=lambda t: X@T(V((-1.44-.13*A.ease('io',(t-4)/20),-.60,.44)))@R(-90); th=p.b['thigh.L'].length
    for S,sg in(('L',1),('R',-1)): x=p.rest['foot.'+S]; p.foot[S]=lambda t,x=x,sg=sg: (T(V((sg*.055,.165,.055)))@R(78,'X')@x.to_3x3().to_4x4(),0.); p.hands(S,(-9,lambda t,Mc,S=S,sg=sg: Mc@p.rest['chest'].inverted()@A.handm((sg*.12,-.20,p.b['chest'].head_local.z-.02),(-sg*.5,-.7,-.2),(-sg*.3,-.3,.9)),1),(8+3*(sg>0),lambda t,Mc,S=S,sg=sg: p.obj(t).inverted()@X@A.handm(V((-1.862,-.60+sg*.165,.93+.01*sg)),(-1,0,0),(0,sg*.18,1)),10)); p.key('fist.'+S,(1,.3),(16,.0)); p.key('spread.'+S,(1,.4),(16,1.1))
    p.key('hip_z',(1,-.155)); p.key('hip_y',(1,.0)); p.key('spine_bend',(1,4),(24,15),(70,17),(96,10)); p.key('head_pitch',(1,-4),(24,-12),(60,-13),(96,-8)); p.key('head_roll',(1,-4),(40,3),(66,-6),(108,5)); we=lambda t: h['marks'].get('eye'); 
    ey=lambda t: V((np.interp(t,[1,62,84,120],[-6.9,.6,1.15,4.8]),-3.6,-12.3)); p.gaze=lambda t: ey(t) if t<96 else ey(t)+V((0,0,.1)); op=ev('S18','breath_out')
    p.face(wide=[(1,.2),(20,.7),(50,1.),(op,.6),(108,.2)],browUp=[(1,.3),(22,.8),(56,1.),(op+4,.6)],browIn=[(1,.1),(40,.5),(op,.6),(108,.2)],jaw=[(1,.05),(26,.32),(op-6,.34),(op,.18),(op+8,.08)],pucker=[(op-4,0),(op+1,.55,'out'),(op+9,0)],smile=[(1,.05),(op+3,.1),(op+14,.85),(108,.95)],puff=[(op-8,0),(op-3,.2),(op+3,0)]); p.key('ears',(1,-4),(30,12),(70,16),(op,6),(108,8)); p.fn('shrug',lambda t: -5*A.ease('io',(t-30)/20)*(1-A.ease('io',(t-op)/8))); p.blink(14,c2+6); p.bake()
    # light: the whale's shadow crosses his face, window glow stays warm behind him
    w=X@V((-1.9,-.6,1.12)); L.light('AREA','inside',X@V((-.5,-.05,2.0)),X@V((-1.6,-.6,1.05)),20,'#ffbe80',.4); L.light('AREA','insideR',X@V((-.75,-1.4,1.75)),X@V((-1.6,-.6,1.05)),15,'#ffa860',.4); se=L.light('AREA','sea',w+V((.25,-1.35,.75)),w+V((0,.3,-.1)),30,'#c2ece6',1.0); se.visible_glossy=False; se.visible_camera=False
    for f,e in((1,30),(24,30),(44,11),(80,12),(c2+2,20),(108,34)): se.data.energy=e; se.data.keyframe_insert('energy',frame=f)
    pf=X@V((-1.62,-.60,1.10)); s.cuts=[c1,c2]
    s.move([(1,(.10,-4.5,-12.55),w+V((0,.1,-.06)),42),(c1-1,(.42,-3.75,-12.50),w+V((0,.1,-.05)),46,0,'io'),(c1,(.02,.10,-12.02),(.70,-2.6,-12.38),30,0,'hold'),(c2-1,(.08,-.08,-12.05),(.74,-2.6,-12.36),33,0,'io'),(c2,(.16,-3.15,-12.60),pf+V((0,-.05,.0)),62,0,'hold',pf),(108,(.24,-2.98,-12.58),pf+V((0,-.05,.01)),66,0,'io',pf)],shake=.25,rate=.22,fstop=4.5)
# ---------------------------------------------------------------- S19
def S19(s):
    from real import worlds as RW
    h=RW.icestation(s,view=55,auro=.8); b=SB.load(ice=True); IC.surface(h,b['root'],1,s.n+4); b['root']['lights']=1.
    from real import fx as FX
    from film import crash as CR
    for o in bpy.data.objects:
        if o.name.startswith(('ICE_puffs','ICE_mist')): o.hide_render=True
    m0=h['marks']['MARK_sub_surface'].matrix_world.translation; rg=np.random.default_rng(6); tb=9; N=9
    def ky(i): # the sheet heaves, spray climbs along the hull, falls back and drains into the hole
        x=-6.5+13.*(i+.5)/N; y=(-1.8 if i%2 else 1.9); t=tb+i%3*1.6; k=.8+.35*math.sin(i*2.1); return [(t-1,(m0.x+x,m0.y+y,-.8),.05,0),(t+3,(m0.x+x*1.05,m0.y+y*1.3,1.1*k),3.4*k,.15),(t+10,(m0.x+x*1.15,m0.y+y*1.8,2.1*k),6.2*k,.4),(t+24,(m0.x+x*1.25,m0.y+y*2.3,.6*k),7.4*k,.7),(t+44,(m0.x+x*1.3,m0.y+y*2.6,-2.6),6.8*k,.9)]
    FX.rolling([(1+(i*3)%10,i*1.3,.9) for i in range(N)],ky,.27,name='SURF'); im=CR.iceblock(bpy.data.materials.new('fx_ice3')); ch=FX.chunks('icesurf',im,8,4,.10,.55,.40); n=1300; px=rg.uniform(-7,7,n); sd=rg.choice([-1,1],n); FX.ballistic('icefly',ch,np.c_[m0.x+px,m0.y+sd*rg.uniform(.3,2.4,n),np.full(n,.1)],np.c_[rg.normal(.5,1.6,n),sd*rg.gamma(2.5,1.1,n),rg.gamma(4.,1.55,n)],tb+rg.gamma(1.5,2.4,n),rg.uniform(1.4,2.6,n),FX.pieces(rg,n,.03,.5,1.6),floor=.04,spin=5); n=26000; px=rg.uniform(-7,7,n); sd=rg.choice([-1,1],n); FX.ballistic('spray',CR.part_(CR.dropmat()),np.c_[m0.x+px,m0.y+sd*rg.uniform(.6,2.2,n),np.zeros(n)],np.c_[rg.normal(.4,1.4,n),sd*rg.gamma(2.2,1.0,n),rg.gamma(4.5,1.5,n)],tb+rg.gamma(1.8,3.6,n),rg.uniform(.9,2.,n),FX.pieces(rg,n,.004,.024,1.8),floor=-.1,drag=.3,spin=0)
    s.move([(1,(-22,-7,1.35),(-11.8,8,1.6),29),(60,(-20.4,-5.6,1.45),(-11.2,8,2.0),31,0,'out')],shake=lambda t: .4+2.*math.exp(-max(0,t-9)/10)*(t>8),rate=1.)
