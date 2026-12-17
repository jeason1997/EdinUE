"""每个可复用网格仅写一份 FBX，不依据机位删面。额外 UV 携带面属性和局部坐标。"""
import numpy as np,bpy,os,json
from pathlib import Path
base=Path(os.environ['EDIN_ROOT'])/'Work/Full'
dest=base/'FBX';dest.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
slots={}
def slot(i):
 if i not in slots:slots[i]=bpy.data.materials.new(f'Slot_{i:04}')
 return slots[i]
def export(path):
 target=dest/(path.stem+'.fbx')
 with np.load(path) as a:
  t=a['t'];idx=a['slot']
  ids=np.unique(idx)
  info=dict(slots=ids.tolist(),tris=len(t))
  if not len(t) or target.is_file():return info
  v=a['v'];n=a['n'];uv=a['uv'];att=a['attr']
 me=bpy.data.meshes.new(path.stem)
 me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
 me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.ravel())
 me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i'))
 me.update()
 for i in ids:me.materials.append(slot(i))
 me.polygons.foreach_set('material_index',np.searchsorted(ids,idx).astype('i'))
 me.shade_smooth()
 me.normals_split_custom_set(n.reshape(-1,3))
 def layer(name,vals):
  vals=np.ascontiguousarray(vals,dtype='f').reshape(-1,2)
  vals[:,1]=1-vals[:,1]
  me.uv_layers.new(name=name,do_init=False).uv.foreach_set('vector',vals.ravel())
 pos=v[t.ravel()]
 gen=(pos-v.min(0))/np.maximum(np.ptp(v,axis=0),1e-6)
 layer('Meters',uv if uv.size else np.zeros((len(pos),2),'f'))
 layer('QuarryPatina',np.repeat(att,3,axis=0))
 layer('LocalXY',pos[:,:2])
 layer('LocalZ_GenX',np.stack([pos[:,2],gen[:,0]],1))
 layer('GenYZ',gen[:,1:])
 ob=bpy.data.objects.new(path.stem,me);bpy.context.scene.collection.objects.link(ob)
 ob.select_set(True)
 tmp=target.with_suffix('.part.fbx')
 bpy.ops.export_scene.fbx(filepath=str(tmp),use_selection=True,object_types={'MESH'},bake_anim=False,mesh_smooth_type='OFF',use_mesh_modifiers=False,axis_forward='-Z',axis_up='Y',path_mode='STRIP')
 tmp.replace(target)
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
 return info
info={}
for path in sorted((base/'Meshes').glob('M*.npz')):
 info[path.stem]=export(path)
 if len(info)%100==0:print('PACK',len(info),flush=True)
(base/'Index.json').write_text(json.dumps(info))
print('PACK_DONE',len(info),sum(v['tris'] for v in info.values()))
