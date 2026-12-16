import os
import unreal as u,json,math
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])
A=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def save(o):A.save_loaded_asset(o,False)
def asset(n,cls,fac):return A.load_asset('/Game/'+n) if A.does_asset_exist('/Game/'+n) else T.create_asset(n,'/Game',cls,fac())
def glow(name,cc):
 m=asset(name,u.Material,u.MaterialFactoryNew)
 M.delete_all_material_expressions(m);setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True)
 n=M.create_material_expression(m,u.MaterialExpressionConstant3Vector,-400,-200);setp(n,constant=u.LinearColor(*cc,1));M.connect_material_property(n,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 M.recompile_material(m);save(m);return m
bulb=glow('Tungsten',[5.2,2.16,.56])
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.EditorActorSubsystem)
L.load_level('/Game/BridgeView')
for o in E.get_all_level_actors():
 if o.get_actor_label().startswith('Calton_'):E.destroy_actor(o);continue
 if isinstance(o,u.CineCameraActor):
  comp=o.get_cine_camera_component();comp.modify()
  pp=comp.get_editor_property('post_process_settings')
  for k,val in dict(auto_exposure_bias=.68,bloom_intensity=.34,bloom_threshold=1.51,color_saturation=u.Vector4(1.,1.,1.,.87),color_contrast=u.Vector4(1.,1.,1.,.93),color_gain=u.Vector4(1.06,1.,.975,1.),color_offset=u.Vector4(.003,.003,.004,0.)).items():
   setp(pp,**{'override_'+k:True,k:val})
  setp(comp,post_process_settings=pp)
 if isinstance(o,u.DirectionalLight):
  light=o.get_component_by_class(u.DirectionalLightComponent);light.modify()
  o.set_actor_rotation(u.Rotator(pitch=-26,yaw=-48,roll=0),False)
  light.set_intensity(.541);light.set_light_color(u.LinearColor(1,.81,.621,1));setp(light,light_source_angle=20.)
 if isinstance(o,u.SkyLight):
  light=o.get_component_by_class(u.SkyLightComponent);light.modify();setp(light,cubemap=A.load_asset('/Game/Calton'));light.set_intensity(1.03);light.set_light_color(u.LinearColor(1,1,1,1))
sphere=A.load_asset('/Engine/BasicShapes/Sphere')
cnt=0
for i,l in enumerate(json.loads((base/'lighting.json').read_text(encoding='utf-8'))):
 x,y,z=l['p'];name=l['name'].split('.')[0];watts=l['energy']
 if l['type']=='SUN' or abs(x)>.146*y+2 or y<7 or z<56 or y>350 or watts<.25:continue
 pos=u.Vector(x*100,-y*100,z*100)
 ob=E.spawn_actor_from_class(u.PointLight,pos);ob.set_actor_label('Calton_'+l['name'])
 c=ob.get_component_by_class(u.PointLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE)
 car=name in ('Dipped beam','Brake glow')
 setp(c,intensity_units=u.LightUnits.LUMENS,attenuation_radius=min(950,155+math.sqrt(watts)*90),source_radius=min(35,max(3,l['r']*75)),cast_shadows=not car and watts>10)
 c.set_light_color(u.LinearColor(*l['c'],1));c.set_intensity(watts*(2.5 if car else 1.5))
 cnt+=1
 if name in ('gaslight','Suspended lamp','Amber in the bracket','Court lantern','Apricot mantle','Soffit lamp','Votive','Deck light'):
  b=E.spawn_actor_from_class(u.StaticMeshActor,pos);b.set_actor_label('Calton_Bulb'+str(i))
  sm=b.static_mesh_component;sm.set_static_mesh(sphere);sm.set_material(0,bulb);setp(sm,cast_shadow=False)
  b.set_actor_location(pos,False,True);b.set_actor_scale3d(u.Vector(.145,.145,.203))
assert L.save_current_level()
cfg=asset('Proof',u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory)
out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
setp(out,output_directory=u.DirectoryPath(path=os.environ['EDIN_ROOT']+'/Work/Tests'),file_name_format='Proof_{frame_number}',output_resolution=u.IntPoint(622,776),override_existing_output=True)
cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPass_PathTracer)
aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
setp(aa,spatial_sample_count=48,temporal_sample_count=1,engine_warm_up_count=2,render_warm_up_frames=True,render_warm_up_count=0,override_anti_aliasing=True,anti_aliasing_method=u.AntiAliasingMethod.AAM_NONE)
save(cfg)
u.log_warning('LIGHT_READY '+str(cnt))
