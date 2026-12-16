from io_scene_fbx.parse_fbx import parse
import bpy,numpy as np,os
from pathlib import Path
def get(n,k):return next(e for e in n.elems if e.id==k)
def arr(n,k,w):return np.asarray(get(n,k).props[0]).reshape(-1,w)
dst=Path('focus');dst.mkdir(exist_ok=True)
s=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT')
vs=[];ts=[];cs=[];cnt=0;index=0
def flush():
 global cnt,index
 if not cnt:return
 v=np.concatenate(vs);t=np.concatenate(ts);c=np.concatenate(cs)
 me=bpy.data.meshes.new('City');me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.ravel());me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i'));me.update()
 attr=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',np.repeat(c,3,axis=0).ravel())
 ob=bpy.data.objects.new('City',me);s.collection.objects.link(ob);ob.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(dst/f'Street{index:03}.fbx'),use_selection=True,object_types={'MESH'},colors_type='LINEAR',bake_anim=False,use_mesh_modifiers=False,axis_forward='-Z',axis_up='Y',use_triangles=False)
 print(index,len(t),v.min(0),v.max(0),flush=True)
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me);index+=1;cnt=0;vs.clear();ts.clear();cs.clear()

depth=np.full(401*501,999.,'f')
for step in (0,1):
 for f in sorted(Path('mesh').glob('*.fbx')):
  g=get(get(parse(str(f))[0],b'Objects'),b'Geometry')
  v=arr(g,b'Vertices',3).astype('f');t=arr(g,b'PolygonVertexIndex',3).astype('i');t[:,2]=~t[:,2]
  b=v[t];a=b.mean(1);x,y,z=a.T;D=np.maximum(y,.5);r=np.max(np.abs(b-a[:,None,:]),axis=(1,2))
  X=1494*x/D+200;Y=1494*(z-65.77)/D+170.64
  pix=np.clip(X,0,400).astype(int)+401*np.clip(Y,0,500).astype(int)
  if step==0:
   np.minimum.at(depth,pix,np.where((y>2)&(r<3),y,999));continue
  col=get(g,b'LayerElementColor');c=arr(col,b'Colors',4)[arr(col,b'ColorIndex',3)[:,0]].astype('f')
  area=np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)*(3200/D)**2
  pad=1500*r/D
  mask=(y+r>1)&(abs(X-200)<220+pad)&(abs(Y-250)<275+pad)&((y<depth[pix]+6+r)|(area>60))&(area>.09)
  t=t[mask]
  if len(t):
   ids,j=np.unique(t.ravel(),return_inverse=True);vs.append(v[ids]);ts.append(j.reshape(-1,3).astype('i')+cnt);cnt+=len(ids);cs.append(c[mask])
  if cnt>110000:flush()
 print('PASS',step,flush=True)
flush()
