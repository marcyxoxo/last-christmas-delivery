import bpy, numpy as np, math
from lcd import core as C, mat as M
from chars.cast import *; from chars.dress import *; from chars import rig as Z
def hairline(front=1.736,temple=1.684,ear=1.60,nape=1.535):
    return lambda v: C.smoothstep(-.005,.009,v[:,2]-np.interp(v[:,1],[-.15,-.085,-.045,.02,.10],[front,front-.012,temple,ear,nape]))
def build(name='PIP',pal=None,rich=True,hat=None,beardy=False,face=(),apron=None,tails=True):
    pal={**dict(coat=('#2f5638','#0f262b','#86a85e'),trim=('#d9c193','#7a5a44','#fff0c9'),scarf=('#ad231d','#3d0b18','#f0694a'),knit=('#d59b35','#6b3a1c','#ffd98a'),hair=('#a5521f','#43181a','#f5a958'),trous=('#5b4c48','#221d2a','#94806c'),skin=('#e6ab86','#a4524c','#ffdcb8'),iris=('#4c8f63','#c9a54a')),**(pal or {})}
    hc=np.array(M.rgb(pal['hair'][0])[:3])/np.array(M.rgb(pal['skin'][0])[:3])*.75; rg=R(11); f=Y.face('male'); e=f['eyes']['L']
    ops=[('scale',(e[0],e[1],e[2]),(.036,.06,.034),(1.30,1.14,1.36),1),('scale',(0,-.12,1.500),(.080,.08,.036),(.74,.90,.80),0),('move',(0,-.10,1.485),(.075,.09,.034),(0,.002,.014),0),('scale',(0,-.160,1.588),(.030,.05,.026),(.62,.62,.66),0),('move',(0,-.170,1.592),(.016,.03,.013),(0,-.007,.004),0),('move',(.064,-.088,1.566),(.030,.05,.026),(.008,-.009,.000),1),('scale',(0,-.150,1.541),(.050,.05,.012),(.90,.80,.66),0),('move',(0,-.150,1.541),(.05,.05,.016),(0,.005,.003),0),('scale',(0,.0,1.73),(.13,.14,.08),(1.10,1.07,1.05),0),('move',(0,-.12,1.70),(.07,.05,.04),(0,-.006,.0),0)]
    ops+=list(face)
    sk=skin_mat('LCD_skin_'+name,*pal['skin']); HL=hairline()
    ch=common(name,'male',dict(hips=(.56,.62),spine1=(.50,.58),spine2=(.50,.56),chest=(.52,.56),neck=(.52,.60),clav=(.58,.6),uparm=(.50,.56),forearm=(.50,.60),hand=(.70,.72),fingers=(.68,.76),thigh=(.42,.62),shin=(.40,.62),foot=(.62,.66),toe=(.66,.66)),1.0,ops,(.118,.88,.40,.50,.16),sk,tints(hair=hc,scalp=HL),None,None,eyescale=1.29,eyemove=(.0,.004,.0),frk=1.)
    N=ch['N']; h=ch['h']; v0=Y.base('male')['v']; C.log(name,'height',round(h,3),'verts',len(ch['v']))
    m=ch['m']=dict(boot=M.P('leather',suffix='boot',kscale=2.4,kbump=.7),boot2=M.P('leather_dark',suffix='tongue'),sole=M.P('leather_dark',suffix='sole',kind='rock',kscale=9,rough=.8,bump=.3),lace=M.paint('LCD_lace',*pal['trim'],stroke=60,kind='weave',rough=.85,space='rest'),thread=M.paint('LCD_thread',*pal['trim'],stroke=60,rough=.8,space='rest',bump=.1),leather=M.P('leather',suffix='strap'),leather2=M.P('leather_dark',suffix='pad'))
    coat=M.paint('LCD_coat_'+name,*pal['coat'],stroke=17,var=.62,kind='felt',rough=.9,sheen=.45,space='rest',edge=.45,cav=1.); trim=M.paint('LCD_trim_'+name,*pal['trim'],stroke=22,kind='felt',kscale=.8,kbump=1.8,rough=.92,sheen=.5,space='rest',edge=.4); kn=M.paint('LCD_knit_'+name,*pal['knit'],stroke=26,kind='knit',rough=.88,sheen=.4,space='rest',edge=.3,var=.45); sc=M.paint('LCD_scarf_'+name,*pal['scarf'],stroke=20,kind='knit',rough=.88,sheen=.5,space='rest',edge=.35,var=.5); tr=M.paint('LCD_trous_'+name,*pal['trous'],stroke=22,kind='weave',rough=.9,sheen=.25,space='rest'); br=M.P('brass',space='rest',suffix='r'); wd=M.P('wood',space='rest',suffix='btn',stroke=40)
    # coat
    zk,zh,zn=N['shin.L'][0][2],N['thigh.L'][0][2],N['neck'][0][2]; zs=N['uparm.L'][0][2]; hem=zk+.02*(zh-zk); lv=[(hem,.052,.012,.012),(zk+.5*(zh-zk),.043,.012,.008),(zh,.034,.012,.0045),(zh+.35*(zs-zh),.028,.013,.003),(zh+.7*(zs-zh),.022,.010,.002),(zs-.005,.014,.002,.0008),(zn-.004,.012,0,0),(zn+.016,.016,0,0)]
    hood=[ball((0,N['neck'][0][1]+.052,zn-.014),(.076,.034,.038)),ball((0,N['neck'][0][1]+.066,zn-.052),(.056,.027,.046)),sweep(crv([(0,N['neck'][0][1]+.070,zn-.06),(.004,N['neck'][0][1]+.082,zn-.105),(.010,N['neck'][0][1]+.082,zn-.150)],10),circ(1.,14),np.linspace(.042,.010,10))]
    parts_=[coat_shell(ch,lv,folds=8,seed=4)]+[sleeve(ch,S,.050,.044,.043,end=.93,amp=.0058) for S in 'LR']+hood; o=remesh(name+'_coat',parts_,.0058,4,ch['coll']); v=C.co(o.data); ax=C.smoothstep(.0,1.,np.exp(-((v[:,2]-zs+.045)/.05)**2)*np.exp(-((np.abs(v[:,0])-N['uparm.L'][0][0]*.86)/.03)**2)); relief(o,.0032,13,2,(1,1,.45)); relief(o,.0045,24,5,(1.,1.,2.2),3,mask=ax); o.data.materials.append(coat); C.finish(o,smooth=180,gain=1.5); bind(o,ch,'skin',('hips','spine','chest','neck','clav','uparm','forearm','thigh'),smooth=9,skirt=(zh+.03,hem+.02)); b=torso_bvh(o); bs_=bvh(o); skb=dict(bones=('hips','spine','chest','neck','clav','thigh'),smooth=2,skirt=(zh+.03,hem+.02))
    # front flap, buttons, hem trim
    zz=np.linspace(zn-.012,hem+.004,40); x0=.030+.012*np.sin(np.linspace(0,1.6,40)); H,Nn=cast(b,np.c_[x0,np.full(40,-.6),zz],(0,1,0),.0035); H=C.smooth_field(H,np.c_[np.arange(39),np.arange(1,40)],2); add(ch,'flap',sweep(H,flat(.040,.0075,16,.45),up=Nn[0]),coat,**skb)
    for sd in(-.0155,.0155): Q_=H+Nn*.0042+np.array([sd,0,0]); add(ch,'flapst%d'%(sd>0),stitches(Q_,Nn,.0095,.006,.0010,cross=False),m['thread'],**skb)
    bt,tw=[],[]
    for i,u in enumerate((2,9,16,23,30)): B_,T_=button(H[u]+Nn[u]*.0045,Nn[u],.0135); bt.append((B_,i)); tw.append(T_)
    add(ch,'btn_b',merge([q for q,i in bt if i%2==0]),br,**skb); add(ch,'btn_w',merge([q for q,i in bt if i%2]),wd,**skb); add(ch,'btn_t',merge(tw),m['thread'],**skb)
    th=np.linspace(0,2*np.pi,90,endpoint=False); P_,Nh=cast(b,np.c_[np.sin(th)*.5,-np.cos(th)*.5,np.full(90,hem+.012)],np.c_[-np.sin(th),np.cos(th),0*th],.0015); P_=C.smooth_field(P_,np.c_[np.arange(90),(np.arange(90)+1)%90],2); add(ch,'hemtrim',sweep(P_,flat(.011,.026,14,.6),up=(0,0,1),closed=True),trim,**skb); Pc=np.vstack([P_,P_[:1]])+[0,0,.0165]; Hc,Nc=near(b,Pc,.001); add(ch,'hemst',stitches(Hc,Nc,.013,.012,.0011,cross=True,slant=.35),m['thread'],**skb)
    # pockets, elbow patches
    for S,sg in(('L',1),('R',-1)):
        dr=nrm([-.62*sg,1,0]); rt=nrm([1,.62*sg,0]); c_=np.array([.088*sg,-.02,zh+.008]); sh,O,On=patch(b,c_,dr,rt,(0,0,1),.076,.078,.002,th=.0045,bulge=.006); add(ch,'pocket'+S,sh,coat,**skb); add(ch,'pockst'+S,stitches(np.vstack([O,O[:1]]),np.vstack([On,On[:1]]),.0095,.006,.001),m['thread'],**skb); sh,O,On=patch(b,c_+[0,0,.034],dr,rt,(0,0,1),.084,.030,.009,th=.005); add(ch,'flapp'+S,sh,trim,**skb); B_,T_=button(*[q[0] for q in cast(b,[c_+[0,0,.030]-dr*.3],dr,.0145)],.008); add(ch,'pbtn'+S,B_,wd,**skb)
        el=N['forearm.'+S][0]; up=nrm(N['uparm.'+S][0]-N['forearm.'+S][1]); bk=nrm(np.array([.25*sg,1,.12])-up*(np.array([.25*sg,1,.12])@up)); ab=dict(bones=('uparm','forearm'),smooth=2); sh,O,On=patch(bs_,el,-bk,np.cross(up,bk),up,.050,.064,.0012,th=.003,pw=.9); add(ch,'elb'+S,sh,m['leather'],**ab); add(ch,'elbst'+S,stitches(np.vstack([O,O[:1]]),np.vstack([On,On[:1]]),.008,.006,.0009,cross=True),m['thread'],**ab)
        # turned-up cuff
        A,W_=N["forearm."+S][:2]; dn=nrm(W_-A); c0=A+(W_-A)*.80; V,F,uv=band(c0,dn,.0485,.034,.0125,wob=.002,seed=3+(S=='L'),k=18,n=54); add(ch,'cuff'+S,(V,F,None),trim,bones=('forearm',),smooth=2); q=ringpath(c0+dn*.010,dn,.0552,54); add(ch,'cuffst'+S,stitches(np.vstack([q,q[:1]]),nrm(np.vstack([q,q[:1]])-c0),.012,.007,.001),m['thread'],bones=('forearm',))
    # legs
    W=ch['W']; ix=lambda *a:[i for i,q in enumerate(ch['wn']) if q.split('.')[0] in a]; piece(ch,'trousers',((W[:,ix('thigh','shin','hips')].sum(1)>.5)&(ch['v'][:,2]<zk+.42*(zh-zk))).astype(float),.012,.004,tr,wr=.006,seed=8)
    for S in 'LR':
        bo,top,shn,rr=boot(ch,S,over=1.30,shaft=.50,rs=1.10,toe=1.08); V,F,uv=band(top-shn*.004,shn,rr*.93,.030,.019,wob=.0015,seed=1,k=22,n=48,pw=.9); add(ch,'sock'+S,(V,F,np.c_[uv[:,1]*14,uv[:,0]/.0062][:, ::1]),kn,uv=True,shade=180,bones=('shin',))
        hm=(W[:,ix('hand')].sum(1)+W[:,[i for i,q in enumerate(ch['wn']) if q.split('.')[0] in('index1','middle1','ring1','pinky1','thumb1') and q.endswith(S)]].sum(1)*.62+W[:,ix('forearm')].sum(1)*(np.abs((ch['v']-N['forearm.'+S][1])@nrm(N['forearm.'+S][1]-N['forearm.'+S][0]))<.035))*(ch['v'][:,0]*(1 if S=='L' else -1)>0); piece(ch,'mitt'+S,(hm>.5).astype(float),.0022,.0035,kn,knit=.0052)
    # scarf
    nb=N['neck'][0]; T=np.linspace(0,2*np.pi*2.15,86); rr=.066+.012*np.sin(T*.5+.4)+.004*T/6; sp=np.c_[np.sin(T+.5)*rr*1.10,nb[1]-.008-np.cos(T+.5)*rr*1.02,zn+.022+.013*np.sin(T*.93+1.)+.004*T/3-.010*np.cos(T+.5)]; scarf(ch,sp,.036,.019,.0056,sc,'scarf',bones=('neck','chest','spine2','clav'),smooth=6); chains=[]
    for tn,xs,ys,ln,sg in(('A',.040,-1,.25,1),('B',-.028,-1,.19,-1)):
        q=[(xs*.7,nb[1]-.068,zn+.016),(xs,nb[1]-.092,zn-.012)]; zq=np.linspace(zn-.04,zn-.02-ln,6); Hq,_=cast(b,np.c_[xs+sg*np.linspace(.004,.022,6),np.full(6,-.6),zq],(0,1,0),.013); pth=crv(q+[tuple(x) for x in Hq],44); bn=[]
        for i in range(4): a,bb=pth[int(4+i*9.8)],pth[min(int(4+(i+1)*9.8),43)]; bn.append(('scarf%s%d'%(tn,i+1),a,bb,'chest' if i==0 else 'scarf%s%d'%(tn,i),(0,-1,0)))
        chains+=bn; o2=scarf(ch,pth,.040,.0105,.0056,sc,'tail'+tn,mode='rigid:chest',up=(0,-1,0)); fr=[]; e_=pth[-1]; 
        for x in np.linspace(-.017,.017,8): s0=e_+[x,0,.002]; fr.append(sweep(crv([s0,s0+[rg.normal(0,.002),rg.normal(0,.002),-.012],s0+[rg.normal(0,.004),rg.normal(0,.003),-.030]],7),circ(.0022,6),np.array([.8,1.1,1.2,1,1,1.1,.8]))) 
        o3=add(ch,'fringe'+tn,merge(fr),sc,'rigid:scarf%s4'%tn); chain_weights(o2,bn,'chest')
    # goggles
    toh=ch['toh']
    if hat: elfhat(ch,hat)
    pl=nrm(np.array([0,.30,1.])); hc_=toh((0,-.005,1.733)); gd=[nrm(np.array([.36*q,-1,.10])) for q in(1,-1)]; Gp,Gn=cast(ch['bv'],[hc_+g_*.5 for g_ in gd],[-g_ for g_ in gd],.014 if not hat else .034); gn=[nrm(np.array([.30*q,-1,.42])) for q in(1,-1)]; Gp[:,0]=np.array([.0385,-.0385]); a=np.linspace(.55,2*np.pi-.55,64); ds=np.c_[np.sin(a),-np.cos(a),np.zeros(64)]; ds=ds-pl*(ds@pl)[:,None]; Hs,Ns=cast(ch['bv'],hc_+ds*.5,-ds,.016); (goggles if not hat else (lambda *q,**k:None))(ch,list(Gp),gn,.036,(np.vstack([Gp[0]+[.032,.006,0],Hs[3:-3],Gp[1]+[-.032,.006,0]]),(0,0,1)))
    # hair
    em=np.zeros(len(v0)); em[ch['F']['s'][29]]=1; er_=ch['F']['ear']; farear=np.minimum(np.linalg.norm(v0-er_*[.9,1,1],axis=1),np.linalg.norm(v0-er_*[-.9,1,1],axis=1)); sm=(HL(v0)>.5)&(em<.5)&(farear>.030); crown=toh((.012,.045,1.80)); hb=[('hairF',(0.,-.13,1.84)),('hairL',(.10,-.02,1.81)),('hairR',(-.10,-.02,1.81)),('hairB',(0,.11,1.74))]; hm=hair_mat('LCD_hair_'+name,*pal['hair']); ez=toh(er_)[2]; ex_=abs(toh(er_)[0])
    def df(p,n,rg):
        fl=p-crown; fl=nrm(fl-n*(fl@n)+1e-4); y=p[1]-ch['N']['head'][0][1]; fr_=C.smoothstep(-.045,-.10,y); sd=C.smoothstep(.06,.09,abs(p[0]))*(1-fr_); g=np.array([0,0,-1.]); j=rg.normal(0,.075,3); sw=np.array([.75,-.10,.60])*fr_+np.array([0,.75,-.05])*sd; lo=C.smoothstep(.0,-.05,p[2]-ez)
        return [n*(.55-.25*lo)+fl*.6+sw+j,fl*.9+n*.22+sw+j,fl*.9+g*(.40-.35*fr_)+n*.06+sw+j*1.4,fl*.6+g*(.35-.30*fr_)+n*(.30+.2*rg.random())+sw*.7+j*2]
    fz=toh((0,0,1.752))[2]; fy=N['head'][0][1]-.055; sm&=~((ch['v'][:,1]<fy)&(ch['v'][:,2]<fz)); p1,n1=sample(ch,sm,170,rg); hair(ch,hm,p1,n1,df,rg,(.070,.100),(.022,.034),.0065,.25,.005,'hair1',hb); top=sm&(v0[:,2]>1.715); p2,n2=sample(ch,top,74,rg,.004); hair(ch,hm,p2,n2,df,rg,(.095,.140),(.018,.030),.0065,.45,.016,'hair2',hb)
    if beardy:
        from chars import adults as AA; AA.beard(ch,hm,lambda v,s:((v[:,2]<1.530)&(v[:,2]>1.470)&(v[:,1]<-.02))|((np.abs(v[:,0])>.060)&(v[:,2]<1.60)&(v[:,2]>1.50)&(v[:,1]<-.02)&(v[:,1]>-.09)),130,(.050,.085),(.018,.028),(0,-.35,-1.)); AA.tache(ch,hm,ln=.050,droop=.6,curl=.1,n=14,z=1.556,th=.010,wd=.015)
    if apron:
        am=M.paint('LCD_apron_'+name,*apron,stroke=16,kind='weave',rough=.9,sheen=.2,space='rest',patch='#4a3428',patch_amt=.3); xx=np.linspace(-1,1,15); zz_=np.linspace(0,1,18); X,Zz=np.meshgrid(xx,zz_,indexing='ij'); wd_=np.interp(Zz,[0,.52,.62,1],[.125,.120,.066,.058]); Pq=np.c_[(X*wd_).ravel(),np.full(X.size,-.6),(hem+.05+Zz*(zs-hem-.075)).ravel()]; Hq,Nq=cast(b,Pq,(0,1,0),.012); A_=Hq+Nq*.004; n_=len(Hq); bd=np.r_[np.arange(15)*18,14*18+np.arange(1,18),(np.arange(14)*18+17)[::-1],np.arange(1,17)[::-1]]; add(ch,'apron',(np.vstack([Hq,A_]),[tuple(q) for q in grid_faces(15,18)[:,::-1]]+[tuple(q+n_) for q in grid_faces(15,18)]+[(bd[i],bd[(i+1)%len(bd)],bd[(i+1)%len(bd)]+n_,bd[i]+n_) for i in range(len(bd))],None),am,**skb)
    # face
    brows(ch,hm,[(.014,-.146,1.672),(.030,-.140,1.684),(.052,-.122,1.682),(.070,-.095,1.666)],.0105,.0085,15,R(5)); mats,co=eye_mats(name,*pal['iris']); lashes(ch,M.paint('LCD_lash','#1a0f12',rough=.5,var=.2,bump=.05,edge=0,space='rest'),out=.0075); teeth(ch,(0,-.139,1.541),.90)
    # satchel
    A=N['uparm.L'][0]*[.62,1,1]+[0,0,.035]; Bp=np.array([-.135,.004,zh+.005]); cc=(A+Bp)/2; d1=nrm(A-Bp); d2=np.array([0,1.,0]); d2=nrm(d2-d1*(d2@d1)); a=np.linspace(0,2*np.pi,90,endpoint=False); ds=np.cos(a)[:,None]*d1+np.sin(a)[:,None]*d2; Hs,Ns=cast(b,cc+ds*.6,-ds,.0045); Hs=C.smooth_field(Hs,np.c_[np.arange(90),(np.arange(90)+1)%90],3); add(ch,'strap',sweep(Hs,flat(.026,.0052,14,.4),up=np.cross(d1,d2),closed=True) if 0 else strapsweep(Hs,Ns,.026,.0052),m['leather'],bones=('hips','spine','chest','neck','clav'),smooth=2)
    satchel(ch,Bp+np.array([-.028,.012,-.052]),(-1,.10,.05),m,br,trim)
    ex=chains+[('satchel',Bp+[0,.01,.03],Bp+[-.02,.012,-.09],'hips',(-1,0,0))]+[('skirt%d'%q,(np.sin(q*np.pi/4)*.06+N['hips'][0][0],N['hips'][0][1]-np.cos(q*np.pi/4)*.05,zh+.03),(np.sin(q*np.pi/4)*.105,N['hips'][0][1]-np.cos(q*np.pi/4)*.095,hem),'hips',(np.sin(q*np.pi/4),-np.cos(q*np.pi/4),.2)) for q in range(8)]+[(n,toh(np.array(p)*[.55,.55,1]+[0,0,-.055]),toh(p),'head',(0,-1,.2)) for n,p in hb]
    er=ch['F']['ear']; ex+=[('ear.'+S,toh(er*[sg*.90,1,1]),toh(er*[sg*.9,1,1]+np.array([.085*sg,.045,.055])),'head',(0,-1,0)) for S,sg in(('L',1),('R',-1))]
    Z.build(ch,ex); earweights(ch); Z.eyes(ch,Y.base('male'),mats,co); Z.attach(ch); return ch
