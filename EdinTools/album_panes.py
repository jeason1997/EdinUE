"""从已导出的原几何提取透明灯罩和酒馆玻璃。"""
import bpy,os,numpy as np
from pathlib import Path
world=Path(os.environ['EDIN_ROOT'])/'Work/World'
dst=world/'Panes'
dst.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
groups={'Lantern':[],'Tavern':[]}
for f in sorted(world.glob('bucket*.bin')):
 a=np.fromfile(f,dtype='f').reshape(-1,15)
 p=a[a[:,13]==1,:9].reshape(-1,3,3)
 for name,c,r in [('Lantern',[26.77,286.62,88],[.36,.36,.32]),('Tavern',[33.15,239.8,75],[.35,3.4,1.5])]:
  keep=(abs(p-c)<r).all((1,2))
  if keep.any():groups[name].append(p[keep])
for name,blocks in groups.items():
 v,t=np.unique(np.concatenate(blocks).reshape(-1,3),axis=0,return_inverse=True)
 me=bpy.data.meshes.new(name)
 me.from_pydata(v.tolist(),[],t.reshape(-1,3).tolist())
 ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);ob.select_set(True)
 print(name,len(me.polygons))
 bpy.ops.export_scene.fbx(filepath=str(dst/(name+'.fbx')),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Z',axis_up='Y')
 ob.select_set(False)
