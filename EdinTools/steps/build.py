import os
import unreal as u,os
A=u.EditorAssetLibrary
T=u.AssetToolsHelpers.get_asset_tools()
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def asset(name,cls,fac):
 return A.load_asset('/Game/'+name) if A.does_asset_exist('/Game/'+name) else T.create_asset(name,'/Game',cls,fac())
def save(o):A.save_loaded_asset(o,False)
def spawn(cls,xyz=(0,0,0),pitch=0,yaw=0):
 return E.spawn_actor_from_class(cls,u.Vector(*xyz),u.Rotator(pitch=pitch,yaw=yaw,roll=0))
for name,samples in [('Lumen',1),('Path',512)]:
 cfg=asset(name,u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory)
 add=cfg.find_or_add_setting_by_class
 out=add(u.MoviePipelineOutputSetting)
 setp(out,output_directory=u.DirectoryPath(path=os.environ['EDIN_ROOT']+'/Images'),file_name_format=name+'_{frame_number}',output_resolution=u.IntPoint(1244,1554),override_existing_output=True)
 add(u.MoviePipelineImageSequenceOutput_PNG)
 add(u.MoviePipelineDeferredPassBase if samples==1 else u.MoviePipelineDeferredPass_PathTracer)
 aa=add(u.MoviePipelineAntiAliasingSetting)
 setp(aa,spatial_sample_count=samples,temporal_sample_count=1,engine_warm_up_count=32 if samples==1 else 2,render_warm_up_frames=True,render_warm_up_count=8 if samples==1 else 0,override_anti_aliasing=True,anti_aliasing_method=u.AntiAliasingMethod.AAM_TSR if samples==1 else u.AntiAliasingMethod.AAM_NONE)
 save(cfg)
if not A.does_asset_exist('/Game/Calton'):
 task=u.AssetImportTask();setp(task,filename=os.environ['EDIN_ROOT']+'/Calton.hdr',destination_path='/Game',automated=True,save=True)
 T.import_asset_tasks([task])
sky=A.load_asset('/Game/Calton')
mat=asset('Facade',u.Material,u.MaterialFactoryNew)
M=u.MaterialEditingLibrary;M.delete_all_material_expressions(mat)
setp(mat,two_sided=True)
def expr(c,x,y):return M.create_material_expression(mat,c,x,y)
v=expr(u.MaterialExpressionVertexColor,-600,0)
M.connect_material_property(v,'',u.MaterialProperty.MP_BASE_COLOR)
M.connect_material_property(v,'A',u.MaterialProperty.MP_ROUGHNESS)
M.recompile_material(mat);save(mat)
if A.does_asset_exist('/Game/BridgeView'):L.load_level('/Game/BridgeView')
else:L.new_level('/Game/BridgeView')
for actor in E.get_all_level_actors():
 if isinstance(actor,(u.StaticMeshActor,u.CameraActor,u.DirectionalLight,u.SkyLight)):E.destroy_actor(actor)
cam=spawn(u.CineCameraActor,(0,0,6577),3.036,-90)
setp(cam,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
comp=cam.get_cine_camera_component()
film=comp.get_editor_property('filmback');setp(film,sensor_width=28.837,sensor_height=36.0)
setp(comp,filmback=film,current_focal_length=107.56,constrain_aspect_ratio=True)
focus=comp.get_editor_property('focus_settings');setp(focus,focus_method=u.CameraFocusMethod.DISABLE);setp(comp,focus_settings=focus)
pp=comp.get_editor_property('post_process_settings')
for k,val in dict(auto_exposure_min_brightness=0.,auto_exposure_max_brightness=0.,auto_exposure_bias=0.,motion_blur_amount=0.,vignette_intensity=.15,path_tracing_max_bounces=12,path_tracing_samples_per_pixel=512,path_tracing_enable_denoiser=True).items():
 try:setp(pp,**{'override_'+k:True,k:val})
 except Exception as ex:u.log_warning(str(ex))
setp(comp,post_process_settings=pp)
sun=spawn(u.DirectionalLight,(0,0,20000),-40,-130)
light=sun.get_component_by_class(u.DirectionalLightComponent)
light.set_mobility(u.ComponentMobility.MOVABLE);light.set_intensity(1.8);setp(light,light_source_angle=8.)
skyactor=spawn(u.SkyLight,(0,0,14000))
light=skyactor.get_component_by_class(u.SkyLightComponent)
light.set_mobility(u.ComponentMobility.MOVABLE);setp(light,source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=sky,lower_hemisphere_is_black=False);light.set_intensity(1.2)
dome=asset('Overcast',u.Material,u.MaterialFactoryNew)
M.delete_all_material_expressions(dome)
setp(dome,two_sided=True,shading_model=u.MaterialShadingModel.MSM_UNLIT)
c=M.create_material_expression(dome,u.MaterialExpressionConstant3Vector,-300,0)
setp(c,constant=u.LinearColor(1.25,1.4,1.55,1))
M.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR);M.recompile_material(dome);save(dome)
skyob=spawn(u.StaticMeshActor)
sm=skyob.static_mesh_component;sm.set_static_mesh(A.load_asset('/Engine/BasicShapes/Sphere'));sm.set_material(0,dome)
skyob.set_actor_scale3d(u.Vector(2500,2500,2500))
setp(sm,cast_shadow=False,visible_in_ray_tracing=False,affect_distance_field_lighting=False)
for i in range(23):
 mesh=A.load_asset('/Game/Stone/Street%03d'%i)
 assert mesh
 ob=spawn(u.StaticMeshActor)
 sm=ob.static_mesh_component;sm.set_static_mesh(mesh);sm.set_material(0,mat)
 ob.set_actor_label('Bridge_%03d'%i)
 ob.set_actor_location(u.Vector(0,0,0),False,True)
L.save_current_level()
import mrq_stills
if not A.does_asset_exist('/Game/View01'):
 seq=mrq_stills.create_sequence_from_selection('View01',1,'/Game',cam);save(seq)
u.log_warning('BRIDGE_READY')

