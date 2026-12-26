"""The engine becomes the submarine. Every riveted plate of the real hull is hinged out of the boiler, laid down nose to tail and clicks home; the engine is drawn in underneath."""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from lcd import core as C
Y0,Y1=-7.1,6.65
def islands(me):
    n=len(me.vertices); e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); l=np.arange(n)
    while True:
        m=np.minimum(l[e[:,0]],l[e[:,1]]); q=l.copy(); np.minimum.at(q,e[:,0],m); np.minimum.at(q,e[:,1],m); np.minimum.at(q,l[e[:,0]],m); np.minimum.at(q,l[e[:,1]],m); q=q[q]; q=q[q]
        if (q==l).all(): return np.unique(l,return_inverse=True)[1]
        l=q
def group(name,fold=False):
    g=bpy.data.node_groups.get(name)
    if g: return g
    g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=g.nodes,g.links
    def at(k,v=False): q=N.new('GeometryNodeInputNamedAttribute'); q.data_type='FLOAT_VECTOR' if v else 'FLOAT'; q.inputs[0].default_value=k; return q.outputs[0]
    def m(op,a,b=0.,c=0.,cl=False):
        q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=cl
        for i,x in enumerate((a,b,c)): (L.new(x,q.inputs[i]) if hasattr(x,'node') else setattr(q.inputs[i],'default_value',x))
        return q.outputs[0]
    def vm(op,a,b=None,s=None):
        q=N.new('ShaderNodeVectorMath'); q.operation=op; L.new(a,q.inputs[0])
        if b is not None: L.new(b,q.inputs[1])
        if s is not None: L.new(s,q.inputs['Scale']) if hasattr(s,'node') else setattr(q.inputs['Scale'],'default_value',s)
        return q.outputs[0]
    fr=N.new('GeometryNodeInputSceneTime').outputs['Frame']; pos=N.new('GeometryNodeInputPosition').outputs[0]; u=m('DIVIDE',m('SUBTRACT',fr,at('m_t0')),at('m_dur'),cl=True); i,o=N.new('NodeGroupInput'),N.new('NodeGroupOutput'); sp=N.new('GeometryNodeSetPosition'); L.new(i.outputs[0],sp.inputs[0]); L.new(sp.outputs[0],o.inputs[0])
    if fold: e=m('MULTIPLY',m('MULTIPLY',u,u),m('SUBTRACT',3.,m('MULTIPLY',2.,u))); L.new(vm('ADD',pos,vm('SCALE',vm('SUBTRACT',at('m_tgt',True),pos),s=e)),sp.inputs['Position']); return g
    v=m('SUBTRACT',u,1.); e=m('ADD',1.,m('ADD',m('MULTIPLY',m('MULTIPLY',m('MULTIPLY',v,v),v),2.35),m('MULTIPLY',m('MULTIPLY',v,v),1.35))); r=m('SUBTRACT',1.,e); s=m('MULTIPLY',u,3.2,cl=True); s=m('ADD',m('MULTIPLY',at('m_s0'),m('SUBTRACT',1.,s)),s); s=m('MULTIPLY',s,m('GREATER_THAN',u,0.)); s=m('MAXIMUM',s,1e-4)
    vr=N.new('ShaderNodeVectorRotate'); vr.rotation_type='AXIS_ANGLE'; L.new(pos,vr.inputs['Vector']); L.new(at('m_piv',True),vr.inputs['Center']); L.new(at('m_ax',True),vr.inputs['Axis']); L.new(m('MULTIPLY',at('m_ang'),r),vr.inputs['Angle'])
    q=vm('ADD',at('m_piv',True),vm('SCALE',vm('SUBTRACT',vr.outputs[0],at('m_piv',True)),s=s)); q=vm('ADD',q,vm('SCALE',at('m_push',True),s=r)); L.new(q,sp.inputs['Position']); return g
def radius(ob):
    """Hull radius along the boat, read off the enamel plating."""
    P=[C.co(o.data) for n,o in ob.items() if n.startswith('DEEP_hull_enamel') and o.type=='MESH']; P=np.vstack(P); b=np.linspace(Y0,Y1,24); r=np.hypot(P[:,0],P[:,2]); R=np.array([r[np.abs(P[:,1]-k)<.45].max() if (np.abs(P[:,1]-k)<.45).any() else np.nan for k in b]); R=np.where(b<-5.2,np.sqrt(np.maximum(0,1-((b+5.2)/2.)**2))*1.75,R); ok=~np.isnan(R); R=np.interp(b,b[ok],R[ok]); return lambda y: np.interp(y,b,R)
def wave(a,b): return lambda y: a+(np.asarray(y,float)-Y0)/(Y1-Y0)*(b-a)
def attach(o,**k):
    me=o.data; n=len(me.vertices)
    for q,v in k.items():
        v=np.asarray(v,np.float32); vec=q in('m_piv','m_ax','m_push','m_tgt'); v=np.broadcast_to(v,(n,3) if vec else (n,)); C.attr(me,q,v,'FLOAT_VECTOR' if vec else 'FLOAT')
    o.modifiers.new('morph','NODES').node_group=group('MORPH_FOLD' if 'm_tgt' in k else 'MORPH',"m_tgt" in k); o['fxblur']=1; o['fxdeform']=1
