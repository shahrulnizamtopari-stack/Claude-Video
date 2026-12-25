"""Pickleball vlog v2: floor title, ball trail, ball-through-the-lens wipes, split screen, photo prints. 120 BPM, 15 frames a beat.
python3 tools/edit2.py [--still f1,f2] [--audio-only]"""
import numpy as np, cv2, subprocess, os, sys, argparse, json
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from scipy.interpolate import PchipInterpolator
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,'tools')
from common import *
ap=argparse.ArgumentParser(); ap.add_argument('--still'); ap.add_argument('--part',type=int); ap.add_argument('--jobs',type=int,default=4); ap.add_argument('--audio-only',action='store_true'); ap.add_argument('--faces',action='store_true'); ap.add_argument('--out',default='renders/pickleball-session-v2.mp4'); A=ap.parse_args()
T0,BT=22,15; TOTAL=T0+46*BT+14; B=lambda b:T0+int(round(b*BT)); T=lambda b:B(b)/FPS
def seg(n,*p): return dict(k='v',src=n,parts=p)                      # parts: (frames out, source in, source out); in==out is a freeze
def pho(n,z,c): return dict(k='p',src=n,z=z,c=c)
SHOTS=[(0,seg('739',(110,0,110/30))),
 (B(4),pho('752',(1.04,1.09),((.5,.5),(.5,.5)))),(B(5),pho('753',(1.55,1.63),((.5,.555),(.5,.555)))),
 (B(6),seg('757',(30,.35,1.35))),(B(8),seg('740',(30,1.75,2.75))),
 (B(10),seg('743',(30,1.82,2.82),(4,2.82,2.82),(41,2.82,5.28),(30,5.28,6.28))),
 (B(17),seg('742',(30,.80,1.80))),(B(19),seg('741',(75,1.28,3.78))),
 (B(24),pho('756',(1.20,1.34),((.60,.5),(.65,.51)))),
 (B(26),seg('744',(24,.15,.95),(12,.95,2.75),(24,2.75,3.55))),
 (B(30),dict(k='s')),(B(34),dict(k='c'))]
smax=lambda u:float(np.clip(u,0,1)); ease=lambda u:1-(1-smax(u))**3
def back(u): u=smax(u)-1; return 1+2.2*u**3+1.2*u**2

# ---------- pictures
def affine(im,k,cx,cy,rot=0,out=(W,H),at=None,border=cv2.BORDER_REFLECT):
    """place im so that its point (cx,cy) in 0..1 lands on `at`, scale k, rotated"""
    h,w=im.shape[:2]; ax,ay=at or (out[0]/2,out[1]/2); c,s=np.cos(np.radians(rot))*k,np.sin(np.radians(rot))*k
    return np.float32([[c,-s,ax-c*cx*w+s*cy*h],[s,c,ay-s*cx*w-c*cy*h]])
# the baby's eyes and nose are always under a small bear sticker: photo -> head circle (x, y, r) + sticker drop; clip 738 -> frame: (x, y, r)
FACE={'736':(1039,1412,78,.08),'737':(615,1104,122,.03)}
K738={72:(162,293,30),79:(167,292,31),86:(170,290,33),93:(172,282,35),100:(177,273,38),107:(178,258,42),114:(179,242,45),121:(182,222,49),128:(187,202,54),135:(185,195,57),142:(184,195,60),149:(187,190,64)}
FACE738=PchipInterpolator(list(K738),np.array(list(K738.values()))*W/405)
def bear():
    """our own kawaii bear, die-cut with a white edge; RGBA, 1 unit = 400 px around the middle"""
    S=1200; o=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(o); C=S/2
    def e(x,y,rx,ry,c): d.ellipse([C+(x-rx)*400,C+(y-ry)*400,C+(x+rx)*400,C+(y+ry)*400],fill=c)
    fur,dark,inn,snout=(214,158,104,255),(74,46,36,255),(255,190,186,255),(255,240,218,255)
    for x in(-.72,.72): e(x,-.62,.33,.33,fur); e(x,-.62,.18,.18,inn)
    e(0,0,1.08,.86,fur); e(0,.30,.42,.32,snout)
    for x in(-.50,.50): e(x,.02,.125,.15,dark); e(x-.035,-.045,.05,.055,(255,255,255,255)); e(x*1.42,.30,.17,.11,(255,150,150,255))
    e(0,.18,.12,.085,dark)
    for x in(-.10,.10): d.arc([C+(x-.10)*400,C+.24*400,C+(x+.10)*400,C+.44*400],10,170,fill=dark,width=17)
    al=np.asarray(o)[...,3]; w=cv2.dilate(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(73,73))); w=cv2.GaussianBlur(w,(0,0),2)
    rgb=np.asarray(o).astype(np.float32); m=rgb[...,3:]/255; return rgb[...,:3]*m+255*(1-m),w.astype(np.float32)/255
