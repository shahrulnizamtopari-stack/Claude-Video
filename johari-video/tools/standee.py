#!/usr/bin/env python3
"""Photo cut-out -> board-game standee: crop to head and chest, white sticker edge. Faces are not edited.
usage: standee.py cut.png out.png [crop bottom 0..1] [grey] ["erase:x,y x,y …"]   erase = background left in the cut-out (flags, other people), in output pixels"""
import sys; import numpy as np; from PIL import Image, ImageFilter
im=Image.open(sys.argv[1]).convert("RGBA"); b=float(sys.argv[3]) if len(sys.argv)>3 else 1; a=np.array(im); ys,xs=np.where(a[...,3]>128)
im=im.crop((xs.min(),ys.min(),xs.max()+1,int(ys.min()+(ys.max()-ys.min())*b))); W=700; im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
for s in sys.argv[4:]:
    if s.startswith("erase:"):
        from PIL import ImageDraw
        al=im.split()[3]; ImageDraw.Draw(al).polygon([tuple(float(v)-26 for v in q.split(",")) for q in s[6:].split()],fill=0); im.putalpha(al.filter(ImageFilter.GaussianBlur(.8)))
P=26; c=Image.new("RGBA",(W+2*P,im.height+P),(0,0,0,0)); m=Image.new("L",c.size,0); al=im.split()[3].point(lambda v:255 if v>120 else 0); m.paste(al,(P,P)); 
e=m
for _ in range(6): e=e.filter(ImageFilter.MaxFilter(7))
e=e.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v:max(0,min(255,(v-100)*5)))
if "grey" in sys.argv: g=im.convert("LA").convert("RGBA"); g.putalpha(im.split()[3]); im=g
o=Image.new("RGBA",c.size,(240,242,239,0)); o.paste((240,242,239,255),(0,0),e); o.alpha_composite(im,(P,P)); o.putalpha(e); o.save(sys.argv[2]); print(sys.argv[2],o.size)
