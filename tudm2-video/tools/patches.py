"""Sharper satellite patches (EOX Sentinel-2 cloudless 2016, CC BY 4.0), land only, toned to match s2-pen.png."""
import math,os,io,subprocess,json,concurrent.futures as cf
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C="/tmp/claude-0/s/244585807606/scratchpad/s2";os.makedirs(C,exist_ok=True)
X=lambda lo,z:(lo+180)/360*2**z
Y=lambda la,z:(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*2**z
topo=json.load(open(R+"/assets/geo/countries-10m.json"));sc,tr=topo["transform"]["scale"],topo["transform"]["translate"]
def arc(i):
    a=topo["arcs"][~i if i<0 else i];x=y=0;o=[]
    for dx,dy in a:x+=dx;y+=dy;o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    return o[::-1] if i<0 else o
def rings():
    for g in topo["objects"]["countries"]["geometries"]:
        if int(g.get("id",-1)) not in(458,360,96):continue
        for p in(g["arcs"] if g["type"]=="MultiPolygon" else [g["arcs"]]):yield sum((arc(i) for i in p[0]),[])
RG=list(rings())
def raw(z,lo0,lo1,la0,la1,ppd):
    xs=range(int(X(lo0,z)),int(X(lo1,z))+1);ys=range(int(Y(la1,z)),int(Y(la0,z))+1)
    def g(a):
        x,y=a;f=f"{C}/{z}_{y}_{x}.jpg"
        if not os.path.exists(f):subprocess.run(["curl","-sf","--retry","3","-m","20","-o",f,f"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"])
    with cf.ThreadPoolExecutor(6) as e:list(e.map(g,[(x,y) for x in xs for y in ys]))
    M=Image.new("RGB",(256*len(xs),256*len(ys)))
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):M.paste(Image.open(f"{C}/{z}_{y}_{x}.jpg"),(i*256,j*256))
    A=np.asarray(M);W=int((lo1-lo0)*ppd);H=int((la1-la0)*ppd)
    la=la1-(np.arange(H)+.5)/ppd;lo=lo0+(np.arange(W)+.5)/ppd
    r=np.clip(((Y(la,z)-ys[0])*256).astype(int),0,A.shape[0]-1);c=np.clip(((X(lo,z)-xs[0])*256).astype(int),0,A.shape[1]-1)
    return A[r][:,c].astype(float)
pen=np.asarray(Image.open(R+"/assets/tex/s2-pen.png")).astype(float)  # 99..106, -1..7, 360 ppd
def mk(name,z,lo0,lo1,la0,la1,ppd):
    a=raw(z,lo0,lo1,la0,la1,ppd);H,W=a.shape[:2]
    m=Image.new("L",(W,H));d=ImageDraw.Draw(m)
    for r in RG:d.polygon([((x-lo0)*ppd,(la1-y)*ppd) for x,y in r],fill=255)
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(ppd*.006)))
    a=np.clip((a-CAL[2])/CAL[3]*CAL[1]+CAL[0],0,255)
    Image.fromarray(np.dstack([a,m]).astype(np.uint8)).save(f"{R}/assets/tex/{name}.png");print(name,W,H)
# tone: match mean/std on inland Pahang
ref=pen[int((7-4.4)*360):int((7-3.6)*360),int(3*360):int(3.8*360),:3];src=raw(9,102,102.8,3.6,4.4,360)
CAL=(ref.mean((0,1)),ref.std((0,1)),src.mean((0,1)),src.std((0,1)));print([c.round(1) for c in CAL])
mk("s2-borneo",9,108.6,119.6,-4.4,7.6,300);mk("s2-kv",11,101.2,102.1,2.6,3.5,1400)
