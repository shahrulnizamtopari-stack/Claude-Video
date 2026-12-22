import sys,time; sys.path.insert(0,'.'); from mat import *
from mathutils.bvhtree import BVHTree
def skin(b,tint=(.78,.67,.55)):
    g=[n for n in b.material_slots[0].material.node_tree.nodes if n.type=='GROUP'][0].node_tree; N=g.nodes; L=g.links; p=[n for n in N if n.type=='BSDF_PRINCIPLED'][0]; src=p.inputs['Base Color'].links[0].from_socket
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type='MULTIPLY'; m.inputs['Factor'].default_value=1; L.new(src,m.inputs[6]); m.inputs[7].default_value=(*tint,1); at=N.new('ShaderNodeAttribute'); at.attribute_name='scalp'; m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[7].default_value=(.13,.10,.09,1); L.new(at.outputs['Fac'],m2.inputs[0]); L.new(m.outputs[2],m2.inputs[6]); L.new(m2.outputs[2],p.inputs['Base Color'])
    tc=N.new('ShaderNodeTexCoord'); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1100; n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=160; n.inputs['Detail'].default_value=6; a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.8; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.26; bu.inputs['Distance'].default_value=.0004
    L.new(tc.outputs['Object'],v.inputs['Vector']); L.new(tc.outputs['Object'],n.inputs['Vector']); L.new(v.outputs[0],a.inputs[0]); L.new(n.outputs[0],a.inputs[2]); L.new(a.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],p.inputs['Normal'])
    rr=N.new('ShaderNodeMapRange'); rr.inputs[1].default_value=.35; rr.inputs[2].default_value=.7; rr.inputs[3].default_value=.40; rr.inputs[4].default_value=.60; L.new(n.outputs[0],rr.inputs[0]); L.new(rr.outputs[0],p.inputs['Roughness'])
class Rig:
    def __init__(s,rig): s.r=rig; s.P=rig.pose.bones; [setattr(p,'rotation_mode','QUATERNION') for p in s.P]
    def reset(s):
        for p in s.P: p.matrix_basis=Matrix()
        s.up()
    def up(s): bpy.context.view_layer.update()
    def H(s,n): return s.P[n].head.copy()
    def rot(s,n,q):
        p=s.P[n]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@p.matrix; s.up()
    def aim(s,n,tip,to): a=s.H(tip)-s.H(n); s.rot(n,a.rotation_difference(Vector(to)-s.H(n)))
    def ax(s,n,axis,deg): s.rot(n,Quaternion(Vector(axis),math.radians(deg)))
    def basis(s,S):
        w=s.H('wrist.'+S); d=((s.H('finger3-1.'+S)-w)).normalized(); lat=(s.H('finger2-1.'+S)-s.H('finger5-1.'+S)); n=d.cross(lat).normalized()
        if (s.P['finger1-3.'+S].tail-w).dot(n)<0: n=-n
        return d,n,n.cross(d).normalized() if S=='L' else d.cross(n).normalized()
    def arm(s,S,wr,pole,d,n,curl,thumb,spread=0):
        wr=Vector(wr); a='upperarm01.'+S; e='lowerarm01.'+S; w='wrist.'+S; A=s.H(a); l1=(s.H(e)-A).length; l2=(s.H(w)-s.H(e)).length; v=wr-A; D=min(v.length,(l1+l2)*.995); u=v.normalized(); x=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-x*x)); po=Vector(pole)-A; po=(po-u*po.dot(u)).normalized()
        s.aim(a,e,A+u*x+po*h); s.aim(e,w,A+u*D)
        d=Vector(d).normalized(); n=Vector(n); n=(n-d*n.dot(d)).normalized()
        def R(): d0,n0,_=s.basis(S); F=lambda d,n:Matrix((d,n,d.cross(n))).transposed(); return (F(d,n)@F(d0,n0).transposed()).to_quaternion()
        ax=(s.H(w)-s.H(e)).normalized(); q=R(); tw=2*math.atan2(Vector((q.x,q.y,q.z)).dot(ax),q.w); tw=(tw+math.pi)%(2*math.pi)-math.pi
        s.rot('lowerarm01.'+S,Quaternion(ax,tw*.30)); s.rot('lowerarm02.'+S,Quaternion(ax,tw*.45)); s.rot(w,R())
        d,n,_=s.basis(S); lat=d.cross(n) 
        for f in range(2,6):
            c=curl[f-2] if isinstance(curl[0],(list,tuple)) else curl
            if spread: s.rot(f'finger{f}-1.{S}',Quaternion(n,math.radians(spread*(3.4-f)*(1 if d.cross(s.H('finger2-1.'+S)-s.H('finger5-1.'+S)).dot(n)>0 else -1))))
            for j in range(3): s.rot(f'finger{f}-{j+1}.{S}',Quaternion(lat,math.radians(c[j])))
        for j,g in enumerate(thumb): s.rot(f'finger1-{j+1}.{S}',Quaternion(lat.lerp(-d,.0).normalized(),math.radians(g)))
        return d,n
