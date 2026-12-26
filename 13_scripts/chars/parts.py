"""Garments, hair, props for characters. Every part is a real mesh with thickness, folds and stitching, skinned to the shared rig."""
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from lcd import core as C, mat as M
R=np.random.default_rng
LOD=[False]   # background cast: coarser cloth, fewer strands and stitches
def nrm(a): a=np.asarray(a,float); return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def grid_faces(nu,nv,cu=False,cv=False,flip=False):
    i,j=np.meshgrid(np.arange(nu if cu else nu-1),np.arange(nv if cv else nv-1),indexing='ij'); i,j=i.ravel(),j.ravel(); a=i*nv+j; b=((i+1)%nu)*nv+j; c=((i+1)%nu)*nv+(j+1)%nv; d=i*nv+(j+1)%nv; f=np.c_[a,b,c,d]; return f[:,::-1] if flip else f
def crv(p,n):
    """Catmull-Rom through points, n samples evenly spaced by length."""
    p=np.asarray(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,24,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    o=np.vstack(o+[p[-1:]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.c_[[np.interp(u,s,o[:,k]) for k in range(3)]].T
def frames(p,up=(0,0,1),closed=False):
    """Tangent and two normals along a path without twist."""
    t=nrm(np.gradient(p,axis=0)) if not closed else nrm(np.roll(p,-1,0)-np.roll(p,1,0)); n=np.zeros_like(p); a=np.asarray(up,float); a=a-t[0]*(a@t[0]); 
    if np.linalg.norm(a)<1e-3: a=np.cross(t[0],[1,0,0])
    n[0]=nrm(a)
    for i in range(1,len(p)): v=n[i-1]-t[i]*(n[i-1]@t[i]); n[i]=nrm(v)
    return t,n,np.cross(t,n)
def sweep(p,prof,scale=None,up=(0,0,1),closed=False,caps=True,twist=None):
    """prof: (k,2) closed cross-section (n,b) or function(i)->(k,2). Returns verts, faces, uv(length m, around 0..1)."""
    p=np.asarray(p,float); t,n,b=frames(p,up,closed)
    if closed: p,t,n,b=[np.vstack([x,x[:1]]) for x in(p,t,n,b)]; closed=False; caps=False; scale=None if scale is None else np.r_[scale,scale[0]]; f0=prof; prof=(lambda i:f0(i%(len(p)-1))) if callable(f0) else f0
    m=len(p); V=[]; f=prof if callable(prof) else (lambda i: prof)
    for i in range(m):
        q=np.asarray(f(i),float)*(1 if scale is None else scale[i]); 
        if twist is not None: a=twist[i]; q=q@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
        V.append(p[i]+q[:,:1]*n[i]+q[:,1:]*b[i])
    k=len(V[0]); V=np.vstack(V); F=[tuple(x) for x in grid_faces(m,k,closed,True)]
    if caps and not closed: F+=[tuple(range(k))[::-1],tuple((m-1)*k+j for j in range(k))]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; uv=np.c_[np.repeat(s,k),np.tile(np.arange(k)/k,m)]; return V,F,uv
def circ(r,k=10,ry=None): a=np.linspace(0,2*np.pi,k,endpoint=False); return np.c_[np.cos(a)*r,np.sin(a)*(ry or r)]
def flat(w,h,k=16,pw=.55):
    """Rounded flat strap / ribbon section: h thick along n, w wide along b."""
    a=np.linspace(0,2*np.pi,k,endpoint=False); s=lambda x: np.sign(x)*np.abs(x)**pw; return np.c_[s(np.cos(a))*h/2,s(np.sin(a))*w/2]
def merge(parts):
    V,F,U=[],[],[]; o=0
    for q in parts: v,f=q[0],q[1]; V.append(v); F+=[tuple(int(i)+o for i in x) for x in f]; U.append(q[2] if len(q)>2 and q[2] is not None else np.zeros((len(v),2))); o+=len(v)
    return np.vstack(V),F,np.vstack(U)
def ball(c,r,nu=14,nv=9):
    u=np.linspace(0,2*np.pi,nu,endpoint=False); w=np.linspace(0.001,np.pi-.001,nv); r=np.broadcast_to(np.asarray(r,float),3); V=np.array([[math.cos(a)*math.sin(b),math.sin(a)*math.sin(b),math.cos(b)] for b in w for a in u])*r+c; return V,[tuple(x) for x in grid_faces(nv,nu,False,True,True)]+[tuple(range(nu)),tuple((nv-1)*nu+j for j in range(nu))[::-1]],None
def lathe(prof,n=28,c=(0,0,0),rot=None):
    a=np.linspace(0,2*np.pi,n,endpoint=False); p=np.asarray(prof,float); V=np.array([[r*math.cos(t),r*math.sin(t),z] for r,z in p for t in a]); V=V@np.asarray(rot).T if rot is not None else V; F=[tuple(x) for x in grid_faces(len(p),n,False,True,True)]
    if p[0,0]>1e-4: F.append(tuple(range(n)))
    if p[-1,0]>1e-4: F.append(tuple((len(p)-1)*n+j for j in range(n))[::-1])
    return V+c,F,None
def rot_to(z,x=(1,0,0)): z=nrm(z); x=np.asarray(x,float); x=x-z*(x@z); x=nrm(x) if np.linalg.norm(x)>1e-6 else nrm(np.cross(z,[0,1,.1])); return np.c_[x,np.cross(z,x),z]
def bvh(o): me=o.data; return BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
def torso_bvh(o):
    """Surface of a coat without its sleeves, so belts, flaps and straps never jump to an arm."""
    me=o.data; g={x.index for x in o.vertex_groups if x.name.split('.')[0] in('uparm','forearm','hand')}; w=np.array([sum(q.weight for q in v.groups if q.group in g) for v in me.vertices]); return BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons if max(w[i] for i in p.vertices)<.42])
def cast(b,p,d,off=0.,dist=5.):
    """Project points along directions onto a surface; returns points and normals."""
    P,N=[],[]
    for a,q in zip(np.asarray(p,float),np.broadcast_to(np.asarray(d,float),np.shape(p))):
        h=b.ray_cast(Vector(a),Vector(q),dist)
        if h[0] is None: h=b.find_nearest(Vector(a))
        n=np.array(h[1]); n=n if n@q<0 else -n; P.append(np.array(h[0])+n*off); N.append(n)
    return np.array(P),np.array(N)
def near(b,p,off=0.):
    P,N=[],[]
    for a in p: h=b.find_nearest(Vector(a)); n=np.array(h[1]); P.append(np.array(h[0])+n*off); N.append(n)
    return np.array(P),np.array(N)
def stitches(p,nr,pitch=.011,ln=.0065,r=.0011,cross=False,slant=0.):
    """Thread stitches along a path lying on a surface: small bowed capsules, or slanted whip stitches."""
    if LOD[0]: pitch*=2.2; ln*=1.8; r*=1.3
    p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; k=max(2,int(s[-1]/pitch)); out=[]
    for u in np.linspace(pitch/2,s[-1]-pitch/2,k):
        c=np.array([np.interp(u,s,p[:,j]) for j in range(3)]); n=nrm([np.interp(u,s,nr[:,j]) for j in range(3)]); t=nrm([np.interp(min(u+.002,s[-1]),s,p[:,j])-np.interp(max(u-.002,0),s,p[:,j]) for j in range(3)]); b=np.cross(n,t); d=nrm(b+t*slant) if cross else nrm(t+b*slant); L=ln/2
        q=np.array([c-d*L-n*r*.8,c-d*L*.55+n*r*.6,c+n*r*.9,c+d*L*.55+n*r*.6,c+d*L-n*r*.8]); V,F,_=sweep(q,circ(r,5),np.array([.6,1,1,1,.6]),up=n); out.append((V,F,None))
    return merge(out)
def remesh(name,parts,size,smooth=3,c=None):
    """Fuse closed overlapping shells into one skin (voxel union), then relax."""
    size*=1.7 if LOD[0] else 1.; V,F,_=merge(parts); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); me.update(); o=bpy.data.objects.new(name,me); C.link(o,c); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=size; m.adaptivity=0; C.apply_mods(o); me=o.data; v=C.co(me); e=C.edges(me)
    for _ in range(smooth): v=C.smooth_field(v,e,1); w=C.smooth_field(v,e,1); v=v+(v-w)*.96
    C.set_co(me,v); return o
