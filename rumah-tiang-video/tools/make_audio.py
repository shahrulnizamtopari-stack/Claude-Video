# python3 tools/make_audio.py voice.wav out.wav  : voice + code-made rain, river, wind, knocks, drips, birds, thunder. No music.
import sys, numpy as np, soundfile as sf, re, subprocess
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import uniform_filter1d
SR=48000; root=__file__.rsplit('/',2)[0]; T=open(root+'/assets/timing.js').read(); END=float(re.search(r'END = ([\d.]+)',T)[1]); C=eval(re.search(r'CUTS = (\[.*?\])',T)[1]); N=int(END*SR); r=np.random.default_rng(7); t=np.arange(N)/SR
bp=lambda x,a,b,o=2: sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,f,o=2: sosfilt(butter(o,f,'low',fs=SR,output='sos'),x); hp=lambda x,f,o=2: sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def env(lv,ramp=.12):   # level for each shot
    e=np.zeros(N)
    for i,c in enumerate(C): e[int(c*SR):int((C[i+1] if i+1<len(C) else END)*SR)]=lv[i]
    return uniform_filter1d(e,int(ramp*SR),mode="nearest")
def noise(): x=r.standard_normal((N,2)); return x
st=lambda f:np.stack([f(noise()[:,0]),f(noise()[:,1])],1); nrm=lambda x:x/np.sqrt(np.mean(x**2)); db=lambda d:10**(d/20)
#      1    2    3    4    5    6    7    8    9   10   11   12   13   14   15   16   17   18   19   20   21   22   23   24
rain=[.45, .75, .9, .7, .9, .7, .6, .35, .6, 1.15, .6, .3, 1, .08, 0, 0, 0, 1, .5, 1, 1, .9, .5, .95]
mute=[0,   .7,  0,  0,  0,  0,  .3, 0,   0,  0,    .9, 0,  0, 0,   0, 0, 0, .7, 0, 0, 0, .1, 1, 0]
river=[.3, 1, 1, .4, .9, .25, .2, .1, .2, .1, .1, .1, .3, .15, .1, .1, .1, .2, .1, .2, 1, .8, .25, .8]
wind=[.2,  .2, .2, .2, .2, .1, .1, .1, .1, .4, .2, .2, .3, .1, .05, .1, .5, 1.3, .6, 1.2, .6, .4, .2, .5]
day=[0]*13+[.8,.9,1,1]+[0]*7; night=[0]*20+[.6,.5,.55,.7]
R=nrm(st(lambda x:hp(x,900,1)*.35+bp(x,1800,7500)))
for ch in (0,1):   # single heavy drops on leaves and roof
    k=np.zeros(N); i=r.integers(0,N,9000); k[i]=r.uniform(.2,1,9000)**3; R[:,ch]+=1.6*nrm(bp(k,1200,5200))*.5
Rm=nrm(st(lambda x:bp(x,180,1100))); m=env(mute); e=env(rain); mix=(R*(1-m)[:,None]*db(-37)+Rm*(.25+.75*m)[:,None]*db(-36))*e[:,None]
mod=lambda f,s:.65+.35*np.sin(t*f*6.283+s)*np.sin(t*f*.37*6.283+2*s); mix+=nrm(st(lambda x:bp(x,140,900)))*(env(river)*mod(.7,1))[:,None]*db(-36)
g=nrm(st(lambda x:bp(x,160,620,1))); mix+=g*(env(wind)*mod(.33,0)**2)[:,None]*db(-33)
def put(x,at,d,pan=0):
    i=int(at*SR); x=x[:max(0,N-i)]*db(d); mix[i:i+len(x),0]+=x*(1-.5*max(0,pan)); mix[i:i+len(x),1]+=x*(1+.5*min(0,pan))
