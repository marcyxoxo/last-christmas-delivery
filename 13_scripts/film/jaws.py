"""jaws.py -- shot ... : mouth opening of every speaking character per frame -> 10_audio/jaws/<shot>.json"""
import bpy,sys,json,os,importlib
from lcd import core as C
A=C.args(); os.makedirs(C.path('10_audio','jaws'),exist_ok=True)
for sid in A:
    C.reset(); from film import core as K
    for m in('act1','act2','crash','act3','act4','act5','act6'):
        q=importlib.import_module('film.'+m)
        if hasattr(q,sid): fn=getattr(q,sid)
    K.setup('test',30,4); s=K.Shot(sid); s.mode='gray'; s.pct=30
    try: fn(s)
    except Exception as e: C.log(sid,'ERR',repr(e)[:200]); continue
    sc=bpy.context.scene; o={}
    for f in range(1,s.n+1):
        sc.frame_set(f); cm=s.cam.matrix_world
        for k,r in s.cast.items():
            if k.startswith('ELF') or k not in('PIP','CONDUCTOR','COURIER','SAILOR_A','CAPTAIN','CHILD'): continue
            h=r.matrix_world@r.pose.bones['head'].matrix; fwd=(h.to_3x3()@__import__('mathutils').Vector((0,0,0))) ; H=r.matrix_world@r.pose.bones['head'].matrix@r.data.bones['head'].matrix_local.inverted(); n=(H.to_3x3()@__import__('mathutils').Vector((0,-1,0))).normalized(); d=(cm.translation-H@r.data.bones['head'].head_local).normalized()
            o.setdefault(k,[]).append((round(float(r.get('jaw',0)),2),round(n.dot(d),2)))
    json.dump(o,open(C.path('10_audio','jaws',sid+'.json'),'w'))
    for k,v in o.items(): C.log(sid,k,'jaw',' '.join('%d'%round(x[0]*100) for x in v[::3]),'| facing %.1f..%.1f'%(min(x[1] for x in v),max(x[1] for x in v)))
