"""Real terrain: AWS Terrain Tiles (terrarium PNG, height = R*256+G+B/256-32768) around a point, stitched to a float array in metres."""
import urllib.request,math,io,os,sys,numpy as np,concurrent.futures as cf
from PIL import Image
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..','downloads','dem'))
def grab(name,lat,lon,z,n):
    k=2**z; x=(lon+180)/360*k; y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*k; x0,y0=int(x)-n//2,int(y)-n//2
    def one(q):
        i,j=q; b=urllib.request.urlopen(urllib.request.Request('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'%(z,x0+i,y0+j),headers={'User-Agent':'terrain-fetch/1.0'}),timeout=40).read(); a=np.asarray(Image.open(io.BytesIO(b)).convert('RGB'),float); return i,j,a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768
    H=np.zeros((n*256,n*256),np.float32)
    with cf.ThreadPoolExecutor(8) as ex:
        for i,j,a in ex.map(one,[(i,j) for i in range(n) for j in range(n)]): H[j*256:j*256+256,i*256:i*256+256]=a
    px=40075016.7*math.cos(math.radians(lat))/k/256; np.savez_compressed(os.path.join(R,name+'.npz'),h=H,px=px); print(name,H.shape,'px %.1f m'%px,'min %.0f max %.0f'%(H.min(),H.max()))
    s=(H-H.min())/np.ptp(H); gy,gx=np.gradient(H,px); sh=np.clip(.55-.5*(gx*.7-gy*.7)/np.sqrt(1+gx*gx+gy*gy)*1.6,0,1); Image.fromarray((sh*255).astype(np.uint8)).resize((900,900)).save(os.path.join(R,name+'.png'))
if __name__=='__main__': grab('jungfrau',46.565,7.955,12,6); grab('lauterbrunnen',46.575,7.915,13,4)