def strapsweep(H,N,w,h):
    n=len(H); t=nrm(np.roll(H,-1,0)-np.roll(H,1,0)); V=[]; pr=flat(w,h,14,.4)
    for i in range(n): b=np.cross(t[i],N[i]); V.append(H[i]+pr[:,:1]*N[i]+pr[:,1:]*b)
    return np.vstack(V),[tuple(x) for x in grid_faces(n,14,True,True)],None
def chain_weights(o,bn,parent):
    v=C.co(o.data); o.vertex_groups.clear(); P=np.array([bn[0][1]]+[b[2] for b in bn]); s=np.zeros(len(v)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; best=np.full(len(v),1e9)
    for i in range(len(bn)): d=P[i+1]-P[i]; u=np.clip((v-P[i])@d/(d@d),0,1); q=np.linalg.norm(v-(P[i]+u[:,None]*d),axis=1); k=q<best; s[k]=(L[i]+u*np.linalg.norm(d))[k]; best=np.minimum(best,q)
    c=np.r_[-L[1]*.5,(L[1:]+L[:-1])/2]; names=[parent]+[b[0] for b in bn]; W=np.zeros((len(v),len(names)))
    for i in range(len(names)): W[:,i]=np.interp(s,c,np.eye(len(names))[i])
    for i,n in enumerate(names): g=o.vertex_groups.new(name=n); [g.add([int(x)],float(W[x,i]),'REPLACE') for x in np.where(W[:,i]>.01)[0]]
def earweights(ch):
    o=ch['skin']; v=C.co(o.data); 
    for S,sg in(('L',1),('R',-1)):
        r=ch['toh'](ch['F']['ear']*[sg*.90,1,1]); d=np.maximum((v[:,0]-r[0])*sg,0); w=C.smoothstep(.006,.05,d)*(v[:,2]>ch['N']['head'][0][2])*(np.linalg.norm(v-r,axis=1)<.2); g=o.vertex_groups.new(name='ear.'+S); hd=o.vertex_groups['head']
        for i in np.where(w>.01)[0]: g.add([int(i)],float(w[i]),'REPLACE'); hd.add([int(i)],float(1-w[i]),'REPLACE')
def satchel(ch,c,out,m,br,paper):
    out=nrm(out); up=np.array([0,0,1.]); rt=np.cross(up,out); up=np.cross(out,rt); B=np.c_[rt,out,up]; w,d,hh=.128,.046,.104; P=[]; a=np.linspace(0,2*np.pi,40,endpoint=False); s=lambda x,p: np.sign(x)*np.abs(x)**p; rows=[]
    for z,k in((0,.80),(.02,.95),(.12,1.02),(.5,1.06),(.85,1.),(1.,.94)): rows.append(np.c_[s(np.sin(a),.42)*w/2*k,-s(np.cos(a),.55)*d/2*k*(1.15 if z<.6 else 1.),np.full(40,(z-.5)*hh)])
    V=np.vstack(rows)@B.T+c; F=[tuple(x) for x in grid_faces(6,40,False,True)]+[tuple(range(40))[::-1],tuple(200+j for j in range(40))]; add(ch,'bag',(V,F,None),m['leather'],'rigid:satchel',shade=60)
    L_=crv([(0,-.022,.050),(0,.0,.060),(0,.024,.054),(0,.0315,.020),(0,.0315,-.022)],26); pf=flat(w*1.05,.006,20,.4); V=[]
    t,n,b_=frames(L_,(0,0,1))
    for i in range(26): sc=1-.10*C.smoothstep(18,25,i); V.append(np.c_[pf[:,1]*sc,L_[i,1]+pf[:,0]*n[i,1],L_[i,2]+pf[:,0]*n[i,2]])
    add(ch,'bagflap',(np.vstack(V)@B.T+c,[tuple(x) for x in grid_faces(26,20,False,True)]+[tuple(range(20))[::-1],tuple(500+j for j in range(20))],None),M.P('leather',suffix='flap',base='#7d4a28'),'rigid:satchel',shade=60)
    for x in(-.034,.034): st=crv([(x,.0350,.030),(x,.0365,-.010),(x,.036,-.036)],12); add(ch,'bs%d'%(x>0),( (sweep(st,flat(.012,.004,12,.4),up=(0,1,0))[0])@B.T+c,sweep(st,flat(.012,.004,12,.4),up=(0,1,0))[1],None),m['leather2'],'rigid:satchel'); q=np.array([(-.009,.0395,-.016),(.009,.0395,-.016),(.009,.0395,-.032),(-.009,.0395,-.032)])+[x,0,0]; bk=[sweep(np.array([q[i],(q[i]+q[(i+1)%4])/2,q[(i+1)%4]]),circ(.0017,6),up=(0,1,0)) for i in range(4)]; V,F,_=merge(bk); add(ch,'bk%d'%(x>0),(V@B.T+c,F,None),br,'rigid:satchel')
    for i,(x,z,r) in enumerate(((-.030,.062,.10),(.008,.068,-.06),(.036,.060,.16))): V=np.array([(sx*.026,sy*.0012,sz*.020) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)],float); V=V@np.array([[math.cos(r),0,math.sin(r)],[0,1,0],[-math.sin(r),0,math.cos(r)]])+[x,-.006+.005*i,z]; add(ch,'letter%d'%i,(V@B.T+c,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],None),M.paint('LCD_letter%d'%i,('#efe0bd','#d8c79f','#e9d2b4')[i],'#8d7458','#fff8df',stroke=40,kind='paper',rough=.8,space='rest'),'rigid:satchel')

