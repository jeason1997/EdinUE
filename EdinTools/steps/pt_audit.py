import unreal as u
A=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
L.load_level('/Game/BridgeView')
def log(x):u.log_warning('PT_AUDIT '+str(x))
def get(o,k):
 try:return o.get_editor_property(k)
 except:return 'NA'
for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if isinstance(actor,u.CineCameraActor):
  comp=actor.get_cine_camera_component()
  pp=get(comp,'post_process_settings')
  log((actor.get_actor_label(),get(comp,'post_process_blend_weight')))
 elif isinstance(actor,u.PostProcessVolume):
  pp=get(actor,'settings')
  log((actor.get_actor_label(),get(actor,'unbound'),get(actor,'enabled')))
 else:continue
 for k in ['path_tracing_samples_per_pixel','path_tracing_max_bounces','path_tracing_enable_denoiser']:
  log((k,get(pp,k),get(pp,'override_'+k)))
for k in ['r.PathTracing.SamplesPerPixel','r.PathTracing.MaxBounces','r.PathTracing.Denoiser']:
 log((k,u.SystemLibrary.get_console_variable_int_value(k)))
for name in ['Path1080','Path']:
 c=A.load_asset('/Game/'+name)
 for a in c.get_all_settings():
  log((name,a.get_class().get_name(),[str(get(a,k)) for k in ['output_resolution','spatial_sample_count','temporal_sample_count','tile_count','console_variables'] if get(a,k)!='NA']))
c=A.load_asset('/Game/PathNative') if A.does_asset_exist('/Game/PathNative') else A.duplicate_asset('/Game/Path','/Game/PathNative')
out=c.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
out.set_editor_property('file_name_format','PathNative_{frame_number}')
out.set_editor_property('output_resolution',u.IntPoint(2488,3106))
assert A.save_loaded_asset(c,False)
log('OK_NATIVE')
