"""Front + back picture of a person in A-pose -> rigged, textured GLB. Own method, no 3D service.
  python3 make_person.py dir_with_front.png_back.png out.glb        (front/back = RGBA cut-outs, see cutout.py)
Needs numpy scipy opencv pillow torch transformers (Depth Anything V2 Small, Apache-2.0, for nose / folds / toes)."""
import sys,json,struct,io,numpy as np,cv2
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import dijkstra
from PIL import Image
D,OUT=sys.argv[1:3]; ST=6; HM=1.70
F=cv2.imread(D+'/front.png',-1); B=cv2.imread(D+'/back.png',-1)[:,::-1]          # back mirrored = same x as front
def box(m): y,x=np.where(m); return x.min(),x.max(),y.min(),y.max()
mF=F[...,3]>127; x0,x1,y0,y1=box(mF); X0,X1,Y0,Y1=box(B[...,3]>127)
M=np.float32([[(x1-x0)/(X1-X0),0,x0-X0*(x1-x0)/(X1-X0)],[0,(y1-y0)/(Y1-Y0),y0-Y0*(y1-y0)/(Y1-Y0)]])
H,W=mF.shape; B=cv2.warpAffine(B,M,(W,H),flags=cv2.INTER_AREA); mpp=HM/(y1-y0); cx=(x0+x1)/2
# --- working grid
h,w=H//ST,W//ST; m=cv2.resize(mF.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)>.5
l,k=nd.label(m); m=l==1+np.argmax(nd.sum(m,l,range(1,k+1)))
K=1.288/ST; J=lambda a,b:np.array([a*K,b*K])                                     # joints read off the 1125x2000 picture
JN={'hips':J(562,1120),'spine':J(562,930),'chest':J(562,720),'neck':J(562,455),'head':J(562,405),'top':J(562,200)}
for s,f in(('R',lambda x:x),('L',lambda x:1125-x)):                             # picture left = his right
    JN.update({'shoulder'+s:J(f(395),555),'elbow'+s:J(f(262),785),'wrist'+s:J(f(147),950),'tip'+s:J(f(95),1100),
               'hip'+s:J(f(470),1140),'knee'+s:J(f(437),1425),'ankle'+s:J(f(432),1745),'toe'+s:J(f(400),1860)})
# --- inflate: laplace(u)=-2 gives a round section on limbs
idx=-np.ones(m.shape,int); ys,xs=np.where(m); n=len(ys); idx[m]=np.arange(n)
rows=[];cols=[]
for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
    j=idx[np.clip(ys+dy,0,h-1),np.clip(xs+dx,0,w-1)]; o=j>=0; rows.append(np.arange(n)[o]); cols.append(j[o])
r,c=np.concatenate(rows),np.concatenate(cols); A=sp.csr_matrix((np.ones(len(r)),(r,c)),(n,n))
u=spsolve((sp.identity(n)*4-A).tocsc(),np.full(n,2.)); z=np.sqrt(np.maximum(u,0))*ST*mpp
# --- bone weights by distance inside the silhouette, then diffused
bones=[('hips',None,'hips','spine'),('spine','hips','spine','chest'),('chest','spine','chest','neck'),('neck','chest','neck','head'),('head','neck','head','top')]
for s in'LR': bones+=[('arm'+s,'chest','shoulder'+s,'elbow'+s),('fore'+s,'arm'+s,'elbow'+s,'wrist'+s),('hand'+s,'fore'+s,'wrist'+s,'tip'+s),
                     ('thigh'+s,'hips','hip'+s,'knee'+s),('shin'+s,'thigh'+s,'knee'+s,'ankle'+s),('foot'+s,'shin'+s,'ankle'+s,'toe'+s)]
names=[b[0] for b in bones]; P=np.stack([xs,ys],1).astype(float); dist=[]
G=sp.csr_matrix((np.ones(len(r)),(r,c)),(n,n))
for nm,pa,a,b in bones:
    seg=np.linspace(JN[a],JN[b],40); src=np.unique([int(np.argmin(((P-q)**2).sum(1))) for q in seg])
    # torso bones own the whole width of the shirt, so measure them from a wide bar
    if nm in('spine','chest','hips'):
        hw={'hips':.10,'spine':.12,'chest':.125}[nm]/(ST*mpp); src=np.where((abs(P[:,0]-JN['hips'][0])<hw)&(P[:,1]<JN[a][1])&(P[:,1]>JN[b][1]))[0]
    dist.append(dijkstra(G,indices=src,min_only=True,unweighted=True))