BEAR=bear()
def cover(im,x,y,r,dy=.15,alpha=1.):
    im=im.copy(); col,al=BEAR; R=int(r*1.6); x0,y0=int(round(x))-R,int(round(y))-R; p=im[y0:y0+2*R,x0:x0+2*R].astype(np.float32)
    k=.50*r/432; n=max(1,int(.5/k)); col,al=[cv2.resize(q,None,fx=1/n,fy=1/n,interpolation=cv2.INTER_AREA) for q in(col,al)]; k*=n
    M=affine(col,k,.5,.5,-7,(2*R,2*R),(x-x0+.02*r,y-y0+dy*r)); M[:,2]+=(k-1)/2; c=cv2.warpAffine(col,M,(2*R,2*R),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a=cv2.warpAffine(al,M,(2*R,2*R),flags=cv2.INTER_LINEAR)[...,None]
    sh=cv2.GaussianBlur(np.roll(a[...,0],max(1,int(r*.05)),0),(0,0),r*.05)[...,None]*.38; o=p*(1-sh)*(1-a)+c*a
    im[y0:y0+2*R,x0:x0+2*R]=np.clip(p*(1-alpha)+o*alpha,0,255); return im
pics={}
def pic(n):
    if n not in pics: pics[n]=cover(photo(n),*FACE[n]) if n in FACE else photo(n)
    return pics[n]
def photo_view(n,z,cx,cy,out=(W,H)):
    im=pic(n); h,w=im.shape[:2]; k=max(out[0]/w,out[1]/h)*z; hx,hy=out[0]/2/k/w,out[1]/2/k/h
    src=cv2.GaussianBlur(im,(0,0),.42/k) if k<.8 else im
    return cv2.warpAffine(src,affine(im,k,np.clip(cx,hx,1-hx),np.clip(cy,hy,1-hy),0,out),out,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def src_time(parts,t):
    a=0
    for j,(n,i0,i1) in enumerate(parts):
        if t<a+n or j==len(parts)-1:
            u=(t-a)/n; D=i1-i0; tt=n/FPS
            if D==0: return i0,1
            if abs(D/tt-1)<.05 or u<0 or u>1: return i0+(t-a)/FPS,1
            k0=tt/D; return i0+D*(k0*u+(1-k0)*smooth(u)),D/tt*(k0+(1-k0)*6*u*(1-u))
        a+=n
TR=json.load(open('assets/track.json')); HM={n:[np.array(h) for h in v['H']] for n,v in TR.items()}
def flights():
    F={}
    for n,v in TR.items():
        b={int(k):q[:2] for k,q in v['ball'].items() if q[2] or n!='743'}
        if n=='743':                                                  # the serve: read by eye, the ball is a blur there
            ks={85:(790,801),86:(755,725),87:(720,645),88:(695,575),89:(670,520),90:(640,457),97:(450,125),105:(400,135),112:(385,275),120:(390,475)}
            r=np.arange(85,121); P=PchipInterpolator(list(ks),list(ks.values()))(r); s={int(i):list(p) for i,p in zip(r,P)}
            F[n]=[s,{i:p for i,p in b.items() if i>=162}]
        else: F[n]=[b]
    return F
FL=flights()
def trail(im,n,fi):
    H_=HM[n]; fi=min(fi,len(H_)-1); inv=np.linalg.inv(H_[fi]); L=13
    for b in FL[n]:
        ks=[i for i in range(fi-L,fi+1) if i in b]
        if len(ks)<2: continue
        p=np.array([b[i] for i in ks],float); w=np.stack([H_[i]@np.array([*q,1]) for i,q in zip(ks,p)]); w=(inv@w.T).T; w=w[:,:2]/w[:,2:]
        s=np.linspace(0,len(w)-1,(len(w)-1)*7+1); q=np.stack([np.interp(s,np.arange(len(w)),w[:,c]) for c in(0,1)],1); age=(fi-np.interp(s,np.arange(len(ks)),ks))/L
        m=np.zeros((H//2,W//2),np.float32)
        for a,c,g in zip(q[:-1],q[1:],age[1:]):
            v=max(0,1-g)**1.3
            if v>.02: cv2.line(m,tuple(int(z*4) for z in a),tuple(int(z*4) for z in c),float(v),max(1,int(round(1+6*v))),cv2.LINE_AA,3)
        core=cv2.resize(m,(W,H)); glow=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),3),(W,H))
        x=im.astype(np.float32); x+=(255-x)*np.clip(core*.92,0,1)[...,None]*np.float32([.92,1,.50]); x+=glow[...,None]*np.float32([120,165,25])*1.3
        im=np.clip(x,0,255).astype(np.uint8)
    return im
def floor_title():
    f=ImageFont.truetype('assets/fonts/Shrikhand.ttf',300); t=Image.new('L',(1700,1240),0); d=ImageDraw.Draw(t)
    im=Image.new('L',(1700,420),0); dd=ImageDraw.Draw(im); dd.text((850,190),'Pickleball',font=f,fill=255,anchor='mm'); t.paste(im.resize((1700,600)),(0,0))
    im=Image.new('L',(1700,420),0); dd=ImageDraw.Draw(im); dd.text((1010,190),'Session',font=f,fill=255,anchor='mm'); t.paste(im.resize((1700,600)),(0,600)); return np.asarray(t)
FT=floor_title(); ftw=FT.shape[1]; fth=FT.shape[0]
COURT=cv2.getPerspectiveTransform(np.float32([[0,7],[10,7],[10,22],[0,22]]),np.float32([[345,617],[747.7,680],[152.6,1103],[-230,769]])*1.8)   # feet -> px, frame 25
TEXT=cv2.getPerspectiveTransform(np.float32([[0,0],[ftw,0],[ftw,fth],[0,fth]]),np.float32([[.35,8.3],[9.75,8.3],[9.75,17.8],[.35,17.8]]))
def paint(im,fi):
    """the title as court paint: locked to the floor, swept in by the first hit"""
    fi=min(fi,92); u=(fi-T0)/17
    if u<=0: return im
    r=np.linspace(0,1,ftw,dtype=np.float32)[None]*.72+np.linspace(0,1,fth,dtype=np.float32)[:,None]*.28; m=FT*np.clip((ease(u)*1.12-r)/.10,0,1)
    M=np.linalg.inv(HM['739'][fi])@HM['739'][25]@COURT@TEXT
    m=cv2.warpPerspective(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6),M,(W,H),flags=cv2.INTER_LINEAR)[...,None]/255
    x=im.astype(np.float32); lum=x.mean(2,keepdims=True); tex=np.clip(lum/np.maximum(cv2.GaussianBlur(lum,(0,0),25)[...,None],1),.8,1.15); shade=np.clip(.80+cv2.GaussianBlur(lum,(0,0),25)[...,None]/255*.35,0,1.05)
    return np.clip(x*(1-m*.95)+m*.95*np.float32([255,248,226])*tex*shade,0,255).astype(np.uint8)

