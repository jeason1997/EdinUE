"""只读审计原始组照实际使用的材质。保留节点输入、连线、着色器及图像引用。"""
from pathlib import Path
import bpy,json,os,collections
root=Path(os.environ['EDIN_ROOT'])
out=root/'Work/MaterialAudit'
out.mkdir(exist_ok=True,parents=True)
def value(v):
 if isinstance(v,(bool,int,float,str)) or v is None:return v
 if hasattr(v,'name'):return v.name
 try:return [value(x) for x in v]
 except TypeError:return None
def graph(tree):
 nodes={}
 for n in tree.nodes:
  info={'type':n.bl_idname,'label':n.label,'mute':n.mute}
  for key in ['operation','blend_type','distribution','interpolation','space','vector_type','noise_dimensions','attribute_name','uv_map','extension','projection','data_type','is_active_output','image','node_tree']:
   if hasattr(n,key):info[key]=value(getattr(n,key))
  if hasattr(n,'color_ramp'):info['ramp']=[[e.position,list(e.color)] for e in n.color_ramp.elements]
  info['inputs']={i.identifier:([[l.from_node.name,l.from_socket.identifier] for l in i.links] if i.is_linked else value(getattr(i,'default_value',None))) for i in n.inputs}
  if n.type in ('VALUE','RGB'):info['value']=value(n.outputs[0].default_value)
  nodes[n.name]=info
 return nodes
scenes=sorted([s for s in bpy.data.scenes if s.name[:2].isdigit()],key=lambda s:s.name)
mats={}
users=collections.defaultdict(list)
for o in scenes[0].objects:
 if o.hide_render:continue
 for idx,sl in enumerate(o.material_slots):
  if not sl.material:continue
  m=sl.material;mats[m.name]=m
  users[m.name].append([o.name,idx,sl.link])
def save(n,d):
 (out/n).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
save('slots.json',users)
save('groups.json',{t.name:graph(t) for t in bpy.data.node_groups if t.type=='SHADER'})
stats=collections.Counter()
report=[]
for name,m in sorted(mats.items()):
 t=m.node_tree
 nodes=set()
 def visit(n):
  if n in nodes:return
  nodes.add(n)
  for i in n.inputs:
   for l in i.links:visit(l.from_node)
 if t:
  for n in t.nodes:
   if n.type=='OUTPUT_MATERIAL' and n.is_active_output:visit(n)
 types=sorted(set(n.type for n in nodes))
 pins=sorted(set(i.name for n in nodes if n.type=='BSDF_PRINCIPLED' for i in n.inputs if i.is_linked))
 stats.update(types)
 report.append([name,len(users[name]),len(nodes),types,pins])
save('summary.json',report)
save('materials.json',{k:{'color':value(m.diffuse_color),'nodes':graph(m.node_tree) if m.node_tree else {}} for k,m in mats.items()})
save('worlds.json',{s.world.name:graph(s.world.node_tree) for s in scenes if s.world and s.world.node_tree})
print('MATERIAL_AUDIT',len(scenes),len(mats),sum(r[2] for r in report),dict(stats),flush=True)
