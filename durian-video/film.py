"""Durian vs helmet, the 11-shot film. One process renders one shot.
   venv/bin/python film.py <shot 1-11> [--frames 0-83 or 5,40] [--pct 50] [--spp 26] [--out renders/film]
   Frames are local to the shot. Writes PNGs plus <out>/sNN_labels.json (screen positions for the overlay)."""
import bpy, bmesh, math, os, random, argparse, time, json
import numpy as np
from mathutils import Vector, Quaternion, Matrix, noise
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
CUTS=[0,84,156,220,308,382,444,502,571,640,734,770]   # first frame of each shot at 24 fps, then the end
ap=argparse.ArgumentParser(); ap.add_argument('shot',type=int); ap.add_argument('--frames'); ap.add_argument('--pct',type=int,default=50); ap.add_argument('--spp',type=int,default=26); ap.add_argument('--out',default='renders/film'); A=ap.parse_args()
SH=A.shot; LEN=CUTS[SH]-CUTS[SH-1]; HELMET=SH in(1,2,5,7,10,11); DUMMY=SH in(4,6); CUTAWAY=SH==6; MAN=SH not in(3,9); OUT_=SH in(2,3,8,9,10)
R=os.path.dirname(os.path.abspath(__file__))+'/'
bpy.ops.wm.open_mainfile(filepath=R+('assets/man2.blend' if SH==8 else 'assets/man.blend')); S=bpy.context.scene; D=bpy.data.objects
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
    if SH!=8:
        for x in m.node_tree.nodes:
            if x.type=='TEX_IMAGE' and 'diffuse' in x.image.name: im_=bpy.data.images.load(R+'assets/shirt.png'); im_.name='shirt_diffuse'; x.image=im_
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
for i in rng.choice(len(cand),(60000 if HELMET else 120000) if MAN and not DUMMY else 50,p=ar/ar.sum()):
    f=cand[i]; a,b_=rng.random(2); a,b_=(a,b_) if a+b_<1 else (1-a,1-b_); t3=(f[0],f[1],f[2]) if len(f)==3 or rng.random()<.5 else (f[0],f[2],f[3])
    r=V[t3[0]]*(1-a-b_)+V[t3[1]]*a+V[t3[2]]*b_; dep=hz-r.z; az=math.degrees(math.atan2(abs(r.x),-(r.y-C.y))); edge=np.interp(az,azs,lim)-dep
    if edge<.005*rng.random()-.006*noise.noise(r*260) or (edge<.012 and rng.random()>.3+edge*58): continue
    k=sstep(.03,.095,dep); ln=mixf(.040,.007 if HELMET else .021,k)*rng.uniform(.6,1.15); front=max(0,1-az/60)*(1-k)
    clump=noise.noise_vector(r*48)*.9+noise.noise_vector(r*130)*.35; fl0=(r-crown); fl0.z*=.5; fl0.normalize(); fl0=(fl0*(1-.55*front)+Vector((1.15*front+.3*(1-k),-.1,-.6*k))+clump*(1-.6*k)).normalized()
    p=r.copy(); line=[p.copy()]; st=ln/(K-1); frizz=Vector(rng.normal(0,.12,3))
    for j in range(1,K):
        _,nn,_,_=tree.find_nearest(p); q=(fl0-nn*fl0.dot(nn)).normalized(); p=p+(q+frizz+nn*(1.15-j*.25)*(1-.4*k)+Vector((0,0,-.06*j))).normalized()*st; loc,nn,_,_=tree.find_nearest(p); mn=.001+.005*(1-k)*rng.random(); dd=(p-loc).dot(nn)
        if dd<mn: p=loc+nn*mn
        # under the helmet lining the hair is pressed flat
        if HELMET and dd>.007 and p.z>hz-.062: p=loc+nn*.007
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
IMP=shell(0 if CUTAWAY else 14,RT*.955); IMPN=(IMP-HC); IMPN=Vector((IMPN.x/RX**2,IMPN.y/RY**2,IMPN.z/RT**2)).normalized()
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


