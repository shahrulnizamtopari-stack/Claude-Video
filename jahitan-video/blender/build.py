import bpy, os, sys, glob, math
A=os.path.abspath('home/.config/blender/5.3/extensions/.user/user_default/mpfb/data')
import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
m=TargetService.get_default_macro_info_dict(); m.update(gender=1.0,age=.80,muscle=.56,weight=.72,proportions=.45,height=.45,race={"asian":.70,"caucasian":.12,"african":.18})
b=HumanService.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1,macro_detail_dict=m)
rig=HumanService.add_builtin_rig(b,'default',import_weights=True)
f=lambda p:os.path.join(A,p)
HumanService.set_character_skin(f('skins/old_asian_male/old_asian_male.mhmat'),b,skin_type='ENHANCED_SSS')
for p,t in [('eyes/high-poly/high-poly.mhclo','Eyes'),('eyelashes/eyelashes01/eyelashes01.mhclo','Eyelashes'),('teeth/teeth_base/teeth_base.mhclo','Teeth'),('tongue/tongue01/tongue01.mhclo','Tongue'),('clothes/elvs_crude_t-shirt_male/elvs_crude_t-shirt_male.mhclo','Clothes')]:
    o=HumanService.add_mhclo_asset(f(p),b,asset_type=t,subdiv_levels=1); print(t,o)
for p in sorted(glob.glob(f('targets/faceunits/*.target'))): TargetService.load_target(b,p,weight=0.0,name=os.path.basename(p)[:-7])
print([k.name for k in b.data.shape_keys.key_blocks][:90])
for o in bpy.data.objects: print(o.name,o.type,o.dimensions[:],len(o.data.vertices) if o.type=='MESH' else [x.name for x in o.data.bones][:170],[md.type for md in o.modifiers],[s.material.name if s.material else None for s in o.material_slots])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('mat.blend'))
