# builds the person: MakeHuman body + face from the picture + striped shirt with rolled sleeves + rolled trousers + strand hair + 70 bones -> GLB
# usage (python with bpy, cv2, scipy): bina.py front.jpg out.glb
import bpy, bmesh, cv2, sys, json, struct, numpy as np, os
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mh import *; import muka
PHOTO,OUT=sys.argv[1:3]; J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'muka.json'))); rs=np.random.RandomState(5)
# ---- shape
v0,vt,fs=obj(D+'3dobjs/base.obj'); V=muka.body()
for n,w in J['targets'].items():
    for m in ([n,n.replace('/l-','/r-')] if '/l-' in n else [n]): V=apply(V,m,w)
V0=V; V=muka.warp(V,J); bodyv=np.array(sorted(set(x for f in fs if f[2]=='body' for x in f[0]))); lo,hi=V[bodyv,1].min(),V[bodyv,1].max(); SC=1.68/(hi-lo); tom=lambda p:(np.asarray(p)-[0,lo,0])*SC
# eyeballs stay round: each one only moves with its lids; the lids are then laid on the ball
ep,_,_=clothes(P+'eyes/high-poly/high-poly.mhclo',V0); rim=muka.EYE_UP+muka.EYE_LO; BALL={}
for s_ in(1,-1):
    m=ep[:,0]*s_>0; mv=(V[rim]-V0[rim]).mean(0)*[s_,1,1]; ep[m]+=mv; C=(ep[m].min(0)+ep[m].max(0))/2; R=(ep[m][:,0].max()-ep[m][:,0].min())/2; ep[m,2]-=.022; C[2]=ep[m][:,2].min()+R; BALL[s_]=(C,R)
NB=[[] for _ in V]
for f in fs:
    if f[2]=='body':
        for a_,b_ in zip(f[0],f[0][1:]+f[0][:1]): NB[a_].append(b_); NB[b_].append(a_)
def lay(V,gap=.010):
    V=V.copy()
    for s_,(C,R) in BALL.items():
        near=[i for i in bodyv if np.linalg.norm(V[i]-C)<R*1.9 and V[i,2]>C[2]]; D_=np.zeros_like(V)
        for it in range(7):                                     # push out of the ball, then spread the push so no ledge is left
            for i in near:
                p=V[i]+D_[i]; d=p-C; r=np.linalg.norm(d)
                if r<R+gap and r>R*.5 and d[2]>.2*R: D_[i]+=d/r*(R+gap-r)
            if it<6: D_[near]=[.35*D_[i]+.65*D_[NB[i]].mean(0) for i in near]
        V=V+D_
    return V
V=lay(V); Vc=V.copy()
for s_,nm in((1,'left'),(-1,'right')):
    i,d=target('expression/units/asian/eye-%s-closure'%nm); up=muka.EYE_UP; lo_=np.array(muka.EYE_LO+[muka.EYE_IN,muka.EYE_OUT]); dd=dict(zip(target('expression/units/asian/eye-left-closure')[0].tolist(),target('expression/units/asian/eye-left-closure')[1][:,1])); o=np.argsort(V[lo_,0]); u=[x for x in up if dd.get(x,0)<-.01]; xs=V[u,0]; need=V[u,1]-np.interp(xs,V[lo_[o],0],V[lo_[o],1])+.012; ra=need/np.array([-dd[x] for x in u]); oo=np.argsort(xs); Vc[i]+=d*np.where(d[:,1]<0,np.interp(V[i,0]*s_,xs[oo],ra[oo]),.15)[:,None]
Vc=lay(Vc,.013)
# ---- bones: all have an unturned rest pose, so a pose is just rotations
KEEP='root spine05 spine04 spine03 spine02 spine01 neck01 neck02 neck03 head jaw eye.L eye.R'.split()+[b+s for s in('.L','.R') for b in 'clavicle shoulder01 upperarm01 upperarm02 lowerarm01 lowerarm02 wrist metacarpal1 metacarpal2 metacarpal3 metacarpal4 upperleg01 upperleg02 lowerleg01 lowerleg02 foot toe1-1 toe2-1 toe3-1 toe4-1 toe5-1'.split()+[f'finger{i}-{j}' for i in range(1,6) for j in(1,2,3)]]
W0,SK=weights(len(V),KEEP); jp=lambda n:V[SK['joints'][n]].mean(0)
def par(b):
    p=SK['bones'][b]['parent']
    while p and p not in KEEP: p=SK['bones'][p]['parent']
    return p
HEAD={b:tom(jp(SK['bones'][b]['head'])) for b in KEEP}; order=[]
def walk(p):
    for b in KEEP:
        if par(b)==p: order.append(b); walk(b)
