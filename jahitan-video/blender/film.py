"""Pak Mat scenes of the full film, timed to the voiceover (24 fps, film time t).
Opening 0-7.8 s, ending 32.625-37.125 s: healed, gloves on, the durian finally splits.
python film.py look 33.9,36.2 [w h spp] | python film.py render k n [w h spp]"""
import sys; sys.path.insert(0,'.'); import lite, anim; from lite import *
A0,A1=0,188; B0,B1=783,891
amap=lambda t:float(np.interp(t,[0,2.7,3.8,4.80,6.25,7.80],[0,2.7,3.4,4.40,5.92,6.97]))
TB=B0/FPS; CH=1.28  # chop, seconds into the ending (on "belah")
RL=dict(browInnerUp=.1,browOuterUpLeft=.3,browOuterUpRight=.3,mouthSmileLeft=.8,mouthSmileRight=.8,cheekSquintLeft=.45,cheekSquintRight=.45,eyeWideLeft=.25,eyeWideRight=.25,mouthDimpleLeft=.3,mouthDimpleRight=.3)
UP=dict(L=(.195,-.340,1.335),Ld=(-.10,-.12,1.),Ln=(-.25,-1.,-.10),Lc=((10,14,10),(8,12,8),(10,14,10),(14,18,12)),Lt=(4,6,6),Lp=(.66,-.10,.86))
HB={**HI,'L':(.255,-.335,1.150)}
E_KEYS=[(0,{**GR,'eye':DU,'hp':9,'L':HB['L']},ss),(.62,{**GR,'eye':DU,'hp':9,'L':HB['L']},ss),(1.02,{**WU,'L':HB['L']},ss),(CH,HB,ein),(1.55,{**HB,'face':RL},ss),(2.10,{**GR,'face':RL,'eye':DU,'hp':10,'L':HB['L']},ss),(2.45,{**GR,'face':RL,'L':HB['L']},ss),(3.05,{**GR,'face':RL,'hy':6,'hr':5,**UP},back),(9,{**GR,'face':RL,'hy':6,'hr':5,**UP},ss)]
def gloves(b,rig,rest):
    me=b.data.copy(); o=bpy.data.objects.new('gloves',me); bpy.context.scene.collection.objects.link(o)
    for g in b.vertex_groups: o.vertex_groups.new(name=g.name)
    o.shape_key_clear(); me.vertices.foreach_set('co',rest.ravel()); body=b.vertex_groups['body'].index; bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.verify(); B=rig.data.bones
    fr={s:(B['wrist.'+S].head_local.copy(),(B['wrist.'+S].head_local-B['lowerarm02.'+S].head_local).normalized()) for s,S in((1,'L'),(-1,'R'))}
    def F(c): w,a=fr[1 if c.x>0 else -1]; return (c-w).dot(a)+.050
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if body not in v[dl] or abs(v.co.x)<.30 or v.co.z<.8 or F(v.co)<-.02],context='VERTS'); val={v:F(v.co) for v in bm.verts}
    for e in [e for e in bm.edges if val[e.verts[0]]*val[e.verts[1]]<0]:
        a,c=e.verts; u=val[a]/(val[a]-val[c]); _,nv=bmesh.utils.edge_split(e,a,u); val[nv]=0.
    for f in list(bm.faces):
        z=[v for v in f.verts if val.get(v)==0.]
        if len(z)==2 and any(val[v]>0 for v in f.verts) and any(val[v]<0 for v in f.verts):
            try: bmesh.utils.face_split(f,z[0],z[1])
            except Exception: pass
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(val[v] for v in f.verts)<0],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for _ in range(2): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.25,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*.0034
    for f in bm.faces: f.smooth=True; f.material_index=1 if F(f.calc_center_median())<.030 else 0
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(plain('glove',(.50,.50,.47),.85,Sheen_Weight=.3)); me.materials.append(plain('cuff',(.80,.36,.05),.8))
    at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array([v.co for v in me.vertices],'f').ravel())
    for m in me.materials: # knit
        N=m.node_tree.nodes; L=m.node_tree.links; a=N.new('ShaderNodeAttribute'); a.attribute_name='rest'; w=N.new('ShaderNodeTexWave'); w.bands_direction='X' if m.name.startswith('glove') else 'DIAGONAL'; w.inputs['Scale'].default_value=150; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.0009; L.new(a.outputs['Vector'],w.inputs['Vector']); L.new(w.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal'])
    m=o.modifiers.new('arm','ARMATURE'); m.object=rig; q=o.modifiers.new('sub','SUBSURF'); q.levels=0; q.render_levels=1; so=o.modifiers.new('sol','SOLIDIFY'); so.thickness=.002; so.offset=1; return o
def halves(main):
    """the durian cut lengthwise: thick pale husk, two chambers of yellow flesh"""
    husk=plain('husk',(.80,.66,.38),.6); pith=plain('pith',(.62,.40,.15),.6); flesh=plain('flesh',(.95,.52,.055),.30,Coat_Weight=.35); out=[]
    for sg in(1,-1):
        bm=bmesh.new(); bm.from_mesh(main.data); g=bm.verts[:]+bm.edges[:]+bm.faces[:]; bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,0),plane_no=(0,sg,0),clear_inner=True); q=bpy.data.meshes.new('half'); bm.to_mesh(q); bm.free(); q.materials.clear(); q.materials.append(main.data.materials[0]); o=obj('half',q)
        def ell(x,z,a,c,d,mt,y=0,lump=0):
            bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=36,v_segments=20,radius=1)
            for v in bm.verts:
                p=v.co; k=1+lump*(.5*math.sin(p.x*5+x*90)*math.cos(p.z*4)+.3*math.sin(p.z*9+p.x*3)); v.co=V((p.x*a*k+x,p.y*d*k+y,p.z*c*k+z))
            q=bpy.data.meshes.new('e'); bm.to_mesh(q); bm.free(); e=obj('e',q,mt,True); e.parent=o; return e
        ell(0,0,.098,.113,.004,husk); 
        for sx in(-1,1):
            ell(sx*.043,0,.036,.086,.0075,pith)
            for z,h in((-.046,.038),(.002,.040),(.050,.035)): ell(sx*.043,z,.027,h,.021,flesh,-sg*.006,.10)
        o.hide_render=True; out.append((o,sg))
    return out
