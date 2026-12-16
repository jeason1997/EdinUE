import os
import bpy,math,mathutils,json,numpy as np
s=bpy.context.scene
for ob in s.objects:
 if ob.type!='MESH':continue
 if any(m and 'After the shower' in m.name for m in ob.data.materials):
  print('WATER',ob.name,len(ob.data.polygons),[(a.name,a.domain,a.data_type) for a in ob.data.attributes],list(ob.data.uv_layers.keys()),flush=True)
  if ob.data.uv_layers:print('uv',list(ob.data.uv_layers[0].data[0].uv))
sc=bpy.data.scenes.new('Sky');bpy.context.window.scene=sc;sc.world=s.world.copy()
sc.render.engine='CYCLES';sc.cycles.samples=2;sc.cycles.use_denoising=False
sc.render.resolution_x=2048;sc.render.resolution_y=1024;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='HDR'
cam=bpy.data.cameras.new('HDR');cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR'
ob=bpy.data.objects.new('SkyCamera',cam);sc.collection.objects.link(ob);sc.camera=ob
ob.rotation_euler=(math.pi/2,0,math.pi/2)
nt=sc.world.node_tree
for label,name in [('Soft ambient','Calton'),('Visible overcast','CloudCover')]:
 n=next(i for i in nt.nodes if i.label==label)
 nt.links.new(n.outputs[0],next(i for i in nt.nodes if i.type=='OUTPUT_WORLD').inputs[0])
 sc.render.filepath=os.environ['EDIN_ROOT']+'/'+name+'.hdr'
 bpy.ops.render.render(write_still=True,scene=sc.name)
