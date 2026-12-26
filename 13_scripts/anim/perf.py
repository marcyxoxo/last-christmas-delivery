"""Performance system. A Perf holds eased channels for one character, solves the body, plants the feet, keeps hands on props,
simulates scarf / coat / hair / ears / satchel, and writes plain keyframes on the rig controls (editable afterwards).
Time is in frames. Character space: faces -Y, +X is the character's left, metres."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from lcd import core as C
D=math.radians
def ease(k,x):
    x=min(max(x,0.),1.)
    if k=='lin': return x
    if k=='out': return 1-(1-x)**3
    if k=='in': return x**3
    if k=='snap': return 1-(1-x)**5
    if k=='back': y=x-1; return 1+2.4*y**3+1.4*y**2
    if k=='hold': return 0. if x<1 else 1.
    return x*x*(3-2*x)
class Ch:
    def __init__(s,v=0.): s.k=[]; s.d=v; s.f=[]
    def __call__(s,t):
        k=s.k
        if not k: v=s.d
        elif t<=k[0][0]: v=k[0][1]
        elif t>=k[-1][0]: v=k[-1][1]
        else:
            i=next(i for i in range(1,len(k)) if t<=k[i][0]); a,b=k[i-1],k[i]; v=a[1]+(b[1]-a[1])*ease(b[2],(t-a[0])/(b[0]-a[0]))
        for g in s.f: v=v+g(t)
        return v
class Perf:
    def __init__(s,rig,f0,f1,seed=1):
        s.r=rig; s.f0,s.f1=f0,f1; [setattr(rig.data.bones['eye.'+S],'use_deform',True) for S in 'LR']; s.lidf=[]; s.c={}; s.b=rig.data.bones; s.rest={b.name:b.matrix_local.copy() for b in s.b}; s.h=s.b['head'].head_local.z/.72; s.leg=(s.b['thigh.L'].length+s.b['shin.L'].length); s.arm=s.b['uparm.L'].length+s.b['forearm.L'].length; s.ank=s.b['foot.L'].head_local.z; s.rng=np.random.default_rng(seed); s.obj=lambda t: Matrix.Identity(4); s.hand={'L':None,'R':None}; s.foot={}; s.gaze=None; s.wind=lambda t,p: Vector((0,0,0)); s.colliders=[]; s.life=1.; s.out={}; s.stand()
    def __getitem__(s,n): return s.c.setdefault(n,Ch())
    def key(s,n,*ks):
        """key('head_yaw',(1,0),(8,25,'out'),...). Several names with '|'."""
        for m in n.split('|'): c=s[m]; c.k+= [(k[0],np.array(k[1],float) if isinstance(k[1],(tuple,list,Vector)) else k[1],k[2] if len(k)>2 else 'io') for k in ks]; c.k.sort(key=lambda q:q[0])
        return s
    def fn(s,n,g): s[n].f.append(g); return s
    def face(s,**k):
        """face(smile=[(1,0),(10,.8)])"""
        for a,ks in k.items(): a=a.replace('_L','.L').replace('_R','.R'); s.key('fx_'+a,*ks)
        return s
    def blink(s,*fs,ln=6):
        for f in fs:
            g=lambda t,f=f: max(0.,1-abs(t-f-1)/ (1.4 if t<f+1 else ln-2.6)) if f-1<t<f+ln else 0.
            s.fn('fx_blink.L',g); s.fn('fx_blink.R',g)
        return s
    # ---- where the character is
    def place(s,loc,heading=0.): s.obj=lambda t: Matrix.Translation(Vector(loc))@Matrix.Rotation(D(heading),4,'Z'); return s
    def ride(s,f): s.obj=f; return s
    def stand(s,w=1.):
        for S in 'LR': b=s.rest['foot.'+S]; s.foot[S]=lambda t,b=b,S=S: (b.copy(),0.)
        s.local=True
    def loco(s,path,speed,stride,duty=.42,width=.055,lift=.10,run=True,phase=0.,bob=.028,lean=14,toe=1.,sway=.016,twist=9):
        """Travel along path (list of xyz or function of metres). speed: number or function of frame (m/s). Feet are planted in the world."""
        if not callable(path):
            P=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; pf=lambda d: np.array([np.interp(d,L,P[:,i]) for i in range(3)])
        else: pf=path
        sp=speed if callable(speed) else (lambda t: speed); T=np.arange(s.f0-30,s.f1+31,.25); V=np.array([sp(t) for t in T]); st=stride if callable(stride) else (lambda t: stride); dist=np.cumsum(V)*.25/24; ph=np.cumsum(V/np.array([st(t) for t in T]))*.25/24; i0=np.searchsorted(T,s.f0); dist-=dist[i0]; ph+=phase-ph[i0]
        dd=lambda t: float(np.interp(t,T,dist)); pp=lambda t: float(np.interp(t,T,ph)); inv=lambda q: float(np.interp(q,ph,T)); hd=lambda t: (lambda a,b: math.atan2(b[1]-a[1],b[0]-a[0])+math.pi/2)(pf(dd(t)-.06),pf(dd(t)+.06)); pos=lambda t: pf(dd(t))
        s.obj=lambda t: Matrix.Translation(Vector(pos(t)))@Matrix.Rotation(hd(t),4,'Z'); s.local=False; s.phase=pp; s.dist=dd; s.pathpos=pos
        amp=lambda t: min(1.,sp(t)/max(np.max(V),.01)*1.25)
        def footf(S,off,sg):
            def plant(n):
                t=inv(n+duty/2-off); p=pos(t); h=hd(t); return Vector(p)+Matrix.Rotation(h,3,'Z')@Vector((sg*width,0,0)),h
            def f(t):
                q=pp(t)+off; n=math.floor(q); u=q-n; a,ha=plant(n)
                if u<duty:
                    w=u/duty; pit=D(-16*toe)*(1-ease('out',w/.22)) if w<.22 else D(46 if run else 32)*toe*ease('io',(w-.62)/.38)*1. if w>.62 else 0.; M=(a,ha,0.,pit)
                else:
                    b,hb=plant(n+1); w=(u-duty)/(1-duty); e=ease('io',w)*.75+w*.25; p=a.lerp(b,e); A=amp(t); z=lift*A*(math.sin(math.pi*min(1,w*1.02))**1.0)*(1.25-.5*w); pit=D(46 if run else 32)*toe*(1-ease('out',w/.55))*1. + D(62 if run else 20)*A*math.sin(math.pi*min(1,w/.62))*(w<.62) + D(-16*toe)*ease('io',(w-.55)/.45); M=(p,ha+(hb-ha)*w,z,pit)
                return M
            return f
        s._ff={'L':footf('L',0.,1),'R':footf('R',.5,-1)}
        def foot(S):
            r=s.rest['foot.'+S]; ball=s.b['foot.'+S].tail_local-s.b['foot.'+S].head_local; hx=s.b['foot.'+S].head_local.x
            def f(t):
                p,h,z,pit=s._ff[S](t); W=Matrix.Translation(p)@Matrix.Rotation(h,4,'Z'); R3=r.to_3x3(); O=Vector((0,r.translation.y,r.translation.z)); piv=O+(Vector((0,ball.y,-r.translation.z+.012)) if pit>0 else Vector((0,.045*s.h,-r.translation.z)))
                X=Matrix.Translation(piv)@Matrix.Rotation(pit,4,'X')@Matrix.Translation(-piv); M=W@Matrix.Translation((0,0,z))@X@Matrix.Translation(O)@R3.to_4x4(); return s.obj(t).inverted()@M, max(0.,pit)*(.55 if z<.004 else 0.)
            return f
        s.foot={S:foot(S) for S in 'LR'}; w=2*math.pi
        k=1. if run else .55; s.fn('hip_z',lambda t: -amp(t)*(bob*(1.25 if run else .8)+ bob*math.cos(2*w*(pp(t)-(duty*.36 if run else .02)))) ); s.fn('hip_pitch',lambda t: amp(t)*(lean*.45+2.5*k*math.sin(2*w*pp(t)))); s.fn('hip_yaw',lambda t: -amp(t)*twist*math.cos(w*(pp(t)-.02))); s.fn('hip_roll',lambda t: amp(t)*5*k*math.sin(w*(pp(t)-duty/2+.25))); s.fn('hip_x',lambda t: amp(t)*sway*math.sin(w*(pp(t)-duty/2+.25)))
        s.fn('spine_bend',lambda t: amp(t)*(lean*.55+3*k*math.sin(2*w*(pp(t)-.07)))); s.fn('spine_twist',lambda t: amp(t)*twist*2.0*math.cos(w*(pp(t)-.05))); s.fn('head_yaw',lambda t: -amp(t)*twist*.9*math.cos(w*(pp(t)-.07))); s.fn('head_pitch',lambda t: -amp(t)*(lean*.85+3.5*k*math.sin(2*w*(pp(t)-.12)))); s.amp=amp; return s
    def swing(s,S,amp_=1.,bend=.62,out=.05):
        """Free arm counter-swing for walking and running."""
        o=0. if S=='L' else .5; g=1 if S=='L' else -1
        def f(t,Mc):
            a=math.cos(2*math.pi*(s.phase(t)+o-.03))*s.amp(t)*amp_; sh=s.rest['chest'].inverted()@s.b['uparm.'+S].head_local; A=s.arm; th=D(8+48*a); L=A*(1-.30*bend*(1-.3*a)); p=sh+Vector((g*out,0,0)); y=math.sin(th)*L*.62+ (-.30*A*bend if True else 0); 
            q=Vector((0,0,0)); up=Vector((0,0,1)); R=s.rest['chest'].to_3x3().inverted(); v=R@Vector((g*out-g*max(0,-(y))*.35, y, -math.cos(th)*L*.62-A*(.30-.42*max(0,-y)/A)))
            palm=R@Vector((-g*1.,-.15,-.1)); fin=R@Vector((-g*.15,-.75-.5*max(0,-a),-.55+.9*max(0,-a))); return Mc@handm(sh+v,palm,fin)
        s.hand[S]=f; s.key('fist.'+S,(s.f0,.62)); return s
    # ---- solving
    def solve(s,t):
        g=lambda n: s[n](t); R=s.rest; M={}; L=s.life; br=math.sin(t/24*2*math.pi*.31+s.h*7)*L; O=s.obj(t); Oi=O.inverted()
        def fk(n,p,rot=(0,0,0),loc=None):
            B=Matrix.Translation(loc) if loc is not None else Matrix.Identity(4); m=(M[p]@R[p].inverted()@R[n] if p else R[n].copy())@B@Euler([D(a) for a in rot],'XYZ').to_matrix().to_4x4(); M[n]=m; return m
        hb=R['hips'].to_3x3().inverted()@Vector((g('hip_x'),g('hip_y'),g('hip_z'))); fk('hips',None,(g('hip_pitch'),g('hip_yaw'),g('hip_roll')),hb); b,w,r=g('spine_bend'),g('spine_twist'),g('spine_side'); fk('spine1','hips',(b*.30,w*.25,r*.3)); fk('spine2','spine1',(b*.35,w*.35,r*.35)); fk('chest','spine2',(b*.35-br*.9,w*.40,r*.35))
        hp,hy,hr=g('head_pitch'),g('head_yaw'),g('head_roll')
        fk('neck','chest',(hp*.35+g('neck_fwd')+br*.5,hy*.38,hr*.35)); fk('head','neck',(hp*.65-g('neck_fwd')*.9,hy*.62,hr*.65))
        for S,sg in(('L',1),('R',-1)): up=g('shrug')+g('shrug.'+S)+br*1.1; fk('clav.'+S,'chest',(up*(1 if True else 1),0,-sg*g('clavf.'+S)))
        # eyes
        E=M['head']@R['head'].inverted(); ey,ep=g('eye_yaw'),g('eye_pitch')
        if s.gaze is not None:
            q=s.gaze(t)
            if q is not None:
                c=(R['eye.L'].translation+R['eye.R'].translation)/2; v=(E.inverted()@Oi@Vector(q))-c; ey+=math.degrees(math.atan2(v.x,-v.y)); ep+=math.degrees(math.atan2(v.z,math.hypot(v.x,v.y)))
        sac=s.sacc(t) if L else (0,0); s.eye=(max(-34,min(34,ey+sac[0])),max(-24,min(22,ep+sac[1])))
        # hands
        T={}
        for S,sg in(('L',1),('R',-1)):
            f=s.hand[S]
            m=s.relaxed(S,t,M['chest']) if f is None else f(t,M['chest'])
            T[S]=m
        F={S:s.foot[S](t) for S in 'LR'}
        return M,T,F,O
    def relaxed(s,S,t,Mc):
        """Arm hanging naturally, slightly bent, with a trace of drift."""
        R=s.rest; sg=1 if S=='L' else -1; hr_=R['hand.'+S].copy(); down=Matrix.Rotation(sg*D(s['arm_down'](t) or 34),4,'Y'); sh=R['uparm.'+S].translation; X=Matrix.Translation(sh)@down@Matrix.Translation(-sh)@hr_; m=Mc@R['chest'].inverted()@X; return Matrix.Translation(Vector((0,-.10*s.arm-.03*s.arm*math.sin(t*.09+sg),.045*s.arm)))@m
    def hands(s,S,*segs):
        """Blend hand targets over time: segs = (frame, function(t, Mc) or None for relaxed, blend frames). Each takes over at its frame."""
        def f(t,Mc):
            m=None
            for fr,g,bl in segs:
                q=(lambda: s.relaxed(S,t,Mc) if g is None else g(t,Mc)); 
                if m is None: m=q(); continue
                if t>=fr: k=ease('io',(t-fr)/max(bl,.01)); m=m.lerp(q(),k)
            return m
        s.hand[S]=f; return s
    def onworld(s,S,M,pt,palm,fingers,deep=.55,off=None):
        """Grip a world-space object: M(t) its matrix, pt a point in its space, palm and fingers as directions in its space."""
        def f(t,Mc): m=M(t); q=m.to_3x3(); return s.obj(t).inverted()@grip(s,S,m@Vector(pt),q@Vector(palm),q@Vector(fingers),deep,off)
        return f
    def steps(s,S,*k):
        """World-locked foot: k = (frame, (x,y,z) of the sole centre under the ankle, heading, lift of the move that ends here[, pitch]). Stands still between a key and the start of the next move (10 frames before it by default)."""
        r=s.rest['foot.'+S]; ax=r.translation; k=[tuple(q)+(0.,)*(5-len(q)) for q in k]
        def f(t):
            i=0
            while i+1<len(k) and t>=k[i+1][0]: i+=1
            p,h,pit,z=Vector(k[i][1]),k[i][2],k[i][4],0.
            if i+1<len(k):
                b=k[i+1]; st=max(k[i][0],b[0]-b[3+0]*0-s.stepf)
                if t>st: u=(t-st)/(b[0]-st); e=ease('io',u); p=p.lerp(Vector(b[1]),e); h+=(b[2]-h)*e; pit+=(b[4]-pit)*e; pit+=26*math.sin(math.pi*u); z=b[3]*math.sin(math.pi*u)
            W=Matrix.Translation(p+Vector((0,0,z)))@Matrix.Rotation(D(h),4,'Z')@Matrix.Translation((0,0,ax.z))@Matrix.Rotation(D(pit),4,'X')@r.to_3x3().to_4x4(); return s.obj(t).inverted()@W,0.
        s.foot[S]=f; return s
    stepf=9
    drape=1.   # how far the legs hold the coat out (smaller = cloth lies closer)
    floor=None   # world height cloth cannot sink below
    def sacc(s,t):
        k=int((t+400)//17); r=np.random.default_rng(k*7+int(s.h*1000)); a=r.normal(0,1.5,2); b=np.random.default_rng((k+1)*7+int(s.h*1000)).normal(0,1.5,2); u=(t+400)/17-k; e=ease('snap',(u-.86)/.14); return a*(1-e)+b*e
    def ik(s,root,tgt,a,b,pole):
        """Joint position for a two-bone chain (used for hem collisions and reach checks)."""
        d=tgt-root; L=min(d.length,(a+b)*.9995); u=d.normalized(); x=(a*a-b*b+L*L)/(2*L); h=math.sqrt(max(a*a-x*x,0)); p=pole-root; p=p-u*p.dot(u); return root+u*x+p.normalized()*h
    def bake(s,springs=True,extra=None):
        r=s.r; R=s.rest; fs=list(range(s.f0,s.f1+1)); names=['hips','spine1','spine2','chest','neck','head','clav.L','clav.R']; Q={}; Lc={}; pb=r.pose.bones; SC=r.matrix_world.to_scale().x if False else 1.
        put=lambda n,m,par: (Q.setdefault(n,[]).append((par.inverted()@m).to_quaternion()),Lc.setdefault(n,[]).append((par.inverted()@m).to_translation()))
        sims=s.springset() if springs else []; st=None; frames=[s.f0-20+i for i in range(20)]+fs if sims else fs; Ob=[]
        for t in frames:
            M,T,F,O=s.solve(t); real=t>=s.f0
            if real: s.lidf.append(s.eye[1])
            kn={}; 
            for S,sg in(('L',1),('R',-1)):
                hip=(M['hips']@R['hips'].inverted()@R['thigh.'+S]).translation; an=F[S][0].translation; d=(an-hip).length; mx=s.leg*.992
                if d>mx: # reach: raise the heel first, never slide the toe
                    up=min(d-mx,.10*s.h); F[S]=(Matrix.Translation(((hip-an).normalized()*(d-mx)))@F[S][0],F[S][1])
                fw=(M['hips'].to_3x3()@R['hips'].to_3x3().inverted()@Vector((0,-1,0))); ff=F[S][0].to_3x3()@R['foot.'+S].to_3x3().inverted()@Vector((0,-1,0)); ff.z*=.2; pole=(hip+F[S][0].translation)/2+(fw*.6+ff*.6+Vector((sg*.10,0,0))).normalized()*s.leg*.9; kn[S]=(hip,s.ik(hip,F[S][0].translation,s.b['thigh.'+S].length,s.b['shin.'+S].length,pole),pole,F[S][0].translation.copy())
            if real:
                Ob.append(O)
                for n in names: p=s.b[n].parent.name; pm=(M[p] if p in M else R[p]); put(n,m:=M[n],pm@R[p].inverted()@R[n])
                for S,sg in(('L',1),('R',-1)):
                    put('hand_ik.'+S,T[S],R['hand_ik.'+S]); put('foot_ik.'+S,F[S][0],R['foot_ik.'+S]); put('knee.'+S,Matrix.Translation(kn[S][2]),R['knee.'+S]); sh=(M['clav.'+S]@R['clav.'+S].inverted()@R['uparm.'+S]).translation; cb=M['chest'].to_3x3()@R['chest'].to_3x3().inverted(); e=s['elbow_out.'+S](t); el=(sh+T[S].translation)/2+(cb@Vector((sg*(.55+e),.75,-.55))).normalized()*s.arm*.9; put('elbow.'+S,Matrix.Translation(el),R['elbow.'+S]); tq=Matrix.Rotation(-F[S][1],4,'X'); Q.setdefault('toe.'+S,[]).append(tq.to_quaternion())
                    Q.setdefault('eye.'+S,[]).append((Matrix.Rotation(D(s.eye[1]),4,'X')@Matrix.Rotation(D(s.eye[0]),4,'Z')).to_quaternion() if False else s.eyeq(S))
                    fi=s['fist.'+S](t); sp=s['spread.'+S](t)
                    for i,n in enumerate(('index','middle','ring','pinky')):
                        a=s['fist_%s.%s'%(n,S)](t)+fi; 
                        for j,(lo,hi) in enumerate(((10+i*2,72),(16+i*2,88),(10,60))): Q.setdefault('%s%d.%s'%(n,j+1,S),[]).append(Euler((D(lo+(hi-lo)*a),0,D(sg*(sp*(1.5-i)*9 if j==0 else 0))),'XYZ').to_quaternion())
                    a=s['fist_thumb.'+S](t)+fi*.7; [Q.setdefault('thumb%d.%s'%(j+1,S),[]).append(Euler((D(k*a+c),0,0),'XYZ').to_quaternion()) for j,(k,c) in enumerate(((22,4),(34,8),(42,8)))]
            if sims:
                for q in sims:
                    o=q.step(M,O,t,kn)
                    if real: [Q.setdefault(n,[]).append(x) for n,x in o.items()]
        s['fx_blink.L'];s['fx_blink.R'];s['fx_wide']; FX={n[3:]:[s[n](t) for t in fs] for n in s.c if n.startswith('fx_')}; low=np.clip(-np.array(s.lidf)/24,0,1)*.36; up=np.clip(np.array(s.lidf)/22,0,1)*.35
        for S in 'LR': FX['blink.'+S]=list(np.maximum(np.array(FX['blink.'+S],float),0)+low*(1-np.clip(np.array(FX['blink.'+S],float),0,1)))
        FX['wide']=list(np.array(FX['wide'],float)+up); s.write(fs,Q,Lc,FX,Ob); return s
    def eyeq(s,S): R=s.rest['eye.'+S].to_3x3(); w=(Matrix.Rotation(D(s.eye[0]),3,'Z')@Matrix.Rotation(D(-s.eye[1]),3,'X')); return (R.inverted()@w@R).to_quaternion()
    def write(s,fs,Q,Lc,FX,Ob):
        r=s.r; r.animation_data_clear(); ad=r.animation_data_create(); a=bpy.data.actions.new(r.name+'_act'); ad.action=a; sl=a.slots.new('OBJECT',r.name); ad.action_slot=sl; bag=a.layers.new('L').strips.new(type='KEYFRAME').channelbag(sl,ensure=True); n=len(fs)
        def fc(path,i,v,grp=None):
            c=bag.fcurves.new(path,index=i); c.keyframe_points.add(n); c.keyframe_points.foreach_set('co',np.c_[fs,v].astype(np.float32).ravel()); c.keyframe_points.foreach_set('interpolation',np.full(n,1,np.int32)); c.update()
        for b,q in Q.items():
            pb=r.pose.bones[b]; pb.rotation_mode='QUATERNION'; q=np.array([tuple(x) for x in q]); 
            for i in range(1,n): 
                if (q[i]*q[i-1]).sum()<0: q[i]*=-1
            [fc('pose.bones["%s"].rotation_quaternion'%b,i,q[:,i]) for i in range(4)]
        for b,l in Lc.items():
            l=np.array([tuple(x) for x in l])
            if np.abs(l).max()>1e-6: [fc('pose.bones["%s"].location'%b,i,l[:,i]) for i in range(3)]
        for k,v in FX.items(): fc('["%s"]'%k,0,np.array(v))
        r.rotation_mode='QUATERNION'; q=np.array([tuple(m.to_quaternion()) for m in Ob]); 
        for i in range(1,n):
            if (q[i]*q[i-1]).sum()<0: q[i]*=-1
        l=np.array([tuple(m.to_translation()) for m in Ob]); [fc('location',i,l[:,i]) for i in range(3)]; [fc('rotation_quaternion',i,q[:,i]) for i in range(4)]
    # ---- secondary motion
    def springset(s):
        S_=[]; has=lambda n: n in s.b; h=s.h
        for t in('A','B'):
            if has('scarf%s1'%t): S_.append(Chain(s,['scarf%s%d'%(t,i) for i in range(1,5)],stiff=.10,damp=.90,grav=.9,torso=True))
        if has('braid1'): S_.append(Chain(s,['braid1','braid2','braid3'],stiff=.10,damp=.90,grav=1.,torso=True))
        for n in('hairF','hairL','hairR','hairB'):
            if has(n): S_.append(Chain(s,[n],stiff=.42,damp=.80,grav=0.,lim=30))
        for S in 'LR':
            if has('ear.'+S): S_.append(Chain(s,['ear.'+S],stiff=.50,damp=.72,grav=0.,lim=22,pose=lambda t,S=S: s['ear.'+S](t)+s['ears'](t)))
        if has('satchel'): S_.append(Chain(s,['satchel'],stiff=.05,damp=.93,grav=1.,lim=50))
        for i in range(8):
            if has('skirt%d'%i): S_.append(Chain(s,['skirt%d'%i],stiff=.20,damp=.80,grav=.25,lim=78,skirt=i))
        return S_
def pathobj(keys,head=None):
    """Root motion through (frame, (x,y,z), heading, ease) keys."""
    c,h=Ch(),Ch(); c.k=[(k[0],np.array(k[1],float),k[3] if len(k)>3 else 'io') for k in keys]; h.k=[(k[0],k[2],k[3] if len(k)>3 else 'io') for k in keys]; return lambda t: Matrix.Translation(Vector(c(t)))@Matrix.Rotation(D(h(t)),4,'Z')
def handm(pos,palm,fingers):
    """Hand matrix: palm normal direction, finger direction, wrist position."""
    y=Vector(fingers).normalized(); z=Vector(palm); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); m=Matrix((x,y,z)).transposed().to_4x4(); m.translation=Vector(pos); return m
def grip(p,S,point,palm,fingers,deep=.55,off=None):
    """Hand placed so that the palm touches point. palm = direction the palm faces (into the object)."""
    L=p.b['hand.'+S].length; m=handm((0,0,0),palm,fingers); m.translation=Vector(point)-(m.to_3x3()@Vector((0,L*deep,(off if off is not None else .020*p.h)))); return m
class Chain:
    """Verlet chain on rig bones, in world space, with drag, wind, torso and thigh collision."""
    def __init__(s,p,names,stiff,damp,grav,torso=False,lim=None,pose=None,skirt=None):
        s.p,s.n,s.k,s.d,s.g,s.torso,s.lim,s.pose,s.sk=p,names,stiff,damp,grav,torso,lim,pose,skirt; b=p.b; s.par=b[names[0]].parent.name; s.J=[b[names[0]].head_local.copy()]+[b[n].tail_local.copy() for n in names]; s.L=[(s.J[i+1]-s.J[i]).length for i in range(len(names))]; s.x=None
    def step(s,M,O,t,kn):
        p=s.p; W=O@M[s.par]@p.rest[s.par].inverted(); J=[j.copy() for j in s.J]
        if s.pose: a=s.pose(t); sg=1 if s.n[0].endswith('L') else -1; J[1]=J[0]+Matrix.Rotation(D(a)*-sg,3,'Y')@(J[1]-J[0])
        R=[W@j for j in J]
        if s.x is None: s.x=[r.copy() for r in R]; s.v=[Vector((0,0,0)) for _ in R]
        s.x[0]=R[0].copy(); sub=4; h=p.h; wind=p.wind(t,R[0])
        for _ in range(sub):
            for i in range(1,len(R)):
                f=(R[i]-R[0]) if len(R)==2 else (s.x[i-1]+(R[i]-R[i-1])-s.x[0]); tgt=s.x[0]+f; v=s.v[i]*(s.d**(1/1.)); v+=(tgt-s.x[i])*s.k*.55; v+=Vector((0,0,-9.8*s.g/(24*sub)**2)); v+=wind/(24*sub)**2*(3.2 if s.g else 1.2); s.v[i]=v; s.x[i]=s.x[i]+v
            for i in range(1,len(R)):
                d=s.x[i]-s.x[i-1]; q=s.x[i-1]+d.normalized()*s.L[i-1]
                if s.torso:
                    for bn,rr,back in(('chest',.150,0),('spine1',.165,0),('hips',.175,0)):
                        A=O@M[bn]; c=A@Vector((0,p.b[bn].length*.5,0)); u=q-c; ax=(A.to_3x3()@Vector((0,1,0))).normalized(); a=u.dot(ax); rad=u-ax*a; rm=rr*h*(1.0 if h<1.2 else .98)
                        if abs(a)<.11*h and rad.length<rm: q=q+rad.normalized()*(rm-rad.length)
                if s.sk is not None:
                    for hip,k_,rf in [(kn[S][0],kn[S][1],1.) for S in 'LR']+[(kn[S][1],kn[S][3],.92) for S in 'LR']:
                        a_,b_=O@hip,O@k_; ab=b_-a_; th=2*math.pi*s.sk/8; out=(O@M['hips']).to_3x3()@(p.rest['hips'].to_3x3().inverted()@Vector((math.sin(th),-math.cos(th),0))); rr=(.092 if h<1.3 else .054)*h*rf*p.drape
                        hc=(O@M['hips']).translation
                        for fr in (1.,.72,.45):   # test the whole length of the cloth panel, not only its hem
                            pt=s.x[0]+(q-s.x[0])*fr; u=max(0,min(1,(pt-a_).dot(ab)/ab.length_squared)); lg=a_+ab*u; e=pt-lg
                            if (lg-hc).dot(out)<.12*rr: continue   # a leg on the other side cannot push this panel
                            if e.length<rr*2.0:
                                pen=rr-e.dot(out)
                                if pen>0 and pen<rr*2.4: q=q+out*pen*.8/fr
                if p.floor is not None and q.z<p.floor: q.z=p.floor; q=s.x[i-1]+(q-s.x[i-1]).normalized()*s.L[i-1]; q.z=max(q.z,p.floor-.02)
                s.v[i]+=(q-s.x[i])*.6; s.x[i]=q
                if s.lim:
                    r0=(R[i]-R[i-1]).normalized(); d=(s.x[i]-s.x[i-1]).normalized(); an=r0.angle(d,0.)
                    if an>D(s.lim): ax=r0.cross(d).normalized(); s.x[i]=s.x[i-1]+Matrix.Rotation(D(s.lim),3,ax)@r0*s.L[i-1]; s.v[i]*=.5
        out={}; pm=W; Wi=(O).inverted()
        for i,n in enumerate(s.n):
            A=pm@p.rest[n]; d=(s.x[i+1]-s.x[i]).normalized(); y=(A.to_3x3()@Vector((0,1,0))).normalized(); q=y.rotation_difference(d); B=q.to_matrix().to_4x4()@A.to_3x3().to_4x4(); out[n]=(A.to_3x3().normalized().inverted()@B.to_3x3().normalized()).to_quaternion(); B.translation=s.x[i]; pm=B@p.rest[n].inverted()
        return out
