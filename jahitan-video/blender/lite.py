"""Pak Mat 'biasa' look: the same person, lightly stylised and much cheaper to render.
Clean skin without subsurface scattering, sculpted hair instead of 52k strands, slightly larger eyes and head, 2 light bounces.
python lite.py look 0.5,4.9 [w h spp] | python lite.py render k n [w h spp]"""
import sys; sys.path.insert(0,'.'); import anim, stall; from anim import *
EYE,HEAD=1.13,1.09
def warp(b,rig):
    c=np.array(rig.data.bones['eye.L'].head_local); 
    def f(a,full=False):
        a=a.copy()
        for s in(1,-1):
            q=c*np.array([s,1,1]); d=a-q; r=np.linalg.norm(d,axis=1); w=np.ones_like(r) if full else 1-np.clip((r-.020)/.034,0,1)**2*(3-2*np.clip((r-.020)/.034,0,1)); m=(a[:,0]*s>0); a[m]=(q+d*(1+(EYE-1)*w)[:,None])[m]
        return a
    for o in [o for o in bpy.data.objects if o.type=='MESH' and (o==b or 'high-poly' in o.name or 'eyelash' in o.name)]:
        blocks=[k.data for k in o.data.shape_keys.key_blocks]+[o.data.vertices] if o.data.shape_keys else [o.data.vertices]
        for d in blocks: a=np.empty(len(d)*3); d.foreach_get('co',a); d.foreach_set('co',f(a.reshape(-1,3),'high-poly' in o.name).ravel())
def plain(name,col,rough,**k): return mat(name,col,rough,**k)
def skin_lite(b):
    g=[n for n in b.material_slots[0].material.node_tree.nodes if n.type=='GROUP'][0].node_tree; N=g.nodes; L=g.links; p=[n for n in N if n.type=='BSDF_PRINCIPLED'][0]; src=p.inputs['Base Color'].links[0].from_socket
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.inputs[0].default_value=.52; m.inputs[7].default_value=(.40,.200,.108,1); t=N.new('ShaderNodeMix'); t.data_type='RGBA'; t.blend_type='MULTIPLY'; t.inputs[0].default_value=1; t.inputs[7].default_value=(.74,.60,.50,1); L.new(src,t.inputs[6]); L.new(t.outputs[2],m.inputs[6]); at=N.new('ShaderNodeAttribute'); at.attribute_name='scalp'; h=N.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[7].default_value=(.030,.020,.016,1); L.new(at.outputs['Fac'],h.inputs[0]); L.new(m.outputs[2],h.inputs[6]); L.new(h.outputs[2],p.inputs['Base Color'])
    for n in('Normal','Subsurface Weight','Roughness','Coat Weight'):
        for l in list(p.inputs[n].links): L.remove(l)
    p.inputs['Subsurface Weight'].default_value=0; p.inputs['Roughness'].default_value=.50; p.inputs['Coat Weight'].default_value=0
    # warm light in the shadow side, stands in for scattering
    f=N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.35; r=N.new('ShaderNodeMapRange'); r.inputs[3].default_value=.035; r.inputs[4].default_value=.0; L.new(f.outputs['Facing'],r.inputs[0]); p.inputs['Emission Color'].default_value=(.85,.22,.09,1); L.new(r.outputs[0],p.inputs['Emission Strength'])
