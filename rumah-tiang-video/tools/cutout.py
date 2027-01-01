# python3 cutout.py front.jpg back.jpg outdir
import sys
# cut the man out of the plain grey background -> front/back RGBA, same crop
import cv2,numpy as np
from scipy import ndimage as nd
OUT=sys.argv[3]+'/'
for n,f in(('front',sys.argv[1]),('back',sys.argv[2])):
    im=cv2.imread(f);h,w=im.shape[:2];print(n,im.shape)
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(float)
    # background is neutral & light; person is coloured or dark
    chroma=np.hypot(lab[...,1]-128,lab[...,2]-128); 
    sure=(chroma>14)|(lab[...,0]<95)
    g=np.full((h,w),cv2.GC_BGD,np.uint8)
    near=nd.binary_dilation(sure,iterations=14); g[near]=cv2.GC_PR_BGD; g[sure]=cv2.GC_PR_FGD; g[nd.binary_erosion(sure,iterations=6)]=cv2.GC_FGD
    cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    m=(g==1)|(g==3); l,k=nd.label(m); m=l==1+np.argmax(nd.sum(m,l,range(1,k+1)))
    m=nd.binary_fill_holes(m); ys,xs=np.where(m); print(xs.min(),xs.max(),ys.min(),ys.max())
    a=cv2.GaussianBlur((m*255).astype(np.uint8),(3,3),0)
    cv2.imwrite(OUT+n+'.png',np.dstack([im,a]))
    c=(im*(a[...,None]/255.)+np.array([0,200,0])*(1-a[...,None]/255.)).astype(np.uint8); cv2.imwrite(OUT+n+'_chk.jpg',c)
