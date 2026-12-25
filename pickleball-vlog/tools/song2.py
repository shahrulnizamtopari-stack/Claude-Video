"""v2 music: "Love Train" (Loyalty Freak Music, CC0, 120 BPM) from bar 5, its drop on edit beat 12, plus our own drums
and transition sounds. Writes assets/audio/song2.wav and fx2.wav"""
import numpy as np, subprocess, os
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); SR=48000; T0=22/30; b=.5; DUR=(22+46*15+14)/30; N=int(DUR*SR)
rng=np.random.default_rng(3); t=np.arange(N)/SR; at=lambda k:T0+k*b
def filt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/audio/love-train-src.mp3','-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
lo=np.abs(filt(x.mean(1),[60,3000],'band')); off=[]                      # grid offset from the chord stabs
for bar in range(4,12):
    i=int((bar*2-.08)*SR); w=np.convolve(lo[i:i+int(.2*SR)],np.ones(96)/96,'same'); off.append(np.argmax(w>.3*w.max())/SR-.08)
ph=float(np.median(off)); print('stab offsets ms',[round(o*1000) for o in off])
i=int((10+ph-T0)*SR); s=x[i:i+N].copy()
s=s+filt(s,2200,'high',1)*1.3-filt(s,130,'low')*.25
k0=int(at(0)*SR); e=np.zeros(N); e[k0-300:]=1; s*=e[:,None]; s[:int(at(12)*SR)]*=1.7                # the intro stabs are quiet in the original
dr=np.zeros((N,2)); fx=np.zeros((N,2))
def put(B,y,k,g,pan=0,tm=None):
    i=int((at(k) if tm is None else tm)*SR); y=y[:max(0,N-i)]; B[i:i+len(y),0]+=y*g*(1-max(0,pan)); B[i:i+len(y),1]+=y*g*(1+min(0,pan))
def env(d): return np.arange(int(d*SR))/SR
def kick(v=1): q=env(.3); y=np.sin(2*np.pi*np.cumsum(52+130*np.exp(-q*42))/SR)*np.exp(-q*11); y[:150]+=rng.normal(0,.25,150)*np.linspace(1,0,150); return np.tanh(y*1.7)*v
def clap(v=1):
    q=env(.26); n=filt(rng.normal(0,1,len(q)),[1000,7500],'band'); e=np.exp(-q*20)*.9
    for d in(0,.011,.022): e+=(q>=d)*np.exp(-np.clip(q-d,0,1)*170)*.8
    return n*e*v
def hat(v=1,o=0): q=env(.2 if o else .05); return filt(rng.normal(0,1,len(q)),7000,'high')*np.exp(-q*(20 if o else 85))*v
def shk(v=1): q=env(.08); return filt(rng.normal(0,1,len(q)),[5000,10000],'band')*np.sin(np.pi*q/.08)**2*v
duck=np.ones(N)
def K(k,v=1):
    put(dr,kick(v),k,.55); j=int(at(k)*SR); L=int(.2*SR); duck[j:j+L]=np.minimum(duck[j:j+L],1-.45*v*(1-np.linspace(0,1,L)))
for k in range(4,12):
    for q in range(4): put(dr,shk([.5,.3,.7,.3][q]),k+q/4,.20,-.3)
    if k%2: put(dr,clap(.6),k,.20)
for q in range(4): put(dr,clap(.35+.18*q),11+q/4,.22)                       # little fill into the drop
for k in range(12,42):
    full=k<34; K(k,1 if full or k%2==0 else 0) if (full or k%2==0) else None
    if k%2: put(dr,clap(1 if full else .7),k,.30)
    put(dr,hat(.8 if full else .5,1),k+.5,.16,.25)
    if full:
        for q in range(4): put(dr,hat([.5,.3,.0,.35][q]),k+q/4,.13,.25); put(dr,shk([.4,.3,.6,.3][q]),k+q/4,.16,-.3)
        if k%4==3: K(k+.75,.55)
K(42,1); K(44,.7)
q=env(1.0); put(fx,filt(rng.normal(0,1,len(q)),[1200,8000],'band')*(q/1.0)**3,0,.13,0,at(12)-1.0)
q=env(1.6); put(fx,filt(rng.normal(0,1,len(q)),4000,'high')*np.exp(-q*3.2),12,.09)
def whoosh(k,d=.4,g=.10,f=(350,3500)):
    q=np.linspace(0,1,int(d*SR)); put(fx,filt(rng.normal(0,1,len(q)),list(f),'band')*np.sin(np.pi*q**1.4)**3,0,g,0,at(k)-d*.6)
for k in (4,17,34): whoosh(k,.5,.15,(200,2600))                              # ball flies through the lens
for k in (8,19,24,26): whoosh(k)
for k in (30,31,32): whoosh(k,.28,.08,(600,4500))
def card(k):
    q=env(.12); put(fx,filt(rng.normal(0,1,len(q)),[180,1800],'band')*np.exp(-q*45),k,.30); 
    for d in(.0,.045): c=env(.02); put(fx,filt(rng.normal(0,1,len(c)),3500,'high')*np.exp(-c*260),0,.16,0,at(k)+.05+d)   # shutter
for k in (5,34,36,38,40): card(k)
s*=duck[:,None]; m=s*1.0+dr; m=np.tanh(m*1.25)*.72
fo=np.where(t>at(43),np.cos(np.clip((t-at(43))/(DUR-at(43)),0,1)*np.pi/2)**1.2,1); m*=fo[:,None]; fx*=fo[:,None]
wavfile.write('assets/audio/song2.wav',SR,np.float32(m)); wavfile.write('assets/audio/fx2.wav',SR,np.float32(fx)); print('peak',abs(m).max().round(2),[int(round(20*np.log10(m[int(at(k)*SR):int(at(k+4)*SR)].std()))) for k in range(0,44,4)])
