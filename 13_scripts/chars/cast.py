"""The cast. common() makes the living body; each character function dresses it."""
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from lcd import core as C, mat as M
from chars import body as Y, parts as Q, rig as Z
from chars.parts import *
def sculpt(sex,ops,elf=None):
    """Returns f(points) for the base head. ops: ('move',c,r,d,mirror) ('scale',c,r,s,mirror) in base space."""
    F=Y.face(sex); d=Y.base(sex); s=F['s']; n=len(d['v']); em=np.zeros(n); em[s[29]]=1; em=C.smooth_field(em,F['edges'],2)
    def f(v,idx=True):
        v=v.copy()
        for o in ops:
            for g in((1,-1) if o[4] else (1,)):
                c=np.array(o[1])*[g,1,1]; w=Y.G(v,c,o[2])[:,None]
                v=v+w*np.array(o[3])*[g,1,1] if o[0]=='move' else v+w*(v-c)*(np.array(o[3])-1)
        if elf and idx and len(v)==n:
            L,out,back,up,wide=elf
            for g in(1,-1):
                r=F['ear']*[g*.86,1,1]; q=v-r; D=nrm(np.array([out*g,back,up])); m=em*(v[:,0]*g>0); t=C.smoothstep(-.035,.05,q[:,2]*.75+(q[:,0]*g)*.35+q[:,1]*.1)*m; ax=q@D; pr=q-ax[:,None]*D; v=v+(D*(L*t**1.9)[:,None])-pr*((.62*t**1.6)[:,None])+pr*((wide*m*(1-t))[:,None])
        return v
    return f,F
def common(name,sex,scale,hs,ops,elf,skin,tint,eye,iris,keep=('head','neck','hand','index','middle','ring','pinky','thumb'),eyescale=1.,eyemove=(0,0,0),level=1,frk=0.):
    c=C.coll(name); d=Y.base(sex); K,F,L=Y.shapes(sex); f,_=sculpt(sex,ops,elf); g,N,wn,W,(Ah,Th)=Y.remap(sex,scale,hs); v0=f(d['v']); v=g(v0,W); KK={k:g(f(d['v']+q),W)-v for k,q in K.items()}
    ch=dict(name=name,sex=sex,coll=c,N=N,wn=wn,W=W,v=v,K=KK,objs=[],h=v[:,2].max(),mk=Y.tomesh,base=v0,F=F,L=L,Ah=Ah,Th=Th); ch['crotch']=N['thigh.L'][0][2]-.02*ch['h']; ch['eye'],ch['eyev']={},{}; ch['eyer']=F['eyeR']*hs*eyescale
    for S,sg in(('L',1),('R',-1)): ce=F['eyes'][S]; e2=ce+np.array(eyemove)*[sg,1,1]; ev=(d['eye'+S]-ce)*eyescale+e2; ch['eyev'][S]=ev@Ah.T+Th; ch['eye'][S]=Ah@e2+Th
    ch['toh']=lambda p: np.asarray(p,float)@Ah.T+Th
    # skin mesh: only what is visible
    fi=np.repeat(np.arange(len(d['lt'])),d['lt']); kw=W[:,[i for i,b in enumerate(wn) if any(b.startswith(q) for q in keep)]].sum(1); fk=np.bincount(fi,kw[d['li']],len(d['lt']))/d['lt']>.35; lk=fk[fi]; used=np.zeros(len(v),bool); used[d['li'][lk]]=1; mp=np.cumsum(used)-1; o=Y.tomesh(name+'_skin',v[used],d['lt'][fk],mp[d['li'][lk]],d['uv'][lk],c); o.data.materials.append(skin); C.bake_ec(o,1.2)
    t=tint(ch,d['v']); C.attr(o.data,'tint',np.c_[t[used],np.ones(used.sum())],'FLOAT_COLOR'); C.attr(o.data,'frk',(frk*(Y.G(d['v'],[.045,-.12,1.585],[.034,.05,.022])+Y.G(d['v'],[-.045,-.12,1.585],[.034,.05,.022])+.8*Y.G(d['v'],[0,-.16,1.60],[.02,.04,.018])))[used] if frk else np.zeros(used.sum())); add_keys(o,ch,{k:q[used] for k,q in KK.items()})
    for i,b in enumerate(wn):
        w=W[used,i]; q=np.where(w>.003)[0]
        if len(q): vg=o.vertex_groups.new(name=b); [vg.add([int(x)],float(w[x]),'REPLACE') for x in q]
    ch['objs'].append((o,True)); s=o.modifiers.new('s','SUBSURF'); s.levels=0; s.render_levels=level; ch['skin']=o; ch['bv']=BVHTree.FromPolygons([Vector(x) for x in v],[tuple(p) for p in np.split(d['li'],np.cumsum(d['lt'])[:-1])]); return ch
