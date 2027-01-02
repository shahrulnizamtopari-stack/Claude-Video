"""Captions + synthetic sound + upscale: renders/f####.png -> renders/durian-ujian.mp4"""
import numpy as np, wave, subprocess, glob, os
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; T=5.0; n=int(SR*T); t=np.arange(n)/SR; rng=np.random.default_rng(1); mix=np.zeros(n)
CAP=[(1,20,'Kalau durian jatuh'),(20,39,'atas kepala kau'),(39,62,'helmet sebarkan'),(62,93,'hentaman tu'),(97,121,'Selamat… kot')]
font=ImageFont.truetype(next(p for p in ('assets/Montserrat-Bold.ttf',) if os.path.exists(p)),76)
def noise(a,b): # band-limited noise
    f=np.fft.rfftfreq(n,1/SR); return np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*np.exp(-((np.log(np.maximum(f,1))-np.log((a*b)**.5))/(np.log(b/a)/2))**2),n)
norm=lambda x:x/abs(x).max()
hit=51/24; u=t-hit; on=u>=0; up=np.maximum(u,0)
mix+=norm(noise(300,1500))*np.clip(t/1.6,0,1)**3*(t<1.62)*.33                                  # fall
mix+=norm(noise(120,500))*np.exp(-((t-hit)/.16)**2)*(u<0)*.3                                   # slow-motion suck-in
mix+=on*np.sin(2*np.pi*(46*up+42*.07*(1-np.exp(-up/.07))))*np.exp(-up/.42)*.85                 # low thump
mix+=on*sum(a*np.sin(2*np.pi*f*up)*np.exp(-up/d) for f,a,d in((410,.3,.06),(690,.2,.045),(1130,.12,.03)))  # hollow shell knock
mix+=on*norm(noise(1500,6000))*np.exp(-up/.02)*.45
mix+=on*norm(noise(60,160))*np.exp(-((u-.5)/.45)**2)*.25                                       # ripple rumble
for c in (39,93): mix+=norm(noise(500,3000))*np.exp(-((t-(c-1)/24)/.055)**2)*.13
mix=np.tanh(mix*1.2)*np.clip((T-t)/.15,0,1); mix=mix/abs(mix).max()*.84
w=wave.open('renders/a.wav','wb'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
fs=sorted(glob.glob('renders/f*.png')); assert len(fs)==120,len(fs)
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i renders/a.wav -vf noise=alls=3:allf=t -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest renders/durian-ujian.mp4'.split(),stdin=subprocess.PIPE)
for i,f in enumerate(fs,1):
    im=Image.open(f).convert('RGB').resize((1080,1920),Image.LANCZOS)
    for a,b,s in CAP:
        if a<=i<b:
            from PIL import ImageFilter
            sh=Image.new('L',im.size,0); d=ImageDraw.Draw(sh); cy=1800 if 39<=i<93 else 1490; xy=(540,cy); d.text((540,cy+5),s,font=font,anchor='mm',fill=190,stroke_width=3); im.paste((0,0,0),mask=sh.filter(ImageFilter.GaussianBlur(7))); ImageDraw.Draw(im).text(xy,s,font=font,anchor='mm',fill='white')
    p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0
