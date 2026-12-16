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
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
def copy_asset(src,dest):
 return A.load_asset(dest) if A.does_asset_exist(dest) else A.duplicate_asset(src,dest)
def setup(key):
 info=cams[key];bit=1<<(int(key)-2)
 if key=='09':bit|=256  # Include the bar behind the shopfront.
 name=folder+'City'+key
 first=not A.does_asset_exist(name)
 if first:assert L.new_level_from_template(name,'/Game/BridgeView')
 else:assert L.load_level(name)
 existing=set()
 for actor in E.get_all_level_actors():
  label=actor.get_actor_label()
  if label.startswith('Bridge_') or label=='VehicleGlazing' or label.startswith('Gate'):
   E.destroy_actor(actor);continue
  existing.add(label)
  if isinstance(actor,u.SkyLight) and key!='10':
   sky=actor.get_component_by_class(u.SkyLightComponent)
   sky.modify()
   setp(sky,cubemap=A.load_asset('/Game/CloudCover'))
   sky.set_intensity(1.32)
   sky.set_light_color(u.LinearColor(1.,.927,.846,1.))
  if isinstance(actor,u.CineCameraActor):cam=actor
 for l in lights:
  x,y,z=l['p'];label='Calton_'+l['name']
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
 setp(comp,post_process_settings=pp)
 mats={'Block':A.load_asset(folder+'Block'+key),'Fleet':A.load_asset('/Game/Fleet'),'AutoGlass':A.load_asset('/Game/AutoGlass')}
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
   setp(aa,spatial_sample_count=12)
  assert A.save_loaded_asset(cfg,False)
 u.log_warning('GATE_READY '+key+' '+str(count))
for key in os.environ['EDIN_VIEWS'].split():
 setup(key)
 gc.collect()
 u.SystemLibrary.collect_garbage()
u.log_warning('ALBUM_OK')
