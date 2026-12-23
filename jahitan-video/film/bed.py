"""python bed.py bed.wav : synthesised music and foley for the full film, timed to the voiceover (no samples, no licences)"""
import sys,wave,numpy as np
R=48000;D=37.125;N=int(R*D);g=np.random.default_rng(4);mix=np.zeros((N,2));T=np.arange(N)/R
tt=lambda d:np.arange(int(R*d))/R; nz=lambda x:x/np.abs(x).max()
def add(x,at,v=1,pan=0):
    i=int(at*R); x=x[:max(0,N-i)]; a=(pan+1)*np.pi/4; mix[i:i+len(x),0]+=x*v*np.cos(a)*1.41; mix[i:i+len(x),1]+=x*v*np.sin(a)*1.41
def band(x,lo,hi): F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(F*np.sqrt(1/(1+(lo/np.maximum(f,1))**6)/(1+(f/hi)**6)),len(x))
ns=lambda d,lo,hi:nz(band(g.standard_normal(int(R*d)),lo,hi))
whoosh=lambda d,lo,hi:ns(d,lo,hi)*np.sin(np.pi*(tt(d)/d)**1.6)**2
def chop(p=1): t=tt(.4);return nz(np.sin(2*np.pi*(62*t+1.5*(1-np.exp(-t*30))))*np.exp(-t*15)+ns(.4,700*p,3200)*np.exp(-t*48)*.8+ns(.4,180,520)*np.exp(-t*24)*.7)
boom=lambda d=1.6:np.sin(2*np.pi*(36*tt(d)+5*(1-np.exp(-tt(d)*9))))*np.exp(-tt(d)*3.2)
bell=lambda f,d=1.8:sum(a*np.sin(2*np.pi*f*r*tt(d))*np.exp(-tt(d)*k) for r,a,k in((1,1,2.6),(2.01,.45,4),(3.02,.2,6),(5.4,.08,9)))
tick=lambda f=2400:np.sin(2*np.pi*f*tt(.05))*np.exp(-tt(.05)*130)+.5*ns(.05,2000,9000)*np.exp(-tt(.05)*200)
beat=lambda v=1:v*np.sin(2*np.pi*(46*tt(.34)+3.2*(1-np.exp(-tt(.34)*26))))*np.exp(-tt(.34)*15)
def pad(fs,a,b,v,att=.8):
    t=tt(b-a);x=sum(w*np.sin(2*np.pi*f*h*(1+d)*t+g.uniform(0,6.28)) for f in fs for d in(-.0035,0,.004) for h,w in((1,1),(2,.34),(3,.16),(4,.07))); add(x*np.minimum(t/att,1)*np.minimum((b-a-t)/.9,1)*(1+.15*np.sin(np.pi*t))/len(fs)/4,a,v)
# stall at night: crickets and air, opening and ending
cr=sum(np.sin(2*np.pi*f*T)*(np.sin(2*np.pi*r*T+q)>.35)*(.5+.5*np.sin(2*np.pi*.7*T+q)) for f,r,q in((4310,17,0),(4720,21,2),(3890,14,4))); cr=np.convolve(cr,np.hanning(60)/30,'same')
am=(ns(D,90,480)*.09+cr*.010)*np.interp(T,[0,4.75,4.9,7.6,32.5,32.8,36.6,D],[1,1,.12,0,0,1,1,.6]); add(am,0)
# music
pad([110,164.8,220],0,4.6,.10,.3); pad([55,82.4,110,130.8],4.8,11.8,.20,.05); pad([43.65,87.3,130.8,164.8],11.2,18.6,.18); pad([49,98,146.8,185],18.0,22.9,.18); pad([65.4,130.8,196,246.9,329.6],22.3,27.6,.20,.9); pad([55,110,164.8,196,261.6],27.0,32.7,.18); pad([65.4,130.8,196,261.6,329.6],32.3,D,.18,.5)
for i in range(75):
    at=9.0+i*.3125; t=tt(.2); f=[110,110,164.8,110][i%4]*(1 if at<22.6 else 1.189); add(np.sin(2*np.pi*f*t)*np.exp(-t*26)+.2*ns(.2,3000,9000)*np.exp(-t*90),at,.055,.3*(-1)**i)
