"""ph_get.py size|get kind:id:res[:fmt] ... : Poly Haven (CC0). Each asset lands in its own folder under downloads/ph, md5 checked."""
import json,urllib.request,sys,os,hashlib,concurrent.futures as cf
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','downloads','ph')); H={'User-Agent':'asset-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90)
def files(spec):
    k,i,r=spec.split(':')[:3]; d=json.load(get('https://api.polyhaven.com/files/'+i)); o=[]
    if k=='hdri': f=d['hdri'][r]['hdr' if 'hdr' in d['hdri'][r] else 'exr']; o=[(f['url'],f['size'],f['md5'],os.path.basename(f['url']))]
    elif k=='model': f=d['blend'][r]['blend']; o=[(f['url'],f['size'],f['md5'],os.path.basename(f['url']))]+[(v['url'],v['size'],v['md5'],n) for n,v in f.get('include',{}).items()]
    else:
        for m,names in (('diff',('Diffuse','diff')),('rough',('Rough','rough')),('nor',('nor_gl',)),('disp',('Displacement','disp'))):
            n=next((x for x in names if x in d),None)
            if n: q=d[n][r]; f=q.get('jpg') or q.get('png'); o.append((f['url'],f['size'],f['md5'],'%s_%s%s'%(i,m,os.path.splitext(f['url'])[1])))
    return i,o
def pull(a):
    i,(u,s,h,n)=a; p=os.path.abspath(os.path.join(R,i,n)); assert p.startswith(R+os.sep); os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.exists(p) and hashlib.md5(open(p,'rb').read()).hexdigest()==h: return s
    b=get(u).read(); assert hashlib.md5(b).hexdigest()==h,n; open(p,'wb').write(b); return s
if __name__=='__main__':
    A=[files(x) for x in sys.argv[2:]]; t=0
    for i,o in A: z=sum(q[1] for q in o); t+=z; print('%-28s %7.1f MB  %d files'%(i,z/1e6,len(o)))
    print('total %.0f MB'%(t/1e6))
    if sys.argv[1]=='get':
        with cf.ThreadPoolExecutor(6) as ex: print('done %.0f MB'%(sum(ex.map(pull,[(i,q) for i,o in A for q in o]))/1e6))
