"""Shot assembly: timeline from cues.json, cast loading, camera moves, render modes. Every shot is a function in film/act*.py named S01..S31."""
import bpy, json, math, os, time, numpy as np
from mathutils import Vector, Matrix, Quaternion
from lcd import core as C, mat as M, look as L
from anim import perf as A, props as PR
CUES=json.load(open(C.path('10_audio','cues.json'))); SH={s['id']:s for s in CUES['shots']}; D=math.radians
def nf(i): return int(round(SH[i]['dur']*24))
def ev(shot,name,k=0): """Frame inside the shot of a sound cue.""" ; e=CUES['events'][name]; assert e['shot']==shot,(name,e['shot']); return 1+(e['t'][k]-SH[shot]['start'])*24
def local(shot,key): """Derived cue times (chuffs, hoof_strides, wing_beats, run_steps) as frames of this shot, with neighbours for lead-in.""" ; return [1+(t-SH[shot]['start'])*24 for t in CUES['derived'][key]]
FILES=dict(PIP='pip',CONDUCTOR='conductor',CAPTAIN='captain',SAILOR_A='sailor_a',SAILOR_B='sailor_b',COURIER='courier',CHILD='child',ELF_A='elf_a',ELF_B='elf_b',ELF_C='elf_c',ELF_D='elf_d')
class Shot:
    def __init__(s,i): s.id=i; s.n=nf(i); s.f0,s.f1=1,s.n; s.cast={}; sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,s.n; s.cam=L.cam('CAM_'+i); s.H={}
    def who(s,n,seed=1,copy=None,lo=False):
        c=C.load('01_characters/%s%s.blend'%(FILES[n],'_lo' if lo else ''),n,link_=False)[0]; bpy.context.scene.collection.children.link(c); r=next(o for o in c.objects if o.type=='ARMATURE'); s.cast[copy or n]=r; return A.Perf(r,s.f0-2,s.f1+2,seed)
    def present(s,fn=None):
        r=PR.present(); s.pres=r
        if fn: PR.follow(r,fn,s.f0-2,s.f1+2)
        return r
    def move(s,keys,shake=0.,rate=.35,seed=3,fstop=None,sens=36.):
        """keys: (frame, loc, look, lens[, roll][, ease][, focus point]). Smooth splines through the keys, optional handheld."""
        K=[dict(zip(('t','p','q','l','r','e','f'),list(k)+[None]*(7-len(k)))) for k in keys]; c=s.cam; c.data.sensor_width=sens; c.rotation_mode='QUATERNION'; T=[k['t'] for k in K]; prev=None
        get=lambda n,d: np.array([d if k[n] is None else k[n] for k in K],float)
        P_,Q_,Ln,Ro=get('p',0),get('q',0),get('l',35),get('r',0); Fo=np.array([(k['f'] if k['f'] is not None else k['q']) for k in K],float); E=[k['e'] or 'io' for k in K]
        def ip(X,t):
            if t<=T[0] or len(T)==1: return X[0]
            if t>=T[-1]: return X[-1]
            i=next(i for i in range(1,len(T)) if t<=T[i]); a,b=T[i-1],T[i]; u=(t-a)/(b-a)
            if len(T)==2 or E[i]!='spline': return X[i-1]+(X[i]-X[i-1])*A.ease(E[i],u)
            m=lambda j:(X[min(j+1,len(T)-1)]-X[max(j-1,0)])/(T[min(j+1,len(T)-1)]-T[max(j-1,0)]); h=b-a; return (2*u**3-3*u*u+1)*X[i-1]+(u**3-2*u*u+u)*h*m(i-1)+(-2*u**3+3*u*u)*X[i]+(u**3-u*u)*h*m(i)
        rg=np.random.default_rng(seed); ph=rg.uniform(0,6.28,(3,4)); nz=lambda j,t: sum(math.sin(t/24*2*math.pi*rate*w+ph[j,k])/w**.7 for k,w in enumerate((1.,1.9,3.3,5.7)))/2
        if fstop: c.data.dof.use_dof=True; c.data.dof.aperture_fstop=fstop
        for t in range(s.f0-1,s.f1+2):
            sk=shake(t) if callable(shake) else shake; p,q=Vector(ip(P_,t)),Vector(ip(Q_,t)); d=(q-p).length; q=q+Vector((nz(0,t),nz(1,t),nz(2,t)))*sk*d*.02; p=p+Vector((nz(1,t+9),nz(2,t+5),nz(0,t+3)))*sk*.02; L.aim(c,p,q,float(ip(Ro,t))+nz(2,t+30)*sk*.35); r=c.rotation_quaternion.copy()
            if prev is not None and r.dot(prev)<0: c.rotation_quaternion=-r
            prev=c.rotation_quaternion.copy(); c.data.lens=float(ip(Ln,t)); c.data.dof.focus_distance=max(.1,(Vector(ip(Fo,t))-p).dot(c.rotation_quaternion@Vector((0,0,-1)))); [c.keyframe_insert(k,frame=t) for k in('location','rotation_quaternion')]; c.data.keyframe_insert('lens',frame=t); c.data.dof.keyframe_insert('focus_distance',frame=t)
        for idb in(c,c.data): # straight lines between the per-frame keys: Bezier ends eased the first frame and smeared everything that travels with the camera
            for ly in idb.animation_data.action.layers: [setattr(kp,'interpolation','LINEAR') for st in ly.strips for bg in st.channelbags for fc in bg.fcurves for kp in fc.keyframe_points]
        return s