def mat(name,col,rough,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
    return m
def noisy(m,scale,c0,c1,bump=.3,dist=.002,stretch=(1,1,1)):
    N=m.node_tree.nodes; L=m.node_tree.links; p=N['Principled BSDF']; t=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=.6; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(*c0,1); r.color_ramp.elements[1].position=.68; r.color_ramp.elements[1].color=(*c1,1); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=dist
    L.new(t.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs['Base Color']); L.new(n.outputs[0],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); return m
def obj(name,me,m=None,smooth=False):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def durian_mesh(seed,r=.105,sq=1.16,n=760):
    rg=random.Random(seed); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=r*.93); cl=bm.loops.layers.color.new('tip')
    lump=lambda d:1+.05*math.cos(5*math.atan2(d.y,d.x))*(1-d.z*d.z)
    for v in bm.verts: d=v.co.normalized(); v.co=Vector((d.x,d.y,d.z*sq))*r*.93*lump(d)
    for i in range(n):
        z=1-2*(i+.5)/n; a=i*2.399963; k=math.sqrt(1-z*z); d=Vector((k*math.cos(a),k*math.sin(a),z)); c=Vector((d.x,d.y,d.z*sq))*r*.92*lump(d); nn=(Vector((d.x,d.y,d.z/sq)).normalized()+Vector([rg.uniform(-.13,.13) for _ in range(3)])).normalized(); t=nn.orthogonal().normalized(); bt=nn.cross(t); h=r*rg.uniform(.15,.23); w=r*.092*rg.uniform(.9,1.1); m=5; ph=rg.random()*6
        base=[bm.verts.new(c+(t*math.cos(ph+j*6.2832/m)+bt*math.sin(ph+j*6.2832/m))*w) for j in range(m)]; mid=[bm.verts.new(c+nn*h*.5+(t*math.cos(ph+j*6.2832/m)+bt*math.sin(ph+j*6.2832/m))*w*.42) for j in range(m)]; tip=bm.verts.new(c+nn*h); sh=rg.uniform(.0,.35)
        for j in range(m):
            for f,cs in ((bm.faces.new((base[j],base[(j+1)%m],mid[(j+1)%m],mid[j])),(0,0,.5,.5)),(bm.faces.new((mid[j],mid[(j+1)%m],tip)),(.5,.5,1))):
                for lo,cc in zip(f.loops,cs): lo[cl]=(cc,sh,0,1)
    me=bpy.data.meshes.new('durian'); bm.to_mesh(me); bm.free(); return me