def part(name,vf,mat,c=None,smooth=60,uv=False):
    v,f=vf[0],vf[1]; return C.mesh(name,v,f,c,mat,smooth=smooth,uv=vf[2] if uv else None)
# ------------------------------------------------ skinning
def bind(o,ch,mode='skin',bones=None,k=6,smooth=4,skirt=None,keys=False):
    """mode 'rigid:<bone>' or 'skin' (nearest body skin, optionally only from given bone name starts). skirt=(z_top,z_bottom) hands the hem to the skirt bones."""
    me=o.data; v=C.co(me); n=len(v); nm=ch['wn']
    if mode.startswith('rigid:'): g=o.vertex_groups.new(name=mode[6:]); g.add(list(range(n)),1.,'REPLACE')
    else:
        W=ch['W']; ok=np.ones(len(W),bool) if bones is None else (W[:,[i for i,b in enumerate(nm) if any(b.startswith(x) for x in bones)]].sum(1)>.5); ix=np.where(ok)[0]; kd=KDTree(len(ix))
        for a,i in enumerate(ix): kd.insert(Vector(ch['v'][i]),int(i))
        kd.balance(); w=np.zeros((n,len(nm)))
        for i,p in enumerate(v):
            for _,j,d in kd.find_n(Vector(p),k): w[i]+=W[j]/(d+.004)
        if bones is not None: w[:,[i for i,b in enumerate(nm) if not any(b.startswith(x) for x in bones)]]=0
        w/=np.maximum(w.sum(1,keepdims=True),1e-9); w=C.smooth_field(w,C.edges(me),smooth); names=list(nm)
        if skirt:
            zt,zb,N=skirt[0],skirt[1],8; t=C.smoothstep(zt,zb,v[:,2])**.8*(skirt[2] if len(skirt)>2 else 1.); a=np.arctan2(v[:,0]-ch['N']['hips'][0][0],-(v[:,1]-ch['N']['hips'][0][1])); arm=w[:,[i for i,b in enumerate(nm) if b.split('.')[0] in('uparm','forearm','hand','clav')]].sum(1); t*=1-np.clip(arm*2,0,1); S=np.zeros((n,N))
            for q in range(N): d=np.abs((a-q*2*np.pi/N+np.pi)%(2*np.pi)-np.pi)/(2*np.pi/N); S[:,q]=np.clip(1-d,0,1)
            for i,b in enumerate(nm):
                if b.startswith('thigh') or b.startswith('shin'): w[:,nm.index('hips')]+=w[:,i]*(1-arm); w[:,i]*=arm
            w=np.c_[w*(1-t[:,None]),S*t[:,None]]; names+=['skirt%d'%q for q in range(N)]
        for i,b in enumerate(names):
            q=np.where(w[:,i]>.004)[0]
            if len(q):
                g=o.vertex_groups.new(name=b)
                for x in q: g.add([int(x)],float(w[x,i]),'REPLACE')
    ch['objs'].append((o,keys)); return o