def piece(ch,name,mask,off,thick,mat,wr=0.,seed=0,sub=1,knit=None):
    """Garment cut from the body surface (trousers, mitts): pushed out, wrinkled, given thickness."""
    d=Y.base(ch['sex']); fi=np.repeat(np.arange(len(d['lt'])),d['lt']); fk=np.bincount(fi,mask[d['li']],len(d['lt']))/d['lt']>.5; lk=fk[fi]; used=np.zeros(len(ch['v']),bool); used[d['li'][lk]]=1; mp=np.cumsum(used)-1; o=Y.tomesh(ch['name']+'_'+name,ch['v'][used],d['lt'][fk],mp[d['li'][lk]],d['uv'][lk],ch['coll']); o.data.materials.append(mat); W=ch['W'][used]
    for i,b in enumerate(ch['wn']):
        q=np.where(W[:,i]>.003)[0]
        if len(q): vg=o.vertex_groups.new(name=b); [vg.add([int(x)],float(W[x,i]),'REPLACE') for x in q]
    me=o.data; v=C.co(me); v=C.smooth_field(v,C.edges(me),2); C.set_co(me,v); v=v+C.normals(me)*off; C.set_co(me,v)
    if sub: m=o.modifiers.new('a','SUBSURF'); m.levels=m.render_levels=sub; C.apply_mods(o)
    if wr: relief(o,wr,14/ch['h']*1.05,seed,(1,1,2.6),4); relief(o,wr*.45,40/ch['h'],seed+3,(1,1,1.8),3)
    if knit:
        v=C.co(o.data); c=v.mean(0); q=np.linalg.svd(v-c,full_matrices=False)[2]; a=np.arctan2((v-c)@q[1],(v-c)@q[2]); s=(v-c)@q[0]; idx=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',idx); r=np.hypot((v-c)@q[1],(v-c)@q[2]).mean(); uv=np.c_[a[idx]*r/knit,s[idx]/knit]; o.data.uv_layers[0].data.foreach_set('uv',uv.ravel())
    m=o.modifiers.new('t','SOLIDIFY'); m.thickness=thick; m.offset=1.; m.use_rim=True; C.apply_mods(o); C.finish(o,smooth=180); ch['objs'].append((o,False)); return o