# opening
for h in(1.55,2.5): add(whoosh(.26,500,3500),h-.24,.24,-.3); add(chop(),h,.66)
add(whoosh(.26,500,3500),4.18,.26,-.3); add(chop(1.2),4.42,.6); t=tt(.42); add(ns(.42,2600,8500)*np.exp(-((t-.13)/.1)**2),4.46,.28,.2)
add(boom(1.8),4.82,.70); add(ns(.12,1500,6000)*np.exp(-tt(.12)*60),4.82,.25)
for h in(5.35,6.05,6.7,7.3,8.05,8.85): add(beat(),h,.50); add(beat(.65),h+.17,.50)
u=tt(1.4)/1.4; add(ns(1.4,120,1300)*u**2.6*np.minimum(1,(1-u)*14),6.42,.34); add(boom(1.4),7.84,.42)
# inside the skin
for k,at in enumerate((9.75,10.05,10.85)): add(tick(1700+250*k),at,.20,.5)
add(whoosh(1.1,900,6000),11.65,.18,-.5)
for f,v in((3120,.5),(4710,.35),(6890,.2)): t=tt(1.1); add(np.sin(2*np.pi*f*t)*np.exp(-t*5)*np.minimum(t/.02,1),12.55,.20*v,-.4)
for at,p in((14.45,-.6),(15.6,-.1),(16.1,.1),(16.78,.6)): t=tt(.14); add(np.sin(2*np.pi*(150*t-260*t*t))*np.exp(-t*34)+.35*ns(.14,500,3000)*np.exp(-t*45),at,.42,p)
t=tt(3.0); add(ns(3.0,1500,5200)*np.minimum(t/.4,1)*(1-t/3)*(.6+.4*np.sin(2*np.pi*30*t)),14.7,.055)
add(tick(3600),18.24,.40,.3); add(tick(2900),18.30,.45,.3); add(whoosh(.6,700,7000),18.15,.22,-.2)
t=tt(.8); add(np.sin(2*np.pi*(240*t+330*t*t))*t/.8*.35+ns(.8,1200,6000)*(t/.8)**2*(.5+.5*np.sin(2*np.pi*46*t)),18.85,.12); add(boom(1.4),19.7,.42)
for k,at in enumerate((19.65,19.85,20.12,20.38,20.64)): add(tick(1500),at,.26,-.35); add(bell([392,440,493.9,587.3,659.3][k],.8),at,.06,-.3+.15*k)
for k in range(26): add(bell([1046.5,1318.5,1568,1975.5,2093][g.integers(5)],.9),22.8+k*.10+g.uniform(0,.04),.016+.01*g.random(),g.uniform(-.8,.8))
for k in range(9): add(tick(1300+60*k),23.45+k*.26,.12,-.4)
for k in range(5): add(tick(3300-120*k),26.42+.14*k,.30,-.4+.2*k); add(whoosh(.35,1200,7000),26.5+.14*k,.12,-.4+.2*k)
add(whoosh(.6,300,2500),28.0,.16)
t=tt(1.75); add(np.sin(2*np.pi*(180*t+75*t*t))*.5*np.minimum(t/.2,1)*(1-(t/1.75)**8),29.6,.05); add(bell(523.25,1.6),31.35,.13); add(bell(784,1.4),31.40,.08,.3); add(boom(1.3),31.35,.36)
# ending: clean split, flesh, small rise
add(whoosh(.5,300,3000),32.4,.22); c=32.625+1.28; add(whoosh(.26,500,3500),c-.24,.26,-.3); add(chop(.9),c,.70)
for k in range(16): add(ns(.03,900,5000)*np.exp(-tt(.03)*120),c+.03+.42*(k/16)**1.3+g.uniform(0,.01),.30*(1-k/20),g.uniform(-.4,.4))
add(whoosh(.45,600,4000),35.05,.18,.4); [add(bell(f,1.7),35.55+.05*k,.07,-.2+.2*k) for k,f in enumerate((523.25,659.3,784))]
F=np.fft.rfft(mix,2*N,axis=0); m=int(R*1.2); ir=g.standard_normal((m,2))*np.exp(-np.arange(m)/R*5.5)[:,None]; ir=np.stack([band(ir[:,c],250,5000) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); mix+=.14*np.fft.irfft(F*np.fft.rfft(ir,2*N,axis=0),2*N,axis=0)[:N]
mix=np.tanh(mix*1.1)*.9; mix*=np.interp(T,[0,.02,D-.18,D],[0,1,1,0])[:,None]
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
