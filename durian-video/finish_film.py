"""Overlay + sound: renders/film/sNN_FFFF.png -> renders/durian-final.mp4   (--step N: quick check from a sparse scan)"""
import numpy as np, wave, subprocess, glob, os, sys, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); SRC=sys.argv[1] if len(sys.argv)>1 else 'renders/film'; STEP=int(sys.argv[2]) if len(sys.argv)>2 else 1; OUT=sys.argv[3] if len(sys.argv)>3 else 'renders/durian-final.mp4'
CUTS=[0,84,156,220,308,382,444,502,571,640,734,770]; FPS=24; N=CUTS[-1]
import re; src=open('pace_vo.py').read(); ns={}; exec(src.split('# line, start')[0].replace("v=wave.open('audio/vo_paced.wav','wb'); v.setparams((1,2,SR,0,'NONE','')); v.writeframes(o.astype('<i2').tobytes()); v.close()",''),ns); m=ns['m']
C=[('Kalau durian jatuh',0),('atas kepala,',.86),('helmet motor',1.95),('boleh tahan tak?',2.58),('|',3.5),('Durian 3 kilo,',4.45),('jatuh dari',5.83),('10 meter,',6.48),('|',7.3),('laju dia dekat',7.6),('50 kilometer sejam.',8.62),('|',10.2),('Tanpa helmet,',11.04),('semua hentaman tu',11.9),('kena satu',12.94),('titik kecil.',13.6),('|',14.6),('Dengan helmet,',15.16),('cangkerang dia',16.25),('sebarkan hentaman,',16.88),('dan gabus dalam dia',18.16),('hancur',19.2),('untuk serap tenaga.',19.64),('|',20.8),('Jadi selamat?',21.2),('|',22.2),('Belum tentu.',22.7),('|',23.7),('Di Segamat,',24.24),('seorang lelaki',25.05),('buta mata kiri,',25.8),('sebab dia',27.14),('tengah dongak',27.58),('masa durian jatuh',28.28),('kena muka.',29.18),('|',29.95),('Jadi bawah',30.56),('pokok durian,',31.3),('pakai helmet,',32.18),('dan jangan dongak.',33.05),('|',34.2),('Ha, tahu dah dok',34.75),('sekarang?',35.7)]
CAP=[(m(s)*FPS,t) for t,s in C]+[(1e9,'|')]; KEY={'10 meter,','50 kilometer sejam.','titik kecil.','hancur','Belum tentu.','jangan dongak','kena muka.','dan jangan dongak.'}
F=lambda z,p='assets/Montserrat-Bold.ttf':ImageFont.truetype(p,z); CF=F(78); lab={s:json.load(open('%s/s%02d_labels.json'%(SRC,s))) for s in(2,4,6,9) if os.path.exists('%s/s%02d_labels.json'%(SRC,s))}
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def txt(im,xy,s,font,fill='white',al=1.,sc=1.,anchor='mm',shadow=True):
    if sc!=1: font=font.font_variant(size=max(8,int(font.size*sc)))
    L=Image.new('RGBA',im.size,0)
    if shadow: d=ImageDraw.Draw(L); d.text((xy[0],xy[1]+5),s,font=font,anchor=anchor,fill=(0,0,0,int(205*al)),stroke_width=3); bb=L.getbbox(); L=L.filter(ImageFilter.GaussianBlur(7))
    c=Image.new('RGB',(1,1),fill).getpixel((0,0)); ImageDraw.Draw(L).text(xy,s,font=font,anchor=anchor,fill=(*c,int(255*al))); im.paste(L,mask=L.getchannel('A')) if False else im.alpha_composite(L)
def tag(im,p,q,s,al): # thin leader line from p to label at q
    L=Image.new('RGBA',im.size,0); d=ImageDraw.Draw(L); d.line([p,q],fill=(255,255,255,int(235*al)),width=5); d.ellipse([p[0]-11,p[1]-11,p[0]+11,p[1]+11],fill=(255,255,255,int(255*al))); w=F(46).getlength(s); x=min(max(q[0],w/2+45),1080-w/2-45); d.rounded_rectangle([x-w/2-26,q[1]-42,x+w/2+26,q[1]+42],18,fill=(12,20,34,int(225*al))); d.text((x,q[1]),s,font=F(46),anchor='mm',fill=(255,255,255,int(255*al))); im.alpha_composite(L)
