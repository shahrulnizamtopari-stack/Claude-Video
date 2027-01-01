# python tools/tex_fix.py raw.jpg outdir : calmer colours outside the photo outline (arms and sides), browner feet, and a second map with closed eyes
import cv2,numpy as np,sys
a=cv2.imread(sys.argv[1]).astype(np.float32); H,W=a.shape[:2]; k=W/2072; M={'shirt':(88,80,140),'skin':(78,108,160),'dark':(44,44,45)}
# outline = where the picture has fine detail; the filled area outside is flat rays
m=np.array([[0.114,0.587,0.299]]); hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2HSV)
poly=lambda pts,dx=0:np.array([[(x+dx)*k,y*k] for x,y in pts],np.int32)
F=[(430,40),(520,8),(600,40),(608,150),(600,200),(582,262),(700,325),(760,450),(830,560),(892,645),(940,780),(1000,860),(1022,960),(990,960),(965,890),(930,840),(880,760),(820,690),(740,570),(695,545),(692,780),(697,930),(705,1200),(708,1540),(680,1570),(690,1690),(738,1760),(700,1783),(640,1775),(620,1560),(590,1540),(517,1060),(445,1540),(415,1560),(410,1690),(385,1770),(300,1775),(310,1740),(355,1680),(360,1560),(322,1545),(332,1200),(338,930),(346,780),(345,545),(310,570),(215,690),(150,760),(95,840),(75,890),(40,960),(18,960),(25,860),(80,760),(145,640),(210,545),(280,420),(330,325),(450,262),(440,200),(428,150)]
B=[(1465,40),(1555,8),(1640,40),(1645,150),(1630,230),(1665,290),(1755,350),(1800,450),(1880,570),(1935,655),(1985,780),(2040,870),(2060,965),(2030,960),(2005,870),(1950,800),(1865,700),(1780,590),(1740,545),(1735,780),(1728,960),(1735,1200),(1750,1540),(1715,1575),(1720,1690),(1740,1770),(1680,1775),(1665,1580),(1640,1560),(1554,1060),(1470,1560),(1440,1580),(1440,1775),(1385,1765),(1395,1690),(1385,1575),(1355,1540),(1370,1200),(1375,960),(1375,780),(1372,545),(1330,590),(1240,700),(1160,780),(1110,860),(1085,965),(1060,960),(1070,860),(1120,760),(1170,650),(1220,570),(1290,450),(1345,350),(1445,290),(1480,230),(1463,150)]
mask=np.zeros((H,W),np.float32); cv2.fillPoly(mask,[poly(F),poly(B)],1); mask=cv2.erode(mask,np.ones((9,9))); mask=cv2.GaussianBlur(mask,(0,0),7*k)[...,None]
C=np.stack([np.array(v,np.float32) for v in M.values()]+[np.array((27,26,25),np.float32)]); yy,xx=np.mgrid[0:H,0:W]/k; px=np.where(xx<1036,xx,xx-1036); lab=np.where(yy<250,np.where(yy<135,3,1),np.where(yy<955,0,np.where(yy<1560,2,1)))   # shirt 0, skin 1, trousers 2, hair 3
arm=((px<300)&(yy>640+(px-145)*.68))|((px>745)&(yy>690-(px-822)*.64)); lab[arm&(yy>600)]=1
hard=(mask[...,0]>.5).astype(np.uint8); _,L=cv2.distanceTransformWithLabels(1-hard,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); idx=np.zeros(L.max()+1,np.int64); idx[L[hard>0]]=lab[hard>0]; flat=C[idx[L]]; flat=cv2.GaussianBlur(flat,(0,0),3*k)
b=a*mask+(flat*.85+a*.15)*(1-mask)
y=np.arange(H)[:,None,None]/k; x=np.arange(W)[None,:,None]/k; ft=np.clip((y-1600)/70,0,1); b=b*(1-ft*.45)+np.array([48,72,112],np.float32)*ft*.45   # dust on the feet
cv2.imwrite(sys.argv[2]+'/orang_buka.jpg',b,[1,88]); c=b.copy()
for cx,cy in ((481,143),(552,143)):
    X=int(cx*k);Y=int(cy*k); rx=int(27*k);ry=int(13*k); h,wd=int(18*k),int(36*k); src=c[Y+int(20*k)-h//2:Y+int(20*k)+h//2+1,X-wd:X+wd+1]; lid=cv2.resize(cv2.GaussianBlur(src,(0,0),6*k),(2*wd+1,2*h+1)); yy,xx=np.mgrid[-h:h+1,-wd:wd+1]; q=np.clip(1.5-np.sqrt((xx/rx)**2+(yy/ry)**2),0,1)/.5; q=np.clip(q,0,1)[...,None]; sh=(1-.16*np.exp(-((yy+ry*.6)/(ry*.5))**2))[...,None]; R=c[Y-h:Y+h+1,X-wd:X+wd+1]; R[:]=R*(1-q)+lid*sh*q
    L=np.exp(-((yy-(ry*.45-(xx/rx)**2*ry*.55))/(1.7*k))**2)*np.clip(1.15-np.abs(xx)/rx,0,1)**.5; R[:]=R*(1-.8*L[...,None])+np.array([22,26,34])*.8*L[...,None]
cv2.imwrite(sys.argv[2]+'/orang_pejam.jpg',c,[1,88])
