import numpy as np, bpy
from lcd import core as C
from chars import dress as D, parts as Q
o_=D.cast
def cast(b,p,d,off=0.,dist=5.):
    r=o_(b,p,d,off,dist)
    if len(p)==4: C.log('cast from',np.round(p,3).tolist(),'dir',np.round(np.atleast_2d(d)[0],2).tolist(),'->',np.round(r[0],3).tolist())
    return r
D.cast=cast; C.reset()
from chars import pip
b0=D.boot
def boot(ch,S,**k):
    C.log(S,'ankle',ch['N']['foot.'+S][0].round(3),'ball',ch['N']['foot.'+S][1].round(3),'toe',ch['N']['toe.'+S][1].round(3),'knee',ch['N']['shin.'+S][0].round(3)); r=b0(ch,S,**k); v=C.co(r[0].data)
    for z in(.03,.06,.09,.12,.15): m=abs(v[:,2]-z)<.006; C.log('boot z',z,'y',v[m,1].min().round(3),v[m,1].max().round(3),'x',v[m,0].min().round(3),v[m,0].max().round(3)) if m.any() else None
    q=bpy.data.objects['PIP_trousers']; w=C.co(q.data); [C.log('trous z',z,'y',w[m,1].min().round(3),w[m,1].max().round(3)) for z in(.09,.12,.15,.2) for m in[(abs(w[:,2]-z)<.006)&(w[:,0]>0)] if m.any()]
    raise SystemExit(0)
pip.boot=boot; pip.build()
