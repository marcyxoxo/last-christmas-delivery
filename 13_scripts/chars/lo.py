"""Crowd versions of the elves: one mesh, one armature modifier, about 25k faces, no shape keys."""
import bpy,sys
from lcd import core as C
for n in C.args():
    C.reset(); N=n.upper(); c=C.load('01_characters/%s.blend'%n,N,link_=False)[0]; bpy.context.scene.collection.children.link(c); rig=next(o for o in c.objects if o.type=='ARMATURE'); ms=[o for o in c.objects if o.type=='MESH']; tot=sum(len(o.data.polygons) for o in ms)
    for o in ms:
        if any(k in o.name for k in('cornea','teeth','_btn_t','lace','eyelet','st0','st1','hemst','cuffst','pockst','elbst','welt','letter','bk0','bk1')): bpy.data.objects.remove(o); continue
        if o.data.shape_keys: [o.driver_remove('data.shape_keys') if 0 else None]; o.data.shape_keys.animation_data_clear(); o.shape_key_clear()
        [o.modifiers.remove(m) for m in list(o.modifiers)]; o.parent=None; f=len(o.data.polygons); goal=dict(skin=3600,coat=4200,hair1=3600,hair2=2600,beard=1800,tache=500,trousers=900,hat=900,apron=500).get(o.name.split('_')[-1].split('.')[0],max(60,f*.12)); 
        if f>goal*1.1: m=o.modifiers.new('d','DECIMATE'); m.ratio=goal/f; m.use_collapse_triangulate=False; C.apply_mods(o)
    ms=[o for o in c.objects if o.type=='MESH']; o=C.join(ms,N+'_LO'); o.parent=rig; m=o.modifiers.new('rig','ARMATURE'); m.object=rig
    for b in('eye.L','eye.R'): rig.data.bones[b].use_deform=True
    C.log(n,tot,'->',len(o.data.polygons)); C.save('01_characters/%s_lo.blend'%n)
