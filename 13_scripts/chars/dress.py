"""Reusable costume pieces: boots, bands, patches, buttons, scarves, goggles, straps, hair."""
import numpy as np, math
from lcd import core as C, mat as M
from chars.parts import *
def add(ch,name,vf,mat,mode='skin',uv=False,shade=60,**k):
    """shade = smooth-shading angle, smooth = skin weight relaxation passes."""
    o=part(ch['name']+'_'+name,vf,mat,ch['coll'],smooth=shade,uv=uv); bind(o,ch,mode,**k); return o
def ringpath(c,ax,r,n=48,x=None,r2=None): B=rot_to(ax,x if x is not None else (1,0,0)); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.asarray(c)+np.cos(a)[:,None]*r*B[:,0]+np.sin(a)[:,None]*(r2 or r)*B[:,1]
def band(c,ax,r,w,th,n=48,r2=None,x=None,wob=0.,seed=0,k=16,pw=.6):
    p=ringpath(c,ax,r,n,x,r2); 
    if wob: a=np.linspace(0,2*np.pi,n,endpoint=False); q=R(seed).uniform(0,6.28,3); p=p+np.asarray(nrm(ax))*(wob*(np.sin(2*a+q[0])+.6*np.sin(5*a+q[1])))[:,None]
    V,F,uv=sweep(p,flat(th,w,k,pw),up=ax,closed=True); return V,F,uv
def knituv(vf,st): v,f,u=vf; per=.0; return v,f,np.c_[u[:,1]*st[1],u[:,0]/st[0]]
def patch(b,c,dr,right,up,w,h,off=.004,nu=16,nv=16,pw=.5,th=.004,bulge=0.):
    """Cloth patch laid on a surface: returns shell and its outline with normals (for stitching)."""
    dr,right,up=nrm(dr),nrm(right),nrm(up); x=np.linspace(-1,1,nu); y=np.linspace(-1,1,nv); X,Yy=np.meshgrid(x,y,indexing='ij'); k=(np.maximum(np.abs(X),np.abs(Yy))+1e-6)/((np.abs(X)**(2/pw)+np.abs(Yy)**(2/pw))**(pw/2)+1e-6); X,Yy=X*k,Yy*k; P=np.asarray(c)+(X.ravel()*w/2)[:,None]*right+(Yy.ravel()*h/2)[:,None]*up; H,N=cast(b,P-dr*.3,dr,off); bl=bulge*np.clip(1-np.maximum(np.abs(X),np.abs(Yy)).ravel()**4,0,1); A=H+N*(th+bl)[:,None]; m=len(A); f=grid_faces(nu,nv); bd=np.r_[np.arange(nu)*nv,(nu-1)*nv+np.arange(1,nv),(np.arange(nu-1)*nv+nv-1)[::-1],np.arange(1,nv-1)[::-1]]; side=[(bd[i],bd[(i+1)%len(bd)],bd[(i+1)%len(bd)]+m,bd[i]+m) for i in range(len(bd))]
    F=[tuple(q) for q in f[:,::-1]]+[tuple(q+m) for q in f]+side; inn=np.where(np.ones(nu*nv))[0]; ip=(P-c); O=H[bd]*1.; ce=H.mean(0); O=O+(ce-O)*(.006/np.maximum(np.linalg.norm(ce-O,axis=1),1e-6))[:,None]; return (np.vstack([H-N*.004,A]),F,None),O+N[bd]*(th+.0004),N[bd]
def button(c,n,r=.012,kind='four'):
    B=rot_to(n,(0,0,1)); pr=[(0,-.002),(r*.7,-.002),(r*.98,.0005),(r,.0028),(r*.93,.0046),(r*.74,.0042),(r*.62,.0024),(0,.0022)]; q=[lathe(np.array(pr)*[1,r/.012],20,c,B)]; th=[]
    for a in(1,-1): d=(B[:,0]+a*B[:,1])*r*.26; p=crv([c-d+B[:,2]*.0015*r/.012,c-d*.6+B[:,2]*.0042*r/.012,c+d*.6+B[:,2]*.0042*r/.012,c+d+B[:,2]*.0015*r/.012],7); th.append(sweep(p,circ(.0011*r/.012,5),up=B[:,2]))
    return q[0],merge(th)
