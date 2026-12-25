"""Original lo-fi bed for the pickleball vlog, 100 BPM (1 beat = 18 frames at 30 fps).
Beat 0 = the first ball hit (T0); the drop is on beat 12 = the serve hit. Writes assets/audio/music.wav"""
import numpy as np, os
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; BEAT=.6; T0=22/30; DUR=T0+40*BEAT+1.2
N=int(DUR*SR); rng=np.random.default_rng(7)
root=os.path.join(os.path.dirname(__file__),'..')
def bus(): return np.zeros((N,2))
def at(b): return T0+b*BEAT
def swing(b):                       # 16th-note swing: push the off 16ths late
    q=round(b*4); return b+(.055 if q%2 else 0)
def put(B,x,b,g=1,pan=0,t=None):
    i=int((at(swing(b)) if t is None else t)*SR)
    if i<0 or i>=N: return
    x=x[:N-i]; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
    B[i:i+len(x),0]+=x*g*l*1.414; B[i:i+len(x),1]+=x*g*r*1.414
def filt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
hz=lambda m:440*2**((m-69)/12)
def rhodes(m,d,v=.7):
    t=np.arange(int((d+.5)*SR))/SR; f=hz(m)
    I=v*2.1*np.exp(-t*2.4)+.2
    x=np.sin(2*np.pi*f*t+I*np.sin(2*np.pi*f*t))
    x+=.16*v*np.exp(-t*11)*np.sin(2*np.pi*f*14*t)*(f<700)        # tine
    x+=.35*np.sin(2*np.pi*f*1.003*t)
    e=np.exp(-t*(.9+f/900))*np.minimum(1,t/.004)
    e*=np.where(t<d,1,np.exp(-(t-d)*9))
    return x*e*v
def pluck(m,d,v=.6):                # nylon-guitar style Karplus-Strong
    P=SR/hz(m); n=int((d+.9)*SR); L=int(P); buf=filt(rng.uniform(-1,1,L*3),3200,'low')[L:L*2]
    out=np.zeros(n); 
    for i in range(0,n,L):
        seg=buf[:min(L,n-i)]; out[i:i+len(seg)]=seg
        buf=.5*(buf+np.roll(buf,1))*.994
    t=np.arange(n)/SR; r=(L+.5)/P   # resample for exact pitch
    out=np.interp(np.arange(n)*r,np.arange(n),out)
    return out*np.where(t<d,1,np.exp(-(t-d)*7))*v*1.5
def bass(m,d,v=.8):
    t=np.arange(int((d+.06)*SR))/SR; f=hz(m)
    x=np.sin(2*np.pi*f*t)+.28*np.sin(4*np.pi*f*t)*np.exp(-t*5)+.10*np.sin(6*np.pi*f*t)*np.exp(-t*9)
    return np.tanh(x*1.2)*np.minimum(1,t/.006)*np.where(t<d,1,np.exp(-(t-d)*70))*np.exp(-t*.9)*v
def kick(v=1):
    t=np.arange(int(.32*SR))/SR; ph=2*np.pi*np.cumsum(50+95*np.exp(-t*38))/SR
    x=np.sin(ph)*np.exp(-t*12); x[:200]+=rng.normal(0,.12,200)*np.linspace(1,0,200)
    return np.tanh(x*1.5)*v
def snare(v=1):
    t=np.arange(int(.28*SR))/SR; n=filt(rng.normal(0,1,len(t)),[900,6500],'band')
    return (n*np.exp(-t*19)*.8+np.sin(2*np.pi*188*t)*np.exp(-t*26)*.55+np.sin(2*np.pi*1650*t)*np.exp(-t*90)*.2)*v
def hat(v=1,o=False):
    t=np.arange(int((.22 if o else .06)*SR))/SR
    return filt(rng.normal(0,1,len(t)),6500,'high')*np.exp(-t*(17 if o else 75))*v
def shaker(v=1):
    t=np.arange(int(.09*SR))/SR
    return filt(rng.normal(0,1,len(t)),[4200,9000],'band')*np.sin(np.pi*np.minimum(1,t/.09))**2*v
keys,gtr,bs,dr=bus(),bus(),bus(),bus()
# F major, one chord per bar: Fmaj9  Em7  Dm9  Cmaj9 (last bars resolve on Fmaj9)
CH={'F':(41,[57,60,64,67]),'E':(40,[55,59,62,67]),'D':(38,[57,60,64,65]),'C':(36,[55,59,62,64]),
    'B':(34,[57,60,62,65]),'c':(36,[58,60,64,67])}
PR=['F','E','D','C','F','E','D','C','B','F']
for bar,c in enumerate(PR):
    b=bar*4; r,v=CH[c]; end=bar==9
    hits=[(0,1.35,.72),(1.5,.45,.45),(2.5,1.2,.58)] if not end else [(0,5,.7)]
    if bar in(0,8): hits=[(0,3.6,.66)]
    for hb,d,vel in hits:
        for k,m in enumerate(v):
            put(keys,rhodes(m,d*BEAT,vel*(1-.05*k)),0,.17,(-.35+.23*k),t=at(swing(b+hb))+k*.011+rng.uniform(0,.006))
    if 1<=bar<=8 and bar!=2 or bar==2:
        pat=[(0,.9,0),(1.5,.4,0),(2,.45,12),(2.75,.55,7),(3.5,.4,0)]
        if bar in(1,8): pat=[(0,1.4,0),(2.5,1,0)]
        if bar==2: pat=[(0,1.4,0)]
        for hb,d,iv in pat:
            n=r+iv-(0 if r+iv<53 else 12); put(bs,bass(n,d*BEAT,.8 if hb==0 else .62),b+hb,.36)
    if end: put(bs,bass(r-0,2.6,.7),b,.32)
