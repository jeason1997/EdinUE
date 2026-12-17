"""从实时关卡创建离线快照。逐一检查场景组件与光源，不改实时关卡。"""
import os,json,math,collections
from pathlib import Path
import unreal as u
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def read(n):return json.loads((base/(n+'.json')).read_text(encoding='utf8'))
def put(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def get(o,k):
 try:return o.get_editor_property(k)
 except Exception:return None
def props(o,keys):
 return {k:get(o,k) for k in keys.split()}
A=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.EditorActorSubsystem)
test=os.getenv('RADIUS_TEST')=='1'
tag='Radius' if test else 'Cinema'
level='/Game/'+tag+'View'
if A.does_asset_exist(level):
 assert L.load_level(level)
else:assert L.new_level_from_template(level,'/Game/FullView')
actors=E.get_all_level_actors()
cams={a.get_actor_label():a for a in actors if isinstance(a,u.CineCameraActor)}
lights={o['name']:o for o in read('Lights')}
if not test:
 author=read('AuthorSettings')
 grid=read('LightCoverage')
report={'meshes':{},'lights':{},'cameras':{},'textures':{},'components':{}}
tally=collections.defaultdict(collections.Counter)
mins=[1e20]*3;maxs=[-1e20]*3
for a in actors:
 if not isinstance(a,u.StaticMeshActor) or not str(a.get_folder_path()).startswith('City/'):continue
 s=a.static_mesh_component;m=get(s,'static_mesh')
 for k,v in props(s,'visible_in_ray_tracing visible hidden_in_game cast_shadow min_draw_distance ld_max_draw_distance cached_max_draw_distance forced_lod_model bounds_scale').items():tally[k][str(v)]+=1
 p,e=a.get_actor_bounds(False)
 for i,k in enumerate('xyz'):
  mins[i]=min(mins[i],getattr(p,k)-getattr(e,k));maxs[i]=max(maxs[i],getattr(p,k)+getattr(e,k))
 if m.get_name() not in report['meshes']:
  report['meshes'][m.get_name()]=dict(lods=m.get_num_lods(),triangles=m.get_num_triangles(0),**props(m,'support_ray_tracing never_stream lod_for_collision'))
report['components']=dict(tally)
report['bounds_cm']=[mins,maxs]
for a in actors:
 if isinstance(a,u.SkyLight):
  report['sky']=props(a.get_component_by_class(u.SkyLightComponent),'intensity cubemap_resolution source_type cubemap lower_hemisphere_is_black')
 if not isinstance(a,(u.PointLight,u.RectLight,u.DirectionalLight)):continue
 key=a.get_actor_label();o=lights[key];c=a.get_component_by_class(u.LightComponent)
 d=props(c,'intensity intensity_units cast_shadows cast_raytraced_shadow affect_global_illumination affect_reflection specular_scale diffuse_scale max_draw_distance source_radius source_width source_height barn_door_angle barn_door_length light_source_angle')
 d['kind']=o['kind'];d['source_energy']=o['energy']
 if o['kind']!='SUN':
  # 最远包围盒角点的十倍距离，距离窗额外衰减最多约 0.02%。
  p=a.get_actor_location()
  far=math.sqrt(sum(max(abs(getattr(p,k)-mins[i]),abs(getattr(p,k)-maxs[i]))**2 for i,k in enumerate('xyz')))
  d['farthest_cm']=far
  d['preview_cm']=max(800.,math.sqrt(o['energy'])*250)
  if test and key.startswith(('Dipped beam','Brake glow')):
   a.modify();c.modify();put(c,attenuation_radius=far*10)
  if not test:
   # 使用原矩形光的局部横轴恢复滚转，前向由场景生成器对齐。
   if o['kind']=='AREA':
    w,x,y,z=o['q']
    axis=(1.-2*(y*y+z*z),-2*(x*y+w*z),2*(x*z-w*y))
    rot=a.get_actor_rotation()
    yaw=math.radians(rot.yaw)
    roll=math.degrees(math.atan2(-axis[2],axis[1]*math.cos(yaw)-axis[0]*math.sin(yaw)))
    a.set_actor_rotation(u.Rotator(pitch=rot.pitch,yaw=rot.yaw,roll=roll),True)
    put(c,barn_door_length=0.)
    d['offline_roll']=roll;d['barn_door_length']=get(c,'barn_door_length')
   a.modify();c.modify()
   put(c,attenuation_radius=grid['radius_m'][key]*100)
  d['radius_cm']=get(c,'attenuation_radius')
 report['lights'][key]=d
