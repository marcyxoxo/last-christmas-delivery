"""Character bodies: joints, skin weights, proportion remap, face sculpt, expression deltas. All arrays, no Blender objects until make()."""
import bpy, numpy as np, os, math
from lcd import core as C
B={}
def base(sex):
    if sex not in B: B[sex]=dict(np.load(C.path('01_characters','cache','base_%s.npz'%sex)))
    return B[sex]
def _sets(d):
    fi=np.repeat(np.arange(len(d['lt'])),d['lt']); s={}
    for k in np.unique(d['fs']): s[int(k)]=np.unique(d['li'][d['fs'][fi]==k])
    return s
def ring(d,a,b,side=1): s=d.setdefault('_s',None) or d.__setitem__('_s',_sets(d)) or d['_s']; i=np.intersect1d(s[a],s[b]); w=d['v'][i]; m=w[:,0]*side>.004; return w[m].mean(0)
def tip(d,k,side=1): s=d['_s']; w=d['v'][s[k]]; w=w[w[:,0]*side>0]; return w[np.argsort(w[:,2])[:6]].mean(0)
CHAIN=[('hips',None),('spine1','hips'),('spine2','spine1'),('chest','spine2'),('neck','chest'),('head','neck')]
FING={'index':(273,278,283,282),'middle':(273,277,279,272),'ring':(273,280,274,275),'pinky':(273,281,286,276)}
def joints(sex):
    """name -> (head, tail, parent) in base space; left side computed, right mirrored."""
    d=base(sex); f=sex=='female'; k=.918 if f else 1.; J={}
    zs=[.92,1.03,1.16,1.28,1.435,1.52,1.79]; ys=[.012,.012,.018,.026,.034,.018,.0]
    if f: zs=[.90,1.00,1.09,1.17,1.268,1.352,1.62]; ys=[-.002,-.004,.004,.012,.018,.004,-.01]
    P=[np.array([0,y,z]) for y,z in zip(ys,zs)]
    for i,(n,p) in enumerate(CHAIN): J[n]=(P[i],P[i+1],p)
    for S,s in (('L',1),('R',-1)):
        m=np.array([s,1,1.]); g=lambda a,b: ring(d,a,b,1)*m
        sh=(np.array([.128,.018,1.232]) if f else np.array([.190,.022,1.362]))*m; el,wr=g(262,263),g(262,273); hand=(g(273,277)+g(273,280))/2
        J['clav.'+S]=((P[3]+(P[4]-P[3])*.80)*np.array([1,1,1])+np.array([.022,-.004,0])*m*np.array([1,1,1]),sh,'chest'); J['uparm.'+S]=(sh,el,'clav.'+S); J['forearm.'+S]=(el,wr,'uparm.'+S); J['hand.'+S]=(wr,hand,'forearm.'+S)
        for n,(a,b,c,e) in FING.items(): q=[g(a,b),g(b,c),g(c,e),tip(d,e,1)*m]; [J.__setitem__('%s%d.%s'%(n,i+1,S),(q[i],q[i+1],'hand.'+S if i==0 else '%s%d.%s'%(n,i,S))) for i in range(3)]
        q=[g(273,359),g(285,359),g(284,285),tip(d,284,1)*m]; [J.__setitem__('thumb%d.%s'%(i+1,S),(q[i],q[i+1],'hand.'+S if i==0 else 'thumb%d.%s'%(i,S))) for i in range(3)]
        hp=np.array([.082,.0,.875*k if not f else .845])*m; kn,an=g(256,257),g(257,288); an=an*np.array([1,1,.86]); ball=g(316,317); toe=ball+np.array([.012*s,-.075,-.004])
        J['thigh.'+S]=(hp,kn,'hips'); J['shin.'+S]=(kn,an,'thigh.'+S); J['foot.'+S]=(an,ball,'shin.'+S); J['toe.'+S]=(ball,toe,'foot.'+S)
    return J