def boot(ch,S,over=1.18,shaft=.52,rs=1.2,sole=.018,toe=1.):
    """Leather boot around the foot: fused upper, stacked sole with heel, tongue, laces, welt stitching, pull tab."""
    N=ch['N']; an,ba,tp=N['foot.'+S][0],N['foot.'+S][1],N['toe.'+S][1]; f=nrm((tp-an)*[1,1,0]); rt=np.cross(f,[0,0,1]); L=np.linalg.norm((tp-an)[:2])*over; u=np.array([0,0,1.]); hl=an*[1,1,0]-f*L*.30; k=L/.13; shin=nrm(N['shin.'+S][0]-an); top=an+shin*np.linalg.norm(N['shin.'+S][0]-an)*shaft; r=.044*k*rs; pt=lambda a,b,c: hl+f*a*L+rt*b*L+u*(c*L+sole)
    P=[ball(pt(.10,0,.20),(.0,)*3) if 0 else ball(pt(.17,0,.25),(r*.98,r*1.05,L*.30)),ball(pt(.55,0,.25),(r*.94,L*.34,L*.27)),ball(pt(.98,0,.16),(r*1.12*toe,L*.32*toe,L*.185*toe)),ball(pt(1.14,0,.175),(r*.98*toe,L*.21*toe,L*.165*toe)),ball(pt(.36,0,.46),(r*.92,L*.25,L*.27)),ball(pt(.50,0,.40),(r*.80,L*.20,L*.20))]
    B=np.c_[rt,f,u]; P=[( (v-v.mean(0))@B.T+v.mean(0),F,None) for v,F,_ in P]; SL=np.linalg.norm(N['shin.'+S][0]-an); W_=ch['W'][:,ch['wn'].index('shin.'+S)]; cs,rs_=[],[]
    for q in np.linspace(.22,shaft,6): p0=an+shin*SL*q; m=(np.abs((ch['v']-p0)@shin)<.05*SL)&(W_>.4); w_=ch['v'][m]; ce=w_.mean(0); ce=ce+shin*((p0-ce)@shin); cs.append(ce); rs_.append(np.linalg.norm((w_-ce)-np.outer((w_-ce)@shin,shin),axis=1).max()+.017*k)
    top=cs[-1]; sp=crv([pt(.18,0,.24),an+shin*.02*k]+cs,30); th=np.linspace(0,1,30); rr_=np.interp(th,np.r_[0,.12,np.linspace(.26,1,6)],np.r_[r*1.02,r*1.0,np.maximum(rs_,r*.98)]); P.append(sweep(sp,circ(1.,24),rr_+.0022*k*np.sin(th*26)*(th<.75),up=f)); rtop=rr_[-1]; o=remesh(ch['name']+'_boot_'+S,P,.0045*k**.5,4,ch['coll'])
    v=C.co(o.data); q=v[:,2]; v[:,2]=np.where(q<sole+.002,sole+.002+(q-sole-.002)*.08,q); a=(v-hl)@f/L; w=np.exp(-((a-.80)/.055)**2)+.8*np.exp(-((a-.68)/.05)**2); hi=C.smoothstep(sole+.12*L,sole+.36*L,v[:,2])*(a<1.05); v=v+C.normals(o.data)*(-.0045*k*w*hi)[:,None]; an_=np.exp(-(((v-an)@shin/L-.02)/.05)**2)+np.exp(-(((v-an)@shin/L-.16)/.05)**2); v=v+C.normals(o.data)*(-.0035*k*an_*(a>.0))[:,None]; C.set_co(o.data,v); o.data.materials.append(ch['m']['boot']); C.finish(o,smooth=180,gain=1.6); bind(o,ch,'skin',('foot','toe','shin'),smooth=6)
    # sole outline
    t=np.linspace(0,2*np.pi,56,endpoint=False); y=.62-.80*np.cos(t)*1.0; y=(y-y.min())/np.ptp(y)*1.40-.035; w=(.31+.075*C.smoothstep(.45,1.0,y)-.045*np.exp(-((y-.45)/.22)**2))*np.sign(np.sin(t))*np.abs(np.sin(t))**.72*rs*1.02*toe**.5; out=hl+f*(y*L)[:,None]+rt*(w*L)[:,None]; ce=out.mean(0)
    lay=[(.90,.0),(.985,.0015),(1.,.35),(1.0,.9),(1.045,.92),(1.05,1.22),(.98,1.25)]; V=np.vstack([ce+(out-ce)*a+u*sole*b for a,b in lay]); F=[tuple(x) for x in grid_faces(len(lay),56,False,True)]+[tuple(range(56))[::-1],tuple((len(lay)-1)*56+j for j in range(56))]; lift=lambda V:V+u*(C.smoothstep(.90,1.40,(V-hl)@f/L)*.05*L)[:,None]; add(ch,'sole_'+S,(lift(V),F,None),ch['m']['sole'],bones=('foot','toe'),shade=30)
    q=lift(ce+(out-ce)*1.02+u*sole*1.24); add(ch,'welt_'+S,stitches(np.vstack([q,q[:1]]),np.tile(u,(57,1)),.0085*k,.0055*k,.0009*k),ch['m']['thread'],bones=('foot','toe'))
    b=bvh(o); mid=[pt(a,0,1.1) for a in(.86,.76)]+[top*(1-t)+an*t+f*.2 for t in(.80,.58,.36,.12)]; H,Nn=cast(b,mid[:2],-u,.002); H2,N2=cast(b,mid[2:],-f,.002); H,Nn=np.vstack([H,H2]),np.vstack([Nn,N2]); tg=crv(np.vstack([H[:1]-Nn[:1]*.002,H,H[-1:]+shin*.014*k]),26); nn=near(b,tg)[1]; V,F_,_=sweep(tg,flat(.026*k*rs,.005*k),up=nn[0]); add(ch,'tongue_'+S,(V,F_,None),ch['m']['boot2'],bones=('foot','toe','shin')); L_,Ey=[],[]
    for i in range(len(H)):
        j=min(i+1,len(H)-1); sw=.017*k*rs; tn=nrm(H[min(i+1,len(H)-1)]-H[max(i-1,0)]); sd=nrm(np.cross(Nn[i],tn)); A,An=near(b,[H[i]+sd*sw,H[i]-sd*sw],.0025*k); D,_=near(b,[H[j]+nrm(np.cross(Nn[j],tn))*sw],.0025*k); L_.append(sweep(crv([A[0],H[i]+Nn[i]*.0062*k,A[1]],9),circ(.0021*k,6),up=Nn[i]))
        if j>i: L_.append(sweep(crv([A[1],(A[1]+D[0])/2+Nn[i]*.0085*k,D[0]],9),circ(.0021*k,6),up=Nn[i]))
        for e in(0,1): Ey.append(( *sweep(ringpath(A[e]-An[e]*.0012*k,An[e],.0036*k,10),circ(.0012*k,5),up=An[e],closed=True)[:2],None))
    e=H[-1]+Nn[-1]*.008*k
    for s in(1,-1): lp=crv([e,e+rt*s*.022*k+u*.008*k+f*.006*k,e+rt*s*.030*k-u*.012*k+f*.008*k,e+rt*s*.010*k-u*.006*k+f*.004*k,e],14); L_.append(sweep(lp,circ(.0021*k,6),up=f)); L_.append(sweep(crv([e,e+rt*s*.012*k-u*.018*k+f*.007*k,e+rt*s*.016*k-u*.040*k+f*.006*k],9),circ(.002*k,6),up=f))
    add(ch,'laces_'+S,merge(L_),ch['m']['lace'],bones=('foot','toe','shin')); add(ch,'eyelets_'+S,merge(Ey),M.P('brass',space='rest',suffix='r'),bones=('foot','toe','shin')); return o,top,shin,rtop
