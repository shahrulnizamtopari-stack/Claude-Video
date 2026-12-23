"""Pak Mat, first 7 s: chops a durian, the knife slips, shock, camera dives into the cut. Every frame is a function of t.
python anim.py look 0.5,1.55,... | python anim.py render k n (every n-th frame from k)"""
import sys; sys.path.insert(0,'.'); from stall import *
FPS=24; DUR=7.0; HIT=(1.55,2.50); SLIP=(4.02,4.33); CUT=4.40; V=Vector
cl=lambda x:max(0.,min(1.,x)); ss=lambda x:cl(x)**2*(3-2*cl(x)); ein=lambda x:cl(x)**2.4; eout=lambda x:1-(1-cl(x))**3
def back(x): x=cl(x); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def mix(a,b,u):
    if isinstance(a,dict): return {k:mix(a.get(k,0),b.get(k,0),u) for k in {**a,**b}}
    if isinstance(a,(tuple,list)): return tuple(mix(x,y,u) for x,y in zip(a,b))
    return a+(b-a)*u
SM=dict(mouthSmileLeft=.75,mouthSmileRight=.62,cheekSquintLeft=.5,cheekSquintRight=.4,browOuterUpLeft=.5,browInnerUp=.12,mouthDimpleLeft=.4,eyeWideLeft=.3,eyeWideRight=.3)
FO=dict(mouthSmileLeft=.35,mouthSmileRight=.28,mouthPressLeft=.4,mouthPressRight=.4,browDownLeft=.35,browDownRight=.35,eyeWideLeft=.15,eyeWideRight=.15)
SH=dict(browInnerUp=.85,browOuterUpLeft=.35,browOuterUpRight=.35,eyeWideLeft=.65,eyeWideRight=.65,mouthStretchLeft=.4,mouthStretchRight=.4,mouthLowerDownLeft=.4,mouthLowerDownRight=.4,noseSneerLeft=.15,noseSneerRight=.15)
LH=dict(L=(.205,-.355,1.160),Ld=(-.80,-.56,-.16),Ln=(-.10,0,-1),Lc=((14,26,18),(18,28,18),(20,28,20),(24,30,20)),Lt=(10,12,10),Lp=(.62,.05,.95))
def pose(R,Rd,Rb,sp,hp,hy,hr,eye,face,jaw=0,cr=6,cll=0,**k): return dict(R=R,Rd=Rd,Rb=Rb,sp=sp,hp=hp,hy=hy,hr=hr,eye=eye,face=face,jaw=jaw,cr=cr,cll=cll,**{**LH,**k})
DU=(.03,-.46,1.10); CAMV=(-.05,-1.8,1.33)
GR=pose((-.315,-.245,1.370),(.30,-.90,.34),(.08,.30,.94),6,2,4,-5,CAMV,SM)
WU=pose((-.290,-.170,1.470),(.20,-.72,.62),(.10,.58,.80),3,12,5,-2,DU,FO,cr=12)
HI=pose((-.128,-.362,1.232),(.10,-.35,-.93),(.90,-.38,.02),13,17,7,0,DU,FO,cr=2)
SL=pose((-.020,-.372,1.172),(.16,-.30,-.94),(.86,-.36,-.28),17,17,9,2,(.12,-.42,1.10),{**FO,'browInnerUp':.4,'eyeWideLeft':.5,'eyeWideRight':.5},cr=0)
WO=(.27,-.27,1.18)
SK=pose((-.285,-.300,1.120),(.35,-.88,.15),(-.10,.20,.95),1,9,13,6,WO,SH,jaw=8,cr=6,cll=-8,L=(.150,-.330,1.265),Ld=(-.45,-.16,.88),Ln=(-.50,.85,-.05),Lc=((20,26,18),(18,26,16),(22,28,18),(28,32,22)),Lt=(8,10,10),Lp=(.62,-.22,.80))
FL=mix(SK,HI,.25); FL={**FL,'sp':-3,'hp':2,'face':{**SH,'eyeSquintLeft':.5,'eyeSquintRight':.5},'jaw':5}
S2={**SK,'sp':5,'hp':14,'hy':15,'hr':9,'jaw':4,'cr':9,'R':(-.300,-.270,1.090),'face':{**SH,'browInnerUp':1.,'eyeWideLeft':.8,'eyeWideRight':.8}}
S3={**SK,'sp':-3,'hp':6,'hy':12,'hr':3,'jaw':10,'cr':12,'R':(-.275,-.300,1.140)}
KEYS=[(0,GR,ss),(.95,GR,ss),(1.36,WU,ss),(1.55,HI,ein),(1.78,HI,ss),(2.28,WU,ss),(2.50,HI,ein),(2.66,HI,ss),(3.10,GR,ss),(3.40,GR,ss),(3.80,WU,ss),(SLIP[0],HI,ein),(SLIP[1],SL,eout),(CUT-.001,SL,ss),(CUT,FL,ss),(4.78,SK,back),(5.22,S2,ss),(5.36,S2,ss),(5.74,S3,back),(DUR+1,SK,ss)]
def at(t):
    for (a,p,_),(c,q,e) in zip(KEYS,KEYS[1:]):
        if t<c: return mix(p,q,e((t-a)/(c-a)))
    return KEYS[-1][1]
