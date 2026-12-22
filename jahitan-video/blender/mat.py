"""Pak Mat, human version: groom, singlet, light, render helpers (Blender/Cycles)."""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.kdtree import KDTree
R=random.Random(5)
def load(p='mat.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(p))
    for o in list(bpy.data.objects):
        if 't-shirt' in o.name: bpy.data.objects.remove(o)
    return bpy.data.objects['Human'], bpy.data.objects['Human.rig']
def key_reset(b):
    for k in b.data.shape_keys.key_blocks:
        if not k.name.startswith('$') and k.name!='Basis': k.value=0
def rest_coords(b): # shape without expression or pose
    ks=b.data.shape_keys.key_blocks; n=len(b.data.vertices); base=np.empty(n*3); ks[0].data.foreach_get('co',base); out=base.copy(); t=np.empty(n*3)
    for k in ks[1:]:
        if k.name.startswith('$') and k.value: k.data.foreach_get('co',t); out+=(t-base)*k.value
    return out.reshape(-1,3)
class Groom:
    """strands remember a face and barycentric spot, so they follow pose and expression"""
    def __init__(s,b,rest):
        s.b=b; s.rest=rest; me=b.data; body=b.vertex_groups['body'].index
        inb=[any(g.group==body for g in v.groups) for v in me.vertices]; mats=[m.name.split('.')[-1] for m in me.materials]
        s.tri=[]; s.tm=[]
        for p in me.polygons:
            vs=list(p.vertices)
            if not all(inb[i] for i in vs): continue
            for k in range(1,len(vs)-1): s.tri.append((vs[0],vs[k],vs[k+1])); s.tm.append(mats[p.material_index] if p.material_index<len(mats) else '')
        s.tri=np.array(s.tri); s.tm=np.array(s.tm); T=rest[s.tri]; s.cen=T.mean(1); c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); s.area=np.linalg.norm(c,axis=1)/2; s.nor=c/np.maximum(np.linalg.norm(c,axis=1),1e-12)[:,None]
        ey=bpy.data.objects['Human.high-poly']; e=np.array([v.co for v in ey.data.vertices]); s.eye=np.array([0,e[:,1].min(),(e[:,2].min()+e[:,2].max())/2])
        L=s.cen[s.tm=='lips']; s.lip=np.array([0,L[:,1].min(),L[:,2].max()]); s.sets=[]
    def loc(s,p): return np.array([abs(p[0]),-(p[1]-s.eye[1]),p[2]-s.eye[2]]) # side, forward, up
    def scatter(s,name,n,box,fn,mat,r0,r1,pts=7):
        c=s.cen; sel=np.where((np.abs(c[:,0])<box[0])&(-(c[:,1]-s.eye[1])>box[1])&(-(c[:,1]-s.eye[1])<box[2])&(c[:,2]-s.eye[2]>box[3])&(c[:,2]-s.eye[2]<box[4])&(s.tm!='ears')&(s.tm!='lips'))[0]
        pr=s.area[sel]/s.area[sel].sum(); rng=np.random.default_rng(len(s.sets)+3); pick=rng.choice(sel,n,p=pr); uv=rng.random((n,2)); f=uv.sum(1)>1; uv[f]=1-uv[f]; S=[]
        for t,(u,v) in zip(pick,uv):
            T=s.rest[s.tri[t]]; p=T[0]*(1-u-v)+T[1]*u+T[2]*v; q=fn(s.loc(p),p,s.nor[t],rng)
            if q is None: continue
            S.append((t,u,v,np.array(q)))  # q: pts x 3 offsets in rest space
        s.sets.append((name,S,mat,r0,r1))
    def build(s,deformed):
        for name,S,mat,r0,r1 in s.sets:
            old=bpy.data.objects.get(name)
            if old: d=old.data; bpy.data.objects.remove(old); bpy.data.hair_curves.remove(d)
            ti=np.array([x[0] for x in S]); uv=np.array([[x[1],x[2]] for x in S]); Q=np.stack([x[3] for x in S]); npt=Q.shape[1]
            def fr(T): a=T[:,1]-T[:,0]; a=a/np.linalg.norm(a,axis=1)[:,None]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n=n/np.linalg.norm(n,axis=1)[:,None]; return np.stack([a,np.cross(n,a),n],2)
            T0=s.rest[s.tri[ti]]; T1=deformed[s.tri[ti]]; M=np.einsum('nij,nkj->nik',fr(T1),fr(T0)); w=np.stack([1-uv.sum(1),uv[:,0],uv[:,1]],1); o=np.einsum('nk,nkj->nj',w,T1); P=o[:,None]+np.einsum('nij,npj->npi',M,Q)
            cu=bpy.data.hair_curves.new(name); cu.add_curves([npt]*len(S)); cu.position_data.foreach_set('vector',P.astype('f').ravel()); at=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); at.data.foreach_set('value',np.tile(np.linspace(r0,r1,npt),len(S)).astype('f'))
            cu.materials.append(mat); o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