STRIP=[('757',1.55,0,-1,1.0,(.5,.555)),('742',2.0,1,1,1.25,(.50,.52)),('740',.10,2,-1,.98,(.5,.575))]     # clip, in, beat, from side, zoom, centre
SF={}
def strip_frames(n,i0,c):
    if n not in SF:                                                   # only the rows and seconds the strip needs
        y0=int(np.clip(c[1]*H-480,0,H-960)); raw=subprocess.run(['ffmpeg','-v','error','-i',f'assets/footage/{n}.mp4','-ss',f'{i0:.3f}','-t','2.75','-vf',f'scale={W}:{H}:flags=lanczos,crop={W}:960:0:{y0},format=rgb48,lut3d={cube(n)}:interp=tetrahedral','-fps_mode','cfr','-r','30','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
        SF[n]=(np.frombuffer(raw,np.uint8).reshape(-1,960,W,3),(c[1]*H-y0)/960)
    return SF[n]
def strips(f):
    base=shot_i(9,f,True); t=f-B(30); out=base; sl=70; hh=H/3
    for k,(n,i0,bt,side,z,c) in enumerate(STRIP):
        u=(t-bt*BT+4)/9
        if u<=0: continue
        fr,cy=strip_frames(n,i0,c); im=fr[min(len(fr)-1,t-bt*BT+4)]; e=ease(u); dx=side*W*1.15*(1-e); zz=z*(1+.05*t/60)
        im=cv2.warpAffine(im,affine(im,zz,c[0],cy,0,(W,H),(W/2+dx,hh*(k+.5))),(W,H),borderMode=cv2.BORDER_REFLECT); im=hblur(im,(1-smax(u))**2*150)
        y0,y1=hh*k,hh*(k+1); s0=0 if k==0 else sl/2; s1=0 if k==2 else sl/2; g=5
        def poly(g): return np.int32([[dx,y0+s0+(g if k else 0)],[dx+W,y0-s0+(g if k else 0)],[dx+W,y1-s1-(g if k<2 else 0)],[dx,y1+s1-(g if k<2 else 0)]])
        for gg,col in ((-1,1),(g,0)):
            m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[poly(gg)],255,cv2.LINE_AA); m=m[...,None].astype(np.float32)/255
            out=(out*(1-m)+m*(np.float32([255,246,228]) if col else im)).astype(np.uint8)
    return out

CARDS=[(34,'751',-5.5,(-14,-26)),(36,'736',4.5,(22,10)),(38,'738',-3,(-10,22)),(40,'737',2.2,(0,0))]
CW,CH,BR=720,1280,26; card_cache={}
def card_img(n,f):
    if n!='738' and n in card_cache: return card_cache[n]
    if n=='738': fr=frames('738'); fi=min(len(fr)-1,int(2.6*FPS)+max(0,f-B(38))); p=cv2.resize(cover(fr[fi],*FACE738(min(fi,149))),(CW,CH),interpolation=cv2.INTER_AREA)
    else: p=photo_view(n,*{'751':(1.34,.60,.50),'736':(1.47,.51,.665),'737':(1.03,.5,.5)}[n],out=(CW,CH))
    c=np.full((CH+2*BR,CW+2*BR,3),(250,245,234),np.uint8); c[BR:BR+CH,BR:BR+CW]=p
    if n!='738': card_cache[n]=c
    return c
def cards(f):
    t=f-B(34)
    if 'bg' not in card_cache:
        b=cv2.GaussianBlur(cv2.resize(photo('752'),(270,480),interpolation=cv2.INTER_AREA),(0,0),9); card_cache['bg']=np.clip(cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC)*.62,0,255).astype(np.uint8)
    bg=card_cache['bg']; out=cv2.warpAffine(bg,affine(bg,1.08+.0006*t,.5,.5,.02*t),(W,H),borderMode=cv2.BORDER_REFLECT)
    z=smooth(smax((f-B(42)+2)/15)); 
    if z>=1: return photo_view('737',1.03+.055*ease((f-B(42)-12)/70),.5,.5-.02*ease((f-B(42)-12)/70))
    for bt,n,rot,(ox,oy) in CARDS:
        u=(f-B(bt)+6)/9
        if u<=0: continue
        e=ease(u); s=1+.75*(1-e); r=rot+(1-e)*rot*2.2; al=smax(u*6); c=card_img(n,f); fl=max(0,1-(f-B(bt))/7) if f>=B(bt) else 0
        s*=1+.012*smax((f-B(bt))/60); at=(W/2+ox,H/2+oy+(1-e)*160)
        if n=='737': s=s*(1-z)+z*1.5; r*=1-z
        M=affine(c,s,.5,.5,r,(W,H),at); h,w=c.shape[:2]
        m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)/255*al
        sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),3+7*(1-e)),(W,H)); sh=np.roll(sh,int(16+60*(1-e)),0)
        im=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR if s>.95 else cv2.INTER_AREA).astype(np.float32); im+=(255-im)*fl*.55
        out=out*(1-.55*sh[...,None])*(1-m[...,None])+im*m[...,None]
    return np.clip(out,0,255).astype(np.uint8)