def tomesh(name,v,lt,li,uv=None,c=None):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index',np.asarray(li,np.int32)); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(lt)[:-1]].astype(np.int32)); me.update(calc_edges=True)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    me.shade_smooth(); o=bpy.data.objects.new(name,me); C.link(o,c); return o
def weights(sex):
    """Heat weights on the base pose, cached. Returns names, matrix (verts x bones)."""
    fn=C.path('01_characters','cache','w_%s.npz'%sex)
    if os.path.exists(fn): q=np.load(fn); return list(q['n']),q['w']
    d=base(sex); J=joints(sex); o=tomesh('wt',d['v'],d['lt'],d['li']); ar=bpy.data.armatures.new('wa'); ao=bpy.data.objects.new('wa',ar); C.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t,p) in J.items(): b=ar.edit_bones.new(n); b.head,b.tail=h,t; b.parent=ar.edit_bones.get(p) if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    names=list(J); W=np.zeros((len(d['v']),len(names)))
    gi={g.index:names.index(g.name) for g in o.vertex_groups if g.name in names}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index,gi[g.group]]=g.weight
    s=_sets(d); hd=names.index('head'); z=d['v'][:,2]; J_=J['head'][0][2]
    face=np.unique(np.concatenate([s[k] for k in (44,45,46,47,48,49,27,28,37,29)])); t=np.zeros(len(z)); t[face]=1; e=C.edges(o.data); t=C.smooth_field(t,e,3); W*=(1-t)[:,None]; W[:,hd]+=t*np.maximum(1,0)
    miss=W.sum(1)<1e-4; C.log(sex,'unweighted',int(miss.sum())); W/=np.maximum(W.sum(1),1e-9)[:,None]; np.savez_compressed(fn,n=np.array(names),w=W.astype(np.float32)); bpy.data.objects.remove(o); bpy.data.objects.remove(ao); return names,W
def remap(sex,scale,headscale=1.):
    """New proportions. scale: bone (without side) -> (length, thickness). Returns transform(points, W) and new joints, feet on z=0."""
    J=joints(sex); N={}; X={}
    def fr(h,t): y=(t-h)/np.linalg.norm(t-h); return y
    for n,(h,t,p) in J.items():
        b=n.split('.')[0]; l,k=scale.get(b,scale.get(b.rstrip('123'),scale.get('fingers',(1,1)) if b[-1] in '123' and b[:5]!='spine' else (1,1)))
        if n=='head': l=k=headscale
        y=fr(h,t); A=k*np.eye(3)+(l-k)*np.outer(y,y); h2=X[p][1]+X[p][0]@(h-J[p][0]) if p else h.copy(); X[n]=(A,h2,h); N[n]=[h2,h2+A@(t-h),p]
    names=list(J); A=np.array([X[n][0] for n in names]); T=np.array([X[n][1]-X[n][0]@X[n][2] for n in names])
    def f(v,W): return np.einsum('vb,bij,vj->vi',W,A,v,optimize=True)+W@T
    d=base(sex); nn,W=weights(sex); v=f(d['v'],W[:,[nn.index(n) for n in names]]); dz=v[:,2].min()
    for n in N: N[n][0]=N[n][0]-[0,0,dz]; N[n][1]=N[n][1]-[0,0,dz]
    T2=T-np.array([0,0,dz]); g=lambda v,W: np.einsum('vb,bij,vj->vi',W,A,v,optimize=True)+W@T2
    return g,N,names,W[:,[nn.index(n) for n in names]],(A[names.index('head')],T2[names.index('head')])
# ------------------------------------------------ face landmarks and expression deltas in base space
def G(v,c,r): r=np.broadcast_to(np.asarray(r,float),3); return np.exp(-.5*(((v-c)/r)**2).sum(1))
def face(sex):
    d=base(sex); s=d.get('_s') or d.__setitem__('_s',_sets(d)) or d['_s']; v=d['v']; F={}
    e=set(); st=np.r_[0,np.cumsum(d['lt'])[:-1]]
    li=d['li']; nx=np.arange(len(li))+1; nx[st+d['lt']-1]=st; F['edges']=np.unique(np.sort(np.c_[li,li[nx]],1),axis=0)
    eye={S:(d['eye'+S].min(0)+d['eye'+S].max(0))/2 for S in 'LR'}; F['eyes']=eye; F['eyeR']=np.ptp(d['eyeL'][:,0])/2; F['s']=s
    m=np.intersect1d(s[47],s[48]); w=v[m]; f=w[:,1]<np.percentile(w[:,1],60); c=m[f][np.argmax(v[m[f],0])]; F['corner']=v[c]*[1,1,1]; mid=np.intersect1d(s[44],s[47]); F['lipz']=v[m[f]][:,2].mean(); F['lipy']=v[mid][:,1].min()
    F['nose']=v[s[45]][np.argmin(v[s[45]][:,1])]*[0,1,1]; jw=v[s[46]]; F['chin']=jw[(abs(jw[:,0])<.01)&(jw[:,1]<jw[:,1].min()+.02)].min(0)*[0,1,1]; F['ear']=v[s[29]][v[s[29]][:,0]>0].mean(0); F['top']=v[:,2].max(); return F