def eye_mats(name,iris,iris2,ring='#0c1416'):
    k='LCD_iris_'+name
    if k in bpy.data.materials: ir=bpy.data.materials[k]
    else:
        ir=bpy.data.materials.new(k); ir.use_nodes=True; nt=ir.node_tree; nt.nodes.clear(); t=M.T(nt); p=t.n('ShaderNodeSeparateXYZ',{0:t.attr('rest',True)}); r=t.m('SQRT',t.m('ADD',t.m('MULTIPLY',p.outputs[0],p.outputs[0]),t.m('MULTIPLY',p.outputs[2],p.outputs[2]))); a=t.m('ARCTAN2',p.outputs[0],p.outputs[2]); q=t.n('ShaderNodeCombineXYZ',{0:t.m('MULTIPLY',t.m('SINE',a),3.),1:t.m('MULTIPLY',t.m('COSINE',a),3.),2:t.m('MULTIPLY',r,1.2)}).outputs[0]; n=t.noise(q,4.2,4,.7,.6); c=t.mix(t.rng(n,.36,.64),M.rgb(iris),M.rgb(iris2)); c=t.mix(t.rng(r,.30,.17,0,.75),c,M.rgb(iris2)); c=t.mix(t.rng(r,.375,.45),c,M.rgb(ring)); c=t.mix(t.rng(p.outputs[2],.05,.42,0,.55),c,M.rgb(ring))
        b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.35}); t.set(b,'Emission Color',c); t.set(b,'Emission Strength',.10); o=t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0],o.inputs[0])
    w=bpy.data.materials.get('LCD_sclera')
    if not w:
        w=bpy.data.materials.new('LCD_sclera'); w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); t=M.T(nt); p=t.n('ShaderNodeSeparateXYZ',{0:t.attr('rest',True)}); c=t.mix(t.rng(p.outputs[2],.12,.75,0,.8),M.rgb('#efe6d8'),M.rgb('#8a7f92')); c=t.mix(t.rng(t.m('ABSOLUTE',p.outputs[0]),.70,1.0,0,.35),c,M.rgb('#b89a98')); b=t.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.3,'Subsurface Weight':.2,'Subsurface Scale':.004}); o=t.n('ShaderNodeOutputMaterial'); t.L.new(b.outputs[0],o.inputs[0])
    pu=M.paint('LCD_pupil','#030306',rough=.3,bump=0,var=0,edge=0,cav=0); co=bpy.data.materials.get('LCD_cornea')
    if not co:
        co=bpy.data.materials.new('LCD_cornea'); co.use_nodes=True; nt=co.node_tree; nt.nodes.clear(); t=M.T(nt); fr=t.n('ShaderNodeFresnel',{'IOR':1.42}).outputs[0]; a=t.n('ShaderNodeBsdfTransparent'); g=t.n('ShaderNodeBsdfGlossy',{'Roughness':.035}); x=t.n('ShaderNodeMixShader',{0:t.m('MULTIPLY',fr,1.25,clamp=True),1:a.outputs[0],2:g.outputs[0]}); lp=t.n('ShaderNodeLightPath'); y=t.n('ShaderNodeMixShader',{0:lp.outputs[1],1:x.outputs[0],2:a.outputs[0]}); o=t.n('ShaderNodeOutputMaterial'); t.L.new(y.outputs[0],o.inputs[0])
    return [w,ir,pu],co
def skin_mat(name,base,shade,light,freckle='#8a4326'):
    m=M.paint(name,base,shade,light,stroke=36,var=.16,rough=.46,kind='skin',sss=.22,space='rest',bump=.12,edge=.12,cav=.55,hue=.012,tint_attr='tint',spec=.4); t=M.T(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); old=b.inputs['Base Color'].links[0].from_socket; p=t.attr('rest',True); v=t.n('ShaderNodeTexVoronoi',{'Vector':t.v('ADD',p,t.scale(t.noise(p,90,2,col=True),.004)),'Scale':150.}); rn=t.n('ShaderNodeSeparateColor',{0:v.outputs[1]}).outputs[0]; dot=t.m('MULTIPLY',t.rng(v.outputs[0],.30,.12),t.rng(rn,.42,.55)); t.set(b,'Base Color',t.mix(t.m('MULTIPLY',t.m('MULTIPLY',dot,t.attr('frk')),.75,clamp=True),old,M.rgb(freckle))); return m
