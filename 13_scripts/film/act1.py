"""ACT I, the forgotten present: S01-S07."""
import bpy, math, json, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
from film.core import *
from rail import workshop as WS, loco as LO
V=Vector; T=Matrix.Translation; R=lambda a,ax='Z': Matrix.Rotation(D(a),4,ax)
def chestpos(p,x=0,y=-.225,z=-.055): return p.rest['chest'].inverted()@T(V((x,y,p.b['chest'].head_local.z+z*p.h)))
def carry(p,hold,frames=None,fist=.12,wide=.137,z=.085):
    """Both hands on the present; hold(t, chest matrix) -> present matrix in character space."""
    for S,sg in(('L',1),('R',-1)): p.hand[S]=lambda t,Mc,S=S,sg=sg: hold(t,Mc)@A.grip(p,S,(sg*wide,-.02,z),(-sg,0,.12),(0,-.9,.25)); p.key('fist.'+S,(1,fist)); p.key('spread.'+S,(1,.6))
    return lambda t: (lambda q: q[3]@hold(t,q[0]['chest']))(p.solve(t))
def elfcrew(s,w,skip=(),only=None,seed=0,near=()):
    """The working crowd: four rigs with loops, instanced over the marks; walkers get paths of their own."""
    kinds=['ELF_A','ELF_B','ELF_C','ELF_D']; rg=np.random.default_rng(5+seed); jobs={'wrap':[],'conveyor':[],'lift':[],'sort':[],'carry':[]}; [jobs[e['job']].append(e) for e in w['elves']+[dict(q,name='x') for q in json.load(open(C.path('09_cameras','crowd.json')))] if e['name'].split('.')[0] not in skip and (only is None or only(e))]; root={}
    stat=[e for k in('wrap','conveyor','lift','sort') for e in jobs[k]]; groups={}
    for i,e in enumerate(stat): groups.setdefault((kinds[i%4],'bench' if e['job'] in('wrap','sort') else 'heavy'),[]).append(e)
    use=[k for k in groups][:6 if s.mode!='gray' else 4]; src={}
    for i,(kd,jb) in enumerate(use):
        p=s.who(kd,seed=20+i,copy=kd+jb,lo=True); src[(kd,jb)]=p.r; w0=2*math.pi/(26 if jb=='bench' else 38); ph=i*1.3; h=.52; p.fn('spine_bend',lambda t,w0=w0,ph=ph: 12+5*math.sin(w0*t+ph)); p.fn('spine_twist',lambda t,w0=w0,ph=ph,a=(16 if jb=='bench' else 30): a*math.sin(w0*t*.5+ph)); p.fn('head_pitch',lambda t,ph=ph: 8+4*math.sin(t*.11+ph)); p.fn('head_yaw',lambda t,ph=ph: 14*math.sin(t*.06+ph)); p.fn('hip_x',lambda t,w0=w0,ph=ph: .02*math.sin(w0*t*.5+ph)); p.fn('hip_z',lambda t: -.014)
        for S,sg in(('L',1),('R',-1)):
            f=(lambda t,Mc,S=S,sg=sg,w0=w0,ph=ph: A.handm((sg*(.13+.05*math.sin(w0*t+ph+sg)),-.27-.05*math.cos(w0*t+ph+sg*.8),.50+.05*max(0,math.sin(w0*t+ph+sg*1.6))),(-sg*.5,0,-1),(-sg*.35,-1,-.1))) if jb=='bench' else (lambda t,Mc,S=S,sg=sg,w0=w0,ph=ph: A.handm((sg*.13+.16*math.sin(w0*t*.5+ph),-.26,.52+.20*max(0,math.sin(w0*t*.5+ph+.6))),(-sg,0,.1),(0,-1,.1)))
            p.hand[S]=f; p.key('fist.'+S,(1,.35))
        p.blink(int(rg.integers(5,60))); p.bake(springs=False)
    cols={}
    for (kd,jb),r in src.items(): c=r.users_collection[0]; bpy.context.scene.collection.children.unlink(c); cols[(kd,jb)]=c
    keys=list(cols)
    for i,e in enumerate(stat): c=cols[(kinds[i%4],'bench' if e['job'] in('wrap','sort') else 'heavy')] if (kinds[i%4],'bench' if e['job'] in('wrap','sort') else 'heavy') in cols else cols[keys[i%len(keys)]]; o=bpy.data.objects.new('crew%d'%i,None); o.instance_type='COLLECTION'; o.instance_collection=c; o.location=e['loc']; o.rotation_euler=(0,0,e['rot']); o.scale=(float(rg.uniform(.90,1.10)),)*3; C.link(o)
    walk=[]
    for i,kd in enumerate(('ELF_C','ELF_B','ELF_A')):
        p=s.who(kd,seed=40+i,copy=kd+'walk',lo=True); p.loco([(0,1.6,0),(0,-9,0)],.95,.78,duty=.60,lift=.045,run=False,bob=.010,lean=-3,sway=.018,twist=6,phase=.3*i,width=.05); hold=lambda t,Mc,p=p: Mc@chestpos(p,0,-.24,-.10)@R(3*math.sin(t*.2)); wm=carry(p,hold,wide=.14); p.bake(springs=False); c=p.r.users_collection[0]; bx=giftbox('wg%d'%i,(.28,.26,.24),(('#d8c79f','#a03a2c'),('#2f6f73','#c9a24a'),('#6a4f86','#e6d6a8'))[i],c); PR.follow(bx,wm,-1,s.f1+2); bpy.context.scene.collection.children.unlink(c); walk.append(c)
    for i,e in enumerate(jobs['carry']): o=bpy.data.objects.new('walker%d'%i,None); o.instance_type='COLLECTION'; o.instance_collection=walk[i%len(walk)]; o.location=e['loc']; o.rotation_euler=(0,0,e['rot']); o.scale=(float(rg.uniform(.92,1.08)),)*3; C.link(o)
