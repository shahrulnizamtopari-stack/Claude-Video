#!/usr/bin/env python3
"""Sound bed (assets/sfx.wav, 48 kHz mono); every sound sits on something visible. Run after tools/build_story.py."""
import os,re,json,wave
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));js=open(R+'/assets/story.js').read();T=json.loads(re.search(r'const T=(\{.*?\});',js).group(1));DUR=float(re.search(r'DURATION=([\d.]+)',js).group(1))
SR=48000;N=int(SR*DUR);out=np.zeros(N);rng=np.random.default_rng(5)
def filt(x,lo=None,hi=None):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);g=np.ones_like(f)
    if hi:g/=1+(f/hi)**4
    if lo:g*=(f/lo)**2/(1+(f/lo)**2)
    return np.fft.irfft(F*g,len(x))
nz=lambda d,lo=None,hi=None:filt(rng.standard_normal(int(d*SR)),lo,hi)
tt=lambda d:np.arange(int(d*SR))/SR
def norm(x):return x/(np.abs(x).max()+1e-9)
def put(x,t,g):
    i=int(t*SR);s=0
    if i<0:s=-i;i=0
    j=min(N,i+len(x)-s)
    if j>i:out[i:j]+=g*x[s:s+j-i]
def whoosh(d=1.):x=nz(d,200,2400);return norm(x*np.sin(np.pi*np.linspace(0,1,len(x)))**2.2)
def boom(d=1.4):t=tt(d);return norm(np.sin(2*np.pi*(38*t+18*(1-np.exp(-t*7))))*np.exp(-t*3)+.5*nz(d,None,500)*np.exp(-t*9))
def shot():
    d=1.1;t=tt(d);return norm(1.0*nz(d,300,7000)*np.exp(-t*55)+.8*nz(d,60,900)*np.exp(-t*14)+.7*np.sin(2*np.pi*70*t)*np.exp(-t*20)+.16*nz(d,150,1600)*np.exp(-t*4))
def pop():t=tt(.12);return norm(np.sin(2*np.pi*(190*t+11*(1-np.exp(-t*30))))*np.exp(-t*34))
def ping(f=880):t=tt(.6);return norm((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*8))
def tick():t=tt(.04);return np.sin(2*np.pi*2100*t)*np.exp(-t*110)
def engine(d,rpm,thr):
    t=tt(d);r=np.interp(t,*zip(*rpm));g=np.interp(t,*zip(*thr));p=np.cumsum(r/60*2)/SR;x=sum(np.sin(2*np.pi*p*k+k)/k**.8 for k in(.5,1,1.5,2,3,4,6));return np.tanh((x+.35*nz(d,80,1200)*(1+np.sin(2*np.pi*p)))*.55)*g
def skid(d):t=tt(d);w=np.cumsum(780+60*np.sin(2*np.pi*7*t)+30*nz(d,None,30))/SR;return norm((np.sin(2*np.pi*w)+.6*np.sin(2*np.pi*w*1.5)+.8*nz(d,500,3000))*np.sin(np.pi*np.linspace(0,1,len(t)))**.6)
def gravel(d):x=nz(d,250,3500)*(.5+np.abs(nz(d,None,24)*6)).clip(0,2);return norm(x*np.sin(np.pi*np.linspace(0,1,len(x)))**.5)
# bed: low drone, night insects on the road scenes
t=np.arange(N)/SR;dr=sum(np.sin(2*np.pi*f*t+k)/k for k,f in enumerate((49,73.5,98,147),1))*(.65+.35*np.sin(2*np.pi*t/8.3));dr*=np.clip(t/1.5,0,1)*np.clip((DUR-t)/1.5,0,1);put(dr,0,.045)
ins=nz(DUR,3800,5200);ins=norm(ins)*(.6+.4*np.sign(np.sin(2*np.pi*23*t)))
road=lambda a,b:np.clip((t-a)/.3,0,1)*np.clip((b-t)/.2,0,1)
cH,cR,cM,cC,cK,c3,cS=T['inilah']-.12,T['bertindak']-.22,T['ketika']-.1,T['sebuah3']-.12,T['pajero2']-.12,T['pemandu']+.05,T['kita']-.12
out+=ins*.035*np.maximum.reduce([road(0,cH),road(cR,cM),road(cS,T['end']+.4)])
# hook: lamps click on, car rushes in, heart beats, hit
put(tick(),.11,.7);put(engine(cH,[(0,800),(1.1,900),(3.3,3300),(cH,4300)],[(0,.1),(1.1,.16),(3.3,.5),(cH-.15,1),(cH,0)]),0,.34);put(whoosh(2.4),cH-1.9,.5);put(boom(),T['berapa']-.12,.75)
for k in range(5):
    q=T['berapa']+.35+k*.5
    if q<cH-.2:put(boom(.35),q,.38);put(tick(),q,.6)
