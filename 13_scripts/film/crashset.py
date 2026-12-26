"""The ledge above the frozen fjord. Train runs +X at z 0, mountain on +Y, water on -Y."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C
ICE=-27.
def ground(x,y,fine=False):
    x,y=np.asarray(x,float),np.asarray(y,float); p=np.c_[x.ravel(),y.ravel()]; u=y.ravel(); n=C.fbm(p,1/26.,4,5)*3.4+C.fbm(p,1/8.,3,9)*.9; r=C.fbm(p,1/19.,4,2,.55,True)*3.2-1.2; w=C.smoothstep(4.6,13,np.abs(u)); up=np.maximum(u-4.4,0); dn=np.maximum(-u-4.4,0); z=up*.80+C.smoothstep(0,40,up)*up*.18-dn*(.70+.78*C.smoothstep(0,7,dn))+(n+r*(u<0)*.8+r*(u>8)*.9)*w-.38; sh=C.smoothstep(ICE+3.4,ICE-.6,z); z=np.where(u<0,np.maximum(z,ICE-1.5)*(1-0*sh),z)
    if fine: z=z+(C.fbm(p,1/2.6,4,11)*.32+C.fbm(p,1/.8,3,13)*.07)*C.smoothstep(3.6,6.,np.abs(u))
    return z.reshape(x.shape)
def build(s,fine=True,far=True,trees=True,wide=False):
    from real import kit as R, worlds as RW
    from lcd import mat as M
    from chars.parts import sweep, flat, merge
    X=np.arange(-230,250,1.1) if wide else np.arange(-78,96,.42 if fine else .8); W=(-228,248) if wide else (-78,96); Y=np.concatenate([np.arange(-33,14,.36),np.arange(14,60,.8),np.arange(60,300,3.)]); xx,yy=np.meshgrid(X,Y,indexing='ij'); z=ground(xx,yy,True); n=len(Y); i,j=np.meshgrid(np.arange(len(X)-1),np.arange(n-1),indexing='ij'); b=(i*n+j).ravel(); hz=('#7f86b4',6000.,.72); g=C.mesh('CR_ground',np.c_[xx.ravel(),yy.ravel(),z.ravel()],np.c_[b,b+n,b+n+1,b+1],mat=R.alp(bpy.data.materials.new('CR_alp'),True,cover=.50,haze=hz),finish_=False); g.data.shade_smooth()
    st=M.P('steel',suffix='crrail'); wd=M.P('wood_dark',suffix='crsl',grain_axis='y'); L=np.array([(x,0,0) for x in np.linspace(*W,60)]); C.mesh('CR_rails',*(lambda q:(q[0],q[1]))(merge([(*sweep(L+[0,k*.6,-.075],flat(.07,.15,10,.4),up=(0,0,1))[:2],None) for k in(1,-1)])),mat=st,smooth=40); sl=C.mesh('CR_sleeper',[(a*.12,c*1.05,e*.08) for a in(-1,1) for c in(-1,1) for e in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat=wd,bevel=.01); sl.hide_render=True; p=np.array([(x,0,-.22) for x in np.arange(*W,.62)]); rg=np.random.default_rng(2); C.scatter('CR_sleepers',sl,p,np.c_[0*p[:,:2],rg.normal(0,.02,len(p))])
    if trees: R.forest('CRup',g,1300 if wide else 420,2.,80.,.45,box=(W[0],13,W[1],120),lod=1,hmin=9,hmax=19,seed=4,clump=1/30.); R.forest('CRdn',g,190 if wide else 70,-25.,-3.,.30,box=(W[0],-30,W[1],-6),clear=[(14,-16,24)],lod=1,hmin=5,hmax=11,seed=6,clump=1/18.); R.forest('CRfar',g,2600 if wide else 900,30.,300.,.45,box=(W[0],60,W[1],300),lod=2,hmin=10,hmax=20,seed=8)
    if far: mt=R.alp(bpy.data.materials.new('CR_far'),False,cover=.62,haze=hz); d=R.dem('lauterbrunnen',(60,1720),.42,0,clear=[(9,60,180,420)],zoff=-300,mat=mt,crop=(.10,.05,.95,.95),sink=160); R.forest('CRdem',d,9000,-200,430,.60,box=(-1700,250,1900,3000))
    R.sky('belfast_sunset_puresky',.62,20,cam=1.05,sat=1.15,tint='#cdd8ff'); RW.sun(7.,-38,6.,'#ffab7c'); s.cam.data.clip_end=60000; s.real=True; s.expo=.55; return g
def sim(): return dict(np.load(C.path('09_cameras','crash.npz')))
def poses(q,wetz=ICE+1.6):
    """Physics up to the water, then drag, buoyancy and a nose-down plunge for engine and tender."""
    hit=int(q['hit']); out={}
    for k in('LOCO','TENDER','CARRIAGE_A','CARRIAGE_END'):
        M=[Matrix(m.tolist()) for m in q[k]]; 
        if k in('LOCO','TENDER'):
            ce=Vector((0,-.35,1.95)) if k=='LOCO' else Vector((0,5.95,1.45)); w=next((i for i,m in enumerate(M) if (m@ce).z<wetz and i>hit),None)
            if w:
                c0=M[w]@ce; v=(c0-M[w-3]@ce)/3*24; f=(M[w].to_3x3()@Vector((0,-1,0))).normalized(); h=Vector((f.x,f.y-.25,0)).normalized(); down=(h*.62+Vector((0,0,-.78))).normalized(); r=Vector((0,0,1)).cross(-down).normalized(); u=(-down).cross(r).normalized(); T=Matrix((r,-down,u)).transposed().to_quaternion() if False else (-down).to_track_quat('Y','Z'); q0=M[w].to_quaternion(); pos=c0.copy(); 
                for i in range(w,len(M)):
                    t=(i-w)/24; pos=pos+v/24; v=Vector((v.x*.965,v.y*.965,v.z+(-3.4-v.z)*.055)); R3=q0.slerp(T,min(1,t/1.5)**1.4*(1. if k=='LOCO' else .8)); M[i]=Matrix.Translation(pos)@R3.to_matrix().to_4x4()@Matrix.Translation(-ce)
                out[k+'_wet']=w
        out[k]=M
    return hit,out
def ride(s,h,P,f0sim,wheel=13.,hide=None):
    """Drive the real train from the physics. f0sim = simulation frame at shot frame 1."""
    from rail import loco as LO
    tr=h['train']; tr.matrix_world=Matrix(); rng=range(-4,s.n+5)
    for k,r in h['roots'].items():
        r.rotation_mode='QUATERNION'; pv=None
        for f in rng: m=P[k][min(max(f0sim+f-1,0),len(P[k])-1)]@Matrix.Translation((0,LO.GAP[k],0)); qn=m.to_quaternion(); qn=-qn if pv is not None and qn.dot(pv)<0 else qn; pv=qn.copy(); r.location=m.translation; r.rotation_quaternion=qn; r.keyframe_insert('location',frame=f); r.keyframe_insert('rotation_quaternion',frame=f)
    for f in(rng[0],rng[-1]): tr['dist']=f*wheel/24; tr.keyframe_insert('["dist"]',frame=f)
