"""Ballistic debris without simulation caches: every piece knows its launch, the node group places it for any (sub)frame."""
import bpy, numpy as np, math
from mathutils import Vector
from lcd import core as C
def ballistic(name,src,p0,v0,t0,life,size,g=-9.8,drag=0.,floor=None,spin=3.,grow=0.,fade=.25,seed=0,shutter=True):
    """Instances of src (object or collection). p0,v0 Nx3, t0 (frames), life (s), size N. floor: height they settle on."""
    n=len(p0); me=bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set('co',np.asarray(p0,np.float32).ravel()); o=bpy.data.objects.new(name,me); C.link(o); rg=np.random.default_rng(seed); C.attr(me,'v0',v0,'FLOAT_VECTOR'); C.attr(me,'t0',np.broadcast_to(t0,n)); C.attr(me,'life',np.broadcast_to(life,n)); C.attr(me,'sz',size); C.attr(me,'ax',rg.normal(0,1,(n,3))*spin,'FLOAT_VECTOR'); C.attr(me,'r0',rg.uniform(0,6.28,(n,3)),'FLOAT_VECTOR'); C.attr(me,'fl',np.full(n,-1e5) if floor is None else np.broadcast_to(floor,n))
    gt=bpy.data.node_groups.new(name,'GeometryNodeTree'); gt.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); gt.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=gt.nodes,gt.links
    def at(k,vec=False): q=N.new('GeometryNodeInputNamedAttribute'); q.data_type='FLOAT_VECTOR' if vec else 'FLOAT'; q.inputs[0].default_value=k; return q.outputs[0]
    def m(op,a,b=0.,c=0.):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,x in enumerate((a,b,c)): (L.new(x,q.inputs[i]) if hasattr(x,'node') else setattr(q.inputs[i],'default_value',x))
        return q.outputs[0]
    def vs(v,k): q=N.new('ShaderNodeVectorMath'); q.operation='SCALE'; L.new(v,q.inputs[0]); L.new(k,q.inputs['Scale']) if hasattr(k,'node') else setattr(q.inputs['Scale'],'default_value',k); return q.outputs[0]
    def va(a,b): q=N.new('ShaderNodeVectorMath'); L.new(a,q.inputs[0]); L.new(b,q.inputs[1]); return q.outputs[0]
    fr=N.new('GeometryNodeInputSceneTime').outputs['Frame']; t=m('DIVIDE',m('SUBTRACT',fr,at('t0')),24.); tp=m('MAXIMUM',t,0.); lf=at('life'); u=m('DIVIDE',t,lf); td=m('DIVIDE',m('SUBTRACT',1.,m('EXPONENT',m('MULTIPLY',tp,-drag))),drag) if drag else tp; pos=N.new('GeometryNodeInputPosition').outputs[0]; cz=N.new('ShaderNodeCombineXYZ'); L.new(m('MULTIPLY',m('MULTIPLY',tp,tp),g*.5) if not drag else m('MULTIPLY',m('SUBTRACT',tp,td),g/drag),cz.inputs[2]); np_=va(va(pos,vs(at('v0',True),td)),cz.outputs[0]); sp=N.new('ShaderNodeSeparateXYZ'); L.new(np_,sp.inputs[0]); cb=N.new('ShaderNodeCombineXYZ'); L.new(sp.outputs[0],cb.inputs[0]); L.new(sp.outputs[1],cb.inputs[1]); L.new(m('MAXIMUM',sp.outputs[2],at('fl')),cb.inputs[2])
    on=m('MULTIPLY',m('GREATER_THAN',t,0.),m('LESS_THAN',u,1.)); s=m('MULTIPLY',m('MULTIPLY',at('sz'),on),m('MULTIPLY',m('MINIMUM',1.,m('DIVIDE',m('SUBTRACT',1.,u),max(fade,.01))),m('ADD',1.,m('MULTIPLY',u,grow)))); s=m('MAXIMUM',s,0.)
    m2=N.new('GeometryNodeMeshToPoints'); sp_=N.new('GeometryNodeSetPosition'); iop=N.new('GeometryNodeInstanceOnPoints'); e2=N.new('FunctionNodeEulerToRotation'); i,ou=N.new('NodeGroupInput'),N.new('NodeGroupOutput'); L.new(i.outputs[0],m2.inputs['Mesh']); L.new(m2.outputs[0],sp_.inputs['Geometry']); L.new(cb.outputs[0],sp_.inputs['Position']); L.new(sp_.outputs[0],iop.inputs['Points']); L.new(va(at('r0',True),vs(at('ax',True),tp)),e2.inputs[0]); L.new(e2.outputs[0],iop.inputs['Rotation']); L.new(s,iop.inputs['Scale'])
    if isinstance(src,bpy.types.Collection): q=N.new('GeometryNodeCollectionInfo'); q.inputs[0].default_value=src; q.inputs['Separate Children'].default_value=True; q.inputs['Reset Children'].default_value=True; iop.inputs['Pick Instance'].default_value=True; L.new(q.outputs[0],iop.inputs['Instance'])
    else: q=N.new('GeometryNodeObjectInfo'); q.inputs[0].default_value=src; q.inputs['As Instance'].default_value=True; L.new(q.outputs['Geometry'],iop.inputs['Instance'])
    L.new(iop.outputs[0],ou.inputs[0]); o.modifiers.new('fx','NODES').node_group=gt; o['fxblur']=1
    for q in(src.objects if isinstance(src,bpy.types.Collection) else [src]): q['fxblur']=1
    return o