def durian_mat():
    m=mat('durian',(.2,.2,.05),.55,Coat_Weight=.15); N=m.node_tree.nodes; L=m.node_tree.links; p=N['Principled BSDF']; a=N.new('ShaderNodeVertexColor'); a.layer_name='tip'; s=N.new('ShaderNodeSeparateColor'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.09,.115,.018,1); e[1].color=(.40,.24,.06,1); e[1].position=1; x=e.new(.55); x.color=(.31,.32,.06,1); t=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=22; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.6; L.new(a.outputs[0],s.inputs[0]); L.new(s.outputs[0],r.inputs[0]); L.new(r.outputs[0],mx.inputs[6]); L.new(t.outputs['Object'],n.inputs['Vector']); L.new(n.outputs[1],mx.inputs[7]); L.new(mx.outputs[2],p.inputs['Base Color']); return m
TZ=.93
def stage(b,rig):
    dm=durian_mat(); st=noisy(mat('stem',(.2,.12,.05),.8),60,(.10,.055,.02),(.30,.18,.08)); D=[]
    meshes=[durian_mesh(i,.105+.008*i,1.12+.05*i) for i in range(3)]
    for me in meshes: me.materials.append(dm)
    def dur(k,x,y,rot,s=1):
        o=bpy.data.objects.new('dur',meshes[k]); bpy.context.scene.collection.objects.link(o); o.location=(x,y,TZ+.112*s); o.rotation_euler=rot; o.scale=(s,s,s); D.append(o)
        bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=14,radius1=.013,radius2=.010,depth=.05); q=bpy.data.meshes.new('stem'); bm.to_mesh(q); bm.free(); t=obj('stem',q,st,True); t.parent=o; t.location=(0,0,.105*1.16+.018); return o
    ap=noisy(mat('apron',(.1,.05,.02),.7),9,(.045,.020,.010),(.14,.065,.03),.5,.003,(5,5,.4)); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(2.6,.03,1.0),verts=bm.verts); q=bpy.data.meshes.new('ap'); bm.to_mesh(q); bm.free(); o=obj('ap',q,ap); o.location=(0,-.80,TZ-.535)
    main=dur(0,.035,-.44,(1.35,.25,.5)); 
    for k,x,y,rot,s in [(1,.37,-.36,(1.2,.4,1.9),1.0),(2,-.40,-.36,(1.45,-.3,-.9),.98),(0,.64,-.42,(1.0,.4,.2),1.05),(1,-.66,-.44,(1.4,.1,2.),1.),(2,.30,-.62,(1.5,.2,-2.4),.95)]: dur(k,x,y,rot,s)
    wd=noisy(mat('wood',(.2,.1,.05),.55,Coat_Weight=.12),14,(.075,.032,.014),(.27,.135,.06),.5,.0025,(.35,5,5))
    for i in range(4):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(2.6,.146,.035),verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.004,segments=2,affect='EDGES'); q=bpy.data.meshes.new('plank'); bm.to_mesh(q); bm.free(); o=obj('plank',q,wd); o.location=((i%3)*.17,.29*-1-i*.15,TZ-.0175)
    em=[]
    for c,s in (((1,.50,.14),60),((1,.66,.30),45),((1,.36,.08),40)):
        m=bpy.data.materials.new('bulb'); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; o=N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0],o.inputs[0]); em.append(m)
    for row,(y,z,sp) in enumerate(((1.9,2.25,.27),(3.2,2.75,.36),(5.2,3.35,.55))):
        for i in range(-7,8):
            if abs(i*sp+.07*row)/(y+1.8)<.075: continue
            bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=10,radius=.024+.006*row); q=bpy.data.meshes.new('b'); bm.to_mesh(q); bm.free(); o=obj('bulb',q,em[(i+row)%3]); o.location=(i*sp+.07*row,y,z-.22*abs(math.sin((i+row)*.9)))
    for i in range(13):
        o=bpy.data.objects.new('rear',meshes[i%3]); bpy.context.scene.collection.objects.link(o); o.location=(-1.5+i*.25,1.75+.06*(i%2),1.13+.10*((i*7)%3==0)); o.rotation_euler=(i,i*2.1,i*.7)
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(4,.5,.05),verts=bm.verts); q=bpy.data.meshes.new('rs'); bm.to_mesh(q); bm.free(); o=obj('rs',q,wd); o.location=(0,1.75,.99); area('rear',(0,1.0,2.3),(0,1.75,1.1),1.6,30,(1,.62,.30))
    bk=noisy(mat('back',(.02,.05,.05),.9),1.3,(.012,.030,.026),(.045,.085,.068)); bm=bmesh.new(); bmesh.ops.create_grid(bm,size=9); q=bpy.data.meshes.new('bk'); bm.to_mesh(q); bm.free(); o=obj('bk',q,bk); o.rotation_euler=(math.pi/2,0,0); o.location=(0,8,2)
    area('back',(0,2.2,.5),(0,8,2.2),2.5,60,(.30,1,.80)); area('key',(-1.15,-1.35,2.25),(0,-.05,1.35),.55,60,(1,.87,.72)); area('rimc',(1.2,1.0,1.95),(0,0,1.4),.55,48,(.34,1,.82)); area('rimw',(-1.3,.9,1.7),(0,0,1.4),.4,26,(1,.50,.20)); area('fill',(1.2,-1.5,1.3),(0,0,1.3),1.3,11,(1,.74,.56)); world((.010,.028,.024),1); return main
