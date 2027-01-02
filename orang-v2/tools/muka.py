# fits the head targets to points read off the front picture; writes muka.json {target:weight} + the picture-to-mesh mapping
import numpy as np, json, sys; from mh import *; from scipy.optimize import lsq_linear
v0,vt,fs=obj(D+'3dobjs/base.obj')
def body():
    v=v0
    for n,w in (('macrodetails/universal-male-young-averagemuscle-averageweight',1),('macrodetails/asian-male-young',.75),('macrodetails/caucasian-male-young',.15),('macrodetails/african-male-young',.1)): v=apply(v,n,w)
    return v
def top(n,ax=None,side=0,pick=1):
    i,d=target(n); m=np.linalg.norm(d,axis=1) if ax is None else pick*d[:,ax]
    if side: m=np.where(v0[i,0]*side>0,m,-9)
    return int(i[np.argmax(m)])
# points on the picture (man's left side and the mirrored right side averaged): name -> (x from the middle line, y)
CX=726.
L=dict(outer=(66.5,422.5),inner=(21.5,422.5),up=(43.5,409.5),low=(43.5,425),wing=(27.5,470),tip=(0,463),base=(0,481),corner=(34.5,511.5),uplip=(0,500.5),line=(0,511),lowlip=(0,526),chin=(0,575),jaw=(71,540),jaw2=(83,505),cheek=(92,455),temple=(88,385),eartop=(111,419),earout=(119.5,440),earlobe=(94,494),brow=(43,394))
names=[os.path.relpath(f,D+'targets')[:-7] for d in ('eyes','nose','mouth','chin','cheek','head','ears','forehead','eyebrows') for f in sorted(glob.glob(D+'targets/'+d+'/*.target'))]
names=[n for n in names if not any(k in n for k in ('asym','pointed','triangle','square','round','rectangular','diamond','oval','triangular','head-trans','angle-in','angle-out','trans-in','trans-out','age','dimples','laugh','bag','push','compression','curve','hump','epicanthus','eyefold','greek','philtrum','rot','cleft','/r-'))]+['eyes/l-eye-trans-in','eyes/l-eye-trans-out']
def dense(n,N):
    D_=np.zeros((N,3))
    for m in ([n,n.replace('/l-','/r-')] if '/l-' in n else [n]): i,d=target(m); D_[i]+=d
    return D_
EYE_UP=[6785,6784,6790,6793,6796,6799,6802,6841,6838,6844]; EYE_LO=[6814,6817,6820,6825,6828,6831,6834,11695,6837]; EYE_OUT=6808; EYE_IN=6853
# lid edges read off the picture, distance from the middle line -> row (both eyes averaged)
LU=([20.5,31,43.5,57.5,66.5],[422.5,416,412.5,416,421.5]); LD=([20.5,31,43.5,57.5,66.5],[422.5,422.5,423.5,422.8,421.5])
def eyepoints(V):
    xi,xo=V[EYE_IN,0],V[EYE_OUT,0]; o=[(EYE_IN,20.5,422.5),(EYE_OUT,66.5,421.5)]
    for l,c_ in((EYE_UP,LU),(EYE_LO,LD)):
        for i in l: x=20.5+46*np.clip((V[i,0]-xi)/(xo-xi),0,1); o.append((i,x,float(np.interp(x,*c_))))
    return o
LIPS=[(362,0,501),(7117,8,499.3),(7135,26,505),(7122,37,511.5),(7129,37.5,511),(7192,34.5,511.3),(474,0,511.3),(493,0,511.0),(7226,16,511.3),(7236,16,511.0),(7178,29,511.4),(7197,29,511.2),(496,0,526),(467,0,505)]
def picks(B,used):
    U=np.array(sorted(used)); q=B[U]; r={}
    def best(c,mask): j=np.where(mask)[0]; return int(U[j[np.argmin(c[j])]])
    r.update(wing=11690,tip=294,base=317,corner=7122,uplip=362,lowlip=496,line=474,outer=EYE_OUT,inner=EYE_IN,up=6785,low=6828)
    r['chin']=best(q[:,1],(abs(q[:,0])<.05)&(q[:,2]>1.05)&(q[:,1]>5.9))
    for n,y in (('jaw',540),('jaw2',505),('cheek',455)): yy=yof(y); r[n]=best(-q[:,0],(abs(q[:,1]-yy)<.05)&(q[:,2]>.55+(n=='cheek')*.25)&(q[:,0]<.85))
    r['earlobe']=12329; r['eartop']=12002; return r
