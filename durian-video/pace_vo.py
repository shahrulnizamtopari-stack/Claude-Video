"""Shortens the long silences in audio/vo.wav (the voice itself is never stretched) -> audio/vo_paced.wav + timing.json"""
import wave, json, numpy as np
w=wave.open('audio/vo.wav'); SR=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
CUT=[(3.248,4.43,.42),(7.153,7.567,.26),(9.893,11.009,.45),(14.214,15.144,.40),(20.403,21.146,.42),(22.011,22.666,.38),(23.364,24.194,.45),(26.764,27.14,.26),(29.616,30.537,.50),(33.995,34.706,.42),(34.896,35.283,.25)]
keep=[];p=0
for s,e,t in CUT: keep.append((p,s+t/2)); p=e-t/2
keep.append((p,len(a)/SR)); out=[]; f=int(.008*SR)
for s,e in keep:
    x=a[int(s*SR):int(e*SR)].copy(); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); out.append(x)
o=np.concatenate(out); v=wave.open('audio/vo_paced.wav','wb'); v.setparams((1,2,SR,0,'NONE','')); v.writeframes(o.astype('<i2').tobytes()); v.close()
def m(t):
    c=0
    for s,e in keep:
        if t<=e: return round(c+max(0,t-s),2)
        c+=e-s
    return round(c,2)
# line, start and end in the original recording (speech edges from the silence scan)
L=[('Kalau durian jatuh atas kepala, helmet motor boleh tahan tak?',0,3.25),('Durian tiga kilo, jatuh dari sepuluh meter,',4.43,7.15),('laju dia dekat lima puluh kilometer sejam.',7.57,9.89),
('Tanpa helmet, semua hentaman tu kena satu titik kecil.',11.01,14.21),('Dengan helmet, cangkerang dia sebarkan hentaman,',15.14,17.81),('dan gabus dalam dia hancur untuk serap tenaga.',18.16,20.40),('Jadi selamat?',21.15,22.01),('Belum tentu.',22.67,23.36),
('Di Segamat, seorang lelaki buta mata kiri,',24.19,26.76),('sebab dia tengah dongak masa durian jatuh kena muka.',27.14,29.62),('Jadi bawah pokok durian, pakai helmet, dan jangan dongak.',30.54,33.99),('Ha, tahu dah dok sekarang?',34.71,36.1)]
T=[dict(text=t,start=m(s),end=m(e)) for t,s,e in L]; json.dump(dict(duration=round(len(o)/SR,2),lines=T),open('timing.json','w'),ensure_ascii=False,indent=1)
print(len(o)/SR); [print(x['start'],x['end'],x['text']) for x in T]