walk(None); ix=[KEEP.index(b) for b in order]; W0=W0[:,ix]; KEEP=order
# ---- blender helpers: mesh <-> arrays, weights travel as vertex groups
def mk(name,P,F,UV=None,W=None):
    me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],F); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    if UV is not None: me.uv_layers.new(name='u'); me.uv_layers[0].data.foreach_set('uv',np.array([c for f in UV for c in f],np.float32).ravel())
    if W is not None:
        for j,b in enumerate(KEEP):
            g=ob.vertex_groups.new(name=b); q=np.where(W[:,j]>1e-4)[0]
            for i in q: g.add([int(i)],float(W[i,j]),'REPLACE')
    return ob
def mod(ob,ty,**k):
    m=ob.modifiers.new('m',ty); [setattr(m,a,b) for a,b in k.items()]; bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=m.name)
def out(ob):
    me=ob.data; me.calc_loop_triangles(); n=len(me.vertices); P=np.zeros(n*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.zeros(n*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3)
    T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',T); L=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',L); U=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2)
    W=np.zeros((n,len(KEEP)))
    for v in me.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    k=np.c_[L,np.round(U*1e5).astype(int)]; u,a,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); vi=L[a]
    return dict(P=P[vi],N=N[vi],U=U[a],W=W[vi],F=inv.ravel()[T].reshape(-1,3),vi=vi)
parts={}; El,Wr={},{}
for s in '.L','.R': El[s]=HEAD['lowerarm01'+s]; Wr[s]=HEAD['wrist'+s]
CUT=.30; HEM=.255            # sleeve ends this far down the forearm; trouser cuff top height in metres
# ---- clothes
cd=P+'clothes/male_casualsuit03/male_casualsuit03'; cp,cr,cw=clothes(cd+'.mhclo',V); _,cu,cf=obj(cd+'.obj'); CW=(W0[cr]*np.abs(cw)[...,None]).sum(1); CW/=CW.sum(1,keepdims=True); cp=tom(cp)
par_=list(range(len(cp)))
def find(a):
    while par_[a]!=a: par_[a]=par_[par_[a]]; a=par_[a]
    return a
for f in cf:
    for x in f[0][1:]: par_[find(x)]=find(f[0][0])
roots={}; 
for i in range(len(cp)): roots.setdefault(find(i),[]).append(i)
for r,l in roots.items(): print('piece',len(l),cp[l].min(0).round(2),cp[l].max(0).round(2))
def sub(sel):
    m={o:n for n,o in enumerate(sel)}; F=[f for f in cf if f[0][0] in m]; return cp[sel],[[m[x] for x in f[0]] for f in F],[[cu[t] for t in f[1]] for f in F],CW[sel]
shirt,jeans=[],[]
for l in roots.values(): (shirt if cp[l,1].max()>1.15 else jeans).extend(l)
def cuff(ob,axis,co,wid,th,name,rep):
    # rolled cloth: a band around the open end, following its shape
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); E=[e for e in bm.edges if e.is_boundary and all(abs((np.array(v.co)-co)@axis)<2e-3 for v in e.verts)]; nx={}
    for e in E: a,b=[v.index for v in e.verts]; nx.setdefault(a,[]).append(b); nx.setdefault(b,[]).append(a)
    bm.verts.ensure_lookup_table(); best_=[]
    for st in list(nx):
        if st in best_: continue
        loop=[st]; prev=None
        while len(loop)<200:
            c=[q for q in nx[loop[-1]] if q!=prev and (q==st or q not in loop)]; prev=loop[-1]
            if not c or (c[0]==st): break
            loop.append(c[0])
        if len(loop)>len(best_): best_=loop
    loop=best_
    print(name,'rim',len(loop),'of',len(nx),sorted({len(x) for x in nx.values()}),flush=True)
    Q=np.array([bm.verts[i].co for i in loop]); W=np.zeros((len(loop),len(KEEP)))
    for j,i in enumerate(loop):
        for g in me.vertices[i].groups: W[j,g.group]=g.weight
    bm.free(); c=Q.mean(0); R=Q-c; R-=np.outer(R@axis,axis); ln=np.linalg.norm(R,axis=1,keepdims=True); R/=ln; d=np.r_[0,np.cumsum(np.linalg.norm(np.roll(Q,-1,0)-Q,axis=1))]; m=len(loop)
    prof=[(-.004,-.006),(.006,-.004),(.010,.001),(.011,.35*th+.002),(.008,th),(-.006,th*1.12),(-wid*.35,th*1.15),(-wid*.7,th*1.05),(-wid+.005,th*.95),(-wid,th*.45),(-wid+.003,-.002)]   # along the limb, outward
    a=np.linspace(0,2*np.pi,m,endpoint=False); ph=rs.rand()*6; P_,U_,W_=[],[],[]
    for r,(al,o) in enumerate(prof):
        for i in range(m+1):
            k=i%m; wob=.0022*np.sin(3*a[k]+ph+al*40)+.0016*np.sin(7*a[k]+ph*2); P_.append(Q[k]+axis*(al+wob*1.3*(r>2))+R[k]*(o+wob*(o>.004))); U_.append((d[i]*rep,al*rep+.5)); W_.append(W[k])
    F=[[r*(m+1)+i,r*(m+1)+i+1,(r+1)*(m+1)+i+1,(r+1)*(m+1)+i] for r in range(len(prof)-1) for i in range(m)]
    o=mk(name,np.array(P_),F,[[U_[x] for x in f] for f in F],np.array(W_)); mod(o,'SUBSURF',levels=1)
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return out(o)
def cut(ob,co,no,pred):
    b=bmesh.new(); b.from_mesh(ob.data); g=[f for f in b.faces if pred(np.array(f.calc_center_median()))]; g=list({x for f in g for x in [f,*f.edges,*f.verts]}); bmesh.ops.bisect_plane(b,geom=g,plane_co=co,plane_no=no,clear_outer=True); b.to_mesh(ob.data); b.free()
