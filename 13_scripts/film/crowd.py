"""Finds free standing and walking spots in the workshop once and caches them (09_cameras/crowd.json)."""
import bpy, json, math, numpy as np
from mathutils import Vector
from lcd import core as C
C.reset(); from rail import workshop as WS
w=WS.load(parts=('WORKSHOP',),train=False,world=False); bpy.context.view_layer.update(); sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); rg=np.random.default_rng(11)
def floor(x,y,z0,up=1.25):
    h=sc.ray_cast(dg,Vector((x,y,z0+up)),Vector((0,0,-1)),distance=up+.4); return h[1].z if h[0] else None
def free(x,y,z0,r=.19): return all((lambda q: q is not None and abs(q-z0)<.035)(floor(x+dx*r,y+dy*r,z0)) for dx in(-1,0,1) for dy in(-1,0,1))
E=w['elves']; out=[]; P=[(e['loc'],0) for e in E]
def far(x,y,z,d): return all(abs(p[2]-z)>1 or math.hypot(p[0]-x,p[1]-y)>d for p,_ in P)
def add(x,y,z,rot,job): out.append(dict(loc=[x,y,z],rot=rot,job=job)); P.append(((x,y,z),0))
for e in E: # a partner across the bench, a neighbour beside
    x,y,z=e['loc']; r=e['rot']; f=np.array([math.sin(r),-math.cos(r)]); s=np.array([f[1],-f[0]])
    if e['job'] in('wrap',):
        for d in(1.25,1.45,1.6):
            q=np.array([x,y])+f*d
            if free(q[0],q[1],z) and far(*q,z,.6): add(*q,z,r+math.pi,'wrap'); break
    for k in(-1,1):
        for d in(.72,1.1,1.8,2.6):
            q=np.array([x,y])+s*k*d+rg.normal(0,.05,2)
            if free(q[0],q[1],z) and far(*q,z,.62): add(*q,z,r+rg.normal(0,.15),'sort' if e['job']=='sort' else 'conveyor' if e['job']!='wrap' else 'wrap'); break
n=0
for _ in range(2600): # walkers need four clear metres ahead
    x,y=rg.uniform(-18,15),rg.uniform(-32,44); r=rg.choice([0,math.pi,math.pi/2,-math.pi/2])+rg.normal(0,.12); f=(math.sin(r),-math.cos(r))
    if -1.6<x<1.6 and y<2: continue
    if far(x,y,0,1.1) and all(free(x+f[0]*d,y+f[1]*d,0,.24) for d in np.arange(-1.7,3.2,.35)): add(x,y,0.,r,'carry'); n+=1
    if n>=46: break
json.dump(out,open(C.path('09_cameras','crowd.json'),'w')); from collections import Counter; C.log('extra elves',len(out),Counter(o['job'] for o in out))