def giftbox(n,sz,cols,c=None):
    x,y,z=sz; a=M.paint('LCD_g_'+cols[0],cols[0],stroke=16,kind='paper',rough=.4,coat=.2,space='object',edge=.5); b=M.paint('LCD_r_'+cols[1],cols[1],stroke=26,rough=.35,metal=.2,sheen=.4); F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; bx=lambda nm,x,y,z,m,bv: C.mesh(nm,[(i*x/2,j*y/2,(k+1)*z/2) for i in(-1,1) for j in(-1,1) for k in(-1,1)],F,c,m,bevel=bv); o=bx(n,x,y,z,a,.006); q=[bx(n+'r1',x+.004,.035,z+.004,b,.001),bx(n+'r2',.035,y+.004,z+.005,b,.001)]; [setattr(k,'parent',o) for k in q]; return o
def pipbench(s,w,seed=1):
    p=s.who('PIP',seed); m=V(w['marks']['MARK_pip_bench'].location); m.y=.50; p.place(m,0); return p,m
def stamping(s,p,base,hits,stop):
    """Right hand stamps on the beat with anticipation and recoil; left hand feeds the tags."""
    st=V((-.115,.185,.632))-base; z=lambda t: (lambda d: min(1,max(0,d))) (0)
    def lift(t):
        if t>stop: return .5
        n=[h for h in hits if h>=t-2.5]; 
        if not n: return .75
        d=n[0]-t
        return 0. if -2.5<=d<=0 and d>-1.2 else (min(1,(-d-1.2)/1.3)*.6 if d<0 else min(1.,(d/2.2)**2) if d<2.2 else min(1,.6+.4*math.sin(min(d,8)/8*math.pi)))
    p.hand['R']=lambda t,Mc: A.handm(st+V((-.012*lift(t),.075+.02*lift(t),.0875+.150*lift(t))),(.15,.05,-1),(.10,-1,-.15-.30*lift(t))); p.key('fist.R',(1,.75)); 
    def push(t):   # the left hand slides the next tag under the stamp and goes back for another
        u=0.
        for h in hits: u=max(u,A.ease('io',(t-h+8)/5)*(1-A.ease('io',(t-h-1)/4)))
        return u
    p.hand['L']=lambda t,Mc: A.handm((.150-.120*push(t),-.235-.012*push(t),.598+.008*math.sin(math.pi*push(t))),(-.10,.05,-1),(-.42,-1,-.04)); tagfeed(s,hits)
    p.key('fist.L',(1,.16)); return lift
def tagfeed(s,hits,top=.62,at=(-.104,.204)):
    """Cream paper tags: pushed under the stamp, printed with a red star on the hit, flicked onto the finished pile."""
    pm=bpy.data.materials.new('fx_tagpaper'); t_=bpy.data.materials['fx_tagpaper']; from real import kit as RK; k_=RK.begin(t_); b_=k_.n('ShaderNodeBsdfPrincipled',{'Base Color':(.86,.80,.66,1),'Roughness':.75}); k_.L.new(b_.outputs[0],k_.n('ShaderNodeOutputMaterial').inputs[0]); ink=M.paint('LCD_starink','#b3121c','#6d0a14','#e0444a',stroke=60,var=.25,rough=.55,bump=.02,space='rest'); rg=np.random.default_rng(8); a=.038; b=.025; c=.010; out=[(-a,-b+c),(-a+c,-b),(a,-b),(a,b),(-a+c,b),(-a,b-c)]; st=[(math.sin(math.pi*i/5)*(.017 if i%2==0 else .0072),math.cos(math.pi*i/5)*(.017 if i%2==0 else .0072)) for i in range(10)]
    for k,h in enumerate(hits):
        o=C.mesh('tag%d'%k,[(x,y,z) for z in(0,.0022) for x,y in out],[tuple(range(6))[::-1],tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],mat=pm,smooth=30); m=C.mesh('star%d'%k,[(x+.006,y,.0027) for x,y in st],[tuple(range(10))[::-1]],mat=ink,finish_=False); m.parent=o; e=rg.uniform(-9,9); z0=top+.0012; pile=(-.235+rg.uniform(-.008,.008),.118+rg.uniform(-.008,.008)); an=rg.uniform(-28,28)
        for f,x,y,z,q in((h-9,.088,.212,z0,e),(h-3,at[0],at[1],z0,e*.3),(h+2,at[0],at[1],z0,e*.3),(h+4,(at[0]+pile[0])/2,(at[1]+pile[1])/2,z0+.022,an*.6),(h+6,pile[0],pile[1],z0+.0026*k,an)): o.location=(x,y,z); o.rotation_euler=(0,0,D(q)); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        for ob,f in((o,h-9),(m,h)):
            ob.hide_render=True; ob.keyframe_insert('hide_render',frame=min(f-1,-2)); ob.keyframe_insert('hide_render',frame=math.floor(f)-1 if f>-1 else -1.5); ob.hide_render=False; ob.keyframe_insert('hide_render',frame=max(math.floor(f),-1))
def realhall():
    """The workshop gets the same treatment as the world outside: scanned oak floor, scanned table wood, scanned dark planks."""
    from real import kit as RK
    def wood(m,asset,metres,val=1.,sat=1.,ro=(.28,.62),coat=.0,space='rest',rot=0.,bump=.6):
        t=RK.begin(m); p=t.pos() if space=='pos' else t.attr('rest',True); q=t.n('ShaderNodeMapping',{'Vector':p,'Rotation':(0,0,D(rot))}).outputs[0]; col=t.n('ShaderNodeHueSaturation',{'Saturation':sat,'Value':val,'Color':t.box(asset,'diff',q,metres)}).outputs[0]; v=t.noise(p,.55,4,.6); col=t.mix(t.rng(v,.3,.75,0,.28),col,(.05,.028,.018,1)); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':t.fmix(t.bw(t.box(asset,'rough',q,metres,True)),*ro),'Coat Weight':coat,'Coat Roughness':.18}); t.set(b,'Normal',t.n('ShaderNodeBump',{'Strength':bump,'Distance':.006*metres,'Height':t.bw(t.box(asset,'disp',q,metres,True))}).outputs[0]); t.L.new(b.outputs[0],t.n('ShaderNodeOutputMaterial').inputs[0])
    RK.swap([(('RAIL_floor',),lambda m:wood(m,'wood_floor',2.4,1.05,.95,(.18,.55),.12,'pos')),(('LCD_wood_dark_rail','RAIL_timber'),lambda m:wood(m,'dark_wooden_planks',1.5,.80,1.7)),(('LCD_wood_pale_rail',),lambda m:wood(m,'wood_table_001',.9,1.6,.75)),(('LCD_wood_rail',),lambda m:wood(m,'wood_table_001',1.0,1.15,1.05,(.22,.55),.10))])