# ================= per-shot visibility =================
H=Vector((0,C.y,C.z)); hz_=hz
hide=lambda *os_: [setattr(o,'hide_render',True) for o in os_]
people=[h]+[D[x] for x in('eyes','teeth','tongue','brows','lashes','suit')]+[hair]
if not HELMET: hide(*[o for o in heads if o is not hair])
if not MAN: hide(*people)
if DUMMY:
    for md in h.modifiers:
        if md.type=='MASK' and md.name!='Hide helpers': md.show_render=md.show_viewport=False
    hide(D['eyes'],D['teeth'],D['tongue'],D['brows'],D['lashes'],D['suit'],hair)
    dum,nt,b,n,L=mat('dummy'); tc=n('ShaderNodeTexCoord'); sx=n('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0])
    def MM(op,a,b2=0.,c3=None):
        x=n('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((a,b2)+((c3,) if c3 is not None else ())):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L(v,x.inputs[i])
        return x.outputs[0]
    dy=MM('SUBTRACT',sx.outputs[1],C.y+.012); dz_=MM('SUBTRACT',sx.outputs[2],C.z+.03); rr=MM('SQRT',MM('ADD',MM('MULTIPLY',dy,dy),MM('MULTIPLY',dz_,dz_))); inn=MM('LESS_THAN',rr,.023); q_=MM('GREATER_THAN',MM('MULTIPLY',dy,dz_),0.); side=MM('GREATER_THAN',MM('ABSOLUTE',sx.outputs[0]),.045); rg=MM('MULTIPLY',MM('LESS_THAN',rr,.026),MM('GREATER_THAN',rr,.023)); blk=MM('MULTIPLY',MM('MAXIMUM',MM('MULTIPLY',inn,q_),rg),side)
    mx=n('ShaderNodeMix'); mx.data_type='RGBA'; L(blk,mx.inputs[0]); mx.inputs[6].default_value=(.66,.33,.035,1); mx.inputs[7].default_value=(.01,.01,.011,1); L(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Scale'].default_value=.004
    bump(n,L,b,tex(n,L,tc,'ShaderNodeTexNoise',260,3).outputs[0],.12,.0006)
    if SH==4:
        loc,nn,_,_=tree.ray_cast(Vector((0,C.y-.022,hz+.3)),Vector((0,0,-1))); IMP,IMPN=loc,nn.normalized()
        vd=n('ShaderNodeVectorMath'); vd.operation='DISTANCE'; L(tc.outputs['Object'],vd.inputs[0]); vd.inputs[1].default_value=IMP; vs=n('ShaderNodeValue'); vr=n('ShaderNodeValue'); vp=n('ShaderNodeValue'); cg=rng_(n,L,vd.outputs['Value'],1,0,.0,.016); b.inputs['Emission Color'].default_value=(1,.03,.02,1); L(MM('MULTIPLY',MM('POWER',cg,1.6),vs.outputs[0]),b.inputs['Emission Strength'])
    h.data.materials.clear(); h.data.materials.append(dum)
if CUTAWAY: # helmet sliced down the middle; the half towards the camera is gone
    hide(*heads); AMP=.011; layers={}; vs=n('ShaderNodeValue'); vs.label='heat'
    def half(name,oa,ob,T,m,wa,wb,NA=120,NV=90,drop=0.):
        bm=bmesh.new(); W=bm.verts.layers.float.new('w'); idx={}
        def P(i,j,k):
            if (i,j,k) in idx: return idx[i,j,k]
            az=180*i/NA; lo=low(az)+drop; ph1=math.pi/2-math.asin(max(-1,min(1,lo/(RT if lo>0 else RB)))); ph=max(.0002,ph1*j/NV); z=math.cos(ph)*(RT if math.cos(ph)>0 else RB); v=bm.verts.new(shell(az,z,mixf(oa,ob,k/T))); v[W]=mixf(wa,wb,k/T); idx[i,j,k]=v; return v
        def q(a,b_,c,d,s=True): f=bm.faces.new((a,b_,c,d)); f.smooth=s
        for j in range(NV):
            for i in range(NA): q(P(i,j,0),P(i,j+1,0),P(i+1,j+1,0),P(i+1,j,0)); q(P(i,j,T),P(i+1,j,T),P(i+1,j+1,T),P(i,j+1,T))
            for k in range(T):
                for i in(0,NA): q(P(i,j,k),P(i,j,k+1),P(i,j+1,k+1),P(i,j+1,k),False)
        for i in range(NA):
            for k in range(T): q(P(i,NV,k),P(i,NV,k+1),P(i+1,NV,k+1),P(i+1,NV,k),False)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me_=bpy.data.meshes.new(name); w_=[v[W] for v in bm.verts]; bm.to_mesh(me_); bm.free(); me_.materials.append(m); o=D.new(name,me_); S.collection.objects.link(o); o.shape_key_add(name='Basis'); k_=o.shape_key_add(name='hit')
        for v,kp,ww in zip(me_.vertices,k_.data,w_): kp.co=v.co-IMPN*AMP*math.exp(-((v.co-IMP).length/.036)**2)*ww
        layers[name]=o; return o
    eps,nt,b,n,L=mat('eps'); tc=n('ShaderNodeTexCoord'); vo=tex(n,L,tc,'ShaderNodeTexVoronoi',330); c=rng_(n,L,vo.outputs[0],1.,.62,.15,.75); rgb=n('ShaderNodeCombineColor'); [L(c,rgb.inputs[i]) for i in range(3)]; L(mul(n,L,rgb.outputs[0],(.86,.86,.84,1)),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8; bump(n,L,b,vo.outputs[0],.7,.0016)
    vd=n('ShaderNodeVectorMath'); vd.operation='DISTANCE'; L(tc.outputs['Object'],vd.inputs[0]); vd.inputs[1].default_value=IMP; vs=n('ShaderNodeValue'); x=n('ShaderNodeMath'); x.operation='MULTIPLY'; L(rng_(n,L,vd.outputs['Value'],1,0,.006,.058),x.inputs[0]); L(vs.outputs[0],x.inputs[1]); b.inputs['Emission Color'].default_value=(1,.05,.03,1); L(x.outputs[0],b.inputs['Emission Strength'])
    half('c_shell',0,-.0055,2,paint,1,1); half('c_eps',-.0055,-.0285,8,eps,1,.06); half('c_pad',-.0285,-.037,2,foam,.06,0,drop=.003)

# ================= orchard: trees, leaves, ground =================
def box_mat(name,tx,scale,bs=.6,tint=(1,1,1,1)):
    m,nt,b,n,L=mat(name); tc=n('ShaderNodeTexCoord'); mp=n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L(tc.outputs['Object'],mp.inputs[0]); o={}
    for k in('Diffuse','nor_gl','Rough'):
        i=n('ShaderNodeTexImage'); i.image=bpy.data.images.load(R+'assets/ph/%s_%s.jpg'%(tx,k)); i.projection='BOX'; i.projection_blend=.25; L(mp.outputs[0],i.inputs[0]); o[k]=i
        if k!='Diffuse': i.image.colorspace_settings.name='Non-Color'
    L(mul(n,L,o['Diffuse'].outputs[0],tint),b.inputs['Base Color']); L(o['Rough'].outputs[0],b.inputs['Roughness']); sp_=n('ShaderNodeSeparateColor'); L(o['nor_gl'].outputs[0],sp_.inputs[0]); bw=n('ShaderNodeRGBToBW'); L(o['Diffuse'].outputs[0],bw.inputs[0]); bump(n,L,b,bw.outputs[0],bs,.012); return m
leafm=None
def leaf_material():
    global leafm
    if leafm: return leafm
    leafm,nt,b,n,L=mat('leaf'); ge=n('ShaderNodeNewGeometry'); ri=n('ShaderNodeAttribute'); ri.attribute_name='tone'; cr=n('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.018,.05,.008,1); cr.color_ramp.elements[1].color=(.10,.17,.025,1); L(ri.outputs['Fac'],cr.inputs[0]); mx=n('ShaderNodeMix'); mx.data_type='RGBA'; L(ge.outputs['Backfacing'],mx.inputs[0]); L(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.17,.12,.045,1); L(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.33
    tr=n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.20,.34,.04,1); ad=n('ShaderNodeMixShader'); ad.inputs[0].default_value=.28; L(b.outputs[0],ad.inputs[1]); L(tr.outputs[0],ad.inputs[2]); L(ad.outputs[0],next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL').inputs[0]); return leafm
LP=[(0,0),(.12,.10),(.3,.165),(.5,.18),(.7,.145),(.86,.07),(1,0)]
def leaves(name,items): # items: (position, direction, length, tone)
    vs_=[];fs=[];tn=[]
    for p,d,ln,tone in items:
        d=d.normalized(); sd_=d.cross(Vector((random.gauss(0,.25),random.gauss(0,.25),1))).normalized(); up=sd_.cross(d); b0=len(vs_)
        for t,w_ in LP:
            c=p+d*t*ln-Vector((0,0,1))*ln*.22*t*t; fold=up*w_*ln*.35
            for s in(-1,0,1): vs_.append(c+sd_*s*w_*ln+(fold if s else Vector())); tn.append(tone)
        for i in range(len(LP)-1):
            for s in(0,1): a=b0+i*3+s; fs.append((a,a+1,a+4,a+3))
    m=bpy.data.meshes.new(name); m.from_pydata(vs_,[],fs); at_=m.attributes.new('tone','FLOAT','POINT'); at_.data.foreach_set('value',np.array(tn,np.float32)); m.polygons.foreach_set('use_smooth',[True]*len(fs)); m.materials.append(leaf_material()); o=D.new(name,m); S.collection.objects.link(o); return o
def limb(name,pts_,rad_,m,res=10):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=res; c.use_fill_caps=True; s=c.splines.new('NURBS'); s.points.add(len(pts_)-1); s.use_endpoint_u=True; s.order_u=3; s.resolution_u=12
    for q,p,r_ in zip(s.points,pts_,rad_): q.co=(*p,1); q.radius=r_
    c.materials.append(m); o=D.new(name,c); S.collection.objects.link(o); return o
def twigs(path,nt_,lnr,leafl,out): # leafy twigs along a limb
    for _ in range(nt_):
        t=random.uniform(.2,1); i=min(len(path)-2,int(t*(len(path)-1))); u_=t*(len(path)-1)-i; p=path[i].lerp(path[i+1],u_); ax=(path[i+1]-path[i]).normalized(); d=(ax*.6+Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(.1,.5)))).normalized(); L_=random.uniform(*lnr)
        for k in range(9): q=p+d*L_*(k+1)/9-Vector((0,0,.12*L_*((k+1)/9)**2)); s=1 if k%2 else -1; sd_=d.cross(Vector((0,0,1))).normalized(); out.append((q,d*.55+sd_*s+Vector((0,0,random.uniform(-.5,.1))),leafl*random.uniform(.75,1.2),random.random()))
def extra_durian(p,sc=1.,seed=0):
    o=D.new('dx',dm); S.collection.objects.link(o); st_=D.new('dxs',stc); S.collection.objects.link(st_); st_.parent=o; o.location=p; o.scale=(sc,)*3; r_=random.Random(seed); o.rotation_euler=(r_.uniform(-.15,.15),r_.uniform(-.15,.15),r_.uniform(0,6)); return o
def tree_(x,y,height=12.,r0=.2,seed=1,nb=22,z0=3.5,fruit=10,tw=16):
    random.seed(seed); bark=bpy.data.materials.get('treebark') or box_mat('treebark','japanese_camphor_bark',1.1,.9,(.62,.56,.48,1)); tr=[Vector((x+random.gauss(0,.03)*i,y+random.gauss(0,.03)*i,height*i/8)) for i in range(9)]; obs=[limb('trunk',tr,[r0*(1.35 if i==0 else 1-.07*i) for i in range(9)],bark,16)]; lv=[]
    for b_ in range(nb):
        z=z0+(height-z0)*b_/nb; a=b_*2.4+random.random(); ln=(2.9-1.6*b_/nb)*random.uniform(.8,1.15); base=Vector((x,y,z)); d=Vector((math.cos(a),math.sin(a),.25)); pa=[base+d*ln*t+Vector((random.gauss(0,.05),random.gauss(0,.05),-.25*t*t*ln)) for t in(0,.25,.5,.75,1)]; obs.append(limb('br',pa,[.05,.042,.034,.022,.008],bark,5)); twigs(pa,tw,(.35,.7),.15,lv)
        if b_<fruit: q=pa[1].lerp(pa[2],random.random()); obs.append(extra_durian(q-Vector((0,0,.22)),random.uniform(.8,1.1),b_))
    obs.append(leaves('leaves',lv)); return obs
world=[]
def imp(name,loc,rotz,sc):
    k=set(D); bpy.ops.import_scene.gltf(filepath=R+'assets/ph/%s/%s.gltf'%(name,name)); new=[o for o in D if o not in k]; e=D.new('e',None); S.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,rotz); e.scale=(sc,)*3; world.append(e); return new
random.seed(9)
if SH==2:
    bark=box_mat('treebark','japanese_camphor_bark',2.2,1.,(.62,.56,.48,1)); LIFT=10.35  # durian centre hangs ten metres above the man's helmet
    Bz=LIFT+H.z+.27; pa=[Vector((x_,.05*math.sin(x_*3),Bz+.045+.03*math.sin(x_*2.2))) for x_ in(-1.6,-.9,-.3,.3,.9,1.6)]; limb('bough',pa,[.075,.07,.062,.055,.048,.04],bark,14); lv=[]; twigs(pa,26,(.25,.55),.145,lv); twigs([p+Vector((0,.9,.25)) for p in pa],30,(.3,.7),.15,lv); leaves('leaves',[l for l in lv if not((l[0].xy-Vector((0,-.25))).length<.27 and l[0].z<Bz)])
    hang=D.new('hang',stc.copy()); S.collection.objects.link(hang); ps=hang.data.splines[0].points
    for q,c in zip(ps,((.016,.004,.178),(.02,.01,.20),(.015,.02,.23),(.01,.03,.26),(0,.04,.30))): q.co=(*c,1); q.radius=1.2
    hang.location=(0,C.y,LIFT+H.z); extra_durian(Vector((.62,.28,LIFT+H.z+.02)),.9,3); extra_durian(Vector((-.75,.5,LIFT+H.z-.03)),.82,5)
if SH==3: world_tree=tree_(.25,.95,13,.21,4,16,2.2,9,13)
if SH==8:
    imp('tree_small_02',(-2.6,-5.5,-.05),.6,1.5); imp('tree_small_02',(3.0,-9.,-.05),2.2,1.7); lv=[]; bark=box_mat('treebark','japanese_camphor_bark',2.2,1.,(.62,.56,.48,1)); pa=[Vector((x_,-.95,2.06+.05*math.sin(3*x_)-.06*x_)) for x_ in(-1.2,-.6,0,.6,1.2)]; limb('bough',pa,[.05,.045,.04,.03,.02],bark); twigs(pa,26,(.2,.42),.13,lv); leaves('leaves',lv); extra_durian(Vector((-.20,-.95,1.84)),.95,2); extra_durian(Vector((.42,-1.0,1.80)),.85,6)
if SH==9:
    pl=bpy.data.lights.new('fill','AREA'); pl.size=1.2; pl.energy=130; pl.color=(1,.95,.85); po=D.new('fill',pl); S.collection.objects.link(po); po.location=(-.5,-.9,-.5); po.rotation_euler=(math.pi+.15,0,0)
    world_tree=tree_(.5,.55,11,.2,6,30,3.2,0,22); [extra_durian(Vector(p),1.,i) for i,p in enumerate([(-.95,.75,5.1),(.75,-.85,5.6),(-.75,-1.1,6.3),(1.1,.2,5.2)])]
if SH==10: imp('tree_small_02',(-1.9,4.2,-.05),.6,1.4); imp('tree_small_02',(2.5,6.4,-.05),2.2,1.6); imp('tree_small_02',(-3.6,9.5,-.05),4.,1.7)
if SH in(2,3):
    bpy.ops.mesh.primitive_plane_add(size=60 if SH==2 else 900); gp=bpy.context.object; gp.data.materials.append(box_mat('ground','leafy_grass',.45,.9,(.36,.52,.20,1) if SH==2 else (.20,.32,.11,1)))
    gm_=gp.data.materials[0]; nt=gm_.node_tree; n=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket; tc=n('ShaderNodeTexCoord'); pn=tex(n,L,tc,'ShaderNodeTexNoise',.9,7); mx=n('ShaderNodeMix'); mx.data_type='RGBA'; L(rng_(n,L,pn.outputs[0],0,1,.48,.60),mx.inputs[0]); L(src,mx.inputs[6]); L(mul(n,L,src,(1.5,.72,.95,1)),mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color'])
    lv=[]
    for i in range(2600): x_,y_=random.gauss(0,2.6),random.gauss(0,2.6); lv.append((Vector((x_,y_,.02)),Vector((random.gauss(0,1),random.gauss(0,1),.15)),random.uniform(.10,.17),random.random()))
    fl_=leaves('fallen',lv); dl,nt,b,n,L=mat('dryleaf'); at_=n('ShaderNodeAttribute'); at_.attribute_name='tone'; cr=n('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.10,.045,.015,1); cr.color_ramp.elements[1].color=(.30,.17,.06,1); L(at_.outputs['Fac'],cr.inputs[0]); L(cr.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7; fl_.data.materials.clear(); fl_.data.materials.append(dl)

# ================= light and sky =================
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; n=nt.nodes.new; L=nt.links.new; out=next(x for x in nt.nodes if x.type=='OUTPUT_WORLD'); bg=next(x for x in nt.nodes if x.type=='BACKGROUND'); en=n('ShaderNodeTexEnvironment'); L(en.outputs[0],bg.inputs[0])
def area(loc,size,pw,col): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; o=D.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(H-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
if OUT_:
    en.image=bpy.data.images.load(R+'assets/ph/shady_patch.hdr'); tc=n('ShaderNodeTexCoord'); mp=n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians({2:20,3:20,8:150,9:0,10:20}[SH])); L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],en.inputs[0]); bg.inputs[1].default_value=1.0
    l=bpy.data.lights.new('sun','SUN'); l.energy=3.2; l.angle=.02; l.color=(1,.93,.82); o=D.new('sun',l); S.collection.objects.link(o); o.rotation_euler={8:(-.75,.35,0),9:(.3,.3,0)}.get(SH,(.75,-.55,0))
    if MAN and SH==10: area((-1.2,-1.7,H.z+.8),.9,22,(1,.96,.9))
else:
    en.image=bpy.data.images.load(R+'assets/studio.hdr'); bg.inputs[1].default_value=.5; sky=n('ShaderNodeBackground'); tc=n('ShaderNodeTexCoord'); sx=n('ShaderNodeSeparateXYZ'); cr=n('ShaderNodeValToRGB'); L(tc.outputs['Window'],sx.inputs[0]); L(sx.outputs['Y'],cr.inputs[0]); cr.color_ramp.elements[0].color=(.40,.64,.90,1); cr.color_ramp.elements[1].color=(.045,.18,.52,1); L(cr.outputs[0],sky.inputs[0])
    ms=n('ShaderNodeMixShader'); lp=n('ShaderNodeLightPath'); L(lp.outputs['Is Camera Ray'],ms.inputs[0]); L(bg.outputs[0],ms.inputs[1]); L(sky.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs[0])
    area((-1.3,-1.6,H.z+1.0),.5,46,(1,.95,.88)); area((1.5,.9,H.z+.7),.5,40,(.75,.87,1)); area((-1.4,1.1,H.z+.6),.4,24,(1,.9,.8))
cam=bpy.data.cameras.new('c'); co=D.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.dof.use_dof=True; cam.clip_start=.01; cam.clip_end=300

# ================= animation helpers =================
FACE={'eye_LR_closure':0,'eye_LR_opened_up':0,'eyebrows_LR_up':0,'eyebrows_LR_inner_up':0,'eyebrows_LR_down':0,'mouth_open':0,'mouth_retraction':0,'mouth_corner_puller':0,'nose_compression':0}
def turn(bone,*rs):
    p=rig.pose.bones[bone]; p.rotation_mode='QUATERNION'; q=Quaternion(); m=p.bone.matrix_local.to_3x3().inverted()
    for ax,dg_ in rs: q=Quaternion(m@Vector(ax),math.radians(dg_))@q
    p.rotation_quaternion=q; p.keyframe_insert('rotation_quaternion')
def man(pit=0,yaw=0,rol=0,ey=0,ex=0,cl=0,wide=0,up=0,inner=0,down=0,op=0,ret=0,sm=0,nose=0,loc=(0,0,0),arm=(0,0),elbow=0):
    rig.location=loc; rig.keyframe_insert('location')
    for b_,k in(('neck01',.25),('neck02',.2),('neck03',.2),('head',.35)): turn(b_,((1,0,0),pit*k),((0,0,1),yaw*k),((0,1,0),rol*k))
    for e_ in('eye.L','eye.R'): turn(e_,((1,0,0),ey),((0,0,1),ex))
    for sd_,s,a_ in(('L',1,arm[0]),('R',-1,arm[1])): turn('upperarm01.'+sd_,((0,1,0),s*(50 if SH in(8,10) else 40)),((1,0,0),a_)); turn('lowerarm01.'+sd_,((1,0,0),-elbow))
    F_=dict(eye_LR_closure=cl,eye_LR_opened_up=wide*(1-cl),eyebrows_LR_up=up,eyebrows_LR_inner_up=inner,eyebrows_LR_down=down,mouth_open=op,mouth_retraction=ret,mouth_corner_puller=sm,nose_compression=nose)
    for o in (h,D['teeth'],D['tongue'],D['brows'],D['lashes']):
        for n_,v in F_.items():
            n_=n_.replace('_','-')
            for nm in ([n_.replace('LR',s) for s in('left','right')] if 'LR' in n_ else [n_]):
                kb=o.data.shape_keys.key_blocks.get('X-'+nm)
                if kb: kb.value=v; kb.keyframe_insert('value')
    bpy.context.view_layer.update()
    return rig.matrix_world@rig.pose.bones['head'].matrix@rig.data.bones['head'].matrix_local.inverted()
def put(o,loc=None,q=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location')
    if q is not None: o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; o.keyframe_insert('rotation_quaternion')
def val(v,x): v.outputs[0].default_value=x; v.outputs[0].keyframe_insert('default_value')
def view(pos,aim,lens,foc,stop=6.3,roll=0):
    pos,aim,foc=Vector(pos),Vector(aim),Vector(foc); d=(aim-pos).normalized(); q=(aim-pos).to_track_quat('-Z','Y'); q=q@Quaternion((0,0,1),math.radians(roll)); last=getattr(view,'q',None)
    if last and last.dot(q)<0: q=-q
    view.q=q.copy(); put(co,pos,q); cam.lens=lens; cam.keyframe_insert('lens'); cam.dof.focus_distance=max(.02,(foc-pos).dot(d)); cam.dof.keyframe_insert('focus_distance'); cam.dof.aperture_fstop=stop
LAB={}
def label(f,name,p): v=world_to_camera_view(S,co,Vector(p)); LAB.setdefault(str(f),{})[name]=[round(v.x*1080,1),round((1-v.y)*1920,1)]
hide(*[c_[0] for c_ in chips])
SPIN=Vector((.3,1,.2)).normalized()
def rest_on(Mh_,q,gap,sink=.0022): ip=Mh_@IMP; nr=(Mh_.to_3x3()@IMPN).normalized(); return ip+nr*(reach(q,nr)-sink+gap),ip,nr
AWE=lambda a:dict(wide=.9*a,up=.72*a,inner=.45*a,op=.58*a)

# ================= the eleven shots (f = local frame) =================
def s1(f):
    a=kf(f,(4,0),(20,1)); Mh_=man(pit=kf(f,(0,-6),(16,-13),(42,-13),(44,-30),(83,-34)),ey=kf(f,(0,-4),(12,-15),(42,-15),(43,-23)),**AWE(a))
    gap=kf(f,(0,.245),(12,.165)) if f<12 else (.165-.0022*(f-12) if f<42 else max(.012,.20-.0038*(f-42)-.00002*(f-42)**2)); q=Quaternion(SPIN,-.5+.017*f)@rot; c,ip,nr=rest_on(Mh_,q,gap); put(du,c,q)
    if f<42: u=f/42; aim=H+Vector((.0,0,.055-.01*u)); view(aim+Vector((.38,-1.80+.16*u,-.10)),aim,84,H+Vector((0,-.11,-.01)))
    else: u=(f-42)/42; aim=H+Vector((.01,-.045,.05)); view(H+Vector((.20-.07*u,-.52+.05*u,.86-.05*u)),aim,47,H+Vector((0,-.10,.02)),9)
def s2(f):
    if f<40:
        sw=math.sin(f*.11)*.03; q=Quaternion((0,1,0),sw)@Quaternion((0,0,1),.6); man(); fall=.5*.0045*max(0,f-31)**2*.6; put(du,Vector((0,C.y,H.z+LIFT-fall)),Quaternion() if 0 else Quaternion((0,0,1),.0)@Quaternion((0,1,0),sw*.3)); aim=Vector((.0,C.y,H.z+LIFT+.045)); u=f/40; view(aim+Vector((-.30+.1*u,-1.28+.12*u,-.16)),aim,62,(0,C.y-.08,H.z+LIFT),5); label(f,'fruit',(.10,C.y,H.z+LIFT))
    else:
        t=(f-40); Mh_=man(pit=-26,ey=-10,**AWE(1)); d=.5*9.81*((t+5)/24*.92)**2; z=max(H.z+.3,H.z+LIFT-d); put(du,Vector((0,C.y,z)),Quaternion((.6,.8,0),.05*t)); pos=Vector((-.16,C.y-.62,H.z+LIFT+1.25-.25*t/32)); view(pos,(.02,C.y+.10,H.z),44,(0,C.y,max(z,H.z+5)),11)
        for m_ in range(11): label(f,'m%d'%m_,(.62,C.y,H.z+.15+m_))
        label(f,'fruit',(0,C.y,z))
def s3(f):
    T=LEN-4; y=10.2*min(1,f/T)**2; z=12.1-y; c=Vector((0,0,z)); q=Quaternion(SPIN,.05*f)@rot; put(du,c,q); u=f/LEN; aim=c+Vector((.02,0,.0)); view(aim+Vector((-.42+.12*u,-1.12,.30+.15*u)),aim,54,c+Vector((0,-.08,0)),4.5,roll=kf(f,(0,0),(LEN,5)))
def s4(f):
    Mh_=man(cl=1); tv=min(dm.vertices,key=lambda v:abs(v.co.normalized().z-.15)+abs(v.co.normalized().x-.8)*.5-v.co.length*8).co; nr=(Mh_.to_3x3()@IMPN).normalized(); q0=tv.normalized().rotation_difference(-nr); hit=32; gap=.0098*max(0,hit-f)+.0002*max(0,hit-f)**2; q=q0; ip=Mh_@IMP; pr=.0012*sstep(hit,hit+3,f); put(du,ip-(q@tv)+nr*(gap-pr),q)
    t=f-hit; val(vs,kf(t,(-1,0),(2,9),(12,5.5),(24,8),(36,5.5),(50,8))); u=sstep(hit-6,hit+34,f); aim=(H+Vector((0,-.01,.12))).lerp(ip+nr*.012,u); view(aim+Vector((-.62,-1.18,.10)).lerp(Vector((-.30,-.56,.10)),u),aim,62,ip+Vector((-.03,-.06,-.03)).lerp(Vector((0,0,0)),u),7); label(f,'dot',ip)
def s5(f):
    HIT_=22; t=f-HIT_; dz=-kf(t,(0,0),(4,.026),(22,.008),(52,0)); w_=kf(f,(4,0),(12,1)); cl=kf(t,(-5,0),(0,1)); gr=kf(t,(-2,0),(4,1),(40,.8))
    Mh_=man(loc=(0,0,dz),pit=kf(t,(0,-12),(5,7),(26,-1),(52,-3)),yaw=kf(t,(0,0),(8,-3)),rol=kf(t,(0,0),(7,4),(50,2)),ey=-14*(1-cl),cl=cl,wide=.8*w_*(1-gr),up=.6*w_*(1-gr),down=.85*gr,op=.5*w_*(1-gr)+.12*gr,ret=.7*gr,nose=.8*gr)
    if t<=0: q=Quaternion(SPIN,.02*t)@rot; c,ip,nr=rest_on(Mh_,q,.034*-t)
    else: # rolls off over the crown: heavy, always touching until it drops away
        th=.0048*max(0,t-3)+.00040*max(0,t-3)**2; ax=Vector((.55,1,0)).normalized(); q=Quaternion(ax,th*2.3)@rot; ip=Mh_@IMP; nr=Quaternion(ax,th)@(Mh_.to_3x3()@IMPN).normalized(); Mi=Mh_.inverted(); hc_=Mh_@HC; d=Mi.to_3x3()@nr; rh=1/math.sqrt((d.x/RX)**2+(d.y/RY)**2+(d.z/(RT if d.z>0 else RB))**2); c=hc_+nr*(rh+reach(q,nr)-.002-.0016*kf(t,(0,0),(3,1),(8,0))); c=c+Vector((0,0,-1))*.00016*max(0,t-38)**2
    put(du,c,q); val(vr,max(0,t)*.0085); val(vp,t*.55); val(vs,kf(t,(-1,0),(2,2.8),(24,2.3),(44,0)))
    for i,(o,v0,ax_,sp_) in enumerate(chips):
        o.hide_render=t<0; o.keyframe_insert('hide_render'); tt=max(0,t)/24; put(o,ip+nr*.004+v0*1.7*tt/(1+.35*tt)+Vector((0,0,-.13*tt*tt)),Quaternion(ax_,sp_*tt))
    u=f/LEN; aim=H+Vector((.03,-.02,.012)); sh=.006*math.exp(-max(0,t)/5)*(t>=0); aim=aim+Vector((math.sin(f*2.7),0,math.cos(f*3.9)))*sh; view(aim+Vector((-.80+.18*u,-1.06-.07*u,.27)),aim,64,Mh_@IMP+Vector((-.03,-.06,-.03)))
def s6(f):
    Mh_=man(cl=1); cp=kf(f,(18,0),(25,1),(34,.93)); IP_=IMP-IMPN*AMP*cp
    for o in layers.values(): o.data.shape_keys.key_blocks['hit'].value=cp; o.data.shape_keys.key_blocks['hit'].keyframe_insert('value')
    val(vs,kf(f,(19,0),(25,1.25),(40,.9),(60,1.1))); val(vr,0); q=rot; put(du,IP_+IMPN*(reach(q,IMPN)-.004+kf(f,(0,.07),(18,0))),q); u=sstep(0,LEN,f); aim=(HC+Vector((0,-.005,.045))).lerp(HC+Vector((0,-.015,.085)),u); view(aim+Vector((-1.25,-.30,.13)).lerp(Vector((-.84,-.17,.10)),u),aim,62,HC+Vector((0,0,.1)),11)
    a=math.radians(-34); pt=lambda off,az_y,zz: shell(0 if az_y<0 else 180,zz,off); label(f,'shell',pt(-.002,1,.083)); label(f,'eps',pt(-.017,1,.045)); label(f,'pad',pt(-.033,1,.005))
def s7(f):
    op_=kf(f,(4,1),(9,0)); sm=kf(f,(10,0),(19,.95),(31,.95),(38,0)); wr=kf(f,(33,0),(42,1)); Mh_=man(pit=kf(f,(0,-1),(20,-3),(34,-3),(46,-9)),yaw=kf(f,(0,3),(20,-3),(34,-3),(42,0)),cl=max(op_,math.exp(-((f-27)/1.6)**2)),ey=kf(f,(33,0),(41,-15)),ex=kf(f,(10,-6),(18,5),(30,0)),sm=sm,op=.16*sm+.30*wr,wide=.35*sm+.8*wr,up=.25*sm+.3*wr,inner=.95*wr)
    q=Quaternion(SPIN,.02*f)@rot; c,_,_=rest_on(Mh_,q,kf(f,(36,.29),(LEN,.08))); put(du,c,q); u=f/LEN; aim=H+Vector((.005,0,-.012)); view(aim+Vector((-.18,-1.52+.10*u,-.03)),aim,78,H+Vector((0,-.11,-.01)))
def s8(f):
    st=f/24*2*math.pi*.85; Mh_=man(loc=(.006*math.sin(st),0,.007*abs(math.sin(st))),pit=kf(f,(14,2),(50,-20)),yaw=kf(f,(0,8),(40,-6)),arm=(5*math.sin(st),-5*math.sin(st)),elbow=8); put(du,Vector((0,0,-50)),rot)
    for e in world: put(e,Vector(e.get('l0') or e.location)+Vector((0,.004*f,0)) if 0 else e.location)
    u=f/LEN; aim=H+Vector((.02,0,.04)); view(aim+Vector((.62-.15*u,1.95-.15*u,-.05)),aim,58,H+Vector((0,.08,0)),3.2)
def s9(f):
    t=max(0,f-20); z=4.9-.0029*t*t; z=max(.06,z); q=Quaternion(SPIN,.035*t)@rot; s_=1-sstep(0,30,t); c=Vector((.55*s_*(z/4.9)**.5*0+-.14*z/4.9,-.10*z/4.9,z)); put(du,c,q); view((0,0,0),(.05+.015*math.sin(f*.06),.06,3.),30,(0,0,max(z,.35)),8,roll=kf(f,(0,-4),(LEN,3))); label(f,'z',(0,0,z)); LAB[str(f)]['dist']=round(z,3)
def s10(f):
    st=f/24*2*math.pi*.9; bl=max(math.exp(-((f-30)/1.6)**2),math.exp(-((f-73)/2.)**2)); sm=kf(f,(60,.1),(72,.0),(82,.75)); Mh_=man(loc=(.010*math.sin(st),0,.014*abs(math.sin(st))),pit=kf(f,(0,1),(74,1),(76,3),(84,0)),yaw=2*math.sin(st*.5),rol=1.2*math.sin(st),cl=min(1,bl),sm=sm,op=.08*sm,up=kf(f,(70,0),(76,.5),(90,.35)),wide=.2,arm=(13*math.sin(st),-13*math.sin(st)),elbow=16)
    z=2.9-.5*9.81*.42*(max(0,f-60)/24)**2; put(du,Vector((.14,1.1,z)),Quaternion(SPIN,.08*f)@rot)
    for e in world:
        if 'l' not in e: e['l']=list(e.location)
        put(e,Vector(e['l'])+Vector((0,.022*f,0)))
    u=f/LEN; aim=H+Vector((.03,0,-.155)); view(aim+Vector((.28,-2.05,.02+.004*math.sin(st*2))),aim,66,H+Vector((0,-.11,0)),3.2)
def s11(f):
    Mh_=man(pit=kf(f,(0,0),(8,3),(18,-1)),rol=kf(f,(0,0),(12,5)),yaw=-3,up=kf(f,(4,0),(8,1),(12,.15),(16,1),(36,.8)),wide=.25,sm=kf(f,(0,.3),(14,1)),op=.1,cl=math.exp(-((f-24)/1.5)**2),ex=-2); put(du,Vector((0,0,-50)),rot); u=f/LEN; aim=H+Vector((0,0,-.035)); view(aim+Vector((-.12,-1.50+.12*u,0)),aim,82,H+Vector((0,-.11,-.01)))
POSE=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11][SH-1]; SPLIT={1:[42],2:[40]}.get(SH,[])   # camera cuts inside a shot: no motion blur across them

rig.data.pose_position='POSE'; fr=[]
for p in (A.frames or '0-%d'%(LEN-1)).split(','): a,_,b_=p.partition('-'); fr+=range(int(a),int(b_ or a)+1)
os.makedirs(R+A.out,exist_ok=True)
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.samples=A.spp; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.025; cy.max_bounces=6; cy.transparent_max_bounces=12; cy.seed=7; cy.sample_clamp_indirect=4; S.render.use_persistent_data=True
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=A.pct; S.render.fps=24; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.motion_blur_shutter=.45
for g in sorted({g for f in fr for g in(f-1,f,f+1) if g>=-1}): S.frame_set(g+10); POSE(g)
for a in bpy.data.actions:
    for ly in a.layers:
        for st_ in ly.strips:
            for cb in st_.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR' if fc.data_path!='hide_render' else 'CONSTANT'
S.frame_start,S.frame_end=1,400; LAB={}
for f in fr:
    name=R+A.out+'/s%02d_%04d.png'%(SH,f)
    if os.path.exists(name) and not A.frames: continue
    t=time.time(); S.render.use_motion_blur=not any(f in(c-1,c) for c in SPLIT); S.render.filepath=name; S.frame_set(f+10); bpy.ops.render.render(write_still=True); print('FRAME',SH,f,'%.1fs'%(time.time()-t),flush=True)
if SH in(2,4,6,9):
    for f in range(LEN): S.frame_set(f+10); POSE(f); bpy.context.view_layer.update(); POSE(f)
    json.dump(LAB,open(R+A.out+'/s%02d_labels.json'%SH,'w'))
