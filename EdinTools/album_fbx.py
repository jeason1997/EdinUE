"""Split by shared visibility so street geometry is stored only once."""
import json,bpy,os
import numpy as np
from pathlib import Path
root=Path(os.environ['EDIN_ROOT'])
world=root/'Work/World'
dst=world/'Geometry'
dst.mkdir(exist_ok=True)
hist=np.load(world/'counts.npy')
s=bpy.context.scene
bpy.ops.object.select_all(action='DESELECT')
parts={}
writers={}
for f in sorted(world.glob('raw*.npy')):
 raw=np.load(f)
 vis=np.load(world/('vis'+f.name[3:]))
 idx=np.flatnonzero(vis)
 group=raw[idx,13].astype(int)
 bits=vis[idx].astype('i')
 bits[hist[bits]<5500]=8191
 bits[group==2]=8191+1
 bits[group==3]=8191+2
 for mask in np.unique(bits):
  if mask not in writers:writers[mask]=(world/f'bucket{mask}.bin').open('wb')
  raw[idx[bits==mask]].tofile(writers[mask])
for w in writers.values():w.close()
for mask in sorted(writers):
 with (world/f'bucket{mask}.bin').open('rb') as stream:
  part=0
  while True:
   a=np.fromfile(stream,dtype='f',count=170000*15).reshape(-1,15)
   if not len(a):break
   name=f'Gate{mask:04}_{part:03}'
   part+=1
   p=a[:,:9].reshape(-1,3,3)
   c=a[:,9:13].copy()
   group=a[:,13].astype(int)
   n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-10)
   flat=np.abs(n[:,2])>.78
   side=np.abs(n[:,0])>np.abs(n[:,1])
   u=np.where((side&~flat)[:,None],p[:,:,1],p[:,:,0])
   w=np.where(flat[:,None],p[:,:,1],p[:,:,2])
   uv=np.stack([u,w],axis=2).astype('f')/3.2
   weight=np.choose(group,[.035,.245,.035,.245,.60,.88]).astype('f')
   weight[(group==0)&(c[:,0]>.06)&(c[:,0]>1.1*c[:,2])&(c[:,0]<2.1*c[:,1])]=.88
   weight[(group==2)|(group==3)]=.035
   zones=np.stack([weight,1.-a[:,14]/8],axis=1).astype('f')
   v,t=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
   me=bpy.data.meshes.new(name)
   me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
   me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.astype('i').ravel())
   me.polygons.add(len(a));me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i'));me.update();me.shade_flat()
   me.uv_layers.new(name='Projection').data.foreach_set('uv',uv.ravel())
   me.uv_layers.new(name='Detail').data.foreach_set('uv',np.repeat(zones,3,axis=0).ravel())
   attr=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
   attr.data.foreach_set('color',np.repeat(c,3,axis=0).ravel())
   ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);ob.select_set(True)
   bpy.ops.export_scene.fbx(filepath=str(dst/(name+'.fbx')),use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,use_mesh_modifiers=False,axis_forward='-Z',axis_up='Y',use_triangles=False)
   parts[name]=dict(bits=int(mask) if mask<8192 else 8191,mat='Fleet' if mask==8192 else 'AutoGlass' if mask==8193 else 'Block',tris=len(a))
   print(name,len(a),flush=True)
   bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
(world/'parts.json').write_text(json.dumps(parts))
print('BATCHES',len(parts),flush=True)
