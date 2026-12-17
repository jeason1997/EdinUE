"""只更新共享光源，不重建实例或打断相机绑定。"""
import unreal as u,os,json
from pathlib import Path
root=Path(os.environ['EDIN_ROOT'])
exec((root/'EdinTools/faithful/light.py').read_text(encoding='utf8'))
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/FullView')
lights={o['name']:o for o in json.loads((root/'Work/Full/Lights.json').read_text(encoding='utf8'))}
count=0
for a in E.get_all_level_actors():
 if isinstance(a,u.SkyLight):
  c=a.get_component_by_class(u.SkyLightComponent);c.modify();c.set_intensity(sky_power)
 elif isinstance(a,(u.PointLight,u.RectLight,u.DirectionalLight)):
  o=lights[a.get_actor_label()]
  c=a.get_component_by_class(u.LightComponent);c.modify();c.set_intensity(intensity(o['kind'],o['energy']));count+=1
assert count==len(lights)
assert L.save_current_level()
u.log_warning('FULL_OK')
