"""People from MakeHuman's CC0 body, clothes, hair and skins: shape, dress, pose, write json + bin + jpg for the film. Run with python3 -I."""
import sys,json,gzip,glob,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=__import__('os').environ.get('KERJA','.'); M=S+'/anny/x/anny/data/mpfb2'; A=S+'/mhdl'
OUT=sys.argv[1]; only=sys.argv[2:]; os.makedirs(OUT,exist_ok=True)
def obj(p):
    V=[];T=[];F=[];g='';G={}
    for l in open(p,errors='ignore'):
        w=l.split()
        if not w: continue
        if w[0]=='v': V.append([float(x) for x in w[1:4]])
        elif w[0]=='vt': T.append([float(x) for x in w[1:3]])
        elif w[0]=='g': g=w[1]
        elif w[0]=='f':
            q=[(int(c.split('/')[0])-1,int(c.split('/')[1])-1 if len(c.split('/'))>1 and c.split('/')[1] else 0) for c in w[1:]]; F.append(q); G.setdefault(g,[]).append(len(F)-1)
    return np.array(V),np.array(T or [[0,0]]),F,G
BV,BT,BF,BG=obj(M+'/3dobjs/base.obj'); NV=len(BV)
JV={g:sorted({v for f in fs for v,_ in BF[f]}) for g,fs in BG.items() if g.startswith('joint')}
def target(p):
    D=np.zeros((NV,3))
    for l in gzip.open(M+'/targets/'+p+'.target.gz','rt'):
        w=l.split()
        if len(w)==4 and w[0][0]!='#': D[int(w[0])]=[float(x) for x in w[1:]]
    return D
def body(g='male',race='asian',age=0.55,muscle=.5,weight=.5,height=.5,extra={}):
    V=BV.copy(); ages=[('young',1-(age-.5)*2),('old',(age-.5)*2)] if age>=.5 else [('child',1-(age-.1875)/.3125),('young',(age-.1875)/.3125)] if age>=.1875 else [('baby',1-age/.1875),('child',age/.1875)]
    mu=[('minmuscle',1-muscle*2),('averagemuscle',muscle*2)] if muscle<.5 else [('averagemuscle',2-muscle*2),('maxmuscle',muscle*2-1)]
    we=[('minweight',1-weight*2),('averageweight',weight*2)] if weight<.5 else [('averageweight',2-weight*2),('maxweight',weight*2-1)]
    for a,x in ages:
        if x<.01: continue
        V+=x*target(f'macrodetails/{race}-{g}-{a}')
        for m,y in mu:
            for w,z in we:
                if y*z<.01: continue
                V+=x*y*z*target(f'macrodetails/universal-{g}-{a}-{m}-{w}')
                if height!=.5: V+=x*y*z*abs(height-.5)*2*target(f'macrodetails/height/{g}-{a}-{m}-{w}-{"max" if height>.5 else "min"}height')
    for k,v in extra.items(): V+=v*target(k)
    return V
RIG=json.load(open(M+'/rigs/standard/rig.game_engine.json')); W0=json.load(open(M+'/rigs/standard/weights.game_engine.json'))['weights']
BN=[]
def order(b):
    if b in BN: return
    p=RIG[b]['parent']
    if p: order(p)
    BN.append(b)
for b in RIG: order(b)
W=np.zeros((NV,len(BN)))
for b,L in W0.items():
    for i,w in L: W[i,BN.index(b)]=w
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
def clo(folder):
    p=(glob.glob(f'{A}/sys/*/{folder}/*.mhclo')+glob.glob(f'{A}/*/clothes/{folder}/*.mhclo'))[0]; sc={}; R=[];I=[];O=[];dele=[]; mode=''; of=None; mat=None
    for l in open(p,errors='ignore'):
        w=l.split()
        if not w or w[0][0]=='#': continue
        if w[0]=='obj_file': of=' '.join(w[1:])
        elif w[0]=='material': mat=' '.join(w[1:])
        elif w[0] in('x_scale','y_scale','z_scale'): sc['xyz'.index(w[0][0])]=(int(w[1]),int(w[2]),float(w[3]))
        elif w[0] in('verts','verts:'): mode='v'
        elif w[0]=='delete_verts': mode='d'
        elif mode=='v' and w[0].isdigit():
            if len(w)==1: I.append([int(w[0])]*3);R.append([1,0,0]);O.append([0,0,0])
            elif len(w)>=9: I.append([int(x) for x in w[:3]]);R.append([float(x) for x in w[3:6]]);O.append([float(x) for x in w[6:9]])
            else: mode=''
        elif mode=='d':
            try:
                k=0
                while k<len(w):
                    if k+2<len(w) and w[k+1]=='-': dele+=range(int(w[k]),int(w[k+2])+1);k+=3
                    else: dele.append(int(w[k]));k+=1
            except ValueError: mode=''
    d=os.path.dirname(p); V,T,F,_=obj(f'{d}/{of}'); tx=nm=None
    for l in open(f'{d}/{mat}',errors='ignore') if mat and os.path.exists(f'{d}/{mat}') else []:
        w=l.split()
        if w and w[0]=='diffuseTexture': tx=f'{d}/'+' '.join(w[1:])
        if w and w[0]=='normalmapTexture': nm=f'{d}/'+' '.join(w[1:])
    return dict(I=np.array(I),R=np.array(R),O=np.array(O),sc=sc,F=F,T=T,dele=dele,tx=tx,nm=nm)
def fit(c,V,puff=0):
    s=np.ones(3)
    for k,(a,b,d) in c['sc'].items(): s[k]=abs(V[a][k]-V[b][k])/d
    return (V[c['I']]*c['R'][:,:,None]).sum(1)+c['O']*s, (W[c['I']]*c['R'][:,:,None]).sum(1)
norm=lambda v:v/np.linalg.norm(v)
def align(a,b):
    a,b=norm(a),norm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return rot(np.cross(a,[1,0,.3]),np.pi)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def rot(ax,an):
    ax=norm(np.array(ax,float)); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(an)*K+(1-np.cos(an))*K@K
def jpos(V,e):
    if 'cube_name' in e and e['cube_name'] in JV: return V[JV[e['cube_name']]].mean(0)
    for k in('vertex_index','vertex'):
        if k in e: return V[e[k]]
    for k in('vertex_indices','vertices'):
        if k in e: return V[e[k]].mean(0)
    x,y,z=e['default_position']; return np.array([x,z,-y])*10
def pose(V,P):
    """P: bone -> (x,y,z) direction in the world, or {'r':(ax,ay,az) degrees added to the parent}; 'twist': {bone:deg}; 'curl': {'l':deg,'r':deg}; 'drop': y"""
    H={b:jpos(V,RIG[b]['head']) for b in BN}; T={b:jpos(V,RIG[b]['tail']) for b in BN}; R={};Q={}
    P=dict(P); mu=V[sorted({v for f in BG['helper-upper-teeth'] for v,_ in BF[f]})].mean(0)
    for b in BN:
        p=RIG[b]['parent']; Rp=R[p] if p else np.eye(3); q=Q[p]+Rp@(H[b]-H[p]) if p else H[b]; d=T[b]-H[b]; r=Rp
        if b[:-2]=='upperarm' and b[-1] in P.get('ik',{}):
            s0=b[-1]; off,pole=P['ik'][s0]; g=mu+np.array(off); l1=np.linalg.norm(H['lowerarm_'+s0]-H[b]); l2=np.linalg.norm(H['hand_'+s0]-H['lowerarm_'+s0]); D=g-q; L=min(np.linalg.norm(D),(l1+l2)*.995); D=norm(D); c=(l1*l1+L*L-l2*l2)/(2*l1*L); po=np.array(pole,float); po=norm(po-D*(po@D)); e=q+D*l1*c+po*l1*np.sqrt(max(0,1-c*c)); P[b]=tuple(e-q); P['lowerarm_'+s0]=tuple(q+D*L-e)
        if b in P:
            if isinstance(P[b],dict): a=np.radians(P[b]['r']); r=Rp@rot([0,1,0],a[1])@rot([1,0,0],a[0])@rot([0,0,1],a[2])
            else: r=align(Rp@d,np.array(P[b],float))@Rp
        if b in P.get('twist',{}): r=rot(r@d,np.radians(P['twist'][b]))@r
        s=b[-1]
        if b.split('_')[0] in('index','middle','ring','pinky') and s in P.get('curl',{}):
            n=np.cross(H['middle_01_'+s]-H['hand_'+s],H['index_01_'+s]-H['pinky_01_'+s])*(1 if s=='l' else -1); ax=np.cross(T[b]-H[b],n); e=P.get('beda',{}).get(b.split('_')[0]+'_'+s,1); r=Rp@rot(ax,np.radians(P['curl'][s]*e*(.8 if '01' in b else 1)))
        if b.startswith('thumb') and s in P.get('curl',{}):
            n=np.cross(H['middle_01_'+s]-H['hand_'+s],H['index_01_'+s]-H['pinky_01_'+s])*(1 if s=='l' else -1); ax=np.cross(T[b]-H[b],n+ (H['middle_01_'+s]-H['hand_'+s])*.0); r=Rp@rot(ax,np.radians(P['curl'][s]*.35))
        R[b],Q[b]=r,q
    return lambda X,w:np.einsum('ib,bjk,ik->ij',w,np.array([R[b] for b in BN]),X)+w@np.array([Q[b]-R[b]@H[b] for b in BN]), R, Q
