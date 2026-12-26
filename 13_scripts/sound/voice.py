"""voice.py : lays the recorded voices over the finished mix. Music and effects step back while somebody speaks. -> 10_audio/mix_voice.wav, stems/voices.wav"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dsp import *
import cues as cu
from segs import load,segs
c=cu.Cues(); n=N(c.total); TK=os.path.join(cu.ROOT,'voiceover','takes')
RM={'hall':({80:1.0,500:1.2,2000:1.,6000:.6},1.4,.014,None),'cab':({80:.22,500:.28,2000:.22,6000:.15},.4,.003,None),'sub':({80:.5,300:.7,1000:.6,3000:.4,8000:.2},.9,.005,None),'open':({80:.6,500:1.0,2000:.7,6000:.3},1.4,.07,None),'room':({80:.3,500:.4,2000:.32,6000:.2},.55,.004,None),'flue':({80:.5,300:.9,1000:.8,3000:.4,8000:.2},1.0,.004,None)}
# take, segment, shot, second in the shot, level dB, pan, room, wet dB, lowpass
LINES=[('story_1',0,'S01',.35,2,0,None,0,None),('story_1',1,'S02',1.75,2,0,None,0,None),('story_1',2,'S02',3.47,3,0,None,0,None),
('pip_2',(.63,1.50),'S04',.44,-1,0,'hall',-16,None),('pip_2',1,'S05',.35,-2,-.1,'hall',-13,None),('pip_2',2,'S06',.12,0,-.15,'hall',-12,None),('pipx_2',(.06,.60),'S06',2.28,0,0,'hall',-14,None),('pipx_2',(4.46,5.12),'S07',.42,2,0,'open',-20,None),
('con_1',0,'S10',.72,-1,-.15,'cab',-10,None),('pip_2',3,'S10',1.90,0,.2,'cab',-10,None),('conx_1',(1.0,1.62),'S10',3.55,-3,-.15,'cab',-10,None),('con_1',1,'S12',.12,1,-.1,'cab',-9,None),('con_1',2,'S12',.86,-3,-.1,'cab',-8,None),('pipx_2',(6.12,6.50),'S12',.58,0,.2,'cab',-10,None),
('con_1',2,'C2',.38,0,-.25,'cab',-8,None),('pip_2',4,'C2',.44,-2,.25,'cab',-8,None),('con_1',3,'C7',.01,2,-.2,'cab',-7,None),('pipx_2',(6.12,6.50),'C7',.92,2,.3,'cab',-8,None),
('sai_1',0,'C9',.10,1,.2,'sub',-10,None),('cap_1',0,'S15',1.45,-1,0,'sub',-8,None),('pip_2',(14.16,14.86),'S18',2.55,-1,0,'sub',-12,None),
('car_1',(.09,1.50),'S20',.32,0,-.1,'open',-18,None),('hor_2',(.16,.88),'S21',.10,0,.15,'open',-18,None),('hor_1',(3.85,4.25),'S21',1.76,0,.1,'open',-20,None),('cou_1',1,'S22',.35,1,.1,'open',-12,None),('pip_2',6,'S24',.98,-1,0,'open',-14,None),('pipx_2',(11.72,12.55),'S25',1.9,3,.1,'open',-14,None),('cou_1',2,'S27',2.05,-3,-.2,'open',-11,None),
('pip_2',(18.94,19.72),'K1',.0,-1,0,'open',-20,None),('pip_2',8,'K2',1.22,-1,0,'flue',-7,None),('oof_1',(.09,.60),'S28',.40,-1,.05,'room',-11,None),('oof_1',(5.28,6.05),'S28',1.02,-4,.05,'room',-11,None),('pip_2',(23.50,24.20),'S30',.88,1,.05,'room',-14,None),('chi_1',0,'K3',.62,-1,0,'room',-14,None),('chi_1',2,'K3',2.78,4,0,'room',-13,3600)]
dry=np.zeros((2,n),np.float32); wet={}; cache={}; log=[]
for tk,i,sh,at,lv,p,rm,w,lpf in LINES:
    if tk not in cache: x=load(os.path.join(TK,tk+'.mp3')).astype(np.float32); cache[tk]=(x,segs(x))
    x,S=cache[tk]
    if isinstance(i,tuple): a,b=i
    elif i>=len(S): print('MISSING',tk,i,S); continue
    else: a,b=S[i]
    y=hp(x[max(0,N(a-.04)):N(b+.12)].copy(),80,2); y=fade(y,.008,.06); e=np.sqrt(np.mean(y[abs(y)>abs(y).max()*.08]**2)+1e-9); y=np.tanh(y*(.17/e)*1.05)/1.05
    if lpf: y=lp(y,lpf)
    y=(y*db(lv)).astype(np.float32); t=c(sh)+at; st=pan(y,p); place(dry,st,t)
    if rm: wet.setdefault(rm,np.zeros((2,n),np.float32)); place(wet[rm],st,t,db(w))
    log.append((round(t,2),round(t+len(y)/SR,2),tk,i,sh))
v=dry
# mouth openings for the lip-synced shots, one value per frame, from the voices themselves
WHO=dict(con='CONDUCTOR',conx='CONDUCTOR',pip='PIP',pipx='PIP',oof='PIP',sai='SAILOR_A',car='SAILOR_A',cap='CAPTAIN',cou='COURIER',hor='COURIER',chi='CHILD'); lips={}
for tk,i,sh,at,lv,p,rm,w,lpf in LINES:
    if tk.split('_')[0] not in WHO: continue
    x,S=cache[tk]; a,b=i if isinstance(i,tuple) else S[i]; nf=int(round(c.dur(sh)*24)); L_=lips.setdefault(sh,{}).setdefault(WHO[tk.split('_')[0]],[0.]*(nf+2)); y=x[N(a):N(b)]; e=np.array([np.sqrt((y[max(0,N(q/48-.02)):N(q/48+.03)]**2).mean()+1e-10) if N(q/48)<len(y) else 0. for q in range(int((b-a)*48)+2)]); e=20*np.log10(e/e.max()+1e-5)
    for f_ in range(nf+2):
        u=((f_-1)/24-at+.03)*48
        if 0<=u<len(e)-1: k0=int(u); d_=e[k0]+(e[k0+1]-e[k0])*(u-k0); L_[f_]=max(L_[f_],round(float(np.clip((d_+26)/22,0,1)**.85*.60),3))
json.dump(lips,open(os.path.join(cu.AUDIO,'lips.json'),'w'))
for k,x in wet.items():
    rt,L,on,tone=RM[k]; h=late_ir('vo'+k,rt,L,on,.012,tone)
    for ch in range(2): v[ch]+=conv(x[ch],h[ch])[:n]
# recorded-style effects: file, film second, take from, take to, level of the loudest half second (dBFS), pan, fades
def st2(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).T
SFX=[('shop_1',0.,0,13.6,-31,.3,1.2),('train_1',c('tunnel_exit')-.52,0,4.7,-21,.02,.5),('train_2',c('S09')-.12,.25,2.6,-18,.12,.25),('aval_2',c('avalanche_crack')-.05,0,4.2,-17,.02,.8),('aval_1',c('C1')-.75,0,5.,-15,.5,1.),
('crash_1',c('crash_hit')-.75,.2,5.2,-13,.02,.9),('crash_2',c('C3')-.32,.1,4.6,-13,.05,.4),('ice_2',c('ice_hit_1')-.14,0,1.6,-14,.01,.5),('ice_1',c('ice_hit_2')-.24,0,1.8,-11,.01,.6),('surf_2',c('ice_hit_2')+.02,0,1.0,-14,.02,.4),
('plunge_2',c('C6')-.42,.2,3.2,-14,.02,.9),('plunge_1',c('C6')+.75,.4,2.4,-18,.1,.6),('flood_1',c('C7')-.02,0,1.2,-18,.02,.4),('flood_2',c('C7')+.62,0,.9,-20,.05,.4),('flood_1',c('C7')+1.05,0,1.1,-20,.05,.3),
('morph_2',c('C8')+.35,0,3.6,-17,.05,.6),('morph_1',c('lights_on')-1.52,0,4.0,-14,.4,1.0),('whale_2',c('S18')+.05,.3,4.6,-23,.3,.8),('surf_1',c('ice_break')-.26,0,3.2,-17,.02,.9),('surf_2',c('ice_break')+.55,.2,3.4,-20,.3,1.2),
('whinny_1',c('horse_snort')-.12,0,1.7,-26,.03,.4),('whinny_2',c('S21')+1.0,.15,1.7,-29,.05,.4),('gallop_1',c('S22')-1.05,.9,4.,-22,.25,.7),('gallop_2',c('S22')+.15,.8,4.,-22,.4,.6),('gallop_1',c('S22')+1.0,.9,3.1,-23,.3,.5),
('wings_2',c('lift_off')-.7,.5,7.2,-23,.5,1.2),('wings_1',c('S24')-.6,.8,7.2,-24,.8,1.2),('wings_2',c('S25')+3.2,.8,7.0,-26,.8,1.5),('flue_1',c('K2')-.05,0,1.5,-22,.03,.3),('flue_2',c('K2')+.75,.4,2.2,-22,.1,.3),('fire_1',c('S28')-.1,1.,19.4,-39,.8,2.)]
import subprocess
SF=np.zeros((2,n),np.float32); real=np.zeros(n//480+2)
for nm,t,a,b,lv,fi,fo in SFX:
    x=st2(os.path.join(cu.ROOT,'voiceover','sfx',nm+'.mp3'))[:,N(a):N(b)].copy(); q=x.shape[1]//24000; e=max(np.sqrt((x[:,i*24000:(i+1)*24000]**2).mean()) for i in range(max(1,q))); x*=db(lv-(5. if lv>-18 else 2.))/max(e,1e-6); L_=x.shape[1]; g_=np.minimum(1,np.arange(L_)/max(1,N(fi)))*np.minimum(1,(L_-np.arange(L_))/max(1,N(fo))); x*=np.sin(g_*np.pi/2).astype(np.float32)
    t0=t+a-0.; t0=t if a==0 else t+a
    place(SF,x,max(0,t0)); 
    if lv>-24: real[int(max(0,t0)*100):int((t0+L_/SR)*100)]=1
log.sort(); [print(*q) for q in log]
for a,b in zip(log[:-1],log[1:]):
    if a[1]>b[0]+.02: print('OVERLAP',a,b)
mu,am,ef=(read_wav(os.path.join(cu.AUDIO,'stems',k+'.wav'))[:,:n] for k in('music','ambience','effects')); rr_=uniform_filter1d(real,25); mix=mu*db(-.5)+am*db(-1.)+ef*np.interp(np.arange(n),np.arange(len(rr_))*480,db(-8.*rr_)).astype(np.float32)+SF; k=N(.01); m=n//k; env=np.sqrt((dry.mean(0)[:m*k].reshape(m,k)**2).mean(1)); on=(env>.008).astype(float); g=np.zeros(m); s=0.
for i in range(m): s=s+(on[i]-s)*(.22 if on[i]>s else .028); g[i]=s
duck=np.interp(np.arange(n),(np.arange(m)+.5)*k,db(-9.*np.clip(g*1.15,0,1))).astype(np.float32); y=mix*duck+v*db(2.5); l_,t_=lufs_blocks(y,1.2,.1); rd=uniform_filter1d(np.clip(-.42*(l_-lufs(y)),-5,3.5),7); y=y*np.interp(np.arange(n)/SR,t_+.6,db(rd)).astype(np.float32); G=db(-14.-lufs(y))
for _ in range(4): z=y*G; lim=limiter_gain(z,-1.3); L=lufs(z*lim); G*=db(-14.-L)
z=(y*G)*lim; write_wav(os.path.join(cu.AUDIO,'mix_voice.wav'),z); write_wav(os.path.join(cu.AUDIO,'stems','sfx_recorded.wav'),SF*duck*G*lim); write_wav(os.path.join(cu.AUDIO,'stems','voices.wav'),v*db(2.5)*G*lim); f=(env>.02); a=dry.mean(0)[:m*k].reshape(m,k); print('LUFS %.1f peak %.1f'%(lufs(z),truepeak(z)),'limiter %.1f dB'%-todb(lim.min()))
vv=(v*db(2.5)).mean(0)[:m*k].reshape(m,k); bb=(mix*duck).mean(0)[:m*k].reshape(m,k); r=lambda q,i: 20*np.log10(np.sqrt((q[i]**2).mean())+1e-9)
for t0,t1,tk,i,sh in log: j=np.arange(int(t0*100),min(m,int(t1*100))); print(sh,tk,i,'voice over background %+.1f dB'%(r(vv,j)-r(bb,j)))