sh=mk('shirt',*sub(shirt)); je=mk('jeans',*sub(jeans)); cuffs=[]
for s,k in ('.L',1),('.R',-1):
    ax=Wr[s]-El[s]; co=El[s]+ax*CUT; ax=ax/np.linalg.norm(ax); cut(sh,co,ax,lambda c,co=co,ax=ax,k=k:c[0]*k>.2 and abs((c-co)@ax)<.5 and (c-co)@ax>-.15); cuffs.append((sh,ax,co,.055,.0085,'cs'+s,9))
    co=np.array([0,HEM,0.]); ax=np.array([0,-1.,0]); cut(je,co,ax,lambda c,k=k:c[1]<HEM+.1 and c[0]*k>0)
for s,k in ('.L',1),('.R',-1):
    pass
print('shirt',np.array([v.co for v in sh.data.vertices]).min(0),'hem')
c_s=[cuff(*c) for c in cuffs]
# trouser loops are two separate rings at the same height: split by side first
def side(ob,k):
    b=bmesh.new(); b.from_mesh(ob.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_center_median()[0]*k<0],context='FACES'); o=ob.copy(); o.data=ob.data.copy(); bpy.context.scene.collection.objects.link(o); b.to_mesh(o.data); b.free(); return o
c_j=[cuff(side(je,k),np.array([0,-1.,0]),np.array([0,HEM,0.]),.065,.010,'cj'+s,7) for s,k in(('.L',1),('.R',-1))]
for o in sh,je: mod(o,'SUBSURF',levels=1)

# the collar lies over the shoulder: it moves with the cloth beneath it and sits 5 mm clear
p=out(sh); hi_=np.where(p['P'][:,1]>1.30)[0]; n_=p['N']/np.maximum(np.linalg.norm(p['N'],axis=1,keepdims=True),1e-9); me=sh.data; adj={}
for e in me.edges: a_,b_=e.vertices; adj.setdefault(a_,set()).add(b_); adj.setdefault(b_,set()).add(a_)
def ring(v,k):
    q={v}
    for _ in range(k): q|={y for x in q for y in adj.get(x,())}
    return q
kt=cKDTree(p['P'][hi_]); mvd={}
for i in hi_:
    c_=[hi_[j] for j in kt.query_ball_point(p['P'][i],.032)]; near=None
    for j in c_:
        h_=(p['P'][i]-p['P'][j])@n_[j]
        if h_>.0005 and n_[i]@n_[j]>.35 and np.linalg.norm(p['P'][i]-p['P'][j]-h_*n_[j])<.018:
            if near is None: near=ring(int(p['vi'][i]),5)
            if int(p['vi'][j]) not in near: mvd.setdefault(int(p['vi'][i]),[]).append((j,h_))
mw={v:np.mean([p['W'][j] for j,_ in l],0) for v,l in mvd.items()};
for _ in range(3):
    add={v:np.mean([mw[u] for u in adj[v] if u in mw],0) for v in adj if v not in mw and sum(u in mw for u in adj[v])*2>=len(adj[v])}; mw.update(add); mvd.update({v:[] for v in add})
