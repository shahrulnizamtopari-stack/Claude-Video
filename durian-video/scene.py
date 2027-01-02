"""Durian vs helmet: builds the set on top of assets/man.blend, animates 120 frames and renders.
   venv/bin/python scene.py <frames e.g. 1-38 or 5,40,60> [--pct 50] [--spp 40] [--out renders/f]"""
import bpy, bmesh, math, os, random, argparse, time
import numpy as np
from mathutils import Vector, Quaternion, Matrix, noise
from mathutils.bvhtree import BVHTree
ap=argparse.ArgumentParser(); ap.add_argument('frames'); ap.add_argument('--pct',type=int,default=50); ap.add_argument('--spp',type=int,default=40); ap.add_argument('--out',default='renders/f'); A=ap.parse_args()
R=os.path.dirname(os.path.abspath(__file__))+'/'
bpy.ops.wm.open_mainfile(filepath=R+'assets/man.blend'); S=bpy.context.scene; D=bpy.data.objects
h=D['Human']; rig=D['Human.rig']; rng=np.random.default_rng(3); random.seed(4)
sstep=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); mixf=lambda a,b,t:a+(b-a)*t
def kf(t,*ks):
    if t<=ks[0][0]: return ks[0][1]
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if t<=b: return mixf(u,v,sstep(a,b,t))
    return ks[-1][1]

# ================= materials =================
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; return m,nt,nt.nodes['Principled BSDF'],nt.nodes.new,nt.links.new
def tex(n,L,tc,kind,scale,detail=4):
    x=n(kind); x.inputs['Scale'].default_value=scale
    if 'Detail' in x.inputs: x.inputs['Detail'].default_value=detail
    L(tc.outputs['Object'],x.inputs['Vector']); return x