def tints(hair=None,rosy=1.,lips=(.80,.46,.44),shadow=0.,scalp=None):
    """Painted colour zones of a face: warm cheeks, nose and ears, lips, cooler lids and jaw, hair colour on the scalp."""
    def f(ch,v):
        F=ch['F']; s=F['s']; n=len(v); t=np.ones((n,3)); mix=lambda w,c: t.__setitem__(slice(None),t*(1-np.clip(w,0,1)[:,None])+t*np.array(c)*np.clip(w,0,1)[:,None]); g=lambda c,r: Y.G(v,np.array(c),r)+Y.G(v,np.array(c)*[-1,1,1],r); e=F['eyes']['L']
        mix(.85*rosy*g([.060,-.10,F['corner'][2]+.038],[.024,.05,.020]),(1.06,.66,.58)); mix(.8*rosy*Y.G(v,F['nose']+[0,.01,-.004],[.020,.03,.017]),(1.05,.62,.55)); em=np.zeros(n); em[s[29]]=1; mix(C.smooth_field(em,F['edges'],2)*C.smoothstep(.09,.135,np.abs(v[:,0]))*.8*rosy,(1.04,.60,.52)); mix(.4*rosy*Y.G(v,F['chin']+[0,0,.012],.018),(1.02,.76,.70)); mix(.55*g(e+[0,-.03,.0],[.036,.05,.024]),(.90,.74,.74))
        up=np.zeros(n); lo=np.zeros(n); up[s[47]]=1; lo[s[48]]=1; lp=C.smooth_field(up+lo,F['edges'],1); mix(lp*C.smoothstep(F['lipy']+.03,F['lipy']+.006,v[:,1]+.0)*.9,lips); mix(((up+lo)>0)*C.smoothstep(F['lipy']+.012,F['lipy']+.035,v[:,1]),(.45,.12,.14)); mix(np.isin(np.arange(n),s[49])*1.,(.35,.08,.10))
        if shadow: j=np.zeros(n); j[s[46]]=1; mix(C.smooth_field(j,F['edges'],4)*shadow*C.smoothstep(.02,-.03,v[:,1]),(.62,.60,.66))
        if scalp is not None: w=scalp(v)*(1-C.smooth_field(em,F['edges'],1)); t[:]=t*(1-w[:,None])+np.array(hair)*w[:,None]
        return t
    return f
def lashes(ch,mat,r=.0032,out=.007,n=2):
    """Dark upper lid line that tapers to a flick at the outer corner. Gives the eyes their graphic read."""
    ps=[]; keys={k:[] for k in ch['K']}
    for S,sg in(('L',1),('R',-1)):
        q=ch['L'][S]; ix=q['uidx']; ix=ix if S=='L' else ix[::-1]; p=ch['v'][ix]; m=len(ix); u=np.linspace(0,1,m); c=ch['eye'][S]; o_=nrm(p-c); W=(.62+.38*u)*np.sin(np.pi*np.clip(u*.92+.06,0,1))**.35; hs=ch['eyer']/.0385
        rows=[]; 
        for a,(dn,dz) in enumerate(((.0010,-.0020),(.0046,-.0014),(1.,.18),(.0056,.0026))):
            rows.append(p+o_*((out*W*dn if a==2 else dn)*hs)[:,None]*1. +np.array([0,0,1])*((dz*out*W*2.2 if a==2 else dz)*hs)[...,None]+(np.array([sg*.25,0,0])*(out*W*u**3*(1.6 if a==2 else 0)*hs)[:,None]) if a==2 else p+o_*dn*hs+np.array([0,0,dz*hs]))
        V=np.stack(rows,1).reshape(-1,3); F=[tuple(x) for x in grid_faces(m,4,False,True)]; ps.append((V,F,None)); [keys[k].append(np.repeat(d[ix],4,0)) for k,d in ch['K'].items()]
    V,F,_=merge(ps); o=C.mesh(ch['name']+'_lashes',V,F,ch['coll'],mat,smooth=180); add_keys(o,ch,{k:np.vstack(x) for k,x in keys.items()}); g=o.vertex_groups.new(name='head'); g.add(list(range(len(V))),1.,'REPLACE'); ch['objs'].append((o,True)); return o
