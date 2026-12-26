"""python cut.py <anim|prev|final> [out.mp4] : cuts all finished frames in order, holds the last picture where frames are missing, adds the mix.
Also: python cut.py sheet <mode> [every_seconds] -> contact sheet; python cut.py strip <mode> <shot> [n] -> n frames of one shot."""
import sys, os, json, subprocess, glob
TAIL=2.5   # the last picture holds and fades to black while the last chord rings out
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')).replace('\\','/'); Q=json.load(open(R+'/10_audio/cues.json')); D=dict(anim='11_preview_renders/animatic',prev='11_preview_renders/preview',final='12_final_renders/frames'); X=dict(anim='.jpg',prev='.png',final='.jpg')
def frames(m):
    o=[]; last=None
    for s in Q['shots']:
        for f in range(1,int(round(s['dur']*24))+1): p='%s/%s/%s/%04d%s'%(R,D[m],s['id'],f,X[m]); ok=os.path.exists(p); old=p.replace('/frames/','/frames_v1/'); last=p if ok else old if m=='final' and os.path.exists(old) else last; o.append((s['id'],f,last,ok))
    first=next((p for _,_,p,_ in o if p),None); return [(a,b,c or first,d) for a,b,c,d in o]
def sheet(m,items,out,cols=6,w=480):
    from PIL import Image,ImageDraw
    I=[]; 
    for a,b,p,ok in items: i=Image.open(p).convert('RGB'); i=i.resize((w,w*9//16),3); d=ImageDraw.Draw(i); d.rectangle((0,0,86,14),fill=(0,0,0)); d.text((3,1),'%s f%d%s'%(a,b,'' if ok else ' !'),fill=(255,220,120)); I.append(i)
    h=w*9//16; S=Image.new('RGB',(cols*w,-(-len(I)//cols)*h)); [S.paste(i,((k%cols)*w,(k//cols)*h)) for k,i in enumerate(I)]; S.save(out,quality=88); print(out,len(I))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='sheet': m=a[1]; e=float(a[2]) if len(a)>2 else 1.; F=frames(m); sheet(m,F[::max(1,int(e*24))],R+'/11_preview_renders/%s_contact.jpg'%m,9,320)
    elif a[0]=='strip': m,s=a[1],a[2]; n=int(a[3]) if len(a)>3 else 8; F=[f for f in frames(m) if f[0]==s]; sheet(m,[F[round(i*(len(F)-1)/(n-1))] for i in range(n)],R+'/11_preview_renders/strips/%s_%s.jpg'%(m,s) if not os.makedirs(R+'/11_preview_renders/strips',exist_ok=True) else '',4,480)
    else:
        m=a[0]; F=frames(m); miss=[(s,f) for s,f,_,ok in F if not ok]; out=a[1] if len(a)>1 else R+dict(anim='/11_preview_renders/animatic.mp4',prev='/11_preview_renders/cinematic_preview.mp4',final='/12_final_renders/THE_LAST_CHRISTMAS_DELIVERY.mp4')[m]; l=R+'/11_preview_renders/_%s.txt'%m
        with open(l,'w') as h: [h.write("file '%s'\nduration %.8f\n"%(p,1/24)) for _,_,p,_ in F]; h.write("file '%s'\n"%F[-1][2])
        q=['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',l,'-i',R+('/10_audio/mix_voice.wav' if os.path.exists(R+'/10_audio/mix_voice.wav') and m=='final' else '/10_audio/mix.wav'),'-r','24','-vf','trim=end_frame=%d,tpad=stop_mode=clone:stop_duration=%.3f,fade=t=out:st=%.3f:d=1.7,unsharp=5:5:0.45:5:5:0,scale='%(len(F),TAIL,len(F)/24+.1)+'trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-profile:v','high','-preset','veryfast' if os.environ.get('FAST') else 'slow' if m=='final' else 'medium','-crf',dict(anim='22',prev='18',final='15')[m],'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-t','%.4f'%(len(F)/24+TAIL),'-movflags','+faststart',out]; subprocess.run(q,check=True); print(out,round(os.path.getsize(out)/2**20,1),'MB frames',len(F),'missing',len(miss),miss[:3])