def mul(n,L,a,b,f=1.):
    x=n('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=f; L(a,x.inputs[6])
    if isinstance(b,tuple): x.inputs[7].default_value=b
    else: L(b,x.inputs[7])
    return x.outputs[2]
def rng_(n,L,a,lo,hi,f0=0.,f1=1.):
    x=n('ShaderNodeMapRange'); x.inputs[1].default_value=f0; x.inputs[2].default_value=f1; x.inputs[3].default_value=lo; x.inputs[4].default_value=hi; L(a,x.inputs[0]); return x.outputs[0]
def bump(n,L,b,hgt,st,dist,prev=None):
    x=n('ShaderNodeBump'); x.inputs['Strength'].default_value=st; x.inputs['Distance'].default_value=dist; L(hgt,x.inputs['Height'])
    if prev: L(prev,x.inputs['Normal'])
    L(x.outputs[0],b.inputs['Normal']); return x.outputs[0]

skin,nt,b,n,L=mat('skin'); im=n('ShaderNodeTexImage'); im.image=bpy.data.images.load(R+'assets/packs/skins/middleage_asian_male/middleage_lightskinned_male_diffuse2.png')
g=n('ShaderNodeGamma'); g.inputs[1].default_value=1.2; L(im.outputs[0],g.inputs[0]); tc=n('ShaderNodeTexCoord')
mot=tex(n,L,tc,'ShaderNodeTexNoise',38,6); c=mul(n,L,g.outputs[0],(.92,.82,.72,1)); c=mul(n,L,c,rng_(n,L,mot.outputs[0],.8,1.16)); L(c,b.inputs['Base Color'])
p1=bump(n,L,b,tex(n,L,tc,'ShaderNodeTexVoronoi',1100).outputs[0],.28,.0003); bump(n,L,b,tex(n,L,tc,'ShaderNodeTexNoise',330,5).outputs[0],.3,.0004,p1)
L(rng_(n,L,mot.outputs[0],.50,.68),b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.33
b.inputs['Subsurface Weight'].default_value=1; b.inputs['Subsurface Scale'].default_value=.0024; b.inputs['Subsurface Radius'].default_value=(1,.38,.24)
h.data.materials.clear(); h.data.materials.append(skin)
# shirt: keep its picture, add weave and folds
for m in D['suit'].data.materials:
    nt=m.node_tree; n=nt.nodes.new; L=nt.links.new; src=next(x for x in nt.nodes if x.type=='TEX_IMAGE' and 'diffuse' in x.image.name); out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL')
    b=n('ShaderNodeBsdfPrincipled'); L(src.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85; b.inputs['Sheen Weight'].default_value=.25; tc=n('ShaderNodeTexCoord')
    mp=n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.45); mp.inputs['Rotation'].default_value=(0,.5,0); L(tc.outputs['Object'],mp.inputs[0]); w=n('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=9; w.inputs['Detail'].default_value=2.5; w.inputs['Distortion'].default_value=1.1; L(mp.outputs[0],w.inputs['Vector'])
    p=bump(n,L,b,w.outputs[0],.75,.035); bump(n,L,b,tex(n,L,tc,'ShaderNodeTexNoise',900,1).outputs[0],.35,.0006,p); L(b.outputs[0],out.inputs[0])

# ================= head in rest pose =================
rig.data.pose_position='REST'; bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); ev=h.evaluated_get(dg); me=ev.to_mesh(); V=[h.matrix_world@v.co for v in me.vertices]; F=[tuple(p.vertices) for p in me.polygons]; tree=BVHTree.FromPolygons(V,F)
gi={g.name:g.index for g in h.vertex_groups}; hz=max(v.z for v in V); ys=[v.y for v in V if v.z>hz-.1]; C=Vector((0,(min(ys)+max(ys))/2,hz-.1)); hw=max(abs(v.x) for v in V if v.z>hz-.06)
print('HEAD top %.3f centre %s halfwidth %.3f y %.3f..%.3f'%(hz,tuple(round(x,3) for x in C),hw,min(ys),max(ys)))
# ---- hair: fringe swept to the side, tapered sides
azs=[0,30,55,72,80,92,105,125,180]; lim=[.050,.052,.066,.088,.135,.10,.15,.185,.20]; cand=[]; ar=[]
for p in me.polygons:
    c=sum((V[i] for i in p.vertices),Vector())/len(p.vertices); az=math.degrees(math.atan2(abs(c.x),-(c.y-C.y)))
    if c.z>hz-.21 and hz-c.z<np.interp(az,azs,lim)+.006: cand.append(F[p.index]); ar.append(p.area)
ar=np.array(ar); K=7; pts=[]; N=0; crown=Vector((.012,C.y+.05,hz))
for i in rng.choice(len(cand),60000,p=ar/ar.sum()):
    f=cand[i]; a,b_=rng.random(2); a,b_=(a,b_) if a+b_<1 else (1-a,1-b_); t3=(f[0],f[1],f[2]) if len(f)==3 or rng.random()<.5 else (f[0],f[2],f[3])
    r=V[t3[0]]*(1-a-b_)+V[t3[1]]*a+V[t3[2]]*b_; dep=hz-r.z; az=math.degrees(math.atan2(abs(r.x),-(r.y-C.y))); edge=np.interp(az,azs,lim)-dep
    if edge<.005*rng.random()-.006*noise.noise(r*260) or (edge<.012 and rng.random()>.3+edge*58): continue
    k=sstep(.03,.095,dep); ln=mixf(.040,.007,k)*rng.uniform(.6,1.15); front=max(0,1-az/60)*(1-k)
    clump=noise.noise_vector(r*48)*.9+noise.noise_vector(r*130)*.35; fl0=(r-crown); fl0.z*=.5; fl0.normalize(); fl0=(fl0*(1-.55*front)+Vector((1.15*front+.3*(1-k),-.1,-.6*k))+clump*(1-.6*k)).normalized()
    p=r.copy(); line=[p.copy()]; st=ln/(K-1); frizz=Vector(rng.normal(0,.12,3))
    for j in range(1,K):
        _,nn,_,_=tree.find_nearest(p); q=(fl0-nn*fl0.dot(nn)).normalized(); p=p+(q+frizz+nn*(1.15-j*.25)*(1-.4*k)+Vector((0,0,-.06*j))).normalized()*st; loc,nn,_,_=tree.find_nearest(p); mn=.001+.005*(1-k)*rng.random(); dd=(p-loc).dot(nn)
        if dd<mn: p=loc+nn*mn
        # under the helmet lining the hair is pressed flat
        if dd>.007 and p.z>hz-.062: p=loc+nn*.007
        line.append(p.copy())
    pts.extend(line); N+=1
hc=bpy.data.hair_curves.new('hair'); hc.add_curves([K]*N); hc.position_data.foreach_set('vector',np.array([tuple(p) for p in pts],np.float32).ravel())
ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(.00005,.000018,K),N).astype(np.float32)); hair=D.new('hair',hc); S.collection.objects.link(hair)
hm=bpy.data.materials.new('hair'); hm.use_nodes=True; nt=hm.node_tree; nt.nodes.clear(); hh=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); hh.parametrization='MELANIN'
for k_,v_ in (('Melanin',.96),('Roughness',.32),('Random Roughness',.2),('Random Color',.12)): hh.inputs[k_].default_value=v_
nt.links.new(hh.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); hc.materials.append(hm)