def brows(ch,mat,pts,w=.013,th=.009,n=9,rg=None,rise=.004):
    """Brows from a handful of overlapping locks along a painted arc (base space, left side)."""
    rg=rg or R(3); ps=[]; b=ch['bv']
    for g in(1,-1):
        q=ch['toh'](crv(np.array(pts)*[g,1,1],n+3)); P_,N_=near(b,q,.001)
        for i in range(n): d=nrm(P_[i+3]-P_[i]+np.array([0,0,.0015])*rg.normal(0,1)); u=i/(n-1); ps.append(clump(P_[i],N_[i],[d+np.array([0,0,.25*(1-u)]),d,d-np.array([0,0,.12*u])],np.linalg.norm(P_[i+3]-P_[i])*rg.uniform(1.,1.35),w*(1-.45*u)*rg.uniform(.85,1.15),th*(1-.3*u),rg,n=8,k=6,lift=rise))
    o=part(ch['name']+'_brows',merge(ps),mat,ch['coll'],smooth=180,uv=True); follow(o,ch); g=o.vertex_groups.new(name='head'); g.add(list(range(len(o.data.vertices))),1.,'REPLACE'); ch['objs'].append((o,True)); return o
def teeth(ch,at=(0,-.137,1.540),s=.95):
    d=Y.base(ch['sex']); v=d['jaw_v'].copy(); y_=v[:,1]; v=v*[1,-1,1]*[-1,1,1] if np.abs(v[y_<y_.min()+.006][:,0]).mean()>np.abs(v[y_>y_.max()-.006][:,0]).mean() else v; v[:,0]*=s; v[:,1]=(v[:,1]-v[:,1].min())*s*.9+at[1]; v[:,2]=(v[:,2]-.0315)*s*.92+at[2]; F=ch['F']; o=Y.tomesh(ch['name']+'_teeth',v,d['jaw_lt'],d['jaw_li'],None,ch['coll']); bm=bmesh.new(); bm.from_mesh(o.data); low=np.zeros(len(v)); big=np.zeros(len(v)); seen=np.zeros(len(v),bool); bm.verts.ensure_lookup_table()
    for x in range(len(v)):
        if seen[x]: continue
        st=[x]; seen[x]=1; cp=[]
        while st:
            q=st.pop(); cp.append(q)
            for e in bm.verts[q].link_edges:
                z=e.other_vert(bm.verts[q]).index
                if not seen[z]: seen[z]=1; st.append(z)
        low[cp]=v[cp,2].mean()<at[2]; big[cp]=np.ptp(v[cp,0])>.045*s
    bm.free(); up_=(low<.5)&(big<.5); lo_=(low>.5)&(big<.5); mi=np.abs(v[:,0])<.010*s; zu=v[up_&mi,2].min(); zl=v[lo_&mi,2].max(); v[up_,2]=np.maximum(v[up_,2],zu-.0004); v[lo_,2]=np.minimum(v[lo_,2],zl+.0004); v[:,2]-=.0016; h=F['hinge']; a=math.radians(20); q=v-h; dl=(np.c_[q[:,0],q[:,1]*math.cos(a)-q[:,2]*math.sin(a),q[:,2]*math.cos(a)+q[:,1]*math.sin(a)]-q)*low[:,None]; v2=ch['toh'](v); C.set_co(o.data,v2); o.data.materials.append(M.paint('LCD_teeth','#efe4cf','#a58a78','#fff8e6',stroke=60,var=.15,rough=.22,bump=.05,edge=.1,coat=.4,space='rest')); o.data.materials.append(M.paint('LCD_gum','#a34a4c','#4c161e','#d98078',stroke=60,var=.2,rough=.3,coat=.4,space='rest')); fi=np.empty(len(o.data.polygons),np.int32); o.data.polygons.foreach_get('loop_start',fi); o.data.polygons.foreach_set('material_index',big[d['jaw_li'][fi]].astype(np.int32)); C.bake_ec(o); add_keys(o,ch,{'jaw':ch['toh'](v+dl)-v2}); g=o.vertex_groups.new(name='head'); g.add(list(range(len(v))),1.,'REPLACE'); ch['objs'].append((o,True)); return o