for _ in range(3): mw={v:.4*w_+.6*np.mean([mw[u] for u in adj[v] if u in mw] or [w_],0) for v,w_ in mw.items()}
on=np.zeros(len(me.vertices)); on[list(mvd)]=1
for _ in range(3): on=np.array([max(on[v],.5*on[v]+.5*np.mean([on[u] for u in adj.get(v,[v])])) for v in range(len(on))])
p['P']=p['P']+n_*(on[p['vi']]*.006)[:,None]
for q_,v in enumerate(p['vi']):
    if int(v) in mw: p['W'][q_]=mw[int(v)]
print('collar verts',len(mvd)); parts['shirt']=p; parts['jeans']=out(je); join=lambda A:dict(P=np.concatenate([a['P'] for a in A]),N=np.concatenate([a['N'] for a in A]),U=np.concatenate([a['U'] for a in A]),W=np.concatenate([a['W'] for a in A]),F=np.concatenate([a['F']+sum(len(b['P']) for b in A[:i]) for i,a in enumerate(A)])); parts['cuffS']=join(c_s); parts['cuffJ']=join(c_j)
# ---- body without the parts under the clothes
Pm=tom(V); Pc=tom(Vc); hid=np.zeros(len(V),bool)
for i in bodyv:
    p=Pm[i]; s='.L' if p[0]>0 else '.R'; ax=Wr[s]-El[s]; t=(p-El[s])@ax/(ax@ax); arm=W0[i,[KEEP.index(b+s) for b in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist','shoulder01')]].sum()>.5 or abs(p[0])>.3
    nk=abs(p[0])>.082 and p[1]<HEAD['neck01'][1]+.06 and not arm
    hid[i]=(arm and t<CUT-.10) or (not arm and HEM+.05<p[1]<(HEAD['neck01'][1]-.005 if p[2]<HEAD['neck01'][2]+.01 or abs(p[0])>.085 else HEAD['spine01'][1]+.01)) or (nk and p[1]>1)
BF=[f for f in fs if f[2]=='body' and not all(hid[x] for x in f[0])]; use=np.array(sorted({x for f in BF for x in f[0]})); rm={o:n for n,o in enumerate(use)}; F=[[rm[x] for x in f[0]] for f in BF]; UV=[[vt[t] for t in f[1]] for f in BF]
a=mk('body',Pm[use],F,UV,W0[use]); b=mk('bodyc',Pc[use],F,UV); mod(a,'SUBSURF',levels=1); mod(b,'SUBSURF',levels=1); parts['body']=out(a); q=np.array([v.co for v in b.data.vertices]); parts['body']['M']=q[parts['body']['vi']]-parts['body']['P']
def pick(ff,u,co): return [x for x in ff if (min(u[t][0] for t in x[1])>.86 and max(u[t][1] for t in x[1])<.13)==co]
for n,f in ('kornea','eyes/high-poly/high-poly'),('eyes','eyes/high-poly/high-poly'),('lash','eyelashes/eyelashes01/eyelashes01'):
    p,r,w=clothes(P+f+'.mhclo',V); pc,_,_=clothes(P+f+'.mhclo',Vc); _,u,ff=obj(P+f+'.obj'); wt=(W0[r]*np.abs(w)[...,None]).sum(1); wt/=wt.sum(1,keepdims=True)
    if n in('eyes','kornea'): ff=pick(ff,u,n=='kornea'); wt[:]=0; wt[p[:,0]>0,KEEP.index('eye.L')]=1; wt[p[:,0]<=0,KEEP.index('eye.R')]=1
    if n in('eyes','kornea'): p=ep
    o=mk(n,tom(p),[x[0] for x in ff],[[u[t] for t in x[1]] for x in ff],wt); parts[n]=out(o)
    if n=='lash': parts[n]['M']=tom(pc)[parts[n]['vi']]-parts[n]['P']
# ---- textures
ph=cv2.imread(PHOTO).astype(np.float32); k,c=J['k'],J['c']; X2=lambda P:np.c_[P[:,0]/k+muka.CX,(c-P[:,1])/k]
# the studio lamp stood on one side: even the slow shading out between the two halves of the face
L=cv2.GaussianBlur(ph.mean(2),(0,0),15); mx_=np.clip(2*muka.CX-np.arange(ph.shape[1]),0,ph.shape[1]-1).astype(np.float32); R_=cv2.remap(L,np.tile(mx_,(ph.shape[0],1)),np.tile(np.arange(ph.shape[0],dtype=np.float32)[:,None],(1,ph.shape[1])),1)
ph=ph*np.clip(((L*.45+R_*.55)/np.maximum(L,8)),.72,1.35)[...,None]**.75
G=2048; pos=np.zeros((G,G,3),np.float32); nor=np.zeros((G,G,3),np.float32); cov=np.zeros((G,G),bool)
tri=[]; 
for f in BF:
    if min(V[x,1] for x in f[0])<5.4 or max(abs(V[x,0]) for x in f[0])>1.05: continue
    for j in range(1,len(f[0])-1): tri.append(([f[0][0],f[0][j],f[0][j+1]],[f[1][0],f[1][j],f[1][j+1]]))
VN=np.zeros_like(V)
for f in fs:
    if f[2]=='body': n=np.cross(V[f[0][1]]-V[f[0][0]],V[f[0][2]]-V[f[0][0]]); VN[f[0]]+=n
VN/=np.maximum(np.linalg.norm(VN,axis=1,keepdims=True),1e-9)
for vi,ti in tri:
    t=vt[ti]*[G,-G]+[0,G]; x0,y0=np.floor(t.min(0)).astype(int)-1; x1,y1=np.ceil(t.max(0)).astype(int)+1; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,G-1),min(y1,G-1); xx,yy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); M=np.array([t[1]-t[0],t[2]-t[0]]).T; de=np.linalg.det(M)
    if abs(de)<1e-9: continue
    q=np.linalg.inv(M)@np.stack([xx.ravel()-t[0,0],yy.ravel()-t[0,1]]); l=np.stack([1-q[0]-q[1],q[0],q[1]],1); ok=(l>-.06).all(1); yi=(yy.ravel()-.5).astype(int)[ok]; xi=(xx.ravel()-.5).astype(int)[ok]; pos[yi,xi]=l[ok]@V[vi]; nor[yi,xi]=l[ok]@VN[vi]; cov[yi,xi]=1
