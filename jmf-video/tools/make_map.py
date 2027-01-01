"""Satellite zoom layers (Esri World Imagery, graded navy) centred on Batu 4 + route points (OSRM/OpenStreetMap).
python3 tools/make_map.py <r1.json> <r2.json>   -> assets/map/z*.jpg, assets/geo/route.json"""
import sys,os,json,math,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=(103.0480,2.0754)
def wp(lon,lat,z):
    n=256*2**z;s=math.sin(math.radians(lat));return (lon+180)/360*n,(.5-math.log((1+s)/(1-s))/(4*math.pi))*n
def tile(a):
    z,x,y=a
    for _ in range(4):
        try: return a,Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",headers={"User-Agent":"map-render/1.0"}),timeout=20).read())).convert("RGB")
        except Exception as e: err=e
    print("miss",a,err); return a,Image.new("RGB",(256,256))
def layer(k):              # covers 1080x1920 css px at zoom k, source tiles one level deeper
    z=k+1;cx,cy=wp(*P,z);x0,y0=cx-1080,cy-1920
    ts=[(z,x,y) for x in range(int(x0//256),int((x0+2160)//256)+1) for y in range(int(y0//256),int((y0+3840)//256)+1) if 0<=y<2**z]
    im=Image.new("RGB",(2160,3840))
    with ThreadPoolExecutor(12) as ex:
        for (q,x,y),t in ex.map(tile,ts): im.paste(t,(round(x*256-x0),round(y*256-y0)))
    a=np.asarray(im.resize((1440,2560),Image.LANCZOS)).astype(float)/255
    l=(a@[.3,.59,.11])[...,None]; l=np.clip(l*1.15,0,1)**1.05
    if k>=10: l=np.minimum(l,.40+(l-.40)*.12)      # flatten clouds
    c=np.array([.10,.17,.36])*.55*(1-l)+np.array([.62,.72,1.0])*l
    a=(.22*a+.78*c)*.82
    a=(a-np.array([.07,.09,.13]))*1.22          # deeper blacks so labels read
    Image.fromarray((np.clip(a,0,1)*255).astype("uint8")).save(f"{R}/assets/map/z{k}.jpg",quality=86)
for k in range(5,16): layer(k)
def simp(c,e):
    if len(c)<3: return c
    (ax,ay),(bx,by)=c[0],c[-1];d=math.hypot(bx-ax,by-ay) or 1e-12
    m,i=max((abs((bx-ax)*(ay-y)-(ax-x)*(by-ay))/d if d>1e-9 else math.hypot(x-ax,y-ay),i) for i,(x,y) in enumerate(c[1:-1],1))
    return simp(c[:i+1],e)[:-1]+simp(c[i:],e) if m>e else [c[0],c[-1]]
sys.setrecursionlimit(9999)
yp=json.load(open(sys.argv[1]))["routes"][0]["geometry"]["coordinates"]; kel=json.load(open(sys.argv[2]))["routes"][0]["geometry"]["coordinates"]
near=lambda c:min(range(len(c)),key=lambda i:math.hypot(c[i][0]-P[0],c[i][1]-P[1]))
print("nearest",yp[near(yp)],kel[near(kel)])
fam=kel[:near(kel)+1]; cut=next(i for i,p in enumerate(fam) if p[1]<2.35)   # fine detail only near the site
fam=simp(fam[:cut+1],.004)[:-1]+simp(fam[cut:],.00004)
st=json.load(open(f"{R}/../bersatu-video/assets/geo/my-states.json"))
json.dump(dict(p=P,fam=fam,suv=simp(yp[:near(yp)+1],.00004),road=simp(yp[:400],.00004)),open(f"{R}/assets/geo/route.json","w"))
print(len(fam),len(json.load(open(f"{R}/assets/geo/route.json"))["suv"]))
print(st["type"] if "type" in st else type(st), [f["properties"] for f in st.get("features",[])][:3])
