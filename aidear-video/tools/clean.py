"""Clean leftovers in the alpha, hide names, trim, trace the patch outline -> assets/patch/*.png + patches.js"""
import cv2,json,numpy as np,os
os.makedirs('assets/patch',exist_ok=True)
off=lambda P,dx,dy:[(x+dx,y+dy) for x,y in P]
CUT={'scrunchie':[off([(-100,-50),(760,-50),(760,60),(480,110),(455,85),(420,70),(385,68),(355,80),(338,100),(328,130),(318,170),(270,170),(263,125),(248,88),(220,56),(188,38),(150,38),(108,58),(85,92),(58,128),(25,160),(-30,175)],394,794),
 off([(470,90),(630,60),(640,100),(600,125),(577,150),(568,180),(570,215),(580,255),(582,272),(572,278),(556,278),(545,250),(520,208),(497,172),(484,135)],394,794)],
 'tudung':[off([(352,600),(720,600),(720,1137),(600,1137),(566,1085),(562,1040),(552,1018),(530,1012),(500,1010),(440,1000),(418,960),(412,870),(396,845),(380,820),(360,780),(345,720)],494,-138)]}
out={}
for k in 'tudung tshirt cardigan opah palazo sling tote scrunchie'.split():
    im=cv2.imread(f'assets/cut/{k}.png',-1);f=im.shape[1]/1500
    a=im[...,3].copy()
    for P in CUT.get(k,[]): 
        m=np.zeros_like(a);cv2.fillPoly(m,[(np.array(P)*f).astype(int)],255);a=np.minimum(a,255-cv2.GaussianBlur(m,(0,0),1.5))
    if k=='scrunchie':
        x0,y0,x1,y1=[int(v*f) for v in (600,1015,720,1120)]
        r=im[y0:y1,x0:x1].astype(int);g=((r[...,1]-r[...,2]>8)|(r[...,:3].max(2)<50)).astype('uint8')*255
        g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((9,9)));g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((7,7)))
        a[y0:y1,x0:x1]=np.maximum(a[y0:y1,x0:x1],cv2.GaussianBlur(g,(0,0),1.2))
    n,l,st,_=cv2.connectedComponentsWithStats((a>100).astype('uint8'))
    big=1+np.argmax(st[1:,4]);keep=cv2.dilate((l==big).astype('uint8'),np.ones((7,7)));a=a*keep
    im[...,3]=a
    ys,xs=np.where(a>20);p=int(70*f);H,W=a.shape
    bottom=ys.max()>=H-4
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    im=im[y0:y1,x0:x1];im=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_CONSTANT,value=(0,0,0,0))
    s=1700/im.shape[0];im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    m=(im[...,3]>110).astype('uint8')*255
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45));d=cv2.dilate(m,e);d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
    d=(cv2.GaussianBlur(d,(0,0),9)>127).astype('uint8')
    c=max(cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0]
    cv2.imwrite(f'assets/patch/{k}.png',im)
    out[k]={'w':im.shape[1],'h':im.shape[0],'pts':c[::6].tolist()}
im=cv2.imread('assets/cut/sign.png',-1);cv2.imwrite('assets/patch/sign.png',im)
open('assets/patch/patches.js','w').write('export const PATCH='+json.dumps(out,separators=(',',':')))
print({k:(v['w'],v['h'],len(v['pts'])) for k,v in out.items()})
