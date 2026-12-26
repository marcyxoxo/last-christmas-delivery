"""One rig for the whole cast. FK spine/head/fingers, IK hands and feet with poles, eyes, ears, spring chains, face properties."""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from lcd import core as C
FACE=['jaw','smile','frown','stretch','pucker','uplip','lolip','press','puff','browUp','browDown','browIn','browMad','sneer','squint','wide','blink.L','blink.R']
def build(ch,extra=()):
    """extra: (name, head, tail, parent, zaxis) spring or prop bones."""
    N=ch['N']; nm=ch['name']; ar=bpy.data.armatures.new(nm+'_RIG'); o=bpy.data.objects.new(nm+'_RIG',ar); C.link(o,ch['coll']); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); eb=ar.edit_bones
    def add(n,h,t,p=None,z=None,deform=True,connect=False):
        b=eb.new(n); b.head,b.tail=Vector(h),Vector(t); b.parent=eb.get(p) if p else None; b.use_deform=deform
        if z is not None: b.align_roll(Vector(z))
        return b
    H=ch['h']; add('root',(0,0,0),(0,-.25*H,0),None,(0,0,1),False)
    for n,(h,t,p) in N.items():
        b,S=(n.split('.')+[''])[:2]; z=(0,-1,0)
        if b in('hand',) or b[-1] in'123' and not b.startswith('spine'):
            al=N['hand.'+S][1]-N['hand.'+S][0]; ac=N['index1.'+S][0]-N['pinky1.'+S][0]; z=np.cross(al,ac)*(1 if S=='L' else -1)
            if b.startswith('thumb'): z=np.cross(t-h,np.cross(z,t-h)); z=z+ac*.9
        if b in('foot','toe'): z=(0,0,1)
        if b=='clav': z=(0,0,1)
        add(n,h,t,p or 'root',z)
    for S,sg in(('L',1),('R',-1)):
        for a,b,c,pole,ln,back in(('uparm','forearm','hand','elbow',.32,1),('thigh','shin','foot','knee',.40,-1)):
            wr=N[b+'.'+S][1]; add(c+'_ik.'+S,N[c+'.'+S][0],N[c+'.'+S][1],'root',None,False); eb[c+'_ik.'+S].roll=eb[c+'.'+S].roll
            m=N[b+'.'+S][0]; d=np.array([.25*sg*(b=='forearm'),back*1.,-.15*(b=='forearm')]); d=d/np.linalg.norm(d)*ln*H; add(pole+'.'+S,m+d,m+d+[0,0,.05*H],'root',None,False)
    for S in 'LR': c=ch['eye'][S]; add('eye.'+S,c,c+np.array([0,-.06*H,0]),'head',(0,0,1),True)
    for n,h,t,p,z in extra: add(n,h,t,p,z)
    # pole angles need rest geometry
    pa={}
    for S in 'LR':
        for a,b,pole in(('uparm','forearm','elbow'),('thigh','shin','knee')):
            A,B_,P=eb[a+'.'+S],eb[b+'.'+S],eb[pole+'.'+S]; pn=(B_.tail-A.head).cross(P.head-A.head); pr=pn.cross(A.tail-A.head); g=A.x_axis.angle(pr); g=-g if A.x_axis.cross(pr).angle(A.tail-A.head)<1 else g; pa[(a,S)]=-g if False else (A.x_axis.angle(pr) if A.x_axis.cross(pr).dot(A.tail-A.head)>0 else -A.x_axis.angle(pr))
    bpy.ops.object.mode_set(mode='OBJECT'); pb=o.pose.bones
    for b in pb: b.rotation_mode='QUATERNION' if ('_ik' in b.name) else 'XYZ'
    for S in 'LR':
        for a,b,c,pole in(('uparm','forearm','hand','elbow'),('thigh','shin','foot','knee')):
            k=pb[b+'.'+S].constraints.new('IK'); k.target=o; k.subtarget=c+'_ik.'+S; k.pole_target=o; k.pole_subtarget=pole+'.'+S; k.pole_angle=pa[(a,S)]; k.chain_count=2; k.use_stretch=False; k.iterations=60
            r=pb[c+'.'+S].constraints.new('COPY_ROTATION'); r.target=o; r.subtarget=c+'_ik.'+S
    for f in FACE: o[f]=0.; o.id_properties_ui(f).update(min=-.5,max=1.5,soft_min=0,soft_max=1)
    ar.display_type='STICK'; o.show_in_front=True; ch['rig']=o; return o
def attach(ch):
    """Parent every part to the rig, hook shape keys to the face properties."""
    o=ch['rig']
    for m,keys in ch['objs']:
        m.parent=o; a=m.modifiers.new('rig','ARMATURE'); a.object=o; a.use_deform_preserve_volume=False
        while m.modifiers[0]!=a: m.modifiers.move(m.modifiers.find('rig'),0)
        if m.data.shape_keys:
            for k in m.data.shape_keys.key_blocks[1:]:
                d=k.driver_add('value').driver; d.type='AVERAGE'; v=d.variables.new(); v.type='SINGLE_PROP'; v.targets[0].id=o; v.targets[0].data_path='["%s"]'%k.name; k.slider_max=1.5; k.slider_min=-.5
def eyes(ch,d,mats,cornea):
    o=ch['rig']
    for S in 'LR':
        c=ch['eye'][S]; t='eyeR_' if S=='R' else 'eye_'; ev=ch['eyev'][S]; e=ch['mk'](ch['name']+'_eye_'+S,ev,d[t+'lt'],d[t+'li'],d['eye_uv'] if S=='L' else None,ch['coll']); [e.data.materials.append(q) for q in mats]; fs=d['eye_fs']; e.data.polygons.foreach_set('material_index',np.select([fs==53,fs==52],[1,2],0).astype(np.int32)); C.bake_ec(e); C.attr(e.data,'rest',(ev-c)/ch['eyer'],'FLOAT_VECTOR')
        r=ch['eyer']; from chars.parts import ball; V,F,_=ball((0,0,0),1.,32,20); V=np.c_[V[:,0],V[:,2],V[:,1]]; k=np.maximum(-V[:,1]-.80,0)/.20; V=V*(r*1.012); V[:,1]-=r*.085*np.minimum(k*1.6,1)**1.2; co=C.mesh(ch['name']+'_cornea_'+S,V+c,F,ch['coll'],cornea,smooth=180)
        for q in(e,co):
            g=q.vertex_groups.new(name='eye.'+S); g.add(list(range(len(q.data.vertices))),1.,'REPLACE'); q.parent=o; a=q.modifiers.new('rig','ARMATURE'); a.object=o
        e.modifiers.new('s','SUBSURF').render_levels=1; e.modifiers['s'].levels=0