# ------------------------------------------------ garments
def torso_outline(ch,z,th,dz=.018,arms=False,legs=True):
    """Support function of the body slice at height z: the taut outline cloth would follow."""
    v,W,nm=ch['v'],ch['W'],ch['wn']; ex=('uparm','forearm','hand','index','middle','ring','pinky','thumb','head')+(() if legs else ('thigh','shin'))+('shin','foot','toe'); m=(np.abs(v[:,2]-z)<dz)&(W[:,[i for i,b in enumerate(nm) if b.split('.')[0].rstrip('123') in ex or b.split('.')[0] in ex]].sum(1)<.45)
    if m.sum()<6: m=np.argsort(np.abs(v[:,2]-z)+10*(W[:,[i for i,b in enumerate(nm) if b.split('.')[0] in('uparm','forearm','hand')]].sum(1)>.4))[:40]
    p=v[m]; c=np.array([0,(p[:,1].min()+p[:,1].max())/2]); d=np.c_[np.sin(th),-np.cos(th)]; return c,np.max((p[:,:2]-c)@d.T,axis=0)
def coat_shell(ch,lv,n=128,folds=9,seed=1,thick=.012,inner=.35):
    """lv: list of (z, ease, extra_front, fold_amp) from hem to neck. Closed shell with a real open hem."""
    th=np.linspace(0,2*np.pi,n,endpoint=False); lv=np.asarray(lv,float); z=np.concatenate([np.linspace(lv[i,0],lv[i+1,0],max(2,int(abs(lv[i+1,0]-lv[i,0])/.012)),endpoint=False) for i in range(len(lv)-1)]+[[lv[-1,0]]]); r_=R(seed); ph=r_.uniform(0,6.28,4); out=[]
    for i,q in enumerate(z):
        e,fr,fa=[np.interp(q,lv[:,0],lv[:,k]) for k in (1,2,3)]; c,r=torso_outline(ch,max(q,ch['crotch']-.10*ch['h']),th); r=r+e+fr*np.maximum(np.cos(th),0)**2; w=np.sin(folds*th+ph[0]+.7*np.sin(2*th+ph[1])+q*6)+.45*np.sin((folds*2+1)*th+ph[2]+q*11); w=np.sign(w)*np.abs(w)**.75; r=r+fa*w; out.append(np.c_[c[0]+np.sin(th)*r,c[1]-np.cos(th)*r,np.full(n,q)])
    out=np.array(out); V=[*out[::-1]]; ctr=out.mean(1,keepdims=True); inn=[]; k=int(len(out)*inner)
    for i in range(k): d=out[i]-ctr[i]; l=np.linalg.norm(d,axis=1,keepdims=True); inn.append(ctr[i]+d*(l-thick)/l)
    V=np.array(V+inn); m=len(V); F=[tuple(x) for x in grid_faces(m,n,False,True)]+[tuple(range(n)),tuple((m-1)*n+j for j in range(n))[::-1]]; return V.reshape(-1,3),F,None
