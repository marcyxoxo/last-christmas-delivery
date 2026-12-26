"""Lists Poly Haven (CC0) assets that fit a winter film. Public API, generic client name."""
import json,urllib.request
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-lister/1.0'}),timeout=25))
for t,keys in (('models',('tree','fir','pine','spruce','rock','boulder','cliff','stump','snow','ice','branch','mountain','ornament','christmas')),('textures',('snow','ice','rock','cliff','mountain','bark','frost','frozen')),('hdris',('snow','night','moon','dusk','sunset','cloud','winter','aurora','sunrise','alps','mountain','glacier'))):
    d=get('https://api.polyhaven.com/assets?t='+t); r=[]
    for k,v in d.items():
        s=(k+' '+' '.join(v.get('tags',[]))+' '+' '.join(v.get('categories',[]))).lower()
        h=[q for q in keys if q in s.replace('_',' ').split() or q in k]
        if h: r.append((k,v.get('polycount'),','.join(h)))
    print('==',t,len(d),'matching',len(r)); print(' | '.join('%s%s[%s]'%(a,(' %dk'%(b/1000)) if b else '',c) for a,b,c in r))
