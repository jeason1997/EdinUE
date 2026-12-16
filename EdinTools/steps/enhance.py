import os
import unreal as u
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
A=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def save(o):assert A.save_loaded_asset(o,False)
if not A.does_asset_exist('/Game/Sandstone'):
 t=u.AssetImportTask();setp(t,filename=os.environ['EDIN_ROOT']+'/materials/sandstone_cracks/Diffuse_2k.jpg',destination_path='/Game',destination_name='Sandstone',automated=True,save=True)
 T.import_asset_tasks([t])
tex=A.load_asset('/Game/Sandstone')
assert tex
mat=A.load_asset('/Game/Facade')
M=u.MaterialEditingLibrary;M.delete_all_material_expressions(mat)
def expr(cls,x,y,**kw):
 obj=M.create_material_expression(mat,cls,x,y);setp(obj,**kw);return obj
def wire(a,out,b,pin):assert M.connect_material_expressions(a,out,b,pin)
v=expr(u.MaterialExpressionVertexColor,-480,300)
uv=expr(u.MaterialExpressionTextureCoordinate,-1150,240,coordinate_index=1)
mask=expr(u.MaterialExpressionComponentMask,-910,240,r=True,g=False,b=False,a=False)
wire(uv,'',mask,'')
photo=expr(u.MaterialExpressionTextureSample,-1300,-250,texture=tex)
strength=expr(u.MaterialExpressionMultiply,-900,-180,const_b=2.55)
wire(photo,'G',strength,'A')
lerp=expr(u.MaterialExpressionLinearInterpolate,-620,-150,const_a=1.)
wire(strength,'',lerp,'B');wire(mask,'',lerp,'Alpha')
mix=expr(u.MaterialExpressionMultiply,-310,-100)
wire(lerp,'',mix,'A');wire(v,'',mix,'B')
assert M.connect_material_property(mix,'',u.MaterialProperty.MP_BASE_COLOR)
assert M.connect_material_property(v,'A',u.MaterialProperty.MP_ROUGHNESS)
M.recompile_material(mat);save(mat)
cfg=A.load_asset('/Game/Path')
add=cfg.find_or_add_setting_by_class
setp(add(u.MoviePipelineOutputSetting),output_resolution=u.IntPoint(2488,3106))
setp(add(u.MoviePipelineAntiAliasingSetting),spatial_sample_count=1024)
setp(add(u.MoviePipelineHighResSetting),tile_count=2,overlap_ratio=.035,allocate_history_per_tile=False)
save(cfg)
u.log_warning('DETAIL_READY')
