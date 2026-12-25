"""Pickleball vlog edit: decode -> grade -> cut on the beat -> title -> encode, plus the sound mix.
python3 tools/edit.py [--still f1,f2,..] [--scale .5]"""
import numpy as np, cv2, subprocess, os, sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
ap=argparse.ArgumentParser(); ap.add_argument('--still'); ap.add_argument('--part',type=int); ap.add_argument('--song',action='store_true',help='cut to Ocean Breeze (tools/song.py)'); ap.add_argument('--audio-only',action='store_true',help='remix over the last rendered picture'); ap.add_argument('--jobs',type=int,default=4); ap.add_argument('--out',default='renders/pickleball-session.mp4'); A=ap.parse_args()
FPS=30; W,H=1080,1920; T0=22; BT=19 if A.song else 18; d=BT/FPS; TOTAL=T0+40*BT+22; TMP=os.environ.get('TMPDIR','/tmp')
B=lambda b:T0+int(round(b*BT))

# ---------- shots: (start frame, source, params). Video: list of (out_beats, src_in, src_out)
def seg(name,*parts): return dict(k='v',src=name,parts=parts)
def pho(name,z0,z1,c0,c1): return dict(k='p',src=name,z=(z0,z1),c=(c0,c1))
SHOTS=[(0,   seg('739',(None,0,3.1))),                                   # ball hit at .74 -> music starts, title
 (B(4), pho('752',1.06,1.10,(.5,.5),(.5,.5))),
 (B(5), pho('753',1.50,1.56,(.5,.555),(.5,.555))),
 (B(6), seg('757',(2,.25,.25+2*d))),
 (B(8), seg('740',(2,1.75,1.75+2*d))),
 (B(10),seg('743',(2,2.82-2*d,2.82),(2,2.82,5.28),(2,5.28,5.28+2*d))),          # serve hit = drop, flight sped up, return hit
 (B(16),seg('742',(2,.80,.80+2*d))),
 (B(18),seg('741',(4,1.78-d,1.78+3*d))),
 (B(22),pho('756',1.22,1.32,(.62,.5),(.64,.52))),
 (B(24),seg('744',(1.6,.15,.15+1.6*d),(.8,.15+1.6*d,2.75),(1.6,2.75,2.75+1.6*d))),       # whip that is already in the footage
 (B(28),pho('751',1.32,1.42,(.58,.50),(.60,.49))),
 (B(30),pho('736',1.43,1.46,(.505,.652),(.515,.645))),
 (B(32),seg('738',(4,2.5,2.5+4*d))),
 (B(36),pho('737',1.24,1.02,(.5,.40),(.5,.5)))]
WHIP={B(4):1,B(18):1,B(24):-1}                 # frame: direction the camera whips (+1 = to the right)
FADE={B(28):7,B(30):7,B(32):7,B(36):8}         # half length of a dissolve
PUNCH={B(12):.05,B(14):.03,B(16):.03}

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

def shot(i,f):
    """picture of shot i at output frame f (may run a few frames past its edges for transitions)"""
    s0,s=SHOTS[i]; s1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; t=(f-s0)
    if s['k']=='p':
        im=photo(s['src']); h,w=im.shape[:2]; u=t/(s1-s0); z=s['z'][0]+(s['z'][1]-s['z'][0])*u
        cx=s['c'][0][0]+(s['c'][1][0]-s['c'][0][0])*u; cy=s['c'][0][1]+(s['c'][1][1]-s['c'][0][1])*u
        k=max(W/w,H/h)*z; hx,hy=W/2/k/w,H/2/k/h; cx=np.clip(cx,hx,1-hx); cy=np.clip(cy,hy,1-hy)
        M=np.float32([[k,0,W/2-k*cx*w],[0,k,H/2-k*cy*h]])
        src=cv2.GaussianBlur(im,(0,0),.45/k) if k<.85 else im
        return cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    fr=frames(s['src']); a=0; sp=1
    for j,(bt,i0,i1) in enumerate(s['parts']):
        n=(s1-s0) if bt is None else bt*BT; D=i1-i0; T=n/FPS
        if t<a+n or j==len(s['parts'])-1:
            u=(t-a)/n
            if abs(D/T-1)<.08 or u<0 or u>1: x=i0+(t-a)/FPS*(D/T if abs(D/T-1)<.08 else 1)
            else:                                                       # ramp: 1x at both ends, fast in the middle
                k0=T/D; x=i0+D*(k0*u+(1-k0)*smooth(u)); sp=D/T*(k0+(1-k0)*6*u*(1-u))
            break
        a+=n
    im=fr[int(np.clip(round(x*FPS),0,len(fr)-1))]
    return hblur(im,(sp-1.5)*22) if sp>1.6 else im

def zoom(im,z):
    if z<=1.0005: return im
    return cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
def shift(im,dx,blur):
    im=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT); return hblur(hblur(im,blur),blur*.5)