yi,xi=np.where(cov); Q=X2(pos[yi,xi]); mp=np.zeros((G,G,2),np.float32); mp[yi,xi]=Q
# the closed lid shows this strip: fill it with the clean skin just under the brow instead of the lash line
ax_=np.abs(mp[...,0]-muka.CX); lu=np.interp(ax_,*muka.LU); ld=np.interp(ax_,*muka.LD); q_=(ax_>19)&(ax_<69)&(mp[...,1]>lu-5)&(mp[...,1]<lu*.45+ld*.55)&cov; mp[...,1]=np.where(q_,lu-6.5-.25*(mp[...,1]-lu+5),mp[...,1]).astype(np.float32)
big=cv2.resize(ph,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); face=cv2.remap(big,mp[...,0]*2+.5,mp[...,1]*2+.5,cv2.INTER_CUBIC)
# even out the studio light: keep detail, pull the slow shading toward its own mirror image
skin=cv2.imread(glob.glob(P+'skins/young_asian_male/*diffuse3.png')[0])[...,:3].astype(np.float32); tone=np.median(ph[335:380,690:780].reshape(-1,3),0)*.9; print('tone',tone)
nz=nor[...,2]/np.maximum(np.linalg.norm(nor,axis=2),1e-6); x_,y_=mp[...,0],mp[...,1]; S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
w=S(.30,.62,nz)*S(327,345,y_-22*S(45,80,abs(x_-muka.CX)))*(1-S(556,574,y_-10*S(30,70,abs(x_-muka.CX))))*(1-np.where(x_<muka.CX,S(52,70,abs(x_-muka.CX)),S(68,88,abs(x_-muka.CX))))*(1-S(58,70,abs(x_-muka.CX))*(1-S(388,404,y_)))*cov
m=cv2.erode((w>.5).astype(np.uint8),np.ones((9,9))).astype(np.float32); bl=lambda im,s:cv2.GaussianBlur(im*m[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(m,(0,0),s),1e-3)[...,None]
low=bl(face,70); flat=face*(np.maximum(tone*np.array([.96,.96,.96]),1)/np.maximum(low,20)).clip(.7,1.45)**.75
base=skin/np.median(skin[300:900,500:1100].reshape(-1,3),0); gam=np.array([1.15,1.05,1.0]); tone=tone*np.array([1.08,1.0,.95]); ph_=0; flat=flat*np.array([1.08,1.0,.95]); sk=np.clip(base,0.02,2)**gam*tone*.93; bw=cv2.GaussianBlur(w,(0,0),5); sk=sk*(1-bw[...,None])+flat*bw[...,None]
# ---- hairline: angle around the head -> how low the hair comes (picture rows)
hc=np.array([0,V[bodyv,1].max(),.35]); TH=[0,14,27,36,38.5,42,48,54,60,66,74,84,92,101,118,140,160,180]; HY=[321,323,329,340,347,357,368,380,397,422,442,447,430,411,420,478,508,516]
def hairy(P_):
    th=np.degrees(np.arctan2(np.abs(P_[...,0]),P_[...,2]-.42)); return (np.interp(th,TH,HY)-(c-P_[...,1])/k),th      # >0 = inside the hair, in picture px
hh,_=hairy(pos); hm=S(-5,16,hh+5*cv2.GaussianBlur(rs.randn(G,G).astype(np.float32),(0,0),2)*3)*cov; hm=cv2.GaussianBlur(hm.astype(np.float32),(0,0),2); sk=sk*(1-.86*hm[...,None])+np.array([22,22,24])*.86*hm[...,None]
TEX={'body':np.clip(sk,0,255).astype(np.uint8)}
d=cv2.imread(cd+'_diffuse.png')[...,:3].astype(np.float32); ao=cv2.imread(cd+'_ao.png')[...,:3].astype(np.float32).mean(2)/255; lum=d.max(2); sat=lum-d.min(2); st=np.clip((lum-45)/95,0,1); nz_=lambda s,g:cv2.GaussianBlur(rs.randn(G,G).astype(np.float32),(0,0),s)*g
blue=(d[...,0]>d[...,2]+8)|(d[...,1]>d[...,2]+14); top=np.zeros((G,G),np.float32); uv=parts['jeans']['U']; 
for t in parts['jeans']['F']: cv2.fillConvexPoly(top,np.round(uv[t]*[G,-G]+[0,G]).astype(np.int32),1)
top=cv2.dilate(top,np.ones((9,9)))
yy,xx=np.mgrid[0:G,0:G]; weave=1+.05*np.sin(xx*2.1)*np.sin(yy*2.1)+nz_(1,.18)+nz_(6,.35)*.5
mar=np.array([62,55,114.]); pk=np.array([116,112,164.]); btn=(sat<26)&(lum>150); cs=(mar*(1-st[...,None]*.72)+pk*st[...,None]*.72)*weave[...,None]; cs[btn]=[96,92,128]
jl=cv2.GaussianBlur(d,(0,0),1).mean(2); jd=jl/np.maximum(cv2.GaussianBlur(jl,(0,0),30),12); cj=np.array([50,52,54.])*(np.clip(jd,.55,1.35)[...,None])*(1+nz_(1,.2)+nz_(45,5))[...,None]
al=(.45+.55*ao)[...,None]; TEX['cloth']=np.clip((cs*(1-top[...,None])+cj*top[...,None])*al,0,255).astype(np.uint8)
q=512; yy,xx=np.mgrid[0:q,0:q]; ss=np.clip(1.6*np.cos(xx/q*2*np.pi*6)-.9,0,1)[...,None]; n1=(1+cv2.GaussianBlur(rs.randn(q,q).astype(np.float32),(0,0),1)*.18)[...,None]; TEX['cuffS']=np.clip((mar*(1-ss*.72)+pk*ss*.72)*n1*.95,0,255).astype(np.uint8); TEX['cuffJ']=np.clip(np.array([52,54,56.])*n1*np.ones((q,q,1)),0,255).astype(np.uint8)
ey=cv2.imread(P+'eyes/materials/brown_eye.png')[...,:3].astype(np.float32); ey=cv2.resize(ey,(1024,1024)); ye,xe=np.mgrid[0:1024,0:1024].astype(np.float32); mx,my=xe.copy(),ye.copy()
for cx,cy in((297,725),(722,305)): r=np.hypot(xe-cx,ye-cy); z=np.interp(r,[0,104,170,260],[1.15,1.15,1.03,1]); q=r<260; mx[q]=(cx+(xe-cx)*z)[q]; my[q]=(cy+(ye-cy)*z)[q]
ey=cv2.remap(ey,mx,my,cv2.INTER_LINEAR); ir=np.zeros((1024,1024),np.float32); [cv2.circle(ir,(x,y),106,1,-1) for x,y in((297,725),(722,305))]; ir=cv2.GaussianBlur(ir,(0,0),3)[...,None]; TEX['eyes']=np.clip(ey*(1-ir)*np.array([.90,.93,.97])+(ey.mean(2,keepdims=True)*np.array([.45,.62,.95])*.62)*ir,0,255).astype(np.uint8); TEX['lash']=cv2.imread(P+'eyelashes/eyelashes01/eyelashes01.png',-1)
NM=cv2.resize(cv2.imread(cd+'_normal.png')[...,:3],(2048,2048),interpolation=cv2.INTER_AREA)
# ---- hair: real strands on the scalp
hd=[f for f in BF if min(V[x,1] for x in f[0])>6.3]; T3=np.array([[f[0][0],f[0][j],f[0][j+1]] for f in hd for j in range(1,len(f[0])-1)]); ar=np.linalg.norm(np.cross(V[T3[:,1]]-V[T3[:,0]],V[T3[:,2]]-V[T3[:,0]]),axis=1); NS=22000
pk_=rs.choice(len(T3),NS*3,p=ar/ar.sum()); r1,r2=np.sqrt(rs.rand(NS*3)),rs.rand(NS*3); ba=np.stack([1-r1,r1*(1-r2),r1*r2],1); R0=(V[T3[pk_]]*ba[...,None]).sum(1); Rn=(VN[T3[pk_]]*ba[...,None]).sum(1); hh,th=hairy(R0); ok=(hh>rs.rand(NS*3)**1.6*26-3)&~((abs(R0[:,0])>.72)&(R0[:,1]<c-398*k)&(abs(th-92)<24)); R0,Rn,hh,th=[x[ok][:NS] for x in(R0,Rn,hh,th)]; n=len(R0); print('strands',n)
Rn/=np.linalg.norm(Rn,axis=1,keepdims=True); up=S(.25,.8,Rn[:,1]); crown=np.array([.12,V[bodyv,1].max(),-.25]); fl=R0-crown; fl[:,1]*=.25; fl/=np.linalg.norm(fl,axis=1,keepdims=True)+1e-6
front=S(.1,1.1,R0[:,2])*up; fl=fl*(1-.3*front)[:,None]+np.stack([-.55*front-.25*up,-.9*(1-up),.45*front],1); fl/=np.linalg.norm(fl,axis=1,keepdims=True)                     # the top is swept to the man's left and forward
ln=(.16+.13*up+.09*front)*(.72+.5*rs.rand(n))*(.45+.55*S(-2,40,hh)); cl=cKDTree(R0); cen=R0[rs.choice(n,1500)]; _,ci=cKDTree(cen).query(R0); cj_=rs.randn(1500,3)*.24; lift=(.17+.15*up)[:,None]
SEG=5; pts=[R0-Rn*.012]; dr=Rn*lift+fl*(1-lift*.6)+cj_[ci]+rs.randn(n,3)*.13
for s in range(SEG):
    f=(s+1)/SEG; dr=dr+fl*.20-np.array([0,.14,0])*(1-up)[:,None]+np.array([0,-.10,0])*f; u=dr/np.linalg.norm(dr,axis=1,keepdims=True); p=pts[-1]+u*(ln/SEG)[:,None]; tgt=pts[-1]+u*(ln/SEG)[:,None]; pts.append(p)
pts=np.stack(pts,1)                                                                          # n x 6 x 3
hv=np.array([x for x in bodyv if V[x,1]>6.3]); tr=cKDTree(V[hv])                             # keep the strands out of the skin
for s in range(1,SEG+1):
    dd,ii=tr.query(pts[:,s]); nn=VN[hv[ii]]; dep=((pts[:,s]-V[hv[ii]])*nn).sum(1); need=.018+.012*s*rs.rand(n); pts[:,s]+=nn*np.maximum(0,need-dep)[:,None]
tg=np.gradient(pts,axis=1); sd=np.cross(tg,Rn[:,None,:]); sd/=np.linalg.norm(sd,axis=2,keepdims=True)+1e-9; wd=np.array([1,1,.9,.72,.45,.06])*.0075; L_=pts-sd*wd[None,:,None]; R_=pts+sd*wd[None,:,None]; HP=np.stack([L_,R_],2).reshape(-1,3); nn=Rn[:,None,:]*.75+np.cross(sd,tg/ (np.linalg.norm(tg,axis=2,keepdims=True)+1e-9))*.5; nn=np.where((nn*Rn[:,None,:]).sum(2,keepdims=True)<0,-nn,nn); nn=nn+rs.randn(n,1,3)*.16; nn/=np.linalg.norm(nn,axis=2,keepdims=True); HN=np.repeat(nn[:,:,None,:],2,2).reshape(-1,3)
q=np.arange(n)[:,None]*12+np.arange(SEG)[None]*2; HF=np.stack([q,q+1,q+3,q,q+3,q+2],-1).reshape(-1,3); hw=np.zeros((len(HP),len(KEEP))); hw[:,KEEP.index('head')]=1; g=(.55+.9*rs.rand(n))[:,None,None]*np.array([.55,.7,.9,1,1.1,1.2])[None,:,None]; HC=np.repeat(g,2,2).reshape(-1)
parts['hair']=dict(P=tom(HP),N=HN,U=np.zeros((len(HP),2)),W=hw,F=HF,C=np.repeat(np.clip(HC,0,1.6)[:,None],3,1)*np.array([.0105,.0098,.0100]))
# ---- write the GLB
buf=bytearray(); g=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0,1])],nodes=[],meshes=[dict(primitives=[],weights=[0],extras=dict(targetNames=['pejam']))],skins=[dict(inverseBindMatrices=0,joints=[])],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)],buffers=[])
def bv(b,t=None):
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(b); x=dict(buffer=0,byteOffset=o,byteLength=len(b)); 
    if t: x['target']=t
    g['bufferViews'].append(x); return len(g['bufferViews'])-1
