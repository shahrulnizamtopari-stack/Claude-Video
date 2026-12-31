# How the portraits were cut (reference): DIR/src holds the originals (see CREDITS.md), DIR/c the raw background removal (rumah-pm-video/cover/potong.mjs).
# Only backgrounds are removed or extended; faces are not changed.
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
S=sys.argv[1]+"/"; P="assets/photos/"
def go(n,size=1100,fill=(),crop=None,blue=None):
    o=np.array(Image.open(S+"src/"+n+".png").convert("RGB")).astype(float); a=np.array(Image.open(S+"c/"+n+".png").convert("RGBA"))[...,3]/255.
    for p in fill: q=Image.new("L",a.shape[::-1],0); ImageDraw.Draw(q).polygon(p,fill=255); a=np.maximum(a,np.array(q.filter(ImageFilter.GaussianBlur(1.5)))/255.)
    l,k=nd.label(a>.3); keep=nd.binary_dilation(l==np.bincount(l.ravel())[1:].argmax()+1,iterations=6); a=a*keep; a=np.clip((a-.12)/.8,0,1)
    if blue: # hair edge over a blue flag: take the blue cast out of the strands
        x0,y0,x1,y1=blue; r=o[y0:y1,x0:x1]; g=r.mean(2,keepdims=True); m=np.clip((r[...,2:]-r[...,:1]-4)/14,0,1); o[y0:y1,x0:x1]=r*(1-m)+(g*np.array([1.03,1.0,.95]))*m
    core=a>.93; i=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); d=nd.distance_transform_edt(~core); m=((a<.93)&(d<9))[...,None]; o=np.where(m,o*.35+o[i[0],i[1]]*.65,o)
    if crop: o,a=o[:crop],a[:crop]
    im=Image.fromarray(np.dstack([np.clip(o,0,255),a*255]).astype(np.uint8)); im=im.crop(Image.fromarray(((a>.05)*255).astype(np.uint8)).getbbox()); im=im.resize((size,round(im.height*size/im.width)),Image.LANCZOS); im.save(P+n+"-cut.png"); print(f'"{n}-cut.png":{im.height}/{im.width},')
go("guterres",blue=(190,20,470,190))
go("grynspan",fill=[[(560,1010),(600,985),(640,985),(700,1190),(640,1290),(590,1290),(540,1180)]])
go("pollard")
go("dag",crop=1250)
# Nusseibeh: whole photo; the plain blue wall is extended to the left and upwards
im=Image.open(S+"src/nusseibeh.png").convert("RGB"); w,h=im.size; C=(1160,1500); sw=860; im2=im.resize((sw,round(h*sw/w)),Image.LANCZOS); x0,y0=C[0]-sw,238
q=im.crop((0,0,w,90)).resize(C,Image.BICUBIC).filter(ImageFilter.GaussianBlur(60)); m=np.zeros((im2.height,sw),float); yy,xx=np.mgrid[0:im2.height,0:sw]; m=np.clip(xx/110,0,1)*np.clip(yy/46,0,1); q.paste(im2,(x0,y0),Image.fromarray((m*255).astype(np.uint8))); q.save(P+"nusseibeh.jpg",quality=92); print("nusseibeh",q.size)
