"""只读对照原始 Prints 工程的有效渲染设置。"""
import bpy,os,json,collections
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
def vals(obj,keys):
 return {key:getattr(obj,key,None) for key in keys.split()}
d={}
for sc in bpy.data.scenes:
 if not sc.name[:2].isdigit():continue
 c=sc.camera.data
 d[sc.name[:2]]=dict(camera=vals(c,'lens shift_x shift_y sensor_fit sensor_height sensor_width clip_start clip_end'),dof=vals(c.dof,'use_dof aperture_fstop aperture_blades aperture_rotation focus_distance'),render=vals(sc.render,'engine use_simplify resolution_percentage resolution_x resolution_y use_motion_blur film_transparent'),cycles=vals(sc.cycles,'samples max_bounces diffuse_bounces glossy_bounces transparent_max_bounces transmission_bounces volume_bounces sample_clamp_indirect sample_clamp_direct use_denoising use_adaptive_sampling adaptive_threshold'),color=vals(sc.view_settings,'look exposure view_transform gamma'),world=sc.world.name)
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('01'))
lights={o.name:vals(o.data,'type use_custom_distance cutoff_distance shape spread use_shadow use_shadow_jitter energy normalize size size_y angle diffuse_factor specular_factor') for o in s.objects if o.type=='LIGHT' and not o.hide_render}
(base/'AuthorSettings.json').write_text(json.dumps(dict(cameras=d,lights=lights),indent=2,ensure_ascii=False),encoding='utf8')
print('FULL_OK',len(lights),len(d))
