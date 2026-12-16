import unreal as u
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.get_editor_subsystem(u.EditorActorSubsystem)
L.load_level('/Game/BridgeView')
def setp(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
for o in E.get_all_level_actors():
 u.log_warning(o.get_actor_label()+' '+str(o.get_actor_location())+' '+str(o.get_actor_rotation()))
 if isinstance(o,u.CineCameraActor):
  comp=o.get_cine_camera_component()
  pp=comp.get_editor_property('post_process_settings')
  for k,val in dict(auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,auto_exposure_apply_physical_camera_exposure=False,auto_exposure_bias=0.,auto_exposure_min_brightness=1.,auto_exposure_max_brightness=1.).items():
   setp(pp,**{'override_'+k:True,k:val})
  setp(comp,post_process_settings=pp)
  o.set_actor_location_and_rotation(u.Vector(0,0,6577),u.Rotator(pitch=3.036,yaw=-90,roll=0),False,True)
L.save_current_level()
