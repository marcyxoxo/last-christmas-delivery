"""Reads the CC0 stylized bodies once and caches plain arrays: vertices, faces, uv, face sets, eye centres, joint rings."""
import bpy, numpy as np, itertools
from lcd import core as C
SRC=C.path('downloads','human_base_meshes','x','human-base-meshes-bundle-v1.4.1','human_base_meshes_bundle.blend')
C.reset()
with bpy.data.libraries.load(SRC) as (a,b): b.objects=[n for n in a.objects if n.startswith('GEO-body_male_stylized') or n.startswith('GEO-body_female_stylized') or n.startswith('Jaw - Stylized') or n.startswith('Eye - Stylized')]
for o in b.objects: C.link(o)
bpy.context.view_layer.update()
def arr(o):
    me=o.data; v=C.co(me); lt=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv)
    fs=np.zeros(len(me.polygons),int); q=me.attributes.get('.sculpt_face_set')
    if q: q.data.foreach_get('value',fs)
    return dict(v=v,lt=lt,li=li,uv=uv.reshape(-1,2),fs=fs)
for sex in ('male','female'):
    o=bpy.data.objects['GEO-body_%s_stylized'%sex]; d=arr(o); inv=o.matrix_world.inverted()
    for s in 'LR':
        e=bpy.data.objects['GEO-body_%s_stylized.eye.%s'%(sex,s)]; M=np.array(inv@e.matrix_world); ev=arr(e); vv=np.c_[ev['v'],np.ones(len(ev['v']))]@M.T; d['eye'+s]=vv[:,:3]
        if s=='L': d.update(eye_lt=ev['lt'],eye_li=ev['li'],eye_uv=ev['uv'],eye_fs=ev['fs'])
        if s=='R': d.update(eyeR_lt=ev['lt'],eyeR_li=ev['li'])
    fi=np.repeat(np.arange(len(d['lt'])),d['lt']); sets=[set() for _ in d['v']]
    for l,f in zip(d['li'],fi): sets[l].add(int(d['fs'][f]))
    ring={}
    for i,s in enumerate(sets):
        for a_,b_ in itertools.combinations(sorted(s),2): ring.setdefault((a_,b_),[]).append(i)
    for k,ix in sorted(ring.items()):
        w=d['v'][ix]
        for nm,m in (('L',w[:,0]>.004),('R',w[:,0]<-.004),('M',abs(w[:,0])<=.004)):
            if nm!='R' and m.sum()>2 : 
                c=w[m].mean(0) if nm!='M' else w.mean(0)
                if sex=='male' or k[0]>255: C.log(sex,k,nm,m.sum(),c.round(3))
    j=bpy.data.objects['Jaw - Stylized '] if 'Jaw - Stylized ' in bpy.data.objects else [x for x in bpy.data.objects if x.name.startswith('Jaw')][0]; q=arr(j)
    d.update(jaw_v=q['v'],jaw_lt=q['lt'],jaw_li=q['li'],jaw_fs=q['fs']); C.log('jaw',q['v'].min(0).round(3),q['v'].max(0).round(3),np.unique(q['fs']).tolist()[:60])
    np.savez_compressed(C.path('01_characters','cache','base_%s.npz'%sex),**d); C.log(sex,'cached',len(d['v']),'eye r',np.ptp(d['eyeL'],0).round(3),'c',d['eyeL'].mean(0).round(4),'eye fs',np.unique(d['eye_fs']))