def tone(fs,dec,L=.35,click=.3): q=np.arange(int(L*SR))/SR; x=sum(a*np.sin(6.283*f*q)*np.exp(-q*d) for f,a,d in zip(fs,(1,.6,.35),(dec,dec*1.4,dec*2))); x+=click*lp(r.standard_normal(len(q)),3500)*np.exp(-q*220); return x/np.abs(x).max()
knock=lambda p=1:tone([190*p,410*p,760*p],32); thud=lambda:tone([72,128,210],20,.5,.5); stone=lambda:tone([310,960,1740],26,.4,.8)
def drip(): q=np.arange(int(.16*SR))/SR; f=r.uniform(900,1500); return np.sin(6.283*(f*q+f*3.2*q*q))*np.exp(-q*42)
def rustle(L=.4): q=np.arange(int(L*SR))/SR; x=bp(r.standard_normal(len(q)),1800,8000)*np.sin(np.pi*q/L)**.7*(.6+.4*np.sin(q*90)); return x/np.abs(x).max()
def creak(L=.8,f0=170): q=np.arange(int(L*SR))/SR; ph=np.cumsum(f0*(1+.35*np.sin(q*5)+.1*r.standard_normal(len(q))))/SR; x=bp(((ph%1)**6)*np.sin(np.pi*q/L),250,2600); return x/np.abs(x).max()
def thunder(L=4.5): q=np.arange(int(L*SR))/SR; x=lp(r.standard_normal(len(q)),170,2)*np.exp(-q*.95)*(1-np.exp(-q*14))*(1+.8*np.sin(q*9+1)*np.sin(q*3.1)); x+=.25*bp(r.standard_normal(len(q)),300,1800)*np.exp(-q*7); return x/np.abs(x).max()
c=lambda n:C[n-1]
for k in (1.42,): put(knock(.8),k,-17,-.3); 
for k in range(3): put(knock(1+.05*k),1.55+.45+k*.9,-23,-.3)
put(creak(1.3,120),c(4)+.15,-25,-.3); put(thud(),c(4)+1.95,-15); put(knock(.7),c(4)+2.0,-20)
put(creak(.9,95),c(7)+.75,-20); put(thud(),c(7)+1.25,-20)
put(rustle(1.2),c(8)+.2,-36); put(stone(),c(8)+1.5,-18,-.3); put(thud(),c(8)+1.8,-17)
for k in np.arange(0,1.55,.2): put(drip(),c(11)+k+r.uniform(0,.06),-19+r.uniform(-4,2),r.uniform(-.6,.6))
for b in range(6):
    q=c(12)+(b+.4)/1.55
    if q<c(13)-.2: put(rustle(.35),q-.15,-24,.3); put(knock(1.3),q+.12,-27,.3)
put(knock(.9),c(16)+.73,-19); put(rustle(.7),c(16)+.85,-32); put(knock(.65),c(16)+1.6,-16,.4)
for k in range(7):
    q=c(19)+(k-.2+1)/6*2.1
    if q<c(20)-.05: put(knock(1.5+.06*k),q,-20,(-1)**k*.3)
for q,d in ((c(18)+1.0,-9),(c(18)+2.7,-13),(c(21)+.55,-13),(c(24)+1.9,-11)): put(thunder(),q+.12,d-3)
B=np.zeros((N,2))   # day birds, night crickets + frogs
for k in range(34):
    q=r.uniform(c(14),c(18)-.4); f=r.uniform(2300,4200); n=r.integers(2,5); pan=r.uniform(-1,1)
    for j in range(n):
        L=int(.075*SR); z=np.arange(L)/SR; x=np.sin(6.283*(f*z+r.uniform(-9000,9000)*z*z))*np.sin(np.pi*z/.075)**2*r.uniform(.3,1); i=int((q+j*.11)*SR)
        if i+L<N: B[i:i+L,0]+=x*(1-pan)/2; B[i:i+L,1]+=x*(1+pan)/2
mix+=B*env(day)[:,None]*db(-27); cic=bp(r.standard_normal(N),4200,6500)*(.6+.4*np.sin(t*6.283*38)); mix+=(nrm(cic)*env(day,.5)*db(-45))[:,None]
cr=np.sin(6.283*4350*t)*(np.sin(6.283*29*t)>0)*((t*1.7)%1<.45); mix+=(lp(cr,7000)*env(night,.4)*db(-45))[:,None]
fr=sum(np.sin(6.283*f*t)*a for f,a in((420,1),(840,.6),(1260,.3)))*(np.sin(6.283*21*t)>.1)*((t*.9+.3)%1<.22); mix[:,0]+=lp(fr,2500)*env(night,.4)*db(-40); mix[:,1]+=lp(np.roll(fr,9000),2500)*env(night,.4)*db(-44)
v,s=sf.read(sys.argv[1]); v=resample_poly(v,SR,s); v=hp(v,70); V=np.zeros(N); V[:len(v)]=v; a=np.sqrt(lp(V**2,4).clip(0)); duck=1-.35*np.clip(a/.06,0,1); tail=np.interp(t,[62.4,63.6,65.3,END],[1,2.1,2.1,0]); out=V[:,None]*1.35+1.3*mix*(duck*tail)[:,None]*np.interp(t,[0,.15],[.2,1])[:,None]
sf.write(sys.argv[2]+'.raw.wav',out*.6,SR,subtype='FLOAT'); sf.write(sys.argv[2]+'.amb.wav',mix*(duck*tail)[:,None],SR,subtype='FLOAT')
j=subprocess.run(['ffmpeg','-hide_banner','-i',sys.argv[2]+'.raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.search(r'input_i" : "([-\d.]+)',j)[1]); print('before',I)
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[2]+'.raw.wav','-af',f'volume={-13.7-I}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=0,aresample=48000','-c:a','pcm_s16le',sys.argv[2]],check=True)
