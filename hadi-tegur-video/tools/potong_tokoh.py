# How the three portraits were cut (kept for reference): a/b/c.jpg = originals from CREDITS.md, *-cut.png = raw background removal (rumah-pm-video/cover/potong.mjs)
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd
P=sys.argv[1]
def big(m): l,n=nd.label(m); return nd.binary_fill_holes(l==np.bincount(l.ravel())[1:].argmax()+1)
def save(rgb,a,f,size):
    m=a>.5; core=nd.binary_erosion(m,iterations=3); i=nd.distance_transform_edt(~core,return_distances=False,return_indices=True)
    rgb=np.where(core[...,None],rgb,rgb[i[0],i[1]])
    im=Image.fromarray(np.dstack([rgb,(a*255)]).astype(np.uint8)); im=im.crop(im.getbbox()); im=im.resize((size,round(im.height*size/im.width)),Image.LANCZOS); im.save(P+f); print(f,im.size)
# Hadi: add the robe back by its outline, cut above the laptop
o=np.array(Image.open('a.jpg').convert('RGB')); a=np.array(Image.open('a-cut.png').convert('RGBA'))[...,3]/255.
a[1010:]=np.where(a[1010:]>.5,a[1010:],0)
k=.7977; f=lambda L:[((x-4)/k,(y-4)/k+940) for x,y in L]
r=Image.new('L',(1379,1700),0); d=ImageDraw.Draw(r)
d.polygon(f([(-9,147),(60,145),(92,141),(107,112),(130,101),(190,108),(230,110),(280,94),(320,240),(330,640),(-9,640)]),fill=255)
d.polygon(f([(790,140),(860,136),(915,147),(990,168),(1045,193),(1085,218),(1120,250),(1120,640),(790,640),(820,300)]),fill=255)
r=nd.gaussian_filter(np.array(r)/255.,2.2); a=np.maximum(a,r); a=a*nd.binary_dilation(big(a>.5),iterations=2)
save(o[:1598],a[:1598],'hadi-cut.png',1200)
# Saifuddin: flag star and yellow outline out
o=np.array(Image.open('b.jpg').convert('RGB')); a=np.array(Image.open('b-cut.png').convert('RGBA'))[...,3]/255.; R,G,B=[o[...,i].astype(float) for i in range(3)]
yel=(G>.68*R)&(B<.62*R)&(R>95); z=np.zeros(a.shape,bool); q=Image.new('L',(707,943),0);ImageDraw.Draw(q).polygon([(444,480),(463,449),(565,398),(605,500),(565,545),(474,527)],fill=1);z=np.array(q)>0; m=(a>.6)&~(nd.binary_dilation(yel&z,iterations=3)&z)
b=m&~nd.binary_erosion(m,iterations=9); top=np.zeros_like(z); top[:215]=1; m&=~(nd.binary_dilation(yel,iterations=1)&b&top); m=big(nd.binary_opening(m,iterations=2)); m=nd.binary_erosion(m,iterations=1)|(np.arange(m.shape[0])[:,None]>930)&m
e=(m&~nd.binary_erosion(m,iterations=12))&nd.binary_dilation((G>.72*R)&(B<.75*R)&(R>70),iterations=2)&(np.arange(m.shape[0])[:,None]<215)&(np.arange(m.shape[1])[None]>440); o=np.where(e[...,None],(np.minimum(R,60)*.75)[...,None],o)
save(o,np.clip(nd.gaussian_filter(m.astype(float),1.1)*1.5-.25,0,1),'saif-cut.png',1060)
o=np.array(Image.open('c.jpg').convert('RGB')); a=np.array(Image.open('c-cut.png').convert('RGBA'))[...,3]/255.; m=nd.binary_erosion(big(a>.5),iterations=2)
save(o,np.clip(nd.gaussian_filter(m.astype(float),1.2)*1.4-.2,0,1),'zul-cut.png',1200)
