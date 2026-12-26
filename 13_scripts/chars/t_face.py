import bpy,numpy as np,math
from lcd import core as C,mat as M,look as L
from chars import body as Y
C.reset(); L.settings('CYCLES',res=(1500,900),pct=100,samples=20)
d=Y.base('male'); n,W=Y.weights('male'); K,F,Ld=Y.shapes('male'); C.log('land',{k:np.round(F[k],3).tolist() for k in('corner','nose','chin','ear','lipz','lipy','hinge','eyeR')})
sk=M.paint('skin','#e0a27e',shade='#9c4a44',light='#ffd9b0',stroke=30,rough=.5,kind='skin',sss=.3,space='rest',bump=.2,edge=.2,var=.35); wh=M.paint('eye','#f2ede2',rough=.12,var=.1,bump=0,coat=1.); ir=M.paint('iris','#3f7a5a',rough=.2,coat=1.,bump=0); pu=M.paint('pup','#05060a',rough=.1,coat=1.,bump=0,var=0)
combo=[{},{'blink.L':1,'blink.R':1},{'blink.L':1},{'wide':1,'jaw':.8,'browUp':1,'browIn':.3},{'smile':1},{'smile':1,'jaw':.35,'uplip':.6,'lolip':.3},{'frown':1,'browIn':1},{'pucker':1,'browUp':.6},{'browMad':1,'press':1,'squint':.5},{'jaw':1,'stretch':1,'browDown':1}]
hd=d['v'][:,2]>1.43
for i,c in enumerate(combo):
    v=d['v'].copy()
    for k,a in c.items(): v=v+K[k]*a
    x,z=(i%5)*.33,-(i//5)*.44; o=Y.tomesh('h%d'%i,v+[x,0,z],d['lt'],d['li']); o.data.materials.append(sk); C.bake_ec(o)
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.verts if q.co.z-z<1.42],context='VERTS'); bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1
    for S in 'LR':
        t='eyeR_' if S=='R' else 'eye_'; e=Y.tomesh('e%s%d'%(S,i),d['eye'+S]+[x,0,z],d[t+'lt'],d[t+'li']); [e.data.materials.append(q) for q in(wh,ir,pu)]; fs=d['eye_fs']; C.bake_ec(e); e.data.polygons.foreach_set('material_index',np.select([fs==53,fs==52],[1,2],0).astype(np.int32)) if len(fs)==len(e.data.polygons) else None
L.light('AREA','k',(-1.,-2.2,2.6),(.66,0,1.4),60,'#ffdcb8',1.2); L.light('AREA','r',(3.,1.,2.6),(.66,0,1.4),70,'#7fa8ff',1.); L.light('AREA','f',(2.4,-2.4,1.),(.66,0,1.4),14,'#b8c8ff',2.); L.world('#2a3350','#3a4666','#20242e',.6)
L.cam(loc=(.66,-3.6,1.42),target=(.66,0,1.40),lens=70); L.comp(paint=.3); L.shoot(C.path('11_preview_renders','characters','face_shapes.png'))
