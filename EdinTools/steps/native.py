import os
import bpy,time
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type=os.environ.get('CYCLES_BACKEND','OPTIX')
p.refresh_devices()
for d in p.devices:d.use=d.type==p.compute_device_type
print('ENABLED',[(d.name,d.type) for d in p.devices if d.use],flush=True)
if p.compute_device_type!='NONE' and not any(d.use for d in p.devices):raise RuntimeError('No matching Cycles device. Set CYCLES_BACKEND=NONE for CPU.')

s=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
bpy.context.window.scene=s
for other in list(bpy.data.scenes):
 if other!=s:bpy.data.scenes.remove(other)
bpy.data.orphans_purge(do_recursive=True)
s.cycles.device='GPU' if p.compute_device_type!='NONE' else 'CPU'
s.cycles.denoising_use_gpu=False
s.render.use_persistent_data=False
s.render.resolution_percentage=100
s.render.use_simplify=False
s.render.image_settings.file_format='PNG'
s.render.filepath=os.environ['EDIN_ROOT']+'/Images/CyclesNative.png'
print('NATIVE',s.render.resolution_x,s.render.resolution_y,s.cycles.samples,s.cycles.max_bounces,s.render.image_settings.color_depth,sum(m.type=='BEVEL' and m.show_render for o in s.objects for m in o.modifiers),flush=True)
t=time.time()
bpy.ops.render.render(write_still=True,scene=s.name)
print('DONE',time.time()-t,flush=True)