def shot_i(i,f,raw=False):
    s0,s=SHOTS[i]; s1=SHOTS[i+1][0] if i+1<len(SHOTS) else TOTAL; t=f-s0
    if s['k']=='p': u=t/(s1-s0); z=s['z'][0]+(s['z'][1]-s['z'][0])*u; c=[a+(b-a)*u for a,b in zip(*s['c'])]; return photo_view(s['src'],z,*c)
    if s['k']=='s': return strips(f)
    if s['k']=='c': return cards(f)
    x,sp=src_time(s['parts'],t); fr=frames(s['src']); fi=int(np.clip(round(x*FPS),0,len(fr)-1)); im=fr[fi]
    if sp>1.6: im=hblur(im,(sp-1.5)*20)
    if s['src']=='739': im=paint(im,fi)
    return trail(im,s['src'],fi) if s['src'] in FL else im

# ---------- transitions
def shift(im,dx,blur): im=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT); return hblur(hblur(im,blur),blur*.5)
def zblur(im,z,rot=0,amt=.12):
    n=5 if amt<.02 else 15; big=amt<.03
    if not big: im=cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA)            # it is blur anyway: half size, more samples
    h,w=im.shape[:2]; a=np.zeros(im.shape,np.float32)
    for j in range(n): q=j/(n-1)-.5; a+=cv2.warpAffine(im,affine(im,z*(1+amt*q),.5,.5,rot*(1+.35*q),(w,h)),(w,h),borderMode=cv2.BORDER_REFLECT)
    a=(a/n).astype(np.uint8); return a if big else cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