# ================= helmet (open face, no brand) =================
HC=Vector((0,C.y+.004,C.z+.004)); RX,RY,RT,RB=.118,.139,.132,.215
def low(az): # lower edge height relative to HC by azimuth in degrees
    a=abs(az); return mixf(.050,-.118,sstep(50,76,a))+.006*math.cos(math.radians(min(a,50)*1.8))-.004*sstep(120,180,a)
def shell(az,z,off=0.):
    rz=RT if z>=0 else RB; s=math.sqrt(max(0,1-(z/rz)**2))**.92; a=math.radians(az); return HC+Vector((math.sin(a)*(RX+off)*s,-math.cos(a)*(RY+off)*s,z*(1+off/RT)))
def grid(name,off,NA=256,NV=72,drop=0.):
    bm=bmesh.new(); topv=bm.verts.new(shell(0,RT,off)); rows=[]
    for j in range(1,NV+1):
        row=[]
        for i in range(NA):
            az=-180+360*i/NA; lo=low(az)+drop; ph1=math.pi/2-math.asin(max(-1,min(1,lo/(RT if lo>0 else RB)))); ph=ph1*j/NV; z=math.cos(ph)*(RT if math.cos(ph)>0 else RB); row.append(bm.verts.new(shell(az,z,off)))
        rows.append(row)
    for i in range(NA): bm.faces.new((topv,rows[0][i],rows[0][(i+1)%NA]))
    for a_,b_ in zip(rows,rows[1:]):
        for i in range(NA): bm.faces.new((a_[i],b_[i],b_[(i+1)%NA],a_[(i+1)%NA]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); m=bpy.data.meshes.new(name); bm.to_mesh(m); edge=[v.co.copy() for v in rows[-1]]; bm.free()
    for p in m.polygons: p.use_smooth=True
    o=D.new(name,m); S.collection.objects.link(o); return o,edge
shl,edge=grid('shell',0); sd=shl.modifiers.new('s','SOLIDIFY'); sd.thickness=.005; sd.offset=-1
pad,_=grid('pad',-.0055,drop=.004); sd=pad.modifiers.new('s','SOLIDIFY'); sd.thickness=.020; sd.offset=-1; bv=pad.modifiers.new('b','BEVEL'); bv.width=.006; bv.segments=4; bv.limit_method='ANGLE'
cu=bpy.data.curves.new('rim','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0042; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); sp.points.add(len(edge)-1); sp.use_cyclic_u=True
for q,e in zip(sp.points,edge): q.co=(*(e+(HC-e).normalized()*.0025),1)
rim=D.new('rim',cu); S.collection.objects.link(rim)
IMP=shell(14,RT*.955); IMPN=(IMP-HC); IMPN=Vector((IMPN.x/RX**2,IMPN.y/RY**2,IMPN.z/RT**2)).normalized()
paint,nt,b,n,L=mat('paint'); tc=n('ShaderNodeTexCoord'); sx=n('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0]); ab=n('ShaderNodeMath'); ab.operation='ABSOLUTE'; L(sx.outputs[0],ab.inputs[0])
cr=n('ShaderNodeValToRGB'); cr.color_ramp.interpolation='CONSTANT'; L(ab.outputs[0],cr.inputs[0]); e=cr.color_ramp.elements; WH=(.78,.76,.70,1); RD=(.42,.010,.012,1); e[0].color=RD; e[0].position=0; e[1].position=.019; e[1].color=WH; q=e.new(.024); q.color=RD; q=e.new(.030); q.color=WH; L(cr.outputs[0],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.32; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.04
fl=tex(n,L,tc,'ShaderNodeTexNoise',14,2); bump(n,L,b,fl.outputs[0],.12,.004)
vd=n('ShaderNodeVectorMath'); vd.operation='DISTANCE'; L(tc.outputs['Object'],vd.inputs[0]); vd.inputs[1].default_value=IMP; dist=vd.outputs['Value']
def M(op,a,b2,clamp=False):
    x=n('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
    for i,v in enumerate((a,b2)):
        if isinstance(v,(int,float)): x.inputs[i].default_value=v
        else: L(v,x.inputs[i])
    return x.outputs[0]
vr=n('ShaderNodeValue'); vp=n('ShaderNodeValue'); vs=n('ShaderNodeValue')
ring=M('POWER',M('ADD',M('MULTIPLY',M('SINE',M('SUBTRACT',M('MULTIPLY',dist,2*math.pi/.0155),vp.outputs[0]),0),.5),.5),5.); front=rng_(n,L,M('SUBTRACT',vr.outputs[0],dist),0,1,0,.03); core=rng_(n,L,dist,1.2,0,0,.045)
em=M('MULTIPLY',M('MULTIPLY',M('ADD',ring,core),front),vs.outputs[0]); b.inputs['Emission Color'].default_value=(1,.035,.03,1); L(em,b.inputs['Emission Strength']); shl.data.materials.append(paint)
foam,nt,b,n,L=mat('foam'); b.inputs['Base Color'].default_value=(.018,.018,.021,1); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.4; tc=n('ShaderNodeTexCoord'); bump(n,L,b,tex(n,L,tc,'ShaderNodeTexVoronoi',420).outputs[0],.6,.0012); pad.data.materials.append(foam)
rub,nt,b,n,L=mat('rubber'); b.inputs['Base Color'].default_value=(.014,.014,.015,1); b.inputs['Roughness'].default_value=.42; cu.materials.append(rub)
met,nt,b,n,L=mat('metal'); b.inputs['Base Color'].default_value=(.7,.7,.72,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.18
heads=[hair,shl,pad,rim]
def onshell(az,z,off,rad,thick,m):
    p=shell(az,z,off); nr=(p-HC).normalized(); bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=p); o=bpy.context.object; o.rotation_euler=nr.to_track_quat('Z','Y').to_euler(); o.scale=(rad,rad,thick); bpy.ops.object.shade_smooth(); o.data.materials.append(m); heads.append(o)
for a in (-30,0,30): onshell(a,.071,.0005,.0062,.003,met)
for a in (-88,88): onshell(a,-.012,0,.017,.005,rub); onshell(a,-.012,.005,.007,.002,met)
# chin strap: follows the skin below the jaw
chin=min((v for v in V if abs(v.x)<.004 and hz-.235<v.z<hz-.17 and v.y<C.y-.02),key=lambda v:v.z+v.y*.35,default=Vector((0,C.y-.05,hz-.215))); print('CHIN',chin)
sc=bpy.data.curves.new('strap','CURVE'); sc.dimensions='3D'; sc.extrude=.0085; sc.bevel_depth=.0009; sc.bevel_resolution=2; sp=sc.splines.new('NURBS'); P=[]
for s in (-1,1):
    q=[shell(s*80,-.100,-.012),Vector((s*.066,C.y-.028,hz-.205)),Vector((s*.036,C.y-.040,hz-.236))]; P+=q if s<0 else [Vector((0,C.y-.044,hz-.247))]+q[::-1]
sp.points.add(len(P)-1); sp.order_u=4; sp.use_endpoint_u=True; sp.resolution_u=16
for q,c in zip(sp.points,P): q.co=(*c,1)
sc.twist_mode='Z_UP'; strap=D.new('strap',sc); S.collection.objects.link(strap); nyl,nt,b,n,L=mat('nylon'); b.inputs['Base Color'].default_value=(.02,.02,.022,1); b.inputs['Roughness'].default_value=.7; sc.materials.append(nyl); heads.append(strap)
ev.to_mesh_clear(); bpy.context.view_layer.update()
for o in heads:
    mw=o.matrix_world.copy(); o.parent=rig; o.parent_type='BONE'; o.parent_bone='head'; bpy.context.view_layer.update(); o.matrix_world=mw

# ================= durian =================
bm=bmesh.new(); DX,DZ=.087,.110; tip=bm.verts.layers.float.new('tip'); ga=math.pi*(3-5**.5); NS=560
def surf(d): a=math.atan2(d.y,d.x); return Vector((d.x,d.y,0))*DX*(1+.06*math.cos(5*a)*(1-d.z*d.z))+Vector((0,0,d.z*DZ))
for v in bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)['verts']: v.co=surf(v.co.normalized())*.985
def spike(bm,c,nr,hgt,br,lean,lay,prof=((-.25,1.),(.0,.94),(.22,.62),(.5,.33),(.78,.13),(.97,.03))):
    u=nr.orthogonal().normalized(); w=nr.cross(u); a0=random.random()*6; top=c+nr*hgt+(u*lean[0]+w*lean[1])*hgt; rings=[]; sd=6; ir=[random.uniform(.86,1.14) for _ in range(sd)]
    for f,rr in prof:
        ring=[]
        for s in range(sd): a=a0+s*math.tau/sd; v=bm.verts.new(c.lerp(top,f)+(u*math.cos(a)+w*math.sin(a))*br*rr*ir[s]); v[lay]=max(0,f); ring.append(v)
        rings.append(ring)
    for A_,B_ in zip(rings,rings[1:]):
        for s in range(sd): bm.faces.new((A_[s],A_[(s+1)%sd],B_[(s+1)%sd],B_[s]))
    bm.faces.new(rings[-1]); bm.faces.new(rings[0][::-1])
for i in range(NS):
    z=1-2*(i+.5)/NS; r=math.sqrt(1-z*z); d=(Vector((r*math.cos(i*ga),r*math.sin(i*ga),z))+Vector([random.uniform(-.022,.022) for _ in range(3)])).normalized(); c=surf(d); nr=Vector((d.x/DX,d.y/DX,d.z/DZ)).normalized()
    spike(bm,c,nr,random.uniform(.0135,.0185)*(1-.35*abs(z)**6),.0108,(random.gauss(0,.1),random.gauss(0,.1)),tip)
dm=bpy.data.meshes.new('durian'); bm.normal_update(); bm.to_mesh(dm); bm.free(); du=D.new('durian',dm); S.collection.objects.link(du)
dmt,nt,b,n,L=mat('durian'); at=n('ShaderNodeAttribute'); at.attribute_name='tip'; cr=n('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(.022,.026,.006,1); e[1].color=(.10,.055,.018,1); e[1].position=1
for p_,c_ in ((.2,(.085,.095,.018,1)),(.55,(.23,.21,.045,1)),(.85,(.27,.20,.06,1))): q=e.new(p_); q.color=c_
L(at.outputs['Fac'],cr.inputs[0]); tc=n('ShaderNodeTexCoord'); big=tex(n,L,tc,'ShaderNodeTexNoise',16,5); c2=n('ShaderNodeValToRGB'); c2.color_ramp.elements[0].position=.32; c2.color_ramp.elements[0].color=(.62,.74,.5,1); c2.color_ramp.elements[1].position=.68; c2.color_ramp.elements[1].color=(1.25,1.03,.8,1); L(big.outputs[0],c2.inputs[0])
fine=tex(n,L,tc,'ShaderNodeTexNoise',170,6); c=mul(n,L,cr.outputs[0],c2.outputs[0]); c=mul(n,L,c,rng_(n,L,fine.outputs[0],.6,1.4)); L(c,b.inputs['Base Color']); L(rng_(n,L,fine.outputs[0],.5,.75),b.inputs['Roughness']); bump(n,L,b,tex(n,L,tc,'ShaderNodeTexNoise',520,5).outputs[0],.5,.0009)
dm.materials.append(dmt); rot=Quaternion((.62,.55,.56),1.35).normalized()
stc=bpy.data.curves.new('stem','CURVE'); stc.dimensions='3D'; stc.bevel_depth=.0085; stc.bevel_resolution=5; sp=stc.splines.new('NURBS'); sp.points.add(4); sp.use_endpoint_u=True
for q,c,r_ in zip(sp.points,((0,0,.095),(0,.002,.125),(.004,.004,.15),(.012,.004,.172),(.016,.004,.178)),(1.5,1,.95,1.15,1.35)): q.co=(*c,1); q.radius=r_
stc.use_fill_caps=True; stem=D.new('stem',stc); S.collection.objects.link(stem); stem.parent=du; bk,nt,b,n,L=mat('bark'); b.inputs['Roughness'].default_value=.85; tc=n('ShaderNodeTexCoord'); x=tex(n,L,tc,'ShaderNodeTexNoise',90,6); cr=n('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.045,.03,.014,1); cr.color_ramp.elements[1].color=(.20,.15,.075,1); L(x.outputs[0],cr.inputs[0]); L(cr.outputs[0],b.inputs['Base Color']); bump(n,L,b,x.outputs[0],.8,.002); stc.materials.append(bk)
DV=np.array([v.co for v in dm.vertices]); reach=lambda q,nr:float((-(DV@np.array(q.to_matrix()).T)@np.array(nr)).max())
# broken spike tips
chips=[]
for i in range(16):
    bm=bmesh.new(); lay=bm.verts.layers.float.new('tip'); spike(bm,Vector(),Vector((0,0,1)),random.uniform(.006,.013),random.uniform(.0025,.0045),(0,0),lay,((.0,1.),(.4,.55),(.95,.06))); m=bpy.data.meshes.new('chip'); bm.to_mesh(m); bm.free(); m.materials.append(dmt); o=D.new('chip%d'%i,m); S.collection.objects.link(o)
    chips.append((o,Vector((random.gauss(0,1),random.gauss(-.3,1),random.uniform(.25,1.1))).normalized()*random.uniform(.05,.17),Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(),random.uniform(4,13)))

# ================= light, sky, cameras =================
H=Vector((0,C.y,C.z)); w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; n=nt.nodes.new; L=nt.links.new; out=next(x for x in nt.nodes if x.type=='OUTPUT_WORLD'); bg=next(x for x in nt.nodes if x.type=='BACKGROUND')
en=n('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(R+'assets/studio.hdr'); L(en.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.5
sky=n('ShaderNodeBackground'); tc=n('ShaderNodeTexCoord'); sx=n('ShaderNodeSeparateXYZ'); cr=n('ShaderNodeValToRGB'); L(tc.outputs['Window'],sx.inputs[0]); L(sx.outputs['Y'],cr.inputs[0]); cr.color_ramp.elements[0].color=(.40,.64,.90,1); cr.color_ramp.elements[1].color=(.045,.18,.52,1); L(cr.outputs[0],sky.inputs[0])
ms=n('ShaderNodeMixShader'); lp=n('ShaderNodeLightPath'); L(lp.outputs['Is Camera Ray'],ms.inputs[0]); L(bg.outputs[0],ms.inputs[1]); L(sky.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0])
def area(loc,size,pw,col): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; o=D.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(H-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-1.3,-1.6,H.z+1.0),.5,44,(1,.95,.88)); area((1.5,.9,H.z+.7),.5,40,(.75,.87,1)); area((-1.4,1.1,H.z+.6),.4,24,(1,.9,.8))
cam=bpy.data.cameras.new('c'); co=D.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.dof.use_dof=True; cam.dof.aperture_fstop=6.3

# ================= animation: everything is a function of the frame =================
HIT=52; CUT1,CUT2=39,93
def turn(bone,*rs):
    p=rig.pose.bones[bone]; p.rotation_mode='QUATERNION'; q=Quaternion(); m=p.bone.matrix_local.to_3x3().inverted()
    for ax,dg_ in rs: q=Quaternion(m@Vector(ax),math.radians(dg_))@q
    p.rotation_quaternion=q; p.keyframe_insert('rotation_quaternion')
def face(**k):
    for o in (h,D['teeth'],D['tongue'],D['brows'],D['lashes']):
        for n_,v in k.items():
            n_=n_.replace('_','-')
            for nm in ([n_.replace('LR',s) for s in('left','right')] if 'LR' in n_ else [n_]):
                kb=o.data.shape_keys.key_blocks.get('X-'+nm); 
                if kb: kb.value=v; kb.keyframe_insert('value')
def key(o,*ps):
    for p in ps: o.keyframe_insert(p)
def pose(f):
    dz=-kf(f,(HIT,0),(HIT+7,.013),(HIT+26,.003),(CUT2,0)); rig.location=(0,0,dz); key(rig,'location')
    pit=kf(f,(1,-7),(24,-13),(HIT,-13),(HIT+7,1),(HIT+28,-6),(CUT2-1,-7),(CUT2,-2),(CUT2+12,-2),(CUT2+24,-6)); yaw=kf(f,(HIT,0),(HIT+10,-3),(CUT2-1,0),(CUT2+10,0),(CUT2+24,-5)); rol=kf(f,(HIT,0),(HIT+9,3.5),(CUT2-1,2),(CUT2,2),(CUT2+20,0))
    for b_,k in(('neck01',.25),('neck02',.2),('neck03',.2),('head',.35)): turn(b_,((1,0,0),pit*k),((0,0,1),yaw*k),((0,1,0),rol*k))
    ey=kf(f,(1,-3),(14,-15),(HIT,-16),(HIT+8,0),(CUT2+11,0),(CUT2+20,-13)); ex=kf(f,(CUT2+11,0),(CUT2+15,-9),(CUT2+27,7))
    for e_ in('eye.L','eye.R'): turn(e_,((1,0,0),ey),((0,0,1),ex))
    for sd_,s in(('L',1),('R',-1)): turn('upperarm01.'+sd_,((0,1,0),s*38))
    cl=kf(f,(HIT-3,0),(HIT+2,1),(CUT2+6,1),(CUT2+11,0)); wide=kf(f,(6,0),(20,.9),(HIT-3,.9),(HIT,0),(CUT2+8,0),(CUT2+14,.55)); op=kf(f,(10,0),(28,.55),(HIT,.5),(HIT+6,.12),(CUT2+10,.05),(CUT2+18,.25))
    gr=kf(f,(HIT,0),(HIT+5,.8),(CUT2+7,.7),(CUT2+14,0)); sm=kf(f,(CUT2+12,0),(CUT2+22,.75))
    face(eye_LR_closure=cl,eye_LR_opened_up=wide*(1-cl),eyebrows_LR_up=wide*.8,eyebrows_LR_inner_up=wide*.5,eyebrows_LR_down=gr*.8,mouth_open=op,mouth_retraction=gr*.6,mouth_corner_puller=sm,nose_compression=gr*.7)
    bpy.context.view_layer.update(); Mh=rig.matrix_world@rig.pose.bones['head'].matrix@rig.data.bones['head'].matrix_local.inverted(); ip=Mh@IMP; nr=(Mh.to_3x3()@IMPN).normalized()
    # durian: real-time fall, slow motion at the hit, then it rolls off to his left
    t=f-HIT; spin=rot if t<0 else Quaternion((0,1,0),.030*t+.0005*t*t)@rot
    if t<=0: q=Quaternion((.3,1,.2),.011*t)@rot if f>=CUT1 else Quaternion((.3,1,.2),.016*(f-45))@rot; gap=(.0105*-t+.0006*t*t) if f>=CUT1 else .38-.00021*(f-1)**2
    else: q=spin; gap=0
    c_=ip+nr*(reach(q,nr)-.0022+gap)
    if t>0:
        pr=kf(t,(0,0),(4,.0018),(9,0)); c_=c_-nr*pr+Vector((.0016*t+.00007*t*t,-.0006*t,0))+Vector((0,0,1))*(.0021*max(0,t-5)-.000062*max(0,t-5)**2)
        if f>=CUT2: u=f-CUT2; c_=H+Vector((.235+.004*u,-.02,.10-.035*u-.0035*u*u))
    du.rotation_mode='QUATERNION'; du.rotation_quaternion=q; du.location=c_; key(du,'rotation_quaternion','location')
    vr.outputs[0].default_value=max(0,t)*.0075; vp.outputs[0].default_value=t*.55; vs.outputs[0].default_value=(kf(t,(0,0),(3,2.6),(20,2.2),(36,0)))
    for v_ in(vr,vp,vs): v_.outputs[0].keyframe_insert('default_value')
    for o,v0,ax,sp_ in chips:
        o.hide_render=not(HIT<=f<CUT2); tt=max(0,t)/24; o.location=ip+nr*.004+v0*(tt*2.1)*(1/(1+.5*tt))+Vector((0,0,-.10*tt*tt)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Quaternion(ax,sp_*tt); key(o,'location','rotation_quaternion'); o.keyframe_insert('hide_render')
    if f<CUT1: u=(f-1)/38; aim=H+Vector((0,0,.105-.01*u)); pos=aim+Vector((.40,-1.85+.16*u,-.07)); lens=84; foc=H+Vector((0,-.11,-.01))
    elif f<CUT2: u=(f-CUT1)/54; aim=H+Vector((.031,-.022,.118)); pos=aim+Vector((-.78+.16*u,-1.06-.06*u,.30)); lens=86; foc=Mh@IMP; sh=kf(t,(0,0),(1,.0035),(14,0)) if t>=0 else 0; aim=aim+Vector((math.sin(f*2.7),0,math.cos(f*3.9)))*sh
    else: u=(f-CUT2)/27; aim=H+Vector((.01,0,-.018)); pos=aim+Vector((-.22,-1.45+.1*u,.0)); lens=102; foc=H+Vector((0,-.11,-.01))
    co.location=pos; co.rotation_mode='QUATERNION'; qn=(aim-pos).to_track_quat('-Z','Y'); co.rotation_quaternion=qn; cam.lens=lens; cam.dof.focus_distance=(foc-pos).dot((aim-pos).normalized()); key(co,'location','rotation_quaternion'); cam.keyframe_insert('lens'); cam.dof.keyframe_insert('focus_distance')
rig.data.pose_position='POSE'
fr=[]
for p in A.frames.split(','): a,_,b_=p.partition('-'); fr+=range(int(a),int(b_ or a)+1)
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.samples=A.spp; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.max_bounces=6; cy.seed=7; S.render.use_persistent_data=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=A.pct; S.render.fps=24; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.4
need=sorted({g for f in fr for g in(f-1,f,f+1) if g>0}); 
for g in need: S.frame_set(g); pose(g)
acts=[a for a in bpy.data.actions]
for a in acts:
    for ly in a.layers:
        for st_ in ly.strips:
            for cb in st_.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
S.frame_start,S.frame_end=1,120
for f in fr:
    t=time.time(); S.render.use_motion_blur=f not in(CUT1-1,CUT1,CUT2-1,CUT2); S.render.filepath=R+A.out+'%04d.png'%f; S.frame_set(f); bpy.ops.render.render(write_still=True); print('FRAME',f,'%.1fs'%(time.time()-t),flush=True)