def elfhat(ch,hat):
    """Tall felt elf hat with a knitted roll, soft dents, a flopping tip and a brass bell."""
    col,flop,ht=hat; toh=ch['toh']; n=48; a=np.linspace(0,2*np.pi,n,endpoint=False); m=M.paint('LCD_hat_'+ch['name'],*col,stroke=17,var=.6,kind='felt',rough=.92,sheen=.45,space='rest'); ax=crv([(0,-.012,1.700),(0,-.004,1.775),(flop*.3,.018,1.775+ht*.45),(flop*.75,.050,1.775+ht*.85),(flop*1.25,.085,1.775+ht*.90)],20); u=np.linspace(0,1,20); r=np.interp(u,[0,.22,.5,.8,1],[1.,.90,.55,.22,.05]); t,nn,bb=frames(ax,(0,-1,0)); V=[]
    for i in range(20): w=1+.05*np.sin(3*a+i*.6)*np.sin(np.pi*u[i])+.02*np.sin(5*a+i*1.7); V.append(ax[i]+np.outer(np.cos(a)*.142*r[i]*w,nn[i])+np.outer(np.sin(a)*.128*r[i]*w,bb[i]))
    add(ch,'hat',(toh(np.vstack(V)),[tuple(x) for x in grid_faces(20,n,False,True)],None),m,'rigid:head',shade=180); p=np.array([[np.sin(q)*.127,-.012-np.cos(q)*.140,1.704+.004*np.sin(3*q)] for q in a]); V,F,uv=sweep(p,flat(.024,.044,14,.85),up=(0,0,1),closed=True); add(ch,'hatroll',(toh(V),F,np.c_[uv[:,1]*16,uv[:,0]/.0062]),bpy.data.materials['LCD_knit_'+ch['name']],'rigid:head',uv=True,shade=180); c=toh(ax[-1:]+[0,0,-.012])[0]; add(ch,'hatbell',ball(c,.014,14,9),M.P('brass',space='rest',suffix='r'),'rigid:head')