def sleeve(ch,S,r0,r1,r2,seed=2,cuff=0.,amp=.006,end=1.0,n=44,start=.35):
    """Tube from inside the shoulder to the wrist: bunching at the elbow and above the cuff."""
    N=ch['N']; sh,el,wr=N['uparm.'+S][0],N['uparm.'+S][1],N['forearm.'+S][1]; cl=N['clav.'+S][0]; a=cl+(sh-cl)*start; p=crv([a,sh+(0,0,.0),(sh+el)/2+(0,.0,0),el,(el+wr)/2,el+(wr-el)*end],90); s=np.linspace(0,1,90); L=np.linalg.norm(sh-a); T=L+np.linalg.norm(el-sh)+np.linalg.norm(wr-el)*end; se=(L+np.linalg.norm(el-sh))/T; ss=L/T; r=np.interp(s,[0,ss,se,1],[r0*.9,r0,r1,r2]); rg=R(seed+(S=='L')); ph=rg.uniform(0,6.28,5); t,nr,b=frames(p,(0,1,0)); th=np.linspace(0,2*np.pi,n,endpoint=False); V=[]
    for i,u in enumerate(s):
        g=np.exp(-((u-se)/.10)**2)*1.1+np.exp(-((u-.97)/.13)**2)*1.35+.28; k=2*np.pi*(13+3*np.sin(3*u+ph[3])); w=np.sin(k*u+1.6*np.sin(th+ph[0])+.8*np.sin(2*th+ph[1])+ph[2]); w=np.maximum(w,-.35)**1; q=r[i]+amp*g*w+amp*.6*np.sin(3*th+5*u+ph[4]); V.append(p[i]+np.cos(th)[:,None]*q[:,None]*nr[i]+np.sin(th)[:,None]*q[:,None]*b[i])
    V=np.vstack(V); return V,[tuple(x) for x in grid_faces(90,n,False,True)]+[tuple(range(n))[::-1],tuple(89*n+j for j in range(n))],None
def relief(o,amp,scale,seed=0,stretch=(1,1,1),oct=4,mask=None):
    me=o.data; v=C.co(me); n=C.normals(me); d=C.fbm(v*np.asarray(stretch),scale,oct,seed)*amp; C.set_co(me,v+n*(d if mask is None else d*mask)[:,None])
