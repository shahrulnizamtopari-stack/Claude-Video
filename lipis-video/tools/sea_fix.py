# The satellite mosaic has no data far from shore: it is filled with one flat blue that ends in a hard edge.
# Feather the real sea into that flat blue. Run once after prep_geo.py: python3 tools/sea_fix.py
import numpy as np
from PIL import Image,ImageFilter
f='assets/tex/w9.jpg';im=Image.open(f).convert('RGB');a=np.asarray(im).astype(float);H,W=a.shape[:2]
sm=np.asarray(im.filter(ImageFilter.GaussianBlur(3))).astype(float)
ref=np.median(sm[int(.12*H):int(.4*H),int(.88*W):].reshape(-1,3),0);print('fill',ref)
m=(np.abs(sm-ref).max(2)<7).astype('u1')*255
M=Image.fromarray(m).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))
s=M.resize((W//4,H//4),Image.BOX).point(lambda v:255 if v>127 else 0)
s=s.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))  # drops small look-alikes near the coast
w=np.zeros((H//4,W//4));g=s;N=26
for k in range(N):                                     # rings outwards: weight 1 -> 0
    w=np.maximum(w,(np.asarray(g)>127)*(1-k/N));g=g.filter(ImageFilter.MaxFilter(3))
w=Image.fromarray((w*255).astype('u1')).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(10));w=np.asarray(w).astype(float)/255;w=w*w*(3-2*w)
sea=np.clip((sm[...,2]-sm[...,1]+14)/18,0,1);sea=np.asarray(Image.fromarray((sea*255).astype('u1')).filter(ImageFilter.GaussianBlur(4))).astype(float)/255  # never tint land
turq=w>.35;sea=np.where(turq,1,sea)
w=(w*sea)[...,None];o=a*(1-w)+ref*w
Image.fromarray(np.clip(o,0,255).astype('u1')).save(f,quality=92)
