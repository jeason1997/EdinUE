import unreal as u
A=u.EditorAssetLibrary
c=A.load_asset('/Game/Path1080') if A.does_asset_exist('/Game/Path1080') else A.duplicate_asset('/Game/Path','/Game/Path1080')
out=c.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
out.set_editor_property('output_resolution',u.IntPoint(1080,1348))
out.set_editor_property('file_name_format','Path1080_{frame_number}')
aa=c.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
assert aa.get_editor_property('spatial_sample_count')==1024
assert A.save_loaded_asset(c,False)
u.log_warning('PATH_READY')