# ------------------------------------------------ hair
def clump(root,nr,dirs,length,width,thick,rg,curl=.0,n=14,k=9,lift=.012,ridges=4,tip=.03,strands=0):
    """One lock: lens section with ridges, swept along dirs (list of unit directions blended along the lock)."""
    root=np.asarray(root,float); D=nrm(np.asarray(dirs,float)); p=[root-np.asarray(nr)*.006]; st=length/(n-1)
    for i in range(n-1): u=i/(n-2)*(len(D)-1); a=int(min(u,len(D)-2)) if len(D)>1 else 0; d=nrm(D[a]*(1-(u-a))+D[min(a+1,len(D)-1)]*(u-a)); p.append(p[-1]+d*st)
    p=np.array(p); p[:,:]+=np.asarray(nr)*(lift*np.sin(np.linspace(0,np.pi*.8,n)))[:,None]; t,nn,b=frames(p,nr); 
    if curl: a=np.linspace(0,1,n)**1.5*curl; p=p+b*(np.sin(a*3.)*length*.10)[:,None]
    u=np.linspace(0,1,n); w=(np.interp(u,[0,.10,.40,.78,.93,1],[.60,.92,1.,.70,.34,tip])); a=np.linspace(0,2*np.pi,k*2,endpoint=False); sec=np.c_[np.sin(a)*(thick/2)*(1+.22*np.cos(a*ridges*2+rg.uniform(0,6))),np.cos(a)*width/2]; sec[:,0]+=thick*.35*(1-(sec[:,1]/(width/2))**2)*0
    V,F,uv=sweep(p,sec,w,up=nr,twist=np.linspace(0,rg.normal(0,.35),n)); uv=np.c_[np.tile(np.arange(k*2)/(k*2),n)+rg.uniform(0,50),np.repeat(u,k*2)*length*8+rg.uniform(0,50)]
    if strands:
        S=[(V,F,uv)]; m=n+1; uu=np.linspace(0,1.10,m); P3=np.c_[[np.interp(np.minimum(uu,1),u,p[:,q]) for q in range(3)]].T+t[-1]*(np.maximum(uu-1,0)*length)[:,None]; NN=nrm(np.c_[[np.interp(np.minimum(uu,1),u,nn[:,q]) for q in range(3)]].T); BB=nrm(np.c_[[np.interp(np.minimum(uu,1),u,b[:,q]) for q in range(3)]].T); ww=np.interp(uu,[0,.10,.40,.78,1.1],[.62,.95,1.02,.86,.45]); tri=np.array([[1,0],[-.5,.87],[-.5,-.87]])
        for _ in range(strands):
            a_=rg.uniform(-1,1); hgt=np.sqrt(max(0,1-a_*a_))*thick*.5*(1 if rg.random()<.8 else -1)+.0006; dv=rg.normal(0,1,2)*width*.16*uu[:,None]**2; q=P3+NN*(hgt*ww+dv[:,0])[:,None]+BB*(a_*width*.5*ww+dv[:,1])[:,None]; r_=rg.uniform(.0005,.0010)*np.interp(uu,[0,.7,1.1],[1,1,.15]); vv=np.concatenate([q[:,None]+(NN*tri[c,0]+BB*tri[c,1])[:,None]*r_[:,None,None] for c in range(3)],1).reshape(-1,3); S.append((vv,[tuple(x) for x in grid_faces(m,3,False,True)],np.c_[np.full(len(vv),rg.uniform(0,90)),np.repeat(uu,3)*length*8]))
        return merge(S)
    return V,F,uv
def hair_mat(name,base,shade,light):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=M.paint(name,base,shade,light,stroke=30,var=.35,rough=.58,bump=.12,edge=.45,cav=.9,space='rest',spec=.28); t=M.T(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); uv=t.n('ShaderNodeUVMap').outputs[0]; q=t.n('ShaderNodeTexNoise',{'Vector':t.stretch(uv,(30,.55,1)),'Scale':1.6,'Detail':3.}).outputs[0]; old=b.inputs['Base Color'].links[0].from_socket
    t.set(b,'Base Color',t.mix(t.rng(q,.34,.66),t.mix(.62,old,M.rgb(shade)),old)); nb=t.n('ShaderNodeBump',{'Strength':.7,'Distance':.0018,'Height':q,'Normal':b.inputs['Normal'].links[0].from_socket}).outputs[0]; t.set(b,'Normal',nb); t.set(b,'Anisotropic',.5); return m
# ------------------------------------------------ face extras
def follow(o,ch,src=None,k=5):
    """Give an attached mesh the face's shape keys by borrowing the nearest skin movement."""
    v=C.co(o.data); b=ch['v'] if src is None else src; hd=np.where(b[:,2]>ch['N']['neck'][0][2])[0]; kd=KDTree(len(hd)); [kd.insert(Vector(b[i]),int(i)) for i in hd]; kd.balance(); I=np.zeros((len(v),k),int); D=np.zeros((len(v),k))
    for i,p in enumerate(v):
        for a,(_,j,d) in enumerate(kd.find_n(Vector(p),k)): I[i,a]=j; D[i,a]=1/(d+.0008)
    D/=D.sum(1,keepdims=True); o.shape_key_add(name='Basis')
    for n,K in ch['K'].items():
        d=(K[I]*D[:,:,None]).sum(1)
        if np.abs(d).max()<2e-5: continue
        s=o.shape_key_add(name=n); s.data.foreach_set('co',(v+d).astype(np.float32).ravel())
def add_keys(o,ch,delta=None):
    v=C.co(o.data); o.shape_key_add(name='Basis')
    for n,K in (delta or ch['K']).items(): s=o.shape_key_add(name=n); s.data.foreach_set('co',(v+K).astype(np.float32).ravel())
