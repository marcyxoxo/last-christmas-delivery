"""Hand props. present(): THE red present, 0.27 x 0.27 x 0.21 m, origin at its centre bottom."""
import bpy, numpy as np, math
from lcd import core as C, mat as M
from chars.parts import *
from chars.dress import ringpath
def present(c=None,name='PRESENT'):
    c=C.coll(name) if c is None else c; W,H=.27,.21; w=W/2; r=.006
    red=M.paint('LCD_present_red','#b3141c',shade='#420718',light='#f4503a',stroke=16,var=.45,rough=.34,kind='paper',kbump=1.3,bump=.12,edge=.5,cav=.6,coat=.35,space='rest'); gold=M.paint('LCD_present_gold','#c8912f',shade='#5a2f12',light='#ffe08a',stroke=26,var=.5,rough=.30,bump=.10,edge=.55,metal=.35,sheen=.6,space='rest',grain_axis='x'); tagm=M.paint('LCD_present_tag','#efe0bd','#9b8260','#fffbe8',stroke=40,kind='paper',rough=.8,space='rest')
    def box(n,x,y,z,o,m,b,sub=0): v=[(i*x/2+o[0],j*y/2+o[1],k*z/2+o[2]) for i in(-1,1) for j in(-1,1) for k in(-1,1)]; return C.mesh(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],c,m,bevel=b,seg=3)
    b=box(name+'_box',W-.006,W-.006,H,(0,0,H/2),red,.007); ob=[b]; f=[]
    # the wrapping's long seam and the taped end flaps, flush with the paper
    for k in(1,-1): ob.append(box(name+'_seam%d'%k,.0014,W-.05,.0010,(k*.062,0,H),red,0))
    rw=.036
    for ax in(0,1):
        p=[(-w-.001,-.001),(-w-.001,H*.5),(-w-.001,H+.001),(0,H+.0016),(w+.001,H+.001),(w+.001,H*.5),(w+.001,-.001),(0,-.0016)]; q=crv([p[0],p[1],p[2]],12).tolist() if 0 else None; cs=[]
        for i in range(8): a,b2=np.array(p[i]),np.array(p[(i+1)%8]); cs+=[a*(1-t)+b2*t for t in np.linspace(0,1,6,endpoint=False)]
        cs=np.array(cs); P3=np.c_[cs[:,0],0*cs[:,0],cs[:,1]] if ax==0 else np.c_[0*cs[:,0],cs[:,0],cs[:,1]]; up=(0,1,0) if ax==0 else (1,0,0); n=len(P3); T=nrm(np.roll(P3,-1,0)-np.roll(P3,1,0)); S=np.array(up,float); V=[]; pr=flat(rw,.0022,16,.4)
        for i in range(n): nn=np.cross(S,T[i]) if ax==0 else np.cross(T[i],S)*-1*-1; nn=nrm(nn); cc=np.array([0,0,H/2]); nn=nn if nn@(P3[i]-cc)>0 else -nn; V.append(P3[i]+pr[:,:1]*nn*(1.+ (ax==1)*.3)+nn*(ax==1)*.0012+pr[:,1:]*S)
        ob.append(C.mesh(name+'_ribbon%d'%ax,np.vstack(V),grid_faces(n,16,True,True),c,gold,smooth=60))
    top=np.array([0,0,H+.004]); parts=[]
    for a,(L,h,tw) in ((20,(.105,.062,.2)),(200,(.098,.058,-.2)),(75,(.070,.048,.1)),(255,(.066,.050,-.1))):
        d=np.array([math.cos(D_(a)),math.sin(D_(a)),0]); s=np.array([-d[1],d[0],0]); pa=crv([top,top+d*L*.35+[0,0,h*.75],top+d*L*.85+[0,0,h],top+d*L*1.02+[0,0,h*.45],top+d*L*.65+[0,0,h*.10],top+d*L*.05+[0,0,.004]],34); sc=np.interp(np.linspace(0,1,34),[0,.2,.5,.8,1],[.45,.95,1.12,.95,.45]); T,N_,B_=frames(pa,(0,0,1)); V=[]
        for i in range(34): u=np.linspace(-1,1,9); wv=.0028*np.sin(u*4.5+a)*np.sin(i/33*np.pi); bb=nrm(s+T[i]*tw*.0); nn=nrm(np.cross(bb,T[i])); V.append(np.vstack([pa[i]+np.outer(u*rw/2*sc[i],bb)+np.outer(wv+.0011,nn),pa[i]+np.outer(u[::-1]*rw/2*sc[i],bb)+np.outer(wv[::-1]-.0011,nn)]))
        parts.append((np.vstack(V),[tuple(x) for x in grid_faces(34,18,False,True)],None))
    for a,L in ((-28,.125),(152,.115)):
        d=np.array([math.cos(D_(a)),math.sin(D_(a)),0]); s=np.array([-d[1],d[0],0]); pa=crv([top+[0,0,.006],top+d*L*.35+[0,0,.022],top+d*L*.75+[0,0,.004],top+d*L*1.02+[0,0,.007],top+d*L*1.18+[0,0,-.018]],24); V=[]; T,_,_=frames(pa,(0,0,1))
        for i in range(24): u=np.linspace(-1,1,9); e=.010*(np.abs(u)-.5)*(i>21)*(i-21); nn=nrm(np.cross(s,T[i])); nn=nn if nn[2]>0 else -nn; V.append(np.vstack([pa[i]+np.outer(u*rw*.42,s)+np.outer(e,T[i])+nn*.001,pa[i]+np.outer(u[::-1]*rw*.42,s)+np.outer(e[::-1],T[i])-nn*.001]))
        parts.append((np.vstack(V),[tuple(x) for x in grid_faces(24,18,False,True)]+[tuple(range(18))[::-1],tuple(23*18+j for j in range(18))],None))
    k=ball(top+[0,0,.016],(.020,.017,.015),18,12); v=k[0]; v+= np.c_[0*v[:,0],0*v[:,0],.0016*np.sin(v[:,0]*420)]; parts.append((v,k[1],None)); ob.append(part(name+'_bow',merge(parts),gold,c,smooth=70))
    tg=np.array([[-.022,-.034],[.022,-.034],[.022,.022],[.012,.034],[-.012,.034],[-.022,.022]]); th=D_(24); V=[]; 
    for z in(0,.0014): V+=[(.085+x*math.cos(th)-y*math.sin(th),-.095+x*math.sin(th)+y*math.cos(th),H+.0035+z+.006*max(0,-y/.034)) for x,y in tg]
    ob.append(C.mesh(name+'_tag',V,[tuple(range(6))[::-1],tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],c,tagm,bevel=.0006)); e=np.array([.085-.028*math.sin(th),-.095+.028*math.cos(th),H+.005]); ob.append(part(name+'_string',merge([sweep(crv([e,(e+top)/2+[.004,0,.010],top+[0,0,.012]],14),circ(.0011,6))]),gold,c)); hp=ball(e-[0,0,.0006],(.0032,.0032,.0012),10,5); ob.append(part(name+'_hole',hp,M.P('brass',space='rest',suffix='r'),c))
    root=C.empty(name+'_ROOT',c=c,size=.2); [setattr(o,'parent',root) for o in ob]; return root
