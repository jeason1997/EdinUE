"""从空白启动关卡直接进入电影队列，避免前置加载整座城市。"""
import unreal as u
A=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()

for i in range(1,15):
 key=f'{i:02}'
 name='RenderFull'+key
 q=A.load_asset('/Game/'+name) if A.does_asset_exist('/Game/'+name) else T.create_asset(name,'/Game',u.MoviePipelineQueue,None)
 q.delete_all_jobs()
 j=q.allocate_new_job(u.MoviePipelineExecutorJob)
 j.set_editor_property('map',u.SoftObjectPath('/Game/FullView.FullView'))
 j.set_editor_property('sequence',u.SoftObjectPath('/Game/FullCut'+key+'.FullCut'+key))
 cfg=A.load_asset('/Game/FullProof'+key)
 aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
 aa.set_editor_property('spatial_sample_count',128)
 assert A.save_loaded_asset(cfg,False)
 j.set_configuration(cfg)
 assert A.save_loaded_asset(q,False)
u.log_warning('FULL_OK')
