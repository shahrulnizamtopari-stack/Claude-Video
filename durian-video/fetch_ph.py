"""Downloads the Poly Haven (CC0) orchard sky, bark, ground and a tree into assets/ph"""
import json,os,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
R=os.path.dirname(os.path.abspath(__file__))+'/assets/ph/'
def raw(x): return u.urlopen(u.Request(x,headers={'User-Agent':'asset-fetch'}),timeout=90).read()
def save(p,x):
    p=R+p
    if not os.path.exists(p): os.makedirs(os.path.dirname(p),exist_ok=True); d=raw(x); open(p,'wb').write(d)
jobs=[]
d=json.loads(raw('https://api.polyhaven.com/files/shady_patch')); jobs.append(('shady_patch.hdr',d['hdri']['8k']['hdr']['url']))
for t in('japanese_camphor_bark','leafy_grass'):
    d=json.loads(raw('https://api.polyhaven.com/files/'+t))
    for k in('Diffuse','nor_gl','Rough'): jobs.append((t+'_'+k+'.jpg',d[k]['2k']['jpg']['url']))
for t in('tree_small_02','weed_plant_02'):
    g=json.loads(raw('https://api.polyhaven.com/files/'+t))['gltf']; g=g.get('2k',g.get('1k'))['gltf']; jobs.append((t+'/'+t+'.gltf',g['url'])); jobs+=[(t+'/'+k,v['url']) for k,v in g['include'].items()]
list(T(8).map(lambda a:save(*a),jobs)); print(len(jobs),'files')
