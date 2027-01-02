# python3 tools/make_audio.py voice.wav out.wav  : voice + code-made rain, fire, insects, wind, knocks, drips, birds, thunder. No music.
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
I_=lambda d,z=0:[d.get(i,z) for i in range(1,len(C)+1)]
rain=I_({26:.9}); mute=I_({}); river=I_({}); fire=I_({}); night=I_({29:.35,28:.25,27:.2})
wind=I_({5:.2,8:.1,9:.1,12:.1,22:1.1,23:.7,24:.3,25:.2,26:.6,29:.3},.35); day=I_({2:.7,4:.45,5:.35,6:.35,8:.25,9:.2,11:.3,12:.2,13:.5,19:.8,20:.8,22:.35,23:.25,24:.1,25:.1,26:0,27:.6,28:.35,29:.6},1)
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
def crack(): L=r.uniform(.004,.03); q=np.arange(int(.06*SR))/SR; x=bp(r.standard_normal(len(q)),1200,r.uniform(4000,9000))*np.exp(-q/L*1.6); return x/np.abs(x).max()
def slap(): q=np.arange(int(.12*SR))/SR; x=bp(r.standard_normal(len(q)),500,4500)*np.exp(-q*60); return x/np.abs(x).max()
def squelch(): q=np.arange(int(.35*SR))/SR; x=bp(r.standard_normal(len(q)),250,1600)*np.exp(-q*11)*(.5+.5*np.sin(q*120+6*np.sin(q*30))); return x/np.abs(x).max()
def splash(L=.5,lo=500): q=np.arange(int(L*SR))/SR; x=bp(r.standard_normal(len(q)),lo,5200)*(1-np.exp(-q*90))*np.exp(-q*9/L*.6); return x/np.abs(x).max()
def pourw(L): q=np.arange(int(L*SR))/SR; x=bp(r.standard_normal(len(q)),350,3200)*(.6+.4*np.sin(q*70+5*np.sin(q*23)))*np.sin(np.pi*np.clip(q/L,0,1))**.4; return x/np.abs(x).max()
def bub(at,L,d,n=9):
    for k in range(int(L*n)): put(drip(),at+k/n+r.uniform(0,.08),d+r.uniform(-5,2),r.uniform(-.5,.5))