def ball_sprite(R,spin):
    """a pickleball, lit from above: sphere with 40 holes"""
    n=520; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype(np.float32); r2=x*x+y*y; z=np.sqrt(np.clip(1-r2,0,1)); P=np.stack([x,y,z],-1)
    c,s=np.cos(spin),np.sin(spin); c2,s2=np.cos(spin*.6+.4),np.sin(spin*.6+.4); Rm=np.float32([[c,0,s],[0,1,0],[-s,0,c]])@np.float32([[1,0,0],[0,c2,-s2],[0,s2,c2]])
    k=np.arange(40)+.5; ph=np.arccos(1-2*k/40); th=np.pi*(1+5**.5)*k; Q=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1).astype(np.float32)@Rm.T
    d=np.full((n,n),-1.,np.float32); 
    for q in Q[Q[:,2]>-.2]: d=np.maximum(d,P@q)
    hole=np.clip((d-.9855)/.0022,0,1); lip=np.clip((d-.9800)/.004,0,1)*(1-hole)
    lam=np.clip(P@np.float32([-.35,-.72,.60]),0,1); col=np.float32([206,232,48])*(.36+.74*lam)[...,None]+np.float32([255,255,190])*(np.clip(P@np.float32([-.25,-.62,.74]),0,1)**26*.42)[...,None]
    col=col*(1-.22*lip[...,None]); col=col*(1-hole[...,None])+hole[...,None]*np.float32([58,72,14])*(.5+.7*lam[...,None]); col*=(1-.45*np.clip(r2,0,1)**4)[...,None]
    return np.clip(col,0,255),np.clip((1-np.sqrt(r2))*n/2.2,0,1)