def knife():
    root=bpy.data.objects.new('knife',None); bpy.context.scene.collection.objects.link(root)
    prof=[(-.010,.052),(-.012,.16),(-.010,.235),(.004,.268),(.024,.262),(.042,.225),(.050,.17),(.047,.11),(.036,.078),(.012,.060),(.010,.052)]
    bm=bmesh.new(); A=[]; 
    for sgn in(-1,1): A.append([bm.verts.new((x,sgn*(.0016 if x<.012 else .0016*max(.05,(1-(x+.012)/.063))),z)) for x,z in prof])
    bm.faces.new(A[0]); bm.faces.new(A[1][::-1]); n=len(prof)
    for i in range(n): bm.faces.new((A[0][i],A[1][i],A[1][(i+1)%n],A[0][(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('blade'); bm.to_mesh(me); bm.free(); me2=mat('steel',(.12,.13,.135),.30,1); noisy_b=me2.node_tree; N=noisy_b.nodes; t=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(30,30,900); nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=1; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.0004; noisy_b.links.new(t.outputs['Object'],mp.inputs[0]); noisy_b.links.new(mp.outputs[0],nn.inputs['Vector']); noisy_b.links.new(nn.outputs[0],bu.inputs['Height']); noisy_b.links.new(bu.outputs[0],N['Principled BSDF'].inputs['Normal']); q2=N.new('ShaderNodeTexNoise'); q2.inputs['Scale'].default_value=26; q2.inputs['Detail'].default_value=6; mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.65; mr.inputs[3].default_value=.24; mr.inputs[4].default_value=.46; noisy_b.links.new(t.outputs['Object'],q2.inputs['Vector']); noisy_b.links.new(q2.outputs[0],mr.inputs[0]); noisy_b.links.new(mr.outputs[0],N['Principled BSDF'].inputs['Roughness'])
    o=obj('blade',me,me2); o.parent=root
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=.0145,radius2=.0125,depth=.125); bmesh.ops.scale(bm,vec=(1.1,.85,1),verts=bm.verts); bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-5],offset=.004,segments=3,affect='EDGES'); q=bpy.data.meshes.new('h'); bm.to_mesh(q); bm.free(); h=obj('handle',q,noisy(mat('hw',(.1,.05,.02),.45,Coat_Weight=.3),30,(.05,.02,.008),(.17,.075,.03),.2,.001,(6,6,.8)),True); h.parent=root; h.location=(0,0,-.006); return root
def wound(b,co,rest,rig,P):
    """a clean slit laid on the left forearm: raised pink lips, dark wet centre"""
    E=P.H('lowerarm01.L'); W=P.H('wrist.L'); ax=(W-E).normalized(); return E,W,ax
def set_wound(b,co,P,fd,t=.50,L=.060,wd=.0085,ang=34):
    """fd: outward direction in the local frame of the lowerarm02 bone, so the cut stays put on the skin"""
    o=bpy.data.objects.get('slit')
    if o: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    E=P.H('lowerarm01.L'); W=P.H('wrist.L'); ax=(W-E).normalized(); c=E.lerp(W,t); f=P.P['lowerarm02.L'].matrix.to_3x3()@Vector(fd); f=(f-ax*f.dot(ax)).normalized()
    if not hasattr(P,'fpoly'):
        body=b.vertex_groups['body'].index; near=np.linalg.norm(co-np.array(c),axis=1)<.13; ok=[near[i] and any(g.group==body for g in v.groups) for i,v in enumerate(b.data.vertices)]; P.fpoly=[list(p.vertices) for p in b.data.polygons if all(ok[i] for i in p.vertices)]
    ids=sorted({i for p in P.fpoly for i in p}); mp={i:k for k,i in enumerate(ids)}; bm0=bmesh.new(); vs=[bm0.verts.new(co[i]) for i in ids]
    for p in P.fpoly: bm0.faces.new([vs[mp[i]] for i in p])
    bmesh.ops.subdivide_edges(bm0,edges=bm0.edges[:],cuts=2,use_grid_fill=True,smooth=1.); bm0.normal_update(); T=BVHTree.FromBMesh(bm0); bm0.free()
    s=ax.cross(f); a=math.radians(ang); u=(ax*math.cos(a)+s*math.sin(a)).normalized(); v=f.cross(u).normalized(); nu,nv=110,64; bm=bmesh.new(); cl=bm.loops.layers.color.new('k'); V=[]
    for i in range(nu+1):
        x=2*i/nu-1; wob=.0011*math.sin(5*x+1)+.0004*math.sin(17*x); half=wd*.5*max(0,1-abs(x)**2.2)**.8*(1+.13*math.sin(11*x)+.03*math.sin(23*x+1)); row=[]
        for j in range(nv+1):
            y=2*j/nv-1; Y=y*(wd*.5+.0085); p=c+u*x*L*.56+v*(Y+wob)+f*.08; h=T.ray_cast(p,-f); q=h[0] or c; gap=abs(Y)-half; edge=max(0,1-y**6)*max(0,1-x**12)
            lip=.0013*math.exp(-((gap-.0006)/.0013)**2)*min(1,half/.002); inn=max(0,min(1,-gap/.0012)); red=math.exp(-max(0,gap)/.0030)*edge*min(1,(half+.0008)/.002)
            row.append((bm.verts.new(q+f*(.00030*edge-.0005*(1-edge)+lip*edge)),inn,red,min(1,-gap/max(half,1e-5)) if gap<0 else 0))
        V.append(row)
    for i in range(nu):
        for j in range(nv):
            q=((i,j),(i+1,j),(i+1,j+1),(i,j+1)); F=bm.faces.new([V[a1][b1][0] for a1,b1 in q]); F.smooth=True
            for lo,(a1,b1) in zip(F.loops,q): lo[cl]=(V[a1][b1][1],V[a1][b1][2],V[a1][b1][3],1)
    me=bpy.data.meshes.new('slit'); bm.normal_update(); bm.to_mesh(me); bm.free(); m=bpy.data.materials.get('slit')
    if not m:
        m=mat('slit',(.3,.02,.02),.3,Coat_Weight=.5); N=m.node_tree.nodes; K=m.node_tree.links; p=N['Principled BSDF']; vc=N.new('ShaderNodeVertexColor'); vc.layer_name='k'; sp=N.new('ShaderNodeSeparateColor'); K.new(vc.outputs[0],sp.inputs[0])
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.30,.035,.030,1); e[1].color=(.035,.002,.003,1); z=e.new(.45); z.color=(.17,.008,.009,1); K.new(sp.outputs[2],r.inputs[0])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.50,.17,.115,1); K.new(sp.outputs[0],mx.inputs[0]); K.new(r.outputs[0],mx.inputs[7]); K.new(mx.outputs[2],p.inputs['Base Color'])
        al=N.new('ShaderNodeMath'); al.operation='MAXIMUM'; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.8; K.new(sp.outputs[1],mu.inputs[0]); K.new(mu.outputs[0],al.inputs[0]); K.new(sp.outputs[0],al.inputs[1]); K.new(al.outputs[0],p.inputs['Alpha'])
        tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=900; n.inputs['Detail'].default_value=5; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.0006; K.new(tc.outputs['Object'],n.inputs['Vector']); K.new(n.outputs[0],bu.inputs['Height']); K.new(bu.outputs[0],p.inputs['Normal'])
    obj('slit',me,m)
