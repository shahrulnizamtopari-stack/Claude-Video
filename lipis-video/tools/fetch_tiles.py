import math,subprocess,os,concurrent.futures as cf
X=lambda lo,z:(lo+180)/360*2**z
Y=lambda la,z:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*2**z
J=[]
def rng(z,la0,la1,lo0,lo1): return range(int(X(lo0,z)),int(X(lo1,z))+1),range(int(Y(la1,z)),int(Y(la0,z))+1)
def get(p,u):
    if not os.path.exists(p) or os.path.getsize(p)<500: subprocess.run(['curl','-s','--retry','3','--retry-all-errors','-m','20','-o',p,u])
xs,ys=rng(13,3.955,4.075,101.905,102.045)
for x in xs:
    for y in ys:J.append((f'dem/{y}_{x}.png',f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/{x}/{y}.png'))
W={}
for z,b in((9,(1.2,6.8,99.6,104.4)),(12,(3.75,4.28,101.7,102.25))):
    xs2,ys2=rng(z,*b);W[z]=(xs2,ys2)
    for x in xs2:
        for y in ys2:J.append((f'wide/{z}_{y}_{x}.jpg',f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg'))
print(len(J))
with cf.ThreadPoolExecutor(8) as e:list(e.map(lambda a:get(*a),J))
def join(fs,c,r,o):
    open('l.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in fs))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','l.txt','-vf',f'tile={c}x{r}','-frames:v','1','-q:v','2',o])
join([f'dem/{y}_{x}.png' for y in ys for x in xs],len(xs),len(ys),'dem.png');print('dem',xs[0],ys[0],len(xs),len(ys))
for z,(a,b) in W.items(): join([f'wide/{z}_{y}_{x}.jpg' for y in b for x in a],len(a),len(b),f'wide{z}.jpg');print(z,a[0],b[0],len(a),len(b))
