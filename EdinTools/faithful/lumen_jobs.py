"""从分区地图创建硬件 Lumen 渲染队列，保持项目阴影降噪。"""
import unreal as u,json,os
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
A=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
def put(o,**d):
 for k,v in d.items():o.set_editor_property(k,v)
for k,c in json.loads((base/'Cameras.json').read_text(encoding='utf8')).items():
 if k not in os.environ['ZONE_KEYS'].split():continue
 level='/Game/Zones/Street'+k
 assert L.load_level(level)
 cam=next(a for a in E.get_all_level_actors() if isinstance(a,u.CineCameraActor) and a.get_actor_label()==c['name'])
 name='StreetCut'+k
 path='/Game/Zones/'+name
 if A.does_asset_exist(path):
  seq=A.load_asset(path)
  for b in seq.get_bindings():b.remove()
  for t in seq.get_tracks():seq.remove_track(t)
 else:seq=T.create_asset(name,'/Game/Zones',u.LevelSequence,u.LevelSequenceFactoryNew())
 seq.set_playback_end(1)
 binding=seq.add_possessable(cam)
 cut=seq.add_track(u.MovieSceneCameraCutTrack).add_section()
 cut.set_start_frame(-1);cut.set_end_frame(1)
 bid=u.MovieSceneObjectBindingID();put(bid,Guid=binding.get_id());put(cut,CameraBindingID=bid)
 assert A.save_loaded_asset(seq,False)
 name='RenderLumen'+k
 q=A.load_asset('/Game/'+name) if A.does_asset_exist('/Game/'+name) else T.create_asset(name,'/Game',u.MoviePipelineQueue,None)
 q.delete_all_jobs()
 j=q.allocate_new_job(u.MoviePipelineExecutorJob)
 put(j,map=u.SoftObjectPath(level+'.Street'+k),sequence=u.SoftObjectPath(path+'.StreetCut'+k))
 cfg=j.get_configuration()
 cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase)
 cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
 put(cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting),spatial_sample_count=1,temporal_sample_count=8,engine_warm_up_count=32,render_warm_up_frames=True,render_warm_up_count=8,override_anti_aliasing=True,anti_aliasing_method=u.AntiAliasingMethod.AAM_TEMPORAL_AA)
 put(cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting),output_resolution=u.IntPoint(c['w'],c['h']),output_directory=u.DirectoryPath(path=(base/'Lumen').as_posix()),file_name_format='Lumen'+k+'_{frame_number}',override_existing_output=True)
 assert A.save_loaded_asset(q,False)
u.log_warning('FULL_OK')
