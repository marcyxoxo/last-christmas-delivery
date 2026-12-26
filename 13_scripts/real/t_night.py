import bpy,sys,time
from lcd import core as C,look as L
from real import kit as R, worlds as W
a=C.args(); C.reset(); from film import core as K
K.setup('test',int(a[1]),int(a[2])); s=K.Shot('S25'); s.mode='test'; at=(0,0,0); W.alpsnight(s,at,sea='nosea' not in a); V=dict(wide=((-14.,8.,1.),(6.,-10.,6.5),22),side=((-15.5,-9.,2.3),(0,-7.,1.4),40),up=((-16,2,1.5),(20,6,7.5),20))
from sky import horses as H, sleigh as S_
if 'team' in a: sl=S_.load(); t=H.load_team(); rig=S_.hitch(sl,t); H.fly(t,-30,60,beats=1.4); H.formation(t,1.); H.bake(t,1,20)
R.grade(s.expo)
for v in a[0].split(','): p,q,l=V[v]; c=L.cam('c'+v,p,q,l); c.data.clip_end=90000; L.shoot(C.path('11_preview_renders','real','night_%s.png'%v),6)