def cap(b,rig,rest,G):
    """hair as one sculpted form with comb grooves"""
    xs=[-.22,-.17,-.125,-.095,-.068,-.05,-.032,-.012,.03]; ys=[-.085,-.075,-.045,.018,-.004,.022,.050,.064,.068]
    me=b.data.copy(); o=bpy.data.objects.new('cap',me); bpy.context.scene.collection.objects.link(o)
    for g in b.vertex_groups: o.vertex_groups.new(name=g.name)
    o.shape_key_clear(); me.vertices.foreach_set('co',rest.ravel()); body=b.vertex_groups['body'].index; bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.verify(); ez=G.eye[2]
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if body not in v[dl] or v.co.z<ez-.11 or abs(v.co.x)>.12 or v.co.y>.14],context='VERTS'); ears={i for i,m in enumerate(b.data.materials) if m.name.endswith('ears')}; bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in ears],context='FACES')
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True,smooth=1.); bm.normal_update()
    def D(p): l=G.loc(p); return l[2]-float(np.interp(l[1],xs,ys))+.003*math.sin(p[0]*150),l
    val={v:D(v.co)[0] for v in bm.verts}
    for e in [e for e in bm.edges if val[e.verts[0]]*val[e.verts[1]]<0]:
        a,c=e.verts; t=val[a]/(val[a]-val[c]); _,nv=bmesh.utils.edge_split(e,a,t); val[nv]=0.
    for f in list(bm.faces):
        z=[v for v in f.verts if val.get(v)==0.]
        if len(z)==2 and any(val[v]>0 for v in f.verts) and any(val[v]<0 for v in f.verts):
            try: bmesh.utils.face_split(f,z[0],z[1])
            except Exception: pass
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(val[v] for v in f.verts)<0],context='FACES'); bm.normal_update(); mv={}
    for v in bm.verts:
        d,l=D(v.co); d=max(0,d); top=float(np.clip((l[2]-.045)/.05,0,1)); front=float(np.clip((l[1]+.075)/.06,0,1)); e=1-math.exp(-d/.0045)
        a=v.co.x*95+v.co.y*26+1.3*math.sin(v.co.y*38); gr=(abs(math.sin(a))**.6-.6)*.0030+(abs(math.sin(a*2.7+1))-.6)*.0011
        h=(.0032+.019*top**1.1+.007*top*front)*e+gr*top*e*1.25; mv[v]=v.normal*h+V((.0,.006*top*e,.004*top*front*e))
    for v,m in mv.items(): v.co+=m
    for _ in range(1): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.35,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(plain('hairm',(.013,.010,.009),.38))
    for p in me.polygons: p.use_smooth=True; p.material_index=0
    m=o.modifiers.new('arm','ARMATURE'); m.object=rig; return o
def cheap():
    """procedural textures are most of the cost per sample: fewer octaves, no bump except cloth and wood, bulbs not sampled as lights"""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        N=m.node_tree.nodes
        for n in N:
            if n.type=='TEX_NOISE': n.inputs['Detail'].default_value=min(2,n.inputs['Detail'].default_value)
        if m.name.split('.')[0] in('stem','back','apron','hw','steel','wood'):
            for n in [n for n in N if n.type=='BUMP']: N.remove(n)
        if m.name.startswith('bulb'): m.cycles.emission_sampling='NONE'
def setup_lite():
    b,rig=load()
    for m in list(b.modifiers):
        if m.type=='MASK' and m.name.lower().startswith('delete'): b.modifiers.remove(m)
    key_reset(b); warp(b,rig); rest=rest_coords(b); skin_lite(b)
    sc=Groom.scatter
    def few(s,name,n,box,fn,mt,r0,r1,pts=7):
        if name=='hair_stub': return
        sc(s,name,{'hair_scalp':17000,'hair_brow':3600,'hair_mous':4600}[name],box,fn,hairm if name=='hair_scalp' else dark,r0*1.75,r1*1.9,pts)
    hairm=plain('hairm',(.012,.0095,.009),.42,Specular_IOR_Level=.35); dark=plain('browm',(.016,.011,.009),.55); Groom.scatter=few; G=groom(b,rest); Groom.scatter=sc
    singlet(b,rig,rest); cheap(); P=Rig(rig); main=stage(b,rig); k=knife(); teeth(); cheap()
    q=b.modifiers.new('sub','SUBSURF'); q.levels=0; q.render_levels=1; r0=P.reset
    def reset(): r0(); P.P['head'].matrix_basis=Matrix.Scale(HEAD,4); P.up()
    P.reset=reset; return b,rig,G,P,main,k
anim.setup=setup_lite; full=anim.cycles
def light(w,h,spp):
    full(w,h,spp); c=bpy.context.scene.cycles; c.use_adaptive_sampling=False; c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=5; c.caustics_reflective=c.caustics_refractive=False; c.adaptive_threshold=.08; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=1.8
anim.cycles=light
if __name__=='__main__':
    S=Scene(); sc=bpy.context.scene; sc.render.threads_mode='FIXED'; sc.render.threads=1; a=sys.argv; res=tuple(map(int,a[-3:])) if len(a)>=6 else (540,960,8)
    if a[1]=='look':
        os.makedirs('lk',exist_ok=True)
        for t in map(float,a[2].split(',')): t0=time.time(); S.set(t); t1=time.time()-t0; shot(S,t,os.path.abspath(f'lk/{t:05.2f}'),*res); print('render',t,res,'pose',round(t1,1),'total',round(time.time()-t0-t1,1),flush=True)
    else:
        k,n=int(a[2]),int(a[3]); os.makedirs('frl',exist_ok=True)
        for i in range(k,int(DUR*FPS),n):
            f=os.path.abspath(f'frl/{i:04d}')
            if os.path.exists(f+'.png'): continue
            t0=time.time(); shot(S,i/FPS,f,*res,4); print('render',i,round(time.time()-t0,1),flush=True)
