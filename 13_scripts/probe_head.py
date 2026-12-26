import bpy,numpy as np
o=bpy.data.objects['GEO-body_male_stylized']; me=o.data
v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
print('BB',v.min(0).round(3),v.max(0).round(3),'fs' ,[a.name for a in me.attributes])
fs=me.attributes.get('.sculpt_face_set')
if fs:
    f=np.empty(len(me.polygons),int); fs.data.foreach_get('value',f)
    for k in np.unique(f):
        idx=set(); [idx.update(p.vertices) for p in me.polygons if f[p.index]==k]; w=v[list(idx)]
        print('SET',k,(f==k).sum(),'min',w.min(0).round(3),'max',w.max(0).round(3))
# boundary / connected components
import bmesh
bm=bmesh.new(); bm.from_mesh(me); print('BOUND',sum(e.is_boundary for e in bm.edges),'nonman',sum(not e.is_manifold for e in bm.edges))
seen=set(); comps=0
for x in bm.verts:
    if x.index in seen: continue
    comps+=1; st=[x]; seen.add(x.index); n=0
    while st:
        q=st.pop(); n+=1
        for e in q.link_edges:
            z=e.other_vert(q)
            if z.index not in seen: seen.add(z.index); st.append(z)
    print('COMP',n)
for n in ('GEO-body_male_stylized.eye.L','GEO-body_male_stylized.eye.R'):
    e=bpy.data.objects[n]; print('EYE',n,[round(x,4) for x in (o.matrix_world.inverted()@e.matrix_world.translation)],[round(x,3) for x in e.dimensions])
# mouth interior: verts near midline y profile of lower face
m=(abs(v[:,0])<1e-4)&(v[:,2]>1.45); w=v[m]; w=w[np.argsort(-w[:,2])]
print('MID',[tuple(x.round(3)) for x in w[:,1:]])