def scarf(ch,path,w,h,st,mat,name='scarf',turnscale=None,mode='skin',seed=0,**k):
    n=len(path); rg=R(seed); a=np.linspace(0,n/9,n); base=flat(w,h,26,.75); wr=1+.10*np.sin(a*2.2+1)+.06*np.sin(a*5.1); f=lambda i: base*[wr[i]*(1+.0),1/wr[i]]+np.c_[(.10*h*np.sin(base[:,1]/w*9+a[i]*1.5)),np.zeros(26)]
    V,F,uv=sweep(path,f,up=k.pop('up',(0,0,1))); per=2*(w+h)*.86; return add(ch,name,(V,F,np.c_[uv[:,1]*round(per/st),uv[:,0]/st]),mat,mode,uv=True,shade=180,**k)
def goggles(ch,cs,ns,r,strap,glasscol='#7fb7a2',bone='head'):
    m=M.P('brass',space='rest',suffix='r'); gl=M.paint('LCD_lens_'+ch['name'],glasscol,shade='#143038',light='#f7ffe8',stroke=30,var=.5,rough=.06,bump=.02,edge=0,cav=0,coat=1.,metal=.35,space='rest'); br,ln,le=[],[],[]
    for c,n in zip(cs,ns):
        B=rot_to(n,(0,0,1)); s=r/.033; br.append(lathe(np.array([(.018,-.004),(.030,-.004),(.0335,.004),(.031,.010),(.0325,.013),(.037,.015),(.038,.019),(.036,.0225),(.031,.0225),(.0295,.019),(.0285,.012)])*s,36,c,B)); ln.append(lathe(np.array([(.030,.0155),(.026,.0195),(.016,.0225),(0.0001,.0235)])*s,30,c,B)); le.append(( *sweep(ringpath(np.asarray(c)-nrm(n)*.002*s,n,.034*s,36),circ(.0072*s,10,.006*s),up=n,closed=True)[:2],None))
        for a in np.linspace(0,2*np.pi,8,endpoint=False): q=np.asarray(c)+B[:,0]*math.cos(a)*.0345*s+B[:,1]*math.sin(a)*.0345*s+B[:,2]*.0222*s; br.append(ball(q,.0018*s,8,5))
    a,b=np.asarray(cs[0],float),np.asarray(cs[1],float); d=nrm(b-a); n=nrm(np.asarray(ns[0])+ns[1]); p=crv([a+d*r*1.02+n*.008,(a+b)/2+n*.013,b-d*r*1.02+n*.008],10); br.append(sweep(p,circ(.0042*r/.033,8),up=n))
    add(ch,'gog_brass',merge(br),m,'rigid:'+bone,shade=35); add(ch,'gog_lens',merge(ln),gl,'rigid:'+bone,shade=180); add(ch,'gog_pad',merge(le),ch['m']['leather2'],'rigid:'+bone,shade=180); add(ch,'gog_strap',sweep(strap[0],flat(.021*r/.033,.0042),up=strap[1])[:2]+(None,),ch['m']['leather'],'rigid:'+bone,shade=50)