def D_(a): return math.radians(a)
def follow(root,fn,f0,f1):
    """Key a prop from fn(frame) -> world matrix."""
    root.rotation_mode='QUATERNION'; p=None
    for f in range(f0,f1+1):
        m=fn(f); root.location=m.to_translation(); q=m.to_quaternion(); q=-q if p is not None and q.dot(p)<0 else q; p=q.copy(); root.rotation_quaternion=q; root.keyframe_insert('location',frame=f); root.keyframe_insert('rotation_quaternion',frame=f)
def watch(c=None,name='WATCH'):
    """Brass pocket watch with an open lid, crystal and plain ticks. Origin at the centre of the case, face up (+Z), 12 o'clock +Y."""
    c=C.coll(name) if c is None else c; br=M.P('brass',space='rest',suffix='r'); r=.030; ob=[part(name+'_case',lathe(np.array([(0,-.006),(.020,-.006),(.027,-.004),(.030,0),(.0305,.003),(.028,.0055),(.0265,.0055),(.0262,.0035),(0,.0035)]),40),br,c,smooth=40),part(name+'_dial',lathe(np.array([(.0262,.0037),(.013,.0039),(0,.0040)]),36),M.paint('LCD_dial','#f0e4c6','#a58d6a','#fffbe8',stroke=90,var=.25,rough=.45,bump=.03,space='rest'),c)]; ink=M.paint('LCD_ink','#17141c',rough=.5,var=.1,bump=0,space='rest'); q=[]
    for i in range(12): a=i*math.pi/6; d=np.array([math.sin(a),math.cos(a),0]); q.append(sweep(np.array([d*.0205+[0,0,.0042],d*.0225+[0,0,.0042],d*(.0245)+[0,0,.0042]]),circ(.0007 if i%3 else .0011,5)))
    ob.append(part(name+'_ticks',merge(q),ink,c)); 
    for n,L_,a,w in(('h',.013,-32,.0013),('m',.019,-8,.0009)): d=np.array([math.sin(D_(a)),math.cos(D_(a)),0]); ob.append(part(name+'_'+n,sweep(np.array([-d*.004+[0,0,.0048],d*L_*.5+[0,0,.0050],d*L_+[0,0,.0048]]),circ(w,5),np.array([1,1,.3])),ink,c))
    ob+=[part(name+'_crown',merge([lathe(np.array([(0,.030),(.0035,.030),(.0045,.033),(.0045,.037),(0,.038)])[:, :],14,rot=np.array([[1,0,0],[0,0,1],[0,1,0]]).T),(*sweep(ringpath((0,.042,0),(0,0,1),.0062,14),circ(.0012,6),up=(0,0,1),closed=True)[:2],None)]),br,c),part(name+'_lid',lathe(np.array([(0,.0028),(.018,.0022),(.027,.0006),(.030,-.0016),(.0292,-.0022),(.026,-.0004),(.017,.0010),(0,.0016)]),40,c=(-.0585,0,.018),rot=np.array([[math.cos(D_(118)),0,math.sin(D_(118))],[0,1,0],[-math.sin(D_(118)),0,math.cos(D_(118))]])),br,c,smooth=50),C.mesh(name+'_glass',*(lambda b:(b[0]*[1,1,.22]+[0,0,.0045],b[1]))(ball((0,0,0),.0262,24,12)),c,M.glass('glass_watch',rough=.02),smooth=180)]
    root=C.empty(name+'_ROOT',c=c); [setattr(o,'parent',root) for o in ob]; return root
