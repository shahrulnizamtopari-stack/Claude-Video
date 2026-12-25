"""Grade, loaders and finishing shared by the v2 edit."""
import numpy as np, cv2, subprocess, os
W,H,FPS=1080,1920,30; TMP=os.environ.get('TMPDIR','/tmp')
# ---------- grade: one warm look, with exposure/white balance matched per clip
def look(rgb,ev=0,wb=(1,1,1),con=1.0):
    x=np.clip(rgb,0,1)**2.2*2**ev*np.array(wb); x=x/(1+np.maximum(0,x-.75)*.55)
    x=np.clip(x,0,None)**(1/2.2)
    L=(x@[.2126,.7152,.0722])[...,None]
    s=np.clip(x,0,1); sc=s*s*(3-2*s); x=x+(sc-s)*.17*con                      # contrast
    mx,mn=x.max(-1,keepdims=True),x.min(-1,keepdims=True); r,g,b=x[...,:1],x[...,1:2],x[...,2:]
    blue=np.clip((b-np.maximum(r,g*.92))*2.2,0,1); green=np.clip((g-np.maximum(r,b))*3,0,1); red=np.clip((r-np.maximum(g*1.5,b*1.5))*3,0,1)
    L=(x@[.2126,.7152,.0722])[...,None]
    x=L+(x-L)*(1.0-.24*blue-.40*green-.20*red)                                        # calm the court paint, keep skin
    x[...,1:2]+=.018*blue; x[...,:1]+=.030*green
    hi=np.clip((L-.35)/.65,0,1); lo=np.clip(1-L/.4,0,1)
    x=x*(1+hi*np.array([.060,.018,-.105]))+np.array([.042,.014,-.026])*(1-lo*.6)*np.clip(L*3,0,1)
    x=x+lo*np.array([.000,.010,.016])                                          # slightly teal shadows
    return np.clip(.034+x*.950,0,1)
G={'739':dict(ev=.35),'740':dict(ev=.15),'757':dict(ev=.35),'744':dict(ev=.15),'743':dict(ev=.75,wb=(1.05,1,1.0)),
   '742':dict(ev=.95,wb=(1.05,1,1.0)),'741':dict(ev=.85,wb=(1.05,1,1.0)),'738':dict(ev=.25),
   '752':dict(ev=.15),'753':dict(ev=.15),'751':dict(ev=.12),'756':dict(ev=.15),'736':dict(ev=.2),'737':dict(ev=.15)}
def cube(n):
    p=f'{TMP}/{n}-{os.getpid()}.cube'; k=33; g=np.linspace(0,1,k); b,gg,r=np.meshgrid(g,g,g,indexing='ij')
    o=look(np.stack([r,gg,b],-1).reshape(-1,3),**G[n]); np.savetxt(p,o,fmt='%.5f',header=f'LUT_3D_SIZE {k}',comments=''); return p
cache={}
def frames(n):
    if n not in cache:
        cache.clear() if len(cache)>1 else None
        raw=subprocess.run(['ffmpeg','-v','error','-i',f'assets/footage/{n}.mp4','-vf',f'scale={W}:{H}:flags=lanczos,format=rgb48,lut3d={cube(n)}:interp=tetrahedral','-fps_mode','cfr','-r','30','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
        cache[n]=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    return cache[n]
photos={}
def photo(n):
    if n not in photos:
        raw=subprocess.run(['ffmpeg','-v','error','-i',f'assets/photos/{n}.jpg','-vf',f'scale=1456:-2,format=rgb48,lut3d={cube(n)}:interp=tetrahedral','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
        photos[n]=np.frombuffer(raw,np.uint8).reshape(-1,1456,3)
    return photos[n]
def hblur(im,k):
    k=int(k)|1; return im if k<3 else cv2.blur(im,(k,1),borderType=cv2.BORDER_REFLECT)
def smooth(u): return u*u*(3-2*u)

yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=1-.20*np.clip((((xx/W-.5)/.72)**2+((yy/H-.5)/.72)**2)-.18,0,1)[...,None]
GR=[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(H,W)).astype(np.float32),(0,0),.7)*3.6 for i in range(6)]
def finish(im,f,total):
    s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); hi=np.clip(s-195,0,None)*1.5
    gl=cv2.resize(cv2.GaussianBlur(hi,(0,0),9),(W,H))*np.float32([1,.82,.6])                # soft warm glow on the lamps
    x=(im.astype(np.float32)+gl*.45)*VIG+GR[f*5%6][...,None]
    if f<8: x*=smooth((f+1)/9)
    if f>=total-22: x*=1-smooth(min(1,(f-(total-22))/20))
    return np.clip(x,0,255).astype(np.uint8)