dist=np.array(dist); own=dist.argmin(0); We=np.eye(len(bones))[own]
S=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(90): We=.5*We+.5*(S@We)
# --- thickness per body part: shirt is flatter than wide, head deeper than wide
k_={'hips':.80,'spine':.66,'chest':.66,'neck':1.15,'head':1.12}; f=np.array([k_.get(q,1.) for q in names]); ff=We@f
for _ in range(60): ff=S@ff
z=z*ff
# --- relief detail from a depth network
def detail(img):
    import torch
    from transformers import AutoImageProcessor,AutoModelForDepthEstimation
    q='depth-anything/Depth-Anything-V2-Small-hf'; pr=AutoImageProcessor.from_pretrained(q); net=AutoModelForDepthEstimation.from_pretrained(q)
    a=img[...,3:]/255.; rgb=(img[...,2::-1]*a+210*(1-a)).astype(np.uint8); res=np.zeros(img.shape[:2],np.float32); wt=res.copy()
    for ya in (0,(H-W)//3,2*(H-W)//3,H-W):                                         # square tiles keep more detail
        with torch.no_grad(): d=net(**pr(Image.fromarray(rgb[ya:ya+W]),return_tensors='pt',size={'height':770,'width':770})).predicted_depth[0].numpy()
        d=cv2.resize(d,(W,W)); mm=img[ya:ya+W,:,3]>127; d=(d-np.median(d[mm]))/(np.percentile(d[mm],95)-np.percentile(d[mm],5)+1e-6)
        e=np.minimum(np.arange(W)+1,W-np.arange(W))[:,None]/W; res[ya:ya+W]+=d*e; wt[ya:ya+W]+=e
    d=cv2.resize(res/wt,(w,h),interpolation=cv2.INTER_AREA); mk=m.astype(np.float32); g=lambda t,s:cv2.GaussianBlur(t*mk,(0,0),s)/np.maximum(cv2.GaussianBlur(mk,(0,0),s),1e-3)
    d=g(d,.7)-g(d,9); d=d[m]; return np.clip(d/(np.std(d)*3+1e-9),-1,1)
inner=np.clip(nd.distance_transform_edt(m)[m]/5,0,1); hd=We[:,names.index('head')]
dF,dB=detail(F),detail(B); zf=z+dF*inner*(.006+.012*hd); zb=-z-dB*inner*.006
# feet: toes reach forward
foot=We[:,names.index('footL')]+We[:,names.index('footR')]; t=np.clip((ys-JN['ankleL'][1])/(h*y1/H-JN['ankleL'][1]),0,1); t=t*t*(3-2*t); zf+=.13*t; zb+=.02*t
# --- solid between the two sheets -> one closed skin (marching cubes)
from skimage.measure import marching_cubes
px=(xs*ST+ST/2-cx)*mpp; vx=ST*mpp; Z=np.arange(zb.min()-4*vx,zf.max()+4*vx,vx)
mid=(zf+zb)/2; hf=np.maximum((zf-zb)/2,vx*.9); occ=np.zeros((h,w,len(Z)),np.float32); occ[ys,xs]=np.clip((hf[:,None]-abs(Z[None]-mid[:,None]))/vx+.5,0,1)
occ=nd.gaussian_filter(occ,(.9,.9,1.1)); q,T,_,_=marching_cubes(occ,.42)
V=np.stack([(q[:,1]*ST+ST/2-cx)*mpp,(y1-(q[:,0]*ST+ST/2))*mpp,Z[0]+q[:,2]*vx],1)
Nv=len(V); E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); Ad=sp.csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(Nv,Nv)); Ad.data[:]=1; Lp=sp.diags(1/np.maximum(np.asarray(Ad.sum(1)).ravel(),1))@Ad
for t_ in(.5,-.52)*5: V=V+t_*(Lp@V-V)                                            # removes the steps, keeps the volume
q=np.stack([((y1-V[:,1]/mpp)-ST/2)/ST,(V[:,0]/mpp+cx-ST/2)/ST],1)   # picture position after smoothing, or the stripes wobble
Nf=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
vol=np.einsum('ij,ij->i',V[T[:,0]],np.cross(V[T[:,1]],V[T[:,2]])).sum()
if vol<0: T=T[:,::-1]; Nf=-Nf
N=np.zeros_like(V)
for i in range(3): np.add.at(N,T[:,i],Nf)
N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
# every triangle takes its colour from the picture it faces; split the vertices along that border
sm=N[:,2].copy()
for _ in range(12): sm=.5*sm+.5*(Lp@sm)
back=(sm[T].mean(1)<0).astype(int); key=T+Nv*back[:,None]; uq,inv=np.unique(key,return_inverse=True); T=inv.reshape(T.shape); src=uq%Nv; isb=uq>=Nv; V,N,q=V[src],N[src],q[src]
# --- texture atlas: front | back, colours pulled in from the edge so no grey leaks
def tex(img):
    a=img[...,3]>127; a=nd.binary_erosion(a,iterations=5); i=nd.distance_transform_edt(~a,return_distances=False,return_indices=True); return img[...,2::-1][i[0],i[1]]