put(boom(1.8),cH,1.0);put(whoosh(.7),cH-.1,.5)
# map dive
put(ping(700),T['jam'],.28);put(whoosh(1.5),T['lipis']-.85,.55);put(boom(.8),T['lipis']+.5,.45);put(pop(),T['lipis']-.5,.6)
for a in(T['menurut']+.3,T['kegiatan']-.55):put(whoosh(.45),a-.15,.35);put(pop(),a,.7)
put(whoosh(.6),cR-.4,.55)
# ram: idle, reverse, near miss
r0=T['rempuh2']-.25;put(engine(r0+1.2-cR,[(0,800),(r0-cR-.2,1300),(r0-cR+.7,4200),(r0-cR+1.2,900)],[(0,.3),(r0-cR-.2,.45),(r0-cR+.6,1),(r0-cR+1.2,.2)]),cR,.4);put(skid(.42),r0+.62,.3);put(boom(.8),r0+.9,.7)
S=[T['das']-.95+k*.23 for k in range(6)]
for q in S:put(shot(),q,.62)
go=T['das']-.75;L=cM-go;put(engine(L,[(0,1200),(.9,4600),(1.2,3000),(L,4800)],[(0,.4),(.7,1),(L*.6,.6),(L,.15)]),go,.34);put(gravel(1.0),go,.2)
# chase on the map
put(whoosh(.8),cM-.3,.5)
for i in range(15):put(tick(),cM+.35+i*(T['enam']-cM-.2)/15,.4)
put(ping(990),T['enam']+.2,.35);put(whoosh(.5),cC-.3,.55)
put(engine(cK-cC,[(0,3600),(cK-cC,4400)],[(0,.6),(cK-cC,.7)]),cC,.24);put(engine(cK-cC,[(0,2500),(2.2,3900),(cK-cC,3700)],[(0,.1),(1.9,1),(cK-cC,.6)]),cC,.26);put(whoosh(.8),T['himpit']-.4,.4);put(skid(.5),T['himpit']+.2,.2);put(gravel(1.9),T['himpit']+.5,.35);put(boom(.7),T['himpit']+.35,.5)
# crash
put(engine(1.1,[(0,4200),(1.1,3000)],[(0,.8),(1.1,.2)]),cK,.3);put(skid(1.0),cK+.55,.38);put(gravel(1.3),cK+1.0,.55);put(boom(1.5),cK+1.85,.95);put(norm(nz(.5,900,6000)*np.exp(-tt(.5)*9)),cK+1.86,.35)
put(whoosh(.5),c3-.25,.4)
for a in(T['pemandu']+.3,T['ditahan']):put(pop(),a,.85)
put(boom(1.6),T['maut'],.8)
for a in(T['punca']-.1,T['punca']+.45):put(whoosh(.45),a-.15,.35);put(pop(),a,.7)
put(boom(.9),T['bedah']-.1,.95)
# phone against road
put(whoosh(.5),cS-.1,.4)
for i in range(22):put(tick(),T['jam2']-.1+i*.15,.22)
put(whoosh(.6),T['tapi2']-.2,.4);put(boom(1.),T['saat2']-.75,.85)
for k in range(9):put(boom(.35),T['tapi2']+.3+k*.95,.3)
put(whoosh(.8),T['kalau2']-.4,.45);put(boom(1.2),T['apa']-.12,.9);put(pop(),T['apa']+.45,.9)
o=T['end']+.25;put(whoosh(.7),o-.15,.45);put(pop(),o+1.2,.9);put(pop(),o+1.8,.9)
out=np.tanh(out*1.05);pk=np.abs(out).max();out=out/pk*.86
w=wave.open(R+'/assets/sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes());w.close();print('ok',DUR,pk)
