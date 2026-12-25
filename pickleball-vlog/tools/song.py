"""Fit "Ocean Breeze" (HoliznaCC0, CC0) to the edit grid: 85 BPM -> 19 frames a beat (94.7 BPM, varispeed).
Song beat 4 lands on the first paddle hit, so its own drop (beat 16) lands on the serve hit (edit beat 12)."""
import numpy as np, subprocess, os
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); SR=48000
T0,BT,FPS=22,19,30; B=60/85; b=BT/FPS; DUR=(T0+40*BT+22)/FPS
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/audio/ocean-breeze-src.mp3','-ar',str(SR),'-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
lo=sosfilt(butter(4,120,'low',fs=SR,output='sos'),x.mean(1)); e=np.abs(lo)
# exact grid phase from the first kicks after the drop (each is a clean onset)
off=[]
for q in (16,18,20,22,24,26,28,30):
    i=int((q*B-.06)*SR); w=e[i:i+int(.2*SR)]; w=np.convolve(w,np.ones(96)/96,'same'); off.append(np.argmax(w>.25*w.max())/SR-.06)
ph=float(np.median(off)); print('kick offsets ms',[round(o*1000) for o in off])
t=np.arange(int(DUR*SR))/SR; src=(4*B+ph+(t-T0/FPS)*B/b)*SR
y=np.stack([np.interp(src,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
low=sosfilt(butter(2,150,'low',fs=SR,output='sos'),y,axis=0); top=sosfilt(butter(1,2500,'high',fs=SR,output='sos'),y,axis=0)
y=y-low*.38+top*.7                                              # less boom, more ukulele: it has to work on a phone speaker
fi=np.clip((t-(T0/FPS-.012))/.012,0,1)                         # silent until the first hit
o=T0/FPS+28*b; soft=np.clip((t-o)/.8,0,1); y=y*(1-.22*soft)[:,None]    # ease back for the cool-down
fo=np.where(t>T0/FPS+36*b,np.cos(np.clip((t-T0/FPS-36*b)/(DUR-T0/FPS-36*b),0,1)*np.pi/2)**1.3,1)
y*=(fi*fo)[:,None]; y*=1.45/np.abs(y).max(); y=np.tanh(y)*.8               # gentle tape-style limiting, level with the first bed
wavfile.write('assets/audio/song.wav',SR,(y*32767).astype(np.int16))