cy0,cy1=y0-8,y1+8; cx0,cx1=x0-8,x1+8; at=np.hstack([tex(F)[cy0:cy1,cx0:cx1],tex(B)[cy0:cy1,cx0:cx1]]); bio=io.BytesIO(); Image.fromarray(at).save(bio,'JPEG',quality=93); img=bio.getvalue()
uu=np.clip((q[:,1]*ST+ST/2-cx0)/(cx1-cx0),.002,.998)/2+.5*isb; vv=np.clip((q[:,0]*ST+ST/2-cy0)/(cy1-cy0),0,1); UV=np.stack([uu,vv],1)
near=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); yi,xi=np.clip(np.rint(q[:,0]).astype(int),0,h-1),np.clip(np.rint(q[:,1]).astype(int),0,w-1); We=We[idx[near[0][yi,xi],near[1][yi,xi]]]
o=np.argsort(-We,1)[:,:4]; ww=np.take_along_axis(We,o,1); ww/=ww.sum(1,keepdims=True)
# --- GLB
def j3(nm): p=JN[nm]; i=int(np.argmin(((P-p)**2).sum(1))); return np.array([(p[0]*ST-cx)*mpp,(y1-p[1]*ST)*mpp,(zf[i]+zb[i])/2 if 'toe' not in nm else .05])
W3=[j3(b[2]) for b in bones]; buf=b'';views=[];acc=[]
def add(arr,ct,ty,tgt=None,mm=False):
    global buf
    buf+=b'\0'*(-len(buf)%4); d=arr.tobytes(); v={'buffer':0,'byteOffset':len(buf),'byteLength':len(d)}; v.update({'target':tgt} if tgt else {}); buf+=d; views.append(v)
    e={'bufferView':len(views)-1,'componentType':ct,'count':len(arr),'type':ty}; e.update({'min':arr.min(0).tolist(),'max':arr.max(0).tolist()} if mm else {}); acc.append(e); return len(acc)-1
f4=lambda x:x.astype('<f4'); at_={'POSITION':add(f4(V),5126,'VEC3',34962,True),'NORMAL':add(f4(N),5126,'VEC3',34962),'TEXCOORD_0':add(f4(UV),5126,'VEC2',34962),'JOINTS_0':add(o.astype('<u2'),5123,'VEC4',34962),'WEIGHTS_0':add(f4(ww),5126,'VEC4',34962)}
ix=add(T.astype('<u4').ravel(),5125,'SCALAR',34963); ib=[]
for p in W3: mt=np.eye(4);mt[:3,3]=-p; ib.append(mt.T.ravel())
ibm=add(f4(np.array(ib)),5126,'MAT4'); buf+=b'\0'*(-len(buf)%4); views.append({'buffer':0,'byteOffset':len(buf),'byteLength':len(img)}); buf+=img; buf+=b'\0'*(-len(buf)%4)
nodes=[]
for i,(nm,pa,_,_2) in enumerate(bones):
    p=W3[i]-(W3[names.index(pa)] if pa else 0); nd_={'name':nm,'translation':p.tolist()}; ch=[k for k,b in enumerate(bones) if b[1]==nm]; nd_.update({'children':ch} if ch else {}); nodes.append(nd_)
nodes.append({'name':'orang','mesh':0,'skin':0})
g={'asset':{'version':'2.0','generator':'make_person.py'},'scene':0,'scenes':[{'nodes':[0,len(nodes)-1]}],'nodes':nodes,'meshes':[{'primitives':[{'attributes':at_,'indices':ix,'material':0}]}],
 'skins':[{'joints':list(range(len(bones))),'inverseBindMatrices':ibm,'skeleton':0}],'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.85}}],
 'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987}],'images':[{'bufferView':len(views)-1,'mimeType':'image/jpeg'}],'bufferViews':views,'accessors':acc,'buffers':[{'byteLength':len(buf)}]}
js=json.dumps(g).encode(); js+=b' '*(-len(js)%4); open(OUT,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
print('verts',len(V),'tris',len(T),'MB',round(len(buf)/1e6,1),'depth',V[:,2].min().round(3),V[:,2].max().round(3))