# guitar hook: sparse in intro, full after the drop
H=[(0,72),(.5,76),(1,79),(1.75,76),(2.5,74),(3.25,72)],[(0,71),(.75,74),(1.5,79),(2.5,74),(3,71)],[(0,69),(.5,72),(1,76),(1.75,77),(2.5,76),(3.25,72)],[(0,74),(.75,71),(1.5,67),(2.5,71),(3,74),(3.5,76)]
for bar in range(3,7):
    for k,(hb,m) in enumerate(H[(bar-0)%4 if bar!=3 else 3]): put(gtr,pluck(m,.5,.62+.1*(hb==0)),bar*4+hb,.30,.32)
for b,m in [(1,72),(2.5,76),(3.25,79),(5,79),(6.5,74),(8,77),(8.75,76)]: put(gtr,pluck(m,.7,.5),b,.24,.32)
for b,m in [(28,72),(29.5,76),(31,74),(32,74),(33.5,77),(35,76),(36,79),(37,76),(38,72)]: put(gtr,pluck(m,.9,.5),b,.24,.32)
# drums
for bar in range(10):
    b=bar*4
    if bar==0:
        for q in range(4): put(dr,shaker(.5),b+q+.5,.16,-.3)
    if bar==1:
        for q in range(8): put(dr,hat(.6 if q%2 else .4),b+q/2,.11,.25)
        put(dr,kick(.8),b,.42); put(dr,snare(.5),b+2,.22); put(dr,kick(.6),b+2.5,.36)
    if bar==2:                                  # build, then a breath before the serve
        put(dr,kick(.8),b,.42)
        for q in range(4): put(dr,hat(.5),b+q/2,.10,.25)
    if 3<=bar<=6:
        for k,v in [(0,1),(1.75,.6),(2.5,.85)]+([(3.75,.5)] if bar%2 else []): put(dr,kick(v),b+k,.52)
        for s in (1,3): put(dr,snare(.9),b+s,.33,0,t=at(b+s)+.012)
        for q in range(16): put(dr,hat([.75,.28,.55,.32][q%4]*rng.uniform(.85,1.1)),b+q/4,.13,.25)
        for q in range(8): put(dr,shaker(.6),b+q/2+.25,.12,-.35)
        put(dr,hat(.5,True),b+3.5,.10,.25)
    if bar in(7,8):
        for k,v in [(0,.7),(2.5,.5)]: put(dr,kick(v),b+k,.40)
        for s in (1,3): put(dr,snare(.4),b+s,.20,0,t=at(b+s)+.015)
        for q in range(8): put(dr,shaker(.5),b+q/2,.12,-.3)
# reverse swell into the drop, soft crash on it
t=np.arange(int(1.2*SR))/SR; sw=filt(rng.normal(0,1,len(t)),[1500,7000],'band')*(t/1.2)**3
put(dr,sw,0,.10,0,t=at(12)-1.2)
t=np.arange(int(1.8*SR))/SR; put(dr,filt(rng.normal(0,1,len(t)),4500,'high')*np.exp(-t*3),12,.07)
# shaping
tt=np.arange(N)/SR
trem=1+.13*np.sin(2*np.pi*4.2*tt); keys[:,0]*=trem; keys[:,1]*=2-trem
duck=np.ones(N)
for bar in range(3,7):
    for k in (0,1.75,2.5):
        i=int(at(swing(bar*4+k))*SR); L=int(.26*SR); duck[i:i+L]=np.minimum(duck[i:i+L],.62+.38*np.linspace(0,1,L)**.7)
keys*=duck[:,None]; bs*=(.4+.6*duck)[:,None]
keys=filt(keys,5200,'low'); keys=filt(keys,110,'high'); gtr=filt(filt(gtr,7500,'low'),180,'high')
ir_t=np.arange(int(1.6*SR))/SR
def rev(x,g):
    o=np.zeros_like(x); s=x.mean(1)
    for c in (0,1):
        ir=filt(rng.normal(0,1,len(ir_t)),[250,4200],'band')*np.exp(-ir_t*4.2); ir/=np.sqrt((ir**2).sum())
        o[:,c]=fftconvolve(s,ir)[:N]
    return o*g
top=filt(dr,1500,'high')*.9
mix=keys*1.1+gtr*1.6+bs*.62+filt(dr,12500,'low')*.9+top+rev(keys,.20)+rev(gtr,.32)+rev(dr,.05)
# tape wow + vinyl dust
w=tt+.0007*np.sin(2*np.pi*.55*tt)+.00012*np.sin(2*np.pi*6.1*tt)
mix=np.stack([np.interp(w,tt,mix[:,c]) for c in(0,1)],1)
dust=np.zeros(N); p=rng.integers(0,N-1,int(DUR*13)); dust[p]=rng.uniform(-1,1,len(p))**3
mix+=(filt(dust,[900,6000],'band')*.35+filt(rng.normal(0,1,N),[400,5000],'band')*.0022)[:,None]
mix=np.tanh(mix*1.5)/1.5
i0=int(T0*SR); fade=np.ones(N); fade[:i0]=np.linspace(.0,.5,i0)**2           # only dust before the first hit
o0,o1=int((at(38))*SR),N; fade[o0:]=np.cos(np.linspace(0,np.pi/2,N-o0))**1.4
mix*=fade[:,None]; mix*=.8/abs(mix).max()
wavfile.write(os.path.join(root,'assets/audio/music.wav'),SR,(mix*32767).astype(np.int16)); print('music %.2fs'%DUR)
