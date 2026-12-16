"""Render the remaining original Prints cameras at full resolution, sharing the scene BVH."""
from pathlib import Path
import bpy,os,json,time,math
from mathutils import Vector
root=Path(os.environ['EDIN_ROOT'])
out=root/'Images'/'Album'
out.mkdir(exist_ok=True,parents=True)
sources={s.name[:2]:s for s in bpy.data.scenes if s.name[:2].isdigit()}
assert len(sources)==14
s=sources['01']
bpy.context.window.scene=s
cameras={}
views={}
for key,sc in sorted(sources.items()):
    c=sc.camera
    d=c.data
    w,h=sc.render.resolution_x,sc.render.resolution_y
    forward=c.matrix_world.to_quaternion()@Vector((0,0,-1))
    sw=d.sensor_width if d.sensor_fit=='HORIZONTAL' else d.sensor_height*w/h
    cameras[key]=dict(p=list(c.matrix_world.translation),direction=list(forward),w=w,h=h,mm=d.lens,sw=sw,shift=d.shift_y*d.sensor_width,ev=sc.view_settings.exposure,focus=d.dof.focus_distance,fstop=d.dof.aperture_fstop,samples=sc.cycles.samples)
    views[key]=(c,sc.view_settings.look)
(root/'Work'/'album.json').write_text(json.dumps(cameras,indent=2))
if not os.getenv('EDIN_METADATA_ONLY'):
    for other in list(bpy.data.scenes):
        if other!=s:bpy.data.scenes.remove(other)
    bpy.data.orphans_purge(do_recursive=True)
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type=os.getenv('CYCLES_BACKEND','OPTIX')
    p.refresh_devices()
    for d in p.devices:d.use=d.type==p.compute_device_type
    if p.compute_device_type!='NONE' and not any(d.use for d in p.devices):raise RuntimeError('Missing GPU')
    s.cycles.device='CPU' if p.compute_device_type=='NONE' else 'GPU'
    s.cycles.denoising_use_gpu=False
    s.render.use_persistent_data=True
    s.render.resolution_percentage=100
    s.render.use_simplify=False
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='16'
    for key in os.getenv('EDIN_VIEWS',' '.join(sorted(views)[1:])).split():
        dest=out/f'Cycles{key}.png'
        if dest.exists():continue
        t=time.time()
        s.camera,s.view_settings.look=views[key]
        a=cameras[key]
        s.render.resolution_x=a['w']
        s.render.resolution_y=a['h']
        s.view_settings.exposure=a['ev']
        s.cycles.samples=a['samples']
        s.render.filepath=str(out/f'pending{key}.png')
        print('BEGIN',key,s.camera.name,a,flush=True)
        bpy.ops.render.render(write_still=True,scene=s.name)
        Path(s.render.filepath).replace(dest)
        print('FINISH',key,round(time.time()-t,1),flush=True)
