"""Camera motion (homography per frame -> frame 0) and ball position for the clips with visible ball flight.
Writes assets/track.json. Ball search starts from a hand-read seed and follows colour + motion."""
import cv2, numpy as np, json, os, sys, subprocess
from concurrent.futures import ProcessPoolExecutor
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); W,H=1080,1920
# clip: list of (first frame, last frame, x, y of the ball in the first frame, in px)
SEED=json.load(open('tools/ball-seeds.json'))
def load(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'assets/footage/{n}.mp4','-vf',f'scale={W}:{H}','-fps_mode','cfr','-r','30','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
def run(n):
    cv2.setNumThreads(1); F=load(n); orb=cv2.SIFT_create(1500); prev=None; M=[np.eye(3)]
    for i,f in enumerate(F):
        g=cv2.createCLAHE(3).apply(cv2.cvtColor(cv2.resize(f,(W//2,H//2)),cv2.COLOR_BGR2GRAY)); k,d=orb.detectAndCompute(g,None)
        if prev:
            m=[a for a,b in cv2.BFMatcher().knnMatch(d,prev[1],k=2) if a.distance<.72*b.distance]
            A=np.float32([k[a.queryIdx].pt for a in m])*2; B=np.float32([prev[0][a.trainIdx].pt for a in m])*2
            h,_=cv2.findHomography(A,B,cv2.RANSAC,2.0); M.append(M[-1]@h); M[-1]/=M[-1][2,2]
        prev=(k,d)
    balls={}
    for a,b,x,y in SEED.get(n,[]):
        p=np.array([x,y],float); v=np.zeros(2); miss=0
        for i in range(a,min(b,len(F)-2)+1):
            f=F[i]; q=p+v if i>a else p; R=70 if i>a else 45; x0,y0=int(max(0,q[0]-R)),int(max(0,q[1]-R)); c=f[y0:int(q[1]+R),x0:int(q[0]+R)].astype(int)
            if c.size==0: break
            hi=np.linalg.inv(M[i]); mot=np.full(c.shape[:2],1e9)
            for o in(-2,2):
                j=min(max(i+o,0),len(F)-1); w=cv2.warpPerspective(F[j],hi@M[j],(W,H))[y0:int(q[1]+R),x0:int(q[0]+R)].astype(int); mot=np.minimum(mot,np.abs(c-w).sum(2))
            B,G,Rr=c[...,0],c[...,1],c[...,2]; s=np.clip(G-B,0,None)*(G>=Rr-12)*np.minimum(mot,150)/150.
            s=cv2.GaussianBlur(s.astype(np.float32),(0,0),3); yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; s*=np.exp(-((xx+x0-q[0])**2+(yy+y0-q[1])**2)/(2*(R*.6)**2))
            k=np.unravel_index(np.argmax(s),s.shape); ok=s[k]>7
            np_=np.array([k[1]+x0,k[0]+y0],float) if ok else q
            v=(np_-p)*.8+v*.2 if i>a else np.zeros(2); 
            if i==a: v=np.zeros(2)
            p=np_; miss=0 if ok else miss+1
            if miss>4: break
            balls[i]=[round(float(p[0]),1),round(float(p[1]),1),int(ok)]
    # debug sheet
    t=[]
    for i in sorted(balls)[::max(1,len(balls)//20)][:20]:
        x,y,ok=balls[i]; f=F[i].copy(); cv2.circle(f,(int(x),int(y)),34,(0,0,255) if ok else (255,0,255),5); f=cv2.resize(f[:1300],(216,260)); cv2.putText(f,str(i),(4,18),0,.5,(0,255,255),1); t.append(f)
    if t:
        while len(t)%10: t.append(np.zeros_like(t[0]))
        cv2.imwrite(os.environ.get('TMPDIR','/tmp')+f'/ball_{n}.jpg',np.vstack([np.hstack(t[k:k+10]) for k in range(0,len(t),10)]))
    return n,{'H':[m.tolist() for m in M],'ball':balls}
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: d=dict(e.map(run,['739','741','742','743']))
    json.dump(d,open('assets/track.json','w')); print({k:len(v['ball']) for k,v in d.items()})
