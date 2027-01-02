"""logo sign + floral swatch"""
import cv2,numpy as np
im=cv2.imread('assets/cut/sign.png',-1);a=im[...,3].copy()
a[:,:62]=0;cv2.fillPoly(a,[np.array([(905,670),(930,655),(1000,650),(1085,640),(1095,760),(905,760)],np.int32)],0)
m=(a>60).astype('uint8');n,l,s,_=cv2.connectedComponentsWithStats(m);k=1+np.argmax(s[1:,4]);a[cv2.dilate((l==k).astype('uint8'),np.ones((3,3)))==0]=0
im[...,3]=a;ys,xs=np.where(a>30);cv2.imwrite('assets/patch/sign.png',im[ys.min():ys.max()+1,xs.min():xs.max()+1])
o=cv2.imread('assets/photos/opah.jpg');cv2.imwrite('assets/patch/floral.jpg',cv2.resize(o[770:930,360:560],None,fx=3.6,fy=3.6,interpolation=cv2.INTER_CUBIC))
# logo -> clean white mask, mark and wordmark
g=cv2.imread('assets/patch/logo_src.jpg').astype(float);w=g[...,1]  # pink G~177, white 255
w=np.clip((w-185)/62,0,1);f=2048/w.shape[0]
w=cv2.GaussianBlur(cv2.resize(w,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC),(0,0),2.6);w=np.clip((w-.5)*3.2+.5,0,1)
H=w.shape[0]
w[:int(.03*H)]=0;w[int(.97*H):]=0;w[:,:int(.03*H)]=0;w[:,int(.97*H):]=0
for n,(a,b) in {'mark':(.1,.54),'word':(.54,.8)}.items():
    m=w[int(a*H):int(b*H)];ys,xs=np.where(m>.3);m=m[ys.min()-4:ys.max()+5,xs.min()-4:xs.max()+5];m=cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_CONSTANT,value=0)
    o=np.full(m.shape+(4,),255,'uint8');o[...,3]=m*255;cv2.imwrite(f'assets/patch/{n}.png',o);print(n,m.shape)
