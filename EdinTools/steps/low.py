import os
import unreal as u
u.log_warning('PARAMS '+str([a for a in dir(u.MaterialProperty) if 'CUSTOM' in a or 'COAT' in a])+str(dir(u.TextureMipValueMode))+str(dir(u.MaterialShadingModel)))
A=u.EditorAssetLibrary
if not A.does_asset_exist('/Game/LumenProof'):A.duplicate_asset('/Game/Lumen','/Game/LumenProof')
cfg=A.load_asset('/Game/LumenProof')
out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
out.set_editor_property('output_resolution',u.IntPoint(622,776))
out.set_editor_property('file_name_format','LumenProof_{frame_number}')
out.set_editor_property('output_directory',u.DirectoryPath(path=os.environ['EDIN_ROOT']+'/Work/Tests'))
A.save_loaded_asset(cfg,False)
u.log_warning('CONFIG_SAVED')
