import unreal as u
cfg=u.EditorAssetLibrary.load_asset('/Game/LumenProof')
aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
aa.set_editor_property('spatial_sample_count',8)
aa.set_editor_property('anti_aliasing_method',u.AntiAliasingMethod.AAM_NONE)
aa.set_editor_property('override_anti_aliasing',True)
u.EditorAssetLibrary.save_loaded_asset(cfg,False)
