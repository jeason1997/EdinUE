"""清点全区对象和几何复用，检查每一个摄影机是否共享同一集合。"""
import bpy,os,json,collections
from pathlib import Path
out=Path(os.environ['EDIN_ROOT'])/'Work/Full'
scenes=sorted([s for s in bpy.data.scenes if s.name[:2].isdigit()],key=lambda s:s.name)
s=scenes[0];bpy.context.window.scene=s
base=set(s.objects)
print('diff',[(x.name[:2],len(base.symmetric_difference(set(x.objects)))) for x in scenes])
obs=[o for o in s.objects if not o.hide_render]
print(collections.Counter(o.type for o in obs))
print(collections.Counter(m.type for o in obs for m in o.modifiers if m.show_render))
mesh={o.data for o in obs if o.type=='MESH'}
print('meshes',len(mesh),'triangles',sum(len(m.loops)-2*len(m.polygons) for m in mesh),'expanded',sum(len(o.data.loops)-2*len(o.data.polygons) for o in obs if o.type=='MESH'))
print('UV',collections.Counter(len(m.uv_layers) for m in mesh),'attr',collections.Counter((a.name,a.domain,a.data_type) for m in mesh for a in m.attributes).most_common(20))
print('largest',sorted([(len(m.polygons),m.name) for m in mesh],reverse=True)[:6])
print('lights',collections.Counter(o.data.type for o in obs if o.type=='LIGHT'))
print('groups',collections.Counter(o.type for o in obs if o.instance_type!='NONE'))
print('DONE')