def lidfields(sex):
    """Per eye: upper/lower rim angles as a function of x, and the 1..0 weight from the lid rim out to the socket ring."""
    d=base(sex); F=face(sex); v=d['v']; s=F['s']; E=F['edges']; out={}
    for S,sg in (('L',1),('R',-1)):
        c=F['eyes'][S]; sd=v[:,0]*sg>0; rim=np.intersect1d(s[28],s[37]); rim=rim[sd[rim]]; outer=np.intersect1d(s[27],s[44]); outer=outer[sd[outer]]; reg=np.union1d(np.union1d(s[27],s[28]),s[37]); reg=reg[sd[reg]]
        q=v-c; th=np.arctan2(q[:,2],-q[:,1]); xr=q[rim,0]; o=np.argsort(xr); lo,hi=rim[o[0]],rim[o[-1]]; line=lambda x: np.interp(x,[q[lo,0],q[hi,0]],[q[lo,2],q[hi,2]])
        up=rim[q[rim,2]>=line(q[rim,0])]; dn=rim[q[rim,2]<=line(q[rim,0])]; u=up[np.argsort(q[up,0])]; l=dn[np.argsort(q[dn,0])]
        w=np.zeros(len(v)); inside=np.isin(np.arange(len(v)),reg); fix=np.zeros(len(v),bool); fix[rim]=1; fix[outer]=1; w[rim]=1; ir=np.setdiff1d(s[37][sd[s[37]]],rim); e=E[inside[E[:,0]]&inside[E[:,1]]]
        for _ in range(160):
            a=np.zeros(len(v)); n=np.zeros(len(v)); np.add.at(a,e[:,0],w[e[:,1]]); np.add.at(a,e[:,1],w[e[:,0]]); np.add.at(n,e.ravel(),1); w=np.where(inside&~fix&(n>0),a/np.maximum(n,1),w)
        w[ir]=np.clip(1-(np.linalg.norm(v[ir][:,None]-v[rim][None],axis=2).min(1)/.018),0,1); isup=q[:,2]>=line(q[:,0]); out[S]=dict(c=c,w=w,up=isup,ux=q[u,0],ut=th[u],lx=q[l,0],lt=th[l],rim=rim,uidx=u,lidx=l,reg=reg)
    return out
def lidmove(sex,L,close=1.,lower=.12,widen=0.):
    """close 0..1 brings the rims together; widen opens the upper lid further. Vertices slide over the eyeball."""
    d=base(sex); v=d['v'].copy(); R=face(sex)['eyeR']
    for S,q in L.items():
        r=v-q['c']; i=np.where(q['w']>1e-3)[0]; x=r[i,0]; ut=np.interp(x,q['ux'],q['ut']); lt=np.interp(x,q['lx'],q['lt']); meet=lt+(ut-lt)*lower
        a=np.where(q['up'][i],(meet-ut)*close+widen*.34*np.sqrt(np.clip(1-(x/.036)**2,0,1)),(meet-lt)*close-widen*.10)*C.smoothstep(0,1,q['w'][i])**.8
        y,z=r[i,1].copy(),r[i,2].copy(); ca,sa=np.cos(a),np.sin(a); y2=y*ca+z*sa; z2=-(-y*sa)+0; y2=-( (-y)*ca - z*sa); z2=(-y)*sa+z*ca
        p=np.c_[x,y2,z2]; n=np.linalg.norm(p,axis=1); front=(y2<-.006); need=R+.0022+.0012*q['w'][i]; k=np.where(front&(n<need)&(q['w'][i]>.35),need/np.maximum(n,1e-6),1.); v[i]=q['c']+p*k[:,None]
    return v-d['v']
