import bpy,sys,math,numpy as np
from lcd import core as C, mat as M, look as L
a=C.args(); eng=a[0]; out=a[1]; s=C.reset(); L.settings(eng,samples=int(a[2]),pct=int(a[3]) if len(a)>3 and a[3].isdigit() else 100)
ob=C.load
with bpy.data.libraries.load(C.path('downloads','human_base_meshes','x','human-base-meshes-bundle-v1.4.1','human_base_meshes_bundle.blend')) as (x,y): y.objects=['GEO-head_stylized','GEO-head_stylized.eye.L','GEO-head_stylized.eye.R']
h=y.objects[0]
for o in y.objects: C.link(o)
bpy.context.view_layer.update(); h.location=(0,0,.62); h.data.materials.clear(); h.data.materials.append(M.paint('skin','#e0a27e',shade='#9c4a44',light='#ffd9b0',stroke=30,rough=.5,kind='skin',sss=.35,space='rest',bump=.25,edge=.25,var=.45)); C.bake_ec(h)
for e in y.objects[1:]: e.data.materials.clear(); e.data.materials.append(M.paint('eye','#f2ede2',rough=.12,var=.1,bump=0,coat=1.)); C.bake_ec(e)
def box(n,sz,loc,m,b=.012,rot=None): x,yy,z=[q/2 for q in sz]; return C.mesh(n,[(i*x,j*yy,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat=m,bevel=b,loc=loc,rot=rot)
for i in range(12): box('pl',(.29,3.4,.05),(-1.7+i*.3,0,-.025+.004*math.sin(i*3)),M.P('wood',suffix='fl',grain_axis='y'),.008)
box('red',(.42,.36,.3),(-.62,.05,.15),M.P('paint_red')); box('gr',(.5,.4,.42),(.75,.3,.21),M.P('paint_green')); box('wall',(5,.1,3),(0,1.4,1.5),M.P('wood_dark',suffix='w')); box('cr',(.3,.3,.2),(-.6,.05,.41),M.P('paint_cream'),rot=(0,0,.4)); box('st',(.36,.36,.42),(0,0,.21),M.P('leather',space='object'))
pr=[(.0,0),(.16,0),(.17,.02),(.1,.05),(.06,.09),(.055,.2),(.12,.26),(.15,.34),(.13,.42),(.05,.46),(.03,.52),(0,.53)]; n=40
v=[(r*math.cos(t*6.2832/n),r*math.sin(t*6.2832/n),z) for r,z in pr for t in range(n)]; f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pr)-1) for j in range(n)]
C.mesh('br',v,f,mat=M.P('brass'),smooth=50,loc=(.42,-.35,0)); C.mesh('co',v,f,mat=M.P('copper'),smooth=50,loc=(-1.05,-.1,0),rot=(0,0,1))
R,r=.13,.05; nu,nv=90,24; v=[((R+r*math.cos(q))*math.cos(p),(R+r*math.cos(q))*math.sin(p),r*.9*math.sin(q)) for p in np.linspace(0,2*np.pi,nu+1) for q in np.linspace(0,2*np.pi,nv+1)]; uv=[(i/nu*70,j/nv*26) for i in range(nu+1) for j in range(nv+1)]; f=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
C.mesh('scarf',v,f,mat=M.paint('knit','#a8201f',shade='#3c0a18',light='#ef6247',stroke=26,kind='knit',rough=.85,sheen=.5,space='rest'),smooth=180,loc=(0,-.0,.62),uv=uv)
g=np.array([(x,y) for x in np.linspace(-1.9,1.9,120) for y in np.linspace(-2.2,-.7,60)]); z=.10*C.fbm(g,1.4,4)+.05-.25*C.smoothstep(-1.2,-.7,g[:,1]); C.mesh('snow',np.c_[g,z],[(i*60+j,(i+1)*60+j,(i+1)*60+j+1,i*60+j+1) for i in range(119) for j in range(59)],mat=M.P('snow'),smooth=180)
C.mesh('bulb',[(.05*math.cos(t*.5236)*math.sin(u),.05*math.sin(t*.5236)*math.sin(u),.05*math.cos(u)) for u in np.linspace(.01,3.13,9) for t in range(12)],[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(8) for j in range(12)],mat=M.glow('gl','#ffa040',30),smooth=180,loc=(.95,-.1,.62))
L.light('POINT','lamp',(.95,-.14,.62),power=28,col='#ffb060',size=.05); L.light('AREA','key',(-2.2,-2.,2.6),(0,0,.7),150,'#ffc27a',.9); L.light('AREA','rim',(1.8,1.1,2.4),(0,0,.8),120,'#6fa0ff',.8); L.light('SPOT','sh',(-1.2,.9,3.),(-.2,-.4,.2),420,'#ffd9a0',.06,angle=26,vol=2.)
L.world('#0a1430','#24365e','#0a0c14',.5); L.fog('air',(6,6,3.4),(0,0,1.7),.05); L.cam(loc=(.35,-3.3,1.15),target=(0,0,.58),lens=48,fstop=2.8)
L.comp(); L.shoot(out)
if a[-1]=='twice': L.shoot(out)