def lantern(c=None,name='LANTERN',power=26.):
    """The conductor's railway lantern: brass and iron cage, glass chimney, live flame. Origin at the top of the bail (grip)."""
    c=C.coll(name) if c is None else c; br=M.P('brass',space='rest',suffix='r'); ir=M.P('iron',space='rest',suffix='r'); z0=-.345; P=[lathe(np.array([(0,0),(.060,0),(.066,.006),(.066,.030),(.056,.040),(.050,.052),(.034,.056),(0,.056)])+[0,z0],36),lathe(np.array([(.050,.170),(.060,.176),(.058,.186),(.044,.200),(.040,.222),(.052,.226),(.050,.234),(.030,.244),(0,.246)])+[0,z0],36)]; w=[]
    for a in np.linspace(0,2*np.pi,6,endpoint=False): d=np.array([math.cos(a),math.sin(a),0]); w.append(sweep(crv([d*.058+[0,0,z0+.034],d*.068+[0,0,z0+.075],d*.068+[0,0,z0+.140],d*.056+[0,0,z0+.178]],12),circ(.0022,6)))
    for z in(.085,.130): w.append((*sweep(ringpath((0,0,z0+z),(0,0,1),.069,36),circ(.0020,6),up=(0,0,1),closed=True)[:2],None))
    bl=crv([(-.056,0,z0+.195),(-.066,0,z0+.250),(-.045,0,z0+.325),(0,0,z0+.347),(.045,0,z0+.325),(.066,0,z0+.250),(.056,0,z0+.195)],34); ob=[part(name+'_body',merge(P),br,c,smooth=40),part(name+'_cage',merge(w),ir,c),part(name+'_bail',sweep(bl,circ(.0030,7)),ir,c),part(name+'_grip',sweep(bl[14:20],circ(.0068,10)),M.P('wood',space='rest',suffix='btn',stroke=40),c),part(name+'_glass',lathe(np.array([(.034,.055),(.046,.080),(.050,.110),(.044,.145),(.034,.172)])+[0,z0],32),M.glass('glass_lamp',col='#ffe9c4',rough=.02),c,smooth=180)]
    fl=ball((0,0,0),1.,16,12); v=fl[0]; u=(v[:,2]+1)/2; k=(1-u)**.6*np.minimum(1,u*4+.3); fv=np.c_[v[:,0]*.013*(k+.12),v[:,1]*.013*(k+.12),z0+.066+u*.062]; ob.append(C.mesh(name+'_flame',fv,fl[1],c,M.glow('LCD_flame','#ff9a2e',55,'#fff0b8'),smooth=180)); lt=L_('POINT',name+'_light',(0,0,z0+.105),power,'#ffa24a',.03,c); ob.append(lt); root=C.empty(name+'_ROOT',c=c); [setattr(o,'parent',root) for o in ob]
    e=lt.data.driver_add('energy').driver; e.type='SCRIPTED'; e.expression='%g*(1+.10*sin(frame*1.7)+.07*sin(frame*2.9+1)+.05*sin(frame*4.3))'%power; return root
def L_(k,n,loc,p,col,sz,c): from lcd import look as LK; return LK.light(k,n,loc,None,p,col,sz,c=c)
def hang(root,grip,f0,f1,sw=.12,seed=1):
    """A lantern hanging from a moving grip point: a damped pendulum driven by the hand's acceleration."""
    root.rotation_mode='XYZ'; a=[0.,0.]; v=[0.,0.]; g=9.8/.30; dt=1/24/6; P_=[grip(f0-1),grip(f0)]; vel=(P_[1]-P_[0])*24
    for f in range(f0,f1+1):
        p=grip(f); q=grip(f+1); nv=(q-p)*24; acc=(nv-vel)*24*.5; vel=nv
        for _ in range(6):
            for i,s in((0,1),(1,-1)): ac=-g*math.sin(a[i])-acc[1-i]*s/.30*-1*(1 if i==0 else -1)*-1-v[i]*1.6; v[i]+=ac*dt; a[i]=max(-1.1,min(1.1,a[i]+v[i]*dt))
        root.location=p; root.rotation_euler=(a[0]+sw*.3*math.sin(f*.17+seed),a[1]+sw*.35*math.sin(f*.13+seed*2),.3); root.keyframe_insert('location',frame=f); root.keyframe_insert('rotation_euler',frame=f)
