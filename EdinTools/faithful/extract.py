"""只读原版工程，导出完整静帧网格、实例、面属性、镜头和光源。"""
from pathlib import Path
import bpy,os,json,collections
import numpy as np
from mathutils import Vector
root=Path(os.environ['EDIN_ROOT'])
out=root/'Work/Full'
raw=out/'Meshes';raw.mkdir(exist_ok=True)
scenes=sorted([s for s in bpy.data.scenes if s.name[:2].isdigit()],key=lambda s:s.name)
s=scenes[0]
bpy.context.window.scene=s
assert len(scenes)==14 and all(set(x.objects)==set(s.objects) for x in scenes)
def placement(o):
 t,q,scale=o.matrix_world.decompose()
 return dict(mist=o.get('Road mist',0.),axle=o.get('Axle span',0.),name=o.name,p=list(t),q=list(q),s=list(scale),parent=o.parent.name if o.parent else '',groups=[c.name for c in o.users_collection])
def save(name,data):
 (out/name).write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
cams={}
for sc in scenes:
 c=sc.camera;d=c.data
 w,h=sc.render.resolution_x,sc.render.resolution_y
 cams[sc.name[:2]]=dict(**placement(c),w=w,h=h,lens=d.lens,sw=d.sensor_width if d.sensor_fit=='HORIZONTAL' else d.sensor_height*w/h,shift=d.shift_y*d.sensor_width,ev=sc.view_settings.exposure,focus=d.dof.focus_distance,fstop=d.dof.aperture_fstop,look=sc.view_settings.look)
save('Cameras.json',cams)
lights=[];geo=[];materials={}
for o in s.objects:
 if o.hide_render:continue
 if o.type=='LIGHT':
  l=o.data
  lights.append(dict(**placement(o),kind=l.type,energy=l.energy,color=list(l.color),size=getattr(l,'size',0.),height=getattr(l,'size_y',0.),radius=getattr(l,'shadow_soft_size',0.),angle=getattr(l,'angle',0.)))
 if o.type not in ('MESH','FONT','CURVE'):continue
 geo.append(o)
 for sl in o.material_slots:
  if sl.material:materials[sl.material.name]=sl.material
save('Lights.json',lights)
# 直接读取原 Python 创建的最终节点，保留对象级材质替换。
def val(x):
 if x is None or type(x) in (float,bool,str,int):return x
 try:return list(x)
 except TypeError:return str(x)
def graph(tree):
 nodes=[]
 for n in tree.nodes:
  info=dict(name=n.name,kind=n.type,tag=n.label)
  for k in ('operation','blend_type','attribute_name','use_clamp','clamp','invert','projection','projection_blend','noise_dimensions','normalize','distance','feature','interpolation_type','is_active_output','distribution','space','uv_map','data_type'):
   if hasattr(n,k):info[k]=val(getattr(n,k))
  if n.type=='TEX_IMAGE' and n.image:
   path=Path(bpy.path.abspath(n.image.filepath))
   info.update(file=path.resolve().relative_to(root).as_posix(),space=n.image.colorspace_settings.name)
  if n.type=='GROUP':info['group']=n.node_tree.name
  info['inputs']=[[i.name,i.type,val(getattr(i,'default_value',None)),[i.links[0].from_node.name,i.links[0].from_socket.name] if i.links else None] for i in n.inputs]
  if n.type=='VALUE':info['value']=n.outputs[0].default_value
  nodes.append(info)
 return nodes
save('Graphs.json',{n:graph(m.node_tree) for n,m in sorted(materials.items())})
save('Groups.json',{g.name:graph(g) for g in bpy.data.node_groups if g.type=='SHADER'})
print('INPUT',len(geo),len(materials),len(lights),flush=True)
for other in list(bpy.data.scenes):
 if other!=s:bpy.data.scenes.remove(other)
bpy.data.orphans_purge(do_recursive=True)
s.render.use_simplify=False
for o in geo:
 for mod in o.modifiers:mod.show_viewport=mod.show_render
dg=bpy.context.evaluated_depsgraph_get()
def arr(seq,key,n,dtype='f'):
 a=np.empty(len(seq)*n,dtype);seq.foreach_get(key,a);return a.reshape(-1,n)
def dump(m,path):
 v=arr(m.vertices,'co',3)
 faces=arr(m.loop_triangles,'polygon_index',1,'i').ravel()
 corners=arr(m.loop_triangles,'loops',3,'i')
 t=arr(m.loop_triangles,'vertices',3,'i')
 mi=arr(m.polygons,'material_index',1,'i').ravel()[faces]
 uv=arr(m.uv_layers.active.data,'uv',2)[corners] if m.uv_layers.active else np.empty(0,'f')
 attr=[]
 for key in ['Quarry','Patina']:
  a=m.attributes.get(key)
  attr.append(arr(a.data,'value',1)[faces] if a and a.domain=='FACE' else np.zeros((len(t),1),'f'))
 normal=arr(m.corner_normals,'vector',3)[corners]
 with path.with_suffix('.tmp').open('wb') as f:np.savez(f,v=v,t=t,slot=mi,n=normal,uv=uv,attr=np.hstack(attr))
 path.with_suffix('.tmp').replace(path)
cache={};actors=[]
for j,o in enumerate(geo):
 sig=(o.data.name_full,o.type,o.name if o.modifiers else '')
 if sig not in cache:
  id='M%05d'%len(cache);cache[sig]=id
  path=raw/(id+'.npz')
  if not path.exists():
   e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
   dump(m,path);e.to_mesh_clear()
  if len(cache)%100==1:print('GEOMETRY',j,len(cache),o.name,flush=True)
 actors.append(dict(**placement(o),mesh=cache[sig],source=o.data.name,slots=[sl.material.name if sl.material else '' for sl in o.material_slots],mods=[m.type for m in o.modifiers]))
save('Actors.json',actors)
print('COMPLETE',len(actors),len(cache),flush=True)
