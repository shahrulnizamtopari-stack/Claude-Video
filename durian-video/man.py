"""Builds the man (MPFB / MakeHuman, CC0 assets) with every facial expression as a shape key -> assets/man.blend"""
import bpy, os, sys, importlib, glob
import numpy as np
R=os.path.dirname(os.path.abspath(__file__))+'/'; P=R+'assets/packs/'
EXPR=['eye-left-closure','eye-right-closure','eye-left-opened-up','eye-right-opened-up','eyebrows-left-up','eyebrows-right-up',
      'eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-down','eyebrows-right-down','mouth-open','mouth-corner-puller','mouth-retraction','nose-compression']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.extensions.package_install_files(filepath=R+'assets/mpfb.zip',repo='user_default',enable_on_install=True,overwrite=True)
M=[m for m in sys.modules if m.endswith('.mpfb')][0]
svc=lambda n,c: getattr(importlib.import_module(M+'.services.'+n),c)
HS=svc('humanservice','HumanService'); TS=svc('targetservice','TargetService')
m=TS.get_default_macro_info_dict(); m.update(gender=1.0,age=.62,muscle=.55,weight=.55,proportions=.55,height=.5); m['race']=dict(asian=.85,caucasian=.15,african=0.)
h=HS.create_human(macro_detail_dict=m)
keys={}
for n in EXPR:
    k0=set(h.data.shape_keys.key_blocks.keys()); TS.load_target(h,glob.glob(M and os.path.dirname(sys.modules[M].__file__)+'/data/targets/expression/units/asian/'+n+'.target*')[0],weight=0.0)
    new=set(h.data.shape_keys.key_blocks.keys())-k0; assert len(new)==1,(n,new); keys[n]=new.pop()
for n,k in keys.items(): h.data.shape_keys.key_blocks[k].name='X-'+n
rig=HS.add_builtin_rig(h,'default')
def add(kind,path): return HS.add_mhclo_asset(glob.glob(P+path)[0],h,asset_type=kind,subdiv_levels=1)
parts=[add('Eyes','eyes/high-poly/high-poly.mhclo'),add('Teeth','teeth/teeth_base/*.mhclo'),add('Tongue','tongue/*/*.mhclo'),
       add('Eyebrows','eyebrows/eyebrow008/*.mhclo'),add('Eyelashes','eyelashes/eyelashes01/*.mhclo')]
SUIT=os.environ.get('SUIT','male_casualsuit02'); suit=add('Clothes','clothes/%s/*.mhclo'%SUIT); suit.name='suit'
# lashes, brows, teeth and tongue: refit to each expression and keep the difference as a shape key of the same name
CS=svc('clothesservice','ClothesService')
Mh=importlib.import_module(M+'.entities.clothes.mhclo').Mhclo
src={o:f for o,f in zip(parts,['eyes/high-poly/high-poly.mhclo','teeth/teeth_base/*.mhclo','tongue/*/*.mhclo','eyebrows/eyebrow008/*.mhclo','eyelashes/eyelashes01/*.mhclo'])}
def co(o):
    a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a
res={}
for o,f in src.items():
    c=Mh(); c.load(glob.glob(P+f)[0]); c.clothes=o; base=co(o); res[o]=(base,{})
    for n in EXPR:
        kb=h.data.shape_keys.key_blocks['X-'+n]; kb.value=1; bpy.context.view_layer.update()
        CS.fit_clothes_to_human(o,h,c); res[o][1][n]=co(o)-base; kb.value=0
    bpy.context.view_layer.update(); CS.fit_clothes_to_human(o,h,c); print('REFIT',o.name,'back to rest',float(abs(co(o)-base).max()),{n:round(float(abs(d).max()),4) for n,d in res[o][1].items() if abs(d).max()>1e-5})
for o,(base,ds) in res.items():
    o.shape_key_add(name='Basis',from_mix=False)
    for n,d in ds.items():
        k=o.shape_key_add(name='X-'+n,from_mix=False); k.data.foreach_set('co',base+d); k.value=0
s=h.modifiers.new('sub','SUBSURF'); s.levels=1; s.render_levels=2
for o,n in zip(parts,('eyes','teeth','tongue','brows','lashes')): o.name=n
bpy.ops.wm.save_as_mainfile(filepath=R+os.environ.get('MAN','assets/man.blend'))
