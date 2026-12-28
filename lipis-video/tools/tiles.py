import sys,math,os,subprocess,concurrent.futures as cf
z=14;la0,la1,lo0,lo1=3.955,4.075,101.905,102.045
X=lambda lo:(lo+180)/360*2**z
Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*2**z
xs=range(int(X(lo0)),int(X(lo1))+1);ys=range(int(Y(la1)),int(Y(la0))+1)
os.makedirs('geo/t',exist_ok=True)
def f(a):
    x,y=a;p=f'geo/t/{y}_{x}.jpg'
    if not os.path.exists(p):subprocess.run(['curl','-s','--retry','4','--retry-all-errors','-m','15','-o',p,f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg'])
with cf.ThreadPoolExecutor(6) as e:list(e.map(f,[(x,y) for x in xs for y in ys]))
lst=[f'geo/t/{y}_{x}.jpg' for y in ys for x in xs]
open('geo/l.txt','w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in lst))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','geo/l.txt','-vf',f'tile={len(xs)}x{len(ys)}','-frames:v','1','-q:v','2','geo/sat.jpg'])
print(z,xs[0],ys[0],len(xs),len(ys))
