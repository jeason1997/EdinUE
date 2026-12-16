import os
import bpy,numpy as np,os
from pathlib import Path
dst=Path(os.environ['EDIN_ROOT']+'/mesh');dst.mkdir(exist_ok=True)
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
vs=[];ts=[];cs=[];cnt=0;index=0
def get(seq,k,n,d='f'):
 a=np.empty(len(seq)*n,dtype=d);seq.foreach_get(k,a);return a.reshape(-1,n)
def color(m):
 if not m:return [.2,.2,.2,.6]
 c=list(m.diffuse_color);c[3]=m.roughness
 if m.node_tree:
  n=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if n:c[3]=n.inputs['Roughness'].default_value
 name=m.name.lower()
 if any(k in name for k in ['glass','glazing','pane']):c=[.035,.05,.06,.14]
 if any(k in name for k in ['tarmac','asphalt','rain film','puddle']):c=[.075,.071,.068,.22]
 c[3]=max(.09,min(.95,c[3]))
 return c
def flush():
 global cnt,index
 if not cnt:return
 v=np.concatenate(vs);t=np.concatenate(ts);c=np.concatenate(cs)
 me=bpy.data.meshes.new('City');me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.ravel());me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i'));me.update()
 attr=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',np.repeat(c,3,axis=0).ravel())
 ob=bpy.data.objects.new('City',me);s.collection.objects.link(ob);ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(dst/f'City{index:03}.fbx'),use_selection=True,object_types={'MESH'},colors_type='LINEAR',bake_anim=False,use_mesh_modifiers=False,axis_forward='-Z',axis_up='Y',use_triangles=False)
 print(index,len(t),v.min(0),v.max(0),flush=True)
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me);index+=1;cnt=0;vs.clear();ts.clear();cs.clear()
bpy.ops.object.select_all(action='DESELECT')
objs=list(s.objects)
for o in objs:
 if o.type not in ['MESH','FONT'] or o.hide_render:continue
 M=np.array(o.matrix_world,dtype='f')
 box=np.array(o.bound_box)@M[:3,:3].T+M[:3,3];lo=box.min(0);hi=box.max(0)
 if hi[1]<1 or lo[1]>680 or lo[0]>hi[1]*.21+7 or hi[0]<-hi[1]*.21-7:continue
 e=o.evaluated_get(dg);m=e.to_mesh()
 if len(m.polygons):
  v=get(m.vertices,'co',3)@M[:3,:3].T+M[:3,3]
  t=get(m.loop_triangles,'vertices',3,'i');mi=get(m.loop_triangles,'material_index',1,'i').ravel()
  b=v[t];a=b.mean(1);x,y,z=a.T;r=np.max(np.abs(b-a[:,None,:]),axis=(1,2))
  mask=(y+r>1)&(abs(x)<.19*y+5+r)&(z>51-.16*y-r)&(z<79+.26*y+r)
  t=t[mask];mi=mi[mask]
  if len(t):
   ids,j=np.unique(t.ravel(),return_inverse=True);t=j.reshape(-1,3).astype('i')
   if np.linalg.det(M[:3,:3])<0:t=t[:,::-1]
   vs.append(v[ids]);ts.append(t+cnt);cnt+=len(ids)
   pal=np.array([color(slot.material) for slot in e.material_slots] or [color(None)],dtype='f');cs.append(pal[np.minimum(mi,len(pal)-1)])
 e.to_mesh_clear()
 if cnt>100000:flush()
flush()