def chunks(name,mat,n=6,seed=1,rough=.35,flat=1.,cut=.62):
    """A few irregular lumps (unit size) to throw around: snow, ice, rock."""
    from chars.parts import ball
    col=bpy.data.collections.new(name)
    for i in range(n): v,f,_=ball((0,0,0),1.,14,9); rg=np.random.default_rng(seed+i); v=v*rg.uniform(.65,1.25,3)*[1,1,flat]; v=v*(1+rough*C.fbm(v,1.3,4,seed+i*3)[:,None]); d=rg.normal(0,1,(5 if cut>.6 else 11,3)); d/=np.linalg.norm(d,axis=1)[:,None]; [v.__isub__(np.maximum(v@k-cut,0)[:,None]*k) for k in d]; o=C.mesh('%s%d'%(name,i),v,f,mat=mat,smooth=38); [c.objects.unlink(o) for c in list(o.users_collection)]; col.objects.link(o)
    return col
AMB=[('#aebfe6',.065)]
def pieces(rg,n,lo=.025,hi=.7,k=1.9):
    """Fragment sizes as real break-ups have them: a power law, dust everywhere and a few big blocks."""
    u=rg.uniform(0,1,n); a,b=lo**-k,hi**-k; return (a+u*(b-a))**(-1/k)
def rolling(items,keys,dens,col='#fcfdff',glow=None,name='PWD'):
    """Powder clouds: simulated volumes that travel, swell and turn. items: (variant, z-rotation, squash); keys(i) -> [(frame, centre, size, spin)]."""
    from real import kit as R
    bpy.context.scene.cycles.volume_bounces=3; o=R.vdbclouds([(k,(0,0,0),1.,0.,q) for k,_,q in items],dens=dens,col=col,glow=glow or AMB[0],name=name,aniso=.15); 
    for i,(ob,(k,r,q)) in enumerate(zip(o,items)):
        b=np.array(ob.bound_box); ce=(b.max(0)+b.min(0))/2; e=(b.max(0)-b.min(0)).max()
        for f,c,s,sp in keys(i): ob.scale=(s/e,s/e,s/e*q); ob.rotation_euler=(sp*.4,sp*.3,r+sp); ob.location=Vector(c)-(ob.rotation_euler.to_matrix()@Vector(tuple(ce*np.array(ob.scale)))); [ob.keyframe_insert(z,frame=float(f)) for z in('location','scale','rotation_euler')]
        for ly in ob.animation_data.action.layers: [setattr(kp,'interpolation','LINEAR') for st in ly.strips for bg in st.channelbags for fc in bg.fcurves for kp in fc.keyframe_points]
    return o
