"""python sfx.py out.wav : synthesised sound for the 7 s opening (no samples, no licences)"""
import numpy as np,sys,wave
R=48000;N=R*7;L=np.zeros((N,2));g=np.random.default_rng(4);T=np.arange(N)/R
def bp(x,lo,hi): F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(F*np.exp(-(np.maximum(0,lo-f)/(lo*.3+1))**2)*np.exp(-(np.maximum(0,f-hi)/(hi*.3))**2),len(x))
def add(x,t,v=1,pan=0):
    i=int(t*R);x=x[:max(0,N-i)];L[i:i+len(x),0]+=x*v*(1-max(0,pan));L[i:i+len(x),1]+=x*v*(1+min(0,pan))
ns=lambda d:g.standard_normal(int(d*R));tt=lambda d:np.arange(int(d*R))/R;nz=lambda x:x/np.abs(x).max()
def whoosh(d,lo,hi): x=nz(bp(ns(d),lo,hi));u=tt(d)/d;return x*np.sin(np.pi*u**1.8)**2
def chop(p=1): t=tt(.4);return nz(np.sin(2*np.pi*(62*t+22*(1-np.exp(-t*30))/30*2))*np.exp(-t*15)*1.0+nz(bp(ns(.4),700*p,3200))*np.exp(-t*48)*.8+nz(bp(ns(.4),180,520))*np.exp(-t*24)*.7)
amb=nz(bp(ns(7),90,480))*.05;cr=sum(np.sin(2*np.pi*f*T)*(np.sin(2*np.pi*r*T+q)>.35)*(.5+.5*np.sin(2*np.pi*.7*T+q)) for f,r,q in((4310,17,0),(4720,21,2),(3890,14,4)));k=np.ones(200)/200;cr=np.convolve(cr,np.hanning(60)/30,'same')*.007
duck=np.interp(T,[0,4.35,4.45,7],[1,1,.12,.05]);add((amb+cr)*duck,0,1.8)
for h in(1.55,2.5): add(whoosh(.26,500,3500),h-.24,.30,-.3);add(chop(),h,.80)
add(whoosh(.26,500,3500),3.80,.32,-.3);add(chop(1.2),4.02,.7);t=tt(.42);add(nz(bp(ns(.42),2600,8500))*np.exp(-((t-.13)/.10)**2),4.06,.34,.2)
t=tt(1.6);add(nz(np.sin(2*np.pi*(38*t+30*(1-np.exp(-t*9))/9))*np.exp(-t*2.6)),4.40,.85);add(nz(bp(ns(.12),1500,6000))*np.exp(-tt(.12)*60),4.40,.35)
t=tt(1.5);add(sum(np.sin(2*np.pi*f*t*(1+.002*np.sin(2*np.pi*5*t))) for f in(622,659,1244))/3*np.exp(-t*2.2)*np.minimum(1,t*60),4.40,.10)
for h in(5.02,5.72,6.32,6.80):
    for d,v in((0,1),(.17,.65)): t=tt(.3);add(np.sin(2*np.pi*(46*t+16*(1-np.exp(-t*30))/30))*np.exp(-t*17),h+d,.62*v)
u=tt(1.05)/1.05;add(nz(bp(ns(1.05),120,1300))*u**2.6*np.minimum(1,(1-u)*14),5.92,.40)
L=np.tanh(L*1.25)*.86;L*=np.interp(T,[0,.03,6.93,7],[0,1,1,0])[:,None]
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((L*32767).astype('<i2').tobytes());w.close()