def hair(ch,mat,roots,nrs,dirf,rg,ln=(.07,.11),wd=(.022,.034),th=.011,curl=.6,lift=.014,name='hair',bones=None,n=14,strands=11):
    strands=2 if LOD[0] else strands; ps=[clump(p,q,dirf(p,q,rg),rg.uniform(*ln),rg.uniform(*wd),th*rg.uniform(.8,1.25),rg,curl*rg.normal(0,1),lift=lift*rg.uniform(.5,1.4),n=n,strands=strands) for p,q in zip(roots,nrs)]; o=part(ch['name']+'_'+name,merge(ps),mat,ch['coll'],smooth=180,uv=True)
    v=C.co(o.data); g=o.vertex_groups.new(name='head'); g.add(list(range(len(v))),1.,'REPLACE')
    if bones: # loose tips follow spring bones
        per=n*18+strands*(n+1)*3; base=np.repeat(np.array(roots),per,0); one=np.r_[np.repeat(np.linspace(0,1,n),18),np.tile(np.repeat(np.linspace(0,1.1,n+1),3),strands)]; t=np.clip((np.tile(one,len(roots))-.25)/.75,0,1)**1.4*.85; W=np.array([1/(np.linalg.norm(v-ch['toh'](b),axis=1)+.02)**3 for _,b in bones]); W/=W.sum(0); g.remove(list(range(len(v)))); [g.add([i],float(1-t[i]),'REPLACE') for i in range(len(v))]
        for (nm,_),w in zip(bones,W): h=o.vertex_groups.new(name=nm); [h.add([int(i)],float(w[i]*t[i]),'REPLACE') for i in np.where(w*t>.01)[0]]
    ch['objs'].append((o,False)); return o
def sample(ch,mask,n,rg,off=0.):
    n=int(n*.55) if LOD[0] else n; return sample_(ch,mask,n,rg,off)
def sample_(ch,mask,n,rg,off=0.):
    """Even random points on the body mesh where mask (per base vertex) is set."""
    ix=np.where(mask)[0]; p=ch['v'][ix]; o=[int(rg.integers(len(ix)))]; d=np.linalg.norm(p-p[o[0]],axis=1)
    for _ in range(min(n,len(ix))-1): j=int(np.argmax(d*rg.uniform(.75,1.,len(d)))); o.append(j); d=np.minimum(d,np.linalg.norm(p-p[j],axis=1))
    q=p[o]+rg.normal(0,.003,(len(o),3)); P_,N_=near(ch['bv'],q,off); return P_,N_
