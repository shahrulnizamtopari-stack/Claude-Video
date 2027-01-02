"""All sound effects, synthesised. 48 kHz stereo -> sfx.wav (no music: the user adds it in post; cuts sit on 120 BPM)"""
import numpy as np,wave
SR=48000;N=35*SR;mix=np.zeros((N,2));R=np.random.default_rng(7)
T=lambda d:np.arange(int(d*SR))/SR
def band(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);return np.fft.irfft(X,len(x))
def put(s,t,g=1,pan=0,pan2=None):
    i=int(t*SR);s=s[:max(0,N-i)];p=np.linspace(pan,pan if pan2 is None else pan2,len(s));a=(p+1)*np.pi/4
    mix[i:i+len(s),0]+=s*np.cos(a)*g;mix[i:i+len(s),1]+=s*np.sin(a)*g
n=lambda d:R.standard_normal(int(d*SR))
def whoosh(d,lo=300,hi=3500,peak=.55):
    t=T(d)/d;x=n(d);k=5;o=0
    for j in range(k):
        c=lo*(hi/lo)**((j+.5)/k);o=o+band(x,c*.7,c*1.4)*np.exp(-((t-peak*(.5+j/k))/.2)**2)
    o*=np.sin(np.pi*np.clip(t,0,1))**1.3;return o/np.abs(o).max()
def cloth(d):
    t=T(d);f=band(n(d),250,2600);e=np.abs(band(n(d),2,14));e/=e.max();o=f*e*np.sin(np.pi*t/d)**.7;return o/np.abs(o).max()
def thud(f=62,d=.45):
    t=T(d);o=np.sin(2*np.pi*(f*t+38*(1-np.exp(-t*32))/32*2))*np.exp(-t*11)+.35*band(n(d),80,900)*np.exp(-t*45);return o/np.abs(o).max()
def pop(f=520):
    t=T(.12);o=np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*45);return o/np.abs(o).max()
def tick(f=2600):
    t=T(.035);o=np.sin(2*np.pi*f*t)*np.exp(-t*220)+.5*n(.035)*np.exp(-t*600);return o/np.abs(o).max()
def bell(f,d=1.6):
    t=T(d);o=sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in[(1,1,3),(2.0,.45,4.5),(2.76,.3,7),(5.4,.12,12)]);return o/np.abs(o).max()*np.minimum(1,t/.002)
def chunk():
    d=.055;t=T(d);o=band(n(d),900,5200)*np.exp(-t*130)+.8*np.sin(2*np.pi*150*t)*np.exp(-t*90)+.35*np.sin(2*np.pi*1900*t)*np.exp(-t*200);return o/np.abs(o).max()
def sew(t0,d,rate=19,g=.2,pan=0,pan2=None):
    L=int(d*SR);o=np.zeros(L+SR//4);p=0
    while p<d:
        r=rate*min(1,.45+p*4)*min(1,.5+(d-p)*5);c=chunk()*(.8+.3*R.random());i=int(p*SR);o[i:i+len(c)]+=c;c2=chunk()[::2]*.45;j=i+int(.5/r*SR);o[j:j+len(c2)]+=c2;p+=1/r
    t=np.arange(len(o))/SR;o+=.07*np.sin(2*np.pi*118*t)*np.clip((d-t)*12,0,1)*np.clip(t*12,0,1);put(o,t0,g,pan,pan2)
def snip(t0,g=.3,pan=0):
    d=.16;t=T(d);a=band(n(d),2500,11000)*np.clip(t/.07,0,1)*(t<.085)*.5;o=a+(t>.085)*np.exp(-np.maximum(0,t-.085)*120)*(np.sin(2*np.pi*3900*t)+.7*np.sin(2*np.pi*6100*t)+.5*band(n(d),3000,12000));put(o/np.abs(o).max(),t0,g,pan)
def zipthread(t0,d,g=.1,a=-.7,b=.7):
    t=T(d);o=band(n(d),3000,9000)*(.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(60+160*t/d)/SR)))*np.sin(np.pi*t/d);put(o/np.abs(o).max(),t0,g,a,b)
def roll(t0,d,k,g=.16):
    for i in range(k):
        p=i/(k-1);tt=t0+d*(1-(1-p)**(1/2.6));put(tick(1900+900*p),tt,g*(.6+.4*p),.4*np.sin(i))
