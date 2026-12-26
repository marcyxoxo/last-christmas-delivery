"""Rigid-body crash: engine, tender and two carriages at speed on a ledge, hit from the side, down a 27 m slope into a frozen fjord. Writes 09_cameras/crash.npz (matrices per frame, 48 fps sub-steps kept at 24)."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from lcd import core as C
from film.crashset import ground, ICE
C.reset(); sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=230; bpy.ops.rigidbody.world_add(); w=sc.rigidbody_world; w.substeps_per_frame=24; w.solver_iterations=40; w.point_cache.frame_end=230; col=bpy.data.collections.new('RB'); w.collection=col; con=bpy.data.collections.new('RBC'); w.constraints=con
X=np.arange(-90,120,1.); Y=np.arange(-60,14,1.); P=np.array([(x,y) for x in X for y in Y]); Z=ground(P[:,0],P[:,1]); n=len(Y); F=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(X)-1) for j in range(n-1)]; g=C.mesh('ground',np.c_[P,Z],F,finish_=False)
def rb(o,kind,**k):
    col.objects.link(o) if o.name not in col.objects else None; bpy.context.view_layer.objects.active=o; [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); [setattr(o.rigid_body,a,b) for a,b in k.items()]; return o
rb(g,'PASSIVE',collision_shape='MESH',friction=.42,restitution=.05,collision_margin=.04); g.rigid_body.collision_collections=[True,True]+[False]*18
ice=C.mesh('ice',[(i*200,j*96,k*1.) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],finish_=False); ice.location=(0,-124,ICE-1.); rb(ice,'PASSIVE',collision_shape='BOX',friction=.12,restitution=.1); ice.rigid_body.collision_collections=[False,True]+[False]*18
V=dict(LOCO=(-4.6,3.9,2.3,3.4,46000.),TENDER=(4.2,7.7,2.2,2.4,18000.),CARRIAGE_A=(8.0,16.0,2.3,3.1,9000.),CARRIAGE_END=(16.6,24.6,2.3,3.1,9000.)); hit=36; v=13.; B={}; R90=Matrix.Rotation(math.pi/2,4,'Z')
for k,(a,b,wd,h,m) in V.items():
    L=b-a; o=C.mesh(k,[(i*wd/2,j*L/2,q*h/2) for i in(-1,1) for j in(-1,1) for q in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],finish_=False); o.rotation_mode='QUATERNION'; rb(o,'ACTIVE',mass=m,collision_shape='BOX',friction=.38 if k in('LOCO','TENDER') else .30,restitution=.08,linear_damping=.02,angular_damping=.06,use_deactivation=False); o.rigid_body.collision_collections=[True]+[k not in('LOCO','TENDER')]+[False]*18; B[k]=(o,Vector((0,(a+b)/2,h/2+.25)))
imp=dict(LOCO=(2.7,-24.,-9.,0),TENDER=(2.8,-28.,-4.,1),CARRIAGE_A=(2.5,-20.,-2.,2),CARRIAGE_END=(2.1,-16.,4.,5)); PU=8
for k,(o,c) in B.items():
    y,rol,yaw,dl=imp[k]; h0=hit+dl
    for f in range(1,h0+1):
        q=max(0,(f-(h0-PU))/PU); T=Matrix.Translation((v*(f-hit)/24,-y*q,.12*q))@R90@Matrix.Translation(Vector((0,c.y,0)))@Matrix.Rotation(math.radians(yaw*q),4,'Z')@Matrix.Rotation(math.radians(rol*q),4,'Y')@Matrix.Translation(Vector((0,0,c.z))); o.location=T.translation; o.rotation_quaternion=T.to_quaternion(); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    o.rigid_body.kinematic=True; o.keyframe_insert('rigid_body.kinematic',frame=1); o.keyframe_insert('rigid_body.kinematic',frame=h0-1); o.rigid_body.kinematic=False; o.keyframe_insert('rigid_body.kinematic',frame=h0)
def joint(a,b,y,br):
    e=C.empty('J'+a,(v*(1-hit)/24-y,0,.9)); con.objects.link(e); bpy.context.view_layer.objects.active=e; [q.select_set(False) for q in bpy.context.selected_objects]; e.select_set(True); bpy.ops.rigidbody.constraint_add(type='POINT'); r=e.rigid_body_constraint; r.object1,r.object2=B[a][0],B[b][0]; r.disable_collisions=True; r.use_breaking=True; r.breaking_threshold=br
joint('LOCO','TENDER',4.05,4e6); joint('TENDER','CARRIAGE_A',7.85,2.6e5); joint('CARRIAGE_A','CARRIAGE_END',16.3,2.2e5)
M={k:[] for k in B}; wet=None
for f in range(1,231):
    sc.frame_set(f); bpy.context.view_layer.update()
    for k,(o,c) in B.items(): M[k].append(np.array(o.matrix_world@Matrix.Translation(-c)))
    z=B['LOCO'][0].matrix_world.translation.z
    if wet is None and z<ICE+1.2: wet=f
    if f in(hit,hit+12,hit+24,hit+36,hit+48,hit+60,hit+72,hit+90,hit+120): C.log('f',f,{k:[round(x,1) for x in o.matrix_world.translation]+[round(math.degrees(o.matrix_world.to_quaternion().angle))] for k,(o,c) in B.items()})
C.log('engine reaches the ice at frame',wet); np.savez_compressed(C.path('09_cameras','crash.npz'),hit=hit,wet=wet or 0,**{k:np.array(m,np.float32) for k,m in M.items()})
