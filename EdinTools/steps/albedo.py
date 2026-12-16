import os
import bpy,numpy as np
s=bpy.context.scene
sc=bpy.data.scenes.new('Architectural reflectance');sc.world=None
sc.camera=s.camera;sc.collection.objects.link(s.camera)
mats=set()
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 M=np.array(o.matrix_world);bb=np.array(o.bound_box)@M[:3,:3].T+M[:3,3]
 lo=bb.min(0);hi=bb.max(0)
 if hi[1]<108 or lo[1]>520 or hi[2]<61 or lo[0]>.151*hi[1] or hi[0]<-.151*hi[1]:continue
 if any(m and m.name.startswith(('Traffic','After rain','After the shower','Wet street','Walkers')) for m in o.data.materials):continue
 sc.collection.objects.link(o);mats.update(o.data.materials)
bpy.context.window.scene=sc
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.render.resolution_x=2488;sc.render.resolution_y=3106;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8';sc.view_settings.view_transform='Standard'
sc.render.use_simplify=True;sc.render.simplify_subdivision_render=0;sc.cycles.texture_limit_render='2048'
sc.camera.data.dof.use_dof=False
print(len(sc.objects),len(mats),flush=True)
for m in mats:
 if not m or not m.node_tree:continue
 nt=m.node_tree
 p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
 if not out:continue
 em=nt.nodes.new('ShaderNodeEmission');nt.links.new(em.outputs[0],out.inputs[0])
 if p and p.inputs['Base Color'].is_linked:nt.links.new(p.inputs['Base Color'].links[0].from_socket,em.inputs[0])
 else:em.inputs[0].default_value=m.diffuse_color
sc.render.filepath=os.environ['EDIN_ROOT']+'/FacadeColor.png'
bpy.ops.render.render(write_still=True,scene=sc.name)
