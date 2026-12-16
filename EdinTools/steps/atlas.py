import os
import bpy,math
s=bpy.context.scene
sc=bpy.data.scenes.new('Pavement');sc.world=None
mats=set()
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 if not any(m and m.name.startswith(('After rain  /','After the shower  /','Wet street  /')) for m in o.data.materials):continue
 if o.matrix_world.translation.y>250:continue
 print(o.name,flush=True)
 sc.collection.objects.link(o);mats.update(o.data.materials)
bpy.context.window.scene=sc
sc.render.engine='CYCLES';sc.cycles.samples=2;sc.cycles.use_denoising=False
sc.render.resolution_x=1024;sc.render.resolution_y=4096;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='8';sc.view_settings.view_transform='Raw'
sc.render.use_simplify=True;sc.render.simplify_subdivision_render=0;sc.cycles.texture_limit_render='1024'
cam=bpy.data.cameras.new('Down');cam.type='ORTHO';cam.ortho_scale=160
ob=bpy.data.objects.new('Atlas',cam);sc.collection.objects.link(ob);sc.camera=ob;ob.location=(0,80,120)
for m in mats:
 if not m or not m.node_tree:continue
 nt=m.node_tree
 p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
 if not p or not out:continue
 print('MATERIAL',m.name,flush=True)
 em=nt.nodes.new('ShaderNodeEmission');cmb=nt.nodes.new('ShaderNodeCombineXYZ')
 nt.links.new(em.outputs[0],out.inputs[0]);nt.links.new(cmb.outputs[0],em.inputs[0])
 def assign(socket,target,mul):
  if socket.is_linked:
   f=nt.nodes.new('ShaderNodeMath');f.operation='MULTIPLY';f.inputs[1].default_value=mul
   nt.links.new(socket.links[0].from_socket,f.inputs[0]);nt.links.new(f.outputs[0],target)
  else:
   x=socket.default_value;target.default_value=(x if isinstance(x,float) else x[1])*mul
 if 'After the shower' in m.name:
  assign(p.inputs['Roughness'],cmb.inputs[1],1)
  cmb.inputs[0].default_value=.12;cmb.inputs[2].default_value=1
 else:
  assign(p.inputs['Base Color'],cmb.inputs[0],4)
  assign(p.inputs['Coat Roughness'],cmb.inputs[1],1)
  assign(p.inputs['Coat Weight'],cmb.inputs[2],1)
sc.render.filepath=os.environ['EDIN_ROOT']+'/WetMap.png'
bpy.ops.render.render(write_still=True,scene=sc.name)