def place_knife(k,P,S='R',flip=1,tilt=0):
    d,n,_=P.basis(S); m=P.H('finger3-1.'+S); lat=(P.H('finger2-1.'+S)-P.H('finger5-1.'+S)); z=(lat-d*lat.dot(d)-n*lat.dot(n)).normalized()*flip; x=d; y=z.cross(x); k.matrix_world=Matrix.Translation(m+n*.027-d*.004)@Matrix((x,y,z)).transposed().to_4x4()@Matrix.Rotation(math.radians(tilt),4,'Y')
def thumb(P,S='R'):
    d,n,_=P.basis(S); m=P.H('finger3-1.'+S); l=P.H('finger2-1.'+S)-P.H('finger5-1.'+S); l=(l-d*l.dot(d)-n*l.dot(n)).normalized(); h=m+n*.027-d*.004
    P.aim('finger1-1.'+S,'finger1-2.'+S,h+n*.012+l*.034-d*.034); P.aim('finger1-2.'+S,'finger1-3.'+S,h+n*.030+l*.030-d*.004); q=P.P['finger1-3.'+S]; P.rot('finger1-3.'+S,(q.tail-q.head).rotation_difference(h+n*.026+l*.022+d*.030-q.head))
def look(P,to):
    for S in 'LR':
        n='eye.'+S; q=((P.P[n].matrix.to_3x3()@P.P[n].bone.matrix_local.to_3x3().inverted())@Vector((0,-1,0))).rotation_difference(Vector(to)-P.H(n)); a=q.angle; lim=math.radians(24)
        P.rot(n,Quaternion(q.axis,min(a,lim)))
