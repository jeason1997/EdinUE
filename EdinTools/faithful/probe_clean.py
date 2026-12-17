"""在同一组样本上验证原始材质和原生 USD 导出能力。"""
import bpy,sys,os,json
from pathlib import Path
root=Path(os.environ['EDIN_ROOT'])
out=root/'Work/Full'
sys.path.insert(0,str(root/'src'))
import finishes
bpy.ops.wm.read_factory_settings(use_empty=True)
for i,key in enumerate(['rainsteps','traffic_backlight','station_oak','tarmac','street_water','pub_elm']):
 try:m=finishes.make(key)
 except Exception as e:print(key,e);continue
 m.name='Sample_'+key
 print(key,m.name,len(m.node_tree.nodes),flush=True)
 bpy.ops.mesh.primitive_cube_add(size=1,location=(i*1.4,0,0))
 ob=bpy.context.object;ob.name=key;ob.data.materials.append(m)
 for k in ['Quarry','Patina']:
  a=ob.data.attributes.new(k,'FLOAT','FACE')
  for v in a.data:v.value=.8
bpy.ops.wm.usd_export(filepath=str(out/'study_clean.usda'),generate_materialx_network=True,generate_preview_surface=False,export_textures_mode='NEW',convert_world_material=False)