def setup(mode,pct,spp):
    if mode=='anim': L.settings('CYCLES',pct=pct,samples=spp); r=bpy.context.scene.render; r.image_settings.file_format='JPEG'; r.image_settings.quality=90
    else:
        L.settings('CYCLES',pct=pct,samples=spp)
        if mode=='final': r=bpy.context.scene.render; r.image_settings.file_format='JPEG'; r.image_settings.quality=98   # disk: 1 MB instead of 4 a frame, no visible loss
    bpy.context.scene.render.motion_blur_position='START'
def lips(p,shot,who,k=1.):
    """Open the mouth with the recorded voice."""
    L_=json.load(open(C.path('10_audio','lips.json'))).get(shot,{}).get(who,[0.,0.]); g=lambda t: float(np.interp(t,range(len(L_)),L_))*k; p.fn('fx_jaw',g); p.fn('fx_stretch',lambda t: .22*g(t+.6)); p.fn('fx_uplip',lambda t: .30*g(t)); return p
def hardcuts(cuts):
    """Hold every curve on the frame before a cut inside a shot, so nothing slides or smears across it."""
    for a in bpy.data.actions:
        for ly in a.layers:
            for st in ly.strips:
                for bg in st.channelbags:
                    for fc in bg.fcurves:
                        for k in fc.keyframe_points:
                            if any(abs(k.co.x-(c-1))<.01 for c in cuts): k.interpolation='CONSTANT'
def out(mode,shot): return C.path({'anim':'11_preview_renders/animatic','prev':'11_preview_renders/preview','test':'11_preview_renders/shots','final':'12_final_renders/frames'}[mode],shot,'x')[:-1]
def blur_only_movers(s):
    """Full motion blur re-exports every mesh several times per frame. Blur the camera and whatever really changes place; re-export shapes only for the acting cast and the flying team."""
    sc=bpy.context.scene; m=max(1,s.n//2); sc.frame_set(m); A={o.name:o.matrix_world.copy() for o in bpy.data.objects}; sc.frame_set(m+1); crew=('bench','heavy','walk'); act={r for k,r in s.cast.items() if not k.endswith(crew)}; n=q=0; fast=s.id in('S22','S23','S24','S25','S26','S27')
    for o in bpy.data.objects:
        if not hasattr(o,'cycles'): continue
        a=A.get(o.name); mv=a is not None and sum(abs(a[i][j]-o.matrix_world[i][j]) for i in range(3) for j in range(4))>2e-4; ar=next((x.object for x in o.modifiers if x.type=='ARMATURE'),None) if o.type=='MESH' else None; df=(ar is not None and (ar in act or (fast and ar not in s.cast.values()))) or bool(o.get('fxdeform')); k=o.type=='CAMERA' or mv or df or bool(o.get('fxblur')); o.cycles.use_motion_blur=k; n+=k; q+=df
        if o.type=='MESH': o.cycles.use_deform_motion=df
    C.log(s.id,'blurred',n,'deforming',q); return n
