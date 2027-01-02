"""logo sign + floral swatch"""
import cv2,numpy as np
im=cv2.imread('assets/cut/sign.png',-1);a=im[...,3].copy()
a[:,:62]=0;cv2.fillPoly(a,[np.array([(905,670),(930,655),(1000,650),(1085,640),(1095,760),(905,760)],np.int32)],0)
m=(a>60).astype('uint8');n,l,s,_=cv2.connectedComponentsWithStats(m);k=1+np.argmax(s[1:,4]);a[cv2.dilate((l==k).astype('uint8'),np.ones((3,3)))==0]=0
im[...,3]=a;ys,xs=np.where(a>30);cv2.imwrite('assets/patch/sign.png',im[ys.min():ys.max()+1,xs.min():xs.max()+1])
o=cv2.imread('assets/photos/opah.jpg');cv2.imwrite('assets/patch/floral.jpg',cv2.resize(o[770:930,360:560],None,fx=3.6,fy=3.6,interpolation=cv2.INTER_CUBIC))
