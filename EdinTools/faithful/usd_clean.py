"""检查导入后真正连接的材质属性。"""
from pathlib import Path
import unreal as u,os
p=Path(os.environ['EDIN_ROOT'])/'Work/Full'
t=u.AssetImportTask()
for k,v in dict(filename=str(p/'study_clean.usda'),destination_path='/Game/NativeStudy',automated=True,replace_existing=True,save=True).items():t.set_editor_property(k,v)
opt=u.UsdStageImportOptions();opt.set_editor_property('render_context_to_import','mtlx');t.set_editor_property('options',opt)
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
A=u.EditorAssetLibrary
u.log_warning('FULL_RESULT '+str(t.imported_object_paths))
for path in A.list_assets('/Game/NativeStudy'):
 a=A.load_asset(path)
 if isinstance(a,u.MaterialInstance):
  u.log_warning('FULL_INSTANCE '+str((path,a.get_editor_property('parent').get_name(),[str(x.get_editor_property('parameter_info').get_editor_property('name')) for x in a.get_editor_property('texture_parameter_values')])))
 if isinstance(a,u.Material):u.log_warning('FULL_MATERIAL '+path+' '+str(u.MaterialEditingLibrary.get_num_material_expressions(a)))
