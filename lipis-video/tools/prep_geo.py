"""Map data for the film: python3 -I tools/prep_geo.py <dir with map.osm dem.png wide9.jpg wide12.jpg sat.jpg route.json>
Everything in km around O; x east, z south. Heights in km (exaggerated)."""
import sys,os,json,math,random
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET
S=sys.argv[1];A=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets')
O=(4.0127,101.977);C=40075.017*math.cos(math.radians(O[0]))
mx=lambda lo:(lo+180)/360
my=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2
ox,oy=mx(O[1]),my(O[0])
km=lambda la,lo:((mx(lo)-ox)*C,(my(la)-oy)*C)
def tile(z,x,y,nx,ny):n=2**z;return[(x/n-ox)*C,(y/n-oy)*C,((x+nx)/n-ox)*C,((y+ny)/n-oy)*C]
B={'w9':tile(9,397,246,8,9),'w12':tile(12,3205,1999,7,7),'sat':tile(14,12829,8006,8,6),'dem':tile(13,6414,4003,5,3)}
for a,b in(('wide9','w9'),('wide12','w12'),('sat','sat')):Image.open(f'{S}/{a}.jpg').convert('RGB').save(f'{A}/tex/{b}.jpg',quality=90)
d=np.asarray(Image.open(f'{S}/dem.png').convert('RGB')).astype(float);h=d[...,0]*256+d[...,1]+d[...,2]/256-32768
# colour-match the zoom levels where they overlap, so the dive has no colour jump
def match(o,i,ob,ib):
    a=np.asarray(Image.open(f'{A}/tex/{o}.jpg')).astype(float);b=np.asarray(Image.open(f'{A}/tex/{i}.jpg')).astype(float);h_,w_=a.shape[:2]
    fx=lambda x:int((x-ob[0])/(ob[2]-ob[0])*w_);fy=lambda z:int((z-ob[1])/(ob[3]-ob[1])*h_);c=a[fy(ib[1]):fy(ib[3]),fx(ib[0]):fx(ib[2])].reshape(-1,3);b=b.reshape(-1,3)
    m,s,m2,s2=c.mean(0),c.std(0),b.mean(0),b.std(0);print(o,m.round(),'->',m2.round());Image.fromarray(np.clip((a-m)*np.clip(s2/s,.7,1.4)+m2,0,255).astype('u1')).save(f'{A}/tex/{o}.jpg',quality=92)
match('w12','sat',B['w12'],B['sat'])
print('elev',h.min(),h.max(),np.median(h))
NX,NY=320,192;h=np.asarray(Image.fromarray(h.astype('f4')).resize((NX,NY),Image.BOX))
bx=B['dem'];sx=B['sat']
gx=np.linspace(bx[0],bx[2],NX,endpoint=False)+(bx[2]-bx[0])/NX/2;gz=np.linspace(bx[1],bx[3],NY,endpoint=False)+(bx[3]-bx[1])/NY/2
X,Z=np.meshgrid(gx,gz);e=np.minimum(np.minimum(X-sx[0],sx[2]-X),np.minimum(Z-sx[1],sx[3]-Z));f=np.clip(e/2.0,0,1);f=f*f*(3-2*f)
H=np.clip(h-60,0,None)*f*1.5  # metres
def hat(x,z):
    i=min(max((x-bx[0])/(bx[2]-bx[0])*NX-.5,0),NX-1.001);j=min(max((z-bx[1])/(bx[3]-bx[1])*NY-.5,0),NY-1.001);a,b=int(i),int(j);u,v=i-a,j-b
    return((H[b,a]*(1-u)+H[b,a+1]*u)*(1-v)+(H[b+1,a]*(1-u)+H[b+1,a+1]*u)*v)/1000
r=ET.parse(f'{S}/map.osm').getroot();N={n.get('id'):km(float(n.get('lat')),float(n.get('lon'))) for n in r.iter('node')}
roads=[];bl=[]
for w in r.iter('way'):
    t={x.get('k'):x.get('v') for x in w.iter('tag')};p=[N[x.get('ref')] for x in w.iter('nd') if x.get('ref') in N]
    if t.get('highway') in('primary','tertiary','unclassified','residential','service','primary_link') and len(p)>1:
        roads.append([{'primary':3,'primary_link':2,'tertiary':2}.get(t['highway'],1),[[round(a,4),round(b,4)] for a,b in p]])
    if 'building' in t and len(p)>3:
        q=np.array(p[:-1]);c=q.mean(0);ed=[(math.dist(p[i],p[i+1]),i) for i in range(len(p)-1)];L,i=max(ed);a=math.atan2(p[i+1][1]-p[i][1],p[i+1][0]-p[i][0])
        R=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]);q2=(q-c)@R.T;s=q2.max(0)-q2.min(0)
        bl.append([round(float(v),4) for v in(c[0],c[1],s[0],s[1],a)])
rt=json.load(open(f'{S}/route.json'));ra=[km(*p) for p in rt['a']];rb=[km(*p) for p in rt['b']]
json.dump({'B':B,'dem':{'nx':NX,'ny':NY,'h':[int(round(v)) for v in H.flatten()]},'roads':roads,'buildings':bl,'route':[[round(a,4),round(b,4)] for a,b in ra+rb],'na':len(ra)},open(f'{A}/geo/map.json','w'),separators=(',',':'))
print(len(roads),len(bl),'pmu',ra[0],'rb',rb[0],'end',rb[-1]);print(B)