def stampprop(s,w,p,until,drop=None):
    o=w['stamp']
    if not o: return
    q=o.matrix_world.to_3x3().to_4x4(); o.parent=None; prev=None; o.rotation_mode='QUATERNION'
    for t in range(-1,s.f1+3):
        X=p.solve(min(t,until)); h=X[3]@X[1]['R']; pos=h@V((0,p.b['hand.R'].length*.75,.035)); 
        if t>until: k=(t-until)/24; z0=pos.z; pos=pos+V((-.05*k*8,-.1*k*4,1.1*k-4.9*k*k)); pos.z=max(pos.z,.70) 
        o.matrix_world=T(pos-V((0,0,.05)))@R(0 if t<=until else min(95,(t-until)*16),'X')@q; o.keyframe_insert('location',frame=t); o.keyframe_insert('rotation_quaternion',frame=t)
def benchlight(w,p=(0,.5,.95),k=1.):
    L.light('AREA','key',(-1.5,-1.35,2.05),p,26*k,'#ffc78a',.55); L.light('AREA','rim',(1.3,1.9,1.9),p,30*k,'#8fb0ff',.5); L.light('AREA','fill',(1.6,-1.9,1.0),p,5*k,'#ffd9b0',1.2)
# ---------------------------------------------------------------- S01
def S01(s):
    w=WS.load(haze=.22); realhall(); WS.clock(w,-24,s.n+4,3.); w['train']['train']['door_rear']=.8; elfcrew(s,w); p,b=pipbench(s,w); hits=[4+10*i for i in range(12)]; stamping(s,p,b,hits,999); stampprop(s,w,p,999); p.fn('head_pitch',lambda t: 12); p.fn('spine_bend',lambda t: 8); p.fn('head_yaw',lambda t: 5*math.sin(t*.12)); p.blink(30,71); p.bake(); s.present(lambda t: T(w['marks']['MARK_chute_present'].location)@R(12)); benchlight(w,k=.6)
    s.move([(1,(-7.6,-27.5,16.6),(1.2,24,7.0),25),(30,(-6.0,-20.5,12.0),(.8,14,4.6),25,0,'spline'),(64,(-2.4,-9.6,4.6),(.1,4,1.6),27,0,'spline'),(96,(.52,-3.0,1.42),(-.02,.6,.84),30,0,'spline')],shake=.25); s.expo=.42
# ---------------------------------------------------------------- S02
def S02(s):
    w=WS.load(parts=('WORKSHOP','WORKSHOP_LIGHT','STATION'),haze=.35); realhall(); WS.clock(w,-24,s.n+4,7.); elfcrew(s,w,only=lambda e: e['loc'][1]>1); p,b=pipbench(s,w); hits=[ev('S02','stamp_hits',k) for k in range(4)]; g1,g2=ev('S02','glance_up'),ev('S02','double_take'); lf=stamping(s,p,b,hits,hits[-1]+8); stampprop(s,w,p,999); pr=V(w['marks']['MARK_chute_present'].location)+V((0,0,.12)); tag=V((-.05,.17,.63)); cam=V((-.35,-2.3,1.18))
    p.gaze=lambda t: tag if t<g1-3 or (g1+6<=t<g2-2) else pr
    p.key('head_pitch',(1,17),(g1-3,17),(g1,2,'out'),(g1+5,3),(g1+9,16),(g2-2,18),(g2+1,-7,'snap'),(60,-4)); p.key('head_yaw',(1,4),(g1-3,3),(g1,-6,'out'),(g1+5,-6),(g1+9,4),(g2-2,5),(g2+1,-8,'snap'),(60,-7)); p.key('head_roll',(1,4),(20,-4),(38,3),(g1,0),(g2-1,4),(g2+2,0,'snap')); p.fn('head_pitch',lambda t: 3*math.exp(-((t-min(hits,key=lambda h:abs(h-t))-1.2)/1.6)**2) if t<hits[-1]+6 else 0)
    p.key('spine_bend',(1,11),(g1-3,11),(g1,6),(g1+8,11),(g2-1,13),(g2+2,1,'snap'),(60,4)); p.fn('spine_twist',lambda t: 5*math.sin(t*.32)*(t<g1)); p.fn('hip_x',lambda t: .012*math.sin(t*.16)*(t<g1+8)); p.key('shrug',(g2-1,0),(g2+2,-14,'snap'),(60,-9))
    p.face(smile=[(1,.45),(g1,.35),(g2-1,.4),(g2+1.5,0,'snap')],browUp=[(1,.1),(g1-2,.1),(g1,.45,'out'),(g1+8,.05),(g2-1,.05),(g2+1.5,1.,'snap'),(60,.9)],wide=[(1,0),(g2-1,0),(g2+1.5,1.,'snap'),(60,.85)],jaw=[(1,0),(g2,0),(g2+3,.28,'out'),(60,.32)],pucker=[(1,.35),(20,.55),(g1-4,.4),(g1,0),(60,0)]); p.key('ears',(1,-4),(g1-2,-4),(g1,8,'out'),(g1+8,-4),(g2-1,-6),(g2+1.5,20,'snap'),(60,15)); p.blink(14,g1+7); p.bake(); s.present(lambda t: T(w['marks']['MARK_chute_present'].location)@R(12)); benchlight(w)
    s.move([(1,(-.42,-2.35,1.20),(.0,.45,.83),58),(g2-3,(-.36,-2.05,1.16),(.0,.45,.86),58),(60,(-.30,-1.72,1.10),(0,.45,.92),60,0,'out')],shake=.18,fstop=11.)