def land(t,f=784,g=.2): put(thud(70),t,.5);put(bell(f),t,g);put(bell(f*1.5),t+.06,g*.6,.3)
# ---- cues follow the scene clock in anim.js ----
put(whoosh(.45),0,.35,.3,-.3);sew(.15,.75,g=.26,pan=-.5,pan2=.5);sew(.85,.75,g=.28,pan=-.5,pan2=.5);put(whoosh(.5,400,5000),1.5,.4,.6,-.4);put(thud(55,.6),1.95,.85);put(bell(1046),1.97,.16);put(bell(1568),2.05,.1,.3)
snip(2.93,.4);put(whoosh(.7,200,3000),2.95,.5);put(cloth(.9),3,.4,-.3,.3);sew(3.55,.55,23,.15,-.4,.3);sew(3.95,.6,23,.15,-.4,.4);zipthread(3.9,1.6)
put(whoosh(.9,150,2200),5.45,.55);put(cloth(1.1),5.7,.45)
CUES={'tudung':(6,.15,None),'tshirt':(8,.5,None),'cardigan':(10,.2,None),'opah':(12,.35,None),'palazo':(14.5,.25,None),'sling':(17,.25,None),'tote':(19.5,.15,None),'scrunchie':(22,.45,None)}
TAG={'tudung':.5,'tshirt':.75,'cardigan':.5,'opah':.75,'palazo':.65,'sling':.65,'tote':.65,'scrunchie':1}
for k,(s,a,_) in CUES.items():
    put(whoosh(.35,350,4000),s+a-.03,.26);put(thud(95,.22),s+a+.22,.3);sew(s+a+.32,.6,25,.085,.4,-.3)
    g=s+TAG[k];put(pop(430),g,.3);put(pop(560),g+.14,.24,.2);put(pop(700),g+.3,.14,-.2)
sew(6.25,.6,21,.2,-.6,0);put(thud(),8.28,.6);put(whoosh(.3,200,2500),8.0,.45);put(whoosh(.24,500,2500,.8),8.26,.35);put(thud(48,.6),8.5,1.0)
t=T(.5);hs=band(n(.5),3500,12000)*np.exp(-t*7);put(hs/np.abs(hs).max(),8.52,.2)           # heat-press steam
put(whoosh(.5,150,2400),9.58,.5);put(thud(70,.3),9.97,.45);put(cloth(.9),10,.5,0,0);sew(10.2,.6,21,.2,-.3,.3)
put(whoosh(.5,300,4200),11.95,.45);put(thud(120,.25),12.38,.4);tt=T(.6);put(bell(1318),12.55,.1)
roll(12.5,.6,13);land(13.1,784)
for i in range(18):put(pop(300+i*22)*.5,14.08+i*.022,.16,-.8+i*.09)                         # pleats
put(whoosh(.6,200,3000),14.05,.45);put(cloth(.8),14.5,.45);roll(14.8,.7,17);land(15.5,880)
for i in range(9):put(whoosh(.2,500,5000),17+i*.03,.16,-.8+i*.2)
put(thud(85,.3),17.42,.4);roll(17.25,.75,18);land(18,988);put(whoosh(.5,250,1800),17.6,.16,-.5,.5)
for i,a in enumerate((.8,.95,1.1)):put(pop(900+i*160),17+a,.14,.6-i*.6)
put(whoosh(.5,300,5200),19.4,.6,.8,-.8);roll(19.7,.85,20);land(20.55,1046)
t=T(.6);rise=np.sin(2*np.pi*np.cumsum(160+520*(t/.6)**2)/SR)*(t/.6)**2*np.clip((.6-t)*30,0,1);put(rise,21.95,.14);put(whoosh(.75,200,5000,.75),21.85,.55)
roll(22.3,1.2,34,.18)
for i in range(18):put(pop(260+R.random()*260),22.45+R.random()*1.1,.15,R.random()*1.6-.8)
put(thud(50,.8),23.5,1.0);[put(bell(f,2.2),23.5+i*.055,.17,(-.5,.5,-.2,.3)[i]) for i,f in enumerate((1046,1318,1568,2093))]
for i in range(6):put(pop(300+R.random()*200),24+i*.3,.09,R.random()*1.6-.8)
snip(25.95,.35);put(whoosh(.6,300,4000),25.95,.5,-.2,.6)
for i in range(7):put(whoosh(.25,500,4500),26.22+i*.09,.15,(-.7,.7)[i%2]);put(pop(480+i*45),26.5+i*.09,.16,-.6+i*.2)
roll(26.75,1.1,30,.17);put(thud(50,.8),27.85,.9);[put(bell(f,2.2),27.85+i*.05,.16,(-.4,.4,0)[i]) for i,f in enumerate((1174,1480,1760))];zipthread(27,1.5)
put(whoosh(.8,150,2200),29.95,.6);put(cloth(.9),30,.45);sew(30.35,.8,20,.22,-.4,.4);sew(30.95,.7,24,.17,-.5,.5);zipthread(31.4,1.8,.09)
put(pop(430),32.05,.32);put(pop(620),32.68,.3);put(thud(95,.25),32.7,.3);snip(33.2,.3,.4)
[put(bell(f,2.6),32.72+i*.09,.15,(-.5,.5,-.2,.2)[i]) for i,f in enumerate((1046,1318,1568,2093))]
# small warm room, then level
ir=np.stack([band(n(.5),200,5000)*np.exp(-T(.5)*11) for _ in'LR'],1);ir/=np.sqrt((ir**2).sum(0));L=N+len(ir)
wet=np.fft.irfft(np.fft.rfft(mix,L,0)*np.fft.rfft(ir,L,0),L,0)[:N];o=mix+.13*wet
o=np.tanh(o*1.15);o*=.84/np.abs(o).max();o[-4800:]*=np.linspace(1,0,4800)[:,None]
w=wave.open('sfx.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