def title():
    F=lambda s:ImageFont.truetype('assets/fonts/InstrumentSerif-Italic.ttf',s); out=[]
    for txt,sz,x,y in (('Pickleball',226,W/2-46,232),('Session',226,W/2+66,400)):
        im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); d.text((x,y),txt,font=F(sz),fill=255,anchor='mm'); out.append(np.asarray(im,np.float32)/255)
    return out
TT=title()
def put_title(im,f):
    t=f-T0; end=B(4)-9
    if t<0 or f>end+9: return im
    x=im.astype(np.float32); fo=1-smooth(np.clip((f-end)/9,0,1))
    for k,m in enumerate(TT):
        u=np.clip((t-k*5)/20,0,1); e=1-(1-u)**3; a=e*fo
        if a<=0: continue
        mm=cv2.warpAffine(m,np.float32([[1,0,0],[0,1,(1-e)*46]]),(W,H)); bl=(1-e)*14
        if bl>.4: mm=cv2.GaussianBlur(mm,(0,0),bl)
        sh=cv2.resize(cv2.GaussianBlur(cv2.resize(mm,(W//4,H//4)),(0,0),7),(W,H))
        x*=1-(sh*.55*a)[...,None]; mk=(mm*a)[...,None]; x=x*(1-mk)+np.float32([255,246,228])*mk
    return np.clip(x,0,255).astype(np.uint8)

yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VIG=1-.20*np.clip((((xx/W-.5)/.72)**2+((yy/H-.5)/.72)**2)-.18,0,1)[...,None]
GR=[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(H,W)).astype(np.float32),(0,0),.7)*3.6 for i in range(6)]
def finish(im,f):
    s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); hi=np.clip(s-195,0,None)*1.5
    gl=cv2.resize(cv2.GaussianBlur(hi,(0,0),9),(W,H))*np.float32([1,.82,.6])                # soft warm glow on the lamps
    x=(im.astype(np.float32)+gl*.45)*VIG+GR[f*5%6][...,None]
    if f<8: x*=smooth((f+1)/9)
    if f>=TOTAL-26: x*=1-smooth((f-(TOTAL-26))/25 if f<TOTAL-2 else 1)
    return np.clip(x,0,255).astype(np.uint8)

def render(f):
    i=max(j for j,(s,_) in enumerate(SHOTS) if s<=f); im=None
    for c,d in WHIP.items():
        q=f-c
        if -5<=q<0: e=((q+6)/6)**2.2; im=shift(shot(i,f),-d*W*.55*e,20+230*e)
        elif 0<=q<7: e=(1-(q+1)/8)**2.4; im=shift(shot(i,f),d*W*.55*e,230*e)
    for c,h in FADE.items():
        if c-h<=f<c+h:
            j=next(j for j,(s,_) in enumerate(SHOTS) if s==c); u=smooth((f-c+h+.5)/(2*h))
            im=cv2.addWeighted(shot(j-1,f),1-u,shot(j,f),u,0)
    if im is None: im=shot(i,f)
    for c,z in PUNCH.items():
        if 0<=f-c<11: im=zoom(im,1+z*(1-(f-c)/11)**2)
    return finish(put_title(im,f),f)

# ---------- sound: real court audio per shot, paddle hits lifted, music tucked under them
SR=48000
def filt(x,f,k): return sosfilt(butter(3,f,k,fs=SR,output='sos'),x,axis=0)
def clip(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'assets/footage/{n}.mp4','-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout
    x=filt(np.frombuffer(r,np.float32).reshape(-1,2).astype(float),210,'high'); e=np.abs(x[int(.2*SR):]).mean(1); return x*(.020/np.median(e))
def audio():
    N=int(TOTAL/FPS*SR); amb=np.zeros((N,2)); hit=np.zeros((N,2)); C={n:clip(n) for n in '738 739 740 741 742 743 744 757'.split()}; T=lambda b:B(b)/FPS
    def lay(n,t,i0,d,g=1,fi=.05,fo=.10):
        x=C[n][int(max(0,i0)*SR):int((i0+d)*SR)].copy()*g; a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]
        k=int(t*SR); x=x[:N-k]; amb[k:k+len(x)]+=x
    lay('739',0,0,3.09,1,.2,.25)
    lay('757',T(4)-.45,.05,3.75,.9,.35,.25)                                 # one bed under both photos and the 757/740 shots
    lay('740',T(8)-.05,1.70,1.40,.8)
    lay('743',T(10)-.05,2.77-2*d,2.35,1,.05,.5); lay('743',T(14)-.45,4.83,.55+2*d,1,.4,.1)
    lay('742',T(16)-.012,.788,.12+2*d,1,.004,.1); lay('741',T(18)-.05,1.73-d,min(4*d+.25,2.08+d))
    lay('744',T(22)-.05,.0,2.45,.9,.1,.3); lay('744',T(26.4)-.45,2.30,1.65,1,.3,.15)
    lay('757',T(28)-.35,.1,3.6,.9,.35,.8); lay('738',T(31),1.9,3.1,.8,.5,.6); lay('757',T(35.4),.15,3.6,.8,.6,.5)
    # paddle hits: (output time, clip, time in clip, gain) - all of them recorded in this footage
    def h(t,n,i,g,L=.20):
        x=filt(C[n][int((i-.008)*SR):int((i+L)*SR)],450,'high'); x=x/np.abs(x).max()*g; m=len(x); e=np.ones(m); e[:240]=np.linspace(0,1,240); e[-m//2:]=np.cos(np.linspace(0,np.pi/2,m-m//2))**2 if m%2==0 else np.cos(np.linspace(0,np.pi/2,len(e[-m//2:])))**2
        k=int((t-.008)*SR); x=x[:N-k]; hit[k:k+m]+=(x*e[:len(x),None])
    H=[(T0/FPS,'739',.742,.55),(T(12),'743',2.822,.80),(T(14),'742',.822,.50),(T(16),'742',.822,.72),(T(19),'743',2.822,.42),
       (T(19)+1.0,'741',2.782,.36),(T(19)+1.52,'741',3.302,.66),(T(26.4)+.37,'744',3.12,.28)]
    for q in H: h(*q)
    mus=wavfile.read('assets/audio/%s.wav'%('song' if A.song else 'music'))[1][:N]/32768.; mus=np.pad(mus,((0,N-len(mus)),(0,0))); duck=np.ones(N)
    for t,_,_,g in H:
        k=int((t-.01)*SR); L=int(.24*SR); duck[k:k+L]=np.minimum(duck[k:k+L],1-.42*min(1,g/.6)*(1-np.linspace(0,1,L)**1.5))
    fd=np.ones(N); o=int(1.1*SR); fd[-o:]=np.cos(np.linspace(0,np.pi/2,o))
    nat=(amb*.85+hit)*fd[:,None]; ful=nat+mus*.66*duck[:,None]
    for c in WHIP:                                                     # a breath of air under each whip (music version only)
        n=int(.42*SR); u=np.linspace(0,1,n); x=filt(np.random.default_rng(c).normal(0,1,n),[500,3800],'band')*np.sin(np.pi*u**.9)**3*.05; k=int(c/FPS*SR)-n//2; ful[k:k+n]+=x[:,None]
    ful=ful
    for nm,x in (('mix',ful),('natural',nat)): wavfile.write(f'assets/audio/{nm}.wav',SR,np.float32(x)); print(nm,'peak %.2f'%np.abs(x).max())
    print('rms dB amb %.1f hit-peak %.1f music %.1f'%tuple(20*np.log10(v) for v in (amb.std()*.85,hit.max(),mus.std()*.62)))

if A.still:
    ims=[cv2.resize(render(int(f)),(360,640),interpolation=cv2.INTER_AREA) for f in A.still.split(',')]
    for im,f in zip(ims,A.still.split(',')): cv2.putText(im,f'{int(f)} {int(f)/30:.2f}s',(8,630),0,.55,(255,255,0),1,cv2.LINE_AA)
    while len(ims)%6: ims.append(np.zeros_like(ims[0]))
    Image.fromarray(np.vstack([np.hstack(ims[k:k+6]) for k in range(0,len(ims),6)])).save(f'{TMP}/stills.jpg',quality=88); sys.exit()
def encode(k):
    cv2.setNumThreads(1); part=f'{TMP}/part{k}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','20','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',part],stdin=subprocess.PIPE)
    for f in range(TOTAL*k//A.jobs,TOTAL*(k+1)//A.jobs): p.stdin.write(render(f).tobytes())
    p.stdin.close(); assert p.wait()==0
if A.part is not None: encode(A.part); sys.exit()
v=f'{TMP}/video.mp4'
ps=[] if A.audio_only else [subprocess.Popen([sys.executable,sys.argv[0] if os.path.exists(sys.argv[0]) else 'tools/edit.py','--part',str(k),'--jobs',str(A.jobs)]+['--song']*A.song) for k in range(A.jobs)]
audio(); assert all(p.wait()==0 for p in ps)
if not A.audio_only:
  open(f'{TMP}/parts.txt','w').write(''.join(f"file 'part{k}.mp4'\n" for k in range(A.jobs)))
  subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{TMP}/parts.txt','-c','copy',v],check=True)
def mux(a,o,I):
    import json,re
    r=subprocess.run(['ffmpeg','-hide_banner','-i',a,'-af',f'loudnorm=I={I}:TP=-1.2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    j=json.loads(r[r.rindex('{'):r.rindex('}')+1]); g=I-float(j['input_i'])
    subprocess.run(['ffmpeg','-y','-v','error','-i',v,'-i',a,'-c:v','copy','-af',f'volume={g:.2f}dB,alimiter=limit=0.86:attack=2:release=60:level=0','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-shortest',o],check=True); print(o,'gain %.1f dB'%g)
if A.song: A.out=A.out.replace('.mp4','-ocean-breeze.mp4')
mux('assets/audio/mix.wav',A.out,-14)
if not A.song: mux('assets/audio/natural.wav',A.out.replace('.mp4','-tanpa-muzik.mp4'),-20)
