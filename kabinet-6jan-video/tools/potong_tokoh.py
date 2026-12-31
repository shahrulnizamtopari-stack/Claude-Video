# How the portraits were cut (reference): DIR holds the originals (see CREDITS.md) and DIR/c the raw background removal (rumah-pm-video/cover/potong.mjs).
# Only the background is removed and tidied; faces are not changed.
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd
S=sys.argv[1]+"/"; P="assets/photos/"
def big(m): l,n=nd.label(m); return nd.binary_fill_holes(l==np.bincount(l.ravel())[1:].argmax()+1)
def poly(sh,pts): q=Image.new("L",sh[::-1],0); ImageDraw.Draw(q).polygon(pts,fill=1); return np.array(q)>0
def go(n,out,rm=(),add=(),thin=(),crop=None,er=2,size=1100):
    o=np.array(Image.open(S+n+".png").convert("RGB")); a=np.array(Image.open(S+"c/"+n+".png").convert("RGBA"))[...,3]/255.; m=a>.55
    for p in add: m|=poly(m.shape,p)
    for p in rm: m&=~poly(m.shape,p)
    for p in thin: q=poly(m.shape,p); m=np.where(q,nd.binary_erosion(m,iterations=6),m)
    if crop: m[crop:]=0; m=m[:crop]; o=o[:crop]
    m=big(nd.binary_opening(m,iterations=2)); m=nd.binary_erosion(m,iterations=er,border_value=1)
    core=nd.binary_erosion(m,iterations=3,border_value=1); i=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); o=np.where(core[...,None],o,o[i[0],i[1]])
    s=np.clip(nd.gaussian_filter(m.astype(float),1.2,mode="nearest")*1.5-.25,0,1)
    im=Image.fromarray(np.dstack([o,s*255]).astype(np.uint8)); im=im.crop(im.getbbox()); im=im.resize((size,round(im.height*size/im.width)),Image.LANCZOS); im.save(P+out); print(f'"{out}":[{im.width},{im.height}],')
go("khaled1","khaled-cut.png",rm=[[(594,250),(596,285),(604,312),(603,330),(595,362),(572,403),(657,564),(756,595),(756,250)],[(0,480),(0,684),(80,647),(172,606),(172,480)]],add=[[(0,686),(80,649),(172,608),(262,580),(300,600),(533,490),(554,512),(593,551),(657,569),(756,598),(756,1004),(0,1004)]])
go("johari","johari-cut.png",crop=1090,rm=[[(900,0),(1150,0),(1150,1250),(900,1250)]])
go("nor2","noraini-cut.png",crop=960)
go("azalina","azalina-cut.png",rm=[[(240,0),(262,150),(300,134),(340,119),(384,115),(428,117),(464,124),(498,143),(530,175),(549,210),(559,245),(566,275),(700,275),(700,0)],[(199,584),(235,510),(285,510),(262,539),(240,584)]],thin=[[(100,120),(300,120),(300,345),(100,345)]])
go("kurup","kurup-cut.png")
f=lambda L:[(x/1.0536,y/1.0536) for x,y in L]
go("tokmat","tokmat-cut.png",rm=[f([(0,0),(290,0),(290,106),(258,133),(226,150),(207,185),(200,240),(207,300),(214,360),(227,420),(252,470),(267,510),(282,550),(300,582),(250,620),(150,665),(110,690),(85,740),(70,1034),(0,1034)])])
go("ksnc","ksn-cut.png")