GRIP=(48,72,48)
def pose_grin(b,P,gl=0):
    K=b.data.shape_keys.key_blocks; key_reset(b); P.reset()
    for n,v in dict(mouthSmileLeft=.75,mouthSmileRight=.62,cheekSquintLeft=.5,cheekSquintRight=.4,eyeSquintLeft=.1,eyeSquintRight=.05,browOuterUpLeft=.55,browInnerUp=.15,mouthDimpleLeft=.4,eyeWideLeft=.35,eyeWideRight=.35).items(): K[n].value=v
    P.ax('spine02',(1,0,0),5); P.ax('spine01',(1,0,0),4); P.ax('neck02',(1,0,0),4); P.ax('head',(1,0,0),2); P.ax('head',(0,0,1),4); P.ax('head',(0,1,0),-5); P.ax('clavicle.R',(0,1,0),9)
    P.arm('R',(-.335,-.235,1.385),(-.62,.12,.95),(.30,-.90,.34),(.90,.25,-.08),GRIP,(18,30,30)); P.arm('L',(.185,-.375,1.175),(.62,.05,.95),(-.80,-.56,-.14),(-.10,.0,-1),((14,26,18),(18,28,18),(20,28,20),(24,30,20)),(10,12,10),4); look(P,(-.05,-1.9,1.36))