# ---------------------------------------------------------------- S03
def S03(s):
    w=WS.load(haze=.35); realhall(); WS.clock(w,-24,s.n+4,9.6); sh=ev('S03','wagon_shut'); WS.shut(w,sh-12,sh); elfcrew(s,w,only=lambda e: e['loc'][1]<-6); m=V(w['marks']['MARK_chute_present'].location); s.present(lambda t: T(m)@R(12)); L.light('SPOT','pool',m+V((-.5,.4,2.6)),m,170,'#ffd49a',.10,angle=26,vol=1.6); L.light('AREA','rim',m+V((1.2,-1.2,.9)),m,8,'#8fb0ff',.5)
    s.move([(1,(-.10,.42,1.10),m+V((.02,0,.12)),70),(36,(.12,-1.15,.98),m+V((0,0,.12)),82,0,'io')],shake=.2,fstop=6.)
# ---------------------------------------------------------------- S04
def S04(s):
    w=WS.load(haze=.35); realhall(); WS.clock(w,-24,s.n+4,11.1); w['train']['train']['door_rear']=0.; elfcrew(s,w,only=lambda e: abs(e['loc'][1])<30 and e['loc'][1]>-9); p,b=pipbench(s,w); gasp,dr,gr=ev('S04','gasp'),ev('S04','stamp_drop'),ev('S04','grab_present'); cut=30; pr=V(w['marks']['MARK_chute_present'].location); g0=V(w['marks']['MARK_grab'].location)
    obj0=p.obj; at=T(V((pr.x-.27,pr.y+.29,0)))@R(43); p.obj=lambda t: obj0(t) if t<cut else at; lf=stamping(s,p,b,[-50],-60); hR,hL=p.hand['R'],p.hand['L']; pm=lambda t: T(pr)@R(12) if t<gr+1 else T(pr.lerp(pr+V((-.17,.17,.09)),A.ease('io',(t-gr-1)/11)))@R(12+34*A.ease('io',(t-gr-1)/11))@R(-10*math.sin(min(1,(t-gr-1)/9)*math.pi),'X')
    def hnd(S,sg):
        def f(t,Mc):
            if t<cut: h=(hR if S=='R' else hL)(t,Mc); return T(V((0,-.0,.05*A.ease('out',(t-dr)/4)-.02)))@h if t>dr else h
            q=at.inverted()@pm(t)@A.grip(p,S,(sg*.137,-.01,.09),(-sg,0,.1),(0,-.9,.3)) ; k=1-A.ease('out',(t-cut)/(gr-cut)); return T(at.to_3x3().inverted()@V((0,0,0))+V((sg*.13*k,.10*k,.06*k)))@q
        return f
    for S,sg in(('L',1),('R',-1)): p.hand[S]=hnd(S,sg)
    p.c['fist.R'].k=[]; p.c['fist.L'].k=[]; p.key('fist.R',(1,.75),(dr-1,.75),(dr+2,.05,'out'),(cut,.0),(gr-1,.0),(gr+1,.14)); p.key('fist.L',(1,.18),(gasp,.3),(cut,0),(gr-1,0),(gr+1,.14)); p.key('spread.R|spread.L',(1,.2),(dr,.9,'out'),(48,.6))
    p.gaze=lambda t: pr+V((0,0,.14)) if t<cut else pm(t)@V((0,0,.12)); hd=[(1,-3),(gasp-2,2),(gasp+2,-8,'snap'),(dr,-5),(cut-1,6),(cut,16),(gr,20),(48,4)]; p.key('head_pitch',*hd); p.key('head_yaw',(1,-7),(cut-1,-8),(cut,0,'hold')); p.key('head_roll',(1,7),(gasp-3,8),(gasp+1,0,'snap'),(dr,-3),(cut-1,0)); p.key('spine_bend',(1,5),(gasp-1,7),(gasp+3,-6,'snap'),(dr+1,2),(cut-1,20,'in'),(cut,34,'hold'),(gr,38),(48,2)); p.key('shrug',(gasp-1,0),(gasp+2,-16,'snap'),(dr+2,-4),(48,-2)); p.key('hip_z',(1,0),(dr+2,0),(cut-1,-.05,'in'),(cut,-.06),(gr,-.075),(48,-.01)); p.key('hip_y',(cut-1,0),(cut,-.02))
    p.face(browIn=[(1,.6),(gasp,.8),(dr+4,.1)],browUp=[(1,.45),(gasp-1,.4),(gasp+2,1.,'snap'),(dr+1,.6),(dr+5,0)],browMad=[(1,0),(dr,0),(dr+5,.75,'out'),(48,.6)],wide=[(1,.35),(gasp-1,.3),(gasp+1.5,1.1,'snap'),(dr+2,.8),(dr+6,.25)],jaw=[(1,.10),(gasp-1,.08),(gasp+2,.62,'snap'),(dr+1,.45),(dr+5,.05)],stretch=[(gasp,0),(gasp+2,.4,'snap'),(dr+5,.1)],press=[(1,0),(dr+2,0),(dr+6,.8,'out'),(48,.6)],pucker=[(1,.25),(gasp,.0)],smile=[(1,0),(gr+2,0),(48,.35)]); p.key('ears',(1,4),(gasp-1,-6),(gasp+1.5,24,'snap'),(dr+3,8),(dr+7,-6),(48,2)); p.blink(6,dr+2); p.cuts=[cut]; p.bake(); s.present(pm); s.cuts=[cut]; stampprop(s,w,p,int(dr)); benchlight(w,k=1.1); L.light('AREA','k2',pr+V((-1.5,-1.0,1.5)),pr,16,'#ffc78a',.6)
    s.move([(1,(-.42,-1.42,1.00),(0,.50,.95),62),(cut-1,(-.32,-1.12,.99),(0,.48,.95),64,0,'io'),(cut,(-.95,-3.95,.98),(.20,-2.84,.80),42,0,'hold'),(48,(-.88,-3.86,1.0),(.14,-2.80,.86),43,0,'io')],shake=.35,fstop=11.)