def hair_mat(name,mel,rough=.32,grey=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); h=N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'; h.inputs['Melanin'].default_value=mel; h.inputs['Melanin Redness'].default_value=.0; h.inputs['Roughness'].default_value=rough; h.inputs['Radial Roughness'].default_value=.4
    if grey: i=N.new('ShaderNodeHairInfo'); g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=grey; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=mel-.18; mu.inputs[2].default_value=.18; L.new(i.outputs['Random'],g.inputs[0]); L.new(g.outputs[0],mu.inputs[0]); L.new(mu.outputs[0],h.inputs['Melanin'])
    L.new(h.outputs[0],o.inputs[0]); return m
def groom(b,rest):
    G=Groom(b,rest); H=hair_mat('hair',1.0,.27,.10); B=hair_mat('brow',1.0,.4,.04)
    xs=[-.22,-.17,-.125,-.095,-.068,-.05,-.032,-.012,.03]; ys=[-.085,-.075,-.045,.018,-.004,.022,.050,.064,.068]
    line=lambda f:float(np.interp(f,xs,ys))
    def scalp(l,p,n,rng):
        d=l[2]-line(l[1])+.004*math.sin(p[0]*170)+.003*(rng.random()-.5)
        if d<0: return None
        top=np.clip((l[2]-.045)/.05,0,1); fade=np.clip(d/.016,0,1); L=(.008+.036*top**1.2)*(.35+.65*fade)*rng.uniform(.8,1.12)
        sweep=np.array([.50+.25*math.sin(p[0]*30), .62,.12]) # side parting, combed back
        sweep=sweep*top+np.array([0.15*np.sign(p[0]),.62,-.75])*(1-top); sweep-=n*sweep.dot(n); sweep/=np.linalg.norm(sweep)+1e-9; sweep=sweep+rng.normal(0,.11,3); lift=.75*top+.16
        q=[np.zeros(3)]; d0=n*(.55+lift*.6)+sweep*.45
        for i in range(1,8): u=i/7; dd=d0*(1-u)**1.2+sweep*(.35+u)+np.array([0,0,-.30])*u*top; dd/=np.linalg.norm(dd); q.append(q[-1]+dd*L/7)
        q=np.array(q); h=q@n; low=.0006+.0012*top; q+=np.outer(np.maximum(0,low-h)*(np.arange(8)>0),n); return q
    G.scatter('hair_scalp',52000,(.12,-.25,.04,-.09,.2),scalp,H,.000095,.000034)
    at=b.data.attributes.new('scalp','FLOAT','POINT'); at.data.foreach_set('value',np.array([float(np.clip((G.loc(q)[2]-line(G.loc(q)[1])+.004)/.012,0,1)) if abs(q[0])<.12 and q[2]>G.eye[2]-.09 else 0. for q in rest],'f'))
    def brow(l,p,n,rng):
        s=l[0]; 
        if not .0105<s<.056: return None
        c=.0215+.0075*math.sin((s-.010)/.046*2.3)-.003*(s-.01)/.046; w=.0072*(1-((s-.024)/.040)**2*.8)
        if abs(l[2]-c)>w*rng.uniform(.6,1): return None
        sg=np.sign(p[0]); d=np.array([sg*(.35+.75*min(1,(s-.01)/.02)),0,.75-1.35*(s-.01)/.046-(l[2]-c)/w*.45]); d-=n*d.dot(n); d/=np.linalg.norm(d); d+=rng.normal(0,.10,3); L=rng.uniform(.0055,.0085); return [ (d*u+n*(.22*u-.12*u*u))*L for u in np.linspace(0,1,5)]
    G.scatter('hair_brow',5200,(.06,-.05,.05,.008,.045),brow,B,.000066,.000014)
    lp=G.lip[2]-G.eye[2]
    def mous(l,p,n,rng):
        s=l[0]; h=l[2]-lp
        if s>.031 or not -.0055-.10*max(0,s-.02)<h<.0098-.17*s: return None
        if s<.004 and rng.random()<.75 or h>.004 and rng.random()<.45: return None
        d=np.array([np.sign(p[0])*(.35+22*s),0,-1.0]); d-=n*d.dot(n); d/=np.linalg.norm(d); d+=rng.normal(0,.12,3); L=rng.uniform(.0055,.0085)*(1-.35*s/.031); return [(d*u+n*(.42*u-.28*u*u))*L for u in np.linspace(0,1,5)]
    G.scatter('hair_mous',5200,(.034,-.06,.05,lp-.012,lp+.016),mous,B,.000052,.000018)
    def stub(l,p,n,rng):
        h=l[2]-lp
        if h>.012 or h<-.085 or (h>-.02 and l[0]<.03): return None
        if h>-.03+ (l[0]-.03)*1.1 : return None
        d=n*.7+np.array([0,0,-.6]); L=rng.uniform(.0008,.0019); return [d*L*u for u in (0,.5,1)]
    G.scatter('hair_stub',4200,(.075,-.11,.05,lp-.085,lp+.01),stub,B,.000036,.000026)
    return G