WM=[(210,300),(860,470),(840,700),(850,1270),(540,250)]
def overlay(im,g):
    k=next(i for i in range(11) if CUTS[i]<=g<CUTS[i+1]); sh=k+1; f=g-CUTS[k]; lb=lab.get(sh,{}).get(str(f),{})
    if sh==2:
        if 4<=f<36: a=ss(4,9,f)*(1-ss(33,36,f)); p=lb.get('fruit',(700,900)); txt(im,(880,1335),'3 KG',F(120),'#ffd21f',a,.7+.3*ss(4,10,f))
        if f>=42: a=ss(42,46,f); txt(im,(540,1210),'10 METER',F(150),'#ffd21f',a,1.25-.25*ss(42,48,f))
    if sh==3: v=round(50*min(1,f/48)); big=1+.10*math.exp(-max(0,f-48)/4)*(f>=48); txt(im,(540,370),'%d'%v,F(250),'#ffd21f' if v<50 else '#ff4b3a',ss(0,4,f),big); txt(im,(540,530),'KM/J',F(80),'white',ss(0,4,f))
    if sh==6 and lb:
        for n_,s,q,f0 in(('shell','CANGKERANG',(285,330),3),('eps','GABUS',(190,1225),9)):
            a=ss(f0,f0+5,f)*(1-ss(34,39,f) if n_=='shell' else 1-ss(44,49,f))
            if a>0: tag(im,tuple(lb[n_]),q,s,a)
    if sh==8: a=ss(4,10,f); txt(im,(540,330),'SEGAMAT, 2015',F(84),'white',a)
    if sh==9:
        d=lb.get('dist',9); a=ss(.55,.12,d) if False else 1-ss(.10,.5,d)
        if a>0: im.alpha_composite(Image.new('RGBA',im.size,(0,0,0,int(255*a))))
    if sh==11: a=ss(12,16,f); txt(im,(540,285),'TAHU DOK?',F(150),'#ffd21f',a,1.08-.08*ss(12,18,f))
    i=max((j for j,(t0,_) in enumerate(CAP) if t0<=g+.5),default=0); t0,t=CAP[i]
    if t0<CUTS[k]-3: t='|' # a caption never runs on into the next shot
    if t!='|': e=g-t0; cy=1610 if sh==1 and f>=42 else 1270 if sh==4 and t in('kena satu','titik kecil.') else 1630 if sh==4 else 1480; txt(im,(540,cy),t,CF,'#ffd21f' if t in KEY else 'white',1,.9+.1*ss(-1,2.5,e))
    if sh not in(11,) and not(sh==9 and f>56): x,y=WM[(g//192)%5]; txt(im,(x,y),'Tahu Dok?',F(36),'white',.42,shadow=False)
def crown(im): # shot 8: scalp showing at the hair whorl looked like a wound -> hair colour
    a=np.asarray(im).astype(float); y,x=np.mgrid[0:a.shape[0],0:a.shape[1]]; reg=np.clip(1.6-1.0*np.hypot((x-292)/62,(y-440)/42),0,1); red=np.clip((a[...,0]-a[...,1]-3)/9,0,1)
    w=np.asarray(Image.fromarray((reg*red*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)))/255.; w=np.clip(w*1.5,0,1)[...,None]; L=a.mean(-1,keepdims=True); hair=np.minimum(L*.75,30)*np.array([1.1,.97,.93]); return Image.fromarray(np.clip(a*(1-w)+hair*w,0,255).astype('uint8'))
def sound():
    SR=48000; T=N/FPS; n=int(SR*T); t=np.arange(n)/SR; rng=np.random.default_rng(1); mix=np.zeros(n); fr=np.fft.rfftfreq(n,1/SR); norm=lambda x:x/abs(x).max()
    def nz(a,b): return norm(np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*np.exp(-((np.log(np.maximum(fr,1))-np.log((a*b)**.5))/(np.log(b/a)/2))**2),n))
    A=nz(300,1500); B=nz(1500,6000); W=nz(500,3000); LOW=nz(50,150); BIRD=nz(200,900)
    at=lambda sh,f:(CUTS[sh-1]+f)/FPS
    def boom(h,g=1.,knock=1.): u=t-h; up=np.maximum(u,0); on=u>=0; return g*on*(.8*np.sin(2*np.pi*(44*up+44*.08*(1-np.exp(-up/.08))))*np.exp(-up/.45)+knock*sum(a*np.sin(2*np.pi*q*up)*np.exp(-up/d) for q,a,d in((410,.3,.06),(690,.2,.045),(1130,.12,.03)))+.4*B*np.exp(-up/.02))
    def whoosh(a,b,g): u=np.clip((t-a)/(b-a),0,1); return g*A*u**3*(t<b)
    mix+=whoosh(at(1,0),at(1,84),.34)+whoosh(at(2,40),at(2,72),.30)+whoosh(at(3,-2),at(3,62),.42)+whoosh(at(5,6),at(5,22),.4)+whoosh(at(9,26),at(9,61),.55)+whoosh(at(10,60),at(10,79),.35)
    mix+=boom(at(4,32),.38,.5)+boom(at(5,22),1.)+boom(at(6,22),.35,.1)+boom(at(9,61),.95,.1)+boom(at(10,80),.6,.1)+boom(at(3,62),.45,.1)
    mix+=.25*LOW*np.exp(-((t-at(5,40))/.5)**2); cr=(t>at(6,18))&(t<at(6,30)); mix+=cr*B*(rng.random(n)>.992)*1.2*.5 # foam crunch
    sn=t-at(2,31); mix+=(sn>=0)*(.5*B*np.exp(-np.maximum(sn,0)/.012)+.25*np.sin(2*np.pi*900*t)*np.exp(-np.maximum(sn,0)/.02)) # stalk snaps
    for c in CUTS[1:-1]: mix+=.10*W*np.exp(-((t-(c-.5)/FPS)/.05)**2)
    for a,b in((84,220),(502,632),(640,734)): mix+=.035*BIRD*np.clip((t-a/FPS)/.2,0,1)*np.clip((b/FPS-t)/.2,0,1)
    ti=t-at(11,12); mix+=(ti>=0)*sum(.12*np.sin(2*np.pi*q*ti)*np.exp(-np.maximum(ti-d,0)/.25)*(ti>=d) for q,d in((660,0),(990,.09)))
    w=wave.open('audio/vo_paced.wav'); v=np.frombuffer(w.readframes(10**8),'<i2').astype(float)/32768; v=np.interp(t,np.arange(len(v))/w.getframerate(),v,right=0); env=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,'same')); duck=1-.5*np.clip(env/.08,0,1)
    o=np.tanh(mix*1.1)*.55*duck+v*.95; o*=np.clip((T-t)/.12,0,1); w=wave.open('renders/mix.wav','wb'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((np.clip(o/max(1,abs(o).max()),-1,1)*32000).astype('<i2').tobytes()); w.close()
if __name__=='__main__':
    def frame(g):
        k=next(i for i in range(11) if CUTS[i]<=g<CUTS[i+1]); im=Image.open('%s/s%02d_%04d.png'%(SRC,k+1,g-CUTS[k])).convert('RGB'); im=crown(im) if k==7 else im; im=im.resize((1080,1920),Image.LANCZOS); im=im.filter(ImageFilter.UnsharpMask(1.6,45,2)).convert('RGBA'); overlay(im,g); return im.convert('RGB')
    if STEP>1:
        fs=[g for g in range(N) if os.path.exists('%s/s%02d_%04d.png'%(SRC,(k:=next(i for i in range(11) if CUTS[i]<=g<CUTS[i+1]))+1,g-CUTS[k]))]; per=40
        for p in range(0,len(fs),per):
            S=Image.new('RGB',(2000,4*356))
            for i,g in enumerate(fs[p:p+per]): S.paste(frame(g).resize((200,356)),(i%10*200,i//10*356)); ImageDraw.Draw(S).text((i%10*200+4,i//10*356+2),str(g),fill='yellow')
            S.save(OUT%(p//per))
        sys.exit()
    sound(); from multiprocessing import Pool
    p=subprocess.Popen(('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i renders/mix.wav -vf noise=alls=3:allf=t -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -t %.3f '%(N/FPS)+OUT).split(),stdin=subprocess.PIPE)
    with Pool(4) as q:
        for im in q.imap(frame,range(N),4): p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait()==0
