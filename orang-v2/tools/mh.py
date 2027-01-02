# MakeHuman data (CC0) without MakeHuman: base mesh, targets, fitted clothes, skeleton
import numpy as np, json, glob, os
D='/home/user/makehumancommunity/makehuman/makehuman/data/'; P='./mhpack/'
D=os.environ.get('MH_DATA',D); P=os.environ.get('MH_PACK',P)
def obj(f):
    v,vt,fs,g=[],[],[],''
    for l in open(f):
        a=l.split()
        if not a: continue
        if a[0]=='v': v.append([float(x) for x in a[1:4]])
        elif a[0]=='vt': vt.append([float(x) for x in a[1:3]])
        elif a[0]=='g': g=a[1]
        elif a[0]=='f': q=[x.split('/') for x in a[1:]]; fs.append(([int(x[0])-1 for x in q],[int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q],g))
    return np.array(v),np.array(vt) if vt else np.zeros((1,2)),fs
def target(n):
    i,d=[],[]
    for l in open(D+'targets/'+n+'.target'):
        a=l.split()
        if len(a)==4 and a[0][0]!='#': i.append(int(a[0])); d.append([float(x) for x in a[1:]])
    return np.array(i,int),np.array(d,float).reshape(-1,3)
def apply(v,n,w):
    i,d=target(n); v=v.copy(); v[i]+=d*w; return v
def clothes(f,V):
    R,W,O,sc,mode,dele=[],[],[],{},'',[]
    for l in open(f):
        a=l.split()
        if not a or a[0][0]=='#': continue
        if a[0] in('x_scale','y_scale','z_scale'): sc[a[0][0]]=(int(a[1]),int(a[2]),float(a[3])); continue
        if a[0]=='verts': mode='v'; continue
        if a[0]=='delete_verts': mode='d'; continue
        if mode=='v' and a[0][0].isdigit():
            if len(a)>=9: R.append([int(x) for x in a[:3]]); W.append([float(x) for x in a[3:6]]); O.append([float(x) for x in a[6:9]])
            else: R.append([int(a[0])]*3); W.append([1,0,0]); O.append([0,0,0])
        if mode=='d': dele+=a
    S=np.array([abs(V[sc[k][0]][j]-V[sc[k][1]][j])/sc[k][2] if k in sc else 1 for j,k in enumerate('xyz')]); R,W,O=np.array(R),np.array(W),np.array(O)
    return (V[R]*W[...,None]).sum(1)+O*S,R,W
def weights(n,keep):
    # bones not in keep hand their weight to the nearest kept ancestor
    b=json.load(open(D+'rigs/default.mhskel')); w=json.load(open(D+'rigs/default_weights.mhw'))['weights']; A=np.zeros((n,len(keep)))
    for k,l in w.items():
        p=k
        while p and p not in keep: p=b['bones'][p]['parent']
        p=p or keep[0]
        for i,x in l: A[i,keep.index(p)]+=x
    s=A.sum(1,keepdims=True); A[s[:,0]==0,0]=1; return A/np.maximum(A.sum(1,keepdims=True),1e-9),b