class Ending(Scene):
    def __init__(s):
        super().__init__(); s.gl=gloves(s.b,s.rig,rest_coords(s.b)); s.h=halves(s.main); s.near=[o for o in bpy.data.objects if o.name.startswith('dur') and o!=s.main and .2<o.location.x<.5]; s.off=dict(HIT=anim.HIT)
        apply_e(s.b,s.P,3.6); P=s.P; E=P.H('lowerarm01.L'); W=P.H('wrist.L'); c=E.lerp(W,.5); ax=(W-E).normalized(); f=V((-.05,-1.6,1.29))-c; f=(f-ax*f.dot(ax)).normalized(); s.fd=P.P['lowerarm02.L'].matrix.to_3x3().inverted()@f
    def set(s,t):
        u=t-TB; apply_e(s.b,s.P,u); co=deformed(s.b); s.G.build(co); place_knife(s.k,s.P); set_wound(s.b,co,s.P,s.fd,t=.44,L=.050,wd=.0034)
        m=bpy.data.materials['slit']
        for n in m.node_tree.nodes:
            if n.type=='VALTORGB':
                for e in n.color_ramp.elements: e.color=(.60,.30,.23,1)
            if n.type=='MIX': n.inputs[6].default_value=(.42,.19,.13,1)
        for c in s.near:
            c.hide_render=True
            for d in c.children: d.hide_render=True
        o=eout((u-CH-.02)/.55); done=u>=CH+.02; s.main.hide_render=done
        for c in s.main.children_recursive: c.hide_render=done
        for h,sg in s.h:
            h.hide_render=not done
            for c in h.children: c.hide_render=not done
            side=1 if sg>0 else -1; lift=.03*math.sin(math.pi*cl((u-CH)/.45))
            # cut faces start pressed together, then fall open towards the camera
            n=V((-side,0,0)).lerp(V((-side*.34,-.80,.50)),o).normalized(); z=V((0,.0,1)).lerp(V((side*.30,.42,.86)),o); z=(z-n*z.dot(n)).normalized(); y=n*(-sg); x=y.cross(z)
            h.matrix_world=Matrix.Translation(V((.035+side*.118*o,-.46+.02*o,TZ+.118-.010*o+lift)))@Matrix((x,y,z)).transposed().to_4x4()
        for q,t0,v,w in s.S:
            d=u-CH; q.hide_render=not 0<d<.8
            if d>0: q.location=V((.035,-.45,1.165))+v*d+V((0,0,-4.9*d*d)); q.rotation_euler=w*d
        h=math.exp(-max(0,u-CH)*10)*math.sin((u-CH)*42)*.007 if u>CH else 0; sh=V((n1(u,4)*.004,0,n1(u,5)*.004+h)); z=ss((u-2.2)/2.0); a=V((-.03,-1.74,1.31)).lerp(V((.03,-1.72,1.34)),z); l=V((-.01,0,1.235)).lerp(V((.035,0,1.262)),z); camera(a+sh,l+sh*.5,50,2.8,(0,-.18,1.48) if u>2.2 else (0,-.30,1.25))
