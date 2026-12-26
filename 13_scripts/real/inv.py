import bpy,collections
from lcd import core as C
for f in ('04_environments/peaks/peaks.blend','04_environments/village/village.blend','04_environments/icestation/icestation.blend','04_environments/deep/deep.blend','04_environments/home/home.blend'):
    C.reset()
    with bpy.data.libraries.load(C.path(*f.split('/'))) as (a,b): b.objects=list(a.objects)
    m=collections.Counter(); big=[]
    for o in b.objects:
        if o and o.type=='MESH':
            for x in o.data.materials:
                if x: m[x.name]+=1
            if max(o.dimensions)>14 or any(k in o.name.lower() for k in('pine','tree','fir')) or any(q.type=='NODES' for q in o.modifiers): big.append('%s %dk %s [%s]%s'%(o.name,len(o.data.polygons)/1000,'x'.join('%d'%d for d in o.dimensions),','.join(x.name for x in list(o.data.materials)[:3] if x),' GN' if any(q.type=='NODES' for q in o.modifiers) else ''))
    C.log(f.split('/')[-1],'MATS',' '.join('%s:%d'%q for q in m.most_common(40))); C.log('   OBJ',' | '.join(sorted(big)[:34]))
