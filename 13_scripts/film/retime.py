"""New cut: the crash, plunge and transformation replace S13 and S14. Rewrites the timeline in cues.json (picture side); the sound script gets its new events separately."""
import json,os
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); B=json.load(open(R+'/10_audio/cues_v2_backup.json')); old={s['id']:s for s in B['shots']}
NEW=[('C1','ledge',1.6),('C2','cab',1.75),('C3','slope',2.75),('C4','slope',1.25),('C5','ice',2.25),('C6','plunge',2.5),('C7','cab flooding',2.0),('C8','transformation',5.0),('C9','sub interior',2.5)]; out=[]
for s in B['shots']:
    if s['id'] in('S13','S14'): continue
    q=dict(s); 
    if q['id']=='S12': q['dur']=1.25
    out.append(q)
    if q['id']=='S12': out+=[dict(id=i,set=t,dur=d,base=d) for i,t,d in NEW]
t=0.
for s in out: s['start']=round(t,4); s['start_frame']=int(round(t*24))+1; t+=s['dur']
sh={s['id']:s['start']-old[s['id']]['start'] for s in out if s['id'] in old}
for k,e in list(B['events'].items()):
    if e['shot'] in('S13','S14'): del B['events'][k]
    else: e['t']=[round(x+sh[e['shot']],4) for x in e['t']]
def mv(x):
    a=max((s for s in old.values() if s['start']<=x+1e-6),key=lambda s:s['start']); return round(x+sh.get(a['id'],0),4) if a['id'] not in('S13','S14') else None
for k,v in B['derived'].items():
    if isinstance(v,list): B['derived'][k]=[q for q in (mv(x) for x in v) if q is not None]
B['shots']=out; json.dump(B,open(R+'/10_audio/cues.json','w'),indent=1); print('film',round(t,3),'s',int(round(t*24)),'frames',len(out),'shots')