def dig(at,d=-12): put(thud(),at,d); put(rustle(.22),at+.01,d-5); [put(crack(),at+.12+.05*k+r.uniform(0,.03),d-13) for k in range(6)]
def clink(f=2100): return tone([f,f*1.52,f*2.3],14,.5,.15)
for k in range(5): put(thud(),c(1)+.25+k*.53,-26,(-1)**k*.15); put(rustle(.2),c(1)+.2+k*.53,-32)
put(creak(.25,420),c(1)+.5,-33); put(creak(.25,430),c(1)+1.6,-33); put(tone([60,90,140],4,1.2,.1),c(2)+.35,-22); bub(c(2)+1.0,1.1,-24)
dig(c(3)+.62,-10); dig(c(3)+1.62,-10); dig(c(4)+.7); dig(c(4)+1.75); bub(c(4)+.1,2.4,-28,5)
put(lp(r.standard_normal(int(1.3*SR)),420)*np.exp(-np.arange(int(1.3*SR))/SR*2.4)/.3*.3,c(5)+.05,0); put(thud(),c(5)+.3,-4); [put(stone() if k%4==0 else crack(),c(5)+.25+r.uniform(0,.9),-20) for k in range(40)]
put(stone(),c(6)+1.08,-7); put(stone(),c(6)+1.5,-19); put(stone(),c(6)+1.85,-20); [put(stone(),c(7)+.05+k*.115,-16-.3*k) for k in range(18)]
put(creak(1.6,70),c(8)+.1,-18); put(thud(),c(8)+1.15,-9); put(creak(.7,62),c(8)+1.9,-24)
put(pourw(2.4),c(9)+.05,-25); bub(c(9)+.1,2.3,-21); put(pourw(1.9),c(10)+.1,-26); bub(c(10)+.2,1.7,-20)
[put(stone(),c(11)+.45+r.uniform(0,1.9),-19-r.uniform(0,8),r.uniform(-.4,.4)) for k in range(60)]; put(splash(.9),c(11)+.5,-20); bub(c(12)+.1,2.5,-19,12)
[put(drip(),c(13)+.3+k*.6,-15) for k in range(3)]; put(creak(.6,190),c(13)+.9,-28)
[put(creak(.42,150),c(14)+.05+k*.62,-19) for k in range(5)]; [put(rustle(.2),c(14)+.1+k*.62,-25) for k in range(5)]; bub(c(14),2.8,-27,4)
put(knock(1.2),c(15)+.72,-9); put(clink(1900),c(15)+.74,-25); [put(creak(.5,330),c(16)+.05+k*.71,-23) for k in range(5)]; bub(c(16)+.1,3.2,-27,4)
put(splash(.9),c(17)+.35,-9); put(pourw(1.6),c(17)+.35,-17); put(clink(1500),c(17)+.05,-24); put(pourw(2.8),c(18)+.05,-25); bub(c(18)+.8,2,-18,8)
put(stone(),c(19)+.88,-6); put(thud(),c(19)+.88,-14); [put(stone(),c(20)+.05+k*.16,-15) for k in range(9)]
put(splash(1.6),c(21)+.1,-13); put(pourw(2.1),c(21)+.05,-17)
put(splash(.5,900),c(23)+.02,-40); put(clink(1250),c(23)+1.55,-8); [put(stone(),c(23)+1.58+k*.07,-20) for k in range(4)]; put(creak(1.3,300),c(23)+.1,-25)
[dig(c(24)+x,-11) for x in (.72,1.72,2.72)]; put(pourw(1.7),c(25)+.05,-22); bub(c(25)+.1,1.6,-18,10); bub(c(26)+.1,2.1,-24,6); put(thunder(),c(26)+.1,-20)
put(splash(.5),c(27)+.02,-18); [put(drip(),c(27)+.15+k*.16+r.uniform(0,.05),-14-.3*k) for k in range(13)]; put(clink(1700),c(27)+.9,-25); bub(c(28)+.05,1.6,-20,7); put(creak(.5,160),c(29)+.15,-28); [put(drip(),c(29)+x,-27) for x in (1.2,2.3,3.1)]
B=np.zeros((N,2))   # day birds, night crickets + frogs
for k in range(210):
    q=r.uniform(.1,END-.6); f=r.uniform(2300,4200); n=r.integers(2,5); pan=r.uniform(-1,1)
    for j in range(n):
        L=int(.075*SR); z=np.arange(L)/SR; x=np.sin(6.283*(f*z+r.uniform(-9000,9000)*z*z))*np.sin(np.pi*z/.075)**2*r.uniform(.3,1); i=int((q+j*.11)*SR)
        if i+L<N: B[i:i+L,0]+=x*(1-pan)/2; B[i:i+L,1]+=x*(1+pan)/2
mix+=B*env(day)[:,None]*db(-27); cic=bp(r.standard_normal(N),4200,6500)*(.6+.4*np.sin(t*6.283*38)); mix+=(nrm(cic)*env(day,.5)*db(-47))[:,None]
cr=np.sin(6.283*4350*t)*(np.sin(6.283*29*t)>0)*((t*1.7)%1<.45); mix+=(lp(cr,7000)*env(night,.4)*db(-38))[:,None]
fr=sum(np.sin(6.283*f*t)*a for f,a in((420,1),(840,.6),(1260,.3)))*(np.sin(6.283*21*t)>.1)*((t*.9+.3)%1<.22); mix[:,0]+=lp(fr,2500)*env(night,.4)*db(-36); mix[:,1]+=lp(np.roll(fr,9000),2500)*env(night,.4)*db(-40)
v,s=sf.read(sys.argv[1]); v=resample_poly(v,SR,s); v=hp(v,70); V=np.zeros(N); V[:len(v)]=v; a=np.sqrt(lp(V**2,4).clip(0)); duck=1-.35*np.clip(a/.06,0,1); tail=np.interp(t,[0,66.6,67.2,68.7,END],[1,1,1.9,1.9,0]); out=V[:,None]*1.35+1.3*mix*(duck*tail)[:,None]*np.interp(t,[0,.15],[.2,1])[:,None]
sf.write(sys.argv[2]+'.raw.wav',out*.6,SR,subtype='FLOAT'); sf.write(sys.argv[2]+'.amb.wav',mix*(duck*tail)[:,None],SR,subtype='FLOAT')
j=subprocess.run(['ffmpeg','-hide_banner','-i',sys.argv[2]+'.raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.search(r'input_i" : "([-\d.]+)',j)[1]); print('before',I)
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[2]+'.raw.wav','-af',f'volume={-13.7-I}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=0,aresample=48000','-c:a','pcm_s16le',sys.argv[2]],check=True)
