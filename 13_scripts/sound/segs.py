"""segs.py file... : speech segments of a take (start, end, peak dB, median pitch) so every line can be found without listening"""
import sys,subprocess,numpy as np
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def segs(x,gap=.55,th=-42):
    k=480; m=len(x)//k; e=20*np.log10(np.sqrt((x[:m*k].reshape(m,k)**2).mean(1))+1e-9); on=e>max(th,e.max()-38); o=[]; i=0
    while i<m:
        if on[i]:
            j=i; last=i
            while j<m and (j-last)*.01<gap: last=j if on[j] else last; j+=1
            o.append((i*.01,(last+1)*.01)); i=j
        else: i+=1
    return [q for q in o if q[1]-q[0]>.08]
if __name__=='__main__':
    for f in sys.argv[1:]:
        x=load(f); print(f.split('/')[-1],round(len(x)/48000,2),[(round(a,2),round(b,2),round(20*np.log10(abs(x[int(a*48000):int(b*48000)]).max()+1e-9))) for a,b in segs(x)])