def acc(a,ct,ty,t=None,mm=0,norm=0):
    x=dict(bufferView=bv(a.tobytes(),t),componentType=ct,count=len(a),type=ty)
    if mm: x['min']=a.min(0).tolist(); x['max']=a.max(0).tolist()
    if norm: x['normalized']=True
    g['accessors'].append(x); return len(g['accessors'])-1
ibm=np.tile(np.eye(4,dtype=np.float32),(len(KEEP),1,1)); 
for i,b in enumerate(KEEP): ibm[i,3,:3]=-HEAD[b]
acc(ibm.reshape(-1,16),5126,'MAT4')
g['nodes'].append(dict(name='orang',mesh=0,skin=0)); 
for b in KEEP: p=par(b); g['nodes'].append(dict(name=b.replace('.','_'),translation=(HEAD[b]-(HEAD[p] if p else 0)).tolist()))
for i,b in enumerate(KEEP):
    ch=[j+1 for j,x in enumerate(KEEP) if par(x)==b]
    if ch: g['nodes'][i+1]['children']=ch
g['skins'][0]['joints']=[i+1 for i in range(len(KEEP))]
def tex(img,png=0,qv=92): g['images'].append(dict(bufferView=bv(cv2.imencode('.png' if png else '.jpg',img,[] if png else [1,qv])[1].tobytes()),mimeType='image/png' if png else 'image/jpeg')); g['textures'].append(dict(source=len(g['images'])-1,sampler=0)); return len(g['textures'])-1
tb,tc,tn,ts,tj,te,tl=tex(TEX['body']),tex(TEX['cloth']),tex(NM),tex(TEX['cuffS']),tex(TEX['cuffJ']),tex(TEX['eyes']),tex(TEX['lash'],1)
def mat(n,t=None,r=.8,nm=None,**kw): m=dict(name=n,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=r),**kw); 
mats=dict(body=(tb,.64),shirt=(tc,.92),jeans=(tc,.94),cuffS=(ts,.92),cuffJ=(tj,.94),eyes=(te,.12),lash=(tl,.9),hair=(None,.78),kornea=(None,.04))
for n,p in parts.items():
    t,r=mats[n]; m=dict(name=n,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=r),doubleSided=n not in('body','eyes'))
    if t is not None: m['pbrMetallicRoughness']['baseColorTexture']=dict(index=t)
    if n in('shirt','jeans'): m['normalTexture']=dict(index=tn,scale=1.15)
    if n=='kornea': m['alphaMode']='BLEND'; m['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,.04]
    if n=='lash': m['alphaMode']='BLEND'
    g['materials'].append(m); w=p['W'].copy(); ji=np.argsort(-w,1)[:,:4]; jw=np.take_along_axis(w,ji,1); jw/=jw.sum(1,keepdims=True); N=p['N']/np.maximum(np.linalg.norm(p['N'],axis=1,keepdims=True),1e-9); u=p['U'].copy(); u[:,1]=1-u[:,1]
    at=dict(POSITION=acc(p['P'].astype(np.float32),5126,'VEC3',34962,1),NORMAL=acc(N.astype(np.float32),5126,'VEC3',34962),TEXCOORD_0=acc(u.astype(np.float32),5126,'VEC2',34962),JOINTS_0=acc(ji.astype(np.uint8),5121,'VEC4',34962),WEIGHTS_0=acc(jw.astype(np.float32),5126,'VEC4',34962))
    if 'C' in p: at['COLOR_0']=acc(p['C'].astype(np.float32),5126,'VEC3',34962)
    M=p.get('M',np.zeros_like(p['P'])); pr=dict(attributes=at,indices=acc(p['F'].astype(np.uint32).ravel(),5125,'SCALAR',34963),material=len(g['materials'])-1,targets=[dict(POSITION=acc(M.astype(np.float32),5126,'VEC3',None,1))]); g['meshes'][0]['primitives'].append(pr); print(n,len(p['P']),len(p['F']))
while len(buf)%4: buf.append(0)
g['buffers']=[dict(byteLength=len(buf))]; js=json.dumps(g).encode(); js+=b' '*(-len(js)%4); open(OUT,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf); print('GLB',round(os.path.getsize(OUT)/1e6,1),'MB'); cv2.imwrite(os.path.splitext(OUT)[0]+'_kulit.jpg',TEX['body'])