def ball_wipe(a,b,q,p0,p1):
    """q in -9..8 frames: the ball rushes in from p0, fills the lens at 0, leaves towards p1"""
    if q<0: u=((q+10)/10)**2.3; R=30+1500*u; c=np.array(p0)*(1-u)+np.array([W/2,H/2])*u; bg=a
    else: u=((q+1)/9)**1.25; R=1530+500*u; c=np.array([W/2,H/2])*(1-u)+np.array(p1)*u; bg=b
    col,al=ball_sprite(R,q*.16+1.0); n=col.shape[0]; k=2*R/n; M=np.float32([[k,0,c[0]-R],[0,k,c[1]-R]])
    im=cv2.warpAffine(col,M,(W,H),flags=cv2.INTER_LINEAR); m=cv2.warpAffine(al,M,(W,H),flags=cv2.INTER_LINEAR); bl=int(abs(u)*46)|1 if q<0 else 41
    im=cv2.blur(im,(bl,bl),borderType=cv2.BORDER_REPLICATE); m=cv2.blur(m,(bl,bl),borderType=cv2.BORDER_REPLICATE)
    m=m[...,None]; return np.clip(bg*(1-m)+np.minimum(im,255)*m if q>=0 or R<1100 else bg*(1-m)+im*m,0,255).astype(np.uint8)