def normals(V,F):
    N=np.zeros_like(V)
    for f in F:
        a,b,c=f[0],f[1],f[2]; n=np.cross(V[b]-V[a],V[c]-V[a])
        if len(f)>3: n=n+np.cross(V[c]-V[a],V[f[3]]-V[a])
        for i in f: N[i]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
class Out:
    def __init__(s): s.parts=[];s.b=[];s.off=0;s.lo=np.full(3,9e9);s.hi=-s.lo
    def raw(s,a):
        b=a.tobytes(); b+=b'\0'*(-len(b)%4); o=s.off; s.b.append(b); s.off+=len(b); return o
    def add(s,Vs,F,T,mat):
        Ns=[normals(V,[[v for v,_ in f] for f in F]) for V in Vs]; key={};P=[];I=[]
        for f in F:
            q=[]
            for k in f:
                if k not in key: key[k]=len(P);P.append(k)
                q.append(key[k])
            I+=[q[0],q[1],q[2]]
            if len(q)>3: I+=[q[0],q[2],q[3]]
        v=np.array([p[0] for p in P]);t=np.array([p[1] for p in P]); d=dict(n=len(P),ni=len(I),u=s.raw(T[t].astype('f4')),i=s.raw(np.array(I,'u4')),**mat)
        for k,(V,N) in enumerate(zip(Vs,Ns)):
            n=np.zeros((len(P),4),'i1'); n[:,:3]=np.round(N[v]*127); d['p'+('' if k==0 else str(k+1))]=s.raw((V[v]*.1).astype('f4')); d['nr'+('' if k==0 else str(k+1))]=s.raw(n); s.lo=np.minimum(s.lo,V[v].min(0)*.1); s.hi=np.maximum(s.hi,V[v].max(0)*.1)
        s.parts.append(d)
    def save(s,name,**k): open(f'{OUT}/{name}.bin','wb').write(b''.join(s.b)); json.dump(dict(lo=s.lo.tolist(),hi=s.hi.tolist(),parts=s.parts,**k),open(f'{OUT}/{name}.json','w')); print(name,sum(p['ni'] for p in s.parts)//3,'tris',[round(float(x),2) for x in s.hi-s.lo],round(s.off/1e6,2),'MB')
done={}
def tex(p,size=1024,tint=None,alpha=False,mask=None,key=''):
    k=(p,size,str(tint),alpha,key)
    if k in done: return done[k]
    im=Image.open(p).convert('RGBA' if alpha else 'RGB'); im.thumbnail((size,size),Image.LANCZOS)
    if mask is not None:
        m=Image.new('L',im.size,0);d=ImageDraw.Draw(m);w,h=im.size
        for q in mask: d.polygon([(u*w,(1-v)*h) for u,v in q],fill=255)
        m=m.filter(ImageFilter.MaxFilter(9)); a=np.array(im.convert('RGB'),float); z=np.array(m)>0; a[~z]=a[z].mean(0); im=Image.fromarray(a.astype('u1'))
    if tint is not None:
        a=np.array(im,float); rgb=a[...,:3]/255
        if callable(tint): rgb=tint(rgb)
        else: rgb=rgb*np.array(tint)
        a[...,:3]=np.clip(rgb,0,1)*255; im=Image.fromarray(a.astype('u1'))
    n='o'+str(len(done)) +('_'+only[0] if only else '')+('.png' if alpha else '.jpg'); im.save(f'{OUT}/{n}',**({} if alpha else dict(quality=88))); done[k]=n; return n
def dye(hexa,con=1.0):
    c=np.array([int(hexa[i:i+2],16) for i in(1,3,5)])/255
    def f(a): l=a.mean(-1,keepdims=True); l=l/max(l[l>.02].mean(),.05); return c*np.clip(1+(l-1)*con,0,1.9)
    return f
SKIN=dict(asian_m=f'{A}/sys/skins/young_asian_male/young_lightskinned_male_diffuse3.png')
for k in('young_asian_female','middleage_asian_female','middleage_asian_male','old_asian_male','young_caucasian_male2'): SKIN[k]=[f for f in glob.glob(f'{A}/sys/skins/{k}/*.png')][0]
def smooth(V,F,it,fix):
    nb={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): nb.setdefault(a,set()).add(b);nb.setdefault(b,set()).add(a)
    K=sorted(nb); L=[np.array(sorted(nb[k])) for k in K]; V=V.copy()
    for _ in range(it):
        N=np.array([V[l].mean(0) for l in L])
        for k,n in zip(K,N):
            if k not in fix: V[k]=V[k]*.4+n*.6
    return V
def person(name,poses,clothes,hair=None,skin='asian_m',tan=(.86,.76,.66),brow='eyebrow001',hairtint=None,hijab=None,foam=False,towel=None,dyes={},vest=False,puff={},muka=None,**b):
    V=body(**b); o=Out(); PS=[pose(V,p) for p in poses]; VK=[V+sum((v*target(k) for k,v in m.items()),np.zeros_like(V)) for m in (muka or [{}]*len(poses))];   # muka: a face for every pose (eyes shut, eyes wide)
    gone=set(); parts=[]
    for c in clothes: k=clo(c); gone|=set(k['dele']); parts.append((c,k))
    BFb=[BF[f] for f in BG['body']]; face=[f for f in BFb if not any(v in gone for v,_ in f)]
    fx=[np.maximum(0,0)]; Vb=[ps[0](v,W) for ps,v in zip(PS,VK)]
    used=[[BT[t] for _,t in f] for f in face]; o.add(Vb,face,BT,dict(map=tex(SKIN[skin],2048,tan,mask=used,key=name),jenis='kulit'))
    for c,k in parts:
        X,w=fit(k,V); w/=w.sum(1,keepdims=True); d=dyes.get(c); X=X+normals(X,[[v for v,_ in f] for f in k['F']])*puff.get(c,0); k['X']=X; o.add([ps[0](X,w) for ps in PS],k['F'],k['T'],dict(map=tex(k['tx'],1024,d,key=str(id(d)) if d else ''),nor=tex(k['nm'],1024) if k['nm'] and os.path.exists(k['nm']) else None,jenis='kain'))
        if vest and c==clothes[0]:
            n=normals(X,[[v for v,_ in f] for f in k['F']]); Y=X+n*.12; arm=w[:,[i for i,bn in enumerate(BN) if 'upperarm' in bn or 'lowerarm' in bn]].sum(1); lo=np.array([V[JV['joint-l-upper-leg']].mean(0)[1]+.55]); nk=V[JV['joint-neck']].mean(0) if 'joint-neck' in JV else V[JV['joint-head']].mean(0)-[0,1.2,0]
            leg=w[:,[i for i,bn in enumerate(BN) if 'thigh' in bn or 'calf' in bn]].sum(1); FF=[f for f in k['F'] if all(arm[v]<.55 and leg[v]<.8 and Y[v][1]>lo[0]-.6 and not(Y[v][2]>.3 and abs(Y[v][0])<(Y[v][1]-nk[1]+2.2)*.42) for v,_ in f)]; T2=np.stack([Y[:,0],Y[:,1]],1)*.1; o.add([ps[0](Y,w) for ps in PS],[[(v,v) for v,_ in f] for f in FF],T2,dict(jenis='rompi',y0=float(lo[0]*.1),y1=float(nk[1]*.1)))
    eye=clo('high-poly') if glob.glob(f'{A}/sys/eyes/high-poly/*.mhclo') else clo('low-poly'); X,w=fit(eye,V); o.add([ps[0](X,w/w.sum(1,keepdims=True)) for ps in PS],eye['F'],eye['T'],dict(map=tex(f'{A}/sys/eyes/materials/brown_eye.png',512,alpha=True),jenis='mata'))
    for c in [brow,'eyelashes02']: k=clo(c); XK=[fit(k,v) for v in VK]; w=XK[0][1]; o.add([ps[0](x[0],w/w.sum(1,keepdims=True)) for ps,x in zip(PS,XK)],k['F'],k['T'],dict(map=tex(k['tx'],512,(.35,.3,.28),alpha=True),jenis='rambut'))
    if hair: k=clo(hair); X,w=fit(k,V); H0=(X,w); o.add([ps[0](X,w/w.sum(1,keepdims=True)) for ps in PS],k['F'],k['T'],dict(map=tex(k['tx'],1024,hairtint,alpha=True),jenis='rambut'))
    hw=W[:,BN.index('head')]; nw=W[:,BN.index('neck_01')]
    if hijab:
        head=V[:13380][hw[:13380]>.5]; hd=V[JV['joint-head']].mean(0); sh=V[JV['joint-l-shoulder']].mean(0); ymax=head[:,1].max(); mu=V[sorted({v for f in BG['helper-upper-teeth'] for v,_ in BF[f]})].mean(0); eyeY=V[sorted({v for f in BG['helper-l-eye'] for v,_ in BF[f]})].mean(0)[1]
        armb=[i for i,bn in enumerate(BN) if 'arm' in bn or 'hand' in bn or '_0' in bn and bn.split('_')[0] in('index','middle','ring','pinky','thumb')]; keep=(W[:13380][:,armb].sum(1)<.35)&((hw[:13380]>.01)|(nw[:13380]>.01)|(V[:13380,1]>sh[1]-3.2)); ear=(np.abs(V[:13380,0])>.72)&(hw[:13380]>.5); P=np.vstack([V[:13380][keep&~ear],parts[0][1]['X'][fit(parts[0][1],V)[1][:,armb].sum(1)<.45]]); PW=np.vstack([W[:13380][keep&~ear],(lambda q:q/q.sum(1,keepdims=True))(fit(parts[0][1],V)[1])[fit(parts[0][1],V)[1][:,armb].sum(1)<.45]])
        m=72; ys=np.concatenate([np.linspace(ymax+.10,ymax-.35,8)[:-1],np.linspace(ymax-.35,sh[1]-2.1,44)]); n=len(ys); th=np.arange(m)/m*2*np.pi; D=np.stack([np.sin(th),np.cos(th)],1); R0=np.zeros((n,m)); cz=lambda y:np.interp(y,[sh[1],hd[1],ymax],[V[JV['joint-neck']].mean(0)[2] if 'joint-neck' in JV else hd[2]-.2,hd[2]+.1,hd[2]+.05])
        for i,y in enumerate(ys):
            q=P[np.abs(P[:,1]-y)<.17]; 
            if len(q): rel=np.stack([q[:,0],q[:,2]-cz(y)],1); u=rel@D.T; ang=np.abs(rel/np.maximum(np.linalg.norm(rel,axis=1,keepdims=True),1e-6)@D.T-1)<.06; u=np.where(ang,u,0); R0[i]=u.max(0)
        for j in range(m): z=R0[:,j]<.05; R0[z,j]=np.interp(ys[z][::-1],ys[~z][::-1],R0[~z,j][::-1])
        R0+=.10
        for i in range(1,n): R0[i]=np.maximum(R0[i],R0[i-1]*(.985 if ys[i]>hd[1]-.5 else .992))   # cloth hangs, it does not tuck in
        R0=np.minimum(R0,1.95)
        for _ in range(5): R0[1:-1]=R0[1:-1]*.5+(R0[2:]+R0[:-2])*.25; R0=R0*.5+(np.roll(R0,1,1)+np.roll(R0,-1,1))*.25
        for i,y in enumerate(ys):
            k=np.clip((mu[1]-.6-y)/1.2,0,1); R0[i]+=k*(.05*np.sin(th*9+y*2.6)+.035*np.sin(th*17-y*3.1+1)); cap=np.clip((ymax+.10-y)/.42,0,1); R0[i]*=np.sqrt(max(0,1-(1-cap)**2)) if cap<1 else 1
        G=np.stack([np.stack([R0[i]*D[:,0],np.full(m,y),cz(y)+R0[i]*D[:,1]],1) for i,y in enumerate(ys)]); fx,fy=.60,(eyeY-mu[1])*1.0; fc=(eyeY+mu[1])/2+.06
        face2=lambda p:((p[0]/fx)**2+((p[1]-fc)/(fy*(1.30 if p[1]<fc else 1.28)))**2) if p[2]>hd[2] else 9
        low=lambda t:sh[1]-1.9*max(0,np.cos(t))**1.5-1.2*max(0,-np.cos(t))**1.2+.10; F=[]
        for i in range(n-1):
            for j in range(m):
                j2=(j+1)%m; c=[G[i,j],G[i+1,j],G[i+1,j2],G[i,j2]]
                if sum(face2(p)<1 for p in c)>=3 or c[0][1]<low(th[j]): continue
                F.append([i*m+j,(i+1)*m+j,(i+1)*m+j2,i*m+j2])
        X=G.reshape(-1,3).copy(); use={v for f in F for v in f}; w=np.zeros((len(X),len(BN)))
        for v in use:
            p=X[v]; f2=face2(p)
            if f2<1.0 : q=np.array([p[0],p[1]-fc]); q=q/np.sqrt(f2); X[v][0]=q[0];X[v][1]=q[1]+fc
            if f2<1.9: near=V[:13380][(np.abs(V[:13380,0]-X[v][0])<.16)&(np.abs(V[:13380,1]-X[v][1])<.16)]; X[v][2]=min(X[v][2],near[:,2].max()+.05+.10*min(1,(max(f2,1)-1)/.5)) if len(near) else X[v][2]
            e=((P-X[v])**2).sum(1); k=np.argsort(e)[:24]; w[v]=PW[k].mean(0)
        w/=np.maximum(w.sum(1,keepdims=True),1e-9); T2=np.stack([(np.arange(len(X))%m)/m*2.2,-X[:,1]*.1],1)
        o.add([ps[0](X,w) for ps in PS],[[(v,v) for v in f] for f in F],T2,dict(jenis='tudung',color=hijab,dua=True))
    if foam:
        r=np.random.default_rng(4); t=(1+5**.5)/2; I=[norm(np.array(v)) for v in[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]]; FI=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; I=list(I);mid={}
        def m2(a,b):
            e=(min(a,b),max(a,b))
            if e not in mid: mid[e]=len(I);I.append(norm(I[a]+I[b]))
            return mid[e]
        F2=[];
        for a,b2,c in FI: x,y,z=m2(a,b2),m2(b2,c),m2(c,a);F2+=[(a,x,z),(b2,y,x),(c,z,y),(x,y,z)]
        I=np.array(I); hd=V[JV['joint-head']].mean(0); top=V[:13380]; ymax=top[hw[:13380]>.5][:,1].max(); C=[i for i in range(13380) if hw[i]>.6 and top[i][1]>hd[1]+(ymax-hd[1])*.62 and not(top[i][2]>hd[2]+.55 and top[i][1]<hd[1]+(ymax-hd[1])*.80)]; X=[];FF=[];w=[]
        for c in r.choice(C,700):
            rr=.045+.12*r.random()**2; p=V[c]+norm(V[c]-hd)*(.04+.24*r.random()**1.5)+r.normal(size=3)*.05 ; b0=len(X); X+=list(I*rr*(1+.12*r.normal(size=(len(I),1)))+p); w+=[W[c]]*len(I); FF+=[[(b0+j,0) for j in f] for f in F2]
        X=np.array(X);w=np.array(w); o.add([ps[0](X,w) for ps in PS],FF,np.zeros((1,2)),dict(jenis='buih'))
    if towel:
        out=[]; al=np.vstack([fit(k,V)[0] for _,k in parts[:1]]); aw=np.vstack([fit(k,V)[1] for _,k in parts[:1]])
        for X0 in [0]:
            x0,x1=towel['x0'],towel['x1']; yf=V[JV['joint-l-shoulder']].mean(0)[1]-3.6; yb=yf+.5; n=10;m=46; G=np.zeros((n,m,3)); GW=np.zeros((n,m,len(BN))); sh=V[JV['joint-l-shoulder']].mean(0); s=-1 if x0<0 else 1
            for i in range(n):
                x=x0+(x1-x0)*i/(n-1); sel=(np.abs(al[:,0]-x)<.16)&(al[:,1]>sh[1]-5.5); P=al[sel]; PW=aw[sel]; cz=P[:,2].mean(); cy=sh[1]-.55
                for j in range(m):
                    a=np.pi*(j/(m-1)); d=np.array([np.sin(a),np.cos(a)]); # (y,z): 0 = front, pi = back
                    q=P[P[:,1]>cy-.3]; rel=np.stack([q[:,1]-cy,q[:,2]-cz],1); u=rel@d; rr=u.max(); y,z=cy+d[0]*rr,cz+d[1]*rr
                    if j<9: yy=yf+(cy-yf)*(j/9); q=P[(P[:,1]>yy-.5)&(P[:,2]>cz)]; z=(q[:,2].max() if len(q) else cz+1); y=yy
                    if j>m-10: yy=yb+(cy-yb)*((m-1-j)/9); q=P[(P[:,1]>yy-.5)&(P[:,2]<cz)]; z=(q[:,2].min() if len(q) else cz-1); y=yy
                    G[i,j]=[x+.03*np.sin(j*.7+i),y,z]; GW[i,j]=PW[np.argmin(((P-G[i,j])**2).sum(1))]
            for _ in range(4): G[:,1:-1]=G[:,1:-1]*.5+(G[:,2:]+G[:,:-2])*.25; GW[:,1:-1]=GW[:,1:-1]*.5+(GW[:,2:]+GW[:,:-2])*.25
            X=G.reshape(-1,3); w=GW.reshape(-1,len(BN)); F=[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j] for i in range(n-1) for j in range(m-1)]; N=normals(X,F)
            if N[(n//2)*m+m//2][1]<0: F=[f[::-1] for f in F];N=-N
            X=X+N*(.14+.05*np.sin(np.arange(len(X))%m*.55))[:,None]; T2=np.array([[i/(n-1),j/(m-1)] for i in range(n) for j in range(m)]); w=w/np.maximum(w.sum(1,keepdims=True),1e-9); o.add([ps[0](X,w) for ps in PS],[[(v,v) for v in f] for f in F],T2,dict(jenis='tuala',color=towel['hex'],dua=True))
    hands=[{s:(ps[2]['middle_01_'+s]*.1).tolist() for s in 'lr'} for ps in PS]; heads=[(ps[2]['head']*.1).tolist() for ps in PS]; mu=V[sorted({v for f in BG['helper-upper-teeth'] for v,_ in BF[f]})]; mu=np.array([[0,mu[:,1].min(),mu[:,2].max()]]); hi=np.zeros((1,len(BN))); hi[0,BN.index('head')]=1; mulut=[(ps[0](mu,hi)[0]*.1).tolist() for ps in PS]
    o.save(name,tangan=hands,kepala=heads,mulut=mulut)
# +x is the person's left hand side. Directions are (x, y, z), z = forward
dn=lambda s,a=.16,f=.04:(s*a,-1,f)
def berdiri(**k): return {'upperarm_l':dn(1,.20),'lowerarm_l':dn(1,.10,.22),'hand_l':dn(1,.02,.16),'upperarm_r':dn(-1,.20),'lowerarm_r':dn(-1,.10,.22),'hand_r':dn(-1,.02,.16),'thigh_l':(.07,-1,.02),'thigh_r':(-.07,-1,.02),'calf_l':(.02,-1,-.03),'calf_r':(-.02,-1,-.03),'foot_l':(.18,-.45,1),'foot_r':(-.18,-.45,1),'curl':{'l':24,'r':24},**k}
up=lambda *a:a
ex='expression/units/asian/'
def langkah(k):   # one step down the stairs; k = 1 left foot first, -1 right foot first
    a,b=('l','r') if k>0 else ('r','l'); sa,sb=(1,-1) if k>0 else (-1,1)
    return berdiri(**{'spine_01':{'r':(6,0,0)},'neck_01':{'r':(6,0,0)},'head':{'r':(8,0,0)},'thigh_'+a:(sa*.05,-1,.50),'calf_'+a:(sa*.02,-1,-.05),'foot_'+a:(sa*.1,-.45,1),'thigh_'+b:(sb*.05,-1,.02),'calf_'+b:(sb*.02,-1,-.70),'foot_'+b:(sb*.1,-.9,.6),'upperarm_'+a:dn(sa,.18,-.35),'lowerarm_'+a:dn(sa,.05,.1),'hand_'+a:dn(sa,0,.1),'upperarm_'+b:dn(sb,.18,.40),'lowerarm_'+b:dn(sb,.0,.9),'hand_'+b:dn(sb,0,.8)})
def lutut(k):     # on both knees, pressing a wet cloth against the foot of a door
    return berdiri(**{'spine_01':{'r':(34+4*k,0,0)},'spine_02':{'r':(24,0,0)},'neck_01':{'r':(0,0,0)},'head':{'r':(4,0,0)},'thigh_l':(.18,-1,.30),'thigh_r':(-.18,-1,.30),'calf_l':(.05,-.12,-1),'calf_r':(-.05,-.12,-1),'foot_l':(.05,-.5,-1),'foot_r':(-.05,-.5,-1),'upperarm_l':(.25,-.85,.55+.2*k),'lowerarm_l':(.02,-.75,.7+.2*k),'hand_l':(0,-.35,1),'upperarm_r':(-.25,-.85,.75-.2*k),'lowerarm_r':(-.02,-.75,.9-.2*k),'hand_r':(0,-.35,1),'curl':{'l':20,'r':20}})
tutup={ex+'eye-left-closure':1,ex+'eye-right-closure':1}; besar={ex+'eye-left-opened-up':1,ex+'eye-right-opened-up':1,ex+'eyebrows-left-up':.9,ex+'eyebrows-right-up':.9}; marah={ex+'eyebrows-left-down':1,ex+'eyebrows-right-down':1,ex+'mouth-compression':.5}
def naik(k):      # one step up the stairs, in a hurry
    a,b=('l','r') if k>0 else ('r','l'); sa,sb=(1,-1) if k>0 else (-1,1)
    return berdiri(**{'spine_01':{'r':(12,0,0)},'spine_02':{'r':(4,0,0)},'neck_01':{'r':(-6,0,0)},'head':{'r':(-10,0,0)},'thigh_'+a:(sa*.07,-.55,.85),'calf_'+a:(sa*.02,-1,-.12),'foot_'+a:(sa*.12,-.15,1),'thigh_'+b:(sb*.05,-1,-.22),'calf_'+b:(sb*.02,-1,-.42),'foot_'+b:(sb*.1,-.8,.7),'upperarm_'+a:dn(sa,.2,-.6),'lowerarm_'+a:dn(sa,.05,.5),'hand_'+a:dn(sa,0,.5),'upperarm_'+b:dn(sb,.2,.55),'lowerarm_'+b:(sb*-.15,-.1,1),'hand_'+b:(sb*-.15,.1,1),'curl':{'l':80,'r':80}})
KAU=dict(hair='short02',hairtint=(.30,.26,.25),skin='asian_m',brow='eyebrow002',muscle=.5,weight=.48,height=.5,age=.54); BAJU=['toigo_basic_tucked_t-shirt','toigo_wool_pants']; WARNA={'toigo_basic_tucked_t-shirt':dye('#c3c8cf'),'toigo_wool_pants':dye('#33415e')}
def leka(k):      # walking while looking down at the phone in the right hand
    a,b=('l','r') if k>0 else ('r','l'); sa,sb=(1,-1) if k>0 else (-1,1)
    return berdiri(**{'spine_02':{'r':(4,0,0)},'neck_01':{'r':(18,0,0)},'head':{'r':(20,-4,0)},'thigh_'+a:(sa*.05,-1,.40),'calf_'+a:(sa*.02,-1,.10),'foot_'+a:(sa*.1,-.05,1),'thigh_'+b:(sb*.05,-1,-.24),'calf_'+b:(sb*.02,-1,-.60),'foot_'+b:(sb*.1,-.9,.7),'upperarm_l':dn(1,.16,-.25*k),'lowerarm_l':dn(1,.05,.15),'hand_l':dn(1,0,.15),'upperarm_r':(-.20,-.95,.22),'lowerarm_r':(.30,.22,.95),'hand_r':(.22,.30,.95),'curl':{'l':24,'r':42},'twist':{'hand_r':80}})
JOB={
 # shampoo in the hair, looking up at the shower, one hand out for water that does not come
 'mandi':lambda n:person(n,[berdiri(**{'spine_02':{'r':(-3,0,0)},'neck_01':{'r':(-10,0,0)},'head':{'r':(-20,-6,0)},'clavicle_r':(-1,.25,0),'upperarm_r':(-.55,-.12,.85),'lowerarm_r':(.20,.78,.50),'hand_r':(.25,.45,.8),'curl':{'l':22,'r':12},'twist':{'hand_r':100}}),
   berdiri(**{'spine_02':{'r':(2,0,0)},'neck_01':{'r':(0,0,0)},'head':{'r':(-4,-14,4)},'clavicle_r':(-1,.15,0),'upperarm_r':(-.6,-.35,.75),'lowerarm_r':(.25,.55,.7),'hand_r':(.3,.25,.9),'curl':{'l':22,'r':18},'twist':{'hand_r':100}})],
   ['namuhekam_male_polo_shirt','cortu_cargo_pants','shoes05'],skin='asian_m',brow='eyebrow003',foam=True,towel=dict(x0=.95,x1=2.15,front=10.4,back=10.0,hex='#e9b23c'),dyes={'namuhekam_male_polo_shirt':dye('#4f8f9c'),'cortu_cargo_pants':dye('#4a4f5c')},muscle=.45,weight=.62,height=.45,age=.62,extra={ex+'mouth-open':.55,ex+'eyebrows-left-inner-up':.9,ex+'eyebrows-right-inner-up':.9,ex+'mouth-depression':.4}),
 'gigi':lambda n:person(n,[berdiri(**{'head':{'r':(4,-4,0)},'ik':{'r':((-1.75,-.75,.95),(-1,-.8,.1))},'hand_r':(.75,.50,.05),'curl':{'l':25,'r':78},'twist':{'hand_r':20}}),berdiri(**{'head':{'r':(4,2,0)},'ik':{'r':((-1.35,-.70,1.05),(-1,-.75,.15))},'hand_r':(.75,.48,.05),'curl':{'l':25,'r':78},'twist':{'hand_r':20}})],
   ['toigo_basic_tucked_t-shirt','toigo_wool_pants','shoes06'],hair='short04',skin='asian_m',brow='eyebrow002',dyes={'toigo_basic_tucked_t-shirt':dye('#d9952f')},muscle=.5,weight=.45,height=.5,extra={ex+'mouth-open':.25,ex+'mouth-retraction':.5}),
 'duduk':lambda n:person(n,[berdiri(**{'spine_01':{'r':(-8,0,0)},'neck_01':{'r':(10,0,0)},'head':{'r':(8,0,0)},'thigh_l':(.22,-.10,1),'thigh_r':(-.16,-.10,1),'calf_l':(.06,-1,.10),'calf_r':(-.02,-1,.18),'foot_l':(.2,-.25,1),'foot_r':(-.2,-.25,1),'upperarm_l':(.28,-.9,.35),'lowerarm_l':(-.25,-.15,1),'hand_l':(-.5,.15,.9),'upperarm_r':(-.28,-.9,.35),'lowerarm_r':(.25,-.12,1),'hand_r':(.5,.15,.9),'curl':{'l':45,'r':45}})],['male_casualsuit03','shoes04'],hair='short02',hairtint=(.35,.3,.3),skin='middleage_asian_male',brow='eyebrow009',age=.7,weight=.66,height=.45),
 'masak':lambda n:person(n,[berdiri(**{'head':{'r':(14,0,0)},'neck_01':{'r':(8,0,0)},'upperarm_l':(.3,-.9,.35),'lowerarm_l':(-.15,-.15,1),'hand_l':(-.2,-.1,1),'upperarm_r':(-.3,-.85,.45),'lowerarm_r':(.1,.05,1),'hand_r':(.1,-.2,1),'curl':{'l':50,'r':60}})],['toigo_fisherman_sweater','toigo_long_full_skirt','shoes01'],puff={'toigo_fisherman_sweater':.10},hijab='#c9737f',skin='young_asian_female',g='female',dyes={'toigo_fisherman_sweater':dye('#e6d9c4',.9),'toigo_long_full_skirt':dye('#6b5a66',.22)},age=.6,weight=.55,height=.45,brow='eyebrow006'),
 'jalan':lambda n:person(n,[berdiri(**{'thigh_l':(.05,-1,.42),'calf_l':(.02,-1,.12),'foot_l':(.1,-.1,1),'thigh_r':(-.05,-1,-.25),'calf_r':(-.02,-1,-.62),'foot_r':(-.1,-.9,.7),'upperarm_l':dn(1,.16,-.35),'lowerarm_l':dn(1,.05,.0),'hand_l':dn(1,0,.05),'upperarm_r':dn(-1,.16,.35),'lowerarm_r':dn(-1,.0,.6),'hand_r':dn(-1,0,.5)})],['male_casualsuit05','shoes06'],hair='short01',skin='asian_m',brow='eyebrow004',height=.5),
 'telefon':lambda n:person(n,[berdiri(**{'head':{'r':(16,4,0)},'neck_01':{'r':(8,0,0)},'upperarm_r':(-.22,-.9,.25),'lowerarm_r':(.35,.55,.8),'hand_r':(.3,.6,.6),'thigh_r':(-.12,-1,.08),'curl':{'l':25,'r':40},'twist':{'hand_r':80}})],['toigo_fisherman_sweater','toigo_long_full_skirt','shoes04'],puff={'toigo_fisherman_sweater':.10},dyes={'toigo_fisherman_sweater':dye('#3d6a78',.8),'toigo_long_full_skirt':dye('#2e3440',.22)},hijab='#e3cfae',skin='middleage_asian_female',g='female',age=.55,weight=.5,height=.5,brow='eyebrow006'),
 'dara':lambda n:person(n,[berdiri(**{'head':{'r':(0,18,4)},'upperarm_l':(.5,-.8,-.1),'lowerarm_l':(-.45,-.75,.35),'hand_l':(-.6,-.6,.4),'thigh_r':(-.1,-1,.1)})],['toigo_fisherman_sweater','toigo_wool_pants','shoes05'],puff={'toigo_fisherman_sweater':.09},hair='bob01',skin='young_asian_female',g='female',dyes={'toigo_fisherman_sweater':dye('#b8554a',.9),'toigo_wool_pants':dye('#3c4658')},age=.5,height=.45,brow='eyebrow006'),
 'teknik':lambda n:person(n,[berdiri(**{'spine_01':{'r':(16,0,0)},'spine_02':{'r':(12,0,0)},'neck_01':{'r':(14,0,0)},'head':{'r':(16,0,0)},'upperarm_r':(-.25,-.75,.6),'lowerarm_r':(.1,-.35,1),'hand_r':(.05,-.35,1),'curl':{'l':25,'r':70},'thigh_l':(.1,-1,.12),'thigh_r':(-.1,-1,-.06)})],['male_casualsuit01','shoes03'],hair='short01',skin='asian_m',brow='eyebrow009',vest=True,age=.6,weight=.55,height=.5),
 'teknik2':lambda n:person(n,[berdiri(**{'spine_01':{'r':(6,0,0)},'neck_01':{'r':(14,0,0)},'head':{'r':(18,0,0)},'upperarm_r':(-.45,-.35,.8),'lowerarm_r':(.42,.88,.25),'hand_r':(.6,.7,.1),'curl':{'l':25,'r':35},'twist':{'hand_r':60}})],['male_casualsuit01','shoes03'],hair='short02',hairtint=(.35,.3,.3),skin='middleage_asian_male',brow='eyebrow009',vest=True,age=.72,weight=.6,height=.45),
 # ---- api-video: in the lift (calm, then coughing), on the stairs (two steps of a walk), at the doors, at the window
 'lif1':lambda n:person(n,[berdiri(**{'head':{'r':(-6,8,0)},'neck_01':{'r':(0,0,0)}}),berdiri(**{'spine_01':{'r':(12,0,0)},'spine_02':{'r':(10,0,0)},'neck_01':{'r':(8,0,0)},'head':{'r':(14,4,0)},'ik':{'r':((-.35,-.55,1.15),(-1,-.9,.15))},'hand_r':(.75,.45,-.05),'curl':{'l':40,'r':75},'upperarm_l':(.55,-.8,.35),'lowerarm_l':(.1,-.35,1),'hand_l':(.1,-.1,1)})],['male_casualsuit05','shoes06'],hair='short02',skin='asian_m',brow='eyebrow004',height=.5,extra={ex+'mouth-open':.06}),
 'lif2':lambda n:person(n,[berdiri(**{'head':{'r':(0,-10,0)}}),berdiri(**{'spine_01':{'r':(10,0,0)},'spine_02':{'r':(12,0,0)},'neck_01':{'r':(12,0,0)},'head':{'r':(16,0,0)},'ik':{'r':((-.30,-.60,1.25),(-1,-.9,.15))},'hand_r':(.75,.45,-.05),'curl':{'l':30,'r':60},'upperarm_l':(.25,-.9,.35),'lowerarm_l':(-.55,-.05,.8),'hand_l':(-.8,.1,.4)})],['toigo_fisherman_sweater','toigo_long_full_skirt','shoes04'],puff={'toigo_fisherman_sweater':.10},hijab='#7f9ab5',skin='young_asian_female',g='female',dyes={'toigo_fisherman_sweater':dye('#c9a24a',.8),'toigo_long_full_skirt':dye('#3a4152',.22)},age=.55,weight=.5,height=.45,brow='eyebrow006',extra={ex+'mouth-open':.05}),
 'lif3':lambda n:person(n,[berdiri(**{'head':{'r':(-4,0,0)}}),berdiri(**{'spine_02':{'r':(5,0,0)},'head':{'r':(-4,-8,0)},'upperarm_r':(-.25,-.25,.95),'lowerarm_r':(.05,.10,1),'hand_r':(0,.05,1),'beda':{'index_r':.1},'curl':{'l':35,'r':75},'twist':{'hand_r':-20}})],['toigo_basic_tucked_t-shirt','toigo_wool_pants','shoes05'],puff={'toigo_wool_pants':.06},hair='short04',skin='asian_m',brow='eyebrow002',dyes={'toigo_basic_tucked_t-shirt':dye('#b94a3c')},muscle=.5,weight=.5,height=.48,age=.55,extra={ex+'mouth-open':.08}),
 'turunA':lambda n:person(n,[langkah(1),langkah(-1)],['namuhekam_male_polo_shirt','cortu_cargo_pants','shoes05'],hair='short01',skin='asian_m',brow='eyebrow003',dyes={'namuhekam_male_polo_shirt':dye('#e08a2e'),'cortu_cargo_pants':dye('#3e4a5c')},muscle=.5,weight=.5,height=.5,age=.55),
 'turunB':lambda n:person(n,[langkah(-1),langkah(1)],['toigo_fisherman_sweater','toigo_wool_pants','shoes05'],puff={'toigo_fisherman_sweater':.15,'toigo_wool_pants':.06},hair='bob01',skin='young_asian_female',g='female',dyes={'toigo_fisherman_sweater':dye('#4f8f7f',.9),'toigo_wool_pants':dye('#3c4658')},age=.5,height=.45,brow='eyebrow006'),
 'tolak':lambda n:person(n,[berdiri(**{'spine_01':{'r':(10,0,0)},'spine_02':{'r':(6,0,0)},'head':{'r':(-4,0,0)},'upperarm_r':(-.2,-.25,.95),'lowerarm_r':(0,.15,1),'hand_r':(0,.8,.6),'upperarm_l':(.2,-.25,.95),'lowerarm_l':(0,.15,1),'hand_l':(0,.8,.6),'curl':{'l':12,'r':12},'thigh_l':(.05,-1,.35),'calf_l':(.02,-1,.0),'thigh_r':(-.05,-1,-.30),'calf_r':(-.02,-1,-.45)}),berdiri(**{'spine_01':{'r':(16,0,0)},'spine_02':{'r':(8,0,0)},'head':{'r':(-8,0,0)},'upperarm_r':(-.3,-.55,.8),'lowerarm_r':(0,.30,1),'hand_r':(0,.8,.6),'upperarm_l':(.3,-.55,.8),'lowerarm_l':(0,.30,1),'hand_l':(0,.8,.6),'curl':{'l':12,'r':12},'thigh_l':(.05,-1,.45),'calf_l':(.02,-1,.05),'thigh_r':(-.05,-1,-.38),'calf_r':(-.02,-1,-.5)})],['toigo_basic_tucked_t-shirt','toigo_wool_pants','shoes06'],puff={'toigo_wool_pants':.06},hair='short01',skin='asian_m',brow='eyebrow002',dyes={'toigo_basic_tucked_t-shirt':dye('#4d79a8')},muscle=.55,weight=.5,height=.5,age=.52),
 'tingkap':lambda n:person(n,[berdiri(**{'head':{'r':(0,10,-4)},'ik':{'r':((-.95,.35,-.15),(-1,-.8,.2))},'hand_r':(.25,.9,.1),'upperarm_l':(.75,.55,.35),'lowerarm_l':(.35,.9,.15),'hand_l':(.35,.9,.1),'curl':{'l':8,'r':55}}),berdiri(**{'head':{'r':(0,4,-4)},'ik':{'r':((-.95,.35,-.15),(-1,-.8,.2))},'hand_r':(.25,.9,.1),'upperarm_l':(.75,.55,.35),'lowerarm_l':(-.35,.9,.15),'hand_l':(-.45,.85,.1),'curl':{'l':8,'r':55}})],['toigo_fisherman_sweater','toigo_wool_pants','shoes04'],puff={'toigo_fisherman_sweater':.27,'toigo_wool_pants':.03},hair='bob01',skin='young_asian_female',g='female',dyes={'toigo_fisherman_sweater':dye('#d9624f',.9),'toigo_wool_pants':dye('#48506a')},age=.5,height=.45,brow='eyebrow006',extra={ex+'mouth-open':.5}),
 'lutut':lambda n:person(n,[lutut(0),lutut(1)],['toigo_basic_tucked_t-shirt','toigo_wool_pants','shoes06'],puff={'toigo_wool_pants':.06},hair='short01',skin='asian_m',brow='eyebrow002',dyes={'toigo_basic_tucked_t-shirt':dye('#4d79a8')},muscle=.55,weight=.5,height=.5,age=.52),
 # ---- guli-video: "kau" in pyjamas (lying, on the stairs, knocking, at the tap), the guard, the neighbours, two suspects. Lying people are posed upright and laid down in the film.
 'tidur':lambda n:person(n,[berdiri(**{'neck_01':{'r':(10,0,0)},'head':{'r':(4,4,0)},'upperarm_l':(.35,-1,.05),'lowerarm_l':(.05,-1,.18),'hand_l':(0,-1,.05),'upperarm_r':(-.42,-1,.10),'lowerarm_r':(.62,-.55,.42),'hand_r':(.9,-.25,.02)}),berdiri(**{'neck_01':{'r':(12,0,0)},'head':{'r':(4,0,0)},'upperarm_l':(.35,-1,.05),'lowerarm_l':(.05,-1,.18),'hand_l':(0,-1,.05),'upperarm_r':(-.42,-1,.10),'lowerarm_r':(.62,-.55,.42),'hand_r':(.9,-.25,.02)})],BAJU,puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[tutup,besar],**KAU),
 'naik':lambda n:person(n,[naik(1),naik(-1)],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[marah,marah],**KAU),
 'ketuk':lambda n:person(n,[berdiri(**{'spine_01':{'r':(6,0,0)},'head':{'r':(-4,0,0)},'upperarm_r':(-.28,-.30,.9),'lowerarm_r':(.15,.95,.35),'hand_r':(.1,.9,.45),'curl':{'l':70,'r':88},'thigh_l':(.08,-1,.14),'thigh_r':(-.08,-1,-.12)}),berdiri(**{'spine_01':{'r':(9,0,0)},'head':{'r':(-6,0,0)},'upperarm_r':(-.24,-.10,1),'lowerarm_r':(.10,.50,.85),'hand_r':(.05,.55,.85),'curl':{'l':70,'r':88},'thigh_l':(.08,-1,.14),'thigh_r':(-.08,-1,-.12)})],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[marah,{**marah,ex+'mouth-open':.5}],**KAU),
 'pili':lambda n:person(n,[berdiri(**{'spine_01':{'r':(12,0,0)},'neck_01':{'r':(12,0,0)},'head':{'r':(14,0,0)},'upperarm_r':(-.18,-.80,.60),'lowerarm_r':(.10,.10,1),'hand_r':(.1,-.15,1),'curl':{'l':25,'r':45}}),berdiri(**{'spine_01':{'r':(14,0,0)},'neck_01':{'r':(12,0,0)},'head':{'r':(16,0,0)},'upperarm_r':(-.18,-.85,.60),'lowerarm_r':(.10,-.08,1),'hand_r':(.1,-.45,1),'curl':{'l':25,'r':55}})],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,**KAU),
 'pakcik':lambda n:person(n,[berdiri(**{'spine_01':{'r':(12,0,0)},'neck_01':{'r':(12,0,0)},'head':{'r':(14,0,0)},'upperarm_r':(-.18,-.80,.60),'lowerarm_r':(.10,.10,1),'hand_r':(.1,-.15,1),'curl':{'l':25,'r':45}}),berdiri(**{'spine_01':{'r':(14,0,0)},'neck_01':{'r':(12,0,0)},'head':{'r':(16,0,0)},'upperarm_r':(-.18,-.85,.60),'lowerarm_r':(.10,-.08,1),'hand_r':(.1,-.45,1),'curl':{'l':25,'r':55}})],['namuhekam_male_polo_shirt','cortu_cargo_pants','shoes05'],hair='short01',hairtint=(.62,.62,.64),skin='middleage_asian_male',brow='eyebrow009',dyes={'namuhekam_male_polo_shirt':dye('#a8553c'),'cortu_cargo_pants':dye('#5a5446')},age=.74,weight=.66,height=.44),
 'guard':lambda n:person(n,[berdiri(**{'head':{'r':(0,0,0)}}),berdiri(**{'head':{'r':(4,10,9)},'clavicle_l':(1,.32,0),'clavicle_r':(-1,.32,0),'upperarm_l':(.42,-.9,.12),'lowerarm_l':(.55,.10,.85),'hand_l':(.8,.05,.6),'upperarm_r':(-.42,-.9,.12),'lowerarm_r':(-.55,.10,.85),'hand_r':(-.8,.05,.6),'twist':{'hand_l':-95,'hand_r':95},'curl':{'l':10,'r':10}})],['namuhekam_male_polo_shirt','cortu_cargo_pants','shoes03'],hair='short01',skin='middleage_asian_male',brow='eyebrow009',puff={'namuhekam_male_polo_shirt':.20},dyes={'namuhekam_male_polo_shirt':dye('#7fa6cf'),'cortu_cargo_pants':dye('#1f2738')},age=.70,weight=.60,height=.5,muka=[{},{ex+'eyebrows-left-up':1,ex+'eyebrows-right-up':1,ex+'mouth-depression':.7}]),
 'jiran':lambda n:person(n,[berdiri(**{'neck_01':{'r':(12,0,0)},'head':{'r':(4,-6,0)},'upperarm_l':(.45,-.45,.78),'lowerarm_l':(-.93,.12,.36),'hand_l':(-1,.10,-.25),'upperarm_r':(-.45,-.52,.74),'lowerarm_r':(.93,-.14,.38),'hand_r':(1,-.05,-.25),'curl':{'l':35,'r':35}}),berdiri(**{'neck_01':{'r':(14,0,0)},'head':{'r':(4,0,0)},'upperarm_l':(.38,-.45,.78),'lowerarm_l':(-.93,.14,.36),'hand_l':(-1,.10,-.25),'upperarm_r':(-.38,-.52,.74),'lowerarm_r':(.93,-.14,.38),'hand_r':(1,-.05,-.25),'curl':{'l':48,'r':48}})],['toigo_basic_tucked_t-shirt','toigo_wool_pants'],puff={'toigo_wool_pants':.06},dyes={'toigo_basic_tucked_t-shirt':dye('#c98a2f'),'toigo_wool_pants':dye('#54433a')},hair='short04',hairtint=(.45,.42,.42),skin='middleage_asian_male',brow='eyebrow009',age=.66,weight=.70,height=.46,muka=[tutup,{**besar,ex+'mouth-compression':.6,ex+'eyebrows-left-inner-up':.8,ex+'eyebrows-right-inner-up':.8}]),
 'budak':lambda n:person(n,[berdiri(**{'spine_01':{'r':(26,0,0)},'spine_02':{'r':(14,0,0)},'neck_01':{'r':(-8,0,0)},'head':{'r':(-6,8,0)},'thigh_l':(.50,.10,1),'thigh_r':(-.50,.10,1),'calf_l':(.02,-1,-.55),'calf_r':(-.02,-1,-.55),'foot_l':(.3,-.30,1),'foot_r':(-.3,-.30,1),'upperarm_l':(.35,-.8,.6),'lowerarm_l':(-.2,-.2,1),'hand_l':(-.3,-.3,1),'upperarm_r':(-.15,-.95,.55),'lowerarm_r':(.05,-.9,.65),'hand_r':(.05,-.45,1),'curl':{'l':35,'r':60}}),berdiri(**{'spine_01':{'r':(22,0,0)},'spine_02':{'r':(12,0,0)},'neck_01':{'r':(-14,0,0)},'head':{'r':(-16,-6,0)},'thigh_l':(.50,.10,1),'thigh_r':(-.50,.10,1),'calf_l':(.02,-1,-.55),'calf_r':(-.02,-1,-.55),'foot_l':(.3,-.30,1),'foot_r':(-.3,-.30,1),'upperarm_l':(.35,-.8,.6),'lowerarm_l':(-.2,-.2,1),'hand_l':(-.3,-.3,1),'upperarm_r':(-.15,-.90,.65),'lowerarm_r':(.05,-.75,.85),'hand_r':(.05,-.1,1),'curl':{'l':35,'r':20}})],['namuhekam_male_polo_shirt','cortu_cargo_pants','shoes05'],hair='short02',hairtint=(.35,.3,.3),skin='asian_m',brow='eyebrow002',puff={'namuhekam_male_polo_shirt':.14,'cortu_cargo_pants':.05},dyes={'namuhekam_male_polo_shirt':dye('#2f8f9d'),'cortu_cargo_pants':dye('#6b5844')},age=.115,muscle=.5,weight=.5,height=.5,extra={ex+'mouth-corner-puller':.7}),
 'kantoi':lambda n:person(n,[berdiri(**{'spine_02':{'r':(8,0,0)},'neck_01':{'r':(18,0,0)},'head':{'r':(30,0,0)},'hand_l':(.02,-1,0),'hand_r':(-.02,-1,0),'curl':{'l':8,'r':8}}),berdiri(**{'head':{'r':(2,0,8)},'clavicle_l':(1,.38,0),'clavicle_r':(-1,.38,0),'upperarm_l':(.42,-.9,.15),'lowerarm_l':(.55,.25,.80),'hand_l':(.8,.25,.55),'upperarm_r':(-.42,-.9,.15),'lowerarm_r':(-.55,.25,.80),'hand_r':(-.8,.25,.55),'twist':{'hand_l':-95,'hand_r':95},'curl':{'l':8,'r':8}})],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[{},{**besar,ex+'mouth-compression':.7,ex+'mouth-corner-puller':.5}],**KAU),
 'bayang':lambda n:person(n,[berdiri(**{'spine_02':{'r':(8,0,0)},'neck_01':{'r':(18,0,0)},'head':{'r':(30,0,0)},'hand_l':(.02,-1,0),'hand_r':(-.02,-1,0),'curl':{'l':8,'r':8}}),berdiri(**{'spine_02':{'r':(4,0,0)},'neck_01':{'r':(8,0,0)},'head':{'r':(8,0,10)},'hand_l':(.02,-1,0),'hand_r':(-.02,-1,0),'curl':{'l':8,'r':8}})],['toigo_fisherman_sweater','toigo_long_full_skirt'],puff={'toigo_fisherman_sweater':.10},hair='long01',hairtint=(.12,.11,.12),skin='young_asian_female',g='female',dyes={'toigo_fisherman_sweater':dye('#c9c7c1',.5),'toigo_long_full_skirt':dye('#d2d0ca',.02)},age=.5,height=.55,weight=.35,brow='eyebrow006'),
 # ---- kabel-lif-video: "kau" in the lift (calm, then braced; a jump; riding up), and at the door with a phone
 'gayut':lambda n:person(n,[berdiri(**{'head':{'r':(2,6,0)},'neck_01':{'r':(2,0,0)}}),berdiri(**{'spine_01':{'r':(6,0,0)},'head':{'r':(-10,0,0)},'thigh_l':(.34,-1,.34),'calf_l':(.06,-1,-.30),'foot_l':(.35,-.40,1),'thigh_r':(-.34,-1,.34),'calf_r':(-.06,-1,-.30),'foot_r':(-.35,-.40,1),'clavicle_l':(1,.10,0),'clavicle_r':(-1,.10,0),'upperarm_l':(.95,-.38,.20),'lowerarm_l':(.92,.30,.25),'hand_l':(.45,.88,.1),'upperarm_r':(-.95,-.38,.20),'lowerarm_r':(-.92,.30,.25),'hand_r':(-.45,.88,.1),'curl':{'l':6,'r':6}})],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[{},{**besar,ex+'mouth-open':.7}],**KAU),
 'lompat':lambda n:person(n,[berdiri(**{'spine_01':{'r':(14,0,0)},'head':{'r':(-8,0,0)},'thigh_l':(.20,-1,.55),'calf_l':(.04,-1,-.55),'thigh_r':(-.20,-1,.55),'calf_r':(-.04,-1,-.55),'upperarm_l':(.40,-.85,-.45),'lowerarm_l':(.1,-.8,-.1),'upperarm_r':(-.40,-.85,-.45),'lowerarm_r':(-.1,-.8,-.1)}),berdiri(**{'head':{'r':(-12,0,0)},'thigh_l':(.20,-.80,.60),'calf_l':(.05,-.60,-.80),'foot_l':(.1,-1,.25),'thigh_r':(-.16,-1,.22),'calf_r':(-.05,-.60,-.80),'foot_r':(-.1,-1,.15),'clavicle_l':(1,.5,0),'clavicle_r':(-1,.5,0),'upperarm_l':(.55,.80,.20),'lowerarm_l':(.15,1,.15),'hand_l':(.1,1,.1),'upperarm_r':(-.55,.80,.20),'lowerarm_r':(-.15,1,.15),'hand_r':(-.1,1,.1),'curl':{'l':12,'r':12}})],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[besar,{**besar,ex+'mouth-open':.6}],**KAU),
 'himpit':lambda n:person(n,[berdiri(**{'spine_01':{'r':(8,0,0)},'neck_01':{'r':(-8,0,0)},'head':{'r':(-26,0,0)},'thigh_l':(.26,-1,.42),'calf_l':(.05,-1,-.42),'thigh_r':(-.26,-1,.42),'calf_r':(-.05,-1,-.42),'upperarm_l':(.75,-.65,.15),'lowerarm_l':(.55,-.45,.55),'hand_l':(.5,-.1,.8),'upperarm_r':(-.75,-.65,.15),'lowerarm_r':(-.55,-.45,.55),'hand_r':(-.5,-.1,.8),'curl':{'l':10,'r':10}}),berdiri(**{'spine_01':{'r':(26,0,0)},'spine_02':{'r':(16,0,0)},'neck_01':{'r':(12,0,0)},'head':{'r':(14,0,0)},'thigh_l':(.30,-.62,.95),'calf_l':(.04,-1,-.72),'thigh_r':(-.30,-.62,.95),'calf_r':(-.04,-1,-.72),'foot_l':(.25,-.35,1),'foot_r':(-.25,-.35,1),'upperarm_l':(.62,.30,.75),'lowerarm_l':(-.55,.80,-.12),'hand_l':(-.8,.45,-.35),'upperarm_r':(-.62,.30,.75),'lowerarm_r':(.55,.80,-.12),'hand_r':(.8,.45,-.35),'curl':{'l':25,'r':25}})],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[{**besar,ex+'mouth-open':.6},tutup],**KAU),
 'baring':lambda n:person(n,[berdiri(**{'neck_01':{'r':(10,0,0)},'head':{'r':(4,4,0)},'upperarm_l':(.35,-1,.05),'lowerarm_l':(.05,-1,.18),'hand_l':(0,-1,.05),'upperarm_r':(-.42,-1,.10),'lowerarm_r':(.62,-.55,.42),'hand_r':(.9,-.25,.02)}),berdiri(**{'neck_01':{'r':(12,0,0)},'head':{'r':(4,0,0)},'upperarm_l':(.35,-1,.05),'lowerarm_l':(.05,-1,.18),'hand_l':(0,-1,.05),'upperarm_r':(-.42,-1,.10),'lowerarm_r':(.62,-.55,.42),'hand_r':(.9,-.25,.02)})],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,muka=[besar,besar],**KAU),
 'leka':lambda n:person(n,[leka(1),leka(-1)],BAJU+['shoes05'],puff={'toigo_wool_pants':.06},dyes=WARNA,**KAU),
}
for n,f in JOB.items():
    if not only or n in only: f(n)