def warp(V,J):
    # last step: move the front of the head in x and y so that every landmark sits exactly on the picture
    from scipy.interpolate import RBFInterpolator
    k,c=J['k'],J['c']; A,b=[],[]; L_=eyepoints(V)+LIPS+[tuple(J['points'][n]) for n in('wing','base','chin','jaw','jaw2','cheek')]
    for i,x,y in L_:
        p=V[i,:2]; t=np.array([x*k,c-y*k]); A.append(p); b.append(t-p)
        if x: A.append(p*[-1,1]); b.append((t-p)*[-1,1])
    for x in(-1.3,-.65,0,.65,1.3):
        for y in(8.3,7.9): A.append([x,y]); b.append([0,0])
    for x in(-1.2,1.2):
        for y in(5.8,6.5,7.2): A.append([x,y]); b.append([0,0])
    A.append([0,5.7]); b.append([0,0]); A,ix=np.unique(np.round(np.array(A),5),axis=0,return_index=True); f=RBFInterpolator(A,np.array(b)[ix],smoothing=1e-5)
    o=V.copy(); m=(V[:,1]>5.6)&(V[:,2]>.3); w=np.clip((V[m,2]-.3)/.6,0,1)*np.clip((V[m,1]-5.7)/.5,0,1); w=w*w*(3-2*w); d=f(V[m,:2]); print('warp max px',np.abs(d*w[:,None]).max()/k,'points mean px',np.abs(np.array(b)).mean()/k); o[m,:2]+=d*w[:,None]; return o
if __name__=='__main__':
    B=body(); N=len(B); used=set(x for f in fs if f[2]=='body' for x in f[0] if B[x,1]>5.5); T=np.stack([dense(n,N) for n in names]); w=np.zeros(len(names)); k=1/118.; c=7.35+418*k
    yof=lambda py:c-py*k
    for it in range(6):
        V=B+np.tensordot(w,T,1); r=picks(V,used); A,b=[],[]
        for n,(x,y) in L.items():
            if n not in r: continue
            i=r[n]; W={'outer':3,'inner':3,'up':3,'low':3,'wing':2,'corner':3,'chin':2,'tip':.4,'base':2,'uplip':3,'lowlip':3}.get(n,1)
            if x: A.append(W*np.r_[T[:,i,0],-x,0]); b.append(-W*B[i,0])
            A.append(W*np.r_[T[:,i,1],y,-1]); b.append(-W*B[i,1])
        R=.09*np.c_[np.eye(len(names)),np.zeros((len(names),2))]; ho=[x for f in fs if f[2]=='body' for x in f[0]]; A.append(30*np.r_[np.zeros(len(names)),1,0]); b.append(30*(V[ho,1].max()-V[ho,1].min())/2135.); A=np.array(A); A[:,-2]/=100; R[:,-2]/=100
        s=lsq_linear(np.r_[A,R],np.r_[b,np.zeros(len(names))],bounds=(np.r_[np.zeros(len(names)),0,-20],np.r_[np.ones(len(names)),5,40])); w=s.x[:-2]; k=s.x[-2]/100; c=s.x[-1]
    V=B+np.tensordot(w,T,1); print('px per unit',1/k)
    for n,i in r.items(): print(n,i,np.round((V[i,0]/k-L[n][0],(c-V[i,1])/k-L[n][1]),1))
    res={n:round(float(x),3) for n,x in zip(names,w) if x>.02}; print(res)
    json.dump(dict(targets=res,k=k,c=c,points={n:[i,*L[n]] for n,i in r.items()}),open('muka.json','w'),indent=1)
