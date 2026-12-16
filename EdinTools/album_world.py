"""Collect static triangles in world metres, including the scenery outside the bridge view."""
from pathlib import Path
import json,os,bpy,numpy as np
root=Path(os.environ['EDIN_ROOT'])
source=(root/'EdinTools/steps/export_scene.py').read_text()
exec(source[source.index('def get('):source.index('def flush(')])
dst=root/'Work/World'
dst.mkdir(exist_ok=True)
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def classify(m):
 if not m:return [.1,.1,.1,.5,0,0]
 c=color(m)
 name=m.name.lower()
 group=0
 if name.startswith('traffic') or 'traffic_' in name:group=2
 if c[:3]==[.035,.05,.06]:group=3 if group==2 else 1
 if any(k in name for k in ['rain film','puddle','after the shower','after rain','wet street','tarmac','asphalt','paving','cobble']):group=4
 if any(k in name for k in ['ashlar','sandstone','masonry','stonework','slate','brick','render  /','wall','granite','stone  /']):group=5
 val=0
 if m.node_tree:
  p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if p and p.inputs.get('Emission Strength') and any(p.inputs['Emission Color'].default_value[:3]):
   val=min(8,p.inputs['Emission Strength'].default_value)
 return [*c,group,val]
blocks=[]
count=0
index=0
def flush():
 global count,index
 if not blocks:return
 np.save(dst/f'raw{index:03}.npy',np.concatenate(blocks))
 print(index,count,flush=True)
 blocks.clear();count=0;index+=1
for o in s.objects:
 if o.type not in ('MESH','FONT','CURVE') or o.hide_render:continue
 M=np.array(o.matrix_world,dtype='f')
 box=np.array(o.bound_box)@M[:3,:3].T+M[:3,3]
 lo=box.min(0);hi=box.max(0)
 if lo[1]>690 or hi[1]<-320 or lo[0]>420 or hi[0]<-420:continue
 e=o.evaluated_get(dg);m=e.to_mesh()
 if m and len(m.polygons):
  v=get(m.vertices,'co',3)@M[:3,:3].T+M[:3,3]
  t=get(m.loop_triangles,'vertices',3,'i')
  mi=get(m.loop_triangles,'material_index',1,'i').ravel()
  if np.linalg.det(M[:3,:3])<0:t=t[:,::-1]
  pal=np.array([classify(slot.material) for slot in e.material_slots] or [classify(None)],dtype='f')
  blocks.append(np.concatenate((v[t].reshape(-1,9),pal[np.minimum(mi,len(pal)-1)]),axis=1))
  count+=len(t)
 e.to_mesh_clear()
 if count>240000:flush()
flush()
code=(root/'EdinTools/steps/light.py').read_text().replace("abs(x)<.2*y+15","abs(x)<300").replace("'lighting.json'","'Work/World/all_lights.json'")
exec(code)
print('WORLD_DONE',index,flush=True)
