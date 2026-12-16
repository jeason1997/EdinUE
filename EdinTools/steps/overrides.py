import bpy,numpy as np,collections
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
vs=[];cols=[];stats=collections.Counter()
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 changes={i:l.material for i,l in enumerate(o.material_slots) if l.link=='OBJECT' and l.material and l.material!=o.data.materials[i]}
 if not changes:continue
 e=o.evaluated_get(dg);m=e.to_mesh()
 M=np.array(o.matrix_world,dtype='f')
 v=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
 t=np.empty(len(m.loop_triangles)*3,dtype='i');m.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
 mi=np.empty(len(t),dtype='i');m.loop_triangles.foreach_get('material_index',mi)
 for i,l in changes.items():
  base=o.data.materials[i]
  mask=mi==i
  stats[(o.parent.name if o.parent else o.name,base.name if base else '-',l.name)]+=int(mask.sum())
  vs.append(v[t[mask]].mean(1))
  col=list(l.diffuse_color);col[3]=next((n.inputs['Roughness'].default_value for n in l.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),l.roughness)
  cols.append(np.tile(col,(int(mask.sum()),1)))
 e.to_mesh_clear()
print(len(stats),sum(stats.values()),flush=True)
for r,n in stats.most_common(24):print(r,n)
np.savez('correct.npz',xyz=np.concatenate(vs),color=np.concatenate(cols))