def shapes(sex):
    """Expression deltas (base space, head units). Mirrored pairs get .L/.R."""
    d=base(sex); F=face(sex); v=d['v']; s=F['s']; E=F['edges']; n=len(v); Z=lambda: np.zeros((n,3)); K={}; ish=np.zeros(n,bool)
    for k in (44,45,46,47,48,49,27,28,37,29,6): ish[s[k]]=1
    L=lidfields(sex); lid=np.zeros(n,bool); [lid.__setitem__(q['reg'],True) for q in L.values()]
    bl=lidmove(sex,L); sd=C.smoothstep(-.004,.004,v[:,0])
    for S,w in (('L',sd),('R',1-sd)): K['blink.'+S]=bl*w[:,None]
    K['wide']=lidmove(sex,L,0,widen=1.); sq=lidmove(sex,L,.42,lower=.55); K['squint']=sq
    # jaw
    hinge=np.array([0,F['ear'][1]+.0,F['ear'][2]-.045]); m=np.zeros(n); m[s[46]]=1; m[s[48]]=1; hard=np.zeros(n,bool); hard[s[47]]=1; hard[np.setdiff1d(s[48],s[47])]=1; m0=m.copy(); m0[s[47]]=0; cz=np.intersect1d(s[47],s[48]); m0[cz]=.5
    m=m0.copy()
    for _ in range(26):
        m=C.smooth_field(m,E,1); m[hard]=m0[hard]
    m*=C.smoothstep(hinge[1]+.03,hinge[1]-.03,v[:,1]); nk=np.zeros(n); nk[s[6]]=1; m*=np.where(nk>0,C.smoothstep(F['chin'][2]-.055,F['chin'][2]+.01,v[:,2]),1); m[~ish]=0
    a=math.radians(21); q=v-hinge; y=-( (-q[:,1])*math.cos(a)-(-q[:,2])*-math.sin(a)*-1 ); r=np.c_[q[:,0]*.985,q[:,1]*math.cos(a)-q[:,2]*math.sin(a)*-1*-1,q[:,2]*math.cos(a)+q[:,1]*math.sin(a)]; K['jaw']=(r-q)*m[:,None]; F['jawmask']=m; F['hinge']=hinge
    co=F['corner']; cx,cy,cz_=co; up=np.array([0,0,1.])
    def corner(dx,dz,dy,rad=(.026,.05,.022)):
        o=Z()
        for g in (1,-1): w=G(v,np.array([cx*g,cy,cz_]),rad); w[lid]*=.2; w[~ish]=0; o+=w[:,None]*np.array([dx*g,dy,dz])
        return o
    ck=lambda dx,dz,dy,r=.024: sum(((lambda w:(w*(~lid)*ish)[:,None]*np.array([dx*g,dy,dz]))(G(v,np.array([.058*g,cy+.018,cz_+.040]),r)) for g in (1,-1)))
    lipc=lambda r: G(v,np.array([0,F['lipy'],F['lipz']]),r)*ish; upl=np.zeros(n); upl[s[47]]=1; upl=C.smooth_field(upl,E,3); lol=np.zeros(n); lol[s[48]]=1; lol=C.smooth_field(lol,E,3); fr=C.smoothstep(F['lipy']+.045,F['lipy']+.012,v[:,1])
    K['smile']=corner(.017,.016,.012)+ck(.003,.008,-.007)+lidmove(sex,L,.16,lower=.75)*.8+(lipc((.02,.03,.012))[:,None]*np.array([0,.003,-.002]))
    K['frown']=corner(-.002,-.015,.003)+(lipc((.02,.03,.014))[:,None]*np.array([0,-.002,.004]))
    K['stretch']=corner(.013,-.003,.008); K['pucker']=corner(-.021,0,-.010,(.024,.05,.024))+(lipc((.024,.03,.016))[:,None]*np.array([0,-.012,0]))
    K['uplip']=((upl*fr*np.exp(-(v[:,0]/.036)**2))[:,None]*np.array([0,-.001,.0095])); K['lolip']=((lol*fr*np.exp(-(v[:,0]/.036)**2))[:,None]*np.array([0,-.001,-.0095]))
    K['press']=((upl*fr)[:,None]*np.array([0,.004,-.0025])+(lol*fr)[:,None]*np.array([0,.004,.0025])); K['puff']=ck(.012,-.004,-.010,.026)
    bz=F['eyes']['L'][2]+.047; by=F['eyes']['L'][1]-.030
    def brow(ix,dz,dx=0,dy=0,r=(.024,.045,.020)):
        o=Z()
        for g in (1,-1): w=G(v,np.array([ix*g,by,bz]),r)*ish; w=w*np.where(lid,.45,1.); o+=w[:,None]*np.array([dx*g,dy,dz])
        return o
    K['browUp']=brow(.042,.017,r=(.036,.05,.022)); K['browDown']=brow(.036,-.0125,-.004,-.002,(.034,.05,.017)); K['browIn']=brow(.018,.016,-.002,r=(.016,.045,.020))+brow(.066,-.006,r=(.018,.05,.018)); K['browMad']=brow(.018,-.014,-.004,-.003,(.017,.045,.018))+brow(.066,.007,r=(.018,.05,.018))
    K['sneer']=(G(v,np.array([.016,F['nose'][1]+.03,F['nose'][2]+.006]),.013)+G(v,np.array([-.016,F['nose'][1]+.03,F['nose'][2]+.006]),.013))[:,None]*np.array([0,-.001,.007])*ish[:,None]
    return K,F,L
