# python3 tools/scan.py framesdir : finds sudden jumps (outside the cuts) and dark / bright frames in f%05d.jpg
import subprocess,sys,re,numpy as np
T=open(__file__.rsplit('/',2)[0]+'/assets/timing.js').read(); C=eval(re.search(r'CUTS = (\[.*?\])',T)[1])
p=subprocess.run(f'ffmpeg -v error -framerate 30 -i {sys.argv[1]}/f%05d.jpg -vf scale=108:192 -pix_fmt gray -f rawvideo -',shell=True,capture_output=True); print(p.stderr.decode()[-500:])
a=np.frombuffer(p.stdout,np.uint8).reshape(-1,192,108).astype(float); cuts={round(c*30)+d for c in C for d in(-1,0,1)}; d=np.abs(np.diff(a,axis=0)).mean((1,2)); print(len(a),'frames')
for i,v in enumerate(d,1):
  if i in cuts: continue
  m=np.median(d[max(0,i-8):i+8])
  if v>2 and v>2.5*m+.7: print('jump',i,round(i/30,2),round(v,1),round(m,1))
m=a.mean((1,2)); print('dark',np.where(m<6)[0][:20],'bright',np.where(m>235)[0][:20],m.min(),m.max())