def apply_e(b,P,u):
    k=anim.KEYS; anim.KEYS=E_KEYS; h,anim.HIT,sl,anim.SLIP,c,anim.CUT=anim.HIT,(CH,99),anim.SLIP,(99,99.1),anim.CUT,99
    bk=anim.blink; anim.blink=lambda t:max(max(0,1-abs(t-x)/.085) for x in(.35,2.3,3.9))
    try: return anim.apply(b,P,u)
    finally: anim.KEYS,anim.HIT,anim.SLIP,anim.CUT,anim.blink=k,h,sl,c,bk
class Opening(Scene):
    def set(s,t): super().set(amap(t))
def shot2(S,t,name,w,h,spp,fast):
    from PIL import Image
    n=8 if fast else 1; acc=0
    for j in range(n):
        S.set(t+(j/n)*.5/FPS); anim.cycles(w,h,1 if n>1 else spp); bpy.context.scene.cycles.seed=int(t*1000)+j; f=f'{name}.{j}.png'; bpy.context.scene.render.filepath=f; bpy.ops.render.render(write_still=True); acc=acc+np.asarray(Image.open(f).convert('RGB')).astype('f')**2.2; os.remove(f)
    Image.fromarray(np.uint8(np.clip((acc/n)**(1/2.2)*255/255+.5,0,255))).save(name+'.png')
def fast(t):
    if t<8: a=amap(t); return any(x<=a<=y for x,y in((1.41,1.56),(2.36,2.51),(3.88,4.10),(5.98,6.45))) and not amap(t+.5/FPS)>=CUT>a
    return TB+1.09<=t<=TB+CH or TB+2.52<=t<=TB+2.75
if __name__=='__main__':
    a=sys.argv; res=tuple(map(int,a[-3:])) if len(a)>=6 else (270,480,5)
    def scn(S={}):
        return S
    def get(t,S={}):
        key='A' if t<8 else 'B'
        if key not in S: S.clear(); S[key]=(Opening if key=='A' else Ending)(); sc=bpy.context.scene; sc.render.threads_mode='FIXED'; sc.render.threads=1
        return S[key]
    if a[1]=='look':
        os.makedirs('lk2',exist_ok=True)
        for t in map(float,a[2].split(',')): t0=time.time(); S=get(t); shot2(S,t,os.path.abspath(f'lk2/{t:05.2f}'),*res,False); print('render',t,round(time.time()-t0,1),flush=True)
    else:
        k,n=int(a[2]),int(a[3]); os.makedirs('ff',exist_ok=True)
        for i in ([*range(A0,A1)]+[*range(B0,B1)])[k::n]:
            f=os.path.abspath(f'ff/{i:04d}')
            if os.path.exists(f+'.png'): continue
            t0=time.time(); shot2(get(i/FPS),i/FPS,f,*res,fast(i/FPS)); print('render',i,round(time.time()-t0,1),flush=True)
