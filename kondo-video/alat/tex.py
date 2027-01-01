import json,sys,os,io,urllib.request,concurrent.futures as f
from PIL import Image
out=sys.argv[1]; UA={'User-Agent':'asset-fetch/1.0'}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def one(a):
    k,n=a.split('='); j=json.loads(g('https://api.polyhaven.com/files/'+n)); pick=lambda *ks:next((j[x]['1k']['jpg']['url'] for x in ks if x in j),None)
    im=lambda u:Image.open(io.BytesIO(g(u)))
    c=im(pick('Diffuse','diffuse','col_01','col_1','coll1','Color')).convert('RGB'); N=im(pick('nor_gl')).convert('RGB').split(); R=pick('Rough','rough'); R=im(R).convert('L') if R else Image.new('L',c.size,200)
    c.save(f'{out}/{k}_c.jpg',quality=86); Image.merge('RGB',(N[0],N[1],R.resize(N[0].size))).save(f'{out}/{k}_n.jpg',quality=88); return k
with f.ThreadPoolExecutor(8) as x:
    for a in sys.argv[2:]: pass
    for r in x.map(lambda a:(lambda:one(a))() ,sys.argv[2:]): print(r,end=' ')
