"""Bake diffuse pigment only, with no light, reflection, AO, sky, shadows or compositing."""
import os,bpy,numpy as np
from pathlib import Path
root=Path(os.environ['EDIN_ROOT'])
out=root/'Work/World'
cameras={s.name[:2]:s.camera for s in bpy.data.scenes if s.name[:2].isdigit()}
s=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
bpy.context.window.scene=s
for other in list(bpy.data.scenes):
 if other!=s:bpy.data.scenes.remove(other)
bpy.data.orphans_purge(do_recursive=True)
for m in bpy.data.materials:
 if not m.node_tree:continue
 nt=m.node_tree
 target=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
 if not target:continue
 p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 em=nt.nodes.new('ShaderNodeEmission')
 if p and p.inputs['Base Color'].is_linked:
  nt.links.new(p.inputs['Base Color'].links[0].from_socket,em.inputs[0])
 else:em.inputs[0].default_value=p.inputs['Base Color'].default_value if p else m.diffuse_color
 nt.links.new(em.outputs[0],target.inputs[0])
s.render.use_compositing=False
s.world=None
s.render.film_transparent=True
s.cycles.device='CPU'
s.cycles.samples=3
s.cycles.max_bounces=0
s.cycles.use_denoising=False
s.render.use_persistent_data=False
s.render.threads_mode='FIXED';s.render.threads=12
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_depth='8'
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0
s.view_settings.gamma=1
s.cycles.texture_limit_render='2048'
objs=[o for o in s.objects if not o.hide_render and o.type in ('MESH','FONT','CURVE')]
bounds=np.array([np.array(o.bound_box)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3] for o in objs])
for obj in s.objects:
 if obj.type=='LIGHT':obj.hide_render=True
for key in os.getenv('EDIN_VIEWS',' '.join(sorted(cameras)[1:])).split():
 dest=out/f'Pigment{key}.png'
 if dest.exists():continue
 cam=s.camera=cameras[key]
 cam.data.dof.use_dof=False
 w,h=cam['Plate width'],cam['Plate height']
 s.render.resolution_x=int(w);s.render.resolution_y=int(h)
 view=np.array(cam.matrix_world.inverted())
 x,y,z=np.moveaxis(bounds@view[:3,:3].T+view[:3,3],2,0)
 z=-z
 half=18/cam.data.lens
 y-=2*z*cam.data.shift_y*half
 keep=(z.max(1)>0)&(z.min(1)<600)
 for side,extent in [(x,half),(y,half*h/w)]:
  keep&=((side+z*extent).max(1)>=-.25)&((side-z*extent).min(1)<=.25)
 for o,k in zip(objs,keep):o.hide_render=not k
 s.render.filepath=str(out/f'pending{key}.png')
 print('PIGMENT',key,keep.sum(),flush=True)
 bpy.ops.render.render(write_still=True,scene=s.name)
 Path(s.render.filepath).replace(dest)
print('PIGMENTS_DONE',flush=True)