ELVES=dict(ELF_A=dict(pal=dict(coat=('#7a2f2a','#260d18','#c96a4c'),hair=('#d8d2c6','#77717c','#ffffff'),knit=('#5f8a5a','#22352c','#a5cc8c'),scarf=('#c98f2f','#5a3218','#ffd980'),skin=('#dd9c78','#94483f','#ffd6b0'),iris=('#5b86a8','#2f4f73')),hat=(('#7a2f2a','#260d18','#c96a4c'),.05,.17),beardy=True,face=[('scale',(0,-.165,1.585),(.034,.05,.030),(1.7,1.5,1.5),0)],apron=('#b89a6a','#5b4436','#e6cc98')),
 ELF_B=dict(pal=dict(coat=('#2f5f78','#0e1f30','#76aabf'),hair=('#e0b458','#7a4c26','#fff0a8'),knit=('#c2493a','#451622','#f08a68'),scarf=('#e2d4b0','#80695a','#fff7dc'),skin=('#f0bc98','#a85c54','#ffe6c8'),iris=('#5aa0b8','#274f6e')),hat=(('#2f5f78','#0e1f30','#76aabf'),-.06,.15),face=[('move',(.064,-.086,1.560),(.030,.05,.028),(.008,-.008,-.002),1)],apron=('#d9ccb0','#7d6c62','#fffbe6')),
 ELF_C=dict(pal=dict(coat=('#a8742a','#3f2318','#e8b860'),hair=('#2a1d1c','#0d0910','#6d5046'),knit=('#3f7f7a','#12303a','#8fd2bd'),scarf=('#35593c','#10231f','#7fae6a'),skin=('#8d5a3c','#3f2124','#d59f70'),iris=('#6a4426','#2a170f')),hat=(('#a8742a','#3f2318','#e8b860'),.07,.12),face=[('scale',(0,-.165,1.585),(.030,.05,.028),(1.25,1.0,1.2),0)],apron=('#6d4a34','#2a1a1c','#a87c58')),
 ELF_D=dict(pal=dict(coat=('#5d3f6b','#1f1430','#a37fb5'),hair=('#7c3a1e','#2c1016','#d98548'),knit=('#d8a63c','#6b3a1c','#ffe08c'),scarf=('#2e6f78','#0e2532','#86d0cc'),skin=('#c98a62','#7a3b36','#ffd0a0'),iris=('#7a8f3a','#39461c')),hat=(('#5d3f6b','#1f1430','#a37fb5'),-.05,.19),beardy=False,face=[('scale',(0,-.165,1.585),(.026,.05,.034),(1.0,1.5,1.2),0),('scale',(0,-.12,1.50),(.08,.08,.036),(1.18,1.05,1.05),0)],apron=('#8c8f86','#3c4048','#c8ccba')))
def elf(n): import chars.parts as Q; Q.LOD[0]=True; ch=build(n,**ELVES[n]); Q.LOD[0]=False; return ch
