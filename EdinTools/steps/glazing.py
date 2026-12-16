exec(open('EdinTools/steps/focus.py').read().split('depth=')[0].replace("Path('focus')","Path('glass')").replace("f'Street{index:03}.fbx'","'Laminated.fbx'").replace(' attr=me.color_attributes',' me.shade_flat();attr=me.color_attributes'))
for f in Path('detail').glob('*.fbx'):
 g=get(get(parse(str(f))[0],b'Objects'),b'Geometry')
 v=arr(g,b'Vertices',3).astype('f');t=arr(g,b'PolygonVertexIndex',3).astype('i');t[:,2]=~t[:,2]
 col=get(g,b'LayerElementColor');c=arr(col,b'Colors',4)[arr(col,b'ColorIndex',3)[:,0]].astype('f')
 mask=np.linalg.norm(c[:,:3]-np.array([.035,.05,.06]),axis=1)<.003
 if mask.any():
  print(f,mask.sum(),c[mask][0],v[t[mask]].min((0,1)),v[t[mask]].max((0,1)))
  if not (18<=int(f.stem[-3:])<=19):continue
  ids,j=np.unique(t[mask].ravel(),return_inverse=True);vs.append(v[ids]);ts.append(j.reshape(-1,3).astype('i')+cnt);cnt+=len(ids);cs.append(c[mask])
flush()