BALL={B(4):((60,520),(-1750,-1500)),B(17):((1060,1300),(2900,-1300)),B(34):((540,-200),(540,3500))}
WHIP={B(8):1,B(19):1}; ZOOM={B(24):0,B(26):14}; HITS={B(12):(790,801),B(15):(520,640),B(20):(835,935)}; CUTZ=[B(5),B(6),B(10)]
def render(f):
    i=max(j for j,(s,_) in enumerate(SHOTS) if s<=f); im=None
    for c,(p0,p1) in BALL.items():
        if -9<=f-c<8: j=next(j for j,(s,_) in enumerate(SHOTS) if s==c); im=ball_wipe(shot_i(j-1,f) if f<c else None,shot_i(j,f) if f>=c else None,f-c,p0,p1)
    for c,d in WHIP.items():
        q=f-c
        if -5<=q<0: e=((q+6)/6)**2.2; im=shift(shot_i(i,f),-d*W*.55*e,20+230*e)
        elif 0<=q<7: e=(1-(q+1)/8)**2.4; im=shift(shot_i(i,f),d*W*.55*e,230*e)
    for c,r in ZOOM.items():
        q=f-c
        if -5<=q<0: e=((q+6)/6)**2; im=zblur(shot_i(i,f),1+1.1*e,r*e,.05+.22*e)
        elif 0<=q<7: e=(1-(q+1)/8)**2.2; im=zblur(shot_i(i,f),1+.55*e,-r*e,.20*e)
    if im is None: im=shot_i(i,f)
    for c in CUTZ:
        if 0<=f-c<7: e=(1-(f-c)/7)**2; im=zblur(im,1+.13*e,0,.05*e)
    for c,(hx,hy) in HITS.items():
        q=f-c
        if 0<=q<12:
            e=(1-q/12)**2; im=cv2.warpAffine(im,affine(im,1+.07*e,hx/W,hy/H,0,(W,H),(hx,hy)),(W,H),borderMode=cv2.BORDER_REFLECT); s=int(16*e)
            if s: im=np.dstack([cv2.warpAffine(im[...,c],np.float32([[1,0,o],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT) for c,o in ((0,s),(1,0),(2,-s))])
            x=im.astype(np.float32)*(1+.15*max(0,1-q/4)); m=np.zeros((H,W),np.float32); cv2.circle(m,(int(hx),int(hy)),int(24+300*ease(q/12)),1.,max(1,int(15*(1-q/12))),cv2.LINE_AA)
            x+=(255-x)*(cv2.GaussianBlur(m,(0,0),1.5)*.75*(1-q/12))[...,None]*np.float32([1,1,.7]); im=np.clip(x,0,255).astype(np.uint8)
    if B(16)<=f<B(30) or B(32)<=f<B(34):                                       # tiny pulse on every other beat, felt more than seen
        q=(f-B(12))%(2*BT); z=1+.016*max(0,1-q/9)**2; im=cv2.warpAffine(im,affine(im,z,.5,.5),(W,H),borderMode=cv2.BORDER_REFLECT) if z>1.001 else im
    return finish(im,f,TOTAL)

# ---------- sound
SR=48000
def filt(x,f,k): return sosfilt(butter(3,f,k,fs=SR,output='sos'),x,axis=0)
def clip(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'assets/footage/{n}.mp4','-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout
    x=filt(np.frombuffer(r,np.float32).reshape(-1,2).astype(float),210,'high'); return x*(.020/np.median(np.abs(x[int(.2*SR):]).mean(1)))
def audio():
    N=int(TOTAL/FPS*SR); amb=np.zeros((N,2)); hit=np.zeros((N,2)); C={n:clip(n) for n in '738 739 740 741 742 743 744 757'.split()}
    def lay(n,t,i0,i1,g=1,fi=.08,fo=.15):
        x=C[n][int(i0*SR):int(i1*SR)].copy()*g; a,b=int(fi*SR),int(fo*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; k=int(t*SR); x=x[:N-k]; amb[k:k+len(x)]+=x
    lay('739',0,0,3.0,1,.2,.4); lay('757',T(4)-.2,.05,2.4,.9,.3,.3); lay('740',T(8)-.1,1.65,3.1,.8); lay('743',T(10)-.1,1.72,4.0,1,.1,.5); lay('743',T(15)-.4,4.88,6.6,1,.4,.2)
    lay('742',T(17)-.012,.788,2.0,1,.004,.15); lay('741',T(19)-.1,1.18,3.8); lay('744',T(24)-.1,.1,2.4,.9,.2,.4); lay('744',T(26)+1.2-.4,2.35,3.95,1,.4,.3)
    lay('742',T(30)-.1,1.9,4.5,.9,.2,.4); lay('757',T(34)-.2,.05,3.8,.8,.3,.6); lay('738',T(38),2.6,5.1,.8,.3,.5); lay('757',T(41.5),.1,3.8,.8,.5,.5)
    def h(t,n,i,g,L=.20):
        x=filt(C[n][int((i-.008)*SR):int((i+L)*SR)],450,'high'); x=x/np.abs(x).max()*g; m=len(x); e=np.ones(m); e[:240]=np.linspace(0,1,240); q=m//2; e[-q:]=np.cos(np.linspace(0,np.pi/2,q))**2; k=int((t-.008)*SR); hit[k:k+m]+=x*e[:,None]
    HS=[(T0/FPS,'739',.742,.62),(T(12),'743',2.822,.88),(T(15),'742',.822,.62),(T(17),'742',.822,.72),(T(20),'743',2.822,.58),(T(22),'741',2.782,.42),(T(23)+.02,'741',3.302,.70)]
    for t,n,i,g in HS: h(t,n,i,g*(1 if t<T(1) else 1.5))
    m=wavfile.read('assets/audio/song2.wav')[1][:N].astype(float); fx=wavfile.read('assets/audio/fx2.wav')[1][:N]; duck=np.ones(N)
    for t,_,_,g in HS: k=int((t-.008)*SR); k-=int(.02*SR); L=int(.20*SR); duck[k:k+L]=np.minimum(duck[k:k+L],1-.62*np.interp(np.arange(L)/SR,[0,.015,.09,.20],[0,1,1,0]))
    fd=np.ones(N); o=int(.8*SR); fd[-o:]=np.cos(np.linspace(0,np.pi/2,o)); nat=(amb*.8+hit)*fd[:,None]; x=nat+m*.80*duck[:,None]+fx
    P=lambda a,t: abs(filt(a[int((t-.01)*SR):int((t+.06)*SR)].mean(1),900,'high')).max()
    print('hit over music dB',[int(round(20*np.log10(P(nat,t)/P(m*.80*duck[:,None],t)))) for t,*_ in HS])
    wavfile.write('assets/audio/mix2.wav',SR,np.float32(x)); print('amb %.1f music %.1f peak %.2f'%(20*np.log10(amb.std()*.8),20*np.log10(m.std()*.8),abs(x).max()))
if A.faces:                                                            # every frame of 738 around the sticker, drawn 60 % see-through
    fr=frames('738'); g=[]
    for fi in range(78,150):
        x,y,q=FACE738(fi); c=cover(fr[fi],x,y,q,alpha=.6); y,x=int(y),int(x); g.append(cv2.resize(c[y-190:y+190,x-190:x+190],(200,200),interpolation=cv2.INTER_AREA))
    Image.fromarray(np.vstack([np.hstack(g[k:k+12]) for k in range(0,72,12)])).save(f'{TMP}/faces.jpg',quality=88); sys.exit()
if A.still:
    L=[int(f) for f in A.still.split(',')]; ims=[cv2.resize(render(f),(300,533),interpolation=cv2.INTER_AREA) for f in L]
    for im,f in zip(ims,L): cv2.putText(im,f'{f} b{(f-T0)/BT:.1f}',(6,525),0,.5,(255,255,0),1,cv2.LINE_AA)
    while len(ims)%8: ims.append(np.zeros_like(ims[0]))
    Image.fromarray(np.vstack([np.hstack(ims[k:k+8]) for k in range(0,len(ims),8)])).save(f'{TMP}/still2.jpg',quality=88); sys.exit()
if A.part is not None:
    cv2.setNumThreads(1)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','19','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',f'{TMP}/v2part{A.part}.mp4'],stdin=subprocess.PIPE)
    for f in range(TOTAL*A.part//A.jobs,TOTAL*(A.part+1)//A.jobs): p.stdin.write(render(f).tobytes())
    p.stdin.close(); sys.exit(p.wait())
ps=[] if A.audio_only else [subprocess.Popen([sys.executable,'tools/edit2.py','--part',str(k),'--jobs',str(A.jobs)]) for k in range(A.jobs)]
audio(); assert all(p.wait()==0 for p in ps); v=f'{TMP}/video2.mp4'
if ps:
    open(f'{TMP}/parts2.txt','w').write(''.join(f"file 'v2part{k}.mp4'\n" for k in range(A.jobs))); subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{TMP}/parts2.txt','-c','copy',v],check=True)
r=subprocess.run(['ffmpeg','-hide_banner','-i','assets/audio/mix2.wav','-af','loudnorm=I=-14:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; g=-14-float(json.loads(r[r.rindex('{'):r.rindex('}')+1])['input_i'])
subprocess.run(['ffmpeg','-y','-v','error','-i',v,'-i','assets/audio/mix2.wav','-c:v','copy','-af',f'volume={g:.2f}dB,alimiter=limit=0.82:attack=2:release=60:level=0','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',A.out],check=True); print(A.out,'gain %.1f'%g)