def singlet(b,rig,rest):
    """cut a tank top out of the body surface along smooth curves, keep the weights, add thickness"""
    me=b.data.copy(); o=bpy.data.objects.new('singlet',me); bpy.context.scene.collection.objects.link(o)
    for g in b.vertex_groups: o.vertex_groups.new(name=g.name)
    o.shape_key_clear(); me.vertices.foreach_set('co',rest.ravel()); body=b.vertex_groups['body'].index
    bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.verify(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if body not in v[dl]],context='VERTS')
    bones=rig.data.bones; sh=bones['upperarm01.L'].head_local; nk=bones['neck01'].head_local; pv=bones['spine05'].head_local
    z0=pv.z-.10; bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<z0-.08 or abs(v.co.x)>sh.x+.05 or v.co.z>nk.z+.08],context='VERTS')
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=.0)
    for _ in range(9): bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    def F(c): # >0 keep
        ax=abs(c.x); front=c.y<nk.y+.012
        neck=(nk.z-.105 if front else nk.z-.045)+ 11.0*max(0,ax-.018)**2+ 260*max(0,ax-.045)**3
        arm=sh.x-.052 + .035*max(0,(sh.z-.075-c.z)/.09)**2*2.2
        return min((neck-c.z), (arm-ax) if c.z>sh.z-.20 else 1., c.z-z0)
    val={v:F(v.co) for v in bm.verts}
    for e in [e for e in bm.edges if val[e.verts[0]]*val[e.verts[1]]<0]:
        a,c=e.verts; t=val[a]/(val[a]-val[c]); ne,nv=bmesh.utils.edge_split(e,a,t); val[nv]=0.
    for f in list(bm.faces):
        z=[v for v in f.verts if val.get(v)==0.]
        if len(z)==2 and any(val[v]>0 for v in f.verts) and any(val[v]<0 for v in f.verts):
            try: bmesh.utils.face_split(f,z[0],z[1])
            except Exception: pass
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(val[v] for v in f.verts)<0 or max(val[v] for v in f.verts)<=0],context='FACES')
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*.0065
    bm.to_mesh(me); bm.free(); me.materials.clear()
    for p in me.polygons: p.use_smooth=True
    at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array([v.co for v in me.vertices],'f').ravel())
    m=o.modifiers.new('arm','ARMATURE'); m.object=rig; s=o.modifiers.new('sub','SUBSURF'); s.levels=1; s.render_levels=2
    tx=bpy.data.textures.new('fold','CLOUDS'); tx.noise_scale=.075; d=o.modifiers.new('fold','DISPLACE'); d.texture=tx; d.strength=.011; d.mid_level=.42; so=o.modifiers.new('sol','SOLIDIFY'); so.thickness=.0028; so.offset=1; so.edge_crease_outer=.4
    mt=bpy.data.materials.new('cloth'); mt.use_nodes=True; N=mt.node_tree.nodes; L=mt.node_tree.links; p=N['Principled BSDF']; p.inputs['Base Color'].default_value=(.70,.665,.60,1); p.inputs['Roughness'].default_value=.92; p.inputs['Sheen Weight'].default_value=.35
    a=N.new('ShaderNodeAttribute'); a.attribute_name='rest'; w=N.new('ShaderNodeTexWave'); w.bands_direction='X'; w.inputs['Scale'].default_value=95; w.inputs['Distortion'].default_value=.6; ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=900; ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.0011
    L.new(a.outputs['Vector'],w.inputs['Vector']); L.new(a.outputs['Vector'],ns.inputs['Vector']); L.new(ns.outputs[0],ad.inputs[0]); L.new(w.outputs[0],ad.inputs[2]); L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],p.inputs['Normal'])
    st=N.new('ShaderNodeTexNoise'); st.inputs['Scale'].default_value=9; cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[0].color=(.50,.43,.33,1); cr.color_ramp.elements[1].position=.62; cr.color_ramp.elements[1].color=(.72,.69,.63,1); L.new(a.outputs['Vector'],st.inputs['Vector']); L.new(st.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],p.inputs['Base Color'])
    me.materials.append(mt); return o
def deformed(b):
    dg=bpy.context.evaluated_depsgraph_get(); st=[(m,m.show_viewport) for m in b.modifiers]
    for m,_ in st: m.show_viewport=m.type=='ARMATURE'
    dg.update(); e=b.evaluated_get(dg); me=e.to_mesh(); a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); e.to_mesh_clear()
    for m,v in st: m.show_viewport=v
    return a.reshape(-1,3)
def area(name,loc,to,size,power,col):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,to,lens,f,focus=None):
    s=bpy.context.scene; c=s.camera
    if not c: c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c
    c.data.clip_start=.002; c.location=loc; c.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; c.data.sensor_fit='VERTICAL'; c.data.sensor_height=36; c.data.dof.use_dof=True; c.data.dof.aperture_fstop=f; c.data.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length; return c
def cycles(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='PNG'; s.render.use_persistent_data=True
def world(col,st):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*col,1); w.node_tree.nodes['Background'].inputs[1].default_value=st