n1=lambda t,s:math.sin(t*1.7+s*3.1)*.6+math.sin(t*2.9+s*5.3)*.4
hitk=lambda t,f=34,d=11:sum(math.exp(-(t-h)*d)*math.sin((t-h)*f) for h in (*HIT,SLIP[0]) if t>=h)
def blink(t): return max([0]+[max(0,1-abs(t-b)/.085) for b in (.62,2.95,3.02,5.62)])
def apply(b,P,t):
    p=at(t); K=b.data.shape_keys.key_blocks; key_reset(b); P.reset()
    for n,v in p['face'].items(): K[n].value=cl(v)
    bl=blink(t); K['eyeBlinkLeft'].value=max(bl,K['eyeBlinkLeft'].value); K['eyeBlinkRight'].value=max(bl,K['eyeBlinkRight'].value)
    late=t>CUT; br=math.sin(t*(5.2 if late else 2.2)); tr=.0016*math.sin(t*61)*cl((t-4.7)*3) if late else 0
    P.ax('spine02',(1,0,0),p['sp']*.55+.5*br); P.ax('spine01',(1,0,0),p['sp']*.45+.5*br+1.2*hitk(t)); P.ax('neck02',(1,0,0),p['hp']*.4-.4*br); P.ax('head',(1,0,0),p['hp']*.6+.8*n1(t,1)+1.5*hitk(t)); P.ax('head',(0,0,1),p['hy']+1.2*n1(t,2)); P.ax('head',(0,1,0),p['hr']+.8*n1(t,3))
    if p['jaw']: P.ax('jaw',(1,0,0),p['jaw']*(1+.10*br))
    P.ax('clavicle.R',(0,1,0),p['cr']); P.ax('clavicle.L',(0,1,0),p['cll'])
    d=V(p['Rd']).normalized(); B=V(p['Rb']); B=(B-d*B.dot(d)).normalized(); P.arm('R',V(p['R'])+V((0,0,.004*br)),(-.62,.12,.95),d,B.cross(d),GRIP,(0,0,0)); thumb(P)
    P.arm('L',V(p['L'])+V((tr,0,.003*br+tr)),p['Lp'],p['Ld'],p['Ln'],p['Lc'],p['Lt'],5); look(P,V(p['eye'])); return p
def shards():
    rg=random.Random(8); m=mat('shard',(.24,.26,.05),.6); S=[]
    for i in range(48):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=5,radius1=rg.uniform(.004,.0095),radius2=.0004,depth=rg.uniform(.014,.032)); q=bpy.data.meshes.new('sh'); bm.to_mesh(q); bm.free(); o=obj('shard',q,m); a=rg.uniform(0,6.28); S.append((o,(*HIT,SLIP[0])[i%3],V((math.cos(a)*rg.uniform(.2,.9),-abs(math.sin(a))*rg.uniform(.2,.9),rg.uniform(.7,1.9))),V([rg.uniform(-14,14) for _ in range(3)])))
    return S