def pose_shock(b,P):
    K=b.data.shape_keys.key_blocks; key_reset(b); P.reset()
    for n,v in dict(browInnerUp=1.,browOuterUpLeft=.75,browOuterUpRight=.75,eyeWideLeft=1,eyeWideRight=1,mouthFunnel=.25,mouthStretchLeft=.45,mouthStretchRight=.45,mouthLowerDownLeft=.3,mouthLowerDownRight=.3,mouthUpperUpLeft=.15,mouthUpperUpRight=.15).items(): K[n].value=v
    P.ax('spine02',(1,0,0),3); P.ax('head',(1,0,0),9); P.ax('head',(0,0,1),12); P.ax('head',(0,1,0),6); P.ax('jaw',(1,0,0),17); P.ax('clavicle.R',(0,1,0),6); P.ax('clavicle.L',(0,1,0),-9)
    P.arm('R',(-.30,-.30,1.13),(-.6,.10,.9),(.35,-.88,.15),(.90,.30,-.05),GRIP,(18,30,30)); P.arm('L',(.150,-.300,1.285),(.60,-.25,.85),(-.42,-.12,.90),(-.55,.80,-.05),((14,20,14),(10,18,12),(14,20,14),(22,26,18)),(6,8,8),7); look(P,(.22,-.30,1.19))
def teeth():
    m=bpy.data.objects['Human.teeth_base'].data.materials[0].node_tree; p=m.nodes['Principled BSDF']; src=p.inputs['Base Color'].links[0].from_socket; h=m.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[0].default_value=.35; h.inputs[7].default_value=(.86,.76,.60,1); m.links.new(src,h.inputs[6]); m.links.new(h.outputs[2],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.3; m.links.new(h.outputs[2],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.10
def setup():
    b,rig=load()
    for m in list(b.modifiers):
        if m.type=='MASK' and m.name.lower().startswith('delete'): b.modifiers.remove(m)
    key_reset(b); rest=rest_coords(b); skin(b); G=groom(b,rest); singlet(b,rig,rest); P=Rig(rig); main=stage(b,rig); k=knife(); teeth()
    q=b.modifiers.new('sub','SUBSURF'); q.levels=0; q.render_levels=1; return b,rig,G,P,main,k
def fin(b,G,P,k,view=None):
    co=deformed(b); G.build(co); place_knife(k,P)
    if view: set_wound(b,co,P,view)
def shoot(name,w,h,spp):
    cycles(w,h,spp); bpy.context.scene.render.filepath=os.path.abspath(name+'.png'); t=time.time(); bpy.ops.render.render(write_still=True); print('render',name,round(time.time()-t,1))
CAM=dict(grin=((-.05,-1.78,1.25),(-.02,0,1.34),50,2.4,(0,-.16,1.5)),shock=((.05,-1.36,1.40),(.05,0,1.385),50,2.8,(.03,-.18,1.45)))
if __name__=='__main__':
    b,rig,G,P,main,k=setup()
    for a in sys.argv[1:]:
        w,dbg=(a.split('+')+[''])[:2]
        if w=='shock': pose_shock(b,P); main.location.x=-.10
        else: pose_grin(b,P)
        fin(b,G,P,k,CAM['shock'][0] if w=='shock' else None)
        if dbg=='hand': c=P.H('finger3-1.R'); camera(c+Vector((.10,-.55,.05)),c,60,16); shoot(a,300,400,12)
        elif dbg=='wound': c=P.H('lowerarm01.L').lerp(P.H('wrist.L'),.4); camera(Vector(CAM['shock'][0])*.4+c*.6,c,60,16); shoot(a,300,400,12)
        elif dbg=='face': camera((.0,-.95,1.45),(0,-.1,1.47),70,8,(0,-.16,1.5)); shoot(a,300,400,16)
        elif dbg=='final': camera(*CAM[w]); shoot(a,720,1280,44)
        else: camera(*CAM[w]); shoot(a,270,480,14)