# ---------------------------------------------------------------- S05
def S05(s):
    w=WS.load(haze=.35); realhall(); outdoors(.14); WS.clock(w,-24,s.n+4,13.1); elfcrew(s,w,skip=('MARK_elf_13','MARK_elf_24','MARK_elf_23'),only=lambda e: abs(e['loc'][0])>1.9 or e['loc'][2]>1); p=s.who('PIP'); du,sq=ev('S05','duck_plank'),ev('S05','squeeze_stack'); v=3.25; y0=-7.6; Y=lambda f: y0-(f-1)/24*v; X=lambda y: np.interp(-y,[0,8,Y(du)*-1,-Y(sq)-1.3,-Y(sq),-Y(sq)+1.6,40],[-.4,-.35,-.1,-.02,-.34,.05,.1])
    pts=[(X(y),y,0) for y in np.arange(0,-34,-.12)]; L0=float(np.interp(-y0,[-q[1] for q in pts],np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(pts),axis=0),axis=1))])); P_=np.array(pts); LL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; pf=lambda d: np.array([np.interp(d+L0,LL,P_[:,i]) for i in range(3)]); rs=local('S05','run_steps'); per=np.mean(np.diff([r for r in rs if 0<r<73])); st=v*2*per/24
    p.loco(pf,v,st,duty=.36,width=.042,lift=.085,lean=17,bob=.028,phase=(1-rs[0])/(2*per)); W=2*math.pi; dk=lambda t: math.exp(-((t-du)/4.2)**2); tw=lambda t: math.exp(-((t-sq)/5.)**2)
    hold=lambda t,Mc: Mc@chestpos(p,.0,-.225+.03*dk(t),-.055-.05*dk(t)+.05*tw(t)+.010*math.sin(2*W*(p.phase(t)-.22)))@R(5*math.cos(W*(p.phase(t)-.1))+14*tw(t))@R(6-10*tw(t),'X'); wm=carry(p,hold)
    p.fn('hip_z',lambda t: -.105*dk(t)); p.fn('spine_bend',lambda t: 34*dk(t)); p.fn('head_pitch',lambda t: -22*dk(t)); p.fn('spine_twist',lambda t: 46*tw(t)); p.fn('head_yaw',lambda t: -34*tw(t)); p.fn('spine_side',lambda t: -10*tw(t)); p.face(jaw=[(1,.25),(du-4,.2),(du,.5,'out'),(du+8,.2),(sq-3,.25),(sq,.5,'out'),(72,.25)],browUp=[(1,.5),(du-5,.9),(du+6,.3),(sq-4,.95),(sq+8,.5)],wide=[(1,.3),(du-4,.9),(du+6,.2),(sq-4,.9),(sq+8,.3)],stretch=[(du-2,0),(du,.5),(du+6,0),(sq-2,0),(sq+1,.6),(sq+9,.1)],smile=[(1,.15),(sq+6,.2),(72,.5)],**{'squint':[(du-1,0),(du,.5),(du+5,0)]}); p.key('ears',(1,-16),(du,-24),(du+7,-14),(sq,-22),(72,-14)); p.wind=lambda t,q: V((0,3.4,.4)); p.blink(12,60); p.bake(); s.present(wm)
    # the plank pair
    zb=.86; yd=Y(du); a=s.who('ELF_A',3); b=s.who('ELF_D',4); drift=lambda t: .42*(t-du)/24
    for q,x,h,sgn in((a,-1.05,90,1),(b,.95,90,1)):
        q.loco([(x-.42*(du-q.f0)/24,yd,0),(x+4,yd,0)],.42,.44,duty=.62,lift=.03,run=False,bob=.006,lean=-4,sway=.014,twist=4,width=.05,phase=.2 if x<0 else .6)
        for S,sg in(('L',1),('R',-1)): q.hand[S]=lambda t,Mc,S=S,sg=sg,q=q: A.grip(q,S,(-.17,sg*0-.17-.10*(sg<0),zb-.0),(0,0,1),(-1,0,.1)) if False else A.handm((-.205,-.06-.12*(sg<0)-.05,zb-.035),(0,0,1),(-.4,-1,.05)); q.key('fist.'+S,(1,.55))
        q.key('head_yaw',(1,0),(du-8,-10),(du-1,-70,'out'),(du+10,-80),(72,-50)); q.face(wide=[(1,0),(du-5,0),(du,1.,'out')],jaw=[(1,0),(du-3,0),(du+2,.6,'out'),(72,.3)],browUp=[(1,.1),(du-4,.1),(du,1.,'out')]); q.key('shrug',(du-3,0),(du+1,-14,'snap'),(72,-4)); q.bake(springs=False)
    pl=C.mesh('plank',[(i*1.5,j*.13,k*.022) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat=M.P('wood_pale',suffix='plank',grain_axis='x'),bevel=.006); PR.follow(pl,lambda t: T(V((-.05+drift(t),yd-.205,zb+.01+.006*math.sin(t*.5)+.03*math.exp(-((t-du-3)/3)**2))))@R(1.5*math.sin(t*.3+1),'Y'),-1,74)
    # the stack carrier teeters
    ys=Y(sq); c=s.who('ELF_C',6); c.place((.42,ys,0),-12); wob=lambda t: math.exp(-max(0,t-sq)/16)*(t>sq-1)*math.sin((t-sq)*.55); holdc=lambda t,Mc: Mc@chestpos(c,0,-.23,-.16)@R(5*wob(t),'Y'); wc=carry(c,holdc,wide=.15,z=.02); c.key('spine_bend',(1,-7),(sq,-9),(72,-6)); c.fn('spine_side',lambda t: 11*wob(t)); c.fn('spine_twist',lambda t: -16*wob(t-2)); c.fn('hip_x',lambda t: .03*wob(t)); c.key('head_yaw',(1,20),(sq-3,20),(sq+4,-55,'out'),(72,-40)); c.face(jaw=[(1,0),(sq,0),(sq+2,.7,'snap'),(72,.2)],wide=[(sq-1,0),(sq+2,1.1,'snap'),(72,.4)],browUp=[(sq-1,0),(sq+2,1,'snap')]); c.bake(springs=False); z=0.
    for i,(sz,cl) in enumerate((((.32,.30,.20),('#2c6a70','#e0c070')),((.27,.25,.18),('#d9c9a2','#8d2f28')),((.22,.22,.17),('#6a4f86','#e6d6a8')),((.17,.17,.15),('#3c6b48','#d9a441')),((.12,.12,.12),('#c98a3a','#f0e4c4')))): g=giftbox('stk%d'%i,sz,cl); PR.follow(g,lambda t,z=z,i=i: wc(t)@T(V((.018*(i+1)*wob(t-i*1.3)*1.5,0,z+.0)))@R(7*i,'Z')@R(4*wob(t-i*1.3),'Y'),-1,74); z+=sz[2]
    fx=lambda t: V((X(Y(t)),Y(t),0)); L.light('AREA','f1',(-4,-12,3.),(0,-13,.6),120,'#ffcf98',2.); 
    s.move([(1,(-3.5,Y(1)-1.4,.92),(X(Y(1)),Y(1)-.45,.72),30),(du,(-2.9,Y(du)-1.0,.78),(-.05,Y(du)-.35,.72),32,0,'lin'),(sq-6,(-2.5,Y(sq-6)+.9,.86),(-.05,Y(sq-6)-.9,.78),31,0,'spline'),(72,(-1.35,Y(72)+2.7,1.06),(.15,Y(72)-1.6,.80),30,0,'spline')],shake=.7,rate=.8)
# ---------------------------------------------------------------- S06 S07
R_=lambda t: 4.08/2*1. 
def traindist(t): x=max(0,(t-1)/24); return 4.08*(.35*x+.8*x*x/6)
def S06(s):
    w=WS.load(haze=.35); realhall(); outdoors(.14); WS.clock(w,-24,s.n+4,16.1); w['train']['train']['door_rear']=0.; elfcrew(s,w,only=lambda e: e['loc'][1]<-15); tr=w['train']; base=tr['train'].location.copy()
    for f in range(-24,s.n+7): d=traindist(f) if f>=1 else 0.; tr['train']['dist']=d; tr['train'].location=base+V((0,-d,0)); tr['train'].keyframe_insert('["dist"]',frame=f); tr['train'].keyframe_insert('location',frame=f)
    lp=ev('S06','leap'); g=base+V((-1.19,24.07,1.89)); gy=lambda t: g.y-traindist(t); p=s.who('PIP'); rs=[r for r in local('S06','run_steps')]; y0=gy(1)+1.45; y1=gy(lp)+.62; sec=(lp-1)/24; va=(y0-y1)/sec; v0=va*.86; v1=va*1.14; vf=lambda t: v0+(v1-v0)*min(1,max(0,(t-1)/(lp-1))); per=np.mean(np.diff([r for r in rs if 1<r<lp+3])); n_=round((lp-1)/(2*per)*2)/2; st=va*sec/n_
    p.loco([(.72,y0,0),(.80,y0-30,0)],vf,lambda t: st*vf(t)/va,duty=.34,width=.042,lift=.095,lean=20,bob=.030,phase=.12); base_=p.obj; ffs=dict(p.foot); po=base_(lp).translation.copy(); vz=3.15; land=V((g.x-.18,gy(s.n)+.30,.30)); W=2*math.pi
    def obj(t):
        if t<=lp: return base_(t)
        u=(t-lp)/24; q=po+V((.62*u*1.5,-v1*1.10*u,vz*u-4.9*u*u)); return T(q)@R(0+14*min(1,u*2))
    ya,yb=-28.95,-30.98; ta=next(t/8 for t in range(8,600) if base_(t/8).translation.y<=ya); tb=next(t/8 for t in range(8,600) if base_(t/8).translation.y<=yb); hu=lambda t: min(1,max(0,(t-ta)/(tb-ta))); hop=lambda t: 4*max(.42,9.8*((tb-ta)/24)**2/8)*hu(t)*(1-hu(t)); hw=lambda t: A.ease('io',hu(t)/.22)*(1-A.ease('io',(hu(t)-.74)/.26)); obj0=obj; obj=lambda t: T(V((0,0,hop(t))))@obj0(t); C.log('beam hop',ta,tb)
    p.obj=obj; air=lambda t: A.ease('out',(t-lp)/4)
    for S in 'LR':
        r=p.rest['foot.'+S].copy(); x=r.translation
        def f(t,S=S,r=r,x=x):
            if t<=lp:
                g_=ffs[S](t); k_=hw(t)
                if k_<=0: return g_
                tk=T(V((x.x*1.15,(-.24+.10*hu(t) if S=='L' else .20-.26*hu(t)),(.30 if S=='L' else .27))))@R(-14 if S=='L' else 52-60*hu(t),'X')@r.to_3x3().to_4x4(); return g_[0].lerp(tk,k_),g_[1]*(1-k_)
            m0=ffs[S](lp); u=air(t); k=(t-lp)/15; tgt=T(V((x.x*1.1,(-.20-.05*k if S=='L' else .24-.10*k),(.20+.03*k if S=='L' else .13+.05*k))))@R(-22 if S=='L' else 46,'X')@r.to_3x3().to_4x4(); return m0[0].lerp(tgt,u),0.
        p.foot[S]=f
    hold=lambda t,Mc: Mc@chestpos(p,.05*air(t)*(t>lp),-.225,-.055+.010*math.sin(2*W*(p.phase(min(t,lp))-.22)))@R(5*math.cos(W*(p.phase(min(t,lp))-.1))+24*air(t)*(t>lp))@R(6,'X'); wm=carry(p,hold); hr=p.hand['R']; p.hand['R']=lambda t,Mc: hr(t,Mc) if t<=lp-1 else hr(t,Mc).lerp(A.handm(Mc@p.rest['chest'].inverted()@V((-.22,-.36-.02*(t-lp),p.b['chest'].head_local.z+.16+.006*(t-lp))),(-.2,-.3,-1),(-.15,-1,.45)),A.ease('out',(t-lp+1)/7)); p.key('fist.R',(lp-2,.12),(lp+3,.0,'out')); p.key('spread.R',(lp-1,.6),(lp+4,1.2,'out'))
    p.fn('hip_z',lambda t: -.05*math.exp(-((t-lp+3)/2.2)**2)-.06*math.exp(-((t-ta+.8)/1.8)**2)-.075*math.exp(-((t-tb-1.5)/2.2)**2)); p.fn('spine_bend',lambda t: 14*math.exp(-((t-tb-1)/2.4)**2)-6*hw(t)); p.fn('head_pitch',lambda t: -8*hw(t)); p.key('spine_bend',(lp-4,0),(lp-1,12),(lp+4,-16,'out'),(72,-4)); p.key('head_pitch',(lp-3,0),(lp+3,8,'out')); p.key('spine_twist',(lp-1,0),(lp+5,24,'out')); p.face(jaw=[(1,.3),(30,.45),(lp-3,.2),(lp+2,.75,'out'),(72,.6)],browMad=[(1,.5),(lp-3,.8),(lp+1,0,'out')],browUp=[(lp-2,0),(lp+2,1,'out')],wide=[(1,.3),(lp-2,.3),(lp+2,1.05,'out')],stretch=[(1,.2),(lp+1,.2),(lp+4,.6)],smile=[(lp,0),(72,.3)]); p.key('ears',(1,-18),(lp,-22),(lp+5,16,'out')); p.wind=lambda t,q: V((0,4.6,.5)); p.blink(20); p.bake(); s.present(wm); steam(s,base+V((-1.05,-3.1,.35)),40,lambda t: V((0,-traindist(t),0)))
    L.light('AREA','k',(-3.2,-31,3.6),(.7,-33.5,.6),190,'#ffcf98',2.); L.light('AREA','r',(3.8,-41,2.6),(.7,-35,.7),150,'#8fb0ff',1.6)
    s.move([(1,(-1.9,y0-3.6,1.02),(1.15,y0-.9,.98),30),(lp-4,(-1.75,y1-2.2,.74),(1.0,y1-.35,.82),32,0,'lin'),(72,(-1.55,y1-3.0,.52),(1.15,gy(72)+.55,1.02),34,0,'spline')],shake=.8,rate=.8)
def outdoors(sky=True):
    """What shows beyond the workshop doors: scanned firs, real snow, photographed dusk."""
    from real import kit as RK
    RK.swaptrees('RAIL_pine_i'); RK.swap([(('RAIL_snow',),lambda m:RK.snow(m,1.4))])
    if sky: RK.sky('qwantani_dusk_1_puresky',.55 if sky is True else sky,40,cam=1. if sky is True else .55/sky,sat=1.05,tint='#c4d2ff')
def S07(s):
    s.shutter=.12
    w=WS.load(); outdoors(); WS.clock(w,-24,s.n+4,19.1); tr=w['train']; tr['train']['door_rear']=0.; base=tr['train'].location.copy(); d0=traindist(73); v=4.08*1.15/24; td=lambda t: d0+v*(t-1)+.0
    for f in range(-24,s.n+7): tr['train']['dist']=td(f); tr['train'].location=base+V((0,-td(f),0)); tr['train'].keyframe_insert('["dist"]',frame=f); tr['train'].keyframe_insert('location',frame=f)
    O=lambda t: T(base+V((0,-td(t),0))); gr,ld=ev('S07','rail_grab'),ev('S07','balcony_land'); g=V((-1.33,23.52,1.70)); p=s.who('PIP'); hR=.62
    a=V((-1.92,24.42,.74)); b=V((-1.66,23.92,.94)); c=V((-.98,23.82,1.18)); e=V((-.82,23.86,1.06)); K=[(gr-6,a),(gr,b),(ld-1,c),(ld+3,e)]
    def bp(t):
        if t<=K[0][0]: return K[0][1]+(K[1][1]-K[0][1])*(t-K[0][0])/6
        for i in range(1,4):
            if t<=K[i][0]: u=(t-K[i-1][0])/(K[i][0]-K[i-1][0]); q=K[i-1][1].lerp(K[i][1],A.ease('io' if i>1 else 'lin',u)); q.z+=(.10*math.sin(u*math.pi) if i==2 else 0); return q
        return K[3][1]
    p.obj=lambda t: O(t)@T(bp(t))@R(-60*A.ease('io',(t-gr)/(ld-gr)) if t>gr else 0); gw=lambda t: p.obj(t).inverted()@O(t)
    for S in 'LR':
        r=p.rest['foot.'+S].copy(); x=r.translation
        def f(t,S=S,r=r,x=x): u=A.ease('io',(t-gr)/(ld-gr)); tg=T(V((x.x*1.1,(-.10 if S=='L' else .12),(.15 if S=='L' else .20))))@R(20,'X')@r.to_3x3().to_4x4(); return tg.lerp(r,u),0.
        p.foot[S]=f
    hold=lambda t,Mc: Mc@chestpos(p,.06,-.215,-.055)@R(16)@R(6,'X'); wm=carry(p,hold); reach=p.hand['R']
    p.hand['R']=lambda t,Mc: (lambda m: T((gw(t)@g+V((0,.05*max(0,gr-t)*.35,.02*max(0,gr-t))))-(gw(t)@g))@m)(gw(t)@A.grip(p,'R',g+V((-.02,.02,0)),(.35,-1,0),(.9,.25,.25),deep=.62,off=.012)); p.key('fist.R',(1,.05),(gr-1,.05),(gr+1,.88,'snap')); p.key('spread.R',(1,1.),(gr,.1)); p.key('elbow_out.R',(1,.3))
    p.key('hip_z',(1,0),(ld-1,0),(ld+3,-.085,'out'),(24,-.02)); p.key('spine_bend',(1,-6),(gr+2,10),(ld+3,22,'out'),(24,6)); p.key('head_pitch',(1,-6),(ld+3,-10),(24,-6)); p.key('head_yaw',(1,-26),(gr+3,-20),(24,18)); p.gaze=None; p.key('eye_yaw',(1,-13),(gr+4,-13),(ld+3,-4),(24,6)); p.key('eye_pitch',(1,2),(ld+3,-4),(24,0)); p.face(jaw=[(1,.6),(gr+1,.25,'snap'),(ld,.35),(24,.3)],wide=[(1,1.),(gr+4,.5),(24,.2)],browUp=[(1,1.),(ld+4,.6)],stretch=[(1,.5),(gr+2,.9,'snap'),(ld+4,.1)],smile=[(ld,0),(24,.9)]); p.key('ears',(1,14),(gr,-16),(24,10)); p.wind=lambda t,q: V((0,5.,.4)); p.bake(); s.present(wm)
    for o in list(bpy.data.objects):
        if o.type=='MESH' and any(q.type=='ARMATURE' and q.object==s.cast['PIP'] for q in o.modifiers) and ('tail' in o.name.lower() or 'fringe' in o.name.lower()): o.hide_render=True   # for this one second the loose scarf ends would cut through the present
    from real import kit as RK
    F_=RK.firs(1,.55); rg=np.random.default_rng(5)
    for i in range(20): o=bpy.data.objects.new('edge%d'%i,F_[i%3].data); C.link(o); k_=rg.uniform(4.5,8.5)/max(.1,F_[i%3].dimensions.z); o.location=O(12)@V((rg.uniform(4.2,9.),21.5+i*.95+rg.uniform(-.4,.4),-.9)); o.scale=(k_,)*3; o.rotation_euler=(0,0,rg.uniform(0,6))
    q=O(1); L.light('AREA','k',q@V((-3.0,22.6,2.9)),q@V((-1.3,23.8,1.5)),46,'#ffc98c',.8,parent=None); 
    cam=lambda t: (O(t)@V((-3.0,23.62,1.84)),O(t)@V((-1.40,23.96,1.60)))
    c0,c1=cam(1),cam(24); s.move([(1,c0[0],c0[1],46),(24,c1[0]+V((.12,.05,.0)),c1[1]+V((.42,-.02,.06)),46,0,'lin')],shake=.22,rate=.9,fstop=4.)
def steam(s,at,n,off=lambda t: V((0,0,0)),size=.5,life=34,seed=0,up=.9,spread=1.3,dens=.55,col='#e9dccb',c=None):
    """Soft steam: overlapping lit puffs that swell, drift, turn and thin out."""
    m=bpy.data.materials.get('LCD_steam')
    if not m:
        m=vapour('LCD_steam',col)
    if s.mode=='gray': return
    me=C.mesh('puff',*(lambda q:(q[0],q[1]))(__import__('chars.parts',fromlist=['ball']).ball((0,0,0),1.,16,10)),mat=m,smooth=180); me.hide_render=True; me.hide_viewport=True; rg=np.random.default_rng(seed)
    for i in range(n):
        b=rg.uniform(-life,s.n); o=bpy.data.objects.new('pf%d'%i,me.data); C.link(o,c); vx=V(rg.normal(0,.35,3))*spread; vx.z=abs(vx.z)*.4; r0=rg.uniform(.5,1.)*size; o.rotation_euler=rg.uniform(0,6,3); p0=V(at)+off(b)+V(rg.normal(0,.08,3))
        for k in np.linspace(0,1,6): t=b+k*life; o.location=p0+vx*(k*life/24)*(1-.35*k)+V((0,0,up*k*life/24*.7)); o.scale=(r0*(.25+1.5*k**.7),)*3; a=float((1-k)**1.4*min(1,k*8)*dens/ .55); o.color=(a,a,a,1); [o.keyframe_insert(q,frame=float(t)) for q in('location','scale','color')]

def vapour(name,col='#e9dccb',dens=.62,glow=.10):
    """Steam, breath and smoke without volumes: soft shells that fade at the rim and break up with noise. Many overlap into a cloud."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); t=M.T(nt); oc=t.n('ShaderNodeTexCoord').outputs['Object']; oi=t.n('ShaderNodeObjectInfo'); g=t.n('ShaderNodeNewGeometry'); f=t.m('ABSOLUTE',t.v('DOT_PRODUCT',g.outputs['Normal'],g.outputs['Incoming'])); sh=t.scale(t.n('ShaderNodeCombineXYZ',{0:oi.outputs['Random'],1:oi.outputs['Random'],2:oi.outputs['Random']}).outputs[0],41.); nz=t.noise(t.v('ADD',oc,sh),1.7,4,.62); a=t.m('MULTIPLY',t.m('POWER',t.rng(f,.05,1.),1.7),t.rng(nz,.34,.68,.12,1.)); a=t.m('MULTIPLY',t.m('MULTIPLY',a,t.n('ShaderNodeSeparateColor',{0:oi.outputs['Color']}).outputs[0]),dens); a=t.m('MULTIPLY',a,t.m('SUBTRACT',1.,g.outputs['Backfacing']),clamp=True)
    df=t.n('ShaderNodeBsdfDiffuse',{'Color':M.rgb(col)}); tl=t.n('ShaderNodeBsdfTranslucent',{'Color':M.rgb(col)}); em=t.n('ShaderNodeEmission',{'Color':M.rgb(col),'Strength':glow}); x=t.n('ShaderNodeMixShader',{0:.5,1:df.outputs[0],2:tl.outputs[0]}); y=t.n('ShaderNodeAddShader',{0:x.outputs[0],1:em.outputs[0]}); z=t.n('ShaderNodeMixShader',{0:a,1:t.n('ShaderNodeBsdfTransparent').outputs[0],2:y.outputs[0]}); lp=t.n('ShaderNodeLightPath'); w=t.n('ShaderNodeMixShader',{0:t.m('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']),1:z.outputs[0],2:t.n('ShaderNodeBsdfTransparent').outputs[0]}); o=t.n('ShaderNodeOutputMaterial'); t.L.new(w.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; m.diffuse_color=(.85,.85,.88,1); c=bpy.context.scene.cycles; c.transparent_max_bounces=max(c.transparent_max_bounces,28); return m
