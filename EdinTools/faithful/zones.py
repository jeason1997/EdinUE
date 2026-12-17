"""在同一关卡实例化原始物体，所有相机共享材质和灯光。"""
import json,math,os,zlib
from pathlib import Path
import unreal as u
root=Path(os.environ['EDIN_ROOT']);base=root/'Work/Full'
def read(key):return json.loads((base/(key+'.json')).read_text(encoding='utf8'))
A=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
E=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def vec(p):return u.Vector(p[0]*100,-p[1]*100,p[2]*100)
def rotation(o):
 w,x,y,z=o['q']
 return u.Quat(-x,y,-z,w).rotator()
def aim(o):
 w,x,y,z=o['q']
 dx,dy,dz=-2*(x*z+w*y),-2*(y*z-w*x),2*(x*x+y*y)-1
 return u.Rotator(pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy))),yaw=math.degrees(math.atan2(-dy,dx)),roll=0.)
def spawn(cls,o,folder,rot=None):
 a=E.spawn_actor_from_class(cls,vec(o['p']),rot or rotation(o))
 a.set_actor_label(o['name']);a.set_folder_path(folder)
 return a
def build(key):
 global intensity,sky_power
 zone=read('Zones')[key]
 level='/Game/Zones/Street'+key
 if A.does_asset_exist(level):
  assert L.load_level(level)
  for a in E.get_all_level_actors():
   if isinstance(a,(u.StaticMeshActor,u.Light,u.SkyLight,u.CineCameraActor)):E.destroy_actor(a)
 else:assert L.new_level(level)
 mats={k:A.load_asset(v) for k,v in read('Bindings').items()}
 assert all(mats.values())
 actors=[read_actors[i] for i in zone['actors']]
 meshes={}
 for i,o in enumerate(actors):
  name=o['mesh']
  if name not in meshes:
   mesh=A.load_asset('/Game/City/Geometry/'+name)
   assert mesh,name
   meshes[name]=mesh,[int(s[5:]) for s in read('Imported/'+name)['slots']]
  mesh,slots=meshes[name]
  a=spawn(u.StaticMeshActor,o,'City/'+next(iter(o['groups']),'Objects').replace('/','_'))
  sm=a.static_mesh_component
  sm.set_static_mesh(mesh)
  for j,n in enumerate(slots):
   matkey=o['slots'][n]
   if matkey:sm.set_material(j,mats[matkey])
  a.set_actor_scale3d(u.Vector(*o['s']))
  a.set_actor_location_and_rotation(vec(o['p']),rotation(o),False,True)
  for j,v in enumerate([o['mist'],o['axle'],zlib.crc32(o['name'].encode())/4294967296]):
   sm.set_default_custom_primitive_data_float(j,v)
  w,x,y,z=o['q']
  rows=((1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),(2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),(2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))
  for k,row in enumerate(rows):
   scale=o['s'][k]
   sm.set_default_custom_primitive_data_vector4(4+4*k,u.Vector4(*[r/scale if abs(scale)>1e-8 else 0. for r in row],0.))
  if i%250==0:u.log_warning('FULL_ACTOR '+str(i))
 exec((root/'EdinTools/faithful/light.py').read_text(encoding='utf8'),globals())
 for i in zone['lights']:
  o=read_lights[i]
  kind=o['kind']
  cls={'POINT':u.PointLight,'SUN':u.DirectionalLight,'AREA':u.RectLight}[kind]
  a=spawn(cls,o,'Lights',aim(o))
  c=a.get_component_by_class(u.LightComponent)
  c.set_mobility(u.ComponentMobility.MOVABLE)
  power=o['energy']
  if kind=='SUN':
   setp(c,light_source_angle=math.degrees(o['angle']))
  else:
   setp(c,intensity_units=u.LightUnits.LUMENS,attenuation_radius=max(800.,math.sqrt(power)*250))
   if kind=='AREA':setp(c,source_width=max(1.,o['size']*100),source_height=max(1.,(o['height'] or o['size'])*100))
   else:setp(c,source_radius=o['radius']*100)
  c.set_light_color(u.LinearColor(*o['color'],1))
  c.set_intensity(intensity(kind,power))
 if not A.does_asset_exist('/Game/Calton'):
  task=u.AssetImportTask();setp(task,filename=str(root/'Calton.hdr'),destination_path='/Game',automated=True,save=True)
  T.import_asset_tasks([task])
 sky=E.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,14000)).get_component_by_class(u.SkyLightComponent)
 sky.set_mobility(u.ComponentMobility.MOVABLE)
 setp(sky,source_type=u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP,cubemap=A.load_asset('/Game/Calton'),lower_hemisphere_is_black=False,cubemap_resolution=1024)
 sky.set_intensity(sky_power)
 a=E.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
 sm=a.static_mesh_component;sm.set_static_mesh(A.load_asset('/Engine/BasicShapes/Sphere'))
 sm.set_material(0,A.load_asset('/Game/Folio/WeatherSky'));setp(sm,cast_shadow=False,visible_in_ray_tracing=True)
 a.set_actor_scale3d(u.Vector(2500,2500,2500))
 cams={}
 for o in [read('Cameras')[key]]:
  cam=spawn(u.CineCameraActor,o,'Cameras',aim(o));cams[key]=cam
  setp(cam,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
  comp=cam.get_cine_camera_component()
  film=u.CameraFilmbackSettings()
  setp(film,sensor_width=o['sw'],sensor_height=o['sw']*o['h']/o['w'],sensor_vertical_offset=o['shift'])
  setp(comp,filmback=film,current_focal_length=o['lens'],current_aperture=o['fstop'],constrain_aspect_ratio=True)
  focus=u.CameraFocusSettings()
  setp(focus,focus_method=u.CameraFocusMethod.MANUAL,manual_focus_distance=100*o['focus'])
  setp(comp,focus_settings=focus)
  pp=u.PostProcessSettings()
  for k,v in dict(auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,auto_exposure_apply_physical_camera_exposure=False,auto_exposure_bias=o['ev'],motion_blur_amount=0.,vignette_intensity=.15,path_tracing_max_bounces=12,path_tracing_samples_per_pixel=512,path_tracing_enable_denoiser=True).items():
   setp(pp,**{'override_'+k:True,k:v})
  setp(comp,post_process_settings=pp)
 assert L.save_current_level()
 u.log_warning('STREET_OK '+key)
read_actors=read('Actors')
read_lights=read('Lights')
for key in os.environ['ZONE_KEYS'].split():
 build(key)
 u.SystemLibrary.collect_garbage()
u.log_warning('FULL_OK')
