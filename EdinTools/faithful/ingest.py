"""按批导入并复核 UV 数量、原始槽位和三角形数量。"""
from pathlib import Path
import unreal as u,os,json
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
A=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
dest='/Game/City/Geometry'
report=base/'Imported';report.mkdir(exist_ok=True)
for j,f in enumerate(sorted((base/'FBX').glob('M?????.fbx'))):
 i=int(f.stem[1:])
 if i<int(os.getenv('START','0')) or i>=int(os.getenv('END','5')):continue
 rec=report/(f.stem+'.json')
 path=dest+'/'+f.stem
 if rec.exists() and A.does_asset_exist(path):continue
 if not A.does_asset_exist(path):
  task=u.AssetImportTask();opt=u.FbxImportUI()
  put(opt,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_materials=False,import_textures=False,import_as_skeletal=False)
  data=opt.get_editor_property('static_mesh_import_data')
  put(data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,remove_degenerates=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
  put(task,filename=str(f),destination_path=dest,destination_name=f.stem,automated=True,save=False,options=opt)
  T.import_asset_tasks([task])
  if not task.imported_object_paths:raise RuntimeError(str(f))
 mesh=A.load_asset(path)
 settings=S.get_lod_build_settings(mesh,0)
 put(settings,use_full_precision_u_vs=True,recompute_normals=False,remove_degenerates=False)
 S.set_lod_build_settings(mesh,0,settings)
 assert A.save_loaded_asset(mesh,False)
 slots=[str(m.get_editor_property('material_slot_name')) for m in mesh.get_editor_property('static_materials')]
 entry=dict(slots=slots,tris=mesh.get_num_triangles(0),uv=S.get_num_uv_channels(mesh,0))
 u.log_warning('FULL_MESH '+f.stem+' '+str(entry)[:200])
 if entry['uv']!=5 or not all(n.startswith('Slot_') for n in slots):raise RuntimeError(f.stem)
 rec.write_text(json.dumps(entry))
 if j%8==0:u.SystemLibrary.collect_garbage()
u.log_warning('FULL_OK')
