import os
import unreal as u,glob,os
A=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def setp(obj,**kw):
 for k,v in kw.items():obj.set_editor_property(k,v)
for f in sorted(glob.glob(os.environ['EDIN_ROOT']+'/fixed/*.fbx')):
 name=os.path.basename(f)[:-4]
 if A.does_asset_exist('/Game/Corrected/'+name):continue
 task=u.AssetImportTask();opt=u.FbxImportUI()
 setp(opt,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_materials=False,import_textures=False,import_as_skeletal=False)
 data=opt.get_editor_property('static_mesh_import_data')
 setp(data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,vertex_color_import_option=u.VertexColorImportOption.REPLACE,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 setp(task,filename=f,destination_path='/Game/Corrected',destination_name=name,automated=True,save=True,options=opt)
 tools.import_asset_tasks([task])
 if not task.imported_object_paths:raise RuntimeError(f)
 mesh=A.load_asset(task.imported_object_paths[0])
 u.log_warning('CITY '+str((name,mesh.get_bounding_box(),mesh.get_num_triangles(0))))
 u.SystemLibrary.collect_garbage()



