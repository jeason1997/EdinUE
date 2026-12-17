"""Create independent camera maps and sequences. Leave BridgeView and its bindings intact."""
from pathlib import Path
import json,os,math,gc
import unreal as u
root=Path(os.environ['EDIN_ROOT'])
A=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
E=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
folder='/Game/Folio/'
cams=json.loads((root/'Work/album.json').read_text())
parts=json.loads((root/'Work/World/parts.json').read_text())
lights=json.loads((root/'Work/World/all_lights.json').read_text())
fixtures=json.loads((root/'Work/World/fixtures.json').read_text())
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def copy_asset(src,dest):
 return A.load_asset(dest) if A.does_asset_exist(dest) else A.duplicate_asset(src,dest)
def setup(key):
 info=cams[key];bit=0 if key=='01' else 1<<(int(key)-2)
 if key=='09':bit|=256  # Include the bar behind the shopfront.
 name=folder+'City'+key
 first=not A.does_asset_exist(name)
 if first:assert L.new_level_from_template(name,'/Game/BridgeView')
 else:assert L.load_level(name)
 existing={}
 for actor in E.get_all_level_actors():
  label=actor.get_actor_label()
  if (key!='01' and (label.startswith('Bridge_') or label=='VehicleGlazing')) or label.startswith('Gate'):
   E.destroy_actor(actor);continue
  if fixtures.get(label,0)&bit:
   E.destroy_actor(actor);continue
  if label=='VehicleGlazing':
   actor.static_mesh_component.modify()
   actor.static_mesh_component.set_material(0,A.load_asset(folder+'Windscreen'+key))
  existing[label]=actor
  if isinstance(actor,u.StaticMeshActor) and actor.get_actor_scale3d().x>2000:
   sm=actor.static_mesh_component
   sm.modify();actor.modify()
   sm.set_material(0,A.load_asset(folder+'WeatherSky'))
   setp(sm,visible_in_ray_tracing=True,cast_shadow=False)
   u.log_warning('CLOUD_DOME '+label)
  if isinstance(actor,u.SkyLight) and key!='10':
   sky=actor.get_component_by_class(u.SkyLightComponent)
   sky.modify()
   setp(sky,cubemap=A.load_asset('/Game/CloudCover'))
   setp(sky,cubemap_resolution=1024)
   sky.set_intensity(1.45)
   sky.set_light_color(u.LinearColor(1.,.922,.87,1.))
  if isinstance(actor,u.CineCameraActor):cam=actor
 for l in lights:
  x,y,z=l['p'];label='Calton_'+l['name']
  beam=l['name'].startswith('Dipped beam')
  brake=l['name'].startswith('Brake glow')
  if beam or brake:
   # 恢复朝向，车尾的红光不能从车头这一侧照出来。
   if label in existing:E.destroy_actor(existing[label])
   dx,dy,dz=l['d']
   rot=u.Rotator(pitch=math.degrees(math.asin(max(-1,min(1,dz)))),yaw=math.degrees(math.atan2(-dy,dx)),roll=0)
   ob=E.spawn_actor_from_class(u.SpotLight,u.Vector(x*100,-y*100,z*100),rot)
   ob.set_actor_label(label)
   c=ob.get_component_by_class(u.SpotLightComponent)
   c.set_mobility(u.ComponentMobility.MOVABLE)
   setp(c,intensity_units=u.LightUnits.LUMENS,attenuation_radius=2600.,source_radius=5.5 if beam else 4.,cast_shadows=True,inner_cone_angle=30.,outer_cone_angle=75.)
   c.set_light_color(u.LinearColor(*l['c'],1));c.set_intensity(l['energy']*(.27 if beam else .24))
   continue
  if label in existing or l['type']=='SUN' or l['energy']<.25 or z<50 or y>460:continue
  ob=E.spawn_actor_from_class(u.PointLight,u.Vector(x*100,-y*100,z*100))
  ob.set_actor_label(label)
  c=ob.get_component_by_class(u.PointLightComponent)
  c.set_mobility(u.ComponentMobility.MOVABLE)
  setp(c,intensity_units=u.LightUnits.LUMENS,attenuation_radius=min(950,155+math.sqrt(l['energy'])*90),source_radius=min(35,max(3,l['r']*75)),cast_shadows=l['energy']>10)
  c.set_light_color(u.LinearColor(*l['c'],1))
  c.set_intensity(l['energy']*1.5)
 cam.modify()
 x,y,z=info['p']
 dx,dy,dz=info['direction']
 rot=u.Rotator(pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy))),yaw=math.degrees(math.atan2(-dy,dx)),roll=0)
 cam.set_actor_location_and_rotation(u.Vector(x*100,-y*100,z*100),rot,False,True)
 setp(cam,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
 comp=cam.get_cine_camera_component();comp.modify()
 film=u.CameraFilmbackSettings()
 setp(film,sensor_width=float(info['sw']),sensor_height=info['sw']*info['h']/info['w'],sensor_vertical_offset=info['shift'])
 setp(comp,filmback=film,current_focal_length=info['mm'],current_aperture=info['fstop'],constrain_aspect_ratio=True)
 focus=u.CameraFocusSettings()
 setp(focus,focus_method=u.CameraFocusMethod.MANUAL,manual_focus_distance=100*info['focus'])
 setp(comp,focus_settings=focus)
 pp=comp.get_editor_property('post_process_settings')
 setp(pp,override_auto_exposure_bias=True,auto_exposure_bias=info['ev']+(-.32 if key=='10' else .006))
 if key!='10':
  setp(pp,override_color_gain_shadows=True,color_gain_shadows=u.Vector4(.95,.98,1.065,1.),override_color_gain_highlights=True,color_gain_highlights=u.Vector4(1.032,1.,.976,1.))
 setp(comp,post_process_settings=pp)
 mats={'Block':A.load_asset('/Game/Facade' if key=='01' else folder+'Block'+key),'Fleet':A.load_asset('/Game/Fleet'),'AutoGlass':A.load_asset(folder+'Windscreen'+key)}
 assert all(mats.values())
 count=0
 for part,item in parts.items():
  if not item['bits']&bit:continue
  mesh=A.load_asset(folder+'Geometry/'+part)
  assert mesh,part
  ob=E.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
  ob.set_actor_label(part)
  sm=ob.static_mesh_component;sm.set_static_mesh(mesh);sm.set_material(0,mats[item['mat']])
  if item['mat']=='AutoGlass':setp(sm,cast_shadow=False)
  ob.set_actor_location(u.Vector(0,0,0),False,True)
  count+=item['tris']
 if key in ('09','12','13'):
  ob=E.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
  ob.set_actor_label('Gate_ClearPane')
  sm=ob.static_mesh_component
  sm.set_static_mesh(A.load_asset(folder+('Tavern' if key=='09' else 'Lantern')))
  sm.set_material(0,A.load_asset(folder+'ClearPane'));setp(sm,cast_shadow=False)
  ob.set_actor_location(u.Vector(0,0,0),False,True)
 assert L.save_current_level()
 seqname='Cut'+key
 if not A.does_asset_exist(folder+seqname):
  seq=T.create_asset(seqname,folder[:-1],u.LevelSequence,u.LevelSequenceFactoryNew())
  seq.set_playback_end(1)
  binding=seq.add_possessable(cam)
  cut=seq.add_track(u.MovieSceneCameraCutTrack).add_section()
  cut.set_start_frame(-1);cut.set_end_frame(1)
  bid=u.MovieSceneObjectBindingID();bid.set_editor_property('Guid',binding.get_id())
  cut.set_editor_property('CameraBindingID',bid)
  assert A.save_loaded_asset(seq,False)
 for preset,src,scale in [('Frame','PathNative',1),('Test','Proof',.25)]:
  cfg=copy_asset('/Game/'+src,folder+preset+key)
  out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
  setp(out,output_resolution=u.IntPoint(round(info['w']*scale),round(info['h']*scale)),output_directory=u.DirectoryPath(path=(root/('Images/Album' if scale==1 else 'Work/Tests')).as_posix()),file_name_format=('Path' if scale==1 else 'Test')+key+'_{frame_number}')
  if scale<1:
   aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
   setp(aa,spatial_sample_count=48)
  assert A.save_loaded_asset(cfg,False)
 u.log_warning('GATE_READY '+key+' '+str(count))
for key in os.environ['EDIN_VIEWS'].split():
 setup(key)
 gc.collect()
 u.SystemLibrary.collect_garbage()
u.log_warning('ALBUM_OK')