def hull(ob,w,dur=13.,seed=1):
    R=radius(ob); rg=np.random.default_rng(seed); ST,SE=1.02,10; jit=rg.uniform(-2.2,2.2,(40,SE*2)); done=[]
    for nm,o in ob.items():
        if o.type!='MESH' or not nm.startswith(('DEEP_hull','DEEP_deck','DEEP_tower','DEEP_gear','DEEP_guts','DEEP_ice')) : continue
        if o.data.users>1: o.data=o.data.copy()
        P=C.co(o.data).astype(float); lb=islands(o.data); k=lb.max()+1; cnt=np.bincount(lb,minlength=k)[:,None]; ce=np.c_[[np.bincount(lb,P[:,j],k) for j in range(3)]].T/cnt; lo=np.full((k,3),1e9); hi=-lo; np.minimum.at(lo,lb,P); np.maximum.at(hi,lb,P); ex=hi-lo
        top=nm.startswith(('DEEP_deck','DEEP_tower','DEEP_gear')); up=(ce[:,2]>1.05)&top; ring=(ex[:,0]>2.4)&(ex[:,2]>2.0)&(ex[:,1]<1.6); lng=(ex[:,1]>2.3)&~ring; st=np.floor((ce[:,1]-Y0)/ST).astype(int); an=np.arctan2(ce[:,0],-ce[:,2]); se=np.floor((an/(2*np.pi)+.5+(st%2)*.5/SE)*SE).astype(int)%SE; a2=((se+.5)/SE-.5-(st%2)*.5/SE)*2*np.pi; rad=np.c_[np.sin(a2),0*a2,-np.cos(a2)]; y0=Y0+st*ST; rr=R(np.clip(y0,-6.9,6.4)); 
        piv=rad*rr[:,None]; piv[:,1]=y0; ax=np.c_[np.cos(a2),0*a2,np.sin(a2)]; ang=np.full(k,-math.radians(118)); push=-rad*np.minimum(rr*.62,1.15)[:,None]; t0=w(y0)+np.abs(a2)*2.4+jit[np.clip(st,0,39),se]; s0=np.full(k,.12); du=np.full(k,dur)
        piv[ring]=np.c_[0*ce[ring,0],ce[ring,1],0*ce[ring,0]]; ax[ring]=(0,1,0); ang[ring]=math.radians(75); push[ring]=0; s0[ring]=.35; t0[ring]=w(ce[ring,1])-4
        # deck, tower and rails rise together after the hull has closed beneath them
        piv[up]=ce[up]; ang[up]=0; push[up]=(0,0,-1.75); s0[up]=.6; t0[up]=w(ce[up,1])+9+np.clip(ce[up,2]-1.2,0,2.6)*4.5; du[up]=15
        q=dict(m_piv=piv[lb],m_ax=ax[lb],m_push=push[lb],m_ang=ang[lb],m_t0=t0[lb],m_dur=du[lb],m_s0=s0[lb]); L_=lng[lb]&~up[lb]
        if L_.any(): # long rails, pipes and seams run out of the plating as the wave passes
            r=np.hypot(P[:,0],P[:,2])+1e-6; q['m_piv'][L_]=P[L_]; q['m_ang'][L_]=0; q['m_push'][L_]=np.c_[-P[:,0]/r*.75,0*r,-P[:,2]/r*.75][L_]; q['m_t0'][L_]=w(P[L_,1])+5; q['m_s0'][L_]=1.; q['m_dur'][L_]=10
        attach(o,**q); done.append((nm,int(k)))
    C.log('morph hull',len(done),'objects',sum(k for _,k in done),'pieces'); return R
def pose(o,keys,prop='scale'):
    for f,v in keys: setattr(o,prop,(v,)*3 if prop=='scale' else v); o.keyframe_insert(prop,frame=f)
def engine(h,root,off,w,R,frame=1):
    """Freeze the engine's meshes in submarine space and let each point be drawn in under the plates as they pass."""
    sc=bpy.context.scene; sc.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get(); inv=h['roots']['LOCO'].matrix_world.inverted(); T=Matrix.Translation(off); n=0
    for k in('LOCO','TENDER'):
        for o in list(h['colls'][k].all_objects):
            if o.type=='MESH' and not o.hide_render:
                me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
                if len(me.vertices): me.transform(T@inv@o.matrix_world); q=bpy.data.objects.new('ENG_'+o.name,me); C.link(q); q.parent=root; P=C.co(me).astype(float); r=np.hypot(P[:,0],P[:,2])+1e-6; y=np.clip(P[:,1],-6.2,5.6); lim=.74*R(y); s=np.minimum(1,lim/r); attach(q,m_tgt=np.c_[P[:,0]*s,y,P[:,2]*s],m_t0=w(P[:,1])-3,m_dur=np.full(len(P),15.)); n+=1; tt=float(w(P[:,1].max())+14); [ (setattr(q,'hide_render',v),q.keyframe_insert('hide_render',frame=f)) for f,v in((-4,False),(tt,True))]
            o.hide_render=True
    C.log('morph engine',n,'objects')