for path in A.list_assets('/Game/City/Textures'):
 t=A.load_asset(path)
 report['textures'][t.get_name()]=props(t,'compression_settings srgb max_texture_size lod_bias never_stream mip_gen_settings')
for key,o in read('Cameras').items():
 cam=cams[o['name']];c=cam.get_cine_camera_component()
 pp=get(c,'post_process_settings')
 if not test:
  cam.modify();c.modify()
  spec=author['cameras'][key]
  lens=get(c,'lens_settings')
  put(lens,diaphragm_blade_count=spec['dof']['aperture_blades'])
  put(c,lens_settings=lens)
  for k,v in dict(path_tracing_enable_reference_dof=spec['dof']['use_dof'],path_tracing_max_bounces=24,path_tracing_samples_per_pixel=512,path_tracing_max_path_intensity=100000.,vignette_intensity=0.).items():
   put(pp,**{'override_'+k:True,k:v})
  put(c,post_process_settings=pp)
  pp=get(c,'post_process_settings')
 report['cameras'][key]=dict(blades=get(get(c,'lens_settings'),'diaphragm_blade_count'),**props(c,'current_focal_length current_aperture constrain_aspect_ratio'),**props(get(c,'filmback'),'sensor_width sensor_height sensor_vertical_offset'),**props(get(c,'focus_settings'),'manual_focus_distance'),**props(pp,'auto_exposure_method auto_exposure_bias path_tracing_max_bounces path_tracing_samples_per_pixel path_tracing_enable_denoiser path_tracing_max_path_intensity path_tracing_filter_width path_tracing_enable_reference_dof motion_blur_amount vignette_intensity bloom_intensity'))
assert L.save_current_level()
(base/(tag+'Settings.json')).write_text(json.dumps(report,default=str,ensure_ascii=False,indent=2),encoding='utf8')
for key,o in read('Cameras').items():
 name=tag+'Cut'+key
 if A.does_asset_exist('/Game/'+name):
  seq=A.load_asset('/Game/'+name)
  for b in seq.get_bindings():b.remove()
  for t in seq.get_tracks():seq.remove_track(t)
 else:seq=T.create_asset(name,'/Game',u.LevelSequence,u.LevelSequenceFactoryNew())
 seq.set_playback_end(1)
 binding=seq.add_possessable(cams[o['name']])
 cut=seq.add_track(u.MovieSceneCameraCutTrack).add_section()
 cut.set_start_frame(-1);cut.set_end_frame(1)
 bid=u.MovieSceneObjectBindingID();put(bid,Guid=binding.get_id());put(cut,CameraBindingID=bid)
 assert A.save_loaded_asset(seq,False)
 name='Render'+tag+key
 q=A.load_asset('/Game/'+name) if A.does_asset_exist('/Game/'+name) else T.create_asset(name,'/Game',u.MoviePipelineQueue,None)
 q.delete_all_jobs()
 j=q.allocate_new_job(u.MoviePipelineExecutorJob)
 put(j,map=u.SoftObjectPath(level+'.'+tag+'View'),sequence=u.SoftObjectPath('/Game/'+tag+'Cut'+key+'.'+tag+'Cut'+key))
 j.set_configuration(A.load_asset('/Game/FullProof'+key))
 cfg=j.get_configuration()
 aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
 put(aa,spatial_sample_count=4,temporal_sample_count=32 if test else 128)
 put(cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPass_PathTracer),reference_motion_blur=True)
 out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
 put(out,output_resolution=u.IntPoint(int(o['w']),int(o['h'])),output_directory=u.DirectoryPath(path=(base/tag).as_posix()),file_name_format=tag+key+'_{frame_number}')
 assert A.save_loaded_asset(q,False)
u.log_warning('FULL_OK')