class Scene:
    def __init__(s):
        s.b,s.rig,s.G,s.P,s.main,s.k=setup(); s.S=shards(); s.r0=s.main.rotation_euler.copy(); s.l0=s.main.location.copy()
        apply(s.b,s.P,6.2); P=s.P; E=P.H('lowerarm01.L'); W=P.H('wrist.L'); c=E.lerp(W,.5); ax=(W-E).normalized(); f=V((.10,-1.4,1.34))-c; f=(f-ax*f.dot(ax)).normalized(); s.fd=P.P['lowerarm02.L'].matrix.to_3x3().inverted()@f; s.wc=c+f*.036; s.wf=f; s.wu=ax; print('wound',s.wc,f,ax)
    def cam(s,t):
        sh=V((n1(t,4)*.004,0,n1(t,5)*.004+.007*hitk(t,40,9)))
        if t<3.40: u=ss(t/3.4); a=V((-.05,-1.92,1.27)).lerp(V((-.02,-1.62,1.29)),u); l=V((-.03,0,1.265)).lerp(V((-.01,0,1.262)),u); camera(a+sh,l+sh*.5,50,2.6,(0,-.18,1.48) if t<1.2 or t>2.8 else (0,-.24,1.4)); return
        if t<CUT: u=(t-3.4)/(CUT-3.4); camera(V((-.10,-1.42,1.42)).lerp(V((-.04,-1.27,1.36)),ss(u))+sh*1.6,V((.035,-.36,1.15)).lerp(V((.05,-.38,1.10)),ss(u))+sh,46,4,(.03,-.42,1.17)); return
        u=eout((t-CUT)/.5); a=V((.06,-1.60,1.37)).lerp(V((.08,-1.36,1.39)),u)+V((0,.06*ss((t-4.8)/1.2),0)); l=V((.055,0,1.315)); f=V((.03,-.18,1.45)); q=5.92
        if t>q:
            u=cl((t-q)/(6.92-q)); e=u*u*(3-2*u); a1=s.wc+s.wf*.030; a=a.lerp(a1,1-(1-e)**1.6); l=l.lerp(s.wc,ss(u*2.1)); f=f.lerp(s.wc,ss(u*2.0)); camera(a+sh*(1-e),l,50+12*e,3.2+14*e,f); return
        camera(a+sh*1.5,l+sh,50,2.8,f)
    def set(s,t):
        apply(s.b,s.P,t); co=deformed(s.b); s.G.build(co); place_knife(s.k,s.P)
        if t>=CUT: set_wound(s.b,co,s.P,s.fd)
        else:
            o=bpy.data.objects.get('slit')
            if o: bpy.data.objects.remove(o)
        h=hitk(t,46,13); sl=ss((t-SLIP[0])/.35); s.main.rotation_euler=(s.r0.x+.05*h,s.r0.y+.03*h+.35*sl,s.r0.z); s.main.location=s.l0+V((-.03*sl,0,-.004*abs(h)))
        for o,t0,v,w in s.S:
            d=t-t0; o.hide_render=not 0<d<.8
            if d>0: o.location=V((.035,-.45,1.165))+v*d+V((0,0,-4.9*d*d)); o.rotation_euler=w*d
        s.cam(t)
FAST=((1.36,1.62),(2.30,2.57),(3.82,4.40),(4.40,4.62),(6.1,6.9))
def shot(S,t,name,w,h,spp,sub=1):
    from PIL import Image
    n=sub if any(a<=t<=c for a,c in FAST) else 1; acc=0
    for j in range(n):
        tt=t+(j/n)*.5/FPS; S.set(tt if not (t<CUT<=tt) else t); cycles(w,h,max(2,spp//n) if n>1 else spp); bpy.context.scene.cycles.seed=int(t*1000)+j; bpy.context.scene.render.filepath=name+f'.{j}.png'; bpy.ops.render.render(write_still=True); acc=acc+np.asarray(Image.open(name+f'.{j}.png').convert('RGB')).astype('f')**2.2; os.remove(name+f'.{j}.png')
    Image.fromarray(np.uint8(np.clip((acc/n)**(1/2.2)+.5,0,255))).save(name+'.png')
def gap(S,t):
    S.set(t); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); Mi=S.main.matrix_world.inverted(); T=BVHTree.FromPolygons([v.co for v in S.main.data.vertices],[p.vertices for p in S.main.data.polygons]); K=S.k.matrix_world
    pts=[K@V((.046,0,z)) for z in (.09,.12,.15,.18,.21,.24)]; out=[]
    for q in pts:
        h=T.ray_cast(Mi@(q+V((0,0,.3))),Mi.to_3x3()@V((0,0,-1))); out.append(None if not h[0] else round(q.z-(S.main.matrix_world@h[0]).z,3))
    print('gap',t,[tuple(round(x,3) for x in q) for q in pts][2],out,'wrist',[round(x,3) for x in S.P.H('wrist.R')],flush=True)
if __name__=='__main__':
    bpy.context.preferences.system.use_online_access if 0 else None; S=Scene(); sc=bpy.context.scene; sc.render.threads_mode='FIXED'; sc.render.threads=1
    if sys.argv[1]=='gap': [gap(S,t) for t in map(float,sys.argv[2].split(','))]
    elif sys.argv[1]=='look':
        os.makedirs('look',exist_ok=True)
        for t in map(float,sys.argv[2].split(',')): t0=time.time(); shot(S,t,os.path.abspath(f'look/{t:05.2f}'),*((540,960,16) if len(sys.argv)>3 else (270,480,10))); print('render',t,round(time.time()-t0,1),flush=True)
    else:
        k,n=int(sys.argv[2]),int(sys.argv[3]); os.makedirs('fr',exist_ok=True)
        for i in range(k,int(DUR*FPS),n):
            f=os.path.abspath(f'fr/{i:04d}')
            if os.path.exists(f+'.png'): continue
            t0=time.time(); shot(S,i/FPS,f,540,960,18,3); print('render',i,round(time.time()-t0,1),flush=True)
