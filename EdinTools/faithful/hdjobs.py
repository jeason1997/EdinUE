"""在独立队列使用原机位分辨率，不覆盖验收设置。"""
import os,json,unreal as u
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
A=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
for key,c in json.loads((base/'Cameras.json').read_text(encoding='utf8')).items():
 name='RenderHD'+key
 q=A.load_asset('/Game/'+name) if A.does_asset_exist('/Game/'+name) else T.create_asset(name,'/Game',u.MoviePipelineQueue,None)
 q.delete_all_jobs()
 j=q.allocate_new_job(u.MoviePipelineExecutorJob)
 j.set_editor_property('map',u.SoftObjectPath('/Game/FullView.FullView'))
 j.set_editor_property('sequence',u.SoftObjectPath('/Game/FullCut'+key+'.FullCut'+key))
 j.set_configuration(A.load_asset('/Game/FullProof'+key))
 cfg=j.get_configuration()
 aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
 aa.set_editor_property('spatial_sample_count',4)
 aa.set_editor_property('temporal_sample_count',32)
 cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPass_PathTracer).set_editor_property('reference_motion_blur',True)
 out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
 out.set_editor_property('output_resolution',u.IntPoint(c['w'],c['h']))
 out.set_editor_property('output_directory',u.DirectoryPath(path=(base/'HD').as_posix()))
 out.set_editor_property('file_name_format','HD'+key+'_{frame_number}')
 assert cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting).get_editor_property('spatial_sample_count')==4
 assert A.save_loaded_asset(q,False)
u.log_warning('FULL_OK')
